import requests
import json

def test_url(url, ticker):
    print(f"\nTesting {url} for {ticker}...")
    try:
        res = requests.get(f"{url}/markets", params={"series_ticker": ticker, "limit": 1}, timeout=10)
        print(f"Status: {res.status_code}")
        if res.status_code == 200:
            markets = res.json().get('markets', [])
            print(f"Found {len(markets)} markets.")
            if markets:
                print(f"Sample: {json.dumps(markets[0]['ticker'], indent=2)}")
        else:
            print(f"Error: {res.text[:100]}")
    except Exception as e:
        print(f"Exception: {e}")

# Bases to try
bases = [
    "https://api.elections.kalshi.com/trade-api/v2",
    "https://trading-api.kalshi.com/v2",
    "https://trade-api.kalshi.com/v2",
    "https://api.kalshi.com/trade-api/v2"
]

# Tickers to try
tickers = ["KXBTCD", "KXNBA", "NBA", "KXNFL", "NFL"]

for base in bases:
    for ticker in tickers:
        test_url(base, ticker)
