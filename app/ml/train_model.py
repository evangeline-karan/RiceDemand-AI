from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "models"

DATA_PATH = DATA_DIR / "sample_sales.csv"
MODEL_PATH = MODEL_DIR / "demand_model.pkl"

FEATURES = [
    "sku_code",
    "lag_1",
    "lag_7",
    "lag_14",
    "rolling_mean_7",
    "rolling_mean_30",
    "day_of_week",
    "month",
    "day_of_year"
]


def generate_sample_data():

    print("Generating simulated rice sales data...")

    dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=365,
        freq="D"
    )

    products = [
        ("CRI-PONNI-001", 48),
        ("CRI-IDLI-002", 34),
        ("CRI-BASMATI-003", 22)
    ]

    rows = []

    for index, (sku, base_demand) in enumerate(products):

        rng = np.random.default_rng(42 + index)

        for day_number, date in enumerate(dates):

            weekly_factor = [1.05, 1.03, 1.0, 1.0, 1.02, 1.12, 1.15][
                date.dayofweek
            ]

            seasonal_factor = (
                1 + 0.10 * np.sin(2 * np.pi * date.dayofyear / 365)
            )

            trend = day_number * 0.015

            noise = rng.normal(0, 3.5)

            demand = (
                base_demand * weekly_factor * seasonal_factor
                + trend
                + noise
            )

            rows.append({
                "date": date,
                "sku": sku,
                "quantity_sold": max(0, round(demand))
            })

    df = pd.DataFrame(rows)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(DATA_PATH, index=False)

    print(f"Dataset saved: {DATA_PATH}")
    print(f"Total records: {len(df)}")

    return df


def create_features(df, sku_mapping):

    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])

    df = df.sort_values(["sku", "date"])

    df["sku_code"] = df["sku"].map(sku_mapping)

    grouped = df.groupby("sku")["quantity_sold"]

    df["lag_1"] = grouped.shift(1)
    df["lag_7"] = grouped.shift(7)
    df["lag_14"] = grouped.shift(14)

    df["rolling_mean_7"] = grouped.transform(
        lambda x: x.shift(1).rolling(7).mean()
    )

    df["rolling_mean_30"] = grouped.transform(
        lambda x: x.shift(1).rolling(30).mean()
    )

    df["day_of_week"] = df["date"].dt.dayofweek
    df["month"] = df["date"].dt.month
    df["day_of_year"] = df["date"].dt.dayofyear

    df = df.dropna().copy()

    return df


def train_model():

    df = generate_sample_data()

    sku_mapping = {
        sku: index
        for index, sku in enumerate(sorted(df["sku"].unique()))
    }

    df = create_features(df, sku_mapping)

    cutoff_date = df["date"].max() - pd.Timedelta(days=30)

    train = df[df["date"] <= cutoff_date]
    test = df[df["date"] > cutoff_date]

    X_train = train[FEATURES]
    y_train = train["quantity_sold"]

    X_test = test[FEATURES]
    y_test = test["quantity_sold"]

    print("\nTraining Random Forest model...")

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=12,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    rmse = np.sqrt(
        mean_squared_error(y_test, predictions)
    )

    r2 = r2_score(y_test, predictions)

    print("\nModel Evaluation")
    print("-------------------------")
    print(f"MAE:  {mae:.2f}")
    print(f"RMSE: {rmse:.2f}")
    print(f"R2:   {r2:.4f}")

    # Train the final model using all available historical records.
    model.fit(df[FEATURES], df["quantity_sold"])

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    artifact = {
        "model": model,
        "sku_mapping": sku_mapping,
        "features": FEATURES
    }

    joblib.dump(artifact, MODEL_PATH)

    metrics = {
        "model": "Random Forest Regressor",
        "dataset": "Simulated demonstration data",
        "records": len(df),
        "mae": round(float(mae), 2),
        "rmse": round(float(rmse), 2),
        "r2": round(float(r2), 4)
    }

    with open(MODEL_DIR / "metrics.json", "w") as file:
        json.dump(metrics, file, indent=4)

    print("\nModel saved successfully!")
    print(f"Location: {MODEL_PATH}")


if __name__ == "__main__":
    train_model()