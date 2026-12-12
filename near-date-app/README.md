# Near-date food: the morning list

**Team:** [team name]
**Problem:** Near-date food
**Built at:** Houston Claude Code Impact Lab, December 12, 2026

## In one line

For the Retail Sourcing Coordinator: each morning, rank the pallets that must move in the next few days, suggest partners who can take each one, and draft the same-day offer messages, plus a printed sheet for the warehouse.

## Who it's for

The **Retail Sourcing Coordinator** (staff owner, with the Sourcing and Procurement manager). Today, short-life food like bread, fruit and deli meals moves on what they happen to know: which pantry can take it, who has a cooler, who hands out food tomorrow. It means a round of phone calls, and food that nobody is found for in time goes to waste. With this, they open one page at the start of the day, see what must move and why, tick a partner for each pallet, and get the messages ready to send. The warehouse lead, who has no Claude, gets a one-page printout.

## What it does

It reads the Primarius pallet export and lists food pallets with 3 or fewer days left, soonest first, with the reasons in plain words (days left and whether that is from a label or a shelf-life guess, cases already promised, not on the portal, still on the dock). It warns where "oldest first" would pull the wrong pallet because sorted boxes keep the original donation date. For each pallet it suggests up to 3 partners who can store it, have not said no to same-day offers, and hand out food before it runs out, with partners who already have a truck going today first. Staff tick one partner per pallet, Claude drafts one offer message per partner (or a call script for "call first" partners), and the warehouse sheet prints what to pull, from which rack, for whom.

## How to try it

You need Python 3.12 and the Claude Code app signed in (for the drafts). Nothing to install.

1. `cd 03-retail-pickups` then `python3 src/app.py`
2. Open http://localhost:8703
3. Tick a partner on a few pallets (for example the bread pallet PID487623), press **Draft offers for ticked partners**, then **Warehouse sheet (print)**. **Download list (CSV)** saves the list. **Start over** clears the ticks.

Tests: `python3 -m unittest discover -s tests` (they never call the real Claude). To see the no-Claude fallback: `CLAUDE_BIN=/nonexistent python3 src/app.py`. Help: `python3 src/app.py --help`.

## What's real and what's faked

**Works today:**

- The ranked list, reasons, date warnings and partner suggestions, from the food bank's sample exports.
- Offer drafts written by Claude (`claude -p` on the staff member's own Claude login, no API key). Every number in a draft is checked against the list; if one is not there, or Claude is down, the page uses a standard template and says so.
- The printable warehouse sheet and the CSV.

**Faked or stubbed for the demo:**

- All data is the food bank's invented sample. "Today" is fixed at Friday 12/11/2026, the morning of the export.
- Days left is the data team's estimate, not an MCFB rule. The partners' same-day answers are invented.
- Nothing is sent. Staff copy each draft into their own email or text. Partner replies are not read by the app.
- "Truck already going there" comes from the printed delivery sheet; the app does not check truck space or whether a truck is refrigerated.

**Data:** the official sample files, copied unchanged into `sample-data/`: `p1_inventory_on_hand.csv` (309 pallets), `shared_partners.csv` (95 partners), `shared_distribution_calendar.csv`, `p3_delivery_sheets.csv`.

## How it works

Plain rules do every number, match and ranking (`src/nearfood.py`), so the list is the same every time and can be tested. Claude does one language job: turning the approved pallets for one partner into a short, friendly offer message or call script. It gets only pallet IDs, items, case and pound counts, days left and the partner ID, no names of people. The app (`src/app.py`, Python standard library only) serves one page. Nothing writes into Primarius, and food safety calls stay with staff: pallets past their date are listed under "Staff check first" and never offered.

## What the food bank would need to use this

- A morning Primarius inventory export with the same columns (pallet ID, item code, dates, days left or a label date, cases, rack, posted to portal, cases on open orders), saved into `sample-data/`.
- The partner list with storage and a real same-day answer for each partner (today about a third are blank).
- The distribution calendar export from Airtable and the day's delivery sheet.
- The Retail Sourcing Coordinator to run it each morning, on a computer with Claude signed in.
- Answers to: which date Primarius uses for "oldest first"; who clears past-date pallets; whether 2 days is the right window; email or text for offers, and the cut-off time to make today's truck.

## What we'd build next

- A simple way for partners to say yes (a reply link or a shared sheet) that updates the list, so the second partner is offered what the first one turned down.
- A short daily tally of pounds offered, taken and thrown out, to measure waste before and after.

## Team

- [Name], [what you did]

Generated by claude-opus-5-5 · effort medium · 2026-12-12 10:11 AM (CST)
