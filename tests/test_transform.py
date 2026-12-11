import pandas as pd

from src.transform import transform_311_records


def test_transform_cleans_and_derives_fields():
    records = [
        {
            "unique_key": "1",
            "created_date": "2026-09-20T10:00:00.000",
            "closed_date": "2026-09-20T14:30:00.000",
            "agency": " nypd ",
            "agency_name": "New York City Police Department",
            "complaint_type": "noise - residential",
            "descriptor": "loud music",
            "status": "closed",
            "borough": "brooklyn",
            "incident_zip": "11201-1234",
            "city": "brooklyn",
            "resolution_description": "",
            "latitude": "40.69",
            "longitude": "-73.99",
        },
        {
            "unique_key": "1",
            "created_date": "2026-09-20T10:00:00.000",
        },
    ]

    cleaned = transform_311_records(records)

    assert len(cleaned) == 1
    row = cleaned.iloc[0]
    assert row["agency"] == "NYPD"
    assert row["borough"] == "BROOKLYN"
    assert row["incident_zip"] == "11201"
    assert row["resolution_description"] == "Unknown"
    assert row["created_month"] == "2026-09"
    assert row["resolution_time_hours"] == 4.5


def test_transform_handles_empty_input():
    cleaned = transform_311_records([])

    assert isinstance(cleaned, pd.DataFrame)
    assert cleaned.empty
    assert "resolution_time_hours" in cleaned.columns


def test_every_dropped_record_is_returned_with_its_reason():
    from src.transform import split_311_records

    records = [
        {"unique_key": "1", "created_date": "2026-09-20T10:00:00.000"},
        {"unique_key": "1", "created_date": "2026-09-21T10:00:00.000"},
        {"created_date": "2026-09-20T10:00:00.000"},
        {"unique_key": "2"},
        {"unique_key": "3", "created_date": "not a date"},
        {"unique_key": "4", "created_date": "2026-09-22T08:00:00.000"},
    ]

    cleaned, rejected = split_311_records(records)

    assert list(cleaned["unique_key"]) == ["1", "4"]
    assert len(cleaned) + len(rejected) == len(records)
    assert sorted(zip(rejected["unique_key"].fillna("-"), rejected["reason"])) == [
        ("-", "missing unique_key"),
        ("1", "duplicate unique_key"),
        ("2", "missing created_date"),
        ("3", "unparseable created_date"),
    ]
    # The raw value is kept so the rejected row can be inspected.
    assert rejected.loc[rejected["unique_key"] == "3", "created_date"].item() == "not a date"


def test_clean_input_has_no_rejects():
    from src.transform import split_311_records

    _, rejected = split_311_records([{"unique_key": "1", "created_date": "2026-09-20T10:00:00.000"}])

    assert rejected.empty
    assert list(rejected.columns) == ["unique_key", "created_date", "reason"]


def test_empty_input_has_empty_rejects():
    from src.transform import split_311_records

    cleaned, rejected = split_311_records([])

    assert cleaned.empty and rejected.empty
    assert list(rejected.columns) == ["unique_key", "created_date", "reason"]


def test_pipeline_reports_and_saves_rejects(tmp_path, capsys):
    from src.pipeline import report_rejects

    rejected = pd.DataFrame(
        {"unique_key": ["1", "2", "3"], "created_date": [None, None, "x"],
         "reason": ["missing created_date", "missing created_date", "unparseable created_date"]}
    )
    out = tmp_path / "rejects.csv"

    report_rejects(rejected, out)

    printed = capsys.readouterr().out
    assert "rejected 2 records (missing created_date)" in printed
    assert "rejected 1 records (unparseable created_date)" in printed
    assert pd.read_csv(out)["reason"].tolist() == rejected["reason"].tolist()


def test_pipeline_reports_zero_rejects_without_writing(tmp_path, capsys):
    from src.pipeline import report_rejects

    out = tmp_path / "rejects.csv"
    report_rejects(pd.DataFrame(columns=["unique_key", "created_date", "reason"]), out)

    assert "rejected 0 records" in capsys.readouterr().out
    assert not out.exists()


def test_a_batch_with_no_valid_records_returns_empty_instead_of_crashing():
    from src.transform import split_311_records

    records = [{"created_date": "2026-09-20T10:00:00.000"}, {"unique_key": "1", "created_date": "garbage"}]

    cleaned, rejected = split_311_records(records)

    assert cleaned.empty
    assert "resolution_time_hours" in cleaned.columns
    assert sorted(rejected["reason"]) == ["missing unique_key", "unparseable created_date"]
