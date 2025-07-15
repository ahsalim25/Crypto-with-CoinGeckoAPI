import time
from datetime import datetime
import requests
from sqlalchemy.orm import Session
from db_config import SessionLocal
from models import StreamingData
import pandas as pd

# --- SETTINGS ---
# symbols = {
#     "TRUMPUSDT": "official-trump",
#     "BTCUSDT": "bitcoin",
#     "ETHUSDT": "ethereum"
# }
coins = {
    "official-trump":"TRUMPUSDT" ,
    "bitcoin":"BTCUSDT" ,
    "ethereum":"ETHUSDT" 
}
poll_interval_seconds = 60  # Interval Adjust as needed

# --- COINGECKO LIVE PRICE ENDPOINT ---
def fetch_current_price():

    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": ",".join(coins.keys()),
        "vs_currencies": "usd", 
        "include_market_cap": "true",
        "include_24hr_vol": "true",
    }
    try:
        # response = requests.get(url, params=params)
        # response.raise_for_status()
        # return response.json()[coin_id]["usd"]
        response = requests.get(url, params=params)
        data = response.json()
        df_p = pd.DataFrame(data).transpose().reset_index(names="coin_api_id")
        df_p["timestamp"] = pd.to_datetime(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        df_p["coin_id"] = df_p["coin_api_id"].map(coins)
        #df_p.reset_index(drop=True, inplace=True)
        df_p = df_p.drop("coin_api_id", axis=1)
        df_p.rename(columns={"usd": "price_usd",  'usd_market_cap':'market_cap', 'usd_24h_vol':"volume"}, inplace=True)
        return df_p
    
    except Exception as e:
        print(f"⚠️ Error fetching data: {e}")
        return None

# --- MAIN LOOP ---
def stream_data():
    print("🚀 Starting crypto data stream...")
    while True:
        timestamp = datetime.utcnow()

        db: Session = SessionLocal()
        try:
            price = fetch_current_price()
            if price is not None:
                for _, row in price.iterrows():
                    entry = StreamingData(
                        timestamp=row["timestamp"],
                        coin_id=row["coin_id"],
                        price_usd=row["price_usd"],
                        market_cap=row["market_cap"],
                        volume=row["volume"]
                        )
                    db.add(entry)
                #print(f"✅ {symbol} at {timestamp}: ${price}")
            db.commit()
        except Exception as e:
            print(f"💥 DB error: {e}")
            db.rollback()
        finally:
            db.close()

        time.sleep(poll_interval_seconds)

if __name__ == "__main__":
    stream_data()
