import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3

df = pd.read_excel("Online Retail.xlsx")

print("Original Shape:", df.shape)

df.drop_duplicates(inplace=True)

df.dropna(subset=['CustomerID'], inplace=True)

df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]

df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

df['Revenue'] = df['Quantity'] * df['UnitPrice']

print("Cleaned Shape:", df.shape)

print("\nSummary Statistics")
print(df.describe())

print("\nTop Countries")
print(df['Country'].value_counts().head())

plt.figure(figsize=(8,5))
sns.histplot(df['Revenue'], bins=30, kde=True)
plt.title("Revenue Distribution")
plt.show()

df['Month'] = df['InvoiceDate'].dt.strftime('%Y-%m')

monthly_revenue = df.groupby('Month')['Revenue'].sum()

plt.figure(figsize=(12,5))
monthly_revenue.plot()
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.show()

top_products = (
    df.groupby('Description')['Revenue']
      .sum()
      .sort_values(ascending=False)
      .head(10)
)

plt.figure(figsize=(10,5))
top_products.plot(kind='bar')
plt.title("Top 10 Products by Revenue")
plt.show()

plt.figure(figsize=(6,4))
sns.heatmap(
    df[['Quantity','UnitPrice','Revenue']].corr(),
    annot=True,
    cmap='coolwarm'
)
plt.title("Correlation Matrix")
plt.show()

conn = sqlite3.connect("retail.db")

df.to_sql(
    "retail",
    conn,
    if_exists="replace",
    index=False
)

print("\nDatabase Created Successfully")

query1 = """
SELECT Description,
SUM(Revenue) AS Revenue
FROM retail
GROUP BY Description
ORDER BY Revenue DESC
LIMIT 5;
"""

print("\nTop 5 Products")
print(pd.read_sql(query1, conn))

query2 = """
SELECT CustomerID,
SUM(Revenue) AS Revenue
FROM retail
GROUP BY CustomerID
ORDER BY Revenue DESC
LIMIT 10;
"""

print("\nTop 10 Customers")
print(pd.read_sql(query2, conn))

query3 = """
SELECT Country,
SUM(Revenue) AS Revenue
FROM retail
GROUP BY Country
ORDER BY Revenue DESC;
"""

print("\nRevenue by Country")
print(pd.read_sql(query3, conn).head(10))

query4 = """
SELECT Month,
SUM(Revenue) AS Revenue
FROM retail
GROUP BY Month
ORDER BY Month;
"""

print("\nMonthly Revenue")
print(pd.read_sql(query4, conn))

total_revenue = df['Revenue'].sum()
total_orders = df['InvoiceNo'].nunique()
total_customers = df['CustomerID'].nunique()
avg_order_value = total_revenue / total_orders

print("\n========== KPI DASHBOARD ==========")
print("Total Revenue      :", round(total_revenue,2))
print("Total Orders       :", total_orders)
print("Total Customers    :", total_customers)
print("Average Order Value:", round(avg_order_value,2))


df.to_csv("Cleaned_Online_Retail.csv", index=False)

print("\nCleaned dataset saved successfully.")

conn.close()

print("\nProject Completed Successfully!")
