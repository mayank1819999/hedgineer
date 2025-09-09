
# Equal-Weighted Stock Index Backend (Dockerized FastAPI, SQLite, Redis)

This project provides a backend service for tracking and managing a custom equal-weighted stock index. It uses FastAPI, SQLite, Redis caching, and yfinance for data acquisition, all containerized with Docker.

## Quick Start

### 1. Build and Start All Containers
```sh
docker-compose up --build
```
This will start both the FastAPI app and Redis containers.

### 2. Run Data Acquisition (Fetches 120 days of daily data for 200+ US stocks)
```sh
docker-compose run --rm app python3 app/data_acquisition.py
```
This will populate the SQLite database with fresh stock data.

### 3. Access the API Endpoints
The FastAPI app runs at: `http://localhost:8000`

#### Main Endpoints
- **Build index:** `POST /build-index`
- **Get index performance:** `GET /index-performance`
- **Get index composition:** `GET /index-composition`
- **Get composition changes:** `GET /composition-changes`
- **Export data (Excel):** `GET /export-data`

Example (using curl):
```sh
# Build the index
curl -X POST "http://localhost:8000/build-index"

# Get index performance
curl "http://localhost:8000/index-performance"

# Export data to Excel
curl -OJ "http://localhost:8000/export-data"
```

## Project Structure
- `Dockerfile`: Python app container setup
- `docker-compose.yml`: Multi-container orchestration
- `app/`: FastAPI app, routers, models, Redis client, data acquisition
- `app/data/index.db`: SQLite database file
- `app/data_acquisition.py`: Data ingestion script
- `app/routers/`: API endpoint implementations
- `.github/copilot-instructions.md`: Project setup checklist

## Notes
- Redis caching is enabled for all index endpoints for performance.
- All endpoints return JSON except `/export-data` (returns Excel file).
- Logging is enabled for all major operations.

## Requirements
- Docker & Docker Compose

## Troubleshooting
- If you see errors about delisted stocks, these are logged and skipped automatically.
- For any issues, check the FastAPI logs in the container output.
