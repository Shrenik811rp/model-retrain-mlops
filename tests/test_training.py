import pytest
from unittest.mock import patch, MagicMock
from src.train import train_model

@patch("src.train.np.mean")
@patch("src.train.mlflow")
def test_no_drift_allows_training(mock_mlflow, mock_mean):
    """Verify that training proceeds when data is within acceptable bounds."""
    # 1. Simulate Normal Data (mean 0.5 is within 0.5 +/- 0.2 threshold)
    mock_mean.return_value = 0.5
    # Configure mock as context manager
    mock_mlflow.start_run.return_value.__enter__.return_value = None

    # 2. Run
    train_model()

    # 3. Assertions
    mock_mlflow.start_run.assert_called()
    mock_mlflow.sklearn.log_model.assert_called()

@patch("src.train.np.mean")
@patch("src.train.mlflow")
def test_drift_detected_prevents_training(mock_mlflow, mock_mean):
    """Verify that training is aborted if significant data drift is detected."""
    # 1. Simulate Drifting Data (mean 0.9 is outside 0.5 +/- 0.2 threshold)
    mock_mean.return_value = 0.9

    # 2. Run
    train_model()

    # 3. Assertions: Training should never have started
    mock_mlflow.start_run.assert_not_called()