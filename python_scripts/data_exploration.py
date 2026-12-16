import pandas as pd
import os
#Database folder path
dataset_path="dataset"

#List all CSV files
files=os.listdir(dataset_path)
print("Available Dataset Files:")
for file in files:
    print(file)
#Load customer dataset
customers=pd.read_csv(os.path.join(dataset_path,"olist_customers_dataset.csv"))
print("\nCustomers Dataset Preview:")
print(customers.head())

print("\nDataset Information:")
print(customers.info())

print("\nDataset Shape:")

#Data Quality analysis
print("\n==========DATA QUALITY ANALYSIS=========")
#1.Missing values
print("\nMissing Values:")
print(customers.isnull().sum())
#2.Duplicate Records
print("\nDuplicate Records:")
print(customers.duplicated().sum())
#3.Dataset Dimensions
print("\nDataset Dimensions:")
print("Rows:",customers.shape[0])
print("Columns:",customers.shape[1])
#4.column datatype
print("\nColumn Data Types:")
print(customers.dtypes)
#5.statistical summary
print("\n Statistical Summary:")
print(customers.describe(include="all"))

#DATA CLEANING
print("\n==========DATA CLEANING==========")
#create a copy of original dataset
customers_cleaned=customers.copy()

#Remove duplicate rows
customers_cleaned=customers_cleaned.drop_duplicates()

#Remove records without customer ID
customers_cleaned=customers_cleaned.dropna(subset=["customer_id"])

#Remove extra spaces from text columns
text_columns=customers_cleaned.select_dtypes(
    include="object"
).columns
for column in text_columns:
    customers_cleaned[column]=(customers_cleaned[column].str.strip())
#check duplicate customer ID'S
print("\nDuplicate Customer ID'S:")
print(customers_cleaned["customer_id"].duplicated().sum())
#final dataset information
print("\nCleaned Dataset Shape:")
print(customers_cleaned.shape)
#save cleaned dataset
customers_cleaned.to_csv(
    "dataset/cleaned_customers.csv",
    index=False
)
print("\nCleaned dataset saved successfully!")
#LOAD ALL E-COMMERCE DATASETS
orders=pd.read_csv("dataset/olist_orders_dataset.csv")
order_items=pd.read_csv("dataset/olist_order_items_dataset.csv")
products=pd.read_csv("dataset/olist_products_dataset.csv")
payments=pd.read_csv("dataset/olist_order_payments_dataset.csv")
reviews=pd.read_csv("dataset/olist_order_reviews_dataset.csv")
sellers=pd.read_csv("dataset/olist_sellers_dataset.csv")
print("\n===========DATASET SUMMARY===========")
datasets={
    "Orders":orders,
    "Order Items":order_items,
    "Products":products,
    "Payments":payments,
    "Reviews":reviews,
    "Sellers":sellers,
    "Cuatomers":customers_cleaned

}
for name,data in datasets.items():
    print(f"\n{name}")
    print("Rows:",data.shape[0])
    print("Columns:",data.shape[1])

#SALES AND REVENUE ANALYSIS
print("\n===========SALES & REVENUE ANALYSIS===========")
#convert order purchase date into datetime
orders['order_purchase_timestamp']=pd.to_datetime(orders['order_purchase_timestamp'])
#SELECT DELIVER ORDERS
#standardize order status
orders["order_status"]=(orders["order_status"]
                            .astype(str)
                            .str.strip()
                            .str.lower()
                            )
#chaeck avialable statuses
print("\nOrder Status values:")
print(orders["order_status"].value_counts())
#select delivered orders
delivered_orders=orders[orders["order_status"]=="delivered"]
print("\nDelivered Orders:",len(delivered_orders))
#DEBUG SALES DATA
print("\nOrder Status Counts:")
print(orders["order_status"].value_counts())
print("\nTotal Orders:",len(orders))
print("\nDelieverd orders:",len(delivered_orders))
print("\Order items:",len(order_items))
print("\nDelivered Order IDs:")
print(delivered_orders["order_id"].head())
#MERGE OLDER ITEMS WITH ORDERS
sales_data=order_items.merge(delivered_orders[["order_id","order_purchase_timestamp"]],on="order_id", how="inner")
#CALCULATE TOTAL REVENUE
total_revenue=sales_data["price"].sum()
#CALCULATE TOTAL DELIEVERED ORDERS
total_orders=sales_data["order_id"].nunique()
#CALCULATE AVERAGE ORDER VALUE
average_order_value=total_revenue/total_orders
#CALCULATE PRODUCTS SOLD
total_products_sold=len(sales_data) 
print("Total Revenue:R$",round(total_revenue,2))
print("total Orders:",total_orders)
print("Average_order_value:R$",round(average_order_value,2))
print("Total Products Sold:",total_products_sold)
#MONTHLY REVENUE ANALYSIS
sales_data["month"]=(
        sales_data["order_purchase_timestamp"].dt.to_period("M")
    )
monthly_revenue=sales_data.groupby("month")["price"].sum()
print("\nMonthly Revenue:")
print(monthly_revenue)

#MONTHLY REVENUE VISUALIZATION
import matplotlib.pyplot as plt
#convert monthly revenue index to strings
monthly_revenue.index=monthly_revenue.index.astype(str)
plt.figure(figsize=(12,6))
plt.plot(
        monthly_revenue.index,
        monthly_revenue.values,
        marker="o",
        linewidth=2
    )
plt.title("Monthly E-Commerce Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue(BRL)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig("reports/monthly_revenue.png")
plt.show()

#PROCDUCT PERFORMAANCE ANALYSIS
print("\n=============Product Performance Analysis==========")
#Merge order items with product details 
product_sales=order_items.merge(
    products[["product_id","product_category_name"]],
    on="product_id",
    how="left"
)
#Calcuate revenue by product category
category_revenue=(
    product_sales.groupby("product_category_name")["price"].sum().sort_values(ascending=False)
)
print("\nTop 10 Product Categories by Revenue:")
print(category_revenue.head(10))
#calculate top 10 products by revenue
top_products=(
    product_sales.groupby("product_id")["price"].sum().sort_values(ascending=False).head(10)

)
print("\nTop 10 Products by Revenue:")
print(top_products)

#PRODUCT CATEGORY REVENUE CHART
import matplotlib.pyplot as plt
top_categories=category_revenue.head(10)
plt.figure(figsize=(12,6))
top_categories.sort_values().plot(
    kind="barh",
    edgecolor="black"
)
plt.title("Top 10 Product Categories by Revenue")
plt.xlabel("Revenue(BRl)")
plt.ylabel('product category')
plt.tight_layout()
plt.savefig("reports/top_product_categories.png")
plt.show()

#RFM CUSTOMER SEGMENTATION
print("\n===========RFM ANALYSIS==========")
#convert purchase timestamp to datetime
orders["order_purchase_timestamp"]=pd.to_datetime(
    orders["order_purchase_timestamp"]
)
#Delect deliverd orders
rfm_orders=orders[orders["order_status"]=="delivered"].copy()
#Add unique customer IDs'
rfm_orders=rfm_orders.merge(customers[
    ["customer_id","customer_unique_id"]
],
on="customer_id",
how="left"
)
#calculate revenue for each order
order_revenue=(
    order_items.groupby("order_id")["price"].sum().reset_index()
)
#rename Revenue Column
order_revenue.rename(
    columns={"price":"monetary"},
    inplace=True
)
#merge order Revenue
rfm_orders=rfm_orders.merge(order_revenue,
                            on="order_id",
                            how="left")
#set analysis reference date
snapshot_date=(
    rfm_orders["order_purchase_timestamp"].max()+ pd.Timedelta(days=1)
)
#Calculate RFM metrices
rfm=rfm_orders.groupby("customer_unique_id").agg(recency=(
    "order_purchase_timestamp",lambda x:(snapshot_date -x.max()).days),
                                                          frequency=("order_id","nunique"),
                                                          monetary=("monetary","sum")).reset_index()
#DSisplay RFM results
print("\nCustomer RFM Summary:")
print(rfm.head(10))
print("\nTotal Customers Analyzed:",len(rfm))

# CALCULATE RFM SCORES

print("\n========== RFM CUSTOMER SCORING ==========")

# Assign scores from 1 to 5
# Lower recency is better
rfm["R_score"] = pd.qcut(
    rfm["recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

# Higher frequency is better
rfm["F_score"] = pd.qcut(
    rfm["frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Higher monetary value is better
rfm["M_score"] = pd.qcut(
    rfm["monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Combine RFM scores
rfm["RFM_score"] = (
    rfm["R_score"].astype(str) +
    rfm["F_score"].astype(str) +
    rfm["M_score"].astype(str)
)

print("\nRFM Scores:")
print(rfm.head(10))

print("\nRFM Scoring Completed!")
# CUSTOMER SEGMENTATION

def segment_customer(row):

    if row["R_score"] >= 4 and row["F_score"] >= 4 and row["M_score"] >= 4:
        return "Champions"

    elif row["F_score"] >= 4:
        return "Loyal Customers"

    elif row["R_score"] >= 4 and row["F_score"] >= 2:
        return "Potential Loyalists"

    elif row["R_score"] <= 2 and row["F_score"] >= 3:
        return "At Risk"

    elif row["R_score"] <= 2 and row["F_score"] <= 2:
        return "Hibernating"

    else:
        return "Regular Customers"


rfm["customer_segment"] = rfm.apply(
    segment_customer,
    axis=1
)

# Display customer segments
print("\n========== CUSTOMER SEGMENTS ==========")

print(
    rfm["customer_segment"].value_counts()
)

# Save RFM analysis
rfm.to_csv(
    "reports/customer_rfm_analysis.csv",
    index=False
)

print("\nCustomer segmentation saved successfully!")

# CUSTOMER SEGMENT VISUALIZATION

import matplotlib.pyplot as plt

print("\n========== CUSTOMER SEGMENT VISUALIZATION ==========")

# Count customers in each segment
segment_counts = rfm["customer_segment"].value_counts()

# Calculate customer percentages
segment_percentages = (
    segment_counts / segment_counts.sum()
) * 100

print("\nCustomer Segment Percentages:")
print(segment_percentages.round(2))

# 1. Bar Chart
plt.figure(figsize=(10, 6))

segment_counts.sort_values().plot(
    kind="barh",
    edgecolor="black"
)

plt.title("Customer Distribution by Segment")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")

plt.tight_layout()
plt.savefig("reports/customer_segment_distribution.png")
plt.show()

# 2. Pie Chart
plt.figure(figsize=(9, 7))

plt.pie(
    segment_counts,
    labels=segment_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Customer Segment Percentage")

plt.tight_layout()
plt.savefig("reports/customer_segment_percentage.png")
plt.show()

print("\nCustomer visualizations saved successfully!")

# CUSTOMER RETENTION & REPEAT PURCHASE ANALYSIS

print("\n========== CUSTOMER RETENTION ANALYSIS ==========")

# Merge orders with customer details
customer_orders = orders.merge(
    customers[
        ["customer_id", "customer_unique_id"]
    ],
    on="customer_id",
    how="left"
)

# Consider only delivered orders
customer_orders = customer_orders[
    customer_orders["order_status"] == "delivered"
].copy()

# Count orders per unique customer
customer_purchase_frequency = (
    customer_orders.groupby("customer_unique_id")["order_id"]
    .nunique()
)

# Calculate customer metrics
total_customers = len(customer_purchase_frequency)

repeat_customers = (
    customer_purchase_frequency[
        customer_purchase_frequency > 1
    ].count()
)

one_time_customers = (
    customer_purchase_frequency[
        customer_purchase_frequency == 1
    ].count()
)

repeat_customer_percentage = (
    repeat_customers / total_customers * 100
    if total_customers > 0 else 0
)

one_time_customer_percentage = (
    one_time_customers / total_customers * 100
    if total_customers > 0 else 0
)

# Display results
print("Total Customers:", total_customers)

print("Repeat Customers:", repeat_customers)

print("One-Time Customers:", one_time_customers)

print(
    "Repeat Customer Percentage:",
    round(repeat_customer_percentage, 2), "%"
)

print(
    "One-Time Customer Percentage:",
    round(one_time_customer_percentage, 2), "%"
)

# Save customer purchase frequency
customer_purchase_frequency.to_csv(
    "reports/customer_purchase_frequency.csv"
)

print("\nCustomer retention analysis saved successfully!")

# REPEAT PURCHASE VISUALIZATION

import matplotlib.pyplot as plt

print("\n========== REPEAT PURCHASE CHART ==========")

customer_types = [
    "One-Time Customers",
    "Repeat Customers"
]

customer_counts = [
    one_time_customers,
    repeat_customers
]

plt.figure(figsize=(9, 6))

plt.bar(
    customer_types,
    customer_counts,
    edgecolor="black"
)

plt.title("One-Time vs Repeat Customers")
plt.xlabel("Customer Type")
plt.ylabel("Number of Customers")

plt.tight_layout()

plt.savefig("reports/repeat_customer_analysis.png")

plt.show()

print("\nRepeat purchase chart saved successfully!")

# POWER BI DATASET PREPARATION

print("\n========== POWER BI DATASET PREPARATION ==========")

# Merge order items with orders
powerbi_data = order_items.merge(
    orders[
        [
            "order_id",
            "customer_id",
            "order_status",
            "order_purchase_timestamp"
        ]
    ],
    on="order_id",
    how="left"
)

# Merge product information
powerbi_data = powerbi_data.merge(
    products[
        ["product_id", "product_category_name"]
    ],
    on="product_id",
    how="left"
)

# Merge customer information
powerbi_data = powerbi_data.merge(
    customers_cleaned[
        ["customer_id", "customer_unique_id"]
    ],
    on="customer_id",
    how="left"
)

# Merge seller information
powerbi_data = powerbi_data.merge(
    sellers[
        ["seller_id", "seller_state"]
    ],
    on="seller_id",
    how="left"
)

# Calculate total sales including freight
powerbi_data["total_sales"] = (
    powerbi_data["price"] +
    powerbi_data["freight_value"]
)

# Display dataset information
print("\nPower BI Dataset Preview:")
print(powerbi_data.head())

print("\nDataset Shape:")
print(powerbi_data.shape)

print("\nMissing Values:")
print(powerbi_data.isnull().sum())

# Save Power BI dataset
powerbi_data.to_csv(
    "reports/powerbi_sales_dataset.csv",
    index=False
)

print("\nPower BI dataset created successfully!")
