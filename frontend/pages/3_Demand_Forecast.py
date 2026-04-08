import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Demand Forecast", page_icon="📦", layout="wide")

st.title("📦 Product Demand Forecasting")

API_URL = "http://localhost:8000"

@st.cache_data(ttl=60)
def fetch_forecast():
    try:
        response = requests.post(f"{API_URL}/forecast-demand")
        return response.json()
    except Exception as e:
        st.error(f"Failed to connect to backend: {e}")
        return None

data = fetch_forecast()

if data:
    mode = st.radio("Select View Mode", ["Forecast by Month", "Forecast by Product Category"], horizontal=True)
    
    st.markdown("---")
    
    if mode == "Forecast by Month":
        st.subheader("Monthly Historical Demand Overview (Last 12 Months)")
        df = pd.DataFrame(data.get("forecast_by_month", []))
        if not df.empty:
            fig = px.bar(df, x="month_year", y="units_sold", 
                         title="Aggregated Units Sold by Month",
                         labels={"month_year": "Month", "units_sold": "Total Units Sold"},
                         color="units_sold", color_continuous_scale="Blues")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No monthly data.")
            
    else:
        st.subheader("Total Historical Demand by Category")
        df = pd.DataFrame(data.get("forecast_by_category", []))
        if not df.empty:
            df = df.sort_values(by="units_sold", ascending=False)
            fig = px.bar(df, x="category", y="units_sold", 
                         title="Total Units Sold grouped by Category",
                         labels={"category": "Product Category", "units_sold": "Total Units Sold"},
                         color="category")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category data.")
