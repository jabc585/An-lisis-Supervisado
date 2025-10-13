import numpy as np

from backend.app.model import SatisfactionModel


class StubModel:
    def __init__(self, features):
        self.feature_names_in_ = np.array(features)

    def predict(self, X):
        return np.array([1])

    def predict_proba(self, X):
        return np.array([[0.3, 0.7]])


def test_model_predict_minimal():
    sm = SatisfactionModel()
    sm.loaded_models["stub"] = StubModel(["a"])  # inject stub as active
    sm.current_model = "stub"

    out = sm.predict({"a": 0})
    assert "prediction" in out and "probabilities" in out
