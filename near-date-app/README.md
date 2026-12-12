# Near-date food: the morning list

**Team:** (Moses fills in)
**Problem:** Near-date food
**Built at:** Houston Claude Code Impact Lab, December 12, 2026

## In one line

For the Retail Sourcing Coordinator: each morning, rank the pallets that must move in the next few days, suggest partners who can take each one, and draft the same-day offer messages, plus a printed sheet for the warehouse.

## Who it's for

The **Retail Sourcing Coordinator** (staff owner, with the Sourcing and Procurement manager). Today, short-life food like bread, fruit and deli meals moves on what they happen to know: which pantry can take it, who has a cooler, who hands out food tomorrow. It means a round of phone calls, and food that nobody is found for in time goes to waste. With this, they open one page at the start of the day, see what must move and why, tick a partner for each pallet, and get the messages ready to send. The warehouse lead, who has no Claude, gets a one-page printout.

## What it does

It reads the Primarius pallet export and lists food pallets with 3 or fewer days left, soonest first, with the reasons in plain words (days left and whether that is from a label or a shelf-life guess, cases already promised, not on the portal, still on the dock). It warns where "oldest first" would pull the wrong pallet because sorted boxes keep the original donation date. For each pallet it suggests up to 3 partners who can store it, have not said no to same-day offers, and hand out food before it runs out, with partners who already have a truck going today first. Staff tick one partner per pallet, Claude drafts one offer message per partner (or a call script for "call first" partners) with a Yes link and a No link, and the warehouse sheet prints what to pull, from which rack, for whom. When a partner taps Yes or No, the page records it, names the next suggested partner after a No, and shows a pounds tally. There is also a written no-code routine for bread and fruit: `docs/bread-and-fruit-routine.md`.

## How to try it

You need Python 3.12. Nothing to install. Commands below use `python3` (Mac/Linux); on Windows type `python` instead.

Drafts run `claude -p` with the Claude login of whoever runs the app. Without Claude Code signed in, the page uses a standard template and says so.

1. Go into the app folder (`cd near-date-app` in the team repo), then `python3 src/app.py` (Windows: `python src/app.py`)
2. Open http://localhost:8703
3. Tick a partner on a few pallets (for example the bread pallet PID487623), press **Draft offers for ticked partners**, then **Warehouse sheet (print)**. **Download list (CSV)** saves the list. **Restart Demo** (top right) clears your ticks and today's Same Day Saver claims.

To pretend it is another morning: `python3 src/app.py --today 2026-12-14` (or `TODAY=2026-12-14`). To try the reply links, press Draft, then open a Yes or No link from a draft in a new tab; the list shows the answer and the tally. Delete `local-data/replies.json` to clear answers. Each browser keeps its own ticks, so teammates do not reset each other.

Tests: `python3 -m unittest discover -s tests` (Windows: `python -m unittest discover -s tests`; they never call the real Claude). To see the no-Claude fallback: `CLAUDE_BIN=/nonexistent python3 src/app.py`. Help: `python3 src/app.py --help` (Windows: `python src/app.py --help`).

## What's real and what's faked

**Works today:**

- The ranked list, reasons, date warnings and partner suggestions, from the food bank's sample exports.
- Offer drafts written by Claude (`claude -p` on the staff member's own Claude login, no API key). Every number in a draft is checked against the list; if one is not there, or Claude is down, the page uses a standard template and says so.
- The printable warehouse sheet and the CSV.
- Partner Yes/No reply links: a tap is saved in `local-data/replies.json`, the pallet shows who said yes or no, after a No it names the next suggested partner, and a tally shows pounds offered and pounds with a yes. The reply page works only on the computer running the app (the links point to `localhost` unless `BASE_URL` is set), so a real partner could not open it yet.
- Per-visitor ticks and a server that handles several people at once.

**Faked or stubbed for the demo:**

- All data is the food bank's invented sample. "Today" can be set (`--today` or `TODAY`) but it only changes which day the calendar and truck sheet are read for. The sample export is a single morning, Friday 12/11/2026, so the default stays there. A new day needs a new export saved in `sample-data/`.
- **Same Day Saver tab:** the prepared food lots (`sample-data/same_day_saver.csv`) are invented by the team, not from the food bank. A partner qualifies if it has a cooler, has not said no to same-day offers, and hands out food after the food is ready and by its best-by date. Each item has one text and one claim link. Staff copy it, or press Text or Email: a window lists every partner who can take it (all ticked, with a Check all box), shows the message ready to edit, and has Send. Sample data, so Send only logs it: under the message the page notes text or email and the time, and opening the note shows who it went to. Opening the link shows the food and a form (agency name typed in, name, phone, email, delivery address, and boxes for updates by phone and by email, both ticked to start). The page never lists our partners. Submitting it claims the food, first one wins, and the staff tab shows those details with a menu to match the typed agency to a partner in our list (partners texted today first). Use made-up details in the demo. Claims are saved in `local-data/replies.json` (delete it to clear them). There is no driver dispatch: staff tell the driver. The send window says staff choose who gets it; partners carry labels (Hands out today, Near the store, Says yes to same-day), most labels first, then by partner ID. The claim page also has **Stop sending us these offers**: staff match it to a partner, who gets the same-day-optout label and is left out. **+ Add new food to send out** adds a lot by hand. The donor page `/donate` lets a donor post food with photos (shrunk in the browser, JPEG only, saved in `local-data/photos/`) and contact details; it lands on the **Donor offers** tab, whose count refreshes every 3 seconds, and **Move to Same Day Saver** turns it into a lot to text out. Restart Demo clears today's added food, donor posts and opt-outs. The Donor offers tab shows the donor page address and links the donor flyer (`docs/donor-flyer.pdf`, served at `/donor-flyer.pdf`): a QR code to the donor page plus Text it and Email it buttons. Remake it when the address changes: `python3 tools/make_donor_flyer.py https://ADDRESS/donate` (see `--help`).
- The store pickup log (`p1_store_pickups_week.csv`) is not used. The pallets already in the warehouse say what is near its date, so we left the log out to get one flow working. It could later show what is coming in tomorrow.
- Partners who hand out food most often in the next 7 days (today included) are suggested first, because staff said only a few partners can move short-life food fast. Click a partner's name to see its profile. Facility, delivery days and hours, most food per delivery and how to reach them come from `sample-data/partner_profiles.csv`, invented by the team. A partner also drops below others once its top picks pass its most food per delivery.
- A partner stops being the first suggestion once its top picks pass 60 lb per expected household for that distribution (`LBS_PER_HOUSEHOLD_CAP` in `src/nearfood.py`). 60 is a placeholder until the food bank gives a number.
- Days left is the data team's estimate, not an MCFB rule. The partners' same-day answers are invented.
- Nothing is sent. Staff copy each draft into their own email or text. A partner's reply is only captured if they tap the link; a typed email reply is not read. Staff still decide whom to offer next; the app only names the next suggestion.
- The tally counts pounds offered and pounds with a Yes, taken from free pounds on the list. It does not count pounds picked up or thrown out, so it does not yet measure waste saved.
- "Truck already going there" comes from the printed delivery sheet; the app does not check truck space or whether a truck is refrigerated.

**Data:** the official sample files, copied unchanged into `sample-data/`: `p1_inventory_on_hand.csv` (309 pallets), `shared_partners.csv` (95 partners), `shared_distribution_calendar.csv`, `p3_delivery_sheets.csv`.

## How it works

Plain rules do every number, match and ranking (`src/nearfood.py`), so the list is the same every time and can be tested. Claude does one language job: turning the approved pallets for one partner into a short, friendly offer message or call script. It gets only pallet IDs, items, case and pound counts, days left and the partner ID, no names of people. The app (`src/app.py`, Python standard library only) serves one page. Nothing writes into Primarius, and food safety calls stay with staff: pallets past their date are listed under "Staff check first" and never offered.

## What the food bank would need to use this

- A daily export drop: the morning Primarius inventory export with the same columns (pallet ID, item code, dates, days left or a label date, cases, rack, posted to portal, cases on open orders), saved into `sample-data/`, and the app started with that day's date.
- Partner reply capture: a web address partners can reach (set `BASE_URL`), or a shared sheet, so Yes and No taps do not stop at one computer.
- Owner confirmation: the Retail Sourcing Coordinator, by name, saying this is their job and that they would run it.
- The partner list with storage and a real same-day answer for each partner (today about a third are blank).
- The distribution calendar export from Airtable and the day's delivery sheet.
- The Retail Sourcing Coordinator to run it each morning, on a computer with Claude signed in.
- Answers to: which date Primarius uses for "oldest first"; who clears past-date pallets; whether 2 days is the right window; email or text for offers, and the cut-off time to make today's truck.

## What we'd build next

- Put the reply link on an address partners can open, and let staff mark the pickup, so the tally shows pounds taken and pounds thrown out and waste saved can be measured (see `docs/bread-and-fruit-routine.md`).
- Read the store pickup log to show what arrives tomorrow.

## Team

- [Name], [what you did]

Generated by claude-sonnet-5-5 · effort default · 2026-12-12 12:30 PM (CST)
