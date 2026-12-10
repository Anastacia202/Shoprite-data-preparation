"""
generate_shoprite_data.py
-------------------------
Generates SYNTHETIC Shoprite-style retail data (South Africa, ZAR) from several
sources and intentionally injects dirty-data problems for the cleaning exercise.

Outputs (written to data/raw/):
    shoprite_pos_transactions.csv   - till / POS checkout lines          (~600 rows, CSV)
    shoprite_online_orders.json     - online / delivery orders           (~150 rows, JSON)
    shoprite_loyalty_customers.xlsx - Xtra Savings loyalty customers     (~200 rows, XLSX)
    shoprite_dc_dispatch.csv        - distribution-centre dispatch log   (~120 rows, CSV)

Run:  python src/generate_shoprite_data.py
All data is fictional. Shoprite is used only as a realistic scenario.
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

SEED = 42
random.seed(SEED)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- reference data
STORES = {  # store_id: (store name, city, province)
    "SR001": ("Shoprite Soweto Maponya", "Soweto", "Gauteng"),
    "SR002": ("Shoprite Johannesburg CBD", "Johannesburg", "Gauteng"),
    "SR003": ("Shoprite Pretoria Mamelodi", "Pretoria", "Gauteng"),
    "SR004": ("Shoprite Cape Town Khayelitsha", "Cape Town", "Western Cape"),
    "SR005": ("Shoprite Durban Umlazi", "Durban", "KwaZulu-Natal"),
    "SR006": ("Shoprite Gqeberha North End", "Gqeberha", "Eastern Cape"),
}

# product: (category, base price in ZAR)
PRODUCTS = {
    "Sasko White Bread 700g": ("Bakery", 17.99),
    "Albany Brown Bread 700g": ("Bakery", 18.99),
    "Clover Full Cream Milk 1L": ("Dairy", 21.49),
    "Danone Yoghurt 1kg": ("Dairy", 39.99),
    "Ace Maize Meal 5kg": ("Pantry Staples", 64.99),
    "Tastic Rice 2kg": ("Pantry Staples", 49.99),
    "Koo Baked Beans 410g": ("Pantry Staples", 16.49),
    "Rama Margarine 500g": ("Pantry Staples", 32.99),
    "Excella Sunflower Oil 2L": ("Pantry Staples", 89.99),
    "Coca-Cola 2L": ("Beverages", 27.99),
    "Rooibos Tea 80s": ("Beverages", 42.99),
    "Ricoffy Coffee 250g": ("Beverages", 54.99),
    "Colgate Toothpaste 100ml": ("Personal Care", 24.99),
    "Dettol Soap 150g": ("Personal Care", 14.99),
    "Vaseline Lotion 400ml": ("Personal Care", 44.99),
    "Sunlight Dish Liquid 750ml": ("Household", 32.99),
    "Omo Washing Powder 2kg": ("Household", 79.99),
    "Handy Andy 750ml": ("Household", 28.99),
    "Boerewors 1kg": ("Meat", 89.99),
    "Chicken Braai Pack 2kg": ("Meat", 109.99),
}

PAYMENTS = ["Cash", "Card", "EFT", "SASSA Card", "Voucher"]
PAYMENT_DIRTY = {
    "Cash": ["cash", "CASH", " Cash ", "Cash"],
    "Card": ["card", "Credit Card", "CARD", "Card"],
    "EFT": ["eft", "E.F.T", "EFT "],
    "SASSA Card": ["sassa", "SASSA", "Sassa card"],
    "Voucher": ["voucher", "VOUCHER"],
}

START = datetime(2026, 1, 1)
DAYS = 330


def rand_date():
    return START + timedelta(days=random.randint(0, DAYS), minutes=random.randint(420, 1260))


def dirty_date(dt):
    """Return the date in one of several inconsistent formats."""
    fmt = random.choice(["%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y", "%m/%d/%Y %H:%M", "%Y/%m/%d"])
    return dt.strftime(fmt)


def dirty_text(value):
    """Mixed case / stray whitespace."""
    r = random.random()
    if r < 0.12:
        return value.upper()
    if r < 0.24:
        return value.lower()
    if r < 0.32:
        return f"  {value} "
    return value


# ---------------------------------------------------------------- 1. POS (CSV)
def generate_pos(n=600):
    rows = []
    for i in range(1, n + 1):
        sid = random.choice(list(STORES))
        store_name = STORES[sid][0]
        product = random.choice(list(PRODUCTS))
        cat, base = PRODUCTS[product]
        qty = random.choices([1, 2, 3, 4, 5, 6, 10], weights=[35, 25, 15, 10, 8, 4, 3])[0]
        price = round(base * random.uniform(0.95, 1.10), 2)
        pay = random.choice(PAYMENTS)
        rows.append({
            "Transaction_ID": f"POS{100000 + i}",
            "Date": dirty_date(rand_date()),
            "Store_ID": sid,
            "Store_Name": dirty_text(store_name),
            "Product": product,
            "Category": dirty_text(cat),
            "Quantity": qty,
            "Unit_Price": price,
            "Payment_Method": random.choice(PAYMENT_DIRTY[pay]) if random.random() < 0.4 else pay,
            "Customer_ID": f"XS{random.randint(1, 200):04d}" if random.random() < 0.7 else None,
            "Channel": "In-Store",
        })
    df = pd.DataFrame(rows)

    # --- inject dirt ---
    idx = df.sample(frac=0.04, random_state=1).index
    df.loc[idx, "Quantity"] = None                     # missing quantity
    idx = df.sample(frac=0.04, random_state=2).index
    df.loc[idx, "Unit_Price"] = None                   # missing price
    idx = df.sample(frac=0.03, random_state=3).index
    df.loc[idx, "Store_Name"] = None                   # missing store name
    idx = df.sample(frac=0.02, random_state=4).index
    df.loc[idx, "Quantity"] = [random.choice([-1, -3, 0]) for _ in idx]   # invalid qty
    idx = df.sample(frac=0.02, random_state=5).index
    df.loc[idx, "Unit_Price"] = [random.choice([0, -19.99, 99999.0]) for _ in idx]  # invalid / extreme
    idx = df.sample(frac=0.01, random_state=6).index
    df.loc[idx, "Quantity"] = 500                      # extreme quantity
    # duplicates: exact duplicate rows + duplicate transaction IDs with tweaks
    dupes = df.sample(n=30, random_state=7)
    df = pd.concat([df, dupes], ignore_index=True)
    return df.sample(frac=1, random_state=8).reset_index(drop=True)


# ---------------------------------------------------------------- 2. Online orders (JSON)
def generate_online(n=150):
    recs = []
    for i in range(1, n + 1):
        sid = random.choice(list(STORES))
        product = random.choice(list(PRODUCTS))
        cat, base = PRODUCTS[product]
        qty = random.randint(1, 8)
        price = round(base * random.uniform(1.0, 1.15), 2)  # delivery mark-up
        recs.append({
            "order_id": f"ONL{500000 + i}",
            "order_date": dirty_date(rand_date()),
            "store_id": sid,
            "store_name": dirty_text(STORES[sid][0]),
            "item": product,
            "category": dirty_text(cat),
            "qty": qty,
            "price": price,
            "payment": random.choice(["Card", "card", "EFT", "eft", "Voucher"]),
            "loyalty_id": f"XS{random.randint(1, 200):04d}" if random.random() < 0.85 else None,
            "delivery_city": STORES[sid][1],
        })
    for r in random.sample(recs, 6):
        r["qty"] = None
    for r in random.sample(recs, 4):
        r["price"] = random.choice([0, -45.0])
    recs += random.sample(recs, 8)  # duplicates
    random.shuffle(recs)
    return recs


# ---------------------------------------------------------------- 3. Loyalty (XLSX)
def generate_loyalty(n=200):
    first = ["Thabo", "Nomsa", "Sipho", "Lerato", "Pieter", "Aisha", "Zanele", "Johan", "Bongani", "Priya"]
    last = ["Dlamini", "Nkosi", "van der Merwe", "Naidoo", "Khumalo", "Botha", "Mokoena", "Pillay", "Sithole", "Jacobs"]
    rows = []
    for i in range(1, n + 1):
        sid = random.choice(list(STORES))
        rows.append({
            "Customer_ID": f"XS{i:04d}",
            "Customer_Name": f"{random.choice(first)} {random.choice(last)}",
            "Home_Store": dirty_text(STORES[sid][0]),
            "Province": STORES[sid][2],
            "Join_Date": dirty_date(START - timedelta(days=random.randint(30, 1500))),
            "Tier": random.choice(["Standard", "Silver", "Gold", None]),
        })
    return pd.DataFrame(rows + random.sample(rows, 5))


# ---------------------------------------------------------------- 4. DC dispatch (CSV)
def generate_dispatch(n=120):
    rows = []
    for i in range(1, n + 1):
        sid = random.choice(list(STORES))
        product = random.choice(list(PRODUCTS))
        rows.append({
            "Dispatch_ID": f"DC{9000 + i}",
            "Dispatch_Date": dirty_date(rand_date()),
            "Store_ID": sid,
            "Product": product,
            "Units_Dispatched": random.choice([24, 48, 96, 120, 240, None]),
            "DC_Origin": random.choice(["Centurion DC", "Brackenfell DC", "Durban DC"]),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    pos = generate_pos()
    pos.to_csv(RAW_DIR / "shoprite_pos_transactions.csv", index=False)

    online = generate_online()
    with open(RAW_DIR / "shoprite_online_orders.json", "w", encoding="utf-8") as f:
        json.dump(online, f, indent=2)

    loyalty = generate_loyalty()
    loyalty.to_excel(RAW_DIR / "shoprite_loyalty_customers.xlsx", index=False)

    dispatch = generate_dispatch()
    dispatch.to_csv(RAW_DIR / "shoprite_dc_dispatch.csv", index=False)

    total = len(pos) + len(online) + len(loyalty) + len(dispatch)
    print(f"POS rows:      {len(pos)}")
    print(f"Online orders: {len(online)}")
    print(f"Loyalty rows:  {len(loyalty)}")
    print(f"DC dispatch:   {len(dispatch)}")
    print(f"TOTAL records: {total}  (requirement: >= 500)")
    print(f"Files written to: {RAW_DIR}")
