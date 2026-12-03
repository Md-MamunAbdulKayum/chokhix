# ADR-002: Modular auth provider contract

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Chokhix must support several authentication schemes now (none, Basic, Bearer,
API key, custom header) and more later (cookie/session, JWT, OAuth2 client
credentials, HTTP Digest, HMAC, mTLS, AWS SigV4). Adding a scheme must not
require changes to the request logging or storage layers.

## Options considered

- One large handler with branching per scheme — simple at first, but couples all
  schemes together and makes testing and extension harder.
- A provider protocol with a registry — each scheme is an isolated unit that
  returns a normalized result; routes and recording stay untouched.

## Decision

Define an `AuthProvider` `Protocol` with a single `authenticate(request) ->
AuthResult` method and a normalized `AuthResult` dataclass (`authenticated`,
`present`, `error_code`, `error_message`, `principal`, `scopes`, `challenge`).
Providers are constructed from settings and registered by `auth_type` in a
registry. Routes resolve providers from the registry.

## Consequences

- Adding a provider means writing one class and adding one registry entry.
- Providers never log secrets, use constant-time comparison, and do not raise
  for ordinary invalid credentials; they return a normalized result instead.
- The `present` flag distinguishes "missing" from "wrong" so stats and tests can
  reason about attempts precisely.

## Revisit when

A scheme needs multi-step negotiation (for example a challenge/response flow)
that does not fit a single `authenticate` call.
