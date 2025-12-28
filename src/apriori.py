from collections import defaultdict
from itertools import combinations
import time

class AprioriResult:
    def __init__(self, L, n_transactions, metrics):
        self.L = L  # dict: k -> {frozenset: count}
        self.n_transactions = n_transactions
        self.metrics = metrics  # dict with timing, counts, pruning info

def _get_frequent_1_itemsets(transactions, min_support_count):
    counts = defaultdict(int)
    for t in transactions:
        for item in t:
            counts[frozenset([item])] += 1
    return {itemset: count for itemset, count in counts.items() if count >= min_support_count}

def _generate_candidates(prev_freq_itemsets, k):
    prev_items = list(prev_freq_itemsets.keys())
    candidates = set()
    n = len(prev_items)
    for i in range(n):
        for j in range(i+1, n):
            union = prev_items[i].union(prev_items[j])
            if len(union) == k:
                candidates.add(frozenset(union))
    return candidates

def _count_support(transactions, candidates):
    counts = defaultdict(int)
    for t in transactions:
        tset = set(t)
        for c in candidates:
            if c.issubset(tset):
                counts[c] += 1
    return counts

def apriori(transactions, min_support=0.05):
    """
    transactions: list of sets (product ids)
    min_support: fraction between 0 and 1
    returns: AprioriResult containing L (frequent itemsets), n_transactions, and metrics
    Metrics include:
      - elapsed_ms
      - level_itemsets: dict level->num_itemsets
      - total_candidates_generated
      - total_pruned_candidates
    """
    t0 = time.time()
    n_transactions = len(transactions)
    L = {}
    metrics = {
        "level_itemsets": {},
        "total_candidates_generated": 0,
        "total_pruned_candidates": 0,
    }
    if n_transactions == 0:
        metrics["elapsed_ms"] = 0.0
        return AprioriResult(L, n_transactions, metrics)

    min_support_count = max(1, int(min_support * n_transactions))

    # L1
    L1 = _get_frequent_1_itemsets(transactions, min_support_count)
    L[1] = L1
    metrics["level_itemsets"][1] = len(L1)

    k = 2
    prev_L = L1
    while prev_L:
        candidates = _generate_candidates(prev_L, k)
        metrics["total_candidates_generated"] += len(candidates)
        if not candidates:
            break
        counts = _count_support(transactions, candidates)
        # prune candidates that do not meet min_support_count
        Lk = {c: cnt for c, cnt in counts.items() if cnt >= min_support_count}
        pruned = len(candidates) - len(Lk)
        metrics["total_pruned_candidates"] += pruned
        if not Lk:
            break
        L[k] = Lk
        metrics["level_itemsets"][k] = len(Lk)
        prev_L = Lk
        k += 1

    elapsed_ms = (time.time() - t0) * 1000.0
    metrics["elapsed_ms"] = elapsed_ms
    return AprioriResult(L, n_transactions, metrics)

def flatten_itemsets(L):
    """Flatten dict of levels to list of (itemset, count)"""
    items = []
    for k in sorted(L.keys()):
        for it, cnt in L[k].items():
            items.append((it, cnt))
    return items
