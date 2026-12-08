# System Architecture
## AI-powered Industrial Energy Optimisation and Anomaly Detection System

**Project:** AIHack26-PS12-Idea_iterators  
**Problem ID:** PS-12  
**Team:** Idea Iterators

---

## 1. Architecture Overview

The proposed system follows a modular architecture consisting of a React frontend, FastAPI backend, data preprocessing pipeline, machine learning modules, optimisation engine, and SQLite database.

The system accepts industrial energy consumption data through CSV uploads, processes the data, applies forecasting and anomaly detection models, and generates energy optimisation recommendations.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A["Industrial Energy Dataset (CSV)"] --> B["React Frontend"]
    U["User CSV Upload"] --> B

    B --> C["FastAPI Backend"]
    C --> D["Data Validation and Preprocessing"]
    D --> E["Processed Energy Data"]

    E --> F["Energy Forecasting Model"]
    E --> G["Anomaly Detection Model"]

    F --> H["Energy Demand Forecast"]
    G --> I["Anomaly Results and Explanations"]

    H --> J["Load Optimisation Engine"]
    I --> K["Anomaly Analysis"]

    J --> L["Cost and Savings Estimation"]
    K --> L

    L --> M["CO2 Reduction Estimation"]
    M --> N["SQLite Database"]

    N --> O["React Dashboard"]
    O --> P["Charts, Alerts and Recommendations"]
```

## 3. Architecture Components

### 3.1 Frontend Layer

**Technology:** React, Vite, JavaScript, CSS, Recharts

Responsibilities:

- Provides the user interface.
- Displays energy consumption information.
- Supports CSV dataset uploads.
- Shows forecasting results and anomaly alerts.
- Displays load optimisation recommendations.
- Presents estimated savings and CO2 information.

### 3.2 Backend Layer

**Technology:** Python and FastAPI

Responsibilities:

- Handles frontend API requests.
- Validates uploaded datasets.
- Processes energy consumption information.
- Connects the frontend with machine learning modules.
- Provides forecasting, anomaly detection, optimisation, and reporting APIs.

### 3.3 Data Processing Layer

**Technology:** Pandas and NumPy

Responsibilities:

- Reads CSV datasets.
- Validates required columns.
- Handles timestamps and missing values.
- Prepares data for machine learning.
- Generates processed datasets for analysis.

### 3.4 Machine Learning Layer

**Technology:** Scikit-learn and Joblib

The machine learning layer contains three major components.

**A. Energy Forecasting**

- Analyses historical energy consumption.
- Extracts relevant time-based features.
- Predicts future energy consumption.
- Provides hourly energy demand forecasts.

**B. Anomaly Detection**

- Identifies unusual energy consumption patterns.
- Detects unexpected consumption spikes.
- Provides information about detected anomalies.
- Supports explanations using relevant energy variables.

**C. Load Optimisation**

- Uses forecasted energy demand and configurable tariff settings.
- Identifies opportunities to shift flexible loads.
- Estimates potential electricity cost savings.

### 3.5 Database Layer

**Technology:** SQLite and SQLAlchemy

Responsibilities:

- Stores application settings.
- Maintains uploaded dataset information.
- Supports application data management.
- Provides persistent storage for application records.

### 3.6 Output Layer

The final results are presented through the React dashboard:

- Energy consumption visualisations.
- Future energy demand forecasts.
- Anomaly alerts and explanations.
- Load shifting recommendations.
- Estimated electricity cost savings.
- Estimated CO2 reduction.

## 4. Data Flow

1. The user uploads an industrial energy consumption CSV file.
2. The frontend sends the file to the FastAPI backend.
3. The backend validates and preprocesses the uploaded data.
4. The processed data is supplied to the machine learning modules.
5. The forecasting model predicts future energy consumption.
6. The anomaly detection model identifies unusual consumption patterns.
7. The optimisation engine generates load shifting recommendations based on configured tariffs and constraints.
8. The savings and emission modules estimate potential cost savings and CO2 reduction.
9. The results are returned through backend APIs.
10. The React dashboard displays the results using charts, alerts, and recommendations.

## 5. Technology Summary

| Layer | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Model Storage | Joblib |
| Database | SQLite, SQLAlchemy |
| Visualisation | Recharts |
| API Communication | Axios |

## 6. Execution Environment

- CPU-based execution.
- No GPU requirement.
- Local development environment.
- Open-source software and libraries.
- No paid cloud services required.

---

**Team Idea Iterators | AIHack26 | PS-12**