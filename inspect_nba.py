import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"
res = requests.get(f"{base_url}/markets", params={'series_ticker': 'KXNBAGAME', 'status': 'open'})
if res.status_code == 200:
    markets = res.json().get('markets', [])
    if markets:
        print(json.dumps(markets[0], indent=2))
        event_ticker = markets[0].get('event_ticker')
        if event_ticker:
            eres = requests.get(f"{base_url}/events/{event_ticker}")
            if eres.status_code == 200:
                print("\n--- EVENT ---")
                print(json.dumps(eres.json().get('event', {}), indent=2))
    else:
        print("No KXNBAGAME markets found")
else:
    print(f"Error: {res.status_code}")
