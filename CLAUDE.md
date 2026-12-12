# Food rescue allocator — Claude Code Impact Lab, Dec 12 — Problem 1: Near-date food (retail pickups)
Scope for today is in docs/PLAN.md. The RescueFlow brief (docs/BRIEF.md) is background research; where they differ, PLAN.md wins.
Setup: pip install -r requirements.txt
Run: streamlit run app.py
Test: pytest -q
Sync: run /sync instead of committing by hand.
Stack: Python, pandas, Streamlit. Ask before adding dependencies.
Data: data/*.csv, invented sample data from the kickoff repo, as of Fri 2026-12-11. Column meanings are in data/COLUMNS.md. Read the headers before writing code; never invent columns.
Allocation logic lives in allocate.py as pure functions.
Every assignment carries a one-sentence "reason" string, which is shown in the UI.
The 90-second demo is the deliverable. If it won't be on screen, it's low priority.
Before starting work: git pull. After anything works: commit and push with a short message.
Only edit the files your owner role lists below; ask before touching anyone else's.

## Food bank rules (from the kickoff brief)
Nothing writes into Primarius or sends anything: output lists and drafts that staff approve.
Use IDs and totals, not names. Food-safety calls and the final "where does it go" stay with staff.
Warehouse staff don't have Claude, so their part is a printout.

## Team contract — don't change without telling the team
allocate(lots_df, agencies_df) -> (assignments_df, unplaced_df)
lots_df: one row per pallet from p1_inventory_on_hand (lot_id = pallet_id); agencies_df: one row per partner from shared_partners (agency_id = partner_id). The loader adds derived columns, defined in docs/PLAN.md.
assignments_df columns: lot_id, agency_id, pounds, reason
unplaced_df columns: lot_id, pounds, why_unplaced
File owners (fill in tomorrow): rules.py + data loading (Moses), allocate.py (?), app.py (?), demo + test scenarios (?)
