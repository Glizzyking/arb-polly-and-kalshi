
import os
import sys
import json
from datetime import datetime
import pytz

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from tracker.api_clients import KalshiClient
from tracker.market_generator import MarketURLGenerator
from tracker.config import CRYPTO_CONFIGS

def verify_discovery():
    gen = MarketURLGenerator()
    client = KalshiClient()
    
    for symbol in ["BTC", "ETH", "SOL", "XRP"]:
        config = CRYPTO_CONFIGS[symbol]
        print(f"\n===== VERIFYING {symbol} =====")
        
        # Offset 0 (current hour window)
        print(f"--- Offset 0 (Current) ---")
        info = gen.get_market_pair(config, client, hours_offset=0)
        print(f"Target Hour: {info['target_hour']}")
        print(f"Kalshi Ticker: {info['kalshi']['ticker']}")
        
        # Check if api.py would succeed
        event = client.get_event(info['kalshi']['ticker'])
        if event and event.get('markets'):
            print(f"SUCCESS: Found {len(event['markets'])} markets in event.")
        else:
            print(f"FAILURE: Event not found or has no markets.")

if __name__ == "__main__":
    verify_discovery()
