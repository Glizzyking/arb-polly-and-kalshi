import requests
import json

base_url = "https://api.elections.kalshi.com/trade-api/v2"
# event_ticker = "KXMVESPORTSMULTIGAMEEXTENDED-S2026C7A433DB34D"
# Let's try to find an NBA one if possible, or just look at the keys of any event
res = requests.get(f"{base_url}/markets", params={'status': 'open', 'limit': 50})
if res.status_code == 200:
    markets = res.json().get('markets', [])
    # Find a sports ticker
    sports_market = next((m for m in markets if 'NBA' in m.get('ticker', '').upper() or 'NFL' in m.get('ticker', '').upper()), None)
    if not sports_market:
        sports_market = markets[0] # Fallback
    
    event_ticker = sports_market.get('event_ticker')
    if event_ticker:
        event_res = requests.get(f"{base_url}/events/{event_ticker}")
        if event_res.status_code == 200:
            data = event_res.json()
            event = data.get('event', {})
            print(f"--- Event: {event_ticker} ---")
            for key in ['series_ticker', 'event_ticker', 'ticker', 'event_slug', 'series_slug', 'category', 'mutually_exclusive']:
                 print(f"  {key}: {event.get(key)}")
            
            # Also check the first market in the event for any HIDDEN URL or SLUG fields
            if data.get('markets'):
                m = data['markets'][0]
                print(f"\n--- First Market in Event: {m.get('ticker')} ---")
                for key in ['series_ticker', 'event_ticker', 'ticker', 'event_slug', 'series_slug', 'market_url']:
                    print(f"  {key}: {m.get(key)}")
        else:
            print(f"Event Error: {event_res.status_code}")
else:
    print(f"Market Error: {res.status_code}")
