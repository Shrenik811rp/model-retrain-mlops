from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Ensure the 'src' directory is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from src.train import train_model

default_args = {
    'owner': 'ml_ops_engineer',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='ml_model_retraining_pipeline',
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule_interval='@daily',  # Or trigger based on drift
    catchup=False
) as dag:

    # Task: Execute the training logic
    training_task = PythonOperator(
        task_id='train_model',
        python_callable=train_model
    )

    training_task