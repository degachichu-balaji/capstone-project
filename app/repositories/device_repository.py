from uuid import UUID

from app.models import Device


class DeviceRepository:
    def __init__(self) -> None:
        self._devices: dict[UUID, Device] = {}

    def add(self, device: Device) -> None:
        self._devices[device.id] = device

    def get(self, device_id: UUID) -> Device | None:
        return self._devices.get(device_id)

    def list_all(self) -> list[Device]:
        return list(self._devices.values())

    def save(self, device: Device) -> None:
        self._devices[device.id] = device

    def delete(self, device_id: UUID) -> None:
        self._devices.pop(device_id, None)