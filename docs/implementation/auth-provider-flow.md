# Auth provider flow

Every provider follows the same decision shape and returns a normalized
`AuthResult`. The route then maps that result to an HTTP response. This is why
all four schemes (Basic, Bearer, API key, custom header) behave consistently.

## Decision inside a provider

```mermaid
flowchart TD
    start(["authenticate request"]) --> present{"credential<br/>present?"}

    present -- no --> missing["AuthResult<br/>present = false<br/>error_code = MISSING_*"]
    present -- yes --> formed{"well-formed?<br/>(scheme / encoding)"}

    formed -- no --> malformed["AuthResult<br/>present = true<br/>error_code = MALFORMED_*"]
    formed -- yes --> match{"constant_time_equals<br/>secret?"}

    match -- no --> invalid["AuthResult<br/>present = true<br/>error_code = INVALID_*"]
    match -- yes --> ok["AuthResult<br/>authenticated = true<br/>principal set"]
```

## Mapping an AuthResult to a response

```mermaid
flowchart TD
    result(["AuthResult"]) --> auth{"authenticated?"}
    auth -- yes --> r200["HTTP 200<br/>AuthResponse(success=true, principal)"]
    auth -- no --> r401["HTTP 401<br/>AuthResponse(error=code+message)<br/>+ WWW-Authenticate (if challenge)"]

    r200 --> state["request.state.auth_* set<br/>for the recorder"]
    r401 --> state
```

## Why the `present` flag matters

`present` separates **missing** credentials from **wrong** ones:

- Missing: the client sent nothing for this scheme (`MISSING_*`).
- Malformed or invalid: the client tried, but it was wrong (`MALFORMED_*` /
  `INVALID_*`), so `present = true`.

The stats endpoint only counts requests where authentication was actually
evaluated, using this distinction.
