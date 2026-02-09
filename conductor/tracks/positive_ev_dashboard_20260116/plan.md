# Plan: +EV Dashboard

## Phase 1: Backend - Historical Data Service
- [ ] Task: Create historical data fetcher module
  - [ ] Create `backend/services/historical_ev.py` with functions to fetch 30-day settled markets
  - [ ] Support all 4 crypto series: KXBTCD, KXETHD, KXSOLD, KXXRPD
  - [ ] Parse and store hit rates by strike bucket
- [ ] Task: Create +EV calculation engine
  - [ ] Calculate historical hit rate per strike level
  - [ ] Compare to live market prices for edge calculation
- [ ] Task: Add API endpoint
  - [ ] Add `/api/positive-ev` endpoint returning +EV opportunities
  - [ ] Include filtering by minimum EV threshold
- [ ] Task: Conductor - User Manual Verification 'Phase 1: Backend' (Protocol in workflow.md)

## Phase 2: Frontend - +EV Dashboard Component
- [ ] Task: Create PositiveEVPage component
  - [ ] Create `frontend/components/PositiveEVPage.tsx`
  - [ ] Implement opportunities table with columns: Asset, Strike, Price, Historical Rate, Edge
  - [ ] Add EV threshold slider (minimum 2%)
  - [ ] Sort by edge descending
- [ ] Task: Implement real-time polling
  - [ ] Add 1-second polling interval for live updates
  - [ ] Handle loading and error states
- [ ] Task: Update navigation
  - [ ] Replace "Coming Soon" placeholder in Positive EV tab
  - [ ] Wire up PositiveEVPage component
- [ ] Task: Conductor - User Manual Verification 'Phase 2: Frontend' (Protocol in workflow.md)

## Phase 3: Verification
- [ ] Task: Test backend endpoint
  - [ ] Verify `/api/positive-ev` returns correct data structure
  - [ ] Verify filtering by EV threshold works
- [ ] Task: Visual verification
  - [ ] Confirm dashboard displays in Positive EV tab
  - [ ] Verify slider filters opportunities
  - [ ] Verify 1-second updates work
- [ ] Task: Conductor - User Manual Verification 'Phase 3: Verification' (Protocol in workflow.md)
