from fastapi import FastAPI, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from pydantic import BaseModel
from db_config import get_db
from models import StreamingData
from auth import auth_router
from ml_api import router as ml_router
from inference import run_all_models
from models import PredictionResponse

app = FastAPI(title="Crypto Streaming & ML API 🚀")

app.include_router(auth_router, prefix="/auth")
app.include_router(ml_router)

@app.get("/")
def home():
    return {"message": "🚀 Crypto Streaming & ML API is live!"}

class Features(BaseModel):
    BTC_volume_ma_3: float
    BTC_cap_vol_ratio: float
    BTC_price_lag_1: float
    ETH_volume_ma_3: float
    ETH_cap_vol_ratio: float
    ETH_price_lag_1: float
    TRUMP_volume_ma_3: float
    TRUMP_cap_vol_ratio: float
    TRUMP_price_lag_1: float

@app.post("/predict")
def predict_all(features: Features = Body(...)):
    predictions = run_all_models(features.dict())
    return predictions

@app.get("/predict/live", response_model=PredictionResponse)
def predict_live(db: Session = Depends(get_db)):
    coins = ["BTCUSDT", "ETHUSDT", "TRUMPUSDT"]
    features = {}

    for symbol in coins:
        rows = (
            db.query(StreamingData)
            .filter(StreamingData.coin_id == symbol)
            .order_by(StreamingData.timestamp.desc())
            .limit(3)
            .all()
        )

        if len(rows) < 2:
            raise HTTPException(status_code=503, detail=f"Not enough data for {symbol}")

        coin = symbol.replace("USDT", "")
        price_lag_1 = rows[1].price_usd
        cap_vol_ratio = rows[0].market_cap / rows[0].volume if rows[0].volume else 0
        volume_ma_3 = (
            sum([r.volume for r in rows if r.volume]) / len(rows)
            if all([r.volume for r in rows]) else 0
        )

        features[f"{coin}_price_lag_1"] = price_lag_1
        features[f"{coin}_cap_vol_ratio"] = cap_vol_ratio
        features[f"{coin}_volume_ma_3"] = volume_ma_3

    predictions = run_all_models(features)
    print("🔬 Predictions payload:", predictions)
    return {
        "timestamp": datetime.utcnow(),
        "features_used": features,
        "model_predictions": predictions
    }

@app.get("/ping")
def ping():
    return {"status": "ok"}
