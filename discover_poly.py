import requests
import json
from tracker.api_clients import PolymarketClient
from tracker.config import CRYPTO_CONFIGS

def discover():
    client = PolymarketClient()
    
    print("Searching for ALL active Polymarket events with q=Bitcoin...")
    url = f"{client.gamma_url}/events"
    params = {"limit": 100, "active": "true", "q": "Bitcoin"}
    try:
        resp = requests.get(url, params=params)
        if resp.status_code == 200:
            events = resp.json()
            for e in events:
                if e.get("active"):
                    print(f" - {e['slug']} (Title: {e['title']})")
    except Exception as ex:
        print(f"Error searching: {ex}")

if __name__ == "__main__":
    discover()
