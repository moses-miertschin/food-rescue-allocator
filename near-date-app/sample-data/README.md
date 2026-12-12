# Sample data

Unchanged copies of the food bank's official sample files (all invented) from the event repo `data/` folder, so this project runs on its own:

- `p1_inventory_on_hand.csv`: Primarius pallet export, 6:30 AM Fri 12/11/2026 (309 pallets)
- `shared_partners.csv`: 95 partner agencies with storage and same-day answer
- `shared_distribution_calendar.csv`: partner distributions 12/11 to 12/31
- `p3_delivery_sheets.csv`: printed delivery sheets 12/07 to 12/11 (used for "truck already going there today")

Column meanings: the event repo's `data/README.md`. Do not edit these; replace them with a newer export of the same shape.

Added by the team, not official (invented):

- `partner_profiles.csv`: one row per partner (all 95): facility, days and hours it takes deliveries, most pounds per delivery, how to reach it (text, email or phone call). Made from the partner list by a simple rule (delivery days are the hand-out days plus the day before; most pounds is about 600 lb per pallet of room). Not food bank numbers.
- `same_day_saver.csv`: prepared food (salads, sandwiches, lunch boxes) a store has today. The food bank picks it up and drives it straight to the partner who claims it; it never comes to the warehouse. Store IDs and ZIP codes match the store pickup log.
