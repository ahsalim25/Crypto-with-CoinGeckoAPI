#Defines Communication with the Database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.orm import declarative_base
from sqlalchemy import create_engine

DATABASE_URL = "postgresql://admin:demo@localhost:5432/crypto_data"
engine = create_engine(DATABASE_URL)

Base = declarative_base()

Base.metadata.create_all(engine)  # Creates all missing tables

# Create a Session Local instance
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base for models
Base = declarative_base()

# Dependency function to get a database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
