<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 10 Framework & ORM Integrations · fetched 2026-11-16 -->

# Framework & ORM Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/src/app/api/corsair/[[...path]]/route.ts](demo/testing/src/app/api/corsair/[[...path]]/route.ts)
- [docs/concepts/oauth.mdx](docs/concepts/oauth.mdx)
- [docs/frameworks/express.mdx](docs/frameworks/express.mdx)
- [docs/frameworks/hono.mdx](docs/frameworks/hono.mdx)
- [docs/getting-started/set-up-with-your-agent.mdx](docs/getting-started/set-up-with-your-agent.mdx)
- [docs/hub/delivery-urls.mdx](docs/hub/delivery-urls.mdx)
- [docs/hub/environments.mdx](docs/hub/environments.mdx)
- [docs/hub/overview.mdx](docs/hub/overview.mdx)
- [docs/hub/permissions.mdx](docs/hub/permissions.mdx)
- [docs/management/connect.mdx](docs/management/connect.mdx)
- [docs/management/handler.mdx](docs/management/handler.mdx)
- [docs/management/overview.mdx](docs/management/overview.mdx)
- [packages/cli/src/lib/tunnel-setup.ts](packages/cli/src/lib/tunnel-setup.ts)
- [packages/corsair/client/react/index.ts](packages/corsair/client/react/index.ts)
- [packages/corsair/hub/tunnel/constants.ts](packages/corsair/hub/tunnel/constants.ts)
- [packages/corsair/tests/management-react-client.test.ts](packages/corsair/tests/management-react-client.test.ts)
- [packages/corsair/tests/setup-jsdom-fetch.cjs](packages/corsair/tests/setup-jsdom-fetch.cjs)

</details>



This page provides an overview of how Corsair mounts within web frameworks and integrates with database layers and ORMs. Corsair is designed as a framework-agnostic library, offering adapters that bridge HTTP runtimes, management handlers, and persistence backends.

For deep technical details and implementation specifics, refer to the child pages:
- [Next.js, Hono, Express & Fastify Handlers](#10.1) — Covers HTTP adapters, management handlers (`managementHandler`, `toNextJsHandler`, `toExpressHandler`, `toHonoHandler`), mounting routes at `/api/corsair/[[...path]]`, Hub delivery routing, and webhook ingestion.
- [Drizzle, Prisma & React Client](#10.2) — Covers wiring the database layer to Drizzle or Prisma, the `corsair/orm` namespace, and the browser React client (`createCorsairReactClient`, connection overlay, and plugin states).

---

### Framework to Code Entity Mapping

The integration architecture connects web frameworks and UI layers directly to Corsair's request handling and client utilities.

Title: "Framework to Corsair Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        F1["NextjsRouteHandler"]
        F2["ExpressHonoServer"]
        F3["ReactFrontendDashboard"]
    end

    subgraph "CodeEntitySpace"
        C1["toNextJsHandler"]
        C2["toExpressHandler / toHonoHandler"]
        C3["createCorsairReactClient"]
        C4["managementHandler"]
    end

    F1 --> C1
    F2 --> C2
    F3 --> C3
    C1 --> C4
    C2 --> C4
```
Sources: [docs/management/overview.mdx:1-21](), [docs/management/handler.mdx:46-88]()

---

### HTTP Framework Adapters & Management Handler

Corsair exposes its management API and Hub delivery mechanisms via framework-agnostic fetch handlers. The core entry point `managementHandler` translates incoming `Request` objects into route dispatches for tenancy, plugin statuses, OAuth connections, and permission records [docs/management/handler.mdx:1-16]().

Dedicated adapters wrap this handler for various web frameworks:
- **Next.js App Router**: `toNextJsHandler` exposes `GET`, `POST`, and `OPTIONS` for catch-all route files under `/api/corsair/[[...path]]/route.ts` [docs/management/overview.mdx:61-69]().
- **Express & Hono**: `toExpressHandler` and `toHonoHandler` bridge framework-specific request/response models to standard fetch APIs [docs/management/handler.mdx:63-88]().

For complete implementation patterns, see [Next.js, Hono, Express & Fastify Handlers](#10.1).

Sources: [docs/management/handler.mdx:1-88](), [docs/management/overview.mdx:46-86]()

---

### Database Layer & ORM Wiring

Persistence in Corsair manages core entities (`corsair_integrations`, `corsair_accounts`, `corsair_entities`, `corsair_events`, `corsair_permissions`) using a Kysely-based abstraction layer. Applications can either share connection pools or coexist alongside ORMs like Drizzle and Prisma.

The `corsair/orm` namespace facilitates entity storage and schema verification during setup routines.

Title: "Request Execution and ORM Flow"
```mermaid
sequenceDiagram
    participant UI as "ReactComponent"
    participant H as "toNextJsHandler"
    participant MH as "managementHandler"
    participant DB as "CorsairDatabase"

    UI->>H: "GET /api/corsair/tenants"
    H->>MH: "dispatch(req)"
    MH->>DB: "kysely.selectFrom('corsair_tenants')"
    DB-->>MH: "Tenant Records"
    MH-->>H: "JSON Response"
    H-->>UI: "Tenants Data"
```
Sources: [docs/management/handler.mdx:15-32](), [packages/corsair/client/react/index.ts:193-201]()

For configuration steps, migrations, and ORM setup helpers, see [Drizzle, Prisma & React Client](#10.2).

Sources: [docs/management/handler.mdx:15-32](), [packages/corsair/client/react/index.ts:193-201]()

---

