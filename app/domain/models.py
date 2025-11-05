"""
Pydantic models for request/response validation and serialization.
Matches actual PostgreSQL database schema.
"""
from datetime import datetime, date
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field, ConfigDict, field_validator


# ============================================================================
# Base Models - Matching Actual DB Schema
# ============================================================================

class AseguradoBase(BaseModel):
    """
    Base fields for Asegurado - matches public.asegurados table schema
    
    Database columns:
    - id, primer_nombre, segundo_nombre, tercer_nombre
    - primer_apellido, segundo_apellido, apellido_casada
    - fecha_nacimiento, sexo, telefono, correo_electronico
    - direccion, plan, deducible, anexos, restricciones
    - status, created_at, updated_at
    """
    primer_nombre: Optional[str] = None
    segundo_nombre: Optional[str] = None
    tercer_nombre: Optional[str] = None
    primer_apellido: Optional[str] = None
    segundo_apellido: Optional[str] = None
    apellido_casada: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[str] = Field(None, pattern="^[MF]$")
    telefono: Optional[str] = None
    correo_electronico: Optional[str] = Field(None, description="Email address")
    direccion: Optional[str] = None
    plan: Optional[str] = Field(None, description="Insurance plan")
    deducible: Optional[str] = Field(None, description="Deductible amount")
    anexos: Optional[str] = Field(None, description="Attachments/annexes")
    restricciones: Optional[str] = Field(None, description="Restrictions")
    
    @field_validator('sexo', mode='before')
    @classmethod
    def validate_sexo(cls, v):
        if v is None:
            return v
        if isinstance(v, str):
            v = v.upper()
            if v not in ['M', 'F']:
                raise ValueError("sexo must be 'M' or 'F'")
        return v


class Asegurado(AseguradoBase):
    """Full Asegurado model with ID and timestamps"""
    id: int
    status: Optional[bool] = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class DependienteBase(BaseModel):
    """
    Base fields for Dependiente - matches public.dependientes table schema
    
    Database columns:
    - id, primer_nombre, segundo_nombre, tercer_nombre
    - primer_apellido, segundo_apellido, apellido_casada
    - fecha_nacimiento, sexo, restricciones, pais_residencia
    - status, created_at, updated_at
    """
    primer_nombre: Optional[str] = None
    segundo_nombre: Optional[str] = None
    tercer_nombre: Optional[str] = None
    primer_apellido: Optional[str] = None
    segundo_apellido: Optional[str] = None
    apellido_casada: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[str] = Field(None, pattern="^[MF]$")
    restricciones: Optional[str] = Field(None, description="Medical or other restrictions")
    pais_residencia: Optional[str] = Field(None, description="Country of residence")
    
    @field_validator('sexo', mode='before')
    @classmethod
    def validate_sexo(cls, v):
        if v is None:
            return v
        if isinstance(v, str):
            v = v.upper()
            if v not in ['M', 'F']:
                raise ValueError("sexo must be 'M' or 'F'")
        return v


class Dependiente(DependienteBase):
    """Full Dependiente model with ID and timestamps"""
    id: int
    status: Optional[bool] = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# Request Models
# ============================================================================

class CreateAseguradoRequest(BaseModel):
    """Request for creating an asegurado with dependientes"""
    asegurado: AseguradoBase
    dependientes: List[DependienteBase] = Field(default_factory=list)


class UpdateAseguradoRequest(AseguradoBase):
    """Request for updating an asegurado (partial updates allowed)"""
    pass


class UpdateDependienteRequest(DependienteBase):
    """Request for updating a dependiente (partial updates allowed)"""
    pass


# ============================================================================
# TanStack Table Models
# ============================================================================

class SortingRule(BaseModel):
    """TanStack Table sorting rule"""
    id: str  # Column name
    desc: bool = False


class ColumnFilter(BaseModel):
    """TanStack Table column filter"""
    id: str  # Column name
    value: Any  # Filter value


class PaginationParams(BaseModel):
    """TanStack Table pagination parameters"""
    pageIndex: int = Field(default=0, ge=0)
    pageSize: int = Field(default=25, ge=1, le=100)
    sorting: List[SortingRule] = Field(default_factory=list)
    columnFilters: List[ColumnFilter] = Field(default_factory=list)
    query: Optional[str] = None  # Free-text search
    cursor: Optional[str] = None  # For cursor-based pagination


# ============================================================================
# Response Models
# ============================================================================

class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    data: List[Any]
    pageIndex: int
    pageSize: int
    totalCount: int
    nextCursor: Optional[str] = None
    meta: Dict[str, Any] = Field(default_factory=dict)


class AseguradoWithDependientes(Asegurado):
    """Asegurado with its dependientes"""
    dependientes: List[Dependiente] = Field(default_factory=list)


class SuccessResponse(BaseModel):
    """Generic success response"""
    data: Any
    meta: Dict[str, Any] = Field(default_factory=dict)


class DeleteResponse(BaseModel):
    """Delete operation response"""
    deleted: bool = True
    meta: Dict[str, Any] = Field(default_factory=dict)


# ============================================================================
# Error Models
# ============================================================================

class ErrorDetail(BaseModel):
    """Error detail structure"""
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    requestId: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response wrapper"""
    error: ErrorDetail


# ============================================================================
# Custom Exceptions
# ============================================================================

class AppException(Exception):
    """Base application exception"""
    def __init__(self, message: str, code: str = "Internal", details: Optional[Dict] = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(message)


class ValidationError(AppException):
    """Validation error"""
    def __init__(self, message: str, details: Optional[Dict] = None):
        super().__init__(message, "ValidationError", details)


class NotFoundError(AppException):
    """Resource not found error"""
    def __init__(self, message: str = "Resource not found", details: Optional[Dict] = None):
        super().__init__(message, "NotFound", details)


class ConflictError(AppException):
    """Conflict error (e.g., duplicate resource)"""
    def __init__(self, message: str, details: Optional[Dict] = None):
        super().__init__(message, "Conflict", details)


class UnauthorizedError(AppException):
    """Unauthorized error"""
    def __init__(self, message: str = "Unauthorized", details: Optional[Dict] = None):
        super().__init__(message, "Unauthorized", details)


class ForbiddenError(AppException):
    """Forbidden error"""
    def __init__(self, message: str = "Forbidden", details: Optional[Dict] = None):
        super().__init__(message, "Forbidden", details)
