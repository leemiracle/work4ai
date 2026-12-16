<!-- source: DeepWiki mcp.deepwiki.com · repo replicraft/remade · page 4 Backend Auth Worker (remade-api) · fetched 2026-11-16 -->

# Backend Auth Worker (remade-api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backend.yml](.github/workflows/backend.yml)
- [apps/backend/remade-api/migrations/0006_create_identity_emails.sql](apps/backend/remade-api/migrations/0006_create_identity_emails.sql)
- [apps/backend/remade-api/scripts/build.sh](apps/backend/remade-api/scripts/build.sh)
- [apps/backend/remade-api/scripts/deploy.sh](apps/backend/remade-api/scripts/deploy.sh)
- [apps/backend/remade-api/src/email.rs](apps/backend/remade-api/src/email.rs)
- [apps/backend/remade-api/src/lib.rs](apps/backend/remade-api/src/lib.rs)
- [apps/frontend/remade-wiki/src/lib/request-activity.ts](apps/frontend/remade-wiki/src/lib/request-activity.ts)
- [apps/frontend/remade-wiki/tests/auth/worker.test.ts](apps/frontend/remade-wiki/tests/auth/worker.test.ts)
- [apps/frontend/remade-wiki/tests/unit/request-activity.test.ts](apps/frontend/remade-wiki/tests/unit/request-activity.test.ts)
- [docs/AUTH.md](docs/AUTH.md)

</details>



The `remade-api` package is a Rust-based Cloudflare Worker that provides backend services for the static Remade wiki frontend [docs/AUTH.md:1-3](). It handles authentication (GitHub and Discord OAuth), session management, secure cookies, and community request engagement APIs (upvotes and builder indications) backed by a Cloudflare D1 database [docs/AUTH.md:1-3](). 

Sources: [docs/AUTH.md:1-3]()

```mermaid
graph TD
    Client["Frontend Astro Wiki"] -->|"HTTP Fetch"| WorkerEntry["lib.rs fetch()"]
    WorkerEntry -->|"Route Dispatch"| Router["lib.rs route()"]
    Router --> AuthMod["auth.rs"]
    Router --> SessionMod["session.rs"]
    Router --> RequestsMod["requests.rs"]
    Router --> CatalogMod["request_catalog.rs"]
    AuthMod --> DB["db.rs (Cloudflare D1)"]
    SessionMod --> DB
    RequestsMod --> DB
    CatalogMod --> DB
```
Sources: [apps/backend/remade-api/src/lib.rs:17-155](), [apps/backend/remade-api/src/lib.rs:1-11]()

## 4.1 Authentication and Sessions

The worker handles authentication via external identity providers (GitHub and Discord) utilizing the OAuth 2.0 authorization code flow with PKCE S256 security hardening [docs/AUTH.md:17](). Users are identified internally using independent `UUIDv7` tokens, separating system identities from provider-specific numeric or string IDs [docs/AUTH.md:3](). Session tokens are cryptographically hashed before storage, and account linking relies on verified email fingerprinting (`email.rs`) to prevent duplicate accounts across providers [docs/AUTH.md:3](), [apps/backend/remade-api/src/email.rs:12-36](). 

For full technical details, schema definitions, and security measures implemented in `auth.rs`, `session.rs`, `security.rs`, and `email.rs`, see [Authentication and Sessions](#4.1).

Sources: [docs/AUTH.md:1-17](), [apps/backend/remade-api/src/email.rs:12-36]()

## 4.2 Requests API and D1 Database

The request engagement system exposes endpoints through `requests.rs` and `request_catalog.rs` to allow authenticated users to upvote software requests or register as builders [docs/AUTH.md:3](), [apps/backend/remade-api/src/lib.rs:75-76](). State changes are recorded in SQLite tables inside Cloudflare D1 [docs/AUTH.md:3](). The backend synchronizes its valid request IDs against catalog snapshots (`request-slugs.txt`) fetched from GitHub repository trees to ensure request integrity [apps/frontend/remade-wiki/tests/auth/worker.test.ts:112-129](). The frontend communicates with these endpoints using structured JSON contracts validated via Valibot [apps/frontend/remade-wiki/src/lib/request-activity.ts:1-13]().

For detailed endpoint contracts, migration scripts, and D1 table structures, see [Requests API and D1 Database](#4.2).

Sources: [apps/backend/remade-api/src/lib.rs:75-76](), [apps/frontend/remade-wiki/src/lib/request-activity.ts:1-65](), [apps/frontend/remade-wiki/tests/auth/worker.test.ts:112-129]()

## 4.3 Worker Configuration and Deployment

Configuration management is handled by `config.rs`, which parses environment variables, API origins, and secret keys [apps/backend/remade-api/src/lib.rs:19-26](). The local development environment utilizes Miniflare and `.dev.vars` files, while production deployments use Wrangler configuration templates generated via `configure-wrangler.mjs` [apps/frontend/remade-wiki/tests/auth/worker.test.ts:60-106](), [apps/backend/remade-api/scripts/deploy.sh:10](). The build pipeline compiles Rust source code to WebAssembly (`wasm32-unknown-unknown`) using `worker-build` inside `build.sh` [apps/backend/remade-api/scripts/build.sh:1-25](), governed by CI workflows in GitHub Actions [`.github/workflows/backend.yml:1-81]()`.

For step-by-step operator setup, Wrangler configurations, and build/deploy scripts, see [Worker Configuration and Deployment](#4.3).

Sources: [.github/workflows/backend.yml:1-80](), [apps/backend/remade-api/scripts/build.sh:1-25](), [apps/backend/remade-api/scripts/deploy.sh:1-13](), [apps/frontend/remade-wiki/tests/auth/worker.test.ts:60-106]()

```mermaid
sequenceDiagram
    participant User as "Browser Client"
    participant Worker as "lib.rs fetch()"
    participant AuthRoute as "auth.rs callback()"
    participant SessionStore as "session.rs"
    participant Database as "db.rs (Cloudflare D1)"

    User->>Worker: "GET /api/v1/auth/github/callback?code=..."
    Worker->>AuthRoute: "route()" dispatches request
    AuthRoute->>AuthRoute: "Verify PKCE & exchange code"
    AuthRoute->>Database: "Upsert user_identities & users"
    AuthRoute->>SessionStore: "Create session & hash token"
    SessionStore->>Database: "INSERT INTO user_sessions"
    AuthRoute->>User: "Set-Cookie: remade_session=... & Redirect 302"
```
Sources: [apps/backend/remade-api/src/lib.rs:66-155](), [docs/AUTH.md:3]()

---

