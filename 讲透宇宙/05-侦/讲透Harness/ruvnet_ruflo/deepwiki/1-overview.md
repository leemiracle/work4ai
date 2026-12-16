<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/helpers/statusline.cjs](.claude/helpers/statusline.cjs)
- [.claude/settings.json](.claude/settings.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [data/npm-downloads.latest.json](data/npm-downloads.latest.json)
- [docs/assets/readme/badges/claude.svg](docs/assets/readme/badges/claude.svg)
- [docs/assets/readme/badges/clones.svg](docs/assets/readme/badges/clones.svg)
- [docs/assets/readme/badges/codex.svg](docs/assets/readme/badges/codex.svg)
- [docs/assets/readme/badges/downloads.svg](docs/assets/readme/badges/downloads.svg)
- [docs/assets/readme/badges/first-commit.svg](docs/assets/readme/badges/first-commit.svg)
- [docs/assets/readme/badges/generate.py](docs/assets/readme/badges/generate.py)
- [docs/assets/readme/badges/ruvector.svg](docs/assets/readme/badges/ruvector.svg)
- [docs/assets/readme/harness-explained.svg](docs/assets/readme/harness-explained.svg)
- [docs/assets/readme/harness-origins.svg](docs/assets/readme/harness-origins.svg)
- [docs/harness-origins.md](docs/harness-origins.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ruflo/README.md](ruflo/README.md)
- [ruflo/package.json](ruflo/package.json)
- [scripts/smoke-statusline-generator-delegation.mjs](scripts/smoke-statusline-generator-delegation.mjs)
- [v3/@claude-flow/cli/.claude/helpers/.helpers-version](v3/@claude-flow/cli/.claude/helpers/.helpers-version)
- [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json](v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json)
- [v3/@claude-flow/cli/.claude/helpers/statusline.cjs](v3/@claude-flow/cli/.claude/helpers/statusline.cjs)
- [v3/@claude-flow/cli/README.md](v3/@claude-flow/cli/README.md)
- [v3/@claude-flow/cli/__tests__/funnel.test.ts](v3/@claude-flow/cli/__tests__/funnel.test.ts)
- [v3/@claude-flow/cli/__tests__/helper-cli-resolution-trust.test.ts](v3/@claude-flow/cli/__tests__/helper-cli-resolution-trust.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-bridge-agentdb-lock.test.ts](v3/@claude-flow/cli/__tests__/memory-bridge-agentdb-lock.test.ts)
- [v3/@claude-flow/cli/__tests__/statusline-cost-display.test.ts](v3/@claude-flow/cli/__tests__/statusline-cost-display.test.ts)
- [v3/@claude-flow/cli/catalog-manifest.json](v3/@claude-flow/cli/catalog-manifest.json)
- [v3/@claude-flow/cli/package.json](v3/@claude-flow/cli/package.json)
- [v3/@claude-flow/cli/src/init/settings-generator.ts](v3/@claude-flow/cli/src/init/settings-generator.ts)
- [v3/@claude-flow/cli/src/init/statusline-generator.ts](v3/@claude-flow/cli/src/init/statusline-generator.ts)
- [v3/@claude-flow/memory/package.json](v3/@claude-flow/memory/package.json)
- [v3/@claude-flow/memory/src/agentdb-lock-guard.test.ts](v3/@claude-flow/memory/src/agentdb-lock-guard.test.ts)
- [v3/@claude-flow/memory/src/agentdb-lock-guard.ts](v3/@claude-flow/memory/src/agentdb-lock-guard.ts)
- [v3/package-lock.json](v3/package-lock.json)
- [v3/pnpm-lock.yaml](v3/pnpm-lock.yaml)

</details>



This page introduces Ruflo—its purpose, core capabilities, and the layered architecture shared across all subsystems. For layer-by-line implementation detail, see [Architecture Overview](#1.1). For the full package listing and monorepo structure, see [Package Structure](#1.2). For version history and migration guides, see [Version History and Migration](#1.3).

## Purpose

Ruflo (formerly **Claude Flow**) is a production-ready enterprise AI agent orchestration platform that transforms Claude Code and Codex into a multi-agent development environment. It enables teams to deploy, coordinate, and optimize specialized AI agents working together on complex software engineering tasks [package.json:2-10](), [README.md:95-97]().

- **CLI and MCP server** exposing tools to Claude Code sessions [v3/@claude-flow/cli/package.json:9-13](), [README.md:38-48]()
- **Swarm engine** coordinating 60+ specialized agent types in synchronized swarms [package.json:10-10](), [ruflo/package.json:4-4]()
- **Self-learning architecture** that improves agent selection using Q-learning and neural reinforcement [README.md:95-101]()
- **Vector memory system** backed by AgentDB v3 and HNSW indexing for sub-millisecond pattern retrieval [v3/@claude-flow/memory/package.json:3-5](), [package.json:106-108]()
- **Enterprise security** via validation, threat detection, and governance modules [v3/package-lock.json:28-47](), [v3/package-lock.json:132-136]()

The current version is **3.59.17** [package.json:3-3](). The project was officially rebranded to "Ruflo" at v3.5.0 [CHANGELOG.md:3-3](). WASM kernels written in Rust power the policy engine, embedding computations, and neural patterns [package.json:79-80](), [package.json:98-106]().

Sources: [package.json:1-10](), [README.md:95-101](), [v3/@claude-flow/cli/package.json:9-13](), [CHANGELOG.md:1-5]()

## Key Capabilities

| Capability | Description | Primary Component |
|---|---|---|
| **60+ specialized agents** | Per-agent configurations with typed capabilities (coder, reviewer, security-architect, etc.) | `@claude-flow/codex`, [package.json:10-10]() |
| **Swarm coordination** | Hierarchical-mesh topologies with consensus protocols (Raft, BFT) | `ruflo-swarm` plugin, [CLAUDE.md:121-126]() |
| **Self-learning routing** | Q-Learning router updated from task outcomes; routes to best experts | `QLearningRouter`, `SONA`, [README.md:99-101]() |
| **MCP integration** | Multi-transport MCP tools for Claude Code via stdio/HTTP/WebSocket | `@claude-flow/mcp`, `bin/mcp-server.js` [v3/@claude-flow/cli/package.json:10-13]() |
| **Vector memory** | HNSW vector search with AgentDB v3 controllers and per-agent scoping | `AgentDB`, `@claude-flow/memory` [v3/@claude-flow/memory/package.json:3-5]() |
| **SONA Intelligence** | Self-Optimizing Neural Architecture with Flash Attention and EWC++ | `@ruvector/sona`, `@ruvector/attention` [package.json:101-105]() |
| **Security hardening** | Command injection fixes, input validation, and AI defense | `@claude-flow/aidefence`, `@claude-flow/security` [CHANGELOG.md:60-61]() |
| **Context persistence** | ADR-051 infinite context with proactive archiving and restoration | `PreCompact` & `SessionStart` hooks [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:5-8]() |

Sources: [package.json:10-10](), [v3/@claude-flow/cli/package.json:9-13](), [v3/@claude-flow/memory/package.json:3-5](), [CLAUDE.md:121-126](), [CHANGELOG.md:60-61]()

---

## System Architecture

Every request enters through either the CLI (`bin/cli.js`) or the MCP server, passes through security validation, is classified by the Routing Layer, dispatched to an agent swarm, and the outcome is fed back into the RuVector intelligence layer. For a detailed breakdown, see [Architecture Overview](#1.1).

### System Layers Mapped to Code Entities

```mermaid
flowchart TB
    subgraph USER["User Layer"]
        U["UserPromptOrCLICommand"]
    end

    subgraph ENTRY["Entry Layer"]
        CLI["bin/cli.js"]
        MCPSRV["bin/mcp-server.js"]
        AID["aid-plugin-security"]
    end

    subgraph ROUTING["Routing Layer"]
        QL["QLearningRouter"]
        MOE["MixtureOfExperts"]
        HK["hook-handler.cjs"]
    end

    subgraph SWARM["Swarm Coordination"]
        TOPO["SwarmTopologies"]
        CONS["ConsensusProtocol"]
        CLM["ClaimsLedger"]
    end

    subgraph AGENTS["Agent System"]
        AG1["CoderAgent"]
        AG2["TesterAgent"]
        AG3["SecurityArchitectAgent"]
        AGMORE["SpecializedAgentSet"]
    end

    subgraph RESOURCES["Resources"]
        MEM["AgentDBMemoryService"]
        PROV["LLMProviders"]
        WORK["BackgroundWorkers"]
    end

    subgraph RUVECTOR["RuVector Intelligence Layer"]
        SONA["SONAEngine"]
        FLASH["FlashAttention"]
        HNSW["HNSWIndexer"]
        RB["ReasoningBank"]
    end

    subgraph LEARNING["Learning Loop"]
        L1["RETRIEVE"] --> L2["JUDGE"] --> L3["DISTILL"] --> L4["CONSOLIDATE"] --> L5["ROUTE"]
    end

    U --> CLI & MCPSRV
    CLI & MCPSRV --> AID
    AID --> QL & MOE & HK
    QL & MOE & HK --> TOPO & CONS & CLM
    TOPO & CONS & CLM --> AG1 & AG2 & AG3 & AGMORE
    AG1 & AG2 & AG3 & AGMORE --> MEM & PROV & WORK
    MEM --> SONA & FLASH & HNSW & RB
    SONA & FLASH & HNSW & RB --> L1
    L5 -.->|"feedbackLoop"| QL
```

Sources: [README.md:95-106](), [v3/@claude-flow/cli/package.json:9-13](), [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:1-10]()

### Layer Summary

| Layer | Role | Primary Code |
|---|---|---|
| **Entry** | CLI commands and MCP JSON-RPC reception | `bin/cli.js`, `@claude-flow/mcp` [v3/@claude-flow/cli/package.json:9-13]() |
| **Security** | Input validation, threat detection, injection prevention | `@claude-flow/aidefence`, `@claude-flow/security` [v3/package-lock.json:28-29](), [v3/package-lock.json:132-134]() |
| **Routing** | Task classification, agent selection, tier assignment | `QLearningRouter`, `SONA`, `hook-handler.cjs` [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:9-9]() |
| **Swarm** | Agent lifecycle, topology management, consensus | `UnifiedSwarmCoordinator`, `ruflo-swarm` [CLAUDE.md:121-126]() |
| **Agents** | Domain-specific task execution | `@claude-flow/codex`, `ruflo-core` [package.json:72-72]() |
| **Memory** | Vector storage, pattern retrieval, session persistence | `AgentDB`, `better-sqlite3`, `sql.js` [v3/@claude-flow/memory/package.json:20-25]() |
| **Intelligence** | Neural adaptation, attention optimization, vector indexing | `@ruvector/sona`, `@ruvector/attention` [package.json:101-105]() |
| **Learning** | Continuous improvement from task feedback | `ReasoningBank`, `RvfLearningStore` [v3/@claude-flow/memory/package.json:17-17]() |

Sources: [package.json:72-105](), [v3/@claude-flow/cli/package.json:9-13](), [v3/@claude-flow/memory/package.json:17-25]()

---

## Package Structure

The codebase is structured as a workspace monorepo. The `ruflo` npm package serves as the top-level umbrella entry point, while `v3/` houses the modular packages (`@claude-flow/*`) and Rust crates. For a complete inventory of packages, dependencies, and responsibilities, see [Package Structure](#1.2).

### Package Dependency Graph

```mermaid
graph TD
    NPM["ruflo-umbrella-npm"] --> CFCLI["@claude-flow/cli"]
    CFCLI --> CFMCP["@claude-flow/mcp"]
    CFCLI --> CFSHARED["@claude-flow/shared"]
    CFCLI -.->|"optional"| CFMEM["@claude-flow/memory"]
    CFCLI -.->|"optional"| CFSEC["@claude-flow/security"]
    CFCLI -.->|"optional"| CFCDX["@claude-flow/codex"]
    CFCLI -.->|"optional"| CFAID["@claude-flow/aidefence"]
    CFCLI -.->|"optional"| RVSONA["@ruvector/sona"]
    CFCLI -.->|"optional"| RVATT["@ruvector/attention"]
    CFCLI -.->|"optional"| AGDB["agentdb"]
```

Sources: [package.json:4-8](), [v3/@claude-flow/cli/package.json:100-143](), [ruflo/package.json:42-44]()

---

## Request Lifecycle

The following sequence traces a typical user request through the system, showing which code entities handle each stage.

### Request Flow: CLI to Agent to Learning Loop

```mermaid
sequenceDiagram
    participant User
    participant CLI as "bin/cli.js"
    participant AID as "aid-plugin-security"
    participant QL as "QLearningRouter"
    participant SWARM as "UnifiedSwarmCoordinator"
    participant AG as "SpecializedAgent"
    participant MEM as "AgentDBMemoryService"
    participant RB as "ReasoningBank"

    User->>CLI: "ruflo --agent coder --task ..."
    CLI->>AID: validate input & check security
    AID->>QL: route(taskDescription)
    QL->>SWARM: dispatch(agentType, topology)
    SWARM->>AG: execute(task)
    AG->>MEM: store/retrieve patterns
    MEM-->>AG: context results
    AG-->>SWARM: task result
    SWARM-->>QL: outcome(success, metrics)
    QL->>RB: recordOutcome(pattern, score)
    RB-->>QL: updated weights
    SWARM-->>CLI: final response
    CLI-->>User: formatted output
```

Sources: [README.md:95-106](), [v3/@claude-flow/cli/package.json:9-13](), [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:5-8]()

---

## Self-Learning Loop

The learning loop runs as agents complete tasks. Each stage is implemented by a specific component and triggered by the hook chain managed by `hook-handler.cjs`.

| Stage | System Component | Trigger Event |
|---|---|---|
| **RETRIEVE** | `ReasoningBank.search()` | `SessionStart` [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:5-5]() |
| **JUDGE** | Quality scoring & validation | `PostToolUse` [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:6-6]() |
| **DISTILL** | Pattern extraction | `SubagentStop` [CHANGELOG.md:43-47]() |
| **CONSOLIDATE** | EWC++ weight consolidation | `SessionEnd` [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:5-8]() |
| **ROUTE** | Q-table update | `UserPromptSubmit` [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:6-6]() |

The hook system allows for intelligent workflow automation through self-learning. These hooks are executed via the `hook-handler.cjs` script and monitored by the `intelligence.cjs` helper [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:6-7]().

For historical context, breaking changes, and migration instructions between major versions, refer to [Version History and Migration](#1.3).

Sources: [README.md:95-106](), [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json:5-9](), [CHANGELOG.md:1-5]()

---

