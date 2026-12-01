"""Portfolio dollar allocations, returns, comparisons, and scenarios."""

from __future__ import annotations

from collections.abc import Iterable


def validate_allocation_total(allocations: Iterable[float], *, tolerance: float = 1e-9) -> None:
    """Raise an error unless allocation percentages total exactly one."""

    total = sum(float(value) for value in allocations)
    if abs(total - 1.0) > tolerance:
        raise ValueError(f"Allocations must total 100%; received {total:.6f}.")


def dollar_allocations(investment_amount: float, allocations: Iterable[float]) -> list[float]:
    """Convert percentage allocations into dollar values."""

    if investment_amount <= 0:
        raise ValueError("Investment amount must be greater than zero.")
    allocation_list = [float(value) for value in allocations]
    validate_allocation_total(allocation_list)
    return [investment_amount * value for value in allocation_list]


def portfolio_return(stock_returns: Iterable[float], allocations: Iterable[float]) -> float:
    """Calculate the weighted sum of stock returns."""

    returns = [float(value) for value in stock_returns]
    weights = [float(value) for value in allocations]
    if len(returns) != len(weights):
        raise ValueError("Each stock return must have one allocation.")
    validate_allocation_total(weights)
    return sum(stock_return * weight for stock_return, weight in zip(returns, weights))


def equal_weight_return(stock_returns: Iterable[float]) -> float:
    """Calculate return using 25% per stock for the required four-stock portfolio."""

    returns = [float(value) for value in stock_returns]
    if len(returns) != 4:
        raise ValueError("Equal-weight comparison requires exactly four stocks.")
    return portfolio_return(returns, [0.25] * 4)


def final_value(investment_amount: float, return_rate: float) -> float:
    """Calculate the estimated final value from an investment and return."""

    if investment_amount <= 0:
        raise ValueError("Investment amount must be greater than zero.")
    return investment_amount * (1 + float(return_rate))


def compare_portfolios(
    investment_amount: float,
    stock_returns: Iterable[float],
    allocations: Iterable[float],
) -> dict[str, float]:
    """Return suggested/equal-weight returns, values, and their difference."""

    returns = [float(value) for value in stock_returns]
    weights = [float(value) for value in allocations]
    suggested_return = portfolio_return(returns, weights)
    equal_return = equal_weight_return(returns)
    suggested_value = final_value(investment_amount, suggested_return)
    equal_value = final_value(investment_amount, equal_return)
    return {
        "suggested_return": suggested_return,
        "equal_weight_return": equal_return,
        "suggested_final_value": suggested_value,
        "equal_weight_final_value": equal_value,
        "final_value_difference": suggested_value - equal_value,
    }


def decline_scenario(investment_amount: float, decline_rate: float = 0.10) -> dict[str, float | str]:
    """Calculate loss and remaining value when every stock declines equally."""

    if investment_amount <= 0:
        raise ValueError("Investment amount must be greater than zero.")
    if not 0 <= decline_rate <= 1:
        raise ValueError("Decline rate must be between zero and one.")
    loss = investment_amount * decline_rate
    return {
        "decline_rate": decline_rate,
        "loss": loss,
        "remaining_value": investment_amount - loss,
        "explanation": "The portfolio declines exactly 10% regardless of allocation because every selected stock declines equally.",
    }
