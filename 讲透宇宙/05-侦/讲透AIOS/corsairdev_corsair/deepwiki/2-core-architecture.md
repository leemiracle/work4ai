<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [packages/corsair/core.ts](packages/corsair/core.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The `corsair` package provides a unified, type-safe integration layer for applications and AI agents [README.md:9-12](). It abstracts away authentication, request routing, rate limiting, permissions, and data persistence across hundreds of third-party APIs.

## System Overview

The core architecture centers around the `createCorsair()` factory, which assembles modular plugins into a cohesive client instance [packages/corsair/core/index.ts:71-73](). This client coordinates four major subsystems: API endpoint binding with permission enforcement, multi-tenant credential management, recursive webhook routing, and local entity persistence.

### Data Flow & Code Entity Mapping

The diagram below maps high-level system operations to their underlying code implementations within `packages/corsair`.

**Diagram: Conceptual to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeveloperApp"]
        B["APIInvoke"]
        C["CredentialStore"]
        D["IncomingWebhook"]
    end

    subgraph "CodeEntitySpace"
        A -->|calls| E["createCorsair()"]
        E -->|returns| F["CorsairSingleTenantClient"]
        B -->|executes| G["BoundEndpointFn"]
        G -->|guardedBy| H["bindEndpointsRecursively()"]
        C -->|managedBy| I["IntegrationKeyManager"]
        D -->|routedBy| J["processWebhook()"]
    end

    F --> G
    F --> I
    F --> J
```
Sources: [packages/corsair/core/index.ts:51-73](), [packages/corsair/core/endpoints/bind.ts:87-138](), [packages/corsair/core/client/index.ts:185-198](), [packages/corsair/webhooks/index.ts:176-196]()

---

## createCorsair Factory & Client Types

The `createCorsair()` factory initializes the integration layer, validating configuration options and provisioning database wrappers [packages/corsair/core/index.ts:71-73](). It returns either a single-tenant client or a multi-tenant wrapper depending on the `multiTenancy` flag [packages/corsair/core/index.ts:51-64]().

For details, see [createCorsair Factory & Client Types](#2.1).

**Sources:** [packages/corsair/core/index.ts:51-173]()

---

## Plugin Definition Interface

Plugins are modular packages conforming to the `CorsairPlugin` specification. Each plugin defines endpoints, schemas, webhook matchers, authentication configurations, and error handlers [packages/corsair/core/plugins/index.ts:134-180](). All available providers are registered in the core constants registry [packages/corsair/core/constants.ts:15-386]().

For details, see [Plugin Definition Interface](#2.2).

**Sources:** [packages/corsair/core/plugins/index.ts:1-174](), [packages/corsair/core/constants.ts:15-386]()

---

## Endpoint Binding, Retries & Error Handling

When an endpoint is invoked, `bindEndpointsRecursively()` wraps the underlying request with permission guards, readonly checks, execution hooks, and error handling middleware [packages/corsair/core/endpoints/bind.ts:87-159]().

### Execution Pipeline

**Diagram: Execution Middleware Stack**
```mermaid
sequenceDiagram
    participant App as "DeveloperApp"
    participant Client as "CorsairClient"
    participant Guard as "evaluatePermission()"
    participant Binder as "bindEndpointsRecursively()"
    participant Provider as "ExternalApi"

    App->>Client: Call endpoint()
    Client->>Guard: enforcePermission()
    Guard-->>Client: Policy: "allow"
    Client->>Binder: Inject CorsairContext
    Binder->>Provider: Execute Raw Handler
    Provider-->>App: Typed Result
```
Sources: [packages/corsair/core/endpoints/bind.ts:143-162]()

For details, see [Endpoint Binding, Retries & Error Handling](#2.3).

**Sources:** [packages/corsair/core/endpoints/bind.ts:87-162](), [packages/corsair/core/plugins/index.ts:36-61]()

---

## Webhook System

The webhook subsystem processes incoming provider payloads via `processWebhook()`, utilizing `BoundWebhookTree` structures and per-plugin matchers to route events accurately while supporting tenant scoping and body reconstruction [packages/corsair/webhooks/index.ts:176-196]().

For details, see [Webhook System](#2.4).

**Sources:** [packages/corsair/webhooks/index.ts:1-303](), [packages/corsair/core/webhooks/tenant-match.ts:1-73]()

---

## Introspection, Operations Catalog & Workflows

Corsair provides inspection tools (`core/inspect`) for schema discovery, operation cataloging, and metadata generation [packages/corsair/index.ts:95-104](). These utilities power developer dashboards, AI agent tool definitions, and sandboxed workflow executions.

For details, see [Introspection, Operations Catalog & Workflows](#2.5).

**Sources:** [packages/corsair/index.ts:95-104]()

---

## Core Table Schema

The persistence layer relies on Zod-validated core tables managed via Kysely [packages/corsair/setup/index.ts:188-189]().

| Table | Purpose |
| :--- | :--- |
| `corsair_integrations` | Stores global plugin settings and integration-level DEKs. |
| `corsair_accounts` | Manages tenant-specific credentials and auth state. |
| `corsair_entities` | Stores plugin-specific entity records. |
| `corsair_events` | Logs audit trails and operation events. |
| `corsair_permissions` | Tracks human-in-the-loop approval workflows. |

**Sources:** [packages/corsair/setup/index.ts:188-189](), [packages/corsair/db/orm.ts:1-100]()

---

