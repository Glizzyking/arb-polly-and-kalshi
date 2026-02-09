# Spec: +EV Dashboard

## Overview
Replace the current "Positive EV" placeholder tab with a real-time positive expected value dashboard that displays crypto price prediction opportunities where historical hit rates exceed market-implied probabilities.

## Functional Requirements

### 1. Data Fetching
- Pull historical settlement data from Kalshi API (30-day lookback)
- Support BTC, ETH, SOL, XRP markets (series tickers: KXBTCD, KXETHD, KXSOLD, KXXRPD)
- Poll live market prices every 1 second for real-time updates
- Fetch "above $X" style markets only (not bracket/zone markets)

### 2. +EV Calculation Engine
- Calculate historical hit rate for each strike level based on 30-day data
- Compare to current market price (implied probability = price in cents / 100)
- Edge = Historical Hit Rate - Market Implied Probability
- Example: If "ETH above $3,300" hits 65% historically but priced at 55¢, edge = +10%

### 3. UI Components
- **EV Threshold Slider**: Adjustable dial, minimum 2%, filters opportunities
- **Opportunities Table**: 
  - Columns: Asset, Strike, Current Price, Historical Rate, Edge %
  - Sorted by Edge (descending, highest first)
  - Real-time updates via 1-second polling
- **Asset Indicators**: Show BTC/ETH/SOL/XRP icons/labels

### 4. Placement
- Replace existing "Positive EV" tab (currently shows "Coming Soon")
- Accessible from main navigation

## Non-Functional Requirements
- 1-second polling interval for live data
- Dark theme consistent with existing app design
- Responsive layout

## Acceptance Criteria
- [ ] Dashboard shows live +EV opportunities for BTC, ETH, SOL, XRP
- [ ] EV threshold slider filters opportunities (2% minimum default)
- [ ] Data refreshes every 1 second
- [ ] Opportunities sorted by edge (descending)
- [ ] Replaces "Coming Soon" placeholder in Positive EV tab

## Out of Scope
- Trade execution (display only)
- Polymarket comparison (handled by Spreads Panel)
- Alerts/notifications
