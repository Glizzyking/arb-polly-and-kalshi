
import unittest
import sys
import os

# Mocking GLOBAL_SETTINGS if not found
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tracker.kelly_service import KellyService

class TestKelly(unittest.TestCase):
    def test_kelly_basic(self):
        # b = 0.25 (Pays 1.25 for 1.00 investment), p = 0.90
        # f = (0.9 * 0.25 - 0.1) / 0.25 = (0.225 - 0.1) / 0.25 = 0.125 / 0.25 = 0.5
        # Capped at 0.25 for safety in our code
        res = KellyService.calculate_kelly(0.25, 0.90)
        self.assertEqual(res["kelly_fraction"], 0.25) # Capped
        
    def test_kelly_no_payout(self):
        # b = 0 (No profit), p = 0.5
        res = KellyService.calculate_kelly(0.0, 0.5)
        self.assertEqual(res["kelly_fraction"], 0)
        
    def test_kelly_zero_win(self):
        # b = 1.0, p = 0.0
        res = KellyService.calculate_kelly(1.0, 0.0)
        self.assertEqual(res["kelly_fraction"], 0)

if __name__ == '__main__':
    unittest.main()
