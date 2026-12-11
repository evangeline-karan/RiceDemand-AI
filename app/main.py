from fastapi import FastAPI

from app.database import Base, engine
from app import models
from app.routers import products, inventory, forecast

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="RiceDemand AI",
    description=(
        "AI-powered Rice Demand Forecasting "
        "and Inventory Management System"
    ),
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to RiceDemand AI!",
        "project": "Rice Demand Forecasting System",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "RiceDemand AI"
    }


# Register API routers
app.include_router(products.router)
app.include_router(inventory.router)
app.include_router(forecast.router)