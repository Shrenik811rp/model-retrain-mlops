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

# This will grab "http://mlflow:5000" from the docker-compose environment 
# OR default to "http://localhost:5000" if you run it locally on your laptop.
tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")

mlflow.set_tracking_uri(tracking_uri)
mlflow.set_experiment("nyt_article_engagement_model")


def train_model():
    logger.info("Starting model training process...")
    
    # 1. Generate dummy data (Replace this with your actual data source)
    X = np.random.rand(100, 5)
    y = np.random.rand(100)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

    # 2. Start MLflow Run
    with mlflow.start_run():
        params = {"n_estimators": 100, "max_depth": 5}
        model = RandomForestRegressor(**params)
        model.fit(X_train, y_train)
        
        # 3. Log metrics
        predictions = model.predict(X_test)
        mse = mean_squared_error(y_test, predictions)
        
        mlflow.log_params(params)
        mlflow.log_metric("mse", mse)
        
        # 4. Log Model to Registry
        mlflow.sklearn.log_model(sk_model=model, 
            artifact_path="random_forest_model", 
            registered_model_name="NytEngagementModel")
        
        logger.info(f"Model training complete. MSE: {mse}")

if __name__ == "__main__":
    train_model()