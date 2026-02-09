import sys
import os
import asyncio
import json

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from tracker.api_clients import KalshiClient, PolymarketClient
from tracker.market_generator import MarketURLGenerator
from tracker.config import CRYPTO_CONFIGS
from services.price_fetcher import price_fetcher

async def main():
    kc = KalshiClient()
    pc = PolymarketClient()
    gen = MarketURLGenerator()
    
    # Test for BTC
    asset = "BTC"
    config = CRYPTO_CONFIGS[asset]
    
    print(f"--- DIAGNOSTIC DUMP for {asset} ---")
    print(f"Config: min_gap={config.min_gap}, max_gap={config.max_gap}")
    
    # 1. Poly Discovery
    try:
        market_info = gen.get_market_pair(config, kc, hours_offset=1)
        poly_slug = market_info["polymarket"]["slug"]
        print(f"Polymarket Slug: {poly_slug}")
        
        # Poly Prices
        poly_prices = pc.get_market_prices(poly_slug)
        print(f"Poly Prices: {poly_prices}")
        
        # Poly Strike
        price_res = price_fetcher.get_price_to_beat(asset, poly_slug)
        poly_strike = price_res.price
        print(f"Poly Strike (Price to Beat): {poly_strike}")
        
        # 2. Kalshi Discovery
        event_ticker = market_info["kalshi"]["ticker"]
        print(f"Kalshi Event Ticker: {event_ticker}")
        
        event = kc.get_event(event_ticker)
        markets = event.get("markets", [])
        print(f"Found {len(markets)} Kalshi markets.")
        
        # Filter Logic Simulation
        print("\n--- Simulation ---")
        for m in markets:
            k_strike = float(m.get("floor_strike", 0) or 0)
            k_yes = float(m.get("yes_ask", 0))
            k_no = float(m.get("no_ask", 0))
            gap = abs(poly_strike - k_strike)
            
            # Simplified check
            is_valid_p = 0 < k_yes < 100 or 0 < k_no < 100
            is_in_gap = gap <= config.max_gap
            
            if gap < config.max_gap * 2: # Show nearby strikes
                status = "✅ PASS" if (is_valid_p and is_in_gap) else "❌ FAIL"
                print(f"Strike: {k_strike:10} | Gap: {gap:10.2f} | Yes: {k_yes:3} | No: {k_no:3} | {status}")
                if not is_in_gap: print(f"   -> Fail Reason: Gap {gap:.2f} > Max {config.max_gap}")
                if not is_valid_p: print(f"   -> Fail Reason: Price Invalid ({k_yes}/{k_no})")

    except Exception as e:
        print(f"Error during diagnostic: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
