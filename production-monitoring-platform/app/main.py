

import logging

from fastapi import FastAPI

from app.core.config import settings
from app.api.routes.health import router as health_router

from app.api.routes.services import router as services_router

from prometheus_client import make_asgi_app

from app.middleware.metrics import metrics_middleware
from app.api.routes.monitoring import router as monitoring_router


# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


# Initialize FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Production application monitoring platform",
    debug=settings.DEBUG,
)

app.middleware("http")(metrics_middleware)

metrics_app = make_asgi_app()

app.mount("/metrics", metrics_app)

# Register service management routes
app.include_router(services_router)
app.include_router(monitoring_router)

# Register health monitoring routes
app.include_router(health_router)


@app.get("/")
def root():
    return {
        "message": "Production Monitoring Platform API",
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
    }


@app.on_event("startup")
def startup_event():
    logger.info("Production Monitoring Platform started")


@app.on_event("shutdown")
def shutdown_event():
    logger.info("Production Monitoring Platform stopped")

