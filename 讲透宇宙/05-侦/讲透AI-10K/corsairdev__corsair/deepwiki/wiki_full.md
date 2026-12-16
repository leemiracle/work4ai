# Page: Corsair Overview

# Corsair Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [adapters/langchain/package.json](adapters/langchain/package.json)
- [adapters/llamaindex/package.json](adapters/llamaindex/package.json)
- [adapters/mastra/package.json](adapters/mastra/package.json)
- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [packages/cli/package.json](packages/cli/package.json)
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
- [packages/corsair/package.json](packages/corsair/package.json)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/tsup.config.ts](packages/corsair/tsup.config.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/quaderno/package.json](packages/quaderno/package.json)
- [packages/servicenow/package.json](packages/servicenow/package.json)
- [packages/studio/package.json](packages/studio/package.json)
- [packages/tldv/package.json](packages/tldv/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/changelog-entries.json](scripts/changelog-entries.json)

</details>



Corsair is a specialized integration layer designed for AI agents and multi-tenant SaaS applications. It provides a unified, strongly-typed interface to hundreds of third-party platforms (e.g., Slack, GitHub, Gmail) while managing the "95% plumbing" of integrations: authentication, token refresh, webhook routing, rate limiting, and encrypted credential storage [README.md:7-11]().

Unlike traditional integration platforms, Corsair is self-hosted and database-agnostic, ensuring that sensitive user data remains within your infrastructure [README.md:27-30]().

### Why Corsair?

The project exists to solve the repetitive overhead of building integrations. Most integration code is boilerplate for auth and data handling. Corsair abstracts this into a plugin-based system where developers only write the logic unique to their use case [README.md:21-25](). For AI agents, it exposes these integrations via the **Model Context Protocol (MCP)**, allowing agents to discover and execute operations across different services through a consistent set of tools [README.md:19-22]().

Sources: [README.md:7-30]()

## System High-Level Flow

The following diagram illustrates how a request flows from a consumer (like an AI Agent or a SaaS backend) through the Corsair core to an external service.

**Request Execution Flow**
```mermaid
graph TD
  subgraph "Consumer Space"
    A[""AI Agent / LLM""] -- "MCP Tool Call" --> B["""@corsair-dev/mcp""]
    C[""SaaS Backend""] -- "Typed Method Call" --> D[""CorsairClient""]
  end

  subgraph "Code Entity Space: packages/corsair"
    B --> E[""run_script / corsair_run""]
    D --> F[""createCorsair() Factory""]
    E --> G[""Bound Endpoint""]
    F --> G
    G -- "Uses" --> H[""AccountKeyManager""]
    G -- "Uses" --> I[""Permission System""]
    H -- "Decrypts" --> J[("Database")]
  end

  subgraph "External Space"
    G -- "Signed Request" --> K[""Third-Party API""]
  end
```
Sources: [README.md:19-30](), [packages/corsair/core/index.ts:24-32](), [packages/corsair/index.ts:1-20]()

## Monorepo Layout & Ecosystem

Corsair is managed as a `pnpm` workspace monorepo [pnpm-lock.yaml:18-20](). The core logic is decoupled from the CLI, studio, MCP, and over 400+ plugin packages to allow flexible deployments.

| Package / Directory | Purpose |
| :--- | :--- |
| `packages/corsair` | Core library containing the `createCorsair` factory, plugin definitions, and database persistence [packages/corsair/package.json:1-40]() |
| `packages/cli` | Command-line tools for setup (`setup`), auth, and inspection [packages/cli/package.json:1-11]() |
| `packages/mcp` | Model Context Protocol server and framework adapters (`@corsair-dev/mastra`, `@corsair-dev/langchain`, `@corsair-dev/llamaindex`) [packages/mcp/package.json:1-40]() |
| `packages/studio` | Local dashboard web app (`@corsair-dev/studio`) for inspecting operations, data, and testing scripts [packages/studio/package.json:1-20]() |
| `www/` | Next.js marketing and open-source portal (`https://corsair.dev`) [README.md:5]() |

For a complete breakdown of workspace packages, build configs, and binaries, see [Repository Structure & Monorepo Layout](#1.2).

Sources: [packages/corsair/package.json:1-110](), [packages/cli/package.json:1-37](), [packages/mcp/package.json:1-64](), [packages/studio/package.json:1-20]()

## Code Entity Map

The following diagram bridges natural language space to code entity space by mapping high-level architecture terms to their implementation classes and functions.

**Concept to Code Mapping**
```mermaid
graph LR
  subgraph "Natural Language"
    N1[""The Client""]
    N2[""The Integration""]
    N3[""The Credential""]
    N4[""The Event""]
  end

  subgraph "Code Entity Space"
    N1 --> C1[""CorsairSingleTenantClient""]
    N1 --> C2[""CorsairTenantWrapper""]
    N2 --> C3[""CorsairPlugin""]
    N3 --> C4[""AccountKeyManager""]
    N3 --> C5[""IntegrationKeyManager""]
    N4 --> C6[""processWebhook()""]
  end

  subgraph "Implementation"
    C1 --> F1[""packages/corsair/core.ts""]
    C3 --> F2[""packages/corsair/core/constants.ts""]
    C4 --> F3[""packages/cli/src/index.ts""]
    C6 --> F4[""packages/corsair/webhooks/index.ts""]
  end
```
Sources: [packages/corsair/core.ts:1-18](), [packages/corsair/core/constants.ts:15-35](), [packages/cli/package.json:1-15](), [packages/corsair/index.ts:115-118]()

## Next Steps

To begin using Corsair, review the following child pages:
- [Getting Started & Quick-Start Guide](#1.1) — Onboarding, installation, plugin configuration, KEK setup, and first API calls.
- [Repository Structure & Monorepo Layout](#1.2) — Workspace layout, build configuration, and plugin package organization.

Sources: [docs/docs.json:30-45](), [README.md:31-36]()

---

# Page: Getting Started & Quick-Start Guide

# Getting Started & Quick-Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/app/api/corsair/[[...path]]/route.ts](demo/testing/src/app/api/corsair/[[...path]]/route.ts)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/concepts/oauth.mdx](docs/concepts/oauth.mdx)
- [docs/docs.json](docs/docs.json)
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
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [packages/cli/src/auth.ts](packages/cli/src/auth.ts)
- [packages/cli/src/commands/auth.command.ts](packages/cli/src/commands/auth.command.ts)
- [packages/cli/src/commands/base.command.ts](packages/cli/src/commands/base.command.ts)
- [packages/cli/src/commands/list.command.ts](packages/cli/src/commands/list.command.ts)
- [packages/cli/src/commands/onedrive-subscribe.command.ts](packages/cli/src/commands/onedrive-subscribe.command.ts)
- [packages/cli/src/commands/schema.command.ts](packages/cli/src/commands/schema.command.ts)
- [packages/cli/src/commands/script.command.ts](packages/cli/src/commands/script.command.ts)
- [packages/cli/src/commands/setup.command.ts](packages/cli/src/commands/setup.command.ts)
- [packages/cli/src/commands/sharepoint-subscribe.command.ts](packages/cli/src/commands/sharepoint-subscribe.command.ts)
- [packages/cli/src/commands/studio.command.test.ts](packages/cli/src/commands/studio.command.test.ts)
- [packages/cli/src/commands/studio.command.ts](packages/cli/src/commands/studio.command.ts)
- [packages/cli/src/commands/subscribe.command.ts](packages/cli/src/commands/subscribe.command.ts)
- [packages/cli/src/commands/subscribe/onedrive.command.ts](packages/cli/src/commands/subscribe/onedrive.command.ts)
- [packages/cli/src/commands/subscribe/outlook.command.ts](packages/cli/src/commands/subscribe/outlook.command.ts)
- [packages/cli/src/commands/subscribe/sharepoint.command.ts](packages/cli/src/commands/subscribe/sharepoint.command.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/setup-credentials.ts](packages/cli/src/lib/setup-credentials.ts)
- [packages/cli/src/lib/tunnel-setup.ts](packages/cli/src/lib/tunnel-setup.ts)
- [packages/cli/src/utils/corsair-instance.ts](packages/cli/src/utils/corsair-instance.ts)
- [packages/cli/src/utils/format-cli-error.test.ts](packages/cli/src/utils/format-cli-error.test.ts)
- [packages/cli/src/utils/format-cli-error.ts](packages/cli/src/utils/format-cli-error.ts)
- [packages/cli/src/utils/run-cli.test.ts](packages/cli/src/utils/run-cli.test.ts)
- [packages/cli/src/utils/run-cli.ts](packages/cli/src/utils/run-cli.ts)
- [packages/corsair/client/react/index.ts](packages/corsair/client/react/index.ts)
- [packages/corsair/core.ts](packages/corsair/core.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/hub/tunnel/constants.ts](packages/corsair/hub/tunnel/constants.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/management-react-client.test.ts](packages/corsair/tests/management-react-client.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/tests/setup-jsdom-fetch.cjs](packages/corsair/tests/setup-jsdom-fetch.cjs)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/vercel/api.test.ts](packages/vercel/api.test.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose & Scope
This page provides a comprehensive onboarding reference for integrating the `corsair` package into your application. It details installation steps, environment configuration (`CORSAIR_KEK`), database migration and verification via `setupCorsair()` [packages/corsair/setup/index.ts:142](), client initialization using `createCorsair()` [packages/corsair/core/index.ts:51](), making your first typed API call, and connecting agents or webhooks via `processWebhook()` [packages/corsair/webhooks/index.ts:176]().

Sources: `packages/corsair/setup/index.ts:142-147](), `packages/corsair/core/index.ts:51-64`(), `packages/corsair/webhooks/index.ts:176-196`()

---

## Installation & Monorepo Packages

Install the core `corsair` package alongside any required provider plugin packages (such as `@corsair-dev/github`, `@corsair-dev/slack`, etc., chosen from the 400+ available plugins declared in `BaseProviders` [packages/corsair/core/constants.ts:15]()):

```bash
npm install corsair @corsair-dev/github @corsair-dev/slack
```

Sources: `packages/corsair/core/constants.ts:15-386`()

---

## Security Configuration (KEK & Envelope Encryption)

Corsair implements an envelope encryption scheme using AES-256-GCM. A root Key Encryption Key (`KEK`) is stored securely in environment variables and used to encrypt per-account Data Encryption Keys (`DEKs`) stored in the database.

1. Generate a 32-byte base64-encoded key.
2. Define it in your environment: `CORSAIR_KEK="your-generated-key"`.

| Encryption Component | Role | Code / Storage Location |
| :--- | :--- | :--- |
| **KEK** | Root encryption key | `process.env.CORSAIR_KEK` (Never persisted in DB) |
| **DEK** | Per-tenant/account encryption key | `corsair_accounts.dek` (Encrypted at rest) |

Sources: `packages/corsair/core/index.ts:81-89](), `packages/corsair/setup/index.ts:192-198`()

---

## Database Setup & Schema Verification

Corsair relies on a Kysely-backed persistence layer (`createCorsairDatabase`) requiring core tables (`corsair_integrations`, `corsair_accounts`, `corsair_entities`, `corsair_events`, `corsair_permissions`). You can initialize and verify your database programmatically using `setupCorsair()` [packages/corsair/setup/index.ts:142]().

**Database Setup Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["UserDatabaseSetup"]
        PluginList["ConfiguredPlugins"]
    end

    subgraph "Code Entity Space"
        SetupFn["setupCorsair()"]
        CheckTables["checkTables()"]
        EnsureDeks["ensurePluginRowsAndDeks()"]
        Backfill["backfill.config.ts"]
    end

    UserReq -.-> SetupFn
    PluginList -.-> SetupFn
    SetupFn --> CheckTables
    CheckTables --> EnsureDeks
    EnsureDeks --> Backfill

    style SetupFn stroke-width:4px
```
Sources: `packages/corsair/setup/index.ts:142-220]()

```typescript
import { createCorsair, setupCorsair } from 'corsair';
import { github } from '@corsair-dev/github';
import Database from 'better-sqlite3';

const db = new Database('corsair.db');

export const corsair = createCorsair({
    plugins: [github()],
    database: db,
    kek: process.env.CORSAIR_KEK!,
});

// Verify tables, provision integration rows and DEKs
await setupCorsair(corsair, { backfill: true });
```
Sources: `packages/corsair/setup/index.ts:142-147](), `demo/testing/src/server/corsair.ts:26-40`()

Sources: `packages/corsair/setup/index.ts:142-220](), `packages/corsair/core/index.ts:81-83`()

---

## Initializing the Client (`createCorsair`)

The `createCorsair()` [packages/corsair/core/index.ts:51]() factory builds either a `CorsairSingleTenantClient` or a `CorsairTenantWrapper` depending on whether `multiTenancy: true` is configured.

**System-to-Code Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        MultiTenantMode["MultiTenancyMode"]
        PluginDefinitions["PluginTreeArray"]
        EncKey["KeyEncryptionKey"]
    end

    subgraph "Code Entity Space"
        Factory["createCorsair()"]
        TenantWrap["withTenant(tenantId)"]
        ClientBuild["buildCorsairClient()"]
        DBLayer["createCorsairDatabase()"]
    end

    MultiTenantMode -.-> Factory
    PluginDefinitions -.-> Factory
    EncKey -.-> Factory

    Factory --> DBLayer
    Factory --> TenantWrap
    TenantWrap --> ClientBuild

    style Factory stroke-width:4px
```
Sources: `packages/corsair/core/index.ts:51-173](), `packages/corsair/core/client/index.ts:122-141`()

Sources: `packages/corsair/core/index.ts:51-173]()

---

## Making Your First API Call & Managing Auth

Once the client is initialized and credentials are configured via integration or account keys (`corsair.keys` [packages/corsair/core/index.ts:143]() or `tenant.github.keys` [packages/corsair/core/client/index.ts:172]()), you can invoke fully-typed endpoint functions bound via `bindEndpointsRecursively()` [packages/corsair/core/endpoints/bind.ts:87]().

```typescript
// Single-tenant or tenant-scoped execution
const tenant = corsair.withTenant('tenant_abc');

// Fully typed API call with Zod validation
const repos = await tenant.github.api.repositories.list({
    type: 'owner'
});

console.log(repos);
```
Sources: `packages/corsair/core/endpoints/bind.ts:87-150](), `packages/corsair/core/index.ts:122-141`()

Sources: `packages/corsair/core/endpoints/bind.ts:87-150](), `packages/corsair/core/client/index.ts:172-177`()

---

## Connecting an Agent & Handling Webhooks

To receive real-time webhook events from integrated services, route incoming HTTP requests through `processWebhook()` [packages/corsair/webhooks/index.ts:176](). This matches payload signatures, resolves tenant scoping, and invokes the correct plugin handler.

```typescript
import { processWebhook } from 'corsair';
import { corsair } from './corsair';

export async function POST(req: Request) {
    const result = await processWebhook(
        corsair,
        Object.fromEntries(req.headers),
        await req.text()
    );
    return new Response(JSON.stringify(result.response), { status: 200 });
}
```
Sources: `packages/corsair/webhooks/index.ts:176-196]()

---

# Page: Repository Structure & Monorepo Layout

# Repository Structure & Monorepo Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [adapters/langchain/package.json](adapters/langchain/package.json)
- [adapters/llamaindex/package.json](adapters/llamaindex/package.json)
- [adapters/mastra/package.json](adapters/mastra/package.json)
- [docs/changelog.mdx](docs/changelog.mdx)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/corsair/package.json](packages/corsair/package.json)
- [packages/corsair/tsup.config.ts](packages/corsair/tsup.config.ts)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/quaderno/package.json](packages/quaderno/package.json)
- [packages/servicenow/package.json](packages/servicenow/package.json)
- [packages/studio/package.json](packages/studio/package.json)
- [packages/tldv/package.json](packages/tldv/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/changelog-entries.json](scripts/changelog-entries.json)
- [www/.gitignore](www/.gitignore)
- [www/README.md](www/README.md)
- [www/components.json](www/components.json)
- [www/next-env.d.ts](www/next-env.d.ts)
- [www/postcss.config.mjs](www/postcss.config.mjs)
- [www/src/app/globals.css](www/src/app/globals.css)
- [www/tsconfig.json](www/tsconfig.json)

</details>



This page provides a comprehensive technical overview of the Corsair monorepo structure. Corsair is managed as a **pnpm workspace monorepo** (`pnpm@10.20.0`), utilizing a modular architecture that cleanly separates the core engine, a massive catalog of 400+ integration plugins, developer tooling (`cli`, `studio`, `mcp`, `ui`), framework adapters, and public-facing surfaces.

Sources: [packages/corsair/package.json:1-164](), [packages/cli/package.json:1-72]()

---

## Workspace Layout & Directory Architecture

The repository is organized into distinct functional domains, isolating redistributable packages, runtime binaries, adapters, and site applications.

### Monorepo Directory Map

| Path | Description | Key Contents |
|:---|:---|:---|
| `packages/corsair` | **The Core Library**. Engine, DB persistence, webhook dispatcher, and encryption. | `createCorsair`, `BaseProviders`, `Kysely` adapters, `tsup.config.ts` |
| `packages/` (400+ Plugins) | Individual plugin packages providing third-party API integrations. | `packages/github`, `packages/slack`, `packages/gmail`, etc. |
| `packages/cli` | Command-line interface for project scaffolding, auth, and schema validation. | `src/index.ts`, command definitions, `@clack/prompts` |
| `packages/mcp` | Model Context Protocol server exposing Corsair operations to AI agents. | Tool definition building, stdio/bin server endpoints |
| `packages/studio` | Local Vite web app and server handlers for inspecting instances. | Script, Chat, Database, and Operations dashboard pages |
| `packages/ui` | Plain-HTML and React UI helpers for permissions and connect flows. | Approval form snippets, component exports |
| `adapters/` | Framework tool providers bridging Corsair to agent ecosystems. | `adapters/mastra`, `adapters/langchain`, `adapters/llamaindex` |
| `clients/` | Multi-language SDKs for interacting with the Corsair Cloud API. | Go, Python, and Swift client SDK layouts |
| `demo/` | End-to-end testing applications and webhook simulation harnesses. | `demo/sdk/`, minimal servers, webhook test suites |
| `docs/` | Fumadocs-powered MDX documentation site. | `docs.json`, MDX content pipeline, API references |
| `explorer/` | Plugin catalog data and icon fetching pipeline. | `catalog.json`, per-plugin JSON specs, icon manifests |
| `www/` | Next.js marketing and open-source contributor portal. | OSS claim program, blog, landing page components |
| `scripts/` | Automation scripts for publishing, changelogs, and plugin gates. | `publish-changed.mjs`, `changelog-entries.json` |
| `frpc-*` Binaries | Platform-specific tunneling binaries for local webhook development. | `@corsair-dev/frpc-darwin-arm64`, `@corsair-dev/frpc-linux-x64` |

### Package Relationships & Dependency Flow

The following diagram illustrates how core packages, CLI tools, and agent adapters interact within the pnpm workspace:

**Monorepo Architecture and Package Dependencies**
```mermaid
graph TD
    subgraph "Consumer & Agent Space"
        [AgentApplication] --> ["@corsair-dev/mcp"]
        [WebServer] --> ["corsair"]
    end

    subgraph "Tooling & Studio Space"
        ["@corsair-dev/cli"] -- "scaffolds & executes" --> ["corsair"]
        ["@corsair-dev/studio"] -- "consumes inspect API" --> ["corsair"]
        ["@corsair-dev/mcp"] -- "wraps operations" --> ["corsair"]
    end

    subgraph "Framework Adapters Space"
        ["@corsair-dev/mastra"] -- "ToolProvider mapping" --> ["corsair"]
        ["@corsair-dev/langchain"] -- "Tool definition bridge" --> ["corsair"]
        ["@corsair-dev/llamaindex"] -- "Agent tool bindings" --> ["corsair"]
    end

    subgraph "Core & Plugin Registry"
        ["corsair"] --> [BaseProviders]
        [BaseProviders] --> [GitHubPlugin]
        [BaseProviders] --> [SlackPlugin]
        [BaseProviders] --> [GmailPlugin]
    end
```

Sources: [packages/corsair/package.json:1-164](), [packages/cli/package.json:1-72](), [packages/mcp/package.json:1-128](), [packages/studio/package.json:1-64](), [adapters/mastra/package.json:1-65]()

---

## Build System & Compilation (`tsup` & `tsconfig`)

The monorepo enforces strict type safety and uniform compiler options via shared base configurations and `tsup`-driven bundling.

### TypeScript Base Configuration
All packages extend `tsconfig.base.json`, ensuring uniform compiler flags such as `moduleResolution: "Bundler"` and `target: "ESNext"`. Solution-style project references ensure incremental builds across workspace packages.

### Dual-Target Build Configuration in `packages/corsair`
The core package uses `tsup` [packages/corsair/tsup.config.ts:3]() to produce both a Node.js server bundle and a dedicated browser/React client bundle. A custom esbuild plugin in `tsup.config.ts` [packages/corsair/tsup.config.ts:7-19]() processes and inlines `.yaml` plugin definitions directly into JavaScript objects at build time, eliminating runtime YAML parsing overhead.

**Build and Compilation Pipeline**
```mermaid
graph TD
    subgraph "Source Files"
        [index.ts] --> [tsupConfig]
        [client/react/index.ts] --> [tsupConfig]
        [PluginYamlFiles] --> [yamlPlugin]
    end

    subgraph "Esbuild Transformation"
        [yamlPlugin] -- "inlines parsed objects" --> [BundlerPass]
    end

    subgraph "Output Artifacts"
        [BundlerPass] -->|"platform: node, shims: true"| NodeDist["dist/*.js (Server SDK)"]
        [BundlerPass] -->|"platform: browser, shims: false"| BrowserDist["dist/client/react/index.js (React Client)"]
    end
```

Sources: [packages/corsair/tsup.config.ts:1-87](), [packages/corsair/package.json:84-95]()

---

## Plugin Ecosystem & Platform Binaries

### 400+ Plugin Packages
The monorepo houses over 400 specialized plugin packages under the workspace. Each plugin package exposes typed Zod schemas, endpoint definitions, and client handlers conforming to the `CorsairPlugin` interface.

### Tunneling Binaries (`frpc-*`)
To support local webhook development, Corsair integrates platform-specific `frpc` binaries via workspace optional dependencies:
- `@corsair-dev/frpc-darwin-arm64` [packages/corsair/package.json:103]()
- `@corsair-dev/frpc-darwin-x64` [packages/corsair/package.json:104]()
- `@corsair-dev/frpc-linux-arm64` [packages/corsair/package.json:105]()
- `@corsair-dev/frpc-linux-x64` [packages/corsair/package.json:106]()
- `@corsair-dev/frpc-win32-arm64` [packages/corsair/package.json:107]()
- `@corsair-dev/frpc-win32-x64` [packages/corsair/package.json:108]()

These binaries are resolved and set up post-installation via `scripts/postinstall-frpc.mjs` [packages/corsair/package.json:92]().

Sources: [packages/corsair/package.json:92-109]()

---

# Page: Core Architecture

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

# Page: createCorsair Factory & Client Types

# createCorsair Factory & Client Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minimal/.gitignore](demo/minimal/.gitignore)
- [demo/minimal/README.md](demo/minimal/README.md)
- [demo/minimal/corsair.ts](demo/minimal/corsair.ts)
- [demo/minimal/db.ts](demo/minimal/db.ts)
- [demo/minimal/oauth.ts](demo/minimal/oauth.ts)
- [demo/minimal/package.json](demo/minimal/package.json)
- [demo/minimal/tsconfig.json](demo/minimal/tsconfig.json)
- [demo/minimal/webhooks.ts](demo/minimal/webhooks.ts)
- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/app/api/auth/route.ts](demo/testing/src/app/api/auth/route.ts)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [packages/corsair/client/index.ts](packages/corsair/client/index.ts)
- [packages/corsair/client/types.ts](packages/corsair/client/types.ts)
- [packages/corsair/core.ts](packages/corsair/core.ts)
- [packages/corsair/core/auth/exchange.ts](packages/corsair/core/auth/exchange.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/connect/index.ts](packages/corsair/core/connect/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/management/adapters/express.ts](packages/corsair/core/management/adapters/express.ts)
- [packages/corsair/core/management/adapters/fastify.ts](packages/corsair/core/management/adapters/fastify.ts)
- [packages/corsair/core/management/adapters/hono.ts](packages/corsair/core/management/adapters/hono.ts)
- [packages/corsair/core/management/adapters/index.ts](packages/corsair/core/management/adapters/index.ts)
- [packages/corsair/core/management/adapters/next.ts](packages/corsair/core/management/adapters/next.ts)
- [packages/corsair/core/management/adapters/node-request.ts](packages/corsair/core/management/adapters/node-request.ts)
- [packages/corsair/core/management/adapters/node.ts](packages/corsair/core/management/adapters/node.ts)
- [packages/corsair/core/management/adapters/web.ts](packages/corsair/core/management/adapters/web.ts)
- [packages/corsair/core/management/body-limit.ts](packages/corsair/core/management/body-limit.ts)
- [packages/corsair/core/management/handler.ts](packages/corsair/core/management/handler.ts)
- [packages/corsair/core/management/index.ts](packages/corsair/core/management/index.ts)
- [packages/corsair/core/management/operations.ts](packages/corsair/core/management/operations.ts)
- [packages/corsair/core/management/types.ts](packages/corsair/core/management/types.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/oauth.ts](packages/corsair/oauth.ts)
- [packages/corsair/oauth/index.ts](packages/corsair/oauth/index.ts)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/management-adapters.test.ts](packages/corsair/tests/management-adapters.test.ts)
- [packages/corsair/tests/management-client.test.ts](packages/corsair/tests/management-client.test.ts)
- [packages/corsair/tests/management-connect.test.ts](packages/corsair/tests/management-connect.test.ts)
- [packages/corsair/tests/management-handler.test.ts](packages/corsair/tests/management-handler.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/tests/token-exchange-parse.test.ts](packages/corsair/tests/token-exchange-parse.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

This page covers the core initialization architecture of Corsair, focusing on the `createCorsair()` factory function, the structural distinction between single-tenant clients and multi-tenant wrappers, the `.withTenant()` tenant scoping mechanism, `buildCorsairClient`, core namespaces (`api`, `db`, `management`, `keys`), and dynamic plugin assembly.

Sources: [packages/corsair/core/index.ts:1-173](), [packages/corsair/core/client/index.ts:1-198]()

---

## The `createCorsair()` Factory

The `createCorsair()` function serves as the primary initialization entry point for Corsair integrations [packages/corsair/core/index.ts:44-73](). It accepts a configuration object containing plugins, an optional database connection, an encryption key (`kek`), and multi-tenancy settings.

Depending on whether `multiTenancy: true` is supplied in the configuration object, the factory returns either a `CorsairTenantWrapper` or a `CorsairSingleTenantClient` [packages/corsair/core/index.ts:51-63]().

### Initialization Pipeline

When `createCorsair()` executes, it performs the following steps:
1. **Cloud Routing Check**: Verifies if the configuration targets a hosted Corsair Cloud instance via a `ck_cloud_` API key, dispatching to `buildCloudCorsair()` if matched [packages/corsair/core/index.ts:74-79]().
2. **Database Initialization**: Instantiates a Kysely-based database wrapper via `createCorsairDatabase()` if a database instance is provided [packages/corsair/core/index.ts:81-83]().
3. **Integration-Level Keys**: Builds the `keys` namespace for shared integration secrets using `buildIntegrationKeys()`, or wraps it in a missing-configuration proxy if credentials are absent [packages/corsair/core/index.ts:95-101]().
4. **Namespace Assembly**: Constructs the system-level `permissions` and `manage` namespaces [packages/corsair/core/index.ts:116-117]().

"createCorsair Factory Initialization Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Configure Plugins and Database"]
        B["Check Multi-Tenancy Flag"]
    end

    subgraph "Code Entity Space"
        Config["CorsairIntegration&lt;Plugins&gt;"]
        Factory["createCorsair()"]
        Cloud["buildCloudCorsair()"]
        DB["createCorsairDatabase()"]
        Keys["buildIntegrationKeys()"]
        Perm["buildPermissionsNamespace()"]
        Manage["buildManagementNamespace()"]
    end

    A --> Config
    Config --> Factory
    Factory --> B
    B -- "ck_cloud_" --> Cloud
    Factory --> DB
    Factory --> Keys
    Factory --> Perm
    Factory --> Manage
```
Sources: [packages/corsair/core/index.ts:51-118]()

---

## Single-Tenant Client vs. Tenant Wrapper (`withTenant()`)

Corsair supports two operational paradigms to match application architectures:

### 1. Single-Tenant Mode (`multiTenancy: false` or omitted)
The returned client provides direct access to plugin APIs, account-level keys, database entity operations, and integration-level configuration [packages/corsair/core/index.ts:61-64]().
* **Access Pattern**: `corsair.<plugin>.api.<operation>()`
* **Account Keys**: `corsair.<plugin>.keys.<method>()`
* **Implementation**: Built with `tenantId: undefined` via `buildCorsairClient()` [packages/corsair/core/index.ts:153-162]()

### 2. Multi-Tenant Mode (`multiTenancy: true`)
The root instance restricts direct plugin access, exposing only integration-level `keys`, system `permissions`, the `manage` namespace, and the `.withTenant(tenantId)` scoping function [packages/corsair/core/index.ts:51-54](), [packages/corsair/core/index.ts:119-150]().
* **Access Pattern**: `corsair.withTenant(tenantId).<plugin>.api.<operation>()`
* **Tenant Scoping**: Validates that `tenantId` is a non-empty string before instantiating a scoped client [packages/corsair/core/index.ts:122-127]()
* **Isolation**: Automatically scopes all database queries and execution contexts to the specified `tenantId` [packages/corsair/core/index.ts:128-141]()

| Operational Aspect | Single-Tenant Client (`CorsairSingleTenantClient`) | Multi-Tenant Wrapper (`CorsairTenantWrapper`) |
| :--- | :--- | :--- |
| **Plugin API Access** | `corsair.pluginName.api` | `corsair.withTenant(id).pluginName.api` |
| **Integration Keys** | `corsair.keys` | `corsair.keys` |
| **Account Keys** | `corsair.pluginName.keys` | `corsair.withTenant(id).pluginName.keys` |
| **Database Scoping** | Global / Unscoped | Scoped by `tenant_id` |

Sources: [packages/corsair/core/index.ts:51-64](), [packages/corsair/core/index.ts:119-173]()

---

## Runtime Client Assembly & Namespaces

The core function responsible for generating a tenant-scoped client instance is `buildCorsairClient()` [packages/corsair/core/client/index.ts:220-270](). It iterates through the provided array of `CorsairPlugin` definitions and constructs a nested namespace object for each plugin.

### Plugin Namespace Structure
Each plugin exposes several standard sub-namespaces on the client:
* **`api`**: Bound endpoint trees where raw plugin functions are wrapped with permission checks, rate limiting, and error handlers via `bindEndpointsRecursively()` [packages/corsair/core/endpoints/bind.ts:87-138]()
* **`db`**: Kysely-backed entity clients (`PluginEntityClient`) for direct structured table access based on the plugin's Zod schema definitions [packages/corsair/core/client/index.ts:62-66]()
* **`webhooks`**: Bound webhook trees enabling event matching and verification [packages/corsair/core/client/index.ts:151-166]()
* **`keys`**: Account-level key managers (`AccountKeyManagerFor`) for managing per-tenant credentials like OAuth tokens or API keys [packages/corsair/core/client/index.ts:172-177]()

### System Namespaces
In addition to plugin namespaces, the client exposes top-level system namespaces:
* **`keys`**: Integration-level key manager [packages/corsair/core/index.ts:95-101]()
* **`permissions`**: Operations for inspecting and approving pending permission requests [packages/corsair/core/index.ts:116]()
* **`manage`**: Management API operations for health checks, tenant provisioning, and runtime introspection [packages/corsair/core/index.ts:117]()

"Runtime Client Namespace Assembly"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Array Configuration"]
        B["Tenant Context Binding"]
    end

    subgraph "Code Entity Space"
        Client["buildCorsairClient()"]
        BindEP["bindEndpointsRecursively()"]
        EntityClient["createKyselyEntityClient()"]
        KeyMgr["createAccountKeyManager()"]
        NS["Plugin Namespace"]
        API["api Namespace"]
        DB["db Namespace"]
        Keys["keys Namespace"]
    end

    A --> Client
    Client --> B
    B --> BindEP
    B --> EntityClient
    B --> KeyMgr
    BindEP --> API
    EntityClient --> DB
    KeyMgr --> Keys
    API --> NS
    DB --> NS
    Keys --> NS
```
Sources: [packages/corsair/core/client/index.ts:1-270](), [packages/corsair/core/endpoints/bind.ts:87-138]()

---

## The `CORSAIR_INTERNAL` Symbol

To support developer tooling, the CLI, and local Studio dashboards without polluting public APIs, instances created by `createCorsair()` embed an internal configuration object accessed via the `CORSAIR_INTERNAL` symbol [packages/corsair/core/index.ts:27-38]().

This symbol exposes `CorsairInternalConfig`, containing:
* The active array of `plugins` [packages/corsair/core/index.ts:30]()
* The resolved Kysely `database` instance [packages/corsair/core/index.ts:31]()
* The Key Encryption Key (`kek`) [packages/corsair/core/index.ts:32]()
* Multi-tenancy flags and permission configurations [packages/corsair/core/index.ts:33-36]()

Sources: [packages/corsair/core/index.ts:27-38](), [packages/corsair/core/index.ts:168]()

---

# Page: Plugin Definition Interface

# Plugin Definition Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/catalog-bot.yml](.github/workflows/catalog-bot.yml)
- [.github/workflows/catalog-hub-sync.yml](.github/workflows/catalog-hub-sync.yml)
- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [explorer/README.md](explorer/README.md)
- [explorer/package.json](explorer/package.json)
- [explorer/pnpm-lock.yaml](explorer/pnpm-lock.yaml)
- [explorer/pnpm-workspace.yaml](explorer/pnpm-workspace.yaml)
- [explorer/src/catalog.ts](explorer/src/catalog.ts)
- [explorer/src/cli.ts](explorer/src/cli.ts)
- [explorer/src/index.ts](explorer/src/index.ts)
- [explorer/src/server.ts](explorer/src/server.ts)
- [explorer/src/types.ts](explorer/src/types.ts)
- [explorer/tsconfig.build.json](explorer/tsconfig.build.json)
- [packages/corsair/core.ts](packages/corsair/core.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/inspect/index.ts](packages/corsair/core/inspect/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/inspect-job-meta.test.ts](packages/corsair/tests/inspect-job-meta.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/mcp/src/core/adapters.ts](packages/mcp/src/core/adapters.ts)
- [packages/mcp/src/core/tools.ts](packages/mcp/src/core/tools.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/build-explorer-catalog.ts](scripts/build-explorer-catalog.ts)
- [scripts/bump-updated-package-patches.mjs](scripts/bump-updated-package-patches.mjs)
- [scripts/catalog-bot.mjs](scripts/catalog-bot.mjs)
- [scripts/catalog-bot.test.mjs](scripts/catalog-bot.test.mjs)
- [scripts/import-plugin-icon.ts](scripts/import-plugin-icon.ts)
- [scripts/plugin-icon-sources/README.md](scripts/plugin-icon-sources/README.md)

</details>



The `CorsairPlugin` interface is the core contract for extending Corsair's capabilities. It defines how a service integration is structured, including its API endpoints, webhook handlers, database schema, authentication requirements, and security metadata. Plugins are registered during the `createCorsair` factory call and are subsequently transformed into a typed, namespaced client.

## The CorsairPlugin Object Shape

A plugin is defined as a generic object that encapsulates all logic and metadata for a specific service (e.g., GitHub, Slack).

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | The unique identifier for the plugin (e.g., `'github'`). This becomes the top-level key in the Corsair client. |
| `endpoints` | `EndpointTree` | A nested object containing the raw implementation of API calls. |
| `webhooks` | `WebhookTree` | A nested object containing `match` and `handler` functions for incoming events. |
| `schema` | `CorsairPluginSchema` | Zod-based definitions for plugin-specific database entities. |
| `keyBuilder` | `CorsairKeyBuilderBase` | An optional function to derive custom keys from the context for caching or identification. |
| `authConfig` | `PluginAuthConfig` | Defines the specific credential fields required (e.g., `api_key`, `client_id`). |
| `endpointMeta` | `PluginEndpointMeta` | Metadata for each endpoint, including `riskLevel` and `description`. |
| `oauthConfig` | `OAuthConfig` | Configuration for OAuth 2.0 flows, including authorize and token URLs. |
| `errorHandlers` | `CorsairErrorHandler` | Plugin-specific logic for matching errors and determining retry strategies. |

Sources: [packages/corsair/core/plugins/index.ts:1-174](), [packages/corsair/core/endpoints/bind.ts:87-138]()

## Data Flow: From Definition to Bound Client

When `createCorsair` is invoked, the provided plugins undergo a binding process. Raw endpoint functions are wrapped with internal middleware that handles authentication, permission checks, and error retries.

### Entity Relationship Diagram
The following diagram illustrates how the `CorsairPlugin` definition is consumed by the `createCorsair` factory to produce the `CorsairClient`.

Title: "Plugin Registration and Binding Flow"
```mermaid
graph TD
    subgraph "Plugin Definition Space"
        P["CorsairPlugin"]
        P --> ID["id: 'github'"]
        P --> ET["endpoints: EndpointTree"]
        P --> WT["webhooks: WebhookTree"]
        P --> EM["endpointMeta: Record<string, EndpointMetaEntry>"]
    end

    subgraph "Factory Logic (createCorsair)"
        CC["createCorsair()"]
        BE["bindEndpointsRecursively()"]
        BW["bindWebhooksRecursively()"]
    end

    subgraph "Code Entity Space (Runtime Client)"
        Client["CorsairClient"]
        Client --> GNS["github (Namespace)"]
        GNS --> API["api (BoundEndpointTree)"]
        GNS --> WH["webhooks (BoundWebhookTree)"]
        GNS --> KEYS["keys (AccountKeyManager)"]
    end

    P -- "Passed to" --> CC
    CC -- "Calls" --> BE
    CC -- "Calls" --> BW
    BE -- "Produces" --> API
    BW -- "Produces" --> WH
```
Sources: [packages/corsair/core/index.ts:51-173](), [packages/corsair/core/client/index.ts:140-180](), [packages/corsair/core/endpoints/bind.ts:87-138](), [packages/corsair/core/webhooks/bind.ts:1-50]()

## Key Components

### 1. Endpoints (`EndpointTree`)
Endpoints are defined in a tree structure, allowing for tRPC-style nesting (e.g., `github.api.repositories.get`). Each endpoint is a `CorsairEndpoint` function receiving a `CorsairContext` and caller-supplied `args`.

- **Context Injection**: Every call is injected with a `database` adapter and a reference to other `endpoints` within the same plugin, enabling cross-endpoint calls.
- **Binding**: `bindEndpointsRecursively` wraps these functions to inject the `key` (via `keyBuilder`) and enforce `permissionsConfig`.

Sources: [packages/corsair/core/endpoints/index.ts:1-60](), [packages/corsair/core/endpoints/bind.ts:87-138]()

### 2. Permission Metadata (`endpointMeta`)
The `endpointMeta` field maps dot-notation paths to `EndpointMetaEntry` objects. This metadata drives the human-in-the-loop permission system.

- **Risk Levels**: Every endpoint is assigned a `riskLevel` (`read`, `write`, or `destructive`).
- **Policy Resolution**: The `evaluatePermission` function compares the `PermissionMode` (e.g., `strict`) against the endpoint's `riskLevel` to determine if the call is allowed, denied, or requires approval.

| Risk Level | Open | Cautious | Strict | Readonly |
| :--- | :--- | :--- | :--- | :--- |
| `read` | allow | allow | allow | allow |
| `write` | allow | allow | require_approval | deny |
| `destructive` | allow | require_approval | deny | deny |

Sources: [packages/corsair/core/plugins/index.ts:37-61](), [packages/corsair/core/endpoints/bind.ts:150-177]()

### 3. Database Schema (`CorsairPluginSchema`)
Plugins can define custom data structures that are automatically scoped to the user's account. These are stored in the `corsair_entities` table.

- **Entity Scoping**: Entities are identified by `entity_id` and `entity_type`.
- **Typed Access**: The `InferPluginEntities` type helper ensures that `client.<plugin>.db.<entity>` provides a fully typed Kysely-based ORM interface.

Sources: [packages/corsair/core/client/index.ts:62-68](), [packages/corsair/db/kysely/orm.ts:1-50]()

### 4. Authentication Configuration (`authConfig`)
The `authConfig` defines the credentials required for the plugin. It works alongside `AuthTypes` (`oauth_2`, `api_key`, `bot_token`).

- **Integration Keys**: Shared secrets like `client_id` and `client_secret`.
- **Account Keys**: Per-tenant secrets like `access_token` or `api_key`.
- **Key Managers**: Corsair generates `IntegrationKeyManager` and `AccountKeyManager` instances that provide encrypted access to these fields.

Sources: [packages/corsair/core/client/index.ts:167-198](), [packages/corsair/core/auth/key-manager.ts:1-50]()

## Implementation Details: Endpoint Binding

The `bindEndpointsRecursively` function is responsible for transforming the raw `EndpointTree` into the executable `BoundEndpointTree`.

Title: "Endpoint Execution Middleware Wrapper"
```mermaid
sequenceDiagram
    participant User as Caller
    participant BE as BoundEndpointFn
    participant PG as Permission Guard
    participant EH as Error Handler
    participant EP as Raw Endpoint Function

    User->>BE: call(args)
    BE->>PG: enforcePermission(riskLevel, mode)
    alt is require_approval
        PG-->>BE: return 'blocked' (save pending record)
        BE-->>User: return null / Review URL
    else is allowed
        PG->>BE: continue
        BE->>EP: execute(ctx, args)
        EP-->>BE: throw Error
        BE->>EH: handleCorsairError(error)
        EH-->>BE: retryStrategy (e.g. exponential_backoff)
        BE->>EP: retry execute(...)
        EP-->>BE: result
        BE-->>User: result
    end
```
Sources: [packages/corsair/core/endpoints/bind.ts:87-177]()

## Registration in Providers

Plugins are registered centrally via `BaseProviders` defined in [packages/corsair/core/constants.ts:15-386](), which list all supported third-party integration strings (such as `'ably'`, `'github'`, `'slack'`, etc.). When a user creates a Corsair instance, they pass an array of these plugin definitions to the `plugins` field of the configuration.

```typescript
const corsair = createCorsair({
  plugins: [github({...}), slack({...})],
  database: myDb,
  kek: process.env.CORSAIR_KEK
});
```

The `createCorsair` function uses type intersection helpers to merge the unique namespaces of each plugin into a single, cohesive TypeScript client interface.

Sources: [packages/corsair/core/constants.ts:15-386](), [packages/corsair/core/index.ts:51-73](), [packages/corsair/core/client/index.ts:140-198]()

---

# Page: Endpoint Binding, Retries & Error Handling

# Endpoint Binding, Retries & Error Handling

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
- [packages/corsair/tests/error-handlers.test.ts](packages/corsair/tests/error-handlers.test.ts)
- [packages/corsair/tests/hooks.test.ts](packages/corsair/tests/hooks.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/tests/slack-rate-limit-integration.test.ts](packages/corsair/tests/slack-rate-limit-integration.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This section details the internal mechanics of how raw plugin functions are transformed into a typed, guarded, and resilient API. It covers the recursive binding process via `bindEndpointsRecursively`, the injection of the `CorsairContext`, permission and readonly guards, retry strategies, and the hierarchical error-handler resolution.

## Endpoint Binding Process

The `bindEndpointsRecursively` function (defined in `packages/corsair/core/endpoints/bind.ts`) is the core engine that assembles the `CorsairClient` [packages/corsair/core/endpoints/bind.ts:87-138](). It traverses the `EndpointTree` provided by each plugin and wraps every endpoint function in a series of interceptors and execution wrappers:

1.  **Readonly Scope Guard**: Asserts whether the active execution scope permits mutations before executing [packages/corsair/core/endpoints/bind.ts:152-160]().
2.  **Permission Guard**: Evaluates policies based on active permission modes and endpoint risk levels [packages/corsair/core/endpoints/bind.ts:161-177]().
3.  **Context Injection**: Injects the `CorsairContext` containing database handles, tenant identifiers, and generated keys.
4.  **Hooks**: Executes configured `before` and `after` hooks [packages/corsair/core/endpoints/bind.ts:141-146]().
5.  **Retry & Error Handling**: Wraps the execution in a retry loop governed by the error-handler hierarchy [packages/corsair/core/endpoints/bind.ts:149-150]().

### Data Flow: Natural Language to Code Entity Mapping

The following diagram associates natural language concepts with their corresponding code entities during the endpoint binding and execution lifecycle.

**Endpoint Binding & Execution Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Plugin["Plugin Definition"]
        NL_Perm["Permission Mode & Risk Level"]
        NL_Retry["Retry Strategy & Backoff"]
    end

    subgraph "Code Entity Space"
        CE_Bind["bindEndpointsRecursively() (packages/corsair/core/endpoints/bind.ts)"]
        CE_Guard["enforcePermission() / assertReadonlyAllowed() (packages/corsair/core/permissions/index.ts)"]
        CE_Error["handleCorsairError() (packages/corsair/core/errors/handler.ts)"]
    end

    NL_Plugin --> CE_Bind
    NL_Perm --> CE_Guard
    NL_Retry --> CE_Error
    CE_Bind --> CE_Guard
    CE_Guard --> CE_Error
```
Sources: [packages/corsair/core/endpoints/bind.ts:87-177](), [packages/corsair/core/plugins/index.ts:37-108]()

Sources: [packages/corsair/core/endpoints/bind.ts:87-138]()

## Permission Guards & Readonly Scopes

Every bound endpoint is intercepted by permission evaluation logic before reaching the underlying transport [packages/corsair/core/endpoints/bind.ts:152-177](). 

- **Readonly Guard (`assertReadonlyAllowed`)**: Checked ahead of permission policies. When an execution runs inside `runReadonly()`, any operation mapped to a non-`read` risk level throws immediately [packages/corsair/core/endpoints/bind.ts:152-160]().
- **Risk Levels (`EndpointRiskLevel`)**: Classified in `endpointMeta` as `read`, `write`, or `destructive` [packages/corsair/core/plugins/index.ts:37-43]().
- **Policies**: Determined by combining the root/plugin `PermissionMode` (`open`, `cautious`, `strict`, `readonly`) with per-endpoint overrides, resulting in `allow`, `deny`, or `require_approval` [packages/corsair/core/plugins/index.ts:45-63]().

Sources: [packages/corsair/core/endpoints/bind.ts:152-177](), [packages/corsair/core/plugins/index.ts:37-63]()

## The CorsairContext & Key Builders

Every endpoint receives a `CorsairContext` instance as part of its invocation context. This structure provides access to database persistence layers, multi-tenant scopes, and provider credentials resolved dynamically through the plugin's `keyBuilder` [packages/corsair/core/endpoints/bind.ts:87-138]().

```ts
export type CorsairContext = {
  db: CorsairDatabase | undefined;
  tenantId: string | undefined;
  key: string | undefined;
};
```

Sources: [packages/corsair/core/endpoints/bind.ts:87-138](), [packages/corsair/core/client/index.ts:1-52]()

## Error Handling Hierarchy & Retry Strategies

Corsair implements a hierarchical error-handling system. When an endpoint throws an exception, `handleCorsairError` searches for a matching handler in the following priority order:
1.  **Plugin-specific error handlers**: Defined via plugin configuration options.
2.  **Global error handlers**: Provided in `createCorsair` configuration [packages/corsair/core/index.ts:51-73]().
3.  **Default handlers**: Internal system fallbacks.

### Retry Flow & Strategy Mapping

The error handler returns a `RetryStrategy` configuration containing backoff parameters and maximum attempt limits.

**Error Routing & Retry Flow**
```mermaid
graph TD
    subgraph "Execution Layer"
        EX["boundFn() (packages/corsair/core/endpoints/bind.ts)"]
    end

    subgraph "Error Resolution"
        HE["handleCorsairError() (packages/corsair/core/errors/handler.ts)"]
    end

    subgraph "Strategy Options"
        EB["exponential_backoff_jitter"]
        L1["linear_1s"]
        HA["headersRetryAfterMs"]
    end

    EX -- "Throws Error" --> HE
    HE -- "Plugin Handler" --> HE
    HE -- "Global Handler" --> HE
    HE -- "Default Fallback" --> HE
    HE -- "Returns Strategy" --> EB
    HE -- "Returns Strategy" --> L1
    HE -- "Returns Strategy" --> HA
    EB -- "Retries Execution" --> EX
```
Sources: [packages/corsair/core/endpoints/bind.ts:149-150](), [packages/corsair/core/errors/handler.ts:1-50]()

Sources: [packages/corsair/core/endpoints/bind.ts:149-150](), [packages/corsair/core/index.ts:51-73]()

## Permission Execution & Resumption

When an endpoint policy resolves to `require_approval`, a pending permission record is persisted to the database (`corsair_permissions`), suspending immediate execution and returning a review identifier [packages/corsair/core/endpoints/bind.ts:161-177]().

The `executePermission` function resumes this suspended flow:
1.  **Lookup**: Retrieves the pending record by its verification token.
2.  **Tenant Scoping**: Initializes the appropriate tenant context (`withTenant`) if multi-tenancy is active.
3.  **Path Resolution**: Traverses the endpoint tree using the stored dot-notation path.
4.  **Execution**: Invokes the underlying endpoint function with the frozen arguments, updating the permission lifecycle status to `completed` upon success [packages/corsair/index.ts:105-106]().

Sources: [packages/corsair/core/endpoints/bind.ts:161-177](), [packages/corsair/index.ts:105-106]()

---

# Page: Webhook System

# Webhook System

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
- [packages/gitlab/webhooks/types.test.ts](packages/gitlab/webhooks/types.test.ts)
- [packages/gitlab/webhooks/types.ts](packages/gitlab/webhooks/types.ts)
- [packages/outlook/webhooks/contacts.ts](packages/outlook/webhooks/contacts.ts)
- [packages/outlook/webhooks/events.ts](packages/outlook/webhooks/events.ts)
- [packages/outlook/webhooks/messages.ts](packages/outlook/webhooks/messages.ts)
- [packages/outlook/webhooks/types.test.ts](packages/outlook/webhooks/types.test.ts)
- [packages/outlook/webhooks/types.ts](packages/outlook/webhooks/types.ts)
- [packages/outlook/webhooks/verify-client-state.test.ts](packages/outlook/webhooks/verify-client-state.test.ts)
- [packages/teams/webhooks/channel.ts](packages/teams/webhooks/channel.ts)
- [packages/teams/webhooks/chat.ts](packages/teams/webhooks/chat.ts)
- [packages/teams/webhooks/member.ts](packages/teams/webhooks/member.ts)
- [packages/teams/webhooks/message.ts](packages/teams/webhooks/message.ts)
- [packages/teams/webhooks/types.test.ts](packages/teams/webhooks/types.test.ts)
- [packages/teams/webhooks/types.ts](packages/teams/webhooks/types.ts)
- [packages/teams/webhooks/verify-client-state.test.ts](packages/teams/webhooks/verify-client-state.test.ts)
- [packages/telegram/jest.config.cjs](packages/telegram/jest.config.cjs)
- [packages/telegram/webhooks/types.ts](packages/telegram/webhooks/types.ts)
- [packages/telegram/webhooks/webhooks.test.ts](packages/telegram/webhooks/webhooks.test.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Corsair Webhook System provides a unified interface for receiving, routing, and processing asynchronous events from external platforms (e.g., GitHub, Telegram, Microsoft Teams, Outlook, Spotify, GitLab, Google). It handles the complexities of multi-tenancy, request body reconstruction for specific providers, fast-path plugin filtering, and recursive matching across nested plugin webhook trees.

## Webhook Processing Flow

The entry point for all incoming webhooks is `processWebhook()`. This function orchestrates the transformation of raw HTTP data into a structured `WebhookFilterResult`.

### 1. Request Normalization
When a webhook arrives, `processWebhook()` performs several normalization steps:
*   **Header Normalization**: All incoming HTTP headers are converted to lowercase keys using `normalizeHeaders()` to ensure consistent lookups [packages/corsair/webhooks/index.ts:111-118]().
*   **Body Parsing**: If the body is a string, it is parsed as JSON [packages/corsair/webhooks/index.ts:198-199]().
*   **Google Channel Reconstruction**: For Google services (Drive, Gmail) that send empty bodies with metadata in headers, `buildGoogleChannelBody()` reconstructs a synthetic body containing `resourceId`, `channelId`, and `resourceUri` [packages/corsair/webhooks/index.ts:121-148]().

### 2. Tenant Scoping and Resolution
Corsair supports multi-tenancy out of the box. The system can inspect query parameters or tenant links to resolve the target account and tenant ID using `matchWebhookPluginAndTenant()` or `resolveTenantFromWebhookLink()` [packages/corsair/index.ts:83-86](), [packages/corsair/index.ts:121-126]().

### 3. Fast-Path Rejection
To optimize performance, plugins can define a `pluginWebhookMatcher`. This is a top-level function that allows a plugin to quickly reject a request (e.g., by checking for a specific signature header) without iterating through its entire webhook tree [packages/corsair/webhooks/index.ts:40-41](), [packages/corsair/webhooks/index.ts:222-228]().

### 4. Recursive Matching
If a plugin is not rejected by the fast-path matcher, the system calls `findMatchingWebhook()`. This function recursively traverses the `BoundWebhookTree` [packages/corsair/webhooks/index.ts:83-106]().

### Webhook Matching Logic

| Component | Entity Name | Role |
| :--- | :--- | :--- |
| **Matcher** | `CorsairWebhookMatcher` | A synchronous function `(request: RawWebhookRequest) => boolean` [packages/corsair/core/webhooks/index.ts:63](). |
| **Handler** | `CorsairWebhookHandler` | An asynchronous function that processes the event and returns a `WebhookResponse` [packages/corsair/core/webhooks/index.ts:81-88](). |
| **Tree** | `WebhookTree` | A nested structure of matchers and handlers, similar to a router [packages/corsair/core/webhooks/index.ts:137-139](). |

Sources: [packages/corsair/webhooks/index.ts:176-230](), [packages/corsair/core/webhooks/index.ts:11-30](), [packages/corsair/core/webhooks/index.ts:137-139]()

## System Architecture Diagram

The following diagram bridges the natural language concept of a "Webhook Request" to the specific code entities involved in its lifecycle.

### Webhook Data Flow
```mermaid
graph TD
    subgraph "HTTP Entry"
        A["HTTP Request"] --> B["processWebhook()"]
    end

    subgraph "Normalization Space"
        B --> C["normalizeHeaders()"]
        B --> D["buildGoogleChannelBody()"]
        C & D --> E["RawWebhookRequest"]
    end

    subgraph "Routing Space"
        E --> F["pluginWebhookMatcher()"]
        F -- "Match" --> G["findMatchingWebhook()"]
        G -- "Recursive Search" --> H["BoundWebhookTree"]
        H -- "Match Found" --> I["BoundWebhook.handler()"]
    end

    subgraph "Response Space"
        I --> J["WebhookResponse"]
        J --> K["WebhookFilterResult"]
    end
```
Sources: [packages/corsair/webhooks/index.ts:176-240](), [packages/corsair/core/webhooks/index.ts:11-30](), [packages/corsair/core/webhooks/index.ts:151-158]()

## BoundWebhookTree Recursive Matching

The `findMatchingWebhook` function is the core of the routing logic. It allows plugins to organize webhooks into logical groups (e.g., `github.issues.opened`, `github.pull_request.merged`).

*   **Leaf Nodes**: If an object in the tree satisfies `isBoundWebhook` (contains `match` and `handler`), the `match()` function is executed against the `RawWebhookRequest` [packages/corsair/webhooks/index.ts:60-69](), [packages/corsair/webhooks/index.ts:88-93]().
*   **Branches**: If a node is a nested object, the function recurses, appending the current key to the `path` array to maintain the dot-notation action name [packages/corsair/webhooks/index.ts:94-104]().

### Path Construction
The "action" returned in the final result is a dot-delimited string (e.g., `channels.created`) derived from the keys in the `WebhookTree` [packages/corsair/webhooks/index.ts:22-33]().

Sources: [packages/corsair/webhooks/index.ts:57-69](), [packages/corsair/webhooks/index.ts:83-106]()

## WebhookFilterResult and Response Shape

The output of `processWebhook` is a `WebhookFilterResult`. This object provides the calling application with everything needed to respond to the external provider.

### Result Structure
| Field | Type | Description |
| :--- | :--- | :--- |
| `plugin` | `string \| null` | The ID of the matching plugin (e.g., 'slack', 'github') [packages/corsair/webhooks/index.ts:22-24](). |
| `action` | `string \| null` | The dot-notation path to the handler [packages/corsair/webhooks/index.ts:25-26](). |
| `body` | `unknown` | The normalized/parsed request body [packages/corsair/webhooks/index.ts:27-28](). |
| `response` | `WebhookResponse` | The return value from the handler, containing success status and data [packages/corsair/webhooks/index.ts:29-30](). |
| `responseHeaders` | `Record<string, string>` | Headers that **must** be sent back to the provider (critical for handshakes like Asana's `X-Hook-Secret`) [packages/corsair/webhooks/index.ts:31-33](). |

### WebhookResponse Logic
Handlers return a `WebhookResponse`. If a handler requires a specific challenge-response (like Slack's `url_verification` or service-specific handshakes), it populates the appropriate response parameters [packages/corsair/core/webhooks/index.ts:36-51]().

Sources: [packages/corsair/webhooks/index.ts:21-33](), [packages/corsair/core/webhooks/index.ts:36-51]()

## Per-Plugin Webhook Modules

Corsair supports hundreds of providers, each packing dedicated webhook submodules for parsing provider-specific headers, verifying signatures, and normalizing payloads. Notable plugin webhook modules include:

*   **GitHub**: Parses push events, pull requests, issues, and performs HMAC-SHA256 signature verification via `X-Hub-Signature-256`.
*   **Telegram**: Handles incoming bot updates and message callbacks (`packages/telegram/webhooks/webhooks.test.ts`() / `packages/telegram/webhooks/types.ts`()).
*   **Microsoft Teams**: Normalizes chat, channel, member, and message events (`packages/teams/webhooks/message.ts`(), `packages/teams/webhooks/channel.ts`()).
*   **Outlook**: Manages message, calendar event, and contact sync notifications (`packages/outlook/webhooks/messages.ts`(), `packages/outlook/webhooks/events.ts`()).
*   **Spotify**: Processes playlist modifications and playback state updates.
*   **GitLab**: Decodes push hooks, merge request events, and pipeline webhooks (`packages/gitlab/webhooks/types.ts`()).

Sources: [packages/telegram/webhooks/webhooks.test.ts](), [packages/teams/webhooks/message.ts](), [packages/outlook/webhooks/messages.ts](), [packages/gitlab/webhooks/types.ts]()

## Implementation Mapping

This diagram maps the logical components of the Webhook System to their specific TypeScript interfaces and classes.

### Code Entity Mapping
```mermaid
classDiagram
    class RawWebhookRequest {
        +headers: Record
        +body: unknown
    }
    class WebhookRequest {
        +payload: TPayload
        +headers: Record
        +rawBody: string
    }
    class WebhookResponse {
        +success: boolean
        +corsairEntityId: string
        +returnToSender: Record
        +responseHeaders: Record
    }
    class CorsairWebhook {
        +match: CorsairWebhookMatcher
        +handler: CorsairWebhookHandler
    }
    class WebhookFilterResult {
        +plugin: string
        +action: string
        +response: WebhookResponse
    }

    RawWebhookRequest --|> WebhookRequest : "Processed into"
    CorsairWebhook ..> RawWebhookRequest : "Uses for matching"
    CorsairWebhook ..> WebhookRequest : "Uses for handling"
    CorsairWebhook --|> WebhookResponse : "Returns"
    WebhookFilterResult *-- WebhookResponse : "Contains"
```
Sources: [packages/corsair/core/webhooks/index.ts:11-30](), [packages/corsair/core/webhooks/index.ts:36-51](), [packages/corsair/core/webhooks/index.ts:98-107](), [packages/corsair/webhooks/index.ts:21-33]()

---

# Page: Introspection, Operations Catalog & Workflows

# Introspection, Operations Catalog & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/catalog-bot.yml](.github/workflows/catalog-bot.yml)
- [.github/workflows/catalog-hub-sync.yml](.github/workflows/catalog-hub-sync.yml)
- [explorer/README.md](explorer/README.md)
- [explorer/package.json](explorer/package.json)
- [explorer/pnpm-lock.yaml](explorer/pnpm-lock.yaml)
- [explorer/pnpm-workspace.yaml](explorer/pnpm-workspace.yaml)
- [explorer/src/catalog.ts](explorer/src/catalog.ts)
- [explorer/src/cli.ts](explorer/src/cli.ts)
- [explorer/src/index.ts](explorer/src/index.ts)
- [explorer/src/server.ts](explorer/src/server.ts)
- [explorer/src/types.ts](explorer/src/types.ts)
- [explorer/tsconfig.build.json](explorer/tsconfig.build.json)
- [packages/corsair/core/auth/auth-missing-message.ts](packages/corsair/core/auth/auth-missing-message.ts)
- [packages/corsair/core/inspect/index.ts](packages/corsair/core/inspect/index.ts)
- [packages/corsair/hub.ts](packages/corsair/hub.ts)
- [packages/corsair/hub/config.ts](packages/corsair/hub/config.ts)
- [packages/corsair/hub/connect.ts](packages/corsair/hub/connect.ts)
- [packages/corsair/hub/contracts/environment.ts](packages/corsair/hub/contracts/environment.ts)
- [packages/corsair/hub/contracts/tunnel.ts](packages/corsair/hub/contracts/tunnel.ts)
- [packages/corsair/hub/delivery.ts](packages/corsair/hub/delivery.ts)
- [packages/corsair/hub/index.ts](packages/corsair/hub/index.ts)
- [packages/corsair/hub/permission.ts](packages/corsair/hub/permission.ts)
- [packages/corsair/hub/resolve-delivery-url.ts](packages/corsair/hub/resolve-delivery-url.ts)
- [packages/corsair/hub/signing/envelope.ts](packages/corsair/hub/signing/envelope.ts)
- [packages/corsair/hub/signing/index.ts](packages/corsair/hub/signing/index.ts)
- [packages/corsair/hub/types.ts](packages/corsair/hub/types.ts)
- [packages/corsair/tests/auth-missing-message.test.ts](packages/corsair/tests/auth-missing-message.test.ts)
- [packages/corsair/tests/execute.test.ts](packages/corsair/tests/execute.test.ts)
- [packages/corsair/tests/hub-environment.test.ts](packages/corsair/tests/hub-environment.test.ts)
- [packages/corsair/tests/inspect-job-meta.test.ts](packages/corsair/tests/inspect-job-meta.test.ts)
- [packages/corsair/tests/post-hub-connect-session.test.ts](packages/corsair/tests/post-hub-connect-session.test.ts)
- [packages/corsair/tests/tunnel.test.ts](packages/corsair/tests/tunnel.test.ts)
- [packages/corsair/tunnel.ts](packages/corsair/tunnel.ts)
- [packages/corsair/tunnel/browser-delivery.ts](packages/corsair/tunnel/browser-delivery.ts)
- [packages/corsair/tunnel/index.ts](packages/corsair/tunnel/index.ts)
- [packages/corsair/workflows/execute.ts](packages/corsair/workflows/execute.ts)
- [packages/mcp/src/core/adapters.ts](packages/mcp/src/core/adapters.ts)
- [packages/mcp/src/core/tools.ts](packages/mcp/src/core/tools.ts)
- [scripts/build-explorer-catalog.ts](scripts/build-explorer-catalog.ts)
- [scripts/bump-updated-package-patches.mjs](scripts/bump-updated-package-patches.mjs)
- [scripts/catalog-bot.mjs](scripts/catalog-bot.mjs)
- [scripts/catalog-bot.test.mjs](scripts/catalog-bot.test.mjs)
- [scripts/import-plugin-icon.ts](scripts/import-plugin-icon.ts)
- [scripts/plugin-icon-sources/README.md](scripts/plugin-icon-sources/README.md)

</details>



## Purpose & Scope
This page covers Corsair’s internal introspection engine (`core/inspect`), operation and schema discovery mechanisms, job metadata annotations, plugin endpoint classifications (`api`, `webhooks`, `db`), and the secure workflow execution engine running inside the `node:vm` sandbox with step memoization and membrane hardening.

---

## 1. Introspection & Schema Discovery (`core/inspect`)

Corsair provides deep introspection capabilities via `packages/corsair/core/inspect/index.ts`, translating runtime Zod schemas into clean, human-readable TypeScript-like type signatures and documentation nodes. This mechanism powers the Model Context Protocol (MCP) servers, local Studio explorers, and developer tooling.

The introspection engine inspects Zod definition structures (`_def` / `def`), unwrap wrappers (`ZodOptional`, `ZodNullable`, `ZodDefault`, `ZodCatch`, `ZodPipe`, `ZodEffects`), resolves lazy definitions (`ZodLazy`) with recursion guards (`lazyInProgress`), and formats object shapes and primitive literals (`formatLiteralValue`) [packages/corsair/core/inspect/index.ts:1-221]().

Tooling adapters such as `packages/mcp/src/core/tools.ts` expose these inspections as first-class agent tools (`list_operations` and `get_schema`), allowing AI agents to dynamically explore available plugin capabilities, read parameter constraints, and invoke operations [packages/mcp/src/core/tools.ts:25-75]().

```mermaid
graph TD
    A["Natural Language Agent Query"] --> B["list_operations tool packages/mcp/src/core/tools.ts"]
    B --> C["listOperations() core/inspect"]
    C --> D["Zod Schema Reflection packages/corsair/core/inspect/index.ts"]
    D --> E["TypeScript-Like Type String Output"]
    
    F["Agent requests schema"] --> G["get_schema tool packages/mcp/src/core/tools.ts"]
    G --> H["formatGetSchemaResponse() packages/mcp/src/core/schema-format.ts"]
    H --> D
```
*Sources: [packages/corsair/core/inspect/index.ts:1-221](), [packages/mcp/src/core/tools.ts:25-75]()*

---

## 2. Job Metadata, Risks & Operation Catalog

Endpoints and background tasks within Corsair plugins are annotated with rich metadata, including execution types, risk levels, and permissions. 

Operations are strictly classified into three primary categories:
- **`api`**: Outbound provider API calls.
- **`webhooks`**: Inbound event handlers and payload processors.
- **`db`**: Local entity and state persistence operations.

Risk levels (`EndpointRiskLevel`) dictate how permission guards and human-in-the-loop workflows evaluate execution requests. Destructive and write operations require explicit policy validations or approval queues before the underlying transport executes.

```mermaid
graph TD
    subgraph "Catalog Registry"
        A["BaseProviders core/constants.ts"] --> B["CorsairPlugin definition"]
        B --> C["Endpoint Tree api, webhooks, db"]
    end
    subgraph "Metadata & Inspection"
        C --> D["EndpointJob metadata"]
        C --> E["EndpointRiskLevel Evaluation"]
        E --> F["listOperations / get_schema"]
    end
```
*Sources: [packages/corsair/core/inspect/index.ts:1-10](), [packages/mcp/src/core/tools.ts:30-54]()*

---

## 3. Workflow Execution Sandbox (`node:vm`, Memoization & Membranes)

Corsair workflows are orchestrated via Hub and executed locally or in cloud runners using `packages/corsair/workflows/execute.ts` (along with supporting probe modules like `packages/corsair/workflows/probe.ts`). The execution engine uses Node's `node:vm` sandbox to isolate dynamic JavaScript execution while exposing a hardened `corsair` membrane and utility helpers (`step`).

### Execution & Step Memoization
To survive process restarts and support long-running, multi-day operations, workflow execution uses step memoization:
1. **Stable Step IDs**: Every step call derives a stable identifier (`stepId`) based on its name and execution position (`seq`).
2. **Memoized Store**: Prior outputs are passed in `memoizedSteps` via the run tunnel payload [packages/corsair/hub/contracts/tunnel.ts:57-75]().
3. **Replay Skipping**: Completed steps are immediately satisfied from the memoization map without re-execution, resuming directly from the failing or sleeping step.
4. **Durable Sleeps**: When a workflow hits a `step.sleep()` call, execution unwounds gracefully, returning a `sleeping` status and `sleepUntil` timestamp to Hub [packages/corsair/hub/contracts/tunnel.ts:103-109]().

```mermaid
graph TD
    A["Hub Delivery type: run packages/corsair/hub/contracts/tunnel.ts"] --> B["executeWorkflowRun packages/corsair/workflows/execute.ts"]
    B --> C["node:vm Sandbox Isolation"]
    C --> D["Step Execution & seq tracking"]
    D --> E{Step in memoizedSteps?}
    E -- Yes --> F["Replay cached output without re-running"]
    E -- No --> G["Execute live operation through Corsair client"]
    G --> H{Hit sleep?}
    H -- Yes --> I["Return status sleeping and sleepUntil"]
    H -- No --> J["Return status completed with step outcomes"]
```
*Sources: [packages/corsair/hub/contracts/tunnel.ts:57-110](), [packages/corsair/workflows/execute.ts:1-50](), [packages/corsair/tunnel/index.ts:29-30]()*

---

## 4. Async-Core Integration & Tunnel Dispatch

Workflow execution and read-only code probes integrate directly with Corsair's Hub tunnel architecture (`packages/corsair/tunnel/index.ts`). When Hub dispatches a signed execution envelope (`TunnelEnvelope` with type `'run'` or `'probe'`), the tunnel dispatcher verifies the HMAC signature using `verifySignedTunnelDelivery` before invoking the workflow or readonly sandbox runner [packages/corsair/hub/signing/envelope.ts:134-205](), [packages/corsair/tunnel/index.ts:152-201]().

```mermaid
graph TD
    A["Hub Server POST Delivery"] --> B["verifySignedTunnelDelivery packages/corsair/hub/signing/envelope.ts"]
    B --> C{Signature Valid?}
    C -- No --> D["Return 401 Unauthorized Error"]
    C -- Yes --> E["Inspect TunnelEnvelope type packages/corsair/hub/contracts/tunnel.ts"]
    E -- type: run --> F["executeWorkflowRun packages/corsair/workflows/execute.ts"]
    E -- type: probe --> G["runReadonlyProbe packages/corsair/workflows/probe.ts"]
    F --> H["Return RunResultPayload Ack"]
    G --> I["Return ProbeResultPayload Ack"]
```
*Sources: [packages/corsair/hub/contracts/tunnel.ts:10-40](), [packages/corsair/hub/signing/envelope.ts:171-205](), [packages/corsair/tunnel/index.ts:29-30]() *

---

# Page: Authentication, Encryption & OAuth

# Authentication, Encryption & OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/errors/auth-missing.ts](packages/corsair/core/auth/errors/auth-missing.ts)
- [packages/corsair/core/auth/errors/index.ts](packages/corsair/core/auth/errors/index.ts)
- [packages/corsair/core/auth/errors/kek-missing.ts](packages/corsair/core/auth/errors/kek-missing.ts)
- [packages/corsair/core/auth/errors/missing-config.ts](packages/corsair/core/auth/errors/missing-config.ts)
- [packages/corsair/core/auth/index.ts](packages/corsair/core/auth/index.ts)
- [packages/corsair/core/auth/state.ts](packages/corsair/core/auth/state.ts)
- [packages/corsair/tests/connect-link.test.ts](packages/corsair/tests/connect-link.test.ts)
- [packages/corsair/tests/kek-config.test.ts](packages/corsair/tests/kek-config.test.ts)

</details>



## Purpose & Scope
This page provides a high-level overview of credential handling within the Corsair integration framework. It introduces the core security architecture, including envelope encryption using KEK and DEK, key managers, standardized authentication types, HMAC-signed OAuth state management, and connect flows. 

For deep technical specifications, refer to the child pages:
- [Envelope Encryption (KEK & DEK)](#3.1)
- [Key Managers & Auth Types](#3.2)
- [OAuth Flows, Connect Links & Management API](#3.3)

---

## Overview of Credential Handling

Corsair manages service credentials across two distinct scopes:
1. **Integration Level**: Shared secrets common to all tenants of a given plugin (such as OAuth `client_id` and `client_secret`).
2. **Account Level**: Tenant-specific secrets (such as individual user `access_token`, `refresh_token`, or `api_key`).

All secrets are protected via envelope encryption and accessed dynamically through type-safe key managers exported from `core/auth`.

**Diagram: Authentication Initialization Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserConfig["UserConfig"]
        SecureStorage["SecureEncryptedStorage"]
    end

    subgraph "CodeEntitySpace"
        CC["createCorsair()"]
        IKM["createIntegrationKeyManager()"]
        AKM["createAccountKeyManager()"]
        Proxy["createMissingConfigProxy()"]
        KEK["CORSAIR_KEK"]
    end

    UserConfig --> CC
    CC --> IKM
    CC --> AKM
    KEK --> IKM
    KEK --> AKM
    IKM --> Proxy
    AKM --> Proxy
    Proxy --> SecureStorage
```
Sources: [packages/corsair/core/auth/index.ts:1-61](), [packages/corsair/core/auth/errors/missing-config.ts:12-35]()

---

## 3.1. Envelope Encryption (KEK & DEK)

Corsair uses an AES-256-GCM envelope encryption model. A master Key Encryption Key (`KEK`), provided via environment variables or configuration (`createCorsair()`), wraps a unique Data Encryption Key (`DEK`) generated for each integration and account record. 

If a database is provisioned without a `KEK`, property accessors throw a `CorsairKekMissingError` via `createMissingConfigProxy()`. For details on `generateDEK`, `encryptDEK`, `decryptDEK`, and `scrypt` derivation parameters, see **[Envelope Encryption (KEK & DEK)](#3.1)**.

Sources: [packages/corsair/core/auth/index.ts:2-11](), [packages/corsair/core/auth/errors/kek-missing.ts:1-11](), [packages/corsair/core/auth/errors/missing-config.ts:12-35]()

---

## 3.2. Key Managers & Auth Types

Credential operations are mediated by `IntegrationKeyManager` and `AccountKeyManager`. Corsair standardizes plugin authentication fields through `BASE_AUTH_FIELDS`, mapping supported authentication types (`api_key`, `oauth_2`, `bot_token`) to generated getter and setter accessors.

When an endpoint is invoked without valid credentials, an `AuthMissingError` is raised containing the associated `pluginId` and `authType`. For details on plugin auth status inspection, field extension via `PluginAuthConfig`, and connection mapping, see **[Key Managers & Auth Types](#3.2)**.

**Diagram: Key Manager Resolution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PluginAuth["PluginAuthenticationConfig"]
    end

    subgraph "CodeEntitySpace"
        BaseFields["BASE_AUTH_FIELDS"]
        IKM["createIntegrationKeyManager()"]
        AKM["createAccountKeyManager()"]
        Err["AuthMissingError"]
    end

    PluginAuth --> BaseFields
    BaseFields --> IKM
    BaseFields --> AKM
    IKM --> Err
    AKM --> Err
```
Sources: [packages/corsair/core/auth/index.ts:13-61](), [packages/corsair/core/auth/errors/auth-missing.ts:5-27]()

---

## 3.3. OAuth Flows, Connect Links & Management API

OAuth handshakes are secured using HMAC-SHA256 state signing (`signState` and `verifyAndDecodeState`) to prevent request forgery across callbacks. When unauthenticated requests occur, connect links can be dynamically minted to prompt tenant authorization via UI overlays or CLI-driven loopback flows.

For full details on `packages/corsair/oauth`, core management handlers, state validation, and React connect clients, see **[OAuth Flows, Connect Links & Management API](#3.3)**.

Sources: [packages/corsair/core/auth/state.ts:11-89](), [packages/corsair/tests/connect-link.test.ts:1-41]()

---

# Page: Envelope Encryption (KEK & DEK)

# Envelope Encryption (KEK & DEK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/errors/auth-missing.ts](packages/corsair/core/auth/errors/auth-missing.ts)
- [packages/corsair/core/auth/errors/index.ts](packages/corsair/core/auth/errors/index.ts)
- [packages/corsair/core/auth/errors/kek-missing.ts](packages/corsair/core/auth/errors/kek-missing.ts)
- [packages/corsair/core/auth/errors/missing-config.ts](packages/corsair/core/auth/errors/missing-config.ts)
- [packages/corsair/core/auth/index.ts](packages/corsair/core/auth/index.ts)
- [packages/corsair/core/auth/key-manager.ts](packages/corsair/core/auth/key-manager.ts)
- [packages/corsair/core/auth/state.ts](packages/corsair/core/auth/state.ts)
- [packages/corsair/db.ts](packages/corsair/db.ts)
- [packages/corsair/db/index.ts](packages/corsair/db/index.ts)
- [packages/corsair/db/kysely/database.ts](packages/corsair/db/kysely/database.ts)
- [packages/corsair/db/kysely/orm.ts](packages/corsair/db/kysely/orm.ts)
- [packages/corsair/db/kysely/sqlite-date-plugin.ts](packages/corsair/db/kysely/sqlite-date-plugin.ts)
- [packages/corsair/db/kysely/table-names.ts](packages/corsair/db/kysely/table-names.ts)
- [packages/corsair/db/orm.ts](packages/corsair/db/orm.ts)
- [packages/corsair/jest.config.cjs](packages/corsair/jest.config.cjs)
- [packages/corsair/plugins/utils/events.ts](packages/corsair/plugins/utils/events.ts)
- [packages/corsair/tests/connect-link.test.ts](packages/corsair/tests/connect-link.test.ts)
- [packages/corsair/tests/db-table-names.test.ts](packages/corsair/tests/db-table-names.test.ts)
- [packages/corsair/tests/kek-config.test.ts](packages/corsair/tests/kek-config.test.ts)
- [packages/corsair/tests/postgres-js-database.test.ts](packages/corsair/tests/postgres-js-database.test.ts)
- [packages/gmail/index.ts](packages/gmail/index.ts)
- [packages/gmail/webhooks/messages.test.ts](packages/gmail/webhooks/messages.test.ts)
- [packages/gmail/webhooks/messages.ts](packages/gmail/webhooks/messages.ts)
- [packages/gmail/webhooks/types.ts](packages/gmail/webhooks/types.ts)
- [packages/googlecalendar/index.ts](packages/googlecalendar/index.ts)
- [packages/googlesheets/index.ts](packages/googlesheets/index.ts)

</details>



Corsair implements an envelope encryption architecture to ensure that sensitive credentials—such as API keys, OAuth tokens, and client secrets—are never stored in plaintext within the database. This scheme relies on a cryptographic key hierarchy combining a user-provided **Key Encryption Key (KEK)** with dynamically generated **Data Encryption Keys (DEKs)** per integration and account.

---

## 1. Overview of the Encryption Scheme & Hierarchy

All payload and credential encryption within Corsair is performed using **AES-256-GCM** (Galois/Counter Mode), which provides both confidentiality and integrity authentication.

### Key Hierarchy
1. **Key Encryption Key (KEK):** A master root key supplied via environment configuration (`CORSAIR_KEK`) or runtime options [packages/corsair/core/auth/errors/kek-missing.ts:1-11](). It is never used directly to encrypt credentials; instead, it encrypts and decrypts the DEKs.
2. **Data Encryption Key (DEK):** A unique, cryptographically secure 32-byte key generated for each integration (`corsair_integrations`) and account (`corsair_accounts`) [packages/corsair/db/index.ts:18-41](). DEKs are stored encrypted (wrapped) with the KEK in the database and unwrapped in memory only when performing cryptographic operations on configuration blobs.

```mermaid
graph TD
  subgraph "MemorySpace"
    Plaintext["Plaintext Credential Data"]
    DEK_Plain["Plaintext DEK (32 bytes)"]
    KEK["KEK (Root Key)"]
  end

  subgraph "CodeEntities: packages/corsair/core/auth/encryption.ts"
    encryptConfig["encryptConfig()"]
    encryptDEK["encryptDEK()"]
  end

  subgraph "DatabaseSpace: corsair_integrations & corsair_accounts"
    EncryptedField["config (JSONB Encrypted Blob)"]
    EncryptedDEK["dek (Wrapped DEK String)"]
  end

  Plaintext --> encryptConfig
  DEK_Plain --> encryptConfig
  encryptConfig --> EncryptedField

  DEK_Plain --> encryptDEK
  KEK --> encryptDEK
  encryptDEK --> EncryptedDEK
```
Sources: [packages/corsair/db/index.ts:7-45](), [packages/corsair/core/auth/index.ts:2-11]()

---

## 2. Key Management & Encryption Functions

The encryption subsystem exposes a set of core cryptographic primitives and higher-level key managers.

### Core Cryptographic Functions
* **`generateDEK()`**: Generates a random 32-byte DEK utilizing Node.js's crypto facility [packages/corsair/core/auth/key-manager.ts:9-9]().
* **`encryptDEK(dek, kek)` / `decryptDEK(encryptedDek, kek)`**: Wraps and unwraps the DEK using the KEK [packages/corsair/core/auth/key-manager.ts:6-8]().
* **`encryptConfig(config, dek)` / `decryptConfig(config, dek)`**: Encrypts or decrypts records of key-value credential mappings using the decrypted DEK [packages/corsair/core/auth/index.ts:2-11]().
* **`reEncryptConfig(config, oldDek, newDek)`**: Rotates a credential configuration blob from an old DEK to a new DEK [packages/corsair/core/auth/index.ts:10-10]().

### Key Manager Integration
The key management layer provides structured accessors (`IntegrationKeyManager` and `AccountKeyManager`) that automatically fetch, decrypt, update, and re-seal integration and account configurations [packages/corsair/core/auth/key-manager.ts:75-100]().

```mermaid
graph LR
  subgraph "Database: kysely"
    DB["corsair_integrations / corsair_accounts"]
  end

  subgraph "Code: packages/corsair/core/auth/key-manager.ts"
    IKM["createIntegrationKeyManager()"]
    AKM["createAccountKeyManager()"]
    DecryptDEK["decryptDEK()"]
    DecryptCfg["decryptConfig()"]
  end

  DB --> IKM
  DB --> AKM
  IKM --> DecryptDEK
  AKM --> DecryptDEK
  DecryptDEK --> DecryptCfg
```
Sources: [packages/corsair/core/auth/key-manager.ts:75-185]()

---

## 3. Scrypt Key Derivation & Configuration

While AES-256-GCM expects fixed-length binary keys (or properly encoded hex/base64 strings), operators frequently supply KEKs as human-readable passphrase strings. Corsair supports key derivation using `scrypt` to transform variable-length passphrases into secure 32-byte encryption keys prior to passing them into the key managers or `createCorsair()` factory [packages/corsair/core/index.ts:70-75]().

---

## 4. KEK Configuration Errors

If an operation requires encrypting or decrypting credentials but the KEK is omitted or invalid, Corsair throws specific configuration errors to prevent unsafe plaintext fallbacks.

* **`CorsairKekMissingError`**: Thrown when database or key management routines attempt to interact with sealed configuration blobs or DEKs without a valid `kek` parameter or environment variable [packages/corsair/core/auth/errors/kek-missing.ts:1-11](), [packages/corsair/core/auth/errors/index.ts:2-2]().
* **`AuthMissingError`**: Thrown when plugin execution encounters missing or uninitialized credential sets [packages/corsair/core/auth/errors/auth-missing.ts:1-20](), [packages/corsair/core/auth/errors/index.ts:1-1]().

```mermaid
graph TD
  subgraph "CodeEntities: packages/corsair/core/auth/errors"
    MissingKEK["CorsairKekMissingError"]
    MissingAuth["AuthMissingError"]
    MissingCfg["createMissingConfigProxy"]
  end

  subgraph "Runtime Guard"
    CheckKEK{"Is KEK Present?"}
    CheckAuth{"Are Credentials Set?"}
  end

  CheckKEK -- "No" --> MissingKEK
  CheckAuth -- "No" --> MissingAuth
  MissingAuth --> MissingCfg
```
Sources: [packages/corsair/core/auth/errors/index.ts:1-4](), [packages/corsair/core/auth/errors/kek-missing.ts:1-11]()

---

# Page: Key Managers & Auth Types

# Key Managers & Auth Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/errors/auth-missing.ts](packages/corsair/core/auth/errors/auth-missing.ts)
- [packages/corsair/core/auth/errors/index.ts](packages/corsair/core/auth/errors/index.ts)
- [packages/corsair/core/auth/errors/kek-missing.ts](packages/corsair/core/auth/errors/kek-missing.ts)
- [packages/corsair/core/auth/errors/missing-config.ts](packages/corsair/core/auth/errors/missing-config.ts)
- [packages/corsair/core/auth/index.ts](packages/corsair/core/auth/index.ts)
- [packages/corsair/core/auth/key-manager.ts](packages/corsair/core/auth/key-manager.ts)
- [packages/corsair/core/auth/plugin-auth-status.ts](packages/corsair/core/auth/plugin-auth-status.ts)
- [packages/corsair/core/auth/state.ts](packages/corsair/core/auth/state.ts)
- [packages/corsair/db.ts](packages/corsair/db.ts)
- [packages/corsair/db/index.ts](packages/corsair/db/index.ts)
- [packages/corsair/db/kysely/database.ts](packages/corsair/db/kysely/database.ts)
- [packages/corsair/db/kysely/orm.ts](packages/corsair/db/kysely/orm.ts)
- [packages/corsair/db/kysely/sqlite-date-plugin.ts](packages/corsair/db/kysely/sqlite-date-plugin.ts)
- [packages/corsair/db/kysely/table-names.ts](packages/corsair/db/kysely/table-names.ts)
- [packages/corsair/db/orm.ts](packages/corsair/db/orm.ts)
- [packages/corsair/jest.config.cjs](packages/corsair/jest.config.cjs)
- [packages/corsair/plugins/utils/events.ts](packages/corsair/plugins/utils/events.ts)
- [packages/corsair/tests/connect-link.test.ts](packages/corsair/tests/connect-link.test.ts)
- [packages/corsair/tests/db-table-names.test.ts](packages/corsair/tests/db-table-names.test.ts)
- [packages/corsair/tests/kek-config.test.ts](packages/corsair/tests/kek-config.test.ts)
- [packages/corsair/tests/plugin-auth-status.test.ts](packages/corsair/tests/plugin-auth-status.test.ts)
- [packages/corsair/tests/postgres-js-database.test.ts](packages/corsair/tests/postgres-js-database.test.ts)
- [packages/gmail/index.ts](packages/gmail/index.ts)
- [packages/gmail/webhooks/messages.test.ts](packages/gmail/webhooks/messages.test.ts)
- [packages/gmail/webhooks/messages.ts](packages/gmail/webhooks/messages.ts)
- [packages/gmail/webhooks/types.ts](packages/gmail/webhooks/types.ts)
- [packages/googlecalendar/index.ts](packages/googlecalendar/index.ts)
- [packages/googlesheets/index.ts](packages/googlesheets/index.ts)

</details>



This page details the mechanisms Corsair uses to manage plugin credentials. It covers the abstraction layers for integration and account-level keys, the automatic generation of accessors, `BASE_AUTH_FIELDS` definitions per authentication type, plugin auth configuration extensions, and plugin authentication status evaluation.

## Overview of Key Management

Corsair separates credentials into two distinct scopes:
1. **Integration Level**: Shared settings for a plugin across all tenants and users (e.g., `client_id`, `client_secret`).
2. **Account Level**: Tenant/user-specific credentials (e.g., `access_token`, `refresh_token`, `api_key`).

These scopes are managed by `createIntegrationKeyManager` and `createAccountKeyManager` [packages/corsair/core/auth/key-manager.ts:75-91](). Both utilize envelope encryption (KEK/DEK) to ensure sensitive fields are never stored in plaintext within the `corsair_integrations` and `corsair_accounts` tables.

### Data Flow: Credential Access

The following diagram illustrates how a request for a credential (e.g., `get_access_token`) flows through the system:

**Credential Access Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["pluginEndpoint"] -- "calls" --> B["AccountKeyManager.get_access_token"]
        B -- "queries" --> C["corsair_accounts"]
        B -- "invokes" --> D["decryptConfig"]
        D -- "uses" --> E["DEK"]
        E -- "derived via" --> F["decryptDEK"]
    end

    subgraph "Natural Language Space"
        G["Endpoint Execution"] --> A
        H["Account Table Storage"] --> C
        I["Envelope Encryption"] --> D
    end
```
Sources: [packages/corsair/core/auth/key-manager.ts:24-52](), [packages/corsair/core/auth/key-manager.ts:160-184]()

---

## Auth Types & BASE_AUTH_FIELDS

Corsair supports multiple authentication types defined via `AuthTypes`. Each type dictates a set of `BASE_AUTH_FIELDS` that determine which keys are stored at the integration versus account level [packages/corsair/core/auth/types.ts:1-20]().

| Auth Type | Integration Fields (Shared) | Account Fields (Per-User/Tenant) |
| :--- | :--- | :--- |
| `oauth_2` | `client_id`, `client_secret` | `access_token`, `refresh_token`, `expires_at`, `token_type`, `scope` |
| `managed` | `client_id`, `client_secret` | `access_token`, `refresh_token`, `expires_at`, `token_type`, `scope` |
| `api_key` | (None) | `api_key` |
| `bot_token` | (None) | `bot_token` |
| `managed_pricing` | (None) | (None) |

Sources: [packages/corsair/core/auth/types.ts:1-61]()

### PluginAuthConfig Extension

Plugins can extend these base fields using the `authConfig` property in their definition. This allows provider-specific fields to be tracked at either level (e.g., Google Pub/Sub topic IDs at the integration level or mailbox identities and history cursors at the account level) [packages/gmail/index.ts:58-63]().

```typescript
// Example Plugin Auth Config Extension
export const gmailAuthConfig = {
	oauth_2: {
		integration: ['topic_id', 'pubsub_audience'] as const,
		account: ['email_address', 'last_history_id'] as const,
	},
} as const satisfies PluginAuthConfig;
```
Sources: [packages/gmail/index.ts:58-63](), [packages/corsair/core/auth/types.ts:59-60]()

---

## Key Manager Implementation & Generated Accessors

The `createIntegrationKeyManager` and `createAccountKeyManager` factories produce objects equipped with automatically generated getters and setters [packages/corsair/core/auth/key-manager.ts:30-53]().

### Dynamic Accessor Generation

Using `createFieldAccessors`, the manager iterates over all base fields combined with plugin-specific extra fields to generate `get_<field>` and `set_<field>` methods [packages/corsair/core/auth/key-manager.ts:30-53]().

- **Getters (`get_<field>`)**: Fetch the encrypted configuration record, decrypt the DEK using the master KEK, decrypt the config payload, and return the specific field value or `null` [packages/corsair/core/auth/key-manager.ts:38-41]().
- **Setters (`set_<field>`)**: Serialize updates through a promise-based write chain that reads the current configuration, merges or removes keys, re-encrypts the blob, and updates the database table [packages/corsair/core/auth/key-manager.ts:43-49](), [packages/corsair/core/auth/key-manager.ts:192-224]().

Sources: [packages/corsair/core/auth/key-manager.ts:30-53](), [packages/corsair/core/auth/key-manager.ts:175-224]()

---

## Plugin Auth Status & Connection States

Corsair provides `getPluginAuthStatus` and `getPluginAuthStatusForTenant` to evaluate whether a plugin has all necessary credentials configured for operation [packages/corsair/core/auth/plugin-auth-status.ts:200-228]().

### Status Levels

The derived `PluginAuthStatus` classifies plugin authentication into distinct levels [packages/corsair/core/auth/plugin-auth-status.ts:22-35](), [packages/corsair/core/auth/plugin-auth-status.ts:161-198]():
- `ready`: All required integration and account fields are populated.
- `partial`: Some required account fields are missing, but core connection credentials exist.
- `not_started`: No credentials have been configured.
- `missing_integration`: Required integration-level credentials (such as `client_id` or `client_secret`) are missing.

### Connection and Rotation Checks

The status evaluation checks whether an access token is present and distinguishes between rotating and non-rotating OAuth providers. For example, non-rotating token types (like Slack bot tokens) do not require a `refresh_token` to be reported as connected, whereas rotating OAuth providers require a valid refresh token or expiration timestamp [packages/corsair/core/auth/plugin-auth-status.ts:69-120]().

**Plugin Auth Status Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["getPluginAuthStatus"] -- "creates" --> B["createIntegrationKeyManager & createAccountKeyManager"]
        B -- "inspects fields" --> C["readFieldConfigured"]
        C -- "evaluates" --> D["derivePluginAuthStatus"]
        D -- "returns" --> E["PluginAuthStatus object"]
    end

    subgraph "Natural Language Space"
        F["Tenant State Query"] --> A
        G["Field Config Inspection"] --> C
        H["Connection State & Missing Fields"] --> E
    end
```
Sources: [packages/corsair/core/auth/plugin-auth-status.ts:122-228]()

---

# Page: OAuth Flows, Connect Links & Management API

# OAuth Flows, Connect Links & Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minimal/.gitignore](demo/minimal/.gitignore)
- [demo/minimal/README.md](demo/minimal/README.md)
- [demo/minimal/corsair.ts](demo/minimal/corsair.ts)
- [demo/minimal/db.ts](demo/minimal/db.ts)
- [demo/minimal/oauth.ts](demo/minimal/oauth.ts)
- [demo/minimal/package.json](demo/minimal/package.json)
- [demo/minimal/tsconfig.json](demo/minimal/tsconfig.json)
- [demo/minimal/webhooks.ts](demo/minimal/webhooks.ts)
- [demo/testing/src/app/api/auth/route.ts](demo/testing/src/app/api/auth/route.ts)
- [demo/testing/src/app/api/corsair/[[...path]]/route.ts](demo/testing/src/app/api/corsair/[[...path]]/route.ts)
- [docs/adapters/react.mdx](docs/adapters/react.mdx)
- [docs/concepts/error-handling.mdx](docs/concepts/error-handling.mdx)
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
- [explorer/data/plugins/bonsai.json](explorer/data/plugins/bonsai.json)
- [explorer/data/plugins/studiobyai21labs.json](explorer/data/plugins/studiobyai21labs.json)
- [explorer/icons/apollo.png](explorer/icons/apollo.png)
- [explorer/icons/contextdev.png](explorer/icons/contextdev.png)
- [explorer/icons/reducto.png](explorer/icons/reducto.png)
- [packages/cli/src/lib/tunnel-setup.ts](packages/cli/src/lib/tunnel-setup.ts)
- [packages/corsair/client/index.ts](packages/corsair/client/index.ts)
- [packages/corsair/client/react/connect-controller.ts](packages/corsair/client/react/connect-controller.ts)
- [packages/corsair/client/react/connect-overlay.tsx](packages/corsair/client/react/connect-overlay.tsx)
- [packages/corsair/client/react/corsair-mark.ts](packages/corsair/client/react/corsair-mark.ts)
- [packages/corsair/client/react/index.ts](packages/corsair/client/react/index.ts)
- [packages/corsair/client/react/plugin-icon.tsx](packages/corsair/client/react/plugin-icon.tsx)
- [packages/corsair/client/types.ts](packages/corsair/client/types.ts)
- [packages/corsair/core/auth/exchange.ts](packages/corsair/core/auth/exchange.ts)
- [packages/corsair/core/connect/index.ts](packages/corsair/core/connect/index.ts)
- [packages/corsair/core/management/adapters/express.ts](packages/corsair/core/management/adapters/express.ts)
- [packages/corsair/core/management/adapters/fastify.ts](packages/corsair/core/management/adapters/fastify.ts)
- [packages/corsair/core/management/adapters/hono.ts](packages/corsair/core/management/adapters/hono.ts)
- [packages/corsair/core/management/adapters/index.ts](packages/corsair/core/management/adapters/index.ts)
- [packages/corsair/core/management/adapters/next.ts](packages/corsair/core/management/adapters/next.ts)
- [packages/corsair/core/management/adapters/node-request.ts](packages/corsair/core/management/adapters/node-request.ts)
- [packages/corsair/core/management/adapters/node.ts](packages/corsair/core/management/adapters/node.ts)
- [packages/corsair/core/management/adapters/web.ts](packages/corsair/core/management/adapters/web.ts)
- [packages/corsair/core/management/body-limit.ts](packages/corsair/core/management/body-limit.ts)
- [packages/corsair/core/management/handler.ts](packages/corsair/core/management/handler.ts)
- [packages/corsair/core/management/index.ts](packages/corsair/core/management/index.ts)
- [packages/corsair/core/management/operations.ts](packages/corsair/core/management/operations.ts)
- [packages/corsair/core/management/types.ts](packages/corsair/core/management/types.ts)
- [packages/corsair/hub/tunnel/constants.ts](packages/corsair/hub/tunnel/constants.ts)
- [packages/corsair/oauth.ts](packages/corsair/oauth.ts)
- [packages/corsair/oauth/index.ts](packages/corsair/oauth/index.ts)
- [packages/corsair/tests/management-adapters.test.ts](packages/corsair/tests/management-adapters.test.ts)
- [packages/corsair/tests/management-client.test.ts](packages/corsair/tests/management-client.test.ts)
- [packages/corsair/tests/management-connect.test.ts](packages/corsair/tests/management-connect.test.ts)
- [packages/corsair/tests/management-handler.test.ts](packages/corsair/tests/management-handler.test.ts)
- [packages/corsair/tests/management-react-client.test.ts](packages/corsair/tests/management-react-client.test.ts)
- [packages/corsair/tests/plugin-icon.test.ts](packages/corsair/tests/plugin-icon.test.ts)
- [packages/corsair/tests/setup-jsdom-fetch.cjs](packages/corsair/tests/setup-jsdom-fetch.cjs)
- [packages/corsair/tests/token-exchange-parse.test.ts](packages/corsair/tests/token-exchange-parse.test.ts)
- [packages/googledocs/plugin-docs.yaml](packages/googledocs/plugin-docs.yaml)
- [scripts/plugin-icon-domains.ts](scripts/plugin-icon-domains.ts)

</details>



This page details the implementation of OAuth flows, connect links, and the management control plane (`core/management` and `packages/corsair/oauth`). Corsair provides a unified management plane for provisioning tenants, describing plugins, generating secure connect links, handling OAuth callbacks, and routing requests through framework adapters.

---

## 1. OAuth Flows and `packages/corsair/oauth`

The `packages/corsair/oauth` package orchestrates OAuth 2.0 authorization flows. It exposes utilities for generating signed state-bound authorization URLs, exchanging codes for tokens, and transactional account provisioning.

### Key Components & Error Handling

Structured errors are mapped through `OAuthCallbackError` carrying machine-readable `OAuthCallbackErrorCode` values (`invalid_corsair_instance`, `plugin_not_found`, `plugin_has_no_oauth_config`, `credentials_not_configured`, etc.) so that callers can map failures to precise HTTP response statuses:

*   **`generateOAuthUrl()`**: Validates the plugin configuration, reads the integration's `client_id` via `createIntegrationKeyManager`, and constructs a signed OAuth state token using `signState` and `encodeOAuthState` [packages/corsair/oauth/index.ts:157-219]().
*   **`ensureAccount()`**: Manages transactional account provisioning in the database. It issues an explicit row lock (`forUpdate()` for PostgreSQL) on `corsair_integrations` to prevent interleaving race conditions during concurrent user provisioning, then provisions a new encrypted Data Encryption Key (DEK) via `generateDEK()` and `encryptDEK()` [packages/corsair/oauth/index.ts:81-127]().

```mermaid
graph TD
    A["ClientRequest"] --> B["generateOAuthUrl"]
    B --> C["requireCorsairPlugin"]
    C --> D["createIntegrationKeyManager"]
    D --> E["get_client_id"]
    E --> F["encodeOAuthState"]
    F --> G["signState"]
    G --> H["BuildAuthorizeUrlResult"]
```
*Sources: `packages/corsair/oauth/index.ts`*

---

## 2. Management API & Core Operations (`core/management`)

The control plane is implemented as a framework-agnostic handler (`Request => Promise<Response>`) in `core/management/handler.ts`, backed by pure operations in `core/management/operations.ts` and framework adapters in `core/management/adapters/`.

### HTTP Handler and Routing

The `managementHandler` function accepts `ManagementHandlerOptions` containing options for `basePath`, body size constraints (`maxBodyBytes`, `bodyStallTimeoutMs`), error hooks, tenant resolution via `resolveTenant`, and authentication hooks [packages/corsair/core/management/handler.ts:59-113]().

The handler iterates through a static array of route definitions (`ROUTES`), matching HTTP methods and patterns. Scoped tenants are verified using `resolveScopedTenant` [packages/corsair/core/management/handler.ts:131-144]() or rejected via `assertAdminRouteAllowed` when running in multi-tenant end-user modes [packages/corsair/core/management/handler.ts:149-159]().

### Core Operations

Operations are defined as pure functions operating on `CorsairInternalConfig`:
*   **`describePlugin()`**: Evaluates credential status and retrieves OAuth configuration metadata [packages/corsair/core/management/operations.ts:114-161]().
*   **`createConnectLink()`**: Issues connect URLs bound to tenant IDs and expiration tokens.
*   **`completeOAuthCallback()`**: Finalizes authorization exchanges.

```mermaid
graph TD
    A["ManagementRequest"] --> B["managementHandler"]
    B --> C["resolveScopedTenant"]
    C --> D["ROUTES Matcher"]
    D --> E["describePlugin / createConnectLink / completeOAuthCallback"]
    E --> F["operations.ts"]
    F --> G["Response"]
```
*Sources: `packages/corsair/core/management/handler.ts`, `packages/corsair/core/management/operations.ts`*

### Management Types and Framework Adapters

The management API supports extensive type definitions for payloads and status indicators, such as `PluginInfo`, `ConnectLink`, `ResolvedConnectLink`, and `ConnectionStatus` [packages/corsair/core/management/types.ts:21-77](). 

Framework bindings (`toNextJsHandler`, `toExpressHandler`, `toHonoHandler`, `toFastifyHandler`) wrap the canonical `Request => Promise<Response>` handler [packages/corsair/core/management/index.ts:109-122](), as verified in adapter test suites [packages/corsair/tests/management-adapters.test.ts:42-73]().

---

## 3. Connect Links, State Resolution & React Overlay

Clients interact with the management control plane via vanilla clients or React bindings.

### Vanilla Management Client

`createCorsairClient` exposes a structured API client for interacting with management routes (`tenants`, `plugins`, `connectionStatus`, `permissions`, `connect`, and `call`) [packages/corsair/client/index.ts:43-137]().

```ts
// Example client initialization
const client = createCorsairClient({ baseURL: "/api/corsair" });
const link = await client.connect.createLink({ plugin: "github", tenantId: "acme" });
```
*Sources: `packages/corsair/client/index.ts`, `docs/management/connect.mdx`*

### Connect Workflow Summary

1. The frontend or backend calls `client.connect.createLink()` [docs/management/connect.mdx:65-70]().
2. The user is redirected to the returned `connectUrl`.
3. Hub handles the authorization prompt and calls back into the management API route `/connect/oauth/callback` [packages/corsair/client/index.ts:106-112]().
4. `useConnectionStatus()` updates client state to reflect the newly active integration [docs/management/connect.mdx:92-101]().

---

## 4. CLI-driven Loopback OAuth

For local development and single-tenant scripts, Corsair supports CLI-driven loopback OAuth flows without requiring a Hub deployment.

*   **Setup:** `pnpm corsair setup --plugin=<plugin> client_id=... client_secret=...` stores encrypted integration credentials.
*   **Authentication:** `pnpm corsair auth --plugin=<plugin>` spawns a local loopback listener, opens the authorization URL in the browser, captures the authorization code redirect, and executes the token exchange locally.

```bash
pnpm corsair setup --plugin=gmail client_id=my_id client_secret=my_secret
pnpm corsair auth --plugin=gmail
```
*Sources: `docs/concepts/oauth.mdx`*

---

# Page: Corsair Hub, Tunnel & Cloud

# Corsair Hub, Tunnel & Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/auth-missing-message.ts](packages/corsair/core/auth/auth-missing-message.ts)
- [packages/corsair/hub.ts](packages/corsair/hub.ts)
- [packages/corsair/hub/config.ts](packages/corsair/hub/config.ts)
- [packages/corsair/hub/connect.ts](packages/corsair/hub/connect.ts)
- [packages/corsair/hub/contracts/environment.ts](packages/corsair/hub/contracts/environment.ts)
- [packages/corsair/hub/contracts/tunnel.ts](packages/corsair/hub/contracts/tunnel.ts)
- [packages/corsair/hub/delivery.ts](packages/corsair/hub/delivery.ts)
- [packages/corsair/hub/index.ts](packages/corsair/hub/index.ts)
- [packages/corsair/hub/permission.ts](packages/corsair/hub/permission.ts)
- [packages/corsair/hub/resolve-delivery-url.ts](packages/corsair/hub/resolve-delivery-url.ts)
- [packages/corsair/hub/signing/envelope.ts](packages/corsair/hub/signing/envelope.ts)
- [packages/corsair/hub/signing/index.ts](packages/corsair/hub/signing/index.ts)
- [packages/corsair/hub/types.ts](packages/corsair/hub/types.ts)
- [packages/corsair/tests/auth-missing-message.test.ts](packages/corsair/tests/auth-missing-message.test.ts)
- [packages/corsair/tests/execute.test.ts](packages/corsair/tests/execute.test.ts)
- [packages/corsair/tests/hub-environment.test.ts](packages/corsair/tests/hub-environment.test.ts)
- [packages/corsair/tests/post-hub-connect-session.test.ts](packages/corsair/tests/post-hub-connect-session.test.ts)
- [packages/corsair/tests/tunnel.test.ts](packages/corsair/tests/tunnel.test.ts)
- [packages/corsair/tunnel.ts](packages/corsair/tunnel.ts)
- [packages/corsair/tunnel/browser-delivery.ts](packages/corsair/tunnel/browser-delivery.ts)
- [packages/corsair/tunnel/index.ts](packages/corsair/tunnel/index.ts)
- [packages/corsair/workflows/execute.ts](packages/corsair/workflows/execute.ts)

</details>



## Purpose & Scope

This page provides a high-level overview of the hosted Corsair Hub plane, local tunneling subsystem, and cloud integration layers. Corsair Hub acts as the centralized control plane (`auth.corsair.dev`) handling multi-tenant projects, connection orchestration, webhooks, and billing/pricing contracts. 

The integration runtime interacts with Hub via distinct environment slugs (`ck_dev_`, `ck_prod_`, and `ck_cloud_`) [packages/corsair/hub/config.ts:95-110](), choosing between browser-based redirect transports and HMAC-signed server delivery envelopes [packages/corsair/hub/index.ts:5-13](). 

As a parent page, this document outlines the high-level architecture and links to detailed child pages for deeper inspection:
- **Hub Delivery & Signed Tunnel Envelopes** — For details, see [Hub Delivery & Signed Tunnel Envelopes](#4.1) [packages/corsair/hub/index.ts:98-106]()
- **Managed OAuth, Managed Pricing & Hub Contracts** — For details, see [Managed OAuth, Managed Pricing & Hub Contracts](#4.2) [packages/corsair/hub/index.ts:112-133]()
- **Local Tunnels & frpc Binaries** — For details, see [Local Tunnels & frpc Binaries](#4.3) [packages/corsair/hub.ts:126-134]()

```mermaid
graph TD
    subgraph "Natural Language Space: Hub Plane"
        A["Hosted Hub Control Plane"] --> B["Development Browser Delivery"]
        A --> C["Production Server Delivery"]
        A --> D["Local frpc Tunnel"]
    end
    subgraph "Code Entity Space: packages/corsair/hub"
        B --> E["handleHubDeliveryGet packages/corsair/hub/delivery.ts:79-82"]
        C --> F["handleHubDeliveryPost packages/corsair/hub/delivery.ts:101-101"]
        F --> G["verifySignedTunnelDelivery packages/corsair/hub/signing/envelope.ts:177-182"]
        D --> H["resolveFrpcBinary packages/corsair/hub/tunnel/frpc-binary.ts:133-134"]
    end
```
Sources: [packages/corsair/hub/index.ts:5-13](), [packages/corsair/hub/delivery.ts:79-102](), [packages/corsair/hub/signing/envelope.ts:177-182](), [packages/corsair/hub.ts:131-134]()

---

## 4.1 Hub Delivery & Signed Tunnel Envelopes

The Hub delivery layer arbitrates communication between the hosted Corsair Hub and self-hosted or embedded application runtimes. Depending on the project API key prefix (`ck_dev_`, `ck_prod_`, or `ck_cloud_`), the SDK infers the environment [packages/corsair/hub/config.ts:95-110]() and selects the appropriate transport:

- **Browser Delivery (`ck_dev_`)**: Uses short-lived query parameters (`?d=<token>`) verified via cryptographic signing to safely transport OAuth credentials and sync states back to localhost instances during development [packages/corsair/hub/index.ts:8-10](), [packages/corsair/hub/delivery.ts:84-119]().
- **Server Delivery (`ck_prod_`)**: Uses HTTP POST requests carrying HMAC-SHA256 signatures (`x-corsair-signature`), unix timestamps (`x-corsair-timestamp`), and unique nonces (`x-corsair-nonce`) to prevent replay attacks within a strict window (`SIGNED_TUNNEL_REPLAY_WINDOW_MS`) [packages/corsair/hub/signing/envelope.ts:22-33](), [packages/corsair/hub/signing/envelope.ts:198-204]().

Incoming requests are processed via `handleHubDeliveryRequest()` or framework-level adapters which route payloads through appropriate tunnel handlers [packages/corsair/hub/index.ts:98-106](), [packages/corsair/tunnel/index.ts:155-201]().

For deep technical specifications on signature verification, environment slugs, JTI replay prevention, and delivery URL resolution, see [Hub Delivery & Signed Tunnel Envelopes](#4.1).

Sources: [packages/corsair/hub/index.ts:5-13](), [packages/corsair/hub/config.ts:95-110](), [packages/corsair/hub/signing/envelope.ts:22-33](), [packages/corsair/hub/signing/envelope.ts:198-204](), [packages/corsair/tunnel/index.ts:155-201]()

---

## 4.2 Managed OAuth, Managed Pricing & Hub Contracts

Corsair Hub provides managed credential exchange, per-call accounting, and pricing synchronization. Through contracts defined in `connect-api` and `managed-pricing-api`, the SDK negotiates feature sets, reports connection status, and caches pricing API keys securely [packages/corsair/hub/index.ts:72-92](), [packages/corsair/hub/index.ts:124-133]().

The managed pricing subsystem (`managed-pricing-auth.ts`) handles API key resolution and usage tracking across tenant calls, integrating seamlessly with Hub billing tiers [packages/corsair/hub/index.ts:124-133](). Connection status reporting (`reportConnectionStatus`) ensures that Hub maintains an accurate, up-to-date registry of active integrations and missing authentication fields [packages/corsair/hub/index.ts:138-148]().

```mermaid
graph TD
    subgraph "Natural Language Space: Managed Auth & Pricing"
        I["Tenant API Request"] --> J["Managed Pricing Resolver"]
        J --> K["Hub Managed Pricing API"]
        K --> L["Per-call Accounting & Limits"]
    end
    subgraph "Code Entity Space: packages/corsair/hub"
        J --> M["getManagedPricingApiKey packages/corsair/hub/managed-pricing-auth.ts:126-127"]
        M --> N["createManagedPricingCredentialCache packages/corsair/hub/managed-pricing-auth.ts:124-124"]
        K --> O["parseManagedPricingCredentialsResponse packages/corsair/hub/contracts/managed-pricing-api.ts:92-92"]
        L --> P["reportConnectionStatus packages/corsair/hub/report-connection-status.ts:142-142"]
    end
```
Sources: [packages/corsair/hub/managed-pricing-auth.ts:124-133](), [packages/corsair/hub/contracts/managed-pricing-api.ts:92-92](), [packages/corsair/hub/report-connection-status.ts:138-148]()

For detailed specifications on managed OAuth flows, SDK version negotiation, setup introspection, and refund accounting, see [Managed OAuth, Managed Pricing & Hub Contracts](#4.2).

Sources: [packages/corsair/hub/index.ts:72-92](), [packages/corsair/hub/index.ts:124-133](), [packages/corsair/hub/managed-pricing-auth.ts:124-133](), [packages/corsair/hub/report-connection-status.ts:138-148]()

---

## 4.3 Local Tunnels & frpc Binaries

For local webhook development and testing with `ck_dev_` keys, Corsair automatically provisions and manages an embedded Fast Reverse Proxy client (`frpc`). The local tunneling engine resolves platform-specific `frpc-*` binaries, handles tunnel locks, and opens secure communication channels back to the developer's localhost [packages/corsair/hub.ts:130-134]().

Developers can interact with this subsystem via CLI commands (`corsair http` or `corsair tunnel`), enabling rapid iteration on third-party webhook integrations without manual ngrok or port-forwarding configuration.

For complete details on binary resolution, postinstall hooks, tunnel lifecycle management, and CLI commands, see [Local Tunnels & frpc Binaries](#4.3).

Sources: [packages/corsair/hub.ts:126-134]()

---

# Page: Hub Delivery & Signed Tunnel Envelopes

# Hub Delivery & Signed Tunnel Envelopes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/auth-missing-message.ts](packages/corsair/core/auth/auth-missing-message.ts)
- [packages/corsair/core/cloud/client.ts](packages/corsair/core/cloud/client.ts)
- [packages/corsair/core/cloud/contract.openapi.yaml](packages/corsair/core/cloud/contract.openapi.yaml)
- [packages/corsair/core/cloud/http.ts](packages/corsair/core/cloud/http.ts)
- [packages/corsair/core/cloud/index.ts](packages/corsair/core/cloud/index.ts)
- [packages/corsair/core/cloud/manage.ts](packages/corsair/core/cloud/manage.ts)
- [packages/corsair/core/cloud/routes.ts](packages/corsair/core/cloud/routes.ts)
- [packages/corsair/core/cloud/url.ts](packages/corsair/core/cloud/url.ts)
- [packages/corsair/core/cloud/v1/errors.ts](packages/corsair/core/cloud/v1/errors.ts)
- [packages/corsair/core/cloud/v1/http.ts](packages/corsair/core/cloud/v1/http.ts)
- [packages/corsair/core/cloud/v1/instance.ts](packages/corsair/core/cloud/v1/instance.ts)
- [packages/corsair/core/management/db.ts](packages/corsair/core/management/db.ts)
- [packages/corsair/core/permissions/approval-message.ts](packages/corsair/core/permissions/approval-message.ts)
- [packages/corsair/hub.ts](packages/corsair/hub.ts)
- [packages/corsair/hub/config.ts](packages/corsair/hub/config.ts)
- [packages/corsair/hub/connect.ts](packages/corsair/hub/connect.ts)
- [packages/corsair/hub/contracts/environment.ts](packages/corsair/hub/contracts/environment.ts)
- [packages/corsair/hub/contracts/tunnel.ts](packages/corsair/hub/contracts/tunnel.ts)
- [packages/corsair/hub/delivery.ts](packages/corsair/hub/delivery.ts)
- [packages/corsair/hub/index.ts](packages/corsair/hub/index.ts)
- [packages/corsair/hub/permission.ts](packages/corsair/hub/permission.ts)
- [packages/corsair/hub/resolve-delivery-url.ts](packages/corsair/hub/resolve-delivery-url.ts)
- [packages/corsair/hub/signing/envelope.ts](packages/corsair/hub/signing/envelope.ts)
- [packages/corsair/hub/signing/index.ts](packages/corsair/hub/signing/index.ts)
- [packages/corsair/hub/types.ts](packages/corsair/hub/types.ts)
- [packages/corsair/tests/approval-message.test.ts](packages/corsair/tests/approval-message.test.ts)
- [packages/corsair/tests/auth-missing-message.test.ts](packages/corsair/tests/auth-missing-message.test.ts)
- [packages/corsair/tests/cloud/client.test.ts](packages/corsair/tests/cloud/client.test.ts)
- [packages/corsair/tests/cloud/index.test.ts](packages/corsair/tests/cloud/index.test.ts)
- [packages/corsair/tests/cloud/manage.test.ts](packages/corsair/tests/cloud/manage.test.ts)
- [packages/corsair/tests/execute.test.ts](packages/corsair/tests/execute.test.ts)
- [packages/corsair/tests/hub-config.test.ts](packages/corsair/tests/hub-config.test.ts)
- [packages/corsair/tests/hub-environment.test.ts](packages/corsair/tests/hub-environment.test.ts)
- [packages/corsair/tests/hub-instance-header.test.ts](packages/corsair/tests/hub-instance-header.test.ts)
- [packages/corsair/tests/post-hub-connect-session.test.ts](packages/corsair/tests/post-hub-connect-session.test.ts)
- [packages/corsair/tests/tunnel.test.ts](packages/corsair/tests/tunnel.test.ts)
- [packages/corsair/tunnel.ts](packages/corsair/tunnel.ts)
- [packages/corsair/tunnel/browser-delivery.ts](packages/corsair/tunnel/browser-delivery.ts)
- [packages/corsair/tunnel/index.ts](packages/corsair/tunnel/index.ts)
- [packages/corsair/workflows/execute.ts](packages/corsair/workflows/execute.ts)

</details>



## Purpose & Scope
This page covers the architecture of Corsair Hub integration, focusing on how remote Corsair Hub instances communicate securely with local or self-hosted Corsair application runtimes. It details environment slug detection (`ck_dev_`, `ck_prod_`, `ck_cloud_`), delivery URL resolution, browser versus server delivery transports, HMAC-SHA256 envelope signing, and JTI/nonce replay protection implemented in `packages/corsair/hub` and `packages/corsair/tunnel`.

Sources:
- `packages/corsair/hub/index.ts:1-221` [packages/corsair/hub/index.ts:1-221]()
- `packages/corsair/tunnel/index.ts:1-747` [packages/corsair/tunnel/index.ts:1-746]()

---

## Environment Slugs & Delivery URL Resolution
Corsair Hub projects are categorized by API key prefixes known as environment slugs. The function `inferHubEnvironmentSlug` inspects the project API key to determine whether the runtime is operating in development, production, or cloud mode.

- **Development (`ck_dev_`)**: Uses browser delivery via query parameters (`?d=<token>`). Automatically configures or resolves a localhost tunnel URL if enabled.
- **Production (`ck_prod_`)**: Uses server-to-server delivery via HTTP POST with an HMAC-signed envelope sent to a registered public delivery URL.
- **Cloud (`ck_cloud_`)**: Operates on Corsair Cloud VMs (`ck_cloud_`), where keys do not require a separate signing secret since the hosted runtime manages encryption natively.

Config normalization and environment inference are handled by `normalizeHubConfig` and `inferHubEnvironmentSlug` in configuration utilities.

```mermaid
graph TD
    A["HubConfigInput"] --> B["normalizeHubConfig"]
    B --> C["inferHubEnvironmentSlug"]
    C --> D["ck_dev_ -> Development / Browser Delivery"]
    C --> E["ck_prod_ -> Production / Server Delivery"]
    C --> F["ck_cloud_ -> Cloud VM Mode"]

    sub-graph-sources
        style A fill:none
        style B fill:none
        style C fill:none
        style D fill:none
        style E fill:none
        style F fill:none
    end
```
*Figure 1: Environment slug inference from project API keys.*

Sources:
- `packages/corsair/hub/config.ts:26-110` [packages/corsair/hub/config.ts:26-110]()
- `packages/corsair/hub/types.ts:1-44` [packages/corsair/hub/types.ts:1-44]()

---

## Browser vs. Server Delivery Transports
Depending on the environment slug, Corsair routes deliveries through one of two distinct transport mechanisms:

1. **Browser Delivery (`GET`)**: Used primarily during local development (`ck_dev_`). Hub redirects the browser to the local Corsair instance appending a short-lived token via the `?d` query parameter (`handleHubDeliveryGet`). The app decodes and verifies the token using `verifyBrowserDeliveryToken`, consumes the replay key via `consumeDeliveryReplayKey`, and completes the credential exchange or synchronization before redirecting back to the hub success URL.
2. **Server Delivery (`POST`)**: Used in production (`ck_prod_`). Hub sends a signed JSON envelope via an HTTP POST request to the application's webhook or tunnel endpoint (`handleHubDeliveryPost`). The application validates headers (`x-corsair-signature`, `x-corsair-timestamp`, `x-corsair-nonce`) using `verifySignedTunnelDelivery`.

```mermaid
graph TD
    Hub["Hub Server"] -->|Development ck_dev_| Browser["Browser GET ?d=token"]
    Hub -->|Production ck_prod_| Server["Server POST /api/corsair"]
    
    Browser -->|handleHubDeliveryGet| LocalApp["Local Corsair App"]
    Server -->|handleHubDeliveryPost| LocalApp

    sub-graph-sources
        style Hub fill:none
        style Browser fill:none
        style Server fill:none
        style LocalApp fill:none
    end
```
*Figure 2: Routing delivery payloads based on transport mechanics.*

Sources:
- `packages/corsair/hub/delivery.ts:79-252` [packages/corsair/hub/delivery.ts:79-252]()
- `packages/corsair/tunnel/index.ts:203-230` [packages/corsair/tunnel/index.ts:203-230]()

---

## HMAC-SHA256 Signing & Tunnel Envelopes
Production server deliveries rely on signed tunnel envelopes to guarantee integrity and authenticity. A `TunnelEnvelope` contains a discriminator `type` (matching a `TunnelType` such as `'webhook'`, `'oauth.callback'`, `'permission.approve'`, `'run'`, or `'probe'`) and an arbitrary `payload`.

The signing mechanism uses HMAC-SHA256 over the serialized JSON envelope body utilizing the project's per-project `signingSecret`. Headers attached to the request are typed as `SignedDeliveryHeaders`:

- `x-corsair-signature`: HMAC-SHA256 hex digest prefixed with `sha256=`
- `x-corsair-timestamp`: Epoch seconds when the envelope was signed
- `x-corsair-project`: Project identifier (`proj_*`)
- `x-corsair-nonce`: Unique UUID per delivery request

The function `signDeliveryEnvelope` builds the signature on the Hub side, while `verifySignedTunnelDelivery` validates it on the application side.

Sources:
- `packages/corsair/hub/contracts/tunnel.ts:10-40` [packages/corsair/hub/contracts/tunnel.ts:10-40]()
- `packages/corsair/hub/contracts/tunnel.ts:135-146` [packages/corsair/hub/contracts/tunnel.ts:135-146]()
- `packages/corsair/hub/signing/envelope.ts:22-131` [packages/corsair/hub/signing/envelope.ts:22-131]()

---

## Nonce & JTI Replay Protection
To protect against replay attacks, Corsair enforces two strict validation layers:

1. **Timestamp Sliding Window**: Incoming request timestamps must fall within `SIGNED_TUNNEL_REPLAY_WINDOW_MS` of current system time (`verifySignedTunnelDelivery`).
2. **JTI / Nonce Guard**: Browser delivery tokens contain a unique JWT ID (`jti`) which is checked against a replay guard via `consumeDeliveryReplayKey` with a TTL defined by `BROWSER_DELIVERY_TTL_MS`.

```mermaid
graph TD
    Req["Incoming Delivery Request"] --> CheckTime["Verify Timestamp Window"]
    CheckTime -->|Outside Window| Reject1["Reject: Expired Timestamp"]
    CheckTime -->|Inside Window| CheckSig["Verify HMAC-SHA256 Signature"]
    CheckSig -->|Invalid| Reject2["Reject: Invalid Signature"]
    CheckSig -->|Valid| CheckNonce["consumeDeliveryReplayKey / jti check"]
    CheckNonce -->|Already Consumed| Reject3["Reject: Replayed Delivery"]
    CheckNonce -->|Unseen| Accept["Accept and Execute Payload"]

    sub-graph-sources
        style Req fill:none
        style CheckTime fill:none
        style Reject1 fill:none
        style CheckSig fill:none
        style Reject2 fill:none
        style CheckNonce fill:none
        style Reject3 fill:none
        style Accept fill:none
    end
```
*Figure 3: Verification pipeline and replay guard execution.*

Sources:
- `packages/corsair/hub/signing/envelope.ts:139-205` [packages/corsair/hub/signing/envelope.ts:139-205]()
- `packages/corsair/hub/delivery.ts:108-118` [packages/corsair/hub/delivery.ts:108-118]()

---

## Request Handling: `processCorsair` & `handleHubDeliveryRequest`
Application frameworks mount Corsair via helper handlers that feed incoming HTTP requests into `processCorsair` or `handleHubDeliveryRequest`. These functions inspect method types, route paths, and headers, dispatching payloads to the appropriate tunnel handler (e.g., webhook processing, workflow step execution via `executeWorkflowRun`, or credential delivery).

Sources:
- `packages/corsair/tunnel/index.ts:1-747` [packages/corsair/tunnel/index.ts:1-746]()
- `packages/corsair/hub/delivery.ts:50-55` [packages/corsair/hub/delivery.ts:50-55]()

---

# Page: Managed OAuth, Managed Pricing & Hub Contracts

# Managed OAuth, Managed Pricing & Hub Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/src/app/page.tsx](demo/testing/src/app/page.tsx)
- [demo/testing/src/scripts/test-hub.ts](demo/testing/src/scripts/test-hub.ts)
- [packages/corsair/core/utils/plugin-auth.ts](packages/corsair/core/utils/plugin-auth.ts)
- [packages/corsair/hub/announce.ts](packages/corsair/hub/announce.ts)
- [packages/corsair/hub/client/http.ts](packages/corsair/hub/client/http.ts)
- [packages/corsair/hub/connect-status.ts](packages/corsair/hub/connect-status.ts)
- [packages/corsair/hub/contracts/connect-api.ts](packages/corsair/hub/contracts/connect-api.ts)
- [packages/corsair/hub/contracts/managed-pricing-api.ts](packages/corsair/hub/contracts/managed-pricing-api.ts)
- [packages/corsair/hub/credentials-delivery.ts](packages/corsair/hub/credentials-delivery.ts)
- [packages/corsair/hub/integration-credentials-delivery.ts](packages/corsair/hub/integration-credentials-delivery.ts)
- [packages/corsair/hub/internal/delivery-replay-guard.ts](packages/corsair/hub/internal/delivery-replay-guard.ts)
- [packages/corsair/hub/internal/provision.ts](packages/corsair/hub/internal/provision.ts)
- [packages/corsair/hub/managed-oauth.ts](packages/corsair/hub/managed-oauth.ts)
- [packages/corsair/hub/managed-pricing-auth.ts](packages/corsair/hub/managed-pricing-auth.ts)
- [packages/corsair/hub/managed-pricing-jobs.ts](packages/corsair/hub/managed-pricing-jobs.ts)
- [packages/corsair/hub/report-connection-status.ts](packages/corsair/hub/report-connection-status.ts)
- [packages/corsair/hub/sdk-version.ts](packages/corsair/hub/sdk-version.ts)
- [packages/corsair/hub/setup-introspect.ts](packages/corsair/hub/setup-introspect.ts)
- [packages/corsair/oauth/renewal.ts](packages/corsair/oauth/renewal.ts)
- [packages/corsair/tests/credentials-delivery-report.test.ts](packages/corsair/tests/credentials-delivery-report.test.ts)
- [packages/corsair/tests/delivery-replay-guard.test.ts](packages/corsair/tests/delivery-replay-guard.test.ts)
- [packages/corsair/tests/hub-delivery-replay.test.ts](packages/corsair/tests/hub-delivery-replay.test.ts)
- [packages/corsair/tests/managed-oauth-report.test.ts](packages/corsair/tests/managed-oauth-report.test.ts)
- [packages/corsair/tests/managed-pricing-auth.test.ts](packages/corsair/tests/managed-pricing-auth.test.ts)
- [packages/corsair/tests/managed-pricing-failed-when.test.ts](packages/corsair/tests/managed-pricing-failed-when.test.ts)
- [packages/corsair/tests/managed-pricing-jobs-no-kinds.test.ts](packages/corsair/tests/managed-pricing-jobs-no-kinds.test.ts)
- [packages/corsair/tests/managed-pricing-jobs.test.ts](packages/corsair/tests/managed-pricing-jobs.test.ts)
- [packages/corsair/tests/managed-pricing-refund.test.ts](packages/corsair/tests/managed-pricing-refund.test.ts)
- [packages/corsair/tests/subscription-renewal.test.ts](packages/corsair/tests/subscription-renewal.test.ts)
- [packages/firecrawl/index.ts](packages/firecrawl/index.ts)
- [packages/firecrawl/package.json](packages/firecrawl/package.json)
- [packages/onedrive/index.ts](packages/onedrive/index.ts)
- [packages/onedrive/managed-webhook.test.ts](packages/onedrive/managed-webhook.test.ts)
- [packages/onedrive/package.json](packages/onedrive/package.json)
- [packages/outlook/index.ts](packages/outlook/index.ts)
- [packages/outlook/managed-webhook.test.ts](packages/outlook/managed-webhook.test.ts)
- [packages/outlook/package.json](packages/outlook/package.json)
- [packages/sharepoint/index.ts](packages/sharepoint/index.ts)
- [packages/sharepoint/package.json](packages/sharepoint/package.json)
- [packages/sharepoint/webhooks/list-changes.ts](packages/sharepoint/webhooks/list-changes.ts)
- [packages/sharepoint/webhooks/types.ts](packages/sharepoint/webhooks/types.ts)
- [packages/sharepoint/webhooks/verify-client-state.test.ts](packages/sharepoint/webhooks/verify-client-state.test.ts)
- [packages/sharepoint/webhooks/webhooks.test.ts](packages/sharepoint/webhooks/webhooks.test.ts)
- [packages/teams/index.ts](packages/teams/index.ts)
- [packages/teams/package.json](packages/teams/package.json)

</details>



The purpose of this page is to document Corsair's Hub communication mechanisms, managed pricing and per-call accounting protocols, connection introspection contracts, and SDK version negotiation routines. These modules govern how the local runtime securely interfaces with the hosted Corsair Hub plane for credential minting, usage telemetry, and tenant onboarding state.

---

## 1. Hub HTTP Client & SDK Version Negotiation

The Hub HTTP client manages all downstream and upstream communication between the local Corsair runtime and the hosted Hub API endpoints. Every request automatically injects authorization headers, instance pinning keys, delivery URLs for development modes, and SDK version headers to ensure compatibility.

The runtime version is defined statically in `[packages/corsair/hub/sdk-version.ts:2-2]()` via `CORSAIR_SDK_VERSION`, which is injected into HTTP requests through `corsairSdkVersionHeader()` in `[packages/corsair/hub/client/http.ts:10-12]()`. 

The client exposes two primary communication wrappers: `hubApiPost` and `hubApiGet`. The `hubApiPost` function constructs a JSON request to the normalized Hub API endpoint, appending the project API key, application delivery URL headers, instance keys, and version identifiers:

```typescript
export async function hubApiPost<T>(input: {
	hub: HubConfig;
	path: string;
	body: unknown;
	notFoundMessage?: string;
	parseResponse: (payload: unknown) => T;
	extraHeaders?: Record<string, string>;
	signal?: AbortSignal;
}): Promise<T>
```
*Cited from `[packages/corsair/hub/client/http.ts:130-161]()`.*

When Hub responds with error codes, `throwHubApiError` intercepts responses and parses payloads using `parseHubReconnectBody`. If a `reconnect_required` payload is detected, it throws a typed `ReconnectRequiredError` carrying scoped connect metadata [packages/corsair/hub/client/http.ts:96-117]().

Sources: `[packages/corsair/hub/client/http.ts:1-188]()`, `[packages/corsair/hub/sdk-version.ts:1-2]()`

---

## 2. Managed Pricing Authentication & Per-Call Accounting

For plugins configured with `managed_pricing`, the local runtime does not store static API keys or long-lived credentials. Instead, it requests ephemeral, per-call provider API keys from Hub dynamically before executing operations [packages/corsair/hub/managed-pricing-auth.ts:138-142]().

### Key Acquisition and Caching

The `getManagedPricingApiKey()` function coordinates credential retrieval. It scopes cache entries in-process using `managedPricingHubScope()` to isolate credentials across distinct Hub authorities, project API keys, and instance keys [packages/corsair/hub/managed-pricing-auth.ts:72-91](). 

```typescript
export async function getManagedPricingApiKey(
	ctx: ManagedPricingAuthContext,
	options: GetManagedPricingApiKeyOptions,
): Promise<ManagedPricingApiKeyResult>
```
*Cited from `[packages/corsair/hub/managed-pricing-auth.ts:138-141]()`.*

Per-call accounting relies heavily on `idempotencyKey` parameters. When an idempotency key is supplied, caching is bypassed to guarantee that Hub accounts for every single execution without allowing cached credentials to bypass billing meters [packages/corsair/hub/managed-pricing-auth.ts:30-36]().

### Outcome Reporting and Failed-When Contracts

Managed pricing endpoints evaluate operation outcomes to issue automatic refunds or credit adjustments when upstream providers return pseudo-success error states (e.g., HTTP 200 responses containing error payloads) [packages/corsair/tests/managed-pricing-refund.test.ts:107-113](). 

Hub contract types define `ManagedPricingFailedWhen` criteria, specifying dot-notation paths and expected values or empty checks that flag a successful HTTP response as an operational failure:

```typescript
export type ManagedPricingFailedWhen =
	| { path: string; equals: boolean | number | string }
	| { path: string; empty: true };
```
*Cited from `[packages/corsair/hub/contracts/managed-pricing-api.ts:36-39]()`.*

When a response matches a `failed_when` condition, the runtime dispatches a usage outcome payload to Hub to trigger credit returns [packages/corsair/tests/managed-pricing-refund.test.ts:115-128]().

Sources: `[packages/corsair/hub/managed-pricing-auth.ts:1-217]()`, `[packages/corsair/hub/contracts/managed-pricing-api.ts:1-116()()`, `[packages/corsair/tests/managed-pricing-refund.test.ts:1-203]()`

---

## 3. Connect API & Setup Introspection Contracts

The connect API layer handles onboarding manifests and permission session generation. The runtime introspects loaded plugins and database bindings to build structured onboarding manifests via `buildConnectPluginManifestFromContext()` [packages/corsair/hub/setup-introspect.ts:103-107]().

### Manifest Generation & Auth Kinds

The setup introspector maps internal plugin authentication types into normalized `ConnectAuthKind` enums (`oauth`, `api_key`, `bot_token`) [packages/corsair/hub/setup-introspect.ts:51-59](). Editable account fields are filtered to exclude internal system fields like access tokens, refresh tokens, and expiration timestamps [packages/corsair/hub/setup-introspect.ts:24-73]().

```typescript
export type ConnectPluginManifestEntry = {
	plugin: string;
	providerName: string;
	authKind: ConnectAuthKind;
	credentialFields?: string[];
	alreadyConfigured?: boolean;
	oauthMode?: HubOAuthMode;
	oauthUrl?: string;
	setupError?: string;
};
```
*Cited from `[packages/corsair/hub/contracts/connect-api.ts:12-21]()`.*

Incoming connect session responses are validated and parsed through `parseConnectSessionResponse()`, ensuring structural integrity of `connectUrl`, `token`, and `projectId` before surfacing connection overlays [packages/corsair/hub/contracts/connect-api.ts:119-152]().

Sources: `[packages/corsair/hub/contracts/connect-api.ts:1-243]()`, `[packages/corsair/hub/setup-introspect.ts:1-228]()`

---

## 4. Connection Status Reporting & Webhook Tenant Linking

The runtime continuously reports connection health and verification status back to Hub via fire-and-frequent telemetry or awaitable link registration functions [packages/corsair/hub/report-connection-status.ts:80-98,170-175]().

### Status Reporting Input Structure

```typescript
export type ReportConnectionStatusInput = {
	tenantId: string;
	plugin: string;
	authType: AuthTypes;
	status: ConnectAuthStatusLevel;
	connected: boolean;
	verified: boolean;
	missingFields?: string[];
	webhookLink?: WebhookTenantLink;
	webhookSecret?: string;
};
```
*Cited from `[packages/corsair/hub/report-connection-status.ts:13-26]()`.*

When subscriptions or OAuth connections are established, `registerHubWebhookTenantLink()` transmits provider-side routing identifiers and verification secrets to Hub. This enables Hub to route inbound webhook notifications directly to the correct tenant [packages/corsair/hub/report-connection-status.ts:80-98](). Telemetry failures are caught silently to prevent status reporting disruptions from blocking core application workflows [packages/corsair/hub/report-connection-status.ts:110-113]().

Sources: `[packages/corsair/hub/report-connection-status.ts:1-228]()`

---

## 5. System Architecture & Code Entity Mapping

The following diagrams bridge natural language concepts to concrete code entities within `packages/corsair/hub/`.

### Hub Client & Managed Pricing Data Flow

```mermaid
graph TD
    A["CorsairRuntime"] -->|"getManagedPricingApiKey"| B["managed-pricing-auth.ts"]
    B -->|"managedPricingHubScope"| C["managed-pricing-auth.ts"]
    B -->|"hubApiPost"| D["client/http.ts"]
    D -->|"corsairSdkVersionHeader"| E["sdk-version.ts"]
    D -->|"POST /managed-pricing/credentials"| F["HubAPI"]
    F -->|"parseManagedPricingCredentialsResponse"| G["contracts/managed-pricing-api.ts"]
    G -->|"ManagedPricingApiKeyResult"| B
    B -->|"Execution & Outcome Check"| H["managed-pricing-refund.test.ts"]

    subgraph "Code Entities"
    B
    D
    E
    G
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `[packages/corsair/hub/managed-pricing-auth.ts:1-217](), [packages/corsair/hub/client/http.ts:1-188](), [packages/corsair/hub/sdk-version.ts:1-2](), [packages/corsair/hub/contracts/managed-pricing-api.ts:1-115]()`*

### Setup Introspection & Connection Status Lifecycle

```mermaid
graph TD
    I["CorsairInstance"] -->|"buildConnectPluginManifest"| J["setup-introspect.ts"]
    J -->|"getPluginAuthStatus"| K["core/auth/plugin-auth-status.ts"]
    J -->|"toConnectAuthKind"| L["setup-introspect.ts"]
    J -->|"ConnectPluginManifestEntry"| M["contracts/connect-api.ts"]
    N["OAuth / Subscribe Hook"] -->|"registerHubWebhookTenantLink"| O["report-connection-status.ts"]
    O -->|"hubApiPost /connections/report"| P["client/http.ts"]
    P -->|"POST /connections/report"| Q["HubConnectionsAPI"]

    subgraph "Code Entities"
    J
    M
    O
    P
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `[packages/corsair/hub/setup-introspect.ts:1-228](), [packages/corsair/hub/contracts/connect-api.ts:1-243](), [packages/corsair/hub/report-connection-status.ts:1-228](), [packages/corsair/hub/client/http.ts:1-188]()`*

---

# Page: Local Tunnels & frpc Binaries

# Local Tunnels & frpc Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/commands/http.command.ts](packages/cli/src/commands/http.command.ts)
- [packages/cli/src/lib/banner.ts](packages/cli/src/lib/banner.ts)
- [packages/corsair/core/auth/auth-missing-message.ts](packages/corsair/core/auth/auth-missing-message.ts)
- [packages/corsair/hub.ts](packages/corsair/hub.ts)
- [packages/corsair/hub/config.ts](packages/corsair/hub/config.ts)
- [packages/corsair/hub/connect.ts](packages/corsair/hub/connect.ts)
- [packages/corsair/hub/contracts/environment.ts](packages/corsair/hub/contracts/environment.ts)
- [packages/corsair/hub/contracts/tunnel.ts](packages/corsair/hub/contracts/tunnel.ts)
- [packages/corsair/hub/delivery.ts](packages/corsair/hub/delivery.ts)
- [packages/corsair/hub/index.ts](packages/corsair/hub/index.ts)
- [packages/corsair/hub/permission.ts](packages/corsair/hub/permission.ts)
- [packages/corsair/hub/resolve-delivery-url.ts](packages/corsair/hub/resolve-delivery-url.ts)
- [packages/corsair/hub/signing/envelope.ts](packages/corsair/hub/signing/envelope.ts)
- [packages/corsair/hub/signing/index.ts](packages/corsair/hub/signing/index.ts)
- [packages/corsair/hub/tunnel/frpc-binary.ts](packages/corsair/hub/tunnel/frpc-binary.ts)
- [packages/corsair/hub/tunnel/run-tunnel.ts](packages/corsair/hub/tunnel/run-tunnel.ts)
- [packages/corsair/hub/tunnel/tunnel-lock.ts](packages/corsair/hub/tunnel/tunnel-lock.ts)
- [packages/corsair/hub/types.ts](packages/corsair/hub/types.ts)
- [packages/corsair/scripts/frpc-release.json](packages/corsair/scripts/frpc-release.json)
- [packages/corsair/scripts/postinstall-frpc.mjs](packages/corsair/scripts/postinstall-frpc.mjs)
- [packages/corsair/tests/auth-missing-message.test.ts](packages/corsair/tests/auth-missing-message.test.ts)
- [packages/corsair/tests/execute.test.ts](packages/corsair/tests/execute.test.ts)
- [packages/corsair/tests/frpc-binary.test.ts](packages/corsair/tests/frpc-binary.test.ts)
- [packages/corsair/tests/hub-environment.test.ts](packages/corsair/tests/hub-environment.test.ts)
- [packages/corsair/tests/post-hub-connect-session.test.ts](packages/corsair/tests/post-hub-connect-session.test.ts)
- [packages/corsair/tests/tunnel-lock.test.ts](packages/corsair/tests/tunnel-lock.test.ts)
- [packages/corsair/tests/tunnel.test.ts](packages/corsair/tests/tunnel.test.ts)
- [packages/corsair/tunnel.ts](packages/corsair/tunnel.ts)
- [packages/corsair/tunnel/browser-delivery.ts](packages/corsair/tunnel/browser-delivery.ts)
- [packages/corsair/tunnel/index.ts](packages/corsair/tunnel/index.ts)
- [packages/corsair/workflows/execute.ts](packages/corsair/workflows/execute.ts)
- [packages/frpc-darwin-arm64/README.md](packages/frpc-darwin-arm64/README.md)
- [packages/frpc-darwin-arm64/package.json](packages/frpc-darwin-arm64/package.json)

</details>



This page details the implementation of Corsair's local tunneling subsystem, responsible for bridging remote Corsair Hub webhooks and management events to a local development machine via embedded `frpc` (Fast Reverse Proxy client) binaries, process locks, cryptographically signed HTTP envelopes, and the Corsair CLI `http`/`tunnel` commands.

---

## 1. frpc Binary Resolution & Platform Packages

Corsair distributes platform-specific Fast Reverse Proxy client (`frpc`) binaries through isolated optional dependencies named `@corsair-dev/frpc-<platform>-<arch>` [packages/corsair/hub/tunnel/frpc-binary.ts:31](). NPM, pnpm, and yarn automatically select and install only the package matching the host operating system and CPU architecture.

The core resolution logic is handled by `resolveFrpcBinary()`, which checks three tiers sequentially [packages/corsair/hub/tunnel/frpc-binary.ts:101-116]():
1. **Environment Override:** Inspects the `CORSAIR_FRP_BIN` environment variable for an explicit path override [packages/corsair/hub/tunnel/frpc-binary.ts:102-103]().
2. **Platform Package:** Resolves the installed `@corsair-dev/frpc-<platform>-<arch>` package location via `platformPackageBinary()` using `nodeRequire().resolve()` [packages/corsair/hub/tunnel/frpc-binary.ts:30-42, 105-106]().
3. **Postinstall Cache:** Falls back to the global download cache path returned by `frpcCacheBinary()` (`~/.cache/corsair/frpc/<version>/<platform>-<arch>/frpc`) [packages/corsair/hub/tunnel/frpc-binary.ts:58-70, 108-109]().

On non-Windows platforms, `ensureExecutable()` validates and applies the executable permission bit (`+x`) to prevent `EACCES` errors during `spawn()` operations [packages/corsair/hub/tunnel/frpc-binary.ts:86-99]().

```mermaid
graph TD
    Start["Start resolveFrpcBinary()"] --> EnvCheck{"CORSAIR_FRP_BIN set?"}
    EnvCheck -- Yes --> ValidateEnv["Verify override path exists"]
    ValidateEnv --> ReturnEnv["Return override binary path"]
    EnvCheck -- No --> PkgCheck{"Platform package installed?"}
    PkgCheck -- Yes --> ReturnPkg["Return package binary path"]
    PkgCheck -- No --> CacheCheck{"Cache binary exists?"}
    CacheCheck -- Yes --> ReturnCache["Return cached binary path"]
    CacheCheck -- No --> ThrowError["Throw missing binary error with pnpm/npm instructions"]

    subgraph "Code Entity Space"
        Start
        EnvCheck
        ValidateEnv
        PkgCheck
        CacheCheck
        ReturnEnv
        ReturnPkg
        ReturnCache
        ThrowError
    end
```
*Sources: `packages/corsair/hub/tunnel/frpc-binary.ts:30-116`*

---

## 2. Tunnel Lock & Lifecycle Management

To prevent multiple concurrent developer instances from contending for the same remote subdomain or port-forwarding allocation on Corsair Hub, the tunnel subsystem employs a locking mechanism (`packages/corsair/hub/tunnel/tunnel-lock.ts`). The tunnel lock coordinates process lifecycles, ensuring graceful startup, health checking, and stale lock reclamation when CLI sessions terminate unexpectedly.

Sources: `packages/corsair/hub/tunnel/tunnel-lock.ts`

---

## 3. Run-Tunnel & Inbound Envelopes

When Corsair Hub communicates with a local app or cloud instance, it dispatches typed requests encapsulated within a signed JSON envelope (`TunnelEnvelope`) [packages/corsair/hub/contracts/tunnel.ts:140-145](). Inbound traffic is validated using HMAC-SHA256 signatures and timestamp window checks to protect against replay attacks [packages/corsair/hub/signing/envelope.ts:139-170]().

Supported `TunnelType` values include `webhook`, `oauth.callback`, `run`, `probe`, `connect.create_link`, and `connections.sync` [packages/corsair/hub/contracts/tunnel.ts:10-21](). Workflow execution (`run`) and read-only authoring probes (`probe`) require explicit runtime opt-in via `allowWorkflowExecution` to prevent unauthorized code evaluation [packages/corsair/hub/contracts/tunnel.ts:34-40, packages/corsair/hub/types.ts:27-31]().

```mermaid
graph TD
    Incoming["Incoming HTTP POST Request"] --> ReadHeaders["Extract x-corsair-signature & x-corsair-timestamp"]
    ReadHeaders --> VerifyEnv["verifySignedTunnelDelivery()"]
    VerifyEnv -- Invalid / Expired --> Reject["Return HTTP 401/400 Error"]
    VerifyEnv -- Valid --> ParseBody["Parse TunnelEnvelope { type, payload }"]
    ParseBody --> RouteType{Route by TunnelType}
    RouteType -- webhook --> HandleWebhook["processWebhook()"]
    RouteType -- oauth.callback --> HandleOAuth["processOAuthCallback()"]
    RouteType -- run --> HandleRun["executeWorkflowRun()"]
    RouteType -- probe --> HandleProbe["runReadonlyProbe()"]

    subgraph "Code Entity Space"
        VerifyEnv
        ParseBody
        HandleWebhook
        HandleOAuth
        HandleRun
        HandleProbe
    end
```
*Sources: `packages/corsair/hub/contracts/tunnel.ts:10-40`, `packages/corsair/hub/signing/envelope.ts:139-205`, `packages/corsair/tunnel/index.ts:15-30`*

---

## 4. CLI HTTP / Tunnel Command

The Corsair CLI provides the `http` and `tunnel` command family (`packages/cli/src/commands/http.command.ts`) to streamline local webhook development. When invoked, it:
1. Resolves project credentials and Hub configuration.
2. Resolves the local `frpc` binary via `resolveFrpcBinary()`.
3. Spawns the tunneling process to establish a secure data channel with Corsair Hub.
4. Prints the active tunnel URL banner (`packages/cli/src/lib/banner.ts`) for local endpoint configuration.

Sources: `packages/cli/src/commands/http.command.ts`, `packages/cli/src/lib/banner.ts`, `packages/corsair/hub/tunnel/frpc-binary.ts`

---

# Page: Permission System

# Permission System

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



The Corsair permission system provides a human-in-the-loop safety layer for AI agents. It gates endpoint execution based on risk levels and user-defined policies, allowing sensitive actions (like deleting a repository or sending an email) to be held for manual approval.

The system is built around a **Permission Matrix** that maps `PermissionMode` to `EndpointRiskLevel`, resulting in a `PermissionPolicy` (allow, deny, or require approval).

### System Overview

When an endpoint is called through a bound Corsair client, it passes through `bindEndpointsRecursively()` where `enforcePermission()` is evaluated [packages/corsair/core/endpoints/bind.ts:87-162](). If the policy resolves to `require_approval`, the execution is suspended, and a record is created in the database [packages/corsair/core/endpoints/bind.ts:32-38]().

#### Natural Language to Code Entity Permission Flow

The following diagram bridges natural language inputs from AI agents to the internal execution and permission evaluation functions in the codebase.

**Natural Language to Permission Enforcement Flow**
```mermaid
graph TD
    User["UserRequest('Delete repo')"] --> Agent["LLMAgent(OpenAI/Anthropic)"]
    Agent --> ToolCall["MCPToolCall(github.repositories.delete)"]
    ToolCall --> BoundFn["BoundEndpointFn(packages/corsair/core/endpoints/bind.ts)"]
    
    subgraph "Permission Guard Evaluation"
        BoundFn --> Enforce["enforcePermission(packages/corsair/core/permissions/index.ts)"]
        Enforce --> Eval["evaluatePermission(packages/corsair/core/permissions/index.ts)"]
        Eval --> Policy{"PermissionPolicy"}
    end

    Policy -- "allow" --> Execute["ExecutePluginAPI"]
    Policy -- "deny" --> Error["ThrowPermissionRequiredError"]
    Policy -- "require_approval" --> Queue["PersistToCorsairPermissionsTable"]
    
    Queue --> Blocked["ReturnPendingStatusAndReviewURL"]
    Blocked --> UserReview["UserApprovesViaUI"]
```
**Sources:** [packages/corsair/core/endpoints/bind.ts:87-162](), [packages/corsair/core/permissions/index.ts:1-50]()

---

### Core Components

#### 1. Permission Matrix & Risk Levels
Every endpoint in a plugin is assigned an `EndpointRiskLevel` (`read`, `write`, or `destructive`) [packages/corsair/core/plugins/index.ts:37-41](). The `PermissionMode` configured at the plugin or global level determines the default behavior for these risks.

| Mode | Read | Write | Destructive |
| :--- | :--- | :--- | :--- |
| `open` | allow | allow | allow |
| `cautious` | allow | allow | require_approval |
| `strict` | allow | require_approval | deny |
| `readonly` | allow | deny | deny |

**Sources:** [packages/corsair/core/plugins/index.ts:37-53]()

#### 2. Permission Policy Overrides
Developers can override the matrix for specific endpoints using dot-notation paths in plugin configuration [packages/corsair/core/plugins/index.ts:117-132]().

For details on evaluation logic, `runWithMode` / `runReadonly` scopes, and per-endpoint overrides, see **[Permission Modes & Policy Evaluation](#5.1)**.

#### 3. The Approval Queue & State Machine
The database tracks pending permissions through a strict lifecycle. A permission request moves through several statuses: `pending` → `approved` → `executing` → `completed`.

**Permission State Machine and Code Entities**
```mermaid
stateDiagram-v2
    [*] --> pending: enforcePermission() returns 'require_approval'
    pending --> approved: Human signs off via UI / Hub
    pending --> expired: parseDurationMs() timeout reached
    pending --> denied: Human rejects request
    approved --> executing: executePermission() resumed
    executing --> completed: API call success
    executing --> failed: API call error
```
**Sources:** [packages/corsair/core/endpoints/bind.ts:32-38](), [packages/corsair/index.ts:105-106]()

#### 4. Execution & Resumption
Once a human approves a request, `executePermission()` [packages/corsair/index.ts:105-106]() resumes the operation, resolving arguments, switching to the correct tenant context, and invoking the underlying plugin endpoint.

For details on the approval table schema, timeout handling, message formatting, and UI snippets, see **[Approval Queue, Messages & UI Snippets](#5.2)**.

---

### Integration with MCP
The permission system integrates directly with Model Context Protocol (MCP) tool execution. When an action requires manual review, the agent receives an structured error or pending payload with a review link.

**Sources:** [packages/corsair/core/endpoints/bind.ts:32-38](), [packages/corsair/core/permissions/index.ts:1-40]()

### Related Pages
- **[Permission Modes & Policy Evaluation](#5.1)** — Detailed coverage of `PERMISSION_MATRIX`, async-local scopes (`runWithMode`, `runReadonly`), and override rules.
- **[Approval Queue, Messages & UI Snippets](#5.2)** — Detailed review of `corsair_permissions`, lifecycle transitions, timeouts, and UI approval snippets.

---

# Page: Permission Modes & Policy Evaluation

# Permission Modes & Policy Evaluation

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
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/src/permissions.ts](packages/ui/src/permissions.ts)
- [packages/ui/src/plugins/base.ts](packages/ui/src/plugins/base.ts)
- [packages/ui/src/plugins/cal/bookings-create.ts](packages/ui/src/plugins/cal/bookings-create.ts)
- [packages/ui/src/plugins/gmail/messages-send.ts](packages/ui/src/plugins/gmail/messages-send.ts)
- [packages/ui/src/plugins/googlecalendar/events-create.ts](packages/ui/src/plugins/googlecalendar/events-create.ts)
- [packages/ui/src/plugins/linear/issues-create.ts](packages/ui/src/plugins/linear/issues-create.ts)
- [packages/ui/src/plugins/slack/messages-post.ts](packages/ui/src/plugins/slack/messages-post.ts)
- [packages/ui/src/shared.ts](packages/ui/src/shared.ts)
- [packages/ui/src/snippets.ts](packages/ui/src/snippets.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope
This page details Corsair's human-in-the-loop permission system, which gates AI agent operations based on risk classification. It covers the `PERMISSION_MATRIX`, asynchronous execution scopes via `runWithMode` and `runReadonly`, granular per-plugin and per-endpoint overrides, and the `enforcePermission` middleware that pauses execution for pending approvals or denies unauthorized calls.

Sources: [packages/corsair/index.ts:30-31](), [packages/corsair/core/endpoints/bind.ts:30-38]()

---

## The Permission Matrix

Corsair classifies every endpoint into one of three risk levels (`read`, `write`, `destructive`) via `EndpointMetaEntry` definitions [packages/corsair/core/plugins/index.ts:38-41](). The global and per-plugin `PermissionMode` (`open`, `cautious`, `strict`, `readonly`) determines the operational policy (`allow`, `deny`, `require_approval`).

### Risk Levels
*   **`read`**: Safe inspection operations that only fetch data (e.g., `messages.list`).
*   **`write`**: Operations that create or modify state (e.g., `messages.post`).
*   **`destructive`**: Operations that delete data or create significant, irreversible side effects (e.g., `repositories.delete`).

### Matrix Definition
| Mode | `read` | `write` | `destructive` |
| :--- | :--- | :--- | :--- |
| **`open`** | `allow` | `allow` | `allow` |
| **`cautious`** | `allow` | `allow` | `require_approval` |
| **`strict`** | `allow` | `require_approval` | `deny` |
| **`readonly`** | `allow` | `deny` | `deny` |

Sources: [packages/corsair/core/plugins/index.ts:38-53](), [packages/corsair/core/permissions/index.ts:16-24]()

---

## Async-Local Scopes: `runWithMode` and `runReadonly`

To allow callers or workflow harnesses to temporarily elevate or restrict permissions dynamically without altering static configuration, Corsair provides AsyncLocalStorage-backed execution scopes: `runWithMode` and `runReadonly`.

### `runWithMode(mode, fn)`
Executes the provided asynchronous function `fn` under a constrained or elevated active `PermissionMode`. A caller-supplied mode only tightens permissions; it cannot relax restrictions configured server-side.

### `runReadonly(fn)`
Enforces a strict read-only boundary around a code block. When an execution runs inside a `runReadonly()` scope, any non-read endpoint (`write` or `destructive`) throws a `ReadonlyForbiddenError` immediately, bypassing standard permission queues.

**Readonly Scope Guard Flow**
```mermaid
graph TD
    A["CallerInvokesFn"] -->|"Inside runReadonly()"| B["assertReadonlyAllowed()"]
    B -->|"Risk Level == read"| C["Allow Execution"]
    B -->|"Risk Level == write / destructive"| D["Throw ReadonlyForbiddenError"]

    style B stroke-width:2px
    style D stroke-width:2px
```
Sources: [packages/corsair/index.ts:30-31](), [packages/corsair/core/endpoints/bind.ts:152-160]()

---

## Policy Evaluation & Overrides

When an endpoint is invoked, `evaluatePermission()` resolves the final policy by combining:
1.  **Caller Mode**: The active mode from `runWithMode` or `runReadonly`.
2.  **Config Mode**: The global or plugin-specific permission mode.
3.  **Endpoint Overrides**: Granular dot-notation overrides defined in plugin options (e.g., `'messages.post': 'require_approval'`) [packages/corsair/core/endpoints/bind.ts:165-177]().

### Natural Language to Code Mapping
The evaluation flow maps abstract intent to concrete enforcement checks within the binding and permission middleware.

**Permission Evaluation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentWantsToPostMessage"]
    end

    subgraph "CodeEntitySpace"
        B["boundFn"]
        C["assertReadonlyAllowed"]
        D["enforcePermission"]
        E["evaluatePermission"]
        F["PERMISSION_MATRIX"]
    end

    A -->|"Triggers"| B
    B -->|"Guards"| C
    B -->|"Evaluates"| D
    D -->|"Resolves"| E
    E -->|"Consults"| F

    style B stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [packages/corsair/core/endpoints/bind.ts:149-177](), [packages/corsair/core/permissions/index.ts:16-38]()

---

## Enforcement Middleware: `enforcePermission`

The `enforcePermission` middleware wraps bound endpoint execution (`bindEndpointsRecursively`), acting as the security gatekeeper.

### Lifecycle Steps
1.  **Policy Resolution**: Calls `evaluatePermission()` to establish whether the operation is `allow`, `deny`, or `require_approval`.
2.  **Immediate Allowance**: If `allow`, execution proceeds to the underlying client transport.
3.  **Denial**: If `deny`, a `PermissionRequiredError` or `ReadonlyForbiddenError` is thrown.
4.  **Approval Queue**: If `require_approval`:
    *   Inspects the `corsair_permissions` table for an existing `approved` record matching the request hash.
    *   If approved, execution proceeds and triggers completion hooks.
    *   If pending, generates a secure approval token and pauses execution, returning a review URL for human-in-the-loop authorization.

**Enforcement Architecture**
```mermaid
classDiagram
    class bindEndpointsRecursively {
        +operationPath: string
        +permissionsConfig: Object
    }
    class enforcePermission {
        +evaluatePermission()
        +database: CorsairDatabase
    }
    class CorsairPermissionsSchema {
        +id: string
        +token: string
        +status: string
        +args: string
    }
    class PERMISSION_MATRIX {
        +open
        +cautious
        +strict
        +readonly
    }

    bindEndpointsRecursively --> enforcePermission : "Invokes Guard"
    enforcePermission --> PERMISSION_MATRIX : "Consults Policy"
    enforcePermission --> CorsairPermissionsSchema : "Queries/Persists"
```
Sources: [packages/corsair/core/endpoints/bind.ts:87-162](), [packages/corsair/core/permissions/index.ts:27-38]()

---

# Page: Approval Queue, Messages & UI Snippets

# Approval Queue, Messages & UI Snippets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/auth-missing-message.ts](packages/corsair/core/auth/auth-missing-message.ts)
- [packages/corsair/core/cloud/client.ts](packages/corsair/core/cloud/client.ts)
- [packages/corsair/core/cloud/contract.openapi.yaml](packages/corsair/core/cloud/contract.openapi.yaml)
- [packages/corsair/core/cloud/http.ts](packages/corsair/core/cloud/http.ts)
- [packages/corsair/core/cloud/index.ts](packages/corsair/core/cloud/index.ts)
- [packages/corsair/core/cloud/manage.ts](packages/corsair/core/cloud/manage.ts)
- [packages/corsair/core/cloud/routes.ts](packages/corsair/core/cloud/routes.ts)
- [packages/corsair/core/cloud/url.ts](packages/corsair/core/cloud/url.ts)
- [packages/corsair/core/cloud/v1/errors.ts](packages/corsair/core/cloud/v1/errors.ts)
- [packages/corsair/core/cloud/v1/http.ts](packages/corsair/core/cloud/v1/http.ts)
- [packages/corsair/core/cloud/v1/instance.ts](packages/corsair/core/cloud/v1/instance.ts)
- [packages/corsair/core/management/db.ts](packages/corsair/core/management/db.ts)
- [packages/corsair/core/permissions/approval-message.ts](packages/corsair/core/permissions/approval-message.ts)
- [packages/corsair/hub.ts](packages/corsair/hub.ts)
- [packages/corsair/hub/config.ts](packages/corsair/hub/config.ts)
- [packages/corsair/hub/connect.ts](packages/corsair/hub/connect.ts)
- [packages/corsair/hub/contracts/environment.ts](packages/corsair/hub/contracts/environment.ts)
- [packages/corsair/hub/contracts/tunnel.ts](packages/corsair/hub/contracts/tunnel.ts)
- [packages/corsair/hub/delivery.ts](packages/corsair/hub/delivery.ts)
- [packages/corsair/hub/index.ts](packages/corsair/hub/index.ts)
- [packages/corsair/hub/permission.ts](packages/corsair/hub/permission.ts)
- [packages/corsair/hub/resolve-delivery-url.ts](packages/corsair/hub/resolve-delivery-url.ts)
- [packages/corsair/hub/signing/envelope.ts](packages/corsair/hub/signing/envelope.ts)
- [packages/corsair/hub/signing/index.ts](packages/corsair/hub/signing/index.ts)
- [packages/corsair/hub/types.ts](packages/corsair/hub/types.ts)
- [packages/corsair/tests/approval-message.test.ts](packages/corsair/tests/approval-message.test.ts)
- [packages/corsair/tests/auth-missing-message.test.ts](packages/corsair/tests/auth-missing-message.test.ts)
- [packages/corsair/tests/cloud/client.test.ts](packages/corsair/tests/cloud/client.test.ts)
- [packages/corsair/tests/cloud/index.test.ts](packages/corsair/tests/cloud/index.test.ts)
- [packages/corsair/tests/cloud/manage.test.ts](packages/corsair/tests/cloud/manage.test.ts)
- [packages/corsair/tests/execute.test.ts](packages/corsair/tests/execute.test.ts)
- [packages/corsair/tests/hub-config.test.ts](packages/corsair/tests/hub-config.test.ts)
- [packages/corsair/tests/hub-environment.test.ts](packages/corsair/tests/hub-environment.test.ts)
- [packages/corsair/tests/hub-instance-header.test.ts](packages/corsair/tests/hub-instance-header.test.ts)
- [packages/corsair/tests/post-hub-connect-session.test.ts](packages/corsair/tests/post-hub-connect-session.test.ts)
- [packages/corsair/tests/tunnel.test.ts](packages/corsair/tests/tunnel.test.ts)
- [packages/corsair/tunnel.ts](packages/corsair/tunnel.ts)
- [packages/corsair/tunnel/browser-delivery.ts](packages/corsair/tunnel/browser-delivery.ts)
- [packages/corsair/tunnel/index.ts](packages/corsair/tunnel/index.ts)
- [packages/corsair/workflows/execute.ts](packages/corsair/workflows/execute.ts)
- [packages/ui/src/index.ts](packages/ui/src/index.ts)
- [packages/ui/src/permissions.ts](packages/ui/src/permissions.ts)
- [packages/ui/src/plugins/base.ts](packages/ui/src/plugins/base.ts)
- [packages/ui/src/plugins/cal/bookings-create.ts](packages/ui/src/plugins/cal/bookings-create.ts)
- [packages/ui/src/plugins/gmail/messages-send.ts](packages/ui/src/plugins/gmail/messages-send.ts)
- [packages/ui/src/plugins/googlecalendar/events-create.ts](packages/ui/src/plugins/googlecalendar/events-create.ts)
- [packages/ui/src/plugins/linear/issues-create.ts](packages/ui/src/plugins/linear/issues-create.ts)
- [packages/ui/src/plugins/slack/messages-post.ts](packages/ui/src/plugins/slack/messages-post.ts)
- [packages/ui/src/shared.ts](packages/ui/src/shared.ts)
- [packages/ui/src/snippets.ts](packages/ui/src/snippets.ts)

</details>



The Corsair permission system implements a human-in-the-loop approval workflow for high-risk operations. When an endpoint's `PermissionPolicy` resolves to `require_approval`, the execution is suspended, and a record is created in the `corsair_permissions` table. This page covers the complete lifecycle of approval records, timeouts, execution resumption, approval message formatting, Hub permission delivery, and the interactive UI approval form snippets provided by `packages/ui`.

---

## 1. The Permission Lifecycle & `corsair_permissions` Table

Permission requests follow a strict state machine to ensure that destructive or write operations are authorized only once per approval and within a valid time window.

### States and Transitions
The `status` field in the `corsair_permissions` table tracks the lifecycle of a request:

| Status | Description |
| :--- | :--- |
| `pending` | The initial state. The request is created and awaiting human review. |
| `approved` | A user has authorized the action. The request is now eligible for execution. |
| `executing` | The `executePermission` function has picked up the request and the API call is in progress. |
| `completed` | The API call finished successfully. The permission record is now "spent" and cannot be reused. |
| `denied` | The user explicitly rejected the request. |
| `expired` | The `expires_at` timestamp has passed before the request reached `executing`. |
| `failed` | The API call was attempted but resulted in a non-retryable error. |

### Data Flow: Request to Execution

The following diagram illustrates how a blocked call transitions through the database into execution, bridging natural language concepts to code entities like `enforcePermission()` and `executePermission()`.

**Permission Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant Agent as "AI Agent / MCP"
    participant Guard as "enforcePermission()"
    participant DB as "corsair_permissions"
    participant UI as "Approval UI"
    participant Exec as "executePermission()"

    Agent->>Guard: Call endpoint action
    Guard->>DB: Check for existing "approved" record
    DB-->>Guard: No valid record found
    Guard->>DB: Insert "pending" record (token, args, expires_at)
    Guard-->>Agent: Return "blocked" (Permission Required)
    
    Note over UI, DB: Out-of-band Approval
    UI->>DB: Update status to "approved" (via token)
    
    Agent->>Exec: Resume with permissionId
    Exec->>DB: find_by_permission_id()
    Exec->>DB: Update status to "executing"
    Exec->>Guard: Call endpoint again
    Guard->>DB: Check for "approved" record
    DB-->>Guard: Record found!
    Guard-->>Exec: Return "allow" + onComplete callback
    Exec->>Exec: Run actual API logic
    Exec->>DB: onComplete() -> status: "completed"
    Exec-->>Agent: Return API Result
```
Sources: [packages/corsair/core/permissions/index.ts:77-142](), [packages/corsair/core/endpoints/bind.ts:74-107]()

### Database Schema

The approval queue is persisted in the `corsair_permissions` table, which stores exact arguments and context required to reconstruct the call:

| Column | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` (UUID) | Primary key for internal lookups [packages/corsair/db/index.ts:101](). |
| `token` | `string` | 32-byte secure random token for public review URLs [packages/corsair/db/index.ts:106](). |
| `plugin` | `string` | The ID of the plugin (e.g., `github`) [packages/corsair/db/index.ts:108](). |
| `endpoint` | `string` | Dot-notation path (e.g., `repos.delete`) [packages/corsair/db/index.ts:110](). |
| `args` | `string` | JSON-stringified arguments for the endpoint [packages/corsair/db/index.ts:112](). |
| `tenant_id` | `string` | Scopes the request in multi-tenant environments [packages/corsair/db/index.ts:118](). |
| `expires_at` | `string` | ISO8601 timestamp for timeout enforcement [packages/corsair/db/index.ts:132](). |

Sources: [packages/corsair/db/index.ts:100-135]()

---

## 2. Approval Timeouts & `executePermission` Resume

### `parseDurationMs()` and Timeouts
Corsair parses human-readable duration strings (configured in `corsair.config.ts`) into numeric milliseconds for database insertion using `parseDurationMs()`. It supports units: `d` (days), `h` (hours), `m` (minutes), and `s` (seconds) [packages/corsair/core/permissions/index.ts:41-61](). If parsing fails, it defaults to a 10-minute window [packages/corsair/core/permissions/index.ts:62](). 

If a permission record's `expires_at` timestamp passes before an actor approves and executes the action, the record is marked as `expired` upon subsequent lookup.

### `executePermission()` Implementation
The `executePermission()` function (invoked by MCP adapters or custom controllers) resumes a blocked call:
1. It looks up the permission record by its ID or token [packages/corsair/core/permissions/index.ts:77-90]().
2. It validates that the record status is `approved` and has not expired.
3. It atomically transitions the state to `executing` to prevent concurrent execution race conditions [packages/corsair/core/permissions/index.ts:93]().
4. It extracts the original `args` and `endpoint` and executes the bound operation on the Corsair client, transitioning the final state to `completed` or `failed`.

Sources: [packages/corsair/core/permissions/index.ts:41-142]()

---

## 3. Approval-Message Formatting

Before presenting an approval request to a user via chat or Hub, Corsair formats a human-readable message summarizing what action is being requested.

### `formatHubApprovalMessage()`
The `formatHubApprovalMessage()` utility inspects the pending permission record's plugin, endpoint, and arguments to generate a structured description [packages/corsair/hub/permission.ts:49](). This description details the target system (e.g., Gmail, Slack, GitHub), the specific operation (e.g., `messages.send`), and key parameters (like recipients or subject lines) so approvers can make an informed decision without parsing raw JSON payloads.

**Message Formatting Architecture**
```mermaid
graph TD
    subgraph "Core Permission Space"
        P1["corsair_permissions row"]
        F1["formatHubApprovalMessage()"]
    end

    subgraph "Hub Delivery Space"
        H1["createHubPermissionSession()"]
        H2["Hub Approval UI / Chat Bot"]
    end

    P1 --> F1
    F1 --> H1
    H1 --> H2
```
Sources: [packages/corsair/hub/permission.ts:49](), [packages/corsair/core/permissions/approval-message.ts:1-50]()

---

## 4. Hub Permission Delivery

When running with Corsair Hub integration, approval requests can be routed to the hosted Hub plane rather than a local UI dashboard.

### `createHubPermissionSession()`
`createHubPermissionSession` registers a permission session with the remote Corsair Hub instance [packages/corsair/hub/permission.ts:49](). 
1. It packages the permission metadata (`permissionId`, `permissionToken`, `plugin`, `endpoint`, `args`, `tenantId`, `expiresAt`) [packages/corsair/hub/types.ts:98-107]().
2. It signs or transmits the request to the Hub API endpoint `/permissions/sessions` (or equivalent cloud routes) [packages/corsair/core/cloud/manage.ts:1-50]().
3. It returns an `approvalUrl` where the user can review and approve or deny the request [packages/corsair/hub/types.ts:110]().

Sources: [packages/corsair/hub/permission.ts:1-49](), [packages/corsair/hub/types.ts:98-114]()

---

## 5. Packages/UI Approval Form Snippets

The `packages/ui` package provides rich, plugin-specific HTML/React approval forms that render within review dashboards or browser contexts when a user clicks an approval link.

### Plugin-Specific UI Snippets
For high-risk operations (such as sending emails or posting messages), Corsair provides dedicated approval view renderers. For example, `renderGmailMessagesSend` parses raw MIME email messages and formats them into an HTML preview card showing recipients, subject lines, and body text alongside approval/denial action buttons [packages/ui/src/plugins/gmail/messages-send.ts:152-163]().

**UI Snippet Rendering Flow**
```mermaid
graph TD
    subgraph "UI Package Space"
        S1["renderGmailMessagesSend()"]
        S2["parseRawEmail()"]
        S3["buildActionDescriptors()"]
    end

    subgraph "Browser / View Space"
        HTML["Interactive HTML Approval Card"]
    end

    S1 --> S2
    S1 --> S3
    S2 --> HTML
    S3 --> HTML
```
Sources: [packages/ui/src/plugins/gmail/messages-send.ts:100-163](), [packages/ui/src/shared.ts:1-40]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/corsair/core/auth/key-manager.ts](packages/corsair/core/auth/key-manager.ts)
- [packages/corsair/db.ts](packages/corsair/db.ts)
- [packages/corsair/db/index.ts](packages/corsair/db/index.ts)
- [packages/corsair/db/kysely/database.ts](packages/corsair/db/kysely/database.ts)
- [packages/corsair/db/kysely/orm.ts](packages/corsair/db/kysely/orm.ts)
- [packages/corsair/db/kysely/sqlite-date-plugin.ts](packages/corsair/db/kysely/sqlite-date-plugin.ts)
- [packages/corsair/db/kysely/table-names.ts](packages/corsair/db/kysely/table-names.ts)
- [packages/corsair/db/orm.ts](packages/corsair/db/orm.ts)
- [packages/corsair/jest.config.cjs](packages/corsair/jest.config.cjs)
- [packages/corsair/plugins/utils/events.ts](packages/corsair/plugins/utils/events.ts)
- [packages/corsair/tests/db-table-names.test.ts](packages/corsair/tests/db-table-names.test.ts)
- [packages/corsair/tests/postgres-js-database.test.ts](packages/corsair/tests/postgres-js-database.test.ts)
- [packages/gmail/index.ts](packages/gmail/index.ts)
- [packages/gmail/webhooks/messages.test.ts](packages/gmail/webhooks/messages.test.ts)
- [packages/gmail/webhooks/messages.ts](packages/gmail/webhooks/messages.ts)
- [packages/gmail/webhooks/types.ts](packages/gmail/webhooks/types.ts)
- [packages/googlecalendar/index.ts](packages/googlecalendar/index.ts)
- [packages/googlesheets/index.ts](packages/googlesheets/index.ts)

</details>



The Corsair database layer provides a unified abstraction over multiple relational database backends, ensuring that integration metadata, credentials, and plugin-specific entities are stored securely and consistently [packages/corsair/db/kysely/database.ts:37-51](). It utilizes **Kysely** as its internal query builder and ORM engine, offering a type-safe interface for both internal framework operations and developer-facing entity management.

### System Overview

The database layer bridges the gap between raw database drivers (PostgreSQL, SQLite) and the high-level Corsair client. It is responsible for schema validation via Zod, envelope encryption of sensitive fields, and providing a consistent CRUD interface through the `CorsairOrm` [packages/corsair/db/orm.ts:209-214]().

#### Code-to-Entity Mapping

The following diagram illustrates how high-level database concepts in Corsair map to specific code entities and files.

**Database Entity Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database Connection"]
        B["Table Definitions"]
        C["Query Builder"]
        D["Entity CRUD"]
    end

    subgraph "Code Entity Space"
        A1["createCorsairDatabase"]
        B1["TABLE_SCHEMAS"]
        C1["Kysely_CorsairKyselyDatabase"]
        D1["CorsairTableClient_T"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
Sources: [packages/corsair/db/kysely/database.ts:66-70](), [packages/corsair/db/orm.ts:41-46](), [packages/corsair/db/orm.ts:103-117]()

---

### Core Database Schema

Corsair operates on core tables that manage the lifecycle of integrations, accounts, entities, events, and permissions [packages/corsair/db/index.ts:7-135](). Every table is validated using Zod schemas to ensure data integrity across different database backends.

For a deep dive into table definitions, the `entity_id`/`version` pattern, account scoping, and event logging via `logEvent` or `logEventFromContext`, see [Core Database Schema](#6.1).

Sources: [packages/corsair/db/index.ts:7-135](), [packages/corsair/plugins/utils/events.ts:26-98]()

---

### Kysely-based ORM & Adapters

Corsair abstracts raw SQL through a custom ORM built on top of Kysely [packages/corsair/db/orm.ts:209-214](). This ORM provides a `CorsairTableClient<T>` interface for standard CRUD operations alongside specialized clients for complex entity logic [packages/corsair/db/orm.ts:103-184]().

**ORM Architecture**
```mermaid
graph LR
    subgraph "Client Layer"
        CC["createCorsair"]
    end

    subgraph "ORM Layer"
        ORM["CorsairOrm"]
        IC["corsair_integrations"]
        AC["corsair_accounts"]
        EC["corsair_entities"]
    end

    subgraph "Driver Layer"
        KY["Kysely"]
        PG["PostgresDialect"]
        SL["SqliteDialect"]
    end

    CC --> ORM
    ORM --> IC & AC & EC
    IC & AC & EC --> KY
    KY --> PG & SL
```

The database adapter layer supports PostgreSQL (via `pg` or `postgres-js`), SQLite (via `better-sqlite3` or Bun), and direct Kysely pass-through [packages/corsair/db/kysely/database.ts:66-70](). 

For details on configuring backends, date coercion via `SqliteDatePlugin`, schema verification via `setupCorsair`, DEK provisioning, and `backfill.yaml` processing, see [Database Adapters & Setup/Backfill](#6.2).

Sources: [packages/corsair/db/kysely/database.ts:66-70](), [packages/corsair/db/kysely/sqlite-date-plugin.ts:1-13](), [packages/corsair/db/orm.ts:209-214]()

---

# Page: Core Database Schema

# Core Database Schema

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
- [packages/corsair/core/auth/key-manager.ts](packages/corsair/core/auth/key-manager.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/db.ts](packages/corsair/db.ts)
- [packages/corsair/db/index.ts](packages/corsair/db/index.ts)
- [packages/corsair/db/kysely/database.ts](packages/corsair/db/kysely/database.ts)
- [packages/corsair/db/kysely/orm.ts](packages/corsair/db/kysely/orm.ts)
- [packages/corsair/db/kysely/sqlite-date-plugin.ts](packages/corsair/db/kysely/sqlite-date-plugin.ts)
- [packages/corsair/db/kysely/table-names.ts](packages/corsair/db/kysely/table-names.ts)
- [packages/corsair/db/orm.ts](packages/corsair/db/orm.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/jest.config.cjs](packages/corsair/jest.config.cjs)
- [packages/corsair/plugins/utils/events.ts](packages/corsair/plugins/utils/events.ts)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/db-table-names.test.ts](packages/corsair/tests/db-table-names.test.ts)
- [packages/corsair/tests/postgres-js-database.test.ts](packages/corsair/tests/postgres-js-database.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/gmail/index.ts](packages/gmail/index.ts)
- [packages/gmail/webhooks/messages.test.ts](packages/gmail/webhooks/messages.test.ts)
- [packages/gmail/webhooks/messages.ts](packages/gmail/webhooks/messages.ts)
- [packages/gmail/webhooks/types.ts](packages/gmail/webhooks/types.ts)
- [packages/googlecalendar/index.ts](packages/googlecalendar/index.ts)
- [packages/googlesheets/index.ts](packages/googlesheets/index.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Corsair database layer provides a structured, multi-tenant-capable storage system for managing integrations, accounts, credentials, and plugin-specific data. It utilizes a five-table schema validated by Zod schemas [packages/corsair/db/orm.ts:40-52]() and managed through a Kysely-based ORM abstraction [packages/corsair/db/kysely/database.ts:65-90](). This architecture ensures that sensitive credentials are encrypted, data is scoped to specific tenants, and plugin-specific entities are stored in a versioned, flexible format.

### Purpose and Scope
The core schema is designed to be database-agnostic, supporting PostgreSQL and SQLite through the `createCorsairDatabase` factory [packages/corsair/db/kysely/database.ts:65-90](). It handles the lifecycle of an integration from initial setup and credential storage to event logging and permission management.

Sources: [packages/corsair/db/kysely/database.ts:65-90](), [packages/corsair/db/orm.ts:40-52]()

---

### Core Tables Overview

The system relies on five primary tables, each represented by a Zod schema for runtime validation [packages/corsair/db/orm.ts:40-52]().

| Table Name | Purpose | Key Fields |
|:---|:---|:---|
| `corsair_integrations` | Global configuration for a plugin (e.g., Slack, GitHub). | `name`, `config` (encrypted), `dek` |
| `corsair_accounts` | Tenant-specific connection to an integration. | `tenant_id`, `integration_id`, `config` (encrypted) |
| `corsair_entities` | Flexible storage for plugin data (e.g., Slack channels, Jira issues). | `entity_id`, `entity_type`, `version`, `data` |
| `corsair_events` | Log of incoming webhooks or system events. | `event_type`, `payload`, `status` |
| `corsair_permissions` | Human-in-the-loop approval records for sensitive actions. | `endpoint`, `status`, `account_id` |

Sources: [packages/corsair/db/orm.ts:23-52](), [packages/corsair/db/kysely/database.ts:13-19](), [packages/corsair/setup/setup.test.ts:14-63]()

---

### Entity Storage Pattern

The `corsair_entities` table implements a "Flexible Schema" pattern. Instead of creating new tables for every plugin object (like `slack_channels` or `linear_issues`), Corsair uses a unified table with a `entity_id`/`entity_type`/`version` composite structure [packages/corsair/db/orm.ts:154-190]().

#### Implementation Detail
- **`entity_id`**: The external ID from the third-party service (e.g., Slack Channel ID `C12345`).
- **`entity_type`**: A string identifier provided by the plugin (e.g., `slack.channel`).
- **`version`**: Used for optimistic concurrency or data migration tracking.
- **`data`**: A JSON blob containing the full object payload.

This pattern allows the `setupCorsair` utility to perform backfills [packages/corsair/setup/backfill.test.ts:94-140](). When `backfill: true` is passed, Corsair iterates through the `backfill.yaml` configuration and populates `corsair_entities` with records fetched from external APIs.

Sources: [packages/corsair/db/orm.ts:154-190](), [packages/corsair/setup/backfill.test.ts:48-57]()

---

### Multi-Tenancy and Scoping

Multi-tenancy is enforced through the `account_id` and `tenant_id` fields. 

1. **Integration Scoping**: `corsair_integrations` are global records identified by `name` [packages/corsair/db/orm.ts:129-136]().
2. **Account Scoping**: `corsair_accounts` link a `tenant_id` (provided by the host application) to an `integration_id`. All subsequent data (entities, events, permissions) is keyed by the `account_id` [packages/corsair/db/orm.ts:138-152]().
3. **Data Isolation**: The `withTenant(tenantId)` method in the `createCorsair` factory ensures that all database queries are automatically filtered by the active tenant's context [packages/corsair/core/index.ts:122-141]().

#### Database to Code Mapping: Scoping Logic

Title: "TenancyScopingFlow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Application User"]
        Tenant["Customer or Organization"]
    end

    subgraph "Code Entity Space"
        CC["createCorsair()"]
        TW["CorsairTenantWrapper"]
        OR["CorsairOrm"]
        AC["CorsairAccountsClient"]
    end

    subgraph "Database Space"
        DBA["corsair_accounts"]
        DBE["corsair_entities"]
    end

    User -->|identifies as| Tenant
    Tenant -->|passed to| CC
    CC -->|returns| TW
    TW -->|calls| OR
    OR -->|uses| AC
    AC -->|filters by tenant_id| DBA
    DBA -->|foreign key account_id| DBE
```
Sources: [packages/corsair/db/orm.ts:138-152](), [packages/corsair/db/kysely/database.ts:13-19](), [packages/corsair/core/index.ts:122-141]()

---

### Event Logging via Plugins & Utils

System and plugin events (such as webhook receptions, delivery status updates, and operational milestones) are logged into the `corsair_events` table using helper utilities provided in `packages/corsair/plugins/utils/events.ts` [packages/corsair/db/orm.ts:191-210]().

#### Implementation & Data Flow
Plugins invoke event recording utils during background synchronization or inbound webhook handling. Each event entry captures metadata (`event_type`), the raw or transformed request `payload`, and its processing `status`.

Title: "EventLoggingFlow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Webhook["Incoming Webhook or Trigger"]
        Job["Background Sync Job"]
    end

    subgraph "Code Entity Space"
        PW["processWebhook()"]
        EU["packages/corsair/plugins/utils/events.ts"]
        DBClient["createKyselyEntityClient()"]
    end

    subgraph "Database Space"
        EventsTable["corsair_events"]
    end

    Webhook -->|triggers| PW
    Job -->|executes| EU
    PW -->|logs event via| EU
    EU -->|inserts record| DBClient
    DBClient -->|writes row| EventsTable
```
Sources: [packages/corsair/db/orm.ts:191-210](), [packages/corsair/webhooks/index.ts:176-196]()

---

### Database Adapters and Coercion

Corsair supports multiple backends via the `CorsairDatabaseInput` type [packages/corsair/db/kysely/database.ts:33-36]().

#### Supported Backends
- **PostgreSQL**: Uses `pg` Pool and `PostgresDialect` [packages/corsair/db/kysely/database.ts:80-85]().
- **SQLite**: Uses `better-sqlite3` and `SqliteDialect`.
- **Kysely**: Direct injection of an existing Kysely instance [packages/corsair/db/kysely/database.ts:68-70]().

#### SQLite Date Handling
Because SQLite lacks a native Date type, Corsair includes a `SqliteDatePlugin` [packages/corsair/db/kysely/sqlite-date-plugin.ts:51-61](). This plugin uses a `SqliteSerializingTransformer` to:
- Convert JavaScript `Date` objects to ISO 8601 strings [packages/corsair/db/kysely/sqlite-date-plugin.ts:14-14]().
- Serialize plain objects and arrays into JSON strings for storage in `TEXT` columns [packages/corsair/db/kysely/sqlite-date-plugin.ts:15-16]().

Sources: [packages/corsair/db/kysely/database.ts:33-85](), [packages/corsair/db/kysely/sqlite-date-plugin.ts:14-61]()

---

# Page: Database Adapters & Setup/Backfill

# Database Adapters & Setup/Backfill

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
- [packages/corsair/core/auth/key-manager.ts](packages/corsair/core/auth/key-manager.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/db.ts](packages/corsair/db.ts)
- [packages/corsair/db/index.ts](packages/corsair/db/index.ts)
- [packages/corsair/db/kysely/database.ts](packages/corsair/db/kysely/database.ts)
- [packages/corsair/db/kysely/orm.ts](packages/corsair/db/kysely/orm.ts)
- [packages/corsair/db/kysely/sqlite-date-plugin.ts](packages/corsair/db/kysely/sqlite-date-plugin.ts)
- [packages/corsair/db/kysely/table-names.ts](packages/corsair/db/kysely/table-names.ts)
- [packages/corsair/db/orm.ts](packages/corsair/db/orm.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/jest.config.cjs](packages/corsair/jest.config.cjs)
- [packages/corsair/plugins/utils/events.ts](packages/corsair/plugins/utils/events.ts)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/db-table-names.test.ts](packages/corsair/tests/db-table-names.test.ts)
- [packages/corsair/tests/postgres-js-database.test.ts](packages/corsair/tests/postgres-js-database.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/gmail/index.ts](packages/gmail/index.ts)
- [packages/gmail/webhooks/messages.test.ts](packages/gmail/webhooks/messages.test.ts)
- [packages/gmail/webhooks/messages.ts](packages/gmail/webhooks/messages.ts)
- [packages/gmail/webhooks/types.ts](packages/gmail/webhooks/types.ts)
- [packages/googlecalendar/index.ts](packages/googlecalendar/index.ts)
- [packages/googlesheets/index.ts](packages/googlesheets/index.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Corsair provides a flexible database abstraction layer designed to support multiple backends while maintaining a unified, type-safe API. Built on top of **Kysely**, a type-safe TypeScript SQL query builder, Corsair natively supports PostgreSQL, SQLite, and custom Kysely pass-through instances [packages/corsair/db/kysely/database.ts:1-10](). Beyond persistence, Corsair features an end-to-end initialization routine via `setupCorsair()` that handles schema verification, Data Encryption Key (DEK) provisioning, credential bootstrapping, and automated data backfilling from `backfill.config.ts` [packages/corsair/setup/index.ts:142-220]().

---

## Supported Database Backends

Corsair supports multiple adapter configurations via the `database` property in the `createCorsair` factory [packages/corsair/core/index.ts:81-83]().

### 1. PostgreSQL (via `pg` Pool & `postgres-js`)
The PostgreSQL adapters use either node-postgres (`pg`) or `postgres-js` to manage connection pools. These are the recommended adapters for production environments requiring high concurrency, multi-tenancy, and row-level isolation.

### 2. SQLite (via `better-sqlite3` or Bun SQLite)
For local development, testing, or edge runtimes, Corsair supports SQLite through `better-sqlite3` (Node.js) or native Bun SQLite drivers. Because SQLite lacks a native `Date` type, Corsair utilizes `SqliteDatePlugin` to automatically coerce date strings stored in SQLite back into JavaScript `Date` objects during retrieval [packages/corsair/db/kysely/sqlite-date-plugin.ts:1-25]().

### 3. Kysely Pass-through
If an application already uses Kysely, Corsair accepts an existing `Kysely<any>` instance, allowing Corsair to share a connection pool and transaction context with the host application.

### Database Initialization & Backend Flow
```mermaid
graph TD
    subgraph "Configuration Space"
        Config["corsair.config.ts"]
        DB_Config["database: CorsairDatabase"]
    end

    subgraph "Code Entity Space"
        CC["createCorsair()"]
        CKD["createCorsairDatabase()"]
        CO["CorsairOrm"]
        KDB["Kysely<CorsairKyselyDatabase>"]
        DP["SqliteDatePlugin"]
    end

    Config -->|defines| DB_Config
    DB_Config -->|passed to| CC
    CC -->|calls| CKD
    CKD -->|instantiates| KDB
    KDB -->|injects| DP
    KDB -->|injected into| CO
    CO -->|provides| Tables["corsair_integrations, corsair_accounts, corsair_entities, corsair_events"]
```
Sources: [packages/corsair/core/index.ts:81-83](), [packages/corsair/db/kysely/database.ts:1-10](), [packages/corsair/db/orm.ts:73-81]()

---

## The ORM Pattern (`CorsairTableClient`)

Every supported core table in Corsair is wrapped in a `CorsairTableClient<T>`, providing a standardized set of CRUD operations [packages/corsair/db/orm.ts:109-123](). This abstraction ensures that whether you are using PostgreSQL or SQLite, query execution remains identical.

### Key Operations
| Function | Description |
| :--- | :--- |
| `findById(id)` | Retrieves a single record by its UUID. |
| `findOne(where)` | Retrieves a record matching specific criteria. |
| `findMany(options)` | Supports filtering, pagination (`limit`/`offset`). |
| `upsertBy...` | Specialized methods for conflict handling (e.g., `upsertByName` for integrations). |

### Specialized Adapters: Entities & Accounts
The `corsair_entities` table stores plugin-specific data using an `entity_id` and `entity_type` pattern [packages/corsair/db/orm.ts:154-190]().

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant ORM as "createKyselyEntityClient"
    participant Kysely as "Kysely Instance"
    participant DB as "SQL Database"

    App->>ORM: upsertByEntityId({ accountId, entityType, entityId, data })
    ORM->>ORM: Validate with CorsairEntitiesSchema
    ORM->>Kysely: insertInto('corsair_entities').onConflict(...)
    Kysely->>DB: SQL Execute
    DB-->>ORM: Row Result
    ORM-->>App: CorsairEntity Object
```
Sources: [packages/corsair/db/orm.ts:178-184](), [packages/corsair/db/orm.ts:40-45]()

---

## `setupCorsair`: Schema Verification & DEK Provisioning

The `setupCorsair()` utility initializes a Corsair instance end-to-end by verifying database tables, ensuring integration and account rows exist, provisioning Data Encryption Keys (DEKs), and executing backfill operations [packages/corsair/setup/index.ts:142-220]().

### Execution Stages
1. **Schema Verification (`checkTables`)**: Inspects the database to ensure all required `corsair_*` tables (`corsair_integrations`, `corsair_accounts`, `corsair_entities`, `corsair_events`, `corsair_permissions`) exist, logging warnings if tables are missing [packages/corsair/setup/index.ts:188-190]().
2. **Integration, Account Rows & DEK Provisioning (`ensurePluginRowsAndDeks`)**: Iterates through configured plugins, provisions missing records in `corsair_integrations` and `corsair_accounts`, and generates or retrieves encrypted Data Encryption Keys (DEKs) using the Master Key (KEK) [packages/corsair/setup/index.ts:192-198]().
3. **Credential & Auth Status Check**: Validates authentication status across all plugins and logs actionable guidance for missing credentials [packages/corsair/setup/index.ts:211-217]().

### Setup & DEK Provisioning Flow
```mermaid
graph TD
    subgraph "Execution Space"
        SC["setupCorsair()"]
        CT["checkTables()"]
        PRD["ensurePluginRowsAndDeks()"]
        AC["checkAllPluginsAuthStatus()"]
        BF["backfillProcessing()"]
    end

    subgraph "Code Entity Space"
        DB["CorsairDatabase"]
        KYS["Kysely Instance"]
        BFC["setup/backfill.config.ts"]
    end

    SC -->|verifies schema| CT
    CT -->|queries| DB
    SC -->|provisions rows & DEKs| PRD
    PRD -->|writes to| KYS
    SC -->|checks auth| AC
    SC -->|optional backfill| BF
    BF -->|reads config from| BFC
```
Sources: [packages/corsair/setup/index.ts:188-220]()

---

## Backfill Processing (`backfill.config.ts`)

When `setupCorsair()` is invoked with `{ backfill: true }`, Corsair processes the declarative backfill steps defined in `setup/backfill.config.ts` [packages/corsair/setup/index.ts:43-53]().

### Backfill Mechanism
- **Target Selection**: Corsair identifies plugins with active authentication that have corresponding backfill definitions [packages/corsair/setup/index.ts:219-220]().
- **List Endpoint Invocation**: Executes the designated list operations (e.g., fetching initial issues, contacts, or channels) against provider APIs [packages/corsair/setup/index.ts:74-77]().
- **Local Seeding**: Automatically stores the returned records into the local database using the respective plugin's entity clients.

Sources: [packages/corsair/setup/index.ts:43-91](), [packages/corsair/setup/index.ts:142-220]()

---

# Page: Developer Tooling: CLI & Studio

# Developer Tooling: CLI & Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/mcp/corsair.ts](demo/mcp/corsair.ts)
- [demo/mcp/db.ts](demo/mcp/db.ts)
- [demo/mcp/llm.ts](demo/mcp/llm.ts)
- [demo/mcp/package.json](demo/mcp/package.json)
- [demo/mcp/scripts/test-claude-api.ts](demo/mcp/scripts/test-claude-api.ts)
- [demo/mcp/scripts/test-claude-sdk.ts](demo/mcp/scripts/test-claude-sdk.ts)
- [demo/mcp/scripts/test-openai-agents.ts](demo/mcp/scripts/test-openai-agents.ts)
- [demo/mcp/server.ts](demo/mcp/server.ts)
- [demo/mcp/tsconfig.json](demo/mcp/tsconfig.json)
- [docs/llm-gateway.mdx](docs/llm-gateway.mdx)
- [packages/cli/src/auth.ts](packages/cli/src/auth.ts)
- [packages/cli/src/commands/auth.command.ts](packages/cli/src/commands/auth.command.ts)
- [packages/cli/src/commands/base.command.ts](packages/cli/src/commands/base.command.ts)
- [packages/cli/src/commands/list.command.ts](packages/cli/src/commands/list.command.ts)
- [packages/cli/src/commands/onedrive-subscribe.command.ts](packages/cli/src/commands/onedrive-subscribe.command.ts)
- [packages/cli/src/commands/schema.command.ts](packages/cli/src/commands/schema.command.ts)
- [packages/cli/src/commands/script.command.ts](packages/cli/src/commands/script.command.ts)
- [packages/cli/src/commands/setup.command.ts](packages/cli/src/commands/setup.command.ts)
- [packages/cli/src/commands/sharepoint-subscribe.command.ts](packages/cli/src/commands/sharepoint-subscribe.command.ts)
- [packages/cli/src/commands/studio.command.test.ts](packages/cli/src/commands/studio.command.test.ts)
- [packages/cli/src/commands/studio.command.ts](packages/cli/src/commands/studio.command.ts)
- [packages/cli/src/commands/subscribe.command.ts](packages/cli/src/commands/subscribe.command.ts)
- [packages/cli/src/commands/subscribe/onedrive.command.ts](packages/cli/src/commands/subscribe/onedrive.command.ts)
- [packages/cli/src/commands/subscribe/outlook.command.ts](packages/cli/src/commands/subscribe/outlook.command.ts)
- [packages/cli/src/commands/subscribe/sharepoint.command.ts](packages/cli/src/commands/subscribe/sharepoint.command.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/setup-credentials.ts](packages/cli/src/lib/setup-credentials.ts)
- [packages/cli/src/utils/corsair-instance.ts](packages/cli/src/utils/corsair-instance.ts)
- [packages/cli/src/utils/format-cli-error.test.ts](packages/cli/src/utils/format-cli-error.test.ts)
- [packages/cli/src/utils/format-cli-error.ts](packages/cli/src/utils/format-cli-error.ts)
- [packages/cli/src/utils/run-cli.test.ts](packages/cli/src/utils/run-cli.test.ts)
- [packages/cli/src/utils/run-cli.ts](packages/cli/src/utils/run-cli.ts)
- [packages/corsair/inspect.ts](packages/corsair/inspect.ts)
- [packages/mcp/src/adapters/anthropic-api.ts](packages/mcp/src/adapters/anthropic-api.ts)
- [packages/mcp/src/adapters/ollama.ts](packages/mcp/src/adapters/ollama.ts)
- [packages/mcp/src/adapters/openai-agents.ts](packages/mcp/src/adapters/openai-agents.ts)
- [packages/mcp/src/core/json-schema.ts](packages/mcp/src/core/json-schema.ts)
- [packages/mcp/src/core/stdio.ts](packages/mcp/src/core/stdio.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/studio/src/server/chat-store.ts](packages/studio/src/server/chat-store.ts)
- [packages/studio/src/server/handlers/chat.ts](packages/studio/src/server/handlers/chat.ts)
- [packages/studio/src/server/handlers/chats.ts](packages/studio/src/server/handlers/chats.ts)
- [packages/studio/src/server/handlers/operations.ts](packages/studio/src/server/handlers/operations.ts)
- [packages/studio/src/server/model-pricing.ts](packages/studio/src/server/model-pricing.ts)
- [packages/studio/src/server/router.ts](packages/studio/src/server/router.ts)
- [packages/studio/src/web/App.tsx](packages/studio/src/web/App.tsx)
- [packages/studio/src/web/api.ts](packages/studio/src/web/api.ts)
- [packages/studio/src/web/components/OperationInputForm.tsx](packages/studio/src/web/components/OperationInputForm.tsx)
- [packages/studio/src/web/components/Sidebar.tsx](packages/studio/src/web/components/Sidebar.tsx)
- [packages/studio/src/web/pages/ChatPage.tsx](packages/studio/src/web/pages/ChatPage.tsx)
- [packages/studio/src/web/pages/DatabasePage.tsx](packages/studio/src/web/pages/DatabasePage.tsx)
- [packages/studio/src/web/pages/OperationsPage.tsx](packages/studio/src/web/pages/OperationsPage.tsx)
- [packages/studio/src/web/pages/PluginDetail.tsx](packages/studio/src/web/pages/PluginDetail.tsx)
- [packages/studio/src/web/pages/ScriptPage.tsx](packages/studio/src/web/pages/ScriptPage.tsx)
- [packages/vercel/api.test.ts](packages/vercel/api.test.ts)

</details>



The Corsair developer tooling suite comprises two main surfaces: the terminal-based **Corsair CLI** (`packages/cli`) for lifecycle management, authentication, schema inspection, and local tunneling; and the **Studio Dashboard** (`packages/studio`), a local Vite-powered web app providing visual interfaces for script execution, AI chat integration, database record browsing, and operations testing.

Sources: [packages/cli/src/index.ts:25-52](), [packages/corsair/inspect.ts:32-140]()

---

## 7.1. CLI Commands

The `@corsair-dev/cli` package provides a Commander-based command-line interface [packages/cli/src/index.ts:3-3]() that dynamically discovers and loads the developer's `corsair.ts` configuration [packages/cli/src/index.ts:19-22](). It handles project initialization, credential provisioning, OAuth loopback flows, schema extraction, and local webhook tunneling.

Key command implementations registered in the CLI program include `setup`, `auth`, `list`, `schema`, `script`, `studio`, `http/tunnel`, and provider-specific subscription commands [packages/cli/src/index.ts:31-45](). 

For full details on command patterns, error formatting, and setup helpers, see [CLI Commands](#7.1).

**CLI Execution Flow Diagram**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs 'corsair studio' or 'corsair setup'"]
    end

    subgraph "Code Entity Space"
        CLI["packages/cli/src/index.ts"]
        Program["createProgram()"]
        StudioCmd["StudioCommand"]
        SetupCmd["SetupCommand"]
        Instance["getCorsairInstance()"]
    end

    User --> CLI
    CLI --> Program
    Program --> StudioCmd
    Program --> SetupCmd
    StudioCmd --> Instance
    SetupCmd --> Instance
```
Sources: [packages/cli/src/index.ts:25-52]()

---

## 7.2. Studio Dashboard

The `@corsair-dev/studio` package provides an interactive local web interface built with React and Vite. It exposes dedicated views for testing integrations and examining local state:
- **Script Page**: Execute arbitrary TypeScript/JavaScript snippets against the live `corsair` client [packages/studio/src/web/pages/ScriptPage.tsx:18-146]().
- **Chat Page**: Interact with AI assistants equipped with Corsair MCP tools, tracking token usage and execution costs [packages/studio/src/web/pages/ChatPage.tsx:226-228]().
- **Database Page**: Browse, search, and sort records across all persisted integration entities [packages/studio/src/web/pages/DatabasePage.tsx:7-544]().
- **Operations Page**: Introspect and execute API endpoints, webhooks, and database queries dynamically using forms or raw JSON [packages/studio/src/web/pages/OperationsPage.tsx:19-341]().

The backend server relies heavily on `corsair/inspect` utilities (`listOperations`, `getSchema`, `getStructuredSchema`) to dynamically render available tools and schemas [packages/corsair/inspect.ts:32-140]().

For deep technical details on the Vite app structure, server handlers, and chat store, see [Studio Dashboard](#7.2).

**Studio Architecture Diagram**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Dev["Developer opens Studio dashboard"]
    end

    subgraph "Code Entity Space"
        OpsPage["OperationsPage.tsx"]
        ScriptPage["ScriptPage.tsx"]
        ChatServer["packages/studio/src/server/handlers/chat.ts"]
        Inspect["corsair/inspect.ts"]
    end

    Dev --> OpsPage
    Dev --> ScriptPage
    OpsPage --> Inspect
    ChatServer --> Inspect
```
Sources: [packages/studio/src/web/pages/ScriptPage.tsx:18-146](), [packages/studio/src/web/pages/OperationsPage.tsx:19-341](), [packages/corsair/inspect.ts:65-140]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/auth.ts](packages/cli/src/auth.ts)
- [packages/cli/src/commands/auth.command.ts](packages/cli/src/commands/auth.command.ts)
- [packages/cli/src/commands/base.command.ts](packages/cli/src/commands/base.command.ts)
- [packages/cli/src/commands/http.command.ts](packages/cli/src/commands/http.command.ts)
- [packages/cli/src/commands/list.command.ts](packages/cli/src/commands/list.command.ts)
- [packages/cli/src/commands/onedrive-subscribe.command.ts](packages/cli/src/commands/onedrive-subscribe.command.ts)
- [packages/cli/src/commands/schema.command.ts](packages/cli/src/commands/schema.command.ts)
- [packages/cli/src/commands/script.command.ts](packages/cli/src/commands/script.command.ts)
- [packages/cli/src/commands/setup.command.ts](packages/cli/src/commands/setup.command.ts)
- [packages/cli/src/commands/sharepoint-subscribe.command.ts](packages/cli/src/commands/sharepoint-subscribe.command.ts)
- [packages/cli/src/commands/studio.command.test.ts](packages/cli/src/commands/studio.command.test.ts)
- [packages/cli/src/commands/studio.command.ts](packages/cli/src/commands/studio.command.ts)
- [packages/cli/src/commands/subscribe.command.ts](packages/cli/src/commands/subscribe.command.ts)
- [packages/cli/src/commands/subscribe/onedrive.command.ts](packages/cli/src/commands/subscribe/onedrive.command.ts)
- [packages/cli/src/commands/subscribe/outlook.command.ts](packages/cli/src/commands/subscribe/outlook.command.ts)
- [packages/cli/src/commands/subscribe/sharepoint.command.ts](packages/cli/src/commands/subscribe/sharepoint.command.ts)
- [packages/cli/src/index.ts](packages/cli/src/index.ts)
- [packages/cli/src/lib/banner.ts](packages/cli/src/lib/banner.ts)
- [packages/cli/src/lib/setup-credentials.ts](packages/cli/src/lib/setup-credentials.ts)
- [packages/cli/src/utils/corsair-instance.ts](packages/cli/src/utils/corsair-instance.ts)
- [packages/cli/src/utils/format-cli-error.test.ts](packages/cli/src/utils/format-cli-error.test.ts)
- [packages/cli/src/utils/format-cli-error.ts](packages/cli/src/utils/format-cli-error.ts)
- [packages/cli/src/utils/run-cli.test.ts](packages/cli/src/utils/run-cli.test.ts)
- [packages/cli/src/utils/run-cli.ts](packages/cli/src/utils/run-cli.ts)
- [packages/corsair/hub/tunnel/frpc-binary.ts](packages/corsair/hub/tunnel/frpc-binary.ts)
- [packages/corsair/hub/tunnel/run-tunnel.ts](packages/corsair/hub/tunnel/run-tunnel.ts)
- [packages/corsair/hub/tunnel/tunnel-lock.ts](packages/corsair/hub/tunnel/tunnel-lock.ts)
- [packages/corsair/scripts/frpc-release.json](packages/corsair/scripts/frpc-release.json)
- [packages/corsair/scripts/postinstall-frpc.mjs](packages/corsair/scripts/postinstall-frpc.mjs)
- [packages/corsair/tests/frpc-binary.test.ts](packages/corsair/tests/frpc-binary.test.ts)
- [packages/corsair/tests/tunnel-lock.test.ts](packages/corsair/tests/tunnel-lock.test.ts)
- [packages/frpc-darwin-arm64/README.md](packages/frpc-darwin-arm64/README.md)
- [packages/frpc-darwin-arm64/package.json](packages/frpc-darwin-arm64/package.json)
- [packages/vercel/api.test.ts](packages/vercel/api.test.ts)

</details>



The `@corsair-dev/cli` package provides the developer command-line interface for the Corsair monorepo. It handles local environment initialization, credential provisioning via OAuth flows, schema and endpoint introspection, execution sandboxes, studio dashboard launching, local webhook tunneling via `frpc`, and webhook subscriptions.

### Command Execution Context & Base Patterns

The CLI program is built using `commander` [packages/cli/src/index.ts:3]() and instantiated via `createProgram()` [packages/cli/src/index.ts:25-52](). All CLI commands extend the `BaseCommand` abstract class, which standardizes command registration, argument parsing, option handling, and execution dispatch [packages/cli/src/commands/base.command.ts]().

Configuration loading is unified through utility helpers [packages/cli/src/utils/corsair-instance.ts]() which resolve project configuration paths (`corsair.ts`, `src/corsair.ts`, etc.) and extract internal configuration payloads (`CorsairInternalConfig`) containing registered plugins and hub metadata [packages/cli/src/commands/setup.command.ts:62-66]().

Sources: [packages/cli/src/index.ts:25-52](), [packages/cli/src/commands/base.command.ts](), [packages/cli/src/commands/setup.command.ts:62-66]()

---

## 1. `setup` Command & Credential Setup Helpers

The `setup` command initializes the Corsair environment by verifying database schemas, provisioning Data Encryption Keys (DEKs), applying CLI-supplied credentials, and optionally running integration backfills [packages/cli/src/commands/setup.command.ts:58-82]().

### Credential Setup Workflow
The `SetupCommand` extracts internal plugin definitions [packages/cli/src/commands/setup.command.ts:63](), parses raw command arguments for `key=value` credential pairs via `parseSetupCredentials` [packages/cli/src/lib/setup-credentials.ts](), and passes them to `setupCorsair` [packages/cli/src/commands/setup.command.ts:64-74](). If the project has a Hub configuration defined, it automatically enrolls a development tunnel [packages/cli/src/commands/setup.command.ts:76-81]().

Title: setupCorsair Data Flow
```mermaid
graph TD
    CLI["SetupCommand.action"] --> SC["setupCorsair()"]
    SC --> CT["checkTables()"]
    CT --> DB[("Database (Kysely)")]
    SC --> EPD["ensurePluginRowsAndDeks()"]
    EPD --> DEK["generateDEK()"]
    EPD --> DB
    SC --> AB["runBackfill()"]
    AB --> BY["backfill.yaml"]
    AB --> API["External Provider APIs"]
```
Sources: [packages/cli/src/commands/setup.command.ts:58-82](), [packages/cli/src/lib/setup-credentials.ts]()

---

## 2. `auth` Command & OAuth Loopback

The `auth` command handles the OAuth 2.0 handshake for plugins requiring delegated user access. It automates the "Authorization Code" grant type using a dynamically spawned local loopback server.

### OAuth Loopback Mechanism
1. **Port Discovery**: `findFreePort()` scans for an available local TCP port on `127.0.0.1` [packages/cli/auth.ts:163-176]().
2. **Loopback Server**: `waitForOAuthCode()` starts a temporary `http.Server` to capture the redirect payload containing the authorization `code` [packages/cli/auth.ts:178-213]().
3. **Code Exchange**: Upon receiving the code, `exchangeCodeForTokens` requests tokens from the provider's token endpoint [packages/cli/auth.ts:24]().
4. **Encrypted Storage**: Tokens are encrypted using plugin-specific DEKs via `createAccountKeyManager` and stored in the database [packages/cli/auth.ts:21-26]().

### Code Entity Mapping: Auth Flow
Title: CLI OAuth Loopback Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["Developer"]
        Provider["SaaS Provider"]
    end

    subgraph "Code Entity Space"
        direction TB
        LS["waitForOAuthCode"]
        EX["exchangeCodeForTokens"]
        IKM["createIntegrationKeyManager"]
        AKM["createAccountKeyManager"]
    end

    User -->|"Runs 'corsair auth'"| LS
    Provider -->|"Redirects with ?code"| LS
    LS -->|"Passes code to"| EX
    EX -->|"Stores tokens via"| AKM
    AKM -->|"Uses DEK from"| IKM
```
Sources: [packages/cli/auth.ts:20-26](), [packages/cli/auth.ts:163-213]()

---

## 3. `list` & `schema` Commands

The `list` and `schema` commands provide runtime discovery of registered operations, plugin endpoint trees, and Zod input/output schemas.

* **`list`**: Introspects the `CorsairClient` instance to display all available API methods grouped by plugin and namespace, along with registered webhooks and database status [packages/cli/src/commands/list.command.ts]().
* **`schema <path>`**: Traverses the `EndpointTree` of a target plugin, extracts Zod schemas for inputs and outputs, and formats them into human-readable definitions [packages/cli/src/commands/schema.command.ts]().

Sources: [packages/cli/src/commands/list.command.ts](), [packages/cli/src/commands/schema.command.ts]()

---

## 4. `script` Command

The `script` command provides a JavaScript execution sandbox where a fully initialized `corsair` client, the Kysely `db` instance, and the Corsair ORM are exposed in the global evaluation scope [packages/cli/src/commands/script.command.ts](). It uses `jiti` to evaluate inline code strings or script files against the local workspace environment.

Sources: [packages/cli/src/commands/script.command.ts]()

---

## 5. `studio` (or `ui`) Command

The `studio` command launches the Corsair Studio dashboard, providing a local web interface for testing operations, inspecting databases, and managing permissions.

### Implementation & Port Validation
`StudioCommand` delegates execution to `@corsair-dev/studio/server` by dynamically importing the package and invoking its start function [packages/cli/src/commands/studio.command.ts:65-97](). Port inputs are validated via `parseStudioPort`, which enforces valid numeric boundaries between `1` and `65535` and exits with code `1` on malformed inputs [packages/cli/src/commands/studio.command.ts:16-30]().

Sources: [packages/cli/src/commands/studio.command.ts:1-104]()

---

## 6. `http` / `tunnel` Command & frpc Integration

The `http` command opens a local development tunnel, exposing a local port so the Corsair Hub can deliver webhooks and test traffic directly to the local machine [packages/cli/src/commands/http.command.ts:8-15]().

### Tunnel Execution & Binary Resolution
The tunnel command resolves the `frpc` binary using `resolveFrpcBinary()`, which checks environment overrides (`CORSAIR_FRP_BIN`), platform-specific optional dependency packages (`@corsair-dev/frpc-<platform>-<arch>`), and the postinstall download cache [packages/corsair/hub/tunnel/frpc-binary.ts:30-42,101-116](). It then spawns the tunnel process via `runTunnel()` [packages/corsair/hub/tunnel/run-tunnel.ts:95-103]().

### Code Entity Mapping: Tunnel Resolution
Title: CLI Tunnel and frpc Resolution Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["Developer"]
        Hub["Corsair Hub Plane"]
    end

    subgraph "Code Entity Space"
        direction TB
        HC["HttpCommand.action"]
        RT["runTunnel"]
        FTC["fetchTunnelConfig"]
        RFB["resolveFrpcBinary"]
        FP["platformPackageBinary"]
    end

    User -->|"Runs 'corsair http 3000'"| HC
    HC -->|"Calls"| RT
    RT -->|"Fetches config from"| FTC
    RT -->|"Resolves binary via"| RFB
    RFB -->|"Checks optional dep"| FP
    Hub -->|"Accepts proxy stream"| RT
```
Sources: [packages/cli/src/commands/http.command.ts:8-94](), [packages/corsair/hub/tunnel/run-tunnel.ts:30-103](), [packages/corsair/hub/tunnel/frpc-binary.ts:30-116]()

---

## 7. `subscribe` Commands

The `subscribe` command group manages webhook registrations for specific third-party integrations, primarily focusing on Microsoft Graph services (Outlook, SharePoint, Teams, and OneDrive) [packages/cli/src/commands/subscribe.command.ts:13-15]().

### Dispatch Architecture
`SubscribeCommand` supports both legacy flag-based plugin selection (`corsair subscribe --plugin=<id>`) and subcommand routing (`corsair subscribe outlook`, `sharepoint`, `teams`, `onedrive`) [packages/cli/src/commands/subscribe.command.ts:17-34](). Unrecognized plugins result in an error message and exit code `1` [packages/cli/src/commands/subscribe.command.ts:79-83]().

Sources: [packages/cli/src/commands/subscribe.command.ts:1-84](), [packages/cli/src/commands/subscribe/onedrive.command.ts:1-19]()

---

## 8. Error Formatting & Helpers

Errors thrown during CLI execution are intercepted by wrapper utilities and formatted into concise, actionable terminal outputs [packages/cli/src/utils/run-cli.ts](). Missing dependencies (such as `@corsair-dev/studio` or unbuilt `frpc` binaries) trigger explicit installation and build remedy instructions [packages/cli/src/commands/studio.command.ts:82-93](), [packages/corsair/hub/tunnel/frpc-binary.ts:111-115]().

Sources: [packages/cli/src/utils/run-cli.ts](), [packages/cli/src/commands/studio.command.ts:82-93](), [packages/corsair/hub/tunnel/frpc-binary.ts:111-115]()

---

# Page: Studio Dashboard

# Studio Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/catalog-bot.yml](.github/workflows/catalog-bot.yml)
- [.github/workflows/catalog-hub-sync.yml](.github/workflows/catalog-hub-sync.yml)
- [demo/mcp/corsair.ts](demo/mcp/corsair.ts)
- [demo/mcp/db.ts](demo/mcp/db.ts)
- [demo/mcp/llm.ts](demo/mcp/llm.ts)
- [demo/mcp/package.json](demo/mcp/package.json)
- [demo/mcp/scripts/test-claude-api.ts](demo/mcp/scripts/test-claude-api.ts)
- [demo/mcp/scripts/test-claude-sdk.ts](demo/mcp/scripts/test-claude-sdk.ts)
- [demo/mcp/scripts/test-openai-agents.ts](demo/mcp/scripts/test-openai-agents.ts)
- [demo/mcp/server.ts](demo/mcp/server.ts)
- [demo/mcp/tsconfig.json](demo/mcp/tsconfig.json)
- [docs/llm-gateway.mdx](docs/llm-gateway.mdx)
- [explorer/README.md](explorer/README.md)
- [explorer/package.json](explorer/package.json)
- [explorer/pnpm-lock.yaml](explorer/pnpm-lock.yaml)
- [explorer/pnpm-workspace.yaml](explorer/pnpm-workspace.yaml)
- [explorer/src/catalog.ts](explorer/src/catalog.ts)
- [explorer/src/cli.ts](explorer/src/cli.ts)
- [explorer/src/index.ts](explorer/src/index.ts)
- [explorer/src/server.ts](explorer/src/server.ts)
- [explorer/src/types.ts](explorer/src/types.ts)
- [explorer/tsconfig.build.json](explorer/tsconfig.build.json)
- [packages/corsair/core/inspect/index.ts](packages/corsair/core/inspect/index.ts)
- [packages/corsair/inspect.ts](packages/corsair/inspect.ts)
- [packages/corsair/tests/inspect-job-meta.test.ts](packages/corsair/tests/inspect-job-meta.test.ts)
- [packages/mcp/src/adapters/anthropic-api.ts](packages/mcp/src/adapters/anthropic-api.ts)
- [packages/mcp/src/adapters/ollama.ts](packages/mcp/src/adapters/ollama.ts)
- [packages/mcp/src/adapters/openai-agents.ts](packages/mcp/src/adapters/openai-agents.ts)
- [packages/mcp/src/core/adapters.ts](packages/mcp/src/core/adapters.ts)
- [packages/mcp/src/core/json-schema.ts](packages/mcp/src/core/json-schema.ts)
- [packages/mcp/src/core/stdio.ts](packages/mcp/src/core/stdio.ts)
- [packages/mcp/src/core/tools.ts](packages/mcp/src/core/tools.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/studio/src/server/chat-store.ts](packages/studio/src/server/chat-store.ts)
- [packages/studio/src/server/handlers/chat.ts](packages/studio/src/server/handlers/chat.ts)
- [packages/studio/src/server/handlers/chats.ts](packages/studio/src/server/handlers/chats.ts)
- [packages/studio/src/server/handlers/operations.ts](packages/studio/src/server/handlers/operations.ts)
- [packages/studio/src/server/model-pricing.ts](packages/studio/src/server/model-pricing.ts)
- [packages/studio/src/server/router.ts](packages/studio/src/server/router.ts)
- [packages/studio/src/web/App.tsx](packages/studio/src/web/App.tsx)
- [packages/studio/src/web/api.ts](packages/studio/src/web/api.ts)
- [packages/studio/src/web/components/OperationInputForm.tsx](packages/studio/src/web/components/OperationInputForm.tsx)
- [packages/studio/src/web/components/Sidebar.tsx](packages/studio/src/web/components/Sidebar.tsx)
- [packages/studio/src/web/pages/ChatPage.tsx](packages/studio/src/web/pages/ChatPage.tsx)
- [packages/studio/src/web/pages/DatabasePage.tsx](packages/studio/src/web/pages/DatabasePage.tsx)
- [packages/studio/src/web/pages/OperationsPage.tsx](packages/studio/src/web/pages/OperationsPage.tsx)
- [packages/studio/src/web/pages/PluginDetail.tsx](packages/studio/src/web/pages/PluginDetail.tsx)
- [packages/studio/src/web/pages/ScriptPage.tsx](packages/studio/src/web/pages/ScriptPage.tsx)
- [scripts/build-explorer-catalog.ts](scripts/build-explorer-catalog.ts)
- [scripts/bump-updated-package-patches.mjs](scripts/bump-updated-package-patches.mjs)
- [scripts/catalog-bot.mjs](scripts/catalog-bot.mjs)
- [scripts/catalog-bot.test.mjs](scripts/catalog-bot.test.mjs)
- [scripts/import-plugin-icon.ts](scripts/import-plugin-icon.ts)
- [scripts/plugin-icon-sources/README.md](scripts/plugin-icon-sources/README.md)

</details>



## Purpose and Scope
The `packages/studio` package provides the local developer dashboard for Corsair. It includes a Vite web application featuring dedicated interfaces for running scripts, interacting with an AI chat assistant, browsing database records, and inspecting plugin operations. The backend consists of custom server handlers, a SQLite/JSON-backed chat store (`chat-store.ts`), and integration with `corsair/inspect` and `@corsair-dev/mcp` tool definitions.

Sources: [`packages/studio/src/web/pages/ScriptPage.tsx:1-147](), [`packages/studio/src/web/pages/ChatPage.tsx:1-228](), [`packages/studio/src/server/handlers/chat.ts:1-236]()

---

## Server Architecture & API Handlers
The Studio backend exposes REST and Server-Sent Events (SSE) endpoints via a lightweight router [packages/studio/src/server/router.ts](). The handlers coordinate execution across the local Corsair instance, managing tenants, script evaluation, database entity browsing, and AI chat sessions.

```mermaid
graph TD
    Client["StudioWebClient"] -->|HTTP/SSE| Router["StudioRouter"]
    Router -->|GET /api/status| StatusHandler["statusHandler"]
    Router -->|POST /api/script| ScriptHandler["runScriptHandler"]
    Router -->|POST /api/chat| ChatHandler["chatStreamHandler"]
    Router -->|GET /api/db/rows| DbHandler["dbEntityRowsHandler"]
    Router -->|GET /api/operations| OpsHandler["listOperationsHandler"]
    ChatHandler -->|uses| ChatStore["chatStore"]
    ChatHandler -->|uses| ToolDefs["buildCorsairToolDefs"]
    OpsHandler -->|uses| Inspect["corsair/inspect"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Router,ChatHandler,ScriptHandler,DbHandler,OpsHandler,ChatStore,ToolDefs,Inspect default;
```
*Figure 1: Studio server architecture routing requests from the Vite web client to underlying Corsair inspection and execution engines.*

Sources: [`packages/studio/src/server/router.ts](), [`packages/studio/src/server/handlers/chat.ts:1-236](), [`packages/mcp/src/core/tools.ts:25-110]()

---

## Chat Store & Persistence
Chat conversations, messages, and token usage metrics are managed via `chat-store.ts`. Conversations are persisted locally to allow developers to review past interactions, audit tool calls, and track cumulative API token costs across sessions.

| Function / Component | File Path | Role |
| :--- | :--- | :--- |
| `appendMessage` | `packages/studio/src/server/chat-store.ts` | Appends user or assistant message blocks to a chat session. |
| `getMessages` | `packages/studio/src/server/chat-store.ts` | Retrieves stored message arrays for context reconstruction. |
| `chatExists` | `packages/studio/src/server/chat-store.ts` | Validates whether a given chat session identifier exists. |
| `withCost` | `packages/studio/src/server/chat-store.ts` | Computes token usage and estimated cost for assistant responses. |

Sources: [`packages/studio/src/server/chat-store.ts](), [`packages/studio/src/server/handlers/chat.ts:1-236]()

---

## Frontend Pages & Data Flow

### Script Page
The Script Page (`ScriptPage.tsx`) provides an interactive REPL environment where developers can write asynchronous JavaScript code with `corsair` available in scope [packages/studio/src/web/pages/ScriptPage.tsx:13-16](). In multi-tenant environments, developers select an active tenant from a dropdown before executing scripts [packages/studio/src/web/pages/ScriptPage.tsx:37-96]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant SP as "ScriptPage.tsx"
    participant API as "api.ts"
    participant SRV as "runScriptHandler"
    participant Corsair as "AnyCorsairInstance"

    User->>SP: "Modify script code & click Run"
    SP->>API: "runScript({ code, tenant })"
    API->>SRV: "POST /api/script"
    SRV->>Corsair: "Execute script in vm sandbox"
    Corsair-->>SRV: "Return execution result"
    SRV-->>API: "OperationResult JSON"
    API-->>SP: "Update state (result / durationMs)"
    SP-->>User: "Render JsonView or error badge"
```
*Figure 2: Data flow during script execution in the Studio Script Page.*

Sources: [`packages/studio/src/web/pages/ScriptPage.tsx:1-147]()

### Chat Page & AI Integration
The Chat Page (`ChatPage.tsx`) enables natural language interaction with Corsair operations through AI models via the Vercel AI SDK (`streamText`) [packages/studio/src/server/handlers/chat.ts:1-3]. Tool definitions are dynamically generated from Corsair integrations using `buildCorsairToolDefs` [packages/studio/src/server/handlers/chat.ts:139-141]().

```mermaid
graph TD
    ChatUI["ChatPage.tsx"] -->|POST /api/chat/stream| ChatStreamHandler["chatStreamHandler"]
    ChatStreamHandler -->|toAiMessages| CoreMessages["CoreMessage[]"]
    ChatStreamHandler -->|buildAiTools| ToolSet["ToolSet (AI SDK)"]
    ChatStreamHandler -->|streamText| LanguageModel["LanguageModel (OpenAI/Anthropic)"]
    LanguageModel -->|invokes tool| ToolSet
    ToolSet -->|calls| ToolDef["CorsairToolDef.handler"]
    ToolDef -->|invokes| CorsairClient["corsair Client"]
    CorsairClient -->|returns result| ToolDef
    ToolDef -->|returns JSON| ToolSet
    LanguageModel -->|streams response / usage| ChatStreamHandler
    ChatStreamHandler -->|SSE Events| ChatUI

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class ChatUI,ChatStreamHandler,CoreMessages,ToolSet,LanguageModel,ToolDef,CorsairClient default;
```
*Sequence / Data Flow 3: AI chat streaming and tool execution lifecycle bridging LLM tool calls to Corsair operations.*

Sources: [`packages/studio/src/web/pages/ChatPage.tsx:1-228](), [`packages/studio/src/server/handlers/chat.ts:139-162](), [`packages/mcp/src/core/tools.ts:25-110]()

### Database Page
The Database Page (`DatabasePage.tsx`) offers a structured tabular viewer for persistent entity records across integrations and tenants [packages/studio/src/web/pages/DatabasePage.tsx:7-118](). It supports real-time text search across payload fields, pagination, and sorting by creation or update timestamps [packages/studio/src/web/pages/DatabasePage.tsx:153-184]().

Sources: [`packages/studio/src/web/pages/DatabasePage.tsx:1-207]()

### Operations Page
The Operations Page and Plugin Detail view (`PluginDetail.tsx`) consume introspection data to display available API endpoints, webhooks, and database schemas grouped by plugin [packages/studio/src/web/pages/OperationsPage.tsx](), [packages/studio/src/web/pages/PluginDetail.tsx]().

Sources: [`packages/studio/src/web/pages/OperationsPage.tsx](), [`packages/studio/src/web/pages/PluginDetail.tsx]()

---

## Introspection Consumption (`corsair/inspect`)
Studio relies heavily on `corsair/inspect` utilities to introspect registered plugins, extract Zod schemas, and render operation parameters and types [packages/corsair/core/inspect/index.ts:1-46](). Functions like `listOperations` and `introspectPluginForDocs` convert internal Zod definitions into readable TypeScript-like signatures and structured metadata consumed by both the Studio frontend and the MCP server [packages/mcp/src/core/tools.ts:32-75]().

Sources: [`packages/corsair/core/inspect/index.ts:1-120](), [`packages/mcp/src/core/tools.ts:25-75]()

---

# Page: MCP & Agent Framework Integrations

# MCP & Agent Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/catalog-bot.yml](.github/workflows/catalog-bot.yml)
- [.github/workflows/catalog-hub-sync.yml](.github/workflows/catalog-hub-sync.yml)
- [demo/mcp/corsair.ts](demo/mcp/corsair.ts)
- [demo/mcp/db.ts](demo/mcp/db.ts)
- [demo/mcp/llm.ts](demo/mcp/llm.ts)
- [demo/mcp/package.json](demo/mcp/package.json)
- [demo/mcp/scripts/test-claude-api.ts](demo/mcp/scripts/test-claude-api.ts)
- [demo/mcp/scripts/test-claude-sdk.ts](demo/mcp/scripts/test-claude-sdk.ts)
- [demo/mcp/scripts/test-openai-agents.ts](demo/mcp/scripts/test-openai-agents.ts)
- [demo/mcp/server.ts](demo/mcp/server.ts)
- [demo/mcp/tsconfig.json](demo/mcp/tsconfig.json)
- [docs/llm-gateway.mdx](docs/llm-gateway.mdx)
- [explorer/README.md](explorer/README.md)
- [explorer/package.json](explorer/package.json)
- [explorer/pnpm-lock.yaml](explorer/pnpm-lock.yaml)
- [explorer/pnpm-workspace.yaml](explorer/pnpm-workspace.yaml)
- [explorer/src/catalog.ts](explorer/src/catalog.ts)
- [explorer/src/cli.ts](explorer/src/cli.ts)
- [explorer/src/index.ts](explorer/src/index.ts)
- [explorer/src/server.ts](explorer/src/server.ts)
- [explorer/src/types.ts](explorer/src/types.ts)
- [explorer/tsconfig.build.json](explorer/tsconfig.build.json)
- [packages/corsair/core/inspect/index.ts](packages/corsair/core/inspect/index.ts)
- [packages/corsair/inspect.ts](packages/corsair/inspect.ts)
- [packages/corsair/tests/inspect-job-meta.test.ts](packages/corsair/tests/inspect-job-meta.test.ts)
- [packages/mcp/src/adapters/anthropic-api.ts](packages/mcp/src/adapters/anthropic-api.ts)
- [packages/mcp/src/adapters/ollama.ts](packages/mcp/src/adapters/ollama.ts)
- [packages/mcp/src/adapters/openai-agents.ts](packages/mcp/src/adapters/openai-agents.ts)
- [packages/mcp/src/core/adapters.ts](packages/mcp/src/core/adapters.ts)
- [packages/mcp/src/core/json-schema.ts](packages/mcp/src/core/json-schema.ts)
- [packages/mcp/src/core/stdio.ts](packages/mcp/src/core/stdio.ts)
- [packages/mcp/src/core/tools.ts](packages/mcp/src/core/tools.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/studio/src/server/chat-store.ts](packages/studio/src/server/chat-store.ts)
- [packages/studio/src/server/handlers/chat.ts](packages/studio/src/server/handlers/chat.ts)
- [packages/studio/src/server/handlers/chats.ts](packages/studio/src/server/handlers/chats.ts)
- [packages/studio/src/server/handlers/operations.ts](packages/studio/src/server/handlers/operations.ts)
- [packages/studio/src/server/model-pricing.ts](packages/studio/src/server/model-pricing.ts)
- [packages/studio/src/server/router.ts](packages/studio/src/server/router.ts)
- [packages/studio/src/web/App.tsx](packages/studio/src/web/App.tsx)
- [packages/studio/src/web/api.ts](packages/studio/src/web/api.ts)
- [packages/studio/src/web/components/OperationInputForm.tsx](packages/studio/src/web/components/OperationInputForm.tsx)
- [packages/studio/src/web/components/Sidebar.tsx](packages/studio/src/web/components/Sidebar.tsx)
- [packages/studio/src/web/pages/ChatPage.tsx](packages/studio/src/web/pages/ChatPage.tsx)
- [packages/studio/src/web/pages/DatabasePage.tsx](packages/studio/src/web/pages/DatabasePage.tsx)
- [packages/studio/src/web/pages/OperationsPage.tsx](packages/studio/src/web/pages/OperationsPage.tsx)
- [packages/studio/src/web/pages/PluginDetail.tsx](packages/studio/src/web/pages/PluginDetail.tsx)
- [packages/studio/src/web/pages/ScriptPage.tsx](packages/studio/src/web/pages/ScriptPage.tsx)
- [scripts/build-explorer-catalog.ts](scripts/build-explorer-catalog.ts)
- [scripts/bump-updated-package-patches.mjs](scripts/bump-updated-package-patches.mjs)
- [scripts/catalog-bot.mjs](scripts/catalog-bot.mjs)
- [scripts/catalog-bot.test.mjs](scripts/catalog-bot.test.mjs)
- [scripts/import-plugin-icon.ts](scripts/import-plugin-icon.ts)
- [scripts/plugin-icon-sources/README.md](scripts/plugin-icon-sources/README.md)

</details>



The `@corsair-dev/mcp` package exposes Corsair's ecosystem of 40+ plugins to AI agents using the **Model Context Protocol (MCP)** and native framework adapters. Instead of manually writing custom tool definitions for every third-party API, Corsair dynamically introspects its entire operation tree—including APIs, webhooks, and database queries—converting Zod schemas into standardized agent tools with built-in permission guards.

### System Overview: Natural Language to Code Entity Space

The following diagram maps how natural language prompts from an AI agent translate into executed operations within Corsair's codebase via MCP tools.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["LLM / AI Agent"] -- "Prompts & Tool Calls" --> B["MCP Client SDK"]
    end

    subgraph "CorsairMCPBridge"
        B -- "JSON-RPC / SSE" --> C["packages/mcp/src/core/base.ts"]
        C -- "Uses" --> D["buildCorsairToolDefs()"]
        D -- "Exposes" --> E["list_operations"]
        D -- "Exposes" --> F["get_schema"]
        D -- "Exposes" --> G["run_script"]
    end

    subgraph "CodeEntitySpace"
        E & F & G -- "Invokes" --> H["createCorsair() Client Instance"]
        H -- "Executes" --> I["packages/corsair/core/plugins/"]
        H -- "Queries" --> J["packages/db/orm"]
    end

    style C stroke-dasharray: 5 5
```
**Sources:** [packages/mcp/src/core/tools.ts:25-108](), [packages/mcp/src/index.ts:1-17]()

---

## MCP Tool Definitions & Server

Corsair implements a discovery-driven design rather than mapping a single tool per API endpoint, which would quickly exhaust an LLM's context window. Through `buildCorsairToolDefs`, agents receive core primitives like `list_operations`, `get_schema`, and `run_script` sandbox execution [packages/mcp/src/core/tools.ts:25-108](). 

Servers can be hosted via standard input/output (`runStdioMcpServer`) for local tooling like Claude Desktop, via HTTP routers (`createMcpRouter`) for SSE-based remote transport [packages/mcp/src/index.ts:12-15](), or via the hosted `mcp.corsair.dev` endpoint.

For detailed information on tool building, sandbox memory restrictions, schema formatting, and transport options, see [MCP Tool Definitions & Server](#8.1).

**Sources:** [packages/mcp/src/core/tools.ts:25-108](), [packages/mcp/src/index.ts:12-15]()

---

## Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)

To support diverse agent development runtimes, Corsair provides adapter modules under `adapters/*` and `packages/mcp/src/adapters` [packages/mcp/src/index.ts:1-10](). These adapters handle framework-specific tool wrappers, form-field-to-Zod schema conversions, and execution loops for systems such as Mastra, Vercel AI SDK, Ollama, LangChain, and LlamaIndex.

### Adapter Execution Flow

```mermaid
graph LR
    subgraph "AgentRuntimes"
        A["Mastra Framework"] -->|ToolProvider| D
        B["Vercel AI SDK"] -->|createVercelAiMcpClient| D
        C["Ollama / LangChain"] -->|OllamaProvider| D
    end

    subgraph "CorsairAdapterLayer"
        D["packages/mcp/src/adapters/"] --> E["buildCorsairToolDefs()"]
        E --> F["CorsairClient"]
    end

    style D stroke-dasharray: 3 3
```
**Sources:** [packages/mcp/src/index.ts:1-10](), [packages/mcp/src/core/tools.ts:25-108]()

For implementation guides, form-field coercion utilities, and framework-specific code snippets, see [Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)](#8.2).

**Sources:** [packages/mcp/src/index.ts:1-10]()

---

## Multi-language Clients (Go, Python, Swift)

Beyond TypeScript and Node.js environments, Corsair provides client SDKs under the `clients/` directory to interface with the Corsair Cloud API and hosted Hub plane. These SDKs maintain strict parity with the OpenAPI specifications defined in `core/cloud`, allowing non-Node services to trigger operations, manage authentication states, and evaluate permissions remotely.

For package layouts, generated contracts, and cross-language integration examples, see [Multi-language Clients (Go, Python, Swift)](#8.3).

**Sources:** [packages/mcp/src/index.ts:1-17]()

---

## Sub-Pages
- **[MCP Tool Definitions & Server](#8.1)** — packages/mcp: list_operations, get_schema, run_script sandbox, request_permission, tool definition building, stdio/bin server, and the hosted mcp.corsair.dev endpoint.
- **[Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)](#8.2)** — adapters/* ToolProvider implementations and packages/mcp/src/adapters: mapping Corsair tool defs to each framework, form-field-to-zod conversion, demo usage.
- **[Multi-language Clients (Go, Python, Swift)](#8.3)** — clients/ SDKs for the Corsair Cloud API: package layouts, generated contracts, and parity with the OpenAPI contract in core/cloud.

---

# Page: MCP Tool Definitions & Server

# MCP Tool Definitions & Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/catalog-bot.yml](.github/workflows/catalog-bot.yml)
- [.github/workflows/catalog-hub-sync.yml](.github/workflows/catalog-hub-sync.yml)
- [demo/mcp/corsair.ts](demo/mcp/corsair.ts)
- [demo/mcp/db.ts](demo/mcp/db.ts)
- [demo/mcp/llm.ts](demo/mcp/llm.ts)
- [demo/mcp/package.json](demo/mcp/package.json)
- [demo/mcp/scripts/test-claude-api.ts](demo/mcp/scripts/test-claude-api.ts)
- [demo/mcp/scripts/test-claude-sdk.ts](demo/mcp/scripts/test-claude-sdk.ts)
- [demo/mcp/scripts/test-openai-agents.ts](demo/mcp/scripts/test-openai-agents.ts)
- [demo/mcp/server.ts](demo/mcp/server.ts)
- [demo/mcp/tsconfig.json](demo/mcp/tsconfig.json)
- [docs/llm-gateway.mdx](docs/llm-gateway.mdx)
- [explorer/README.md](explorer/README.md)
- [explorer/package.json](explorer/package.json)
- [explorer/pnpm-lock.yaml](explorer/pnpm-lock.yaml)
- [explorer/pnpm-workspace.yaml](explorer/pnpm-workspace.yaml)
- [explorer/src/catalog.ts](explorer/src/catalog.ts)
- [explorer/src/cli.ts](explorer/src/cli.ts)
- [explorer/src/index.ts](explorer/src/index.ts)
- [explorer/src/server.ts](explorer/src/server.ts)
- [explorer/src/types.ts](explorer/src/types.ts)
- [explorer/tsconfig.build.json](explorer/tsconfig.build.json)
- [packages/corsair/core/inspect/index.ts](packages/corsair/core/inspect/index.ts)
- [packages/corsair/inspect.ts](packages/corsair/inspect.ts)
- [packages/corsair/tests/inspect-job-meta.test.ts](packages/corsair/tests/inspect-job-meta.test.ts)
- [packages/mcp/src/adapters/anthropic-api.ts](packages/mcp/src/adapters/anthropic-api.ts)
- [packages/mcp/src/adapters/ollama.ts](packages/mcp/src/adapters/ollama.ts)
- [packages/mcp/src/adapters/openai-agents.ts](packages/mcp/src/adapters/openai-agents.ts)
- [packages/mcp/src/core/adapters.ts](packages/mcp/src/core/adapters.ts)
- [packages/mcp/src/core/json-schema.ts](packages/mcp/src/core/json-schema.ts)
- [packages/mcp/src/core/stdio.ts](packages/mcp/src/core/stdio.ts)
- [packages/mcp/src/core/tools.ts](packages/mcp/src/core/tools.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/studio/src/server/chat-store.ts](packages/studio/src/server/chat-store.ts)
- [packages/studio/src/server/handlers/chat.ts](packages/studio/src/server/handlers/chat.ts)
- [packages/studio/src/server/handlers/chats.ts](packages/studio/src/server/handlers/chats.ts)
- [packages/studio/src/server/handlers/operations.ts](packages/studio/src/server/handlers/operations.ts)
- [packages/studio/src/server/model-pricing.ts](packages/studio/src/server/model-pricing.ts)
- [packages/studio/src/server/router.ts](packages/studio/src/server/router.ts)
- [packages/studio/src/web/App.tsx](packages/studio/src/web/App.tsx)
- [packages/studio/src/web/api.ts](packages/studio/src/web/api.ts)
- [packages/studio/src/web/components/OperationInputForm.tsx](packages/studio/src/web/components/OperationInputForm.tsx)
- [packages/studio/src/web/components/Sidebar.tsx](packages/studio/src/web/components/Sidebar.tsx)
- [packages/studio/src/web/pages/ChatPage.tsx](packages/studio/src/web/pages/ChatPage.tsx)
- [packages/studio/src/web/pages/DatabasePage.tsx](packages/studio/src/web/pages/DatabasePage.tsx)
- [packages/studio/src/web/pages/OperationsPage.tsx](packages/studio/src/web/pages/OperationsPage.tsx)
- [packages/studio/src/web/pages/PluginDetail.tsx](packages/studio/src/web/pages/PluginDetail.tsx)
- [packages/studio/src/web/pages/ScriptPage.tsx](packages/studio/src/web/pages/ScriptPage.tsx)
- [scripts/build-explorer-catalog.ts](scripts/build-explorer-catalog.ts)
- [scripts/bump-updated-package-patches.mjs](scripts/bump-updated-package-patches.mjs)
- [scripts/catalog-bot.mjs](scripts/catalog-bot.mjs)
- [scripts/catalog-bot.test.mjs](scripts/catalog-bot.test.mjs)
- [scripts/import-plugin-icon.ts](scripts/import-plugin-icon.ts)
- [scripts/plugin-icon-sources/README.md](scripts/plugin-icon-sources/README.md)

</details>



## Purpose and Scope

The `packages/mcp` package provides Model Context Protocol (MCP) server implementations, tool builders, and framework adapters that expose Corsair's unified integration layer, plugin operations, and database entities to Large Language Models (LLMs) and autonomous agents. This enables agents to perform schema discovery, execute multi-step scripts safely within a JavaScript sandbox, and respect human-in-the-loop permission boundaries.

Sources: [packages/mcp/src/index.ts:1-17](), [packages/mcp/src/core/tools.ts:1-24]()

---

## Tool Definition Building (`buildCorsairToolDefs`)

The core of the MCP integration is `buildCorsairToolDefs()`, which accepts a `BaseMcpOptions` configuration object containing a resolved Corsair client and runtime parameters. It returns an array of `CorsairToolDef` objects ready for conversion into framework-specific tool definitions or MCP protocol responses.

```mermaid
graph TD
    A["BaseMcpOptions (corsair, runOptions)"] --> B["buildCorsairToolDefs()"]
    B --> C["list_operations"]
    B --> D["get_schema"]
    B --> E["run_script"]

    C --> F["listOperations()"]
    D --> G["formatGetSchemaResponse()"]
    E --> H["new Function('corsair', ...)"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: [packages/mcp/src/core/tools.ts:25-109](), [packages/mcp/src/core/adapters.ts:9-14]()

---

## Standard MCP Tools

Corsair defines three standard tools in `packages/mcp/src/core/tools.ts` that map natural language agent intents directly to Corsair core inspection and execution mechanisms.

| Tool Name | Purpose | Underlying Code Entity | Input Zod Shape |
| :--- | :--- | :--- | :--- |
| `list_operations` | Discovers available plugin endpoints or DB entities across the workspace. | `listOperations()` | `plugin` (optional string), `type` ('api' \| 'webhooks' \| 'db') |
| `get_schema` | Retrieves Zod schemas and metadata for a specific operation path. | `formatGetSchemaResponse()` | `path` (dot-path string) |
| `run_script` | Executes an async JavaScript code snippet with the `corsair` client in scope. | `new Function('corsair', ...)` | `code` (JS string) |

### 1. `list_operations`
Allows agents to query available API, webhook, and database operations. It calls `listOperations` from core with optional plugin and type filters.

Sources: [packages/mcp/src/core/tools.ts:30-54]()

### 2. `get_schema`
Accepts dot-paths (e.g., `slack.api.channels.list`) and formats the Zod input/output schemas into readable documentation via `formatGetSchemaResponse`.

Sources: [packages/mcp/src/core/tools.ts:55-75]()

### 3. `run_script` (The JavaScript Sandbox)
Instead of registering hundreds of individual plugin endpoints as distinct MCP tools (which exhausts context windows), Corsair exposes a unified `run_script` sandbox tool. 

* **Execution**: Evaluates the script using a dynamic `Function` constructor where `corsair` is the sole variable in scope.
* **Readonly Mode**: If `runOptions.readonly` is enabled, execution is wrapped in `runReadonly()`, causing any write or destructive operations to throw and abort.

```mermaid
graph TD
    A["Agent Intent (Natural Language)"] --> B["run_script Tool Handler"]
    B --> C{"Is Readonly Enabled?"}
    C -->|Yes| D["runReadonly(invoke)"]
    C -->|No| E["invoke()"]
    D --> F["Async JS Sandbox: new Function('corsair', code)"]
    E --> F
    F --> G["corsair client method execution"]
    G --> H["formatRunScriptResult() or formatRunScriptError()"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
Sources: [packages/mcp/src/core/tools.ts:76-105]()

---

## Server Transports and Hosting (`mcp.corsair.dev`)

The package provides multiple server initialization routines to bridge local and remote agent runners:

* **Stdio Server (`runStdioMcpServer`)**: Connects a standard MCP server instance over `StdioServerTransport` for local CLI tool usage (e.g. Claude Desktop integration).
* **HTTP Router (`createMcpRouter`)**: Exposes streamable HTTP endpoints for remote agent runtimes.
* **Hosted Endpoint (`mcp.corsair.dev`)**: The production managed MCP routing plane provided by Corsair Cloud, which proxies tool calls to tenant-scoped backend instances securely.

Sources: [packages/mcp/src/index.ts:12-15](), [packages/mcp/src/core/stdio.ts]()

---

# Page: Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)

# Framework Adapters (Mastra, LangChain, LlamaIndex, Vercel AI, Ollama)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare/action.yml](.github/actions/prepare/action.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [adapters/langchain/package.json](adapters/langchain/package.json)
- [adapters/llamaindex/package.json](adapters/llamaindex/package.json)
- [adapters/mastra/README.md](adapters/mastra/README.md)
- [adapters/mastra/package.json](adapters/mastra/package.json)
- [adapters/mastra/src/corsair-tool-provider.live.check.ts](adapters/mastra/src/corsair-tool-provider.live.check.ts)
- [adapters/mastra/src/form-field-to-zod.check.ts](adapters/mastra/src/form-field-to-zod.check.ts)
- [adapters/mastra/src/form-field-to-zod.ts](adapters/mastra/src/form-field-to-zod.ts)
- [adapters/mastra/src/index.ts](adapters/mastra/src/index.ts)
- [demo/mcp/corsair.ts](demo/mcp/corsair.ts)
- [demo/mcp/db.ts](demo/mcp/db.ts)
- [demo/mcp/llm.ts](demo/mcp/llm.ts)
- [demo/mcp/package.json](demo/mcp/package.json)
- [demo/mcp/scripts/test-claude-api.ts](demo/mcp/scripts/test-claude-api.ts)
- [demo/mcp/scripts/test-claude-sdk.ts](demo/mcp/scripts/test-claude-sdk.ts)
- [demo/mcp/scripts/test-openai-agents.ts](demo/mcp/scripts/test-openai-agents.ts)
- [demo/mcp/server.ts](demo/mcp/server.ts)
- [demo/mcp/tsconfig.json](demo/mcp/tsconfig.json)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/llm-gateway.mdx](docs/llm-gateway.mdx)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/corsair/inspect.ts](packages/corsair/inspect.ts)
- [packages/corsair/package.json](packages/corsair/package.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/mcp/src/adapters/anthropic-api.ts](packages/mcp/src/adapters/anthropic-api.ts)
- [packages/mcp/src/adapters/ollama.ts](packages/mcp/src/adapters/ollama.ts)
- [packages/mcp/src/adapters/openai-agents.ts](packages/mcp/src/adapters/openai-agents.ts)
- [packages/mcp/src/core/json-schema.ts](packages/mcp/src/core/json-schema.ts)
- [packages/mcp/src/core/stdio.ts](packages/mcp/src/core/stdio.ts)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/quaderno/package.json](packages/quaderno/package.json)
- [packages/servicenow/package.json](packages/servicenow/package.json)
- [packages/studio/package.json](packages/studio/package.json)
- [packages/studio/src/server/chat-store.ts](packages/studio/src/server/chat-store.ts)
- [packages/studio/src/server/handlers/chat.ts](packages/studio/src/server/handlers/chat.ts)
- [packages/studio/src/server/handlers/chats.ts](packages/studio/src/server/handlers/chats.ts)
- [packages/studio/src/server/handlers/operations.ts](packages/studio/src/server/handlers/operations.ts)
- [packages/studio/src/server/model-pricing.ts](packages/studio/src/server/model-pricing.ts)
- [packages/studio/src/server/router.ts](packages/studio/src/server/router.ts)
- [packages/studio/src/web/App.tsx](packages/studio/src/web/App.tsx)
- [packages/studio/src/web/api.ts](packages/studio/src/web/api.ts)
- [packages/studio/src/web/components/OperationInputForm.tsx](packages/studio/src/web/components/OperationInputForm.tsx)
- [packages/studio/src/web/components/Sidebar.tsx](packages/studio/src/web/components/Sidebar.tsx)
- [packages/studio/src/web/pages/ChatPage.tsx](packages/studio/src/web/pages/ChatPage.tsx)
- [packages/studio/src/web/pages/DatabasePage.tsx](packages/studio/src/web/pages/DatabasePage.tsx)
- [packages/studio/src/web/pages/OperationsPage.tsx](packages/studio/src/web/pages/OperationsPage.tsx)
- [packages/studio/src/web/pages/PluginDetail.tsx](packages/studio/src/web/pages/PluginDetail.tsx)
- [packages/studio/src/web/pages/ScriptPage.tsx](packages/studio/src/web/pages/ScriptPage.tsx)
- [packages/tldv/package.json](packages/tldv/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/changelog-entries.json](scripts/changelog-entries.json)
- [turbo.json](turbo.json)

</details>



The adapter layer within Corsair—housed across `packages/mcp/src/adapters` and individual `adapters/*` packages—bridges Corsair's unified tool and operation definitions (`CorsairToolDef`) with popular agent frameworks. This enables AI agents built on Mastra, LangChain, LlamaIndex, Vercel AI SDK, and Ollama to discover and invoke over 350+ integrations natively with managed OAuth, encryption, and permission guards.

Sources: [packages/mcp/package.json:1-128](), [adapters/mastra/package.json:1-65]()

---

## 1. Adapter Architecture & Tool Mapping

The adapter subsystem transforms internal Corsair tool definitions—which bundle Zod schemas, metadata, and bound execution handlers—into native framework-specific tool constructs. To avoid forcing heavy framework runtimes on all users, these adapters rely on dynamic `import()` calls and optional peer dependencies.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["createCorsair()"] --> B["buildCorsairToolDefs()"]
        B --> C["CorsairToolDef"]
        C --> D["formFieldToZod()"]
    end

    subgraph "Natural Language Space"
        D --> E["MastraTool"]
        D --> F["LangChainDynamicTool"]
        D --> G["LlamaIndexTool"]
        D --> H["VercelAiTool"]
        D --> I["OllamaTool"]
    end

    E & F & G & H & I --> J["LLM Agent Tool Execution"]
```
Sources: [packages/mcp/package.json:76-111](), [adapters/mastra/package.json:43-54]()

### Form-Field-to-Zod Conversion
To support dynamic forms and plugin schemas, adapters utilize conversion utilities (`formFieldToZod`) that translate JSON schema fragments and configuration field lists into strict runtime Zod validation objects (`z.object()`). This ensures that inputs generated by LLMs conform exactly to what the downstream Corsair plugin endpoint expects.

Sources: [adapters/mastra/package.json:41](), [packages/mcp/package.json:78]()

---

## 2. Mastra Adapter (`adapters/mastra`)

The `@corsair-dev/mastra` package provides a specialized `ToolProvider` implementation that registers Corsair operations as native Mastra tools.

- **Tool Creation**: It leverages `createTool` from `@mastra/core/tools` to build strongly typed tools [adapters/mastra/package.json:48]().
- **Schema Wrapping**: It maps the input shape derived from `buildCorsairToolDefs` into a Zod object schema [adapters/mastra/package.json:41]().
- **Result Handling**: The execution wrapper inspects the returned payload, serializes complex content blocks, and handles errors by propagating descriptive messages back to the Mastra agent loop.

```mermaid
classDiagram
    class MastraToolProvider {
        +name: string
        +buildTools(options: BaseMcpOptions) Promise~Record~string, MastraTool~~
    }
    class ToolBuilder {
        +buildCorsairToolDefs() CorsairToolDef[]
        +formFieldToZod() ZodObject
    }

    MastraToolProvider --> ToolBuilder : uses
```
Sources: [adapters/mastra/package.json:1-65](), [packages/mcp/package.json:74]()

Sources: [adapters/mastra/package.json:1-65]()

---

## 3. LangChain & LlamaIndex Adapters

Integration with LangChain (`@corsair-dev/langchain`) and LlamaIndex (`@corsair-dev/llamaindex`) enables agents built on `@langchain/core` and `@llamaindex/core` to invoke Corsair operations seamlessly.

### LangChain Integration
The LangChain adapter maps `CorsairToolDef` instances into Dynamic Structured Tools compatible with LangChain's agent executor. Parameter schemas are translated directly into JSON Schema objects that LangChain binds to OpenAI, Anthropic, or local chat models.

### LlamaIndex Integration
The LlamaIndex adapter converts tool definitions into `FunctionTool` objects. When an agent decides to call an integration endpoint (e.g., creating a GitHub issue or querying Slack channels), the LlamaIndex adapter executes the bound handler within the appropriate tenant context.

Sources: [packages/mcp/package.json:72-73](), [adapters/langchain/package.json:1-66](), [adapters/llamaindex/package.json:1-65]()

---

## 4. Vercel AI SDK & Ollama Adapters

For applications utilizing the Vercel AI SDK (`ai`) or running local models via Ollama, the MCP package provides HTTP and direct client adapters.

- **Vercel AI Transport**: Utilizes `@ai-sdk/mcp` to communicate with a hosted or local Corsair MCP server instance, mapping exposed tools directly to `generateText` and `streamText` function calls [packages/mcp/package.json:71]().
- **Ollama Adapter**: Located in `packages/mcp/src/adapters/ollama.ts`, this adapter formats Corsair tool definitions into the tool-calling structure expected by Ollama endpoints, allowing local open-source models to execute enterprise integrations safely [packages/mcp/src/adapters/ollama.ts:1]()].

**Execution Data Flow for Framework Adapters**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Agent Prompt"] --> B["Framework Tool Call Event"]
    end

    subgraph "Code Entity Space"
        B --> C["Adapter Handler Execution"]
        C --> D["CorsairClient / Tenant Scope"]
        D --> E["Endpoint Handler & Permission Check"]
        E --> F["Encrypted Credential Retrieval (KEK/DEK)"]
        F --> G["External API / Plugin Dispatch"]
    end

    G --> H["Standardized Content Result"]
```
Sources: [packages/mcp/package.json:1-128](), [packages/mcp/src/adapters/ollama.ts:1]()

Sources: [packages/mcp/package.json:1-128](), [packages/mcp/src/adapters/ollama.ts:1]()

---

## 5. Demo Usage & Integration Suites

The monorepo contains comprehensive demo suites under `demo/mcp/` that validate framework adapter behavior across different runtime targets.

- **Demo Apps**: Packages such as `demo/mcp` configure local webhook servers, test scripts (`demo/mcp/scripts/test-openai-agents.ts`, `demo/mcp/scripts/test-claude-api.ts`), and client wiring to verify end-to-end execution.
- **Test Validation**: Framework packages execute validation checks (e.g., `tsx src/corsair-tool-provider.check.ts`) to ensure schema compatibility and prevent drift between core Corsair definitions and framework expectations.

Sources: [adapters/mastra/package.json:41](), [packages/mcp/package.json:1-128]()

---

# Page: Multi-language Clients (Go, Python, Swift)

# Multi-language Clients (Go, Python, Swift)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/langchain/package.json](adapters/langchain/package.json)
- [adapters/llamaindex/package.json](adapters/llamaindex/package.json)
- [adapters/mastra/package.json](adapters/mastra/package.json)
- [docs/changelog.mdx](docs/changelog.mdx)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/corsair/core/cloud/client.ts](packages/corsair/core/cloud/client.ts)
- [packages/corsair/core/cloud/contract.openapi.yaml](packages/corsair/core/cloud/contract.openapi.yaml)
- [packages/corsair/core/cloud/http.ts](packages/corsair/core/cloud/http.ts)
- [packages/corsair/core/cloud/index.ts](packages/corsair/core/cloud/index.ts)
- [packages/corsair/core/cloud/manage.ts](packages/corsair/core/cloud/manage.ts)
- [packages/corsair/core/cloud/routes.ts](packages/corsair/core/cloud/routes.ts)
- [packages/corsair/core/cloud/url.ts](packages/corsair/core/cloud/url.ts)
- [packages/corsair/core/cloud/v1/errors.ts](packages/corsair/core/cloud/v1/errors.ts)
- [packages/corsair/core/cloud/v1/http.ts](packages/corsair/core/cloud/v1/http.ts)
- [packages/corsair/core/cloud/v1/instance.ts](packages/corsair/core/cloud/v1/instance.ts)
- [packages/corsair/core/management/db.ts](packages/corsair/core/management/db.ts)
- [packages/corsair/core/permissions/approval-message.ts](packages/corsair/core/permissions/approval-message.ts)
- [packages/corsair/package.json](packages/corsair/package.json)
- [packages/corsair/tests/approval-message.test.ts](packages/corsair/tests/approval-message.test.ts)
- [packages/corsair/tests/cloud/client.test.ts](packages/corsair/tests/cloud/client.test.ts)
- [packages/corsair/tests/cloud/index.test.ts](packages/corsair/tests/cloud/index.test.ts)
- [packages/corsair/tests/cloud/manage.test.ts](packages/corsair/tests/cloud/manage.test.ts)
- [packages/corsair/tests/hub-config.test.ts](packages/corsair/tests/hub-config.test.ts)
- [packages/corsair/tests/hub-instance-header.test.ts](packages/corsair/tests/hub-instance-header.test.ts)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/quaderno/package.json](packages/quaderno/package.json)
- [packages/servicenow/package.json](packages/servicenow/package.json)
- [packages/studio/package.json](packages/studio/package.json)
- [packages/tldv/package.json](packages/tldv/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/changelog-entries.json](scripts/changelog-entries.json)

</details>



This page details the multi-language client SDKs (Go, Python, and Swift) designed to interact with the Corsair Cloud API. It covers the package layouts, the underlying OpenAPI contract defined in `packages/corsair/core/cloud/contract.openapi.yaml`, and how schema parity, authentication, and error handling are maintained across different programming environments.

---

## 1. Cloud API Contract & Route Binding

The Corsair Cloud API serves as the centralized plane for managing instances, tenants, scoped credentials, and managed billing operations. The canonical specification of this API is maintained as an OpenAPI contract within the core codebase.

The API contract defines paths for tenant lifecycle management, cloud runtime authentication, instance pinning, and usage reporting. These routes are bound via server-side modules that map incoming HTTP requests to internal operations.

```mermaid
graph TD
    sub5["OpenAPI Specification"]
    sub5 -->|Defines Schema| node1["packages/corsair/core/cloud/contract.openapi.yaml"]
    node1 -->|Generates Routes| node2["packages/corsair/core/cloud/routes.ts"]
    node2 -->|Executes Handlers| node3["packages/corsair/core/cloud/manage.ts"]
    node3 -->|Validates Requests| node4["packages/corsair/core/cloud/client.ts"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Cloud API Contract to Runtime Execution.*

**Sources:** `packages/corsair/core/cloud/contract.openapi.yaml`, `packages/corsair/core/cloud/routes.ts`, `packages/corsair/core/cloud/manage.ts`, `packages/corsair/core/cloud/client.ts`

---

## 2. Package Layouts & Contract Parity

To ensure that developers using Go, Python, or Swift enjoy native idioms without sacrificing type safety or feature completeness, the client packages maintain strict parity with the core TypeScript client definitions (`packages/corsair/core/cloud/client.ts`). 

Each language SDK mirrors the directory structure and naming conventions of the core cloud operations:
- **Go (`clients/go`)**: Uses strict structs mapped via JSON tags, providing idiomatic error returns and context propagation (`context.Context`).
- **Python (`clients/python`)**: Implements typed dataclasses/Pydantic models with synchronous and asynchronous client wrappers (`httpx`-backed).
- **Swift (`clients/swift`)**: Employs `Codable` structs, `async/await` concurrency models, and explicit error enums mapping to server error codes.

```mermaid
graph TD
    sub1["Cloud Core API"] -->|Exposes Operations| nodeA["packages/corsair/core/cloud/http.ts"]
    nodeA -->|Transports Payload| nodeB["clients/go"]
    nodeA -->|Transports Payload| nodeC["clients/python"]
    nodeA -->|Transports Payload| nodeD["clients/swift"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Multi-Language Client Request Routing.*

**Sources:** `packages/corsair/core/cloud/http.ts`, `packages/corsair/core/cloud/v1/http.ts`, `packages/corsair/core/cloud/v1/instance.ts`

---

## 3. Client Implementation Architecture & Error Translation

Client requests executed through Go, Python, or Swift SDKs must conform to the security and transport requirements of the Corsair Cloud. This includes HMAC signing, instance header injection (`packages/corsair/tests/hub-instance-header.test.ts`), and handling standardized error structures (`packages/corsair/core/cloud/v1/errors.ts`).

### Data Flow and Error Handling

When a client SDK invokes a remote cloud method, the transport layer handles base URL resolution (`packages/corsair/core/cloud/url.ts`), request signing, and error code mapping.

```mermaid
sequenceDiagram
    participant App as Client App (Go/Python/Swift)
    participant Client as SDK Transport Layer
    participant Hub as packages/corsair/core/cloud/routes.ts
    participant ErrorHandler as packages/corsair/core/cloud/v1/errors.ts

    App->>Client: Call Cloud API Method
    Client->>Hub: HTTP Request with Headers & Nonce
    Hub-->>Client: HTTP Error Response
    Client->>ErrorHandler: Parse Error Payload
    ErrorHandler-->>Client: Typed SDK Error Exception
    Client-->>App: Propagate Idiomatic Error
```
*Figure 3: Cross-Language Error Translation Lifecycle.*

**Sources:** `packages/corsair/core/cloud/url.ts`, `packages/corsair/core/cloud/routes.ts`, `packages/corsair/core/cloud/v1/errors.ts`, `packages/corsair/tests/cloud/client.test.ts`

---

## 4. Testing and Parity Verification

To prevent drift between the OpenAPI contract and the multi-language client implementations, the core test suite includes integration tests verifying client request signatures, response serialization, and management handler behavior (`packages/corsair/tests/cloud/manage.test.ts`).

| Test Suite File | Scope | Description |
| :--- | :--- | :--- |
| `packages/corsair/tests/cloud/client.test.ts` | Cloud Client | Validates HTTP client payloads and request headers. |
| `packages/corsair/tests/cloud/manage.test.ts` | Management API | Verifies management operations and database interactions (`packages/corsair/core/management/db.ts`). |
| `packages/corsair/tests/cloud/index.test.ts` | End-to-End Cloud | Tests full routing and error handling behaviors. |

**Sources:** `packages/corsair/tests/cloud/client.test.ts`, `packages/corsair/tests/cloud/manage.test.ts`, `packages/corsair/tests/cloud/index.test.ts`, `packages/corsair/core/management/db.ts`

---

# Page: Plugin Catalog

# Plugin Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/docs.json](docs/docs.json)
- [docs/plugins/render/api.mdx](docs/plugins/render/api.mdx)
- [docs/plugins/render/database.mdx](docs/plugins/render/database.mdx)
- [docs/plugins/render/overview.mdx](docs/plugins/render/overview.mdx)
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
- [packages/render/README.md](packages/render/README.md)
- [packages/render/client.ts](packages/render/client.ts)
- [packages/render/endpoints.test.ts](packages/render/endpoints.test.ts)
- [packages/render/endpoints/build-sources.ts](packages/render/endpoints/build-sources.ts)
- [packages/render/endpoints/environments.ts](packages/render/endpoints/environments.ts)
- [packages/render/endpoints/index.ts](packages/render/endpoints/index.ts)
- [packages/render/endpoints/metrics.ts](packages/render/endpoints/metrics.ts)
- [packages/render/endpoints/observability.ts](packages/render/endpoints/observability.ts)
- [packages/render/endpoints/path.ts](packages/render/endpoints/path.ts)
- [packages/render/endpoints/platform.ts](packages/render/endpoints/platform.ts)
- [packages/render/endpoints/remaining-resources.ts](packages/render/endpoints/remaining-resources.ts)
- [packages/render/endpoints/resources.ts](packages/render/endpoints/resources.ts)
- [packages/render/endpoints/services.ts](packages/render/endpoints/services.ts)
- [packages/render/endpoints/types.ts](packages/render/endpoints/types.ts)
- [packages/render/environments.test.ts](packages/render/environments.test.ts)
- [packages/render/error-handlers.ts](packages/render/error-handlers.ts)
- [packages/render/index.ts](packages/render/index.ts)
- [packages/render/jest.config.cjs](packages/render/jest.config.cjs)
- [packages/render/live.api.test.ts](packages/render/live.api.test.ts)
- [packages/render/package.json](packages/render/package.json)
- [packages/render/plugin-docs.yaml](packages/render/plugin-docs.yaml)
- [packages/render/plugin.test.ts](packages/render/plugin.test.ts)
- [packages/render/routes.test.ts](packages/render/routes.test.ts)
- [packages/render/save.test.ts](packages/render/save.test.ts)
- [packages/render/schema.test.ts](packages/render/schema.test.ts)
- [packages/render/schema/database.ts](packages/render/schema/database.ts)
- [packages/render/wire.test.ts](packages/render/wire.test.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Corsair provides a catalog of over 400 built-in plugin packages [packages/corsair/core/constants.ts:15-386]() covering communication, developer infrastructure, data, business, and commerce. Each plugin is a self-contained module exposing typed API endpoint trees, webhook handlers, Zod validation schemas, and local database entity persistence.

This page serves as a high-level parent overview of the plugin ecosystem, structural conventions, and categorization. For in-depth technical specifications, consult the respective child pages.

---

## 9.1. Plugin Anatomy & Request Lifecycle

Every plugin in the Corsair monorepo follows a canonical file layout and architectural pattern. Using reference implementations like Render [packages/render/index.ts:1-240](), Recall.ai, eSputnik, and Enginemailer, plugin packages are structured around predictable components:

*   `index.ts`: The main entry point exporting the plugin factory function, context types, and bound endpoints.
*   `client.ts`: Low-level HTTP transport builders (e.g., `makeRenderRequest`) handling authentication injection and base URLs.
*   `endpoints/`: Typed endpoint modules with Zod input/output validation schemas [packages/render/endpoints/types.ts:1-186]().
*   `schema/`: Entity persistence and Kysely table definitions.
*   `webhooks/`: Inbound event routers, signature verifiers, and tenant matchers.
*   `error-handlers.ts`: Custom error mapping, retry strategies, and rate limit recovery.
*   `plugin-docs.yaml`: Metadata configuration for documentation and Explorer indexing.
*   `tests/`: Comprehensive unit, schema validation [packages/render/schema.test.ts:27-70](), and live API integration tests [packages/render/endpoints.test.ts:156-267]().

```mermaid
graph TD
    subgraph "Plugin Directory"
        A["index.ts"] --> B["client.ts"]
        A --> C["endpoints/"]
        A --> D["schema/"]
        A --> E["webhooks/"]
        A --> F["error-handlers.ts"]
    end

    subgraph "Runtime Execution"
        C --> G["bindEndpointsRecursively"]
        E --> H["processWebhook"]
        D --> I["PluginEntityClient"]
    end

    style A stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
Sources: [packages/render/index.ts:1-240](), [packages/render/endpoints/types.ts:1-186](), [packages/render/schema.test.ts:27-70]()

For details, see [Plugin Anatomy & Request Lifecycle](#9.1).

---

## 9.2. Communication & Productivity Plugins

Communication and productivity plugins manage real-time messaging, calendars, document collaboration, and task tracking. These integrations frequently bind webhooks for live event updates and maintain local state for channels, threads, and documents.

*   **Messaging & Collaboration:** Slack, Microsoft Teams, Telegram, Discord, Google Chat.
*   **Email & Workspace:** Gmail, Outlook, Google Workspace (Calendar, Sheets, Docs, Drive), OneDrive, SharePoint, Dropbox.
*   **Project Tracking:** Notion, Linear, Jira, Todoist, Trello, Asana.

For details, see [Communication & Productivity Plugins](#9.2).

---

## 9.3. Developer, Infrastructure & Data Plugins

Developer and infrastructure plugins provide control planes for cloud hosting, vector databases, source code management, security filtering, and automated web scraping.

*   **Source Control & CI/CD:** GitHub, GitLab, Render, Buildkite, CircleCI.
*   **Data, Search & Vector Stores:** Snowflake, Qdrant, Pinecone, ClickHouse, Neon.
*   **Security & Automation:** DNSFilter, Codacy, Replicate, Apify, AgentQL, Reducto, Browser Use, Mem0.

For details, see [Developer, Infrastructure & Data Plugins](#9.3).

---

## 9.4. Business, Commerce & Marketing Plugins

Business and marketing integrations handle payment gateways, invoicing, applicant tracking systems, e-signatures, customer support desks, and marketing automation campaigns.

*   **Commerce & Payments:** Gumroad, Razorpay, Quaderno, Dodo Payments, Lemonsqueezy.
*   **HR & Operations:** ServiceNow, Lever, Workable, BambooHR, eSignatures, DocuSign.
*   **Marketing & Messaging:** EmailOctopus, eSputnik, Enginemailer, Enigma, FinerWorks, Ticketmaster, Vestaboard, Chaser, ZohoDesk, Instagram, Reddit, Spotify, HTMLtoImage, WakaTime, RetellAI, tl;dv, Bonsai.

For details, see [Business, Commerce & Marketing Plugins](#9.4).

---

## 9.5. Building a Custom Plugin

When a service is not covered by the 400+ built-in packages, developers can scaffold and validate custom plugins using Corsair's authoring workflow. 

The authoring pipeline relies on CLI scaffolding scripts like `generate-plugin.ts` and `generate-plugin-from-json.ts`, automated linting via `validate-plugins.ts`, required `plugin-docs.yaml` metadata, and registration within `BaseProviders` [packages/corsair/core/constants.ts:15-386](). Custom plugins adhere to strict TypeScript tsconfig, tsup bundling, and Jest testing conventions.

For details, see [Building a Custom Plugin](#9.5).

---

# Page: Plugin Anatomy & Request Lifecycle

# Plugin Anatomy & Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/esputnik/api.mdx](docs/plugins/esputnik/api.mdx)
- [docs/plugins/esputnik/database.mdx](docs/plugins/esputnik/database.mdx)
- [docs/plugins/esputnik/overview.mdx](docs/plugins/esputnik/overview.mdx)
- [docs/plugins/render/api.mdx](docs/plugins/render/api.mdx)
- [docs/plugins/render/database.mdx](docs/plugins/render/database.mdx)
- [docs/plugins/render/overview.mdx](docs/plugins/render/overview.mdx)
- [packages/enginemailer/README.md](packages/enginemailer/README.md)
- [packages/enginemailer/client.test.ts](packages/enginemailer/client.test.ts)
- [packages/enginemailer/client.ts](packages/enginemailer/client.ts)
- [packages/enginemailer/endpoints.test.ts](packages/enginemailer/endpoints.test.ts)
- [packages/enginemailer/endpoints/campaigns.ts](packages/enginemailer/endpoints/campaigns.ts)
- [packages/enginemailer/endpoints/index.ts](packages/enginemailer/endpoints/index.ts)
- [packages/enginemailer/endpoints/n8n.ts](packages/enginemailer/endpoints/n8n.ts)
- [packages/enginemailer/endpoints/subscribers.ts](packages/enginemailer/endpoints/subscribers.ts)
- [packages/enginemailer/endpoints/types.ts](packages/enginemailer/endpoints/types.ts)
- [packages/enginemailer/error-handlers.ts](packages/enginemailer/error-handlers.ts)
- [packages/enginemailer/index.ts](packages/enginemailer/index.ts)
- [packages/enginemailer/live.api.test.ts](packages/enginemailer/live.api.test.ts)
- [packages/enginemailer/n8n-client.ts](packages/enginemailer/n8n-client.ts)
- [packages/enginemailer/package.json](packages/enginemailer/package.json)
- [packages/enginemailer/plugin.test.ts](packages/enginemailer/plugin.test.ts)
- [packages/enginemailer/schema.test.ts](packages/enginemailer/schema.test.ts)
- [packages/enginemailer/schema/database.ts](packages/enginemailer/schema/database.ts)
- [packages/esputnik/README.md](packages/esputnik/README.md)
- [packages/esputnik/client.test.ts](packages/esputnik/client.test.ts)
- [packages/esputnik/client.ts](packages/esputnik/client.ts)
- [packages/esputnik/empty-responses.test.ts](packages/esputnik/empty-responses.test.ts)
- [packages/esputnik/endpoints.test.ts](packages/esputnik/endpoints.test.ts)
- [packages/esputnik/endpoints/index.ts](packages/esputnik/endpoints/index.ts)
- [packages/esputnik/endpoints/types.ts](packages/esputnik/endpoints/types.ts)
- [packages/esputnik/error-handlers.ts](packages/esputnik/error-handlers.ts)
- [packages/esputnik/index.ts](packages/esputnik/index.ts)
- [packages/esputnik/jest.config.cjs](packages/esputnik/jest.config.cjs)
- [packages/esputnik/package.json](packages/esputnik/package.json)
- [packages/esputnik/plugin-docs.yaml](packages/esputnik/plugin-docs.yaml)
- [packages/esputnik/registry.test.ts](packages/esputnik/registry.test.ts)
- [packages/esputnik/request-contracts.json](packages/esputnik/request-contracts.json)
- [packages/esputnik/request-contracts.test.ts](packages/esputnik/request-contracts.test.ts)
- [packages/esputnik/schema.test.ts](packages/esputnik/schema.test.ts)
- [packages/esputnik/test-fixtures.ts](packages/esputnik/test-fixtures.ts)
- [packages/recallai/calendars.test.ts](packages/recallai/calendars.test.ts)
- [packages/recallai/client.test.ts](packages/recallai/client.test.ts)
- [packages/recallai/client.ts](packages/recallai/client.ts)
- [packages/recallai/endpoints.test.ts](packages/recallai/endpoints.test.ts)
- [packages/recallai/endpoints/artifact-types.ts](packages/recallai/endpoints/artifact-types.ts)
- [packages/recallai/endpoints/artifacts.ts](packages/recallai/endpoints/artifacts.ts)
- [packages/recallai/endpoints/bots.ts](packages/recallai/endpoints/bots.ts)
- [packages/recallai/endpoints/calendar-types.ts](packages/recallai/endpoints/calendar-types.ts)
- [packages/recallai/endpoints/calendar.ts](packages/recallai/endpoints/calendar.ts)
- [packages/recallai/endpoints/calendars.ts](packages/recallai/endpoints/calendars.ts)
- [packages/recallai/endpoints/google-logins.ts](packages/recallai/endpoints/google-logins.ts)
- [packages/recallai/endpoints/index.ts](packages/recallai/endpoints/index.ts)
- [packages/recallai/endpoints/media.ts](packages/recallai/endpoints/media.ts)
- [packages/recallai/endpoints/recordings.ts](packages/recallai/endpoints/recordings.ts)
- [packages/recallai/endpoints/types.ts](packages/recallai/endpoints/types.ts)
- [packages/recallai/endpoints/workspace-operations.ts](packages/recallai/endpoints/workspace-operations.ts)
- [packages/recallai/error-handlers.test.ts](packages/recallai/error-handlers.test.ts)
- [packages/recallai/error-handlers.ts](packages/recallai/error-handlers.ts)
- [packages/recallai/google-logins.test.ts](packages/recallai/google-logins.test.ts)
- [packages/recallai/index.ts](packages/recallai/index.ts)
- [packages/recallai/json.ts](packages/recallai/json.ts)
- [packages/recallai/recordings.test.ts](packages/recallai/recordings.test.ts)
- [packages/recallai/schema.test.ts](packages/recallai/schema.test.ts)
- [packages/recallai/transcripts.test.ts](packages/recallai/transcripts.test.ts)
- [packages/recallai/tsconfig.json](packages/recallai/tsconfig.json)
- [packages/recallai/workspace-operations.test.ts](packages/recallai/workspace-operations.test.ts)
- [packages/render/README.md](packages/render/README.md)
- [packages/render/client.ts](packages/render/client.ts)
- [packages/render/endpoints.test.ts](packages/render/endpoints.test.ts)
- [packages/render/endpoints/build-sources.ts](packages/render/endpoints/build-sources.ts)
- [packages/render/endpoints/environments.ts](packages/render/endpoints/environments.ts)
- [packages/render/endpoints/index.ts](packages/render/endpoints/index.ts)
- [packages/render/endpoints/metrics.ts](packages/render/endpoints/metrics.ts)
- [packages/render/endpoints/observability.ts](packages/render/endpoints/observability.ts)
- [packages/render/endpoints/path.ts](packages/render/endpoints/path.ts)
- [packages/render/endpoints/platform.ts](packages/render/endpoints/platform.ts)
- [packages/render/endpoints/remaining-resources.ts](packages/render/endpoints/remaining-resources.ts)
- [packages/render/endpoints/resources.ts](packages/render/endpoints/resources.ts)
- [packages/render/endpoints/services.ts](packages/render/endpoints/services.ts)
- [packages/render/endpoints/types.ts](packages/render/endpoints/types.ts)
- [packages/render/environments.test.ts](packages/render/environments.test.ts)
- [packages/render/error-handlers.ts](packages/render/error-handlers.ts)
- [packages/render/index.ts](packages/render/index.ts)
- [packages/render/jest.config.cjs](packages/render/jest.config.cjs)
- [packages/render/live.api.test.ts](packages/render/live.api.test.ts)
- [packages/render/package.json](packages/render/package.json)
- [packages/render/plugin-docs.yaml](packages/render/plugin-docs.yaml)
- [packages/render/plugin.test.ts](packages/render/plugin.test.ts)
- [packages/render/routes.test.ts](packages/render/routes.test.ts)
- [packages/render/save.test.ts](packages/render/save.test.ts)
- [packages/render/schema.test.ts](packages/render/schema.test.ts)
- [packages/render/schema/database.ts](packages/render/schema/database.ts)
- [packages/render/wire.test.ts](packages/render/wire.test.ts)

</details>



## Purpose & Scope
This page details the internal architecture and request lifecycle of Corsair plugins. Using `render`, `recallai`, `esputnik`, and `enginemailer` as reference implementations, we examine how typed endpoint trees, strict Zod schemas, custom request transports (`make<Plugin>Request`), domain-specific error classes, retry/error handlers, and entity definitions work together to create predictable, robust integrations.

Sources: [packages/render/index.ts:1-271](), [packages/recallai/index.ts:1-235](), [packages/esputnik/endpoints/index.ts:1-85](), [packages/enginemailer/client.test.ts:1-140]()

---

## 1. Plugin Structural Anatomy

A Corsair plugin packages all code required to communicate with a third-party SaaS API or SDK into a modular structure. Each plugin exposes a root entry point (`index.ts`) that exports the plugin factory function, context types, endpoint definitions, and a schema object.

### Structural Component Mapping
The diagram below maps natural language architectural components to their concrete file and module representations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PluginFactory["Plugin Factory Function"]
        EndpointTree["Typed Endpoint Tree"]
        InputSchemas["Zod Input Schemas"]
        TransportClient["HTTP Transport Client"]
        ErrorMapping["API Error Classes"]
    end

    subgraph "Code Entity Space"
        F1["render() / recallai() / enginemailer()\npackages/render/index.ts:244-250"]
        F2["renderEndpointsNested / accountEndpoints\npackages/render/index.ts:257()"]
        F3["RenderEndpointInputSchemas\npackages/render/endpoints/types.ts:15-30"]
        F4["makeRenderRequest / makeEnginemailerRequest\npackages/enginemailer/client.test.ts:7-8"]
        F5["EnginemailerAPIError / RenderAPIError\npackages/enginemailer/client.test.ts:6-6"]
    end

    PluginFactory --> F1
    EndpointTree --> F2
    InputSchemas --> F3
    TransportClient --> F4
    ErrorMapping --> F5
```
Sources: [packages/render/index.ts:244-257](), [packages/render/endpoints/types.ts:15-30](), [packages/enginemailer/client.test.ts:6-8]()

---

## 2. Typed Endpoint Trees & Zod Input/Output Schemas

Corsair plugins enforce rigid data boundaries using Zod. Every endpoint defined in a plugin binds an input schema and an output schema, guaranteeing runtime safety before requests hit the network transport.

### Input and Output Validation Flow
When a caller invokes an operation (e.g., `plugin.endpoints.services.list(ctx, input)`), the request passes through the validation pipeline before the underlying HTTP client executes.

```mermaid
graph TD
    subgraph "Invocation Space"
        Call["Endpoint Invocation\nplugin.endpoints.services.list(ctx, input)"]
    end

    subgraph "Code Entity Space"
        Validate["Zod Schema Validation\nRenderEndpointInputSchemas.services.list\npackages/render/schema.test.ts:48-57"]
        Transport["Transport Layer Dispatch\nmakeRenderRequest()\npackages/render/schema.test.ts:49-51"]
        OutputParse["Response Parsing & Coercion\nRenderServiceSchema\npackages/render/endpoints/types.ts:3-13"]
    end

    Call --> Validate
    Validate -->|Valid Input| Transport
    Validate -->|Invalid Input| Throw1["ZodError / ValidationError"]
    Transport --> OutputParse
    OutputParse -->|Valid Response| Return["Typed Output"]
    OutputParse -->|Invalid Response| Throw2["ZodError / Response Parse Failure"]
```

For instance, the Render plugin defines comprehensive input constraints for list operations:
```typescript
const ListServicesInputSchema = z.object({
	name: z.array(z.string()).optional(),
	type: z.array(z.string()).optional(),
	limit: z.number().int().min(1).max(100).optional(),
	cursor: z.string().optional(),
});
```
This is verified during test suites to ensure zero invalid payloads escape the boundary [packages/render/schema.test.ts:48-70](). Similarly, eSputnik defines flexible response collection envelopes and optional pagination queries using Zod refinement and record pass-throughs [packages/esputnik/endpoints/types.ts:1-63]().

Sources: [packages/render/endpoints/types.ts:1-38](), [packages/render/schema.test.ts:42-70](), [packages/esputnik/endpoints/types.ts:1-63]()

---

## 3. Transports (`make<Plugin>Request`)

Plugin transports decouple endpoint route assembly from HTTP execution. They wrap `corsair/http`'s shared request implementation (`request`) while injecting provider-specific base URLs, authentication headers, and rate-limit configurations.

### Transport Configuration Example
In `enginemailer`, the transport enforces API key header authentication (`APIKey`) and disables duplicate transport-level retries since application-level rate limiting is handled explicitly [packages/enginemailer/client.test.ts:30-53]():

```typescript
export const ENGINEMAILER_RATE_LIMIT_CONFIG = {
    maxRetries: 0,
};
```

When an HTTP call is made, headers and query parameters are serialized according to the provider's specification. For example, Render serializes arrays as comma-separated strings for query parameters (`name=api,worker`), which is verified in endpoint test suites [packages/render/endpoints.test.ts:181-196]().

Sources: [packages/enginemailer/client.test.ts:30-75](), [packages/render/endpoints.test.ts:171-196](), [packages/recallai/endpoints.test.ts:46-75]()

---

## 4. API Error Classes & Status Handlers

Plugins map low-level HTTP transport errors or provider-specific JSON error envelopes into domain-specific error hierarchies.

### Error Handling & Wrapping Flow
```mermaid
graph TD
    subgraph "Network Space"
        HTTP["HTTP Response (e.g., 401 Unauthorized / 429 Rate Limited)"]
    end

    subgraph "Code Entity Space"
        RawError["corsair/http ApiError\npackages/enginemailer/client.test.ts:96-106"]
        Wrapper["Plugin API Error Class\nEnginemailerAPIError / RenderAPIError\npackages/enginemailer/client.test.ts:111-115"]
        Matcher["Error Matcher / Handler\nerrorHandlers.AUTH_ERROR\npackages/enginemailer/client.test.ts:185-185"]
    end

    HTTP --> RawError
    RawError --> Wrapper
    Wrapper --> Matcher
```

Some providers return errors inside a standard HTTP 200 response body (e.g., Enginemailer REST status failures where `Result.StatusCode` contains an error code like `500`) [packages/enginemailer/client.test.ts:142-167](). The transport inspects the body and explicitly raises an `EnginemailerAPIError`:

```typescript
it('raises a 200 response whose Result.StatusCode is an error', async () => {
    // EnginemailerAPIError is constructed with status and statusText matching Result
});
```

Sources: [packages/enginemailer/client.test.ts:94-187](), [packages/render/live.api.test.ts:83-102]()

---

## 5. Local Entity Persistence

Plugins optionally declare local entities and metadata models inside their schema definitions. While plugins like `recallai` store no local entities (`entities: {}`) [packages/recallai/schema.test.ts:17-21](), other plugins utilize Kysely-backed core tables and Zod schemas to manage integration state, accounts, and cached records [packages/render/schema.test.ts:27-41]().

### Schema & Entity Declaration Table
| Plugin | Version Declaration | Entity Storage Behavior | Source File Reference |
| :--- | :--- | :--- | :--- |
| **Render** | Semver (e.g. `^\d+\.\d+\.\d+$`) | Declares local resource entity maps | [packages/render/schema.test.ts:28-40]() |
| **Recall.ai** | Semver | Stateless workspace operations (empty entity map) | [packages/recallai/schema.test.ts:18-21]() |

Sources: [packages/render/schema.test.ts:27-41](), [packages/recallai/schema.test.ts:17-22]()

---

# Page: Communication & Productivity Plugins

# Communication & Productivity Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/plugin-credentials.mdx](docs/guides/plugin-credentials.mdx)
- [docs/plugins/discord/api.mdx](docs/plugins/discord/api.mdx)
- [docs/plugins/gemini/api.mdx](docs/plugins/gemini/api.mdx)
- [docs/plugins/gmail/api.mdx](docs/plugins/gmail/api.mdx)
- [docs/plugins/gmail/get-credentials.mdx](docs/plugins/gmail/get-credentials.mdx)
- [docs/plugins/gmail/overview.mdx](docs/plugins/gmail/overview.mdx)
- [docs/plugins/googlecalendar/get-credentials.mdx](docs/plugins/googlecalendar/get-credentials.mdx)
- [docs/plugins/googledocs/api.mdx](docs/plugins/googledocs/api.mdx)
- [docs/plugins/googledocs/overview.mdx](docs/plugins/googledocs/overview.mdx)
- [docs/plugins/googlesheets/get-credentials.mdx](docs/plugins/googlesheets/get-credentials.mdx)
- [docs/plugins/hubspot/api.mdx](docs/plugins/hubspot/api.mdx)
- [docs/plugins/hubspot/database.mdx](docs/plugins/hubspot/database.mdx)
- [docs/plugins/hubspot/overview.mdx](docs/plugins/hubspot/overview.mdx)
- [docs/plugins/hubspot/webhooks.mdx](docs/plugins/hubspot/webhooks.mdx)
- [docs/plugins/reducto/api.mdx](docs/plugins/reducto/api.mdx)
- [docs/plugins/reducto/database.mdx](docs/plugins/reducto/database.mdx)
- [docs/plugins/reducto/overview.mdx](docs/plugins/reducto/overview.mdx)
- [docs/plugins/slack/api.mdx](docs/plugins/slack/api.mdx)
- [docs/plugins/slack/overview.mdx](docs/plugins/slack/overview.mdx)
- [packages/airtable/index.ts](packages/airtable/index.ts)
- [packages/airtable/package.json](packages/airtable/package.json)
- [packages/amplitude/package.json](packages/amplitude/package.json)
- [packages/asana/jest.config.cjs](packages/asana/jest.config.cjs)
- [packages/asana/package.json](packages/asana/package.json)
- [packages/bitwarden/api.test.ts](packages/bitwarden/api.test.ts)
- [packages/bitwarden/client.test.ts](packages/bitwarden/client.test.ts)
- [packages/bitwarden/error-handlers.test.ts](packages/bitwarden/error-handlers.test.ts)
- [packages/bitwarden/index.ts](packages/bitwarden/index.ts)
- [packages/bitwarden/jest.config.cjs](packages/bitwarden/jest.config.cjs)
- [packages/bitwarden/tsconfig.json](packages/bitwarden/tsconfig.json)
- [packages/bitwarden/webhooks/types.test.ts](packages/bitwarden/webhooks/types.test.ts)
- [packages/box/package.json](packages/box/package.json)
- [packages/cal/package.json](packages/cal/package.json)
- [packages/calendly/package.json](packages/calendly/package.json)
- [packages/corsair/hub/credentials-delivery.ts](packages/corsair/hub/credentials-delivery.ts)
- [packages/corsair/hub/managed-oauth.ts](packages/corsair/hub/managed-oauth.ts)
- [packages/corsair/oauth/renewal.ts](packages/corsair/oauth/renewal.ts)
- [packages/corsair/tests/credentials-delivery-report.test.ts](packages/corsair/tests/credentials-delivery-report.test.ts)
- [packages/corsair/tests/managed-oauth-report.test.ts](packages/corsair/tests/managed-oauth-report.test.ts)
- [packages/corsair/tests/subscription-renewal.test.ts](packages/corsair/tests/subscription-renewal.test.ts)
- [packages/discord/endpoints/types.ts](packages/discord/endpoints/types.ts)
- [packages/discord/message-components.test.ts](packages/discord/message-components.test.ts)
- [packages/discord/package.json](packages/discord/package.json)
- [packages/dodopayments/api.test.ts](packages/dodopayments/api.test.ts)
- [packages/dodopayments/jest.config.cjs](packages/dodopayments/jest.config.cjs)
- [packages/dodopayments/tsconfig.json](packages/dodopayments/tsconfig.json)
- [packages/dropbox/endpoints.test.ts](packages/dropbox/endpoints.test.ts)
- [packages/dropbox/endpoints/files.ts](packages/dropbox/endpoints/files.ts)
- [packages/dropbox/index.ts](packages/dropbox/index.ts)
- [packages/dropbox/jest.config.cjs](packages/dropbox/jest.config.cjs)
- [packages/dropbox/package.json](packages/dropbox/package.json)
- [packages/exa/package.json](packages/exa/package.json)
- [packages/figma/package.json](packages/figma/package.json)
- [packages/github/jest.config.cjs](packages/github/jest.config.cjs)
- [packages/github/webhooks.test.ts](packages/github/webhooks.test.ts)
- [packages/github/webhooks/types.ts](packages/github/webhooks/types.ts)
- [packages/gitlab/api.test.ts](packages/gitlab/api.test.ts)
- [packages/gitlab/client.test.ts](packages/gitlab/client.test.ts)
- [packages/gitlab/client.ts](packages/gitlab/client.ts)
- [packages/gitlab/index.ts](packages/gitlab/index.ts)
- [packages/gitlab/integration.test.ts](packages/gitlab/integration.test.ts)
- [packages/gitlab/jest.config.cjs](packages/gitlab/jest.config.cjs)
- [packages/gitlab/package.json](packages/gitlab/package.json)
- [packages/gitlab/tsconfig.json](packages/gitlab/tsconfig.json)
- [packages/gmail/README.md](packages/gmail/README.md)
- [packages/gmail/client.ts](packages/gmail/client.ts)
- [packages/gmail/endpoints/index.ts](packages/gmail/endpoints/index.ts)
- [packages/gmail/endpoints/labels-persistence.test.ts](packages/gmail/endpoints/labels-persistence.test.ts)
- [packages/gmail/endpoints/labels.ts](packages/gmail/endpoints/labels.ts)
- [packages/gmail/endpoints/messages-persistence.test.ts](packages/gmail/endpoints/messages-persistence.test.ts)
- [packages/gmail/endpoints/messages.ts](packages/gmail/endpoints/messages.ts)
- [packages/gmail/endpoints/query-params.test.ts](packages/gmail/endpoints/query-params.test.ts)
- [packages/gmail/endpoints/threads.ts](packages/gmail/endpoints/threads.ts)
- [packages/gmail/endpoints/types.ts](packages/gmail/endpoints/types.ts)
- [packages/gmail/jest.config.cjs](packages/gmail/jest.config.cjs)
- [packages/gmail/package.json](packages/gmail/package.json)
- [packages/gmail/plugin-docs.yaml](packages/gmail/plugin-docs.yaml)
- [packages/googlecalendar/endpoints/types.ts](packages/googlecalendar/endpoints/types.ts)
- [packages/googlecalendar/package.json](packages/googlecalendar/package.json)
- [packages/googlecalendar/schema/database.ts](packages/googlecalendar/schema/database.ts)
- [packages/googlecalendar/types.ts](packages/googlecalendar/types.ts)
- [packages/googledocs/README.md](packages/googledocs/README.md)
- [packages/googledocs/api.test.ts](packages/googledocs/api.test.ts)
- [packages/googledocs/client.test.ts](packages/googledocs/client.test.ts)
- [packages/googledocs/client.ts](packages/googledocs/client.ts)
- [packages/googledocs/endpoints/documents.ts](packages/googledocs/endpoints/documents.ts)
- [packages/googledocs/endpoints/index.ts](packages/googledocs/endpoints/index.ts)
- [packages/googledocs/endpoints/sheets.ts](packages/googledocs/endpoints/sheets.ts)
- [packages/googledocs/endpoints/types.ts](packages/googledocs/endpoints/types.ts)
- [packages/googledocs/index.ts](packages/googledocs/index.ts)
- [packages/googledocs/package.json](packages/googledocs/package.json)
- [packages/googledocs/types.ts](packages/googledocs/types.ts)
- [packages/googledocs/webhooks/changes.ts](packages/googledocs/webhooks/changes.ts)
- [packages/googledrive/package.json](packages/googledrive/package.json)
- [packages/googlesheets/client.ts](packages/googlesheets/client.ts)
- [packages/googlesheets/endpoints.test.ts](packages/googlesheets/endpoints.test.ts)
- [packages/googlesheets/endpoints/index.ts](packages/googlesheets/endpoints/index.ts)
- [packages/googlesheets/endpoints/sheets.ts](packages/googlesheets/endpoints/sheets.ts)
- [packages/googlesheets/endpoints/spreadsheets.ts](packages/googlesheets/endpoints/spreadsheets.ts)
- [packages/googlesheets/endpoints/types.ts](packages/googlesheets/endpoints/types.ts)
- [packages/googlesheets/jest.config.cjs](packages/googlesheets/jest.config.cjs)
- [packages/googlesheets/package.json](packages/googlesheets/package.json)
- [packages/googlesheets/types.ts](packages/googlesheets/types.ts)
- [packages/hubspot/api.test.ts](packages/hubspot/api.test.ts)
- [packages/hubspot/endpoints/contacts.ts](packages/hubspot/endpoints/contacts.ts)
- [packages/hubspot/endpoints/index.ts](packages/hubspot/endpoints/index.ts)
- [packages/hubspot/endpoints/types.ts](packages/hubspot/endpoints/types.ts)
- [packages/hubspot/index.ts](packages/hubspot/index.ts)
- [packages/hubspot/integration.test.ts](packages/hubspot/integration.test.ts)
- [packages/hubspot/package.json](packages/hubspot/package.json)
- [packages/hubspot/plugin-docs.yaml](packages/hubspot/plugin-docs.yaml)
- [packages/jira/index.ts](packages/jira/index.ts)
- [packages/jira/package.json](packages/jira/package.json)
- [packages/linear/client.ts](packages/linear/client.ts)
- [packages/linear/index.ts](packages/linear/index.ts)
- [packages/linear/package.json](packages/linear/package.json)
- [packages/notion/endpoints/users.ts](packages/notion/endpoints/users.ts)
- [packages/notion/index.ts](packages/notion/index.ts)
- [packages/notion/package.json](packages/notion/package.json)
- [packages/onedrive/index.ts](packages/onedrive/index.ts)
- [packages/onedrive/managed-webhook.test.ts](packages/onedrive/managed-webhook.test.ts)
- [packages/onedrive/package.json](packages/onedrive/package.json)
- [packages/outlook/index.ts](packages/outlook/index.ts)
- [packages/outlook/managed-webhook.test.ts](packages/outlook/managed-webhook.test.ts)
- [packages/outlook/package.json](packages/outlook/package.json)
- [packages/sharepoint/index.ts](packages/sharepoint/index.ts)
- [packages/sharepoint/package.json](packages/sharepoint/package.json)
- [packages/sharepoint/webhooks/list-changes.ts](packages/sharepoint/webhooks/list-changes.ts)
- [packages/sharepoint/webhooks/types.ts](packages/sharepoint/webhooks/types.ts)
- [packages/sharepoint/webhooks/verify-client-state.test.ts](packages/sharepoint/webhooks/verify-client-state.test.ts)
- [packages/sharepoint/webhooks/webhooks.test.ts](packages/sharepoint/webhooks/webhooks.test.ts)
- [packages/slack/api.test.ts](packages/slack/api.test.ts)
- [packages/slack/endpoints/admin.ts](packages/slack/endpoints/admin.ts)
- [packages/slack/endpoints/channels.ts](packages/slack/endpoints/channels.ts)
- [packages/slack/endpoints/index.ts](packages/slack/endpoints/index.ts)
- [packages/slack/endpoints/types.ts](packages/slack/endpoints/types.ts)
- [packages/slack/index.ts](packages/slack/index.ts)
- [packages/slack/integration.test.ts](packages/slack/integration.test.ts)
- [packages/slack/jest.config.cjs](packages/slack/jest.config.cjs)
- [packages/slack/oauth-config.test.ts](packages/slack/oauth-config.test.ts)
- [packages/slack/package.json](packages/slack/package.json)
- [packages/spotify/package.json](packages/spotify/package.json)
- [packages/teams/index.ts](packages/teams/index.ts)
- [packages/teams/package.json](packages/teams/package.json)
- [packages/telegram/README.md](packages/telegram/README.md)
- [packages/telegram/index.ts](packages/telegram/index.ts)
- [packages/telegram/integration.test.ts](packages/telegram/integration.test.ts)
- [packages/todoist/README.md](packages/todoist/README.md)
- [packages/todoist/api.test.ts](packages/todoist/api.test.ts)
- [packages/todoist/endpoints.test.ts](packages/todoist/endpoints.test.ts)
- [packages/todoist/endpoints/tasks.ts](packages/todoist/endpoints/tasks.ts)
- [packages/todoist/endpoints/types.ts](packages/todoist/endpoints/types.ts)
- [packages/todoist/index.ts](packages/todoist/index.ts)
- [packages/todoist/jest.config.cjs](packages/todoist/jest.config.cjs)
- [packages/todoist/package.json](packages/todoist/package.json)
- [packages/trello/package.json](packages/trello/package.json)

</details>



This page documents the plugins within the Corsair ecosystem dedicated to communication, project management, and productivity. These plugins provide a unified, typed interface for interacting with third-party REST and GraphQL APIs, handling real-time webhooks, and maintaining a local synchronized database state through `corsair_entities` and related tables.

---

## 1. Overview of Plugin Architecture & Webhook Processing

Communication and productivity plugins follow a strict structural pattern that maps natural language requests or inbound webhook events to typed TypeScript functions and database operations.

### Data Flow: API to Database Persistence
When an operation is executed, the plugin invokes provider-specific request wrappers, parses inputs/outputs using Zod schemas, and optionally persists the synchronized entities into the local database context (`ctx.db`).

**Diagram: API Execution and Persistence Flow**
```mermaid
graph TD
    User[""UserNaturalLanguageRequest""] -->|InferredAction| Client["CorsairClient"]
    Client -->|Invokes| Plugin["PluginPackage"]
    Plugin -->|Calls| EndpointFn["EndpointFunction"]
    EndpointFn -->|HTTPRequest| ExternalAPI["ExternalProviderAPI"]
    ExternalAPI -->|JSONResponse| EndpointFn
    EndpointFn -->|UpsertEntity| DB["CorsairDatabaseSchema"]
    EndpointFn -->|TypedResult| Client

    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space"
        Client
        Plugin
        EndpointFn
        DB
    end
```
Sources: [packages/corsair/core.ts:1-18](), [packages/googlesheets/endpoints/sheets.ts:47-106]()

---

## 2. Slack & Slackbot Plugin

The Slack plugin provides comprehensive access to conversations, messaging, users, user groups, files, and reactions.

### Authentication & Key Management
*   **Auth Types:** `bot_token` (default) or `oauth_2`.
*   **Key Manager:** Uses `AccountKeyManager` to manage `SLACK_BOT_TOKEN` or dynamic OAuth tokens [packages/slack/index.ts:1-16]().

### Key Endpoints
*   `channels.list`: Lists public and private channels (`slackEndpointSchemas['channels.list']`) [packages/slack/index.ts:92-138]()
*   `messages.post`: Posts a message to a designated channel [packages/slack/index.ts:179-185]()
*   `users.list`: Retrieves workspace member directory [packages/slack/index.ts:110-111]()

### Webhook Handling
Slack webhooks are matched via tenant-aware routing (`matchSlackTenantWebhook`) and cover events such as URL challenge verification, message creation/edits, and reaction additions [packages/slack/index.ts:40-48]().

Sources: [packages/slack/index.ts:40-138](), [packages/slack/package.json:1-25]()

---

## 3. Project Management Plugins (Linear & Jira)

Project management plugins bridge asynchronous issue tracking systems with local database projections.

### Linear Plugin
*   **Auth Type:** `api_key` (Internal Integration Token).
*   **Operations:** Implements GraphQL-backed handlers for issues, projects, teams, and comments.
*   **Error Handling:** Retries up to 5 times on rate limits using exponential backoff, while failing immediately on Zod validation errors.

### Jira Plugin
*   **Auth Type:** `oauth_2` or `api_key`.
*   **Operations:** Interfaces with Atlassian Jira REST APIs to manage issues, sprints, project boards, and transitions.

Sources: [packages/todoist/endpoints/tasks.ts:1-30]()

---

## 4. Google Workspace Plugins (Gmail, Calendar, Docs, Drive, Sheets)

Google Workspace plugins share a unified authentication architecture (`oauth_2` with managed refresh flows) and utilize specialized webhook header reconstruction helpers (`buildGoogleChannelBody`) for push notifications.

### Google Sheets Plugin Anatomy
The Google Sheets plugin (`@corsair-dev/googlesheets`) provides robust spreadsheet and row management operations backed by Zod schemas and automatic database persistence.

**Diagram: Google Sheets Row Append & Persistence Flow**
```mermaid
graph TD
    UserReq[""sheetsAppendRow(ctx, input)""] -->|ValidatesInput| ZodSchema["GoogleSheetsEndpointInputSchemas.sheetsAppendRow"]
    ZodSchema -->|MakesRequest| AuthReq["makeAuthenticatedSheetsRequest"]
    AuthReq -->|HTTP POST| GoogleAPI["GoogleSheetsAPI"]
    GoogleAPI -->|ReturnsUpdates| AuthReq
    AuthReq -->|ExtractsRange| RangeParser["sheetNameFromRange()"]
    RangeParser -->|UpsertsRow| DBStore["ctx.db.rows.upsertByEntityId()"]
    DBStore -->|LogsEvent| AuditLog["logEventFromContext()"]

    subgraph "Natural Language Space"
        UserReq
    end

    subgraph "Code Entity Space"
        ZodSchema
        AuthReq
        RangeParser
        DBStore
        AuditLog
    end
```
Sources: [packages/googlesheets/endpoints/sheets.ts:47-106](), [packages/googlesheets/endpoints/types.ts:27-36]()

### Key Endpoints & Schemas
*   `spreadsheetsCreate`: Creates a new spreadsheet with custom properties [packages/googlesheets/endpoints/types.ts:13-21]()
*   `sheetsAppendRow`: Appends rows using A1-notation ranges with auto-detected sheet names [packages/googlesheets/endpoints/sheets.ts:47-106]()
*   `sheetsAppendOrUpdateRow`: Conditionally updates or appends based on a key column match [packages/googlesheets/endpoints/sheets.ts:108-225]()
*   `sheetsGetRows`: Queries range values with custom value and date render options [packages/googlesheets/endpoints/types.ts:55-65]()

Sources: [packages/googlesheets/endpoints/sheets.ts:1-106](), [packages/googlesheets/endpoints/types.ts:27-125](), [packages/googlesheets/endpoints.test.ts:37-82]()

---

## 5. Microsoft Ecosystem (Outlook, Teams, OneDrive, SharePoint)

Microsoft plugins integrate with the Microsoft Graph API to manage enterprise mail, calendars, team chats, and file storage.

### SharePoint & OneDrive Plugins
*   **Auth Type:** `oauth_2` or `managed` (`sharepointAuthConfig`) [packages/sharepoint/index.ts:63-71]().
*   **Key Endpoints:** `listsListAll`, `itemsCreate`, `filesUpload`, `filesDownload` [packages/sharepoint/index.ts:116-223]().
*   **Webhooks:** Subscribes to Graph API change notifications using client state validation and tenant matchers (`matchSharepointTenantWebhook`) [packages/sharepoint/index.ts:43-48]().

Sources: [packages/sharepoint/index.ts:63-115]()

---

## 6. Messaging & Collaboration Plugins (Telegram, Discord)

Messaging plugins enable realtime bot interaction, channel moderation, and rich media dispatch.

### Telegram Plugin (`@corsair-dev/telegram`)
*   **Auth Type:** `bot_token` (configured via `TelegramPluginOptions`) [packages/telegram/index.ts:70-77]().
*   **Key Endpoints:** `sendMessage`, `getChat`, `getChatAdministrators`, `answerCallbackQuery`, `getFile` [packages/telegram/index.ts:98-123]().
*   **Webhooks:** Handles `callbackQuery`, `message`, `poll`, and `inlineQuery` events via `matchTelegramTenantWebhook` [packages/telegram/index.ts:130-143]().

### Discord Plugin
*   **Auth Type:** `bot_token`.
*   **Operations:** Manages guilds, channels, member roles, and message embeds.

Sources: [packages/telegram/index.ts:70-143](), [packages/telegram/package.json:1-10]()

---

## 7. Productivity & Storage Plugins (Notion, Dropbox, Todoist, Trello)

Productivity plugins manage structured documents, cloud file trees, tasks, and kanban boards.

### Todoist Plugin (`@corsair-dev/todoist`)
*   **Auth Type:** `api_key`.
*   **Key Endpoints:** Tasks API (`close`, `create`, `deleteTask`, `get`, `getMany`, `move`, `quickAdd`, `reopen`, `update`) [packages/todoist/endpoints/tasks.ts:7-221]().
*   **Entity Persistence:** Automatically upserts task entities into `ctx.db.tasks` on read/write actions [packages/todoist/endpoints/tasks.ts:33-37]().

Sources: [packages/todoist/endpoints/tasks.ts:1-154](), [packages/todoist/endpoints.test.ts:1-55]()

---

# Page: Developer, Infrastructure & Data Plugins

# Developer, Infrastructure & Data Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/api-key.mdx](docs/concepts/api-key.mdx)
- [docs/concepts/auth.mdx](docs/concepts/auth.mdx)
- [docs/plugins/browseruse/api.mdx](docs/plugins/browseruse/api.mdx)
- [docs/plugins/browseruse/database.mdx](docs/plugins/browseruse/database.mdx)
- [docs/plugins/browseruse/overview.mdx](docs/plugins/browseruse/overview.mdx)
- [docs/plugins/dnsfilter/api.mdx](docs/plugins/dnsfilter/api.mdx)
- [docs/plugins/dnsfilter/database.mdx](docs/plugins/dnsfilter/database.mdx)
- [docs/plugins/dnsfilter/overview.mdx](docs/plugins/dnsfilter/overview.mdx)
- [docs/plugins/mem0/api.mdx](docs/plugins/mem0/api.mdx)
- [docs/plugins/mem0/database.mdx](docs/plugins/mem0/database.mdx)
- [docs/plugins/mem0/overview.mdx](docs/plugins/mem0/overview.mdx)
- [docs/plugins/qdrant/api.mdx](docs/plugins/qdrant/api.mdx)
- [docs/plugins/qdrant/database.mdx](docs/plugins/qdrant/database.mdx)
- [docs/plugins/qdrant/overview.mdx](docs/plugins/qdrant/overview.mdx)
- [docs/plugins/render/api.mdx](docs/plugins/render/api.mdx)
- [docs/plugins/render/database.mdx](docs/plugins/render/database.mdx)
- [docs/plugins/render/overview.mdx](docs/plugins/render/overview.mdx)
- [docs/plugins/snowflake/api.mdx](docs/plugins/snowflake/api.mdx)
- [docs/plugins/snowflake/database.mdx](docs/plugins/snowflake/database.mdx)
- [docs/plugins/snowflake/overview.mdx](docs/plugins/snowflake/overview.mdx)
- [docs/plugins/turbotpipes/api.mdx](docs/plugins/turbotpipes/api.mdx)
- [docs/plugins/turbotpipes/database.mdx](docs/plugins/turbotpipes/database.mdx)
- [docs/plugins/turbotpipes/overview.mdx](docs/plugins/turbotpipes/overview.mdx)
- [packages/agentql/client.ts](packages/agentql/client.ts)
- [packages/agentql/endpoints/browser-sessions.ts](packages/agentql/endpoints/browser-sessions.ts)
- [packages/agentql/endpoints/cache-keys.test.ts](packages/agentql/endpoints/cache-keys.test.ts)
- [packages/agentql/endpoints/cache-keys.ts](packages/agentql/endpoints/cache-keys.ts)
- [packages/agentql/endpoints/index.ts](packages/agentql/endpoints/index.ts)
- [packages/agentql/endpoints/query-data.ts](packages/agentql/endpoints/query-data.ts)
- [packages/agentql/endpoints/query-document.ts](packages/agentql/endpoints/query-document.ts)
- [packages/agentql/endpoints/types.ts](packages/agentql/endpoints/types.ts)
- [packages/agentql/endpoints/usage.ts](packages/agentql/endpoints/usage.ts)
- [packages/agentql/error-handlers.ts](packages/agentql/error-handlers.ts)
- [packages/apify/endpoints/operations.ts](packages/apify/endpoints/operations.ts)
- [packages/apify/endpoints/rest-types.ts](packages/apify/endpoints/rest-types.ts)
- [packages/apify/endpoints/rest.ts](packages/apify/endpoints/rest.ts)
- [packages/apify/error-handlers.ts](packages/apify/error-handlers.ts)
- [packages/apify/index.ts](packages/apify/index.ts)
- [packages/apify/operations.test.ts](packages/apify/operations.test.ts)
- [packages/apify/package.json](packages/apify/package.json)
- [packages/apify/rest-client.ts](packages/apify/rest-client.ts)
- [packages/apify/schema/database.ts](packages/apify/schema/database.ts)
- [packages/apify/schema/index.ts](packages/apify/schema/index.ts)
- [packages/browseruse/README.md](packages/browseruse/README.md)
- [packages/browseruse/api.test.ts](packages/browseruse/api.test.ts)
- [packages/browseruse/client.ts](packages/browseruse/client.ts)
- [packages/browseruse/endpoints/browsers.ts](packages/browseruse/endpoints/browsers.ts)
- [packages/browseruse/endpoints/index.ts](packages/browseruse/endpoints/index.ts)
- [packages/browseruse/endpoints/runs.ts](packages/browseruse/endpoints/runs.ts)
- [packages/browseruse/endpoints/save.ts](packages/browseruse/endpoints/save.ts)
- [packages/browseruse/endpoints/types.ts](packages/browseruse/endpoints/types.ts)
- [packages/browseruse/error-handlers.ts](packages/browseruse/error-handlers.ts)
- [packages/browseruse/index.ts](packages/browseruse/index.ts)
- [packages/browseruse/integration.test.ts](packages/browseruse/integration.test.ts)
- [packages/browseruse/plugin-docs.yaml](packages/browseruse/plugin-docs.yaml)
- [packages/browseruse/save.test.ts](packages/browseruse/save.test.ts)
- [packages/browseruse/schema/database.ts](packages/browseruse/schema/database.ts)
- [packages/codacy/api.test.ts](packages/codacy/api.test.ts)
- [packages/codacy/client.test.ts](packages/codacy/client.test.ts)
- [packages/codacy/client.ts](packages/codacy/client.ts)
- [packages/codacy/endpoints/account.ts](packages/codacy/endpoints/account.ts)
- [packages/codacy/endpoints/analysis.ts](packages/codacy/endpoints/analysis.ts)
- [packages/codacy/endpoints/handlers.test.ts](packages/codacy/endpoints/handlers.test.ts)
- [packages/codacy/endpoints/index.ts](packages/codacy/endpoints/index.ts)
- [packages/codacy/endpoints/organizations.ts](packages/codacy/endpoints/organizations.ts)
- [packages/codacy/endpoints/output-validation.test.ts](packages/codacy/endpoints/output-validation.test.ts)
- [packages/codacy/endpoints/patterns.ts](packages/codacy/endpoints/patterns.ts)
- [packages/codacy/endpoints/repositories.ts](packages/codacy/endpoints/repositories.ts)
- [packages/codacy/endpoints/tools.ts](packages/codacy/endpoints/tools.ts)
- [packages/codacy/endpoints/types.ts](packages/codacy/endpoints/types.ts)
- [packages/codacy/index.ts](packages/codacy/index.ts)
- [packages/codacy/integration.test.ts](packages/codacy/integration.test.ts)
- [packages/codacy/schema.test.ts](packages/codacy/schema.test.ts)
- [packages/corsair/hub/managed-auth.ts](packages/corsair/hub/managed-auth.ts)
- [packages/dnsfilter/README.md](packages/dnsfilter/README.md)
- [packages/dnsfilter/api.test.ts](packages/dnsfilter/api.test.ts)
- [packages/dnsfilter/client.test.ts](packages/dnsfilter/client.test.ts)
- [packages/dnsfilter/client.ts](packages/dnsfilter/client.ts)
- [packages/dnsfilter/endpoints.test.ts](packages/dnsfilter/endpoints.test.ts)
- [packages/dnsfilter/endpoints/agent-local-users.ts](packages/dnsfilter/endpoints/agent-local-users.ts)
- [packages/dnsfilter/endpoints/applications.ts](packages/dnsfilter/endpoints/applications.ts)
- [packages/dnsfilter/endpoints/billings.ts](packages/dnsfilter/endpoints/billings.ts)
- [packages/dnsfilter/endpoints/csv-exports.ts](packages/dnsfilter/endpoints/csv-exports.ts)
- [packages/dnsfilter/endpoints/domains.ts](packages/dnsfilter/endpoints/domains.ts)
- [packages/dnsfilter/endpoints/index.ts](packages/dnsfilter/endpoints/index.ts)
- [packages/dnsfilter/endpoints/models.ts](packages/dnsfilter/endpoints/models.ts)
- [packages/dnsfilter/endpoints/networks.ts](packages/dnsfilter/endpoints/networks.ts)
- [packages/dnsfilter/endpoints/policies.ts](packages/dnsfilter/endpoints/policies.ts)
- [packages/dnsfilter/endpoints/scheduled-reports.ts](packages/dnsfilter/endpoints/scheduled-reports.ts)
- [packages/dnsfilter/endpoints/types.ts](packages/dnsfilter/endpoints/types.ts)
- [packages/dnsfilter/error-handler.test.ts](packages/dnsfilter/error-handler.test.ts)
- [packages/dnsfilter/error-handlers.ts](packages/dnsfilter/error-handlers.ts)
- [packages/dnsfilter/index.ts](packages/dnsfilter/index.ts)
- [packages/dnsfilter/persistence.ts](packages/dnsfilter/persistence.ts)
- [packages/dnsfilter/plugin-docs.yaml](packages/dnsfilter/plugin-docs.yaml)
- [packages/dnsfilter/redact.ts](packages/dnsfilter/redact.ts)
- [packages/dnsfilter/schema.test.ts](packages/dnsfilter/schema.test.ts)
- [packages/dnsfilter/schema/database.ts](packages/dnsfilter/schema/database.ts)
- [packages/github/api.test.ts](packages/github/api.test.ts)
- [packages/github/client.test.ts](packages/github/client.test.ts)
- [packages/github/client.ts](packages/github/client.ts)
- [packages/github/endpoints/comments.ts](packages/github/endpoints/comments.ts)
- [packages/github/endpoints/discussions.ts](packages/github/endpoints/discussions.ts)
- [packages/github/endpoints/events.ts](packages/github/endpoints/events.ts)
- [packages/github/endpoints/forks.ts](packages/github/endpoints/forks.ts)
- [packages/github/endpoints/index.ts](packages/github/endpoints/index.ts)
- [packages/github/endpoints/issues.ts](packages/github/endpoints/issues.ts)
- [packages/github/endpoints/pull-requests.ts](packages/github/endpoints/pull-requests.ts)
- [packages/github/endpoints/releases.ts](packages/github/endpoints/releases.ts)
- [packages/github/endpoints/repositories.ts](packages/github/endpoints/repositories.ts)
- [packages/github/endpoints/search.ts](packages/github/endpoints/search.ts)
- [packages/github/endpoints/types.ts](packages/github/endpoints/types.ts)
- [packages/github/endpoints/users.ts](packages/github/endpoints/users.ts)
- [packages/github/endpoints/workflows.ts](packages/github/endpoints/workflows.ts)
- [packages/github/index.ts](packages/github/index.ts)
- [packages/github/package.json](packages/github/package.json)
- [packages/github/persistence.test.ts](packages/github/persistence.test.ts)
- [packages/github/persistence.ts](packages/github/persistence.ts)
- [packages/github/schema/database.ts](packages/github/schema/database.ts)
- [packages/github/schema/index.ts](packages/github/schema/index.ts)
- [packages/github/utils.ts](packages/github/utils.ts)
- [packages/github/webhooks/comments.ts](packages/github/webhooks/comments.ts)
- [packages/github/webhooks/issues.ts](packages/github/webhooks/issues.ts)
- [packages/github/webhooks/pull-requests.ts](packages/github/webhooks/pull-requests.ts)
- [packages/gitlab/delete-cleanup.test.ts](packages/gitlab/delete-cleanup.test.ts)
- [packages/gitlab/endpoints/branches.ts](packages/gitlab/endpoints/branches.ts)
- [packages/gitlab/endpoints/commits.ts](packages/gitlab/endpoints/commits.ts)
- [packages/gitlab/endpoints/groups.ts](packages/gitlab/endpoints/groups.ts)
- [packages/gitlab/endpoints/index.ts](packages/gitlab/endpoints/index.ts)
- [packages/gitlab/endpoints/issues.ts](packages/gitlab/endpoints/issues.ts)
- [packages/gitlab/endpoints/labels.ts](packages/gitlab/endpoints/labels.ts)
- [packages/gitlab/endpoints/merge-requests.ts](packages/gitlab/endpoints/merge-requests.ts)
- [packages/gitlab/endpoints/milestones.ts](packages/gitlab/endpoints/milestones.ts)
- [packages/gitlab/endpoints/pipelines.ts](packages/gitlab/endpoints/pipelines.ts)
- [packages/gitlab/endpoints/projects.ts](packages/gitlab/endpoints/projects.ts)
- [packages/gitlab/endpoints/releases.ts](packages/gitlab/endpoints/releases.ts)
- [packages/gitlab/utils.ts](packages/gitlab/utils.ts)
- [packages/mem0/README.md](packages/mem0/README.md)
- [packages/mem0/client.ts](packages/mem0/client.ts)
- [packages/mem0/endpoints/call.ts](packages/mem0/endpoints/call.ts)
- [packages/mem0/endpoints/events.ts](packages/mem0/endpoints/events.ts)
- [packages/mem0/endpoints/index.ts](packages/mem0/endpoints/index.ts)
- [packages/mem0/endpoints/memories.ts](packages/mem0/endpoints/memories.ts)
- [packages/mem0/endpoints/types.ts](packages/mem0/endpoints/types.ts)
- [packages/mem0/endpoints/webhooks.ts](packages/mem0/endpoints/webhooks.ts)
- [packages/mem0/error-handlers.ts](packages/mem0/error-handlers.ts)
- [packages/mem0/index.ts](packages/mem0/index.ts)
- [packages/mem0/jest.config.cjs](packages/mem0/jest.config.cjs)
- [packages/mem0/package.json](packages/mem0/package.json)
- [packages/mem0/plugin-docs.yaml](packages/mem0/plugin-docs.yaml)
- [packages/qdrant/README.md](packages/qdrant/README.md)
- [packages/qdrant/client.test.ts](packages/qdrant/client.test.ts)
- [packages/qdrant/client.ts](packages/qdrant/client.ts)
- [packages/qdrant/endpoints.test.ts](packages/qdrant/endpoints.test.ts)
- [packages/qdrant/endpoints/index.ts](packages/qdrant/endpoints/index.ts)
- [packages/qdrant/endpoints/types.ts](packages/qdrant/endpoints/types.ts)
- [packages/qdrant/integration.test.ts](packages/qdrant/integration.test.ts)
- [packages/qdrant/plugin-docs.yaml](packages/qdrant/plugin-docs.yaml)
- [packages/qdrant/plugin.test.ts](packages/qdrant/plugin.test.ts)
- [packages/qdrant/test-harness.ts](packages/qdrant/test-harness.ts)
- [packages/reducto/endpoints/call.ts](packages/reducto/endpoints/call.ts)
- [packages/reducto/endpoints/jobs.ts](packages/reducto/endpoints/jobs.ts)
- [packages/reducto/endpoints/persist.test.ts](packages/reducto/endpoints/persist.test.ts)
- [packages/reducto/endpoints/persist.ts](packages/reducto/endpoints/persist.ts)
- [packages/reducto/endpoints/types.ts](packages/reducto/endpoints/types.ts)
- [packages/reducto/operations.test.ts](packages/reducto/operations.test.ts)
- [packages/reducto/package.json](packages/reducto/package.json)
- [packages/reducto/parse-response.test.ts](packages/reducto/parse-response.test.ts)
- [packages/reducto/schema/database.ts](packages/reducto/schema/database.ts)
- [packages/reducto/schema/index.ts](packages/reducto/schema/index.ts)
- [packages/render/README.md](packages/render/README.md)
- [packages/render/client.ts](packages/render/client.ts)
- [packages/render/endpoints.test.ts](packages/render/endpoints.test.ts)
- [packages/render/endpoints/build-sources.ts](packages/render/endpoints/build-sources.ts)
- [packages/render/endpoints/environments.ts](packages/render/endpoints/environments.ts)
- [packages/render/endpoints/index.ts](packages/render/endpoints/index.ts)
- [packages/render/endpoints/metrics.ts](packages/render/endpoints/metrics.ts)
- [packages/render/endpoints/observability.ts](packages/render/endpoints/observability.ts)
- [packages/render/endpoints/path.ts](packages/render/endpoints/path.ts)
- [packages/render/endpoints/platform.ts](packages/render/endpoints/platform.ts)
- [packages/render/endpoints/remaining-resources.ts](packages/render/endpoints/remaining-resources.ts)
- [packages/render/endpoints/resources.ts](packages/render/endpoints/resources.ts)
- [packages/render/endpoints/services.ts](packages/render/endpoints/services.ts)
- [packages/render/endpoints/types.ts](packages/render/endpoints/types.ts)
- [packages/render/environments.test.ts](packages/render/environments.test.ts)
- [packages/render/error-handlers.ts](packages/render/error-handlers.ts)
- [packages/render/index.ts](packages/render/index.ts)
- [packages/render/jest.config.cjs](packages/render/jest.config.cjs)
- [packages/render/live.api.test.ts](packages/render/live.api.test.ts)
- [packages/render/package.json](packages/render/package.json)
- [packages/render/plugin-docs.yaml](packages/render/plugin-docs.yaml)
- [packages/render/plugin.test.ts](packages/render/plugin.test.ts)
- [packages/render/routes.test.ts](packages/render/routes.test.ts)
- [packages/render/save.test.ts](packages/render/save.test.ts)
- [packages/render/schema.test.ts](packages/render/schema.test.ts)
- [packages/render/schema/database.ts](packages/render/schema/database.ts)
- [packages/render/wire.test.ts](packages/render/wire.test.ts)
- [packages/replicate/README.md](packages/replicate/README.md)
- [packages/replicate/api.test.ts](packages/replicate/api.test.ts)
- [packages/replicate/client.ts](packages/replicate/client.ts)
- [packages/replicate/endpoints.test.ts](packages/replicate/endpoints.test.ts)
- [packages/replicate/endpoints/index.ts](packages/replicate/endpoints/index.ts)
- [packages/replicate/endpoints/operations.ts](packages/replicate/endpoints/operations.ts)
- [packages/replicate/endpoints/types.ts](packages/replicate/endpoints/types.ts)
- [packages/replicate/error-handlers.ts](packages/replicate/error-handlers.ts)
- [packages/replicate/index.ts](packages/replicate/index.ts)
- [packages/replicate/jest.config.cjs](packages/replicate/jest.config.cjs)
- [packages/replicate/jobs.test.ts](packages/replicate/jobs.test.ts)
- [packages/replicate/package.json](packages/replicate/package.json)
- [packages/replicate/prediction-schema.test.ts](packages/replicate/prediction-schema.test.ts)
- [packages/snowflake/README.md](packages/snowflake/README.md)
- [packages/snowflake/client.test.ts](packages/snowflake/client.test.ts)
- [packages/snowflake/client.ts](packages/snowflake/client.ts)
- [packages/snowflake/endpoints.test.ts](packages/snowflake/endpoints.test.ts)
- [packages/snowflake/endpoints/statements.ts](packages/snowflake/endpoints/statements.ts)
- [packages/snowflake/endpoints/types.ts](packages/snowflake/endpoints/types.ts)
- [packages/snowflake/index.ts](packages/snowflake/index.ts)
- [packages/snowflake/package.json](packages/snowflake/package.json)
- [packages/snowflake/plugin-docs.yaml](packages/snowflake/plugin-docs.yaml)
- [packages/snowflake/plugin.test.ts](packages/snowflake/plugin.test.ts)
- [packages/turbotpipes/README.md](packages/turbotpipes/README.md)
- [packages/turbotpipes/client.ts](packages/turbotpipes/client.ts)
- [packages/turbotpipes/endpoints/actor.ts](packages/turbotpipes/endpoints/actor.ts)
- [packages/turbotpipes/endpoints/ai.ts](packages/turbotpipes/endpoints/ai.ts)
- [packages/turbotpipes/endpoints/auth.ts](packages/turbotpipes/endpoints/auth.ts)
- [packages/turbotpipes/endpoints/billing.ts](packages/turbotpipes/endpoints/billing.ts)
- [packages/turbotpipes/endpoints/connections.ts](packages/turbotpipes/endpoints/connections.ts)
- [packages/turbotpipes/endpoints/datatanks.ts](packages/turbotpipes/endpoints/datatanks.ts)
- [packages/turbotpipes/endpoints/identities.ts](packages/turbotpipes/endpoints/identities.ts)
- [packages/turbotpipes/endpoints/integrations.ts](packages/turbotpipes/endpoints/integrations.ts)
- [packages/turbotpipes/endpoints/mods.ts](packages/turbotpipes/endpoints/mods.ts)
- [packages/turbotpipes/endpoints/notifiers.ts](packages/turbotpipes/endpoints/notifiers.ts)
- [packages/turbotpipes/endpoints/orgs.ts](packages/turbotpipes/endpoints/orgs.ts)
- [packages/turbotpipes/endpoints/pipelines.ts](packages/turbotpipes/endpoints/pipelines.ts)
- [packages/turbotpipes/endpoints/query.ts](packages/turbotpipes/endpoints/query.ts)
- [packages/turbotpipes/endpoints/sync.ts](packages/turbotpipes/endpoints/sync.ts)
- [packages/turbotpipes/endpoints/tenants.ts](packages/turbotpipes/endpoints/tenants.ts)
- [packages/turbotpipes/endpoints/types.ts](packages/turbotpipes/endpoints/types.ts)
- [packages/turbotpipes/endpoints/users.ts](packages/turbotpipes/endpoints/users.ts)
- [packages/turbotpipes/endpoints/workspaces.ts](packages/turbotpipes/endpoints/workspaces.ts)
- [packages/turbotpipes/error-handlers.ts](packages/turbotpipes/error-handlers.ts)
- [packages/turbotpipes/index.ts](packages/turbotpipes/index.ts)
- [packages/turbotpipes/plugin-docs.yaml](packages/turbotpipes/plugin-docs.yaml)
- [packages/turbotpipes/tests/coverage.test.ts](packages/turbotpipes/tests/coverage.test.ts)
- [packages/turbotpipes/tests/endpoints.test.ts](packages/turbotpipes/tests/endpoints.test.ts)
- [packages/turbotpipes/tests/live.test.ts](packages/turbotpipes/tests/live.test.ts)
- [packages/turbotpipes/tests/validation.test.ts](packages/turbotpipes/tests/validation.test.ts)

</details>



This section documents the integration of developer tools, infrastructure providers, code quality checkers, security filters, vector stores, and AI memory systems into the Corsair ecosystem. These plugins (`github`, `gitlab`, `render`, `snowflake`, `qdrant`, `dnsfilter`, `codacy`, `turbotpipes`, `replicate`, `apify`, `agentql`, `reducto`, `browseruse`, `mem0`) provide a robust interface for agents and applications to manage infrastructure resources, analyze codebases, execute queries, and persist structured state.

## Infrastructure Management: Render Plugin

The Render plugin provides comprehensive management of services, deploys, databases, cron jobs, and environment configuration through the Render REST API [packages/render/client.ts:34-34]().

### Architecture and Data Flow

The plugin uses `makeRenderRequest` as its transport layer, handling JSON request bodies and query parameters, and wrapping API errors into custom `RenderAPIError` exceptions [packages/render/client.ts:8-118]().

#### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language operations map to code entities and persistence layers within the Render plugin.

**Render Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'List all web services'"]
        NL2["'Trigger a new deployment'"]
        NL3["'Scale service instances'"]
    end

    subgraph "Code Entity Space (packages/render)"
        E1["listServices"]
        E2["triggerDeploy"]
        E3["scaleService"]
        C1["makeRenderRequest()"]
    end

    subgraph "Database Space (corsair_entities)"
        D1[("services")]
        D2[("deploys")]
    end

    NL1 --> E1
    NL2 --> E2
    NL3 --> E3

    E1 --> C1
    E2 --> C1
    E3 --> C1

    E1 --> D1
    E2 --> D2
```
Sources: [packages/render/endpoints/services.ts:29-105](), [packages/render/client.ts:56-118]()

### Request Transport & Error Handling

The `makeRenderRequest` helper configures bearer token authorization against `https://api.render.com` and handles rate limiting via `RATE_LIMIT_CONFIG` [packages/render/client.ts:34-54](). When an `ApiError` is thrown, it extracts message details from the response body and raises a structured `RenderAPIError` [packages/render/client.ts:106-117]().

```typescript
export async function makeRenderRequest<T>(
	endpoint: string,
	apiKey: string,
	options: { ... }
): Promise<T>
```
Sources: [packages/render/client.ts:56-118]()

---

## Code Quality & Security: Codacy & DNSFilter

Plugins like Codacy and DNSFilter bridge infrastructure security, domain filtering, and static analysis.

### Codacy Handlers & Persistence

The Codacy plugin exposes endpoints for account management, organizations, repositories, tools, and code patterns [packages/codacy/endpoints/handlers.test.ts:75-230](). Handlers such as `Endpoints.accountGet` and `Endpoints.organizationList` fetch provider resources and persist them via database upserts (`upsertByEntityId`) [packages/codacy/endpoints/handlers.test.ts:89-121]().

Sources: [packages/codacy/endpoints/handlers.test.ts:75-230]()

### DNSFilter Endpoint Surface

DNSFilter manages networks, IP addresses, unblock requests, and scheduled reports across hundreds of operations [packages/dnsfilter/endpoints.test.ts:113-127](). Endpoints validate input payloads using Zod schemas before hitting the request transport [packages/dnsfilter/endpoints.test.ts:137-163]().

```typescript
export const Networks = {
    networksGet: async (ctx: DnsfilterContext, input: unknown) => ...
}
```
Sources: [packages/dnsfilter/endpoints.test.ts:3-13](), [packages/dnsfilter/endpoints.test.ts:179-187]()

Sources: [packages/dnsfilter/endpoints.test.ts:113-210](), [packages/codacy/endpoints/handlers.test.ts:75-230]()

---

## AI Memory & Context: Mem0 Plugin

The Mem0 plugin provides persistent episodic and semantic memory layers for AI agents, supporting entities like `user_id`, `agent_id`, `app_id`, and `run_id` [packages/mem0/endpoints/types.ts:21-41]().

### Schemas & Scoping Validation

Input validation ensures that queries and memory additions are properly scoped to at least one entity identifier (`user_id`, `agent_id`, `app_id`, or `run_id`) [packages/mem0/endpoints/types.ts:36-41](). The `FiltersSchema` supports complex nested Boolean logic (`AND`, `OR`, `NOT`) alongside operators like `gte`, `lte`, and `icontains` [packages/mem0/endpoints/types.ts:36-41]().

#### Natural Language to Code Entity Mapping

The following diagram demonstrates how natural language memory prompts map to Mem0 validation schemas and storage execution.

**Mem0 Memory Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Remember that user likes dark mode'"]
        NL2["'Search memory for user preferences'"]
    end

    subgraph "Code Entity Space (packages/mem0)"
        E1["memories.add"]
        E2["memories.search"]
        S1["MemoriesAddInputSchema"]
        S2["MemoriesSearchInputSchema"]
    end

    subgraph "Database Space (corsair_entities)"
        D1[("memories")]
    end

    NL1 --> E1
    NL2 --> E2

    E1 --> S1
    E2 --> S2

    E1 --> D1
    E2 --> D1
```
Sources: [packages/mem0/endpoints/types.ts:47-188]()

Sources: [packages/mem0/endpoints/types.ts:1-188]()

---

## Persistence & Error Handling Summary

Developer and infrastructure plugins consistently implement structured error handling and database synchronization:

| Plugin | Error Class / Handler | Persistence Mechanism |
| :--- | :--- | :--- |
| **Render** | `RenderAPIError` [packages/render/client.ts:8-20]() | `corsair_entities` (services, deploys) [packages/render/endpoints/services.ts:39-40]() |
| **Codacy** | `makeCodacyRequest` error mapping [packages/codacy/endpoints/handlers.test.ts:10-15]() | `upsertByEntityId` for orgs & repositories [packages/codacy/endpoints/handlers.test.ts:93-96]() |
| **DNSFilter** | Zod input validation [packages/dnsfilter/endpoints.test.ts:137-152]() | Network & policy persistence [packages/dnsfilter/endpoints.test.ts:204-208]() |
| **Mem0** | Scoping & Filter validation [packages/mem0/endpoints/types.ts:38-41]() | Memory event tracking |

Sources: [packages/render/client.ts:8-20](), [packages/render/endpoints/services.ts:39-40](), [packages/codacy/endpoints/handlers.test.ts:93-96](), [packages/dnsfilter/endpoints.test.ts:137-208](), [packages/mem0/endpoints/types.ts:38-41]()

---

# Page: Business, Commerce & Marketing Plugins

# Business, Commerce & Marketing Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/emailoctopus/api.mdx](docs/plugins/emailoctopus/api.mdx)
- [docs/plugins/emailoctopus/database.mdx](docs/plugins/emailoctopus/database.mdx)
- [docs/plugins/emailoctopus/overview.mdx](docs/plugins/emailoctopus/overview.mdx)
- [docs/plugins/enigma/api.mdx](docs/plugins/enigma/api.mdx)
- [docs/plugins/enigma/database.mdx](docs/plugins/enigma/database.mdx)
- [docs/plugins/enigma/overview.mdx](docs/plugins/enigma/overview.mdx)
- [docs/plugins/esignatures/api.mdx](docs/plugins/esignatures/api.mdx)
- [docs/plugins/esignatures/database.mdx](docs/plugins/esignatures/database.mdx)
- [docs/plugins/esignatures/overview.mdx](docs/plugins/esignatures/overview.mdx)
- [docs/plugins/finerworks/api.mdx](docs/plugins/finerworks/api.mdx)
- [docs/plugins/finerworks/database.mdx](docs/plugins/finerworks/database.mdx)
- [docs/plugins/finerworks/overview.mdx](docs/plugins/finerworks/overview.mdx)
- [docs/plugins/gumroad/api.mdx](docs/plugins/gumroad/api.mdx)
- [docs/plugins/gumroad/database.mdx](docs/plugins/gumroad/database.mdx)
- [docs/plugins/gumroad/overview.mdx](docs/plugins/gumroad/overview.mdx)
- [docs/plugins/lever/api.mdx](docs/plugins/lever/api.mdx)
- [docs/plugins/lever/database.mdx](docs/plugins/lever/database.mdx)
- [docs/plugins/lever/overview.mdx](docs/plugins/lever/overview.mdx)
- [docs/plugins/quaderno/api.mdx](docs/plugins/quaderno/api.mdx)
- [docs/plugins/quaderno/database.mdx](docs/plugins/quaderno/database.mdx)
- [docs/plugins/quaderno/overview.mdx](docs/plugins/quaderno/overview.mdx)
- [docs/plugins/reddit/api.mdx](docs/plugins/reddit/api.mdx)
- [docs/plugins/retellai/api.mdx](docs/plugins/retellai/api.mdx)
- [docs/plugins/retellai/database.mdx](docs/plugins/retellai/database.mdx)
- [docs/plugins/retellai/overview.mdx](docs/plugins/retellai/overview.mdx)
- [docs/plugins/spotify/get-credentials.mdx](docs/plugins/spotify/get-credentials.mdx)
- [packages/bonsai/client.ts](packages/bonsai/client.ts)
- [packages/bonsai/endpoints.test.ts](packages/bonsai/endpoints.test.ts)
- [packages/bonsai/endpoints/clusters.ts](packages/bonsai/endpoints/clusters.ts)
- [packages/bonsai/endpoints/index.ts](packages/bonsai/endpoints/index.ts)
- [packages/bonsai/endpoints/spaces.ts](packages/bonsai/endpoints/spaces.ts)
- [packages/bonsai/endpoints/types.ts](packages/bonsai/endpoints/types.ts)
- [packages/bonsai/error-handlers.test.ts](packages/bonsai/error-handlers.test.ts)
- [packages/bonsai/error-handlers.ts](packages/bonsai/error-handlers.ts)
- [packages/bonsai/index.ts](packages/bonsai/index.ts)
- [packages/bonsai/jest.config.cjs](packages/bonsai/jest.config.cjs)
- [packages/bonsai/package.json](packages/bonsai/package.json)
- [packages/bonsai/plugin.test.ts](packages/bonsai/plugin.test.ts)
- [packages/chaser/README.md](packages/chaser/README.md)
- [packages/chaser/client.ts](packages/chaser/client.ts)
- [packages/chaser/endpoints/chaser.ts](packages/chaser/endpoints/chaser.ts)
- [packages/chaser/endpoints/endpoints.test.ts](packages/chaser/endpoints/endpoints.test.ts)
- [packages/chaser/endpoints/index.ts](packages/chaser/endpoints/index.ts)
- [packages/chaser/endpoints/types.ts](packages/chaser/endpoints/types.ts)
- [packages/chaser/error-handlers.ts](packages/chaser/error-handlers.ts)
- [packages/chaser/index.ts](packages/chaser/index.ts)
- [packages/chaser/jest.config.cjs](packages/chaser/jest.config.cjs)
- [packages/chaser/package.json](packages/chaser/package.json)
- [packages/chaser/plugin.test.ts](packages/chaser/plugin.test.ts)
- [packages/chaser/schema.test.ts](packages/chaser/schema.test.ts)
- [packages/emailoctopus/README.md](packages/emailoctopus/README.md)
- [packages/emailoctopus/client.test.ts](packages/emailoctopus/client.test.ts)
- [packages/emailoctopus/client.ts](packages/emailoctopus/client.ts)
- [packages/emailoctopus/endpoints.test.ts](packages/emailoctopus/endpoints.test.ts)
- [packages/emailoctopus/endpoints/automations.ts](packages/emailoctopus/endpoints/automations.ts)
- [packages/emailoctopus/endpoints/call.ts](packages/emailoctopus/endpoints/call.ts)
- [packages/emailoctopus/endpoints/campaigns.ts](packages/emailoctopus/endpoints/campaigns.ts)
- [packages/emailoctopus/endpoints/contacts.ts](packages/emailoctopus/endpoints/contacts.ts)
- [packages/emailoctopus/endpoints/fields.ts](packages/emailoctopus/endpoints/fields.ts)
- [packages/emailoctopus/endpoints/index.ts](packages/emailoctopus/endpoints/index.ts)
- [packages/emailoctopus/endpoints/lists.ts](packages/emailoctopus/endpoints/lists.ts)
- [packages/emailoctopus/endpoints/tags.ts](packages/emailoctopus/endpoints/tags.ts)
- [packages/emailoctopus/endpoints/types.ts](packages/emailoctopus/endpoints/types.ts)
- [packages/emailoctopus/index.ts](packages/emailoctopus/index.ts)
- [packages/emailoctopus/plugin-docs.yaml](packages/emailoctopus/plugin-docs.yaml)
- [packages/emailoctopus/retry.test.ts](packages/emailoctopus/retry.test.ts)
- [packages/enigma/README.md](packages/enigma/README.md)
- [packages/enigma/client.test.ts](packages/enigma/client.test.ts)
- [packages/enigma/client.ts](packages/enigma/client.ts)
- [packages/enigma/endpoints.test.ts](packages/enigma/endpoints.test.ts)
- [packages/enigma/endpoints/brands.ts](packages/enigma/endpoints/brands.ts)
- [packages/enigma/endpoints/call.ts](packages/enigma/endpoints/call.ts)
- [packages/enigma/endpoints/index.ts](packages/enigma/endpoints/index.ts)
- [packages/enigma/endpoints/legal-entities.ts](packages/enigma/endpoints/legal-entities.ts)
- [packages/enigma/endpoints/locations.ts](packages/enigma/endpoints/locations.ts)
- [packages/enigma/endpoints/types.ts](packages/enigma/endpoints/types.ts)
- [packages/enigma/error-handlers.test.ts](packages/enigma/error-handlers.test.ts)
- [packages/enigma/index.ts](packages/enigma/index.ts)
- [packages/enigma/integration.test.ts](packages/enigma/integration.test.ts)
- [packages/enigma/plugin-docs.yaml](packages/enigma/plugin-docs.yaml)
- [packages/enigma/plugin.test.ts](packages/enigma/plugin.test.ts)
- [packages/enigma/retry.test.ts](packages/enigma/retry.test.ts)
- [packages/enigma/test-fixtures.ts](packages/enigma/test-fixtures.ts)
- [packages/esignatures/README.md](packages/esignatures/README.md)
- [packages/esignatures/client.test.ts](packages/esignatures/client.test.ts)
- [packages/esignatures/client.ts](packages/esignatures/client.ts)
- [packages/esignatures/endpoints.test.ts](packages/esignatures/endpoints.test.ts)
- [packages/esignatures/endpoints/call.ts](packages/esignatures/endpoints/call.ts)
- [packages/esignatures/endpoints/contracts.ts](packages/esignatures/endpoints/contracts.ts)
- [packages/esignatures/endpoints/index.ts](packages/esignatures/endpoints/index.ts)
- [packages/esignatures/endpoints/templates.ts](packages/esignatures/endpoints/templates.ts)
- [packages/esignatures/endpoints/types.ts](packages/esignatures/endpoints/types.ts)
- [packages/esignatures/error-handlers.test.ts](packages/esignatures/error-handlers.test.ts)
- [packages/esignatures/error-handlers.ts](packages/esignatures/error-handlers.ts)
- [packages/esignatures/index.ts](packages/esignatures/index.ts)
- [packages/esignatures/integration.test.ts](packages/esignatures/integration.test.ts)
- [packages/esignatures/jest.config.cjs](packages/esignatures/jest.config.cjs)
- [packages/esignatures/package.json](packages/esignatures/package.json)
- [packages/esignatures/plugin-docs.yaml](packages/esignatures/plugin-docs.yaml)
- [packages/esignatures/plugin.test.ts](packages/esignatures/plugin.test.ts)
- [packages/esignatures/retry.test.ts](packages/esignatures/retry.test.ts)
- [packages/esignatures/schema.test.ts](packages/esignatures/schema.test.ts)
- [packages/esignatures/schema/index.ts](packages/esignatures/schema/index.ts)
- [packages/esignatures/test-fixtures.ts](packages/esignatures/test-fixtures.ts)
- [packages/esignatures/tsconfig.json](packages/esignatures/tsconfig.json)
- [packages/esignatures/tsup.config.ts](packages/esignatures/tsup.config.ts)
- [packages/finerworks/README.md](packages/finerworks/README.md)
- [packages/finerworks/client.test.ts](packages/finerworks/client.test.ts)
- [packages/finerworks/client.ts](packages/finerworks/client.ts)
- [packages/finerworks/endpoints.test.ts](packages/finerworks/endpoints.test.ts)
- [packages/finerworks/endpoints/account.ts](packages/finerworks/endpoints/account.ts)
- [packages/finerworks/endpoints/images.ts](packages/finerworks/endpoints/images.ts)
- [packages/finerworks/endpoints/index.ts](packages/finerworks/endpoints/index.ts)
- [packages/finerworks/endpoints/inventory.ts](packages/finerworks/endpoints/inventory.ts)
- [packages/finerworks/endpoints/orders.ts](packages/finerworks/endpoints/orders.ts)
- [packages/finerworks/endpoints/products.ts](packages/finerworks/endpoints/products.ts)
- [packages/finerworks/endpoints/save.ts](packages/finerworks/endpoints/save.ts)
- [packages/finerworks/endpoints/types.ts](packages/finerworks/endpoints/types.ts)
- [packages/finerworks/error-handlers.ts](packages/finerworks/error-handlers.ts)
- [packages/finerworks/index.ts](packages/finerworks/index.ts)
- [packages/finerworks/jest.config.cjs](packages/finerworks/jest.config.cjs)
- [packages/finerworks/package.json](packages/finerworks/package.json)
- [packages/finerworks/plugin-docs.yaml](packages/finerworks/plugin-docs.yaml)
- [packages/finerworks/save.test.ts](packages/finerworks/save.test.ts)
- [packages/finerworks/schema.test.ts](packages/finerworks/schema.test.ts)
- [packages/finerworks/schema/database.ts](packages/finerworks/schema/database.ts)
- [packages/finerworks/schema/index.ts](packages/finerworks/schema/index.ts)
- [packages/gumroad/README.md](packages/gumroad/README.md)
- [packages/gumroad/api.test.ts](packages/gumroad/api.test.ts)
- [packages/gumroad/client.test.ts](packages/gumroad/client.test.ts)
- [packages/gumroad/client.ts](packages/gumroad/client.ts)
- [packages/gumroad/endpoints.test.ts](packages/gumroad/endpoints.test.ts)
- [packages/gumroad/endpoints/call.ts](packages/gumroad/endpoints/call.ts)
- [packages/gumroad/endpoints/index.ts](packages/gumroad/endpoints/index.ts)
- [packages/gumroad/endpoints/licenses.ts](packages/gumroad/endpoints/licenses.ts)
- [packages/gumroad/endpoints/products.ts](packages/gumroad/endpoints/products.ts)
- [packages/gumroad/endpoints/public.ts](packages/gumroad/endpoints/public.ts)
- [packages/gumroad/endpoints/sales.ts](packages/gumroad/endpoints/sales.ts)
- [packages/gumroad/endpoints/subscribers.ts](packages/gumroad/endpoints/subscribers.ts)
- [packages/gumroad/endpoints/types.ts](packages/gumroad/endpoints/types.ts)
- [packages/gumroad/error-handlers.test.ts](packages/gumroad/error-handlers.test.ts)
- [packages/gumroad/error-handlers.ts](packages/gumroad/error-handlers.ts)
- [packages/gumroad/index.ts](packages/gumroad/index.ts)
- [packages/gumroad/integration.test.ts](packages/gumroad/integration.test.ts)
- [packages/gumroad/jest.config.cjs](packages/gumroad/jest.config.cjs)
- [packages/gumroad/package.json](packages/gumroad/package.json)
- [packages/gumroad/plugin-docs.yaml](packages/gumroad/plugin-docs.yaml)
- [packages/gumroad/plugin.test.ts](packages/gumroad/plugin.test.ts)
- [packages/gumroad/schema.test.ts](packages/gumroad/schema.test.ts)
- [packages/gumroad/schema/index.ts](packages/gumroad/schema/index.ts)
- [packages/gumroad/test-fixtures.ts](packages/gumroad/test-fixtures.ts)
- [packages/gumroad/tsconfig.json](packages/gumroad/tsconfig.json)
- [packages/gumroad/tsup.config.ts](packages/gumroad/tsup.config.ts)
- [packages/htmltoimage/client.ts](packages/htmltoimage/client.ts)
- [packages/htmltoimage/endpoints.test.ts](packages/htmltoimage/endpoints.test.ts)
- [packages/htmltoimage/endpoints/check-usage.ts](packages/htmltoimage/endpoints/check-usage.ts)
- [packages/htmltoimage/endpoints/convert-to-image.ts](packages/htmltoimage/endpoints/convert-to-image.ts)
- [packages/htmltoimage/endpoints/get-image.ts](packages/htmltoimage/endpoints/get-image.ts)
- [packages/htmltoimage/endpoints/index.ts](packages/htmltoimage/endpoints/index.ts)
- [packages/htmltoimage/endpoints/types.ts](packages/htmltoimage/endpoints/types.ts)
- [packages/htmltoimage/error-handlers.ts](packages/htmltoimage/error-handlers.ts)
- [packages/htmltoimage/index.ts](packages/htmltoimage/index.ts)
- [packages/htmltoimage/jest.config.cjs](packages/htmltoimage/jest.config.cjs)
- [packages/htmltoimage/schema.test.ts](packages/htmltoimage/schema.test.ts)
- [packages/htmltoimage/schema/database.ts](packages/htmltoimage/schema/database.ts)
- [packages/htmltoimage/schema/index.ts](packages/htmltoimage/schema/index.ts)
- [packages/instagram/api.test.ts](packages/instagram/api.test.ts)
- [packages/instagram/client.test.ts](packages/instagram/client.test.ts)
- [packages/instagram/client.ts](packages/instagram/client.ts)
- [packages/instagram/endpoints/comments.ts](packages/instagram/endpoints/comments.ts)
- [packages/instagram/endpoints/conversations.ts](packages/instagram/endpoints/conversations.ts)
- [packages/instagram/endpoints/index.ts](packages/instagram/endpoints/index.ts)
- [packages/instagram/endpoints/media.ts](packages/instagram/endpoints/media.ts)
- [packages/instagram/endpoints/messages.ts](packages/instagram/endpoints/messages.ts)
- [packages/instagram/endpoints/messenger-profile.ts](packages/instagram/endpoints/messenger-profile.ts)
- [packages/instagram/endpoints/profile.ts](packages/instagram/endpoints/profile.ts)
- [packages/instagram/endpoints/types.ts](packages/instagram/endpoints/types.ts)
- [packages/instagram/index.ts](packages/instagram/index.ts)
- [packages/instagram/integration.test.ts](packages/instagram/integration.test.ts)
- [packages/lever/README.md](packages/lever/README.md)
- [packages/lever/auth.test.ts](packages/lever/auth.test.ts)
- [packages/lever/client.test.ts](packages/lever/client.test.ts)
- [packages/lever/client.ts](packages/lever/client.ts)
- [packages/lever/endpoints.test.ts](packages/lever/endpoints.test.ts)
- [packages/lever/endpoints/applications.ts](packages/lever/endpoints/applications.ts)
- [packages/lever/endpoints/archive-reasons.ts](packages/lever/endpoints/archive-reasons.ts)
- [packages/lever/endpoints/feedback-templates.ts](packages/lever/endpoints/feedback-templates.ts)
- [packages/lever/endpoints/feedback.ts](packages/lever/endpoints/feedback.ts)
- [packages/lever/endpoints/files.ts](packages/lever/endpoints/files.ts)
- [packages/lever/endpoints/form-templates.ts](packages/lever/endpoints/form-templates.ts)
- [packages/lever/endpoints/index.ts](packages/lever/endpoints/index.ts)
- [packages/lever/endpoints/interviews.ts](packages/lever/endpoints/interviews.ts)
- [packages/lever/endpoints/notes.ts](packages/lever/endpoints/notes.ts)
- [packages/lever/endpoints/offers.ts](packages/lever/endpoints/offers.ts)
- [packages/lever/endpoints/opportunities.ts](packages/lever/endpoints/opportunities.ts)
- [packages/lever/endpoints/panels.ts](packages/lever/endpoints/panels.ts)
- [packages/lever/endpoints/path.ts](packages/lever/endpoints/path.ts)
- [packages/lever/endpoints/postings.ts](packages/lever/endpoints/postings.ts)
- [packages/lever/endpoints/profile-forms.ts](packages/lever/endpoints/profile-forms.ts)
- [packages/lever/endpoints/reference.ts](packages/lever/endpoints/reference.ts)
- [packages/lever/endpoints/requisition-fields.ts](packages/lever/endpoints/requisition-fields.ts)
- [packages/lever/endpoints/responses.ts](packages/lever/endpoints/responses.ts)
- [packages/lever/endpoints/resumes.ts](packages/lever/endpoints/resumes.ts)
- [packages/lever/endpoints/types.ts](packages/lever/endpoints/types.ts)
- [packages/lever/endpoints/webhooks.ts](packages/lever/endpoints/webhooks.ts)
- [packages/lever/index.ts](packages/lever/index.ts)
- [packages/lever/package.json](packages/lever/package.json)
- [packages/lever/plugin-docs.yaml](packages/lever/plugin-docs.yaml)
- [packages/lever/schema.test.ts](packages/lever/schema.test.ts)
- [packages/lever/schema/database.ts](packages/lever/schema/database.ts)
- [packages/lever/tsconfig.json](packages/lever/tsconfig.json)
- [packages/quaderno/README.md](packages/quaderno/README.md)
- [packages/quaderno/api.test.ts](packages/quaderno/api.test.ts)
- [packages/quaderno/client.test.ts](packages/quaderno/client.test.ts)
- [packages/quaderno/client.ts](packages/quaderno/client.ts)
- [packages/quaderno/endpoints.test.ts](packages/quaderno/endpoints.test.ts)
- [packages/quaderno/endpoints/billing.ts](packages/quaderno/endpoints/billing.ts)
- [packages/quaderno/endpoints/types.ts](packages/quaderno/endpoints/types.ts)
- [packages/razorpay/api.test.ts](packages/razorpay/api.test.ts)
- [packages/razorpay/client.ts](packages/razorpay/client.ts)
- [packages/razorpay/endpoints/customers.ts](packages/razorpay/endpoints/customers.ts)
- [packages/razorpay/endpoints/index.ts](packages/razorpay/endpoints/index.ts)
- [packages/razorpay/endpoints/orders.ts](packages/razorpay/endpoints/orders.ts)
- [packages/razorpay/endpoints/payments.ts](packages/razorpay/endpoints/payments.ts)
- [packages/razorpay/endpoints/payouts.ts](packages/razorpay/endpoints/payouts.ts)
- [packages/razorpay/endpoints/refunds.ts](packages/razorpay/endpoints/refunds.ts)
- [packages/razorpay/endpoints/types.ts](packages/razorpay/endpoints/types.ts)
- [packages/razorpay/index.ts](packages/razorpay/index.ts)
- [packages/razorpay/jest.config.cjs](packages/razorpay/jest.config.cjs)
- [packages/razorpay/package.json](packages/razorpay/package.json)
- [packages/razorpay/schema/database.ts](packages/razorpay/schema/database.ts)
- [packages/razorpay/schema/index.ts](packages/razorpay/schema/index.ts)
- [packages/razorpay/tsconfig.json](packages/razorpay/tsconfig.json)
- [packages/reddit/client.ts](packages/reddit/client.ts)
- [packages/reddit/endpoints/feeds.ts](packages/reddit/endpoints/feeds.ts)
- [packages/reddit/endpoints/index.ts](packages/reddit/endpoints/index.ts)
- [packages/reddit/endpoints/posts.ts](packages/reddit/endpoints/posts.ts)
- [packages/reddit/endpoints/search.ts](packages/reddit/endpoints/search.ts)
- [packages/reddit/endpoints/subreddits.ts](packages/reddit/endpoints/subreddits.ts)
- [packages/reddit/endpoints/types.ts](packages/reddit/endpoints/types.ts)
- [packages/reddit/endpoints/users.ts](packages/reddit/endpoints/users.ts)
- [packages/reddit/endpoints/utils.ts](packages/reddit/endpoints/utils.ts)
- [packages/reddit/jest.config.cjs](packages/reddit/jest.config.cjs)
- [packages/reddit/tests/get-comments.test.ts](packages/reddit/tests/get-comments.test.ts)
- [packages/retellai/README.md](packages/retellai/README.md)
- [packages/retellai/client.ts](packages/retellai/client.ts)
- [packages/retellai/endpoints/calls.ts](packages/retellai/endpoints/calls.ts)
- [packages/retellai/endpoints/chats.ts](packages/retellai/endpoints/chats.ts)
- [packages/retellai/endpoints/index.ts](packages/retellai/endpoints/index.ts)
- [packages/retellai/endpoints/persist.ts](packages/retellai/endpoints/persist.ts)
- [packages/retellai/endpoints/shared.ts](packages/retellai/endpoints/shared.ts)
- [packages/retellai/endpoints/types.ts](packages/retellai/endpoints/types.ts)
- [packages/retellai/error-handlers.ts](packages/retellai/error-handlers.ts)
- [packages/retellai/index.ts](packages/retellai/index.ts)
- [packages/retellai/jest.config.cjs](packages/retellai/jest.config.cjs)
- [packages/retellai/package.json](packages/retellai/package.json)
- [packages/retellai/plugin-docs.yaml](packages/retellai/plugin-docs.yaml)
- [packages/retellai/plugin.test.ts](packages/retellai/plugin.test.ts)
- [packages/retellai/schema/database.ts](packages/retellai/schema/database.ts)
- [packages/servicenow/index.ts](packages/servicenow/index.ts)
- [packages/servicenow/plugin.test.ts](packages/servicenow/plugin.test.ts)
- [packages/spotify/README.md](packages/spotify/README.md)
- [packages/spotify/index.ts](packages/spotify/index.ts)
- [packages/spotify/webhooks/index.ts](packages/spotify/webhooks/index.ts)
- [packages/spotify/webhooks/types.test.ts](packages/spotify/webhooks/types.test.ts)
- [packages/spotify/webhooks/types.ts](packages/spotify/webhooks/types.ts)
- [packages/stripe/tsconfig.json](packages/stripe/tsconfig.json)
- [packages/ticketmaster/client.test.ts](packages/ticketmaster/client.test.ts)
- [packages/ticketmaster/client.ts](packages/ticketmaster/client.ts)
- [packages/ticketmaster/endpoints.test.ts](packages/ticketmaster/endpoints.test.ts)
- [packages/ticketmaster/endpoints/attractions.ts](packages/ticketmaster/endpoints/attractions.ts)
- [packages/ticketmaster/endpoints/call.ts](packages/ticketmaster/endpoints/call.ts)
- [packages/ticketmaster/endpoints/classifications.ts](packages/ticketmaster/endpoints/classifications.ts)
- [packages/ticketmaster/endpoints/events.ts](packages/ticketmaster/endpoints/events.ts)
- [packages/ticketmaster/endpoints/helpers.ts](packages/ticketmaster/endpoints/helpers.ts)
- [packages/ticketmaster/endpoints/index.ts](packages/ticketmaster/endpoints/index.ts)
- [packages/ticketmaster/endpoints/suggest.ts](packages/ticketmaster/endpoints/suggest.ts)
- [packages/ticketmaster/endpoints/types.ts](packages/ticketmaster/endpoints/types.ts)
- [packages/ticketmaster/endpoints/venues.ts](packages/ticketmaster/endpoints/venues.ts)
- [packages/ticketmaster/error-handlers.test.ts](packages/ticketmaster/error-handlers.test.ts)
- [packages/ticketmaster/error-handlers.ts](packages/ticketmaster/error-handlers.ts)
- [packages/ticketmaster/index.ts](packages/ticketmaster/index.ts)
- [packages/ticketmaster/integration.test.ts](packages/ticketmaster/integration.test.ts)
- [packages/ticketmaster/jest.config.cjs](packages/ticketmaster/jest.config.cjs)
- [packages/ticketmaster/package.json](packages/ticketmaster/package.json)
- [packages/ticketmaster/plugin.test.ts](packages/ticketmaster/plugin.test.ts)
- [packages/ticketmaster/retry.test.ts](packages/ticketmaster/retry.test.ts)
- [packages/ticketmaster/schema.test.ts](packages/ticketmaster/schema.test.ts)
- [packages/ticketmaster/schema/index.ts](packages/ticketmaster/schema/index.ts)
- [packages/ticketmaster/test-fixtures.ts](packages/ticketmaster/test-fixtures.ts)
- [packages/ticketmaster/tsconfig.json](packages/ticketmaster/tsconfig.json)
- [packages/ticketmaster/tsup.config.ts](packages/ticketmaster/tsup.config.ts)
- [packages/tldv/index.ts](packages/tldv/index.ts)
- [packages/tldv/plugin.test.ts](packages/tldv/plugin.test.ts)
- [packages/vestaboard/api.test.ts](packages/vestaboard/api.test.ts)
- [packages/vestaboard/client.ts](packages/vestaboard/client.ts)
- [packages/vestaboard/endpoints/index.ts](packages/vestaboard/endpoints/index.ts)
- [packages/vestaboard/endpoints/subscriptions.ts](packages/vestaboard/endpoints/subscriptions.ts)
- [packages/vestaboard/endpoints/types.ts](packages/vestaboard/endpoints/types.ts)
- [packages/vestaboard/error-handlers.ts](packages/vestaboard/error-handlers.ts)
- [packages/vestaboard/index.ts](packages/vestaboard/index.ts)
- [packages/vestaboard/integration.test.ts](packages/vestaboard/integration.test.ts)
- [packages/vestaboard/jest.config.cjs](packages/vestaboard/jest.config.cjs)
- [packages/vestaboard/package.json](packages/vestaboard/package.json)
- [packages/vestaboard/plugin.test.ts](packages/vestaboard/plugin.test.ts)
- [packages/wakatime/client.test.ts](packages/wakatime/client.test.ts)
- [packages/wakatime/client.ts](packages/wakatime/client.ts)
- [packages/wakatime/endpoints/index.ts](packages/wakatime/endpoints/index.ts)
- [packages/wakatime/endpoints/types.ts](packages/wakatime/endpoints/types.ts)
- [packages/wakatime/endpoints/users.test.ts](packages/wakatime/endpoints/users.test.ts)
- [packages/wakatime/endpoints/users.ts](packages/wakatime/endpoints/users.ts)
- [packages/wakatime/error-handlers.test.ts](packages/wakatime/error-handlers.test.ts)
- [packages/wakatime/error-handlers.ts](packages/wakatime/error-handlers.ts)
- [packages/wakatime/index.ts](packages/wakatime/index.ts)
- [packages/wakatime/jest.config.cjs](packages/wakatime/jest.config.cjs)
- [packages/wakatime/key-builder.test.ts](packages/wakatime/key-builder.test.ts)
- [packages/workable/binding.test.ts](packages/workable/binding.test.ts)
- [packages/workable/client.test.ts](packages/workable/client.test.ts)
- [packages/workable/client.ts](packages/workable/client.ts)
- [packages/workable/endpoints.test.ts](packages/workable/endpoints.test.ts)
- [packages/workable/endpoints/accounts.ts](packages/workable/endpoints/accounts.ts)
- [packages/workable/endpoints/candidates.ts](packages/workable/endpoints/candidates.ts)
- [packages/workable/endpoints/departments.ts](packages/workable/endpoints/departments.ts)
- [packages/workable/endpoints/employees.ts](packages/workable/endpoints/employees.ts)
- [packages/workable/endpoints/jobs.ts](packages/workable/endpoints/jobs.ts)
- [packages/workable/endpoints/members.ts](packages/workable/endpoints/members.ts)
- [packages/workable/endpoints/persist.ts](packages/workable/endpoints/persist.ts)
- [packages/workable/endpoints/public-jobs.ts](packages/workable/endpoints/public-jobs.ts)
- [packages/workable/endpoints/reference.ts](packages/workable/endpoints/reference.ts)
- [packages/workable/endpoints/shared.ts](packages/workable/endpoints/shared.ts)
- [packages/workable/endpoints/subscriptions.ts](packages/workable/endpoints/subscriptions.ts)
- [packages/workable/endpoints/types.ts](packages/workable/endpoints/types.ts)
- [packages/workable/error-handler.test.ts](packages/workable/error-handler.test.ts)
- [packages/workable/error-handlers.ts](packages/workable/error-handlers.ts)
- [packages/workable/index.ts](packages/workable/index.ts)
- [packages/workable/jest.config.cjs](packages/workable/jest.config.cjs)
- [packages/workable/schema/database.ts](packages/workable/schema/database.ts)
- [packages/zohodesk/client.test.ts](packages/zohodesk/client.test.ts)
- [packages/zohodesk/client.ts](packages/zohodesk/client.ts)
- [packages/zohodesk/endpoints.test.ts](packages/zohodesk/endpoints.test.ts)
- [packages/zohodesk/endpoints/agents.ts](packages/zohodesk/endpoints/agents.ts)
- [packages/zohodesk/endpoints/call.ts](packages/zohodesk/endpoints/call.ts)
- [packages/zohodesk/endpoints/contacts.ts](packages/zohodesk/endpoints/contacts.ts)
- [packages/zohodesk/endpoints/departments.ts](packages/zohodesk/endpoints/departments.ts)
- [packages/zohodesk/endpoints/index.ts](packages/zohodesk/endpoints/index.ts)
- [packages/zohodesk/endpoints/organizations.ts](packages/zohodesk/endpoints/organizations.ts)
- [packages/zohodesk/endpoints/roles.ts](packages/zohodesk/endpoints/roles.ts)
- [packages/zohodesk/endpoints/tasks.ts](packages/zohodesk/endpoints/tasks.ts)
- [packages/zohodesk/endpoints/tickets.ts](packages/zohodesk/endpoints/tickets.ts)
- [packages/zohodesk/endpoints/types.ts](packages/zohodesk/endpoints/types.ts)
- [packages/zohodesk/error-handlers.test.ts](packages/zohodesk/error-handlers.test.ts)
- [packages/zohodesk/error-handlers.ts](packages/zohodesk/error-handlers.ts)
- [packages/zohodesk/index.ts](packages/zohodesk/index.ts)
- [packages/zohodesk/integration.test.ts](packages/zohodesk/integration.test.ts)
- [packages/zohodesk/jest.config.cjs](packages/zohodesk/jest.config.cjs)
- [packages/zohodesk/package.json](packages/zohodesk/package.json)
- [packages/zohodesk/plugin.test.ts](packages/zohodesk/plugin.test.ts)
- [packages/zohodesk/schema.test.ts](packages/zohodesk/schema.test.ts)
- [packages/zohodesk/schema/database.ts](packages/zohodesk/schema/database.ts)
- [packages/zohodesk/schema/index.ts](packages/zohodesk/schema/index.ts)
- [packages/zohodesk/test-fixtures.ts](packages/zohodesk/test-fixtures.ts)

</details>



This page documents the technical implementation of business, commerce, marketing, HR, legal, and company intelligence plugins within the Corsair ecosystem. It covers Zod input/output validation, API client wrappers, rate-limit policies, and error handling for packages such as Lever, Workable, eSignatures, Enigma, FinerWorks, Ticketmaster, and RetellAI.

---

## 1. Recruiting & HR Plugins (Lever & Workable)

The recruiting and HR integration suite includes Lever (`packages/lever`) and Workable (`packages/workable`). These plugins expose robust CRUD operations for candidates, job postings, applications, interviews, and internal company configuration.

### Lever Plugin Architecture

The Lever plugin is initialized via `lever()` [packages/lever/schema.test.ts:40-40]() and exposes typed endpoints for managing opportunities, applications, postings, interviews, notes, stages, and requisitions [packages/lever/index.ts:156-213](). Inputs and outputs are strictly guarded by Zod schemas defined in `packages/lever/endpoints/types.ts` [packages/lever/endpoints/types.ts:1-196](). 

Data operations utilize specialized helper functions such as `makeLeverRequest` and `makeLeverBinaryRequest` [packages/lever/schema.test.ts:6-7]() to manage API tokens and pagination offsets.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["LeverRecruitingAgent"] --> N2["ListOpportunities"]
        N1 --> N3["CreatePosting"]
    end

    subgraph "CodeEntitySpace"
        N2 --> E1["LeverEndpoints.listOpportunities"]
        N3 --> E2["LeverEndpoints.createPosting"]
        E1 --> C1["makeLeverRequest"]
        E2 --> C1
        C1 --> S1["LeverEndpointInputSchemas"]
        C1 --> S2["LeverEndpointOutputSchemas"]
        C1 --> DB["CorsairDBEntityCache"]
    end
```
**Diagram: Lever Plugin Natural Language to Code Entity Mapping**

Sources:
* [packages/lever/index.ts:156-213]()
* [packages/lever/schema.test.ts:6-40]()
* [packages/lever/endpoints/types.ts:1-196]()

### Workable Plugin Integration

The Workable plugin manages departments, employees, members, jobs, and candidates via subdomain-scoped REST endpoints (e.g., `https://example.workable.com/spi/v3/departments`) [packages/workable/endpoints.test.ts:151-188](). The client validates authentication credentials prior to invocation, throwing an `AuthMissingError` if no active tenant subdomain or token is present [packages/workable/endpoints.test.ts:125-142]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        W1["Departments.list"] --> W2["makeCtx"]
        W2 --> W3["AuthMissingError"]
        W1 --> W4["fetch Workable API"]
        W4 --> W5["WorkableMember Schema Validation"]
    end
```
**Diagram: Workable Department Endpoint Data Flow**

Sources:
* [packages/workable/endpoints.test.ts:1-189]()

---

## 2. Legal & Agreement Plugins (eSignatures)

The eSignatures plugin (`packages/esignatures`) integrates contract lifecycle management, template execution, signer tracking, and webhook validations.

### Implementation Details

Endpoints such as `Contracts.create` and `Contracts.get` serialize requests against the eSignatures REST API using HTTP Basic Authentication encoded from the API key [packages/esignatures/endpoints.test.ts:23-66](). 

The input and output validation layers are defined in `packages/esignatures/endpoints/types.ts`, enforcing structures such as `ContractsCreateInputSchema` and `ContractSchema` [packages/esignatures/endpoints/types.ts:150-196](). Output schemas utilize `.loose()` configurations to prevent unmapped API properties from breaking client processing.

```typescript
export const ContractSchema = z
	.object({
		id: z.string().nullish(),
		status: z.string().nullish(),
		title: z.string().nullish(),
		metadata: z.string().nullish(),
		source: z.string().nullish(),
		test: z.string().nullish(),
		labels: z.array(z.string()).nullish(),
		contract_pdf_url: z.string().nullish(),
		signers: z.array(SignerSchema).nullish(),
	})
	.loose();
```
Sources:
* [packages/esignatures/endpoints/types.ts:150-168]()
* [packages/esignatures/endpoints.test.ts:1-108]()

---

## 3. Data & Company Intelligence Plugins (Enigma & FinerWorks)

Company intelligence and B2B enrichment are handled by Enigma (`packages/enigma`) and FinerWorks (`packages/finerworks`).

### Enigma GraphQL Client

Enigma exposes a GraphQL endpoint over `https://api.enigma.com/graphql` [packages/enigma/client.ts:9-13](). The core request utility `makeEnigmaRequest` injects the `x-api-key` header and handles rate-limiting responses via `ENIGMA_RATE_LIMIT_CONFIG` [packages/enigma/client.ts:84-117]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        RQ["makeEnigmaRequest"] --> CFG["OpenAPIConfig"]
        CFG --> REQ["request<unknown>"]
        REQ --> ERR["EnigmaAPIError Handler"]
        ERR --> RES["firstSearchResult"]
    end
```
**Diagram: Enigma GraphQL Request Execution Flow**

Sources:
* [packages/enigma/client.ts:84-143]()
* [packages/enigma/client.test.ts:51-120]()

### FinerWorks API Integration

The FinerWorks plugin interacts with image hosting, printing, and fulfillment pipelines. Endpoints authenticate by submitting both a web API key and an app key [packages/finerworks/endpoints.test.ts:73-80](), validating responses against `FinerWorksEndpointOutputSchemas` [packages/finerworks/endpoints.test.ts:1-3]().

Sources:
* [packages/finerworks/endpoints.test.ts:1-109]()

---

## 4. Ticketing & Events Plugins (Ticketmaster)

The Ticketmaster plugin (`packages/ticketmaster`) provides comprehensive access to the Discovery API v2 for events, attractions, venues, and classifications [packages/ticketmaster/endpoints/types.ts:1-60]().

### Pagination & Deep Paging Constraints

Ticketmaster enforces strict deep-paging limitations where the product of page size and page number cannot exceed 1000 items (`size * page < 1000`) [packages/ticketmaster/endpoints/types.ts:10-59](). The schema layer validates this constraint at runtime to prevent HTTP 400 responses from the provider [packages/ticketmaster/endpoints/types.ts:50-65]().

Sources:
* [packages/ticketmaster/endpoints/types.ts:1-65]()

---

## 5. AI Voice, Call & Communication Plugins (RetellAI)

The RetellAI plugin (`packages/retellai`) facilitates interaction with conversational voice agents, call transcripts, call analytics, and chat logs [packages/retellai/plugin.test.ts:36-65]().

### Call & Chat Schemas

Endpoints such as `Calls.list` and `Chats.list` support cursor-based pagination and filtering criteria, returning typed structures validated against `RetellEndpointInputSchemas` and `RetellEndpointOutputSchemas` [packages/retellai/plugin.test.ts:37-113]().

```typescript
export type RetellContext = CorsairPluginContext<
	typeof RetellSchema,
	RetellPluginOptions
>;
```
Sources:
* [packages/retellai/plugin.test.ts:1-65]()

---

## 6. Commerce, Marketing & Other Integrations

Additional plugins in this category follow standard Corsair architecture principles, implementing endpoint grouping, Zod validation, envelope encryption for tokens, and database caching:

* **Gumroad & Razorpay & Quaderno**: Process payments, subscriptions, taxes, and invoicing workflows.
* **ServiceNow & ZohoDesk**: Manage IT service management (ITSM) tickets, customer support requests, and user directories.
* **EmailOctopus, eSputnik & Enginemailer**: Handle mailing lists, marketing automation campaigns, and transactional email dispatches.
* **Vestaboard & Chaser**: Drive physical smart displays and automated accounts receivable collections.
* **Instagram, Reddit & Spotify**: Access social feeds, media streaming, and community engagement metrics.
* **HTMLtoImage, WakaTime, tl;dv & Bonsai**: Convert markup to images, track developer productivity metrics, record meeting insights, and manage freelance contracts.

Sources:
* [packages/retellai/plugin.test.ts:1-294]()
* [packages/workable/endpoints.test.ts:1-189]()
* [packages/lever/index.ts:1-213]()
* [packages/enigma/client.ts:1-158]()
* [packages/ticketmaster/endpoints/types.ts:1-906]()

---

# Page: Building a Custom Plugin

# Building a Custom Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/api.mdx](docs/concepts/api.mdx)
- [docs/concepts/database.mdx](docs/concepts/database.mdx)
- [docs/concepts/hooks.mdx](docs/concepts/hooks.mdx)
- [docs/concepts/integrations.mdx](docs/concepts/integrations.mdx)
- [docs/concepts/multi-tenancy.mdx](docs/concepts/multi-tenancy.mdx)
- [docs/concepts/permissions.mdx](docs/concepts/permissions.mdx)
- [docs/concepts/webhooks.mdx](docs/concepts/webhooks.mdx)
- [docs/guides/create-your-own-plugin.mdx](docs/guides/create-your-own-plugin.mdx)
- [docs/guides/dashboard.mdx](docs/guides/dashboard.mdx)
- [docs/mcp-adapters/claude-sdk.mdx](docs/mcp-adapters/claude-sdk.mdx)
- [docs/mcp-adapters/mcp-adapters.mdx](docs/mcp-adapters/mcp-adapters.mdx)
- [docs/mcp-adapters/vercel-ai.mdx](docs/mcp-adapters/vercel-ai.mdx)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/excel/overview.mdx](docs/plugins/excel/overview.mdx)
- [docs/plugins/workday/overview.mdx](docs/plugins/workday/overview.mdx)
- [docs/snippets/windows-shell.mdx](docs/snippets/windows-shell.mdx)
- [package.json](package.json)
- [packages/app/package.json](packages/app/package.json)
- [packages/app/src/index.ts](packages/app/src/index.ts)
- [packages/app/tsconfig.build.json](packages/app/tsconfig.build.json)
- [packages/app/tsconfig.json](packages/app/tsconfig.json)
- [packages/app/tsup.config.ts](packages/app/tsup.config.ts)
- [packages/asana/client.ts](packages/asana/client.ts)
- [packages/asana/index.ts](packages/asana/index.ts)
- [packages/codacy/tsconfig.json](packages/codacy/tsconfig.json)
- [packages/codacy/tsup.config.ts](packages/codacy/tsup.config.ts)
- [packages/workday/plugin-docs.yaml](packages/workday/plugin-docs.yaml)
- [scripts/check-commit-msg.mjs](scripts/check-commit-msg.mjs)
- [scripts/check-plugin-docs-yaml.ts](scripts/check-plugin-docs-yaml.ts)
- [scripts/generate-plugin-docs.ts](scripts/generate-plugin-docs.ts)
- [scripts/generate-plugin-from-json.ts](scripts/generate-plugin-from-json.ts)
- [scripts/generate-plugin-readmes.test.ts](scripts/generate-plugin-readmes.test.ts)
- [scripts/generate-plugin-readmes.ts](scripts/generate-plugin-readmes.ts)
- [scripts/generate-plugin.ts](scripts/generate-plugin.ts)
- [scripts/lint-docs-imports.ts](scripts/lint-docs-imports.ts)
- [scripts/plugin-docs-requirements.test.ts](scripts/plugin-docs-requirements.test.ts)
- [scripts/plugin-docs-requirements.ts](scripts/plugin-docs-requirements.ts)
- [scripts/validate-plugins.ts](scripts/validate-plugins.ts)
- [www/next.config.ts](www/next.config.ts)

</details>



Custom plugins extend Corsair's integration ecosystem to any third-party REST API, webhook provider, or internal service. Each plugin is authored as an isolated workspace package under `packages/<plugin>` adhering to strict directory, schema, testing, and metadata conventions [scripts/generate-plugin.ts:47-69](), [scripts/validate-plugins.ts:31-66]().

---

## 1. Scaffolding Workflows

New plugins are created using CLI scaffolding utilities that generate standardized workspace packages, configuration files, and boilerplate modules.

### Scaffolding via `generate-plugin.ts`
The interactive generator creates a new package from a PascalCase plugin name [scripts/generate-plugin.ts:15-41](). It validates that the name is formatted correctly, lowercases it for folder naming, and builds out standard endpoint, webhook, and schema subdirectories [scripts/generate-plugin.ts:47-69]().

```bash
pnpm run generate:plugin <PluginName>
```[package.json:19-19]()

The generator provisions:
- `package.json` scoped to `@corsair-dev/<plugin>` with peer dependencies on `corsair` and `zod` [scripts/generate-plugin.ts:74-111]().
- `tsconfig.json` extending `../../tsconfig.base.json` [scripts/generate-plugin.ts:123-146]().
- `tsup.config.ts` targeting ESM bundle output [scripts/generate-plugin.ts:148-167]().
- `plugin-docs.yaml` starter configuration [scripts/generate-plugin.ts:116-120]().
- Core entry points including `index.ts`, `endpoints/`, `webhooks/`, and `schema/` [scripts/generate-plugin.ts:65-69](), [scripts/generate-plugin.ts:180-224]().

### Scaffolding from OpenAPI / JSON via `generate-plugin-from-json.ts`
For integrations derived from API specs or provider JSON definitions, `generate-plugin-from-json.ts` parses `IntegrationDef` structures, translates operations, computes risk levels (`read`, `write`, `destructive`), and generates complete Zod endpoint schemas and handler wrappers [scripts/generate-plugin-from-json.ts:30-205]().

```bash
pnpm run generate:plugin-from-json -- --file=<spec.json>
```[package.json:20-20]()

```mermaid
graph TD
    subgraph "Scaffolding Space"
        CLI["pnpm run generate:plugin <PluginName>"] --> GP["scripts/generate-plugin.ts"]
        JSON["API Spec JSON"] --> GJP["scripts/generate-plugin-from-json.ts"]
    end

    subgraph "Code Entity Space"
        GP --> PKG["packages/<plugin>/package.json"]
        GP --> TS["packages/<plugin>/tsconfig.json"]
        GP --> IDX["packages/<plugin>/index.ts"]
        GJP --> ZOD["packages/<plugin>/endpoints/types.ts"]
    end

    style CLI fill:#fff,stroke:#333,stroke-width:2px
    style GP fill:#fff,stroke:#333,stroke-width:2px
    style PKG fill:#fff,stroke:#333,stroke-width:2px
    style IDX fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural language command-line invocation mapped to core scaffolding code entities.*

**Sources:** [package.json:19-20](), [scripts/generate-plugin.ts:47-69](), [scripts/generate-plugin-from-json.ts:30-205]()

---

## 2. Plugin Validation & The Plugin Gate (`validate-plugins.ts`)

All plugins must pass the continuous integration plugin gate managed by `scripts/validate-plugins.ts` [scripts/validate-plugins.ts:10-20](). The validator enforces strict invariants across the workspace:

- **Folder Naming**: Plugin directory names must be strictly lowercase alphanumeric with no underscores or hyphens (e.g., `googlecalendar`, `dodopayments`) [scripts/validate-plugins.ts:59-66]().
- **Kebab-Case File Naming**: All `.ts` source files within the plugin must use kebab-case (e.g., `webhooks-telephony.ts`), excluding allowlisted configs like `index.ts`, `types.ts`, and `tsup.config.ts` [scripts/validate-plugins.ts:31-54]().
- **Package Manifest Checks**: `package.json` must be present, have a name starting with `@corsair-dev/`, define Jest testing scripts, and declare `jest` and `@types/jest` in `devDependencies` [scripts/validate-plugins.ts:71-104]().
- **Schema & Endpoint Metaclass Validation**: `index.ts` must import local database schemas (`./schema`) and call `satisfies RequiredPluginEndpointMeta<...>` on endpoint configurations [scripts/validate-plugins.ts:106-130]().
- **Forbidden Patterns**: Operation groups directories (`endpoints/operation-groups`) and raw operation array exports are strictly disallowed; endpoints must be exported as individual typed functions [scripts/validate-plugins.ts:143-172]().

**Sources:** [scripts/validate-plugins.ts:10-199]()

---

## 3. Documentation Requirements & `plugin-docs.yaml`

Every plugin package must include a `plugin-docs.yaml` configuration file alongside its `index.ts` [scripts/generate-plugin-docs.ts:35-36](). This file supplies display copy, brand domains, authentication preferences, and example calls [scripts/generate-plugin-docs.ts:53-129]().

### Structure of `plugin-docs.yaml`
```yaml
displayName: Slack
description: Slack plugin for Corsair
domain: slack.com
recommendedAuth: managed
examples:
  read: channels.list
  write:
    path: chat.postMessage
    args:
      channel: C12345
      text: Hello world
apiNotes:
  chat.postMessage: "Rate limited to 1 tier per second."
```[scripts/generate-plugin-docs.ts:53-129]()

### Documentation and README Generation Pipelines
The repository includes dedicated generator scripts that inspect plugin code structures via `introspectPluginForDocs` to generate reference documentation and READMEs:
- **`scripts/generate-plugin-docs.ts`**: Builds MDX reference pages under `docs/plugins/<pluginId>/` (`overview.mdx`, `api.mdx`, `webhooks.mdx`, `database.mdx`) [scripts/generate-plugin-docs.ts:1-13](), [docs/plugins/README.md:13-18]().
- **`scripts/generate-plugin-readmes.ts`**: Inspects plugin exports and backfills missing `package.json` metadata (`repository`, `homepage`, `keywords`, `author`, `license`) and generates root package `README.md` files [scripts/generate-plugin-readmes.ts:1-18]().

```mermaid
graph TD
    subgraph "Documentation Space"
        YAML["plugin-docs.yaml"] --> GPD["scripts/generate-plugin-docs.ts"]
        CODE["packages/<plugin>/index.ts"] --> GPD
        CODE --> GPR["scripts/generate-plugin-readmes.ts"]
    end

    subgraph "Output Artifact Space"
        GPD --> MDX["docs/plugins/<plugin>/overview.mdx"]
        GPR --> README["packages/<plugin>/README.md"]
        GPR --> PKG["packages/<plugin>/package.json (Metadata)"]
    end

    style YAML fill:#fff,stroke:#333,stroke-width:2px
    style GPD fill:#fff,stroke:#333,stroke-width:2px
    style GPR fill:#fff,stroke:#333,stroke-width:2px
    style MDX fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Pipeline mapping YAML specifications and source code entities to documentation assets.*

**Sources:** [docs/plugins/README.md:13-18](), [scripts/generate-plugin-docs.ts:1-36](), [scripts/generate-plugin-readmes.ts:1-18]()

---

## 4. Build Conventions, Tsconfig & Tsup

Plugin packages share uniform build configurations to ensure seamless integration into the Corsair monorepo workspace.

### TypeScript Configuration (`tsconfig.json`)
Plugins extend the root `tsconfig.base.json` with composite and declaration mapping enabled [packages/codacy/tsconfig.json:1-20](), [scripts/generate-plugin.ts:123-146]().
```json
{
  "extends": "../../tsconfig.base.json",
  "compilerOptions": {
    "lib": ["esnext"],
    "types": ["node", "jest"],
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "outDir": "./dist",
    "composite": true,
    "declaration": true
  }
}
```[packages/codacy/tsconfig.json:1-16](), [scripts/generate-plugin.ts:123-146]()

### Build Configuration (`tsup.config.ts`)
Bundling is handled by `tsup` targeting Node.js ESM output while externalizing core workspace references (`corsair`, `zod`) [scripts/generate-plugin.ts:148-167]().

**Sources:** [packages/codacy/tsconfig.json:1-20](), [scripts/generate-plugin.ts:123-167]()

---

## Sources
- [package.json]()
- [packages/codacy/tsconfig.json]()
- [docs/plugins/README.md]()
- [scripts/generate-plugin.ts]()
- [scripts/generate-plugin-from-json.ts]()
- [scripts/generate-plugin-docs.ts]()
- [scripts/generate-plugin-readmes.ts]()
- [scripts/validate-plugins.ts]()

---

# Page: Framework & ORM Integrations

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

# Page: Next.js, Hono, Express & Fastify Handlers

# Next.js, Hono, Express & Fastify Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/minimal/.gitignore](demo/minimal/.gitignore)
- [demo/minimal/README.md](demo/minimal/README.md)
- [demo/minimal/corsair.ts](demo/minimal/corsair.ts)
- [demo/minimal/db.ts](demo/minimal/db.ts)
- [demo/minimal/oauth.ts](demo/minimal/oauth.ts)
- [demo/minimal/package.json](demo/minimal/package.json)
- [demo/minimal/tsconfig.json](demo/minimal/tsconfig.json)
- [demo/minimal/webhooks.ts](demo/minimal/webhooks.ts)
- [demo/testing/src/app/api/auth/route.ts](demo/testing/src/app/api/auth/route.ts)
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
- [packages/corsair/client/index.ts](packages/corsair/client/index.ts)
- [packages/corsair/client/react/index.ts](packages/corsair/client/react/index.ts)
- [packages/corsair/client/types.ts](packages/corsair/client/types.ts)
- [packages/corsair/core/auth/exchange.ts](packages/corsair/core/auth/exchange.ts)
- [packages/corsair/core/connect/index.ts](packages/corsair/core/connect/index.ts)
- [packages/corsair/core/management/adapters/express.ts](packages/corsair/core/management/adapters/express.ts)
- [packages/corsair/core/management/adapters/fastify.ts](packages/corsair/core/management/adapters/fastify.ts)
- [packages/corsair/core/management/adapters/hono.ts](packages/corsair/core/management/adapters/hono.ts)
- [packages/corsair/core/management/adapters/index.ts](packages/corsair/core/management/adapters/index.ts)
- [packages/corsair/core/management/adapters/next.ts](packages/corsair/core/management/adapters/next.ts)
- [packages/corsair/core/management/adapters/node-request.ts](packages/corsair/core/management/adapters/node-request.ts)
- [packages/corsair/core/management/adapters/node.ts](packages/corsair/core/management/adapters/node.ts)
- [packages/corsair/core/management/adapters/web.ts](packages/corsair/core/management/adapters/web.ts)
- [packages/corsair/core/management/body-limit.ts](packages/corsair/core/management/body-limit.ts)
- [packages/corsair/core/management/handler.ts](packages/corsair/core/management/handler.ts)
- [packages/corsair/core/management/index.ts](packages/corsair/core/management/index.ts)
- [packages/corsair/core/management/operations.ts](packages/corsair/core/management/operations.ts)
- [packages/corsair/core/management/types.ts](packages/corsair/core/management/types.ts)
- [packages/corsair/hub/tunnel/constants.ts](packages/corsair/hub/tunnel/constants.ts)
- [packages/corsair/oauth.ts](packages/corsair/oauth.ts)
- [packages/corsair/oauth/index.ts](packages/corsair/oauth/index.ts)
- [packages/corsair/tests/management-adapters.test.ts](packages/corsair/tests/management-adapters.test.ts)
- [packages/corsair/tests/management-client.test.ts](packages/corsair/tests/management-client.test.ts)
- [packages/corsair/tests/management-connect.test.ts](packages/corsair/tests/management-connect.test.ts)
- [packages/corsair/tests/management-handler.test.ts](packages/corsair/tests/management-handler.test.ts)
- [packages/corsair/tests/management-react-client.test.ts](packages/corsair/tests/management-react-client.test.ts)
- [packages/corsair/tests/setup-jsdom-fetch.cjs](packages/corsair/tests/setup-jsdom-fetch.cjs)
- [packages/corsair/tests/token-exchange-parse.test.ts](packages/corsair/tests/token-exchange-parse.test.ts)

</details>



This page details the framework adapters and the management control plane HTTP handler provided by Corsair (`packages/corsair/core/management`) [packages/corsair/core/management/index.ts:1-145](). These components allow developers to mount Corsair's API, Hub delivery endpoints, and webhook routers into Next.js, Hono, Express, Fastify, and other web runtimes.

---

## 1. Purpose & Scope

Corsair maintains a framework-agnostic architecture centered around a core request handler `managementHandler` that processes standard `Request` objects and returns `Response` promises (`(req: Request) => Promise<Response>`) [packages/corsair/core/management/handler.ts:53-57](). Framework adapters act as thin translation layers mapping framework-specific request/response lifecycle objects into this vanilla fetch handler.

Sources: [packages/corsair/core/management/handler.ts:53-57](), [packages/corsair/core/management/index.ts:109-122]()

---

## 2. The Canonical Management Handler

The core management handler defined in `packages/corsair/core/management/handler.ts` routes requests across management APIs, tenants, plugins, connection states, permissions, and Hub delivery interactions [packages/corsair/core/management/handler.ts:173-200]().

### Configuration & Options
The handler accepts `ManagementHandlerOptions` to configure security, routing prefix, and payload limits [packages/corsair/core/management/handler.ts:59-113]():
- `basePath`: Stripped before routing, typically set to `/api/corsair` [packages/corsair/core/management/handler.ts:60]().
- `maxBodyBytes`: Upper bound for inbound request bodies, defaulting to `DEFAULT_MAX_BODY_BYTES` [packages/corsair/core/management/handler.ts:62-69]().
- `bodyStallTimeoutMs`: Timeout for stalling body uploads, triggering a `408` response [packages/corsair/core/management/handler.ts:71-76]().
- `resolveTenant`: Extracts tenant identifiers from host sessions (cookies/headers), preventing client-spoofing [packages/corsair/core/management/handler.ts:88-95]().
- `authenticate`: Hook to validate project API keys or tokens before non-public route execution [packages/corsair/core/management/handler.ts:105-112]().

```mermaid
graph TD
    IncomingReq["Incoming HTTP Request"] --> MH["managementHandler(corsair, options)"]
    MH --> BodyGate["Body Limit & Stall Check"]
    BodyGate --> AuthHook["authenticate(req) / resolveTenant(req)"]
    AuthHook --> Router["Route Dispatcher (ROUTES)"]
    Router --> OpExec["Operation Execution (operations.ts)"]

    style MH fill:none,stroke:#000,stroke-width:2px
    style Router fill:none,stroke:#000,stroke-width:2px
```
Sources: [packages/corsair/core/management/handler.ts:59-113](), [packages/corsair/core/management/handler.ts:173-190]()

---

## 3. Framework Adapters

Framework adapters bridge native framework contexts to the core `managementHandler`. All adapters reside in `packages/corsair/core/management/adapters/`.

| Adapter Function | Target Framework / Runtime | Mapping Mechanism |
| :--- | :--- | :--- |
| `toNextJsHandler` | Next.js App Router (`route.ts`) | Maps `NextRequest` to standard `Request` and returns `NextResponse` [packages/corsair/tests/management-adapters.test.ts:49-72]() |
| `toHonoHandler` | Hono / Cloudflare Workers | Extracts `c.req.raw` and passes through [packages/corsair/tests/management-adapters.test.ts:120-128]() |
| `toExpressHandler` | Express.js | Converts `req` (streaming or buffered body) into a fetch `Request` and writes `Response` back to `res` [packages/corsair/tests/management-adapters.test.ts:163-187]() |
| `toFastifyHandler` | Fastify | Bridges Fastify payload and headers to fetch primitives [packages/corsair/core/management/index.ts:113]() |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Framework Routers]"
    NextJS["Next.js Route Handler"]
    HonoW["Hono Worker Context"]
    ExpressS["Express Middleware"]
    FastifyS["Fastify Server"]
    end

    subgraph "CodeEntitySpace [Adapter Functions]"
    TN["toNextJsHandler"]
    TH["toHonoHandler"]
    TE["toExpressHandler"]
    TF["toFastifyHandler"]
    MH["managementHandler"]
    end

    NextJS --> TN
    HonoW --> TH
    ExpressS --> TE
    FastifyS --> TF
    
    TN --> MH
    TH --> MH
    TE --> MH
    TF --> MH

    style MH fill:none,stroke:#000,stroke-width:2px
    style TN fill:none,stroke:#000,stroke-width:2px
    style TH fill:none,stroke:#000,stroke-width:2px
    style TE fill:none,stroke:#000,stroke-width:2px
    style TF fill:none,stroke:#000,stroke-width:2px
```
Sources: [packages/corsair/core/management/adapters/next.ts](), [packages/corsair/core/management/adapters/hono.ts](), [packages/corsair/core/management/adapters/express.ts](), [packages/corsair/core/management/adapters/fastify.ts](), [packages/corsair/tests/management-adapters.test.ts:42-211]()

---

## 4. Mounting & Catch-All Routing (`[[...path]]`)

In Next.js and similar file-system routers, the catch-all pattern `/api/corsair/[[...path]]/route.ts` ensures that both root-level Hub delivery pings and nested control plane requests (`/tenants`, `/plugins`, `/connect/links`) hit the adapter correctly [docs/management/connect.mdx:39-48]().

```mermaid
sequenceDiagram
    participant Client as Browser / Hub
    participant NextRoute as app/api/corsair/[[...path]]/route.ts
    participant Adapter as toNextJsHandler
    participant Core as managementHandler

    Client->>NextRoute: GET/POST /api/corsair/*
    NextRoute->>Adapter: invoke GET/POST/OPTIONS
    Adapter->>Core: process standard Request
    Core-->>Adapter: return Response
    Adapter-->>NextRoute: return NextResponse
    NextRoute-->>Client: HTTP Response
```
Sources: [docs/management/connect.mdx:39-51](), [packages/corsair/tests/management-adapters.test.ts:46-72]()

---

## 5. Configuration Patterns per Framework

### Next.js App Router
Mounting in Next.js relies on exporting `GET`, `POST`, and `OPTIONS` handlers initialized from `toNextJsHandler` [docs/management/connect.mdx:41-48]().

Sources: [docs/management/connect.mdx:41-48](), [packages/corsair/tests/management-adapters.test.ts:46-72]()

### Express.js Middleware
Express applications mount the handler either as raw middleware or via `toExpressHandler` after parsing or streaming incoming request bodies [packages/corsair/tests/management-adapters.test.ts:163-211]().

Sources: [packages/corsair/tests/management-adapters.test.ts:163-211]()

### Hono Edge Runtime
Hono handlers consume `c.req.raw` inside worker routes, supporting zero-overhead forwarding on Cloudflare Workers and similar V8 isolates [packages/corsair/tests/management-adapters.test.ts:120-130]().

Sources: [packages/corsair/tests/management-adapters.test.ts:120-130]()

---

# Page: Drizzle, Prisma & React Client

# Drizzle, Prisma & React Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/testing/src/app/api/corsair/[[...path]]/route.ts](demo/testing/src/app/api/corsair/[[...path]]/route.ts)
- [docs/adapters/react.mdx](docs/adapters/react.mdx)
- [docs/concepts/error-handling.mdx](docs/concepts/error-handling.mdx)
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
- [explorer/data/plugins/bonsai.json](explorer/data/plugins/bonsai.json)
- [explorer/data/plugins/studiobyai21labs.json](explorer/data/plugins/studiobyai21labs.json)
- [explorer/icons/apollo.png](explorer/icons/apollo.png)
- [explorer/icons/contextdev.png](explorer/icons/contextdev.png)
- [explorer/icons/reducto.png](explorer/icons/reducto.png)
- [packages/cli/src/lib/tunnel-setup.ts](packages/cli/src/lib/tunnel-setup.ts)
- [packages/corsair/client/react/connect-controller.ts](packages/corsair/client/react/connect-controller.ts)
- [packages/corsair/client/react/connect-overlay.tsx](packages/corsair/client/react/connect-overlay.tsx)
- [packages/corsair/client/react/corsair-mark.ts](packages/corsair/client/react/corsair-mark.ts)
- [packages/corsair/client/react/index.ts](packages/corsair/client/react/index.ts)
- [packages/corsair/client/react/plugin-icon.tsx](packages/corsair/client/react/plugin-icon.tsx)
- [packages/corsair/core/auth/key-manager.ts](packages/corsair/core/auth/key-manager.ts)
- [packages/corsair/db.ts](packages/corsair/db.ts)
- [packages/corsair/db/index.ts](packages/corsair/db/index.ts)
- [packages/corsair/db/kysely/database.ts](packages/corsair/db/kysely/database.ts)
- [packages/corsair/db/kysely/orm.ts](packages/corsair/db/kysely/orm.ts)
- [packages/corsair/db/kysely/sqlite-date-plugin.ts](packages/corsair/db/kysely/sqlite-date-plugin.ts)
- [packages/corsair/db/kysely/table-names.ts](packages/corsair/db/kysely/table-names.ts)
- [packages/corsair/db/orm.ts](packages/corsair/db/orm.ts)
- [packages/corsair/hub/tunnel/constants.ts](packages/corsair/hub/tunnel/constants.ts)
- [packages/corsair/jest.config.cjs](packages/corsair/jest.config.cjs)
- [packages/corsair/plugins/utils/events.ts](packages/corsair/plugins/utils/events.ts)
- [packages/corsair/tests/db-table-names.test.ts](packages/corsair/tests/db-table-names.test.ts)
- [packages/corsair/tests/management-react-client.test.ts](packages/corsair/tests/management-react-client.test.ts)
- [packages/corsair/tests/plugin-icon.test.ts](packages/corsair/tests/plugin-icon.test.ts)
- [packages/corsair/tests/postgres-js-database.test.ts](packages/corsair/tests/postgres-js-database.test.ts)
- [packages/corsair/tests/setup-jsdom-fetch.cjs](packages/corsair/tests/setup-jsdom-fetch.cjs)
- [packages/gmail/index.ts](packages/gmail/index.ts)
- [packages/gmail/webhooks/messages.test.ts](packages/gmail/webhooks/messages.test.ts)
- [packages/gmail/webhooks/messages.ts](packages/gmail/webhooks/messages.ts)
- [packages/gmail/webhooks/types.ts](packages/gmail/webhooks/types.ts)
- [packages/googlecalendar/index.ts](packages/googlecalendar/index.ts)
- [packages/googledocs/plugin-docs.yaml](packages/googledocs/plugin-docs.yaml)
- [packages/googlesheets/index.ts](packages/googlesheets/index.ts)
- [scripts/plugin-icon-domains.ts](scripts/plugin-icon-domains.ts)

</details>



## Purpose and Scope

This page documents how to integrate Corsair's persistence layer with popular TypeScript ORMs like **Drizzle** and **Prisma**, how to utilize the `corsair/orm` namespace for type-safe programmatic access to core tables, and how to build rich frontends using the browser React client (`corsair/client/react`), including the OAuth connect overlay and dynamic plugin icon resolution.

---

## Drizzle & Prisma ORM Integration

Corsair's database architecture uses Kysely internally for its core runtime operations while remaining agnostic to how schemas are migrated and managed. Developers can share connection pools with Drizzle or map core tables inside Prisma schemas.

### Drizzle Integration & Connection Sharing

Because Drizzle and Corsair can both target standard PostgreSQL (`pg`, `postgres-js`) or SQLite (`better-sqlite3`) drivers, they can share a single database instance or connection pool.

"ORM Integration Data Flow"
```mermaid
graph TD
    subgraph "ApplicationSpace"
        [AppCode] -- "Uses" --> [DrizzlePrismaClient]
        [AppCode] -- "Calls" --> [CorsairClient]
    end

    subgraph "CorsairCore"
        [CorsairClient] -- "InternalQueries" --> [KyselyEngine]
        [KyselyEngine] -- "viaAdapter" --> [CorsairDatabaseInput]
    end

    subgraph "PersistenceLayer"
        [DrizzlePrismaClient] -- "MigrationsAndQueries" --> [PostgreSQLOrSQLite]
        [CorsairDatabaseInput] -- "SQLExecution" --> [PostgreSQLOrSQLite]
    end

    [CorsairClient] -- "Exposes" --> [CorsairOrmNamespace]
    [CorsairOrmNamespace] -- "Wraps" --> [KyselyEngine]
```
Sources: [packages/corsair/db/orm.ts:215-220](), [packages/corsair/db/kysely/database.ts:66-70]()

### Mapping Natural Language to Code Entities (ORM Layer)

"DrizzleToCorsairEntityMapping"
```mermaid
graph LR
    subgraph "NaturalLanguageConcepts"
        A["'The Database'"]
        B["'Integrations Table'"]
        C["'Entity Storage'"]
    end

    subgraph "CodeEntitySpace"
        A1["CorsairDatabase"]
        B1["corsair_integrations"]
        C1["corsair_entities"]
        D1["CorsairEntitiesClient"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- D1
```
Sources: [packages/corsair/db/orm.ts:24-29](), [packages/corsair/db/orm.ts:148-154]()

Sources: [packages/corsair/db/kysely/database.ts:66-70](), [packages/corsair/db/orm.ts:24-29]()

---

## The `corsair/orm` Namespace

The `corsair/orm` module exposes typed table clients built on top of Kysely (`CorsairOrm`), providing programmatic CRUD capabilities for integrations, accounts, versioned entities, and asynchronous events [packages/corsair/db/orm.ts:209-214]().

### Core Table Clients

| Client Type | Purpose | Key Methods |
| :--- | :--- | :--- |
| `CorsairIntegrationsClient` | Manage plugin registrations | `findByName`, `upsertByName` [packages/corsair/db/orm.ts:123-130]() |
| `CorsairAccountsClient` | Manage tenant connections | `findByTenantAndIntegration`, `listByTenant` [packages/corsair/db/orm.ts:132-146]() |
| `CorsairEntitiesClient` | Query plugin-specific cached data | `findByEntityId`, `listByScope`, `upsertByEntityId` [packages/corsair/db/orm.ts:148-184]() |
| `CorsairEventsClient` | Audit logs and background events | `listByStatus`, `updateStatus`, `listByAccount` [packages/corsair/db/orm.ts:186-203] |

### Entity Query Execution Flow

"EntityQueryLogic"
```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant DB as "CorsairEntitiesClient"
    participant Kysely as "KyselyEngine"
    participant SQL as "DatabaseBackend"

    App->>DB: upsertByEntityId({ accountId, entityType, entityId, data })
    DB->>Kysely: Build Upsert Query
    Kysely->>SQL: INSERT INTO corsair_entities ... ON CONFLICT
    SQL-->>Kysely: Row Data
    Kysely-->>DB: CorsairEntity Object
    DB-->>App: Typed Entity
```
Sources: [packages/corsair/db/orm.ts:172-184](), [packages/corsair/db/kysely/database.ts:45-51]()

Sources: [packages/corsair/db/orm.ts:123-214]()

---

## Browser React Client (`corsair/client/react`)

The `corsair/client/react` package provides pre-built React components, hooks, and utility functions designed to connect user accounts, check integration statuses, and render dynamic plugin branding icons within web dashboards [docs/management/connect.mdx:72-101]().

### Key Hooks and Components

- `useCreateConnectLink`: Mutation hook that communicates with the management API to generate a signed `connectUrl` for Hub-managed OAuth or API key flows [docs/concepts/oauth.mdx:121-142]().
- `useConnectionStatus`: Query hook that tracks connection states across configured plugins for a specific tenant ID [docs/management/connect.mdx:94-101]().
- Connect Overlay (`connect-overlay.tsx`): Pre-styled UI component for prompting users to authenticate with third-party providers.
- Plugin Icon Resolver (`plugin-icon.tsx`): Maps plugin identifiers to normalized domains and renders brand icons using `resolvePluginDomain` and `normalizePluginDomain` [scripts/plugin-icon-domains.ts:92-149]().

### React Client Architecture

"ReactClientArchitecture"
```mermaid
graph TD
    subgraph "BrowserReactClient"
        A["useCreateConnectLink"]
        B["useConnectionStatus"]
        C["ConnectOverlay"]
        D["PluginIcon"]
    end

    subgraph "ManagementAPI"
        E["/api/corsair/connect/links"]
        F["/api/corsair/status"]
    end

    A -- "POST" --> E
    B -- "GET" --> F
    C -- "Renders" --> A
    D -- "ResolvesDomain" --> G["resolvePluginDomain"]
```
Sources: [docs/management/connect.mdx:75-90](), [scripts/plugin-icon-domains.ts:142-149]()

Sources: [docs/management/connect.mdx:72-101](), [scripts/plugin-icon-domains.ts:92-149]()

---

# Page: Websites: Docs, Explorer & www

# Websites: Docs, Explorer & www

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/api.mdx](docs/concepts/api.mdx)
- [docs/concepts/database.mdx](docs/concepts/database.mdx)
- [docs/concepts/hooks.mdx](docs/concepts/hooks.mdx)
- [docs/concepts/integrations.mdx](docs/concepts/integrations.mdx)
- [docs/concepts/multi-tenancy.mdx](docs/concepts/multi-tenancy.mdx)
- [docs/concepts/permissions.mdx](docs/concepts/permissions.mdx)
- [docs/concepts/webhooks.mdx](docs/concepts/webhooks.mdx)
- [docs/guides/create-your-own-plugin.mdx](docs/guides/create-your-own-plugin.mdx)
- [docs/guides/dashboard.mdx](docs/guides/dashboard.mdx)
- [docs/mcp-adapters/claude-sdk.mdx](docs/mcp-adapters/claude-sdk.mdx)
- [docs/mcp-adapters/mcp-adapters.mdx](docs/mcp-adapters/mcp-adapters.mdx)
- [docs/mcp-adapters/vercel-ai.mdx](docs/mcp-adapters/vercel-ai.mdx)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/excel/overview.mdx](docs/plugins/excel/overview.mdx)
- [docs/plugins/workday/overview.mdx](docs/plugins/workday/overview.mdx)
- [docs/snippets/windows-shell.mdx](docs/snippets/windows-shell.mdx)
- [explorer/data/catalog.json](explorer/data/catalog.json)
- [explorer/data/icon-manifest.json](explorer/data/icon-manifest.json)
- [explorer/data/plugins/netsuite.json](explorer/data/plugins/netsuite.json)
- [explorer/data/plugins/sanity.json](explorer/data/plugins/sanity.json)
- [explorer/data/plugins/tldv.json](explorer/data/plugins/tldv.json)
- [explorer/data/plugins/typesafe.json](explorer/data/plugins/typesafe.json)
- [explorer/icons/googledocs.png](explorer/icons/googledocs.png)
- [explorer/icons/netsuite.png](explorer/icons/netsuite.png)
- [explorer/icons/sanity.dark.png](explorer/icons/sanity.dark.png)
- [explorer/icons/sanity.png](explorer/icons/sanity.png)
- [explorer/icons/sanity.svg](explorer/icons/sanity.svg)
- [explorer/icons/servicenow.png](explorer/icons/servicenow.png)
- [explorer/icons/typesafe.png](explorer/icons/typesafe.png)
- [packages/app/package.json](packages/app/package.json)
- [packages/app/src/index.ts](packages/app/src/index.ts)
- [packages/app/tsconfig.build.json](packages/app/tsconfig.build.json)
- [packages/app/tsconfig.json](packages/app/tsconfig.json)
- [packages/app/tsup.config.ts](packages/app/tsup.config.ts)
- [packages/asana/client.ts](packages/asana/client.ts)
- [packages/asana/index.ts](packages/asana/index.ts)
- [packages/workday/plugin-docs.yaml](packages/workday/plugin-docs.yaml)
- [scripts/fetch-plugin-icons.ts](scripts/fetch-plugin-icons.ts)
- [scripts/generate-plugin-docs.ts](scripts/generate-plugin-docs.ts)
- [scripts/plugin-icon-sources/SOURCES.json](scripts/plugin-icon-sources/SOURCES.json)
- [scripts/plugin-icon-sources/sanity.svg](scripts/plugin-icon-sources/sanity.svg)
- [www/next.config.ts](www/next.config.ts)
- [www/package.json](www/package.json)
- [www/public/.well-known/security.txt](www/public/.well-known/security.txt)
- [www/public/backed-by-yc.svg](www/public/backed-by-yc.svg)
- [www/public/llms.txt](www/public/llms.txt)
- [www/public/og-image.png](www/public/og-image.png)
- [www/src/app/layout.tsx](www/src/app/layout.tsx)
- [www/src/app/not-found.tsx](www/src/app/not-found.tsx)
- [www/src/app/page.tsx](www/src/app/page.tsx)
- [www/src/app/privacy-policy/layout.tsx](www/src/app/privacy-policy/layout.tsx)
- [www/src/app/privacy-policy/page.tsx](www/src/app/privacy-policy/page.tsx)
- [www/src/app/robots.ts](www/src/app/robots.ts)
- [www/src/app/security/layout.tsx](www/src/app/security/layout.tsx)
- [www/src/app/security/page.tsx](www/src/app/security/page.tsx)
- [www/src/app/sitemap.ts](www/src/app/sitemap.ts)
- [www/src/app/terms-of-service/layout.tsx](www/src/app/terms-of-service/layout.tsx)
- [www/src/app/terms-of-service/page.tsx](www/src/app/terms-of-service/page.tsx)
- [www/src/components/landing/app-preview/app-window.tsx](www/src/components/landing/app-preview/app-window.tsx)
- [www/src/components/landing/app-preview/desktop-preview.tsx](www/src/components/landing/app-preview/desktop-preview.tsx)
- [www/src/components/landing/app-preview/mac-window-bar.tsx](www/src/components/landing/app-preview/mac-window-bar.tsx)
- [www/src/components/landing/app-preview/preview-layout-context.tsx](www/src/components/landing/app-preview/preview-layout-context.tsx)
- [www/src/components/landing/app-preview/record-navbar.tsx](www/src/components/landing/app-preview/record-navbar.tsx)
- [www/src/components/landing/app-preview/sidebar.tsx](www/src/components/landing/app-preview/sidebar.tsx)
- [www/src/components/landing/app-preview/terminal-window.tsx](www/src/components/landing/app-preview/terminal-window.tsx)
- [www/src/components/landing/data/companies-data.ts](www/src/components/landing/data/companies-data.ts)
- [www/src/components/landing/engineers/engineers-section.tsx](www/src/components/landing/engineers/engineers-section.tsx)
- [www/src/components/landing/faq/faq-section.tsx](www/src/components/landing/faq/faq-section.tsx)
- [www/src/components/landing/footer/site-footer.tsx](www/src/components/landing/footer/site-footer.tsx)
- [www/src/components/landing/hero/hero-app-cta.tsx](www/src/components/landing/hero/hero-app-cta.tsx)
- [www/src/components/landing/hero/hero-background.tsx](www/src/components/landing/hero/hero-background.tsx)
- [www/src/components/landing/hero/landing-hero.tsx](www/src/components/landing/hero/landing-hero.tsx)
- [www/src/components/landing/icons/index.tsx](www/src/components/landing/icons/index.tsx)
- [www/src/components/landing/landing-page.tsx](www/src/components/landing/landing-page.tsx)
- [www/src/components/landing/menu/site-menu.tsx](www/src/components/landing/menu/site-menu.tsx)
- [www/src/components/landing/pricing/enterprise-contact-dialog.tsx](www/src/components/landing/pricing/enterprise-contact-dialog.tsx)
- [www/src/components/landing/problem-statement/problem-statement-section.tsx](www/src/components/landing/problem-statement/problem-statement-section.tsx)
- [www/src/components/landing/solution-framing/solution-framing-section.tsx](www/src/components/landing/solution-framing/solution-framing-section.tsx)
- [www/src/components/landing/theme.css](www/src/components/landing/theme.css)
- [www/src/components/legal/legal-document.tsx](www/src/components/legal/legal-document.tsx)
- [www/src/components/legal/legal-site-layout.tsx](www/src/components/legal/legal-site-layout.tsx)
- [www/src/lib/site-links.ts](www/src/lib/site-links.ts)
- [www/src/server/github-stars.ts](www/src/server/github-stars.ts)

</details>



This page provides a high-level overview of Corsair’s public-facing web surfaces: the documentation site (`docs/`), the plugin explorer catalog and icon generation pipeline (`explorer/`), and the marketing/OSS portal (`www/`). These properties act as the primary touchpoints for developers, AI agents, and prospective users evaluating or deploying Corsair integrations.

For detailed technical breakdowns, see the respective child pages:
- [Docs Content Pipeline](#11.1)
- [Explorer Catalog & Plugin Icon Pipeline](#11.2)
- [www Marketing & OSS Portal](#11.3)

Sources: [docs/app/[[...slug]]/page.tsx:1-20](), [explorer/data/catalog.json:1-10](), [www/package.json:1-10]()

---

## 1. Overview of Public-Facing Surfaces

Corsair maintains three distinct web properties, each targeting a specific phase of the developer journey, from initial discovery on the marketing portal to deep technical implementation via the docs and runtime exploration through the catalog.

```
"Public_Surfaces_Architecture"
```
"Public_Surfaces_Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Marketing & OSS Portal ('www/')"]
        N2["Documentation Site ('docs/')"]
        N3["Plugin Explorer ('explorer/')"]
    end

    subgraph "Code Entity Space"
        C1["LandingPage ('www/src/components/landing/landing-page.tsx')"]
        C2["Fumadocs Engine ('docs/app/[[...slug]]/page.tsx')"]
        C3["Catalog Data ('explorer/data/catalog.json')"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
```
Sources: [www/src/components/landing/landing-page.tsx:1-36](), [docs/app/[[...slug]]/page.tsx:1-20](), [explorer/data/catalog.json:1-10]()

---

## 2. Docs Content Pipeline

The documentation site is a [Next.js](https://nextjs.org/) and [Fumadocs](https://fumadocs.vercel.app/) application located in `docs/`. It structures technical guides, concepts, API references, and MCP framework adapters. MDX files are organized hierarchically, with navigation driven by `docs.json` and automated generation scripts like `scripts/generate-plugin-docs.ts` ensuring that plugin documentation stays synchronized with core introspection data (`core/inspect`) [scripts/generate-plugin-docs.ts:1-35]().

For deep dives into content organization, build validation, `llms.txt` generation, and interactive MDX snippets, see [Docs Content Pipeline](#11.1).

Sources: [scripts/generate-plugin-docs.ts:1-35](), [docs/app/[[...slug]]/page.tsx:1-20]()

---

## 3. Explorer Catalog & Plugin Icon Pipeline

The plugin explorer catalogs over 400 integration packages, making endpoint counts, authentication types, and webhooks searchable. The build process runs `build-explorer-catalog.ts` to aggregate package metadata into `explorer/data/catalog.json` [explorer/data/catalog.json:1-10](). Concurrently, `scripts/fetch-plugin-icons.ts` normalizes brand logos, fetching assets from curated sources, Twenty Icons, or Google favicons, and writing them to `explorer/icons/` alongside `icon-manifest.json` [scripts/fetch-plugin-icons.ts:1-15]().

"Explorer_Pipeline_Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["'Plugin Catalog Data'"]
        N2["'Brand Icon Assets'"]
    end

    subgraph "Code Entity Space"
        C1["catalog.json ('explorer/data/catalog.json')"]
        C2["fetchPluginIcons ('scripts/fetch-plugin-icons.ts')"]
        C3["iconManifest ('explorer/data/icon-manifest.json')"]
    end

    N1 --- C1
    N2 --- C2
    N2 --- C3
```
Sources: [explorer/data/catalog.json:1-10](), [scripts/fetch-plugin-icons.ts:1-15](), [explorer/data/icon-manifest.json:1-10]()

For complete details on catalog generation workflows and image sanitization, see [Explorer Catalog & Plugin Icon Pipeline](#11.2).

---

## 4. www Marketing & OSS Portal

The `www/` directory houses the primary Next.js marketing and open-source portal (`corsair.dev`). It features high-fidelity landing components [www/src/components/landing/hero/landing-hero.tsx:1-83](), dynamic integration pages (`integrations/[slug]`), use-case breakdowns, and pricing structures. It also implements the OSS claim program, Sanity-backed blog integration, and robust SEO helpers (such as JSON-LD metadata and analytics integration) [www/src/app/layout.tsx:1-121]().

For details on component architecture, tRPC routers, Drizzle persistence for claims, and SEO configuration, see [www Marketing & OSS Portal](#11.3).

Sources: [www/src/components/landing/hero/landing-hero.tsx:1-83](), [www/src/app/layout.tsx:1-121]()

---

# Page: Docs Content Pipeline

# Docs Content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/concepts/api.mdx](docs/concepts/api.mdx)
- [docs/concepts/database.mdx](docs/concepts/database.mdx)
- [docs/concepts/hooks.mdx](docs/concepts/hooks.mdx)
- [docs/concepts/integrations.mdx](docs/concepts/integrations.mdx)
- [docs/concepts/multi-tenancy.mdx](docs/concepts/multi-tenancy.mdx)
- [docs/concepts/permissions.mdx](docs/concepts/permissions.mdx)
- [docs/concepts/webhooks.mdx](docs/concepts/webhooks.mdx)
- [docs/guides/create-your-own-plugin.mdx](docs/guides/create-your-own-plugin.mdx)
- [docs/guides/dashboard.mdx](docs/guides/dashboard.mdx)
- [docs/mcp-adapters/claude-sdk.mdx](docs/mcp-adapters/claude-sdk.mdx)
- [docs/mcp-adapters/mcp-adapters.mdx](docs/mcp-adapters/mcp-adapters.mdx)
- [docs/mcp-adapters/vercel-ai.mdx](docs/mcp-adapters/vercel-ai.mdx)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/agentql/api.mdx](docs/plugins/agentql/api.mdx)
- [docs/plugins/agentql/database.mdx](docs/plugins/agentql/database.mdx)
- [docs/plugins/agentql/overview.mdx](docs/plugins/agentql/overview.mdx)
- [docs/plugins/ahrefs/api.mdx](docs/plugins/ahrefs/api.mdx)
- [docs/plugins/ahrefs/database.mdx](docs/plugins/ahrefs/database.mdx)
- [docs/plugins/ahrefs/overview.mdx](docs/plugins/ahrefs/overview.mdx)
- [docs/plugins/airtable/api.mdx](docs/plugins/airtable/api.mdx)
- [docs/plugins/airtable/overview.mdx](docs/plugins/airtable/overview.mdx)
- [docs/plugins/algolia/api.mdx](docs/plugins/algolia/api.mdx)
- [docs/plugins/benchmarkemail/api.mdx](docs/plugins/benchmarkemail/api.mdx)
- [docs/plugins/benchmarkemail/database.mdx](docs/plugins/benchmarkemail/database.mdx)
- [docs/plugins/benchmarkemail/overview.mdx](docs/plugins/benchmarkemail/overview.mdx)
- [docs/plugins/benzinga/api.mdx](docs/plugins/benzinga/api.mdx)
- [docs/plugins/betterstack/api.mdx](docs/plugins/betterstack/api.mdx)
- [docs/plugins/boldsign/api.mdx](docs/plugins/boldsign/api.mdx)
- [docs/plugins/boldsign/database.mdx](docs/plugins/boldsign/database.mdx)
- [docs/plugins/boldsign/overview.mdx](docs/plugins/boldsign/overview.mdx)
- [docs/plugins/bonsai/overview.mdx](docs/plugins/bonsai/overview.mdx)
- [docs/plugins/borneo/api.mdx](docs/plugins/borneo/api.mdx)
- [docs/plugins/borneo/database.mdx](docs/plugins/borneo/database.mdx)
- [docs/plugins/claidai/api.mdx](docs/plugins/claidai/api.mdx)
- [docs/plugins/coassemble/api.mdx](docs/plugins/coassemble/api.mdx)
- [docs/plugins/coassemble/database.mdx](docs/plugins/coassemble/database.mdx)
- [docs/plugins/coassemble/overview.mdx](docs/plugins/coassemble/overview.mdx)
- [docs/plugins/cosmic/api.mdx](docs/plugins/cosmic/api.mdx)
- [docs/plugins/cosmic/database.mdx](docs/plugins/cosmic/database.mdx)
- [docs/plugins/cosmic/overview.mdx](docs/plugins/cosmic/overview.mdx)
- [docs/plugins/emelia/api.mdx](docs/plugins/emelia/api.mdx)
- [docs/plugins/emelia/database.mdx](docs/plugins/emelia/database.mdx)
- [docs/plugins/emelia/overview.mdx](docs/plugins/emelia/overview.mdx)
- [docs/plugins/enginemailer/api.mdx](docs/plugins/enginemailer/api.mdx)
- [docs/plugins/enginemailer/database.mdx](docs/plugins/enginemailer/database.mdx)
- [docs/plugins/enginemailer/overview.mdx](docs/plugins/enginemailer/overview.mdx)
- [docs/plugins/excel/overview.mdx](docs/plugins/excel/overview.mdx)
- [docs/plugins/github/api.mdx](docs/plugins/github/api.mdx)
- [docs/plugins/github/database.mdx](docs/plugins/github/database.mdx)
- [docs/plugins/github/overview.mdx](docs/plugins/github/overview.mdx)
- [docs/plugins/github/webhooks.mdx](docs/plugins/github/webhooks.mdx)
- [docs/plugins/googledrive/overview.mdx](docs/plugins/googledrive/overview.mdx)
- [docs/plugins/googledrive/webhooks.mdx](docs/plugins/googledrive/webhooks.mdx)
- [docs/plugins/here/api.mdx](docs/plugins/here/api.mdx)
- [docs/plugins/linkedin/api.mdx](docs/plugins/linkedin/api.mdx)
- [docs/plugins/runpod/api.mdx](docs/plugins/runpod/api.mdx)
- [docs/plugins/sapsuccessfactors/api.mdx](docs/plugins/sapsuccessfactors/api.mdx)
- [docs/plugins/semanticscholar/api.mdx](docs/plugins/semanticscholar/api.mdx)
- [docs/plugins/semanticscholar/database.mdx](docs/plugins/semanticscholar/database.mdx)
- [docs/plugins/semanticscholar/overview.mdx](docs/plugins/semanticscholar/overview.mdx)
- [docs/plugins/studiobyai21labs/api.mdx](docs/plugins/studiobyai21labs/api.mdx)
- [docs/plugins/studiobyai21labs/database.mdx](docs/plugins/studiobyai21labs/database.mdx)
- [docs/plugins/studiobyai21labs/overview.mdx](docs/plugins/studiobyai21labs/overview.mdx)
- [docs/plugins/surf/api.mdx](docs/plugins/surf/api.mdx)
- [docs/plugins/ticketmaster/api.mdx](docs/plugins/ticketmaster/api.mdx)
- [docs/plugins/ticketmaster/database.mdx](docs/plugins/ticketmaster/database.mdx)
- [docs/plugins/ticketmaster/overview.mdx](docs/plugins/ticketmaster/overview.mdx)
- [docs/plugins/workday/overview.mdx](docs/plugins/workday/overview.mdx)
- [docs/snippets/windows-shell.mdx](docs/snippets/windows-shell.mdx)
- [packages/airtable/plugin-docs.yaml](packages/airtable/plugin-docs.yaml)
- [packages/app/package.json](packages/app/package.json)
- [packages/app/src/index.ts](packages/app/src/index.ts)
- [packages/app/tsconfig.build.json](packages/app/tsconfig.build.json)
- [packages/app/tsconfig.json](packages/app/tsconfig.json)
- [packages/app/tsup.config.ts](packages/app/tsup.config.ts)
- [packages/asana/client.ts](packages/asana/client.ts)
- [packages/asana/index.ts](packages/asana/index.ts)
- [packages/boldsign/plugin-docs.yaml](packages/boldsign/plugin-docs.yaml)
- [packages/bonsai/plugin-docs.yaml](packages/bonsai/plugin-docs.yaml)
- [packages/coassemble/plugin-docs.yaml](packages/coassemble/plugin-docs.yaml)
- [packages/enginemailer/plugin-docs.yaml](packages/enginemailer/plugin-docs.yaml)
- [packages/github/plugin-docs.yaml](packages/github/plugin-docs.yaml)
- [packages/googledrive/plugin-docs.yaml](packages/googledrive/plugin-docs.yaml)
- [packages/semanticscholar/plugin-docs.yaml](packages/semanticscholar/plugin-docs.yaml)
- [packages/studiobyai21labs/plugin-docs.yaml](packages/studiobyai21labs/plugin-docs.yaml)
- [packages/ticketmaster/README.md](packages/ticketmaster/README.md)
- [packages/ticketmaster/plugin-docs.yaml](packages/ticketmaster/plugin-docs.yaml)
- [packages/workday/plugin-docs.yaml](packages/workday/plugin-docs.yaml)
- [scripts/generate-plugin-docs.ts](scripts/generate-plugin-docs.ts)
- [www/next.config.ts](www/next.config.ts)

</details>



The Corsair documentation pipeline manages the compilation, generation, validation, and serving of technical documentation across concepts, frameworks, hub guides, management APIs, MCP adapters, and 400+ plugin references. This pipeline ensures that TypeScript schemas, plugin endpoints, and database models stay synchronized with published MDX content.

---

## 1. Docs MDX Structure & Categories

The documentation source resides in the `docs/` directory and is structured into logical categories. Each category maps to specific aspects of the Corsair platform:

- `docs/concepts/`: Core architectural concepts (database, auth, permissions, integrations, webhooks).
- `docs/frameworks/`: Integration guides for web frameworks (Next.js, Express, Hono, Fastify).
- `docs/hub/`: Hosted Hub plane guides, signed tunnel envelopes, and managed OAuth setup.
- `docs/management/`: Management API operations and connect flows.
- `docs/mcp-adapters/`: Exposing operations via MCP servers and framework adapters (Mastra, LangChain, Vercel AI).
- `docs/plugins/<plugin>/`: Standardized four-page reference layout for each plugin [docs/plugins/README.md:1-19]().

Each plugin documentation package follows a strict four-page standard:
1. `overview.mdx`: Hub orientation, setup steps, authentication types, and example calls [docs/plugins/README.md:15]().
2. `api.mdx`: Deterministic reference of all HTTP-backed operations exposed via `corsair.<plugin>.api.<group>.<method>()` [docs/plugins/README.md:16]().
3. `webhooks.mdx`: Event verification, routing, and handler typing [docs/plugins/README.md:17]().
4. `database.mdx`: Synced entities, schema definitions, and local cache query APIs [docs/plugins/README.md:18]().

```mermaid
graph TD
    DocsRoot["docs/"] --> Concepts["concepts/"]
    DocsRoot --> Frameworks["frameworks/"]
    DocsRoot --> Hub["hub/"]
    DocsRoot --> Management["management/"]
    DocsRoot --> McpAdapters["mcp-adapters/"]
    DocsRoot --> Plugins["plugins/<plugin>/"]
    
    Plugins --> Overview["overview.mdx"]
    Plugins --> ApiRef["api.mdx"]
    Plugins --> WebhooksRef["webhooks.mdx"]
    Plugins --> DbRef["database.mdx"]

    subgraph "Code Entity Space"
        Overview
        ApiRef
        WebhooksRef
        DbRef
    end
```
**Sources:** [docs/plugins/README.md:1-20](), [docs/concepts/database.mdx:1-12]()

---

## 2. Navigation and `docs.json`

Navigation and sidebar ordering across the documentation site are governed by metadata configurations such as `docs.json` and layout files. These files define group separators, collapsible folders, and page ordering.

### Sidebar Tree Mapping
The documentation layout translates JSON/YAML navigation definitions into tree nodes rendered by UI layout components:
- **Folders**: Collapsible containers holding related documentation pages.
- **Pages**: Leaf nodes linking directly to compiled MDX files.
- **Separators**: Non-clickable category headers.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Config["docs.json / Layout Definition"]
    end

    subgraph "Code Entity Space"
        Parser["Sidebar Tree Builder"]
        Renderer["DocsLayout Component"]
    end

    Config --> Parser
    Parser --> Renderer
```
**Sources:** [docs/plugins/README.md:1-30]()

---

## 3. Plugin Documentation Generation (`generate-plugin-docs.ts`)

Plugin reference pages under `docs/plugins/<pluginId>/` are automatically generated using `scripts/generate-plugin-docs.ts`. This script leverages `introspectPluginForDocs` from `packages/corsair/core/inspect/index.ts` to inspect plugin structures at runtime [scripts/generate-plugin-docs.ts:1-34]().

### Generator Workflow & YAML Overrides
Optional per-plugin configuration files (`plugin-docs.yaml`) supply display copy, an overview capability summary, recommended authentication types, and example calls [scripts/generate-plugin-docs.ts:5-88](). 

The generator validates YAML overrides against introspected plugin metadata (such as paths, argument keys/types, and webhook routes). Mismatches fail the generation run [scripts/generate-plugin-docs.ts:8-10].

```mermaid
graph TD
    Script["scripts/generate-plugin-docs.ts"] --> Introspect["introspectPluginForDocs()"]
    Script --> Yaml["plugin-docs.yaml"]
    Introspect --> Validate["Validate Paths & Schemas"]
    Yaml --> Validate
    Validate --> Output["docs/plugins/<plugin>/api.mdx"]

    subgraph "Code Entity Space"
        Script
        Introspect
        Validate
    end
```
**Sources:** [scripts/generate-plugin-docs.ts:1-135](), [packages/enginemailer/plugin-docs.yaml:1-36]()

---

## 4. Doc Requirement Checks and Linting

To maintain documentation integrity across 400+ plugins, build scripts and CI pipelines perform strict validation checks:
- **Schema Parity**: Ensures every method exposed in `corsair.<plugin>.api` has a corresponding entry in `api.mdx`.
- **Type Safety**: Verifies that input and output argument structures match Zod schemas introspected from plugin definitions.
- **Frontmatter Validation**: Checks required frontmatter fields (`title`, `description`) across all MDX documents [docs/plugins/ticketmaster/overview.mdx:1-4]().

```mermaid
graph TD
    CI["CI Pipeline / PR Check"] --> Scan["Scan docs/plugins/"]
    Scan --> CheckSchema["Verify Zod Schema Parity"]
    Scan --> CheckFrontmatter["Validate MDX Frontmatter"]
    CheckSchema --> Report["Report Mismatches / Fail Build"]
    CheckFrontmatter --> Report

    subgraph "Code Entity Space"
        Scan
        CheckSchema
        CheckFrontmatter
    end
```
**Sources:** [scripts/generate-plugin-docs.ts:1-50](), [docs/plugins/ticketmaster/overview.mdx:1-10]()

---

## 5. `llms.txt` and Snippets

To support AI assistants and LLM integration workflows, the pipeline compiles specialized context files and reusable MDX snippets.

### Reusable Snippets
Common platform behaviors—such as OS-specific shell commands for database migrations—are extracted into modular MDX snippets located in `docs/snippets/` [docs/concepts/database.mdx:6](). For instance, `windows-shell.mdx` provides PowerShell alternatives for SQLite and PostgreSQL migrations [docs/concepts/database.mdx:161-167]().

### `llms.txt` Generation
The pipeline aggregates key architectural guides, API patterns, and core concepts into flat text files (`llms.txt`) to provide LLM agents with deterministic context regarding Corsair's factory patterns (`createCorsair()`), multi-tenancy scoping (`withTenant()`), and envelope encryption (KEK/DEK).

```mermaid
graph LR
    subgraph "Natural Language Space"
        MDXSources["Core MDX Files"]
        Snippets["docs/snippets/*.mdx"]
    end

    subgraph "Code Entity Space"
        Compiler["Build Pipeline"]
        LLMsTxt["llms.txt Output"]
    end

    MDXSources --> Compiler
    Snippets --> Compiler
    Compiler --> LLMsTxt
```
**Sources:** [docs/concepts/database.mdx:1-10](), [docs/snippets/windows-shell.mdx:1-10]()

---

# Page: Explorer Catalog & Plugin Icon Pipeline

# Explorer Catalog & Plugin Icon Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/catalog-bot.yml](.github/workflows/catalog-bot.yml)
- [.github/workflows/catalog-hub-sync.yml](.github/workflows/catalog-hub-sync.yml)
- [docs/adapters/react.mdx](docs/adapters/react.mdx)
- [docs/concepts/error-handling.mdx](docs/concepts/error-handling.mdx)
- [explorer/README.md](explorer/README.md)
- [explorer/data/catalog.json](explorer/data/catalog.json)
- [explorer/data/icon-manifest.json](explorer/data/icon-manifest.json)
- [explorer/data/plugins/bonsai.json](explorer/data/plugins/bonsai.json)
- [explorer/data/plugins/elevenlabs.json](explorer/data/plugins/elevenlabs.json)
- [explorer/data/plugins/fal.json](explorer/data/plugins/fal.json)
- [explorer/data/plugins/followupboss.json](explorer/data/plugins/followupboss.json)
- [explorer/data/plugins/higgsfield.json](explorer/data/plugins/higgsfield.json)
- [explorer/data/plugins/inboxkit.json](explorer/data/plugins/inboxkit.json)
- [explorer/data/plugins/netsuite.json](explorer/data/plugins/netsuite.json)
- [explorer/data/plugins/salesflare.json](explorer/data/plugins/salesflare.json)
- [explorer/data/plugins/sanity.json](explorer/data/plugins/sanity.json)
- [explorer/data/plugins/studiobyai21labs.json](explorer/data/plugins/studiobyai21labs.json)
- [explorer/data/plugins/timely.json](explorer/data/plugins/timely.json)
- [explorer/data/plugins/tldv.json](explorer/data/plugins/tldv.json)
- [explorer/data/plugins/typesafe.json](explorer/data/plugins/typesafe.json)
- [explorer/icons/apollo.png](explorer/icons/apollo.png)
- [explorer/icons/contextdev.png](explorer/icons/contextdev.png)
- [explorer/icons/elevenlabs.png](explorer/icons/elevenlabs.png)
- [explorer/icons/elevenlabs.svg](explorer/icons/elevenlabs.svg)
- [explorer/icons/fal.png](explorer/icons/fal.png)
- [explorer/icons/followupboss.png](explorer/icons/followupboss.png)
- [explorer/icons/googledocs.png](explorer/icons/googledocs.png)
- [explorer/icons/higgsfield.png](explorer/icons/higgsfield.png)
- [explorer/icons/inboxkit.dark.png](explorer/icons/inboxkit.dark.png)
- [explorer/icons/inboxkit.png](explorer/icons/inboxkit.png)
- [explorer/icons/netsuite.png](explorer/icons/netsuite.png)
- [explorer/icons/reducto.png](explorer/icons/reducto.png)
- [explorer/icons/salesflare.png](explorer/icons/salesflare.png)
- [explorer/icons/sanity.dark.png](explorer/icons/sanity.dark.png)
- [explorer/icons/sanity.png](explorer/icons/sanity.png)
- [explorer/icons/sanity.svg](explorer/icons/sanity.svg)
- [explorer/icons/servicenow.png](explorer/icons/servicenow.png)
- [explorer/icons/timely.png](explorer/icons/timely.png)
- [explorer/icons/typesafe.png](explorer/icons/typesafe.png)
- [explorer/package.json](explorer/package.json)
- [explorer/pnpm-lock.yaml](explorer/pnpm-lock.yaml)
- [explorer/pnpm-workspace.yaml](explorer/pnpm-workspace.yaml)
- [explorer/src/catalog.ts](explorer/src/catalog.ts)
- [explorer/src/cli.ts](explorer/src/cli.ts)
- [explorer/src/index.ts](explorer/src/index.ts)
- [explorer/src/server.ts](explorer/src/server.ts)
- [explorer/src/types.ts](explorer/src/types.ts)
- [explorer/tsconfig.build.json](explorer/tsconfig.build.json)
- [packages/corsair/client/react/connect-controller.ts](packages/corsair/client/react/connect-controller.ts)
- [packages/corsair/client/react/connect-overlay.tsx](packages/corsair/client/react/connect-overlay.tsx)
- [packages/corsair/client/react/corsair-mark.ts](packages/corsair/client/react/corsair-mark.ts)
- [packages/corsair/client/react/plugin-icon.tsx](packages/corsair/client/react/plugin-icon.tsx)
- [packages/corsair/core/inspect/index.ts](packages/corsair/core/inspect/index.ts)
- [packages/corsair/tests/inspect-job-meta.test.ts](packages/corsair/tests/inspect-job-meta.test.ts)
- [packages/corsair/tests/plugin-icon.test.ts](packages/corsair/tests/plugin-icon.test.ts)
- [packages/googledocs/plugin-docs.yaml](packages/googledocs/plugin-docs.yaml)
- [packages/mcp/src/core/adapters.ts](packages/mcp/src/core/adapters.ts)
- [packages/mcp/src/core/tools.ts](packages/mcp/src/core/tools.ts)
- [scripts/build-explorer-catalog.ts](scripts/build-explorer-catalog.ts)
- [scripts/bump-updated-package-patches.mjs](scripts/bump-updated-package-patches.mjs)
- [scripts/catalog-bot.mjs](scripts/catalog-bot.mjs)
- [scripts/catalog-bot.test.mjs](scripts/catalog-bot.test.mjs)
- [scripts/fetch-plugin-icons.ts](scripts/fetch-plugin-icons.ts)
- [scripts/import-plugin-icon.ts](scripts/import-plugin-icon.ts)
- [scripts/plugin-icon-domains.ts](scripts/plugin-icon-domains.ts)
- [scripts/plugin-icon-sources/README.md](scripts/plugin-icon-sources/README.md)
- [scripts/plugin-icon-sources/SOURCES.json](scripts/plugin-icon-sources/SOURCES.json)
- [scripts/plugin-icon-sources/sanity.svg](scripts/plugin-icon-sources/sanity.svg)

</details>



## Purpose and Scope

The Explorer Catalog & Plugin Icon Pipeline bridges the monorepo's internal plugin implementations with the standalone public Explorer interface (`explorer/`). It systematically discovers every `@corsair-dev/*` plugin, introspects its Zod-validated endpoint trees, aggregates auth types and method counts, and outputs static JSON artifacts (`explorer/data/catalog.json` and `explorer/data/plugins/*.json`). In parallel, the icon pipeline normalizes brand imagery—consuming curated SVGs or fetching, tracing, and adjusting raster icons via `sharp`—to maintain `explorer/data/icon-manifest.json` and the `explorer/icons/` asset directory.

Sources: [scripts/build-explorer-catalog.ts:1-20](), [scripts/fetch-plugin-icons.ts:1-17]()

---

## 1. Explorer Catalog Architecture & Data Artifacts

The Explorer catalog relies on pre-rendered static assets stored under `explorer/data/`. This decoupled architecture ensures that the public-facing Explorer web application can load instantly without executing Node.js integration plugins at runtime.

### Catalog Index (`catalog.json`)
`explorer/data/catalog.json` contains a global summary of the entire Corsair plugin ecosystem. It tracks metadata for every registered plugin, including its identifier, display name, description, npm package name, supported auth types, default auth type, and operational counts (API endpoints, webhooks, and DB entities) [explorer/data/catalog.json:1-35].

### Per-Plugin Specs (`plugins/*.json`)
Detailed operational manifests are stored in `explorer/data/plugins/<plugin-id>.json`. Each file contains the full schema definitions for a single plugin, including auth configuration requirements and a complete list of API endpoints with nested Zod-derived input and output fields, risk levels, and short paths [explorer/data/plugins/tldv.json:1-64].

```mermaid
graph TD
    sub5["Plugin Monorepo Packages"]:::code
    sub5 -->|"discoverPluginPackageDirs()"| nodeA[scripts/build-explorer-catalog.ts]:::code
    nodeA -->|"introspectPluginForDocs()"| nodeB[packages/corsair/core/inspect/index.ts]:::code
    nodeB -->|"Serializes Metadata"| nodeC["explorer/data/catalog.json"]:::code
    nodeB -->|"Serializes Endpoints"| nodeD["explorer/data/plugins/*.json"]:::code
    
    classDef code font-family:monospace;
```
*Figure 1: Catalog Build Data Flow bridging core inspection logic to static explorer json outputs.*

Sources: [explorer/data/catalog.json:1-35](), [explorer/data/plugins/tldv.json:1-64](), [scripts/build-explorer-catalog.ts:1-48]()

---

## 2. Catalog Build Pipeline (`build-explorer-catalog.ts`)

The build pipeline is implemented in `scripts/build-explorer-catalog.ts`. It acts as the singular translation layer between the workspace monorepo and the external `explorer/` workspace.

### Discovery & Introspection Routine
1. **Directory Scanning**: `discoverPluginPackageDirs()` scans `packages/` for directories containing `package.json` and `index.ts`, filtering out non-plugin packages such as `cli`, `mcp`, `ui`, and `studio` [scripts/build-explorer-catalog.ts:51-118].
2. **Metadata Resolution**: It extracts display copy and branding metadata (`displayName`, `description`, `domain`) from `packages/<plugin>/plugin-docs.yaml`, falling back to `package.json` descriptions and auto-generated title-casing if necessary [scripts/build-explorer-catalog.ts:121-163].
3. **Core Introspection**: It imports the plugin factory and calls `introspectPluginForDocs()` from `packages/corsair/core/inspect/index.ts` to evaluate the endpoint hierarchy [scripts/build-explorer-catalog.ts:33-48].
4. **Output Serialization**: The script writes out `catalog.json` and individual plugin JSON files into `explorer/data/plugins/` [scripts/build-explorer-catalog.ts:1-19].

Sources: [scripts/build-explorer-catalog.ts:51-163]()

---

## 3. Catalog Bot Workflows & Automation

Catalog freshness is maintained continuously via GitHub Actions and helper automation scripts.

### Workflow Orchestration (`catalog-bot.yml`)
The workflow `.github/workflows/catalog-bot.yml` listens for pushes to `main` that modify plugin packages or explorer source code, as well as running on a daily schedule (`cron: '23 5 * * *'`) [.github/workflows/catalog-bot.yml:8-24]. 

### Execution Steps
1. **Dependency Setup**: Installs monorepo workspace dependencies via `pnpm install` [.github/workflows/catalog-bot.yml:66-68].
2. **Catalog Generation**: Executes `node scripts/catalog-bot.mjs build` to construct a catalog update plan into temporary storage [.github/workflows/catalog-bot.yml:69-71].
3. **Icon Verification**: Runs `node scripts/catalog-bot.mjs icons` to fetch and validate branding icons for any newly added plugins [.github/workflows/catalog-bot.yml:92-95].
4. **PR Management**: Authenticates via a dedicated GitHub App (`corsair-releases[bot]`) to open or update an automated pull request targeting `bot/catalog` [.github/workflows/catalog-bot.yml:100-128].

```mermaid
graph TD
    gitPush["GitHub Push Event / Schedule"] --> wf[".github/workflows/catalog-bot.yml"]:::code
    wf -->|"pnpm install"| stepBuild["node scripts/catalog-bot.mjs build"]:::code
    stepBuild -->|"Generate Plan"| stepIcons["node scripts/catalog-bot.mjs icons"]:::code
    stepIcons -->|"Fetch & Normalize Icons"| stepPublish["node scripts/catalog-bot.mjs publish"]:::code
    stepPublish -->|"Open/Update PR"| gitPR["bot/catalog Pull Request"]

    classDef code font-family:monospace;
```
*Figure 2: Catalog Bot automated workflow sequence for generating and publishing catalog revisions.*

Sources: [.github/workflows/catalog-bot.yml:1-127]()

---

## 4. Plugin Icon Pipeline & Normalization

Brand icons for plugins are managed through `scripts/fetch-plugin-icons.ts`, supporting curated manual sources, automated domain resolution, and advanced image normalization via `sharp`.

### Icon Sources and Manifest (`icon-manifest.json`)
The resulting asset states are tracked in `explorer/data/icon-manifest.json`, which details successful/failed fetches, sizes, formats, and domain associations [explorer/icons/icon-manifest.json:1-10]. Icons are resolved via a priority ladder:
1. **Curated SVGs**: Manually reviewed and cleaned SVGs stored under `scripts/plugin-icon-sources/<id>.svg` take top priority [scripts/fetch-plugin-icons.ts:5-8].
2. **URL Overrides**: Hand-picked raster URLs defined in `PLUGIN_ICON_URL_OVERRIDES` [scripts/fetch-plugin-icons.ts:148-181].
3. **Primary / Fallback Networks**: Fetched from `https://twenty-icons.com` or Google's favicon service (`https://www.google.com/s2/favicons`) using hostnames resolved by `scripts/plugin-icon-domains.ts` [scripts/fetch-plugin-icons.ts:33-48, scripts/plugin-icon-domains.ts:142-149].

### Image Normalization & Sharp Pipeline
To prevent visual layout degradation on transparent or dark surfaces, the pipeline applies programmatic normalization rules:
* **Light Tile Padding (`onLightTile`)**: Trims transparent margins, scales the mark down to fit within a `200px` boundary, and centers it onto an opaque `256px` white tile for dark-vanishing or low-contrast icons [scripts/fetch-plugin-icons.ts:79-98].
* **Edge Clearing (`clearEdgeWhite`)**: For icons presented on hard white squares that clash with dark themes, `clearEdgeWhite()` performs a flood-fill algorithm across alpha channels to render background white pixels transparent while preserving interior white details [scripts/fetch-plugin-icons.ts:105-141].

Sources: [explorer/data/icon-manifest.json:1-10](), [scripts/fetch-plugin-icons.ts:1-181](), [scripts/plugin-icon-domains.ts:142-149]()

---

# Page: www Marketing & OSS Portal

# www Marketing & OSS Portal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [www/.gitignore](www/.gitignore)
- [www/README.md](www/README.md)
- [www/components.json](www/components.json)
- [www/drizzle/meta/_journal.json](www/drizzle/meta/_journal.json)
- [www/instrumentation-client.ts](www/instrumentation-client.ts)
- [www/next-env.d.ts](www/next-env.d.ts)
- [www/package.json](www/package.json)
- [www/postcss.config.mjs](www/postcss.config.mjs)
- [www/public/.well-known/security.txt](www/public/.well-known/security.txt)
- [www/public/backed-by-yc.svg](www/public/backed-by-yc.svg)
- [www/public/blog/anthropic-introduces-claude-fable-5/corsair-integrations.png](www/public/blog/anthropic-introduces-claude-fable-5/corsair-integrations.png)
- [www/public/blog/anthropic-introduces-claude-fable-5/fable-5-overview.png](www/public/blog/anthropic-introduces-claude-fable-5/fable-5-overview.png)
- [www/public/blog/anthropic-introduces-claude-fable-5/hero.png](www/public/blog/anthropic-introduces-claude-fable-5/hero.png)
- [www/public/blog/anthropic-introduces-claude-fable-5/minecraft-demo.png](www/public/blog/anthropic-introduces-claude-fable-5/minecraft-demo.png)
- [www/public/clients/chatgpt.svg](www/public/clients/chatgpt.svg)
- [www/public/clients/claude.svg](www/public/clients/claude.svg)
- [www/public/clients/cursor-light.svg](www/public/clients/cursor-light.svg)
- [www/public/clients/grok.svg](www/public/clients/grok.svg)
- [www/public/llms.txt](www/public/llms.txt)
- [www/public/og-image.png](www/public/og-image.png)
- [www/sanity/schemaTypes/post.ts](www/sanity/schemaTypes/post.ts)
- [www/src/app/api/lug-handle/route.ts](www/src/app/api/lug-handle/route.ts)
- [www/src/app/api/webhooks/route.ts](www/src/app/api/webhooks/route.ts)
- [www/src/app/blog/[slug]/page.tsx](www/src/app/blog/[slug]/page.tsx)
- [www/src/app/blog/layout.tsx](www/src/app/blog/layout.tsx)
- [www/src/app/blog/page.tsx](www/src/app/blog/page.tsx)
- [www/src/app/global-error.tsx](www/src/app/global-error.tsx)
- [www/src/app/globals.css](www/src/app/globals.css)
- [www/src/app/integrations/[slug]/page.tsx](www/src/app/integrations/[slug]/page.tsx)
- [www/src/app/layout.tsx](www/src/app/layout.tsx)
- [www/src/app/not-found.tsx](www/src/app/not-found.tsx)
- [www/src/app/oss/[slug]/integration-claim-callout.tsx](www/src/app/oss/[slug]/integration-claim-callout.tsx)
- [www/src/app/oss/[slug]/integration-detail-sections.tsx](www/src/app/oss/[slug]/integration-detail-sections.tsx)
- [www/src/app/oss/[slug]/integration-detail-sidebar.tsx](www/src/app/oss/[slug]/integration-detail-sidebar.tsx)
- [www/src/app/oss/[slug]/integration-urls-form.tsx](www/src/app/oss/[slug]/integration-urls-form.tsx)
- [www/src/app/oss/[slug]/page.tsx](www/src/app/oss/[slug]/page.tsx)
- [www/src/app/oss/admin/admin-review-queue.tsx](www/src/app/oss/admin/admin-review-queue.tsx)
- [www/src/app/oss/admin/layout.tsx](www/src/app/oss/admin/layout.tsx)
- [www/src/app/oss/claim-integration-button.tsx](www/src/app/oss/claim-integration-button.tsx)
- [www/src/app/oss/connect-accounts-callout.tsx](www/src/app/oss/connect-accounts-callout.tsx)
- [www/src/app/oss/contributor-profile.tsx](www/src/app/oss/contributor-profile.tsx)
- [www/src/app/oss/github-username-callout.tsx](www/src/app/oss/github-username-callout.tsx)
- [www/src/app/oss/how-it-works.tsx](www/src/app/oss/how-it-works.tsx)
- [www/src/app/oss/integration-card.tsx](www/src/app/oss/integration-card.tsx)
- [www/src/app/oss/integration-reward-display.tsx](www/src/app/oss/integration-reward-display.tsx)
- [www/src/app/oss/integration-status-badge.tsx](www/src/app/oss/integration-status-badge.tsx)
- [www/src/app/oss/integration-tag-filter.tsx](www/src/app/oss/integration-tag-filter.tsx)
- [www/src/app/oss/layout.tsx](www/src/app/oss/layout.tsx)
- [www/src/app/oss/mark-finished-button.tsx](www/src/app/oss/mark-finished-button.tsx)
- [www/src/app/oss/oauth-error-messages.test.ts](www/src/app/oss/oauth-error-messages.test.ts)
- [www/src/app/oss/oauth-error-messages.ts](www/src/app/oss/oauth-error-messages.ts)
- [www/src/app/oss/oss-bar-auth.tsx](www/src/app/oss/oss-bar-auth.tsx)
- [www/src/app/oss/oss-hero.tsx](www/src/app/oss/oss-hero.tsx)
- [www/src/app/oss/oss-integrations-shell.tsx](www/src/app/oss/oss-integrations-shell.tsx)
- [www/src/app/oss/oss-sections.tsx](www/src/app/oss/oss-sections.tsx)
- [www/src/app/oss/oss-skeletons.tsx](www/src/app/oss/oss-skeletons.tsx)
- [www/src/app/oss/oss-url.ts](www/src/app/oss/oss-url.ts)
- [www/src/app/oss/page.tsx](www/src/app/oss/page.tsx)
- [www/src/app/oss/sign-in/sign-in-form.tsx](www/src/app/oss/sign-in/sign-in-form.tsx)
- [www/src/app/oss/unclaim-integration-button.tsx](www/src/app/oss/unclaim-integration-button.tsx)
- [www/src/app/page.tsx](www/src/app/page.tsx)
- [www/src/app/privacy-policy/layout.tsx](www/src/app/privacy-policy/layout.tsx)
- [www/src/app/privacy-policy/page.tsx](www/src/app/privacy-policy/page.tsx)
- [www/src/app/robots.ts](www/src/app/robots.ts)
- [www/src/app/security/layout.tsx](www/src/app/security/layout.tsx)
- [www/src/app/security/page.tsx](www/src/app/security/page.tsx)
- [www/src/app/sitemap.ts](www/src/app/sitemap.ts)
- [www/src/app/terms-of-service/layout.tsx](www/src/app/terms-of-service/layout.tsx)
- [www/src/app/terms-of-service/page.tsx](www/src/app/terms-of-service/page.tsx)
- [www/src/app/use-cases/[slug]/page.tsx](www/src/app/use-cases/[slug]/page.tsx)
- [www/src/app/use-cases/layout.tsx](www/src/app/use-cases/layout.tsx)
- [www/src/app/use-cases/page.tsx](www/src/app/use-cases/page.tsx)
- [www/src/components/blog/article-card.tsx](www/src/components/blog/article-card.tsx)
- [www/src/components/blog/blog-code-block.test.ts](www/src/components/blog/blog-code-block.test.ts)
- [www/src/components/blog/blog-code-block.tsx](www/src/components/blog/blog-code-block.tsx)
- [www/src/components/blog/blog-prose.tsx](www/src/components/blog/blog-prose.tsx)
- [www/src/components/blog/portable-text-components.tsx](www/src/components/blog/portable-text-components.tsx)
- [www/src/components/integrations/detail/client-setup-tabs.tsx](www/src/components/integrations/detail/client-setup-tabs.tsx)
- [www/src/components/integrations/detail/integration-detail-hero.tsx](www/src/components/integrations/detail/integration-detail-hero.tsx)
- [www/src/components/integrations/detail/integration-detail-page.tsx](www/src/components/integrations/detail/integration-detail-page.tsx)
- [www/src/components/integrations/detail/integration-hub-cta.tsx](www/src/components/integrations/detail/integration-hub-cta.tsx)
- [www/src/components/integrations/detail/integration-hub-links.test.ts](www/src/components/integrations/detail/integration-hub-links.test.ts)
- [www/src/components/integrations/detail/integration-mcp-setup.tsx](www/src/components/integrations/detail/integration-mcp-setup.tsx)
- [www/src/components/landing/agent-roles/agent-chat-window.tsx](www/src/components/landing/agent-roles/agent-chat-window.tsx)
- [www/src/components/landing/agent-roles/agent-clients.ts](www/src/components/landing/agent-roles/agent-clients.ts)
- [www/src/components/landing/agent-roles/agent-roles-section.tsx](www/src/components/landing/agent-roles/agent-roles-section.tsx)
- [www/src/components/landing/app-preview/app-window.tsx](www/src/components/landing/app-preview/app-window.tsx)
- [www/src/components/landing/app-preview/desktop-preview.tsx](www/src/components/landing/app-preview/desktop-preview.tsx)
- [www/src/components/landing/app-preview/mac-window-bar.tsx](www/src/components/landing/app-preview/mac-window-bar.tsx)
- [www/src/components/landing/app-preview/preview-layout-context.tsx](www/src/components/landing/app-preview/preview-layout-context.tsx)
- [www/src/components/landing/app-preview/record-navbar.tsx](www/src/components/landing/app-preview/record-navbar.tsx)
- [www/src/components/landing/app-preview/sidebar.tsx](www/src/components/landing/app-preview/sidebar.tsx)
- [www/src/components/landing/app-preview/terminal-window.tsx](www/src/components/landing/app-preview/terminal-window.tsx)
- [www/src/components/landing/data/companies-data.ts](www/src/components/landing/data/companies-data.ts)
- [www/src/components/landing/engineers/engineers-section.tsx](www/src/components/landing/engineers/engineers-section.tsx)
- [www/src/components/landing/faq/faq-section.tsx](www/src/components/landing/faq/faq-section.tsx)
- [www/src/components/landing/footer/site-footer.tsx](www/src/components/landing/footer/site-footer.tsx)
- [www/src/components/landing/hero/hero-app-cta.tsx](www/src/components/landing/hero/hero-app-cta.tsx)
- [www/src/components/landing/hero/hero-background.tsx](www/src/components/landing/hero/hero-background.tsx)
- [www/src/components/landing/hero/landing-hero.tsx](www/src/components/landing/hero/landing-hero.tsx)
- [www/src/components/landing/icons/index.tsx](www/src/components/landing/icons/index.tsx)
- [www/src/components/landing/landing-page.tsx](www/src/components/landing/landing-page.tsx)
- [www/src/components/landing/lug/lug-intro-section.tsx](www/src/components/landing/lug/lug-intro-section.tsx)
- [www/src/components/landing/lug/typewriter-placeholder.tsx](www/src/components/landing/lug/typewriter-placeholder.tsx)
- [www/src/components/landing/menu/site-menu.tsx](www/src/components/landing/menu/site-menu.tsx)
- [www/src/components/landing/pricing/enterprise-contact-dialog.tsx](www/src/components/landing/pricing/enterprise-contact-dialog.tsx)
- [www/src/components/landing/pricing/pricing-section.tsx](www/src/components/landing/pricing/pricing-section.tsx)
- [www/src/components/landing/pricing/pricing-tier-cta.tsx](www/src/components/landing/pricing/pricing-tier-cta.tsx)
- [www/src/components/landing/problem-statement/problem-statement-section.tsx](www/src/components/landing/problem-statement/problem-statement-section.tsx)
- [www/src/components/landing/solution-framing/solution-framing-section.tsx](www/src/components/landing/solution-framing/solution-framing-section.tsx)
- [www/src/components/landing/theme.css](www/src/components/landing/theme.css)
- [www/src/components/legal/legal-document.tsx](www/src/components/legal/legal-document.tsx)
- [www/src/components/legal/legal-site-layout.tsx](www/src/components/legal/legal-site-layout.tsx)
- [www/src/db/catalog-integrations.ts](www/src/db/catalog-integrations.ts)
- [www/src/db/integration-status.ts](www/src/db/integration-status.ts)
- [www/src/db/integration-urls.ts](www/src/db/integration-urls.ts)
- [www/src/db/schema.ts](www/src/db/schema.ts)
- [www/src/lib/agent-roles.test.ts](www/src/lib/agent-roles.test.ts)
- [www/src/lib/agent-roles.ts](www/src/lib/agent-roles.ts)
- [www/src/lib/auth-emails.ts](www/src/lib/auth-emails.ts)
- [www/src/lib/auth.ts](www/src/lib/auth.ts)
- [www/src/lib/blog-seo.test.ts](www/src/lib/blog-seo.test.ts)
- [www/src/lib/blog-seo.ts](www/src/lib/blog-seo.ts)
- [www/src/lib/blog.ts](www/src/lib/blog.ts)
- [www/src/lib/integration-claim-limits.test.ts](www/src/lib/integration-claim-limits.test.ts)
- [www/src/lib/integration-claim-limits.ts](www/src/lib/integration-claim-limits.ts)
- [www/src/lib/integration-page.types.ts](www/src/lib/integration-page.types.ts)
- [www/src/lib/integration-seo.test.ts](www/src/lib/integration-seo.test.ts)
- [www/src/lib/integration-seo.ts](www/src/lib/integration-seo.ts)
- [www/src/lib/oss-team.ts](www/src/lib/oss-team.ts)
- [www/src/lib/sanity/queries.ts](www/src/lib/sanity/queries.ts)
- [www/src/lib/site-links.test.ts](www/src/lib/site-links.test.ts)
- [www/src/lib/site-links.ts](www/src/lib/site-links.ts)
- [www/src/lib/trpc-browser.ts](www/src/lib/trpc-browser.ts)
- [www/src/server/actions/claim-integration.ts](www/src/server/actions/claim-integration.ts)
- [www/src/server/actions/mark-finished.ts](www/src/server/actions/mark-finished.ts)
- [www/src/server/actions/mark-ready-to-review.ts](www/src/server/actions/mark-ready-to-review.ts)
- [www/src/server/actions/set-github-username.ts](www/src/server/actions/set-github-username.ts)
- [www/src/server/actions/unclaim-integration.ts](www/src/server/actions/unclaim-integration.ts)
- [www/src/server/actions/update-integration-urls.ts](www/src/server/actions/update-integration-urls.ts)
- [www/src/server/api/null-if-not-found.test.ts](www/src/server/api/null-if-not-found.test.ts)
- [www/src/server/api/null-if-not-found.ts](www/src/server/api/null-if-not-found.ts)
- [www/src/server/api/root.ts](www/src/server/api/root.ts)
- [www/src/server/api/routers/account.ts](www/src/server/api/routers/account.ts)
- [www/src/server/api/routers/admin.ts](www/src/server/api/routers/admin.ts)
- [www/src/server/api/routers/contact.ts](www/src/server/api/routers/contact.ts)
- [www/src/server/api/routers/contributors.ts](www/src/server/api/routers/contributors.ts)
- [www/src/server/api/routers/integrations.ts](www/src/server/api/routers/integrations.ts)
- [www/src/server/catalog-integration-cache.ts](www/src/server/catalog-integration-cache.ts)
- [www/src/server/contributor-rankings.ts](www/src/server/contributor-rankings.ts)
- [www/src/server/corsair.ts](www/src/server/corsair.ts)
- [www/src/server/github-stars.ts](www/src/server/github-stars.ts)
- [www/src/server/integration-cache.ts](www/src/server/integration-cache.ts)
- [www/src/server/oss-connect/linked-account.test.ts](www/src/server/oss-connect/linked-account.test.ts)
- [www/src/server/oss-public-cache.ts](www/src/server/oss-public-cache.ts)
- [www/tsconfig.json](www/tsconfig.json)

</details>



## Purpose and Scope

The `www` package (`[www/package.json:1-78]()`) houses the public-facing Next.js 15 application powering `https://corsair.dev`. It serves as the marketing homepage, integration catalog explorer, documentation/blog portal, and the Open Source Software (OSS) integration claim program. This document covers its application layout, routing structure, tRPC API routers, Drizzle ORM schemas, admin review queues, and SEO optimization helpers.

Sources: `[www/package.json:1-78]()`, `[www/src/app/layout.tsx:1-157]()`

---

## 1. App Layout, Styling & Landing Infrastructure

The application uses Next.js App Router with custom font configurations (Host Grotesk, Aleo, and Azeret Mono) [www/src/app/layout.tsx:18-37](), structured metadata, and integrated analytics (Google Analytics and Ahrefs) [www/src/app/layout.tsx:1-157](). The landing page layout is composed of modular components including the hero section [www/src/components/landing/hero/landing-hero.tsx:17-83](), site navigation menu [www/src/components/landing/menu/site-menu.tsx:51-261](), pricing sections [www/src/components/landing/pricing/pricing-section.tsx](), and site footer [www/src/components/landing/footer/site-footer.tsx:16-247]().

Styling is managed via Tailwind CSS v4 [www/package.json:64-75]() and custom CSS variable themes defined in `[www/src/components/landing/theme.css:1-311]()`, featuring animations such as `heroFadeUp` [www/src/components/landing/theme.css:150-166]() and `star-glow` [www/src/components/landing/theme.css:49-60]().

```mermaid
title "Landing Page Component Architecture to Code Entities"
graph TD
    RootLayout["RootLayout\n(www/src/app/layout.tsx)"] --> LandingPage["LandingPage\n(www/src/components/landing/landing-page.tsx)"]
    LandingPage --> SiteMenu["SiteMenu\n(www/src/components/landing/menu/site-menu.tsx)"]
    LandingPage --> LandingHero["LandingHero\n(www/src/components/landing/hero/landing-hero.tsx)"]
    LandingPage --> AgentRoles["AgentRolesSection\n(www/src/components/landing/agent-roles/agent-roles-section.tsx)"]
    LandingPage --> Pricing["PricingSection\n(www/src/components/landing/pricing/pricing-section.tsx)"]
    LandingPage --> SiteFooter["SiteFooter\n(www/src/components/landing/footer/site-footer.tsx)"]

    LandingHero --> HeroBackground["HeroBackground\n(www/src/components/landing/hero/hero-background.tsx)"]
    LandingHero --> DesktopPreview["DesktopPreview\n(www/src/components/landing/app-preview/desktop-preview.tsx)"]
    LandingHero --> YcBackedLink["YcBackedLink\n(www/src/components/landing/yc-backed-link.tsx)"]
```

Sources: `[www/src/app/layout.tsx:1-157]()`, `[www/src/components/landing/landing-page.tsx:1-36](), [www/src/components/landing/hero/landing-hero.tsx:17-83](), [www/src/components/landing/theme.css:1-311]()`

---

## 2. Integrations Directory & Use-Case Pages

The `/integrations` and `/use-cases` routing trees display Corsair's 400+ plugin catalog [www/src/app/oss/oss-sections.tsx:107-180](). Individual integration detail pages (`/integrations/[slug]`) combine metadata, MCP setup instructions (`[www/src/components/integrations/detail/integration-mcp-setup.tsx]()`), and hub connection CTAs (`[www/src/components/integrations/detail/integration-hub-cta.tsx]()`).

The directory uses server-side filtering and caching utilities (`[www/src/server/oss-public-cache.ts]()`) to support tag-based searches and query matching across integration descriptions and slugs (`[www/src/server/api/routers/integrations.ts:112-149]()`).

Sources: `[www/src/server/api/routers/integrations.ts:112-149](), [www/src/app/oss/oss-sections.tsx:107-180]()`

---

## 3. OSS Claim Program & tRPC Integration Routers

The OSS Claim Program lets contributors claim ownership of unassigned integrations, linking issues and pull requests to advance through lifecycle phases.

### Phase Transition State Machine

```mermaid
title "OSS Integration Claim Lifecycle"
graph TD
    Unclaimed["Unclaimed\n(Phase: null)"] -->|"claimIntegrationAtomically()"| AwaitingIssue["awaiting_issue\n(Phase: awaiting_issue)"]
    AwaitingIssue -->|"issueUrl linked"| AwaitingPr["awaiting_pr\n(Phase: awaiting_pr)"]
    AwaitingPr -->|"prUrl linked"| Building["building\n(Phase: building)"]
    Building -->|"Admin Review Pass"| Completed["Completed / Shipped"]
    
    AwaitingIssue -->|"Deadline Expired"| Released["Released / Expired"]
    AwaitingPr -->|"Deadline Expired"| Released
```

The `integrationsRouter` (`[www/src/server/api/routers/integrations.ts:246-253]()`) exposes procedures for listing, filtering, stat tracking, and phase advancement. When a contributor updates their PR or issue URLs, `maybeAdvancePhaseAfterUrlUpdate` checks transition conditions (`[www/src/server/api/routers/integrations.ts:181-244]()`):
1. **`awaiting_issue`** $\rightarrow$ **`awaiting_pr`**: Triggered when `issueUrl` is populated. Sets `prDeadlineAt` using `PR_DEADLINE_MS` (`[www/src/server/api/routers/integrations.ts:203-210]()`).
2. **`awaiting_pr`** $\rightarrow$ **`building`**: Triggered when `prUrl` is populated (`[www/src/server/api/routers/integrations.ts:221-240]()`).

Events are dispatched via Inngest (`[www/src/server/inngest/events.ts]()`) during phase changes to notify the coordination plane (`[www/src/server/api/routers/integrations.ts:211-216, 233-238]()`).

Sources: `[www/src/server/api/routers/integrations.ts:1-253]()`, `[www/src/server/integrations/claim-integration.ts]()`

---

## 4. Admin Review Queue & Moderation Workflow

Administrators manage integration submissions, claim disputes, and code quality reviews via the admin review queue interface (`[www/src/app/oss/admin/admin-review-queue.tsx]()`). This interface connects to protected tRPC procedures that verify contributor submissions against Greptile scoring metrics (`[www/src/server/api/routers/integrations.ts:177]`) and integration status history (`[www/src/db/integration-status.ts]()`).

Sources: `[www/src/app/oss/admin/admin-review-queue.tsx]()`, `[www/src/server/api/routers/integrations.ts:177]()`

---

## 5. Sanity Blog, Legal & SEO Architecture

### Content Management & Legal Documents
The portal integrates with Sanity CMS (`[www/package.json:43, 51]()`) for blog content, utilizing schema types (`[www/sanity/schemaTypes/post.ts]()`), Portable Text renderers (`[www/package.json:29-31]()`), and automated migration scripts (`[www/package.json:21]()`). 

Legal and compliance pages—such as the Privacy Policy (`[www/src/app/privacy-policy/page.tsx:1-174]()`) and Terms of Service (`[www/src/app/terms-of-service/page.tsx:1-171]()`)—are rendered using standardized legal document wrapper components (`[www/src/components/legal/legal-document.tsx]()`).

### SEO & Metadata Helpers
Search engine optimization is enforced globally via Next.js metadata configurations (`[www/src/app/layout.tsx:44-81]()`), dynamic sitemaps (`[www/src/app/sitemap.ts]()`), and specialized blog SEO utilities (`[www/src/lib/blog-seo.ts]()`).

Sources: `[www/package.json:21-51](), [www/src/app/privacy-policy/page.tsx:1-174](), [www/src/app/terms-of-service/page.tsx:1-171](), [www/src/app/layout.tsx:44-81]()`

---

# Page: Testing & Demos

# Testing & Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [demo/sdk/github/github.json](demo/sdk/github/github.json)
- [demo/sdk/github/jest.config.ts](demo/sdk/github/jest.config.ts)
- [demo/sdk/github/models.ts](demo/sdk/github/models.ts)
- [demo/sdk/github/package.json](demo/sdk/github/package.json)
- [demo/sdk/github/services.ts](demo/sdk/github/services.ts)
- [demo/sdk/gmail/get-tokens.ts](demo/sdk/gmail/get-tokens.ts)
- [demo/sdk/gmail/jest.config.ts](demo/sdk/gmail/jest.config.ts)
- [demo/sdk/gmail/models.ts](demo/sdk/gmail/models.ts)
- [demo/sdk/gmail/package.json](demo/sdk/gmail/package.json)
- [demo/sdk/gmail/start-watch.ts](demo/sdk/gmail/start-watch.ts)
- [demo/sdk/gmail/tests/WEBHOOK_TESTING.md](demo/sdk/gmail/tests/WEBHOOK_TESTING.md)
- [demo/sdk/gmail/tests/webhook-server.ts](demo/sdk/gmail/tests/webhook-server.ts)
- [demo/sdk/gmail/tests/webhooks.test.ts](demo/sdk/gmail/tests/webhooks.test.ts)
- [demo/sdk/gmail/trigger-events.ts](demo/sdk/gmail/trigger-events.ts)
- [demo/sdk/linear/jest.config.ts](demo/sdk/linear/jest.config.ts)
- [demo/sdk/linear/models.ts](demo/sdk/linear/models.ts)
- [demo/sdk/linear/package.json](demo/sdk/linear/package.json)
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



## Purpose and Scope

Corsair maintains a comprehensive testing strategy and a suite of demo applications to ensure end-to-end reliability across its core library, 400+ plugins, MCP integrations, and framework adapters. This parent page provides a high-level overview of the testing infrastructure and validation harnesses. 

For detailed implementation patterns and step-by-step guides, see the child pages:
- [Plugin & Core Test Patterns](#12.1)
- [Demo Apps & Webhook Harnesses](#12.2)

---

## Testing Strategy & Core Suites

The testing infrastructure relies on **Jest** configured for TypeScript and ESM environments [packages/corsair/jest.config.cjs:1-52](), alongside custom transformers like `jest-yaml-transform.cjs` to ingest test specifications [packages/corsair/jest-yaml-transform.cjs:1-8](). Test suites span unit checks for encryption and permission evaluation in `packages/corsair/tests`, database initialization routines via `setupCorsair()` [packages/corsair/setup/index.ts:142-147](), and plugin-specific integration tests.

**Testing Infrastructure & Core Validation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TestRunner["Test Runner & Suite"]
        DbSetup["Database Initialization"]
    end
    subgraph "Code Entity Space"
        Jest["jest.config.cjs"]
        Setup["setupCorsair()"]
        Kysely["createCorsairDatabase()"]
        TestsDir["packages/corsair/tests"]
    end
    TestRunner --> Jest
    Jest --> TestsDir
    DbSetup --> Setup
    Setup --> Kysely
```
Sources: [packages/corsair/jest.config.cjs:1-10](), [packages/corsair/setup/index.ts:142-147]()

For comprehensive details on per-plugin test suites, type-checking scripts, and core test suites, see [Plugin & Core Test Patterns](#12.1).

---

## Demo Apps & Webhook Harnesses

The repository includes various applications under the `demo/` directory—such as `testing`, `minimal`, `mcp`, `mastra`, `langchain`, and provider-specific SDK suites (`demo/sdk/*`) [demo/testing/src/server/corsair.ts:26-67](). These applications validate real-world scenarios, local webhook ingestion via `processWebhook()` [packages/corsair/webhooks/index.ts:176-180](), and authentication token exchange flows.

**Demo Apps & Webhook Processing**
```mermaid
graph TD
    subgraph "Natural Language Space"
        WebhookServer["Local Webhook Server"]
        DemoIntegration["Demo Application"]
    end
    subgraph "Code Entity Space"
        ProcessWebhook["processWebhook()"]
        CreateCorsair["createCorsair()"]
        DemoServer["demo/testing/src/server/corsair.ts"]
    end
    WebhookServer --> ProcessWebhook
    ProcessWebhook --> CreateCorsair
    DemoIntegration --> DemoServer
    DemoServer --> CreateCorsair
```
Sources: [packages/corsair/webhooks/index.ts:176-180](), [packages/corsair/core/index.ts:71-74](), [demo/testing/src/server/corsair.ts:26-67]()

For detailed documentation on running local webhook servers, test token scripts, and harness route handlers, see [Demo Apps & Webhook Harnesses](#12.2).

---

## Child Pages

- [Plugin & Core Test Patterns](#12.1) — Per-plugin endpoints/schema/client/live.api tests, test-fixtures, jest.config.cjs + jest-yaml-transform, typecheck-test-files.ts, and packages/corsair/tests suites (hub, tunnel, management, permissions).
- [Demo Apps & Webhook Harnesses](#12.2) — demo/ apps (testing, minimal, mcp, mastra, langchain, sdk/* per-provider suites and unified-sdk): local webhook servers, token scripts, hub test scripts and route handlers.

Sources: [packages/corsair/jest.config.cjs:1-52](), [packages/corsair/webhooks/index.ts:176-180]()

---

# Page: Plugin & Core Test Patterns

# Plugin & Core Test Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plugins/ahrefs/get-credentials.mdx](docs/plugins/ahrefs/get-credentials.mdx)
- [docs/plugins/recallai/api.mdx](docs/plugins/recallai/api.mdx)
- [docs/plugins/recallai/database.mdx](docs/plugins/recallai/database.mdx)
- [docs/plugins/recallai/overview.mdx](docs/plugins/recallai/overview.mdx)
- [packages/agentql/jest.config.cjs](packages/agentql/jest.config.cjs)
- [packages/agentql/package.json](packages/agentql/package.json)
- [packages/agentql/schema.test.ts](packages/agentql/schema.test.ts)
- [packages/agentql/tsconfig.json](packages/agentql/tsconfig.json)
- [packages/ahrefs/api.test.ts](packages/ahrefs/api.test.ts)
- [packages/ahrefs/client.ts](packages/ahrefs/client.ts)
- [packages/ahrefs/endpoints/index.ts](packages/ahrefs/endpoints/index.ts)
- [packages/ahrefs/endpoints/keywords-explorer.ts](packages/ahrefs/endpoints/keywords-explorer.ts)
- [packages/ahrefs/endpoints/rank-tracker.ts](packages/ahrefs/endpoints/rank-tracker.ts)
- [packages/ahrefs/endpoints/serp-overview.ts](packages/ahrefs/endpoints/serp-overview.ts)
- [packages/ahrefs/endpoints/site-explorer.ts](packages/ahrefs/endpoints/site-explorer.ts)
- [packages/ahrefs/endpoints/types.ts](packages/ahrefs/endpoints/types.ts)
- [packages/ahrefs/error-handlers.ts](packages/ahrefs/error-handlers.ts)
- [packages/ahrefs/index.ts](packages/ahrefs/index.ts)
- [packages/ahrefs/jest.config.cjs](packages/ahrefs/jest.config.cjs)
- [packages/ahrefs/package.json](packages/ahrefs/package.json)
- [packages/corsair/tests/error-handlers.test.ts](packages/corsair/tests/error-handlers.test.ts)
- [packages/corsair/tests/hooks.test.ts](packages/corsair/tests/hooks.test.ts)
- [packages/corsair/tests/slack-rate-limit-integration.test.ts](packages/corsair/tests/slack-rate-limit-integration.test.ts)
- [packages/mem0/client.test.ts](packages/mem0/client.test.ts)
- [packages/mem0/endpoints.test.ts](packages/mem0/endpoints.test.ts)
- [packages/mem0/error-handlers.test.ts](packages/mem0/error-handlers.test.ts)
- [packages/mem0/integration.test.ts](packages/mem0/integration.test.ts)
- [packages/mem0/plugin.test.ts](packages/mem0/plugin.test.ts)
- [packages/mem0/retry.test.ts](packages/mem0/retry.test.ts)
- [packages/mem0/schema.test.ts](packages/mem0/schema.test.ts)
- [packages/mem0/test-fixtures.ts](packages/mem0/test-fixtures.ts)
- [packages/onedrive/api.test.ts](packages/onedrive/api.test.ts)
- [packages/onedrive/client.ts](packages/onedrive/client.ts)
- [packages/onedrive/endpoints/types.ts](packages/onedrive/endpoints/types.ts)
- [packages/onedrive/integration.test.ts](packages/onedrive/integration.test.ts)
- [packages/onedrive/jest.config.cjs](packages/onedrive/jest.config.cjs)
- [packages/recallai/README.md](packages/recallai/README.md)
- [packages/recallai/jest.config.cjs](packages/recallai/jest.config.cjs)
- [packages/recallai/live.api.test.ts](packages/recallai/live.api.test.ts)
- [packages/recallai/package.json](packages/recallai/package.json)
- [packages/recallai/plugin-docs.yaml](packages/recallai/plugin-docs.yaml)
- [packages/recallai/schema/index.ts](packages/recallai/schema/index.ts)
- [packages/sharepoint/api.test.ts](packages/sharepoint/api.test.ts)
- [packages/sharepoint/endpoints/content-types.ts](packages/sharepoint/endpoints/content-types.ts)
- [packages/sharepoint/endpoints/files.ts](packages/sharepoint/endpoints/files.ts)
- [packages/sharepoint/endpoints/folders.ts](packages/sharepoint/endpoints/folders.ts)
- [packages/sharepoint/endpoints/lists.ts](packages/sharepoint/endpoints/lists.ts)
- [packages/sharepoint/endpoints/permissions.ts](packages/sharepoint/endpoints/permissions.ts)
- [packages/sharepoint/endpoints/social.ts](packages/sharepoint/endpoints/social.ts)
- [packages/sharepoint/endpoints/users.ts](packages/sharepoint/endpoints/users.ts)
- [packages/sharepoint/endpoints/web.ts](packages/sharepoint/endpoints/web.ts)
- [packages/sharepoint/endpoints/webhook-subscriptions.ts](packages/sharepoint/endpoints/webhook-subscriptions.ts)
- [packages/sharepoint/integration.test.ts](packages/sharepoint/integration.test.ts)
- [packages/sharepoint/jest.config.cjs](packages/sharepoint/jest.config.cjs)
- [packages/trello/endpoints/delete.test.ts](packages/trello/endpoints/delete.test.ts)
- [packages/trello/jest.config.cjs](packages/trello/jest.config.cjs)

</details>



## Purpose and Scope
This page details the testing strategy and execution patterns used across Corsair plugins and core suites (`packages/corsair/tests`). It covers per-plugin test suites (endpoint unit tests, schema validation, client behavior, and `live.api.test.ts` runs), test-fixtures, Jest configuration (`jest.config.cjs` with `jest-yaml-transform`), static analysis tooling like `typecheck-test-files.ts`, and core test suites covering hub delivery, tunnels, management operations, and permissions.

Sources: `[packages/mem0/plugin.test.ts:1-169]()`, `[packages/recallai/live.api.test.ts:1-389]()`

---

## 1. Per-Plugin Test Suites & Test Fixtures
Each plugin package implements a rigorous suite of unit, schema, and API tests to guarantee conformance, type safety, and fault tolerance across its supported operations.

- **Endpoint Unit Tests (`endpoints.test.ts`)**: Mocks network fetches via `jest.spyOn(globalThis, 'fetch')` or provider-specific clients (e.g., `makeTrelloRequest`) to test input validation, error mapping, and event logging via `logEventFromContext` [packages/mem0/endpoints.test.ts:1-48](), [packages/trello/endpoints/delete.test.ts:1-10]().
- **Plugin Conformance (`plugin.test.ts`)**: Asserts correct provider IDs, option schemas (`api_key` vs oauth), operation flattening, and risk level mappings (`read`, `write`, `destructive`) [packages/mem0/plugin.test.ts:58-106]().
- **Test Fixtures (`test-fixtures.ts`)**: Supplies structured mock responses (e.g., `addedQueued`, `searchResults`, `badRequest`) used across endpoint and retry tests [packages/mem0/endpoints.test.ts:4-27](), [packages/mem0/retry.test.ts:4-9]().
- **Live API Tests (`live.api.test.ts`)**: Performs non-destructive or sandboxed round-trips against live third-party workspaces (skipped in CI unless `LIVE_TEST=1` is set) [packages/recallai/live.api.test.ts:4-17]().

**Diagram: Plugin Endpoint Test Flow**
```mermaid
graph TD
    subgraph "Test Execution Space"
        A["invoke(Memories.add, input)"] --> B["fetchMock"]
        B -- "Returns Mock Response" --> C["Memories.add Endpoint"]
        C --> D["logEventFromContext()"]
        C --> E["Returns Typed Output / Throws Mem0APIError"]
    end
```
Sources: `[packages/mem0/endpoints.test.ts:1-124]()`, `[packages/trello/endpoints/delete.test.ts:1-50]()`, `[packages/recallai/live.api.test.ts:1-68]()`

---

## 2. Jest Configuration & Transform Pipelines
The test framework relies on shared configuration and custom transformers to handle TypeScript and YAML-based fixtures or backfill definitions.

- **`jest.config.cjs`**: Establishes global test timeouts (e.g., 30,000ms for network calls) and path mappings.
- **YAML Transform (`jest-yaml-transform`)**: Enables importing `.yaml` files directly into backfill and setup tests.
- **Static Analysis & Typechecking (`typecheck-test-files.ts`)**: Ensures that all test suites comply with strict TypeScript configurations without emitting production artifacts (`tsc --noEmit`).

Sources: `[packages/recallai/package.json:16-20]()`

---

## 3. Core Test Infrastructure & Suites (`packages/corsair/tests`)
Core tests validate multi-tenant isolation, error handling hierarchies, retries, and management subsystems.

- **Error Handlers & Retry Logic (`error-handlers.test.ts` & `retry.test.ts`)**: Validates that rate limits (`429`), network failures (`ECONNREFUSED`), and authentication errors correctly configure `maxRetries`, exponential backoff, and extract `Retry-After` headers [packages/corsair/tests/error-handlers.test.ts:35-161](), [packages/mem0/retry.test.ts:47-133]().
- **Database Integration Setup (`setup-db.ts`)**: Spawns in-memory SQLite instances with the five mandatory DDL tables (`corsair_integrations`, `corsair_accounts`, `corsair_entities`, `corsair_events`, and `corsair_permissions`).

**Diagram: Core Error Handling & Retry Resolution**
```mermaid
graph TD
    subgraph "Core Error Pipeline"
        A["ApiError (429 / 5xx)"] --> B["handleCorsairError()"]
        B -- "Inspect Error & Headers" --> C["Plugin Error Handlers"]
        C --> D["Return ApiRetryResult (maxRetries, headersRetryAfterMs)"]
    end
```
Sources: `[packages/corsair/tests/error-handlers.test.ts:1-257]()`, `[packages/mem0/retry.test.ts:1-133]()`

---

# Page: Demo Apps & Webhook Harnesses

# Demo Apps & Webhook Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [demo/sdk/github/github.json](demo/sdk/github/github.json)
- [demo/sdk/github/index.ts](demo/sdk/github/index.ts)
- [demo/sdk/github/jest.config.ts](demo/sdk/github/jest.config.ts)
- [demo/sdk/github/models.ts](demo/sdk/github/models.ts)
- [demo/sdk/github/package.json](demo/sdk/github/package.json)
- [demo/sdk/github/services.ts](demo/sdk/github/services.ts)
- [demo/sdk/github/tests/files.test.ts](demo/sdk/github/tests/files.test.ts)
- [demo/sdk/github/tests/issues.test.ts](demo/sdk/github/tests/issues.test.ts)
- [demo/sdk/github/tests/meta.test.ts](demo/sdk/github/tests/meta.test.ts)
- [demo/sdk/github/tests/orgs.test.ts](demo/sdk/github/tests/orgs.test.ts)
- [demo/sdk/github/tests/releases.test.ts](demo/sdk/github/tests/releases.test.ts)
- [demo/sdk/github/tests/repo-extended.test.ts](demo/sdk/github/tests/repo-extended.test.ts)
- [demo/sdk/github/tests/repos.test.ts](demo/sdk/github/tests/repos.test.ts)
- [demo/sdk/github/tests/reviews.test.ts](demo/sdk/github/tests/reviews.test.ts)
- [demo/sdk/github/tests/user-extended.test.ts](demo/sdk/github/tests/user-extended.test.ts)
- [demo/sdk/github/tests/users.test.ts](demo/sdk/github/tests/users.test.ts)
- [demo/sdk/gmail/get-tokens.ts](demo/sdk/gmail/get-tokens.ts)
- [demo/sdk/gmail/jest.config.ts](demo/sdk/gmail/jest.config.ts)
- [demo/sdk/gmail/models.ts](demo/sdk/gmail/models.ts)
- [demo/sdk/gmail/package.json](demo/sdk/gmail/package.json)
- [demo/sdk/gmail/start-watch.ts](demo/sdk/gmail/start-watch.ts)
- [demo/sdk/gmail/tests/WEBHOOK_TESTING.md](demo/sdk/gmail/tests/WEBHOOK_TESTING.md)
- [demo/sdk/gmail/tests/webhook-server.ts](demo/sdk/gmail/tests/webhook-server.ts)
- [demo/sdk/gmail/tests/webhooks.test.ts](demo/sdk/gmail/tests/webhooks.test.ts)
- [demo/sdk/gmail/trigger-events.ts](demo/sdk/gmail/trigger-events.ts)
- [demo/sdk/linear/jest.config.ts](demo/sdk/linear/jest.config.ts)
- [demo/sdk/linear/models.ts](demo/sdk/linear/models.ts)
- [demo/sdk/linear/package.json](demo/sdk/linear/package.json)
- [demo/testing/src/app/page.tsx](demo/testing/src/app/page.tsx)
- [demo/testing/src/scripts/test-hub.ts](demo/testing/src/scripts/test-hub.ts)
- [packages/corsair/core/utils/plugin-auth.ts](packages/corsair/core/utils/plugin-auth.ts)
- [packages/corsair/hub/announce.ts](packages/corsair/hub/announce.ts)
- [packages/corsair/hub/client/http.ts](packages/corsair/hub/client/http.ts)
- [packages/corsair/hub/connect-status.ts](packages/corsair/hub/connect-status.ts)
- [packages/corsair/hub/contracts/connect-api.ts](packages/corsair/hub/contracts/connect-api.ts)
- [packages/corsair/hub/contracts/managed-pricing-api.ts](packages/corsair/hub/contracts/managed-pricing-api.ts)
- [packages/corsair/hub/integration-credentials-delivery.ts](packages/corsair/hub/integration-credentials-delivery.ts)
- [packages/corsair/hub/internal/delivery-replay-guard.ts](packages/corsair/hub/internal/delivery-replay-guard.ts)
- [packages/corsair/hub/internal/provision.ts](packages/corsair/hub/internal/provision.ts)
- [packages/corsair/hub/managed-pricing-auth.ts](packages/corsair/hub/managed-pricing-auth.ts)
- [packages/corsair/hub/managed-pricing-jobs.ts](packages/corsair/hub/managed-pricing-jobs.ts)
- [packages/corsair/hub/report-connection-status.ts](packages/corsair/hub/report-connection-status.ts)
- [packages/corsair/hub/sdk-version.ts](packages/corsair/hub/sdk-version.ts)
- [packages/corsair/hub/setup-introspect.ts](packages/corsair/hub/setup-introspect.ts)
- [packages/corsair/tests/delivery-replay-guard.test.ts](packages/corsair/tests/delivery-replay-guard.test.ts)
- [packages/corsair/tests/hub-delivery-replay.test.ts](packages/corsair/tests/hub-delivery-replay.test.ts)
- [packages/corsair/tests/managed-pricing-auth.test.ts](packages/corsair/tests/managed-pricing-auth.test.ts)
- [packages/corsair/tests/managed-pricing-failed-when.test.ts](packages/corsair/tests/managed-pricing-failed-when.test.ts)
- [packages/corsair/tests/managed-pricing-jobs-no-kinds.test.ts](packages/corsair/tests/managed-pricing-jobs-no-kinds.test.ts)
- [packages/corsair/tests/managed-pricing-jobs.test.ts](packages/corsair/tests/managed-pricing-jobs.test.ts)
- [packages/corsair/tests/managed-pricing-refund.test.ts](packages/corsair/tests/managed-pricing-refund.test.ts)
- [packages/firecrawl/index.ts](packages/firecrawl/index.ts)
- [packages/firecrawl/package.json](packages/firecrawl/package.json)

</details>



This page documents the testing infrastructure for Corsair's webhook processing and error handling systems, along with the various demo apps, webhook harnesses (`demo/*`), SDK test suites (`demo/sdk/*`), and unified-sdk integration surfaces. The test harness ensures that synthetic and real payloads are correctly matched to plugins, filtered by tenant, and that API errors (such as rate limits) are handled according to plugin-specific logic.

## Webhook Test Harness

The webhook test harness, located in the SDK demo directories (e.g., `demo/sdk/slack/tests`, `demo/sdk/gmail/tests`), provides a mechanism for end-to-end validation of webhook delivery and processing. It consists of a local webhook server, a fixture-based test suite, and a live "watch" mode for capturing real events.

### Local Webhook Server

The `webhook-server.ts` utility spins up a local HTTP server to receive incoming payloads from third-party services (often via an `ngrok` tunnel). When a payload is received, it is saved as a JSON file in a `fixtures/` directory.

- **Storage**: Payloads are stored with filenames indicating the event type (e.g., `message_123.json`) [demo/sdk/slack/tests/webhooks.test.ts:23-34]().
- **Replay**: The test suite dynamically loads these fixtures to simulate live events without requiring an active connection to the external provider [demo/sdk/gmail/tests/webhooks.test.ts:31-49]().

### Webhook Execution Flow

The testing of webhooks focuses on the `handleWebhook` method of the respective plugin's `WebhookHandler`.

| Step | Entity | Action |
| :--- | :--- | :--- |
| 1 | `FixtureLoader` | Reads JSON from `fixtures/` directory [demo/sdk/slack/tests/webhooks.test.ts:45-63](). |
| 2 | `WebhookHandler` | Calls `handleWebhook(headers, body)` [demo/sdk/slack/tests/webhooks.test.ts:109-112](). |
| 3 | `EventMatcher` | Matches payload to registered event listeners (e.g., `.on('message', ...)` ) [demo/sdk/slack/tests/webhooks.test.ts:107](). |
| 4 | `Assertion` | Verifies `WebhookFilterResult.success` and payload integrity [demo/sdk/slack/tests/webhooks.test.ts:114-118](). |

### Webhook Data Flow Diagram

The following diagram illustrates how fixtures are used to verify the `WebhookHandler` logic.

**Webhook Test Logic**
```mermaid
graph TD
    subgraph "Fixture Space"
        A["fixtures/*.json"] --> B["loadFixtures()"]
    end

    subgraph "Test Entity Space"
        B --> C["describe('Dynamic Tests')"]
        C --> D["SlackWebhookHandler.handleWebhook"]
        D --> E["WebhookEventMap"]
    end

    subgraph "Verification"
        E --> F["expect(result.success).toBe(true)"]
        E --> G["expect(callback).toHaveBeenCalled()"]
    end
```
Sources: [demo/sdk/slack/tests/webhooks.test.ts:69-128](), [demo/sdk/gmail/tests/webhooks.test.ts:55-111]()

## Error Handler Tests

Error handler tests verify that the system correctly interprets `ApiError` responses from third-party APIs and applies the appropriate retry or failure strategy.

### Rate Limit Handling

A primary focus is testing `RATE_LIMIT_ERROR` logic. Tests ensure that `retry-after` headers are correctly extracted and converted into `headersRetryAfterMs` for the Corsair core to use in its exponential backoff or linear retry strategies.

- **Slack Integration**: Tests verify that Slack's 429 responses (which provide `retry-after` in seconds) are correctly converted to milliseconds [packages/corsair/tests/slack-rate-limit-integration.test.ts:28-46]().
- **Linear Integration**: Tests confirm that Linear's rate limit errors trigger the expected `maxRetries: 5` [packages/corsair/tests/error-handlers.test.ts:221-234]().

### Error Categories

The `handleCorsairError` function is tested against various `ErrorType` scenarios defined in plugin `error-handlers.ts` files:

| Error Type | Expected Behavior | Source |
| :--- | :--- | :--- |
| `AUTH_ERROR` | `maxRetries: 0` (Immediate failure) | [packages/corsair/tests/error-handlers.test.ts:163-175]() |
| `PERMISSION_ERROR` | `maxRetries: 0` (No retry on 403) | [packages/corsair/tests/error-handlers.test.ts:177-189]() |
| `NETWORK_ERROR` | `maxRetries: 3` (Retry on connection failure) | [packages/corsair/tests/error-handlers.test.ts:191-203]() |
| `RATE_LIMIT_ERROR` | `maxRetries: 5` + `headersRetryAfterMs` | [packages/corsair/tests/error-handlers.test.ts:34-49]() |

### Code Entity Mapping: Error Handling

This diagram bridges the error handling concepts to the specific code entities involved in the test suite.

**Error Handler Test Entities**
```mermaid
graph LR
    subgraph "Input Entities"
        A["createMockApiError()"] -- "429 Status" --> B["ApiError"]
    end

    subgraph "Logic Under Test"
        B --> C["handleCorsairError()"]
        C --> D["slackErrorHandlers"]
        C --> E["linearErrorHandlers"]
    end

    subgraph "Result Entities"
        D --> F["headersRetryAfterMs"]
        E --> G["maxRetries"]
    end
```
Sources: [packages/corsair/tests/error-handlers.test.ts:8-27](), [packages/corsair/tests/error-handlers.test.ts:39-45]()

## Integration & Multi-Tenancy Tests

The test suite also covers complex scenarios involving multi-tenancy and real API interaction.

### Tenant Scoping
In multi-tenant configurations (where `multiTenancy: true` is set in `createCorsair`), tests verify that webhooks are only processed if a matching `account_id` or `integration_id` is found in the payload's context [demo/testing/src/server/corsair.ts:13-22]().

### Live Integration Tests
For plugins like GitHub, the `api.test.ts` suites perform live operations against a sandbox environment:
- **File Operations**: Creating, updating, and deleting files to verify SHA consistency and commit logic [demo/sdk/github/tests/files.test.ts:88-185]().
- **Issue Management**: Creating issues and comments, then cleaning them up in `afterAll` hooks [demo/sdk/github/tests/issues.test.ts:16-53]().
- **Rate Limit Resilience**: Tests wrap calls in a `handleRateLimit` helper to gracefully skip or wait when the test runner hits GitHub API limits [demo/sdk/github/tests/meta.test.ts:4-34]().

Sources: [demo/sdk/github/tests/files.test.ts:10-29](), [demo/sdk/github/tests/issues.test.ts:10-27](), [demo/testing/src/server/corsair.ts:1-22]()

---

# Page: CI/CD, PR Automation & Release

# CI/CD, PR Automation & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PLUGIN_PR_RULES.md](.github/PLUGIN_PR_RULES.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/plugin-pr-review-loop.yml](.github/workflows/plugin-pr-review-loop.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/release-on-merge.yml](.github/workflows/release-on-merge.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/cloud/mcp.mdx](docs/cloud/mcp.mdx)
- [docs/hub/setup.mdx](docs/hub/setup.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/pr-review-bot.md](docs/pr-review-bot.md)
- [greptile.json](greptile.json)
- [packages/corsair/tsconfig.json](packages/corsair/tsconfig.json)
- [scripts/npm-publish-errors.mjs](scripts/npm-publish-errors.mjs)
- [scripts/npm-publish-errors.test.mjs](scripts/npm-publish-errors.test.mjs)
- [scripts/pr-review/gate-main.ts](scripts/pr-review/gate-main.ts)
- [scripts/pr-review/gate.test.ts](scripts/pr-review/gate.test.ts)
- [scripts/pr-review/gate.ts](scripts/pr-review/gate.ts)
- [scripts/pr-review/loop-main.ts](scripts/pr-review/loop-main.ts)
- [scripts/pr-review/loop.test.ts](scripts/pr-review/loop.test.ts)
- [scripts/pr-review/loop.ts](scripts/pr-review/loop.ts)
- [scripts/pr-review/package-shards.test.ts](scripts/pr-review/package-shards.test.ts)
- [scripts/pr-review/package-shards.ts](scripts/pr-review/package-shards.ts)
- [scripts/pr-review/parse-greptile.test.ts](scripts/pr-review/parse-greptile.test.ts)
- [scripts/pr-review/pr-scope-main.ts](scripts/pr-review/pr-scope-main.ts)
- [scripts/pr-review/pr-scope.test.ts](scripts/pr-review/pr-scope.test.ts)
- [scripts/pr-review/pr-scope.ts](scripts/pr-review/pr-scope.ts)
- [scripts/pr-review/tsconfig.json](scripts/pr-review/tsconfig.json)
- [scripts/publish-changed.mjs](scripts/publish-changed.mjs)
- [scripts/publish-order.mjs](scripts/publish-order.mjs)
- [scripts/publish-order.test.mjs](scripts/publish-order.test.mjs)
- [scripts/release-changelog.mjs](scripts/release-changelog.mjs)
- [scripts/release-changelog.test.mjs](scripts/release-changelog.test.mjs)
- [scripts/release-on-merge.mjs](scripts/release-on-merge.mjs)
- [scripts/release-on-merge.test.mjs](scripts/release-on-merge.test.mjs)
- [scripts/typecheck-test-files.ts](scripts/typecheck-test-files.ts)
- [skills/corsair/SKILL.md](skills/corsair/SKILL.md)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.json](tsconfig.json)

</details>



This page provides an overview of Corsair's GitHub Actions automation, pull request quality gates, review loops, and automated release-on-merge pipelines. Corsair manages a large monorepo spanning core packages, studio tooling, and over 400 plugin packages [CONTRIBUTING.md:104-111](). To maintain strict quality control across community and core contributions, automation workflows handle validation, scope classification, automated review orchestration, and selective publishing to the npm registry.

For deep technical details, refer to the child pages:
- [PR Checks, Plugin Gate & Review Loop](#13.1)
- [Release-on-Merge & npm Publishing](#13.2)

---

## PR Automation & Quality Gates

Pull requests entering the repository are evaluated by deterministic checks defined in workflow configurations and review scripts. The PR lifecycle is managed via `.github/workflows/pr-checks.yml` [.github/workflows/pr-checks.yml:1-12]() and `.github/workflows/plugin-pr-review-loop.yml` [.github/workflows/plugin-pr-review-loop.yml:1-15](), enforcing rules ranging from file scope confinement to test assertion thresholds.

### PR Validation and Gate Architecture

The following diagram maps natural language PR validation concepts to their corresponding code entities in the repository.

Diagram: PR Validation Mapping
```mermaid
graph TD
    "Pull Request Event" -->|"Triggers workflow"| PRChecks[".github/workflows/pr-checks.yml"]
    PRChecks -->|"Runs plugin-gate job"| GateMain["scripts/pr-review/gate-main.ts"]
    GateMain -->|"Executes rule validations"| GateLogic["scripts/pr-review/gate.ts"]
    PRChecks -->|"Classifies scope lanes"| ScopeMain["scripts/pr-review/pr-scope-main.ts"]
    ReviewEvent["Review / Comment"] -->|"Triggers review loop"| ReviewWorkflow[".github/workflows/plugin-pr-review-loop.yml"]
    ReviewWorkflow -->|"Runs triage script"| LoopMain["scripts/pr-review/loop-main.ts"]
    LoopMain -->|"Parses Greptile findings"| ParseFindings["scripts/pr-review/parse-greptile.ts"]
```

Sources: [.github/workflows/pr-checks.yml:18-66](), [.github/workflows/plugin-pr-review-loop.yml:21-44](), [scripts/pr-review/gate.ts:1-209](), [scripts/pr-review/loop-main.ts:1-45]()

For detailed documentation on rule sets (R1–R7), package sharding, Greptile parsing, and review loop triage, see [PR Checks, Plugin Gate & Review Loop](#13.1).

---

## Release-on-Merge & npm Publishing

When changes are merged into the main branch, Corsair automates version bumping and package deployment. Rather than manually bumping versions, the system inspects shipped path changes via `scripts/release-on-merge.mjs` [scripts/release-on-merge.mjs:1-19]() and coordinates deployments through `.github/workflows/deploy.yml` [.github/workflows/deploy.yml:1-21]().

### Release and Publish Flow

The following diagram maps release and publishing workflows to their respective underlying script implementations.

Diagram: Release and Publish Mapping
```mermaid
graph TD
    "Push to Main" -->|"Triggers deployment"| DeployWorkflow[".github/workflows/deploy.yml"]
    DeployWorkflow -->|"Executes change publishing"| PublishChanged["scripts/publish-changed.mjs"]
    PublishChanged -->|"Determines publish order"| PublishOrder["scripts/publish-order.mjs"]
    PublishChanged -->|"Handles registry errors"| PublishErrors["scripts/npm-publish-errors.mjs"]
    DeployWorkflow -->|"Triggers post-publish release"| ReleaseOnMergeWorkflow["release-on-merge.yml"]
    ReleaseOnMergeWorkflow -->|"Computes version plan"| ReleaseOnMergeScript["scripts/release-on-merge.mjs"]
    ReleaseOnMergeScript -->|"Generates changelogs"| ReleaseChangelog["scripts/release-changelog.mjs"]
```

Sources: [.github/workflows/deploy.yml:1-65](), [scripts/release-on-merge.mjs:1-23]()

For details on plan generation, shipped-path detection, workspace dependency handling, and provenance publishing of `@corsair-dev/*` packages, see [Release-on-Merge & npm Publishing](#13.2).

---

# Page: PR Checks, Plugin Gate & Review Loop

# PR Checks, Plugin Gate & Review Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/integration_request.yml](.github/ISSUE_TEMPLATE/integration_request.yml)
- [.github/PLUGIN_PR_RULES.md](.github/PLUGIN_PR_RULES.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/prepare/action.yml](.github/actions/prepare/action.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/plugin-pr-review-loop.yml](.github/workflows/plugin-pr-review-loop.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/release-on-merge.yml](.github/workflows/release-on-merge.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [adapters/mastra/README.md](adapters/mastra/README.md)
- [adapters/mastra/src/corsair-tool-provider.live.check.ts](adapters/mastra/src/corsair-tool-provider.live.check.ts)
- [adapters/mastra/src/form-field-to-zod.check.ts](adapters/mastra/src/form-field-to-zod.check.ts)
- [adapters/mastra/src/form-field-to-zod.ts](adapters/mastra/src/form-field-to-zod.ts)
- [adapters/mastra/src/index.ts](adapters/mastra/src/index.ts)
- [docs/cloud/mcp.mdx](docs/cloud/mcp.mdx)
- [docs/hub/setup.mdx](docs/hub/setup.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/pr-review-bot.md](docs/pr-review-bot.md)
- [greptile.json](greptile.json)
- [packages/corsair/tsconfig.json](packages/corsair/tsconfig.json)
- [scripts/npm-publish-errors.mjs](scripts/npm-publish-errors.mjs)
- [scripts/npm-publish-errors.test.mjs](scripts/npm-publish-errors.test.mjs)
- [scripts/pr-review/gate-main.ts](scripts/pr-review/gate-main.ts)
- [scripts/pr-review/gate.test.ts](scripts/pr-review/gate.test.ts)
- [scripts/pr-review/gate.ts](scripts/pr-review/gate.ts)
- [scripts/pr-review/loop-main.ts](scripts/pr-review/loop-main.ts)
- [scripts/pr-review/loop.test.ts](scripts/pr-review/loop.test.ts)
- [scripts/pr-review/loop.ts](scripts/pr-review/loop.ts)
- [scripts/pr-review/package-shards.test.ts](scripts/pr-review/package-shards.test.ts)
- [scripts/pr-review/package-shards.ts](scripts/pr-review/package-shards.ts)
- [scripts/pr-review/parse-greptile.test.ts](scripts/pr-review/parse-greptile.test.ts)
- [scripts/pr-review/pr-scope-main.ts](scripts/pr-review/pr-scope-main.ts)
- [scripts/pr-review/pr-scope.test.ts](scripts/pr-review/pr-scope.test.ts)
- [scripts/pr-review/pr-scope.ts](scripts/pr-review/pr-scope.ts)
- [scripts/pr-review/tsconfig.json](scripts/pr-review/tsconfig.json)
- [scripts/publish-changed.mjs](scripts/publish-changed.mjs)
- [scripts/publish-order.mjs](scripts/publish-order.mjs)
- [scripts/publish-order.test.mjs](scripts/publish-order.test.mjs)
- [scripts/release-changelog.mjs](scripts/release-changelog.mjs)
- [scripts/release-changelog.test.mjs](scripts/release-changelog.test.mjs)
- [scripts/release-on-merge.mjs](scripts/release-on-merge.mjs)
- [scripts/release-on-merge.test.mjs](scripts/release-on-merge.test.mjs)
- [scripts/typecheck-test-files.ts](scripts/typecheck-test-files.ts)
- [skills/corsair/SKILL.md](skills/corsair/SKILL.md)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.json](tsconfig.json)
- [turbo.json](turbo.json)

</details>



## Purpose and Scope

This page documents the continuous integration pipelines, automated plugin gating rules, scope classification lanes, package sharding logic, AI review loop triage (Greptile integration), and contributor governance structures within the Corsair repository. These systems ensure high code quality, strict adherence to plugin authoring specifications, efficient test execution via workspace sharding, and automated feedback loops for pull requests.

---

## 1. GitHub Actions Workflows & PR Gate Architecture

The Corsair CI/CD pipeline relies on two primary GitHub Actions workflow files: `.github/workflows/pr-checks.yml` and `.github/workflows/plugin-pr-review-loop.yml`. These workflows manage pull request verification, concurrency controls, security permissions, and job dependency chains.

The `pr-checks.yml` workflow enforces a four-stage verification sequence:
1. `plugin-gate`: Runs exclusively on pull requests to validate plugin structures (`.github/workflows/pr-checks.yml:19-37`()).
2. `scope`: Classifies the PR into specialized change lanes (`.github/workflows/pr-checks.yml:38-51`()).
3. `checks`: Executes linting, plugin validation, documentation checks, and type-checking (`.github/workflows/pr-checks.yml:82-143`()).
4. `build`: Shards package compilation across parallel runners using Turbo (`.github/workflows/pr-checks.yml:144-178`()).

The `plugin-pr-review-loop.yml` workflow manages the automated review feedback loop triggered by `pull_request_review` or `issue_comment` events involving the Greptile bot (`.github/workflows/plugin-pr-review-loop.yml:1-45`()).

```mermaid
graph TD
    A["pull_request"] --> B["plugin-gate (gate-main.ts)"]
    B --> C["scope (pr-scope-main.ts)"]
    C --> D["checks (Lint, Validate, Typecheck)"]
    C --> E["build (package-shards.ts)"]
    F["pull_request_review / issue_comment"] --> G["triage (loop-main.ts)"]

    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [.github/workflows/pr-checks.yml:1-180](), [.github/workflows/plugin-pr-review-loop.yml:1-44]()*

---

## 2. Plugin Review Gate: Rules R1–R7

The plugin review gate is implemented in `scripts/pr-review/gate.ts` and executed via `scripts/pr-review/gate-main.ts`. It enforces strict structural and qualitative constraints for plugin pull requests through rules R1 through R7.

Each rule checks a specific dimension of a plugin PR:
- **R1 (Plugin Structure)**: Verifies that modified files belong to a recognized plugin package layout under `packages/`.
- **R2 (Test Files Present)**: Ensures that at least one `.test.ts` file exists within the plugin directory.
- **R3 (Assertion Depth)**: Enforces a minimum count of assertions (`expect()` or `assert()`) across test files to prevent superficial stubs.
- **R4 (PR Description)**: Requires a populated pull request description detailing the integration changes.
- **R5 (Schema & Metadata)**: Validates `plugin-docs.yaml` and schema definitions.
- **R6 (No Unauthorized Core Modifications)**: Prevents plugin PRs from introducing unauthorized breaking changes to `packages/corsair`.
- **R7 (Video / Demo Evidence)**: Checks for recorded interaction or test harness validation markers.

```mermaid
graph TD
    H["runGate()"] --> R1["R1: Structure"]
    H --> R2["R2: Test Files"]
    H --> R3["R3: Assertions"]
    H --> R4["R4: Description"]
    H --> R5["R5: Schema/Docs"]
    H --> R6["R6: Core Isolation"]
    H --> R7["R7: Demo/Video"]
    
    R1 & R2 & R3 & R4 & R5 & R6 & R7 --> SC["renderScorecard()"]

    style H fill:#none,stroke:#333,stroke-width:2px
    style SC fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [scripts/pr-review/gate.ts:1-250](), [scripts/pr-review/gate-main.ts:1-174]()*, [.github/workflows/pr-checks.yml:33-37]()

---

## 3. PR Scoping, Lanes & Package Shards

To optimize CI resource utilization, `scripts/pr-review/pr-scope.ts` inspects modified files in a pull request and classifies the workload into specific execution lanes (`full`, `plugin`, `docs`, `www`, `adapters`).

The classification determines:
- `lane`: The logical grouping of packages to test.
- `turbo_filter`: Filters passed to Turbo execution commands.
- `skip_heavy`: Bypasses heavy build jobs for documentation-only changes (`.github/workflows/pr-checks.yml:67-81`()).

When building the full monorepo, `scripts/pr-review/package-shards.ts` divides the package catalog across parallel GitHub Actions matrix shards to balance build times (`.github/workflows/pr-checks.yml:155-180`).

```mermaid
graph TD
    PS["pr-scope-main.ts"] --> CL["classifyLane()"]
    CL -->| "docs only" | S1["skip_heavy = true"]
    CL -->| "plugin PR" | S2["lane = plugin"]
    CL -->| "full monorepo" | S3["lane = full"]
    S3 --> SH["package-shards.ts (Shards 1-4)"]

    style PS fill:#none,stroke:#333,stroke-width:2px
    style CL fill:#none,stroke:#333,stroke-width:2px
    style SH fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [.github/workflows/pr-checks.yml:38-180](), [scripts/pr-review/package-shards.ts:1-103](), [scripts/pr-review/pr-scope.ts:1-150]()*

---

## 4. Greptile Parsing & Review Loop Triage

The AI review loop automation is anchored in `scripts/pr-review/loop-main.ts`, supported by `scripts/pr-review/loop.ts` and `scripts/pr-review/parse-greptile.ts`. When Greptile posts or updates its review summary on a pull request, the `plugin-pr-review-loop.yml` workflow triggers triage (`.github/workflows/plugin-pr-review-loop.yml:22-45`).

### Review Findings & Severity Tiers
`parseFindings()` extracts inline review comments and categorizes issues into severity tiers (`P0`, `P1`, `P2`). `decide()` evaluates the round number, total findings, and gate health:
- **P0 / P1 Findings**: Require blocking actions or targeted contributor follow-ups.
- **Escalation Logic**: If a PR fails the plugin gate R1–R7 checks, escalation to human maintainers is deferred until technical gate errors are resolved (`scripts/pr-review/loop-main.ts:187-197`()).
- **Dry Run Security**: `PR_BOT_DRY_RUN` prevents unauthorized write operations on fork PR contexts where secrets are restricted (`scripts/pr-review/loop-main.ts:64-66`()).

```mermaid
graph TD
    L["loop-main.ts"] --> PF["parseFindings()"]
    PF --> EV["decide(round, findings)"]
    EV -->| "Gate Failed" | DEF["Defer Escalation / Comment Only"]
    EV -->| "Passed & Valid" | ACT["Upsert Scorecard & Triage"]
    ACT --> DR{ "dryRun?" }
    DR -->| "true" | DLOG["Post Dry-Run Summary"]
    DR -->| "false" | DG["GitHub API Comment / Label Update"]

    style L fill:#none,stroke:#333,stroke-width:2px
    style PF fill:#none,stroke:#333,stroke-width:2px
    style EV fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [.github/workflows/plugin-pr-review-loop.yml:1-44](), [scripts/pr-review/loop-main.ts:1-221](), [scripts/pr-review/loop.ts:1-81](), [scripts/pr-review/parse-greptile.ts:1-58]()*

---

## 5. Repository Guidelines, Rules & Issue Templates

Contributor governance and plugin authoring guidelines are established across documentation and issue templates:
- **`.github/PLUGIN_PR_RULES.md`**: Outlines mandatory requirements for submitting new or updated plugins, including naming conventions, client architecture, Zod schema typing, and required test fixture structures.
- **`CONTRIBUTING.md`**: Details fork-and-clone setup, local branch workflows, Conventional Commit formats (`feat(slug): ...`), and package boundaries (`CONTRIBUTING.md:1-123`()).
- **Issue Templates**: Structured forms under `.github/ISSUE_TEMPLATE/` (`bug_report.yml`, `feature_request.yml`, `integration_request.yml`) enforce standardized reporting and streamline triage.

```mermaid
graph TD
    IT["Issue Templates (.github/ISSUE_TEMPLATE/)"] --> BR["bug_report.yml"]
    IT --> IR["integration_request.yml"]
    IT --> FR["feature_request.yml"]
    
    CG["CONTRIBUTING.md"] --> BL["Branch Lifecycle & Commits"]
    PPR[".github/PLUGIN_PR_RULES.md"] --> PL["Plugin Authoring Validation"]

    style IT fill:#none,stroke:#333,stroke-width:2px
    style CG fill:#none,stroke:#333,stroke-width:2px
    style PPR fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [CONTRIBUTING.md:1-147](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-80](), [.github/ISSUE_TEMPLATE/integration_request.yml:1-58]()*

---

## 6. Auxiliary Automation: CodeQL, Labeler, & Stale

In addition to PR checks and review loops, Corsair maintains repository hygiene via auxiliary GitHub Actions workflows:
- **`codeql.yml`**: Performs static security analysis on TypeScript and JavaScript codebases.
- **`labeler.yml`**: Automatically applies labels to pull requests based on modified file paths (e.g., assigning `plugin` or `docs` labels).
- **`stale.yml`**: Manages inactive issues and pull requests by marking them stale after set periods of inactivity.

*Sources: [.github/workflows/codeql.yml](), [.github/workflows/labeler.yml](), [.github/workflows/stale.yml]()*

---

# Page: Release-on-Merge & npm Publishing

# Release-on-Merge & npm Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PLUGIN_PR_RULES.md](.github/PLUGIN_PR_RULES.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/plugin-pr-review-loop.yml](.github/workflows/plugin-pr-review-loop.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/release-on-merge.yml](.github/workflows/release-on-merge.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [adapters/langchain/package.json](adapters/langchain/package.json)
- [adapters/llamaindex/package.json](adapters/llamaindex/package.json)
- [adapters/mastra/package.json](adapters/mastra/package.json)
- [docs/changelog.mdx](docs/changelog.mdx)
- [docs/cloud/mcp.mdx](docs/cloud/mcp.mdx)
- [docs/hub/setup.mdx](docs/hub/setup.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/pr-review-bot.md](docs/pr-review-bot.md)
- [greptile.json](greptile.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/corsair/package.json](packages/corsair/package.json)
- [packages/corsair/tsconfig.json](packages/corsair/tsconfig.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/quaderno/package.json](packages/quaderno/package.json)
- [packages/servicenow/package.json](packages/servicenow/package.json)
- [packages/studio/package.json](packages/studio/package.json)
- [packages/tldv/package.json](packages/tldv/package.json)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/changelog-entries.json](scripts/changelog-entries.json)
- [scripts/npm-publish-errors.mjs](scripts/npm-publish-errors.mjs)
- [scripts/npm-publish-errors.test.mjs](scripts/npm-publish-errors.test.mjs)
- [scripts/pr-review/gate-main.ts](scripts/pr-review/gate-main.ts)
- [scripts/pr-review/gate.test.ts](scripts/pr-review/gate.test.ts)
- [scripts/pr-review/gate.ts](scripts/pr-review/gate.ts)
- [scripts/pr-review/loop-main.ts](scripts/pr-review/loop-main.ts)
- [scripts/pr-review/loop.test.ts](scripts/pr-review/loop.test.ts)
- [scripts/pr-review/loop.ts](scripts/pr-review/loop.ts)
- [scripts/pr-review/package-shards.test.ts](scripts/pr-review/package-shards.test.ts)
- [scripts/pr-review/package-shards.ts](scripts/pr-review/package-shards.ts)
- [scripts/pr-review/parse-greptile.test.ts](scripts/pr-review/parse-greptile.test.ts)
- [scripts/pr-review/pr-scope-main.ts](scripts/pr-review/pr-scope-main.ts)
- [scripts/pr-review/pr-scope.test.ts](scripts/pr-review/pr-scope.test.ts)
- [scripts/pr-review/pr-scope.ts](scripts/pr-review/pr-scope.ts)
- [scripts/pr-review/tsconfig.json](scripts/pr-review/tsconfig.json)
- [scripts/publish-changed.mjs](scripts/publish-changed.mjs)
- [scripts/publish-order.mjs](scripts/publish-order.mjs)
- [scripts/publish-order.test.mjs](scripts/publish-order.test.mjs)
- [scripts/release-changelog.mjs](scripts/release-changelog.mjs)
- [scripts/release-changelog.test.mjs](scripts/release-changelog.test.mjs)
- [scripts/release-on-merge.mjs](scripts/release-on-merge.mjs)
- [scripts/release-on-merge.test.mjs](scripts/release-on-merge.test.mjs)
- [scripts/typecheck-test-files.ts](scripts/typecheck-test-files.ts)
- [skills/corsair/SKILL.md](skills/corsair/SKILL.md)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This page details Corsair's automated release-on-merge pipeline and npm publishing infrastructure. Corsair manages release orchestration across its core monorepo structure—spanning the main `corsair` package [packages/corsair/package.json:2-3](), the CLI [@corsair-dev/cli package.json:2-3](), framework adapters [@corsair-dev/mastra package.json:2-3](), and over 400 plugin packages—ensuring consistent versioning, topological dependency ordering, automated changelog generation, and secure OpenID Connect (OIDC) provenance publishing to the npm registry.

---

## 1. Release Planning & Shipped-Path Detection

The release automation kicks off immediately after a pull request merges into the primary branch. The core orchestration engine, implemented in `scripts/release-on-merge.mjs`, executes the `planRelease` function to inspect git diffs, evaluate changed file paths, and map them to their respective workspace packages.

### Shipped-Path Detection Logic
To determine which packages require a new version bump and publication, the release scanner evaluates changed files against workspace boundaries defined in `pnpm-workspace.yaml` and individual `package.json` configurations.
- **Core Changes:** Modifications inside `packages/corsair/` trigger updates to the SDK core and dependents.
- **Plugin Changes:** Modifications inside `packages/<plugin-name>/` target specific scoped packages such as `@corsair-dev/github` or `@corsair-dev/todoist` [scripts/changelog-entries.json:3-4]().
- **Dependency Cascades:** Utilizing workspace metadata, transitive dependents are flagged when shared libraries or core interfaces change.

```mermaid
graph TD
    subgraph "Git Commit & PR Metadata"
      A["GitDiffParser"] --> B["planRelease"]
    end
    subgraph "Path Evaluation"
      B --> C{PathMatcher}
      C -->|"packages/corsair/*"| D["CorePackageTarget"]
      C -->|"packages/todoist/*"| E["PluginPackageTarget"]
      C -->|"adapters/mastra/*"| F["AdapterPackageTarget"]
    end
    subgraph "Output Artifacts"
      D --> G["WorkspaceReleasePlan"]
      E --> G
      F --> G
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Shipped-path detection and release planning data flow.*

**Sources:** `scripts/release-on-merge.mjs`, `scripts/changelog-entries.json` [scripts/changelog-entries.json:1-17]()

---

## 2. Topological Publication Sequencing (`publish-order.mjs`)

Because Corsair packages maintain internal interdependencies (for instance, `@corsair-dev/mcp` depends on `corsair` via workspace protocols [packages/mcp/package.json:76]()), publishing must follow a strict dependency order to prevent registry resolution errors.

The `publish-order.mjs` script performs a topological sort on the package dependency graph extracted from the monorepo workspace.

### Publication Order Layers
1. **Base Infrastructure & Core:** `corsair` and foundational database/utility modules.
2. **Plugins & Adapters:** Individual plugin integrations (`@corsair-dev/*`) and framework bridges (`@corsair-dev/mastra`, `@corsair-dev/langchain`, `@corsair-dev/llamaindex`) [packages/mcp/package.json:72-74]().
3. **Tooling & Applications:** Developer surfaces such as `@corsair-dev/cli`, `@corsair-dev/studio`, and `@corsair-dev/ui`.

```mermaid
graph TD
    subgraph "Dependency Graph Engine"
      H["publish-order.mjs"] --> I["BuildWorkspaceGraph"]
      I --> J["TopologicalSort"]
    end
    subgraph "Execution Waves"
      J --> K["Layer 1: core (corsair)"]
      K --> L["Layer 2: plugins & adapters (@corsair-dev/*)"]
      L --> M["Layer 3: tooling (cli, studio, ui)"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Topological sorting workflow in `publish-order.mjs`.*

**Sources:** `scripts/publish-order.mjs`, `packages/corsair/package.json` [packages/corsair/package.json:106-109](), `packages/mcp/package.json` [packages/mcp/package.json:70-76]()

---

## 3. Execution & Changed Package Publishing (`publish-changed.mjs`)

Once the topological release order is established, `publish-changed.mjs` iterates through the sorted list of packages, executing publication commands with appropriate environment configuration.

### Publishing Parameters
Each package is published using automated checks:
- **Registry Scope:** Public access configuration (`--access public`) is enforced for scoped `@corsair-dev/*` packages [@corsair-dev/cli package.json:69-71]().
- **Dry-Run Validation:** Local builds are validated via `pnpm run build` or target-specific scripts before network submission [packages/corsair/package.json:89]().
- **Provenance Attestation:** GitHub Actions OIDC tokens are attached to establish cryptographic proof of origin.

**Sources:** `scripts/publish-changed.mjs`, `packages/cli/package.json` [packages/cli/package.json:69-71](), `packages/corsair/package.json` [packages/corsair/package.json:89-95]()

---

## 4. Resilient Error Handling (`npm-publish-errors.mjs`)

Publishing hundreds of packages concurrently or sequentially across public registries exposes the pipeline to transient network failures, rate limiting, and authentication hiccups. The `npm-publish-errors.mjs` module intercepts registry errors and classifies them into actionable failure modes.

### Error Classification & Recovery Table

| Error Signature | Root Cause | Automated Resolution / Action |
| :--- | :--- | :--- |
| `EPUBLISHCONFLICT` | Version already exists on registry | Skip gracefully if semantic version matches; flag parity mismatch. |
| `E429` / Rate Limit | Registry throttling | Apply exponential backoff and retry publication queue. |
| `EAUTH` / Token Invalid | Expired or missing npm token | Abort pipeline and alert maintainers via GitHub Actions output. |
| Network Timeout | Transient connection drop | Retry operation up to 3 times with jitter. |

**Sources:** `scripts/npm-publish-errors.mjs`, `scripts/npm-publish-errors.test.mjs`

---

## 5. Automated Changelog Generation (`release-changelog.mjs`)

Changelogs are compiled directly from pull request metadata and structured JSON logs (`scripts/changelog-entries.json`) each time a release batch is finalized.

### Changelog Structure & Data Pipeline
- Entries track changes by package name, PR number, breaking status, and commit type (`feat`, `fix`, `refactor`) [scripts/changelog-entries.json:10-15]().
- The `release-changelog.mjs` script aggregates these updates into Markdown updates compatible with `docs/changelog.mdx` [docs/changelog.mdx:9-34]().

```mermaid
graph TD
    subgraph "Changelog Compilation"
      N["scripts/changelog-entries.json"] --> O["release-changelog.mjs"]
      O --> P["FormatMarkdownEntries"]
      P --> Q["docs/changelog.mdx"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Changelog generation pipeline.*

**Sources:** `scripts/release-changelog.mjs`, `scripts/changelog-entries.json` [scripts/changelog-entries.json:1-48](), `docs/changelog.mdx` [docs/changelog.mdx:1-35]()

---

## 6. GitHub Actions Integration & Provenance Publishing (`deploy.yml`)

The production release workflow is driven by GitHub Actions (`.github/workflows/deploy.yml` and `release-on-merge.yml`). It enforces strict security boundaries using OpenID Connect (OIDC) token exchange with npm.

### Provenance Workflow Lifecycle
1. **Checkout & Environment Setup:** The runner checks out code with full history (`fetch-depth: 0`) and sets up Node.js [@.github/workflows/pr-checks.yml:25-32]().
2. **OIDC Token Minting:** GitHub requests a short-lived token from npm.
3. **Signed Publication:** Packages are published with `--provenance`, linking the npm package version directly to the exact GitHub commit and workflow run.

**Sources:** `.github/workflows/deploy.yml`, `.github/workflows/release-on-merge.yml`, `.github/workflows/pr-checks.yml` [.github/workflows/pr-checks.yml:19-37]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PLUGIN_PR_RULES.md](.github/PLUGIN_PR_RULES.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/plugin-pr-review-loop.yml](.github/workflows/plugin-pr-review-loop.yml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)
- [.github/workflows/release-on-merge.yml](.github/workflows/release-on-merge.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [demo/testing/package.json](demo/testing/package.json)
- [demo/testing/src/scripts/test-script.ts](demo/testing/src/scripts/test-script.ts)
- [demo/testing/src/server/corsair.ts](demo/testing/src/server/corsair.ts)
- [docs/cloud/mcp.mdx](docs/cloud/mcp.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/hub/setup.mdx](docs/hub/setup.mdx)
- [docs/llms.txt](docs/llms.txt)
- [docs/plugins/workable/api.mdx](docs/plugins/workable/api.mdx)
- [docs/plugins/workable/database.mdx](docs/plugins/workable/database.mdx)
- [docs/plugins/workable/overview.mdx](docs/plugins/workable/overview.mdx)
- [docs/pr-review-bot.md](docs/pr-review-bot.md)
- [explorer/data/catalog.json](explorer/data/catalog.json)
- [explorer/data/icon-manifest.json](explorer/data/icon-manifest.json)
- [explorer/data/plugins/netsuite.json](explorer/data/plugins/netsuite.json)
- [explorer/data/plugins/sanity.json](explorer/data/plugins/sanity.json)
- [explorer/data/plugins/tldv.json](explorer/data/plugins/tldv.json)
- [explorer/data/plugins/typesafe.json](explorer/data/plugins/typesafe.json)
- [explorer/icons/googledocs.png](explorer/icons/googledocs.png)
- [explorer/icons/netsuite.png](explorer/icons/netsuite.png)
- [explorer/icons/sanity.dark.png](explorer/icons/sanity.dark.png)
- [explorer/icons/sanity.png](explorer/icons/sanity.png)
- [explorer/icons/sanity.svg](explorer/icons/sanity.svg)
- [explorer/icons/servicenow.png](explorer/icons/servicenow.png)
- [explorer/icons/typesafe.png](explorer/icons/typesafe.png)
- [greptile.json](greptile.json)
- [packages/corsair/core.ts](packages/corsair/core.ts)
- [packages/corsair/core/auth/auth-missing-message.ts](packages/corsair/core/auth/auth-missing-message.ts)
- [packages/corsair/core/client/index.ts](packages/corsair/core/client/index.ts)
- [packages/corsair/core/constants.ts](packages/corsair/core/constants.ts)
- [packages/corsair/core/endpoints/bind.ts](packages/corsair/core/endpoints/bind.ts)
- [packages/corsair/core/index.ts](packages/corsair/core/index.ts)
- [packages/corsair/core/permissions/index.ts](packages/corsair/core/permissions/index.ts)
- [packages/corsair/core/plugins/index.ts](packages/corsair/core/plugins/index.ts)
- [packages/corsair/core/webhooks/bind.ts](packages/corsair/core/webhooks/bind.ts)
- [packages/corsair/core/webhooks/index.ts](packages/corsair/core/webhooks/index.ts)
- [packages/corsair/hub.ts](packages/corsair/hub.ts)
- [packages/corsair/hub/config.ts](packages/corsair/hub/config.ts)
- [packages/corsair/hub/connect.ts](packages/corsair/hub/connect.ts)
- [packages/corsair/hub/contracts/environment.ts](packages/corsair/hub/contracts/environment.ts)
- [packages/corsair/hub/contracts/tunnel.ts](packages/corsair/hub/contracts/tunnel.ts)
- [packages/corsair/hub/delivery.ts](packages/corsair/hub/delivery.ts)
- [packages/corsair/hub/index.ts](packages/corsair/hub/index.ts)
- [packages/corsair/hub/permission.ts](packages/corsair/hub/permission.ts)
- [packages/corsair/hub/resolve-delivery-url.ts](packages/corsair/hub/resolve-delivery-url.ts)
- [packages/corsair/hub/signing/envelope.ts](packages/corsair/hub/signing/envelope.ts)
- [packages/corsair/hub/signing/index.ts](packages/corsair/hub/signing/index.ts)
- [packages/corsair/hub/types.ts](packages/corsair/hub/types.ts)
- [packages/corsair/index.ts](packages/corsair/index.ts)
- [packages/corsair/jest-yaml-transform.cjs](packages/corsair/jest-yaml-transform.cjs)
- [packages/corsair/setup/backfill.test.ts](packages/corsair/setup/backfill.test.ts)
- [packages/corsair/setup/index.ts](packages/corsair/setup/index.ts)
- [packages/corsair/setup/setup.test.ts](packages/corsair/setup/setup.test.ts)
- [packages/corsair/tests/auth-missing-message.test.ts](packages/corsair/tests/auth-missing-message.test.ts)
- [packages/corsair/tests/execute.test.ts](packages/corsair/tests/execute.test.ts)
- [packages/corsair/tests/hub-environment.test.ts](packages/corsair/tests/hub-environment.test.ts)
- [packages/corsair/tests/post-hub-connect-session.test.ts](packages/corsair/tests/post-hub-connect-session.test.ts)
- [packages/corsair/tests/provider-lists.test.ts](packages/corsair/tests/provider-lists.test.ts)
- [packages/corsair/tests/tunnel.test.ts](packages/corsair/tests/tunnel.test.ts)
- [packages/corsair/tsconfig.json](packages/corsair/tsconfig.json)
- [packages/corsair/tunnel.ts](packages/corsair/tunnel.ts)
- [packages/corsair/tunnel/browser-delivery.ts](packages/corsair/tunnel/browser-delivery.ts)
- [packages/corsair/tunnel/index.ts](packages/corsair/tunnel/index.ts)
- [packages/corsair/webhooks/index.ts](packages/corsair/webhooks/index.ts)
- [packages/corsair/workflows/execute.ts](packages/corsair/workflows/execute.ts)
- [packages/workable/package.json](packages/workable/package.json)
- [packages/workable/plugin-docs.yaml](packages/workable/plugin-docs.yaml)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/fetch-plugin-icons.ts](scripts/fetch-plugin-icons.ts)
- [scripts/npm-publish-errors.mjs](scripts/npm-publish-errors.mjs)
- [scripts/npm-publish-errors.test.mjs](scripts/npm-publish-errors.test.mjs)
- [scripts/plugin-icon-sources/SOURCES.json](scripts/plugin-icon-sources/SOURCES.json)
- [scripts/plugin-icon-sources/sanity.svg](scripts/plugin-icon-sources/sanity.svg)
- [scripts/pr-review/gate-main.ts](scripts/pr-review/gate-main.ts)
- [scripts/pr-review/gate.test.ts](scripts/pr-review/gate.test.ts)
- [scripts/pr-review/gate.ts](scripts/pr-review/gate.ts)
- [scripts/pr-review/loop-main.ts](scripts/pr-review/loop-main.ts)
- [scripts/pr-review/loop.test.ts](scripts/pr-review/loop.test.ts)
- [scripts/pr-review/loop.ts](scripts/pr-review/loop.ts)
- [scripts/pr-review/package-shards.test.ts](scripts/pr-review/package-shards.test.ts)
- [scripts/pr-review/package-shards.ts](scripts/pr-review/package-shards.ts)
- [scripts/pr-review/parse-greptile.test.ts](scripts/pr-review/parse-greptile.test.ts)
- [scripts/pr-review/pr-scope-main.ts](scripts/pr-review/pr-scope-main.ts)
- [scripts/pr-review/pr-scope.test.ts](scripts/pr-review/pr-scope.test.ts)
- [scripts/pr-review/pr-scope.ts](scripts/pr-review/pr-scope.ts)
- [scripts/pr-review/tsconfig.json](scripts/pr-review/tsconfig.json)
- [scripts/publish-changed.mjs](scripts/publish-changed.mjs)
- [scripts/publish-order.mjs](scripts/publish-order.mjs)
- [scripts/publish-order.test.mjs](scripts/publish-order.test.mjs)
- [scripts/release-changelog.mjs](scripts/release-changelog.mjs)
- [scripts/release-changelog.test.mjs](scripts/release-changelog.test.mjs)
- [scripts/release-on-merge.mjs](scripts/release-on-merge.mjs)
- [scripts/release-on-merge.test.mjs](scripts/release-on-merge.test.mjs)
- [scripts/typecheck-test-files.ts](scripts/typecheck-test-files.ts)
- [skills/corsair/SKILL.md](skills/corsair/SKILL.md)
- [tsconfig.base.json](tsconfig.base.json)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This wiki page defines the core technical terms, domain-specific concepts, and architectural constructs used throughout the Corsair codebase. It provides explicit code entity mappings and file path citations for engineers navigating the monorepo, covering core execution patterns, security layers, Hub communication, developer tooling, and CI/CD automation.

---

## Architecture, Plugins & Endpoints

### Plugin
A self-contained integration module defining interactions with a third-party service (e.g., Slack, GitHub). It encapsulates API endpoint trees, webhooks, authentication configurations, and data schemas.
*   **Implementation**: Defined by the `CorsairPlugin` shape and registered in `BaseProviders` [packages/corsair/core/constants.ts:15-386]().

### Endpoint Tree
A nested object structure containing API operations associated with a plugin. At runtime, these functions are processed, permission-checked, and bound with context.
*   **Implementation**: Bound recursively via `bindEndpointsRecursively` [packages/corsair/core/endpoints/bind.ts:87-138]().

### KeyBuilder
An optional asynchronous callback function used to dynamically construct or resolve authentication keys or parameter state from the plugin execution context.
*   **Implementation**: Passed as `keyBuilder` inside endpoint binding routines [packages/corsair/core/endpoints/bind.ts:95-95]().

### Tenant Wrapper
A multi-tenant instance returned by `createCorsair()` when multi-tenancy is enabled. It provides the `withTenant(tenantId)` method to scope API operations, entity operations, and keys to a specific tenant identifier.
*   **Implementation**: Returned by `createCorsair` [packages/corsair/core/index.ts:51-53, 119-150]().

### Entity & Event
*   **Entity**: A typed record stored in plugin-specific or core database tables (`corsair_entities`), managed via Kysely ORM entity clients [packages/corsair/core/client/index.ts:62-66]().
*   **Event**: Audit and webhook activity logs recorded in the core event tables during execution flows.

**Natural Language to Code Entity Space: Core Runtime**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'The Slack Integration'"]
        B["'Post a message endpoint'"]
        C["'Tenant Alpha Client'"]
    end

    subgraph "Code Entity Space"
        A1["CorsairPlugin (id: 'slack')"]
        B1["EndpointTree (api.chat.postMessage)"]
        C1["CorsairTenantWrapper.withTenant('alpha')"]
    end

    A --- A1
    B --- B1
    C --- C1

    C1 --> |Instantiates| B1
    A1 --> |Defines| B1
```
Sources: [packages/corsair/core/constants.ts:15-386](), [packages/corsair/core/endpoints/bind.ts:87-138](), [packages/corsair/core/index.ts:51-150]()

---

## Security, Encryption & Permissions

### KEK / DEK (Key Encryption Key & Data Encryption Key)
An envelope encryption scheme implemented via AES-256-GCM. A master Key Encryption Key (`KEK`) derives keys to encrypt unique Data Encryption Keys (`DEK`), which protect individual account credentials at rest in the database.
*   **Implementation**: Managed via encryption and key manager routines [packages/corsair/core/client/index.ts:12-14]().

### Permission Mode
A global or per-plugin policy constraint (`open`, `cautious`, `strict`, `readonly`) governing whether execution proceeds or requires human-in-the-loop approval.
*   **Implementation**: Evaluated during endpoint invocation via `activeMode` and `enforcePermission` [packages/corsair/core/endpoints/bind.ts:165-176]().

### Risk Level
Classification assigned to each endpoint operation (`read`, `write`, `destructive`). Used by permission guards and readonly scope wrappers to restrict unauthorized mutations.
*   **Implementation**: Read from `endpointMeta` entries via `assertReadonlyAllowed` [packages/corsair/core/endpoints/bind.ts:150-160]().

### Managed OAuth & Managed Pricing
*   **Managed OAuth**: Hosted OAuth flow management where Corsair handles credential exchange and client token refreshing on behalf of the application.
*   **Managed Pricing**: Per-call accounting, credit tracking, and automated refund management across cloud API calls.
*   **Implementation**: Integrated via managed pricing credentials and authentication caches [packages/corsair/core/endpoints/bind.ts:4-13]().

**Natural Language to Code Entity Space: Security & Permissions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Readonly Safe Mode'"]
        B["'Destructive Operation Risk'"]
        C["'Encrypted Tenant Secrets'"]
    end

    subgraph "Code Entity Space"
        A1["assertReadonlyAllowed() / runReadonly()"]
        B1["EndpointMetaEntry (riskLevel: 'destructive')"]
        C1["KEK/DEK Envelope Encryption (buildIntegrationKeys)"]
    end

    A --- A1
    B --- B1
    C --- C1
```
Sources: [packages/corsair/core/endpoints/bind.ts:4-176](), [packages/corsair/core/client/index.ts:12-14]()

---

## Cloud, Hub & Tunnels

### Hub
The hosted Corsair cloud plane responsible for delivery transports, project-level configuration synchronization, connection status tracking, and managed integrations.
*   **Implementation**: Configured via Hub config resolvers [packages/corsair/core/index.ts:112-112]().

### Tunnel Envelope
A cryptographically signed envelope format (`TunnelEnvelope`) transmitted over secure local tunnels to dispatch webhooks and OAuth callback payloads from the Hub to local development instances.
*   **Implementation**: Defined in tunnel transport modules [packages/corsair/index.ts:109-117]().

### Browser / Server Delivery
The dual-delivery mechanism handled by `processCorsair` and Hub request handlers, determining whether webhook/OAuth events are routed through browser contexts or direct server-to-server endpoints.
*   **Implementation**: Exported through management and tunnel entrypoints [packages/corsair/index.ts:109-117]().

### Environment Slug
Project prefix identifiers dictating operational environments: `ck_dev_` (development with loopback/tunnels), `ck_prod_` (production), and `ck_cloud_` (fully hosted cloud instances).
*   **Implementation**: Checked in client factory routing logic [packages/corsair/core/index.ts:75-79]().

### frpc
Fast Reverse Proxy client binaries (`frpc-*` platform packages) utilized by the CLI `http/tunnel` command to establish secure low-latency local webhook testing tunnels.
*   **Implementation**: Resolved via package postinstall routines and tunnel managers.

Sources: [packages/corsair/index.ts:109-117](), [packages/corsair/core/index.ts:75-112]()

---

## Execution, Introspection & MCP

### Membrane
A sandboxing security layer utilizing Node.js `node:vm` contexts to execute user scripts with isolated memory boundaries and restricted global prototypes.

### Step Memoization
Caching mechanism for workflow and script execution steps to prevent redundant calls and enable deterministic state replay.

### Backfill
Processing engine that parses `backfill.yaml` configurations and initial dataset definitions to seed core database entities during integration provisioning.
*   **Implementation**: Setup utilities processing backfill specifications [packages/corsair/index.ts:107-107]().

### Inspect & Operation
*   **Inspect**: Introspection subsystem (`core/inspect`) allowing dynamic discovery of schemas, operations, and input requirements.
*   **Operation**: A discrete executable action exposed by a plugin endpoint.
*   **Implementation**: Exposed via `listOperations` and `getSchema` [packages/corsair/index.ts:96-104]().

### MCP Tool Def (`CorsairOperationTool`)
A structured Model Context Protocol tool definition translating Corsair plugin operations into LLM-compatible tool declarations.
*   **Implementation**: Generated via `buildCorsairTools` and schema transformers [packages/corsair/index.ts:2-5]().

Sources: [packages/corsair/index.ts:2-5, 96-107]()

---

## Developer Ecosystem & Catalog

### Catalog
The centralized machine-readable JSON metadata registry (`explorer/data/catalog.json`) containing descriptions, auth types, and method counts for all 400+ plugins.
*   **Implementation**: Compiled via automated catalog builder scripts.

### Icon Manifest
The asset index (`explorer/data/icon-manifest.json`) mapping plugin identifiers to normalized remote icon domains and cached image resources.
*   **Implementation**: Generated and validated via icon fetch pipelines [explorer/data/icon-manifest.json:1-10]().

### Studio
The local developer dashboard web app (`packages/studio`) providing interfaces for running scripts, inspecting databases, viewing operations, and monitoring real-time agent chats.

Sources: [explorer/data/icon-manifest.json:1-10]()

---

## CI/CD & Automation

### Plugin Gate
A strict pull request validation check (`scripts/pr-review/gate-main.ts`) enforcing architectural and metadata rules (R1–R7) for plugin contributions.
*   **Implementation**: Executed as a dedicated CI job step [.github/workflows/pr-checks.yml:19-24]().

### Shipped Path
Release automation logic (`release-on-merge.mjs`) analyzing git diffs to detect modified packages and plan precise publishing sequences.

### Scope Lane
The PR classification workflow (`scripts/pr-review/pr-scope-main.ts`) that categorizes incoming changes into test lanes (`full`, `www`, `plugin`, etc.) to optimize CI resource allocation.
*   **Implementation**: Defined in GitHub Actions pipeline steps [.github/workflows/pr-checks.yml:38-52]().

Sources: [.github/workflows/pr-checks.yml:19-52]()