from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Callable
from uuid import UUID


class DeviceEventType(str, Enum):
    CREATED = "device.created"
    UPDATED = "device.updated"
    DELETED = "device.deleted"


@dataclass(frozen=True)
class DeviceEvent:
    event_type: DeviceEventType
    device_id: UUID
    occurred_at: datetime


class EventBus:
    def __init__(self) -> None:
        self._handlers: list[Callable[[DeviceEvent], None]] = []

    def subscribe(self, handler: Callable[[DeviceEvent], None]) -> None:
        self._handlers.append(handler)

    def publish(self, event: DeviceEvent) -> None:
        for handler in self._handlers:
            handler(event)


def make_device_event(event_type: DeviceEventType, device_id: UUID) -> DeviceEvent:
    return DeviceEvent(
        event_type=event_type,
        device_id=device_id,
        occurred_at=datetime.now(timezone.utc),
    )