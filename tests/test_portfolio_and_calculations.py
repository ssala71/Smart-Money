"""Acceptance tests for the completed portfolio and calculation workflow."""

import pytest

from backend.calculations import (
    compare_portfolios,
    decline_scenario,
    dollar_allocations,
    portfolio_return,
)
from backend.portfolio_strategy import (
    BalancedStrategy,
    ConservativeStrategy,
    GrowthStrategy,
    build_portfolio,
    select_one_stock_per_sector,
)
from backend.validation import validate_allocations, validate_investment_amount


def sample_analyses() -> list[dict[str, object]]:
    return [
        {"ticker": "AAA", "company_name": "Alpha", "sector": "Technology", "historical_return": 0.20, "annualized_volatility": 0.10},
        {"ticker": "AAB", "company_name": "Alpha B", "sector": "Technology", "historical_return": 0.10, "annualized_volatility": 0.05},
        {"ticker": "BBB", "company_name": "Beta", "sector": "Healthcare", "historical_return": 0.15, "annualized_volatility": 0.12},
        {"ticker": "CCC", "company_name": "Gamma", "sector": "Financials", "historical_return": 0.08, "annualized_volatility": 0.08},
        {"ticker": "DDD", "company_name": "Delta", "sector": "Energy", "historical_return": 0.05, "annualized_volatility": 0.20},
    ]


def test_valid_investment_amount_produces_four_stock_portfolio() -> None:
    amount, error = validate_investment_amount("$10,000")
    portfolio = build_portfolio(sample_analyses(), "Balanced", investment_amount=amount or 0)
    assert error is None
    assert amount == 10000
    assert len(portfolio) == 4
    assert len({stock["sector"] for stock in portfolio}) >= 3


@pytest.mark.parametrize("value", ["", "0", "-10", "not-a-number"])
def test_invalid_investment_amounts_fail(value: str) -> None:
    amount, error = validate_investment_amount(value)
    assert amount is None
    assert error


def test_allocations_and_dollars_total_exactly() -> None:
    allocations = [0.35, 0.30, 0.20, 0.15]
    assert validate_allocations(allocations) == allocations
    assert sum(dollar_allocations(10000, allocations)) == pytest.approx(10000)


def test_weighted_return_and_equal_weight_comparison() -> None:
    returns = [0.10, 0.20, -0.05, 0.15]
    allocations = [0.35, 0.30, 0.20, 0.15]
    expected = sum(value * weight for value, weight in zip(returns, allocations))
    assert portfolio_return(returns, allocations) == pytest.approx(expected)
    comparison = compare_portfolios(10000, returns, allocations)
    assert comparison["equal_weight_return"] == pytest.approx(sum(returns) / 4)


def test_decline_scenario_returns_ten_percent_loss() -> None:
    scenario = decline_scenario(10000)
    assert scenario["loss"] == pytest.approx(1000)
    assert scenario["remaining_value"] == pytest.approx(9000)


@pytest.mark.parametrize(
    ("strategy", "expected"),
    [
        (ConservativeStrategy(), [0.35, 0.30, 0.20, 0.15]),
        (BalancedStrategy(), [0.25, 0.25, 0.25, 0.25]),
        (GrowthStrategy(), [0.40, 0.30, 0.20, 0.10]),
    ],
)
def test_each_strategy_uses_required_allocation_rules(strategy, expected) -> None:
    allocated = strategy.allocate(sample_analyses()[:4])
    assert [stock["allocation"] for stock in allocated] == expected


def test_sector_ties_break_alphabetically_by_ticker() -> None:
    analyses = [
        {"ticker": "ZZZ", "company_name": "Zed", "sector": "Technology", "historical_return": 0.10, "annualized_volatility": 0.10},
        {"ticker": "AAA", "company_name": "Alpha", "sector": "Technology", "historical_return": 0.10, "annualized_volatility": 0.10},
        {"ticker": "BBB", "company_name": "Beta", "sector": "Healthcare", "historical_return": 0.10, "annualized_volatility": 0.10},
        {"ticker": "CCC", "company_name": "Gamma", "sector": "Financials", "historical_return": 0.10, "annualized_volatility": 0.10},
        {"ticker": "DDD", "company_name": "Delta", "sector": "Energy", "historical_return": 0.10, "annualized_volatility": 0.10},
    ]
    selected = select_one_stock_per_sector(analyses, "Balanced")
    selected_tickers = {stock["ticker"] for stock in selected}
    assert "AAA" in selected_tickers
    assert "ZZZ" not in selected_tickers
