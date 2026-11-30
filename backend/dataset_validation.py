"""Project-specific validation for the approximately one-year stock dataset."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import Iterable

from .data_loader import DataValidationError, validate_dataset


MAX_STOCKS = 20
MIN_STOCKS = 4
MIN_SECTORS = 3
MIN_PERIOD_DAYS = 300
MAX_PERIOD_DAYS = 370
MIN_TRADING_DAYS = 200


def validate_project_dataset(rows: Iterable[dict[str, str]]) -> list[dict[str, str]]:
    """Validate all dataset constraints required by the project specification."""

    validated_rows = validate_dataset(
        rows,
        max_stocks=MAX_STOCKS,
        min_sectors=MIN_SECTORS,
        minimum_history_days=MIN_TRADING_DAYS,
    )

    tickers = {row["ticker"] for row in validated_rows}
    if len(tickers) < MIN_STOCKS:
        raise DataValidationError(f"Dataset must contain at least {MIN_STOCKS} stocks.")

    dates_by_ticker: dict[str, set[date]] = defaultdict(set)
    for row in validated_rows:
        dates_by_ticker[row["ticker"]].add(date.fromisoformat(row["date"]))

    start_dates = {min(dates) for dates in dates_by_ticker.values()}
    end_dates = {max(dates) for dates in dates_by_ticker.values()}
    if len(start_dates) != 1 or len(end_dates) != 1:
        raise DataValidationError(
            "All stocks must use the same documented start and end dates."
        )

    period_days = (next(iter(end_dates)) - next(iter(start_dates))).days + 1
    if not MIN_PERIOD_DAYS <= period_days <= MAX_PERIOD_DAYS:
        raise DataValidationError(
            f"Dataset period must be approximately one year ({MIN_PERIOD_DAYS}–"
            f"{MAX_PERIOD_DAYS} calendar days); found {period_days}."
        )

    return validated_rows
