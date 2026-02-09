
import datetime
from unittest.mock import MagicMock, patch, PropertyMock
import sys
import os

# Adjust path to import backend modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'backend')))

from services.spreads import SpreadsService

def test_rollover_logic():
    print("Testing Spreads Rollover Logic...")
    
    # Mock dependencies
    service = SpreadsService()
    service.generator = MagicMock()
    service.kalshi = MagicMock()
    service.poly = MagicMock()
    
    # Scenario 1: Minute 30 (offset should be 1)
    print("\nScenario 1: Time is XX:30 (Should use Offset 1)")
    with patch('services.spreads.datetime') as mock_date_module:
        # Create a mock datetime object
        mock_now = MagicMock()
        mock_now.minute = 30
        mock_date_module.datetime.now.return_value = mock_now
        
        service.get_all_profitable_spreads()
        
        # Verify call args
        args_list = service.generator.get_market_pair.call_args_list
        if args_list:
            call_kwargs = args_list[0].kwargs
            offset = call_kwargs.get('hours_offset')
            print(f"  -> Called with hours_offset={offset}")
            if offset == 1:
                print("  ✅ PASS")
            else:
                print(f"  ❌ FAIL: Expected 1, got {offset}")
        else:
             print("  ❌ FAIL: get_market_pair not called (Config issue?)")

    # Reset mock
    service.generator.reset_mock()

    # Scenario 2: Minute 56 (offset should be 2)
    print("\nScenario 2: Time is XX:56 (Should use Offset 2)")
    with patch('services.spreads.datetime') as mock_date_module:
        mock_now = MagicMock()
        mock_now.minute = 56
        mock_date_module.datetime.now.return_value = mock_now
        
        service.get_all_profitable_spreads()
        
        # Verify call args
        args_list = service.generator.get_market_pair.call_args_list
        if args_list:
            call_kwargs = args_list[0].kwargs
            offset = call_kwargs.get('hours_offset')
            print(f"  -> Called with hours_offset={offset}")
            if offset == 2:
                print("  ✅ PASS")
            else:
                print(f"  ❌ FAIL: Expected 2, got {offset}")
        else:
             print("  ❌ FAIL: get_market_pair not called")

if __name__ == "__main__":
    test_rollover_logic()
