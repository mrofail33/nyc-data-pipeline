"""Generate a local dashboard from an existing 311 snapshot and an independent simulation."""

import gzip, json, sqlite3
from datetime import datetime
from pathlib import Path
from collections import Counter
from statistics import median
from lab import load, fixture, kpis, forecast

HERE = Path(__file__).resolve().parent
SAMPLE = HERE.parent / "notebooks/data/311_sample_week_2026-10-19.json.gz"


def aggregate(records):
    groups = {}
    ids = set()
    for row in records:
        key = row.get("unique_key")
        if not key or key in ids:
            raise ValueError("missing or duplicate key")
        ids.add(key)
        name = row.get("borough") or "Unspecified"
        kind = row.get("complaint_type") or "Unknown"
        duration = None
        if row.get("closed_date") and row.get("created_date"):
            try:
                delta = datetime.fromisoformat(
                    row["closed_date"]
                ) - datetime.fromisoformat(row["created_date"])
                if delta.total_seconds() >= 0:
                    duration = delta.total_seconds() / 3600
            except (ValueError, TypeError):
                pass
        for label in ("All types", kind):
            group = groups.setdefault(label, {}).setdefault(name, [0, []])
            group[0] += 1
            if duration is not None:
                group[1].append(duration)
    report = {}
    for label, items in groups.items():
        report[label] = sorted(
            [
                [b, n, len(x), round(median(x), 2) if x else None]
                for b, (n, x) in items.items()
            ],
            key=lambda x: -x[1],
        )
    return report


def build(sample=SAMPLE):
    with gzip.open(sample, "rt") as f:
        records = json.load(f)["records"]
    db = sqlite3.connect(":memory:")
    load(db, fixture())
    return {"city": aggregate(records), "units": kpis(db), "prediction": forecast(db)}


def render(data):
    # Inline data is escaped for a script context. Render labels through textContent.
    payload = (
        json.dumps(data, allow_nan=False)
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026")
    )
    return (HERE / "layout.html").read_text().replace("DATA_HERE", payload)


if __name__ == "__main__":
    data = build()
    print(json.dumps({**data, "city": data["city"]["All types"]}, indent=2))
    (HERE / "operations.html").write_text(render(data))
