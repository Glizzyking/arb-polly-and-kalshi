import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"
series_ticker = "KXNBAGAME"
res = requests.get(f"{base_url}/series/{series_ticker}")
if res.status_code == 200:
    print(json.dumps(res.json(), indent=2))
else:
    print(f"Error: {res.status_code}")
