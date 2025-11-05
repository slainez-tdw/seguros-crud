"""
Business logic layer for Seguros operations.
"""
from typing import Dict, Any, List, Optional, Tuple
from app.data.repo import repository
from app.domain.models import (
    CreateAseguradoRequest, UpdateAseguradoRequest, UpdateDependienteRequest,
    NotFoundError, ValidationError
)
from app.utils.pagination import parse_cursor
from app.powertools.logger import logger
from app.powertools.tracer import tracer
from app.powertools.metrics import metrics, MetricUnit


class SegurosService:
    """Service layer for Seguros business logic"""
    
    def __init__(self):
        self.repo = repository
    
    @tracer.capture_method
    def search_asegurados_by_name(
        self,
        query: Optional[str] = None,
        column_filters: Optional[List[Dict]] = None,
        sorting: Optional[List[Dict]] = None,
        page_index: int = 0,
        page_size: int = 25,
        cursor_str: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search asegurados by name with server-side pagination, sorting, and filtering.
        """
        logger.info("Searching asegurados", extra={
            "query": query,
            "pageIndex": page_index,
            "pageSize": page_size
        })
        
        # Parse sorting (use first rule only)
        sort_column = "created_at"
        sort_desc = True
        if sorting and len(sorting) > 0:
            sort_rule = sorting[0]
            sort_column = sort_rule.get("id", "created_at")
            sort_desc = sort_rule.get("desc", True)
        
        # Parse cursor
        cursor = parse_cursor(cursor_str)
        
        # Execute search
        rows, total_count, next_cursor = self.repo.search_asegurados_by_name(
            query=query,
            column_filters=column_filters,
            sort_column=sort_column,
            sort_desc=sort_desc,
            page_index=page_index,
            page_size=page_size,
            cursor=cursor
        )
        
        # Add metrics
        metrics.add_metric(name="AseguradosSearched", unit=MetricUnit.Count, value=len(rows))
        
        return {
            "data": rows,
            "pageIndex": page_index,
            "pageSize": page_size,
            "totalCount": total_count,
            "nextCursor": next_cursor
        }
    
    @tracer.capture_method
    def list_asegurados(
        self,
        column_filters: Optional[List[Dict]] = None,
        sorting: Optional[List[Dict]] = None,
        page_index: int = 0,
        page_size: int = 25,
        cursor_str: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List all asegurados with server-side pagination, sorting, and filtering.
        """
        logger.info("Listing asegurados", extra={
            "pageIndex": page_index,
            "pageSize": page_size
        })
        
        # Parse sorting
        sort_column = "created_at"
        sort_desc = True
        if sorting and len(sorting) > 0:
            sort_rule = sorting[0]
            sort_column = sort_rule.get("id", "created_at")
            sort_desc = sort_rule.get("desc", True)
        
        # Parse cursor
        cursor = parse_cursor(cursor_str)
        
        # Execute list
        rows, total_count, next_cursor = self.repo.list_asegurados(
            column_filters=column_filters,
            sort_column=sort_column,
            sort_desc=sort_desc,
            page_index=page_index,
            page_size=page_size,
            cursor=cursor
        )
        
        # Add metrics
        metrics.add_metric(name="AseguradosListed", unit=MetricUnit.Count, value=len(rows))
        
        return {
            "data": rows,
            "pageIndex": page_index,
            "pageSize": page_size,
            "totalCount": total_count,
            "nextCursor": next_cursor
        }
    
    @tracer.capture_method
    def get_dependientes_by_asegurado(
        self,
        asegurado_id: int,
        page_index: int = 0,
        page_size: int = 100
    ) -> Dict[str, Any]:
        """
        Get all dependientes for a given asegurado.
        """
        logger.info(f"Getting dependientes for asegurado {asegurado_id}")
        
        # First verify asegurado exists
        asegurado = self.repo.get_asegurado_by_id(asegurado_id)
        if not asegurado:
            raise NotFoundError(f"Asegurado with id {asegurado_id} not found")
        
        # Get dependientes
        rows, total_count = self.repo.get_dependientes_by_asegurado(
            asegurado_id=asegurado_id,
            page_index=page_index,
            page_size=page_size
        )
        
        # Add metrics
        metrics.add_metric(name="DependientesRetrieved", unit=MetricUnit.Count, value=len(rows))
        
        return {
            "data": rows,
            "pageIndex": page_index,
            "pageSize": page_size,
            "totalCount": total_count
        }
    
    @tracer.capture_method
    def create_asegurado_with_dependientes(
        self,
        request_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create an asegurado with its dependientes in a single transaction.
        """
        logger.info("Creating asegurado with dependientes")
        
        # Validate request
        try:
            request = CreateAseguradoRequest(**request_data)
        except Exception as e:
            raise ValidationError(f"Invalid request data: {str(e)}")
        
        # Convert to dict for repository
        asegurado_data = request.asegurado.model_dump(exclude_none=True)
        dependientes_data = [dep.model_dump(exclude_none=True) for dep in request.dependientes]
        
        # Create in database
        result = self.repo.create_asegurado_with_dependientes(
            asegurado_data=asegurado_data,
            dependientes_data=dependientes_data
        )
        
        # Add metrics
        metrics.add_metric(name="AseguradoCreated", unit=MetricUnit.Count, value=1)
        metrics.add_metric(name="DependientesCreated", unit=MetricUnit.Count, value=len(dependientes_data))
        
        logger.info(f"Created asegurado {result['id']} with {len(dependientes_data)} dependientes")
        
        return result
    
    @tracer.capture_method
    def update_asegurado(
        self,
        asegurado_id: int,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update an asegurado by ID (partial update).
        """
        logger.info(f"Updating asegurado {asegurado_id}")
        
        # Validate updates
        try:
            update_request = UpdateAseguradoRequest(**updates)
            update_data = update_request.model_dump(exclude_none=True)
        except Exception as e:
            raise ValidationError(f"Invalid update data: {str(e)}")
        
        # Update in database
        result = self.repo.update_asegurado(asegurado_id, update_data)
        
        # Add metrics
        metrics.add_metric(name="AseguradoUpdated", unit=MetricUnit.Count, value=1)
        
        logger.info(f"Updated asegurado {asegurado_id}")
        
        return result
    
    @tracer.capture_method
    def update_dependiente(
        self,
        dependiente_id: int,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Update a dependiente by ID (partial update).
        """
        logger.info(f"Updating dependiente {dependiente_id}")
        
        # Validate updates
        try:
            update_request = UpdateDependienteRequest(**updates)
            update_data = update_request.model_dump(exclude_none=True)
        except Exception as e:
            raise ValidationError(f"Invalid update data: {str(e)}")
        
        # Update in database
        result = self.repo.update_dependiente(dependiente_id, update_data)
        
        # Add metrics
        metrics.add_metric(name="DependienteUpdated", unit=MetricUnit.Count, value=1)
        
        logger.info(f"Updated dependiente {dependiente_id}")
        
        return result
    
    @tracer.capture_method
    def add_dependiente(
        self,
        asegurado_id: int,
        dependiente_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Add a new dependiente and link it to an asegurado.
        """
        logger.info(f"Adding dependiente to asegurado {asegurado_id}")
        
        # Validate dependiente data
        try:
            dependiente_request = UpdateDependienteRequest(**dependiente_data)
            validated_data = dependiente_request.model_dump(exclude_none=True)
        except Exception as e:
            raise ValidationError(f"Invalid dependiente data: {str(e)}")
        
        # Add in database
        result = self.repo.add_dependiente_to_asegurado(asegurado_id, validated_data)
        
        # Add metrics
        metrics.add_metric(name="DependienteAdded", unit=MetricUnit.Count, value=1)
        
        logger.info(f"Added dependiente {result['id']} to asegurado {asegurado_id}")
        
        return result
    
    @tracer.capture_method
    def delete_dependiente(self, dependiente_id: int) -> bool:
        """
        Delete a dependiente (soft delete, removes from all asegurados).
        """
        logger.info(f"Deleting dependiente {dependiente_id}")
        
        # Delete in database
        result = self.repo.delete_dependiente(dependiente_id)
        
        # Add metrics
        metrics.add_metric(name="DependienteDeleted", unit=MetricUnit.Count, value=1)
        
        logger.info(f"Deleted dependiente {dependiente_id}")
        
        return result
    
    @tracer.capture_method
    def delete_asegurado(self, asegurado_id: int) -> bool:
        """
        Delete an asegurado and any dependientes that are exclusively linked to it.
        """
        logger.info(f"Deleting asegurado {asegurado_id}")
        
        # Delete in database
        result = self.repo.delete_asegurado_and_exclusive_dependientes(asegurado_id)
        
        # Add metrics
        metrics.add_metric(name="AseguradoDeleted", unit=MetricUnit.Count, value=1)
        
        logger.info(f"Deleted asegurado {asegurado_id}")
        
        return result


# Global service instance (reused across invocations)
service = SegurosService()
