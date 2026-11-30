"""Normalize stock-analysis values and calculate risk-profile scores."""

from __future__ import annotations

from collections.abc import Iterable


PROFILE_WEIGHTS: dict[str, tuple[float, float]] = {
    "Conservative": (0.35, 0.65),
    "Balanced": (0.50, 0.50),
    "Growth": (0.75, 0.25),
}


def normalize(value: float, minimum: float, maximum: float) -> float:
    """Normalize a value to 0–1, using 0.5 when the range is constant."""

    if maximum < minimum:
        raise ValueError("Maximum value cannot be less than minimum value.")
    if maximum == minimum:
        return 0.5
    return (value - minimum) / (maximum - minimum)


def normalize_values(values: Iterable[float]) -> list[float]:
    """Normalize all values in an iterable using the same observed range."""

    values_list = list(values)
    if not values_list:
        return []
    minimum = min(values_list)
    maximum = max(values_list)
    return [normalize(value, minimum, maximum) for value in values_list]


def stability_score(normalized_volatility: float) -> float:
    """Convert normalized volatility into a higher-is-better stability score."""

    if not 0 <= normalized_volatility <= 1:
        raise ValueError("Normalized volatility must be between 0 and 1.")
    return 1 - normalized_volatility


def profile_score(
    normalized_return: float,
    stability: float,
    profile: str,
) -> float:
    """Calculate a profile score from normalized return and stability."""

    try:
        return_weight, stability_weight = PROFILE_WEIGHTS[profile]
    except KeyError as error:
        valid_profiles = ", ".join(PROFILE_WEIGHTS)
        raise ValueError(f"Unknown risk profile. Choose one of: {valid_profiles}.") from error

    if not 0 <= normalized_return <= 1 or not 0 <= stability <= 1:
        raise ValueError("Normalized return and stability must be between 0 and 1.")
    return (return_weight * normalized_return) + (stability_weight * stability)


def add_profile_scores(
    analyses: Iterable[dict[str, object]],
    profile: str,
) -> list[dict[str, object]]:
    """Return analysis records with normalized values and the selected score."""

    records = [dict(analysis) for analysis in analyses]
    if not records:
        return []

    normalized_returns = normalize_values(
        float(record["historical_return"]) for record in records
    )
    normalized_volatilities = normalize_values(
        float(record["annualized_volatility"]) for record in records
    )

    for record, normalized_return, normalized_volatility in zip(
        records, normalized_returns, normalized_volatilities
    ):
        stability = stability_score(normalized_volatility)
        record["normalized_return"] = normalized_return
        record["normalized_volatility"] = normalized_volatility
        record["stability_score"] = stability
        record["profile_score"] = profile_score(normalized_return, stability, profile)
    return records
