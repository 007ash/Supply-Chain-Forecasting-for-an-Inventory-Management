import streamlit as st
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Dashboard Overview", page_icon="📊", layout="wide")

st.title("📊 Dashboard Overview")

API_URL = "http://localhost:8000"

@st.cache_data(ttl=60)
def fetch_overview():
    try:
        response = requests.get(f"{API_URL}/overview")
        return response.json()
    except Exception as e:
        st.error(f"Failed to connect to backend: {e}")
        return None

data = fetch_overview()

if data:
    if "error" in data:
        st.warning("No data returned from API. Maybe DB is empty.")
    else:
        st.subheader(f"Metrics for Latest Recorded Date: {data.get('latest_date')}")
        
        col1, col2 = st.columns(2)
        col1.metric("Total Units Sold Today", f"{data['total_sales_today']:,}")
        col2.metric("Total Revenue Today", f"${data['total_revenue_today']:,.2f}")
        
        st.markdown("---")
        
        col3, col4 = st.columns(2)
        
        with col3:
            st.markdown("### Sales Distribution by Category")
            if data['sales_by_category']:
                df_cat = pd.DataFrame(data['sales_by_category'])
                fig = px.pie(df_cat, values='units', names='category', hole=0.4)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No categorical data available.")

        with col4:
            st.markdown("### Total Sales by Store")
            if data['sales_per_store']:
                df_store = pd.DataFrame(data['sales_per_store'])
                fig2 = px.bar(df_store, x='store_id', y='units', color='store_id')
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No store data available.")
                
        # Scatter plots
        st.markdown("---")
        st.markdown("### Store Volume Comparison (Scatter)")
        if data['sales_per_store']:
            df_store_scat = pd.DataFrame(data['sales_per_store'])
            fig3 = px.scatter(df_store_scat, x='store_id', y='units', size='units', color='store_id', size_max=60)
            st.plotly_chart(fig3, use_container_width=True)
