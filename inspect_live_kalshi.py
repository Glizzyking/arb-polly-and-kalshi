import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"
res = requests.get(f"{base_url}/markets", params={'status': 'open', 'limit': 10})
if res.status_code == 200:
    markets = res.json().get('markets', [])
    if markets:
        # Print the first market to see all fields
        print(json.dumps(markets[0], indent=2))
    else:
        print("No open markets found")
else:
    print(f"Error: {res.status_code}")
