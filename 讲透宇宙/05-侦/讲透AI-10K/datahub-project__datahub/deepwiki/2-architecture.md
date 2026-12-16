<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [datahub-frontend/build.gradle](datahub-frontend/build.gradle)
- [datahub-frontend/play.gradle](datahub-frontend/play.gradle)
- [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java](datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java)
- [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngineArgs.java](datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngineArgs.java)
- [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolver.java](datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolver.java)
- [datahub-graphql-core/src/main/resources/app.graphql](datahub-graphql-core/src/main/resources/app.graphql)
- [datahub-graphql-core/src/test/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolverTest.java](datahub-graphql-core/src/test/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolverTest.java)
- [datahub-upgrade/build.gradle](datahub-upgrade/build.gradle)
- [datahub-web-react/src/appConfigContext.tsx](datahub-web-react/src/appConfigContext.tsx)
- [datahub-web-react/src/graphql/app.graphql](datahub-web-react/src/graphql/app.graphql)
- [docker/datahub-frontend/Dockerfile](docker/datahub-frontend/Dockerfile)
- [docker/datahub-gms/Dockerfile](docker/datahub-gms/Dockerfile)
- [docker/datahub-mae-consumer/Dockerfile](docker/datahub-mae-consumer/Dockerfile)
- [docker/datahub-mce-consumer/Dockerfile](docker/datahub-mce-consumer/Dockerfile)
- [docker/datahub-upgrade/Dockerfile](docker/datahub-upgrade/Dockerfile)
- [metadata-events/mxe-schemas/build.gradle](metadata-events/mxe-schemas/build.gradle)
- [metadata-events/mxe-utils-avro/build.gradle](metadata-events/mxe-utils-avro/build.gradle)
- [metadata-integration/java/acryl-spark-lineage/gradle.lockfile](metadata-integration/java/acryl-spark-lineage/gradle.lockfile)
- [metadata-integration/java/datahub-client/gradle.lockfile](metadata-integration/java/datahub-client/gradle.lockfile)
- [metadata-io/build.gradle](metadata-io/build.gradle)
- [metadata-io/src/test/java/com/linkedin/metadata/system_info/collectors/PropertiesCollectorConfigurationTest.java](metadata-io/src/test/java/com/linkedin/metadata/system_info/collectors/PropertiesCollectorConfigurationTest.java)
- [metadata-jobs/common/build.gradle](metadata-jobs/common/build.gradle)
- [metadata-jobs/common/src/main/java/io/datahubproject/metadata/jobs/common/health/kafka/KafkaHealthIndicator.java](metadata-jobs/common/src/main/java/io/datahubproject/metadata/jobs/common/health/kafka/KafkaHealthIndicator.java)
- [metadata-jobs/mae-consumer-job/build.gradle](metadata-jobs/mae-consumer-job/build.gradle)
- [metadata-jobs/mae-consumer-job/src/test/java/com/linkedin/metadata/kafka/MaeConsumerApplicationTest.java](metadata-jobs/mae-consumer-job/src/test/java/com/linkedin/metadata/kafka/MaeConsumerApplicationTest.java)
- [metadata-jobs/mae-consumer/build.gradle](metadata-jobs/mae-consumer/build.gradle)
- [metadata-jobs/mce-consumer-job/build.gradle](metadata-jobs/mce-consumer-job/build.gradle)
- [metadata-jobs/mce-consumer/build.gradle](metadata-jobs/mce-consumer/build.gradle)
- [metadata-jobs/pe-consumer/build.gradle](metadata-jobs/pe-consumer/build.gradle)
- [metadata-service/configuration/src/main/java/com/linkedin/datahub/graphql/featureflags/FeatureFlags.java](metadata-service/configuration/src/main/java/com/linkedin/datahub/graphql/featureflags/FeatureFlags.java)
- [metadata-service/configuration/src/main/resources/application.yaml](metadata-service/configuration/src/main/resources/application.yaml)
- [metadata-service/factories/build.gradle](metadata-service/factories/build.gradle)
- [metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/ConfigurationProvider.java](metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/ConfigurationProvider.java)
- [metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/HealthCheckConfiguration.java](metadata-service/factories/src/main/java/com/linkedin/gms/factory/config/HealthCheckConfiguration.java)
- [metadata-service/factories/src/main/java/com/linkedin/gms/factory/graphql/GraphQLEngineFactory.java](metadata-service/factories/src/main/java/com/linkedin/gms/factory/graphql/GraphQLEngineFactory.java)
- [metadata-service/restli-api/build.gradle](metadata-service/restli-api/build.gradle)
- [metadata-service/schema-registry-servlet/build.gradle](metadata-service/schema-registry-servlet/build.gradle)
- [metadata-service/war/build.gradle](metadata-service/war/build.gradle)
- [metadata-service/war/src/main/java/com/linkedin/gms/CommonApplicationConfig.java](metadata-service/war/src/main/java/com/linkedin/gms/CommonApplicationConfig.java)
- [metadata-service/war/src/test/java/com/linkedin/gms/CommonApplicationConfigTest.java](metadata-service/war/src/test/java/com/linkedin/gms/CommonApplicationConfigTest.java)
- [metadata-service/war/src/test/java/com/linkedin/gms/SpringTest.java](metadata-service/war/src/test/java/com/linkedin/gms/SpringTest.java)
- [mock-entity-registry/build.gradle](mock-entity-registry/build.gradle)
- [mock-entity-registry/src/main/java/mock/MockAspectSpec.java](mock-entity-registry/src/main/java/mock/MockAspectSpec.java)
- [mock-entity-registry/src/main/java/mock/MockEntityRegistry.java](mock-entity-registry/src/main/java/mock/MockEntityRegistry.java)
- [mock-entity-registry/src/main/java/mock/MockEntitySpec.java](mock-entity-registry/src/main/java/mock/MockEntitySpec.java)

</details>



This page describes the overall system architecture of DataHub: the major services, how they communicate, and the role of each component. It is intended as a map of the runtime topology.

- For the metadata model (entities, aspects, URNs, PDL schemas), see [Metadata Model](#2.1).
- For frontend implementation details (React, GraphQL codegen, EntityRegistry), see [Frontend Architecture](#2.2).
- For backend service internals (Spring Boot, EntityService, Kafka event flow), see [Backend Services](#2.3).
- For storage backend configuration (Ebean, Elasticsearch, Neo4j), see [Storage Layer](#2.4).
- For deployment and Docker Compose setup, see [Docker Deployment](#4.1).

---

## System Overview

DataHub is composed of five groups of runtime services:

| Group | Services |
|---|---|
| **User-facing** | `datahub-frontend` (Play gateway), `datahub-web-react` (React SPA) |
| **Core backend** | `datahub-gms` (Spring Boot metadata service) |
| **Async consumers** | `mae-consumer`, `mce-consumer`, `pe-consumer` (can be embedded in GMS or standalone) |
| **Event-driven actions** | `datahub-actions` (Python) |
| **One-time setup** | `datahub-upgrade` (schema migrations, index setup) |

Three infrastructure services are required:

| Infrastructure | Default Port | Role |
|---|---|---|
| Kafka broker | 9092 | Asynchronous event bus |
| Confluent Schema Registry | 8081 | Avro schema management |
| MySQL / PostgreSQL | 3306 | Primary entity store |
| Elasticsearch / OpenSearch | 9200 | Search index and graph store |
| Neo4j *(optional)* | 7474, 7687 | Alternative graph/lineage store |

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Clients"
        Browser["Browser"]
        PyCLI["Python SDK / datahub CLI"]
        ExtRest["REST / OpenAPI Clients"]
    end

    subgraph "Frontend Layer"
        FE["datahub-frontend\nPlay 3, port 9001"]
    end

    subgraph "Core Backend"
        GMS["datahub-gms\nSpring Boot, port 8080"]
    end

    subgraph "Message Bus"
        Broker["Kafka broker :9092"]
        SR["schema-registry :8081"]
    end

    subgraph "Async Consumers (embedded or standalone)"
        MAECon["mae-consumer\nmae-consumer-job.jar"]
        MCECon["mce-consumer\nmce-consumer-job.jar"]
        PECon["pe-consumer"]
    end

    subgraph "Actions"
        Actions["datahub-actions\nPython"]
    end

    subgraph "Primary Storage"
        SQL["MySQL / PostgreSQL\n(via Ebean ORM)"]
    end

    subgraph "Index Storage"
        ES["Elasticsearch / OpenSearch"]
        Neo4j["Neo4j (optional)"]
    end

    subgraph "Setup Job"
        Upgrade["datahub-upgrade\nSystemUpdate"]
    end

    Browser --> FE
    PyCLI --> GMS
    ExtRest --> GMS
    FE --> GMS

    GMS --> SQL
    GMS --> ES
    GMS --> Neo4j
    GMS --> Broker

    Broker --> MAECon
    Broker --> MCECon
    Broker --> PECon
    Broker --> Actions

    MAECon --> ES
    MAECon --> Neo4j
    MCECon --> GMS
    PECon --> GMS

    Upgrade --> SQL
    Upgrade --> ES
    Upgrade --> Broker
```

Sources: [build.gradle:9-34](), [datahub-frontend/play.gradle:2](), [metadata-service/configuration/src/main/resources/application.yaml:6-9]()

---

## Major Services

### datahub-gms

`datahub-gms` (Generalized Metadata Service) is the central backend service. It:

- Serves a **GraphQL API** at `/api/graphql` via `GmsGraphQLEngine` ([datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java]())
- Processes inbound `MetadataChangeProposal` (MCP) messages synchronously and via Kafka
- Emits `MetadataChangeLog` (MCL) events to Kafka after writing to primary storage
- Optionally runs MAE, MCE, and PE consumers **embedded** in the same JVM ([build.gradle:9]())

The GMS WAR is assembled by `metadata-service/war/build.gradle` and deployed as `war.war` ([docker/datahub-gms/Dockerfile:31]()). Its main configuration is defined in `application.yaml` ([metadata-service/configuration/src/main/resources/application.yaml]()).

Health check endpoint: `GET /health` ([docker/datahub-gms/Dockerfile:54]()).

The `GmsGraphQLEngine` is initialized by `GraphQLEngineFactory` ([metadata-service/factories/src/main/java/com/linkedin/gms/factory/graphql/GraphQLEngineFactory.java]()) and wires all GraphQL resolvers to backend services.

**GMS Internal Components**

```mermaid
graph LR
    subgraph "datahub-gms (war.war)"
        GQL["GmsGraphQLEngine\ndatahub-graphql-core"]
        GQLFactory["GraphQLEngineFactory"]
        EntitySvc["EntityService\n(EntityServiceImpl)"]
        SearchSvc["SearchService"]
        GraphSvc["GraphService"]
        Auth["DataHubTokenAuthenticator"]
        AppCfg["AppConfigResolver"]
    end

    subgraph "Storage Adapters"
        Ebean["EbeanEntityService\n(entityService.impl=ebean)"]
        ESSearch["ElasticSearchEntitySearchService"]
        ESGraph["ElasticSearchGraphService\n(graphService.type=elasticsearch)"]
        Neo4jGraph["Neo4jGraphService\n(graphService.type=neo4j)"]
    end

    subgraph "External"
        MySQL2["MySQL / PostgreSQL"]
        ES2["Elasticsearch"]
        Neo4j2["Neo4j"]
        Kafka2["Kafka"]
    end

    GQLFactory --> GQL
    GQL --> EntitySvc
    GQL --> SearchSvc
    GQL --> GraphSvc
    EntitySvc --> Ebean
    SearchSvc --> ESSearch
    GraphSvc --> ESGraph
    GraphSvc --> Neo4jGraph

    Ebean --> MySQL2
    ESSearch --> ES2
    ESGraph --> ES2
    Neo4jGraph --> Neo4j2
    EntitySvc --> Kafka2
```

Sources: [metadata-service/configuration/src/main/resources/application.yaml:31-58](), [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java:25-62](), [metadata-service/factories/src/main/java/com/linkedin/gms/factory/graphql/GraphQLEngineFactory.java](), [docker/datahub-gms/Dockerfile:31]()

---

### datahub-frontend

The frontend consists of two components built together:

| Component | Framework | Role |
|---|---|---|
| `datahub-frontend` | Play 3 (Scala 2.13, Java 21) | Gateway, session management, auth (OIDC via pac4j), reverse proxy to GMS |
| `datahub-web-react` | React (Vite build) | Single-page application served by Play |

The Play application bundles the React build via `implementation project(':datahub-web-react')` ([datahub-frontend/play.gradle:17]()). It depends on `metadata-service:restli-client` to communicate with GMS and handles authentication with `pac4j` ([datahub-frontend/play.gradle:45-46]()).

The React SPA fetches the `appConfig` GraphQL query at startup ([datahub-web-react/src/graphql/app.graphql:1]()) to retrieve feature flags, policies, and visual settings. These are distributed via `AppConfigResolver` ([datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolver.java:25]()) and stored in the `appConfigContext` React context.

Sources: [datahub-frontend/play.gradle:14-55](), [build.gradle:6-7](), [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/resolvers/config/AppConfigResolver.java:25-89]()

---

### Kafka Event Consumers

Three Spring Boot consumer applications process Kafka events. They can run **embedded within GMS** or as **standalone Docker containers**.

| Consumer | Standalone JAR | Embedded Group | Reads From | Writes To |
|---|---|---|---|---|
| MAE Consumer | `mae-consumer-job.jar` | `mae-consumer` | `MetadataChangeLog_v1` | Elasticsearch, Neo4j |
| MCE Consumer | `mce-consumer-job.jar` | `mce-consumer` | `MetadataChangeProposal_v1` | GMS (via EntityService) |
| PE Consumer | *(embedded module)* | `pe-consumer` | Platform event topics | GMS |

Standalone images are built for `datahub-mae-consumer` and `datahub-mce-consumer` ([build.gradle:9]()).

Sources: [build.gradle:9-34](), [docker/datahub-mae-consumer/Dockerfile](), [docker/datahub-mce-consumer/Dockerfile]()

---

### datahub-upgrade

`datahub-upgrade` is a Spring Boot command-line application that runs blocking setup steps before GMS starts. Its main entry point is `UpgradeCliApplication` ([datahub-upgrade/build.gradle:138]()). Common tasks include:

- `-u SystemUpdate` — runs blocking schema and index migrations ([datahub-upgrade/build.gradle:147]()).
- `-u RestoreIndices` — reloads all entity data from SQL into Elasticsearch.

In Docker environments, `datahub-upgrade` usually completes before `datahub-gms` starts.

Sources: [datahub-upgrade/build.gradle:137-148](), [docker/datahub-upgrade/Dockerfile:28-31]()

---

### datahub-actions

`datahub-actions` is a Python-based daemon that subscribes to metadata change events. It enables event-driven workflows (e.g., Slack notifications, tag propagation) without modifying GMS.

---

## Kafka Topics

| Topic | Producers | Consumers | Contents |
|---|---|---|---|
| `MetadataChangeProposal_v1` | SDKs, CLI, GMS | MCE Consumer | Proposed metadata changes (MCPs) |
| `MetadataChangeLog_Versioned_v1` | GMS (EntityService) | MAE Consumer, Actions | Committed versioned aspect changes |
| `MetadataChangeLog_Timeseries_v1` | GMS (EntityService) | MAE Consumer | Committed timeseries aspect changes |

Sources: [metadata-service/configuration/src/main/resources/application.yaml:101-106]() (Ingestion configs), [metadata-io/build.gradle:111-113]() (MXE dependencies).

---

## Metadata Write Path

There are two write paths: a **synchronous REST path** and an **asynchronous Kafka path**.

**Metadata Write Path**

```mermaid
sequenceDiagram
    participant Src as "Source (Python SDK / REST)"
    participant GMS as "datahub-gms (EntityService)"
    participant SQL as "MySQL (metadata_aspect_v2)"
    participant KafkaOut as "Kafka: MetadataChangeLog_v1"
    participant MAE as "mae-consumer"
    participant ESIdx as "Elasticsearch (search index)"
    participant Neo4jG as "Neo4j / ES (graph)"
    participant Kafka2 as "Kafka: MetadataChangeProposal_v1"
    participant MCE as "mce-consumer"

    Note over Src,GMS: Synchronous REST path
    Src->>GMS: POST /aspects (MCP via REST/OpenAPI)
    GMS->>SQL: write to metadata_aspect_v2 (Ebean)
    GMS->>KafkaOut: emit MetadataChangeLog

    Note over Kafka2,MCE: Asynchronous Kafka path
    Src->>Kafka2: produce MetadataChangeProposal
    MCE->>Kafka2: consume MCP
    MCE->>GMS: call EntityService
    GMS->>SQL: write to metadata_aspect_v2
    GMS->>KafkaOut: emit MetadataChangeLog

    Note over MAE,Neo4jG: Index update (both paths)
    MAE->>KafkaOut: consume MetadataChangeLog
    MAE->>ESIdx: update search document
    MAE->>Neo4jG: update graph edges
```

Sources: [metadata-service/configuration/src/main/resources/application.yaml:18-20](), [datahub-upgrade/build.gradle:22]()

---

## Metadata Read Path

**Metadata Read Path — GraphQL Query**

```mermaid
sequenceDiagram
    participant UI as "React UI (datahub-web-react)"
    participant Play as "datahub-frontend (Play :9001)"
    participant GMS as "datahub-gms :8080"
    participant GQLEng as "GmsGraphQLEngine"
    participant Resolver as "SearchAcrossEntitiesResolver / EntityTypeResolver"
    participant SvcLayer as "SearchService / EntityService / GraphService"
    participant ES as "Elasticsearch (search)"
    participant SQL as "MySQL (entity storage)"
    participant Graph as "Neo4j / Elasticsearch (graph)"

    UI->>Play: POST /api/graphql (query)
    Play->>GMS: proxy to /api/graphql
    GMS->>GQLEng: execute(query, context)
    GQLEng->>Resolver: resolve fields
    Resolver->>SvcLayer: search(...) / getEntity(...) / getLineage(...)
    SvcLayer->>ES: search request
    SvcLayer->>SQL: batch entity fetch (Ebean)
    SvcLayer->>Graph: lineage traversal
    ES-->>SvcLayer: search hits
    SQL-->>SvcLayer: aspect rows
    Graph-->>SvcLayer: edges
    SvcLayer-->>Resolver: results
    Resolver-->>GQLEng: resolved data
    GQLEng-->>GMS: GraphQL response
    GMS-->>Play: response
    Play-->>UI: response
```

Sources: [datahub-graphql-core/src/main/java/com/linkedin/datahub/graphql/GmsGraphQLEngine.java:1-50](), [datahub-frontend/play.gradle:2]().

---

## Storage Backends

GMS uses three pluggable storage backends, each controlled by environment variables.

| Backend | Config Key | Default | Purpose |
|---|---|---|---|
| MySQL / PostgreSQL | `entityService.impl` | `ebean` | Authoritative entity/aspect store (`metadata_aspect_v2`) |
| Elasticsearch / OpenSearch | `graphService.type` | `elasticsearch` | Full-text search + graph (when Neo4j is disabled) |
| Neo4j | `graphService.type=neo4j` | *(disabled)* | Dedicated graph/lineage store |

The Ebean ORM ([metadata-io/build.gradle:155]()) connects to the relational database, while the Elasticsearch client ([metadata-io/build.gradle:142]()) handles indexing.

Sources: [metadata-io/build.gradle:155-158](), [metadata-service/configuration/src/main/resources/application.yaml:65-67](), [metadata-io/src/test/java/com/linkedin/metadata/system_info/collectors/PropertiesCollectorConfigurationTest.java:65-72]().

---

