# Zippto Night Owl: Unit Economics, Experiment Readout & CFO Decision Report
**Author:** Parash | **Live Dashboard:** https://zippto-night-owl-parash.streamlit.app/

---

## Page 1: CFO Executive Memo (M6)

**TO:** Chief Financial Officer, Zippto  
**FROM:** Data Analytics (Gen AI Build)  
**DATE:** December 2026  
**SUBJECT:** Night Owl (00:00–04:00 IST) Profitability & Free-Delivery Experiment Decision  

### Executive Decision
**Discontinue the blanket free-delivery subsidy immediately, pause midnight operations in Hyderabad and Gurugram, and retain Night Owl in Bengaluru and Mumbai with a ₹25 delivery fee (or ₹499+ minimum order threshold for free delivery).**

### Three Pieces of Evidence
1. **Night Orders Burn Cash Overall (-₹21.52 CM/Order vs. +₹97.17 Day):**  
   Across 29,343 post-launch night orders, variable margin (+₹48.71/order) fails to cover the ₹2,300/night store operating cost across 16 dark stores (₹2,060,800 over 56 nights = ₹70.23/order). Smaller night baskets (₹475.08 AOV vs. ₹575.30 day) and peak rider pay (₹58/order vs. ₹34 day) compress unit margins.
2. **Severe City-Level Divergence (Tier-1 Density vs. Cash Drain):**  
   **Hyderabad (-₹52.14/order)** and **Gurugram (-₹50.65/order)** lack order density (~90–94 orders/night across 4 stores each), causing fixed store costs to exceed ₹100/order. Conversely, **Bengaluru (-₹1.77/order)** and **Mumbai (-₹9.41/order)** are near break-even and become **margin-positive (+₹10 to +₹22/order)** once the ₹25 delivery fee is restored.
3. **Free Delivery Failed on Acquisition, Margin, and Retention of Lift:**  
   While waiving delivery fees raised night orders per user by **+14.85%** overall (`0.7467` vs. `0.6501`, `p = 1.66e-10`), it did **not** significantly increase new night user conversion (`21.53%` vs. `21.18%`, `p = 0.377`), slashed variable margin per night order by **40%** (`+₹37.26` vs. `+₹61.99` in control), and suffered a **100% novelty decay**—dropping from **+36.57% lift in Week 9** to **-0.03% by Week 16**. Furthermore, night users show **zero daytime order halo** (`3.439` vs. `3.437` post-launch day orders).

### Key Risks & Mitigations
* **Churn Risk on Heavy Repeaters:** 85.72% of night users placed 2+ orders. *Mitigation:* Retain service in Bengaluru and Mumbai where on-time performance is 80.31% (vs. 66.58% day), and offer free delivery only above ₹599 AOV so product margin covers rider cost.
* **Competitor Share Loss in Hyderabad/Gurugram:** Pausing dark stores cedes midnight mindshare. *Mitigation:* Consolidate from 4 stores per city down to 1 central hub store per city before full shutdown to test whether higher store-level utilization achieves break-even.

---

## M1: Data Quality & Cleaning Audit

Raw `orders.csv` contained **340,249 rows** across 16 weeks (starting 3 August 2026). Five planted data anomalies were identified and resolved in `03_clean_data.py`:

| Issue Identified | Raw Rows Affected | Cleaning Rule Applied | Impact & Why It Matters |
| :--- | :---: | :--- | :--- |
| **1. Mixed UTC & IST Timestamps** | `102,224` (`legacy_pos`) | Converted `legacy_pos` ISO strings (`...Z`) from UTC to IST (`+05:30`); kept `app` rows in native IST. | Without shifting UTC to IST, orders placed between 18:30–22:30 UTC would be misclassified as daytime instead of the 00:00–04:00 IST Night window. |
| **2. Exact & Cross-System Duplicates** | `3,702` total (`1,133` exact + `2,569` cross-system) | Dropped exact row duplicates first, converted timestamps to IST, sorted `app` before `legacy_pos`, and deduplicated on `order_id`. | 2,569 orders were logged in both `app` (IST) and `legacy_pos` (UTC); standard `drop_duplicates()` misses them unless timestamps are normalized first. |
| **3. Test Orders** | `900` (after dedup; `917` raw) | Filtered out `is_test == True` (which matched `customer_id == 'C_TEST_QA'`). | Prevents QA synthetic orders from inflating volume or skewing experiment groups. |
| **4. Inconsistent City Spellings** | `13` raw variants (`20,665` with trailing spaces) | Applied `.str.strip().str.lower()` and mapped variants (`BLR`, `Bangalore`, `Bombay`, `Gurgaon`, `Hyd`) to 4 canonical names. | Eliminated 20,608 null city values caused by trailing spaces (`"bengaluru "`, `"hyderabad "`). |
| **5. Refunds as Negative Rows** | `10,005` clean `REFUNDED` rows | Separated `status == 'REFUNDED'` rows (`order_id` suffixed with `-R`) and joined back to `DELIVERED` orders via `orig_order_id`. | All 10,005 refunds matched a clean delivered order; prevents double-counting order counts while accurately deducting refunded GMV. |

* **Final Row Reconciliation:** `340,249 raw` → `-3,702 duplicates` → `-900 test` → `-8,661 CANCELLED` → `-10,005 REFUNDED` = **`316,981 clean DELIVERED orders`**.

---

## M2: Unit Economics Breakdown (Since Launch: Weeks 9–16)

Using `cost_sheet.json` (`Net Revenue = 22% * (GMV - Discount) + Delivery Fee`, `Packaging = ₹7/order`, `Night Store Cost = ₹2,300/store/night` across 16 night-enabled stores × 56 nights = `₹2,060,800`) and `cost_rider_by_hour.csv`:

### By Hour Band
| Hour Band (IST) | Orders | Avg GMV | Avg Delivery Fee | Rider Cost | Fixed Store Cost / Order | Contribution Margin / Order |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **00:00–04:00 (Night)** | 29,343 | ₹475.08 | ₹11.58 | ₹58.00 | ₹70.23 | **-₹21.52** *(or -₹24.36 net of refunds)* |
| **06:00–22:00 (Day)** | 129,727 | ₹575.28 | ₹15.00 | ₹34.00 | ₹0.00 | **+₹97.98** |
| **22:00–24:00 (Late Evening)** | 14,656 | ₹575.48 | ₹15.00 | ₹42.00 | ₹0.00 | **+₹90.02** |

### Night Orders by City (00:00–04:00 IST, 4 Night-Enabled Stores per City)
| City | Night Orders | Avg GMV | Variable Margin / Order | Fixed Store Cost / Order | Net Contribution Margin / Order |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Bengaluru** | 10,070 | ₹476.39 | +₹49.39 | ₹51.16 | **-₹1.77** |
| **Mumbai** | 8,973 | ₹474.88 | +₹48.01 | ₹57.42 | **-₹9.41** |
| **Gurugram** | 5,239 | ₹474.12 | +₹47.69 | ₹98.34 | **-₹50.65** |
| **Hyderabad** | 5,061 | ₹473.83 | +₹49.66 | ₹101.80 | **-₹52.14** |

---

## M3: The 12 Business Questions — Answer Table & Code Reference

*(Full reproducible Python code is in `03_clean_data.py` and `04_business_questions.py` in the repository.)*

| # | Business Question | Verified Answer | Exact Code / Query Logic |
| :---: | :--- | :--- | :--- |
| **1** | Delivered orders after cleaning (all 16 weeks) | **316,981** | `len(delivered)` after deduplicating `order_id`, removing `is_test`, and filtering `status == 'DELIVERED'` (`03_clean_data.py`) |
| **2** | Net GMV by city since launch (ranked) | **1. Bengaluru:** ₹32,123,771.74<br>**2. Mumbai:** ₹29,164,027.49<br>**3. Gurugram:** ₹17,017,372.66<br>**4. Hyderabad:** ₹16,815,852.52 | `launch.groupby('city')['net_gmv'].sum().sort_values(ascending=False)` where `net_gmv = gmv - refunded_gmv` (`04_business_questions.py`) |
| **3** | Share of orders since launch that are night orders (%) | **16.89%** (`29,343` / `173,726`) | `launch['is_night'].mean() * 100` for `created_at_ist >= '2026-09-28'` and `hour_ist in [0,1,2,3]` |
| **4** | Average order value (GMV) of night and day orders since launch | **Night:** ₹475.08<br>**Day:** ₹575.30 | `launch.groupby('is_night')['gmv'].mean()` |
| **5** | On-time % (delivered within promised minutes) since launch | **Night:** 80.31%<br>**Day:** 66.58% | `(launch['delivered_minutes'] <= launch['promised_minutes']).groupby(launch['is_night']).mean() * 100` |
| **6** | Contribution margin per order since launch | **Night:** -₹21.52<br>**Day:** +₹97.17 | `(var_margin.sum() - fixed_night_store_cost) / count` including all 16 night-enabled stores × 56 nights (`₹2,060,800`) |
| **7** | City with most negative contribution margin per night order | **Hyderabad** (-₹52.14/order) | `(grp['var_margin'].sum() - (4 * 56 * 2300)) / len(grp)` across night orders per city |
| **8** | Night repeat rate (2+ night orders since launch) | **85.72%** (`7,687` / `8,968` users) | `(night_df.groupby('customer_id')['order_id'].count() >= 2).mean() * 100` |
| **9** | Refund rate (refunded GMV as % of GMV) since launch | **Night:** 2.72%<br>**Day:** 1.81% | `(sub['refunded_gmv'].sum() / sub['gmv'].sum()) * 100` |
| **10** | Duplicate order rows removed | **3,702** (`1,133` exact + `2,569` cross-system) | `raw.duplicated().sum() + df_ist.duplicated(subset=['order_id']).sum()` (`03_clean_data.py`) |
| **11** | Raw rows with timestamps stamped in UTC | **102,224** | `(raw['source_system'] == 'legacy_pos').sum()` (`03_clean_data.py`) |
| **12** | Experiment: night orders per assigned user & % lift | **Free Delivery:** `0.7467` (`15,754` / `21,098`)<br>**Control:** `0.6501` (`13,589` / `20,902`)<br>**Lift:** **+14.85%** | `exp.groupby('experiment_group')['night_orders'].mean()` (`04_business_questions.py`) |

---

## M4: Experiment Readout (Free Delivery vs. Control)

* **Randomization Integrity Check:** Pre-launch (Weeks 1–8) order frequency was balanced (`3.4141` orders/user in Control vs. `3.4076` in Free Delivery), and city distributions matched within `0.5%` across all 4 cities.
* **Post-Launch Outcomes (Weeks 9–16, N = 42,000 assigned users):**
  * **Night Conversion Rate:** Control `21.18%` vs. Free Delivery `21.53%` → **+1.67% lift** (`95% CI: [-0.43%, +1.14%]`, `p = 0.377` — *statistically insignificant*).
  * **Night Order Frequency:** Control `0.6501` vs. Free Delivery `0.7467` → **+14.85% lift** (`95% CI: [+0.0670, +0.1262]`, `p = 1.66e-10`).
  * **Order-Level AOV:** Control `₹474.54` vs. Free Delivery `₹475.54` (*virtually unchanged*).
  * **Variable Margin per Assigned User:** Control `+₹40.30` vs. Free Delivery `+₹27.82` → **-30.96% drop** (`95% CI: [-₹14.16, -₹10.80]`, `p = 5.50e-48`).
* **Novelty Effect Decay:** Weekly lift started at **+36.57% (Week 9)** and **+27.19% (Week 10)**, dropped to **+12.05% (Week 11)**, and hit **-0.03% by Week 16**—proving the subsidy created a temporary spike rather than a permanent habit.

---

## Bonus Analyses Summary
1. **Daytime Halo Effect:** Night Owl users averaged `3.439` daytime orders in Weeks 9–16 vs. `3.437` for non-night users (matching pre-launch baselines of `3.454` vs. `3.399`). Late-night ordering does not increase daytime order frequency.
2. **4-Week Night Demand Forecast (Weeks 17–20):** Using post-novelty steady-state volume (Weeks 12–16: `3,560`, `3,538`, `3,637`, `3,567`, `3,538`), baseline night demand is projected at **~3,540–3,565 orders/week** (~14,210 orders over the next 4 weeks) if operations remain unchanged.
3. **Interactive "Ask the Data" Chat:** Deployed inside Tab 4 of the live Streamlit dashboard.

---

## M7: AI Judgment & Verification Log
* **Where AI Helped:** Accelerated exploratory profiling of the 340K-row schema, vectorized Pandas timestamp shifts (`UTC → IST`), statistical t-test/confidence-interval calculations, and scaffolding the interactive Plotly/Streamlit dashboard.
* **How Outputs Were Verified:** Every metric was cross-checked via standalone audit scripts (`02_deep_audit.py` and `04b_verify_edges.py`) confirming 100% referential integrity (`10,005/10,005` refunds matched to delivered orders; `29,343/29,343` night orders mapped to `night_enabled` stores).
* **One Concrete Place AI Was Wrong (and How I Caught It):** Initial AI-generated cleaning code used standard `df.drop_duplicates()` and mapped city names directly, which (a) missed **2,569 cross-system duplicate orders** logged in both `app` (IST) and `legacy_pos` (UTC) with different timestamp strings, and (b) left **20,608 null cities** due to trailing whitespace (`"bengaluru "`, `"hyderabad "`). Auditing `order_id` uniqueness after IST conversion and inspecting unmapped city strings caught and fixed both bugs before computing final metrics.
