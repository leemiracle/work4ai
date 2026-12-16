<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 3 Data Sources · fetched 2026-11-19 -->

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config-reader.ts](src/config-reader.ts)
- [src/cost.ts](src/cost.ts)
- [src/external-usage.ts](src/external-usage.ts)
- [src/render/lines/cost.ts](src/render/lines/cost.ts)
- [src/speed-tracker.ts](src/speed-tracker.ts)
- [src/stdin.ts](src/stdin.ts)
- [tests/cost-coverage.test.js](tests/cost-coverage.test.js)
- [tests/external-usage.test.js](tests/external-usage.test.js)
- [tests/speed-tracker.test.js](tests/speed-tracker.test.js)
- [tests/stdin.test.js](tests/stdin.test.js)

</details>



## Purpose and Scope

This document provides a high-level overview of the data sources consumed by `claude-hud` to construct its real-time terminal status line. Because `claude-hud` operates as a stateless plugin invoked frequently by Claude Code [src/index.ts:17-130](), it must gather session metadata, stream state, historical transcripts, environment configurations, version control status, and supplementary runtime metrics on every execution. 

As a parent page, this document outlines the architecture of these inputs and links to dedicated child pages for deep technical dives into each subsystem:
- For stdin stream handling, context calculations, and model/provider resolution, see [Stdin Processing](#3.1).
- For JSONL transcript analysis, token accumulation, and agent/tool tracking, see [Transcript Parsing](#3.2).
- For configuration file discovery, MCP counting, and external usage sidecars, see [Configuration Files and External Usage](#3.3).
- For version control integration (Git and Jujutsu), see [Git and Jujutsu Status](#3.4).
- For derived authentication detection, Claude Code version checking, and custom commands, see [Auth, Version and Extra Commands](#3.5).

Sources: [src/index.ts:17-130](), [src/stdin.ts:28-144]()

---

## Overview of Data Inputs

The HUD relies on multiple independent, non-overlapping data streams to compose the unified [RenderContext](#2.3). Each input satisfies a distinct aspect of the active session state.

| Data Source | Primary Information | Authoritative For | Reader Implementation |
|-------------|---------------------|-------------------|-----------------------|
| **Stdin JSON** | Model ID, context window tokens, native percentage | Model identity, token usage | `readStdin()` [src/stdin.ts:28-144]() |
| **Transcript JSONL** | Tool usage, agent status, todos, session history | Runtime event logs | `parseTranscript()` |
| **Configuration Files** | `CLAUDE.md`, rules, MCP servers, hooks | Project & user setup | `countConfigs()` [src/config-reader.ts:70-93]() |
| **Git / Jujutsu** | Branch name, ahead/behind counts, diff stats | Version control state | VCS runner & worker |
| **Supplementary** | External usage limits, auth cache, version info | Sidecar metrics | `getUsageFromExternalSnapshot()` [src/external-usage.ts:46-92]() |

Sources: [src/stdin.ts:28-144](), [src/config-reader.ts:70-93](), [src/external-usage.ts:46-92]()

---

## Data Flow Architecture

The following diagram illustrates how raw inputs bridge from Natural Language Space into code entities within `main()` [src/index.ts:17-130]() to form the aggregated execution state.

```mermaid
graph TB
    subgraph "Natural Language Space"
        StdinStream["Stdin JSON Stream"] --> ReadStdin["readStdin() [src/stdin.ts:28-144]"]
        TranscriptFile["Transcript JSONL File"] --> ParseTranscript["parseTranscript()"]
        ConfigFiles["User/Project Config Files"] --> CountConfigs["countConfigs() [src/config-reader.ts:70-93]"]
        ExternalFile["External Usage Sidecar"] --> ReadExternal["getUsageFromExternalSnapshot() [src/external-usage.ts:46-92]"]
    end

    subgraph "Code Entity Space"
        ReadStdin --> StdinData["StdinData [src/types.ts]"]
        ParseTranscript --> TranscriptData["TranscriptData [src/types.ts]"]
        CountConfigs --> ConfigCounts["ConfigCounts [src/config-reader.ts:10-16]"]
        ReadExternal --> UsageData["UsageData [src/types.ts]"]
    end

    StdinData --> Main["main() [src/index.ts:17-130]"]
    TranscriptData --> Main
    ConfigCounts --> Main
    UsageData --> Main
    Main --> RenderContext["RenderContext [src/types.ts]"]
```

**Diagram: Data source ingestion pipeline**

Sources: [src/index.ts:17-130](), [src/stdin.ts:28-144](), [src/config-reader.ts:10-93](), [src/external-usage.ts:46-92]()

---

## Core Data Subsystems

### Stdin Processing
Claude Code pipes session state directly to the plugin via standard input as a JSON payload. The `readStdin()` function parses this input asynchronously with safeguards against hanging streams and payload size limits [src/stdin.ts:28-144](). Stdin is the sole source of truth for token usage, model configuration, and session working directory (`cwd`).
- For detailed stream handling, rate-limit windows, and effort levels, see [Stdin Processing](#3.1).

Sources: [src/stdin.ts:28-144]()

### Transcript Parsing
The JSONL transcript located via `stdin.transcript_path` logs every historical event in the session. `claude-hud` reads and caches this file to extract tool executions, active background agents, skills, MCP errors, and todo items [src/transcript.ts]().
- For parsing strategies, token aggregation, and prompt-cache anchors, see [Transcript Parsing](#3.2).

Sources: [src/transcript.ts]()

### Configuration Files and External Usage
Project rules, configuration files, and sidecar metrics are discovered via the `config-reader` module [src/config-reader.ts:1-529](). This subsystem recursively scans user directories and project roots to count `CLAUDE.md` files, rules directories, active MCP servers, and hooks [src/config-reader.ts:70-168](). External usage sidecars provide auxiliary rate-limit tracking [src/external-usage.ts:46-92]().
- For file counting rules and sidecar synchronization, see [Configuration Files and External Usage](#3.3).

Sources: [src/config-reader.ts:1-529](), [src/external-usage.ts:46-92]()

### Git and Jujutsu Status
Version control metrics are gathered to provide real-time repository feedback in the status line. The HUD supports both Git and Jujutsu (`jj`) repositories, reporting branch names, commit deltas (ahead/behind), and file modification statistics [src/vcs-status.ts]().
- For runner workers, diff stats, and VCS abstractions, see [Git and Jujutsu Status](#3.4).

Sources: [src/vcs-status.ts]()

### Auth, Version and Extra Commands
Additional runtime metadata is acquired through derived-auth checks, local CLI version detection, and custom command evaluation. These sources ensure the HUD can display authentication states, update prompts, and execute user-defined custom command sources [src/auth.ts]().
- For secure cache mechanics and custom command integration, see [Auth, Version and Extra Commands](#3.5).

Sources: [src/auth.ts]()

---

## Aggregated Data Structures

The ingestion pipeline unifies all disparate sources into the central `RenderContext` data structure. Renderers consume this unified object rather than reading individual files or streams directly.

```mermaid
classDiagram
    class StdinData {
        +string transcript_path
        +string cwd
        +ModelInfo model
        +ContextWindow context_window
    }
    
    class TranscriptData {
        +ToolEntry[] tools
        +AgentEntry[] agents
        +TodoItem[] todos
        +SessionTokenUsage sessionTokens
    }
    
    class ConfigCounts {
        +number claudeMdCount
        +number rulesCount
        +number mcpCount
        +number hooksCount
    }

    class UsageData {
        +number fiveHour
        +number sevenDay
        +Date fiveHourResetAt
        +Date sevenDayResetAt
    }
    
    class RenderContext {
        +StdinData stdin
        +TranscriptData transcript
        +ConfigCounts config
        +UsageData externalUsage
    }
    
    RenderContext --> StdinData
    RenderContext --> TranscriptData
    RenderContext --> ConfigCounts
    RenderContext --> UsageData
```

**Diagram: RenderContext entity relationships**

Sources: [src/index.ts:17-130](), [src/types.ts:1-200]()

---

