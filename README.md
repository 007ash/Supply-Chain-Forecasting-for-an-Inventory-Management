# Supply Chain Forecasting & Inventory Management

An end-to-end full-stack web application designed to forecast product demand and predict sales using historical supply chain data, powered by Machine Learning.

## Tech Stack
* **Frontend:** Streamlit, Plotly
* **Backend:** FastAPI, SQLite, SQLAlchemy
* **Machine Learning:** XGBoost, Scikit-Learn, Pandas

---

## 🛠️ Project Setup Instructions

Follow these steps to set up and run the application locally on your machine.

### 1. Requirements Installation
Ensure you have Python 3.8+ installed. From the project's root directory, install the required dependencies:

```bash
pip install -r requirements.txt
```

### 2. Generate Synthetic Dataset
Before training the machine learning pipeline, generate the simulation dataset (automatically saves to `data/supply_chain_data.csv`):

```bash
python ml/generate_data.py
```

### 3. Train the Model & Initialize Database
Train the XGBoost Regressor model. This script will perform feature engineering, run the train/test splits, and save the binary model pipelines into `backend/model/`:

```bash
python ml/train_model.py
```

After training the model, you must initialize the SQLite database using the previously generated CSV data:

```bash
python -m backend.init_db
```

### 4. Running the Application
The application consists of two separate servers that need to run concurrently. It is highly recommended to open **two separate terminal windows** for this.

**Terminal 1 (Start the Backend FastAPI Server):**
Start the API on port 8000. Ensure you are in the project's root directory.

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
*You can access the backend documentation directly in your browser at `http://localhost:8000/docs`*

**Terminal 2 (Start the Frontend Streamlit App):**
In a new terminal window at the root of the project, spin up the user interface on port 8501.

```bash
streamlit run frontend/app.py
```

### 5. Accessing the Dashboard
Once both local servers are running, access the dashboard by navigating to the following address in your local browser:

**[http://localhost:8501](http://localhost:8501)**

---

## Project Structure
- `backend/` - FastAPI setup, routing, schemas, and Database configuration
- `data/` - Placeholder for local CSV structured datasets
- `frontend/` - Streamlit entry points, UI pages, and custom components logic 
- `ml/` - AI algorithms tailored for extraction, analysis, and data synthesization
