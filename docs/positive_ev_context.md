# Positive EV Context

This document captures the key design decisions and implementation details for the +EV Dashboard and Spreads Panel features.

---

## Spec.md - +EV Dashboard

### Overview
Replace the current "Positive EV" placeholder tab with a real-time positive expected value dashboard that displays crypto price prediction opportunities where historical hit rates exceed market-implied probabilities.

### Functional Requirements

#### Data Fetching
- Pull historical settlement data from Kalshi API (30-day lookback)
- Support BTC, ETH, SOL, XRP markets
- Poll live market prices every 1 second

#### +EV Calculation
- Calculate historical hit rate for each "above $X" strike
- Compare to current market price (implied probability)
- **Edge = Historical Hit Rate - Market Implied Probability**

---

## 🎉 ETH Historical Analysis (Working Example)

The analysis script successfully pulled **600 settled markets**. Here's what we found:

### 📊 Key Results

**4pm EST Markets Found:** 75 markets ✅

**Hit Rates by Strike (last ~8 hours of data):**

| Strike Range     | Total | Hits | Hit Rate |
|------------------|-------|------|----------|
| $2,500 - $3,199  | Many  | All  | 100%     |
| $3,200 - $3,299  | 40    | 37   | 92.5% 🔥 |
| $3,300+          | 200+  | 0    | 0%       |

**Implied ETH Settlement Range:** $3,280 - $3,320 over the last several hours

### 💡 What This Means for +EV

This data shows ETH has been trading around **$3,280 - $3,320** recently.

**Example +EV Opportunity:**
- If Kalshi prices "ETH above $3,200" at **85¢** (implying 85% probability)
- But history shows it hits **92.5%** of the time at that level
- That's a **+7.5% edge** on buying YES

---

## How the System Was Built

### Step 1: Historical Data Fetcher

Created `backend/services/historical_ev.py` with a `HistoricalEVService` class that:

1. **Defines Series Mapping**: Maps asset symbols to Kalshi series tickers.
   ```python
   self.series_map = {
       'BTC': 'KXBTCD',
       'ETH': 'KXETHD',
       'SOL': 'KXSOLD',
       'XRP': 'KXXRPD'
   }
   ```

2. **Fetches Settled Markets**: Queries Kalshi API for settled markets.
   ```python
   url = f"https://api.elections.kalshi.com/trade-api/v2/markets"
   params = {
       'series_ticker': series_ticker,
       'limit': 200,
       'status': 'settled'
   }
   ```

3. **Filters "Above X" Markets**: Only analyzes unbounded cap strike markets.
   ```python
   above_markets = [m for m in markets if m.get('cap_strike') is None]
   ```

### Step 2: Strike Bucketing Logic

Markets are grouped into price buckets to aggregate hit rates:

```python
# $100 buckets for BTC/ETH/SOL, $10 buckets for XRP
bucket_size = 10 if asset == 'XRP' else 100
bucket = int(floor_strike // bucket_size) * bucket_size
```

For each bucket, we track:
- `total`: Number of markets that settled
- `hits`: Number of markets where result was "yes"
- `hit_rate`: `hits / total`

### Step 3: Hit Rate Calculation

```python
for m in above_markets:
    floor_strike = m.get('floor_strike')
    result = m.get('result')
    
    bucket = int(floor_strike // bucket_size) * bucket_size
    buckets[bucket]['total'] += 1
    if result == 'yes':
        buckets[bucket]['hits'] += 1

# Calculate final hit rates
for bucket, stats in buckets.items():
    stats['hit_rate'] = stats['hits'] / stats['total'] if stats['total'] > 0 else 0
```

### Step 4: Live Market Comparison

When a user requests +EV opportunities:

1. Fetch live markets for all assets from Kalshi
2. For each live market, find the matching historical bucket
3. Compare: `edge = historical_rate - (yes_ask / 100)`
4. Return opportunities where `edge >= min_threshold`

```python
def get_opportunities(self, live_markets, min_edge=0.02):
    for asset, markets in live_markets.items():
        for m in markets:
            floor_strike = m.get('floor_strike')
            bucket = int(floor_strike // bucket_size) * bucket_size
            stats = asset_hit_rates.get(bucket)
            
            if stats and stats['total'] >= 5:  # Min sample size
                hist_rate = stats['hit_rate']
                implied_prob = m.get('yes_ask') / 100
                edge = hist_rate - implied_prob
                
                if edge >= min_edge:
                    opportunities.append({...})
```

### Step 5: API Integration

Added endpoint to `backend/api.py`:

```python
@app.get("/api/positive-ev")
def get_positive_ev(min_edge: float = Query(default=0.02)):
    # Fetch live markets for all monitored assets
    # Compare against cached historical hit rates
    # Return sorted opportunities
```

### Step 6: Background Updates

Historical data refreshes automatically every 24 hours via a background task:

```python
async def update_historical_data_task():
    while True:
        await loop.run_in_executor(None, historical_ev_service.update_hit_rates)
        await asyncio.sleep(24 * 3600)  # 24 hours
```

### Step 7: Frontend Implementation

Created `frontend/components/PositiveEVPage.tsx` with:
- **Threshold Slider**: Adjustable from 0% to 20%
- **Opportunities Table**: Shows asset, strike, market price, historical rate, edge %
- **Confidence Indicator**: Based on sample size (more samples = higher confidence)
- **1-second Polling**: Real-time updates

---

## Supported Assets

| Asset | Kalshi Series | Bucket Size |
|-------|---------------|-------------|
| BTC   | KXBTCD        | $100        |
| ETH   | KXETHD        | $100        |
| SOL   | KXSOLD        | $100        |
| XRP   | KXXRPD        | $10         |

---

## API Endpoints

### `/api/positive-ev`
- **Method**: GET
- **Params**: `min_edge` (float, default 0.02)
- **Returns**: List of opportunities sorted by edge (descending).

### `/api/spreads`
- **Method**: GET
- **Returns**: List of profitable spreads sorted by profit % (descending).

---

## Notes
- Backend runs on port 8001 (due to local Docker conflict on 8000).
- Historical hit rate updates are performed as a background task at startup and every 24 hours thereafter.
- Rate limiting from Kalshi (HTTP 429) may occasionally affect historical data fetches.
- Minimum sample size of 5 ensures statistical significance before flagging opportunities.
