

import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import get_db


logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health Monitoring"])


@router.get("/health")
def health_check():
    """
    Liveness check.

    Confirms that the application process is running.
    """
    return {
        "status": "healthy",
        "service": "production-monitoring-platform",
    }


@router.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    """
    Readiness check.

    Confirms that the application can connect to PostgreSQL.
    """

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "database": "connected",
        }

    except SQLAlchemyError:
        logger.exception("Database readiness check failed")

        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "database": "unavailable",
            },
        )


