"""Analyse synthetic retail food waste data from SQL Server and MongoDB.

Outputs seven CSV summaries for the accompanying Tableau dashboard.
Configure local connections using RETAIL_SQL_SERVER, RETAIL_SQL_DATABASE,
RETAIL_ODBC_DRIVER, and RETAIL_MONGO_URI environment variables if needed.
"""

import os
import time
from pathlib import Path

import pandas as pd
import pyodbc
from pymongo import MongoClient
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score, f1_score


# Save outputs alongside the project's Python folder, independent of OS or username.
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SQL_SERVER = os.getenv("RETAIL_SQL_SERVER", "localhost")
SQL_DATABASE = os.getenv("RETAIL_SQL_DATABASE", "RetailStoreDB")
SQL_DRIVER = os.getenv("RETAIL_ODBC_DRIVER", "ODBC Driver 18 for SQL Server")
MONGO_URI = os.getenv("RETAIL_MONGO_URI", "mongodb://localhost:27017/")

total_start = time.perf_counter()
# Connect to local SQL Server using Windows integrated authentication.


connection = pyodbc.connect(
    f"DRIVER={{{SQL_DRIVER}}};"
    f"SERVER={SQL_SERVER};"
    f"DATABASE={SQL_DATABASE};"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

print("Connected to SQL Server")


# Loading Ssms tables into Pandas
sql_start = time.perf_counter()
products = pd.read_sql("SELECT * FROM Product", connection)
categories = pd.read_sql("SELECT * FROM Category", connection)
sales = pd.read_sql("SELECT * FROM Sales", connection)
inventory = pd.read_sql("SELECT * FROM Inventory", connection)
waste = pd.read_sql("SELECT * FROM WasteRecord", connection)
customers = pd.read_sql("SELECT * FROM Customer", connection)
employees = pd.read_sql("SELECT * FROM Employee", connection)
sql_time = time.perf_counter() - sql_start

print(f"SQL Server retrieval time: {sql_time:.4f} seconds")
print("\nSQL tables successfully loaded into Python")

print("Products:", len(products))
print("Categories:", len(categories))
print("Sales:", len(sales))
print("Inventory:", len(inventory))
print("Waste records:", len(waste))
print("Customers:", len(customers))
print("Employees:", len(employees))

connection.close()


# CONNECTING TO MONGODB


mongo_client = MongoClient(MONGO_URI)

mongo_db = mongo_client[SQL_DATABASE]

weather_collection = mongo_db["WeatherDaily"]
feedback_collection = mongo_db["CustomerFeedback"]


# Loading MongoDB collections into Pandas
mongo_start = time.perf_counter()
weather = pd.DataFrame(
    list(weather_collection.find())
)

feedback = pd.DataFrame(
    list(feedback_collection.find())
)
mongo_time = time.perf_counter() - mongo_start
mongo_client.close()

print(f"MongoDB retrieval time: {mongo_time:.4f} seconds")
print("\nMongoDB data successfully loaded into Python")

print("Weather records:", len(weather))
print("Customer feedback records:", len(feedback))
# Feedback is loaded for source validation but is not used in the CSV analysis.


# JOINING PRODUCT + CATEGORY tables using merge


product_category = products.merge(
    categories,
    on="CategoryID",
    how="left"
)

print("\nProduct and Category joined successfully")

print(product_category.head())


# PREPARING SALES DATA


# Converting SaleDate into a proper date format
sales["SaleDate"] = pd.to_datetime(sales["SaleDate"])

# Add month column
sales["Month"] = sales["SaleDate"].dt.month

# Join Sales with Product and Category
sales_product = sales.merge(
    product_category,
    on="ProductID",
    how="left"
)

print("\nSales joined with Product and Category")

print(sales_product.head())

# creating sales revenue

sales_product["Revenue"] = (
    sales_product["QuantitySold"] *
    sales_product["UnitPrice"]
)
# creating monthly sales summary

monthly_sales = (
    sales_product
    .groupby(
        [
            "ProductID",
            "ProductName",
            "CategoryName",
            "Month"
        ],
        as_index=False
    )
    .agg(
        UnitsSold=("QuantitySold", "sum"),
        SalesRevenue=("Revenue", "sum")
    )
)

print("\nMonthly sales summary created")

print(monthly_sales.head())


# PREPARING INVENTORY DATA


inventory["StockDate"] = pd.to_datetime(inventory["StockDate"])

inventory["Month"] = inventory["StockDate"].dt.month

inventory_product = inventory.merge(
    product_category,
    on="ProductID",
    how="left"
)

print("\nInventory joined with Product and Category")

print(inventory_product.head())


# creating a monthly inventory summary

monthly_inventory = (
    inventory_product
    .groupby(
        [
            "ProductID",
            "ProductName",
            "CategoryName",
            "Month",
            "ReorderLevel"
        ],
        as_index=False
    )
    .agg(
        AverageStock=("QuantityInStock", "mean")
    )
)

print("\nMonthly inventory summary created")

print(monthly_inventory.head())

# preparing waste data

# Convert WasteDate into a proper date
waste["WasteDate"] = pd.to_datetime(waste["WasteDate"])

# Extracting the month
waste["Month"] = waste["WasteDate"].dt.month

# Join WasteRecord with Product and Category
waste_product = waste.merge(
    product_category,
    on="ProductID",
    how="left"
)

# Make sure Price is numeric
waste_product["Price"] = pd.to_numeric(
    waste_product["Price"],
    errors="coerce"
)

# Estimated retail selling value of wasted products (not booked financial loss).
waste_product["WasteValue"] = (
    waste_product["QuantityWasted"] *
    waste_product["Price"]
)

print("\nWaste joined with Product and Category")
print(waste_product.head())

# creating a monthly waste summary

monthly_waste = (
    waste_product
    .groupby(
        [
            "ProductID",
            "ProductName",
            "CategoryName",
            "Month"
        ],
        as_index=False
    )
    .agg(
        UnitsWasted=("QuantityWasted", "sum"),
        WasteValue=("WasteValue", "sum")
    )
)

print("\nMonthly waste summary created")
print(monthly_waste.head())

# joining sales ,inventory ,waste data

analysis_data = monthly_inventory.merge(
    monthly_sales,
    on=[
        "ProductID",
        "ProductName",
        "CategoryName",
        "Month"
    ],
    how="left"
)
# this gives us each product record and it's attributes and assigns 0 to null/nan/missing values
analysis_data = analysis_data.merge(
    monthly_waste,
    on=[
        "ProductID",
        "ProductName",
        "CategoryName",
        "Month"
    ],
    how="left"
)
analysis_data[
    [
        "UnitsSold",
        "SalesRevenue",
        "UnitsWasted",
        "WasteValue"
    ]
] = analysis_data[
    [
        "UnitsSold",
        "SalesRevenue",
        "UnitsWasted",
        "WasteValue"
    ]
].fillna(0)

# Ratio above 1 means average stock is above the reorder threshold;
# this alone does not establish that inventory is excessive.
analysis_data["StockToReorderRatio"] = (
    analysis_data["AverageStock"] /
    analysis_data["ReorderLevel"].replace(0, float("nan"))
)
print("\nMain analysis dataset created successfully")

print(analysis_data.head())

print("\nTotal rows:", len(analysis_data))

# preparing weather data from mongo db

# Convert MongoDB date field into a proper date
weather["date"] = pd.to_datetime(weather["date"])

# Extracting month
weather["Month"] = weather["date"].dt.month

# Extract average temperature from the nested JSON field
weather["AverageTemperature"] = weather["temperatureC"].apply(
    lambda x: x["average"]
)

print("\nWeather data prepared")
print(weather.head())

# creating monthly weather summary

monthly_weather = (
    weather
    .groupby(
        "Month",
        as_index=False
    )
    .agg(
        AverageTemperature=("AverageTemperature", "mean"),
        TotalRainfall=("rainfallMm", "sum"),
        AverageHumidity=("humidityPct", "mean"),
        WarmSpellDays=("warmSpell", "sum")
    )
)

print("\nMonthly weather summary created")

print(monthly_weather)

# joining mongo db weather with main analysis data

analysis_with_weather = analysis_data.merge(
    monthly_weather,
    on="Month",
    how="left"
)

print("\nSQL and MongoDB Weather data joined successfully")

print(analysis_with_weather.head())

# Waste by category returns category name, units wasted and waste value in desc
# from analysis with weather.

waste_by_category = (
    analysis_with_weather
    .groupby("CategoryName", as_index=False)
    .agg(
        UnitsWasted=("UnitsWasted", "sum"),
        WasteValue=("WasteValue", "sum")
    )
    .sort_values(
        by="UnitsWasted",
        ascending=False
    )
)

# Round the money value to 2 decimal places
waste_by_category["WasteValue"] = (
    waste_by_category["WasteValue"].round(2)
)

print("\nANALYSIS 1 - WASTE BY CATEGORY")
print(waste_by_category)

# saving the results in csv file
waste_by_category.to_csv(
    OUTPUT_DIR / "Waste_By_Category.csv",
    index=False
)

print("\nWaste by category saved ")

# Top 10 products contributing towards waste

top_waste_products = (
    analysis_with_weather
    .groupby(
        ["ProductID", "ProductName", "CategoryName"],
        as_index=False
    )
    .agg(
        UnitsWasted=("UnitsWasted", "sum"),
        WasteValue=("WasteValue", "sum")
    )
    .sort_values(
        by="UnitsWasted",
        ascending=False
    )
    .head(10)
)

# Round waste value to 2 decimal places
top_waste_products["WasteValue"] = (
    top_waste_products["WasteValue"].round(2)
)

print("\nANALYSIS 2 - TOP 10 WASTE PRODUCTS")
print(top_waste_products)

top_waste_products.to_csv(
    OUTPUT_DIR / "Top_10_Waste_Products.csv",
    index=False
)

print("\nTop 10 waste products saved as CSV")

# Waste reasons for food waste

waste_by_reason = (
    waste_product
    .groupby("WasteReason", as_index=False)
    .agg(
        UnitsWasted=("QuantityWasted", "sum"),
        WasteValue=("WasteValue", "sum")
    )
    .sort_values(
        by="UnitsWasted",
        ascending=False
    )
)

# Round money to 2 decimal places
waste_by_reason["WasteValue"] = (
    waste_by_reason["WasteValue"].round(2)
)

print("\nANALYSIS 3 - WASTE BY REASON")
print(waste_by_reason)

waste_by_reason.to_csv(
    OUTPUT_DIR / "Waste_By_Reason.csv",
    index=False
)

print("\nWaste by reason saved as CSV")

# monthly financial waste
monthly_financial_waste = (
    analysis_with_weather
    .groupby("Month", as_index=False)
    .agg(
        UnitsWasted=("UnitsWasted", "sum"),
        WasteValue=("WasteValue", "sum")
    )
    .sort_values(
        by="Month"
    )
)

# Round money to 2 decimal places
monthly_financial_waste["WasteValue"] = (
    monthly_financial_waste["WasteValue"].round(2)
)

print("\nANALYSIS 4 - MONTHLY FINANCIAL WASTE")
print(monthly_financial_waste)

monthly_financial_waste.to_csv(
    OUTPUT_DIR / "Monthly_Financial_Waste.csv",
    index=False
)

print("\nMonthly financial waste saved as CSV")

# comparing inventory with waste

inventory_waste = analysis_with_weather[
    (analysis_with_weather["AverageStock"] > analysis_with_weather["ReorderLevel"]) &
    (analysis_with_weather["UnitsWasted"] > 0)
].copy()

inventory_waste = inventory_waste[
    [
        "ProductID",
        "ProductName",
        "CategoryName",
        "Month",
        "AverageStock",
        "ReorderLevel",
        "UnitsSold",
        "UnitsWasted",
        "WasteValue"
    ]
]

inventory_waste = inventory_waste.sort_values(
    by="UnitsWasted",
    ascending=False
).head(20)

print("\nANALYSIS 5 - INVENTORY VS WASTE")
print(inventory_waste)

inventory_waste.to_csv(
    OUTPUT_DIR / "Inventory_Vs_Waste.csv",
    index=False
)

print("\nInventory vs waste saved as CSV")

# Finding if weather has any relation with waste

weather_impact = (
    analysis_with_weather
    .groupby(
        ["Month", "AverageTemperature", "WarmSpellDays"],
        as_index=False
    )
    .agg(
        UnitsSold=("UnitsSold", "sum"),
        UnitsWasted=("UnitsWasted", "sum")
    )
    .sort_values("Month")
)

print("\nANALYSIS 6 - WEATHER IMPACT")
print(weather_impact)

weather_impact.to_csv(
    OUTPUT_DIR / "Weather_Impact.csv",
    index=False
)

print("\nWeather impact saved as CSV")


# ML Model DECISION TREE


# Define high waste as the top 25% of waste values
waste_limit = analysis_with_weather["UnitsWasted"].quantile(0.75)

analysis_with_weather["HighWaste"] = (
    analysis_with_weather["UnitsWasted"] >= waste_limit
).astype(int)

print("\nHigh waste starts at:", waste_limit, "units")

features = [
    "AverageStock",
    "ReorderLevel",
    "UnitsSold",
    "AverageTemperature"
]

X = analysis_with_weather[features]
y = analysis_with_weather["HighWaste"]
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42
)
model = DecisionTreeClassifier(
    max_depth=3,
    random_state=42
)

model.fit(X_train, y_train)
predictions = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    predictions
)

print("\nANALYSIS 7 - DECISION TREE")
print("Model Accuracy:", round(accuracy * 100, 2), "%")
print("High-waste Precision:", round(precision_score(y_test, predictions, zero_division=0) * 100, 2), "%")
print("High-waste Recall:", round(recall_score(y_test, predictions, zero_division=0) * 100, 2), "%")
print("High-waste F1 score:", round(f1_score(y_test, predictions, zero_division=0) * 100, 2), "%")
feature_importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
})
cm = confusion_matrix(y_test, predictions)

print("Confusion Matrix:")
print(cm)

feature_importance = feature_importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance")
print(feature_importance)
feature_importance.to_csv(
    OUTPUT_DIR / "Decision_Tree_Feature_Importance.csv",
    index=False
)

print("\nDecision Tree results saved as CSV")
total_time = time.perf_counter() - total_start

print("\n PERFORMANCE RESULTS ")
print(f"SQL Server retrieval: {sql_time:.4f} seconds")
print(f"MongoDB retrieval: {mongo_time:.4f} seconds")
print(f"Complete script execution: {total_time:.4f} seconds")
