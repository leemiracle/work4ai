<!-- source: DeepWiki mcp.deepwiki.com · repo actualbudget/actual · page 9 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/cut-release-branch.yml](.github/workflows/cut-release-branch.yml)
- [.github/workflows/release-notes.yml](.github/workflows/release-notes.yml)
- [.github/workflows/size-compare.yml](.github/workflows/size-compare.yml)
- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [packages/api/vite.config.mts](packages/api/vite.config.mts)
- [packages/ci-actions/vitest.config.mts](packages/ci-actions/vitest.config.mts)
- [packages/component-library/.storybook/main.ts](packages/component-library/.storybook/main.ts)
- [packages/component-library/vitest.web.config.ts](packages/component-library/vitest.web.config.ts)
- [packages/desktop-client/vite.config.mts](packages/desktop-client/vite.config.mts)
- [packages/loot-core/vite.config.mts](packages/loot-core/vite.config.mts)
- [packages/loot-core/vite.desktop.config.mts](packages/loot-core/vite.desktop.config.mts)
- [packages/loot-core/vitest.config.ts](packages/loot-core/vitest.config.ts)
- [packages/loot-core/vitest.web.config.ts](packages/loot-core/vitest.web.config.ts)
- [packages/sync-server/vitest.config.ts](packages/sync-server/vitest.config.ts)
- [upcoming-release-notes/react-compiler-js-ts.md](upcoming-release-notes/react-compiler-js-ts.md)

</details>



This guide covers the development practices, tooling, and workflow for contributing to Actual Budget. It provides an overview of how to set up a development environment, work with the monorepo structure, and use the development scripts and tools.

## Child Pages

- **[Build System & Scripts](#9.1)** — Detailed documentation on Yarn workspaces, build scripts, package compilation, and the `kcab` worker lifecycle.
- **[Docker Deployment](#9.2)** — Cover Docker image builds, multi-platform support, edge vs stable builds, and container configuration.
- **[Code Quality & Testing](#9.3)** — Explain linting (`oxlint`), formatting, testing setup, CI/CD workflows, and AI agent configuration (`AGENTS.md`, `.claude/`).
- **[Development Container](#9.4)** — Document the devcontainer setup for consistent development environments.
- **[Release Process & CI/CD](#9.5)** — Document the release lifecycle, versioning, and GitHub Actions workflows for Electron and NPM.

## Development Environment Requirements

Actual requires specific versions of Node.js and Yarn to ensure consistent development and build processes:

| Tool | Required Version | Purpose |
|------|-----------------|---------|
| Node.js | >= 20 | Runtime environment for build and API packages |
| Yarn | ^4.x (Berry) | Package manager with workspace support |

**Sources:** [.github/workflows/check.yml:100](), [packages/api/vite.config.mts:50](), [.gitignore:51-58]()

### Initial Setup

Clone the repository and install dependencies using Yarn workspaces:

```bash
git clone https://github.com/actualbudget/actual.git
cd actual
yarn install
```

The installation process uses Yarn workspaces to link all packages in the monorepo, handling inter-package dependencies automatically.

## Monorepo Architecture

Actual uses Yarn workspaces to manage a monorepo. This architecture allows sharing code between different deployment targets while maintaining clear boundaries between concerns.

### System Map: Logic to Code Entities

The following diagram maps high-level system components to their corresponding package locations in the repository.

```mermaid
graph TB
    subgraph "Client Applications"
        Web["desktop-client<br/>(packages/desktop-client)"]
        Electron["desktop-electron<br/>(packages/desktop-electron)"]
        Mobile["mobile-client<br/>(packages/mobile-client)"]
    end
    
    subgraph "Core & Logic"
        LootCore["loot-core<br/>(packages/loot-core)"]
        CRDT["@actual-app/crdt<br/>(packages/crdt)"]
        Components["@actual-app/components<br/>(packages/component-library)"]
    end
    
    subgraph "Server & API"
        SyncServer["@actual-app/sync-server<br/>(packages/sync-server)"]
        API["@actual-app/api<br/>(packages/api)"]
        CLI["@actual-app/cli<br/>(packages/cli)"]
    end
    
    Web --> Components
    Web --> LootCore
    Electron --> Web
    LootCore --> CRDT
    SyncServer --> CRDT
    API --> LootCore
    CLI --> API
```

**Sources:** [packages/desktop-client/vite.config.mts:88-98](), [packages/api/vite.config.mts:13-14](), [packages/loot-core/vite.config.mts:11](), [.github/workflows/build.yml:38-182]()

## Development Workflow

### Build Pipeline

The build system relies on Vite and Vitest. The "backend" logic of the client (known as `kcab`, which is "back" backwards) is built as a separate worker in `loot-core`.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Vite as Vite (desktop-client)
    participant Worker as kcab.worker (loot-core)
    participant Dist as lib-dist/browser
    
    Dev->>Vite: Edits Source
    Vite->>Worker: Spawn "yarn vite build --watch"
    Worker->>Dist: Generate kcab.worker.[hash].js
    Dist-->>Vite: addWatchers() detects static-changed
    Vite-->>Dev: HMR / Static-Changed event
```

**Sources:** [packages/desktop-client/vite.config.mts:33-47](), [packages/desktop-client/vite.config.mts:160-188](), [packages/loot-core/vite.config.mts:20-26]()

### Key Build Artifacts

| Artifact | Source Package | Destination |
|----------|----------------|-------------|
| `kcab.worker.[hash].js` | `loot-core` | `desktop-client/public/kcab` |
| `sql-wasm.wasm` | `@actual-app/core` | `desktop-client/public/sql-wasm.wasm` |
| `migrations/` | `loot-core` | `desktop-client/public/data/migrations` |
| `actual-api.tgz` | `api` | `packages/api/actual-api.tgz` |

**Sources:** [packages/desktop-client/vite.config.mts:128-136](), [packages/desktop-client/vite.config.mts:189-203](), [.github/workflows/build.yml:51-52]()

## Testing Infrastructure

Actual uses a multi-layered testing strategy, primarily powered by Vitest and Playwright.

| Command | Scope | Tool |
|---------|-------|------|
| `yarn test` | Unit/Integration | Vitest |
| `yarn lint` | Static Analysis | oxlint |
| `yarn typecheck` | Type Safety | tsc |
| `yarn e2e` | End-to-End | Playwright |
| `yarn knip` | Unused Code | Knip |

Tests are configured with extended timeouts (e.g., 20s) to accommodate heavy database migrations during test setup, especially in the API and Core packages.

**Sources:** [.github/workflows/check.yml:45-116](), [packages/api/vite.config.mts:72-82](), [packages/component-library/vitest.web.config.ts:11-28]()

## CI/CD and Release Process

The project follows a monthly release cycle, automated via GitHub Actions.

1.  **Cut Release:** On the 25th of each month, a workflow cuts a `release` branch and increments versions across all packages.
2.  **Release Notes:** Automated generation of release notes from pull request labels and commit messages.
3.  **Build Verification:** The `build.yml` workflow ensures all targets (Web, API, CLI, Server, Mobile) compile correctly.

**Sources:** [.github/workflows/cut-release-branch.yml:4-16](), [.github/workflows/release-notes.yml:1-13](), [.github/workflows/build.yml:24-182]()

## Development Utilities

### CI Actions Package
The `packages/ci-actions` package contains specialized scripts for managing the repository lifecycle, such as migration validation and versioning logic.
- `check-migrations.ts`: Diffs migrations against the master branch to prevent conflicts.
- `get-next-package-version.ts`: Calculates the next version based on the monthly schedule or manual overrides.

**Sources:** [.github/workflows/check.yml:152](), [.github/workflows/cut-release-branch.yml:54](), [.github/workflows/cut-release-branch.yml:98]()

### Size Comparison
To prevent bundle bloat, every PR triggers a `size-compare.yml` workflow that downloads build stats (generated by `rollup-plugin-visualizer`) from both the base branch and the PR head to compare artifact sizes.

**Sources:** [.github/workflows/size-compare.yml:108-163](), [packages/api/vite.config.mts:67](), [packages/loot-core/vite.config.mts:93]()

---

