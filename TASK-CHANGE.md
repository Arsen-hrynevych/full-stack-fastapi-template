# Task changes

Assignment write-up: decisions, architecture, small fixes, what we followed, diagrams, template bugs, timebox, observability, resilience, and what we would simplify later.

The README keeps the permission matrix and how to run. Link from there: [README.md](README.md#role-based-access-control). Planning conversation: [TASK-CHANGE-AI-CONVERSATION.md](TASK-CHANGE-AI-CONVERSATION.md).

## Architectural decision

**Status:** accepted.

**Problem:** the template authorized with a boolean `is_superuser`. The task needs three roles (`admin`, `manager`, `member`). A boolean cannot express "list users but do not create them."

**Options:** extra booleans next to `is_superuser`; OAuth2 scopes in the JWT; Casbin / Permit.io; replace `is_superuser` with `User.role` plus a permission map and FastAPI `Depends`.

**Decision:** the last option. Store `role` as VARCHAR. Map roles to `users_read`, `users_write`, `metrics_read`, `items_read_all` in `app.core.authorization`. Guard routes with `require_permission()`. Role is not in the JWT (`sub` + `exp` only). `GET /users/me` includes `permissions` so the UI does not copy that map. Hidden buttons are still not the security boundary.

**Why admin-only, no leftover `is_superuser`:** two flags would be two authorization models. Call sites would mix `if user.is_superuser` with `require_permission(...)`. A manager could pass one check and fail the other. `admin` is the old superuser, including other users' items.

We knew Alembic (add `role`, backfill from `is_superuser`, drop the column) grew the scope. Dual flags still could not ship.

## Small fixes

- Tracked [`.env.example`](.env.example) instead of a real `.env`. Copy to `.env` locally. `FIRST_SUPERUSER` is still the template env name; that account is seeded as `admin`.
- Invalid JWT is **401**; missing permission is **403**. The SPA logs out only on 401.

## What we followed

- Template style: `Depends` on the user already loaded from the database.
- FastAPI JWT tutorial and RFC 6750: 401 vs 403.
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html): deny by default, enforce on the server, do not trust the UI.
- Assignment timebox: three static roles, one map, no new auth library, no role in an 8-day token.

## Main flowchart

```mermaid
flowchart TD
  request[HTTP request]
  request --> jwt[OAuth2 JWT]
  jwt --> decode[Decode token]
  decode -->|invalid or malformed| unauth["401 Could not validate credentials"]
  decode -->|valid| loadUser[Load User from DB]
  loadUser --> perm["require_permission()"]
  perm -->|allowed| handler[Route handler]
  perm -->|denied| forbid["403 + warning log"]
  ui[React route]
  ui --> me["GET /users/me permissions"]
  me --> hide[Hide nav and buttons]
  me --> guard["beforeLoad to /forbidden"]
```

The token still carries only `sub` and `exp`. Role is read from the database on every request. Routes declare a permission. The UI uses `permissions` from `/users/me`; that is not the security boundary.

```mermaid
flowchart TD
  uiErr[React Query onError]
  uiErr -->|401| login[Clear token go to /login]
  uiErr -->|403| stay[Stay logged in forbidden or toast]
```

## Template issues

1. **Invalid JWT returned 403.** `get_current_user` used the same status as "not enough privileges." We return 401 (`Could not validate credentials`).
2. **The UI logged out on 403.** A member hitting `GET /users/` was sent to login. Logout in `frontend/src/main.tsx` runs only on 401.

## Timebox cuts

- No extra Playwright case for manager (Users visible, Add User hidden). Direct `/admin` as a member already expects `/forbidden`.
- No request-id middleware, tracing, or rate limiting.

## Observability

Startup logging, optional Sentry, CORS, and `GET /api/v1/utils/health-check/` (no database probe) were already there. Denials log user id, role, and permission. Request IDs were not added.

## Resilience

RBAC is an in-process check on the user already loaded from the database. It does not add a network hop, so retries and circuit breakers are not justified here.

## Later (if we simplify)

Not done in this pass. They would shrink leftover template names or quiet pytest warnings. They do not change the permission matrix.

- Rename `FIRST_SUPERUSER` / `FIRST_SUPERUSER_PASSWORD` to first-admin env vars. That touches deploy docs and CI; we left the names so Compose still works.
- Playwright: manager can open Users and cannot see Add User.
- Request ids on denial logs, if the app grows past one process.
- **JWT signing key length.** Local `.env` still uses `SECRET_KEY=changethis` (10 bytes). PyJWT warns on every encode/decode: HMAC-SHA256 wants at least 32 bytes (RFC 7518). Tokens still work; the warning is noise until `.env.example` and the config check require a longer key in development, the same way they already reject `"changethis"` outside development. Deploy docs already generate a 32-byte `SECRET_KEY`.
- **`User.role` as VARCHAR vs enum.** `role` is stored as `String(32)` so Postgres is not locked to a native ENUM. After `db.get()`, SQLAlchemy can hand back `'admin'` as a `str`. `jsonable_encoder` then warns that Pydantic expected `UserRole`. Runtime auth still compares correctly because `UserRole` is a `str` enum. Later: coerce on load (`sa.Enum` with `native_enum=False`, or a validator) so round-trips stay typed.
- Starlette’s TestClient deprecation (`httpx` → `httpx2`) is upstream; ignore until FastAPI bumps it.
