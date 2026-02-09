import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"
res = requests.get(f"{base_url}/markets", params={'status': 'open', 'limit': 20})
if res.status_code == 200:
    markets = res.json().get('markets', [])
    for m in markets:
        print(f"--- Market: {m.get('ticker')} ---")
        for key in ['series_ticker', 'event_ticker', 'ticker', 'event_slug', 'series_slug']:
            print(f"  {key}: {m.get(key)}")
else:
    print(f"Error: {res.status_code}")
