import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl Analytics", page_icon="🦉", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("dashboard_data/orders_clean.csv.gz")
    stores = pd.read_csv("dashboard_data/stores.csv")
    exp = pd.read_csv("dashboard_data/experiment_assignment.csv")
    return df, stores, exp

df, stores, exp = load_data()

# --- SIDEBAR FILTERS (M5) ---
st.sidebar.title("🦉 Night Owl Filters")
period = st.sidebar.radio("Time Period", ["Since Launch (Weeks 9-16)", "All 16 Weeks", "Pre-Launch (Weeks 1-8)"])
if period == "Since Launch (Weeks 9-16)":
    base_df = df[df["since_launch"]].copy()
elif period == "Pre-Launch (Weeks 1-8)":
    base_df = df[~df["since_launch"]].copy()
else:
    base_df = df.copy()

cities = st.sidebar.multiselect("City", sorted(df["city"].unique()), default=sorted(df["city"].unique()))
hour_bands = st.sidebar.multiselect("Hour Band", sorted(df["hour_band"].unique()), default=sorted(df["hour_band"].unique()))
weeks = st.sidebar.multiselect("Week Number", sorted(base_df["week_num"].unique()), default=sorted(base_df["week_num"].unique()))
exp_groups = st.sidebar.multiselect("Experiment Group", sorted(df["experiment_group"].unique()), default=sorted(df["experiment_group"].unique()))

filtered = base_df[
    (base_df["city"].isin(cities)) &
    (base_df["hour_band"].isin(hour_bands)) &
    (base_df["week_num"].isin(weeks)) &
    (base_df["experiment_group"].isin(exp_groups))
].copy()

# --- HEADER & KPI CARDS (M5) ---
st.title("🦉 Zippto Night Owl: Unit Economics & Experiment Dashboard")
st.caption("Interactive analysis of midnight-to-4 AM delivery (00:00–04:00 IST) across Bengaluru, Mumbai, Gurugram & Hyderabad.")

if len(filtered) == 0:
    st.warning("No orders match your current filter selection. Please adjust the sidebar filters.")
    st.stop()

# Calculate fixed night store cost matching the selected cities, weeks, and night hour band
night_orders_filtered = filtered[filtered["is_night"]]
include_night = "00:00-04:00 (Night)" in hour_bands
night_weeks = [w for w in weeks if w >= 9]
active_night_stores = stores[(stores["city"].isin(cities)) & (stores["night_enabled"])]
fixed_night_cost = len(active_night_stores) * len(night_weeks) * 7 * 2300.0 if include_night else 0.0

total_orders = len(filtered)
total_net_gmv = filtered["net_gmv"].sum()
aov = filtered["gmv"].mean()
cm_per_order = (filtered["var_margin"].sum() - fixed_night_cost) / total_orders
cust_counts = filtered.groupby("customer_id")["order_id"].count()
repeat_rate = (cust_counts >= 2).mean() * 100
on_time_pct = filtered["is_on_time"].mean() * 100

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Net GMV", f"₹{total_net_gmv/1e6:.2f}M")
c3.metric("AOV (Gross GMV)", f"₹{aov:.2f}")
c4.metric("Margin / Order", f"₹{cm_per_order:.2f}")
c5.metric("Repeat Rate (2+)", f"{repeat_rate:.1f}%")
c6.metric("On-Time %", f"{on_time_pct:.1f}%")

# --- TABS FOR DEEP DIVES & BONUS ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Unit Economics & Drill-Down",
    "🧪 A/B Experiment & Novelty",
    "🔮 Bonus: Halo & 4-Week Forecast",
    "💬 Bonus: Ask the Data Chat"
])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Contribution Margin per Order by City")
        city_rows = []
        for city, grp in filtered.groupby("city"):
            c_stores = len(stores[(stores["city"] == city) & (stores["night_enabled"])])
            c_fixed = c_stores * len(night_weeks) * 7 * 2300.0 if include_night else 0.0
            city_cm = (grp["var_margin"].sum() - c_fixed) / len(grp)
            city_rows.append({"City": city, "Orders": len(grp), "Net GMV": grp["net_gmv"].sum(), "CM / Order (INR)": round(city_cm, 2)})
        city_df = pd.DataFrame(city_rows).sort_values("CM / Order (INR)", ascending=False)
        fig_city = px.bar(city_df, x="City", y="CM / Order (INR)", color="CM / Order (INR)", color_continuous_scale="RdYlGn", text_auto=True)
        st.plotly_chart(fig_city, use_container_width=True)

    with col_b:
        st.subheader("Weekly Order Volume Trend")
        wk_df = filtered.groupby(["week_num", "hour_band"])["order_id"].count().reset_index(name="Orders")
        fig_wk = px.line(wk_df, x="week_num", y="Orders", color="hour_band", markers=True)
        st.plotly_chart(fig_wk, use_container_width=True)

    st.subheader("🔍 Store-Level Drill-Down (Select a City)")
    drill_city = st.selectbox("Drill down into stores for:", sorted(filtered["city"].unique()))
    store_sub = filtered[filtered["city"] == drill_city].merge(stores[["store_id", "night_enabled"]], on="store_id", how="left")
    store_tbl = store_sub.groupby(["store_id", "night_enabled"]).agg(
        Orders=("order_id", "count"),
        Net_GMV=("net_gmv", "sum"),
        AOV=("gmv", "mean"),
        Var_Margin_Per_Order=("var_margin", "mean"),
        On_Time_Pct=("is_on_time", lambda s: s.mean() * 100)
    ).reset_index().round(2)
    st.dataframe(store_tbl, use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Free Delivery vs. Control Experiment (Weeks 9–16 Night Orders)")
    post_night = df[(df["since_launch"]) & (df["is_night"])]
    wk_exp = post_night.groupby(["week_num", "experiment_group"])["order_id"].count().reset_index(name="Night_Orders")
    wk_exp["Assigned_Users"] = wk_exp["experiment_group"].map({"control": 20902, "free_delivery": 21098})
    wk_exp["Orders_Per_User"] = wk_exp["Night_Orders"] / wk_exp["Assigned_Users"]
    fig_exp = px.line(wk_exp, x="week_num", y="Orders_Per_User", color="experiment_group", markers=True,
                      title="Novelty Effect Decay: Weekly Night Orders per Assigned User (Weeks 9–16)")
    st.plotly_chart(fig_exp, use_container_width=True)
    st.info("**Key Finding:** Free delivery drove a **+36.6% lift in Week 9**, which decayed steadily to **-0.03% by Week 16**—while cutting variable margin per night order from **+₹61.99** to **+₹37.26**.")

with tab3:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Bonus 1: Do Night Users Order More During the Day?")
        post_all = df[df["since_launch"]]
        night_user_set = set(post_all[post_all["is_night"]]["customer_id"].unique())
        day_counts = post_all[~post_all["is_night"]].groupby("customer_id")["order_id"].count()
        halo_df = exp[["customer_id"]].copy()
        halo_df["User Segment"] = np.where(halo_df["customer_id"].isin(night_user_set), "Night Owl User", "Day-Only / Non-Night User")
        halo_df["Day Orders (Weeks 9-16)"] = halo_df["customer_id"].map(day_counts).fillna(0)
        summary_halo = halo_df.groupby("User Segment")["Day Orders (Weeks 9-16)"].mean().reset_index().round(3)
        st.dataframe(summary_halo, use_container_width=True, hide_index=True)
        st.write("**Conclusion:** No daytime halo effect (`3.439` vs `3.437` daytime orders). Night demand is incremental, not a daytime habit builder.")

    with col2:
        st.subheader("Bonus 2: 4-Week Night Demand Forecast (Weeks 17–20)")
        hist_night = df[(df["since_launch"]) & (df["is_night"])].groupby("week_num")["order_id"].count().reset_index(name="Night_Orders")
        # Post-novelty steady-state trend (Weeks 12-16)
        steady = hist_night[hist_night["week_num"] >= 12]
        slope, intercept = np.polyfit(steady["week_num"], steady["Night_Orders"], 1)
        forecast_rows = [{"week_num": w, "Night_Orders": round(slope * w + intercept), "Type": "Forecast"} for w in range(17, 21)]
        hist_night["Type"] = "Actual"
        fc_df = pd.concat([hist_night, pd.DataFrame(forecast_rows)], ignore_index=True)
        fig_fc = px.line(fc_df, x="week_num", y="Night_Orders", color="Type", markers=True,
                         title="Actual (Weeks 9-16) vs. Projected Night Orders (Weeks 17-20)")
        st.plotly_chart(fig_fc, use_container_width=True)

with tab4:
    st.subheader("💬 Ask the Data (Interactive Q&A)")
    st.write("Ask a question about Zippto Night Owl metrics, cities, unit economics, or the A/B experiment:")
    sample_q = st.selectbox("Or pick a quick question:", [
        "Which city loses the most money at night?",
        "Are night orders profitable overall?",
        "Did free delivery work in the experiment?",
        "What is the night repeat rate and on-time percentage?",
        "How many duplicates and UTC rows were cleaned?"
    ])
    user_q = st.text_input("Your question:", value=sample_q)
    q = user_q.lower()

    if "city" in q or "lose" in q or "hyderabad" in q or "bengaluru" in q:
        st.success("**Hyderabad** has the most negative contribution margin at **-₹52.14 per night order** (5,061 orders), followed closely by **Gurugram (-₹50.65)**. **Mumbai (-₹9.41)** and **Bengaluru (-₹1.77)** are near break-even due to higher order density spreading the ₹2,300/night store fixed cost.")
    elif "profit" in q or "margin" in q or "money" in q:
        st.error("**Night orders are currently losing money:** Contribution margin is **-₹21.52 per night order** (vs **+₹97.17** for day orders). Fixed store costs (₹70.23/order across 16 stores × 56 nights = ₹2.06M), ₹58 rider pay, lower AOV (₹475 vs ₹575), and waived delivery fees outweigh the 22% product margin.")
    elif "experiment" in q or "free" in q or "lift" in q or "novelty" in q:
        st.warning("Free delivery increased night orders per user by **+14.85%** overall (`0.7467` vs `0.6501`, `p = 1.66e-10`), **but**: (1) user conversion did not significantly move (`+1.67%`, `p = 0.377`), (2) the lift was a **novelty spike** that decayed from **+36.6% in Week 9** to **-0.03% in Week 16**, and (3) it reduced variable margin per order from **+₹61.99 to +₹37.26**.")
    elif "repeat" in q or "time" in q or "habit" in q:
        st.info("Since launch, **85.72%** of night customers placed 2+ night orders (strong retention), and night **on-time delivery is 80.31%** (beating day's **66.58%** due to zero midnight traffic). However, night users do **not** order more during the day (`3.439` vs `3.437` daytime orders).")
    elif "clean" in q or "duplicate" in q or "utc" in q:
        st.info("From **340,249 raw rows**, we removed **3,702 duplicates** (`1,133` exact + `2,569` cross-system `app`/`legacy_pos` duplicates) and **900 test orders**, converted **102,224 UTC timestamps** (`legacy_pos`) to IST (+5:30), standardized 13 city spelling variants, and linked **10,005 `-R` refund rows**—leaving **316,981 clean delivered orders**.")
    else:
        st.info("Try asking about **city profitability**, **overall contribution margin**, **A/B test lift & novelty**, **repeat & on-time rates**, or **data cleaning counts**!")

# --- EXPANDER: 12 BUSINESS QUESTIONS QUICK REFERENCE (M3) ---
with st.expander("📋 Quick Reference: All 12 Business Questions & Verified Answers (M3)"):
    q_table = pd.DataFrame([
        ("Q1", "Delivered orders after cleaning (all 16 weeks)", "316,981"),
        ("Q2", "Net GMV by city since launch (ranked)", "1. Bengaluru (₹32.12M), 2. Mumbai (₹29.16M), 3. Gurugram (₹17.02M), 4. Hyderabad (₹16.82M)"),
        ("Q3", "Share of orders since launch that are night orders (%)", "16.89% (29,343 night / 173,726 total)"),
        ("Q4", "Average order value (GMV) since launch", "Night: ₹475.08 | Day: ₹575.30"),
        ("Q5", "On-time % (delivered within promised minutes)", "Night: 80.31% | Day: 66.58%"),
        ("Q6", "Contribution margin per order since launch", "Night: -₹21.52 | Day: +₹97.17"),
        ("Q7", "City with most negative night contribution margin", "Hyderabad (-₹52.14 / order)"),
        ("Q8", "Night repeat rate (2+ night orders since launch)", "85.72% (7,687 / 8,968 night customers)"),
        ("Q9", "Refund rate (refunded GMV as % of GMV)", "Night: 2.72% | Day: 1.81%"),
        ("Q10", "Duplicate order rows removed", "3,702 (1,133 exact + 2,569 cross-system)"),
        ("Q11", "Raw rows with timestamps stamped in UTC", "102,224 (legacy_pos)"),
        ("Q12", "Experiment: night orders per assigned user & % lift", "Free Delivery: 0.7467 vs Control: 0.6501 (+14.85% lift)")
    ], columns=["#", "Business Question", "Verified Answer"])
    st.dataframe(q_table, use_container_width=True, hide_index=True)
