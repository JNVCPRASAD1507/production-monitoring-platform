

from sqlalchemy.orm import Session

from app.repositories.service_repository import ServiceRepository
from app.schemas.service import ServiceCreate, ServiceUpdate


class ServiceBusinessError(Exception):
    pass


class ServiceService:

    @staticmethod
    def create_service(
        db: Session,
        data: ServiceCreate,
    ):

        existing = ServiceRepository.get_by_name(
            db,
            data.name,
        )

        if existing:
            raise ServiceBusinessError(
                "Service name already exists"
            )

        service_data = data.model_dump(
            mode="json"
        )

        service = ServiceRepository.create(
            db,
            service_data,
        )

        db.commit()
        db.refresh(service)

        return service

    @staticmethod
    def get_service(db: Session, service_id: int):

        service = ServiceRepository.get_by_id(
            db,
            service_id,
        )

        if not service:
            raise ServiceBusinessError(
                "Service not found"
            )

        return service

    @staticmethod
    def get_services(
        db: Session,
        skip: int,
        limit: int,
        environment: str | None,
        is_active: bool | None,
    ):

        return ServiceRepository.get_all(
            db=db,
            skip=skip,
            limit=limit,
            environment=environment,
            is_active=is_active,
        )

    @staticmethod
    def update_service(
        db: Session,
        service_id: int,
        data: ServiceUpdate,
    ):

        service = ServiceService.get_service(
            db,
            service_id,
        )

        update_data = data.model_dump(
            exclude_unset=True,
            mode="json",
        )

        if "name" in update_data:
            existing = ServiceRepository.get_by_name(
                db,
                update_data["name"],
            )

            if existing and existing.id != service_id:
                raise ServiceBusinessError(
                    "Service name already exists"
                )

        updated = ServiceRepository.update(
            db,
            service,
            update_data,
        )

        db.commit()
        db.refresh(updated)

        return updated

    @staticmethod
    def delete_service(
        db: Session,
        service_id: int,
    ):

        service = ServiceService.get_service(
            db,
            service_id,
        )

        ServiceRepository.delete(db, service)

        db.commit()


