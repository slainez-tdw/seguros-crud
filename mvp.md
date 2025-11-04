Perfect. Here’s a clean “instruction pack” you can drop into your Copilot agent so it scaffolds a **Python (AWS Lambda) CRUD API** for your insurance DB, with **server-side pagination, sorting and column filters compatible with TanStack Table**. I’ve included guardrails, payload shapes, and SQL patterns (parameterized) plus AWS best practices.

---

# Project: Seguros CRUD (AWS Lambda + API Gateway + PostgreSQL/RDS)

## High-level architecture (what to build)

* **API Gateway (HTTP API)** → **AWS Lambda (Python 3.12/3.13)** → **Amazon RDS (PostgreSQL) via RDS Proxy**

  * Keep the Lambda handler thin; put business logic and SQL in separate modules. Use **AWS Lambda Powertools (Python)** for structured logs, tracing, metrics, and idempotency. ([docs.aws.amazon.com][1])
  * Use **RDS Proxy** to avoid connection storms and reuse warm DB connections across invocations. Initialize the DB client **once at import time** and reuse it. ([Amazon Web Services, Inc.][2])
  * Provide an **OpenAPI 3** file and import it into API Gateway (code-first). ([docs.aws.amazon.com][3])

---

## Database (given)

Tables: `public.asegurados`, `public.dependientes`, and junction `public.asegurado_dependiente` (with `ON DELETE CASCADE` from junction to parents).

> Note: Deleting an **asegurado** will cascade to delete rows in the **junction** table; it **won’t automatically delete** the `dependientes` rows unless you explicitly do so. Implement a rule: **delete only those dependientes that are *exclusively* linked to the deleted asegurado** (details below).

---

## Endpoints to implement

> Base path is illustrative; use `/api` if you prefer. All responses are JSON with a consistent envelope and CORS support when enabled.

### 1) `GET /search-name`

Search across name/lastname fields in **asegurados** with server-side pagination + sorting.

**Query params (TanStack-friendly):**

* `pageIndex` (default `0`), `pageSize` (default `25`, max `100`) — for **offset** style
* `sorting` — JSON string from TanStack, e.g. `[{"id":"primer_apellido","desc":true}]`
* `query` — free-text for ILIKE against these columns:
  `primer_nombre, segundo_nombre, tercer_nombre, primer_apellido, segundo_apellido, apellido_casada`
* `columnFilters` — JSON array from TanStack, e.g. `[{"id":"sexo","value":"F"}]`

  * Only whitelist known columns & safe operators.

**SQL (parameterized):**

* Build a **WHERE** with `ILIKE %query%` across the whitelisted name columns (use `OR`) plus any column filters.
* Sorting: translate the **first** valid TanStack sort rule to an `ORDER BY <column> ASC|DESC` (whitelist columns).
* Pagination (offset): `LIMIT %s OFFSET %s` with `offset = pageIndex*pageSize`.
* Also return a `totalCount` via a separate `COUNT(*)` using the same filters (for TanStack’s pagination UI).
  TanStack’s server-side mode expects you to do the sorting/pagination **on the server**. ([tanstack.com][4])

> For large tables, also support **keyset/cursor** pagination (`cursor` param = last seen `(created_at,id)`), which scales far better than big `OFFSET`. Keep offset as default for simplicity; expose cursor as an opt-in. ([citusdata.com][5])

---

### 2) `GET /get-asegurados`

List all **asegurados** with **pagination + sorting + column filters** (same parameter contract as `/search-name`).

* Default sort: `ORDER BY created_at DESC, id DESC`.
* Support **cursor** mode: `cursor=<created_at,id>`; in SQL:
  `WHERE (created_at, id) < (%s, %s) ORDER BY created_at DESC, id DESC LIMIT %s`. ([citusdata.com][5])

**Return:**

```json
{
  "data": [...],
  "pageIndex": 0,
  "pageSize": 25,
  "totalCount": 1234,
  "nextCursor": "2025-11-04T10:00:01Z,12345"
}
```

---

### 3) `GET /get-dependientes/{id_asegurado}`

List **dependientes** for a given asegurado (join via `asegurado_dependiente`).

* Pagination optional (same pattern).
* SQL (sketch):

```sql
SELECT d.*
FROM public.dependientes d
JOIN public.asegurado_dependiente ad ON ad.id_dependientes = d.id
WHERE ad.id_asegurados = $1
ORDER BY d.created_at DESC, d.id DESC
LIMIT $2 OFFSET $3;
```

---

### 4) `POST /create-asegurado`

Create an **asegurado** with its `dependientes` in a **single transaction**:

* Body includes:

```json
{
  "asegurado": { /* fields from table, nullable allowed */ },
  "dependientes": [
    { /* fields */ },
    ...
  ]
}
```

* Steps (transaction):

  1. `INSERT INTO asegurados (...) VALUES (...) RETURNING id;`
  2. For each dependiente in payload: `INSERT INTO dependientes (...) RETURNING id;`
  3. For each returned dep id: `INSERT INTO asegurado_dependiente(id_asegurados, id_dependientes) VALUES ($aseg,$dep);`
* Consider **idempotency** via an `Idempotency-Key` header to avoid duplicate creates on retries (Powertools Idempotency). ([docs.aws.amazon.com][6])

---

### 5) `DELETE /delete/{id_asegurado}`

Delete the asegurado and **any dependientes that are only linked to this asegurado**, all in **one transaction**:

* `DELETE FROM asegurados WHERE id = $1;` (this cascades only the junction rows)
* Then:

```sql
DELETE FROM dependientes d
USING (
  SELECT d2.id
  FROM dependientes d2
  JOIN asegurado_dependiente ad2 ON ad2.id_dependientes = d2.id
  GROUP BY d2.id
  HAVING COUNT(*) = 1 AND MAX(ad2.id_asegurados) = $1
) solo
WHERE d.id = solo.id;
```

* Return `{ "deleted": true }` if successful.

---

### 6) `PUT /edit-asegurado/{id_asegurado}`

Partial or full update of asegurado fields.

* Validate fields; build dynamic `SET` list with only provided keys (whitelist).
* `UPDATE ... WHERE id = $1 RETURNING *;`
* Return updated record; 404 if not found.

### 7) `PUT /edit-dependiente/{id_dependiente}`

Same pattern as above for dependiente.

---

## Request/Response envelopes

**Success:**

```json
{ "data": <object|array>, "meta": { "requestId": "<aws-request-id>" } }
```

**Error:**

```json
{
  "error": {
    "code": "ValidationError|NotFound|Conflict|Unauthorized|Forbidden|Internal",
    "message": "human readable",
    "details": { },
    "requestId": "<aws-request-id>"
  }
}
```

---

## TanStack Table compatibility (server-side mode)

* Expect these query params (strings):

  * `pageIndex`, `pageSize`
  * `sorting` → JSON like `[{"id":"primer_apellido","desc":true}]`
  * `columnFilters` → JSON like `[{"id":"sexo","value":"F"}]`
* Your backend must apply sorting/filters itself when `manualSorting`/`manualFiltering` are enabled on the front end. ([tanstack.com][4])

**Backend parsing rules:**

* Parse JSON strings safely; **ignore** unrecognized columns/operators.
* **Whitelist** sortable/filterable columns to prevent SQL injection (never concatenate raw column names).
* Only support sane operators: `=`, `ILIKE %value%`, `BETWEEN` for dates.

---

## Python & SQL patterns (in Lambda)

* **Psycopg** (psycopg3) with **RDS Proxy**. Create the connection **once** at module import and reuse. Avoid manual pools (RDS Proxy handles pooling). ([Amazon Web Services, Inc.][2])
* Always use **parameterized queries** (`%s`/`$1`) and explicit column lists.
* For **cursor** pagination prefer `(created_at, id)` composite index and **seek (keyset) pagination** for scalability; keep `limit/offset` as a compatibility path. ([citusdata.com][5])
* Add a **covering index** for common sorts/filters, e.g. on `asegurados(created_at DESC, id DESC)` and any frequently filtered columns.

**Example: building ORDER BY safely (Python):**

```python
ALLOWED_SORTS = {
  "created_at": "created_at",
  "id": "id",
  "primer_apellido": "primer_apellido",
  "primer_nombre": "primer_nombre",
}
col = ALLOWED_SORTS.get(sort["id"], "created_at")
direction = "DESC" if sort.get("desc") else "ASC"
sql += f" ORDER BY {col} {direction}"
```

---

## Security, reliability & observability

* **Auth**: use JWT authorizer or IAM; apply fine-grained authorization checks in the service layer.
* **Validation**: Pydantic models for requests/responses; return `400` on validation errors.
* **Idempotency**: POST `/create-asegurado` supports `Idempotency-Key`. ([docs.aws.amazon.com][6])
* **Powertools**: JSON logs (with `service`, `cold_start`, `route`, `status`), metrics (e.g., `AseguradoCreated`, `QueryLatencyMs`), tracing for DB calls. ([docs.aws.amazon.com][1])

---

## OpenAPI (minimum)

* Define schemas for `Asegurado`, `Dependiente`, `CreateAseguradoRequest`, `PaginatedAseguradosResponse`, `ErrorResponse`.
* Tag endpoints under `Seguros`.
* Import into API Gateway (OpenAPI v3). ([docs.aws.amazon.com][3])

---

## Performance & pagination choices

* **Default:** offset pagination (simpler and works with TanStack’s `pageIndex/pageSize`).
* **Scale path:** enable **cursor** pagination via `cursor` parameter for infinite-scroll or “Load more” UX; document that it’s the preferred mode when datasets grow (avoids the cost of large `OFFSET`). ([citusdata.com][5])

---

## Definition of Done (what Copilot must deliver)

1. **Lambda package** with:

* `handlers/http.py` (routes + request parsing + response mapper)
* `domain/models.py` (Pydantic schemas)
* `services/seguros.py` (business logic)
* `data/repo.py` (psycopg3 queries; parameterized; transaction helpers)
* `utils/pagination.py` (offset + cursor helpers)
* `powertools/{logger.py,tracer.py,metrics.py}` wiring

2. **Endpoints implemented** exactly as above, including:

* Server-side pagination, sorting and column filters (TanStack-compatible) on `/search-name` and `/get-asegurados`.
* Transactional create & delete semantics as specified.

3. **OpenAPI 3** file covering all endpoints + schemas (importable to API Gateway). ([docs.aws.amazon.com][3])

4. **Observability**: Powertools JSON logs + EMF metrics + X-Ray tracing enabled. ([docs.aws.amazon.com][1])

5. **RDS best practices**: One global psycopg connection via **RDS Proxy**; no client-side pools. ([Amazon Web Services, Inc.][2])

---

## Copilot prompt (paste this verbatim)

```
Build a Python AWS Lambda (3.12/3.13) API behind API Gateway for a PostgreSQL insurance DB.

Endpoints:
- GET /search-name
- GET /get-asegurados
- GET /get-dependientes/{id_asegurado}
- POST /create-asegurado
- DELETE /delete/{id_asegurado}
- PUT /edit-asegurado/{id_asegurado}
- PUT /edit-dependiente/{id_dependiente}

Functional rules:
- Server-side pagination, sorting, and column filters compatible with TanStack Table:
  Query params: pageIndex, pageSize, sorting(JSON), columnFilters(JSON)
- Sorting/filters must be whitelisted per column; apply on server.
- Provide both OFFSET pagination (default) and cursor-based pagination (cursor=<created_at,id>).
- /create-asegurado inserts asegurado + dependientes + junction in a single transaction; support Idempotency-Key header.
- /delete/{id_asegurado} deletes asegurado; also delete dependientes that are only linked to this asegurado (transaction); leave shared dependientes intact.
- All SQL must be parameterized; NEVER interpolate user input in SQL/identifiers.
- Default sort: created_at DESC, id DESC.

Non-functional:
- Use RDS Proxy; one psycopg3 connection created at module import (reused per warm invoke).
- Use AWS Lambda Powertools for JSON logging, metrics, tracing; include requestId, route, status, latencyMs metrics.
- Pydantic models for request/response.
- OpenAPI 3 spec included for all routes + schemas (importable into API Gateway).
- Return envelopes: { "data": ..., "meta": { "requestId": "..." } } or { "error": { ... } }.
```

---

### References

* TanStack Table server-side pagination & sorting behavior and params. ([tanstack.com][4])
* Why **keyset/cursor** pagination scales better than large offsets (Postgres). ([citusdata.com][5])
* Powertools for AWS Lambda (Python): logging, metrics, idempotency. ([docs.aws.amazon.com][1])
* RDS Proxy with Lambda for connection management. ([Amazon Web Services, Inc.][2])
* Importing OpenAPI into API Gateway. ([docs.aws.amazon.com][3])

If you want, I can also spit out the OpenAPI skeleton and the psycopg3 repo functions for each route so you can plug them directly into your build.

[1]: https://docs.aws.amazon.com/lambda/latest/dg/powertools-for-lambda.html?utm_source=chatgpt.com "Powertools for AWS Lambda"
[2]: https://aws.amazon.com/blogs/compute/using-amazon-rds-proxy-with-aws-lambda/?utm_source=chatgpt.com "Using Amazon RDS Proxy with AWS Lambda"
[3]: https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-import-api.html?utm_source=chatgpt.com "Develop REST APIs using OpenAPI in API Gateway"
[4]: https://tanstack.com/table/v8/docs/guide/pagination?utm_source=chatgpt.com "Pagination Guide | TanStack Table Docs"
[5]: https://www.citusdata.com/blog/2016/03/30/five-ways-to-paginate/?utm_source=chatgpt.com "Five ways to paginate in Postgres, from the basic to the exotic"
[6]: https://docs.aws.amazon.com/powertools/python/latest/utilities/idempotency/?utm_source=chatgpt.com "Idempotency - Powertools for AWS Lambda (Python)"
