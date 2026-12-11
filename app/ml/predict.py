from pathlib import Path

import joblib
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "sample_sales.csv"
MODEL_PATH = ROOT / "models" / "demand_model.pkl"


def forecast_demand(sku: str, days: int = 7):

    if not 1 <= days <= 30:
        raise ValueError("Forecast days must be between 1 and 30.")

    if not MODEL_PATH.exists() or not DATA_PATH.exists():
        raise FileNotFoundError("Train the model first.")

    artifact = joblib.load(MODEL_PATH)

    model = artifact["model"]
    sku_mapping = artifact["sku_mapping"]
    features = artifact["features"]

    if sku not in sku_mapping:
        raise ValueError("Unknown product SKU.")

    df = pd.read_csv(DATA_PATH, parse_dates=["date"])

    history = df[df["sku"] == sku].sort_values("date")

    if len(history) < 30:
        raise ValueError("At least 30 days of history is required.")

    quantities = history["quantity_sold"].astype(float).tolist()

    last_date = history["date"].iloc[-1]

    results = []

    for step in range(1, days + 1):

        forecast_date = last_date + pd.Timedelta(days=step)

        row = {
            "sku_code": sku_mapping[sku],
            "lag_1": quantities[-1],
            "lag_7": quantities[-7],
            "lag_14": quantities[-14],
            "rolling_mean_7": np.mean(quantities[-7:]),
            "rolling_mean_30": np.mean(quantities[-30:]),
            "day_of_week": forecast_date.dayofweek,
            "month": forecast_date.month,
            "day_of_year": forecast_date.dayofyear
        }

        input_data = pd.DataFrame([row])[features]

        prediction = float(model.predict(input_data)[0])

        prediction = max(0, prediction)

        quantities.append(prediction)

        results.append({
            "date": forecast_date.strftime("%Y-%m-%d"),
            "predicted_quantity": round(prediction, 2)
        })

    return {
        "sku": sku,
        "forecast": results,
        "total_predicted_demand": round(
            sum(item["predicted_quantity"] for item in results), 2
        )
    }