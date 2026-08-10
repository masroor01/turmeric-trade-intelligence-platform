import streamlit as st

st.title(":material/spa: Turmeric Trade Performance & Forecasting Dashboard (TPFD)")
st.markdown(
    "Built from **Pradeep A's PhD thesis** *(SKUAST-Kashmir, IBPR, 2026)*, "
    "“Trade Performance and Price Forecasting for Turmeric in India,” "
    "covering export competitiveness, trade dynamics, price forecasting, and tariff exposure. "
    "Every number in this tool traces back to a specific table in the thesis — "
    "nothing here is projected or estimated beyond what's documented in it."
)
st.caption(
    "Structured as five integrated engines — Export Competitiveness, Market Retention, AI Price "
    "Forecasting, Trade/Tariff Simulation, and Policy Recommendation — rather than five unrelated "
    "pages. The Policy engine reads live figures from the other four instead of repeating static text."
)

with st.container(horizontal=True):
    st.metric("India's global export share", "72.1%", border=True)
    st.metric("Mean RCA, 2012-2023", "30.80", "-44% vs. 2002-11 peak", border=True, delta_color="inverse")
    st.metric("Best forecasting model", "GRU", "wins all 8 markets", border=True)
    st.metric("Full liberalization gain", "+6.11%", "USD 5.29M", border=True)

st.divider()

col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.subheader(":material/trending_up: Export Competitiveness Engine")
        st.markdown(
            "India's turmeric RCA/RSCA from 1992-2023 across three structurally distinct periods, "
            "plus cross-country and export-unit-value benchmarking against Myanmar, Ethiopia, "
            "Vietnam, and Indonesia."
        )
    with st.container(border=True):
        st.subheader(":material/query_stats: AI Price Forecasting Engine")
        st.markdown(
            "Compare SARIMA, N-BEATS, GRU, and XGBoost forecast accuracy (RMSE/MAE/MAPE) "
            "across all 8 domestic markets studied — Mumbai, Hingoli, Nizamabad, Warangal, "
            "Cuddapah, Duggirala, Erode, and Coimbatore."
        )
    with st.container(border=True):
        st.subheader(":material/lightbulb: Policy Recommendation Engine")
        st.markdown(
            "Synthesizes the other four engines' live figures into a recommendation for a chosen "
            "market or mandi — a genuine integration point, not a static summary page."
        )
with col2:
    with st.container(border=True):
        st.subheader(":material/public: Market Retention Engine")
        st.markdown(
            "Explore the Markov chain transition probability matrix for 13 export destinations — "
            "which markets are 'sticky' vs. which redistribute share elsewhere when they contract."
        )
    with st.container(border=True):
        st.subheader(":material/balance: Trade / Tariff Simulation Engine")
        st.markdown(
            "Run the thesis's SMART partial-equilibrium tariff model interactively — simulate "
            "partner-country liberalization or a US tariff escalation, India-specific vs. "
            "WTO-uniform."
        )

st.divider()
st.markdown(
    "**How to use this tool:** each page is self-contained — jump to whichever question you're "
    "asking. Numbers styled with an *(interpolated)* note are calculated between two "
    "thesis-reported scenarios using the same formula logic the thesis itself uses (documented "
    "on that page); everything else is a value printed directly in the thesis."
)
