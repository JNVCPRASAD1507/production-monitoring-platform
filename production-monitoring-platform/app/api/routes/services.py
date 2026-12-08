

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.service import (
    ServiceCreate,
    ServiceUpdate,
    ServiceResponse,
)
from app.services.service_service import (
    ServiceService,
    ServiceBusinessError,
)


router = APIRouter(
    prefix="/api/v1/services",
    tags=["Service Management"],
)


@router.post(
    "",
    response_model=ServiceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_service(
    data: ServiceCreate,
    db: Annotated[Session, Depends(get_db)],
):

    try:
        return ServiceService.create_service(db, data)

    except ServiceBusinessError as exc:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=str(exc),
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Service name already exists",
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Database operation failed",
        )


@router.get(
    "",
    response_model=list[ServiceResponse],
)
def get_services(
    db: Annotated[Session, Depends(get_db)],
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    environment: str | None = None,
    is_active: bool | None = None,
):

    return ServiceService.get_services(
        db=db,
        skip=skip,
        limit=limit,
        environment=environment,
        is_active=is_active,
    )


@router.get(
    "/{service_id}",
    response_model=ServiceResponse,
)
def get_service(
    service_id: int,
    db: Annotated[Session, Depends(get_db)],
):

    try:
        return ServiceService.get_service(
            db,
            service_id,
        )

    except ServiceBusinessError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )


@router.patch(
    "/{service_id}",
    response_model=ServiceResponse,
)
def update_service(
    service_id: int,
    data: ServiceUpdate,
    db: Annotated[Session, Depends(get_db)],
):

    try:
        return ServiceService.update_service(
            db,
            service_id,
            data,
        )

    except ServiceBusinessError as exc:
        db.rollback()

        raise HTTPException(
            status_code=404 if str(exc) == "Service not found" else 409,
            detail=str(exc),
        )

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Service name already exists",
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Database operation failed",
        )


@router.delete(
    "/{service_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_service(
    service_id: int,
    db: Annotated[Session, Depends(get_db)],
):

    try:
        ServiceService.delete_service(
            db,
            service_id,
        )

    except ServiceBusinessError:
        db.rollback()

        raise HTTPException(
            status_code=404,
            detail="Service not found",
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Database operation failed",
        )

