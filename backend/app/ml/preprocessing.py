"""OpenCV image preprocessing pipeline for titration indicator analysis."""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import cv2
import numpy as np


@dataclass
class PreprocessResult:
    original_path: str
    processed_image: np.ndarray
    cropped_image: np.ndarray
    crop_bbox: tuple[int, int, int, int]
    resized_image: np.ndarray


def load_image(image_path: str | Path) -> np.ndarray:
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f"Unable to read image: {image_path}")
    return image


def white_balance_grayworld(image: np.ndarray) -> np.ndarray:
    """Gray-world white balance correction."""
    result = image.astype(np.float32)
    avg_b, avg_g, avg_r = cv2.mean(result)[:3]
    avg_gray = (avg_b + avg_g + avg_r) / 3.0
    scale = np.array([avg_gray / (avg_b + 1e-6), avg_gray / (avg_g + 1e-6), avg_gray / (avg_r + 1e-6)])
    result *= scale
    return np.clip(result, 0, 255).astype(np.uint8)


def normalize_brightness(image: np.ndarray, target_mean: float = 128.0) -> np.ndarray:
    """Normalize image brightness to target mean luminance."""
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a, b = cv2.split(lab)
    current_mean = np.mean(l_channel)
    delta = target_mean - current_mean
    l_channel = np.clip(l_channel.astype(np.float32) + delta, 0, 255).astype(np.uint8)
    lab = cv2.merge([l_channel, a, b])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def detect_liquid_region(image: np.ndarray) -> tuple[int, int, int, int]:
    """
    Detect beaker/flask liquid region using color saturation and contour analysis.
    Returns (x, y, w, h) bounding box.
    """
    h, w = image.shape[:2]
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    saturation = hsv[:, :, 1]
    _, mask = cv2.threshold(saturation, 25, 255, cv2.THRESH_BINARY)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        margin_x, margin_y = int(w * 0.15), int(h * 0.15)
        return margin_x, margin_y, w - 2 * margin_x, h - 2 * margin_y

    largest = max(contours, key=cv2.contourArea)
    x, y, bw, bh = cv2.boundingRect(largest)

    pad = 5
    x = max(0, x - pad)
    y = max(0, y - pad)
    bw = min(w - x, bw + 2 * pad)
    bh = min(h - y, bh + 2 * pad)
    return x, y, bw, bh


def resize_image(image: np.ndarray, size: tuple[int, int] = (224, 224)) -> np.ndarray:
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA)


def preprocess_pipeline(
    image_path: str | Path,
    output_dir: Optional[str | Path] = None,
    save_cropped: bool = True,
) -> PreprocessResult:
    """
    Full preprocessing pipeline:
    1. Load image
    2. Resize to 224x224 (after crop for CNN input)
    3. White balance correction
    4. Brightness normalization
    5. Detect beaker/flask region
    6. Crop liquid area
    """
    image = load_image(image_path)
    balanced = white_balance_grayworld(image)
    normalized = normalize_brightness(balanced)
    x, y, w, h = detect_liquid_region(normalized)
    cropped = normalized[y : y + h, x : x + w]
    resized = resize_image(cropped, (224, 224))

    cropped_path = None
    if save_cropped and output_dir:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        stem = Path(image_path).stem
        cropped_path = output_dir / f"{stem}_cropped.jpg"
        cv2.imwrite(str(cropped_path), resized)

    return PreprocessResult(
        original_path=str(image_path),
        processed_image=normalized,
        cropped_image=cropped,
        crop_bbox=(x, y, w, h),
        resized_image=resized,
    )
