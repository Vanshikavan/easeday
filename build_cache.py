import json
import os
from logic import coral_query, QUERIES, SOURCES_FOR

os.makedirs("cache", exist_ok=True)

cache = {}
for label, sql in QUERIES.items():
    print(f"Caching {label}...")
    try:
        rows = coral_query(sql)
        cache[label] = rows
        sources = " × ".join(SOURCES_FOR[label])
        print(f"  ✓ {len(rows)} rows  [{sources}]")
    except Exception as e:
        print(f"  ✗ failed: {e}")
        cache[label] = []

with open("cache/facts.json", "w") as f:
    json.dump(cache, f, indent=2, default=str)

print(f"\nDone. Wrote cache/facts.json ({len(cache)} labels).")