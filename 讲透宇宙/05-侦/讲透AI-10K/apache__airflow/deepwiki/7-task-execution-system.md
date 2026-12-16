<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 7 Task Execution System · fetched 2026-11-19 -->

# Task Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [airflow-core/src/airflow/api_fastapi/execution_api/datamodels/taskinstance.py](airflow-core/src/airflow/api_fastapi/execution_api/datamodels/taskinstance.py)
- [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py](airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py)
- [airflow-core/src/airflow/api_fastapi/execution_api/versions/__init__.py](airflow-core/src/airflow/api_fastapi/execution_api/versions/__init__.py)
- [airflow-core/src/airflow/config_templates/config.yml](airflow-core/src/airflow/config_templates/config.yml)
- [airflow-core/src/airflow/jobs/triggerer_job_runner.py](airflow-core/src/airflow/jobs/triggerer_job_runner.py)
- [airflow-core/src/airflow/models/trigger.py](airflow-core/src/airflow/models/trigger.py)
- [airflow-core/tests/unit/api_fastapi/execution_api/versions/head/test_task_instances.py](airflow-core/tests/unit/api_fastapi/execution_api/versions/head/test_task_instances.py)
- [airflow-core/tests/unit/jobs/test_triggerer_job.py](airflow-core/tests/unit/jobs/test_triggerer_job.py)
- [airflow-core/tests/unit/models/test_trigger.py](airflow-core/tests/unit/models/test_trigger.py)
- [shared/state/src/airflow_shared/state/__init__.py](shared/state/src/airflow_shared/state/__init__.py)
- [shared/state/tests/state/test_state.py](shared/state/tests/state/test_state.py)
- [task-sdk/src/airflow/sdk/api/client.py](task-sdk/src/airflow/sdk/api/client.py)
- [task-sdk/src/airflow/sdk/api/datamodels/_generated.py](task-sdk/src/airflow/sdk/api/datamodels/_generated.py)
- [task-sdk/src/airflow/sdk/definitions/variable.py](task-sdk/src/airflow/sdk/definitions/variable.py)
- [task-sdk/src/airflow/sdk/execution_time/comms.py](task-sdk/src/airflow/sdk/execution_time/comms.py)
- [task-sdk/src/airflow/sdk/execution_time/context.py](task-sdk/src/airflow/sdk/execution_time/context.py)
- [task-sdk/src/airflow/sdk/execution_time/supervisor.py](task-sdk/src/airflow/sdk/execution_time/supervisor.py)
- [task-sdk/src/airflow/sdk/execution_time/task_runner.py](task-sdk/src/airflow/sdk/execution_time/task_runner.py)
- [task-sdk/tests/task_sdk/api/test_client.py](task-sdk/tests/task_sdk/api/test_client.py)
- [task-sdk/tests/task_sdk/definitions/test_variables.py](task-sdk/tests/task_sdk/definitions/test_variables.py)
- [task-sdk/tests/task_sdk/execution_time/test_context.py](task-sdk/tests/task_sdk/execution_time/test_context.py)
- [task-sdk/tests/task_sdk/execution_time/test_supervisor.py](task-sdk/tests/task_sdk/execution_time/test_supervisor.py)
- [task-sdk/tests/task_sdk/execution_time/test_task_runner.py](task-sdk/tests/task_sdk/execution_time/test_task_runner.py)

</details>



This page provides a high-level overview of the task execution architecture in Apache Airflow 3.x. This architecture emphasizes process isolation and robust communication between components through a supervisor-subprocess model and a defined Execution API, enhancing security and stability.

The system is composed of multiple layers and processes spanning the `airflow-core` and `task-sdk` repositories, coordinating task execution while isolating user code from direct database access.

**Child pages:**
- [Task SDK (airflow.sdk)](#7.1) — Stable API for task authoring and operators.
- [Supervisor and Task Runner Processes](#7.2) — Process lifecycle, isolation mechanisms, and subprocess management.
- [Execution API and Communication Protocol](#7.3) — HTTP endpoints, IPC protocols, and API versioning.
- [Template Rendering and XCom](#7.4) — Context management, Jinja templating, and inter-task communication.
- [Dynamic Task Mapping](#7.5) — MappedOperator and task expansion support.
- [Go Task SDK](#7.6) — Go language SDK and Task Execution Interface (TEI).
- [Java Task SDK](#7.7) — JVM-based SDK with Kotlin runtime and communication protocols.
- [TypeScript Task SDK](#7.8) — Node.js SDK for task handlers and coordinator communication.

---

## Overview: Three-Process Architecture

Airflow 3.x enforces execution isolation with a three-process model to separate concerns and protect the metadata database. This architecture bridges the control plane and data plane by ensuring that task execution code runs within an isolated environment managed by a supervisor process.

Title: Three-Process Execution Architecture
```mermaid
graph TD
    subgraph ExecutionNode["Execution Node"]
        ExecutorProcess["Executor Process<br/>(CeleryWorker / KubernetesPod)"]
        SupervisorProcess["Supervisor Process<br/>(ActivitySubprocess)"]
        TaskProcess["Task Process<br/>(RuntimeTaskInstance)"]
    end

    ExecutorProcess -->|spawn| SupervisorProcess
    SupervisorProcess -->|fork/exec| TaskProcess
```
Sources:  
[task-sdk/src/airflow/sdk/execution_time/supervisor.py:18-50]()  
[task-sdk/src/airflow/sdk/execution_time/task_runner.py:18-55]()

- **Executor Process**: Launches and manages supervisor processes; part of Airflow core or custom executors.
- **Supervisor Process**: Managed by `ActivitySubprocess` [task-sdk/src/airflow/sdk/execution_time/supervisor.py:180-195](), it monitors task lifecycle, handles logging, heartbeats, and proxies communication with the Execution API.
- **Task Process**: Runs user task code via `RuntimeTaskInstance` [task-sdk/src/airflow/sdk/execution_time/task_runner.py:188-207]() in isolation without direct DB access.

**Key difference vs. Airflow 2.x:**
- Airflow 2.x tasks used direct SQLAlchemy ORM access to the metadata DB.
- Airflow 3.x tasks are isolated subprocesses with all DB access proxied via the supervisor and Execution API.

Sources:  
[task-sdk/src/airflow/sdk/execution_time/supervisor.py:18-50]()  
[task-sdk/src/airflow/sdk/execution_time/task_runner.py:18-55]()

---

## System Architecture and Communication Flow

The task execution system involves communication and coordination across executor, supervisor, task, and API server components. The communication layer bridges IPC channels (`CommsDecoder`) with HTTP client operations (`Client`) targeting FastAPI execution endpoints (`ti_run`, `ti_update_state`).

Title: Task Execution Communication Flow
```mermaid
graph TB
    subgraph ExecutorProc["Executor Process"]
        supervise["supervise()"]
    end

    subgraph SupervisorProc["Supervisor Process"]
        ActivitySubprocess["ActivitySubprocess"]
        selector["selectors.DefaultSelector"]
        handle_requests["_handle_request()"]

        subgraph APIClientOps["API Client Operations"]
            TaskInstanceOps["TaskInstanceOperations"]
            VariableOps["VariableOperations"]
            ConnectionOps["ConnectionOperations"]
            XComOps["XComOperations"]
        end
    end

    subgraph TaskProc["Task Process (isolated)"]
        _fork_main["_fork_main()"]
        block_orm["block_orm_access()"]
        main["main()"]
        SUPERVISOR_COMMS["SUPERVISOR_COMMS<br/>(CommsDecoder)"]
        RuntimeTI["RuntimeTaskInstance"]
        execute["task.execute(context)"]
    end

    subgraph APIServer["API Server (airflow-core)"]
        ti_run_route["ti_run()"]
        ti_state_route["ti_update_state()"]
        ti_heartbeat["ti_heartbeat()"]
    end

    subgraph MetadataDB["Metadata Database"]
        TI_table["TaskInstance"]
        Var_table["Variable"]
        Conn_table["Connection"]
        XCom_table["XCom"]
    end

    supervise -->|Start ActivitySubprocess| ActivitySubprocess
    ActivitySubprocess -->|fork/exec| _fork_main
    _fork_main --> block_orm
    block_orm --> main
    main --> RuntimeTI
    RuntimeTI --> execute

    execute -->|Supervisor requests| SUPERVISOR_COMMS
    SUPERVISOR_COMMS -->|socketpair IPC| handle_requests
    handle_requests --> APIClientOps

    ActivitySubprocess --> selector
    selector -->|monitor sockets| handle_requests

    TaskInstanceOps -->|HTTP API Requests| ti_run_route
    TaskInstanceOps --> ti_state_route
    TaskInstanceOps --> ti_heartbeat

    ti_run_route --> TI_table
    ti_state_route --> TI_table
    ti_heartbeat --> TI_table
```
Sources:  
[task-sdk/src/airflow/sdk/execution_time/supervisor.py:418-524]()  
[task-sdk/src/airflow/sdk/execution_time/task_runner.py:178-205]()  
[airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:115-426]()  
[task-sdk/src/airflow/sdk/api/client.py:180-380]()  
[task-sdk/src/airflow/sdk/execution_time/comms.py:80-130]()

---

## Process Isolation and Database Access Blocking

To ensure task code cannot access the metadata database directly (and thus bypass authorization and state correctness), Airflow uses *blocking* logic immediately after forking the task subprocess via `block_orm_access()`.

Title: Database Access Blocking and Proxying Architecture
```mermaid
graph TB
    subgraph TaskCode["Task Code Execution"]
        sdk_import["from airflow.sdk import Variable"]
        var_get["Variable.get('my_key')"]
        blocked_import["from airflow.models import Variable"]
    end

    subgraph IsolationLayer["Isolation Layer"]
        block_orm["block_orm_access()"]
        BlockedSession["BlockedDBSession raises AirflowRuntimeError"]
    end

    subgraph AllowedPath["Allowed Path via SDK"]
        SUPERVISOR_COMMS["SUPERVISOR_COMMS"]
        GetVariable["GetVariable message"]
        handle_req["_handle_request()"]
        api_client["Client.variables.get()"]
    end

    blocked_import --> block_orm
    block_orm --> BlockedSession
    direct_call["settings.Session()"] --> BlockedSession
    BlockedSession --> error["RuntimeError: Direct database access not allowed."]

    sdk_import --> var_get
    var_get --> SUPERVISOR_COMMS
    SUPERVISOR_COMMS --> GetVariable
    GetVariable --> handle_req
    handle_req --> api_client
```
Sources:  
[task-sdk/src/airflow/sdk/execution_time/supervisor.py:260-322]()  
[task-sdk/src/airflow/sdk/execution_time/task_runner.py:780-810]()

**Implementation details:**
1. After forking, `block_orm_access()` is invoked inside the Task process [task-sdk/src/airflow/sdk/execution_time/supervisor.py:260-320]().
2. Task code requests variables or other state via the SDK (`airflow.sdk`).
3. These requests are serialized as IPC messages through `CommsDecoder` to the supervisor process and proxied to the Execution API via `Client`.

---

## Task Execution Lifecycle and State Management

Task Instances progress through states managed by the combination of the task, supervisor, and API server.

| State Transition        | Location in Supervisor                 | API Endpoint                         | Payload Model               |
|------------------------|--------------------------------------|------------------------------------|-----------------------------|
| QUEUED → RUNNING       | `_on_child_started()`                 | `ti_run()`                         | `TIEnterRunningPayload`      |
| RUNNING → SUCCESS      | `_handle_request(SucceedTask)`       | `ti_update_state()`                 | `TISuccessStatePayload`      |
| RUNNING → FAILED       | `_handle_request(TaskState)`         | `ti_update_state()`                 | `TITerminalStatePayload`     |
| RUNNING → DEFERRED     | `_handle_request(DeferTask)`         | `ti_update_state()`                 | `TIDeferredStatePayload`     |
| Heartbeat (periodic)   | `_send_heartbeat()`                   | `ti_heartbeat()`                   | `TIHeartbeatInfo`            |

Some states are sent directly by the supervisor without waiting for further confirmation (`STATES_SENT_DIRECTLY` [task-sdk/src/airflow/sdk/execution_time/supervisor.py:198-207]()).

Sources:  
[task-sdk/src/airflow/sdk/execution_time/supervisor.py:1050-1240]()  
[airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:115-426]()

---

## Communication Protocols

Airflow 3.x task execution communication is layered:

1. **Supervisor-Task IPC Protocol**: Uses socket pairs and a custom binary protocol (`CommsDecoder` [task-sdk/src/airflow/sdk/execution_time/comms.py:87-120]()).
2. **Execution API (HTTP)**: Supervisor acts as an HTTP client using `httpx` [task-sdk/src/airflow/sdk/api/client.py:180-260]() to communicate with the core API server under Cadwyn-based versioning [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:100-130]().

Sources:  
[task-sdk/src/airflow/sdk/execution_time/comms.py:80-130]()  
[task-sdk/src/airflow/sdk/api/client.py:180-260]()  
[airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:100-130]()

---

## Summary of Task Execution Layers

| Layer/Component                  | Description | For details see child page |
|--------------------------------|-------------|----------------------------|
| **Task SDK**                   | User-facing API for defining tasks, DAGs, and operators, including stable decorators and base classes. | [Task SDK (airflow.sdk)](#7.1) |
| **Task Runner**                | Runs the user task code contained in `operator.execute()`, isolated in a subprocess, handles context and retries. | [Supervisor and Task Runner Processes](#7.2) |
| **Supervisor**                 | Parent of task runner subprocess; manages lifecycle, captures logging, sends heartbeats, proxies DB requests via Execution API. | [Supervisor and Task Runner Processes](#7.2) |
| **Execution API**              | HTTP API server exposing task instance lifecycle operations, state updates, variable, connection, and XCom access. | [Execution API and Communication Protocol](#7.3) |
| **Task Context and XCom**      | Manages Jinja template rendering for task parameters and provides inter-task communication storing payloads. | [Template Rendering and XCom](#7.4) |
| **Dynamic Task Mapping**       | Enables task expansion at runtime for mapped operators and partials. | [Dynamic Task Mapping](#7.5) |
| **Alternative SDKs (Go, Java, TS)** | Provide language-specific task SDKs and runtimes integrating with the Execution API and supervisor processes. | [Go Task SDK](#7.6), [Java Task SDK](#7.7), [TypeScript Task SDK](#7.8) |

Sources:  
[task-sdk/src/airflow/sdk/execution_time/supervisor.py]()  
[task-sdk/src/airflow/sdk/execution_time/task_runner.py]()

---

# References

- Task Runner and Supervisor process implementation: [task-sdk/src/airflow/sdk/execution_time/task_runner.py:18-830](), [task-sdk/src/airflow/sdk/execution_time/supervisor.py:18-1240]()
- Execution API routes and state transitions: [airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py:115-426]()
- IPC protocol and message models: [task-sdk/src/airflow/sdk/execution_time/comms.py:50-130]()
- API client and HTTP communication: [task-sdk/src/airflow/sdk/api/client.py:180-260]()
- Database access blocking mechanisms: [task-sdk/src/airflow/sdk/execution_time/supervisor.py:260-320]()

Sources:  
[task-sdk/src/airflow/sdk/execution_time/supervisor.py]()  
[task-sdk/src/airflow/sdk/execution_time/task_runner.py]()  
[airflow-core/src/airflow/api_fastapi/execution_api/routes/task_instances.py]()  
[task-sdk/src/airflow/sdk/execution_time/comms.py]()  
[task-sdk/src/airflow/sdk/api/client.py]()

---

