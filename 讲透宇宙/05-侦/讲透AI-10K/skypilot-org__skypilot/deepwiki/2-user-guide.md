<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 2 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/actions/run-python-tests/action.yaml](.github/actions/run-python-tests/action.yaml)
- [.github/workflows/image-vulnerability.yml](.github/workflows/image-vulnerability.yml)
- [.trivyignore](.trivyignore)
- [Dockerfile](Dockerfile)
- [agent/skills/skypilot/references/yaml-spec.md](agent/skills/skypilot/references/yaml-spec.md)
- [docs/README.md](docs/README.md)
- [docs/source/reference/yaml-spec.rst](docs/source/reference/yaml-spec.rst)
- [sky/client/cli/command.py](sky/client/cli/command.py)
- [sky/client/sdk.py](sky/client/sdk.py)
- [sky/client/sdk_async.py](sky/client/sdk_async.py)
- [sky/exceptions.py](sky/exceptions.py)
- [sky/jobs/__init__.py](sky/jobs/__init__.py)
- [sky/jobs/client/sdk.py](sky/jobs/client/sdk.py)
- [sky/jobs/client/sdk_async.py](sky/jobs/client/sdk_async.py)
- [sky/schemas/api/__init__.py](sky/schemas/api/__init__.py)
- [sky/serve/client/sdk_async.py](sky/serve/client/sdk_async.py)
- [sky/server/clean_env.py](sky/server/clean_env.py)
- [sky/server/common.py](sky/server/common.py)
- [sky/server/constants.py](sky/server/constants.py)
- [sky/server/requests/payloads.py](sky/server/requests/payloads.py)
- [tests/smoke_tests/docker/Dockerfile_test](tests/smoke_tests/docker/Dockerfile_test)
- [tests/smoke_tests/docker/entrypoint.sh](tests/smoke_tests/docker/entrypoint.sh)
- [tests/test_yamls/apiserver-start-stop.yaml](tests/test_yamls/apiserver-start-stop.yaml)
- [tests/unit_tests/test_consolidation_env_leak.py](tests/unit_tests/test_consolidation_env_leak.py)
- [tests/unit_tests/test_sky/client/test_sdk_async.py](tests/unit_tests/test_sky/client/test_sdk_async.py)
- [tests/unit_tests/test_sky/jobs/test_client_sdk.py](tests/unit_tests/test_sky/jobs/test_client_sdk.py)
- [tests/unit_tests/test_sky/server/test_common.py](tests/unit_tests/test_sky/server/test_common.py)
- [tests/unit_tests/test_sky/server/test_sdk.py](tests/unit_tests/test_sky/server/test_sdk.py)

</details>



This document provides a comprehensive guide for users to define tasks, launch clusters, manage resources, and interact with SkyPilot through the CLI and Python SDK. It serves as the high-level entry point for understanding the SkyPilot user experience.

## Core Concepts

SkyPilot operates around several key entities that users interact with to run workloads:

*   **Tasks**: The fundamental unit of work. A `Task` specifies resource requirements (CPUs, GPUs, etc.), setup commands, and the main run command. [sky/client/cli/command.py:65]()
*   **Resources**: A specification of the hardware and environment needed for a task, including cloud provider, instance type, accelerators, and disk settings. [sky/client/cli/command.py:61]()
*   **DAGs (Directed Acyclic Graphs)**: A collection of tasks with dependencies. Even a single task is internally treated as a one-node DAG. [sky/client/cli/command.py:57]()
*   **Clusters**: The actual virtual machine instances provisioned on a cloud to execute tasks. Clusters are tracked in the `global_user_state`. [sky/client/cli/command.py:98]()

## User Interaction Model

Users can interact with SkyPilot through three primary interfaces: the Command Line Interface (CLI), the Python SDK, and the REST API.

### CLI and SDK Architecture

The CLI is built on top of the SDK, and both communicate with the SkyPilot API Server. The API Server can run locally (default at `http://127.0.0.1:46580`) or on a remote machine/cluster. [sky/server/common.py:61-65]()

Title: User Interface to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        CLI["'sky launch' command"]
        SDK_Call["'sky.launch()' function"]
    end

    subgraph "Code Entity Space"
        CLI_Entry["sky/client/cli/command.py"]
        SDK_Entry["sky/client/sdk.py"]
        REST_Client["sky/server/rest.py"]
        Payloads["sky/server/requests/payloads.py"]
        RequestNames["sky/server/requests/request_names.py"]
    end

    CLI --> CLI_Entry
    SDK_Call --> SDK_Entry
    CLI_Entry --> SDK_Entry
    SDK_Entry -->|HTTP Request| REST_Client
    REST_Client -->|Parses| Payloads
    Payloads -->|Identified by| RequestNames
```
Sources: [sky/client/cli/command.py:1-25](), [sky/client/sdk.py:1-12](), [sky/server/requests/payloads.py:1-25](), [sky/server/common.py:61-65]()

### 1. CLI and SDK Interface
The `sky` CLI provides a user-friendly way to manage the lifecycle of AI workloads. Key commands include `sky launch` to start tasks, `sky status` to view clusters, and `sky down` to terminate them. [sky/client/cli/command.py:10-20]() The Python SDK offers equivalent functionality for programmatic control via functions like `sky.status()` and `sky.launch()`, which return futures that can be awaited. [sky/client/sdk.py:1-12]()

For details, see [CLI and SDK Interface](#2.1).

### 2. Task and DAG Specification
Tasks are typically defined in YAML files or via the `sky.Task` class. This specification includes the `workdir` to sync, `file_mounts` for data access, and `setup`/`run` scripts. [docs/source/reference/yaml-spec.rst:22-106]() SkyPilot also supports multi-task DAGs where tasks can be chained together. [sky/client/cli/command.py:154-157]()

For details, see [Task and DAG Specification](#2.2).

### 3. Resources and Multi-Cloud Optimization
SkyPilot automatically selects the most cost-effective or fastest cloud/region/instance for a given task. Users define requirements (e.g., `accelerators: H100:8`), and the optimizer queries the `catalog` to find the best match across enabled clouds. [docs/source/reference/yaml-spec.rst:28-65]() The `Resources` class handles specific constraints like `use_spot` or `disk_tier`. [docs/source/reference/yaml-spec.rst:39-42]()

For details, see [Resources and Multi-Cloud Optimization](#2.3).

### 4. Storage and File Mounts
SkyPilot provides a unified `Storage` abstraction to handle data across different clouds. It supports various modes like `MOUNT` (streaming via FUSE), `COPY` (eager download), and `MOUNT_CACHED` for VFS caching. [docs/source/reference/yaml-spec.rst:83-95]() This allows tasks to access S3, GCS, or R2 buckets as local directories. [agent/skills/skypilot/references/yaml-spec.md:82-95]()

For details, see [Storage and File Mounts](#2.4).

### 5. Cloud Provider Setup and Credentials
Before running tasks, users must configure credentials for their desired clouds. SkyPilot automatically pulls environment variables like `AWS_ACCESS_KEY_ID`, `GOOGLE_APPLICATION_CREDENTIALS`, or `KUBECONFIG` to authenticate requests. [sky/server/requests/payloads.py:57-73]()

For details, see [Cloud Provider Setup and Credentials](#2.5).

## Resource Lifecycle Flow

The following diagram illustrates how a user's request flows through the system's code entities to provision resources.

Title: Task Launch Sequence and Code Path
```mermaid
sequenceDiagram
    participant U as User (CLI/SDK)
    participant S as sky/server/common.py
    participant P as sky/server/requests/payloads.py
    participant J as sky/jobs/client/sdk.py
    participant R as sky/server/rest.py

    U->>S: make_authenticated_request()
    Note over S: Defined in sky/server/common.py
    S->>P: RequestBody (Payload)
    Note over P: sky/server/requests/payloads.py
    U->>J: launch(task)
    Note over J: sky/jobs/client/sdk.py
    J->>R: POST /jobs/launch
    R-->>U: stream_response()
    Note over U: sky/client/sdk.py:142
```
Sources: [sky/server/requests/payloads.py:150-160](), [sky/client/sdk.py:142-167](), [sky/jobs/client/sdk.py:45-54](), [sky/server/common.py:161-166]()

## Managed Jobs and Services
Beyond simple task launching, SkyPilot provides higher-level abstractions for production workloads:
*   **Managed Jobs**: Tasks that are automatically restarted upon preemption or failure, managed by a remote controller. [sky/jobs/client/sdk.py:45-78]()
*   **SkyServe**: A system for deploying model serving workloads with replicas, load balancing, and health checks. [sky/client/cli/command.py:62]()

For details, see [Managed Jobs and Services](#5).

Sources: [sky/client/cli/command.py:1-40](), [sky/client/sdk.py:1-30](), [docs/source/reference/yaml-spec.rst:1-110](), [sky/server/requests/payloads.py:1-158](), [sky/jobs/client/sdk.py:1-166](), [sky/server/common.py:61-100]()

---

