from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

# Database URL
DATABASE_URL =  settings.DATABASE_URL

# Create Database Engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=settings.DEBUG
)

# Create Session Factory
SessionLocal = sessionmaker(
    autocommit = False,
    autoflush=False,
    bind=engine
)

# Database Dependency
def get_db():
    db: Session = SessionLocal()

    try:
        yield db

    finally:
        db.close()