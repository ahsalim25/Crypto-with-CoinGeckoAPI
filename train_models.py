import pandas as pd
import joblib
from sqlalchemy import create_engine
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score
from db_config import DATABASE_URL as DB_URL

# Coins and expected feature names
coins = {
    "BTC": ["BTC_volume_ma_3", "BTC_cap_vol_ratio", "BTC_price_lag_1"],
    "ETH": ["ETH_volume_ma_3", "ETH_cap_vol_ratio", "ETH_price_lag_1"],
    "TRUMP": ["TRUMP_volume_ma_3", "TRUMP_cap_vol_ratio", "TRUMP_price_lag_1"]
}

engine = create_engine(DB_URL)

def load_and_prepare_data(symbol: str):
    coin_id = symbol + "USDT"
    with engine.connect() as conn:
        df = pd.read_sql(f"""
            SELECT timestamp, price_usd, market_cap, volume
            FROM historical_data
            WHERE coin_id = '{coin_id}'
            ORDER BY timestamp ASC
        """, conn)

    # Feature engineering
    df["price_lag_1"] = df["price_usd"].shift(1)
    df["volume_ma_3"] = df["volume"].rolling(3).mean()
    df["cap_vol_ratio"] = df["market_cap"] / df["volume"]
    df["next_day_price"] = df["price_usd"].shift(-1)
    df["direction"] = (df["price_usd"].shift(-1) > df["price_usd"]).astype(int)
    df.dropna(inplace=True)

    # Build features with proper names
    features = {
        f"{symbol}_volume_ma_3": df["volume_ma_3"],
        f"{symbol}_cap_vol_ratio": df["cap_vol_ratio"],
        f"{symbol}_price_lag_1": df["price_lag_1"]
    }

    X = pd.DataFrame(features)
    y_reg = df["next_day_price"]
    y_clf = df["direction"]

    return X, y_reg, y_clf

def train_and_save_models(symbol: str, X, y_reg, y_clf):
    if len(X) < 3:
        print(f"❌ {symbol}: Not enough samples ({len(X)})")
        return

    # Scaler: fit and keep column names
    scaler = StandardScaler()
    X_scaled = pd.DataFrame(scaler.fit_transform(X), columns=X.columns)
    joblib.dump(scaler, f"pkl/{symbol.lower()}_scaler.pkl")
    print(f"💾 Saved {symbol} scaler")

    # Regressor
    reg = LinearRegression()
    reg.fit(X_scaled, y_reg)
    joblib.dump(reg, f"pkl/{symbol.lower()}_regressor.pkl")
    print(f"📈 {symbol} Regression → R²: {r2_score(y_reg, reg.predict(X_scaled)):.3f}")

    # Classifier
    if y_clf.nunique() < 2:
        print(f"⚠️ Skipped {symbol} classifier: only class {y_clf.unique()[0]}")
    else:
        clf = LogisticRegression()
        clf.fit(X_scaled, y_clf)
        joblib.dump(clf, f"pkl/{symbol.lower()}_classifier.pkl")
        print(f"📊 {symbol} Classifier → Accuracy: {accuracy_score(y_clf, clf.predict(X_scaled))*100:.2f}%")

def main():
    for symbol in coins:
        X, y_reg, y_clf = load_and_prepare_data(symbol)
        train_and_save_models(symbol, X, y_reg, y_clf)

    print("\n✅ All models and scalers saved successfully to /pkl")

if __name__ == "__main__":
    main()
