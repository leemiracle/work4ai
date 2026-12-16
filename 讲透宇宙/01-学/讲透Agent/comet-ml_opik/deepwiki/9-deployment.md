<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 9 Deployment · fetched 2026-11-13 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-backend/config.yml](apps/opik-backend/config.yml)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ConfigurationModule.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ConfigurationModule.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/DatabaseAnalyticsDataModelConfig.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/DatabaseAnalyticsDataModelConfig.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/bi/OpikGuiceyLifecycleEventListener.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/bi/OpikGuiceyLifecycleEventListener.java)
- [apps/opik-backend/src/main/java/com/comet/opik/utils/WeeklyPartitions.java](apps/opik-backend/src/main/java/com/comet/opik/utils/WeeklyPartitions.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadBoundTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadBoundTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadFixtures.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadFixtures.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksUnregisteredTraceDeleteTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksUnregisteredTraceDeleteTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesLegacyTablePruningMutationTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesLegacyTablePruningMutationTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesPartitionPruningMutationTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesPartitionPruningMutationTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/utils/WeeklyPartitionsTest.java](apps/opik-backend/src/test/java/com/comet/opik/utils/WeeklyPartitionsTest.java)
- [apps/opik-backend/src/test/resources/config-test.yml](apps/opik-backend/src/test/resources/config-test.yml)
- [apps/opik-documentation/documentation/fern/docs-v2/self-host/backup.mdx](apps/opik-documentation/documentation/fern/docs-v2/self-host/backup.mdx)
- [apps/opik-frontend/src/contexts/feature-toggles-provider.tsx](apps/opik-frontend/src/contexts/feature-toggles-provider.tsx)
- [apps/opik-frontend/src/types/feature-toggles.ts](apps/opik-frontend/src/types/feature-toggles.ts)
- [deployment/docker-compose/docker-compose.yaml](deployment/docker-compose/docker-compose.yaml)
- [deployment/helm_chart/opik/README.md](deployment/helm_chart/opik/README.md)
- [deployment/helm_chart/opik/templates/_helpers.tpl](deployment/helm_chart/opik/templates/_helpers.tpl)
- [deployment/helm_chart/opik/templates/additonal-ca-certs.yaml](deployment/helm_chart/opik/templates/additonal-ca-certs.yaml)
- [deployment/helm_chart/opik/templates/chart-pre-upgrade-migration-job.yaml](deployment/helm_chart/opik/templates/chart-pre-upgrade-migration-job.yaml)
- [deployment/helm_chart/opik/templates/clickhouse-backup-cronjob.yaml](deployment/helm_chart/opik/templates/clickhouse-backup-cronjob.yaml)
- [deployment/helm_chart/opik/templates/clickhouse_restore_job.yaml](deployment/helm_chart/opik/templates/clickhouse_restore_job.yaml)
- [deployment/helm_chart/opik/templates/clickhouseinstallation.yaml](deployment/helm_chart/opik/templates/clickhouseinstallation.yaml)
- [deployment/helm_chart/opik/templates/configmap-backend.yaml](deployment/helm_chart/opik/templates/configmap-backend.yaml)
- [deployment/helm_chart/opik/templates/demo-data-generator-job.yaml](deployment/helm_chart/opik/templates/demo-data-generator-job.yaml)
- [deployment/helm_chart/opik/templates/deployment.yaml](deployment/helm_chart/opik/templates/deployment.yaml)
- [deployment/helm_chart/opik/templates/hpa.yaml](deployment/helm_chart/opik/templates/hpa.yaml)
- [deployment/helm_chart/opik/templates/ingress.yaml](deployment/helm_chart/opik/templates/ingress.yaml)
- [deployment/helm_chart/opik/templates/networkpolicies.yaml](deployment/helm_chart/opik/templates/networkpolicies.yaml)
- [deployment/helm_chart/opik/templates/service.yaml](deployment/helm_chart/opik/templates/service.yaml)
- [deployment/helm_chart/opik/templates/serviceaccount.yaml](deployment/helm_chart/opik/templates/serviceaccount.yaml)
- [deployment/helm_chart/opik/tests/alerts_eventbridge_test.yaml](deployment/helm_chart/opik/tests/alerts_eventbridge_test.yaml)
- [deployment/helm_chart/opik/tests/clickhouse_security_context_test.yaml](deployment/helm_chart/opik/tests/clickhouse_security_context_test.yaml)
- [deployment/helm_chart/opik/tests/cluster_topology_test.yaml](deployment/helm_chart/opik/tests/cluster_topology_test.yaml)
- [deployment/helm_chart/opik/tests/configmap_env_test.yaml](deployment/helm_chart/opik/tests/configmap_env_test.yaml)
- [deployment/helm_chart/opik/tests/tiered_storage_test.yaml](deployment/helm_chart/opik/tests/tiered_storage_test.yaml)
- [deployment/helm_chart/opik/values.yaml](deployment/helm_chart/opik/values.yaml)

</details>



This page provides an overview of the deployment options for Opik: Comet Cloud (managed service), Kubernetes via Helm (self-hosted production), and Docker Compose (local development and small-scale testing). Each deployment option shares the same core architecture but differs in operational characteristics, scaling capabilities, and management overhead.

For detailed deployment configuration, see:
- [Kubernetes and Helm Deployment](#9.1) — Describe the Helm chart structure, values.yaml configuration options, deployment templates, ClickHouse installation, pre-upgrade migration jobs, network policies, and HPA configuration.
- [Docker Compose and Local Dev Setup](#9.2) — Describe the Docker Compose service definitions, opik.sh and opik.ps1 management scripts, Docker Compose profiles, the dev-runner scripts for local development, and multi-worktree support.
- [Infrastructure Services Configuration](#9.3) — Describe configuration of MySQL, ClickHouse, Redis, ZooKeeper, and MinIO, including how they are configured for both Helm and Docker Compose deployments.
- [Telemetry, Usage Reporting and Data Migrations](#9.4) — BI/usage reporting jobs, installation reports, demo data generation, and operational data migrations such as traces-local-v2 cutover.

## Deployment Options Architecture

The following diagram bridges the high-level deployment modes to the specific configuration files and scripts found in the codebase.

```mermaid
graph TB
    subgraph "Development: Docker Compose"
        DCScript["opik.sh [deployment/docker-compose/README.md:134]()"]
        DCConfig["docker-compose.yaml [deployment/docker-compose/docker-compose.yaml:1]()"]
        DCProfiles["Profiles: backend, opik, opik-otel [deployment/docker-compose/README.md:12-18]()"]
    end
    
    subgraph "Production: Kubernetes"
        HelmRepo["Helm Repo: comet-ml.github.io/opik/ [deployment/helm_chart/opik/README.md:39]()"]
        HelmChart["Helm Chart: deployment/helm_chart/opik/ [deployment/helm_chart/opik/README.md:60]()"]
        K8sResources["Templates: deployment.yaml, service.yaml [deployment/helm_chart/opik/templates/deployment.yaml:5]()"]
    end
    
    subgraph "Cloud: Comet.com"
        CloudUI["Managed UI: comet.com/opik"]
        CloudAPI["Managed API: comet.com/opik/api"]
    end
    
    Developer["Developer"] --> DCScript
    DCScript --> DCProfiles
    DCProfiles --> DCConfig
    
    Operations["Operations Team"] --> HelmRepo
    HelmRepo --> HelmChart
    HelmChart --> K8sResources
    
    EndUser["End User"] --> CloudUI
    SDKUser["SDK User"] --> CloudAPI
```

Sources: [deployment/docker-compose/docker-compose.yaml:1-3]() , [deployment/helm_chart/opik/README.md:39-60](), [deployment/docker-compose/README.md:12-18](), [deployment/helm_chart/opik/templates/deployment.yaml:5-7]()

## Shared System Architecture

All deployment options deploy a consistent set of application and infrastructure services. The backend is built using the Dropwizard framework and relies on a specific set of data stores.

**Opik Component Architecture**

```mermaid
graph TB
    subgraph "Application Services"
        Frontend["opik-frontend [deployment/helm_chart/opik/values.yaml:262]()"]
        Backend["opik-backend [deployment/helm_chart/opik/values.yaml:87]()"]
        PythonBackend["opik-python-backend [deployment/helm_chart/opik/values.yaml:340]()"]
    end
    
    subgraph "Data Infrastructure Services"
        MySQL["mysql:8.4.2 [deployment/docker-compose/docker-compose.yaml:5]()"]
        ClickHouse["clickhouse-server:26.3.16.16 [deployment/docker-compose/docker-compose.yaml:46]()"]
        Redis["redis:7.2.4 [deployment/docker-compose/docker-compose.yaml:22]()"]
        MinIO["minio:RELEASE.2025-10-15T17-29-55Z [deployment/docker-compose/docker-compose.yaml:117]()"]
        Zookeeper["zookeeper:3.9.4 [deployment/docker-compose/docker-compose.yaml:77]()"]
    end
    
    Frontend -->|Proxy /api/*| Backend
    Backend -->|PYTHON_EVALUATOR_URL| PythonBackend
    Backend -->|STATE_DB_URL| MySQL
    Backend -->|ANALYTICS_DB_HOST| ClickHouse
    Backend -->|REDIS_URL| Redis
    Backend -->|S3_BUCKET| MinIO
    ClickHouse -->|Zookeeper Nodes| Zookeeper
```

Sources: [deployment/docker-compose/docker-compose.yaml:1-175](), [deployment/helm_chart/opik/values.yaml:87-340](), [deployment/helm_chart/opik/templates/clickhouseinstallation.yaml:80-84]()

### Service Port Reference

| Service | Port(s) | Purpose |
|---------|---------|---------|
| `opik-frontend` | 5173 | Web UI and API Gateway [deployment/helm_chart/opik/README.md:72]() |
| `opik-backend` | 8080, 8081 | Main API and Admin Port [deployment/helm_chart/opik/values.yaml:208-212]() |
| `opik-python-backend` | 8000 | Evaluators and Optimization [deployment/helm_chart/opik/values.yaml:187]() |
| `mysql` | 3306 | Application State (Projects, Traces) [deployment/docker-compose/docker-compose.yaml:158]() |
| `clickhouse` | 8123, 9000 | Analytics and Feedback Scores [deployment/docker-compose/docker-compose.yaml:62]() |
| `redis` | 6379 | Caching and Async Streams [deployment/docker-compose/docker-compose.yaml:27]() |
| `minio` | 9000, 9090 | Object Storage and Console [deployment/docker-compose/docker-compose.yaml:115-117]() |

## Docker Compose Deployment

Docker Compose is the primary method for local development and small-scale testing. It utilizes service profiles to manage complexity and resource usage.

- **Launcher Scripts**: The `opik.sh` (Linux/macOS) script provides a high-level interface for managing the Docker stack, including port overrides via `NGINX_PORT` [deployment/docker-compose/README.md:130-134]().
- **Profiles**: Supports `backend`, `opik`, `guardrails`, and `opik-otel` profiles to selectively start components [deployment/docker-compose/README.md:12-18]().
- **Multi-Worktree Support**: Port variables like `MYSQL_PORT` and `REDIS_PORT` can be set automatically for isolation [deployment/docker-compose/docker-compose.override.yaml:1-25]().

For details, see [Docker Compose and Local Dev Setup](#9.2).

Sources: [deployment/docker-compose/README.md:12-18](), [deployment/docker-compose/docker-compose.override.yaml:1-44]()

## Kubernetes and Helm Deployment

For production environments, Opik provides a comprehensive Helm chart designed for high availability and scalability.

- **Helm Chart**: Located at `deployment/helm_chart/opik`, it manages the deployment of all application components and their dependencies [deployment/helm_chart/opik/README.md:1-5]().
- **Migrations**: Uses init containers like `backend-migrations` to run `run_db_migrations.sh` before the main application starts [deployment/helm_chart/opik/templates/deployment.yaml:133-138]().
- **ClickHouse Operator**: Uses the Altinity ClickHouse Operator to manage ClickHouse clusters via the `ClickHouseInstallation` CRD [deployment/helm_chart/opik/templates/clickhouseinstallation.yaml:1-12]().
- **Ingress & Security**: Supports Ingress configuration for external access and `ca-cert-injection` for custom trust stores [deployment/helm_chart/opik/templates/deployment.yaml:48-50](), [deployment/helm_chart/opik/templates/additonal-ca-certs.yaml:1-12]().

For details, see [Kubernetes and Helm Deployment](#9.1).

Sources: [deployment/helm_chart/opik/README.md:1-5](), [deployment/helm_chart/opik/templates/deployment.yaml:133-156](), [deployment/helm_chart/opik/templates/clickhouseinstallation.yaml:1-12](), [deployment/helm_chart/opik/templates/additonal-ca-certs.yaml:1-12]()

## Infrastructure Services

Opik relies on several specialized infrastructure services that must be configured correctly for stability and performance.

- **State Management**: MySQL is used for relational application state, configured via `STATE_DB_URL` [deployment/helm_chart/opik/values.yaml:166]().
- **Analytics**: ClickHouse handles high-volume trace and span data, configured via `ANALYTICS_DB_HOST` [deployment/helm_chart/opik/values.yaml:172](). The `OpikConfiguration` class defines how these database connections are managed [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:21-30]().
- **Async Processing**: Redis facilitates asynchronous scoring and background tasks [deployment/docker-compose/docker-compose.yaml:21-25]().
- **Object Storage**: MinIO (or AWS S3) is used for large binary objects and attachments, with support for IAM roles in EKS [deployment/docker-compose/docker-compose.yaml:110-146]().

For details, see [Infrastructure Services Configuration](#9.3).

Sources: [deployment/helm_chart/opik/values.yaml:165-180](), [deployment/docker-compose/docker-compose.yaml:21-114](), [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:21-30]()

## Telemetry, Usage Reporting and Data Migrations

Opik includes mechanisms for telemetry, usage reporting, and operational data migrations to ensure data integrity and provide insights into platform usage.

- **Installation Reports**: The `InstallationReportService` reports installation details, which can be enabled or disabled via configuration [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/bi/OpikGuiceyLifecycleEventListener.java:90-93]().
- **Usage Reporting Jobs**: Scheduled jobs, such as those configured in `OpikGuiceyLifecycleEventListener`, handle daily usage reports [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/bi/OpikGuiceyLifecycleEventListener.java:105-114]().
- **Demo Data Generation**: A `demoDataJob` can be enabled in the Helm chart to populate the instance with sample data [deployment/helm_chart/opik/values.yaml:28-29]().
- **Operational Data Migrations**: The platform supports complex data migrations, such as the cutover of trace analytics columns to non-nullable, sentinel-defaulted forms, managed by flags like `traceColumnsNonNullable` in `DatabaseAnalyticsDataModelConfig` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/DatabaseAnalyticsDataModelConfig.java:10-85](). Pre-upgrade migration jobs are also part of the Helm chart to handle schema changes [deployment/helm_chart/opik/templates/chart-pre-upgrade-migration-job.yaml:1-12]().

For details, see [Telemetry, Usage Reporting and Data Migrations](#9.4).

Sources: [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/bi/OpikGuiceyLifecycleEventListener.java:90-114](), [deployment/helm_chart/opik/values.yaml:28-29](), [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/DatabaseAnalyticsDataModelConfig.java:10-85](), [deployment/helm_chart/opik/templates/chart-pre-upgrade-migration-job.yaml:1-12]()

---

