import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


# -----------------------------------
# CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="RiceDemand AI",
    page_icon="🌾",
    layout="wide"
)

API_URL = os.getenv(
    "RICEDEMAND_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "sample_sales.csv"


# -----------------------------------
# API CONNECTION
# -----------------------------------

def api_request(method, endpoint, **kwargs):

    try:
        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            timeout=10,
            **kwargs
        )

        if response.status_code >= 400:
            try:
                message = response.json().get("detail", response.text)
            except ValueError:
                message = response.text

            st.error(f"API Error {response.status_code}: {message}")
            return None

        return response.json()

    except requests.RequestException as error:
        st.error(f"Cannot connect to backend: {error}")
        return None


# -----------------------------------
# LOAD SALES DATA
# -----------------------------------

@st.cache_data
def load_sales_data():

    if not DATA_PATH.exists():
        return pd.DataFrame()

    df = pd.read_csv(DATA_PATH)

    df["date"] = pd.to_datetime(df["date"])

    return df


sales_df = load_sales_data()


# -----------------------------------
# HEADER
# -----------------------------------

st.title("🌾 RiceDemand AI")
st.caption(
    "AI-powered Rice Demand Forecasting "
    "and Inventory Management System"
)

health = api_request("GET", "/health")

if health and health.get("status") == "healthy":
    st.success("Backend connected successfully")


# -----------------------------------
# FETCH INVENTORY
# -----------------------------------

products = api_request("GET", "/products/") or []

low_stock = api_request("GET", "/inventory/low-stock") or []


# -----------------------------------
# NAVIGATION
# -----------------------------------

overview_tab, inventory_tab, forecast_tab = st.tabs(
    [
        "📊 Overview",
        "📦 Inventory Management",
        "🤖 AI Demand Forecasting"
    ]
)


# ===================================
# OVERVIEW
# ===================================

with overview_tab:

    st.header("Business Overview")

    total_products = len(products)

    total_stock = sum(
        product["stock_quantity"] for product in products
    )

    low_stock_count = len(low_stock)

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Products", total_products)
    col2.metric("Total Stock Units", total_stock)
    col3.metric("Low Stock Alerts", low_stock_count)

    st.divider()

    st.subheader("Historical Sales Analytics")

    if not sales_df.empty:

        selected_sku = st.selectbox(
            "Select Product",
            sorted(sales_df["sku"].unique())
        )

        filtered = sales_df[
            sales_df["sku"] == selected_sku
        ].tail(90)

        fig = px.line(
            filtered,
            x="date",
            y="quantity_sold",
            title=f"Daily Sales Trend – {selected_sku}",
            markers=True
        )

        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Daily Sales Units"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning(
            "Sales dataset not found. "
            "Run the model training script first."
        )


# ===================================
# INVENTORY MANAGEMENT
# ===================================

with inventory_tab:

    st.header("Inventory Management")

    st.subheader("Current Products")

    if products:

        st.dataframe(
            pd.DataFrame(products),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No products available. Add your first product below.")

    st.divider()

    # ADD PRODUCT

    st.subheader("Add New Product")

    with st.form("add_product_form"):

        sku = st.text_input("Product SKU")
        name = st.text_input("Product Name")
        category = st.text_input("Category")

        price = st.number_input(
            "Unit Price",
            min_value=0.01,
            value=65.0
        )

        stock = st.number_input(
            "Stock Quantity",
            min_value=0,
            value=100
        )

        reorder = st.number_input(
            "Reorder Level",
            min_value=0,
            value=30
        )

        submitted = st.form_submit_button("Add Product")

        if submitted:

            if not sku.strip() or not name.strip() or not category.strip():
                st.error("Please complete all text fields.")

            else:

                result = api_request(
                    "POST",
                    "/products/",
                    json={
                        "sku": sku.strip(),
                        "name": name.strip(),
                        "category": category.strip(),
                        "unit_price": price,
                        "stock_quantity": stock,
                        "reorder_level": reorder
                    }
                )

                if result:
                    st.success("Product added successfully!")
                    st.rerun()

    st.divider()

    # UPDATE STOCK

    st.subheader("Update Inventory")

    if products:

        selected_product = st.selectbox(
            "Select Product",
            products,
            format_func=lambda p: f"{p['name']} ({p['sku']})",
            key="stock_product"
        )

        new_stock = st.number_input(
            "New Stock Quantity",
            min_value=0,
            value=selected_product["stock_quantity"],
            key="new_stock"
        )

        if st.button("Update Stock"):

            result = api_request(
                "PATCH",
                f"/inventory/{selected_product['id']}",
                json={"stock_quantity": new_stock}
            )

            if result:
                st.success("Inventory updated successfully!")
                st.rerun()

    st.divider()

    # LOW STOCK

    st.subheader("⚠️ Low Stock Alerts")

    if low_stock:

        st.dataframe(
            pd.DataFrame(low_stock),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("No low-stock products currently.")


# ===================================
# AI DEMAND FORECASTING
# ===================================

with forecast_tab:

    st.header("AI Demand Forecasting")

    st.write(
        "Generate future rice demand predictions "
        "using the trained Random Forest model."
    )

    if not sales_df.empty:

        sku_options = sorted(sales_df["sku"].unique())

        sku = st.selectbox(
            "Choose Product SKU",
            sku_options,
            key="forecast_sku"
        )

        days = st.slider(
            "Forecast Period (Days)",
            min_value=1,
            max_value=30,
            value=7
        )

        if st.button("Generate AI Forecast", type="primary"):

            result = api_request(
                "GET",
                f"/forecast/{sku}",
                params={"days": days}
            )

            if result:

                forecast_df = pd.DataFrame(result["forecast"])

                forecast_df["date"] = pd.to_datetime(
                    forecast_df["date"]
                )

                total = result["total_predicted_demand"]

                avg = total / days

                col1, col2 = st.columns(2)

                col1.metric(
                    "Total Predicted Demand",
                    f"{total:.2f}"
                )

                col2.metric(
                    "Average Daily Demand",
                    f"{avg:.2f}"
                )

                st.divider()

                st.subheader("Predicted Demand Trend")

                historical = sales_df[
                    sales_df["sku"] == sku
                ].tail(30)[["date", "quantity_sold"]].copy()

                historical = historical.rename(
                    columns={"quantity_sold": "quantity"}
                )

                historical["series"] = "Historical Sales"

                predicted = forecast_df[
                    ["date", "predicted_quantity"]
                ].rename(
                    columns={"predicted_quantity": "quantity"}
                )

                predicted["series"] = "AI Forecast"

                chart_data = pd.concat(
                    [historical, predicted],
                    ignore_index=True
                )

                fig = px.line(
                    chart_data,
                    x="date",
                    y="quantity",
                    color="series",
                    markers=True,
                    title="Historical Sales vs AI Forecast"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.subheader("Daily Forecast Results")

                st.dataframe(
                    forecast_df,
                    use_container_width=True,
                    hide_index=True
                )

                st.success("Demand forecast generated successfully!")

    else:
        st.warning(
            "Sales dataset unavailable. "
            "Train your model before generating forecasts."
        )


# -----------------------------------
# FOOTER
# -----------------------------------

st.divider()

st.caption(
    "RiceDemand AI | Python • FastAPI • SQLite • "
    "Scikit-learn • Streamlit"
)

st.caption(
    "Demonstration project using simulated sales data. "
    "Predictions are not actual company forecasts."
)