"""Near-date food: the Retail Sourcing Coordinator's morning list. Local web app for the food bank.

Reads the Primarius pallet export (morning of Fri 12/11/2026), the partner list, the distribution calendar
and today's delivery sheet from sample-data/. Ranks pallets that must move, suggests partners, lets staff
approve, drafts offer messages with Claude, and prints a warehouse sheet. Nothing is sent or written to Primarius.

Run:   python3 src/app.py        then open http://localhost:8703
Options: --today YYYY-MM-DD (or env TODAY; default 2026-12-11, never the clock), env PORT (default 8703),
         env BASE_URL (start of the partner reply links, default http://localhost:<port>),
         env REPLIES_FILE (default src/../local-data/replies.json; delete it to clear partner answers)
Tests: python3 -m unittest discover -s tests
Pretend Claude is down (to show the fallback): CLAUDE_BIN=/nonexistent python3 src/app.py
"""
import csv
import hashlib
import html
import io
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import traceback
from datetime import date
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import nearfood

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "sample-data")
TODAY = "2026-12-11"  # the export's morning, not the real clock
PORT = 8703
MAX_VISITORS = 1000
CLAUDE_SLOTS = threading.BoundedSemaphore(4)  # at most 4 Claude runs at once across all visitors
REQUEST_TIMEOUT = 10  # seconds a client may take to send its request
MODEL = "claude-sonnet-5-5"


def ask_claude(prompt):
    """Headless Claude on the subscription. Returns (text, None) or (None, plain reason). Never raises."""
    # Lean run: no user settings, hooks or CLAUDE.md (they leak personal context and add text), no saved session.
    # Not --bare: that needs an API key instead of the subscription.
    cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", "--model", MODEL, "--setting-sources", "", "--no-session-persistence"]
    try:
        with CLAUDE_SLOTS:  # a slow draft holds a slot, never the page loads
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, errors="replace", timeout=60, cwd=tempfile.gettempdir())
    except subprocess.TimeoutExpired:
        return None, "Claude took more than 60 seconds."
    except OSError as e:
        return None, f"Claude could not be started ({e.strerror or e})."
    if r.returncode != 0:
        return None, f"Claude stopped with an error: {(r.stderr or r.stdout).strip()[:300]}"
    return r.stdout, None


def pick_day(argv, env):
    """Today as an ISO date string: --today, else env TODAY, else the sample export's morning. Never the clock."""
    day = env.get("TODAY") or TODAY
    if "--today" in argv:
        k = argv.index("--today") + 1
        day = argv[k] if k < len(argv) else ""
    try:
        date.fromisoformat(day)
    except ValueError:
        sys.exit(f"--today / TODAY must look like 2026-12-11, got {day!r}")
    return day


def clean_vid(v):
    return v if re.fullmatch(r"[0-9a-f]{32}", v or "") else ""


class State:
    """Shared data and partner answers, plus each visitor's own ticks (keyed by the cookie id; "" is anonymous)."""

    def __init__(self, data_folder=DATA, day=TODAY, replies_path=None):
        self.data_folder, self.day, self.replies_path = data_folder, day, replies_path
        self.lock = threading.RLock()
        self.visitors, self.offers, self.answers = {}, {}, {}
        self.base_url = os.environ.get("BASE_URL") or f"http://localhost:{PORT}"
        if replies_path and os.path.exists(replies_path):
            with open(replies_path) as f:
                saved = json.load(f)
            self.offers, self.answers = saved.get("offers", {}), saved.get("answers", {})
        self.load()

    @property
    def approvals(self):  # the anonymous visitor's ticks
        return self.visitors.get("", [])

    def approvals_of(self, vid):
        return self.visitors.get(vid, [])

    def set_approvals(self, vid, items):
        with self.lock:
            self.visitors.pop(vid, None)
            self.visitors[vid] = items
            while len(self.visitors) > MAX_VISITORS:  # drop the longest-idle visitor
                self.visitors.pop(next(iter(self.visitors)))

    def reset(self, vid=""):
        with self.lock:
            self.visitors.pop(vid, None)
            self.load()

    def load(self):
        error, data = None, None
        try:
            data = nearfood.load_data(self.data_folder)
            self.data = data
            self.listing()  # read every row once now, so a bad cell shows as a clear error, not a crash later
        except nearfood.DataError as e:
            error = str(e)
        except (ValueError, KeyError) as e:
            error = f"The partner list or calendar has a value the app cannot read ({e})."
        self.error, self.data = error, data

    def listing(self):
        return nearfood.morning_list(self.data, self.day)

    def save_replies(self):
        """Write to a temp file in the same folder, then replace the real one. Caller holds self.lock."""
        if not self.replies_path:
            return
        folder = os.path.dirname(os.path.abspath(self.replies_path))
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            json.dump({"offers": self.offers, "answers": self.answers}, f, indent=1)
        os.replace(tmp, self.replies_path)

    def register_offer(self, partner_id, pallets):
        oid = hashlib.sha1(f"{self.day}|{partner_id}|{','.join(sorted(pallets))}".encode()).hexdigest()[:8]
        with self.lock:
            self.offers[oid] = {"day": self.day, "partner_id": partner_id, "pallets": sorted(pallets)}
            self.save_replies()
        return oid

    def record_answer(self, oid, answer):
        with self.lock:
            if oid not in self.offers:
                return False
            self.answers[oid] = answer
            self.save_replies()
            return True


def api_list(state, body, req):
    lst = state.listing()
    with state.lock:
        offers, answers = dict(state.offers), dict(state.answers)
    no, yes, offered = {}, {}, set()
    for oid, o in offers.items():
        if o["day"] != state.day:
            continue
        offered.update(o["pallets"])
        for pid in o["pallets"]:
            if answers.get(oid) == "no":
                no.setdefault(pid, []).append(o["partner_id"])
            elif answers.get(oid) == "yes":
                yes[pid] = o["partner_id"]
    for p in lst["move"]:
        pid = p["pallet_id"]
        p["said_no"], p["said_yes"] = sorted(no.get(pid, [])), yes.get(pid, "")
        # Staff still approve: this only names who to offer next, nothing is sent.
        p["offer_next"] = next((m["partner_id"] for m in p["matches"] if m["partner_id"] not in no.get(pid, [])), "") \
            if pid in no and pid not in yes else ""
    lbs = {p["pallet_id"]: p["free_lbs"] for p in lst["move"]}
    lst["tally"] = {"offered_lbs": sum(lbs.get(i, 0) for i in offered), "yes_lbs": sum(lbs.get(i, 0) for i in yes)}
    lst["approved"] = {a["pallet_id"]: a["partner_id"] for a in state.approvals_of(req.vid)}
    return 200, lst


def page_reply(state, body, req):
    """Partner's one-tap answer from the offer message. No login. Records yes or no and says thank you."""
    oid, ans = req.query.get("o", ""), req.query.get("a", "")
    if ans not in ("yes", "no"):
        return 400, _plain("Sorry, that link is not complete. Please reply to the message you received.")
    if not state.record_answer(oid, ans):
        return 404, _plain("Sorry, we do not know that offer. Please reply to the message you received.")
    pallets = ", ".join(state.offers[oid]["pallets"])
    msg = (f"Thank you. We have your YES for {pallets}. A staff member will confirm with you." if ans == "yes"
           else "Thank you for letting us know. We will offer the food to someone else.")
    return 200, _plain(msg)


def _plain(msg):
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
            "<title>Montgomery County Food Bank</title></head><body style='font:20px system-ui,sans-serif;max-width:32em;"
            f"margin:15vh auto;padding:0 20px'><h1>Montgomery County Food Bank</h1><p>{html.escape(msg)}</p>"
            "<p><small>Sample data demo. Nothing real was sent.</small></p></body></html>")


OFFER_PROMPT = """You help a food bank staff member write a same-day food offer to one partner agency.
Write a short, friendly {kind} in plain words a pantry volunteer understands. List every pallet below with its
pallet ID, item, cases, pounds and days left. Say how the food gets to them. End with how to say yes: reply YES
with the pallet IDs they want, or NO, and that the first yes gets it. If it is a call script, write numbered steps
for the staff member to say on the phone instead.
Use ONLY the facts below. Do not add any number, time, date or promise that is not in the facts. Write every number as
digits (36, not thirty-six). Do not use dashes
as punctuation. Reply with the {kind} only.

Facts:
{facts}
"""


def draft_one(g, day, state=None):
    facts = nearfood.offer_facts(g, day)
    text, err = ask_claude(OFFER_PROMPT.format(kind=g["kind"], facts=facts))
    text = (text or "").strip().replace(" \u2014 ", ", ").replace("\u2014", ", ")
    out = {"partner_id": g["partner_id"], "kind": g["kind"], "pallets": [p["pallet_id"] for p in g["pallets"]]}
    if state:
        out["offer_id"] = state.register_offer(g["partner_id"], out["pallets"])
        link = f"{state.base_url}/reply?o={out['offer_id']}&a="
        out["reply_yes"], out["reply_no"] = link + "yes", link + "no"
    done = lambda d: {**d, "text": d["text"] + (f"\n\nOr answer with one tap:\nYes, we want it: {out['reply_yes']}\n"
                                              f"No, not today: {out['reply_no']}" if state and d["kind"] == "message" else "")}
    if not text:
        note = err or "Claude sent nothing back."
    elif not nearfood.numbers_ok(text, facts):
        note = "Claude's wording used a number not in the list."
    elif not all(p["pallet_id"] in text for p in g["pallets"]):
        note = "Claude's wording left out a pallet ID."
    else:
        return done({**out, "text": text, "source": "claude"})
    return done({**out, "text": nearfood.template_offer(g, day), "source": "template", "note": note})


def api_drafts(state, body, req):
    """Staff-approved pallet -> partner ticks in, one draft per partner out. Nothing is sent."""
    approvals = body.get("approvals")
    try:
        groups, warnings = nearfood.group_offers(state.listing(), state.data, approvals if isinstance(approvals, list) else [])
    except nearfood.DataError as e:
        return 400, {"error": str(e)}
    with ThreadPoolExecutor(max_workers=4) as pool:  # one Claude call per partner, side by side
        drafts = list(pool.map(lambda g: draft_one(g, state.day, state), groups))
    state.set_approvals(req.vid, [{"pallet_id": p["pallet_id"], "partner_id": g["partner_id"]} for g in groups for p in g["pallets"]])
    return 200, {"drafts": drafts, "warnings": warnings}


def page_sheet(state, body, req):
    """One printed page for the warehouse lead (no Claude, no screen): what to pull, what not to ship, oldest-first traps."""
    lst, esc = state.listing(), html.escape
    by_id = {p["pallet_id"]: p for p in lst["move"]}
    rows = []
    for a in state.approvals_of(req.vid):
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


def page_csv(state, body, req):
    lst, approved = state.listing(), {a["pallet_id"]: a["partner_id"] for a in state.approvals_of(req.vid)}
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


def api_reset(state, body, req):
    state.reset(req.vid)  # only this visitor's ticks; shared partner answers stay
    return api_list(state, body, req) if not state.error else (500, {"error": state.error})


ROUTES = {
    ("GET", "/api/list"): api_list,
    ("POST", "/api/reset"): api_reset,
    ("POST", "/api/drafts"): api_drafts,
    ("GET", "/sheet"): page_sheet,
    ("GET", "/list.csv"): page_csv,
    ("GET", "/reply"): page_reply,
}


def handle(state, method, path, body, vid="", query=None):
    fn = ROUTES.get((method, path))
    if not fn:
        return 404, {"error": "Not found"}
    if state.error and fn is not api_reset:
        return 500, {"error": state.error}
    return fn(state, body, SimpleNamespace(vid=vid, query=query or {}))


def make_handler(state):
    class Handler(BaseHTTPRequestHandler):
        # A client that stalls mid-request must not hold a thread forever.
        timeout = REQUEST_TIMEOUT

        def _vid(self):
            m = re.search(r"(?:^|;\s*)vid=([^;]*)", self.headers.get("Cookie", ""))
            return clean_vid(m.group(1)) if m else ""

        def _send(self, status, payload, ctype=None, cookie=None):
            if isinstance(payload, str):
                payload, ctype = payload.encode(), ctype or "text/html; charset=utf-8"
            data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", ctype or "application/json")
            if ctype and ctype.startswith("text/csv"):
                self.send_header("Content-Disposition", f'attachment; filename="near-date-list-{state.day}.csv"')
            if cookie:
                self.send_header("Set-Cookie", f"vid={cookie}; Path=/; SameSite=Lax; Max-Age=86400")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if urlsplit(self.path).path in ("/", "/index.html"):
                with open(os.path.join(ROOT, "src", "index.html"), "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8", cookie=None if self._vid() else secrets.token_hex(16))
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
                u = urlsplit(self.path)
                q = {k: v[0] for k, v in parse_qs(u.query).items()}
                result = handle(state, method, u.path, body, vid=self._vid(), query=q)
            except Exception as e:  # a bug in one request must still get an answer, not a dropped connection
                traceback.print_exc()
                result = 500, {"error": f"Something went wrong ({type(e).__name__}). Press Start over and try again."}
            self._send(*result)

        def log_message(self, *a):
            pass

    return Handler


class Server(ThreadingHTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    if "--help" in sys.argv:
        print(__doc__)
        sys.exit(0)
    port = int(os.environ.get("PORT") or PORT)
    day = pick_day(sys.argv[1:], os.environ)
    state = State(day=day, replies_path=os.environ.get("REPLIES_FILE") or os.path.join(ROOT, "local-data", "replies.json"))
    state.base_url = os.environ.get("BASE_URL") or f"http://localhost:{port}"
    print(f"Near-date food morning list for {day} on http://localhost:{port}  (Ctrl+C to stop)")
    Server(("127.0.0.1", port), make_handler(state)).serve_forever()
