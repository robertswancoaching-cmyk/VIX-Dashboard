import streamlit as st
import numpy as np
import pandas as pd
import yfinance as yf
from scipy.stats import norm

st.set_page_config(layout="wide")
st.title("VIX Gamma Convexity Dashboard")

st.sidebar.header("Controls")
DTE = st.sidebar.slider("Days to Expiry", 5, 30, 14)
VVIX_MIN, VVIX_MAX = st.sidebar.slider("VVIX Range", 60, 150, (80, 120))
SHOCK = st.sidebar.slider("VIX Shock %", 2, 15, 5)

vix = yf.download("^VIX", period="2y")["Close"]
vvix = yf.download("^VVIX", period="2y")["Close"]

vix_ret = vix.pct_change() * 100

current_vix = float(vix.iloc[-1])
current_vvix = float(vvix.iloc[-1])
daily_move = float(vix_ret.iloc[-1])

trade_ok = (
    current_vvix > VVIX_MIN and
    current_vvix < VVIX_MAX and
    daily_move > SHOCK
)

st.metric("VIX", round(current_vix, 2))
st.metric("VVIX", round(current_vvix, 2))
st.metric("Daily VIX Move", f"{daily_move:.2f}%")

st.subheader("Status")
st.success("TRADE ENABLED") if trade_ok else st.error("NO TRADE")

def gamma(S, K, T, sigma):
    d1 = (np.log(S/K) + 0.5*sigma**2*T)/(sigma*np.sqrt(T))
    return norm.pdf(d1)/(S*sigma*np.sqrt(T))

strikes = np.linspace(current_vix*0.9, current_vix*1.1, 10)
rows = []

for K in strikes:
    g = gamma(current_vix, K, DTE/365, current_vix/100)
    price = max(0.5, abs(current_vix-K))
    rows.append({"Strike": round(K,1), "Gamma/$": g/price})

df = pd.DataFrame(rows).sort_values("Gamma/$", ascending=False)
st.dataframe(df)
