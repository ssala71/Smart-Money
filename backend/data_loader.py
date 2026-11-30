"""Load and validate the prepared stock dataset.

The application uses a checked-in CSV so analysis is reproducible and does not
depend on a network connection while the Streamlit app is running.
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
from typing import Iterable


REQUIRED_COLUMNS = {
    "ticker",
    "company_name",
    "sector",
    "date",
    "adjusted_close",
}


class DataValidationError(ValueError):
    """Raised when the stock dataset does not meet application requirements."""


def _normalise_column_name(name: str) -> str:
    """Convert common CSV header styles into the application's field names."""

    return name.strip().lower().replace(" ", "_").replace("-", "_")


def load_csv(path: str | Path) -> list[dict[str, str]]:
    """Load non-empty rows from a stock CSV file.

    Headers are normalised to lower-case snake case. Missing required headers
    and empty data files raise :class:`DataValidationError`.
    """

    csv_path = Path(path)
    if not csv_path.is_file():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")

    with csv_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise DataValidationError("The dataset must contain a header row.")

        reader.fieldnames = [_normalise_column_name(name) for name in reader.fieldnames]
        missing_columns = REQUIRED_COLUMNS - set(reader.fieldnames)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise DataValidationError(f"Dataset is missing required columns: {missing}")

        rows = [
            {key: (value or "").strip() for key, value in row.items() if key is not None}
            for row in reader
            if any(value and value.strip() for value in row.values() if value is not None)
        ]

    if not rows:
        raise DataValidationError("The dataset must contain at least one data row.")
    return rows


def validate_dataset(
    rows: Iterable[dict[str, str]],
    *,
    max_stocks: int = 20,
    min_sectors: int = 3,
    minimum_history_days: int = 2,
) -> list[dict[str, str]]:
    """Validate rows against the project's dataset requirements.

    Returns the rows as a list so callers can validate and then pass the same
    data into the analysis layer.
    """

    validated_rows = list(rows)
    if not validated_rows:
        raise DataValidationError("The dataset must contain at least one data row.")

    missing_columns = REQUIRED_COLUMNS - set(validated_rows[0])
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise DataValidationError(f"Dataset is missing required columns: {missing}")

    tickers = {row["ticker"] for row in validated_rows}
    sectors = {row["sector"] for row in validated_rows}
    if len(tickers) > max_stocks:
        raise DataValidationError(f"Dataset contains {len(tickers)} stocks; maximum is {max_stocks}.")
    if len(sectors) < min_sectors:
        raise DataValidationError(f"Dataset must contain at least {min_sectors} sectors.")

    seen_pairs: set[tuple[str, str]] = set()
    dates_by_ticker: dict[str, set[date]] = {ticker: set() for ticker in tickers}
    for row_number, row in enumerate(validated_rows, start=2):
        for column in REQUIRED_COLUMNS:
            if not row.get(column, "").strip():
                raise DataValidationError(f"Row {row_number} has an empty {column} value.")

        try:
            parsed_date = date.fromisoformat(row["date"])
        except ValueError as error:
            raise DataValidationError(
                f"Row {row_number} has an invalid ISO date: {row['date']}"
            ) from error

        try:
            adjusted_close = float(row["adjusted_close"])
        except ValueError as error:
            raise DataValidationError(
                f"Row {row_number} has a non-numeric adjusted close: {row['adjusted_close']}"
            ) from error
        if adjusted_close <= 0:
            raise DataValidationError(f"Row {row_number} has a non-positive adjusted close.")

        pair = (row["ticker"], row["date"])
        if pair in seen_pairs:
            raise DataValidationError(f"Duplicate ticker/date row found: {pair[0]} on {pair[1]}.")
        seen_pairs.add(pair)
        dates_by_ticker[row["ticker"]].add(parsed_date)

    short_history = {
        ticker: len(stock_dates)
        for ticker, stock_dates in dates_by_ticker.items()
        if len(stock_dates) < minimum_history_days
    }
    if short_history:
        details = ", ".join(f"{ticker}: {count} days" for ticker, count in sorted(short_history.items()))
        raise DataValidationError(
            f"Every stock needs at least {minimum_history_days} history days ({details})."
        )

    return validated_rows


def load_and_validate_csv(path: str | Path) -> list[dict[str, str]]:
    """Load a CSV and validate it using the application's default limits."""

    return validate_dataset(load_csv(path))
