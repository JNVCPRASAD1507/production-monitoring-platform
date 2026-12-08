

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.schemas.monitoring import (
    HeartbeatCreate,
    HeartbeatResponse,
    MetricCreate,
    MetricResponse,
)

from app.services.monitoring_service import (
    MonitoringService,
    MonitoringBusinessError,
)


router = APIRouter(
    prefix="/api/v1/services",
    tags=["Monitoring"],
)


@router.post(
    "/{service_id}/heartbeat",
    response_model=HeartbeatResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_heartbeat(
    service_id: int,
    data: HeartbeatCreate,
    db: Annotated[Session, Depends(get_db)],
):

    try:
        return MonitoringService.record_heartbeat(
            db,
            service_id,
            data,
        )

    except MonitoringBusinessError as exc:
        db.rollback()

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to record heartbeat",
        )


@router.post(
    "/{service_id}/metrics",
    response_model=MetricResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_metric(
    service_id: int,
    data: MetricCreate,
    db: Annotated[Session, Depends(get_db)],
):

    try:
        return MonitoringService.record_metric(
            db,
            service_id,
            data,
        )

    except MonitoringBusinessError as exc:
        db.rollback()

        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Failed to record metric",
        )


@router.get(
    "/{service_id}/metrics",
    response_model=list[MetricResponse],
)
def get_metrics(
    service_id: int,
    db: Annotated[Session, Depends(get_db)],
    metric_name: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
):

    try:
        return MonitoringService.get_metrics(
            db,
            service_id,
            metric_name,
            limit,
        )

    except MonitoringBusinessError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )


@router.get(
    "/{service_id}/heartbeats",
    response_model=list[HeartbeatResponse],
)
def get_heartbeat_history(
    service_id: int,
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(default=100, ge=1, le=1000),
):

    try:
        return MonitoringService.get_heartbeat_history(
            db,
            service_id,
            limit,
        )

    except MonitoringBusinessError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )


@router.get(
    "/{service_id}/uptime",
)
def get_uptime_summary(
    service_id: int,
    db: Annotated[Session, Depends(get_db)],
):

    try:
        return MonitoringService.get_uptime_summary(
            db,
            service_id,
        )

    except MonitoringBusinessError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )


