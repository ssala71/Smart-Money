"""Validation rules shared by the Streamlit interface and tests."""

from __future__ import annotations

from collections.abc import Iterable

from .score_normalization import PROFILE_WEIGHTS


def validate_investment_amount(value: object) -> tuple[float | None, str | None]:
    """Return a positive investment amount or a user-facing error message."""

    if value is None:
        return None, "Please enter an investment amount."
    cleaned = str(value).strip().replace("$", "").replace(",", "")
    if not cleaned:
        return None, "Please enter an investment amount."
    try:
        amount = float(cleaned)
    except (TypeError, ValueError):
        return None, "Invalid input. Please enter a numeric dollar amount."
    if amount <= 0:
        return None, "Investment amount must be greater than $0."
    return amount, None


def validate_risk_profile(profile: str) -> str:
    """Validate and return a supported risk profile."""

    if profile not in PROFILE_WEIGHTS:
        valid = ", ".join(PROFILE_WEIGHTS)
        raise ValueError(f"Unknown risk profile. Choose one of: {valid}.")
    return profile


def validate_allocations(allocations: Iterable[float], *, tolerance: float = 1e-9) -> list[float]:
    """Validate four non-negative percentages totaling 100%."""

    values = [float(value) for value in allocations]
    if len(values) != 4:
        raise ValueError("Exactly four allocation percentages are required.")
    if any(value < 0 for value in values):
        raise ValueError("Allocation percentages cannot be negative.")
    if abs(sum(values) - 1.0) > tolerance:
        raise ValueError("Allocation percentages must total exactly 100%.")
    return values
