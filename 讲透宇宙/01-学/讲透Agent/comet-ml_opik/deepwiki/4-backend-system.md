<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 4 Backend System · fetched 2026-11-13 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/opik-backend/src/main/java/com/comet/opik/OpikApplication.java](apps/opik-backend/src/main/java/com/comet/opik/OpikApplication.java)
- [apps/opik-backend/src/main/java/com/comet/opik/api/ProviderApiKey.java](apps/opik-backend/src/main/java/com/comet/opik/api/ProviderApiKey.java)
- [apps/opik-backend/src/main/java/com/comet/opik/api/ProviderApiKeyUpdate.java](apps/opik-backend/src/main/java/com/comet/opik/api/ProviderApiKeyUpdate.java)
- [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/LlmProviderApiKeyResource.java](apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/LlmProviderApiKeyResource.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/LlmProviderApiKeyDAO.java](apps/opik-backend/src/main/java/com/comet/opik/domain/LlmProviderApiKeyDAO.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/LlmProviderApiKeyService.java](apps/opik-backend/src/main/java/com/comet/opik/domain/LlmProviderApiKeyService.java)
- [apps/opik-backend/src/main/java/com/comet/opik/domain/ProviderApiKeyRowMapper.java](apps/opik-backend/src/main/java/com/comet/opik/domain/ProviderApiKeyRowMapper.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/EncryptionUtils.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/EncryptionUtils.java)
- [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/llm/customllm/CustomLlmModelNameChecker.java](apps/opik-backend/src/main/java/com/comet/opik/infrastructure/llm/customllm/CustomLlmModelNameChecker.java)
- [apps/opik-backend/src/main/java/com/comet/opik/utils/JsonUtils.java](apps/opik-backend/src/main/java/com/comet/opik/utils/JsonUtils.java)
- [apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/LlmProviderApiKeyResourceClient.java](apps/opik-backend/src/test/java/com/comet/opik/api/resources/utils/resources/LlmProviderApiKeyResourceClient.java)
- [apps/opik-backend/src/test/java/com/comet/opik/api/resources/v1/priv/LlmProviderApiKeyResourceTest.java](apps/opik-backend/src/test/java/com/comet/opik/api/resources/v1/priv/LlmProviderApiKeyResourceTest.java)
- [apps/opik-backend/src/test/java/com/comet/opik/podam/manufacturer/ProviderApiKeyManufacturer.java](apps/opik-backend/src/test/java/com/comet/opik/podam/manufacturer/ProviderApiKeyManufacturer.java)
- [apps/opik-backend/src/test/java/com/comet/opik/podam/manufacturer/ProviderApiKeyUpdateManufacturer.java](apps/opik-backend/src/test/java/com/comet/opik/podam/manufacturer/ProviderApiKeyUpdateManufacturer.java)

</details>



This page provides an overview of the `opik-backend` Java application: its framework, build system, package layout, configuration model, and the major subsystems it hosts. Detailed treatment of individual subsystems is found in the child pages of this section. For the full list of services in the platform, see the [System Components](#2.2) page. For database and storage specifics, see [Data Storage Layer](#2.3).

---

## Technology Stack

`opik-backend` is a Java 21 application built on the [Dropwizard](https://www.dropwizard.io/) microframework. Dependency injection is provided by Google Guice through `dropwizard-guicey`.

| Category | Library | Version |
|---|---|---|
| Web framework | Dropwizard | 5.0.0 |
| Dependency injection | dropwizard-guicey | 8.0.0 |
| MySQL driver | MySQL Connector/J | 9.7.0 |
| SQL access | JDBI3 (dropwizard-jdbi3) | via Dropwizard |
| Analytics DB | ClickHouse Java Client | 0.9.8 |
| Redis client | Redisson | 4.6.1 |
| DB migrations | Liquibase + `liquibase-clickhouse` | 0.7.2 |
| LLM clients | LangChain4j (OpenAI, Anthropic, Gemini, Vertex) | 1.16.1 |
| AWS SDK | AWS SDK v2 (RDS, S3, STS, Auth) | 2.46.5 |
| JSON | Jackson | via Dropwizard |
| Code generation | Lombok | 1.18.46 |
| Observability | OpenTelemetry instrumentation | 2.29.0 |

Sources: [apps/opik-backend/pom.xml:19-39](), [apps/opik-backend/pom.xml:65-70](), [apps/opik-backend/pom.xml:173-176]()

---

## Application Entry Point and Architecture

The main application class is `com.comet.opik.OpikApplication`. At runtime, `OpikApplication` initializes environment variable substitutions, registers Liquibase bundles for MySQL and ClickHouse migrations, and configures Guice modules (`RedisModule`, `DatabaseAnalyticsModule`, `AuthModule`, `LlmModule`, etc.).

Title: Backend Application Bootstrap and Guice Modules

```mermaid
graph TD
    "OpikApplication"["OpikApplication"] --> "Bootstrap"["Bootstrap\nEnvironmentVariableSubstitutor"]
    "Bootstrap" --> "Bundles"["LiquibaseBundle\nJsonUtilsConfigurationBundle\nGuiceBundle"]
    "GuiceBundle" --> "DatabaseAnalyticsModule"["DatabaseAnalyticsModule"]
    "GuiceBundle" --> "AuthModule"["AuthModule"]
    "GuiceBundle" --> "RedisModule"["RedisModule"]
    "GuiceBundle" --> "LlmModule"["LlmModule"]
    "GuiceBundle" --> "JobModule"["JobModule"]
    "GuiceBundle" --> "OpikGuiceyLifecycleEventListener"["OpikGuiceyLifecycleEventListener"]
```

Sources: [apps/opik-backend/src/main/java/com/comet/opik/OpikApplication.java:71-118]()

---

## Subsystem Bridge: Natural Language to Code Entities

To map platform concepts to their implementing classes across the backend, the following diagram bridges natural language feature areas with their core Java classes.

Title: Subsystem to Code Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["Tracing System"]
        B["LLM Provider Integration"]
        C["Authentication & Multi-tenancy"]
        D["Datasets & Experiments"]
    end
    subgraph "CodeEntitySpace"
        E["TraceDAO / SpanDAO\n(TraceService)"]
        F["LlmProviderApiKeyResource\nLlmProviderApiKeyService\nLlmProviderApiKeyDAO"]
        G["RequestContext / AuthFilter\nWorkspaceFilter"]
        H["DatasetDAO / ExperimentDAO\nExperimentAggregatesDAO"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```

Sources: [apps/opik-backend/src/main/java/com/comet/opik/api/resources/v1/priv/LlmProviderApiKeyResource.java:47-54](), [apps/opik-backend/src/main/java/com/comet/opik/domain/LlmProviderApiKeyService.java:43-59](), [apps/opik-backend/src/main/java/com/comet/opik/domain/LlmProviderApiKeyDAO.java:31-89]()

---

## Configuration and Server Limits

Configuration is defined in `config.yml` and bound to `OpikConfiguration`. Key limits such as `jacksonConfig.maxStringLength` configure `JsonUtils` to handle large payloads safely.

```mermaid
graph LR
    "OpikConfiguration"["OpikConfiguration"] --> "database"["database\nDataSourceFactory"]
    "OpikConfiguration" --> "databaseAnalytics"["databaseAnalytics\nDatabaseAnalyticsFactory"]
    "OpikConfiguration" --> "redis"["redis\nRedisConfig"]
    "OpikConfiguration" --> "serviceToggles"["serviceToggles\nServiceTogglesConfig"]
    "OpikConfiguration" --> "encryption"["encryption\nEncryptionConfig"]
```

Sources: [apps/opik-backend/src/main/java/com/comet/opik/infrastructure/OpikConfiguration.java:17-159](), [apps/opik-backend/src/main/java/com/comet/opik/utils/JsonUtils.java:56-66]()

---

## Major Subsystems Overview

The backend hosts sixteen major functional subsystems, each documented in its respective child page:

| Subsystem | Child Page Reference |
|---|---|
| Configuration and Feature Toggles | [Configuration and Feature Toggles](#4.1) |
| Tracing System | [Tracing System](#4.2) |
| Datasets and Experiments System | [Datasets and Experiments System](#4.3) |
| LLM Cost Tracking System | [LLM Cost Tracking System](#4.4) |
| Redis Streams and Async Processing | [Redis Streams and Async Processing](#4.5) |
| Authentication and Multi-tenancy | [Authentication and Multi-tenancy](#4.6) |
| Feedback Scores and Annotations | [Feedback Scores and Annotations](#4.7) |
| Projects System | [Projects System](#4.8) |
| Prompt Management | [Prompt Management](#4.9) |
| Filtering, Sorting and Query Building | [Filtering, Sorting and Query Building](#4.10) |
| Python Backend Service | [Python Backend Service](#4.11) |
| Guardrails Backend | [Guardrails Backend](#4.12) |
| Agent Configuration and Runner System | [Agent Configuration and Runner System](#4.13) |
| Alerts, Webhooks and Dashboards | [Alerts, Webhooks and Dashboards](#4.14) |
| OpenTelemetry Ingestion | [OpenTelemetry Ingestion](#4.15) |
| LLM Provider Integration Layer | [LLM Provider Integration Layer](#4.16) |

Sources: [apps/opik-backend/src/main/java/com/comet/opik/OpikApplication.java:103-113]()

---

