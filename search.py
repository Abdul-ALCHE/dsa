"""Compare linear search vs dictionary lookup on transaction IDs."""
import json, timeit, random

with open("data/transactions.json", encoding="utf-8") as f:
    transactions = json.load(f)
by_id = {t["id"]: t for t in transactions}          # build hash index once

def linear_search(records, target_id):
    for record in records:                           # O(n): may scan every record
        if record["id"] == target_id:
            return record
    return None

def dict_lookup(index, target_id):
    return index.get(target_id)                      # O(1) average: hash -> bucket

def benchmark(n, repeats=10_000):
    subset = transactions[:n]
    index = {t["id"]: t for t in subset}
    # 20+ target IDs spread across the range, incl. a missing ID (worst case)
    targets = [t["id"] for t in random.sample(subset, min(20, n))] + [10**9]
    lin = timeit.timeit(lambda: [linear_search(subset, i) for i in targets], number=repeats)
    dct = timeit.timeit(lambda: [dict_lookup(index, i) for i in targets], number=repeats)
    lookups = repeats * len(targets)
    print(f"n={n:>5} | linear: {lin/lookups*1e6:8.3f} µs/lookup | "
          f"dict: {dct/lookups*1e6:8.3f} µs/lookup | speedup x{lin/dct:,.0f}")

if __name__ == "__main__":
    random.seed(42)                                  # reproducible results
    for n in (20, 100, 500, 1000, len(transactions)):
        benchmark(n)