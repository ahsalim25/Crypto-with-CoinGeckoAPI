import joblib
import pandas as pd
import os

# Load models once (caching for reuse)
btc_regressor = joblib.load("btc_regressor.pkl")
eth_regressor = joblib.load("eth_regressor.pkl")
btc_classifier = joblib.load("btc_classifier.pkl")
eth_classifier = joblib.load("eth_classifier.pkl")

def prepare_input(input_dict: dict) -> pd.DataFrame:
    """
    Validates and converts input dict to DataFrame.
    Expected keys: 'TRUMP_return', 'TRUMP_volatility'
    """
    required_fields = ["TRUMP_return", "TRUMP_volatility"]
    for field in required_fields:
        if field not in input_dict:
            raise ValueError(f"Missing input field: {field}")
    return pd.DataFrame([input_dict])

# --- Prediction Functions ---

def predict_btc_price(features: dict) -> float:
    df = prepare_input(features)
    prediction = btc_regressor.predict(df)
    return float(prediction[0])

def predict_eth_price(features: dict) -> float:
    df = prepare_input(features)
    prediction = eth_regressor.predict(df)
    return float(prediction[0])

def classify_btc_direction(features: dict) -> int:
    df = prepare_input(features)
    result = btc_classifier.predict(df)
    return int(result[0])

def classify_eth_direction(features: dict) -> int:
    df = prepare_input(features)
    result = eth_classifier.predict(df)
    return int(result[0])
