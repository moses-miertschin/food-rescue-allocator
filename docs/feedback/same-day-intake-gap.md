# Feedback: Same Day Saver can't see food that never reaches the dock

**For:** the team and the agents working on the near-date app (Same Day Saver tab) · **Updated:** Dec 12, ~2:00 PM
**Summary doc:** https://claude.ai/artifact/8rFENMdti8ZR8WFAKTctad · **Companion docs:** [intake-extract-schema.md](intake-extract-schema.md) (record format + sample CSV) · [store-self-serve-options.md](store-self-serve-options.md) (QR page vs text bot)
**Why:** MCFB staff said "the goal is for ready-made food to go straight from the retailer to the agency, without going through the food bank" and "we have to know the food went out" ([staff conversation](staff-conversation-2026-12-12.md), sections 7 and 14).

## The gap

Same Day Saver reads only the Primarius inventory export. Everything in that export was **physically sorted at the warehouse**. So the app cannot see the food MCFB most wants to keep off the dock: a store that has 200 deli sandwiches *right now* and wants a partner to pick them up directly. Today that food either rides an 18-wheeler to Conroe (losing hours of a ~48 h life) or is placed by a staff member's memory and phone calls, with no record until days later.

We can't write into Primarius. We can **add a second, small input beside it**.

## The fix in one picture

```
 Staff "log it" form ──┐
 Store QR web page ────┼──> same_day_intake.csv  ──┐
 Store text bot (later)┘   (our extract, IDs only)  ├──> Same Day Saver ──> staff approves offer ──> partner picks up at STORE
                                                   │
 Primarius export (pallets on the dock) ───────────┘    (dock items keep today's logic)
```

One extract, three ways in, same record format. The app treats each row as a **lot**, like a pallet, flagged `at_warehouse = no`.

## What changes in the app (no change to the dock path)

| | Dock pallet (today) | Off-site lot (new) |
|---|---|---|
| Source | Primarius export | `same_day_intake.csv` |
| Where the food is | MCFB dock | A store (`store_id`) |
| Who moves it | MCFB truck or partner dock pickup | **The partner picks up at the store.** No MCFB truck, no dock handling |
| Partner ranking | Existing rules (storage, distributes soon, flips often) | Same rules, **plus distance from the store's ZIP** (not from 77385) and the pickup window must overlap the partner's same-day readiness |
| Clock | Days left | **Hours left** to `use_by`, shown as a countdown; drop the lot from offers when pickup can't finish before it |
| Pounds | Scale weight | Estimate until the partner confirms pounds at pickup |
| Record | Already in Primarius | Our extract keeps the full trail (posted, offered, claimed, picked up) and exports a pounds-by-category file for MealConnect / reporting |

### UI changes (Same Day Saver tab)
1. **"Not at warehouse" badge** and store ID on every off-site lot; sort by hours left.
2. **"+ Log food at a store" button** (staff path) that appends a row to the extract. This is the one new form for the demo.
3. **Offer draft says "pick up at Store S-06 (ZIP 77380) between 3 and 5 PM"**, not "pick up at our dock". Still only opens a draft in the staff member's own text or email; nothing sends by itself.
4. **One open offer per lot**, with a reply-by time and a named backup partner (from the earlier review). Same rule across dock and off-site lots.
5. **Closing a lot:** staff mark Picked up (enter confirmed lbs) or Expired / Gone (pick a reason). These feed the report.
6. The [same-day triage artifact](https://claude.ai/artifact/A4rMToTCj3UGq6TJG8yAkK) is the front-end model: hours-left countdown, top partner + backup, a staff-check column. Off-site lots slot into the same list with the badge.

## Hard rules: how this stays inside them

| Rule | How |
|---|---|
| Nothing written into Primarius, Raiser's Edge, Airtable, Link2Feed (or MealConnect) | The extract is our own CSV. The app only *reads* Primarius and *writes* our CSV. Reporting is an export file a person uploads or keys in. |
| A person approves anything outgoing | Store posts and bot records arrive as `posted`; a staff member reviews before any partner is offered it. Offers stay drafts. |
| IDs and totals, not names | `store_id`, `partner_id`, staff initials. No contact names or phone numbers in the extract; contacts live in a separate lookup staff already hold. |
| Start from an export that exists | Primarius stays the main input; the extract is a file, not a live feed. Sample rows only for the demo. |
| No API keys in the repo | The text bot (later) keeps its keys in the deployment's environment, never in the repo. Not built today. |
| Sample data only | [Sample CSV](../../data/same-day-intake-sample.csv) uses made-up store and partner IDs that match the sample partner file. |

## What to demo today vs. what's later

| | Today (by 3:30) | Monday pilot | Later |
|---|---|---|---|
| Staff-logged lot | **Real:** sample CSV loaded; optionally the "+ Log food" form | Retail Sourcing Coordinator logs calls from stores | Normal use |
| Store QR web page | **Mock only:** one screenshot or slide of the form | 2 to 3 friendly stores, printed QR at the deli counter | All partner stores |
| Store text bot | **Say it's not built:** show one scripted example conversation | Not yet | After the QR page proves stores will post |
| Matching to partners near the store | Real if the team has 20 min; else show it in the doc | Real | Real |

**Demo line:** "Primarius tells us what's on our dock. This little file tells us what's still at the store, so a pantry 3 miles away can grab it before it ever gets on a truck. Staff still approve every offer."

## Failure modes

| What goes wrong | What the app does |
|---|---|
| Store posts, food is gone when the partner arrives | Partner or staff marks `gone`, reason "not at store"; store's no-show count shown next to its future posts |
| Same food posted twice (staff and store, or two staff) | Flag rows with the same store, category and pickup window within 2 hours as "possible duplicate"; staff merge before offering |
| Pounds way off | Offer says "about N lbs"; confirmed lbs at pickup replace the estimate; reports use confirmed only |
| Pickup window already passed | Auto-mark `expired` when `pickup_by` passes with no claim |
| No partner nearby can take it in time | Show "no match"; staff choose: our truck brings it in (becomes a normal Primarius pallet later), or let it go |
| Wrong photo, abusive or spam store posts / texts | Only known store IDs accepted; everything lands as `posted` for staff review; staff can block a store link or number |
| Same lot offered here and in MealConnect | One open offer per lot. Recurring scheduled pickups stay in MealConnect; this extract is for ad-hoc, same-day surplus |

## Fit with MealConnect
Our research ([retailer-to-agency platforms](https://claude.ai/artifact/8HFigAWBLJdnpMu8rLuh9r)) says don't replace MealConnect: big grocers already post there and agencies already file receipts by category. This extract covers what MealConnect doesn't do fast for MCFB: **ad-hoc, under-24-hour surplus that a staff member or store mentions today**. Each picked-up lot produces one MealConnect-style line (store, partner, date, category, storage, confirmed lbs) so pounds credit isn't lost. Later, a MealConnect export can be read in as `source = mealconnect` rows.

## Rollout and owner
**Staff owner: Retail Sourcing Coordinator** (the "colleague in retail intake" staff mentioned). They review posts, approve offers and close lots.

1. **Today:** sample extract + doc; demo the staff path; label store paths as mocks.
2. **Week 1:** coordinator logs store calls in the form; we count lots, hours saved, pounds that skipped the dock.
3. **Weeks 2 to 4:** QR page at 2 to 3 stores that already call MCFB; compare post accuracy against confirmed pounds.
4. **Month 2+:** decide on the text bot based on how many stores won't use a web page; agree the reporting hand-off with HFB's retail team.

## Tasks for the app (in order, only after the merge freeze is lifted)
- [ ] Read `same_day_intake.csv` if present (missing file = no off-site lots, no error).
- [ ] Add `at_warehouse`, `store_id`, `hours_left` to the lot model; badge in the UI.
- [ ] Partner distance from the store ZIP for off-site lots; pickup-window check.
- [ ] Offer draft wording for store pickup.
- [ ] Close lot: Picked up (confirmed lbs) / Expired / Gone + reason; write back to the extract only.
- [ ] Reporting export: pounds by category and storage, confirmed only.
- [ ] Tests: off-site lot ranks a nearer partner first; expired lot never offered; duplicate flag.
