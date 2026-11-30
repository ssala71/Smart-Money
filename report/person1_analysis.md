# Person 1 Analysis Documentation

## Data source

Smart Money is designed to use a prepared CSV based on historical daily data collected from Yahoo Finance with the `yfinance` Python library. The application reads the saved CSV instead of downloading data during a user session. This keeps demonstrations reproducible and avoids making the portfolio suggestion depend on a live network request.

The planned dataset contains 20 stocks across five sectors:

| Sector | Tickers |
|---|---|
| Technology | AAPL, MSFT, NVDA, ORCL |
| Healthcare | JNJ, PFE, UNH, ABBV |
| Financials | JPM, BAC, GS, V |
| Consumer | KO, WMT, MCD, PG |
| Energy | XOM, CVX, COP, SLB |

Sector labels are documented from Yahoo Finance company classifications and stored in the CSV. The final data documentation should record the retrieval date, exact trading-date range, source URLs, and any unavailable or excluded rows.

## Dataset assumptions and cleaning

The dataset uses adjusted closing prices where available and stores one row per ticker and trading date. The intended period is approximately one year, targeted for January 1, 2025 through December 31, 2025. Market holidays and weekends are expected to be absent because the source provides trading-day observations.

Before analysis, the loader checks that:

- Required columns are present: ticker, company name, sector, date, and adjusted close.
- There are no unexplained blank values.
- Adjusted-close values are numeric and greater than zero.
- Ticker/date pairs are unique.
- There are no more than 20 stocks and at least four stocks.
- At least three sectors are represented.
- All stocks use the same start and end dates.
- Each stock has sufficient daily history for an approximately one-year analysis.

## Stock-analysis calculations

Historical return is calculated from the first and last adjusted closing prices:

```text
historical return =
(final adjusted closing price - initial adjusted closing price)
/ initial adjusted closing price
```

Daily return is calculated for each consecutive pair of adjusted closing prices:

```text
daily return = current adjusted price / previous adjusted price - 1
```

Annualized volatility is the sample standard deviation of daily returns multiplied by the square root of 252 trading days:

```text
annualized volatility = standard deviation of daily returns × √252
```

The implementation sorts each ticker chronologically before selecting its initial and final prices. This avoids incorrect results when CSV rows are not already ordered by date.

## Normalization and risk-profile inputs

Return and volatility are normalized across the available stock candidates:

```text
normalized value =
(value - minimum value) / (maximum value - minimum value)
```

If all values in a group are equal, the normalized value is `0.5`. Because lower volatility represents greater stability, the stability score is:

```text
stability score = 1 - normalized volatility
```

The profile score weights are:

```text
Conservative = (0.35 × normalized return) + (0.65 × stability score)
Balanced     = (0.50 × normalized return) + (0.50 × stability score)
Growth       = (0.75 × normalized return) + (0.25 × stability score)
```

These calculations are deterministic and do not use an AI service at runtime.

## Limitations and ethical considerations

The analysis is educational and does not provide financial advice or execute trades. Historical performance does not predict future results. The estimate is limited to the selected approximately one-year period and uses volatility calculated from historical daily observations. Four stocks across several sectors provide only limited diversification.

The application may exclude taxes, brokerage fees, bid-ask spreads, slippage, and other transaction costs. Adjusted closing prices and sector labels depend on the selected data source. Displayed dollar amounts may be rounded, although internal allocation calculations should preserve precision and reconcile to the investment amount.

The application must not call an AI API to select stocks, generate investment recommendations, or determine the portfolio strategy during runtime. AI tools may assist with development, debugging, documentation, and learning. Any such assistance must be disclosed in the final report with a description of how it was used and how calculations were independently checked.

## Verification status

The analysis verification tests cover manual historical-return, daily-return, annualized-volatility, normalization, profile-score, and dataset-validation examples. The local environment must have the project dependencies installed before running the full test suite with `pytest`.

