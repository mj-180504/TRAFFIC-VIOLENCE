"""API routers package."""
from app.routers.videos import router as videos_router
from app.routers.violations import router as violations_router
from app.routers.analytics import router as analytics_router
from app.routers.cameras import router as cameras_router

__all__ = ["videos_router", "violations_router", "analytics_router", "cameras_router"]
