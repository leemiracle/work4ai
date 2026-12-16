<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-cn.md](README.zh-cn.md)
- [assets/oh-my-opencode.schema.json](assets/oh-my-opencode.schema.json)
- [bun.lock](bun.lock)
- [changes.md](changes.md)
- [docs/examples/coding-focused.jsonc](docs/examples/coding-focused.jsonc)
- [docs/examples/default.jsonc](docs/examples/default.jsonc)
- [docs/examples/planning-focused.jsonc](docs/examples/planning-focused.jsonc)
- [docs/guide/agent-model-matching.md](docs/guide/agent-model-matching.md)
- [docs/guide/installation.md](docs/guide/installation.md)
- [docs/guide/orchestration.md](docs/guide/orchestration.md)
- [docs/guide/overview.md](docs/guide/overview.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/reference/features.md](docs/reference/features.md)
- [docs/reference/omo-json.md](docs/reference/omo-json.md)
- [package.json](package.json)
- [packages/omo-native/bin/lib/provider-map.json](packages/omo-native/bin/lib/provider-map.json)
- [packages/omo-native/package.json](packages/omo-native/package.json)
- [packages/omo-native/test/package-shape.test.ts](packages/omo-native/test/package-shape.test.ts)
- [packages/omo-native/test/senpi-pin.test.ts](packages/omo-native/test/senpi-pin.test.ts)
- [packages/omo-senpi/changes.md](packages/omo-senpi/changes.md)
- [packages/omo-senpi/package.json](packages/omo-senpi/package.json)
- [packages/omo-senpi/src/package-shape.test.ts](packages/omo-senpi/src/package-shape.test.ts)
- [packages/senpi-task/changes.md](packages/senpi-task/changes.md)
- [packages/senpi-task/package.json](packages/senpi-task/package.json)
- [packages/senpi-task/src/category/coverage.test.ts](packages/senpi-task/src/category/coverage.test.ts)
- [script/build-schema-document.ts](script/build-schema-document.ts)
- [script/build-schema.test.ts](script/build-schema.test.ts)
- [script/build-schema.ts](script/build-schema.ts)
- [script/script-typecheck.test.ts](script/script-typecheck.test.ts)

</details>



## Purpose and Scope

This page introduces **oh-my-openagent** (previously **oh-my-opencode**) as a multi-harness AI agent orchestration system supporting OpenCode, Codex/LazyCodex, Senpi, and the standalone OmO Native edition [docs/guide/installation.md:3-8](). The system transforms single AI coding assistants into a coordinated, multi-model agent team equipped with integrated tooling and strict discipline guarantees [README.md:49-80]().

As a PARENT page, it provides a high-level architectural overview and links down to specialized child pages for deeper exploration:
- **[Quick Start](#1.1)** — Rapid getting-started guide with installation across harnesses and running the first `ultrawork` command [docs/guide/installation.md:3-16]().
- **[Key Concepts](#1.2)** — Core terminology including `ultrawork`, Discipline Agents, IntentGate, Hash-Anchored Edit, categories, skills, harnesses, and migration paths [docs/reference/configuration.md:3-111]().

Sources: [README.md:49-80](), [docs/guide/installation.md:3-8](), [docs/reference/configuration.md:3-111]()

---

## What is Oh My OpenAgent?

Oh My OpenAgent breaks free from single-provider, single-model lock-in by orchestrating heterogeneous models across multiple providers. It selects specialized models based on their distinct strengths and coordinates them into unified multi-agent workflows [README.md:56-80](), [README.ko.md:58-80](), [README.ja.md:56-77]().

Key pillars of the architecture include:

- **Multi-Harness Architecture:** Ships in multiple editions:
  - **Ultimate Edition** (`oh-my-opencode` plugin for OpenCode with the complete feature set)
  - **Light Edition** (`omo-codex` plugin for ChatGPT Subscription CLI Codex)
  - **Senpi Adapter** (`omo-senpi` for native Senpi task orchestration)
  - **OmO Native** (`omo-ai` standalone edition with the OMO extension built into a pinned `senpi` runtime) [docs/guide/installation.md:3-9]().

- **Discipline Agents:** A curated roster of specialized agents (such as `Sisyphus`, `Hephaestus`, `Prometheus`, `Atlas`, `Oracle`, `Librarian`, and `Explore`), each with dedicated prompts, fallback model chains, and strict tool permissions [docs/reference/features.md:5-27]().

- **Unified Configuration Engine (`omo.jsonc`):** Controlled via a single harness-spanning configuration file implementing a 4-layer resolution model (shared base → harness block → profile → profile-harness), backed by an automated lock-and-journal migration engine [docs/reference/configuration.md:3-111]().

- **Robust Tooling and Hooks:** Built-in LSP and AST-grep tools, hashline-based content hashing/editing (`hashline-core`), background task managers, a 5-tier hook composition model, and thread/session lifecycle control [package.json:15-22](), [docs/reference/features.md:5-27]().

Sources: [README.md:49-80](), [docs/guide/installation.md:3-9](), [docs/reference/features.md:5-27](), [docs/reference/configuration.md:3-111]()

---

## System Architecture at a Glance

The following diagrams bridge natural language concepts (such as agent roles and user commands) to concrete code entities (package directories, modules, and classes) to clarify how high-level workflows map into the monorepo structure.

### Core Package Layer DAG

**The core package dependencies and harness adapter layers**

```mermaid
graph TB
    subgraph "HarnessAdapters"
        OC["packages/omo-opencode"]
        CX["packages/omo-codex"]
        SP["packages/omo-senpi"]
        NT["packages/omo-native"]
    end
    
    subgraph "CorePackages"
        Config["packages/omo-config-core"]
        ModelCore["packages/model-core"]
        AgentsCore["packages/agents-md-core"]
        Boulder["packages/boulder-state"]
        PromptsCore["packages/prompts-core"]
        RulesEngine["packages/rules-engine"]
        HashlineCore["packages/hashline-core"]
        LspCore["packages/lsp-core"]
        TmuxCore["packages/tmux-core"]
        SkillsLoader["packages/skills-loader-core"]
        TeamCore["packages/team-core"]
        DelegateCore["packages/delegate-core"]
        MemoryCore["packages/memory-core"]
        IsolationCore["packages/isolation-core"]
        TelemetryCore["packages/telemetry-core"]
    end
    
    subgraph "ExecutionEngines"
        SenpiTask["packages/senpi-task"]
        OpenClaw["packages/openclaw-core"]
    end
    
    OC --> Config
    CX --> Config
    SP --> Config
    NT --> Config
    
    OC --> DelegateCore
    OC --> TeamCore
    
    SP --> SenpiTask
    NT --> SenpiTask
    OC --> OpenClaw
    
    DelegateCore --> ModelCore
    AgentsCore --> RulesEngine
    HashlineCore --> Boulder
    MemoryCore --> ModelCore
    IsolationCore --> MemoryCore
    TelemetryCore --> Config
```

This dependency graph illustrates how harness adapters (`packages/omo-opencode`, `packages/omo-codex`, `packages/omo-senpi`, `packages/omo-native`) depend upon shared foundational packages like `packages/omo-config-core`, `packages/model-core`, and `packages/delegate-core`.

Sources: [package.json:8-43](), [docs/reference/configuration.md:44-47]()

---

### Agent Orchestration and Delegation

**How the main orchestrator delegates to specialist agents via task tools**

```mermaid
graph LR
    subgraph "OrchestrationLayer"
        Sisyphus["Sisyphus (Main Orchestrator)"]
    end

    subgraph "SpecialistAgents"
        Hephaestus["Hephaestus (Deep Worker)"]
        Prometheus["Prometheus (Strategic Planner)"]
        Atlas["Atlas (Todo Master)"]
        Oracle["Oracle (Consultant)"]
        Librarian["Librarian (Docs Specialist)"]
        Explore["Explore (Codebase Search)"]
    end

    subgraph "ToolInterfaces"
        DelegateTask["delegate_task (packages/delegate-core)"]
        BackgroundTask["background_task (packages/omo-opencode)"]
        TmuxAction["tmux_action (packages/tmux-core)"]
        CallOmoAgent["call_omo_agent (packages/omo-opencode)"]
    end

    Sisyphus -->|"calls"| DelegateTask
    Sisyphus -->|"calls"| BackgroundTask
    Sisyphus -->|"calls"| TmuxAction
    Sisyphus -->|"calls"| CallOmoAgent

    DelegateTask --> Hephaestus
    DelegateTask --> Prometheus
    DelegateTask --> Atlas
    DelegateTask --> Oracle
    DelegateTask --> Librarian
    DelegateTask --> Explore
```

The primary orchestrator agent `Sisyphus` delegates subtasks using `delegate_task` from `packages/delegate-core` to invoke specialist agents, managing background tasks and session concurrency through dedicated tool interfaces.

Sources: [docs/reference/features.md:5-27](), [package.json:15-23]()

---

## Key Components and Sub-Topics

- **[Quick Start](#1.1)** — Rapid installation walkthroughs across OpenCode Ultimate, Codex Light, and OmO Native editions, platform binary setup, and executing the first `ultrawork` command [docs/guide/installation.md:3-16]().
- **[Key Concepts](#1.2)** — Core terminology and architectural primitives including `ultrawork`, Discipline Agents, IntentGate authorization, Hash-Anchored Edits, categories vs skills, and configuration migration [docs/reference/configuration.md:3-111]().

---

# 1.1 Quick Start

For detailed installation steps, CLI setup, and first `ultrawork` commands across all supported harnesses, refer to the child page **[Quick Start](./quick-start.md)** and the installation guide [docs/guide/installation.md:3-25]().

Sources: [docs/guide/installation.md:3-25]()

# 1.2 Key Concepts

For in-depth explanations of core terminology, orchestration protocols, the `omo.jsonc` configuration model, and legacy directory migrations, refer to the child page **[Key Concepts](./key-concepts.md)** and the configuration reference [docs/reference/configuration.md:3-111]().

Sources: [docs/reference/configuration.md:3-111]()

---

# Footnotes

- The multi-harness design allows `oh-my-openagent` to run seamlessly as an OpenCode plugin, a Codex plugin, or a standalone Senpi-backed native binary (`omo-ai`).
- Discipline Agents are specialized AI assistants tuned for strategic planning, deep coding, documentation search, and verification.
- The `omo.jsonc` file unifies configuration across all harnesses with hierarchical layer resolution and lock-and-journal migration.

---

# Sources

- CHANGELOG.md:1-37
- package.json:1-136
- changes.md:1-23
- bun.lock:1-186
- packages/omo-senpi/changes.md:1-32
- README.md:1-80
- README.ko.md:1-119
- assets/oh-my-opencode.schema.json:1-230
- README.ja.md:1-112
- packages/senpi-task/changes.md:1-74
- docs/reference/configuration.md:1-111
- docs/guide/installation.md:1-79

---

