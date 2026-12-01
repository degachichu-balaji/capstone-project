import logging
from logging.config import dictConfig


def configure_logging() -> None:
	"""
	Configure standard Python logging once at application startup.
	Uses INFO as the default level and sets up named loggers.
	Does not call logging.basicConfig repeatedly or replace Uvicorn handlers.
	"""
	config = {
		"version": 1,
		"disable_existing_loggers": False,
		"formatters": {
			"standard": {
				"format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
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

	dictConfig(config)
