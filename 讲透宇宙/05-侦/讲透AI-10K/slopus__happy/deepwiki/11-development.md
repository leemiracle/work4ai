<!-- source: DeepWiki mcp.deepwiki.com · repo slopus/happy · page 11 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev-environments.md](docs/dev-environments.md)
- [docs/plans/agent-sdk-upgrade-plan-mode-fix.md](docs/plans/agent-sdk-upgrade-plan-mode-fix.md)
- [environments/environments.ts](environments/environments.ts)
- [packages/happy-app-logs/package.json](packages/happy-app-logs/package.json)
- [packages/happy-app-logs/src/server.ts](packages/happy-app-logs/src/server.ts)
- [packages/happy-app-logs/tsconfig.json](packages/happy-app-logs/tsconfig.json)
- [packages/happy-app/sources/sync/gitStatusSync.ts](packages/happy-app/sources/sync/gitStatusSync.ts)
- [packages/happy-app/sources/sync/serverConfig.ts](packages/happy-app/sources/sync/serverConfig.ts)
- [packages/happy-cli/src/claude/claude.integration.test.ts](packages/happy-cli/src/claude/claude.integration.test.ts)
- [packages/happy-cli/src/claude/claudeRemote.ts](packages/happy-cli/src/claude/claudeRemote.ts)
- [packages/happy-cli/src/claude/planMode.integration.test.ts](packages/happy-cli/src/claude/planMode.integration.test.ts)
- [packages/happy-cli/src/testing/planModeTestFixture.ts](packages/happy-cli/src/testing/planModeTestFixture.ts)
- [packages/happy-cli/vitest.config.ts](packages/happy-cli/vitest.config.ts)

</details>



This document describes the tools, practices, and workflows for developing the Happy codebase. It covers workspace management, build commands, testing infrastructure, and release procedures for maintainers.

For detailed environment setup instructions, see [Environment Setup](#11.1). For testing specifics, see [Testing Infrastructure](#11.2). For postinstall automation, see [Postinstall Scripts & Patches](#11.3).

---

## Monorepo Structure

The Happy codebase is organized as a **pnpm workspace** monorepo (migrated from Yarn) containing seven primary packages.

```mermaid
graph TB
    Root["monorepo root<br/>(pnpm-workspace.yaml)"]
    
    subgraph "Packages"
        CLI["packages/happy-cli<br/>(happy-coder on npm)"]
        Agent["packages/happy-agent<br/>(@slopus/agent on npm)"]
        App["packages/happy-app<br/>(React Native / Expo)"]
        Server["packages/happy-server<br/>(Node.js / Express)"]
        Wire["packages/happy-wire<br/>(@slopus/happy-wire)"]
        Codium["packages/codium<br/>(Electron Desktop)"]
        Logs["packages/happy-app-logs<br/>(Log Receiver)"]
    end
    
    Root --> CLI
    Root --> Agent
    Root --> App
    Root --> Server
    Root --> Wire
    Root --> Codium
    Root --> Logs
    
    CLI -.->|depends on| Wire
    Agent -.->|depends on| Wire
    App -.->|depends on| Wire
    Server -.->|depends on| Wire
    Codium -.->|depends on| Wire
```

**Sources:** [package.json:1-20](), [packages/happy-app-logs/package.json:1-5]()

---

## Local Development Environments

Happy uses a sophisticated environment manager located in `environments/environments.ts` to spin up isolated local stacks. This allows developers to run the server, web app, and CLI in a sandboxed configuration with unique ports and data directories.

### Environment Lifecycle

| Command | Action |
|---------|--------|
| `pnpm env:new` | Generates a new named environment (e.g., `clever-ocean`) with unique ports. [environments/environments.ts:50-51]() |
| `pnpm env:use <name>` | Sets the active environment in `environments/data/current.json`. [environments/environments.ts:107-110]() |
| `pnpm env:cli` | Runs the CLI using the current environment's `HAPPY_HOME_DIR`. [docs/dev-environments.md:29-41]() |
| `pnpm env:server` | Starts the backend server on the environment's allocated port. [docs/dev-environments.md:9-9]() |

### Sandbox Isolation
Each environment is assigned:
- **Unique Ports:** Allocated dynamically via `allocatePort()`. [environments/environments.ts:57-72]()
- **Isolated Home:** `HAPPY_HOME_DIR` points to `environments/data/envs/<name>/cli/home`. [docs/dev-environments.md:15-15]()
- **Fixture Project:** A copy of the `lab-rat-todo-project` is provided for agent testing. [environments/environments.ts:145-150]()

**Sources:** [environments/environments.ts:12-18](), [docs/dev-environments.md:1-27]()

---

## Testing Infrastructure

Happy employs a multi-tiered testing strategy using **Vitest**, ranging from unit tests to heavy integration tests that interact with real AI models.

### Test Projects (happy-cli)
The `packages/happy-cli/vitest.config.ts` defines several test "projects" to isolate different behaviors:

| Project Name | Scope | Configuration |
|--------------|-------|---------------|
| `unit` | Core logic and utilities | `include: ['src/**/*.test.ts']` [packages/happy-cli/vitest.config.ts:13-15]() |
| `integration-empty` | Fresh session interactions | `setupFiles: ['./src/testing/integration.setup.empty.ts']` [packages/happy-cli/vitest.config.ts:24-35]() |
| `integration-plan-mode` | Permission flow validation | 180s timeout for Claude "Plan Mode" logic. [packages/happy-cli/vitest.config.ts:44-57]() |
| `integration-authenticated`| Daemon and account logic | `setupFiles: ['./src/testing/integration.setup.authenticated.ts']` [packages/happy-cli/vitest.config.ts:61-71]() |

### Integration Test Patterns
Integration tests often use the `createPlanModeFixture()` utility to generate temporary git repositories under `/tmp/` so that AI agents have a realistic workspace for file manipulation tests. [packages/happy-cli/src/testing/planModeTestFixture.ts:20-29]()

**Sources:** [packages/happy-cli/vitest.config.ts:1-95](), [packages/happy-cli/src/claude/planMode.integration.test.ts:1-12]()

---

## Development Utilities

### App Log Receiver (`happy-app-logs`)
For debugging the React Native application (especially on physical devices), a dedicated log receiver is available. It listens on port `8787` and writes incoming JSON logs to `~/.happy/app-logs/`.

```mermaid
sequenceDiagram
    participant App as happy-app (Mobile/Web)
    participant Receiver as happy-app-logs (Server)
    participant Disk as Local Filesystem
    
    App->>Receiver: POST /logs { timestamp, message, level }
    Receiver->>Receiver: formatTime(timestamp)
    Receiver->>Disk: write to .log file
    Receiver->>Disk: write to stdout
```

**Sources:** [packages/happy-app-logs/src/server.ts:6-23](), [packages/happy-app/sources/sync/serverConfig.ts:24-36]()

---

## Build & Release Process

### Postinstall Automation
The monorepo uses a `postinstall.cjs` script to automate critical setup tasks:
- **Patching:** Fixes issues in external dependencies like `pglite` (Prisma byte support) and `livekit-client`.
- **Binary Unpacking:** Ensures agent binaries (Claude/Codex) are ready for execution within the CLI package.

### Release Orchestration
Releases are managed via `scripts/release.cjs`, which provides an interactive prompt to select packages. It utilizes `release-it` to handle version bumping, git tagging, and NPM publishing.

**Sources:** [package.json:8-8](), [packages/happy-cli/package.json:69-69]()

---

## Child Pages
- [Environment Setup](#11.1) — Detailed guide on `pnpm env` and local configuration.
- [Testing Infrastructure](#11.2) — Deep dive into Vitest projects and integration fixtures.
- [Postinstall Scripts & Patches](#11.3) — Documentation on the automated patching system and binary distribution.

---

