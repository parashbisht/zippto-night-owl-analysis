import pandas as pd
import numpy as np
import json

# 1. Load cleaned data & lookup files
delivered = pd.read_csv("data/clean_delivered.csv")
refunds = pd.read_csv("data/clean_refunds.csv")
stores = pd.read_csv("data/stores.csv")
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")
exp = pd.read_csv("data/experiment_assignment.csv")
with open("data/cost_sheet.json") as f:
    costs = json.load(f)

delivered['created_at_ist'] = pd.to_datetime(delivered['created_at_ist'])
delivered['order_date'] = delivered['created_at_ist'].dt.date

# Merge rider cost by hour_ist
delivered = delivered.merge(rider_costs, left_on='hour_ist', right_on='hour', how='left')

# Link refunds to delivered orders (refund gmv is negative in refunds table)
refund_map = refunds.groupby('orig_order_id')['gmv'].sum().abs()
delivered['refunded_gmv'] = delivered['order_id'].map(refund_map).fillna(0.0)
delivered['net_gmv'] = delivered['gmv'] - delivered['refunded_gmv']

# Filter for "Since launch" (>= 28 Sep 2026 00:00 IST)
launch = delivered[delivered['since_launch']].copy()

print("=== Q1: DELIVERED ORDERS AFTER CLEANING (ALL 16 WEEKS) ===")
print(f"Q1: {len(delivered):,}")

print("\n=== Q2: NET GMV BY CITY SINCE LAUNCH (RANKED) ===")
q2 = launch.groupby('city')['net_gmv'].sum().sort_values(ascending=False)
for rank, (city, val) in enumerate(q2.items(), 1):
    print(f"  {rank}. {city}: INR {val:,.2f}")

print("\n=== Q3: SHARE OF NIGHT ORDERS SINCE LAUNCH (%) ===")
night_share = launch['is_night'].mean() * 100
print(f"Q3: {night_share:.2f}% ({launch['is_night'].sum():,} night / {len(launch):,} total)")

print("\n=== Q4: AVERAGE ORDER VALUE (GMV) SINCE LAUNCH ===")
aov = launch.groupby('is_night')['gmv'].mean()
print(f"  Day AOV:   INR {aov[False]:.2f}")
print(f"  Night AOV: INR {aov[True]:.2f}")

print("\n=== Q5: ON-TIME % SINCE LAUNCH ===")
launch['is_on_time'] = launch['delivered_minutes'] <= launch['promised_minutes']
ontime = launch.groupby('is_night')['is_on_time'].mean() * 100
print(f"  Day On-Time %:   {ontime[False]:.2f}%")
print(f"  Night On-Time %: {ontime[True]:.2f}%")

print("\n=== Q6 & Q7: CONTRIBUTION MARGIN PER ORDER SINCE LAUNCH ===")
# Net revenue = 22% of (GMV - discount) + delivery fee
launch['net_revenue'] = costs['gross_margin_on_goods'] * (launch['gmv'] - launch['discount']) + launch['delivery_fee']
launch['packaging_cost'] = costs['packaging_cost_per_order']
launch['variable_margin'] = launch['net_revenue'] - launch['rider_cost_per_order'] - launch['packaging_cost']

# Night store cost: 16 night-enabled stores * number of nights since launch * INR 2,300
night_stores = stores[stores['night_enabled']]
num_nights = (launch['order_date'].max() - pd.to_datetime('2026-09-28').date()).days + 1
total_night_store_cost = len(night_stores) * num_nights * costs['night_store_cost_per_store_per_night_inr']

day_df = launch[~launch['is_night']]
night_df = launch[launch['is_night']]

day_cm_per_order = day_df['variable_margin'].sum() / len(day_df)
night_cm_per_order = (night_df['variable_margin'].sum() - total_night_store_cost) / len(night_df)

print(f"  Nights since launch: {num_nights} | Night-enabled stores: {len(night_stores)} | Total Night Store Cost: INR {total_night_store_cost:,.2f}")
print(f"  Q6 Day CM/order:   INR {day_cm_per_order:.2f}")
print(f"  Q6 Night CM/order: INR {night_cm_per_order:.2f}")

# City-level Night CM per order (4 night-enabled stores per city)
print("\n  Night CM/order by City (Q7):")
for city, grp in night_df.groupby('city'):
    city_night_stores = len(night_stores[night_stores['city'] == city])
    city_store_cost = city_night_stores * num_nights * costs['night_store_cost_per_store_per_night_inr']
    city_cm = (grp['variable_margin'].sum() - city_store_cost) / len(grp)
    print(f"    {city}: INR {city_cm:.2f} (orders={len(grp):,})")

print("\n=== Q8: NIGHT REPEAT RATE SINCE LAUNCH ===")
cust_night_orders = night_df.groupby('customer_id')['order_id'].count()
repeat_rate = (cust_night_orders >= 2).mean() * 100
print(f"Q8: {repeat_rate:.2f}% ({(cust_night_orders >= 2).sum():,} repeat / {len(cust_night_orders):,} night customers)")

print("\n=== Q9: REFUND RATE (REFUNDED GMV AS % OF GMV) SINCE LAUNCH ===")
for is_n, label in [(False, 'Day'), (True, 'Night')]:
    sub = launch[launch['is_night'] == is_n]
    ref_rate = (sub['refunded_gmv'].sum() / sub['gmv'].sum()) * 100
    print(f"  {label} Refund Rate: {ref_rate:.2f}%")

print("\n=== Q12: EXPERIMENT NIGHT ORDERS PER ASSIGNED USER SINCE LAUNCH ===")
night_by_user = night_df.groupby('customer_id')['order_id'].count()
exp['night_orders'] = exp['customer_id'].map(night_by_user).fillna(0)
exp_summary = exp.groupby('experiment_group')['night_orders'].agg(['count', 'sum', 'mean'])
print(exp_summary)
ctrl_mean = exp_summary.loc['control', 'mean']
treat_mean = exp_summary.loc['free_delivery', 'mean']
lift = ((treat_mean - ctrl_mean) / ctrl_mean) * 100
print(f"Q12 Lift: +{lift:.2f}% (Free Delivery: {treat_mean:.4f} vs Control: {ctrl_mean:.4f})")
