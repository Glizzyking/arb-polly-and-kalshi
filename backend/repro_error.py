import sys
import os
import logging
import traceback

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.spreads import SpreadsService
from tracker.config import CRYPTO_CONFIGS

# Disable logging in spreads to see the raw error here
logging.getLogger('services.spreads').setLevel(logging.CRITICAL)

def test_spreads():
    service = SpreadsService()
    print("Starting spreads calculation test...")
    
    for asset, config in CRYPTO_CONFIGS.items():
        print(f"\n--- Testing {asset} ---")
        try:
            # Inline the loop logic to see exactly where it fails
            now = __import__('datetime').datetime.now()
            offset = 2 if now.minute >= 55 else 1
            
            market_info = service.generator.get_market_pair(config, service.kalshi, hours_offset=offset)
            kalshi_ticker = market_info["kalshi"]["ticker"]
            poly_slug = market_info["polymarket"]["slug"]
            
            kalshi_event = service.kalshi.get_event(kalshi_ticker)
            poly_prices = service.poly.get_market_prices(poly_slug)
            
            print(f"Kalshi Event: {'Found' if kalshi_event else 'Missing'}")
            print(f"Poly Prices: {'Found' if poly_prices else 'Missing'}")
            
            if not kalshi_event or not poly_prices:
                print("Skipping due to missing data")
                continue

            kalshi_markets = kalshi_event.get("markets", [])
            print(f"Kalshi Markets type: {type(kalshi_markets)}")
            
            # This is where I suspect it fails
            for km in kalshi_markets:
                pass
            print(f"Iteration over kalshi_markets successful ({len(kalshi_markets) if kalshi_markets else 0} markets)")

            # Check inside the loop logic
            for km in kalshi_markets:
                 # Check Option 1
                 if km.get("yes_ask") is not None:
                     k_ticker = km["ticker"]
                     k_orderbook = service.kalshi.get_orderbook(k_ticker)
                     if k_orderbook:
                         print(f"Orderbook YES type: {type(k_orderbook.get('yes'))}")
                         for level in k_orderbook.get("yes", []):
                             pass
            
            print(f"Success for {asset}")
        except Exception as e:
            print(f"Error in {asset}: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    test_spreads()
