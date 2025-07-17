# 🚀 Live Crypto Forecast Dashboard
import streamlit as st
import requests
import subprocess
import os
import pandas as pd
from sqlalchemy import create_engine, text
from streamlit_autorefresh import st_autorefresh
import json

# ----------------------
# 🏷️ HEADER
# ----------------------
st.title("🚀 Crypto Intelligence Dashboard")
st.caption("Powered by OPA API + ML Engine + Fartso")

# 🧼 Lift title closer to top
st.markdown("""
    <style>
    .block-container {
        padding-top: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)
# ----------------------
# 🔧 CONFIG & CONSTANTS
# ----------------------
DATABASE_URL = "postgresql+psycopg2://daniel:daniel@postgres:5432/opa_project"
FETCH_OK = "fetched.ok"
TRAIN_OK = "trained.ok"
API_BASE = "http://api:8000"

COINS = {
    "TRUMPUSDT": "official-trump",
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum"
}

for symbol in COINS:
    st.session_state.setdefault(f"{symbol}_quote", None)

st.set_page_config(page_title="Live Crypto Dashboard", page_icon="📈", layout="wide")

st.markdown("""
    <style>
    [data-testid="stSidebar"] {
        position: fixed;
        top: 0;
        left: 0;
        height: 100%;
        overflow-y: auto;
        z-index: 100;
        background-color: white;
        border-right: 1px solid #DDD;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1rem;
        max-width: 1000px;
        margin: auto;
    }
    </style>
    """, unsafe_allow_html=True)


# ----------------------
# ⚙️ UTILITY FUNCTIONS
# ----------------------
def check_db():
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except:
        return False

def get_usdt_quote(coin_id):
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/tickers"
    try:
        res = requests.get(url)
        res.raise_for_status()
        tickers = res.json().get("tickers", [])
        preferred_targets = ["USDT", "USD"]
        preferred_exchanges = ["Binance", "Coinbase Exchange", "Kraken", "KuCoin"]

        for target in preferred_targets:
            for ticker in tickers:
                if ticker.get("target") == target and ticker.get("market", {}).get("name") in preferred_exchanges:
                    price = ticker["last"]
                    spread = price * (ticker.get("bid_ask_spread_percentage", 0.1) / 100)
                    return {
                        "price": round(price, 2),
                        "bid": round(price - spread / 2, 2),
                        "ask": round(price + spread / 2, 2),
                        "market": ticker["market"]["name"]
                    }

        for ticker in tickers:
            if ticker.get("target") == "USDT":
                price = ticker["last"]
                spread = price * (ticker.get("bid_ask_spread_percentage", 0.1) / 100)
                return {
                    "price": round(price, 2),
                    "bid": round(price - spread / 2, 2),
                    "ask": round(price + spread / 2, 2),
                    "market": ticker["market"]["name"]
                }

        return None
    except Exception as e:
        print(f"💥 Ticker error for {coin_id}: {e}")
        return None

# ----------------------
# 🖥️ SIDEBAR
# ----------------------
def draw_sidebar_confidence_bar(confidence: float, label: str = "Confidence"):
    # Scale from 0–1 to 0–100
    percent = confidence * 100

    filled = int(percent // 10)
    empty = 10 - filled
    bar = "█" * filled + "░" * empty

    if percent >= 80:
        signal = "🟢"
    elif percent >= 60:
        signal = "🟡"
    else:
        signal = "🔴"

    st.sidebar.markdown(f"{signal} **{label}:** {percent:.1f}%  \n{bar}")
# 🔌 Database Status
db_status = check_db()
if db_status:
    st.sidebar.success("🟢 Database Connected")
else:
    st.sidebar.error("🔴 Database Connection Failed")

# 🌐 API Status
def check_api_health():
    try:
        API_HOST = os.getenv("API_HOST", "localhost")  # Fallback to localhost if unset
        r = requests.get(f"http://{API_HOST}:8000/ping", timeout=5)
        if r.status_code == 200:
            return True
        else:
            return False
    except Exception:
        return False

if check_api_health():
    st.sidebar.success("🟢 API Connected")
else:
    st.sidebar.error("🔴 API Connection Failed")

# 📶 Pull Live Confidence Data
scores = {}
try:
    response = requests.get("http://api:8000/predict/live", timeout=5)
    data = response.json()
    scores = data.get("model_predictions", {})

    st.sidebar.markdown("### 📶 Forecast Confidence")

    draw_sidebar_confidence_bar(scores.get("btc_confidence", 0), "BTC Confidence")
    draw_sidebar_confidence_bar(scores.get("eth_confidence", 0), "ETH Confidence")
    draw_sidebar_confidence_bar(scores.get("trump_confidence", 0), "TRUMP Confidence")

except Exception as e:
    st.sidebar.warning(f"⚠️ Could not load live predictions.\n\n{e}")

st.sidebar.markdown("---")

# ----------------------
# 🛠️ SIDEBAR CONTROLS
# ----------------------
import subprocess
import os

st.sidebar.markdown("## 🛠️ Manual Controls")

# 📥 Historical Data Fetch
if st.sidebar.button("📥 Fetch Historical Data"):
    with st.spinner("⏳ Running fetcher script..."):
        try:
            result = subprocess.run(
                ["python3", "historical_data_fetcher.py"],
                check=True,
                capture_output=True,
                text=True,
                timeout=90
            )
            st.sidebar.success("✅ Fetch completed!")
            st.sidebar.code(result.stdout or "No output returned.")
        except subprocess.CalledProcessError as e:
            st.sidebar.error("❌ Fetcher exited with an error.")
            st.sidebar.code(e.stderr or e.stdout or str(e), language="python")
        except subprocess.TimeoutExpired:
            st.sidebar.error("⏰ Fetcher script timed out.")

# 🤖 Train Prediction Model
if st.sidebar.button("🤖 Train Prediction Model"):
    with st.spinner("⏳ Training model..."):
        try:
            result = subprocess.run(
                ["python", "train_models.py"],
                check=True,
                capture_output=True,
                text=True
            )
            st.sidebar.success("✅ Model training complete!")

            # Optional: Show scores if available
            if os.path.exists("model_scores.txt"):
                st.sidebar.markdown("### 📊 Model Scores")
                with open("model_scores.txt") as f:
                    lines = f.readlines()
                    for line in lines:
                        label, value = line.strip().split(":", 1)
                        st.sidebar.markdown(
                            f"**{label.strip()}**: `{value.strip()}`"
                        )
        except subprocess.CalledProcessError as e:
            st.sidebar.error("❌ Training failed!")
            st.sidebar.code(e.stderr or e.stdout or str(e), language="python")


# ----------------------
# 💹 LIVE MARKET QUOTES
# ----------------------
st.markdown("### 💹 Live Exchange Quotes")
cols = st.columns(len(COINS))

for idx, (symbol, coin_id) in enumerate(COINS.items()):
    quote = get_usdt_quote(coin_id)
    if quote:
        st.session_state[f"{symbol}_quote"] = quote
    else:
        quote = st.session_state.get(f"{symbol}_quote")

    if quote:
        cols[idx].markdown(f"""
        #### {symbol}  
        ### 💰 ${quote['price']:,.2f}  
        **Bid/Ask**: ${quote['bid']} / ${quote['ask']}  
        **Exchange**: {quote['market']}  
        """)


    else:
        cols[idx].error(f"{symbol}: STREAMING IN PROGRESS")

# ----------------------
# 📊 MODEL PREDICTIONS
# ----------------------

try:
    res = requests.get(f"{API_BASE}/predict/live")
    data = res.json()

    if res.status_code == 200:
        st.markdown("### 📊 Market Signals")

        coin_cols = st.columns(3)
        coin_cols[0].metric("TRUMP Volume MA(3)", f"{data['features_used'].get('TRUMP_volume_ma_3', 0):,.2f}")
        coin_cols[1].metric("BTC Volume MA(3)", f"{data['features_used'].get('BTC_volume_ma_3', 0):,.2f}")
        coin_cols[2].metric("ETH Volume MA(3)", f"{data['features_used'].get('ETH_volume_ma_3', 0):,.2f}")

        coin_cols = st.columns(3)
        coin_cols[0].metric("TRUMP Cap/Vol Ratio", f"{data['features_used'].get('TRUMP_cap_vol_ratio', 0):.8f}")
        coin_cols[1].metric("BTC Cap/Vol Ratio", f"{data['features_used'].get('BTC_cap_vol_ratio', 0):.8f}")
        coin_cols[2].metric("ETH Cap/Vol Ratio", f"{data['features_used'].get('ETH_cap_vol_ratio', 0):.8f}")


        # ----------------------
        # 🔮 Predicted Price & Direction
        # ----------------------
        st.markdown("### 🤖 Model Forecasts")

        forecast_cols = st.columns(3)

        # TRUMP
        direction_trump = data["model_predictions"].get("trump_direction")
        symbol_trump = "⬆️🟢" if direction_trump == "up" else "⬇️🔴"
        forecast_cols[0].metric(
            label=f"TRUMP → Next Day {symbol_trump}",
            value=f"${data['model_predictions'].get('trump_next_day_price', 0):,.2f}",
            delta=""
        )

        # BTC
        direction_btc = data["model_predictions"].get("btc_direction")
        symbol_btc = "⬆️🟢" if direction_btc == "up" else "⬇️🔴"
        forecast_cols[1].metric(
            label=f"BTC → Next Day {symbol_btc}",
            value=f"${data['model_predictions'].get('btc_next_day_price', 0):,.2f}",
            delta=""
        )

        # ETH
        direction_eth = data["model_predictions"].get("eth_direction")
        symbol_eth = "⬆️🟢" if direction_eth == "up" else "⬇️🔴"
        forecast_cols[2].metric(
            label=f"ETH → Next Day {symbol_eth}",
            value=f"${data['model_predictions'].get('eth_next_day_price', 0):,.2f}",
            delta=""
        )
    else:
        st.error(data.get("detail", "API prediction failed"))

except KeyError:
    st.error("🔧 Data structure missing expected keys.")
except Exception as e:
    st.error(f"Prediction fetch error: {e}")


# ----------------------
# 🕒 FOOTER
# ----------------------
from datetime import datetime, timezone

def time_since(ts_string):
    try:
        ts = datetime.fromisoformat(ts_string)
        now = datetime.now(timezone.utc)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        delta = now - ts
        seconds = int(delta.total_seconds())
        if seconds < 60:
            return f"{seconds} seconds ago"
        elif seconds < 3600:
            return f"{seconds // 60} minutes ago"
        elif seconds < 86400:
            return f"{seconds // 3600} hours ago"
        else:
            return f"{seconds // 86400} days ago"
    except Exception:
        return "Invalid timestamp"

# 🕒 Footer using API timestamp
api_ts = data.get("timestamp")
if api_ts:
    st.caption(f"🕒 Last update: {time_since(api_ts)}")
else:
    st.caption("🕒 Last update unavailable")

st_autorefresh(interval=30000, limit=None, key="refresh_key")
