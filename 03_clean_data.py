import pandas as pd

raw = pd.read_csv("data/orders.csv")
print(f"0. Raw rows: {len(raw)}")

# Q11: Raw rows stamped in UTC (legacy_pos)
raw_utc_count = (raw['source_system'] == 'legacy_pos').sum()
print(f"1. Raw rows in UTC (legacy_pos): {raw_utc_count}")

# Remove exact row duplicates first
exact_dups = raw.duplicated().sum()
df = raw.drop_duplicates().copy()

# Convert mixed UTC/IST timestamps into unified IST BEFORE checking cross-system duplicates
utc_mask = df['source_system'] == 'legacy_pos'
df['created_at_ist'] = pd.to_datetime(df['created_at'].str.replace('Z', '', regex=False), format='mixed')
df.loc[utc_mask, 'created_at_ist'] = df.loc[utc_mask, 'created_at_ist'] + pd.Timedelta(hours=5, minutes=30)

# Remove cross-system duplicate order_ids (prefer 'app' over 'legacy_pos')
df = df.sort_values(by=['order_id', 'source_system'])  # 'app' comes before 'legacy_pos'
cross_dups = df.duplicated(subset=['order_id'], keep='first').sum()
df = df.drop_duplicates(subset=['order_id'], keep='first').copy()

total_dups = exact_dups + cross_dups
print(f"2. Duplicates removed: {exact_dups} exact + {cross_dups} cross-system = {total_dups} total (Q10)")
print(f"   Remaining rows: {len(df)}")

# Remove test orders
test_rows = df['is_test'].sum()
df = df[~df['is_test']].copy()
print(f"3. Test rows removed: {test_rows} -> Remaining: {len(df)}")

# Clean city names (strip spaces + lowercase first so nothing slips through)
city_map = {
    'bengaluru': 'Bengaluru', 'bangalore': 'Bengaluru', 'blr': 'Bengaluru',
    'mumbai': 'Mumbai', 'bombay': 'Mumbai',
    'gurugram': 'Gurugram', 'gurgaon': 'Gurugram',
    'hyderabad': 'Hyderabad', 'hyd': 'Hyderabad'
}
df['city'] = df['city'].astype(str).str.strip().str.lower().map(city_map)
print(f"4. Null cities after cleaning: {df['city'].isna().sum()}")

# Time flags (Night = 00:00 to 04:00 IST -> hours 0, 1, 2, 3; Launch = 28 Sep 2026 00:00 IST)
df['hour_ist'] = df['created_at_ist'].dt.hour
df['is_night'] = df['hour_ist'].isin([0, 1, 2, 3])
df['since_launch'] = df['created_at_ist'] >= pd.Timestamp('2026-09-28 00:00:00')

# Split Delivered, Refunded, Cancelled
refunds = df[df['status'] == 'REFUNDED'].copy()
refunds['orig_order_id'] = refunds['order_id'].str.replace('-R', '', regex=False)
delivered = df[df['status'] == 'DELIVERED'].copy()
cancelled = df[df['status'] == 'CANCELLED'].copy()

print(f"5. Final clean counts -> DELIVERED (Q1): {len(delivered)}, REFUNDED: {len(refunds)}, CANCELLED: {len(cancelled)}")

delivered.to_csv("data/clean_delivered.csv", index=False)
refunds.to_csv("data/clean_refunds.csv", index=False)
print("Saved clean_delivered.csv and clean_refunds.csv!")
