import pandas as pd
import json

with open("data/README.md") as f:
    print("=== README ===")
    print(f.read())

with open("data/questions.md") as f:
    print("\n=== QUESTIONS ===")
    print(f.read())

with open("data/cost_sheet.json") as f:
    print("\n=== COST SHEET ===")
    print(json.load(f))

print("\n=== RIDER COST BY HOUR ===")
print(pd.read_csv("data/cost_rider_by_hour.csv"))

orders = pd.read_csv("data/orders.csv")
print("\n=== ORDERS INFO ===")
print(f"Raw shape: {orders.shape}")
print(orders.dtypes)
print(orders.head(3))

print("\n=== M1 AUDIT ===")
print("Exact duplicate rows:", orders.duplicated().sum())
for col in orders.columns:
    if 'id' in col.lower() or 'city' in col.lower() or 'status' in col.lower():
        print(f"\n--- {col} ---")
        print(orders[col].value_counts(dropna=False).head(10))
