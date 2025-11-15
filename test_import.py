"""
Quick test script to import a Redfin listing

Usage:
    python test_import.py
"""
import asyncio
import httpx

async def test_import():
    """Test importing a Redfin listing"""
    url = "https://www.redfin.com/CA/Fremont/4558-Mowry-Ave-94538/home/1056822"

    print(f"Testing import of: {url}")
    print("This may take 30-60 seconds...")

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/listings/import",
            json={"url": url},
            timeout=120.0  # 2 minute timeout for scraping
        )

        if response.status_code == 200:
            result = response.json()
            print("\nSuccess!")
            print(f"Listing ID: {result['listing_id']}")
            print(f"Message: {result['message']}")
            print(f"\nView at: http://localhost:8000/listings/{result['listing_id']}")
        else:
            print(f"\nError: {response.status_code}")
            print(response.text)

if __name__ == "__main__":
    asyncio.run(test_import())
