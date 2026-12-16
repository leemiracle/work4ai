<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_static/custom.css](docs/source/_static/custom.css)
- [docs/source/_static/custom.js](docs/source/_static/custom.js)
- [docs/source/docs/index.rst](docs/source/docs/index.rst)
- [docs/source/getting-started/skill.rst](docs/source/getting-started/skill.rst)
- [docs/source/images/cloud-logos-dark.png](docs/source/images/cloud-logos-dark.png)
- [docs/source/images/cloud-logos-light.png](docs/source/images/cloud-logos-light.png)
- [docs/source/images/sky-above-clouds-gen.jpg](docs/source/images/sky-above-clouds-gen.jpg)
- [docs/source/images/skypilot-abstractions-long-2-dark.png](docs/source/images/skypilot-abstractions-long-2-dark.png)
- [docs/source/images/skypilot-abstractions-long-2.png](docs/source/images/skypilot-abstractions-long-2.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/llms.txt.template](docs/source/llms.txt.template)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/reference/config.rst](docs/source/reference/config.rst)
- [docs/source/sky-computing.rst](docs/source/sky-computing.rst)
- [sky/authentication.py](sky/authentication.py)
- [sky/backends/backend_utils.py](sky/backends/backend_utils.py)
- [sky/backends/cloud_vm_ray_backend.py](sky/backends/cloud_vm_ray_backend.py)
- [sky/catalog/kubernetes_catalog.py](sky/catalog/kubernetes_catalog.py)
- [sky/cli.py](sky/cli.py)
- [sky/client/cli/command.py](sky/client/cli/command.py)
- [sky/client/sdk.py](sky/client/sdk.py)
- [sky/client/sdk_async.py](sky/client/sdk_async.py)
- [sky/clouds/kubernetes.py](sky/clouds/kubernetes.py)
- [sky/core.py](sky/core.py)
- [sky/exceptions.py](sky/exceptions.py)
- [sky/execution.py](sky/execution.py)
- [sky/global_user_state.py](sky/global_user_state.py)
- [sky/jobs/__init__.py](sky/jobs/__init__.py)
- [sky/jobs/client/sdk.py](sky/jobs/client/sdk.py)
- [sky/jobs/client/sdk_async.py](sky/jobs/client/sdk_async.py)
- [sky/jobs/constants.py](sky/jobs/constants.py)
- [sky/jobs/controller.py](sky/jobs/controller.py)
- [sky/jobs/recovery_strategy.py](sky/jobs/recovery_strategy.py)
- [sky/jobs/runtime.py](sky/jobs/runtime.py)
- [sky/jobs/scheduler.py](sky/jobs/scheduler.py)
- [sky/jobs/server/core.py](sky/jobs/server/core.py)
- [sky/jobs/state.py](sky/jobs/state.py)
- [sky/jobs/utils.py](sky/jobs/utils.py)
- [sky/models.py](sky/models.py)
- [sky/provision/kubernetes/instance.py](sky/provision/kubernetes/instance.py)
- [sky/provision/kubernetes/utils.py](sky/provision/kubernetes/utils.py)
- [sky/schemas/api/__init__.py](sky/schemas/api/__init__.py)
- [sky/serve/__init__.py](sky/serve/__init__.py)
- [sky/serve/autoscalers.py](sky/serve/autoscalers.py)
- [sky/serve/client/sdk_async.py](sky/serve/client/sdk_async.py)
- [sky/serve/constants.py](sky/serve/constants.py)
- [sky/serve/controller.py](sky/serve/controller.py)
- [sky/serve/load_balancer.py](sky/serve/load_balancer.py)
- [sky/serve/load_balancing_policies.py](sky/serve/load_balancing_policies.py)
- [sky/serve/replica_managers.py](sky/serve/replica_managers.py)
- [sky/serve/serve_state.py](sky/serve/serve_state.py)
- [sky/serve/serve_utils.py](sky/serve/serve_utils.py)
- [sky/serve/server/impl.py](sky/serve/server/impl.py)
- [sky/serve/service.py](sky/serve/service.py)
- [sky/serve/service_spec.py](sky/serve/service_spec.py)
- [sky/server/clean_env.py](sky/server/clean_env.py)
- [sky/server/common.py](sky/server/common.py)
- [sky/server/constants.py](sky/server/constants.py)
- [sky/server/requests/continue_condition.py](sky/server/requests/continue_condition.py)
- [sky/server/requests/payloads.py](sky/server/requests/payloads.py)
- [sky/skylet/constants.py](sky/skylet/constants.py)
- [sky/templates/kubernetes-ray.yml.j2](sky/templates/kubernetes-ray.yml.j2)
- [sky/utils/cli_utils/status_utils.py](sky/utils/cli_utils/status_utils.py)
- [sky/utils/command_runner.py](sky/utils/command_runner.py)
- [sky/utils/command_runner.pyi](sky/utils/command_runner.pyi)
- [sky/utils/db/migration_utils.py](sky/utils/db/migration_utils.py)
- [sky/utils/schemas.py](sky/utils/schemas.py)
- [tests/test_smoke.py](tests/test_smoke.py)
- [tests/unit_tests/kubernetes/test_kubernetes_utils.py](tests/unit_tests/kubernetes/test_kubernetes_utils.py)
- [tests/unit_tests/kubernetes/test_provision.py](tests/unit_tests/kubernetes/test_provision.py)
- [tests/unit_tests/test_consolidation_env_leak.py](tests/unit_tests/test_consolidation_env_leak.py)
- [tests/unit_tests/test_jobs_utils.py](tests/unit_tests/test_jobs_utils.py)
- [tests/unit_tests/test_sky/client/test_sdk_async.py](tests/unit_tests/test_sky/client/test_sdk_async.py)
- [tests/unit_tests/test_sky/clouds/test_kubernetes.py](tests/unit_tests/test_sky/clouds/test_kubernetes.py)
- [tests/unit_tests/test_sky/jobs/test_client_sdk.py](tests/unit_tests/test_sky/jobs/test_client_sdk.py)
- [tests/unit_tests/test_sky/jobs/test_utils.py](tests/unit_tests/test_sky/jobs/test_utils.py)
- [tests/unit_tests/test_sky/provision/test_provisioner_pause.py](tests/unit_tests/test_sky/provision/test_provisioner_pause.py)
- [tests/unit_tests/test_sky/server/test_common.py](tests/unit_tests/test_sky/server/test_common.py)
- [tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py](tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py)
- [tests/unit_tests/test_sky/utils/test_command_runner.py](tests/unit_tests/test_sky/utils/test_command_runner.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the SkyPilot project. It serves as a technical reference for engineers to understand the mapping between high-level concepts and their implementation in the code.

## Core Concepts

### Task
The fundamental unit of work in SkyPilot. A `Task` defines resource requirements, setup commands, and the main execution command.
*   **Implementation**: Defined in `sky/task.py` as the `Task` class.
*   **Data Flow**: Users define tasks via YAML or the Python SDK. The `Task` object is then passed to the `Optimizer` to determine the best execution strategy.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:40-40](), [README.md:122-149]()

### DAG (Directed Acyclic Graph)
A collection of tasks with defined dependencies. SkyPilot can execute complex workflows by representing them as a DAG.
*   **Implementation**: Defined in `sky/dag.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:47-47](), [sky/backends/cloud_vm_ray_backend.py:92-92]()

### Resources
A specification of the hardware and software environment required by a `Task`, including accelerators (GPUs/TPUs), CPU count, memory, and cloud preferences.
*   **Implementation**: The `Resources` class in `sky/resources.py`.
*   **Validation**: Resource specifications are validated against schemas defined in `sky/utils/schemas.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:37-37](), [sky/utils/schemas.py:176-203]()

### Backend
An abstraction layer that handles the actual execution of tasks on specific infrastructure. The primary backend is `CloudVmRayBackend`.
*   **CloudVmRayBackend**: Provisions virtual machines on clouds and uses Ray for cluster management and task orchestration.
*   **Implementation**: `sky/backends/cloud_vm_ray_backend.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:1-1](), [sky/backends/cloud_vm_ray_backend.py:27-27]()

---

## System Components & Jargon

### Skylet
A lightweight agent that runs on the head node of every SkyPilot cluster. It is responsible for job management, autostop monitoring, and log collection.
*   **Autostop**: Managed by `autostop_lib.py`, it shuts down clusters after a period of inactivity to save costs.
*   **Job Management**: Uses `job_lib.py` to track and execute local jobs on the cluster.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:60-63](), [sky/skylet/constants.py:142-143]()

### Global User State
A local SQLite database that stores the state of all clusters, managed jobs, and storage objects owned by the user.
*   **Implementation**: `sky/global_user_state.py`.
*   **Tables**: Includes `clusters`, `storage`, `volumes`, and `cluster_history`.
*   **Sources**: [sky/global_user_state.py:1-8](), [sky/global_user_state.py:84-129]()

### Managed Job (Spot Job)
A task or DAG that is managed by a remote **Jobs Controller**. It provides automatic recovery from preemptions (especially for Spot instances) and handles retries.
*   **Controller**: A dedicated small VM that runs the `JobController` to monitor and restart jobs.
*   **Implementation**: Logic found in `sky/jobs/` and `sky/utils/controller_utils.py`.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:34-34](), [sky/backends/backend_utils.py:42-43]()

### SkyServe
The model serving component of SkyPilot. It manages replicas, load balancing, and autoscaling for persistent services.
*   **Implementation**: `sky/serve/` directory.
*   **Sources**: [sky/backends/cloud_vm_ray_backend.py:58-58](), [sky/backends/backend_utils.py:48-48]()

---

## Technical Mapping Diagrams

### Task Execution Flow: Natural Language to Code
This diagram maps the conceptual stages of running a job to the specific classes and functions involved in the `CloudVmRayBackend` pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'sky launch my_task.yaml'"]
        B["'Find cheapest cloud'"]
        C["'Spin up VM'"]
        D["'Install dependencies'"]
        E["'Run user code'"]
    end

    subgraph "Code Entity Space"
        A1["sky/cli.py / cli()"]
        B1["sky/optimizer.py / Optimizer.optimize()"]
        C1["sky/provision/provisioner.py / Provisioner.provision()"]
        D1["sky/backends/cloud_vm_ray_backend.py / setup()"]
        E1["sky/skylet/job_lib.py / run_job()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
**Sources**: [sky/cli.py:8-9](), [sky/backends/cloud_vm_ray_backend.py:35-36](), [sky/backends/cloud_vm_ray_backend.py:62-63]()

### Resource Abstraction: YAML to Implementation
This diagram shows how a user-defined YAML resource requirement is parsed and translated into internal SkyPilot objects.

```mermaid
graph LR
    subgraph "User Input (YAML)"
        Y["resources:<br/>  accelerators: A100:8<br/>  cloud: aws"]
    end

    subgraph "Internal Representation"
        S["sky/utils/schemas.py / _AUTOSTOP_SCHEMA"]
        R["sky/resources.py / Resources"]
        C["sky/clouds/aws.py / AWS"]
    end

    subgraph "Cloud Provider Entity"
        P["aws-ray.yml.j2 (Jinja2 Template)"]
    end

    Y -- "Validated by" --> S
    S -- "Instantiates" --> R
    R -- "Refers to" --> C
    R -- "Populates" --> P
```
**Sources**: [sky/utils/schemas.py:128-174](), [sky/backends/cloud_vm_ray_backend.py:31-31]()

---

## Abbreviations & Short-hands

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **WORKDIR** | Working Directory | Local directory synced to the cluster. | [sky/skylet/constants.py:28-28]() |
| **VM** | Virtual Machine | The compute instance provisioned on a cloud. | [sky/backends/cloud_vm_ray_backend.py:1-1]() |
| **EFA** | Elastic Fabric Adapter | AWS high-performance network interface. | [sky/provision/kubernetes/utils.py:116-117]() |
| **GKE** | Google Kubernetes Engine | Google's managed Kubernetes service. | [sky/provision/kubernetes/utils.py:83-84]() |
| **BYOC** | Bring Your Own Cloud | Deployment model where resources are in user's cloud account. | [README.md:116-116]() |
| **RoCE** | RDMA over Converged Ethernet | High-performance networking used in OCI and others. | [sky/provision/kubernetes/utils.py:148-150]() |
| **TCPX** | GPUDirect-TCPX | GKE-specific networking for A3 instances. | [sky/provision/kubernetes/utils.py:81-83]() |

## Infrastructure & Environment Constants

SkyPilot uses several environment variables and directory structures to maintain its runtime.

*   **`SKY_RUNTIME_DIR`**: The base directory for all SkyPilot artifacts (e.g., `~/.sky`). Defaults to `$HOME`. [sky/skylet/constants.py:16-16]()
*   **`SKY_REMOTE_APP_DIR`**: Location on the remote cluster where SkyPilot's internal scripts are stored (`~/.sky/sky_app`). [sky/backends/backend_utils.py:103-103]()
*   **`SKY_PYTHON_CMD`**: The specific python executable used to run SkyPilot's remote agent (Skylet), ensuring isolation from user environments. [sky/skylet/constants.py:82-83]()
*   **`SKY_UV_CMD`**: Command used to invoke the `uv` package manager for fast environment setup. [sky/skylet/constants.py:117-118]()
*   **`SKY_REMOTE_WORKDIR`**: Remote directory where user code is synced (`~/sky_workdir`). [sky/skylet/constants.py:29-29]()

**Sources**: [sky/skylet/constants.py:16-125](), [sky/backends/backend_utils.py:103-106]()