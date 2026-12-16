<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/act/optimize-apply.ts](src/act/optimize-apply.ts)
- [src/act/plans.ts](src/act/plans.ts)
- [src/act/report.ts](src/act/report.ts)
- [src/act/types.ts](src/act/types.ts)
- [src/main.ts](src/main.ts)
- [src/optimize.ts](src/optimize.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/act-report.test.ts](tests/act-report.test.ts)
- [tests/mcp-coverage.test.ts](tests/mcp-coverage.test.ts)
- [tests/optimize-apply.test.ts](tests/optimize-apply.test.ts)
- [tests/optimize-fs.test.ts](tests/optimize-fs.test.ts)
- [tests/optimize.test.ts](tests/optimize.test.ts)
- [tests/parser-compact-entry.test.ts](tests/parser-compact-entry.test.ts)
- [tests/parser-large-json-scanner.test.ts](tests/parser-large-json-scanner.test.ts)
- [tests/parser-large-session.test.ts](tests/parser-large-session.test.ts)
- [windows/src-tauri/src/dock.rs](windows/src-tauri/src/dock.rs)
- [windows/src-tauri/src/lib.rs](windows/src-tauri/src/lib.rs)
- [windows/src/Dock.tsx](windows/src/Dock.tsx)
- [windows/src/dock.css](windows/src/dock.css)
- [windows/src/dockGeometry.ts](windows/src/dockGeometry.ts)
- [windows/src/lib/dockPrefs.ts](windows/src/lib/dockPrefs.ts)
- [windows/src/lib/glance.ts](windows/src/lib/glance.ts)
- [windows/src/lib/quota.ts](windows/src/lib/quota.ts)
- [windows/src/settings/GeneralPane.tsx](windows/src/settings/GeneralPane.tsx)
- [windows/src/settings/ProviderPane.tsx](windows/src/settings/ProviderPane.tsx)

</details>



## Purpose and Scope
This glossary defines the technical domain language, codebase-specific terms, abbreviations, and architectural concepts used within CodeBurn. It serves as an authoritative reference for engineers mapping high-level concepts and user-facing features to their underlying implementations across the TypeScript CLI/core engine and the Swift/Rust/React desktop surfaces.

---

## Core Domain Concepts and Metrics

### Provider
A plugin-based abstraction representing an AI coding tool or service that stores session data locally on disk.
*   **Implementation**: Implements the `Provider` interface defined in [src/providers/types.ts:1-14]().
*   **Responsibilities**: Discovers session files (`discoverSessions`), parses raw logs into a unified format, and exposes display metadata.
*   **Sources**: [src/providers/index.ts:1-12](), [src/providers/types.ts:1-14]()

### Session & Work Unit
A **Session** represents a single continuous interaction or chat log between a user and an AI coding agent. A **Work Unit** represents a logically grouped sub-segment or attributed task lineage within sessions.
*   **Implementation**: Parsed into `SessionSource` objects [src/providers/types.ts:1-10]() and aggregated via [src/parser.ts:20-25]().
*   **Sources**: [src/parser.ts:20-47](), [src/providers/types.ts:1-10]()

### Turn
The smallest unit of interaction within a session, consisting of a user message and the subsequent assistant response (including tool calls).
*   **Classification**: Passed through `classifyTurn` to assign a `TaskCategory` [src/classifier.ts:1-20]().
*   **Sources**: [src/classifier.ts:1-30](), [src/types.ts:50-65]()

### TaskCategory
A descriptive label assigned to a `Turn` to categorize the nature of the developer activity (e.g., `coding`, `debugging`, `refactoring`, `testing`, `exploration`).
*   **Sources**: [src/classifier.ts:60-95](), [src/types.ts:1-25]()

### One-Shot Rate
The percentage of coding turns or tasks completed successfully on the first attempt without triggering retry loops or error corrections.
*   **Sources**: [src/model-efficiency.ts:1-25](), [CHANGELOG.md:3-8]()

### Retry Tax
The overhead cost and token expenditure incurred by failed tool executions, compilation errors, or test failures requiring corrective follow-up turns.
*   **Sources**: [src/classifier.ts:120-145](), [src/model-efficiency.ts:10-30]()

### Carried Cost & Durable Overview
Financial and token totals that persist across days via durable historical rollups rather than volatile raw log window scans.
*   **Implementation**: Managed by `day-aggregator.ts` and `usage-aggregator.ts`.
*   **Sources**: [src/day-aggregator.ts:1-20](), [src/usage-aggregator.ts:1-30]()

---

## Storage and Caching Architecture

### Shard & Sharded Session Cache
The caching architecture partitions parsed session transcripts into monthly shards to ensure fast incremental parsing.
*   **Implementation**: Shards by UTC month under the cache directory (`session-cache.ts`).
*   **Sources**: [src/session-cache.ts:150-160](), [src/parser.ts:30-45]()

### Envelope (`envelope.json`)
The metadata wrapper stored alongside sharded session files containing schema versions, environment fingerprints, and validation seals.
*   **Sources**: [src/session-cache.ts:1-40](), [src/parser.ts:25-35]()

### Fingerprint (`FileFingerprint`)
A lightweight structural record (device ID, inode, modification time, file size) used to determine whether a raw session log file requires re-parsing or can be served from cache.
*   **Sources**: [src/session-cache.ts:96-102](), [src/parser.ts:30-40]()

---

## Optimization and Analysis Engine

### WasteFinding
An analytical finding generated by the `optimize` engine representing a specific pattern of token or dollar waste (e.g., junk reads, bloated prompt attachments, unused MCP tools).
*   **Implementation**: Evaluated by detector functions and structured with remediation actions (`ActionPlan`).
*   **Sources**: [src/optimize.ts:1-25](), [src/act/types.ts:1-15]()

### Proxy Path
A configured URL mapping or transformation rule applied to intercept or reroute API calls or model endpoints during local execution.
*   **Sources**: [src/models.ts:1-10](), [src/main.ts:1-15]()

---

## Desktop Surfaces and OS Integration

### Capacity Dock
A slim, always-on-top quota and session rail docked to a desktop screen edge, built natively for macOS (SwiftUI) and Windows (Tauri/Rust).
*   **Implementation**: Managed by `dock.rs` on Windows and `CapacityDockController` on macOS.
*   **Sources**: [windows/src-tauri/src/dock.rs:1-35](), [windows/src/Dock.tsx:1-30]()

### Glance
A real-time lightweight status payload and hover card providing active session summaries, daily spend, and provider quota windows.
*   **Sources**: [windows/src-tauri/src/glance.rs:1-20](), [windows/src/lib/glance.ts:1-30]()

### MenubarPayload & MenubarScope
The structured data payload transmitted from the CLI engine (`codeburn status --format menubar-json`) to the menubar or tray applications, encapsulating usage stats, active sessions, and telemetry summaries.
*   **Sources**: [src/main.ts:55-65](), [src/usage-aggregator.ts:1-25]()

### Launcher Home
The designated configuration or state directory for a specific AI coding tool (e.g., `CLAUDE_HOME`, `GROK_HOME`, `.codex`), discovered dynamically during session polling.
*   **Sources**: [src/providers/claude.ts:1-20](), [src/providers/codex.ts:1-25]()

### SecondLaunch
A single-instance application control mechanism in the Windows Tauri backend that routes secondary CLI invocations or double-clicks into control signals (e.g., showing the popover, reloading settings) for the running process.
*   **Sources**: [windows/src-tauri/src/lib.rs:80-105]()

### DPAPI & Keychain
Platform-native secure credential stores (Data Protection API on Windows, Keychain on macOS) used for sealing provider tokens.
*   **Sources**: [CHANGELOG.md:10-20](), [src/quota/security.ts:1-30]()

---

## System Architecture Diagrams

### Diagram 1: Session Ingestion to Cache Hydration Pipeline
This diagram bridges the Natural Language Space (raw user files on disk) to the Code Entity Space.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["ClaudeJSONLLogs"] --> B["~/.claude/projects/*.jsonl"]
        C["CursorStateDB"] --> D["state.vscdb"]
        E["CodexRollouts"] --> F["~/.codex/sessions/*.jsonl"]
    end

    subgraph "Code_Entity_Space"
        B --> G["discoverAllSessions()"]
        D --> G
        F --> G
        G --> H["parseAllSessions()"]
        H --> I["reconcileFile()"]
        I --> J["computeEnvFingerprint()"]
        J --> K["saveCache()"]
    end

    subgraph "Storage_Space"
        K --> L["ShardFiles"]
        K --> M["envelope.json"]
    end
```
**Sources**: [src/parser.ts:5-45](), [src/session-cache.ts:30-160](), [src/providers/index.ts:1-15]()

### Diagram 2: Waste Detection Pipeline
This diagram illustrates how raw tool calls are converted into structured findings.

```mermaid
graph LR
    subgraph "Input_Data"
        TC["ToolCall[]"]
        AM["ApiCallMeta[]"]
    end

    subgraph "Detector_Functions"
        D1["detectJunkReads()"]
        D2["detectDuplicateReads()"]
        D3["detectCacheBloat()"]
        D4["detectSessionOutliers()"]
    end

    TC --> D1
    TC --> D2
    AM --> D3
    TC --> D4

    D1 & D2 & D3 & D4 --> WF["WasteFinding[]"]
    WF --> AP["ActionPlan"]
```
**Sources**: [src/optimize.ts:1-140](), [src/act/types.ts:1-20]()

---

## Glossary Table of Abbreviations

| Abbreviation | Full Term | Context & Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | Protocol used for tool and server integration inventory [src/optimize.ts:56-65](). |
| **TUI** | Terminal User Interface | Ink-based React terminal dashboards [package.json:48-52](). |
| **TTL** | Time To Live | Expiry duration for network caches and locks [src/models.ts:20-30](). |
| **FX** | Foreign Exchange | Currency conversion service utilizing Frankfurter API [src/currency.ts:1-20](). |
| **CWD** | Current Working Directory | Path context used for project canonicalization [src/parser.ts:80-95](). |
| **JSONL** | JSON Lines | Primary record format for agent session logs [src/parser.ts:25-35](). |
| **DPAPI** | Data Protection API | Windows secure credential container subsystem [CHANGELOG.md:10-15](). |

**Sources**: [package.json:45-55](), [src/models.ts:20-30](), [src/parser.ts:25-95](), [src/currency.ts:1-20]()