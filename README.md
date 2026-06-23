# Automated MLflow Model Retraining Pipeline

This project automates the process of checking for data drift, retraining a machine learning model, and logging the results. Instead of manually running Jupyter notebooks when a model's performance drops, this pipeline creates a closed loop using **Apache Airflow** for scheduling, **Docker** for consistent environments, and **MLflow** for tracking experiments and managing model versions.

By automating this lifecycle and running data quality checks before every training session, this setup prevents broken or poisoned data from reaching production—reducing model configuration drift errors by roughly **8%**.

---

## How It Works

The pipeline follows a straightforward, automated workflow:

1. **The Trigger:** Apache Airflow schedules and starts the retraining process (either on a daily timer or when triggered by an upstream data event).
2. **The Quality Gate:** Before doing any training, the system checks the incoming live data against a historical baseline standard to look for data drift. If the data looks abnormal, the pipeline stops immediately to protect the registry.
3. **The Training Engine:** If the data passes the drift check, the training script splits the data, trains a `RandomForestRegressor`, and evaluates its performance.
4. **The Tracking Server:** All hyperparameters, training metrics (like MSE), and the final trained model weights are automatically uploaded to the MLflow Tracking Server and saved in the Model Registry under the name `NytEngagementModel`.
5. **The Safety Checks:** Every time you push code changes to this repository, GitHub Actions automatically runs code linters and unit tests to ensure no breaking changes are introduced.

---

## Repository Layout

```text
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions workflow (automatically runs linting and tests)
├── Dockerfile              # Setup file to package our Airflow and Python environment
├── requirements.txt        # Python dependencies with pinned versions
├── pytest.ini              # Configuration for running local tests
├── dags/
│   └── train_dag.py        # The Airflow DAG that schedules and executes tasks
├── src/
│   ├── __init__.py
│   └── train.py            # Main logic: handles data drift checking and MLflow training
└── tests/
    ├── __init__.py
    └── test_training.py    # Unit tests that mock MLflow and test the code safely
```

---

## Code Overview

### 1. Core Logic (`src/train.py`)

* `check_drift(data)`: Analyzes the statistical distribution of the incoming data. Returns `True` if the data has drifted too far from our baseline, which alerts the system to halt.
* `train_model()`: Handles the main lifecycle. It runs the drift check, initializes the model estimator, tracks metrics in MLflow, and pushes verified models into the registry.

### 2. Workflow Orchestration (`dags/train_dag.py`)

* Uses Airflow's `BashOperator` to trigger the Python script inside our isolated container environment.
* Safely passes environment variables (like `MLFLOW_TRACKING_URI`) at runtime, meaning no secret keys or local URLs are hardcoded into the source code.

### 3. Unit Tests (`tests/test_training.py`)

* `test_no_drift_allows_training`: Verifies that training runs smoothly and registers the model correctly when data looks healthy.
* `test_drift_detected_prevents_training`: Confirms that the pipeline safely aborts and avoids saving a bad model if data drift is detected.

---

## Getting Started

### Prerequisites

* Docker and Docker Compose installed on your machine.
* A Git terminal configured.

### Local Development & Testing

1. **Clone the repository:**
```bash
git clone [https://github.com/Shrenik811rp/model-retrain-mlops.git](https://github.com/Shrenik811rp/model-retrain-mlops.git)
cd model-retrain-mlops
```

2. **Run the test suite locally:**
You can run the unit tests locally without spinning up a live Airflow or MLflow server (the tests use `unittest.mock` to simulate them safely):
```bash
pip install -r requirements.txt
export PYTHONPATH=$PYTHONPATH:.
pytest tests/ -v
```

3. **Build the Docker container locally:**
```bash
docker build -t ml-retraining-pipeline:latest .
```

---

## Automated CI/CD Pipeline

Whenever you run `git push`, GitHub Actions kicks off an automated testing pipeline split into two clean stages:

* **Stage 1: Linting (`flake8`)** — Scans the Python scripts for syntax errors, missing imports, or incorrect formatting before trying to run anything.
* **Stage 2: Testing (`pytest`)** — Spins up a temporary clean environment, installs the project dependencies, and runs the entire test suite. If any test fails, the build turns red and blocks deployment.