# Plan: Spreads Panel

## Phase 1: Backend - Spread Calculation Service
- [ ] Task: Create spread calculation module
  - [ ] Create `backend/services/spreads.py` with spread detection logic
  - [ ] Fetch matching markets from Kalshi and Polymarket
  - [ ] Calculate profit % for each matching pair
- [ ] Task: Implement market matching
  - [ ] Match markets by asset, strike, and expiration time
  - [ ] Support BTC, ETH, SOL, XRP
- [ ] Task: Add API endpoint
  - [ ] Add `/api/spreads` endpoint returning profitable spreads only
  - [ ] Include direct links to both platforms
  - [ ] Sort by profit % descending
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Backend' (Protocol in workflow.md)

## Phase 2: Frontend - Spreads Panel Component
- [ ] Task: Create SpreadsPage component
  - [ ] Create `frontend/components/SpreadsPage.tsx`
  - [ ] Dark theme table matching reference design
  - [ ] Columns: Profit %, Asset/Strike/Expiration, Kalshi Link, Polymarket Link
  - [ ] Platform icons for bet links
- [ ] Task: Implement real-time polling
  - [ ] Add 1-second polling interval
  - [ ] Only display profitable spreads (>0%)
  - [ ] Sort by profit % descending
- [ ] Task: Update navigation
  - [ ] Add new "Spreads" tab to main navigation
  - [ ] Position alongside Home, Positive EV, Calculators
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Frontend' (Protocol in workflow.md)

## Phase 3: Verification
- [ ] Task: Test backend endpoint
  - [ ] Verify `/api/spreads` returns correct profit calculations
  - [ ] Verify only profitable spreads are returned
- [ ] Task: Visual verification
  - [ ] Confirm new Spreads tab appears in navigation
  - [ ] Verify table displays with correct styling
  - [ ] Verify bet links open correct platform pages
  - [ ] Verify 1-second updates work
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Verification' (Protocol in workflow.md)
