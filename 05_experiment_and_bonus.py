import pandas as pd
import numpy as np
from scipy import stats
import json

delivered = pd.read_csv("data/clean_delivered.csv")
customers = pd.read_csv("data/customers.csv")
exp = pd.read_csv("data/experiment_assignment.csv")
stores = pd.read_csv("data/stores.csv")
rider_costs = pd.read_csv("data/cost_rider_by_hour.csv")
with open("data/cost_sheet.json") as f:
    costs = json.load(f)

delivered['created_at_ist'] = pd.to_datetime(delivered['created_at_ist'])
delivered['week_num'] = ((delivered['created_at_ist'] - pd.Timestamp('2026-08-03')).dt.days // 7) + 1
delivered = delivered.merge(rider_costs, left_on='hour_ist', right_on='hour', how='left')
delivered['net_rev'] = costs['gross_margin_on_goods'] * (delivered['gmv'] - delivered['discount']) + delivered['delivery_fee']
delivered['var_margin'] = delivered['net_rev'] - delivered['rider_cost_per_order'] - costs['packaging_cost_per_order']

launch = delivered[delivered['since_launch']].copy()
night_launch = launch[launch['is_night']].copy()

print("=== M2: MARGIN BY HOUR BAND (SINCE LAUNCH) ===")
def hour_band(h):
    if 0 <= h <= 3: return "00:00-04:00 (Night)"
    elif 4 <= h <= 5: return "04:00-06:00 (Early Morning)"
    elif 6 <= h <= 21: return "06:00-22:00 (Day)"
    else: return "22:00-24:00 (Late Evening)"

launch['hour_band'] = launch['hour_ist'].apply(hour_band)
hb = launch.groupby('hour_band').agg(
    orders=('order_id', 'count'),
    avg_gmv=('gmv', 'mean'),
    avg_deliv_fee=('delivery_fee', 'mean'),
    avg_rider=('rider_cost_per_order', 'mean'),
    total_var_margin=('var_margin', 'sum')
)
hb['store_cost'] = 0.0
hb.loc['00:00-04:00 (Night)', 'store_cost'] = 16 * 56 * 2300.0
hb['cm_per_order'] = (hb['total_var_margin'] - hb['store_cost']) / hb['orders']
print(hb[['orders', 'avg_gmv', 'avg_deliv_fee', 'avg_rider', 'cm_per_order']].round(2))

print("\n=== M4: RANDOMIZATION CHECK (PRE-LAUNCH ORDERS WEEKS 1-8) ===")
pre = delivered[~delivered['since_launch']]
pre_orders = pre.groupby('customer_id')['order_id'].count()
exp_full = exp.merge(customers, on='customer_id', how='left')
exp_full['pre_orders'] = exp_full['customer_id'].map(pre_orders).fillna(0)
print(exp_full.groupby('experiment_group')['pre_orders'].agg(['count', 'mean', 'std']).round(4))
if 'city' in exp_full.columns:
    print("\nCity split by experiment group:\n", pd.crosstab(exp_full['city'], exp_full['experiment_group'], normalize='columns').round(4))

print("\n=== M4: EXPERIMENT READOUT (WEEKS 9-16 NIGHT ORDERS) ===")
user_night = night_launch.groupby('customer_id').agg(
    n_orders=('order_id', 'count'),
    total_gmv=('gmv', 'sum'),
    total_var_margin=('var_margin', 'sum')
)
exp_res = exp.merge(user_night, on='customer_id', how='left').fillna({'n_orders': 0, 'total_gmv': 0, 'total_var_margin': 0})
exp_res['converted'] = (exp_res['n_orders'] > 0).astype(int)

for metric in ['converted', 'n_orders', 'total_gmv', 'total_var_margin']:
    ctrl = exp_res[exp_res['experiment_group'] == 'control'][metric]
    treat = exp_res[exp_res['experiment_group'] == 'free_delivery'][metric]
    t_stat, p_val = stats.ttest_ind(treat, ctrl, equal_var=False)
    diff = treat.mean() - ctrl.mean()
    se = np.sqrt(treat.var()/len(treat) + ctrl.var()/len(ctrl))
    ci_low, ci_high = diff - 1.96*se, diff + 1.96*se
    lift = (diff / ctrl.mean()) * 100
    print(f"{metric:18s} | Ctrl: {ctrl.mean():.4f} | Treat: {treat.mean():.4f} | Lift: {lift:+.2f}% | 95% CI: [{ci_low:.4f}, {ci_high:.4f}] | p={p_val:.4e}")

# Order-level AOV & margin comparison between groups
night_with_exp = night_launch.merge(exp[['customer_id', 'experiment_group']], on='customer_id', how='left')
print("\nOrder-level Night AOV & Var Margin by Group:")
print(night_with_exp.groupby('experiment_group')[['gmv', 'delivery_fee', 'var_margin']].mean().round(2))

print("\n=== M4: NOVELTY EFFECT CHECK (WEEKLY NIGHT ORDERS BY GROUP, WEEKS 9-16) ===")
weekly_exp = night_with_exp.groupby(['week_num', 'experiment_group'])['order_id'].count().unstack()
weekly_exp['lift_%'] = ((weekly_exp['free_delivery'] / 21098) - (weekly_exp['control'] / 20902)) / (weekly_exp['control'] / 20902) * 100
print(weekly_exp.round(2))

print("\n=== BONUS 1: DO NIGHT USERS ORDER MORE DURING THE DAY TOO? ===")
night_users = set(night_launch['customer_id'].unique())
day_launch = launch[~launch['is_night']].copy()
day_user_orders = day_launch.groupby('customer_id')['order_id'].count()
exp_full['is_night_user'] = exp_full['customer_id'].isin(night_users)
exp_full['day_orders_post'] = exp_full['customer_id'].map(day_user_orders).fillna(0)
print(exp_full.groupby('is_night_user')[['pre_orders', 'day_orders_post']].mean().round(3))

print("\n=== BONUS 2: WEEKLY NIGHT ORDERS TREND (FOR 4-WEEK FORECAST) ===")
print(night_launch.groupby('week_num')['order_id'].count())
