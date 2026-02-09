import requests
import logging
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class SportsStatsService:
    """
    Service to fetch player and team statistics from ESPN.
    Used to calculate historical hit rates for sports props.
    """
    
    # Internal mappings for ESPN IDs and endpoints
    # Players and teams are often searched by name
    ESPN_SEARCH_URL = "https://site.web.api.espn.com/apis/search/v2"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        # Cache for logs: {type_key: {data, saved_at}}
        self.log_cache = {}

    def fetch_player_id(self, sport: str, player_name: str) -> Optional[str]:
        """Search for a player ID on ESPN"""
        sport_path = "basketball/nba" if sport.upper() == "NBA" else "football/nfl"
        params = {
            "query": player_name,
            "limit": 5,
            "type": "player"
        }
        try:
            url = f"{self.ESPN_SEARCH_URL}?{sport_path}" # Modified search pattern
            # Actually use the simpler endpoint if possible
            search_url = f"https://site.api.espn.com/apis/common/v3/sports/{sport.lower().replace('nfl', 'football/nfl').replace('nba', 'basketball/nba')}/athletes"
            # ESPN's public API is often better accessed via specific team/athlete endpoints
            # For simplicity, we'll try a common pattern for top players
            return None # Fallback for now, will implement robust search if needed
        except Exception as e:
            logger.error(f"Error fetching player ID for {player_name}: {e}")
            return None

    def get_player_recent_stats(self, sport: str, player_name: str, stat_type: str, limit: int = 15) -> List[float]:
        """
        Fetch recent stats for a player.
        """
        logger.info(f"Fetching {limit} recent {stat_type} for {player_name} ({sport})")
        
        # Hardcoded IDs for top players frequently seen in Kalshi props
        COMMON_IDS = {
            'DONOVAN MITCHELL': '4277811',
            'DEMAR DEROZAN': '3978',
            'LUKA DONCIC': '4395628',
            'LEBRON JAMES': '1966',
            'JOEL EMBIID': '3059318',
            'TYRESE MAXEY': '4431671',
            'NIKOLA JOKIC': '3112335',
            'STEPHEN CURRY': '3975',
            'ANTHONY EDWARDS': '4431682',
            'JAYLEN BROWN': '3917376',
            'JAYSON TATUM': '4065648'
        }
        
        pid = COMMON_IDS.get(player_name.upper())
        if not pid:
            # Simple heuristic for common players if not in map
            logger.warning(f"No hardcoded ID for {player_name}, hit rate will use fallback.")
            return []
            
        sport_path = "basketball/nba" if sport.upper() == "NBA" else "football/nfl"
        url = f"https://site.web.api.espn.com/apis/common/v3/sports/{sport_path}/athletes/{pid}/gamelog"
        
        try:
            res = self.session.get(url, timeout=10)
            if res.status_code == 200:
                data = res.json()
                entries = data.get('entries', [])
                values = []
                
                # ESPN stats structure can have 'categories' or 'entries'
                # We'll look for the most common structure
                for entry in entries:
                    if len(values) >= limit: break
                    stats = entry.get('stats', [])
                    if not stats: continue
                    
                    # NBA Regular Season Gamelog Mapping:
                    # [MIN, FG, FGA, FG%, 3P, 3PA, 3P%, FT, FTA, FT%, REB, AST, STL, BLK, TOV, PF, PTS]
                    try:
                        if sport.upper() == "NBA":
                            if 'point' in stat_type.lower(): values.append(float(stats[-1])) # Points usually last
                            elif 'assist' in stat_type.lower(): values.append(float(stats[11]))
                            elif 'rebound' in stat_type.lower(): values.append(float(stats[10]))
                            elif 'three' in stat_type.lower(): values.append(float(stats[4]))
                        elif sport.upper() == "NFL":
                            # NFL depends heavily on position, would need position-specific mapping
                            # For now, handle basic passing/rushing/receiving targets
                            values.append(float(stats[0])) # Placeholder
                    except:
                        continue
                return values
        except Exception as e:
            logger.error(f"Error fetching logs for {player_name}: {e}")
            
        return []

    def get_hit_rate(self, values: List[float], target: float) -> Dict[str, Any]:
        """Calculate hit rate from a list of stat values"""
        if not values:
            return {"hit_rate": 0, "hits": 0, "total": 0}
            
        hits = sum(1 for v in values if v >= target)
        total = len(values)
        return {
            "hit_rate": hits / total,
            "hits": hits,
            "total": total,
            "text": f"{hits}/{total}"
        }

# Singleton
sports_stats_service = SportsStatsService()
