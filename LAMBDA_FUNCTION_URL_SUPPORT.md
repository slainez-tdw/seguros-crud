# Lambda Function URL Support - Implementation Summary

## 🎯 Problem Solved

When using AWS Lambda Function URLs (instead of API Gateway), the Lambda function was failing with:
```
"Missing id_asegurado in path"
```

**Root Cause:** Lambda Function URLs provide the raw path as a string (`rawPath: "/get-dependientes/104"`), while API Gateway pre-parses path parameters (`pathParameters: {"id_asegurado": "104"}`).

## ✅ Solution Implemented

Added **regex-based path parameter extraction** that works with both Lambda Function URLs and API Gateway events.

## 📝 Files Modified

### 1. `app/handlers/http.py`
**Changes:**
- Added `import re` for regex pattern matching
- Added `ROUTE_PATTERNS` dictionary with regex patterns for all parameterized routes:
  ```python
  ROUTE_PATTERNS = {
      r'^/get-dependientes/(\d+)$': ('GET', '/get-dependientes/{id_asegurado}', ['id_asegurado']),
      r'^/delete/(\d+)$': ('DELETE', '/delete/{id_asegurado}', ['id_asegurado']),
      r'^/edit-asegurado/(\d+)$': ('PUT', '/edit-asegurado/{id_asegurado}', ['id_asegurado']),
      r'^/edit-dependiente/(\d+)$': ('PUT', '/edit-dependiente/{id_dependiente}', ['id_dependiente']),
  }
  ```
- Added `parse_path_parameters()` function to extract parameters using regex
- Updated routing logic to handle both raw paths and normalized paths

### 2. `app/utils/validation.py`
**Changes:**
- Updated `parse_api_gateway_event()` to detect Lambda Function URLs (no `pathParameters`)
- Added automatic extraction of path parameters from `rawPath` using regex patterns
- Maintains backward compatibility with API Gateway events

## 🧪 Testing

Created comprehensive test suite in `test_lambda_function_url.py`:

### Test Results
```
✅ parse_path_parameters function - 5/5 test cases passed
✅ Lambda Function URL event parsing - PASS
✅ API Gateway event compatibility - PASS
```

### Test Coverage
- ✅ `/get-dependientes/104` → extracts `id_asegurado: 104`
- ✅ `/delete/25` → extracts `id_asegurado: 25`
- ✅ `/edit-asegurado/99` → extracts `id_asegurado: 99`
- ✅ `/edit-dependiente/42` → extracts `id_dependiente: 42`
- ✅ `/search-name` → no extraction (no parameters)
- ✅ API Gateway events work unchanged

## 📦 Deployment Package

**Updated:** `lambda-package.zip`
- **Size:** 21.7 MB
- **Files:** 2,696
- **Verified:** ✅ Updated `http.py` and `validation.py` included

## 🔄 How It Works

### Lambda Function URL Event Flow

1. **Event received:**
   ```json
   {
     "rawPath": "/get-dependientes/104",
     "requestContext": {
       "http": {"method": "GET"}
     }
   }
   ```

2. **Path parsing in `validation.py`:**
   - Detects no `pathParameters` in event
   - Calls `parse_path_parameters("/get-dependientes/104")`
   - Regex matches pattern `r'^/get-dependientes/(\d+)$'`
   - Extracts: `{"id_asegurado": "104"}`
   - Normalizes path to: `"/get-dependientes/{id_asegurado}"`

3. **Routing in `http.py`:**
   ```python
   elif method == "GET" and (
       path.startswith("/get-dependientes/") or 
       path == "/get-dependientes/{id_asegurado}"
   ):
       return handle_get_dependientes(req, request_id, start_time)
   ```

4. **Handler receives:**
   ```python
   req = {
       "method": "GET",
       "path": "/get-dependientes/{id_asegurado}",
       "pathParameters": {"id_asegurado": "104"}
   }
   ```

### API Gateway Event Flow (Unchanged)

API Gateway events continue to work as before since they provide `pathParameters` directly.

## 🚀 Deployment Instructions

### Option 1: AWS Console

1. Go to AWS Lambda Console
2. Select your function
3. Upload `lambda-package.zip` (Code tab → Upload from → .zip file)
4. Deploy

### Option 2: AWS CLI

```bash
aws lambda update-function-code \
  --function-name seguros-crud-api \
  --zip-file fileb://lambda-package.zip
```

### Option 3: Terraform/IaC

Update your Lambda resource to use the new `lambda-package.zip`:

```hcl
resource "aws_lambda_function" "seguros_crud" {
  filename         = "lambda-package.zip"
  source_code_hash = filebase64sha256("lambda-package.zip")
  # ... other config
}
```

## 🧪 Testing After Deployment

### Test with Lambda Function URL

```bash
# Get dependientes for asegurado ID 104
curl https://your-function-id.lambda-url.us-east-1.on.aws/get-dependientes/104

# Delete asegurado ID 25
curl -X DELETE https://your-function-id.lambda-url.us-east-1.on.aws/delete/25

# Edit asegurado ID 99
curl -X PUT https://your-function-id.lambda-url.us-east-1.on.aws/edit-asegurado/99 \
  -H "Content-Type: application/json" \
  -d '{"nombres": "Updated Name"}'
```

### Test with Postman

Import the collection in `TEST_EXAMPLES.md` and update the base URL to your Lambda Function URL.

## 📊 Supported Endpoints

| Endpoint | Method | Path Parameters | Lambda Function URL Example |
|----------|--------|----------------|----------------------------|
| Get Dependientes | GET | `id_asegurado` | `/get-dependientes/104` |
| Delete Asegurado | DELETE | `id_asegurado` | `/delete/25` |
| Edit Asegurado | PUT | `id_asegurado` | `/edit-asegurado/99` |
| Edit Dependiente | PUT | `id_dependiente` | `/edit-dependiente/42` |
| Search Name | GET | None | `/search-name?query=John` |
| Get Asegurados | GET | None | `/get-asegurados` |
| Create Asegurado | POST | None | `/create-asegurado` |

## 🔍 Backward Compatibility

✅ **100% backward compatible** with existing API Gateway integrations.

The solution:
- Detects event type automatically
- Uses `pathParameters` if provided (API Gateway)
- Extracts parameters from `rawPath` if needed (Lambda Function URLs)
- Maintains the same handler interface

## 🎉 Benefits

1. **Works with both Lambda Function URLs and API Gateway** - No code changes needed
2. **Automatic path parameter extraction** - No manual parsing in handlers
3. **Type-safe** - Regex patterns ensure only numeric IDs are matched
4. **Maintainable** - Centralized route patterns in one place
5. **Tested** - Comprehensive test suite validates all scenarios

## 📚 References

- [AWS Lambda Function URLs](https://docs.aws.amazon.com/lambda/latest/dg/lambda-urls.html)
- [Lambda Function URL Event Format](https://docs.aws.amazon.com/lambda/latest/dg/urls-invocation.html#urls-request-payload)
- [API Gateway Event Format](https://docs.aws.amazon.com/lambda/latest/dg/services-apigateway.html)

---

**Last Updated:** January 12, 2025  
**Package Version:** lambda-package.zip (21.7 MB)  
**Status:** ✅ Ready for Production
