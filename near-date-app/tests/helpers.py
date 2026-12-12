import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

DAY = "2026-12-11"  # Friday, the morning of the export
DATA = os.path.join(os.path.dirname(__file__), "..", "sample-data")


def pallet(pid="PID1", code="B3001", desc="BREAD ASST", days="1", storage="Dry", received=DAY, donated=DAY,
           sorted_on="", label="", basis="category shelf life (our estimate)", cases="10", lbs="500",
           location="D-01-1", posted="yes", promised="0", category="Bakery"):
    return {"pallet_id": pid, "item_code": code, "item_description": desc, "category": category, "storage": storage,
            "source": "Retail rescue", "received_date": received, "donation_date_on_record": donated,
            "sorted_on": sorted_on, "date_on_label": label, "est_days_left": days, "est_basis": basis,
            "cases_on_hand": cases, "lbs": lbs, "location": location, "posted_to_portal": posted,
            "cases_on_open_orders": promised}


def partner(pid="P-001", same_day="yes", cooler="yes", freezer="no", cold="2", dry="2", gets="Delivery",
            kind="Church pantry", families="60"):
    return {"partner_id": pid, "label": "Partner " + pid[2:], "type": kind, "zip": "77301", "town": "Conroe",
            "orders_placed_by": "Partner, on the portal", "gets_food_by": gets, "usual_order_days": "Mon",
            "distribution_days": "Fri", "families_per_week": families, "has_cooler": cooler, "has_freezer": freezer,
            "cold_storage_pallets": cold, "dry_storage_pallets": dry, "pantry_software": "Paper",
            "reports_monthly_by": "Airtable form", "can_take_same_day_offer": same_day}


def dist(pid="P-001", day=DAY, kind="Pantry day", start="16:00", households="40", cancelled="no"):
    return {"date": day, "weekday": "Fri", "partner_id": pid, "distribution_type": kind, "zip": "77301",
            "start_time": start, "food_drop_time": "", "expected_households": households, "pallets_planned": "",
            "cancelled": cancelled, "cancel_reason": ""}


def stop(pid="P-001", day=DAY, driver="Driver A", window="07:00-09:00"):
    return {"date": day, "driver": driver, "stop_type": "Delivery", "who": pid, "order_no": "SO1",
            "time_partner_chose": "08:30", "window_given": window, "pallets_dry": "1", "pallets_refrigerated": "0",
            "pallets_frozen": "0", "stop_order": "", "truck": "", "handwritten_note": ""}


def data(pallets=(), partners=(), calendar=(), sheets=()):
    import nearfood
    return nearfood.build(list(pallets), list(partners), list(calendar), list(sheets))
