<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 8 Diagnostics, Health, and Doctor System · fetched 2026-11-19 -->

# Diagnostics, Health, and Doctor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/beads_redirect.go](internal/beads/beads_redirect.go)
- [internal/cmd/doctor.go](internal/cmd/doctor.go)
- [internal/doctor/beads_check.go](internal/doctor/beads_check.go)
- [internal/doctor/beads_check_test.go](internal/doctor/beads_check_test.go)
- [internal/doctor/beads_redirect_target_check.go](internal/doctor/beads_redirect_target_check.go)
- [internal/doctor/beads_redirect_target_check_test.go](internal/doctor/beads_redirect_target_check_test.go)
- [internal/doctor/daemon_check.go](internal/doctor/daemon_check.go)
- [internal/doctor/doctor.go](internal/doctor/doctor.go)
- [internal/doctor/doctor_test.go](internal/doctor/doctor_test.go)
- [internal/doctor/errors.go](internal/doctor/errors.go)
- [internal/doctor/rig_routes_jsonl_check.go](internal/doctor/rig_routes_jsonl_check.go)
- [internal/doctor/rig_routes_jsonl_check_test.go](internal/doctor/rig_routes_jsonl_check_test.go)
- [internal/doctor/routes_check.go](internal/doctor/routes_check.go)
- [internal/doctor/routes_check_test.go](internal/doctor/routes_check_test.go)
- [internal/doctor/stale_beads_redirect_check.go](internal/doctor/stale_beads_redirect_check.go)
- [internal/doctor/stale_beads_redirect_check_test.go](internal/doctor/stale_beads_redirect_check_test.go)
- [internal/doctor/stale_runtime_files_check.go](internal/doctor/stale_runtime_files_check.go)
- [internal/doctor/types.go](internal/doctor/types.go)
- [internal/style/table.go](internal/style/table.go)
- [internal/suggest/suggest.go](internal/suggest/suggest.go)
- [internal/suggest/suggest_test.go](internal/suggest/suggest_test.go)
- [internal/ui/styles.go](internal/ui/styles.go)
- [internal/ui/terminal.go](internal/ui/terminal.go)
- [internal/ui/terminal_test.go](internal/ui/terminal_test.go)

</details>



Gas Town provides a comprehensive suite of diagnostic tools and health monitoring systems designed to ensure the integrity of distributed agent workspaces. The system is centered around the `gt doctor` framework for automated repair, the `gt status` command for real-time visibility, and integrated observability via OpenTelemetry.

## gt doctor: The Health Framework

The `gt doctor` command is the primary tool for validating the state of a Gas Town workspace. It executes a series of modular checks across several categories, ranging from basic filesystem structure to complex data integrity in the Dolt database [internal/cmd/doctor.go:22-118]().

The `Doctor` struct manages a registry of `Check` implementations [internal/doctor/doctor.go:13-22](). Each check implements the `Check` interface, which defines methods for `Run` (diagnostic) and `Fix` (remediation) [internal/doctor/types.go:94-110](). Many checks are "fixable," meaning they can automatically resolve detected issues when invoked with the `--fix` flag [internal/cmd/doctor.go:123-123]().

### Check Categories and Examples

| Category | Purpose | Example Checks |
| :--- | :--- | :--- |
| **Core/Workspace** | Fundamental directory and config integrity | `town-config-exists`, `rigs-registry-valid` [internal/cmd/doctor.go:32-36]() |
| **Infrastructure** | Binary versions and service availability | `stale-binary`, `daemon`, `dolt-server-reachable` [internal/cmd/doctor.go:45-48]() |
| **Configuration** | Beads prefix and path consistency | `routes-config`, `prefix-mismatch`, `database-prefix` [internal/cmd/doctor.go:84-86]() |
| **Cleanup** | Resource hygiene and data migration | `orphan-sessions`, `wisp-gc`, `misclassified-wisps` [internal/cmd/doctor.go:52-56]() |
| **Git/Branch** | Topology and version control safety | `town-git`, `persistent-role-branches`, `clone-divergence` [internal/cmd/doctor.go:39-42]() |

For a detailed breakdown of all checks and the auto-fix logic, see **[gt doctor: Health Checks and Auto-Fix](#8.1)**.

### Routing and Prefix Integrity
A critical subset of doctor checks ensures that the `routes.jsonl` file correctly maps bead prefixes to their respective rig directories [internal/doctor/routes_check.go:40-55](). The `PrefixMismatchCheck` detects discrepancies between the prefix defined in `rigs.json` and the one actually used in the routing table [internal/doctor/beads_check.go:83-98](). 

The system also monitors for `RigRoutesJSONLCheck`, which detects problematic rig-level `routes.jsonl` files that interfere with global routing [internal/doctor/rig_routes_jsonl_check.go:22-44](). The `determineRigBeadsPath` utility resolves non-canonical layouts that might use `.beads/redirect` files to ensure consistent pathing across the town [internal/doctor/routes_check.go:16-35]().

Sources: [internal/cmd/doctor.go:22-118](), [internal/doctor/doctor.go:13-112](), [internal/doctor/types.go:12-44](), [internal/doctor/beads_check.go:16-30](), [internal/doctor/routes_check.go:16-55](), [internal/doctor/rig_routes_jsonl_check.go:22-44]().

## Status and Observability

Gas Town provides multiple layers of visibility into the "Town" state, from high-level CLI summaries to detailed web-based dashboards.

### Command Line Status
The `gt status` command aggregates data from the Daemon, Dolt server, and active tmux sessions to provide a snapshot of the entire workspace. It tracks:
* **Services**: Status of the `daemon` [internal/doctor/daemon_check.go:12-27](), `dolt`, and `acp` proxy.
* **Agents**: Runtime state of all active roles (Mayor, Deacon, Witness, Refinery, Polecats).
* **Work**: Pinned beads, unread mail, and merge queue depth.

### The Status Line
For developers working inside tmux, `gt statusline` provides a real-time indicator in the tmux status bar. It includes an **E-Stop** indicator that turns red if a global or rig-level emergency stop is active.

### UI and Styling
Diagnostic output is rendered using a consistent Ayu-themed palette via the `internal/ui` package [internal/ui/styles.go:39-60](). This includes semantic icons like `IconPass` (✓), `IconWarn` (⚠), and `IconFail` (✖) to ensure scannability [internal/ui/styles.go:199-206](). The `internal/style` package provides `Table` rendering for structured diagnostic data [internal/style/table.go:29-35]().

For details on the dashboard, TUI feed, and OpenTelemetry integration (VictoriaMetrics/VictoriaLogs), see **[Status, Dashboard, and Observability](#8.2)**.

Sources: [internal/cmd/doctor.go:47-47](), [internal/doctor/daemon_check.go:12-27](), [internal/ui/styles.go:39-206](), [internal/style/table.go:29-35]().

## Diagnostics Architecture

The following diagrams illustrate how diagnostic entities in the code map to the logical system state.

### Code to Entity Mapping: Doctor Framework
This diagram shows how the `Doctor` object orchestrates different `Check` implementations to validate the workspace.

```mermaid
graph TD
    subgraph "internal/doctor (Code Entities)"
        DOC["Doctor (struct)"]
        CC["CheckContext (struct)"]
        BC["Check (interface)"]
        FC["FixableCheck (struct)"]
        BSC["BaseCheck (struct)"]
    end

    subgraph "Concrete Check Implementations"
        PM["PrefixMismatchCheck"]
        RC["RoutesCheck"]
        SR["StaleBeadsRedirectCheck"]
        RT["RigRoutesJSONLCheck"]
    end

    DOC -->|"Registers"| BC
    FC --|> BSC
    BSC ..|> BC
    
    PM --|> FC
    RC --|> FC
    SR --|> FC
    RT --|> FC

    DOC -->|"Run(CheckContext)"| BC
    BC -->|"Uses"| CC
    CC -->|"References"| TR["TownRoot (Path)"]
```
Sources: [internal/doctor/doctor.go:13-27](), [internal/doctor/types.go:61-110](), [internal/doctor/beads_check.go:83-98](), [internal/doctor/routes_check.go:40-55](), [internal/doctor/stale_beads_redirect_check.go:26-52](), [internal/doctor/rig_routes_jsonl_check.go:34-44]().

### Code to Entity Mapping: Redirect and Routing Validation
This diagram shows how Gas Town validates the relationship between worktree redirects and the central beads routing table.

```mermaid
graph LR
    subgraph "Validation Logic (internal/doctor)"
        RC["RoutesCheck.Run()"]
        PM["PrefixMismatchCheck.Run()"]
        SBRC["StaleBeadsRedirectCheck.Run()"]
        BRTC["BeadsRedirectTargetCheck.Run()"]
    end

    subgraph "Filesystem Entities"
        RJ["mayor/rigs.json"]
        RL["routes.jsonl"]
        RE[".beads/redirect"]
        DB["Dolt Database (*.db)"]
    end

    RC -->|"Validates"| RL
    PM -->|"Syncs"| RJ
    PM -->|"with"| RL
    SBRC -->|"Detects Stale"| DB
    SBRC -->|"Next to"| RE
    BRTC -->|"Verifies Target of"| RE
```
Sources: [internal/doctor/routes_check.go:16-35](), [internal/doctor/beads_check.go:101-140](), [internal/doctor/stale_beads_redirect_check.go:78-151](), [internal/doctor/beads_redirect_target_check.go:45-158]().

## Related Pages
* [gt doctor: Health Checks and Auto-Fix](#8.1)
* [Status, Dashboard, and Observability](#8.2)
* [Infrastructure Agents: Mayor, Deacon, and Daemon](#3.1)
* [Mail System: Inter-Agent Messaging](#6.1)

---

