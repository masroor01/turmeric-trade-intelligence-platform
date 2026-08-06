import numpy as np
import streamlit as st

from data import (
    FORECAST_ACCURACY,
    FORECAST_INTEGRATION_RECOMMENDATION,
    LIBERALIZATION,
    MARKET_STATE,
    MARKET_TIER,
    RCA_PERIOD_RECOMMENDATION,
    RCA_PERIODS,
    TARIFF_ESCALATION_NOTE,
    TARIFF_LIBERALIZATION_NOTE,
    TIER_RECOMMENDATION,
    TPM_COUNTRIES,
    TPM_MATRIX,
    US_BASELINE_EXPORT,
    US_ESCALATION_INDIA_SPECIFIC,
    US_ESCALATION_UNIFORM_WTO,
)

st.title(":material/lightbulb: Policy recommendation engine")
st.caption(
    "Synthesizes outputs from the other four engines into a recommendation, instead of leaving each "
    "reading siloed on its own page. Grounded in thesis Sec. 5 (Policy implications)."
)
st.markdown(
    "Pick a destination market and a domestic mandi below; the recommendation updates using the "
    "actual retention/forecast figures from the Market retention and AI Forecasting engines, plus "
    "whatever tariff scenario you last ran on the Trade Simulation engine."
)

# ---------------------------------------------------------------------------
# 1. Market-tier trade policy recommendation (Market Retention Engine input)
# ---------------------------------------------------------------------------
with st.container(border=True):
    st.subheader(":material/public: Trade policy — destination market")
    market = st.selectbox("Destination market", TPM_COUNTRIES, index=TPM_COUNTRIES.index("UAE"))
    retention = TPM_MATRIX.loc[market, market]
    tier = MARKET_TIER[market]

    with st.container(horizontal=True):
        st.metric("Self-retention", f"{retention:.2f}", border=True)
        st.metric("Tier", tier, border=True)

    st.info(f"**Recommendation:** {TIER_RECOMMENDATION[tier]}")

# ---------------------------------------------------------------------------
# 2. Forecasting integration recommendation (AI Price Forecasting Engine input)
# ---------------------------------------------------------------------------
with st.container(border=True):
    st.subheader(":material/query_stats: Price intelligence — domestic mandi")
    markets = sorted(FORECAST_ACCURACY["market"].unique(), key=lambda m: list(MARKET_STATE).index(m))
    mandi = st.selectbox("Domestic market", markets, format_func=lambda m: f"{m} ({MARKET_STATE[m]})")
    sub = FORECAST_ACCURACY[FORECAST_ACCURACY["market"] == mandi].sort_values("MAPE")
    best = sub.iloc[0]

    with st.container(horizontal=True):
        st.metric("Best model", best["model"], border=True)
        st.metric("MAPE", f"{best['MAPE']:.2f}%", border=True)

    if best["MAPE"] < 10:
        st.info(
            f"**Recommendation:** {mandi}'s {best['model']} forecast (MAPE {best['MAPE']:.2f}%) is "
            f"accurate enough for operational deployment. {FORECAST_INTEGRATION_RECOMMENDATION}"
        )
    else:
        st.warning(
            f"**Recommendation:** {mandi}'s best model still carries a {best['MAPE']:.2f}% MAPE — "
            "above the ~10% operational reliability threshold used in the thesis. Prioritize improving "
            "market arrival/price data coverage and frequency here before deploying automated forecasts."
        )

# ---------------------------------------------------------------------------
# 3. Export competitiveness recommendation (static, grounded — RCA trend doesn't change per session)
# ---------------------------------------------------------------------------
with st.container(border=True):
    st.subheader(":material/trending_up: Export competitiveness")
    peak = RCA_PERIODS.loc[RCA_PERIODS["mean_rca"].idxmax()]
    latest = RCA_PERIODS.iloc[-1]
    drop_pct = (peak["mean_rca"] - latest["mean_rca"]) / peak["mean_rca"] * 100
    st.metric(f"RCA change, {peak['period']} → {latest['period']}", f"{-drop_pct:.1f}%", border=True)
    st.info(f"**Recommendation:** {RCA_PERIOD_RECOMMENDATION}")

# ---------------------------------------------------------------------------
# 4. Tariff strategy — pulls the user's actual scenario from the simulator page
# ---------------------------------------------------------------------------
with st.container(border=True):
    st.subheader(":material/balance: Tariff strategy")

    lib_keys = [f"lib_{c}" for c in LIBERALIZATION["country"]]
    has_lib_state = any(k in st.session_state for k in lib_keys)

    if has_lib_state:
        sim = LIBERALIZATION.copy()
        sim["frac"] = [st.session_state.get(f"lib_{c}", 100) / 100.0 for c in sim["country"]]
        change = (sim["trade_creation"] * sim["frac"] + sim["trade_diversion"] * sim["frac"]).sum()
        base = sim["base_export"].sum()
        st.metric(
            "Your current liberalization scenario",
            f"{change / base * 100:+.2f}%",
            f"{change:+,.0f}k vs. baseline",
            border=True,
        )
    st.markdown(f"**Liberalization:** {TARIFF_LIBERALIZATION_NOTE}")

    st.divider()

    if "esc_tariff_pct" in st.session_state:
        regime = st.session_state.get("esc_regime", "")
        is_india_specific = str(regime).startswith("India")
        tariff_pct = st.session_state["esc_tariff_pct"]
        table = US_ESCALATION_INDIA_SPECIFIC if is_india_specific else US_ESCALATION_UNIFORM_WTO
        known = table.dropna(subset=["exports_after"])
        exports_after = float(np.interp(tariff_pct, known["tariff_pct"], known["exports_after"]))
        pct_change = (exports_after - US_BASELINE_EXPORT) / US_BASELINE_EXPORT * 100
        st.metric(
            f"Your current escalation scenario ({'India-specific' if is_india_specific else 'Uniform WTO'}, {tariff_pct}%)",
            f"{pct_change:+.2f}%",
            border=True,
            delta_color="inverse",
        )
    st.markdown(f"**Escalation risk:** {TARIFF_ESCALATION_NOTE}")

    if not has_lib_state and "esc_tariff_pct" not in st.session_state:
        st.caption(
            "Tip: visit the Tariff scenario simulator page first and run a scenario — this panel will "
            "then reflect your specific inputs instead of only the thesis's reported baseline figures."
        )

st.divider()
st.caption(
    "This engine applies simple threshold/lookup rules to figures already computed by the other "
    "engines -- it does not introduce new data beyond what's documented in data.py, and every "
    "recommendation text is grounded in thesis Sec. 5's four policy-implication pillars."
)
