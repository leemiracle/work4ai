<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · extra page ooo status · fetched 2026-11-16 -->

# ooo status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agentos/release-readiness.md](docs/agentos/release-readiness.md)
- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/brownfield/SKILL.md](skills/brownfield/SKILL.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/auto/progress.py](src/ouroboros/auto/progress.py)
- [src/ouroboros/bigbang/brownfield.py](src/ouroboros/bigbang/brownfield.py)
- [src/ouroboros/cli/commands/status.py](src/ouroboros/cli/commands/status.py)
- [src/ouroboros/cli/commands/workflow_ir.py](src/ouroboros/cli/commands/workflow_ir.py)
- [src/ouroboros/mcp/tools/brownfield_handler.py](src/ouroboros/mcp/tools/brownfield_handler.py)
- [src/ouroboros/mcp/tools/query_handlers.py](src/ouroboros/mcp/tools/query_handlers.py)
- [src/ouroboros/persistence/brownfield.py](src/ouroboros/persistence/brownfield.py)
- [src/ouroboros/persistence/schema.py](src/ouroboros/persistence/schema.py)
- [tests/integration/auto/test_status_unified.py](tests/integration/auto/test_status_unified.py)
- [tests/unit/auto/test_cli_progress.py](tests/unit/auto/test_cli_progress.py)
- [tests/unit/auto/test_progress.py](tests/unit/auto/test_progress.py)
- [tests/unit/bigbang/test_brownfield.py](tests/unit/bigbang/test_brownfield.py)
- [tests/unit/cli/test_main.py](tests/unit/cli/test_main.py)
- [tests/unit/cli/test_mcp_startup_cleanup.py](tests/unit/cli/test_mcp_startup_cleanup.py)
- [tests/unit/cli/test_status.py](tests/unit/cli/test_status.py)
- [tests/unit/cli/test_status_run.py](tests/unit/cli/test_status_run.py)
- [tests/unit/mcp/tools/test_brownfield_handler.py](tests/unit/mcp/tools/test_brownfield_handler.py)
- [tests/unit/persistence/test_brownfield_store.py](tests/unit/persistence/test_brownfield_store.py)

</details>



**Purpose**: Guide to checking session status and drift measurements. This page documents the `ooo status` command, which provides real-time monitoring of execution sessions and quantifies how far an implementation has deviated from its original specification.

---

## Overview

The `ooo status` command serves three primary functions:

1.  **Session Status Tracking**: Queries the current state of an execution session, including its phase (e.g., `ralph_handoff`), progress (AC completion), and terminal status. [src/ouroboros/cli/commands/status.py:37-58](), [src/ouroboros/cli/commands/status.py:153-192]()
2.  **Drift Measurement**: Measures semantic and structural deviation from the original `seed` goal and ontology by projecting event history. [src/ouroboros/cli/commands/status.py:186-192]()
3.  **Brownfield Context**: Manages and queries registered repositories used as context for interviews and execution. [src/ouroboros/mcp/tools/brownfield_handler.py:72-84]()

In the Ouroboros architecture, status is a critical feedback mechanism used to determine if a loop has converged or if "the boulder" (the task) needs to keep rolling. [src/ouroboros/cli/commands/status.py:1-4](), [skills/ralph/SKILL.md:11-11]()

---

## Command Invocation

### CLI Structure
The `status` command group is registered in the main Typer application and includes several subcommands for inspecting different aspects of the system. [tests/unit/cli/test_main.py:68-72](), [src/ouroboros/cli/commands/status.py:30-34]()

*   `ooo status health`: Checks system configuration, database connectivity, and backend credentials. [src/ouroboros/cli/commands/status.py:220-224](), [tests/unit/cli/test_main.py:147-152]()
*   `ooo status run [RUN_ID]`: Builds a read-only projection of a specific execution run from the event store. [src/ouroboros/cli/commands/status.py:153-192]()
*   `ooo status auto [AUTO_SESSION_ID]`: Shows unified status for an automated pipeline session, including internal Ralph loop state. [src/ouroboros/cli/commands/status.py:113-134]()

**Sources**: [src/ouroboros/cli/commands/status.py:30-224](), [tests/unit/cli/test_main.py:68-158](), [skills/status/SKILL.md:1-20]()

---

## Session Status Architecture

### Status Query Flow

The status query flow relies on two distinct storage backends: the `EventStore` (SQL-based event sourcing for standard sessions) and the `AutoStore` (JSON-based persistence for `ooo auto` pipelines). [src/ouroboros/persistence/event_store.py:48-60](), [src/ouroboros/cli/commands/status.py:129-132](), [src/ouroboros/auto/state.py:18-18]()

Title: Status Projection and Data Flow
```mermaid
graph TB
    User["User 'ooo status run'"]
    
    subgraph "Code Entity Space"
        StatusCmd["ouroboros.cli.commands.status:run_projection"]
        ProjHandler["ouroboros.mcp.tools.projection_handlers:ProjectionQueryHandler"]
        EventStore["ouroboros.persistence.event_store:EventStore"]
        EventsTable["ouroboros.persistence.schema:events_table"]
    end

    User --> StatusCmd
    StatusCmd --> ProjHandler
    ProjHandler --> EventStore
    EventStore --> EventsTable
    
    EventsTable -- "SELECT payload" --> EventStore
    EventStore -- "List[BaseEvent]" --> ProjHandler
    ProjHandler -- "MCPToolResult (meta)" --> StatusCmd
    StatusCmd -- "JSON/Table" --> User
```
**Sources**: [src/ouroboros/cli/commands/status.py:153-192](), [src/ouroboros/mcp/tools/projection_handlers.py:28-40](), [src/ouroboros/persistence/event_store.py:31-31](), [src/ouroboros/mcp/tools/query_handlers.py:37-45]()

---

## Health and Connectivity

The `ooo status health` command performs a multi-point check of the environment to ensure Ouroboros can operate. [tests/unit/cli/test_main.py:153-157]()

### Checked Components

| Component | Logic | Success Condition |
| :--- | :--- | :--- |
| **Configuration** | `_load_config()` | `config.yaml` is valid and parseable. [src/ouroboros/cli/commands/status.py:24-24]() |
| **Database** | `_resolve_db_path()` | SQLite file exists or can be created. [src/ouroboros/cli/commands/status.py:24-24]() |
| **Runtime Backend** | `resolve_runtime_backend_name()` | CLI tool (e.g., `claude`, `opencode`) is in PATH. [src/ouroboros/cli/commands/status.py:22-22]() |
| **Event Store** | `EventStore.initialize()` | Database connection and schema are ready. [src/ouroboros/mcp/tools/query_handlers.py:57-61]() |

**Sources**: [src/ouroboros/cli/commands/status.py:18-28](), [src/ouroboros/mcp/tools/query_handlers.py:57-61](), [tests/unit/cli/test_main.py:147-158]()

---

## Implementation Details

### `ProjectionQueryHandler` (MCP Integration)

The `run_projection` command is a thin surface over the `ProjectionQueryHandler`. It uses event aggregate IDs to reconstruct the history of a run. [src/ouroboros/cli/commands/status.py:186-192]()

*   **Standard Projections**: Queries the `EventStore` using `execution_id` or `session_id`. [src/ouroboros/cli/commands/status.py:165-172]()
*   **JSON Output**: When `--json` is passed, the CLI emits the raw meta-payload from the MCP handler, allowing for machine-readable drift and progress tracking. [src/ouroboros/cli/commands/status.py:181-184]()

### Auto and Ralph Status Rendering

The `ooo status auto` command uses `_format_auto_status` to render a unified view of the `AutoPhase` and any associated `ooo ralph` (evolutionary) jobs. [src/ouroboros/cli/commands/status.py:37-110]()

Title: Auto State Reconstruction
```mermaid
graph TD
    subgraph "ouroboros.auto.state:AutoStore"
        Load["load(auto_session_id)"]
    end

    subgraph "ouroboros.cli.commands.status"
        Format["_format_auto_status(state)"]
        Phase["state.phase (AutoPhase)"]
        RalphJob["state.ralph_job_id"]
        RalphLineage["state.ralph_lineage_id"]
        RalphDispatch["state.ralph_dispatch_mode"]
    end

    Load --> Phase
    Load --> RalphJob
    Load --> RalphLineage
    Load --> RalphDispatch
    Phase --> Format
    RalphJob --> Format
    RalphLineage --> Format
    RalphDispatch --> Format
    Format --> Console["'Phase: ralph_handoff'<br/>'Ralph (job): running'"]
```
**Sources**: [src/ouroboros/cli/commands/status.py:37-134](), [src/ouroboros/auto/state.py:18-18](), [src/ouroboros/mcp/tools/query_handlers.py:88-126]()

---

## Brownfield Status

The `ouroboros_brownfield` tool allows users to query the status of registered repositories. This is used to determine which codebase context is currently active for the system. [src/ouroboros/mcp/tools/brownfield_handler.py:6-14]()

*   **Query Action**: Lists all registered repositories or fetches the default repo. [src/ouroboros/mcp/tools/brownfield_handler.py:109-112]()
*   **Default Context**: The `set_default` action toggles which repository is used for PM interviews. [src/ouroboros/mcp/tools/brownfield_handler.py:110-111]()

**Sources**: [src/ouroboros/mcp/tools/brownfield_handler.py:72-116](), [tests/unit/mcp/tools/test_brownfield_handler.py:153-164]()

---

## Exit Codes

The `status run` command follows a specific exit code convention to allow for automated pipeline integration. [src/ouroboros/cli/commands/status.py:142-145]()

| Code | Meaning |
| :--- | :--- |
| `0` | Projection rendered successfully. |
| `1` | Generic error (handler failure). |
| `2` | Unknown run anchor (run_id/session_id not found). |
| `64` | Malformed input (missing or conflicting selectors). |

**Sources**: [src/ouroboros/cli/commands/status.py:136-145]()

---

