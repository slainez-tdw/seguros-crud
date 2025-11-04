Awesome—here’s a compact, “drop-in” set of instructions you can give to Copilot to scaffold a Python CRUD API on AWS Lambda. I split it into (1) architecture & guardrails, (2) coding patterns, (3) infra & security, (4) observability, (5) performance/cost, and (6) a ready prompt pack Copilot can follow. I cite AWS docs for each key point.

---

# 1) Architecture & guardrails (serverless CRUD)

* **Entry**: Amazon API Gateway (HTTP API or REST API) → **AWS Lambda (Python 3.13)** → **Data layer** (choose DynamoDB for fully serverless/NoSQL; RDS Aurora Serverless v2 if relational). Keep the Lambda handler thin; put business logic in separate modules so it’s unit-testable. ([docs.aws.amazon.com][1])
* **Security boundary**: Use **least-privilege IAM** for Lambda and API Gateway, prefer **JWT authorizers** / IAM auth, and consider **private** or **regional** endpoints behind WAF/CloudFront if public. ([docs.aws.amazon.com][2])
* **Data modeling**:

  * If **DynamoDB**: design for **access patterns** first; favor single-table designs, correct PK/SK, GSIs, and item sizes. Avoid ad-hoc scans. ([docs.aws.amazon.com][3])
  * If **RDS**: use RDS Proxy for connection pooling; initialize connections **outside** the handler and reuse across invocations. ([Amazon Web Services, Inc.][4])
* **Idempotency**: CRUD that might be retried (e.g., create) must be idempotent; use request tokens or natural keys. Powertools’ Idempotency utility can help. ([docs.aws.amazon.com][5])
* **Config**: App config comes via **environment variables** only—do not hardcode secrets; use **Secrets Manager/SSM**. ([docs.aws.amazon.com][5])

---

# 2) Python & Lambda coding patterns

* **Handler separation**: Only parse the API Gateway event and call pure functions/classes. Keep imports and DB clients **outside** `handler` to reuse the execution environment (warmer invocations). ([docs.aws.amazon.com][1])
* **Project layout** (example):

```
app/
  handlers/
    http.py             # API Gateway handler (routing)
  domain/
    models.py           # Pydantic models / dataclasses
    service.py          # Business logic
    errors.py
  data/
    repo_dynamo.py      # DynamoDB repo (or repo_rds.py)
  utils/
    responses.py        # JSON/error helpers
    validation.py
  powertools/
    logger.py
    tracer.py
    metrics.py
tests/
  unit/ ...
  integration/ ...
```

* **Dependencies**: Pin versions in `pyproject.toml` or `requirements.txt`. Exclude dev deps from deployment. Use **Lambda Layers** for large libs if needed. ([docs.aws.amazon.com][6])
* **Style & safety**: PEP8, type hints, Pydantic (or dataclasses + marshmallow) for validation; consistent error model with HTTP status mapping.
* **Testing**: `pytest` + `moto`/`localstack` for AWS stubs.
* **Observability helpers**: Use **AWS Lambda Powertools for Python** for structured logging, tracing, metrics, idempotency. ([docs.aws.amazon.com][7])

---

# 3) Infra, security & deployment

* **IAM**: One role per function (or per bounded context). Grant minimal actions (e.g., `dynamodb:GetItem/PutItem/UpdateItem` on a constrained ARN). Principle of least privilege for API Gateway and any VPC access. ([docs.aws.amazon.com][2])
* **Networking**: Put RDS in private subnets; if API must be private, use **Private REST API** or VPC links where appropriate. ([docs.aws.amazon.com][8])
* **IaC**: Use CDK / SAM / Terraform to declare API routes, integrations, tables, roles, alarms. Bake in log retention, encryption, and tags. (Serverless Lens encourages IaC and repeatable deployments.) ([docs.aws.amazon.com][9])
* **Authorizers**: Prefer JWT (Cognito or external IdP) or IAM SigV4 where fitting; avoid custom tokens without verification. ([docs.aws.amazon.com][2])

---

# 4) Observability (prod-ready)

* **Structured logs** (JSON), **correlation IDs**, and log sampling—Powertools makes this simple. Add business metrics (e.g., `ItemCreated`, `DBLatencyMs`) and traces on outbound calls. ([docs.aws.amazon.com][7])
* **Alarms**: CloudWatch alarms on 4XX/5XX, throttles, duration, errors; add canaries if critical.
* **Tracing**: Enable X-Ray (and Powertools Tracer). ([docs.aws.amazon.com][7])

---

# 5) Performance & cost

* **Cold starts**: Keep packages slim, avoid heavy global init; reuse clients across invokes; prefer ARM64 if libraries allow. **Initialize DB connections once and reuse**. ([Amazon Web Services, Inc.][4])
* **Latency & runtime**: Right-size memory (Lambda CPU scales with memory); use timeouts slightly above p99.
* **Cost-aware patterns**: Avoid busy-waiting/polling; push-driven async when possible. ([Amazon Web Services, Inc.][10])
* **DynamoDB**: Model for **Query**, not Scan; use **PK/SK** and sparse GSIs to target access paths. ([docs.aws.amazon.com][3])

---

# 6) “Copilot, build this” — instruction pack

> Paste the block below to your Copilot Agent. It tells it exactly how to scaffold and extend the API.

```
You are building a production-grade CRUD API on AWS Lambda (Python 3.13) fronted by Amazon API Gateway.

ARCHITECTURE
- API Gateway (HTTP API) -> Lambda (Python) -> DynamoDB (preferred) or RDS (Aurora Serverless v2 with RDS Proxy).
- Use least-privilege IAM roles. JWT/IAM auth. Support private/regional endpoints; WAF/CloudFront optional.

FOLDERS
- app/handlers/http.py: single Lambda handler that routes by method+path.
- app/domain/models.py: Pydantic models (Request/Response/Entity).
- app/domain/service.py: business logic (pure functions/classes).
- app/data/repo_dynamo.py (or repo_rds.py): persistence abstraction.
- app/utils/responses.py: helpers for JSON + error envelopes.
- app/utils/validation.py: input validation functions.
- app/powertools/{logger.py,tracer.py,metrics.py}: thin wrappers.
- tests/{unit,integration}/...

ROUTING (examples)
- POST   /items        -> create_item
- GET    /items/{id}   -> get_item
- PUT    /items/{id}   -> update_item
- DELETE /items/{id}   -> delete_item
- GET    /items        -> list_items?limit&nextToken

ERROR MODEL (JSON)
{ "error": { "code": "NotFound|ValidationError|Conflict|Unauthorized|Forbidden|Internal", "message": "human readable", "details": {...}, "requestId": "<from context>" } }

HANDLER RULES
- Keep handler thin: parse API Gateway event, route to service, map exceptions -> HTTP status.
- Initialize AWS clients/DB connections ONCE at module import to reuse across invocations.
- All responses: application/json, include CORS when enabled.

PYTHON RULES
- Pydantic models with type hints for all inputs/outputs.
- Use dataclasses or Pydantic BaseModel for entities; validate on boundaries only (handler).
- Log with structured JSON (Powertools Logger). Add correlation_id from headers if present.
- Add Powertools Tracer (X-Ray) and Metrics (EMF). Use dimensions: service, route, status.
- Implement idempotency for POST (use natural key or Idempotency-Key header + Powertools Idempotency).

DYNAMODB (if selected)
- Table: PK=ITEM#<id>, SK=ITEM#<id>. GSI1 for alternate lookups if needed.
- Conditional writes for create vs update to prevent overwrite (ConditionExpression with attribute_not_exists for create).
- Use consistent read only when necessary. Pagination via LastEvaluatedKey.

RDS (if selected)
- Use RDS Proxy; keep a single global connection pool. Transactions within a single invoke; commit/rollback safely.

SECURITY
- No secrets in env; load from AWS Secrets Manager/SSM at init (cache in memory).
- Validate all inputs; never trust path/query/body.
- Enforce auth (JWT/IAM). Add fine-grained authZ checks in service layer as needed.

OBSERVABILITY
- Logger fields: requestId, route, method, userId (if JWT), latencyMs, outcome.
- Metrics: ItemCreated, ItemRead, ItemUpdated, ItemDeleted, RepoLatencyMs (Timer).
- Tracing: annotate spans with table name, id, coldStart flag.

PERF & COST
- Keep package small; avoid heavy libs. Prefer ARM64 if allowed.
- Right-size memory; set timeout slightly > p99.
- Avoid scans; use targeted queries and indexes.

IAC EXPECTATIONS
- Provide CDK/SAM/Terraform templates that define: API routes, Lambda, Role, (DynamoDB or RDS+Proxy), log retention (30 days), X-Ray, alarms on 5XX/Errors/Duration/Throttles.
- Add CORS config (methods: GET,POST,PUT,DELETE,OPTIONS) when required.

DELIVERABLES
1) Minimal working scaffold with:
   - `http.py` handler that routes methods and normalizes responses.
   - `models.py` with ItemCreate, ItemUpdate, Item, ErrorResponse.
   - `service.py` implementing create/get/update/delete/list using a `Repository` interface.
   - `repo_dynamo.py` concrete DynamoDB repository.
   - Powertools logger/tracer/metrics wiring.
   - Unit tests for service and repository; a handler test per route.
2) Example OpenAPI (YAML) for the five routes with schemas matching `models.py`.
3) IaC snippet to deploy one stage (dev) with least-privilege role and table.
4) Makefile/NPM/Yarn or simple script to run tests and package artifact.

CODING SNIPPETS (GUIDE)

# app/handlers/http.py
from app.powertools.logger import logger
from app.powertools.tracer import tracer
from app.powertools.metrics import metrics
from app.domain import service, errors
from app.utils.responses import ok, created, bad_request, not_found, conflict, internal
from app.utils.validation import parse_event

@tracer.capture_lambda_handler
def handler(event, context):
    req = parse_event(event)  # method, path, params, body, headers
    try:
        if req.route == ("POST","/items"):
            item = service.create_item(req.body)
            return created(item)
        elif req.route == ("GET","/items/{id}"):
            item = service.get_item(req.path["id"])
            return ok(item)
        elif req.route == ("PUT","/items/{id}"):
            item = service.update_item(req.path["id"], req.body)
            return ok(item)
        elif req.route == ("DELETE","/items/{id}"):
            service.delete_item(req.path["id"])
            return ok({"deleted": True})
        elif req.route == ("GET","/items"):
            data = service.list_items(req.query)
            return ok(data)
        else:
            return bad_request("Unsupported route")
    except errors.ValidationError as e:
        return bad_request(str(e), e.details)
    except errors.Conflict as e:
        return conflict(str(e))
    except errors.NotFound:
        return not_found("Item not found")
    except Exception as e:
        logger.exception("Unhandled")
        return internal("Internal server error")

# app/domain/service.py (Dynamo example)
from app.data.repo_dynamo import Repo
from app.domain.models import ItemCreate, ItemUpdate
from app.domain import errors

repo = Repo()  # reuse across invokes

def create_item(payload: dict):
    data = ItemCreate(**payload)
    return repo.create(data)

def get_item(item_id: str):
    item = repo.get(item_id)
    if not item: raise errors.NotFound()
    return item

# ... update_item, delete_item, list_items similarly

# app/powertools/logger.py
from aws_lambda_powertools import Logger
logger = Logger(service="items-api")

# app/powertools/tracer.py
from aws_lambda_powertools import Tracer
tracer = Tracer(service="items-api")

# app/powertools/metrics.py
from aws_lambda_powertools.metrics import Metrics
metrics = Metrics(namespace="ItemsApi")

TESTING
- Write pytest for service logic (pure), then for repo with moto/localstack, and a handler test that simulates API Gateway events.

```

