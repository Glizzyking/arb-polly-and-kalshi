
import datetime
import pytz
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from tracker.market_generator import MarketURLGenerator
from tracker.config import CRYPTO_CONFIGS

def run_diagnostic():
    gen = MarketURLGenerator()
    now_et = gen.get_current_time()
    print(f"Current Time (ET): {now_et.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Current Minute: {now_et.minute}")

    # Check offsets
    for offset in [-1, 0, 1]:
        target = gen.get_target_hours(offset)
        target_start = target["start"]
        target_end = target["end"]
        
        print(f"\n--- Offset {offset} ({target_start.strftime('%I%p')} - {target_end.strftime('%I%p')} ET) ---")
        
        for symbol, config in list(CRYPTO_CONFIGS.items())[:1]: # Just BTC for now
            # Mock Kalshi client for now just to see generated values
            print(f"Asset: {symbol}")
            
            # Poly Slug
            poly_slug = gen.generate_polymarket_slug(config, target_start)
            print(f"  Polymarket Slug: {poly_slug}")
            
            # Kalshi Event (NEW LOGIC: Uses target_end/close_time)
            kalshi_event = gen.generate_event_ticker(config, target_end)
            print(f"  Kalshi Event:    {kalshi_event} (Corrected to use close time)")
            
            # Kalshi market closing at target_end
            close_iso = target_end.astimezone(pytz.UTC).strftime("%Y-%m-%dT%H:00:00Z")
            print(f"  Target Close:    {close_iso}")

if __name__ == "__main__":
    run_diagnostic()
