"""
Logging setup for Star-allele-search.

setup_logging() applies the configuration dictionary defined in
App/settings.py, including console and file handlers, logging levels
and message formatting.

Call setup_logging() at application startup.

Modules that write log messages obtain a logger using:
    logger = logging.getLogger(__name__)

Application loggers use the star_allele_search namespace.
Log messages are saved to App/Star-allele-search.log and displayed
in the console according to the configured logging levels.
"""

import logging.config

from App.settings import LOGGING_CONFIG


# --------------------------------------------------
# LOGGING ACTIVATION FUNCTION
# --------------------------------------------------
def setup_logging():
    """
    Apply the logging configuration defined in App/settings.py.
    """
    logging.config.dictConfig(LOGGING_CONFIG)