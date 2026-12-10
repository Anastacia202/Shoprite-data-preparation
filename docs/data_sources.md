# Task 2: Data Sources

| # | Source | Format | File | What it holds | Typical issues |
|---|---|---|---|---|---|
| 1 | Till / POS checkout logs | CSV | `shoprite_pos_transactions.csv` | In-store sales lines: transaction ID, date, store, product, category, quantity, price, payment method, loyalty ID | Duplicates, missing price/quantity, mixed date formats, casing and whitespace, negative or extreme values |
| 2 | Online / delivery orders | JSON | `shoprite_online_orders.json` | Orders from the website/app with different field names (`order_id`, `qty`, `price`) | Different schema, duplicates, zero or negative prices, missing quantities |
| 3 | Xtra Savings loyalty records | XLSX | `shoprite_loyalty_customers.xlsx` | Customer ID, name, home store, tier, join date | Duplicate customers, missing tier, mixed date formats |
| 4 | Warehouse / DC inventory and dispatch | CSV | `shoprite_dc_dispatch.csv` | Dispatches from distribution centres to stores (units, date) | Missing units, mixed date formats |
| 5 | Regional store reference sheet | Python dictionary (`store_lookup`) | built in the preparation script | Store ID to standard store name and province | Source of truth used to repair inconsistent store names |

Generator: `src/generate_shoprite_data.py` produces 1,113 synthetic records (630 + 158 + 205 + 120) across CSV, JSON and XLSX. All data is fictional.
