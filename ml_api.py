from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from inference import (
    predict_btc_price,
    predict_eth_price,
    classify_btc_direction,
    classify_eth_direction
)

router = APIRouter(prefix="/predict", tags=["ML Models"])

class InputFeatures(BaseModel):
    TRUMP_return: float
    TRUMP_volatility: float

@router.post("/btc/price")
def predict_btc(features: InputFeatures):
    try:
        result = predict_btc_price(features.dict())
        return {"BTC_price_prediction": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/eth/price")
def predict_eth(features: InputFeatures):
    try:
        result = predict_eth_price(features.dict())
        return {"ETH_price_prediction": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/btc/direction")
def classify_btc(features: InputFeatures):
    try:
        prediction = classify_btc_direction(features.dict())
        label = "Up" if prediction == 1 else "Down"
        return {"BTC_direction": label}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/eth/direction")
def classify_eth(features: InputFeatures):
    try:
        prediction = classify_eth_direction(features.dict())
        label = "Up" if prediction == 1 else "Down"
        return {"ETH_direction": label}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
