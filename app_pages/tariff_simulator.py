import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from data import (
    LIBERALIZATION,
    US_BASELINE_EXPORT,
    US_COMPETITOR_GAINS,
    US_ESCALATION_INDIA_SPECIFIC,
    US_ESCALATION_UNIFORM_WTO,
)

st.title(":material/balance: Tariff scenario simulator")
st.caption("SMART partial-equilibrium model, replicated from thesis Sec 3.2.4 & 4.6")

tab_lib, tab_esc = st.tabs(["Partner-country liberalization", "US tariff escalation"])

# ---------------------------------------------------------------------------
with tab_lib:
    st.markdown(
        "The thesis reports **full removal (0%)** of applied tariffs by 5 partner countries on "
        "Indian turmeric, using 2023 baseline trade. Because trade creation and trade diversion "
        "both scale **linearly** in the tariff-rate change under the SMART formulas "
        "(TC = M₀·e·ΔT/(1+T₀)), sliding to a *partial* liberalization scales the thesis's reported "
        "full-removal effects proportionally — this is formula-exact, not a guess."
    )

    cols = st.columns(len(LIBERALIZATION))
    fractions = {}
    for col, (_, row) in zip(cols, LIBERALIZATION.iterrows()):
        with col:
            fractions[row["country"]] = st.slider(
                f"{row['country']} ({row['old_duty']}% → ?)",
                0, 100, 100, step=5, format="%d%%", key=f"lib_{row['country']}",
            ) / 100.0

    sim = LIBERALIZATION.copy()
    sim["frac_removed"] = sim["country"].map(fractions)
    sim["sim_creation"] = sim["trade_creation"] * sim["frac_removed"]
    sim["sim_diversion"] = sim["trade_diversion"] * sim["frac_removed"]
    sim["change"] = sim["sim_creation"] + sim["sim_diversion"]
    sim["new_export"] = sim["base_export"] + sim["change"]
    sim["new_duty"] = sim["old_duty"] * (1 - sim["frac_removed"])

    total_base = sim["base_export"].sum()
    total_change = sim["change"].sum()
    total_new = total_base + total_change

    with st.container(horizontal=True):
        st.metric("Baseline exports (2023)", f"${total_base:,.0f}k", border=True)
        st.metric(
            "Simulated exports",
            f"${total_new:,.0f}k",
            f"{total_change:+,.0f}k ({total_change / total_base * 100:+.2f}%)",
            border=True,
        )
        st.metric("Trade creation", f"${sim['sim_creation'].sum():+,.0f}k", border=True)
        st.metric("Trade diversion", f"${sim['sim_diversion'].sum():+,.0f}k", border=True)

    chart = alt.Chart(sim).mark_bar().encode(
        x=alt.X("country:N", title=None),
        y=alt.Y("change:Q", title="Export change (USD '000)"),
        color=alt.condition(alt.datum.change > 0, alt.value("#2e7d32"), alt.value("#c62828")),
        tooltip=["country", alt.Tooltip("new_duty:Q", title="New duty %", format=".2f"),
                 alt.Tooltip("change:Q", title="Export change ($'000)", format=",.1f")],
    ).properties(height=300)
    st.altair_chart(chart, width="stretch")

    st.dataframe(
        sim[["country", "old_duty", "new_duty", "base_export", "sim_creation", "sim_diversion", "new_export"]]
        .rename(columns={
            "country": "Country", "old_duty": "Old duty %", "new_duty": "New duty %",
            "base_export": "Base export ($'000)", "sim_creation": "Trade creation ($'000)",
            "sim_diversion": "Trade diversion ($'000)", "new_export": "Simulated export ($'000)",
        }).style.format({
            "Old duty %": "{:.2f}", "New duty %": "{:.2f}", "Base export ($'000)": "{:,.2f}",
            "Trade creation ($'000)": "{:+,.2f}", "Trade diversion ($'000)": "{:+,.2f}",
            "Simulated export ($'000)": "{:,.2f}",
        }),
        hide_index=True, width="stretch",
    )
    st.caption(
        "At 100% (default) this reproduces the thesis's Table 17/18 exactly: +6.11% "
        "(+USD 5,289.09k), 88.9% of which is trade creation."
    )

    lib_export = sim[["country", "old_duty", "new_duty", "base_export", "sim_creation", "sim_diversion", "new_export", "change"]].rename(
        columns={
            "country": "country", "old_duty": "old_duty_pct", "new_duty": "new_duty_pct",
            "base_export": "base_export_usd_000", "sim_creation": "trade_creation_usd_000",
            "sim_diversion": "trade_diversion_usd_000", "new_export": "simulated_export_usd_000",
            "change": "export_change_usd_000",
        }
    )
    lib_export = pd.concat(
        [lib_export, pd.DataFrame([{
            "country": "TOTAL", "old_duty_pct": None, "new_duty_pct": None,
            "base_export_usd_000": total_base, "trade_creation_usd_000": sim["sim_creation"].sum(),
            "trade_diversion_usd_000": sim["sim_diversion"].sum(), "simulated_export_usd_000": total_new,
            "export_change_usd_000": total_change,
        }])],
        ignore_index=True,
    )
    st.download_button(
        "Download scenario as CSV",
        data=lib_export.to_csv(index=False),
        file_name="turmeric_tariff_liberalization_scenario.csv",
        mime="text/csv",
        icon=":material/download:",
    )

# ---------------------------------------------------------------------------
with tab_esc:
    st.markdown(
        "Simulated impact of a US tariff hike on India's turmeric exports. The thesis reports "
        "**four anchor points** (10%, 25%, 50%, 100%) for each regime; values between anchors are "
        "**linearly interpolated** from those exact reported points (trade creation is provably "
        "linear in the tariff per the SMART formula; trade diversion is not, since capacity "
        "constraints bind as India's exports approach zero — so interpolation, not a formula "
        "extrapolation, is used for it)."
    )

    regime = st.radio(
        "Regime", ["India-specific (reciprocal tariff on India only)", "Uniform (WTO-wide tariff, all suppliers)"],
        horizontal=True, key="esc_regime",
    )
    is_india_specific = regime.startswith("India")
    table = US_ESCALATION_INDIA_SPECIFIC if is_india_specific else US_ESCALATION_UNIFORM_WTO

    known = table.dropna(subset=["exports_after"])
    tariff_pct = st.slider("US tariff increase on turmeric", 0, 100, 10, step=5, format="%d%%", key="esc_tariff_pct")

    exports_after = float(np.interp(tariff_pct, known["tariff_pct"], known["exports_after"]))
    change = exports_after - US_BASELINE_EXPORT
    pct_change = change / US_BASELINE_EXPORT * 100

    is_anchor = tariff_pct in known["tariff_pct"].values
    is_gap = not is_anchor and not is_india_specific and 25 < tariff_pct < 100
    note = " (thesis-reported value)" if is_anchor else (
        " (interpolated across a wide reported gap — treat as illustrative)" if is_gap else " (interpolated)"
    )

    with st.container(horizontal=True):
        st.metric("Baseline US exports", f"${US_BASELINE_EXPORT:,.0f}k", border=True)
        st.metric("Simulated US exports" + note, f"${exports_after:,.0f}k", f"{pct_change:+.2f}%", border=True, delta_color="inverse")

    if is_india_specific:
        st.markdown("**Who gains from diverted trade at this tariff level?**")
        comp = US_COMPETITOR_GAINS[US_COMPETITOR_GAINS["tariff_pct"].isin([10, 25, 50, 100])]
        nearest = min([10, 25, 50, 100], key=lambda x: abs(x - tariff_pct))
        comp_at = comp[comp["tariff_pct"] == nearest]
        chart = alt.Chart(comp_at).mark_bar(color="#c9820a").encode(
            x=alt.X("gain:Q", title=f"Gain at nearest reported anchor ({nearest}%), USD '000"),
            y=alt.Y("exporter:N", sort="-x", title=None),
            tooltip=["exporter", alt.Tooltip("gain:Q", format=",.2f")],
        ).properties(height=260)
        st.altair_chart(chart, width="stretch")
        st.caption(
            f"Shown at the nearest thesis-reported anchor ({nearest}%) rather than interpolated, "
            "since per-competitor breakdowns are only reported at the four exact scenarios."
        )
    else:
        st.info(
            "Under a uniform WTO-wide tariff, trade diversion is negligible (all suppliers face the "
            "same cost increase) — India's loss is driven almost entirely by demand contraction, "
            "not by competitors gaining share."
        )

    st.divider()
    st.markdown("**All four reported anchor points, both regimes:**")
    comp_df = pd.DataFrame({
        "Tariff": ["10%", "25%", "50%", "100%"],
        "India-specific: export change": [
            f"{US_ESCALATION_INDIA_SPECIFIC.loc[US_ESCALATION_INDIA_SPECIFIC.tariff_pct == t, 'exports_after'].iat[0] - US_BASELINE_EXPORT:+,.0f}k"
            for t in [10, 25, 50, 100]
        ],
        "Uniform WTO: export change": [
            (f"{US_ESCALATION_UNIFORM_WTO.loc[US_ESCALATION_UNIFORM_WTO.tariff_pct == t, 'exports_after'].iat[0] - US_BASELINE_EXPORT:+,.0f}k"
             if not US_ESCALATION_UNIFORM_WTO.loc[US_ESCALATION_UNIFORM_WTO.tariff_pct == t, 'exports_after'].isna().iat[0]
             else "not reported in thesis")
            for t in [10, 25, 50, 100]
        ],
    })
    st.dataframe(comp_df, hide_index=True, width="stretch")
    st.markdown(
        "**The key finding:** at every tariff level, the India-specific hit is far larger than the "
        "uniform one (e.g. -12.12% vs. -7.12% at 10%) — proof that India's disadvantage in the US "
        "market is about **discriminatory targeting**, not cost or quality competitiveness."
    )

    scenario_row = pd.DataFrame([{
        "regime": "India-specific" if is_india_specific else "Uniform WTO",
        "tariff_pct": tariff_pct,
        "is_thesis_reported_anchor": is_anchor,
        "baseline_export_usd_000": US_BASELINE_EXPORT,
        "simulated_export_usd_000": exports_after,
        "export_change_usd_000": change,
        "export_change_pct": pct_change,
    }])
    esc_export = scenario_row
    if is_india_specific:
        competitor_at_nearest = comp_at.rename(columns={"tariff_pct": "nearest_reported_anchor_pct", "gain": "gain_usd_000"})
        esc_export = pd.concat([scenario_row, pd.DataFrame([{}]), competitor_at_nearest], ignore_index=True)

    st.download_button(
        "Download scenario as CSV",
        data=esc_export.to_csv(index=False),
        file_name="turmeric_us_tariff_escalation_scenario.csv",
        mime="text/csv",
        icon=":material/download:",
    )
