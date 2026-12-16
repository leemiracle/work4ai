<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 3 Task Management System · fetched 2026-11-13 -->

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/common/tasks.py](.trellis/scripts/common/tasks.py)
- [.trellis/scripts/common/types.py](.trellis/scripts/common/types.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/common/tasks.py](packages/cli/src/templates/trellis/scripts/common/tasks.py)
- [packages/cli/src/templates/trellis/scripts/common/types.py](packages/cli/src/templates/trellis/scripts/common/types.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)

</details>



The **Task Management System** forms the core coordination layer of Trellis, transforming high-level development goals into well-structured, machine-readable tasks that drive AI agent context and decision-making. It provides a clear task lifecycle, a structured directory layout, metadata schemas, and context injection mechanisms to ensure AI agents—alongside human developers—have all necessary information about the current work state.

---

### The Big Picture: From Natural Language Spec to Task Artifacts

Trellis bridges the gap between "Natural Language Space"—documents like specifications and human-readable requirements—and "Code Entity Space"—structured task files, AI context manifests, and task management scripts. The architecture maintains all decision points and progress as accessible, machine-friendly artifacts to both human and AI participants.

```mermaid
%% Task System Context Flow %%
graph TD
    subgraph NaturalLanguageSpace
        Spec[".trellis/spec/**/*.md"]
        PRD["task_dir/prd.md"]
    end

    subgraph CodeEntitySpace
        TaskJSON[".trellis/tasks/task_dir/task.json"]
        ContextFiles[".trellis/tasks/task_dir/*.jsonl"]
        TaskPy[".trellis/scripts/task.py"]
        TaskStore["common.task_store"]
        TaskContext["common.task_context"]
    end

    Spec -->|Informs| PRD
    PRD -->|Defines| TaskJSON
    TaskPy -->|"cmd_create()"| TaskStore
    TaskStore -->|"write_json()"| TaskJSON
    TaskPy -->|"cmd_add_context()"| TaskContext
    TaskContext -->|"append JSONL entries"| ContextFiles
```

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:7-24]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-16]() [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-20]()

---

### Task Directory Structure

Each task resides in its own directory inside `.trellis/tasks/` during active development, and is moved to `.trellis/tasks/archive/` once completed and archived. The structure is uniform to support tooling and AI workflows:

| File             | Role         | Description                                                                                     |
|------------------|--------------|-------------------------------------------------------------------------------------------------|
| `task.json`      | **State**    | Central metadata file containing task status, assignee, priority, task hierarchy links, etc.    |
| `prd.md`         | **Reqs**     | Product Requirements Document containing the feature goals and specifications                    |
| `implement.jsonl`| **Context**  | JSON Lines file listing code files and context for the Implement agent                           |
| `check.jsonl`    | **Verify**   | JSON Lines file listing files and tests relevant for verification and quality assurance         |

Additional optional files include `design.md`, `implement.md`, `codex-review-output.txt` (code review results), and a `research/` folder for exploratory notes. Subtask relationships are encoded by linking child tasks to parents using commands like `add-subtask`.

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:32-42]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:165-186]() [.trellis/scripts/task.py:6-23]()

---

### The Task Lifecycle

Task state and transitions are centrally managed by the Python `task.py` script leveraging a discrete state machine:

**Key Task States:**

- `planning` — Task being scoped and described.
- `in_progress` — Active development; triggered by `task.py start`.
- `completed` — Marked once development finishes and ready for archive.
- `archived` — Task moved under `.trellis/tasks/archive/` (organized by year-month).

```mermaid
%% Task Lifecycle State Machine and Hooks %%
graph LR
    StartNode["[*]"] --> Created["Created planning"]
    Created --> Active["Active in_progress"]
    Active --> Finished["Finished"]
    Finished --> Archived["Archived archived"]

    subgraph LifecycleHooks
        after_create["after_create"]
        after_start["after_start"]
        after_finish["after_finish"]
    end

    Created -.->|run_task_hooks()| after_create
    Active -.->|run_task_hooks()| after_start
    Finished -.->|run_task_hooks()| after_finish
```

- On `create`, the task initializes with `planning` status and empty curated JSONL context files for sub-agent capable platforms.
- The `start` command records the current Git branch and switches status to `in_progress`.
- The `finish` command clears the active task pointer but does **not** automatically archive the task.
- Archiving via `archive` moves the task and related files into the archive directory, partitioned by month.

For full command reference, state machine details, subtask handling, JSONL protocols, and hooks, see [Task Lifecycle and task.py](#3.1).

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:83-169]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:14-70]() [.trellis/scripts/task.py:6-23]()

---

### Context Injection and Session Tracking

The Task Management System anchors the contextual information AI agents require by:

- Utilizing curated JSON Lines context manifests (`implement.jsonl`, `check.jsonl`, etc.) to enumerate relevant code paths and documents.
- Maintaining an active task pointer per developer session in `.trellis/.runtime/sessions/`; resolved dynamically via `resolve_active_task()`.
- Logging developer sessions and AI interactions in `.trellis/workspace/<developer>/` journals.
- Injecting context into AI agents at runtime using hook scripts such as `inject-subagent-context.py` and `get_context.py`.

```mermaid
%% Context Injection Architecture %%
graph TD
    TaskPy[".trellis/scripts/task.py"]
    SessionFiles[".trellis/.runtime/sessions/session"]
    JSONLContext[".trellis/tasks/task/*.jsonl"]
    WorkspaceJournals[".trellis/workspace/dev/journal.md"]
    Hooks["inject-subagent-context.py & get_context.py"]

    TaskPy --> SessionFiles
    TaskPy --> JSONLContext
    SessionFiles --> Hooks
    JSONLContext --> Hooks
    Hooks --> WorkspaceJournals
```

See [Context Injection and Session Scripts](#3.2) for deep exploration.

Sources:  
[packages/cli/src/templates/trellis/scripts/common/task_context.py:60-121]() [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-137]() [.trellis/scripts/task.py:119-135]()

---

### Workflow State Machine

Trellis uses a single source of truth to represent workflow state stored in the `workflow.md` file.

- Tagged breadcrumb blocks `[workflow-state:STATUS]` encode the current phase with machine-parsable status indicators.
- `workflow_phase.py` reads `workflow.md` and extracts active phases programmatically.
- The state supports filtering by platform to tailor workflow for specific AI environments.
- This state is injected into prompt context every AI turn via hooks.

Details and parsing strategies are covered in [Workflow State Machine](#3.3).

Sources:  
[.trellis/spec/cli/backend/platform-integration.md:1-80]() [packages/cli/src/templates/trellis/scripts/task.py:32-40]()

---

### Session Identity and Isolation

Trellis supports concurrent AI sessions running workflows with isolated environments and runtime session pointers:

```mermaid
%% Session Identity and Isolation Overview %%
graph TD
    subgraph SessionRuntime
        SessionDir[".trellis/.runtime/sessions/"]
        ContextKey["contextKey() Resolution"]
        StalePointers["Stale Pointer Detection"]
    end

    subgraph IsolationMechanisms
        Fallback["Single-Session Fallback"]
        IsolationFixes["Fallback Isolation Fixes"]
    end

    SessionDir --> ContextKey
    ContextKey --> StalePointers
    StalePointers --> Fallback
    Fallback --> IsolationFixes
```

- Context keys identify distinct execution contexts across platforms.
- `.trellis/.runtime/sessions/` tracks active session associations.
- `contextKey()` resolution precedence handles stale pointers and fallback isolation.

For thorough descriptions of session isolation and context key resolution, see [Session Identity and Isolation](#3.4).

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:60-70]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:67-69]() [packages/cli/src/templates/trellis/scripts/task.py:171-178]()

---

This page has provided a concise high-level summary of the Trellis Task Management System, covering:

- Task lifecycle and state transitions
- Directory and file layout in `.trellis/tasks/`
- `task.json` as the single source of truth schema
- Context injection for AI agents via curated JSONL manifests
- Workflow state machine and its role in session context
- Session identity and isolation architecture

For detailed command references, lifecycle hooks, session management scripts, workflow parsing, and pipeline orchestration, please consult these child pages:

- [Task Lifecycle and task.py](#3.1)  
- [Context Injection and Session Scripts](#3.2)  
- [Workflow State Machine](#3.3)  
- [Session Identity and Isolation](#3.4)  

---

**End of Task Management System (Section 3)**

Sources (full list):  
[packages/cli/src/templates/trellis/scripts/task.py:1-189]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190]() [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-197]() [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-137]() [.trellis/scripts/task.py:1-189]() [.trellis/spec/cli/backend/platform-integration.md:1-80]()

---

