from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import List, Optional
import pandas as pd
from datetime import date, timedelta
import joblib
import os

from backend.database import get_db, SalesRecord, engine, Base

app = FastAPI(title="Supply Chain Forecasting API")

# Load ML components
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'model')
try:
    xgb_model = joblib.load(os.path.join(MODEL_DIR, 'xgboost_model.pkl'))
    label_encoders = joblib.load(os.path.join(MODEL_DIR, 'label_encoders.pkl'))
except Exception as e:
    print(f"Warning: ML model not found or failed to load. Run ml pipeline first. {e}")
    xgb_model = None
    label_encoders = None

# Pydantic Schemas
class SalesCreate(BaseModel):
    date: date
    store_id: str
    product_id: str
    category: str
    price: float
    discount: float
    inventory_level: int
    units_sold: int
    units_ordered: int
    demand_forecast: int

class PredictRequest(BaseModel):
    start_date: date
    end_date: date
    store_id: str
    category: str

@app.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    """Returns today's total sales, store sales, and categorical distributions."""
    # Assuming "today" is the latest date in DB for synthetic data
    latest_date_result = db.query(func.max(SalesRecord.date)).scalar()
    
    if not latest_date_result:
        return {"error": "No data available"}
        
    latest_date_str = latest_date_result

    # 1. Total sales today
    total_sales_today = db.query(func.sum(SalesRecord.units_sold)).filter(SalesRecord.date == latest_date_str).scalar() or 0
    total_revenue_today = db.query(func.sum(SalesRecord.units_sold * SalesRecord.price)).filter(SalesRecord.date == latest_date_str).scalar() or 0

    # 2. Sales per store today
    store_sales_q = db.query(SalesRecord.store_id, func.sum(SalesRecord.units_sold).label("total_units")) \
                      .filter(SalesRecord.date == latest_date_str) \
                      .group_by(SalesRecord.store_id).all()
    store_sales = [{"store_id": s[0], "units": s[1]} for s in store_sales_q]

    # 3. Categorical distribution overall (for pie chart)
    cat_sales_q = db.query(SalesRecord.category, func.sum(SalesRecord.units_sold).label("total_units")) \
                    .group_by(SalesRecord.category).all()
    category_sales = [{"category": c[0], "units": c[1]} for c in cat_sales_q]

    return {
        "latest_date": latest_date_str,
        "total_sales_today": total_sales_today,
        "total_revenue_today": round(total_revenue_today, 2),
        "sales_per_store": store_sales,
        "sales_by_category": category_sales
    }

@app.post("/predict-sales")
def predict_sales(req: PredictRequest, db: Session = Depends(get_db)):
    """Predicts sales for a given date range using XGBoost model."""
    if not xgb_model or not label_encoders:
        raise HTTPException(status_code=500, detail="ML Model not loaded.")
        
    # Generate dates
    delta = req.end_date - req.start_date
    if delta.days < 0:
        raise HTTPException(status_code=400, detail="End date must be after start date.")
        
    dates = [req.start_date + timedelta(days=i) for i in range(delta.days + 1)]
    
    # We need a Product_ID to predict. Let's find top product in category for simplicity
    # or predict aggregate by averaging predictions. We will simulate an aggregate prediction.
    # We'll use a placeholder P0001 if we just want a generic category trend, or use the most common one.
    sample_product = "P0001" 
    
    predictions = []
    
    for d in dates:
        # Prepare features ['Store_ID', 'Product_ID', 'Category', 'Price', 'Discount', 'Inventory_Level', 'Year', 'Month', 'Day', 'Quarter']
        # We'll use defaults for generic features
        store_encoded = label_encoders['Store_ID'].transform([req.store_id])[0] if req.store_id in label_encoders['Store_ID'].classes_ else 0
        product_encoded = label_encoders['Product_ID'].transform([sample_product])[0]
        category_encoded = label_encoders['Category'].transform([req.category])[0] if req.category in label_encoders['Category'].classes_ else 0
        
        # Build dataframe row
        row = pd.DataFrame([{
            'Store_ID': store_encoded,
            'Product_ID': product_encoded,
            'Category': category_encoded,
            'Price': 100.0, # Average prior
            'Discount': 0.0,
            'Inventory_Level': 500,
            'Year': d.year,
            'Month': d.month,
            'Day': d.day,
            'Quarter': (d.month - 1) // 3 + 1
        }])
        
        # Predict
        pred = xgb_model.predict(row)[0]
        # Multiply by a factor to represent category aggregate instead of single product
        agg_pred = int(max(0, pred * 4)) 
        
        predictions.append({
            "date": d.isoformat(),
            "predicted_units": agg_pred
        })
        
    return {"predictions": predictions}

@app.post("/forecast-demand")
def forecast_demand(db: Session = Depends(get_db)):
    """Returns monthly aggregated historical demand (and future trends) for bar charts."""
    # We'll group historical data by month-year
    # Since sqlite doesn't have great date formatting natively, we'll fetch and process in python for small scale
    all_data = db.query(SalesRecord.date, SalesRecord.category, SalesRecord.units_sold).all()
    
    # Create DF
    df = pd.DataFrame(all_data, columns=['date', 'category', 'units_sold'])
    df['date'] = pd.to_datetime(df['date'])
    df['month_year'] = df['date'].dt.to_period('M').astype(str)
    
    # Aggregate
    monthly = df.groupby('month_year')['units_sold'].sum().reset_index()
    product_cat = df.groupby('category')['units_sold'].sum().reset_index()
    
    # Take last 12 months
    monthly = monthly.tail(12)
    
    return {
        "forecast_by_month": monthly.to_dict(orient="records"),
        "forecast_by_category": product_cat.to_dict(orient="records")
    }

@app.post("/add-sales")
def add_sales(record: SalesCreate, db: Session = Depends(get_db)):
    """Inserts a new daily sales record into the database."""
    new_record = SalesRecord(**record.dict())
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return {"message": "Sales record added successfully", "id": new_record.id}

@app.get("/history")
def get_history(limit: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    """Returns paginated historical records."""
    records = db.query(SalesRecord).order_by(SalesRecord.date.desc()).offset(offset).limit(limit).all()
    total = db.query(func.count(SalesRecord.id)).scalar()
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": records
    }
