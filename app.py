import streamlit as st
import pandas as pd
import json
import os
import glob
from datetime import datetime

st.set_page_config(page_title="Quant Trading Desk", layout="wide")
st.title("Quantitative Trading Desk — Live Production Dashboard")

if st.button("🔄 Refresh Live Data"):
    st.rerun()

# Latest desk_snapshot JSON file automatically dhundhein
base_dir = r"C:\Users\nishant"
snapshot_files = sorted(glob.glob(os.path.join(base_dir, "desk_snapshot_*.json")), reverse=True)

if snapshot_files:
    latest_file = snapshot_files[0]
    with open(latest_file, "r") as f:
        data = json.load(f)

    st.caption(f"Live Source: `{os.path.basename(latest_file)}` | Updated: {data.get('timestamp', 'N/A')}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("NIFTY Spot", f"₹{data['spot_ltp']:,.2f}")
    c2.metric("Nearest Future", f"₹{data['nearest_future']['ltp']:,.2f}")
    c3.metric("Basis", f"{data['nearest_future']['basis']:+.2f} pts")
    c4.metric("ATM Strike", data["atm_strike"])

    st.subheader("ATM ±200 Option Chain")
    st.dataframe(pd.DataFrame(data["option_chain"]), use_container_width=True)
else:
    st.warning(f"`{base_dir}` folder mein koi bhi `desk_snapshot_*.json` file nahi mili.")
    st.write("Is folder mein maujood JSON files:", [f for f in os.listdir(base_dir) if f.endswith(".json")])

st.divider()

# Trade Input Form (CSV + Safe Queue for Excel Sync)
st.subheader("Log New Trade (Auto-Queued for Excel Journal)")
with st.form("trade_form"):
    col1, col2, col3, col4 = st.columns(4)
    strategy = col1.selectbox("Strategy", [
        "Volatility Relative Value",
        "Defined-Risk Options",
        "Pairs / Relative Value",
        "Carry & Basis",
        "Other"
    ])
    strike = col2.number_input("Strike", value=25700, step=50)
    opt_type = col3.selectbox("Option Type", ["Call", "Put"])
    entry_price = col4.number_input("Entry Price (₹)", value=182.0)

    col5, col6 = st.columns(2)
    buy_sell = col5.selectbox("Buy/Sell", ["Buy", "Sell"])
    qty = col6.number_input("Lots (Qty)", value=1, min_value=1, step=1)

    if st.form_submit_button("💾 Save Trade"):
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_row = pd.DataFrame([{
            "Timestamp": now_str,
            "Strategy": strategy,
            "Instrument": "Option Index",
            "Underlying": "NIFTY",
            "Strike": strike,
            "Type": opt_type,
            "Buy/Sell": buy_sell,
            "Qty": qty,
            "LotSize": 65,
            "Entry": entry_price,
            "Status": "OPEN",
            "Synced": "NO"
        }])
        csv_file = os.path.join(base_dir, "streamlit_trade_log.csv")
        new_row.to_csv(csv_file, mode="a", header=not os.path.exists(csv_file), index=False)
        st.success(f"Trade saved: {buy_sell} {qty} lot {strike} {opt_type} @ ₹{entry_price}")

csv_file = os.path.join(base_dir, "streamlit_trade_log.csv")
if os.path.exists(csv_file):
    st.subheader("Recent Trades Logged via Streamlit")
    st.dataframe(pd.read_csv(csv_file).tail(10), use_container_width=True)
