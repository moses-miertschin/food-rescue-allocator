# Spec: The morning near-date list

Status: ready-for-agent. Source: docs/grill.md (12/12/2026), official brief problem 1.

## Problem Statement

Every morning the Retail Sourcing Coordinator has to find the pallets in the warehouse that will go bad in the next few days and get them to partners who can hand them out in time. Partners order up to two weeks ahead on the portal and orders are processed 48 hours out, so bread, fruit and deli food cannot wait for the normal order cycle. Today this runs on what staff happen to know and a round of phone calls. Sorted boxes keep the original donation date, so "oldest first" can pull the wrong pallet. When no one is found in time, food is thrown out.

## Solution

A small local page the coordinator opens in the morning. It reads the Primarius pallet export plus the partner list, the distribution calendar and today's delivery sheet. It shows:

1. "Staff check first": pallets already past their date. Never offered by the app.
2. The morning list: food pallets with 0 to 3 days left, fewest first, each with plain reasons, including "oldest first" warnings.
3. Under each pallet, up to 3 suggested partners with the reasons they fit (truck already going today, distributes today or tomorrow, cooler or freezer, said yes to same-day offers).

The coordinator ticks one partner per pallet. The page groups the approvals by partner and Claude drafts one offer message per partner (or a call script for "call first" partners), with a plain reply-YES instruction. A one-page warehouse sheet prints the approved pulls for the warehouse lead. The list also downloads as a CSV. Nothing is sent and nothing goes into Primarius.

## User Stories

1. As the Retail Sourcing Coordinator, I want the pallets with 3 or fewer days left listed fewest-days-first, so that I start with what spoils soonest.
2. As the coordinator, I want each pallet's reason in plain words (days left and whether that came from a label or a shelf-life guess), so that I know how much to trust it.
3. As the coordinator, I want to see free cases versus cases already promised on orders, so that I only offer what is not spoken for.
4. As the coordinator, I want pallets not on the portal and pallets still on the dock called out, so that I catch food partners cannot see.
5. As the coordinator, I want past-date pallets set apart under "Staff check first" and never suggested, so that food safety stays a staff call.
6. As the coordinator, I want a warning when "oldest first" by received date would pull a different pallet than the one running out soonest, so that sorted boxes do not get left behind.
7. As the coordinator, I want sorted boxes labelled with their original donation date and sort date, so that I see how old the food really is.
8. As the coordinator, I want up to 3 partners suggested for each pallet, so that I do not have to remember who can take what.
9. As the coordinator, I want suggestions to leave out partners with no cooler for cold food, no freezer for frozen food, or who said no to same-day offers, so that I do not offer food they cannot take.
10. As the coordinator, I want partners with a truck already going there today ranked first, with driver and window, so that extra food rides along for free.
11. As the coordinator, I want partners distributing before the pallet runs out ranked up, with day, time and households, so that food reaches families while good.
12. As the coordinator, I want partners whose same-day answer is unknown still shown but marked "nobody knows yet", so that I can find new outlets.
13. As the coordinator, I want to tick one partner per pallet, so that the final "where it goes" is my decision.
14. As the coordinator, I want a warning when I approve more cold or frozen pallets to a partner than its listed room, so that I do not overload a small pantry.
15. As the coordinator, I want one offer message per partner listing all their pallets, so that a partner gets one message, not five.
16. As the coordinator, I want each message to say how to say yes (reply YES with the pallet IDs), so that partners answer without a round of calls.
17. As the coordinator, I want "call first" partners to get a short call script instead, so that I respect how they asked to be reached.
18. As the coordinator, I want the drafts written by Claude to use only the numbers from the list, so that I never send a wrong case count.
19. As the coordinator, I want a plain template draft when Claude is down, with a note saying so, so that the morning still works.
20. As a warehouse lead without Claude, I want a one-page printout of which pallets to pull, from which rack, for which partner and truck, so that I can work from paper.
21. As a warehouse lead, I want the "staff check first" pallets and oldest-first warnings on the same page, so that I do not ship or skip the wrong pallet.
22. As the Sourcing and Procurement manager, I want the morning list as a CSV, so that I can keep it or share it on Monday.
23. As a judge or staff member, I want the page to say it runs on sample data and what is invented, so that nobody mistakes it for live data.

## Implementation Decisions

- Rules module (no Claude, no web): loads the four CSVs from one folder, raising a clear error naming any missing file or column; builds the morning list for a given day string and horizon (3 days); finds date traps per item code; matches partners per pallet; groups approvals by partner with room warnings; builds offer facts and a template message; checks Claude's numbers against the facts.
- Morning list rules: skip rows with blank days left (non-food). Below 0 goes to "staff check first". 0 to 3 goes on the list, sorted by days left, then free pounds descending. Free cases = on hand minus on open orders (never below 0); free pounds pro-rated from pallet pounds.
- Date trap: per item code, the "oldest first" pick is the pallet with the earliest received date; the soonest is the one with fewest days left. Flag when the oldest-first pick has a strictly earlier received date and more days left than the soonest, and the soonest is on the list or in staff check.
- Match rules: storage fits (cooler for refrigerated, freezer for frozen); same-day answer not "no"; and a non-cancelled distribution from today through the earlier of today+2 and the pallet's last good day. Rank: partners already the top pick for as many pallets as their listed room go last; then truck today (delivery stop on today's sheet), then same-day yes, call first, unknown, then earliest distribution, then households. Top 3 shown; "Show all N partners" opens the rest who qualify, same order, and any can be ticked.
- Room warning: count approved refrigerated plus frozen pallets per partner against `cold_storage_pallets`, and dry against `dry_storage_pallets`.
- Web app keeps the existing Python stdlib single-threaded server, port 8703, JSON routes: list (GET), approve-and-draft (POST with pallet to partner pairs), warehouse sheet (GET HTML, last approvals), CSV (GET), reset (POST). State holds the last approvals.
- Claude call: `claude -p` with no user settings and no saved session, run from a temp folder, 60 s timeout. One call per partner draft. Reply accepted only if every number in it is in the facts; otherwise the template is used with a note.
- "Today" is the string 2026-12-11 everywhere. Dates are compared as ISO strings or `date.fromisoformat`, never via UTC.

## Testing Decisions

- Test external behaviour at the highest seam: the rules module's public functions on small hand-built rows, and the app's `handle(state, method, path, body)` function with Claude replaced by a stand-in (prior art: the old tests in this folder used the same seam).
- One smoke test loads the real official files and checks known counts (48 pallets at 3 days or less, 13 past date, PID487623 bread on the list).
- Tests never call real Claude. The real call is checked by hand once against the running app.

## Out of Scope

- Meal Connect entry (MCFB has its own project). Store pickup log. Writing to Primarius or the portal. Actually sending messages or reading partner replies. Truck loading and cold-truck assignment. The no-code bread and fruit system design. Pallets with more than 3 days left.

## Further Notes

- Questions for staff are listed at the end of docs/grill.md.

Generated by claude-opus-5-5 · effort default · 2026-12-12 10:10 AM (CST)
