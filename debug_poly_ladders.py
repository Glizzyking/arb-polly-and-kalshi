from tracker.api_clients import PolymarketClient
import json

def debug_poly():
    client = PolymarketClient()
    
    slug = "bitcoin-above-on-february-6"
    print(f"\nChecking slug: {slug}")
    event = client.get_event_by_slug(slug)
    if event:
        print(f" ✅ Event Found: {event['title']} (ID: {event['id']})")
        # List ALL markets for this event
        markets = client.get_markets_by_event_slug(slug)
        print(f" Found {len(markets)} markets")
        for m in markets:
            print(f"  - {m['question']} (Slug: {m['slug']})")
    else:
        print(f" ❌ Slug {slug} NOT FOUND")
        # Try searching with q=February
        print("\nSearching with q=February...")
        resp = client.session.get(f"{client.gamma_url}/events", params={"q": "February", "active": "true"})
        if resp.status_code == 200:
            events = resp.json()
            for e in events:
                 print(f"  - {e['slug']} ({e['title']})")

if __name__ == "__main__":
    debug_poly()
