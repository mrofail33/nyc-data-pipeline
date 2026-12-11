from pathlib import Path

from src.extract import extract_311_records
from src.load import create_table, load_records
from src.transform import split_311_records

REJECTS_PATH = Path("data/rejected_records.csv")


def report_rejects(rejected, path=REJECTS_PATH):
    """Print a count per reason and save every rejected record, so nothing is dropped silently."""
    if rejected.empty:
        print("Transform: rejected 0 records.")
        return
    for reason, count in rejected["reason"].value_counts().items():
        print(f"Transform: rejected {count} records ({reason}).")
    path.parent.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(path, index=False)
    print(f"Transform: saved rejected records to {path}.")


def run_pipeline():
    print("Extract: downloading NYC 311 records...")
    raw_records = extract_311_records()
    print(f"Extract: downloaded {len(raw_records)} records.")

    print("Transform: cleaning records with pandas...")
    cleaned_records, rejected_records = split_311_records(raw_records)
    print(f"Transform: prepared {len(cleaned_records)} clean records.")
    report_rejects(rejected_records)

    print("Load: creating table if needed...")
    create_table()

    print("Load: inserting records into PostgreSQL...")
    inserted_count = load_records(cleaned_records)
    print(f"Done: loaded {inserted_count} records into PostgreSQL.")


if __name__ == "__main__":
    run_pipeline()
