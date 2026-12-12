# Design grill: Track 3, Near-date food (official problem 1)

Self-answered on event day (12/12/2026) against the official brief (`00-shared/official-repo/problems/1-near-date-food.md`) and the official data (`00-shared/official-repo/data/`). The brief overrides anything older in this folder.

Tags: [brief] said in the official brief or data README. [data] counted in the official CSVs. [assumption] our guess. [ASK STAFF] a question for the food bank staff in the room.

## 1. Who is this for?
Q: One real person.
A: The Retail Sourcing Coordinator, first thing in the morning. They know which pallets are close to date and which partners can take food fast, but it lives in their head. [brief] The Operations and Inventory manager's warehouse leads get a printout, because they do not have Claude. [brief]
Staff owner: Retail Sourcing Coordinator (with the Sourcing and Procurement manager). [ASK STAFF: is that the right owner?]

## 2. Which ONE flow?
Q: The brief lists six angles. Which one path do we build end to end?
A: The morning list, all the way to a sent-ready message: pallet export in, ranked list of pallets that must move with the reason, suggested partners per pallet, staff approve, Claude drafts the same-day offer per partner, plus one printed page for the warehouse lead. The date trap and the printout ride along on the same list. The "no code" bread-and-fruit system design and Meal Connect entry are out (MCFB has its own Meal Connect project). [brief]

## 3. What goes in?
Q: Which exports, and do they exist today?
A: Four files, all exports that exist today: `p1_inventory_on_hand.csv` (Primarius pallet export, 6:30 AM Fri 12/11), `shared_partners.csv` (storage and same-day answer), `shared_distribution_calendar.csv` (Airtable schedule), `p3_delivery_sheets.csv` (today's printed truck sheets, to see which partners already have a truck coming). The store pickup log is not needed for this flow. [brief, data]

## 4. What does "must move in the next few days" mean?
Q: Which pallets make the morning list?
A: Food pallets with 3 or fewer days left (`est_days_left`), counted from the morning of Fri 12/11. That is 48 pallets: 35 with 0 to 3 days left and 13 already past their date. [data] Non-food (diapers, hygiene) has no date and never shows. [data]
`est_days_left` is the data team's estimate, from the label date when there is one (157 pallets) or from a typical shelf life for the category (142). The list says which, because a shelf-life guess is weaker than a label. [brief: "Not an MCFB rule"]

## 5. Pallets already past their date
Q: Do we offer them?
A: No. Food safety calls stay with staff. [brief] They go in a separate "Staff check first" box at the top of the list and the printout (13 pallets, for example frozen meals 2 to 10 days past a best-by label, and a sweet potato pallet 22 days past). Nothing is offered until a person clears it. [data]
[ASK STAFF: who makes that call today, and is a best-by date on frozen food handled differently from a use-by date on deli food?]

## 6. How is the list ranked?
Q: What goes first?
A: Fewest days left first, then most free pounds (pounds not already promised on open orders). Each row says why in plain words: days left and where that number came from, cases free versus promised, "not on the portal, partners cannot see it" (47 pallets are unposted), "still on the dock" (10 pallets). [data]

## 7. The "oldest first" date trap
Q: What exactly goes wrong?
A: When volunteers sort a mixed pallet (item M5500) into boxes (item M3000), the box gets a new pallet and a new received date, but keeps the original donation date. [brief] So the record does not say how old the food is at a glance. In the export, 14 sorted pallets were received/sorted 1 to 3 days after the food was donated. [data]
Our check, per item code: "oldest first" by received date (the date the pallet record shows) versus fewest days left. Where they disagree, the list says "Oldest first would pull PID A first, but PID B runs out sooner." Every sorted pallet also carries the plain flag "Sorted box: food donated 12/06, sorted 12/09."
[ASK STAFF: which date does Primarius use when a picker asks for oldest first? Received date, donation date, or the label?]

## 8. Who could take a pallet? (the match)
Q: Which partners do we suggest?
A: A partner shows as a match for a pallet only if all of these hold [assumption, from brief questions]:
- It can store it: cooler for refrigerated, freezer for frozen, any for dry. [data: has_cooler, has_freezer]
- It has not said no to same-day offers. "yes" ranks above "call first", which ranks above blank (nobody knows, the real situation). "no" is left out. [brief, data]
- It hands out food in time: a distribution (not cancelled) today or in the next two days, and before the pallet's date runs out. A truck alone is not enough: a deli pallet with 0 days left that sits at a pantry until Tuesday still goes to waste. [brief]
Ranked by: truck already going there today, then same-day answer, then the soonest distribution, then more households expected. Once a partner is the top pick for as many pallets as its listed room, it drops below partners with room, so one pantry is not suggested for everything. Top 3 per pallet, each with its reasons ("truck already going today, Driver B, 07:00 to 09:00", "pantry day tomorrow at 10:00, about 60 households", "has a cooler, room for about 2 cold pallets").
[ASK STAFF: is "distributes in 2 days" the right window for bread? Do mobile markets take near-date food on the day?]

## 9. Trucks already going there
Q: Where does truck info come from?
A: Today's printed delivery sheet as data (`p3_delivery_sheets.csv`, 11 deliveries on 12/11, drivers A to D, morning windows). The export is from 6:30 AM, before the first window, so a pallet could still be added to a truck that is going anyway. The sheet does not name the truck or say if it is refrigerated. [data] So the app says "a truck is already going there" and leaves loading and cold-truck calls to the Transportation Supervisor. [assumption]

## 10. How does a staff member approve?
Q: What does "approve" look like?
A: On each pallet row, a tick next to the suggested partner. Staff pick one partner per pallet, or none. Nothing is sent and nothing is written to Primarius. [brief] The app warns if staff approve more cold or frozen pallets to one partner than its listed room, but staff decide.

## 11. How does a partner hear about it and say yes?
Q: Without a round of phone calls?
A: One message per partner, listing every pallet offered to them: item, cases, pounds, days left, how it reaches them (on today's truck, or pick up at the dock). The partner replies "YES" with the pallet IDs they want, or "NO". First yes gets it. Staff send it by email or text from their own account (the app only drafts). [assumption]
For partners marked "call first", the draft is a short call script instead of a message. [assumption]
[ASK STAFF: email or text? How late in the day can a yes still make the truck?]

## 12. What does Claude do, and what must it not?
Q: Where is Claude?
A: Claude writes the offer message to each partner from the facts the rules picked (pallets, cases, pounds, days left, truck). Rules do every number, every match and every rank. The app checks that each number in Claude's draft appears in the facts it was given; if not, or if Claude is down, it uses a plain template and says so. Claude gets only IDs, items and totals, no names of people. [brief: IDs not names]

## 13. What comes out that is usable on Monday?
Q: Output?
A: (1) The ranked list on screen and as a CSV. (2) The message drafts, ready to copy. (3) One printed page for the warehouse lead: which pallets to pull, from which rack, for which partner and truck, plus the "staff check first" pallets and the oldest-first warnings. [brief]

## 14. What is "today"?
A: Fri 12/11/2026, the morning of the export, built from the local date string. Not the real clock.

## 15. What is faked?
A: All data is the food bank's invented sample. The same-day answers are invented. Days left are the data team's estimate. The partner's reply is not built (staff read replies in their own inbox). No real sending.

## Questions for food bank staff in the room
1. Is the Retail Sourcing Coordinator the right owner for this?
2. Which date does Primarius use for "oldest first" picking?
3. Who clears a pallet that is past its date, and are frozen best-by dates treated differently?
4. Is "distributes within 2 days" the right window? Do mobile markets take near-date food?
5. Email or text for same-day offers? What is the cut-off time for a yes to make today's truck?
6. How much short-life food goes to waste today (to measure against)?

Generated by claude-opus-5-5 · effort default · 2026-12-12 10:05 AM (CST)
