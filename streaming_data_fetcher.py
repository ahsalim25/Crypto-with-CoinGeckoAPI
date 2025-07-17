import time
time.sleep(10)  # Waits 10 seconds for Postgres to be ready

from datetime import datetime, timezone
import pandas as pd
from sqlalchemy.orm import Session
from db_config import SessionLocal
from models import StreamingData
from pycoingecko import CoinGeckoAPI
from sqlalchemy.exc import IntegrityError

print("🎬 Starting fetcher script (streaming_data_fetcher.py)")

# --- CONFIGURATION ---
poll_interval_seconds = 60  # polling interval in seconds
coins = {
    "TRUMPUSDT": "official-trump",
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum"
}

# --- Price Tracker for Change Detection ---
last_prices = {}
cg = CoinGeckoAPI()

# --- CoinGecko Fetcher (matches historical logic) ---
def fetch_current_prices():
    try:
        timestamp_now = int(datetime.utcnow().timestamp())
        timestamp_past = timestamp_now - 600  # last 10 minutes

        records = []

        for internal_symbol, cg_id in coins.items():
            print(f"🔎 Fetching {internal_symbol} from CoinGecko ID '{cg_id}'")

            result = cg.get_coin_market_chart_range_by_id(
                id=cg_id,
                vs_currency="usd",
                from_timestamp=timestamp_past,
                to_timestamp=timestamp_now
            )

            for (ts, price), (_, mcap), (_, vol) in zip(
                result["prices"], result["market_caps"], result["total_volumes"]
            ):
                records.append({
                    "timestamp": pd.to_datetime(ts, unit="ms"),
                    "coin_id": internal_symbol,
                    "price_usd": price,
                    "market_cap": mcap,
                    "volume": vol
                })

        df = pd.DataFrame(records)
        return df.dropna(subset=["price_usd", "market_cap", "volume"])

    except Exception as e:
        print(f"⚠️ Fetch error: {e}")
        return None

# --- Streaming Logic ---
def stream_data():
    print("📡 stream engine engaged...\n")

    while True:
        db: Session = SessionLocal()
        try:
            df = fetch_current_prices()
            if df is not None:
                inserted = 0
                for _, row in df.iterrows():
                    coin = row["coin_id"]
                    price = row["price_usd"]

                    if coin not in last_prices or price != last_prices[coin]:
                        entry = StreamingData(
                            timestamp=row["timestamp"],
                            coin_id=coin,
                            price_usd=price,
                            market_cap=row["market_cap"],
                            volume=row["volume"]
                        )
                        try:
                            db.add(entry)
                            db.commit()
                        except IntegrityError:
                            db.rollback()
                            print(f"🔁 Duplicate entry skipped for {coin} @ {row['timestamp']}")
                        last_prices[coin] = price
                        print(f"✅ {coin} updated: ${round(price, 4)}")
                        inserted += 1
                    else:
                        print(f"⏸️ {coin} unchanged: ${round(price, 4)}")

                if inserted > 0:
                    db.commit()
                    with open("fetched.ok", "w") as f:
                        f.write(datetime.now(timezone.utc).isoformat())
                    print(f"🕒 fetched.ok updated — {inserted} entries saved\n")
                else:
                    db.rollback()
                    print("⏳ No new data. DB untouched.\n")
        except Exception as e:
            print(f"💥 DB error: {e}")
            db.rollback()
        finally:
            db.close()

        time.sleep(poll_interval_seconds)
        
if __name__ == "__main__":
    print("🚀 Streaming script starting now...")
    stream_data()
