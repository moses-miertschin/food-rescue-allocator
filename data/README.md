# Data

**Sample data only. Everything here is invented. There are no real records.**

- The files come from the event's kickoff repo (github.com/Houston-Claude-Community/impact-labs-december-2026, `data/`), prepared by the Montgomery County Food Bank. No real partner, store, donor or neighbor appears.
- **IDs, not names.** Work on record IDs (`pallet_id`, `partner_id`, `store_id`) and totals. Records about neighbors stay out entirely.
- Never add real data or API keys to this folder. If you need more data, generate made-up records.
- Column definitions: [COLUMNS.md](COLUMNS.md). The data is a snapshot as of Fri Dec 11, 2026, 6:30 AM.

| File | What it is |
|---|---|
| `p1_inventory_on_hand.csv` | 309 warehouse pallets, with days left: the main input |
| `shared_partners.csv` | 95 partner agencies, with storage and same-day-offer info |
| `shared_distribution_calendar.csv` | Every partner distribution, Dec 11–31 |
| `p3_orders.csv` | Existing orders, which show who already has a truck or pickup coming |
| `p1_store_pickups_week.csv` | A week of store pickups (background) |
| `p1_category_map_ILLUSTRATIVE.csv` | Illustrative category mapping (background) |
| `shared_zip_codes.csv` | Service-area ZIP codes |
