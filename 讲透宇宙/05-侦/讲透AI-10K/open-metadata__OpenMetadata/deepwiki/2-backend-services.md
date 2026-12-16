<!-- source: DeepWiki mcp.deepwiki.com · repo open-metadata/OpenMetadata · page 2 Backend Services · fetched 2026-11-19 -->

# Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/pom.xml](common/pom.xml)
- [conf/openmetadata.yaml](conf/openmetadata.yaml)
- [docker/development/docker-compose-gcp.yml](docker/development/docker-compose-gcp.yml)
- [docker/development/docker-compose-postgres.yml](docker/development/docker-compose-postgres.yml)
- [docker/development/docker-compose.yml](docker/development/docker-compose.yml)
- [docker/docker-compose-ingestion/docker-compose-ingestion.yml](docker/docker-compose-ingestion/docker-compose-ingestion.yml)
- [docker/docker-compose-ingestion/env-mysql](docker/docker-compose-ingestion/env-mysql)
- [docker/docker-compose-ingestion/env-postgres](docker/docker-compose-ingestion/env-postgres)
- [docker/docker-compose-openmetadata/docker-compose-openmetadata.yml](docker/docker-compose-openmetadata/docker-compose-openmetadata.yml)
- [docker/docker-compose-openmetadata/env-mysql](docker/docker-compose-openmetadata/env-mysql)
- [docker/docker-compose-openmetadata/env-postgres](docker/docker-compose-openmetadata/env-postgres)
- [docker/docker-compose-quickstart/docker-compose-postgres.yml](docker/docker-compose-quickstart/docker-compose-postgres.yml)
- [docker/docker-compose-quickstart/docker-compose.yml](docker/docker-compose-quickstart/docker-compose.yml)
- [docker/run_local_docker.sh](docker/run_local_docker.sh)
- [docker/validate_compose.py](docker/validate_compose.py)
- [ingestion/ingestion_dependency.sh](ingestion/ingestion_dependency.sh)
- [openmetadata-clients/openmetadata-java-client/pom.xml](openmetadata-clients/openmetadata-java-client/pom.xml)
- [openmetadata-clients/pom.xml](openmetadata-clients/pom.xml)
- [openmetadata-dist/pom.xml](openmetadata-dist/pom.xml)
- [openmetadata-service/pom.xml](openmetadata-service/pom.xml)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/EmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/EmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClientTest.java)
- [openmetadata-shaded-deps/elasticsearch-dep/pom.xml](openmetadata-shaded-deps/elasticsearch-dep/pom.xml)
- [openmetadata-shaded-deps/opensearch-dep/pom.xml](openmetadata-shaded-deps/opensearch-dep/pom.xml)
- [openmetadata-shaded-deps/pom.xml](openmetadata-shaded-deps/pom.xml)
- [openmetadata-spec/pom.xml](openmetadata-spec/pom.xml)
- [openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json)
- [openmetadata-ui/pom.xml](openmetadata-ui/pom.xml)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts](openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts)
- [pom.xml](pom.xml)

</details>



## Purpose and Scope

This page documents the Java-based backend services that power OpenMetadata. The backend is a Dropwizard REST service (Java 21) [openmetadata-service/pom.xml:174]() [openmetadata-clients/openmetadata-java-client/pom.xml:15]() that manages all metadata operations, including entity CRUD operations, search indexing, authentication, authorization, and event handling. This page covers the core architecture, repository patterns, data access layers, and integration with search systems.

For information about the metadata ingestion framework that feeds data into these services, see [Metadata Ingestion Framework](#3).

---

## Architecture Overview

The backend follows a layered architecture with clear separation of concerns, utilizing JDBI3 for database access [openmetadata-service/pom.xml:192]() and Jersey for RESTful resources.

```mermaid
graph TB
    subgraph "REST API Layer"
        RES["Jersey Resources<br/>(TableResource, GlossaryTermResource, etc.)"]
    end
    
    subgraph "Repository Layer"
        REPO["EntityRepository&lt;T&gt;<br/>(Abstract Base)"]
        SPEC["Specialized Repositories<br/>(TableRepository, GlossaryTermRepository, etc.)"]
    end
    
    subgraph "DAO Layer"
        CDAO["CollectionDAO<br/>(JDBI3 Aggregator)"]
        EDAO["EntityDAO&lt;T&gt;<br/>(Generic Interface)"]
        RDAO["EntityRelationshipDAO"]
    end
    
    subgraph "Database Layer"
        RDBMS["MySQL/PostgreSQL<br/>(entity_xxx tables)"]
    end
    
    subgraph "Search Layer"
        SREPO["SearchRepository"]
        SCLIENT["SearchClient Interface"]
        ES["Elasticsearch/OpenSearch"]
    end
    
    subgraph "Event System"
        PUBSUB["EventPubSub"]
        HANDLERS["Event Handlers<br/>(Audit, Change, Workflow)"]
    end
    
    RES --> REPO
    REPO --> SPEC
    SPEC --> CDAO
    SPEC --> EDAO
    SPEC --> RDAO
    SPEC --> SREPO
    SPEC --> PUBSUB
    
    CDAO --> RDBMS
    RDAO --> RDBMS
    SREPO --> SCLIENT
    SCLIENT --> ES
    PUBSUB --> HANDLERS
    
    style REPO fill:#f9f9f9
    style CDAO fill:#f9f9f9
    style SREPO fill:#f9f9f9
    style PUBSUB fill:#f9f9f9
```

**Diagram: Backend Layered Architecture**

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:136-150](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:14-180]()

---

## Entity Management and Repository Layer

### EntityRepository Pattern

The `EntityRepository<T>` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:136]() is the core abstraction for all entity CRUD operations. Each entity type (e.g., `Table`, `GlossaryTerm`) has a corresponding repository.

| Responsibility | Purpose |
|---|---|
| **Entity Preparation** | `prepare(T entity, boolean update)` validates attributes and derives FQNs. |
| **Entity Storage** | `storeEntity(T entity, boolean update)` persists entity JSON to the database. |
| **Relationship Storage** | `storeRelationships(T entity)` handles links in the `entity_relationship` table. |

For details, see [Entity Management and Repository Layer](#2.1).

### CollectionDAO: Data Access Object Aggregator

The `CollectionDAO` interface [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:107]() aggregates specialized DAO interfaces for MySQL and PostgreSQL. It uses JDBI3 to map SQL queries to Java methods.

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:14-110](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:136-200]()

---

## Search and Indexing

### SearchRepository and SearchClient

OpenMetadata supports both Elasticsearch [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json:97]() and OpenSearch [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json:98](). The `SearchRepository` manages the lifecycle of metadata indexing.

| Feature | Description |
|---|---|
| **Natural Language Search** | Support for vector embeddings and hybrid RRF pipelines [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json:126-150](). |
| **Embedding Clients** | Integrations with Bedrock, OpenAI, Google, and DJL for generating vector embeddings [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json:151-155](). |

For details, see [Search and Indexing](#2.2).

---

## Data Quality and Test Management

The system manages data quality through `TestCase` and `TestSuite` entities.

- **TestCase**: Definition of a quality check against a data asset.
- **TestSuite**: Logical grouping of tests for execution and reporting.
- **Profiler**: Computes statistical metrics (mean, median, null counts) globally based on data types [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:93-95]().

For details, see [Data Quality and Test Management](#2.3).

---

## Event System and Workflows

### EventPubSub and Lifecycle Events

OpenMetadata uses an internal `EventPubSub` [openmetadata-service/src/main/java/org/openmetadata/service/events/EventPubSub.java:25]() (initialized in `OpenMetadataApplication` [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:96]()) to broadcast entity changes.

- **EntityLifecycleEventDispatcher**: Dispatches events related to entity lifecycle changes [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:97]().
- **AuditLogEventPublisher**: Subscribes to events to maintain an audit trail [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:90]().

For details, see [Event System and Workflows](#2.4).

---

## Authentication and Authorization

The backend supports a pluggable security architecture defined in `SecurityConfiguration` [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:102]().

- **Authentication**: Supports JWT, OIDC (Google, Azure, Okta), SAML, and LDAP [docker/development/docker-compose.yml:95-150]().
- **Authorization**: The `Authorizer` (e.g., `DefaultAuthorizer`) enforces access control policies [docker/development/docker-compose.yml:83]().

For details, see [Authentication and Authorization](#2.5).

---

## Configuration and Deployment

OpenMetadata is configured via `openmetadata.yaml` [conf/openmetadata.yaml:1](), which leverages environment variable substitution [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:18-19]().

- **Jetty 12**: Uses `UNSAFE` URI compliance for backward compatibility with special characters in entity names [conf/openmetadata.yaml:34]().
- **Virtual Threads**: Optional support for Project Loom (Java 21+) to improve concurrency [conf/openmetadata.yaml:81]().
- **Docker**: Provides compose files for MySQL [docker/development/docker-compose.yml:19]() and PostgreSQL [docker/development/docker-compose-postgres.yml:19]() backends.

For details, see [Configuration and Deployment](#2.6).

---

## Application Framework and Native Apps

The platform includes a pluggable application framework for running native services.

- **AppScheduler**: Uses Quartz [openmetadata-service/pom.xml:23]() to schedule background applications [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:89]().
- **Native Apps**: Includes `SearchIndexingApplication` and `DataInsightsApp`.

For details, see [Application Framework and Native Apps](#2.7).

---

## Database Migrations

OpenMetadata uses a hybrid migration system orchestrated by `MigrationWorkflow` [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:123]().

- **SQL Migrations**: Managed via Flyway for MySQL and PostgreSQL.
- **Native Migrations**: Custom Java logic for complex metadata transformations.
- **Bootstrap**: The `openmetadata-ops.sh` script handles migration execution in Docker environments [docker/development/docker-compose.yml:72]().

For details, see [Database Migrations](#2.8).

---

## Lineage and Domain Management

- **Lineage**: Managed via the `LineageRepository` and stored in the `entity_relationship` table.
- **Domain/Data Product**: Governance entities used to group assets by business units [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:43-47]().

For details, see [Lineage and Domain Management](#2.9).

---

## MCP Server and Java SDK

OpenMetadata provides modern interfaces for AI and programmatic integration:

- **MCP Server**: Implements the Model Context Protocol [openmetadata-service/src/main/java/org/openmetadata/service/apps/McpServerProvider.java:14]() to allow LLMs to interact with the metadata catalog [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:45]().
- **Java SDK**: A fluent client library (`openmetadata-java-client`) that provides programmatic access to all entity types [openmetadata-clients/openmetadata-java-client/pom.xml:12]().

For details, see [MCP Server and Java SDK](#2.10).

---

## Code Entity Space Bridge

```mermaid
classDiagram
    class OpenMetadataApplication {
        +run(Configuration, Environment)
        +initializeRepositories()
    }
    class Entity {
        <<Static Aggregator>>
        +getEntityRepository(entityType)
        +getCollectionDAO()
    }
    class EntityRepository {
        <<Abstract>>
        +create(UriInfo, T)
        +get(UriInfo, id, fields)
        +listInternal(filter, fields)
    }
    class CollectionDAO {
        <<Interface>>
        +tableDAO()
        +relationshipDAO()
    }
    
    OpenMetadataApplication --> Entity : initializes
    Entity --> EntityRepository : manages
    EntityRepository --> CollectionDAO : uses for SQL
```

**Diagram: Core Backend Class Relationships**

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:20](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:136](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:107]()

---

