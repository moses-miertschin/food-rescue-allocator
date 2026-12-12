# Same-day intake extract: record format

**For:** whoever builds the reader in the app, and the staff form / store page / text bot that write to it · **Updated:** Dec 12, ~2:00 PM
**Parent doc:** [same-day-intake-gap.md](same-day-intake-gap.md) · **Sample:** [same-day-intake-sample.csv](../../data/same-day-intake-sample.csv) (7 made-up rows, one per status)

## What it is
One CSV, `same_day_intake.csv`, kept **beside** the Primarius export (e.g. `local-data/`, gitignored for real data; the sample lives in `data/`). One row per **lot**: a batch of food at one store, posted once. Every intake path (staff, store web page, store text bot) writes the same columns. The app reads it alongside Primarius; nothing is written into Primarius, MealConnect, Airtable, Raiser's Edge or Link2Feed.

## Columns

| Column | Type | Required at post | Notes |
|---|---|---|---|
| `lot_id` | text | yes | `SD-YYYYMMDD-NNN`. Never reused |
| `source` | `staff` \| `store_web` \| `store_sms` \| `mealconnect` | yes | Which path created it |
| `status` | see lifecycle | yes | Starts at `posted` |
| `store_id` | text | yes | Same IDs as `p1_store_pickups_week.csv` (`S-01`…). QR link pre-fills it. No store names |
| `store_zip` | 5 digits | yes | Looked up from `store_id`; used for partner distance |
| `at_warehouse` | `no` | yes | Always `no` here; Primarius rows are `yes`. Lets the app merge both |
| `category` | text | yes | Same category list as Primarius (`Deli / prepared`, `Bakery`, `Produce`, `Dairy`, `Meat / protein`, `Frozen prepared`, `Dry grocery`, `Beverages`) |
| `storage` | `Dry` \| `Refrigerated` \| `Frozen` | yes | Drives which partners qualify (cooler / freezer) |
| `description` | text, ≤ 60 chars | no | Free text, no people's names |
| `lbs_est` | number | yes | Store or staff guess. Ranges round up |
| `lbs_confirmed` | number | at close | Entered at pickup. **Reports use this only** |
| `ready_at` | datetime | yes | Earliest pickup |
| `pickup_by` | datetime | yes | Store's latest pickup |
| `use_by` | datetime | yes | When the food must be eaten or frozen. Category default if unknown (deli 48 h, bakery 72 h, per staff) |
| `hours_left_at_post` | number | computed | `use_by − posted_at`. The app shows live hours left |
| `photo_ref` | path | no | File name in a photos folder, not the image itself. Photos must not show people |
| `posted_at` / `posted_by` | datetime / ID | yes | `posted_by` = staff initials or the `store_id` |
| `reviewed_by` / `reviewed_at` | ID / datetime | before offer | The staff member who checked it. **No offer without this** |
| `offered_partner_id` / `backup_partner_id` | `P-xxx` | at offer | One open offer per lot |
| `offer_reply_by` | datetime | at offer | After this, offer goes to backup |
| `claimed_at` / `picked_up_at` | datetime | as it happens | |
| `closed_reason` | see below | at close | |
| `duplicate_of` | `lot_id` | no | Set when staff confirm a duplicate |
| `notes` | text | no | No names, phone numbers or emails |

Contact details for stores and partners stay in staff's existing lists, keyed by ID. They never go into this file or into a prompt to Claude.

## Status lifecycle

```
posted ──(staff review)──> offered ──(partner yes)──> claimed ──(pickup + lbs)──> picked_up
  │                          │  └─(no reply by offer_reply_by)─> offered to backup
  │                          └─(pickup_by passes)─────────────> expired
  ├─(staff reject: duplicate, unsafe, out of area)────────────> rejected
  └─(store says it's gone / partner finds nothing)────────────> gone
```

`closed_reason` values: `picked_up`, `no_claim_before_pickup_by`, `past_use_by`, `not_at_store`, `duplicate`, `unsafe_or_wrong_item`, `out_of_area`, `store_withdrew`.

Rules the app enforces:
- `posted` lots are visible to staff only; **never offered until `reviewed_by` is filled**.
- A lot is dropped from offers once `now > pickup_by` or `hours_left < 2`.
- Only one of `offered` / `claimed` per lot at a time.
- Duplicate check: same `store_id` + `category` + `ready_at` within 2 h → "possible duplicate" flag.

## How the app merges it with Primarius
1. Load Primarius pallets as today; add `at_warehouse = yes`, `location = MCFB dock`.
2. Load the extract; keep rows with status `posted`, `offered`, `claimed`. Map to the same lot shape: `lot_id`, `category`, `storage`, `lbs` (= `lbs_est`), `hours_left`, `at_warehouse = no`, `pickup_zip = store_zip`.
3. Matching differs only where noted: partner distance from `pickup_zip`; partner must be able to take a same-day offer and be open inside `ready_at`…`pickup_by`; "truck already going" doesn't apply (the partner drives).
4. Sort the combined list by hours left, then by deli first, then pounds.

## Reporting export
`same_day_report.csv`, one line per `picked_up` lot, in MealConnect receipt shape: `date, store_id, partner_id, category, storage, lbs_confirmed, source`. Plus a daily total: lots posted, picked up, expired, gone; pounds that skipped the dock. A person uploads or keys it into MealConnect / MCFB's reports; the app never does.
