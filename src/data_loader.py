import csv
from pathlib import Path

def load_products(file_path):
    products = {}
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"products file not found: {file_path}")
    with open(p, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        headers = next(reader, None)
        for row in reader:
            if not row or len(row) < 2:
                continue
            product_id = row[0].strip()
            product_name = row[1].strip()
            products[product_id] = product_name
    return products


def load_transactions(file_path):
    """
    Returns: list of sets, each set is product_ids in a transaction
    Expects CSV with at least two columns: transaction_id, product_id
    """
    transactions = []
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"transactions file not found: {file_path}")
    with open(p, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        next(reader, None)  # skip header
        current_tid = None
        current_set = set()
        for row in reader:
            if not row or len(row) < 2:
                continue
            tid = row[0].strip()
            pid = row[1].strip()
            if current_tid is None:
                current_tid = tid
            if tid != current_tid:
                transactions.append(current_set)
                current_set = set()
                current_tid = tid
            current_set.add(pid)
        if current_set:
            transactions.append(current_set)
    return transactions
