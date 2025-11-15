"""Redfin listing scraper using Playwright"""
import re
from typing import Optional, Dict, Any
from uuid import uuid4
from playwright.async_api import async_playwright, Page
from bs4 import BeautifulSoup
from app.models import Listing


class RedfinScraper:
    """Scraper for Redfin property listings"""

    def __init__(self):
        self.base_url = "https://www.redfin.com"

    async def scrape_listing(self, url: str) -> Listing:
        """
        Scrape a Redfin listing page and return a Listing object

        Args:
            url: Full Redfin listing URL

        Returns:
            Listing object with scraped data

        Raises:
            ValueError: If URL is invalid or scraping fails
        """
        if not url.startswith("https://www.redfin.com"):
            raise ValueError("Invalid Redfin URL")

        async with async_playwright() as p:
            # Launch browser with stealth options
            browser = await p.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-gpu',
                ]
            )

            # Create context with realistic browser fingerprint
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/Los_Angeles',
                extra_http_headers={
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                }
            )

            page = await context.new_page()

            # Stealth scripts to avoid detection
            await page.add_init_script("""
                // Remove webdriver property
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });

                // Mock chrome property
                window.chrome = {
                    runtime: {}
                };

                // Mock permissions
                const originalQuery = window.navigator.permissions.query;
                window.navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters)
                );

                // Mock plugins
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });

                // Mock languages
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });
            """)

            try:
                # Navigate to the listing page
                await page.goto(url, wait_until="load", timeout=60000)

                # Wait for content to load
                await page.wait_for_timeout(5000)

                # Get page content
                content = await page.content()
                soup = BeautifulSoup(content, "html.parser")

                # Extract data
                data = self._extract_data(soup, url)

                return Listing(**data)

            finally:
                await context.close()
                await browser.close()

    def _extract_data(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """Extract listing data from BeautifulSoup object"""
        data = {
            "id": uuid4(),
            "redfin_url": url,
        }

        # Extract address - try multiple selectors
        address_elem = (
            soup.find("h1", class_="full-address") or
            soup.find("h1", {"data-rf-test-id": "abp-streetLine"}) or
            soup.find("h1")
        )
        if address_elem:
            address_text = address_elem.get_text(strip=True)
            # Clean up the address
            data["address"] = re.sub(r'\s+', ' ', address_text)
        else:
            data["address"] = "Address not found"

        # Extract price - look for dollar amounts in the page
        price_elem = (
            soup.find("div", class_="statsValue") or
            soup.find("div", {"data-rf-test-id": "abp-price"}) or
            soup.find("span", string=re.compile(r'\$[\d,]+'))
        )
        if price_elem:
            price_text = price_elem.get_text(strip=True)
            price_match = re.search(r'\$([0-9,]+)', price_text)
            if price_match:
                data["price"] = int(price_match.group(1).replace(',', ''))

        # Extract bedrooms, bathrooms, sqft - try different approaches
        # Approach 1: Look for stat blocks
        stats = soup.find_all("div", class_="stat-block") or soup.find_all("div", {"data-rf-test-id": re.compile("abp-.*")})
        for stat in stats:
            text = stat.get_text(strip=True).lower()

            # Bedrooms
            if "bed" in text and "bedrooms" not in data:
                bed_match = re.search(r'(\d+)\s*bed', text)
                if bed_match:
                    data["bedrooms"] = int(bed_match.group(1))

            # Bathrooms
            if "bath" in text and "bathrooms" not in data:
                bath_match = re.search(r'([\d.]+)\s*bath', text)
                if bath_match:
                    data["bathrooms"] = float(bath_match.group(1))

            # Square feet
            if ("sq" in text or "sqft" in text) and "sqft" not in data:
                sqft_match = re.search(r'([\d,]+)\s*sq', text)
                if sqft_match:
                    data["sqft"] = int(sqft_match.group(1).replace(',', ''))

        # Approach 2: Search whole page text if not found
        page_text = soup.get_text()
        if "bedrooms" not in data:
            bed_match = re.search(r'(\d+)\s+Bed', page_text, re.IGNORECASE)
            if bed_match:
                data["bedrooms"] = int(bed_match.group(1))

        if "bathrooms" not in data:
            bath_match = re.search(r'([\d.]+)\s+Bath', page_text, re.IGNORECASE)
            if bath_match:
                data["bathrooms"] = float(bath_match.group(1))

        if "sqft" not in data:
            sqft_match = re.search(r'([\d,]+)\s+Sq\.?\s*Ft\.?', page_text, re.IGNORECASE)
            if sqft_match:
                data["sqft"] = int(sqft_match.group(1).replace(',', ''))

        # Extract lot size
        lot_elem = soup.find("div", {"data-rf-test-id": "abp-sqFt"})
        if lot_elem:
            lot_text = lot_elem.get_text(strip=True)
            lot_match = re.search(r'([\d,]+)', lot_text)
            if lot_match:
                data["lot_size"] = int(lot_match.group(1).replace(',', ''))

        # Extract status
        status_elem = soup.find("div", class_="status-text")
        if status_elem:
            data["status"] = status_elem.get_text(strip=True)
        else:
            data["status"] = "Unknown"

        # Extract property type
        type_elem = soup.find("div", {"data-rf-test-id": "abp-propertyType"})
        if type_elem:
            data["property_type"] = type_elem.get_text(strip=True)

        # Extract year built
        year_elem = soup.find("div", {"data-rf-test-id": "abp-yearBuilt"})
        if year_elem:
            year_match = re.search(r'(\d{4})', year_elem.get_text(strip=True))
            if year_match:
                data["year_built"] = int(year_match.group(1))

        # Extract HOA fees
        hoa_elem = soup.find("div", {"data-rf-test-id": "abp-hoa"})
        if hoa_elem:
            hoa_text = hoa_elem.get_text(strip=True)
            hoa_match = re.search(r'\$([0-9,]+)', hoa_text)
            if hoa_match:
                data["hoa_fees"] = int(hoa_match.group(1).replace(',', ''))

        # Extract MLS number
        mls_elem = soup.find("div", {"data-rf-test-id": "abp-mlsId"})
        if mls_elem:
            data["mls_number"] = mls_elem.get_text(strip=True)

        # Extract description
        desc_elem = soup.find("div", class_="remarks")
        if desc_elem:
            data["description"] = desc_elem.get_text(strip=True)

        # Extract days on market
        dom_elem = soup.find("div", {"data-rf-test-id": "abp-daysOnMarket"})
        if dom_elem:
            dom_match = re.search(r'(\d+)', dom_elem.get_text(strip=True))
            if dom_match:
                data["days_on_market"] = int(dom_match.group(1))

        # Extract photo URLs
        photo_urls = []
        photo_elems = soup.find_all("img", class_="photo-carousel-photo")
        for img in photo_elems[:10]:  # Limit to 10 photos
            src = img.get("src")
            if src and src.startswith("http"):
                photo_urls.append(src)
        data["photo_urls"] = photo_urls

        # Set defaults for required fields if not found
        data.setdefault("bedrooms", 0)
        data.setdefault("bathrooms", 0.0)
        data.setdefault("sqft", 0)
        data.setdefault("lot_size", 0)

        return data


async def scrape_redfin_listing(url: str) -> Listing:
    """
    Helper function to scrape a Redfin listing

    Args:
        url: Full Redfin listing URL

    Returns:
        Listing object with scraped data
    """
    scraper = RedfinScraper()
    return await scraper.scrape_listing(url)
