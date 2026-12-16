<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 3 CLI Commands · fetched 2026-11-13 -->

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ruflo-mods/tsconfig.json](plugins/ruflo-mods/tsconfig.json)
- [plugins/ruflo-plugin-creator/templates/mod/tsconfig.json](plugins/ruflo-plugin-creator/templates/mod/tsconfig.json)
- [scripts/audit-env-var-precedence.mjs](scripts/audit-env-var-precedence.mjs)
- [v3/@claude-flow/cli/__tests__/cli.test.ts](v3/@claude-flow/cli/__tests__/cli.test.ts)
- [v3/@claude-flow/cli/__tests__/doctor-memory-driver-3321.test.ts](v3/@claude-flow/cli/__tests__/doctor-memory-driver-3321.test.ts)
- [v3/@claude-flow/cli/__tests__/guidance-brain.test.ts](v3/@claude-flow/cli/__tests__/guidance-brain.test.ts)
- [v3/@claude-flow/cli/__tests__/harness-live-probe.test.ts](v3/@claude-flow/cli/__tests__/harness-live-probe.test.ts)
- [v3/@claude-flow/cli/__tests__/harness-observe-only.test.ts](v3/@claude-flow/cli/__tests__/harness-observe-only.test.ts)
- [v3/@claude-flow/cli/src/commands/doctor.ts](v3/@claude-flow/cli/src/commands/doctor.ts)
- [v3/@claude-flow/cli/src/commands/harness.ts](v3/@claude-flow/cli/src/commands/harness.ts)
- [v3/@claude-flow/cli/src/commands/index.ts](v3/@claude-flow/cli/src/commands/index.ts)
- [v3/@claude-flow/cli/src/index.ts](v3/@claude-flow/cli/src/index.ts)
- [v3/@claude-flow/cli/src/mcp-client.ts](v3/@claude-flow/cli/src/mcp-client.ts)
- [v3/@claude-flow/cli/src/mcp-tools/capability-brain.ts](v3/@claude-flow/cli/src/mcp-tools/capability-brain.ts)
- [v3/@claude-flow/cli/src/mcp-tools/guidance-tools.ts](v3/@claude-flow/cli/src/mcp-tools/guidance-tools.ts)
- [v3/@claude-flow/cli/src/mcp-tools/index.ts](v3/@claude-flow/cli/src/mcp-tools/index.ts)
- [v3/@claude-flow/cli/src/services/live-harness.ts](v3/@claude-flow/cli/src/services/live-harness.ts)
- [v3/@claude-flow/deployment/QUICK_START.md](v3/@claude-flow/deployment/QUICK_START.md)
- [v3/@claude-flow/deployment/examples/basic-release.ts](v3/@claude-flow/deployment/examples/basic-release.ts)
- [v3/@claude-flow/deployment/examples/dry-run.ts](v3/@claude-flow/deployment/examples/dry-run.ts)
- [v3/@claude-flow/deployment/examples/prerelease-workflow.ts](v3/@claude-flow/deployment/examples/prerelease-workflow.ts)
- [v3/@claude-flow/deployment/src/types.ts](v3/@claude-flow/deployment/src/types.ts)

</details>



This page provides a high-level reference for Ruflo's command-line interface, covering all system commands organized into functional categories. The CLI serves as the primary entry point for initializing projects, managing agents, orchestrating swarms, running background services, and interacting with the Model Context Protocol (MCP) tool registry [v3/@claude-flow/cli/src/commands/index.ts:1-10]().

For detailed documentation, examples, and options for specific command groups, refer to the following child pages:
- [Core Commands](#3.1) — Project initialization, execution control, status, diagnostics, and session management.
- [Memory Commands](#3.2) — Vector-indexed memory storage, retrieval, search, compression, and maintenance.
- [Neural and Learning Commands](#3.3) — Neural network training, pattern management, and learning options (`--wasm`, `--flash`, `--moe`, `--hyperbolic`).
- [Hooks and Routing Commands](#3.4) — Lifecycle hook management, task routing, and model routing parameters.
- [Analysis Commands](#3.5) — AST inspection, diff classification, code boundary detection, and task routing.
- [Advanced Commands](#3.6) — Embeddings configuration, security scanners, plugins, performance tuners, and deployment tools.
- [Daemon Commands](#3.7) — Background worker management, daemons, triggers, and continuous operational workers.

## Command Architecture

The CLI implements a modular command system featuring a dual-loading strategy [v3/@claude-flow/cli/src/commands/index.ts:1-23](). Frequently used core commands are imported synchronously for instant access, while extended and specialized commands are lazy-loaded on demand to maintain a fast cold start time [v3/@claude-flow/cli/src/commands/index.ts:150-163](). Argument parsing and command resolution are handled by the main application class `CLI` [v3/@claude-flow/cli/src/index.ts:61-88]().

Title: CLI Natural Language Space to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCmd["User CLI Execution<br/>(e.g., 'ruflo agent spawn')"]
    end

    subgraph "Code Entity Space"
        Parser["CLI<br/>v3/@claude-flow/cli/src/index.ts"]
        Index["commands/index.ts<br/>v3/@claude-flow/cli/src/commands/index.ts"]
        Loaders["commandLoaders<br/>v3/@claude-flow/cli/src/commands/index.ts"]
        AgentCmd["initCommand<br/>v3/@claude-flow/cli/src/commands/init.ts"]
        StartCmd["startCommand<br/>v3/@claude-flow/cli/src/commands/start.ts"]
    end

    UserCmd --> Parser
    Parser --> Index
    Index --> Loaders
    Loaders --> AgentCmd
    Loaders --> StartCmd
```

Sources: [v3/@claude-flow/cli/src/commands/index.ts:1-163](), [v3/@claude-flow/cli/src/index.ts:61-88]()

| Loading Strategy | Target Commands | Purpose |
|-----------------|-----------------|---------|
| **Synchronous** | `init`, `start`, `status`, `task`, `session`, `agent`, `swarm`, `memory`, `mcp`, `hooks` | Instant execution for daily operations and core workflows [v3/@claude-flow/cli/src/commands/index.ts:150-163]() |
| **Lazy** | `neural`, `security`, `performance`, `plugins`, `deployment`, `embeddings`, `doctor`, `analyze`, `route` | Minimized initial bundle parse overhead for advanced tasks [v3/@claude-flow/cli/src/commands/index.ts:24-113]() |

Sources: [v3/@claude-flow/cli/src/commands/index.ts:24-163]()

## Command Categories

CLI commands are grouped into logical functional tiers to simplify navigation and management [v3/@claude-flow/cli/src/commands/index.ts:24-113]().

Title: CLI Command Taxonomy and Code Entities
```mermaid
graph LR
    subgraph "Command Categories"
        Primary["Primary Commands<br/>(Core Lifecycle)"]
        Advanced["Advanced Commands<br/>(Intelligence & Neural)"]
        Utility["Utility Commands<br/>(Config & Health)"]
        Analysis["Analysis Commands<br/>(AST & Routing)"]
        Management["Management Commands<br/>(Plugins & Deployment)"]
    end

    subgraph "Code Implementation"
        C1["init.ts, start.ts, status.ts"]
        C2["neural.ts, security.ts, embeddings.ts"]
        C3["config.ts, doctor.ts, daemon.ts"]
        C4["analyze.ts, route.ts, progress.ts"]
        C5["plugins.ts, deployment.ts, claims.ts"]
    end

    Primary --> C1
    Advanced --> C2
    Utility --> C3
    Analysis --> C4
    Management --> C5
```

Sources: [v3/@claude-flow/cli/src/commands/index.ts:24-113]()

## MCP-First Architecture

In accordance with system design principles, the CLI operates as a thin execution wrapper over the underlying MCP (Model Context Protocol) tool registry [v3/@claude-flow/cli/src/mcp-client.ts:4-9](). Business logic is encapsulated inside registered tool handlers rather than being hardcoded into the CLI commands [v3/@claude-flow/cli/src/mcp-client.ts:4-9]().

Title: CLI to MCP Integration Bridge
```mermaid
graph LR
    subgraph "CLI Command Space"
        CLI["CLI Commands<br/>v3/@claude-flow/cli/src/commands/"]
        Client["mcp-client.ts<br/>v3/@claude-flow/cli/src/mcp-client.ts"]
    end

    subgraph "MCP Tool Registry Space"
        Registry["TOOL_REGISTRY<br/>v3/@claude-flow/cli/src/mcp-client.ts"]
        AgentTools["agentTools<br/>v3/@claude-flow/cli/src/mcp-tools/agent-tools.js"]
        MemoryTools["memoryTools<br/>v3/@claude-flow/cli/src/mcp-tools/memory-tools.js"]
    end

    CLI --> Client
    Client --> Registry
    Registry --> AgentTools
    Registry --> MemoryTools
```

Sources: [v3/@claude-flow/cli/src/mcp-client.ts:4-131]()

## Sub-Topic Overview

### Core Commands
Core commands handle project setup, session lifecycles, execution starts, and diagnostics. For complete usage examples, flags, and options, see [Core Commands](#3.1).

### Memory Commands
Memory commands manage storage tiers, HNSW vector search, retrieval, and maintenance. For details on database operations and compression settings, see [Memory Commands](#3.2).

### Neural and Learning Commands
Neural commands control pattern training, optimizations, and reinforcement learning pipelines. For training flags (`--wasm`, `--flash`, `--moe`, `--hyperbolic`), see [Neural and Learning Commands](#3.3).

### Hooks and Routing Commands
Hooks and routing commands manage the lifecycle integration points and Q-Learning model routing. For handler scripts and dispatch behaviors, see [Hooks and Routing Commands](#3.4).

### Analysis Commands
Analysis commands provide structural AST checks, diff classifications, and boundary inspections. For task route mapping details, see [Analysis Commands](#3.5).

### Advanced Commands
Advanced commands cover embedding services, security postures, plugin registries, and deployments. For configuration details, see [Advanced Commands](#3.6).

### Daemon Commands
Daemon commands manage continuous background workers, triggers, and autonomous task queues. For daemon orchestration rules, see [Daemon Commands](#3.7).

Sources: [v3/@claude-flow/cli/src/commands/index.ts:1-113](), [v3/@claude-flow/cli/src/mcp-client.ts:1-131]()

---

