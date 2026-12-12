import pandas as pd
import pytest

import same_day as sd

NOW = pd.Timestamp("2026-12-12T14:00")
SAMPLE = "data/same-day-intake-sample.csv"


def zips():
    return pd.DataFrame({"zip": [77380, 77381, 77301, 77306], "town": ["The Woodlands", "The Woodlands", "Conroe", "Conroe"]})


def partner(pid, zip_, same_day="yes", cooler="yes"):
    return {"partner_id": pid, "zip": zip_, "type": "Church pantry", "has_cooler": cooler, "has_freezer": "no",
            "can_take_same_day_offer": same_day}


def calendar(*pids, start="17:00"):
    return pd.DataFrame([{"date": "2026-12-12", "partner_id": p, "start_time": start, "expected_households": 40,
                          "cancelled": "no"} for p in pids])


def lot(**kw):
    base = {"lot_id": "SD-20261212-099", "store_id": "S-06", "store_zip": "77380", "storage": "Refrigerated",
            "use_by": pd.Timestamp("2026-12-13T09:00")}
    return pd.Series(base | kw)


def intake_with(**kw):
    df, lot_id = sd.log_staff_lot(sd.empty_intake(), NOW, "AR", "S-06", "77380", "Deli / prepared", "Refrigerated",
                                  100, "2026-12-12T15:00", "2026-12-12T17:00", **kw)
    return df, lot_id


def test_missing_file_means_no_offsite_lots(tmp_path):
    df = sd.read_intake(tmp_path / "same_day_intake.csv")
    assert df.empty and list(df.columns) == sd.COLUMNS


def test_sample_reads_and_keeps_open_lots_only():
    open_ = sd.open_lots(sd.read_intake(SAMPLE), NOW)
    assert set(open_["status"]) <= set(sd.OPEN_STATUSES)
    assert (open_["at_warehouse"] == "no").all()
    assert open_["hours_left"].is_monotonic_increasing


def test_offsite_lot_ranks_nearer_partner_first():
    partners = pd.DataFrame([partner("P-FAR", 77301), partner("P-TOWN", 77381), partner("P-ZIP", 77380)])
    ranked = sd.rank_partners(lot(), partners, calendar("P-FAR", "P-TOWN", "P-ZIP"), zips(), NOW, top=3)
    assert [m["partner_id"] for m in ranked] == ["P-ZIP", "P-TOWN", "P-FAR"]
    assert "store's ZIP 77380" in ranked[0]["reason"]


def test_partner_needs_cooler_same_day_yes_and_handout_before_use_by():
    partners = pd.DataFrame([partner("P-NOCOOL", 77380, cooler="no"), partner("P-NO", 77380, same_day="no"),
                             partner("P-LATE", 77380), partner("P-OK", 77381)])
    cal = pd.concat([calendar("P-NOCOOL", "P-NO", "P-OK"),
                     calendar("P-LATE").assign(date="2026-12-20")])
    assert [m["partner_id"] for m in sd.rank_partners(lot(), partners, cal, zips(), NOW)] == ["P-OK"]


def test_expired_lot_is_never_offered():
    df, lot_id = intake_with()
    df = sd.review(df, lot_id, "AR", NOW)
    later = pd.Timestamp("2026-12-12T18:00")  # pickup_by 17:00 has passed
    assert sd.open_lots(df, later).empty
    assert sd.auto_expire(df, later).loc[0, "status"] == "expired"


def test_under_two_hours_left_is_not_offerable():
    df, lot_id = intake_with(use_by="2026-12-12T15:30")
    df = sd.review(df, lot_id, "AR", NOW)
    row = sd.open_lots(df, NOW).iloc[0]
    assert not row["offerable"] and "Under 2 hours" in row["why_not_offerable"]


def test_unreviewed_lot_cannot_be_offered():
    df, lot_id = intake_with()
    assert not sd.open_lots(df, NOW).iloc[0]["offerable"]
    with pytest.raises(sd.IntakeError):
        sd.offer_draft(df.iloc[0], "P-012", "P-013", NOW)
    with pytest.raises(sd.IntakeError):
        sd.record_offer(df, lot_id, "P-012", "P-013", NOW)


def test_duplicate_flag_same_store_category_within_two_hours():
    df, first = intake_with()
    df, second = sd.log_staff_lot(df, NOW, "AR", "S-06", "77380", "Deli / prepared", "Refrigerated", 90,
                                  "2026-12-12T16:30", "2026-12-12T18:00")
    df, other = sd.log_staff_lot(df, NOW, "AR", "S-06", "77380", "Bakery", "Dry", 50,
                                 "2026-12-12T15:00", "2026-12-12T17:00")
    flags = sd.open_lots(df, NOW).set_index("lot_id")["possible_duplicate_of"]
    assert flags[second] == first and flags[first] == "" and flags[other] == ""


def test_offer_draft_says_store_pickup_and_one_open_offer():
    df, lot_id = intake_with()
    df = sd.review(df, lot_id, "AR", NOW)
    text = sd.offer_draft(df.iloc[0], "P-012", "P-013", pd.Timestamp("2026-12-12T15:00"))
    assert "Pick up at Store S-06 (ZIP 77380) between 3 PM and 5 PM" in text
    assert "dock" not in text
    df = sd.record_offer(df, lot_id, "P-012", "P-013", "2026-12-12T15:00")
    with pytest.raises(sd.IntakeError):
        sd.record_offer(df, lot_id, "P-021", "", "2026-12-12T15:00")


def test_close_lot_and_report_use_confirmed_pounds_only():
    df, lot_id = intake_with()
    df = sd.record_offer(sd.review(df, lot_id, "AR", NOW), lot_id, "P-012", "P-013", "2026-12-12T15:00")
    with pytest.raises(sd.IntakeError):
        sd.close_lot(df, lot_id, "picked_up", NOW)  # no confirmed pounds
    df = sd.close_lot(df, lot_id, "picked_up", NOW, lbs_confirmed=85)
    lines, totals, _ = sd.report(df, "2026-12-12")
    assert lines["lbs_confirmed"].tolist() == [85.0] and lines["partner_id"].tolist() == ["P-012"]
    assert totals["lbs_skipped_dock"] == 85.0


def test_gone_needs_a_reason():
    df, lot_id = intake_with()
    with pytest.raises(sd.IntakeError):
        sd.close_lot(df, lot_id, "gone", NOW)
    assert sd.close_lot(df, lot_id, "gone", NOW, reason="not_at_store").loc[0, "status"] == "gone"


def test_staff_form_rejects_names_and_bad_input():
    with pytest.raises(sd.IntakeError):
        sd.log_staff_lot(sd.empty_intake(), NOW, "AR", "Kroger Woodlands", "77380", "Bakery", "Dry", 10,
                         "2026-12-12T15:00", "2026-12-12T17:00")
    with pytest.raises(sd.IntakeError):  # no default life for produce
        sd.log_staff_lot(sd.empty_intake(), NOW, "AR", "S-06", "77380", "Produce", "Dry", 10,
                         "2026-12-12T15:00", "2026-12-12T17:00")


def test_write_then_read_round_trip(tmp_path):
    df, _ = intake_with(description="Sandwiches")
    path = tmp_path / "same_day_intake.csv"
    sd.write_intake(df, path)
    back = sd.read_intake(path)
    assert back.loc[0, "lot_id"] == df.loc[0, "lot_id"] and back.loc[0, "lbs_est"] == 100
    assert back.loc[0, "use_by"] == pd.Timestamp("2026-12-14T14:00")
