"""Same-day intake: food still at a store, not yet at the warehouse.

Reads our own extract, same_day_intake.csv (format: docs/feedback/intake-extract-schema.md), beside the
Primarius export. Pure functions on DataFrames: nothing here sends anything, and the only file it ever
writes is our own extract or a deliverable/ CSV, never Primarius, MealConnect, Airtable or Link2Feed.

Each row is a "lot" at a store (at_warehouse = no). The partner picks up at the store, so ranking uses
nearness to the store's ZIP, and the clock is hours left to use_by, not days.

Nearness is by ZIP and town only: the sample data has no coordinates or road miles, so "near" means
same ZIP first, then same town, then elsewhere in the service area.
"""
from pathlib import Path

import pandas as pd

import rules

COLUMNS = [
    "lot_id", "source", "status", "store_id", "store_zip", "at_warehouse", "category", "storage",
    "description", "lbs_est", "lbs_confirmed", "ready_at", "pickup_by", "use_by", "hours_left_at_post",
    "photo_ref", "posted_at", "posted_by", "reviewed_by", "reviewed_at", "offered_partner_id",
    "backup_partner_id", "offer_reply_by", "claimed_at", "picked_up_at", "closed_reason", "duplicate_of",
    "notes",
]
TIME_COLUMNS = ["ready_at", "pickup_by", "use_by", "posted_at", "reviewed_at", "offer_reply_by",
                "claimed_at", "picked_up_at"]
SOURCES = {"staff", "store_web", "store_sms", "mealconnect"}
OPEN_STATUSES = ("posted", "offered", "claimed")
CLOSED_REASONS = {"picked_up", "no_claim_before_pickup_by", "past_use_by", "not_at_store", "duplicate",
                  "unsafe_or_wrong_item", "out_of_area", "store_withdrew"}
CATEGORIES = ["Deli / prepared", "Bakery", "Produce", "Dairy", "Meat / protein", "Frozen prepared",
              "Dry grocery", "Beverages"]
STORAGES = {"Dry", "Refrigerated", "Frozen"}
# Default life when the store doesn't know the use-by (per staff: deli 48 h, bakery 72 h).
DEFAULT_HOURS = {"Deli / prepared": 48, "Bakery": 72}
MIN_HOURS_LEFT = 2      # below this, a lot is dropped from offers
DUPLICATE_WINDOW = pd.Timedelta(hours=2)
TOP = 2                 # top partner + named backup
SAME_DAY_RANK = {"yes": (0, "said yes to same-day offers"), "call first": (1, "asks for a call first"),
                 "": (2, "same-day answer not known yet")}
REPORT_COLUMNS = ["date", "store_id", "partner_id", "category", "storage", "lbs_confirmed", "source"]


class IntakeError(ValueError):
    """The extract or a staff entry breaks the record format."""


# ---------- reading and writing our extract ----------

def empty_intake():
    return _typed(pd.DataFrame(columns=COLUMNS))


def read_intake(path):
    """Read the extract. A missing file means no off-site lots today, not an error."""
    path = Path(path)
    if not path.exists():
        return empty_intake()
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise IntakeError(f"{path.name} is missing columns: {', '.join(missing)}")
    return _typed(df[COLUMNS])


def write_intake(df, path):
    """Write our extract back. This is the only file the intake path writes."""
    out = df[COLUMNS].copy()
    for c in TIME_COLUMNS:
        out[c] = out[c].map(lambda t: "" if pd.isna(t) else f"{t:%Y-%m-%dT%H:%M}")
    for c in ("lbs_est", "lbs_confirmed", "hours_left_at_post"):
        out[c] = out[c].map(lambda v: "" if pd.isna(v) else f"{v:g}")
    out.to_csv(path, index=False)


def _typed(df):
    df = df.copy()
    for c in COLUMNS:
        if c not in df.columns:
            df[c] = ""
    for c in TIME_COLUMNS:
        df[c] = pd.to_datetime(df[c].replace("", None), format="%Y-%m-%dT%H:%M")
    for c in ("lbs_est", "lbs_confirmed", "hours_left_at_post"):
        df[c] = pd.to_numeric(df[c].replace("", None))
    for c in set(COLUMNS) - set(TIME_COLUMNS) - {"lbs_est", "lbs_confirmed", "hours_left_at_post"}:
        df[c] = df[c].fillna("").astype(str)
    return df[COLUMNS]


# ---------- the open-lot view the app shows ----------

def auto_expire(intake, now):
    """posted/offered lots whose pickup_by has passed with no claim become expired."""
    df = intake.copy()
    stale = df["status"].isin(["posted", "offered"]) & (df["pickup_by"] < now)
    df.loc[stale, "status"] = "expired"
    df.loc[stale, "closed_reason"] = "no_claim_before_pickup_by"
    return df


def flag_duplicates(intake):
    """For each lot, the earlier open lot it may duplicate: same store + category, ready_at within 2 hours."""
    flags = pd.Series("", index=intake.index)
    live = intake[intake["status"].isin(OPEN_STATUSES)].sort_values(["posted_at", "lot_id"])
    seen = []
    for i, row in live.iterrows():
        for j in seen:
            other = intake.loc[j]
            if (other["store_id"] == row["store_id"] and other["category"] == row["category"]
                    and abs(other["ready_at"] - row["ready_at"]) <= DUPLICATE_WINDOW):
                flags[i] = other["lot_id"]
                break
        seen.append(i)
    return flags


def open_lots(intake, now):
    """Lots staff still act on (posted, offered, claimed), in the shared lot shape, with live hours left.

    `offerable` is False, with `why_not_offerable` saying why, when it already has an open offer, staff haven't
    reviewed it, it may be a duplicate, its pickup window has passed, or fewer than MIN_HOURS_LEFT hours remain.
    """
    df = auto_expire(intake, now)
    dup = flag_duplicates(df)
    df = df[df["status"].isin(OPEN_STATUSES)].copy()
    df["possible_duplicate_of"] = dup.reindex(df.index).fillna("")
    df["hours_left"] = ((df["use_by"] - now) / pd.Timedelta(hours=1)).round(1)
    df["at_warehouse"] = "no"
    df["pickup_zip"] = df["store_zip"]
    df["location"] = "Store " + df["store_id"] + " (ZIP " + df["store_zip"] + ")"
    df["lbs"] = df["lbs_confirmed"].fillna(df["lbs_est"])
    df["why_not_offerable"] = [_why_not(r, now) for r in df.itertuples()]
    df["offerable"] = df["why_not_offerable"] == ""
    return df.sort_values(["hours_left", "lot_id"]).reset_index(drop=True)


def _why_not(r, now):
    if r.status == "offered":
        return f"Already offered to {r.offered_partner_id}: one open offer per lot."
    if r.status == "claimed":
        return f"Claimed by {r.offered_partner_id}: waiting for pickup."
    if r.duplicate_of or r.possible_duplicate_of:
        return f"Possible duplicate of {r.duplicate_of or r.possible_duplicate_of}: staff merge before offering."
    if not r.reviewed_by:
        return "Waiting for staff review: no offer until a staff member checks it."
    if r.pickup_by < now:
        return "Pickup window has passed."
    if r.hours_left < MIN_HOURS_LEFT:
        return f"Under {MIN_HOURS_LEFT} hours left before its use-by: staff decide, no offer."
    return ""


def merge_with_dock(dock_lots, offsite):
    """One list: dock pallets (from load.load_lots) and off-site lots, by hours left, deli first, then pounds.

    Only near-date dock pallets are listed (1 to rules.URGENT_DAYS days left); past-date pallets stay with
    staff, as in allocate(). The Primarius export only estimates whole days left, so a dock pallet's hours
    left is est_days_left * 24. MCFB's dock is in ZIP 77385.
    """
    days = dock_lots["est_days_left"]
    dock_lots = dock_lots[(days <= rules.URGENT_DAYS) & ~days.map(rules.is_past_date)]
    dock = pd.DataFrame({
        "lot_id": dock_lots["lot_id"],
        "category": dock_lots["category"],
        "storage": dock_lots["storage"],
        "lbs": dock_lots["pounds"],
        "hours_left": dock_lots["est_days_left"] * 24,
        "at_warehouse": "yes",
        "location": "MCFB dock",
        "pickup_zip": "77385",
    })
    off = offsite[["lot_id", "category", "storage", "lbs", "hours_left", "at_warehouse", "location", "pickup_zip"]]
    both = pd.concat([off, dock], ignore_index=True)
    both["deli_last"] = both["category"] != "Deli / prepared"
    both = both.sort_values(["hours_left", "deli_last", "lbs"], ascending=[True, True, False], na_position="last")
    return both.drop(columns="deli_last").reset_index(drop=True)


# ---------- matching partners near the store ----------

def rank_partners(lot, partners, calendar, zips, now, top=TOP):
    """Partners who could pick this lot up at the store and hand it out before its use-by, nearest first.

    Qualifies: storage fits (rules.storage_fits), hasn't said no to same-day offers, and has a distribution
    between now and use_by. Ranked by nearness to the store (same ZIP, same town, elsewhere), then
    same-day answer, then soonest distribution, then more households. Returns dicts with a one-sentence reason.
    """
    town = dict(zip(zips["zip"].astype(str), zips["town"]))
    store_zip = str(lot["store_zip"] if "store_zip" in lot else lot["pickup_zip"])
    store_town = town.get(store_zip, "")
    cal = calendar[(calendar["cancelled"] != "yes")].copy()
    cal["starts"] = pd.to_datetime(cal["date"].astype(str) + "T" + cal["start_time"].astype(str))
    cal = cal[(cal["starts"] >= now) & (cal["starts"] <= lot["use_by"])].sort_values("starts")
    next_dist = cal.groupby("partner_id").first()

    found = []
    for a in partners.itertuples():
        answer = "" if pd.isna(a.can_take_same_day_offer) else str(a.can_take_same_day_offer).strip().lower()
        if answer not in SAME_DAY_RANK or not rules.storage_fits(lot["storage"], a):
            continue
        if a.partner_id not in next_dist.index:
            continue
        d = next_dist.loc[a.partner_id]
        pzip = str(a.zip)
        if pzip == store_zip:
            near, near_text = 0, f"is in the store's ZIP {store_zip}"
        elif store_town and town.get(pzip) == store_town:
            near, near_text = 1, f"is in {store_town} like the store"
        else:
            near, near_text = 2, f"is in {town.get(pzip, 'ZIP ' + pzip)}, farther from the store"
        rank, said = SAME_DAY_RANK[answer]
        hh = int(d["expected_households"]) if pd.notna(d["expected_households"]) else 0
        when = _when(d["starts"], now)
        reason = (f"{a.partner_id} {near_text}, {said}, "
                  f"{'has ' + rules.space_words(lot['storage']) if lot['storage'] != 'Dry' else 'takes dry food'}, "
                  f"and hands out food {when} (about {hh} households), before this lot's use-by.")
        found.append(((near, rank, d["starts"], -hh, a.partner_id),
                      {"partner_id": a.partner_id, "nearness": ["same ZIP", "same town", "farther"][near],
                       "same_day": answer or "not known", "next_distribution": d["starts"], "reason": reason}))
    return [m for _, m in sorted(found, key=lambda x: x[0])[:top]]


def _when(ts, now):
    day = "today" if ts.normalize() == now.normalize() else (
        "tomorrow" if ts.normalize() == now.normalize() + pd.Timedelta(days=1) else f"{ts:%a %b} {ts.day}")
    return f"{day} at {_clock(ts)}"


def _clock(ts):
    h = ts.hour % 12 or 12
    return f"{h}:{ts.minute:02d} {'AM' if ts.hour < 12 else 'PM'}" if ts.minute else f"{h} {'AM' if ts.hour < 12 else 'PM'}"


# ---------- offers: drafts only ----------

def offer_draft(lot, partner_id, backup_id, reply_by):
    """Text a staff member copies into their own text or email. Store pickup, not our dock. Never sent from here."""
    if not lot["reviewed_by"]:
        raise IntakeError(f"{lot['lot_id']} hasn't been reviewed by staff, so it can't be offered.")
    if lot["status"] != "posted":
        raise IntakeError(f"{lot['lot_id']} is {lot['status']}: only one open offer per lot.")
    lbs = lot["lbs_est"]
    window = f"between {_clock(lot['ready_at'])} and {_clock(lot['pickup_by'])}"
    if lot["ready_at"].normalize() != lot["pickup_by"].normalize():
        window = f"between {lot['ready_at']:%a} {_clock(lot['ready_at'])} and {lot['pickup_by']:%a} {_clock(lot['pickup_by'])}"
    return (f"Hi {partner_id}, MCFB here with a same-day offer: about {lbs:g} lbs of "
            f"{lot['category'].lower()} ({lot['storage'].lower()}"
            f"{', ' + lot['description'] if lot['description'] else ''}). "
            f"Pick up at Store {lot['store_id']} (ZIP {lot['store_zip']}) {window}. "
            f"It's good until {lot['use_by']:%a} {_clock(lot['use_by'])}. "
            f"Can you take it? Please reply YES or NO by {_clock(reply_by)}. "
            f"Lot {lot['lot_id']}.")


def record_offer(intake, lot_id, partner_id, backup_id, reply_by):
    """After staff approve and send the draft themselves: mark the lot offered. Writes nothing outside the extract."""
    df = intake.copy()
    i = _index(df, lot_id)
    if df.at[i, "status"] != "posted" or not df.at[i, "reviewed_by"]:
        raise IntakeError(f"{lot_id} can't be offered: it must be posted and reviewed by staff.")
    df.at[i, "status"] = "offered"
    df.at[i, "offered_partner_id"] = partner_id
    df.at[i, "backup_partner_id"] = backup_id or ""
    df.at[i, "offer_reply_by"] = pd.Timestamp(reply_by)
    return df


def review(intake, lot_id, staff_initials, now):
    df = intake.copy()
    i = _index(df, lot_id)
    df.at[i, "reviewed_by"] = staff_initials
    df.at[i, "reviewed_at"] = now
    return df


# ---------- staff "+ Log food at a store" ----------

def log_staff_lot(intake, now, staff_initials, store_id, store_zip, category, storage, lbs_est,
                  ready_at, pickup_by, use_by=None, description="", notes=""):
    """Append one staff-logged lot as `posted`. Returns (new_intake, lot_id)."""
    if category not in CATEGORIES:
        raise IntakeError(f"Unknown category {category!r}.")
    if storage not in STORAGES:
        raise IntakeError(f"Storage must be one of {sorted(STORAGES)}.")
    if not str(store_id).startswith("S-"):
        raise IntakeError("Store must be a store ID like S-06, not a name.")
    if len(description) > 60:
        raise IntakeError("Description is 60 characters at most.")
    if float(lbs_est) <= 0:
        raise IntakeError("Pounds must be more than zero.")
    ready_at, pickup_by = pd.Timestamp(ready_at), pd.Timestamp(pickup_by)
    if pickup_by <= ready_at:
        raise IntakeError("Pickup-by must be after ready-at.")
    if use_by is None:
        if category not in DEFAULT_HOURS:
            raise IntakeError(f"No default life for {category}: enter a use-by.")
        use_by = now + pd.Timedelta(hours=DEFAULT_HOURS[category])
    use_by = pd.Timestamp(use_by)
    prefix = f"SD-{now:%Y%m%d}-"
    used = intake["lot_id"][intake["lot_id"].str.startswith(prefix)].str[-3:].astype(int)
    lot_id = f"{prefix}{(used.max() if len(used) else 0) + 1:03d}"
    row = {c: "" for c in COLUMNS} | {
        "lot_id": lot_id, "source": "staff", "status": "posted", "store_id": store_id,
        "store_zip": str(store_zip), "at_warehouse": "no", "category": category, "storage": storage,
        "description": description, "lbs_est": float(lbs_est), "lbs_confirmed": None,
        "ready_at": ready_at, "pickup_by": pickup_by, "use_by": use_by,
        "hours_left_at_post": round((use_by - now) / pd.Timedelta(hours=1), 1),
        "posted_at": now, "posted_by": staff_initials, "notes": notes,
    }
    for c in TIME_COLUMNS:
        row[c] = row[c] if isinstance(row[c], pd.Timestamp) else pd.NaT
    new = intake.reset_index(drop=True)
    new.loc[len(new)] = [row[c] for c in COLUMNS]
    for c in TIME_COLUMNS:  # appending to an empty extract leaves object columns
        new[c] = pd.to_datetime(new[c])
    for c in ("lbs_est", "lbs_confirmed", "hours_left_at_post"):
        new[c] = pd.to_numeric(new[c]).astype(float)
    return new, lot_id


# ---------- closing a lot ----------

def close_lot(intake, lot_id, outcome, now, lbs_confirmed=None, reason=None):
    """Staff close a lot: outcome 'picked_up' (needs confirmed lbs), 'expired' or 'gone' (needs a reason)."""
    df = intake.copy()
    i = _index(df, lot_id)
    if df.at[i, "status"] not in OPEN_STATUSES:
        raise IntakeError(f"{lot_id} is already {df.at[i, 'status']}.")
    if outcome == "picked_up":
        if lbs_confirmed is None or float(lbs_confirmed) < 0:
            raise IntakeError("Enter the confirmed pounds from pickup.")
        df.at[i, "lbs_confirmed"] = float(lbs_confirmed)
        df.at[i, "picked_up_at"] = now
        df.at[i, "status"], df.at[i, "closed_reason"] = "picked_up", "picked_up"
    elif outcome in ("expired", "gone", "rejected"):
        if reason not in CLOSED_REASONS - {"picked_up"}:
            raise IntakeError(f"Pick a reason: {', '.join(sorted(CLOSED_REASONS - {'picked_up'}))}.")
        df.at[i, "status"], df.at[i, "closed_reason"] = outcome, reason
        if outcome == "gone" and pd.isna(df.at[i, "lbs_confirmed"]):
            df.at[i, "lbs_confirmed"] = 0.0
    else:
        raise IntakeError("Outcome must be picked_up, expired, gone or rejected.")
    return df


def _index(df, lot_id):
    hits = df.index[df["lot_id"] == lot_id]
    if len(hits) != 1:
        raise IntakeError(f"No single lot {lot_id} in the extract.")
    return hits[0]


# ---------- reporting export (a person uploads it; the app never does) ----------

def report(intake, day):
    """(lines, totals): one MealConnect-style line per picked-up lot on `day`, confirmed lbs only, plus the day's counts."""
    day = pd.Timestamp(day).normalize()
    on_day = intake[intake["posted_at"].dt.normalize() == day]
    done = on_day[(on_day["status"] == "picked_up") & on_day["lbs_confirmed"].notna()]
    lines = pd.DataFrame({
        "date": done["picked_up_at"].dt.strftime("%Y-%m-%d"),
        "store_id": done["store_id"],
        "partner_id": done["offered_partner_id"],
        "category": done["category"],
        "storage": done["storage"],
        "lbs_confirmed": done["lbs_confirmed"],
        "source": done["source"],
    }, columns=REPORT_COLUMNS)
    totals = {
        "date": f"{day:%Y-%m-%d}",
        "lots_posted": len(on_day),
        "picked_up": int((on_day["status"] == "picked_up").sum()),
        "expired": int((on_day["status"] == "expired").sum()),
        "gone": int((on_day["status"] == "gone").sum()),
        "still_open": int(on_day["status"].isin(OPEN_STATUSES).sum()),
        "lbs_skipped_dock": float(done["lbs_confirmed"].sum()),
    }
    by_cat = (done.groupby(["category", "storage"])["lbs_confirmed"].sum().reset_index()
              if len(done) else pd.DataFrame(columns=["category", "storage", "lbs_confirmed"]))
    return lines, totals, by_cat
