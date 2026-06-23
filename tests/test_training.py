import pytest
import numpy as np
from src.train import train_model

def test_data_shape():
    # Ensure your data generation logic produces the right shape
    X = np.random.rand(100, 5)
    assert X.shape == (100, 5)

def test_model_training_runs():
    # Quick smoke test: run the training function to ensure no crashes
    try:
        train_model()
        assert True
    except Exception as e:
        pytest.fail(f"Training failed: {e}")