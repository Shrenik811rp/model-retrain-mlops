from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'ml_ops_engineer',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='ml_retraining_pipeline',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False
) as dag:

    # Task: Execute the training script inside the container
    # 'env' injects configuration at runtime
    train_model_task = BashOperator(
        task_id='train_model_task',
        bash_command='python /opt/airflow/src/train.py',
        env={
            'MLFLOW_TRACKING_URI': 'http://mlflow-server:5000',
            'PYTHONPATH': '/opt/airflow'  # Ensures 'src' is importable
        }
    )