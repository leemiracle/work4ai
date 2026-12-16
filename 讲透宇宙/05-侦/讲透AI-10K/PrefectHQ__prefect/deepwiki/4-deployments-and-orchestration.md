<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 4 Deployments and Orchestration · fetched 2026-11-19 -->

# Deployments and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/repro.md](.claude/commands/repro.md)
- [docs/v3/concepts/schedules.mdx](docs/v3/concepts/schedules.mdx)
- [docs/v3/how-to-guides/deployments/run-deployments.mdx](docs/v3/how-to-guides/deployments/run-deployments.mdx)
- [schemas/prefect.yaml.schema.json](schemas/prefect.yaml.schema.json)
- [scripts/generate_prefect_yaml_schema.py](scripts/generate_prefect_yaml_schema.py)
- [src/prefect/agent.py](src/prefect/agent.py)
- [src/prefect/cli/_prompts.py](src/prefect/cli/_prompts.py)
- [src/prefect/cli/concurrency_limit.py](src/prefect/cli/concurrency_limit.py)
- [src/prefect/cli/deploy/_actions.py](src/prefect/cli/deploy/_actions.py)
- [src/prefect/cli/deploy/_commands.py](src/prefect/cli/deploy/_commands.py)
- [src/prefect/cli/deploy/_config.py](src/prefect/cli/deploy/_config.py)
- [src/prefect/cli/deploy/_core.py](src/prefect/cli/deploy/_core.py)
- [src/prefect/cli/deploy/_models.py](src/prefect/cli/deploy/_models.py)
- [src/prefect/cli/deploy/_schedules.py](src/prefect/cli/deploy/_schedules.py)
- [src/prefect/cli/deployment.py](src/prefect/cli/deployment.py)
- [src/prefect/cli/dev.py](src/prefect/cli/dev.py)
- [src/prefect/cli/flow_run.py](src/prefect/cli/flow_run.py)
- [src/prefect/cli/task_run.py](src/prefect/cli/task_run.py)
- [src/prefect/deployments/base.py](src/prefect/deployments/base.py)
- [src/prefect/deployments/schedules.py](src/prefect/deployments/schedules.py)
- [src/prefect/exceptions.py](src/prefect/exceptions.py)
- [src/prefect/infrastructure/__init__.py](src/prefect/infrastructure/__init__.py)
- [src/prefect/infrastructure/base.py](src/prefect/infrastructure/base.py)
- [src/prefect/workers/__init__.py](src/prefect/workers/__init__.py)
- [src/prefect/workers/block.py](src/prefect/workers/block.py)
- [src/prefect/workers/cloud.py](src/prefect/workers/cloud.py)
- [tests/cli/deploy/test_deploy_actions.py](tests/cli/deploy/test_deploy_actions.py)
- [tests/cli/deploy/test_deploy_versioning.py](tests/cli/deploy/test_deploy_versioning.py)
- [tests/cli/deploy/test_format_validation_error.py](tests/cli/deploy/test_format_validation_error.py)
- [tests/cli/deploy/test_prefect_yaml_schema.py](tests/cli/deploy/test_prefect_yaml_schema.py)
- [tests/cli/deploy/test_schedule_config.py](tests/cli/deploy/test_schedule_config.py)
- [tests/cli/deployment/test_deployment_cli.py](tests/cli/deployment/test_deployment_cli.py)
- [tests/cli/test_deploy.py](tests/cli/test_deploy.py)
- [tests/cli/test_dev.py](tests/cli/test_dev.py)
- [tests/cli/test_flow_run.py](tests/cli/test_flow_run.py)
- [tests/cli/test_task_run.py](tests/cli/test_task_run.py)
- [tests/deployment/test_base.py](tests/deployment/test_base.py)
- [tests/deployment/test_schedules.py](tests/deployment/test_schedules.py)
- [tests/test-projects/flows/uses_block.py](tests/test-projects/flows/uses_block.py)
- [tests/test_versioning.py](tests/test_versioning.py)

</details>



This document explains how Prefect deployments enable scheduled and remote execution of flows through two orchestration patterns: local execution via `Runner` and distributed execution via `Worker` infrastructure. For information about defining flows and tasks themselves, see [Flows and Tasks](#3.1). For details on the execution engine that runs both approaches, see [Execution Engine and State Management](#3.2).

## Overview

Deployments are server-side representations of flows that package them for production execution. They enable:
- **Scheduled execution** via cron, interval, or rrule schedules [src/prefect/client/schemas/schedules.py:34-36]().
- **Remote triggering** through the API or CLI [src/prefect/cli/deployment.py:84-92]().
- **Event-based automation** through triggers and SLAs [src/prefect/cli/deploy/_triggers.py:23-26]().
- **Infrastructure provisioning** for distributed execution via workers [src/prefect/deployments/base.py:187-197]().

Prefect supports two orchestration architectures:
1. **Local orchestration** using `Runner` — flows execute as subprocesses on the machine running `serve()`.
2. **Distributed orchestration** using `Worker` — flows execute on provisioned infrastructure (Docker, Kubernetes, etc.) defined by Work Pools.

For details on configuration and schedules, see [Deployment Concepts](#4.1).

## Deployment Concepts

### The RunnerDeployment Class

The `RunnerDeployment` class represents a deployment configuration in the local orchestration model. It stores metadata including:
- `name`: deployment identifier.
- `flow_name`: the flow to execute.
- `schedules`: list of schedule objects [src/prefect/client/schemas/objects.py:100-102]().
- `parameters`: default parameter values for flow runs.
- `work_pool_name`: which work pool should execute runs (for distributed execution).
- `entrypoint`: path to the flow code.

Sources: [src/prefect/deployments/runner.py:125-179](), [src/prefect/cli/deploy/_models.py:43-87]()

### Project-Based Deployments

The `prefect deploy` CLI command uses `prefect.yaml` to manage project-level deployment configurations. This file defines:
- **Build steps**: Managing and building Docker images [src/prefect/deployments/base.py:69-74]().
- **Push steps**: Uploading projects to remote locations [src/prefect/deployments/base.py:78-87]().
- **Pull steps**: Instructions for cloning the project in remote execution environments [src/prefect/deployments/base.py:90-99]().

For details on `prefect.yaml` and deployment steps, see [Deployment Concepts](#4.1). For CLI usage, see [Deployment CLI](#4.4).

## Local Orchestration with Runner

The `Runner` is a lightweight polling component designed for local orchestration. It polls the Prefect API for scheduled flow runs and executes them as subprocesses. It can also manage remote code retrieval using `RunnerStorage` [src/prefect/runner/storage.py:72-120]().

### The serve() Pattern

The `serve()` function creates a `Runner` instance and starts the polling loop. It can manage multiple deployments simultaneously.

**Flow: serve() → Runner → Subprocess Execution**

```mermaid
graph TB
    subgraph "Runner_Lifecycle [src/prefect/runner/runner.py]"
        A["serve()"] --> B["Runner.start()"]
        B --> C["_run_scheduled_flow_runs()"]
    end
    
    subgraph "Polling_Mechanism [src/prefect/runner/_scheduled_run_poller.py]"
        C --> D["ScheduledRunPoller.get_scheduled_flow_runs()"]
        D --> E["Filter_by_deployment_ids"]
    end
    
    subgraph "Execution_Logic [src/prefect/runner/_flow_run_executor.py]"
        E --> F["FlowRunExecutor.execute_flow_run()"]
        F --> G["run_process()"]
        G --> H["python_-m_prefect.engine"]
    end
```
Sources: [src/prefect/runner/runner.py:149-227](), [src/prefect/runner/storage.py:101-105]()

For details on polling and subprocess management, see [Runner and Local Orchestration](#4.2).

## Distributed Execution with Workers

Workers provide a way to distribute flow runs across dynamic infrastructure. Unlike the Runner, Workers use **Work Pools** to bridge the gap between the Prefect API and specific infrastructure like Kubernetes or Docker.

### Work Pool Architecture

Work pools define the "how" and "where" of execution. Each work pool has a `base_job_template` that defines the schema for infrastructure configuration [tests/cli/test_deploy.py:188-206]().

**Work Pool → Worker → Infrastructure**

```mermaid
graph LR
    subgraph "Prefect_API_Entities"
        A["WorkPool [src/prefect/client/schemas/objects.py]"]
        B["WorkQueue [src/prefect/client/schemas/objects.py]"]
        C["FlowRun_(Scheduled)"]
    end
    
    subgraph "Worker_Process [src/prefect/workers/base.py]"
        D["BaseWorker.get_scheduled_flow_runs()"]
        E["BaseWorker._submit_run()"]
    end
    
    subgraph "Infrastructure_Provisioning"
        F["JobConfiguration.prepare_for_flow_run()"]
        G["Worker.run()"]
        H["Kubernetes/Docker/Process"]
    end
    
    A --> B
    B --> C
    C -.poll.-> D
    D --> E
    E --> F
    F --> G
    G --> H
```
Sources: [src/prefect/client/schemas/objects.py:33](), [src/prefect/cli/deploy/_core.py:120-150]()

For details on the base worker class and job templates, see [Workers and Work Pools](#4.3).

## Deployment Steps

Deployment steps are YAML representations of Python functions that execute during the deployment lifecycle (build, push, pull).

| Step Type | Common Functions | Purpose |
|-----------|------------------|---------|
| **Build** | `build_docker_image` | Creates environment for execution [src/prefect/cli/deploy/_core.py:163-165]() |
| **Pull** | `git_clone` | Retrieves code from remote VCS [src/prefect/deployments/steps/pull.py:109-118]() |
| **Pull** | `set_working_directory` | Configures execution context [src/prefect/deployments/steps/pull.py:25-41]() |
| **Utility**| `run_shell_script` | Executes arbitrary commands [src/prefect/deployments/steps/utility.py:27]() |

Sources: [src/prefect/deployments/steps/core.py:142-177](), [src/prefect/deployments/steps/pull.py:1-106]()

## Deployment CLI

The `prefect deploy` command is the primary entry point for managing deployments. It supports interactive initialization and configuration via recipes [src/prefect/deployments/base.py:119-145]().

| Command | Purpose |
|---------|---------|
| `deployment` | Manage deployments and deployment schedules [src/prefect/cli/deployment.py:86-92]() |
| `deployment inspect` | View details about a deployment [src/prefect/cli/deployment.py:140-152]() |
| `deployment run` | Create a flow run from a deployment [src/prefect/cli/deploy/_commands.py:1-100]() |
| `deployment schedule` | Manage deployment schedules [src/prefect/cli/deployment.py:94-99]() |
| `flow-run` | Interact with flow runs [src/prefect/cli/flow_run.py:54-60]() |
| `task-run` | Interact with task runs [src/prefect/cli/task_run.py:30-36]() |
| `concurrency-limit` | Manage task-level concurrency limits [src/prefect/cli/concurrency_limit.py:30-36]() |

For a full reference of commands, see [Deployment CLI](#4.4).
Sources: [src/prefect/cli/deployment.py:86-92](), [src/prefect/cli/flow_run.py:54-60](), [src/prefect/cli/task_run.py:30-36](), [src/prefect/cli/concurrency_limit.py:30-36]()

---

