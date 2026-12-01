import ipaddress
from datetime import datetime, timezone
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class DeviceType(str, Enum):
    ROUTER = "router"
    SWITCH = "switch"
    SERVER = "server"


class DeviceStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"


class DeviceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)
    device_type: DeviceType
    ip_address: str = Field(min_length=1, max_length=45)
    status: DeviceStatus = DeviceStatus.ONLINE

    @field_validator("ip_address")
    @classmethod
    def validate_ipv4(cls, value: str) -> str:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as error:
            raise ValueError("ip_address must be a valid IPv4 address") from error
        if address.version != 4:
            raise ValueError("ip_address must be a valid IPv4 address")
        return str(address)


class DeviceResponse(BaseModel):
    model_config = ConfigDict(frozen=True, from_attributes=True)

    device_id: UUID
    name: str
    device_type: DeviceType
    ip_address: str
    status: DeviceStatus


class StatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: DeviceStatus


class AlertResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    device_id: UUID
    message: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DeviceUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=100)
    device_type: DeviceType | None = None
    ip_address: str | None = Field(default=None, min_length=1, max_length=45)
    status: DeviceStatus | None = None

    @model_validator(mode="after")
    def reject_null_values(self) -> "DeviceUpdate":
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Device fields cannot be null")
        return self

    @field_validator("ip_address")
    @classmethod
    def validate_ipv4(cls, value: str | None) -> str | None:
        if value is None:
            return value
        try:
            address = ipaddress.ip_address(value)
        except ValueError as error:
            raise ValueError("ip_address must be a valid IPv4 address") from error
        if address.version != 4:
            raise ValueError("ip_address must be a valid IPv4 address")
        return str(address)


class Device(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    name: str
    device_type: DeviceType
    ip_address: str
    status: DeviceStatus = DeviceStatus.ONLINE

    @property
    def device_id(self) -> UUID:
        return self.id

    @field_validator("ip_address")
    @classmethod
    def validate_ipv4(cls, value: str) -> str:
        try:
            address = ipaddress.ip_address(value)
        except ValueError as error:
            raise ValueError("ip_address must be a valid IPv4 address") from error
        if address.version != 4:
            raise ValueError("ip_address must be a valid IPv4 address")
        return str(address)