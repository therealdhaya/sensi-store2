import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

backend_dir = Path(__file__).resolve().parents[2]
default_database = backend_dir / "sensi_store.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{default_database}")

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
