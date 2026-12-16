<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 1 CodeBurn Overview · fetched 2026-11-19 -->

# CodeBurn Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [app/build/icon.png](app/build/icon.png)
- [app/renderer/assets/flame.png](app/renderer/assets/flame.png)
- [app/renderer/components/FlameMark.tsx](app/renderer/components/FlameMark.tsx)
- [app/scripts/stage-cli.mjs](app/scripts/stage-cli.mjs)
- [assets/dashboard.jpg](assets/dashboard.jpg)
- [assets/logo.ico](assets/logo.ico)
- [assets/logo.png](assets/logo.png)
- [assets/menubar-logo.png](assets/menubar-logo.png)
- [dash/public/codeburn-logo.png](dash/public/codeburn-logo.png)
- [docs/architecture.md](docs/architecture.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/parse-worker.ts](src/parse-worker.ts)
- [src/parse-workers.ts](src/parse-workers.ts)
- [tests/parse-workers.test.ts](tests/parse-workers.test.ts)
- [tsup.config.ts](tsup.config.ts)

</details>



### Purpose and Scope
CodeBurn is a local-first AI coding-assistant cost and usage tracker designed to surface token expenditure and financial cost across 41 AI coding tools and agents (`Claude Code`, `Cursor`, `Codex`, `Gemini`, `Grok`, `OpenCode`, and others) [README.md:73-77](). It operates entirely locally by discovering, parsing, and aggregating session logs already written to disk, requiring no API proxy keys or external SaaS wrappers [README.md:79-80]().

As a parent documentation page, this overview introduces CodeBurn's supported surfaces, core subsystems, and high-level architecture. For detailed installation and first-run instructions, see [Getting Started](#1.1). For domain vocabulary, see [Key Concepts and Terminology](#1.2). For directory maps and build tooling, see [Repository Layout and Build Tooling](#1.3).

Sources: `README.md:73-80`

### Supported Surfaces and Multi-Client Architecture
CodeBurn provides multiple interaction surfaces that interface with a single core engine (the `codeburn` CLI). Ambient GUI clients shell out to or communicate with the CLI via JSON contracts or IPC bridges [docs/architecture.md:5-28]().

| Surface | Architecture / Technology | Entry Point / Communication |
| :--- | :--- | :--- |
| **CLI (`src/cli.ts`)** | Node.js (TypeScript) + Commander.js | `npx codeburn` / `dist/cli.js` [package.json:6-9](), [docs/architecture.md:31-32]() |
| **Terminal TUI (`report`)** | Ink + React 19 | `npx codeburn report` (Default command) [docs/architecture.md:35]() |
| **Web Dashboard** | Vite + React SPA (`dash/`) + `src/web-dashboard.ts` | `npx codeburn web` |
| **Electron Desktop App** | Electron + React renderer + CLI bridge | `app/` (Electron main/renderer) [docs/architecture.md:7-13]() |
| **macOS Menubar App** | Swift / SwiftUI + CLI bridge | `mac/` shell out to `codeburn status --format menubar-json` [docs/architecture.md:10-28]() |
| **Windows Tray App** | Rust Tauri backend + React frontend | `windows/` Tauri runtime [docs/architecture.md:13]() |
| **GNOME Extension** | JavaScript (GSettings + Gio) | `gnome/` panel indicator [docs/architecture.md:15]() |

Sources: `package.json:6-9`, `docs/architecture.md:5-28`

### System Architecture: Natural Language Space to Code Entity Space
The end-to-end pipeline bridges raw provider logs on disk ("Natural Language Space") to structured analytical models and reporting surfaces ("Code Entity Space") [docs/architecture.md:21-25]().

**Data Ingestion and Pipeline Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Local Disk Artifacts]"
        A1["~/.claude/projects/*.jsonl"]
        A2["state.vscdb (Cursor SQLite)"]
        A3["~/.config/codex/rollouts/*.jsonl"]
    end

    subgraph "CodeEntitySpace[Parser & Aggregator Registry]"
        B1["src/providers/registry.ts: discoverAllSessions()"]
        B2["src/parser.ts: parseAllSessions()"]
        B3["src/parse-workers.ts: ParseWorkerPool"]
        B4["src/providers/types.ts: ParsedProviderCall"]
        B5["src/models.ts: calculateCost()"]
    end

    subgraph "PresentationSurfaces[Clients & Reports]"
        C1["src/cli.ts: InteractiveDashboard (TUI)"]
        C2["src/serve.ts: MenubarPayload JSON"]
        C3["app/ (Electron Renderer & CapacityDock)"]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    B1 -->|"seenKeys Set"| B2
    B2 -->|"worker threads"| B3
    B2 -->|"yields"| B4
    B4 -->|"price engine"| B5
    
    B5 --> C1
    B5 --> C2
    B5 --> C3
```
Sources: `docs/architecture.md:50-70`, `src/parse-workers.ts:9-13`

### Subsystem Relationships and Core Modules
CodeBurn is organized into modular subsystems handling ingestion, parsing, cost calculation, caching, optimization, and synchronization:

| Subsystem Module | Primary Responsibility | Key Files / Code Entities |
| :--- | :--- | :--- |
| **Provider Registry** | Discovering and dispatching parser adapters for 41+ tools. | `src/providers/registry.ts`, `src/providers/types.ts` |
| **Parser & Worker Pool** | Parsing JSONL/SQLite streams with optional multi-threading. | `src/parser.ts`, `src/parse-workers.ts` |
| **Pricing Engine** | Calculating USD cost using LiteLLM snapshots and overrides. | `src/models.ts`, `calculateCost` |
| **Sharded Session Cache** | Persisting parsed metadata per UTC month with atomic locking. | `src/session-cache.ts`, `envelope.json` |
| **Daily Aggregator** | Bucketing project metrics into durable daily summaries. | `src/day-aggregator.ts`, `src/daily-cache.ts` |
| **Optimization Engine** | Scanning session history for waste patterns and context bloat. | `src/optimize.ts`, `src/act/`, `WasteFinding` |

**Logical Flow and Caching Integration**
```mermaid
graph LR
    subgraph "Parsing & Dedup"
        D1["parseAllSessions()"]
        D2["groupIntoTurns()"]
    end

    subgraph "Storage & Caching"
        S1["src/session-cache.ts (Shards)"]
        S2["src/daily-cache.ts (Day Aggregates)"]
    end

    subgraph "Output Formatting"
        O1["src/status.ts (menubar-json)"]
        O2["src/serve.ts (Progressive Hydration)"]
    end

    D1 --> D2
    D2 --> S1
    S1 --> S2
    S2 --> O1
    S2 --> O2
```
Sources: `docs/architecture.md:58-70`, `docs/architecture.md:133-140`

### Navigation to Child Pages
For comprehensive deep dives into each subsystem, consult the child pages:
*   **[Getting Started](#1.1)** — Installation (`npx codeburn`, Node >=22.13.0), configuration paths, first run, and CLI quick tour.
*   **[Key Concepts and Terminology](#1.2)** — Domain vocabulary including `Provider`, `Session`, `Turn`, `ParsedProviderCall`, `TaskCategory`, `one-shot rate`, `retry tax`, `cache hit rate`, `Capacity Dock`, and `Glance`.
*   **[Repository Layout and Build Tooling](#1.3)** — Top-level directory layout (`src/`, `app/`, `mac/`, `windows/`, `dash/`, `gnome/`, `tests/`), `tsup` build processes, staging scripts, and performance test harnesses.

Sources: `package.json:48-50`, `README.md:73-80`, `docs/architecture.md:5-28`

---

