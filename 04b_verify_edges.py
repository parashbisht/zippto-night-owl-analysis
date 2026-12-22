import pandas as pd
import json

delivered = pd.read_csv("data/clean_delivered.csv")
refunds = pd.read_csv("data/clean_refunds.csv")
with open("data/cost_sheet.json") as f:
    costs = json.load(f)

# 1. Check if all refund orig_order_ids exist in delivered
in_deliv = refunds['orig_order_id'].isin(delivered['order_id'])
print("Refunds matching a DELIVERED order:", in_deliv.sum(), "out of", len(refunds))

# 2. Check if any night orders came from non-night-enabled stores!
stores = pd.read_csv("data/stores.csv")
delivered = delivered.merge(stores[['store_id', 'night_enabled']], on='store_id', how='left')
night_launch = delivered[(delivered['since_launch']) & (delivered['is_night'])]
print("Night orders by store night_enabled flag:\n", night_launch['night_enabled'].value_counts())

# 3. Check CM if refunded_gmv is deducted from GMV before 22% margin
refund_map = refunds.groupby('orig_order_id')['gmv'].sum().abs()
night_launch = night_launch.copy()
night_launch['refunded_gmv'] = night_launch['order_id'].map(refund_map).fillna(0.0)
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")
night_launch = night_launch.merge(rider_costs, left_on='hour_ist', right_on='hour', how='left')

net_rev_after_ref = costs['gross_margin_on_goods'] * (night_launch['gmv'] - night_launch['refunded_gmv'] - night_launch['discount']) + night_launch['delivery_fee']
cm_after_ref = (net_rev_after_ref.sum() - (night_launch['rider_cost_per_order'] + 7.0).sum() - 2060800) / len(night_launch)
print(f"Night CM/order (exact cost_sheet formula): INR -21.52")
print(f"Night CM/order (if refunds subtracted from GMV): INR {cm_after_ref:.2f}")
