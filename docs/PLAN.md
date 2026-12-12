# RescueFlow — plan for Dec 12
> **Update ~12:45:** MCFB staff gave us new rules (quick-flip partners first, deli first, no pounds cap), and John's `near-date-app` is proposed as the demo. See [docs/README.md](README.md) for what's current; [STAFF-INTERVIEW.md](STAFF-INTERVIEW.md) overrides the engine rules below where they differ.

Official challenge: **Problem 1, Near-date food** (problems/1-near-date-food.md in github.com/Houston-Claude-Community/impact-labs-december-2026). Updated from the kickoff brief and sample data, which override everything here.

## Who it's for
The Retail Sourcing Coordinator (owner), working with the Operations and Inventory manager. Today they place short-life food from memory of which partners can hand it out fast; when nobody can, it goes to waste.

## The decision
Each morning: which pallets have only days left, and which partner can hand each one out before then? Staff approve every match; nothing is sent or written into Primarius automatically.

## Inputs (exports that exist today; as of Fri Dec 11, 6:30 AM)
- `data/p1_inventory_on_hand.csv`: 309 pallets. Has `est_days_left`, `storage`, `lbs`, `cases_on_hand`, `cases_on_open_orders`.
- `data/shared_partners.csv`: 95 partners. Has `has_cooler`, `has_freezer`, `cold_storage_pallets`, `dry_storage_pallets`, `families_per_week`, `gets_food_by`, `can_take_same_day_offer`.
- `data/shared_distribution_calendar.csv`: every distribution Dec 11–31, with `cancelled`.
- `data/p3_orders.csv`: orders with `requested_date` and `delivery_or_pickup`. Shows which partners already have a truck or a dock pickup coming.
Column definitions: `data/COLUMNS.md`. There are no distances or coordinates, only ZIP and town.

## Outputs (usable on Monday)
1. Ranked offer list: pallet → partner, with a one-sentence reason. Staff approve each match.
2. Flagged list: pallets with no eligible partner, or already at or past their date (a staff food-safety call), each with the reason.
3. Offer message draft for each approved match, which staff send.
4. Stretch: a one-page printout for the warehouse lead, who doesn't have Claude.

## What the data says
- 33 pallets have 1–3 days left: 21,000 lbs not yet promised to orders, 12,200 of them refrigerated. Mostly produce, bakery, and deli.
- 15 more pallets (14,300 lbs) are at or past their estimated date. These are flagged for staff and never auto-matched.
- 31 partners distribute today (Fri), 16 on Sat, 18 on Mon; 17, 12 and 11 of those have a cooler.
- `can_take_same_day_offer`: 27 yes, 23 call first, 13 no, 32 unknown.
- "Oldest first" sorted by `donation_date_on_record` shares only 3 of its top 48 pallets with a days-left ranking. Before demoing that number, check it against the fair version, oldest first within the same item.

## Success metric
Primary: pounds of 1–3-day food matched to a partner whose next distribution comes before the food's date.
Also: zero storage mismatches (cold food only to partners with a cooler or freezer); every flagged pallet has a reason; comparison against the oldest-first baseline.

## Scope
P1 (end to end by 12:00): load the exports → match or flag every pallet with 3 days or less → reason for each → Streamlit table with an approve checkbox per match → download the approved list as CSV. The slides say a demo-only dashboard doesn't count.
P2 (by 2:00): oldest-first comparison; a late pickup arrives → re-run, with approved matches staying put; message drafts.
Stretch: printout; scipy linprog behind the same allocate() contract.
Out of scope: degradation models, weather, routing and distances (no location data), writing to Primarius, sending anything.

## Engine v1: greedy (allocate.py)
Sort pallets by `est_days_left`, soonest first. For each pallet, eligible partners are those that:
- have the right storage: Refrigerated needs a cooler, Frozen needs a freezer, Dry needs dry space;
- have storage pallets left;
- have a non-cancelled distribution before the food's date;
- don't have `can_take_same_day_offer` = no.
Rank eligible partners by earliest distribution, then by a truck or pickup already coming, then by `can_take_same_day_offer` (yes, then call first, then unknown), then by `families_per_week`. A pallet with no eligible partner is flagged, with the reason.

## Rules and data loading (Moses: rules.py + loader)
- Use `est_days_left` from the data. It comes from the label, or from the category's typical shelf life. Don't add our own shelf-life table.
- Under 1 day left: flag for a staff food-safety check, don't match.
- Non-food pallets (no `est_days_left`): skip.
- Pounds available = `lbs` × (1 − `cases_on_open_orders` / `cases_on_hand`).
- The loader builds `lots_df` (lot_id = pallet_id) and `agencies_df` (agency_id = partner_id, plus next distribution date and truck-coming), so allocate()'s contract doesn't change.

## Open decision: how Claude powers it
Judges ask what Claude does. Option A: the app writes the offer list, and staff paste it into Claude (office staff already have it) with a prompt we provide to draft the messages. No new dependency. Option B: the app calls the Claude API to draft messages, using our $100 in credits. This adds the `anthropic` package, so team approval is needed. Either way, the matching stays deterministic.

## Ask the food bank in the first 30 minutes
1. Is `est_days_left` close to how staff judge it? Who makes the food-safety call on food at its date?
2. When staff add short-life food to an order, how much notice does a partner need?
3. Is "can take a same-day offer" known for most partners, or only by staff memory?
4. Would the Retail Sourcing Coordinator use a morning list like this? Email, printout, or spreadsheet?
5. How do partners say yes today: phone, text, or email?

## Timeline (official milestones in bold)
**9:00 kickoff** · **9:30 Claude session** · **10:15 teams form, build** · 12:00 P1 end to end · **12:30 lunch** · 2:00 feature freeze · 3:00 demo recorded · **3:30 submissions close** (https://forms.gle/TWQzDJJZhM32Wtwo8) · **4:00 finalist demos** · **5:30 winners**

## Cut order at 2:00
Printout → linprog → late-pickup re-run → oldest-first comparison. Never cut: the ranked offer list with reasons, the flagged list, and one message draft.

## 90-second demo (official shape)
0–10s team and problem · 10–30s the Retail Sourcing Coordinator's morning today · 30–75s the inventory export goes in, the ranked offers and flags come out, narrate two matches and one flag, then what staff still decide · 75–90s what Claude does, and what we'd build next. Say what's real and what's faked.

## Submission checklist
Public repo, with README.md from TEAM-README-TEMPLATE.md · say what's real and what's faked · no API keys in any commit · video link anyone can open · judged on Impact, Works, Scale and Innovation, equally weighted.
