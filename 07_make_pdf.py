from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 6, "Zippto Night Owl Analysis | Parash | https://zippto-night-owl-parash.streamlit.app/", align="R", new_x="LMARGIN", new_y="NEXT")

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")

pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)

def h1(txt):
    pdf.set_font("Helvetica", "B", 15)
    pdf.set_text_color(20, 40, 80)
    pdf.multi_cell(0, 8, txt)
    pdf.ln(1)

def h2(txt):
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(20, 40, 80)
    pdf.multi_cell(0, 7, txt)
    pdf.ln(1)

def body(txt, bold_prefix=""):
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(30, 30, 30)
    if bold_prefix:
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.write(5.2, bold_prefix)
        pdf.set_font("Helvetica", "", 9.5)
    pdf.multi_cell(0, 5.2, txt)
    pdf.ln(1)

def table(headers, rows, col_widths):
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_fill_color(230, 238, 248)
    pdf.set_text_color(20, 40, 80)
    for h, w in zip(headers, col_widths):
        pdf.cell(w, 6.5, h, border=1, fill=True)
    pdf.ln()
    pdf.set_font("Helvetica", "", 8.2)
    pdf.set_text_color(30, 30, 30)
    for r in rows:
        max_lines = max(len(pdf.multi_cell(w, 4.8, str(val), split_only=True)) for val, w in zip(r, col_widths))
        row_h = max_lines * 4.8 + 1.5
        if pdf.get_y() + row_h > 275:
            pdf.add_page()
        x_start, y_start = pdf.get_x(), pdf.get_y()
        for idx, (val, w) in enumerate(zip(r, col_widths)):
            x_curr = x_start + sum(col_widths[:idx])
            pdf.rect(x_curr, y_start, w, row_h)
            pdf.set_xy(x_curr + 1, y_start + 0.8)
            pdf.multi_cell(w - 2, 4.8, str(val))
        pdf.set_xy(x_start, y_start + row_h)
    pdf.ln(2)

# ================= PAGE 1: CFO EXECUTIVE MEMO =================
pdf.add_page()
h1("Zippto Night Owl: CFO Executive Memo (M6)")
body("Chief Financial Officer, Zippto", bold_prefix="TO: ")
body("Parash | Data Analytics (Gen AI Build)", bold_prefix="FROM: ")
body("December 2026 | Live Dashboard: https://zippto-night-owl-parash.streamlit.app/", bold_prefix="DATE & LINK: ")
body("Night Owl (00:00-04:00 IST) Unit Economics & Free-Delivery Experiment Decision", bold_prefix="SUBJECT: ")

h2("Executive Decision")
body("Discontinue the blanket free-delivery subsidy immediately, pause midnight operations in Hyderabad and Gurugram, and retain Night Owl in Bengaluru and Mumbai with a Rs. 25 delivery fee (or Rs. 499+ minimum order threshold for free delivery).")

h2("Three Pieces of Evidence")
body("Across 29,343 post-launch night orders, variable margin (+Rs. 48.71/order) fails to cover the Rs. 2,300/night store operating cost across 16 dark stores (Rs. 2,060,800 over 56 nights = Rs. 70.23/order). Smaller night baskets (Rs. 475.08 AOV vs. Rs. 575.30 day) and peak rider pay (Rs. 58/order vs. Rs. 34 day) compress margins.", bold_prefix="1. Night Orders Burn Cash Overall (-Rs. 21.52 CM/Order vs. +Rs. 97.17 Day): ")
body("Hyderabad (-Rs. 52.14/order) and Gurugram (-Rs. 50.65/order) lack order density (~90-94 orders/night across 4 stores each), pushing fixed store costs above Rs. 98/order. Bengaluru (-Rs. 1.77/order) and Mumbai (-Rs. 9.41/order) are near break-even and become margin-positive (+Rs. 10 to +Rs. 22/order) once the Rs. 25 delivery fee is restored.", bold_prefix="2. Severe City-Level Divergence (Tier-1 Density vs. Cash Drain): ")
body("Waiving delivery fees raised night orders/user by +14.85% overall (0.7467 vs. 0.6501, p = 1.66e-10), but failed to lift new night buyer conversion (21.53% vs. 21.18%, p = 0.377), cut variable margin/order by 40% (+Rs. 37.26 vs. +Rs. 61.99), and decayed from +36.57% lift in Week 9 to -0.03% by Week 16. Night users also show zero daytime order halo (3.439 vs. 3.437 day orders).", bold_prefix="3. Free Delivery Failed on Acquisition, Margin & Retention of Lift: ")

h2("Key Risks & Mitigations")
body("85.72% of night users placed 2+ orders. Mitigation: Keep Night Owl active in Bengaluru and Mumbai (where on-time rate is 80.31% vs. 66.58% day) and offer free delivery only above Rs. 599 AOV.", bold_prefix="- Churn Risk on Heavy Repeaters: ")
body("Pausing dark stores cedes midnight mindshare. Mitigation: Consolidate from 4 stores/city down to 1 central hub store/city before full exit to test higher store utilization.", bold_prefix="- Competitor Share Loss in Hyderabad/Gurugram: ")

# ================= PAGE 2+: FULL TECHNICAL REPORT =================
pdf.add_page()
h1("M1: Data Quality & Cleaning Audit (340,249 -> 316,981 Delivered Orders)")
table(
    ["Issue Identified", "Rows Affected", "Fix Applied & Impact"],
    [
        ["Mixed UTC & IST Timestamps", "102,224 (legacy_pos)", "Shifted legacy_pos ('...Z') by +05:30 to IST; prevented misclassifying midnight orders."],
        ["Exact & Cross-System Dups", "3,702 (1,133 + 2,569)", "Dropped exact dups, converted to IST, prioritized app over legacy_pos, deduped order_id."],
        ["Test Orders", "900 (917 raw)", "Filtered is_test == True (C_TEST_QA) so QA orders do not skew metrics or experiment."],
        ["City Spelling Variants", "13 forms (20,665 spaces)", "Applied strip().lower() and mapped BLR/Bangalore/Bombay/Gurgaon/Hyd -> 4 cities (0 nulls)."],
        ["Refunds as Negative Rows", "10,005 REFUNDED", "Separated '-R' rows and joined via orig_order_id (100% matched delivered orders)."]
    ],
    [48, 38, 104]
)

h1("M2: Unit Economics Breakdown (Since Launch: Weeks 9-16)")
table(
    ["Segment / City", "Orders", "Avg GMV", "Rider Cost", "Store Cost/Ord", "CM / Order"],
    [
        ["00:00-04:00 (Night - All)", "29,343", "Rs. 475.08", "Rs. 58.00", "Rs. 70.23", "-Rs. 21.52"],
        ["06:00-22:00 (Day)", "129,727", "Rs. 575.28", "Rs. 34.00", "Rs. 0.00", "+Rs. 97.98"],
        ["22:00-24:00 (Late Evening)", "14,656", "Rs. 575.48", "Rs. 42.00", "Rs. 0.00", "+Rs. 90.02"],
        ["Night: Bengaluru", "10,070", "Rs. 476.39", "Rs. 58.00", "Rs. 51.16", "-Rs. 1.77"],
        ["Night: Mumbai", "8,973", "Rs. 474.88", "Rs. 58.00", "Rs. 57.42", "-Rs. 9.41"],
        ["Night: Gurugram", "5,239", "Rs. 474.12", "Rs. 58.00", "Rs. 98.34", "-Rs. 50.65"],
        ["Night: Hyderabad", "5,061", "Rs. 473.83", "Rs. 58.00", "Rs. 101.80", "-Rs. 52.14"]
    ],
    [52, 22, 28, 28, 30, 30]
)

h1("M3: The 12 Business Questions - Answer Table & Code Logic")
table(
    ["#", "Question", "Answer", "Code / Query Logic (03 & 04 scripts)"],
    [
        ["1", "Delivered orders (16 wks)", "316,981", "len(delivered) after dedup & is_test filter"],
        ["2", "Net GMV by city (ranked)", "1. BLR 32.12M, 2. MUM 29.16M, 3. GUR 17.02M, 4. HYD 16.82M", "launch.groupby('city')['net_gmv'].sum().sort_values()"],
        ["3", "Night order share (%)", "16.89% (29,343 / 173,726)", "launch['is_night'].mean() * 100 (hours 0-3 IST)"],
        ["4", "AOV (Night vs Day)", "Night: Rs. 475.08 | Day: Rs. 575.30", "launch.groupby('is_night')['gmv'].mean()"],
        ["5", "On-time % (Night vs Day)", "Night: 80.31% | Day: 66.58%", "(delivered_minutes <= promised_minutes).mean()"],
        ["6", "CM/order (Night vs Day)", "Night: -Rs. 21.52 | Day: +Rs. 97.17", "(var_margin.sum() - 2,060,800 store cost) / count"],
        ["7", "Most negative Night city", "Hyderabad (-Rs. 52.14/order)", "(city_var_margin - 4*56*2300) / city_night_orders"],
        ["8", "Night repeat rate (2+)", "85.72% (7,687 / 8,968 users)", "(night_df.groupby('customer_id').size() >= 2).mean()"],
        ["9", "Refund rate (% GMV)", "Night: 2.72% | Day: 1.81%", "refunded_gmv.sum() / gmv.sum() * 100"],
        ["10", "Duplicates removed", "3,702 (1,133 exact + 2,569 cross)", "raw.duplicated().sum() + ist_df.duplicated('order_id')"],
        ["11", "Raw UTC timestamp rows", "102,224", "(raw['source_system'] == 'legacy_pos').sum()"],
        ["12", "Experiment lift (Night/user)", "Free: 0.7467 vs Ctrl: 0.6501 (+14.85%)", "exp.groupby('experiment_group')['night_orders'].mean()"]
    ],
    [10, 46, 58, 76]
)

h1("M4: Experiment Readout, Bonus & M7 AI Judgment")
body("Pre-launch orders (Weeks 1-8) were balanced (3.4141 Ctrl vs. 3.4076 Free Delivery). Post-launch, Free Delivery showed +1.67% conversion lift (p=0.377, NS), +14.85% order frequency lift (95% CI [0.067, 0.126], p=1.66e-10), flat AOV (Rs. 475.54 vs. Rs. 474.54), and -30.96% variable margin/user (p=5.5e-48). Weekly lift decayed from +36.57% (Wk 9) to -0.03% (Wk 16).", bold_prefix="Experiment & Novelty: ")
body("(1) Night users do not order more during the day (3.439 vs. 3.437 day orders). (2) Post-novelty steady-state forecast (Weeks 17-20) is ~3,540-3,565 night orders/week. (3) Live 'Ask the Data' chat is deployed in Tab 4 of the dashboard.", bold_prefix="Bonus Findings: ")
body("AI accelerated schema profiling, UTC->IST shifts, and dashboard code. Every metric was verified via 02_deep_audit.py and 04b_verify_edges.py. One AI mistake caught: initial drop_duplicates() missed 2,569 cross-system app/legacy_pos duplicates and left 20,608 null cities due to trailing spaces; auditing order_id after IST conversion and stripping whitespace fixed both.", bold_prefix="M7 AI Judgment: ")

pdf.output("REPORT.pdf")
print("Generated REPORT.pdf successfully! Pages:", pdf.page_no())
