import pandas as pd
from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine, Base, SalesRecord
import os
from datetime import datetime

def init_db():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created.")

def populate_db(csv_path: str):
    if not os.path.exists(csv_path):
        print(f"File not found: {csv_path}")
        return

    print("Loading CS2 data...")
    df = pd.read_csv(csv_path)
    
    db: Session = SessionLocal()
    
    # Check if we already have records
    if db.query(SalesRecord).count() > 0:
        print("Database already populated. Skipping.")
        db.close()
        return

    records = []
    
    for _, row in df.iterrows():
        # Clean potential NaNs or typings
        date_obj = datetime.strptime(str(row['Date']).split(' ')[0], '%Y-%m-%d').date()
        
        record = SalesRecord(
            date=date_obj,
            store_id=row['Store_ID'],
            product_id=row['Product_ID'],
            category=row['Category'],
            price=float(row['Price']),
            discount=float(row['Discount']),
            inventory_level=int(row['Inventory_Level']),
            units_sold=int(row['Units_Sold']),
            units_ordered=int(row['Units_Ordered']),
            demand_forecast=int(row['Demand_Forecast'])
        )
        records.append(record)
        
        # Batch inserting
        if len(records) >= 1000:
            db.bulk_save_objects(records)
            db.commit()
            records = []
            
    if records:
        db.bulk_save_objects(records)
        db.commit()
        
    db.close()
    print("Database populated successfully.")

if __name__ == "__main__":
    init_db()
    csv_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'supply_chain_data.csv')
    populate_db(csv_file)
