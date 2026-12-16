# Turmeric Trade Performance & Forecasting Dashboard (TPFD)

A decision-support dashboard built from **Pradeep A's PhD thesis**, *"Trade Performance and Price Forecasting for Turmeric in India"* (Institute of Business and Policy Research, SKUAST-Kashmir, 2026).

Live app: https://turmeric-trade-performance-and-forecasting-dashboard.streamlit.app

## What it covers

Figures come from the thesis's tables; values calculated between reported tariff scenarios are labelled as such. Five integrated engines:

- **Export Competitiveness** — India's turmeric RCA/RSCA trend, 1992–2023, plus cross-country and export-unit-value benchmarking
- **Market Retention** — Markov chain transition probability matrix across 13 export destinations
- **AI Price Forecasting** — SARIMA, N-BEATS, GRU, and XGBoost forecast accuracy across 8 domestic markets
- **Trade / Tariff Simulation** — interactive SMART partial-equilibrium model (partner-country liberalization, US tariff escalation)
- **Policy Recommendation** — rule-based recommendations for the market, mandi and tariff scenario selected in the other modules

## Running locally

```bash
python -m venv .venv
.venv\Scripts\activate       # Windows
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Source

Pradeep A (2026), *Trade Performance and Price Forecasting for Turmeric in India*, PhD Thesis, Institute of Business and Policy Research, Sher-e-Kashmir University of Agricultural Sciences & Technology of Kashmir (SKUAST-K).
