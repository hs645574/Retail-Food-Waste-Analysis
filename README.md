# Retail Food Waste Analysis

**An end-to-end data analytics project using SQL Server, MongoDB, Python, pandas and Tableau.**

This project analyses retail food waste to identify patterns, assess contributing factors and evaluate opportunities for inventory optimisation. It combines structured retail records with weather and customer-feedback data, then uses Python to analyse waste trends and explore whether operational variables can help identify higher-waste products.

## Dashboard Preview

![Retail Food Waste Analysis Dashboard](Retail_Food_Waste_Dashboard.png)

[Download the Tableau Workbook](Retail_Food_Waste_Analysis.twbx)

## Business Problem

Food waste can affect stock availability, operational efficiency and the value of unsold inventory. This project explores three questions:

1. Which products and categories account for the most wasted units and estimated retail value?
2. How do recorded waste reasons and monthly trends compare?
3. Can inventory, sales and weather-related variables help identify products with higher waste levels?

## Tools and Technologies

| Technology                  | Role                                                             |
| --------------------------- | ---------------------------------------------------------------- |
| Microsoft SQL Server / SSMS | Structured product, category, sales, inventory and waste records |
| MongoDB                     | Weather and customer-feedback records                            |
| Python and pandas           | Data extraction, cleaning, joins and analysis                    |
| scikit-learn                | Exploratory decision-tree classification                         |
| Tableau                     | Dashboard and data visualisation                                 |

## Database Schema (ERD)

The Entity Relationship Diagram (ERD) illustrates the structure of the SQL Server retail database, including its main tables, primary keys, foreign keys, and relationships.

![Retail Database Entity Relationship Diagram](Retail_Database_ERD.png)

## Analysis Workflow

The following flowchart illustrates the steps involved in the retail food waste analysis, from data extraction using SQL Server and MongoDB to Python analysis and Tableau visualization.

![Retail Food Waste Analysis Workflow](Analysis_Flowchart_Diagram.png)

## Analysis Approach

1. Store retail transactions and inventory data in SQL Server.
2. Store weather and customer-feedback records in MongoDB.
3. Extract and combine relevant records using Python and pandas.
4. Clean and aggregate the data to examine categories, products, waste reasons, monthly trends and potential explanatory factors.
5. Export analysis tables to CSV for further exploration and visualisation.
6. Train and evaluate an exploratory decision-tree classifier for higher-waste products.

## Dataset Overview

The dataset covers **July–September 2026**. Approximate record counts used in the project include:

| Source     | Collection or table | Records |
| ---------- | ------------------- | ------: |
| SQL Server | Products            |  10,000 |
| SQL Server | Categories          |      15 |
| SQL Server | Sales               |  40,000 |
| SQL Server | Inventory           |  30,000 |
| SQL Server | Waste records       |  16,890 |
| SQL Server | Customers           |   1,000 |
| SQL Server | Employees           |     100 |
| MongoDB    | Weather             |      92 |
| MongoDB    | Customer feedback   |   2,500 |

Record counts reflect the dataset used for this analysis.

## Key Findings

The exploratory analysis recorded **47,040 wasted units** across the three-month study period, with an estimated **£127,272.85 in retail selling value**. This amount is calculated from wasted quantity and listed product price; it is **not** an audited financial loss, a profit figure or a verified cost saving.

### Waste by category

- **Fruit & Vegetables** had the highest recorded waste: **12,659 units**.
- Its corresponding estimated retail selling value was **£28,394.65**.
- The ten products with the highest wasted-unit totals all belonged to this category in the analysed dataset.

### Recorded waste reasons

| Reason               | Wasted units |
| -------------------- | -----------: |
| Spoiled              |       10,745 |
| Expired              |       10,207 |
| Unsold at end of day |        7,643 |

These are selected recorded reasons rather than the full breakdown of all 47,040 units.

### Monthly comparison

| Month (2026) | Wasted units | Estimated retail selling value |
| ------------ | -----------: | -----------------------------: |
| July         |       16,186 |                     £43,692.00 |
| August       |       15,452 |                     £41,488.10 |
| September    |       15,402 |                     £42,092.75 |

Monthly totals describe the reporting period and do not establish long-term seasonal trends.

## Exploratory Machine Learning

A decision-tree classifier was used to explore whether operational features could help distinguish higher-waste products. The model provides a baseline for waste-risk classification, with performance assessed through accuracy, precision, recall and F1-score.

| Evaluation metric            | Result |
| ---------------------------- | -----: |
| Overall accuracy             | 72.24% |
| Higher-waste class precision | 66.36% |
| Higher-waste class recall    | 15.89% |
| Higher-waste class F1-score  | 25.64% |

**Interpretation:** The low recall shows that the model missed many higher-waste cases. Accuracy alone therefore gives an incomplete picture of performance. Additional feature engineering, class-imbalance handling and broader validation would be needed before considering operational use.

Within this trained model, `ReorderLevel` had the largest feature importance, followed by `UnitsSold` and `AverageStock`. `AverageTemperature` received zero importance; that does **not** establish that weather has no effect on food waste.

## Repository Structure

```text
Retail-Food-Waste-Analysis/
├── README.md
├── python/
│   └── retail_food_waste_analysis.py
└── outputs/
    ├── Waste_By_Category.csv
    ├── Top_10_Waste_Products.csv
    ├── Waste_By_Reason.csv
    ├── Monthly_Financial_Waste.csv
    ├── Inventory_Vs_Waste.csv
    ├── Weather_Impact.csv
    └── Decision_Tree_Feature_Importance.csv
```

The repository currently contains the analysis script and its exported result tables. Database setup files and the Tableau workbook are not included in this initial version.

## Running the Analysis

The script was developed for a local environment with **SQL Server** and **MongoDB**. To reproduce the full analysis, you need:

1. Python and the packages imported by `python/retail_food_waste_analysis.py`.
2. Access to compatible SQL Server tables and MongoDB collections.
3. Database connection settings configured for your own environment; do not commit credentials or secrets.
4. The corresponding source data loaded into those databases.

After setting up the databases and dependencies, run:

```bash
python python/retail_food_waste_analysis.py
```

**Reproducibility note:** The original source datasets and database creation instructions are not yet part of this repository, so the complete analysis cannot currently be reproduced from a fresh clone alone. The provided CSV outputs can be inspected without database access.

## Limitations and Future Improvements

- **Operational validation:** Validate findings and model performance against representative store data before deployment.
- **Short observation window:** Three months is insufficient for robust seasonal conclusions.
- **Weak minority-class detection:** The model's 15.89% recall limits its usefulness for identifying high-waste cases.
- **Interpretation:** Inventory levels and weather relationships are exploratory associations, not proven causes of waste.
- **Future work:** Add a reproducible data-generation setup, a requirements file, dashboard images, stronger model evaluation and more robust validation.

## About This Project

This project brings together SQL and NoSQL data integration, Python-based analysis and machine-learning evaluation within a retail analytics project. It provides a structured foundation for investigating waste patterns, prioritising products for review and communicating findings through dashboard-ready outputs.

