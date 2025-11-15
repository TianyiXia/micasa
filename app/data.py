from typing import Optional
from uuid import UUID
from app.models import Listing


# Mock listing data for Stage 1
MOCK_LISTINGS = {
    UUID("123e4567-e89b-12d3-a456-426614174000"): Listing(
        id=UUID("123e4567-e89b-12d3-a456-426614174000"),
        address="123 Main Street, San Francisco, CA 94102",
        bedrooms=3,
        bathrooms=2.5,
        sqft=1850,
        lot_size=5000,
        status="Active"
    ),
    UUID("123e4567-e89b-12d3-a456-426614174001"): Listing(
        id=UUID("123e4567-e89b-12d3-a456-426614174001"),
        address="456 Oak Avenue, Palo Alto, CA 94301",
        bedrooms=4,
        bathrooms=3.0,
        sqft=2400,
        lot_size=7500,
        status="Pending"
    ),
}


def get_listing(listing_id: UUID) -> Optional[Listing]:
    """Get a listing by ID from mock data"""
    return MOCK_LISTINGS.get(listing_id)
