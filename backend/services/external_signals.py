import requests
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class ExternalSignalsService:
    """
    Fetches external signals (e.g., ESPN sports scores and win probabilities)
    to improve EV calculations for sports markets.
    """
    
    # Mapping of sports to ESPN API endpoints (unofficial)
    SPORT_ENDPOINTS = {
        'NFL': 'https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard',
        'NBA': 'https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard',
        'MLB': 'https://site.api.espn.com/apis/site/v2/sports/baseball/mlb/scoreboard'
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        # Cache for probabilities: {sport: {game_id: {home_win_prob, away_win_prob, status}}}
        self.prob_cache = {}
        self.last_update = {}
        
        self.curr_abbr_map = {
            'NY': 'NYK', 'GS': 'GSW', 'SA': 'SAS', 'NO': 'NOP', 'UT': 'UTA',
            'WSH': 'WAS', 'PHO': 'PHX'
        }

    def fetch_probs(self, sport: str) -> Dict[str, Any]:
        """Fetch live scores and win probabilities for a specific sport with TTL caching"""
        sport = sport.upper()
        
        # Check cache (1 minute TTL)
        now = datetime.now()
        last_upd = self.last_update.get(sport)
        if last_upd and (now - last_upd).total_seconds() < 60:
            return self.prob_cache.get(sport, {})

        url = self.SPORT_ENDPOINTS.get(sport)
        if not url:
            return {}

        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                events = data.get('events', [])
                
                game_data = {}
                for event in events:
                    game_id = event.get('id')
                    competitions = event.get('competitions', [{}])[0]
                    status = event.get('status', {}).get('type', {}).get('name')
                    
                    # Try to find win probability if available
                    # Note: ESPN provides this for live games and pre-game for some leagues
                    # Often found in predictors or situationals
                    situation = competitions.get('situation', {})
                    last_play = situation.get('lastPlay', {})
                    
                    # Enhanced status and game clock tracking
                    game_dt = event.get('status', {})
                    display_clock = game_dt.get('displayClock', '0:00')
                    period = game_dt.get('period', 0)
                    
                    raw_home = competitions.get('competitors', [{}])[0].get('team', {}).get('abbreviation')
                    raw_away = competitions.get('competitors', [{}, {}])[1].get('team', {}).get('abbreviation')
                    
                    prob_data = {
                        'name': event.get('name'),
                        'shortName': event.get('shortName'),
                        'status': status,
                        'clock': display_clock,
                        'period': period,
                        'home_team': self.curr_abbr_map.get(raw_home, raw_home),
                        'away_team': self.curr_abbr_map.get(raw_away, raw_away),
                        'win_prob': None 
                    }
                    
                    # 1. Direct Win Probability (Live)
                    if 'probability' in last_play:
                        raw_prob = last_play['probability']
                        if isinstance(raw_prob, dict):
                            prob_data['win_prob'] = raw_prob.get('homeWinPercentage')
                        else:
                            prob_data['win_prob'] = raw_prob
                    
                    # 2. Predictor (Pre-game/Live)
                    elif 'predictor' in competitions:
                        predictor = competitions.get('predictor', {})
                        home_prob = predictor.get('homeValue')
                        if home_prob:
                            prob_data['win_prob'] = home_prob / 100 if home_prob > 1 else home_prob
                    
                    # 3. Betting Odds (Fallthrough)
                    if prob_data['win_prob'] is None:
                        odds_list = competitions.get('odds', [])
                        if odds_list:
                            # Use the first odds provider (usually ESPNBET/Opening)
                            odds = odds_list[0]
                            away_odds = odds.get('awayTeamOdds', {}).get('favorite', False)
                            # Implied probabilities from moneyline would be better, but this is a start
                            # For now, if someone is a favorite, we can give them a slight edge

                    game_data[game_id] = prob_data
                
                self.prob_cache[sport] = game_data
                self.last_update[sport] = datetime.now()
                return game_data
            else:
                logger.error(f"Error fetching ESPN {sport} data: {response.status_code}")
        except Exception as e:
            logger.error(f"Request error for ESPN {sport}: {e}")
            
        return self.prob_cache.get(sport, {})

    def get_game_prob(self, sport: str, team_name: str) -> Dict[str, Any]:
        """Get the win probability and metadata for a specific team"""
        probs = self.fetch_probs(sport)
        for game_id, data in probs.items():
            if team_name.upper() in [data['home_team'].upper(), data['away_team'].upper()]:
                result = {
                    'win_prob': None,
                    'status': data['status'],
                    'clock': data['clock'],
                    'period': data['period']
                }
                if data['win_prob'] is not None:
                    if team_name.upper() == data['home_team'].upper():
                        result['win_prob'] = data['win_prob']
                    else:
                        result['win_prob'] = 1 - data['win_prob']
                return result
        return {'win_prob': None, 'status': None, 'clock': None, 'period': None}


# Singleton
external_signals_service = ExternalSignalsService()
