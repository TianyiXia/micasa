# Micasa - Design Document

## Overview
Micasa is a simplified real estate listing web application inspired by Redfin. It displays property listings and provides helpful analysis tools for potential buyers.

## Tech Stack
- **Backend**: Python with FastAPI
- **Frontend**: HTMX
- **Data Storage**: TBD (SQLite for development, PostgreSQL for production)

## Architecture
```
┌─────────────┐
│   Browser   │
│   (HTMX)    │
└──────┬──────┘
       │
       │ HTTP Requests
       │
┌──────▼──────────────────────┐
│   FastAPI Backend           │
│                             │
│  ┌─────────────────────┐   │
│  │   API Endpoints     │   │
│  └─────────────────────┘   │
│                             │
│  ┌─────────────────────┐   │
│  │  Crawler Service    │   │
│  │  (Stage 2)          │   │
│  └─────────────────────┘   │
│                             │
│  ┌─────────────────────┐   │
│  │  Analysis Service   │   │
│  │  (Stage 3)          │   │
│  └─────────────────────┘   │
└─────────────────────────────┘
```

## Development Stages

### Stage 1: Listing Detail Page (MVP)
**Goal**: Build a basic listing detail page with mock data

**Features**:
- Single page displaying property details
- Uses static/mock data
- Server-side rendered HTML with HTMX for interactivity

**Data Model - Listing**:
```python
class Listing:
    id: UUID           # Unique listing identifier
    address: str       # Full property address
    bedrooms: int      # Number of bedrooms
    bathrooms: float   # Number of bathrooms (can be x.5)
    sqft: int          # Square footage
    lot_size: int      # Lot size in sq ft
    status: str        # e.g., "Active", "Pending", "Sold"
```

**API Endpoints**:
- `GET /listings/{listing_id}` - Returns listing detail page (HTML)

**UI Components**:
- Property header (address, status)
- Key stats grid (bed/bath, sqft, lot size)
- Basic styling with CSS

### Stage 2: Redfin Crawler
**Goal**: Scrape listing data from Redfin URLs

**Features**:
- Accept Redfin listing URL as input
- Extract all relevant listing details
- Store in database
- Display scraped data on detail page

**Technical Approach**:
- Web scraping library: BeautifulSoup4 or Playwright for dynamic content
- Respect robots.txt and rate limiting
- Error handling for invalid URLs or unavailable listings

**API Endpoints**:
- `POST /listings/import` - Accepts Redfin URL, crawls and stores listing
- `GET /listings/{listing_id}` - Updated to show real scraped data

**Additional Data Fields** (from Redfin):
- Price
- Price history
- HOA fees
- Year built
- Property type
- Listing description
- Photos (URLs)
- Days on market
- MLS number

### Stage 3: Disclosure Document Analysis
**Goal**: AI-powered analysis of property disclosure documents

**Features**:
- Document upload interface on listing detail page
- PDF/document processing
- AI analysis to extract key information and red flags
- Summary display on the listing page

**Technical Approach**:
- File upload handling (FastAPI multipart forms)
- PDF text extraction: PyPDF2 or pdfplumber
- AI analysis: OpenAI API or local LLM
- Analysis stored alongside listing

**API Endpoints**:
- `POST /listings/{listing_id}/disclosure` - Upload disclosure document
- `GET /listings/{listing_id}/disclosure` - Get analysis results

**Analysis Output**:
- Summary of key findings
- Highlighted concerns or red flags
- Property condition notes
- Repairs and maintenance history
- Legal disclosures
- Recommended action items

**UI Components**:
- Upload button/form
- Loading state during analysis
- Analysis results panel
- Downloadable summary

## Data Storage Strategy

### Stage 1
- In-memory mock data (Python dictionary or list)

### Stage 2+
- SQLite for local development
- PostgreSQL for production
- Tables:
  - `listings` - Core listing data
  - `disclosures` - Uploaded documents and analysis
  - `listing_photos` - Property images (optional)

## Security Considerations
- Input validation on all endpoints
- File upload restrictions (size, type)
- Rate limiting on crawler to avoid IP bans
- Secure storage of uploaded documents
- API key protection for AI services

## Future Enhancements (Post-Stage 3)
- User accounts and saved listings
- Comparison tool for multiple properties
- Neighborhood data and analytics
- Market trend visualization
- Email alerts for new listings
- Mobile responsive design
- Search and filter functionality

## Development Setup
- Python 3.10+
- Virtual environment (venv or poetry)
- FastAPI with Uvicorn
- HTMX via CDN
- TailwindCSS or simple CSS for styling

## Success Metrics
- Stage 1: Functioning detail page with clean UI
- Stage 2: Successfully import 95%+ of Redfin listings
- Stage 3: Accurate disclosure analysis with <30s processing time
