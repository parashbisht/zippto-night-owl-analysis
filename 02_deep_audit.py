import pandas as pd

orders = pd.read_csv("data/orders.csv")
stores = pd.read_csv("data/stores.csv")
exp = pd.read_csv("data/experiment_assignment.csv")

print("=== ALL UNIQUE CITIES ===")
print(orders['city'].value_counts(dropna=False))

print("\n=== SOURCE SYSTEM & TIMESTAMPS ===")
print(orders['source_system'].value_counts(dropna=False))
for sys, grp in orders.groupby('source_system', dropna=False):
    print(f"Sample created_at for {sys}:", grp['created_at'].head(2).tolist())

print("\n=== TEST ORDERS CHECK ===")
print("is_test counts:\n", orders['is_test'].value_counts(dropna=False))
print("C_TEST_QA vs is_test:\n", pd.crosstab(orders['customer_id'] == 'C_TEST_QA', orders['is_test']))
print("Promo codes top 15:\n", orders['promo_code'].value_counts(dropna=False).head(15))

print("\n=== REFUNDED ROWS CHECK ===")
ref = orders[orders['status'] == 'REFUNDED']
print("Refunded shape:", ref.shape)
print(ref[['order_id', 'status', 'gmv', 'discount', 'delivery_fee']].head(5))

print("\n=== STORES TABLE ===")
print(stores)

print("\n=== EXPERIMENT ASSIGNMENT ===")
print("Shape:", exp.shape)
print(exp.head(3))
print(exp.iloc[:, 1].value_counts(dropna=False))
