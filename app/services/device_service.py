from uuid import UUID

from app.events import DeviceEventType, EventBus, make_device_event
from app.models import Device, DeviceCreate, DeviceUpdate
from app.repositories.device_repository import DeviceRepository


class DeviceNotFoundError(Exception):
    def __init__(self, device_id: UUID) -> None:
        self.device_id = device_id
        super().__init__(f"Device {device_id} was not found")


class DeviceService:
    def __init__(self, repository: DeviceRepository, event_bus: EventBus) -> None:
        self._repository = repository
        self._event_bus = event_bus

    def create_device(self, payload: DeviceCreate) -> Device:
        device = Device(**payload.model_dump())
        self._repository.add(device)
        self._event_bus.publish(make_device_event(DeviceEventType.CREATED, device.id))
        return device

    def list_devices(self) -> list[Device]:
        return self._repository.list_all()

    def get_device(self, device_id: UUID) -> Device:
        device = self._repository.get(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_device(self, device_id: UUID, payload: DeviceUpdate) -> Device:
        current = self.get_device(device_id)
        updated = Device.model_validate(
            current.model_dump() | payload.model_dump(exclude_unset=True)
        )
        self._repository.save(updated)
        self._event_bus.publish(make_device_event(DeviceEventType.UPDATED, updated.id))
        return updated

    def delete_device(self, device_id: UUID) -> None:
        device = self.get_device(device_id)
        self._repository.delete(device_id)
        self._event_bus.publish(make_device_event(DeviceEventType.DELETED, device.id))