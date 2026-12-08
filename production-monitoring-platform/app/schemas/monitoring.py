

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class HeartbeatCreate(BaseModel):

    status: Literal["healthy", "degraded", "down"]

    response_time_ms: float | None = Field(
        default=None,
        ge=0,
        le=600000,
    )

    error_message: str | None = Field(
        default=None,
        max_length=1000,
    )


class HeartbeatResponse(BaseModel):

    id: int
    service_id: int
    status: str
    response_time_ms: float | None
    error_message: str | None
    checked_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )


class MetricCreate(BaseModel):

    metric_name: str = Field(
        min_length=2,
        max_length=100,
        pattern="^[a-zA-Z][a-zA-Z0-9_]*$",
    )

    value: float = Field(
        ge=0,
        le=1_000_000_000,
    )

    unit: str = Field(
        min_length=1,
        max_length=30,
    )


class MetricResponse(BaseModel):

    id: int
    service_id: int
    metric_name: str
    value: float
    unit: str
    recorded_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )

