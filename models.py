from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, UniqueConstraint
from base import Base  # Make sure base.py defines declarative Base correctly

# --- Streaming Data Model ---
class StreamingData(Base):
    __tablename__ = "streaming_data"
    __table_args__ = (
        UniqueConstraint("timestamp", "coin_id", name="_streaming_coin_ts_uc"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False, index=True)
    coin_id = Column(String(20), nullable=False, index=True)
    price_usd = Column(Float, nullable=False)
    market_cap = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

    def __repr__(self):
        return f"<StreamingData(id={self.id}, coin_id='{self.coin_id}', timestamp='{self.timestamp}', price_usd={self.price_usd})>"

# --- Historical Data Model ---
class HistoricalData(Base):
    __tablename__ = "historical_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False, index=True)
    coin_id = Column(String(20), nullable=False, index=True)
    price_usd = Column(Float, nullable=False)
    market_cap = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

    def __repr__(self):
        return f"<HistoricalData(id={self.id}, coin_id='{self.coin_id}', timestamp='{self.timestamp}', price_usd={self.price_usd})>"

# --- User Model ---
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"
        
from pydantic import BaseModel
from datetime import datetime

# ---- API Models ------
class ModelPredictions(BaseModel):
    btc_next_day_price: float
    btc_direction: str
    btc_confidence: float
    eth_next_day_price: float
    eth_direction: str
    eth_confidence: float
    trump_next_day_price: float
    trump_direction: str
    trump_confidence: float

class PredictionResponse(BaseModel):
    timestamp: datetime
    features_used: dict
    model_predictions: ModelPredictions

