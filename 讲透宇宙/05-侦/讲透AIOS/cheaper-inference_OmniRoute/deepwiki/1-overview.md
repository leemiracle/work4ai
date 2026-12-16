<!-- source: DeepWiki mcp.deepwiki.com · repo cheaper-inference/OmniRoute · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/feature.md](.github/PULL_REQUEST_TEMPLATE/feature.md)
- [.github/labels.yml](.github/labels.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md](changelog.d/fixes/18666-token-bulk-refresh-serie-sans-connectionid.md)
- [changelog.d/maintenance/19066-drop-react18-json-view.md](changelog.d/maintenance/19066-drop-react18-json-view.md)
- [config/quality/dependency-allowlist.json](config/quality/dependency-allowlist.json)
- [docs/architecture/ARCHITECTURE.md](docs/architecture/ARCHITECTURE.md)
- [docs/architecture/CODEBASE_DOCUMENTATION.md](docs/architecture/CODEBASE_DOCUMENTATION.md)
- [docs/architecture/MODIFICATION_SCENARIOS.md](docs/architecture/MODIFICATION_SCENARIOS.md)
- [docs/architecture/REPOSITORY_MAP.md](docs/architecture/REPOSITORY_MAP.md)
- [docs/architecture/meta.json](docs/architecture/meta.json)
- [docs/frameworks/OPEN_SSE_ARCHITECTURE.md](docs/frameworks/OPEN_SSE_ARCHITECTURE.md)
- [docs/openapi.yaml](docs/openapi.yaml)
- [docs/ops/BUILD_WARNINGS.md](docs/ops/BUILD_WARNINGS.md)
- [docs/ops/HARD_RULES_DETAIL.md](docs/ops/HARD_RULES_DETAIL.md)
- [docs/ops/RELEASE_CHECKLIST.md](docs/ops/RELEASE_CHECKLIST.md)
- [docs/ops/RELEASE_STRATEGY.md](docs/ops/RELEASE_STRATEGY.md)
- [docs/ops/WORKTREE_ISOLATION.md](docs/ops/WORKTREE_ISOLATION.md)
- [docs/ops/meta.json](docs/ops/meta.json)
- [docs/security/ERROR_SANITIZATION.md](docs/security/ERROR_SANITIZATION.md)
- [electron/package-lock.json](electron/package-lock.json)
- [electron/package.json](electron/package.json)
- [llm.txt](llm.txt)
- [open-sse/package.json](open-sse/package.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/openapi.yaml](public/openapi.yaml)
- [scripts/build/publicOpenApi.mjs](scripts/build/publicOpenApi.mjs)
- [scripts/release/dry-run-lts-cut.mjs](scripts/release/dry-run-lts-cut.mjs)
- [scripts/release/sync-labels.mjs](scripts/release/sync-labels.mjs)
- [src/app/api/token-health/route.ts](src/app/api/token-health/route.ts)
- [tests/unit/build/file-size-baseline-shape.test.ts](tests/unit/build/file-size-baseline-shape.test.ts)
- [tests/unit/build/public-openapi-artifact-18331.test.ts](tests/unit/build/public-openapi-artifact-18331.test.ts)
- [tests/unit/dry-run-lts-cut.test.ts](tests/unit/dry-run-lts-cut.test.ts)
- [tests/unit/electron-lockfile-closure-18452.test.ts](tests/unit/electron-lockfile-closure-18452.test.ts)
- [tests/unit/electron-lockfile-peers-18781.test.ts](tests/unit/electron-lockfile-peers-18781.test.ts)
- [tests/unit/error-message-sanitization.test.ts](tests/unit/error-message-sanitization.test.ts)
- [tests/unit/sync-labels.test.ts](tests/unit/sync-labels.test.ts)

</details>



## Purpose and scope

OmniRoute is a local-first AI API proxy and router. It exposes an OpenAI-compatible endpoint and routes requests to multiple AI providers, with features including load balancing, failover, and usage tracking [docs/openapi.yaml:5-8](). This page introduces the system, its main concepts, and the repository at a high level; detailed setup and directory guidance belongs in the child pages.

Sources: [docs/openapi.yaml:5-8]()

## What is OmniRoute?

OmniRoute provides a single interface between client applications and provider APIs, helping manage provider credentials, model access, and differing request formats. Its documented API includes OpenAI-compatible chat, Responses, embeddings, images, audio, and other endpoint families [docs/openapi.yaml:30-53](). The repository describes OmniRoute as supporting 393 providers; availability and capabilities depend on configured providers and their terms [README.md:64-76]().

Core concepts include providers and their connections, models in a shared catalog, combos for multi-target routing, and translators for working across API formats. Routing and resilience are implemented across the application and streaming-engine workspaces; this overview leaves their execution details to the routing and provider pages [AGENTS.md:34-42](). For install options, environment configuration, and first-run setup, see [Getting Started & Configuration](#1.1). For a directory-by-directory tour, see [Repository Map & Workspaces](#1.2).

Sources: [docs/openapi.yaml:30-53](), [README.md:64-76](), [AGENTS.md:34-42]()

### Core concepts mapped to code

This diagram connects user-facing terms to named code areas that help orient further exploration; it is not a complete request-flow diagram.

```mermaid
flowchart LR
    Client["Client application"] --> Endpoint["OpenAI-compatible API"]
    Endpoint --> Route["src/app/api/v1/"]
    Route --> Handler["open-sse/handlers/"]
    Handler --> Combo["Combo routing"]
    Combo --> Service["open-sse/services/"]
    Service --> Executor["open-sse/executors/"]
    Executor --> Provider["AI provider"]
    Handler --> Translator["open-sse/translator/"]
```

Sources: [AGENTS.md:34-39]()

### Repository areas mapped to system responsibilities

The repository separates the web application and API routes from the streaming engine, CLI entry points, shared workspaces, and desktop wrapper [docs/architecture/CODEBASE_DOCUMENTATION.md:52-71](). The root package declares `open-sse`, `packages/browser-pool`, and `packages/ui-kit` as npm workspaces [package.json:69-73]().

```mermaid
flowchart TB
    User["User or agent"] --> CLI["bin/omniroute.mjs"]
    User --> Dashboard["src/app/"]
    CLI --> App["OmniRoute application"]
    Dashboard --> App
    App --> Engine["open-sse/"]
    Engine --> Providers["Provider dispatch"]
    App --> Database["src/lib/db/"]
    App --> UI["packages/ui-kit"]
    Desktop["electron/"] --> App
    Workspace["packages/browser-pool"] --> App
```

Sources: [docs/architecture/CODEBASE_DOCUMENTATION.md:52-71](), [package.json:6-8](), [package.json:69-73]()

## Monorepo Layout

OmniRoute uses a root package and npm workspaces to organize the application, streaming engine, and shared packages [package.json:69-73](). The repository map below is intentionally brief; see [Repository Map & Workspaces](#1.2) for the detailed directory tour.

| Area | High-level role |
|---|---|
| `src/` | Next.js application: App Router pages and APIs, libraries, domain logic, and server modules [docs/architecture/CODEBASE_DOCUMENTATION.md:76-96]() |
| `open-sse/` | Streaming engine workspace for provider dispatch, protocol translation, and SSE streaming [open-sse/package.json:1-6]() |
| `bin/` | CLI entry points, including the `omniroute` executable [package.json:6-8]() |
| `electron/` | Desktop application and packaging configuration [electron/package.json:1-5]() |
| `packages/` | Shared workspaces, including `packages/browser-pool` and `packages/ui-kit` [package.json:69-73]() |
| `@omniroute/` | Package namespace included in the root package’s published files [package.json:10-16]() |
| `tests/`, `scripts/`, `docs/` | Tests, build and development tooling, and project documentation [docs/architecture/CODEBASE_DOCUMENTATION.md:60-65]() |

Sources: [package.json:6-8](), [package.json:10-16](), [package.json:69-73](), [open-sse/package.json:1-6](), [electron/package.json:1-5](), [docs/architecture/CODEBASE_DOCUMENTATION.md:52-71](), [docs/architecture/CODEBASE_DOCUMENTATION.md:76-96]()

## Getting Started & Configuration

OmniRoute provides a CLI entry point through the npm package, and the repository also defines Docker and Electron-related run and packaging workflows [package.json:6-8](), [package.json:138-143](). Configuration includes environment-variable support; the root package includes `.env.example` among its published files [package.json:10-26]().

For installation paths, environment variables, feature flags, and first-run setup, see [Getting Started & Configuration](#1.1).

Sources: [package.json:6-8](), [package.json:10-26](), [package.json:138-143]()

---

