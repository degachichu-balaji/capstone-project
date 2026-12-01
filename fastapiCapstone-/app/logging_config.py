import logging
from logging.config import dictConfig

import structlog


def configure_logging() -> None:
	"""
	Configure standard Python logging with structlog integration.
	Outputs one JSON object per application event.
	Integrates with Python logging, includes ISO timestamp processor,
	and uses JSONRenderer as the final renderer.
	"""
	logging_config = {
		"version": 1,
		"disable_existing_loggers": False,
		"formatters": {
			"standard": {
				"format": "%(message)s"
			},
		},
		"handlers": {
			"default": {
				"level": "INFO",
				"class": "logging.StreamHandler",
				"formatter": "standard",
			},
		},
		"loggers": {
			"app.services.device_service": {
				"level": "INFO",
				"handlers": ["default"],
				"propagate": False,
			},
			"app.routes.devices": {
				"level": "INFO",
				"handlers": ["default"],
				"propagate": False,
			},
		},
		"root": {
			"level": "INFO",
			"handlers": ["default"],
		},
	}

	dictConfig(logging_config)

	structlog.configure(
		processors=[
			structlog.contextvars.merge_contextvars,
			structlog.processors.add_log_level,
			structlog.processors.TimeStamper(fmt="iso"),
			structlog.processors.JSONRenderer(),
		],
		context_class=dict,
		logger_factory=structlog.stdlib.LoggerFactory(),
		cache_logger_on_first_use=True,
	)

