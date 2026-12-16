<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 9 Core SDK (@mindfoldhq/trellis-core) · fetched 2026-11-13 -->

# Core SDK (@mindfoldhq/trellis-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-mem.md](.trellis/spec/cli/backend/commands-mem.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-docs-changelog.js](packages/cli/scripts/check-docs-changelog.js)
- [packages/cli/scripts/check-manifest-continuity.js](packages/cli/scripts/check-manifest-continuity.js)
- [packages/cli/scripts/create-manifest.js](packages/cli/scripts/create-manifest.js)
- [packages/cli/src/commands/mem.ts](packages/cli/src/commands/mem.ts)
- [packages/cli/src/configurators/qoder.ts](packages/cli/src/configurators/qoder.ts)
- [packages/cli/src/migrations/manifests/0.3.7.json](packages/cli/src/migrations/manifests/0.3.7.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json](packages/cli/src/migrations/manifests/0.5.0-beta.10.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.5.json](packages/cli/src/migrations/manifests/0.5.0-beta.5.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.9.json](packages/cli/src/migrations/manifests/0.5.0-beta.9.json)
- [packages/cli/src/templates/claude/agents/trellis-research.md](packages/cli/src/templates/claude/agents/trellis-research.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-research.md](packages/cli/src/templates/codebuddy/agents/trellis-research.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-session-insight/SKILL.md](packages/cli/src/templates/common/bundled-skills/trellis-session-insight/SKILL.md)
- [packages/cli/test/commands/mem-helpers.test.ts](packages/cli/test/commands/mem-helpers.test.ts)
- [packages/cli/test/commands/mem-integration.test.ts](packages/cli/test/commands/mem-integration.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/mem/adapters/opencode.ts](packages/core/src/mem/adapters/opencode.ts)
- [packages/core/src/mem/adapters/pi.ts](packages/core/src/mem/adapters/pi.ts)
- [packages/core/src/mem/adapters/zcode.ts](packages/core/src/mem/adapters/zcode.ts)
- [packages/core/src/mem/internal/paths.ts](packages/core/src/mem/internal/paths.ts)
- [packages/core/src/mem/projects.ts](packages/core/src/mem/projects.ts)
- [packages/core/src/mem/sessions.ts](packages/core/src/mem/sessions.ts)
- [packages/core/src/mem/types.ts](packages/core/src/mem/types.ts)
- [packages/core/test/mem/adapters.test.ts](packages/core/test/mem/adapters.test.ts)
- [packages/core/test/mem/api.test.ts](packages/core/test/mem/api.test.ts)
- [packages/core/test/mem/phase.test.ts](packages/core/test/mem/phase.test.ts)

</details>



The `@mindfoldhq/trellis-core` package provides the foundational TypeScript SDK for Trellis. It encapsulates core domain primitives related to agent communication channels, memory management, and task lifecycle. This package is primarily consumed by the Trellis CLI (`@mindfoldhq/trellis`) and other downstream Node.js services that interact with the Trellis ecosystem [packages/core/package.json:2-4]().

The SDK is organized into four main sub-packages exported via the package manifest: `channel`, `mem`, `task`, and `testing` [packages/core/package.json:8-34]().

---

## Sub-packages Overview

### Channel API

The `channel` sub-package provides core primitives for inter-agent communication and state management. It defines `ChannelEvent` types, `ChannelScope`, `WorkerState`, and `InboxPolicy`, managing the flow and persistence of agent interactions.

The underlying architecture is event-sourced, storing every interaction as an immutable event in a JSONL file (`events.jsonl`). The core is responsible for sequence allocation, including logic to reconcile event sequences reliably even if the events file is partially corrupted (e.g., a "torn tail" or incomplete JSONL line) to ensure monotonically increasing `seq` numbers.

This event-sourced design underpins the Trellis supervisory and agent concurrency model, supporting CLI worker adapters such as Claude and Codex.

For thorough technical details on the channel API, including event types, event-sourcing mechanism, the CLI supervisor, worker adapters, and channel subcommands, see [Channel API and trellis channel Command](#9.1).

Sources:  
- [packages/core/package.json:8-34]()

---

### Mem and Task APIs

The `mem` sub-package acts as an offline retrieval engine for local AI session stores. It reads conversation history and session metadata from multiple AI coding platforms including Claude Code, Codex, Devin CLI, Grok, Pi Agent, ZCode, and OpenCode [packages/core/src/mem/internal/paths.ts:13-22]().

To accommodate the diverse platform storage formats (JSONL, SQLite databases), it provides adapters to normalize these into a unified dialogue model (`DialogueTurn`). It also includes complex logic for platform-specific path sanitation (e.g., Claude replaces path separators with dashes) and database location resolution functions such as `opencodeDbPath()` and `devinCliDbPath()` [packages/core/src/mem/internal/paths.ts:38-88]().

The `task` sub-package defines the `TrellisTaskRecord` schema and utilities to load, write, and manage task lifecycle state, including phase inference and record validation.

The `testing` sub-package offers utilities and fixtures to facilitate testing of persisted-session adapters, including mocking home directories and file systems [packages/core/test/mem/adapters.test.ts:24-44]().

For a detailed exploration of the memory retrieval APIs and task primitives, see [Mem and Task APIs](#9.2).

Sources:  
- [packages/core/src/mem/internal/paths.ts:13-171]()  
- [packages/core/test/mem/adapters.test.ts:24-63]()  

---

## Core SDK Architecture

The `@mindfoldhq/trellis-core` package forms the backbone for the Trellis ecosystem, providing essential data structures and logic consumed by the CLI and downstream services [packages/cli/package.json:54-55]().

### Core SDK Dependencies and Consumers

The diagram below bridges the high-level sub-packages to their code entities and consumers inside the Trellis monorepo.

```mermaid
graph TD
    subgraph "TrellisMonorepo"
        CORE["@mindfoldhq/trellis-core"] --> CLI["@mindfoldhq/trellis (CLI)"]
        CORE --> SERVICES["Downstream Node Services"]

        subgraph "Sub-Package Exports"
            CH["channel/"]
            ME["mem/"]
            TA["task/"]
            TE["testing/"]
        end

        CORE --- CH
        CORE --- ME
        CORE --- TA
        CORE --- TE
    end

    CLI -- "imports @mindfoldhq/trellis-core/mem" --> ME
    CLI -- "imports @mindfoldhq/trellis-core/channel" --> CH
    CLI -- "imports @mindfoldhq/trellis-core/task" --> TA

    subgraph "Code Entity Space"
        D1["ChannelEvent / InboxPolicy / reconcileSeq"]
        E1["claudeSearch / piListSessions / opencodeDbPath / devinCliDbPath"]
        F1["TrellisTaskRecord / loadTaskRecord"]
        G1["vi.hoisted / snapshotTestState"]
    end

    CH --- D1
    ME --- E1
    TA --- F1
    TE --- G1
```
*Title: Core SDK Structure and Code Entities*

Sources:  
- [packages/core/package.json:2-34]()  
- [packages/cli/package.json:54-55]()

---

### Memory Retrieval and Platform Adaptation

The `mem` sub-package implements adapters for AI session history from various platforms, each with unique storage conventions [packages/core/src/mem/internal/paths.ts:13-22]().

These adapters translate the diverse raw formats into a common `DialogueTurn` model, enabling unified search, context extraction, and dialogue slicing [packages/core/src/mem/sessions.ts:77-114]().

The illustration below maps platform adapters to internal helpers and the unified dialogue model used throughout the SDK.

```mermaid
graph TD
    subgraph "PlatformAdapters"
        CL["claude.ts (JSONL)"]
        CX["codex.ts (JSONL)"]
        PI["pi.ts (JSONL Tree)"]
        ZC["zcode.ts (SQLite)"]
        OC["opencode.ts (SQLite)"]
        DV["devin.ts (SQLite)"]
        GR["grok.ts (JSONL)"]
    end

    subgraph "InternalRetrieval"
        PTH["paths.ts (HOME Discovery)"]
        SQL["sqlite-readonly.ts (Zero-Dep Parser)"]
    end

    subgraph "UnifiedModel"
        DT["DialogueTurn"]
        SH["SearchHit"]
    end

    CL -- "uses" --> PTH
    CX -- "uses" --> PTH
    PI -- "uses" --> PTH
    GR -- "uses" --> PTH
    OC -- "uses" --> PTH
    DV -- "uses" --> PTH
    ZC -- "uses" --> PTH

    OC -- "uses" --> SQL
    ZC -- "uses" --> SQL
    DV -- "uses" --> SQL

    CL -- "produces" --> DT
    CX -- "produces" --> DT
    PI -- "produces" --> DT
    ZC -- "produces" --> DT
    OC -- "produces" --> DT
    DV -- "produces" --> DT
    GR -- "produces" --> DT

    DT -- "queried via" --> SH
```
*Title: Memory Retrieval and Platform Adaptation Pipeline*

Sources:  
- [packages/core/src/mem/internal/paths.ts:13-102]()  
- [packages/core/src/mem/adapters/opencode.ts:1-23]()  
- [packages/core/src/mem/sessions.ts:77-114]()

---

## Navigation to Child Pages

This page serves as a high-level overview of the core SDK. For in-depth technical details, configuration, and usage examples, consult the corresponding child pages:

- [Channel API and trellis channel Command](#9.1)  
  Detailed documentation of the `channel` sub-package, including event types, the event-sourced storage, the CLI supervisor pattern, worker adapter implementations (Claude, Codex), idle timers, and channel-related CLI subcommands.

- [Mem and Task APIs](#9.2)  
  Comprehensive guide to the `mem` sub-package’s session retrieval, dialogue extraction, platform adapters, session search, and SQLite readonly adapters; plus the `trellis mem` CLI command. Also covers the `task` sub-package schema helpers and the testing utilities bundled in the core package.

Sources:  
- [packages/core/package.json:8-34]()

---

# Summary

- The Core SDK provides foundational abstractions for communication channels, memory session retrieval, task lifecycle management, and testing utilities [packages/core/package.json:2-4]().
- It is structured into four main sub-packages: `channel`, `mem`, `task`, and `testing` [packages/core/package.json:8-34]().
- The event-sourced channel model records immutable agent events for robust supervision.
- The memory package normalizes diverse AI session data across platforms to enable powerful offline search and extraction [packages/core/src/mem/sessions.ts:62-114]().
- The task package encodes task metadata schema and phase management useful across AI workflows.
- The testing utilities assist in robust validation of persisted session adapters [packages/core/test/mem/adapters.test.ts:1-10]().
- The Trellis CLI and downstream services depend on this package to implement AI workflows, platform integration, and developer tooling [packages/cli/package.json:54-55]().

For detailed API and usage guidance, explore the linked child pages.

Sources:  
- [packages/core/package.json:2-34]()  
- [packages/cli/package.json:54-55]()  
- [packages/core/src/mem/sessions.ts:62-114]()  
- [packages/core/test/mem/adapters.test.ts:1-10]()

---

