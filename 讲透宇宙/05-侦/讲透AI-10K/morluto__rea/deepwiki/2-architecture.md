<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/rea · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/SKILL.md](.agents/skills/reverse-engineer-anything/SKILL.md)
- [.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md](.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/pr-readiness.yml](.github/workflows/pr-readiness.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/index.md](docs/index.md)
- [release-please-config.json](release-please-config.json)
- [scripts/ci/npm-release.d.mts](scripts/ci/npm-release.d.mts)
- [scripts/ci/npm-release.mjs](scripts/ci/npm-release.mjs)
- [scripts/ci/pr-readiness.d.mts](scripts/ci/pr-readiness.d.mts)
- [scripts/ci/pr-readiness.mjs](scripts/ci/pr-readiness.mjs)
- [scripts/ci/release-recovery.mjs](scripts/ci/release-recovery.mjs)
- [scripts/ci/verified-package.mjs](scripts/ci/verified-package.mjs)
- [scripts/lib/catalog-builders.mjs](scripts/lib/catalog-builders.mjs)
- [scripts/lib/catalog-core.mjs](scripts/lib/catalog-core.mjs)
- [scripts/lib/docs-facts.mjs](scripts/lib/docs-facts.mjs)
- [scripts/lib/release-checkpoint.mjs](scripts/lib/release-checkpoint.mjs)
- [scripts/release-npm-tag.mjs](scripts/release-npm-tag.mjs)
- [scripts/verify-release-checkpoint.mjs](scripts/verify-release-checkpoint.mjs)
- [src/application/CapabilityInventory.test.ts](src/application/CapabilityInventory.test.ts)
- [src/application/CapabilityInventory.ts](src/application/CapabilityInventory.ts)
- [src/application/binary/BinarySessionPort.ts](src/application/binary/BinarySessionPort.ts)
- [src/catalogIdentity.ts](src/catalogIdentity.ts)
- [src/cliCommandNames.ts](src/cliCommandNames.ts)
- [src/contracts/toolContracts.ts](src/contracts/toolContracts.ts)
- [src/contracts/toolEffects.test.ts](src/contracts/toolEffects.test.ts)
- [src/contracts/toolEffects.ts](src/contracts/toolEffects.ts)
- [src/server/createServer.ts](src/server/createServer.ts)
- [src/server/mcpClientMetadata.ts](src/server/mcpClientMetadata.ts)
- [src/server/registerSessionStatusTool.ts](src/server/registerSessionStatusTool.ts)
- [src/server/registerSessionTools.ts](src/server/registerSessionTools.ts)
- [src/server/sessionAvailabilityPolicy.ts](src/server/sessionAvailabilityPolicy.ts)
- [tests/boundary/filesystem/ciVerifiedPackage.test.ts](tests/boundary/filesystem/ciVerifiedPackage.test.ts)
- [tests/boundary/filesystem/npmRelease.test.ts](tests/boundary/filesystem/npmRelease.test.ts)
- [tests/boundary/filesystem/prReadiness.test.ts](tests/boundary/filesystem/prReadiness.test.ts)
- [tests/boundary/filesystem/releaseCheckpoint.test.ts](tests/boundary/filesystem/releaseCheckpoint.test.ts)
- [tests/boundary/filesystem/releaseRecovery.test.ts](tests/boundary/filesystem/releaseRecovery.test.ts)
- [tests/boundary/filesystem/releaseWorkflow.test.ts](tests/boundary/filesystem/releaseWorkflow.test.ts)
- [tests/boundary/mcp/clientCapabilities.test.ts](tests/boundary/mcp/clientCapabilities.test.ts)
- [tests/boundary/mcp/serverIdentity.test.ts](tests/boundary/mcp/serverIdentity.test.ts)
- [tests/boundary/mcp/sessionMcp.test.ts](tests/boundary/mcp/sessionMcp.test.ts)
- [tests/conformance/releaseConfiguration.test.ts](tests/conformance/releaseConfiguration.test.ts)
- [tests/support/workflowGit.ts](tests/support/workflowGit.ts)

</details>



Purpose: Overview of the layered architecture (`src/domain/` → `src/contracts/` → providers → `src/application/` → `src/server/`, `src/cli.ts`), dependency rules from `AGENTS.md`, module boundary enforcement, and data flow. This is a parent page; detailed explanations reside in the linked child pages.

Sources: [AGENTS.md:17-18](), [src/server/createServer.ts:1-5](), [src/application/CapabilityInventory.ts:7-37](), [src/contracts/toolContracts.ts:47-95]()

## Layered Architecture Overview

The codebase is organized into a strict layered architecture where dependencies flow inward from adapters to core domain logic [AGENTS.md:17-18](). This hierarchy ensures separation of concerns, isolation of provider-specific binaries (such as Ghidra or Hopper), and testability of pure domain rules without process-global state dependencies.

Title: Layered Architecture and Code Entities
```mermaid
graph TD
    subgraph "Entry Points"
        DISPATCH["scripts/rea.mjs"]
        CLI["src/cli.ts"]
        MAIN["src/main.ts"]
    end

    subgraph "Adapters"
        SERVER["src/server/createServer.ts"]
    end

    subgraph "Application Layer"
        APP["src/application/"]
        CAP["src/application/CapabilityInventory.ts"]
    end

    subgraph "Contracts Layer"
        CONTRACTS["src/contracts/toolContracts.ts"]
    end

    subgraph "Domain Layer"
        DOMAIN["src/domain/"]
    end

    DISPATCH --> CLI
    DISPATCH --> MAIN
    MAIN --> SERVER
    MAIN --> APP
    CLI --> APP
    SERVER --> CONTRACTS
    SERVER --> APP
    CONTRACTS --> DOMAIN
    APP --> DOMAIN
```

Sources: [src/server/createServer.ts:1-5](), [src/application/CapabilityInventory.ts:7-37](), [src/contracts/toolContracts.ts:47-95]()

## Dependency Rules and Module Boundaries

REA enforces strict dependency boundaries across modules to prevent circular references and maintain clear layer separation [AGENTS.md:17-18](). Dependencies must flow inward: domain semantics and contracts, provider adapters, shared application workflows, then CLI/MCP adapters [AGENTS.md:17-18](). Engine protocols and provider-specific code are strictly kept out of domain and application layers [AGENTS.md:17-18](). Resolved import boundaries are continuously validated via module boundary checks integrated into lint and build scripts [CONTRIBUTING.md:24-26]().

Sources: [AGENTS.md:17-18](), [CONTRIBUTING.md:24-26](), [src/contracts/toolEffects.ts:1-23]()

## Data Flow

Data flows inward from entry points (`scripts/rea.mjs`, `src/main.ts`, `src/cli.ts`) into application orchestration services (`src/application/`), which coordinate binary sessions, artifact readers, and observation providers. The resulting data is shaped and validated against schemas defined in `src/contracts/` before being delivered to MCP clients via `createServer.ts` or written to stdout by CLI commands.

Title: End-to-End Data Flow and Component Mapping
```mermaid
graph LR
    INP["Client Input / CLI Args"] --> DISP["scripts/rea.mjs"]
    DISP --> MAIN["src/main.ts / src/cli.ts"]
    MAIN --> SERV["src/server/createServer.ts"]
    SERV --> APPS["src/application/"]
    APPS --> PROV["Providers / Artifact Readers"]
    APPS --> CONT["src/contracts/toolContracts.ts"]
    CONT --> OUT["MCP Response / JSON stdout"]
```

Sources: [src/server/createServer.ts:40-60](), [src/contracts/toolContracts.ts:47-95]()

---

## Architectural Sub-Topics

### 2.1 Entry Points and Dispatching
The script `scripts/rea.mjs` dispatches execution to `src/main.ts` for MCP stdio operation or `src/cli.ts` for one-shot command invocation, handling input parsing, error projections, and command registration.

For details, see [Entry Points and Dispatching](#2.1).

Sources: [src/cliCommandNames.ts:1-35]()

### 2.2 Domain Layer
Pure, provider-neutral business logic and data structures reside in `src/domain/`, including error algebras, evidence schemas, canonical digests, binary target resolution, and path normalization.

For details, see [Domain Layer](#2.2).

Sources: [src/application/CapabilityInventory.ts:1-50]()

### 2.3 Contracts and Tool Catalog
`src/contracts/` defines the comprehensive `ToolContract` inventory, input/output validation schemas, tool effects, capability migration rules, and generated catalogs such as `product-catalog.json`.

For details, see [Contracts and Tool Catalog](#2.3).

Sources: [src/contracts/toolContracts.ts:47-95](), [src/contracts/toolEffects.ts:1-23]()

### 2.4 Application Layer
`src/application/` manages binary sessions, `CapabilityInventory`, direct analysis passes, artifact graph construction, snapshot caches, and analysis views across multiple active providers.

For details, see [Application Layer](#2.4).

Sources: [src/application/CapabilityInventory.ts:7-37]()

### 2.5 Server Layer (MCP Adapter)
`src/server/createServer.ts` aggregates tool registration modules (official, enhanced, session, artifact, managed, electron, investigation, application) and maps tool execution results into MCP responses.

For details, see [Server Layer (MCP Adapter)](#2.5).

Sources: [src/server/createServer.ts:1-112]()

---

