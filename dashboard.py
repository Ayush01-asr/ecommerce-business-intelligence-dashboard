import plotly.express as px
import streamlit as st
import pandas as pd

# -----------------------------
# Page Configuration
# -----------------------------

st.set_page_config(
    page_title="AI Powered Ecommerce Dashboard",
    page_icon="📊",
    layout="wide"
)

# -----------------------------
# Dashboard Title
# -----------------------------


st.title("📊 Interactive Business Intelligence Dashboard for E-Commerce Analytics")

st.caption(
    "Interactive Business Intelligence Dashboard built using Python, Pandas, Streamlit, Plotly and SQLite."
)

st.markdown("""
Analyze **100K+ e-commerce orders** to uncover insights about revenue, customer behavior,
payment preferences, product performance and delivery efficiency.

Use the filters in the sidebar to explore the data interactively.
""")

st.markdown("---")

# -----------------------------
# Load Dataset
# -----------------------------

df = pd.read_csv("output/cleaned_ecommerce_data.csv")

df["order_purchase_timestamp"] = pd.to_datetime(
    df["order_purchase_timestamp"]
)

df["Order_Month"] = (
    df["order_purchase_timestamp"]
).dt.month_name()




# -----------------------------
# Sidebar Filters
# -----------------------------

year = st.sidebar.multiselect(
    "Select Year",
    options=df["Order_Year"].dropna().unique(),
    default=df["Order_Year"].dropna().unique()
)

state = st.sidebar.multiselect(
    "Select State",
    options=df["customer_state"].dropna().unique(),
    default=df["customer_state"].dropna().unique()
)

category = st.sidebar.multiselect(
    "Select Product Category",
    options=sorted(df["product_category_name_english"].dropna().unique()),
    default=sorted(df["product_category_name_english"].dropna().unique())
)

payment = st.sidebar.multiselect(
    "Select Payment Method",
    options=sorted(df["payment_type"].dropna().unique()),
    default=sorted(df["payment_type"].dropna().unique())
)

filtered_df = df[
    (df["Order_Year"].isin(year))
    & (df["customer_state"].isin(state))
    & (df["product_category_name_english"].isin(category))
    & (df["payment_type"].isin(payment))
]

if filtered_df.empty:
    st.warning("No data found for the selected filters.")
    st.stop()

#KPI CARDS

st.markdown("---")

row1col1, row1col2, row1col3 = st.columns(3)

row2col1, row2col2, row2col3 = st.columns(3)

# -----------------------------
# KPI ROW 1
# -----------------------------

with row1col1:
    st.metric(
        "💰 Total Revenue",
        f"₹ {filtered_df['payment_value'].sum():,.0f}"
    )

with row1col2:
    st.metric(
        "🛒 Total Orders",
        filtered_df["order_id"].nunique()
    )

with row1col3:
    st.metric(
        "👥 Total Customers",
        filtered_df["customer_unique_id"].nunique()
    )

# -----------------------------
# KPI ROW 2
# -----------------------------

with row2col1:
    st.metric(
        "⭐ Average Rating",
        f"{filtered_df['review_score'].mean():.2f}"
    )

with row2col2:
    st.metric(
        "🚚 Avg Delivery",
        f"{filtered_df['Delivery_Days'].mean():.1f} Days"
    )

with row2col3:
    st.metric(
        "⏰ Late Delivery %",
        f"{filtered_df['Late_Delivery'].mean()*100:.1f}%"
    )

# -----------------------------
# CHARTS
# -----------------------------

st.markdown("---")

left, right = st.columns(2)

monthly_sales = (
    filtered_df
    .groupby(
        ["Month_Number", "Order_Month"],
        as_index=False
    )["payment_value"]
    .sum()
    .sort_values("Month_Number")
)

fig = px.line(
    monthly_sales,
    x="Order_Month",
    y="payment_value",
    markers=True,
    title="📈 Monthly Revenue Trend"
)

fig.update_traces(
    line=dict(width=4),
    marker=dict(size=9)
)

fig.update_layout(
    title_x=0.25
)

left.plotly_chart(
    fig,
    use_container_width=True
)

category_sales = (

    filtered_df

    .groupby(

        "product_category_name_english",

        as_index=False

    )["payment_value"]

    .sum()

    .sort_values(

        "payment_value",

        ascending=False

    )

    .head(10)

)

fig2 = px.bar(

    category_sales,

    x="payment_value",

    y="product_category_name_english",

    orientation="h",

    title="🏆 Top Product Categories"

)

fig2.update_layout(
    title_x=0.25,
    yaxis_title="",
    xaxis_title="Revenue"
)

right.plotly_chart(

    fig2,

    use_container_width=True

)


# -----------------------------
# SECOND ROW OF CHARTS
# -----------------------------

left2, right2 = st.columns(2)

# Payment Method Distribution
payment = (
    filtered_df
    .groupby("payment_type", as_index=False)["payment_value"]
    .sum()
)

fig3 = px.pie(
    payment,
    values="payment_value",
    names="payment_type",
    hole=0.45,
    title="💳 Payment Method Distribution"
)

fig3.update_layout(
    title_x=0.25
)

left2.plotly_chart(
    fig3,
    use_container_width=True
)

# Review Score Distribution
fig4 = px.histogram(
    filtered_df,
    x="review_score",
    nbins=5,
    title="⭐ Customer Review Distribution"
)

fig4.update_layout(
    title_x=0.25
)

right2.plotly_chart(
    fig4,
    use_container_width=True
)

st.markdown("---")

state_sales = (
    filtered_df
    .groupby("customer_state", as_index=False)["payment_value"]
    .sum()
    .sort_values("payment_value", ascending=False)
)

fig5 = px.bar(
    state_sales,
    x="customer_state",
    y="payment_value",
    title="🌍 Revenue by State"
)

st.plotly_chart(
    fig5,
    use_container_width=True
)

delivery = (
    filtered_df
    .groupby("customer_state", as_index=False)["Delivery_Days"]
    .mean()
)

fig6 = px.bar(
    delivery,
    x="customer_state",
    y="Delivery_Days",
    title="🚚 Average Delivery Days by State"
)

st.plotly_chart(
    fig6,
    use_container_width=True
)

# -----------------------------
# EXECUTIVE BUSINESS INSIGHTS
# -----------------------------

st.markdown("---")

st.header("🤖 Executive Business Insights")

# Highest Revenue State
top_state = (
    filtered_df
    .groupby("customer_state")["payment_value"]
    .sum()
    .idxmax()
)

# Best Selling Category
top_category = (
    filtered_df
    .groupby("product_category_name_english")["payment_value"]
    .sum()
    .idxmax()
)

# Most Preferred Payment Method
top_payment = (
    filtered_df
    .groupby("payment_type")["payment_value"]
    .sum()
    .idxmax()
)

# Average Rating
avg_rating = filtered_df["review_score"].mean()

# Late Delivery Percentage
late_percent = filtered_df["Late_Delivery"].mean() * 100

st.info(f"""
### 📈 Business Summary

- 💰 **Highest Revenue State:** {top_state}

- 🏆 **Best Selling Category:** {top_category}

- 💳 **Most Preferred Payment Method:** {top_payment}

- ⭐ **Average Customer Rating:** {avg_rating:.2f}/5

- 🚚 **Late Deliveries:** {late_percent:.1f}%
""")

st.markdown("---")

st.caption(
"""
Developed by Ayush

Python | Pandas | Streamlit | Plotly | SQLite

Business Intelligence Dashboard for Data Analytics
"""
)

# -----------------------------
# DOWNLOAD FILTERED DATA
# -----------------------------

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Dataset",
    data=csv,
    file_name="filtered_ecommerce_data.csv",
    mime="text/csv"
)

# -----------------------------
# AI BUSINESS ASSISTANT
# -----------------------------

st.markdown("---")

st.header("🤖 AI Business Assistant")

top_state = (
    filtered_df.groupby("customer_state")["payment_value"]
    .sum()
    .idxmax()
)

top_category = (
    filtered_df.groupby("product_category_name_english")["payment_value"]
    .sum()
    .idxmax()
)

top_payment = (
    filtered_df.groupby("payment_type")["payment_value"]
    .sum()
    .idxmax()
)

avg_rating = filtered_df["review_score"].mean()

late_percent = filtered_df["Late_Delivery"].mean() * 100

avg_delivery = filtered_df["Delivery_Days"].mean()

st.success(f"""
### 📊 Automated Business Analysis

• Highest revenue is generated from **{top_state}**.

• Best-selling category is **{top_category}**.

• Customers mostly prefer **{top_payment}**.

• Average customer rating is **{avg_rating:.2f}/5**.

• Average delivery time is **{avg_delivery:.1f} days**.

• Late deliveries account for **{late_percent:.1f}%** of all orders.
""")