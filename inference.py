"""
inference.py — Entry point for judges. Uses parallel processing for speed.

Usage:
    python inference.py --input data/public_test_set.json --output data/results/team_results.json
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

parser = argparse.ArgumentParser(description="BIS Standards Recommendation Engine")
parser.add_argument("--input",  required=True, help="Path to input JSON file")
parser.add_argument("--output", required=True, help="Path to output JSON file")
args = parser.parse_args()

sys.path.insert(0, str(Path(__file__).parent / "src"))
from generate import recommend

print(f"[+] Loading input from: {args.input}")
with open(args.input, "r", encoding="utf-8") as f:
    queries = json.load(f)

print(f"[+] Found {len(queries)} queries — running in parallel\n")

total_start = time.time()
results_map = {}

def process_query(item):
    qid   = item.get("id",    "")
    query = item.get("query", "")
    result = recommend(query)
    retrieved_ids = [s.get("standard_id", "") for s in result["retrieved_standards"]]
    expected = item.get("expected_standards", [])
    print(f"  ✓ {qid} | {len(retrieved_ids)} standards | {result['latency_seconds']}s")
    return qid, {
        "id":                  qid,
        "query":               query,
        "expected_standards":  expected,
        "retrieved_standards": retrieved_ids,
        "retrieved_details":   result["retrieved_standards"],
        "latency_seconds":     result["latency_seconds"],
    }

# Run up to 5 queries in parallel
with ThreadPoolExecutor(max_workers=5) as executor:
    futures = {executor.submit(process_query, item): item for item in queries}
    for future in as_completed(futures):
        qid, result = future.result()
        results_map[qid] = result

# Preserve original order
results = [results_map[item["id"]] for item in queries]

os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
with open(args.output, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

total_time  = round(time.time() - total_start, 2)
avg_latency = round(sum(r["latency_seconds"] for r in results) / len(results), 3)

print("\n" + "=" * 60)
print(f"✅ Done! Processed {len(results)} queries in {total_time}s")
print(f"   Avg latency per query : {avg_latency}s")
print(f"   Output saved to       : {args.output}")
print("=" * 60)