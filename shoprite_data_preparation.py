# %% [markdown]
# # Shoprite Multi-Branch Retail: Data Preparation (Practical Project 1)
# **Scenario:** Shoprite-style supermarket chain, South Africa (ZAR).
# **Goal:** explore, clean, transform and validate sales data from several sources,
# then export `data/cleaned/shoprite_cleaned_sales.csv`.
#
# > **Evidence tip:** after running every cell, take screenshots of the cells marked
# > `EVIDENCE` (head/tail, shape, info, missing values, duplicates, cleaned preview, KPI table).

# %% [markdown]
# ## 1. Setup: import libraries and define paths (relative, using `pathlib`)

# %%
import json
from pathlib import Path

import pandas as pd

# Works as a script and in Jupyter (where __file__ is not defined)
try:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
except NameError:
    PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()

RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
DOCS_DIR = PROJECT_ROOT / "docs"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)

# Python VARIABLES (thresholds used later for validation)
MAX_REASONABLE_QTY = 100        # a single till line above this is treated as an error
MAX_REASONABLE_PRICE = 1000.0   # ZAR per unit; above this is treated as an error
cleaning_log = {}               # dictionary that records what each step did

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)

# %% [markdown]
# ## 2. Custom functions (reusable helpers)

# %%
def parse_mixed_date(value):
    """Parse the several date formats found in the raw files.
    Uses if / elif / else to pick the correct format."""
    if pd.isna(value):
        return pd.NaT
    text = str(value).strip()
    if ":" in text:                                   # e.g. 03/25/2026 14:30 (US style + time)
        return pd.to_datetime(text, format="%m/%d/%Y %H:%M", errors="coerce")
    elif "/" in text and len(text.split("/")[0]) == 4:  # e.g. 2026/03/25
        return pd.to_datetime(text, format="%Y/%m/%d", errors="coerce")
    elif "/" in text:                                 # e.g. 25/03/2026 (South African style)
        return pd.to_datetime(text, format="%d/%m/%Y", errors="coerce")
    elif any(ch.isalpha() for ch in text):            # e.g. 25-Mar-2026
        return pd.to_datetime(text, format="%d-%b-%Y", errors="coerce")
    else:                                             # e.g. 2026-03-25
        return pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")


def standardise_payment(value):
    """Map messy payment labels to one clean label."""
    if pd.isna(value):
        return "Unknown"
    v = str(value).strip().lower()
    if "sassa" in v:
        return "SASSA Card"
    elif "card" in v:
        return "Card"
    elif "eft" in v or "e.f.t" in v:
        return "EFT"
    elif "cash" in v:
        return "Cash"
    elif "voucher" in v:
        return "Voucher"
    else:
        return "Other"


def quality_flag(missing_pct):
    """Conditional statement example: label a column's data quality."""
    if missing_pct == 0:
        return "Complete"
    elif missing_pct < 5:
        return "Minor gaps"
    else:
        return "Needs attention"


def missing_report(df):
    """Return a table of missing values per column with a quality flag."""
    rpt = pd.DataFrame({
        "Missing": df.isna().sum(),
        "Missing_%": (df.isna().mean() * 100).round(2),
    })
    rpt["Quality"] = rpt["Missing_%"].apply(quality_flag)
    return rpt

# %% [markdown]
# ## 3. EXPLORATION (10 marks)
# ### 3.1 Import raw files from the different sources and formats

# %%
pos = pd.read_csv(RAW_DIR / "shoprite_pos_transactions.csv")                 # CSV
with open(RAW_DIR / "shoprite_online_orders.json", encoding="utf-8") as f:    # JSON
    online = pd.DataFrame(json.load(f))
loyalty = pd.read_excel(RAW_DIR / "shoprite_loyalty_customers.xlsx")          # XLSX
dispatch = pd.read_csv(RAW_DIR / "shoprite_dc_dispatch.csv")                  # CSV

sources = {"POS (CSV)": pos, "Online (JSON)": online,
           "Loyalty (XLSX)": loyalty, "DC Dispatch (CSV)": dispatch}

# %% [markdown]
# ### 3.2 Row and column counts (`.shape`) - EVIDENCE

# %%
total_raw_records = 0
for name, df in sources.items():
    rows, cols = df.shape
    total_raw_records += rows
    print(f"{name:20s} -> {rows} rows x {cols} columns")
print(f"\nTotal raw records across all sources: {total_raw_records}")

# %% [markdown]
# ### 3.3 First and last 5 rows - EVIDENCE

# %%
print("POS - head(5)")
display(pos.head(5)) if "display" in globals() else print(pos.head(5))

# %%
print("POS - tail(5)")
display(pos.tail(5)) if "display" in globals() else print(pos.tail(5))

# %%
print("Online orders - head(5)")
print(online.head(5))
print("\nOnline orders - tail(5)")
print(online.tail(5))

# %% [markdown]
# ### 3.4 Data types and summary statistics - EVIDENCE

# %%
pos.info()

# %%
print(pos.describe())   # note the negative / zero / extreme Quantity and Unit_Price

# %%
online.info()
print(online.describe())

# %% [markdown]
# ### 3.5 Missing values and duplicates - EVIDENCE

# %%
print("POS missing values:")
print(missing_report(pos))
print("\nOnline missing values:")
print(missing_report(online))

# %%
pos_exact_dupes = pos.duplicated().sum()
pos_dup_ids = pos["Transaction_ID"].duplicated().sum()
online_exact_dupes = online.duplicated().sum()
print(f"POS exact duplicate rows:          {pos_exact_dupes}")
print(f"POS duplicate Transaction_IDs:     {pos_dup_ids}")
print(f"Online exact duplicate rows:       {online_exact_dupes}")
print(f"Loyalty duplicate rows:            {loyalty.duplicated().sum()}")

# %% [markdown]
# ### 3.6 Inconsistent labels and invalid values (conditional logic demo)

# %%
print("Distinct Store_Name spellings (POS):", pos["Store_Name"].nunique(), "- should be 6")
print("Distinct Payment_Method labels:", sorted(pos["Payment_Method"].dropna().unique()))

invalid_qty = ((pos["Quantity"] <= 0) | (pos["Quantity"] >= MAX_REASONABLE_QTY)).sum()
invalid_price = ((pos["Unit_Price"] <= 0) | (pos["Unit_Price"] >= MAX_REASONABLE_PRICE)).sum()

if invalid_qty > 0 and invalid_price > 0:
    print(f"WARNING: {invalid_qty} invalid quantities and {invalid_price} invalid prices found.")
elif invalid_qty > 0 or invalid_price > 0:
    print("WARNING: one type of invalid numeric value found.")
else:
    print("No invalid numeric values found.")

# %% [markdown]
# ## 4. CLEANING & TRANSFORMATION (15 marks)
# ### 4.1 Clean the POS table

# %%
pos_clean = pos.copy()
cleaning_log["POS raw rows"] = len(pos_clean)

# (a) Remove exact duplicates, then duplicate transaction IDs (keep first)
pos_clean = pos_clean.drop_duplicates()
cleaning_log["POS exact duplicates removed"] = cleaning_log["POS raw rows"] - len(pos_clean)
before = len(pos_clean)
pos_clean = pos_clean.drop_duplicates(subset="Transaction_ID", keep="first")
cleaning_log["POS duplicate IDs removed"] = before - len(pos_clean)

# (b) Fix date formats
pos_clean["Date"] = pos_clean["Date"].apply(parse_mixed_date)
pos_clean["Date"] = pd.to_datetime(pos_clean["Date"])

# (c) Standardise text: store name from the Store_ID lookup (also fills missing names)
store_lookup = {
    "SR001": "Shoprite Soweto Maponya", "SR002": "Shoprite Johannesburg CBD",
    "SR003": "Shoprite Pretoria Mamelodi", "SR004": "Shoprite Cape Town Khayelitsha",
    "SR005": "Shoprite Durban Umlazi", "SR006": "Shoprite Gqeberha North End",
}
pos_clean["Store_ID"] = pos_clean["Store_ID"].str.strip().str.upper()
pos_clean["Store_Name"] = pos_clean["Store_ID"].map(store_lookup)

pos_clean["Category"] = pos_clean["Category"].str.strip().str.title()
pos_clean["Product"] = pos_clean["Product"].str.strip()
pos_clean["Payment_Method"] = pos_clean["Payment_Method"].apply(standardise_payment)

# (d) Invalid values: bad prices become missing then imputed; bad quantities are removed
pos_clean["Unit_Price"] = pos_clean["Unit_Price"].astype(float)
bad_price = (pos_clean["Unit_Price"] <= 0) | (pos_clean["Unit_Price"] >= MAX_REASONABLE_PRICE)
cleaning_log["POS invalid prices set to missing"] = int(bad_price.sum())
pos_clean.loc[bad_price, "Unit_Price"] = pd.NA
pos_clean["Unit_Price"] = pos_clean["Unit_Price"].astype(float)

# (e) Missing values
#     Unit_Price -> median price of the same product (a product has a stable shelf price)
median_price = pos_clean.groupby("Product")["Unit_Price"].transform("median")
cleaning_log["POS missing prices imputed"] = int(pos_clean["Unit_Price"].isna().sum())
pos_clean["Unit_Price"] = pos_clean["Unit_Price"].fillna(median_price).round(2)

#     Quantity cannot be guessed -> drop rows where it is missing or invalid
bad_qty = pos_clean["Quantity"].isna() | (pos_clean["Quantity"] <= 0) | (pos_clean["Quantity"] >= MAX_REASONABLE_QTY)
cleaning_log["POS rows dropped (missing/invalid quantity)"] = int(bad_qty.sum())
pos_clean = pos_clean.loc[~bad_qty].copy()
pos_clean["Quantity"] = pos_clean["Quantity"].astype(int)

#     Customer_ID missing -> anonymous shopper
pos_clean["Customer_ID"] = pos_clean["Customer_ID"].fillna("GUEST").str.strip().str.upper()
pos_clean["Channel"] = "In-Store"

print(f"POS: {len(pos)} raw rows -> {len(pos_clean)} clean rows")

# %% [markdown]
# ### 4.2 Clean the online orders and map them to the same schema

# %%
on = online.copy()
cleaning_log["Online raw rows"] = len(on)
on = on.drop_duplicates()
on = on.drop_duplicates(subset="order_id", keep="first")

on = on.rename(columns={
    "order_id": "Transaction_ID", "order_date": "Date", "store_id": "Store_ID",
    "store_name": "Store_Name", "item": "Product", "category": "Category",
    "qty": "Quantity", "price": "Unit_Price", "payment": "Payment_Method",
    "loyalty_id": "Customer_ID",
})
on["Date"] = pd.to_datetime(on["Date"].apply(parse_mixed_date))
on["Store_Name"] = on["Store_ID"].str.strip().str.upper().map(store_lookup)
on["Category"] = on["Category"].str.strip().str.title()
on["Payment_Method"] = on["Payment_Method"].apply(standardise_payment)

on = on[(on["Unit_Price"] > 0) & (on["Unit_Price"] < MAX_REASONABLE_PRICE)]
on = on.dropna(subset=["Quantity"])
on["Quantity"] = on["Quantity"].astype(int)
on["Customer_ID"] = on["Customer_ID"].fillna("GUEST").str.strip().str.upper()
on["Channel"] = "Online"
cleaning_log["Online clean rows"] = len(on)

common_cols = ["Transaction_ID", "Date", "Store_ID", "Store_Name", "Product", "Category",
               "Quantity", "Unit_Price", "Payment_Method", "Customer_ID", "Channel"]

# %% [markdown]
# ### 4.3 Clean the loyalty table and combine all sources

# %%
loy = loyalty.drop_duplicates(subset="Customer_ID").copy()
loy["Customer_ID"] = loy["Customer_ID"].str.strip().str.upper()
loy["Tier"] = loy["Tier"].fillna("Unassigned")
loy["Join_Date"] = pd.to_datetime(loy["Join_Date"].apply(parse_mixed_date))
loy = loy[["Customer_ID", "Tier", "Province", "Join_Date"]]

# Stack in-store + online (same columns), then enrich with loyalty details (left join)
sales = pd.concat([pos_clean[common_cols], on[common_cols]], ignore_index=True)
sales = sales.merge(loy, on="Customer_ID", how="left")
sales["Tier"] = sales["Tier"].fillna("Not a member")
sales["Province"] = sales["Province"].fillna(sales["Store_ID"].map({
    "SR001": "Gauteng", "SR002": "Gauteng", "SR003": "Gauteng",
    "SR004": "Western Cape", "SR005": "KwaZulu-Natal", "SR006": "Eastern Cape"}))

# %% [markdown]
# ### 4.4 Create the calculated column `Total_Sales`

# %%
sales["Date"] = sales["Date"].dt.normalize()   # keep the date only (some raw dates carried a time)
sales["Total_Sales"] = (sales["Quantity"] * sales["Unit_Price"]).round(2)
sales["Month"] = sales["Date"].dt.to_period("M").astype(str)
sales = sales.sort_values("Date").reset_index(drop=True)

# %% [markdown]
# ### 4.5 Validation checks (all must pass)

# %%
assert sales["Transaction_ID"].is_unique, "Duplicate transaction IDs remain"
assert sales["Date"].notna().all(), "Unparsed dates remain"
assert (sales["Quantity"] > 0).all(), "Non-positive quantity remains"
assert (sales["Unit_Price"] > 0).all(), "Non-positive price remains"
assert sales["Store_Name"].nunique() == 6, "Store names not standardised"
assert sales[["Quantity", "Unit_Price", "Store_Name", "Category"]].notna().all().all(), "Nulls remain"
assert (sales["Total_Sales"] == (sales["Quantity"] * sales["Unit_Price"]).round(2)).all()
print("All validation checks passed")

# %% [markdown]
# ### 4.6 Cleaned data preview - EVIDENCE

# %%
print("Cleaned shape:", sales.shape)
print(sales.head(5))
print()
sales.info()

# %% [markdown]
# ### 4.7 Export the cleaned dataset

# %%
out_path = CLEAN_DIR / "shoprite_cleaned_sales.csv"
sales.to_csv(out_path, index=False)
print(f"Saved {len(sales)} rows to {out_path.relative_to(PROJECT_ROOT)}")

# %% [markdown]
# ## 5. Summary tables and KPIs - EVIDENCE

# %%
total_revenue = sales["Total_Sales"].sum()
total_transactions = sales["Transaction_ID"].nunique()
total_customers = sales.loc[sales["Customer_ID"] != "GUEST", "Customer_ID"].nunique()
avg_transaction_value = total_revenue / total_transactions
units_sold = sales["Quantity"].sum()

kpis = pd.DataFrame({
    "KPI": ["Total Revenue (ZAR)", "Total Transactions", "Total Customers",
            "Average Transaction Value (ZAR)", "Units Sold"],
    "Value": [round(total_revenue, 2), total_transactions, total_customers,
              round(avg_transaction_value, 2), int(units_sold)],
})
print(kpis.to_string(index=False))
kpis.to_csv(DOCS_DIR / "kpi_results.csv", index=False)

# %%
by_store = (sales.groupby("Store_Name")
            .agg(Revenue=("Total_Sales", "sum"), Transactions=("Transaction_ID", "nunique"),
                 Units=("Quantity", "sum"))
            .sort_values("Revenue", ascending=False).round(2))
print(by_store)
by_store.to_csv(DOCS_DIR / "summary_by_store.csv")

# %%
by_category = (sales.groupby("Category")["Total_Sales"].sum()
               .sort_values(ascending=False).round(2))
print(by_category)

# %% [markdown]
# ## 6. Cleaning log (before vs after)

# %%
cleaning_log["Final combined clean rows"] = len(sales)
log_df = pd.DataFrame(list(cleaning_log.items()), columns=["Step", "Count"])
print(log_df.to_string(index=False))
log_df.to_csv(DOCS_DIR / "cleaning_log.csv", index=False)
