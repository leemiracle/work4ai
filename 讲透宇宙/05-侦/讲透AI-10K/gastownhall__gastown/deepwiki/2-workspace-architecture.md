<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 2 Workspace Architecture · fetched 2026-11-19 -->

# Workspace Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/local-rig-bootstrap.md](docs/guides/local-rig-bootstrap.md)
- [internal/beads/routes.go](internal/beads/routes.go)
- [internal/beads/routes_test.go](internal/beads/routes_test.go)
- [internal/cmd/beads_db_init_test.go](internal/cmd/beads_db_init_test.go)
- [internal/cmd/beads_routing_integration_test.go](internal/cmd/beads_routing_integration_test.go)
- [internal/cmd/handoff.go](internal/cmd/handoff.go)
- [internal/cmd/handoff_test.go](internal/cmd/handoff_test.go)
- [internal/cmd/hook_slot_integration_test.go](internal/cmd/hook_slot_integration_test.go)
- [internal/cmd/install.go](internal/cmd/install.go)
- [internal/cmd/install_integration_test.go](internal/cmd/install_integration_test.go)
- [internal/cmd/rig.go](internal/cmd/rig.go)
- [internal/cmd/rig_integration_test.go](internal/cmd/rig_integration_test.go)
- [internal/cmd/rig_test.go](internal/cmd/rig_test.go)
- [internal/doctor/bare_repo_exists_check_test.go](internal/doctor/bare_repo_exists_check_test.go)
- [internal/doctor/rig_check.go](internal/doctor/rig_check.go)
- [internal/doctor/rig_check_test.go](internal/doctor/rig_check_test.go)
- [internal/rig/manager.go](internal/rig/manager.go)
- [internal/rig/manager_test.go](internal/rig/manager_test.go)
- [internal/rig/types.go](internal/rig/types.go)
- [internal/rig/types_test.go](internal/rig/types_test.go)
- [internal/testutil/dolt_cleanup.go](internal/testutil/dolt_cleanup.go)
- [internal/util/url.go](internal/util/url.go)
- [internal/util/url_test.go](internal/util/url_test.go)
- [scripts/bootstrap-local-rig.sh](scripts/bootstrap-local-rig.sh)
- [scripts/migration-test/vm-integration-test.sh](scripts/migration-test/vm-integration-test.sh)

</details>



The Gas Town workspace is a hierarchical structure on disk designed to manage multi-repository agent automation. It centers around a single **HQ** (Headquarters) which orchestrates one or more **Rigs** (project containers). This architecture enables isolated agent execution while maintaining shared configuration and centralized work tracking.

### High-Level Topology

A Gas Town installation consists of a top-level HQ directory that contains the global identity of the "Town" and subdirectories for each Rig.

```mermaid
graph TD
    subgraph "GasTown_HQ_Root"
        A["mayor/town.json"]
        B["mayor/rigs.json"]
        C[".beads/"]
        D["mayor/"]
        E["settings/"]
    end

    subgraph "Rig_Entity_gastown"
        F["config.json"]
        G["witness/"]
        H["refinery/rig/"]
        I["polecats/"]
        J["crew/"]
    end

    A --- F
    B --- F
    D -.-> G
    D -.-> H
```
**Sources:** [internal/cmd/rig.go:41-50](), [internal/cmd/install.go:53-61](), [internal/rig/types.go:46-54]()

---

## The HQ (Headquarters)

The HQ is the root of the workspace. It serves as the home for the **Mayor** role and global state.

*   **`mayor/town.json`**: Defines the town's identity and creation metadata via the `TownConfig` struct [internal/config/types.go:17-24]().
*   **`mayor/rigs.json`**: The registry of all rigs attached to this HQ, managed as a `RigsConfig` map [internal/config/loader.go:89-116]().
*   **`.beads/`**: The town-level beads database, typically initialized with the `hq-` prefix for infrastructure and Mayor mail [internal/cmd/install_integration_test.go:140-153]().
*   **`settings/config.json`**: Global defaults for agent selection, themes, and operational thresholds defined in `TownSettings` [internal/config/types.go:42-123]().

For details on HQ setup and Rig lifecycle, see [HQ and Rig Management](#2.1).

---

## Rigs: Project Containers

A **Rig** is a container for a specific project/repository. It is added using `gt rig add <name> <url>` [internal/cmd/rig.go:53-84](). Each rig directory contains the following sub-structures defined in `AgentDirs` [internal/rig/types.go:46-54]():

| Directory | Purpose | Entity/Role |
| :--- | :--- | :--- |
| `refinery/rig/` | The canonical main clone used for merging. | `RoleRefinery` |
| `witness/` | State directory for the rig supervisor (no clone). | `RoleWitness` |
| `polecats/` | Worktrees for worker agents. | `RolePolecat` |
| `crew/` | Persistent workspaces for human/agent collaboration. | `RoleCrew` |
| `mayor/rig/` | Mayor's working clone for rig-level tasks. | `RoleMayor` |
| `config.json` | Rig-specific git URLs and identity. | `RigConfig` |
| `.beads/` | Rig-level issue tracking and routing. | `BeadsConfig` |

**Sources:** [internal/cmd/rig.go:57-66](), [internal/rig/manager.go:97-114](), [internal/rig/types.go:46-54]()

---

## Configuration Hierarchy

Gas Town uses a layered configuration system where settings flow from town-level defaults to rig-level overrides. This is managed by the `config` package, which resolves the environment for every agent execution via `AgentEnv` [internal/config/env.go:79-183]().

### Configuration Resolution Diagram

```mermaid
graph LR
    subgraph "Resolution_Flow"
        T["TownSettings_Global"] --> R["RigSettings_Per-Rig"]
        R --> P["AgentPreset_Built-in"]
        P --> E["AgentEnv_Final_Process_Env"]
    end

    subgraph "Code_Entity_Space"
        T_Class["config.TownSettings"]
        R_Class["config.RigSettings"]
        P_Class["config.AgentPresetInfo"]
        E_Func["config.AgentEnv()"]
    end

    T -.-> T_Class
    R -.-> R_Class
    P -.-> P_Class
    E -.-> E_Func
```
**Sources:** [internal/config/types.go:42-123](), [internal/config/agents.go:54-156](), [internal/config/env.go:28-75]()

For a deep dive into how environments are constructed, see [Configuration System](#2.2).

---

## Git Topology and Beads Routing

Gas Town leverages a complex git topology and a routing layer to manage work across multiple repositories.

1.  **Beads Routing**: The HQ contains a `routes.jsonl` file in its `.beads/` directory that maps issue prefixes (e.g., `gt-`, `bd-`) to specific rig paths [internal/beads/routes.go:17-23]().
2.  **Isolated Clones**: Authoritative clones are maintained in `mayor/rig/` and `refinery/rig/`. The `RigIsGitRepoCheck` doctor check verifies the integrity of these clones [internal/doctor/rig_check.go:21-36]().
3.  **Polecat Worktrees**: Ephemeral worker agents operate in `polecats/` using `git worktree`. These directories are excluded from the main rig clones via `.git/info/exclude` to prevent accidental commits [internal/doctor/rig_check.go:94-117]().

### Workspace Disk Structure

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        HQ["Gas_Town_HQ_Root"]
        RigA["Project_Rig_Directory"]
        Routes["Beads_Routing_Table"]
    end

    subgraph "Code_Entity_Space"
        HQ --- RigA
        HQ --- Routes["beads.RoutesFileName"]
        RigA --- Conf["config.RigConfig"]
        RigA --- PC["internal.rig.Rig.Polecats"]
        PC --- PC1["polecats/Toast/"]
        PC --- PC2["polecats/Cheedo/"]
        RigA --- Ref["internal.constants.RoleRefinery"]
    end
```
**Sources:** [internal/cmd/rig.go:57-66](), [internal/rig/manager_test.go:88-93](), [internal/beads/routes.go:22-23]()

For details on how Gas Town manages these git operations and generates documentation templates, see [Git Integration and Templates](#2.3).

---

## Child Pages

*   **[HQ and Rig Management](#2.1)**: Deep dive into `gt install`, rig registration via `Manager.DiscoverRigs`, and operational states (OPERATIONAL, PARKED, DOCKED).
*   **[Configuration System](#2.2)**: How `TownConfig`, `RigConfig`, and `AgentPresetInfo` resolve into process environments using `AgentEnv`.
*   **[Git Integration and Templates](#2.3)**: Mechanics of worktrees, the shared repository topology, and the generation of `CLAUDE.md`/`PRIME.md` templates.

---

