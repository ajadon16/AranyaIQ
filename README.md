# AranyaIQ

**AI-Powered Forest Rights Intelligence & Geospatial Decision Support System**

AranyaIQ is a WebGIS and machine learning decision-support platform designed to assist transparent, evidence-led review of Forest Rights Act (FRA) claims in Odisha.

> **Important Notice:** All claim-level records, parcel polygons, and forest-screening zones in `data/processed/` are **synthetic demonstration data** (`SYNTHETIC_DEMO_NOT_GOVERNMENT_RECORD`). AI anomaly flags and rule-based cues are screening indicators for human review—never findings of fraud or legal violations.

---

## Features

- **Interactive WebGIS Explorer**: Satellite (Esri World Imagery), Street (OpenStreetMap), and Light (CartoDB Positron) basemaps; toggleable Parcel Polygons, Forest-Screening Zones, and District Centroids; search, multi-dimensional filters, and a Claim Detail Inspector.
- **AI/ML Anomaly Detection Engine**: `StandardScaler` + `IsolationForest` (`n_estimators=250`) scoring 7 geospatial and claim-level features, producing normalized Risk Indices (0–100), `High` / `Medium` / `Low` risk categories, explainable rule-based cues, and model evaluation summaries.
- **Analytics Dashboard**: Dynamic KPIs, Risk Category distribution, Claim Category breakdown, District-wise workload charts, and Official Odisha FRA reference statistics (Lok Sabha Unstarred Question 4452, status as of 28 Feb 2026).
- **Claim Review & CSV Export**: Searchable review queue, SQLite-backed persistence (`data/aranyaiq_reviews.db`) for review status and officer notes, and one-click CSV export of filtered records.
- **REST API (FastAPI)**: `/health`, `/api/claims`, `/api/claims/{claim_id}/review`, `/api/ml/summary`, and `/api/export/csv`.

---

## Technology Stack

- **Frontend / WebGIS**: Streamlit, Folium, `streamlit-folium`, Plotly
- **Backend API**: FastAPI, Uvicorn, Pydantic
- **ML & Data**: scikit-learn (`IsolationForest`, `StandardScaler`), pandas, numpy
- **Persistence**: SQLite (`app/storage.py`)
- **Testing**: pytest

---

## Local Setup & Execution

```bash
git clone https://github.com/ajadon16/AranyaIQ.git
cd AranyaIQ
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run the WebGIS Dashboard
```bash
streamlit run app/main.py
```

### Run the FastAPI Backend
```bash
uvicorn app.api:app --host 0.0.0.0 --port 8000
```

### Run Automated Tests
```bash
PYTHONPATH=. pytest -v
```

---

## Data Dictionary

See [DATA_DICTIONARY.md](DATA_DICTIONARY.md) for full field-level documentation of `demo_claims.csv` and the GeoJSON layers.
