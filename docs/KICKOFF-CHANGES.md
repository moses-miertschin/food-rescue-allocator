# What changed at kickoff — read this first, Abhi

Short version: same problem, new number, new data. The plan in `docs/PLAN.md` is updated to match. Your brief (`docs/BRIEF.md`) stays as background research.

## 1. Our problem is now "Problem 1: Near-date food"
On Dec 10 the organizers renumbered and rewrote the briefs from the food bank's builder pack. "Retail pickups" (#3) became **"Near-date food" (#1)**. Today's #3 is a different problem, partner ordering.

Official repo: https://github.com/Houston-Claude-Community/impact-labs-december-2026, brief at `problems/1-near-date-food.md`.

## 2. What the new brief changed
| | Old "Retail pickups" | New "Near-date food" |
|---|---|---|
| The food | Expected store pickups, before the warehouse | Pallets already in the warehouse, with days left on each |
| The decision | Warehouse or direct? Which agency? Who drives? | Which pallets must move today, and which partner can hand each out in time? |
| Distance / trucks | Distance mattered | No locations in the data; "truck coming" = existing orders |
| User | A dispatcher | Retail Sourcing Coordinator (+ Operations) |
| Output | Recommendation + reason | Ranked offer list staff approve, message drafts, a printout for the warehouse |
| Hard rules | Truck capacity, routing elsewhere | Nothing writes into Primarius; exports only; staff make food-safety calls |

## 3. The sample data (now in `data/`, columns explained in `data/COLUMNS.md`)
- `p1_inventory_on_hand.csv`: 309 pallets, as of 6:30 AM Fri Dec 11. Every pallet already has `est_days_left`, from its label or a typical shelf life.
- `shared_partners.csv`: 95 partners, with cooler/freezer, storage pallets, families/week, and whether each can take a same-day offer.
- `shared_distribution_calendar.csv`: every distribution Dec 11–31.
- `p3_orders.csv`: existing orders, which show who already has a truck or pickup coming.
- `p1_store_pickups_week.csv`: a week of store pickups. Background only for now.

What's in it:
- 33 pallets have 1–3 days left: about 21,000 lbs, more than half refrigerated.
- 15 pallets (14,300 lbs) are at or past their date. Those are a staff food-safety call, so we flag them and don't match them.
- 31 partners distribute today, 16 Sat, 18 Mon; only about half have a cooler.
- Sorting by donation date ("oldest first") shares only 3 of its top 48 pallets with a days-left ranking. This needs a fairness check before we demo it.

## 4. Where the plan now differs from your brief
| Your brief | Plan for today | Why |
|---|---|---|
| Shelf-life / degradation model (P2) | Out of scope | The data already gives days left |
| Linear programming first | Greedy first, linprog as a stretch | Get one path working end to end by 12:00 |
| Distance in the objective | Dropped | No locations in the data |
| `src/` folder layout | `allocate.py`, `rules.py` at top level | Matches the team contract in CLAUDE.md |
| Freeze ~2:30 | Freeze 2:00, submit by 3:30 | Leaves time to record the video |

Much of your brief carries straight over: freshness ≠ safety, staff approve everything, flag rather than force a match, the oldest-first baseline, and the test scenarios.

## 5. Decisions we need from you
1. **How Claude powers it** (the submission form asks).
   - A: the app writes the offer list, and staff paste it into Claude with our prompt to draft partner messages. No new package needed.
   - B: the app calls the Claude API to draft messages, using our credits. This adds the `anthropic` package.

   Moses is leaning A.
2. **File owners:** which of `allocate.py`, `app.py`, or demo + tests is yours? Fill it in at the bottom of `CLAUDE.md`.
3. **Your brief moved** from the repo root to `docs/BRIEF.md`.

## Submitting
Form: https://forms.gle/TWQzDJJZhM32Wtwo8 (closes 3:30). Needs a public repo, a README from the official template, a list of what's real and what's faked, and a 90-second video. Judged on Impact, Works, Scale and Innovation, equally weighted.
