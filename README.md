# Shoprite Multi-Branch Retail: Python Data Preparation

Practical Project 1 (Demand 2 Data Analytics): Python Data Preparation and Data Sources.
A synthetic, Shoprite-style South African supermarket scenario (ZAR) where messy data from
tills, online orders, loyalty records and distribution centres is explored, cleaned,
combined, validated and exported.

## Business problem
Branches in Gauteng, the Western Cape, KwaZulu-Natal and the Eastern Cape produce data with
missing values, duplicates, inconsistent formats and invalid numbers. This harms stock
replenishment, reporting accuracy and customer trust. See `docs/business_problem_statement.md`.

## Repository structure
```
shoprite-data-preparation/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   │   ├── shoprite_pos_transactions.csv
│   │   ├── shoprite_online_orders.json
│   │   ├── shoprite_loyalty_customers.xlsx
│   │   └── shoprite_dc_dispatch.csv
│   └── cleaned/
│       └── shoprite_cleaned_sales.csv
├── notebooks/
│   └── shoprite_data_preparation.ipynb
├── src/
│   ├── generate_shoprite_data.py
│   └── shoprite_data_preparation.py
└── docs/
    ├── business_problem_statement.md
    ├── data_sources.md
    ├── kpi_dictionary.md
    ├── kpi_dictionary.csv
    ├── methodology_note.md
    ├── cleaning_log.csv
    ├── kpi_results.csv
    ├── summary_by_store.csv
    └── screenshots/          (add your execution evidence here)
```

## How to run
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/generate_shoprite_data.py     # creates data/raw/*
python src/shoprite_data_preparation.py  # creates data/cleaned/* and docs summaries
jupyter notebook notebooks/shoprite_data_preparation.ipynb   # same steps, with outputs
```

## What the pipeline does
1. **Explore:** head/tail, shape, info, describe, missing values, duplicates, invalid values.
2. **Clean:** remove duplicates, parse five date formats, standardise store/category/payment labels, impute missing prices (product median), drop rows with missing or invalid quantities.
3. **Transform:** map online orders to the POS schema, stack the sources, join loyalty data, create `Total_Sales = Quantity * Unit_Price`.
4. **Validate:** assertions on uniqueness, dates, positive values, store names and `Total_Sales`.
5. **Export:** `data/cleaned/shoprite_cleaned_sales.csv`.

## Results
| KPI | Value |
|---|---|
| Total Revenue | R96,717.92 |
| Total Transactions | 698 |
| Total Customers | 183 |
| Average Transaction Value | R138.56 |
| Units Sold | 2,141 |

Raw records: 1,113 across 4 sources. Cleaned sales rows: 698.

## Documentation
- `docs/data_sources.md`: the five data sources
- `docs/kpi_dictionary.md` / `.csv`: KPI definitions
- `docs/methodology_note.md`: methodology
- `docs/cleaning_log.csv`: what each cleaning step removed or fixed

## Note
All data is synthetic and fictional. Shoprite is used only as a realistic scenario.
