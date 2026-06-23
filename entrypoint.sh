#!/bin/bash
set -e

# Initialize the database
echo "Running database migrations..."
airflow db migrate

# Create user only if they don't exist
if ! airflow users list | grep -q "admin"; then
    echo "Creating admin user..."
    airflow users create \
        --username admin \
        --firstname Admin \
        --lastname User \
        --role Admin \
        --email admin@example.com \
        --password admin
fi

# Start Airflow
echo "Starting Airflow..."
exec airflow standalone