from pycoingecko import CoinGeckoAPI
import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session
from db_config import SessionLocal, Base, engine
from models import HistoricalData
import os

# --- CONFIGURATION ---
coins = {
    "TRUMPUSDT": "official-trump",
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum"
}

start_date = "2025-01-17"
end_date = datetime.today().strftime("%Y-%m-%d")
csv_backup_path = "historical_crypto_data.csv"

cg = CoinGeckoAPI()

# --- HELPER FUNCTIONS ---

def fetch_historical_data(coin_id, symbol):
    data = []
    start_ts = int(datetime.strptime(start_date, "%Y-%m-%d").timestamp())
    end_ts = int(datetime.strptime(end_date, "%Y-%m-%d").timestamp())

    print(f"📥 Fetching data for {symbol}...")
    result = cg.get_coin_market_chart_range_by_id(
        id=coin_id,
        vs_currency="usd",
        from_timestamp=start_ts,
        to_timestamp=end_ts
    )

    # df = pd.DataFrame(result["prices"], columns=["timestamp", "price_usd"])
    # df["market_cap"] = [m[1] for m in result["market_caps"]]
    # df["volume"] = [v[1] for v in result["total_volumes"]]
    # df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    # df["coin_id"] = symbol
    for (ts, price), (_, mcap), (_, vol) in zip(result['prices'], result['market_caps'], result['total_volumes']):
        data.append([ts, price, mcap, vol])

    df = pd.DataFrame(data, columns=["timestamp", "price_usd", "market_cap", "volume"])
    df["coin_id"] = symbol
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit='ms')
    #df["date"] = pd.to_datetime(df["timestamp"], unit="ms")

    return df

def store_data_in_db(df: pd.DataFrame, db: Session):
    records = []
    for _, row in df.iterrows():
        record = HistoricalData(
            timestamp=row["timestamp"],
            coin_id=row["coin_id"],
            price_usd=row["price_usd"],
            market_cap=row["market_cap"],
            volume=row["volume"]
        )
        records.append(record)

    db.bulk_save_objects(records)
    db.commit()
    print(f"✅ Inserted {len(records)} records into the database.")

# --- MAIN SCRIPT ---

Base.metadata.create_all(engine)

if __name__ == "__main__":
    all_dataframes = []

    for symbol, api_id in coins.items():
        df = fetch_historical_data(api_id, symbol)
        all_dataframes.append(df)

    df_hist = pd.concat(all_dataframes).sort_values("timestamp").reset_index(drop=True)
    df_hist.drop_duplicates(subset=["timestamp", "coin_id"], inplace=True)
    df_hist.dropna(subset=["price_usd"], inplace=True)

    df_hist.to_csv(csv_backup_path, index=False)
    print(f"🗃️ Backup saved to {csv_backup_path}")

    db = SessionLocal()
    try:
        store_data_in_db(df_hist, db)
    finally:
        db.close()
