import requests
import json

ticker = "kxnbagame-26feb04clelac"
url = f"https://api.elections.kalshi.com/trade-api/v2/markets/{ticker}"
res = requests.get(url)
if res.status_code == 200:
    print(json.dumps(res.json(), indent=2))
else:
    print(f"Error: {res.status_code}")
