from src.load import to_rows
from src.transform import transform_311_records


def test_open_request_has_no_closed_date_or_resolution_time():
    records = [
        {"unique_key": "1", "created_date": "2026-09-20", "closed_date": "2026-09-21"},
        {"unique_key": "2", "created_date": "2026-09-20"},
    ]
    df = transform_311_records(records)

    open_request = dict(zip(df.columns, to_rows(df)[1]))

    assert open_request["closed_date"] is None
    assert open_request["resolution_time_hours"] is None
