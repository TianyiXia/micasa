from typing import Optional, List
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime


class Listing(BaseModel):
    """Property listing data model - Extended for Stage 2"""
    # Core fields (Stage 1)
    id: UUID
    address: str
    bedrooms: int
    bathrooms: float
    sqft: int
    lot_size: int
    status: str

    # Additional fields from Redfin (Stage 2)
    price: Optional[int] = None
    price_per_sqft: Optional[int] = None
    hoa_fees: Optional[int] = None
    year_built: Optional[int] = None
    property_type: Optional[str] = None
    description: Optional[str] = None
    mls_number: Optional[str] = None
    days_on_market: Optional[int] = None
    redfin_url: Optional[str] = None
    photo_urls: List[str] = Field(default_factory=list)

    # Timestamps
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # For SQLAlchemy compatibility
