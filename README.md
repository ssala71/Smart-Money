# Smart Money

Smart Money is a simple educational Streamlit application that helps first-time investors understand the relationship between historical return, estimated risk, and diversification. A user enters an investment amount and selects a risk profile; the application analyzes a documented stock dataset and suggests a four-stock portfolio.

> **Educational disclaimer:** This application is for educational purposes only. It does not execute trades, guarantee returns, or provide financial advice. Historical performance is not a prediction of future performance.

## Team

- Person 1: Samuel Salazar
- Person 2: Thet Paing Htoo

## Work division

The project was planned as two sequential halves. Person 1 completed the data and analysis foundation and the remaining portfolio, application, testing, and presentation integration. Person 2 completed the initial frontend and presentation contributions; Person 1 then integrated those contributions with the modular backend and finalized the application.

### Person 1 — Completed foundation: data and analysis

- [x] Select the stocks and document the data source, historical period, sectors, adjusted-close field, and cleaning steps.
- [x] Implement CSV/API loading and missing-value checks in `data_loader.py`.
- [x] Implement historical returns and daily returns in `stock_analysis.py`.
- [x] Implement annualized volatility using the 252-trading-day convention.
- [x] Implement normalization, stability scores, and profile-score inputs.
- [x] Add dataset validation for stock count, sector count, required columns, and usable price history.
- [x] Add unit tests and manual verification for the data and analysis calculations.
- [x] Complete the data, calculations, and limitations documentation, then open the foundation pull request.

The data and analysis foundation is complete and is reused by the remaining integration work below.

#### Completed foundation branch history

These are planning branches only. Do not create or implement them until the corresponding task is ready. Complete and merge them in the order shown so each branch has a clear deliverable.

| Order | Branch | Deliverable | Completion evidence |
|---|---|---|---|
| 1 | `dataSourceDocumentation` | Document the selected stocks, source URL, sector source, historical period, adjusted-close field, retrieval date, and cleaning assumptions. | README or data documentation updated; source and dataset scope reviewed. |
| 2 | `dataLoader` | Prepare the dataset-loading work and define the expected columns, missing-value behavior, and dataset validation rules. | Data-loading requirements documented; sample dataset checks listed; PR reviewed. |
| 3 | `stockAnalysis` | Define the stock-analysis deliverables for historical return, daily return, annualized volatility, and required output fields. | Formula mapping and expected outputs documented; manual examples prepared. |
| 4 | `scoreNormalization` | Define min-max normalization, the all-values-equal `0.5` rule, stability score, and inputs needed by the three risk profiles. | Edge cases and example calculations documented. |
| 5 | `datasetValidation` | Verify stock-count, sector-count, required-column, missing-value, and approximately one-year-history requirements. | Validation checklist completed against the selected dataset. |
| 6 | `analysisVerification` | Prepare manual calculation comparisons and test cases for returns, daily returns, volatility, normalization, and stability. | Verification cases and expected results recorded. |
| 7 | `analysisDocumentation` | Write Person 1's report content covering data, calculations, assumptions, limitations, and AI-use disclosure. | Draft report section reviewed and linked in the PR. |
| 8 | `foundationHandoff` | Consolidate Person 1's completed documentation and verification evidence into a handoff for Person 2. | Foundation PR includes a summary, evidence, known limitations, and explicit handoff notes. |

Each branch should address one deliverable, include only related changes, and be merged through a pull request. If implementation branches are later needed, keep the same names and add the relevant code and tests only after the planning and verification work is approved.

### Person 1 — Remaining work: portfolio and application integration

- [x] Implement `ConservativeStrategy`, `BalancedStrategy`, and `GrowthStrategy` in `backend/portfolio_strategy.py`.
- [x] Implement one-stock-per-sector selection with deterministic alphabetical ticker tie-breaking.
- [x] Implement Conservative, Balanced, and Growth allocation rules.
- [x] Implement dollar allocations, weighted portfolio return, equal-weight comparison, and final values in `backend/calculations.py`.
- [x] Implement the 10% decline scenario and its loss and remaining-value explanation.
- [x] Implement investment-amount, risk-profile, and 100%-allocation validation in `backend/validation.py`.
- [x] Build `app.py`, including the sidebar, analysis table, historical-return chart, recommended portfolio, comparisons, scenario, disclaimer, and limitations.
- [x] Add portfolio and calculation acceptance tests in `tests/test_portfolio_and_calculations.py`.
- [ ] Run the complete test suite and Streamlit demonstration on a machine with Python installed.

The remaining implementation is assigned to Person 1 and uses the completed data-loading and stock-analysis foundation. The shared pull-request and final-deliverable checklists below remain joint review responsibilities.

### Person 2 — Completed frontend and presentation contributions

- [x] Create the initial Streamlit frontend connected to the analysis and scoring backend in `app.py`.
- [x] Add the initial portfolio input controls, stock-analysis display, suggested portfolio, comparison, and decline-scenario sections.
- [x] Prepare and add the presentation PDF in `presentation/SmartMoneySlides.pdf`.
- [x] Provide the presentation/report materials used during final integration.
- [x] Review the integrated application structure and confirm the frontend requirements are represented.

Person 1's final `app.py` preserves and extends Person 2's frontend work with the separated backend modules, validation, deterministic portfolio selection, exact allocation checks, and Analyze-button submission behavior. The presentation materials remain in the repository for submission and review.

### Required checklist for every pull request

- [ ] The pull request explains exactly what changed.
- [ ] The branch uses a meaningful camelCase name.
- [ ] The changes are limited to the stated task and do not overwrite unrelated work.
- [ ] Tests were added or updated where appropriate.
- [ ] `pytest` was run successfully, and the output is included in the pull request.
- [ ] The application was run locally when the change affects the interface or application flow.
- [ ] The pull request includes a working preview, demonstration, or screenshots when applicable.
- [ ] The reviewer checked that four stocks and at least three sectors are selected.
- [ ] The reviewer checked that percentage allocations total exactly 100%.
- [ ] The reviewer checked that dollar allocations total the investment amount.
- [ ] The reviewer checked that invalid investment amounts are handled.
- [ ] The reviewer reviewed requested changes and confirmed they are resolved.
- [ ] Both team members approved the pull request before merging.
- [ ] The pull request was merged only after explicit approval.

### Shared final-deliverable checklist

- [ ] Review the complete application together.
- [ ] Confirm the README contains the data source, setup instructions, report link, presentation link, and Loom placeholder or URL.
- [ ] Complete the final report and presentation slides.
- [ ] Record test results and calculation verification.
- [ ] Capture screenshots and prepare the one-minute demonstration.
- [ ] Add the Loom URL only after the recording has been completed.

## Features

- Investment amount input and Conservative, Balanced, or Growth risk-profile selection.
- Validation for blank, zero, negative, and non-numeric investment amounts.
- Analysis of up to 20 stocks using approximately one year of adjusted closing-price data.
- Ticker, company name, sector, initial price, final price, historical return, annualized volatility, and profile score.
- Optional historical-return chart.
- Selection of exactly one stock per sector, producing four stocks across at least three sectors.
- Explainable percentage and dollar allocations totaling exactly 100% and the investment amount.
- Suggested-portfolio versus equal-weight comparison using historical return and estimated final value.
- Hypothetical scenario showing the loss and remaining value if every selected stock declines by 10%.
- Documented limitations, data source, assumptions, testing, and AI-assisted development.

## Suggestion strategy

The application uses the Strategy Pattern. `ConservativeStrategy`, `BalancedStrategy`, and `GrowthStrategy` each define scoring weights, allocation rules, and an explanation of how the selected risk profile affects the result.

### Calculations

Historical return:

```text
(final adjusted closing price - initial adjusted closing price)
/ initial adjusted closing price
```

Daily return and annualized volatility:

```text
daily return = current adjusted price / previous adjusted price - 1
annualized volatility = standard deviation of daily returns × √252
```

Returns and volatility are normalized between 0 and 1:

```text
(value - minimum value) / (maximum value - minimum value)
```

If all values are equal, the normalized value is `0.5`. Stability is calculated as `1 - normalized volatility`.

Profile scores:

```text
Conservative = (0.35 × normalized return) + (0.65 × stability score)
Balanced     = (0.50 × normalized return) + (0.50 × stability score)
Growth       = (0.75 × normalized return) + (0.25 × stability score)
```

For each sector, the highest-scoring stock for the selected profile is chosen. Ties are broken alphabetically by ticker so that results are deterministic.

Because the application requires exactly four stocks, the sector winners are ranked by profile score and the top four sector winners are selected. This produces four stocks across at least three sectors while preserving the one-winner-per-sector rule.

Allocations:

- **Conservative:** sort by lowest volatility and assign 35%, 30%, 20%, and 15%.
- **Balanced:** assign 25% to each stock.
- **Growth:** sort by highest historical return and assign 40%, 30%, 20%, and 10%.

Allocations total exactly 100%. Dollar allocation is the investment amount multiplied by the allocation percentage. Portfolio return is the weighted sum of individual stock returns. The application also calculates the equal-weight return using 25% per stock, both estimated final values, and the difference between final values.

For the 10% decline scenario:

```text
loss = investment amount × 0.10
remaining value = investment amount × 0.90
```

The portfolio declines exactly 10% regardless of allocation because every selected stock declines equally.

## Project structure

```text
app.py                    Streamlit interface and application flow
data_loader.py            CSV/API loading, missing-value checks, and dataset validation
stock_analysis.py         Returns, daily returns, volatility, and normalized scores
portfolio_strategy.py     Profile strategies, sector selection, and allocation weights
calculations.py           Dollar allocations, returns, comparisons, final values, and scenario
validation.py              Investment, profile, and 100% allocation validation
data/                     Dataset or documented data-source instructions
tests/                    Acceptance tests and calculation verification
report/                   Final written report
presentation/             Presentation slides
screenshots/              Application screenshots, if applicable
requirements.txt          Python dependencies
```

## Data source and assumptions

The project uses a prepared CSV based on historical data collected from [Yahoo Finance](https://finance.yahoo.com/). The included Python download script uses the standard library, while the application reads the saved CSV rather than downloading data at runtime. This keeps demonstrations reproducible and avoids requiring a network connection when the app runs.

The dataset contains 20 stocks across five sectors:

| Sector | Tickers |
|---|---|
| Technology | AAPL, MSFT, NVDA, ORCL |
| Healthcare | JNJ, PFE, UNH, ABBV |
| Financials | JPM, BAC, GS, V |
| Consumer | KO, WMT, MCD, PG |
| Energy | XOM, CVX, COP, SLB |

The dataset contains approximately one year of daily observations requested for January 1, 2025 through December 31, 2025. The actual trading dates are January 2, 2025 through December 31, 2025, with 250 observations per ticker. Adjusted closing prices are used. Sector labels are documented from Yahoo Finance company classifications and stored in the dataset so the application does not need to query company information at runtime.

The prepared dataset will be stored at `data/stocks.csv`. Data-cleaning documentation will record missing-value checks, duplicate-date checks, required columns, date range, and any rows removed. The dataset must use a consistent approximately one-year period, contain no unexplained missing values, include no more than 20 stocks, and represent at least three sectors.

The application must not call an AI API at runtime to select stocks, generate recommendations, or determine the portfolio strategy. Any AI-assisted development must be disclosed in the report and repository.

## Setup and running locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
streamlit run app.py
```

The application requires no login or user account.

## Required validation and acceptance tests

The test suite verifies that:

1. A valid investment amount produces a portfolio.
2. Blank, negative, zero, and non-numeric amounts fail validation.
3. Exactly four stocks are selected from at least three sectors.
4. Allocation percentages total 100%.
5. Dollar allocations total the investment amount.
6. Historical returns match manual calculations.
7. Portfolio return matches the weighted-sum calculation.
8. Equal-weight calculations use 25% per stock.
9. The 10% decline scenario returns the correct loss and remaining value.

Record the test command and its output in the final report or in `tests/README.md`.

## Limitations

- Results depend on historical data and should not be treated as forecasts.
- The analysis is limited to the selected approximately one-year period.
- Volatility is an estimate based on daily observations and the 252-trading-day annualization convention.
- Taxes, brokerage fees, bid-ask spreads, slippage, dividends not represented in the selected data, and other real-world costs may be excluded.
- Dollar allocations may be rounded for display; internal calculations should preserve sufficient precision and reconcile totals.
- Sector labels and data availability depend on the documented source.
- Four-stock diversification is educational and does not eliminate investment risk.
- This application is not financial advice.

## Deliverables

- [Final report](report/) — report materials and analysis documentation.
- [Presentation slides](presentation/) — presentation PDF and slide materials.
- [Test cases and results](tests/) — acceptance and calculation tests.
- [Calculation verification](tests/) — manual formula checks and portfolio tests.
- Screenshots — add to `screenshots/`, if applicable.

## Loom video

Loom Video: [Add Loom URL here]

Do not claim that a Loom recording exists until it has been recorded. The final video should be no more than one minute and show the application running.

## Branch and pull-request process

Branches use meaningful camelCase names describing their change, such as `dataLoader`, `stockAnalysis`, `portfolioStrategy`, `calculations`, `streamlitInterface`, or `portfolioTests`.

Every pull request should:

1. Explain exactly what changed.
2. Provide test output.
3. Provide a working preview or demonstration.
4. Review requested changes before merging.
5. Merge only after explicit approval.

## Academic project requirements

The final report should be approximately 1,500–2,000 words and cover the problem and target users, objectives, scope and assumptions, data source and period, calculations, strategy, architecture, modules and interactions, design pattern and trade-offs, acceptance criteria, testing and verification, project risks and responses, ethical concerns, limitations, AI-assisted development, and final reflection.

The presentation should be no more than 10 minutes and use no more than 10 slides. It should cover the real-world problem, application flow, requirements, system model, architecture, major modules, portfolio strategy, an important design decision, testing categories and results, and limitations. Submit the GitHub repository URL through Canvas.

