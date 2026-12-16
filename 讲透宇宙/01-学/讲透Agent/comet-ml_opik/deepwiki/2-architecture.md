<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 2 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-backend/Dockerfile](apps/opik-backend/Dockerfile)
- [apps/opik-backend/config.yml](apps/opik-backend/config.yml)
- [apps/opik-backend/install_rds_cert.sh](apps/opik-backend/install_rds_cert.sh)
- [apps/opik-backend/pom.xml](apps/opik-backend/pom.xml)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ConfigurationModule.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ConfigurationModule.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/DatabaseAnalyticsDataModelConfig.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/DatabaseAnalyticsDataModelConfig.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/bi/OpikGuiceyLifecycleEventListener.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/bi/OpikGuiceyLifecycleEventListener.java)
- [apps/opik-backend/src/main/java/com/comet/opik/utils/WeeklyPartitions.java](apps/opik-backend/src/main/java/com/comet/opik/utils/WeeklyPartitions.java)
- [apps/opik-backend/src/main/resources/liquibase/db-app-state/migrations/000066_seed_default_environments.sql](apps/opik-backend/src/main/resources/liquibase/db-app-state/migrations/000066_seed_default_environments.sql)
- [apps/opik-backend/src/main/resources/liquibase/db-app-state/migrations/000067_reseed_default_environment_colors.sql](apps/opik-backend/src/main/resources/liquibase/db-app-state/migrations/000067_reseed_default_environment_colors.sql)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadBoundTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadBoundTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadFixtures.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksReadFixtures.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksUnregisteredTraceDeleteTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/SpanWeeksUnregisteredTraceDeleteTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesLegacyTablePruningMutationTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesLegacyTablePruningMutationTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesPartitionPruningMutationTest.java](apps/opik-backend/src/test/java/com/comet/opik/infrastructure/TracesPartitionPruningMutationTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/utils/WeeklyPartitionsTest.java](apps/opik-backend/src/test/java/com/comet/opik/utils/WeeklyPartitionsTest.java)
- [apps/opik-backend/src/test/resources/config-test.yml](apps/opik-backend/src/test/resources/config-test.yml)
- [apps/opik-documentation/documentation/fern/docs-v2/self-host/backup.mdx](apps/opik-documentation/documentation/fern/docs-v2/self-host/backup.mdx)
- [apps/opik-frontend/Dockerfile](apps/opik-frontend/Dockerfile)
- [apps/opik-frontend/src/contexts/feature-toggles-provider.tsx](apps/opik-frontend/src/contexts/feature-toggles-provider.tsx)
- [apps/opik-frontend/src/lib/rules.ts](apps/opik-frontend/src/lib/rules.ts)
- [apps/opik-frontend/src/types/feature-toggles.ts](apps/opik-frontend/src/types/feature-toggles.ts)
- [apps/opik-guardrails-backend/Dockerfile](apps/opik-guardrails-backend/Dockerfile)
- [apps/opik-guardrails-backend/entrypoint.sh](apps/opik-guardrails-backend/entrypoint.sh)
- [apps/opik-guardrails-backend/opik_guardrails/__init__.py](apps/opik-guardrails-backend/opik_guardrails/__init__.py)
- [apps/opik-guardrails-backend/opik_guardrails/api/routes.py](apps/opik-guardrails-backend/opik_guardrails/api/routes.py)
- [apps/opik-guardrails-backend/requirements.txt](apps/opik-guardrails-backend/requirements.txt)
- [apps/opik-python-backend/Dockerfile](apps/opik-python-backend/Dockerfile)
- [apps/opik-python-backend/README.md](apps/opik-python-backend/README.md)
- [apps/opik-python-backend/entrypoint.sh](apps/opik-python-backend/entrypoint.sh)
- [apps/opik-python-backend/requirements.txt](apps/opik-python-backend/requirements.txt)
- [apps/opik-python-backend/src/opik_backend/__init__.py](apps/opik-python-backend/src/opik_backend/__init__.py)
- [apps/opik-python-backend/src/opik_backend/demo_data.py](apps/opik-python-backend/src/opik_backend/demo_data.py)
- [apps/opik-python-backend/src/opik_backend/demo_data_generator.py](apps/opik-python-backend/src/opik_backend/demo_data_generator.py)
- [apps/opik-python-backend/src/opik_backend/evaluator.py](apps/opik-python-backend/src/opik_backend/evaluator.py)
- [apps/opik-python-backend/src/opik_backend/executor.py](apps/opik-python-backend/src/opik_backend/executor.py)
- [apps/opik-python-backend/src/opik_backend/executor_docker.py](apps/opik-python-backend/src/opik_backend/executor_docker.py)
- [apps/opik-python-backend/src/opik_backend/executor_process.py](apps/opik-python-backend/src/opik_backend/executor_process.py)
- [apps/opik-python-backend/src/opik_backend/process_worker.py](apps/opik-python-backend/src/opik_backend/process_worker.py)
- [apps/opik-python-backend/src/opik_backend/utils/redis_utils.py](apps/opik-python-backend/src/opik_backend/utils/redis_utils.py)
- [apps/opik-python-backend/tests/test_requirements.txt](apps/opik-python-backend/tests/test_requirements.txt)
- [apps/opik-python-backend/tests/unit/test_executor_process_start_method.py](apps/opik-python-backend/tests/unit/test_executor_process_start_method.py)
- [apps/opik-sandbox-executor-python/Dockerfile](apps/opik-sandbox-executor-python/Dockerfile)
- [apps/opik-sandbox-executor-python/requirements.txt](apps/opik-sandbox-executor-python/requirements.txt)
- [deployment/docker-compose/README.md](deployment/docker-compose/README.md)
- [deployment/docker-compose/docker-compose.override.yaml](deployment/docker-compose/docker-compose.override.yaml)
- [deployment/docker-compose/docker-compose.yaml](deployment/docker-compose/docker-compose.yaml)
- [deployment/docker-compose/nginx_default_local.conf](deployment/docker-compose/nginx_default_local.conf)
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
- [scripts/worktree-utils.sh](scripts/worktree-utils.sh)

</details>



## Purpose and Scope

This document describes the high-level system architecture of the Opik platform, including its multi-service design, layered structure, and the separation of concerns between its various backend, frontend, and infrastructure components. For detailed information about specific aspects of the architecture, refer to:

- [Data Model](#2.1) for core domain entities like `Trace`, `Span`, `Project`, `Dataset`, and `Experiment`.
- [System Components](#2.2) for service roles (`opik-backend`, `opik-python-backend`, `opik-frontend`, `opik-guardrails-backend`, `opik-sandbox-executor`) and inter-service communication.
- [Data Storage Layer](#2.3) for the polyglot persistence strategy using MySQL, ClickHouse, Redis, and MinIO.

Sources: [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:1-180](), [apps/opik-backend/config.yml:1-154]()

## System Overview

Opik is a multi-tier platform for LLM observability, evaluation, and optimization. The system is composed of four primary layers:

1. **Client Layer**: SDKs (Python, TypeScript) and OpenTelemetry integrations that instrument LLM applications.
2. **API & Frontend Layer**: A React-based user interface (`opik-frontend`) and an NGINX proxy that routes traffic to the backend.
3. **Backend Services Layer**: A Java/Dropwizard core service (`opik-backend`), specialized Python services for evaluations (`opik-python-backend`), and a secure sandbox for code execution (`opik-sandbox-executor-python`).
4. **Storage Layer**: Persistent data storage optimized for transactional state (MySQL) and high-volume analytics (ClickHouse).

### High-Level Architecture Service Map

```mermaid
graph TB
    subgraph "Client Layer"
        [SDK_PY] -->|"REST /v1/private/*"| [JAVA_BACKEND]
        [SDK_TS] -->|"REST /v1/private/*"| [JAVA_BACKEND]
        [OTEL_INGEST] -->|"OTLP/HTTP"| [JAVA_BACKEND]
    end

    subgraph "API and Frontend Layer"
        [NGINX_FRONTEND] -->|"/api/* proxy"| [JAVA_BACKEND]
        [REACT_APP] --> [NGINX_FRONTEND]
    end

    subgraph "Backend Services Layer"
        [JAVA_BACKEND] -->|"PythonEvaluatorConfig"| [PY_BACKEND]
        [JAVA_BACKEND] -->|"GuardrailsConfig"| [GR_BACKEND]
        [PY_BACKEND] -->|"DockerExecutor"| [SANDBOX_EXEC]
        [REDIS_SUBSCRIBER]("BaseRedisSubscriber") -.->|"RedisConfig"| [REDIS_STORE]
        [REDIS_SUBSCRIBER] --> [JAVA_BACKEND]
    end

    subgraph "Storage Layer"
        [JAVA_BACKEND] --> [MYSQL_DB]
        [JAVA_BACKEND] --> [CLICKHOUSE_DB]
        [JAVA_BACKEND] --> [REDIS_STORE]
        [JAVA_BACKEND] --> [MINIO_S3]
    end

    [JAVA_BACKEND]("opik-backend<br/>(com.comet.opik.OpikApplication)")
    [PY_BACKEND]("opik-python-backend<br/>(Flask)")
    [GR_BACKEND]("opik-guardrails-backend<br/>(Flask)")
    [SANDBOX_EXEC]("opik-sandbox-executor-python<br/>(Docker Sandbox)")
    [NGINX_FRONTEND]("opik-frontend<br/>(NGINX)")
    [REACT_APP]("React Application<br/>(Vite)")
    [MYSQL_DB][("MySQL 8.4<br/>(database)") ]
    [CLICKHOUSE_DB][("ClickHouse 25.8<br/>(databaseAnalytics)")]
    [REDIS_STORE][("Redis 7.2<br/>(redis)")]
    [MINIO_S3][("MinIO / S3<br/>(s3Config)")]
    [SDK_PY]("Python SDK<br/>(opik)")
    [SDK_TS]("TypeScript SDK<br/>(opik)")
    [OTEL_INGEST]("OpenTelemetry<br/>(OTLP)")
```

Sources: [apps/opik-backend/config.yml:17-154](), [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:15-185](), [deployment/docker-compose/docker-compose.yaml:3-188]()

## Layer Architecture

### Client Layer

The client layer provides instrumentation capabilities across multiple programming languages. The SDKs are designed to send telemetry data asynchronously to the backend REST endpoints. For details, see [System Components](#2.2).

| Component | Package/Module | Protocol | Primary Use Case |
|-----------|---------------|----------|------------------|
| Python SDK | `opik` | HTTP REST | Native Python integrations with `@track` decorator |
| TypeScript SDK | `opik` | HTTP REST | TypeScript/Node.js applications |
| OpenTelemetry | OTLP endpoint | OTLP/HTTP | Multi-language support (Java, Ruby, .NET) |

Sources: [deployment/helm_chart/opik/values.yaml:180-195]()

### API & Frontend Layer

The API and frontend layer consists of:

- **NGINX Proxy** (`opik-frontend`): Serves static React assets and proxies API requests to the Java backend [deployment/helm_chart/opik/values.yaml:205-210]().
- **React Application**: A TypeScript/React application built with Vite, providing features such as trace visualization, experiment management, and the LLM playground.

Sources: [deployment/helm_chart/opik/values.yaml:180-210]()

### Backend Services Layer

The backend architecture separates transactional duties, evaluation processing, guardrails verification, and sandbox execution into distinct services:

- **Java Backend (`opik-backend`)**: Built on Dropwizard [apps/opik-backend/pom.xml:19-19](), managing REST APIs, multi-tenancy, and background tasks configured via `OpikConfiguration` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:15-185]().
- **Python Backend (`opik-python-backend`)**: A Flask service running LLM-as-a-judge evaluations and user-defined metrics, invoked via `PYTHON_EVALUATOR_URL` [deployment/helm_chart/opik/values.yaml:188-195]().
- **Sandbox Executor (`opik-sandbox-executor-python`)**: A secure container environment executing untrusted user code.
- **Guardrails Backend (`opik-guardrails-backend`)**: Handles PII detection and topic restriction when `guardrailsEnabled` is active [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java:30-35]().

Sources: [apps/opik-backend/pom.xml:19-38](), [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java:19-72](), [deployment/helm_chart/opik/values.yaml:138-200]()

### Storage Layer

Opik utilizes a polyglot persistence architecture:

- **MySQL**: Stores relational state such as projects, prompt versions, datasets, and user metadata (`database`) [apps/opik-backend/config.yml:17-30]().
- **ClickHouse**: Stores high-volume telemetry data including traces, spans, and feedback scores (`databaseAnalytics`) [apps/opik-backend/config.yml:46-88]().
- **Redis**: Powers asynchronous message streams and task distribution (`redis`) [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:60-65]().
- **MinIO / S3**: Stores large payloads and binary attachments (`s3Config`) [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:120-125]().

Sources: [apps/opik-backend/config.yml:17-154](), [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:17-125](), [deployment/docker-compose/docker-compose.yaml:4-136]()

## Configuration and Toggles

Platform behavior is governed by environment variables and `config.yml`. The Java class `OpikConfiguration` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:15-185]() acts as the central configuration schema, while `ServiceTogglesConfig` [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java:19-101]() handles runtime feature gating.

### Configuration and Toggle Flow

```mermaid
graph LR
    [CONFIG_YAML]("config.yml") -->|[OpikConfiguration]| [JAVA_BACKEND]
    [JAVA_BACKEND] -->|[ServiceTogglesConfig]| [TOGGLE_REST]("REST /v1/private/toggles")
    [TOGGLE_REST] -->|[FeatureTogglesProvider]| [REACT_FE]("opik-frontend<br/>(feature-toggles-provider.tsx)")
```

Sources: [apps/opik-backend/config.yml:1-154](), [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:15-185](), [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/ServiceTogglesConfig.java:19-101](), [apps/opik-frontend/src/contexts/feature-toggles-provider.tsx:1-15]()

---

