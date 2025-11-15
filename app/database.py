"""Database models and session management using SQLAlchemy"""
from typing import AsyncGenerator
from sqlalchemy import Column, String, Integer, Float, DateTime, JSON
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from datetime import datetime
import os

# Database URL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./micasa.db")

# Create async engine
engine = create_async_engine(DATABASE_URL, echo=False)

# Create session maker
AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Create base class for models
Base = declarative_base()


class ListingDB(Base):
    """SQLAlchemy model for property listings"""
    __tablename__ = "listings"

    id = Column(String, primary_key=True, index=True)
    address = Column(String, nullable=False, index=True)
    address_normalized = Column(String, nullable=True, index=True)  # For flexible matching
    address_slug = Column(String, nullable=True, index=True, unique=True)  # URL-friendly version
    bedrooms = Column(Integer, nullable=False)
    bathrooms = Column(Float, nullable=False)
    sqft = Column(Integer, nullable=False)
    lot_size = Column(Integer, nullable=False)
    status = Column(String, nullable=False)

    # Additional Redfin fields
    price = Column(Integer, nullable=True)
    price_per_sqft = Column(Integer, nullable=True)
    hoa_fees = Column(Integer, nullable=True)
    year_built = Column(Integer, nullable=True)
    property_type = Column(String, nullable=True)
    description = Column(String, nullable=True)
    mls_number = Column(String, nullable=True, index=True)
    days_on_market = Column(Integer, nullable=True)
    redfin_url = Column(String, nullable=True, unique=True)
    photo_urls = Column(JSON, nullable=True)  # Store as JSON array

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """Close database connections"""
    await engine.dispose()
