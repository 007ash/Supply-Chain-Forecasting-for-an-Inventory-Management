import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import datetime

st.set_page_config(page_title="Predict Sales", page_icon="📈", layout="wide")

st.title("📈 Predict Sales")

API_URL = "http://localhost:8000"

st.markdown("""
### Forecast Sales using XGBoost
Specify a date range, store, and category to get future sales predictions.
""")

with st.form("predict_form"):
    col1, col2 = st.columns(2)
    start_date = col1.date_input("Start Date", datetime.date.today())
    end_date = col2.date_input("End Date", datetime.date.today() + datetime.timedelta(days=7))
    
    col3, col4 = st.columns(2)
    store = col3.selectbox("Store ID", ["S001", "S002", "S003", "S004", "S005"])
    category = col4.selectbox("Product Category", ["Electronics", "Clothing", "Home & Garden", "Sports", "Toys"])
    
    submitted = st.form_submit_button("Predict")

if submitted:
    if start_date > end_date:
        st.error("Start Date must be before End Date.")
    else:
        with st.spinner("Running prediction model..."):
            payload = {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "store_id": store,
                "category": category
            }
            try:
                res = requests.post(f"{API_URL}/predict-sales", json=payload)
                if res.status_code == 200:
                    data = res.json()
                    preds = data.get("predictions", [])
                    if preds:
                        df_preds = pd.DataFrame(preds)
                        
                        st.subheader(f"Projected Sales for {category} at {store}")
                        
                        # Graph
                        fig = px.line(df_preds, x="date", y="predicted_units", markers=True, 
                                      title="Predicted Units Sold over Time", 
                                      labels={"predicted_units": "Units Sold", "date": "Date"})
                        fig.update_traces(line_color='#FF4B4B')
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Table
                        with st.expander("View Raw Data Table"):
                            st.dataframe(df_preds, use_container_width=True)
                    else:
                        st.warning("Prediction format issue.")
                else:
                    st.error(f"Backend Error: {res.text}")
            except Exception as e:
                st.error(f"Connection failed: {e}")
