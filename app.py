from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from backend.data_loader import DataValidationError, load_csv
from backend.dataset_validation import validate_project_dataset
from backend.score_normalization import PROFILE_WEIGHTS, add_profile_scores
from backend.stock_analysis import analyze_stocks

ALLOCATION_WEIGHTS: dict[str, list[float]] = {
    "Conservative": [0.35, 0.30, 0.20, 0.15],
    "Balanced": [0.25, 0.25, 0.25, 0.25],
    "Growth": [0.40, 0.30, 0.20, 0.10],
}

PROFILE_DESCRIPTIONS: dict[str, str] = {
    "Conservative": (
        "Prioritizes price stability over aggressive gains by weighting Stability Score "
        "at 65% and Historical Return at 35%, then concentrating higher allocation weights "
        "in the top-ranked low-volatility picks."
    ),
    "Balanced": (
        "Balances growth and stability equally (50% Historical Return, 50% Stability Score) "
        "and distributes capital evenly (25% each) across four diversified stocks."
    ),
    "Growth": (
        "Prioritizes capital appreciation by weighting Historical Return at 75% and "
        "Stability Score at 25%, concentrating larger weights in the highest-scoring performers."
    ),
}


@st.cache_data
def load_and_analyze_dataset(csv_path_str: str) -> list[dict[str, object]]:
    """Load, validate, and compute return/volatility metrics for the dataset."""
    raw_rows = load_csv(csv_path_str)
    validated_rows = validate_project_dataset(raw_rows)
    return analyze_stocks(validated_rows)


def validate_investment_amount(raw_value: str) -> tuple[float | None, str | None]:
    """Validate user-entered dollar amount."""
    cleaned = raw_value.strip().replace("$", "").replace(",", "")
    if not cleaned:
        return None, "Please enter an investment amount."
    try:
        amount = float(cleaned)
    except ValueError:
        return None, "Invalid input. Please enter a numeric dollar amount (e.g., 10000)."
    if amount <= 0:
        return None, "Investment amount must be greater than $0."
    return amount, None


def select_portfolio(
    analyses: list[dict[str, object]], risk_profile: str
) -> tuple[list[dict[str, object]], list[float]]:
    """
    Score stocks with backend/score_normalization.py and select 4 stocks
    guaranteed to span at least 3 distinct sectors.
    """
    scored = add_profile_scores(analyses, risk_profile)
    ranked = sorted(
        scored,
        key=lambda s: (float(s["profile_score"]), float(s["historical_return"])),
        reverse=True,
    )

    selected: list[dict[str, object]] = []
    sectors_used: set[str] = set()

    for stock in ranked:
        if len(selected) == 4:
            break
        sector = str(stock["sector"])
        # Ensure pick #3 introduces a 2nd sector if picks #1 and #2 matched
        if len(selected) == 2 and len(sectors_used) < 2 and sector in sectors_used:
            continue
        # Ensure pick #4 introduces a 3rd sector if only 2 sectors are covered so far
        if len(selected) == 3 and len(sectors_used) < 3 and sector in sectors_used:
            continue
        selected.append(stock)
        sectors_used.add(sector)

    return selected, ALLOCATION_WEIGHTS[risk_profile]


# --- Page Setup ---
st.set_page_config(page_title="Smart Money — Portfolio Engine", layout="wide")
st.title("Smart Money: Stock Portfolio Suggestion Engine")
st.caption(
    "Educational tool only. Does not execute trades or guarantee future investment returns."
)

# --- Locate Dataset in data/ ---
csv_files = sorted(Path("data").glob("*.csv"))
if not csv_files:
    st.error("No CSV file found in the `data/` folder. Add your dataset CSV and reload.")
    st.stop()

if len(csv_files) == 1:
    selected_csv = csv_files[0]
else:
    selected_csv = st.sidebar.selectbox(
        "Dataset File", csv_files, format_func=lambda p: p.name
    )

try:
    analyses = load_and_analyze_dataset(str(selected_csv))
except (FileNotFoundError, DataValidationError, ValueError) as exc:
    st.error(f"Dataset validation error: {exc}")
    st.stop()

# --- Sidebar Inputs ---
st.sidebar.header("Portfolio Inputs")
amount_input = st.sidebar.text_input(
    "Investment Amount ($)", value="10000", placeholder="e.g., 10000"
)
risk_profile = st.sidebar.selectbox(
    "Risk Profile", list(PROFILE_WEIGHTS.keys()), index=1
)
st.sidebar.button("Generate Portfolio", type="primary")

# --- Section 1: Analyzed Stocks Overview ---
st.subheader("1. Historical Stock Analysis")
st.caption(f"Loaded and validated `{selected_csv.name}` ({len(analyses)} stocks).")

scored_all = add_profile_scores(analyses, risk_profile)
analysis_df = pd.DataFrame(scored_all)[
    [
        "ticker",
        "company_name",
        "sector",
        "initial_price",
        "final_price",
        "historical_return",
        "annualized_volatility",
        "profile_score",
    ]
].sort_values(by="profile_score", ascending=False)

display_all_df = analysis_df.copy()
display_all_df["initial_price"] = display_all_df["initial_price"].map(lambda x: f"${x:,.2f}")
display_all_df["final_price"] = display_all_df["final_price"].map(lambda x: f"${x:,.2f}")
display_all_df["historical_return"] = display_all_df["historical_return"].map(lambda x: f"{x:.2%}")
display_all_df["annualized_volatility"] = display_all_df["annualized_volatility"].map(lambda x: f"{x:.2%}")
display_all_df["profile_score"] = display_all_df["profile_score"].map(lambda x: f"{x:.3f}")
display_all_df.columns = [
    "Ticker",
    "Company Name",
    "Sector",
    "Initial Adj. Close",
    "Final Adj. Close",
    "Historical Return",
    "Annualized Volatility",
    f"{risk_profile} Score",
]

with st.expander("View All Analyzed Stocks", expanded=True):
    st.dataframe(display_all_df, hide_index=True)

# --- Validate Investment Amount ---
investment_amount, error_msg = validate_investment_amount(amount_input)
if error_msg is not None or investment_amount is None:
    st.error(error_msg)
    st.stop()

# --- Section 2: Suggested 4-Stock Portfolio ---
selected_stocks, weights = select_portfolio(analyses, risk_profile)
ret_weight, stab_weight = PROFILE_WEIGHTS[risk_profile]

st.subheader(f"2. Suggested {risk_profile} Portfolio")
st.info(
    f"**How `{risk_profile}` Works ({ret_weight:.0%} Return / {stab_weight:.0%} Stability):** "
    f"{PROFILE_DESCRIPTIONS[risk_profile]}"
)

portfolio_rows = []
for stock, weight in zip(selected_stocks, weights):
    dollar_alloc = investment_amount * weight
    portfolio_rows.append(
        {
            "Ticker": stock["ticker"],
            "Company Name": stock["company_name"],
            "Sector": stock["sector"],
            "Historical Return": f"{float(stock['historical_return']):.2%}",
            "Stability Score": f"{float(stock['stability_score']):.3f}",
            "Profile Score": f"{float(stock['profile_score']):.3f}",
            "Allocation %": f"{weight:.0%}",
            "Allocation ($)": f"${dollar_alloc:,.2f}",
        }
    )

st.dataframe(pd.DataFrame(portfolio_rows), hide_index=True)

sectors_covered = sorted({str(s["sector"]) for s in selected_stocks})
st.caption(
    f"Diversification check: {len(selected_stocks)} stocks across "
    f"{len(sectors_covered)} sectors ({', '.join(sectors_covered)}) | "
    f"Total Allocation: {sum(weights):.0%} (${investment_amount:,.2f})"
)

with st.expander("Why These Four Stocks Were Selected"):
    for rank, (stock, weight) in enumerate(zip(selected_stocks, weights), start=1):
        st.markdown(
            f"- **#{rank} {stock['ticker']} ({stock['company_name']} — {stock['sector']}):** "
            f"Achieved a **{risk_profile} Score of {float(stock['profile_score']):.3f}** "
            f"(Historical Return: {float(stock['historical_return']):.2%}, "
            f"Stability Score: {float(stock['stability_score']):.3f}), receiving a "
            f"**{weight:.0%} (${investment_amount * weight:,.2f})** allocation."
        )

# --- Section 3: Suggested vs. Equal-Weight Comparison ---
suggested_return = sum(
    float(s["historical_return"]) * w for s, w in zip(selected_stocks, weights)
)
suggested_final_value = investment_amount * (1 + suggested_return)

equal_weight = 0.25
equal_return = sum(float(s["historical_return"]) * equal_weight for s in selected_stocks)
equal_final_value = investment_amount * (1 + equal_return)

st.subheader("3. Portfolio Comparison: Suggested vs. Equal-Weight (25% Each)")
col1, col2 = st.columns(2)
with col1:
    st.metric("Suggested Portfolio Return", f"{suggested_return:.2%}")
    st.metric("Suggested Estimated Final Value", f"${suggested_final_value:,.2f}")
with col2:
    st.metric(
        "Equal-Weight Portfolio Return",
        f"{equal_return:.2%}",
        delta=f"{(suggested_return - equal_return):.2%} vs. Suggested",
    )
    st.metric(
        "Equal-Weight Estimated Final Value",
        f"${equal_final_value:,.2f}",
        delta=f"${(suggested_final_value - equal_final_value):,.2f}",
    )

# --- Section 4: 10% Market Decline Scenario ---
st.subheader("4. Hypothetical Scenario: 10% Decline Across All Selected Stocks")
st.write(
    "If all four selected stocks decline by **10%** from your initial investment:"
)
loss_amount = investment_amount * 0.10
remaining_value = investment_amount - loss_amount

s_col1, s_col2 = st.columns(2)
with s_col1:
    st.metric("Estimated Loss (-10%)", f"-${loss_amount:,.2f}")
with s_col2:
    st.metric("Remaining Portfolio Value", f"${remaining_value:,.2f}")
