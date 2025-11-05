# Database Schema Validation

## ✅ Confirmed Schema Mapping

### 1. Asegurados Table (`public.asegurados`)

**Database Columns:**
```sql
CREATE TABLE public.asegurados (
    id bigserial NOT NULL PRIMARY KEY,
    primer_nombre text NULL,
    segundo_nombre text NULL,
    tercer_nombre text NULL,
    primer_apellido text NULL,
    segundo_apellido text NULL,
    apellido_casada text NULL,
    fecha_nacimiento date NULL,
    sexo text NULL,
    telefono text NULL,
    correo_electronico text NULL,  -- ✅ Note: NOT 'email'
    direccion text NULL,
    plan text NULL,
    deducible text NULL,
    anexos text NULL,
    restricciones text NULL,
    created_at timestamptz DEFAULT now() NULL,
    status bool DEFAULT true NOT NULL,  -- ✅ Soft delete flag
    updated_at timestamptz NULL
);
```

**Pydantic Model:** `AseguradoBase`
- ✅ All columns mapped correctly
- ✅ Uses `correo_electronico` (not `email`)
- ✅ Includes `status`, `created_at`, `updated_at`
- ✅ Validates `sexo` as 'M' or 'F'

### 2. Dependientes Table (`public.dependientes`)

**Database Columns:**
```sql
CREATE TABLE public.dependientes (
    id bigserial NOT NULL PRIMARY KEY,
    primer_nombre text NULL,
    segundo_nombre text NULL,
    tercer_nombre text NULL,
    primer_apellido text NULL,
    segundo_apellido text NULL,
    apellido_casada text NULL,
    fecha_nacimiento date NULL,
    sexo text NULL,
    restricciones text NULL,
    pais_residencia text NULL,
    created_at timestamptz DEFAULT now() NULL,
    status bool DEFAULT true NOT NULL,  -- ✅ Soft delete flag
    updated_at timestamptz NULL
);
```

**Pydantic Model:** `DependienteBase`
- ✅ All columns mapped correctly
- ✅ Includes `restricciones`, `pais_residencia`
- ✅ Includes `status`, `created_at`, `updated_at`
- ✅ Validates `sexo` as 'M' or 'F'
- ⚠️ Note: `parentesco` is NOT in this table (it's in junction table logic, not stored)

### 3. Junction Table (`public.asegurado_dependiente`)

**Database Columns:**
```sql
CREATE TABLE public.asegurado_dependiente (
    id bigserial NOT NULL PRIMARY KEY,
    id_asegurados int8 NOT NULL,     -- ✅ FK to asegurados.id
    id_dependientes int8 NOT NULL,   -- ✅ FK to dependientes.id
    CONSTRAINT asegurado_dependiente_id_asegurados_id_dependientes_key 
        UNIQUE (id_asegurados, id_dependientes)
);

-- Indexes
CREATE INDEX idx_ad_asegurado ON public.asegurado_dependiente (id_asegurados);
CREATE INDEX idx_ad_dependiente ON public.asegurado_dependiente (id_dependientes);

-- Foreign Keys with CASCADE DELETE
ALTER TABLE public.asegurado_dependiente 
    ADD CONSTRAINT asegurado_dependiente_id_asegurados_fkey 
    FOREIGN KEY (id_asegurados) REFERENCES public.asegurados(id) ON DELETE CASCADE;

ALTER TABLE public.asegurado_dependiente 
    ADD CONSTRAINT asegurado_dependiente_id_dependientes_fkey 
    FOREIGN KEY (id_dependientes) REFERENCES public.dependientes(id) ON DELETE CASCADE;
```

**Repository Usage:**
- ✅ INSERT uses correct column names: `id_asegurados`, `id_dependientes`
- ✅ JOIN queries use correct aliases
- ✅ Soft delete handles orphaned dependientes correctly

## 📝 Correct Request Format for POST /create-asegurado

### Minimal Request
```json
{
  "asegurado": {
    "primer_nombre": "Juan",
    "primer_apellido": "Perez",
    "fecha_nacimiento": "1985-03-15",
    "sexo": "M"
  }
}
```

### Full Request with Dependientes
```json
{
  "asegurado": {
    "primer_nombre": "Juan",
    "segundo_nombre": "Carlos",
    "tercer_nombre": "Alberto",
    "primer_apellido": "Perez",
    "segundo_apellido": "Garcia",
    "apellido_casada": null,
    "fecha_nacimiento": "1985-03-15",
    "sexo": "M",
    "telefono": "555-1234",
    "correo_electronico": "juan.perez@example.com",
    "direccion": "Calle Principal #123, Zona 10, Guatemala",
    "plan": "PLAN_ORO",
    "deducible": "5000.00",
    "anexos": "Cobertura internacional incluida",
    "restricciones": "Pre-existencias excluidas primeros 6 meses"
  },
  "dependientes": [
    {
      "primer_nombre": "Maria",
      "segundo_nombre": "Elena",
      "primer_apellido": "Perez",
      "segundo_apellido": "Lopez",
      "fecha_nacimiento": "2010-06-20",
      "sexo": "F",
      "restricciones": "Alergias a penicilina",
      "pais_residencia": "Guatemala"
    },
    {
      "primer_nombre": "Pedro",
      "primer_apellido": "Perez",
      "segundo_apellido": "Lopez",
      "fecha_nacimiento": "2015-09-10",
      "sexo": "M",
      "restricciones": null,
      "pais_residencia": "Guatemala"
    }
  ]
}
```

## ⚠️ Fields REMOVED from Models

These fields **DO NOT exist** in your database and were removed:

### Asegurados (Removed):
- ❌ `email` → Use `correo_electronico` instead
- ❌ `tipo_documento`, `numero_documento`, `dpi`, `nit`
- ❌ `nacionalidad`, `estado_civil`
- ❌ `ciudad`, `departamento`, `pais`, `codigo_postal`
- ❌ `ocupacion`, `empresa`, `telefono_empresa`, `salario`
- ❌ `tipo_poliza`, `numero_poliza`
- ❌ `fecha_inicio_poliza`, `fecha_fin_poliza`
- ❌ `prima_mensual`, `cobertura`, `estado_poliza`
- ❌ `beneficiario`, `parentesco_beneficiario`, `porcentaje_beneficiario`
- ❌ `observaciones`

### Dependientes (Removed):
- ❌ `tipo_documento`, `numero_documento`
- ❌ `nacionalidad`, `estado_civil`
- ❌ `telefono`, `email`, `direccion`
- ❌ `ciudad`, `departamento`, `pais`
- ❌ `parentesco` (conceptually exists via relationship, but not stored in dependientes table)

## ✅ Validation Rules

### Asegurado Required Fields:
1. `primer_nombre` (string, required)
2. `primer_apellido` (string, required)
3. `fecha_nacimiento` (date, required, format: "YYYY-MM-DD")
4. `sexo` (enum, required, values: "M" or "F")

### Dependiente Required Fields:
1. `primer_nombre` (string, required)
2. `primer_apellido` (string, required)
3. `fecha_nacimiento` (date, required, format: "YYYY-MM-DD")
4. `sexo` (enum, required, values: "M" or "F")

### Optional Fields:
- All other fields are optional (can be `null` or omitted)
- `status` defaults to `true` (active)
- `created_at` auto-generated on INSERT
- `updated_at` auto-generated on UPDATE

## 🔄 Soft Delete Behavior

When deleting an asegurado (DELETE /delete/{id}):

1. **Asegurado**: `UPDATE asegurados SET status = false WHERE id = ?`
2. **Orphaned Dependientes**: If a dependiente is ONLY linked to this asegurado:
   - `UPDATE dependientes SET status = false WHERE ...`
3. **Junction Table**: Records remain (CASCADE delete not triggered for soft delete)

## 📊 Query Filters

All list/search queries automatically filter by `status = true` to exclude soft-deleted records:

```sql
-- Example: List asegurados
SELECT * FROM public.asegurados WHERE status = true;

-- Example: Get dependientes
SELECT d.* 
FROM public.dependientes d
JOIN public.asegurado_dependiente ad ON ad.id_dependientes = d.id
WHERE ad.id_asegurados = ? AND d.status = true;
```

## 🧪 Test Cases

### 1. Create Asegurado Only
```json
{
  "asegurado": {
    "primer_nombre": "Test",
    "primer_apellido": "User",
    "fecha_nacimiento": "1990-01-01",
    "sexo": "M",
    "correo_electronico": "test@example.com",
    "telefono": "555-0000",
    "plan": "BASIC"
  }
}
```

### 2. Create with Single Dependiente
```json
{
  "asegurado": {
    "primer_nombre": "Test",
    "primer_apellido": "Parent",
    "fecha_nacimiento": "1985-05-15",
    "sexo": "F",
    "plan": "FAMILY"
  },
  "dependientes": [
    {
      "primer_nombre": "Test",
      "primer_apellido": "Child",
      "fecha_nacimiento": "2010-10-10",
      "sexo": "M",
      "pais_residencia": "Guatemala"
    }
  ]
}
```

### 3. Create with Multiple Dependientes
```json
{
  "asegurado": {
    "primer_nombre": "Large",
    "primer_apellido": "Family",
    "fecha_nacimiento": "1980-03-20",
    "sexo": "M",
    "plan": "PREMIUM",
    "deducible": "10000"
  },
  "dependientes": [
    {
      "primer_nombre": "Child",
      "primer_apellido": "One",
      "fecha_nacimiento": "2005-01-01",
      "sexo": "F"
    },
    {
      "primer_nombre": "Child",
      "primer_apellido": "Two",
      "fecha_nacimiento": "2008-06-15",
      "sexo": "M"
    },
    {
      "primer_nombre": "Child",
      "primer_apellido": "Three",
      "fecha_nacimiento": "2012-12-25",
      "sexo": "F"
    }
  ]
}
```

## ✅ Schema Compliance Summary

| Component | Status | Notes |
|-----------|--------|-------|
| Asegurados Model | ✅ Matches | All 15 columns mapped correctly |
| Dependientes Model | ✅ Matches | All 11 columns mapped correctly |
| Junction Table | ✅ Correct | Uses `id_asegurados`, `id_dependientes` |
| Soft Delete | ✅ Implemented | Uses `status` flag on both tables |
| Validation | ✅ Working | Pydantic validates required fields |
| CREATE endpoint | ✅ Ready | Accepts correct schema |
| UPDATE endpoints | ✅ Ready | Dynamic column updates |
| DELETE endpoint | ✅ Ready | Soft delete with orphan cleanup |
| GET endpoints | ✅ Ready | Filters by `status = true` |
| Pagination | ✅ Working | Supports pageIndex/pageSize |

---

**Status:** ✅ All schema mappings validated and corrected  
**Ready to deploy:** Yes  
**Breaking changes:** Removed fields that didn't exist in DB
