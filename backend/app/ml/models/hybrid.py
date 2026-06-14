"""Model 3: Hybrid CNN + Color Features."""

from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from app.ml.models.cnn import CNNModel


class HybridModel:
    """
    Combines CNN image features with RGB/HSV/LAB color features
    using a Random Forest regressor on concatenated feature vectors.
    """

    def __init__(self, cnn_model: CNNModel | None = None):
        self.cnn = cnn_model or CNNModel()
        self.regressor = RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
        self.is_fitted = False

    def _combine_features(self, images: np.ndarray, color_features: np.ndarray) -> np.ndarray:
        cnn_features = self.cnn.extract_features(images)
        if cnn_features.ndim == 1:
            cnn_features = cnn_features.reshape(1, -1)
        return np.hstack([cnn_features, color_features])

    def train(
        self,
        images: np.ndarray,
        color_features: np.ndarray,
        y: np.ndarray,
        test_size: float = 0.2,
    ) -> dict:
        combined = self._combine_features(images, color_features)
        X_train, X_val, y_train, y_val = train_test_split(
            combined, y, test_size=test_size, random_state=42
        )
        self.regressor.fit(X_train, y_train)
        self.is_fitted = True

        y_pred = self.regressor.predict(X_val)
        mae = float(mean_absolute_error(y_val, y_pred))
        rmse = float(np.sqrt(mean_squared_error(y_val, y_pred)))
        r2 = float(r2_score(y_val, y_pred))
        return {"mae": mae, "rmse": rmse, "r2_score": r2}

    def predict(self, image: np.ndarray, color_features: np.ndarray) -> float:
        combined = self._combine_features(image, color_features.reshape(1, -1))
        return float(self.regressor.predict(combined)[0])

    def save(self, regressor_path: str | Path, cnn_path: str | Path) -> None:
        joblib.dump(self.regressor, regressor_path)
        self.cnn.save(cnn_path)

    def load(self, regressor_path: str | Path, cnn_path: str | Path) -> None:
        self.regressor = joblib.load(regressor_path)
        self.cnn.load(cnn_path)
        self.is_fitted = True
