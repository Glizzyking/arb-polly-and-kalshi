import sys
import os
import json

# Add current dir to path
sys.path.append(os.getcwd())

from services.historical_ev import historical_ev_service

print("Updating hit rates...")
historical_ev_service.update_hit_rates()

print("\nHit Rate Cache Summary:")
for asset, stats in historical_ev_service.hit_rate_cache.items():
    print(f"\n{asset}: {len(stats)} buckets")
    if stats:
        # Show a few sample buckets
        samples = list(stats.items())[:5]
        for bucket, data in samples:
            print(f"  Bucket {bucket}: {data['hits']}/{data['total']} ({data['hit_rate']:.2%})")

print(f"\nLast Update: {historical_ev_service.last_cache_update}")
