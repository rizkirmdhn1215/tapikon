"""Color feature extraction: RGB, HSV, LAB statistics."""

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class ColorFeatures:
    rgb_mean: list[float]
    rgb_std: list[float]
    hsv_mean: list[float]
    hsv_std: list[float]
    lab_mean: list[float]
    lab_std: list[float]

    def to_vector(self) -> np.ndarray:
        """Flatten all features into a single 18-dimensional vector."""
        return np.array(
            self.rgb_mean + self.rgb_std
            + self.hsv_mean + self.hsv_std
            + self.lab_mean + self.lab_std,
            dtype=np.float32,
        )

    def to_dict(self) -> dict:
        return {
            "rgb_mean": self.rgb_mean,
            "rgb_std": self.rgb_std,
            "hsv_mean": self.hsv_mean,
            "hsv_std": self.hsv_std,
            "lab_mean": self.lab_mean,
            "lab_std": self.lab_std,
        }

    @staticmethod
    def feature_dim() -> int:
        return 18


def extract_color_features(image: np.ndarray) -> ColorFeatures:
    """Extract RGB, HSV, and LAB mean/std from BGR image."""
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

    def channel_stats(arr: np.ndarray) -> tuple[list[float], list[float]]:
        flat = arr.reshape(-1, arr.shape[-1]).astype(np.float32)
        return flat.mean(axis=0).tolist(), flat.std(axis=0).tolist()

    rgb_mean, rgb_std = channel_stats(rgb)
    hsv_mean, hsv_std = channel_stats(hsv)
    lab_mean, lab_std = channel_stats(lab)

    return ColorFeatures(
        rgb_mean=rgb_mean,
        rgb_std=rgb_std,
        hsv_mean=hsv_mean,
        hsv_std=hsv_std,
        lab_mean=lab_mean,
        lab_std=lab_std,
    )
