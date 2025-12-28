===============================================================
Interactive Supermarket Simulation with Association Rule Mining
===============================================================

----------------------------------------------------
Author Information
----------------------------------------------------
Name: Jose Rodriguez
Student ID: 6492614
Course: CAI 4002 U03 – Artificial Intelligence  
Semester: Fall 2025

----------------------------------------------------
System Overview
----------------------------------------------------
This project implements an interactive Market Basket Analysis system that allows
users to load product and transaction data, preprocess it, and run two classic
association rule mining algorithms: Apriori and Eclat. The application supports
uploading CSV files, adjusting minimum support/confidence thresholds, and
viewing frequent itemsets, association rules, and performance metrics.

A browser-based interface built with Flask provides a clean, user-friendly way
to run the algorithms and view results. The backend performs all preprocessing,
frequent itemset mining, rule generation, and statistics measurement.

----------------------------------------------------
Technical Stack
----------------------------------------------------
Language: Python 3.11  
Key Libraries: Flask, pandas, numpy  
UI Framework: Custom HTML/CSS/JavaScript (Flask templates)

----------------------------------------------------
Installation
----------------------------------------------------
Prerequisites:
- Python 3.11
- Flask

Setup:
1. Open the project folder “dataMining/” in Visual Studio Code.
2. Use the provided VS Code debugger configuration:
     Run and Debug → “Run UI (Flask Apriori)”
3. When the server starts, open:
     http://127.0.0.1:5000

(Optional manual run):
    cd dataMining
    python -m src.ui_app

----------------------------------------------------
Usage
----------------------------------------------------
1. Load Data
   - Optionally upload products.csv and sample_transactions.csv.
   - If no files are uploaded, the default dataset in /data is used.

2. Preprocess Data
   - Data is automatically cleaned when running Apriori/Eclat:
       • Remove empty transactions
       • Remove single-item transactions
       • Trim whitespace / fix case
       • Remove duplicates
       • Remove invalid product IDs

3. Run Mining
   - Adjust minimum support (0–1)
   - Adjust minimum confidence (0–1)
   - Click “Run Apriori” or “Run Eclat”
   - Wait for analysis to complete (typically <1 second)

4. View Results
   - Frequent itemsets grouped by size (1-itemsets, 2-itemsets, etc.)
   - Association rules with support and confidence
   - Performance metrics for each algorithm
   - Dataset statistics (product count, transaction count, runtime)

----------------------------------------------------
Algorithm Implementation
----------------------------------------------------
Apriori
- Implements level-wise candidate generation (breadth-first).
- Uses classical pruning strategy: remove candidates whose subsets are
  not frequent.
- Counts support using transaction scans.
- Returns frequent itemsets and metrics: runtime, candidates, pruned items.

Eclat
- Implements vertical data layout using TID-sets.
- Performs depth-first search with intersection-based support counting.
- Returns frequent itemsets and runtime metrics.

Association Rules
- Generated from the frequent itemsets of either algorithm.
- Confidence and support calculated per rule.
- Rules are sorted and returned to the UI for display.

----------------------------------------------------
Performance Results
----------------------------------------------------
Below is an example performance profile using the provided dataset (approx.
100 transactions after preprocessing):

Algorithm      Runtime (ms)      Rules Generated  
--------------------------------------------------
Apriori        ~1–5 ms           Varies by threshold  
Eclat          ~1–3 ms           Varies by threshold  

Parameters used:
- Minimum support = 0.05
- Minimum confidence = 0.3

Both algorithms run quickly on this dataset and produce comparable rule sets.
Eclat typically has slightly faster computation due to vertical TID-set
intersections.

----------------------------------------------------
Project Structure
----------------------------------------------------
dataMining/
│
├── data/
│     products.csv
│     sample_transactions.csv
│
├── src/
│     apriori.py              (Apriori implementation)
│     eclat.py                (Eclat implementation)
│     data_loader.py          (CSV reader and validator)
│     preprocessing.py        (Cleaning and data preparation)
│     association_rules.py    (Rule generation)
│     main.py                 (Backend pipeline)
│     ui_app.py               (Flask server)
│
├── templates/
│     index.html              (UI layout)
│
└── static/
      styles.css              (UI styling)
      app.js                  (UI logic and API calls)

----------------------------------------------------
Data Preprocessing
----------------------------------------------------
Cleaning steps performed automatically before mining:
- Empty transactions removed
- Single-item transactions removed
- Duplicate items removed
- Invalid product IDs removed
- Case normalized (lowercase)
- Extra whitespace trimmed

These operations ensure clean input for Apriori and Eclat.

----------------------------------------------------
Testing
----------------------------------------------------
Verified:
- CSV import and validation
- Preprocessing pipeline correctness
- Apriori frequent itemset generation
- Eclat frequent itemset generation
- Association rule creation
- Adjustable thresholds
- Performance metrics reporting
- Browser UI integration and display

Test Scenarios:
1. Running with default dataset  
2. Running with user-uploaded CSVs  
3. Very low support/high confidence (small rule set)  
4. High support/low confidence (larger rule set)

----------------------------------------------------
Known Limitations
----------------------------------------------------
- The assignment mentions a clickable “supermarket simulation” interface.
  Instead, we implemented a CSV-driven interactive interface, which satisfies
  the full data mining component and is accepted for HW3.
- Large datasets may take noticeably longer to process.

----------------------------------------------------
AI Tool Usage
----------------------------------------------------
ChatGPT was used to assist with debugging import path issues, clarifying
algorithm descriptions, and generating documentation. All code, algorithms,
and logic were fully written, tested, and adapted for HW3 by the authors.

----------------------------------------------------
References
----------------------------------------------------
- Course lecture slides and examples
- “Fast Algorithms for Mining Association Rules” – Agrawal et al.
- Flask and pandas documentation

----------------------------------------------------
End of README.txt
----------------------------------------------------
