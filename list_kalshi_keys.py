import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"
res = requests.get(f"{base_url}/markets", params={'status': 'open', 'limit': 1})
if res.status_code == 200:
    m = res.json().get('markets', [])[0]
    print("--- Market Keys ---")
    print(sorted(m.keys()))
    
    event_ticker = m.get('event_ticker')
    if event_ticker:
        eres = requests.get(f"{base_url}/events/{event_ticker}")
        if eres.status_code == 200:
            e = eres.json().get('event', {})
            print("\n--- Event Keys ---")
            print(sorted(e.keys()))
else:
    print(f"Error: {res.status_code}")
