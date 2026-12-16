<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · page 7 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/public/architecture-evolution.mdx](docs/public/architecture-evolution.mdx)
- [docs/public/architecture/database.mdx](docs/public/architecture/database.mdx)
- [docs/public/architecture/search-architecture.mdx](docs/public/architecture/search-architecture.mdx)
- [docs/public/context-engineering.mdx](docs/public/context-engineering.mdx)
- [docs/public/development.mdx](docs/public/development.mdx)
- [docs/public/troubleshooting.mdx](docs/public/troubleshooting.mdx)
- [docs/public/usage/private-tags.mdx](docs/public/usage/private-tags.mdx)
- [docs/public/usage/search-tools.mdx](docs/public/usage/search-tools.mdx)
- [scripts/sync-marketplace.cjs](scripts/sync-marketplace.cjs)
- [tests/infrastructure/version-consistency.test.ts](tests/infrastructure/version-consistency.test.ts)

</details>



Technical reference for developers contributing to `claude-mem`. This guide covers the build pipeline, dependency management, testing infrastructure, platform-specific implementations, and release procedures.

**Prerequisites:**
- **Node.js** ≥20.12.0 (Required for `util.parseEnv` support) [[package.json:53]]()
- **Bun** ≥1.0.0 (Required for high-performance worker execution and built-in SQLite support) [[package.json:54]]()
- **uv** (Python package manager, used for managing the ChromaDB vector database environment)
- **Git** (For version control and release tagging)

---

## Build System

The `claude-mem` build process compiles TypeScript source into standalone executable bundles using `esbuild`. The system produces primary artifacts for the worker service, the MCP server, and the context generator, while also preparing the React-based web viewer.

### Build Pipeline Overview

**Title:** esbuild Compilation Pipeline

```mermaid
graph TB
    subgraph "SourceFiles [src/]"
        WorkerSrc["src/services/worker-service.ts<br/>Express API<br/>port 37777"]
        MCPSrc["src/servers/mcp-server.ts<br/>MCP Tools<br/>tree-sitter"]
        ServerBetaSrc["src/servers/server.ts<br/>Multi-tenant Runtime"]
        HooksSrc["src/hooks/*.ts<br/>Lifecycle Hooks"]
        ViewerSrc["src/ui/viewer/index.tsx<br/>React UI"]
    end
    
    subgraph "BuildScripts [scripts/]"
        BuildHooks["scripts/build-hooks.js<br/>esbuild orchestrator"]
        SyncManifests["scripts/sync-marketplace.cjs<br/>Manifest Sync"]
    end
    
    subgraph "OutputArtifacts [plugin/]"
        WorkerCJS["plugin/scripts/worker-service.cjs<br/>#!/usr/bin/env bun"]
        MCPCJS["plugin/scripts/mcp-server.cjs<br/>MCP transport"]
        HookJS["plugin/scripts/*-hook.js<br/>ESM format"]
        ViewerHTML["plugin/ui/viewer.html<br/>Self-contained bundle"]
        PluginPkg["plugin/package.json<br/>Runtime grammars"]
    end
    
    BuildHooks --> WorkerSrc
    BuildHooks --> MCPSrc
    BuildHooks --> ServerBetaSrc
    BuildHooks --> HooksSrc
    BuildHooks --> ViewerSrc
    SyncManifests --> PluginPkg
    
    WorkerSrc --> WorkerCJS
    MCPSrc --> MCPCJS
    HooksSrc --> HookJS
    ViewerSrc --> ViewerHTML
```

**Sources:** [scripts/build-hooks.js:1-181](), [package.json:58-63](), [plugin/package.json:1-45](), [docs/public/development.mdx:30-45]()

### Artifact Configuration

The build system targets specific runtimes to optimize for performance and compatibility:

| Artifact | Entry Point | Format | Runtime | Key Dependencies |
|----------|-------------|--------|---------|------------------|
| `worker-service.cjs` | `src/services/worker-service.ts` | cjs | Bun | `express`, `zod`, `sqlite` [[package.json:129-141]]() |
| `mcp-server.cjs` | `src/servers/mcp-server.ts` | cjs | Node/Bun | `@modelcontextprotocol/sdk` [[package.json:130]]() |
| `plugin/package.json` | N/A | ESM | N/A | `tree-sitter-*` grammars [[plugin/package.json:9-33]]() |
| `viewer.html` | `src/ui/viewer/index.tsx` | HTML | Browser | `react`, `esbuild` [[docs/public/architecture-evolution.mdx:118-124]]() |
| `*-hook.js` | `src/hooks/*.ts` | ESM | Node/Bun | Minimal dependencies [[docs/public/development.mdx:41]]() |

For details, see [Build System](#7.1).

---

## Dependencies and Stack

### Runtime Requirements

`claude-mem` utilizes a multi-runtime stack to balance execution speed with specialized AI capabilities.

- **Bun:** The primary runtime for the `Worker Service` and test runner [[package.json:54]](), [[package.json:97]]().
- **uv:** A fast Python package manager used to provision the environment for vector embeddings.
- **SQLite:** Handles structured storage for sessions and observations.
- **ChromaDB:** Powers semantic search via vector embeddings.
- **Tree-sitter:** Used within the MCP server to provide code intelligence and AST-based exploration across 20+ languages [[plugin/package.json:9-33]]().
- **Server Beta Stack**: For multi-tenant deployments, uses `Postgres`, `BullMQ`, and `ioredis` [[package.json:132-136]]().

### Dependency Management

The project maintains two `package.json` files:
1. **Root `package.json`**: Contains development tools, build scripts, and SDKs [[package.json:1-112]]().
2. **`plugin/package.json`**: Specifically tracks runtime dependencies needed by the hooks, primarily tree-sitter grammars for code analysis [[plugin/package.json:1-46]]().

For details, see [Dependencies and Stack](#7.2).

---

## Testing Strategy

The test suite leverages Bun's built-in test runner to validate the system across multiple layers.

- **SQLite Tests**: Validate schema migrations and data persistence [[package.json:98]]().
- **Agent Tests**: Test AI provider logic and observation extraction [[package.json:99]]().
- **Search Tests**: Verify vector and keyword search accuracy [[package.json:100]]().
- **Context Tests**: Ensure `MEMORY.md` generation respects token budgets [[package.json:101]]().
- **Infrastructure & Server Tests**: Verify process management and HTTP API endpoints [[package.json:102-103]]().
- **Server Smoke Test**: An in-process test (`server-runtime-smoke.test.ts`) that boots the server HTTP surface without Docker to verify API key auth and mode loading [[tests/server/server-runtime-smoke.test.ts:3-15]]().
- **Version Consistency Tests**: Ensure that all `package.json` and plugin manifest versions are synchronized with the root `package.json` version, and that built bundles contain the correct version string [[tests/infrastructure/version-consistency.test.ts:9-94]]().

For details, see [Testing Strategy](#7.3).

---

## Platform Support

`claude-mem` is designed for cross-platform compatibility, handling process management and file paths differently for Windows and Unix-like systems. 

### Process Management Abstraction

**Title:** Platform-Specific Execution Flow

```mermaid
graph LR
    subgraph "Code Space: worker-service.cjs"
        Start["'npm run worker:start'"]
        Stop["'npm run worker:stop'"]
        Restart["'npm run worker:restart'"]
        Status["'npm run worker:status'"]
        Logs["'npm run worker:logs'"]
    end

    subgraph "Natural Space: Operating System"
        Win["Windows<br/>%USERPROFILE% paths"]
        Unix["macOS/Linux<br/>~/. paths"]
    end

    Start --> Unix
    Stop --> Win
    Restart --> Stop
    Stop --> Start
    Status --> Win
    Status --> Unix
    Logs --> Win
    Logs --> Unix
```

**Sources:** [package.json:68-71](), [tests/hooks/runtime-selector.test.ts:40-44](), [docs/public/troubleshooting.mdx:51-52](), [docs/public/troubleshooting.mdx:187-199]()

### Environment Integration
The system integrates with various environments:
- **Claude Code**: Integrates via hooks in the marketplace directory [[package.json:59]]().
- **Cursor IDE**: Provides dedicated commands for installation and setup [[package.json:88-91]]().
- **Logs**: Standardized at `~/.claude-mem/logs/` [[package.json:64-65]]().
- **Data Directory**: `~/.claude-mem/` stores the SQLite database (`claude-mem.db`), settings (`settings.json`), and other runtime data [[docs/public/architecture/database.mdx:12]]().

For details, see [Platform Support](#7.4).

---

## Release Process

The release workflow is automated to ensure version consistency across the plugin manifest and the marketplace.

1.  **Versioning**: Version is managed in the root `package.json` [[package.json:3]]() and propagated to plugin manifests like `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` [[tests/infrastructure/version-consistency.test.ts:23-49]]().
2.  **Build & Sync**: The `npm run build` script bundles hooks and synchronizes manifests. The `npm run sync-marketplace` script copies the project files to the installed plugin path (`~/.claude/plugins/marketplaces/thedotmack`) and the cache path, excluding files specified in `.gitignore` [[scripts/sync-marketplace.cjs:85-105]]().
3.  **NP Release**: Uses `np` for standardized npm publishing and tagging [[package.json:108-111]]().
4.  **Cache Deployment**: The `sync-marketplace` script also deploys the plugin to a versioned cache directory (`~/.claude/plugins/cache/thedotmack/claude-mem/<version>`) to optimize subsequent installations [[scripts/sync-marketplace.cjs:97-105]]().
5.  **Beta Branch Handling**: The `sync-marketplace` script includes logic to warn against syncing from a beta branch to prevent overwriting stable installations, unless explicitly forced [[scripts/sync-marketplace.cjs:71-82]]().

For details, see [Release Process](#7.5).

---

## Maintenance Scripts and Tooling

The `claude-mem` project includes various utility scripts and tooling to aid in development, debugging, and data management.

-   **Export/Import Memories**: While not explicitly detailed in the provided files, the system is designed to manage memories, implying utilities for data portability.
-   **Bug-Report Collector**: The `troubleshoot` skill in Claude can automatically collect diagnostic information, including worker status, database integrity, and dependency checks [[docs/public/troubleshooting.mdx:10-20]]().
-   **Worker Logs**: The `npm run worker:logs` command provides access to the worker service logs for debugging [[docs/public/troubleshooting.mdx:52]]().
-   **README Translation**: Not explicitly covered in the provided files.
-   **Spawn-Env Discipline Checks**: Not explicitly covered in the provided files.
-   **Planning Artifacts**: The `.gitignore` file indicates the presence of planning artifacts such as `.claude/plans/` and `.maestro/` which are excluded from version control, suggesting internal planning and development processes [[.gitignore:15]]().

For details, see [Maintenance Scripts and Tooling](#7.6).

---
**Sources:**
- [.gitignore:1-53]()
- [package.json:1-163]()
- [plugin/package.json:1-45]()
- [scripts/build-hooks.js:1-181]()
- [scripts/sync-marketplace.cjs:1-123]()
- [tests/infrastructure/version-consistency.test.ts:1-111]()
- [tests/server/server-runtime-smoke.test.ts:1-135]()
- [docs/public/architecture-evolution.mdx:1-205]()
- [docs/public/architecture/database.mdx:1-230]()
- [docs/public/development.mdx:1-249]()
- [docs/public/troubleshooting.mdx:1-283]()

---

