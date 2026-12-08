

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.service import Service


class ServiceRepository:

    @staticmethod
    def create(db: Session, service_data: dict):

        service = Service(**service_data)

        db.add(service)
        db.flush()
        db.refresh(service)

        return service

    @staticmethod
    def get_by_id(db: Session, service_id: int):

        statement = select(Service).where(
            Service.id == service_id
        )

        return db.scalar(statement)

    @staticmethod
    def get_by_name(db: Session, name: str):

        statement = select(Service).where(
            Service.name == name
        )

        return db.scalar(statement)

    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        environment: str | None = None,
        is_active: bool | None = None,
    ):

        statement = select(Service)

        if environment:
            statement = statement.where(
                Service.environment == environment
            )

        if is_active is not None:
            statement = statement.where(
                Service.is_active == is_active
            )

        statement = (
            statement
            .order_by(Service.id.desc())
            .offset(skip)
            .limit(limit)
        )

        return list(db.scalars(statement).all())

    @staticmethod
    def update(db: Session, service: Service, data: dict):

        for key, value in data.items():
            setattr(service, key, value)

        db.flush()
        db.refresh(service)

        return service

    @staticmethod
    def delete(db: Session, service: Service):

        db.delete(service)
        db.flush()

