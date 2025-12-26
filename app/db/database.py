from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

engine = None
SessionLocal = None
Base = declarative_base()

def get_engine():
    global engine, SessionLocal
    if engine is None:
        engine = create_engine(settings.DB_URL)
        SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=engine,
        )
    return engine

def get_db():
    get_engine()
    db = SessionLocal() # type: ignore
    try:
        yield db
    finally:
        db.close()
