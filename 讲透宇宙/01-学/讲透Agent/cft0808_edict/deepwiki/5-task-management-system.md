<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 5 Task Management System · fetched 2026-11-13 -->

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dashboard/court_discuss.py](dashboard/court_discuss.py)
- [scripts/kanban_update.py](scripts/kanban_update.py)
- [tests/test_e2e_kanban.py](tests/test_e2e_kanban.py)

</details>



The Task Management System provides a centralized, file-based kanban board that tracks all tasks flowing through the Three Departments and Six Ministries. It consists of three primary components: a write-only CLI interface (`kanban_update.py`), an atomic file operation layer (`file_lock.py`), and a single JSON file (`tasks_source.json`) serving as the canonical source of truth for all task state.

This page provides an architectural overview of the task management layer. For detailed CLI command reference, see [Kanban CLI (kanban_update.py)](#5.1). For sanitization rules and validation logic, see [Data Sanitization and Validation](#5.2). For progress tracking and todo management, see [Progress Reporting and Todos](#5.3).

---

## System Architecture

The task management layer enforces strict separation between read and write operations to prevent data corruption in a multi-agent environment.

**Diagram: Task Management System Architecture**

```mermaid
graph TB
    subgraph "Write Interface"
        CLI["scripts/kanban_update.py<br/>7 subcommands:<br/>create, state, flow, done,<br/>block, todo, progress"]
        LOCK["scripts/file_lock.py<br/>atomic_json_read()<br/>atomic_json_update()"]
    end
    
    subgraph "Data Store"
        TASKS["data/tasks_source.json<br/>Array of task objects<br/>Single source of truth"]
    end
    
    subgraph "Read Interface"
        AGENTS["12 AI Agents<br/>Read task state<br/>for decision making"]
        DASHBOARD["Dashboard API<br/>GET /api/live-status<br/>GET /api/task-activity"]
        SYNC["scripts/sync_from_openclaw_runtime.py<br/>Infer state from session logs"]
    end
    
    subgraph "Derived Data"
        REFRESH["scripts/refresh_live_data.py<br/>Aggregate view generator"]
        LIVE["data/live_status.json<br/>Dashboard-optimized format"]
    end
    
    CLI --> LOCK
    LOCK -->|"fcntl.flock()<br/>Read-Modify-Write"| TASKS
    
    TASKS -->|"Direct read"| AGENTS
    TASKS -->|"Direct read"| DASHBOARD
    TASKS -->|"Direct read"| SYNC
    
    CLI -.->|"Debounced trigger<br/>.refresh_pending"| REFRESH
    REFRESH --> LIVE
    DASHBOARD --> LIVE
    
    AGENTS -->|"Execute commands"| CLI
    SYNC -->|"Reconcile state"| CLI
```

Sources: [scripts/kanban_update.py:32-44](), [scripts/kanban_update.py:113-131](), [scripts/file_lock.py:1-100]()

**Key architectural decisions:**

| Design Choice | Rationale |
|---------------|-----------|
| CLI-only writes | Prevents direct JSON manipulation; enforces validation and sanitization |
| Atomic operations | Prevents partial writes and race conditions via `file_lock.py` |
| Debounced refresh | Uses a signal file `.refresh_pending` to prevent process explosion |
| Single JSON file | Simple, version-controllable, easily backed up; no database dependency |
| Permission Policy | Restricts commands (e.g., `create` only for `taizi`) via `AGENT_POLICY` |

Sources: [scripts/kanban_update.py:113-131](), [scripts/kanban_update.py:162-174](), [scripts/file_lock.py:1-100]()

---

## Data Model

### Task Object Schema

Each task in `tasks_source.json` follows this structure. The minimal schema created by `cmd_create()` [scripts/kanban_update.py:532-550]():

```json
{
  "id": "JJC-20260223-012",
  "title": "调研工业数据分析大模型应用方案",
  "official": "中书令",
  "org": "中书省",
  "state": "Zhongshu",
  "now": "已下旨，等待中书省接旨",
  "eta": "-",
  "block": "无",
  "output": "",
  "ac": "",
  "flow_log": [
    {
      "at": "2026-02-23T10:00:00Z",
      "from": "皇上",
      "to": "中书省",
      "remark": "下旨：调研工业数据分析大模型应用方案"
    }
  ],
  "updatedAt": "2026-02-23T10:00:00Z"
}
```

Sources: [scripts/kanban_update.py:532-550]()

### State-to-Organization Mapping

The `STATE_ORG_MAP` dictionary [scripts/kanban_update.py:76-81]() automatically assigns the responsible department when state changes:

| State | Mapped org | Meaning |
|-------|------------|---------|
| `Taizi` | `太子` | Crown Prince triage |
| `Zhongshu` | `中书省` | Planning in progress |
| `Menxia` | `门下省` | Under review |
| `Assigned` | `尚书省` | Dispatch coordination |
| `Doing` | `执行中` | Ministry execution |
| `Done` | `完成` | Task completed |
| `Blocked` | `阻塞` | Awaiting manual intervention |

This mapping is applied automatically by `cmd_state()` [scripts/kanban_update.py:568-605]() and `cmd_create()` [scripts/kanban_update.py:506-554]().

Sources: [scripts/kanban_update.py:76-81](), [scripts/kanban_update.py:568-605]()

---

## CLI Interface Overview

`scripts/kanban_update.py` provides subcommands that cover the complete task lifecycle. All commands operate atomically via `file_lock.py`.

**Diagram: CLI Command Categories and State Transitions**

```mermaid
stateDiagram-v2
    [*] --> create
    
    state "Task Lifecycle" as lifecycle {
        create --> state
        state --> state
        state --> done
        state --> block
        
        create --> flow
        state --> flow
        flow --> flow
        
        create --> progress
        state --> progress
        progress --> progress
        
        create --> todo
        state --> todo
        todo --> todo
    }
    
    done --> [*]
    block --> state
    
    note right of create
        cmd_create()
        Creates task with
        sanitized title
    end note
    
    note right of state
        cmd_state()
        Updates state field
        Validates transitions
    end note
    
    note right of progress
        cmd_progress()
        Updates now + todos
        Appends progress_log
    end note
```

Sources: [scripts/kanban_update.py:506-832]()

**Command summary table:**

| Command | Function | Changes State? | Primary Use |
|---------|----------|----------------|-------------|
| `create` | `cmd_create()` | Yes | Task creation by `taizi` |
| `state` | `cmd_state()` | Yes | State transitions between departments |
| `flow` | `cmd_flow()` | No | Record handoffs in `flow_log` |
| `done` | `cmd_done()` | Yes → `Done` | Mark task complete |
| `block` | `cmd_block()` | Yes → `Blocked` | Flag blockers for manual intervention |
| `todo` | `cmd_todo()` | No | Manage sub-task items |
| `progress` | `cmd_progress()` | No | Real-time execution updates |

Detailed command syntax and examples are documented in [Kanban CLI (kanban_update.py)](#5.1).

---

## Data Sanitization

All user-provided text passes through sanitization pipelines before storage. This prevents LLM-generated artifacts (file paths, metadata tokens, conversation markers) from polluting task titles and remarks.

**Sanitization pipeline** (`_sanitize_text()` [scripts/kanban_update.py:228-251]()):

1. Strip `Conversation` metadata blocks.
2. Strip code blocks (` ``` `).
3. Remove file paths (regex: `/Users/...`, `./...`, etc.).
4. Remove HTTP/HTTPS URLs.
5. Remove command prefixes (`传旨:`, `下旨:`).
6. Collapse whitespace.
7. Truncate to max length (80 for titles, 120 for remarks).

Detailed sanitization rules and examples are documented in [Data Sanitization and Validation](#5.2).

Sources: [scripts/kanban_update.py:228-251](), [scripts/kanban_update.py:293-311]()

---

## Concurrency and File Safety

The system uses `scripts/file_lock.py` to provide atomic file operations in a multi-agent environment where up to 12 agents may attempt concurrent writes.

**Diagram: Atomic Operation Flow**

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1<br/>(zhongshu)"
    participant Agent2 as "Agent 2<br/>(hubu)"
    participant CLI as "kanban_update.py"
    participant Lock as "file_lock.py<br/>atomic_json_update()"
    participant File as "tasks_source.json"
    
    Agent1->>CLI: "state JJC-001 Menxia"
    CLI->>Lock: "atomic_json_update(modifier1)"
    Lock->>File: "fcntl.flock(LOCK_EX)"
    Note over File: File locked
    
    Agent2->>CLI: "progress JJC-002 ..."
    CLI->>Lock: "atomic_json_update(modifier2)"
    Lock->>File: "fcntl.flock(LOCK_EX) - BLOCKED"
    
    Lock->>File: "Read current JSON"
    Lock->>Lock: "Execute modifier1(tasks)"
    Lock->>File: "Write updated JSON"
    Lock->>File: "fcntl.flock(LOCK_UN)"
    Note over File: File unlocked
    
    Lock->>File: "fcntl.flock(LOCK_EX) - ACQUIRED"
    Note over File: File locked
    Lock->>File: "Read current JSON"
    Lock->>Lock: "Execute modifier2(tasks)"
    Lock->>File: "Write updated JSON"
    Lock->>File: "fcntl.flock(LOCK_UN)"
    Note over File: File unlocked
```

Sources: [scripts/file_lock.py:1-100](), [scripts/kanban_update.py:43-44]()

---

## Integration with Agent Workflow

Agents interact with the task management system at specific points in their workflow. The following table shows typical CLI calls for each agent type:

| Agent | Commands Used | Typical Sequence |
|-------|---------------|------------------|
| `taizi` | `create`, `flow` | Create task → Add flow entry |
| `zhongshu` | `state`, `flow`, `progress`, `todo` | Update state to `Menxia` → Log progress |
| `menxia` | `state`, `flow` | Approve (`Assigned`) or Reject (`Zhongshu`) |
| `shangshu` | `state`, `flow`, `progress` | Dispatch to ministries (`Doing`) → Aggregate results |
| Ministries | `progress`, `todo`, `done`, `block` | Report progress → Mark completed |

**Diagram: Agent-to-CLI Interaction Pattern**

```mermaid
graph TB
    subgraph "Agent Decision Logic"
        A1["Read tasks_source.json<br/>Find assigned tasks"]
        A2["Execute skill functions<br/>(local Python)"]
        A3["Decide next action"]
    end
    
    subgraph "CLI Calls"
        C1["kanban_update.py state<br/>(change state)"]
        C2["kanban_update.py progress<br/>(report status)"]
        C3["kanban_update.py flow<br/>(record handoff)"]
        C4["kanban_update.py done/block<br/>(conclude task)"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> C1
    A3 --> C2
    A3 --> C3
    A3 --> C4
    
    C1 & C2 & C3 & C4 -->|"atomic_json_update"| TASKS["tasks_source.json"]
    TASKS -.->|"Next iteration"| A1
```

For detailed agent workflow documentation, see:
- [Taizi (太子) — Crown Prince Triage Agent](#6.2) — Task creation and triage
- [Zhongshu (中书省) — Planning Department](#6.3) — Planning and task decomposition
- [Menxia (门下省) — Review Department](#6.4) — Review and approval
- [Shangshu (尚书省) — Dispatch Department](#6.5) — Ministry dispatch and coordination
- [Six Ministries (六部) — Execution Agents](#6.6) — Execution and completion

Sources: [scripts/kanban_update.py:162-174](), [scripts/kanban_update.py:506-832]()

---

## Related Pages

- **[Kanban CLI (kanban_update.py)](#5.1)** — Complete command reference with syntax and examples
- **[Data Sanitization and Validation](#5.2)** — Detailed sanitization rules and validation logic
- **[Progress Reporting and Todos](#5.3)** — Todo tracking and real-time progress updates
- **[Task Lifecycle and State Machine](#3.2)** — State machine definition and transition rules
- **[Data Sync Architecture](#7.1)** — How `tasks_source.json` flows to dashboard views

Sources: [scripts/kanban_update.py:1-832]()

---

