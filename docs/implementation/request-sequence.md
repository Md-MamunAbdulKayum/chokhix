# Request sequence

Step by step for a single authentication-test request (for example
`GET /api/v1/auth/bearer`). The middleware wraps the whole exchange: it tags the
request, lets the route run, then redacts and records on the way out.

```mermaid
sequenceDiagram
    autonumber
    participant C as API client
    participant MW as RecorderMiddleware
    participant RT as Auth route
    participant PR as AuthProvider
    participant RD as redact_mapping
    participant ST as InMemoryRequestStore

    C->>MW: HTTP request (e.g. Authorization Bearer ...)
    MW->>MW: new_request_id(), set request.state, start timer
    MW->>RT: call_next(request)

    RT->>PR: authenticate(request)
    Note right of PR: constant-time compare,<br/>no secret logging
    PR-->>RT: AuthResult (authenticated, present, error_code, ...)

    RT->>RT: set request.state.auth_* (type, present, valid, error)
    alt authenticated
        RT-->>MW: 200 AuthResponse(success=true, principal)
    else not authenticated
        RT-->>MW: 401 AuthResponse(error) + WWW-Authenticate
    end

    MW->>MW: compute duration_ms, add X-Request-ID header
    MW->>RD: redact headers + query params
    RD-->>MW: redacted copies
    MW->>ST: store.add(RequestEvent)  (redacted only)
    MW-->>C: response + X-Request-ID
```

## Notes

- The **request id** is generated in the middleware and reused by the route (via
  `request.state`) and the stored event, so one id ties the response header, the
  log, and the history record together.
- The route records the **auth outcome** on `request.state`; the middleware
  reads it when building the `RequestEvent`. Secret values are never placed on
  `request.state`.
- Recording is wrapped in a guard: if it fails, the client still gets its
  response. Recording never breaks a request.
