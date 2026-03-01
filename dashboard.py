"""
Streamlit Homework: Sales Dashboard
Run with: streamlit run dashboard.py

Build a complete sales dashboard with:
- Sidebar filters (date range, category, region, status)
- KPI metrics row
- Multiple chart tabs (Overview, By Category, By Region, Data)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --- Page Config ---
st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")

# --- Load Data ---
DATA_PATH = Path(__file__).parent / "data" / "sales_dashboard.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["revenue"] = df["quantity"] * df["unit_price"]
    return df


df = load_data()

st.title("📊 Sales Dashboard")


# =====================================================================
# TODO 1: Sidebar Filters
# =====================================================================
# Create a sidebar with the following filters:
st.sidebar.header("Filters")
# 1. Date range:
#    - Use st.sidebar.date_input for a start date and an end date
#    - Default to the min and max dates in the dataset

min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()

start_date, end_date = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

start_date = pd.to_datetime(start_date)
end_date = pd.to_datetime(end_date)

# 2. Categories:
#    - Use st.sidebar.multiselect
#    - Options: all unique categories from the dataset
#    - Default: all selected

selected_categories = st.sidebar.multiselect(
    "Select Categories",
    options=sorted(df["category"].unique()),
    default=sorted(df["category"].unique())
)
#
# 3. Regions:
#    - Use st.sidebar.multiselect
#    - Options: all unique regions from the dataset
#    - Default: all selected
selected_regions = st.sidebar.multiselect(
    "Select Regions",
    options=sorted(df["region"].unique()),
    default=sorted(df["region"].unique())
)

# 4. Status:
#    - Use st.sidebar.multiselect
#    - Options: all unique statuses from the dataset
#    - Default: all selected

selected_status = st.sidebar.multiselect(
    "Select Status",
    options=sorted(df["status"].unique()),
    default=sorted(df["status"].unique())
)



# Your filter code here...
df_filtered = df[
    (df["order_date"] >= start_date) &
    (df["order_date"] <= end_date) &
    (df["category"].isin(selected_categories)) &
    (df["region"].isin(selected_regions)) &
    (df["status"].isin(selected_status))
]


# =====================================================================
# TODO 2: Apply Filters
# =====================================================================
# Filter the DataFrame using all the sidebar values from TODO 1.
# Combine conditions with & (and).
# Store the result in a variable called `filtered`.
#
# Hint: df["order_date"].dt.date converts datetime to date for comparison

filtered = df[
    (df["order_date"] >= start_date) &
    (df["order_date"] <= end_date)&
    (df["category"].isin(selected_categories)) &
    (df["region"].isin(selected_regions)) &
    (df["status"].isin(selected_status))
]


# =====================================================================
# TODO 3: KPI Metrics Row
# =====================================================================
# Create 4 columns using st.columns(4) and display these metrics:
#
# Column 1: Total Revenue — sum of filtered["revenue"], formatted as $X,XXX.XX
# Column 2: Total Orders — number of rows in filtered
# Column 3: Average Order Value — mean of filtered["revenue"], formatted as $X,XXX.XX
# Column 4: Top Category — category with the highest total revenue
#
# Hint: Use col.metric("Label", "Value")
# Hint: Handle the case where filtered is empty (total_orders == 0)

# =====================================================================
# TODO 3: KPI Metrics Row
# =====================================================================

col1, col2, col3, col4 = st.columns(4)

total_orders = len(filtered)

if total_orders == 0:
    total_revenue = 0
    avg_order_value = 0
    top_category = "N/A"
else:
    total_revenue = filtered["revenue"].sum()
    avg_order_value = filtered["revenue"].mean()
    
    top_category = (
        filtered.groupby("category")["revenue"]
        .sum()
        .idxmax()
    )

col1.metric(
    "Total Revenue",
    f"${total_revenue:,.2f}"
)


col2.metric(
    "Total Orders",
    total_orders
)


col3.metric(
    "Average Order Value",
    f"${avg_order_value:,.2f}"
)


col4.metric(
    "Top Category",
    top_category
)

# =====================================================================
# TODO 4: Visualization Tabs
# =====================================================================
# Create 4 tabs: "Overview", "By Category", "By Region", "Data"
#
# Overview tab:
#   - Monthly revenue line chart
#   - Group by month: filtered.groupby(filtered["order_date"].dt.to_period("M"))
#   - Use px.line with markers=True
#
# By Category tab:
#   - Horizontal bar chart of revenue by category
#   - Use px.bar with orientation="h"
#   - Sort by revenue ascending (so highest is at top)
#
# By Region tab:
#   - Pie chart of revenue by region
#   - Use px.pie
#
# Data tab:
#   - Display the filtered DataFrame with st.dataframe
#   - Add a download button using st.download_button to export as CSV
#
# For all charts, use st.plotly_chart(fig, use_container_width=True)
# Add st.info("No data to display.") when filtered is empty

# =====================================================================
# TODO 4: Visualization Tabs
# =====================================================================

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "By Category", "By Region", "Data"])


# Overview Tab

with tab1:
    if filtered.empty:
        st.info("No data to display.")
    else:
        monthly = (
            filtered
            .groupby(filtered["order_date"].dt.to_period("M"))["revenue"]
            .sum()
            .reset_index()
        )

        monthly["order_date"] = monthly["order_date"].astype(str)

        fig = px.line(
            monthly,
            x="order_date",
            y="revenue",
            markers=True,
            title="Monthly Revenue"
        )

        st.plotly_chart(fig, use_container_width=True)


# By Category Tab

with tab2:
    if filtered.empty:
        st.info("No data to display.")
    else:
        category_data = (
            filtered
            .groupby("category")["revenue"]
            .sum()
            .sort_values()
            .reset_index()
        )

        fig = px.bar(
            category_data,
            x="revenue",
            y="category",
            orientation="h",
            title="Revenue by Category"
        )

        st.plotly_chart(fig, use_container_width=True)

# By Region Tab

with tab3:
    if filtered.empty:
        st.info("No data to display.")
    else:
        region_data = (
            filtered
            .groupby("region")["revenue"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            region_data,
            names="region",
            values="revenue",
            title="Revenue by Region"
        )

        st.plotly_chart(fig, use_container_width=True)

# Data Tab

with tab4:
    if filtered.empty:
        st.info("No data to display.")
    else:
        st.dataframe(filtered, use_container_width=True)

        csv = filtered.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="filtered_sales.csv",
            mime="text/csv"
        )