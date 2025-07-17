# 🧠 Crypto Streaming & Machine Learning API

An intelligent FastAPI-powered backend that streams real-time crypto data, tracks Trump-indexed assets, and dynamically engineers features from market cap, volume, and historical pricing. 
It delivers live forecasts for BTC, ETH, and TRUMP through machine learning models — enhanced with direction classification, confidence scoring, versioning, and user authentication. 
Paired with a fully integrated Streamlit dashboard for monitoring, manual control, and signal health, this system offers a powerful lens into evolving market dynamics.
Confidence bars visualize model certainty in real time, allowing for rapid interpretation of directional strength and volatility.

---

## 🚀 Features

- 📡 Real-time data streaming (TRUMP, BTC, ETH)
- 🤖 ML-powered next-day price and directional predictions
- 🔁 `/predict/live` auto-uses latest TRUMP data from DB
- 🔐 Secure user registration and login with hashed passwords
- 🗃️ PostgreSQL backend with SQLAlchemy ORM
- 🧪 Swagger UI for interactive API testing
- 📊 Live interactive dashboard via Streamlit

---
## ⚙️ Dashboard Features

- **📥 Historical Data Fetching**
  - Triggered via subprocess from `historical_data_fetcher.py`
  - Fetches multi-coin historical market data from CoinGecko
  - Stores results in both CSV (`historical_crypto_data.csv`) and PostgreSQL

- **🧠 Model Training**
  - Runs embedded training logic inside the dashboard
  - Applies confidence scoring and stores trained outputs

- **📈 Predictions & Confidence**
  - Displays live predictions with confidence bars in the sidebar
  - Visualizes system certainty per coin using real-time progress indicators

- **🗂️ Status Monitoring**
  - Tracks last successful historical data fetch
  - Confirms DB connectivity and read/write permissions
  - Sidebar shows fetch timestamp and freshness indicators

- **🛠️ Manual Controls**
  - Dedicated button panel for triggering key workflows:
    - Historical fetch
    - Model training
    - Data resets (planned)

---

## 🐳 Architecture

| Layer           | Component                                         |
|---------------- |---------------------------------------------------|
| Frontend        | Streamlit dashboard                               |
| Fetch Engine    | `historical_data_fetcher.py` (subprocess trigger) |
| API Source      | CoinGecko REST API                                |
| Database        | PostgreSQL (via SQLAlchemy)                       |
| Containerization| Docker                                            |
| Communication   | Shared Docker network                             |

---


## 📦 Tech Stack

- **Backend:**              FastAPI + Uvicorn
- **Data + ML:**            pandas, scikit-learn, joblib
- **Database:**             PostgreSQL + SQLAlchemy
- **Security:**             passlib (bcrypt)
- **Client Interface:**     Streamlit dashboard

---
## 🛠️ Setup Instructions

## 1. Clone the Repository

- git clone https://GITHUBNAME@github.com/DataScientest-Studio/apr25_bde_int_opa_team_b.git



## 2. Run the docker-compose.yml
- docker-compose up -d

---
## 🚀 Access Interfaces

- Swagger API Docs: http://127.0.0.1:8000/docs

- Crypto Dashboard: http://localhost:8501
---

## 🧩 API Endpoints Overview

FastAPI-powered interface for prediction, classification, user interaction, and model diagnostics.

| Endpoint                     | Method | Description                                                                 |
|------------------------------|--------|-----------------------------------------------------------------------------|
| `/`                          | GET    | Welcome message to verify server is online.                                 |
| `/auth/register`             | POST   | Register a new user (`username`, `password`) via JSON payload.              |
| `/auth/login`                | POST   | Authenticate user credentials and return access token.                      |
| `/auth/validate`             | GET    | Validates session token and returns user information.                       |
| `/crypto/{symbol}`           | GET    | Fetch latest price for `TRUMP`, `BTC`, or `ETH` from database.              |
| `/predict`                   | POST   | Submit manual feature input for model-based price prediction.               |
| `/predict/live`              | GET    | Auto-predict using latest TRUMP data (live inference).                      |
| `/predict/btc`               | POST   | Predict BTC price using regression model.                                   |
| `/predict/eth`               | POST   | Predict ETH price using regression model.                                   |
| `/predict/trump`             | POST   | Predict TRUMP price via its regressor.                                      |
| `/confidence/btc`            | POST   | Return BTC confidence score based on input features.                        |
| `/confidence/eth`            | POST   | Return ETH confidence classification.                                       |
| `/classify/trump`            | POST   | Classify TRUMP trend direction (Up/Down).                                   |
| `/classify/btc`              | POST   | Classify BTC movement category.                                             |
| `/classify/eth`              | POST   | Classify ETH trend pattern.                                                 |
| `/status/models`             | GET    | View model metadata (version, availability, types).                         |
| `/signal/latest`             | GET    | Get latest prediction + confidence scores across all assets.                |
| `/metrics/volatility`        | GET    | Compute and return volatility metrics per coin.                             |
| `/manual/update`             | POST   | Override latest prediction with manual input (admin-level).                 |

> 📦 Responses are JSON-formatted. POST routes typically expect recent feature vectors as payload.


## 🧠 Machine Learning Models Overview

Six models trained for prediction and classification across BTC, ETH, and TRUMP. These models are loaded at startup and serve real-time inference through the API.

## 🧠 Machine Learning Models

This system deploys a hybrid suite of regression and classification models trained on engineered features derived from market cap, volume metrics, and recent pricing signals. 
Each model is versioned, tracked, and exposed via a FastAPI backend with real-time inference.

| Model              | Algorithm           | Target                     | Description |
|--------------------|---------------------|----------------------------|-------------|
| `btc_regressor`    | Linear Regression   | BTC price                  | Predicts future BTC price using historical price, volume trends, and cap/volume ratios. |
| `eth_regressor`    | Linear Regression   | ETH price                  | Forecasts ETH price by analyzing recent volume averages, market cap dynamics, and lag features. |
| `trump_regressor`  | Linear Regression   | TRUMP price                | Models TRUMP price trajectory using multi-day volume data, price lag, and cap-to-volume ratios. |
| `btc_classifier`   | Logistic Regression | BTC trend classification   | Classifies BTC directional movement using engineered sentiment and volatility features. |
| `eth_classifier`   | Logistic Regression | ETH trend classification   | Detects ETH trend zones using recent signal shifts and derived volume indicators. |
| `trump_classifier` | Random Forest       | TRUMP trend direction      | Evaluates TRUMP coin momentum based on custom features and behavioral patterns. |



> 📦 All models are pre-trained and loaded from `pkl/` at app startup using `joblib`.


---

## 🔍 Feature Inputs

All models ingest a mix of engineered features:
- 📊 `volume`, `market_cap`, `price_change`
- ⏳ Lagged metrics from previous time windows
- 🧮 Rolling averages & deltas
- 🧠 Manual user-input features for ad hoc predictions

---

## 🧪 Training Details

- All models trained on fetched historical data from CoinGecko (via the dashboard)
- Split by time windows: train/test for validation
- Models retrain on-demand via the dashboard "Train Models" button
- Performance metrics logged during each run for future analysis (planned)

---

## 📈 Prediction Integration

- Live predictions shown in the dashboard UI after training
- Sidebar displays confidence bars for classification certainty
- API routes support direct model calls (`/predict`, `/predict/live`)


---

