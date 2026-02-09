import requests
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import logging
import time
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"



class HistoricalEVService:
    """
    Service to fetch historical settlement data from Kalshi and calculate 
    expected value (EV) metrics for crypto price predictions.
    """
    
    def __init__(self, lookback_days: int = 30):
        self.lookback_days = lookback_days
        self.series_map = {
            'BTC': 'KXBTCD',
            'ETH': 'KXETHD',
            'SOL': 'KXSOLD',
            'XRP': 'KXXRPD',
            'NFL': 'KXNFL',
            'NBA': 'KXNBA'
        }
        # Cache for hit rates: {asset: {strike_bucket: {total, hits, hit_rate}}}
        self.hit_rate_cache = {}
        self.last_cache_update = None

    def _fetch_events(self, status: str = 'open', limit: int = 50, with_nested_markets: bool = True) -> List[Dict[str, Any]]:
        """Fetch active events (for sports discovery)"""
        url = f"{BASE_URL}/events"
        params = {
            'status': status,
            'limit': limit,
            'with_nested_markets': 'true' if with_nested_markets else 'false'
        }
        
        try:
            response = requests.get(url, params=params, timeout=15)
            if response.status_code == 200:
                data = response.json()
                return data.get('events', [])
            else:
                logger.error(f"Error fetching events: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Request error for events: {e}")
            return []

    def _fetch_markets(self, series_ticker: str, status: str = 'settled', limit: int = 200) -> List[Dict[str, Any]]:
        """Fetch markets for a specific series and status with retry logic for rate limits"""
        all_markets = []
        cursor = None
        
        # Pull up to 3 pages to get enough historical context
        for page in range(3):
            url = f"{BASE_URL}/markets"
            params = {
                'series_ticker': series_ticker,
                'limit': limit,
                'status': status
            }
            if cursor:
                params['cursor'] = cursor
                
            retry_count = 0
            max_retries = 3
            
            while retry_count < max_retries:
                try:
                    response = requests.get(url, params=params, timeout=15)
                    if response.status_code == 200:
                        data = response.json()
                        markets = data.get('markets', [])
                        all_markets.extend(markets)
                        cursor = data.get('cursor')
                        break # Success
                    elif response.status_code == 429:
                        wait_time = (retry_count + 1) * 5
                        logger.warning(f"Rate limited (429) for {series_ticker}. Waiting {wait_time}s...")
                        time.sleep(wait_time)
                        retry_count += 1
                    else:
                        logger.error(f"Error fetching {series_ticker} markets: {response.status_code}")
                        break
                except Exception as e:
                    logger.error(f"Request error for {series_ticker}: {e}")
                    break
            
            if not cursor or retry_count >= max_retries:
                break
                
        return all_markets

    def update_hit_rates(self):
        """Update the hit rate cache for all supported assets"""
        logger.info("Updating historical hit rates for all assets...")
        new_cache = {}
        
        for asset, series_ticker in self.series_map.items():
            markets = self._fetch_markets(series_ticker, status='settled')
            
            # Filter to "above X" style markets (unbounded cap strike)
            above_markets = [m for m in markets if m.get('cap_strike') is None]
            
            # Group by appropriate buckets:
            # Crypto: $100 (BTC/ETH/SOL), $10 (XRP)
            # Sports: 1.0 (Spread/Total)
            if asset in ['NFL', 'NBA']:
                bucket_size = 1.0
            else:
                bucket_size = 10 if asset == 'XRP' else 100

            buckets = defaultdict(lambda: {'total': 0, 'hits': 0})
            
            for m in above_markets:
                floor_strike = m.get('floor_strike')
                result = m.get('result')
                
                if floor_strike is None or result is None:
                    continue
                
                bucket = int(floor_strike // bucket_size) * bucket_size
                buckets[bucket]['total'] += 1
                if result == 'yes':
                    buckets[bucket]['hits'] += 1
            
            # Calculate hit rates
            asset_stats = {}
            for bucket, stats in buckets.items():
                total = stats['total']
                hits = stats['hits']
                asset_stats[bucket] = {
                    'total': total,
                    'hits': hits,
                    'hit_rate': hits / total if total > 0 else 0
                }
            
            new_cache[asset] = asset_stats
            
        self.hit_rate_cache = new_cache
        self.last_cache_update = datetime.now()
        logger.info(f"Hit rates updated for {len(new_cache)} assets")

    def get_opportunities(self, live_markets: Dict[str, List[Dict[str, Any]]], min_edge: float = 0.02) -> List[Dict[str, Any]]:
        """
        Compare live markets with historical hit rates to find +EV opportunities.
        live_markets format: {asset: [market_data]}
        """
        # Ensure cache is initialized
        if not self.hit_rate_cache:
            self.update_hit_rates()
            
        opportunities = []
        
        for asset, markets in live_markets.items():
            asset_hit_rates = self.hit_rate_cache.get(asset, {})
            bucket_size = 10 if asset == 'XRP' else 100
            
            for m in markets:
                # Only analyze "above X" style markets
                if m.get('cap_strike') is not None:
                    continue
                    
                floor_strike = m.get('floor_strike')
                if floor_strike is None:
                    continue
                    
                # Find matching historical bucket
                bucket = int(floor_strike // bucket_size) * bucket_size
                stats = asset_hit_rates.get(bucket)
                
                if stats and stats['total'] >= 5: # Require some minimum history
                    hist_rate = stats['hit_rate']
                    
                    # Implied probability from current price (yes_ask or mid price)
                    # We use yes_ask for conservative edge calculation (buying YES)
                    yes_ask = m.get('yes_ask')
                    if yes_ask is not None:
                        implied_prob = yes_ask / 100
                        edge = hist_rate - implied_prob
                        
                        if edge >= min_edge:
                            opportunities.append({
                                'asset': asset,
                                'strike': floor_strike,
                                'subtitle': m.get('subtitle', f"Above ${floor_strike}"),
                                'ticker': m.get('ticker'),
                                'market_price': yes_ask,
                                'historical_rate': hist_rate,
                                'edge': edge,
                                'total_samples': stats['total']
                            })
                            
        # Sort by edge descending
        return sorted(opportunities, key=lambda x: x['edge'], reverse=True)

# Singleton
historical_ev_service = HistoricalEVService()
