"""
Request validation and parsing utilities.
"""
import json
from typing import Dict, Any, Optional, List
from pydantic import ValidationError as PydanticValidationError
from app.domain.models import (
    PaginationParams, SortingRule, ColumnFilter,
    ValidationError
)


def parse_api_gateway_event(event: Dict) -> Dict[str, Any]:
    """
    Parse API Gateway event into a normalized request object.
    Handles both API Gateway and Lambda Function URL event formats.
    
    Returns: {
        "method": str,
        "path": str,
        "pathParameters": dict,
        "queryStringParameters": dict,
        "body": dict or None,
        "headers": dict,
        "requestContext": dict
    }
    """
    method = event.get("httpMethod") or event.get("requestContext", {}).get("http", {}).get("method", "GET")
    raw_path = event.get("path") or event.get("rawPath", "/")
    
    # Get path parameters
    # API Gateway provides pathParameters directly
    # Lambda Function URLs require manual extraction from rawPath
    path_params = event.get("pathParameters") or {}
    
    # If no path parameters provided (Lambda Function URL case),
    # try to extract them using regex patterns
    if not path_params and raw_path:
        from app.handlers.http import parse_path_parameters
        normalized_path, extracted_params = parse_path_parameters(raw_path)
        if extracted_params:
            path_params = extracted_params
            # Use normalized path for routing
            path = normalized_path
        else:
            path = raw_path
    else:
        path = raw_path
    
    query_params = event.get("queryStringParameters") or {}
    headers = event.get("headers") or {}
    request_context = event.get("requestContext") or {}
    
    # Parse body
    body = None
    raw_body = event.get("body")
    if raw_body:
        try:
            body = json.loads(raw_body)
        except json.JSONDecodeError:
            raise ValidationError("Invalid JSON in request body")
    
    return {
        "method": method,
        "path": path,
        "pathParameters": path_params,
        "queryStringParameters": query_params,
        "body": body,
        "headers": headers,
        "requestContext": request_context
    }


def parse_pagination_params(query_params: Dict[str, str]) -> PaginationParams:
    """
    Parse TanStack Table pagination parameters from query string.
    """
    page_index = int(query_params.get("pageIndex", "0"))
    page_size = int(query_params.get("pageSize", "25"))
    query = query_params.get("query")
    cursor = query_params.get("cursor")
    
    # Parse sorting JSON
    sorting: List[SortingRule] = []
    sorting_str = query_params.get("sorting")
    if sorting_str:
        try:
            sorting_data = json.loads(sorting_str)
            sorting = [SortingRule(**rule) for rule in sorting_data]
        except (json.JSONDecodeError, PydanticValidationError):
            pass  # Ignore invalid sorting
    
    # Parse column filters JSON
    column_filters: List[ColumnFilter] = []
    filters_str = query_params.get("columnFilters")
    if filters_str:
        try:
            filters_data = json.loads(filters_str)
            column_filters = [ColumnFilter(**f) for f in filters_data]
        except (json.JSONDecodeError, PydanticValidationError):
            pass  # Ignore invalid filters
    
    return PaginationParams(
        pageIndex=page_index,
        pageSize=page_size,
        sorting=sorting,
        columnFilters=column_filters,
        query=query,
        cursor=cursor
    )


def get_request_id(event: Dict) -> Optional[str]:
    """Extract request ID from API Gateway event"""
    return event.get("requestContext", {}).get("requestId")


def get_idempotency_key(event: Dict) -> Optional[str]:
    """Extract idempotency key from headers"""
    headers = event.get("headers") or {}
    # Check both lowercase and mixed case headers (API Gateway normalizes them)
    return headers.get("idempotency-key") or headers.get("Idempotency-Key")
