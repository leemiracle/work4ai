<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 13 Kanban Task Board · fetched 2026-11-19 -->

# Kanban Task Board

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributors/emails/robertlisowski57@gmail.com](contributors/emails/robertlisowski57@gmail.com)
- [gateway/kanban_watchers.py](gateway/kanban_watchers.py)
- [gateway/kanban_watchers_common.py](gateway/kanban_watchers_common.py)
- [gateway/kanban_watchers_dispatcher.py](gateway/kanban_watchers_dispatcher.py)
- [gateway/kanban_watchers_notifier.py](gateway/kanban_watchers_notifier.py)
- [gateway/profile_routing.py](gateway/profile_routing.py)
- [gateway/wake.py](gateway/wake.py)
- [hermes_cli/kanban.py](hermes_cli/kanban.py)
- [hermes_cli/kanban_db.py](hermes_cli/kanban_db.py)
- [hermes_cli/kanban_db_connect.py](hermes_cli/kanban_db_connect.py)
- [hermes_cli/kanban_db_dispatch.py](hermes_cli/kanban_db_dispatch.py)
- [hermes_cli/kanban_db_notify.py](hermes_cli/kanban_db_notify.py)
- [hermes_cli/kanban_db_workspace.py](hermes_cli/kanban_db_workspace.py)
- [hermes_cli/kanban_diagnostics.py](hermes_cli/kanban_diagnostics.py)
- [hermes_cli/kanban_ops.py](hermes_cli/kanban_ops.py)
- [hermes_cli/kanban_output.py](hermes_cli/kanban_output.py)
- [hermes_cli/kanban_owner_recovery.py](hermes_cli/kanban_owner_recovery.py)
- [hermes_cli/kanban_parser.py](hermes_cli/kanban_parser.py)
- [hermes_cli/kanban_swarm.py](hermes_cli/kanban_swarm.py)
- [hermes_cli/kanban_transfer.py](hermes_cli/kanban_transfer.py)
- [hermes_cli/kanban_workflow.py](hermes_cli/kanban_workflow.py)
- [optional-skills/autonomous-ai-agents/agent-merge-conflict-arbiter/SKILL.md](optional-skills/autonomous-ai-agents/agent-merge-conflict-arbiter/SKILL.md)
- [plugins/kanban/dashboard/dist/index.js](plugins/kanban/dashboard/dist/index.js)
- [plugins/kanban/dashboard/dist/style.css](plugins/kanban/dashboard/dist/style.css)
- [plugins/kanban/dashboard/plugin_api.py](plugins/kanban/dashboard/plugin_api.py)
- [tests/agent/test_safe_worker_policy.py](tests/agent/test_safe_worker_policy.py)
- [tests/agent/test_secret_scope_tier1_migration.py](tests/agent/test_secret_scope_tier1_migration.py)
- [tests/gateway/test_kanban_auto_decompose_secret_scope.py](tests/gateway/test_kanban_auto_decompose_secret_scope.py)
- [tests/gateway/test_kanban_notifier.py](tests/gateway/test_kanban_notifier.py)
- [tests/gateway/test_kanban_notifier_dm_thread_route.py](tests/gateway/test_kanban_notifier_dm_thread_route.py)
- [tests/gateway/test_kanban_notifier_served_apiserver_wake.py](tests/gateway/test_kanban_notifier_served_apiserver_wake.py)
- [tests/gateway/test_kanban_routed_transport.py](tests/gateway/test_kanban_routed_transport.py)
- [tests/gateway/test_managed_worker_unknown_status.py](tests/gateway/test_managed_worker_unknown_status.py)
- [tests/gateway/test_multiplex_pairing_stores.py](tests/gateway/test_multiplex_pairing_stores.py)
- [tests/gateway/test_profile_resolution.py](tests/gateway/test_profile_resolution.py)
- [tests/gateway/test_profile_routing.py](tests/gateway/test_profile_routing.py)
- [tests/gateway/test_wake_during_restart_drain.py](tests/gateway/test_wake_during_restart_drain.py)
- [tests/hermes_cli/test_kanban_block_kinds.py](tests/hermes_cli/test_kanban_block_kinds.py)
- [tests/hermes_cli/test_kanban_cli.py](tests/hermes_cli/test_kanban_cli.py)
- [tests/hermes_cli/test_kanban_complete_live_claim_guard.py](tests/hermes_cli/test_kanban_complete_live_claim_guard.py)
- [tests/hermes_cli/test_kanban_core_functionality.py](tests/hermes_cli/test_kanban_core_functionality.py)
- [tests/hermes_cli/test_kanban_db.py](tests/hermes_cli/test_kanban_db.py)
- [tests/hermes_cli/test_kanban_diagnostics.py](tests/hermes_cli/test_kanban_diagnostics.py)
- [tests/hermes_cli/test_kanban_dispatch_claim_allowlist.py](tests/hermes_cli/test_kanban_dispatch_claim_allowlist.py)
- [tests/hermes_cli/test_kanban_gc_retention.py](tests/hermes_cli/test_kanban_gc_retention.py)
- [tests/hermes_cli/test_kanban_list_undecodable_text.py](tests/hermes_cli/test_kanban_list_undecodable_text.py)
- [tests/hermes_cli/test_kanban_managed_result_pid.py](tests/hermes_cli/test_kanban_managed_result_pid.py)
- [tests/hermes_cli/test_kanban_managed_worker_loss.py](tests/hermes_cli/test_kanban_managed_worker_loss.py)
- [tests/hermes_cli/test_kanban_notify.py](tests/hermes_cli/test_kanban_notify.py)
- [tests/hermes_cli/test_kanban_owner_receipt_reclaim.py](tests/hermes_cli/test_kanban_owner_receipt_reclaim.py)
- [tests/hermes_cli/test_kanban_review_lifecycle.py](tests/hermes_cli/test_kanban_review_lifecycle.py)
- [tests/hermes_cli/test_kanban_review_lifecycle_complete.py](tests/hermes_cli/test_kanban_review_lifecycle_complete.py)
- [tests/hermes_cli/test_kanban_review_surfaces.py](tests/hermes_cli/test_kanban_review_surfaces.py)
- [tests/hermes_cli/test_kanban_swarm.py](tests/hermes_cli/test_kanban_swarm.py)
- [tests/hermes_cli/test_kanban_transfer.py](tests/hermes_cli/test_kanban_transfer.py)
- [tests/hermes_cli/test_kanban_watch_banner.py](tests/hermes_cli/test_kanban_watch_banner.py)
- [tests/hermes_cli/test_kanban_workflow.py](tests/hermes_cli/test_kanban_workflow.py)
- [tests/hermes_cli/test_kanban_worktree_teardown.py](tests/hermes_cli/test_kanban_worktree_teardown.py)
- [tests/plugins/test_kanban_dashboard_plugin.py](tests/plugins/test_kanban_dashboard_plugin.py)
- [tests/plugins/test_kanban_workflow_matrix.py](tests/plugins/test_kanban_workflow_matrix.py)
- [tests/tools/test_kanban_tools.py](tests/tools/test_kanban_tools.py)
- [tests/tools/test_safe_worker_mcp.py](tests/tools/test_safe_worker_mcp.py)
- [tests/tools/test_safe_worker_tools.py](tests/tools/test_safe_worker_tools.py)
- [tools/kanban_tools.py](tools/kanban_tools.py)
- [tools/kanban_tools_schemas.py](tools/kanban_tools_schemas.py)
- [website/docs/user-guide/features/kanban-worker-lanes.md](website/docs/user-guide/features/kanban-worker-lanes.md)
- [website/docs/user-guide/features/kanban.md](website/docs/user-guide/features/kanban.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/kanban-worker-lanes.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/kanban-worker-lanes.md)
- [website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/kanban.md](website/i18n/zh-Hans/docusaurus-plugin-content-docs/current/user-guide/features/kanban.md)

</details>



## Purpose and scope

Hermes Kanban is a durable SQLite-backed system for coordinating tasks across Hermes profiles, agents, and human operators. This page introduces the shared board and its interfaces; detailed schemas, lifecycle behavior, tools, and dashboard features are covered in the child pages. [website/docs/user-guide/features/kanban.md:7-12]()

Sources: [website/docs/user-guide/features/kanban.md:7-12]()

## System Architecture Overview

Kanban’s core is a cross-profile coordination layer backed by SQLite. The default board database is stored under the shared Hermes root as `kanban.db`; additional boards use separate directories under `kanban/boards/<slug>/`. Board resolution supports explicit board selection and environment or profile-level defaults, while dispatched workers are pinned to a board so they cannot see other boards. [hermes_cli/kanban_db.py:1-12]()

The core database is shared by several interfaces: the CLI gives people and scripts task-management commands; agent tools provide structured calls for workers and orchestrators; and the dashboard plugin exposes an API and live event stream. These surfaces use the same database layer, keeping task state consistent across human and agent workflows. [hermes_cli/kanban.py:1-35](), [tools/kanban_tools.py:1-6](), [plugins/kanban/dashboard/plugin_api.py:1-8]()

| System surface | Code entity | Role |
|---|---|---|
| Shared task board | `hermes_cli.kanban_db` | SQLite-backed coordination across profiles and boards. [hermes_cli/kanban_db.py:1-12]() |
| Human and script interface | `hermes kanban` / `kanban_command` | CLI entry point; delegates database work to the Kanban DB layer. [hermes_cli/kanban.py:1-5](), [hermes_cli/kanban.py:137-150]() |
| Agent interface | `tools.kanban_tools` | Structured tool-call surface for workers and orchestrators, gated by worker context or profile toolset. [tools/kanban_tools.py:1-6](), [tools/kanban_tools.py:83-103]() |
| Web interface | `plugins/kanban/dashboard/plugin_api.py` | FastAPI routes that wrap the shared DB layer and provide an event WebSocket. [plugins/kanban/dashboard/plugin_api.py:1-8](), [plugins/kanban/dashboard/plugin_api.py:31-43]() |

Sources: [hermes_cli/kanban_db.py:1-12](), [hermes_cli/kanban.py:1-5](), [hermes_cli/kanban.py:137-150](), [tools/kanban_tools.py:1-6](), [tools/kanban_tools.py:83-103](), [plugins/kanban/dashboard/plugin_api.py:1-8](), [plugins/kanban/dashboard/plugin_api.py:31-43]()

### Conceptual Mapping: Natural Language to Code Entities

This map connects common board concepts to the entities that implement them. The database schema and board isolation are described in `kanban_db.py`; task events and worker-facing tools connect agent activity to persisted task state. [hermes_cli/kanban_db.py:1-12](), [tools/kanban_tools.py:1-6]()

**Diagram: Board concepts and persisted entities**

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Task["Task"]
        Profile["Assigned Hermes profile"]
        Board["Selected board"]
        Discussion["Comments and task events"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        DB["kanban.db"]
        Tasks["tasks"]
        Comments["task_comments"]
        Events["task_events"]
        Runs["task_runs"]
        BoardResolution["board= / HERMES_KANBAN_BOARD / HERMES_KANBAN_DB"]
    end
    Task --> Tasks
    Profile --> Tasks
    Discussion --> Comments
    Discussion --> Events
    Tasks --> DB
    Comments --> DB
    Events --> DB
    Runs --> DB
    Board --> BoardResolution
    BoardResolution --> DB
```

Sources: [hermes_cli/kanban_db.py:1-12]()

### Conceptual Mapping: Task Lifecycle to Functions

At a high level, the workflow moves from task creation and routing to worker execution and a terminal outcome. The database layer owns task state, while the dispatcher manages worker execution and recovery; the agent tool surface offers lifecycle operations to workers. For the detailed lifecycle and CLI behavior, see [Kanban Core and CLI](#13.1). [hermes_cli/kanban_db.py:1-12](), [hermes_cli/kanban_db_dispatch.py:1-5](), [tools/kanban_tools.py:1-6]()

**Diagram: Task coordination mapped to code entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Create["Create a task"]
        Route["Route ready work"]
        Execute["Worker executes task"]
        Finish["Complete or block task"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        CLI["kanban_command"]
        DB["hermes_cli.kanban_db"]
        Dispatcher["hermes_cli.kanban_db_dispatch"]
        Tools["tools.kanban_tools"]
        Worker["HERMES_KANBAN_TASK"]
    end
    Create --> CLI
    CLI --> DB
    Route --> Dispatcher
    Dispatcher --> Worker
    Worker --> Tools
    Tools --> DB
    Execute --> Worker
    Finish --> Tools
```

Sources: [hermes_cli/kanban.py:137-150](), [hermes_cli/kanban_db.py:1-12](), [hermes_cli/kanban_db_dispatch.py:1-5](), [tools/kanban_tools.py:1-6]()

## Core Sub-Topics and Child Pages

This page is an architectural overview. The child pages cover the two cooperating layers: the core and CLI that provide durable task coordination, and the agent and dashboard interfaces that expose that coordination to workers and people.

Sources: [hermes_cli/kanban_db.py:1-12](), [hermes_cli/kanban.py:1-5](), [tools/kanban_tools.py:1-6](), [plugins/kanban/dashboard/plugin_api.py:1-8]()

### 13.1 Kanban Core and CLI

This child page covers the SQLite schema and task operations, including the claim, heartbeat, and completion lifecycle, plus the `hermes kanban` command interface. It also explains notifications and dispatcher recovery behavior. [hermes_cli/kanban_db.py:1-12](), [hermes_cli/kanban.py:1-5](), [hermes_cli/kanban_db_dispatch.py:1-5]()

For details, see [Kanban Core and CLI](#13.1).

Sources: [hermes_cli/kanban_db.py:1-12](), [hermes_cli/kanban.py:1-5](), [hermes_cli/kanban_db_dispatch.py:1-5]()

### 13.2 Kanban Tools and Dashboard

This child page covers the structured `kanban_*` agent interface, the dashboard plugin’s API and event stream, and the coordination skills for multi-agent workflows. The tools are intended for agent calls; humans and scripts can use the CLI or dashboard. [tools/kanban_tools.py:1-6](), [plugins/kanban/dashboard/plugin_api.py:1-8](), [website/docs/user-guide/features/kanban.md:29-36]()

For details, see [Kanban Tools and Dashboard](#13.2).

Sources: [tools/kanban_tools.py:1-6](), [plugins/kanban/dashboard/plugin_api.py:1-8](), [website/docs/user-guide/features/kanban.md:29-36]()

---

The shared database connects worker execution, human operations, and dashboard access around the same task state. The CLI and dashboard serve people and automation, while the structured tool surface lets agents participate directly. [website/docs/user-guide/features/kanban.md:29-36](), [hermes_cli/kanban.py:1-5](), [tools/kanban_tools.py:1-6](), [plugins/kanban/dashboard/plugin_api.py:1-8]()

Sources: [website/docs/user-guide/features/kanban.md:29-36](), [hermes_cli/kanban.py:1-5](), [tools/kanban_tools.py:1-6](), [plugins/kanban/dashboard/plugin_api.py:1-8]()

---

