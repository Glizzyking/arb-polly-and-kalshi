# Arbitrage Bot Backend API

This directory contains the FastAPI backend for the Polymarket-Kalshi Arbitrage Bot.

## ⚙️ Configuration & Permanent Fixes

### 1. Port Configuration
The backend MUST run on port **8000** for the frontend to connect correctly. 
- **Start Command**: `uvicorn api:app --host 0.0.0.0 --port 8000`

### 2. Service Logic Fixes (Feb 2026)
- **Spreads Endpoint**: The `/api/spreads` endpoint is implemented as an `async def` function and uses `asyncio.to_thread` to handle blocking service calls. This prevents "no running event loop" errors when the API is under load.
- **Positive EV Discovery**: The background aggregator (`background_positive_ev_aggregator`) now fetches data from both Kalshi and Polymarket to ensure the `edge` calculation has all required inputs for crypto assets.
- **Rate Limit Resilience**: The `HistoricalEVService` includes exponential backoff retry logic (specifically for Kalshi 429 errors) in `backend/services/historical_ev.py`.

## 🚀 Development

### Setup
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Running the API
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

## 📡 API Endpoints
- `GET /api/spreads`: Profitable arbitrage spreads.
- `GET /api/positive-ev`: Markets with positive expected value based on historical hit rates.
- `GET /arbitrage`: Real-time arbitrage matrix for a specific asset.
- `WS /ws/arbitrage`: Real-time price stream.
