<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · page 1 Introduction to Activepieces · fetched 2026-11-13 -->

# Introduction to Activepieces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/close-external-prs.yml](.github/workflows/close-external-prs.yml)
- [.github/workflows/smoke-test.yml](.github/workflows/smoke-test.yml)
- [.typos.toml](.typos.toml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [benchmark/oom-code.js](benchmark/oom-code.js)
- [bun.lock](bun.lock)
- [docker-compose.yml](docker-compose.yml)
- [docs/handbook/engineering/playbooks/pr-review-sla.mdx](docs/handbook/engineering/playbooks/pr-review-sla.mdx)
- [docs/install/reference/breaking-changes-unreleased.mdx](docs/install/reference/breaking-changes-unreleased.mdx)
- [package.json](package.json)
- [packages/pieces/community/ai/package.json](packages/pieces/community/ai/package.json)
- [packages/pieces/community/ai/src/index.ts](packages/pieces/community/ai/src/index.ts)
- [packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts](packages/pieces/community/ai/src/lib/actions/agents/run-agent.ts)
- [packages/pieces/community/ai/src/lib/actions/image/generate-image.ts](packages/pieces/community/ai/src/lib/actions/image/generate-image.ts)
- [packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts](packages/pieces/community/ai/src/lib/actions/text/ask-ai.ts)
- [packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts](packages/pieces/community/ai/src/lib/actions/text/summarize-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts](packages/pieces/community/ai/src/lib/actions/utility/classify-text.ts)
- [packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts](packages/pieces/community/ai/src/lib/actions/utility/extract-structured-data.ts)
- [packages/pieces/community/ai/src/lib/common/props.test.ts](packages/pieces/community/ai/src/lib/common/props.test.ts)
- [packages/pieces/community/ai/src/lib/common/props.ts](packages/pieces/community/ai/src/lib/common/props.ts)
- [packages/pieces/community/ai/src/lib/common/web-search.ts](packages/pieces/community/ai/src/lib/common/web-search.ts)
- [packages/pieces/community/lever/.eslintrc.json](packages/pieces/community/lever/.eslintrc.json)
- [packages/pieces/community/lever/README.md](packages/pieces/community/lever/README.md)
- [packages/pieces/community/lever/package.json](packages/pieces/community/lever/package.json)
- [packages/pieces/community/lever/src/index.ts](packages/pieces/community/lever/src/index.ts)
- [packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts](packages/pieces/community/lever/src/lib/actions/add-feedback-to-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/get-opportunity.ts](packages/pieces/community/lever/src/lib/actions/get-opportunity.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-feedback.ts)
- [packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts](packages/pieces/community/lever/src/lib/actions/list-opportunity-forms.ts)
- [packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts](packages/pieces/community/lever/src/lib/actions/update-opportunity-stage.ts)
- [packages/pieces/community/lever/src/lib/common.ts](packages/pieces/community/lever/src/lib/common.ts)
- [packages/pieces/community/lever/tsconfig.json](packages/pieces/community/lever/tsconfig.json)
- [packages/pieces/community/lever/tsconfig.lib.json](packages/pieces/community/lever/tsconfig.lib.json)
- [packages/server/api/src/app/pieces/piece-install-service.ts](packages/server/api/src/app/pieces/piece-install-service.ts)
- [packages/server/worker/package.json](packages/server/worker/package.json)
- [packages/web/src/features/pieces/components/install-piece-dialog.tsx](packages/web/src/features/pieces/components/install-piece-dialog.tsx)
- [smoke-test/verify-memory-limit.sh](smoke-test/verify-memory-limit.sh)
- [smoke-test/verify-s3.sh](smoke-test/verify-s3.sh)
- [tsconfig.base.json](tsconfig.base.json)

</details>



This page serves as the entry point to the Activepieces documentation, introducing its purpose, key features, high-level architecture, and deployment model. As a parent page, it provides a broad overview and links to detailed child pages for specific domains.

For detailed coverage of fundamental terms, see [Core Concepts](#1.1). For edition differences, licensing, and billing integration, see [Editions and Licensing](#1.2).

Sources: [README.md:22-55](), [package.json:1-4]()

## What is Activepieces?

Activepieces is an open-source workflow automation platform positioned as an extensible, AI-first alternative to Zapier. It enables users to build automated workflows (called "flows") connecting hundreds of third-party SaaS applications through a visual React-based canvas.

Key platform characteristics include:
- **Type-Safe Extensibility**: All integrations ("pieces") are written in TypeScript as npm packages [README.md:51-68]().
- **Open Ecosystem**: Integrations are versioned and published directly to npmjs.com, with strong community contribution [README.md:63-65]().
- **AI-First Design**: Native support for AI providers and agent runtimes via `@activepieces/ai-providers` and community AI pieces [README.md:71]().
- **MCP Server Support**: Pieces can expose themselves as Model Context Protocol (MCP) servers for LLM tool use in Claude Desktop, Cursor, or Windsurf [README.md:52-65]().
- **Human in the Loop**: Durable pause/resume using waitpoints and built-in human input interfaces like Chat and Forms [README.md:77-79]().

Sources: [README.md:22-80](), [package.json:1-10]()

## High-Level Architecture

Activepieces follows a distributed, horizontally scalable architecture separating API handling, job queuing, and background execution workers.

```mermaid
graph TB
    subgraph "ClientLayer"
        BrowserUI["BrowserUI"]
    end

    subgraph "ApplicationLayer"
        FastifyAPI["FastifyAPI\npackages/server/api"]
        BullMQ["BullMQ\nRedis Broker"]
        WorkerProcess["WorkerProcess\npackages/server/worker"]
        EngineRuntime["EngineRuntime\npackages/server/engine"]
    end

    subgraph "DataLayer"
        TypeORM["TypeORM\nPostgres/PGVector"]
    end

    BrowserUI -- "HTTP/WebSockets" --> FastifyAPI
    FastifyAPI -- "Enqueue Run" --> BullMQ
    WorkerProcess -- "Dequeue Job" --> BullMQ
    WorkerProcess -- "Spawns Sandbox" --> EngineRuntime
    FastifyAPI -- "Persists State" --> TypeORM
    WorkerProcess -- "Persists Logs" --> TypeORM
```
*Diagram 1: System Architecture bridging high-level service roles to codebase entities (`FastifyAPI`, `WorkerProcess`, `EngineRuntime`, `BullMQ`, `TypeORM`).*

Sources: [docker-compose.yml:1-57](), [packages/server/worker/package.json:1-53](), [package.json:115-131]()

## Monorepo Layout and Package Organization

The repository is structured as a Turborepo monorepo managed by `bun` [package.json:4-10,108](). Workspaces and packages are clearly partitioned into core apps, execution libraries, and pieces.

```mermaid
graph TD
    subgraph "CoreApps"
        Web["@activepieces/web\npackages/web"]
        API["api\npackages/server/api"]
        Worker["worker\npackages/server/worker"]
        Engine["@activepieces/engine\npackages/server/engine"]
    end

    subgraph "SharedLibs"
        Shared["@activepieces/shared\npackages/core/shared"]
        CoreUtils["@activepieces/core-utils\npackages/core/utils"]
    end

    subgraph "PiecesEcosystem"
        PiecesFramework["@activepieces/pieces-framework\npackages/pieces/framework"]
        CommunityPieces["community-pieces\npackages/pieces/community/*"]
    end

    API --> Shared
    Worker --> Shared
    CommunityPieces --> PiecesFramework
    API --> CoreUtils
```
*Diagram 2: Monorepo Package Organization linking natural language library concepts to concrete workspace directories.*

Path aliases are configured globally in `tsconfig.base.json` to simplify cross-package imports (e.g. `@activepieces/shared` pointing to `packages/core/shared/src/index.ts`) [tsconfig.base.json:19-25]().

Sources: [package.json:115-131](), [tsconfig.base.json:1-26]()

## Core Concepts and Extensibility Overview

Activepieces models automation around several fundamental entities:
- **Flows & FlowVersions**: Graph representations of triggers and steps.
- **Pieces**: Encapsulated integration plugins containing **Triggers** (events starting a flow) and **Actions** (tasks performed during execution).
- **Flow Runs & Waitpoints**: Execution instances tracking step outputs, logs, and durable pauses.
- **Projects & Platforms**: Multi-tenant containers for resource segregation and user management.

*For detailed definitions, architecture of execution, and terminology, see [Core Concepts](#1.1).*

Sources: [tsconfig.base.json:19-26](), [README.md:51-80]()

## Editions, Licensing, and Deployment

Activepieces is distributed under a dual-license model:
- **Community Edition**: Licensed under MIT, containing core automation features and community pieces [README.md:113-115]().
- **Enterprise Edition**: Commercial license providing advanced security, RBAC, SAML, Git sync, and enterprise integrations [README.md:113-115]().

Feature gating is controlled via feature flags and environment configurations such as `AP_EDITION`. Deployment is fully containerized, supporting single-node setups via `docker-compose.yml` (running app and worker containers backed by PostgreSQL and Redis) as well as horizontal scale-out [docker-compose.yml:1-57]().

*For detailed comparisons of editions, licensing validation, and billing integration, see [Editions and Licensing](#1.2).*

Sources: [README.md:113-118](), [docker-compose.yml:1-57]()

---

**Next Steps:**
- For core terminology and flow execution model, see [Core Concepts](#1.1)
- For editions, licensing, and feature flags, see [Editions and Licensing](#1.2)
- For deep architectural specifications, see [System Architecture](#2)

---

