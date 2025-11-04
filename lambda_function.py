"""
Main Lambda function entry point.
Delegates to the HTTP handler in app.handlers.http
"""
from app.handlers.http import handler as http_handler


def lambda_handler(event, context):
    """
    Lambda function entry point.
    Routes all requests to the HTTP handler.
    """
    return http_handler(event, context)
