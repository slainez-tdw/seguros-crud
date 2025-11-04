"""
Response helper functions for consistent JSON responses.
"""
from typing import Any, Dict, Optional
import json


def success_response(
    data: Any,
    status_code: int = 200,
    request_id: Optional[str] = None,
    extra_meta: Optional[Dict] = None
) -> Dict:
    """Build a success response"""
    meta = {"requestId": request_id} if request_id else {}
    if extra_meta:
        meta.update(extra_meta)
    
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type,Authorization,X-Amz-Date,X-Api-Key,X-Amz-Security-Token,Idempotency-Key"
        },
        "body": json.dumps({
            "data": data,
            "meta": meta
        }, default=str)
    }


def error_response(
    code: str,
    message: str,
    status_code: int = 500,
    details: Optional[Dict] = None,
    request_id: Optional[str] = None
) -> Dict:
    """Build an error response"""
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type,Authorization,X-Amz-Date,X-Api-Key,X-Amz-Security-Token,Idempotency-Key"
        },
        "body": json.dumps({
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
                "requestId": request_id
            }
        }, default=str)
    }


def ok(data: Any, request_id: Optional[str] = None) -> Dict:
    """200 OK response"""
    return success_response(data, 200, request_id)


def created(data: Any, request_id: Optional[str] = None) -> Dict:
    """201 Created response"""
    return success_response(data, 201, request_id)


def bad_request(message: str, details: Optional[Dict] = None, request_id: Optional[str] = None) -> Dict:
    """400 Bad Request response"""
    return error_response("ValidationError", message, 400, details, request_id)


def unauthorized(message: str = "Unauthorized", request_id: Optional[str] = None) -> Dict:
    """401 Unauthorized response"""
    return error_response("Unauthorized", message, 401, None, request_id)


def forbidden(message: str = "Forbidden", request_id: Optional[str] = None) -> Dict:
    """403 Forbidden response"""
    return error_response("Forbidden", message, 403, None, request_id)


def not_found(message: str = "Resource not found", request_id: Optional[str] = None) -> Dict:
    """404 Not Found response"""
    return error_response("NotFound", message, 404, None, request_id)


def conflict(message: str, details: Optional[Dict] = None, request_id: Optional[str] = None) -> Dict:
    """409 Conflict response"""
    return error_response("Conflict", message, 409, details, request_id)


def internal_error(message: str = "Internal server error", request_id: Optional[str] = None) -> Dict:
    """500 Internal Server Error response"""
    return error_response("Internal", message, 500, None, request_id)
