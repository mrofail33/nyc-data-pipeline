# NYC 311 Data Pipeline

[![CI](https://github.com/mrofail33/nyc-data-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/mrofail33/nyc-data-pipeline/actions/workflows/ci.yml)

A Python ETL pipeline that retrieves NYC 311 requests, cleans them with pandas, and provides PostgreSQL loading and SQL analysis modules.

## Data flow

NYC Open Data API -> pandas transformation -> PostgreSQL -> SQL analysis and optional charts.

Transformations deduplicate request IDs, reject rows without a request ID or a valid creation date, normalize text/date fields, fill missing text with `Unknown`, and calculate resolution time and creation month. Misspelled complaint types are matched to the official NYC 311 list. Values that match nothing, or several types, keep their text and are printed for manual review.

Nothing is dropped silently. Each run prints how many records were rejected for each reason (`missing unique_key`, `duplicate unique_key`, `missing created_date`, `unparseable created_date`) and saves them, with the original values, to `data/rejected_records.csv`. Cleaned plus rejected always equals what was downloaded.

## Run

```bash
python -m venv .venv
# Activate .venv for your shell.
pip install -r requirements.txt
# Copy .env.example to .env and configure DATABASE_URL.
docker compose up -d
python -m src.pipeline
python -m src.charts
```

SQL queries are in `database/analysis_queries.sql`. The source is [NYC 311 Service Requests](https://data.cityofnewyork.us/resource/erm2-nwe9.json); configure `RECORD_LIMIT` to adjust the download size.

## Verification

```bash
python -m pytest -q
```

Focused transform tests are in `tests/`, and GitHub Actions runs them. Archived evidence in `docs/benchmark-results/nyc_311_pipeline_2026-09-23.json` records 10,000 retrieved and cleaned rows, 3,906 missing text values handled, and a five-second extract/transform run. PostgreSQL was unavailable during that benchmark.

A full run on 2026-12-04 loaded 10,000 live records into PostgreSQL 17. A second run created no duplicates, and every query in `database/analysis_queries.sql` ran.

## Limitations

- A local, run-on-demand pipeline: no scheduler, and each run downloads the newest `RECORD_LIMIT` records rather than an incremental window.
- Results describe a point-in-time API response and change as the public data changes.
- Unmatched complaint types are printed for review, not saved to a review table.
- Loading and chart generation need the configured PostgreSQL service; only extract and transform run without it.

## Next

- Analysis notebook: response time by complaint type and borough, with a written finding.
- Save unmatched complaint types next to the rejects file, so review doesn't depend on reading console output.
- Incremental loads by `created_date`, so repeated runs fetch only new records.

## License

MIT. See [LICENSE](LICENSE).
