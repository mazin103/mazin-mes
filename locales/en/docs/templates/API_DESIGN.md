# API Design

| Field | Value |
|---|---|
| Name / Version / Status / Owner | TODO |
| Contract (OpenAPI/GraphQL/AsyncAPI) | File path |

## 1. Consumers & Use Cases
## 2. Principles
> Resources & actions, naming conventions, versioning (`/v1` or header), backward compatibility, stability.
## 3. Authentication & Authorization (Scopes per Operation)
## 4. Endpoints
| Method | Path | Description | Auth/Scope | Idempotent | Rate Limit |
|---|---|---|---|---|---|
## 5. Error Format (RFC 9457)
```json
{"type":"https://example.com/problems/validation","title":"Validation failed","status":422,"detail":"...","instance":"/orders/123"}
```
## 6. Pagination, Filtering & Sorting
## 7. Idempotency-Key & Concurrency (ETag/If-Match)
## 8. Limits (Rate Limits, Payload Sizes, Timeouts) & Deprecation/Sunset Policy
## 9. Security (CORS, Input Validation, Over-Exposure Prevention)
## 10. Testing (Contract Tests), Documentation & Examples
