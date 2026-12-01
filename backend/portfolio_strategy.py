"""Risk-profile strategies, sector selection, and deterministic allocations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from .score_normalization import PROFILE_WEIGHTS, add_profile_scores


class PortfolioStrategy(ABC):
    """Strategy interface for profile scoring and allocation rules."""

    profile: str
    allocation_weights: tuple[float, ...] = (0.25, 0.25, 0.25, 0.25)

    @property
    def scoring_weights(self) -> tuple[float, float]:
        return PROFILE_WEIGHTS[self.profile]

    @abstractmethod
    def allocation_sort_key(self, stock: dict[str, object]) -> tuple[object, ...]:
        """Return the deterministic ordering key for allocation."""

    @abstractmethod
    def explanation(self) -> str:
        """Explain the profile in user-facing language."""

    def allocate(self, selected: Iterable[dict[str, object]]) -> list[dict[str, object]]:
        ordered = sorted(selected, key=self.allocation_sort_key)
        if len(ordered) != len(self.allocation_weights):
            raise ValueError("Exactly four selected stocks are required for allocation.")
        return [
            {**stock, "allocation": weight}
            for stock, weight in zip(ordered, self.allocation_weights)
        ]


class ConservativeStrategy(PortfolioStrategy):
    profile = "Conservative"
    allocation_weights = (0.35, 0.30, 0.20, 0.15)

    def allocation_sort_key(self, stock: dict[str, object]) -> tuple[object, ...]:
        return (float(stock["annualized_volatility"]), str(stock["ticker"]))

    def explanation(self) -> str:
        return "Prioritizes stability with 35% return weight and 65% stability weight, then assigns more to lower-volatility stocks."


class BalancedStrategy(PortfolioStrategy):
    profile = "Balanced"
    allocation_weights = (0.25, 0.25, 0.25, 0.25)

    def allocation_sort_key(self, stock: dict[str, object]) -> tuple[object, ...]:
        return (str(stock["ticker"]),)

    def explanation(self) -> str:
        return "Balances historical return and stability equally and assigns 25% to each selected stock."


class GrowthStrategy(PortfolioStrategy):
    profile = "Growth"
    allocation_weights = (0.40, 0.30, 0.20, 0.10)

    def allocation_sort_key(self, stock: dict[str, object]) -> tuple[object, ...]:
        return (-float(stock["historical_return"]), str(stock["ticker"]))

    def explanation(self) -> str:
        return "Prioritizes historical return with 75% return weight and 25% stability weight, then assigns more to higher-return stocks."


STRATEGIES: dict[str, type[PortfolioStrategy]] = {
    "Conservative": ConservativeStrategy,
    "Balanced": BalancedStrategy,
    "Growth": GrowthStrategy,
}


def get_strategy(profile: str) -> PortfolioStrategy:
    """Return the strategy implementation for a validated profile."""

    try:
        return STRATEGIES[profile]()
    except KeyError as error:
        raise ValueError(f"Unknown risk profile: {profile}") from error


def select_one_stock_per_sector(
    analyses: Iterable[dict[str, object]],
    profile: str,
    *,
    stock_count: int = 4,
) -> list[dict[str, object]]:
    """Select the highest-scoring stock from each chosen sector.

    Sector winners are ranked by profile score and ticker so the four-stock
    portfolio is deterministic when the dataset contains more than four sectors.
    """

    if stock_count != 4:
        raise ValueError("The application requires exactly four selected stocks.")
    scored = add_profile_scores(analyses, profile)
    winners: dict[str, dict[str, object]] = {}
    for stock in scored:
        sector = str(stock["sector"])
        candidate_key = (-float(stock["profile_score"]), str(stock["ticker"]))
        current = winners.get(sector)
        if current is None or candidate_key < (
            -float(current["profile_score"]),
            str(current["ticker"]),
        ):
            winners[sector] = stock

    ranked_winners = sorted(
        winners.values(),
        key=lambda stock: (-float(stock["profile_score"]), str(stock["ticker"])),
    )
    if len(ranked_winners) < stock_count:
        raise ValueError("At least four sectors are required to select one stock per sector.")
    return ranked_winners[:stock_count]


def build_portfolio(
    analyses: Iterable[dict[str, object]], profile: str, *, investment_amount: float
) -> list[dict[str, object]]:
    """Select four sector winners and apply the selected strategy's weights."""

    if investment_amount <= 0:
        raise ValueError("Investment amount must be greater than zero.")
    strategy = get_strategy(profile)
    selected = select_one_stock_per_sector(analyses, profile)
    return strategy.allocate(selected)
