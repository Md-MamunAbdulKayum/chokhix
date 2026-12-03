# Security Policy

Chokhix deliberately handles authentication credentials, so safe defaults and
careful data handling are central to the project.

## Reporting a vulnerability

Please report suspected vulnerabilities privately. Do not open a public issue
for security problems.

- Preferred: open a private security advisory on the repository host, or
- Email the maintainers (add a contact address before the first public release).

Please include a description, reproduction steps, and the impact you observed.
We aim to acknowledge reports promptly and will coordinate a fix and disclosure.

## Safe defaults

- The server binds to `127.0.0.1` by default.
- Credential values are **redacted before** anything is recorded or logged.
- Core credential fields (`Authorization`, `Proxy-Authorization`, `Cookie`,
  `Set-Cookie`, and name patterns such as `*token*`, `*secret*`, `*password*`,
  `*key*`) cannot have redaction disabled in the default safe mode.
- Secret comparisons use constant-time comparison.
- Request bodies are size-limited on the inspection endpoint.

## Not yet implemented (tracked on the roadmap)

- Admin API authentication and rate limiting.
- Persistent storage with per-file permission guidance.
- CORS/CSRF hardening for cookie-based admin auth.

Do not expose a Chokhix instance to untrusted networks until the admin surface
is protected. See [`PROJECT_PLAN.md`](PROJECT_PLAN.md) section 11 for the full
security model.
