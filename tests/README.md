# Tests and verification

This folder contains the project's calculation, dataset, portfolio, and acceptance tests.

- [`test_analysis_verification.py`](test_analysis_verification.py) — historical return, daily return, volatility, normalization, and dataset checks.
- [`test_portfolio_and_calculations.py`](test_portfolio_and_calculations.py) — validation, strategy selection, allocation, comparison, and decline-scenario checks.

Run the full suite from the repository root:

```powershell
\.venv\Scripts\python.exe -m pytest -q
```

Latest verified result: **18 passed**.
