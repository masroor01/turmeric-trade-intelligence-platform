import altair as alt
import pandas as pd
import streamlit as st

from data import MARKET_TIER, TPM_COUNTRIES, TPM_MATRIX

st.title(":material/public: Market stability & redistribution")
st.caption("Transition Probability Matrix, Markov chain analysis of India's turmeric export destinations (Thesis Table 8, Sec 4.4)")

st.markdown(
    "Diagonal values = probability a market **retains** its export-share ranking period to period. "
    "Off-diagonal values = probability share **shifts** to another destination. Rows sum to 1.00."
)

tab_heatmap, tab_explore, tab_retention = st.tabs(["Full matrix", "Explore a market", "Retention ranking"])

with tab_heatmap:
    long_df = TPM_MATRIX.reset_index().melt(id_vars="index", var_name="to", value_name="probability")
    long_df.columns = ["from_", "to", "probability"]
    heatmap = alt.Chart(long_df).mark_rect().encode(
        x=alt.X("to:N", title="To", sort=TPM_COUNTRIES),
        y=alt.Y("from_:N", title="From", sort=TPM_COUNTRIES),
        color=alt.Color("probability:Q", scale=alt.Scale(scheme="oranges"), title="Probability"),
        tooltip=["from_", "to", alt.Tooltip("probability:Q", format=".2f")],
    ).properties(height=480)
    text = alt.Chart(long_df).mark_text(fontSize=9).encode(
        x=alt.X("to:N", sort=TPM_COUNTRIES),
        y=alt.Y("from_:N", sort=TPM_COUNTRIES),
        text=alt.Text("probability:Q", format=".2f"),
        color=alt.condition(alt.datum.probability > 0.5, alt.value("white"), alt.value("black")),
    )
    st.altair_chart(heatmap + text, width="stretch")

with tab_explore:
    market = st.selectbox("Pick an export destination", TPM_COUNTRIES, index=TPM_COUNTRIES.index("UAE"))
    row = TPM_MATRIX.loc[market]
    retention = row[market]

    with st.container(horizontal=True):
        st.metric("Self-retention probability", f"{retention:.2f}", border=True)
        st.metric("Tier", MARKET_TIER[market], border=True)
        st.metric("Destinations it redistributes to", int((row.drop(market) > 0).sum()), border=True)

    outflow = row.drop(market)
    outflow = outflow[outflow > 0].sort_values(ascending=False).reset_index()
    outflow.columns = ["destination", "probability"]
    if not outflow.empty:
        st.markdown(f"**If {market} loses market share, where does it go?**")
        chart = alt.Chart(outflow).mark_bar(color="#c9820a").encode(
            x=alt.X("probability:Q", title="Transition probability"),
            y=alt.Y("destination:N", sort="-x", title=None),
            tooltip=["destination", alt.Tooltip("probability:Q", format=".2f")],
        ).properties(height=28 * len(outflow) + 40)
        st.altair_chart(chart, width="stretch")
    else:
        st.info(f"{market} shows 100% self-retention in this dataset — no observed share loss to other destinations.")

with tab_retention:
    st.markdown("Markets ranked by self-retention probability, colored by stability tier.")
    diag = pd.DataFrame(
        {"market": TPM_COUNTRIES, "retention": [TPM_MATRIX.loc[c, c] for c in TPM_COUNTRIES]}
    )
    diag["tier"] = diag["market"].map(MARKET_TIER)
    diag = diag.sort_values("retention", ascending=False)
    chart = alt.Chart(diag).mark_bar().encode(
        x=alt.X("retention:Q", title="Self-retention probability"),
        y=alt.Y("market:N", sort="-x", title=None),
        color=alt.Color("tier:N", title="Tier", scale=alt.Scale(scheme="set2")),
        tooltip=["market", "tier", alt.Tooltip("retention:Q", format=".2f")],
    ).properties(height=420)
    st.altair_chart(chart, width="stretch")
    st.markdown(
        "**Reading this:** UAE (0.71) and Bangladesh (0.63) anchor a *stable core* alongside USA "
        "(0.52) and Iran (0.45). Netherlands (0.01), Saudi Arabia (0.04), and South Africa (0.05) "
        "are almost entirely pass-through/re-export markets with negligible retention — trade policy "
        "there should focus on capturing volume opportunistically, not on long-term relationship-building."
    )
