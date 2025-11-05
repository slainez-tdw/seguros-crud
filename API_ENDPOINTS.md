# API Endpoints Documentation

## 📋 Complete Endpoint List

### Asegurados (9 endpoints total)

| Method | Endpoint | Description | Status |
|--------|----------|-------------|--------|
| GET | `/search-name` | Search asegurados by name | ✅ |
| GET | `/get-asegurados` | List all asegurados with pagination | ✅ |
| GET | `/get-dependientes/{id_asegurado}` | Get dependientes of an asegurado | ✅ |
| POST | `/create-asegurado` | Create asegurado with dependientes | ✅ |
| DELETE | `/delete/{id_asegurado}` | Soft delete asegurado and orphaned dependientes | ✅ |
| PUT | `/edit-asegurado/{id_asegurado}` | Update asegurado information | ✅ |
| PUT | `/edit-dependiente/{id_dependiente}` | Update dependiente information | ✅ |
| POST | `/add-dependiente/{id_asegurado}` | Add new dependiente to asegurado | ✅ NEW |
| DELETE | `/delete-dependiente/{id_dependiente}` | Soft delete dependiente | ✅ NEW |

---

## 🆕 New Endpoints

### 1. POST /add-dependiente/{id_asegurado}

**Description:** Add a new dependiente and link it to an existing asegurado.

**Path Parameters:**
- `id_asegurado` (integer, required): ID of the asegurado

**Request Body:**
```json
{
  "primer_nombre": "Carlos",
  "segundo_nombre": "Alberto",
  "tercer_nombre": null,
  "primer_apellido": "Martinez",
  "segundo_apellido": "Lopez",
  "apellido_casada": null,
  "fecha_nacimiento": "2015-05-20",
  "sexo": "M",
  "restricciones": "Ninguna",
  "pais_residencia": "Guatemala"
}
```

**Success Response (201 Created):**
```json
{
  "status": true,
  "message": "Dependiente agregado exitosamente",
  "data": {
    "id": 43,
    "primer_nombre": "Carlos",
    "segundo_nombre": "Alberto",
    "tercer_nombre": null,
    "primer_apellido": "Martinez",
    "segundo_apellido": "Lopez",
    "apellido_casada": null,
    "fecha_nacimiento": "2015-05-20",
    "sexo": "M",
    "restricciones": "Ninguna",
    "pais_residencia": "Guatemala",
    "status": true,
    "created_at": "2025-11-05T10:30:00Z",
    "updated_at": "2025-11-05T10:30:00Z"
  },
  "meta": {
    "requestId": "abc-123-def"
  }
}
```

**Error Responses:**

- **400 Bad Request** - Missing path parameter:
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

- **400 Bad Request** - Invalid data:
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
          "loc": ["sexo"],
          "msg": "sexo must be 'M' or 'F'",
          "type": "value_error"
        }
      ]
    },
    "requestId": "abc-123-def"
  }
}
```

- **404 Not Found** - Asegurado doesn't exist:
```json
{
  "status": false,
  "message": "Asegurado with id 99999 not found",
  "error": {
    "code": "NotFound",
    "message": "Asegurado with id 99999 not found",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

**cURL Example:**
```bash
curl -X POST "https://your-lambda-url/add-dependiente/104" \
  -H "Content-Type: application/json" \
  -d '{
    "primer_nombre": "Carlos",
    "primer_apellido": "Martinez",
    "fecha_nacimiento": "2015-05-20",
    "sexo": "M",
    "pais_residencia": "Guatemala"
  }'
```

**Business Logic:**
1. Validates that the asegurado exists and is active (status=true)
2. Validates the dependiente data using Pydantic model
3. Creates the dependiente with status=true by default
4. Creates a link in the `asegurado_dependiente` junction table
5. Returns the created dependiente with all fields
6. All operations in a single transaction (atomic)

---

### 2. DELETE /delete-dependiente/{id_dependiente}

**Description:** Soft delete a dependiente (sets status=false). This removes the dependiente from ALL asegurados.

**Path Parameters:**
- `id_dependiente` (integer, required): ID of the dependiente to delete

**Success Response (200 OK):**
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

**Error Responses:**

- **400 Bad Request** - Missing path parameter:
```json
{
  "status": false,
  "message": "Falta id_dependiente en la ruta",
  "error": {
    "code": "ValidationError",
    "message": "Falta id_dependiente en la ruta",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

- **400 Bad Request** - Invalid ID format:
```json
{
  "status": false,
  "message": "id_dependiente debe ser un número entero",
  "error": {
    "code": "ValidationError",
    "message": "id_dependiente debe ser un número entero",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

- **404 Not Found** - Dependiente doesn't exist:
```json
{
  "status": false,
  "message": "Dependiente with id 99999 not found",
  "error": {
    "code": "NotFound",
    "message": "Dependiente with id 99999 not found",
    "details": {},
    "requestId": "abc-123-def"
  }
}
```

**cURL Example:**
```bash
curl -X DELETE "https://your-lambda-url/delete-dependiente/42"
```

**Business Logic:**
1. Validates that the dependiente exists and is active (status=true)
2. Sets `status=false` and updates `updated_at` timestamp
3. The dependiente is removed from ALL asegurados (soft delete affects all relationships)
4. Does NOT delete the record physically (data is preserved)
5. All operations in a single transaction (atomic)

**Important Notes:**
- This is a **soft delete** (status=false), not a physical deletion
- Unlike deleting an asegurado, this does NOT have orphan logic
- The dependiente will be hidden from all queries that filter by status=true
- The junction table records remain, but queries filter by dependiente status
- To restore, manually update status=true in the database

---

## 📊 Comparison: DELETE Endpoints

| Feature | DELETE /delete/{id_asegurado} | DELETE /delete-dependiente/{id_dependiente} |
|---------|------------------------------|---------------------------------------------|
| **Target** | Asegurado | Dependiente |
| **Soft Delete** | ✅ Yes (status=false) | ✅ Yes (status=false) |
| **Orphan Cleanup** | ✅ Yes (exclusive dependientes) | ❌ No |
| **Scope** | Single asegurado + orphans | Single dependiente across ALL asegurados |
| **Junction Records** | Preserved | Preserved |
| **Reversible** | ✅ Yes (manual DB update) | ✅ Yes (manual DB update) |
| **Transaction** | ✅ Atomic | ✅ Atomic |

---

## 🔄 Complete CRUD Operations

### Asegurados
- ✅ **Create**: POST `/create-asegurado` (with dependientes)
- ✅ **Read**: GET `/get-asegurados` (list with pagination)
- ✅ **Read**: GET `/search-name` (search by name)
- ✅ **Update**: PUT `/edit-asegurado/{id}`
- ✅ **Delete**: DELETE `/delete/{id}` (soft delete with orphan cleanup)

### Dependientes
- ✅ **Create**: POST `/add-dependiente/{id_asegurado}` (add to asegurado) 🆕
- ✅ **Read**: GET `/get-dependientes/{id_asegurado}` (list by asegurado)
- ✅ **Update**: PUT `/edit-dependiente/{id}`
- ✅ **Delete**: DELETE `/delete-dependiente/{id}` (soft delete) 🆕

---

## 🔐 Security Notes

1. **Path Parameter Validation**: All endpoints validate path parameters are integers
2. **Body Validation**: Pydantic models validate all request bodies
3. **SQL Injection Protection**: All queries use parameterized statements
4. **Status Filtering**: All queries filter by `status=true` by default
5. **Transaction Safety**: All write operations use database transactions
6. **Error Handling**: Comprehensive error responses with Spanish messages

---

## 📈 Metrics & Observability

Each endpoint emits:
- **CloudWatch Metrics**: Request count, latency, errors
- **X-Ray Traces**: Full request tracing with annotations
- **Structured Logs**: JSON logs with correlation IDs

Metric Examples:
- `DependienteAdded` (Count): New dependiente added
- `DependienteDeleted` (Count): Dependiente deleted
- `RequestLatency` (Milliseconds): Response time
- `ValidationErrors` (Count): Validation failures

---

## 🧪 Testing Examples

### Add Dependiente
```bash
# Add dependiente to asegurado 104
curl -X POST "https://your-lambda-url/add-dependiente/104" \
  -H "Content-Type: application/json" \
  -d '{
    "primer_nombre": "Maria",
    "primer_apellido": "Garcia",
    "fecha_nacimiento": "2010-08-15",
    "sexo": "F",
    "pais_residencia": "Guatemala"
  }'
```

### Delete Dependiente
```bash
# Soft delete dependiente 42
curl -X DELETE "https://your-lambda-url/delete-dependiente/42"
```

### Verify Deletion
```bash
# Try to get dependientes for an asegurado
# Deleted dependiente should not appear
curl "https://your-lambda-url/get-dependientes/104"
```

---

## 📦 Package Information

- **File**: `lambda-package.zip`
- **Size**: 25.0 MB
- **Python Version**: 3.12.12
- **Total Endpoints**: 9 (including 2 new)
- **Status**: ✅ Ready to deploy

---

## 🚀 Deployment Steps

1. Upload `lambda-package.zip` to AWS Lambda
2. Update Function URL configuration if needed
3. Test new endpoints with sample requests
4. Monitor CloudWatch Logs for any errors
5. Check X-Ray traces for performance

---

## 📝 Response Format

All responses follow this structure:

**Success:**
```json
{
  "status": true,
  "message": "Spanish success message",
  "data": { ... },
  "meta": { "requestId": "..." }
}
```

**Error:**
```json
{
  "status": false,
  "message": "Spanish error message",
  "error": {
    "code": "ErrorType",
    "message": "Spanish error message",
    "details": { ... },
    "requestId": "..."
  }
}
```

---

**Last Updated**: November 5, 2025  
**API Version**: 2.0 (added add-dependiente and delete-dependiente)
