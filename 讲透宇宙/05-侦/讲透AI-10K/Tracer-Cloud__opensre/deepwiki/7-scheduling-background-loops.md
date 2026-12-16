<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 7 Scheduling & Background Loops · fetched 2026-11-19 -->

# Scheduling & Background Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/scheduler.py](config/constants/scheduler.py)
- [docs/platform/cron.mdx](docs/platform/cron.mdx)
- [infrastructure/scheduling/scheduler/loop_constants.py](infrastructure/scheduling/scheduler/loop_constants.py)
- [infrastructure/scheduling/scheduler/loop_prompt.py](infrastructure/scheduling/scheduler/loop_prompt.py)
- [infrastructure/scheduling/scheduler/loops.py](infrastructure/scheduling/scheduler/loops.py)
- [infrastructure/scheduling/scheduler/previous_runs.py](infrastructure/scheduling/scheduler/previous_runs.py)
- [infrastructure/scheduling/scheduler/runner.py](infrastructure/scheduling/scheduler/runner.py)
- [infrastructure/scheduling/scheduler/storage/__init__.py](infrastructure/scheduling/scheduler/storage/__init__.py)
- [infrastructure/scheduling/scheduler/storage/run_store.py](infrastructure/scheduling/scheduler/storage/run_store.py)
- [infrastructure/scheduling/scheduler/storage/task_store.py](infrastructure/scheduling/scheduler/storage/task_store.py)
- [infrastructure/scheduling/scheduler/types.py](infrastructure/scheduling/scheduler/types.py)
- [integrations/github/repair_outcomes.py](integrations/github/repair_outcomes.py)
- [integrations/github/tools/work_status.py](integrations/github/tools/work_status.py)
- [integrations/manual_loop_runner.py](integrations/manual_loop_runner.py)
- [integrations/scheduled_outcomes.py](integrations/scheduled_outcomes.py)
- [surfaces/cli/commands/cron.py](surfaces/cli/commands/cron.py)
- [tests/cli/test_cron_command.py](tests/cli/test_cron_command.py)
- [tests/integrations/test_manual_loop_runner.py](tests/integrations/test_manual_loop_runner.py)
- [tests/scheduler/test_cron_rate_limit.py](tests/scheduler/test_cron_rate_limit.py)
- [tests/scheduler/test_executor.py](tests/scheduler/test_executor.py)
- [tests/scheduler/test_previous_runs.py](tests/scheduler/test_previous_runs.py)
- [tests/scheduler/test_run_store.py](tests/scheduler/test_run_store.py)
- [tests/scheduler/test_runner.py](tests/scheduler/test_runner.py)
- [tests/scheduler/test_task_store.py](tests/scheduler/test_task_store.py)
- [tests/scheduler/test_types.py](tests/scheduler/test_types.py)
- [tests/scheduler/test_work_outcomes.py](tests/scheduler/test_work_outcomes.py)
- [tests/tools/test_github_workflow_tools.py](tests/tools/test_github_workflow_tools.py)

</details>



## Purpose & Scope

The scheduling subsystem in OpenSRE automates recurring operations, cron-driven reports, agent loops, and background tasks. It coordinates time-based execution through APScheduler-backed runners, maintains task persistence via JSON task stores and SQLite run history, and delivers generated insights and repair actions across multiple messaging providers (Telegram, Slack, Discord, Rocket.Chat, and the interactive shell).

This parent page provides a high-level architectural overview of the scheduling subsystem. For deep technical details, refer to the child pages:
- [Scheduler Engine & Storage](#7.1)
- [Loops, Recurring Skills & Outcomes](#7.2)

Sources: [surfaces/cli/commands/cron.py:1-40](), [infrastructure/scheduling/scheduler/runner.py:1-65]()

---

## Architecture & Big Picture

The scheduling subsystem bridges background triggers with the OpenSRE agent harness and messaging integration layers. Tasks are managed via the CLI (`opensre cron`) or defined programmatically, stored durably, and dispatched by a blocking runner that coordinates worker concurrency and fenced execution leases.

```mermaid
graph TD
    sub5["Surfaces"]
    sub5 -->|"opensre cron add"| A["surfaces/cli/commands/cron.py"]
    
    sub1["Storage Layer"]
    A -->|"Persists"| B["infrastructure/scheduling/scheduler/storage/task_store.py"]
    A -->|"Persists"| C["infrastructure/scheduling/scheduler/storage/run_store.py"]

    sub2["Execution Engine"]
    D["infrastructure/scheduling/scheduler/runner.py"] -->|"Triggers via APScheduler"| E["infrastructure/scheduling/scheduler/executor.py"]
    B -->|"Loads Tasks"| D
    C -->|"Claims Runs"| E

    sub3["Runner & Integration"]
    E -->|"Executes"| F["integrations/manual_loop_runner.py"]
    E -->|"Delivers"| G["infrastructure/scheduling/scheduler/delivery_bundle.py"]

    Sources: surfaces/cli/commands/cron.py:87-113, infrastructure/scheduling/scheduler/runner.py:1-64, infrastructure/scheduling/scheduler/storage/run_store.py:1-35
```
Sources: [surfaces/cli/commands/cron.py:87-113](), [infrastructure/scheduling/scheduler/runner.py:1-64](), [infrastructure/scheduling/scheduler/storage/run_store.py:1-35]()

---

## 7.1. Scheduler Engine & Storage

The scheduler engine utilizes an APScheduler-backed blocking runner to evaluate cron expressions and time triggers. It handles process reloads, task re-syncing, claim leases with fencing tokens, and execution concurrency limits.

For complete technical specifications—including SQLite run history mechanics, JSON task stores, rate limiting, and core data types (`ScheduledTask`, `TaskKind`, `Provider`, `TaskRun`)—see [Scheduler Engine & Storage](#7.1).

Sources: [infrastructure/scheduling/scheduler/runner.py:1-170](), [infrastructure/scheduling/scheduler/storage/run_store.py:71-100]()

---

## 7.2. Loops, Recurring Skills & Outcomes

Background loops execute recurring instructions or workflows (`manual_loop`, `recurring_skill`, `github_pr_sweep`, etc.) without requiring interactive user sessions. They process templates (`pr-ci`, `main-ci`, `code-scanning`, `merge-conflicts`), maintain history contexts, record repair outcomes, and queue deliveries.

```mermaid
graph TD
    sub4["Execution Dispatch"]
    H["infrastructure/scheduling/scheduler/executor.py"] -->|"Dispatches manual loop"| I["integrations/manual_loop_runner.py"]
    
    sub6["Work & Outcomes"]
    I -->|"Scores run"| J["integrations/scheduled_outcomes.py"]
    I -->|"Reads history"| K["infrastructure/scheduling/scheduler/previous_runs.py"]
    
    sub7["Delivery Routing"]
    J -->|"Proposes delivery"| L["infrastructure/scheduling/scheduler/delivery_bundle.py"]

    Sources: infrastructure/scheduling/scheduler/executor.py:31-40, integrations/manual_loop_runner.py:1-35, integrations/scheduled_outcomes.py:1-25
```
Sources: [infrastructure/scheduling/scheduler/executor.py:31-40](), [integrations/manual_loop_runner.py:1-35](), [integrations/scheduled_outcomes.py:1-25]()

For details on manual loop execution, loop templates, repair outcomes, pending delivery offers, and sweep loops (such as the GitHub PR sweep and Sentry morning digest), see [Loops, Recurring Skills & Outcomes](#7.2).

Sources: [integrations/manual_loop_runner.py:1-120](), [docs/platform/cron.mdx:1-131]()

---

