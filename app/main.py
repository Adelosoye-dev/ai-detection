import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import live_router, router
from app.api.ui_routes import live_router as ui_live_router
from app.api.ui_routes import router as ui_router
from app.core.config import settings
from app.core.logger import setup_logging
from app.models.model_loader import get_models
from app.services.detection_service import DetectionService
from app.services.camera_monitor import CameraMonitor
from app.services.stream_manager import StreamManager
from app.services.screen_monitor import ScreenMonitor


def create_app() -> FastAPI:
    setup_logging()
    # StaticFiles requires these directories to exist when it is mounted
    os.makedirs("results", exist_ok=True)
    os.makedirs(settings.results_stream_recordings_dir, exist_ok=True)
    application = FastAPI(title=settings.app_name, docs_url=None, redoc_url=None)

    # Serve the Swagger files ourselves: the default CDN is blocked on some networks
    application.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

    @application.get("/docs", include_in_schema=False)
    async def swagger_docs() -> HTMLResponse:
        return get_swagger_ui_html(
            openapi_url="/openapi.json",
            title=f"{settings.app_name} - Swagger UI",
            swagger_js_url="/static/swagger/swagger-ui-bundle.js",
            swagger_css_url="/static/swagger/swagger-ui.css",
            swagger_favicon_url="/static/swagger/favicon-32x32.png",
        )

    @application.middleware("http")
    async def reject_large_uploads(request: Request, call_next):
        # Check the declared size first, so a huge body is never read or parsed
        limit = settings.max_upload_mb * 1024 * 1024
        length = request.headers.get("content-length", "")
        if limit and length.isdigit() and int(length) > limit + 1024 * 1024:
            return JSONResponse({"detail": f"File is larger than {settings.max_upload_mb} MB"}, status_code=413)
        return await call_next(request)

    application.include_router(router)
    application.include_router(ui_router)
    application.mount("/results", StaticFiles(directory="results"), name="results")
    if settings.enable_live_monitoring:
        application.include_router(live_router)
        application.include_router(ui_live_router)
        application.mount(
            "/recordings",
            StaticFiles(directory=settings.results_stream_recordings_dir),
            name="stream-recordings",
        )

    @application.on_event("startup")
    def startup_event() -> None:
        # Ensure directories exist
        for path in [
            settings.upload_images_dir,
            settings.upload_videos_dir,
            settings.results_images_dir,
            settings.results_alerts_dir,
            settings.results_screen_alerts_dir,
            settings.results_screen_recordings_dir,
            settings.results_camera_alerts_dir,
            settings.results_camera_recordings_dir,
            settings.results_stream_recordings_dir,
        ]:
            import os

            os.makedirs(path, exist_ok=True)

        # Warm models
        get_models()
        # Shared services
        detection_service = DetectionService()
        application.state.detection_service = detection_service
        application.state.screen_monitor = ScreenMonitor(detection_service)
        application.state.camera_monitor = CameraMonitor(detection_service)
        application.state.stream_manager = StreamManager(detection_service)

    return application


app = create_app()
