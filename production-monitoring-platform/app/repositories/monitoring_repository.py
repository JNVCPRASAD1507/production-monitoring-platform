from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.heartbeat import HeartbeatEvent
from app.models.metric import MetricRecord
from app.models.service import Service


class MonitoringRepository:
    @staticmethod
    def get_service(db: Session, service_id: int) -> Service | None:
        return db.get(Service, service_id)

    @staticmethod
    def create_heartbeat(db: Session, heartbeat_data: dict) -> HeartbeatEvent:
        heartbeat = HeartbeatEvent(**heartbeat_data)
        db.add(heartbeat)
        db.flush()
        db.refresh(heartbeat)
        return heartbeat

    @staticmethod
    def create_metric(db: Session, metric_data: dict) -> MetricRecord:
        metric = MetricRecord(**metric_data)
        db.add(metric)
        db.flush()
        db.refresh(metric)
        return metric

    @staticmethod
    def get_metrics(
        db: Session,
        service_id: int,
        metric_name: str | None,
        limit: int,
    ) -> list[MetricRecord]:
        statement = select(MetricRecord).where(MetricRecord.service_id == service_id)

        if metric_name:
            statement = statement.where(MetricRecord.metric_name == metric_name)

        statement = statement.order_by(MetricRecord.recorded_at.desc()).limit(limit)

        return list(db.scalars(statement).all())

    @staticmethod
    def get_heartbeat_history(
        db: Session,
        service_id: int,
        limit: int,
    ) -> list[HeartbeatEvent]:
        statement = (
            select(HeartbeatEvent)
            .where(HeartbeatEvent.service_id == service_id)
            .order_by(HeartbeatEvent.checked_at.desc())
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def get_uptime_counts(db: Session, service_id: int) -> tuple[int, int]:
        statement = select(
            func.count(HeartbeatEvent.id),
            func.count(case((HeartbeatEvent.status == "healthy", 1))),
        ).where(HeartbeatEvent.service_id == service_id)

        total, healthy = db.execute(statement).one()
        return int(total), int(healthy)
