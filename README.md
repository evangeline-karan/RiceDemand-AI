# 🌾 RiceDemand AI

### AI-Powered Rice Demand Forecasting & Inventory Management System

RiceDemand AI is a machine learning-powered business application designed to forecast future rice demand, manage inventory and identify low-stock products through an interactive dashboard.

The project combines Machine Learning, Backend Development, REST APIs, Database Management and Data Visualisation.

> **Project type:** Independent portfolio project using simulated sales data. This is not an official Chennai Rice Industries project.

## 🚀 Features

- **AI Demand Forecasting:** Predict future product demand using Random Forest Regression.
- **Inventory Management:** Add products and manage stock quantities.
- **Low-Stock Alerts:** Automatically identify products that reach or fall below their reorder levels.
- **REST API Development:** Backend services built with FastAPI.
- **Database Integration:** Persistent product and inventory storage using SQLite.
- **Interactive Dashboard:** Visualise historical sales, inventory statistics and AI forecasts.
- **API Documentation:** Interactive endpoint documentation using Swagger UI.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python 3.11 |
| Machine Learning | Scikit-learn, Random Forest |
| Data Processing | Pandas, NumPy |
| Backend | FastAPI, Uvicorn |
| Database | SQLite, SQLAlchemy |
| Data Validation | Pydantic |
| Dashboard | Streamlit |
| Visualisation | Plotly |
| Model Persistence | Joblib |
| Version Control | Git, GitHub |

## 🏗️ System Architecture

```text
                 Streamlit Dashboard
                         |
                         |
                    FastAPI Backend
                         |
          +--------------+--------------+
          |              |              |
      Products       Inventory      Forecasting
          |              |              |
          +--------------+--------------+
                         |
                  SQLite Database
                         |
                  Machine Learning
                   Random Forest
                         |
                 Demand Predictions
```

## 🧠 Machine Learning Model

The project uses a Random Forest Regressor to predict future rice demand.

### Dataset

A simulated dataset containing:

- 365 days of historical sales.
- 3 sample rice products.
- 1,095 total sales records.
- Daily sales quantities.

### Feature Engineering

- Previous day's sales.
- Sales from 7 days earlier.
- Sales from 14 days earlier.
- Rolling 7-day average.
- Rolling 30-day average.
- Day of the week.
- Month.
- Day of the year.

### Model Evaluation

The model was evaluated on the final 30 days of the generated time series.

| Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 3.38 |
| Root Mean Squared Error (RMSE) | 4.23 |
| R² Score | 0.8542 |

*These are results from the simulated demonstration dataset and should not be interpreted as real-world rice demand forecasting performance.*

## 📡 REST API Endpoints

### Products

| Method | Endpoint | Description |
|---|---|---|
| POST | `/products/` | Create a product |
| GET | `/products/` | Retrieve all products |
| GET | `/products/{id}` | Retrieve a product |
| PATCH | `/products/{id}` | Update product details |
| DELETE | `/products/{id}` | Delete a product |

### Inventory

| Method | Endpoint | Description |
|---|---|---|
| GET | `/inventory/low-stock` | Retrieve low-stock products |
| PATCH | `/inventory/{id}` | Update stock quantity |

### Demand Forecasting

| Method | Endpoint | Description |
|---|---|---|
| GET | `/forecast/{sku}?days=7` | Generate demand predictions |

## 📁 Project Structure

```text
RiceDemand-AI/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── products.py
│   │   ├── inventory.py
│   │   └── forecast.py
│   │
│   └── ml/
│       ├── __init__.py
│       ├── train_model.py
│       └── predict.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── sample_sales.csv
│
├── models/
│   ├── demand_model.pkl
│   └── metrics.json
│
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/evangeline-karan/RiceDemand-AI.git

cd RiceDemand-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Train the machine learning model

```bash
python -m app.ml.train_model
```

### 6. Start the FastAPI backend

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

### 7. Launch the Streamlit dashboard

Open another terminal, activate the virtual environment and run:

```bash
streamlit run dashboard/app.py
```

Dashboard URL:

http://localhost:8501

## 🔮 Future Enhancements

- Integration with real-world rice sales datasets.
- Advanced time-series forecasting models.
- Cloud deployment using AWS or Azure.
- Authentication and role-based access control.
- Automated inventory replenishment recommendations.
- Integration with external business applications.

## 👩‍💻 Author

**Evangeline Karan S**

M.Sc. Artificial Intelligence and Data Analytics

GitHub: https://github.com/evangeline-karan

LinkedIn: https://linkedin.com/in/karan-evangeline-s-344396296

---

*RiceDemand AI is an independent educational and portfolio project developed to demonstrate practical skills in Artificial Intelligence, Machine Learning and Backend Development.*
