<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/AGENTS.md](.agents/AGENTS.md)
- [.agents/skills/cursor-agents-workflow/SKILL.md](.agents/skills/cursor-agents-workflow/SKILL.md)
- [.agents/skills/cursor-agents-workflow/agents/openai.yaml](.agents/skills/cursor-agents-workflow/agents/openai.yaml)
- [.agents/skills/frontend-browser-review/SKILL.md](.agents/skills/frontend-browser-review/SKILL.md)
- [.agents/skills/git-workflow/SKILL.md](.agents/skills/git-workflow/SKILL.md)
- [.agents/skills/langfuse-codebase-navigator/SKILL.md](.agents/skills/langfuse-codebase-navigator/SKILL.md)
- [.agents/skills/langfuse-codebase-navigator/references/repository-map.md](.agents/skills/langfuse-codebase-navigator/references/repository-map.md)
- [.agents/skills/linear-agent-writes/SKILL.md](.agents/skills/linear-agent-writes/SKILL.md)
- [.agents/skills/linear-context-handover/SKILL.md](.agents/skills/linear-context-handover/SKILL.md)
- [.agents/skills/linear-context-handover/scripts/lf-context.sh](.agents/skills/linear-context-handover/scripts/lf-context.sh)
- [.agents/skills/linear-work-rhythm/SKILL.md](.agents/skills/linear-work-rhythm/SKILL.md)
- [.agents/skills/skill-creator/SKILL.md](.agents/skills/skill-creator/SKILL.md)
- [.github/workflows/label-cursor-prs.yml](.github/workflows/label-cursor-prs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [ee/AGENTS.md](ee/AGENTS.md)
- [ee/LICENSE](ee/LICENSE)
- [scripts/github/is-cursor-pr.mjs](scripts/github/is-cursor-pr.mjs)
- [scripts/github/label-cursor-prs.test.mjs](scripts/github/label-cursor-prs.test.mjs)
- [turbo.json](turbo.json)
- [web/AGENTS.md](web/AGENTS.md)
- [web/src/ee/README.md](web/src/ee/README.md)

</details>



This page serves as the high-level parent entry point for developers aiming to set up a local Langfuse development environment. It outlines the core concepts of installation, environment configuration, and running services, while directing readers to dedicated child pages for detailed instructions and technical specifics [CONTRIBUTING.md:130-134]().

Sources:
[CONTRIBUTING.md:130-134]()

---

## Installation & Setup

To begin local development, ensure you have the appropriate prerequisites installed on your machine, including Node.js 24 as specified in `.nvmrc` and the `pnpm` version pinned in `package.json` [CONTRIBUTING.md:133-134](). Langfuse uses a monorepo structure managed via `pnpm` and `turbo` [CONTRIBUTING.md:117-118](), encompassing the main `web` application, the asynchronous `worker` application, shared code under `packages/shared`, the Rust native addon `packages/native`, and enterprise features in `ee/` [CONTRIBUTING.md:120-128]().

For complete, step-by-step instructions covering prerequisites, dependency installation with `pnpm`, and initial database setup, see the child page: [Installation & Setup](#2.1).

Sources:
[CONTRIBUTING.md:117-128](), [CONTRIBUTING.md:133-134]()

---

## Environment Configuration

The `web` and `worker` services rely on environment variables to establish connections with backend storage and queuing systems such as PostgreSQL, ClickHouse, Redis, and S3-compatible blob storage. Local configuration templates provide sample values that must be configured prior to starting services.

Refer to the child page [Environment Configuration](#2.2) for detailed documentation of environment variables required for the web and worker services, including database URLs, Redis configuration, API keys, and feature flags.

Sources:
[CONTRIBUTING.md:116-124]()

---

## Running Services

Langfuse architecture splits runtime execution into two core background and foreground processes: the Next.js `web` application and the BullMQ-backed `worker` service [CONTRIBUTING.md:120-121](). Development tasks are orchestrated using `turbo` tasks such as `dev:web` and `dev:worker`, alongside Prisma database migrations and seeding commands [turbo.json:46-62](), [turbo.json:70-79]().

Detailed instructions on how to start web and worker services, execute migrations, and seed sample data can be found in the child page: [Running Services](#2.3).

Sources:
[CONTRIBUTING.md:120-121](), [turbo.json:46-62](), [turbo.json:70-79]()

---

## Natural Language to Code Entity Space

The following diagrams bridge Langfuse’s conceptual developer components to their specific codebase entities and configurations, aiding navigation from documentation to implementation.

### System Services to Codebase Packages

```mermaid
flowchart LR
    Web[""web/ (Next.js App)""]
    Worker[""worker/ (BullMQ Consumers)""]
    Shared[""packages/shared/ (Shared Code)""]
    Native[""packages/native/ (Rust Addon)""]
    EE[""ee/ (Enterprise Features)""]

    Web -->|"Imports"| Shared
    Worker -->|"Imports"| Shared
    Worker -->|"Loads in-process"| Native
    EE -->|"Consumed by"| Web
    EE -->|"Consumed by"| Worker
    EE -->|"Consumed by"| Shared
```

This diagram illustrates how the `web` and `worker` packages consume shared domain logic from `packages/shared/`, while enterprise modules in `ee/` extend both services [CONTRIBUTING.md:120-128](). Additionally, the `worker` package loads the Rust native addon from `packages/native/` [CONTRIBUTING.md:124-124]().

Sources:
[CONTRIBUTING.md:120-128]()

### Infrastructure Services to Turbo Tasks & Environment Configuration

```mermaid
flowchart LR
    MigrationTask[""db:migrate (turbo.json)""]
    SeedTask[""db:seed (turbo.json)""]
    DevWeb[""dev:web (turbo.json)""]
    DevWorker[""dev:worker (turbo.json)""]

    Postgres[""PostgreSQL (Prisma ORM)""]
    Redis[""Redis / Valkey (BullMQ)""]
    ClickHouse[""ClickHouse (OLAP)""]

    MigrationTask -->|"Applies schema"| Postgres
    SeedTask -->|"Populates fixtures"| Postgres
    DevWeb -->|"Launches Next.js"| Postgres
    DevWorker -->|"Launches Workers"| Redis
    DevWorker -->|"Writes events"| ClickHouse
```

This diagram maps turbo tasks defined in `turbo.json` to underlying database and queue infrastructure [turbo.json:46-79](), showing how development commands interact with PostgreSQL, Redis, and ClickHouse.

Sources:
[turbo.json:46-79]()

---

## Sub-pages

For detailed, step-by-step guidance to get your local Langfuse environment up and running, please consult these linked child pages:

| Page | Summary |
|---|---|
| [Installation & Setup](#2.1) | Covers system prerequisites, `pnpm` dependency installation, and database initialization |
| [Environment Configuration](#2.2) | Details environment variables needed by the web and worker services |
| [Running Services](#2.3) | Explains running the Next.js web server, BullMQ worker, running migrations, and seeding data |

Sources:
[CONTRIBUTING.md:116-134](), [turbo.json:46-79]()

---

