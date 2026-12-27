from functools import lru_cache

from ultralytics import YOLO

from app.core.config import settings


@lru_cache(maxsize=1)
def get_models() -> tuple[YOLO, ...]:
    """Load and cache the gun model and, if enabled, the fire/smoke model."""

    paths = [settings.model_path]
    if settings.enable_fire_detection:
        paths.append(settings.fire_model_path)
    return tuple(YOLO(path) for path in paths)
