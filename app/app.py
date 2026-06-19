import streamlit as st
import pandas as pd
import os
import streamlit.components.v1 as components
import plotly.express as px

st.set_page_config(
    page_title="Revenue Optimization System",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

@st.cache_data
def load_data():
    recommendations = pd.read_csv(os.path.join(OUTPUT_DIR, "product_recommendations.csv"))
    dashboard_summary = pd.read_csv(os.path.join(OUTPUT_DIR, "dashboard_summary.csv"))
    product_summary = pd.read_csv(os.path.join(OUTPUT_DIR, "product_summary_eda.csv"))
    competitor_benchmark = pd.read_csv(os.path.join(OUTPUT_DIR, "competitor_benchmark_eda.csv"))
    pricing_eda = pd.read_csv(os.path.join(OUTPUT_DIR, "pricing_eda_data.csv"))
    ml_df = pd.read_csv(os.path.join(OUTPUT_DIR, "pricing_ml_data.csv"))
    return recommendations, dashboard_summary, product_summary, competitor_benchmark, pricing_eda,ml_df

recommendations_df, dashboard_summary_df, product_summary_df, competitor_df, pricing_df,ml_df = load_data()

# ---------------- CSS ----------------
st.markdown("""
<style>
.stApp {
    background-color: #050505;
    color: #f5f5f5;
}

.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

.main-title {
    font-size: 30px;
    font-weight: 800;
    margin-bottom: 4px;
}

.badge {
    display: inline-block;
    padding: 6px 14px;
    border-radius: 14px;
    background: #1f3b5f;
    color: #b9d7ff;
    font-size: 14px;
    margin-left: 10px;
}

.live-badge {
    background: #e7f8df;
    color: #2d6b1f;
}

.card {
    background: #242421;
    border: 1px solid #3a3a36;
    border-radius: 12px;
    padding: 20px;
    min-height: 120px;
}

.metric-label {
    color: #bdbdbd;
    font-size: 15px;
}

.metric-value {
    color: #ffffff;
    font-size: 32px;
    font-weight: 700;
    margin-top: 8px;
}

.metric-sub {
    color: #bdbdbd;
    font-size: 15px;
}

.positive {
    color: #3f8f22;
}

.negative {
    color: #d33f3f;
}

.section-title {
    font-size: 18px;
    font-weight: 700;
    margin-top: 28px;
    margin-bottom: 14px;
}

div[data-baseweb="select"] > div {
    background-color: #2a2a27;
    color: white;
    border-radius: 8px;
}

.stButton > button {
    background: #050505;
    color: white;
    border: 2px solid white;
    border-radius: 8px;
    padding: 8px 22px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# ---------------- Header ----------------
left, right = st.columns([3, 1])

with left:
    st.markdown('<div class="main-title">● Revenue Optimization System</div>', unsafe_allow_html=True)

with right:
    st.markdown(
        '<span class="badge live-badge">Live</span><span class="badge">ML Model v2.1</span>',
        unsafe_allow_html=True
    )

# ---------------- Filters ----------------
st.markdown('<div class="section-title">Filter by</div>', unsafe_allow_html=True)

categories = ["All Categories"] + sorted(recommendations_df["product_category_name"].dropna().unique().tolist())
selected_category = st.selectbox("Category", categories, label_visibility="collapsed")

filtered_reco = recommendations_df.copy()

if selected_category != "All Categories":
    filtered_reco = filtered_reco[filtered_reco["product_category_name"] == selected_category]

products = ["All Products"] + sorted(filtered_reco["product_id"].dropna().unique().tolist())
selected_product = st.selectbox("Product", products, label_visibility="collapsed")

if selected_product != "All Products":
    filtered_reco = filtered_reco[filtered_reco["product_id"] == selected_product]

st.button("Optimize ↗")

# ---------------- Selected Row ----------------
if filtered_reco.empty:
    st.warning("No data available for selected filters.")
    st.stop()

selected_row = filtered_reco.iloc[0]

product_id = selected_row["product_id"]

ml_product_df = ml_df[ml_df["product_id"] == product_id]

if not ml_product_df.empty and "lag_price" in ml_product_df.columns:
    lag_price = ml_product_df.iloc[-1]["lag_price"]
else:
    lag_price = selected_row["current_price"]

display_lag_price = round(lag_price)

product_summary_row = product_summary_df[product_summary_df["product_id"] == product_id]

if not product_summary_row.empty:
    product_score = product_summary_row.iloc[0]["avg_product_score"]
else:
    product_score = 0

if not product_summary_row.empty:
    product_score = product_summary_row.iloc[0]["avg_product_score"]
    actual_current_demand = product_summary_row.iloc[0]["total_qty"]
    actual_current_revenue = product_summary_row.iloc[0]["total_revenue"]
else:
    product_score = 0
    actual_current_demand = selected_row["current_expected_qty"]
    actual_current_revenue = selected_row["current_expected_revenue"]

price_change = selected_row["price_change"]

price_arrow = "▲" if price_change > 0 else "▼"
price_color = "#3fa535" if price_change > 0 else "#d64545"

demand_change_pct = (
    (
        selected_row["expected_qty"]
        - selected_row["current_expected_qty"]
    )
    /
    selected_row["current_expected_qty"]
) * 100

demand_arrow = "▲" if demand_change_pct > 0 else "▼"
demand_color = "#3fa535" if demand_change_pct > 0 else "#d64545"


uplift = selected_row["revenue_uplift_pct"]

uplift_arrow = "▲" if uplift > 0 else "▼"
uplift_color = "#3fa535" if uplift > 0 else "#d64545"

display_current_price = round(selected_row["current_price"])
display_recommended_price = round(selected_row["recommended_price"])
display_price_change = display_recommended_price - display_current_price

price_arrow = "▲" if display_price_change > 0 else "▼"
price_color = "#3fa535" if display_price_change > 0 else "#d64545"

# ---------------- KPI Cards: Current State ----------------
# ---------------- KPI Cards: Current Monthly Forecast ----------------
st.markdown(
    '<div class="section-title">CURRENT MONTH FORECAST - IF PRICE IS UNCHANGED</div>',
    unsafe_allow_html=True
)

k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="card">
        <div class="metric-label">Current Price</div>
        <div class="metric-value">£{display_current_price:,.0f}</div>
        <div class="metric-sub">Existing unit price</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="card">
        <div class="metric-label">Recommended Price</div>
        <div class="metric-value">£{display_recommended_price:,.0f}</div>
        <div style="color:{price_color};font-size:16px;margin-top:10px;">
            {price_arrow} {price_arrow} £{abs(display_price_change):,.0f} change
        </div>
    </div>
    """, unsafe_allow_html=True)


with k3:
    st.markdown(f"""
    <div class="card">
        <div class="metric-label">Forecast Demand</div>
        <div class="metric-value">{selected_row['expected_qty']:,.1f}</div>
        <div style="color:{demand_color};font-size:16px;margin-top:10px;">
            {demand_arrow} {abs(demand_change_pct):.1f}% units
        </div>
    </div>
    """, unsafe_allow_html=True)


with k4:
    st.markdown(f"""
    <div class="card">
        <div class="metric-label">Forecast Revenue</div>
        <div class="metric-value">£{selected_row['expected_revenue']:,.0f}</div>
        <div style="color:{uplift_color};font-size:16px;margin-top:10px;">
            {uplift_arrow} {abs(uplift):.1f}% uplift
        </div>
    </div>
    """, unsafe_allow_html=True)
    
# ---------------- Price Recommendation + Competitor Benchmark ----------------

left_col, right_col = st.columns([1, 1])

with left_col:
    st.markdown('<div class="section-title">Recommended Price</div>', unsafe_allow_html=True)

    html = f"""
    <div style="background:#242421;border:1px solid #3a3a36;border-radius:12px;padding:24px;height:360px;color:white;">
        <div style="background:#eeecff;border-radius:10px;padding:20px;margin-bottom:16px;">
            <div style="color:#5f50c7;font-size:15px;">Recommended Price</div>
            <div style="color:#3f3599;font-size:36px;font-weight:800;">£{display_recommended_price:,.0f}</div>
            <div style="color:#5f50c7;font-size:16px;">Projected revenue uplift +{selected_row['revenue_uplift_pct']:.1f}%</div>
        </div>

        <div style="display:flex;gap:12px;margin-bottom:18px;">
            <div style="background:#1d1d1b;border-radius:10px;padding:14px;flex:1;">
                <div style="color:#bdbdbd;font-size:14px;">Price change</div>
                <div style="font-size:20px;font-weight:700;">£{abs(display_price_change):,.0f} change</div>
            </div>
            
        </div>

        <div style="background:#e7f8df;color:#2d6b1f;padding:10px 18px;border-radius:20px;display:inline-block;font-weight:700;">
            Action: {selected_row['action']}
        </div>

        <div style="color:#bdbdbd;font-size:13px;margin-top:14px;">
            Forecast values are model estimates to maximize the revenue.
        </div>
    </div>
    """

    components.html(html, height=390)


with right_col:
    st.markdown('<div class="section-title">Competitor benchmarks</div>', unsafe_allow_html=True)

    comp_row_df = competitor_df[competitor_df["product_id"] == product_id]

    if not comp_row_df.empty:
        comp_row = comp_row_df.iloc[0]

        benchmark_data = [
            ("You", comp_row["unit_price"], "#6c5ce7"),
            ("Comp 1", comp_row["comp_1"], "#9de0d1"),
            ("Comp 2", comp_row["comp_2"], "#9de0d1"),
            ("Comp 3", comp_row["comp_3"], "#9de0d1"),
        ]

        max_price = max([x[1] for x in benchmark_data])

        bars_html = ""

        for name, price, color in benchmark_data:
            width = (price / max_price) * 100 if max_price else 0
            bars_html += f"""
            <div style="display:flex;align-items:center;margin-bottom:14px;">
                <div style="width:80px;color:#cfcfcf;">{name}</div>
                <div style="flex:1;background:#1b1b19;border-radius:10px;height:10px;margin-right:12px;">
                    <div style="width:{width:.1f}%;background:{color};height:10px;border-radius:10px;"></div>
                </div>
                <div style="width:80px;text-align:right;color:#ffffff;">₹{price:,.0f}</div>
            </div>
            """

        html = f"""
        <div style="background:#242421;border:1px solid #3a3a36;border-radius:12px;padding:24px;height:360px;color:white;">
            <div style="font-size:15px;color:#bdbdbd;margin-bottom:22px;">
                Compare your price against competitor pricing.
            </div>

            {bars_html}

            <hr style="border:0.5px solid #3a3a36;margin:22px 0;">

            <div style="color:#bdbdbd;">Average competitor price</div>
            <div style="font-size:26px;font-weight:800;">₹{comp_row['competitor_avg_price']:,.0f}</div>
            <div style="color:#bdbdbd;margin-top:8px;">Price gap: ₹{comp_row['price_gap']:,.0f}</div>
        </div>
        """

        components.html(html, height=390)
# ---------------- Revenue by Month + Product Recommendations ----------------

st.markdown("<br>", unsafe_allow_html=True)

left_col, right_col = st.columns([1, 1])

# Prepare monthly revenue
monthly_df = pricing_df.copy()

if "month_year" in monthly_df.columns:
    monthly_df["month_year"] = pd.to_datetime(monthly_df["month_year"], errors="coerce")
    monthly_df["month_label"] = monthly_df["month_year"].dt.strftime("%b")
else:
    monthly_df["month_label"] = monthly_df["month"].astype(str)

if selected_category != "All Categories":
    monthly_df = monthly_df[monthly_df["product_category_name"] == selected_category]

if selected_product != "All Products":
    monthly_df = monthly_df[monthly_df["product_id"] == selected_product]

if "total_price" in monthly_df.columns:
    revenue_col = "total_price"
elif "revenue" in monthly_df.columns:
    revenue_col = "revenue"
else:
    monthly_df["calculated_revenue"] = monthly_df["unit_price"] * monthly_df["qty"]
    revenue_col = "calculated_revenue"

revenue_month = (
    monthly_df.groupby("month_label")[revenue_col]
    .sum()
    .reset_index()
)

month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
revenue_month["month_label"] = pd.Categorical(revenue_month["month_label"], categories=month_order, ordered=True)
revenue_month = revenue_month.sort_values("month_label")


with left_col:
    st.markdown('<div class="section-title">AI Insights</div>', unsafe_allow_html=True)

    action = selected_row["action"]
    price_gap_value = comp_row["price_gap"] if "comp_row" in locals() else 0

    if action == "Increase Price":
        insight_1 = "Price increase opportunity detected"
        insight_1_text = "The model suggests that revenue can improve even after a controlled price increase."
    elif action == "Reduce Price":
        insight_1 = "Price reduction opportunity detected"
        insight_1_text = "The model suggests that reducing price can improve demand and revenue."
    else:
        insight_1 = "Stable pricing detected"
        insight_1_text = "The model does not find strong benefit in changing price."

    if price_gap_value < 0:
        competitor_text = "Your price is below competitor average, indicating room for price increase."
    elif price_gap_value > 0:
        competitor_text = "Your price is above competitor average, so price reduction may improve competitiveness."
    else:
        competitor_text = "Your price is close to competitor average."

    components.html(f"""
    <div style="background:#242421;border:1px solid #3a3a36;border-radius:12px;padding:24px;height:310px;color:white;">
        <div style="display:flex;gap:14px;margin-bottom:22px;">
            <div style="background:#eeecff;color:#5f50c7;border-radius:10px;padding:10px;">AI</div>
            <div>
                <div style="font-weight:800;font-size:17px;">{insight_1}</div>
                <div style="color:#bdbdbd;font-size:14px;">{insight_1_text}</div>
            </div>
        </div>

        <div style="display:flex;gap:14px;margin-bottom:22px;">
            <div style="background:#eeecff;color:#5f50c7;border-radius:10px;padding:10px;">AI</div>
            <div>
                <div style="font-weight:800;font-size:17px;">Competitor benchmark insight</div>
                <div style="color:#bdbdbd;font-size:14px;">{competitor_text}</div>
            </div>
        </div>

        <div style="display:flex;gap:14px;">
            <div style="background:#eeecff;color:#5f50c7;border-radius:10px;padding:10px;">AI</div>
            <div>
                <div style="font-weight:800;font-size:17px;">Monthly revenue optimization</div>
                <div style="color:#bdbdbd;font-size:14px;">The recommendation is based on forecast demand and revenue for the selected product-month.</div>
            </div>
        </div>
    </div>
    """, height=335)


with right_col:
    st.markdown('<div class="section-title">Optimization Summary</div>', unsafe_allow_html=True)

    summary = dashboard_summary_df.iloc[0]

    components.html(f"""
    <div style="background:#242421;border:1px solid #3a3a36;border-radius:12px;padding:24px;height:310px;color:white;">
        <div style="display:flex;justify-content:space-between;margin-bottom:14px;">
            <span style="color:#bdbdbd;">Products analyzed</span>
            <b>{int(summary['total_products_analyzed'])}</b>
        </div>
        <hr style="border:0.5px solid #3a3a36;">

        <div style="display:flex;justify-content:space-between;margin:14px 0;">
            <span style="color:#bdbdbd;">Reduce price</span>
            <span style="background:#e7f8df;color:#2d6b1f;border-radius:14px;padding:3px 12px;">
                {int(summary['products_requiring_price_reduction'])} products
            </span>
        </div>

        <div style="display:flex;justify-content:space-between;margin:14px 0;">
            <span style="color:#bdbdbd;">Increase price</span>
            <span style="background:#eeecff;color:#3f3599;border-radius:14px;padding:3px 12px;">
                {int(summary['products_requiring_price_increase'])} products
            </span>
        </div>

        <div style="display:flex;justify-content:space-between;margin:14px 0;">
            <span style="color:#bdbdbd;">Hold price</span>
            <span style="background:#fff3df;color:#7a4b00;border-radius:14px;padding:3px 12px;">
                {int(summary['products_hold_price'])} products
            </span>
        </div>

        <hr style="border:0.5px solid #3a3a36;">

        <div style="display:flex;justify-content:space-between;margin-top:14px;">
            <span style="color:#bdbdbd;">Avg revenue uplift</span>
            <b style="color:#3fa535;">+{summary['avg_revenue_uplift_pct']:.1f}%</b>
        </div>

        <div style="display:flex;justify-content:space-between;margin-top:14px;">
            <span style="color:#bdbdbd;">Max revenue uplift</span>
            <b style="color:#3fa535;">+{summary['max_revenue_uplift_pct']:.1f}%</b>
        </div>
    </div>
    """, height=335)

# ---------------- Revenue by Month Chart ----------------

st.markdown('<div class="section-title">Revenue by Month</div>', unsafe_allow_html=True)

fig = px.bar(
    revenue_month,
    x="month_label",
    y=revenue_col,
    text=revenue_col
)

fig.update_traces(
    texttemplate="£%{text:,.0f}",
    textposition="outside"
)

fig.update_layout(
    height=350,
    paper_bgcolor="#242421",
    plot_bgcolor="#242421",
    font_color="white",
    xaxis_title="Month",
    yaxis_title="Revenue",
    margin=dict(l=20, r=20, t=30, b=20)
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- Product-level recommendation table ----------------
st.markdown('<div class="section-title">Product-level recommendations</div>', unsafe_allow_html=True)

table_df = filtered_reco[
    [
        "product_id",
        "current_price",
        "recommended_price",
        "revenue_uplift_pct",
        "action"
    ]
].copy()

table_df.columns = [
    "Product",
    "Current",
    "Optimal",
    "Uplift %",
    "Action"
]

st.dataframe(table_df, use_container_width=True, hide_index=True)