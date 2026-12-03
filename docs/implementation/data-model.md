# Data model

What Chokhix records for each request, and how it is stored.

## Recorded for each request

Each handled request becomes one `RequestEvent`. Only redacted data is stored;
raw credential values never reach the store. The same shape is used by both
backends: the in-memory ring buffer (default) and the SQL `request_events`
table (when `CHOKHIX_DATABASE_URL` is set).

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

## Persistence

The store interface (`add` / `list` / `get` / `clear` / `stats`) is backed by
SQLite (default when a URL is set) or PostgreSQL via SQLAlchemy, with Alembic
migrations. The `request_events` table (below) is implemented today and mirrors
`RequestEvent`. The `auth_configs` / `endpoint_configs` tables are a target for
the configuration and scenarios features and are not implemented yet.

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

> `request_events` is implemented (see `app/database/models.py` and
> `migrations/versions/0001_init.py`). `auth_configs` and `endpoint_configs`
> are a target for a later feature. See `ADR-005` for the storage decision.
