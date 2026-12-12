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
import base64
import email.utils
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
from datetime import date, datetime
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
MAX_BODY = 16_000_000  # bytes in one request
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
        self.visitors, self.offers, self.answers, self.claims = {}, {}, {}, {}
        self.sends = {}  # "day|lot_id" -> list of {how, at, partners, text}
        self.added = []  # lots staff added or moved from a donor post: saver lot fields
        self.donations = []  # donor posts from /donate: {id, day, status, photos, ...form}
        self.checked_out = {}  # "day|pallet_id" -> partner_id, from Partner accepted on a draft: counts as food saved
        self.optouts = []  # opt-out requests from the claim page: {...form, partner_id} (staff match the agency)
        self.base_url = os.environ.get("BASE_URL") or f"http://localhost:{PORT}"
        # donor photos sit next to the replies file (a throwaway folder in tests)
        self.photos = os.path.join(os.path.dirname(os.path.abspath(replies_path)) if replies_path else tempfile.mkdtemp(), "photos")
        if replies_path and os.path.exists(replies_path):
            with open(replies_path) as f:
                saved = json.load(f)
            self.offers, self.answers = saved.get("offers", {}), saved.get("answers", {})
            self.claims = saved.get("claims", {})
            self.sends = saved.get("sends", {})
            self.added, self.donations = saved.get("added", []), saved.get("donations", [])
            self.optouts = saved.get("optouts", [])
            self.checked_out = saved.get("checked_out", {})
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
            # Restart Demo also frees today's Same Day Saver lots, so the claim link can be shown again
            self.claims = {k: v for k, v in self.claims.items() if not k.startswith(f"{self.day}|")}
            self.sends = {k: v for k, v in self.sends.items() if not k.startswith(f"{self.day}|")}
            self.added = [l for l in self.added if l["date"] != self.day]
            self.checked_out = {k: v for k, v in self.checked_out.items() if not k.startswith(f"{self.day}|")}
            self.donations = [d for d in self.donations if d["day"] != self.day]
            self.optouts = []
            self.save_replies()
            self.load()

    def load(self):
        error, data = None, None
        try:
            data = nearfood.load_data(self.data_folder)
            self.data = data
            self.saver = [l for l in nearfood.load_saver(self.data_folder) if l["date"] == self.day]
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
            json.dump({"offers": self.offers, "answers": self.answers, "claims": self.claims, "sends": self.sends,
                       "added": self.added, "donations": self.donations, "optouts": self.optouts,
                       "checked_out": self.checked_out}, f, indent=1)
        os.replace(tmp, self.replies_path)

    def register_offer(self, partner_id, pallets):
        oid = hashlib.sha1(f"{self.day}|{partner_id}|{','.join(sorted(pallets))}".encode()).hexdigest()[:8]
        with self.lock:
            self.offers[oid] = {"day": self.day, "partner_id": partner_id, "pallets": sorted(pallets)}
            self.save_replies()
        return oid

    def saver_lots(self):
        """Today's Same Day Saver lots: one text and one claim link per lot, every partner who can take it."""
        lots, out = [], self.opted_out()
        for lot in self.saver + [l for l in self.added if l["date"] == self.day]:
            code = claim_code(self.day, lot["lot_id"])
            lots.append({**lot, "code": code, "partners": nearfood.saver_partners(lot, self.data, self.day, out),
                         "text": nearfood.saver_text(lot, f"{self.base_url}/claim?c={code}"),
                         "claim": self._claim_of(lot), "sends": self.sends.get(f"{self.day}|{lot['lot_id']}", [])})
        return lots

    def opted_out(self):
        return {o["partner_id"] for o in self.optouts if o["partner_id"]}

    def add_lot(self, lot):
        """A new Same Day Saver lot for today. Caller checked the fields. Returns its lot ID."""
        with self.lock:
            lot = {**lot, "date": self.day, "lot_id": f"NEW-{len(self.added) + 1}"}
            self.added.append(lot)
            self.save_replies()
            return lot["lot_id"]

    def _claim_of(self, lot):
        c = self.claims.get(f"{self.day}|{lot['lot_id']}")
        # claims saved before the form existed are a bare partner ID
        return {"partner_id": c, "name": "", "phone": "", "address": "(not given)"} if isinstance(c, str) else c

    def assign(self, lot_id, partner_id):
        """Staff match a claim's typed agency name to a partner in our list. False if the lot has no claim."""
        with self.lock:
            key = f"{self.day}|{lot_id}"
            c = self.claims.get(key)
            if not c:
                return False
            self.claims[key] = {**({"partner_id": c} if isinstance(c, str) else c), "partner_id": partner_id}
            self.save_replies()
            return True

    def claim(self, code, form):
        """First claim wins. Returns (lot, won) or None for an unknown link. The form is checked by the caller."""
        with self.lock:
            lot = next((l for l in self.saver_lots() if l["code"] == code), None)
            if not lot:
                return None
            if lot["claim"]:
                return lot, False
            self.claims[f"{self.day}|{lot['lot_id']}"] = form
            self.save_replies()
            return lot, True

    def record_answer(self, oid, answer):
        with self.lock:
            if oid not in self.offers:
                return False
            self.answers[oid] = answer
            self.save_replies()
            return True


def claim_code(day, lot_id):
    # shortcut: anyone who reads this code can work out a link; add a secret saved in local-data/ before real partners use it
    return hashlib.sha1(f"saver|{day}|{lot_id}".encode()).hexdigest()[:10]


def api_saver(state, body, req):
    # the partner list goes to staff only; the partner's claim page never shows it
    out = state.opted_out()
    with state.lock:
        donations = [{k: v for k, v in d.items() if k != "photos"} | {"photos": len(d["photos"])}
                     for d in state.donations if d["day"] == state.day]
        optouts = list(state.optouts)
    return 200, {"day_label": f"{date.fromisoformat(state.day).strftime('%A')} {nearfood.us_date(state.day)}",
                 "lots": state.saver_lots(), "donations": donations, "optouts": optouts,
                 "donate_url": f"{state.base_url}/donate",
                 "pending": sum(d["status"] == "new" for d in donations),
                 "all_partners": [{"partner_id": k, "type": a["type"], "town": a["town"],
                                   "labels": ["same-day-optout"] if k in out else []}
                                  for k, a in sorted(state.data["partners"].items())]}


def api_pending(state, body, req):
    """Donor posts staff have not moved yet: the number on the Donor offers tab."""
    with state.lock:
        return 200, {"pending": sum(d["day"] == state.day and d["status"] == "new" for d in state.donations)}


LOT_FIELDS = {"items": "What food", "count": "How much (for example 40 sandwiches)", "lbs": "About how many pounds",
              "where": "Pickup address", "zip": "Pickup ZIP code", "ready_at": "Ready for pickup by",
              "use_by": "Best by"}


def check_lot(day, body):
    """A new Same Day Saver lot from staff or a donor. Returns (lot fields, None) or (None, what to fix)."""
    f = {k: " ".join(str(body.get(k) or "").split())[:200] for k in LOT_FIELDS}
    missing = [label for k, label in LOT_FIELDS.items() if not f[k]]
    if missing:
        return None, f"Please fill in: {', '.join(missing)}."
    if not f["lbs"].isdigit() or not 0 < int(f["lbs"]) <= 20000:
        return None, "Please give the pounds as a whole number."
    if not re.fullmatch(r"\d{5}", f["zip"]):
        return None, "Please give a 5 digit ZIP code."
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", f["ready_at"]):
        return None, "Please give the pickup time like 14:30."
    try:
        late = date.fromisoformat(f["use_by"]) < date.fromisoformat(day)
    except ValueError:
        return None, "Please give the best by date like 2026-12-11."
    if late:
        return None, "The best by date has passed. We cannot offer food past its date."
    return {"items": f["items"], "count": f["count"], "lbs": f["lbs"], "where": f["where"], "store_id": "",
            "store_zip": f["zip"], "ready_at": f["ready_at"], "use_by": f["use_by"],
            "cold": "no" if body.get("cold") in (False, "no") else "yes"}, None  # unsure means keep it cold


def api_add_lot(state, body, req):
    """Staff add new food to blast out today."""
    lot, problem = check_lot(state.day, body)
    if problem:
        return 400, {"error": problem}
    state.add_lot(lot)
    return api_saver(state, body, req)


MAX_PHOTOS, MAX_PHOTO_BYTES = 4, 3_000_000


def api_donate(state, body, req):
    """A donor posts food they want to give. It waits on the Donor offers tab until staff move it to Same Day Saver."""
    lot, problem = check_lot(state.day, body)
    if not problem:
        contact, problem = check_contact(body, DONOR_FIELDS)
    photos = body.get("photos") or []
    if not problem and (not isinstance(photos, list) or len(photos) > MAX_PHOTOS):
        problem = f"Please add at most {MAX_PHOTOS} photos."
    jpgs = []
    for ph in [] if problem else photos:
        m = re.fullmatch(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", str(ph))
        raw = base64.b64decode(m.group(1)) if m else b""
        if not raw.startswith(b"\xff\xd8\xff") or len(raw) > MAX_PHOTO_BYTES:
            problem = "One of the photos could not be read. Please try a different photo."
            break
        jpgs.append(raw)
    if problem:
        return 400, {"error": problem}
    with state.lock:
        did = f"D-{len(state.donations) + 1}-{secrets.token_hex(3)}"
        os.makedirs(state.photos, exist_ok=True)
        for n, raw in enumerate(jpgs):
            with open(os.path.join(state.photos, f"{did}-{n}.jpg"), "wb") as f:
                f.write(raw)
        state.donations.append({"id": did, "day": state.day, "status": "new", "lot_id": "", "photos": list(range(len(jpgs))),
                                "at": datetime.now().strftime("%I:%M %p").lstrip("0"), **contact, **lot})
        state.save_replies()
    return 200, {"message": "Thank you. Our team has your food offer and will call or email you about pickup."}


def api_move(state, body, req):
    """Staff move a donor post into Same Day Saver, where it can be texted to partners."""
    with state.lock:
        d = next((d for d in state.donations if d["id"] == str(body.get("id", "")) and d["day"] == state.day), None)
        if not d:
            return 404, {"error": "We do not know that donor offer."}
        if d["status"] == "new":
            d["lot_id"] = state.add_lot({k: d[k] for k in ("items", "count", "lbs", "where", "store_zip", "ready_at", "use_by")}
                                        | {"store_id": "", "donor": f"{d['name']}, {d['phone']}"})
            d["status"] = "moved"
            state.save_replies()
    return api_saver(state, body, req)


def page_flyer(state, body, req):
    """The donor flyer PDF made by tools/make_donor_flyer.py."""
    path = os.path.join(ROOT, "docs", "donor-flyer.pdf")
    if not os.path.exists(path):
        return 404, {"error": "No flyer yet. Run: python3 tools/make_donor_flyer.py"}
    with open(path, "rb") as f:
        return 200, f.read(), "application/pdf"


def page_photo(state, body, req):
    name = f"{req.query.get('id', '')}-{req.query.get('n', '')}.jpg"
    path = os.path.join(state.photos, name)
    if not re.fullmatch(r"D-\d+-[0-9a-f]{6}-\d\.jpg", name) or not os.path.exists(path):
        return 404, {"error": "No such photo."}
    with open(path, "rb") as f:
        return 200, f.read(), "image/jpeg"


def api_optout(state, body, req):
    """From the claim page: stop sending this agency Same Day Saver offers. Staff match it to a partner."""
    contact, problem = check_contact(body, OPTOUT_FIELDS)
    if problem:
        return 400, {"error": problem}
    with state.lock:
        state.optouts.append({**contact, "partner_id": ""})
        state.save_replies()
    return 200, {"message": "Done. We will stop sending you Same Day Saver offers. Call us any time to start again."}


def api_optout_match(state, body, req):
    pid, i = str(body.get("partner_id", "")), body.get("i")
    if pid and pid not in state.data["partners"]:
        return 400, {"error": "That agency is not in our partner list."}
    with state.lock:
        if not isinstance(i, int) or not 0 <= i < len(state.optouts):
            return 404, {"error": "We do not know that opt-out."}
        state.optouts[i]["partner_id"] = pid
        state.save_replies()
    return api_saver(state, body, req)


def api_send(state, body, req):
    """Log a text or email blast for one lot. Sample data: nothing leaves the app, staff see who it went to and when."""
    lot = next((l for l in state.saver_lots() if l["lot_id"] == str(body.get("lot_id", ""))), None)
    if not lot:
        return 404, {"error": "We do not know that item."}
    how = body.get("how")
    if how not in ("text", "email"):
        return 400, {"error": "Pick text or email."}
    ids = body.get("partners")
    allowed = [m["partner_id"] for m in lot["partners"]]
    if not isinstance(ids, list) or not ids or any(i not in allowed for i in ids):
        return 400, {"error": "Tick at least one partner from the list."}
    text = str(body.get("text") or "").strip()[:1000]
    if not text:
        return 400, {"error": "The message is empty."}
    entry = {"how": how, "at": datetime.now().strftime("%I:%M %p").lstrip("0"),  # local clock, for the log only
             "partners": [i for i in allowed if i in ids], "text": text}
    with state.lock:
        state.sends.setdefault(f"{state.day}|{lot['lot_id']}", []).append(entry)
        state.save_replies()
    return api_saver(state, body, req)


def api_assign(state, body, req):
    pid = str(body.get("partner_id", ""))
    if pid and pid not in state.data["partners"]:
        return 400, {"error": "That agency is not in our partner list."}
    if not state.assign(str(body.get("lot_id", "")), pid):
        return 404, {"error": "That item has no claim to assign."}
    return api_saver(state, body, req)


CLAIM_FIELDS = {"agency": "Your agency", "name": "Your name", "phone": "Phone", "email": "Email",
                "address": "Delivery address"}
# demo only: made-up details filled in so the claim takes one tap on camera
CLAIM_DEMO = {"agency": "Burgers R US", "name": "Moses", "phone": "1112223333", "email": "moses@burgersrus.com",
              "address": "1111 Pickles Dr"}
CLAIM_TYPES = {"phone": "tel", "email": "email"}
UPDATES = {"by_phone": "Send me updates by phone", "by_email": "Send me updates by email"}


def good_email(s):
    _, addr = email.utils.parseaddr(s)
    local, _, domain = addr.rpartition("@")
    return addr == s and local and "." in domain and " " not in addr


OPTOUT_FIELDS = {k: CLAIM_FIELDS[k] for k in ("agency", "name", "phone", "email")}
DONOR_FIELDS = {"name": "Your name", "phone": "Phone", "email": "Email"}


def check_claim(lot, body):
    """The claim form, cleaned. Returns (form, None) or (None, what to fix). The agency is typed, not picked,
    so the page never lists our partners; staff match it to a partner ID on the main site."""
    form, problem = check_contact(body, CLAIM_FIELDS)
    if problem:
        return None, problem
    form.update({k: body.get(k) in (True, "on", "yes") for k in UPDATES}, partner_id="",
                comment=" ".join(str(body.get("comment") or "").split())[:500])
    return form, None


def check_contact(body, fields):
    """Typed contact details, cleaned: every field filled, a phone with area code, a real looking email."""
    form = {k: " ".join(str(body.get(k) or "").split())[:200] for k in fields}
    missing = [label for k, label in fields.items() if not form[k]]
    if missing:
        return None, f"Please fill in: {', '.join(missing)}."
    if len(re.sub(r"\D", "", form["phone"])) < 10:
        return None, "Please give a phone number with area code."
    if not good_email(form["email"]):
        return None, "Please check the email address."
    return form, None


def api_claim(state, body, req):
    lot = next((l for l in state.saver_lots() if l["code"] == str(body.get("c", ""))), None)
    if not lot:
        return 404, {"error": "Sorry, we do not know that link. Please reply to the text you received."}
    form, problem = check_claim(lot, body)
    if problem:
        return 400, {"error": problem}
    _, won = state.claim(lot["code"], form)
    if not won:
        return 409, {"error": "Another partner claimed it first. Thank you, we will text you next time."}
    return 200, {"message": f"It's yours. Our driver picks it up at {lot['ready_at']} and brings it to "
                            f"{form['address']}. Please have someone there to receive it and keep it cold."}


def page_claim(state, body, req):
    """Partner's claim page from the text. Opening it only shows the food and the form; submitting claims it,
    so a phone's link preview cannot claim by accident."""
    esc = html.escape
    lot = next((l for l in state.saver_lots() if l["code"] == req.query.get("c", "")), None)
    if not lot:
        return 404, _plain("Sorry, we do not know that link. Please reply to the text you received.")
    what = f"{lot['items']} ({lot['count']}, about {lot['lbs']} lb), {'keep cold' if lot.get('cold', 'yes') == 'yes' else 'no fridge needed'}."
    if lot["claim"]:
        return 200, _plain(f"{what} Another partner already claimed it. Thank you, we will text you next time.")
    inputs = "".join(f"<label>{esc(label)}<br><input name='{k}' type='{CLAIM_TYPES.get(k, 'text')}' required maxlength='200' "
                     f"value='{esc(CLAIM_DEMO.get(k, ''))}' style='width:100%;font:inherit'></label><br><br>" for k, label in CLAIM_FIELDS.items())
    inputs += ("<label>Comments (optional)<br><textarea name='comment' maxlength='500' rows='3' "
               "style='width:100%;font:inherit'></textarea></label><br><br>")
    boxes = "".join(f"<label><input type='checkbox' name='{k}' checked> {esc(label)}</label><br>" for k, label in UPDATES.items())
    form = (f"<form id='f'>{inputs}{boxes}<br>"
            "<button style='padding:14px 28px;background:#c96442;color:#fff;border:0;border-radius:8px;font:inherit'>Claim it</button>"
            "<p id='m'></p><p><small>Not for you? Fill in your agency, name, phone and email, then "
            "<button id='out' formnovalidate style='font:inherit'>Stop sending us these offers</button></small></p></form>"
            "<script>f.onsubmit=async e=>{e.preventDefault();const opt=e.submitter&&e.submitter.id==='out';"
            f"const b=Object.fromEntries(new FormData(f));b.c={json.dumps(lot['code'])};"
            "const r=await(await fetch(opt?'/api/optout':'/api/claim',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).json();"
            "if(r.message){f.innerHTML='';f.insertAdjacentText('beforeend',r.message)}else m.textContent=r.error}</script>")
    return 200, _plain(f"{what} We pick it up at {lot.get('where') or 'the store'} at {lot['ready_at']} and drive it straight to you today. "
                       "First to claim gets it.", form)

DONATE_PAGE = ("<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
    "<title>Give food: Montgomery County Food Bank</title></head><body style='font:20px system-ui,sans-serif;max-width:32em;"
    "margin:6vh auto;padding:0 20px'><h1>Montgomery County Food Bank</h1><h2>Give food today</h2>"
    "<p>Have prepared or fresh food you cannot sell today? Tell us what it is. Our team offers it to nearby pantries "
    "and calls you about pickup.</p><form id='f'>"
    + "".join(f"<label>{html.escape(label)}<br><input name='{k}' type='{t}' required maxlength='200' style='width:100%;font:inherit'>"
              "</label><br><br>" for k, label, t in (
                  ("items", "What food (for example: turkey sandwiches)", "text"), ("count", "How much (for example: 40 sandwiches)", "text"),
                  ("lbs", "About how many pounds", "number"), ("ready_at", "Ready for pickup by", "time"),
                  ("use_by", "Best by", "date"), ("where", "Pickup address", "text"), ("zip", "Pickup ZIP code", "text"),
                  ("name", "Your name", "text"), ("phone", "Phone", "tel"), ("email", "Email", "email")))
    + "<label>Photos (up to 4)<br><input id='ph' type='file' accept='image/*' multiple></label><br><br>"
    "<button style='padding:14px 28px;background:#c96442;color:#fff;border:0;border-radius:8px;font:inherit'>Post my food</button>"
    "<p id='m'></p></form><script>"
    # start with the time now (the donor's clock) and today's date; the donor can change both
    "f.ready_at.value=new Date().toTimeString().slice(0,5);f.use_by.value='__DAY__';"
    # shrink each photo to 1200 px JPEG in the browser, so phone photos upload fast
    "const shrink=file=>new Promise((ok,bad)=>{const i=new Image();i.onload=()=>{const k=Math.min(1,1200/Math.max(i.width,i.height)),"
    "c=document.createElement('canvas');c.width=i.width*k;c.height=i.height*k;c.getContext('2d').drawImage(i,0,0,c.width,c.height);"
    "ok(c.toDataURL('image/jpeg',.8))};i.onerror=()=>bad();i.src=URL.createObjectURL(file)});"
    "f.onsubmit=async e=>{e.preventDefault();m.textContent='Sending...';const b=Object.fromEntries(new FormData(f));"
    "try{b.photos=await Promise.all([...ph.files].slice(0,4).map(shrink))}catch(x){m.textContent='One of the photos could not be read.';return}"
    "const r=await(await fetch('/api/donate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})).json();"
    "if(r.message){f.innerHTML='';f.insertAdjacentText('beforeend',r.message)}else m.textContent=r.error}</script>"
    "<p><small>Sample data demo. Use made-up details.</small></p></body></html>")


def api_list(state, body, req):
    lst = state.listing()
    with state.lock:
        offers, answers = dict(state.offers), dict(state.answers)
        out = {k.split("|", 1)[1]: v for k, v in state.checked_out.items() if k.startswith(f"{state.day}|")}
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
        p["checked_out"] = out.get(pid, "")
        # Staff still approve: this only names who to offer next, nothing is sent.
        p["offer_next"] = next((m["partner_id"] for m in p["matches"] + p["more"] if m["partner_id"] not in no.get(pid, [])), "") \
            if pid in no and pid not in yes else ""
    lbs = {p["pallet_id"]: p["free_lbs"] for p in lst["move"]}
    lst["tally"] = {"offered_lbs": sum(lbs.get(i, 0) for i in offered), "yes_lbs": sum(lbs.get(i, 0) for i in yes),
                    "claimed_lbs": sum(lbs.get(i, 0) for i in set(yes) | set(out))}  # said yes or Partner accepted
    # KPIs: saved = pallets a partner said yes to or staff checked out (each pallet once) + Same Day Saver claimed; dumpster % = today's at-risk pounds
    # with no taker yet. Past-date pallets are left out: staff make that food safety call.
    lots = state.saver_lots()
    saved = sum(lbs.get(i, 0) for i in set(yes) | set(out)) + sum(int(l["lbs"]) for l in lots if l["claim"])
    at_risk = sum(lbs.values()) + sum(int(l["lbs"]) for l in lots)
    lst["kpi"] = {"saved_lbs": saved, "at_risk_lbs": at_risk,
                  "dumpster_pct": round(100 * (at_risk - saved) / at_risk, 1) if at_risk else 0}
    lst["approved"] = {a["pallet_id"]: a["partner_id"] for a in state.approvals_of(req.vid)}
    week, extra = nearfood.flips(state.data, state.day), state.data.get("profiles", {})
    lst["profiles"] = {pid: {**a, **extra.get(pid, {}), "this_week": week.get(pid, 0)}
                       for pid, a in state.data["partners"].items()}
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


def _plain(msg, extra=""):
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'>"
            "<title>Montgomery County Food Bank</title></head><body style='font:20px system-ui,sans-serif;max-width:32em;"
            f"margin:15vh auto;padding:0 20px'><h1>Montgomery County Food Bank</h1><p>{html.escape(msg)}</p>{extra}"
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


def api_accept(state, body, req):
    """Staff press Partner accepted on a draft: its pallets are checked out to that partner (Restart Demo undoes it)."""
    oid = str(body.get("offer_id", ""))
    with state.lock:
        o = state.offers.get(oid)
        if not o or o["day"] != state.day:
            return 404, {"error": "Sorry, we do not know that offer. Draft it again."}
        state.checked_out.update({f"{state.day}|{pid}": o["partner_id"] for pid in o["pallets"]})
        state.save_replies()
    return 200, {"ok": True}


def api_put_back(state, body, req):
    """Staff undo a check-out or a YES for one pallet: it goes back on the list as not offered. Other pallets in the
    same offer keep their answer, so the pallet is taken out of today's offers instead of clearing the answer."""
    pid = str(body.get("pallet_id", ""))
    with state.lock:
        found = state.checked_out.pop(f"{state.day}|{pid}", None) is not None
        for o in state.offers.values():
            if o["day"] == state.day and pid in o["pallets"]:
                o["pallets"] = [x for x in o["pallets"] if x != pid]
                found = True
        if not found:
            return 404, {"error": f"{pid} is not checked out or offered today."}
        state.save_replies()
    return api_list(state, body, req)


def page_sheet(state, body, req):
    """One printed page for the warehouse lead (no Claude, no screen): what to pull, what not to ship, oldest-first traps."""
    lst, esc = state.listing(), html.escape
    by_id = {p["pallet_id"]: p for p in lst["move"]}
    rows = []
    for a in state.approvals_of(req.vid):
        p = by_id.get(a["pallet_id"])
        m = next((m for m in (p or {}).get("matches", []) + (p or {}).get("more", []) if m["partner_id"] == a["partner_id"]), None)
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
    state.reset(req.vid)  # this visitor's ticks and today's claims; partner answers to offers stay
    return api_list(state, body, req) if not state.error else (500, {"error": state.error})


def api_clear_cart(state, body, req):
    state.set_approvals(req.vid, [])  # only this visitor's ticks; checked-out pallets and answers stay
    return api_list(state, body, req)


ROUTES = {
    ("GET", "/api/list"): api_list,
    ("POST", "/api/clear_cart"): api_clear_cart,
    ("POST", "/api/reset"): api_reset,
    ("POST", "/api/drafts"): api_drafts,
    ("POST", "/api/accept"): api_accept,
    ("POST", "/api/put_back"): api_put_back,
    ("GET", "/sheet"): page_sheet,
    ("GET", "/list.csv"): page_csv,
    ("GET", "/reply"): page_reply,
    ("GET", "/api/saver"): api_saver,
    ("GET", "/claim"): page_claim,
    ("POST", "/api/claim"): api_claim,
    ("POST", "/api/assign"): api_assign,
    ("POST", "/api/send"): api_send,
    ("POST", "/api/add_lot"): api_add_lot,
    ("GET", "/api/pending"): api_pending,
    ("GET", "/donate"): lambda s, b, r: (200, DONATE_PAGE.replace("__DAY__", s.day)),
    ("POST", "/api/donate"): api_donate,
    ("POST", "/api/move"): api_move,
    ("GET", "/photo"): page_photo,
    ("GET", "/donor-flyer.pdf"): page_flyer,
    ("POST", "/api/optout"): api_optout,
    ("POST", "/api/optout_match"): api_optout_match,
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
            size = int(self.headers.get("Content-Length") or 0) if (self.headers.get("Content-Length") or "0").isdigit() else -1
            if not 0 <= size <= MAX_BODY:  # donor photos are the biggest thing anyone sends
                return self._send(413, {"error": "That is too big to send. Please use fewer or smaller photos."})
            try:
                body = json.loads(self.rfile.read(size) or b"{}")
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
                result = 500, {"error": f"Something went wrong ({type(e).__name__}). Press Restart Demo and try again."}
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
