from fastapi import APIRouter, HTTPException, Query

from app.ml.predict import forecast_demand

router = APIRouter(
    prefix="/forecast",
    tags=["Demand Forecasting"]
)


@router.get("/{sku}")
def get_demand_forecast(
    sku: str,
    days: int = Query(default=7, ge=1, le=30)
):

    try:
        return forecast_demand(sku, days)

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )