from sqlalchemy import Column, Integer, String, Float, TIMESTAMP, Numeric
from db_config import engine, get_db, Base

class StreamingData(Base):
    __tablename__ = "streaming_data"

    timestamp = Column(TIMESTAMP(timezone=True), primary_key=True)
    symbol = Column(String, primary_key=True)
    price = Column(Float)
    bid = Column(Float, nullable=True)
    ask = Column(Float, nullable=True)

    def __repr__(self):
        return f"<StreamingData(symbol='{self.symbol}', timestamp='{self.timestamp}', price={self.price})>"

class HistoricalData(Base):
    __tablename__ = "historical_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(TIMESTAMP, nullable=False)
    coin_id = Column(String(20), nullable=False)
    price_usd = Column(Numeric, nullable=False)
    market_cap = Column(Numeric, nullable=False)
    volume = Column(Numeric, nullable=False)

    def __repr__(self):
        return (
            f"<HistoricalData(id={self.id}, coin_id='{self.coin_id}', "
            f"timestamp='{self.timestamp}', price_usd={self.price_usd})>"
        )

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"
