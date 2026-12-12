# Kickoff notes — Dec 12, 2026

Notes taken at the kickoff. **We are building Problem 1 (Near-date food), not Problem 3.** The hard constraints and the organization overview apply to every problem. The Problem 3 section is kept for reference only.

Home base repo: github.com/Houston-Claude-Community/impact-labs-december-2026
Problem briefs, sample data, submission instructions and judging criteria live there.

## HARD CONSTRAINTS — this is the judging rubric, treat as non-negotiable

1. START FROM AN EXPORT. There is no live feed from the warehouse or donor
   systems. Sample files mirror what staff can actually pull today. Do not
   design anything that assumes an API or live connection.

2. HAND BACK SOMETHING USABLE. Output must be a spreadsheet, an email draft,
   a printed sheet, or a file another system already accepts. Not a
   dashboard that only exists in our demo.

3. ACKNOWLEDGE THE CONSTRAINTS. Each problem has limits set by the food bank,
   listed in the builder pack. Build inside them. (Slide called this out in red.)

4. A PERSON APPROVES WHAT GOES OUT. Nothing reaches a partner, donor, or
   neighbor without staff saying yes. No auto-send. There must be a human
   approval step in the flow.

5. IDs, NOT NAMES. Work on record IDs and totals only. Records about
   neighbors stay out entirely.

6. NAME WHO OWNS IT. A tool counts as done only when a named staff member
   owns it. State whose job it helps.

## WHO CAN ACTUALLY USE WHAT WE BUILD

Most OFFICE staff have Claude.
WAREHOUSE staff and DRIVERS do not — their part must be paper, email, or a
screen they already use. Design accordingly.

## HOW THE ORGANIZATION ACTUALLY WORKS

Three parallel flows through the building:

MONEY:   Donors give (checks, online, monthly, events)
         -> Gifts recorded in Raiser's Edge
         -> Thanked / followed up (cards, calls, emails)

FOOD:    Comes in (70 stores, Houston Food Bank, USDA, food drives)
         -> Logged + stored in Primarius (warehouse system)
         -> Ordered via partner ordering portal
         -> Out the door (trucks and dock pickups)

NUMBERS: Partners report (Airtable form, Link2Feed, paper)
         -> Checked by hand (chased, eyeballed)
         -> Sent on to leadership + Houston Food Bank

Systems named: Primarius (warehouse), Raiser's Edge (donors),
Airtable + Link2Feed (partner reporting).

## PROBLEM 3 — PARTNER ORDERING (reference only; not our problem)

Goal: make it easier for partner agencies to order.

Today:
- Partners, many run by volunteers, order through a portal inside Primarius,
  the older warehouse system. Items have short codes and no photos.
- Orders cannot be changed once sent.
- Items that run out are removed two days before delivery, and the partner
  may not find out until the truck arrives.
- Changes, missing items, and "where's my truck?" all become phone calls.

Questions worth answering:
- What would a partner need to see to order right the first time?
- How could a partner learn what changed in its order before the truck arrives?

Builder pack (Problem 3 tab) contains:
- The portal's food list
- Two weeks of orders
- Delivery sheets
- Partner calls (illustrative)

CRITICAL CONSTRAINT: Orders stay in Primarius. Build BESIDE it, not instead
of it. We are not replacing the portal.

## SUBMISSION

- ~90 second screen-recorded demo with voiceover
- Submissions close 3:30 PM
- Judges pick finalists to demo live at 4:00 PM
- All sample data is invented. No real personal records anywhere.
