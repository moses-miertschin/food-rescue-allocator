"""Same Day Saver lot lifecycle: closing lots, the duplicate flag and the pounds report. Plain logic, no Claude.

Adds what docs/feedback/same-day-intake-gap.md asks for on top of Same Day Saver: staff close every lot as
picked up (with confirmed pounds), expired or gone (with a reason); lots that look posted twice are flagged; and
a report of the day uses confirmed pounds only. Nothing is sent and nothing is written to Primarius or MealConnect:
the report is a CSV a person uploads or keys in.
"""
import csv
import io

# closed_reason values from docs/feedback/intake-extract-schema.md, for lots that did not get picked up
REASONS = {
    "no_claim_before_pickup": "No partner claimed it in time",
    "past_use_by": "Past its use-by date",
    "not_at_store": "Not at the store when we got there",
    "store_withdrew": "Store withdrew it",
    "duplicate": "Duplicate of another item",
    "unsafe_or_wrong_item": "Unsafe or not what was posted",
}
OUTCOMES = {"picked_up": "Picked up", "expired": "Expired", "gone": "Gone"}
DUPLICATE_MINUTES = 120  # same store, same cold/dry, ready within 2 hours: possibly posted twice
MAX_LBS = 20000


def _minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def _place(lot):
    """Where the food is: the store ID if we have one, else the ZIP and the typed address."""
    return lot.get("store_id") or f"{lot.get('store_zip', '')}|{' '.join(str(lot.get('where', '')).lower().split())}"


def duplicates(lots):
    """{lot_id: earlier lot_id} for lots that may be the same food posted twice. Staff decide; nothing is merged."""
    out, seen = {}, []
    for lot in lots:
        for other in seen:
            if (_place(other) == _place(lot) and other.get("cold", "yes") == lot.get("cold", "yes")
                    and abs(_minutes(other["ready_at"]) - _minutes(lot["ready_at"])) <= DUPLICATE_MINUTES):
                out[lot["lot_id"]] = other["lot_id"]
                break
        seen.append(lot)
    return out


def check_close(lot, body):
    """Staff closing a lot. Returns (record, None) or (None, what to fix).

    picked_up needs a claim and the confirmed pounds from pickup; expired and gone need a reason."""
    if lot.get("closed"):
        return None, f"This item is already closed as {OUTCOMES[lot['closed']['outcome']].lower()}."
    outcome = str(body.get("outcome", ""))
    if outcome not in OUTCOMES:
        return None, "Pick Picked up, Expired or Gone."
    if outcome == "picked_up":
        if not lot.get("claim"):
            return None, "No partner has claimed it, so it cannot be picked up. Close it as Expired or Gone."
        lbs = str(body.get("lbs_confirmed", "")).strip()
        if not lbs.isdigit() or int(lbs) > MAX_LBS:
            return None, "Please give the pounds weighed at pickup as a whole number."
        return {"outcome": outcome, "lbs_confirmed": int(lbs), "reason": "picked_up"}, None
    reason = str(body.get("reason", ""))
    if reason not in REASONS:
        return None, "Please pick a reason."
    return {"outcome": outcome, "lbs_confirmed": 0, "reason": reason}, None


def saved_lbs(lot):
    """Pounds this lot counts as saved: confirmed pounds once picked up, the estimate while claimed, else 0."""
    c = lot.get("closed")
    if c:
        return c["lbs_confirmed"] if c["outcome"] == "picked_up" else 0
    return int(lot["lbs"]) if lot.get("claim") else 0


def status(lot):
    c = lot.get("closed")
    if c:
        return c["outcome"]
    return "claimed" if lot.get("claim") else "open"


REPORT_COLUMNS = ["date", "lot_id", "source", "store_id", "store_zip", "items", "storage", "lbs_est", "status",
                  "partner_id", "lbs_confirmed", "closed_reason", "possible_duplicate_of"]


def report(lots, day):
    """(csv text, totals). One line per lot today. Only picked-up lots carry confirmed pounds, and only those
    count in the total that skipped the dock. A person uploads or keys it into MealConnect; the app never does."""
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(REPORT_COLUMNS)
    totals = {"lots": 0, "open": 0, "claimed": 0, "picked_up": 0, "expired": 0, "gone": 0, "lbs_confirmed": 0}
    for lot in lots:
        s, c = status(lot), lot.get("closed") or {}
        totals["lots"] += 1
        totals[s] += 1
        confirmed = c.get("lbs_confirmed", "") if s == "picked_up" else ""
        totals["lbs_confirmed"] += confirmed or 0
        w.writerow([day, lot["lot_id"], "donor" if lot.get("donor") else ("staff" if lot["lot_id"].startswith("NEW-") else "store_list"),
                    lot.get("store_id", ""), lot.get("store_zip", ""), lot["items"],
                    "Refrigerated" if lot.get("cold", "yes") == "yes" else "Dry", lot["lbs"], s,
                    (lot.get("claim") or {}).get("partner_id", ""), confirmed,
                    c.get("reason", ""), lot.get("duplicate_of", "")])
    w.writerow([])
    w.writerow(["totals", f"{totals['lots']} items", f"{totals['picked_up']} picked up", f"{totals['claimed']} claimed",
                f"{totals['open']} open", f"{totals['expired']} expired", f"{totals['gone']} gone",
                f"{totals['lbs_confirmed']} lb confirmed picked up (skipped the dock)"])
    return out.getvalue(), totals
