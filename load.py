"""Data loading (owner: Moses). Reads the exports in data/ and builds allocate()'s inputs."""
import pandas as pd

# The sample exports are a snapshot from 6:30 AM, Fri Dec 11, 2026 (data/COLUMNS.md).
AS_OF = pd.Timestamp("2026-12-11")


def load_lots(inventory_path="data/p1_inventory_on_hand.csv"):
    """One row per pallet. Adds lot_id, pounds (not yet promised to orders) and expiry_date."""
    df = pd.read_csv(inventory_path)
    df["lot_id"] = df["pallet_id"]
    share_free = (1 - df["cases_on_open_orders"] / df["cases_on_hand"]).clip(lower=0)
    df["pounds"] = (df["lbs"] * share_free).round().astype(int)
    df["expiry_date"] = AS_OF + pd.to_timedelta(df["est_days_left"], unit="D")
    return df


def load_agencies(partners_path="data/shared_partners.csv",
                  calendar_path="data/shared_distribution_calendar.csv"):
    """One row per partner. Adds agency_id and next_distribution_date (next non-cancelled date)."""
    partners = pd.read_csv(partners_path)
    cal = pd.read_csv(calendar_path, parse_dates=["date"])
    upcoming = cal[(cal["cancelled"] != "yes") & (cal["date"] >= AS_OF)]
    next_dist = upcoming.groupby("partner_id")["date"].min().rename("next_distribution_date")
    df = partners.merge(next_dist, on="partner_id", how="left")
    df["agency_id"] = df["partner_id"]
    return df
