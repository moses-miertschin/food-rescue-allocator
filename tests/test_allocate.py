import pandas as pd
import pytest

from allocate import allocate
from load import AS_OF


def lots(days_left_values):
    df = pd.DataFrame({
        "lot_id": [f"PID{i}" for i in range(len(days_left_values))],
        "item_description": "BREAD ASST",
        "storage": "Dry",
        "est_days_left": days_left_values,
        "pounds": 500,
    })
    df["expiry_date"] = AS_OF + pd.to_timedelta(df["est_days_left"], unit="D")
    return df


def eager_partner():
    """A partner that would take anything: room to spare, says yes, distributes today."""
    return pd.DataFrame([{
        "agency_id": "P-001", "type": "Church pantry", "has_cooler": "yes", "has_freezer": "yes",
        "cold_storage_pallets": 99.0, "dry_storage_pallets": 99, "families_per_week": 100,
        "can_take_same_day_offer": "yes", "next_distribution_date": AS_OF,
    }])


@pytest.mark.parametrize("days_left", [0.0, 0.5, -1.0, -22.0])
def test_past_date_pallet_always_unplaced(days_left):
    assignments, unplaced = allocate(lots([days_left]), eager_partner())
    assert assignments.empty
    assert unplaced["lot_id"].tolist() == ["PID0"]
    assert unplaced["why_unplaced"].iloc[0].startswith("Past date")
