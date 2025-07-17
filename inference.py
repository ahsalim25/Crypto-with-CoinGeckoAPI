import joblib
import pandas as pd
from sklearn.preprocessing import StandardScaler

# --- Load models & scalers for each coin ---
coin_models = {}
for coin in ["BTC", "ETH", "TRUMP"]:
    try:
        regressor = joblib.load(f"pkl/{coin.lower()}_regressor.pkl")
        classifier = joblib.load(f"pkl/{coin.lower()}_classifier.pkl")
        scaler = joblib.load(f"pkl/{coin.lower()}_scaler.pkl")  # ← save this after training
        coin_models[coin] = {
            "regressor": regressor,
            "classifier": classifier,
            "scaler": scaler
        }
        print(f"✅ Loaded models and scaler for {coin}")
    except Exception as e:
        print(f"❌ Error loading assets for {coin}:", e)

    
# --- Expected input features
feature_map = {
    "BTC": ["BTC_volume_ma_3", "BTC_cap_vol_ratio", "BTC_price_lag_1"],
    "ETH": ["ETH_volume_ma_3", "ETH_cap_vol_ratio", "ETH_price_lag_1"],
    "TRUMP": ["TRUMP_volume_ma_3", "TRUMP_cap_vol_ratio", "TRUMP_price_lag_1"]
}

def prepare_input(features: dict, coin: str) -> pd.DataFrame:
    fields = feature_map[coin]
    missing = [f for f in fields if f not in features]
    if missing:
        raise ValueError(f"Missing fields for {coin}: {missing}")
    
    df_raw = pd.DataFrame([{f: features[f] for f in fields}])
    
    scaler = coin_models[coin].get("scaler")
    if scaler is None:
        raise ValueError(f"Scaler not found for {coin}")
    
    df_scaled = pd.DataFrame(scaler.transform(df_raw), columns=fields)
    return df_scaled

def predict_price(coin: str, features: dict) -> float:
    df = prepare_input(features, coin)
    model = coin_models[coin]["regressor"]
    return float(model.predict(df)[0])

def classify_direction(coin: str, features: dict) -> tuple[int, float]:
    df = prepare_input(features, coin)
    model = coin_models[coin]["classifier"]

    label = int(model.predict(df)[0])
    confidence = float(model.predict_proba(df)[0][1])  # Probability for "up"

    return label, confidence

def run_all_models(features: dict) -> dict:
    results = {}
    print("📦 Incoming features:", features)

    if not coin_models:
        print("🚨 No models loaded!")
        return results

    for coin in coin_models:
        try:
            print(f"\n🔧 Running inference for {coin}...")

            for f in feature_map[coin]:
                val = features.get(f)
                print(f"  • Feature '{f}': {val}")
                if val is None:
                    raise ValueError(f"Missing feature: {f}")

            price = predict_price(coin, features)
            direction, confidence = classify_direction(coin, features)

            print(f"📈 {coin} price prediction: {price}")
            print(f"📊 {coin} direction prediction: {direction} ({confidence:.2f} confidence)")

            results[f"{coin.lower()}_next_day_price"] = round(price, 4)
            results[f"{coin.lower()}_direction"] = "up" if direction == 1 else "down"
            results[f"{coin.lower()}_confidence"] = round(confidence, 2)

        except Exception as e:
            results[f"{coin.lower()}_next_day_price"] = None
            results[f"{coin.lower()}_direction"] = "N/A"
            results[f"{coin.lower()}_confidence"] = 0.0
            print(f"⚠️ Prediction error for {coin}:", e)

    print("✅ Final predictions:", results)
    return results

if __name__ == "__main__":
    sample_features = {
        "BTC_volume_ma_3": 50000000000,
        "BTC_cap_vol_ratio": 45,
        "BTC_price_lag_1": 118000,
        "ETH_volume_ma_3": 45000000000,
        "ETH_cap_vol_ratio": 8.5,
        "ETH_price_lag_1": 3200,
        "TRUMP_volume_ma_3": 1000000000,
        "TRUMP_cap_vol_ratio": 1.9,
        "TRUMP_price_lag_1": 10.1
    }

    output = run_all_models(sample_features)
    print("🧪 Test run_all_models output:", output)
    
