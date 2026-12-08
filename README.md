# AIHack26-PS12-Idea_iterators

## AI-powered Industrial Energy Optimisation and Anomaly Detection System

An AI-powered solution for monitoring industrial energy consumption, forecasting future energy demand, detecting unusual energy usage, and recommending cost-effective load shifting.

---

## 1. Hackathon Details

- **Hackathon:** AIHack26
- **Problem ID:** PS-12
- **Problem Statement:** Industrial Energy Optimisation & Anomaly Detection
- **Domain:** Manufacturing
- **Team Name:** Idea Iterators

## 2. Team Details

## 2. Team Details

**Team Name:** Idea Iterators  
**Problem ID:** PS-12  
**Team Size:** 7 Members  
**College:** G Pullaiah College of Engineering and Technology

| Role | Name | Roll Number | College |
|---|---|---|---|
| Team Lead | Shaik Ghous Unnissa | 24ATA31157 | GPCET |
| Team Member 2 | Shaik Ayesha Naaz | 24ATA31156 | GPCET |
| Team Member 3 | Shaik Afeefa Taranum | 24ATA31154 | GPCET |
| Team Member 4 | Shaik M Ayesha Begum | 24ATA31159 | GPCET |
| Team Member 5 | Shaik Sajida | 24ATA31166 | GPCET |
| Team Member 6 | V Saima Nigar | 24ATA31181 | GPCET |
| Team Member 7 | Afnaan Nida | 24ATA31004 | GPCET |
## 3. Problem Overview

Industrial facilities consume large amounts of electricity. Unexpected energy spikes, inefficient usage, and peak-hour electricity tariffs can increase operating costs.

Our solution uses machine learning and data analysis to:

- Forecast hourly and daily energy consumption.
- Detect unusual energy consumption patterns.
- Identify potential energy wastage.
- Recommend shifting flexible loads to lower-tariff periods.
- Estimate potential electricity cost savings and CO₂ reduction.

## 4. Key Features

1. **Energy Dashboard:** Displays energy consumption and important statistics.
2. **Energy Monitoring:** Tracks consumption patterns.
3. **AI Forecasting:** Predicts future energy demand.
4. **Anomaly Detection:** Identifies unusual energy usage.
5. **Load Optimisation:** Recommends cost-effective load shifting.
6. **Savings & CO₂:** Estimates potential cost and emission savings.
7. **Data Management:** Supports CSV upload and dataset selection.
8. **Settings:** Allows tariff and optimisation configuration.

## 5. Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Charts | Recharts |
| Backend | Python, FastAPI |
| Machine Learning | Scikit-learn, NumPy, Pandas |
| Database | SQLite, SQLAlchemy |
| Model Storage | Joblib |
| API Communication | Axios |

## 6. Project Architecture

```text
User
  |
  v
React Frontend
  |
  v
FastAPI Backend
  |
  +------> CSV Data Management
  |
  +------> Data Preprocessing
  |
  +------> Forecasting Model
  |
  +------> Anomaly Detection Model
  |
  +------> Load Optimisation
  |
  v
Savings and CO2 Estimation
  |
  v
Dashboard and Visual Reports
```

## 7. Project Structure

```text
AIHack26-PS12-Idea_iterators/
|
+-- backend/
|   +-- app/
|   |   +-- api/
|   |   +-- core/
|   |   +-- schemas/
|   |   +-- services/
|   |   +-- utils/
|   +-- requirements.txt
|
+-- frontend/
|   +-- src/
|   |   +-- components/
|   |   +-- context/
|   |   +-- hooks/
|   |   +-- pages/
|   |   +-- services/
|   |   +-- styles/
|
+-- data/
|   +-- raw/
|   +-- processed/
|   +-- sample/
|
+-- docs/
|
+-- ml/
|   +-- forecasting/
|   +-- anomaly_detection/
|   +-- optimisation/
|   +-- evaluation/
|   +-- saved_models/
|
+-- scripts/
|
+-- tests/
|
+-- requirements.txt
+-- README.md
+-- .gitignore
```

## 8. Dataset Information

**Primary Dataset:** Steel Industry Energy Consumption

**Source:** UCI Machine Learning Repository

https://archive.ics.uci.edu/dataset/851/steel+industry+energy+consumption

The dataset contains industrial energy consumption measurements and related electrical parameters.

A separate simulated dataset is also used for testing unusual consumption patterns.

## 9. Installation and Setup

### Prerequisites

- Python 3.13
- Node.js and npm
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/shaikghousunnissa123/AIHack26-PS12-Idea_iterators.git
cd AIHack26-PS12-Idea_iterators
```

### Step 2: Set up the Python environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3: Install backend dependencies

```powershell
python -m pip install -r backend/requirements.txt
```

### Step 4: Start the backend

From the project root:

```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### Step 5: Install frontend dependencies

Open a second terminal:

```powershell
cd frontend
npm install
```

### Step 6: Start the frontend

```powershell
npm run dev
```

Open the local URL displayed in the terminal, usually:

http://localhost:5173

## 10. Model Evaluation

The project evaluates forecasting and anomaly detection using test datasets.

Evaluation metrics include:

- Forecasting: Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and Mean Absolute Percentage Error (MAPE).
- Anomaly Detection: Precision, Recall, and F1-score where labelled test data is available.
- Optimisation: Simulated electricity cost savings.

Actual evaluation results will be documented in `docs/model_evaluation.md`.

## 11. Hardware and Execution

- CPU-based execution.
- No GPU required.
- No paid cloud services required.
- Open-source development tools and libraries.

## 12. Future Enhancements

- Production schedule optimisation.
- Improved machine-level energy monitoring.
- More advanced forecasting models.
- Real-time industrial sensor integration.

## 13. Repository

GitHub: https://github.com/shaikghousunnissa123/AIHack26-PS12-Idea_iterators

---

**Team Idea Iterators | AIHack26 | PS-12**