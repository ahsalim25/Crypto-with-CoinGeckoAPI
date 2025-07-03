import streamlit as st
import requests

st.set_page_config(page_title="Live Crypto Forecast", page_icon="📈")

st.title("🔮 Crypto Prediction Dashboard")
st.caption("Powered by OPA API Live Data")

# --- API Call ---
with st.spinner("Fetching latest predictions..."):
    try:
        res = requests.get("http://127.0.0.1:8000/predict/live")
        data = res.json()
        if res.status_code != 200:
            st.error(data.get("detail", "Error fetching data"))
        else:
            # Inputs
            st.subheader("📥 Live Model Inputs")
            st.metric("TRUMP Return", round(data["TRUMP_return"], 5))
            st.metric("TRUMP Volatility", round(data["TRUMP_volatility"], 2))

            # Predictions
            st.subheader("📤 Predictions")
            col1, col2 = st.columns(2)

            col1.metric(
                label="BTC Price (Next Day)",
                value=f"${data['btc_next_day_price']:,.2f}",
                delta="⬆️" if data['btc_direction'] == "up" else "⬇️"
            )

            col2.metric(
                label="ETH Price (Next Day)",
                value=f"${data['eth_next_day_price']:,.2f}",
                delta="⬆️" if data['eth_direction'] == "up" else "⬇️"
            )

            st.caption(f"Last update: {data['input_timestamp']}")
    except Exception as e:
        st.error(f"Request failed: {e}")
