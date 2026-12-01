import re
import time
import uuid
from typing import Callable
from urllib.parse import urlparse

import structlog
from fastapi import Request
from fastapi.responses import Response

logger = structlog.get_logger(__name__)

REQUEST_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")


def is_valid_request_id(request_id: str) -> bool:
	"""
	Validate request ID format: 1-64 characters containing only
	letters, numbers, underscore, or hyphen.
	"""
	return bool(REQUEST_ID_PATTERN.match(request_id))


def get_path_without_query(full_path: str) -> str:
	"""Extract path from full URL without query string."""
	parsed = urlparse(full_path)
	return parsed.path


async def request_id_middleware(request: Request, call_next: Callable) -> Response:
	"""
	FastAPI middleware that:
	1. Clears context vars at request start
	2. Reads X-Request-ID header if safe, otherwise generates uuid
	3. Binds request_id to structlog context
	4. Measures elapsed time using time.perf_counter()
	5. Emits request_completed event with performance metrics
	6. Adds X-Request-ID to response
	7. Clears context after request via try/finally
	"""
	structlog.contextvars.clear_contextvars()

	request_id = request.headers.get("X-Request-ID", "")
	if not request_id or not is_valid_request_id(request_id):
		request_id = uuid.uuid4().hex

	structlog.contextvars.bind_contextvars(request_id=request_id)

	start_time = time.perf_counter()
	response = None
	
	try:
		response = await call_next(request)
		response.headers["X-Request-ID"] = request_id
		return response
	finally:
		elapsed_time = time.perf_counter() - start_time
		duration_ms = elapsed_time * 1000
		
		# Get path template if available from request.scope, otherwise use path without query
		path = request.scope.get("path", get_path_without_query(request.url.path))
		
		# Only log request_completed if response was successfully created
		if response is not None:
			logger.info(
				"request_completed",
				method=request.method,
				path=path,
				status_code=response.status_code,
				duration_ms=round(duration_ms, 2),
			)
		
		structlog.contextvars.clear_contextvars()
