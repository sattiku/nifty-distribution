# Nifty 50 Distribution Analysis App

## Stack
- Python 3.x with virtual env in `.venv/`
- Streamlit for UI
- yfinance for market data
- pandas for data manipulation
- plotly for visualizations

## Entry Point
- `app.py` — run with `streamlit run app.py`

## What It Does
- Fetches 5 years of Nifty 50 closing prices via yfinance
- Computes percentage change over selectable periods (weekly, bi-weekly, monthly)
- Displays a distribution plot of those percentage changes
