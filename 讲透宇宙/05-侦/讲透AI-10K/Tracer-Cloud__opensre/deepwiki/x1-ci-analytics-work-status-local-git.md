<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · extra page CI Analytics, Work Status & Local Git · fetched 2026-11-19 -->

# CI Analytics, Work Status & Local Git

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/constants/scheduler.py](config/constants/scheduler.py)
- [docs/platform/cron.mdx](docs/platform/cron.mdx)
- [infrastructure/scheduling/scheduler/cron_expression.py](infrastructure/scheduling/scheduler/cron_expression.py)
- [infrastructure/scheduling/scheduler/previous_runs.py](infrastructure/scheduling/scheduler/previous_runs.py)
- [integrations/github/repair_outcomes.py](integrations/github/repair_outcomes.py)
- [integrations/github/tools/ci_analytics/analysis.py](integrations/github/tools/ci_analytics/analysis.py)
- [integrations/github/tools/ci_analytics/collector.py](integrations/github/tools/ci_analytics/collector.py)
- [integrations/github/tools/ci_analytics/loop.py](integrations/github/tools/ci_analytics/loop.py)
- [integrations/github/tools/ci_analytics/metrics.py](integrations/github/tools/ci_analytics/metrics.py)
- [integrations/github/tools/ci_analytics/models.py](integrations/github/tools/ci_analytics/models.py)
- [integrations/github/tools/ci_analytics/render.py](integrations/github/tools/ci_analytics/render.py)
- [integrations/github/tools/ci_analytics/tool.py](integrations/github/tools/ci_analytics/tool.py)
- [integrations/github/tools/github_cli/runner.py](integrations/github/tools/github_cli/runner.py)
- [integrations/github/tools/work_status.py](integrations/github/tools/work_status.py)
- [integrations/manual_loop_runner.py](integrations/manual_loop_runner.py)
- [integrations/scheduled_outcomes.py](integrations/scheduled_outcomes.py)
- [surfaces/cli/commands/work.py](surfaces/cli/commands/work.py)
- [surfaces/shared/terminal/tables/tables.py](surfaces/shared/terminal/tables/tables.py)
- [tests/cli/test_work_command.py](tests/cli/test_work_command.py)
- [tests/integrations/github/test_ci_analytics_snapshots.py](tests/integrations/github/test_ci_analytics_snapshots.py)
- [tests/integrations/test_manual_loop_runner.py](tests/integrations/test_manual_loop_runner.py)
- [tests/scheduler/test_cron_expression.py](tests/scheduler/test_cron_expression.py)
- [tests/scheduler/test_previous_runs.py](tests/scheduler/test_previous_runs.py)
- [tests/scheduler/test_work_outcomes.py](tests/scheduler/test_work_outcomes.py)
- [tests/shared/terminal/test_command_output_indent.py](tests/shared/terminal/test_command_output_indent.py)
- [tests/tools/test_ci_reliability_loop.py](tests/tools/test_ci_reliability_loop.py)
- [tests/tools/test_github_ci_analytics.py](tests/tools/test_github_ci_analytics.py)
- [tests/tools/test_github_cli.py](tests/tools/test_github_cli.py)
- [tests/tools/test_github_workflow_tools.py](tests/tools/test_github_workflow_tools.py)
- [tests/tools/test_scheduled_loops.py](tests/tools/test_scheduled_loops.py)
- [tests/tools/test_work_items_tools.py](tests/tools/test_work_items_tools.py)
- [tools/system/scheduled_loops/tool.py](tools/system/scheduled_loops/tool.py)
- [tools/system/work_items/tool.py](tools/system/work_items/tool.py)

</details>



This leaf page documents Section 3.6.2 of the OpenSRE codebase, covering the GitHub CI reliability analytics pipeline (`analyze_github_ci_reliability`), recurring CI health scans, pull-request sweep runners, structured work outcomes, durable work items, and local git operations alongside the `github_cli` execution runner.

---

## 1. CI Reliability Analytics Pipeline (`analyze_github_ci_reliability`)

The `analyze_github_ci_reliability` tool provides read-only KPIs, failure classification, and developer blocked-time metrics for a specified GitHub repository over a configurable sliding window (defaulting to 30 days) [integrations/github/tools/ci_analytics/tool.py:1-73]().

### Core Subsystems and Data Flow

The analytics engine is structured into distinct modular components under `integrations/github/tools/ci_analytics/`:
- **Collector (`collector.py`)**: Queries GitHub Actions workflow runs and pull requests via the REST client, parsing timestamps, attempts, durations, and head SHAs [tests/tools/test_github_ci_analytics.py:21-35]().
- **Analysis & Metrics (`analysis.py`, `metrics.py`)**: Computes branch red-hours, union outage times, and classifies workflow failures into reliability faults versus upstream source issues [tests/tools/test_github_ci_analytics.py:22-29]().
- **Failure Classification (`failure.py`)**: Differentiates infrastructure/CI agent failures from code-level test failures by tracking whether commits recovered on the same SHA or required new code pushes [integrations/github/tools/ci_analytics/tool.py:37-40]().
- **Rendering (`render.py`)**: Formats markdown reports, comparison figures, peer benchmarks, and key results payloads [integrations/github/tools/ci_analytics/tool.py:50-58]().
- **Snapshots (`snapshots.py`)**: Persists JSON snapshots of computed reports to disk (`snapshot_root()`) to support instantaneous read-only retrieval without querying GitHub API limits [integrations/github/tools/ci_analytics/tool.py:59-65]().

```mermaid
graph TD
    User["User / Agent Turn"] -->|Call| Tool["analyze_github_ci_reliability()"]
    Tool -->|Read Token & Scope| TokenCheck["resolved_github_rest_token()"]
    TokenCheck -->|Fetch Live Runs| Collector["collect_runs()"]
    Collector -->|Workflow Runs & PRs| Analyzer["analyze_repository()"]
    Analyzer -->|Classify Failures| Metrics["compute_report() / classify_failures()"]
    Metrics -->|Generate Output| Render["render_markdown()"]
    Analyzer -->|Persist State| Snapshot["write_snapshot()"]
    Render -->|Return Text & Evidence| User

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Tool,Analyzer,Collector,Metrics,Render,Snapshot default;
```
*Figure 1: Data flow bridging natural language invocation to `analyze_github_ci_reliability` internal Python functions.*

### Prefetching and Snapshot Resolution
To minimize latency during interactive agent turns, `prefetch_ci_analysis()` runs asynchronous background fetches using cached tokens from `resolved_integrations` [integrations/github/tools/ci_analytics/tool.py:95-123](). If a fresh snapshot exists on disk, `report_text_from_snapshot()` bypasses network calls entirely, returning cached markdown reports [integrations/github/tools/ci_analytics/tool.py:173-187]().

Sources:
- `integrations/github/tools/ci_analytics/tool.py:1-187`
- `tests/tools/test_github_ci_analytics.py:1-39`

---

## 2. CI Reliability Loop & Health Scan

OpenSRE supports recurring automated checks through cron-driven manual loops configured for repository-scoped CI health scans [integrations/github/tools/ci_analytics/loop.py:1-45]().

### Scheduled CI Reliability Loops

The reliability loop is created via `schedule_ci_reliability_loop()`, which ensures idempotency by checking existing tasks in the scheduler store [integrations/github/tools/ci_analytics/loop.py:94-143](). 

- **Delivery Pinned**: Deliveries are strictly bound to `Provider.INTERACTIVE_SHELL` (or local storage channels) to prevent accidental posting to public chat channels [integrations/github/tools/ci_analytics/loop.py:46-110]().
- **Deterministic Builder**: Unlike standard LLM chat turns, scheduled report loops can invoke `build_report()` directly without executing model turns, ensuring reliable formatting and verifiable figures [integrations/github/tools/ci_analytics/loop.py:146-184]().

```bash
# Add a read-only CI health scan for a repository
opensre cron add --kind recurring_skill --skill reporting-github-ci-failures \
  --cron "0 8 * * mon-fri" --tz Europe/London --provider slack --owner Tracer-Cloud --repo opensre --branch main
```
[docs/platform/cron.mdx:44-48]()

Sources:
- `integrations/github/tools/ci_analytics/loop.py:1-184`
- `tests/tools/test_ci_reliability_loop.py:1-172`
- `docs/platform/cron.mdx:40-49`

---

## 3. PR Sweep Runner & Scheduled Outcomes

Scheduled agent loops and pull-request sweep runners utilize `ScheduledOutcomes` to track structured work verification across tool execution turns [integrations/scheduled_outcomes.py:1-40]().

### Execution Outcomes and State Machine

When tools execute during a scheduled tick, their execution results and payload data are intercepted by `ScheduledOutcomes.observe()` [integrations/scheduled_outcomes.py:41-60](). The `ScheduledOutcomes.report()` method evaluates final turn results and classifies the outcome [integrations/scheduled_outcomes.py:61-136]():

```mermaid
graph TD
    TaskExec["execute_task()"] --> RunLoop["run_manual_prompt_loop()"]
    RunLoop --> ToolCall["execute_tool_calls()"]
    ToolCall --> Observe["ScheduledOutcomes.observe()"]
    Observe --> CheckOutcome{"Has WorkOutcome?"}
    CheckOutcome -->|Yes| ParseModel["WorkOutcome.model_validate()"]
    CheckOutcome -->|No| CheckError["Check Tool Error / Remote Write"]
    ParseModel --> BuildReport["ScheduledOutcomes.report()"]
    CheckError --> BuildReport
    BuildReport --> TaskReport["TaskReport & Schedule Status"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class TaskExec,RunLoop,ToolCall,Observe,ParseModel,BuildReport,TaskReport default;
```
*Figure 2: Execution pipeline mapping task scheduling, tool observation, and outcome reporting.*

### Unrepairable Targets & Schedule Pausing
Certain error kinds (such as `unsupported_pr_branch`, `pr_not_open`, and `merge_decision_required`) are categorized under `NON_RETRYABLE_WORK_ERROR_KINDS` [config/constants/scheduler.py:33-35]() in `config/constants/scheduler.py`. When encountered in a bound target loop, `ScheduledOutcomes` pauses the schedule automatically (`stop_schedule = True`) to prevent infinite retry loops on permanently blocked PRs [integrations/scheduled_outcomes.py:87-89, 134-136](). In unbound sweeps, such targets are skipped while maintaining the schedule for other healthy PRs [tests/scheduler/test_work_outcomes.py:29-36]().

Sources:
- `config/constants/scheduler.py:1-58`
- `integrations/manual_loop_runner.py:1-151`
- `integrations/scheduled_outcomes.py:1-139`
- `tests/integrations/test_manual_loop_runner.py:1-169`
- `tests/scheduler/test_work_outcomes.py:1-177`

---

## 4. Work Status & Durable Work Items

The work items subsystem (`tools/system/work_items/` and `integrations/github/work_status.py`) bridges GitHub issue tracking with internal durable engineering task management [integrations/github/tools/work_status.py:1-50]().

### Issue Normalization & Classification
`list_github_work_items` queries GitHub repository issues and categorizes them into actionable work statuses [integrations/github/tools/work_status.py:147-194]():

| Work Status | Criteria | Description |
| :--- | :--- | :--- |
| `taken` | Assignees present | Issues assigned to developers or agents. |
| `up_for_grabs` | No assignees + matching labels (`help wanted`, `good first issue`, `agent-ready`) | Open issues available for pickup. |
| `unassigned` | No assignees + no help labels | Unclaimed backlog issues. |

[integrations/github/tools/work_status.py:77-97]()

### Durable Task Management (`work_task_add`)
The `work_task_add` agent tool allows creating durable human tasks, todos, and timed reminders [tools/system/work_items/tool.py:64-150](). It supports priority assignment, due dates, and channel fan-out delivery targeting via `channel_targets` [tools/system/work_items/tool.py:94-132]().

Sources:
- `integrations/github/tools/work_status.py:1-194`
- `tools/system/work_items/tool.py:1-179`

---

## 5. Local Git Operations & `github_cli` Runner

OpenSRE provides git repository awareness and CLI integration primitives to inspect local workspaces and execute GitHub CLI (`gh`) commands securely [integrations/github/repo_scope.py]().

- **Repository Scope Detection**: `detect_git_remote_repo_scope()` automatically identifies repository owners and names from local `.git` remote configurations [integrations/github/tools/ci_analytics/tool.py:29]().
- **CLI Runner**: The `github_cli` tool executes gh subcommands within sandboxed environment parameters, capturing structured JSON payloads or reporting execution errors safely [tests/scheduler/test_work_outcomes.py:103-106]().

Sources:
- `integrations/github/tools/work_status.py:1-31`
- `tests/scheduler/test_work_outcomes.py:103-106`

---

