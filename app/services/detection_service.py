import logging
import threading
from typing import Any

import cv2
import numpy as np

from app.core.config import settings
from app.models.model_loader import get_models
from app.utils.file_handler import FileValidationError

logger = logging.getLogger(__name__)


class DetectionService:
    """Service for running YOLOv8 detections on images and frames."""

    def __init__(self) -> None:
        self.models = get_models()
        self._lock = threading.Lock()  # YOLO models are not safe to call from several threads

    def detect_image(self, image_path: str) -> dict[str, Any]:
        frame = cv2.imread(image_path)
        if frame is None:
            raise FileValidationError("Unable to read image file")
        return self.detect_frame(frame)

    def detect_frame(self, frame: np.ndarray) -> dict[str, Any]:
        detections: list[dict[str, Any]] = []
        annotated = frame
        with self._lock:
            for model in self.models:
                result = model.predict(source=frame, conf=settings.conf_threshold, verbose=False)[0]
                detections.extend(self._parse_detections(result))
                annotated = result.plot(img=annotated)

        return {
            "detections": detections,
            "annotated": annotated,
        }

    def _parse_detections(self, result: Any) -> list[dict[str, Any]]:
        detections: list[dict[str, Any]] = []
        if result.boxes is None or len(result.boxes) == 0:
            return detections

        names = result.names
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
            detections.append(
                {
                    "object": names.get(cls_id, str(cls_id)),
                    "confidence": conf,
                    "bbox": [x1, y1, x2, y2],
                }
            )

        return detections


def summarize(detections: list[dict[str, Any]]) -> dict[str, bool]:
    """Say which kinds of hazard were detected."""
    labels = {det["object"].lower() for det in detections}
    return {
        "weapon_detected": bool(labels - {"fire", "smoke"}),
        "fire_detected": "fire" in labels,
        "smoke_detected": "smoke" in labels,
    }
