<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 13 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/lib/actions/app-config.ts](apps/web/src/lib/actions/app-config.ts)
- [packages/api/src/app.ts](packages/api/src/app.ts)
- [packages/api/src/index.ts](packages/api/src/index.ts)
- [packages/api/src/lib/dashboard-url.test.ts](packages/api/src/lib/dashboard-url.test.ts)
- [packages/api/src/lib/dashboard-url.ts](packages/api/src/lib/dashboard-url.ts)
- [packages/api/src/middleware/auth.ts](packages/api/src/middleware/auth.ts)
- [packages/api/src/providers/index.ts](packages/api/src/providers/index.ts)
- [packages/api/src/providers/types.ts](packages/api/src/providers/types.ts)
- [packages/api/src/routes/apps.test.ts](packages/api/src/routes/apps.test.ts)
- [packages/api/src/routes/auth-session.ts](packages/api/src/routes/auth-session.ts)

</details>



This document provides a high-level technical reference for OneCLI's internal APIs, which are the backbone for integrations, UI interactions, and infrastructure automation. These APIs empower the Rust proxy gateway, the SDK (`@onecli-sh/sdk`), and the Next.js dashboard UI.

These references focus on understanding the available HTTP routes, Next.js server actions, and telemetry surfaces. For deep dives into route groups, server actions, and telemetry instrumentation, please refer to their respective child pages.

---

## API Overview and Architecture

OneCLI's API stack is composed chiefly of:

- **HTTP REST Endpoints**  
  Implemented with the Hono framework inside `createApiApp()` [packages/api/src/app.ts:122-160](), these endpoints cover all route domains such as agents, workspaces, secrets, grants, policy, runners, channels, authentication, and health.

- **Next.js Server Actions**  
  Server-side RPC-style functions encoded as Next.js server actions provide a rich interface for dashboard interactions and UI-driven workflows, enabling typed access to secrets, agents, API keys, and app configuration.

- **Telemetry and Audit Surfaces**   
  APIs surface detailed request logs, audit histories, and telemetry hooks enabling rich dashboards and operational monitoring of system health and policy enforcement.

The following diagram illustrates how the API maps from natural language clients and UI to implementation abstractions:

```mermaid
flowchart TB
    subgraph "API Consumers (Natural Language Space)"
        SDK["@onecli-sh/sdk"]
        Proxy["Rust Proxy (onecli-gateway)"]
        UI["Dashboard UI (Next.js React Components)"]
    end

    subgraph "Code Entity Space (Hono Routes, Providers, Server Actions)"
        ApiApp["createApiApp()"]
        Routes["Domain Route Modules"]
        ServerActions["Next.js Server Actions"]
        Telemetry["Telemetry and Audit Surfaces"]
    end

    subgraph "Internal Logic (Providers, Middleware, Services)"
        SessionProv["SessionProvider — initSession()"]
        RoleRes["RoleResolver — initRoleResolver()"]
        PolicyVal["PolicyValidator — initPolicyValidator()"]
        Crypto["CryptoService — initCrypto()"]
        RuleGate["RuleActionGate — initRuleActionGate()"]
    end

    SDK -->|Bearer Tokens, API Keys| ApiApp
    Proxy -->|Agent Tokens| ApiApp
    UI -->|Session Cookies & Server Actions| ApiApp & ServerActions

    ApiApp --> Routes
    Routes --> SessionProv & RoleRes & PolicyVal & Crypto & RuleGate
    ServerActions --> SessionProv & RoleRes & Crypto

    Telemetry -.-> ApiApp
    Telemetry -.-> RoleRes
```

This mapping reflects the core entry points to the API server, and how providers and middleware implement security, policy, and encryption logic.

**Sources:** [packages/api/src/app.ts:122-160](), [packages/api/src/providers/index.ts:1-65](), [apps/web/src/lib/actions/app-config.ts:1-35]()

---

## HTTP Routes

The OneCLI HTTP API consists of grouped route modules mounted under the base path `/v1`. These routes cover diverse domains, including but not limited to:

- Agents and Agent Images
- Workspaces and Organizations
- Secrets and Grants
- Policy and Rules
- Runners and Sandboxes
- Channels (e.g. Slack)
- CLI Authentication and Sessions
- Health and Instance Metadata
- OAuth and Vault Connections

The routes enforce authentication and authorization consistently through middleware that integrates the `SessionProvider` and `RoleResolver` abstractions [packages/api/src/middleware/auth.ts:1-173]().

A typical route setup in `createApiApp()` mounts these domain routes:

```ts
app.route("/agents", agentRoutes());
app.route("/secrets", secretRoutes());
app.route("/workspaces", workspaceRoutes());
app.route("/org", orgRoutes());
app.route("/policy", orgPolicyRoutes());
app.route("/auth/session", authSessionRoutes());
app.route("/cli-auth", cliAuthRoutes());
app.route("/health", healthRoutes());
```

Each route group enforces RBAC and adheres to membership scopes, with exceptions for some public routes (e.g. agent images) that provide unguessable public access.

For a comprehensive exploration of the route catalog, their auth requirements, and domain responsibilities, see the child page [Route Catalog](#13.1).

**Sources:** [packages/api/src/app.ts:122-160](), [packages/api/src/middleware/auth.ts:1-173]()

---

## Server Actions and Client API

OneCLI's Next.js dashboard relies heavily on **server actions** — special server-side functions that:

- Enable direct mutation and query operations scoped to the logged-in user's context.
- Integrate transparent authentication context resolution via `resolveWorkspaceContext()` and `resolveOrgContext()`.
- Wrap operations with audit logging and error handling for governance.

For example, app configuration reads use server actions defined in `apps/web/src/lib/actions/app-config.ts` that fallback on org-level config when workspace-level config is absent [apps/web/src/lib/actions/app-config.ts:1-35]().

The client-side API layer in React uses a typed API client exporting query keys and hooks that map to these server actions, thus maintaining strong type safety and UI integration.

For detailed information on the implementation patterns, context resolution, audit integration, and the API client interfaces, see [Web Server Actions & API Client](#13.2).

**Sources:** [apps/web/src/lib/actions/app-config.ts:1-35](), [packages/api/src/app.ts:122-134]()

---

## Activity, Audit & Telemetry

OneCLI incorporates extensive telemetry and request logging surfaces to support operational visibility and compliance. These include:

- **Request Log Service** capturing gateway and API activity.
- **LLM Host Classification** to categorize external calls.
- **Audit Log Model & Recorded Actions** capturing changes and accesses with user context.
- **Dashboard Instrumentation** exposing aggregates, counts, and policy reflection for visualization.

Telemetry routes such as `policyReflectRoutes` and `countsRoutes` provide the backend foundation for dashboard activity pages that monitor system health, policy enforcement, and user actions.

For operational usage scenarios, and the telemetry pipeline design, see [Activity, Audit & Telemetry](#13.3).

**Sources:** [packages/api/src/app.ts:28-50](), [apps/web/src/lib/actions/app-config.ts:1-35]()

---

## Authentication and Authorization

OneCLI supports multiple auth methods across different API clients and contexts:

| Client Type | Authentication Mechanism          | Token Example        | Header/Method                      |
|-------------|---------------------------------|---------------------|----------------------------------|
| SDK / CLI   | Workspace or Org API Key         | `oc_...` or `oc_org_...` | `Authorization: Bearer <token>`  |
| Dashboard UI| JWT Session Cookie               | Session Cookie      | Automatic via Next.js cookie     |
| Rust Proxy  | Agent Access Token              | `at_...`            | `Proxy-Authorization: Basic x:<token>` |

Authentication flow uses a layered approach inside middleware (`auth`) that attempts API key auth first and falls back to session auth. RBAC role checks enforce minimum roles on sensitive routes [packages/api/src/middleware/auth.ts:48-173]().

The API also provides "query param to header bridging" for OAuth popup scenarios, enabling smooth authorization flows from browser redirects without custom headers.

The providers architecture defines pluggable interfaces to configure session retrieval (`SessionProvider`), role resolution (`RoleResolver`), policy checking (`PolicyValidator`), and cryptography (`CryptoService`) [packages/api/src/providers/types.ts:1-187]().

---

## Error Handling and Deprecated Routes

The API surface includes robust error handling middleware to communicate consistent error formats and codes:

- 401 Unauthorized for invalid or missing tokens.
- 403 Forbidden for insufficient permissions.
- 404 Not Found for invalid endpoints.
- 410 Gone for explicitly removed legacy routes.
- 503 Service Unavailable when essential resources (e.g., CA certificates) are unavailable on startup.

Removed legacy routes are provisioned with explicit 410 responses to signal client upgrades [packages/api/src/app.ts:36-43](), [packages/api/src/routes/removed-routes.ts]().

---

## Summary and Child Page References

This page serves as a parent overview of OneCLI's API reference material.

| Area                          | Description                                              | Link            |
|-------------------------------|----------------------------------------------------------|-----------------|
| Route Catalog                 | Comprehensive tour of all HTTP route domains and auth   | [Route Catalog](#13.1)  |
| Web Server Actions & API Client | Next.js server actions for secret/agent management and typed client hooks | [Web Server Actions & API Client](#13.2) |
| Activity, Audit & Telemetry   | Request logs, audit model, telemetry instrumentation      | [Activity, Audit & Telemetry](#13.3) |

Use these child pages for detailed code-level and functional explorations.

---

# Appendix: Selected Code References

| Concept                          | File & Lines                                  |
|---------------------------------|-----------------------------------------------|
| API app creation & routing       | `packages/api/src/app.ts:122-160`             |
| Authentication middleware        | `packages/api/src/middleware/auth.ts:1-173`  |
| Session hooks and auth session   | `packages/api/src/routes/auth-session.ts:1-177`|
| Server action example (app config)| `apps/web/src/lib/actions/app-config.ts:1-36`|
| Providers types and interfaces   | `packages/api/src/providers/types.ts:1-188`  |

---

# API Consumers to Code Entities Mapping (Bridge Diagram)

```mermaid
flowchart LR
    %% Natural Language Space: API clients
    SDK["SDK (@onecli-sh/sdk)"]
    Proxy["Rust Proxy (onecli-gateway)"]
    UI["Dashboard UI (React Components + Server Actions)"]

    %% Code Entity Space: HTTP routes and server actions
    ApiApp["createApiApp(): packages/api/src/app.ts"]
    Routes["Route modules (agents, secrets, org, grants, policy, etc.)"]
    ServerActions["Next.js Server Actions (apps/web/src/lib/actions)"]
    Telemetry["Telemetry & Audit routes"]

    %% Providers
    SessionProv["SessionProvider (initSession)"]
    RoleRes["RoleResolver (initRoleResolver)"]
    PolicyVal["PolicyValidator (initPolicyValidator)"]
    Crypto["CryptoService (initCrypto)"]

    %% Connections
    SDK -->|"Bearer token (oc_*)" ApiApp
    Proxy -->|"Agent token (at_*)" ApiApp
    UI -->|"Session cookie & RPC" ServerActions

    ApiApp --> Routes
    Routes --> SessionProv & RoleRes & PolicyVal & Crypto
    ServerActions --> SessionProv & RoleRes & Crypto
    Telemetry -.-> ApiApp
    Telemetry -.-> RoleRes
```

This diagram maps external client concepts and tokens directly to code symbols and files, enabling traceability from user-facing terms to code entities.

**Sources:** [packages/api/src/app.ts:122-160](), [packages/api/src/middleware/auth.ts:1-173](), [apps/web/src/lib/actions/app-config.ts:1-35](), [packages/api/src/providers/types.ts:1-187]()

---

# References

- `packages/api/src/app.ts:122-160`  
- `packages/api/src/middleware/auth.ts:1-173`  
- `packages/api/src/routes/auth-session.ts:1-177`  
- `apps/web/src/lib/actions/app-config.ts:1-36`  
- `packages/api/src/providers/types.ts:1-188`  
- `packages/api/src/providers/index.ts:1-65`

---

