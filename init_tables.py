from db_config import Base, engine
import models

print("Creating all tables if missing ...")
Base.metadata.create_all(engine)
print("Tables created (or already existed).")