# Person 1 Foundation Handoff

## Handoff purpose

This document marks the handoff from Person 1's data and analysis foundation to Person 2's portfolio and application-integration work. Person 2 should begin from the merged Person 1 branches and reuse these modules instead of duplicating their calculations.

## Completed foundation

- Data source, stock universe, sector labels, period, and cleaning assumptions are documented.
- The backend folder has been established.
- CSV loading and generic dataset validation are available in `backend/data_loader.py`.
- Historical return, daily return, and annualized volatility calculations are available in `backend/stock_analysis.py`.
- Normalization, stability, and risk-profile scoring helpers are available in `backend/score_normalization.py`.
- Project-specific stock-count, sector-count, date-range, and history checks are available in `backend/dataset_validation.py`.
- Manual calculation and dataset-validation checks are in `tests/test_analysis_verification.py`.
- Analysis documentation is in `report/person1_analysis.md`.

## Integration contract for Person 2

Person 2's portfolio code can use the following interfaces:

| Module | Interface | Purpose |
|---|---|---|
| `backend.data_loader` | `load_csv(path)` | Read the prepared CSV into row dictionaries. |
| `backend.data_loader` | `load_and_validate_csv(path)` | Read and apply the generic dataset checks. |
| `backend.dataset_validation` | `validate_project_dataset(rows)` | Apply the project-specific dataset requirements. |
| `backend.stock_analysis` | `analyze_stocks(rows)` | Produce one analysis record per ticker. |
| `backend.score_normalization` | `add_profile_scores(analyses, profile)` | Add normalized values, stability, and selected profile score. |

The analysis record passed to the strategy layer contains ticker, company name, sector, initial price, final price, historical return, annualized volatility, normalized return, normalized volatility, stability score, and profile score.

## Expected Person 2 sequence

1. Load `data/stocks.csv`.
2. Validate the loaded rows with `validate_project_dataset`.
3. Analyze the validated rows with `analyze_stocks`.
4. Add the selected profile scores with `add_profile_scores`.
5. Select one stock per sector and apply the profile allocation rules.
6. Calculate dollar allocations, portfolio comparisons, final values, and the 10% decline scenario.
7. Connect the results to the Streamlit interface.

## Handoff checklist

- [ ] Person 1 branches have been reviewed and merged in order.
- [ ] The prepared `data/stocks.csv` file has been added and its final date range recorded.
- [ ] Person 2 has reviewed the module interfaces and analysis record fields.
- [ ] Person 2 has confirmed that the strategy layer will reuse the analysis functions.
- [ ] The full test dependency is installed before running `pytest`.
- [ ] Any changes to formulas or data assumptions are documented in a new pull request.

## Known follow-up items

- The prepared CSV is still required at `data/stocks.csv`.
- `pytest` was not installed in the development environment when the verification branch was checked, so the full test suite must be run after dependencies are installed.
- Portfolio strategy, allocation calculations, input validation, Streamlit UI, screenshots, and final presentation materials belong to Person 2's second half.
