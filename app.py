import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
import numpy as np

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

# Build a detail dataframe with start/end dates and prices
returns_df = pd.DataFrame({
    "End Date": df.index[trading_days:],
    "Start Date": df.index[:-trading_days].values,
    "Start Price": df["Close"].iloc[:-trading_days].values,
    "End Price": df["Close"].iloc[trading_days:].values,
})
returns_df["Return (%)"] = (
    (returns_df["End Price"] - returns_df["Start Price"]) / returns_df["Start Price"] * 100
)
returns_df["Start Date"] = returns_df["Start Date"].dt.date
returns_df["End Date"] = returns_df["End Date"].dt.date
returns_df["Start Price"] = returns_df["Start Price"].round(2)
returns_df["End Price"] = returns_df["End Price"].round(2)
returns_df["Return (%)"] = returns_df["Return (%)"].round(2)

col1, col2 = st.columns([2, 1])

with col1:
    fig = px.histogram(
        returns_df,
        x="Return (%)",
        nbins=50,
        title=f"{period_label} Return Distribution (last 5 years)",
        opacity=0.75,
    )
    fig.update_layout(
        xaxis_title="Return (%)",
        yaxis_title="Frequency",
        showlegend=False,
        bargap=0.05,
    )
    event = st.plotly_chart(fig, use_container_width=True, on_select="rerun", key="hist")
    st.caption("Click on a bar to see the individual periods in that bucket.")

with col2:
    st.subheader("Summary Statistics")
    stats = returns_df["Return (%)"].describe().round(2)
    st.dataframe(stats)
    st.metric("Positive returns", f"{(returns_df['Return (%)'] > 0).mean():.1%}")
    st.metric("Negative returns", f"{(returns_df['Return (%)'] < 0).mean():.1%}")

# Show detail table when a bar is selected
if event and event.selection and event.selection.point_indices:
    filtered = returns_df.iloc[event.selection.point_indices].sort_values("Return (%)")
    ret_min = filtered["Return (%)"].min()
    ret_max = filtered["Return (%)"].max()

    st.subheader(f"Periods with return between {ret_min:.2f}% and {ret_max:.2f}% ({len(filtered)} periods)")

    def color_return(val):
        if val > 0:
            return "color: green"
        elif val < 0:
            return "color: red"
        return ""

    styled = (
        filtered[["Start Date", "End Date", "Return (%)", "Start Price", "End Price"]]
        .style.applymap(color_return, subset=["Return (%)"])
        .format({"Return (%)": "{:.2f}", "Start Price": "{:.2f}", "End Price": "{:.2f}"})
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)

st.subheader("Raw Closing Prices")
st.line_chart(df["Close"])
