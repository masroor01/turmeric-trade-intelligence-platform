import altair as alt
import streamlit as st

from data import FORECAST_ACCURACY, MARKET_STATE

st.title(":material/query_stats: Price forecast model comparison")
st.caption("SARIMA vs. N-BEATS vs. GRU vs. XGBoost across 8 domestic markets (Thesis Tables 9-16, Sec 4.5)")

markets = sorted(FORECAST_ACCURACY["market"].unique(), key=lambda m: list(MARKET_STATE).index(m))

tab_market, tab_all = st.tabs(["Single market", "All markets side by side"])

with tab_market:
    market = st.selectbox("Market", markets, format_func=lambda m: f"{m} ({MARKET_STATE[m]})", key="mandi")
    sub = FORECAST_ACCURACY[FORECAST_ACCURACY["market"] == market].sort_values("MAPE")
    best = sub.iloc[0]

    with st.container(horizontal=True):
        st.metric("Best model", best["model"], border=True)
        st.metric("Best MAPE", f"{best['MAPE']:.2f}%", border=True)
        st.metric("Best RMSE", f"{best['RMSE']:,.1f}", border=True)
        worst = sub.iloc[-1]
        st.metric("Worst model", worst["model"], f"MAPE {worst['MAPE']:.2f}%", border=True, delta_color="off")

    metric_choice = st.segmented_control("Error metric", ["MAPE", "RMSE", "MAE"], default="MAPE", key="fc_metric")
    chart = alt.Chart(sub).mark_bar().encode(
        x=alt.X("model:N", title=None, sort="-y"),
        y=alt.Y(f"{metric_choice}:Q", title=metric_choice + (" (%)" if metric_choice == "MAPE" else "")),
        color=alt.Color("model:N", legend=None, scale=alt.Scale(scheme="oranges")),
        tooltip=["model", alt.Tooltip(f"{metric_choice}:Q", format=",.2f")],
    ).properties(height=350)
    st.altair_chart(chart, width="stretch")

    st.dataframe(
        sub[["model", "RMSE", "MAE", "MAPE"]].rename(columns={"MAPE": "MAPE (%)"}),
        hide_index=True,
        width="stretch",
    )

with tab_all:
    st.markdown("GRU's MAPE across every market — lower is better. Compare how forecastability varies by market.")
    gru = FORECAST_ACCURACY[FORECAST_ACCURACY["model"] == "GRU"].copy()
    gru["state"] = gru["market"].map(MARKET_STATE)
    chart = alt.Chart(gru).mark_bar(color="#c9820a").encode(
        x=alt.X("MAPE:Q", title="GRU MAPE (%)"),
        y=alt.Y("market:N", sort="x", title=None),
        tooltip=["market", "state", alt.Tooltip("MAPE:Q", format=".2f")],
    ).properties(height=320)
    st.altair_chart(chart, width="stretch")

    st.markdown("Full accuracy table, all markets and models:")
    pivot = FORECAST_ACCURACY.pivot(index="market", columns="model", values="MAPE").reindex(markets)
    st.dataframe(
        pivot.style.format("{:.2f}%").highlight_min(axis=1, color="#2e7d32"),
        width="stretch",
    )
    st.caption("Green = lowest MAPE (best) for that market. GRU wins in all 8 markets studied.")

    st.markdown(
        "**Why GRU wins everywhere:** its gated update/reset mechanism selectively retains relevant "
        "price history while discarding noise, letting it track nonlinear, multi-week dependencies "
        "that a purely seasonal linear model (SARIMA) or a data-hungry decomposition model "
        "(N-BEATS) can't. N-BEATS struggled most in thin, structurally unstable markets — Duggirala's "
        "144% MAPE is a near-total breakdown, driven by short, gappy series that don't give the "
        "model enough signal to generalize. XGBoost consistently placed second, nearly matching GRU "
        "in high-liquidity markets like Erode (0.13pp MAPE gap) and Cuddapah (0.29pp) where lagged "
        "features alone capture most of the signal."
    )
