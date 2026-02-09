
import logging
from backend.services.systematic_filter import SystematicFilterService

# Mock service to test internal helper
class MockFilter(SystematicFilterService):
    def __init__(self):
        self.logger = logging.getLogger("MockFilter")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_extraction():
    # Examples from Kalshi Multi-Game discovery logs
    test_cases = [
        "Donovan Mitchell: 2+ threes",
        "New York wins by over 4.5 Points",
        "Minnesota wins by over 1.5 Points",
        "Alperen Sengun: 20+",
        "San Antonio wins by over 10.5 Points",
        "Over 211.5 points scored", # Totals usually don't have team implication directly unless match is known
        "Jalen Brunson: 3+",
        "Chiefs vs Ravens", # Standard format
        "Lakers @ Warriors"
    ]
    
    sf = MockFilter()
    
    logger.info("Testing Team Extraction Logic:")
    for text in test_cases:
        team = sf._extract_team(text)
        logger.info(f"Input: '{text}' -> Extracted: '{team}'")

if __name__ == "__main__":
    test_extraction()
