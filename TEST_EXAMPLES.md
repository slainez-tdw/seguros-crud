# Test Events for Seguros CRUD API

This document contains test events for all endpoints. Use these in AWS Lambda Console Test tab or save as JSON files.

## ✨ Lambda Function URL Support

**NEW:** This Lambda function now supports both API Gateway and Lambda Function URLs! 

When using Lambda Function URLs, path parameters (like `/get-dependientes/104`) are automatically extracted using regex patterns. No configuration needed!

**Example Lambda Function URL:**
```
https://your-function-id.lambda-url.us-east-1.on.aws/get-dependientes/104
```

The handler will automatically:
- Extract `id_asegurado=104` from the path
- Normalize the path to `/get-dependientes/{id_asegurado}`
- Route to the correct handler

---

## 1️⃣ GET /get-asegurados (List All)

### Basic Request (Default Pagination)
**Event Name:** `test-get-asegurados-basic`
```json
{
  "version": "2.0",
  "routeKey": "GET /get-asegurados",
  "rawPath": "/get-asegurados",
  "rawQueryString"w: "",
  "headers": {
    "accept": "application/json",
    "content-type": "application/json"
  },
  "queryStringParameters": null,
  "requestContext": {
    "http": {
      "method": "GET",
      "path": "/get-asegurados"
    },
    "requestId": "test-req-001"
  },
  "isBase64Encoded": false
}
```

### With Pagination
**Event Name:** `test-get-asegurados-pagination`
```json
{
  "version": "2.0",
  "routeKey": "GET /get-asegurados",
  "rawPath": "/get-asegurados",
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
      "path": "/get-asegurados"
    },
    "requestId": "test-req-002"
  },
  "isBase64Encoded": false
}
```

### With Sorting (Last Name DESC)
**Event Name:** `test-get-asegurados-sorting`
```json
{
  "version": "2.0",
  "routeKey": "GET /get-asegurados",
  "rawPath": "/get-asegurados",
  "rawQueryString": "pageSize=10&sorting=%5B%7B%22id%22%3A%22primer_apellido%22%2C%22desc%22%3Atrue%7D%5D",
  "headers": {
    "accept": "application/json"
  },
  "queryStringParameters": {
    "pageSize": "10",
    "sorting": "[{\"id\":\"primer_apellido\",\"desc\":true}]"
  },
  "requestContext": {
    "http": {
      "method": "GET",
      "path": "/get-asegurados"
    },
    "requestId": "test-req-003"
  },
  "isBase64Encoded": false
}
```

### With Column Filters (Only Females)
**Event Name:** `test-get-asegurados-filter`
```json
{
  "version": "2.0",
  "routeKey": "GET /get-asegurados",
  "rawPath": "/get-asegurados",
  "rawQueryString": "pageSize=10&columnFilters=%5B%7B%22id%22%3A%22sexo%22%2C%22value%22%3A%22F%22%7D%5D",
  "headers": {
    "accept": "application/json"
  },
  "queryStringParameters": {
    "pageSize": "10",
    "columnFilters": "[{\"id\":\"sexo\",\"value\":\"F\"}]"
  },
  "requestContext": {
    "http": {
      "method": "GET",
      "path": "/get-asegurados"
    },
    "requestId": "test-req-004"
  },
  "isBase64Encoded": false
}
```

---

## 2️⃣ GET /search-name (Search by Name)

### Basic Search
**Event Name:** `test-search-name-basic`
```json
{
  "version": "2.0",
  "routeKey": "GET /search-name",
  "rawPath": "/search-name",
  "rawQueryString": "query=Garcia",
  "headers": {
    "accept": "application/json"
  },
  "queryStringParameters": {
    "query": "Garcia"
  },
  "requestContext": {
    "http": {
      "method": "GET",
      "path": "/search-name"
    },
    "requestId": "test-req-005"
  },
  "isBase64Encoded": false
}
```

### Search with Pagination and Sorting
**Event Name:** `test-search-name-advanced`
```json
{
  "version": "2.0",
  "routeKey": "GET /search-name",
  "rawPath": "/search-name",
  "rawQueryString": "query=Maria&pageIndex=0&pageSize=10&sorting=%5B%7B%22id%22%3A%22primer_nombre%22%2C%22desc%22%3Afalse%7D%5D",
  "headers": {
    "accept": "application/json"
  },
  "queryStringParameters": {
    "query": "Maria",
    "pageIndex": "0",
    "pageSize": "10",
    "sorting": "[{\"id\":\"primer_nombre\",\"desc\":false}]"
  },
  "requestContext": {
    "http": {
      "method": "GET",
      "path": "/search-name"
    },
    "requestId": "test-req-006"
  },
  "isBase64Encoded": false
}
```

---

## 3️⃣ GET /get-dependientes/{id} (Get Dependents)

**Event Name:** `test-get-dependientes`
```json
{
  "version": "2.0",
  "routeKey": "GET /get-dependientes/{id_asegurado}",
  "rawPath": "/get-dependientes/1",
  "rawQueryString": "",
  "headers": {
    "accept": "application/json"
  },
  "pathParameters": {
    "id_asegurado": "1"
  },
  "queryStringParameters": null,
  "requestContext": {
    "http": {
      "method": "GET",
      "path": "/get-dependientes/1"
    },
    "requestId": "test-req-007"
  },
  "isBase64Encoded": false
}
```

**Note:** Replace `"id_asegurado": "1"` with an actual ID from your database.

---

## 4️⃣ POST /create-asegurado (Create New)

### Create Asegurado with Dependents
**Event Name:** `test-create-asegurado`
```json
{
  "version": "2.0",
  "routeKey": "POST /create-asegurado",
  "rawPath": "/create-asegurado",
  "rawQueryString": "",
  "headers": {
    "accept": "application/json",
    "content-type": "application/json"
  },
  "body": "{\"asegurado\":{\"primer_nombre\":\"Juan\",\"segundo_nombre\":\"Carlos\",\"primer_apellido\":\"Perez\",\"segundo_apellido\":\"Garcia\",\"sexo\":\"M\",\"fecha_nacimiento\":\"1985-03-15\",\"tipo_documento\":\"DPI\",\"numero_documento\":\"1234567890101\",\"estado_civil\":\"CASADO\",\"telefono\":\"555-1234\",\"email\":\"juan.perez@example.com\",\"direccion\":\"Calle Principal #123\",\"ciudad\":\"Guatemala\",\"pais\":\"Guatemala\",\"ocupacion\":\"Ingeniero\",\"numero_poliza\":\"POL-2025-001\",\"estado_poliza\":\"ACTIVA\"},\"dependientes\":[{\"primer_nombre\":\"Maria\",\"segundo_nombre\":\"Elena\",\"primer_apellido\":\"Perez\",\"segundo_apellido\":\"Lopez\",\"sexo\":\"F\",\"fecha_nacimiento\":\"2010-06-20\",\"parentesco\":\"HIJA\",\"tipo_documento\":\"PASAPORTE\",\"numero_documento\":\"PASS123456\"},{\"primer_nombre\":\"Pedro\",\"primer_apellido\":\"Perez\",\"segundo_apellido\":\"Lopez\",\"sexo\":\"M\",\"fecha_nacimiento\":\"2015-09-10\",\"parentesco\":\"HIJO\"}]}",
  "requestContext": {
    "http": {
      "method": "POST",
      "path": "/create-asegurado"
    },
    "requestId": "test-req-008"
  },
  "isBase64Encoded": false
}
```

### Create Asegurado Only (No Dependents)
**Event Name:** `test-create-asegurado-only`
```json
{
  "version": "2.0",
  "routeKey": "POST /create-asegurado",
  "rawPath": "/create-asegurado",
  "rawQueryString": "",
  "headers": {
    "accept": "application/json",
    "content-type": "application/json"
  },
  "body": "{\"asegurado\":{\"primer_nombre\":\"Ana\",\"primer_apellido\":\"Martinez\",\"sexo\":\"F\",\"fecha_nacimiento\":\"1990-07-22\",\"tipo_documento\":\"DPI\",\"numero_documento\":\"9876543210101\",\"telefono\":\"555-9999\",\"email\":\"ana.martinez@example.com\",\"estado_poliza\":\"ACTIVA\"},\"dependientes\":[]}",
  "requestContext": {
    "http": {
      "method": "POST",
      "path": "/create-asegurado"
    },
    "requestId": "test-req-009"
  },
  "isBase64Encoded": false
}
```

---

## 5️⃣ PUT /edit-asegurado/{id} (Update Asegurado)

**Event Name:** `test-update-asegurado`
```json
{
  "version": "2.0",
  "routeKey": "PUT /edit-asegurado/{id_asegurado}",
  "rawPath": "/edit-asegurado/1",
  "rawQueryString": "",
  "headers": {
    "accept": "application/json",
    "content-type": "application/json"
  },
  "pathParameters": {
    "id_asegurado": "1"
  },
  "body": "{\"telefono\":\"555-8888\",\"email\":\"juan.updated@example.com\",\"direccion\":\"Nueva Direccion #456\",\"estado_poliza\":\"SUSPENDIDA\"}",
  "requestContext": {
    "http": {
      "method": "PUT",
      "path": "/edit-asegurado/1"
    },
    "requestId": "test-req-010"
  },
  "isBase64Encoded": false
}
```

**Note:** Replace `"id_asegurado": "1"` with an actual ID.

---

## 6️⃣ PUT /edit-dependiente/{id} (Update Dependiente)

**Event Name:** `test-update-dependiente`
```json
{
  "version": "2.0",
  "routeKey": "PUT /edit-dependiente/{id_dependiente}",
  "rawPath": "/edit-dependiente/1",
  "rawQueryString": "",
  "headers": {
    "accept": "application/json",
    "content-type": "application/json"
  },
  "pathParameters": {
    "id_dependiente": "1"
  },
  "body": "{\"telefono\":\"555-7777\",\"email\":\"maria.perez@example.com\",\"direccion\":\"Direccion Dependiente #789\"}",
  "requestContext": {
    "http": {
      "method": "PUT",
      "path": "/edit-dependiente/1"
    },
    "requestId": "test-req-011"
  },
  "isBase64Encoded": false
}
```

**Note:** Replace `"id_dependiente": "1"` with an actual ID.

---

## 7️⃣ DELETE /delete/{id} (Delete Asegurado)

**Event Name:** `test-delete-asegurado`
```json
{
  "version": "2.0",
  "routeKey": "DELETE /delete/{id_asegurado}",
  "rawPath": "/delete/999",
  "rawQueryString": "",
  "headers": {
    "accept": "application/json"
  },
  "pathParameters": {
    "id_asegurado": "999"
  },
  "requestContext": {
    "http": {
      "method": "DELETE",
      "path": "/delete/999"
    },
    "requestId": "test-req-012"
  },
  "isBase64Encoded": false
}
```

**Note:** Replace `"id_asegurado": "999"` with an actual ID you want to delete.

---

## 📝 How to Use in AWS Lambda Console

1. Go to AWS Lambda Console
2. Select your function
3. Click **Test** tab
4. Click **Create new event** or **Edit saved test event**
5. Copy and paste one of the JSON events above
6. Give it a name (use the **Event Name** suggested)
7. Click **Save**
8. Click **Test** button

---

## 📮 Postman Collection

### Setup Postman Environment

1. Create new Environment in Postman
2. Add variable:
   - **Variable:** `base_url`
   - **Initial Value:** `https://YOUR-API-ID.execute-api.REGION.amazonaws.com`
   - **Current Value:** `https://YOUR-API-ID.execute-api.REGION.amazonaws.com`

### Postman Requests

---

### 1. GET List All Asegurados

```
Method: GET
URL: {{base_url}}/get-asegurados
```

**Query Params (optional):**
- `pageIndex`: 0
- `pageSize`: 25

---

### 2. GET List with Sorting

```
Method: GET
URL: {{base_url}}/get-asegurados
```

**Query Params:**
- `pageSize`: 10
- `sorting`: [{"id":"primer_apellido","desc":true}]

---

### 3. GET List with Filters

```
Method: GET
URL: {{base_url}}/get-asegurados
```

**Query Params:**
- `pageSize`: 10
- `columnFilters`: [{"id":"sexo","value":"F"}]

---

### 4. GET Search by Name

```
Method: GET
URL: {{base_url}}/search-name
```

**Query Params:**
- `query`: Garcia
- `pageIndex`: 0
- `pageSize`: 10

---

### 5. GET Dependientes by Asegurado ID

```
Method: GET
URL: {{base_url}}/get-dependientes/1
```

Replace `1` with actual asegurado ID.

---

### 6. POST Create Asegurado

```
Method: POST
URL: {{base_url}}/create-asegurado
Headers:
  Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "asegurado": {
    "primer_nombre": "Juan",
    "segundo_nombre": "Carlos",
    "primer_apellido": "Perez",
    "segundo_apellido": "Garcia",
    "sexo": "M",
    "fecha_nacimiento": "1985-03-15",
    "tipo_documento": "DPI",
    "numero_documento": "1234567890101",
    "estado_civil": "CASADO",
    "telefono": "555-1234",
    "email": "juan.perez@example.com",
    "direccion": "Calle Principal #123",
    "ciudad": "Guatemala",
    "pais": "Guatemala",
    "ocupacion": "Ingeniero",
    "numero_poliza": "POL-2025-001",
    "estado_poliza": "ACTIVA"
  },
  "dependientes": [
    {
      "primer_nombre": "Maria",
      "segundo_nombre": "Elena",
      "primer_apellido": "Perez",
      "segundo_apellido": "Lopez",
      "sexo": "F",
      "fecha_nacimiento": "2010-06-20",
      "parentesco": "HIJA",
      "tipo_documento": "PASAPORTE",
      "numero_documento": "PASS123456"
    },
    {
      "primer_nombre": "Pedro",
      "primer_apellido": "Perez",
      "segundo_apellido": "Lopez",
      "sexo": "M",
      "fecha_nacimiento": "2015-09-10",
      "parentesco": "HIJO"
    }
  ]
}
```

---

### 7. PUT Update Asegurado

```
Method: PUT
URL: {{base_url}}/edit-asegurado/1
Headers:
  Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "telefono": "555-8888",
  "email": "juan.updated@example.com",
  "direccion": "Nueva Direccion #456",
  "estado_poliza": "SUSPENDIDA"
}
```

Replace `1` in URL with actual asegurado ID.

---

### 8. PUT Update Dependiente

```
Method: PUT
URL: {{base_url}}/edit-dependiente/1
Headers:
  Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "telefono": "555-7777",
  "email": "maria.perez@example.com",
  "direccion": "Direccion Dependiente #789"
}
```

Replace `1` in URL with actual dependiente ID.

---

### 9. DELETE Asegurado

```
Method: DELETE
URL: {{base_url}}/delete/999
```

Replace `999` with actual asegurado ID to delete.

---

## 🧪 Postman Tests (Auto-extract IDs)

Add this to the **Tests** tab in Postman for POST create-asegurado:

```javascript
// Parse response
const response = pm.response.json();

// Save asegurado ID for subsequent requests
if (response.data && response.data.id) {
    pm.collectionVariables.set("asegurado_id", response.data.id);
    console.log("Saved asegurado_id:", response.data.id);
}

// Save first dependiente ID if exists
if (response.data && response.data.dependientes && response.data.dependientes.length > 0) {
    pm.collectionVariables.set("dependiente_id", response.data.dependientes[0].id);
    console.log("Saved dependiente_id:", response.data.dependientes[0].id);
}

// Test status code
pm.test("Status is 201", () => {
    pm.response.to.have.status(201);
});

// Test response structure
pm.test("Response has data", () => {
    pm.expect(response).to.have.property("data");
});
```

Then use `{{asegurado_id}}` and `{{dependiente_id}}` in subsequent requests!

---

## 📊 Expected Response Formats

### Success Response (List/Get)
```json
{
  "data": [
    {
      "id": 1,
      "primer_nombre": "Juan",
      "primer_apellido": "Perez",
      "created_at": "2025-11-04T10:30:00Z"
    }
  ],
  "pageIndex": 0,
  "pageSize": 25,
  "totalCount": 150,
  "meta": {
    "requestId": "abc-123"
  }
}
```

### Success Response (Create/Update)
```json
{
  "data": {
    "id": 1,
    "primer_nombre": "Juan",
    "created_at": "2025-11-04T10:30:00Z"
  },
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
    "message": "Invalid input",
    "details": {},
    "requestId": "abc-123"
  }
}
```

---

## 🚀 Quick Test Sequence

1. **List all asegurados** → `GET /get-asegurados`
2. **Search by name** → `GET /search-name?query=Garcia`
3. **Create new** → `POST /create-asegurado` (save returned ID)
4. **Get dependientes** → `GET /get-dependientes/{saved_id}`
5. **Update asegurado** → `PUT /edit-asegurado/{saved_id}`
6. **Update dependiente** → `PUT /edit-dependiente/{saved_dep_id}`
7. **Delete** → `DELETE /delete/{saved_id}`

---

## 💡 Tips

- **Save IDs**: After creating, save the returned IDs for update/delete operations
- **Check totals**: Use `totalCount` in responses to verify filters work
- **Test pagination**: Try different `pageIndex` and `pageSize` values
- **Test sorting**: Use different columns and `desc` values
- **Test filters**: Combine multiple filters with different columns
- **Error testing**: Try invalid IDs (999999) to test error responses

---

## 🔐 Authentication (If Enabled)

If using JWT or IAM authentication, add to Postman headers:

```
Authorization: Bearer YOUR_JWT_TOKEN
```

Or configure AWS Signature (AWS Auth type) in Postman.
