import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"
event_ticker = "KXMVESPORTSMULTIGAMEEXTENDED-S2026C7A433DB34D"
res = requests.get(f"{base_url}/events/{event_ticker}")
if res.status_code == 200:
    print(json.dumps(res.json(), indent=2))
else:
    print(f"Error: {res.status_code}")
