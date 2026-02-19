import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Nifty 50 Returns Distribution", layout="wide")
st.title("Nifty 50 — Returns Distribution")

PERIOD_MAP = {
    "Weekly": 5,
    "Bi-Weekly": 10,
    "Monthly": 21,
}


@st.cache_data(ttl=3600)
def fetch_nifty_data():
    ticker = yf.Ticker("^NSEI")
    df = ticker.history(period="5y")
    return df[["Close"]].copy()


df = fetch_nifty_data()

st.sidebar.header("Settings")
period_label = st.sidebar.selectbox("Return period", list(PERIOD_MAP.keys()))
trading_days = PERIOD_MAP[period_label]

pct_change = df["Close"].pct_change(periods=trading_days).dropna() * 100
pct_change.name = "Return (%)"

col1, col2 = st.columns([2, 1])

with col1:
    fig = px.histogram(
        pct_change,
        nbins=50,
        title=f"{period_label} Return Distribution (last 5 years)",
        labels={"value": "Return (%)", "count": "Frequency"},
        opacity=0.75,
    )
    fig.update_layout(
        xaxis_title="Return (%)",
        yaxis_title="Frequency",
        showlegend=False,
        bargap=0.05,
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Summary Statistics")
    stats = pct_change.describe().round(2)
    st.dataframe(stats)
    st.metric("Positive returns", f"{(pct_change > 0).mean():.1%}")
    st.metric("Negative returns", f"{(pct_change < 0).mean():.1%}")

st.subheader("Raw Closing Prices")
st.line_chart(df["Close"])
