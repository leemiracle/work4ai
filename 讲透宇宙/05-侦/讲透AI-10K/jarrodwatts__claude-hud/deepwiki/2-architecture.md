<!-- source: DeepWiki mcp.deepwiki.com · repo jarrodwatts/claude-hud · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.README.md](CLAUDE.README.md)
- [CLAUDE.md](CLAUDE.md)
- [commands/setup.md](commands/setup.md)
- [src/index.ts](src/index.ts)
- [tests/index.test.js](tests/index.test.js)
- [tests/setup-command.test.js](tests/setup-command.test.js)

</details>



## Purpose and Scope

This document describes the high-level system architecture of `claude-hud`, explaining how the plugin integrates with Claude Code and how data flows through the system. It focuses on the overall structural design, major components, and integration patterns.

For detailed information about specific subsystems:
- Plugin invocation and lifecycle mechanics: see [Plugin Lifecycle](#2.1)
- Detailed data flow and transformation logic: see [Data Flow Pipeline](#2.2)
- The central data aggregation structure: see [RenderContext](#2.3)
- Input data sources and parsers: see [Data Sources](#3)
- Output rendering system: see [Rendering System](#4)

**Sources:** [CLAUDE.README.md:109-122](), [CLAUDE.md:19-33]()

---

## System Overview

`claude-hud` operates as a **statusline plugin** within the Claude Code environment. Claude Code invokes the plugin approximately every 300 milliseconds, providing input via `stdin` and displaying the plugin's `stdout` output in the terminal's statusline area.

### High-Level System Integration
```mermaid
graph TB
    CC["Claude Code Host Environment"]
    Plugin["claude-hud Process<br/>node dist/index.js"]
    Terminal["Terminal Statusline Display"]
    
    FS_Transcript["File System<br/>transcript.jsonl"]
    FS_Config["File System<br/>~/.claude/settings.json<br/>{cwd}/CLAUDE.md"]
    
    CC -->|"Spawns ~300ms<br/>Pipes JSON to stdin"| Plugin
    Plugin -->|"Reads"| FS_Transcript
    Plugin -->|"Scans"| FS_Config
    Plugin -->|"Writes to stdout"| CC
    CC -->|"Displays"| Terminal
    
    CC -.->|"Writes events"| FS_Transcript
```

**Integration Pattern**: The plugin follows a **stateless request-response model**. Each invocation is independent, with no state carried between executions. All required data is re-read from external sources on every invocation.

**Sources:** [CLAUDE.README.md:109-122](), [CLAUDE.md:28-32]()

---

## Three-Phase Architecture

The plugin's execution follows a strict three-phase pipeline on every invocation managed by the `main` function in [src/index.ts:81-262]().

### Phase 1: Data Acquisition

Three independent data sources are read to populate the system state:

| Data Source | Purpose | Functions | File Location |
|------------|---------|-----------|---------------|
| **stdin JSON** | Model info, context usage, rate limits | `readStdin()` | [src/stdin.ts]() |
| **Transcript JSONL** | Tool usage, agent activity, todo items | `parseTranscript()` | [src/transcript.ts]() |
| **Config Files** | CLAUDE.md, rules, MCPs, hooks counts | `countConfigs()` | [src/config-reader.ts]() |

```mermaid
graph LR
    subgraph "Phase 1: Data Acquisition"
        Stdin["stdin JSON<br/>(Claude Code Pipe)"]
        Transcript["transcript.jsonl<br/>(JSONL File)"]
        Configs["Config Files<br/>(Project & User)"]
        
        Parser1["readStdin()<br/>src/stdin.ts"]
        Parser2["parseTranscript()<br/>src/transcript.ts"]
        Parser3["countConfigs()<br/>src/config-reader.ts"]
        
        Stdin --> Parser1
        Transcript --> Parser2
        Configs --> Parser3
        
        Parser1 --> Output1["StdinData"]
        Parser2 --> Output2["TranscriptData"]
        Parser3 --> Output3["ConfigCounts"]
    end
```

**Sources:** [src/index.ts:111-136](), [CLAUDE.md:34-59](), [CLAUDE.README.md:124-150]()

### Phase 2: Processing

All acquired data is aggregated into a single unified `RenderContext` data structure. This phase also handles supplemental data like Git status, memory usage, and effort level resolution.

```mermaid
graph TB
    StdinData["StdinData<br/>model, context_window,<br/>rate_limits, cwd"]
    TranscriptData["TranscriptData<br/>tools[], agents[],<br/>todos[], sessionStart"]
    
    Aggregator["main()<br/>src/index.ts:111-259"]
    
    Effort["resolveEffortLevel()<br/>src/effort.ts"]
    Mem["getMemoryUsage()<br/>src/memory.ts"]
    
    RC["RenderContext<br/>src/types.ts:122-139"]
    
    StdinData --> Aggregator
    TranscriptData --> Aggregator
    Effort --> Aggregator
    Mem --> Aggregator
    Aggregator --> RC
```

The `RenderContext` interface serves as the single source of truth for all rendering operations.

**Sources:** [src/index.ts:111-259](), [src/types.ts:16-17](), [src/index.ts:12](), [src/index.ts:10]()

### Phase 3: Rendering

The rendering coordinator conditionally generates output lines based on the configuration and data availability.

```mermaid
graph TB
    RC["RenderContext"]
    Coordinator["render()<br/>src/render/index.ts"]
    
    L1["Session Line<br/>session-line.ts"]
    L2["Tools Line<br/>tools-line.ts"]
    L3["Agents Line<br/>agents-line.ts"]
    L4["Todos Line<br/>todos-line.ts"]
    
    RC --> Coordinator
    Coordinator -->|"Always"| L1
    Coordinator -->|"If showTools"| L2
    Coordinator -->|"If showAgents"| L3
    Coordinator -->|"If showTodos"| L4
    
    L1 --> Output["stdout<br/>Multi-line ANSI Output"]
    L2 --> Output
    L3 --> Output
    L4 --> Output
```

**Conditional Rendering Logic**: Only the session info line is typically always rendered. Additional lines appear based on user configuration and the presence of active tools, agents, or todos.

**Sources:** [src/index.ts:41](), [CLAUDE.md:111-122]()

---

## Component Architecture

The codebase is organized into distinct functional modules:

```mermaid
graph TB
    subgraph "Entry Point"
        Index["src/index.ts<br/>main()"]
    end
    
    subgraph "Data Acquisition"
        Stdin["src/stdin.ts<br/>readStdin()"]
        Transcript["src/transcript.ts<br/>parseTranscript()"]
        ConfigReader["src/config-reader.ts<br/>countConfigs()"]
        Git["src/git.ts<br/>getGitStatus()"]
    end
    
    subgraph "Data Model"
        Types["src/types.ts<br/>RenderContext<br/>StdinData<br/>TranscriptData"]
    end
    
    subgraph "Rendering"
        RenderIndex["src/render/index.ts<br/>render()"]
        Lines["src/render/lines/*.ts<br/>Line-specific logic"]
        Colors["src/render/colors.ts<br/>ANSI helpers"]
    end
    
    Index --> Stdin
    Index --> Transcript
    Index --> ConfigReader
    Index --> RenderIndex
    
    Stdin --> Types
    Transcript --> Types
    RenderIndex --> Lines
    Lines --> Colors
```

### Module Responsibilities

| Module | Responsibilities |
|--------|------------------|
| **src/index.ts** | Entry point, orchestrates data flow, handles dependency injection [src/index.ts:81-109]() |
| **src/stdin.ts** | Parses JSON from Claude Code `stdin`, extracts model and context [src/index.ts:1]() |
| **src/transcript.ts** | Parses JSONL transcript file, tracks tool lifecycle and agent status [src/index.ts:2]() |
| **src/config-reader.ts** | Discovers and counts CLAUDE.md, rules, MCP servers, and hooks [src/index.ts:4]() |
| **src/types.ts** | Central repository for TypeScript interfaces and data shapes [src/index.ts:16-18]() |
| **src/render/index.ts** | Main render coordinator; manages multi-line output assembly [src/index.ts:3]() |

**Sources:** [src/index.ts:1-15]()

---

## Integration Patterns

### Invocation Model

Claude Code spawns `claude-hud` as a child process. The command configured in `settings.json` (usually via `/claude-hud:setup`) points to the plugin entry point.

```mermaid
sequenceDiagram
    participant CC as Claude Code
    participant HUD as claude-hud (Node/Bun)
    
    Note over CC: Every ~300ms
    CC->>HUD: Spawn Process
    CC->>HUD: Pipe StdinData (JSON)
    HUD->>HUD: main() Execution
    HUD->>HUD: Render output lines
    HUD->>CC: Write Stdout (ANSI)
    HUD-->>CC: Process Exit
```

**Sources:** [CLAUDE.README.md:109-122](), [commands/setup.md:151-161]()

### Data Exchange Protocol

**Input (stdin)**: A JSON object containing `model`, `context_window`, `rate_limits`, and `transcript_path` [src/types.ts:4-46]().

**Output (stdout)**: Plain text with ANSI escape codes. Each line is separated by a newline character. Claude Code captures this output and renders it as the statusline.

**Sources:** [src/index.ts:41](), [src/types.ts:122-139]()

---

## Architectural Characteristics

### Stateless Operation
The plugin maintains **no state** between invocations. Each execution reads all data fresh from the environment. This ensures that the HUD is always in sync with the current file system and Claude Code state without needing complex cache invalidation.

**Sources:** [CLAUDE.README.md:110-113](), [CLAUDE.md:28-32]()

### Performance Considerations
Because the plugin runs every ~300ms, performance is critical. 
- **Transcript Parsing**: The plugin uses a line-by-line JSONL parser to avoid loading large transcript files into memory [src/index.ts:127]().
- **Config Caching**: Configuration counts are gathered efficiently from the `cwd` and parent directories [src/index.ts:134-135]().
- **Runtime Choice**: On macOS/Linux, `bun` is preferred over `node` for faster startup times [commands/setup.md:120-123]().

**Sources:** [commands/setup.md:119-127](), [src/index.ts:127](), [src/index.ts:134-135]()

### Error Handling
The system is designed to be resilient. If `stdin` is unavailable (e.g., during setup verification), the plugin displays an initialization message rather than crashing [src/index.ts:114-124](). Errors in individual data sources (like a missing transcript file) are caught locally to allow the rest of the HUD to render [tests/index.test.js:128-139]().

**Sources:** [src/index.ts:114-124](), [tests/index.test.js:128-139]()

---

