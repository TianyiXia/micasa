"""Tests for data models"""
from uuid import UUID, uuid4
import pytest
from pydantic import ValidationError
from app.models import Listing


class TestListing:
    """Test cases for Listing model"""

    def test_listing_valid_creation(self):
        """Test creating a valid listing"""
        listing_id = uuid4()
        listing = Listing(
            id=listing_id,
            address="123 Main St, San Francisco, CA 94102",
            bedrooms=3,
            bathrooms=2.5,
            sqft=1800,
            lot_size=5000,
            status="Active"
        )

        assert listing.id == listing_id
        assert listing.address == "123 Main St, San Francisco, CA 94102"
        assert listing.bedrooms == 3
        assert listing.bathrooms == 2.5
        assert listing.sqft == 1800
        assert listing.lot_size == 5000
        assert listing.status == "Active"

    def test_listing_with_uuid_string(self):
        """Test creating a listing with UUID as string"""
        listing = Listing(
            id="123e4567-e89b-12d3-a456-426614174000",
            address="456 Oak Ave, Palo Alto, CA 94301",
            bedrooms=4,
            bathrooms=3.0,
            sqft=2400,
            lot_size=7500,
            status="Pending"
        )

        assert isinstance(listing.id, UUID)
        assert str(listing.id) == "123e4567-e89b-12d3-a456-426614174000"

    def test_listing_missing_required_field(self):
        """Test that missing required fields raise validation error"""
        with pytest.raises(ValidationError) as exc_info:
            Listing(
                id=uuid4(),
                address="123 Main St",
                bedrooms=3,
                # Missing bathrooms
                sqft=1800,
                lot_size=5000,
                status="Active"
            )

        assert "bathrooms" in str(exc_info.value)

    def test_listing_invalid_types(self):
        """Test that invalid types raise validation error"""
        with pytest.raises(ValidationError):
            Listing(
                id=uuid4(),
                address="123 Main St",
                bedrooms="three",  # Should be int
                bathrooms=2.5,
                sqft=1800,
                lot_size=5000,
                status="Active"
            )

    def test_listing_half_bathrooms(self):
        """Test that half bathrooms are properly stored"""
        listing = Listing(
            id=uuid4(),
            address="789 Pine St",
            bedrooms=2,
            bathrooms=1.5,
            sqft=1200,
            lot_size=3000,
            status="Active"
        )

        assert listing.bathrooms == 1.5

    def test_listing_various_statuses(self):
        """Test various listing statuses"""
        statuses = ["Active", "Pending", "Sold", "Contingent", "Off Market"]

        for status in statuses:
            listing = Listing(
                id=uuid4(),
                address="Test Address",
                bedrooms=3,
                bathrooms=2.0,
                sqft=1500,
                lot_size=4000,
                status=status
            )
            assert listing.status == status

    def test_listing_model_serialization(self):
        """Test that listing can be serialized to dict"""
        listing_id = uuid4()
        listing = Listing(
            id=listing_id,
            address="123 Main St",
            bedrooms=3,
            bathrooms=2.0,
            sqft=1800,
            lot_size=5000,
            status="Active"
        )

        listing_dict = listing.model_dump()

        assert listing_dict["id"] == listing_id
        assert listing_dict["address"] == "123 Main St"
        assert listing_dict["bedrooms"] == 3
        assert listing_dict["bathrooms"] == 2.0
        assert listing_dict["sqft"] == 1800
        assert listing_dict["lot_size"] == 5000
        assert listing_dict["status"] == "Active"
