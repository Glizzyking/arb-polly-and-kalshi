
import os
import sys
import json
from datetime import datetime
import pytz

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from tracker.api_clients import KalshiClient
from tracker.config import CRYPTO_CONFIGS

def check_kalshi():
    client = KalshiClient()
    
    # Expected tickers for today's hourly markets
    # Assume ET time. Close at 7pm ET (19), 8pm ET (20), etc.
    expected_hours = [18, 19, 20, 21, 22]
    today_prefix = "KXBTCD-26FEB06"
    
    for hr in expected_hours:
        ticker = f"{today_prefix}{hr:02d}"
        print(f"\nChecking Event Ticker: {ticker}")
        try:
            event = client.get_event(ticker)
            if event:
                print(f"  Found Event! Title: {event.get('event', {}).get('title')}")
                markets = event.get('markets', [])
                print(f"  Markets in event: {len(markets)}")
                for m in markets[:3]:
                    print(f"    - {m['ticker']} | Close: {m['close_time']}")
            else:
                print(f"  Event not found.")
        except Exception as e:
            print(f"  Error checking {ticker}: {e}")

if __name__ == "__main__":
    check_kalshi()
