# 🦉 Zippto Night Owl: Unit Economics & Experiment Analysis

**Live Interactive Dashboard:** [Zippto Night Owl Dashboard](https://zippto-night-owl-parash.streamlit.app/)  
**Full Report & 1-Page CFO Memo (PDF):** [REPORT.pdf](./REPORT.pdf) | [REPORT.md](./REPORT.md)

---

## Executive Summary

Zippto launched its midnight-to-4 AM delivery service (`00:00–04:00 IST`) across Bengaluru, Mumbai, Gurugram, and Hyderabad eight weeks ago, waiving the ₹25 delivery fee for 50% of users.

### Key Findings

- **Bottom Line:** Night orders currently lose **₹21.52 per order**, compared with **+₹97.17 for daytime orders**. The primary cost drivers are ₹2,300/night in fixed dark-store operating costs, ₹58 peak rider payouts, and smaller average order values (₹475.08 AOV).

- **City-Level Profitability:** Hyderabad (**-₹52.14/order**) and Gurugram (**-₹50.65/order**) generate significant losses due to insufficient order density. Bengaluru (**-₹1.77/order**) and Mumbai (**-₹9.41/order**) become contribution-margin positive when the ₹25 delivery fee is restored.

- **Experiment Verdict:** Free delivery increased night order frequency by **14.85%** (`p = 1.66e-10`), but did not significantly improve new-user conversion (`p = 0.377`). It reduced variable margin per order by approximately 40%, while the promotional lift faded almost entirely over eight weeks—from **+36.57% in Week 9 to -0.03% in Week 16**.

### Strategic Takeaway

The data supports a targeted, city-level approach rather than a blanket midnight-delivery subsidy. Restore delivery fees where demand supports positive contribution margins, address low order density in loss-making cities, and avoid relying on free delivery as a sustainable acquisition strategy.

---

## Repository Structure

| File | Purpose |
| :--- | :--- |
| `01_inspect.py` & `02_deep_audit.py` | Raw schema profiling, city spelling audit, UTC/IST validation, and refund integrity checks. |
| `03_clean_data.py` | M1 data-cleaning pipeline (`340,249 raw` → `316,981 clean delivered orders`). |
| `04_business_questions.py` & `04b_verify_edges.py` | Reproducible calculations for all 12 business questions (M3) and unit economics (M2). |
| `05_experiment_and_bonus.py` | A/B experiment analysis, p-values, 95% confidence intervals, novelty decay, daytime halo analysis, and four-week forecast. |
| `06_prep_dashboard_data.py` | Generates the compressed dataset (`dashboard_data/orders_clean.csv.gz`) for cloud deployment. |
| `07_make_pdf.py` | Generates the formatted `REPORT.pdf` (Page 1: CFO Memo; Pages 2–3: Full Technical Report). |
| `app.py` | Interactive Streamlit dashboard featuring M5 filters, store-level drill-downs, forecasts, and an Ask the Data chat interface. |
| `REPORT.pdf` & `REPORT.md` | Final deliverables containing the CFO Memo (M6), audit tables, 12-question answer key, and AI Judgment (M7). |

---

## Run Locally

Clone the repository and install the dependencies:

```bash
pip install -r requirements.txt
```

Launch the Streamlit dashboard:

```bash
python -m streamlit run app.py
```

---

## Key Methodology & Analytical Highlights

### 1. Cross-System Deduplication (`03_clean_data.py`)

Converting `legacy_pos` UTC timestamps to IST (`UTC+05:30`) **before deduplicating on `order_id`** uncovered:

- 2,569 hidden cross-system duplicates.
- 1,133 exact row duplicates.
- **3,702 total duplicate records identified.**

This prevented duplicate orders from distorting the unit economics and experiment results.

### 2. Full Fixed-Cost Allocation (`04_business_questions.py`)

Night contribution margin (**-₹21.52/order**) includes the complete operating cost of all 16 night-enabled dark stores:

- Fixed operating cost: ₹2,300 per store per night.
- Operating period: 56 nights.
- Total fixed cost: **₹2,060,800**.
- Allocated fixed cost: **₹70.23 per order**.

Importantly, the calculation includes zero-order store-nights, ensuring that unused operating capacity is not excluded from the economics.

### 3. Novelty Decay & Margin Trade-Off (`05_experiment_and_bonus.py`)

The free-delivery experiment demonstrated a meaningful short-term behavioral response, but its long-term economics were unfavorable:

- **+14.85%** increase in night order frequency.
- **+36.57%** promotional lift in Week 9.
- **-0.03%** promotional lift by Week 16.
- **p = 0.377:** No statistically significant improvement in new-user conversion.
- **-30.96%:** Variable margin per user.

The findings highlight the distinction between generating incremental transactions and creating sustainable incremental profitability.

---

## Final Recommendation

**Optimize for profitable night-time demand, not subsidized order volume.**

1. Restore the ₹25 delivery fee where city-level economics support it.
2. Prioritize order-density improvements in Hyderabad and Gurugram before expanding night operations.
3. Retire blanket free-delivery subsidies given the observed novelty decay and margin erosion.
4. Monitor contribution margin, order density, rider costs, and incremental customer behavior through the interactive dashboard.

The objective is to turn Zippto Night Owl from a promotional growth experiment into a sustainable, contribution-positive delivery operation.