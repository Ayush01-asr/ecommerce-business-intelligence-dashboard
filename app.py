import pandas as pd
import sqlite3

print("="*60)
print("      AI Powered Ecommerce Analytics Project")
print("="*60)

# --------------------------------------------------
# STEP 1 : Load Data
# --------------------------------------------------

customers = pd.read_csv("data/olist_customers_dataset.csv")
orders = pd.read_csv("data/olist_orders_dataset.csv")
items = pd.read_csv("data/olist_order_items_dataset.csv")
payments = pd.read_csv("data/olist_order_payments_dataset.csv")
reviews = pd.read_csv("data/olist_order_reviews_dataset.csv")
products = pd.read_csv("data/olist_products_dataset.csv")
sellers = pd.read_csv("data/olist_sellers_dataset.csv")
translation = pd.read_csv("data/product_category_name_translation.csv")

print("All datasets loaded successfully.\n")

# --------------------------------------------------
# STEP 2 : Dataset Information
# --------------------------------------------------

datasets = {
    "Customers": customers,
    "Orders": orders,
    "Items": items,
    "Payments": payments,
    "Reviews": reviews,
    "Products": products,
    "Sellers": sellers
}

for name, df in datasets.items():
    print("="*60)
    print(name)
    print(df.shape)
    print(df.head())
    print(df.isnull().sum())
    
# --------------------------------------------------
# STEP 3 : Check Duplicate Rows
# --------------------------------------------------

print("\n")
print("="*60)
print("Checking Duplicate Rows")
print("="*60)

for name, df in datasets.items():

    duplicates = df.duplicated().sum()

    print(f"{name} : {duplicates} duplicate rows")
    
# --------------------------------------------------
# STEP 4 : Remove Duplicate Rows
# --------------------------------------------------

print("\n")
print("="*60)
print("Removing Duplicate Rows")
print("="*60)

for name, df in datasets.items():

    before = len(df)

    df.drop_duplicates(inplace=True)

    after = len(df)

    print(f"{name} : Removed {before-after} rows")
    
# --------------------------------------------------
# STEP 5 : Missing Values
# --------------------------------------------------

print("\n")
print("="*60)
print("Missing Values")
print("="*60)

for name, df in datasets.items():

    print(f"\n{name}")

    print(df.isnull().sum())
    
# --------------------------------------------------
# STEP 6 : Convert Dates
# --------------------------------------------------

print("\n")
print("="*60)
print("Converting Date Columns")
print("="*60)

date_columns = [

    "order_purchase_timestamp",

    "order_approved_at",

    "order_delivered_carrier_date",

    "order_delivered_customer_date",

    "order_estimated_delivery_date"

]

for col in date_columns:

    orders[col] = pd.to_datetime(

        orders[col],

        errors="coerce"

    )

print("Date Conversion Completed")

# --------------------------------------------------
# STEP 7 : Feature Engineering
# --------------------------------------------------

print("\n")
print("="*60)
print("Creating New Features")
print("="*60)

orders["Delivery_Days"] = (

    orders["order_delivered_customer_date"]

    -

    orders["order_purchase_timestamp"]

).dt.days

orders["Late_Delivery"] = (

    orders["order_delivered_customer_date"]

    >

    orders["order_estimated_delivery_date"]

)

orders["Month_Number"] = (
    
    orders["order_purchase_timestamp"]
    
).dt.month

orders["Order_Month"] = (

    orders["order_purchase_timestamp"]

).dt.month_name()

orders["Order_Year"] = (

    orders["order_purchase_timestamp"]

).dt.year

orders["Weekday"] = (

    orders["order_purchase_timestamp"]

).dt.day_name()

orders["Weekend_Order"] = (

    orders["Weekday"]

    .isin(["Saturday", "Sunday"])

)

print("Feature Engineering Completed")

# --------------------------------------------------
# STEP 8 : Merge Customers + Orders
# --------------------------------------------------

print("\n")
print("="*60)
print("Merging Customers and Orders")
print("="*60)

master_df = orders.merge(
    customers,
    on="customer_id",
    how="left"
)

print(master_df.shape)

# --------------------------------------------------
# STEP 9 : Merge Order Items
# --------------------------------------------------

master_df = master_df.merge(
    items,
    on="order_id",
    how="left"
)

print(master_df.shape)

# --------------------------------------------------
# STEP 10 : Merge Products
# --------------------------------------------------

master_df = master_df.merge(
    products,
    on="product_id",
    how="left"
)

print(master_df.shape)

# --------------------------------------------------
# STEP 11 : Merge Category Translation
# --------------------------------------------------

master_df = master_df.merge(
    translation,
    on="product_category_name",
    how="left"
)

print(master_df.shape)

# --------------------------------------------------
# STEP 12 : Merge Sellers
# --------------------------------------------------

master_df = master_df.merge(
    sellers,
    on="seller_id",
    how="left"
)

print(master_df.shape)

# --------------------------------------------------
# STEP 13 : Merge Payments
# --------------------------------------------------

master_df = master_df.merge(
    payments,
    on="order_id",
    how="left"
)

print(master_df.shape)

# --------------------------------------------------
# STEP 14 : Merge Reviews
# --------------------------------------------------

master_df = master_df.merge(
    reviews,
    on="order_id",
    how="left"
)

print(master_df.shape)

print("\nMaster Dataset Created Successfully!")

# --------------------------------------------------
# STEP 15 : Master Dataset Information
# --------------------------------------------------

print("\n")
print("="*60)
print("MASTER DATASET")
print("="*60)

print(master_df.head())

print("\n")

print(master_df.info())

print("\nShape :", master_df.shape)

# --------------------------------------------------
# STEP 16 : Save Clean Dataset
# --------------------------------------------------

master_df.to_csv(
    "output/cleaned_ecommerce_data.csv",
    index=False
)

print("\nClean Dataset Saved Successfully!")

# --------------------------------------------------
# STEP 17 : Create SQLite Database
# --------------------------------------------------

import os

os.makedirs("database", exist_ok=True)

connection = sqlite3.connect("database/ecommerce.db")

master_df.to_sql(
    "ecommerce_data",
    connection,
    if_exists="replace",
    index=False
)

connection.close()

print("SQLite Database Created Successfully!")

