<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/prefect · page 8 Integrations · fetched 2026-11-19 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/prefect-aws/index.mdx](docs/integrations/prefect-aws/index.mdx)
- [docs/integrations/prefect-azure/index.mdx](docs/integrations/prefect-azure/index.mdx)
- [docs/integrations/prefect-bitbucket/index.mdx](docs/integrations/prefect-bitbucket/index.mdx)
- [docs/integrations/prefect-dask/index.mdx](docs/integrations/prefect-dask/index.mdx)
- [docs/integrations/prefect-dbt/index.mdx](docs/integrations/prefect-dbt/index.mdx)
- [docs/integrations/prefect-docker/index.mdx](docs/integrations/prefect-docker/index.mdx)
- [docs/integrations/prefect-email/index.mdx](docs/integrations/prefect-email/index.mdx)
- [docs/integrations/prefect-gcp/gcp-worker-guide.mdx](docs/integrations/prefect-gcp/gcp-worker-guide.mdx)
- [docs/integrations/prefect-gcp/index.mdx](docs/integrations/prefect-gcp/index.mdx)
- [docs/integrations/prefect-github/index.mdx](docs/integrations/prefect-github/index.mdx)
- [docs/integrations/prefect-gitlab/index.mdx](docs/integrations/prefect-gitlab/index.mdx)
- [docs/integrations/prefect-kubernetes/index.mdx](docs/integrations/prefect-kubernetes/index.mdx)
- [docs/integrations/prefect-ray/index.mdx](docs/integrations/prefect-ray/index.mdx)
- [docs/integrations/prefect-shell/index.mdx](docs/integrations/prefect-shell/index.mdx)
- [docs/integrations/prefect-slack/index.mdx](docs/integrations/prefect-slack/index.mdx)
- [docs/integrations/prefect-snowflake/index.mdx](docs/integrations/prefect-snowflake/index.mdx)
- [docs/integrations/prefect-sqlalchemy/index.mdx](docs/integrations/prefect-sqlalchemy/index.mdx)
- [docs/v3/advanced/self-hosted.mdx](docs/v3/advanced/self-hosted.mdx)
- [docs/v3/advanced/server-helm.mdx](docs/v3/advanced/server-helm.mdx)
- [docs/v3/how-to-guides/self-hosted/server-cli.mdx](docs/v3/how-to-guides/self-hosted/server-cli.mdx)
- [src/integrations/prefect-aws/README.md](src/integrations/prefect-aws/README.md)
- [src/integrations/prefect-aws/pyproject.toml](src/integrations/prefect-aws/pyproject.toml)
- [src/integrations/prefect-azure/README.md](src/integrations/prefect-azure/README.md)
- [src/integrations/prefect-azure/prefect_azure/plugins.py](src/integrations/prefect-azure/prefect_azure/plugins.py)
- [src/integrations/prefect-azure/prefect_azure/settings.py](src/integrations/prefect-azure/prefect_azure/settings.py)
- [src/integrations/prefect-azure/pyproject.toml](src/integrations/prefect-azure/pyproject.toml)
- [src/integrations/prefect-azure/tests/test_plugins.py](src/integrations/prefect-azure/tests/test_plugins.py)
- [src/integrations/prefect-bitbucket/pyproject.toml](src/integrations/prefect-bitbucket/pyproject.toml)
- [src/integrations/prefect-dask/prefect_dask/__init__.py](src/integrations/prefect-dask/prefect_dask/__init__.py)
- [src/integrations/prefect-dask/prefect_dask/client.py](src/integrations/prefect-dask/prefect_dask/client.py)
- [src/integrations/prefect-dask/prefect_dask/task_runners.py](src/integrations/prefect-dask/prefect_dask/task_runners.py)
- [src/integrations/prefect-dask/pyproject.toml](src/integrations/prefect-dask/pyproject.toml)
- [src/integrations/prefect-dask/tests/conftest.py](src/integrations/prefect-dask/tests/conftest.py)
- [src/integrations/prefect-dask/tests/test_client.py](src/integrations/prefect-dask/tests/test_client.py)
- [src/integrations/prefect-dask/tests/test_task_runners.py](src/integrations/prefect-dask/tests/test_task_runners.py)
- [src/integrations/prefect-dask/tests/test_utils.py](src/integrations/prefect-dask/tests/test_utils.py)
- [src/integrations/prefect-databricks/pyproject.toml](src/integrations/prefect-databricks/pyproject.toml)
- [src/integrations/prefect-dbt/pyproject.toml](src/integrations/prefect-dbt/pyproject.toml)
- [src/integrations/prefect-docker/pyproject.toml](src/integrations/prefect-docker/pyproject.toml)
- [src/integrations/prefect-email/pyproject.toml](src/integrations/prefect-email/pyproject.toml)
- [src/integrations/prefect-gcp/pyproject.toml](src/integrations/prefect-gcp/pyproject.toml)
- [src/integrations/prefect-github/pyproject.toml](src/integrations/prefect-github/pyproject.toml)
- [src/integrations/prefect-gitlab/pyproject.toml](src/integrations/prefect-gitlab/pyproject.toml)
- [src/integrations/prefect-kubernetes/pyproject.toml](src/integrations/prefect-kubernetes/pyproject.toml)
- [src/integrations/prefect-ray/prefect_ray/task_runners.py](src/integrations/prefect-ray/prefect_ray/task_runners.py)
- [src/integrations/prefect-ray/pyproject.toml](src/integrations/prefect-ray/pyproject.toml)
- [src/integrations/prefect-ray/tests/test_task_runners.py](src/integrations/prefect-ray/tests/test_task_runners.py)
- [src/integrations/prefect-shell/pyproject.toml](src/integrations/prefect-shell/pyproject.toml)
- [src/integrations/prefect-sqlalchemy/pyproject.toml](src/integrations/prefect-sqlalchemy/pyproject.toml)
- [src/integrations/prefect-sqlalchemy/tests/conftest.py](src/integrations/prefect-sqlalchemy/tests/conftest.py)

</details>



Prefect integrations are first-party packages designed to extend the core orchestration engine with support for specific cloud providers, data tools, and infrastructure platforms. These integrations provide pre-built [Blocks](/v3/develop/blocks), [Flows](/v3/develop/write-flows), and [Tasks](/v3/develop/write-tasks) that handle common patterns, authentication, and observability for external systems [docs/integrations/prefect-dbt/index.mdx:6-7]().

The integration ecosystem is organized into two primary categories:
1.  **Cloud Providers**: Infrastructure-heavy integrations for running workloads and managing cloud-native resources.
2.  **Data Tools**: Transformation, compute, and version control integrations for data engineering workflows.

### Integration Architecture

Integrations typically register themselves as collections within the Prefect ecosystem using entry points defined in their respective `pyproject.toml` files [src/integrations/prefect-aws/pyproject.toml:64-68](). This allows the Prefect CLI to discover and register block types from the integration module via commands like `prefect block register -m <module_name>` [docs/integrations/prefect-azure/index.mdx:42-44]().

#### Code Entity Mapping: Integration Structure
The following diagram illustrates how integration packages bridge the gap between high-level cloud services and Prefect's internal abstractions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AWS ECS Service"]
        B["Azure Blob Storage"]
        C["dbt Cloud Job"]
    end

    subgraph "Code Entity Space"
        A --> D["prefect_aws.workers.ECSWorker"]
        B --> E["prefect_azure.blob_storage.AzureBlobStorageCredentials"]
        C --> F["prefect_dbt.cloud.jobs.DbtCloudJob"]

        D -.-> G["prefect.client.schemas.objects.WorkPool"]
        E -.-> H["prefect.blocks.core.Block"]
        F -.-> H
    end
```
**Sources:** [src/integrations/prefect-aws/pyproject.toml:6-7](), [docs/integrations/prefect-azure/index.mdx:53-55](), [docs/integrations/prefect-dbt/index.mdx:57-58]()

---

## Cloud Provider Integrations

Cloud integrations provide the infrastructure necessary to execute flows in managed environments. They often include specialized **Workers** for container orchestration and **Blocks** for storage and secret management.

*   **AWS**: Includes support for `ECSWorker` infrastructure, `S3Bucket` storage, and `AwsSecret` management via Secrets Manager [docs/integrations/prefect-aws/index.mdx:191-198](). It also supports experimental RDS IAM authentication [docs/integrations/prefect-aws/index.mdx:133-135]().
*   **GCP**: Supports execution on **Cloud Run** and **Vertex AI**, along with `GcsBucket` for storage and `BigQueryWarehouse` for data operations [docs/integrations/prefect-gcp/index.mdx:6-8]().
*   **Azure**: Provides `Azure Container Instance` (ACI) support and `Azure Blob Storage` integration [src/integrations/prefect-azure/pyproject.toml:25-33](). Includes experimental Managed Identity authentication for PostgreSQL [docs/integrations/prefect-azure/index.mdx:132-134]().
*   **Kubernetes**: Features a dedicated `KubernetesWorker` and support for `kopf`-based operators to manage pod lifecycles [src/integrations/prefect-kubernetes/pyproject.toml:6-14]().
*   **Docker**: Provides `DockerWorker` for running flow runs in Docker containers [src/integrations/prefect-docker/pyproject.toml:25]().

For details, see [Cloud Provider Integrations](#8.1).

---

## Data Tool Integrations

Data tool integrations focus on the "middle" of the pipeline: compute, transformation, and code management.

### Compute and Transformation
These integrations allow Prefect to offload heavy computation to specialized engines or trigger transformation jobs in dedicated platforms.

| Integration | Primary Code Entities | Purpose |
| :--- | :--- | :--- |
| **dbt** | `PrefectDbtRunner`, `PrefectDbtOrchestrator` | Execute dbt Core with node-level observability or trigger dbt Cloud [docs/integrations/prefect-dbt/index.mdx:46-51](). |
| **Ray** | `RayTaskRunner` | Distribute tasks across a Ray cluster for parallel execution [src/integrations/prefect-ray/prefect_ray/task_runners.py:165-167](). |
| **Dask** | `DaskTaskRunner` | Use `dask.distributed` to scale tasks across multiple machines [src/integrations/prefect-dask/prefect_dask/task_runners.py:152-155](). |
| **Snowflake** | `SnowflakeWorker`, `SnowflakeWarehouse` | Orchestrate tasks on Snowflake's Snowpark Container Services and manage data in Snowflake warehouses [docs/integrations/prefect-snowflake/index.mdx:6-8](). |
| **Databricks** | `DatabricksJob` | Trigger and monitor Databricks jobs [docs/integrations/prefect-databricks/index.mdx:6-8](). |

### Version Control and Storage
Integrations for Git providers allow Prefect to pull flow code directly from repositories during deployment execution.

*   **GitHub/GitLab/Bitbucket**: Provide `Credentials` and `Repository` blocks (e.g., `GitHubRepository`) to handle private repository authentication and directory fetching [docs/integrations/prefect-bitbucket/index.mdx:116-125]().

#### Code Entity Mapping: Task Runners
This diagram shows how specific task runners implement the base `TaskRunner` interface to interact with external compute clusters.

```mermaid
graph LR
    subgraph "Core Engine"
        TR["prefect.task_runners.TaskRunner"]
    end

    subgraph "Integrations"
        RTR["prefect_ray.task_runners.RayTaskRunner"]
        DTR["prefect_dask.task_runners.DaskTaskRunner"]
    end

    RTR -- "inherits from" --> TR
    DTR -- "inherits from" --> TR

    RTR -- "submits to" --> RC["ray.init() / ray://"]
    DTR -- "submits to" --> DC["distributed.Client"]
```
**Sources:** [src/integrations/prefect-ray/prefect_ray/task_runners.py:165-167](), [src/integrations/prefect-dask/prefect_dask/task_runners.py:152-155]()

For details, see [Data Tool Integrations](#8.2).

---

