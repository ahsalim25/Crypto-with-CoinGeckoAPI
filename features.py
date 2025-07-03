import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime
import os
from db_config import engine  # Import shared engine
from pydantic import BaseModel

# --- Database connection ---
DB_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://admin:demo@localhost:5432/opa_project")
engine = create_engine(DB_URL)

from sqlalchemy import inspect

inspector = inspect(engine)
print("🧭 DB Tables:", inspector.get_table_names())

# --- Core coin symbols we care about ---
SYMBOLS = ["BTCUSDT", "ETHUSDT", "TRUMPUSDT"]

def load_historical_data():
    query = f"""
        SELECT timestamp, coin_id, price_usd
        FROM historical_data
        WHERE coin_id IN {tuple(SYMBOLS)};
    """
    df = pd.read_sql(query, engine)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df.sort_values(["coin_id", "timestamp"], inplace=True)
    return df

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    # --- Clean duplicates before pivoting ---
    df = df.groupby(["timestamp", "coin_id"], as_index=False).mean()

    # --- Pivot to wide format: one row per timestamp, coins as columns ---
    df_pivot = df.pivot(index="timestamp", columns="coin_id", values="price_usd").dropna()

    # --- Calculate returns & volatility ---
    df_feat = pd.DataFrame()
    df_feat["BTC_return"] = df_pivot["BTCUSDT"].pct_change()
    df_feat["ETH_return"] = df_pivot["ETHUSDT"].pct_change()
    df_feat["TRUMP_return"] = df_pivot["TRUMPUSDT"].pct_change()

    df_feat["BTC_volatility"] = df_pivot["BTCUSDT"].rolling(3).std()
    df_feat["ETH_volatility"] = df_pivot["ETHUSDT"].rolling(3).std()
    df_feat["TRUMP_volatility"] = df_pivot["TRUMPUSDT"].rolling(3).std()

    # --- Targets ---
    df_feat["BTC_next_day"] = df_pivot["BTCUSDT"].shift(-1)
    df_feat["ETH_next_day"] = df_pivot["ETHUSDT"].shift(-1)
    df_feat["BTC_direction"] = (df_feat["BTC_next_day"] > df_pivot["BTCUSDT"]).astype(int)
    df_feat["ETH_direction"] = (df_feat["ETH_next_day"] > df_pivot["ETHUSDT"]).astype(int)

    return df_feat.dropna()

if __name__ == "__main__":
    df_raw = load_historical_data()
    df_features = engineer_features(df_raw)
    print(df_features.head())


class Features(BaseModel):
    TRUMP_return: float
    TRUMP_volatility: float

    class Config:
        schema_extra = {
            "example": {
                "TRUMP_return": 0.015,
                "TRUMP_volatility": 5.3
            }
        }
