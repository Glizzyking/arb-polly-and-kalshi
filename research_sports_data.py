import requests
import json

BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"

def research_sports():
    print("Fetching active Kalshi markets to find sports props...")
    res = requests.get(f"{BASE_URL}/markets", params={'status': 'open', 'limit': 100})
    if res.status_code == 200:
        markets = res.json().get('markets', [])
        found = 0
        for m in markets:
            title = m.get('title', '')
            ticker = m.get('ticker', '')
            if any(s in ticker for s in ['XNFL', 'XNBA', 'XMLB']) or any(s in title.upper() for s in ['NBA', 'NFL', 'WARRIORS', 'LAKERS', 'DEMAR']):
                print(f"Ticker: {ticker}")
                print(f"Title: {title}")
                print(f"Subtitle: {m.get('subtitle')}")
                print(f"Floor Strike: {m.get('floor_strike')}")
                print(f"Cap Strike: {m.get('cap_strike')}")
                print("-" * 30)
                found += 1
        if found == 0:
            print("No active sports markets found in the first 100 results.")
    else:
        print(f"Error: {res.status_code}")

if __name__ == "__main__":
    research_sports()
