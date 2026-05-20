from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.cbs_loader import get_value
from backend.app.factors.income import INCOME_PER_RESIDENT, normalize_income
from backend.app.geo_loader import load_municipality_polygons

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Housing map backend is running"}


@app.get("/income/{area_code}")
def get_income(area_code: str):
    income_value = get_value(area_code, INCOME_PER_RESIDENT)
    income_score = normalize_income(income_value)

    return {
        "area_code": area_code,
        "income": income_value,
        "income_score": income_score
    }


@app.get("/municipalities/geojson")
def get_municipality_geojson():
    gdf = load_municipality_polygons()
    return gdf.__geo_interface__