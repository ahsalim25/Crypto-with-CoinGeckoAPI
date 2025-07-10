from fastapi import FastAPI, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from pydantic import BaseModel
import pandas as pd
from db_config import get_db
from models import StreamingData
from auth import auth_router

import joblib

# --- Load models once at startup ---
btc_regressor = joblib.load("pkl/btc_regressor.pkl")
eth_regressor = joblib.load("pkl/eth_regressor.pkl")
btc_classifier = joblib.load("pkl/btc_classifier.pkl")
eth_classifier = joblib.load("pkl/eth_classifier.pkl")

# --- Initialize FastAPI app ---
app = FastAPI(title="Crypto Streaming & ML API 🚀")

# --- Include auth routes ---
app.include_router(auth_router, prefix="/auth")

# --- Home route ---
@app.get("/")
def home():
    return {"message": "🚀 Crypto Streaming & ML API is running"}

# --- Real-time price endpoint ---
from datetime import datetime, timedelta

@app.get("/crypto/{symbol}")
def get_latest_price(symbol: str, max_age_minutes: int = 5, db: Session = Depends(get_db)):
    symbol = symbol.upper()
    cutoff_time = datetime.utcnow() - timedelta(minutes=max_age_minutes)  

    print(f"⏱️ Cutoff time (UTC): {cutoff_time}")  # ← DEBUG LINE

    latest = (
        db.query(StreamingData)
        .filter(StreamingData.symbol == symbol)
        .order_by(StreamingData.timestamp.desc())
        .first()
    )

    if latest:
        print(f"📦 Latest {symbol} in DB: {latest.timestamp}")  # ← DEBUG LINE
    else:
        print(f"❌ No entry found for {symbol}")  # ← DEBUG LINE

    result = (
        db.query(StreamingData)
        .filter(StreamingData.symbol == symbol)
        .filter(StreamingData.timestamp >= cutoff_time)
        .order_by(StreamingData.timestamp.desc())
        .first()
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"No recent data found for {symbol} in the last {max_age_minutes} minutes"
        )

    return {
        "symbol": result.symbol,
        "timestamp": result.timestamp,
        "price": result.price,
        "bid": result.bid,
        "ask": result.ask
    }

# --- Prediction input schema ---
class Features(BaseModel):
    TRUMP_return: float
    TRUMP_volatility: float

@app.get("/predict/live")
def predict_live(db: Session = Depends(get_db)):
    # Fetch last 10 TRUMPUSDT records
    rows = (
        db.query(StreamingData)
        .filter(StreamingData.symbol == "TRUMPUSDT")
        .order_by(StreamingData.timestamp.desc())
        .limit(10)
        .all()
    )

    if len(rows) < 2:
        raise HTTPException(status_code=404, detail="Not enough data to compute return and volatility")

    latest = rows[0]
    previous = rows[1]

    return_val = (latest.price - previous.price) / previous.price

    prices = [r.price for r in rows if r.price is not None]
    returns = pd.Series(prices).pct_change().dropna()
    volatility = returns.std() * 100

    x = pd.DataFrame([{
        "TRUMP_return": return_val,
        "TRUMP_volatility": volatility
    }])

    btc_price = btc_regressor.predict(x)[0]
    eth_price = eth_regressor.predict(x)[0]
    btc_dir = btc_classifier.predict(x)[0]
    eth_dir = eth_classifier.predict(x)[0]

    return {
        "input_timestamp": latest.timestamp,
        "TRUMP_return": round(return_val, 6),
        "TRUMP_volatility": round(volatility, 4),
        "btc_next_day_price": round(btc_price, 2),
        "eth_next_day_price": round(eth_price, 2),
        "btc_direction": "up" if btc_dir == 1 else "down",
        "eth_direction": "up" if eth_dir == 1 else "down"
    }


# --- ML Prediction endpoint ---
@app.post("/predict")
def predict_all(features: Features = Body(...)):
    x = pd.DataFrame([{
        "TRUMP_return": features.TRUMP_return,
        "TRUMP_volatility": features.TRUMP_volatility
    }])

    btc_price = btc_regressor.predict(x)[0]
    eth_price = eth_regressor.predict(x)[0]
    btc_dir = btc_classifier.predict(x)[0]
    eth_dir = eth_classifier.predict(x)[0]

    return {
        "btc_next_day_price": round(btc_price, 2),
        "eth_next_day_price": round(eth_price, 2),
        "btc_direction": "up" if btc_dir == 1 else "down",
        "eth_direction": "up" if eth_dir == 1 else "down"
    }
