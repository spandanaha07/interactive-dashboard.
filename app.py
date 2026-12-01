import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Interactive Business Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Interactive Business Dashboard")

st.write(
    "Explore business performance, sales trends, "
    "profitability and important business insights."
)


# GENERATE SAMPLE DATA
@st.cache_data
def generate_data():

    np.random.seed(42)

    regions = [
        "North",
        "South",
        "East",
        "West",
        "Central"
    ]

    categories = [
        "Electronics",
        "Clothing",
        "Furniture",
        "Food"
    ]

    products = [
        "Laptop",
        "Mobile",
        "Headphones",
        "Shirt",
        "Jeans",
        "Chair",
        "Table",
        "Snacks",
        "Beverages"
    ]

    rows = []

    dates = pd.date_range(
        start="2026-01-01",
        periods=180,
        freq="D"
    )

    for i in range(1000):

        sales = np.random.randint(
            500,
            25000
        )

        profit = sales * np.random.uniform(
            0.05,
            0.35
        )

        rows.append({

            "date": np.random.choice(dates),

            "region": np.random.choice(regions),

            "category": np.random.choice(categories),

            "product": np.random.choice(products),

            "sales": sales,

            "profit": round(profit, 2),

            "orders": np.random.randint(1, 15)

        })

    return pd.DataFrame(rows)


# DATA UPLOAD
st.sidebar.header("Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV File",
    type=["csv"]
)

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

    st.sidebar.success("Dataset uploaded!")

else:

    df = generate_data()

    st.sidebar.info("Using sample business data.")


# DATA VALIDATION
required_columns = [
    "date",
    "region",
    "category",
    "product",
    "sales",
    "profit",
    "orders"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:

    st.error(
        "Missing required columns: "
        + ", ".join(missing)
    )

    st.stop()


# DATA CLEANING
df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce"
)

for col in ["sales", "profit", "orders"]:

    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

df = df.dropna(
    subset=required_columns
)

df = df[
    (df["sales"] >= 0)
    & (df["orders"] >= 0)
]

if df.empty:

    st.warning("No valid records available.")

    st.stop()


# SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

regions = sorted(
    df["region"].astype(str).unique()
)

selected_regions = st.sidebar.multiselect(
    "Select Region",
    regions,
    default=regions
)

categories = sorted(
    df["category"].astype(str).unique()
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

min_date = df["date"].min().date()

max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# APPLY FILTERS
filtered_df = df.copy()

filtered_df = filtered_df[
    filtered_df["region"].astype(str).isin(
        selected_regions
    )
]

filtered_df = filtered_df[
    filtered_df["category"].astype(str).isin(
        selected_categories
    )
]

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

    filtered_df = filtered_df[
        (filtered_df["date"].dt.date >= date_range[0])
        & (filtered_df["date"].dt.date <= date_range[1])
    ]

if filtered_df.empty:

    st.warning(
        "No data available for the selected filters."
    )

    st.stop()


# CALCULATE BUSINESS METRICS
total_sales = filtered_df["sales"].sum()

total_profit = filtered_df["profit"].sum()

total_orders = filtered_df["orders"].sum()

average_sales = filtered_df["sales"].mean()

profit_margin = (
    total_profit / total_sales * 100
    if total_sales > 0
    else 0
)

average_order_value = (
    total_sales / total_orders
    if total_orders > 0
    else 0
)


# DISPLAY KPI METRICS
st.subheader("Business Performance Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Sales",
    f"₹{total_sales:,.0f}"
)

col2.metric(
    "Total Profit",
    f"₹{total_profit:,.0f}"
)

col3.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col4.metric(
    "Average Order Value",
    f"₹{average_order_value:,.0f}"
)

col5.metric(
    "Profit Margin",
    f"{profit_margin:.2f}%"
)

st.divider()


# SALES TREND ANALYSIS
st.subheader("📈 Sales Trend Analysis")

daily_sales = (
    filtered_df.groupby(
        filtered_df["date"].dt.date
    )["sales"]
    .sum()
    .reset_index()
)

daily_sales.columns = [
    "Date",
    "Sales"
]

fig1 = px.line(
    daily_sales,
    x="Date",
    y="Sales",
    markers=True,
    title="Daily Sales Performance"
)

st.plotly_chart(
    fig1,
    use_container_width=True
)


# REGIONAL SALES ANALYSIS
st.subheader("🌍 Regional Performance")

region_sales = (
    filtered_df.groupby("region")["sales"]
    .sum()
    .reset_index()
    .sort_values("sales", ascending=False)
)

fig2 = px.bar(
    region_sales,
    x="region",
    y="sales",
    color="region",
    title="Sales by Region"
)

st.plotly_chart(
    fig2,
    use_container_width=True
)


# CATEGORY ANALYSIS
st.subheader("📦 Product Category Analysis")

category_sales = (
    filtered_df.groupby("category")["sales"]
    .sum()
    .reset_index()
)

fig3 = px.pie(
    category_sales,
    names="category",
    values="sales",
    hole=0.4,
    title="Sales Distribution by Category"
)

st.plotly_chart(
    fig3,
    use_container_width=True
)


# PROFIT ANALYSIS
st.subheader("💰 Profit Analysis")

profit_data = (
    filtered_df.groupby("category")["profit"]
    .sum()
    .reset_index()
)

fig4 = px.bar(
    profit_data,
    x="category",
    y="profit",
    color="category",
    title="Profit by Product Category"
)

st.plotly_chart(
    fig4,
    use_container_width=True
)


# TOP PRODUCTS
st.subheader("🏆 Top Performing Products")

product_sales = (
    filtered_df.groupby("product")["sales"]
    .sum()
    .reset_index()
    .sort_values(
        "sales",
        ascending=False
    )
    .head(10)
)

fig5 = px.bar(
    product_sales.sort_values("sales"),
    x="sales",
    y="product",
    orientation="h",
    color="sales",
    title="Top 10 Products by Sales"
)

st.plotly_chart(
    fig5,
    use_container_width=True
)


# ACTIONABLE INSIGHTS
st.divider()

st.subheader("💡 Business Insights")

if not region_sales.empty:

    best_region = region_sales.iloc[0]

    st.write(
        f"1. **Best Performing Region:** "
        f"{best_region['region']} with sales of "
        f"₹{best_region['sales']:,.0f}."
    )


if not category_sales.empty:

    best_category = category_sales.sort_values(
        "sales",
        ascending=False
    ).iloc[0]

    st.write(
        f"2. **Best Selling Category:** "
        f"{best_category['category']}."
    )


if profit_margin < 10:

    st.warning(
        "Profit margin is below 10%. "
        "Review business costs and pricing."
    )

else:

    st.success(
        f"Business profit margin is {profit_margin:.2f}%."
    )


if average_order_value > 0:

    st.write(
        f"3. **Average Order Value:** "
        f"₹{average_order_value:,.2f}."
    )


# DETAILED DATA
st.subheader("📋 Detailed Business Data")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)


# DOWNLOAD DATA
st.download_button(
    label="Download Dashboard Data",
    data=filtered_df.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="business_dashboard_data.csv",
    mime="text/csv"
)


# FINAL MESSAGE
st.divider()

st.success(
    "Interactive Dashboard Generated Successfully!"
)

st.caption(
    "Virtual Works Internship | Task 5"
)
