import re
import uuid
from typing import Callable

import structlog
from fastapi import Request
from fastapi.responses import Response


REQUEST_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def is_valid_request_id(request_id: str) -> bool:
	"""
	Validate request ID format: 1-64 characters containing only
	letters, numbers, underscore, or hyphen.
	"""
	return bool(REQUEST_ID_PATTERN.match(request_id))


async def request_id_middleware(request: Request, call_next: Callable) -> Response:
	"""
	FastAPI middleware that:
	1. Clears context vars at request start
	2. Reads X-Request-ID header if safe, otherwise generates uuid
	3. Binds request_id to structlog context
	4. Adds X-Request-ID to response
	5. Clears context after request via try/finally
	"""
	structlog.contextvars.clear_contextvars()

	request_id = request.headers.get("X-Request-ID", "")
	if not request_id or not is_valid_request_id(request_id):
		request_id = uuid.uuid4().hex

	structlog.contextvars.bind_contextvars(request_id=request_id)

	try:
		response = await call_next(request)
		response.headers["X-Request-ID"] = request_id
		return response
	finally:
		structlog.contextvars.clear_contextvars()
