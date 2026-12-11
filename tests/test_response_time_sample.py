"""Pin the numbers the response-time notebook's written summary quotes.

The notebook reads a frozen sample, so these values only change if the sample
is rebuilt; if that happens, update the notebook summary and this test together.
"""

import gzip
import json
from pathlib import Path

import pytest

from src.transform import split_311_records

SAMPLE = Path(__file__).resolve().parents[1] / "notebooks" / "data" / "311_sample_week_2026-10-19.json.gz"


@pytest.fixture(scope="module")
def cleaned():
    with gzip.open(SAMPLE, "rt", encoding="utf-8") as handle:
        frozen = json.load(handle)
    assert frozen["week_records"] == 82_275
    assert len(frozen["records"]) == 10_000
    df, rejected = split_311_records(frozen["records"])
    assert len(rejected) == 0
    return df[df["borough"] != "UNSPECIFIED"]


def _hours(df, column, value):
    return df.loc[df[column] == value, "resolution_time_hours"].dropna()


def test_housing_condition_types_have_long_tails(cleaned):
    for complaint, median_h, p95_h in [
        ("Unsanitary Condition", 247.2, 810.5),
        ("Plumbing", 177.8, 640.1),
        ("Paint/Plaster", 196.5, 640.7),
    ]:
        hours = _hours(cleaned, "complaint_type", complaint)
        assert hours.median() == pytest.approx(median_h, abs=0.05)
        assert hours.quantile(0.95) == pytest.approx(p95_h, abs=0.05)


def test_heat_tail_is_short(cleaned):
    hours = _hours(cleaned, "complaint_type", "Heat/Hot Water")
    assert hours.quantile(0.95) / hours.median() == pytest.approx(1.7, abs=0.05)


def test_borough_medians_and_hpd_share(cleaned):
    assert _hours(cleaned, "borough", "QUEENS").median() == pytest.approx(4.7, abs=0.05)
    assert _hours(cleaned, "borough", "BRONX").median() == pytest.approx(22.9, abs=0.05)
    hpd = cleaned.assign(hpd=cleaned["agency"].eq("HPD")).groupby("borough")["hpd"].mean()
    assert hpd["BRONX"] == pytest.approx(0.465, abs=0.0005)
    assert hpd["QUEENS"] == pytest.approx(0.175, abs=0.0005)
