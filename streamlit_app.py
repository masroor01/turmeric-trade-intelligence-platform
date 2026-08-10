import streamlit as st

st.set_page_config(
    page_title="TPFD | Turmeric Trade Performance & Forecasting Dashboard",
    page_icon=":material/spa:",
    layout="wide",
)

page = st.navigation(
    [
        st.Page("app_pages/home.py", title="Overview", icon=":material/home:"),
        st.Page("app_pages/competitiveness.py", title="Competitiveness tracker", icon=":material/trending_up:"),
        st.Page("app_pages/market_stability.py", title="Market stability", icon=":material/public:"),
        st.Page("app_pages/forecasting.py", title="Price forecast models", icon=":material/query_stats:"),
        st.Page("app_pages/tariff_simulator.py", title="Tariff scenario simulator", icon=":material/balance:"),
        st.Page("app_pages/policy_engine.py", title="Policy recommendations", icon=":material/lightbulb:"),
    ],
    position="top",
)

page.run()

st.divider()
st.caption(
    "Source: Pradeep A (2026), *Trade Performance and Price Forecasting for Turmeric in India*, "
    "PhD Thesis, Institute of Business and Policy Research, SKUAST-Kashmir. "
    "All figures reproduced from the thesis; this tool adds no external data."
)
