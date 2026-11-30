# Dataset documentation

## Source

`stocks.csv` contains daily adjusted closing prices downloaded from Yahoo Finance's chart endpoint using the included `scripts/download_dataset.ps1` script. The script uses the Yahoo Finance symbol history for each ticker and stores a stable local CSV so the application does not need a live network request at runtime.

## Dataset contents

- Historical period requested: January 1, 2025 through December 31, 2025.
- Actual trading-date range: January 2, 2025 through December 31, 2025.
- Frequency: daily trading observations.
- Stocks: 20.
- Sectors: 5.
- Rows: 5,000 total, 250 rows per ticker.
- Price field: adjusted closing price.
- Retrieval date: November 30, 2026.

The CSV uses the following columns:

```text
ticker,company_name,sector,date,adjusted_close
```

Sector labels and company names are stored with the dataset so the application uses a consistent, documented classification without querying company metadata at runtime.

## Cleaning and validation

The download script excludes rows where Yahoo Finance does not provide an adjusted close. The generated data was checked for:

- 20 unique tickers.
- 5 unique sectors.
- 250 observations for each ticker.
- The same first and last trading date for every ticker.
- No blank adjusted-close values.
- Positive adjusted-close values.
- Unique ticker/date pairs.

The source and data-download script are documented for reproducibility. Historical data may change if Yahoo Finance revises its records; the checked-in CSV is the dataset used for the project demonstration.
