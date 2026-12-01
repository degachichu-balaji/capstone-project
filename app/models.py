from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class DeviceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)
    ip_address: str = Field(min_length=1, max_length=45)


class DeviceUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=100)
    ip_address: str | None = Field(default=None, min_length=1, max_length=45)

    @model_validator(mode="after")
    def reject_null_values(self) -> "DeviceUpdate":
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Device fields cannot be null")
        return self


class Device(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    name: str
    ip_address: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))