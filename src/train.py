import os
import mlflow
import mlflow.sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_mlflow():
    """Helper to keep setup logic encapsulated."""
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("nyt_article_engagement_model")

def check_drift(data):
    """
    Quality Gate: Checks for data drift.
    In a real scenario, compare current data stats against a training baseline.
    """
    current_mean = np.mean(data)
    reference_mean = 0.5  # Assuming normalized data
    threshold = 0.2       # Define allowed tolerance
    
    drift_detected = abs(current_mean - reference_mean) > threshold
    
    if drift_detected:
        logger.warning(f"CRITICAL: Data drift detected! Mean: {current_mean:.4f} vs Reference: {reference_mean}")
    else:
        logger.info(f"Data quality check passed. Mean: {current_mean:.4f}")
        
    return drift_detected

def train_model():
    logger.info("Starting model training process...")
    
    # 1. Generate/Load Data
    X = np.random.rand(100, 5)
    y = np.random.rand(100)
    
    # 2. Run Data Quality Gate
    if check_drift(X):
        logger.error("Training aborted: Data drift check failed.")
        return # Stop execution here
        
    setup_mlflow()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

    # 3. Start MLflow Run
    with mlflow.start_run():
        params = {"n_estimators": 100, "max_depth": 5}
        model = RandomForestRegressor(**params)
        model.fit(X_train, y_train)
        
        # 4. Log metrics
        predictions = model.predict(X_test)
        mse = mean_squared_error(y_test, predictions)
        
        mlflow.log_params(params)
        mlflow.log_metric("mse", mse)
        
        # 5. Log Model to Registry
        mlflow.sklearn.log_model(sk_model=model, 
            artifact_path="random_forest_model", 
            registered_model_name="NytEngagementModel")
        
        logger.info(f"Model training complete. MSE: {mse}")

if __name__ == "__main__":
    train_model()