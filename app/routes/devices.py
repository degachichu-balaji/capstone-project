from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response, status

from app.models import DeviceCreate, DeviceResponse, DeviceUpdate
from app.services.device_service import DeviceService


router = APIRouter(prefix="/devices", tags=["devices"])


def get_device_service(request: Request) -> DeviceService:
    return request.app.state.device_service


DeviceServiceDependency = Annotated[DeviceService, Depends(get_device_service)]


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreate, service: DeviceServiceDependency) -> DeviceResponse:
    return service.create_device(payload)


@router.get("", response_model=list[DeviceResponse])
def list_devices(service: DeviceServiceDependency) -> list[DeviceResponse]:
    return service.list_devices()


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: UUID, service: DeviceServiceDependency) -> DeviceResponse:
    return service.get_device(device_id)


@router.patch("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: UUID,
    payload: DeviceUpdate,
    service: DeviceServiceDependency,
) -> DeviceResponse:
    return service.update_device(device_id, payload)


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: UUID, service: DeviceServiceDependency) -> Response:
    service.delete_device(device_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)