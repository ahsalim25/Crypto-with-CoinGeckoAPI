from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from base import Base
import os
import models 

# Load database URL from env or fallback
DATABASE_URL = os.getenv("DATABASE_URL") or "postgresql+psycopg2://daniel:daniel@postgres:5432/opa_project"

# Engine + Base
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables linked to this Base
Base.metadata.create_all(engine)

# Dependency: provide session to endpoints or scripts
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
