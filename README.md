# Rossmann Store Sales — Forecasting & Business Intelligence Suite

An end-to-end sales forecasting application for the Rossmann drug store chain. The project trains and compares regression models on historical store data, then serves predictions and business analytics through a multi-page Streamlit app.

**Live local app:** `http://localhost:8501`
**Project root:** `E:\sale_forecasting`

---

## Overview

| | |
|---|---|
| **Total records** | 983,547 |
| **Features** | 12 |
| **Champion model** | XGBoost Regressor |
| **Adjusted R² Score** | 0.92 |
| **Best RMSE** | 927.60 |
| **Mean Absolute Error** | 631.69 |

The champion model was selected by comparing three regressors on validation data:

| Model | R² Score | MAE | RMSE | MSE |
|---|---|---|---|---|
| **XGBoost (Champion)** | 0.9200 | 631.69 | 927.60 | 860,440.81 |
| Random Forest | 0.9225 | 652.44 | 956.69 | 915,264.81 |
| Linear Regression | 0.9066 | 790.49 | 1050.22 | 1,102,971.38 |

> Note: Random Forest edges out XGBoost on raw R², but XGBoost was chosen as champion based on lower MAE/RMSE — i.e. it makes smaller errors on average even though its R² is marginally lower.

---

## 🗂️ App Structure
![alt text](img/image.png)

### 1. `app` — Data Input Portal
Collects the inputs needed for a single prediction, grouped into two panels:

- **Store Status & Marketing** — number of customers, promotion status, open/closed status
- **Core Store Configuration** — day of week, store type, assortment, competition distance bucket

Submitting builds a one-row production dataframe (`Customers`, `Promo`, `Open`, `DayOfWeek`, `StoreType`, `Assortment`, `Competition_bucket`, plus derived features like `Promo_day_of_week` and `CustomerPerweek`) and hands it off to the **predictions** page via the **Analyse** button.

#### MAIN PAGES
![alt text](img/Screenshot_2026-06-23_180535.png)
![alt text](img/Screenshot_2026-06-23_180547.png)

### 2. `predictions` — Sales Prediction
Loads the trained pipeline, runs inference on the submitted row, and displays:

- The input row as a confirmation table
- **Predicted Sales** (e.g. `14,082`)
- A **SHAP feature importance** chart explaining which inputs drove that specific prediction (e.g. `num__Customers`, `cat__StoreType_d`, `cat__Assortment_b` are typically the largest drivers)

A **Predict Another Data** button returns to the input form.
![alt text](img/modeloutpu.png)
![alt text](img/shap.png)


### 3. `bussiness_dashboard` — Business Dashboard
An interactive BI dashboard over the full historical dataset, with sidebar filters for **store(s)**, **promotion status**, and **date range** (default: `2013/01/01 – 2015/07/31`).

**KPI row:** Total Sales, Total Customers, Avg. Revenue/Customer, Stores in View

**Store Performance**
- Top 10 Stores by Avg. Customers
- Top 10 Stores by Revenue per Customer

**Seasonality & Traffic Trends**
- Monthly Customers vs. Sales (dual-axis)
- Monthly Sales Trend

**Promotion Effectiveness**
- Avg. Sales — Promo vs. No Promo, plus computed **Sales Lift from Promotion** (≈81% in the full dataset)
- Avg. Customers: Promo vs. No Promo
- Avg. Sales by Store Type: Promo vs. No Promo
- Promotion Effectiveness by Competition Distance (Near / Medium / Far / Very Far)
- Promotion Effectiveness by Assortment Type

**Sample of Underlying Data** — a live sample of the filtered rows, including `Store`, `DayOfWeek`, `Date`, `Sales`, `Customers`, `Open`, `Promo`, `StateHoliday`, `SchoolHoliday`, `Month`, `Year`, `MonthName`

#### BUSSINESS DASHBOARD
![alt text](img/db1.png)
![alt text](img/db2.png)
![alt text](img/db3.png)
![alt text](img/db4.png)
![alt text](img/db5.png)
----

### 4. `project_overview` — Project Overview
A model-facing summary page with:

- **Control Panel** — system status, current model in use, root path
- **Dataset Vital Statistics** — total records, feature count, target R², best RMSE
- **Champion Model** card — model name, Adjusted R², MAE
- **Performance Visualization** — Actual vs. Predicted Sales scatter plot (log scale)
- **Model Leaderboard** — full comparison table across all trained models
- Expandable **raw training data** viewer

#### PROJECT OVERVIEW
![alt text](img/over1.png)
![alt text](img/over2.png)
![alt text](img/over3.png)
---

## Dataset Schema
`new_df_to_train.csv` contains one row per store per day, with columns including:

| Column | Description |
|---|---|
| `Store` | Store identifier |
| `DayOfWeek` | 1–7 |
| `Date` | Calendar date |
| `Sales` | Daily revenue (target variable) |
| `Customers` | Daily customer count |
| `Open` | 1 = open, 0 = closed |
| `Promo` | 1 = running a promotion that day |
| `StateHoliday` / `SchoolHoliday` | Holiday flags |
| `Month` / `Year` / `MonthName` | Derived date parts |

`store.csv` adds per-store metadata joined on `Store`: `StoreType`, `Assortment`, `CompetitionDistance`, and related fields.

---

## Running the App

```bash
# From the project root
cd E:\sale_forecasting

# Activate the virtual environment
venv\Scripts\activate

# Launch the multi-page app
streamlit run app.py
```

The app will be served at `http://localhost:8501`.

---

## Tech Stack

- **Frontend / app framework:** Streamlit (multi-page app)
- **Modeling:** XGBoost (champion), Random Forest, Linear Regression — scikit-learn pipelines
- **Explainability:** SHAP
- **Data processing:** pandas, NumPy
- **Visualization:** Matplotlib, Seaborn

---
#### ERROR XGBOOST
![alt text](img/error_output.png)
![alt text](img/scatter_output.png)
---






