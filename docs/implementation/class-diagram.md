# Class diagram

The main types in `services/api` and how they relate. Grouped into four areas:
the auth contract and providers, configuration, request recording, and the
response schemas.

```mermaid
classDiagram
    direction LR

    class AuthProvider {
        <<Protocol>>
        +auth_type str
        +authenticate(request) AuthResult
    }

    class AuthResult {
        +auth_type str
        +authenticated bool
        +present bool
        +error_code str|None
        +error_message str|None
        +principal str|None
        +scopes list|None
        +challenge str|None
    }

    class BasicAuthProvider {
        +auth_type str
        +authenticate(request) AuthResult
    }
    class BearerAuthProvider {
        +auth_type str
        +authenticate(request) AuthResult
    }
    class ApiKeyAuthProvider {
        +auth_type str
        +authenticate(request) AuthResult
    }
    class CustomHeaderAuthProvider {
        +auth_type str
        +authenticate(request) AuthResult
    }

    class Settings {
        +basic_username str
        +basic_password str
        +bearer_token str
        +api_key str
        +api_key_header str
        +custom_header_name str
        +custom_header_value str
        +max_recorded_events int
        +max_request_body_bytes int
    }

    class InMemoryRequestStore {
        -deque _events
        -Lock _lock
        +add(event) None
        +list(limit, offset) RequestEventPage
        +get(request_id) RequestEvent|None
        +clear() int
        +stats() StatsResponse
    }

    class RequestRecorderMiddleware {
        -InMemoryRequestStore _store
        +dispatch(request, call_next) Response
        -_record(request, response, id, ms) None
    }

    class RequestEvent {
        +request_id str
        +created_at datetime
        +method str
        +path str
        +query_params_redacted dict
        +headers_redacted dict
        +auth_type str|None
        +auth_present bool|None
        +auth_valid bool|None
        +response_status int
        +duration_ms float
    }

    class AuthResponse {
        +success bool
        +authenticated bool
        +auth_type str
        +request_id str
        +error ErrorDetail|None
    }
    class ErrorDetail {
        +code str
        +message str
    }

    AuthProvider <|.. BasicAuthProvider
    AuthProvider <|.. BearerAuthProvider
    AuthProvider <|.. ApiKeyAuthProvider
    AuthProvider <|.. CustomHeaderAuthProvider
    AuthProvider ..> AuthResult : returns

    BasicAuthProvider ..> Settings : reads
    BearerAuthProvider ..> Settings : reads
    ApiKeyAuthProvider ..> Settings : reads
    CustomHeaderAuthProvider ..> Settings : reads

    RequestRecorderMiddleware --> InMemoryRequestStore : uses
    RequestRecorderMiddleware ..> RequestEvent : builds
    InMemoryRequestStore o-- RequestEvent : stores
    AuthResponse *-- ErrorDetail : on failure
```

## Notes

- `AuthProvider` is a `typing.Protocol`; the four providers conform to it by
  shape (they do not subclass it). Each sets a fixed `auth_type`: `basic`,
  `bearer`, `apikey`, and `custom-header`. A registry maps `auth_type` to an
  instance.
- `Settings` (pydantic-settings) configures the providers and the store size;
  values come from `CHOKHIX_*` environment variables or a local `.env`.
- `RequestEvent`, `AuthResponse`, `ErrorDetail`, and the other schemas are
  Pydantic models (see `app/schemas/responses.py`); only a subset of fields is
  shown here for readability.
