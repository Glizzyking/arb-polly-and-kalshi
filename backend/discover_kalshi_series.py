import requests
import json

BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"

def discover():
    print(f"Discovering all active events on {BASE_URL}...")
    url = f"{BASE_URL}/events"
    params = {'status': 'open', 'limit': 100}
    try:
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            events = res.json().get('events', [])
            print(f"Found {len(events)} active events.")
            series_found = set()
            for e in events:
                series = e.get('series_ticker')
                title = e.get('title')
                series_found.add(f"{series}: {title}")
            
            print("\nSeries tickers found:")
            for s in sorted(list(series_found)):
                print(f"  {s}")
        else:
            print(f"Error: {res.status_code} - {res.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    discover()
