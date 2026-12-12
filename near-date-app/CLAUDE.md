# Track 3: Near-date food (official problem 1)

Track of the Houston Claude Code Impact Lab for the Montgomery County Food Bank. Shared rules: ../CLAUDE.md. The official brief overrides this file: ../00-shared/official-repo/problems/1-near-date-food.md

## The one flow
The Retail Sourcing Coordinator's morning list: Primarius pallet export (6:30 AM Fri 12/11/2026) in, ranked list of pallets that must move with reasons (including the sorted-box "oldest first" date trap), suggested partners per pallet, staff approve, Claude drafts the same-day offer message per partner, one-page warehouse sheet for the warehouse lead. See docs/spec.md, docs/grill.md, GLOSSARY.md.

## Hard limits (from the brief)
- Nothing writes into Primarius. Data arrives as exports.
- Food safety calls and the final "where it goes" stay with staff. Past-date pallets are never offered.
- IDs and totals only into Claude. Meal Connect entry is out of scope.

## Data
Official CSVs copied byte-for-byte into sample-data/ (do not edit them). "Today" is 2026-12-11 from a date string, never the clock or UTC.

## Stack
Python 3.12 stdlib. `python3 src/app.py` serves http://localhost:8703. Rules in src/nearfood.py (no Claude). Claude via `claude -p` on the subscription with a template fallback. Tests: `python3 -m unittest discover -s tests`. Keep the warm theme CSS between the THEME markers in src/index.html.
