# Seguros CRUD API

Production-grade AWS Lambda API for managing insurance records (asegurados and dependientes) with PostgreSQL/RDS backend.

## Features

- ✅ **7 RESTful endpoints** for full CRUD operations
- ✅ **Server-side pagination, sorting, and filtering** compatible with TanStack Table
- ✅ **Cursor-based pagination** for scalability (in addition to offset pagination)
- ✅ **Transactional operations** for data consistency
- ✅ **AWS Lambda Powertools** for observability (structured logging, X-Ray tracing, CloudWatch metrics)
- ✅ **Pydantic validation** for all requests/responses
- ✅ **Parameterized SQL queries** to prevent SQL injection
- ✅ **RDS Proxy support** for connection pooling and reuse
- ✅ **OpenAPI 3.0 specification** for API documentation

## Architecture

```
API Gateway (HTTP API)
    ↓
AWS Lambda (Python 3.12/3.13)
    ↓
RDS Proxy
    ↓
Amazon RDS (PostgreSQL)
```

## Project Structure

```
crud-lambda/
├── app/
│   ├── handlers/
│   │   └── http.py              # Lambda handler with routing
│   ├── domain/
│   │   └── models.py            # Pydantic models and exceptions
│   ├── services/
│   │   └── seguros.py           # Business logic layer
│   ├── data/
│   │   ├── db.py                # Database connection module
│   │   └── repo.py              # Repository (SQL queries)
│   ├── utils/
│   │   ├── pagination.py        # Pagination helpers
│   │   ├── responses.py         # Response builders
│   │   └── validation.py        # Request parsing and validation
│   └── powertools/
│       ├── logger.py            # Structured logging
│       ├── tracer.py            # X-Ray tracing
│       └── metrics.py           # CloudWatch metrics
├── tests/                       # Unit and integration tests
├── lambda_function.py           # Lambda entry point
├── requirements.txt             # Python dependencies
├── openapi.yaml                 # OpenAPI specification
├── .gitignore
└── README.md
```

## Environment Variables

The following environment variables must be configured in your Lambda function:

### Required

- `DB_HOST` - PostgreSQL host (RDS endpoint or RDS Proxy endpoint)
- `DB_PORT` - PostgreSQL port (default: `5432`)
- `DB_DATABASE` - Database name (e.g., `seguros`)
- `DB_USERNAME` - Database username
- `DB_PASSWORD` - Database password (use AWS Secrets Manager)

### Alternative

- `DB_CONNECTION` - Full PostgreSQL connection string (if provided, overrides individual params)

### Optional

- `POWERTOOLS_SERVICE_NAME` - Service name for logs/metrics (default: `seguros-api`)
- `LOG_LEVEL` - Log level (default: `INFO`)
- `POWERTOOLS_METRICS_NAMESPACE` - CloudWatch metrics namespace (default: `SegurosAPI`)

## API Endpoints

### 1. Search Asegurados by Name

```
GET /search-name?query=Juan&pageIndex=0&pageSize=25&sorting=[{"id":"primer_apellido","desc":true}]
```

Search across name fields with pagination, sorting, and filtering.

**Query Parameters:**
- `query` - Free-text search
- `pageIndex` - Page index (0-based)
- `pageSize` - Page size (max 100)
- `sorting` - JSON array: `[{"id":"column","desc":true}]`
- `columnFilters` - JSON array: `[{"id":"column","value":"value"}]`
- `cursor` - Cursor for cursor-based pagination

### 2. List All Asegurados

```
GET /get-asegurados?pageIndex=0&pageSize=25
```

List all asegurados with pagination, sorting, and filtering.

### 3. Get Dependientes for Asegurado

```
GET /get-dependientes/{id_asegurado}?pageIndex=0&pageSize=100
```

Get all dependientes for a specific asegurado.

### 4. Create Asegurado with Dependientes

```
POST /create-asegurado
Content-Type: application/json
Idempotency-Key: unique-key-123

{
  "asegurado": {
    "primer_nombre": "Juan",
    "primer_apellido": "Pérez",
    "numero_documento": "12345678"
  },
  "dependientes": [
    {
      "primer_nombre": "María",
      "primer_apellido": "Pérez",
      "parentesco": "Hija"
    }
  ]
}
```

Creates an asegurado with its dependientes in a single transaction.

### 5. Delete Asegurado

```
DELETE /delete/{id_asegurado}
```

Deletes an asegurado and any dependientes that are **exclusively** linked to it. Shared dependientes are preserved.

### 6. Update Asegurado

```
PUT /edit-asegurado/{id_asegurado}
Content-Type: application/json

{
  "telefono": "555-1234",
  "email": "juan@example.com"
}
```

Partial or full update of asegurado fields.

### 7. Update Dependiente

```
PUT /edit-dependiente/{id_dependiente}
Content-Type: application/json

{
  "telefono": "555-5678"
}
```

Partial or full update of dependiente fields.

## Response Format

### Success Response

```json
{
  "data": { ... },
  "meta": {
    "requestId": "abc-123"
  }
}
```

### Paginated Response

```json
{
  "data": [ ... ],
  "pageIndex": 0,
  "pageSize": 25,
  "totalCount": 150,
  "nextCursor": "2025-11-04T10:00:01Z,12345",
  "meta": {
    "requestId": "abc-123"
  }
}
```

### Error Response

```json
{
  "error": {
    "code": "ValidationError",
    "message": "Invalid request data",
    "details": { ... },
    "requestId": "abc-123"
  }
}
```

## Database Schema

### Tables

- `public.asegurados` - Insurance policyholders
- `public.dependientes` - Dependents
- `public.asegurado_dependiente` - Many-to-many junction table

The junction table has `ON DELETE CASCADE` configured, so deleting an asegurado automatically removes the junction records. The API also deletes orphaned dependientes (those exclusively linked to the deleted asegurado).

## Development

### Prerequisites

- Python 3.12 or 3.13
- PostgreSQL database
- AWS account (for deployment)

### Local Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set environment variables:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_DATABASE=seguros
export DB_USERNAME=postgres
export DB_PASSWORD=yourpassword
```

3. Run tests:

```bash
pytest tests/
```

### Deployment

#### Using AWS SAM

1. Create `template.yaml`:

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31

Globals:
  Function:
    Timeout: 30
    MemorySize: 512
    Runtime: python3.13
    Architectures:
      - arm64
    Tracing: Active
    Environment:
      Variables:
        POWERTOOLS_SERVICE_NAME: seguros-api
        LOG_LEVEL: INFO

Resources:
  SegurosAPI:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: .
      Handler: lambda_function.lambda_handler
      Environment:
        Variables:
          DB_HOST: !GetAtt RDSProxy.Endpoint
          DB_PORT: 5432
          DB_DATABASE: seguros
          DB_USERNAME: !Sub '{{resolve:secretsmanager:seguros-db-secret:SecretString:username}}'
          DB_PASSWORD: !Sub '{{resolve:secretsmanager:seguros-db-secret:SecretString:password}}'
      Events:
        ApiEvent:
          Type: HttpApi
          Properties:
            Path: /{proxy+}
            Method: ANY
```

2. Deploy:

```bash
sam build
sam deploy --guided
```

## TanStack Table Integration

This API is designed to work seamlessly with TanStack Table's server-side mode:

```typescript
const table = useReactTable({
  data,
  columns,
  manualPagination: true,
  manualSorting: true,
  manualFiltering: true,
  pageCount: Math.ceil(totalCount / pageSize),
  state: {
    pagination: { pageIndex, pageSize },
    sorting,
    columnFilters
  },
  onPaginationChange: setPagination,
  onSortingChange: setSorting,
  onColumnFiltersChange: setColumnFilters,
  getCoreRowModel: getCoreRowModel(),
})

// Fetch data when state changes
useEffect(() => {
  const params = new URLSearchParams({
    pageIndex: pagination.pageIndex.toString(),
    pageSize: pagination.pageSize.toString(),
    sorting: JSON.stringify(sorting),
    columnFilters: JSON.stringify(columnFilters)
  })
  
  fetch(`/get-asegurados?${params}`)
    .then(res => res.json())
    .then(data => {
      setData(data.data)
      setTotalCount(data.totalCount)
    })
}, [pagination, sorting, columnFilters])
```

## Performance & Best Practices

- **Connection Reuse**: Database connection is created once at module import and reused across Lambda invocations
- **RDS Proxy**: Use RDS Proxy to manage connection pooling
- **Parameterized Queries**: All SQL uses parameterized queries to prevent SQL injection
- **Column Whitelisting**: Only whitelisted columns can be sorted/filtered
- **Cursor Pagination**: For large datasets, use cursor-based pagination for better performance
- **Indexes**: Ensure indexes on `(created_at DESC, id DESC)` and filtered columns

## Observability

### Logs

Structured JSON logs with correlation IDs:

```json
{
  "level": "INFO",
  "service": "seguros-api",
  "message": "Processing request",
  "method": "GET",
  "path": "/get-asegurados",
  "requestId": "abc-123",
  "cold_start": false
}
```

### Metrics

CloudWatch EMF metrics:
- `AseguradoCreated`, `AseguradoUpdated`, `AseguradoDeleted`
- `DependientesCreated`, `DependientesRetrieved`
- `RequestLatency`, `ValidationErrors`, `InternalErrors`

### Tracing

X-Ray tracing for all operations including database calls.

## Security

- Use **AWS Secrets Manager** for database credentials
- Apply **least-privilege IAM roles** to Lambda
- Use **JWT or IAM authorizers** on API Gateway
- Enable **WAF** for public APIs
- Consider **private API** or **VPC links** for internal APIs

## License

MIT
