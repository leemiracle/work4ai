<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 3 CLI Reference · fetched 2026-11-19 -->

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/dashboard.tsx](src/dashboard.tsx)
- [src/format.ts](src/format.ts)
- [src/main.ts](src/main.ts)
- [src/parser.ts](src/parser.ts)
- [src/providers/types.ts](src/providers/types.ts)
- [src/session-cache.ts](src/session-cache.ts)
- [src/types.ts](src/types.ts)
- [tests/cli-models-unpriced.test.ts](tests/cli-models-unpriced.test.ts)
- [tests/dashboard-resize.test.ts](tests/dashboard-resize.test.ts)
- [tests/dashboard.test.ts](tests/dashboard.test.ts)
- [tests/format-carried-cost-note.test.ts](tests/format-carried-cost-note.test.ts)

</details>



The `codeburn` CLI serves as the primary interface for analyzing AI token consumption, provider activity, and development workflow efficiency. Driven by `src/cli.ts` and routed via `src/main.ts`, the command-line interface provides real-time terminal user interfaces, reporting, exports, and optimization tools [src/cli.ts:1-24](), [src/main.ts:1-50]().

---

### Command Overview and Commander Routing

The CLI execution bootstrap validates Node.js requirements (requiring Node >= 22.13.0) and forces the production React environment before importing `src/main.ts` [src/cli.ts:1-24](). Routing is handled by `commander`, defining global options such as `--provider`, `--project`, `--from`, `--to`, and `--timezone` [src/main.ts:1-50]().

**Command Routing and Execution Flow**
```mermaid
graph TD
  subgraph "Natural_Language_Space"
    CLIInput["User CLI Invocation"]
  end

  subgraph "Code_Entity_Space"
    Entry["src/cli.ts"]
    Router["src/main.ts"]
    Parser["parseAllSessions()"]
  end

  subgraph "Output_Surfaces"
    TUI["InteractiveDashboard"]
    Report["aggregateModelTotals()"]
    Export["exportCsv() / exportJson()"]
  end

  CLIInput -->|"codeburn args"| Entry
  Entry -->|"imports"| Router
  Router -->|"default"| TUI
  Router -->|"report/status"| Report
  Router -->|"export"| Export
  TUI & Report & Export --> Parser
```
Sources: [src/cli.ts:1-24](), [src/main.ts:1-50](), [src/parser.ts:5]().

---

### Interactive Dashboard (TUI)

Running `codeburn` without arguments defaults to the full-screen Ink-based interactive dashboard implemented in `src/dashboard.tsx` [src/cli.ts:13](), [src/dashboard.tsx:4](). It features debounced terminal resize handling, layout breakpoints, multi-pane overviews, and live state navigation.

For details on the terminal rendering lifecycle, resize streams, and panels, see [Interactive Dashboard (TUI)](#3.1).

---

### Report, Status, and Export Commands

The report and status commands generate structured insights and quick summaries. Commands like `codeburn status` render today and monthly metrics, while export options serialize records into CSV or JSON formats.

For details on report structures, status snapshots, and file safety helpers, see [Report, Status, and Export Commands](#3.2).

---

### Optimization Engine (`codeburn optimize`)

The optimization engine scans parser outputs to detect token waste, unused MCP servers, context bloat, and inefficiencies across sessions using detection algorithms in `src/optimize.ts` [src/dashboard.tsx:16]().

For details on detection algorithms, health scoring, and the `src/act/` execution workflow, see [Optimization Engine (codeburn optimize)](#3.3).

---

### Model Comparison and Context Analysis

Model performance, context window breakdown, and token usage estimation are accessible via specialized views and commands, comparing metrics like one-shot rates and token overheads [src/dashboard.tsx:19, 22]().

For details on comparison statistics, context trees, and budgeting views, see [Model Comparison and Context Analysis](#3.4).

---

### Plans, Budgets, and Currency

Subscription management, budget evaluation against billing periods, and multi-currency conversion are managed via configuration files and FX fetching utilities [src/main.ts:48-63]().

For details on configuration handling, plan usage tracking, and Frankfurter FX integration, see [Plans, Budgets, and Currency](#3.5).

---

### Guard, Yield, and Spend Flow

Cost control features include spend caps via guard hooks, git-commit correlation via `yield.ts`, and Hermes session ledger tracking for behavioral weights [src/main.ts:37]().

For details on spend limits, commit attribution, and session ledgers, see [Guard, Yield, and Spend Flow](#3.6).

---

### MCP Server and Web Dashboard

CodeBurn supports operating as an Model Context Protocol (MCP) server for external tool exposure and serving a local Vite/React web dashboard (`src/web-dashboard.ts`) [src/main.ts:23]().

For details on MCP table redaction, the web dashboard API, and SPA components, see [MCP Server and Web Dashboard](#3.7).

---

### Data Ingestion Architecture

**Pipeline Data Transformation**
```mermaid
graph LR
  subgraph "Natural_Language_Space"
    Files["Provider JSONL / SQLite DBs"]
  end

  subgraph "Code_Entity_Space"
    Parser["parseAllSessions()"]
    Cache["session-cache.ts"]
    Aggregator["usage-aggregator.ts"]
  end

  subgraph "Presentation_Space"
    UI["renderDashboard() / main.ts"]
  end

  Files -->|"raw logs"| Parser
  Parser -->|"CachedFile / CachedTurn"| Cache
  Cache -->|"DurablePeriod"| Aggregator
  Aggregator -->|"ProjectSummary"| UI
```
Sources: [src/parser.ts:5](), [src/session-cache.ts:10](), [src/dashboard.tsx:12]().

---

