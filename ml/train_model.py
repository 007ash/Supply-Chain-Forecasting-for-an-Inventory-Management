import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error
import joblib
import os

class SupplyChainForecastModel:
    """
    Object-oriented ML Pipeline for Supply Chain Demand Forecasting.
    """
    def __init__(self, data_path='data/supply_chain_data.csv', model_dir='backend/model'):
        self.data_path = data_path
        self.model_dir = model_dir
        self.model = xgb.XGBRegressor(
            n_estimators=100, 
            learning_rate=0.1, 
            max_depth=5, 
            random_state=42
        )
        self.label_encoders = {}
        self.features = [
            'Store_ID', 'Product_ID', 'Category', 'Price', 'Discount', 
            'Inventory_Level', 'Year', 'Month', 'Day', 'Quarter'
        ]
        self.target = 'Units_Sold'

    def load_data(self):
        """Loads dataset from CSV."""
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Data file not found at {self.data_path}")
        self.df = pd.read_csv(self.data_path)
        self.df['Date'] = pd.to_datetime(self.df['Date'])
        return self.df

    def feature_engineering(self, df):
        """Extracts datetime features and encodes categorical variables."""
        df_feats = df.copy()
        
        # Date features
        df_feats['Year'] = df_feats['Date'].dt.year
        df_feats['Month'] = df_feats['Date'].dt.month
        df_feats['Day'] = df_feats['Date'].dt.day
        df_feats['Quarter'] = df_feats['Date'].dt.quarter
        
        # Encoding categorical features
        categorical_cols = ['Store_ID', 'Product_ID', 'Category']
        for col in categorical_cols:
            if col not in self.label_encoders:
                le = LabelEncoder()
                df_feats[col] = le.fit_transform(df_feats[col].astype(str))
                self.label_encoders[col] = le
            else:
                # Handle unseen labels carefully in real-world, but simple transform here
                df_feats[col] = self.label_encoders[col].transform(df_feats[col].astype(str))
                
        return df_feats

    def train_test_split(self, df_feats):
        """Splits the dataframe into train and test sets."""
        X = df_feats[self.features]
        y = df_feats[self.target]
        return train_test_split(X, y, test_size=0.2, random_state=42)

    def train(self):
        """Executes the full training pipeline."""
        print("Loading data...")
        self.load_data()
        
        print("Feature engineering...")
        df_feats = self.feature_engineering(self.df)
        
        print("Splitting data...")
        X_train, X_test, y_train, y_test = self.train_test_split(df_feats)
        
        print("Training XGBoost Regressor...")
        self.model.fit(X_train, y_train)
        
        print("Evaluating model...")
        predictions = self.model.predict(X_test)
        mse = mean_squared_error(y_test, predictions)
        mae = mean_absolute_error(y_test, predictions)
        print(f"Model trained. MSE: {mse:.2f}, MAE: {mae:.2f}")

    def save_model(self):
        """Saves the trained model and label encoders to disk."""
        os.makedirs(self.model_dir, exist_ok=True)
        model_path = os.path.join(self.model_dir, 'xgboost_model.pkl')
        encoders_path = os.path.join(self.model_dir, 'label_encoders.pkl')
        
        joblib.dump(self.model, model_path)
        joblib.dump(self.label_encoders, encoders_path)
        print(f"Model saved to {model_path}")
        print(f"Encoders saved to {encoders_path}")

if __name__ == '__main__':
    pipeline = SupplyChainForecastModel()
    pipeline.train()
    pipeline.save_model()
