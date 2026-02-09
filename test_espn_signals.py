import logging
import json
from services.external_signals import external_signals_service

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_espn_fetch():
    logger.info("Testing ESPN Signal Fetching...")
    
    for sport in ['NFL', 'NBA']:
        logger.info(f"\n--- Testing {sport} ---")
        probs = external_signals_service.fetch_probs(sport)
        logger.info(f"Fetched {len(probs)} games for {sport}")
        
        if probs:
            # Show first game as example
            first_game_id = list(probs.keys())[0]
            game = probs[first_game_id]
            logger.info(f"Example Game: {game['name']} ({game['status']})")
            logger.info(f"Teams: {game['away_team']} @ {game['home_team']}")
            logger.info(f"Win Prob: {game['win_prob']}")
            
            # Test get_game_prob with one of the teams
            team = game['home_team']
            team_prob = external_signals_service.get_game_prob(sport, team)
            logger.info(f"get_game_prob for {team}: {team_prob}")

if __name__ == "__main__":
    test_espn_fetch()
