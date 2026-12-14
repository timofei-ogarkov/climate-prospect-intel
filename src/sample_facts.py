"""Print a reproducible random sample of facts for a manual spot check
(open each URL and confirm the claim).

    python src/sample_facts.py            # 10 facts, seed 42
    python src/sample_facts.py 10 7       # n, seed
"""
from __future__ import annotations

import random
import sys

from facts import load_sources

SKIP = {"hq", "size"}  # profile fields; the check is about climate facts


def sample(n: int = 10, seed: int = 42):
    rows = [r for r in load_sources() if r["field"] not in SKIP]
    return random.Random(seed).sample(rows, n)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42
    for r in sample(n, seed):
        print(f"{r['fact_id']} | {r['company']} | {r['field']} = {r['value']}\n"
              f"   claim: {r['claim']}\n   url:   {r['source_url']}\n")
