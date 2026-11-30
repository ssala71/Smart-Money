"""Download the Smart Money Yahoo Finance dataset using Python's standard library."""

from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

STOCKS = [
    ("AAPL", "Apple Inc.", "Technology"),
    ("MSFT", "Microsoft Corporation", "Technology"),
    ("NVDA", "NVIDIA Corporation", "Technology"),
    ("ORCL", "Oracle Corporation", "Technology"),
    ("JNJ", "Johnson & Johnson", "Healthcare"),
    ("PFE", "Pfizer Inc.", "Healthcare"),
    ("UNH", "UnitedHealth Group Incorporated", "Healthcare"),
    ("ABBV", "AbbVie Inc.", "Healthcare"),
    ("JPM", "JPMorgan Chase & Co.", "Financials"),
    ("BAC", "Bank of America Corporation", "Financials"),
    ("GS", "The Goldman Sachs Group, Inc.", "Financials"),
    ("V", "Visa Inc.", "Financials"),
    ("KO", "The Coca-Cola Company", "Consumer"),
    ("WMT", "Walmart Inc.", "Consumer"),
    ("MCD", "McDonald's Corporation", "Consumer"),
    ("PG", "The Procter & Gamble Company", "Consumer"),
    ("XOM", "Exxon Mobil Corporation", "Energy"),
    ("CVX", "Chevron Corporation", "Energy"),
    ("COP", "ConocoPhillips", "Energy"),
    ("SLB", "SLB", "Energy"),
]

START = int(datetime(2025, 1, 1, tzinfo=timezone.utc).timestamp())
END = int(datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp())
FIELDS = ["ticker", "company_name", "sector", "date", "adjusted_close"]


def download_ticker(ticker: str, company_name: str, sector: str) -> list[dict[str, str]]:
    query = urllib.parse.urlencode(
        {
            "period1": START,
            "period2": END,
            "interval": "1d",
            "events": "history",
            "includeAdjustedClose": "true",
        }
    )
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?{query}"
    request = urllib.request.Request(
        url, headers={"User-Agent": "Smart-Money educational project"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)

    result = payload["chart"]["result"][0]
    timestamps = result["timestamp"]
    adjusted_closes = result["indicators"]["adjclose"][0]["adjclose"]
    rows = []
    for timestamp, adjusted_close in zip(timestamps, adjusted_closes):
        if adjusted_close is None:
            continue
        rows.append(
            {
                "ticker": ticker,
                "company_name": company_name,
                "sector": sector,
                "date": datetime.fromtimestamp(
                    timestamp, tz=timezone.utc
                ).date().isoformat(),
                "adjusted_close": f"{float(adjusted_close):.10f}",
            }
        )
    return rows


def main() -> None:
    repository_root = Path(__file__).resolve().parents[1]
    output_path = repository_root / "data" / "stocks.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for ticker, company_name, sector in STOCKS:
        rows.extend(download_ticker(ticker, company_name, sector))

    rows.sort(key=lambda row: (row["ticker"], row["date"]))
    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows for {len(STOCKS)} stocks to {output_path}")


if __name__ == "__main__":
    main()
