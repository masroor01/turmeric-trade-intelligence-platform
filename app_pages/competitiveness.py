import altair as alt
import streamlit as st

from data import EUV, KENDALL_TAU, RCA_COUNTRIES, RCA_COUNTRIES_MEAN, RCA_INDIA, RCA_PERIODS

st.title(":material/trending_up: Export competitiveness tracker")
st.caption("Revealed Comparative Advantage (RCA) and Revealed Symmetric CA (RSCA), Thesis Sec. 4.1-4.3")

tab_trend, tab_countries, tab_price = st.tabs(["India's RCA trend", "Cross-country comparison", "Price competitiveness (EUV)"])

with tab_trend:
    st.markdown(
        "India's RCA index for turmeric exports, 1992-2023. Structural breaks were confirmed at "
        "2001 and 2011 via Chow-type breakpoint tests (F = 16.30 and 12.34, both p < 0.01), "
        "splitting the series into three periods."
    )

    metric_choice = st.segmented_control("Metric", ["RCA", "RSCA"], default="RCA", key="rca_metric")
    metric_col = "rca" if metric_choice == "RCA" else "rsca"

    year_scale = alt.Scale(domain=[1991.5, 2023.5], nice=False, zero=False)
    bands = alt.Chart(RCA_PERIODS.assign(start=RCA_PERIODS["start"] - 0.5, end=RCA_PERIODS["end"] + 0.5)).mark_rect(opacity=0.08).encode(
        x=alt.X("start:Q", title="Year", scale=year_scale),
        x2="end:Q",
        color=alt.Color("period:N", legend=alt.Legend(title="Period")),
    )
    line = alt.Chart(RCA_INDIA).mark_line(point=True, color="#c9820a").encode(
        x=alt.X("year:Q", title="Year", scale=year_scale, axis=alt.Axis(format="d")),
        y=alt.Y(f"{metric_col}:Q", title=metric_choice),
        tooltip=["year", alt.Tooltip(f"{metric_col}:Q", title=metric_choice, format=".2f")],
    )
    st.altair_chart((bands + line).properties(height=380), width="stretch")

    st.markdown(
        f"**Kendall rank correlation:** RCA tau-b = {KENDALL_TAU['rca']}, "
        f"RSCA tau-b = {KENDALL_TAU['rsca']} (both p < {KENDALL_TAU['p_value']}) — "
        "a statistically significant declining trend, though still a *moderation*, not a collapse: "
        "even the 2012-23 range (27-36) is far above the RCA of 5-10 typical for developing-country exporters."
    )

    with st.container(border=True):
        st.subheader("Period summary")
        st.dataframe(
            RCA_PERIODS[["period", "label", "mean_rca", "mean_rsca"]].rename(
                columns={"period": "Period", "label": "Character", "mean_rca": "Mean RCA", "mean_rsca": "Mean RSCA"}
            ),
            hide_index=True,
            width="stretch",
        )

with tab_countries:
    st.markdown("India vs. the four other major exporters with rising RCA presence, 2012-2022 (Table 6).")
    countries = st.multiselect(
        "Countries to compare",
        ["India", "Myanmar", "Ethiopia", "Vietnam", "Indonesia"],
        default=["India", "Myanmar", "Ethiopia"],
    )
    if countries:
        long_df = RCA_COUNTRIES.melt(id_vars="year", value_vars=countries, var_name="country", value_name="rca")
        chart = alt.Chart(long_df).mark_line(point=True).encode(
            x=alt.X("year:O", title="Year"),
            y=alt.Y("rca:Q", title="RCA"),
            color=alt.Color("country:N", title="Country"),
            tooltip=["year", "country", alt.Tooltip("rca:Q", format=".2f")],
        ).properties(height=380)
        st.altair_chart(chart, width="stretch")

        with st.container(horizontal=True):
            for c in countries:
                st.metric(f"{c} mean RCA", f"{RCA_COUNTRIES_MEAN[c]:.2f}", border=True)
    else:
        st.info("Select at least one country to plot.")

with tab_price:
    st.markdown(
        "Export Unit Value (USD/tonne) captures *price* competitiveness — quantity alone (RCA) "
        "doesn't show whether a country competes on price or premium positioning (Table 7)."
    )
    exporters = st.multiselect(
        "Exporters",
        ["India", "Myanmar", "Indonesia", "Vietnam", "Ethiopia"],
        default=["India", "Vietnam", "Myanmar"],
        key="euv_exporters",
    )
    if exporters:
        cols = [f"{e}_euv" for e in exporters]
        long_df = EUV.melt(id_vars="year", value_vars=cols, var_name="exporter", value_name="euv")
        long_df["exporter"] = long_df["exporter"].str.replace("_euv", "", regex=False)
        chart = alt.Chart(long_df).mark_line(point=True).encode(
            x=alt.X("year:O", title="Year"),
            y=alt.Y("euv:Q", title="Export unit value (USD/tonne)"),
            color=alt.Color("exporter:N", title="Exporter"),
            tooltip=["year", "exporter", alt.Tooltip("euv:Q", format=",.0f")],
        ).properties(height=380)
        st.altair_chart(chart, width="stretch")
        st.markdown(
            "India combines a **high export share (>60%)** with a **mid-range EUV (USD 1,271-1,945)** — "
            "dominance built on volume plus reasonable price realization, not premium pricing. "
            "Vietnam shows the opposite: very high EUV (up to USD 4,420) but under 3% export share — "
            "a niche, high-value strategy rather than bulk trade."
        )
    else:
        st.info("Select at least one exporter to plot.")
