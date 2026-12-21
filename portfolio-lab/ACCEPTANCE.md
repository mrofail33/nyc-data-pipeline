# Reporting requirements and acceptance record

A service manager needs comparable queue metrics without losing open requests. A separate simulation demonstrates occupancy reporting. Existing raw events feed a validated aggregate, then a filterable view. Only aggregate values reach the browser.

| ID | Input and rule | Expected result | Test in test_dashboard.py |
|---|---|---|---|
| A1 | Count requests separately from elapsed time | 10,000 requests and 9,220 usable intervals | test_A1_volume |
| A2 | Select Illegal Parking | 1,616 requests | test_A2_filter |
| A3 | Missing closure or time before creation | Both counted, no median | test_A3_missing |
| A4 | Repeated request identifier | Stop the load | test_A4_ids |
| A5 | Review exported data | No raw identifier, latitude or ZIP columns | test_A5_privacy |
| A6 | Markup in an incoming label | Cannot terminate the script block | test_A6_escaping |
| A7 | Surgery totals and ER model | 47 full days, 86% occupancy and 29 test days | test_A7_simulation |
| A8 | Reconcile individual categories | Total equals all 10,000 records | test_A8_total |

All eight automated checks passed. Local Chromium smoke checks exercised the complaint filter, hospital tab and narrow viewport. These checks do not constitute business stakeholder sign-off.
