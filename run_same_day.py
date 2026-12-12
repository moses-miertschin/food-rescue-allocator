"""Same-day intake: python run_same_day.py [--now 2026-12-12T14:00] [--intake PATH]

Reads our same-day intake extract (default: local-data/same_day_intake.csv if present, else the sample in data/),
suggests a nearby partner + backup for each reviewed lot, and writes to deliverable/:
  same_day_offers.csv   every open lot, top partner, backup, reason, and a draft for staff to approve and send
  same_day_report.csv   picked-up lots, confirmed pounds only, MealConnect receipt shape (a person uploads it)
--review LOT_ID:INITIALS records a staff review in our extract (local-data/, never the committed sample).
Nothing is sent, and nothing is written to Primarius. `now` defaults to the demo time, never the clock.
"""
import argparse
from pathlib import Path

import pandas as pd

import same_day as sd

DEMO_NOW = "2026-12-12T14:00"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", default=DEMO_NOW)
    ap.add_argument("--intake", default=None)
    ap.add_argument("--review", action="append", default=[], metavar="LOT_ID:INITIALS",
                    help="staff review a posted lot (saved to the extract), e.g. SD-20261212-005:AR")
    args = ap.parse_args()
    now = pd.Timestamp(args.now)
    path = Path(args.intake or ("local-data/same_day_intake.csv" if Path("local-data/same_day_intake.csv").exists()
                                else "data/same-day-intake-sample.csv"))

    intake = sd.read_intake(path)
    if args.review:
        for item in args.review:
            lot_id, initials = item.split(":")
            intake = sd.review(intake, lot_id, initials, now)
        if path.name == "same-day-intake-sample.csv":
            path = Path("local-data/same_day_intake.csv")  # never overwrite the committed sample
            path.parent.mkdir(exist_ok=True)
        sd.write_intake(intake, path)
        print(f"Saved staff review to {path}.")
    partners = pd.read_csv("data/shared_partners.csv")
    calendar = pd.read_csv("data/shared_distribution_calendar.csv")
    zips = pd.read_csv("data/shared_zip_codes.csv")

    rows = []
    for _, lot in sd.open_lots(intake, now).iterrows():
        row = {"lot_id": lot["lot_id"], "status": lot["status"], "location": lot["location"],
               "category": lot["category"], "storage": lot["storage"], "lbs_est": lot["lbs_est"],
               "hours_left": lot["hours_left"], "pickup_by": f"{lot['pickup_by']:%Y-%m-%d %H:%M}",
               "top_partner": "", "backup_partner": "", "reason": lot["why_not_offerable"], "draft": "",
               "staff_approved": ""}
        if lot["offerable"]:
            ranked = sd.rank_partners(lot, partners, calendar, zips, now)
            if not ranked:
                row["reason"] = "No match: no partner near enough can take it before its use-by. Staff decide: our truck or let it go."
            else:
                top, backup = ranked[0], (ranked[1] if len(ranked) > 1 else None)
                reply_by = min(now + pd.Timedelta(hours=1), lot["pickup_by"])
                row |= {"top_partner": top["partner_id"], "backup_partner": backup["partner_id"] if backup else "",
                        "reason": top["reason"],
                        "draft": sd.offer_draft(lot, top["partner_id"], backup and backup["partner_id"], reply_by)}
        rows.append(row)

    out = Path("deliverable")
    pd.DataFrame(rows).to_csv(out / "same_day_offers.csv", index=False)
    lines, totals, _ = sd.report(intake, now)
    lines.to_csv(out / "same_day_report.csv", index=False)

    print(f"Read {len(intake)} lots from {path} as of {now:%a %b %d %H:%M}.")
    for r in rows:
        who = f"-> {r['top_partner']} (backup {r['backup_partner'] or 'none'})" if r["top_partner"] else ""
        print(f"  {r['lot_id']}  {r['hours_left']:>5.1f} h left  {r['location']:<24} {who}\n      {r['reason']}")
    print(f"Today: {totals['lots_posted']} posted, {totals['picked_up']} picked up, {totals['expired']} expired, "
          f"{totals['gone']} gone; {totals['lbs_skipped_dock']:g} lbs skipped the dock (confirmed).")
    print("Wrote deliverable/same_day_offers.csv and deliverable/same_day_report.csv. Staff approve and send each draft themselves.")


if __name__ == "__main__":
    main()
