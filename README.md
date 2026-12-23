# 🦉 Zippto Night Owl: Unit Economics & Experiment Analysis

**Live Interactive Dashboard:** https://streamlit.app  
**Full Report & 1-Page CFO Memo (PDF):** [REPORT.pdf](./REPORT.pdf) | [REPORT.md](./REPORT.md)

---

## Executive Summary
Zippto launched midnight-to-4 AM delivery (`00:00–04:00 IST`) across Bengaluru, Mumbai, Gurugram, and Hyderabad 8 weeks ago, waiving the ₹25 delivery fee for half of users.

* **Bottom Line:** Night orders currently lose **-₹21.52 per order** (vs. **+₹97.17** for day orders) due to ₹2,300/night fixed dark-store costs (`₹2.06M` across 16 stores × 56 nights), ₹58 peak rider pay, and smaller baskets (₹475.08 AOV).
* **City Split:** **Hyderabad (-₹52.14)** and **Gurugram (-₹50.65)** burn heavy cash due to low order density, while **Bengaluru (-₹1.77)** and **Mumbai (-₹9.41)** turn margin-positive once the ₹25 delivery fee is restored.
* **Experiment Verdict:** Free delivery raised night order frequency by **+14.85%** (`p = 1.66e-10`), but failed to move new user conversion (`p = 0.377`), cut variable margin per order by **40%**, and suffered **100% novelty decay** (from `+36.57%` in Week 9 to `-0.03%` in Week 16).

---

## Repository Structure
| File | Purpose |
| :--- | :--- |
| `01_inspect.py` & `02_deep_audit.py` | Raw schema profiling, city spelling audit, UTC/IST check, and refund integrity checks |
| `03_clean_data.py` | M1 cleaning pipeline (`340,249 raw` → `316,981 clean delivered orders`) |
| `04_business_questions.py` & `04b_verify_edges.py` | Reproducible calculations for all 12 business questions (M3) and unit economics (M2) |
| `05_experiment_and_bonus.py` | A/B readout, p-values/95% CIs, novelty decay, daytime halo check, and 4-week forecast |
| `06_prep_dashboard_data.py` | Generates compressed dataset (`dashboard_data/orders_clean.csv.gz`) for cloud deployment |
| `07_make_pdf.py` | Builds formatted `REPORT.pdf` (Page 1: 1-Page CFO Memo; Pages 2–3: Full Technical Report) |
| `app.py` | Live Streamlit dashboard (M5 filters, store drill-down, forecast, and Ask the Data chat) |
| `REPORT.pdf` & `REPORT.md` | 1-Page CFO Memo (M6), full audit tables, 12-question answer key, and AI Judgment (M7) |

---

## Run Locally
```bash
pip install -r requirements.txt
python -m streamlit run app.py
