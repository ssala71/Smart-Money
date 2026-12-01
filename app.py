"""Streamlit interface for the educational Smart Money portfolio engine."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from backend.calculations import compare_portfolios, decline_scenario, dollar_allocations
from backend.data_loader import DataValidationError, load_csv
from backend.dataset_validation import validate_project_dataset
from backend.portfolio_strategy import build_portfolio, get_strategy
from backend.score_normalization import PROFILE_WEIGHTS, add_profile_scores
from backend.stock_analysis import analyze_stocks
from backend.validation import (
    validate_allocations,
    validate_investment_amount,
    validate_risk_profile,
)


@st.cache_data
def load_and_analyze_dataset(csv_path: str) -> list[dict[str, object]]:
    rows = validate_project_dataset(load_csv(csv_path))
    return analyze_stocks(rows)


def format_analysis_table(analyses: list[dict[str, object]], profile: str) -> pd.DataFrame:
    scored = add_profile_scores(analyses, profile)
    table = pd.DataFrame(scored)[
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
    ].sort_values(["profile_score", "ticker"], ascending=[False, True])
    table = table.rename(
        columns={
            "ticker": "Ticker",
            "company_name": "Company",
            "sector": "Sector",
            "initial_price": "Initial Adj. Close",
            "final_price": "Final Adj. Close",
            "historical_return": "Historical Return",
            "annualized_volatility": "Annualized Volatility",
            "profile_score": f"{profile} Score",
        }
    )
    for column in ("Initial Adj. Close", "Final Adj. Close"):
        table[column] = table[column].map(lambda value: f"${value:,.2f}")
    for column in ("Historical Return", "Annualized Volatility"):
        table[column] = table[column].map(lambda value: f"{value:.2%}")
    table[f"{profile} Score"] = table[f"{profile} Score"].map(lambda value: f"{value:.3f}")
    return table


st.set_page_config(page_title="Smart Money — Portfolio Engine", layout="wide")
st.title("Smart Money: Stock Portfolio Suggestion Engine")
st.caption("Educational only — historical data does not predict future performance and this is not financial advice.")

csv_files = sorted(Path("data").glob("*.csv"))
if not csv_files:
    st.error("No CSV dataset was found in the data folder.")
    st.stop()

with st.sidebar:
    with st.form("portfolio_inputs"):
        st.header("Portfolio Inputs")
        amount_input = st.text_input(
            "Investment Amount ($)",
            value=st.session_state.get("pending_amount", "10000"),
            placeholder="e.g., 10000",
        )
        risk_profile = st.selectbox(
            "Risk Profile",
            list(PROFILE_WEIGHTS),
            index=list(PROFILE_WEIGHTS).index(
                st.session_state.get("pending_profile", "Balanced")
            ),
        )
        analyze_clicked = st.form_submit_button(
            "Analyze", type="primary", use_container_width=True
        )

if analyze_clicked:
    st.session_state["submitted_amount"] = amount_input
    st.session_state["submitted_profile"] = risk_profile
    st.session_state["analysis_requested"] = True
submitted_amount = st.session_state.get("submitted_amount")
submitted_profile = st.session_state.get("submitted_profile")
if (
    not st.session_state.get("analysis_requested", False)
    or submitted_amount is None
    or submitted_profile is None
):
    st.info("Enter an investment amount, choose a risk profile, and click Analyze to generate a portfolio.")
    st.stop()

amount_input = submitted_amount
risk_profile = submitted_profile

try:
    analyses = load_and_analyze_dataset(str(csv_files[0]))
except (DataValidationError, FileNotFoundError, ValueError) as error:
    st.error(f"Dataset validation error: {error}")
    st.stop()

investment_amount, amount_error = validate_investment_amount(amount_input)
try:
    profile = validate_risk_profile(risk_profile)
except ValueError as error:
    st.error(str(error))
    st.stop()

if amount_error or investment_amount is None:
    st.error(amount_error)
    st.stop()

st.subheader("1. Stock Analysis")
st.caption(f"Loaded and validated {csv_files[0].name} ({len(analyses)} stocks).")
st.dataframe(format_analysis_table(analyses, profile), hide_index=True, use_container_width=True)

if st.checkbox("Show historical-return chart"):
    chart_data = pd.DataFrame(
        {
            "Ticker": [str(stock["ticker"]) for stock in analyses],
            "Historical Return": [float(stock["historical_return"]) for stock in analyses],
        }
    ).set_index("Ticker")
    st.bar_chart(chart_data)

strategy = get_strategy(profile)
portfolio = build_portfolio(analyses, profile, investment_amount=investment_amount)
allocations = [float(stock["allocation"]) for stock in portfolio]
validate_allocations(allocations)
dollars = dollar_allocations(investment_amount, allocations)

st.subheader(f"2. Recommended {profile} Portfolio")
return_weight, stability_weight = strategy.scoring_weights
st.info(
    f"**How this profile works ({return_weight:.0%} return / {stability_weight:.0%} stability):** {strategy.explanation()}"
)

portfolio_rows = []
for stock, dollar_value in zip(portfolio, dollars):
    portfolio_rows.append(
        {
            "Ticker": stock["ticker"],
            "Company": stock["company_name"],
            "Sector": stock["sector"],
            "Historical Return": f"{float(stock['historical_return']):.2%}",
            "Annualized Volatility": f"{float(stock['annualized_volatility']):.2%}",
            "Profile Score": f"{float(stock['profile_score']):.3f}",
            "Allocation": f"{float(stock['allocation']):.0%}",
            "Dollar Allocation": f"${dollar_value:,.2f}",
        }
    )
st.dataframe(pd.DataFrame(portfolio_rows), hide_index=True, use_container_width=True)
st.caption(
    f"Selected exactly {len(portfolio)} stocks across {len({stock['sector'] for stock in portfolio})} sectors. "
    f"Allocations total {sum(allocations):.0%}; dollar allocations total ${sum(dollars):,.2f}."
)

with st.expander("Why these stocks were selected"):
    for rank, stock in enumerate(portfolio, start=1):
        st.markdown(
            f"{rank}. **{stock['ticker']} — {stock['sector']}** was the highest-scoring stock selected for its sector. "
            f"Historical return: **{float(stock['historical_return']):.2%}**; "
            f"profile score: **{float(stock['profile_score']):.3f}**."
        )

returns = [float(stock["historical_return"]) for stock in portfolio]
comparison = compare_portfolios(investment_amount, returns, allocations)
st.subheader("3. Suggested vs. Equal-Weight Comparison")
comparison_columns = st.columns(4)
comparison_columns[0].metric("Suggested Return", f"{comparison['suggested_return']:.2%}")
comparison_columns[1].metric("Equal-Weight Return", f"{comparison['equal_weight_return']:.2%}")
comparison_columns[2].metric("Suggested Final Value", f"${comparison['suggested_final_value']:,.2f}")
comparison_columns[3].metric("Equal-Weight Final Value", f"${comparison['equal_weight_final_value']:,.2f}")
st.caption(f"Difference between final values: ${comparison['final_value_difference']:,.2f}.")

scenario = decline_scenario(investment_amount)
st.subheader("4. Ten-Percent Decline Scenario")
scenario_columns = st.columns(2)
scenario_columns[0].metric("Loss", f"-${scenario['loss']:,.2f}")
scenario_columns[1].metric("Remaining Value", f"${scenario['remaining_value']:,.2f}")
st.info(str(scenario["explanation"]))

with st.expander("Limitations"):
    st.write(
        "Results use historical data from an approximately one-year period. Volatility is an estimate based on daily observations and the 252-trading-day convention. Taxes, fees, slippage, dividends not represented in the selected dataset, and other real-world costs are excluded. Dollar values are displayed to cents, and the application is educational—not financial advice."
    )
