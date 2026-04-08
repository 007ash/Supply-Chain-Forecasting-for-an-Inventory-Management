import streamlit as st
import requests
import datetime

st.set_page_config(page_title="Add Sales", page_icon="➕", layout="wide")

st.title("➕ Add Today's Sales")

API_URL = "http://localhost:8000"

st.markdown("""
Use this form to manually ingest new daily business logic into the system.
""")

with st.form("add_sales_form"):
    col1, col2 = st.columns(2)
    
    sale_date = col1.date_input("Date", datetime.date.today())
    store = col2.selectbox("Store ID", ["S001", "S002", "S003", "S004", "S005"])
    
    product = col1.text_input("Product ID", value="P0001")
    category = col2.selectbox("Category", ["Electronics", "Clothing", "Home & Garden", "Sports", "Toys"])
    
    price = col1.number_input("Unit Price ($)", min_value=1.0, value=100.0, step=1.0)
    discount = col2.number_input("Discount Format (e.g. 0.1 for 10%)", min_value=0.0, max_value=1.0, value=0.0, step=0.05)
    
    inv_level = col1.number_input("Current Inventory Level", min_value=0, value=50, step=1)
    units_sold = col2.number_input("Units Sold Today", min_value=0, value=10, step=1)
    
    units_ordered = col1.number_input("Units Ordered to Replenish", min_value=0, value=0, step=1)
    demand_forecast = col2.number_input("Internal Demand Forecast (Naive)", min_value=0, value=10, step=1)
    
    submitted = st.form_submit_button("Submit Sales Data")

if submitted:
    payload = {
        "date": sale_date.isoformat(),
        "store_id": str(store),
        "product_id": str(product),
        "category": str(category),
        "price": float(price),
        "discount": float(discount),
        "inventory_level": int(inv_level),
        "units_sold": int(units_sold),
        "units_ordered": int(units_ordered),
        "demand_forecast": int(demand_forecast)
    }
    
    with st.spinner("Saving..."):
        try:
            res = requests.post(f"{API_URL}/add-sales", json=payload)
            if res.status_code == 200:
                st.success("Sale record added successfully! Database updated.")
            else:
                st.error(f"Failed to add record: {res.text}")
        except Exception as e:
            st.error(f"Backend Connection Error: {e}")
