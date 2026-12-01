from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.events import EventBus
from app.repositories.device_repository import DeviceRepository
from app.routes.devices import router as devices_router
from app.services.device_service import DeviceNotFoundError, DeviceService


def create_app() -> FastAPI:
    application = FastAPI(title="NetPulse API")
    application.state.device_service = DeviceService(DeviceRepository(), EventBus())
    application.include_router(devices_router)

    @application.exception_handler(DeviceNotFoundError)
    async def device_not_found_handler(
        request: Request, error: DeviceNotFoundError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"detail": str(error)},
        )

    return application


app = create_app()