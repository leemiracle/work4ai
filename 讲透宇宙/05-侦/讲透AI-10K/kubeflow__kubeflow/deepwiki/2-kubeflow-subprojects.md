<!-- source: DeepWiki mcp.deepwiki.com · repo kubeflow/kubeflow · page 2 Kubeflow Subprojects · fetched 2026-11-19 -->

# Kubeflow Subprojects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)

</details>



This page provides a high-level overview of the independently developed subprojects that collectively form the Kubeflow platform. Kubeflow is not a single monolithic application but a federated ecosystem of specialized tools designed to handle every stage of the AI lifecycle on Kubernetes [README.md:13-15]().

## Modular Development Model

Kubeflow follows a distributed development model where the `kubeflow/kubeflow` meta-repository serves primarily as a metadata gateway and overview portal [README.md:26-28](). Actual code development, issue tracking, and releases occur within individual subproject repositories. This allows each component to maintain its own release cadence and specialized Working Group (WG) focus while remaining composable within the broader Kubeflow Community Distribution [README.md:11-13]().

The following diagram illustrates the relationship between the central gateway and the distributed subproject repositories.

### Subproject Repository Topology
```mermaid
graph TD
    subgraph "MetaRepository"
        [kubeflow/kubeflow]
    end

    subgraph "PlatformUI"
        [kubeflow/dashboard]
        [kubeflow/notebooks]
    end

    subgraph "TrainingOrchestration"
        [kubeflow/trainer]
        [kubeflow/pipelines]
        [kubeflow/mpi-operator]
        [kubeflow/spark-operator]
    end

    subgraph "AutoMLServing"
        [kubeflow/katib]
        [kserve/kserve]
        [kubeflow/hub]
        [kubeflow/sdk]
    end

    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/dashboard]
    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/trainer]
    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/katib]
    [kubeflow/kubeflow] -->|MetadataGateway| [kubeflow/pipelines]
```
Sources: [README.md:26-30](), [.github/ISSUE_TEMPLATE/config.yml:15-61]()

## Subproject Categories

To manage the complexity of the platform, subprojects are grouped into logical categories based on their role in the AI lifecycle.

### Platform and UI Subprojects
These subprojects provide the user-facing interface and administrative foundation of Kubeflow.
*   **Central Dashboard**: The primary web interface for interacting with Kubeflow components (`kubeflow/dashboard`) [.github/ISSUE_TEMPLATE/config.yml:67-69]().
*   **Profile Controller**: Manages multi-user isolation and user namespaces (co-located with the dashboard repository) [.github/ISSUE_TEMPLATE/config.yml:71-73]().
*   **Kubeflow Notebooks**: Provides managed Jupyter, RStudio, and VS Code environments (`kubeflow/notebooks`) [.github/ISSUE_TEMPLATE/config.yml:43-45]().

For details, see [Platform and UI Subprojects](#2.1).

Sources: [README.md:20-21](), [.github/ISSUE_TEMPLATE/config.yml:43-74]()

### ML Training and Orchestration Subprojects
These subprojects focus on the execution of machine learning workloads and the automation of data science pipelines.
*   **Kubeflow Trainer**: The next-generation operator for distributed model training (`kubeflow/trainer`) [.github/ISSUE_TEMPLATE/config.yml:63-65]().
*   **Kubeflow Pipelines (KFP)**: Orchestrates end-to-end ML workflows (`kubeflow/pipelines`) [.github/ISSUE_TEMPLATE/config.yml:47-49]().
*   **Specialized Operators**: Includes the **MPI Operator** (`kubeflow/mpi-operator`) and the **Spark Operator** (`kubeflow/spark-operator`) for specialized distributed computing workloads [.github/ISSUE_TEMPLATE/config.yml:39-42](), [.github/ISSUE_TEMPLATE/config.yml:55-58]().

For details, see [ML Training and Orchestration Subprojects](#2.2).

Sources: [README.md:20-21](), [.github/ISSUE_TEMPLATE/config.yml:39-66]()

### AutoML, Serving, and SDK Subprojects
These subprojects cover advanced model optimization, production deployment, and developer tooling.
*   **Katib**: Handles hyperparameter tuning, neural architecture search, and general AutoML (`kubeflow/katib`) [.github/ISSUE_TEMPLATE/config.yml:19-22]().
*   **KServe**: Provides high-performance, scalable model serving and inference (`kserve/kserve`) [.github/ISSUE_TEMPLATE/config.yml:15-18]().
*   **Kubeflow Hub**: (Formerly Model Registry) Manages model storage, versioning, and metadata (`kubeflow/hub`) [.github/ISSUE_TEMPLATE/config.yml:27-30]().
*   **Kubeflow SDK**: The Python client library for programmatic interaction with the platform (`kubeflow/sdk`) [.github/ISSUE_TEMPLATE/config.yml:51-54]().
*   **Extensions and Integrations**: Includes MLflow integration (`kubeflow/mlflow-integration`) and MCP server implementations (`kubeflow/mcp-server`) [.github/ISSUE_TEMPLATE/config.yml:31-38]().

For details, see [AutoML, Serving, and SDK Subprojects](#2.3).

Sources: [README.md:20-21](), [.github/ISSUE_TEMPLATE/config.yml:15-38](), [.github/ISSUE_TEMPLATE/config.yml:51-54]()

## Integration and Issue Routing

Because development is decentralized, the Kubeflow project uses a structured routing system defined in `.github/ISSUE_TEMPLATE/config.yml` to direct user issues to the appropriate subproject repository trackers.

### Issue Routing Configuration
```mermaid
graph LR
    [config_yml] -->|DashboardProfile| [kubeflow/dashboard]
    [config_yml] -->|Training| [kubeflow/trainer]
    [config_yml] -->|Inference| [kserve/kserve]
    [config_yml] -->|Pipelines| [kubeflow/pipelines]
    [config_yml] -->|AutoML| [kubeflow/katib]
    [config_yml] -->|ModelRegistry| [kubeflow/hub]
```
Sources: [.github/ISSUE_TEMPLATE/config.yml:1-77]()

| Subproject | Repository Path | Issue Tracker |
| :--- | :--- | :--- |
| **Central Dashboard** | `kubeflow/dashboard` | [.github/ISSUE_TEMPLATE/config.yml:67-69]() |
| **Profile Controller** | `kubeflow/dashboard` | [.github/ISSUE_TEMPLATE/config.yml:71-73]() |
| **Notebooks** | `kubeflow/notebooks` | [.github/ISSUE_TEMPLATE/config.yml:43-45]() |
| **Trainer** | `kubeflow/trainer` | [.github/ISSUE_TEMPLATE/config.yml:63-65]() |
| **Pipelines** | `kubeflow/pipelines` | [.github/ISSUE_TEMPLATE/config.yml:47-49]() |
| **Katib** | `kubeflow/katib` | [.github/ISSUE_TEMPLATE/config.yml:19-21]() |
| **KServe** | `kserve/kserve` | [.github/ISSUE_TEMPLATE/config.yml:15-17]() |
| **Hub / Model Registry** | `kubeflow/hub` | [.github/ISSUE_TEMPLATE/config.yml:27-29]() |
| **MLflow Integration** | `kubeflow/mlflow-integration` | [.github/ISSUE_TEMPLATE/config.yml:31-33]() |
| **SDK** | `kubeflow/sdk` | [.github/ISSUE_TEMPLATE/config.yml:51-53]() |

Sources: [README.md:26-30](), [.github/ISSUE_TEMPLATE/config.yml:1-77]()

---

