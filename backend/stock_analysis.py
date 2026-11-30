"""Calculate historical return and annualized volatility for each stock."""

from __future__ import annotations

import math
from collections import defaultdict
from statistics import stdev
from typing import Iterable, Sequence


TRADING_DAYS_PER_YEAR = 252


def historical_return(initial_price: float, final_price: float) -> float:
    """Return the price change divided by the initial adjusted close."""

    if initial_price <= 0:
        raise ValueError("Initial adjusted close must be greater than zero.")
    return (final_price - initial_price) / initial_price


def daily_returns(prices: Sequence[float]) -> list[float]:
    """Calculate simple daily returns from chronological adjusted closes."""

    if len(prices) < 2:
        raise ValueError("At least two adjusted closing prices are required.")
    if any(price <= 0 for price in prices):
        raise ValueError("Adjusted closing prices must be greater than zero.")
    return [current / previous - 1 for previous, current in zip(prices, prices[1:])]


def annualized_volatility(prices: Sequence[float]) -> float:
    """Annualize the sample standard deviation of daily returns."""

    returns = daily_returns(prices)
    if len(returns) < 2:
        return 0.0
    return stdev(returns) * math.sqrt(TRADING_DAYS_PER_YEAR)


def _group_rows_by_ticker(rows: Iterable[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["ticker"]].append(row)
    for ticker_rows in grouped.values():
        ticker_rows.sort(key=lambda row: row["date"])
    return dict(grouped)


def analyze_stocks(rows: Iterable[dict[str, str]]) -> list[dict[str, object]]:
    """Return one analysis record for every ticker in the validated dataset."""

    analyses: list[dict[str, object]] = []
    for ticker, ticker_rows in sorted(_group_rows_by_ticker(rows).items()):
        prices = [float(row["adjusted_close"]) for row in ticker_rows]
        initial_price = prices[0]
        final_price = prices[-1]
        analyses.append(
            {
                "ticker": ticker,
                "company_name": ticker_rows[0]["company_name"],
                "sector": ticker_rows[0]["sector"],
                "initial_price": initial_price,
                "final_price": final_price,
                "historical_return": historical_return(initial_price, final_price),
                "annualized_volatility": annualized_volatility(prices),
            }
        )
    return analyses
