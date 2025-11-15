# Micasa - Real Estate Listing Platform

A simplified real estate listing web application inspired by Redfin, built with FastAPI and HTMX.

## Current Status: Stage 1 (MVP)

Stage 1 features a basic listing detail page with mock data, server-side rendered HTML, and HTMX for interactivity.

## Tech Stack

- **Backend**: Python 3.10+ with FastAPI
- **Frontend**: HTMX for dynamic interactions
- **Templates**: Jinja2
- **Data**: In-memory mock data (Stage 1)

## Project Structure

```
micasa/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application and routes
│   ├── models.py            # Pydantic data models
│   ├── data.py              # Mock listing data
│   ├── static/
│   │   └── css/
│   │       └── style.css    # Application styles
│   └── templates/
│       ├── base.html        # Base template
│       ├── home.html        # Home page
│       └── listing_detail.html  # Listing detail page
├── requirements.txt
├── DESIGN.md
└── README.md
```

## Setup Instructions

### 1. Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
uvicorn app.main:app --reload
```

The application will be available at `http://localhost:8000`

## Available Endpoints

- `GET /` - Home page with links to sample listings
- `GET /listings/{listing_id}` - Listing detail page
- `GET /health` - Health check endpoint

## Sample Listings

Two mock listings are available for testing:

1. `123e4567-e89b-12d3-a456-426614174000` - San Francisco property
2. `123e4567-e89b-12d3-a456-426614174001` - Palo Alto property

Visit `http://localhost:8000` to see links to both listings.

## Development

### Running with Auto-Reload

The `--reload` flag enables auto-reload during development:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Project Roadmap

See [DESIGN.md](DESIGN.md) for the complete development roadmap including:

- **Stage 1** (Current): Basic listing detail page with mock data
- **Stage 2** (Next): Redfin crawler to import real listing data
- **Stage 3** (Future): AI-powered disclosure document analysis

## Features (Stage 1)

- Clean, responsive listing detail page
- Property information display (bedrooms, bathrooms, square footage, lot size)
- Status badges (Active, Pending, Sold)
- Server-side rendering with Jinja2
- HTMX integration for future interactive features
- Professional UI with custom CSS

## License

MIT
