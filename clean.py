
# ISM2411 Lab 14 - Clean a Messy Sales CSV
# Author: Elijah Waller

# Self-Assessment
# 1. Filling missing numbers with the average feels trickiest because a fake average can mess up totals or hide weird outliers. Before doing that on real data, I'd check why the value is missing, if the data is lopsided, and how the final numbers will be used.
#
# 2. If someone else reads my code, they need to know why I made a choice, not just what code I wrote. So I should explain things like why missing IDs get dropped or why 9,999 looks like a fake placeholder instead of just saying "drop rows."
#
# 3. Running .describe()I notice how big jump-out numbers like 9,999 can stretch the average way higher than the middle value. It also stood out that negative numbers are real customer returns, not just mistakes to toss out.

import pandas as pd

# EXERCISE 1 - Inspect dataset

df = pd.read_csv("data/messy_sales.csv")

print("\nOriginal shape:")
print(df.shape)

print("\nFirst five rows:")
print(df.head())

print("\nDataset information:")
df.info()

print("\nMissing values:")
print(df.isnull().sum())

print("\nMissing value percentages:")
print((df.isnull().mean() * 100).round(2))

# Data quality issues:
# 1. Customer ID has 362 missing values (7.54%).
# 2. Quantity Sold has 94 missing values (1.96%).
# 3. Unit Price is stored as text instead of float.
# 4. Order Date is stored as text instead of datetime.
# 5. Order ID has 31 missing values (0.65%).

# EXERCISE 2 - Standardize column names

# Remove spaces and capital letters to make
# column names easier to use in Python.

df.columns = df.columns.str.lower().str.replace(" ", "_")

print("\nUpdated column names:")
print(df.columns.tolist())

# EXERCISE 3 - Handle missing values

print("\nShape before handling missing values:")
print(df.shape)

# Drop rows missing order IDs or dates because
# these orders cannot be reliably identified or tracked.
df = df.dropna(subset=["order_id", "order_date"])

# Fill missing quantities with the mean because
# only a small percentage of quantities are missing.
mean_quantity = df.loc[df["quantity_sold"] != 9999, "quantity_sold"].mean()

df["quantity_sold"] = df["quantity_sold"].fillna(mean_quantity)

# Fill missing regions with Unknown to preserve sales
# without assigning them to an incorrect region.
df["region"] = df["region"].fillna("Unknown")

# Keep orders with missing customer IDs because
# their sales information is still useful.
df["customer_id"] = df["customer_id"].fillna("Unknown")

print("\nShape after handling missing values:")
print(df.shape)

print("\nRemaining missing values:")
print(df.isnull().sum())

# EXERCISE 4 - Fix data types

# Save the original dates before converting them
original_dates = df["order_date"].copy()

df["order_date"] = pd.to_datetime(
    original_dates, errors="coerce"
)

print("\nDates converted to NaT:")
print(df["order_date"].isna().sum())

# Recover valid dates written in different formats
df["order_date"] = pd.to_datetime(
    original_dates, format="mixed", errors="coerce"
)

print("\nDates still invalid after mixed-format parsing:")
print(df["order_date"].isna().sum())

# Remove orders with unrecoverable dates because
# they cannot be included accurately in monthly analysis.
df = df.dropna(subset=["order_date"])
# Remove currency symbols and commas so prices
# can be used in mathematical calculations.
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False)
df["unit_price"] = df["unit_price"].astype(float)

# Convert quantities to integers because products
# are sold in whole units.
df["quantity_sold"] = df["quantity_sold"].astype(int)

# Calculate revenue for each order.
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)

print("\nUpdated data types:")
print(df.dtypes)

print("\nFirst five updated rows:")
print(df.head())

print("\nUpdated shape:")
print(df.shape)

# EXERCISE 5 - Check duplicates

print("\nShape before removing duplicates:")
print(df.shape)

print("\nNumber of duplicate rows:")
print(df.duplicated().sum())

# Remove duplicate rows to avoid counting
# the same transaction and revenue twice.
df = df.drop_duplicates()

print("\nShape after removing duplicates:")
print(df.shape)

print("\nRemaining duplicates:")
print(df.duplicated().sum())

# EXERCISE 6 - Descriptive statistics

print("\nDescriptive statistics before removing errors:")
print(df.describe())

print("\nOrders with impossible quantities:")
print(df[df["quantity_sold"] == 9999])

# Remove quantities of 9999 because they are
# placeholder errors and would distort revenue.
df = df[df["quantity_sold"] != 9999]

# Keep negative revenues because they represent
# legitimate customer returns.

print("\nNumber of return transactions:")
print((df["revenue"] < 0).sum())

print("\nDescriptive statistics after removing errors:")
print(df.describe())

print("\nUpdated shape:")
print(df.shape)

# Suspicious statistics and business explanations:
# 1. The minimum revenue is -$3268.00.
#    This represents customer returns rather than an error.

# 2. The mean revenue is $388.70, but the median is $143.00.
#    Large or expensive orders may be pulling the average up.

# 3. The original maximum quantity of 9999 was a
#    placeholder error and was removed.# Suspicious statistics and business explanations:
# 1. The minimum revenue is -$3268.00.
#    This represents customer returns rather than an error.

# 2. The mean revenue is $388.70, but the median is $143.00.
#    Large or expensive orders may be pulling the average up.

# 3. The original maximum quantity of 9999 was a
#    placeholder error and was removed.

# EXERCISE 7 - Save cleaned data

df.to_csv("data/clean_sales.csv", index=False)

print("\nCleaned data saved successfully.")

reloaded = pd.read_csv("data/clean_sales.csv")
reloaded.info()

reloaded = pd.read_csv(
    "data/clean_sales.csv",
    parse_dates=["order_date"]
)

reloaded.info()

print("\nFinal shape:", reloaded.shape)
print("\nLAB 14 COMPLETE")
