# 🆕 New Endpoints Added - Summary

## Overview
Added 2 new endpoints to manage dependientes independently:
1. **POST /add-dependiente/{id_asegurado}** - Add dependiente to an asegurado
2. **DELETE /delete-dependiente/{id_dependiente}** - Soft delete a dependiente

---

## 1. POST /add-dependiente/{id_asegurado}

### Quick Info
- **Method**: POST
- **Path**: `/add-dependiente/{id_asegurado}`
- **Purpose**: Add a new dependiente and link it to an existing asegurado
- **Response**: 201 Created
- **Success Message**: "Dependiente agregado exitosamente"

### Request Example
```bash
POST /add-dependiente/104
Content-Type: application/json

{
  "primer_nombre": "Carlos",
  "primer_apellido": "Martinez",
  "fecha_nacimiento": "2015-05-20",
  "sexo": "M",
  "pais_residencia": "Guatemala"
}
```

### Response Example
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
    "pais_residencia": "Guatemala",
    "status": true,
    "created_at": "2025-11-05T10:30:00Z",
    "updated_at": "2025-11-05T10:30:00Z"
  },
  "meta": {
    "requestId": "abc-123"
  }
}
```

### What It Does
1. ✅ Validates asegurado exists and is active
2. ✅ Validates dependiente data (Pydantic)
3. ✅ Creates dependiente with status=true
4. ✅ Links to asegurado in junction table
5. ✅ Returns created dependiente
6. ✅ All in single transaction (atomic)

---

## 2. DELETE /delete-dependiente/{id_dependiente}

### Quick Info
- **Method**: DELETE
- **Path**: `/delete-dependiente/{id_dependiente}`
- **Purpose**: Soft delete a dependiente (removes from ALL asegurados)
- **Response**: 200 OK
- **Success Message**: "Dependiente eliminado exitosamente"

### Request Example
```bash
DELETE /delete-dependiente/42
```

### Response Example
```json
{
  "status": true,
  "message": "Dependiente eliminado exitosamente",
  "data": {
    "deleted": true
  },
  "meta": {
    "requestId": "abc-123"
  }
}
```

### What It Does
1. ✅ Validates dependiente exists and is active
2. ✅ Sets status=false (soft delete)
3. ✅ Updates updated_at timestamp
4. ✅ Removes from ALL asegurados (global effect)
5. ✅ Preserves data (not physical deletion)
6. ✅ All in single transaction (atomic)

---

## 🔄 Complete Workflow Example

### Scenario: Add and then delete a dependiente

```bash
# Step 1: Add dependiente to asegurado 104
curl -X POST "https://your-lambda-url/add-dependiente/104" \
  -H "Content-Type: application/json" \
  -d '{
    "primer_nombre": "Test",
    "primer_apellido": "User",
    "fecha_nacimiento": "2020-01-01",
    "sexo": "M"
  }'

# Response: {"status": true, "data": {"id": 99, ...}}

# Step 2: Verify it appears in dependientes list
curl "https://your-lambda-url/get-dependientes/104"

# Response shows the new dependiente

# Step 3: Delete the dependiente
curl -X DELETE "https://your-lambda-url/delete-dependiente/99"

# Response: {"status": true, "message": "Dependiente eliminado exitosamente"}

# Step 4: Verify it's gone
curl "https://your-lambda-url/get-dependientes/104"

# Response no longer includes the deleted dependiente
```

---

## 📊 All 9 Endpoints

| # | Method | Endpoint | Description |
|---|--------|----------|-------------|
| 1 | GET | `/search-name` | Search asegurados by name |
| 2 | GET | `/get-asegurados` | List all asegurados |
| 3 | GET | `/get-dependientes/{id}` | Get dependientes of asegurado |
| 4 | POST | `/create-asegurado` | Create asegurado with dependientes |
| 5 | DELETE | `/delete/{id}` | Delete asegurado + orphans |
| 6 | PUT | `/edit-asegurado/{id}` | Update asegurado |
| 7 | PUT | `/edit-dependiente/{id}` | Update dependiente |
| 8 | POST | `/add-dependiente/{id}` | **🆕 Add dependiente** |
| 9 | DELETE | `/delete-dependiente/{id}` | **🆕 Delete dependiente** |

---

## 🔧 Technical Implementation

### Files Modified
1. **app/data/repo.py**
   - Added `add_dependiente_to_asegurado()` method
   - Added `delete_dependiente()` method

2. **app/services/seguros.py**
   - Added `add_dependiente()` service method
   - Added `delete_dependiente()` service method

3. **app/handlers/http.py**
   - Added `handle_add_dependiente()` handler
   - Added `handle_delete_dependiente()` handler
   - Added route patterns for regex matching
   - Added routing logic in main handler

### Database Operations
- **add-dependiente**: 
  - INSERT into `dependientes` table
  - INSERT into `asegurado_dependiente` junction table
  
- **delete-dependiente**:
  - UPDATE `dependientes` SET `status=false`

### Validation
- Path parameters: Integer validation
- Request body: Pydantic DependienteBase model
- Existence checks: Asegurado/Dependiente must exist and be active

---

## 🎯 Key Differences

### add-dependiente vs create-asegurado
| Feature | add-dependiente | create-asegurado |
|---------|----------------|------------------|
| **Creates asegurado** | ❌ No | ✅ Yes |
| **Creates dependientes** | ✅ One | ✅ Multiple |
| **Requires existing asegurado** | ✅ Yes | ❌ No |
| **Use case** | Add child to existing family | Create new family |

### delete-dependiente vs delete asegurado
| Feature | delete-dependiente | delete asegurado |
|---------|-------------------|------------------|
| **Orphan cleanup** | ❌ No | ✅ Yes |
| **Scope** | Single dependiente | Asegurado + orphan dependientes |
| **Junction table** | Preserved | Preserved |
| **Affects all asegurados** | ✅ Yes | ❌ No |

---

## 📦 Deployment Package

```
✅ File: lambda-package.zip
✅ Size: 25.0 MB
✅ Python: 3.12.12
✅ Dependencies: psycopg 3.2.12, pydantic 2.12.4, aws-lambda-powertools 3.22.1
✅ Total Endpoints: 9
✅ Status: Ready to deploy
```

---

## 🧪 Test Checklist

Before deploying, test:

- [ ] POST /add-dependiente/{id} with valid asegurado
- [ ] POST /add-dependiente/{id} with invalid asegurado (404)
- [ ] POST /add-dependiente/{id} with invalid data (400)
- [ ] POST /add-dependiente/{id} with missing body (400)
- [ ] DELETE /delete-dependiente/{id} with valid dependiente
- [ ] DELETE /delete-dependiente/{id} with invalid dependiente (404)
- [ ] GET /get-dependientes/{id} after adding dependiente
- [ ] GET /get-dependientes/{id} after deleting dependiente
- [ ] Verify status=false in database for deleted dependiente
- [ ] Verify Spanish messages in all responses

---

## 🚀 Ready to Deploy!

Your Lambda package is ready with the 2 new endpoints. All responses include:
- ✅ `status` (boolean)
- ✅ `message` (Spanish)
- ✅ `data` (response payload)
- ✅ `meta` (requestId)

Upload `lambda-package.zip` to AWS Lambda and test!
