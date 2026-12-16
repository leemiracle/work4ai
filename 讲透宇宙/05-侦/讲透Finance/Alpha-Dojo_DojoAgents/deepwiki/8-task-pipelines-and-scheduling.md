<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 8 Task Pipelines and Scheduling · fetched 2026-11-12 -->

# Task Pipelines and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/cli/main.py](dojoagents/cli/main.py)
- [dojoagents/cli/tasks.py](dojoagents/cli/tasks.py)
- [dojoagents/cli/tasks_client.py](dojoagents/cli/tasks_client.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/agent_runs.py](dojoagents/dashboard/agent_runs.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_agent_run_manager.py](tests/test_agent_run_manager.py)
- [tests/test_cli_tasks.py](tests/test_cli_tasks.py)
- [tests/test_cli_tasks_client.py](tests/test_cli_tasks_client.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The **Task Pipelines and Scheduling** system provides the automation layer for DojoAgents. It allows the system to transition from a reactive chat assistant to a proactive agent capable of executing multi-step workflows (pipelines) and recurring background operations (jobs). This system manages the lifecycle of complex tasks, ensures output data integrity through schema validation, and integrates with `APScheduler` for time-based triggers.

## Pipeline Architecture

The pipeline system is designed to handle sequences of tasks that require specific inputs and produce validated artifacts. The `Runtime` class [dojoagents/agent/runtime.py:115-145]() initializes the core components when `config.tasks.enabled` is true.

### Key Components

| Component | Code Entity | Responsibility |
|:---|:---|:---|
| **Prompt Manager** | `TaskPromptManager` | Discovers and loads task definitions and pipeline templates from YAML/Markdown files in `task_dirs` and `pipeline_dirs`. |
| **Activator** | `TaskActivator` | Manages the instantiation of `ActiveTask` objects and tracks their state within a specific session root. |
| **Pipeline Runner** | `PipelineRunner` | Orchestrates the progression of multiple tasks, handling dependencies and state transitions. |
| **Output Validator** | `TaskOutputValidator` | Enforces data contracts by validating task results against defined JSON schemas. |
| **Command Router** | `CommandRouter` | Interprets user or system commands (e.g., `/pipeline daily-market-events`) to trigger specific automation. |

### Pipeline Execution Flow

The following diagram illustrates how a pipeline request moves from the CLI or Dashboard through the code entities to execution.

**Natural Language to Pipeline Execution Bridge**
```mermaid
graph TD
    User["User / Cron Trigger"] -- "/pipeline {id} {date}" --> CR["CommandRouter [dojoagents/tasks/command_router.py]"]
    CR -- "resolve" --> TPM["TaskPromptManager [dojoagents/tasks/manager.py]"]
    CR -- "activate" --> TA["TaskActivator [dojoagents/tasks/activator.py]"]
    
    TA -- "creates" --> PR["PipelineRunner [dojoagents/tasks/pipeline.py]"]
    PR -- "loop: maybe_advance()" --> AL["AgentLoop [dojoagents/agent/loop.py]"]
    
    AL -- "produces result" --> TOV["TaskOutputValidator [dojoagents/tasks/schema_validator.py]"]
    TOV -- "validate JSON" --> Artifacts["Task Artifact Store (~/.dojo/tasks/outputs)"]
    
    subgraph "Code Entity Space"
        CR
        TPM
        TA
        PR
        TOV
    end
```
Sources: [dojoagents/agent/runtime.py:115-145](), [dojoagents/cli/tasks.py:151-156]()

## Pipeline Execution Modes

DojoAgents supports two primary execution paths for pipelines, controlled via the CLI `dojoagents tasks run` command [dojoagents/cli/tasks.py:17-28]().

1.  **Local Execution (`--local`)**: The pipeline runs directly within the CLI process using a locally initialized `Runtime`. This is useful for CI/CD or local development.
2.  **Remote Execution**: The CLI acts as a client (`tasks_client.py`) that submits a run request to a running `dojoagents dashboard` instance via `POST /api/chat/runs` [dojoagents/cli/tasks_client.py:68-94]().

For a deep dive into state management, artifact specs, and the `maybe_advance()` logic, see **[Pipeline Execution](#8.1)**.

## Scheduled Jobs

Periodic maintenance and data refresh tasks are managed by an `APScheduler` integration. The configuration is defined in `SchedulerConfig` [dojoagents/config/models.py:90-94](), and job definitions are persisted in a YAML-based `JobStore` [dojoagents/cron/jobs.py:20]().

### Built-in Financial Jobs
The system includes several pre-configured jobs to maintain the dashboard's financial data integrity:
*   **Constituent Kline Refresh**: Periodically polls and updates candlestick data for sector constituents [dojoagents/dashboard/server.py:32-33]().
*   **Sector Precompute**: A daily job (or manual CLI command `precompute-sector`) that calculates metrics like market cap and sector returns [dojoagents/cli/main.py:82-85]().

**Scheduling Entity Map**
```mermaid
graph LR
    Config["SchedulerConfig [agents.yaml]"] --> JS["JobStore [~/.dojo/agents/jobs.yaml]"]
    JS --> APS["APScheduler Instance"]
    APS --> MKR["market_refresh_jobs [dojoagents/dashboard/services/market_refresh_jobs.py]"]
    APS --> PS["precompute-sector [dojoagents/cli/main.py]"]
    
    Dashboard["Dashboard API"] -- "GET /api/jobs" --> JS
```
Sources: [dojoagents/config/models.py:90-94](), [dojoagents/agent/runtime.py:40](), [dojoagents/dashboard/server.py:32-33]()

For details on configuring cron expressions and managing job persistence, see **[Scheduled Jobs](#8.2)**.

## Task and Output Security

The task system respects the `SandboxPolicy` defined in the configuration [dojoagents/agent/runtime.py:103-109](). Tools used within pipelines, such as `write_session_file` and `read_session_output`, are restricted to specific `allowed_roots` and `task_output_root` directories [dojoagents/agent/runtime.py:153-166](). This ensures that automated pipelines cannot read or write sensitive files outside of their designated workspace.

Sources: [dojoagents/agent/runtime.py:103-109](), [dojoagents/agent/runtime.py:153-166]()

---

