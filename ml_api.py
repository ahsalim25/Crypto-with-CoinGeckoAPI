from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from inference import predict_price, classify_direction

router = APIRouter(prefix="/predict", tags=["ML Models"])

# --- Input models per coin ---
class CoinInput(BaseModel):
    volume_ma_3: float
    cap_vol_ratio: float
    price_lag_1: float

# --- BTC Routes ---
@router.post("/btc/price")
def predict_btc(input: CoinInput):
    try:
        features = {
            "BTC_volume_ma_3": input.volume_ma_3,
            "BTC_cap_vol_ratio": input.cap_vol_ratio,
            "BTC_price_lag_1": input.price_lag_1
        }
        result = predict_price("BTC", features)
        return {"BTC_price_prediction": round(result, 4)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/btc/direction")
def classify_btc(input: CoinInput):
    try:
        features = {
            "BTC_volume_ma_3": input.volume_ma_3,
            "BTC_cap_vol_ratio": input.cap_vol_ratio,
            "BTC_price_lag_1": input.price_lag_1
        }
        prediction = classify_direction("BTC", features)
        label = "Up" if prediction == 1 else "Down"
        return {"BTC_direction": label}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- ETH Routes ---
@router.post("/eth/price")
def predict_eth(input: CoinInput):
    try:
        features = {
            "ETH_volume_ma_3": input.volume_ma_3,
            "ETH_cap_vol_ratio": input.cap_vol_ratio,
            "ETH_price_lag_1": input.price_lag_1
        }
        result = predict_price("ETH", features)
        return {"ETH_price_prediction": round(result, 4)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/eth/direction")
def classify_eth(input: CoinInput):
    try:
        features = {
            "ETH_volume_ma_3": input.volume_ma_3,
            "ETH_cap_vol_ratio": input.cap_vol_ratio,
            "ETH_price_lag_1": input.price_lag_1
        }
        prediction = classify_direction("ETH", features)
        label = "Up" if prediction == 1 else "Down"
        return {"ETH_direction": label}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- TRUMP Routes ---
@router.post("/trump/price")
def predict_trump(input: CoinInput):
    try:
        features = {
            "TRUMP_volume_ma_3": input.volume_ma_3,
            "TRUMP_cap_vol_ratio": input.cap_vol_ratio,
            "TRUMP_price_lag_1": input.price_lag_1
        }
        result = predict_price("TRUMP", features)
        return {"TRUMP_price_prediction": round(result, 4)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/trump/direction")
def classify_trump(input: CoinInput):
    try:
        features = {
            "TRUMP_volume_ma_3": input.volume_ma_3,
            "TRUMP_cap_vol_ratio": input.cap_vol_ratio,
            "TRUMP_price_lag_1": input.price_lag_1
        }
        prediction = classify_direction("TRUMP", features)
        label = "Up" if prediction == 1 else "Down"
        return {"TRUMP_direction": label}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
