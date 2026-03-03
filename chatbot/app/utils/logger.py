import logging
import logging.config
import json
from pythonjsonlogger import jsonlogger


def setup_logging(log_level: str = "INFO"):
    """Configure logging with both console and JSON output"""
    log_format = "%(timestamp)s %(level)s %(name)s %(message)s"
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Remove default handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Console handler with JSON formatter
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    json_formatter = jsonlogger.JsonFormatter(log_format)
    console_handler.setFormatter(json_formatter)
    root_logger.addHandler(console_handler)
    
    # Set specific loggers
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)
    
    return root_logger
