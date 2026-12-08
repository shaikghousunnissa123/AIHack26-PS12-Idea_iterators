# PS-12 Testing and Evaluation Report

## 1. Test Environment
- Operating System: Windows
- Python Version: 3.13.13
- Testing Framework: Pytest 9.2.0
- Execution: CPU

## 2. Test Results

| Test Case | Result |
|---|---|
| Anomaly Detection | PASSED |
| Health Check and API Docs | PASSED |
| CSV Upload, Preview and Statistics | PASSED |
| Invalid CSV Handling | PASSED |
| Energy Summary and Simulation | PASSED |
| Hourly and Daily Forecasting | PASSED |
| Optimisation, Savings, CO2 and Settings | PASSED |

## 3. Summary
- Total tests: 7
- Passed: 7
- Failed: 0
- Execution time: 9.88 seconds
- Warnings: 54 Pandas deprecation warnings

## 4. Observations
All seven functional tests completed successfully.
The tests cover API health, data upload, validation,
energy analysis, forecasting, anomaly detection and
load optimisation.

The Pandas deprecation warnings did not cause test failures.
They should be addressed in a future code update.

## 5. Model Performance Evaluation
Functional test success does not establish forecasting
accuracy or anomaly detection precision.

The following metrics still need to be measured on a
held-out test dataset and compared with simple baselines:

- Forecasting: MAPE compared with a naive forecast.
- Anomaly detection: Precision compared with labelled events.
- Optimisation: Simulated monthly savings compared with
  a no-load-shifting baseline.

No unmeasured performance values are claimed in this report.
