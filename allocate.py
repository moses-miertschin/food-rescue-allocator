"""Pallet-to-partner matching. Pure functions only: no file reads, no writes, no sending.

Rule: shortest days-left first. Each near-date pallet goes to the eligible partner that
distributes soonest (ties: more families per week, then partner ID). Eligible means the
partner's storage fits, it has a pallet of that space left, it hasn't said no to unplanned
loads, and its next distribution is before the pallet's estimated date.
"""
import pandas as pd

import rules

ASSIGNMENT_COLUMNS = ["lot_id", "agency_id", "pounds", "reason"]
UNPLACED_COLUMNS = ["lot_id", "pounds", "why_unplaced"]


def _day(ts):
    return f"{ts:%a %b} {ts.day}"


def _plural(n):
    return f"{n:g} day" if n == 1 else f"{n:g} days"


def allocate(lots_df, agencies_df):
    space = {a.agency_id: {"cold": float(a.cold_storage_pallets), "dry": float(a.dry_storage_pallets)}
             for a in agencies_df.itertuples()}
    assignments, unplaced = [], []

    def skip(lot, why):
        unplaced.append({"lot_id": lot.lot_id, "pounds": lot.pounds, "why_unplaced": why})

    for lot in lots_df.sort_values(["est_days_left", "lot_id"], na_position="last").itertuples():
        days = lot.est_days_left
        if pd.isna(days):
            skip(lot, "No date estimate: the export has no days-left estimate for it (non-food or mixed goods), so it isn't treated as near-date.")
            continue
        if rules.is_past_date(days):
            skip(lot, f"Past date: it has {_plural(days)} left by the estimate, so staff must make the food-safety call before it goes anywhere.")
            continue
        if days > rules.URGENT_DAYS:
            skip(lot, f"Not near-date: it has {_plural(days)} left, more than the {rules.URGENT_DAYS}-day window, so it stays in normal portal ordering.")
            continue
        if lot.pounds <= 0:
            skip(lot, "Fully promised: every case is already on open orders, so there is nothing left to offer.")
            continue

        kind = rules.space_kind(lot.storage)
        candidates = [
            a for a in agencies_df.itertuples()
            if rules.storage_fits(lot.storage, a)
            and space[a.agency_id][kind] >= 1
            and a.can_take_same_day_offer != "no"
            and pd.notna(a.next_distribution_date)
            and a.next_distribution_date < lot.expiry_date
        ]
        if not candidates:
            skip(lot, f"No eligible partner: no partner with {rules.space_words(lot.storage)} left distributes before {_day(lot.expiry_date)}, when this pallet's estimate runs out.")
            continue

        best = min(candidates, key=lambda a: (a.next_distribution_date, -a.families_per_week, a.agency_id))
        space[best.agency_id][kind] -= 1
        assignments.append({
            "lot_id": lot.lot_id,
            "agency_id": best.agency_id,
            "pounds": lot.pounds,
            "reason": (f"{best.agency_id} ({best.type.lower()}) distributes {_day(best.next_distribution_date)} "
                       f"and has {rules.space_words(lot.storage)}, and this {lot.storage.lower()} pallet of "
                       f"{lot.item_description.strip()} has {_plural(days)} left, until {_day(lot.expiry_date)}."),
        })

    return (pd.DataFrame(assignments, columns=ASSIGNMENT_COLUMNS),
            pd.DataFrame(unplaced, columns=UNPLACED_COLUMNS))
