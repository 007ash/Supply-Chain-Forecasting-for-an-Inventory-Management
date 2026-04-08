import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Data History", page_icon="📜", layout="wide")

st.title("📜 Data History Viewer")

API_URL = "http://localhost:8000"

st.markdown("""
View the historical raw data log of all supply chain transactions.
""")

col1, col2 = st.columns([1, 4])
limit = col1.number_input("Records per page", min_value=10, max_value=2000, value=100, step=10)
offset = col1.number_input("Offset", min_value=0, value=0, step=limit)

if st.button("Fetch Data"):
    with st.spinner("Fetching historical data..."):
        try:
            res = requests.get(f"{API_URL}/history?limit={limit}&offset={offset}")
            if res.status_code == 200:
                data = res.json()
                total = data.get("total", 0)
                records = data.get("data", [])
                
                st.success(f"Retrieved {len(records)} records. Total in Database: {total:,}")
                
                if records:
                    df = pd.DataFrame(records)
                    # Simple table formatting
                    st.dataframe(df, use_container_width=True, height=600)
                else:
                    st.info("No records found at this offset.")
            else:
                st.error("Failed to fetch data.")
        except Exception as e:
            st.error(f"Backend Connection Error: {e}")
