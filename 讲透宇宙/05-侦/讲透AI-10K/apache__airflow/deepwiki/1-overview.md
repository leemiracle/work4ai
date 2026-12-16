<!-- source: DeepWiki mcp.deepwiki.com · repo apache/airflow · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml](.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml)
- [.github/ISSUE_TEMPLATE/2-feature_request.yml](.github/ISSUE_TEMPLATE/2-feature_request.yml)
- [INTHEWILD.md](INTHEWILD.md)
- [README.md](README.md)
- [RELEASE_NOTES.rst](RELEASE_NOTES.rst)
- [airflow-core/docs/conf.py](airflow-core/docs/conf.py)
- [airflow-core/docs/core-concepts/auth-manager/simple/sam-token-api-ref.rst](airflow-core/docs/core-concepts/auth-manager/simple/sam-token-api-ref.rst)
- [airflow-core/docs/core-concepts/backfill.rst](airflow-core/docs/core-concepts/backfill.rst)
- [airflow-core/docs/core-concepts/dag-run.rst](airflow-core/docs/core-concepts/dag-run.rst)
- [airflow-core/docs/core-concepts/xcoms.rst](airflow-core/docs/core-concepts/xcoms.rst)
- [airflow-core/docs/installation/supported-versions.rst](airflow-core/docs/installation/supported-versions.rst)
- [airflow-core/docs/installation/upgrading_to_airflow3.rst](airflow-core/docs/installation/upgrading_to_airflow3.rst)
- [airflow-core/docs/operators-and-hooks-ref.rst](airflow-core/docs/operators-and-hooks-ref.rst)
- [airflow-core/docs/stable-rest-api-ref.rst](airflow-core/docs/stable-rest-api-ref.rst)
- [airflow-core/docs/troubleshooting.rst](airflow-core/docs/troubleshooting.rst)
- [airflow-core/newsfragments/72100.significant.rst](airflow-core/newsfragments/72100.significant.rst)
- [airflow-core/pyproject.toml](airflow-core/pyproject.toml)
- [airflow-ctl-tests/pyproject.toml](airflow-ctl-tests/pyproject.toml)
- [airflow-ctl/docs/conf.py](airflow-ctl/docs/conf.py)
- [airflow-ctl/docs/spelling_wordlist.txt](airflow-ctl/docs/spelling_wordlist.txt)
- [airflow-ctl/pyproject.toml](airflow-ctl/pyproject.toml)
- [airflow-e2e-tests/pyproject.toml](airflow-e2e-tests/pyproject.toml)
- [chart/pyproject.toml](chart/pyproject.toml)
- [clients/python/pyproject.toml](clients/python/pyproject.toml)
- [dev/mypy/pyproject.toml](dev/mypy/pyproject.toml)
- [dev/pyproject.toml](dev/pyproject.toml)
- [dev/registry/pyproject.toml](dev/registry/pyproject.toml)
- [devel-common/sphinx_design/static/custom.css](devel-common/sphinx_design/static/custom.css)
- [devel-common/src/docs/provider_conf.py](devel-common/src/docs/provider_conf.py)
- [docker-stack-docs/pyproject.toml](docker-stack-docs/pyproject.toml)
- [docker-tests/pyproject.toml](docker-tests/pyproject.toml)
- [generated/PYPI_README.md](generated/PYPI_README.md)
- [kubernetes-tests/pyproject.toml](kubernetes-tests/pyproject.toml)
- [providers-summary-docs/pyproject.toml](providers-summary-docs/pyproject.toml)
- [providers/edge3/docs/edge-api-ref.rst](providers/edge3/docs/edge-api-ref.rst)
- [providers/edge3/docs/index.rst](providers/edge3/docs/index.rst)
- [providers/edge3/pyproject.toml](providers/edge3/pyproject.toml)
- [providers/fab/README.rst](providers/fab/README.rst)
- [providers/fab/docs/api-ref/fab-api-ref.rst](providers/fab/docs/api-ref/fab-api-ref.rst)
- [providers/fab/docs/index.rst](providers/fab/docs/index.rst)
- [providers/fab/pyproject.toml](providers/fab/pyproject.toml)
- [providers/fab/src/airflow/providers/fab/__init__.py](providers/fab/src/airflow/providers/fab/__init__.py)
- [providers/fab/tests/unit/fab/auth_manager/security_manager/test_fab_alignment.py](providers/fab/tests/unit/fab/auth_manager/security_manager/test_fab_alignment.py)
- [reproducible_build.yaml](reproducible_build.yaml)
- [scripts/ci/prek/supported_versions.py](scripts/ci/prek/supported_versions.py)
- [shared/configuration/pyproject.toml](shared/configuration/pyproject.toml)
- [shared/dagnode/pyproject.toml](shared/dagnode/pyproject.toml)
- [shared/listeners/pyproject.toml](shared/listeners/pyproject.toml)
- [shared/logging/pyproject.toml](shared/logging/pyproject.toml)
- [shared/module_loading/pyproject.toml](shared/module_loading/pyproject.toml)
- [shared/observability/pyproject.toml](shared/observability/pyproject.toml)
- [shared/providers_discovery/pyproject.toml](shared/providers_discovery/pyproject.toml)
- [shared/secrets_masker/pyproject.toml](shared/secrets_masker/pyproject.toml)
- [shared/timezones/pyproject.toml](shared/timezones/pyproject.toml)
- [task-sdk-integration-tests/pyproject.toml](task-sdk-integration-tests/pyproject.toml)
- [task-sdk/pyproject.toml](task-sdk/pyproject.toml)
- [task-sdk/src/airflow/sdk/bases/xcom.py](task-sdk/src/airflow/sdk/bases/xcom.py)
- [task-sdk/tests/task_sdk/bases/test_xcom.py](task-sdk/tests/task_sdk/bases/test_xcom.py)

</details>



Apache Airflow is a platform for programmatically authoring, scheduling, and monitoring workflows as directed acyclic graphs (DAGs) [README.md:45-46](). This wiki page provides a high-level overview of Airflow’s purpose, its core architecture, and how the repository is structured as a monorepo to support its diverse components. It serves as an entry point for understanding the system and links to detailed child pages.

**Scope:** This overview covers Airflow’s core purpose and monorepo organization at a high level. For deeper details on architecture and individual components, see:
- For details on high-level architecture and component interactions, see [System Architecture](#1.1).
- For details on enumerate and describe major Airflow components, see [Component Overview](#1.2).

---

## What is Apache Airflow?

Apache Airflow is a platform designed to author workflows as code, enabling better maintainability, version control, testing, and collaboration [README.md:47-49](). Workflows are expressed as DAGs where nodes represent individual tasks and edges capture execution dependencies. The Airflow scheduler orchestrates task execution following DAG logic, distributing workloads across executors and workers.

Key built-in features include:
- DAG definition and scheduling with dynamic task mapping support.
- Robust monitoring and troubleshooting via a comprehensive UI.
- REST API and CLI utilities for operational management.
- An extensive ecosystem of provider packages for third-party system integration.

Sources: [README.md:45-51]()

---

## High-Level Architecture

With Apache Airflow 3.x, the architecture enforces a strong separation between orchestration metadata and user task execution environments to improve security and scalability [airflow-core/docs/installation/upgrading_to_airflow3.rst:40-58](). The metadata database is accessed exclusively via APIs, preventing user tasks from performing direct database communication.

### Diagram: Airflow 3.x Component Interaction

```mermaid
graph TB
    subgraph "User Interaction"
        UI["React UI<br/>(airflow-core/src/airflow/ui)"]
        CTL["airflowctl CLI<br/>(airflow-ctl)"]
    end
    
    subgraph "API Layer"
        CoreAPI["Core REST API v2<br/>(FastAPI / core_api)"]
        ExecutionAPI["Execution API<br/>(internal task endpoint)"]
    end
    
    subgraph "Orchestration Components"
        Scheduler["SchedulerJobRunner<br/>(airflow-core/src/airflow/jobs)"]
        DagProcessor["DagFileProcessor<br/>(airflow-core/src/airflow/dag_processing)"]
        Triggerer["TriggererJobRunner<br/>(airflow-core/src/airflow/jobs)"]
    end
    
    subgraph "Execution Components"
        Executor["Executor (Celery/Kubernetes/Local)"]
        Supervisor["Supervisor<br/>(task-sdk execution_time.supervisor)"]
        TaskRunner["TaskRunner<br/>(task-sdk execution_time.task_runner)"]
    end
    
    subgraph "Data Persistence"
        DB[("Metadata DB<br/>(via SQLAlchemy models)")]
    end
    
    UI --> CoreAPI
    CTL --> CoreAPI
    CoreAPI --> DB
    Scheduler --> DB
    Scheduler --> Executor
    DagProcessor --> DB
    Executor --> Supervisor
    Supervisor --> TaskRunner
    TaskRunner --> ExecutionAPI
    ExecutionAPI --> DB
    Triggerer --> DB
```

- The **Core REST API** (implemented with FastAPI) is the primary interface for clients and the UI to access Airflow's metadata [airflow-core/docs/installation/upgrading_to_airflow3.rst:46-47]().
- The **Execution API** is an internal HTTP endpoint that task execution runtimes call to interact with orchestration state without direct DB access.
- The **Scheduler** parses DAG files, processes scheduling decisions, and enqueues tasks for execution.
- The **Executors** run tasks distributed on workers (Celery, Kubernetes, Local executors).
- The **Supervisor** and **TaskRunner** components (`task-sdk`) isolate and manage task subprocesses, ensuring fault tolerance and security.

For details, see [System Architecture](#1.1).

Sources: [airflow-core/docs/installation/upgrading_to_airflow3.rst:40-59]()

---

## Key Concepts and Code Entities

Airflow's conceptual model maps directly to code entities defined across `airflow-core` and `task-sdk`. 

### Diagram: Mapping Natural Workflow Concepts to Code Entities

```mermaid
graph LR
    DAG["DAG Class<br/>(airflow.sdk.DAG)"]
    OP["BaseOperator<br/>(airflow.sdk.BaseOperator)"]
    TI["TaskInstance<br/>(airflow.models.TaskInstance)"]
    DR["DagRun<br/>(airflow.models.DagRun)"]
    ASSET["Asset<br/>(airflow.models.Asset)"]
    
    DAG -->|"contains"| OP
    DR -->|"instance of"| DAG
    TI -->|"instance of"| OP
    TI -->|"belongs to"| DR
    DAG -->|"triggered by"| ASSET
```

| Concept        | Code Entity & Location                  | Description                              |
| -------------- | -------------------------------------- | -------------------------------------- |
| **DAG**        | `airflow.sdk.DAG` [README.md:45-51]() | The Directed Acyclic Graph representing workflows. |
| **Operator**   | `airflow.sdk.BaseOperator` [README.md:45-51]() | Defines a single unit of work / task template. |
| **TaskInstance** | `airflow.models.TaskInstance` [README.md:45-51]() | Runtime instance of a task execution within a DagRun. |
| **DagRun**     | `airflow.models.DagRun` [README.md:45-51]() | Runtime instance of a DAG execution.   |
| **Asset**      | `airflow.models.Asset` [README.md:45-51]() | Represents data or asset dependencies triggering DAG runs. |

Sources: [README.md:45-51]()

---

## Monorepo Structure Summary

Airflow is organized as a monorepo workspace containing several distinct packages:

| Package Name      | Purpose |
| ----------------- | ------- |
| `airflow-core/`   | Core scheduler, API server, UI, and metadata models. Implements orchestration logic and REST API [airflow-core/pyproject.toml:34-36](). |
| `task-sdk/`       | The Python SDK for DAG authoring and task execution runtime isolation. Provides decorators, base operators, and execution helpers [task-sdk/pyproject.toml:19-21](). |
| `providers/`      | Over 100 provider packages offering integrations for cloud platforms, big data, messaging systems, databases, etc. [.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml:107-194](). |
| `airflowctl/`     | Command-line client tool (`airflowctl`) that communicates with the Airflow REST API for management [.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml:107-194](). |
| `chart/`          | Helm chart to deploy Airflow on Kubernetes clusters. |
| `go-sdk/`         | Go SDK for writing Airflow tasks in Go (Task Execution Interface / AIP-72). |
| `java-sdk/`       | Java/Kotlin SDK for executing Airflow tasks on the JVM. |
| `ts-sdk/`         | TypeScript SDK for writing Airflow task handlers in Node.js. |
| `registry/`       | Infrastructure for the Apache Airflow Provider Registry website and data extraction pipelines. |
| `shared/`         | Vendored libraries containing shared code for logging, state, serialization, configuration, and secrets symlinked across packages [task-sdk/pyproject.toml:141-154](). |

For details, see [Component Overview](#1.2).

Sources: [airflow-core/pyproject.toml:34-165](), [task-sdk/pyproject.toml:18-154](), [.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml:107-194]()

---

## Summary and Next Steps

Apache Airflow 3 emphasizes security and scalability by enforcing API-driven access to metadata and isolating workflow execution environments [airflow-core/docs/installation/upgrading_to_airflow3.rst:23-26](). 

For detailed information, refer to the child pages:
- For details on high-level architecture and component interactions, see [System Architecture](#1.1).
- For details on enumerate and describe major Airflow components, see [Component Overview](#1.2).

Sources:
- [README.md:45-51]()
- [airflow-core/docs/installation/upgrading_to_airflow3.rst:23-59]()
- [airflow-core/pyproject.toml:34-165]()
- [task-sdk/pyproject.toml:18-154]()
- [.github/ISSUE_TEMPLATE/1-airflow_bug_report.yml:107-194]()

---

