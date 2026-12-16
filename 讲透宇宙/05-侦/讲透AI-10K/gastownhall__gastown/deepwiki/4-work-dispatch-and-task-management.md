<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 4 Work Dispatch and Task Management · fetched 2026-11-19 -->

# Work Dispatch and Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/done.go](internal/cmd/done.go)
- [internal/cmd/done_test.go](internal/cmd/done_test.go)
- [internal/cmd/polecat_git_state_test.go](internal/cmd/polecat_git_state_test.go)
- [internal/cmd/polecat_spawn.go](internal/cmd/polecat_spawn.go)
- [internal/cmd/sling.go](internal/cmd/sling.go)
- [internal/cmd/sling_batch.go](internal/cmd/sling_batch.go)
- [internal/cmd/sling_dispatch.go](internal/cmd/sling_dispatch.go)
- [internal/cmd/sling_formula.go](internal/cmd/sling_formula.go)
- [internal/cmd/sling_helpers.go](internal/cmd/sling_helpers.go)
- [internal/cmd/sling_helpers_test.go](internal/cmd/sling_helpers_test.go)
- [internal/cmd/sling_target.go](internal/cmd/sling_target.go)
- [internal/cmd/sling_test.go](internal/cmd/sling_test.go)
- [internal/daemon/daemon_test.go](internal/daemon/daemon_test.go)
- [internal/daemon/patrol_rigs_filter_test.go](internal/daemon/patrol_rigs_filter_test.go)
- [internal/git/git.go](internal/git/git.go)
- [internal/git/git_test.go](internal/git/git_test.go)
- [internal/rig/overlay.go](internal/rig/overlay.go)
- [internal/rig/overlay_test.go](internal/rig/overlay_test.go)

</details>



This section provides a high-level overview of how work flows through Gas Town, from initial assignment to final merge. The system is built on a "propulsion" principle: once work is assigned to an agent's "hook," that agent is responsible for its execution and progression. [internal/cmd/sling.go:99-100]()

The work lifecycle typically follows this path:
1.  **Creation**: Work is represented as a **Bead** (an issue or task). [internal/beads/beads.go:175-194]()
2.  **Dispatch**: The `gt sling` command assigns a Bead to an agent (a Polecat, Crew member, or Infrastructure agent). [internal/cmd/sling.go:29-38]()
3.  **Execution**: The agent processes the work, often guided by a **Formula** (a structured workflow). [internal/cmd/sling_formula.go:107-108]()
4.  **Completion**: The agent runs `gt done` to signal completion and request a merge. [internal/cmd/done.go:31-43]()
5.  **Integration**: Completed work enters the **Merge Queue** (managed by the **Refinery**) to be landed into the main codebase. [internal/cmd/mq.go:68-73]()

## Work Lifecycle Overview

The following diagram illustrates the transition of work from Natural Language Space (instructions/tasks) into the Code Entity Space (Beads, Wisps, and Processes).

**Work Flow: From Sling to Done**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task / Issue"]
        Instructions["--args 'natural language instructions'"]
    end

    subgraph "Code Entity Space"
        Sling["'gt sling' (Command)"]
        Bead["Base Bead (Issue)"]
        Wisp["Wisp (Formula Instance)"]
        Polecat["Polecat (Worker Process)"]
        MR["Merge Request Bead"]
        Refinery["Refinery (Merge Manager)"]
    end

    Task -->|Created as| Bead
    Instructions -->|Stored in| Bead
    Sling -->|Cooks/Bonds| Wisp
    Wisp -->|Attached to| Bead
    Bead -->|Assigned to| Polecat
    Polecat -->|Executes 'gt done'| MR
    MR -->|Processed by| Refinery
    Refinery -->|Merges to| Main[("Main Branch")]

```
Sources: [internal/cmd/sling.go:30-62](), [internal/cmd/done.go:36-57](), [internal/cmd/mq_submit.go:78-83]()

---

## 4.1 Beads: The Work Tracking System
Beads are the foundational unit of work in Gas Town. They are stored in a distributed Dolt database and represent issues, agent states, and merge requests. The system uses a prefix-based routing mechanism (defined in `routes.jsonl`) to determine which Rig owns a particular Bead. [internal/cmd/sling_helpers.go:31-43]()

*   **Data Model**: Includes Issues, Agent Beads, and ephemeral Wisps. [internal/beads/fields.go:15-29]()
*   **Serialization**: Metadata like `attached_molecule`, `dispatched_by`, and `formula_vars` are stored directly in the Bead description fields via key-value pairs. [internal/beads/fields.go:31-107]()
*   **Routing**: The `beads.ResolveBeadsDirForID` utility resolves Bead locations across the Town based on their prefix by reading `routes.jsonl`. [internal/beads/routes.go:27-59](), [internal/cmd/sling_helpers.go:44-55]()
*   **Agent State**: Agent beads track lifecycle states such as `spawning`, `working`, `stuck`, or `nuked` within their description fields. [internal/beads/beads.go:198-201]()

For details, see [Beads: The Work Tracking System](#4.1).

**Sources**: [internal/beads/fields.go:15-29](), [internal/cmd/sling_helpers.go:31-55](), [internal/beads/fields.go:31-107](), [internal/beads/beads.go:198-201]()

---

## 4.2 Sling: Work Dispatch Engine
`gt sling` is the primary entry point for assigning work. It is a unified command that handles target resolution, environment provisioning, and workflow instantiation. [internal/cmd/sling.go:29-38]()

*   **Targeting**: Can dispatch to specific agents, rigs (which auto-spawns a Polecat), or "dogs" (helper agents). [internal/cmd/sling.go:53-61]()
*   **Pipeline**: The "Cook, Wisp, Bond" pipeline takes a high-level **Formula** and creates a concrete execution plan (a Wisp) bonded to a Bead. [internal/cmd/sling_formula.go:107-221]()
*   **Idempotency**: Includes a "Cross-Rig Guard" and locking mechanisms (`tryAcquireSlingBeadLock`) to prevent duplicate assignments or conflicting work across different rigs. [internal/cmd/sling_batch.go:31-66](), [internal/cmd/sling_dispatch.go:100-104]()
*   **Batching**: Supports slinging multiple Beads at once (`runBatchSling`) with concurrency throttling via `--max-concurrent` to protect database integrity and prevent Dolt server overload. [internal/cmd/sling_batch.go:23-29](), [internal/cmd/sling_batch.go:90-107]()

For details, see [Sling: Work Dispatch Engine](#4.2).

**Sources**: [internal/cmd/sling.go:25-107](), [internal/cmd/sling_batch.go:21-66](), [internal/cmd/sling_dispatch.go:59-104]()

---

## 4.3 Convoys: Batched Work Tracking
Convoys provide a logical grouping for related Beads, allowing users to track a "swarm" of agents working toward a single goal.

*   **Auto-Creation**: Slinging a single issue automatically creates a convoy to ensure dashboard visibility unless `--no-convoy` is specified. [internal/cmd/sling.go:39-45]()
*   **Metadata**: Convoy IDs and merge strategies are persisted in the `AttachmentFields` of the dispatched bead. [internal/beads/fields.go:25-27]()
*   **Lifecycle**: Convoys manage the shared context and merge behavior (direct, MR, or local) for all contained beads. [internal/cmd/sling.go:47-51]()

For details, see [Convoys: Batched Work Tracking](#4.3).

**Sources**: [internal/cmd/sling.go:39-45](), [internal/beads/fields.go:25-27]()

---

## 4.4 gt done and the Merge Queue
When a Polecat completes its task, it invokes `gt done`. This initiates a safety-first pipeline that transitions the work from the worker's sandbox to the Rig's integration environment. [internal/cmd/done.go:31-43]()

*   **The `gt done` Pipeline**: Validates git state, detects the source issue ID from the branch name, notifies the **Witness**, and creates a Merge Request (MR) Bead. [internal/cmd/done.go:38-43](), [internal/cmd/mq_submit.go:78-113]()
*   **Refinery & Merge Queue**: The Refinery agent monitors the queue (`gt mq list`), running automated tests and landing MRs according to priority scoring and dependency order. [internal/cmd/mq_list.go:19-53](), [internal/cmd/mq_list.go:143-150]()
*   **Integration Branches**: Supports complex epic workflows where multiple MRs target a shared integration branch before a final "land" to the main branch. [internal/cmd/mq.go:205-218]()

For details, see [gt done and the Merge Queue](#4.4).

**Sources**: [internal/cmd/done.go:36-57](), [internal/cmd/mq_submit.go:78-113](), [internal/cmd/mq_list.go:19-53]()

---

## System Integration Diagram
This diagram maps the CLI commands to the underlying management logic and data structures.

**Work Management: Command to Logic Mapping**
```mermaid
graph LR
    subgraph "CLI Layer"
        C_Sling["'gt sling'"]
        C_Done["'gt done'"]
        C_MQ["'gt mq'"]
    end

    subgraph "Management Logic (Code Entity Space)"
        S_Exec["'executeSling()'"]
        D_Run["'runDone()'"]
        R_Mgr["'RefineryManager'"]
    end

    subgraph "Persistence (Dolt DB)"
        B_Issue[("Issue Bead")]
        B_Wisp[("Wisp Bead")]
        B_MR[("MR Bead")]
    end

    C_Sling --> S_Exec
    S_Exec --> B_Issue
    S_Exec --> B_Wisp
    
    C_Done --> D_Run
    D_Run --> B_MR
    
    C_MQ --> R_Mgr
    R_Mgr --> B_MR

```
Sources: [internal/cmd/sling_dispatch.go:86-104](), [internal/cmd/done.go:91-118](), [internal/cmd/mq_list.go:19-28]()

---

