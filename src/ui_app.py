# ui_app.py
# Flask backend for the Apriori UI

from flask import Flask, render_template, request, jsonify
from pathlib import Path
import os

# Import run_pipeline from main.py inside the same package (src)
from .main import run_pipeline

# ---------------------------------------------------------
# Paths and Flask app setup
# ---------------------------------------------------------
# src/ui_app.py  -> parents[1] = dataMining/
BASE_DIR = Path(__file__).resolve().parents[1]

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),   # dataMining/templates
    static_folder=str(BASE_DIR / "static"),        # dataMining/static
)

DATA_DIR = str(BASE_DIR / "data")                  # dataMining/data


# ---------------------------------------------------------
# Helper: serialize frequent itemsets for JSON output
# ---------------------------------------------------------
def serialize_itemsets(levels_dict):
    """
    Convert internal {level: {frozenset(items): count}} structure
    into JSON-serializable format.
    """
    out = {}
    for level, items in levels_dict.items():
        out[str(level)] = [
            {
                "items": sorted(list(itemset)),
                "count": count,
            }
            for itemset, count in items.items()
        ]
    return out


# ---------------------------------------------------------
# Routes
# ---------------------------------------------------------
@app.route("/")
def index():
    """Serve the main UI page."""
    return render_template("index.html")


@app.route("/api/upload", methods=["POST"])
def api_upload():
    """
    Accept 'products' and/or 'transactions' CSV files and
    save them into data/ as products.csv and sample_transactions.csv.
    """
    Path(DATA_DIR).mkdir(parents=True, exist_ok=True)
    saved = {}

    if "products" in request.files:
        f = request.files["products"]
        f.save(Path(DATA_DIR) / "products.csv")
        saved["products"] = "products.csv"

    if "transactions" in request.files:
        f = request.files["transactions"]
        f.save(Path(DATA_DIR) / "sample_transactions.csv")
        saved["transactions"] = "sample_transactions.csv"

    if not saved:
        return jsonify({"error": "No files uploaded"}), 400

    return jsonify({"saved": saved})


@app.route("/api/run", methods=["POST"])
def api_run():
    """
    Run Apriori with parameters from JSON body:
    {
        "min_support": float,
        "min_confidence": float
    }
    """
    body = request.get_json(force=True) or {}
    min_support = float(body.get("min_support", 0.05))
    min_confidence = float(body.get("min_confidence", 0.5))

    # Call Part A pipeline
    results = run_pipeline(
        DATA_DIR,
        min_support=min_support,
        min_confidence=min_confidence,
    )

    # Frequent itemsets -> JSON friendly
    itemsets_json = serialize_itemsets(results.get("frequent_itemsets", {}))

    # Rules -> JSON friendly
    rules_json = []
    for ante, cons, supp, conf in results.get("rules", []):
        rules_json.append({
            "antecedent": sorted(list(ante)),
            "consequent": sorted(list(cons)),
            "support": supp,
            "confidence": conf,
        })

    response = {
        "products_count": len(results.get("products", {})),
        "transactions_count": results.get("transactions_count", 0),
        "frequent_itemsets": itemsets_json,
        "rules": rules_json,
        "metrics": results.get("metrics", {}),
    }
    return jsonify(response)


# ---------------------------------------------------------
# Entry point
# ---------------------------------------------------------
if __name__ == "__main__":
    # Run with:
    #   python -m src.ui_app
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=True)
