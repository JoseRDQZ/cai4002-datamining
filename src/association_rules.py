from itertools import combinations

def generate_association_rules(L, n_transactions, min_confidence=0.5):
    """
    L: dict from aprioriResult.L mapping k -> {itemset: count}
    n_transactions: int
    min_confidence: float in (0,1)
    returns: list of tuples (antecedent(frozenset), consequent(frozenset), support(float), confidence(float))
    """
    rules = []
    support_map = {}
    for k, d in L.items():
        for itemset, cnt in d.items():
            support_map[itemset] = cnt

    for itemset, cnt_itemset in support_map.items():
        if len(itemset) < 2:
            continue
        support = cnt_itemset / n_transactions
        items = list(itemset)
        for r in range(1, len(items)):
            for antecedent in combinations(items, r):
                antecedent = frozenset(antecedent)
                consequent = itemset - antecedent
                if antecedent in support_map:
                    conf = cnt_itemset / support_map[antecedent]
                    if conf >= min_confidence:
                        rules.append((antecedent, consequent, support, conf))
    rules.sort(key=lambda x: (x[3], x[2]), reverse=True)
    return rules
