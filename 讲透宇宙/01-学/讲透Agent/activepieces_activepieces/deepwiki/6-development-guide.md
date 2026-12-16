<!-- source: DeepWiki mcp.deepwiki.com · repo activepieces/activepieces · page 6 Development Guide · fetched 2026-11-13 -->

# Development Guide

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



This document provides a practical guide for developers to set up their environment, understand the build system, and contribute to the Activepieces codebase. It serves as a high-level entry point for technical contributors.

For detailed information on specific areas, refer to the child pages:
- [Setup Development Environment](#6.1) — Document Node/bun version requirements, docker-compose.dev for PostgreSQL/Redis, dev scripts, husky git hooks, dev seeds, and DevContainer/Codespaces setup.
- [Build and Deployment](#6.2) — Explain the Turborepo build system, production builds, Docker multi-stage process, CI/CD GitHub Actions (staging, cloud gate, canary, self-hosted release), and release workflow.
- [Flow Operations and Versioning](#6.3) — Document FlowOperationType enum, flowOperations.apply, version state machine (DRAFT vs LOCKED), publish utils/approval, and how UI operations trigger backend updates.
- [Testing Strategy](#6.4) — Document unit tests, API integration tests (ce/ee/cloud), engine and worker tests, Playwright e2e scenarios, smoke-test scripts (S3, memory limits, delay), and benchmark tooling.
- [Knowledge Base and Agent Skills](#6.5) — Document the in-repo engineering knowledge base (brain/knowledge: decisions ADRs, domain notes) and AI coding-agent assets (.agents/skills, .claude rules, .cursor rules), plus CODEOWNERS and contribution/PR review policies.

---

## Codebase Organization

Activepieces is managed as a monorepo using **Bun** (version `1.4.4` specified as `packageManager`) [package.json:4]() and orchestrated via **Turborepo** [package.json:108](). The repository is organized into core applications, shared libraries, and an extensive collection of pieces.

### Logical Component Mapping

The following diagram bridges the natural language concepts of the system to their specific code entities.

**System Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        API["REST API Server"]
        Execution["Flow Execution Engine"]
        Worker["Background Job Worker"]
        UI["Web Dashboard & Builder"]
        Pieces["Integrations (Pieces)"]
    end

    subgraph "Code Entity Space"
        ServerAPI["packages/server/api"]
        EnginePkg["packages/server/engine"]
        WorkerPkg["packages/server/worker"]
        WebPkg["packages/web"]
        CommunityPieces["packages/pieces/community"]
        FrameworkPkg["packages/pieces/framework"]
    end

    API --- ServerAPI
    Execution --- EnginePkg
    Worker --- WorkerPkg
    UI --- WebPkg
    Pieces --- CommunityPieces
    Pieces --- FrameworkPkg
```

**Sources:** [package.json:4](), [package.json:108]()

---

## Development Environment

The development environment relies on **Bun** as the package manager [package.json:4]() and script runner for tasks like `dev` and testing [package.json:24](). 

### Local Infrastructure
For local development, containerized infrastructure via Docker Compose provisions PostgreSQL (with `pgvector`) and Redis instances [docker-compose.yml:32-52](). The services are structured into application runtime containers (`AP_CONTAINER_TYPE=APP`) and background processing workers (`AP_CONTAINER_TYPE=WORKER`) [docker-compose.yml:13-25]().

For details, see [Setup Development Environment](#6.1).

**Sources:** [package.json:4](), [package.json:24](), [docker-compose.yml:1-52]()

---

## Build and Deployment

The build pipeline relies on Turborepo workspaces and scripts defined in `package.json` [package.json:17-25](). CI/CD workflows coordinate verification gates, smoke tests, and multi-architecture container deployments [.github/workflows/smoke-test.yml:1-35]().

### Production Build Flow
```mermaid
sequenceDiagram
    participant Source as Source Code
    participant Turbo as Turbo Build
    participant Dist as Output Directories
    participant Runtime as Production Image

    Source->>Turbo: bun run dev / build
    Note over Turbo: Filters web, api, worker, engine
    Turbo->>Dist: Generates Bundles
    Dist->>Runtime: COPY artifacts
    Note over Runtime: Production deployment
```

For details, see [Build and Deployment](#6.2).

**Sources:** [package.json:17-25](), [.github/workflows/smoke-test.yml:1-46]()

---

## Flow Operations and Versioning

Flows operate under a version state machine where updates apply to `DRAFT` versions via structured operations (`FlowOperationType`), transitioning to `LOCKED` states upon publishing. UI interactions dispatch these updates to the backend services.

For details, see [Flow Operations and Versioning](#6.3).

**Sources:** [README.md:91-91]()

---

## Testing Strategy

The testing architecture spans unit tests, API integration tests (`test-ce`, `test-ee`, `test-cloud`), engine/worker test suites, and robust Playwright end-to-end scenarios [package.json:28-38](). Specialized smoke tests and memory stability checks run under different sandboxing modes [.github/workflows/smoke-test.yml:17-28]().

For details, see [Testing Strategy](#6.4).

**Sources:** [package.json:28-38](), [.github/workflows/smoke-test.yml:17-35]()

---

## Knowledge Base and Agent Skills

Activepieces maintains an in-repo engineering knowledge base covering architectural decision records (ADRs) and domain notes, alongside AI coding-agent assets (such as `.agents/skills`, `.claude` rules, and `.cursor` rules) to guide development and pull request reviews.

For details, see [Knowledge Base and Agent Skills](#6.5).

**Sources:** [README.md:49-55]()

---

