import time
from datetime import datetime
import requests
from sqlalchemy.orm import Session
from db_config import SessionLocal
from models import StreamingData

# --- SETTINGS ---
symbols = {
    "TRUMPUSDT": "official-trump",
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum"
}
poll_interval_seconds = 60  # Interval Adjust as needed

# --- COINGECKO LIVE PRICE ENDPOINT ---
def fetch_current_price(coin_id):
    url = f"https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": coin_id,
        "vs_currencies": "usd"
    }
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()[coin_id]["usd"]
    except Exception as e:
        print(f"⚠️ Error fetching {coin_id}: {e}")
        return None

# --- MAIN LOOP ---
def stream_data():
    print("🚀 Starting crypto data stream...")
    while True:
        timestamp = datetime.utcnow()

        db: Session = SessionLocal()
        try:
            for symbol, coin_id in symbols.items():
                price = fetch_current_price(coin_id)
                if price is not None:
                    entry = StreamingData(
                        timestamp=timestamp,
                        symbol=symbol,
                        price=price,
                        bid=None,
                        ask=None  # Extend with other APIs if needed
                    )
                    db.add(entry)
                    print(f"✅ {symbol} at {timestamp}: ${price}")
            db.commit()
        except Exception as e:
            print(f"💥 DB error: {e}")
            db.rollback()
        finally:
            db.close()

        time.sleep(poll_interval_seconds)

if __name__ == "__main__":
    stream_data()
