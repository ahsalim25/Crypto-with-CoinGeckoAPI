from pycoingecko import CoinGeckoAPI
import pandas as pd
import time
from datetime import datetime, timezone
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

# --- Fetch & Format Historical Data ---
def fetch_historical_data(coin_id, symbol):
    print(f"📥 Fetching historical data for {symbol}...")
    start_ts = int(datetime.strptime(start_date, "%Y-%m-%d").timestamp())
    end_ts = int(datetime.strptime(end_date, "%Y-%m-%d").timestamp())

    result = cg.get_coin_market_chart_range_by_id(
        id=coin_id,
        vs_currency="usd",
        from_timestamp=start_ts,
        to_timestamp=end_ts
    )

    records = []
    for (ts, price), (_, mcap), (_, vol) in zip(result["prices"], result["market_caps"], result["total_volumes"]):
        records.append({
            "timestamp": pd.to_datetime(ts, unit="ms"),
            "price_usd": price,
            "market_cap": mcap,
            "volume": vol,
            "coin_id": symbol
        })

    df = pd.DataFrame(records)
    df.dropna(subset=["price_usd", "market_cap", "volume"], inplace=True)
    return df

# --- Store Data in DB ---
def store_data_in_db(df: pd.DataFrame, db: Session):
    entries = [
        HistoricalData(
            timestamp=row["timestamp"],
            coin_id=row["coin_id"],
            price_usd=row["price_usd"],
            market_cap=row["market_cap"],
            volume=row["volume"]
        )
        for _, row in df.iterrows()
    ]
    db.bulk_save_objects(entries)
    db.commit()
    print(f"✅ Stored {len(entries)} records in the database.")

# --- MAIN EXECUTION BLOCK ---
if __name__ == "__main__":
    while True:
        end_date = datetime.today().strftime("%Y-%m-%d")
        print(f"⏳ Historical range: {start_date} → {end_date}")
        Base.metadata.create_all(engine)

        combined_df = pd.DataFrame()
        for symbol, coin_id in coins.items():
            df = fetch_historical_data(coin_id, symbol)
            combined_df = pd.concat([combined_df, df], ignore_index=True)

    # 🧹 Clean-up
        combined_df.sort_values("timestamp", inplace=True)
        combined_df.drop_duplicates(subset=["timestamp", "coin_id"], inplace=True)
        combined_df.to_csv(csv_backup_path, index=False)
        print(f"🗃️ CSV backup saved to: {csv_backup_path}")

    # 💾 Store to DB
        db = SessionLocal()
        try:
            store_data_in_db(combined_df, db)
            with open("fetched.ok", "w") as f:
                f.write(datetime.now(timezone.utc).isoformat())
            print("🕒 fetched.ok updated.")
        finally:
            db.close()

        print("sleeping for 24 hours")
        time.sleep(86400) # so we wait for 24 hours before repeating
