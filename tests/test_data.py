"""Tests for data layer"""
from uuid import UUID
import pytest
from app.data import get_listing, MOCK_LISTINGS
from app.models import Listing


class TestGetListing:
    """Test cases for get_listing function"""

    def test_get_existing_listing_first(self):
        """Test getting the first mock listing"""
        listing_id = UUID("123e4567-e89b-12d3-a456-426614174000")
        listing = get_listing(listing_id)

        assert listing is not None
        assert isinstance(listing, Listing)
        assert listing.id == listing_id
        assert listing.address == "123 Main Street, San Francisco, CA 94102"
        assert listing.bedrooms == 3
        assert listing.bathrooms == 2.5
        assert listing.sqft == 1850
        assert listing.lot_size == 5000
        assert listing.status == "Active"

    def test_get_existing_listing_second(self):
        """Test getting the second mock listing"""
        listing_id = UUID("123e4567-e89b-12d3-a456-426614174001")
        listing = get_listing(listing_id)

        assert listing is not None
        assert isinstance(listing, Listing)
        assert listing.id == listing_id
        assert listing.address == "456 Oak Avenue, Palo Alto, CA 94301"
        assert listing.bedrooms == 4
        assert listing.bathrooms == 3.0
        assert listing.sqft == 2400
        assert listing.lot_size == 7500
        assert listing.status == "Pending"

    def test_get_nonexistent_listing(self):
        """Test getting a listing that doesn't exist"""
        nonexistent_id = UUID("00000000-0000-0000-0000-000000000000")
        listing = get_listing(nonexistent_id)

        assert listing is None

    def test_mock_listings_count(self):
        """Test that we have the expected number of mock listings"""
        assert len(MOCK_LISTINGS) == 2

    def test_mock_listings_all_valid(self):
        """Test that all mock listings are valid Listing objects"""
        for listing_id, listing in MOCK_LISTINGS.items():
            assert isinstance(listing_id, UUID)
            assert isinstance(listing, Listing)
            assert listing.id == listing_id

    def test_mock_listings_ids_match(self):
        """Test that listing IDs in dict keys match the listing objects"""
        for listing_id, listing in MOCK_LISTINGS.items():
            assert listing.id == listing_id

    def test_get_listing_returns_same_object(self):
        """Test that get_listing returns the same object from MOCK_LISTINGS"""
        listing_id = UUID("123e4567-e89b-12d3-a456-426614174000")
        listing1 = get_listing(listing_id)
        listing2 = get_listing(listing_id)

        # Should be the same object reference
        assert listing1 is listing2
        assert listing1 is MOCK_LISTINGS[listing_id]
