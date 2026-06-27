"""Small structured logging setup used by all services."""

import logging
import sys


def configure_logging(level: str = "INFO") -> logging.Logger:
    """Configure concise structured console logs and return the app logger."""
    logger = logging.getLogger("resume_analyzer")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(level.upper())
    logger.propagate = False
    return logger
