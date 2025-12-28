# main.py
# Apriori pipeline entry point for Part A

from pathlib import Path
import argparse
import time
from collections import Counter

# Relative imports within the src package
from .data_loader import load_products, load_transactions
from .apriori import apriori, flatten_itemsets
from .association_rules import generate_association_rules


def human_readable_itemset(itemset, products_map):
    """
    itemset: frozenset of product IDs (strings or ints)
    products_map: {product_id: product_name}
    Returns: list of product names sorted by ID.
    """
    return [products_map.get(i, str(i)) for i in sorted(list(itemset))]


def run_pipeline(data_dir, min_support=0.2, min_confidence=0.5, top_n_rules=20):
    """
    Main pipeline used by both CLI and UI.

    data_dir: path to folder containing products.csv and sample_transactions.csv
    min_support: minimum support as fraction (0..1)
    min_confidence: minimum confidence as fraction (0..1)
    top_n_rules: number of rules to display/return

    Returns dict:
    {
        "products": {id: name, ...},
        "transactions_count": int,
        "frequent_itemsets": {level: {frozenset(items): count, ...}, ...},
        "rules": [(antecedent, consequent, support, confidence), ...],
        "metrics": { ... }
    }
    """
    data_dir = Path(data_dir)
    products_path = data_dir / "products.csv"
    trans_path = data_dir / "sample_transactions.csv"

    products = load_products(products_path)
    transactions = load_transactions(trans_path)

    print(f"Loaded {len(products)} products and {len(transactions)} transactions")

    start_time = time.time()
    ar_result = apriori(transactions, min_support=min_support)
    elapsed = (time.time() - start_time) * 1000.0  # ms
    ar_result.metrics["elapsed_ms"] = elapsed

    flat = flatten_itemsets(ar_result.L)

    # Quick top-15 items by frequency (helper for analysis)
    print("\nTop 15 items by transaction count (ID : count):")
    counts = Counter()
    for txn in transactions:
        for it in set(txn):
            counts[it] += 1
    for item_id, cnt in counts.most_common(15):
        print(f"  {item_id} : {cnt}")

    print("\nFrequent itemsets:")
    for it, cnt in flat:
        support = cnt / ar_result.n_transactions if ar_result.n_transactions else 0
        names = human_readable_itemset(it, products)
        print(f"  {names}  count={cnt}  support={support:.3f}")

    print("\nMetrics:")
    for k, v in ar_result.metrics["level_itemsets"].items():
        print(f"  Level {k}: {v} frequent itemsets")
    print(f"  Total candidates generated: {ar_result.metrics['total_candidates_generated']}")
    print(f"  Total pruned candidates: {ar_result.metrics['total_pruned_candidates']}")
    print(f"  Elapsed (ms): {ar_result.metrics['elapsed_ms']:.1f}")

    rules = generate_association_rules(
        ar_result.L,
        ar_result.n_transactions,
        min_confidence=min_confidence,
    )

    print(f"\nTop association rules (min_confidence={min_confidence}):")
    if not rules:
        print("  (no rules meet the confidence threshold)")
    else:
        for a, c, s, conf in rules[:top_n_rules]:
            names_a = human_readable_itemset(a, products)
            names_c = human_readable_itemset(c, products)
            print(f"  {names_a} => {names_c} (support={s:.3f}, conf={conf:.3f})")

    # Return everything programmatically so UI can consume it
    return {
        "products": products,
        "transactions_count": len(transactions),
        "frequent_itemsets": ar_result.L,
        "rules": rules,
        "metrics": ar_result.metrics,
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Apriori Data Mining Pipeline")
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data",
        help="Directory containing products.csv and sample_transactions.csv",
    )
    parser.add_argument(
        "--min-support",
        type=float,
        default=0.05,
        help="Minimum support (0..1)",
    )
    parser.add_argument(
        "--min-confidence",
        type=float,
        default=0.5,
        help="Minimum confidence (0..1)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(
        data_dir=args.data_dir,
        min_support=args.min_support,
        min_confidence=args.min_confidence,
    )
