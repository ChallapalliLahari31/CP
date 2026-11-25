
### Terminal 1 — Backend
```bash
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2 — Frontend
```bash
cd frontend
npm run dev
```

### Terminal 3 — Workload App (optional)
```bash
python workload-app/app.py
```

Open **http://localhost:5173** for the dashboard.

API docs: **http://localhost:8000/docs**

## Load Generator

Simulate traffic patterns against the workload app:

```bash
# Normal traffic
python load-generator/load_test.py --pattern normal --rate 100 --duration 60

# Gradually increasing traffic
python load-generator/load_test.py --pattern increasing --duration 120

# Sudden spike
python load-generator/load_test.py --pattern spike --duration 90

# Decreasing traffic
python load-generator/load_test.py --pattern decreasing --duration 120
```

Options:
- `--url` — Workload app URL (default: http://localhost:8080)
- `--rate` — Base requests/minute
- `--duration` — Total seconds
- `--pattern` — normal | increasing | spike | decreasing

# Predictive Autoscaling with Load Forecasting

A B.Tech capstone project that monitors containerized workloads, forecasts future traffic using machine learning, and proactively recommends (or applies) Kubernetes scaling decisions.

---
3. Increase Workload (Load Generator)

Open Terminal 3 in your project root directory.

Option 1: Normal Traffic

Generate 100 requests per minute for 60 seconds:

python load-generator/load_test.py --pattern normal --rate 100 --duration 60
Option 2: Gradually Increasing Traffic
python load-generator/load_test.py --pattern increasing --duration 120

This simulates workload that gradually increases over time.

Option 3: Sudden Traffic Spike (Recommended for Viva)
python load-generator/load_test.py --pattern spike --duration 90

This simulates a sudden increase in traffic, which is useful for demonstrating predictive scaling.

Option 4: High Workload

If you want to send a higher request rate:

python load-generator/load_test.py --pattern normal --rate 1000 --duration 120
## Project Objective

Improve on reactive Kubernetes Horizontal Pod Autoscaler (HPA) by **predicting future workload** and scaling **before** demand arrives.

| Reactive HPA | Predictive Autoscaling |
|---|---|
| Current load increases | Historical workload collected |
| CPU increases | ML model forecasts future load |
| HPA detects high CPU | Scaling engine calculates replicas |
| Pods created (delayed) | Kubernetes scaled proactively |

---

## Problem Statement

Traditional HPA reacts to **current** resource utilization. During traffic spikes, applications may experience latency or errors before new Pods are ready. Predictive autoscaling uses historical patterns and ML forecasting to scale ahead of expected demand.

---

## Architecture

```mermaid
flowchart TB
    User[User / Reviewer] --> Dashboard[React Dashboard]
    Dashboard --> API[FastAPI Backend]
    API --> Prediction[Prediction Service]
    Prediction --> ML[ML Forecasting Model]
    Prediction --> Scaling[Scaling Decision Engine]
    Scaling --> K8s[Kubernetes API]
    K8s --> Deployment[Demo Workload Deployment]
    Deployment --> Pods[Application Pods]
    Pods --> Prometheus[Prometheus]
    Prometheus --> Metrics[Historical Metrics]
    Metrics --> Prediction
    Prometheus --> Grafana[Grafana]
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React.js, Vite, Recharts |
| Backend | Python, FastAPI, Uvicorn |
| ML | Scikit-learn, Random Forest, Pandas, NumPy |
| Cloud Native | Docker, Kubernetes, Kubernetes Python Client |
| Monitoring | Prometheus, Grafana |
| Database | SQLite (scaling history) |

---

## Project Structure

```
predictive-autoscaling/
├── frontend/              # React dashboard
├── backend/               # FastAPI API, scaling, k8s client
├── ml/                    # ML training & prediction pipeline
├── workload-app/          # Demo containerized application
├── load-generator/        # Traffic simulation script
├── monitoring/            # Prometheus & Grafana configs
├── k8s/                   # Kubernetes manifests
├── data/                  # Historical workload CSV
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## How the System Works

1. **Collect** — Prometheus (or demo mode) gathers CPU, memory, request rate, and replica count.
2. **Preprocess** — Historical data is cleaned and feature-engineered (lags, rolling stats, time features).
3. **Forecast** — Random Forest predicts request rate for the next N minutes.
4. **Decide** — Scaling engine computes `ceil(predicted_load / requests_per_pod)` within min/max bounds.
5. **Act** — User applies scaling via dashboard; backend calls Kubernetes API (or simulates in demo mode).
6. **Record** — Scaling events stored in SQLite for audit and charts.

---

## Machine Learning Workflow

```mermaid
flowchart LR
    A[workload_history.csv] --> B[Clean Data]
    B --> C[Feature Engineering]
    C --> D[Train Random Forest]
    D --> E[saved_model/]
    E --> F[Predict Future Load]
    F --> G[Scaling Recommendation]
```

**Primary prediction target:** `request_rate` (requests/minute)

**Model:** Random Forest Regressor (replaceable with Prophet or LSTM later via `ml/model.py`)

Run training manually:
```bash
python ml/train.py
```

---

## HPA vs Predictive Autoscaling

| Aspect | HPA | Predictive |
|---|---|---|
| Trigger | Current CPU > threshold | ML predicted load |
| Timing | After load increases | Before load arrives |
| Data used | Current metrics | Historical + forecast |
| Scaling delay | ~30–60 seconds typical | Proactive |

> **Note:** Quantitative performance comparisons should come from your own experiments. The dashboard comparison page explains approaches without fabricating results.

---

## Installation

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- Kubernetes cluster — Minikube or Docker Desktop (for real mode)

### 1. Clone and setup Python environment

```bash
cd "Predictive auto scaling with loadforcasting"
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

### 2. Configure environment

```bash
copy .env.example .env
```

### 3. Generate data and train model

```bash
python ml/train.py
```

### 4. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

---

## Running in Demo Mode (Recommended for Viva)

Demo mode works **without Kubernetes or AWS**. Set `DEMO_MODE=true` in `.env`.

### Terminal 1 — Backend
```bash
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Terminal 2 — Frontend
```bash
cd frontend
npm run dev
```

### Terminal 3 — Workload App (optional)
```bash
python workload-app/app.py
```

Open **http://localhost:5173** for the dashboard.

API docs: **http://localhost:8000/docs**

### Demo Presentation Flow

1. Open dashboard — see metrics cards and charts
2. Click **Simulate Traffic Spike**
3. Click **Generate Prediction** — see predicted load increase
4. Click **Get Scaling Recommendation** — e.g., 3 → 6 Pods
5. Click **Apply Scaling** — confirm dialog, replicas update
6. View **Scaling Events** table and **HPA vs Predictive** comparison page

---

## Running with Docker Compose

```bash
docker-compose up --build
```

| Service | URL |
|---|---|
| Dashboard | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Workload App | http://localhost:8080 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 (admin/admin) |

---

## Running with Kubernetes

```bash
# Build images
docker build -t demo-workload:latest ./workload-app
docker build -t predictive-backend:latest -f backend/Dockerfile .

# Apply manifests
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/workload-deployment.yaml
kubectl apply -f k8s/workload-service.yaml
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/backend-service.yaml
kubectl apply -f k8s/hpa.yaml
```

Set `DEMO_MODE=false` in backend environment for real cluster mode.

---

## Load Generator

Simulate traffic patterns against the workload app:

```bash
# Normal traffic
python load-generator/load_test.py --pattern normal --rate 100 --duration 60

# Gradually increasing traffic
python load-generator/load_test.py --pattern increasing --duration 120

# Sudden spike
python load-generator/load_test.py --pattern spike --duration 90

# Decreasing traffic
python load-generator/load_test.py --pattern decreasing --duration 120
```

Options:
- `--url` — Workload app URL (default: http://localhost:8080)
- `--rate` — Base requests/minute
- `--duration` — Total seconds
- `--pattern` — normal | increasing | spike | decreasing

---

## API Documentation

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Backend health check |
| GET | `/api/metrics` | Current workload metrics |
| GET | `/api/prediction` | ML workload forecast |
| GET | `/api/scaling/recommendation` | Recommended replica count |
| POST | `/api/scaling/apply` | Apply scaling decision |
| GET | `/api/scaling/history` | Past scaling events |
| GET | `/api/model/status` | ML model status |
| GET | `/api/system/status` | System & config status |
| GET | `/api/charts/data` | Chart data for dashboard |
| GET | `/api/comparison/hpa` | HPA vs Predictive comparison |
| POST | `/api/demo/simulate-spike` | Simulate traffic spike (demo) |

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `DEMO_MODE` | `true` | Demo vs real cluster mode |
| `PROMETHEUS_URL` | `http://localhost:9090` | Prometheus server |
| `KUBERNETES_NAMESPACE` | `predictive-autoscaling` | Target namespace |
| `KUBERNETES_DEPLOYMENT` | `demo-workload` | Target deployment |
| `MIN_REPLICAS` | `1` | Minimum pod count |
| `MAX_REPLICAS` | `10` | Maximum pod count |
| `REQUESTS_PER_POD` | `200` | Capacity per pod (req/min) |
| `PREDICTION_HORIZON` | `5` | Forecast minutes ahead |
| `COOLDOWN_SECONDS` | `60` | Min time between scaling |

---

## Safety Mechanisms

- Replica count clamped to `[MIN_REPLICAS, MAX_REPLICAS]`
- No-op when recommended equals current replicas
- Configurable cooldown prevents oscillation
- Demo mode for safe presentations without cluster access

---

## Team Member Contributions

| Member | Role | Contribution |
|---|---|---|
| Member 1 | | Frontend dashboard, UI/UX |
| Member 2 | | Backend API, scaling engine |
| Member 3 | | ML pipeline, data preprocessing |
| Member 4 | | Kubernetes, Docker, monitoring |

*(Fill in names and actual contributions)*

---

## Future Enhancements

- [ ] Replace Random Forest with Prophet or LSTM
- [ ] Automated periodic scaling (cron/loop)
- [ ] Multi-metric prediction (CPU + request rate)
- [ ] Custom Prometheus metrics exporter
- [ ] A/B experiment framework for HPA vs Predictive
- [ ] Alerting via Grafana
- [ ] CI/CD pipeline with GitHub Actions

---

## License

Academic project — B.Tech Capstone 2026.
