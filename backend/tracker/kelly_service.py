from typing import Dict, Any

class KellyService:
    @staticmethod
    def calculate_kelly(odds_multiplier: float, win_prob: float) -> Dict[str, Any]:
        """
        Calculate Kelly bet size.
        odds_multiplier (b): decimal odds - 1 (e.g. if you buy for 0.80 and it pays 1.00, b = (1.00/0.80) - 1 = 0.25)
        win_prob (p): probability of winning (0.0 to 1.0)
        """
        p = win_prob
        q = 1.0 - p
        b = odds_multiplier
        
        if b <= 0: return {"kelly_fraction": 0, "recommendation": "NO_BET"}
        
        # Kelly Criterion: f* = (bp - q) / b
        f_star = (b * p - q) / b
        
        # Cap at 25% of bankroll per trade for conservative management
        kelly_fraction = max(0, min(f_star, 0.25))
        
        # Round 
        kelly_fraction = round(kelly_fraction, 4)
        
        recommendation = "BET" if kelly_fraction > 0 else "NO_BET"
        
        return {
            "kelly_fraction": kelly_fraction,
            "f_star_raw": round(f_star, 4),
            "recommendation": recommendation
        }
