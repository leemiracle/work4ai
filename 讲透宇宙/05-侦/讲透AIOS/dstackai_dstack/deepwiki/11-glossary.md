<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)
- [mkdocs/docs/concepts/gateways.md](mkdocs/docs/concepts/gateways.md)
- [runner/cmd/runner/main.go](runner/cmd/runner/main.go)
- [runner/cmd/shim/main.go](runner/cmd/shim/main.go)
- [runner/go.mod](runner/go.mod)
- [runner/go.sum](runner/go.sum)
- [runner/internal/runner/api/http.go](runner/internal/runner/api/http.go)
- [runner/internal/runner/api/server.go](runner/internal/runner/api/server.go)
- [runner/internal/shim/docker.go](runner/internal/shim/docker.go)
- [runner/internal/shim/docker_test.go](runner/internal/shim/docker_test.go)
- [runner/internal/shim/models.go](runner/internal/shim/models.go)
- [src/dstack/_internal/cli/commands/run.py](src/dstack/_internal/cli/commands/run.py)
- [src/dstack/_internal/cli/services/configurators/run.py](src/dstack/_internal/cli/services/configurators/run.py)
- [src/dstack/_internal/cli/utils/gateway.py](src/dstack/_internal/cli/utils/gateway.py)
- [src/dstack/_internal/cli/utils/run.py](src/dstack/_internal/cli/utils/run.py)
- [src/dstack/_internal/core/backends/aws/compute.py](src/dstack/_internal/core/backends/aws/compute.py)
- [src/dstack/_internal/core/backends/azure/compute.py](src/dstack/_internal/core/backends/azure/compute.py)
- [src/dstack/_internal/core/backends/base/compute.py](src/dstack/_internal/core/backends/base/compute.py)
- [src/dstack/_internal/core/backends/base/offers.py](src/dstack/_internal/core/backends/base/offers.py)
- [src/dstack/_internal/core/backends/gcp/compute.py](src/dstack/_internal/core/backends/gcp/compute.py)
- [src/dstack/_internal/core/backends/gcp/resources.py](src/dstack/_internal/core/backends/gcp/resources.py)
- [src/dstack/_internal/core/backends/lambdalabs/compute.py](src/dstack/_internal/core/backends/lambdalabs/compute.py)
- [src/dstack/_internal/core/backends/nebius/compute.py](src/dstack/_internal/core/backends/nebius/compute.py)
- [src/dstack/_internal/core/backends/oci/compute.py](src/dstack/_internal/core/backends/oci/compute.py)
- [src/dstack/_internal/core/compatibility/runs.py](src/dstack/_internal/core/compatibility/runs.py)
- [src/dstack/_internal/core/models/configurations.py](src/dstack/_internal/core/models/configurations.py)
- [src/dstack/_internal/core/models/fleets.py](src/dstack/_internal/core/models/fleets.py)
- [src/dstack/_internal/core/models/gateways.py](src/dstack/_internal/core/models/gateways.py)
- [src/dstack/_internal/core/models/instances.py](src/dstack/_internal/core/models/instances.py)
- [src/dstack/_internal/core/models/profiles.py](src/dstack/_internal/core/models/profiles.py)
- [src/dstack/_internal/core/models/resources.py](src/dstack/_internal/core/models/resources.py)
- [src/dstack/_internal/core/models/runs.py](src/dstack/_internal/core/models/runs.py)
- [src/dstack/_internal/server/compatibility/gateways.py](src/dstack/_internal/server/compatibility/gateways.py)
- [src/dstack/_internal/server/models.py](src/dstack/_internal/server/models.py)
- [src/dstack/_internal/server/schemas/runner.py](src/dstack/_internal/server/schemas/runner.py)
- [src/dstack/_internal/server/services/fleets.py](src/dstack/_internal/server/services/fleets.py)
- [src/dstack/_internal/server/services/gateways/__init__.py](src/dstack/_internal/server/services/gateways/__init__.py)
- [src/dstack/_internal/server/services/instances.py](src/dstack/_internal/server/services/instances.py)
- [src/dstack/_internal/server/services/jobs/__init__.py](src/dstack/_internal/server/services/jobs/__init__.py)
- [src/dstack/_internal/server/services/jobs/configurators/base.py](src/dstack/_internal/server/services/jobs/configurators/base.py)
- [src/dstack/_internal/server/services/jobs/configurators/dev.py](src/dstack/_internal/server/services/jobs/configurators/dev.py)
- [src/dstack/_internal/server/services/jobs/configurators/service.py](src/dstack/_internal/server/services/jobs/configurators/service.py)
- [src/dstack/_internal/server/services/jobs/configurators/task.py](src/dstack/_internal/server/services/jobs/configurators/task.py)
- [src/dstack/_internal/server/services/runner/client.py](src/dstack/_internal/server/services/runner/client.py)
- [src/dstack/_internal/server/testing/common.py](src/dstack/_internal/server/testing/common.py)
- [src/dstack/api/_public/runs.py](src/dstack/api/_public/runs.py)
- [src/tests/_internal/cli/services/configurators/test_run.py](src/tests/_internal/cli/services/configurators/test_run.py)
- [src/tests/_internal/core/models/test_configurations.py](src/tests/_internal/core/models/test_configurations.py)
- [src/tests/_internal/core/models/test_resources.py](src/tests/_internal/core/models/test_resources.py)
- [src/tests/_internal/server/compatibility/test_gateways.py](src/tests/_internal/server/compatibility/test_gateways.py)
- [src/tests/_internal/server/routers/test_fleets.py](src/tests/_internal/server/routers/test_fleets.py)
- [src/tests/_internal/server/routers/test_gateways.py](src/tests/_internal/server/routers/test_gateways.py)
- [src/tests/_internal/server/routers/test_runs.py](src/tests/_internal/server/routers/test_runs.py)
- [src/tests/_internal/server/services/jobs/configurators/test_service.py](src/tests/_internal/server/services/jobs/configurators/test_service.py)
- [src/tests/_internal/server/services/jobs/configurators/test_task.py](src/tests/_internal/server/services/jobs/configurators/test_task.py)
- [src/tests/_internal/server/services/test_instances.py](src/tests/_internal/server/services/test_instances.py)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the `dstack` project. It serves as a technical reference for onboarding engineers to bridge the gap between high-level concepts and their implementation in the code.

## Core Concepts

### Run
A **Run** is the top-level unit of workload orchestration. It represents a user's request to execute a configuration (Task, Service, or Dev Environment). A single Run can consist of multiple Jobs (e.g., multi-node training).
*   **Code Entity:** `RunSpec` [src/dstack/_internal/core/models/runs.py:44](), `RunModel` [src/dstack/_internal/server/models.py:126]()
*   **State Machine:** Managed by `RunStatus` [src/dstack/_internal/core/models/runs.py:45]() (SUBMITTED, RUNNING, DONE, FAILED, etc.).

### Job
A **Job** is a single unit of execution within a Run that maps to a specific compute resource (e.g., a single VM or a Pod).
*   **Code Entity:** `JobSpec` [src/dstack/_internal/core/models/runs.py:40](), `JobModel` [src/dstack/_internal/server/models.py:119]()
*   **Provisioning:** `JobProvisioningData` contains the metadata required to connect to the allocated resource, such as `instance_id` and `ip_address` [src/dstack/_internal/core/models/runs.py:83]().

### Fleet
A **Fleet** is a pool of compute resources (instances) managed as a single entity. Fleets can be cloud-based (automatically provisioned) or SSH-based (on-prem servers added manually).
*   **Code Entity:** `FleetSpec` [src/dstack/_internal/core/models/fleets.py:41](), `FleetModel` [src/dstack/_internal/server/models.py:112]()
*   **Logic:** Fleets handle the reconciliation of desired instance counts versus actual running instances.

### Gateway
A **Gateway** acts as a load balancer and HTTPS terminator for Services. It routes external traffic to the appropriate Run instances.
*   **Code Entity:** `GatewayConfiguration` [src/dstack/_internal/core/models/gateways.py:50](), `GatewayModel` [src/dstack/_internal/server/models.py:114]()

---
**Sources:** [src/dstack/_internal/core/models/runs.py:40-90](), [src/dstack/_internal/server/models.py:112-126](), [src/dstack/_internal/core/models/fleets.py:41-46](), [src/dstack/_internal/core/models/gateways.py:50-55]()

## Execution Layer Jargon

### Runner
The **Runner** is a Go-based binary (`dstack-runner`) that executes inside the provisioned instance. It is responsible for cloning repositories, setting up environment variables, and managing the lifecycle of the actual user command.
*   **Code Entity:** `runner/cmd/runner/main.go`(), `RunExecutor` (internal logic).
*   **Communication:** Listens on `DSTACK_RUNNER_HTTP_PORT` (default 3000) [src/dstack/_internal/core/backends/base/compute.py:25]().

### Shim
The **Shim** is a Go-based binary (`dstack-shim`) that manages Docker containers on the instance. It abstracts the container runtime, handles GPU device mapping, and provides an API for the Runner to start/stop tasks.
*   **Code Entity:** `DockerRunner` [runner/internal/shim/docker.go:150](), `runner/cmd/shim/main.go`().
*   **Key Function:** `restoreStateFromContainers` [runner/internal/shim/docker.go:212]() allows the shim to recover its internal state (task tracking) if the process restarts.

### Task (Shim Context)
In the context of the Shim, a **Task** usually refers to a specific Docker container managed by the `DockerRunner`.
*   **Code Entity:** `LabelKeyIsTask` [runner/internal/shim/docker.go:46](), `TaskStorage` [runner/internal/shim/docker.go:159]().

### GPU Lock
A mechanism within the Shim to ensure that GPU devices are not over-subscribed when multiple containers (tasks) are launched on the same instance.
*   **Code Entity:** `GpuLock` [runner/internal/shim/docker.go:187]().

---
**Sources:** [runner/internal/shim/docker.go:40-230](), [src/dstack/_internal/core/backends/base/compute.py:25-57]()

## Architecture Mapping Diagrams

### From Configuration to Provisioning
The following diagram bridges the "Natural Language Space" (YAML/CLI) to the "Code Entity Space" (Models/Services).

```mermaid
graph TD
    subgraph "Natural Language Space"
        YAML["dstack.yml (Task/Service)"]
        CLI["dstack apply"]
    end

    subgraph "Code Entity Space (Python Server)"
        Parser["parse_run_configuration()"]
        Configurator["BaseRunConfigurator"]
        Plan["RunPlan"]
        RunSpec["RunSpec"]
        JobSpec["JobSpec"]
    end

    subgraph "Backend Space"
        Compute["AWSCompute / GCPCompute"]
        ProvData["JobProvisioningData"]
    end

    YAML --> Parser
    CLI --> Configurator
    Parser --> Configurator
    Configurator --> Plan
    Plan --> RunSpec
    RunSpec --> JobSpec
    JobSpec --> Compute
    Compute --> ProvData
```
**Sources:** [src/dstack/_internal/cli/services/configurators/run.py:87-150](), [src/dstack/_internal/core/models/runs.py:40-88](), [src/dstack/_internal/core/backends/base/compute.py:140-156]()

### Instance Lifecycle: Server to Runner
This diagram shows how system components interact using specific code identifiers.

```mermaid
graph LR
    subgraph "dstack Server"
        Orchestrator["JobProcessor"]
        DB[("SQLAlchemy: RunModel/JobModel")]
    end

    subgraph "Cloud VM"
        Shim["dstack-shim (DockerRunner)"]
        Runner["dstack-runner (RunExecutor)"]
        Docker["Docker Engine"]
    end

    Orchestrator -- "HTTP / API" --> Runner
    Runner -- "ShimClient" --> Shim
    Shim -- "Docker API" --> Docker
    Orchestrator -- "Update Status" --> DB
    Runner -- "Heartbeat" --> Orchestrator
```
**Sources:** [runner/internal/shim/docker.go:150-200](), [src/dstack/_internal/server/models.py:119-126](), [src/dstack/_internal/core/backends/base/compute.py:55-58]()

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Backend** | Abstraction layer for cloud providers (AWS, GCP, etc.) or K8s. | `Compute` [src/dstack/_internal/core/backends/base/compute.py:105]() |
| **Offer** | A specific hardware configuration (CPU, RAM, GPU) and its price. | `InstanceOffer` [src/dstack/_internal/core/models/instances.py:37]() |
| **Catalog** | The global database of GPU instances provided by `gpuhunt`. | `get_catalog_offers` [src/dstack/_internal/core/backends/base/offers.py:45]() |
| **PD Disaggregation** | Pattern where a Service router is separated from its replicas. | `ReplicaGroupRouterConfig` [src/dstack/_internal/core/models/configurations.py:33]() |
| **Placement Group** | Strategy for instance locality (e.g., `CLUSTER` for low latency). | `PlacementGroup` [src/dstack/_internal/core/models/placement.py:41]() |
| **Spot Policy** | Logic for handling preemptible/spot instances. | `SpotPolicy` [src/dstack/_internal/core/models/profiles.py:42]() |
| **User Data** | The cloud-init script used to bootstrap the `dstack-shim`. | `get_user_data` [src/dstack/_internal/core/backends/base/compute.py:40]() |

---
**Sources:** [src/dstack/_internal/core/backends/base/compute.py:105-130](), [src/dstack/_internal/core/models/configurations.py:33-70](), [src/dstack/_internal/core/models/runs.py:40-85]()