import sys
import os
import json

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tracker.api_clients import PolymarketClient

def test_clob_integration():
    client = PolymarketClient()
    
    # Test with a known active asset slug
    slug = "bitcoin-up-or-down-february-7-1pm-et" # Current hour for the user
    print(f"Testing Polymarket CLOB for slug: {slug}")
    
    prices = client.get_market_prices(slug)
    
    if not prices:
        print("❌ Failed to fetch prices. Market might not be open yet or slug is incorrect.")
        return

    print(f"✅ Polymarket Data for {slug}:")
    print(f"   Total Volume: ${prices['total_volume']:.2f}")
    print(f"   Total Liquidity: ${prices['liquidity']:.2f}")
    print(f"   CLOB Active: {prices.get('clob_active')}")
    
    for outcome, data in prices['outcomes'].items():
        print(f"\n   Outcome: {outcome}")
        if isinstance(data, dict):
            print(f"     Exact Bid: ${data.get('bid')}")
            print(f"     Exact Ask: ${data.get('ask')}")
            print(f"     Bid Depth: {data.get('bid_count')} units")
            print(f"     Ask Depth: {data.get('ask_count')} units")
        else:
            print(f"     Price (Fallback): ${data}")

if __name__ == "__main__":
    test_clob_integration()
