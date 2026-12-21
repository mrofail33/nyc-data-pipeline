# Operations review | NYC service requests and a hospital simulation

Download [operations.html](operations.html) and open it in a browser. Everything needed for both views is embedded. [Acceptance criteria](ACCEPTANCE.md) · [Test results](verification.txt) · [Summary](summary.json)

## Decision for the operations team

The 10,000-request sample contains 9,220 nonnegative closure intervals. Use all 10,000 for workload estimates and only the 9,220 for median elapsed time. Keep the excluded count visible. A raw borough median blends complaint types with very different response patterns. Filter to the same type before deciding which queue needs a closer look. A single week cannot support a staffing change on its own.

The separate SQLite simulation spans 120 days and three fictional units. Surgery reached capacity on 47 days despite 86% average occupancy. Track both the average and days at capacity. A linear model for simulated emergency arrivals had a mean absolute error of 2.51 versus 4.45 for a prior-week baseline across 29 test days. No patient data or real clinical forecast is included.

## Reproduce

Use Python 3.12 from this directory in the portfolio branch.

    pip install -r requirements.txt
    python dashboard.py
    python -m unittest discover -v

The source is the [NYC 311 snapshot](../notebooks/data/311_sample_week_2026-10-19.json.gz) drawn by [the original sampler](../notebooks/fetch_sample.py). Creation dates span October 19 to 25, 2026. The view uses raw category labels and naive local timestamps. It excludes missing, invalid or negative durations from medians. It does not adjust for open cases or late closure. Daily hospital observations are generated separately by lab.py. This AI-assisted dashboard is local HTML with JavaScript and Python, with no external services.
