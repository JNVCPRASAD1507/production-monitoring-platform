

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ServiceCreate(BaseModel):

    name: str = Field(
        min_length=3,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=1000,
    )

    environment: str = Field(
        default="development",
        pattern="^(development|staging|production)$",
    )

    base_url: HttpUrl

    health_check_url: HttpUrl


class ServiceUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=100,
    )

    description: str | None = Field(
        default=None,
        max_length=1000,
    )

    environment: str | None = Field(
        default=None,
        pattern="^(development|staging|production)$",
    )

    base_url: HttpUrl | None = None

    health_check_url: HttpUrl | None = None

    is_active: bool | None = None


class ServiceResponse(BaseModel):

    id: int

    name: str

    description: str | None

    environment: str

    base_url: str

    health_check_url: str

    is_active: bool
    
    status: str
    
    last_heartbeat_at: datetime | None

    created_at: datetime

    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )

