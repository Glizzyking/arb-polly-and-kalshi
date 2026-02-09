import sys
import os
import logging

# Add parent directory to path to allow imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.sports_stats import sports_stats_service
from services.systematic_filter import systematic_filter_service

# Set up logging to see the outputs
logging.basicConfig(level=logging.INFO)

def test_prop_parsing():
    print("\n--- [1] Testing Prop Parsing ---")
    test_cases = [
        "DeMar DeRozan: 25+",
        "Donovan Mitchell: 2+",
        "Luka Doncic: 30+ points",
        "LeBron James: 8+ assists",
        "Joel Embiid: 10+ rebounds",
        "Stephen Curry: 5+ three-pointers"
    ]
    
    for tc in test_cases:
        parsed = systematic_filter_service._parse_prop_line(tc)
        print(f"Text: '{tc}' -> Parsed: {parsed}")

def test_stats_fetching():
    print("\n--- [2] Testing Stats Fetching ---")
    player = "Donovan Mitchell"
    stat = "points"
    line = 25.0
    
    print(f"Fetching recent {stat} for {player}...")
    history = sports_stats_service.get_player_recent_stats("NBA", player, stat)
    
    if history:
        print(f"History: {history}")
        hit_info = sports_stats_service.get_hit_rate(history, line)
        print(f"Hit Rate for {line}+: {hit_info['text']} ({hit_info['hit_rate']*100:.1f}%)")
    else:
        print(f"❌ Could not fetch history for {player}. (This is expected in sandbox if common IDs don't match or API is blocked, but checking anyway)")

def test_ev_analysis():
    print("\n--- [3] Testing EV Analysis with Props ---")
    # Simulate a live market
    asset = "NBA"
    strike = 25.0
    price = 40.0 # 40 cents (implies 40% probability)
    title = "Donovan Mitchell: 25+"
    
    analysis = systematic_filter_service.analyze_market_ev(
        asset, strike, price, 'yes', sport="NBA", title=title
    )
    
    if 'error' not in analysis:
        print(f"Asset: {analysis['asset']} | Market: {analysis['market_title']}")
        print(f"Market Prob: {analysis['implied_prob']*100:.1f}%")
        print(f"Predicted Prob: {analysis['predicted_prob']*100:.1f}%")
        print(f"Edge: {analysis['edge']*100:.1f}%")
        print(f"Hit Rate Text: {analysis['metadata'].get('hit_rate_text')}")
        print(f"Recommendation: {analysis['recommendation']}")
    else:
        print(f"Analysis failed: {analysis['error']}")

if __name__ == "__main__":
    test_prop_parsing()
    test_stats_fetching()
    test_ev_analysis()
