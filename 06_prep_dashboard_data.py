import pandas as pd
import json
import os

os.makedirs("dashboard_data", exist_ok=True)

delivered = pd.read_csv("data/clean_delivered.csv")
refunds = pd.read_csv("data/clean_refunds.csv")
exp = pd.read_csv("data/experiment_assignment.csv")
stores = pd.read_csv("data/stores.csv")
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")
with open("data/cost_sheet.json") as f:
    costs = json.load(f)

delivered['created_at_ist'] = pd.to_datetime(delivered['created_at_ist'])
delivered['week_num'] = ((delivered['created_at_ist'] - pd.Timestamp('2026-08-03')).dt.days // 7) + 1
delivered['order_date'] = delivered['created_at_ist'].dt.strftime('%Y-%m-%d')

def hour_band(h):
    if 0 <= h <= 3: return "00:00-04:00 (Night)"
    elif 4 <= h <= 5: return "04:00-06:00 (Early Morning)"
    elif 6 <= h <= 21: return "06:00-22:00 (Day)"
    else: return "22:00-24:00 (Late Evening)"

delivered['hour_band'] = delivered['hour_ist'].apply(hour_band)
delivered = delivered.merge(rider_costs, left_on='hour_ist', right_on='hour', how='left')
delivered = delivered.merge(exp[['customer_id', 'experiment_group']], on='customer_id', how='left')
delivered['experiment_group'] = delivered['experiment_group'].fillna('unassigned')

refund_map = refunds.groupby('orig_order_id')['gmv'].sum().abs()
delivered['refunded_gmv'] = delivered['order_id'].map(refund_map).fillna(0.0)
delivered['net_gmv'] = delivered['gmv'] - delivered['refunded_gmv']
delivered['net_rev'] = costs['gross_margin_on_goods'] * (delivered['gmv'] - delivered['discount']) + delivered['delivery_fee']
delivered['var_margin'] = delivered['net_rev'] - delivered['rider_cost_per_order'] - costs['packaging_cost_per_order']
delivered['is_on_time'] = (delivered['delivered_minutes'] <= delivered['promised_minutes']).astype(int)

# Keep essential columns and save compressed gzip CSV (~4-5 MB, fits easily on GitHub)
keep_cols = [
    'order_id', 'customer_id', 'store_id', 'city', 'order_date', 'week_num',
    'hour_ist', 'hour_band', 'is_night', 'since_launch', 'experiment_group',
    'gmv', 'refunded_gmv', 'net_gmv', 'discount', 'delivery_fee',
    'rider_cost_per_order', 'var_margin', 'is_on_time', 'promo_code'
]
delivered[keep_cols].to_csv("dashboard_data/orders_clean.csv.gz", index=False, compression="gzip")
stores.to_csv("dashboard_data/stores.csv", index=False)
exp.to_csv("dashboard_data/experiment_assignment.csv", index=False)
print("Saved dashboard_data files! Size (MB):", round(os.path.getsize("dashboard_data/orders_clean.csv.gz") / (1024*1024), 2))
