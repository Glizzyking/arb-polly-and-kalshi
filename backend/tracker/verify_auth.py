import sys
import os
import json
from dotenv import load_dotenv

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load .env
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

from tracker.api_clients import KalshiClient, PolymarketClient

def verify_auth():
    print("=" * 50)
    print("🔐 Authenticated API Client Verification")
    print("=" * 50)

    # 1. Kalshi Verification
    print("\n[1] Verifying Kalshi Authentication...")
    kalshi = KalshiClient()
    if kalshi.email and kalshi.password:
        success = kalshi.login()
        if success:
            print("✅ Kalshi: Login successful and session token saved.")
            # Test a private request (if any) or just verify token is set
            if kalshi.token:
                print(f"   Token: {kalshi.token[:20]}...")
        else:
            print("❌ Kalshi: Login failed. Check credentials in .env")
    else:
        print("⚠️  Kalshi: Credentials missing in .env. Skipping login test.")

    # 2. Polymarket Verification
    print("\n[2] Verifying Polymarket Authentication...")
    poly = PolymarketClient()
    if poly.api_key and poly.api_secret:
        print("✅ Polymarket: API keys found in .env.")
        # Test a request with auth headers
        # We'll try to fetch a known market and see if headers are generated
        slug = "bitcoin-up-or-down-february-7-3pm-et"
        print(f"   Testing authenticated request for: {slug}")
        prices = poly.get_market_prices(slug)
        if prices:
            print("✅ Polymarket: Request successful.")
            print(f"   Vol: ${prices['total_volume']:.2f} | Liq: ${prices['liquidity']:.2f}")
        else:
            print("❌ Polymarket: Request failed or market not found.")
    else:
        print("⚠️  Polymarket: API keys missing in .env. Skipping auth test.")

    print("\n" + "=" * 50)
    print("   Verification Complete")
    print("=" * 50)

if __name__ == "__main__":
    verify_auth()
