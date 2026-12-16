<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 13 Executor System · fetched 2026-11-19 -->

# Executor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/docs/core-concepts/executor/local.rst](airflow-core/docs/core-concepts/executor/local.rst)
- [airflow-core/src/airflow/api_fastapi/execution_api/datamodels/callback.py](airflow-core/src/airflow/api_fastapi/execution_api/datamodels/callback.py)
- [airflow-core/src/airflow/api_fastapi/execution_api/routes/callbacks.py](airflow-core/src/airflow/api_fastapi/execution_api/routes/callbacks.py)
- [airflow-core/src/airflow/api_fastapi/execution_api/versions/v2027_02_28.py](airflow-core/src/airflow/api_fastapi/execution_api/versions/v2027_02_28.py)
- [airflow-core/src/airflow/executors/base_executor.py](airflow-core/src/airflow/executors/base_executor.py)
- [airflow-core/src/airflow/executors/local_executor.py](airflow-core/src/airflow/executors/local_executor.py)
- [airflow-core/src/airflow/executors/workloads/types.py](airflow-core/src/airflow/executors/workloads/types.py)
- [airflow-core/tests/unit/api_fastapi/execution_api/versions/head/test_callbacks.py](airflow-core/tests/unit/api_fastapi/execution_api/versions/head/test_callbacks.py)
- [airflow-core/tests/unit/api_fastapi/execution_api/versions/v2027_02_28/test_callbacks.py](airflow-core/tests/unit/api_fastapi/execution_api/versions/v2027_02_28/test_callbacks.py)
- [airflow-core/tests/unit/executors/test_base_executor.py](airflow-core/tests/unit/executors/test_base_executor.py)
- [airflow-core/tests/unit/executors/test_local_executor.py](airflow-core/tests/unit/executors/test_local_executor.py)
- [airflow-core/tests/unit/executors/test_local_executor_check_workers.py](airflow-core/tests/unit/executors/test_local_executor_check_workers.py)
- [task-sdk/src/airflow/sdk/execution_time/callback_supervisor.py](task-sdk/src/airflow/sdk/execution_time/callback_supervisor.py)
- [task-sdk/tests/task_sdk/execution_time/test_callback_supervisor.py](task-sdk/tests/task_sdk/execution_time/test_callback_supervisor.py)

</details>



The Executor System in Apache Airflow governs how and where tasks are executed within a workflow. It provides a modular architecture enabling the use of various execution backends tailored for different deployment environments and scalability requirements. This page offers a high-level overview of Airflow's core executor system, spotlighting the base interface and principal executor implementations.

Detailed technical coverage and implementation specifics for each executor are available on their respective child pages:
- [BaseExecutor and LocalExecutor](#13.1) — Document the BaseExecutor interface, task queuing contract, heartbeat mechanism, and LocalExecutor implementation. Covers the executor_loader and multi-executor configuration.
- [CeleryExecutor](#13.2) — Document CeleryExecutor architecture, worker management, Flower monitoring, and the celery_command CLI. Covers default_celery configuration and integration with Redis/RabbitMQ brokers.
- [KubernetesExecutor and EdgeExecutor](#13.3) — Document KubernetesExecutor pod lifecycle, pod_generator, kubernetes_executor_utils, the KubernetesPodOperator, and the EdgeExecutor for distributed remote workers. Covers the edge3 provider architecture.

---

## Executor Architecture Overview

At the core of Airflow's execution model is the `BaseExecutor` class, which establishes the standard interface and contract that all executors must follow. This base class defines key executor lifecycle methods such as task queuing (`queue_workload()`), start/stop (`start()`/`end()`), heartbeat monitoring (`heartbeat()`), and task state reporting, maintaining an internal event buffer to track running tasks and slot usage [airflow-core/src/airflow/executors/base_executor.py:165-263]().

Executors are dynamically loaded and managed by the `ExecutorLoader`, which parses Airflow configuration to instantiate the appropriate executor implementations per team or globally.

Sources: [airflow-core/src/airflow/executors/base_executor.py:165-263]()

### Executor Configuration and Instantiation

Executor selection primarily occurs via Airflow configuration in the `[core]` section under `executor` or for multi-team setup under `executors`. Team-aware configurations allow routing specific DAGs’ task execution to different executors, supporting workload isolation and scaling flexibility. The `ExecutorConf` class facilitates fetching team-scoped configuration values [airflow-core/src/airflow/executors/base_executor.py:128-163]().

#### Executor Loading Workflow Diagram
```mermaid
graph TD
    A["SchedulerStart"] --> B["ReadAirflowConfig"]
    B --> C["ParseCoreExecutorConfig"]
    C --> D["ExecutorLoader._get_executor_names()"]
    D --> E["ListExecutorName"]
    E --> F["ExecutorLoader.get_executor_by_name()"]
    F --> G["import_string()"]
    G --> H["InstantiateBaseExecutorSubclass"]
```
Sources: [airflow-core/src/airflow/executors/base_executor.py:128-263]()

---

### Multi-Executor Support

Airflow supports multi-executor configurations to enable distinct executors per team or workload type. Using a semi-colon separated syntax, multiple executors can be declared with optional team prefixes. The `ExecutorLoader` maintains mappings from team name to executor instances for proper routing.

#### Multi-Executor Configuration Diagram
```mermaid
graph TD
    A["AirflowCfgExecutors"] --> B["ExecutorLoader._get_team_executor_configs()"]
    B --> C["ListTeamExecutorConfigs"]
    C --> D["ExecutorNameTeamMapping"]
    H["Scheduler"] --> I["DetermineTaskTeam"]
    I --> J["RouteToBaseExecutorInstance"]
```
Sources: [airflow-core/src/airflow/executors/base_executor.py:165-263]()

---

## BaseExecutor and LocalExecutor

`BaseExecutor` defines the foundational abstract interface and contract for all executors, managing task queuing, event buffers, and lifecycle states [airflow-core/src/airflow/executors/base_executor.py:165-263](). `LocalExecutor` implements local parallel task execution using Python's `multiprocessing` library, managing worker processes via `activity_queue` and `result_queue` [airflow-core/src/airflow/executors/local_executor.py:121-144]().

For details, see [BaseExecutor and LocalExecutor](#13.1).

Sources: [airflow-core/src/airflow/executors/base_executor.py:165-263](), [airflow-core/src/airflow/executors/local_executor.py:121-144]()

---

## CeleryExecutor

`CeleryExecutor` distributes task execution across a pool of remote Celery worker nodes managed via message brokers like Redis or RabbitMQ. Tasks are serialized and dispatched asynchronously, and task states are efficiently reconciled through backend polling.

For detailed architecture and configuration, see [CeleryExecutor](#13.2).

Sources: [airflow-core/src/airflow/executors/base_executor.py:165-263]()

---

## KubernetesExecutor and EdgeExecutor

`KubernetesExecutor` runs each Airflow task instance in its own dedicated Kubernetes Pod, ensuring resource isolation and elastic scaling. `EdgeExecutor` extends task execution to distributed remote or edge environments using the edge3 provider architecture.

For comprehensive details on Kubernetes and Edge executors, see [KubernetesExecutor and EdgeExecutor](#13.3).

Sources: [airflow-core/src/airflow/executors/base_executor.py:165-263]()

---

# Summary

| Executor Type       | Description           | Usage Scenario      | Key Code Entities                                              |
| :------------------ | :-------------------- | :------------------ | :-------------------------------------------------------------|
| `BaseExecutor`      | Abstract interface    | Framework foundation| [airflow-core/src/airflow/executors/base_executor.py:165-263]() |
| `LocalExecutor`     | Local multiprocessing | Development / Small loads | [airflow-core/src/airflow/executors/local_executor.py:120-144]() |
| `CeleryExecutor`    | Distributed workers   | Scalable production | `airflow.providers.celery.executors.celery_executor.CeleryExecutor` |
| `KubernetesExecutor`| Pod-per-task          | Kubernetes native   | `airflow.providers.cncf.kubernetes.executors.kubernetes_executor.KubernetesExecutor` |
| `EdgeExecutor`      | Remote edge workers   | IoT / Hybrid cloud  | `airflow.providers.edge.executors.edge_executor.EdgeExecutor` |

---

# Code-Entity to Executor Mapping Diagrams

### Overview: Natural Language Executors to Code Entities
```mermaid
graph LR
    NL_BaseExecutor["BaseExecutorInterface"] --- Code_BaseExecutor["BaseExecutor\n[airflow-core/src/airflow/executors/base_executor.py]"]
    NL_LocalExecutor["LocalExecutorLocalFork"] --- Code_LocalExecutor["LocalExecutor\n[airflow-core/src/airflow/executors/local_executor.py]"]
    NL_ExecutorLoader["ExecutorLoaderFactory"] --- Code_ExecLoader["ExecutorLoader\n[airflow/executors/executor_loader.py]"]
```
Sources: [airflow-core/src/airflow/executors/base_executor.py:165-263](), [airflow-core/src/airflow/executors/local_executor.py:120-144]()

### Detail: LocalExecutor Process Management
```mermaid
graph TD
    LE["LocalExecutor.start()"] --> SQ["SimpleQueue activity_queue"]
    LE --> W["_spawn_worker()"]
    W --> RW["_run_worker()"]
    RW --> BW["BaseExecutor.run_workload()"]
    BW --> API["get_execution_api_server_url()"]
```
Sources: [airflow-core/src/airflow/executors/local_executor.py:69-119](), [airflow-core/src/airflow/executors/base_executor.py:53-70]()

---

