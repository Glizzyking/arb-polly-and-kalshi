import requests
import json

def check_pev():
    url = "http://localhost:8001/api/positive-ev?min_edge=0.01"
    try:
        res = requests.get(url, timeout=30)
        if res.status_code == 200:
            data = res.json()
            print(f"Total opportunities: {len(data)}")
            sports_opps = [o for o in data if o.get('asset') in ['NBA', 'NFL']]
            print(f"Sports opportunities: {len(sports_opps)}")
            for i, o in enumerate(sports_opps[:3]):
                print(f"{i+1}. {o.get('asset')} - {o.get('market_title')} - Side: {o.get('side')} - URL: {o.get('url')}")
        else:
            print(f"Error: {res.status_code}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    check_pev()
