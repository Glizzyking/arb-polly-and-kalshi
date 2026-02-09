#!/usr/bin/env python3
"""
ETH Historical Analysis Script - Proof of Concept
Pull historical ETH hourly settlement data from Kalshi and calculate +EV metrics.

Features:
- Fetch settled "above X" style ETH markets
- Filter by specific hours (e.g., 4pm EST)
- Calculate % move from market open to close
- Calculate historical hit rates for different strike distances
"""

import requests
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import json

BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"

# ================================
# API FUNCTIONS
# ================================

def fetch_eth_markets(status=None, limit=200, cursor=None):
    """Fetch ETH markets from Kalshi API"""
    url = f"{BASE_URL}/markets"
    params = {
        'series_ticker': 'KXETHD',
        'limit': limit,
    }
    if status:
        params['status'] = status
    if cursor:
        params['cursor'] = cursor
    
    try:
        response = requests.get(url, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            return data.get('markets', []), data.get('cursor')
        else:
            print(f"  ❌ Error {response.status_code}: {response.text[:200]}")
            return [], None
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return [], None

def fetch_all_settled_markets(max_pages=5):
    """Fetch multiple pages of settled ETH markets"""
    all_markets = []
    cursor = None
    
    for page in range(max_pages):
        print(f"  Fetching page {page + 1}...")
        markets, cursor = fetch_eth_markets(status='settled', limit=200, cursor=cursor)
        all_markets.extend(markets)
        
        if not cursor or not markets:
            break
    
    return all_markets

# ================================
# ANALYSIS FUNCTIONS
# ================================

def parse_market(market):
    """Extract key fields from a market object"""
    close_time = market.get('close_time', '')
    close_dt = None
    if close_time:
        try:
            close_dt = datetime.fromisoformat(close_time.replace('Z', '+00:00'))
        except:
            pass
    
    return {
        'ticker': market.get('ticker', ''),
        'subtitle': market.get('subtitle', ''),
        'status': market.get('status', ''),
        'result': market.get('result', ''),
        'close_time': close_time,
        'close_dt': close_dt,
        'floor_strike': market.get('floor_strike'),
        'cap_strike': market.get('cap_strike'),
        'yes_bid': market.get('yes_bid'),
        'yes_ask': market.get('yes_ask'),
        'settlement_value': market.get('settlement_value'),
        'open_interest': market.get('open_interest'),
    }

def filter_by_hour(markets, target_hour_utc):
    """
    Filter markets that close at a specific UTC hour.
    4pm EST = 21:00 UTC (during EST, not EDT)
    """
    filtered = []
    for m in markets:
        if m['close_dt'] and m['close_dt'].hour == target_hour_utc:
            filtered.append(m)
    return filtered

def is_above_market(market):
    """Check if this is an 'above X' style market (not a bracket)"""
    return market.get('cap_strike') is None

def calculate_distance_from_strike(market):
    """
    Calculate how far the settlement was from the strike.
    Returns a tuple: (strike, settlement, distance_dollars, distance_percent)
    
    Note: We don't have the "opening price" in the market data directly,
    but we can approximate using the floor_strike and result.
    """
    floor_strike = market.get('floor_strike')
    result = market.get('result')
    
    if floor_strike is None:
        return None
    
    # We can infer: if result='yes', settlement was >= floor_strike
    # If result='no', settlement was < floor_strike
    # But we don't have exact settlement price in the data
    
    return {
        'strike': floor_strike,
        'result': result,
        'hit': result == 'yes'
    }

def analyze_hit_rates_by_strike(markets):
    """
    Group markets by strike price and calculate hit rates.
    Returns a dict: {strike_bucket: {total, hits, hit_rate}}
    """
    # Group by $100 buckets
    buckets = defaultdict(lambda: {'total': 0, 'hits': 0})
    
    for m in markets:
        if not is_above_market(m):
            continue
            
        floor_strike = m.get('floor_strike')
        result = m.get('result')
        
        if floor_strike is None or result is None:
            continue
        
        # Round to nearest 100
        bucket = int(floor_strike // 100) * 100
        buckets[bucket]['total'] += 1
        if result == 'yes':
            buckets[bucket]['hits'] += 1
    
    # Calculate hit rates
    for bucket in buckets:
        total = buckets[bucket]['total']
        hits = buckets[bucket]['hits']
        buckets[bucket]['hit_rate'] = hits / total if total > 0 else 0
    
    return dict(sorted(buckets.items()))

def analyze_relative_strikes(markets):
    """
    Analyze hit rates based on relative distance from a reference price.
    Groups markets by how far the strike was from a "base" strike within the same hour.
    """
    # Group by close time (hour bucket)
    by_hour = defaultdict(list)
    for m in markets:
        if m['close_dt'] and is_above_market(m):
            hour_key = m['close_dt'].strftime('%Y-%m-%d %H:00')
            by_hour[hour_key].append(m)
    
    # For each hour, find the "middle" strike that hit and analyze distance
    relative_analysis = []
    for hour_key, hour_markets in by_hour.items():
        # Find which strikes hit
        hits = [m for m in hour_markets if m['result'] == 'yes']
        misses = [m for m in hour_markets if m['result'] == 'no']
        
        if hits and misses:
            # The settlement was somewhere between the highest "yes" and lowest "no"
            highest_hit = max(m['floor_strike'] for m in hits)
            lowest_miss = min(m['floor_strike'] for m in misses) if misses else None
            
            relative_analysis.append({
                'hour': hour_key,
                'highest_hit': highest_hit,
                'lowest_miss': lowest_miss,
                'implied_settlement': f"${highest_hit:.0f} - ${lowest_miss:.0f}" if lowest_miss else f">= ${highest_hit:.0f}",
                'num_strikes': len(hour_markets)
            })
    
    return relative_analysis

# ================================
# MAIN
# ================================

def main():
    print("=" * 70)
    print("ETH Historical Analysis - Kalshi +EV Calculator")
    print("=" * 70)
    
    # Fetch settled markets
    print("\n📊 Fetching settled ETH markets...")
    all_markets = fetch_all_settled_markets(max_pages=3)
    print(f"  Total fetched: {len(all_markets)}")
    
    # Parse all markets
    parsed = [parse_market(m) for m in all_markets]
    above_markets = [m for m in parsed if is_above_market(m)]
    print(f"  'Above X' markets: {len(above_markets)}")
    
    # Filter to 4pm EST (21:00 UTC during EST, 20:00 during EDT)
    # Let's check what hours we have in the data
    print("\n📊 Analyzing market close hours (UTC)...")
    hour_counts = defaultdict(int)
    for m in above_markets:
        if m['close_dt']:
            hour_counts[m['close_dt'].hour] += 1
    
    for hour in sorted(hour_counts.keys()):
        print(f"  {hour:02d}:00 UTC: {hour_counts[hour]} markets")
    
    # Let's pick the most common hour or 21:00 (4pm EST)
    target_hour = 21  # 4pm EST
    print(f"\n🕓 Filtering to {target_hour}:00 UTC (4pm EST)...")
    four_pm = filter_by_hour(above_markets, target_hour)
    print(f"  Found {len(four_pm)} markets at 4pm EST")
    
    # If no 4pm markets, use the most common hour
    if len(four_pm) == 0 and hour_counts:
        target_hour = max(hour_counts.keys(), key=lambda h: hour_counts[h])
        print(f"  No 4pm markets found, using {target_hour}:00 UTC instead...")
        four_pm = filter_by_hour(above_markets, target_hour)
        print(f"  Found {len(four_pm)} markets")
    
    # Show sample
    if four_pm:
        print(f"\n📋 Sample markets at {target_hour}:00 UTC:")
        print("-" * 70)
        for m in four_pm[:10]:
            result_emoji = "✅" if m['result'] == 'yes' else "❌"
            subtitle = m['subtitle'][:35] if m['subtitle'] else 'N/A'
            date = m['close_dt'].strftime('%Y-%m-%d') if m['close_dt'] else 'N/A'
            print(f"  {date} | {subtitle:<35} | {result_emoji} {m['result']}")
    
    # Calculate hit rates by strike bucket
    print("\n📊 Hit Rates by Strike Price ($100 buckets):")
    print("-" * 70)
    hit_rates = analyze_hit_rates_by_strike(above_markets)
    
    print(f"  {'Strike Range':<20} | {'Total':>6} | {'Hits':>6} | {'Hit Rate':>10}")
    print(f"  {'-'*20} | {'-'*6} | {'-'*6} | {'-'*10}")
    for bucket, stats in hit_rates.items():
        if stats['total'] >= 3:  # Only show buckets with enough data
            print(f"  ${bucket:,} - ${bucket+99:,}     | {stats['total']:>6} | {stats['hits']:>6} | {stats['hit_rate']*100:>9.1f}%")
    
    # Analyze relative strikes (implied settlement)
    print("\n📊 Implied Settlement by Hour (last 10):")
    print("-" * 70)
    relative = analyze_relative_strikes(above_markets)
    for r in relative[-10:]:
        print(f"  {r['hour']} | Settlement: {r['implied_settlement']:<25} | {r['num_strikes']} strikes")
    
    # Summary Stats
    print("\n" + "=" * 70)
    print("📈 SUMMARY - Historical Hit Rate Analysis")
    print("=" * 70)
    
    total_above = len([m for m in above_markets if m['result'] in ['yes', 'no']])
    total_hits = len([m for m in above_markets if m['result'] == 'yes'])
    
    if total_above > 0:
        print(f"  Total 'Above X' markets analyzed: {total_above}")
        print(f"  Total that hit YES: {total_hits} ({100*total_hits/total_above:.1f}%)")
        print(f"  Total that hit NO: {total_above - total_hits} ({100*(total_above-total_hits)/total_above:.1f}%)")
    
    print("\n💡 +EV INSIGHT:")
    print("  If Kalshi prices 'Above $X' at 50¢ but history shows 60% hit rate,")
    print("  that's a +10% edge on buying YES.")
    
    return parsed, above_markets, hit_rates

if __name__ == "__main__":
    parsed, above_markets, hit_rates = main()
