#Defines Communication with the Database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

env_url = os.getenv("DATABASE_URL")

if env_url:
    DATABASE_URL = env_url
else:
    # this is extra in case runnning it locally and not inside the container
    DATABASE_URL = "postgresql+psycopg2://daniel:daniel@localhost:5432/opa_project"
    
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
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
