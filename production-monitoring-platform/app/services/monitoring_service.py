

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.repositories.monitoring_repository import (
    MonitoringRepository,
)
from app.schemas.monitoring import (
    HeartbeatCreate,
    MetricCreate,
)


class MonitoringBusinessError(Exception):
    pass


class MonitoringService:

    @staticmethod
    def record_heartbeat(
        db: Session,
        service_id: int,
        data: HeartbeatCreate,
    ):

        service = MonitoringRepository.get_service(
            db,
            service_id,
        )

        if not service:
            raise MonitoringBusinessError(
                "Service not found"
            )

        heartbeat_data = data.model_dump()

        heartbeat_data["service_id"] = service_id

        heartbeat = MonitoringRepository.create_heartbeat(
            db,
            heartbeat_data,
        )

        service.status = data.status
        service.last_heartbeat_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(heartbeat)

        return heartbeat

    @staticmethod
    def record_metric(
        db: Session,
        service_id: int,
        data: MetricCreate,
    ):

        service = MonitoringRepository.get_service(
            db,
            service_id,
        )

        if not service:
            raise MonitoringBusinessError(
                "Service not found"
            )

        metric_data = data.model_dump()

        metric_data["service_id"] = service_id

        metric = MonitoringRepository.create_metric(
            db,
            metric_data,
        )

        db.commit()
        db.refresh(metric)

        return metric

    @staticmethod
    def get_metrics(
        db: Session,
        service_id: int,
        metric_name: str | None,
        limit: int,
    ):

        service = MonitoringRepository.get_service(
            db,
            service_id,
        )

        if not service:
            raise MonitoringBusinessError(
                "Service not found"
            )

        return MonitoringRepository.get_metrics(
            db,
            service_id,
            metric_name,
            limit,
        )

    @staticmethod
    def get_heartbeat_history(
        db: Session,
        service_id: int,
        limit: int,
    ):

        service = MonitoringRepository.get_service(
            db,
            service_id,
        )

        if not service:
            raise MonitoringBusinessError(
                "Service not found"
            )

        return MonitoringRepository.get_heartbeat_history(
            db,
            service_id,
            limit,
        )

    @staticmethod
    def get_uptime_summary(
        db: Session,
        service_id: int,
    ):

        service = MonitoringRepository.get_service(
            db,
            service_id,
        )

        if not service:
            raise MonitoringBusinessError(
                "Service not found"
            )

        total, healthy = (
            MonitoringRepository.get_uptime_counts(
                db,
                service_id,
            )
        )

        uptime_percentage = (
            (healthy / total) * 100
            if total > 0
            else 0.0
        )

        return {
            "service_id": service_id,
            "service_name": service.name,
            "current_status": service.status,
            "total_heartbeats": total,
            "successful_heartbeats": healthy,
            "uptime_percentage": round(
                uptime_percentage,
                2,
            ),
        }


