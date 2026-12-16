<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 7 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/constants.ts](src/constants.ts)
- [src/transcript.ts](src/transcript.ts)
- [src/types.ts](src/types.ts)
- [tests/core.test.js](tests/core.test.js)

</details>



This section provides technical reference documentation for claude-hud developers and advanced users. It covers the core implementation details, code organization, data structures, and integration points with Claude Code.

For development workflow and setup instructions, see [Development](#5). For architectural concepts and data flow patterns, see [Architecture](#2).

---

## Overview

The claude-hud plugin is implemented as a stateless Node.js executable that runs on each statusline invocation (~300ms intervals). The plugin reads from three data sources, aggregates them into a unified context, and renders conditional output lines.

**Key Technical Characteristics:**
- Stateless execution model (no persistent state between invocations) [src/index.ts:59-135]()
- Synchronous data aggregation from multiple sources [src/index.ts:73-115]()
- Conditional rendering based on data availability [src/render/lines/project.ts:58-169]()
- ANSI-formatted output for terminal display [src/render/colors.ts:1-20]()
- TypeScript implementation compiled to ES2022 JavaScript [package.json:1-10]()

Sources: [src/index.ts:59-135](), [src/render/lines/project.ts:58-169](), [src/render/colors.ts:1-20]()

---

## Code Structure Overview

The following diagram illustrates the execution flow and relationship between primary code entities.

**Execution Flow Through Code Entities**

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()<br/>(index.ts:38-142)"]
    end
    
    subgraph "Data Acquisition"
        readStdin["readStdin()<br/>(stdin.ts)"]
        parseTranscript["parseTranscript()<br/>(transcript.ts)"]
        countConfigs["countConfigs()<br/>(config-reader.ts)"]
        getGitStatus["getGitStatus()<br/>(git.ts)"]
    end
    
    subgraph "Data Structures"
        StdinData["StdinData<br/>(types.ts:4-46)"]
        TranscriptData["TranscriptData<br/>(types.ts:110-120)"]
        RenderContext["RenderContext<br/>(types.ts:122-139)"]
    end
    
    subgraph "Rendering"
        render["render()<br/>(render/index.ts)"]
        renderProjectLine["renderProjectLine()<br/>(project.ts:58-169)"]
        renderToolsLine["renderToolsLine()<br/>(tools.ts)"]
        renderAgentsLine["renderAgentsLine()<br/>(agents.ts)"]
        renderTodosLine["renderTodosLine()<br/>(todos.ts)"]
    end
    
    main --> readStdin
    main --> parseTranscript
    main --> countConfigs
    main --> getGitStatus
    
    readStdin --> StdinData
    parseTranscript --> TranscriptData
    
    StdinData --> RenderContext
    TranscriptData --> RenderContext
    
    RenderContext --> render
    
    render --> renderProjectLine
    render --> renderToolsLine
    render --> renderAgentsLine
    render --> renderTodosLine
    
    style main fill:#f9f9f9
    style RenderContext fill:#f9f9f9
    style render fill:#f9f9f9
```

This diagram maps the complete execution path using actual function and type names. The `main()` function orchestrates data acquisition, aggregates results into `RenderContext`, and delegates to the `render()` coordinator.

Sources: [src/index.ts:38-142](), [src/types.ts:122-139](), [src/render/lines/project.ts:58-169]()

---

## Data Type Hierarchy

The system relies on a unified context object to drive the rendering logic.

**TypeScript Interface Relationships**

```mermaid
graph LR
    subgraph "Input Types"
        StdinData["StdinData<br/>━━━━━━━━<br/>transcript_path?: string<br/>cwd?: string<br/>model?: {id, display_name}<br/>context_window?: ContextInfo<br/>effort?: EffortInfo"]
    end
    
    subgraph "Transcript Types"
        TranscriptData["TranscriptData<br/>━━━━━━━━<br/>tools: ToolEntry[]<br/>agents: AgentEntry[]<br/>todos: TodoItem[]<br/>sessionStart?: Date"]
        
        ToolEntry["ToolEntry<br/>━━━━━━━━<br/>id: string<br/>name: string<br/>status: 'running' | 'completed' | 'error'"]
        
        AgentEntry["AgentEntry<br/>━━━━━━━━<br/>id: string<br/>type: string<br/>status: 'running' | 'completed'"]
    end
    
    subgraph "Unified Context"
        RenderContext["RenderContext<br/>━━━━━━━━<br/>stdin: StdinData<br/>transcript: TranscriptData<br/>claudeMdCount: number<br/>rulesCount: number<br/>usageData: UsageData | null<br/>gitStatus: GitStatus | null"]
    end
    
    StdinData --> RenderContext
    TranscriptData --> RenderContext
    TranscriptData --> ToolEntry
    TranscriptData --> AgentEntry
    
    style RenderContext fill:#f9f9f9
    style StdinData fill:#f9f9f9
    style TranscriptData fill:#f9f9f9
```

All primary interfaces are defined in [src/types.ts:4-139](). The `RenderContext` interface serves as the central aggregation point, combining data from all sources (stdin, transcript, config files) plus computed values like `sessionDuration`.

Sources: [src/types.ts:4-139](), [src/index.ts:116-133]()

---

## Detailed Reference Documentation

The following child pages provide exhaustive details on specific subsystems:

- **[Constants and Thresholds](#7.1)**: Documentation of system constants like `AUTOCOMPACT_BUFFER_PERCENT`, cache versions, prompt-cache TTL tiers, size limits and other system constants.
- **[Data Interfaces](#7.2)**: Complete reference of all TypeScript interfaces used for data exchange, including `StdinData`, `TranscriptData`, `ToolEntry`, `AgentEntry`, `TodoItem`, `SessionTokenUsage`, `UsageData`, `MemoryInfo`, `EffortInfo`, and `RenderContext`.
- **[Claude Integration](#7.3)**: Details on how the HUD integrates with Claude Code, specifically the GitHub Actions integration and `CLAUDE.md` repo guidance for automated assistance/review.
- **[Repository and Build Layout](#7.4)**: Overview of the repository organization, the purpose of the `src/` and `dist/` directories, and how build artifacts are managed.

---

## Key Implementation Details

### Dependency Injection Pattern
The `main()` function uses a dependency injection pattern via the `MainDeps` type [src/index.ts:20-36]() to facilitate unit testing. This allows tests to provide mock implementations for I/O bound functions like `readStdin` or `getGitStatus`. [tests/index.test.js:189-198]()

### Context Fallback Mechanism
If Claude Code does not provide context window data via stdin, the system attempts to reconstruct it using transcript metadata via `applyContextWindowFallback`. [src/index.ts:76-79]()

### Git Integration
Git status is conditionally fetched based on configuration. It includes branch name, dirty state, and ahead/behind counts. [src/render/lines/project.ts:90-116]()

### External Usage Snapshots
The system can read usage data from an external file if not provided via stdin, allowing for shared usage tracking across multiple sessions. [src/index.ts:93-95]()

### Autocompact Buffer Calculation
The `getBufferedPercent` function [tests/core.test.js:66-81]() calculates a buffered context percentage, which includes an `AUTOCOMPACT_BUFFER_PERCENT` [src/constants.ts:10]() to anticipate Claude Code's autocompaction behavior. This buffer scales with raw usage, applying no buffer at very low usage and a full buffer at high usage. [tests/core.test.js:98-115](), [tests/core.test.js:129-140]()

### Prompt Cache TTL Detection
The `detectPromptCacheTtlSeconds` function [src/transcript.ts:177-193]() reads per-tier cache-write counters from transcript entries to determine the actual prompt cache TTL used (e.g., `PROMPT_CACHE_TTL_5M_SECONDS` or `PROMPT_CACHE_TTL_1H_SECONDS`). [src/constants.ts:17-18]() This ensures the cache clock reflects the shortest tier, which is the first part of the prefix to lapse.

Sources: [src/index.ts:20-36](), [src/index.ts:76-79](), [src/render/lines/project.ts:90-116](), [src/types.ts:79-89](), [tests/core.test.js:66-81](), [src/constants.ts:10](), [tests/core.test.js:98-115](), [tests/core.test.js:129-140](), [src/transcript.ts:177-193](), [src/constants.ts:17-18]()

---

