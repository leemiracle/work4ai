<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beads/backup/backup_state.json](.beads/backup/backup_state.json)
- [.beads/backup/comments.jsonl](.beads/backup/comments.jsonl)
- [.beads/backup/config.jsonl](.beads/backup/config.jsonl)
- [.beads/backup/dependencies.jsonl](.beads/backup/dependencies.jsonl)
- [.beads/backup/events.jsonl](.beads/backup/events.jsonl)
- [.beads/backup/issues.jsonl](.beads/backup/issues.jsonl)
- [.beads/backup/labels.jsonl](.beads/backup/labels.jsonl)
- [docs/CLEANUP.md](docs/CLEANUP.md)
- [docs/concepts/polecat-lifecycle.md](docs/concepts/polecat-lifecycle.md)
- [docs/design/persistent-polecat-pool.md](docs/design/persistent-polecat-pool.md)
- [docs/design/polecat-lifecycle-patrol.md](docs/design/polecat-lifecycle-patrol.md)
- [docs/examples/hanoi-demo.md](docs/examples/hanoi-demo.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/guides/local-rig-bootstrap.md](docs/guides/local-rig-bootstrap.md)
- [internal/beads/beads.go](internal/beads/beads.go)
- [internal/beads/beads_agent.go](internal/beads/beads_agent.go)
- [internal/beads/beads_test.go](internal/beads/beads_test.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/polecat_spawn.go](internal/cmd/polecat_spawn.go)
- [internal/cmd/rig.go](internal/cmd/rig.go)
- [internal/cmd/rig_test.go](internal/cmd/rig_test.go)
- [internal/cmd/sling.go](internal/cmd/sling.go)
- [internal/cmd/sling_batch.go](internal/cmd/sling_batch.go)
- [internal/cmd/sling_dispatch.go](internal/cmd/sling_dispatch.go)
- [internal/cmd/sling_formula.go](internal/cmd/sling_formula.go)
- [internal/cmd/sling_helpers.go](internal/cmd/sling_helpers.go)
- [internal/cmd/sling_helpers_test.go](internal/cmd/sling_helpers_test.go)
- [internal/cmd/sling_target.go](internal/cmd/sling_target.go)
- [internal/cmd/sling_test.go](internal/cmd/sling_test.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/doctor/bare_repo_exists_check_test.go](internal/doctor/bare_repo_exists_check_test.go)
- [internal/doctor/rig_check.go](internal/doctor/rig_check.go)
- [internal/doctor/rig_check_test.go](internal/doctor/rig_check_test.go)
- [internal/polecat/manager.go](internal/polecat/manager.go)
- [internal/polecat/manager_test.go](internal/polecat/manager_test.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/rig/manager.go](internal/rig/manager.go)
- [internal/rig/manager_test.go](internal/rig/manager_test.go)
- [internal/rig/types.go](internal/rig/types.go)
- [internal/rig/types_test.go](internal/rig/types_test.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/util/url.go](internal/util/url.go)
- [internal/util/url_test.go](internal/util/url_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)
- [plugins/dolt-snapshots/.gitignore](plugins/dolt-snapshots/.gitignore)
- [plugins/dolt-snapshots/go.mod](plugins/dolt-snapshots/go.mod)
- [plugins/dolt-snapshots/go.sum](plugins/dolt-snapshots/go.sum)
- [plugins/dolt-snapshots/main.go](plugins/dolt-snapshots/main.go)
- [plugins/dolt-snapshots/main_test.go](plugins/dolt-snapshots/main_test.go)
- [scripts/bootstrap-local-rig.sh](scripts/bootstrap-local-rig.sh)

</details>



This page defines the technical terms, jargon, and domain concepts specific to the Gas Town codebase. It serves as a bridge between the "Natural Language Space" used in high-level documentation and the "Code Entity Space" where these concepts are implemented.

## Core Domain Entities

The following terms represent the primary data and structural entities within the Gas Town ecosystem.

| Term | Definition | Implementation / Code Pointers |
|:---|:---|:---|
| **Town** | The root workspace containing all rigs, configurations, and the shared repository. | Defined by `TownConfig` struct in [internal/config/types.go:17-24](). |
| **Rig** | A project-specific subdirectory within a Town that has its own agents and configuration. | Represented by the `Rig` struct in [internal/rig/types.go:33-47]() and managed by `Manager` in [internal/rig/manager.go:125-138](). |
| **Bead** | A unit of work (issue, task, or agent record) stored in the Dolt-backed database. | Represented by the `Issue` struct in [internal/beads/beads.go:177-203](). |
| **Wisp** | An ephemeral bead, usually representing a single step or instance of a Formula. | Identified by `-wisp-` in the ID and collected via `collectExistingMolecules` in [internal/cmd/sling_helpers.go:197-206](). |
| **Molecule** | A structured multi-step workflow or a collection of related wisps. | Managed via `AgentFields` and `Molecule` logic in [internal/beads/beads_agent.go:38-59](). |
| **Formula** | A template (TOML/YAML) defining the steps an agent should take for a specific task. | Handled by the `formula` package and instantiated during sling in [internal/cmd/sling_helpers.go:23](). |
| **Convoy** | A logical grouping of beads for batch tracking and dashboard visibility. | Managed by the `ConvoyManager` in the daemon in [internal/daemon/daemon.go:60](). |
| **Hook** | The "active" slot on an agent where a bead is attached for processing. | Represented by the `HookBead` field in the `Issue` struct in [internal/beads/beads.go:201](). |

### Entity Relationship Diagram
This diagram illustrates how high-level concepts map to specific Go structs and file locations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Town"]
        B["Rig"]
        C["Bead"]
        D["Formula"]
        E["Wisp"]
    end

    subgraph "Code Entity Space"
        A1["config.TownConfig"]
        B1["rig.Rig"]
        C1["beads.Issue"]
        D1["formula.Formula"]
        E1["beads.Issue (Ephemeral: true)"]
    end

    A -- "implements" --> A1
    B -- "implements" --> B1
    C -- "implements" --> C1
    D -- "implements" --> D1
    E -- "implements" --> E1
```
**Sources:** [internal/config/types.go:17-24](), [internal/beads/beads.go:177-203](), [internal/cmd/sling_helpers.go:197-206](), [internal/beads/beads_agent.go:38-59]()

---

## Agent Roles

Agents are specialized processes (usually LLMs like Claude) running within `tmux` sessions.

### Infrastructure Agents
*   **Mayor:** The global coordinator for the town. It handles top-level routing and cross-rig operations. [internal/mayor/manager.go:22-30]().
*   **Deacon:** The town-level watchdog. It monitors the health of all rigs and handles infrastructure "Dogs". [internal/deacon/manager.go:25-35]().
*   **Daemon:** The background process that ensures infrastructure agents are running and manages the heartbeat loop. [internal/daemon/daemon.go:48-52]().

### Per-Rig Agents
*   **Witness:** The lifecycle manager for a specific rig. It monitors polecat health and manages the work queue. [internal/witness/manager.go:34-36]().
*   **Refinery:** The merge queue processor. It handles the integration of completed work into the main branch. [internal/refinery/manager.go:38-42]().
*   **Polecat:** An ephemeral worker agent spawned to handle a specific bead. Managed by the `polecat.Manager` in [internal/polecat/manager.go:141-148]().
*   **Crew:** A persistent worker agent, often used for human-agent collaboration. [internal/crew/manager.go:25-35]().
*   **Dog:** A specialized helper agent (e.g., `doctor_dog`, `reaper`) dispatched by the Deacon for maintenance tasks. [internal/daemon/daemon.go:65-68]().

### Agent Execution Flow
This diagram maps the conceptual "Agent Lifecycle" to the `tmux` and `session` packages.

```mermaid
graph LR
    subgraph "Lifecycle State (agent_state)"
        S1["spawning"]
        S2["working"]
        S3["done"]
        S4["stuck"]
        S5["nuked"]
    end

    subgraph "Code Execution"
        E1["polecat.Manager.Spawn()"]
        E2["tmux.Tmux.CreateSession()"]
        E3["beads.Beads.CreateAgentBead()"]
        E4["cmd.runSling()"]
    end

    S1 --> E1
    E1 --> E2
    E2 --> E3
    S2 --> E4

    E3 -- "updates" --> S1
    E4 -- "transitions" --> S2
```
**Sources:** [internal/beads/beads_agent.go:38-59](), [internal/polecat/manager.go:141-148](), [internal/cmd/sling.go:109-110](), [internal/beads/beads.go:200-203]()

---

## Operational Concepts

### Slinging
The act of assigning a bead to an agent. This involves attaching the bead to the agent's "hook", injecting environment variables into the `tmux` session, and "nudging" the agent to start work.
*   **Command:** `gt sling` defined in [internal/cmd/sling.go:25-110]().
*   **Logic:** `runSling` handles target resolution, formula cooking, and polecat spawning [internal/cmd/sling.go:109-110]().
*   **Propulsion Principle:** If it's on your hook, YOU RUN IT [internal/cmd/sling.go:99]().

### ZFC (Zero-File Consistency)
A design philosophy where the system avoids maintaining its own state files for agent status. Instead, it queries the "Ground Truth" of the environment:
*   **Session State:** Queried via `tmux` health checks and `EnvAgentReady` environment variables [internal/tmux/tmux.go:192-196]().
*   **Agent State:** Agents self-report status in the `AgentState` field of their agent bead [internal/beads/beads.go:202]().
*   **Discovery:** Rigs are discovered by scanning the filesystem and reading `rigs.json` [internal/rig/manager.go:142-159]().

### The "Done" Pipeline
The sequence of events when an agent completes a task, typically triggered by `gt done`.
1.  **Git Validation:** Checks for uncommitted work or unpushed changes [internal/polecat/manager.go:115-124]().
2.  **Submission:** The branch is submitted to the **Merge Queue** (MR bead creation) via the Refinery.
3.  **Metadata:** Completion metadata is written to the agent bead [internal/beads/beads_agent.go:50-59]().
4.  **Cleanup:** The Witness or Deacon monitors for completion and triggers a `nuke` to clean up the ephemeral worktree.

### Mail System
The inter-agent communication layer. Messages are stored as beads and routed to agent inboxes.
*   **Addressing:** Supports identities, groups, and queues (e.g., `queue:name`) [.beads/backup/issues.jsonl:2]().
*   **Delivery:** Messages can be claimed by workers from a shared queue location [.beads/backup/issues.jsonl:2]().

### Dolt & Beads Storage
Gas Town uses **Dolt** (a Git-like SQL database) to store beads.
*   **Backup:** JSONL files in `.beads/backup/` serve as a git-friendly audit trail [.beads/backup/backup_state.json:1-13]().
*   **Routing:** `routes.jsonl` defines which rig owns which bead prefix; resolved in [internal/cmd/sling_helpers.go:32-44]().
*   **Optimistic Locking:** Dolt operations include retry logic with exponential backoff for transient write conflicts (e.g., `doltMaxRetries`) [internal/polecat/manager.go:37-41]().
*   **Capability Probing:** The system probes the `bd` binary for features like `--allow-stale` in [internal/beads/beads.go:56-104]().

**Sources:** [internal/cmd/sling.go:25-110](), [internal/beads/beads.go:1-32](), [internal/beads/beads_agent.go:38-59](), [internal/polecat/manager.go:37-86](), [internal/cmd/sling_helpers.go:32-63](), [internal/tmux/tmux.go:1-203]()