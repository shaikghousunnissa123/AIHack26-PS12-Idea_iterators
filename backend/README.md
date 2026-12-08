# PS-12 Energy AI — Backend

AI-powered industrial energy monitoring, forecasting, anomaly detection, and tariff-aware load optimisation backend built with **FastAPI**, **Pandas**, **NumPy**, and **Scikit-learn**.

## Python Environment Note

If `.venv` inside OneDrive fails with `ImportError: DLL load failed while importing offsets: An Application Control policy has blocked this file`, use the verified system Python 3.13 interpreter (or a virtual environment outside OneDrive):

```powershell
C:\Users\ghous\AppData\Local\Programs\Python\Python313\python.exe
```

## Starting the Backend (Without `.venv` Reload Loops)

Run from the project root (`C:\Users\ghous\OneDrive\Desktop\ps12`):

```powershell
C:\Users\ghous\AppData\Local\Programs\Python\Python313\python.exe -m uvicorn backend.app.main:app --reload --reload-dir backend --reload-dir ml
```

Using `--reload-dir backend --reload-dir ml` prevents Uvicorn from watching `.venv` or `data/` files and eliminates continuous reload loops.

- Root: `http://127.0.0.1:8000/`
- Health: `http://127.0.0.1:8000/health`
- Swagger UI: `http://127.0.0.1:8000/docs`

## Running Tests

```powershell
C:\Users\ghous\AppData\Local\Programs\Python\Python313\python.exe -m pytest tests -v
```

## API Endpoints

- `GET /` — Backend status
- `GET /health` — Health check
- `POST /api/data/upload` — Upload & validate CSV dataset
- `GET /api/data/datasets` — List uploaded datasets
- `POST /api/data/select` — Select active dataset
- `GET /api/data/preview` — Preview dataset rows
- `GET /api/data/stats` — Dataset diagnostics & summary stats
- `GET /api/data/active` — Active dataset metadata
- `GET /api/energy/summary` — Energy consumption summary & peak periods
- `GET /api/energy/series` — Raw/hourly/daily/monthly chart series
- `POST /api/energy/simulated` — Generate a simulated reading
- `GET /api/energy/simulated` — List recent simulated readings
- `POST /api/forecasting/train` — Train hourly or daily forecasting model (Joblib)
- `POST /api/forecasting/predict` / `GET /api/forecasting/predict` — Predict future kWh
- `GET /api/forecasting/status` — Check model training status & metrics
- `POST /api/anomalies/detect` / `GET /api/anomalies/detect` — Detect & explain anomalies
- `POST /api/optimisation/run` / `GET /api/optimisation/run` — Tariff-aware load shifting
- `GET /api/optimisation/savings` — Cost savings summary (INR)
- `GET /api/optimisation/emissions` — CO2 emissions & reduction summary
- `GET /api/reports/summary` — Combined dashboard report
- `GET /api/reports/export?format=csv|json` — Export report
- `GET /api/settings` / `PUT /api/settings` — Retrieve or update tariffs, emission factor & constraints
