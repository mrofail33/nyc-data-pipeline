import pandas as pd

from src.categories import match_categories
from src.extract import FIELDS


TEXT_COLUMNS = [
    "agency",
    "agency_name",
    "complaint_type",
    "descriptor",
    "status",
    "borough",
    "incident_zip",
    "city",
    "resolution_description",
]


def _clean_text(value):
    if pd.isna(value) or str(value).strip() == "":
        return "Unknown"
    return str(value).strip()


REJECT_COLUMNS = ["unique_key", "created_date", "reason"]


def transform_311_records(records):
    """Clean and organize raw NYC 311 records with pandas."""
    cleaned, _ = split_311_records(records)
    return cleaned


def split_311_records(records):
    """Return (cleaned records, rejected records with the reason each was dropped)."""
    df = pd.DataFrame(records)

    empty = pd.DataFrame(columns=FIELDS + ["resolution_time_hours", "created_month"])
    if df.empty:
        return empty, pd.DataFrame(columns=REJECT_COLUMNS)

    df = df.reindex(columns=FIELDS)
    rejects = []

    def reject(mask, reason):
        dropped = df.loc[mask, ["unique_key", "created_date"]].copy()
        dropped["reason"] = reason
        rejects.append(dropped)
        return df.loc[~mask]

    df = reject(df["unique_key"].isna(), "missing unique_key")
    df = reject(df.duplicated(subset=["unique_key"]), "duplicate unique_key")
    df = reject(df["created_date"].isna(), "missing created_date")

    # Reject before converting, so the rejects file keeps the original text.
    created = pd.to_datetime(df["created_date"], errors="coerce")
    df["closed_date"] = pd.to_datetime(df["closed_date"], errors="coerce")
    df = reject(created.isna(), "unparseable created_date")
    df["created_date"] = created[created.notna()]

    rejected = pd.concat(rejects, ignore_index=True)
    rejected["created_date"] = rejected["created_date"].astype("string")
    if df.empty:
        # Every record was rejected. The text cleaning below needs at least one row.
        return empty, rejected

    for column in TEXT_COLUMNS:
        df[column] = df[column].apply(_clean_text)

    df["agency"] = df["agency"].str.upper()
    df["borough"] = df["borough"].str.upper()
    df["status"] = df["status"].str.upper()
    df["complaint_type"] = df["complaint_type"].str.title()
    df["complaint_type"] = match_categories(df["complaint_type"])
    df["descriptor"] = df["descriptor"].str.title()
    df["city"] = df["city"].str.title()
    df["incident_zip"] = df["incident_zip"].str[:5]

    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

    resolution_time = df["closed_date"] - df["created_date"]
    df["resolution_time_hours"] = resolution_time.dt.total_seconds() / 3600
    df.loc[df["resolution_time_hours"] < 0, "resolution_time_hours"] = None

    df["created_month"] = df["created_date"].dt.to_period("M").astype(str)

    cleaned = df[
        [
            "unique_key",
            "created_date",
            "closed_date",
            "agency",
            "agency_name",
            "complaint_type",
            "descriptor",
            "status",
            "borough",
            "incident_zip",
            "city",
            "resolution_description",
            "latitude",
            "longitude",
            "resolution_time_hours",
            "created_month",
        ]
    ]
    return cleaned, rejected
