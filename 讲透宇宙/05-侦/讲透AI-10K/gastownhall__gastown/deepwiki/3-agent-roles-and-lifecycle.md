<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 3 Agent Roles and Lifecycle · fetched 2026-11-19 -->

# Agent Roles and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/crew.go](internal/cmd/crew.go)
- [internal/cmd/crew_at.go](internal/cmd/crew_at.go)
- [internal/cmd/crew_helpers.go](internal/cmd/crew_helpers.go)
- [internal/cmd/crew_lifecycle.go](internal/cmd/crew_lifecycle.go)
- [internal/cmd/crew_maintenance.go](internal/cmd/crew_maintenance.go)
- [internal/cmd/crew_status.go](internal/cmd/crew_status.go)
- [internal/cmd/crew_status_test.go](internal/cmd/crew_status_test.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/mayor.go](internal/cmd/mayor.go)
- [internal/cmd/refinery.go](internal/cmd/refinery.go)
- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/start.go](internal/cmd/start.go)
- [internal/cmd/up.go](internal/cmd/up.go)
- [internal/cmd/up_test.go](internal/cmd/up_test.go)
- [internal/cmd/witness.go](internal/cmd/witness.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/mayor/manager.go](internal/mayor/manager.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)

</details>



Gas Town is a multi-agent system where specialized Claude-based agents operate autonomously within a structured hierarchy. Each agent is assigned a specific **Role** that determines its permissions, its location in the filesystem, and the specific "Propulsion Principle" (automated instructions) it follows.

### Overview of Agent Roles

Agents are categorized into Infrastructure (long-lived) and Worker (transient or persistent) roles.

| Role | Category | Scope | Responsibility |
| :--- | :--- | :--- | :--- |
| **Mayor** | Infrastructure | Town | Global coordinator; dispatches work to rigs. |
| **Deacon** | Infrastructure | Town | System watchdog; monitors health of all other agents. |
| **Witness** | Infrastructure | Rig | Per-rig supervisor; manages Polecat lifecycles. |
| **Refinery** | Infrastructure | Rig | Merge queue processor; rebases and lands code. |
| **Polecat** | Worker | Rig | Transient worker; implements specific beads/tasks. |
| **Crew** | Worker | Rig | Persistent worker; long-term context for humans. |
| **Dog** | Infrastructure | Town/Rig | Helper agents for specific tasks (e.g., cleaning, archiving). |

**Sources:** [internal/daemon/daemon.go:48-51](), [internal/cmd/deacon.go:38-49](), [internal/cmd/crew.go:34-49]()

---

### Agent Lifecycle Management

Gas Town uses a layered approach to starting, monitoring, and stopping agents. The system is designed to be idempotent; running boot commands multiple times is safe.

#### Startup and Bootstrapping
Infrastructure agents are started via `gt up` or `gt start`.
- **`gt up`**: The standard idempotent boot command. It ensures the Dolt server, Daemon, Deacon, Mayor, and per-rig Witnesses/Refineries are running [internal/cmd/up.go:120-144]().
- **`gt start`**: Used to launch the core town services or specific Crew workspaces [internal/cmd/start.go:58-77]().

#### Monitoring and Health
The **Deacon** is the primary watchdog, while the **Daemon** provides the background heartbeat substrate [internal/daemon/daemon.go:48-56]().
- **Health Checks**: The Deacon pings agents via `HEALTH_CHECK` nudges and tracks consecutive failures [internal/cmd/deacon.go:122-147]().
- **Zombie Detection**: Managers for Witness and Refinery check both tmux session existence and agent process liveness to avoid reporting "zombie" sessions (tmux alive but agent dead) as running [internal/witness/manager.go:45-54](), [internal/refinery/manager.go:69-79]().
- **Mass Death Detection**: The Daemon tracks recent session deaths to detect systemic failures [internal/daemon/daemon.go:138-150]().

#### Shutdown and Cleanup
- **`gt down`**: A reversible pause that stops processes but preserves worktrees.
- **`gt shutdown`**: A permanent cleanup that stops all agents and removes ephemeral Polecat worktrees [internal/cmd/start.go:79-110](). It uses `KillSessionWithProcesses` to ensure deep cleanup of descendant shell processes (preventing orphan bash tools) [internal/daemon/lifecycle.go:187-194](), [internal/tmux/tmux.go:348-355]().

**Sources:** [internal/cmd/up.go:120-144](), [internal/cmd/deacon.go:38-49](), [internal/cmd/start.go:79-110](), [internal/daemon/lifecycle.go:185-195](), [internal/daemon/daemon.go:138-150]()

---

### From Natural Language to Code: The Prime Command
The `gt prime` command bridges the gap between the filesystem (where an agent is) and its identity/instructions. It detects the role based on the current working directory and injects the appropriate context.

#### Agent Context Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Start working in gastown rig'"]
        Instruction["'Follow the Witness protocol'"]
    end

    subgraph "Code Entity Space"
        CWD["os.Getwd()"]
        PRIME["gt prime --hook"]
        ROLE_DET["config.ResolveRoleAgentConfig()"]
        AGENT_ENV["config.AgentEnv()"]
        TMUX["tmux.NewSessionWithCommand()"]
    end

    User --> CWD
    CWD --> PRIME
    PRIME --> ROLE_DET
    ROLE_DET --> AGENT_ENV
    AGENT_ENV --> TMUX
    TMUX --> Instruction
```
**Sources:** [internal/witness/manager.go:161-183](), [internal/cmd/crew_at.go:188-204](), [internal/refinery/manager.go:170-185]()

---

### The Infrastructure Hierarchy
The following diagram illustrates how the core infrastructure agents interact to maintain the system's "Propulsion."

```mermaid
graph BT
    subgraph "Town Level"
        Deacon["[Deacon] watchdog"]
        Mayor["[Mayor] coordinator"]
        Daemon["[Daemon] background service"]
    end

    subgraph "Rig Level (e.g., 'gastown')"
        Witness["[Witness] monitor"]
        Refinery["[Refinery] merge queue"]
        Polecat["[Polecat] worker"]
    end

    subgraph "Data Layer"
        Dolt["[DoltServerManager] beads storage"]
    end

    Polecat -->|"reports to"| Witness
    Witness -->|"notifies"| Refinery
    Refinery -->|"lands code via"| Dolt
    Witness -->|"escalates to"| Mayor
    Deacon -->|"monitors"| Witness
    Deacon -->|"monitors"| Mayor
    Daemon -->|"pokes"| Deacon
```
**Sources:** [internal/daemon/daemon.go:48-56](), [internal/cmd/deacon.go:38-49](), [internal/refinery/manager.go:138-140]()

---

### Detailed Agent Groups

#### Infrastructure Agents: Mayor, Deacon, and Daemon
The Mayor handles town-wide coordination and work dispatch. The Deacon acts as the town's automated administrator, ensuring all other agents are responsive [internal/cmd/deacon.go:40-46](). The Daemon acts as the safety net for dead sessions, detecting "mass death" [internal/daemon/daemon.go:140-145]() and processing lifecycle requests (restarts, shutdowns) sent to the Deacon's inbox [internal/daemon/lifecycle.go:41-104]().
For details, see [Infrastructure Agents: Mayor, Deacon, and Daemon](#3.1).

#### Witness and Refinery: Per-Rig Supervisors
The Witness monitors the health of Polecats in a specific rig and manages their lifecycle [internal/witness/manager.go:34-36](). The Refinery manages the merge queue, processing `MERGE_READY` beads and ensuring code is rebased and tested before landing [internal/refinery/manager.go:37-42](). It operates in a dedicated worktree to avoid interfering with the Mayor [internal/refinery/manager.go:150-165]().
For details, see [Witness and Refinery: Per-Rig Supervisors](#3.2).

#### Polecats: Worker Agent Lifecycle
Polecats are the "pistons" of the engine. They are spawned into ephemeral git worktrees to perform a single task (bead) and are destroyed once the work is merged or closed. They use a Mad Max themed naming pool for identification [internal/daemon/daemon.go:36](). The `SessionManager` handles their branch naming and worktree provisioning [internal/polecat/session_manager.go:43-55]().
For details, see [Polecats: Worker Agent Lifecycle](#3.3).

#### Crew Workspaces and Dog Agents
Crew agents provide persistent workspaces for human-AI collaboration, structured as full git clones rather than worktrees to preserve long-term context [internal/crew/manager.go:40-43](), [internal/cmd/crew.go:40-43](). Dog agents are specialized utilities (like the `doctor_dog`, `compactor_dog`, or `reaper`) that perform maintenance tasks under the Deacon's direction [internal/daemon/daemon.go:105-108]().
For details, see [Crew Workspaces and Dog Agents](#3.4).

**Sources:** [internal/daemon/daemon.go:48-68](), [internal/crew/manager.go:36-43](), [internal/witness/manager.go:32-36](), [internal/polecat/session_manager.go:183-189]()

---

