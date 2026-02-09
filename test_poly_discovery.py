import requests
import json

def test_polymarket_discovery():
    poly_url = "https://clob.polymarket.com/sampling-markets"
    try:
        res = requests.get(poly_url, timeout=10)
        print(f"Status: {res.status_code}")
        if res.status_code == 200:
            data = res.json()
            items = data.get('data', [])
            print(f"Fetched {len(items)} items")
            found = []
            for item in items:
                desc = item.get('description', '').upper()
                if 'NBA' in desc or 'NFL' in desc or 'WARRIORS' in desc or 'LAKERS' in desc or 'CHIEFS' in desc:
                    found.append(f"{item.get('condition_id')} - {item.get('description')}")
            
            print(f"Found {len(found)} sports matches:")
            for f in found[:20]:
                print(f"  {f}")
        else:
            print(f"Error: {res.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_polymarket_discovery()
