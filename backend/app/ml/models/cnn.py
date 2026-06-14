"""Model 2: CNN Regression for pH estimation."""

from pathlib import Path
from typing import Optional

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


def build_cnn_model(input_shape: tuple[int, int, int] = (224, 224, 3)) -> keras.Model:
    """
    CNN Architecture:
    Conv2D(32) -> ReLU -> MaxPooling
    Conv2D(64) -> ReLU -> MaxPooling
    Conv2D(128) -> ReLU -> MaxPooling
    Flatten -> Dense(256) -> Dropout(0.5) -> Dense(1)
    """
    model = keras.Sequential([
        layers.Input(shape=input_shape),
        layers.Conv2D(32, (3, 3), activation="relu", padding="same"),
        layers.MaxPooling2D((2, 2)),
        layers.Conv2D(64, (3, 3), activation="relu", padding="same"),
        layers.MaxPooling2D((2, 2)),
        layers.Conv2D(128, (3, 3), activation="relu", padding="same"),
        layers.MaxPooling2D((2, 2)),
        layers.Flatten(),
        layers.Dense(256, activation="relu"),
        layers.Dropout(0.5),
        layers.Dense(1),
    ], name="cnn_ph_regressor")

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss="mse",
        metrics=["mae", keras.metrics.RootMeanSquaredError(name="rmse")],
    )
    return model


class CNNModel:
    def __init__(self):
        self.model: Optional[keras.Model] = None

    def build(self, learning_rate: float = 0.001) -> keras.Model:
        self.model = build_cnn_model()
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
            loss="mse",
            metrics=["mae", keras.metrics.RootMeanSquaredError(name="rmse")],
        )
        return self.model

    def train(
        self,
        X: np.ndarray,
        y: np.ndarray,
        epochs: int = 50,
        batch_size: int = 32,
        validation_split: float = 0.2,
        tensorboard_log_dir: Optional[str] = None,
        callbacks: Optional[list] = None,
    ) -> keras.callbacks.History:
        if self.model is None:
            self.build()

        cb = callbacks or []
        if tensorboard_log_dir:
            cb.append(keras.callbacks.TensorBoard(log_dir=tensorboard_log_dir))

        return self.model.fit(
            X, y,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=validation_split,
            callbacks=cb,
            verbose=1,
        )

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.model is None:
            raise RuntimeError("Model not built")
        return self.model.predict(X, verbose=0).flatten()

    def predict_single(self, image: np.ndarray) -> float:
        if image.ndim == 3:
            image = np.expand_dims(image, axis=0)
        image = image.astype(np.float32) / 255.0
        return float(self.predict(image)[0])

    def save(self, path: str | Path) -> None:
        if self.model is None:
            raise RuntimeError("Model not built")
        self.model.save(path)

    def load(self, path: str | Path) -> None:
        self.model = keras.models.load_model(path)

    def extract_features(self, X: np.ndarray) -> np.ndarray:
        """Extract penultimate layer features for hybrid model."""
        if self.model is None:
            raise RuntimeError("Model not built")
        feature_model = keras.Model(
            inputs=self.model.input,
            outputs=self.model.layers[-3].output,
        )
        if X.ndim == 3:
            X = np.expand_dims(X, axis=0)
        X = X.astype(np.float32) / 255.0
        return feature_model.predict(X, verbose=0)
