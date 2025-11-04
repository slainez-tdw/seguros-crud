"""
AWS Lambda Powertools Logger wrapper for structured logging.
"""
from aws_lambda_powertools import Logger as PowertoolsLogger

# Initialize logger
logger = PowertoolsLogger(
    service="seguros-api",
    level="INFO",
    log_uncaught_exceptions=True
)
