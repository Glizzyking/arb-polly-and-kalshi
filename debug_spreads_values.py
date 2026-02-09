
import os
import sys
import logging

# Adjust path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend')))

from services.spreads import SpreadsService
from tracker.config import CRYPTO_CONFIGS
from services.price_fetcher import price_fetcher

# Setup logging to see what's happening
logging.basicConfig(level=logging.INFO)

def debug_spreads():
    print("="*60)
    print("DEBUGGING SPREADS DATA")
    print("="*60)
    
    service = SpreadsService()
    
    for asset, config in CRYPTO_CONFIGS.items():
        print(f"\n🪙 ASSET: {asset}")
        
        # 1. Check Market Pair
        try:
            # Replicate offsets logic
            import datetime
            now = datetime.datetime.now()
            offset = 2 if now.minute >= 55 else 1
            print(f"   Time: {now.strftime('%H:%M:%S')} (Minute {now.minute}) -> Offset: {offset}")
            
            market_info = service.generator.get_market_pair(config, service.kalshi, hours_offset=offset)
            k_ticker = market_info["kalshi"]["ticker"]
            p_slug = market_info["polymarket"]["slug"]
            print(f"   Kalshi Ticker: {k_ticker}")
            print(f"   Poly Slug:     {p_slug}")
        except Exception as e:
            print(f"   ❌ Error getting market pair: {e}")
            continue

        # 2. Check Prices
        try:
            poly_price = price_fetcher.get_price_to_beat(asset)
            print(f"   Ref Price: {poly_price.price} (Source: {poly_price.source})")
            
            p_data = service.poly.get_market_prices(p_slug)
            if not p_data:
                print("   ❌ Poly Data: None (Market not found/inactive?)")
                continue
                
            poly_liq = p_data.get("liquidity", 0)
            poly_vol = p_data.get("total_volume", 0)
            print(f"   Poly Liq: ${poly_liq:,.2f} | Vol: ${poly_vol:,.2f}")
            
            up = p_data["outcomes"].get("Up", 0)
            down = p_data["outcomes"].get("Down", 0)
            
            # Estimate Logic
            up_qty = int(poly_liq / (up or 1) / 10)
            down_qty = int(poly_liq / (down or 1) / 10)
            print(f"   Poly Est Qty: UP={up_qty}, DOWN={down_qty}")
            
        except Exception as e:
            print(f"   ❌ Error fetching Poly data: {e}")
            continue

        # 3. Check Kalshi Markets
        try:
            k_event = service.kalshi.get_event(k_ticker)
            if not k_event:
                 print("   ❌ Kalshi Event: None (Not found?)")
                 continue
                 
            markets = k_event.get("markets", [])
            print(f"   Kalshi Markets Found: {len(markets)}")
            
            if len(markets) > 0:
                print(f"   Scanning {len(markets)} markets for non-zero liquidity...")
                
                # DEBUG KEYS
                first = markets[0]
                print(f"   Sample Keys: {list(first.keys())}")
                print(f"   Sample Market: {first}")
                
                found_liq = False
                for m in markets:
                    y_qty = m.get("yes_ask_quantity", 0)
                    n_qty = m.get("no_ask_quantity", 0)
                    strike = m.get("floor_strike")
                    
                    if y_qty > 0 or n_qty > 0:
                        print(f"     ✅ Strike {strike}: YesQty={y_qty}, NoQty={n_qty}")
                        found_liq = True
                
                if not found_liq:
                    print("     ⚠️  ALL 75+ MARKETS HAVE 0 QUANTITY REPORTED!")
        except Exception as e:
            print(f"   ❌ Error fetching Kalshi data: {e}")

if __name__ == "__main__":
    debug_spreads()
