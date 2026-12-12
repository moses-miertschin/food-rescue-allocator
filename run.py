"""One command: python run.py

Reads the exports in data/, matches near-date pallets to partners, and writes
deliverable/offers_approved.csv for a staff member to review. Nothing is sent and
nothing is written to Primarius: staff fill in the staff_approved column.
"""
from pathlib import Path

from allocate import allocate
from load import load_agencies, load_lots

OUT = Path("deliverable/offers_approved.csv")


def main():
    lots, agencies = load_lots(), load_agencies()
    assignments, unplaced = allocate(lots, agencies)

    out = assignments.copy()
    out["staff_approved"] = ""  # staff write yes/no; nothing goes out without it
    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False)

    print(f"{len(lots)} pallets in the export")
    print(f"  placed:   {len(assignments)} pallets, {assignments['pounds'].sum():,} lbs")
    print(f"  unplaced: {len(unplaced)} pallets")
    for why, n in unplaced["why_unplaced"].str.split(":").str[0].value_counts().items():
        print(f"    {why}: {n}")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
