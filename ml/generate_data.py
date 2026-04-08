import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_synthetic_data(num_days=730):
    np.random.seed(42)
    
    # Domains
    stores = [f"S00{i}" for i in range(1, 6)]
    categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Toys"]
    
    products = []
    for i in range(1, 21):
        pid = f"P{i:04d}"
        products.append({
            "Product_ID":pid, 
            "Category": np.random.choice(categories),
            "Base_Price": np.round(np.random.uniform(10, 500), 2)
        })
        
    start_date = datetime.now().date() - timedelta(days=num_days)
    dates = [start_date + timedelta(days=i) for i in range(num_days)]
    
    data = []
    for date in dates:
        # Base daily fluctuation (e.g. seasonality)
        day_of_year = date.timetuple().tm_yday
        season_base = np.sin((day_of_year / 365) * 2 * np.pi) + 1.5 
        
        for store in stores:
            for p in products:
                # Store-product specific multipliers
                store_mult = 1.0 + (int(store[-1]) * 0.1)
                
                # Random noise
                noise = np.random.normal(1.0, 0.2)
                
                base_sales = 10 * season_base * store_mult * noise
                discount = np.random.choice([0.0, 0.05, 0.1, 0.2], p=[0.7, 0.1, 0.1, 0.1])
                
                # Boost sales if discounted
                sales = int(max(0, base_sales * (1 + discount * 3)))
                
                inventory = int(np.random.normal(50, 10) + sales * 2)
                ordered = int(max(0, sales + np.random.normal(5, 2)))
                demand_forecast = int(sales + np.random.normal(0, 3)) # naive prior forecast
                
                data.append({
                    "Date": date,
                    "Store_ID": store,
                    "Product_ID": p["Product_ID"],
                    "Category": p["Category"],
                    "Price": round(p["Base_Price"] * (1 - discount), 2),
                    "Discount": discount,
                    "Inventory_Level": max(0, inventory),
                    "Units_Sold": sales,
                    "Units_Ordered": ordered,
                    "Demand_Forecast": max(0, demand_forecast)
                })
                
    df = pd.DataFrame(data)
    
    # Save to data directory
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/supply_chain_data.csv', index=False)
    print(f"Generated {len(df)} records. Saved to data/supply_chain_data.csv")

if __name__ == "__main__":
    generate_synthetic_data()
