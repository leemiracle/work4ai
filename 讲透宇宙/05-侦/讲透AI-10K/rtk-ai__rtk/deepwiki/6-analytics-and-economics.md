<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 6 Analytics and Economics · fetched 2026-11-19 -->

# Analytics and Economics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/TRACKING.md](docs/usage/TRACKING.md)
- [src/analytics/cc_economics.rs](src/analytics/cc_economics.rs)
- [src/analytics/ccusage.rs](src/analytics/ccusage.rs)
- [src/analytics/gain.rs](src/analytics/gain.rs)
- [src/analytics/session_cmd.rs](src/analytics/session_cmd.rs)
- [src/core/display_helpers.rs](src/core/display_helpers.rs)
- [src/hooks/hook_check.rs](src/hooks/hook_check.rs)
- [tests/cc_economics_weekly_test.rs](tests/cc_economics_weekly_test.rs)
- [tests/fixtures/ccusage_weekly_focused_v20_snapshot.json](tests/fixtures/ccusage_weekly_focused_v20_snapshot.json)
- [tests/fixtures/ccusage_weekly_provenance.md](tests/fixtures/ccusage_weekly_provenance.md)
- [tests/fixtures/ccusage_weekly_root_v20_synthetic.json](tests/fixtures/ccusage_weekly_root_v20_synthetic.json)
- [tests/hook_detection_multi_agent_test.rs](tests/hook_detection_multi_agent_test.rs)

</details>



This document covers RTK's analytics and economics systems, which track command execution metrics and calculate token savings and cost impact. The tracking system automatically records every RTK command execution in a SQLite database, while analytics commands (`rtk gain`, `rtk discover`, `rtk learn`, `rtk session`) provide reporting capabilities across multiple granularities and export formats.

For information about how commands are executed and filtered, see [Core Concepts](#3). For LLM integration hooks that trigger these analytics, see [LLM Agent Integration](#7).

---

## Purpose and Scope

RTK's analytics infrastructure serves six primary functions:

1.  **Automatic Tracking**: Record input/output token counts, execution time, and project context for every command via `src/core/tracking.rs`.
2.  **Savings Reporting**: Aggregate and visualize token reduction metrics via `rtk gain` in `src/analytics/gain.rs`.
3.  **Economics Analysis**: Combine RTK savings with Claude API spending data via `src/analytics/cc_economics.rs`.
4.  **Optimization Discovery**: Identify potential token savings by analyzing Claude Code session history via `rtk discover` in `src/discover/`.
5.  **Session Adoption**: Calculate RTK coverage rates for specific Claude Code sessions via `rtk session` in `src/analytics/session_cmd.rs`.
6.  **Tracking Validation**: Audit and validate tracking data via `rtk learn` in `src/learn/`.

All tracking occurs transparently without user intervention. The system uses a 90-day retention window [src/core/tracking.rs:57]() and supports project-scoped queries, multiple export formats (text/JSON/CSV), and graceful degradation.

Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs), [`src/analytics/gain.rs`](../../src/analytics/gain.rs)

---

## Database Schema and Storage

### SQLite Database Location

The tracking database is stored at platform-specific locations managed by the `Tracker` struct [src/core/tracking.rs:69-71]().

| OS | Default Path |
| :--- | :--- |
| **Linux** | `~/.local/share/rtk/history.db` |
| **macOS** | `~/Library/Application Support/rtk/history.db` |
| **Windows** | `%LOCALAPPDATA%\rtk\history.db` |

Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs), [`docs/usage/TRACKING.md`](../../docs/usage/TRACKING.md)

### Commands Table Schema

The `commands` table in `history.db` stores individual execution records. The system uses `GLOB` patterns for project-scoped filtering to avoid path character collisions.

```mermaid
erDiagram
    "commands_table" {
        TEXT timestamp "UTC execution time"
        TEXT rtk_cmd "The rtk command executed"
        INTEGER saved_tokens "input - output"
        REAL savings_pct "percentage reduction"
        INTEGER input_tokens "estimated original"
        INTEGER output_tokens "actual filtered"
        INTEGER exec_time_ms "duration"
        TEXT project_path "canonical cwd"
    }
    
    "Tracker[src/core/tracking.rs]" --o{ "commands_table" : "manages"
```
Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs)

For details on the SQLite schema, indexing strategy, and migration system, see [Token Tracking Database](#6.1).

---

## Token Estimation and Tracking Lifecycle

### TimedExecution Wrapper

Every RTK command uses the `TimedExecution` wrapper in `src/core/tracking.rs` to automatically record metrics. This is integrated into the command lifecycle to ensure consistent measurement.

```mermaid
sequenceDiagram
    participant Cmd as "src/cmds/rust/cargo_cmd.rs"
    participant Timer as "TimedExecution::start()"
    participant Tracker as "Tracker::record()"
    participant DB as "SQLite (history.db)"
    
    Cmd->>Timer: start()
    Note over Cmd: execute_command()
    Note over Cmd: filter_cargo_output()
    
    Cmd->>Timer: timer.track(raw, filtered)
    Timer->>Tracker: record(original, rtk, in_tok, out_tok, ms)
    Tracker->>DB: INSERT INTO commands
    DB->>DB: auto_cleanup(90 days)
```
Sources: [`src/core/tracking.rs`](../../src/core/tracking.rs)

**Token Estimation Algorithm:**
RTK uses a character-based heuristic for token estimation: `tokens = bytes / 4`. This is applied to both input and filtered output strings during the `track` call. RTK does not ship a full tokenizer to maintain a <10ms startup target.

---

## Gain Command: Token Savings Reporting

The `rtk gain` command in `src/analytics/gain.rs` provides multi-format reporting of token savings statistics. It calculates a "Token Savings" KPI by comparing the raw command output size against the filtered RTK output.

For a detailed explanation of `rtk gain` output formats, flags, and analysis, see [Gain and Session Commands](#6.2).

Sources: [`src/analytics/gain.rs`](../../src/analytics/gain.rs), [`src/core/display_helpers.rs`](../../src/core/display_helpers.rs)

---

## Discover and Session: Optimization Analysis

The `rtk discover` command scans Claude Code session history to identify commands that *could have been* routed through RTK but were not. Complementing this, `rtk session` in `src/analytics/session_cmd.rs` provides a high-level overview of RTK adoption per session.

### Discovery and Adoption Logic
It uses `ClaudeProvider` to scan `~/.claude/*.jsonl` files [src/analytics/session_cmd.rs:60-63](), extracting commands and classifying them using `classify_command` to determine if they are `Supported` by RTK [src/analytics/session_cmd.rs:35-51]().

```mermaid
graph LR
    "ClaudeProvider[src/discover/provider.rs]" -- "discover_sessions()" --> "JSONL_Files"
    "JSONL_Files" -- "extract_commands()" --> "ExtractedCommand[src/discover/provider.rs]"
    "ExtractedCommand" -- "classify_command(cmd_str)" --> "Classification[src/discover/registry.rs]"
    "Classification" -- "is_supported()" --> "Optimization_Opportunity"
    "Optimization_Opportunity" -- "rtk session" --> "Adoption_Percentage"
```
Sources: [`src/analytics/session_cmd.rs`](../../src/analytics/session_cmd.rs), [`src/discover/provider.rs`](../../src/discover/provider.rs)

For a detailed explanation of `rtk discover` and its integration with Claude Code session history, see [Discover Command](#6.3).

---

## Economics Analysis

RTK provides economic analysis of token savings, particularly for Claude Code usage. The `src/analytics/cc_economics.rs` module translates estimated token savings into potential monetary value using weighted cost-per-token models based on API pricing ratios, integrated with `ccusage.rs`.

For a detailed explanation of the economics analysis, see [Economics Analysis](#6.5).

Sources: [`src/analytics/cc_economics.rs`](../../src/analytics/cc_economics.rs), [`src/analytics/ccusage.rs`](../../src/analytics/ccusage.rs)

---

## Telemetry System

RTK includes an optional anonymous telemetry system to help understand usage patterns and improve filters.

-   **Opt-in**: Requires explicit consent via configuration.
-   **Anonymity**: Uses device hashing mechanisms.
-   **Interval**: 23-hour ping interval managed by a marker file [src/hooks/hook_check.rs:7]().
-   **Fire-and-forget**: Pings run asynchronously to ensure zero impact on CLI latency.

For a detailed explanation of the anonymous telemetry system, its privacy safeguards, and how to opt-out, see [Telemetry System](#6.6).

Sources: [`src/hooks/hook_check.rs`](../../src/hooks/hook_check.rs)

---

## Child Pages
For deeper technical details, refer to the following sub-pages:
- [Token Tracking Database](#6.1) — Detail SQLite schema (`commands`, `parse_failures`, `hook_decisions`, `attribution`), migrations, project scoping, and retention in `src/core/tracking.rs`.
- [Gain and Session Commands](#6.2) — Explain 'rtk gain' output formats, `--daily/--weekly/--monthly`, `--project` filtering, graphs, the TUI, and `session_cmd` reporting.
- [Discover Command](#6.3) — Document 'rtk discover' for finding optimization gaps by scanning agent session history via `src/discover/` (`mod.rs`, `report.rs`, `provider.rs`).
- [Learn and Audit](#6.4) — Explain `src/learn/` for audit and tracking validation, plus the audit guide.
- [Economics Analysis](#6.5) — Detail `src/analytics/cc_economics.rs` and `ccusage.rs` integration for cost/savings analysis.
- [Telemetry System](#6.6) — Explain consent-gated anonymous telemetry: `maybe_ping`, device hash, 23h interval, GDPR handling, and 'rtk telemetry' subcommands.

---

