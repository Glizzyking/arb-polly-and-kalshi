# Spec: Spreads Panel

## Overview
Build a new "Spreads" tab in the main navigation that displays profitable arbitrage opportunities between Kalshi and Polymarket prediction markets for crypto assets. The panel shows only profitable spreads with direct links to place bets on each platform.

## Functional Requirements

### 1. Data Fetching
- Poll Kalshi and Polymarket APIs every 1 second
- Support BTC, ETH, SOL, XRP markets
- Match equivalent markets between platforms (same asset, same timeframe, same strike)

### 2. Spread Calculation
- Compare prices for matching markets on both platforms
- Calculate profit % = (1.00 - Kalshi_Yes - Polymarket_No) * 100 (or inverse)
- Only show spreads where profit > 0%

### 3. UI Design (Reference: "Middle Bets" style)
- **Dark theme** table layout
- **Columns**:
  - Profit % (prominently displayed, color-coded)
  - Event details (asset, strike, expiration)
  - Market type
  - Bet links (direct links to Kalshi and Polymarket markets)
- **Single scrollable view** with all profitable spreads across all assets
- **Sorted by profit %** (highest first)

### 4. Direct Bet Links
- Each row includes clickable buttons/icons linking directly to:
  - Kalshi market page
  - Polymarket market page
- Use platform-specific icons (like reference image)

### 5. Placement
- New tab in main navigation: "Spreads"
- Alongside: Home, Positive EV, Calculators

## Non-Functional Requirements
- 1-second polling interval
- Dark theme matching existing app
- Only show profitable opportunities (filter out 0% or negative)

## Acceptance Criteria
- [ ] New "Spreads" tab appears in main navigation
- [ ] Table shows only profitable spreads (>0%)
- [ ] Each row has direct links to Kalshi and Polymarket
- [ ] Profit % displayed prominently and sorted descending
- [ ] All 4 crypto assets (BTC, ETH, SOL, XRP) supported
- [ ] Real-time 1-second updates

## Out of Scope
- Trade execution
- Historical spread analysis
- Alerts/notifications
