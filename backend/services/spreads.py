from typing import Dict, List, Any
import datetime
import logging
import json
from tracker.api_clients import KalshiClient, PolymarketClient
from tracker.market_generator import MarketURLGenerator
from tracker.config import CRYPTO_CONFIGS
from services.price_fetcher import price_fetcher

logger = logging.getLogger(__name__)

class SpreadsService:
    """
    Service to detect and calculate profitable spreads between Kalshi and Polymarket.
    """
    
    def __init__(self):
        self.kalshi = KalshiClient()
        self.poly = PolymarketClient()
        self.generator = MarketURLGenerator()

    def get_all_profitable_spreads(self) -> List[Dict[str, Any]]:
        """
        Scan all monitored assets for profitable arbitrage spreads.
        Matches equivalent markets (same asset, same strike, same close time).
        """
        all_spreads = []
        
        for asset, config in CRYPTO_CONFIGS.items():
            try:
                now = datetime.datetime.now()
                # Use same Smart Rollover logic as aggregator
                offset = 1 if now.minute >= 55 else 0
                
                market_info = self.generator.get_market_pair(config, self.kalshi, hours_offset=offset)
                
                kalshi_ticker = market_info["kalshi"]["ticker"]
                poly_slug = market_info["polymarket"]["slug"]
                
                # 2. Fetch market data
                kalshi_event = self.kalshi.get_event(market_info["kalshi"]["event_ticker"])
                poly_prices = self.poly.get_market_prices(poly_slug)
                
                if not kalshi_event or not poly_prices:
                    continue

                # Get Polymarket's "Price to Beat" (the reference strike for Up/Down)
                price_result = price_fetcher.get_price_to_beat(asset, poly_slug)
                poly_strike = price_result.price if price_result else None
                
                if poly_strike is None:
                    continue

                kalshi_markets = kalshi_event.get("markets") or []
                poly_up = poly_prices["outcomes"].get("Up", poly_prices["outcomes"].get("Yes", 0))
                poly_down = poly_prices["outcomes"].get("Down", poly_prices["outcomes"].get("No", 0))
                
                if poly_up == 0 or poly_down == 0:
                    logger.warning(f"[{asset}] Poly prices are ZERO, skipping.")
                    continue

                for km in kalshi_markets:
                    strike = km.get("floor_strike")
                    if strike is None: continue
                    
                    k_yes_raw = km.get("yes_ask", 100)
                    k_no_raw = km.get("no_ask", 100)
                    
                    # Calculate gap for this strike
                    gap = abs(poly_strike - strike)
                    
                    # Check if within gap range for this asset
                    if config.min_gap <= gap <= config.max_gap:
                        # YES/DOWN leg (when strike <= poly_strike)
                        if strike <= poly_strike:
                            cost = k_yes_raw / 100 + poly_down
                            # Price Guard: Must have a valid price (not 0.00 and not 1.00/no sellers)
                            if 0 < k_yes_raw < 100:
                                is_profitable = cost < 1.00
                                logger.info(f"   {'✅' if is_profitable else '📊'} [{asset}] [YES/DOWN] strike={strike} gap={gap:.2f} cost={cost:.3f} {'PROFITABLE' if is_profitable else 'THEORETICAL'}")
                                all_spreads.append({
                                    "asset": asset,
                                    "strike": strike,
                                    "kalshi_strike": strike,
                                    "poly_strike": poly_strike,
                                    "type": f"Arb: Kalshi YES ({strike}) / Poly NO ({poly_strike})",
                                    "profit_pct": (1.00 - cost) * 100,
                                    "kalshi_price": k_yes_raw,
                                    "poly_price": poly_down * 100,
                                    "kalshi_url": self.generator.generate_kalshi_url(config, km["ticker"]),
                                    "poly_url": market_info["polymarket"]["url"],
                                    "is_ladder": False,
                                    "gap": poly_strike - strike,
                                    "is_profitable": is_profitable,
                                    "expiry": km.get("close_time") or kalshi_event.get("event", {}).get("close_time", ""),
                                    "max_volume": km.get("volume", 0),
                                    "open_interest": km.get("open_interest", 0)
                                })
                        
                        # NO/UP leg (when strike >= poly_strike)
                        if strike >= poly_strike:
                            cost = k_no_raw / 100 + poly_up
                            # Price Guard: Must have a valid price (not 0.00 and not 1.00/no sellers)
                            if 0 < k_no_raw < 100:
                                is_profitable = cost < 1.00
                                logger.info(f"   {'✅' if is_profitable else '📊'} [{asset}] [NO/UP] strike={strike} gap={gap:.2f} cost={cost:.3f} {'PROFITABLE' if is_profitable else 'THEORETICAL'}")
                                all_spreads.append({
                                    "asset": asset,
                                    "strike": strike,
                                    "kalshi_strike": strike,
                                    "poly_strike": poly_strike,
                                    "type": f"Arb: Kalshi NO ({strike}) / Poly YES ({poly_strike})",
                                    "profit_pct": (1.00 - cost) * 100,
                                    "kalshi_price": k_no_raw,
                                    "poly_price": poly_up * 100,
                                    "kalshi_url": self.generator.generate_kalshi_url(config, km["ticker"]),
                                    "poly_url": market_info["polymarket"]["url"],
                                    "is_ladder": False,
                                    "gap": strike - poly_strike,
                                    "is_profitable": is_profitable,
                                    "expiry": km.get("close_time") or kalshi_event.get("event", {}).get("close_time", ""),
                                    "max_volume": km.get("volume", 0),
                                    "open_interest": km.get("open_interest", 0)
                                })

            except Exception as e:
                logger.error(f"Error calculating spreads for {asset}: {e}")
                
        # Sort by profit % descending
        return sorted(all_spreads, key=lambda x: x["profit_pct"], reverse=True)

# Singleton instance
spreads_service = SpreadsService()
