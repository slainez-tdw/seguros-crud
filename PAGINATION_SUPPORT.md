# GET /get-dependientes/{id} - Pagination Support

## ✅ Confirmation

The `/get-dependientes/{id}` endpoint **already supports pagination**!

## 📝 How to Use

### Basic Request (No Pagination)
```bash
curl https://your-lambda-url/get-dependientes/104
```
**Default behavior:** Returns first 25 dependientes

### With Pagination Parameters
```bash
# Get first page (10 items per page)
curl "https://your-lambda-url/get-dependientes/104?pageIndex=0&pageSize=10"

# Get second page
curl "https://your-lambda-url/get-dependientes/104?pageIndex=1&pageSize=10"

# Get 50 items per page
curl "https://your-lambda-url/get-dependientes/104?pageIndex=0&pageSize=50"
```

## 📊 Response Format

```json
{
  "data": [
    {
      "id": 1,
      "primer_nombre": "Maria",
      "segundo_nombre": "Elena",
      "primer_apellido": "Perez",
      "segundo_apellido": "Lopez",
      "fecha_nacimiento": "2010-06-20",
      "sexo": "F",
      "tipo_documento": "DNI",
      "numero_documento": "12345678",
      "created_at": "2025-01-01T10:00:00Z",
      "updated_at": "2025-01-01T10:00:00Z"
    }
  ],
  "pageIndex": 0,
  "pageSize": 10,
  "totalCount": 45,
  "requestId": "abc-123-def"
}
```

## 🔧 Implementation Details

### Query Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pageIndex` | integer | `0` | Zero-based page number |
| `pageSize` | integer | `25` | Number of items per page |

### Code Flow

1. **Handler** (`app/handlers/http.py`):
   ```python
   def handle_get_dependientes(req: Dict, request_id: str, start_time: float) -> Dict:
       params = parse_pagination_params(req["queryStringParameters"])
       
       result = service.get_dependientes_by_asegurado(
           asegurado_id=asegurado_id,
           page_index=params.pageIndex,
           page_size=params.pageSize
       )
   ```

2. **Service** (`app/services/seguros.py`):
   ```python
   def get_dependientes_by_asegurado(
       self,
       asegurado_id: int,
       page_index: int = 0,
       page_size: int = 100
   ) -> Dict[str, Any]:
       rows, total_count = self.repo.get_dependientes_by_asegurado(
           asegurado_id=asegurado_id,
           page_index=page_index,
           page_size=page_size
       )
   ```

3. **Repository** (`app/data/repo.py`):
   ```python
   def get_dependientes_by_asegurado(
       self,
       asegurado_id: int,
       page_index: int = 0,
       page_size: int = 100
   ) -> Tuple[List[Dict], int]:
       # Count total
       count_sql = "SELECT COUNT(*) FROM dependientes d JOIN ..."
       
       # Get paginated data
       data_sql = "SELECT d.* FROM dependientes d JOIN ... LIMIT %s OFFSET %s"
       offset = page_index * page_size
   ```

## 🧪 Test Examples

### Test Event for Lambda Console

```json
{
  "version": "2.0",
  "routeKey": "$default",
  "rawPath": "/get-dependientes/104",
  "rawQueryString": "pageIndex=0&pageSize=10",
  "headers": {
    "accept": "application/json"
  },
  "queryStringParameters": {
    "pageIndex": "0",
    "pageSize": "10"
  },
  "requestContext": {
    "http": {
      "method": "GET",
      "path": "/get-dependientes/104"
    },
    "requestId": "test-123"
  },
  "isBase64Encoded": false
}
```

### cURL Examples

```bash
# Default pagination (page 0, 25 items)
curl https://your-lambda-url/get-dependientes/104

# Custom page size
curl "https://your-lambda-url/get-dependientes/104?pageSize=5"

# Specific page
curl "https://your-lambda-url/get-dependientes/104?pageIndex=2&pageSize=10"

# Large page (max 100)
curl "https://your-lambda-url/get-dependientes/104?pageSize=100"
```

## 📦 What's Included in the Package

The updated `lambda-package.zip` includes:

✅ Lambda Function URL support (regex-based path parameter extraction)  
✅ Pagination support for `/get-dependientes/{id}` (already implemented)  
✅ All dependencies installed  
✅ Size: 21.7 MB  

## 🚀 Deploy Now

```bash
aws lambda update-function-code \
  --function-name seguros-crud-api \
  --zip-file fileb://lambda-package.zip
```

After deployment, test with:
```bash
curl "https://your-lambda-url/get-dependientes/104?pageIndex=0&pageSize=10"
```

---

**Status:** ✅ Ready to deploy  
**Package:** lambda-package.zip (21.7 MB)  
**Features:** Lambda Function URL support + Pagination
