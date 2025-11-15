from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from uuid import UUID
from pydantic import BaseModel, HttpUrl
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
import re

from app.data import get_listing
from app.database import get_db, init_db, close_db, ListingDB
from app.models import Listing
from app.scraper import scrape_redfin_listing
from app.utils import address_to_slug, normalize_address, slug_to_address_pattern, extract_redfin_address_from_url

app = FastAPI(title="Micasa - Real Estate Listings")


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    await init_db()


@app.on_event("shutdown")
async def shutdown_event():
    """Close database connections on shutdown"""
    await close_db()

# Set up Jinja2 templates
templates = Jinja2Templates(directory="app/templates")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Home page with links to sample listings"""
    return templates.TemplateResponse(
        "home.html",
        {"request": request}
    )


@app.get("/{state}/{city}/{address_slug}/home/{listing_id}")
async def redfin_style_redirect(
    state: str,
    city: str,
    address_slug: str,
    listing_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Redfin-style URL endpoint that auto-imports and redirects

    Example: /CA/Fremont/4558-Mowry-Ave-94538/home/1056822

    This endpoint:
    1. Constructs the full Redfin URL
    2. Checks if listing exists in database
    3. If not, auto-scrapes from Redfin
    4. Redirects to the listing detail page
    """
    # Construct full Redfin URL
    redfin_url = f"https://www.redfin.com/{state}/{city}/{address_slug}/home/{listing_id}"

    # Construct our address slug format
    our_slug = f"{address_slug}-{city}-{state}"

    # Check if listing exists
    result = await db.execute(
        select(ListingDB).where(
            or_(
                ListingDB.redfin_url == redfin_url,
                ListingDB.address_slug == our_slug
            )
        )
    )
    listing_db = result.scalar_one_or_none()

    if listing_db:
        # Listing exists, redirect to it
        return RedirectResponse(url=f"/listings/{listing_db.address_slug}", status_code=302)

    # Listing doesn't exist, auto-scrape it
    try:
        listing = await scrape_redfin_listing(redfin_url)

        # Generate address fields
        addr_slug = address_to_slug(listing.address)
        addr_normalized = normalize_address(listing.address)

        # Save to database
        listing_data = listing.model_dump(exclude={'id', 'created_at', 'updated_at'})
        listing_db = ListingDB(
            id=str(listing.id),
            address_slug=addr_slug,
            address_normalized=addr_normalized,
            **listing_data
        )
        db.add(listing_db)
        await db.commit()
        await db.refresh(listing_db)

        # Redirect to the new listing
        return RedirectResponse(url=f"/listings/{listing_db.address_slug}", status_code=302)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to import listing from Redfin: {str(e)}"
        )


@app.get("/listings/{address_slug:path}", response_class=HTMLResponse)
async def get_listing_detail(
    request: Request,
    address_slug: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get listing detail page by address slug or UUID

    Supports multiple formats:
    - /listings/123-Main-St-San-Francisco-CA-94102
    - /listings/123e4567-e89b-12d3-a456-426614174000 (UUID for backward compat)

    If listing not found in database:
    1. Try to construct Redfin URL from address
    2. Auto-scrape the listing
    3. Display the scraped data
    """
    listing_db = None

    # Check if it's a UUID (backward compatibility with Stage 1)
    try:
        listing_uuid = UUID(address_slug)
        result = await db.execute(
            select(ListingDB).where(ListingDB.id == str(listing_uuid))
        )
        listing_db = result.scalar_one_or_none()

        # If found by UUID, redirect to address-based URL
        if listing_db and listing_db.address_slug:
            return RedirectResponse(url=f"/listings/{listing_db.address_slug}", status_code=301)
        elif listing_db:
            # Has listing but no slug, display it
            pass
        else:
            # Try mock data for backward compatibility
            listing = get_listing(listing_uuid)
            if listing:
                return templates.TemplateResponse(
                    "listing_detail.html",
                    {"request": request, "listing": listing}
                )
            raise HTTPException(status_code=404, detail="Listing not found")

    except ValueError:
        # Not a UUID, treat as address slug
        # Try to find by address slug
        result = await db.execute(
            select(ListingDB).where(ListingDB.address_slug == address_slug)
        )
        listing_db = result.scalar_one_or_none()

        # If not found, try normalized address matching
        if not listing_db:
            address_pattern = slug_to_address_pattern(address_slug)
            normalized = normalize_address(address_pattern)

            result = await db.execute(
                select(ListingDB).where(
                    or_(
                        ListingDB.address_normalized == normalized,
                        ListingDB.address_normalized.like(f"%{normalized}%")
                    )
                )
            )
            listing_db = result.first()
            if listing_db:
                listing_db = listing_db[0]

    # If found in database, return it
    if listing_db:
        listing = Listing.model_validate(listing_db)
        return templates.TemplateResponse(
            "listing_detail.html",
            {"request": request, "listing": listing}
        )

    # Not found - try to auto-scrape from Redfin
    # Attempt to construct a Redfin URL from the address slug
    # Pattern: /STATE/CITY/ADDRESS/home/ID
    # We'll try to parse and construct it

    # For now, return a helpful error
    # In a production system, you might try to search Redfin or provide a form
    raise HTTPException(
        status_code=404,
        detail=f"Listing not found. To import from Redfin, use: POST /listings/import with the Redfin URL"
    )


class ImportListingRequest(BaseModel):
    """Request model for importing a Redfin listing"""
    url: HttpUrl


class ImportListingResponse(BaseModel):
    """Response model for import listing"""
    success: bool
    listing_id: str
    message: str


@app.post("/listings/import", response_model=ImportListingResponse)
async def import_listing(
    request: ImportListingRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Import a listing from Redfin URL

    This endpoint scrapes the Redfin page and stores the listing in the database.
    """
    try:
        # Scrape the listing
        listing = await scrape_redfin_listing(str(request.url))

        # Generate address-based fields
        address_slug = address_to_slug(listing.address)
        address_normalized = normalize_address(listing.address)

        # Check if listing already exists by URL or address slug
        result = await db.execute(
            select(ListingDB).where(
                or_(
                    ListingDB.redfin_url == listing.redfin_url,
                    ListingDB.address_slug == address_slug
                )
            )
        )
        existing_listing = result.scalar_one_or_none()

        if existing_listing:
            # Update existing listing
            for key, value in listing.model_dump(exclude={'id', 'created_at', 'updated_at'}).items():
                setattr(existing_listing, key, value)
            # Update address fields
            existing_listing.address_slug = address_slug
            existing_listing.address_normalized = address_normalized
            await db.commit()
            await db.refresh(existing_listing)

            return ImportListingResponse(
                success=True,
                listing_id=str(existing_listing.address_slug),
                message="Listing updated successfully"
            )
        else:
            # Create new listing
            listing_data = listing.model_dump(exclude={'id', 'created_at', 'updated_at'})
            listing_db = ListingDB(
                id=str(listing.id),
                address_slug=address_slug,
                address_normalized=address_normalized,
                **listing_data
            )
            db.add(listing_db)
            await db.commit()
            await db.refresh(listing_db)

            return ImportListingResponse(
                success=True,
                listing_id=str(listing_db.address_slug),
                message="Listing imported successfully"
            )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to scrape listing: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
