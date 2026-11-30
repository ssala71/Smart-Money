"""Manual calculation checks for the Person 1 analysis foundation."""

from datetime import date, timedelta
from math import sqrt
from statistics import stdev

import pytest

from backend.dataset_validation import validate_project_dataset
from backend.score_normalization import normalize, profile_score
from backend.stock_analysis import (
    annualized_volatility,
    daily_returns,
    historical_return,
)


def test_historical_return_matches_manual_calculation() -> None:
    assert historical_return(100.0, 125.0) == pytest.approx(0.25)


def test_daily_returns_match_manual_calculations() -> None:
    assert daily_returns([100.0, 110.0, 99.0]) == pytest.approx([0.10, -0.10])


def test_annualized_volatility_uses_sample_standard_deviation_and_sqrt_252() -> None:
    prices = [100.0, 110.0, 99.0, 102.0]
    returns = daily_returns(prices)
    expected = stdev(returns) * sqrt(252)
    assert annualized_volatility(prices) == pytest.approx(expected)


def test_normalization_uses_half_when_all_values_are_equal() -> None:
    assert normalize(12.0, 12.0, 12.0) == pytest.approx(0.5)


def test_balanced_profile_uses_equal_return_and_stability_weights() -> None:
    assert profile_score(0.8, 0.4, "Balanced") == pytest.approx(0.6)


def test_project_dataset_accepts_four_stocks_across_three_sectors() -> None:
    start = date(2025, 1, 1)
    stock_details = [
        ("AAA", "Alpha", "Technology"),
        ("BBB", "Beta", "Healthcare"),
        ("CCC", "Gamma", "Financials"),
        ("DDD", "Delta", "Energy"),
    ]
    rows = []
    for ticker, company_name, sector in stock_details:
        for offset in range(320):
            rows.append(
                {
                    "ticker": ticker,
                    "company_name": company_name,
                    "sector": sector,
                    "date": (start + timedelta(days=offset)).isoformat(),
                    "adjusted_close": str(100 + offset / 10),
                }
            )

    validated = validate_project_dataset(rows)

    assert len(validated) == 1_280
