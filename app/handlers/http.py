"""
Lambda handler for HTTP API Gateway events.
Routes requests to appropriate service methods.
"""
import re
import time
from typing import Dict, Any, Optional, Tuple
from pydantic import ValidationError as PydanticValidationError

from app.services.seguros import service
from app.utils.validation import parse_api_gateway_event, parse_pagination_params, get_request_id
from app.utils.responses import (
    ok, created, bad_request, not_found, conflict, internal_error
)
from app.domain.models import (
    ValidationError, NotFoundError, ConflictError,
    UnauthorizedError, ForbiddenError, AppException
)
from app.powertools.logger import logger
from app.powertools.tracer import tracer
from app.powertools.metrics import metrics, MetricUnit


# Route patterns for Lambda Function URLs (regex-based path matching)
ROUTE_PATTERNS = {
    r'^/get-dependientes/(\d+)$': ('GET', '/get-dependientes/{id_asegurado}', ['id_asegurado']),
    r'^/delete/(\d+)$': ('DELETE', '/delete/{id_asegurado}', ['id_asegurado']),
    r'^/edit-asegurado/(\d+)$': ('PUT', '/edit-asegurado/{id_asegurado}', ['id_asegurado']),
    r'^/edit-dependiente/(\d+)$': ('PUT', '/edit-dependiente/{id_dependiente}', ['id_dependiente']),
    r'^/add-dependiente/(\d+)$': ('POST', '/add-dependiente/{id_asegurado}', ['id_asegurado']),
    r'^/delete-dependiente/(\d+)$': ('DELETE', '/delete-dependiente/{id_dependiente}', ['id_dependiente']),
}


def parse_path_parameters(raw_path: str) -> Tuple[str, Dict[str, str]]:
    """
    Extract path parameters from rawPath using regex patterns.
    This handles Lambda Function URLs which don't auto-parse path parameters.
    
    Returns: (normalized_path, path_parameters)
    Example: ('/get-dependientes/104', {}) -> ('/get-dependientes/{id_asegurado}', {'id_asegurado': '104'})
    """
    for pattern, (method, normalized_path, param_names) in ROUTE_PATTERNS.items():
        match = re.match(pattern, raw_path)
        if match:
            # Extract parameter values from regex groups
            path_params = {name: match.group(i + 1) for i, name in enumerate(param_names)}
            return normalized_path, path_params
    
    # No pattern matched, return as-is
    return raw_path, {}


@tracer.capture_lambda_handler
@metrics.log_metrics(capture_cold_start_metric=True)
def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main Lambda handler for all HTTP requests.
    Routes based on method and path.
    """
    start_time = time.time()
    request_id = get_request_id(event)
    
    try:
        # Parse event
        req = parse_api_gateway_event(event)
        method = req["method"]
        path = req["path"]
        
        logger.info("Processing request", extra={
            "method": method,
            "path": path,
            "requestId": request_id
        })
        
        # Add common dimensions to metrics
        metrics.add_dimension(name="route", value=f"{method} {path}")
        
        # Route to appropriate handler
        if method == "OPTIONS":
            # CORS preflight
            return ok({"message": "OK"}, "Solicitud CORS aceptada", request_id)
        
        elif method == "GET" and path == "/search-name":
            return handle_search_name(req, request_id, start_time)
        
        elif method == "GET" and path == "/get-asegurados":
            return handle_get_asegurados(req, request_id, start_time)
        
        elif method == "GET" and (path.startswith("/get-dependientes/") or path == "/get-dependientes/{id_asegurado}"):
            return handle_get_dependientes(req, request_id, start_time)
        
        elif method == "POST" and path == "/create-asegurado":
            return handle_create_asegurado(req, request_id, start_time)
        
        elif method == "DELETE" and (path.startswith("/delete/") or path == "/delete/{id_asegurado}"):
            return handle_delete_asegurado(req, request_id, start_time)
        
        elif method == "PUT" and (path.startswith("/edit-asegurado/") or path == "/edit-asegurado/{id_asegurado}"):
            return handle_edit_asegurado(req, request_id, start_time)
        
        elif method == "PUT" and (path.startswith("/edit-dependiente/") or path == "/edit-dependiente/{id_dependiente}"):
            return handle_edit_dependiente(req, request_id, start_time)
        
        elif method == "POST" and (path.startswith("/add-dependiente/") or path == "/add-dependiente/{id_asegurado}"):
            return handle_add_dependiente(req, request_id, start_time)
        
        elif method == "DELETE" and (path.startswith("/delete-dependiente/") or path == "/delete-dependiente/{id_dependiente}"):
            return handle_delete_dependiente(req, request_id, start_time)
        
        else:

            return bad_request(f"Ruta no soportada: {method} {path}", request_id=request_id)
    
    except ValidationError as e:
        logger.warning("Validation error", extra={"error": str(e), "requestId": request_id})
        metrics.add_metric(name="ValidationErrors", unit=MetricUnit.Count, value=1)
        return bad_request(str(e), e.details, request_id)
    
    except PydanticValidationError as e:
        logger.warning("Pydantic validation error", extra={"error": str(e), "requestId": request_id})
        metrics.add_metric(name="ValidationErrors", unit=MetricUnit.Count, value=1)
        return bad_request("Datos de solicitud inválidos", {"errors": e.errors()}, request_id)
    
    except NotFoundError as e:
        logger.warning("Not found", extra={"error": str(e), "requestId": request_id})
        metrics.add_metric(name="NotFoundErrors", unit=MetricUnit.Count, value=1)
        return not_found(str(e), request_id)
    
    except ConflictError as e:
        logger.warning("Conflict", extra={"error": str(e), "requestId": request_id})
        metrics.add_metric(name="ConflictErrors", unit=MetricUnit.Count, value=1)
        return conflict(str(e), e.details, request_id)
    
    except UnauthorizedError as e:
        logger.warning("Unauthorized", extra={"error": str(e), "requestId": request_id})
        metrics.add_metric(name="UnauthorizedErrors", unit=MetricUnit.Count, value=1)
        return unauthorized(str(e), request_id=request_id)
    
    except ForbiddenError as e:
        logger.warning("Forbidden", extra={"error": str(e), "requestId": request_id})
        metrics.add_metric(name="ForbiddenErrors", unit=MetricUnit.Count, value=1)
        return forbidden(str(e), request_id=request_id)
    
    except Exception as e:
        logger.exception("Unhandled exception", extra={"requestId": request_id})
        metrics.add_metric(name="InternalErrors", unit=MetricUnit.Count, value=1)
        return internal_error("Error interno del servidor", request_id)



def handle_search_name(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle GET /search-name"""
    params = parse_pagination_params(req["queryStringParameters"])
    
    result = service.search_asegurados_by_name(
        query=params.query,
        column_filters=[f.model_dump() for f in params.columnFilters],
        sorting=[s.model_dump() for s in params.sorting],
        page_index=params.pageIndex,
        page_size=params.pageSize,
        cursor_str=params.cursor
    )
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return ok(result, "Búsqueda de asegurados completada exitosamente", request_id)


def handle_get_asegurados(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle GET /get-asegurados"""
    params = parse_pagination_params(req["queryStringParameters"])
    
    result = service.list_asegurados(
        column_filters=[f.model_dump() for f in params.columnFilters],
        sorting=[s.model_dump() for s in params.sorting],
        page_index=params.pageIndex,
        page_size=params.pageSize,
        cursor_str=params.cursor
    )
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return ok(result, "Lista de asegurados obtenida exitosamente", request_id)


def handle_get_dependientes(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle GET /get-dependientes/{id_asegurado}"""
    asegurado_id = req["pathParameters"].get("id_asegurado")
    if not asegurado_id:
        raise ValidationError("Falta id_asegurado en la ruta")
    
    try:
        asegurado_id = int(asegurado_id)
    except ValueError:
        raise ValidationError("id_asegurado debe ser un número entero")
    
    params = parse_pagination_params(req["queryStringParameters"])
    
    result = service.get_dependientes_by_asegurado(
        asegurado_id=asegurado_id,
        page_index=params.pageIndex,
        page_size=params.pageSize
    )
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return ok(result, "Dependientes obtenidos exitosamente", request_id)


def handle_create_asegurado(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle POST /create-asegurado"""
    if not req["body"]:
        raise ValidationError("El cuerpo de la solicitud es requerido")
    
    result = service.create_asegurado_with_dependientes(req["body"])
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return created(result, "Asegurado creado exitosamente", request_id)


def handle_delete_asegurado(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle DELETE /delete/{id_asegurado}"""
    asegurado_id = req["pathParameters"].get("id_asegurado")
    if not asegurado_id:
        raise ValidationError("Falta id_asegurado en la ruta")
    
    try:
        asegurado_id = int(asegurado_id)
    except ValueError:
        raise ValidationError("id_asegurado debe ser un número entero")
    
    service.delete_asegurado(asegurado_id)
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return ok({"deleted": True}, "Asegurado eliminado exitosamente", request_id)


def handle_edit_asegurado(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle PUT /edit-asegurado/{id_asegurado}"""
    asegurado_id = req["pathParameters"].get("id_asegurado")
    if not asegurado_id:
        raise ValidationError("Falta id_asegurado en la ruta")
    
    try:
        asegurado_id = int(asegurado_id)
    except ValueError:
        raise ValidationError("id_asegurado debe ser un número entero")
    
    if not req["body"]:
        raise ValidationError("El cuerpo de la solicitud es requerido")
    
    result = service.update_asegurado(asegurado_id, req["body"])
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return ok(result, "Asegurado actualizado exitosamente", request_id)


def handle_edit_dependiente(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle PUT /edit-dependiente/{id_dependiente}"""
    dependiente_id = req["pathParameters"].get("id_dependiente")
    if not dependiente_id:
        raise ValidationError("Falta id_dependiente en la ruta")
    
    try:
        dependiente_id = int(dependiente_id)
    except ValueError:
        raise ValidationError("id_dependiente debe ser un número entero")
    
    if not req["body"]:
        raise ValidationError("El cuerpo de la solicitud es requerido")
    
    result = service.update_dependiente(dependiente_id, req["body"])
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return ok(result, "Dependiente actualizado exitosamente", request_id)


def handle_add_dependiente(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle POST /add-dependiente/{id_asegurado}"""
    asegurado_id = req["pathParameters"].get("id_asegurado")
    if not asegurado_id:
        raise ValidationError("Falta id_asegurado en la ruta")
    
    try:
        asegurado_id = int(asegurado_id)
    except ValueError:
        raise ValidationError("id_asegurado debe ser un número entero")
    
    if not req["body"]:
        raise ValidationError("El cuerpo de la solicitud es requerido")
    
    result = service.add_dependiente(asegurado_id, req["body"])
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return created(result, "Dependiente agregado exitosamente", request_id)


def handle_delete_dependiente(req: Dict, request_id: str, start_time: float) -> Dict:
    """Handle DELETE /delete-dependiente/{id_dependiente}"""
    dependiente_id = req["pathParameters"].get("id_dependiente")
    if not dependiente_id:
        raise ValidationError("Falta id_dependiente en la ruta")
    
    try:
        dependiente_id = int(dependiente_id)
    except ValueError:
        raise ValidationError("id_dependiente debe ser un número entero")
    
    service.delete_dependiente(dependiente_id)
    
    # Add latency metric
    latency = (time.time() - start_time) * 1000
    metrics.add_metric(name="RequestLatency", unit=MetricUnit.Milliseconds, value=latency)
    
    return ok({"deleted": True}, "Dependiente eliminado exitosamente", request_id)


