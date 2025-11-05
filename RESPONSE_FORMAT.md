# Response Format with Status and Spanish Messages

## ✅ New Response Format

All responses now include:
- **`status`** (boolean): `true` for success, `false` for errors
- **`message`** (string): Description in Spanish of the action performed

## 📋 Success Response Examples

### GET /get-asegurados
```json
{
  "status": true,
  "message": "Lista de asegurados obtenida exitosamente",
  "data": {
    "data": [
      {
        "id": 1,
        "primer_nombre": "Juan",
        "primer_apellido": "Perez",
        ...
      }
    ],
    "pageIndex": 0,
    "pageSize": 25,
    "totalCount": 100
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### POST /create-asegurado
```json
{
  "status": true,
  "message": "Asegurado creado exitosamente",
  "data": {
    "asegurado": {
      "id": 105,
      "primer_nombre": "Juan",
      "primer_apellido": "Perez",
      ...
    },
    "dependientes": [...]
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### PUT /edit-asegurado/105
```json
{
  "status": true,
  "message": "Asegurado actualizado exitosamente",
  "data": {
    "id": 105,
    "primer_nombre": "Juan Carlos",
    "primer_apellido": "Perez",
    ...
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### DELETE /delete/105
```json
{
  "status": true,
  "message": "Asegurado eliminado exitosamente",
  "data": {
    "deleted": true
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### GET /get-dependientes/104
```json
{
  "status": true,
  "message": "Dependientes obtenidos exitosamente",
  "data": {
    "data": [
      {
        "id": 1,
        "primer_nombre": "Maria",
        ...
      }
    ],
    "pageIndex": 0,
    "pageSize": 100,
    "totalCount": 3
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### GET /search-name
```json
{
  "status": true,
  "message": "Búsqueda de asegurados completada exitosamente",
  "data": {
    "data": [...],
    "pageIndex": 0,
    "pageSize": 25,
    "totalCount": 50,
    "nextCursor": "2025-01-01T10:00:00Z,123"
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### PUT /edit-dependiente/42
```json
{
  "status": true,
  "message": "Dependiente actualizado exitosamente",
  "data": {
    "id": 42,
    "primer_nombre": "Maria Elena",
    ...
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### POST /add-dependiente/104
```json
{
  "status": true,
  "message": "Dependiente agregado exitosamente",
  "data": {
    "id": 43,
    "primer_nombre": "Carlos",
    "primer_apellido": "Martinez",
    "fecha_nacimiento": "2015-05-20",
    "sexo": "M",
    "status": true,
    "created_at": "2025-11-05T10:30:00Z",
    "updated_at": "2025-11-05T10:30:00Z"
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### DELETE /delete-dependiente/42
```json
{
  "status": true,
  "message": "Dependiente eliminado exitosamente",
  "data": {
    "deleted": true
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

### OPTIONS (CORS Preflight)
```json
{
  "status": true,
  "message": "Solicitud CORS aceptada",
  "data": {
    "message": "OK"
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

## ❌ Error Response Examples

### 400 Bad Request - Validation Error
```json
{
  "status": false,
  "message": "Datos de solicitud inválidos",
  "error": {
    "code": "ValidationError",
    "message": "Datos de solicitud inválidos",
    "details": {
      "errors": [
        {
          "loc": ["body", "asegurado", "fecha_nacimiento"],
          "msg": "field required",
          "type": "value_error.missing"
        }
      ]
    },
    "requestId": "abc-123-def"
  }
}
```

### 400 Bad Request - Missing Field
```json
{
  "status": false,
  "message": "Falta id_asegurado en la ruta",
  "error": {
    "code": "ValidationError",
    "message": "Falta id_asegurado en la ruta",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

### 400 Bad Request - Invalid Type
```json
{
  "status": false,
  "message": "id_asegurado debe ser un número entero",
  "error": {
    "code": "ValidationError",
    "message": "id_asegurado debe ser un número entero",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

### 400 Bad Request - Missing Body
```json
{
  "status": false,
  "message": "El cuerpo de la solicitud es requerido",
  "error": {
    "code": "ValidationError",
    "message": "El cuerpo de la solicitud es requerido",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

### 400 Bad Request - Unsupported Route
```json
{
  "status": false,
  "message": "Ruta no soportada: GET /invalid-path",
  "error": {
    "code": "ValidationError",
    "message": "Ruta no soportada: GET /invalid-path",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

### 404 Not Found
```json
{
  "status": false,
  "message": "Asegurado with id 999999 not found",
  "error": {
    "code": "NotFound",
    "message": "Asegurado with id 999999 not found",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

### 409 Conflict
```json
{
  "status": false,
  "message": "Asegurado con este número de documento ya existe",
  "error": {
    "code": "Conflict",
    "message": "Asegurado con este número de documento ya existe",
    "details": {
      "field": "numero_documento",
      "value": "1234567890101"
    },
    "requestId": "abc-123-def"
  }
}
```

### 401 Unauthorized
```json
{
  "status": false,
  "message": "No autorizado",
  "error": {
    "code": "Unauthorized",
    "message": "No autorizado",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

### 403 Forbidden
```json
{
  "status": false,
  "message": "Prohibido",
  "error": {
    "code": "Forbidden",
    "message": "Prohibido",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

### 500 Internal Server Error
```json
{
  "status": false,
  "message": "Error interno del servidor",
  "error": {
    "code": "InternalError",
    "message": "Error interno del servidor",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

## 📊 Response Structure

### Success Response Structure
```typescript
{
  status: boolean;          // Always true for success
  message: string;          // Spanish description
  data: any;                // Response data
  meta: {
    requestId?: string;     // Request correlation ID
    [key: string]: any;     // Additional metadata
  }
}
```

### Error Response Structure
```typescript
{
  status: boolean;          // Always false for errors
  message: string;          // Spanish error description
  error: {
    code: string;           // Error code (ValidationError, NotFound, etc.)
    message: string;        // Same as top-level message
    details: object;        // Additional error details
    requestId?: string;     // Request correlation ID
  }
}
```

## 🌐 Spanish Messages by Endpoint

| Endpoint | Success Message |
|----------|----------------|
| GET /search-name | "Búsqueda de asegurados completada exitosamente" |
| GET /get-asegurados | "Lista de asegurados obtenida exitosamente" |
| GET /get-dependientes/{id} | "Dependientes obtenidos exitosamente" |
| POST /create-asegurado | "Asegurado creado exitosamente" |
| DELETE /delete/{id} | "Asegurado eliminado exitosamente" |
| PUT /edit-asegurado/{id} | "Asegurado actualizado exitosamente" |
| PUT /edit-dependiente/{id} | "Dependiente actualizado exitosamente" |
| POST /add-dependiente/{id} | "Dependiente agregado exitosamente" |
| DELETE /delete-dependiente/{id} | "Dependiente eliminado exitosamente" |
| OPTIONS | "Solicitud CORS aceptada" |

## 🚨 Spanish Error Messages

| Error Type | Spanish Message |
|------------|----------------|
| Missing path parameter | "Falta {param} en la ruta" |
| Invalid type | "{param} debe ser un número entero" |
| Missing body | "El cuerpo de la solicitud es requerido" |
| Invalid data | "Datos de solicitud inválidos" |
| Unsupported route | "Ruta no soportada: {method} {path}" |
| Unauthorized | "No autorizado" |
| Forbidden | "Prohibido" |
| Not found | "Recurso no encontrado" (default) |
| Internal error | "Error interno del servidor" |

## 🔄 Backward Compatibility

**Breaking Change:** The response structure has changed. Clients must update to handle:
1. New `status` field (boolean)
2. New `message` field (string, Spanish)
3. `data` field now nested under top level (same content as before)

**Migration Example:**

**Before:**
```json
{
  "data": {...},
  "meta": {"requestId": "..."}
}
```

**After:**
```json
{
  "status": true,
  "message": "...",
  "data": {...},
  "meta": {"requestId": "..."}
}
```

## ✅ Testing the New Format

```bash
# Success example
curl https://your-lambda-url/get-asegurados

# Error example
curl https://your-lambda-url/get-asegurados/invalid

# Check status field
curl https://your-lambda-url/get-asegurados | jq '.status'

# Check message field
curl https://your-lambda-url/get-asegurados | jq '.message'
```

---

**Package:** `lambda-package.zip` (21.7 MB)  
**Status:** ✅ Ready to deploy with Spanish messages
