import logging
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
from services.historical_ev import historical_ev_service
from services.external_signals import external_signals_service
from services.sports_stats import sports_stats_service

logger = logging.getLogger(__name__)

class SystematicFilterService:
    """
    The orchestrator agent that filters and identifies +EV opportunities
    by combining multiple data sources.
    """
    
    def __init__(self):
        self.min_edge = 0.02
        self.confidence_threshold = 0.3

    def calculate_ev(self, prob: float, payout: float, loss: float = 1.0) -> float:
        """
        Expected Value = (Probability * Payout) - ((1 - Probability) * Loss)
        """
        return (prob * payout) - ((1 - prob) * loss)

    def _extract_team(self, text: str) -> Optional[str]:
        """Extract a team name or abbreviation from market text"""
        if not text:
            return None
        text = text.upper()
        # Common NBA/NFL Abbreviations
        teams = ['GSW', 'LAL', 'BOS', 'NYK', 'PHI', 'KC', 'LV', 'SF', 'DAL', 'MIA', 'MIL', 'PHX', 'LAC', 'DEN']
        for team in teams:
            if team in text:
                return team
                
        # Full names (common ones)
        # Full names and City mappings
        name_map = {
            # NBA
            'WARRIORS': 'GSW', 'LAKERS': 'LAL', 'CELTICS': 'BOS', 'KNICKS': 'NYK', 
            '76ERS': 'PHI', 'SIXERS': 'PHI', 'CHIEFS': 'KC', 'RAIDERS': 'LV', 
            '49ERS': 'SF', 'COWBOYS': 'DAL', 'HEAT': 'MIA', 'BUCKS': 'MIL',
            'SUNS': 'PHX', 'CLIPPERS': 'LAC', 'NUGGETS': 'DEN', 'WIZARDS': 'WAS',
            'MAGIC': 'ORL', 'HAWKS': 'ATL', 'HORNETS': 'CHA', 'BULLS': 'CHI',
            'CAVALIERS': 'CLE', 'PISTONS': 'DET', 'PACERS': 'IND', 'NETS': 'BKN',
            'RAPTORS': 'TOR', 'TIMBERWOLVES': 'MIN', 'PELICANS': 'NOP', 
            'THUNDER': 'OKC', 'TRAIL BLAZERS': 'POR', 'KINGS': 'SAC', 'SPURS': 'SAS',
            'JAZZ': 'UTA', 'GRIZZLIES': 'MEM', 'ROCKETS': 'HOU', 'MAVERICKS': 'DAL',

            # NFL
            'EAGLES': 'PHI', 'GIANTS': 'NYG', 'COMMANDERS': 'WAS', 'BEARS': 'CHI',
            'PACKERS': 'GB', 'LIONS': 'DET', 'VIKINGS': 'MIN', 'FALCONS': 'ATL',
            'PANTHERS': 'CAR', 'SAINTS': 'NO', 'BUCCANEERS': 'TB', 'RAMS': 'LAR',
            'SEAHAWKS': 'SEA', 'CARDINALS': 'ARI', 'STEELEERS': 'PIT', 'BROWNS': 'CLE',
            'RAVENS': 'BAL', 'BENGALS': 'CIN', 'TITANS': 'TEN', 'COLTS': 'IND',
            'TEXANS': 'HOU', 'JAGUARS': 'JAX', 'BRONCOS': 'DEN', 'CHARGERS': 'LAC',
            'BILLS': 'BUF', 'DOLPHINS': 'MIA', 'PATRIOTS': 'NE', 'JETS': 'NYJ',

            # Cities (Careful with ambiguous ones logic handles via order or specific mapping)
            'NEW YORK': 'NYK', # Default to Knicks for now, context dependent usually
            'SAN ANTONIO': 'SAS',
            'MINNESOTA': 'MIN',
            'CLEVELAND': 'CLE',
            'DENVER': 'DEN',
            'MEMPHIS': 'MEM',
            'SACRAMENTO': 'SAC',
            'OKLAHOMA CITY': 'OKC',
            'HOUSTON': 'HOU',
            'BOSTON': 'BOS',
            'PHILADELPHIA': 'PHI',
            'DETROIT': 'DET',
            'CHARLOTTE': 'CHA',
            'CHICAGO': 'CHI',
            'ATLANTA': 'ATL',
            'MIAMI': 'MIA',
            'ORLANDO': 'ORL',
            'WASHINGTON': 'WAS',
            'TORONTO': 'TOR',
            'MILWAUKEE': 'MIL',
            'INDIANA': 'IND',
            'BROOKLYN': 'BKN',
            'PORTLAND': 'POR',
            'UTAH': 'UTA',
            'NEW ORLEANS': 'NOP',
            'DALLAS': 'DAL',
            'PHOENIX': 'PHX',
            'LOS ANGELES C': 'LAC',
            'LOS ANGELES L': 'LAL',
            'GOLDEN STATE': 'GSW',
        }
        for name, abbr in name_map.items():
            if name in text:
                return abbr
                
        # Player-to-Team Heuristic (Top stars only for now to catch big props)
        player_map = {
            # NBA Stars
            'DONOVAN MITCHELL': 'CLE',
            'JALEN BRUNSON': 'NYK',
            'ALPEREN SENGUN': 'HOU',
            'VICTOR WEMBANYAMA': 'SAS',
            'GIANNIS': 'MIL',
            'LUKA': 'DAL',
            'SHAI': 'OKC',
            'TATUM': 'BOS',
            'JOKIC': 'DEN',
            'LEBRON': 'LAL',
            'CURRY': 'GSW',
            'DURANT': 'PHX',
            'ZION WILLIAMSON': 'NOP',
            'ANTHONY EDWARDS': 'MIN',
            'DEMAR DEROZAN': 'SAC',
            'ZACH LAVINE': 'CHI',
            'RUDY GOBERT': 'MIN',
            'PASCAL SIAKAM': 'IND',
            'DERRICK WHITE': 'BOS',
            'PAYTON PRITCHARD': 'BOS',
            'BAM ADEBAYO': 'MIA',
            'NORMAN POWELL': 'LAC',
            'DOMANTAS SABONIS': 'SAC',
            'JULIUS RANDLE': 'MIN',
            'TREY MURPHY III': 'NOP',
            'RUSSELL WESTBROOK': 'DEN',
            'KAWHI LEONARD': 'LAC',
            'DERIK QUEEN': 'MD', # Maryland Terrapins (CBB)
            
            # NFL Stars (Example additions)
            'PATRICK MAHOMES': 'KC',
            'LAMAR JACKSON': 'BAL',
            'JUSTIN JEFFERSON': 'MIN',
        }
        for player, abbr in player_map.items():
            if player in text:
                return abbr

        return None

    def _parse_prop_line(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Extract player, stat type, and target line from text.
        Example: "DeMar DeRozan: 25+" -> {"player": "DeMar DeRozan", "stat": "points", "line": 25.0}
        """
        if not text:
            return None
        
        # Pattern 1: {Player}: {Value}+
        match = re.search(r"([^:]+):\s*(\d+(?:\.\d+)?)\+", text)
        if match:
            player = match.group(1).strip()
            line = float(match.group(2))
            
            # Infer stat type from context if not in title
            stat = "points" # Default
            if "assist" in text.lower(): stat = "assists"
            elif "rebound" in text.lower(): stat = "rebounds"
            elif "three" in text.lower(): stat = "3-pointers"
            
            return {"player": player, "line": line, "stat": stat}
            
        return None

    def analyze_market_ev(self, asset: str, strike: float, market_price: float, 
                          side: str = 'yes', sport: Optional[str] = None,
                          title: Optional[str] = None, subtitle: Optional[str] = None,
                          url: Optional[str] = None, strike_label: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze the EV for a single market side.
        """
        game_metadata = {}
        
        # Determine team context for sports
        team_context = asset
        if sport:
            extracted = self._extract_team(title or "") or self._extract_team(subtitle or "")
            if extracted:
                team_context = extracted
                logger.info(f"[Sports Debug] Extracted team '{team_context}' from '{title or subtitle}'")
            else:
                logger.warning(f"[Sports Debug] FAILED to extract team from '{title or subtitle}'")

        # 1. Market Implied Probability
        # If price is 40¢, implied prob for YES is 40%, for NO is 60%
        market_price_safe = max(1, min(99, market_price))
        if side == 'yes':
            market_prob = market_price / 100
            payout = (100 - market_price_safe) / market_price_safe
        else:
            market_prob = (100 - market_price) / 100
            payout = market_price_safe / (100 - market_price_safe)

        # 2. Historical Signal (from Kalshi outcomes)
        hist_prob = None
        bucket_size = 10 if asset == 'XRP' else 100
        bucket = int(strike // bucket_size) * bucket_size
        asset_stats = historical_ev_service.hit_rate_cache.get(asset, {})
        stats = asset_stats.get(bucket)
        
        if stats and stats['total'] >= 5:
            hist_prob = stats['hit_rate'] if side == 'yes' else (1 - stats['hit_rate'])

        # 3. External Signal (from ESPN scores/win_probs)
        external_prob = None
        if sport:
            # Check if this is a player prop
            prop_data = self._parse_prop_line(title or "") or self._parse_prop_line(subtitle or "")
            if prop_data:
                player = prop_data['player']
                line = prop_data['line']
                stat = prop_data['stat']
                
                # Fetch historical stats for this player
                history = sports_stats_service.get_player_recent_stats(sport, player, stat)
                if history:
                    hit_info = sports_stats_service.get_hit_rate(history, line)
                    external_prob = hit_info['hit_rate'] if side == 'yes' else (1 - hit_info['hit_rate'])
                    game_metadata['historical_stat'] = f"{player} {stat} {line}+"
                    game_metadata['hit_rate_text'] = hit_info['text']
                    game_metadata['hit_count'] = hit_info['hits']
                    game_metadata['sample_size'] = hit_info['total']
                    logger.info(f"[Prop Discovery] {player} {stat} hit {hit_info['text']} times for line {line}")
            
            # Fallback to game win probability if not a prop
            if external_prob is None:
                ext_data = external_signals_service.get_game_prob(sport, team_context)
                ext_prob = ext_data.get('win_prob')
                game_metadata.update({
                    'status': ext_data.get('status'),
                    'clock': ext_data.get('clock'),
                    'period': ext_data.get('period'),
                    'team': team_context
                })
                if ext_prob is not None:
                    external_prob = ext_prob if side == 'yes' else (1 - ext_prob)

        # 4. Composite Probability Calculation (Weighting)
        probabilities = []
        source_weights = []
        
        if hist_prob is not None:
            probabilities.append(hist_prob)
            source_weights.append(0.5) # Weight history 50%
            
        if external_prob is not None:
            probabilities.append(external_prob)
            source_weights.append(0.5) # Weight external signals 50%

        # Final predicted probability (weighted average of signals)
        if not probabilities:
            # Fallback to market if no signals
            return {"error": "No historical or external data found"}

        predicted_prob = sum(p * w for p, w in zip(probabilities, source_weights)) / sum(source_weights)
        
        # Calculate EV based on our predicted probability vs market payout
        gain = payout
        ev = (predicted_prob * gain) - ((1 - predicted_prob) * 1.0)
        
        edge = predicted_prob - market_prob
        
        # Safety Check: Flag extreme edges which are usually data sync issues
        if edge > 0.4:
            game_metadata['safety_hint'] = "EXTREME_EDGE (Verify Live Data)"
        elif edge > 0.2:
            game_metadata['safety_hint'] = "HIGH_EDGE"

        return {
            "asset": asset,
            "strike": strike,
            "strike_label": strike_label,
            "side": side,
            "market_price": market_price,
            "implied_prob": market_prob,
            "predicted_prob": predicted_prob,
            "ev": ev,
            "edge": edge,
            "signals": {
                "historical": hist_prob,
                "external": external_prob
            },
            "metadata": game_metadata,
            "market_title": title or subtitle,
            "url": url,
            "recommendation": "BUY" if edge >= self.min_edge else "HOLD"
        }

    def get_all_opportunities(self, live_markets: Dict[str, List[Dict]], min_edge: float = 0.01) -> List[Dict]:
        """Combine all signals to find the best opportunities across all markets"""
        all_opps = []
        edge_threshold = min_edge if min_edge is not None else self.min_edge
        
        for asset, markets in live_markets.items():
            logger.info(f"[Filter Debug] Processing {len(markets)} markets for asset {asset}")
            # Determine if it's a sport or crypto
            sport = None
            if asset in ['NFL', 'NBA', 'MLB']:
                sport = asset
            
            for m in markets:
                strike = float(m.get('floor_strike', 0) or 0)
                price = m.get('yes_ask')
                
                if not price or strike == 0:
                    continue
                
                # Check YES side
                yes_analysis = self.analyze_market_ev(
                    asset, strike, price, 'yes', sport, 
                    title=m.get('parent_event_title'), 
                    subtitle=m.get('subtitle'),
                    url=m.get('url'),
                    strike_label=m.get('strike_label')
                )
                if 'error' not in yes_analysis and yes_analysis['edge'] >= edge_threshold:
                    all_opps.append(yes_analysis)
                
                # Check NO side
                no_analysis = self.analyze_market_ev(
                    asset, strike, price, 'no', sport,
                    title=m.get('parent_event_title'),
                    subtitle=m.get('subtitle'),
                    url=m.get('url'),
                    strike_label=m.get('strike_label')
                )
                if 'error' not in no_analysis and no_analysis['edge'] >= edge_threshold:
                    all_opps.append(no_analysis)

                    
        return sorted(all_opps, key=lambda x: x['edge'], reverse=True)


# Singleton
systematic_filter_service = SystematicFilterService()
