# Component architecture

The high-level pieces of the backend and how a request moves through them. Every
request passes through the recorder middleware first, then CORS, then a router.
Auth-test routes resolve a provider from the registry. Before the response goes
back, the middleware redacts the request and writes a record to the store.

```mermaid
flowchart TD
    client["API client<br/>(curl / Python / Node / mobile)"]

    subgraph app["FastAPI application (services/api)"]
        direction TB
        mw["RequestRecorderMiddleware<br/>(request id, timing, redaction, record)"]
        cors["CORSMiddleware"]

        subgraph routers["Routers"]
            direction TB
            health["health<br/>/health/live, /health/ready"]
            public["public<br/>/api/v1/public"]
            autht["auth_test<br/>/api/v1/auth/{basic,bearer,apikey,custom-header}"]
            inspect["inspect<br/>/api/v1/inspect"]
            admin["admin_requests<br/>/admin/api/v1/*"]
        end

        registry["Provider registry<br/>dict[auth_type, AuthProvider]"]
        providers["Providers<br/>Basic · Bearer · ApiKey · CustomHeader"]
        security["core.security<br/>constant_time_equals, new_request_id"]
        redaction["core.redaction<br/>redact_mapping"]
        store[("RequestStore<br/>in-memory ring buffer<br/>or SQL (SQLite/PostgreSQL)")]
        settings["core.config.Settings"]
    end

    client -->|HTTP request| mw --> cors --> routers

    autht -->|resolve by auth_type| registry --> providers
    providers --> security
    settings -.configures.-> providers
    settings -.configures.-> store

    mw -->|redact before write| redaction
    mw -->|store.add event| store
    admin -->|list / get / stats / clear| store

    cors -->|JSON response + X-Request-ID| client
```

## Key points

- **Single entry middleware.** `RequestRecorderMiddleware` owns the request id,
  timing, redaction, and recording, so routes stay focused on their job.
- **Providers are modular.** A route looks up a provider by `auth_type` in the
  registry; adding a scheme does not touch the recorder or the store.
- **Redaction happens before any write.** The store only ever receives redacted
  data.
- **Storage is swappable.** The admin routes depend on the `RequestStore`
  interface, not a concrete backend. It is an in-memory ring buffer by default,
  or SQLite/PostgreSQL when `CHOKHIX_DATABASE_URL` is set.
