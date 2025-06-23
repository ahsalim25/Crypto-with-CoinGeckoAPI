from fastapi import HTTPException
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import StreamingData, Base  # Import table model
from fastapi import FastAPI
from auth import auth_router  # Import auth module
from db_config import engine, get_db, Base


app = FastAPI()
app.include_router(auth_router, prefix="/auth")

# Database Connection
DATABASE_URL = "postgresql://admin:demo@localhost:5432/opa_project"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
    
    
    
@app.get("/")
def home():
    return {"message": "Streaming Data API is running"}

@app.get("/crypto/{symbol}")
def get_latest_price(symbol: str, max_age_minutes: int = 5, db: Session = Depends(get_db)):
    symbol = symbol.upper()
    result = db.query(StreamingData)\
        .filter(StreamingData.symbol == symbol)\
        .order_by(StreamingData.timestamp.desc())\
        .first()

    if result is None:
        raise HTTPException(status_code=404, detail="No data found for this symbol")

    return {
        "symbol": result.symbol,
        "timestamp": result.timestamp,
        "price": result.price,
        "bid": result.bid,
        "ask": result.ask
    }


