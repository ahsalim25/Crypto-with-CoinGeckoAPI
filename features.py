import pandas as pd
from datetime import datetime
from sqlalchemy import inspect
from db_config import engine
from pydantic import BaseModel

# 🧭 Inspect connected DB
inspector = inspect(engine)
print("🧭 DB Tables:", inspector.get_table_names())

# --- Core coin symbols we care about ---
SYMBOLS = ["BTCUSDT", "ETHUSDT", "TRUMPUSDT"]

def load_historical_data():
    symbol_list = "', '".join(SYMBOLS)
    query = f"""
        SELECT timestamp, coin_id, price_usd, volume, market_cap
        FROM historical_data
        WHERE coin_id IN ('{symbol_list}');
    """
    df = pd.read_sql(query, engine)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df.sort_values(["coin_id", "timestamp"], inplace=True)
    return df

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    # --- Clean & pivot ---
    df_clean = df.groupby(["timestamp", "coin_id"], as_index=False).mean()
    df_pivot = df_clean.pivot(index="timestamp", columns="coin_id", values="price_usd").dropna()
    print("🧪 df_pivot columns:", df_pivot.columns.tolist())

    # --- Initialize feature DataFrame ---
    df_feat = pd.DataFrame(index=df_pivot.index)

    # --- Loop through coins for core features ---
    for symbol in SYMBOLS:
        coin = symbol.replace("USDT", "")
        price_series = df_pivot[symbol]

        df_feat[f"{coin}_return"] = price_series.pct_change()
        df_feat[f"{coin}_volatility"] = price_series.rolling(3).std()
        df_feat[f"{coin}_next_day"] = price_series.shift(-1)
        df_feat[f"{coin}_direction"] = (df_feat[f"{coin}_next_day"] > price_series).astype(int)

    # --- Advanced features per coin ---
    for symbol in SYMBOLS:
        coin = symbol.replace("USDT", "")
        df_coin = df_clean[df_clean["coin_id"] == symbol].copy()
        df_coin.set_index("timestamp", inplace=True)

        df_coin[f"{coin}_return_1d"] = df_coin["price_usd"].pct_change()
        df_coin[f"{coin}_volatility_3d"] = df_coin["price_usd"].rolling(3).std()
        df_coin[f"{coin}_volume_ma_3"] = df_coin["volume"].rolling(3).mean()
        df_coin[f"{coin}_price_lag_1"] = df_coin["price_usd"].shift(1)
        df_coin[f"{coin}_cap_vol_ratio"] = df_coin["market_cap"] / df_coin["volume"]

        df_feat = df_feat.join(df_coin[[
            f"{coin}_return_1d",
            f"{coin}_volatility_3d",
            f"{coin}_volume_ma_3",
            f"{coin}_price_lag_1",
            f"{coin}_cap_vol_ratio"
        ]], how="left")

    df_feat.dropna(inplace=True)
    return df_feat

# --- Pydantic model for live prediction input ---
class Features(BaseModel):
    TRUMP_return: float
    TRUMP_volatility: float
    BTC_return: float
    BTC_volatility: float
    ETH_return: float
    ETH_volatility: float

    class Config:
        json_schema_extra = {
            "example": {
                "TRUMP_return": 0.015,
                "TRUMP_volatility": 5.3,
                "BTC_return": 0.002,
                "BTC_volatility": 4.7,
                "ETH_return": 0.003,
                "ETH_volatility": 3.9
            }
        }

if __name__ == "__main__":
    df_raw = load_historical_data()
    df_features = engineer_features(df_raw)
    print(df_features.head())
