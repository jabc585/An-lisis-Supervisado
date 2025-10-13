import numpy as np

from backend.app.preprocessing import DataPreprocessor


class DummyModel:
    def __init__(self, features):
        self.feature_names_in_ = np.array(features)


def test_preprocess_basic_no_nans_and_expected_columns():
    pre = DataPreprocessor()
    model = DummyModel(["a", "b"])  # expected order/columns

    df = pre.preprocess_for_model(model, {"a": 1})  # missing b should be created and filled

    assert list(df.columns) == ["a", "b"]
    assert not df.isna().any().any()
