"""Near-date food: the Retail Sourcing Coordinator's morning list. Local web app for the food bank.

Reads the Primarius pallet export (morning of Fri 12/11/2026), the partner list, the distribution calendar
and today's delivery sheet from sample-data/. Ranks pallets that must move, suggests partners, lets staff
approve, drafts offer messages with Claude, and prints a warehouse sheet. Nothing is sent or written to Primarius.

Run:   python3 src/app.py        then open http://localhost:8703
Tests: python3 -m unittest discover -s tests
Pretend Claude is down (to show the fallback): CLAUDE_BIN=/nonexistent python3 src/app.py
"""
import csv
import html
import io
import json
import os
import subprocess
import sys
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer

import nearfood

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "sample-data")
TODAY = "2026-12-11"  # the export's morning, not the real clock
PORT = 8703
REQUEST_TIMEOUT = 10  # seconds a client may take to send its request
MODEL = "claude-sonnet-5-5"


def ask_claude(prompt):
    """Headless Claude on the subscription. Returns (text, None) or (None, plain reason). Never raises."""
    # Lean run: no user settings, hooks or CLAUDE.md (they leak personal context and add text), no saved session.
    # Not --bare: that needs an API key instead of the subscription.
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", "--model", MODEL, "--setting-sources", "", "--no-session-persistence"]
    try:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, errors="replace", timeout=60, cwd=tempfile.gettempdir())
    except subprocess.TimeoutExpired:
        return None, "Claude took more than 60 seconds."
    except OSError as e:
        return None, f"Claude could not be started ({e.strerror or e})."
    if r.returncode != 0:
        return None, f"Claude stopped with an error: {(r.stderr or r.stdout).strip()[:300]}"
    return r.stdout, None


class State:
    def __init__(self, data_folder=DATA, day=TODAY):
        self.data_folder, self.day = data_folder, day
        self.reset()

    def reset(self):
        self.error, self.data, self.approvals = None, None, []
        try:
            self.data = nearfood.load_data(self.data_folder)
            self.listing()  # read every row once now, so a bad cell shows as a clear error, not a crash later
        except nearfood.DataError as e:
            self.error = str(e)
        except (ValueError, KeyError) as e:
            self.error = f"The partner list or calendar has a value the app cannot read ({e})."

    def listing(self):
        return nearfood.morning_list(self.data, self.day)


def api_list(state, body):
    return 200, state.listing()


OFFER_PROMPT = """You help a food bank staff member write a same-day food offer to one partner agency.
Write a short, friendly {kind} in plain words a pantry volunteer understands. List every pallet below with its
pallet ID, item, cases, pounds and days left. Say how the food gets to them. End with how to say yes: reply YES
with the pallet IDs they want, or NO, and that the first yes gets it. If it is a call script, write numbered steps
for the staff member to say on the phone instead.
Use ONLY the facts below. Do not add any number, time, date or promise that is not in the facts. Do not use dashes
as punctuation. Reply with the {kind} only.

Facts:
{facts}
"""


def draft_one(g, day):
    facts = nearfood.offer_facts(g, day)
    text, err = ask_claude(OFFER_PROMPT.format(kind=g["kind"], facts=facts))
    text = (text or "").strip().replace(" \u2014 ", ", ").replace("\u2014", ", ")
    out = {"partner_id": g["partner_id"], "kind": g["kind"], "pallets": [p["pallet_id"] for p in g["pallets"]]}
    if not text:
        note = err or "Claude sent nothing back."
    elif not nearfood.numbers_ok(text, facts):
        note = "Claude's wording used a number not in the list."
    elif not all(p["pallet_id"] in text for p in g["pallets"]):
        note = "Claude's wording left out a pallet ID."
    else:
        return {**out, "text": text, "source": "claude"}
    return {**out, "text": nearfood.template_offer(g, day), "source": "template", "note": note}


def api_drafts(state, body):
    """Staff-approved pallet -> partner ticks in, one draft per partner out. Nothing is sent."""
    approvals = body.get("approvals")
    try:
        groups, warnings = nearfood.group_offers(state.listing(), state.data, approvals if isinstance(approvals, list) else [])
    except nearfood.DataError as e:
        return 400, {"error": str(e)}
    with ThreadPoolExecutor(max_workers=4) as pool:  # one Claude call per partner, side by side
        drafts = list(pool.map(lambda g: draft_one(g, state.day), groups))
    state.approvals = [{"pallet_id": p["pallet_id"], "partner_id": g["partner_id"]} for g in groups for p in g["pallets"]]
    return 200, {"drafts": drafts, "warnings": warnings}


def page_sheet(state, body):
    """One printed page for the warehouse lead (no Claude, no screen): what to pull, what not to ship, oldest-first traps."""
    lst, esc = state.listing(), html.escape
    by_id = {p["pallet_id"]: p for p in lst["move"]}
    rows = []
    for a in state.approvals:
        p = by_id.get(a["pallet_id"])
        m = next((m for m in (p or {}).get("matches", []) if m["partner_id"] == a["partner_id"]), None)
        if p and m:
            how = f"on today's truck ({m['truck']})" if m["truck"] else (
                "partner picks up at dock" if m["dock"] else "delivery to set up")
            rows.append((p["location"], f"<tr><td>&#9744;</td><td>{esc(p['location'])}</td><td>{esc(p['pallet_id'])}</td>"
                        f"<td>{esc(p['item_description'])}</td><td>{esc(p['storage'])}</td><td>{p['free_cases']}</td>"
                        f"<td>{esc(a['partner_id'])}</td><td>{esc(how)}</td></tr>"))
    pulls = "".join(r for _, r in sorted(rows)) or "<tr><td colspan='8'>No pallets approved yet. Ask the coordinator.</td></tr>"
    check = "".join(f"<tr><td>{esc(p['location'])}</td><td>{esc(p['pallet_id'])}</td><td>{esc(p['item_description'])}</td>"
                    f"<td>{esc(p['reasons'][0])}</td></tr>" for p in lst["staff_check"])
    traps = "".join(f"<tr><td>{esc(p['location'])}</td><td>{esc(p['pallet_id'])}</td><td>{esc(p['item_description'])}</td>"
                    f"<td>{esc(' '.join(p['traps']))}</td></tr>"
                    for p in sorted(lst["move"] + lst["staff_check"], key=lambda p: p["location"]) if p["traps"])
    return 200, ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Warehouse sheet</title><style>"
                 "body{font:12px system-ui,sans-serif;margin:16px} h1{font-size:18px;margin:0} h2{font-size:14px;margin:12px 0 4px}"
                 "table{border-collapse:collapse;width:100%} td,th{border:1px solid #999;padding:2px 4px;text-align:left;vertical-align:top}"
                 "@media print{.noprint{display:none}}</style></head><body>"
                 f"<h1>Warehouse sheet, {esc(lst['day_label'])}</h1>"
                 "<p>From the Primarius pallet export of 6:30 AM. Sample data. Questions: ask the Retail Sourcing Coordinator."
                 " <button class='noprint' onclick='print()'>Print</button></p>"
                 "<h2>1. Pull these pallets for the partner shown (tick when staged)</h2><table><tr><th></th><th>Rack</th>"
                 "<th>Pallet ID</th><th>Item</th><th>Keep</th><th>Cases</th><th>Partner</th><th>How it goes</th></tr>"
                 f"{pulls}</table><h2>2. Do not ship: past its date, staff check first</h2><table><tr><th>Rack</th>"
                 f"<th>Pallet ID</th><th>Item</th><th>Date</th></tr>{check}</table>"
                 "<h2>3. Oldest first warnings: pull the pallet named here, not the one the date suggests</h2><table><tr><th>Rack</th>"
                 f"<th>Pallet ID</th><th>Item</th><th>Warning</th></tr>{traps}</table></body></html>")


def page_csv(state, body):
    lst, approved = state.listing(), {a["pallet_id"]: a["partner_id"] for a in state.approvals}
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["pallet_id", "item", "storage", "rack", "days_left", "free_cases", "free_lbs", "list", "why",
                "oldest_first_warnings", "suggested_partners", "approved_partner"])
    for kind, ps in (("staff check first", lst["staff_check"]), ("must move", lst["move"])):
        for p in ps:
            w.writerow([p["pallet_id"], p["item_description"], p["storage"], p["location"], p["days_left"], p["free_cases"],
                        p["free_lbs"], kind, "; ".join(p["reasons"]), " ".join(p["traps"]),
                        "; ".join(m["partner_id"] for m in p["matches"]), approved.get(p["pallet_id"], "")])
    return 200, out.getvalue(), "text/csv; charset=utf-8"


def api_reset(state, body):
    state.reset()
    return api_list(state, body) if not state.error else (500, {"error": state.error})


ROUTES = {
    ("GET", "/api/list"): api_list,
    ("POST", "/api/reset"): api_reset,
    ("POST", "/api/drafts"): api_drafts,
    ("GET", "/sheet"): page_sheet,
    ("GET", "/list.csv"): page_csv,
}


def handle(state, method, path, body):
    fn = ROUTES.get((method, path))
    if not fn:
        return 404, {"error": "Not found"}
    if state.error and fn is not api_reset:
        return 500, {"error": state.error}
    return fn(state, body)


def make_handler(state):
    class Handler(BaseHTTPRequestHandler):
        # The server is single-threaded: a client that stalls mid-request must not freeze it for everyone.
        timeout = REQUEST_TIMEOUT

        def _send(self, status, payload, ctype=None):
            if isinstance(payload, str):
                payload, ctype = payload.encode(), ctype or "text/html; charset=utf-8"
            data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", ctype or "application/json")
            if ctype and ctype.startswith("text/csv"):
                self.send_header("Content-Disposition", f'attachment; filename="near-date-list-{TODAY}.csv"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                with open(os.path.join(ROOT, "src", "index.html"), "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8")
            self._safe("GET", {})

        def do_POST(self):
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            except ValueError:
                return self._send(400, {"error": "Request was not valid JSON."})
            if not isinstance(body, dict):
                return self._send(400, {"error": "Request must be a JSON object."})
            self._safe("POST", body)

        def _safe(self, method, body):
            try:
                result = handle(state, method, self.path, body)
            except Exception as e:  # a bug in one request must still get an answer, not a dropped connection
                traceback.print_exc()
                result = 500, {"error": f"Something went wrong ({type(e).__name__}). Press Start over and try again."}
            self._send(*result)

        def log_message(self, *a):
            pass

    return Handler


if __name__ == "__main__":
    if "--help" in sys.argv:
        print(__doc__)
        sys.exit(0)
    print(f"Near-date food morning list on http://localhost:{PORT}  (Ctrl+C to stop)")
    # Single-threaded on purpose: one coordinator, shared in-memory state, no locks needed.
    HTTPServer(("127.0.0.1", PORT), make_handler(State())).serve_forever()
