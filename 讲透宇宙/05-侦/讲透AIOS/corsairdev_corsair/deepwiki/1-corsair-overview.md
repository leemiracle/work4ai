<!-- source: DeepWiki mcp.deepwiki.com · repo corsairdev/corsair · page 1 Corsair Overview · fetched 2026-11-16 -->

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

