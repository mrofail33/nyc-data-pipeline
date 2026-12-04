from src.categories import match_category
from src.transform import transform_311_records


def test_exact_category_is_kept():
    assert match_category("Noise - Residential") == "Noise - Residential"
    assert match_category("Noise") == "Noise"


def test_misspelled_category_is_corrected():
    assert match_category("Ilegal Parkng") == "Illegal Parking"
    assert match_category("Noise - Residental") == "Noise - Residential"


def test_transposed_category_is_corrected():
    assert match_category("Parking Illegal") == "Illegal Parking"
    assert match_category("Illegal Pakring") == "Illegal Parking"


def test_ambiguous_category_is_left_for_review():
    assert match_category("Street") is None


def test_unmatched_category_is_logged_and_kept(capsys):
    records = [
        {"unique_key": "1", "created_date": "2026-09-20", "complaint_type": "alien landing"},
        {"unique_key": "2", "created_date": "2026-09-20", "complaint_type": "ilegal parkng"},
    ]

    cleaned = transform_311_records(records)

    assert list(cleaned["complaint_type"]) == ["Alien Landing", "Illegal Parking"]
    output = capsys.readouterr().out
    assert "Review: no category match for 'Alien Landing' (1 records)." in output
    assert "Parkng" not in output
