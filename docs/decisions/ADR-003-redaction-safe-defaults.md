# ADR-003: Redaction and safe defaults

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Chokhix captures requests that carry credentials. If raw secrets reached the
request store or application logs, the tool would itself become a credential
leak. Redaction must be reliable and must happen before any persistence or
logging.

## Options considered

- Redact at read time (when serving history): risky, because the raw value is
  already stored and could leak through logs or a storage compromise.
- Redact at write time, before the store and before logs: the stored and logged
  data never contains secrets.

## Decision

Redact at write time. The recorder middleware redacts headers and query
parameters before building the stored event. A core set of fields is always
redacted (`Authorization`, `Proxy-Authorization`, `Cookie`, `Set-Cookie`) along
with name patterns (`*token*`, `*secret*`, `*password*`, `*key*`, `*auth*`,
etc.). Users may add extra patterns but cannot disable the core set in the
default safe mode. Keys are preserved so it is visible *which* field was sent.

The server also binds to `127.0.0.1` by default and limits inspection request
body size.

## Consequences

- Stored and logged data never contains core credential values.
- A test asserts that a known token never appears in the history response.
- Over-redaction is possible (broad patterns such as `*key*`); acceptable for a
  security-first default.

## Revisit when

Users need to see more of a (non-secret) value for debugging and we add a safe,
explicit partial-reveal mechanism that preserves the core guarantees.
