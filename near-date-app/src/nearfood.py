"""Near-date food rules: plain logic, no Claude. Reads the official exports and builds the morning list."""
import csv
import os
import re
from datetime import date, timedelta

HORIZON = 3  # pallets with this many days left or fewer make the morning list
HANDOUT_DAYS = 2  # a partner counts if it hands out food today or in the next 2 days
LBS_PER_HOUSEHOLD_CAP = 60  # PLACEHOLDER: not a food bank number; Moses is asking MCFB staff
WEEK = 6  # "hands out food N times this week" counts today through today + 6
TOP = 3  # partners suggested per pallet; the rest who qualify go in "more" (Show all)
READY_MADE = "Deli / prepared"  # staff: a ready-made sandwich has about 48 hours, so it goes before bread on the same day
SAME_DAY = {"yes": (0, "said yes to same-day offers"), "call first": (1, "asks for a call first"),
            "": (2, "same-day answer not known yet")}

FILES = {
    "pallets": ("p1_inventory_on_hand.csv", ["pallet_id", "item_code", "item_description", "category", "storage", "received_date",
                "donation_date_on_record", "sorted_on", "date_on_label", "est_days_left", "est_basis",
                "cases_on_hand", "lbs", "location", "posted_to_portal", "cases_on_open_orders"]),
    "partners": ("shared_partners.csv", ["partner_id", "type", "gets_food_by", "has_cooler", "has_freezer",
                 "cold_storage_pallets", "dry_storage_pallets", "can_take_same_day_offer"]),
    "calendar": ("shared_distribution_calendar.csv", ["date", "partner_id", "distribution_type", "start_time",
                 "expected_households", "cancelled"]),
    "sheets": ("p3_delivery_sheets.csv", ["date", "driver", "stop_type", "who", "window_given"]),
}


class DataError(Exception):
    pass


def _read(folder, name, columns):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        raise DataError(f"Cannot find {name} in {folder}.")
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in columns if c not in (reader.fieldnames or [])]
        if missing:
            raise DataError(f"{name} is missing the column(s): {', '.join(missing)}.")
        return list(reader)


def load_data(folder):
    data = build(*(_read(folder, name, cols) for name, cols in FILES.values()))
    data["profiles"] = load_profiles(folder)
    return data


PROFILES = ("partner_profiles.csv", ["partner_id", "facility", "receiving_days", "receiving_hours",
                                     "max_lbs_per_delivery", "contact_by"])


def load_profiles(folder):
    """Invented partner profiles (facility, when they take deliveries, most pounds per delivery, how to reach them).
    No file means no profiles, not an error."""
    if not os.path.exists(os.path.join(folder, PROFILES[0])):
        return {}
    rows = _read(folder, *PROFILES)
    for r in rows:
        try:
            r["max_lbs_per_delivery"] = int(r["max_lbs_per_delivery"]) if r["max_lbs_per_delivery"].strip() else None
        except ValueError:
            raise DataError(f"{PROFILES[0]}: partner {r['partner_id']} has a most-pounds value that is not a number.")
    return {r["partner_id"]: r for r in rows}


def flips(data, today):
    """Distributions per partner from today through today + WEEK, not cancelled. Partners who hand out often
    can move short-life food fast (staff, 12/12/2026: only "the 10 or so" of 95 can)."""
    end, count = add_days(today, WEEK), {}
    for c in data["calendar"]:
        if today <= c["date"] <= end and c["cancelled"] != "yes":
            count[c["partner_id"]] = count.get(c["partner_id"], 0) + 1
    return count


def build(pallets, partners, calendar, sheets):
    return {"pallets": pallets, "partners": {p["partner_id"]: p for p in partners},
            "calendar": calendar, "sheets": sheets}


SAVER = ("same_day_saver.csv", ["lot_id", "date", "store_id", "store_zip", "items", "count", "lbs", "ready_at", "use_by"])


def load_saver(folder):
    """Today's prepared food lots (invented sample). No file means no lots, not an error."""
    return _read(folder, *SAVER) if os.path.exists(os.path.join(folder, SAVER[0])) else []


def saver_partners(lot, data, today, optout=()):
    """Partners who can take prepared food today, straight from the store: a cooler, not a no to same-day offers,
    and a distribution from today to the use-by date (today's must start after the food is ready).
    Partners who opted out are left out. Labels: hands out today, near the store, says yes. Ranked by how many
    labels, then partner ID. All of them, for a text blast."""
    found = []
    for c in data["calendar"]:
        a = data["partners"].get(c["partner_id"])
        if not a or a["partner_id"] in optout or c["cancelled"] == "yes" or not (today <= c["date"] <= lot["use_by"]):
            continue
        if c["date"] == today and c["start_time"] < lot["ready_at"]:
            continue
        answer = a["can_take_same_day_offer"].strip().lower()
        cold = lot.get("cold", "yes") == "yes"  # lots from the CSV are prepared food: always cold
        if (cold and a["has_cooler"] != "yes") or answer not in SAME_DAY:
            continue
        found.append((c, a, answer))
    best = {}
    for c, a, answer in sorted(found, key=lambda x: (x[0]["date"], x[0]["start_time"])):
        best.setdefault(a["partner_id"], (c, a, answer))  # each partner once, at its first distribution
    out = []
    for c, a, answer in best.values():
        near = a["zip"] == lot["store_zip"]
        reasons = [f"{c['distribution_type']} {_when(c['date'], today)} at {c['start_time']}, "
                   f"about {c['expected_households']} households"] + (["has a cooler"] if cold else []) + [SAME_DAY[answer][1]]
        if near:
            reasons.insert(1, f"same ZIP code as the store ({a['zip']})")
        labels = [t for t, on in (("Hands out today", c["date"] == today), ("Near the store", near),
                                  ("Says yes to same-day", answer == "yes")) if on]
        # staff asked: partners with the most labels first, then by partner ID
        key = (-len(labels), a["partner_id"])
        out.append((key, {"partner_id": a["partner_id"], "type": a["type"], "reasons": reasons, "labels": labels}))
    return [m for _, m in sorted(out, key=lambda x: x[0])]


def saver_text(lot, link):
    """The text message for one partner. Same words for everyone; only the claim link differs."""
    return (f"Montgomery County Food Bank, Same Day Saver: {lot['items']} ({lot['count']}, about {lot['lbs']} lb), "
            f"{'keep cold' if lot.get('cold', 'yes') == 'yes' else 'no fridge needed'}, best by {us_date(lot['use_by'])}. We pick it up at {lot.get('where') or 'the store'} at {lot['ready_at']} and drive "
            f"it straight to you today. First to claim gets it: {link}")


def us_date(iso):
    """2026-12-13 -> 12/13/2026, the way staff write dates."""
    y, m, d = iso.split("-")
    return f"{m}/{d}/{y}"


def add_days(day, n):
    return (date.fromisoformat(day) + timedelta(days=n)).isoformat()


def _plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def _enrich(row):
    p = dict(row)
    try:
        p["days_left"] = int(p["est_days_left"])
        cases, promised, lbs = int(p["cases_on_hand"]), int(p["cases_on_open_orders"] or 0), int(float(p["lbs"]))
    except ValueError:
        raise DataError(f"Pallet {p['pallet_id']}: days left, cases or pounds is not a number in the export.")
    p["cases"], p["lbs"] = cases, lbs
    p["free_cases"] = max(cases - promised, 0)
    p["free_lbs"] = round(lbs * p["free_cases"] / cases) if cases else 0
    d = p["days_left"]
    first = _days_text(d)
    if p["est_basis"] == "label" and p["date_on_label"]:
        first += f" (label date {us_date(p['date_on_label'])})"
    else:
        first += " (our guess from typical shelf life, no label date)"
    reasons = [first, f"{p['free_cases']} of {cases} cases free, the rest promised on orders"
               if p["free_cases"] < cases else f"all {cases} cases free"]
    if p["posted_to_portal"] != "yes":
        reasons.append("not on the portal, partners cannot see it")
    if p["category"] == READY_MADE:
        reasons.append("ready-made food, about 48 hours: move first")
    if p["location"] == "DOCK":
        reasons.append("still on the dock, not put away")
    p["reasons"], p["traps"], p["matches"], p["more"] = reasons, [], [], []
    return p


def _days_text(d):
    return f"{_plural(-d, 'day')} past its date" if d < 0 else ("use today" if d == 0 else f"{_plural(d, 'day')} left")


def add_traps(food):
    """Sorted boxes keep the original donation date but get a new received date, so the record hides the food's age.
    Per item code, warn when oldest-first by received date pulls a pallet with more days left than this one."""
    by_code = {}
    for p in food:
        by_code.setdefault(p["item_code"], []).append(p)
    for p in food:
        if p["sorted_on"]:
            p["traps"].append(f"Sorted box: food donated {us_date(p['donation_date_on_record'])}, "
                              f"sorted {us_date(p['sorted_on'])}. The pallet record looks newer than the food.")
        first = min(by_code[p["item_code"]], key=lambda q: (q["received_date"], q["pallet_id"]))
        if first["received_date"] < p["received_date"] and first["days_left"] > p["days_left"]:
            p["traps"].append(f"Oldest first would pull {first['pallet_id']} (received {us_date(first['received_date'])}, "
                              f"{_days_text(first['days_left'])}) before this one. "
                              + ("Pull this one first." if p["days_left"] >= 0 else "Check this one first."))


def _when(day, today):
    if day == today:
        return "today"
    return "tomorrow" if day == add_days(today, 1) else us_date(day)


def match_partners(p, data, today, load=None, given=None):
    """Partners who can store the pallet, have not said no to same-day offers, and hand out food before it runs
    out (within HANDOUT_DAYS). Partners who hand out food most often this week rank first, then a truck already going
    there today. `load` counts pallets this partner is already the top pick for; once that reaches its listed room it
    drops below partners with room. `given` counts free pounds already given to a partner as top pick; past
    LBS_PER_HOUSEHOLD_CAP a household, or past the most pounds per delivery in its profile, it drops the same way.
    All who qualify, best first."""
    load = {} if load is None else load
    given = {} if given is None else given
    last_day = add_days(today, min(HANDOUT_DAYS, p["days_left"]))
    trucks = {s["who"]: s for s in data["sheets"] if s["date"] == today and s["stop_type"] == "Delivery"}
    week, profiles = flips(data, today), data.get("profiles", {})
    handouts = {}
    for c in sorted(data["calendar"], key=lambda c: (c["date"], c["start_time"])):
        if today <= c["date"] <= last_day and c["cancelled"] != "yes":
            handouts.setdefault(c["partner_id"], c)
    found = []
    for pid, a in data["partners"].items():
        answer = a["can_take_same_day_offer"].strip().lower()
        if answer not in SAME_DAY:
            continue
        if p["storage"] == "Refrigerated" and a["has_cooler"] != "yes":
            continue
        if p["storage"] == "Frozen" and a["has_freezer"] != "yes":
            continue
        truck, c = trucks.get(pid), handouts.get(pid)
        if not c:
            continue
        reasons = []
        if truck:
            reasons.append(f"truck already going there today ({truck['driver']}, {truck['window_given']})")
        elif a["gets_food_by"].startswith("Pickup"):
            reasons.append("picks up at the MCFB dock")
        reasons.append(f"{c['distribution_type']} {_when(c['date'], today)} at {c['start_time']}, "
                       f"about {c['expected_households']} households")
        n = week.get(pid, 0)
        reasons.append(f"hands out food {_plural(n, 'time')} this week, so it can move short-life food fast"
                       if n >= 3 else f"hands out food {_plural(n, 'time')} this week")
        rank, said = SAME_DAY[answer]
        reasons.append(said)
        room = float(a["dry_storage_pallets" if p["storage"] == "Dry" else "cold_storage_pallets"] or 0)
        room_text = f"about {room:g} pallet{'' if room == 1 else 's'}"
        if p["storage"] == "Dry":
            reasons.append(f"dry room for {room_text}")
        else:
            reasons.append(f"has a {'cooler' if p['storage'] == 'Refrigerated' else 'freezer'}, cold room for {room_text}")
        households = int(c["expected_households"] or 0)
        so_far = given.get(pid, 0)
        too_much = so_far + p["free_lbs"] > LBS_PER_HOUSEHOLD_CAP * households
        if too_much:
            reasons.append(f"already offered about {so_far:,} lb for about {households} households today" if so_far
                           else f"this pallet (about {p['free_lbs']:,} lb) is a lot for about {households} households")
        cap = (profiles.get(pid) or {}).get("max_lbs_per_delivery")
        over_cap = cap is not None and so_far + p["free_lbs"] > cap
        if over_cap:
            reasons.append(f"its profile says it takes up to about {cap:,} lb per delivery")
        full = load.get(pid, 0) >= room or too_much or over_cap
        found.append(((full, -n, not truck, rank, c["date"], -int(c["expected_households"] or 0), pid),
                      {"partner_id": pid, "type": a["type"], "same_day": answer or "not known",
                       "truck": f"{truck['driver']}, {truck['window_given']}" if truck else "",
                       "dock": a["gets_food_by"].startswith("Pickup"),
                       "reasons": reasons}))
    return [m for _, m in sorted(found, key=lambda x: x[0])]


def morning_list(data, day, horizon=HORIZON):
    """Past-date pallets go to staff_check (never offered); 0..horizon days left go to move, soonest first."""
    food = [_enrich(r) for r in data["pallets"] if r["est_days_left"].strip()]
    add_traps(food)
    staff_check = sorted((p for p in food if p["days_left"] < 0), key=lambda p: (p["days_left"], p["pallet_id"]))
    move = sorted((p for p in food if 0 <= p["days_left"] <= horizon),
                  key=lambda p: (p["days_left"], p["category"] != READY_MADE, -p["free_lbs"], p["pallet_id"]))
    load, given = {}, {}
    for p in move:
        if not p["free_cases"]:
            p["no_match"] = "All cases are already promised on orders. Nothing left to offer."
            continue
        every = match_partners(p, data, day, load, given)
        p["matches"], p["more"] = every[:TOP], every[TOP:]
        if p["matches"]:
            top = p["matches"][0]["partner_id"]
            load[top] = load.get(top, 0) + 1
            given[top] = given.get(top, 0) + p["free_lbs"]
        if not p["matches"]:
            p["no_match"] = ("No partner found who can store it, has not said no to same-day offers, and hands out "
                             "food before it runs out. Try a mobile market or another food bank.")
    label = f"{date.fromisoformat(day).strftime('%A')} {us_date(day)}"
    return {"day": day, "day_label": label, "horizon": horizon, "staff_check": staff_check, "move": move}


def group_offers(listing, data, approvals):
    """Staff ticks (pallet -> partner) grouped into one offer per partner, in list order, plus room warnings.
    Only pallets on the morning list and partners suggested for them; past-date pallets are never offered."""
    if not approvals:
        raise DataError("Tick a partner on at least one pallet first.")
    on_list = {p["pallet_id"]: p for p in listing["move"]}
    chosen = {}
    for a in approvals:
        if not isinstance(a, dict):
            raise DataError("Each tick must name a pallet and a partner.")
        pid, partner_id = str(a.get("pallet_id", "")), str(a.get("partner_id", ""))
        p = on_list.get(pid)
        if not p:
            raise DataError(f"{pid} is not on the morning list, so it cannot be offered.")
        if partner_id not in [m["partner_id"] for m in p["matches"] + p["more"]]:
            raise DataError(f"{partner_id} is not a suggested partner for {pid}.")
        if pid in chosen:
            raise DataError(f"{pid} is ticked for more than one partner. Pick one.")
        chosen[pid] = partner_id
    groups, warnings = {}, []
    for p in listing["move"]:
        if p["pallet_id"] in chosen:
            partner_id = chosen[p["pallet_id"]]
            match = next(m for m in p["matches"] + p["more"] if m["partner_id"] == partner_id)
            g = groups.setdefault(partner_id, {"partner_id": partner_id, "type": match["type"], "truck": match["truck"],
                                               "dock": match["dock"],
                                               "kind": "call script" if match["same_day"] == "call first" else "message",
                                               "pallets": []})
            g["pallets"].append(p)
    for g in groups.values():
        a = data["partners"][g["partner_id"]]
        cold = sum(p["storage"] != "Dry" for p in g["pallets"])
        dry = len(g["pallets"]) - cold
        for n, kind, room in ((cold, "cold", a["cold_storage_pallets"]), (dry, "dry", a["dry_storage_pallets"])):
            if n and n > float(room or 0):
                warnings.append(f"{g['partner_id']}: {n} {kind} pallets approved, but its listed {kind} room is about "
                                f"{float(room or 0):g}. Check with them before sending.")
    return list(groups.values()), warnings


def _how(g):
    if g["truck"]:
        return f"can go on today's delivery ({g['truck']})"
    return "ready to pick up at our dock today" if g["dock"] else "we will set up delivery with you"


def _line(p):
    return (f"{p['pallet_id']}: {p['item_description']}, {p['free_cases']} cases (about {p['free_lbs']} lb), "
            f"{p['storage'].lower()}, {_days_text(p['days_left'])}")


def offer_facts(g, day):
    """Everything Claude may use. Every number in a draft must appear here."""
    return (f"Today is {us_date(day)}. Partner {g['partner_id']} ({g['type']}). How it reaches them: {_how(g)}.\n"
            f"Offer: {_plural(len(g['pallets']), 'pallet')}.\n"
            + "\n".join(_line(p) for p in g["pallets"])
            + "\nTo say yes: reply YES with the pallet IDs they want, or NO. First yes gets it.")


def template_offer(g, day):
    lines = "\n".join(f"- {_line(p)}" for p in g["pallets"])
    if g["kind"] == "call script":
        return (f"Call script for {g['partner_id']} (asked for a call first), {us_date(day)}\n\n"
                f"1. Say: This is the Montgomery County Food Bank. We have food that needs to go out in the next few days. "
                f"Could you use any of it?\n2. Offer:\n{lines}\n"
                f"3. How it gets there: {_how(g).replace('ready to pick up', 'ready for you to pick up')}.\n"
                f"4. Write down which pallet IDs they say yes to. First yes gets it.")
    return (f"Hello from the Montgomery County Food Bank. We have food that needs to go out in the next few days "
            f"and thought of you. Can you use any of it?\n\n{lines}\n\n"
            f"How it gets to you: {_how(g)}.\n\n"
            f"To take it, reply YES with the pallet IDs you want (for example: YES {g['pallets'][0]['pallet_id']}). "
            f"Reply NO if today does not work. First yes gets it.")


def numbers_ok(text, facts):
    """Every number in the draft must appear in the facts it was given."""
    # Read "1,200" and "41.5" as one number each, so an invented 1,200 cannot pass on the strength of 1 and 200.
    nums = lambda s: {n.replace(",", "") for n in re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", s)}
    text = re.sub(r"(?m)^\s*\d{1,2}[.)]\s", "", text)  # call-script step numbers are not facts
    return nums(text) <= nums(facts)
