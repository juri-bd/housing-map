# Housing Map

Interactive housing and livability map for the Netherlands.

The project combines official CBS statistics with geographic municipality data to visualize housing-related factors on a map.

---

## Current Features

### Municipality Map

- Real Dutch municipality boundaries
- CBS Wijk- en Buurtkaart 2024 geometry
- Optimized GeoJSON export for frontend performance
- Interactive Leaflet map

### Income Layer

- CBS income data per municipality
- Automatic score normalization
- Municipality color visualization
- Clickable municipality information

---

## Tech Stack

### Backend

- Python
- FastAPI
- GeoPandas
- Pandas

### Frontend

- Leaflet
- Vanilla JavaScript
- GeoJSON

### Data Sources

- CBS Kerncijfers Wijken en Buurten 2024
- CBS Wijk- en Buurtkaart 2024

---

## Project Structure

```text
housing-map/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── cbs_loader.py
│       ├── geo_loader.py
│       ├── score_engine.py
│       │
│       ├── factors/
│       │   └── income.py
│       │
│       └── data/
│           └── cbs/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   │
│   └── data/
│       └── municipalities_2024.geojson
│
├── scripts/
│   └── export_municipalities.py
│
├── requirements.txt
└── README.md
```

---

## Current Data Flow

```text
CBS Income Data
        │
        ▼
cbs_loader.py
        │
        ▼
income.py
        │
        ▼
score_engine.py
        │
        ▼
export_municipalities.py
        │
        ▼
municipalities_2024.geojson
        │
        ▼
Leaflet Frontend
```

---

## Running the Project

### Backend

Start FastAPI:

```powershell
python -m uvicorn backend.app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

---

### Frontend

From the frontend directory:

```powershell
cd frontend
python -m http.server 8000
```

Frontend URL:

```text
http://localhost:8000
```

---

## Generating Municipality Data

After updating source datasets:

```powershell
python -m scripts.export_municipalities
```

This generates:

```text
frontend/data/municipalities_2024.geojson
```

The exported GeoJSON contains:

- Municipality geometry
- Municipality code
- Municipality name
- Income value
- Income score

---

## Current Scoring

### Income

CBS Measure:

```text
M000224
```

Description:

```text
Average income per resident
```

Normalization:

```text
15k income → score 0
60k income → score 100
```

---

## Future Factors

Planned factors include:

- Housing prices
- Housing affordability
- Public transport access
- Grocery access
- Healthcare access
- Schools
- Crime
- Flood risk
- Noise
- Green space
- Energy performance

Each factor will have:

- Raw value
- Normalized score
- Independent map layer

---

## Future Score Engine

The score engine will combine multiple factors:

```text
Income
+ Housing
+ Crime
+ Transport
+ Amenities
+ Environment
----------------
Final Score
```

Users will be able to:

- View individual factors
- Adjust weights
- Generate custom rankings
- Explore combined livability scores

---

## Notes

Raw CBS datasets are intentionally excluded from the repository.

The repository contains only optimized generated map assets and application code.

Source datasets can be downloaded directly from CBS and regenerated through the export pipeline.