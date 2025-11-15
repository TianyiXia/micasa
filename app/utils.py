"""Utility functions for the application"""
import re
from urllib.parse import unquote


def address_to_slug(address: str) -> str:
    """
    Convert an address to a URL-friendly slug matching Redfin format

    Example:
        "123 Main Street, San Francisco, CA 94102"
        -> "123-Main-Street-San-Francisco-CA-94102"
    """
    # Remove extra whitespace
    address = re.sub(r'\s+', ' ', address.strip())

    # Remove special characters except alphanumeric, spaces, and hyphens
    address = re.sub(r'[^\w\s-]', '', address)

    # Replace spaces with hyphens
    slug = address.replace(' ', '-')

    # Remove multiple consecutive hyphens
    slug = re.sub(r'-+', '-', slug)

    return slug


def slug_to_address_pattern(slug: str) -> str:
    """
    Convert a URL slug back to an address pattern for database lookup

    This handles URL-decoded slugs and converts them to a pattern
    that can be used for flexible address matching.
    """
    # URL decode first
    slug = unquote(slug)

    # Replace hyphens with spaces
    address = slug.replace('-', ' ')

    # Normalize whitespace
    address = re.sub(r'\s+', ' ', address.strip())

    return address


def normalize_address(address: str) -> str:
    """
    Normalize an address for consistent comparison

    - Converts to lowercase
    - Removes special characters
    - Normalizes whitespace
    - Removes common abbreviations variations
    """
    # Convert to lowercase
    address = address.lower()

    # Remove special characters except alphanumeric and spaces
    address = re.sub(r'[^\w\s]', ' ', address)

    # Normalize whitespace
    address = re.sub(r'\s+', ' ', address.strip())

    # Common abbreviations
    replacements = {
        ' street ': ' st ',
        ' avenue ': ' ave ',
        ' boulevard ': ' blvd ',
        ' drive ': ' dr ',
        ' road ': ' rd ',
        ' lane ': ' ln ',
        ' court ': ' ct ',
        ' circle ': ' cir ',
        ' place ': ' pl ',
    }

    for full, abbr in replacements.items():
        address = address.replace(full, abbr)
        address = address.replace(abbr.strip(), abbr.strip())

    return address


def extract_redfin_address_from_url(url: str) -> str:
    """
    Extract the address slug from a Redfin URL

    Example:
        "https://www.redfin.com/CA/Fremont/4558-Mowry-Ave-94538/home/1056822"
        -> "4558-Mowry-Ave-94538"
    """
    # Match pattern: /STATE/CITY/ADDRESS/home/ID
    pattern = r'/([A-Z]{2})/([^/]+)/([^/]+)/home/\d+'
    match = re.search(pattern, url)

    if match:
        state = match.group(1)
        city = match.group(2)
        address_slug = match.group(3)

        # Reconstruct full address slug
        return f"{address_slug}-{city}-{state}"

    return ""
