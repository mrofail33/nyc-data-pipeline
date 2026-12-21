# Synthetic hospital capacity analytics

AI-assisted portfolio extension, isolated from the original application.

## Architecture and scope

Synthetic daily unit records -> SQLite validated load -> weighted occupancy, volume and full-day KPIs -> chronological one-week-ahead baseline comparison. No patient data, clinical claims or real hospital forecasts. The model predicts daily arrival volumes from day of week and previous week volume; all results are simulation-only.

## Reproduce locally

Python 3.11+ in an isolated environment. Install with `python -m pip install -r requirements.txt`. 

```sh
python lab.py
python -m unittest -v
```

See the checked-in results and test results for the local run. No live services were created.

## Interview exercise

Run the tests, explain each data flow and failure case, then modify a rule or metric, add a test and explain the limitations before representing the project as a demonstrated skill.
