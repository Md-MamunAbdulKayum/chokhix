# Data model

What Chokhix records for each request today, and where persistence is going.

## Recorded today (in memory)

Each handled request becomes one `RequestEvent` in the bounded
`InMemoryRequestStore`. Only redacted data is stored; raw credential values
never reach it.

```mermaid
classDiagram
    class RequestEvent {
        +request_id str
        +created_at datetime
        +method str
        +path str
        +query_params_redacted dict
        +headers_redacted dict
        +source_ip str|None
        +user_agent str|None
        +auth_type str|None
        +auth_present bool|None
        +auth_valid bool|None
        +auth_error_code str|None
        +response_status int
        +duration_ms float
        +request_bytes int
        +response_bytes int
    }
```

The admin API returns these wrapped in a `RequestEventPage`
(`items`, `total`, `limit`, `offset`) and aggregates them into a
`StatsResponse` (`total_requests`, `successful_auth`, `failed_auth`,
`auth_success_rate`).

## Planned persistence (next milestone)

The store interface (`add` / `list` / `get` / `clear` / `stats`) is designed to
be backed by SQLite (default) or PostgreSQL via SQLAlchemy, with Alembic
migrations. The first table mirrors `RequestEvent`, with related configuration
tables added as the configuration and scenarios features land.

```mermaid
erDiagram
    REQUEST_EVENTS {
        string request_id PK
        datetime created_at
        string method
        string path
        json query_params_redacted
        json headers_redacted
        string source_ip
        string user_agent
        string auth_type
        bool auth_present
        bool auth_valid
        string auth_error_code
        int response_status
        float duration_ms
    }
    AUTH_CONFIGS {
        int id PK
        string name
        string auth_type
        bool enabled
        json config_json
    }
    ENDPOINT_CONFIGS {
        int id PK
        string path
        string method
        int auth_config_id FK
        int success_status
    }
    AUTH_CONFIGS ||--o{ ENDPOINT_CONFIGS : "applies to"
```

> The ER diagram is a target for the persistence milestone, not the current
> in-memory implementation. When the SQL backend lands, update this file and
> `ADR-004` together.
