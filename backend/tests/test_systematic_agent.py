import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from services.systematic_filter import systematic_filter_service
from services.historical_ev import historical_ev_service

def test_ev_logic():
    print("Testing Systematic Filter EV Logic...")
    
    # Mock some historical data
    # Asset: BTC, Bucket: 60000, 80% hit rate
    historical_ev_service.hit_rate_cache = {
        'BTC': {
            60000: {'hits': 8, 'total': 10, 'hit_rate': 0.8}
        }
    }
    
    # Mock market: BTC above 60000 at 50 cents (50% implied)
    # Predicted Prob (80%) vs Market Prob (50%)
    # Edge = 30%
    result = systematic_filter_service.analyze_market_ev('BTC', 60000, 50, side='yes')
    
    print(f"Result for YES BTC 60000 @ 50c:")
    print(f"  Predicted Prob: {result['predicted_prob']:.2f}")
    print(f"  Exact Edge: {result['edge']}")
    print(f"  Edge: {result['edge']*100:.1f}%")
    print(f"  EV: {result['ev']:.2f}")
    print(f"  Recommendation: {result['recommendation']}")
    
    assert abs(result['edge'] - 0.3) < 1e-9
    assert result['recommendation'] == 'BUY'
    
    # Test NO side
    # If Market YES is 50c, then NO is also 50c
    # Predicted NO prob = 1 - 0.8 = 0.2
    # Predicted NO prob (20%) vs Market NO prob (50%)
    # Edge = -30%
    result_no = systematic_filter_service.analyze_market_ev('BTC', 60000, 50, side='no')
    print(f"\nResult for NO BTC 60000 @ 50c:")
    print(f"  Predicted Prob: {result_no['predicted_prob']:.2f}")
    print(f"  Exact Edge: {result_no['edge']}")
    print(f"  Edge: {result_no['edge']*100:.1f}%")
    print(f"  Recommendation: {result_no['recommendation']}")
    
    assert abs(result_no['edge'] - (-0.3)) < 1e-9
    assert result_no['recommendation'] == 'HOLD'

    print("\n✅ EV Logic Test Passed!")

if __name__ == "__main__":
    test_ev_logic()
