---
description: Start both frontend and backend dev servers
---

# /run-dev - Start Development Servers

// turbo-all

## Steps

1. Stop any existing processes on ports 3000 and 8000:
```bash
lsof -ti:3000 | xargs kill -9 2>/dev/null; lsof -ti:8000 | xargs kill -9 2>/dev/null; echo "Ports cleared"
```

2. Start the backend (Python FastAPI on port 8000):
```bash
cd /Users/george/Desktop/bitcoin\ arb/polymarket-kalshi-btc-arbitrage-bot/backend && source venv/bin/activate && uvicorn api:app --host 0.0.0.0 --port 8000
```

3. Start the frontend (Next.js on port 3000):
```bash
cd /Users/george/Desktop/bitcoin\ arb/polymarket-kalshi-btc-arbitrage-bot/frontend && npm run dev
```

## Access URLs
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
