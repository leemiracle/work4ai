# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-for-docker-build-and-push/action.yml](.github/actions/prepare-for-docker-build-and-push/action.yml)
- [.github/workflows/airflow-apis-tests.yml](.github/workflows/airflow-apis-tests.yml)
- [.github/workflows/docker-openmetadata-db.yml](.github/workflows/docker-openmetadata-db.yml)
- [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](.github/workflows/docker-openmetadata-ingestion-base-slim.yml)
- [.github/workflows/docker-openmetadata-ingestion-base.yml](.github/workflows/docker-openmetadata-ingestion-base.yml)
- [.github/workflows/docker-openmetadata-ingestion.yml](.github/workflows/docker-openmetadata-ingestion.yml)
- [.github/workflows/docker-openmetadata-postgres.yml](.github/workflows/docker-openmetadata-postgres.yml)
- [.github/workflows/docker-openmetadata-server.yml](.github/workflows/docker-openmetadata-server.yml)
- [.github/workflows/py-sonarcloud-nightly.yml](.github/workflows/py-sonarcloud-nightly.yml)
- [.github/workflows/python-packages-publish.yml](.github/workflows/python-packages-publish.yml)
- [.github/workflows/ui-checkstyle.yml](.github/workflows/ui-checkstyle.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [common/pom.xml](common/pom.xml)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/docker-compose-quickstart/Dockerfile](docker/docker-compose-quickstart/Dockerfile)
- [docker/openmetadata-start.sh](docker/openmetadata-start.sh)
- [ingestion/README.md](ingestion/README.md)
- [ingestion/sonar-project.properties](ingestion/sonar-project.properties)
- [openmetadata-clients/openmetadata-java-client/pom.xml](openmetadata-clients/openmetadata-java-client/pom.xml)
- [openmetadata-clients/pom.xml](openmetadata-clients/pom.xml)
- [openmetadata-dist/pom.xml](openmetadata-dist/pom.xml)
- [openmetadata-service/pom.xml](openmetadata-service/pom.xml)
- [openmetadata-shaded-deps/elasticsearch-dep/pom.xml](openmetadata-shaded-deps/elasticsearch-dep/pom.xml)
- [openmetadata-shaded-deps/opensearch-dep/pom.xml](openmetadata-shaded-deps/opensearch-dep/pom.xml)
- [openmetadata-shaded-deps/pom.xml](openmetadata-shaded-deps/pom.xml)
- [openmetadata-spec/pom.xml](openmetadata-spec/pom.xml)
- [openmetadata-ui/pom.xml](openmetadata-ui/pom.xml)
- [openmetadata-ui/src/main/resources/ui/src/constants/constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/constants.ts)
- [pom.xml](pom.xml)
- [scripts/check_prerequisites.sh](scripts/check_prerequisites.sh)
- [scripts/update_version.py](scripts/update_version.py)

</details>



OpenMetadata is a unified metadata platform for data discovery, governance, and collaboration. The system is built on an open semantic context platform that connects technical metadata, data quality signals, lineage, and business semantics into a unified knowledge graph. It consists of three primary layers: a **Dropwizard REST service** (Java 21) providing metadata APIs, a **React/TypeScript UI** with internationalization support, and a **Python ingestion framework** supporting 120+ connectors to databases, dashboards, pipelines, and ML platforms. [pom.xml:23-28](), [openmetadata-service/pom.xml:11-34](), [openmetadata-clients/openmetadata-java-client/pom.xml:15-17]()

The platform enables organizations to centralize metadata from heterogeneous data sources, track column-level lineage, enforce data quality, and enable collaborative governance through glossaries, domains, and data products. [README.md:21-38](), [pom.xml:23-28]()

**Key Capabilities:**
- **Data Discovery**: Semantic search across tables, dashboards, pipelines, ML models, and other data assets. [README.md:51](), [README.md:99-102]()
- **Lineage Tracking**: End-to-end lineage capture, including table-level and column-level flow. [README.md:120-145]()
- **Data Quality**: Integrated profiling and test case management to build trust signals. [README.md:104-118]()
- **Governance**: Business meaning layered via glossaries, classifications, and data contracts. [README.md:163-186]()
- **AI Context**: Provides a Model Context Protocol (MCP) server to give AI assistants governed data context. [README.md:50](), [pom.xml:39]()

Sources: [pom.xml:22-28](), [README.md:19-57](), [openmetadata-service/pom.xml:12-35]()

## System Architecture

OpenMetadata follows a multi-tier architecture with clear separation between presentation, business logic, ingestion, and storage layers. The backend is a Dropwizard application providing REST APIs, the frontend is a React SPA, and the ingestion layer is a Python framework with pluggable connectors. [openmetadata-service/pom.xml:169-174](), [openmetadata-ui/pom.xml:94-116]()

For details, see [System Architecture](#1.1).

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI["React UI<br/>openmetadata-ui<br/>Ant Design + MUI"]
        Vite["Build System<br/>frontend-maven-plugin"]
    end
    
    subgraph "Backend Services"
        API["OpenMetadata Service<br/>Dropwizard<br/>openmetadata-service"]
        SDK["Java SDK<br/>openmetadata-java-client"]
        MCP["MCP Server<br/>openmetadata-mcp"]
    end
    
    subgraph "Core Components"
        REPO["EntityRepository Layer<br/>CRUD & Validation"]
        DAO["CollectionDAO<br/>JDBI3 Interface"]
        SEARCH["SearchRepository<br/>ElasticSearch/OpenSearch Client"]
    end
    
    subgraph "Data Layer"
        DB[("MySQL/PostgreSQL<br/>Entity Storage")]
        ES[("Elasticsearch/OpenSearch<br/>Search Index")]
    end
    
    subgraph "Ingestion Layer"
        PYTHON["Ingestion Framework<br/>Python Connectors"]
        AIRFLOW["Orchestration<br/>OpenMetadataHook"]
    end
    
    UI -->|"REST API"| API
    SDK -->|"REST API"| API
    MCP --> API
    API --> REPO
    REPO --> DAO
    DAO --> DB
    REPO --> SEARCH
    SEARCH --> ES
    PYTHON --> API
```

**Key Components:**
- **Frontend**: React application using `frontend-maven-plugin` for Node (v22.17.0) and Yarn integration. [openmetadata-ui/pom.xml:96-116]()
- **Backend API**: Java-based service leveraging Dropwizard for REST resources and JDBI for database interaction. [openmetadata-service/pom.xml:169-197]()
- **Search**: `SearchRepository` abstracts operations for both `elasticsearch-deps` and `opensearch-deps`. [openmetadata-service/pom.xml:146-154]()
- **Clients**: Native support via `openmetadata-java-client` and Python-based ingestion tools. [openmetadata-clients/openmetadata-java-client/pom.xml:12-13](), [Makefile:52-60]()

Sources: [openmetadata-service/pom.xml:141-204](), [openmetadata-ui/pom.xml:94-159](), [pom.xml:31-44]()

## Metadata Flow Through the System

Metadata is extracted from external sources, processed by the backend repositories, persisted in relational storage, and indexed for high-performance discovery.

### End-to-End Metadata Pipeline

```mermaid
graph LR
    subgraph "Ingestion & Ops"
        CONN["Python Connectors<br/>ingestion/src"]
        MIGRATE["MigrationWorkflow<br/>openmetadata-ops.sh"]
    end
    
    subgraph "REST API Layer"
        REST["Dropwizard Server<br/>Port 8585"]
    end
    
    subgraph "Backend Processing"
        REPO["EntityRepository<br/>prepare/store/index"]
        DAO["CollectionDAO<br/>JDBI3 SQL"]
    end
    
    subgraph "Storage"
        RDBMS[("MySQL/Postgres<br/>Relational Data")]
        SEARCH[("ES/OpenSearch<br/>Search Indices")]
    end
    
    CONN -->|"POST /api/v1"| REST
    MIGRATE -->|"Bootstrap"| REST
    REST --> REPO
    REPO --> DAO
    DAO --> RDBMS
    REPO --> SEARCH
    SEARCH --> SEARCH_ENG[("Search Engine")]
```

**Flow Steps:**
1. **Extraction**: Python connectors (e.g., Snowflake, BigQuery) extract metadata and push it to the server. [Makefile:52-60]()
2. **Bootstrap & Migration**: The system uses a hybrid migration system (Flyway + native) managed via `openmetadata-ops.sh`. [docker/openmetadata-start.sh:32-38]()
3. **Persistence**: The backend uses `jdbi3-sqlobject` to manage entity state in the database. [openmetadata-service/pom.xml:195-197]()
4. **Indexing**: Metadata changes are propagated to search indices via shaded dependencies for Elasticsearch and OpenSearch. [openmetadata-shaded-deps/elasticsearch-dep/pom.xml:11-13](), [openmetadata-shaded-deps/opensearch-dep/pom.xml:11-13]()

Sources: [openmetadata-service/pom.xml:146-154](), [docker/development/Dockerfile:24-38](), [Makefile:71-80]()

## Technology Stack

The platform uses a modern, enterprise-grade stack optimized for metadata management.

| Layer | Technology | Version | Key Files/Modules |
|-------|------------|---------|-------------------|
| **Backend** | Dropwizard, Java | 5.0.0, 21 | `openmetadata-service` |
| **Database** | MySQL / PostgreSQL | 9.3.0 / 42.7.11 | `pom.xml:99-100` |
| **Search** | Elasticsearch / OpenSearch | 7.17.25 / 2.6.0 | `pom.xml:105-106` |
| **Frontend** | React, TypeScript | 18.x | `openmetadata-ui` |
| **Build (Java)** | Maven | 3.x | `pom.xml` |
| **Build (UI)** | Yarn / Node | v1.22 / v22.17 | `openmetadata-ui/pom.xml:113-114` |
| **Deployment** | Docker / K8s | Alpine 3 | `docker/development/Dockerfile` |

**Core Architectural Patterns:**
- **Entity Repository**: Centralized logic for entity lifecycles (Tables, Topics, Dashboards, etc.). [pom.xml:31-33]()
- **Shaded Dependencies**: Used for search clients to avoid classpath conflicts between Elasticsearch and OpenSearch. [openmetadata-shaded-deps/pom.xml:6-9]()
- **Type Safety**: JSON Schemas in `openmetadata-spec` drive code generation for Java, Python, and TypeScript. [openmetadata-spec/pom.xml:1-10](), [Makefile:52-60]()

Sources: [pom.xml:71-117](), [openmetadata-service/pom.xml:14-35](), [openmetadata-ui/pom.xml:15-21]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-openmetadata-test-environment/action.yml](.github/actions/setup-openmetadata-test-environment/action.yml)
- [.gitignore](.gitignore)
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
- [ingestion/.basedpyright/baseline.json](ingestion/.basedpyright/baseline.json)
- [ingestion/Dockerfile](ingestion/Dockerfile)
- [ingestion/Dockerfile.ci](ingestion/Dockerfile.ci)
- [ingestion/Makefile](ingestion/Makefile)
- [ingestion/airflow-constraints-3.2.1.txt](ingestion/airflow-constraints-3.2.1.txt)
- [ingestion/ingestion_dependency.sh](ingestion/ingestion_dependency.sh)
- [ingestion/noxfile.py](ingestion/noxfile.py)
- [ingestion/operators/docker/Dockerfile](ingestion/operators/docker/Dockerfile)
- [ingestion/operators/docker/Dockerfile.ci](ingestion/operators/docker/Dockerfile.ci)
- [ingestion/pyproject.toml](ingestion/pyproject.toml)
- [ingestion/setup.py](ingestion/setup.py)
- [ingestion/src/airflow_provider_openmetadata/lineage/operator.py](ingestion/src/airflow_provider_openmetadata/lineage/operator.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py)
- [ingestion/src/metadata/readers/dataframe/avro.py](ingestion/src/metadata/readers/dataframe/avro.py)
- [ingestion/src/metadata/readers/dataframe/mf4.py](ingestion/src/metadata/readers/dataframe/mf4.py)
- [ingestion/tests/unit/airflow/test_airflow_metadata.py](ingestion/tests/unit/airflow/test_airflow_metadata.py)
- [ingestion/tests/unit/test_mf4_reader.py](ingestion/tests/unit/test_mf4_reader.py)
- [ingestion/tests/unit/topology/pipeline/test_airflow.py](ingestion/tests/unit/topology/pipeline/test_airflow.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py](openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py)
- [openmetadata-airflow-apis/pyproject.toml](openmetadata-airflow-apis/pyproject.toml)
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



This document provides a comprehensive overview of the OpenMetadata system architecture, detailing how the various components interact to provide a unified metadata management platform. It covers the backend services, ingestion framework, search system, data storage, and frontend components that work together to catalog, discover, and govern data assets across an organization.

## System Overview

OpenMetadata is a distributed metadata management platform built using a microservices architecture. The system consists of several key layers:

- **Backend Services**: Java-based REST API services using the Dropwizard framework [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:20-23]().
- **Ingestion Framework**: Python-based framework for extracting metadata from various data sources [ingestion/setup.py:12-20]().
- **Search System**: Integration with Elasticsearch or OpenSearch for metadata discovery [openmetadata-service/pom.xml:146-154]().
- **Data Layer**: Relational database (MySQL/PostgreSQL) for metadata persistence via JDBI [openmetadata-service/pom.xml:191-197]().
- **Frontend**: React-based user interface for metadata exploration and management.

### High-Level Component Interaction

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI["React Application<br/>openmetadata-ui"]
    end
    
    subgraph "API Gateway Layer"
        OMApp["OpenMetadataApplication<br/>Dropwizard Server"]
        RestAPI["REST API Resources<br/>org.openmetadata.service.resources"]
    end
    
    subgraph "Service Layer"
        EntityRepos["EntityRepository<br/>CRUD Operations"]
        SearchRepo["SearchRepository<br/>Index Management"]
        AppScheduler["AppScheduler<br/>Native Apps & Jobs"]
    end
    
    subgraph "Data Access Layer"
        CollectionDAO["CollectionDAO<br/>JDBI Interface"]
    end
    
    subgraph "External Systems"
        SearchEngine["Elasticsearch/OpenSearch<br/>Metadata Index"]
        Database["MySQL/PostgreSQL<br/>Metadata Store"]
        IngestionSources["Data Sources<br/>Databases, Dashboards, etc."]
    end
    
    subgraph "Ingestion Layer"
        IngestionFramework["Python Ingestion<br/>metadata-ingestion"]
        AirflowDAGs["Airflow Integration<br/>Orchestration"]
    end
    
    UI --> RestAPI
    RestAPI --> OMApp
    OMApp --> EntityRepos
    OMApp --> SearchRepo
    OMApp --> AppScheduler
    
    EntityRepos --> CollectionDAO
    SearchRepo --> CollectionDAO
    
    CollectionDAO --> Database
    SearchRepo --> SearchEngine
    
    IngestionFramework --> IngestionSources
    AirflowDAGs --> IngestionFramework
    IngestionFramework --> RestAPI
```

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:89-96](), [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:132-150](), [ingestion/setup.py:139-170]()

## Backend Services Architecture

The backend is built on the Dropwizard framework and follows a layered architecture pattern. The `OpenMetadataApplication` class serves as the main entry point, orchestrating the initialization of various components like JDBI, repositories, and resources [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:14-130]().

### Backend Class Relationships

```mermaid
graph TB
    subgraph "Application Layer"
        OMApp["OpenMetadataApplication"]
        Config["OpenMetadataApplicationConfig"]
    end
    
    subgraph "Resource Layer"
        TableResource["TableResource<br/>/v1/tables"]
        GlossaryResource["GlossaryTermResource<br/>/v1/glossaryTerms"]
    end
    
    subgraph "Repository Layer"
        EntityRepository["EntityRepository<T>"]
        TableRepository["TableRepository"]
        GlossaryTermRepository["GlossaryTermRepository"]
    end
    
    subgraph "Data Access Layer"
        CollectionDAO["CollectionDAO"]
        TableDAO["TableDAO"]
    end
    
    subgraph "Database Layer"
        JDBI["JDBI Framework"]
        DB["MySQL/Postgres"]
    end
    
    OMApp --> TableResource
    OMApp --> GlossaryResource
    
    TableResource --> TableRepository
    GlossaryResource --> GlossaryTermRepository
    
    TableRepository -- extends --> EntityRepository
    GlossaryTermRepository -- extends --> EntityRepository
    
    EntityRepository --> CollectionDAO
    CollectionDAO --> TableDAO
    TableDAO --> JDBI
    JDBI --> DB
```

The system uses the Repository pattern extensively. `EntityRepository` provides common logic for all entities, such as handling owners, tags, and versioning [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:109-111](). The backend also supports an application framework via `AppScheduler` for running native tasks like search re-indexing [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:89-89]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:105-112](), [openmetadata-service/pom.xml:191-197]()

## Ingestion Framework Architecture

The ingestion framework is a Python system that extracts metadata and pushes it to the OpenMetadata API. It uses a plugin architecture defined in `setup.py` to manage dependencies for various connectors [ingestion/setup.py:21-80]().

### Ingestion Component Flow

```mermaid
graph TB
    subgraph "Ingestion Framework"
        Runner["TopologyRunnerMixin"]
        Source["Source Interface"]
        Sink["Sink (OpenMetadata REST)"]
    end

    subgraph "Connectors"
        Snowflake["SnowflakeSource"]
        BigQuery["BigQuerySource"]
        Redshift["RedshiftSource"]
        AirflowSrc["AirflowSource"]
    end

    subgraph "Orchestration"
        Airflow["Apache Airflow"]
        ManagedAPIs["openmetadata-managed-apis"]
    end

    Airflow --> ManagedAPIs
    ManagedAPIs --> Runner
    Runner --> Source
    Source --> Snowflake
    Source --> BigQuery
    Source --> Redshift
    Source --> AirflowSrc
    Snowflake --> Sink
    Sink --> "OpenMetadata API"
```

The framework supports specific dependencies for databases like `snowflake-sqlalchemy` [ingestion/setup.py:60-60]() and `sqlalchemy-bigquery` [ingestion/setup.py:74-74](). The `AirflowSource` is specifically designed to extract pipeline metadata and status from Airflow's internal database [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:129-133]().

Sources: [ingestion/setup.py:21-80](), [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:129-143]()

## Data Layer Architecture

OpenMetadata uses `JDBI` to map Java objects to database tables [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:73-74](). The `CollectionDAO` interface acts as the central hub for all SQL operations [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:107-107]().

### Data Entity Space Mapping

| Code Entity | Database Table / Concept | Purpose |
| :--- | :--- | :--- |
| `CollectionDAO` | `JDBI` Collection | Central interface for all database access [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:107-107]() |
| `MigrationDAO` | Migration tables | Handles database schema evolution [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:110-110]() |
| `SystemRepository` | System Config | Manages global system state and configuration [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:111-111]() |
| `AppScheduler` | Quartz / Job Store | Manages scheduled native applications [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:89-89]() |

```mermaid
graph LR
    subgraph "Code Entity Space"
        CDAO["CollectionDAO"]
        ERepo["EntityRepository"]
        MDAO["MigrationDAO"]
    end

    subgraph "Database Space"
        MySQL["openmetadata_mysql"]
        Postgres["openmetadata_postgresql"]
        Flyway["Schema Migration"]
    end

    ERepo --> CDAO
    MDAO --> Flyway
    CDAO --> MySQL
    CDAO --> Postgres
```

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:107-111](), [docker/development/docker-compose.yml:19-24](), [docker/development/docker-compose-postgres.yml:19-23]()

## Configuration and Deployment

The system is configured via `openmetadata.yaml`, which defines server ports, thread pools, and URI compliance settings [conf/openmetadata.yaml:24-34]().

### Configuration Mapping

- **Server**: Configures Jetty connectors and performance settings [conf/openmetadata.yaml:24-58]().
- **Thread Pool**: Defines `maxThreads` and `enableVirtualThreads` (Project Loom) for high concurrency [conf/openmetadata.yaml:71-81]().
- **QoS**: Quality of Service settings to prevent database connection exhaustion [conf/openmetadata.yaml:157-163]().
- **Cache**: Memory settings for entity and auth caches [conf/openmetadata.yaml:165-173]().

Deployment is often handled via Docker, with specific images for the server and the ingestion framework [ingestion/Dockerfile:3-10](). The ingestion image includes complex OS dependencies for database drivers like Oracle Instant Client and MSSQL ODBC [ingestion/Dockerfile:45-61]().

Sources: [conf/openmetadata.yaml:24-81](), [conf/openmetadata.yaml:157-173](), [ingestion/Dockerfile:3-61]()

---

# Page: Backend Services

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

# Page: Entity Management and Repository Layer

# Entity Management and Repository Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/sql/migrations/native/2.0.0/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/2.0.0/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/2.0.0/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/2.0.0/postgres/schemaChanges.sql)
- [ingestion/src/metadata/antlr/split_listener.py](ingestion/src/metadata/antlr/split_listener.py)
- [ingestion/tests/unit/metadata/utils/test_entity_link.py](ingestion/tests/unit/metadata/utils/test_entity_link.py)
- [ingestion/tests/unit/test_entity_link.py](ingestion/tests/unit/test_entity_link.py)
- [ingestion/tests/unit/test_incremental_extraction.py](ingestion/tests/unit/test_incremental_extraction.py)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java)
- [openmetadata-sdk/src/main/java/org/openmetadata/sdk/services/context/ContextMemoryService.java](openmetadata-sdk/src/main/java/org/openmetadata/sdk/services/context/ContextMemoryService.java)
- [openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java](openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java](openmetadata-service/src/main/java/org/openmetadata/service/Entity.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ChartRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ChartRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ContainerRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ContainerRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DashboardDataModelRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DashboardDataModelRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DashboardRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DashboardRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/MlModelRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/MlModelRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/PipelineRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/PipelineRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/SearchIndexRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/SearchIndexRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/StoredProcedureRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/StoredProcedureRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TableRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TableRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TopicRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TopicRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/ai/McpExecutionResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/ai/McpExecutionResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/context/ContextMemoryMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/context/ContextMemoryMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/context/ContextMemoryResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/context/ContextMemoryResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/context/ContextMemoryVisibility.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/context/ContextMemoryVisibility.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dashboards/DashboardResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dashboards/DashboardResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/DatabaseResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/DatabaseResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/DatabaseSchemaResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/DatabaseSchemaResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/StoredProcedureResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/StoredProcedureResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/TableResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/TableResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/datamodels/DashboardDataModelResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/datamodels/DashboardDataModelResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/mlmodels/MlModelResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/mlmodels/MlModelResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/pipelines/PipelineResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/pipelines/PipelineResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/searchindex/SearchIndexResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/searchindex/SearchIndexResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/dashboard/DashboardServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/dashboard/DashboardServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/database/DatabaseServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/database/DatabaseServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/messaging/MessagingServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/messaging/MessagingServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/metadata/MetadataServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/metadata/MetadataServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/mlmodel/MlModelServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/mlmodel/MlModelServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/pipeline/PipelineServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/pipeline/PipelineServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/searchIndexes/SearchServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/searchIndexes/SearchServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/storage/StorageServiceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/storage/StorageServiceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/storages/ContainerResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/storages/ContainerResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchResultCsvExporter.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchResultCsvExporter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java)
- [openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java](openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/EntityLinkGrammarTest.java](openmetadata-service/src/test/java/org/openmetadata/service/EntityLinkGrammarTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/resources/context/ContextMemoryStatusTransitionTest.java](openmetadata-service/src/test/java/org/openmetadata/service/resources/context/ContextMemoryStatusTransitionTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/resources/context/ContextMemoryVisibilityTest.java](openmetadata-service/src/test/java/org/openmetadata/service/resources/context/ContextMemoryVisibilityTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java](openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java)
- [openmetadata-spec/src/main/antlr4/org/openmetadata/schema/EntityLink.g4](openmetadata-spec/src/main/antlr4/org/openmetadata/schema/EntityLink.g4)
- [openmetadata-ui/src/main/resources/ui/playwright/constant/permission.ts](openmetadata-ui/src/main/resources/ui/playwright/constant/permission.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/ServiceCreationPermissions.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/ServiceCreationPermissions.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Policies.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Policies.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Roles.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Roles.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/roles.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/roles.ts)
- [openmetadata-ui/src/main/resources/ui/src/antlr/EntityLinkSplitListener.js](openmetadata-ui/src/main/resources/ui/src/antlr/EntityLinkSplitListener.js)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/AddPolicyPage/AddPolicyPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/AddPolicyPage/AddPolicyPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/AddRulePage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/AddRulePage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/AddRulePage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/AddRulePage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/EditRulePage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/EditRulePage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/EditRulePage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/EditRulePage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/PoliciesDetailPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/PoliciesDetailPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/PoliciesDetailPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/PoliciesDetailPage/PoliciesDetailPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/RuleForm/RuleForm.tsx](openmetadata-ui/src/main/resources/ui/src/pages/PoliciesPage/RuleForm/RuleForm.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/RolesPage/AddRolePage/AddRolePage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/RolesPage/AddRolePage/AddRolePage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/RolesPage/RolesDetailPage/RolesDetailPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/RolesPage/RolesDetailPage/RolesDetailPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/RolesPage/RolesDetailPage/RolesDetailPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/RolesPage/RolesDetailPage/RolesDetailPage.tsx)

</details>



## Purpose and Scope

The Entity Management and Repository Layer provides the core abstraction for persisting, retrieving, and managing all metadata entities in OpenMetadata. This layer implements the Repository pattern to encapsulate database access, relationship management, and business logic for entities such as Tables, Databases, Glossary Terms, and Ingestion Pipelines.

This document covers:
- The `EntityRepository<T>` pattern and its lifecycle methods.
- The `CollectionDAO` interface for database access via JDBI.
- Entity relationship management through the `entity_relationship` table.
- CRUD operations, field management strategies, and batch optimization.
- The topology-driven approach to entity hierarchies.

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:14-52](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:14-140]()

---

## Architecture Overview

The repository layer follows a strict separation between REST resources, business logic, and data access. Entities are stored as JSON documents in the database, while relationships are maintained in a separate normalized table.

### Natural Language to Code Entity Mapping
The following diagram maps high-level system concepts to their specific implementation classes and database tables.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Metadata["Metadata Entity"]
        Rel["Relationship"]
        CustomProp["Custom Property"]
        DAO["Data Access Object"]
    end

    subgraph "Code Entity Space"
        Metadata --- EntityInterface["EntityInterface<br/>(org.openmetadata.schema)"]
        Metadata --- EntityRepo["EntityRepository&lt;T&gt;<br/>(org.openmetadata.service.jdbi3)"]
        Rel --- RelDAO["RelationshipDAO<br/>(CollectionDAO.RelationshipDAO)"]
        CustomProp --- ExtDAO["ExtensionDAO<br/>(CollectionDAO.ExtensionDAO)"]
        DAO --- CollDAO["CollectionDAO<br/>(org.openmetadata.service.jdbi3)"]
    end

    subgraph "Persistence Space"
        EntityTable[("entity_table<br/>(JSON Column)")]
        RelTable[("entity_relationship<br/>(fromId, toId, relation)")]
    end

    EntityRepo --> EntityTable
    RelDAO --> RelTable
```
**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java:86-113](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:185-484]()

---

## The EntityRepository Pattern

`EntityRepository<T>` is the abstract base class that all entity repositories (e.g., `TableRepository`, `PipelineRepository`) extend. It defines the lifecycle of an entity from creation to deletion.

### Core Lifecycle Methods
Repositories implement several key hooks to manage entity state:

| Method | Role | Implementation Example |
|:-------|:-----|:-----------------------|
| `setFullyQualifiedName` | Generates the unique FQN based on hierarchy. | [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TableRepository.java:581-584]() |
| `prepare` | Validates entity state before storage (e.g., checking if parent exists). | [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:1193-1220]() |
| `storeEntity` | Serializes the entity to JSON for the database. | [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:532-545]() |
| `storeRelationships` | Persists edges in the graph (e.g., Owner, Domain). | [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:547-562]() |
| `setFields` | Populates lazy-loaded fields like `tags` or `owners`. | [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TableRepository.java:177-214]() |

### Data Flow: Entity Creation
This diagram shows the flow of a `CreateTable` request through the repository layer.

```mermaid
sequenceDiagram
    participant API as TableResource
    participant Repo as TableRepository
    participant DAO as TableDAO
    participant DB as DB (table_entity)

    API->>Repo: create(uriInfo, table)
    Repo->>Repo: prepare(table, false)
    Note over Repo: Set FQN: service.db.schema.table
    Repo->>Repo: validateEntity(table)
    Repo->>DAO: insert(table.json)
    DAO->>DB: INSERT INTO table_entity (json)
    Repo->>Repo: storeRelationships(table)
    Note over Repo: Add CONTAINS rel from Schema
    Repo->>Repo: publishEvent(ENTITY_CREATED)
```
**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:1193-1275](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TableRepository.java:567-648]()

---

## CollectionDAO and JDBI Integration

`CollectionDAO` is the primary interface for all database operations. It uses JDBI's SQL Objects to map Java methods to SQL queries. It aggregates specific DAOs for every entity type.

### DAO Structure
- **Entity DAOs**: CRUD operations on JSON documents (e.g., `TableDAO`, `TopicDAO`). [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:232-234]()
- **Relationship DAO**: Manages the `entity_relationship` table. [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:533-652]()
- **Extension DAO**: Handles custom properties and external metadata. [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:654-727]()
- **TagUsage DAO**: Manages tag-to-entity associations. [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:729-813]()

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:185-484](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java:1-50]()

---

## Topology-Driven Approach and Relationships

OpenMetadata uses a topology-driven approach where entities are organized in a strict hierarchy (e.g., Service -> Database -> Schema -> Table). Relationships are NOT stored within the entity JSON; instead, they are maintained as directed edges in the `entity_relationship` table.

### Relationship Types
Relationships are defined in the `Relationship` enum and stored with a source (`fromId`) and target (`toId`).

| Relationship | Description | Source Entity | Target Entity |
|:-------------|:------------|:--------------|:--------------|
| `CONTAINS` | Hierarchical parent-child | `DatabaseSchema` | `Table` |
| `OWNS` | Ownership association | `User` / `Team` | `Table` / `Dashboard` |
| `MENTIONED_IN` | Mentioned in a thread | `User` | `Thread` |
| `HAS` | Asset classification | `Domain` | `Table` |

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:17-23](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:3321-3444]()

### Relationship Persistence Logic
When an entity is saved, the repository ensures all relationships are synchronized. For example, in `TableRepository`, the repository ensures the table is linked to its parent `DatabaseSchema`.

```mermaid
graph LR
    subgraph "Entity JSON"
        T["Table Entity JSON"]
    end
    
    subgraph "Relationship Table"
        R1["(Schema_ID) -- CONTAINS --> (Table_ID)"]
        R2["(User_ID) -- OWNS --> (Table_ID)"]
        R3["(Domain_ID) -- HAS --> (Table_ID)"]
    end

    T -.-> R1
    T -.-> R2
    T -.-> R3
```
**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TableRepository.java:753-889](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:547-562]()

---

## Field Management and Batch Optimization

To prevent large JSON payloads and "N+1" query problems, the repository layer uses a `Fields` filter and batch loading.

### Lazy Loading with `Fields`
API consumers specify which fields they need (e.g., `?fields=owners,tags`). The repository's `setFields` method only queries the relationship or extension tables for those specific fields. [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:131-131]()

### Batch Fetching
When listing multiple entities (e.g., `GET /v1/tables`), the repository uses `setFieldsInBulk` to fetch relationships for all entities in a single SQL query.

```mermaid
sequenceDiagram
    participant Client
    participant Repo as TableRepository
    participant RelDAO as RelationshipDAO

    Client->>Repo: listEntities(fields=["owners"])
    Repo->>RelDAO: findToBatch(entityIds, relation="OWNS")
    Note over RelDAO: SELECT * FROM entity_relationship <br/> WHERE toId IN (...) AND relation=2
    RelDAO-->>Repo: Map of EntityID to OwnerIDs
    Repo->>Repo: Map owners back to Table objects
```
**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:2231-2355](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TableRepository.java:216-308]()

---

## Entity Versioning and Change Tracking

Every update to an entity generates a `ChangeDescription`. OpenMetadata tracks:
- **Minor Changes (0.1)**: Description updates, tag additions. [openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java:80-80]()
- **Major Changes (1.0)**: Column deletions, data type changes. [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:79-80]()

These changes are stored in the entity's history and published as `ChangeEvent` objects to the internal `ChangeEventRepository`.

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:1393-1529](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:1604-1658]()

---

# Page: Search and Indexing

# Search and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [ingestion/examples/sample_data/datasets/tables.json](ingestion/examples/sample_data/datasets/tables.json)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/MultiDomainHasDomainIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/MultiDomainHasDomainIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/BulkSink.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/BulkSink.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/DistributedIndexingStrategy.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/DistributedIndexingStrategy.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/DistributedReindexStatsMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/DistributedReindexStatsMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/ElasticSearchBulkSink.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/ElasticSearchBulkSink.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/IndexingFailureRecorder.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/IndexingFailureRecorder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/OpenSearchBulkSink.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/OpenSearchBulkSink.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/ReindexingOrchestrator.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/ReindexingOrchestrator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/StatsReconciler.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/StatsReconciler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/DistributedJobStatsAggregator.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/DistributedJobStatsAggregator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/DistributedSearchIndexCoordinator.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/DistributedSearchIndexCoordinator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/PartitionWorker.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/PartitionWorker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/SearchIndexJob.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/SearchIndexJob.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/DefaultInheritedFieldEntitySearch.java](openmetadata-service/src/main/java/org/openmetadata/service/search/DefaultInheritedFieldEntitySearch.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/InheritedFieldEntitySearch.java](openmetadata-service/src/main/java/org/openmetadata/service/search/InheritedFieldEntitySearch.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java](openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/QueryFilterBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/QueryFilterBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryWorker.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryWorker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchListFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchListFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticAggregationBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticAggregationBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticHighlightBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticHighlightBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticQueryBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticQueryBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/queries/ElasticQueryBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/queries/ElasticQueryBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/DocBuildContext.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/DocBuildContext.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/LineageIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/LineageIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchAggregationBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchAggregationBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchQueryBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchQueryBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchRequestBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchRequestBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/queries/OpenSearchQueryBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/queries/OpenSearchQueryBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/security/ConditionCollector.java](openmetadata-service/src/main/java/org/openmetadata/service/search/security/ConditionCollector.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/security/RBACConditionEvaluator.java](openmetadata-service/src/main/java/org/openmetadata/service/search/security/RBACConditionEvaluator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/socket/Jetty12WebSocketHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/socket/Jetty12WebSocketHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java](openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/workflows/searchIndex/PaginatedEntitiesSource.java](openmetadata-service/src/main/java/org/openmetadata/service/workflows/searchIndex/PaginatedEntitiesSource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/workflows/searchIndex/PaginatedEntityTimeSeriesSource.java](openmetadata-service/src/main/java/org/openmetadata/service/workflows/searchIndex/PaginatedEntityTimeSeriesSource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/workflows/searchIndex/ReindexingUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/workflows/searchIndex/ReindexingUtil.java)
- [openmetadata-service/src/main/resources/json/data/policy/OrganizationPolicy.json](openmetadata-service/src/main/resources/json/data/policy/OrganizationPolicy.json)
- [openmetadata-service/src/main/resources/json/data/settings/searchSettings.json](openmetadata-service/src/main/resources/json/data/settings/searchSettings.json)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/DistributedIndexingStrategyTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/DistributedIndexingStrategyTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/OpenSearchBulkSinkBehaviorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/OpenSearchBulkSinkBehaviorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/ReindexingOrchestratorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/ReindexingOrchestratorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/DistributedSearchIndexCoordinatorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/DistributedSearchIndexCoordinatorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/JobRecoveryOrphanDetectionTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/JobRecoveryOrphanDetectionTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/PartitionWorkerTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/PartitionWorkerTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/SearchListFilterTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/SearchListFilterTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultInheritedFieldEntitySearchTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultInheritedFieldEntitySearchTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/QueryFilterBuilderTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/QueryFilterBuilderTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/security/ElasticSearchRBACConditionEvaluatorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/security/ElasticSearchRBACConditionEvaluatorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/security/OpenSearchRBACConditionEvaluatorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/security/OpenSearchRBACConditionEvaluatorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java)
- [openmetadata-spec/src/main/java/org/openmetadata/schema/utils/ResultList.java](openmetadata-spec/src/main/java/org/openmetadata/schema/utils/ResultList.java)
- [openmetadata-spec/src/main/resources/json/schema/api/tests/createTestCase.json](openmetadata-spec/src/main/resources/json/schema/api/tests/createTestCase.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json](openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json)
- [openmetadata-spec/src/main/resources/json/schema/tests/testCase.json](openmetadata-spec/src/main/resources/json/schema/tests/testCase.json)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/api/tests/createTestCase.ts](openmetadata-ui/src/main/resources/ui/src/generated/api/tests/createTestCase.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/tests/testCase.ts](openmetadata-ui/src/main/resources/ui/src/generated/tests/testCase.ts)

</details>



This document describes OpenMetadata's search and indexing system, which maintains Elasticsearch or OpenSearch indexes synchronized with the relational database to enable fast discovery and querying of metadata entities.

**Purpose**: This page covers the architecture, index management, entity synchronization, and search operations. For information about the Search API and search request handling, see the `SearchResource` endpoints. For entity lifecycle management without search context, see [Entity Management and Repository Layer](2.1).

## Architecture Overview

The search and indexing system consists of three main layers: a `SearchRepository` coordinator, pluggable `SearchClient` implementations, and event-driven synchronization with entity repositories.

### Component Architecture

```mermaid
graph TB
    subgraph "Search Layer"
        SR["SearchRepository"]
        SIF["SearchIndexFactory"]
        SIH["SearchIndexHandler"]
    end
    
    subgraph "Client Abstraction"
        SC["SearchClient Interface"]
        ESC["ElasticSearchClient"]
        OSC["OpenSearchClient"]
    end
    
    subgraph "Client Components"
        ESIndexMgr["ElasticSearchIndexManager"]
        ESEntityMgr["ElasticSearchEntityManager"]
        ESSearchMgr["ElasticSearchSearchManager"]
        OSIndexMgr["OpenSearchIndexManager"]
        OSEntityMgr["OpenSearchEntityManager"]
        OSSearchMgr["OpenSearchSearchManager"]
    end
    
    subgraph "Entity Layer"
        ER["EntityRepository"]
        TR["TableRepository"]
        GTR["GlossaryTermRepository"]
        UR["UserRepository"]
    end
    
    subgraph "Lifecycle Events"
        ELED["EntityLifecycleEventDispatcher"]
    end
    
    subgraph "Search Engines"
        ES[("Elasticsearch")]
        OS[("OpenSearch")]
    end
    
    SR -->|creates| SC
    SR -->|registers| SIH
    SR -->|uses| SIF
    
    SC -->|implemented by| ESC
    SC -->|implemented by| OSC
    
    ESC -->|delegates to| ESIndexMgr
    ESC -->|delegates to| ESEntityMgr
    ESC -->|delegates to| ESSearchMgr
    
    OSC -->|delegates to| OSIndexMgr
    OSC -->|delegates to| OSEntityMgr
    OSC -->|delegates to| OSSearchMgr
    
    ESIndexMgr -->|manages indexes| ES
    ESEntityMgr -->|indexes docs| ES
    OSIndexMgr -->|manages indexes| OS
    OSEntityMgr -->|indexes docs| OS
    
    ER -->|publishes events| ELED
    TR -->|extends| ER
    GTR -->|extends| ER
    UR -->|extends| ER
    
    ELED -->|triggers| SIH
    SIH -->|updates indexes| SR
```

**SearchRepository Component Architecture**

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:136-236](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:21-27]()

The `SearchRepository` class serves as the central coordinator for all search and indexing operations. It maintains:

- **entityIndexMap**: Map of entity types to their `IndexMapping` configurations.
- **searchClient**: Abstraction over Elasticsearch/OpenSearch clients.
- **searchIndexFactory**: Factory for creating entity-specific search indexes.
- **clusterAlias**: Optional cluster prefix for multi-cluster deployments.

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:139-145]()

### Search Client Abstraction

The `SearchClient` interface provides a unified API for both Elasticsearch and OpenSearch:

| Interface | Description | Implementations |
|-----------|-------------|-----------------|
| `IndexManagementClient` | Index creation, deletion, alias management | `ElasticSearchIndexManager`, `OpenSearchIndexManager` |
| `EntityManagementClient` | Document CRUD, bulk operations, updates | `ElasticSearchEntityManager`, `OpenSearchEntityManager` |
| `SearchManagementClient` | Search queries, filters, pagination | `ElasticSearchSearchManager`, `OpenSearchSearchManager` |
| `AggregationManagementClient` | Aggregations, facets, counts | `ElasticSearchAggregationManager`, `OpenSearchAggregationManager` |
| `DataInsightAggregatorClient` | Data insight chart aggregations | `ElasticSearchDataInsightAggregatorManager`, `OpenSearchDataInsightAggregatorManager` |
| `GenericClient` | Health checks, generic operations | `ElasticSearchGenericManager`, `OpenSearchGenericManager` |

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:21-27](), [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java:95-100](), [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:100-105]()

## Index Management

### Index Creation and Configuration

```mermaid
graph TD
    subgraph "Index Initialization Flow"
        Start["Application Startup"]
        LoadMappings["Load Index Mappings from JSON files"]
        CreateIndexes["createIndexes"]
        RIH["RecreateIndexHandler"]
        EntityLoop["For each entity type"]
        CheckIndex{"Index exists?"}
        CreateNew["Create new index with mappings"]
        CreateAliases["Create aliases: canonical, parent"]
        Finalize["finalizeReindex"]
        End["Indexes ready"]
    end
    
    Start --> LoadMappings
    LoadMappings --> CreateIndexes
    CreateIndexes --> RIH
    RIH --> EntityLoop
    EntityLoop --> CheckIndex
    CheckIndex -->|No| CreateNew
    CheckIndex -->|Yes| CreateAliases
    CreateNew --> CreateAliases
    CreateAliases --> Finalize
    Finalize --> End
```

**Index Creation Flow**

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:242-275]()

Index mappings are loaded from JSON files and stored in `entityIndexMap`. Each entity type has a corresponding index mapping that defines field types, analyzers, and suggest fields. The index name format follows the pattern: `{clusterAlias}_{entityType}_search_index`.

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:283-294]()

### Index Aliases

Each index supports multiple aliases for different access patterns:

| Alias Type | Purpose | Example |
|------------|---------|---------|
| Canonical | Direct entity type access | `table_search_index` |
| Global | All entities search | `all` (`GLOBAL_SEARCH_ALIAS`) |
| Parent | Category-based grouping | `dataAsset` (`DATA_ASSET_SEARCH_ALIAS`) |

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:37-41]()

## Entity Synchronization

### Lifecycle Event Integration

```mermaid
sequenceDiagram
    participant ER as EntityRepository
    participant ELED as EntityLifecycleEventDispatcher
    participant SIH as SearchIndexHandler
    participant SR as SearchRepository
    participant SC as SearchClient
    participant ES as Elasticsearch/OpenSearch
    
    Note over ER: Entity created/updated/deleted
    ER->>ELED: publish(ChangeEvent)
    ELED->>SIH: handleEvent(ChangeEvent)
    
    alt ENTITY_CREATED
        SIH->>SR: createEntity(indexName, docId, json)
        SR->>SC: createEntity(indexName, docId, doc)
        SC->>ES: Index document
    else ENTITY_UPDATED
        SIH->>SR: updateEntity(indexName, docId, doc, script)
        SR->>SC: updateEntity(indexName, docId, doc, script)
        SC->>ES: Update document with script
    else ENTITY_SOFT_DELETED
        SIH->>SR: softDeleteOrRestoreEntity(indexName, docId, script)
        SR->>SC: softDeleteOrRestoreEntity(indexName, docId, script)
        SC->>ES: Update deleted flag
    else ENTITY_DELETED
        SIH->>SR: deleteEntity(indexName, docId)
        SR->>SC: deleteEntity(indexName, docId)
        SC->>ES: Delete document
    end
    
    ES-->>SC: Acknowledge
    SC-->>SR: Success
    SR-->>SIH: Complete
```

**Entity Lifecycle Event Flow**

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:189-201]()

The `SearchIndexHandler` is registered with `EntityLifecycleEventDispatcher` during `SearchRepository` initialization. This handler ensures that every change in the database is reflected in the search index.

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:189-201]()

### Update Script Mechanisms

The search index uses Painless scripts to perform in-place updates. This is crucial for performance as it avoids full document re-indexing for small changes.

#### Field Propagation Scripts

```java
// Propagate entity reference field with inheritance flag
String PROPAGATE_ENTITY_REFERENCE_FIELD_SCRIPT =
    """
    if (ctx._source.%s == null || (ctx._source.%s != null && ctx._source.%s.inherited == true)) {
      def newObject = params.%s;
      newObject.inherited = true;
      ctx._source.put('%s', newObject);
    }
    """;
```

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:59-66]()

#### Common Update Scripts

| Script Constant | Purpose | Use Case |
|----------------|---------|----------|
| `DEFAULT_UPDATE_SCRIPT` | Generic field updates | Simple field changes [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:42-54]() |
| `REMOVE_DOMAINS_CHILDREN_SCRIPT` | Remove domain from doc | Domain cleanup [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:55]() |
| `UPDATE_ASSET_DOMAIN_SCRIPT` | Update domain references | Domain migration [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:160-165]() |
| `REMOVE_TAGS_CHILDREN_SCRIPT` | Remove tags from children | Tag deletion propagation [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:135-136]() |

### Field Inheritance and Propagation

The system supports inherited fields that cascade from parent entities to children (e.g., from a Database to its Tables, or a Table to its TestCases).

```mermaid
graph TB
    subgraph "Parent Entity (e.g., Table)"
        POwners["owners: [userA, userB]<br/>inherited: false"]
        PDomains["domains: [Finance]<br/>inherited: false"]
    end
    
    subgraph "Child Entity (e.g., TestCase)"
        COwners["owners: [userA, userB]<br/>inherited: true"]
        CDomains["domains: [Finance]<br/>inherited: true"]
    end
    
    subgraph "Update Mechanism"
        ChangeEvent["Parent Owner Changed"]
        UpdateScript["Execute ADD_OWNERS_SCRIPT"]
        SearchUpdate["Update all children by parent.id query"]
    end
    
    POwners -.->|propagates| COwners
    PDomains -.->|propagates| CDomains
    
    ChangeEvent --> UpdateScript
    UpdateScript --> SearchUpdate
    SearchUpdate --> COwners
```

**Field Inheritance Pattern**

Inheritable fields defined in `SearchRepository` include `FIELD_OWNERS`, `FIELD_DOMAINS`, and `FIELD_FOLLOWERS`.

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:147-155]()

## Search Query Processing

### Search Request Flow

The `SearchResource` handles incoming REST requests and delegates to the `SearchRepository`.

```mermaid
sequenceDiagram
    participant Client
    participant SR as SearchResource
    participant SRep as SearchRepository
    participant SC as SearchClient
    participant SM as SearchManager
    participant RBAC as RBACConditionEvaluator
    participant ES as Elasticsearch/OpenSearch
    
    Client->>SR: GET /v1/search/query
    SR->>SRep: search(SearchRequest)
    SRep->>SC: search(request, subjectContext)
    
    SC->>RBAC: evaluate(subjectContext, entityType)
    RBAC-->>SC: RBAC filters
    
    SC->>ES: Execute search with filters
    ES-->>SC: Search results
    SC-->>SRep: ResultList
    SRep-->>SR: Response
    SR-->>Client: JSON response
```

**Search Request Processing Flow**

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java:95-121](), [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java:142-153]()

### RBAC Filter Integration

The `RBACConditionEvaluator` translates access policies into search filters, ensuring users only see entities they have permission to view. This is initialized within the `SearchClient` implementations.

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java:142-143](), [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:129-130]()

## Performance Optimization

### Batch and Bulk Operations

For efficient indexing during reindexing operations, the system uses bulk APIs.

```java
// Example Bulk Operation in OpenSearch
public os.org.opensearch.client.opensearch.core.BulkResponse bulkOpenSearch(List<os.org.opensearch.client.opensearch.core.bulk.BulkOperation> operations) throws IOException {
    return newClient.bulk(b -> b.operations(operations));
}
```

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:91](), [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:134]()

### Distributed Reindexing

The `DistributedSearchIndexCoordinator` manages reindexing across multiple server nodes using a partitioning strategy.

```mermaid
graph TD
    subgraph "Distributed Reindexing"
        Coordinator["DistributedSearchIndexCoordinator"]
        Strategy["DistributedIndexingStrategy"]
        Worker["PartitionWorker"]
        Sink["BulkSink (OpenSearchBulkSink/ElasticSearchBulkSink)"]
    end
    
    Coordinator -->|assigns partitions| Worker
    Worker -->|fetches| PaginatedSource["PaginatedEntitiesSource"]
    Worker -->|writes to| Sink
    Sink -->|executes| BulkOp["Bulk Request"]
```

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/distributed/PartitionWorker.java:52-114](), [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/OpenSearchBulkSink.java:71-165]()

## Key Classes and Interfaces

| Class/Interface | Location | Responsibility |
|----------------|----------|----------------|
| `SearchRepository` | [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:1]() | Central coordinator for search operations |
| `SearchClient` | [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:21]() | Abstraction for Elasticsearch/OpenSearch |
| `ElasticSearchClient` | [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java:76]() | Elasticsearch implementation |
| `OpenSearchClient` | [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:82]() | OpenSearch implementation |
| `SearchIndex` | [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java:48]() | Interface for building index documents |
| `SearchListFilter` | [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchListFilter.java:14]() | Logic for building search query filters |
| `PaginatedEntitiesSource` | [openmetadata-service/src/main/java/org/openmetadata/service/workflows/searchIndex/PaginatedEntitiesSource.java:43]() | Reader for batch entity retrieval from DB |

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:1-145](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:21-41]()

---

# Page: Data Quality and Test Management

# Data Quality and Test Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/sql/migrations/native/1.3.1/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.3.1/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.3.1/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.3.1/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.4.0/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.4.0/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.4.0/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.4.0/postgres/postDataMigrationSQLScript.sql)
- [ingestion/src/metadata/data_quality/validations/models.py](ingestion/src/metadata/data_quality/validations/models.py)
- [ingestion/src/metadata/data_quality/validations/runtime_param_setter/base_diff_params_setter.py](ingestion/src/metadata/data_quality/validations/runtime_param_setter/base_diff_params_setter.py)
- [ingestion/src/metadata/data_quality/validations/runtime_param_setter/table_diff_params_setter.py](ingestion/src/metadata/data_quality/validations/runtime_param_setter/table_diff_params_setter.py)
- [ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py](ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py)
- [ingestion/tests/integration/data_quality/conftest.py](ingestion/tests/integration/data_quality/conftest.py)
- [ingestion/tests/integration/data_quality/test_data_diff.py](ingestion/tests/integration/data_quality/test_data_diff.py)
- [ingestion/tests/integration/data_quality/test_data_quality.py](ingestion/tests/integration/data_quality/test_data_quality.py)
- [ingestion/tests/integration/ometa/test_ometa_server_api.py](ingestion/tests/integration/ometa/test_ometa_server_api.py)
- [ingestion/tests/unit/metadata/data_quality/test_data_diff.py](ingestion/tests/unit/metadata/data_quality/test_data_diff.py)
- [ingestion/tests/unit/metadata/data_quality/test_table_diff_param_setter.py](ingestion/tests/unit/metadata/data_quality/test_table_diff_param_setter.py)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestSuiteResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestSuiteResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java](openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java](openmetadata-service/src/main/java/org/openmetadata/service/Entity.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/SystemRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/SystemRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResolutionStatusRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResolutionStatusRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResultRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResultRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WebAnalyticEventRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WebAnalyticEventRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityTimeSeriesResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityTimeSeriesResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResolutionStatusResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResolutionStatusResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResultResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResultResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/settings/SettingsCache.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/settings/SettingsCache.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/ListWithOffsetFunction.java](openmetadata-service/src/main/java/org/openmetadata/service/util/ListWithOffsetFunction.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/RestUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/RestUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/email/EmailUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/email/EmailUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/jdbi/JdbiUtils.java](openmetadata-service/src/main/java/org/openmetadata/service/util/jdbi/JdbiUtils.java)
- [openmetadata-service/src/main/resources/json/data/tests/tableDiff.json](openmetadata-service/src/main/resources/json/data/tests/tableDiff.json)
- [openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java](openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java](openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/RestUtilTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/RestUtilTest.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/profilerConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/profilerConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/settings/settings.json](openmetadata-spec/src/main/resources/json/schema/settings/settings.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/BundleSuiteBulkOperations.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/BundleSuiteBulkOperations.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/IncidentManagerDateFilter.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/IncidentManagerDateFilter.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/incidentManager.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/incidentManager.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/AddToBundleSuiteModal/AddToBundleSuiteModal.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/AddToBundleSuiteModal/AddToBundleSuiteModal.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/DimensionalityTab/DimensionalityTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/DimensionalityTab/DimensionalityTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/ChipTrigger.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/ChipTrigger.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/FailureReasonChipGroup.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/FailureReasonChipGroup.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentScrollableList.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentScrollableList.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusIcons.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusIcons.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverHeader.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverHeader.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverShell.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverShell.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/rest/incidentManagerAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/incidentManagerAPI.ts)
- [scripts/validate_change.sh](scripts/validate_change.sh)
- [scripts/worktree_dev.sh](scripts/worktree_dev.sh)

</details>



This page documents the architecture and implementation of Data Quality (DQ) and Test Management in OpenMetadata. It covers the `TestCase` and `TestSuite` repositories, execution result handling, incident management workflows, and the integration with search and data contracts.

## Core Components and Architecture

The Data Quality framework is built on three primary entities: `TestDefinition`, `TestCase`, and `TestSuite`. These entities reside in the backend repository layer and are exposed via REST APIs.

### Code Entity Relationship

The following diagram bridges the natural language concepts to the specific Java classes and schema definitions used in the codebase.

**Diagram: Data Quality Entity Relationships**
```mermaid
classDiagram
    class TestDefinition["TestDefinition (Entity)"] {
        <<Schema>>
        +UUID id
        +TestPlatform testPlatforms
        +TestCaseParameter[] parameterDefinition
    }
    
    class TestCase["TestCase (Entity)"] {
        <<Schema>>
        +UUID id
        +EntityLink entityLink
        +EntityReference testDefinition
        +EntityReference testSuite
        +TestCaseResult testCaseResult
    }
    
    class TestSuite["TestSuite (Entity)"] {
        <<Schema>>
        +UUID id
        +Boolean basic
        +EntityReference basicEntityReference
    }

    class TestCaseRepository["TestCaseRepository.java"] {
        <<Repository>>
        +addTestCaseResult()
        +getTestCaseResults()
        +setFields()
    }

    class TestSuiteRepository["TestSuiteRepository.java"] {
        <<Repository>>
        +fetchAndSetTestCaseResultSummary()
        +listFromSearchWithOffset()
    }

    TestCaseRepository --> TestCase : "Manages"
    TestSuiteRepository --> TestSuite : "Manages"
    TestCase "*" --o "1" TestSuite : "Part of"
    TestCase "1" --* "1" TestDefinition : "Based on"
```

Sources:
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:114-139]()
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java:86-100]()
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java:100-108]()

### Test Suites: Basic vs. Logical
OpenMetadata distinguishes between two types of Test Suites:
1.  **Basic (Executable) Test Suites**: These are 1:1 mappings to a data asset (e.g., a `Table`). They are automatically created and hold the tests physically executed against that asset [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java:128-142]().
2.  **Logical Test Suites**: These are virtual groupings. A `TestCase` can belong to multiple logical suites for reporting purposes while belonging to exactly one basic suite for execution [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:143-155]().

## Test Execution and Result Flow

When a test is executed (via the Ingestion Framework or a Data Contract validation), the results are pushed to the `TestCaseRepository`.

**Diagram: Test Result Data Flow**
```mermaid
sequenceDiagram
    participant Ingestion as "Ingestion/Profiler"
    participant TCResource as "TestCaseResource.java"
    participant TCRepo as "TestCaseRepository.java"
    participant Search as "SearchRepository.java"
    participant DB as "Database (MySQL/Postgres)"

    Ingestion->>TCResource: "PUT /v1/dataQuality/testCases/{fqn}/testCaseResult"
    TCResource->>TCRepo: "addTestCaseResult(testCaseResult)"
    TCRepo->>DB: "Store in test_case_result_time_series"
    TCRepo->>Search: "updateEntity(testCase)"
    Search->>Search: "Execute PROPAGATE_TEST_SUITES_SCRIPT"
    Note over Search: "Updates indices like table_search_index"
```

### Implementation Details
- **Time-Series Storage**: Test results are stored as time-series data, managed by `EntityTimeSeriesRepository`. The canonical name for these results is `testCaseResult` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:135-140]().
- **Search Propagation**: When a test result is updated, the `SearchRepository` ensures the status is reflected in the search index for the associated data asset using specialized scripts [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java:110-111]().

Sources:
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:135-140]()
- [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java:110-113]()

## Incident Management and Resolution

Failed test cases trigger the Incident Management workflow. This is handled via `TestCaseResolutionStatus` entities and integrated with the task system.

### Resolution Workflow
- **Lifecycle**: Managed by `TestCaseRepository`, which handles fields such as `incidentId` and `reviewers` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:116-121]().
- **Task Integration**: Resolving an incident can be linked to a `Task` in the activity feed. Classes like `CloseTask` and `ResolveTask` are used to transition these states [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:59-60]().
- **UI Interaction**: The `IncidentManager` component in the UI allows users to acknowledge, reassign, and resolve incidents [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts:159-182]().

Sources:
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:115-121]()
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts:159-182]()
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java:59-60]()

## Search and Observability Features

Data quality metrics are heavily indexed to support features like the Profiler dashboard and Pipeline Observability.

### Search Indexing
The `TestSuiteRepository` supports search and provides mechanisms to clear fields and set inherited fields during search operations [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java:138-173]().

### Observability Aggregations
`TestSuiteRepository` utilizes complex Elasticsearch filters to aggregate execution summaries, providing a roll-up of test statuses (e.g., success, failed) across suites. The repository uses a `SUMMARY_FIELD` fetcher to calculate these result summaries [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java:87-127]().

Sources:
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java:87-127]()
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java:138-173]()

## List Filtering and Scoping
The `ListFilter` class provides specific conditions for DQ entities, including `getTestCaseCondition`, `getTestCaseIncidentCondition`, and `getTestSuiteFQNCondition` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java:52-56](). This allows the system to scope test cases to specific assets or owners during API calls.

Sources:
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java:52-56]()

---

# Page: Event System and Workflows

# Event System and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/sql/migrations/native/1.5.9/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.5.9/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.5.9/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.5.9/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.5.9/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.5.9/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.5.9/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.5.9/postgres/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.6.0/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.6.0/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.6.0/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.6.0/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.6.0/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.6.0/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.6.0/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.6.0/postgres/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.7.0/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.7.0/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.7.0/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.7.0/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.7.0/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.7.0/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.7.0/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.7.0/postgres/schemaChanges.sql)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/OAuth2TokenManagerIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/OAuth2TokenManagerIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/PolicyResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/PolicyResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/AbstractEventConsumer.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/AbstractEventConsumer.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/Alert.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/Alert.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/Consumer.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/Consumer.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/Destination.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/Destination.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/email/EmailPublisher.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/email/EmailPublisher.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/gchat/GChatPublisher.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/gchat/GChatPublisher.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/generic/GenericPublisher.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/generic/GenericPublisher.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/msteams/MSTeamsPublisher.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/msteams/MSTeamsPublisher.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/slack/SlackEventPublisher.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/slack/SlackEventPublisher.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/events/scheduled/EventSubscriptionScheduler.java](openmetadata-service/src/main/java/org/openmetadata/service/events/scheduled/EventSubscriptionScheduler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/exception/EventSubscriptionJobException.java](openmetadata-service/src/main/java/org/openmetadata/service/exception/EventSubscriptionJobException.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/EmailMessageDecorator.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/EmailMessageDecorator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/FeedMessageDecorator.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/FeedMessageDecorator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/GChatMessageDecorator.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/GChatMessageDecorator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MSTeamsMessageDecorator.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MSTeamsMessageDecorator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MessageDecorator.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MessageDecorator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/SlackMessageDecorator.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/SlackMessageDecorator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/factory/ParserFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/factory/ParserFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/AssetsFieldFormatter.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/AssetsFieldFormatter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/DefaultFieldFormatter.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/DefaultFieldFormatter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/OwnerFormatter.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/OwnerFormatter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/util/FormatterUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/util/FormatterUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/MainWorkflowTerminationListener.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/MainWorkflowTerminationListener.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumer.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumer.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/WorkflowVariableHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/WorkflowVariableHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/NodeInterface.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/NodeInterface.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/CheckEntityAttributesTask.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/CheckEntityAttributesTask.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/SetEntityCertificationTask.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/SetEntityCertificationTask.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/SetGlossaryTermStatusTask.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/SetGlossaryTermStatusTask.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/CreateAndRunIngestionPipelineTask.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/CreateAndRunIngestionPipelineTask.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/CreateIngestionPipelineDelegate.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/CreateIngestionPipelineDelegate.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/CreateIngestionPipelineImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/CreateIngestionPipelineImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/RunIngestionPipelineDelegate.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/RunIngestionPipelineDelegate.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/RunIngestionPipelineImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/RunIngestionPipelineImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/CheckEntityAttributesImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/CheckEntityAttributesImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppDelegate.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppDelegate.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppTask.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppTask.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/endEvent/EndEvent.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/endEvent/EndEvent.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/startEvent/StartEvent.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/startEvent/StartEvent.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/UserApprovalTask.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/UserApprovalTask.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/impl/SetApprovalAssigneesImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/impl/SetApprovalAssigneesImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/impl/SetCandidateUsersImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/impl/SetCandidateUsersImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/flowable/builders/ServiceTaskBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/flowable/builders/ServiceTaskBuilder.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EventSubscriptionRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EventSubscriptionRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/PolicyRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/PolicyRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RoleRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RoleRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WorkflowInstanceRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WorkflowInstanceRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WorkflowInstanceStateRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WorkflowInstanceStateRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v159/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v159/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v159/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v159/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v159/MigrationUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v159/MigrationUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/notifications/recipients/context/WebhookRecipient.java](openmetadata-service/src/main/java/org/openmetadata/service/notifications/recipients/context/WebhookRecipient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/bots/BotResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/bots/BotResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/events/subscription/EventSubscriptionMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/events/subscription/EventSubscriptionMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/events/subscription/EventSubscriptionResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/events/subscription/EventSubscriptionResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/policies/PolicyResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/policies/PolicyResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/teams/RoleResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/teams/RoleResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/MultiUrlJwkProvider.java](openmetadata-service/src/main/java/org/openmetadata/service/security/MultiUrlJwkProvider.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/policyevaluator/CompiledRule.java](openmetadata-service/src/main/java/org/openmetadata/service/security/policyevaluator/CompiledRule.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/policyevaluator/PolicyConditionUpdater.java](openmetadata-service/src/main/java/org/openmetadata/service/security/policyevaluator/PolicyConditionUpdater.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/FeedUtils.java](openmetadata-service/src/main/java/org/openmetadata/service/util/FeedUtils.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/OAuth2TokenManager.java](openmetadata-service/src/main/java/org/openmetadata/service/util/OAuth2TokenManager.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/SubscriptionUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/SubscriptionUtil.java)
- [openmetadata-service/src/main/resources/json/data/eventsubscription/ActivityFeedEvents.json](openmetadata-service/src/main/resources/json/data/eventsubscription/ActivityFeedEvents.json)
- [openmetadata-service/src/test/java/org/openmetadata/service/events/scheduled/EventSubscriptionSchedulerClusteringTest.java](openmetadata-service/src/test/java/org/openmetadata/service/events/scheduled/EventSubscriptionSchedulerClusteringTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/events/scheduled/EventSubscriptionSchedulerTest.java](openmetadata-service/src/test/java/org/openmetadata/service/events/scheduled/EventSubscriptionSchedulerTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/events/subscription/AlertUtilTest.java](openmetadata-service/src/test/java/org/openmetadata/service/events/subscription/AlertUtilTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumerTest.java](openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumerTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/RunIngestionPipelineImplTest.java](openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/RunIngestionPipelineImplTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/impl/SetApprovalAssigneesImplTest.java](openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/elements/nodes/userTask/impl/SetApprovalAssigneesImplTest.java)
- [openmetadata-spec/src/main/resources/json/schema/api/feed/createThread.json](openmetadata-spec/src/main/resources/json/schema/api/feed/createThread.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/events/webhook.json](openmetadata-spec/src/main/resources/json/schema/entity/events/webhook.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/feed/owner.json](openmetadata-spec/src/main/resources/json/schema/entity/feed/owner.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/feed/thread.json](openmetadata-spec/src/main/resources/json/schema/entity/feed/thread.json)
- [openmetadata-spec/src/main/resources/json/schema/events/api/createEventSubscription.json](openmetadata-spec/src/main/resources/json/schema/events/api/createEventSubscription.json)
- [openmetadata-spec/src/main/resources/json/schema/events/api/eventSubscriptionDiagnosticInfo.json](openmetadata-spec/src/main/resources/json/schema/events/api/eventSubscriptionDiagnosticInfo.json)
- [openmetadata-spec/src/main/resources/json/schema/events/eventSubscription.json](openmetadata-spec/src/main/resources/json/schema/events/eventSubscription.json)
- [openmetadata-spec/src/main/resources/json/schema/events/eventSubscriptionOffset.json](openmetadata-spec/src/main/resources/json/schema/events/eventSubscriptionOffset.json)
- [openmetadata-spec/src/main/resources/json/schema/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipelineTask.json](openmetadata-spec/src/main/resources/json/schema/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipelineTask.json)
- [openmetadata-spec/src/main/resources/json/schema/governance/workflows/workflowInstance.json](openmetadata-spec/src/main/resources/json/schema/governance/workflows/workflowInstance.json)
- [openmetadata-spec/src/main/resources/json/schema/governance/workflows/workflowInstanceState.json](openmetadata-spec/src/main/resources/json/schema/governance/workflows/workflowInstanceState.json)
- [openmetadata-ui/src/main/resources/ui/src/generated/api/feed/createThread.ts](openmetadata-ui/src/main/resources/ui/src/generated/api/feed/createThread.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/events/webhook.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/events/webhook.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/feed/thread.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/feed/thread.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/events/api/createEventSubscription.ts](openmetadata-ui/src/main/resources/ui/src/generated/events/api/createEventSubscription.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/events/api/testEventSubscriptionDestination.ts](openmetadata-ui/src/main/resources/ui/src/generated/events/api/testEventSubscriptionDestination.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/events/eventSubscription.ts](openmetadata-ui/src/main/resources/ui/src/generated/events/eventSubscription.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipelineTask.ts](openmetadata-ui/src/main/resources/ui/src/generated/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipelineTask.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/governance/workflows/workflowInstance.ts](openmetadata-ui/src/main/resources/ui/src/generated/governance/workflows/workflowInstance.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/governance/workflows/workflowInstanceState.ts](openmetadata-ui/src/main/resources/ui/src/generated/governance/workflows/workflowInstanceState.ts)

</details>



## Purpose and Scope

This document describes OpenMetadata's event-driven architecture, including the EventPubSub publish-subscribe system, event handlers for audit logging and change tracking, and the Flowable-based workflow engine for governance automation. The event system captures all entity lifecycle events (creation, updates, deletion) and enables reactive processing through multiple handler implementations.

For information about the Entity Repository layer that generates these events, see [Entity Management and Repository Layer](#2.1). For authentication and authorization that may trigger or respond to events, see [Authentication and Authorization](#2.5).

---

## System Architecture Overview

The event system is the backbone of OpenMetadata's reactive architecture, enabling decoupled processing of entity changes, audit logging, workflow automation, and external integrations.

### Event System Architecture

```mermaid
graph TB
    subgraph "Entity Operations"
        REPO["EntityRepository&lt;T&gt;"]
        CREATE["store()<br/>storeEntity()"]
        UPDATE["storeUpdate()<br/>storeEntityWithVersion()"]
        DELETE["delete()<br/>prepareHardDelete()"]
    end
    
    subgraph "Event Publishing"
        PUBSUB["EventPubSub<br/>(Singleton)"]
        PUBLISHER["publishEvent()"]
        FILTER["EventFilter<br/>filterByEventType()"]
    end
    
    subgraph "Event Types"
        CREATED["ENTITY_CREATED"]
        UPDATED["ENTITY_UPDATED"]
        FIELDS_CHANGED["ENTITY_FIELDS_CHANGED"]
        DELETED["ENTITY_DELETED"]
        SOFT_DELETED["ENTITY_SOFT_DELETED"]
        RESTORED["ENTITY_RESTORED"]
    end
    
    subgraph "Event Handlers"
        AUDIT["AuditEventHandler<br/>auditLogDAO"]
        CHANGE["ChangeEventHandler<br/>changeEventDAO"]
        WORKFLOW["WorkflowHandler<br/>Flowable Engine"]
        CUSTOM["Custom Handlers<br/>EventSubscription"]
    end
    
    subgraph "Storage & Actions"
        AUDIT_LOG[(audit_log table)]
        CHANGE_LOG[(change_event table)]
        FLOWABLE[(Flowable Tables)]
        WEBHOOKS[Webhook Delivery]
        SLACK[Slack Notifications]
        TEAMS[MS Teams]
    end
    
    REPO --> CREATE
    REPO --> UPDATE
    REPO --> DELETE
    
    CREATE --> PUBLISHER
    UPDATE --> PUBLISHER
    DELETE --> PUBLISHER
    
    PUBLISHER --> PUBSUB
    PUBSUB --> FILTER
    
    FILTER --> CREATED
    FILTER --> UPDATED
    FILTER --> FIELDS_CHANGED
    FILTER --> DELETED
    FILTER --> SOFT_DELETED
    FILTER --> RESTORED
    
    CREATED --> AUDIT
    UPDATED --> AUDIT
    DELETED --> AUDIT
    
    CREATED --> CHANGE
    UPDATED --> CHANGE
    FIELDS_CHANGED --> CHANGE
    DELETED --> CHANGE
    
    CREATED --> WORKFLOW
    UPDATED --> WORKFLOW
    DELETED --> WORKFLOW
    
    CREATED --> CUSTOM
    UPDATED --> CUSTOM
    
    AUDIT --> AUDIT_LOG
    CHANGE --> CHANGE_LOG
    WORKFLOW --> FLOWABLE
    CUSTOM --> WEBHOOKS
    CUSTOM --> SLACK
    CUSTOM --> TEAMS
```

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java:31-88](), [openmetadata-service/src/main/java/org/openmetadata/service/resources/events/subscription/EventSubscriptionResource.java:154-160]()

---

## EventPubSub: The Core Publishing System

The `EventPubSub` class provides a centralized publish-subscribe system for all entity lifecycle events. It is initialized as a singleton during application startup and manages event distribution to registered handlers.

### EventPubSub Initialization

The EventPubSub system is initialized in the OpenMetadataApplication during the `run()` method execution. The `EventSubscriptionResource` handles the initialization of the scheduler and registry:

```mermaid
graph LR
    START["OpenMetadataApplication.run()"]
    INIT_RES["EventSubscriptionResource.initialize()"]
    INIT_SCHED["EventSubscriptionScheduler.initialize()"]
    INIT_REG["EventsSubscriptionRegistry.initialize()"]
    
    START --> INIT_RES
    INIT_RES --> INIT_SCHED
    INIT_RES --> INIT_REG
```

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/resources/events/subscription/EventSubscriptionResource.java:154-160](), [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java:31-35]()

---

## Event Types and Lifecycle Events

OpenMetadata defines several event types in the `EventType` enumeration, each representing a specific state change in an entity's lifecycle.

### Event Type Definitions

| Event Type | Description |
|-----------|-------------|
| `ENTITY_CREATED` | Published after successful entity creation. |
| `ENTITY_UPDATED` | Major version change (e.g., 1.0 to 2.0). |
| `ENTITY_FIELDS_CHANGED` | Minor version change (e.g., 1.0 to 1.1). |
| `ENTITY_SOFT_DELETED` | Entity marked as deleted but remains in DB. |
| `ENTITY_DELETED` | Hard delete; entity physically removed. |
| `ENTITY_RESTORED` | Soft-deleted entity restored to active state. |
| `ENTITY_NO_CHANGE` | Operation resulted in no metadata changes. |

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java:77-79](), [openmetadata-service/src/main/java/org/openmetadata/service/formatter/util/FormatterUtil.java:1-100]()

---

## ChangeEvent Structure and Tracking

Every event published through EventPubSub contains a `ChangeEvent` object that captures comprehensive metadata about the change.

### ChangeEvent Processing

The `ChangeEventHandler` processes response contexts to generate `ChangeEvent` objects. It filters out internal workflows and queries to prevent event loops.

```mermaid
graph TD
    RESPONSE["ContainerResponseContext"]
    EXTRACT["FormatterUtil.getChangeEventFromResponseContext"]
    FILTER_INTERNAL{"Internal Type?"}
    NO_CHANGE{"ENTITY_NO_CHANGE?"}
    MASK["JsonUtils.pojoToMaskedJson"]
    DB_INSERT["changeEventDAO.insert"]

    RESPONSE --> EXTRACT
    EXTRACT --> FILTER_INTERNAL
    FILTER_INTERNAL -->|Yes: QUERY/WORKFLOW| DROP[Drop Event]
    FILTER_INTERNAL -->|No| NO_CHANGE
    NO_CHANGE -->|Yes| DROP
    NO_CHANGE -->|No| MASK
    MASK --> DB_INSERT
```

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java:52-80](), [openmetadata-service/src/main/java/org/openmetadata/service/formatter/util/FormatterUtil.java:1-100]()

---

## Event Handlers

Event handlers are registered with EventPubSub to process events asynchronously.

### ChangeEventHandler
The `ChangeEventHandler` captures changes from REST API responses and persists them to the database. It also triggers websocket notifications for real-time UI updates.

- **WebSocket Integration**: Calls `websocketNotificationHandler.processNotifications(responseContext)` [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java:47-47]().
- **Persistence**: Inserts the serialized `ChangeEvent` into the `change_event` table via `changeEventDAO` [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java:78-78]().

### WorkflowEventConsumer
A specialized consumer that bridges the event system with the governance workflow engine. It identifies if an event matches a running workflow instance or should trigger a new one.

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java:31-88](), [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumer.java:1-50]()

---

## Alerting and Observability

OpenMetadata uses a rule-based evaluation system to filter events for notifications and observability alerts.

### AlertsRuleEvaluator
The `AlertsRuleEvaluator` uses SpEL (Spring Expression Language) to determine if a `ChangeEvent` matches specific criteria.

| Function | Logic |
|----------|-------|
| `matchAnySource` | Checks if the entity type matches a provided list [openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertUtil.java:138-163](). |
| `shouldTriggerAlertForThread` | Evaluates if a change event on a thread (announcement, task, conversation) should trigger an alert [openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertUtil.java:168-179](). |

### Subscription Utilities
`SubscriptionUtil` provides helper methods to resolve recipients for alerts, such as admins, owners, or followers of an entity.

- **Admin Data**: `getAdminsData` retrieves email or webhook endpoints for all administrative users [openmetadata-service/src/main/java/org/openmetadata/service/util/SubscriptionUtil.java:83-102]().
- **Owner/Follower Resolution**: `getOwnerOrFollowers` finds related users/teams via the relationship DAO [openmetadata-service/src/main/java/org/openmetadata/service/util/SubscriptionUtil.java:136-169]().

---

## Workflow Engine Integration

OpenMetadata integrates the Flowable BPMN engine to provide automated workflows for governance tasks.

### Automated Task Implementation
Workflows can execute automated tasks such as running ingestion pipelines or applications.

- **RunAppImpl**: Executes internal or external applications (e.g., `CollateAIApplication`, `DataInsightsApplication`) as part of a workflow [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppImpl.java:47-93]().
- **CreateIngestionPipelineImpl**: Programmatically creates ingestion pipelines (Metadata, Usage, Lineage, Profiler) based on service type using `SUPPORT_FEATURE_MAP` and `SERVICE_TO_PIPELINE_MAP` [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/createAndRunIngestionPipeline/CreateIngestionPipelineImpl.java:55-116]().

### Flowable Database Schema
OpenMetadata manages Flowable's internal state using standard `ACT_` tables (e.g., `ACT_RU_EXECUTION`, `ACT_RE_PROCDEF`) which are initialized via native migrations.

**Sources**: [bootstrap/sql/migrations/native/1.6.0/postgres/schemaChanges.sql:48-180](), [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/runApp/RunAppImpl.java:73-86]()

---

## Event Message Formatting

To support various notification destinations (Slack, MS Teams, Email), OpenMetadata uses a `MessageDecorator` pattern to transform `ChangeEvent` data.

### MessageDecorator Interface
The `MessageDecorator` defines how to format messages and build entity-specific URLs [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MessageDecorator.java:58-112]().

| Method | Purpose |
|--------|---------|
| `buildEntityUrl` | Generates a frontend URL for the changed entity based on its type (e.g., `TEST_CASE`, `GLOSSARY_TERM`, `TAG`) [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MessageDecorator.java:114-155](). |
| `buildThreadUrl` | Generates a URL pointing to a specific activity feed thread, handling different thread types [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MessageDecorator.java:157-192](). |

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/formatter/decorators/MessageDecorator.java:58-205]()

---

## Performance and Reliability

### Event Consumers and Offsets
The `AbstractEventConsumer` manages event offsets to ensure "at-least-once" delivery. It tracks the `currentOffset` in the database to resume processing after service restarts [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/AbstractEventConsumer.java:110-114]().

### Dead Letter Queues (DLQ)
Failed events are captured and stored as `FailedEvent` records, including retries left and failure reasons, allowing for diagnostic review [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/AbstractEventConsumer.java:141-175](). The system differentiates between failures towards the subscriber or the publisher [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/AbstractEventConsumer.java:135-138]().

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/changeEvent/AbstractEventConsumer.java:57-175](), [bootstrap/sql/migrations/native/1.6.0/mysql/postDataMigrationSQLScript.sql:56-57]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AlertsRuleEvaluatorResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AlertsRuleEvaluatorResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertsRuleEvaluator.java](openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertsRuleEvaluator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v155/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v155/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v155/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v155/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v155/MigrationUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v155/MigrationUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/system/ConfigResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/system/ConfigResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/teams/UserResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/teams/UserResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/AuthenticationCodeFlowHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/security/AuthenticationCodeFlowHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/AuthenticationException.java](openmetadata-service/src/main/java/org/openmetadata/service/security/AuthenticationException.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/DelegatingContainerRequestFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/security/DelegatingContainerRequestFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/SecurityUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/security/SecurityUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/AuthenticatorHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/security/auth/AuthenticatorHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/BasicAuthenticator.java](openmetadata-service/src/main/java/org/openmetadata/service/security/auth/BasicAuthenticator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthServletHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthServletHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java](openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/NoopAuthenticator.java](openmetadata-service/src/main/java/org/openmetadata/service/security/auth/NoopAuthenticator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/jwt/JWTTokenGenerator.java](openmetadata-service/src/main/java/org/openmetadata/service/security/jwt/JWTTokenGenerator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/policyevaluator/ExpressionValidator.java](openmetadata-service/src/main/java/org/openmetadata/service/security/policyevaluator/ExpressionValidator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/saml/SamlAssertionConsumerServlet.java](openmetadata-service/src/main/java/org/openmetadata/service/security/saml/SamlAssertionConsumerServlet.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/saml/SamlTokenRefreshServlet.java](openmetadata-service/src/main/java/org/openmetadata/service/security/saml/SamlTokenRefreshServlet.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/DataInsightFormulaEvaluator.java](openmetadata-service/src/main/java/org/openmetadata/service/util/DataInsightFormulaEvaluator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/TokenUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/TokenUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/UserUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/UserUtil.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/security/JWTTokenGeneratorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/security/JWTTokenGeneratorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/security/SecurityUtilTest.java](openmetadata-service/src/test/java/org/openmetadata/service/security/SecurityUtilTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/security/policyevaluator/ExpressionValidatorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/security/policyevaluator/ExpressionValidatorTest.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/authenticationConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/authenticationConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/authorizerConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/authorizerConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/security/client/oidcClientConfig.json](openmetadata-spec/src/main/resources/json/schema/security/client/oidcClientConfig.json)
- [openmetadata-ui/src/main/resources/ui/playwright/constant/alert.interface.ts](openmetadata-ui/src/main/resources/ui/playwright/constant/alert.interface.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/NotificationAlerts.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/NotificationAlerts.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/ObservabilityAlerts.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/ObservabilityAlerts.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/alert.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/alert.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/notificationAlert.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/notificationAlert.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/observabilityAlert.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/observabilityAlert.ts)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/auth0SSOClientConfig.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/auth0SSOClientConfig.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/awsCognitoSSOClientConfig.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/awsCognitoSSOClientConfig.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/azureSSOClientConfig.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/azureSSOClientConfig.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/googleSSOClientConfig.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/googleSSOClientConfig.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/oktaSSOClientConfig.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/oktaSSOClientConfig.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/samlSSOClientConfig.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/SSO/samlSSOClientConfig.md)
- [openmetadata-ui/src/main/resources/ui/src/components/AppRouter/AppRouter.tsx](openmetadata-ui/src/main/resources/ui/src/components/AppRouter/AppRouter.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/AppRouter/AuthenticatedAppRouter.tsx](openmetadata-ui/src/main/resources/ui/src/components/AppRouter/AuthenticatedAppRouter.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/AppRouter/UnAuthenticatedAppRouter.tsx](openmetadata-ui/src/main/resources/ui/src/components/AppRouter/UnAuthenticatedAppRouter.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/Auth0Authenticator.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/Auth0Authenticator.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/BasicAuthAuthenticator.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/BasicAuthAuthenticator.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/GenericAuthenticator.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/GenericAuthenticator.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/MsalAuthenticator.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/MsalAuthenticator.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/MsalAuthenticator.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/MsalAuthenticator.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/OidcAuthenticator.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/OidcAuthenticator.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/OktaAuthenticator.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/OktaAuthenticator.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/OktaAuthenticator.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppAuthenticators/OktaAuthenticator.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppCallbacks/Auth0Callback/Auth0Callback.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppCallbacks/Auth0Callback/Auth0Callback.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AppCallbacks/Auth0Callback/Auth0Callback.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AppCallbacks/Auth0Callback/Auth0Callback.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/BasicAuthProvider.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/BasicAuthProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/OktaAuthProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/OktaAuthProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/OktaAuthProvider.tsx](openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/OktaAuthProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/GlobalSearchBar/GlobalSearchBar.tsx](openmetadata-ui/src/main/resources/ui/src/components/GlobalSearchBar/GlobalSearchBar.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/WebAnalytics/WebAnalyticsProvider.tsx](openmetadata-ui/src/main/resources/ui/src/components/WebAnalytics/WebAnalyticsProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/constants/Auth.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Auth.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/SSO.constant.ts](openmetadata-ui/src/main/resources/ui/src/constants/SSO.constant.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/authenticationConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/authenticationConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/authorizerConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/authorizerConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/securityConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/securityConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/security/client/oidcClientConfig.ts](openmetadata-ui/src/main/resources/ui/src/generated/security/client/oidcClientConfig.ts)
- [openmetadata-ui/src/main/resources/ui/src/hooks/useApplicationStore.ts](openmetadata-ui/src/main/resources/ui/src/hooks/useApplicationStore.ts)
- [openmetadata-ui/src/main/resources/ui/src/interface/store.interface.ts](openmetadata-ui/src/main/resources/ui/src/interface/store.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/ForgotPassword/ForgotPassword.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/ForgotPassword/ForgotPassword.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/ForgotPassword/ForgotPassword.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/ForgotPassword/ForgotPassword.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/SamlCallback/index.tsx](openmetadata-ui/src/main/resources/ui/src/pages/SamlCallback/index.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/SignUp/SignUpPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/SignUp/SignUpPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/SignUp/SignUpPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/SignUp/SignUpPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/rest/LoginAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/LoginAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/rest/settingConfigAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/settingConfigAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/Alerts/AlertsUtil.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Alerts/AlertsUtil.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Alerts/AlertsUtil.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Alerts/AlertsUtil.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Auth/TokenService/TokenServiceUtil.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/Auth/TokenService/TokenServiceUtil.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/Auth/TokenService/TokenServiceUtil.ts](openmetadata-ui/src/main/resources/ui/src/utils/Auth/TokenService/TokenServiceUtil.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/AuthProvider.util.ts](openmetadata-ui/src/main/resources/ui/src/utils/AuthProvider.util.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/AuthProviderUtil.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/AuthProviderUtil.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/OktaCustomStorage.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/OktaCustomStorage.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/OktaCustomStorage.ts](openmetadata-ui/src/main/resources/ui/src/utils/OktaCustomStorage.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/RouterUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/RouterUtils.ts)

</details>



This page documents OpenMetadata's authentication and authorization systems. Authentication verifies user identity through multiple mechanisms (JWT, Basic Auth, OIDC, SAML, LDAP), while authorization controls access to resources through a policy-based system with roles and permissions.

---

## Overview

OpenMetadata implements a comprehensive security model with pluggable authentication providers and a centralized authorization system. The architecture separates identity verification (authentication) from access control (authorization), allowing flexible integration with enterprise identity providers while maintaining consistent permission enforcement.

**Key Components:**
- `AuthenticationConfiguration`: Defines authentication provider and settings [openmetadata-spec/src/main/resources/json/schema/configuration/authenticationConfiguration.json:1-125]().
- `AuthorizerConfiguration`: Configures authorization rules and admin principals [openmetadata-service/src/main/java/org/openmetadata/service/resources/teams/UserResource.java:96]().
- `SecurityConfigurationManager`: Initializes and coordinates security components [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/SecurityConfigurationManager.java:107]().
- `JWTTokenGenerator`: Creates and validates JSON Web Tokens [openmetadata-service/src/main/java/org/openmetadata/service/security/jwt/JWTTokenGenerator.java:62]().
- `UserRepository`: Manages User entities, roles, and authentication mechanisms [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java:111-144]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/SecurityConfigurationManager.java:99-107](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java:129-133]()

---

## Authentication Architecture

OpenMetadata supports multiple authentication mechanisms that all converge to JWT token issuance for session management.

### Authentication Flow Components

```mermaid
graph TB
    subgraph "Authentication_Providers"
        BASIC["BasicAuthenticator<br/>org.openmetadata.service.security.auth.BasicAuthenticator"]
        LDAP["LdapAuthenticator<br/>org.openmetadata.service.security.auth.LdapAuthenticator"]
    end
    
    subgraph "OIDC_Flow"
        OIDC_HANDLER["AuthenticationCodeFlowHandler<br/>org.openmetadata.service.security.AuthenticationCodeFlowHandler"]
        PAC4J["OidcClient<br/>org.pac4j.oidc.client.OidcClient"]
    end
    
    subgraph "Token_Management"
        JWT_GEN["JWTTokenGenerator<br/>org.openmetadata.service.security.jwt.JWTTokenGenerator"]
        TOKEN_REPO["TokenRepository<br/>org.openmetadata.service.jdbi3.TokenRepository"]
    end
    
    subgraph "Request_Filtering"
        JWT_FILTER["JwtFilter<br/>org.openmetadata.service.security.JwtFilter"]
    end
    
    BASIC --> JWT_GEN
    LDAP --> JWT_GEN
    OIDC_HANDLER --> PAC4J
    PAC4J --> JWT_GEN
    
    JWT_GEN --> TOKEN_REPO
    JWT_FILTER --> JWT_GEN
```

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:73-89](), [openmetadata-service/src/main/java/org/openmetadata/service/security/AuthenticationCodeFlowHandler.java:123-150](), [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java:83-111]()

---

## Authentication Providers

### JWT Token System

The JWT token system is the core authentication mechanism. All authentication providers ultimately issue JWT tokens for session management.

**JWTTokenGenerator** ([openmetadata-service/src/main/java/org/openmetadata/service/security/jwt/JWTTokenGenerator.java]()):
- Generates tokens with configurable algorithms (RS256, HS256, ES256) [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:136-149]().
- Signs tokens using RSA key pairs or HMAC secrets.
- Validates token signatures and expiration.
- Extracts principal claims (email, username) [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:74-75]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/security/jwt/JWTTokenGenerator.java:23-26](), [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:74-82]()

### Basic and LDAP Authentication

`BasicAuthenticator` and `LdapAuthenticator` provide local or directory-based identity verification.

| Feature | Basic Authentication | LDAP Authentication |
| :--- | :--- | :--- |
| **Class** | `BasicAuthenticator` | `LdapAuthenticator` |
| **Verification** | BCrypt hashed passwords in DB | Bind request to LDAP server |
| **User Source** | `UserRepository` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java:88]() | LDAP Directory [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java:98-100]() |
| **Self-Signup** | Configurable | Configurable [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java:110]() |

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java:83-111](), [openmetadata-service/src/main/java/org/openmetadata/service/util/UserUtil.java:159-165]()

### OIDC and SAML (Frontend Integration)

The frontend `AuthProvider` manages the integration with SSO providers like Google, Okta, and Azure.

- **AuthProvider.tsx**: Coordinates login/logout handlers and Axios interceptors for token injection [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.tsx:124-131]().
- **AuthProvider.util.ts**: Prepares configurations for `oidc-client` and `msal-browser` [openmetadata-ui/src/main/resources/ui/src/utils/AuthProvider.util.ts:63-77]().
- **AuthenticationCodeFlowHandler**: Backend handler for the OAuth2 Authorization Code Flow with PKCE, specifically used by the MCP server and external integrations [openmetadata-service/src/main/java/org/openmetadata/service/security/AuthenticationCodeFlowHandler.java:123-150]().

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.tsx:177-201](), [openmetadata-ui/src/main/resources/ui/src/utils/AuthProvider.util.ts:79-218]()

---

## Authorization System

OpenMetadata uses a Policy-Based Access Control (PBAC) system where `Roles` contain `Policies`, and `Policies` contain `Rules`.

### Code-to-Entity Space Mapping

```mermaid
classDiagram
    class User {
        +UUID id
        +String name
        +List~EntityReference~ roles
        +List~EntityReference~ teams
        +AuthenticationMechanism authMechanism
    }
    class Team {
        +TeamType teamType
        +List~EntityReference~ defaultRoles
        +List~EntityReference~ policies
    }
    class Role {
        +List~EntityReference~ policies
    }
    class Policy {
        +List~Rule~ rules
    }
    class Rule {
        +String name
        +String effect
        +List~String~ resources
        +List~String~ operations
        +String condition
    }

    User --> Role : has roles
    User --> Team : belongs to
    Team --> Role : has default roles
    Role --> Policy : includes
    Policy --> Rule : contains
```

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java:127-133](), [openmetadata-service/src/main/java/org/openmetadata/service/util/UserUtil.java:43-46]()

### Policy Evaluation

Authorization decisions are made by evaluating rules against a context.

1. **SubjectContext**: Represents the user, their roles, and inherited roles from teams [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java:102]().
2. **AlertsRuleEvaluator**: An example of specialized evaluation used for event subscriptions, matching sources, owners, and FQNs [openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertsRuleEvaluator.java:49-177]().
3. **Condition Evaluation**: Rules can have SpEL-based conditions such as `matchAnySource` or `matchAnyOwnerName` [openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertsRuleEvaluator.java:56-109]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/events/subscription/AlertsRuleEvaluator.java:82-124](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java:135-144]()

---

## Session and Token Management

### JwtFilter

The `JwtFilter` is a `ContainerRequestFilter` that intercepts API requests to validate the `Authorization` header [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:73]().

- **Excluded Endpoints**: Health checks, configuration, and login/signup endpoints bypass authentication [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:91-107]().
- **Claim Mapping**: Maps JWT claims to OpenMetadata identities using `jwtPrincipalClaimsMapping` [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:119-123]().
- **Domain Enforcement**: Validates that the principal belongs to allowed domains if `enforcePrincipalDomain` is enabled [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:21-22]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:113-137](), [openmetadata-service/src/main/java/org/openmetadata/service/security/JwtFilter.java:154-160]()

### Token Repository

The `TokenRepository` manages the lifecycle of various token types:
- **Personal Access Tokens**: Created by users for programmatic access [openmetadata-service/src/main/java/org/openmetadata/service/resources/teams/UserResource.java:108]().
- **Refresh Tokens**: Used to obtain new JWTs without re-authentication [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java:56]().
- **Bot Tokens**: Managed specifically for service-to-service communication [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/UserRepository.java:98]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/resources/teams/UserResource.java:100-114](), [openmetadata-service/src/main/java/org/openmetadata/service/security/auth/LdapAuthenticator.java:106]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-for-docker-build-and-push/action.yml](.github/actions/prepare-for-docker-build-and-push/action.yml)
- [.github/workflows/airflow-apis-tests.yml](.github/workflows/airflow-apis-tests.yml)
- [.github/workflows/docker-openmetadata-db.yml](.github/workflows/docker-openmetadata-db.yml)
- [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](.github/workflows/docker-openmetadata-ingestion-base-slim.yml)
- [.github/workflows/docker-openmetadata-ingestion-base.yml](.github/workflows/docker-openmetadata-ingestion-base.yml)
- [.github/workflows/docker-openmetadata-ingestion.yml](.github/workflows/docker-openmetadata-ingestion.yml)
- [.github/workflows/docker-openmetadata-postgres.yml](.github/workflows/docker-openmetadata-postgres.yml)
- [.github/workflows/docker-openmetadata-server.yml](.github/workflows/docker-openmetadata-server.yml)
- [.github/workflows/py-sonarcloud-nightly.yml](.github/workflows/py-sonarcloud-nightly.yml)
- [.github/workflows/python-packages-publish.yml](.github/workflows/python-packages-publish.yml)
- [.github/workflows/ui-checkstyle.yml](.github/workflows/ui-checkstyle.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [conf/openmetadata.yaml](conf/openmetadata.yaml)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/development/docker-compose-gcp.yml](docker/development/docker-compose-gcp.yml)
- [docker/development/docker-compose-postgres.yml](docker/development/docker-compose-postgres.yml)
- [docker/development/docker-compose.yml](docker/development/docker-compose.yml)
- [docker/docker-compose-ingestion/docker-compose-ingestion.yml](docker/docker-compose-ingestion/docker-compose-ingestion.yml)
- [docker/docker-compose-ingestion/env-mysql](docker/docker-compose-ingestion/env-mysql)
- [docker/docker-compose-ingestion/env-postgres](docker/docker-compose-ingestion/env-postgres)
- [docker/docker-compose-openmetadata/docker-compose-openmetadata.yml](docker/docker-compose-openmetadata/docker-compose-openmetadata.yml)
- [docker/docker-compose-openmetadata/env-mysql](docker/docker-compose-openmetadata/env-mysql)
- [docker/docker-compose-openmetadata/env-postgres](docker/docker-compose-openmetadata/env-postgres)
- [docker/docker-compose-quickstart/Dockerfile](docker/docker-compose-quickstart/Dockerfile)
- [docker/docker-compose-quickstart/docker-compose-postgres.yml](docker/docker-compose-quickstart/docker-compose-postgres.yml)
- [docker/docker-compose-quickstart/docker-compose.yml](docker/docker-compose-quickstart/docker-compose.yml)
- [docker/openmetadata-start.sh](docker/openmetadata-start.sh)
- [docker/run_local_docker.sh](docker/run_local_docker.sh)
- [docker/validate_compose.py](docker/validate_compose.py)
- [ingestion/README.md](ingestion/README.md)
- [ingestion/ingestion_dependency.sh](ingestion/ingestion_dependency.sh)
- [ingestion/sonar-project.properties](ingestion/sonar-project.properties)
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
- [openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts](openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts)
- [scripts/check_prerequisites.sh](scripts/check_prerequisites.sh)
- [scripts/update_version.py](scripts/update_version.py)

</details>



This page documents the configuration and deployment mechanisms for the OpenMetadata server, focusing on the `OpenMetadataApplicationConfig`, the `openmetadata.yaml` configuration file, and Docker-based deployment strategies.

## Application Architecture and Lifecycle

The OpenMetadata server is built on the Dropwizard framework and follows a structured initialization pattern. The main application class `OpenMetadataApplication` extends Dropwizard's `Application` class and orchestrates the startup of all system components, including JDBI setup, search repository initialization, and authentication configuration.

### Application Startup Flow

```mermaid
flowchart TD
    Main["OpenMetadataApplication.main()"] --> App["OpenMetadataApplication"]
    App --> Initialize["initialize(Bootstrap)"]
    Initialize --> Config["Load Configuration"]
    Config --> Bundles["Add Bundles (Assets, Swagger, JDBI)"]
    Bundles --> Run["run(OpenMetadataApplicationConfig, Environment)"]
    
    Run --> JDBI_Setup["JdbiUtils.createAndSetupJDBI()"]
    JDBI_Setup --> Search["SearchRepository Initialization"]
    Search --> Repos["EntityRepository.initialize()"]
    Repos --> Auth["Authentication/Authorizer Setup"]
    Auth --> Resources["CollectionRegistry.registerResources()"]
    Resources --> WebSocket["JettyWebSocketServletContainerInitializer"]
    WebSocket --> Migration["MigrationWorkflow.run()"]
    Migration --> Ready["Server Ready"]
    
    Config --> YamlFile["openmetadata.yaml"]
    Config --> EnvVars["EnvironmentVariableSubstitutor"]
```

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:188-340](), [openmetadata-service/src/main/java/org/openmetadata/service/util/jdbi/JdbiUtils.java:55-70]()

### Configuration Class Structure

The `OpenMetadataApplicationConfig` class (extending `io.dropwizard.core.Configuration`) serves as the central configuration holder, mapping YAML configuration sections to typed Java objects.

```mermaid
classDiagram
    class OpenMetadataApplicationConfig {
        +HikariCPDataSourceFactory dataSourceFactory
        +AuthorizerConfiguration authorizerConfiguration
        +AuthenticationConfiguration authenticationConfiguration
        +ElasticSearchConfiguration elasticSearchConfiguration
        +PipelineServiceClientConfiguration pipelineServiceClientConfiguration
        +JWTTokenConfiguration jwtTokenConfiguration
        +FernetConfiguration fernetConfiguration
        +SecretsManagerConfiguration secretsManagerConfiguration
        +EventMonitorConfiguration eventMonitorConfiguration
        +OMWebConfiguration webConfiguration
        +LimitsConfiguration limitsConfiguration
        +String clusterName
        +AdminOpsConfiguration adminOpsConfiguration
    }
    
    class AuthenticationConfiguration {
        +ClientType clientType
        +AuthProvider provider
        +List~String~ publicKeyUrls
        +OidcClientConfig oidcConfiguration
        +SamlConfig samlConfiguration
        +LdapConfig ldapConfiguration
    }
```

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java:55-186](), [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:188-210]()

## Configuration File Structure

The `openmetadata.yaml` file defines the operational parameters of the service. It utilizes environment variable substitution (e.g., `${SERVER_PORT:-8585}`) to allow dynamic overrides during deployment.

### Core Server Settings

The server configuration leverages Jetty 12 features, including URI compliance settings and thread pool management.

| Key | Default | Description |
|:---|:---|:---|
| `server.applicationConnectors.port` | `8585` | Main API port. [conf/openmetadata.yaml:30]() |
| `server.adminConnectors.port` | `8586` | Admin/Health check port. [conf/openmetadata.yaml:63]() |
| `server.enableVirtualThreads` | `false` | Enables Java 21+ Virtual Threads. [conf/openmetadata.yaml:81]() |
| `server.uriCompliance` | `UNSAFE` | Allows special characters in entity names. [conf/openmetadata.yaml:34]() |
| `qos.enabled` | `true` | Quality of Service request admission control. [conf/openmetadata.yaml:160]() |

### Database and Connection Pool

OpenMetadata supports MySQL and PostgreSQL via the `HikariCPDataSourceFactory`.

| Setting | Env Var | Default |
|:---|:---|:---|
| `driverClass` | `DB_DRIVER_CLASS` | `com.mysql.cj.jdbc.Driver` [conf/openmetadata.yaml:311]() |
| `url` | `DB_JDBC_URL` | `jdbc:mysql://localhost:3306/openmetadata_db` [conf/openmetadata.yaml:312]() |
| `maxSize` | `DB_MAX_POOL_SIZE` | `50` [conf/openmetadata.yaml:328]() |

Sources: [conf/openmetadata.yaml:310-340](), [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java:63-66]()

## Authentication and Authorization

OpenMetadata provides a pluggable authentication system supporting OIDC, SAML, LDAP, and Basic Auth.

### Provider Configuration

The `authenticationConfiguration` block determines the security provider used by the server.

```mermaid
flowchart TD
    Yaml["openmetadata.yaml"] --> AuthConfig["AuthenticationConfiguration"]
    AuthConfig --> Provider{AuthProvider}
    
    Provider -->|google/azure/okta/custom-oidc| OIDC["OidcClientConfig"]
    Provider -->|saml| SAML["SamlSSOClientConfig"]
    Provider -->|ldap| LDAP["LdapConfiguration"]
    Provider -->|basic| Basic["Basic Auth"]

    OIDC --> AuthServlet["AuthLoginServlet"]
    SAML --> SamlFilter["SamlAssertionFilter"]
```

Sources: [conf/openmetadata.yaml:194-290](), [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java:71-75](), [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:33-34]()

## Docker Deployment and Orchestration

OpenMetadata is typically deployed using Docker Compose for development and production-ready containers.

### Docker Compose Profiles

The project provides multiple compose files for different environments:

*   **MySQL + Elasticsearch:** `docker/development/docker-compose.yml` [docker/development/docker-compose.yml:1-42]()
*   **PostgreSQL + OpenSearch:** `docker/development/docker-compose-postgres.yml` [docker/development/docker-compose-postgres.yml:1-43]()
*   **Quickstart:** `docker/docker-compose-quickstart/docker-compose.yml` [docker/docker-compose-quickstart/docker-compose.yml:1-58]()

### The Migration Container

A critical component of the deployment is the `execute-migrate-all` service. It runs the `openmetadata-ops.sh` script to ensure the database schema and search indexes are up to date before the server starts.

```yaml
execute-migrate-all:
  container_name: execute_migrate_all
  image: docker.getcollate.io/openmetadata/server:1.12.0-SNAPSHOT
  command: "./bootstrap/openmetadata-ops.sh migrate"
  environment:
    - OPENMETADATA_CLUSTER_NAME=${OPENMETADATA_CLUSTER_NAME:-openmetadata}
```

Sources: [docker/development/docker-compose.yml:67-75](), [docker/docker-compose-quickstart/docker-compose.yml:60-65]()

## Environment-Specific Configurations

The application supports fine-grained control via environment variables, mapped in `openmetadata.yaml`.

### Security and Web Headers

The `OMWebConfiguration` class handles security headers to protect the UI and API.

| Feature | Key | Description |
|:---|:---|:---|
| HSTS | `hsts.enabled` | Strict Transport Security. [conf/openmetadata.yaml:416]() |
| CSP | `csp.enabled` | Content Security Policy. [conf/openmetadata.yaml:436]() |
| CORS | `cors.enabled` | Cross-Origin Resource Sharing. [conf/openmetadata.yaml:445]() |

### Logging

OpenMetadata uses Logback with custom layouts (`om-access-layout` and `om-event-layout`) to support both standard text and structured JSON logging.

| Setting | Env Var | Default |
|:---|:---|:---|
| `level` | `LOG_LEVEL` | `INFO` [conf/openmetadata.yaml:738]() |
| `format` | `LOG_FORMAT` | `text` [conf/openmetadata.yaml:742]() |

Sources: [conf/openmetadata.yaml:86-94](), [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java:137-146]()

---

# Page: Application Framework and Native Apps

# Application Framework and Native Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-service/src/main/java/org/openmetadata/service/apps/AbstractNativeApplication.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/AbstractNativeApplication.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationContext.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationContext.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/NativeApplication.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/NativeApplication.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/DataInsightsApp.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/DataInsightsApp.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/DataInsightsSearchConfiguration.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/DataInsightsSearchConfiguration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/DataInsightsSearchInterface.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/DataInsightsSearchInterface.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/EntityIndexMap.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/EntityIndexMap.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/IndexMappingTemplate.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/IndexMappingTemplate.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/elasticsearch/ElasticSearchDataInsightsClient.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/elasticsearch/ElasticSearchDataInsightsClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/opensearch/OpenSearchDataInsightsClient.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/search/opensearch/OpenSearchDataInsightsClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/utils/TimestampUtils.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/utils/TimestampUtils.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/WorkflowStats.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/WorkflowStats.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/CostAnalysisWorkflow.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/CostAnalysisWorkflow.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/AggregatedCostAnalysisReportDataAggregator.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/AggregatedCostAnalysisReportDataAggregator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/AggregatedCostAnalysisReportDataProcessor.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/AggregatedCostAnalysisReportDataProcessor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/DatabaseServiceTablesProcessor.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/DatabaseServiceTablesProcessor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/RawCostAnalysisReportDataProcessor.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/costAnalysis/processors/RawCostAnalysisReportDataProcessor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/dataAssets/DataAssetsWorkflow.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/dataAssets/DataAssetsWorkflow.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/dataAssets/processors/DataInsightsEntityEnricherProcessor.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/dataAssets/processors/DataInsightsEntityEnricherProcessor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/dataQuality/DataQualityWorkflow.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/dataQuality/DataQualityWorkflow.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/WebAnalyticsWorkflow.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/WebAnalyticsWorkflow.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/processors/WebAnalyticsEntityViewProcessor.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/processors/WebAnalyticsEntityViewProcessor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/processors/WebAnalyticsUserActivityProcessor.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/processors/WebAnalyticsUserActivityProcessor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/sources/PaginatedWebAnalyticEventDataSource.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/webAnalytics/sources/PaginatedWebAnalyticEventDataSource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/OmAppJobListener.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/OmAppJobListener.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/CheckChangeDescriptionTaskImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/CheckChangeDescriptionTaskImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/RollbackEntityImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/RollbackEntityImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/SetEntityCertificationImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/SetEntityCertificationImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/SetGlossaryTermStatusImpl.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/impl/SetGlossaryTermStatusImpl.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/sink/SinkTaskDelegate.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/elements/nodes/automatedTask/sink/SinkTaskDelegate.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/AppRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/AppRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataInsightSystemChartRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataInsightSystemChartRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v150/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v150/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v150/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v150/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v150/MigrationUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v150/MigrationUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppMarketPlaceMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppMarketPlaceMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppMarketPlaceResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppMarketPlaceResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/datainsight/system/DataInsightSystemChartResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/datainsight/system/DataInsightSystemChartResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/DefaultRecreateHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/search/DefaultRecreateHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/RecreateIndexHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/search/RecreateIndexHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchIndexSink.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchIndexSink.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/dataInsightAggregators/ElasticSearchDynamicChartAggregatorInterface.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/dataInsightAggregators/ElasticSearchDynamicChartAggregatorInterface.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/dataInsightAggregators/ElasticSearchLineChartAggregator.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/dataInsightAggregators/ElasticSearchLineChartAggregator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/dataInsightAggregators/ElasticSearchSummaryCardAggregator.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/dataInsightAggregators/ElasticSearchSummaryCardAggregator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchIndexSink.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchIndexSink.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/dataInsightAggregator/OpenSearchDynamicChartAggregatorInterface.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/dataInsightAggregator/OpenSearchDynamicChartAggregatorInterface.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/dataInsightAggregator/OpenSearchLineChartAggregator.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/dataInsightAggregator/OpenSearchLineChartAggregator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/dataInsightAggregator/OpenSearchSummaryCardAggregator.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/dataInsightAggregator/OpenSearchSummaryCardAggregator.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/mask/PIIMasker.java](openmetadata-service/src/main/java/org/openmetadata/service/security/mask/PIIMasker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/socket/messages/ChartDataStreamMessage.java](openmetadata-service/src/main/java/org/openmetadata/service/socket/messages/ChartDataStreamMessage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/AppMarketPlaceUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/AppMarketPlaceUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataOperations.java](openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataOperations.java)
- [openmetadata-service/src/main/resources/META-INF/services/org.openmetadata.service.search.SearchRepositoryProvider](openmetadata-service/src/main/resources/META-INF/services/org.openmetadata.service.search.SearchRepositoryProvider)
- [openmetadata-service/src/main/resources/dataInsights/config.json](openmetadata-service/src/main/resources/dataInsights/config.json)
- [openmetadata-service/src/main/resources/dataInsights/elasticsearch/indexTemplate.json](openmetadata-service/src/main/resources/dataInsights/elasticsearch/indexTemplate.json)
- [openmetadata-service/src/main/resources/json/data/app/DataInsightsApplication.json](openmetadata-service/src/main/resources/json/data/app/DataInsightsApplication.json)
- [openmetadata-service/src/main/resources/json/data/app/SearchIndexingApplication.json](openmetadata-service/src/main/resources/json/data/app/SearchIndexingApplication.json)
- [openmetadata-service/src/main/resources/json/data/appMarketPlaceDefinition/DataInsightsApplication.json](openmetadata-service/src/main/resources/json/data/appMarketPlaceDefinition/DataInsightsApplication.json)
- [openmetadata-service/src/main/resources/json/data/appMarketPlaceDefinition/DataInsightsReportApplication.json](openmetadata-service/src/main/resources/json/data/appMarketPlaceDefinition/DataInsightsReportApplication.json)
- [openmetadata-service/src/main/resources/json/data/appMarketPlaceDefinition/SearchIndexingApplication.json](openmetadata-service/src/main/resources/json/data/appMarketPlaceDefinition/SearchIndexingApplication.json)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/insights/workflows/dataAssets/processors/DataInsightsEntityEnricherProcessorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/insights/workflows/dataAssets/processors/DataInsightsEntityEnricherProcessorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/ElasticSearchBulkSinkSimpleTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/ElasticSearchBulkSinkSimpleTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/OpenSearchBulkSinkSimpleTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/OpenSearchBulkSinkSimpleTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexAppTest.java](openmetadata-service/src/test/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexAppTest.java)
- [openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/lineChart.json](openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/lineChart.json)
- [openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/summaryCard.json](openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/summaryCard.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/app.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/app.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/appRunRecord.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/appRunRecord.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/internal/dataInsightsAppConfig.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/internal/dataInsightsAppConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/internal/searchIndexingAppConfig.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/internal/searchIndexingAppConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/createAppRequest.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/createAppRequest.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/marketplace/appMarketPlaceDefinition.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/marketplace/appMarketPlaceDefinition.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/marketplace/createAppMarketPlaceDefinitionReq.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/marketplace/createAppMarketPlaceDefinitionReq.json)
- [openmetadata-spec/src/main/resources/json/schema/system/eventPublisherJob.json](openmetadata-spec/src/main/resources/json/schema/system/eventPublisherJob.json)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Applications/SearchIndexingApplication.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Applications/SearchIndexingApplication.md)
- [openmetadata-ui/src/main/resources/ui/src/components/ServiceInsights/AgentsStatusWidget/AgentsStatusWidget.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/ServiceInsights/AgentsStatusWidget/AgentsStatusWidget.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/ServiceInsights/AgentsStatusWidget/AgentsStatusWidget.tsx](openmetadata-ui/src/main/resources/ui/src/components/ServiceInsights/AgentsStatusWidget/AgentsStatusWidget.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ServiceInsights/AgentsStatusWidget/agents-status-widget.less](openmetadata-ui/src/main/resources/ui/src/components/ServiceInsights/AgentsStatusWidget/agents-status-widget.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Applications/AppLogsViewer/AppLogsViewer.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Applications/AppLogsViewer/AppLogsViewer.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Applications/AppLogsViewer/AppLogsViewer.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Applications/AppLogsViewer/AppLogsViewer.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/appRunRecord.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/appRunRecord.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/configuration/internal/searchIndexingAppConfig.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/configuration/internal/searchIndexingAppConfig.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/system/eventPublisherJob.ts](openmetadata-ui/src/main/resources/ui/src/generated/system/eventPublisherJob.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/ApplicationSchemas/DataInsightsApplication.json](openmetadata-ui/src/main/resources/ui/src/utils/ApplicationSchemas/DataInsightsApplication.json)
- [openmetadata-ui/src/main/resources/ui/src/utils/ApplicationSchemas/SearchIndexingApplication.json](openmetadata-ui/src/main/resources/ui/src/utils/ApplicationSchemas/SearchIndexingApplication.json)

</details>



The Application Framework in OpenMetadata provides a pluggable architecture for extending the platform's capabilities through **Native Applications**. These applications are managed within the OpenMetadata ecosystem, allowing for lifecycle management, scheduling via Quartz, and seamless integration with the metadata repository and search engine.

## Overview and Architecture

The framework is divided into the **AppMarketPlace**, where application definitions are stored, and the **App** entity, which represents an installed instance of an application. Applications can be **Internal** (running within the OpenMetadata Java process) or **External** (running as separate ingestion pipelines, typically in Airflow).

### Component Interaction

The following diagram illustrates how the `AppScheduler` orchestrates application execution by interacting with the `AppRepository` and the Quartz `Scheduler`.

**Diagram: Application Execution Flow**
```mermaid
sequenceDiagram
    participant R as "AppResource"
    participant S as "AppScheduler"
    participant Q as "Quartz Scheduler"
    participant H as "ApplicationHandler"
    participant A as "NativeApplication"

    R->>S: "initialize(config, dao, search)"
    Note over S: "Configures JobStoreTX & CustomJobFactory"
    R->>H: "installApplication(app)"
    H->>A: "install()"
    A->>S: "scheduleApplication(app)"
    S->>Q: "scheduleJob(JobDetail, Trigger)"
    Q->>A: "execute(JobExecutionContext)"
    A->>A: "run business logic"
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java:90-113](), [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppResource.java:133-154](), [openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationHandler.java:156-170]()

## Native Application Framework

Native Applications implement the `NativeApplication` interface or extend `AbstractNativeApplication`. This base class handles the boilerplate for initialization, installation, and scheduling.

### Key Classes and Interfaces
- **`NativeApplication`**: The core interface defining `init`, `install`, `uninstall`, and `execute` methods.
- **`AbstractNativeApplication`**: Provides default implementations for scheduling internal jobs via Quartz or external jobs via the `PipelineServiceClient` [openmetadata-service/src/main/java/org/openmetadata/service/apps/AbstractNativeApplication.java:50-98]().
- **`ApplicationHandler`**: A singleton utility that manages the instantiation of application classes using reflection and handles configuration decryption [openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationHandler.java:47-92]().
- **`ApplicationContext`**: A registry that maintains a mapping of running application instances to their names, allowing the system to track active application state [openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationContext.java:1-35]().

### AppMarketPlace and Installation
The `AppMarketPlaceDefinition` defines the blueprint for an application, including its configuration schema (JSON Schema) and features. When a user installs an app, the `AppResource` creates an `App` entity and triggers the `ApplicationHandler` to initialize the specific implementation class [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppResource.java:105-125]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/apps/AbstractNativeApplication.java:68-103](), [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppResource.java:113-125](), [openmetadata-service/src/main/java/org/openmetadata/service/apps/ApplicationHandler.java:156-170]()

## AppScheduler (Quartz-based)

OpenMetadata uses **Quartz** for scheduling internal applications. The `AppScheduler` configures a clustered scheduler that uses the main OpenMetadata database as a job store (`JobStoreTX`) [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java:58-75]().

### Scheduling Logic
1. **Cron Conversion**: OpenMetadata supports Unix-style cron expressions, which are mapped to Quartz cron expressions using `CronMapper` [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java:86-88]().
2. **Job Persistence**: Jobs are stored in the `QRTZ_` tables. The `AppScheduler` includes a `resetErrorTriggers` routine that runs every 24 hours to recover triggers stuck in an `ERROR` state [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java:123-141]().
3. **On-Demand Execution**: Users can trigger apps manually via the API, which creates a volatile, immediate Quartz trigger [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java:234-260]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java:54-113]()

## Native App Implementations

### SearchIndexingApplication
This application is responsible for reindexing entities from the database into Elasticsearch or OpenSearch.

- **Implementation**: `SearchIndexApp` [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java:22]().
- **Distributed Indexing**: Supports a distributed mode to scale reindexing across multiple server nodes using a `DistributedSearchIndexCoordinator` [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java:83-95]().
- **Zero-Downtime Reindexing**: Uses `DefaultRecreateHandler` to implement a two-phase reindexing process. It creates a "staged" index with optimized bulk settings (refresh=-1), reindexes the data, and then performs an alias swap to promote the staged index to "live" status [openmetadata-service/src/main/java/org/openmetadata/service/search/DefaultRecreateHandler.java:19-36]().
- **Configuration**: Managed via `SearchIndexingApplication.json`, which defines parameters like `batchSize`, `consumerThreads`, and the list of `entities` to reindex [openmetadata-ui/src/main/resources/ui/src/utils/ApplicationSchemas/SearchIndexingApplication.json:1-135]().

### DataInsightsApp
The `DataInsightsApp` aggregates metadata and usage statistics to generate platform insights.

- **Workflows**: It orchestrates several sub-workflows: `CostAnalysisWorkflow`, `DataAssetsWorkflow`, `DataQualityWorkflow`, and `WebAnalyticsWorkflow` [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/DataInsightsApp.java:61-64]().
- **Data Enrichment**: Uses the `DataInsightsEntityEnricherProcessor` to traverse entity version history and generate daily snapshots for historical reporting [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/workflows/dataAssets/processors/DataInsightsEntityEnricherProcessor.java:38-82]().
- **Storage**: Results are indexed into specific search indices prefixed with `di-data-assets` [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/DataInsightsApp.java:55]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java:57-66](), [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/DataInsightsApp.java:181-215](), [openmetadata-service/src/main/java/org/openmetadata/service/search/DefaultRecreateHandler.java:54-83]()

## OpenMetadataOperations CLI

The `OpenMetadataOperations` class provides a CLI-like interface for administrative tasks that are often required during bootstrapping or maintenance.

### Key Functions
- **System Initialization**: Handles the creation of default bots, roles, and the initial organization structure.
- **Application Management**: Can trigger application installation or uninstallation via code, which is used during system bootstrap [openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataOperations.java:1-134]().
- **Search Management**: Provides tools to update search indexes and manage mapping versions [openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataOperations.java:125-128]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataOperations.java:1-134]()

## Technical Implementation Mapping

The following diagram maps the logical application concepts to the specific Java classes and data structures in the codebase.

**Diagram: Code Entity Space Mapping**
```mermaid
classDiagram
    class AppResource {
        +initialize(OpenMetadataApplicationConfig config)
        +create(UriInfo uriInfo, SecurityContext securityContext, CreateApp createApp)
    }
    class AppRepository {
        +create(App app)
        +updateAppStatus(UUID appId, AppRunRecord runRecord)
    }
    class AppScheduler {
        +scheduleApplication(App app)
        +triggerOnDemandApplication(App app, Map config)
    }
    class CustomJobFactory {
        +newJob(TriggerFiredBundle bundle, Scheduler scheduler)
    }
    class NativeApplication {
        <<interface>>
        +init(App app)
        +execute(JobExecutionContext context)
    }
    class SearchIndexApp {
        +execute(JobExecutionContext ctx)
        -orchestrator: ReindexingOrchestrator
    }
    class DataInsightsApp {
        +execute(JobExecutionContext context)
        -activeDataAssetsWorkflow: DataAssetsWorkflow
    }

    AppResource --> AppRepository : "persists via"
    AppResource --> AppScheduler : "triggers via"
    AppScheduler --> CustomJobFactory : "uses for instantiation"
    CustomJobFactory ..> NativeApplication : "instantiates"
    NativeApplication <|-- SearchIndexApp
    NativeApplication <|-- DataInsightsApp
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/resources/apps/AppResource.java:133-154](), [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java:102](), [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java:22](), [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/insights/DataInsightsApp.java:54]()

---

# Page: Database Migrations

# Database Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/sql/migrations/native/1.13.0/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.13.0/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.13.0/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.13.0/postgres/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.5.0/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.5.0/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.5.0/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.5.0/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.5.0/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.5.0/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.5.0/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.5.0/postgres/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.5.9/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.5.9/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.5.9/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.5.9/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.5.9/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.5.9/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.5.9/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.5.9/postgres/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.6.0/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.6.0/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.6.0/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.6.0/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.6.0/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.6.0/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.6.0/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.6.0/postgres/schemaChanges.sql)
- [bootstrap/sql/schema/mysql.sql](bootstrap/sql/schema/mysql.sql)
- [bootstrap/sql/schema/postgres.sql](bootstrap/sql/schema/postgres.sql)
- [ingestion/src/metadata/ingestion/ometa/mixins/container_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/container_mixin.py)
- [ingestion/src/metadata/sdk/entities/containers.py](ingestion/src/metadata/sdk/entities/containers.py)
- [ingestion/tests/integration/auto_classification/containers/test_container_classification.py](ingestion/tests/integration/auto_classification/containers/test_container_classification.py)
- [ingestion/tests/unit/sdk/test_container_entity.py](ingestion/tests/unit/sdk/test_container_entity.py)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AnnouncementResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AnnouncementResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/BaseEntityIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/BaseEntityIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ContainerResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ContainerResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TaskFormSchemaResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TaskFormSchemaResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TaskResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TaskResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/cache/ContainerCacheCorrectnessIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/cache/ContainerCacheCorrectnessIT.java)
- [openmetadata-sdk/src/main/java/org/openmetadata/sdk/fluent/Containers.java](openmetadata-sdk/src/main/java/org/openmetadata/sdk/fluent/Containers.java)
- [openmetadata-sdk/src/main/java/org/openmetadata/sdk/services/EntityServiceBase.java](openmetadata-sdk/src/main/java/org/openmetadata/sdk/services/EntityServiceBase.java)
- [openmetadata-sdk/src/test/java/org/openmetadata/sdk/fluent/ContainersFluentAPITest.java](openmetadata-sdk/src/test/java/org/openmetadata/sdk/fluent/ContainersFluentAPITest.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/cache/AncestorsCache.java](openmetadata-service/src/main/java/org/openmetadata/service/cache/AncestorsCache.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheKeys.java](openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheKeys.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/cache/ChildrenPageCache.java](openmetadata-service/src/main/java/org/openmetadata/service/cache/ChildrenPageCache.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java](openmetadata-service/src/main/java/org/openmetadata/service/events/ChangeEventHandler.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/exception/CatalogExceptionMessage.java](openmetadata-service/src/main/java/org/openmetadata/service/exception/CatalogExceptionMessage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/factory/ParserFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/factory/ParserFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/AssetsFieldFormatter.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/AssetsFieldFormatter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/DefaultFieldFormatter.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/DefaultFieldFormatter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/OwnerFormatter.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/field/OwnerFormatter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/formatter/util/FormatterUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/formatter/util/FormatterUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumer.java](openmetadata-service/src/main/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumer.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v159/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v159/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v180/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/mysql/v180/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v159/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v159/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v180/Migration.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/postgres/v180/Migration.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v159/MigrationUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v159/MigrationUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v180/MigrationUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/v180/MigrationUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/security/MultiUrlJwkProvider.java](openmetadata-service/src/main/java/org/openmetadata/service/security/MultiUrlJwkProvider.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/FeedUtils.java](openmetadata-service/src/main/java/org/openmetadata/service/util/FeedUtils.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataConnectionBuilder.java](openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataConnectionBuilder.java)
- [openmetadata-service/src/main/resources/json/data/eventsubscription/ActivityFeedEvents.json](openmetadata-service/src/main/resources/json/data/eventsubscription/ActivityFeedEvents.json)
- [openmetadata-service/src/main/resources/json/data/policy/ApplicationBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/ApplicationBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/AutoClassificationBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/AutoClassificationBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/DefaultBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/DefaultBotPolicy.json)
- [openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumerTest.java](openmetadata-service/src/test/java/org/openmetadata/service/governance/workflows/WorkflowEventConsumerTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ContainerRepositoryParentValidationTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ContainerRepositoryParentValidationTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/OpenMetadataConnectionBuilderTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/OpenMetadataConnectionBuilderTest.java)
- [openmetadata-spec/src/main/resources/json/schema/api/feed/createThread.json](openmetadata-spec/src/main/resources/json/schema/api/feed/createThread.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/feed/owner.json](openmetadata-spec/src/main/resources/json/schema/entity/feed/owner.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/feed/thread.json](openmetadata-spec/src/main/resources/json/schema/entity/feed/thread.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/testConnectionDefinition.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/testConnectionDefinition.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryTermDetails.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryTermDetails.spec.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/api/feed/createThread.ts](openmetadata-ui/src/main/resources/ui/src/generated/api/feed/createThread.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/feed/thread.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/feed/thread.ts)

</details>



OpenMetadata utilizes a hybrid migration system designed to handle complex metadata schema evolutions across different database engines (MySQL and PostgreSQL). This system combines traditional SQL-based migrations with a Java-based execution framework, allowing for sophisticated data transformations that cannot be achieved through pure SQL.

## Migration System Overview

The migration architecture is orchestrated by the `MigrationWorkflow` class, which manages the discovery, validation, and execution of migration files. The system is designed to be idempotent, allowing for "force migrations" and reprocessing of previously executed versions if new statements are added.

### Migration Components

| Component | Role |
| :--- | :--- |
| **Flyway** | Legacy support for initial schema setup and migration from older versions [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:124-126](). |
| **Native SQL** | Versioned directories containing `schemaChanges.sql` (DDL) and `postDataMigrationSQLScript.sql` (DML/Cleanup) [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:25-37](). |
| **Java Migrations** | Compiled classes (implementing `MigrationProcess`) that perform complex data transformations using the `CollectionDAO` and `Handle` [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcessImpl.java:27-50](). |
| **MigrationDAO** | JDBI interface for tracking migration history in `SERVER_CHANGE_LOG` and `SERVER_MIGRATION_SQL_LOGS` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/MigrationDAO.java:23-50](). |

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:124-126](), [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:25-37](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/MigrationDAO.java:23-50]()

---

## Migration Execution Order

Migrations are executed in a strict sequence to ensure data integrity. The `MigrationWorkflow` filters available migrations against the `SERVER_CHANGE_LOG` table to determine the delta.

### Execution Workflow Diagram
This diagram illustrates the flow from the high-level `MigrationWorkflow` down to specific SQL executions.

```mermaid
graph TD
    subgraph "Migration Orchestration"
    A["MigrationWorkflow.loadMigrations()"] --> B["getMigrationFiles()"]
    B --> C["Filter: filterAndGetMigrationsToRun()"]
    C --> D["Loop: MigrationProcess.run()"]
    end

    subgraph "Execution Sequence (per version)"
    D --> E["initialize(Handle, Jdbi)"]
    E --> F["runSchemaChanges()"]
    F --> G["runDataMigration()"]
    G --> H["runPostDDLScripts()"]
    end

    subgraph "Persistence"
    F -.-> I[("SERVER_MIGRATION_SQL_LOGS")]
    H -.-> I
    D -.-> J[("SERVER_CHANGE_LOG")]
    end
```

### Detailed Steps:
1.  **Initialize**: Sets up the database handle and attaches the `CollectionDAO` [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:18]().
2.  **Schema Changes**: Executes DDL statements (e.g., `CREATE TABLE`, `ALTER TABLE`) from `schemaChanges.sql` [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:19]().
3.  **Data Migration**: Executes Java-based logic for complex transformations, such as updating JSONB fields or re-calculating FQNs [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:20]().
4.  **Post-DDL Scripts**: Runs final SQL statements from `postDataMigrationSQLScript.sql` that might depend on the migrated data (e.g., adding constraints) [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:21]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:15-22](), [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:80-102]()

---

## SQL Migration Files

SQL files are organized by version and database type (MySQL vs. PostgreSQL) within the `bootstrap/sql/migrations/native/` directory.

### Directory Structure Example
```text
bootstrap/sql/migrations/native/
└── 1.5.0/
    ├── mysql/
    │   ├── schemaChanges.sql
    │   └── postDataMigrationSQLScript.sql
    └── postgres/
        ├── schemaChanges.sql
        └── postDataMigrationSQLScript.sql
```
[openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcess.java:25-37]()

### PostgreSQL vs. MySQL Implementation
The system handles dialect differences, particularly for JSON operations. For instance, in version 1.13.0, both dialects handle the renaming of the `preview` field to `enabled` in application entities.

*   **PostgreSQL**: Uses `JSONB` and operators like `||` for merging and `jsonb_set` for updates [bootstrap/sql/migrations/native/1.13.0/postgres/schemaChanges.sql:3-12]().
*   **MySQL**: Uses `JSON_SET` and `JSON_REMOVE` functions [bootstrap/sql/migrations/native/1.13.0/mysql/schemaChanges.sql:3-12]().

Recent migrations also include cleanup of Quartz scheduler tables to remove stale job data [bootstrap/sql/migrations/native/1.13.0/postgres/schemaChanges.sql:76-84]().

**Sources:** [bootstrap/sql/migrations/native/1.5.0/postgres/schemaChanges.sql:1-12](), [bootstrap/sql/migrations/native/1.5.0/mysql/schemaChanges.sql:1-13](), [bootstrap/sql/migrations/native/1.13.0/postgres/schemaChanges.sql:3-84](), [bootstrap/sql/migrations/native/1.13.0/mysql/schemaChanges.sql:3-73]()

---

## Migration Orchestration and Tooling

### MigrationWorkflow Class
The `MigrationWorkflow` is the core engine. It:
*   Discovers migration files using `getMigrationFiles()` [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:114]().
*   Parses SQL files into individual statements using Flyway's `PostgreSQLParser` or `MySQLParser` [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/MigrationFile.java:72-75]().
*   Checks if specific SQL statements have already been executed by hashing the query and checking `SERVER_MIGRATION_SQL_LOGS` [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcessImpl.java:123-132]().

### Tooling: openmetadata-ops.sh
The primary interface for running migrations is the `bootstrap/openmetadata-ops.sh` script.

| Command | Action |
| :--- | :--- |
| `migrate` | Executes all pending migrations [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:108](). |
| `info` | Displays the current migration status and version history. |
| `repair` | Repairs the migration history if discrepancies are found. |

### Entity Space Mapping
This diagram maps the logical migration concepts to the actual Java classes and database tables.

```mermaid
classDiagram
    class MigrationWorkflow {
        +loadMigrations()
        +validateMigrationsForServer()
        -jdbi Jdbi
        -migrationDAO MigrationDAO
    }
    class MigrationFile {
        +version String
        +connectionType ConnectionType
        +parseSQLFiles()
    }
    class MigrationProcessImpl {
        +runSchemaChanges()
        +runDataMigration()
        +runPostDDLScripts()
    }
    class MigrationDAO {
        <<interface>>
        +getMaxVersion()
        +upsertServerMigration()
        +upsertServerMigrationSQL()
    }

    MigrationWorkflow "1" *-- "many" MigrationFile : manages
    MigrationFile ..> MigrationProcessImpl : instantiates via reflection
    MigrationProcessImpl --> MigrationDAO : uses for tracking
    MigrationDAO ..> SERVER_CHANGE_LOG : updates
    MigrationDAO ..> SERVER_MIGRATION_SQL_LOGS : updates
```

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:108-114](), [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/MigrationFile.java:72-75](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/MigrationDAO.java:23-50]()

---

## Key Functions and Data Flow

### Idempotency and SQL Hashing
To support reprocessing, the system hashes every SQL statement before execution.
1.  The `MigrationFile.parseSQLFiles()` method splits the `.sql` files into individual statements [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/MigrationFile.java:67-107]().
2.  `MigrationProcessImpl.performSqlExecutionAndUpdate()` calculates the `hash(sql)` [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcessImpl.java:132]().
3.  It queries `migrationDAO.getSqlQuery(version, hash)` to see if it has run [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcessImpl.java:123]().
4.  If not found, it executes `handle.execute(sql)` and logs the success [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcessImpl.java:130-132]().

### Complex Schema Changes (e.g., 1.6.0)
In version 1.6.0, the migration system handles the introduction of the `workflow_definition_entity` and associated time-series tables for the Flowable-based workflow engine. This involves creating complex table structures for process definitions, execution logs, and entity links [bootstrap/sql/migrations/native/1.6.0/postgres/schemaChanges.sql:2-96]().

It also performs post-migration cleanup, such as deleting data quality records that lack a linked test case FQN [bootstrap/sql/migrations/native/1.6.0/postgres/postDataMigrationSQLScript.sql:1-7]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationProcessImpl.java:123-132](), [bootstrap/sql/migrations/native/1.6.0/postgres/schemaChanges.sql:2-96](), [bootstrap/sql/migrations/native/1.6.0/postgres/postDataMigrationSQLScript.sql:1-7]()

---

# Page: Lineage and Domain Management

# Lineage and Domain Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ingestion/examples/sample_data/datasets/tables.json](ingestion/examples/sample_data/datasets/tables.json)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java](openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java](openmetadata-service/src/main/java/org/openmetadata/service/Entity.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java](openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java](openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java)
- [openmetadata-service/src/main/resources/json/data/settings/searchSettings.json](openmetadata-service/src/main/resources/json/data/settings/searchSettings.json)
- [openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java](openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java](openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json](openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts)

</details>



This section details the implementation of data lineage tracking and the organizational management of metadata through Domains and Data Products. It covers the persistence layer in JDBI, the graph construction logic for search engines (Elasticsearch/OpenSearch), and the REST resources that expose these capabilities.

## Lineage Management

OpenMetadata tracks lineage as directed relationships between entities (e.g., `Table`, `Pipeline`, `Dashboard`). These relationships are stored in the database and indexed in search engines to support complex graph traversals.

### LineageRepository

The `LineageRepository` is the central component for managing lineage relationships. It interacts with the `CollectionDAO` to persist edges and ensures that search indexes are kept in sync.

*   **Relationship Storage**: Lineage is stored using the `Relationship.UPSTREAM` type in the `entity_relationship` table [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java:150-151]().
*   **Edge Addition**: The `addLineage` method validates the existence of "from" and "to" entities before creating a relationship [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java:135-146]().
*   **Search Sync**: When lineage is added or deleted, the repository triggers updates to the search index using scripts defined in the `SearchClient` [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:28-30]().

### Lineage Graph Construction

Lineage can be queried via the REST API, which supports both database-driven retrieval (for direct neighbors) and search-driven graph traversal (for multi-hop lineage).

#### Search-Based Lineage Flow
For performance at scale, multi-hop lineage is constructed by traversing the search index. The system uses `ESLineageGraphBuilder` (for Elasticsearch) and `OSLineageGraphBuilder` (for OpenSearch).

| Component | Role |
| :--- | :--- |
| `LineageResource` | Entry point for GET/PUT lineage requests. |
| `LineageRepository` | Orchestrates lineage retrieval by calling search or database layers [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java:112-133](). |
| `SearchClient` | Interface for search operations, implemented by `ElasticSearchClient` or `OpenSearchClient` [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:21-27](). |
| `OSLineageGraphBuilder` | Implements recursive node fetching for OpenSearch [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:96-97](). |

#### Lineage Data Flow Diagram
This diagram illustrates how a lineage request flows from the API to the Search Engine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User/Frontend"]
        Query["'Show me 3 levels of upstream lineage for Table A'"]
    end

    subgraph "Code Entity Space"
        LR["LineageResource"]
        LRepo["LineageRepository.getByName"]
        SR["SearchRepository.searchLineage"]
        SC["SearchClient (ElasticSearchClient/OpenSearchClient)"]
        DB[("CollectionDAO (entity_relationship table)")]
        OS[("Search Index (upstreamLineage field)")]
    end

    User -->|GET /v1/lineage/table/name/A?upstreamDepth=3| LR
    LR --> LRepo
    LRepo -->|Search-based traversal| SR
    SR --> SC
    SC -->|Recursive Search| OS
    LRepo -.->|Direct Neighbors| DB
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java:128-132](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:96-97](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:14-15]()

---

## Domain Management

Domains allow organizations to group data assets by business context (e.g., "Finance", "Marketing"). Domains are hierarchical and support inherited properties.

### DomainRepository
The `DomainRepository` manages the lifecycle of `Domain` entities.

*   **Hierarchy**: Domains use the `Relationship.CONTAINS` relationship to link parents and children [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:17]().
*   **Domain Lineage**: The system provides utility methods to add or remove domain lineage when assets are associated with a domain [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:83-86]().
*   **Search Integration**: Domain changes trigger updates in search indexes using the `REMOVE_DOMAINS_CHILDREN_SCRIPT` or `UPDATE_ASSET_DOMAIN_SCRIPT` [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:55-160]().

### Data Product Management
Data Products are logical units containing components to process and store domain data.

*   **DataProductRepository**: Manages `DataProduct` entities and their relationships to assets [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:31]().
*   **Propagation**: Data products can be propagated through lineage, ensuring that downstream assets are correctly tagged with the relevant product context [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:138-151]().

### Domain and Data Product Interaction
Domains act as the primary container, while Data Products live within those domains.

```mermaid
graph TD
    subgraph "Entity Relationship Model"
        D["Domain Entity"]
        SD["Sub-Domain Entity"]
        DP["Data Product Entity"]
        Asset["Data Asset (Table/Topic/Dashboard)"]
    end

    subgraph "JDBI Repository Layer"
        DR["DomainRepository"]
        DPR["DataProductRepository"]
        ER["EntityRepository (Base)"]
    end

    D -- "Relationship.CONTAINS" --> SD
    SD -- "Relationship.HAS" --> DP
    DP -- "Relationship.CONTAINS" --> Asset
    
    DR -->|Extends| ER
    DPR -->|Extends| ER
    ER -->|Handles| Asset
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:31-32](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:17-18]()

---

## Querying and Indexing

### Scripted Updates in Search
To maintain lineage and domain information without reindexing entire documents, OpenMetadata uses script-based updates in Elasticsearch and OpenSearch via the `SearchRepository`.

*   **Lineage Update**: Scripts like `REMOVE_LINEAGE_SCRIPT` are used to prune the lineage graph in search indexes [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java:42]().
*   **Propagation**: The `PROPAGATE_ENTITY_REFERENCE_FIELD_SCRIPT` is used to flow domain or owner information from parent entities to children [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:59-66]().
*   **Tag Reseparation**: When tags or glossary terms are updated on a domain, the `TAG_RESEPARATION_SCRIPT` ensures that tiers and classification tags are correctly re-derived in the search document [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:107-133]().

### Key Functions and Classes

| Class | Responsibility |
| :--- | :--- |
| `LineageRepository` | CRUD for lineage edges and triggering search sync [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java:112](). |
| `SearchRepository` | Centralized search operations including lineage and relationship queries [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:1](). |
| `SearchClient` | Defines the interface for interacting with Elasticsearch/OpenSearch [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java:21](). |
| `EntityRepository` | Base class for all entities, handling common domain and data product lineage logic [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:1](). |
| `CollectionDAO` | JDBI interface for accessing the underlying SQL database for lineage relationships [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:14](). |

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java:112-120](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java:1-81](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:83-86]()

---

# Page: MCP Server and Java SDK

# MCP Server and Java SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/pom.xml](common/pom.xml)
- [conf/openmetadata.yaml](conf/openmetadata.yaml)
- [docker/development/distributed-test/local/server1.yaml](docker/development/distributed-test/local/server1.yaml)
- [docker/development/distributed-test/local/server2.yaml](docker/development/distributed-test/local/server2.yaml)
- [docker/development/distributed-test/local/server3.yaml](docker/development/distributed-test/local/server3.yaml)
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
- [openmetadata-integration-tests/pom.xml](openmetadata-integration-tests/pom.xml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AppsResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AppsResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ClassificationResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ClassificationResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DomainResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DomainResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionBatchProcessingIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionBatchProcessingIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryOntologyExportIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryOntologyExportIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IndexTemplateIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IndexTemplateIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageBrokenReferenceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageBrokenReferenceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexFieldLimitIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexFieldLimitIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexRetryQueueIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexRetryQueueIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/repositories/RecognizerFeedbackRepositoryTest.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/repositories/RecognizerFeedbackRepositoryTest.java)
- [openmetadata-integration-tests/src/test/resources/openmetadata-secure-test.yaml](openmetadata-integration-tests/src/test/resources/openmetadata-secure-test.yaml)
- [openmetadata-sdk/pom.xml](openmetadata-sdk/pom.xml)
- [openmetadata-service/pom.xml](openmetadata-service/pom.xml)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/EntityStatsTracker.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/EntityStatsTracker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/StageStatsTracker.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/StageStatsTracker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheBundle.java](openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheBundle.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRelationshipRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRelationshipRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RecognizerFeedbackRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RecognizerFeedbackRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logging/AbstractSwitchableLayoutFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/logging/AbstractSwitchableLayoutFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/EntityManagementClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/EntityManagementClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryQueue.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryQueue.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultRecreateHandlerTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultRecreateHandlerTest.java)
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



OpenMetadata provides a Model Context Protocol (MCP) server and a high-level Java SDK to enable programmatic interaction with the metadata graph. The MCP server allows Large Language Models (LLMs) and AI agents to discover and reason about data assets, while the Java SDK provides a fluent, type-safe interface for developers to manage entities without manually constructing REST requests.

## MCP Server Implementation

The MCP server is implemented as a specialized component within the OpenMetadata ecosystem, designed to bridge the gap between AI agents and the metadata repository. It is managed by the `McpServerProvider` [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:85-85]() and provides a suite of tools for metadata exploration.

### Authentication and Security
The MCP server uses OAuth 2.0 Authorization Code Flow with PKCE to ensure secure access for AI agents. It integrates with the standard OpenMetadata security filters [docker/development/docker-compose.yml:84-87]() and utilizes specific configurations:
*   **Security Configuration**: The `SecurityConfigurationManager` handles the lifecycle of OAuth tokens and security settings [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:53-53]().
*   **Token Lifecycle**: OAuth tokens are database-backed, ensuring persistence and revocation capabilities across server restarts.
*   **Context Extraction**: An enriched context extractor ensures that the security principal (e.g., a specific bot or user) is correctly propagated to MCP tool executions.

### Available Tools
The server exposes several core tools that map natural language intent to backend API calls:
*   **SearchMetadataTool**: Interfaces with the `SearchRepository` to find assets across different indexes (Tables, Topics, Dashboards, etc.).
*   **GetLineageTool**: Queries the `LineageRepository` to retrieve upstream and downstream relationships between entities.
*   **GlossaryTool**: Provides access to business terms, definitions, and semantic relations.
*   **DatabaseTool**: Allows exploration of database-specific metadata like schemas and stored procedures.

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a natural language request from an AI agent is processed by the MCP server and resolved using core service components.

**MCP Tool Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserRequest["'Show me the lineage for table X'"]
        LLM["LLM / AI Agent"]
    end

    subgraph "MCPServerLayer"
        MCPServer["McpServer"]
        ToolRegistry["ToolRegistry"]
        GetLineageTool["GetLineageTool"]
    end

    subgraph "CodeEntitySpace"
        LineageRepo["LineageRepository"]
        SearchClient["SearchClient (Elasticsearch/OpenSearch)"]
        SecurityConfig["SecurityConfigurationManager"]
    end

    UserRequest --> LLM
    LLM -->|MCP Protocol| MCPServer
    MCPServer --> ToolRegistry
    ToolRegistry --> GetLineageTool
    GetLineageTool -->|query| LineageRepo
    GetLineageTool -->|validate| SecurityConfig
    LineageRepo -->|search| SearchClient
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:85-85](), [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:45-45](), [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:107-108]().

## Java SDK (`openmetadata-sdk`)

The `openmetadata-sdk` module provides a fluent Java client for interacting with the OpenMetadata REST API. It is built on top of the `openmetadata-spec` [openmetadata-clients/openmetadata-java-client/pom.xml:30-33]() and utilizes Feign for HTTP communication [openmetadata-clients/openmetadata-java-client/pom.xml:35-60]().

### Fluent API and Entity Support
The SDK provides a fluent API for over 40 entity types, allowing developers to chain calls for CRUD operations and relationship management.
*   **Type-Safe Access**: All entities (Tables, Topics, Dashboards, Pipelines, etc.) are available as first-class objects.
*   **Relationship Management**: Methods like `addFollower` or `addTag` are handled via high-level abstractions rather than manual JSON patch construction.

### Client Architecture
The SDK is designed around a centralized `OpenMetadata` client object that provides access to various entity-specific sub-clients.

| Component | Description |
| :--- | :--- |
| `OpenMetadata` | Main entry point for the SDK, managing authentication (JWT, SSO) and base URL configuration. |
| `OpenMetadataConnectionBuilder` | Utility to construct connection configurations from various sources. |
| `PipelineServiceClient` | Abstract client for interacting with pipeline services like Airflow or Kubernetes [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:112-112](). |

### Pipeline Service Clients
The SDK includes specific implementations for different pipeline orchestration platforms:
*   **Airflow**: `AirflowRESTClient` handles DAG deployment and status tracking [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:31-31]().
*   **Kubernetes**: `K8sPipelineClient` manages ingestion jobs as Kubernetes pods.
*   **No-op**: Used for environments without an active orchestrator.

### Programmatic Access Flow
The following diagram maps the SDK's fluent API to the internal client implementations.

**SDK Client Interaction**
```mermaid
graph LR
    subgraph "UserCode"
        SDKCall["openMetadata.tables().getByName(...)"]
    end

    subgraph "openmetadata-sdk"
        OMClient["OpenMetadata Client"]
        TableClient["Table Client (Feign)"]
        RequestInterceptor["Auth RequestInterceptor"]
    end

    subgraph "BackendAPI"
        TableResource["TableResource (Jersey)"]
        CollectionDAO["CollectionDAO (JDBI)"]
    end

    SDKCall --> OMClient
    OMClient --> TableClient
    TableClient --> RequestInterceptor
    RequestInterceptor -->|Authenticated REST| TableResource
    TableResource --> CollectionDAO
```
Sources: [openmetadata-clients/openmetadata-java-client/pom.xml:12-13](), [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:107-107](), [openmetadata-clients/openmetadata-java-client/pom.xml:35-40]().

## Configuration and Deployment

The MCP server and SDK are configured via the `openmetadata.yaml` file and environment variables.

### Key Configurations
*   **Authentication Provider**: Set via `AUTHENTICATION_PROVIDER` (e.g., `basic`, `google`, `azure`) [docker/development/docker-compose.yml:95-95]().
*   **Pipeline Service Client**: Configured under `pipelineServiceClientConfiguration` to define how the server communicates with orchestrators [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts:21-21]().
*   **Jetty Compliance**: The server uses `UNSAFE` URI compliance to support special characters in metadata entity names [conf/openmetadata.yaml:32-34]().

### Module Dependencies
The platform is organized into several Maven modules to maintain separation between the specification, service, and clients:
*   `openmetadata-spec`: JSON schemas and generated POJOs [pom.xml:32-32]().
*   `openmetadata-service`: The core Dropwizard application [pom.xml:36-36]().
*   `openmetadata-mcp`: The MCP server implementation [pom.xml:39-39]().
*   `openmetadata-java-client`: The Java SDK [openmetadata-clients/openmetadata-java-client/pom.xml:12-12]().

Sources: [pom.xml:31-44](), [conf/openmetadata.yaml:24-34](), [docker/development/docker-compose.yml:83-105](), [openmetadata-service/pom.xml:1-12]().

---

# Page: Metadata Ingestion Framework

# Metadata Ingestion Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-openmetadata-test-environment/action.yml](.github/actions/setup-openmetadata-test-environment/action.yml)
- [.gitignore](.gitignore)
- [ingestion/.basedpyright/baseline.json](ingestion/.basedpyright/baseline.json)
- [ingestion/Dockerfile](ingestion/Dockerfile)
- [ingestion/Dockerfile.ci](ingestion/Dockerfile.ci)
- [ingestion/Makefile](ingestion/Makefile)
- [ingestion/airflow-constraints-3.2.1.txt](ingestion/airflow-constraints-3.2.1.txt)
- [ingestion/noxfile.py](ingestion/noxfile.py)
- [ingestion/operators/docker/Dockerfile](ingestion/operators/docker/Dockerfile)
- [ingestion/operators/docker/Dockerfile.ci](ingestion/operators/docker/Dockerfile.ci)
- [ingestion/pyproject.toml](ingestion/pyproject.toml)
- [ingestion/setup.py](ingestion/setup.py)
- [ingestion/src/airflow_provider_openmetadata/lineage/operator.py](ingestion/src/airflow_provider_openmetadata/lineage/operator.py)
- [ingestion/src/metadata/__version__.py](ingestion/src/metadata/__version__.py)
- [ingestion/src/metadata/ingestion/connections/source_api_client.py](ingestion/src/metadata/ingestion/connections/source_api_client.py)
- [ingestion/src/metadata/ingestion/ometa/client.py](ingestion/src/metadata/ingestion/ometa/client.py)
- [ingestion/src/metadata/ingestion/ometa/http_adapter.py](ingestion/src/metadata/ingestion/ometa/http_adapter.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/logs_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/logs_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/server_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/server_mixin.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py)
- [ingestion/src/metadata/readers/dataframe/avro.py](ingestion/src/metadata/readers/dataframe/avro.py)
- [ingestion/src/metadata/readers/dataframe/mf4.py](ingestion/src/metadata/readers/dataframe/mf4.py)
- [ingestion/src/metadata/utils/streamable_logger.py](ingestion/src/metadata/utils/streamable_logger.py)
- [ingestion/src/metadata/workflow/application.py](ingestion/src/metadata/workflow/application.py)
- [ingestion/src/metadata/workflow/base.py](ingestion/src/metadata/workflow/base.py)
- [ingestion/src/metadata/workflow/workflow_status_mixin.py](ingestion/src/metadata/workflow/workflow_status_mixin.py)
- [ingestion/tests/unit/airflow/test_airflow_metadata.py](ingestion/tests/unit/airflow/test_airflow_metadata.py)
- [ingestion/tests/unit/conftest.py](ingestion/tests/unit/conftest.py)
- [ingestion/tests/unit/test_mf4_reader.py](ingestion/tests/unit/test_mf4_reader.py)
- [ingestion/tests/unit/test_ometa_client_resilience.py](ingestion/tests/unit/test_ometa_client_resilience.py)
- [ingestion/tests/unit/test_ometa_http_adapter.py](ingestion/tests/unit/test_ometa_http_adapter.py)
- [ingestion/tests/unit/test_version.py](ingestion/tests/unit/test_version.py)
- [ingestion/tests/unit/topology/pipeline/test_airflow.py](ingestion/tests/unit/topology/pipeline/test_airflow.py)
- [ingestion/tests/unit/utils/test_streamable_logger.py](ingestion/tests/unit/utils/test_streamable_logger.py)
- [ingestion/tests/unit/workflow/test_application_workflow.py](ingestion/tests/unit/workflow/test_application_workflow.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py](openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py)
- [openmetadata-airflow-apis/pyproject.toml](openmetadata-airflow-apis/pyproject.toml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineLogStreamingResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineLogStreamingResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logstorage/DefaultLogStorage.java](openmetadata-service/src/main/java/org/openmetadata/service/logstorage/DefaultLogStorage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logstorage/S3LogStorage.java](openmetadata-service/src/main/java/org/openmetadata/service/logstorage/S3LogStorage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/monitoring/StreamableLogsMetrics.java](openmetadata-service/src/main/java/org/openmetadata/service/monitoring/StreamableLogsMetrics.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/logstorage/LogStorageTest.java](openmetadata-service/src/test/java/org/openmetadata/service/logstorage/LogStorageTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/logstorage/S3LogStorageTest.java](openmetadata-service/src/test/java/org/openmetadata/service/logstorage/S3LogStorageTest.java)
- [openmetadata-spec/src/main/java/org/openmetadata/service/logstorage/LogStorageInterface.java](openmetadata-spec/src/main/java/org/openmetadata/service/logstorage/LogStorageInterface.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/logStorageConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/logStorageConfiguration.json)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/logStorageConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/logStorageConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/pipelineServiceClientConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/pipelineServiceClientConfiguration.ts)

</details>



The Metadata Ingestion Framework is a Python-based system that extracts metadata from various data sources and ingests it into OpenMetadata. This framework serves as the primary mechanism for connecting external systems like databases, dashboards, pipelines, and storage systems to the OpenMetadata platform. The framework supports over 50 different connectors and provides both standalone execution and Airflow-orchestrated workflows.

For information about the backend services that receive and process this ingested metadata, see [Backend Services](#2). For details about the UI components that display the ingested metadata, see [User Interface](#4).

## Architecture Overview

The ingestion framework operates as a Python package (`openmetadata-ingestion`) [ingestion/pyproject.toml:8-9]() that can be deployed as standalone containers or integrated with Apache Airflow for orchestrated workflows. The framework follows a modular plugin architecture where each data source type has its own connector implementation.

```mermaid
graph TB
    subgraph "External Data Sources"
        DB["Database Sources<br/>MySQL, Snowflake, BigQuery"]
        DASH["Dashboard Sources<br/>Tableau, PowerBI, Looker"]
        PIPE["Pipeline Sources<br/>Airflow, Dagster"]
        STORAGE["Storage Sources<br/>S3, GCS, ADLS"]
    end
    
    subgraph "Ingestion Framework Core"
        MAIN["main.py<br/>Docker Entrypoint"]
        WORKFLOW_MAP["WORKFLOW_MAP<br/>Pipeline Type Router"]
        BASE_WF["BaseWorkflow<br/>ABC"]
        APP_WF["ApplicationWorkflow"]
    end
    
    subgraph "Plugin System"
        DB_PLUGINS["Database Plugins<br/>mysql, snowflake, bigquery"]
        DASH_PLUGINS["Dashboard Plugins<br/>tableau, powerbi, looker"]
        PIPE_PLUGINS["Pipeline Plugins<br/>airflow, dagster"]
    end
    
    subgraph "Deployment Options"
        DOCKER["Docker Container<br/>openmetadata/ingestion"]
        AIRFLOW["Airflow Integration<br/>OpenMetadataHook"]
        STANDALONE["Standalone Execution<br/>metadata CLI"]
    end
    
    subgraph "OpenMetadata Backend"
        REST_API["REST APIs<br/>Jersey/Dropwizard"]
        OMETA["OpenMetadata Client<br/>ometa_api.py"]
    end
    
    DB --> DB_PLUGINS
    DASH --> DASH_PLUGINS
    PIPE --> PIPE_PLUGINS
    STORAGE --> DB_PLUGINS
    
    DB_PLUGINS --> BASE_WF
    DASH_PLUGINS --> BASE_WF
    PIPE_PLUGINS --> BASE_WF
    
    BASE_WF --> WORKFLOW_MAP
    APP_WF --> WORKFLOW_MAP
    
    WORKFLOW_MAP --> MAIN
    
    MAIN --> DOCKER
    MAIN --> AIRFLOW
    MAIN --> STANDALONE
    
    DOCKER --> OMETA
    AIRFLOW --> OMETA
    STANDALONE --> OMETA
    
    OMETA --> REST_API
```

**Ingestion Framework Architecture**

Sources: [ingestion/src/metadata/workflow/base.py:82-106](), [ingestion/pyproject.toml:36-37](), [ingestion/src/metadata/ingestion/ometa/ometa_api.py:70-71]()

## Dependencies and Plugin System

The ingestion framework uses a sophisticated plugin system defined in `setup.py` that allows for modular installation of connectors. The framework supports over 50 different data source types through optional plugin dependencies.

### Base Dependencies

The core framework requires a set of base dependencies that provide essential functionality:

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| Core | `pydantic~=2.0`, `sqlalchemy>=2.0.0,<3` | Data modeling and database abstraction [ingestion/setup.py:157-165]() |
| Authentication | `azure-identity`, `boto3`, `google-cloud-secret-manager` | Multi-cloud authentication [ingestion/setup.py:141-148]() |
| Parsing | `antlr4-python3-runtime==4.9.2`, `collate-sqllineage>=2.1.1` | SQL parsing and lineage [ingestion/setup.py:140-166]() |
| Workflow | `Jinja2>=2.11.3`, `PyYAML~=6.0` | Configuration templating [ingestion/setup.py:152-162]() |

### Plugin Architecture

Each data source is implemented as an optional plugin with specific dependencies. Common package groups like `datalake`, `hive`, and `kafka` are shared across multiple connectors [ingestion/setup.py:82-116]().

```mermaid
graph TB
    subgraph "Plugin Categories"
        DB_CAT["Database Plugins"]
        DASH_CAT["Dashboard Plugins"] 
        PIPE_CAT["Pipeline Plugins"]
        STORAGE_CAT["Storage Plugins"]
    end
    
    subgraph "Database Examples"
        MYSQL["mysql<br/>pymysql~=1.0"]
        SNOWFLAKE["snowflake<br/>snowflake-sqlalchemy>=1.6.1"]
        BIGQUERY["bigquery<br/>sqlalchemy-bigquery>=1.15.0"]
        POSTGRES["postgres<br/>psycopg2-binary, geoalchemy2"]
    end
    
    subgraph "Dashboard Examples"
        TABLEAU["tableau<br/>tableauserverclient==0.25"]
        POWERBI["powerbi<br/>msal~=1.2"]
        LOOKER["looker<br/>looker-sdk>=22.20.0"]
    end
    
    subgraph "Common Components"
        DATALAKE["datalake<br/>avro, boto3, pandas, pyarrow"]
        KAFKA["kafka<br/>confluent_kafka, fastavro"]
        HIVE["hive<br/>pyhive, pure-transport"]
    end
    
    DB_CAT --> MYSQL
    DB_CAT --> SNOWFLAKE
    DB_CAT --> BIGQUERY
    DB_CAT --> POSTGRES
    
    DASH_CAT --> TABLEAU
    DASH_CAT --> POWERBI
    DASH_CAT --> LOOKER
    
    STORAGE_CAT --> DATALAKE
    PIPE_CAT --> KAFKA
    DB_CAT --> HIVE
```

**Plugin System Organization**

Sources: [ingestion/setup.py:21-80](), [ingestion/setup.py:82-116](), [ingestion/pyproject.toml:7-10]()

## Containerization and Deployment

The ingestion framework is packaged as Docker containers to provide consistent execution environments. Multiple Dockerfile variants support different use cases.

### Container Variants

| Container Type | Dockerfile | Purpose |
|----------------|------------|---------|
| Airflow Integration | `ingestion/Dockerfile` | Full Airflow 3.x orchestration [ingestion/Dockerfile:3-124]() |
| CI/CD | `ingestion/Dockerfile.ci` | Continuous integration builds with sample data [ingestion/Dockerfile.ci:3-152]() |
| Docker Operator | `ingestion/operators/docker/Dockerfile` | Standalone container execution via DockerOperator [ingestion/operators/docker/Dockerfile:1-125]() |

### Base Container Setup

The containers are built on `apache/airflow:3.2.1-python3.10` [ingestion/Dockerfile:3]() and include comprehensive system dependencies like database drivers (MS SQL, Oracle, DB2) and build tools [ingestion/Dockerfile:8-49]().

```mermaid
graph TB
    subgraph "Base Image"
        AIRFLOW_BASE["apache/airflow:3.2.1-python3.10"]
    end
    
    subgraph "System Dependencies"
        DB_DRIVERS["Database Drivers<br/>msodbcsql18, oracle-instantclient"]
        BUILD_TOOLS["Build Tools<br/>gcc, build-essential, default-jdk"]
        CONN_LIBS["Connection Libraries<br/>libpq-dev, librdkafka-dev, unixodbc"]
    end
    
    subgraph "Python Installation"
        UPGRADE_PIP["pip upgrade<br/>setuptools<81"]
        BASE_DEPS["openmetadata-ingestion"]
        PLUGIN_DEPS["INGESTION_DEPENDENCY<br/>e.g. snowflake, s3"]
        MANAGED_APIS["openmetadata-managed-apis"]
    end
    
    subgraph "Runtime Configuration"
        DB_MIGRATE["airflow db migrate"]
        DAG_GEN["dag_generated_configs"]
        ENV_VARS["LD_LIBRARY_PATH<br/>PIP_NO_CACHE_DIR"]
    end
    
    AIRFLOW_BASE --> DB_DRIVERS
    AIRFLOW_BASE --> BUILD_TOOLS
    AIRFLOW_BASE --> CONN_LIBS
    
    DB_DRIVERS --> UPGRADE_PIP
    BUILD_TOOLS --> UPGRADE_PIP
    CONN_LIBS --> UPGRADE_PIP
    
    UPGRADE_PIP --> BASE_DEPS
    BASE_DEPS --> PLUGIN_DEPS
    PLUGIN_DEPS --> MANAGED_APIS
    
    MANAGED_APIS --> DB_MIGRATE
    DB_MIGRATE --> DAG_GEN
    DAG_GEN --> ENV_VARS
```

**Container Build Process**

Sources: [ingestion/Dockerfile:3-124](), [ingestion/operators/docker/Dockerfile:1-125](), [ingestion/Dockerfile.ci:3-152]()

## Execution Framework

The framework provides a `BaseWorkflow` class that handles initialization, `OpenMetadata` client creation, and status tracking [ingestion/src/metadata/workflow/base.py:82-144]().

### Workflow Lifecycle

```mermaid
graph LR
    subgraph "Initialization"
        INIT["__init__"]
        OM_CLIENT["create_ometa_client"]
        STREAM_LOG["setup_streamable_logging"]
    end

    subgraph "Execution"
        RUN["run()"]
        STEP_EXEC["Step.execute()"]
        METRICS["OperationMetricsState"]
    end

    subgraph "Completion"
        STOP["stop()"]
        STATUS["set_ingestion_pipeline_status"]
        CLEANUP["cleanup_streamable_logging"]
    end

    INIT --> OM_CLIENT
    OM_CLIENT --> STREAM_LOG
    STREAM_LOG --> RUN
    RUN --> STEP_EXEC
    STEP_EXEC --> METRICS
    METRICS --> STOP
    STOP --> STATUS
    STATUS --> CLEANUP
```

**Workflow Execution Lifecycle**

Sources: [ingestion/src/metadata/workflow/base.py:93-144](), [ingestion/src/metadata/workflow/base.py:166-177](), [ingestion/src/metadata/ingestion/ometa/client.py:151-177]()

## Child Pages

For detailed technical information on specific components, see the following child pages:

- [Ingestion Architecture and Core Framework](#3.1) — Explain the topology-driven ingestion framework, `Source` interface, and `TopologyRunnerMixin`.
- [Database Connectors](#3.2) — Detail `CommonDbSourceService`, SQLAlchemy dialect overrides, and multi-database management.
- [Dashboard and BI Connectors](#3.3) — Explain dashboard connector implementations like PowerBI, Tableau, and Looker.
- [Docker Build System and Deployment](#3.4) — Document Dockerfile configurations, `INGESTION_DEPENDENCY` build args, and multi-stage builds.
- [Airflow Integration](#3.5) — Cover the `openmetadata-managed-apis` package, `OpenMetadataHook`, and `OpenMetadataLineageOperator`.
- [Data Profiler and Quality Validations](#3.6) — Document the profiler framework (SQLAlchemy/Pandas), metric computation, and test validations.
- [Storage and Pipeline Connectors](#3.7) — Explain storage (S3, GCS) and pipeline (Airflow, Kafka) connectors, and SQL lineage parsing.

---

# Page: Ingestion Architecture and Core Framework

# Ingestion Architecture and Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/sql/migrations/native/1.11.0/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.11.0/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.11.0/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.11.0/postgres/postDataMigrationSQLScript.sql)
- [ingestion/examples/sample_data/looker/dashboardDataModels.json](ingestion/examples/sample_data/looker/dashboardDataModels.json)
- [ingestion/src/metadata/__init__.py](ingestion/src/metadata/__init__.py)
- [ingestion/src/metadata/__version__.py](ingestion/src/metadata/__version__.py)
- [ingestion/src/metadata/config/common.py](ingestion/src/metadata/config/common.py)
- [ingestion/src/metadata/ingestion/api/topology_runner.py](ingestion/src/metadata/ingestion/api/topology_runner.py)
- [ingestion/src/metadata/ingestion/connections/source_api_client.py](ingestion/src/metadata/ingestion/connections/source_api_client.py)
- [ingestion/src/metadata/ingestion/models/barrier.py](ingestion/src/metadata/ingestion/models/barrier.py)
- [ingestion/src/metadata/ingestion/models/custom_basemodel_validation.py](ingestion/src/metadata/ingestion/models/custom_basemodel_validation.py)
- [ingestion/src/metadata/ingestion/models/patch_request.py](ingestion/src/metadata/ingestion/models/patch_request.py)
- [ingestion/src/metadata/ingestion/ometa/client.py](ingestion/src/metadata/ingestion/ometa/client.py)
- [ingestion/src/metadata/ingestion/ometa/client_utils.py](ingestion/src/metadata/ingestion/ometa/client_utils.py)
- [ingestion/src/metadata/ingestion/ometa/http_adapter.py](ingestion/src/metadata/ingestion/ometa/http_adapter.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/domain_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/domain_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/lineage_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/lineage_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/logs_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/logs_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/patch_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/patch_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/server_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/server_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/ometa_api.py](ingestion/src/metadata/ingestion/ometa/ometa_api.py)
- [ingestion/src/metadata/ingestion/ometa/routes.py](ingestion/src/metadata/ingestion/ometa/routes.py)
- [ingestion/src/metadata/ingestion/ometa/sse_client.py](ingestion/src/metadata/ingestion/ometa/sse_client.py)
- [ingestion/src/metadata/ingestion/ometa/utils.py](ingestion/src/metadata/ingestion/ometa/utils.py)
- [ingestion/src/metadata/ingestion/sink/metadata_rest.py](ingestion/src/metadata/ingestion/sink/metadata_rest.py)
- [ingestion/src/metadata/ingestion/source/dashboard/hex/query_fetcher.py](ingestion/src/metadata/ingestion/source/dashboard/hex/query_fetcher.py)
- [ingestion/src/metadata/ingestion/source/dashboard/looker/columns.py](ingestion/src/metadata/ingestion/source/dashboard/looker/columns.py)
- [ingestion/src/metadata/ingestion/source/dashboard/microstrategy/helpers.py](ingestion/src/metadata/ingestion/source/dashboard/microstrategy/helpers.py)
- [ingestion/src/metadata/ingestion/source/dashboard/microstrategy/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/microstrategy/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/constants.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/constants.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/databricks_parser.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/databricks_parser.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/models.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/models.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/workspace_state.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/workspace_state.py)
- [ingestion/src/metadata/ingestion/source/database/column_helpers.py](ingestion/src/metadata/ingestion/source/database/column_helpers.py)
- [ingestion/src/metadata/ingestion/source/pipeline/openlineage/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/openlineage/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/openlineage/models.py](ingestion/src/metadata/ingestion/source/pipeline/openlineage/models.py)
- [ingestion/src/metadata/ingestion/source/pipeline/openlineage/service_resolver.py](ingestion/src/metadata/ingestion/source/pipeline/openlineage/service_resolver.py)
- [ingestion/src/metadata/ingestion/source/pipeline/openlineage/table_resolver.py](ingestion/src/metadata/ingestion/source/pipeline/openlineage/table_resolver.py)
- [ingestion/src/metadata/ingestion/source/pipeline/openlineage/utils.py](ingestion/src/metadata/ingestion/source/pipeline/openlineage/utils.py)
- [ingestion/src/metadata/utils/dependency_injector/README.md](ingestion/src/metadata/utils/dependency_injector/README.md)
- [ingestion/src/metadata/utils/dependency_injector/dependency_injector.py](ingestion/src/metadata/utils/dependency_injector/dependency_injector.py)
- [ingestion/src/metadata/utils/fqn.py](ingestion/src/metadata/utils/fqn.py)
- [ingestion/src/metadata/utils/service_spec/service_spec.py](ingestion/src/metadata/utils/service_spec/service_spec.py)
- [ingestion/src/metadata/utils/source_hash.py](ingestion/src/metadata/utils/source_hash.py)
- [ingestion/src/metadata/utils/streamable_logger.py](ingestion/src/metadata/utils/streamable_logger.py)
- [ingestion/src/metadata/workflow/application.py](ingestion/src/metadata/workflow/application.py)
- [ingestion/src/metadata/workflow/base.py](ingestion/src/metadata/workflow/base.py)
- [ingestion/src/metadata/workflow/ingestion.py](ingestion/src/metadata/workflow/ingestion.py)
- [ingestion/src/metadata/workflow/workflow_status_mixin.py](ingestion/src/metadata/workflow/workflow_status_mixin.py)
- [ingestion/tests/integration/mysql/test_column_order.py](ingestion/tests/integration/mysql/test_column_order.py)
- [ingestion/tests/integration/ometa/test_ometa_domains_api.py](ingestion/tests/integration/ometa/test_ometa_domains_api.py)
- [ingestion/tests/integration/ometa/test_ometa_from_env.py](ingestion/tests/integration/ometa/test_ometa_from_env.py)
- [ingestion/tests/integration/ometa/test_ometa_lineage_api.py](ingestion/tests/integration/ometa/test_ometa_lineage_api.py)
- [ingestion/tests/integration/ometa/test_ometa_patch.py](ingestion/tests/integration/ometa/test_ometa_patch.py)
- [ingestion/tests/integration/ometa/test_ometa_rest_api.py](ingestion/tests/integration/ometa/test_ometa_rest_api.py)
- [ingestion/tests/integration/ometa/test_ometa_subscription_api.py](ingestion/tests/integration/ometa/test_ometa_subscription_api.py)
- [ingestion/tests/integration/ometa/test_ometa_topology_patch.py](ingestion/tests/integration/ometa/test_ometa_topology_patch.py)
- [ingestion/tests/unit/conftest.py](ingestion/tests/unit/conftest.py)
- [ingestion/tests/unit/metadata/ingestion/models/test_patch_request.py](ingestion/tests/unit/metadata/ingestion/models/test_patch_request.py)
- [ingestion/tests/unit/metadata/ingestion/ometa/test_sse_client.py](ingestion/tests/unit/metadata/ingestion/ometa/test_sse_client.py)
- [ingestion/tests/unit/metadata/utils/dependency_injector/test_dependency_injector.py](ingestion/tests/unit/metadata/utils/dependency_injector/test_dependency_injector.py)
- [ingestion/tests/unit/models/test_custom_basemodel_validation.py](ingestion/tests/unit/models/test_custom_basemodel_validation.py)
- [ingestion/tests/unit/models/test_custom_pydantic.py](ingestion/tests/unit/models/test_custom_pydantic.py)
- [ingestion/tests/unit/test_fqn.py](ingestion/tests/unit/test_fqn.py)
- [ingestion/tests/unit/test_ometa_client_resilience.py](ingestion/tests/unit/test_ometa_client_resilience.py)
- [ingestion/tests/unit/test_ometa_endpoints.py](ingestion/tests/unit/test_ometa_endpoints.py)
- [ingestion/tests/unit/test_ometa_http_adapter.py](ingestion/tests/unit/test_ometa_http_adapter.py)
- [ingestion/tests/unit/test_ometa_utils.py](ingestion/tests/unit/test_ometa_utils.py)
- [ingestion/tests/unit/test_powerbi_filter_query.py](ingestion/tests/unit/test_powerbi_filter_query.py)
- [ingestion/tests/unit/test_powerbi_table_measures.py](ingestion/tests/unit/test_powerbi_table_measures.py)
- [ingestion/tests/unit/test_sink_barrier.py](ingestion/tests/unit/test_sink_barrier.py)
- [ingestion/tests/unit/test_user_agent.py](ingestion/tests/unit/test_user_agent.py)
- [ingestion/tests/unit/test_version.py](ingestion/tests/unit/test_version.py)
- [ingestion/tests/unit/topology/dashboard/test_powerbi.py](ingestion/tests/unit/topology/dashboard/test_powerbi.py)
- [ingestion/tests/unit/topology/dashboard/test_powerbi_resilience.py](ingestion/tests/unit/topology/dashboard/test_powerbi_resilience.py)
- [ingestion/tests/unit/topology/dashboard/test_powerbi_workspace_state.py](ingestion/tests/unit/topology/dashboard/test_powerbi_workspace_state.py)
- [ingestion/tests/unit/topology/pipeline/test_openlineage.py](ingestion/tests/unit/topology/pipeline/test_openlineage.py)
- [ingestion/tests/unit/topology/pipeline/test_service_resolver.py](ingestion/tests/unit/topology/pipeline/test_service_resolver.py)
- [ingestion/tests/unit/topology/test_runner.py](ingestion/tests/unit/topology/test_runner.py)
- [ingestion/tests/unit/utils/test_source_hash.py](ingestion/tests/unit/utils/test_source_hash.py)
- [ingestion/tests/unit/utils/test_streamable_logger.py](ingestion/tests/unit/utils/test_streamable_logger.py)
- [ingestion/tests/unit/workflow/test_application_workflow.py](ingestion/tests/unit/workflow/test_application_workflow.py)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineLogStreamingResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineLogStreamingResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/exception/CatalogGenericExceptionMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/exception/CatalogGenericExceptionMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logstorage/DefaultLogStorage.java](openmetadata-service/src/main/java/org/openmetadata/service/logstorage/DefaultLogStorage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logstorage/S3LogStorage.java](openmetadata-service/src/main/java/org/openmetadata/service/logstorage/S3LogStorage.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/monitoring/StreamableLogsMetrics.java](openmetadata-service/src/main/java/org/openmetadata/service/monitoring/StreamableLogsMetrics.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/logstorage/LogStorageTest.java](openmetadata-service/src/test/java/org/openmetadata/service/logstorage/LogStorageTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/logstorage/S3LogStorageTest.java](openmetadata-service/src/test/java/org/openmetadata/service/logstorage/S3LogStorageTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/JsonUtilsTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/JsonUtilsTest.java)
- [openmetadata-spec/src/main/antlr4/org/openmetadata/schema/Fqn.g4](openmetadata-spec/src/main/antlr4/org/openmetadata/schema/Fqn.g4)
- [openmetadata-spec/src/main/java/org/openmetadata/schema/utils/JsonUtils.java](openmetadata-spec/src/main/java/org/openmetadata/schema/utils/JsonUtils.java)
- [openmetadata-spec/src/main/java/org/openmetadata/service/logstorage/LogStorageInterface.java](openmetadata-spec/src/main/java/org/openmetadata/service/logstorage/LogStorageInterface.java)
- [openmetadata-spec/src/main/resources/json/schema/api/docStore/createDocument.json](openmetadata-spec/src/main/resources/json/schema/api/docStore/createDocument.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/logStorageConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/logStorageConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automator/addDataProductAction.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automator/addDataProductAction.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automator/removeDataProductAction.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automator/removeDataProductAction.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automator/removeTestCaseAction.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automator/removeTestCaseAction.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automatorAppConfig.json](openmetadata-spec/src/main/resources/json/schema/entity/applications/configuration/external/automatorAppConfig.json)
- [openmetadata-ui/src/main/resources/ui/src/enums/Axios.enum.ts](openmetadata-ui/src/main/resources/ui/src/enums/Axios.enum.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/logStorageConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/logStorageConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/pipelineServiceClientConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/pipelineServiceClientConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/configuration/external/automator/addDataProductAction.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/configuration/external/automator/addDataProductAction.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/configuration/external/automator/removeTestCaseAction.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/applications/configuration/external/automator/removeTestCaseAction.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/ToastUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/ToastUtils.ts)

</details>



## Purpose and Scope

The Ingestion Architecture is a Python-based modular framework within OpenMetadata designed to extract metadata from a variety of connected external sources and push it into the OpenMetadata platform. It leverages a **topology-driven** ingestion model that formalizes the entity hierarchy (e.g., Service → Database → Schema → Table) as nodes and stages in the ingestion graph. This page documents the core concepts, including the `Source` interface, the `TopologyRunnerMixin` orchestrating traversal, the plugin connector system, and the incremental extraction capability through the `IncrementalConfig` mechanism.

---

## Topology-Driven Ingestion Framework

### Concepts Overview

The ingestion framework uses a *topology* — a directed graph that defines entity types to extract, their parent-child relationships, and the order of processing. This topology drives the ingestion run, enabling extensible and composable connectors that follow a consistent approach to metadata extraction.

Key components defining the topology:

| Component            | Description                                                  |
|----------------------|--------------------------------------------------------------|
| `ServiceTopology`    | Defines the ingestion hierarchy with root and child nodes.  |
| `TopologyNode`       | Represents each entity level (e.g. `Database`) in the topology. Specifies producer functions to fetch entity names and links to child nodes. |
| `NodeStage`          | Defines processing logic (processor functions) for each topology node, including which entity type the stage yields. |

Together, these components specify how a source service is decomposed into progressively detailed metadata extraction tasks.

### Implementation Details

- **ServiceTopology** class specifies a root `TopologyNode` and recursively defines children nodes, forming the entity extraction hierarchy [ingestion/src/metadata/ingestion/models/topology.py:110-125]().
- Each **TopologyNode** holds:
  - `producer`: a method name returning entity identifiers (e.g., database names)
  - `children`: list of child topology nodes defining what to visit next
  - `stages`: `NodeStage` instances containing processing logic and the output entity type [ingestion/src/metadata/ingestion/models/topology.py:63-82]().

- A **NodeStage** defines:
  - The `processor` function name which transforms producer output into entity requests or detailed metadata extraction
  - The expected entity type of this stage's output (e.g. `DatabaseSchema`) [ingestion/src/metadata/ingestion/models/topology.py:38-60]().

---

### Example: Database Service Topology

The standard hierarchy for SQL-based connectors is defined by the `DatabaseServiceTopology`, ordered as follows:

```mermaid
graph TD
    subgraph "DatabaseServiceTopology [database_service.py]"
        Root["Root Node (DatabaseService)"]
        DB["Database Node"]
        Schema["DatabaseSchema Node"]
        Table["Table Node"]
        StoredProc["Stored Procedure Node"]

        Root -->|children| DB
        DB -->|children| Schema
        Schema -->|children| Table
        Schema -->|children| StoredProc
    end

    subgraph "Code Entities"
        Producer_S["get_services()"]
        Producer_D["get_database_names()"]
        Producer_Sch["get_database_schema_names()"]
        Producer_T["get_tables_name_and_type()"]

        Root -.-> Producer_S
        DB -.-> Producer_D
        Schema -.-> Producer_Sch
        Table -.-> Producer_T
    end
```

This graph illustrates:

- The topology nodes represent data entities like Databases and Schemas
- Each node uses a `producer` function to emit entity identifiers
- The child nodes represent the next level in the metadata hierarchy to extract
- This ordering provides a systematic traversal route managed by the ingestion engine

Sources: [ingestion/src/metadata/ingestion/source/database/database_service.py:88-195](), [ingestion/src/metadata/ingestion/models/topology.py:55-125]()

---

## Source Interface and TopologyRunnerMixin

### Source Interface

The `Source` base class abstracts an ingestion connector. It defines top-level behaviors and allows specific implementations per data source type. It exposes APIs that fetch metadata entities and emit OpenMetadata data models.

### TopologyRunnerMixin

The `TopologyRunnerMixin` is a generic mixin designed to be combined with sources that require topology-driven ingestion. It dynamically generates the run loop based on the assigned `ServiceTopology`.

Key features:

- Traverses the topology by:
  1. Running the producer function for the current node (e.g., fetch database names)
  2. Updating the run context with the current entity’s metadata state
  3. Executing the processor functions defined for each stage within the node
  4. Pushing produced entities downstream (e.g., creating Tables)
  5. Scheduling traversal of child nodes for deeper metadata extraction

- Supports single-threaded and multi-threaded processing at nodes for concurrency [ingestion/src/metadata/ingestion/api/topology_runner.py:66-210]().

- Caches entity state to avoid re-ingestion of unchanged data based on hashing [ingestion/src/metadata/ingestion/api/topology_runner.py:60-210]().

#### Core Methods

| Method                  | Purpose                                                                                  |
|-------------------------|------------------------------------------------------------------------------------------|
| `_run()`                | Entry point for triggering the ingestion flow based on the topology root node            |
| `_process_node()`       | Processes a topology node by invoking its producer and processors, tracks progress       |
| `_run_node_producer()`  | Dynamically calls the producer method for a topology node to fetch entity identifiers    |
| `_multithread_process_node()` | Executes node processing using a thread pool, chunking entities for parallelization       |

#### Topology Context Management

The `TopologyContextManager` maintains ingestion state (e.g., current database or schema), enabling child node producers to access parent context for correct extraction.

### Ingestion Flow Sketch

```mermaid
graph TD
    subgraph "Ingestion Flow [TopologyRunnerMixin]"
        Start["_run()"]
        Producer["_run_node_producer()"]
        Processors["NodeStage Processors"]
        ChildNodes["Process ChildNodes"]
        
        Start --> Producer --> Processors --> ChildNodes
        ChildNodes -->|For each child| Start
    end
```

This represents the recursive topology-driven flow controlled by `TopologyRunnerMixin`.

Sources: [ingestion/src/metadata/ingestion/api/topology_runner.py:66-210](), [ingestion/src/metadata/ingestion/models/topology.py:120-150]()

---

## Plugin System and Connector Registry

OpenMetadata ingestion uses a **plugin system** to dynamically manage multiple connectors. Plugins are declared in `setup.py` as extras, defining their dependencies and enabling modular builds.

| Connector         | Dependencies                                                      | Base Class               |
|-------------------|------------------------------------------------------------------|--------------------------|
| Snowflake         | `snowflake-sqlalchemy`, `snowflake-connector-python`             | `CommonDbSourceService`  |
| BigQuery          | `sqlalchemy-bigquery`, `google-cloud-datacatalog`                | `CommonDbSourceService`  |
| PostgreSQL        | `psycopg2-binary`, `GeoAlchemy2`                                 | `CommonDbSourceService`  |

Connectors override or extend base methods (`get_database_names`, `get_stored_procedures`, etc.) to implement dialect-specific extraction logic.

This layered plugin approach allows scaling OpenMetadata’s coverage without fundamental framework changes.

Sources: [ingestion/setup.py:175-376](), [ingestion/src/metadata/ingestion/source/database/common_db_source.py:165-195]()

---

## Incremental Metadata Extraction

### Motivation

Large data sources may contain millions of assets, making full metadata extraction costly. The framework supports **incremental ingestion** to detect and extract only modified or recently created metadata objects, reducing load and improving freshness.

### IncrementalConfig

Defined as a configuration model, `IncrementalConfig` specifies:

- `enabled`: whether incremental extraction is active
- `lookback_window`: time window in days for scanning recent metadata changes

This config is passed down to connectors and ingestion control logic to enable fetching only new or modified entities [ingestion/src/metadata/ingestion/source/database/incremental_metadata_extraction.py:25-35]().

### Example: Snowflake Incremental Extraction

Snowflake connector switches its SQL to query the `account_usage.tables` view filtered by `LAST_DDL_TIME` for recent change detection.

```mermaid
graph LR
    subgraph "Incremental Logic [snowflake/utils.py]"
        CheckConfig["_get_query_map()"]
        FullQuery["SNOWFLAKE_GET_TABLE_NAMES"]
        IncrQuery["SNOWFLAKE_INCREMENTAL_GET_TABLE_NAMES"]
        
        CheckConfig -->|enabled=true| IncrQuery
        CheckConfig -->|enabled=false| FullQuery
    end
    
    subgraph "SQL Template [snowflake/queries.py]"
        IncrSQL["SELECT TABLE_NAME, SCHEMA_NAME, DATABASE_NAME, LAST_DDL_TIME FROM account_usage.tables WHERE LAST_DDL_TIME >= :date"]
    end
    
    IncrQuery -.-> IncrSQL
```

- The connector selects the incremental or full fetch query based on `IncrementalConfig` [ingestion/src/metadata/ingestion/source/database/snowflake/utils.py:189-195]().
- The incremental query injects a date parameter representing the lookback window [ingestion/src/metadata/ingestion/source/database/snowflake/utils.py:218-225]().

Other connectors like BigQuery and Databricks perform equivalent time-window-based incremental extractions [ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py:81-83]().

Sources: [ingestion/src/metadata/ingestion/source/database/snowflake/utils.py:67-97](), [ingestion/src/metadata/ingestion/source/database/snowflake/queries.py:33-57](), [ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py:81-83]()

---

## Data Flow and Sinks

Once entities are produced by ingestion stages, they are sent to sinks.

### MetadataRestSink

- The main sink is `MetadataRestSink`, which submits metadata entities to the OpenMetadata REST API server.
- It receives entity requests (e.g., `CreateTableRequest`) and calls the OpenMetadata client API methods for entity creation or updates [ingestion/src/metadata/ingestion/sink/metadata_rest.py:137-160]().
- Supports batch sends, asynchronous writes, and error handling with retries.

### OpenMetadata API Client

- `OpenMetadata` client (`ometa_api.py`) wraps pydantic models matching OpenMetadata schema entities.
- Provides CRUD methods and specialized APIs for lineage, patching, ownership, etc.
- Mixins like `OMetaPatchMixin` enable partially patching existing entities with JSON Patch instead of full replace, preserving user metadata [ingestion/src/metadata/ingestion/ometa/mixins/patch_mixin.py:156-190]().
- Patch generation compares old and new entity states and generates minimal diffs for efficient updates.

### Full Data Flow Sketch

```mermaid
flowchart LR
    subgraph "TopologyRunnerMixin Ingestion"
        Producer["TopologyNode.producer()"]
        Processor["NodeStage.processor()"]
        Entities["Entity objects (CreateRequest, etc.)"]
    end

    subgraph "MetadataRestSink"
        Sink["MetadataRestSink.emit()"]
        RESTAPI["OpenMetadata REST API"]
        Client["OpenMetadata Client API (ometa_api.py)"]
        Patch["OMetaPatchMixin.patch()"]
    end

    Producer --> Processor --> Entities --> Sink --> Client --> RESTAPI
    Patch --> Client
```

This diagram presents the key processing steps from entity production to ingestion finalization at the backend API.

Sources: [ingestion/src/metadata/ingestion/sink/metadata_rest.py:137-160](), [ingestion/src/metadata/ingestion/ometa/ometa_api.py:11-35](), [ingestion/src/metadata/ingestion/ometa/mixins/patch_mixin.py:156-190]()

---

# Summary

The OpenMetadata ingestion framework is a dynamic topology-driven Python architecture that standardizes metadata extraction across heterogeneous data systems. Core components like the `Source` interface, the `TopologyRunnerMixin`, and plugin system simplify connector development and improve extensibility. The incremental extraction feature enables optimized metadata ingestion for very large data ecosystems. Finally, the metadata sink layer efficiently pushes rich typed entity data to the OpenMetadata REST server ensuring accurate and up-to-date metadata management.

---

### Sources

- [ingestion/src/metadata/ingestion/models/topology.py:38-150]()
- [ingestion/src/metadata/ingestion/source/database/database_service.py:88-195]()
- [ingestion/src/metadata/ingestion/api/topology_runner.py:66-210]()
- [ingestion/setup.py:175-376]()
- [ingestion/src/metadata/ingestion/source/database/common_db_source.py:165-195]()
- [ingestion/src/metadata/ingestion/source/database/incremental_metadata_extraction.py:20-40]()
- [ingestion/src/metadata/ingestion/source/database/snowflake/utils.py:67-97]()
- [ingestion/src/metadata/ingestion/source/database/snowflake/queries.py:33-57]()
- [ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py:81-83]()
- [ingestion/src/metadata/ingestion/sink/metadata_rest.py:137-160]()
- [ingestion/src/metadata/ingestion/ometa/ometa_api.py:11-35]()
- [ingestion/src/metadata/ingestion/ometa/mixins/patch_mixin.py:156-190]()

---

# Page: Database Connectors

# Database Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ingestion/src/_openmetadata_testutils/ometa.py](ingestion/src/_openmetadata_testutils/ometa.py)
- [ingestion/src/metadata/examples/workflows/oracle_lineage.yaml](ingestion/src/metadata/examples/workflows/oracle_lineage.yaml)
- [ingestion/src/metadata/examples/workflows/oracle_usage.yaml](ingestion/src/metadata/examples/workflows/oracle_usage.yaml)
- [ingestion/src/metadata/ingestion/models/custom_properties.py](ingestion/src/metadata/ingestion/models/custom_properties.py)
- [ingestion/src/metadata/ingestion/models/custom_pydantic.py](ingestion/src/metadata/ingestion/models/custom_pydantic.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/custom_property_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/custom_property_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/user_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/user_mixin.py)
- [ingestion/src/metadata/ingestion/source/dashboard/grafana/client.py](ingestion/src/metadata/ingestion/source/dashboard/grafana/client.py)
- [ingestion/src/metadata/ingestion/source/database/azuresql/metadata.py](ingestion/src/metadata/ingestion/source/database/azuresql/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/azuresql/queries.py](ingestion/src/metadata/ingestion/source/database/azuresql/queries.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/connection.py](ingestion/src/metadata/ingestion/source/database/bigquery/connection.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/helper.py](ingestion/src/metadata/ingestion/source/database/bigquery/helper.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/incremental_table_processor.py](ingestion/src/metadata/ingestion/source/database/bigquery/incremental_table_processor.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py](ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/models.py](ingestion/src/metadata/ingestion/source/database/bigquery/models.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/queries.py](ingestion/src/metadata/ingestion/source/database/bigquery/queries.py)
- [ingestion/src/metadata/ingestion/source/database/clickhouse/metadata.py](ingestion/src/metadata/ingestion/source/database/clickhouse/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/clickhouse/queries.py](ingestion/src/metadata/ingestion/source/database/clickhouse/queries.py)
- [ingestion/src/metadata/ingestion/source/database/clickhouse/utils.py](ingestion/src/metadata/ingestion/source/database/clickhouse/utils.py)
- [ingestion/src/metadata/ingestion/source/database/common_db_source.py](ingestion/src/metadata/ingestion/source/database/common_db_source.py)
- [ingestion/src/metadata/ingestion/source/database/common_pg_mappings.py](ingestion/src/metadata/ingestion/source/database/common_pg_mappings.py)
- [ingestion/src/metadata/ingestion/source/database/database_service.py](ingestion/src/metadata/ingestion/source/database/database_service.py)
- [ingestion/src/metadata/ingestion/source/database/databricks/client.py](ingestion/src/metadata/ingestion/source/database/databricks/client.py)
- [ingestion/src/metadata/ingestion/source/database/databricks/lineage.py](ingestion/src/metadata/ingestion/source/database/databricks/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/databricks/metadata.py](ingestion/src/metadata/ingestion/source/database/databricks/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/databricks/models.py](ingestion/src/metadata/ingestion/source/database/databricks/models.py)
- [ingestion/src/metadata/ingestion/source/database/databricks/queries.py](ingestion/src/metadata/ingestion/source/database/databricks/queries.py)
- [ingestion/src/metadata/ingestion/source/database/databricks/query_parser.py](ingestion/src/metadata/ingestion/source/database/databricks/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/databricks/usage.py](ingestion/src/metadata/ingestion/source/database/databricks/usage.py)
- [ingestion/src/metadata/ingestion/source/database/dbt/constants.py](ingestion/src/metadata/ingestion/source/database/dbt/constants.py)
- [ingestion/src/metadata/ingestion/source/database/dbt/dbt_config.py](ingestion/src/metadata/ingestion/source/database/dbt/dbt_config.py)
- [ingestion/src/metadata/ingestion/source/database/dbt/dbt_service.py](ingestion/src/metadata/ingestion/source/database/dbt/dbt_service.py)
- [ingestion/src/metadata/ingestion/source/database/dbt/dbt_utils.py](ingestion/src/metadata/ingestion/source/database/dbt/dbt_utils.py)
- [ingestion/src/metadata/ingestion/source/database/dbt/metadata.py](ingestion/src/metadata/ingestion/source/database/dbt/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/dbt/models.py](ingestion/src/metadata/ingestion/source/database/dbt/models.py)
- [ingestion/src/metadata/ingestion/source/database/greenplum/metadata.py](ingestion/src/metadata/ingestion/source/database/greenplum/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/json_schema_extractor.py](ingestion/src/metadata/ingestion/source/database/json_schema_extractor.py)
- [ingestion/src/metadata/ingestion/source/database/life_cycle_query_mixin.py](ingestion/src/metadata/ingestion/source/database/life_cycle_query_mixin.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/connection.py](ingestion/src/metadata/ingestion/source/database/mssql/connection.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/constants.py](ingestion/src/metadata/ingestion/source/database/mssql/constants.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/lineage.py](ingestion/src/metadata/ingestion/source/database/mssql/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/metadata.py](ingestion/src/metadata/ingestion/source/database/mssql/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/models.py](ingestion/src/metadata/ingestion/source/database/mssql/models.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/queries.py](ingestion/src/metadata/ingestion/source/database/mssql/queries.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/utils.py](ingestion/src/metadata/ingestion/source/database/mssql/utils.py)
- [ingestion/src/metadata/ingestion/source/database/multi_db_source.py](ingestion/src/metadata/ingestion/source/database/multi_db_source.py)
- [ingestion/src/metadata/ingestion/source/database/mysql/connection.py](ingestion/src/metadata/ingestion/source/database/mysql/connection.py)
- [ingestion/src/metadata/ingestion/source/database/mysql/lineage.py](ingestion/src/metadata/ingestion/source/database/mysql/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/mysql/metadata.py](ingestion/src/metadata/ingestion/source/database/mysql/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/mysql/models.py](ingestion/src/metadata/ingestion/source/database/mysql/models.py)
- [ingestion/src/metadata/ingestion/source/database/mysql/queries.py](ingestion/src/metadata/ingestion/source/database/mysql/queries.py)
- [ingestion/src/metadata/ingestion/source/database/mysql/query_parser.py](ingestion/src/metadata/ingestion/source/database/mysql/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/mysql/usage.py](ingestion/src/metadata/ingestion/source/database/mysql/usage.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/connection.py](ingestion/src/metadata/ingestion/source/database/oracle/connection.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/lineage.py](ingestion/src/metadata/ingestion/source/database/oracle/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/metadata.py](ingestion/src/metadata/ingestion/source/database/oracle/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/models.py](ingestion/src/metadata/ingestion/source/database/oracle/models.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/queries.py](ingestion/src/metadata/ingestion/source/database/oracle/queries.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/query_parser.py](ingestion/src/metadata/ingestion/source/database/oracle/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/usage.py](ingestion/src/metadata/ingestion/source/database/oracle/usage.py)
- [ingestion/src/metadata/ingestion/source/database/oracle/utils.py](ingestion/src/metadata/ingestion/source/database/oracle/utils.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/metadata.py](ingestion/src/metadata/ingestion/source/database/postgres/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/models.py](ingestion/src/metadata/ingestion/source/database/postgres/models.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/pgspider/lineage.py](ingestion/src/metadata/ingestion/source/database/postgres/pgspider/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/queries.py](ingestion/src/metadata/ingestion/source/database/postgres/queries.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/utils.py](ingestion/src/metadata/ingestion/source/database/postgres/utils.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/connection.py](ingestion/src/metadata/ingestion/source/database/redshift/connection.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/incremental_table_processor.py](ingestion/src/metadata/ingestion/source/database/redshift/incremental_table_processor.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/lineage.py](ingestion/src/metadata/ingestion/source/database/redshift/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/metadata.py](ingestion/src/metadata/ingestion/source/database/redshift/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/models.py](ingestion/src/metadata/ingestion/source/database/redshift/models.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/queries.py](ingestion/src/metadata/ingestion/source/database/redshift/queries.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/usage.py](ingestion/src/metadata/ingestion/source/database/redshift/usage.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/utils.py](ingestion/src/metadata/ingestion/source/database/redshift/utils.py)
- [ingestion/src/metadata/ingestion/source/database/snowflake/connection.py](ingestion/src/metadata/ingestion/source/database/snowflake/connection.py)
- [ingestion/src/metadata/ingestion/source/database/snowflake/constants.py](ingestion/src/metadata/ingestion/source/database/snowflake/constants.py)
- [ingestion/src/metadata/ingestion/source/database/snowflake/lineage.py](ingestion/src/metadata/ingestion/source/database/snowflake/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/snowflake/metadata.py](ingestion/src/metadata/ingestion/source/database/snowflake/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/snowflake/models.py](ingestion/src/metadata/ingestion/source/database/snowflake/models.py)
- [ingestion/src/metadata/ingestion/source/database/snowflake/queries.py](ingestion/src/metadata/ingestion/source/database/snowflake/queries.py)
- [ingestion/src/metadata/ingestion/source/database/snowflake/utils.py](ingestion/src/metadata/ingestion/source/database/snowflake/utils.py)
- [ingestion/src/metadata/ingestion/source/database/sql_column_handler.py](ingestion/src/metadata/ingestion/source/database/sql_column_handler.py)
- [ingestion/src/metadata/ingestion/source/database/starrocks/metadata.py](ingestion/src/metadata/ingestion/source/database/starrocks/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/client.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/client.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/connection.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/connection.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/lineage.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/metadata.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/models.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/models.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/queries.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/queries.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/query_parser.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/usage.py](ingestion/src/metadata/ingestion/source/database/unitycatalog/usage.py)
- [ingestion/src/metadata/ingestion/source/database/vertica/metadata.py](ingestion/src/metadata/ingestion/source/database/vertica/metadata.py)
- [ingestion/src/metadata/ingestion/source/mcp/client.py](ingestion/src/metadata/ingestion/source/mcp/client.py)
- [ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/connection.py](ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/kafka_parser.py](ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/kafka_parser.py)
- [ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/models.py](ingestion/src/metadata/ingestion/source/pipeline/databrickspipeline/models.py)
- [ingestion/src/metadata/profiler/interface/sqlalchemy/snowflake/profiler_interface.py](ingestion/src/metadata/profiler/interface/sqlalchemy/snowflake/profiler_interface.py)
- [ingestion/src/metadata/profiler/metrics/system/redshift/system.py](ingestion/src/metadata/profiler/metrics/system/redshift/system.py)
- [ingestion/src/metadata/profiler/metrics/system/snowflake/system.py](ingestion/src/metadata/profiler/metrics/system/snowflake/system.py)
- [ingestion/src/metadata/profiler/processor/runner.py](ingestion/src/metadata/profiler/processor/runner.py)
- [ingestion/src/metadata/utils/entity_link.py](ingestion/src/metadata/utils/entity_link.py)
- [ingestion/src/metadata/utils/helpers.py](ingestion/src/metadata/utils/helpers.py)
- [ingestion/src/metadata/utils/sqa_utils.py](ingestion/src/metadata/utils/sqa_utils.py)
- [ingestion/src/metadata/utils/sqlalchemy_utils.py](ingestion/src/metadata/utils/sqlalchemy_utils.py)
- [ingestion/tests/cli_e2e/common_e2e_sqa_mixins.py](ingestion/tests/cli_e2e/common_e2e_sqa_mixins.py)
- [ingestion/tests/cli_e2e/dashboard/lightdash/redshift.yaml](ingestion/tests/cli_e2e/dashboard/lightdash/redshift.yaml)
- [ingestion/tests/cli_e2e/dashboard/metabase/redshift.yaml](ingestion/tests/cli_e2e/dashboard/metabase/redshift.yaml)
- [ingestion/tests/cli_e2e/dashboard/powerbi/redshift.yaml](ingestion/tests/cli_e2e/dashboard/powerbi/redshift.yaml)
- [ingestion/tests/cli_e2e/dashboard/tableau/redshift.yaml](ingestion/tests/cli_e2e/dashboard/tableau/redshift.yaml)
- [ingestion/tests/integration/auto_classification/databases/test_azuresql_temporal_table.py](ingestion/tests/integration/auto_classification/databases/test_azuresql_temporal_table.py)
- [ingestion/tests/integration/ometa/test_ometa_app_api.py](ingestion/tests/integration/ometa/test_ometa_app_api.py)
- [ingestion/tests/integration/ometa/test_ometa_connection_definition_api.py](ingestion/tests/integration/ometa/test_ometa_connection_definition_api.py)
- [ingestion/tests/integration/ometa/test_ometa_custom_properties_api.py](ingestion/tests/integration/ometa/test_ometa_custom_properties_api.py)
- [ingestion/tests/integration/ometa/test_ometa_suggestion_api.py](ingestion/tests/integration/ometa/test_ometa_suggestion_api.py)
- [ingestion/tests/integration/ometa/test_ometa_user_api.py](ingestion/tests/integration/ometa/test_ometa_user_api.py)
- [ingestion/tests/integration/postgres/test_table_metric_computer.py](ingestion/tests/integration/postgres/test_table_metric_computer.py)
- [ingestion/tests/unit/metadata/ingestion/ometa/test_user_mixin.py](ingestion/tests/unit/metadata/ingestion/ometa/test_user_mixin.py)
- [ingestion/tests/unit/metadata/ingestion/source/database/snowflake/profiler/test_system_metrics.py](ingestion/tests/unit/metadata/ingestion/source/database/snowflake/profiler/test_system_metrics.py)
- [ingestion/tests/unit/observability/profiler/sqlalchemy/azuresql/test_azuresql_sampling.py](ingestion/tests/unit/observability/profiler/sqlalchemy/azuresql/test_azuresql_sampling.py)
- [ingestion/tests/unit/pii/test_cases/azuresql_temporal_table.py](ingestion/tests/unit/pii/test_cases/azuresql_temporal_table.py)
- [ingestion/tests/unit/resources/datasets/databricks_pipeline_history.json](ingestion/tests/unit/resources/datasets/databricks_pipeline_history.json)
- [ingestion/tests/unit/resources/datasets/databricks_pipeline_resource.json](ingestion/tests/unit/resources/datasets/databricks_pipeline_resource.json)
- [ingestion/tests/unit/resources/datasets/manifest_snapshot.json](ingestion/tests/unit/resources/datasets/manifest_snapshot.json)
- [ingestion/tests/unit/resources/datasets/manifest_test_node.json](ingestion/tests/unit/resources/datasets/manifest_test_node.json)
- [ingestion/tests/unit/resources/datasets/manifest_v8.json](ingestion/tests/unit/resources/datasets/manifest_v8.json)
- [ingestion/tests/unit/resources/datasets/manifest_versionless.json](ingestion/tests/unit/resources/datasets/manifest_versionless.json)
- [ingestion/tests/unit/resources/datasets/manifest_versionless_broken_exposures.json](ingestion/tests/unit/resources/datasets/manifest_versionless_broken_exposures.json)
- [ingestion/tests/unit/source/database/test_json_schema_extractor.py](ingestion/tests/unit/source/database/test_json_schema_extractor.py)
- [ingestion/tests/unit/test_data_insight_chart_imports.py](ingestion/tests/unit/test_data_insight_chart_imports.py)
- [ingestion/tests/unit/test_dbt.py](ingestion/tests/unit/test_dbt.py)
- [ingestion/tests/unit/test_dbt_http_config.py](ingestion/tests/unit/test_dbt_http_config.py)
- [ingestion/tests/unit/test_handle_partitions.py](ingestion/tests/unit/test_handle_partitions.py)
- [ingestion/tests/unit/test_helpers.py](ingestion/tests/unit/test_helpers.py)
- [ingestion/tests/unit/topology/database/test_bigquery.py](ingestion/tests/unit/topology/database/test_bigquery.py)
- [ingestion/tests/unit/topology/database/test_bigquery_incremental_table_processor.py](ingestion/tests/unit/topology/database/test_bigquery_incremental_table_processor.py)
- [ingestion/tests/unit/topology/database/test_clickhouse_utils.py](ingestion/tests/unit/topology/database/test_clickhouse_utils.py)
- [ingestion/tests/unit/topology/database/test_common_db_source.py](ingestion/tests/unit/topology/database/test_common_db_source.py)
- [ingestion/tests/unit/topology/database/test_databricks_get_columns.py](ingestion/tests/unit/topology/database/test_databricks_get_columns.py)
- [ingestion/tests/unit/topology/database/test_databricks_nested_comments.py](ingestion/tests/unit/topology/database/test_databricks_nested_comments.py)
- [ingestion/tests/unit/topology/database/test_databricks_valueless_tags.py](ingestion/tests/unit/topology/database/test_databricks_valueless_tags.py)
- [ingestion/tests/unit/topology/database/test_filter_invalid_constraints.py](ingestion/tests/unit/topology/database/test_filter_invalid_constraints.py)
- [ingestion/tests/unit/topology/database/test_mssql.py](ingestion/tests/unit/topology/database/test_mssql.py)
- [ingestion/tests/unit/topology/database/test_mysql.py](ingestion/tests/unit/topology/database/test_mysql.py)
- [ingestion/tests/unit/topology/database/test_mysql_query_parser.py](ingestion/tests/unit/topology/database/test_mysql_query_parser.py)
- [ingestion/tests/unit/topology/database/test_oracle.py](ingestion/tests/unit/topology/database/test_oracle.py)
- [ingestion/tests/unit/topology/database/test_postgres.py](ingestion/tests/unit/topology/database/test_postgres.py)
- [ingestion/tests/unit/topology/database/test_redshift.py](ingestion/tests/unit/topology/database/test_redshift.py)
- [ingestion/tests/unit/topology/database/test_redshift_incremental_table_processor.py](ingestion/tests/unit/topology/database/test_redshift_incremental_table_processor.py)
- [ingestion/tests/unit/topology/database/test_redshift_serverless.py](ingestion/tests/unit/topology/database/test_redshift_serverless.py)
- [ingestion/tests/unit/topology/database/test_redshift_utils.py](ingestion/tests/unit/topology/database/test_redshift_utils.py)
- [ingestion/tests/unit/topology/database/test_snowflake.py](ingestion/tests/unit/topology/database/test_snowflake.py)
- [ingestion/tests/unit/topology/database/test_snowflake_access_history_lineage.py](ingestion/tests/unit/topology/database/test_snowflake_access_history_lineage.py)
- [ingestion/tests/unit/topology/database/test_snowflake_schema_columns_lru.py](ingestion/tests/unit/topology/database/test_snowflake_schema_columns_lru.py)
- [ingestion/tests/unit/topology/database/test_snowflake_table_type_cache_pollution.py](ingestion/tests/unit/topology/database/test_snowflake_table_type_cache_pollution.py)
- [ingestion/tests/unit/topology/database/test_starrocks.py](ingestion/tests/unit/topology/database/test_starrocks.py)
- [ingestion/tests/unit/topology/database/test_unity_catalog.py](ingestion/tests/unit/topology/database/test_unity_catalog.py)
- [ingestion/tests/unit/topology/database/test_unity_catalog_connection.py](ingestion/tests/unit/topology/database/test_unity_catalog_connection.py)
- [ingestion/tests/unit/topology/database/test_unity_catalog_lineage.py](ingestion/tests/unit/topology/database/test_unity_catalog_lineage.py)
- [ingestion/tests/unit/topology/database/test_unitycatalog_valueless_tags.py](ingestion/tests/unit/topology/database/test_unitycatalog_valueless_tags.py)
- [ingestion/tests/unit/topology/pipeline/test_databricks_kafka_lineage.py](ingestion/tests/unit/topology/pipeline/test_databricks_kafka_lineage.py)
- [ingestion/tests/unit/topology/pipeline/test_databricks_kafka_parser.py](ingestion/tests/unit/topology/pipeline/test_databricks_kafka_parser.py)
- [ingestion/tests/unit/topology/pipeline/test_databricks_pipeline.py](ingestion/tests/unit/topology/pipeline/test_databricks_pipeline.py)
- [ingestion/tests/unit/topology/test_common_db_source_isolation.py](ingestion/tests/unit/topology/test_common_db_source_isolation.py)
- [openmetadata-service/src/main/resources/json/data/testConnections/database/mysql.json](openmetadata-service/src/main/resources/json/data/testConnections/database/mysql.json)
- [openmetadata-service/src/main/resources/json/data/testConnections/database/redshift.json](openmetadata-service/src/main/resources/json/data/testConnections/database/redshift.json)
- [openmetadata-service/src/main/resources/json/data/testConnections/database/unitycatalog.json](openmetadata-service/src/main/resources/json/data/testConnections/database/unitycatalog.json)
- [openmetadata-service/src/main/resources/json/data/testConnections/pipeline/databrickspipeline.json](openmetadata-service/src/main/resources/json/data/testConnections/pipeline/databrickspipeline.json)
- [openmetadata-spec/src/main/resources/json/schema/api/data/createCustomProperty.json](openmetadata-spec/src/main/resources/json/schema/api/data/createCustomProperty.json)
- [openmetadata-spec/src/main/resources/json/schema/auth/jwtAuth.json](openmetadata-spec/src/main/resources/json/schema/auth/jwtAuth.json)
- [openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/chartFunctions.json](openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/chartFunctions.json)
- [openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/dataInsightCustomChart.json](openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/dataInsightCustomChart.json)
- [openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/dataInsightCustomChartResultList.json](openmetadata-spec/src/main/resources/json/schema/dataInsight/custom/dataInsightCustomChartResultList.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/connectionBasicType.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/connectionBasicType.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/bigQueryConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/bigQueryConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/mssqlConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/mssqlConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/mysqlConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/mysqlConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/oracleConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/oracleConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/postgresConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/postgresConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/redshiftConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/redshiftConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/snowflakeConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/snowflakeConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/pipeline/databricksPipelineConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/pipeline/databricksPipelineConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/databaseServiceMetadataPipeline.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/databaseServiceMetadataPipeline.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/dbtconfig/dbtHttpConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/dbtconfig/dbtHttpConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/dbtconfig/dbtLocalConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/dbtconfig/dbtLocalConfig.json)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Database/Oracle.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Database/Oracle.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Pipeline/DatabricksPipeline.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Pipeline/DatabricksPipeline.md)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/bigQueryConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/bigQueryConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/mysqlConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/mysqlConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/postgresConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/postgresConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/snowflakeConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/snowflakeConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/pipeline/databricksPipelineConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/pipeline/databricksPipelineConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/databaseServiceMetadataPipeline.ts](openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/databaseServiceMetadataPipeline.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/dbtconfig/dbtHttpConfig.ts](openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/dbtconfig/dbtHttpConfig.ts)

</details>



Database connectors extract metadata from various database systems and push it to the OpenMetadata server via the REST API. This document covers the architecture and implementation of database-specific connectors including SQL-based systems (Snowflake, BigQuery, Redshift, etc.) and direct API integrations (Databricks Unity Catalog).

For information about the overall ingestion framework and topology runner, see [Ingestion Architecture and Core Framework](3.1). For dashboard and BI tool connectors, see [Dashboard and BI Connectors](3.3).

## Architecture Overview

Database connectors follow a hierarchy-based extraction pattern where metadata flows from Service → Database → Schema → Table → Column. The system supports both SQLAlchemy-based connectors for SQL databases and direct API clients for non-SQL systems.

### Core Class Hierarchy

```mermaid
graph TB
    Source["Source<br/>(Base Interface)"]
    DBServiceSource["DatabaseServiceSource<br/>database_service.py"]
    CommonDB["CommonDbSourceService<br/>common_db_source.py"]
    SqlAlchemy["SqlAlchemySource<br/>sqlalchemy_source.py"]
    ColumnHandler["SqlColumnHandlerMixin<br/>sql_column_handler.py"]
    
    Snowflake["SnowflakeSource<br/>snowflake/metadata.py"]
    BigQuery["BigquerySource<br/>bigquery/metadata.py"]
    Redshift["RedshiftSource<br/>redshift/metadata.py"]
    UnityCatalog["UnitycatalogSource<br/>unitycatalog/metadata.py"]
    
    MultiDB["MultiDBSource<br/>multi_db_source.py"]
    ExtLineage["ExternalTableLineageMixin<br/>external_table_lineage_mixin.py"]
    LifeCycle["LifeCycleQueryMixin<br/>life_cycle_query_mixin.py"]
    
    Source --> DBServiceSource
    DBServiceSource --> CommonDB
    CommonDB --> SqlAlchemy
    CommonDB --> ColumnHandler
    
    DBServiceSource --> UnityCatalog
    CommonDB --> Snowflake
    CommonDB --> BigQuery
    CommonDB --> Redshift
    
    Snowflake --> MultiDB
    Snowflake --> ExtLineage
    BigQuery --> MultiDB
    BigQuery --> LifeCycle
    Redshift --> MultiDB
    Redshift --> ExtLineage
    Redshift --> LifeCycle
    UnityCatalog --> MultiDB
    UnityCatalog --> ExtLineage
```

**Sources:** 
- [ingestion/src/metadata/ingestion/source/database/database_service.py:60-61]()
- [ingestion/src/metadata/ingestion/source/database/common_db_source.py:102-105]()
- [ingestion/src/metadata/ingestion/source/database/snowflake/metadata.py:68-78]()
- [ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py:215-222]()
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/metadata.py:103-108]()

### Topology Processing Flow

Database connectors follow the `DatabaseServiceTopology` defined in `database_service.py`, which processes entities in this order:

```mermaid
graph LR
    Service["1. Database Service<br/>get_services()"]
    Database["2. Database<br/>get_database_names()"]
    Schema["3. Database Schema<br/>get_database_schema_names()"]
    Table["4. Table<br/>get_tables_name_and_type()"]
    StoredProc["5. Stored Procedure<br/>get_stored_procedures()"]
    
    Service --> Database
    Database --> Schema
    Schema --> Table
    Schema --> StoredProc
    
    Tags1["yield_database_tag_details()"]
    Tags2["yield_database_schema_tag_details()"]
    Tags3["yield_table_tag_details()"]
    
    Database -.-> Tags1
    Schema -.-> Tags2
    Table -.-> Tags3
```

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/database_service.py:91-167]()

## CommonDbSourceService - SQL Database Base Class

`CommonDbSourceService` provides the foundation for all SQLAlchemy-based database connectors. It handles connection management, inspector setup, column extraction, and constraint processing.

### Connection and Inspector Management

The base class maintains per-database inspectors and connections. It uses `get_connection` to initialize the engine and `create_and_bind_thread_safe_session` for session management.

```mermaid
graph TB
    Init["__init__()<br/>common_db_source.py:107-140"]
    GetConnection["get_connection()<br/>connections.py"]
    SetInspector["set_inspector(database_name)<br/>common_db_source.py:142-156"]
    
    InspectorMap["self._inspector_map<br/>(thread_id → Inspector)"]
    ConnectionMap["self._connection_map<br/>(thread_id → Connection)"]
    Engine["self.engine<br/>SQLAlchemy Engine"]
    
    Init --> GetConnection
    GetConnection --> Engine
    Init --> SetInspector
    SetInspector --> InspectorMap
    SetInspector --> ConnectionMap
    SetInspector --> Engine
    
    QueryNames["query_table_names_and_types()<br/>Returns: TableNameAndType[]"]
    QueryViews["query_view_names_and_types()<br/>Returns: TableNameAndType[]"]
    Inspector["inspector.get_table_names()<br/>inspector.get_view_names()"]
    
    QueryNames --> Inspector
    QueryViews --> Inspector
    Inspector --> InspectorMap
```

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/common_db_source.py:107-156]()
- [ingestion/src/metadata/ingestion/source/database/common_db_source.py:340-372]()

### Column and Constraint Extraction

The framework extracts columns and constraints using SQLAlchemy reflection with custom overrides. The `get_columns_and_constraints` method in `SqlColumnHandlerMixin` is the primary entry point.

```mermaid
graph TB
    GetCols["get_columns_and_constraints()<br/>sql_column_handler.py"]
    GetInternal["_get_columns_internal()<br/>Override per connector"]
    GetConstraints["_get_columns_with_constraints()<br/>common_db_source.py:641-750"]
    
    InspectorCols["inspector.get_columns()"]
    InspectorPK["inspector.get_pk_constraint()"]
    InspectorFK["inspector.get_foreign_keys()"]
    InspectorUnique["inspector.get_unique_constraints()"]
    
    ColumnModels["List[Column]<br/>(Pydantic models)"]
    ConstraintModels["List[TableConstraint]"]
    ForeignCols["foreign_columns<br/>(for later processing)"]
    
    GetCols --> GetInternal
    GetCols --> GetConstraints
    
    GetInternal --> InspectorCols
    GetConstraints --> InspectorPK
    GetConstraints --> InspectorFK
    GetConstraints --> InspectorUnique
    
    InspectorCols --> ColumnModels
    InspectorPK --> ConstraintModels
    InspectorFK --> ForeignCols
    InspectorUnique --> ConstraintModels
```

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/common_db_source.py:641-750]()
- [ingestion/src/metadata/ingestion/source/database/sql_column_handler.py]()

## Multi-Database Support

The `MultiDBSource` mixin enables connectors to iterate across multiple databases within a single service connection. This is essential for systems like Snowflake, BigQuery, and Unity Catalog where a single instance hosts multiple logical catalogs/databases.

### Database Iteration Pattern

```mermaid
graph TB
    GetConfigured["get_configured_database()<br/>Returns: Optional[str]"]
    GetNamesRaw["get_database_names_raw()<br/>Returns: Iterable[str]"]
    GetNames["get_database_names()<br/>Returns: Iterable[str]"]
    
    SetInspector["set_inspector(database_name)<br/>Switch to new DB"]
    Filter["filter_by_database()<br/>Apply filter patterns"]
    
    Configured{"Single DB<br/>configured?"}
    IterateAll["Iterate all databases"]
    
    GetNames --> Configured
    Configured -->|Yes| GetConfigured
    Configured -->|No| GetNamesRaw
    
    GetNamesRaw --> IterateAll
    IterateAll --> Filter
    Filter --> SetInspector
    SetInspector --> YieldDB["yield_database()"]
```

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/multi_db_source.py]()
- [ingestion/src/metadata/ingestion/source/database/snowflake/metadata.py:358-411]()
- [ingestion/src/metadata/ingestion/source/database/unitycatalog/metadata.py:161-173]()

## Incremental Metadata Extraction

Incremental extraction reduces processing time by only fetching tables that changed since the last successful run. This is managed by the `IncrementalConfig` class.

### IncrementalConfig Structure

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `enabled` | boolean | `false` | Enable incremental extraction |
| `lookbackDays` | integer | `7` | Days to search back for successful run |
| `safetyMarginDays` | integer | `1` | Extra days to add to timestamp |

**Sources:**
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/databaseServiceMetadataPipeline.json:15-43]()
- [ingestion/src/metadata/ingestion/source/database/incremental_metadata_extraction.py]()

### Incremental Processing Flow

Connectors use specific queries to find changed tables. For example, Snowflake uses `SNOWFLAKE_INCREMENTAL_GET_TABLE_NAMES` to filter by `LAST_DDL`.

```mermaid
graph TB
    FetchLast["Fetch last successful<br/>pipeline run"]
    CalcStart["Calculate start_timestamp<br/>(last_run - safety_margin)"]
    
    QueryChanges["Query source system<br/>for changed tables"]
    
    SnowflakeQuery["SNOWFLAKE_INCREMENTAL_GET_TABLE_NAMES<br/>WHERE LAST_DDL >= timestamp"]
    
    BuildMap["Build changed_tables_map<br/>(schema → [tables])"]
    
    FilterTables["Filter tables in<br/>query_table_names_and_types()"]
    
    FetchLast --> CalcStart
    CalcStart --> QueryChanges
    QueryChanges --> SnowflakeQuery
    SnowflakeQuery --> BuildMap
    BuildMap --> FilterTables
```

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/incremental_metadata_extraction.py]()
- [ingestion/src/metadata/ingestion/source/database/snowflake/queries.py:33-56]()

## Snowflake Connector Implementation

The Snowflake connector extends `CommonDbSourceService` and overrides various `SnowflakeDialect` methods to handle specific Snowflake features like Transient tables, Iceberg tables, and Streams.

### Snowflake-Specific Features

Snowflake ingestion utilizes `ACCOUNT_USAGE` for tags and query history. It also overrides dialect methods to support structured types like `VARIANT` and `MAP`.

```mermaid
graph TB
    SnowflakeSource["SnowflakeSource<br/>snowflake/metadata.py:68"]
    
    DialectOverrides["SQLAlchemy Dialect Overrides<br/>snowflake/metadata.py:168-190"]
    GetTableNames["get_table_names()<br/>Custom query with incremental support"]
    GetViewNames["get_view_names()<br/>Materialized views support"]
    
    TagExtraction["Tag Extraction<br/>snowflake/metadata.py:496-572"]
    FetchTableTags["SNOWFLAKE_FETCH_TABLE_TAGS<br/>From ACCOUNT_USAGE"]
    FetchSchemaTags["SNOWFLAKE_FETCH_SCHEMA_TAGS<br/>From ACCOUNT_USAGE"]
    
    SnowflakeSource --> DialectOverrides
    SnowflakeSource --> TagExtraction
    
    DialectOverrides --> GetTableNames
    DialectOverrides --> GetViewNames
    
    TagExtraction --> FetchTableTags
    TagExtraction --> FetchSchemaTags
```

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/snowflake/metadata.py:159-190]()
- [ingestion/src/metadata/ingestion/source/database/snowflake/queries.py:83-117]()

## BigQuery Connector Implementation

The BigQuery connector uses the BigQuery Python client and the SQLAlchemy BigQuery dialect. It features specialized handling for policy tags and complex types.

### BigQuery Policy Tag Extraction

BigQuery maps `policy_tags` from the BigQuery schema to OpenMetadata tags. It overrides `sqlalchemy_bigquery._types.get_columns` to include policy tag details during column extraction.

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py:166-191]()
- [ingestion/src/metadata/ingestion/source/database/bigquery/metadata.py:450-497]()

## Redshift Connector Implementation

The Redshift connector supports both provisioned and serverless instances. It overrides `RedshiftDialectMixin` methods to improve column and relation info retrieval, particularly for external tables and distribution keys.

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/redshift/utils.py:109-145]()
- [ingestion/src/metadata/ingestion/source/database/redshift/queries.py:181-200]()

## DBT Integration

DBT integration allows OpenMetadata to ingest data models, lineage, and test results directly from DBT artifacts (`manifest.json`, `catalog.json`, `run_results.json`).

### DBT Metadata Extraction

The `DbtSource` class processes these artifacts to enrich Table entities with descriptions, owners, and tags defined in DBT.

```mermaid
graph TB
    DbtSource["DbtSource<br/>dbt/metadata.py:123"]
    DbtFiles["DbtFiles<br/>dbt/models.py"]
    
    GetDbtDetails["get_dbt_details(config)<br/>dbt/dbt_config.py"]
    
    Local["DbtLocalConfig"]
    Http["DbtHttpConfig"]
    
    EnrichTable["yield_data_model()<br/>dbt/metadata.py"]
    
    DbtSource --> GetDbtDetails
    GetDbtDetails --> Local
    GetDbtDetails --> Http
    
    Local --> DbtFiles
    Http --> DbtFiles
    
    DbtFiles --> EnrichTable
```

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/dbt/metadata.py:123-140]()
- [ingestion/src/metadata/ingestion/source/database/dbt/dbt_config.py:69-125]()
- [ingestion/src/metadata/ingestion/source/database/dbt/models.py]()

## Databricks Connector Implementation

The Databricks connector supports both the legacy Hive-based approach and the newer Unity Catalog integration. It overrides the `DatabricksDialect` to support complex types like `STRUCT`, `ARRAY`, and `MAP`.

**Sources:**
- [ingestion/src/metadata/ingestion/source/database/databricks/metadata.py:96-115]()
- [ingestion/src/metadata/ingestion/source/database/databricks/metadata.py:141-172]()

## Summary

Database connectors in OpenMetadata provide a robust framework for metadata extraction:

1.  **Common Foundation**: `CommonDbSourceService` handles the heavy lifting of SQLAlchemy integration and topology orchestration.
2.  **Dialect Overrides**: Connectors extensively override SQLAlchemy dialects to support modern data warehouse features (Snowflake Variant, BigQuery Policy Tags, Redshift Distribution Keys).
3.  **Incremental Extraction**: Optimized metadata fetching based on system logs or DDL timestamps.
4.  **Artifact Enrichment**: Integration with DBT for model-level metadata and documentation.
5.  **Multi-Database Management**: Efficiently handles services containing multiple databases or projects.

---

# Page: Dashboard and BI Connectors

# Dashboard and BI Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ingestion/examples/sample_data/looker/dashboardDataModels.json](ingestion/examples/sample_data/looker/dashboardDataModels.json)
- [ingestion/src/metadata/config/common.py](ingestion/src/metadata/config/common.py)
- [ingestion/src/metadata/examples/workflows/metabase.yaml](ingestion/src/metadata/examples/workflows/metabase.yaml)
- [ingestion/src/metadata/examples/workflows/tableau.yaml](ingestion/src/metadata/examples/workflows/tableau.yaml)
- [ingestion/src/metadata/ingestion/api/topology_runner.py](ingestion/src/metadata/ingestion/api/topology_runner.py)
- [ingestion/src/metadata/ingestion/models/barrier.py](ingestion/src/metadata/ingestion/models/barrier.py)
- [ingestion/src/metadata/ingestion/models/custom_basemodel_validation.py](ingestion/src/metadata/ingestion/models/custom_basemodel_validation.py)
- [ingestion/src/metadata/ingestion/source/dashboard/dashboard_service.py](ingestion/src/metadata/ingestion/source/dashboard/dashboard_service.py)
- [ingestion/src/metadata/ingestion/source/dashboard/domodashboard/connection.py](ingestion/src/metadata/ingestion/source/dashboard/domodashboard/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/hex/query_fetcher.py](ingestion/src/metadata/ingestion/source/dashboard/hex/query_fetcher.py)
- [ingestion/src/metadata/ingestion/source/dashboard/looker/bulk_parser.py](ingestion/src/metadata/ingestion/source/dashboard/looker/bulk_parser.py)
- [ingestion/src/metadata/ingestion/source/dashboard/looker/columns.py](ingestion/src/metadata/ingestion/source/dashboard/looker/columns.py)
- [ingestion/src/metadata/ingestion/source/dashboard/looker/connection.py](ingestion/src/metadata/ingestion/source/dashboard/looker/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/looker/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/looker/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/looker/models.py](ingestion/src/metadata/ingestion/source/dashboard/looker/models.py)
- [ingestion/src/metadata/ingestion/source/dashboard/metabase/client.py](ingestion/src/metadata/ingestion/source/dashboard/metabase/client.py)
- [ingestion/src/metadata/ingestion/source/dashboard/metabase/connection.py](ingestion/src/metadata/ingestion/source/dashboard/metabase/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/metabase/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/metabase/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/metabase/models.py](ingestion/src/metadata/ingestion/source/dashboard/metabase/models.py)
- [ingestion/src/metadata/ingestion/source/dashboard/microstrategy/helpers.py](ingestion/src/metadata/ingestion/source/dashboard/microstrategy/helpers.py)
- [ingestion/src/metadata/ingestion/source/dashboard/microstrategy/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/microstrategy/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/mode/client.py](ingestion/src/metadata/ingestion/source/dashboard/mode/client.py)
- [ingestion/src/metadata/ingestion/source/dashboard/mode/connection.py](ingestion/src/metadata/ingestion/source/dashboard/mode/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/mode/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/mode/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/connection.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/constants.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/constants.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/databricks_parser.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/databricks_parser.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/models.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/models.py)
- [ingestion/src/metadata/ingestion/source/dashboard/powerbi/workspace_state.py](ingestion/src/metadata/ingestion/source/dashboard/powerbi/workspace_state.py)
- [ingestion/src/metadata/ingestion/source/dashboard/quicksight/connection.py](ingestion/src/metadata/ingestion/source/dashboard/quicksight/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/quicksight/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/quicksight/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/quicksight/models.py](ingestion/src/metadata/ingestion/source/dashboard/quicksight/models.py)
- [ingestion/src/metadata/ingestion/source/dashboard/redash/connection.py](ingestion/src/metadata/ingestion/source/dashboard/redash/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/redash/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/redash/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/superset/api_source.py](ingestion/src/metadata/ingestion/source/dashboard/superset/api_source.py)
- [ingestion/src/metadata/ingestion/source/dashboard/superset/client.py](ingestion/src/metadata/ingestion/source/dashboard/superset/client.py)
- [ingestion/src/metadata/ingestion/source/dashboard/superset/db_source.py](ingestion/src/metadata/ingestion/source/dashboard/superset/db_source.py)
- [ingestion/src/metadata/ingestion/source/dashboard/superset/mixin.py](ingestion/src/metadata/ingestion/source/dashboard/superset/mixin.py)
- [ingestion/src/metadata/ingestion/source/dashboard/superset/models.py](ingestion/src/metadata/ingestion/source/dashboard/superset/models.py)
- [ingestion/src/metadata/ingestion/source/dashboard/superset/queries.py](ingestion/src/metadata/ingestion/source/dashboard/superset/queries.py)
- [ingestion/src/metadata/ingestion/source/dashboard/superset/utils.py](ingestion/src/metadata/ingestion/source/dashboard/superset/utils.py)
- [ingestion/src/metadata/ingestion/source/dashboard/tableau/client.py](ingestion/src/metadata/ingestion/source/dashboard/tableau/client.py)
- [ingestion/src/metadata/ingestion/source/dashboard/tableau/connection.py](ingestion/src/metadata/ingestion/source/dashboard/tableau/connection.py)
- [ingestion/src/metadata/ingestion/source/dashboard/tableau/metadata.py](ingestion/src/metadata/ingestion/source/dashboard/tableau/metadata.py)
- [ingestion/src/metadata/ingestion/source/dashboard/tableau/models.py](ingestion/src/metadata/ingestion/source/dashboard/tableau/models.py)
- [ingestion/src/metadata/ingestion/source/dashboard/tableau/queries.py](ingestion/src/metadata/ingestion/source/dashboard/tableau/queries.py)
- [ingestion/src/metadata/ingestion/source/database/column_helpers.py](ingestion/src/metadata/ingestion/source/database/column_helpers.py)
- [ingestion/src/metadata/ingestion/source/metadata/atlas/client.py](ingestion/src/metadata/ingestion/source/metadata/atlas/client.py)
- [ingestion/src/metadata/readers/file/base.py](ingestion/src/metadata/readers/file/base.py)
- [ingestion/src/metadata/readers/file/config_source_factory.py](ingestion/src/metadata/readers/file/config_source_factory.py)
- [ingestion/src/metadata/readers/file/local.py](ingestion/src/metadata/readers/file/local.py)
- [ingestion/src/metadata/utils/fqn.py](ingestion/src/metadata/utils/fqn.py)
- [ingestion/src/metadata/utils/s3_utils.py](ingestion/src/metadata/utils/s3_utils.py)
- [ingestion/src/metadata/utils/source_hash.py](ingestion/src/metadata/utils/source_hash.py)
- [ingestion/tests/unit/models/test_custom_basemodel_validation.py](ingestion/tests/unit/models/test_custom_basemodel_validation.py)
- [ingestion/tests/unit/models/test_custom_pydantic.py](ingestion/tests/unit/models/test_custom_pydantic.py)
- [ingestion/tests/unit/test_fqn.py](ingestion/tests/unit/test_fqn.py)
- [ingestion/tests/unit/test_powerbi_filter_query.py](ingestion/tests/unit/test_powerbi_filter_query.py)
- [ingestion/tests/unit/test_powerbi_table_measures.py](ingestion/tests/unit/test_powerbi_table_measures.py)
- [ingestion/tests/unit/test_sink_barrier.py](ingestion/tests/unit/test_sink_barrier.py)
- [ingestion/tests/unit/topology/dashboard/_test_superset.py](ingestion/tests/unit/topology/dashboard/_test_superset.py)
- [ingestion/tests/unit/topology/dashboard/test_looker.py](ingestion/tests/unit/topology/dashboard/test_looker.py)
- [ingestion/tests/unit/topology/dashboard/test_looker_extends_lineage.py](ingestion/tests/unit/topology/dashboard/test_looker_extends_lineage.py)
- [ingestion/tests/unit/topology/dashboard/test_looker_local_repo.py](ingestion/tests/unit/topology/dashboard/test_looker_local_repo.py)
- [ingestion/tests/unit/topology/dashboard/test_looker_multi_repo.py](ingestion/tests/unit/topology/dashboard/test_looker_multi_repo.py)
- [ingestion/tests/unit/topology/dashboard/test_metabase.py](ingestion/tests/unit/topology/dashboard/test_metabase.py)
- [ingestion/tests/unit/topology/dashboard/test_powerbi.py](ingestion/tests/unit/topology/dashboard/test_powerbi.py)
- [ingestion/tests/unit/topology/dashboard/test_powerbi_resilience.py](ingestion/tests/unit/topology/dashboard/test_powerbi_resilience.py)
- [ingestion/tests/unit/topology/dashboard/test_powerbi_workspace_state.py](ingestion/tests/unit/topology/dashboard/test_powerbi_workspace_state.py)
- [ingestion/tests/unit/topology/dashboard/test_quicksight.py](ingestion/tests/unit/topology/dashboard/test_quicksight.py)
- [ingestion/tests/unit/topology/dashboard/test_tableau.py](ingestion/tests/unit/topology/dashboard/test_tableau.py)
- [ingestion/tests/unit/topology/dashboard/test_tableau_client.py](ingestion/tests/unit/topology/dashboard/test_tableau_client.py)
- [ingestion/tests/unit/topology/test_runner.py](ingestion/tests/unit/topology/test_runner.py)
- [ingestion/tests/unit/utils/test_source_hash.py](ingestion/tests/unit/utils/test_source_hash.py)
- [openmetadata-service/src/main/resources/json/data/testConnections/dashboard/mode.json](openmetadata-service/src/main/resources/json/data/testConnections/dashboard/mode.json)
- [openmetadata-service/src/main/resources/json/data/testConnections/dashboard/tableau.json](openmetadata-service/src/main/resources/json/data/testConnections/dashboard/tableau.json)
- [openmetadata-spec/src/main/antlr4/org/openmetadata/schema/Fqn.g4](openmetadata-spec/src/main/antlr4/org/openmetadata/schema/Fqn.g4)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/dashboard/metabaseConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/dashboard/metabaseConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/dashboard/modeConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/dashboard/modeConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/dashboard/tableauConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/dashboard/tableauConnection.json)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Dashboard/Mode.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Dashboard/Mode.md)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/dashboard/metabaseConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/dashboard/metabaseConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/dashboard/tableauConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/dashboard/tableauConnection.ts)

</details>



## Purpose and Scope

This document describes the dashboard and BI connector implementations in OpenMetadata's ingestion framework. Dashboard connectors extract metadata from business intelligence platforms including dashboards, reports, charts, and data models. They also establish lineage relationships by parsing queries and expressions embedded in these tools.

For the base ingestion framework architecture, see [Ingestion Architecture and Core Framework](3.1). For database connectors, see [Database Connectors](3.2).

---

## Dashboard Connector Architecture

Dashboard connectors extend the abstract `DashboardServiceSource` base class and follow a topology-driven pattern. The extraction process involves:

1.  **Authentication** - Establishing API connections using service-specific credentials.
2.  **Workspace/Project Enumeration** - Listing organizational containers (workspaces, folders, projects).
3.  **Entity Extraction** - Fetching dashboards, reports, charts, and data models.
4.  **Lineage Parsing** - Extracting SQL queries and proprietary expressions (like PowerBI M language or Tableau Custom SQL) to determine upstream data dependencies.

### High-Level Flow

```mermaid
graph TB
    subgraph "Configuration"
        CONFIG["WorkflowSource"]
        CONN_CONFIG["PowerBIConnection<br/>TableauConnection"]
    end
    
    subgraph "Client Layer"
        API_CLIENT["PowerBiApiClient<br/>TableauClient<br/>Looker40SDK"]
        AUTH["MSAL Authentication<br/>PAT / OAuth"]
        REST["TrackedREST<br/>Pagination Handling"]
    end
    
    subgraph "Source Layer"
        SOURCE["PowerbiSource<br/>TableauSource<br/>LookerSource<br/>extends DashboardServiceSource"]
        PREPARE["prepare()<br/>Fetch workspaces<br/>datasources"]
        YIELD["yield_dashboard()<br/>yield_dashboard_chart()<br/>yield_datamodel()"]
    end
    
    subgraph "Expression Parsing"
        SNOWFLAKE_PARSER["_parse_snowflake_source()"]
        REDSHIFT_PARSER["_parse_redshift_source()"]
        DATABRICKS_PARSER["parse_databricks_native_query_source()"]
        LINEAGE_PARSER["LineageParser<br/>SQL parsing"]
    end
    
    subgraph "Models"
        PYDANTIC["PowerBIDashboard<br/>TableauDashboard<br/>Dataset<br/>DataSource"]
        OM_MODELS["CreateDashboardRequest<br/>CreateChartRequest<br/>CreateDashboardDataModelRequest"]
    end
    
    subgraph "API Output"
        OMETA["OpenMetadata API<br/>POST /api/v1/dashboards<br/>POST /api/v1/charts"]
    end
    
    CONFIG --> CONN_CONFIG
    CONN_CONFIG --> API_CLIENT
    API_CLIENT --> AUTH
    API_CLIENT --> REST
    
    SOURCE --> API_CLIENT
    SOURCE --> PREPARE
    PREPARE --> YIELD
    
    YIELD --> SNOWFLAKE_PARSER
    YIELD --> REDSHIFT_PARSER
    YIELD --> DATABRICKS_PARSER
    YIELD --> LINEAGE_PARSER
    
    SNOWFLAKE_PARSER --> PYDANTIC
    API_CLIENT --> PYDANTIC
    PYDANTIC --> OM_MODELS
    OM_MODELS --> OMETA
```

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:131-145](), [ingestion/src/metadata/ingestion/source/dashboard/dashboard_service.py:98-130]()

---

## PowerBI Connector

The PowerBI connector supports both Admin and Organization APIs, with specialized parsers for extracting lineage from PowerBI's proprietary M language expressions.

### PowerBiApiClient - Authentication and API Communication

The `PowerBiApiClient` handles interactions with Microsoft's PowerBI REST API, including MSAL-based authentication and paginated data fetching.

#### Authentication Flow

```mermaid
graph TB
    subgraph "msal.ConfidentialClientApplication"
        MSAL["acquire_token_silent()<br/>Token cache check"]
        NEW_TOKEN["acquire_token_for_client()<br/>New token generation"]
    end
    
    subgraph "PowerBiApiClient"
        GET_AUTH["get_auth_token()"]
        RETRY["AUTH_TOKEN_MAX_RETRIES = 5<br/>AUTH_TOKEN_RETRY_WAIT = 120s"]
    end
    
    subgraph "TrackedREST"
        REST_CLIENT["TrackedREST<br/>base_url = api.powerbi.com"]
        AUTH_HEADER["Authorization: Bearer {token}"]
    end
    
    GET_AUTH --> MSAL
    MSAL -->|"Token exists"| RETURN["Return cached token"]
    MSAL -->|"No token"| NEW_TOKEN
    NEW_TOKEN -->|"Success"| RETURN
    NEW_TOKEN -->|"Failure"| RETRY
    RETRY -->|"Retry after 120s"| NEW_TOKEN
    
    RETURN --> REST_CLIENT
    REST_CLIENT --> AUTH_HEADER
```

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py:68-93](), [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py:95-158]()

The authentication process uses the Microsoft Authentication Library (MSAL) with a retry mechanism:
- **Token Cache**: Checks for valid tokens using `acquire_token_silent()` [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py:137-158]().
- **New Token Generation**: Falls back to `acquire_token_for_client()` if cache miss [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py:115-135]().
- **Retry Logic**: Implements 5 retries with 120-second waits for transient failures [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py:60-63]().

#### Workspace Scanning - Admin vs Organization APIs

PowerBI offers two API modes depending on permissions:

| Feature | Admin APIs | Organization APIs |
|---------|-----------|------------------|
| Permission Required | Tenant administrator | Workspace contributor |
| Workspace Scan | Bulk scan via `initiate_workspace_scan()` | Individual workspace queries |
| Configuration | `useAdminApis: true` | `useAdminApis: false` |

**Admin API Workflow:**
The Admin API approach allows for more efficient scanning of workspaces across the entire tenant [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py:165-172]().

---

### PowerbiSource - Metadata Extraction

The `PowerbiSource` class orchestrates metadata extraction and transformation into OpenMetadata entities.

#### Entity Type Mapping

| PowerBI Entity | OpenMetadata Entity | Implementation Detail |
| :--- | :--- | :--- |
| `PowerBIDashboard` | `Dashboard` | [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:423-491]() |
| `PowerBIReport` | `Dashboard` (type: Report) | [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:493-540]() |
| `Dataset` | `DashboardDataModel` | [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:692-763]() |
| `Tile` | `Chart` | [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:330-421]() |

#### Data Model Column Structure

PowerBI data models have a hierarchical column structure. Measures (DAX formulas) are represented as columns with special data types [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:542-597]().

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/powerbi/models.py:109-151](), [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:542-597]()

---

### Expression Parsing and Lineage Extraction

PowerBI stores data source connections in the M language. The connector includes specialized parsers to extract table lineage from these expressions.

#### Databricks Expression Parsing

Databricks expressions are parsed using `parse_databricks_native_query_source` which extracts catalog information, database parameters, and SQL queries [ingestion/src/metadata/ingestion/source/dashboard/powerbi/databricks_parser.py:1-154]().

```mermaid
graph TB
    EXPR["M Expression"]
    REGEX["NATIVE_QUERY_PARSER_EXPRESSION<br/>Extract catalog info, parameters, query"]
    
    CATALOG["Extract Catalog from<br/>[Catalog=?, Database=null]"]
    DATABASE["Extract Database from<br/>{[Name=?, Kind='Database']}"]
    QUERY["Extract query string"]
    
    RESOLVE["resolve_database()<br/>Check if literal or parameter"]
    
    SQL_PARSE["LineageParser(query)<br/>Extract source tables"]
    
    COMBINE["Combine database + schema + table"]
    
    EXPR --> REGEX
    REGEX --> CATALOG
    REGEX --> DATABASE
    REGEX --> QUERY
    
    DATABASE --> RESOLVE
    QUERY --> SQL_PARSE
    SQL_PARSE --> COMBINE
```

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/powerbi/databricks_parser.py:1-154](), [ingestion/tests/unit/topology/dashboard/test_powerbi.py:102-130]()

---

## Tableau Connector

The Tableau connector uses the `TableauClient` to interact with the Tableau Server REST API and Metadata API (GraphQL).

### Metadata Extraction and Lineage

The `TableauSource` fetches workbooks, dashboards, and datasources [ingestion/src/metadata/ingestion/source/dashboard/tableau/metadata.py:134-148]().

#### Custom SQL Lineage

Tableau often uses "Custom SQL" for datasources. The connector fetches these via GraphQL queries to establish lineage.

```mermaid
sequenceDiagram
    participant Source as TableauSource
    participant Client as TableauClient
    participant GQL as Tableau Metadata API
    
    Source->>Client: get_datasources(workbook_id)
    Client->>GQL: Execute TABLEAU_DATASOURCES_QUERY
    GQL-->>Client: Return DataSource nodes with upstreamTables
    Client->>GQL: Execute TALEAU_GET_CUSTOM_SQL_QUERY
    GQL-->>Client: Return CustomSQLTable (query + downstream)
    Source->>Source: LineageParser(custom_sql_query)
```

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/tableau/metadata.py:142-147](), [ingestion/src/metadata/ingestion/source/dashboard/tableau/models.py:97-105]()

---

## Looker Connector

The Looker connector supports extracting metadata from dashboards, explores (data models), and views.

### Lineage via LookML

Looker lineage is often derived from LookML views and explores. The connector can clone a LookML repository to parse `.lkml` files for deeper lineage.

- **Explores**: Mapped to `DashboardDataModel` [ingestion/src/metadata/ingestion/source/dashboard/looker/metadata.py:67-70]().
- **Derived Tables**: The connector uses regex `DERIVED_REFERENCES` to find references in SQL queries within LookML [ingestion/src/metadata/ingestion/source/dashboard/looker/metadata.py:143-144]().

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/looker/metadata.py:185-207](), [ingestion/src/metadata/ingestion/source/dashboard/looker/models.py:123-125]()

---

## Superset Connector

The Superset connector can ingest metadata via API or by connecting directly to the Superset backend database (`SupersetDBSource`) [ingestion/src/metadata/ingestion/source/dashboard/superset/db_source.py:72-79]().

### DB Source Workflow

1.  **Prepare**: Fetch all charts from the Superset metadata database [ingestion/src/metadata/ingestion/source/dashboard/superset/db_source.py:81-98]().
2.  **Dashboard Extraction**: List dashboards and their linked charts [ingestion/src/metadata/ingestion/source/dashboard/superset/db_source.py:111-122]().
3.  **Lineage**: Extract lineage by parsing the SQL queries associated with charts or datasets [ingestion/src/metadata/ingestion/source/dashboard/superset/mixin.py:163-182]().

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/superset/db_source.py:72-122](), [ingestion/src/metadata/ingestion/source/dashboard/superset/mixin.py:67-161]()

---

## Summary of Key Classes

| Class | Responsibility | Source |
| :--- | :--- | :--- |
| `DashboardServiceSource` | Base class defining the dashboard ingestion topology. | [ingestion/src/metadata/ingestion/source/dashboard/dashboard_service.py:107-130]() |
| `PowerBiApiClient` | Manages PowerBI API authentication and requests. | [ingestion/src/metadata/ingestion/source/dashboard/powerbi/client.py:68-93]() |
| `TableauSource` | Main Tableau connector implementation. | [ingestion/src/metadata/ingestion/source/dashboard/tableau/metadata.py:104-132]() |
| `LookerSource` | Main Looker connector implementation using Looker SDK. | [ingestion/src/metadata/ingestion/source/dashboard/looker/metadata.py:185-207]() |
| `SupersetDBSource` | Superset connector using direct DB access. | [ingestion/src/metadata/ingestion/source/dashboard/superset/db_source.py:72-79]() |

**Sources:** [ingestion/src/metadata/ingestion/source/dashboard/dashboard_service.py:98-185](), [ingestion/src/metadata/ingestion/source/dashboard/powerbi/metadata.py:131-145]()

---

# Page: Docker Build System and Deployment

# Docker Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-for-docker-build-and-push/action.yml](.github/actions/prepare-for-docker-build-and-push/action.yml)
- [.github/actions/setup-openmetadata-test-environment/action.yml](.github/actions/setup-openmetadata-test-environment/action.yml)
- [.github/workflows/airflow-apis-tests.yml](.github/workflows/airflow-apis-tests.yml)
- [.github/workflows/docker-openmetadata-db.yml](.github/workflows/docker-openmetadata-db.yml)
- [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](.github/workflows/docker-openmetadata-ingestion-base-slim.yml)
- [.github/workflows/docker-openmetadata-ingestion-base.yml](.github/workflows/docker-openmetadata-ingestion-base.yml)
- [.github/workflows/docker-openmetadata-ingestion.yml](.github/workflows/docker-openmetadata-ingestion.yml)
- [.github/workflows/docker-openmetadata-postgres.yml](.github/workflows/docker-openmetadata-postgres.yml)
- [.github/workflows/docker-openmetadata-server.yml](.github/workflows/docker-openmetadata-server.yml)
- [.github/workflows/py-sonarcloud-nightly.yml](.github/workflows/py-sonarcloud-nightly.yml)
- [.github/workflows/python-packages-publish.yml](.github/workflows/python-packages-publish.yml)
- [.github/workflows/ui-checkstyle.yml](.github/workflows/ui-checkstyle.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/docker-compose-quickstart/Dockerfile](docker/docker-compose-quickstart/Dockerfile)
- [docker/openmetadata-start.sh](docker/openmetadata-start.sh)
- [ingestion/.basedpyright/baseline.json](ingestion/.basedpyright/baseline.json)
- [ingestion/Dockerfile](ingestion/Dockerfile)
- [ingestion/Dockerfile.ci](ingestion/Dockerfile.ci)
- [ingestion/Makefile](ingestion/Makefile)
- [ingestion/README.md](ingestion/README.md)
- [ingestion/airflow-constraints-3.2.1.txt](ingestion/airflow-constraints-3.2.1.txt)
- [ingestion/noxfile.py](ingestion/noxfile.py)
- [ingestion/operators/docker/Dockerfile](ingestion/operators/docker/Dockerfile)
- [ingestion/operators/docker/Dockerfile.ci](ingestion/operators/docker/Dockerfile.ci)
- [ingestion/pyproject.toml](ingestion/pyproject.toml)
- [ingestion/setup.py](ingestion/setup.py)
- [ingestion/sonar-project.properties](ingestion/sonar-project.properties)
- [ingestion/src/airflow_provider_openmetadata/lineage/operator.py](ingestion/src/airflow_provider_openmetadata/lineage/operator.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py)
- [ingestion/src/metadata/readers/dataframe/avro.py](ingestion/src/metadata/readers/dataframe/avro.py)
- [ingestion/src/metadata/readers/dataframe/mf4.py](ingestion/src/metadata/readers/dataframe/mf4.py)
- [ingestion/tests/unit/airflow/test_airflow_metadata.py](ingestion/tests/unit/airflow/test_airflow_metadata.py)
- [ingestion/tests/unit/test_mf4_reader.py](ingestion/tests/unit/test_mf4_reader.py)
- [ingestion/tests/unit/topology/pipeline/test_airflow.py](ingestion/tests/unit/topology/pipeline/test_airflow.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py](openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py)
- [openmetadata-airflow-apis/pyproject.toml](openmetadata-airflow-apis/pyproject.toml)
- [scripts/check_prerequisites.sh](scripts/check_prerequisites.sh)
- [scripts/update_version.py](scripts/update_version.py)

</details>



This document describes the Docker build system for the OpenMetadata ingestion framework and server components. It covers Dockerfile configurations, dependency management via `setup.py`, multi-stage builds, and the use of build arguments like `INGESTION_DEPENDENCY` to create optimized images for various deployment scenarios.

**Scope**: This page focuses on the construction and architecture of Docker images. For orchestration details, see [Airflow Integration](#3.5). For automated build pipelines, see [CI/CD Workflows](#5.2).

---

## Docker Image Architecture

OpenMetadata provides several Dockerfiles tailored for different environments, ranging from production-ready Airflow images to lightweight DockerOperator containers and Alpine-based server images.

### Image Types and Purpose

The following diagram maps the high-level image categories to their specific Dockerfile implementations and base images.

**Image Hierarchy and Source Mapping**

```mermaid
graph TB
    subgraph "Ingestion Images (Python/Airflow)"
        PROD_AIRFLOW["ingestion/Dockerfile<br/>Production Airflow Image<br/>Base: apache/airflow:3.2.1-python3.10"]
        CI_AIRFLOW["ingestion/Dockerfile.ci<br/>CI/CD Airflow Image<br/>Source-based install"]
        PROD_OPERATOR["ingestion/operators/docker/Dockerfile<br/>DockerOperator Image<br/>Base: python:3.10-bookworm"]
        CI_OPERATOR["ingestion/operators/docker/Dockerfile.ci<br/>DockerOperator CI Image"]
    end
    
    subgraph "Server Images (Java/Alpine)"
        QUICKSTART["docker/docker-compose-quickstart/Dockerfile<br/>QuickStart Server<br/>Base: alpine:3"]
        DEV["docker/development/Dockerfile<br/>Development Server<br/>Base: alpine:3"]
    end
    
    subgraph "Key Build Arguments"
        ARG_DEP["INGESTION_DEPENDENCY<br/>Plugin selection<br/>(all | slim | specific)"]
        ARG_VER["RI_VERSION<br/>Release version<br/>(e.g., 1.12.0.0.dev0)"]
    end
    
    ARG_DEP --> PROD_AIRFLOW
    ARG_DEP --> CI_AIRFLOW
    ARG_DEP --> PROD_OPERATOR
    ARG_DEP --> CI_OPERATOR
    
    ARG_VER --> PROD_AIRFLOW
    ARG_VER --> PROD_OPERATOR
    ARG_VER --> QUICKSTART
```

**Sources**: [ingestion/Dockerfile:1-110](), [ingestion/Dockerfile.ci:1-139](), [ingestion/operators/docker/Dockerfile:1-119](), [docker/docker-compose-quickstart/Dockerfile:12-49](), [docker/development/Dockerfile:1-39]()

---

## Dependency Management via setup.py

The ingestion framework uses a modular plugin architecture defined in `ingestion/setup.py`. This allows the Docker build system to install only the necessary dependencies for specific connectors, reducing image size and attack surface.

### Plugin and Extra Structure

The `setup.py` file organizes dependencies into `base_requirements` and a large `plugins` dictionary.

**Code Entity Space: Dependency Mapping**

```mermaid
graph LR
    subgraph "ingestion/setup.py"
        BASE["base_requirements<br/>Core dependencies<br/>(pydantic, sqlalchemy, etc.)"]
        VERSIONS["VERSIONS<br/>Pinned versions for<br/>shared packages"]
        COMMONS["COMMONS<br/>Shared plugin groups<br/>(datalake, kafka, etc.)"]
        PLUGINS["plugins<br/>60+ connector extras<br/>(snowflake, bigquery, etc.)"]
    end
    
    subgraph "Aggregated Docker Extras"
        ALL["'all'<br/>Most connectors<br/>(filtered)"]
        SLIM["'slim'<br/>Core connectors<br/>(reduced footprint)"]
    end
    
    BASE --> ALL
    PLUGINS --> ALL
    ALL --> SLIM
```

**Key Definitions**:
*   **`base_requirements`**: Essential libraries for the framework, including `pydantic`, `sqlalchemy`, and `boto3` [ingestion/setup.py:139-182]().
*   **`plugins`**: Dictionary mapping connector names (e.g., `snowflake`, `powerbi`) to their specific Python package requirements [ingestion/setup.py:184-391]().
*   **`COMMONS`**: Groups of dependencies shared across similar connectors, such as `datalake` which includes `s3fs`, `gcsfs`, and `pandas` [ingestion/setup.py:82-116]().

**Sources**: [ingestion/setup.py:21-182](), [ingestion/setup.py:184-391]()

---

## The INGESTION_DEPENDENCY Build Argument

The `INGESTION_DEPENDENCY` argument is the primary mechanism for customizing images. It is passed to the `pip install` command during the build process.

### Build Logic in Dockerfiles

In production images, the argument is used to install the package from PyPI with specific extras:
[ingestion/Dockerfile:83-98]()
```dockerfile
ARG INGESTION_DEPENDENCY="all"
RUN pip install "openmetadata-ingestion[${INGESTION_DEPENDENCY}]~=${RI_VERSION}"
```

In CI images, it is used for an editable or local source installation:
[ingestion/Dockerfile.ci:121-123]()
```dockerfile
ARG INGESTION_DEPENDENCY="all"
RUN pip install ".[${INGESTION_DEPENDENCY}]"
```

### Common Build Targets

| Argument Value | Resulting Capabilities |
| :--- | :--- |
| `all` | Installs most connectors defined in `setup.py` [ingestion/setup.py:541-554](). |
| `slim` | A subset of `all`, excluding heavy dependencies like `deltalake` or `sklearn` [ingestion/setup.py:556-571](). |
| `snowflake,mysql` | Custom image containing only the specified connectors. |
| `test` | Includes unit and integration test dependencies [ingestion/setup.py:461-482](). |

**Sources**: [ingestion/Dockerfile:83-98](), [ingestion/Dockerfile.ci:121-123](), [ingestion/setup.py:541-571]()

---

## Multi-Architecture and System Dependencies

The ingestion images support both `x86_64` and `arm64` architectures. Because many database drivers require C-extensions or specific system binaries, the Dockerfiles include complex conditional logic.

### System Layer Construction

```mermaid
graph TB
    subgraph "System Prep"
        APT["apt-get install<br/>(gcc, libpq-dev, unixodbc, etc.)"]
        ODBC["msodbcsql18<br/>Accept EULA"]
    end
    
    subgraph "Arch-Specific Logic"
        CHECK_ARCH{"uname -m"}
        ORACLE_X86["Oracle Instant Client<br/>19.17 (x64)"]
        ORACLE_ARM["Oracle Instant Client<br/>19.10 (arm64)"]
        DB2_X86["IBM iAccess Driver<br/>(x86_64 only)"]
    end
    
    APT --> ODBC
    ODBC --> CHECK_ARCH
    CHECK_ARCH -->|"x86_64"| ORACLE_X86
    CHECK_ARCH -->|"aarch64"| ORACLE_ARM
    CHECK_ARCH -->|"x86_64"| DB2_X86
```

**Key System Components**:
*   **ODBC Drivers**: Pinned versions of `unixodbc` and `odbcinst` (2.3.11-2+deb12u1) ensure compatibility across different database connectors [ingestion/Dockerfile:35-40]().
*   **Oracle Instant Client**: The build script detects the architecture and downloads the appropriate ZIP file to `/instantclient`, setting `LD_LIBRARY_PATH` accordingly [ingestion/Dockerfile:52-61]().
*   **IBM DB2**: The `ibm-iaccess` driver is only installed on `x86_64` architectures, mirrored on `cdn.getcollate.io` for build reliability [ingestion/Dockerfile:68-74]().

**Sources**: [ingestion/Dockerfile:8-75](), [ingestion/Dockerfile.ci:8-75](), [ingestion/operators/docker/Dockerfile:6-77]()

---

## Build Sequence and Optimization

OpenMetadata employs several techniques to ensure images are reliable and as small as possible.

### Critical Build Steps

1.  **Setuptools Pinning**: `setuptools` is pinned to `<81` because newer versions removed `pkg_resources`, which is still required by legacy drivers like `cx_Oracle` [ingestion/Dockerfile:92-94]().
2.  **cx_Oracle Installation**: Installed with `--no-build-isolation` to ensure it respects the pinned `setuptools` [ingestion/Dockerfile:96]().
3.  **Managed APIs**: The `openmetadata-managed-apis` package is installed with specific Airflow constraints (3.2.1) [ingestion/Dockerfile:97]().
4.  **Provider Cleanup**: To reduce bloat, the build uninstalls all Airflow providers except for a core set (docker, http, cncf, fab, common, standard) [ingestion/Dockerfile:114]().
5.  **Psycopg2 Fix**: The `psycopg2-binary` is replaced with `psycopg2` (source build) to avoid architecture-specific authentication errors during Airflow connection [ingestion/Dockerfile:118-119]().

### Multi-Stage Server Build

The server images (used for `openmetadata-server`) utilize multi-stage builds to keep the final runtime image clean.

[docker/docker-compose-quickstart/Dockerfile:12-49]()
*   **Stage 1 (build)**: Uses Alpine to download and extract the OpenMetadata release tarball [docker/docker-compose-quickstart/Dockerfile:13-20]().
*   **Stage 2 (final)**: Copies the extracted directory to a fresh Alpine image, installs `openjdk21-jre`, and sets up the `openmetadata` user [docker/docker-compose-quickstart/Dockerfile:23-44]().

**Sources**: [ingestion/Dockerfile:92-123](), [docker/docker-compose-quickstart/Dockerfile:12-49](), [docker/development/Dockerfile:12-39]()

---

## Deployment and Customization

Users can create customized ingestion images using the `Makefile` or direct `docker build` commands.

### Build Examples

*   **Local Dev Operator**: `make build-ingestion-base-local` builds an operator image using local source code [Makefile:135-138]().
*   **Slim Operator**: `make build-ingestion-base-slim-local` builds the same but with `INGESTION_DEPENDENCY=slim` [Makefile:140-143]().

### Image Entrypoints

*   **Ingestion (Airflow)**: The entrypoint is typically managed by the Airflow base image, but OpenMetadata adds a `migration` step to ensure the Airflow database is ready [ingestion/Dockerfile:123]().
*   **Server**: Uses `docker/openmetadata-start.sh` which executes the Java application with the provided YAML configuration [docker/openmetadata-start.sh:29-31]().

**Sources**: [Makefile:135-143](), [ingestion/Dockerfile:123](), [docker/openmetadata-start.sh:29-31]()

---

# Page: Airflow Integration

# Airflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-openmetadata-test-environment/action.yml](.github/actions/setup-openmetadata-test-environment/action.yml)
- [.gitignore](.gitignore)
- [docs/streamable-logs.md](docs/streamable-logs.md)
- [ingestion/.basedpyright/baseline.json](ingestion/.basedpyright/baseline.json)
- [ingestion/Dockerfile](ingestion/Dockerfile)
- [ingestion/Dockerfile.ci](ingestion/Dockerfile.ci)
- [ingestion/Makefile](ingestion/Makefile)
- [ingestion/airflow-constraints-3.2.1.txt](ingestion/airflow-constraints-3.2.1.txt)
- [ingestion/noxfile.py](ingestion/noxfile.py)
- [ingestion/operators/docker/Dockerfile](ingestion/operators/docker/Dockerfile)
- [ingestion/operators/docker/Dockerfile.ci](ingestion/operators/docker/Dockerfile.ci)
- [ingestion/pyproject.toml](ingestion/pyproject.toml)
- [ingestion/setup.py](ingestion/setup.py)
- [ingestion/src/airflow_provider_openmetadata/lineage/operator.py](ingestion/src/airflow_provider_openmetadata/lineage/operator.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py)
- [ingestion/src/metadata/profiler/source/database/base/profiler_resolver.py](ingestion/src/metadata/profiler/source/database/base/profiler_resolver.py)
- [ingestion/src/metadata/profiler/source/profiler_source_interface.py](ingestion/src/metadata/profiler/source/profiler_source_interface.py)
- [ingestion/src/metadata/readers/dataframe/avro.py](ingestion/src/metadata/readers/dataframe/avro.py)
- [ingestion/src/metadata/readers/dataframe/mf4.py](ingestion/src/metadata/readers/dataframe/mf4.py)
- [ingestion/tests/unit/airflow/test_airflow_metadata.py](ingestion/tests/unit/airflow/test_airflow_metadata.py)
- [ingestion/tests/unit/test_mf4_reader.py](ingestion/tests/unit/test_mf4_reader.py)
- [ingestion/tests/unit/topology/pipeline/test_airflow.py](ingestion/tests/unit/topology/pipeline/test_airflow.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py](openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py)
- [openmetadata-airflow-apis/pyproject.toml](openmetadata-airflow-apis/pyproject.toml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/Repository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/Repository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/automations/WorkflowResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/automations/WorkflowResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineResource.java)
- [openmetadata-service/src/main/resources/json/data/policy/IngestionBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/IngestionBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/LineageBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/LineageBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/ProfilerBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/ProfilerBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/QualityBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/QualityBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/UsageBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/UsageBotPolicy.json)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/IngestionPipelineRepositoryTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/IngestionPipelineRepositoryTest.java)
- [openmetadata-spec/src/main/resources/json/schema/api/services/ingestionPipelines/createIngestionPipeline.json](openmetadata-spec/src/main/resources/json/schema/api/services/ingestionPipelines/createIngestionPipeline.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/ingestionPipelines/ingestionPipeline.json](openmetadata-spec/src/main/resources/json/schema/entity/services/ingestionPipelines/ingestionPipeline.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/engine/nativeEngineConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/engine/nativeEngineConfig.json)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardBody/TestCaseFeed/TestCaseFeed.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardBody/TestCaseFeed/TestCaseFeed.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.test.tsx)

</details>



## Purpose and Scope

This document covers OpenMetadata's integration with Apache Airflow for orchestrating metadata ingestion workflows. The integration provides:

1.  **openmetadata-managed-apis**: A Flask-based REST API package that runs as an Airflow plugin to dynamically create and manage DAGs for ingestion workflows.
2.  **OpenMetadataHook & Lineage**: Tools within the ingestion framework and provider package to connect to OpenMetadata and extract lineage from Airflow DAGs.
3.  **AirflowSource**: A specialized connector to extract pipeline metadata, task statuses, and lineage directly from the Airflow metadata database.
4.  **Multi-Version Support**: Implementation logic to handle both Airflow 2.x and Airflow 3.x architectures, including schema detection for `dag_run` and `task_instance` tables.

---

## Architecture Overview

The integration bridges the OpenMetadata Server and Airflow via REST APIs and direct database access for metadata extraction.

**Airflow Integration Components**

```mermaid
graph TB
    subgraph "Airflow Environment"
        direction TB
        ["AirflowCore"] -- "Plugin" --> ["openmetadata-managed-apis"]
        ["AirflowDB"][( "Airflow Metadata DB" )]
    end
    
    subgraph "OpenMetadata Ingestion"
        direction TB
        ["AirflowSource"] -- "Uses" --> ["AirflowConnection"]
        ["AirflowSource"] -- "Parses" --> ["XLets"]
    end

    subgraph "OpenMetadata Server"
        ["IngestionPipelineRepository"] -- "Calls" --> ["PipelineServiceClient"]
        ["PipelineServiceClient"] -- "REST" --> ["openmetadata-managed-apis"]
    end

    ["AirflowSource"] -- "SQLAlchemy Session" --> ["AirflowDB"]
    ["AirflowSource"] -- "Push Metadata" --> ["IngestionPipelineRepository"]
```

**Sources**: [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:129-143](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:87-102](), [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py:192-205]()

---

## openmetadata-managed-apis Package

The `openmetadata-managed-apis` package (shipped via `openmetadata-managed-apis` and the `airflow` extra in `setup.py`) enables the OpenMetadata server to manage the lifecycle of ingestion DAGs.

### Deployment and Management
When a user schedules an ingestion in the UI, the server interacts with the Airflow instance:
1.  **Repository Logic**: `IngestionPipelineRepository` manages the `IngestionPipeline` entity and coordinates with the `PipelineServiceClientInterface` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:110-120]().
2.  **Plugin Routes**: The managed APIs package provides endpoints like `/deploy` and `/ip` (Ingestion Pipeline) to receive workflow configurations [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py:1-20]().
3.  **Docker Support**: For containerized environments, the `ingestion/operators/docker/Dockerfile` pre-installs `openmetadata-ingestion[airflow]` to ensure the environment can execute these managed workflows [ingestion/operators/docker/Dockerfile:109-112]().

**Sources**: [ingestion/setup.py:22-22](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:98-102](), [ingestion/operators/docker/Dockerfile:109-112]()

---

## Airflow Metadata Extraction

The `AirflowSource` is responsible for pulling pipeline metadata into OpenMetadata by querying the Airflow metadata database directly.

### Connection Handling
The `AirflowConnection` class handles the setup of SQLAlchemy sessions to the Airflow database [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:67-67](). It supports various database backends defined in the `AirflowConnection` schema.

### Metadata and Lineage Parsing
*   **Status Mapping**: Airflow task states are mapped to OpenMetadata `StatusType` using the `STATUS_MAP` [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:101-106]().
*   **Bulk Status Ingestion**: To optimize performance, task instances are queried in chunks defined by `_TASK_INSTANCE_RUN_ID_CHUNK_SIZE` [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:113-113]().
*   **Lineage (XLets)**: The source uses `get_xlets_from_dag` to parse `inlets` and `outlets` from Airflow tasks to establish lineage relationships [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:71-74]().

**Sources**: [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:101-113](), [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:129-143]()

---

## Airflow 3.x Compatibility

OpenMetadata 1.12+ introduces native support for Airflow 3.x, which features significant schema changes.

### Schema Detection Logic
The `AirflowSource` includes a dynamic check to identify the remote Airflow version by inspecting the database schema:
*   **Detection Mechanism**: It uses `sqlalchemy.inspect` to check the `dag_run` table. If `logical_date` is present but `execution_date` is absent, the instance is identified as Airflow 3.x [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:149-178]().
*   **Dependency Management**: The `Dockerfile` pins `apache-airflow:3.2.1` and installs specific providers like `apache-airflow-providers-fab` required for the Airflow 3.x Flask Blueprint compatibility [ingestion/Dockerfile:3-3](), [ingestion/Dockerfile:105-106]().

**Sources**: [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py:149-178](), [ingestion/Dockerfile:3-3](), [ingestion/Dockerfile:105-106]()

---

## Ingestion Pipeline Orchestration

The orchestration flow is managed through the `IngestionPipeline` entity in the Java backend.

### Key Components
*   **IngestionPipelineRepository**: Handles CRUD operations for pipelines and interacts with the `pipelineServiceClient` to deploy DAGs [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:87-98]().
*   **Log Storage**: Integrates with `LogStorageInterface` to fetch execution logs from S3 or other storage providers configured in Airflow [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:99-100]().
*   **Status Tracking**: Periodically updates `PipelineStatus` by calling the Airflow APIs [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:140-144]().

### Data Flow for Orchestration

```mermaid
graph LR
    subgraph "OpenMetadata Backend"
        ["IngestionPipelineResource"] -- "POST /deploy" --> ["IngestionPipelineRepository"]
        ["IngestionPipelineRepository"] -- "Uses" --> ["PipelineServiceClient"]
    end

    subgraph "Airflow Environment"
        ["PipelineServiceClient"] -- "HTTP" --> ["AirflowAPI"]
        ["AirflowAPI"] -- "Creates" --> ["DAG_Files"]
        ["AirflowScheduler"] -- "Executes" --> ["Ingestion_Workflow"]
    end

    ["Ingestion_Workflow"] -- "Callback" --> ["IngestionPipelineRepository"]
```

**Sources**: [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineResource.java:135-141](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:140-144]()

---

## Docker Build System for Airflow

OpenMetadata provides specialized Docker images to run the ingestion framework within Airflow environments.

*   **Base Image**: Uses `apache/airflow:3.2.1-python3.10` [ingestion/Dockerfile:3-3]().
*   **Driver Support**: Installs heavy dependencies like MSSQL ODBC (`msodbcsql18`), Oracle Instant Client, and IBM DB2 iAccess drivers to ensure connectors work out-of-the-box [ingestion/Dockerfile:45-45](), [ingestion/Dockerfile:57-58](), [ingestion/Dockerfile:68-74]().
*   **Managed APIs**: Explicitly installs `openmetadata-managed-apis` with constraints to match the Airflow version [ingestion/Dockerfile:97-97]().

**Sources**: [ingestion/Dockerfile:3-3](), [ingestion/Dockerfile:45-74](), [ingestion/Dockerfile:97-97]()

---

# Page: Data Profiler and Quality Validations

# Data Profiler and Quality Validations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/sql/migrations/native/1.3.1/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.3.1/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.3.1/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.3.1/postgres/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.4.0/mysql/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.4.0/mysql/postDataMigrationSQLScript.sql)
- [bootstrap/sql/migrations/native/1.4.0/postgres/postDataMigrationSQLScript.sql](bootstrap/sql/migrations/native/1.4.0/postgres/postDataMigrationSQLScript.sql)
- [ingestion/src/metadata/data_quality/interface/pandas/pandas_test_suite_interface.py](ingestion/src/metadata/data_quality/interface/pandas/pandas_test_suite_interface.py)
- [ingestion/src/metadata/data_quality/interface/sqlalchemy/sqa_test_suite_interface.py](ingestion/src/metadata/data_quality/interface/sqlalchemy/sqa_test_suite_interface.py)
- [ingestion/src/metadata/data_quality/interface/test_suite_interface.py](ingestion/src/metadata/data_quality/interface/test_suite_interface.py)
- [ingestion/src/metadata/data_quality/runner/base_test_suite_source.py](ingestion/src/metadata/data_quality/runner/base_test_suite_source.py)
- [ingestion/src/metadata/data_quality/validations/models.py](ingestion/src/metadata/data_quality/validations/models.py)
- [ingestion/src/metadata/data_quality/validations/runtime_param_setter/base_diff_params_setter.py](ingestion/src/metadata/data_quality/validations/runtime_param_setter/base_diff_params_setter.py)
- [ingestion/src/metadata/data_quality/validations/runtime_param_setter/param_setter_factory.py](ingestion/src/metadata/data_quality/validations/runtime_param_setter/param_setter_factory.py)
- [ingestion/src/metadata/data_quality/validations/runtime_param_setter/table_diff_params_setter.py](ingestion/src/metadata/data_quality/validations/runtime_param_setter/table_diff_params_setter.py)
- [ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py](ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py)
- [ingestion/src/metadata/ingestion/lineage/models.py](ingestion/src/metadata/ingestion/lineage/models.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/table_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/table_mixin.py)
- [ingestion/src/metadata/ingestion/ometa/models.py](ingestion/src/metadata/ingestion/ometa/models.py)
- [ingestion/src/metadata/ingestion/source/database/mssql/service_spec.py](ingestion/src/metadata/ingestion/source/database/mssql/service_spec.py)
- [ingestion/src/metadata/mixins/sqalchemy/sqa_mixin.py](ingestion/src/metadata/mixins/sqalchemy/sqa_mixin.py)
- [ingestion/src/metadata/profiler/interface/pandas/profiler_interface.py](ingestion/src/metadata/profiler/interface/pandas/profiler_interface.py)
- [ingestion/src/metadata/profiler/interface/profiler_interface.py](ingestion/src/metadata/profiler/interface/profiler_interface.py)
- [ingestion/src/metadata/profiler/interface/sqlalchemy/bigquery/profiler_interface.py](ingestion/src/metadata/profiler/interface/sqlalchemy/bigquery/profiler_interface.py)
- [ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py](ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py)
- [ingestion/src/metadata/profiler/metrics/system/bigquery/system.py](ingestion/src/metadata/profiler/metrics/system/bigquery/system.py)
- [ingestion/src/metadata/profiler/orm/converter/azuresql/converter.py](ingestion/src/metadata/profiler/orm/converter/azuresql/converter.py)
- [ingestion/src/metadata/profiler/orm/converter/converter_registry.py](ingestion/src/metadata/profiler/orm/converter/converter_registry.py)
- [ingestion/src/metadata/profiler/orm/converter/mariadb/converter.py](ingestion/src/metadata/profiler/orm/converter/mariadb/converter.py)
- [ingestion/src/metadata/profiler/orm/functions/length.py](ingestion/src/metadata/profiler/orm/functions/length.py)
- [ingestion/src/metadata/profiler/orm/functions/md5.py](ingestion/src/metadata/profiler/orm/functions/md5.py)
- [ingestion/src/metadata/profiler/orm/functions/median.py](ingestion/src/metadata/profiler/orm/functions/median.py)
- [ingestion/src/metadata/profiler/orm/functions/modulo.py](ingestion/src/metadata/profiler/orm/functions/modulo.py)
- [ingestion/src/metadata/profiler/orm/functions/random_num.py](ingestion/src/metadata/profiler/orm/functions/random_num.py)
- [ingestion/src/metadata/profiler/orm/functions/table_metric_computer.py](ingestion/src/metadata/profiler/orm/functions/table_metric_computer.py)
- [ingestion/src/metadata/profiler/orm/registry.py](ingestion/src/metadata/profiler/orm/registry.py)
- [ingestion/src/metadata/profiler/orm/types/custom_time.py](ingestion/src/metadata/profiler/orm/types/custom_time.py)
- [ingestion/src/metadata/profiler/processor/core.py](ingestion/src/metadata/profiler/processor/core.py)
- [ingestion/src/metadata/profiler/processor/handle_partition.py](ingestion/src/metadata/profiler/processor/handle_partition.py)
- [ingestion/src/metadata/profiler/processor/processor.py](ingestion/src/metadata/profiler/processor/processor.py)
- [ingestion/src/metadata/profiler/source/database/base/profiler_source.py](ingestion/src/metadata/profiler/source/database/base/profiler_source.py)
- [ingestion/src/metadata/sampler/nosql/sampler.py](ingestion/src/metadata/sampler/nosql/sampler.py)
- [ingestion/src/metadata/sampler/pandas/sampler.py](ingestion/src/metadata/sampler/pandas/sampler.py)
- [ingestion/src/metadata/sampler/processor.py](ingestion/src/metadata/sampler/processor.py)
- [ingestion/src/metadata/sampler/sampler_interface.py](ingestion/src/metadata/sampler/sampler_interface.py)
- [ingestion/src/metadata/sampler/sqlalchemy/azuresql/sampler.py](ingestion/src/metadata/sampler/sqlalchemy/azuresql/sampler.py)
- [ingestion/src/metadata/sampler/sqlalchemy/bigquery/sampler.py](ingestion/src/metadata/sampler/sqlalchemy/bigquery/sampler.py)
- [ingestion/src/metadata/sampler/sqlalchemy/mssql/sampler.py](ingestion/src/metadata/sampler/sqlalchemy/mssql/sampler.py)
- [ingestion/src/metadata/sampler/sqlalchemy/postgres/sampler.py](ingestion/src/metadata/sampler/sqlalchemy/postgres/sampler.py)
- [ingestion/src/metadata/sampler/sqlalchemy/sampler.py](ingestion/src/metadata/sampler/sqlalchemy/sampler.py)
- [ingestion/src/metadata/sampler/sqlalchemy/snowflake/sampler.py](ingestion/src/metadata/sampler/sqlalchemy/snowflake/sampler.py)
- [ingestion/src/metadata/utils/test_utils.py](ingestion/src/metadata/utils/test_utils.py)
- [ingestion/tests/integration/data_quality/conftest.py](ingestion/tests/integration/data_quality/conftest.py)
- [ingestion/tests/integration/data_quality/test_data_diff.py](ingestion/tests/integration/data_quality/test_data_diff.py)
- [ingestion/tests/integration/data_quality/test_data_quality.py](ingestion/tests/integration/data_quality/test_data_quality.py)
- [ingestion/tests/integration/ometa/test_ometa_server_api.py](ingestion/tests/integration/ometa/test_ometa_server_api.py)
- [ingestion/tests/integration/ometa/test_ometa_table_api.py](ingestion/tests/integration/ometa/test_ometa_table_api.py)
- [ingestion/tests/integration/orm_profiler/test_orm_profiler_e2e.py](ingestion/tests/integration/orm_profiler/test_orm_profiler_e2e.py)
- [ingestion/tests/integration/profiler/test_median_mysql.py](ingestion/tests/integration/profiler/test_median_mysql.py)
- [ingestion/tests/unit/metadata/data_quality/test_data_diff.py](ingestion/tests/unit/metadata/data_quality/test_data_diff.py)
- [ingestion/tests/unit/metadata/data_quality/test_table_diff_param_setter.py](ingestion/tests/unit/metadata/data_quality/test_table_diff_param_setter.py)
- [ingestion/tests/unit/metadata/ingestion/ometa/test_table_mixin.py](ingestion/tests/unit/metadata/ingestion/ometa/test_table_mixin.py)
- [ingestion/tests/unit/observability/profiler/pandas/test_sample.py](ingestion/tests/unit/observability/profiler/pandas/test_sample.py)
- [ingestion/tests/unit/observability/profiler/sqlalchemy/bigquery/test_bigquery_sampling.py](ingestion/tests/unit/observability/profiler/sqlalchemy/bigquery/test_bigquery_sampling.py)
- [ingestion/tests/unit/observability/profiler/sqlalchemy/mysql/__init__.py](ingestion/tests/unit/observability/profiler/sqlalchemy/mysql/__init__.py)
- [ingestion/tests/unit/observability/profiler/sqlalchemy/mysql/test_mysql_median.py](ingestion/tests/unit/observability/profiler/sqlalchemy/mysql/test_mysql_median.py)
- [ingestion/tests/unit/observability/profiler/test_table_metric_computer.py](ingestion/tests/unit/observability/profiler/test_table_metric_computer.py)
- [ingestion/tests/unit/sampler/pandas/test_pandas_truncation.py](ingestion/tests/unit/sampler/pandas/test_pandas_truncation.py)
- [ingestion/tests/unit/sampler/test_sampler_interface.py](ingestion/tests/unit/sampler/test_sampler_interface.py)
- [ingestion/tests/unit/test_partition.py](ingestion/tests/unit/test_partition.py)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/SystemRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/SystemRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WebAnalyticEventRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/WebAnalyticEventRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/settings/SettingsCache.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/settings/SettingsCache.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/ListWithOffsetFunction.java](openmetadata-service/src/main/java/org/openmetadata/service/util/ListWithOffsetFunction.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/RestUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/RestUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/email/EmailUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/email/EmailUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/jdbi/JdbiUtils.java](openmetadata-service/src/main/java/org/openmetadata/service/util/jdbi/JdbiUtils.java)
- [openmetadata-service/src/main/resources/json/data/tests/tableDiff.json](openmetadata-service/src/main/resources/json/data/tests/tableDiff.json)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/RestUtilTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/RestUtilTest.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/profilerConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/profilerConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/microsoftFabricConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/microsoftFabricConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/unityCatalogConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/unityCatalogConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/engine/sparkEngineConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/engine/sparkEngineConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/settings/settings.json](openmetadata-spec/src/main/resources/json/schema/settings/settings.json)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/microsoftFabricConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/microsoftFabricConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/databaseServiceProfilerPipeline.ts](openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/databaseServiceProfilerPipeline.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/engine/sparkEngineConfig.ts](openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/engine/sparkEngineConfig.ts)
- [scripts/validate_change.sh](scripts/validate_change.sh)
- [scripts/worktree_dev.sh](scripts/worktree_dev.sh)

</details>



The Data Profiler and Quality Validation framework in OpenMetadata provides a pluggable system for computing technical metadata (metrics) and enforcing data quality constraints across various data sources. It supports both SQL-based sources via SQLAlchemy and file-based/data-lake sources via Pandas.

## Profiler Framework

The Profiler is responsible for extracting statistical metrics from tables and columns. It operates by abstracting the execution engine through a `ProfilerInterface`, allowing the same metric definitions to run against different backends.

### Profiler Architecture and Data Flow

The `Profiler` class [[ingestion/src/metadata/profiler/processor/core.py:72-80]]() acts as the orchestrator. It receives a list of metrics to compute and utilizes a `ProfilerInterface` to execute queries or transformations.

1.  **Initialization**: The `Profiler` identifies which columns to include or exclude based on the `include_columns` and `exclude_columns` parameters [[ingestion/src/metadata/profiler/processor/core.py:166-180]]().
2.  **Metric Filtering**: Metrics are filtered based on data type compatibility (e.g., avoiding metrics for `NOT_COMPUTE` types like `ARRAY` or `JSON`) using the `MetricFilter` [[ingestion/src/metadata/profiler/processor/core.py:111-116]]().
3.  **Execution**: The interface (SQA or Pandas) executes the metrics. In `SQAProfilerInterface`, this involves generating SQLAlchemy expressions that are compiled into dialect-specific SQL [[ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py:85-115]]().
4.  **Result Aggregation**: Results are collected into `TableProfile` and `ColumnProfile` objects for ingestion into the OpenMetadata backend [[ingestion/src/metadata/profiler/processor/core.py:121-123]]().

### Code Entity Space: Profiler Interfaces

The following diagram maps the high-level profiling concepts to the specific Python classes and methods that implement them.

Title: Profiler Interface and Metric Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Configures Profiler"]
        B["Compute Metrics"]
        C["Database Specific SQL"]
    end

    subgraph "Code Entity Space"
        A --> D["DatabaseServiceProfilerPipeline"]
        D --> E["Profiler"]
        E --> F["ProfilerInterface"]
        F --> G["SQAProfilerInterface"]
        F --> H["PandasProfilerInterface"]
        
        G --> I["QueryRunner.select_first_from_sample"]
        I --> J["Metric.fn"]
        J --> K["Dialect-specific Compilers"]
    end
```
Sources: [[ingestion/src/metadata/profiler/processor/core.py:72-116]](), [[ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py:85-115]](), [[ingestion/src/metadata/profiler/orm/functions/median.py:29-60]]()

## Metric Computation

Metrics are categorized into `StaticMetric` (e.g., mean, sum), `QueryMetric` (e.g., unique count), and `ComposedMetric` (e.g., unique proportion).

### Key Metrics and Implementation
*   **Mean/Sum/StdDev**: Standard metrics mapped to SQLAlchemy functions [[ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py:54-56]]().
*   **Median and Percentiles**: Since `MEDIAN` is not standard across all SQL dialects, OpenMetadata uses custom SQLAlchemy `MedianFn` constructs [[ingestion/src/metadata/profiler/orm/functions/median.py:29-40]](). It handles specific implementations for Snowflake (`approx_percentile`), BigQuery (`percentile_cont`), and Databricks (`percentile_approx`) [[ingestion/src/metadata/profiler/orm/functions/median.py:47-63]]().
*   **Table Metrics**: Managed by `AbstractTableMetricComputer` subclasses. For instance, `SnowflakeTableMetricComputer` extracts `ROW_COUNT` and `BYTES` directly from `INFORMATION_SCHEMA.TABLES` to avoid heavy `COUNT(*)` queries [[ingestion/src/metadata/profiler/orm/functions/table_metric_computer.py:177-198]]().

### Multi-threaded Execution
To optimize performance, the `SQAProfilerInterface` calculates an effective thread count based on the number of tasks, clamped between `MIN_THREADS` (5) and `MAX_THREADS` (20) [[ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py:73-74]](), [[ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py:129-156]]().

Sources: [[ingestion/src/metadata/profiler/interface/sqlalchemy/profiler_interface.py:129-156]](), [[ingestion/src/metadata/profiler/orm/functions/median.py:47-118]](), [[ingestion/src/metadata/profiler/orm/functions/table_metric_computer.py:177-206]]()

## Data Quality Validations

Data Quality (DQ) tests are implemented as `Validators`. These validators leverage the same `QueryRunner` as the profiler to verify data against expected thresholds.

### Test Levels
1.  **Table Level**: Validations performed on the table entity as a whole.
2.  **Column Level**: Validations targeting specific columns, such as `columnValuesToBeUnique`.

### Sampling and Partitioning
The framework supports sampling to reduce query load. `SQASampler` handles various sampling types (PERCENTAGE, ROWS) and integrates with partitioning logic via `build_partition_predicate` [[ingestion/src/metadata/sampler/sqlalchemy/sampler.py:75-94]](), [[ingestion/src/metadata/sampler/sqlalchemy/sampler.py:167-182]]().

Sources: [[ingestion/src/metadata/sampler/sqlalchemy/sampler.py:75-94]](), [[ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py:194-200]]()

## Cross-Database Comparison: TableDiff

The `tableDiff` test allows users to compare the data between two tables, potentially across different database services (e.g., comparing a source MySQL table with a Snowflake target).

### Implementation Details
The `TableDiffValidator` [[ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py:194]]() utilizes the `data-diff` library but integrates it into the OpenMetadata ecosystem via the `TableDiffParamsSetter` [[ingestion/src/metadata/data_quality/validations/runtime_param_setter/table_diff_params_setter.py:66]]().

*   **Runtime Parameter Resolution**: The `TableDiffParamsSetter` automatically identifies `keyColumns` based on primary keys or unique constraints if not explicitly provided [[ingestion/src/metadata/data_quality/validations/runtime_param_setter/table_diff_params_setter.py:113-115]]().
*   **Sampling**: Supports hash-based sampling to compare large tables efficiently by generating a `WHERE` clause that filters based on a MD5 hash of the key columns [[ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py:106-128]]().
*   **Supported Dialects**: Includes Snowflake, BigQuery, Redshift, Postgres, MySQL, MSSQL, Oracle, and Databricks [[ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py:66-79]]().

Title: TableDiff Data Flow
```mermaid
graph LR
    subgraph "Input"
        T1["Table 1 (Source)"]
        T2["Table 2 (Target)"]
        KC["Key Columns"]
    end

    subgraph "Validation Logic"
        PS["TableDiffParamsSetter"]
        HC["build_sample_where_clause"]
        DD["data_diff.diff_tables"]
    end

    subgraph "Output"
        TR["TestCaseResult"]
        ST["TestCaseStatus"]
    end

    T1 & T2 & KC --> PS
    PS --> HC
    HC --> DD
    DD --> TR
    TR --> ST
```
Sources: [[ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py:194-215]](), [[ingestion/src/metadata/data_quality/validations/runtime_param_setter/table_diff_params_setter.py:91-153]](), [[ingestion/src/metadata/data_quality/validations/table/sqlalchemy/tableDiff.py:106-128]]()

---

# Page: Storage and Pipeline Connectors

# Storage and Pipeline Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ingestion/src/metadata/examples/workflows/salesforce.yaml](ingestion/src/metadata/examples/workflows/salesforce.yaml)
- [ingestion/src/metadata/ingestion/lineage/masker.py](ingestion/src/metadata/ingestion/lineage/masker.py)
- [ingestion/src/metadata/ingestion/lineage/parser.py](ingestion/src/metadata/ingestion/lineage/parser.py)
- [ingestion/src/metadata/ingestion/lineage/sql_lineage.py](ingestion/src/metadata/ingestion/lineage/sql_lineage.py)
- [ingestion/src/metadata/ingestion/ometa/mixins/es_mixin.py](ingestion/src/metadata/ingestion/ometa/mixins/es_mixin.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/query_parser.py](ingestion/src/metadata/ingestion/source/database/bigquery/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/bigquery/usage.py](ingestion/src/metadata/ingestion/source/database/bigquery/usage.py)
- [ingestion/src/metadata/ingestion/source/database/common_nosql_source.py](ingestion/src/metadata/ingestion/source/database/common_nosql_source.py)
- [ingestion/src/metadata/ingestion/source/database/datalake/metadata.py](ingestion/src/metadata/ingestion/source/database/datalake/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/deltalake/metadata.py](ingestion/src/metadata/ingestion/source/database/deltalake/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/domodatabase/metadata.py](ingestion/src/metadata/ingestion/source/database/domodatabase/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/dynamodb/metadata.py](ingestion/src/metadata/ingestion/source/database/dynamodb/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/dynamodb/models.py](ingestion/src/metadata/ingestion/source/database/dynamodb/models.py)
- [ingestion/src/metadata/ingestion/source/database/glue/metadata.py](ingestion/src/metadata/ingestion/source/database/glue/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/glue/models.py](ingestion/src/metadata/ingestion/source/database/glue/models.py)
- [ingestion/src/metadata/ingestion/source/database/lineage_processors.py](ingestion/src/metadata/ingestion/source/database/lineage_processors.py)
- [ingestion/src/metadata/ingestion/source/database/lineage_source.py](ingestion/src/metadata/ingestion/source/database/lineage_source.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/lineage.py](ingestion/src/metadata/ingestion/source/database/postgres/lineage.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/pgspider/__init__.py](ingestion/src/metadata/ingestion/source/database/postgres/pgspider/__init__.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/pgspider/queries.py](ingestion/src/metadata/ingestion/source/database/postgres/pgspider/queries.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/query_parser.py](ingestion/src/metadata/ingestion/source/database/postgres/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/postgres/usage.py](ingestion/src/metadata/ingestion/source/database/postgres/usage.py)
- [ingestion/src/metadata/ingestion/source/database/query_parser_source.py](ingestion/src/metadata/ingestion/source/database/query_parser_source.py)
- [ingestion/src/metadata/ingestion/source/database/redshift/query_parser.py](ingestion/src/metadata/ingestion/source/database/redshift/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/salesforce/connection.py](ingestion/src/metadata/ingestion/source/database/salesforce/connection.py)
- [ingestion/src/metadata/ingestion/source/database/salesforce/metadata.py](ingestion/src/metadata/ingestion/source/database/salesforce/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/sas/metadata.py](ingestion/src/metadata/ingestion/source/database/sas/metadata.py)
- [ingestion/src/metadata/ingestion/source/database/stored_procedures_mixin.py](ingestion/src/metadata/ingestion/source/database/stored_procedures_mixin.py)
- [ingestion/src/metadata/ingestion/source/database/timescale/query_parser.py](ingestion/src/metadata/ingestion/source/database/timescale/query_parser.py)
- [ingestion/src/metadata/ingestion/source/database/usage_source.py](ingestion/src/metadata/ingestion/source/database/usage_source.py)
- [ingestion/src/metadata/ingestion/source/mlmodel/sagemaker/metadata.py](ingestion/src/metadata/ingestion/source/mlmodel/sagemaker/metadata.py)
- [ingestion/src/metadata/ingestion/source/storage/gcs/client.py](ingestion/src/metadata/ingestion/source/storage/gcs/client.py)
- [ingestion/src/metadata/ingestion/source/storage/gcs/connection.py](ingestion/src/metadata/ingestion/source/storage/gcs/connection.py)
- [ingestion/src/metadata/ingestion/source/storage/gcs/metadata.py](ingestion/src/metadata/ingestion/source/storage/gcs/metadata.py)
- [ingestion/src/metadata/ingestion/source/storage/gcs/models.py](ingestion/src/metadata/ingestion/source/storage/gcs/models.py)
- [ingestion/src/metadata/ingestion/source/storage/s3/connection.py](ingestion/src/metadata/ingestion/source/storage/s3/connection.py)
- [ingestion/src/metadata/ingestion/source/storage/s3/metadata.py](ingestion/src/metadata/ingestion/source/storage/s3/metadata.py)
- [ingestion/src/metadata/ingestion/source/storage/s3/models.py](ingestion/src/metadata/ingestion/source/storage/s3/models.py)
- [ingestion/src/metadata/ingestion/source/storage/storage_service.py](ingestion/src/metadata/ingestion/source/storage/storage_service.py)
- [ingestion/src/metadata/profiler/orm/converter/bigquery/converter.py](ingestion/src/metadata/profiler/orm/converter/bigquery/converter.py)
- [ingestion/src/metadata/profiler/orm/converter/common.py](ingestion/src/metadata/profiler/orm/converter/common.py)
- [ingestion/src/metadata/profiler/orm/converter/redshift/converter.py](ingestion/src/metadata/profiler/orm/converter/redshift/converter.py)
- [ingestion/src/metadata/profiler/orm/converter/snowflake/converter.py](ingestion/src/metadata/profiler/orm/converter/snowflake/converter.py)
- [ingestion/src/metadata/readers/dataframe/base.py](ingestion/src/metadata/readers/dataframe/base.py)
- [ingestion/src/metadata/readers/dataframe/dsv.py](ingestion/src/metadata/readers/dataframe/dsv.py)
- [ingestion/src/metadata/readers/dataframe/json.py](ingestion/src/metadata/readers/dataframe/json.py)
- [ingestion/src/metadata/readers/dataframe/models.py](ingestion/src/metadata/readers/dataframe/models.py)
- [ingestion/src/metadata/readers/dataframe/parquet.py](ingestion/src/metadata/readers/dataframe/parquet.py)
- [ingestion/src/metadata/utils/datalake/datalake_utils.py](ingestion/src/metadata/utils/datalake/datalake_utils.py)
- [ingestion/src/metadata/utils/db_utils.py](ingestion/src/metadata/utils/db_utils.py)
- [ingestion/src/metadata/utils/secrets/gcp_secrets_manager.py](ingestion/src/metadata/utils/secrets/gcp_secrets_manager.py)
- [ingestion/src/metadata/utils/storage_metadata_config.py](ingestion/src/metadata/utils/storage_metadata_config.py)
- [ingestion/tests/integration/ometa/test_ometa_es_api.py](ingestion/tests/integration/ometa/test_ometa_es_api.py)
- [ingestion/tests/integration/s3/resources/docs_images/domodatabase/scopes.jpeg](ingestion/tests/integration/s3/resources/docs_images/domodatabase/scopes.jpeg)
- [ingestion/tests/integration/s3/resources/docs_images/storage/collate-demo-storage.png](ingestion/tests/integration/s3/resources/docs_images/storage/collate-demo-storage.png)
- [ingestion/tests/integration/s3/resources/docs_images/storage/s3-demo.png](ingestion/tests/integration/s3/resources/docs_images/storage/s3-demo.png)
- [ingestion/tests/integration/s3/resources/docs_images/storage/s3/add-new-service.png](ingestion/tests/integration/s3/resources/docs_images/storage/s3/add-new-service.png)
- [ingestion/tests/integration/s3/resources/docs_images/synapse/add-new-service.webp](ingestion/tests/integration/s3/resources/docs_images/synapse/add-new-service.webp)
- [ingestion/tests/integration/s3/resources/openmetadata.json](ingestion/tests/integration/s3/resources/openmetadata.json)
- [ingestion/tests/integration/s3/test_s3_storage.py](ingestion/tests/integration/s3/test_s3_storage.py)
- [ingestion/tests/unit/lineage/queries/test_specific_dialect_queries.py](ingestion/tests/unit/lineage/queries/test_specific_dialect_queries.py)
- [ingestion/tests/unit/lineage/test_cross_database_lineage_sql.py](ingestion/tests/unit/lineage/test_cross_database_lineage_sql.py)
- [ingestion/tests/unit/lineage/test_lineage_processors.py](ingestion/tests/unit/lineage/test_lineage_processors.py)
- [ingestion/tests/unit/lineage/test_sql_lineage.py](ingestion/tests/unit/lineage/test_sql_lineage.py)
- [ingestion/tests/unit/lineage/test_stored_procedure_lineage.py](ingestion/tests/unit/lineage/test_stored_procedure_lineage.py)
- [ingestion/tests/unit/readers/test_avro_reader.py](ingestion/tests/unit/readers/test_avro_reader.py)
- [ingestion/tests/unit/readers/test_dsv_reader.py](ingestion/tests/unit/readers/test_dsv_reader.py)
- [ingestion/tests/unit/readers/test_files/flights-1m.parquet](ingestion/tests/unit/readers/test_files/flights-1m.parquet)
- [ingestion/tests/unit/readers/test_parquet_azure_reader.py](ingestion/tests/unit/readers/test_parquet_azure_reader.py)
- [ingestion/tests/unit/readers/test_parquet_batches.py](ingestion/tests/unit/readers/test_parquet_batches.py)
- [ingestion/tests/unit/readers/test_parquet_reader.py](ingestion/tests/unit/readers/test_parquet_reader.py)
- [ingestion/tests/unit/resources/datalake/dbt_catalog.json](ingestion/tests/unit/resources/datalake/dbt_catalog.json)
- [ingestion/tests/unit/resources/datalake/dbt_manifest.json](ingestion/tests/unit/resources/datalake/dbt_manifest.json)
- [ingestion/tests/unit/resources/datasets/glue_db_dataset.json](ingestion/tests/unit/resources/datasets/glue_db_dataset.json)
- [ingestion/tests/unit/resources/datasets/pgspider_child_tables.json](ingestion/tests/unit/resources/datasets/pgspider_child_tables.json)
- [ingestion/tests/unit/resources/datasets/pgspider_multi_tenant_tables.json](ingestion/tests/unit/resources/datasets/pgspider_multi_tenant_tables.json)
- [ingestion/tests/unit/test_db_utils.py](ingestion/tests/unit/test_db_utils.py)
- [ingestion/tests/unit/test_lineage_empty_result.py](ingestion/tests/unit/test_lineage_empty_result.py)
- [ingestion/tests/unit/test_query_parser.py](ingestion/tests/unit/test_query_parser.py)
- [ingestion/tests/unit/topology/database/test_athena_utils.py](ingestion/tests/unit/topology/database/test_athena_utils.py)
- [ingestion/tests/unit/topology/database/test_datalake.py](ingestion/tests/unit/topology/database/test_datalake.py)
- [ingestion/tests/unit/topology/database/test_domodatabase.py](ingestion/tests/unit/topology/database/test_domodatabase.py)
- [ingestion/tests/unit/topology/database/test_glue.py](ingestion/tests/unit/topology/database/test_glue.py)
- [ingestion/tests/unit/topology/database/test_salesforce.py](ingestion/tests/unit/topology/database/test_salesforce.py)
- [ingestion/tests/unit/topology/database/test_sas.py](ingestion/tests/unit/topology/database/test_sas.py)
- [ingestion/tests/unit/topology/mlmodel/test_sagemaker.py](ingestion/tests/unit/topology/mlmodel/test_sagemaker.py)
- [ingestion/tests/unit/topology/storage/test_gcs_connection.py](ingestion/tests/unit/topology/storage/test_gcs_connection.py)
- [ingestion/tests/unit/topology/storage/test_gcs_storage.py](ingestion/tests/unit/topology/storage/test_gcs_storage.py)
- [ingestion/tests/unit/topology/storage/test_gcs_unstructured.py](ingestion/tests/unit/topology/storage/test_gcs_unstructured.py)
- [ingestion/tests/unit/topology/storage/test_s3_storage.py](ingestion/tests/unit/topology/storage/test_s3_storage.py)
- [ingestion/tests/unit/utils/test_datalake.py](ingestion/tests/unit/utils/test_datalake.py)
- [openmetadata-service/src/main/java/org/openmetadata/service/secrets/converter/GcpConnectionClassConverter.java](openmetadata-service/src/main/java/org/openmetadata/service/secrets/converter/GcpConnectionClassConverter.java)
- [openmetadata-service/src/main/resources/json/data/testConnections/storage/gcs.json](openmetadata-service/src/main/resources/json/data/testConnections/storage/gcs.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/salesforceConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/database/salesforceConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/storage/gcsConnection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/storage/gcsConnection.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/connections/storage/s3Connection.json](openmetadata-spec/src/main/resources/json/schema/entity/services/connections/storage/s3Connection.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/containerMetadataConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/containerMetadataConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/manifestMetadataConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/manifestMetadataConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/storageBucketDetails.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/storageBucketDetails.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/storageMetadataADLSConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/storageMetadataADLSConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/storageMetadataGCSConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storage/storageMetadataGCSConfig.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storageServiceMetadataPipeline.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/storageServiceMetadataPipeline.json)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Database/Salesforce.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Database/Salesforce.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Storage/S3.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Storage/S3.md)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/salesforceConnection.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/services/connections/database/salesforceConnection.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/storage/containerMetadataConfig.ts](openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/storage/containerMetadataConfig.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/storage/manifestMetadataConfig.ts](openmetadata-ui/src/main/resources/ui/src/generated/metadataIngestion/storage/manifestMetadataConfig.ts)

</details>



This page provides a technical deep dive into how OpenMetadata ingests metadata from Object Storage services (like S3 and GCS) and Pipeline services (like Airflow, Kafka Connect, and Databricks). These connectors follow the common ingestion framework but implement specialized logic for hierarchical container discovery, SQL lineage parsing, and complex task-level execution tracking.

## 1. Storage Connectors

Storage connectors extract metadata from Object Storage services to create `Container` entities. Unlike databases with fixed schemas, storage systems are often unstructured. OpenMetadata uses a combination of bucket-level scanning, manifest files, and sample-based schema inference to identify data structures.

### 1.1. Storage Topology
The storage ingestion follows a specific topology defined in `StorageServiceTopology`: `StorageService` -> `Container` (Recursive).

| Node | Producer | Processor | Entity Created |
| :--- | :--- | :--- | :--- |
| **Root** | `get_services` | `yield_create_request_objectstore_service` | `StorageService` |
| **Container** | `get_containers` | `yield_create_container_requests` | `Container` |

**Sources:** [ingestion/src/metadata/ingestion/source/storage/storage_service.py:105-146]()

### 1.2. Container Discovery and Manifests
OpenMetadata supports multiple strategies to identify containers and their schemas:
1.  **Direct Bucket Scan**: Treats the entire bucket or top-level folders as containers.
2.  **`openmetadata.json` Template**: A file placed inside a bucket that defines the structure and format for specific paths. [ingestion/src/metadata/ingestion/source/storage/storage_service.py:85-85]()
3.  **Global Manifest**: A centralized configuration (`ManifestMetadataConfig`) that maps paths across multiple buckets to specific metadata entries. [ingestion/src/metadata/ingestion/source/storage/storage_service.py:185-192]()

### 1.3. Datalake Schema Inference
For files stored in S3/GCS (CSV, Parquet, JSON, Avro), the framework performs schema inference by reading the first chunk of data.

- **`fetch_dataframe_first_chunk`**: Avoids loading entire large files into memory by using readers like `DSVDataFrameReader` or `ParquetDataFrameReader` to pull only a sample. [ingestion/src/metadata/utils/datalake/datalake_utils.py:142-181]()
- **`DataFrameColumnParser`**: Analyzes the sampled dataframe to generate OpenMetadata `Column` types. It handles complex nested structures in JSON and Parquet, merging list-of-dicts into struct shapes. [ingestion/src/metadata/utils/datalake/datalake_utils.py:56-72](), [ingestion/tests/unit/utils/test_datalake.py:170-181]()

### 1.4. Implementation: S3 Source
The `S3Source` class manages the interaction with AWS using the `s3_client`.

**Key Functions:**
- `get_containers()`: The primary producer that yields `S3ContainerDetails`. It resolves manifest entries and generates both structured and unstructured containers. [ingestion/src/metadata/ingestion/source/storage/s3/metadata.py:108-149]()
- `_resolve_manifest_entries()`: Checks for local or global manifest files to define container boundaries. [ingestion/src/metadata/ingestion/source/storage/s3/metadata.py:131-131]()

**Sources:** [ingestion/src/metadata/ingestion/source/storage/s3/metadata.py:85-153](), [ingestion/src/metadata/utils/datalake/datalake_utils.py:142-155]()

---

## 2. Pipeline and Lineage Connectors

Pipeline connectors extract metadata for `Pipeline` entities, including their `Task` components, execution statuses, and lineage.

### 2.1. SQL Lineage Parsing
The `LineageParser` is the core engine for extracting lineage from SQL queries found in Pipeline tasks, Stored Procedures, or Query Logs.

- **Multi-Parser Strategy**: It uses `LineageRunner` with an "Auto" mode that evaluates the best parser (sqlglot, sqlfluff, or sqlparse) based on the dialect. [ingestion/src/metadata/ingestion/lineage/parser.py:93-98]()
- **Timeout and Memory Safety**: Lineage parsing is wrapped in `@timeout` and memory limits to prevent complex queries from crashing the ingestion process. [ingestion/src/metadata/ingestion/lineage/parser.py:63-66]()
- **FQN Resolution**: The `sql_lineage.py` module contains logic to search for `Table` entities in OpenMetadata (using Elasticsearch) to resolve the partial names found in SQL to Fully Qualified Names. [ingestion/src/metadata/ingestion/lineage/sql_lineage.py:183-201]()

**Sources:** [ingestion/src/metadata/ingestion/lineage/parser.py:69-108](), [ingestion/src/metadata/ingestion/lineage/sql_lineage.py:71-100]()

### 2.2. Stored Procedure Lineage
The `StoredProcedureLineageMixin` enables database connectors to extract lineage from procedural code.

**Processing Flow:**
1.  **List Procedures**: Fetches procedures from the database.
2.  **Query Extraction**: Retrieves queries executed by these procedures from system logs. [ingestion/src/metadata/ingestion/source/database/stored_procedures_mixin.py:80-94]()
3.  **Graph Construction**: Uses `get_lineage_by_procedure_graph` to link the Stored Procedure entity to the tables it modifies. [ingestion/src/metadata/ingestion/source/database/lineage_source.py:42-46]()

**Sources:** [ingestion/src/metadata/ingestion/source/database/stored_procedures_mixin.py:54-104]()

### 2.3. Code to Entity Mapping
The following diagram illustrates how external pipeline metadata is transformed into OpenMetadata entities.

**Pipeline Metadata Mapping**
```mermaid
graph TD
    subgraph "External Pipeline Space"
        A_Job["Job / DAG / Connector"]
        A_Task["Task / Stage / Step"]
        A_Log["Execution Logs / Query History"]
    end

    subgraph "Ingestion Logic"
        P_Parser["Source Implementation (e.g., AirflowSource)"]
        L_Parser["LineageParser (sql_lineage.py)"]
    end

    subgraph "OpenMetadata Entity Space"
        E_Pipeline["Pipeline Entity"]
        E_Task["Task Component"]
        E_Lineage["AddLineageRequest"]
    end

    A_Job --> P_Parser
    P_Parser --> E_Pipeline
    A_Task --> P_Parser
    P_Parser --> E_Task
    A_Log --> L_Parser
    L_Parser --> E_Lineage
```
**Sources:** [ingestion/src/metadata/ingestion/source/database/lineage_source.py:69-81](), [ingestion/src/metadata/ingestion/lineage/sql_lineage.py:28-48]()

---

## 3. High-Performance Lineage Ingestion

For services with massive amounts of query logs (e.g., Snowflake, BigQuery), OpenMetadata uses a multi-threaded/multi-process approach.

- **`LineageSource`**: Implements `generate_lineage_with_processes` to chunk query logs and process them in parallel. [ingestion/src/metadata/ingestion/source/database/lineage_source.py:84-112]()
- **Chunking**: Data is split into `CHUNK_SIZE` (default 200) to optimize throughput and allow for partial failures without losing the entire run. [ingestion/src/metadata/ingestion/source/database/lineage_source.py:61-65]()
- **Elasticsearch Search**: The `ESMixin` provides optimized search methods like `es_search_from_fqn` to quickly find table IDs during lineage parsing. [ingestion/src/metadata/ingestion/ometa/mixins/es_mixin.py:194-201]()

**Sources:** [ingestion/src/metadata/ingestion/source/database/lineage_source.py:84-154](), [ingestion/src/metadata/ingestion/ometa/mixins/es_mixin.py:112-130]()

---

## 4. Technical Component Diagram

This diagram bridges the high-level connector concepts to the specific Python classes and utility modules.

**Connector Architecture and Data Flow**
```mermaid
graph LR
    subgraph "External Systems"
        S3["Object Storage (S3/GCS)"]
        DB["Database (Query Logs/Procedures)"]
    end

    subgraph "Ingestion Framework"
        SS["StorageServiceSource"]
        LS["LineageSource"]
    end

    subgraph "Core Utilities"
        LP["LineageParser"]
        DU["datalake_utils.py"]
        ES["ESMixin (Elasticsearch Search)"]
    end

    S3 --> SS
    DB --> LS

    SS --> DU
    LS --> LP
    LP --> ES
    DU --> OM["OpenMetadata API Client"]
    ES --> OM
    
    OM -- "REST" --> Server["OpenMetadata Server"]
```

**Sources:** [ingestion/src/metadata/ingestion/source/storage/storage_service.py:149-163](), [ingestion/src/metadata/ingestion/source/database/lineage_source.py:69-79](), [ingestion/src/metadata/ingestion/lineage/parser.py:69-75]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-ui-core-components/CLAUDE.md](openmetadata-ui-core-components/CLAUDE.md)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts](openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx](openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/package.json](openmetadata-ui-core-components/src/main/resources/ui/package.json)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css)
- [openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts](openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/yarn.lock](openmetadata-ui-core-components/src/main/resources/ui/yarn.lock)
- [openmetadata-ui/src/main/resources/ui/.vscode/settings.json](openmetadata-ui/src/main/resources/ui/.vscode/settings.json)
- [openmetadata-ui/src/main/resources/ui/jest.config.js](openmetadata-ui/src/main/resources/ui/jest.config.js)
- [openmetadata-ui/src/main/resources/ui/json2ts.sh](openmetadata-ui/src/main/resources/ui/json2ts.sh)
- [openmetadata-ui/src/main/resources/ui/package.json](openmetadata-ui/src/main/resources/ui/package.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CuratedAssets.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CuratedAssets.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/NavigationBlocker.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/NavigationBlocker.spec.ts)
- [openmetadata-ui/src/main/resources/ui/src/App.tsx](openmetadata-ui/src/main/resources/ui/src/App.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/AppContainer/app-container.less](openmetadata-ui/src/main/resources/ui/src/components/AppContainer/app-container.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Modals/UnsavedChangesModal/UnsavedChangesModal.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Modals/UnsavedChangesModal/UnsavedChangesModal.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseHomeModal/customise-home-modal.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseHomeModal/customise-home-modal.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/CustomiseSearchBar.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/CustomiseSearchBar.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/customise-landing-page-header.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/customise-landing-page-header.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizablePageHeader/CustomizablePageHeader.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizablePageHeader/CustomizablePageHeader.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/left-sidebar.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/left-sidebar.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/AddEditPersona/AddEditPersona.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/AddEditPersona/AddEditPersona.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Form.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Form.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/hooks/useWelcomeStore.ts](openmetadata-ui/src/main/resources/ui/src/hooks/useWelcomeStore.ts)
- [openmetadata-ui/src/main/resources/ui/src/index.tsx](openmetadata-ui/src/main/resources/ui/src/index.tsx)
- [openmetadata-ui/src/main/resources/ui/src/mocks/CustomizablePage.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/CustomizablePage.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/MyDataPage.mock.tsx](openmetadata-ui/src/main/resources/ui/src/mocks/MyDataPage.mock.tsx)
- [openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/styles/index.ts](openmetadata-ui/src/main/resources/ui/src/styles/index.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css](openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css)
- [openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js](openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/vite.config.ts](openmetadata-ui/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui/src/main/resources/ui/yarn.lock](openmetadata-ui/src/main/resources/ui/yarn.lock)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



The OpenMetadata user interface is a React-based single-page application (SPA) that provides the primary interface for users to interact with the metadata repository. The UI is built with TypeScript, uses Vite as the build tool, and supports 11+ languages through its internationalization system.

The UI application is located at [openmetadata-ui/src/main/resources/ui]() and consists of TypeScript/React components that communicate with the backend REST API to manage metadata entities, execute searches, and provide data governance features.

## Architecture Overview

**High-Level Request Flow**

```mermaid
graph LR
    subgraph "Client Side (Browser)"
        "ReactApp[App.tsx]" -- "Renders" --> "AppRouter[AppRouter.tsx]"
        "AppRouter" -- "API Calls" --> "AxiosClient[rest/]"
        "AxiosClient" -- "Interceptors" --> "AuthContext[AuthProvider.tsx]"
    end

    subgraph "Build & Tooling"
        "Vite[vite.config.ts]" -- "Dev Server (Port 3000)" --> "ReactApp"
        "Yarn[package.json]" -- "Scripts" --> "Vite"
    end

    subgraph "Backend Services"
        "AxiosClient" -- "REST API (Port 8585)" --> "JavaBackend[OpenMetadata Server]"
    end

    "JavaBackend" -- "Injects ${basePath}" --> "Vite"
```

The UI runs on port 3000 during development via the Vite development server, which provides hot module replacement. In production, the built static assets are served by the OpenMetadata backend service. API requests from the React application are made using Axios HTTP clients defined in [openmetadata-ui/src/main/resources/ui/src/rest]().

Sources:
- [openmetadata-ui/src/main/resources/ui/package.json:14-17]()
- [openmetadata-ui/src/main/resources/ui/vite.config.ts:144-153]()
- [openmetadata-ui/src/main/resources/ui/src/App.tsx:18-24]()

## Core Technologies

The UI stack uses modern web technologies to handle complex metadata visualizations and governance workflows:

| Technology | Purpose | Version | Notes |
|------------|---------|---------|-------|
| React | UI library | ^18.2.0 | Component-based UI framework [package.json:137]() |
| TypeScript | Type-safe JavaScript | ^5.0.0 | Provides static typing [package.json:168]() |
| Ant Design | UI component library | 4.24.16 | Primary component library (`antd`) [package.json:104]() |
| MUI | UI component library | ^7.3.1 | Secondary library for core components [package.json:76]() |
| Vite | Build tool | ^7.3.2 | Fast build and dev server [package.json:143]() |
| i18next | Internationalization | ^21.10.0 | Translation system [package.json:122]() |
| Zustand | State management | ^4.5.0 | Lightweight state management [package.json:167]() |
| React Flow | Graph visualizations | ^11.10.2 | Lineage and DAG views [package.json:159]() |

Sources:
- [openmetadata-ui/src/main/resources/ui/package.json:55-170]()

## Application Structure and Routing

**Component and Source Organization**

```mermaid
flowchart TB
    src["src/ (Root)"]
    
    components["components/ (React components)"]
    pages["pages/ (Page-level components)"]
    rest["rest/ (API client modules)"]
    hooks["hooks/ (Custom React hooks)"]
    utils["utils/ (Utility functions)"]
    
    src --> components & pages & rest & hooks & utils
    
    pages --> "MyDataPage.component.tsx" & "ExplorePageV1.tsx"
    
    rest --> "userAPI.ts" & "announcementsAPI.ts" & "DocStoreAPI.ts"
    
    hooks --> "useApplicationStore.ts (Zustand)"
    hooks --> "useWelcomeStore.ts (Zustand)"
```

The application entry point ([openmetadata-ui/src/main/resources/ui/src/App.tsx:18-24]()) sets up the `AuthProvider` which wraps the `AppRouter`. The UI layout is managed through a sidebar-driven navigation system defined in `LeftSidebar` ([openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:36-190]()) using constants from `SIDEBAR_LIST` ([openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:64-180]()).

Sources:
- [openmetadata-ui/src/main/resources/ui/src/App.tsx:18-24]()
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:36-190]()
- [openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:64-180]()

## Key Subsystems

### Internationalization (i18n)
The UI supports multiple languages through `react-i18next`. Translation keys are managed in JSON bundles, and the system supports Right-to-Left (RTL) layouts ([openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:47-48]()).
For details, see [Internationalization System](#4.1).

### Build System and Dependencies
Managed by Vite, the build system handles TypeScript transpilation and production bundling. It includes a custom `html-transform` plugin to handle dynamic `basePath` injection from the Java backend ([openmetadata-ui/src/main/resources/ui/vite.config.ts:39-61]()).
For details, see [Build System and Dependencies](#4.2).

### Component Architecture and State Management
State is primarily managed via **Zustand** stores such as `useApplicationStore` and `useWelcomeStore`. The UI follows a hybrid approach using both Ant Design and Material UI (MUI) through the `@openmetadata/ui-core-components` package ([package.json:81]()).
For details, see [Component Architecture and State Management](#4.3).

### Glossary and Domain Management UI
Provides hierarchical views for glossaries and terms. It utilizes the `GlossaryIcon` and `DomainsIcon` in the sidebar navigation ([openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:146-173]()).
For details, see [Glossary and Domain Management UI](#4.4).

### Activity Feed and Rich Text Editor
Integrates Quill.js and TipTap for rich text capabilities. The UI uses `@tiptap/core` and various extensions to support mentions, tables, and task lists ([package.json:88-100]()).
For details, see [Activity Feed and Rich Text Editor](#4.5).

### Playwright End-to-End Testing
A robust E2E suite that uses Playwright for browser testing. It includes scripts for running, opening, and codegen of tests ([package.json:43-45]()).
For details, see [Playwright End-to-End Testing](#4.6).

### Data Asset Detail Pages and Lineage UI
Covers the visualization of metadata for Tables, Topics, and other entities. The lineage graph is a core feature built with **React Flow** ([package.json:159]()) and **ELK layout**.
For details, see [Data Asset Detail Pages and Lineage UI](#4.7).

### Data Quality and Profiler UI
Visualizes data quality trends and test case results. The UI interacts with the `DataQualityIcon` and `IncidentMangerIcon` sections ([openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:93-120]()).
For details, see [Data Quality and Profiler UI](#4.8).

### Bulk Import/Export and CSV Operations
Handles complex metadata updates through CSV files, utilized for entities like Glossaries and Database Services.
For details, see [Bulk Import/Export and CSV Operations](#4.9).

### Data Contracts UI
Documents the implementation of data contracts within the UI, allowing users to define schema, semantic, and security rules for data assets.
For details, see [Data Contracts UI](#4.10).

Sources:
- [openmetadata-ui/src/main/resources/ui/vite.config.ts:39-61]()
- [openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts:14-43]()
- [openmetadata-ui/src/main/resources/ui/package.json:81-100]()
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx:53-158]()

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-ui/src/main/resources/ui/playwright/constant/conditionalPermissions.ts](openmetadata-ui/src/main/resources/ui/playwright/constant/conditionalPermissions.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/TableSearch.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/TableSearch.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ServiceListing.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ServiceListing.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/Entity.interface.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/Entity.interface.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/DatabaseServiceClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/DatabaseServiceClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/MessagingServiceClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/MessagingServiceClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/MetadataServiceClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/MetadataServiceClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/MlmodelServiceClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/MlmodelServiceClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/PipelineServiceClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/service/PipelineServiceClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/glossary/Glossary.interface.ts](openmetadata-ui/src/main/resources/ui/playwright/support/glossary/Glossary.interface.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/glossary/Glossary.ts](openmetadata-ui/src/main/resources/ui/playwright/support/glossary/Glossary.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/glossary/GlossaryTerm.ts](openmetadata-ui/src/main/resources/ui/playwright/support/glossary/GlossaryTerm.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/service.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/service.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQuality.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQuality.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestSuite/TestSuiteList/TestSuites.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestSuite/TestSuiteList/TestSuites.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestSuite/TestSuiteList/TestSuites.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestSuite/TestSuiteList/TestSuites.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Services/Services.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Services/Services.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Services/Services.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Services/Services.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/ServiceDocPanel/ServiceDocPanel.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/ServiceDocPanel/ServiceDocPanel.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/hooks/currentUserStore/useCurrentUserStore.ts](openmetadata-ui/src/main/resources/ui/src/hooks/currentUserStore/useCurrentUserStore.ts)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/de-de.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/de-de.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/gl-es.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/gl-es.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/he-he.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/he-he.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/ko-kr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/ko-kr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/mr-in.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/mr-in.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/nl-nl.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/nl-nl.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/pr-pr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/pr-pr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-pt.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-pt.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/th-th.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/th-th.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/tr-tr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/tr-tr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json)
- [openmetadata-ui/src/main/resources/ui/src/pages/DataQuality/DataQualityProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/DataQuality/DataQualityProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/DataQuality/DataQualityProvider.tsx](openmetadata-ui/src/main/resources/ui/src/pages/DataQuality/DataQualityProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/ServiceVersionPage/ServiceVersionMainTabContent.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/ServiceVersionPage/ServiceVersionMainTabContent.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/setupTests.js](openmetadata-ui/src/main/resources/ui/src/setupTests.js)
- [openmetadata-ui/src/main/resources/ui/src/utils/Database/Database.util.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Database/Database.util.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Database/Database.util.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Database/Database.util.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DatabaseSchemaClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/DatabaseSchemaClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/DatabaseSchemaDetailsUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DatabaseSchemaDetailsUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DatabaseSchemaDetailsUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DatabaseSchemaDetailsUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DatabaseServiceUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DatabaseServiceUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/i18next/LocalUtil.interface.ts](openmetadata-ui/src/main/resources/ui/src/utils/i18next/LocalUtil.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/i18next/i18nextUtil.ts](openmetadata-ui/src/main/resources/ui/src/utils/i18next/i18nextUtil.ts)

</details>



## Purpose and Scope

The internationalization (i18n) system provides comprehensive multi-language support for the OpenMetadata UI, enabling localized user experiences across 11 core supported languages. This system manages UI string translations, supports browser language detection, and maintains user language preferences throughout the application using the `react-i18next` framework.

For information about the overall UI build system and dependencies, see [Build System and Dependencies](#4.2). For details about UI components that consume these translations, see [Component Architecture and State Management](#4.3).

## System Architecture

The internationalization system is structured as a collection of JSON language bundles located in `openmetadata-ui/src/main/resources/ui/src/locale/languages/`. The architecture utilizes `i18next` for core logic and `react-i18next` for React component integration.

### i18n Data Flow

The following diagram illustrates how translation keys move from JSON bundles to the rendered UI.

```mermaid
graph TB
    subgraph "Language Bundles (.json)"
        EnUS["en-us.json<br/>(Base/Source)"]
        FrFR["fr-fr.json"]
        ZhCN["zh-cn.json"]
        JaJP["ja-jp.json"]
        PtBR["pt-br.json"]
        Others["+ 5 more languages"]
    end
    
    subgraph "Core Integration Layer"
        i18nUtil["i18nextUtil.ts<br/>(Configuration)"]
        LocalUtil["LocalUtil.ts<br/>(Language Logic)"]
        LanguageDetector["Browser Language<br/>Detector"]
    end
    
    subgraph "React Context"
        I18nextProvider["I18nextProvider"]
        useTranslation["useTranslation Hook"]
        TransComponent["Trans Component"]
    end
    
    subgraph "Code Entities"
        TabsLabel["TabsLabel.component.tsx"]
        ServiceUtils["ServiceUtils.tsx"]
        DatabaseUtil["Database.util.tsx"]
    end

    EnUS --> i18nUtil
    FrFR --> i18nUtil
    ZhCN --> i18nUtil
    
    i18nUtil --> I18nextProvider
    LanguageDetector --> LocalUtil
    LocalUtil --> i18nUtil
    
    I18nextProvider --> useTranslation
    useTranslation --> TabsLabel
    useTranslation --> ServiceUtils
    useTranslation --> DatabaseUtil
    TransComponent --> DatabaseUtil
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/utils/i18next/i18nextUtil.ts:1-20](), [openmetadata-ui/src/main/resources/ui/src/utils/i18next/LocalUtil.interface.ts:1-15](), [openmetadata-ui/src/main/resources/ui/src/components/common/TabsLabel/TabsLabel.component.tsx:15-35]()

## Language Bundle Structure

Each language file follows a consistent JSON schema with nested key hierarchies. This structure allows developers to organize strings by functional area (labels, messages, placeholders).

### Key Categories

| Category | Purpose | Example Key |
| :--- | :--- | :--- |
| `label` | Primary UI text for buttons, headers, and fields. | `label.add-entity` |
| `message` | User feedback, error messages, and alerts. | `message.entity-added-successfully` |
| `placeholder` | Form input hints. | `placeholder.enter-entity-name` |
| `tooltip` | Hover information text. | `tooltip.edit-description` |

### Key Naming Conventions

The system uses a suffix-based naming convention to handle different grammatical cases and UI contexts:
*   **Lowercase:** `-lowercase` (e.g., `activity-lowercase`) [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json:39]()
*   **Plural:** `-plural` (e.g., `alert-plural`) [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json:108]()
*   **Uppercase:** `-uppercase` (e.g., `active-uppercase`) [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json:32]()
*   **Interpolated:** Uses `{{variable}}` syntax (e.g., `add-a-entity`: "Add a {{entity}}") [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json:42]()

**Sources:** [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json:1-100](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json:1-100]()

## Implementation and Key Functions

The system is managed through several utility classes and hooks that bridge the gap between static JSON files and dynamic UI components.

### Core Utilities

1.  **`i18nextUtil.ts`**: Configures the `i18next` instance, including fallback languages, namespace management, and interpolation settings. [openmetadata-ui/src/main/resources/ui/src/utils/i18next/i18nextUtil.ts:1-15]()
2.  **`LocalUtil.ts`**: Implements `LocalUtil` which manages the active language state and persists user preferences. [openmetadata-ui/src/main/resources/ui/src/utils/i18next/LocalUtil.interface.ts:1-15]()
3.  **`useCurrentUserStore`**: A Zustand store that tracks the `language` preference of the currently authenticated user. [openmetadata-ui/src/main/resources/ui/src/hooks/currentUserStore/useCurrentUserStore.ts:15-25]()

### UI Usage Example: `TabsLabel`

The `TabsLabel` component demonstrates how localization is applied to tab headers using the `t` function from `useTranslation`.

```typescript
// Example usage in TabsLabel.component.tsx
const { t } = useTranslation();
return (
  <span className="tabs-label">
    {t(labelKey)} 
    {count !== undefined && <span className="count">{count}</span>}
  </span>
);
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/common/TabsLabel/TabsLabel.component.tsx:20-40](), [openmetadata-ui/src/main/resources/ui/src/utils/i18next/LocalUtil.interface.ts:1-15]()

## Supported Languages

The system currently supports 11 primary languages. The English (`en-us`) bundle serves as the source of truth for all keys.

| Language Code | Language | Source File |
| :--- | :--- | :--- |
| `en-us` | English (US) | `en-us.json` |
| `fr-fr` | French | `fr-fr.json` |
| `zh-cn` | Chinese (Simplified) | `zh-cn.json` |
| `ja-jp` | Japanese | `ja-jp.json` |
| `pt-br` | Portuguese (Brazil) | `pt-br.json` |
| `es-es` | Spanish | `es-es.json` |
| `ru-ru` | Russian | `ru-ru.json` |
| `de-de` | German | `de-de.json` |
| `nl-nl` | Dutch | `nl-nl.json` |
| `he-he` | Hebrew | `he-he.json` |
| `th-th` | Thai | `th-th.json` |
| `pt-pt` | Portuguese (Portugal) | `pt-pt.json` |
| `ko-kr` | Korean | `ko-kr.json` |
| `mr-in` | Marathi | `mr-in.json` |
| `tr-tr` | Turkish | `tr-tr.json` |
| `pr-pr` | Persian | `pr-pr.json` |
| `gl-es` | Galician | `gl-es.json` |

**Sources:** [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/he-he.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-pt.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/ko-kr.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/mr-in.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/tr-tr.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/pr-pr.json:1-10](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/gl-es.json:1-10]()

## Code Entity Localization Mapping

This section bridges natural language concepts to specific code entities and their corresponding localization logic.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TableTerm["'Table'"]
        SchemaTerm["'Schema'"]
        ConstraintTerm["'Primary Key'"]
        ServiceTerm["'Service'"]
        TestSuiteTerm["'Test Suite'"]
    end

    subgraph "Code Entity Space"
        DBUtil["Database.util.tsx"]
        DBSchemaUtil["DatabaseSchemaDetailsUtils.tsx"]
        TableConstraintModal["TableConstraintsModal.component.tsx"]
        ServiceListing["ServiceListing.spec.ts"]
        TestSuitesComponent["TestSuites.component.tsx"]
    end

    subgraph "i18n Key Space"
        KeyTable["label.table"]
        KeySchema["label.database-schema"]
        KeyPK["label.primary-key"]
        KeyService["label.service"]
        KeyTestSuite["label.test-suite"]
    end

    TableTerm -- "localized by" --> KeyTable
    KeyTable -- "used in" --> DBUtil
    
    SchemaTerm -- "localized by" --> KeySchema
    KeySchema -- "used in" --> DBSchemaUtil
    
    ConstraintTerm -- "localized by" --> KeyPK
    KeyPK -- "used in" --> TableConstraintModal

    ServiceTerm -- "localized by" --> KeyService
    KeyService -- "used in" --> ServiceListing

    TestSuiteTerm -- "localized by" --> KeyTestSuite
    KeyTestSuite -- "used in" --> TestSuitesComponent
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/utils/Database/Database.util.tsx:45-60](), [openmetadata-ui/src/main/resources/ui/src/utils/DatabaseSchemaDetailsUtils.tsx:20-40](), [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestSuite/TestSuiteList/TestSuites.component.tsx:1-10](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ServiceListing.spec.ts:1-10]()

### Advanced Localization Logic

Some utilities perform complex string manipulation to ensure correct localization for dynamic services. For example, `ServiceUtils.tsx` handles the display of service-specific labels by combining base keys with dynamic service types.

*   **`ServiceUtils.tsx`**: Contains `getServiceLabel`, which maps internal service names to localized labels. [openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtils.tsx:25-45]()
*   **`DatabaseServiceUtils.tsx`**: Manages localization for database-specific metadata, such as driver names and connection types. [openmetadata-ui/src/main/resources/ui/src/utils/DatabaseServiceUtils.tsx:30-55]()

**Sources:** [openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtils.tsx:1-50](), [openmetadata-ui/src/main/resources/ui/src/utils/DatabaseServiceUtils.test.tsx:1-60]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/pom.xml](common/pom.xml)
- [openmetadata-clients/openmetadata-java-client/pom.xml](openmetadata-clients/openmetadata-java-client/pom.xml)
- [openmetadata-clients/pom.xml](openmetadata-clients/pom.xml)
- [openmetadata-dist/pom.xml](openmetadata-dist/pom.xml)
- [openmetadata-service/pom.xml](openmetadata-service/pom.xml)
- [openmetadata-shaded-deps/elasticsearch-dep/pom.xml](openmetadata-shaded-deps/elasticsearch-dep/pom.xml)
- [openmetadata-shaded-deps/opensearch-dep/pom.xml](openmetadata-shaded-deps/opensearch-dep/pom.xml)
- [openmetadata-shaded-deps/pom.xml](openmetadata-shaded-deps/pom.xml)
- [openmetadata-spec/pom.xml](openmetadata-spec/pom.xml)
- [openmetadata-ui-core-components/CLAUDE.md](openmetadata-ui-core-components/CLAUDE.md)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts](openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx](openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/package.json](openmetadata-ui-core-components/src/main/resources/ui/package.json)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css)
- [openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts](openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/yarn.lock](openmetadata-ui-core-components/src/main/resources/ui/yarn.lock)
- [openmetadata-ui/pom.xml](openmetadata-ui/pom.xml)
- [openmetadata-ui/src/main/resources/ui/.vscode/settings.json](openmetadata-ui/src/main/resources/ui/.vscode/settings.json)
- [openmetadata-ui/src/main/resources/ui/jest.config.js](openmetadata-ui/src/main/resources/ui/jest.config.js)
- [openmetadata-ui/src/main/resources/ui/json2ts.sh](openmetadata-ui/src/main/resources/ui/json2ts.sh)
- [openmetadata-ui/src/main/resources/ui/package.json](openmetadata-ui/src/main/resources/ui/package.json)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts)
- [openmetadata-ui/src/main/resources/ui/src/index.tsx](openmetadata-ui/src/main/resources/ui/src/index.tsx)
- [openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/index.ts](openmetadata-ui/src/main/resources/ui/src/styles/index.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css](openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css)
- [openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js](openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js)
- [openmetadata-ui/src/main/resources/ui/vite.config.ts](openmetadata-ui/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui/src/main/resources/ui/yarn.lock](openmetadata-ui/src/main/resources/ui/yarn.lock)
- [package.json](package.json)
- [pom.xml](pom.xml)
- [yarn.lock](yarn.lock)

</details>



The OpenMetadata UI build system uses Yarn 1.22.0 for dependency management, Vite 7.3.2 for bundling, and Jest for testing. The system manages runtime and development dependencies defined in [openmetadata-ui/src/main/resources/ui/package.json](), with exact versions locked in the extensive [openmetadata-ui/src/main/resources/ui/yarn.lock]().

The build process transforms TypeScript/React source files through Vite's ESM-based pipeline, generating optimized production bundles with code splitting, compression, and runtime path injection.

## Build Pipeline Architecture

The build system utilizes `yarn` for dependency resolution, `vite` for development and production bundling, and `jest` for unit testing. The pipeline processes TypeScript, React, and CSS/Less source files through a plugin-based transformation system.

### Build Pipeline Overview

```mermaid
flowchart TD
    subgraph "Dependency Resolution"
        packageJson["package.json<br/>Dependencies & Scripts"]
        yarnLock["yarn.lock<br/>Frozen Lockfile"]
        nodeModules["node_modules/<br/>Installed packages"]
    end

    subgraph "Source Files"
        srcIndex["src/index.tsx<br/>Application entry"]
        components["src/components/**/*.tsx<br/>React components"]
        lessFiles["**/*.less<br/>Stylesheets"]
        coreComponents["@openmetadata/ui-core-components<br/>Linked local package"]
    end

    subgraph "Build Tools"
        viteConfig["vite.config.ts<br/>defineConfig"]
        jestConfig["jest.config.js<br/>ts-jest transform"]
        tsConfig["tsconfig.json<br/>TypeScript options"]
    end

    subgraph "Vite Plugins"
        pluginReact["@vitejs/plugin-react<br/>JSX transform"]
        pluginSvgr["vite-plugin-svgr<br/>SVG to React"]
        pluginCompression["vite-plugin-compression<br/>gzip/brotli output"]
        pluginPolyfills["vite-plugin-node-polyfills<br/>Process/Buffer"]
        pluginTailwind["@tailwindcss/vite<br/>Utility CSS"]
    end

    subgraph "Build Outputs"
        devServer["Dev Server<br/>localhost:3000<br/>HMR & Proxy"]
        distAssets["dist/assets/<br/>Chunked bundles<br/>index.html"]
        testResults["Test Results<br/>coverage/"]
    end

    packageJson --> yarnLock
    yarnLock --> nodeModules
    
    srcIndex --> viteConfig
    components --> viteConfig
    lessFiles --> viteConfig
    coreComponents --> viteConfig
    
    viteConfig --> pluginReact
    viteConfig --> pluginSvgr
    viteConfig --> pluginCompression
    viteConfig --> pluginPolyfills
    viteConfig --> pluginTailwind
    
    pluginReact --> devServer
    pluginReact --> distAssets
    
    jestConfig --> testResults
```

Sources:
- [openmetadata-ui/src/main/resources/ui/package.json:1-54]()
- [openmetadata-ui/src/main/resources/ui/vite.config.ts:17-92]()
- [openmetadata-ui/src/main/resources/ui/yarn.lock:1-32]()

## Dependency Management

Yarn 1.22.0 manages all package dependencies with exact version resolution. The system enforces Node.js >= 22.0.0 as specified in [openmetadata-ui/src/main/resources/ui/package.json:5-8]().

### Dual UI Library Setup

OpenMetadata employs a dual UI library strategy, utilizing both **Ant Design** and **MUI (Material UI)**. Ant Design serves as the primary legacy component library, while MUI is used for newer, standardized core components.

| Library | Version | Usage |
|---------|---------|-------|
| `antd` | `4.24.16` | Legacy layouts, tables, and forms [openmetadata-ui/src/main/resources/ui/package.json:104]() |
| `@mui/material` | `^7.3.1` | Modern UI components and theme system [openmetadata-ui/src/main/resources/ui/package.json:76]() |
| `@openmetadata/ui-core-components` | `link:...` | Shared internal component library [openmetadata-ui/src/main/resources/ui/package.json:81]() |

### Key Dependency Categories

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **React Core** | `react` | `^18.2.0` | UI framework [openmetadata-ui/src/main/resources/ui/package.json:137]() |
| **Rich Text** | `react-quill-new` | `^3.4.0` | Activity feed editor [openmetadata-ui/src/main/resources/ui/package.json:155]() |
| | `@tiptap/core` | `^2.3.0` | Headless editor framework [openmetadata-ui/src/main/resources/ui/package.json:88]() |
| **Charts** | `recharts` | `2.10.3` | Data insights and profiling [openmetadata-ui/src/main/resources/ui/package.json:161]() |
| **Lineage** | `reactflow` | `^11.10.2` | Lineage graph visualization [openmetadata-ui/src/main/resources/ui/package.json:159]() |
| **Styling** | `less` | `^4.1.3` | Style preprocessor [openmetadata-ui/src/main/resources/ui/package.json:239]() |

### Dependency Resolutions for Security

The `resolutions` field in [openmetadata-ui/src/main/resources/ui/package.json:273-296]() and [openmetadata-ui-core-components/src/main/resources/ui/package.json:154-161]() forces specific versions to address vulnerabilities and ensure consistency:

```json
"resolutions": {
  "ws": "8.17.1",
  "micromatch": "4.0.8",
  "semver": "7.5.2",
  "lodash": "4.18.1",
  "rollup": "4.34.8"
}
```

Sources:
- [openmetadata-ui/src/main/resources/ui/package.json:55-168]()
- [openmetadata-ui/src/main/resources/ui/package.json:273-296]()
- [openmetadata-ui-core-components/src/main/resources/ui/package.json:154-161]()

## Vite Build Configuration

The configuration in [openmetadata-ui/src/main/resources/ui/vite.config.ts]() manages the development server and production build pipeline.

### Runtime Path Injection
OpenMetadata uses a unique mechanism to handle base paths. The `vite.config.ts` includes a custom `html-transform` plugin that replaces asset paths with a `${basePath}` placeholder [openmetadata-ui/src/main/resources/ui/vite.config.ts:39-61](). This placeholder is then dynamically replaced at runtime by the Java backend to support deployment under different sub-paths.

### Production Optimizations
Production builds utilize the following features:
- **Minification**: Uses `esbuild` for both JS and CSS [openmetadata-ui/src/main/resources/ui/vite.config.ts:177-178]().
- **Compression**: Generates both `.gz` (gzip) and `.br` (Brotli) assets [openmetadata-ui/src/main/resources/ui/vite.config.ts:73-91]().
- **Manual Chunking**: Dependencies are split into logical groups like `vendor-antd` and `vendor-untitled-icons` to improve caching [openmetadata-ui/src/main/resources/ui/vite.config.ts:195-208]().

### Development Proxy
The dev server proxies API requests to the backend (defaulting to `http://localhost:8585/`) to avoid CORS issues during development [openmetadata-ui/src/main/resources/ui/vite.config.ts:147-153]().

Sources:
- [openmetadata-ui/src/main/resources/ui/vite.config.ts:39-91]()
- [openmetadata-ui/src/main/resources/ui/vite.config.ts:147-208]()

## Build Scripts and Automation

Scripts in [openmetadata-ui/src/main/resources/ui/package.json:14-54]() automate the development lifecycle.

### Core Lifecycle Scripts
- `preinstall`: Orchestrates the build of `ui-core-components` before the main UI installation [openmetadata-ui/src/main/resources/ui/package.json:19]().
- `build-check`: Executes `js-antlr` and `parse-schema` to generate code from metadata specifications [openmetadata-ui/src/main/resources/ui/package.json:24]().
- `ui-checkstyle`: A comprehensive command that runs import organization, linting, formatting, and documentation generation [openmetadata-ui/src/main/resources/ui/package.json:50]().

### Code Generation
- `js-antlr`: Generates JavaScript parsers from Antlr4 grammars defined in the `openmetadata-spec` module [openmetadata-ui/src/main/resources/ui/package.json:29]().
- `parse-schema`: Executes `parseSchemas.js` to convert JSON schemas into TypeScript interfaces [openmetadata-ui/src/main/resources/ui/package.json:28]().

Sources:
- [openmetadata-ui/src/main/resources/ui/package.json:14-54]()
- [openmetadata-ui/src/main/resources/ui/package.json:81]()

## UI Core Components Build

The `@openmetadata/ui-core-components` package is a standalone library within the repository that uses its own Vite configuration.

### Package Configuration
- **Type**: Module [openmetadata-ui-core-components/src/main/resources/ui/package.json:8]().
- **Exports**: Provides specific entry points for `theme`, `colors`, `components`, and `utils` [openmetadata-ui-core-components/src/main/resources/ui/package.json:9-36]().
- **Peer Dependencies**: Relies on MUI version `>=7.0.0` and React `>=18.0.0` [openmetadata-ui-core-components/src/main/resources/ui/package.json:80-103]().

### Build Command
The library is built using `vite build`, which generates CommonJS and ES module distributions in the `dist/` directory [openmetadata-ui-core-components/src/main/resources/ui/package.json:59]().

Sources:
- [openmetadata-ui-core-components/src/main/resources/ui/package.json:1-103]()
- [openmetadata-ui-core-components/src/main/resources/ui/package.json:59]()

## Backend Dependency Shading

To avoid classpath conflicts in the Java backend, certain dependencies are shaded.

```mermaid
flowchart LR
    subgraph "Shaded Modules"
        OS_Deps["opensearch-deps"]
        ES_Deps["elasticsearch-deps"]
    end
    
    subgraph "Relocations"
        Pattern1["org.opensearch"]
        Pattern2["org.apache.lucene"]
    end
    
    OS_Deps -- "maven-shade-plugin" --> Pattern1
    OS_Deps -- "maven-shade-plugin" --> Pattern2
    Pattern1 -- "relocated to" --> Shaded1["os.org.opensearch"]
    Pattern2 -- "relocated to" --> Shaded2["os.org.apache.lucene"]
```

The `opensearch-deps` module uses the `maven-shade-plugin` to relocate OpenSearch and Lucene packages to an `os.` prefix [openmetadata-shaded-deps/opensearch-dep/pom.xml:100-145](). This ensures the `openmetadata-service` can include specific client versions without conflicting with other libraries on the runtime classpath [openmetadata-service/pom.xml:146-154]().

Sources:
- [openmetadata-shaded-deps/opensearch-dep/pom.xml:100-145]()
- [openmetadata-service/pom.xml:146-154]()

---

# Page: Component Architecture and State Management

# Component Architecture and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ingestion/src/metadata/readers/dataframe/reader_factory.py](ingestion/src/metadata/readers/dataframe/reader_factory.py)
- [ingestion/tests/integration/datalake/resources/names.jsonl](ingestion/tests/integration/datalake/resources/names.jsonl)
- [ingestion/tests/unit/readers/test_df_reader.py](ingestion/tests/unit/readers/test_df_reader.py)
- [ingestion/tests/unit/resources/datalake/employees.jsonl](ingestion/tests/unit/resources/datalake/employees.jsonl)
- [ingestion/tests/unit/resources/datalake/transactions_separator.csv](ingestion/tests/unit/resources/datalake/transactions_separator.csv)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/datamodels/DashboardDataModelMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/datamodels/DashboardDataModelMapper.java)
- [openmetadata-spec/src/main/resources/json/schema/api/data/createDashboardDataModel.json](openmetadata-spec/src/main/resources/json/schema/api/data/createDashboardDataModel.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/data/dashboardDataModel.json](openmetadata-spec/src/main/resources/json/schema/entity/data/dashboardDataModel.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/data/table.json](openmetadata-spec/src/main/resources/json/schema/entity/data/table.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/databaseService.json](openmetadata-spec/src/main/resources/json/schema/entity/services/databaseService.json)
- [openmetadata-ui-core-components/CLAUDE.md](openmetadata-ui-core-components/CLAUDE.md)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts](openmetadata-ui-core-components/src/main/resources/ui/.storybook/main.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx](openmetadata-ui-core-components/src/main/resources/ui/.storybook/preview.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/package.json](openmetadata-ui-core-components/src/main/resources/ui/package.json)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/cell.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-input.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/date-range-picker.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-calendar.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/date-picker/range-preset.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/pagination/pagination-base.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/application/table/table.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/box/box.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/box/box.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/skeleton/skeleton.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/components/base/tooltip/tooltip.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/CheckboxIcons.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx](openmetadata-ui-core-components/src/main/resources/ui/src/stories/Table.stories.tsx)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/globals.css)
- [openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css](openmetadata-ui-core-components/src/main/resources/ui/src/styles/storybook.css)
- [openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts](openmetadata-ui-core-components/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui-core-components/src/main/resources/ui/yarn.lock](openmetadata-ui-core-components/src/main/resources/ui/yarn.lock)
- [openmetadata-ui/src/main/resources/ui/.vscode/settings.json](openmetadata-ui/src/main/resources/ui/.vscode/settings.json)
- [openmetadata-ui/src/main/resources/ui/jest.config.js](openmetadata-ui/src/main/resources/ui/jest.config.js)
- [openmetadata-ui/src/main/resources/ui/json2ts.sh](openmetadata-ui/src/main/resources/ui/json2ts.sh)
- [openmetadata-ui/src/main/resources/ui/package.json](openmetadata-ui/src/main/resources/ui/package.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CuratedAssets.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CuratedAssets.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/NavigationBlocker.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/NavigationBlocker.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/metric.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/metric.ts)
- [openmetadata-ui/src/main/resources/ui/src/App.tsx](openmetadata-ui/src/main/resources/ui/src/App.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/AppContainer/app-container.less](openmetadata-ui/src/main/resources/ui/src/components/AppContainer/app-container.less)
- [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/Extensions/text-highlight-view.ts](openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/Extensions/text-highlight-view.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/ExploreSearchCard.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/ExploreSearchCard.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/ExploreSearchCard.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/ExploreSearchCard.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/ExploreSearchCard.tsx](openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/ExploreSearchCard.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/explore-search-card.less](openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreSearchCard/explore-search-card.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Modals/UnsavedChangesModal/UnsavedChangesModal.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Modals/UnsavedChangesModal/UnsavedChangesModal.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseHomeModal/customise-home-modal.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseHomeModal/customise-home-modal.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/CustomiseSearchBar.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/CustomiseSearchBar.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/customise-landing-page-header.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomiseLandingPageHeader/customise-landing-page-header.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizablePageHeader/CustomizablePageHeader.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizablePageHeader/CustomizablePageHeader.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/CustomizableComponents/CustomizeMyData/CustomizeMyData.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/left-sidebar.less](openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/left-sidebar.less)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/AddEditPersona/AddEditPersona.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/AddEditPersona/AddEditPersona.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/SearchSettings/SearchPreview/SearchPreview.tsx](openmetadata-ui/src/main/resources/ui/src/components/SearchSettings/SearchPreview/SearchPreview.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/SearchedData/SearchedData.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/SearchedData/SearchedData.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/SearchedData/SearchedData.tsx](openmetadata-ui/src/main/resources/ui/src/components/SearchedData/SearchedData.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/users.less](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/users.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/NavigationBlocker/NavigationBlocker.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Table/TableV2Utils.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Form.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Form.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/LeftSidebar.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Services.constant.ts](openmetadata-ui/src/main/resources/ui/src/constants/Services.constant.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/mockTourData.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/mockTourData.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/api/data/bulkCreateTable.ts](openmetadata-ui/src/main/resources/ui/src/generated/api/data/bulkCreateTable.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/api/data/createContainer.ts](openmetadata-ui/src/main/resources/ui/src/generated/api/data/createContainer.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/api/data/createDashboardDataModel.ts](openmetadata-ui/src/main/resources/ui/src/generated/api/data/createDashboardDataModel.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/api/data/createTable.ts](openmetadata-ui/src/main/resources/ui/src/generated/api/data/createTable.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/profilerConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/profilerConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/data/container.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/data/container.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/data/dashboardDataModel.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/data/dashboardDataModel.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/data/database.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/data/database.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/data/databaseSchema.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/data/databaseSchema.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/data/storedProcedure.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/data/storedProcedure.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/entity/data/table.ts](openmetadata-ui/src/main/resources/ui/src/generated/entity/data/table.ts)
- [openmetadata-ui/src/main/resources/ui/src/hooks/useWelcomeStore.ts](openmetadata-ui/src/main/resources/ui/src/hooks/useWelcomeStore.ts)
- [openmetadata-ui/src/main/resources/ui/src/index.tsx](openmetadata-ui/src/main/resources/ui/src/index.tsx)
- [openmetadata-ui/src/main/resources/ui/src/mocks/CustomizablePage.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/CustomizablePage.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/MyDataPage.mock.tsx](openmetadata-ui/src/main/resources/ui/src/mocks/MyDataPage.mock.tsx)
- [openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/Service.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/MyDataPage/MyDataPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/styles/index.ts](openmetadata-ui/src/main/resources/ui/src/styles/index.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css](openmetadata-ui/src/main/resources/ui/src/styles/tailwind.css)
- [openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js](openmetadata-ui/src/main/resources/ui/src/test/unit/mocks/reactColumnResize.mock.js)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CustomizableLandingPageUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtilClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/EntityUtilClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtilClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/EntityUtilClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/LeftSidebarClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/SearchClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/SearchClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/SearchClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/SearchClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtilClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/ServiceUtilClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/TourUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/TourUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/mocks/EntityUtils.mock.ts](openmetadata-ui/src/main/resources/ui/src/utils/mocks/EntityUtils.mock.ts)
- [openmetadata-ui/src/main/resources/ui/vite.config.ts](openmetadata-ui/src/main/resources/ui/vite.config.ts)
- [openmetadata-ui/src/main/resources/ui/yarn.lock](openmetadata-ui/src/main/resources/ui/yarn.lock)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



OpenMetadata UI is a sophisticated React application built with TypeScript, utilizing a hierarchical component structure, centralized state management with Zustand, and a robust routing system. The architecture is designed to handle complex metadata relationships, domain-driven filtering, and diverse authentication providers.

## 1. Component Hierarchy and Application Shell

The application is wrapped in several providers that manage global concerns such as theming, permissions, and authentication. The core layout is managed by `AppContainer` and `AppRouter`.

### 1.1 Core Layout Architecture
The UI follows a standard shell pattern where the `NavBar` and `LeftSidebar` remain constant while the main content area updates based on the route.

```mermaid
graph TD
    subgraph "Application Root"
        App["App.tsx"] --> AuthProvider["AuthProvider"]
        AuthProvider --> PermissionProvider["PermissionProvider"]
        PermissionProvider --> AppContainer["AppContainer"]
    end

    subgraph "Layout Shell (AppContainer)"
        AppContainer --> NavBar["NavBar"]
        AppContainer --> ContentArea["Main Content Area"]
        AppContainer --> LeftSidebar["LeftSidebar"]
    end

    subgraph "Routing (AppRouter)"
        ContentArea --> AuthenticatedAppRouter["AuthenticatedAppRouter"]
        AuthenticatedAppRouter --> EntityPages["Entity Detail Pages (Table, Dashboard, etc.)"]
        AuthenticatedAppRouter --> GovernancePages["Governance (Glossary, Domain)"]
        AuthenticatedAppRouter --> AdminPages["Settings & Administration"]
    end

    subgraph "Navigation Components"
        NavBar --> DomainSelector["DomainSelectableList"]
        NavBar --> GlobalSearch["GlobalSearchBar"]
        LeftSidebar --> NavItems["SidebarItem (Explore, Quality, etc.)"]
    end
```

Sources:
- [openmetadata-ui/src/main/resources/ui/src/App.tsx:14-23]()
- [openmetadata-ui/src/main/resources/ui/src/components/AppContainer/app-container.less]()
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:1-193]()

## 2. State Management with Zustand

OpenMetadata utilizes **Zustand** for lightweight, performant state management. Unlike Redux, Zustand allows for multiple specialized stores, reducing unnecessary re-renders.

### 2.1 Key Stores and Their Roles

| Store Name | Hook Name | Purpose |
| :--- | :--- | :--- |
| **Application Store** | `useApplicationStore` | Manages global app state: user profile, authentication status, and app configuration. |
| **Domain Store** | `useDomainStore` | Tracks the currently active `activeDomain` for global filtering. |
| **Glossary Store** | `useGlossaryStore` | Manages state for glossary terms, including lazy-loading hierarchies. |

### 2.2 Application Store Implementation
The `useApplicationStore` is the primary source of truth for the logged-in user and authentication configuration fetched from the backend.

```mermaid
graph LR
    subgraph "Code Entity: useApplicationStore"
        State["State: currentUser, authConfig, isAuthenticating"]
        Actions["Actions: setCurrentUser(), setAuthConfig(), setIsAuthenticated()"]
    end

    AuthProvider["AuthProvider.tsx"] -- "calls" --> Actions
    NavBar["NavBar.tsx"] -- "consumes" --> State
    AppRouter["AppRouter.tsx"] -- "consumes" --> State
```

Sources:
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.tsx:36-44]()
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:43-45]()

## 3. Routing and Navigation

The routing system handles complex URL structures, including deep-linked entity tabs and sub-paths.

### 3.1 Custom Hooks and Base Path Handling
The UI uses `useCustomLocation` and `useFqn` hooks to interact with the URL. The `BASE_PATH` (or `subPath`) is dynamically handled to support deployments under non-root contexts.

- **`useCustomLocation`**: A wrapper around `useLocation` that provides path-aware logic. [openmetadata-ui/src/main/resources/ui/src/hooks/useCustomLocation/useCustomLocation.ts:1-20]()
- **`getBasePath()`**: Utility function in `HistoryUtils.ts` that determines the application's root path.
- **`ROUTES`**: Centralized constant mapping for all application paths. [openmetadata-ui/src/main/resources/ui/src/constants/constants.ts:33-40]()

### 3.2 Dynamic Route Parameters
Routes often include placeholders like `:fqn` (Fully Qualified Name) and `:entityType`.

```typescript
// Example from ROUTES constant
EXPLORE_WITH_TAB: `/explore/${PLACEHOLDER_ROUTE_TAB}`,
SERVICE: `/service/${PLACEHOLDER_ROUTE_SERVICE_CAT}/${PLACEHOLDER_ROUTE_FQN}`,
```

Sources:
- [openmetadata-ui/src/main/resources/ui/src/constants/constants.ts:33-40]()
- [openmetadata-ui/src/main/resources/ui/src/hooks/useCustomLocation/useCustomLocation.ts:1-20]()
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:37-37]()

## 4. API Client and Domain Filtering

OpenMetadata uses a centralized `axiosClient` for all REST API interactions. A key architectural feature is the automatic injection of domain filters.

### 4.1 `withDomainFilter` Interceptor
To support the "Domain-scoped view," the application uses an Axios interceptor defined in `DomainUtils.tsx`. This interceptor automatically appends the `activeDomain` to outgoing GET requests.

- **Search Queries**: If `activeDomain` is set, the interceptor modifies the `query_filter` parameter to include a `bool` filter for the domain FQN.
- **Entity Requests**: Appends a `domain` query parameter to standard entity fetch requests.

```mermaid
graph TD
    UI["UI Component (e.g., TableDetailsPage)"] -- "Calls API" --> RestClient["axiosClient (rest/index.ts)"]
    RestClient -- "Triggers Interceptor" --> withDomainFilter["withDomainFilter (DomainUtils.tsx)"]
    withDomainFilter -- "Reads State" --> DomainStore["useDomainStore.activeDomain"]
    withDomainFilter -- "Modifies Config" --> OutgoingRequest["Final API Request with ?domain=..."]
```

Sources:
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.tsx:151-162]()

## 5. Authentication Architecture

The `AuthProvider` component acts as a bridge between the application and various SSO providers (Google, Azure, Okta, Auth0, Custom OIDC, LDAP/Basic).

### 5.1 Authenticator Implementation
The application uses a "Ref" pattern where the `AuthProvider` holds a reference to a specific Authenticator (e.g., `MsalAuthenticator`, `OidcAuthenticator`).

- **`onLoginHandler`**: Invokes the provider-specific login flow.
- **`handleSuccessfulLogin`**: Once the SSO provider returns a token, this function fetches the user's full profile from the OpenMetadata backend via `getLoggedInUser`.
- **`updateAxiosInterceptors`**: Injects the JWT token into the `Authorization` header for all subsequent API calls.

Sources:
- [openmetadata-ui/src/main/resources/ui/src/components/Auth/AuthProviders/AuthProvider.tsx:39-39]()
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/LeftSidebar/LeftSidebar.component.tsx:39-39]()

## 6. Entity Utility and Common Logic

Metadata operations are supported by extensive utility classes that handle FQN parsing, permission checks, and entity-specific formatting.

- **`EntityUtils.tsx`**: Contains logic for deriving entity names, display names, and paths. [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.tsx:144-149]()
- **`CommonUtils.tsx`**: Provides FQN splitting logic via the `Fqn` class and handles partial name extraction (e.g., `getTableFQNFromColumnFQN`). [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.tsx:95-96]()
- **`PermissionsUtils.ts`**: Implements the logic to check if a user has `EditAll`, `EditDescription`, or `ViewAll` permissions based on their assigned roles and policies.

Sources:
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.tsx:144-149]()
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityUtils.tsx:95-96]()

---

# Page: Glossary and Domain Management UI

# Glossary and Domain Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryTermResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryTermResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/ClassificationResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/ClassificationResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/TagResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/TagResource.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/ValidatorUtilTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/ValidatorUtilTest.java)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DomainFilterQueryFilter.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DomainFilterQueryFilter.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/EntitySummaryPanel.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/EntitySummaryPanel.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/LandingPageWidgets/DomainWidgetFilter.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/LandingPageWidgets/DomainWidgetFilter.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/OntologyExplorer.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/OntologyExplorer.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/OntologyExplorerFilters.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/OntologyExplorerFilters.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/OntologyExplorerIntegration.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/OntologyExplorerIntegration.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/SearchSeparation/SearchSeparationSuite.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/SearchSeparation/SearchSeparationSuite.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ClassificationConditionalRendering.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ClassificationConditionalRendering.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Domains.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Domains.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Glossary.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Glossary.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/ontologyExplorer.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/ontologyExplorer.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Classifications/ClassificationDetails/ClassificationDetails.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Classifications/ClassificationDetails/ClassificationDetails.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Classifications/ClassificationDetails/ClassificationDetails.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Classifications/ClassificationDetails/ClassificationDetails.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Classifications/ClassificationDetails/ClassificationDetails.tsx](openmetadata-ui/src/main/resources/ui/src/components/Classifications/ClassificationDetails/ClassificationDetails.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataProducts/DataProductsDetailsPage/DataProductsDetailsPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataProducts/DataProductsDetailsPage/DataProductsDetailsPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/ColumnDetailPanel/ColumnDetailPanel.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/ColumnDetailPanel/ColumnDetailPanel.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/ColumnDetailPanel/ColumnDetailPanel.less](openmetadata-ui/src/main/resources/ui/src/components/Database/ColumnDetailPanel/ColumnDetailPanel.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Domain/DomainDetailPage/DomainDetailPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Domain/DomainDetailPage/DomainDetailPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Domain/DomainDetailPage/DomainDetailPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Domain/DomainDetailPage/DomainDetailPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityRightPanel/EntityRightPanelVerticalNav.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityRightPanel/EntityRightPanelVerticalNav.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Explore/EntitySummaryPanel/entity-summary-panel.less](openmetadata-ui/src/main/resources/ui/src/components/Explore/EntitySummaryPanel/entity-summary-panel.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryHeader/GlossaryHeader.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryHeader/GlossaryHeader.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/RelatedTerms.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/RelatedTerms.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/assets-tabs.less](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/assets-tabs.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/glossaryV1.less](openmetadata-ui/src/main/resources/ui/src/components/Glossary/glossaryV1.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/useGlossary.store.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/useGlossary.store.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Modals/ModalWithCustomProperty/ModalWithCustomPropertyEditor.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Modals/ModalWithCustomProperty/ModalWithCustomPropertyEditor.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NavBar/NavBar.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/NavBar/NavBar.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NavBar/NavBar.tsx](openmetadata-ui/src/main/resources/ui/src/components/NavBar/NavBar.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/notification-box.less](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/notification-box.less)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/FilterToolbar.tsx](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/FilterToolbar.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/GraphSettingsPanel.tsx](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/GraphSettingsPanel.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.constants.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.tsx](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyGraphG6.tsx](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyGraphG6.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyNodeRelationsContent.tsx](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyNodeRelationsContent.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useGraphData.test.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useGraphData.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useGraphData.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useGraphData.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useOntologyExplorer.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useOntologyExplorer.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useOntologyGraph.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useOntologyGraph.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useOntologyGraphDerived.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useOntologyGraphDerived.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphBuilders.test.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphBuilders.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphBuilders.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphBuilders.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphConfig.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphConfig.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphStyles.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/graphStyles.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/layoutCalculations.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/layoutCalculations.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/textMeasure.ts](openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/utils/textMeasure.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/EntityPageInfos/ManageButton/ManageButton.less](openmetadata-ui/src/main/resources/ui/src/components/common/EntityPageInfos/ManageButton/ManageButton.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/EntityTitleSection/EntityTitleSection.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/EntityTitleSection/EntityTitleSection.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/EntityTitleSection/EntityTitleSection.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/EntityTitleSection/EntityTitleSection.tsx)
- [openmetadata-ui/src/main/resources/ui/src/constants/Assets.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Assets.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Navbar.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Navbar.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/URL.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/URL.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.interface.ts](openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.tsx](openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/hooks/useDomainStore.ts](openmetadata-ui/src/main/resources/ui/src/hooks/useDomainStore.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/Glossary.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/Glossary.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryLeftPanel/GlossaryLeftPanel.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryLeftPanel/GlossaryLeftPanel.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagPage/TagPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagPage/TagPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/ClassificationFormDrawer.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/ClassificationFormDrawer.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/ClassificationFormDrawer.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/ClassificationFormDrawer.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagFormDrawer.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagFormDrawer.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagFormDrawer.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagFormDrawer.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagsPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagsPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagsPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagsPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/rest/glossaryAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/glossaryAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/spacing.less](openmetadata-ui/src/main/resources/ui/src/styles/spacing.less)
- [openmetadata-ui/src/main/resources/ui/src/utils/ClassificationUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/ClassificationUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DomainUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DomainUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DomainUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DomainUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtilClassBase.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtilClassBase.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtilClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtilClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/NavbarUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/TagClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/TagClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/TagClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/TagClassBase.ts)

</details>



This document describes the React-based user interface components for managing **Glossaries** and **Domains** in OpenMetadata. It covers the hierarchical term/domain structures, approval workflows, asset associations, lazy loading patterns, and state management implementations.

---

## Overview

The Glossary and Domain Management UI provides web interfaces for:

- **Glossaries**: Creating and organizing business glossary terms in hierarchical structures with approval workflows, reviewers, and asset tagging capabilities.
- **Domains**: Organizing data assets into business domains and sub-domains, with data products for managing related assets.
- **Ontology Explorer**: A graph-based visualization for exploring relationships between glossary terms and data assets.
- **Common Features**: Drag-and-drop hierarchy changes, lazy loading for large term/domain trees, asset search and filtering, and resizable panel layouts.

---

## Glossary UI Architecture

### Page Structure and Layout

```mermaid
graph TB
    GlossaryPage["GlossaryPage<br/>/pages/Glossary/GlossaryPage"]
    ResizableLeftPanels["ResizableLeftPanels<br/>common/ResizablePanels"]
    GlossaryLeftPanel["GlossaryLeftPanel<br/>Glossary/GlossaryLeftPanel"]
    GlossaryV1["GlossaryV1<br/>Glossary/GlossaryV1.component"]
    GlossaryDetails["GlossaryDetails<br/>Shows glossary-level info"]
    GlossaryTermsV1["GlossaryTermsV1<br/>Shows term-level tabs"]
    GlossaryTermTab["GlossaryTermTab<br/>Term tree/table view"]
    AssetsTabs["AssetsTabs<br/>Asset association UI"]
    ActivityFeed["ActivityFeedTab<br/>Comments & tasks"]
    OntologyExplorer["OntologyExplorer<br/>Graph visualization"]
    
    GlossaryPage --> ResizableLeftPanels
    ResizableLeftPanels --> GlossaryLeftPanel
    ResizableLeftPanels --> GlossaryV1
    GlossaryV1 --> GlossaryDetails
    GlossaryV1 --> GlossaryTermsV1
    GlossaryTermsV1 --> GlossaryTermTab
    GlossaryTermsV1 --> AssetsTabs
    GlossaryTermsV1 --> ActivityFeed
    GlossaryTermsV1 --> OntologyExplorer
    
    GlossaryStore["useGlossaryStore<br/>Zustand state"]
    GlossaryPage -.->|manages| GlossaryStore
    GlossaryV1 -.->|reads/writes| GlossaryStore
    GlossaryTermTab -.->|reads/writes| GlossaryStore
```

**Diagram: Glossary UI Component Hierarchy**

The glossary interface uses a resizable two-panel layout. The `GlossaryPage` component ([openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.component.tsx:69-192]()) orchestrates the overall page, fetching glossaries and managing URL-based routing. State is managed via the `useGlossaryStore` Zustand store ([openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.component.tsx:92-98]()).

**Sources**: [openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.component.tsx](), [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx]()

### GlossaryTermTab Component

The `GlossaryTermTab` component is the core UI for displaying and managing glossary terms in a hierarchical tree/table structure.

```mermaid
graph TB
    subgraph "GlossaryTermTab_Component"
        Table["Table<br/>Ant Design Table"]
        Columns["Columns:<br/>- Name (hierarchical)<br/>- Status badge<br/>- Owner<br/>- Reviewer<br/>- Tags<br/>- Actions"]
        DragDrop["DraggableBodyRowProps<br/>update() for moves"]
        LazyLoad["Lazy loading:<br/>fetchChildTerms()"]
        StatusFilter["Status dropdown:<br/>Approved/Draft/InReview"]
        BulkActions["Bulk action buttons:<br/>Approve/Reject/Delete"]
        Search["Search input:<br/>searchGlossaryTermsPaginated()"]
    end
    
    subgraph "Data_Management"
        glossaryChildTerms["glossaryChildTerms<br/>ModifiedGlossary[]"]
        expandedRowKeys["expandedRowKeys<br/>string[]"]
        loadingChildren["loadingChildren<br/>Record<string, boolean>"]
    end
    
    subgraph "API_Calls"
        getFirstLevel["getFirstLevelGlossaryTermsPaginated()<br/>Initial page load"]
        getChildrenLazy["getGlossaryTermChildrenLazy()<br/>Expand node"]
        searchTerms["searchGlossaryTermsPaginated()<br/>Search terms"]
        patchTerm["patchGlossaryTerm()<br/>Update term"]
    end
    
    Table --> Columns
    Table --> DragDrop
    Table --> LazyLoad
    Table --> StatusFilter
    Table --> BulkActions
    Table --> Search
    
    LazyLoad --> fetchChildTerms
    fetchChildTerms --> getChildrenLazy
    Search --> searchTerms
    DragDrop --> patchTerm
    
    glossaryChildTerms -.->|rendered by| Table
    expandedRowKeys -.->|controls| LazyLoad
    loadingChildren -.->|shows spinners| Table
```

**Diagram: GlossaryTermTab Component Architecture**

The `GlossaryTermTab` ([openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx:125-173]()) implements a tree table with the following features:

| Feature | Implementation | Key Functions/State |
|---------|---------------|---------------------|
| **Hierarchical Display** | Ant Design Table with tree mode | `expandedRowKeys`, `expandableKeys` ([line 144-153]()) |
| **Lazy Loading** | Fetch children on expand | `getGlossaryTermChildrenLazy()` ([line 78]()) |
| **Search** | Search across all terms | `searchGlossaryTermsPaginated()` ([line 81]()) |
| **Status Filtering** | Filter by Approved/Draft/InReview | `statusDropdownSelection` state ([line 163-165]()) |
| **Drag & Drop** | Reorder/reparent terms | `DraggableBodyRowProps` ([line 110]()), `patchGlossaryTerm()` ([line 80]()) |

**Sources**: [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx]()

### Approval Workflow UI

Glossaries can have reviewers who must approve new glossary terms. This workflow is integrated via tasks and status transitions.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        CreateRequest["Reviewer requests approval"]
        Notification["Reviewer gets notified"]
        Decision["Approve or Reject"]
    end
    
    subgraph "Code_Entity_Space"
        fillGlossaryTermDetails["fillGlossaryTermDetails()<br/>Sets status to Draft"]
        ThreadTaskStatus["ThreadTaskStatus<br/>Open/Resolved"]
        approveGlossaryTermTask["approveGlossaryTermTask()<br/>Calls ResolveTask API"]
        patchGlossaryTerm["patchGlossaryTerm()<br/>Updates status to Approved"]
    end
    
    CreateRequest --> fillGlossaryTermDetails
    fillGlossaryTermDetails --> ThreadTaskStatus
    ThreadTaskStatus --> Notification
    Decision --> approveGlossaryTermTask
    approveGlossaryTermTask --> patchGlossaryTerm
```

**Diagram: Glossary Approval Workflow Mapping**

When a glossary has reviewers configured, creating a new term triggers the workflow:

1. **Term Creation**: `fillGlossaryTermDetails` ([openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts:77]()) creates a term with status `Draft`.
2. **Task Generation**: Backend creates a Task thread (`TaskEntityType.GLOSSARY_TERM`).
3. **Approval/Rejection**: Reviewers use `approveGlossaryTermTask` ([openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts:177]()) to resolve the task.
4. **Status Update**: Term status changes to `Approved` or is deleted if rejected.

**Sources**: [openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Glossary.spec.ts:153-188]()

---

## Domain and Data Product Management UI

### Domain UI Structure

The Domain UI organizes assets into business domains and sub-domains.

```mermaid
graph TB
    subgraph "Domain_Management"
        createDomain["createDomain()<br/>Creates top-level Domain"]
        createSubDomain["createSubDomain()<br/>Creates nested Domain"]
        assignDomain["assignDomain()<br/>PATCH /api/v1/search/query"]
    end
    
    subgraph "UI_Components"
        DomainDetails["DomainDetails<br/>Shows domain info"]
        DataProductsTab["DataProductsTab<br/>Curated asset collections"]
        AssetsTabs["AssetsTabs<br/>Shared asset component"]
    end
    
    createDomain --> DomainDetails
    createSubDomain --> DomainDetails
    DomainDetails --> DataProductsTab
    DomainDetails --> AssetsTabs
    assignDomain --> AssetsTabs
```

**Diagram: Domain UI Mapping**

**Key Behaviors**:
- Sub-domains are created via `createSubDomain` ([openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Domains.spec.ts:51]()).
- Asset association uses `assignDomain` ([openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts:158-182]()) which performs a PATCH request to update the asset's domain field.
- **Data Products**: Curated collections managed via `DataProductsDetailsPage` ([openmetadata-ui/src/main/resources/ui/src/components/DataProducts/DataProductsDetailsPage/DataProductsDetailsPage.component.tsx:132-142]()).

**Sources**: [openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts](), [openmetadata-ui/src/main/resources/ui/src/components/DataProducts/DataProductsDetailsPage/DataProductsDetailsPage.component.tsx](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Domains.spec.ts]()

---

## Ontology Explorer

The `OntologyExplorer` component ([openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.tsx:74-140]()) provides a G6-based graph visualization for exploring business ontologies.

### Graph Visualization Architecture

```mermaid
graph TB
    subgraph "Ontology_Explorer_UI"
        OntologyGraph["OntologyGraphG6<br/>Renders graph nodes/edges"]
        OntologyEntityPanel["OntologyEntityPanel<br/>Details for selected node"]
        FilterToolbar["FilterToolbar<br/>Search and relation filters"]
    end
    
    subgraph "State_Hooks"
        useOntologyExplorer["useOntologyExplorer<br/>Main state orchestration"]
        useGraphData["useGraphData<br/>Fetches and builds graph"]
        useOntologyGraph["useOntologyGraph<br/>Graph interactions"]
    end
    
    OntologyExplorer --> useOntologyExplorer
    useOntologyExplorer --> useGraphData
    useOntologyExplorer --> useOntologyGraph
    OntologyExplorer --> OntologyGraph
    OntologyExplorer --> OntologyEntityPanel
    OntologyExplorer --> FilterToolbar
```

**Key Features**:
- **Exploration Modes**: Supports hierarchy view and relation-based exploration ([openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.tsx:99-108]()).
- **Lazy Loading**: Loads more terms as the user interacts with the graph via `handleLoadMore` ([line 125]()).
- **Filtering**: Filters by relation types and search queries ([line 142-157]()).

**Sources**: [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/OntologyExplorer.tsx](), [openmetadata-ui/src/main/resources/ui/src/components/OntologyExplorer/hooks/useOntologyExplorer.ts]()

---

## Asset Association System

The `AssetsTabs` component ([openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx:120-180]()) is a shared utility for linking assets to Glossaries, Domains, Tags, and Data Products.

| Entity Type | API Method for Removal | Implementation |
|-------------|-------------------------|----------------|
| **Glossary** | `removeAssetsFromGlossaryTerm` | [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx:73]() |
| **Domain** | `removeAssetsFromDomain` | [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx:69]() |
| **Tag** | `removeAssetsFromTags` | [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx:76]() |
| **Data Product** | `removeAssetsFromDataProduct` | [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx:64]() |

**Search and Filtering**:
The component uses `searchQuery` ([line 75]()) to find assets. It applies filters based on the entity type, such as `type = AssetsOfEntity.GLOSSARY` ([line 130]()).

**Sources**: [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/AssetsTabs.component.tsx]()

---

## Tag and Classification Management

Tags are organized under Classifications and can be associated with any entity. The `TagsPage` component ([openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagsPage.tsx:70-167]()) manages the lifecycle of classifications and tags.

| Function | Description |
|----------|-------------|
| `createClassification` | POST `/api/v1/classifications` to create a new category ([line 48]()) |
| `createTag` | POST `/api/v1/tags` to create a label within a classification ([line 49]()) |
| `patchTag` | Updates tag metadata using JSON Patch ([line 54]()) |

**Sources**: [openmetadata-ui/src/main/resources/ui/src/pages/TagsPage/TagsPage.tsx](), [openmetadata-ui/src/main/resources/ui/src/rest/tagAPI.ts]()

---

# Page: Activity Feed and Rich Text Editor

# Activity Feed and Rich Text Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/sql/migrations/native/1.2.4/mysql/schemaChanges.sql](bootstrap/sql/migrations/native/1.2.4/mysql/schemaChanges.sql)
- [bootstrap/sql/migrations/native/1.2.4/postgres/schemaChanges.sql](bootstrap/sql/migrations/native/1.2.4/postgres/schemaChanges.sql)
- [openmetadata-service/src/main/java/org/openmetadata/service/notifications/recipients/strategy/impl/MentionRecipientResolver.java](openmetadata-service/src/main/java/org/openmetadata/service/notifications/recipients/strategy/impl/MentionRecipientResolver.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/MessageParser.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/MessageParser.java)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/LanguageOverride.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/LanguageOverride.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/QueryEntity.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/QueryEntity.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Tasks/TaskNavigation.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Tasks/TaskNavigation.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/query.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/query.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCard/FeedCardFooter/FeedCardFooter.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCard/FeedCardFooter/FeedCardFooter.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardNew/ActivityFeedcardNew.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardNew/ActivityFeedcardNew.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardNew/CommentCard.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardNew/CommentCard.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardBody/OwnerFeed/OwnersFeed.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardBody/OwnerFeed/OwnersFeed.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardFooter/FeedCardFooterNew.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardFooter/FeedCardFooterNew.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedList/ActivityFeedListV1New.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedList/ActivityFeedListV1New.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedPanel/FeedPanelBodyV1.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedPanel/FeedPanelBodyV1.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/ActivityFeedTab.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/ActivityFeedTab.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/ActivityFeedTab.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/ActivityFeedTab.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/activity-feed-tab.less](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/activity-feed-tab.less)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/Shared/activity-feed-actions.less](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/Shared/activity-feed-actions.less)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/TaskFeedCard.component.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/TaskFeedCard.component.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/TaskFeedCard.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/TaskFeedCard.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/TaskFeedCardNew.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/TaskFeedCardNew.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/task-feed-card.less](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/TaskFeedCard/task-feed-card.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Alerts/AlertDetails/AlertConfigDetails/AlertConfigDetails.tsx](openmetadata-ui/src/main/resources/ui/src/components/Alerts/AlertDetails/AlertConfigDetails/AlertConfigDetails.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx](openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/Extensions/hashtag/hashtagSuggestion.ts](openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/Extensions/hashtag/hashtagSuggestion.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/Extensions/mention/mentionSuggestions.ts](openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/Extensions/mention/mentionSuggestions.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/LinkModal/LinkModal.tsx](openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/LinkModal/LinkModal.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataProducts/DataProductsDetailsPage/DataProductsDetailsPage.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/DataProducts/DataProductsDetailsPage/DataProductsDetailsPage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseIncidentTab/test-case-incident-tab.style.less](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseIncidentTab/test-case-incident-tab.style.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/TableDataCardBody/TableDataCardBody.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/TableDataCardBody/TableDataCardBody.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/TableDataCardBody/TableDataCardBody.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/TableDataCardBody/TableDataCardBody.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/TableQueries/QueryCard.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/TableQueries/QueryCard.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/TableQueries/QueryUsedByOtherTable/QueryUsedByOtherTable.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/TableQueries/QueryUsedByOtherTable/QueryUsedByOtherTable.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/TableQueries/table-queries.style.less](openmetadata-ui/src/main/resources/ui/src/components/Database/TableQueries/table-queries.style.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/task-tab-new.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/task-tab-new.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTabIncidentManagerHeader/task-tab-incident-manager-header.style.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTabIncidentManagerHeader/task-tab-incident-manager-header.style.less)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.utils.tsx](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationBox.utils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationFeedCard.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationFeedCard.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationFeedCard.interface.tsx](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationFeedCard.interface.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationFeedCard.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/NotificationFeedCard.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ProfileCard/ProfileSectionUserDetailsCard.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ProfileCard/ProfileSectionUserDetailsCard.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/OwnerAvtar/OwnerAvatar.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/OwnerAvtar/OwnerAvatar.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/OwnerAvtar/owner-avtar.less](openmetadata-ui/src/main/resources/ui/src/components/common/OwnerAvtar/owner-avtar.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/OwnerItem/OwnerItem.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/OwnerItem/OwnerItem.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/OwnerLabel/OwnerLabel.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/OwnerLabel/OwnerLabel.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/OwnerLabel/OwnerLabel.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/OwnerLabel/OwnerLabel.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/OwnerLabel/owner-label.less](openmetadata-ui/src/main/resources/ui/src/components/common/OwnerLabel/owner-label.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/ProfilePicture/ProfilePicture.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/ProfilePicture/ProfilePicture.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/RemainingOwner/OwnerReveal.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/RemainingOwner/OwnerReveal.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/RemainingOwner/OwnerReveal.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/RemainingOwner/OwnerReveal.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/RichTextEditor/RichTextEditor.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/RichTextEditor/RichTextEditor.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/RichTextEditor/RichTextEditor.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/RichTextEditor/RichTextEditor.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/RichTextEditor/RichTextEditor.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/RichTextEditor/RichTextEditor.tsx)
- [openmetadata-ui/src/main/resources/ui/src/constants/Alerts.constants.tsx](openmetadata-ui/src/main/resources/ui/src/constants/Alerts.constants.tsx)
- [openmetadata-ui/src/main/resources/ui/src/constants/Feeds.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Feeds.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/Task.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/Task.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/AddNotificationPage/AddNotificationPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/AddNotificationPage/AddNotificationPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/AddObservabilityPage/AddObservabilityPage.interface.ts](openmetadata-ui/src/main/resources/ui/src/pages/AddObservabilityPage/AddObservabilityPage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/AddObservabilityPage/AddObservabilityPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/AddObservabilityPage/AddObservabilityPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/AddQueryPage/AddQueryPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/AddQueryPage/AddQueryPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/QueryPage/QueryPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/QueryPage/QueryPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/SwaggerPage/index.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/SwaggerPage/index.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/FrequentlyJoinedTables/FrequentlyJoinedTables.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/FrequentlyJoinedTables/FrequentlyJoinedTables.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestDescriptionPage/RequestDescriptionPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestDescriptionPage/RequestDescriptionPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestDescriptionPage/RequestDescriptionPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestDescriptionPage/RequestDescriptionPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestTagPage/RequestTagPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestTagPage/RequestTagPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestTagPage/RequestTagPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/RequestTagPage/RequestTagPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/TasksPage.interface.ts](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/TasksPage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateDescriptionPage/UpdateDescriptionPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateDescriptionPage/UpdateDescriptionPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateDescriptionPage/UpdateDescriptionPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateDescriptionPage/UpdateDescriptionPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateTagPage/UpdateTagPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateTagPage/UpdateTagPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateTagPage/UpdateTagPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/UpdateTagPage/UpdateTagPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DescriptionTabs.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DescriptionTabs.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DescriptionTabs.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DescriptionTabs.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DescriptionTask.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DescriptionTask.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffView/DiffView.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffView/DiffView.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffView/DiffView.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffView/DiffView.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffView/diff-view.less](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffView/diff-view.less)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffViewNew.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/DiffViewNew.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/FeedbackApprovalTask.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/FeedbackApprovalTask.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/FeedbackApprovalTask.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TasksPage/shared/FeedbackApprovalTask.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteIngestionPage/TestSuiteIngestionPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteIngestionPage/TestSuiteIngestionPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/rest/notificationtemplateAPI.test.ts](openmetadata-ui/src/main/resources/ui/src/rest/notificationtemplateAPI.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/rest/notificationtemplateAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/notificationtemplateAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/app.less](openmetadata-ui/src/main/resources/ui/src/styles/app.less)
- [openmetadata-ui/src/main/resources/ui/src/utils/AlertsClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/AlertsClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorExtensionsClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorExtensionsClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataProduct/DataProductClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/DataProduct/DataProductClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityVersionUtils.interface.ts](openmetadata-ui/src/main/resources/ui/src/utils/EntityVersionUtils.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityVersionUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityVersionUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityVersionUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityVersionUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/FeedElementUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/FeedElementUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/QuillUtils.js](openmetadata-ui/src/main/resources/ui/src/utils/QuillUtils.js)
- [openmetadata-ui/src/main/resources/ui/src/utils/SchemaVersionUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/SchemaVersionUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/SchemaVersionUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/SchemaVersionUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/TasksUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/TasksUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/TasksUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/TasksUtils.ts)

</details>



## Purpose and Scope

This document describes the Activity Feed and its rich text editor component (`FeedEditor`) in the OpenMetadata UI. The system enables users to create formatted comments, annotations, and responses across the platform. The editor is built on Quill.js and provides markdown support, entity mentions, emoji insertion, and internationalization features. It also documents the Activity Feed system used for managing tasks, comments, and reactions.

For backend event handling and feed persistence, see [Event System and Workflows](#2.4). For general component architecture, see [Component Architecture and State Management](#4.3).

---

## Architecture Overview

The `FeedEditor` is a React component wrapper around Quill.js that extends it with OpenMetadata-specific functionality like entity mentions, user/team autocomplete, and markdown support.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "React Component Layer"
        FeedEditor["FeedEditor Component<br/>(FeedEditor.tsx)"]
        ActivityFeedTab["ActivityFeedTab<br/>(ActivityFeedTab.component.tsx)"]
        TaskTabNew["TaskTabNew<br/>(TaskTabNew.component.tsx)"]
        BlockEditor["BlockEditor<br/>(BlockEditor.tsx)"]
    end
    
    subgraph "Rich Text Editor Core"
        TiptapEditor["Tiptap Editor<br/>(@tiptap/react)"]
    end
    
    subgraph "Tiptap Extensions"
        MentionExtension["Mention Extension<br/>(mentionSuggestions.ts)"]
        HashtagExtension["Hashtag Extension<br/>(hashtagSuggestion.ts)"]
        LinkExtension["Link Extension"]
        EmojiExtension["Emoji Extension"]
        MarkdownExtension["Markdown Extension"]
        FileExtension["File Extension"]
    end
    
    subgraph "Support Services"
        Suggestions["suggestions()<br/>(FeedUtils.tsx)"]
        FeedsAPI["feedsAPI.ts<br/>(getFeedById, updateThread)"]
        SearchAPI["searchQuery()<br/>(searchAPI.ts)"]
        BlockEditorUtils["BlockEditorUtils.ts<br/>(formatContent)"]
    end
    
    ActivityFeedTab -->|renders| FeedEditor
    TaskTabNew -->|renders| FeedEditor
    FeedEditor -->|renders| BlockEditor
    BlockEditor -->|uses| TiptapEditor
    
    TiptapEditor -->|registers| MentionExtension
    TiptapEditor -->|registers| HashtagExtension
    TiptapEditor -->|registers| LinkExtension
    TiptapEditor -->|registers| EmojiExtension
    TiptapEditor -->|registers| MarkdownExtension
    TiptapEditor -->|registers| FileExtension

    MentionExtension -->|fetches| Suggestions
    HashtagExtension -->|fetches| Suggestions
    Suggestions -->|search| SearchAPI
    ActivityFeedTab -->|fetches| FAPI
    BlockEditor -->|formats content| BlockEditorUtils
    
    style FeedEditor fill:#f9f9f9
    style BlockEditor fill:#f9f9f9
    style Suggestions fill:#f9f9f9
    style BlockEditorUtils fill:#f9f9f9
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:1-193](), [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx:212-221](), [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/ActivityFeedTab.component.tsx:86-134](), [openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.ts:99-177]()

---

## FeedEditor Component

The `FeedEditor` component is a wrapper around the `BlockEditor` which uses TipTap. It provides a rich text editing experience for activity feed comments and tasks.

### Implementation and State

The `FeedEditor` component is a functional React component that leverages `BlockEditor` for its core rich text editing capabilities. It exposes methods to parent components via `useImperativeHandle` and `forwardRef`.

| State/Ref Property | Type | Purpose |
|:---|:---|:---|
| `value` | `string` | The HTML content of the editor. |
| `isMentionListOpen` | `boolean` | Tracks if the mention dropdown is currently visible. |
| `getEditorContent()` | `function` | Returns the editor's content, formatted for the backend. |
| `clearEditorContent()` | `function` | Resets the editor state to empty. |

The `BlockEditor` itself manages the TipTap editor instance and its content.
The `onChange` prop of `BlockEditor` is crucial, as it receives the formatted content (for the backend) whenever the editor's content changes [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:75-79]().

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/FeedEditor/FeedEditor.tsx:71-117](), [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/FeedEditor/FeedEditor.tsx:310-323](), [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:75-79]()

### TipTap Integration

The `BlockEditor` component integrates the TipTap editor, providing a modern and extensible rich text editing experience. It uses a set of extensions to enable various functionalities.

- **Extensions:** The `blockEditorExtensionsClassBase.getExtensions(extensionOptions)` method dynamically loads TipTap extensions based on the provided options [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:69](). These extensions include:
    - **Mention:** For `@` mentions of users and teams.
    - **Hashtag:** For `#` mentions of data assets.
    - **Link:** For handling hyperlinks.
    - **Emoji:** For emoji support.
    - **Markdown:** For markdown input and output.
    - **File:** For file attachments (images, audio, video, general files).
- **Content Formatting:** The `formatContent` utility function from `BlockEditorUtils.ts` is used to convert the editor's HTML content to a format suitable for the backend (server) or for client-side display [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:77](). This function handles the transformation of mention and hashtag links.

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:69](), [openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.ts:99-177]()

---

## Activity Feed System

The activity feed is orchestrated by the `ActivityFeedTab` and `ActivityFeedProvider`. It supports multiple views: All Activity, Mentions, and Tasks.

### Data Flow for Feeds

```mermaid
graph LR
    subgraph "UI Layer"
        AFT["ActivityFeedTab<br/>(ActivityFeedTab.component.tsx)"]
        AFL["ActivityFeedListV1New<br/>(ActivityFeedListV1New.component.tsx)"]
        AFC["ActivityFeedCardNew<br/>(ActivityFeedcardNew.component.tsx)"]
    end

    subgraph "Data Layer"
        AFP["ActivityFeedProvider<br/>(ActivityFeedProvider.tsx)"]
        FAPI["feedsAPI.ts"]
    end

    subgraph "Server"
        OM["OpenMetadata Server"]
    end

    AFT -->|uses| AFP
    AFP -->|calls| FAPI
    FAPI -->|GET /feed| OM
    OM -->|Thread List| FAPI
    FAPI -->|Threads| AFP
    AFP -->|Context| AFL
    AFL -->|Thread| AFC
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/ActivityFeedTab.component.tsx:127-134](), [openmetadata-ui/src/main/resources/ui/src/rest/feedsAPI.ts:53-58]()

### Task Management

Tasks are a specialized type of feed thread (`ThreadType.Task`). The `TaskTabNew` component handles task-specific interactions like resolving descriptions or updating tags.

- **Task Types:** Supported tasks include `UpdateDescription`, `RequestDescription`, `UpdateTag`, and `RequestTag`. These are defined in `TasksUtils.ts` [openmetadata-ui/src/main/resources/ui/src/utils/TasksUtils.ts:30-48]().
- **Resolution:** Tasks are resolved by sending a `ResolveTask` object to the backend via `resolveTaskAPI` [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.tsx:92-93](). The `TaskTabNew` component also handles transitions for incident tasks via `transitionIncident` [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.tsx:83]().

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.tsx:134-180](), [openmetadata-ui/src/main/resources/ui/src/utils/TasksUtils.ts:107-175](), [openmetadata-ui/src/main/resources/ui/src/components/Entity/Task/TaskTab/TaskTabNew.component.tsx:83](), [openmetadata-ui/src/main/resources/ui/src/utils/TasksUtils.ts:30-48]()

---

## Mention and Search Integration

The mention system integrates with the global search index to provide autocomplete suggestions for users, teams, and data assets.

### Suggestion Logic

The `suggestions` function in `FeedUtils.tsx` handles the logic for different denotation characters:

1.  **`@` (Users/Teams):** Queries `SearchIndex.USER` and `SearchIndex.TEAM`. Filters out bot users. The `searchQuery` API is used for this [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx:212-221]().
2.  **`#` (Data Assets):** Queries `SearchIndex.DATA_ASSET` to allow linking to Tables, Topics, Dashboards, etc. [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx:223-232]().

### Suggestion Sequence

```mermaid
sequenceDiagram
    participant Editor as BlockEditor
    participant Utils as FeedUtils.tsx
    participant Search as searchAPI.ts
    
    Editor->>Utils: suggestions(searchTerm, "@" or "#")
    Utils->>Search: searchQuery({index: [USER, TEAM] or DATA_ASSET})
    Search-->>Utils: hits[]
    Utils->>Utils: buildMentionLink(entityType, fqn)
    Utils-->>Editor: MentionSuggestionsItem[]
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx:212-232](), [openmetadata-ui/src/main/resources/ui/src/rest/searchAPI.ts:59-60]()

---

## Styling and Layout

The Activity Feed uses a complex layout system defined in `activity-feed-tab.less` and `app.less`.

### Key CSS Classes

| Class | Purpose |
|:---|:---|
| `.activity-feed-tab` | Main container for the feed UI, managing the three-panel layout. [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/activity-feed-tab.less:19-28]() |
| `.center-container` | The scrollable area containing the list of feed cards. [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/activity-feed-tab.less:35-50]() |
| `.activity-feed-editor-container-new` | Wrapper for the rich text editor with specific background and border styles. [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/activity-feed-tab.less:250-264]() |
| `.ProseMirror` | The core editable area of the TipTap editor, styled for OpenMetadata's typography and spacing. [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:84]() |

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedTab/activity-feed-tab.less:1-330](), [openmetadata-ui/src/main/resources/ui/src/styles/app.less:25-59](), [openmetadata-ui/src/main/resources/ui/src/components/BlockEditor/BlockEditor.tsx:84]()

---

## Content Sanitization and Markdown

OpenMetadata ensures security and portability of feed content through sanitization and markdown conversion.

1.  **Sanitization:** All HTML content is passed through `getSanitizeContent()` before persistence to prevent XSS. The `formatContent` function in `BlockEditorUtils.ts` applies this sanitization [openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.ts:161]().
2.  **Markdown Conversion:** The `HTMLToMarkdown` instance from `turndown` service is used to convert HTML content to Markdown format for storage in the backend `Thread` entity [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx:159-175]().
3.  **Markdown Rules:** Custom rules are added to handle code blocks and strikethroughs specifically for OpenMetadata's dialect [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx:164-175]().

**Sources:** [openmetadata-ui/src/main/resources/ui/src/utils/FeedUtils.tsx:159-175](), [openmetadata-ui/src/main/resources/ui/src/utils/BlockEditorUtils.ts:161]()

---

# Page: Playwright End-to-End Testing

# Playwright End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryTermResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryTermResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/ClassificationResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/ClassificationResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/TagResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/tags/TagResource.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/ValidatorUtilTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/ValidatorUtilTest.java)
- [openmetadata-ui/src/main/resources/ui/playwright/constant/customProperty.ts](openmetadata-ui/src/main/resources/ui/playwright/constant/customProperty.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/constant/service.ts](openmetadata-ui/src/main/resources/ui/playwright/constant/service.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ActivityFeed.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ActivityFeed.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CustomizeDetailPage.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/CustomizeDetailPage.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ImpactAnalysis.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ImpactAnalysis.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/RestoreEntityInheritedFields.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/RestoreEntityInheritedFields.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/SchemaSearch.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/SchemaSearch.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/TableSorting.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/TableSorting.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/TeamsDragAndDrop.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/TeamsDragAndDrop.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/ApiServiceRest.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/ApiServiceRest.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/CustomizeLandingPage.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/CustomizeLandingPage.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/CustomizeWidgets.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/CustomizeWidgets.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/LineageSettings.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/LineageSettings.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/Metric.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/Metric.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/PersonaFlow.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/PersonaFlow.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DataInsightReportApplication.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DataInsightReportApplication.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Domains.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Domains.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Entity.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Entity.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/EntityDataConsumer.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/EntityDataConsumer.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/EntityDataSteward.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/EntityDataSteward.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Glossary.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Glossary.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ServiceEntity.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ServiceEntity.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/UserDetails.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/UserDetails.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Users.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Users.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/VersionPages/EntityVersionPages.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/VersionPages/EntityVersionPages.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/VersionPages/ServiceEntityVersionPage.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/VersionPages/ServiceEntityVersionPage.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/EntityClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/EntityClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/AirflowIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/AirflowIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/BigQueryIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/BigQueryIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/KafkaIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/KafkaIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/MetabaseIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/MetabaseIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/MlFlowIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/MlFlowIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/MySqlIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/MySqlIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/PostgresIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/PostgresIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/RedshiftWithDBTIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/RedshiftWithDBTIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/S3IngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/S3IngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/ServiceBaseClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/ServiceBaseClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/SnowflakeIngestionClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/SnowflakeIngestionClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/user/UserClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/user/UserClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/activityFeed.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/activityFeed.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/admin.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/admin.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/customProperty.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/customProperty.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/customizeLandingPage.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/customizeLandingPage.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/lineage.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/lineage.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/persona.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/persona.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/serviceIngestion.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/serviceIngestion.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/sidebar.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/sidebar.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/task.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/task.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/user.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/user.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/userDetails.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/userDetails.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/widgetFilters.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/widgetFilters.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Customization/CustomizeTabWidget/CustomizeTabWidget.tsx](openmetadata-ui/src/main/resources/ui/src/components/Customization/CustomizeTabWidget/CustomizeTabWidget.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityInfoDrawer/EdgeInfoDrawer.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityInfoDrawer/EdgeInfoDrawer.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/EntityLineage.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/EntityLineage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/lineage-layers.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/lineage-layers.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageNodeLabelV1.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageNodeLabelV1.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/custom-node.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/custom-node.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/entity-lineage.style.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/entity-lineage.style.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryDetails/GlossaryDetails.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/GlossaryTermsV1.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/glossaryV1.less](openmetadata-ui/src/main/resources/ui/src/components/Glossary/glossaryV1.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/useGlossary.store.ts](openmetadata-ui/src/main/resources/ui/src/components/Glossary/useGlossary.store.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.tsx](openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/PersonaSelectableList/PersonaSelectableList.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/Persona/PersonaSelectableList/PersonaSelectableList.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MyData/Widgets/DataAssetsWidget/DataAssetWidget.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/MyData/Widgets/DataAssetsWidget/DataAssetWidget.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/notification-box.less](openmetadata-ui/src/main/resources/ui/src/components/NotificationBox/notification-box.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Team/TeamsSelectable/TeamsSelectable.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Settings/Team/TeamsSelectable/TeamsSelectable.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Team/TeamsSelectable/TeamsSelectableNew.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Team/TeamsSelectable/TeamsSelectableNew.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UserProfilePersona/UserProfilePersona.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UserProfilePersona/UserProfilePersona.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/Users.component.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/Users.component.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/Users.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/Users.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/Users.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/Users.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileImage/UserProfileImage.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileImage/UserProfileImage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileImage/UserProfileImage.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileImage/UserProfileImage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileInheritedRoles/UserProfileInheritedRoles.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileInheritedRoles/UserProfileInheritedRoles.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileRoles/UserProfileRoles.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileRoles/UserProfileRoles.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileRoles/UserProfileRoles.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileRoles/UserProfileRoles.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileRoles/UserProfileRoles.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileRoles/UserProfileRoles.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileTeams/UserProfileTeams.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileTeams/UserProfileTeams.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileTeams/UserProfileTeams.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileTeams/UserProfileTeams.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileTeams/UserProfileTeams.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Settings/Users/UsersProfile/UserProfileTeams/UserProfileTeams.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Chip/Chip.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Chip/Chip.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Chip/Chip.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/Chip/Chip.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Chip/chip.less](openmetadata-ui/src/main/resources/ui/src/components/common/Chip/chip.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/CustomPropertyTable.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/CustomPropertyTable.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/PropertyInput.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/PropertyInput.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/PropertyValue.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/PropertyValue.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/PropertyValue.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/PropertyValue.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/property-value.less](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/property-value.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/DomainLabel/DomainLabelNew.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/DomainLabel/DomainLabelNew.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableList/DomainSelectableListNew.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableList/DomainSelectableListNew.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/DomainSelectableTree.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/DomainSelectableTree.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/DomainSelectableTree.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/DomainSelectableTree.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/DomainSelectableTreeNew.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/DomainSelectableTreeNew.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/domain-selectable.less](openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/domain-selectable.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/EntityPageInfos/ManageButton/ManageButton.less](openmetadata-ui/src/main/resources/ui/src/components/common/EntityPageInfos/ManageButton/ManageButton.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/InlineEdit/InlineEdit.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/InlineEdit/InlineEdit.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/InlineEdit/inline-edit.less](openmetadata-ui/src/main/resources/ui/src/components/common/InlineEdit/inline-edit.less)
- [openmetadata-ui/src/main/resources/ui/src/constants/CustomProperty.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/CustomProperty.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Lineage.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Lineage.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/PageHeaders.constant.ts](openmetadata-ui/src/main/resources/ui/src/constants/PageHeaders.constant.ts)
- [openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.interface.ts](openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.tsx](openmetadata-ui/src/main/resources/ui/src/context/AsyncDeleteProvider/AsyncDeleteProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.interface.tsx](openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.interface.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx](openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/hooks/user-profile/useUserProfile.test.ts](openmetadata-ui/src/main/resources/ui/src/hooks/user-profile/useUserProfile.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/hooks/user-profile/useUserProfile.ts](openmetadata-ui/src/main/resources/ui/src/hooks/user-profile/useUserProfile.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/Glossary.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/Glossary.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/User.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/User.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/CustomPropertiesPageV1/CustomPropertiesPageV1.tsx](openmetadata-ui/src/main/resources/ui/src/pages/CustomPropertiesPageV1/CustomPropertiesPageV1.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryLeftPanel/GlossaryLeftPanel.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryLeftPanel/GlossaryLeftPanel.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/Glossary/GlossaryPage/GlossaryPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/UserPage/UserPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/UserPage/UserPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/UserPage/UserPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/UserPage/UserPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/rest/glossaryAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/glossaryAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/spacing.less](openmetadata-ui/src/main/resources/ui/src/styles/spacing.less)
- [openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomProperty.utils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/CustomProperty.utils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomProperty.utils.ts](openmetadata-ui/src/main/resources/ui/src/utils/CustomProperty.utils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Export/ExportUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/Export/ExportUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/GlobalSettingsUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/GlobalSettingsUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/GlossaryUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/TableClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/TableClassBase.ts)

</details>



## Purpose and Scope

This document describes the Playwright end-to-end testing framework used in OpenMetadata's UI layer. The framework validates user workflows across all entity types (tables, dashboards, topics, pipelines, etc.), permission controls, search functionality, and activity feeds through browser automation.

For information about CLI-based connector testing, see [CLI End-to-End Testing]() (Section 5.4). For overall testing strategy across all layers, see [Testing Strategy]() (Section 5.3). For CI/CD pipeline configuration that executes these tests, see [CI/CD Workflows]() (Section 5.2).

---

## Architecture Overview

The Playwright testing framework follows a class-based pattern with three primary layers:

Title: Testing Framework Architecture
```mermaid
graph TB
    subgraph "Test Specifications"
        ENTITY_SPEC["Entity.spec.ts<br/>Domain, Owner, Tier, Tags"]
        GLOSSARY_SPEC["Glossary.spec.ts<br/>Approval Workflows"]
        DOMAIN_SPEC["Domains.spec.ts<br/>Asset Assignment"]
        FEED_SPEC["ActivityFeed.spec.ts<br/>Widget Tests"]
    end

    subgraph "Support Classes"
        ENTITY_CLASS["EntityClass<br/>Base Operations"]
        TABLE_CLASS["TableClass"]
        TOPIC_CLASS["TopicClass"]
        USER_CLASS["UserClass"]
        GLOSSARY_CLASS["Glossary/GlossaryTerm"]
        DOMAIN_CLASS["Domain/SubDomain"]
    end

    subgraph "Utility Layer"
        ENTITY_UTILS["entity.ts<br/>visitEntityPage<br/>addOwner, assignTag"]
        COMMON_UTILS["common.ts<br/>getApiContext<br/>redirectToHomePage"]
        GLOSSARY_UTILS["glossary.ts<br/>approveGlossaryTermTask"]
        DOMAIN_UTILS["domain.ts<br/>addAssetsToDomain"]
    end

    subgraph "Playwright API"
        PAGE["Page"]
        API_CONTEXT["APIRequestContext"]
    end

    ENTITY_SPEC --> ENTITY_CLASS
    GLOSSARY_SPEC --> GLOSSARY_CLASS
    DOMAIN_SPEC --> DOMAIN_CLASS
    FEED_SPEC --> FEED_UTILS

    ENTITY_CLASS --> ENTITY_UTILS
    TABLE_CLASS --> ENTITY_CLASS
    TOPIC_CLASS --> ENTITY_CLASS

    ENTITY_CLASS --> COMMON_UTILS
    USER_CLASS --> COMMON_UTILS

    ENTITY_UTILS --> PAGE
    COMMON_UTILS --> API_CONTEXT
    GLOSSARY_UTILS --> PAGE
```

The framework separates concerns into:
- **Test Specifications**: High-level test scenarios organized by feature.
- **Support Classes**: Entity-specific logic and data management.
- **Utilities**: Reusable operations for common UI interactions.
- **Playwright API**: Direct browser and API interactions.

Sources: [openmetadata-ui/src/main/resources/ui/playwright/support/entity/EntityClass.ts:1-50](), [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:1-45](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Entity.spec.ts:78-95]()

---

## EntityClass Hierarchy

The `EntityClass` base class provides common test operations that all entity types inherit. Specific entity classes extend this base to add entity-specific logic.

Title: EntityClass Inheritance Structure
```mermaid
graph TB
    BASE["EntityClass<br/>endpoint: EntityTypeEndpoint<br/>type: string"]

    TABLE["TableClass<br/>endpoint: 'tables'"]
    TOPIC["TopicClass<br/>endpoint: 'topics'"]
    DASHBOARD["DashboardClass<br/>endpoint: 'dashboards'"]
    PIPELINE["PipelineClass<br/>endpoint: 'pipelines'"]
    MLMODEL["MlModelClass<br/>endpoint: 'mlmodels'"]
    CONTAINER["ContainerClass<br/>endpoint: 'containers'"]
    SEARCH_IDX["SearchIndexClass<br/>endpoint: 'searchIndexes'"]
    API_ENDPOINT["ApiEndpointClass<br/>endpoint: 'apiEndpoints'"]
    STORED_PROC["StoredProcedureClass<br/>endpoint: 'storedProcedures'"]
    DASHBOARD_DATA_MODEL["DashboardDataModelClass<br/>endpoint: 'dashboardDataModels'"]
    METRIC["MetricClass<br/>endpoint: 'metrics'"]
    CHART["ChartClass<br/>endpoint: 'charts'"]
    DIRECTORY["DirectoryClass<br/>endpoint: 'directories'"]
    FILE["FileClass<br/>endpoint: 'files'"]
    SPREADSHEET["SpreadsheetClass<br/>endpoint: 'spreadsheets'"]
    WORKSHEET["WorksheetClass<br/>endpoint: 'worksheets'"]

    BASE --> TABLE
    BASE --> TOPIC
    BASE --> DASHBOARD
    BASE --> PIPELINE
    BASE --> MLMODEL
    BASE --> CONTAINER
    BASE --> SEARCH_IDX
    BASE --> API_ENDPOINT
    BASE --> STORED_PROC
    BASE --> DASHBOARD_DATA_MODEL
    BASE --> METRIC
    BASE --> CHART
    BASE --> DIRECTORY
    BASE --> FILE
    BASE --> SPREADSHEET
    BASE --> WORKSHEET
```

Each entity class implements:
- **Entity creation via API** (`create(apiContext)`).
- **UI navigation** (`visitEntityPage(page)`).
- **Common operations** inherited from `EntityClass` or defined in `entity.ts`:
  - `addOwner()`: Manage owners (users/teams) [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:88-186]().
  - `assignTier()`: Assign/remove tier tags [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:446-490]().
  - `assignTag()`: Manage classification tags [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:718-775]().
  - `updateDescription()`: Edit descriptions [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:582-645]().

Sources: [openmetadata-ui/src/main/resources/ui/playwright/support/entity/EntityClass.ts:1-100](), [openmetadata-ui/src/main/resources/ui/playwright/support/entity/TableClass.ts:1-50](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Entity.spec.ts:78-95]()

---

## Test Utilities

### Entity Manipulation Utilities (`entity.ts`)

The `entity.ts` utility file provides reusable functions for common entity operations:

| Function | Purpose | Key Parameters | Line Reference |
|----------|---------|----------------|----------------|
| `waitForAllLoadersToDisappear()` | Wait for all loading spinners to disappear | `page`, `dataTestId='loader'` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:46-55]() |
| `visitEntityPage()` | Navigate to entity details via search | `page`, `searchTerm`, `dataTestId` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:57-86]() |
| `addOwner()` | Assign single owner (user/team) | `page`, `owner`, `endpoint`, `type='Users'` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:88-186]() |
| `addMultiOwner()` | Assign multiple owners | `page`, `ownerNames[]`, `endpoint`, `type` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:309-444]() |
| `assignTier()` | Set tier level | `page`, `tier`, `endpoint` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:446-490]() |
| `updateDescription()` | Edit entity description | `page`, `description`, `endpoint?` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:582-645]() |
| `assignTag()` | Add classification tag | `page`, `tag`, `endpoint` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:718-775]() |
| `assignGlossaryTerm()` | Add glossary term | `page`, `glossaryTerm`, `entityEndpoint` | [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:941-989]()

Sources: [openmetadata-ui/src/main/resources/ui/playwright/utils/entity.ts:46-1139]()

### Common Utilities (`common.ts`)

The `common.ts` file provides infrastructure and navigation functions:

| Function | Purpose | Line Reference |
|----------|---------|----------------|
| `uuid()` | Generate short unique ID (8 chars) | [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:22]() |
| `getApiContext()` | Get API context with cleanup handler | [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:124-130]() |
| `redirectToHomePage()` | Navigate to home page (`/my-data`) | [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:59-69]() |
| `removeLandingBanner()` | Close welcome screen banner | [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:77-98]() |
| `toastNotification()` | Verify toast alert messages | [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:180-190]() |
| `assignDomain()` | Assign domain to entity | [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:214-256]() |
| `clickOutside()` | Dismiss dropdowns/modals by clicking body | [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:192-199]()

Sources: [openmetadata-ui/src/main/resources/ui/playwright/utils/common.ts:22-512]()

---

## Glossary and Domain Testing

### Glossary Approval Workflows

Glossary tests validate hierarchical term management and approval workflows. If a glossary has reviewers, new terms enter a `Draft` state and require approval.

Title: Glossary Term Approval Flow
```mermaid
sequenceDiagram
    participant Admin as Admin User
    participant UI as GlossaryTermTab
    participant API as glossaryAPI.ts
    participant Reviewer as Reviewer User

    Admin->>UI: createGlossaryTerm()
    UI->>API: POST /api/v1/glossaryTerms (with status Draft)
    API-->>UI: Term status: Draft

    Reviewer->>UI: approveGlossaryTermTask()
    UI->>API: PUT /api/v1/feed/tasks/{id}/resolve (with status Approved)
    API-->>UI: Term status: Approved
    UI->>UI: validateGlossaryTerm()
```

Key functions in `glossary.ts`:
- `selectActiveGlossary()`: Navigate to glossary in left panel [openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts:67-91]().
- `createGlossaryTerm()`: Create glossary term [openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts:341-396]().
- `approveGlossaryTermTask()`: Approve term creation task [openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts:809-840]().

Sources: [openmetadata-ui/src/main/resources/ui/playwright/utils/glossary.ts:64-900](), [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTermTab/GlossaryTermTab.component.tsx:122-170](), [openmetadata-ui/src/main/resources/ui/src/rest/glossaryAPI.ts:1-100](), [openmetadata-service/src/main/java/org/openmetadata/service/resources/glossary/GlossaryTermResource.java:1-100]()

### Domain and Data Product Management

Domain tests focus on asset association and inheritance.

Title: Domain Asset Association
```mermaid
graph LR
    DOMAIN_PAGE["Domains.spec.ts"]
    DOMAIN_UTILS["domain.ts"]
    DOMAIN_UI["DomainSelectableTree.tsx"]
    API["/api/v1/domains/{id}"]

    DOMAIN_PAGE -- "calls setupAssetsForDomain()" --> DOMAIN_UTILS
    DOMAIN_PAGE -- "calls createDomain()" --> DOMAIN_UTILS
    DOMAIN_PAGE -- "calls addAssetsToDomain()" --> DOMAIN_UTILS
    DOMAIN_UTILS -- "interacts with" --> DOMAIN_UI
    DOMAIN_UI -- "sends PATCH request" --> API
```

Key functions in `domain.ts`:
- `createDomain()`: Create domain with form validation [openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts:370-421]().
- `addAssetsToDomain()`: Assign multiple assets to a domain [openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts:655-730]().
- `createDataProduct()`: Create a Data Product within a domain [openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts:556-612]().

Sources: [openmetadata-ui/src/main/resources/ui/playwright/utils/domain.ts:138-891](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Domains.spec.ts:170-218](), [openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableTree/DomainSelectableTree.tsx:1-100]()

---

## Activity Feed Testing

The `ActivityFeed.spec.ts` validates the landing page widget and user notifications.

Title: Activity Feed Interaction
```mermaid
sequenceDiagram
    participant User as UserClass
    participant Widget as KnowledgePanel.ActivityFeed
    participant Drawer as FeedEditor.component

    User->>Widget: View Activity Feed
    User->>Widget: reactOnFeed()
    Widget->>Widget: verify reactions (👍, 🎉, ❤️)
    User->>Widget: Click reply-count
    Widget->>Drawer: Open Thread
    User->>Drawer: Post reply
```

**Test Coverage**:
- **Sort Dropdown**: Tests "All Activity", "My Data", and "Following" filters [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ActivityFeed.spec.ts:181-201]().
- **Mentions**: Validates that mentioning a user triggers a notification [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ActivityFeed.spec.ts:374-400]().
- **Reactions**: Tests adding and removing emojis on feed posts [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ActivityFeed.spec.ts:643-660]().

Sources: [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ActivityFeed.spec.ts:116-857](), [openmetadata-ui/src/main/resources/ui/playwright/utils/activityFeed.ts:20]()

---

## Testing Patterns

### Page Fixtures and Browser Contexts

Tests use Playwright's `extend` pattern to create isolated, authenticated browser contexts for different roles (Admin, Data Consumer, Data Steward).

```typescript
const test = base.extend<{
  adminPage: Page;
  dataConsumerPage: Page;
}>({
  adminPage: async ({ browser }, use) => {
    const adminPage = await browser.newPage();
    await adminUser.login(adminPage);
    await use(adminPage);
    await adminPage.close();
  },
  // ...
});
```

Sources: [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Users.spec.ts:114-137](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Entity.spec.ts:102-118]()

### Sharding and Parallelization

To maintain performance, tests are sharded across multiple CI runners. Sharding is configured based on the database type (MySQL vs PostgreSQL).

| Database | Shards | config file |
|----------|--------|-------------|
| MySQL | 2 | `playwright-mysql.config.ts` |
| PostgreSQL | 6 | `playwright-postgres.config.ts` |

Sources: [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Teams.spec.ts:65](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/Entity.spec.ts:139-160]()

---

# Page: Data Asset Detail Pages and Lineage UI

# Data Asset Detail Pages and Lineage UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-ui/src/main/resources/ui/generateApplicationDocs.js](openmetadata-ui/src/main/resources/ui/generateApplicationDocs.js)
- [openmetadata-ui/src/main/resources/ui/playwright/constant/explore.ts](openmetadata-ui/src/main/resources/ui/playwright/constant/explore.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/AdvancedSearch.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/AdvancedSearch.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ExploreQuickFilters.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ExploreQuickFilters.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ExploreSortOrderFilter.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ExploreSortOrderFilter.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ImpactAnalysis.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/ImpactAnalysis.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/SearchExport.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/SearchExport.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/LineageSettings.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/LineageSettings.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/NestedChildrenUpdates.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Flow/NestedChildrenUpdates.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/CustomPropertiesPageObject.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/CustomPropertiesPageObject.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/DataQualityPageObject.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/DataQualityPageObject.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/LineagePageObject.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/LineagePageObject.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/OverviewPageObject.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/OverviewPageObject.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/RightPanelPageObject.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/RightPanelPageObject.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/SchemaPageObject.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/PageObject/Explore/SchemaPageObject.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DomainDataProductsRightPanel.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DomainDataProductsRightPanel.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ExplorePageRightPanel.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ExplorePageRightPanel.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ExploreTree.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ExploreTree.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/GlossaryTermRightPanel.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/GlossaryTermRightPanel.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/InputOutputPorts.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/InputOutputPorts.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/TagPageRightPanel.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/TagPageRightPanel.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/entity-data.setup.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/entity-data.setup.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/entity-data.teardown.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/entity-data.teardown.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/support/entity/EntityDataClass.ts](openmetadata-ui/src/main/resources/ui/playwright/support/entity/EntityDataClass.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/advancedSearch.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/advancedSearch.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/entityPanel.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/entityPanel.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/explore.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/explore.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/lineage.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/lineage.ts)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Applications/AutoPilotApplication.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Applications/AutoPilotApplication.md)
- [openmetadata-ui/src/main/resources/ui/public/locales/en-US/Applications/DataInsightsApplication.md](openmetadata-ui/src/main/resources/ui/public/locales/en-US/Applications/DataInsightsApplication.md)
- [openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_access-level.svg](openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_access-level.svg)
- [openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_access-type.svg](openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_access-type.svg)
- [openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_column-requested.svg](openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_column-requested.svg)
- [openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_duration.svg](openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_duration.svg)
- [openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_reason-access.svg](openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_reason-access.svg)
- [openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_ticket.svg](openmetadata-ui/src/main/resources/ui/src/assets/svg/ic_ticket.svg)
- [openmetadata-ui/src/main/resources/ui/src/components/APIEndpoint/APIEndpointSchema/APIEndpointSchema.tsx](openmetadata-ui/src/main/resources/ui/src/components/APIEndpoint/APIEndpointSchema/APIEndpointSchema.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/AppRouter/withAdvanceSearch.tsx](openmetadata-ui/src/main/resources/ui/src/components/AppRouter/withAdvanceSearch.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Container/ContainerDataModel/ContainerDataModel.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Container/ContainerDataModel/ContainerDataModel.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Container/ContainerDataModel/ContainerDataModel.tsx](openmetadata-ui/src/main/resources/ui/src/components/Container/ContainerDataModel/ContainerDataModel.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DashboardDetails/DashboardDetails.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DashboardDetails/DashboardDetails.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/DataModelDetails.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/DataModelDetails.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/DataModelDetails.interface.tsx](openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/DataModelDetails.interface.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/DataModelsTable.tsx](openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/DataModelsTable.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/ModelTab/ModelTab.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Dashboard/DataModel/DataModels/ModelTab/ModelTab.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataAssetRules/DataAssetRules.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataAssetRules/DataAssetRules.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/CommonWidgets/CommonWidgets.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataAssets/CommonWidgets/CommonWidgets.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/data-asset-header.less](openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/data-asset-header.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/DatabaseSchema/DatabaseSchemaTable/DatabaseSchemaTable.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/DatabaseSchema/DatabaseSchemaTable/DatabaseSchemaTable.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/SchemaTable/SchemaTable.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/SchemaTable/SchemaTable.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/SchemaTable/SchemaTable.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/SchemaTable/SchemaTable.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityInfoDrawer/EdgeInfoDrawer.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityInfoDrawer/EdgeInfoDrawer.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomControls.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNode.utils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/CustomNodeV1.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/EntityLineage.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/EntityLineage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/LineageLayers.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/lineage-layers.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageLayers/lineage-layers.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageNodeLabelV1.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageNodeLabelV1.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/LineageSearchSelect/LineageSearchSelect.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/NodeChildren/NodeChildren.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/custom-node.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/custom-node.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/entity-lineage.style.less](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/entity-lineage.style.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchModal.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchModal.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchProvider/AdvanceSearchProvider.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchProvider/AdvanceSearchProvider.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchProvider/AdvanceSearchProvider.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchProvider/AdvanceSearchProvider.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchProvider/AdvanceSearchProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Explore/AdvanceSearchProvider/AdvanceSearchProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Explore/advanced-search-modal.less](openmetadata-ui/src/main/resources/ui/src/components/Explore/advanced-search-modal.less)
- [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreV1.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreV1.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/exploreV1.less](openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/exploreV1.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/GlossaryTermReferences.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/GlossaryTermReferences.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/GlossaryTermSynonyms.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/GlossaryTermSynonyms.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/RelatedTerms.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Glossary/GlossaryTerms/tabs/RelatedTerms.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Lineage/Lineage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.tsx](openmetadata-ui/src/main/resources/ui/src/components/LineageTable/LineageTable.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MlModel/MlModelDetail/MlModelDetail.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/MlModel/MlModelDetail/MlModelDetail.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/MlModel/MlModelDetail/MlModelFeaturesList.tsx](openmetadata-ui/src/main/resources/ui/src/components/MlModel/MlModelDetail/MlModelFeaturesList.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Pipeline/Execution/Execution.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Pipeline/Execution/Execution.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Pipeline/Execution/execution.less](openmetadata-ui/src/main/resources/ui/src/components/Pipeline/Execution/execution.less)
- [openmetadata-ui/src/main/resources/ui/src/components/Pipeline/PipelineDetails/PipelineDetails.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Pipeline/PipelineDetails/PipelineDetails.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Pipeline/PipelineTaskTab/PipelineTaskTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/Pipeline/PipelineTaskTab/PipelineTaskTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Topic/TopicDetails/TopicDetails.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Topic/TopicDetails/TopicDetails.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Topic/TopicSchema/TopicSchema.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Topic/TopicSchema/TopicSchema.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Topic/TopicSchema/TopicSchema.tsx](openmetadata-ui/src/main/resources/ui/src/components/Topic/TopicSchema/TopicSchema.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Form/JSONSchema/JsonSchemaWidgets/QueryBuilderWidget/QueryBuilderWidget.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Form/JSONSchema/JsonSchemaWidgets/QueryBuilderWidget/QueryBuilderWidget.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Form/JSONSchema/JsonSchemaWidgets/QueryBuilderWidget/query-builder-widget.less](openmetadata-ui/src/main/resources/ui/src/components/common/Form/JSONSchema/JsonSchemaWidgets/QueryBuilderWidget/query-builder-widget.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/ListView/ListView.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/ListView/ListView.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/Table/Table.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/Table/table.less](openmetadata-ui/src/main/resources/ui/src/components/common/Table/table.less)
- [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/JSONLogicSearch.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/JSONLogicSearch.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Lineage.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/Lineage.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/explore.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/explore.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.interface.tsx](openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.interface.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx](openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/context/PermissionProvider/PermissionProvider.interface.ts](openmetadata-ui/src/main/resources/ui/src/context/PermissionProvider/PermissionProvider.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/enums/AdvancedSearch.enum.ts](openmetadata-ui/src/main/resources/ui/src/enums/AdvancedSearch.enum.ts)
- [openmetadata-ui/src/main/resources/ui/src/hooks/useDataAccessRequest.ts](openmetadata-ui/src/main/resources/ui/src/hooks/useDataAccessRequest.ts)
- [openmetadata-ui/src/main/resources/ui/src/mocks/SearchIndex.mock.ts](openmetadata-ui/src/main/resources/ui/src/mocks/SearchIndex.mock.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/APICollectionPage/APICollectionPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/APICollectionPage/APICollectionPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/APICollectionPage/APIEndpointsTab.tsx](openmetadata-ui/src/main/resources/ui/src/pages/APICollectionPage/APIEndpointsTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/ContainerPage/ContainerPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/ContainerPage/ContainerPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/DatabaseDetailsPage/DatabaseDetailsPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/DatabaseDetailsPage/DatabaseDetailsPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/DatabaseSchemaPage/DatabaseSchemaPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/DatabaseSchemaPage/DatabaseSchemaPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/DatabaseSchemaPage/SchemaTablesTab.tsx](openmetadata-ui/src/main/resources/ui/src/pages/DatabaseSchemaPage/SchemaTablesTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/ExplorePage/ExplorePage.interface.ts](openmetadata-ui/src/main/resources/ui/src/pages/ExplorePage/ExplorePage.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/ExplorePage/ExplorePageV1.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/ExplorePage/ExplorePageV1.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/PlatformLineage/platform-lineage.less](openmetadata-ui/src/main/resources/ui/src/pages/PlatformLineage/platform-lineage.less)
- [openmetadata-ui/src/main/resources/ui/src/pages/SearchIndexDetailsPage/SearchIndexDetailsPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/SearchIndexDetailsPage/SearchIndexDetailsPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/SearchIndexDetailsPage/SearchIndexFieldsTable/SearchIndexFieldsTable.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/SearchIndexDetailsPage/SearchIndexFieldsTable/SearchIndexFieldsTable.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/SearchIndexDetailsPage/SearchIndexFieldsTable/SearchIndexFieldsTable.tsx](openmetadata-ui/src/main/resources/ui/src/pages/SearchIndexDetailsPage/SearchIndexFieldsTable/SearchIndexFieldsTable.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/ServiceDetailsPage/ServiceDetailsPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/ServiceDetailsPage/ServiceDetailsPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/ServiceDetailsPage/ServiceMainTabContent.tsx](openmetadata-ui/src/main/resources/ui/src/pages/ServiceDetailsPage/ServiceMainTabContent.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedurePage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedurePage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedurePage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedurePage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedureTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedureTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedureTab.tsx](openmetadata-ui/src/main/resources/ui/src/pages/StoredProcedure/StoredProcedureTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.tsx)
- [openmetadata-ui/src/main/resources/ui/src/styles/components/radio.less](openmetadata-ui/src/main/resources/ui/src/styles/components/radio.less)
- [openmetadata-ui/src/main/resources/ui/src/styles/components/react-awesome-query.less](openmetadata-ui/src/main/resources/ui/src/styles/components/react-awesome-query.less)
- [openmetadata-ui/src/main/resources/ui/src/styles/components/table.less](openmetadata-ui/src/main/resources/ui/src/styles/components/table.less)
- [openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/ApplicationUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/ApplicationUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/CanvasUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataAssetsHeader.utils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DataAssetsHeader.utils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataAssetsHeader.utils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DataAssetsHeader.utils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DatasetDetailsUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/DatasetDetailsUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Export/ExportUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/Export/ExportUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/JSONLogicSearchClassBase.ts](openmetadata-ui/src/main/resources/ui/src/utils/JSONLogicSearchClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/Lineage/LineageUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/QueryBuilderUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/QueryBuilderUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/QueryBuilderUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/QueryBuilderUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/ServiceMainTabContentUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/ServiceMainTabContentUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/TableTags/TableTags.utils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/TableTags/TableTags.utils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/TableUtils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/TableUtils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/TableUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/TableUtils.tsx)

</details>



This page documents the implementation of the OpenMetadata web interface for exploring data assets, viewing detailed entity information, and visualizing data lineage.

## Entity Detail Pages

OpenMetadata utilizes a consistent pattern for displaying data assets (Tables, Topics, Dashboards, etc.) and services. Each entity type has a dedicated page component that manages state, permissions, and tab-based navigation.

### Component Structure and Logic
The detail pages are typically located in `openmetadata-ui/src/main/resources/ui/src/pages/`. They follow a common lifecycle:
1.  **FQN Resolution**: Extracting the Fully Qualified Name (FQN) from the URL using the `useFqn` hook [openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.tsx:136-139]().
2.  **Permission Check**: Fetching user permissions for the specific entity via `PermissionProvider` [openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.tsx:120-120]().
3.  **Data Fetching**: Loading entity details (owners, tags, followers, etc.) using REST clients like `getTableDetailsByFQN` [openmetadata-ui/src/main/resources/ui/src/rest/tableAPI.ts]() or `getServiceByFQN` [openmetadata-ui/src/main/resources/ui/src/rest/serviceAPI.ts]() [openmetadata-ui/src/main/resources/ui/src/pages/ServiceDetailsPage/ServiceDetailsPage.tsx:116-116]().
4.  **Header Rendering**: Using the `DataAssetsHeader` to show metadata summaries [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.component.tsx:112-142]().

### Key Detail Page Components

| Component | Entity Type | Key Features |
| :--- | :--- | :--- |
| `TableDetailsPageV1` | Table | Schema (Columns), Profiler, Data Quality, Queries, Lineage [openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.tsx:110-110]() |
| `ServiceDetailsPage` | Service | Connection details, Ingestion pipelines, Children assets [openmetadata-ui/src/main/resources/ui/src/pages/ServiceDetailsPage/ServiceDetailsPage.tsx:12-12]() |
| `ContainerPage` | Storage Container | Data Model, Children, Custom Properties [openmetadata-ui/src/main/resources/ui/src/pages/ContainerPage/ContainerPage.tsx:90-90]() |
| `DatabaseSchemaPage` | DB Schema | Tables list, Stored Procedures [openmetadata-ui/src/main/resources/ui/src/pages/DatabaseSchemaPage/DatabaseSchemaPage.component.tsx:96-96]() |
| `SearchIndexDetailsPage` | Search Index | Fields, Data Quality, Lineage |
| `StoredProcedurePage` | Stored Procedure | Parameters, Code, Lineage |

### DataAssetsHeader Component
The `DataAssetsHeader` is a shared component that provides a unified interface for entity actions. It handles:
*   **Entity Naming**: Displaying and editing display names [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.component.tsx:128-128]().
*   **Ownership & Tiering**: Quick updates for owners and tiers [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.component.tsx:125-126]().
*   **Status Badges**: Displaying soft-deleted status or DQ alerts [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.component.tsx:96-96]().

### Entity Detail Page Architecture
Title: Natural Language to Code Entity Space - Detail Pages
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User views Table 'Orders'"]
    end

    subgraph "Code Entity Space"
        Route["ROUTES.TABLE_DETAILS"] --> TablePage["TableDetailsPageV1.tsx"]
        TablePage --> UseFqn["useFqn() Hook"]
        TablePage --> FetchAPI["getTableDetailsByFQN()"]
        TablePage --> DAHeader["DataAssetsHeader.component.tsx"]
        DAHeader --> ManageBtn["ManageButton.tsx"]
        TablePage --> Tabs["AntD Tabs (Schema, Lineage, Profiler)"]
    end

    UserRequest --> Route
```
Sources: [openmetadata-ui/src/main/resources/ui/src/pages/TableDetailsPageV1/TableDetailsPageV1.tsx:110-161](), [openmetadata-ui/src/main/resources/ui/src/components/DataAssets/DataAssetsHeader/DataAssetsHeader.component.tsx:112-142]()

---

## Lineage Visualization

OpenMetadata provides an interactive lineage graph using **React Flow** for rendering and **ELK (Eclipse Layout Kernel)** for automated node positioning.

### LineageProvider and State
The `LineageProvider` context manages the global state of the lineage graph, including:
*   **Nodes and Edges**: State for React Flow elements [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx:187-191]().
*   **Traced Columns**: Tracking column-level lineage paths [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx:159-161]().
*   **Edit Mode**: Toggling the ability to manually add or remove edges [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx:156-156]().

### Layout and Rendering
Lineage layouting is performed using the `ELKLayout` utility, which calculates node coordinates based on the graph structure [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx:119-119]().

1.  **Node Creation**: `createNodes` transforms entity references into React Flow nodes [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx:105-105]().
2.  **Edge Creation**: `createEdgesAndEdgeMaps` establishes connections between nodes [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx:102-102]().
3.  **Positioning**: `positionNodesUsingElk` applies the layout algorithm to ensure a clean, non-overlapping visualization [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx:122-122]().

### Manual Lineage Editing
Users can edit lineage by dragging handles between nodes. The UI calls `addLineage` [openmetadata-ui/src/main/resources/ui/src/rest/miscAPI.ts]() or `deleteLineageEdge` [openmetadata-ui/src/main/resources/ui/src/rest/miscAPI.ts]() to persist changes. The `editLineage` function in Playwright tests simulates this interaction [openmetadata-ui/src/main/resources/ui/playwright/utils/lineage.ts:124-128]().

### Lineage Implementation Flow
Title: Lineage Data Flow and Visualization
```mermaid
graph LR
    subgraph "Backend API"
        API["/api/v1/lineage/getLineage"]
    end

    subgraph "LineageProvider.tsx"
        Fetch["getLineageDataByFQN"]
        State["Set EntityLineage State"]
        Parse["parseLineageData"]
    end

    subgraph "Visualization Engine"
        ELK["ELKLayout (utils/Lineage/Layout/ELKUtil/ELKUtil.ts)"]
        RF["React Flow Renderer"]
        CustomNode["CustomNodeV1.component"]
    end

    API --> Fetch
    Fetch --> State
    State --> Parse
    Parse --> ELK
    ELK --> RF
    RF --> CustomNode
```
Sources: [openmetadata-ui/src/main/resources/ui/src/context/LineageProvider/LineageProvider.tsx:90-125](), [openmetadata-ui/src/main/resources/ui/src/utils/EntityLineageUtils.tsx:159-208]()

---

## Explore and Search UI

The Explore page provides the primary interface for data discovery, featuring advanced filtering and quick filters.

### Search and Filters
The UI uses a centralized `searchQuery` API to fetch results [openmetadata-ui/src/main/resources/ui/src/rest/searchAPI.ts](). Filters are categorized into:
*   **Quick Filters**: Pre-defined shortcuts for common fields like Owners, Tags, and Services. These are often rendered using `ExploreQuickFilters` [openmetadata-ui/src/main/resources/ui/src/components/Explore/ExploreQuickFilters.tsx]().
*   **Advanced Filters**: A query builder interface that allows complex logic (AND/OR) across various entity fields [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:20-45](). The `AdvancedSearchClassBase` [openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchClassBase.ts:60-60]() provides the configuration for the query builder, including custom operators and widgets.

### Advanced Search Constants
The dropdown items for advanced search are dynamically populated based on the search index (e.g., Table vs. Dashboard).

| Category | Fields | Source |
| :--- | :--- | :--- |
| Common | Domains, Owners, Tags, Tier, Service | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:20-45]() |
| Table | Database, Schema, Column, Table Type | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:82-103]() |
| Dashboard | Data Model, Chart, Project | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:105-118]() |
| Pipeline | Task | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:135-140]() |
| Search Index | Field | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:142-147]() |
| ML Model | Feature | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:149-154]() |
| Topic | Schema Field | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:156-161]() |
| API Endpoint | Request Schema Field, Response Schema Field | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:162-171]() |
| Container | Column | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:173-178]() |
| Column | Data Type, Table, Database, Schema | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:180-196]() |
| Glossary | Domain, Owner, Tag, Glossary, Status | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:198-220]() |
| Tag | Domain, Classification | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:222-231]() |
| Data Product | Domain, Owner | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:233-242]() |
| Domain/Data Product Assets | Entity Type, Owner, Tag, Tier, Service, Service Type | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:244-272]() |
| Glossary Assets | Entity Type, Domain, Owner, Tag, Tier, Service, Service Type | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:274-306]() |
| Tag Assets | Entity Type, Domain, Owner, Tag, Tier, Service, Service Type | [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:308-336]() |

### Explore View Components
*   **ExploreV1**: The main layout component for the discovery page [openmetadata-ui/src/main/resources/ui/src/components/ExploreV1/ExploreV1.component.tsx]().
*   **EntitySummaryPanel**: A side panel that provides a quick preview of an entity's metadata without leaving the search results [openmetadata-ui/src/main/resources/ui/src/components/Explore/EntitySummaryPanel/EntitySummaryPanel.component.tsx]().
*   **ExploreTree**: A component that displays a hierarchical view of services, databases, and schemas, allowing users to browse assets by their organizational structure [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/ExploreTree.spec.ts](). Functions like `expandServiceInExploreTree` [openmetadata-ui/src/main/resources/ui/playwright/utils/explore.ts:165-182]() and `expandDatabaseInExploreTree` [openmetadata-ui/src/main/resources/ui/playwright/utils/explore.ts:196-209]() are used in Playwright tests to interact with this tree.

Sources: [openmetadata-ui/src/main/resources/ui/src/constants/AdvancedSearch.constants.ts:20-336](), [openmetadata-ui/src/main/resources/ui/src/rest/searchAPI.ts](), [openmetadata-ui/src/main/resources/ui/src/utils/AdvancedSearchClassBase.ts:60-60](), [openmetadata-ui/src/main/resources/ui/playwright/utils/explore.ts:165-209]()

---

# Page: Data Quality and Profiler UI

# Data Quality and Profiler UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestSuiteResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestSuiteResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityTimeSeriesRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResolutionStatusRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResolutionStatusRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResultRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResultRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityTimeSeriesResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityTimeSeriesResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResolutionStatusResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResolutionStatusResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResultResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResultResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/TestCaseResultIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/TestCaseResultIndex.java)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/BundleSuiteBulkOperations.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/BundleSuiteBulkOperations.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/CertificationFilter.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/CertificationFilter.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/DataQualityDashboard.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/DataQualityDashboard.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/IncidentManagerDateFilter.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataQuality/IncidentManagerDateFilter.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/TestSuite.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/TestSuite.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/dataQuality.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/dataQuality.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/incidentManager.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/incidentManager.ts)
- [openmetadata-ui/src/main/resources/ui/src/assets/svg/icon-test-suite.svg](openmetadata-ui/src/main/resources/ui/src/assets/svg/icon-test-suite.svg)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractQualityFormTab/contract-quality-form-tab.less](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractQualityFormTab/contract-quality-form-tab.less)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/AddToBundleSuiteModal/AddToBundleSuiteModal.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/AddToBundleSuiteModal/AddToBundleSuiteModal.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/BundleSuiteForm/BundleSuiteForm.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/BundleSuiteForm/BundleSuiteForm.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/ChartWidgets/EntityHealthStatusPieChartWidget/EntityHealthStatusPieChartWidget.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/ChartWidgets/EntityHealthStatusPieChartWidget/EntityHealthStatusPieChartWidget.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQualityDashboard/DataQualityDashboard.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQualityDashboard/DataQualityDashboard.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQualityDashboard/DataQualityDashboard.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQualityDashboard/DataQualityDashboard.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQualityDashboard/DataQualityDashboard.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/DataQualityDashboard/DataQualityDashboard.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/DimensionalityTab/DimensionalityTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/DimensionalityTab/DimensionalityTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/Severity/InlineSeverity.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTab.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTab.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTabClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTabClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTabClassBase.ts](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/TestCaseResultTabClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/test-case-result-tab.style.less](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseResultTab/test-case-result-tab.style.less)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/ChipTrigger.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/ChipTrigger.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/FailureReasonChipGroup.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/FailureReasonChipGroup.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentScrollableList.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentScrollableList.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusIcons.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusIcons.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverHeader.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverHeader.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverShell.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineIncidentStatus/IncidentStatusPopoverShell.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/TestCaseStatus/InlineTestCaseIncidentStatus.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/incident-manager.style.less](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/IncidentManager/incident-manager.style.less)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestCases/TestCases.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestCases/TestCases.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestCases/TestCases.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestCases/TestCases.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/ColumnProfileTable/ColumnProfileTable.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/ColumnProfileTable/ColumnProfileTable.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/ColumnProfileTable/ColumnProfileTable.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/ColumnProfileTable/ColumnProfileTable.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/QualityTab/QualityTab.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/QualityTab/QualityTab.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/QualityTab/QualityTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/QualityTab/QualityTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/TableProfiler.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/TableProfiler.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/TableProfilerProvider.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/TableProfilerProvider.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/TableProfilerProvider.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TableProfiler/TableProfilerProvider.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummary/TestSummaryGraph.constants.ts](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummary/TestSummaryGraph.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummary/TestSummaryGraph.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummary/TestSummaryGraph.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummary/TestSummaryGraph.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummary/TestSummaryGraph.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummaryCustomTooltip/TestSummaryCustomTooltip.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummaryCustomTooltip/TestSummaryCustomTooltip.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummaryCustomTooltip/TestSummaryCustomTooltip.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummaryCustomTooltip/TestSummaryCustomTooltip.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummaryCustomTooltip/test-summary-custom-tooltip.less](openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/TestSummaryCustomTooltip/test-summary-custom-tooltip.less)
- [openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/IncidentManager/IncidentManager.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/Chart.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/Chart.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/CustomPieChart.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/CustomPieChart.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/CustomPieChart.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/CustomPieChart.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/chart.less](openmetadata-ui/src/main/resources/ui/src/components/Visualisations/Chart/chart.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/EntityDescription/description-v1.less](openmetadata-ui/src/main/resources/ui/src/components/common/EntityDescription/description-v1.less)
- [openmetadata-ui/src/main/resources/ui/src/components/common/TestCaseStatusSummaryIndicator/TestCaseStatusSummaryIndicator.component.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/TestCaseStatusSummaryIndicator/TestCaseStatusSummaryIndicator.component.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/TestCaseStatusSummaryIndicator/TestCaseStatusSummaryIndicator.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/TestCaseStatusSummaryIndicator/TestCaseStatusSummaryIndicator.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/constants/DataQuality.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/DataQuality.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/profiler.constant.ts](openmetadata-ui/src/main/resources/ui/src/constants/profiler.constant.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManager.interface.ts](openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManager.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/IncidentManagerDetailPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/IncidentManagerDetailPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/IncidentManagerDetailPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/IncidentManagerDetailPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/TestCaseClassBase.test.ts](openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/TestCaseClassBase.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/TestCaseClassBase.ts](openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/TestCaseClassBase.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/useTestCase.store.ts](openmetadata-ui/src/main/resources/ui/src/pages/IncidentManager/IncidentManagerDetailPage/useTestCase.store.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/TagPage/TagPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TagPage/TagPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteDetailsPage/TestSuiteDetailsPage.component.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteDetailsPage/TestSuiteDetailsPage.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteDetailsPage/TestSuiteDetailsPage.test.tsx](openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteDetailsPage/TestSuiteDetailsPage.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/rest/dataQualityDashboardAPI.test.ts](openmetadata-ui/src/main/resources/ui/src/rest/dataQualityDashboardAPI.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/rest/dataQualityDashboardAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/dataQualityDashboardAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/rest/incidentManagerAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/incidentManagerAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/CommonUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/CommonUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/CommonUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CommonUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/DataQualityUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/DataQualityUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/DataQualityUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/DataQualityUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/TestSummaryGraphUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/TestSummaryGraphUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/TestSummaryGraphUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/DataQuality/TestSummaryGraphUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/date-time/DateTimeUtils.test.ts](openmetadata-ui/src/main/resources/ui/src/utils/date-time/DateTimeUtils.test.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/date-time/DateTimeUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/date-time/DateTimeUtils.ts)

</details>





The Data Quality and Profiler UI in OpenMetadata provides a comprehensive interface for monitoring data reliability, configuring automated tests, and managing data quality incidents. It bridges the gap between technical metadata and operational health by visualizing profiling metrics and test execution results.

## Data Quality Architecture and Data Flow

The UI interacts with the backend through a set of specialized REST APIs under the `/api/v1/dataQuality` namespace. Data flow typically originates from the OpenMetadata Ingestion Framework (executing tests), which pushes results to the server. The React frontend then queries these results to render dashboards and incident logs.

### Interaction Diagram: UI to Backend

The following diagram illustrates how UI components interact with the Data Quality repositories and the Incident Manager.

```mermaid
graph TD
    subgraph "React Frontend Space"
        DQ_Page["DataQualityPage"]
        TS_Details["TestSuiteDetailsPage"]
        IM_Manager["IncidentManager"]
        TC_Form["TestCaseForm"]
    end

    subgraph "Backend Entity Space (Java)"
        TC_Repo["TestCaseRepository"]
        TS_Repo["TestSuiteRepository"]
        IM_Repo["TestCaseResolutionStatusRepository"]
    end

    subgraph "REST API Layer"
        TC_API["/api/v1/dataQuality/testCases"]
        TS_API["/api/v1/dataQuality/testSuites"]
        IM_API["/api/v1/dataQuality/testCaseResolutionStatus"]
    end

    DQ_Page --> TC_API
    TS_Details --> TS_API
    IM_Manager --> IM_API
    TC_Form --> TC_API

    TC_API --> TC_Repo
    TS_API --> TS_Repo
    IM_API --> IM_Repo
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts:138-140](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResolutionStatusRepository.java:64-70]()

---

## Key Components

### 1. DataQualityPage
The central hub for data quality, located at `openmetadata-ui/src/main/resources/ui/src/pages/DataQuality/DataQualityPage.tsx`. It organizes data quality assets into three primary tabs:
*   **Test Cases**: A searchable list of all individual tests across the platform.
*   **Test Suites**: Logical groupings of test cases (both executable and bundle suites).
*   **Incident Manager**: A workflow tool for tracking failed tests.

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/DataQuality/TestCases/TestCases.component.tsx:90-103]()

### 2. TestSuiteDetailsPage
This component manages the lifecycle of a `TestSuite` entity. It supports:
*   **Logical Grouping**: Adding existing test cases to a suite via `addTestCasesToLogicalTestSuiteBulk` [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts:228-247]().
*   **Pipeline Management**: Viewing and triggering ingestion pipelines associated with executable suites [openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteDetailsPage/TestSuiteDetailsPage.component.tsx:44-46]().
*   **Permissions**: Uses `usePermissionProvider` to gate actions like `EditAll` or `Delete` [openmetadata-ui/src/main/resources/ui/src/pages/TestSuiteDetailsPage/TestSuiteDetailsPage.component.tsx:146-157]().

### 3. Incident Manager
The Incident Manager handles the resolution workflow for failed test cases. It is implemented in `IncidentManager.component.tsx` and interacts with the `TestCaseResolutionStatusRepository`.

**Key Features:**
*   **Lifecycle States**: Transitions incidents through `Acknowledge`, `Assigned`, and `Resolved` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResolutionStatusRepository.java:156-161]().
*   **Assignment**: Allows assigning incidents to specific users or teams [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts:188-195]().
*   **Severity**: Supports setting incident severity levels (e.g., Severity 1, Severity 2) [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseResolutionStatusRepository.java:145-146]().

---

## Profiler and Test Execution

The Profiler UI is embedded within the `TableDetailsPage` and `ColumnDetailsPage` under the "Profiler" tab. It visualizes data distributions and test results.

### Profiler Data Flow

```mermaid
sequenceDiagram
    participant UI as "DataQualityTab (React)"
    participant API as "testAPI.ts"
    participant BE as "TestCaseRepository (Java)"
    participant DB as "Database (MySQL/Postgres)"

    UI->>API: getListTestCaseResults(fqn, params)
    API->>BE: GET /api/v1/dataQuality/testCases/testCaseResults/{fqn}
    BE->>DB: Query test_case_result_time_series
    DB-->>BE: Result List
    BE-->>API: 200 OK (TestCaseResult[])
    API-->>UI: Render TestSummaryGraph
```

**Sources:** [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts:156-169](), [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx:82-97]()

### DataQualityTab Implementation
The `DataQualityTab` component renders the status of tests for a specific entity. It uses `TestCaseStatus` (Success, Failed, Aborted) to color-code the UI [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx:126-137](). It also provides a `TestCaseIncidentManagerStatus` component to view the current incident state directly from the profiler view [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx:72-73]().

---

## Test Case Forms and Configuration

Test cases are created and edited using the `TestCaseForm` and `ParameterForm` components.

| Component | Purpose | Key Function/Class |
| :--- | :--- | :--- |
| `TestCaseForm` | Main form for defining test metadata and selecting a test definition. | `TestCaseForm.tsx` |
| `ParameterForm` | Dynamically generates inputs based on the `TestDefinition` parameter requirements. | `ParameterForm.tsx` |
| `EditTestCaseModalV1` | Provides a modal interface for updating existing test configurations. | `EditTestCaseModalV1.tsx` |

**Sources:** [openmetadata-ui/src/main/resources/ui/src/components/Database/Profiler/DataQualityTab/DataQualityTab.tsx:69-71](), [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts:184-191]()

### API Integration for Test Management
The UI utilizes several critical functions from `testAPI.ts` to manage these entities:
*   `createTestCase`: Sends a `POST` request to `/dataQuality/testCases` [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts:184-190]().
*   `updateTestCaseById`: Uses `PATCH` requests (via `fast-json-patch`) for partial updates [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts:193-200]().
*   `getTestCaseExecutionSummary`: Fetches aggregated counts of success/failure for a specific Test Suite [openmetadata-ui/src/main/resources/ui/src/rest/testAPI.ts:202-209]().

---

## E2E Testing and Validation

Data quality workflows are heavily validated using Playwright. The `TableClass` and `ServiceBaseClass` provide helper methods for setting up tests in a headless environment.

*   **Service Creation**: `ServiceBaseClass.createService` handles the UI steps for adding database services and ingestion pipelines [openmetadata-ui/src/main/resources/ui/playwright/support/entity/ingestion/ServiceBaseClass.ts:89-105]().
*   **Incident Lifecycle**: `IncidentManager.spec.ts` validates the transition from failure detection to resolution [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts:135-138]().
*   **Logical Suites**: `TestSuite.spec.ts` verifies the creation of bundle suites and the filtering of test cases by status or table [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/TestSuite.spec.ts:71-82]().

**Sources:** [openmetadata-ui/src/main/resources/ui/playwright/support/entity/TableClass.ts:55-70](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/IncidentManager.spec.ts:71-85]()

---

# Page: Bulk Import/Export and CSV Operations

# Bulk Import/Export and CSV Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkEditEntity.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkEditEntity.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkImport.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkImport.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkImportWithDotInName.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkImportWithDotInName.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataAssetRulesDisabled.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataAssetRulesDisabled.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataAssetRulesEnabled.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/DataAssetRulesEnabled.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/CSVImportWithQuotesAndCommas.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/CSVImportWithQuotesAndCommas.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/asyncDelete.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/asyncDelete.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/dataAssetRules.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/dataAssetRules.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/importUtils.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/importUtils.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/websocket.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/websocket.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/BulkEditEntity/BulkEditEntity.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/BulkEditEntity/BulkEditEntity.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/BulkEditEntity/BulkEditEntity.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/BulkEditEntity/BulkEditEntity.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/EditTableTypePropertyModal.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/EditTableTypePropertyModal.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/TableTypePropertyEditTable.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/TableTypePropertyEditTable.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/TableTypePropertyEditTable.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/TableTypePropertyEditTable.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/TableTypePropertyEditTable.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/CustomPropertyTable/TableTypeProperty/TableTypePropertyEditTable.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableList/DomainSelectableList.interface.ts](openmetadata-ui/src/main/resources/ui/src/components/common/DomainSelectableList/DomainSelectableList.interface.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/common/EntitySelectableList/EntitySelectableList.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/EntitySelectableList/EntitySelectableList.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/constants/BulkImport.constant.ts](openmetadata-ui/src/main/resources/ui/src/constants/BulkImport.constant.ts)
- [openmetadata-ui/src/main/resources/ui/src/constants/Glossary.contant.ts](openmetadata-ui/src/main/resources/ui/src/constants/Glossary.contant.ts)
- [openmetadata-ui/src/main/resources/ui/src/hooks/useGridEditController.ts](openmetadata-ui/src/main/resources/ui/src/hooks/useGridEditController.ts)
- [openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/BulkEntityImportPage.tsx](openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/BulkEntityImportPage.tsx)
- [openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/bulk-entity-import-page.less](openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/bulk-entity-import-page.less)
- [openmetadata-ui/src/main/resources/ui/src/rest/importExportAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/importExportAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/styles/components/om-rdg.less](openmetadata-ui/src/main/resources/ui/src/styles/components/om-rdg.less)
- [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSVUtilsClassBase.test.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSVUtilsClassBase.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSVUtilsClassBase.tsx](openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSVUtilsClassBase.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/CustomizeGlossaryPage/CustomizeGlossaryPage.ts](openmetadata-ui/src/main/resources/ui/src/utils/CustomizeGlossaryPage/CustomizeGlossaryPage.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityBulkEdit/EntityBulkEditUtils.tsx](openmetadata-ui/src/main/resources/ui/src/utils/EntityBulkEdit/EntityBulkEditUtils.tsx)
- [openmetadata-ui/src/main/resources/ui/src/utils/EntityImport/EntityImportUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/EntityImport/EntityImportUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/GlossaryTerm/GlossaryTermUtil.tsx](openmetadata-ui/src/main/resources/ui/src/utils/GlossaryTerm/GlossaryTermUtil.tsx)

</details>



OpenMetadata provides a robust framework for managing metadata at scale through bulk operations. This system allows users to export entity details to CSV files, perform bulk edits using a grid-based interface, and import data back into the system with validation and error reporting.

## Overview of CSV Operations

The bulk operation framework is built on top of a React-based data grid (`react-data-grid`) and utilizes the `papaparse` library for CSV parsing and generation [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx:16-17](). The system handles complex data types, including hierarchical tags, owner references, and custom properties.

### Data Flow for Import/Export

The following diagram illustrates the flow from the UI components through the utility layer to the backend APIs.

**Import/Export Data Flow**
```mermaid
graph TD
    subgraph "UI Layer"
        A["EntityExportModalProvider"] -->|triggerExport| B["BulkEntityImportPage"]
        C["BulkEditEntity"] -->|editCells| D["useGridEditController"]
    end

    subgraph "Utility Layer"
        B -->|parseCSV| E["CSV.utils.tsx"]
        E -->|getEditor| F["CSVUtilsClassBase"]
        F -->|renderEditCell| G["Custom Editors (User/Tag/Markdown)"]
    end

    subgraph "Backend Space"
        E -->|API Request| H["importAsync (REST API)"]
        H -->|Validation| I["TypeRepository / EntityRepository"]
        I -->|Schema Extraction| J["SchemaFieldExtractor"]
    end
```
Sources: [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx:127-161](), [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityExportModalProvider/EntityExportModalProvider.component.tsx:94-150](), [openmetadata-service/src/main/java/org/openmetadata/service/util/SchemaFieldExtractor.java:93-105]()

---

## Core Utility Classes

### CSV.utils.tsx
This file contains the foundational logic for transforming CSV data into grid-compatible structures and vice versa.

*   **`getColumnConfig`**: Generates configuration for grid columns based on the entity type and field requirements. It maps specific columns like `description` or `tags` to predefined widths and editors [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx:127-161]().
*   **`getEntityColumnsAndDataSourceFromCSV`**: Converts raw CSV string arrays into the `columns` and `dataSource` objects required by the UI grid [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx:163-203]().
*   **`getCSVStringFromColumnsAndDataSource`**: The inverse operation, using `unparse` to create a CSV string from the grid state [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx:205-226]().

### CSVUtilsClassBase
A base class providing extensible logic for CSV operations, specifically focusing on UI editors and column behavior.

*   **`getEditor`**: A factory method that returns specific React components for cell editing based on the column name. For example, it returns `UserTeamSelectableList` for "owner" and `ModalWithMarkdownEditor` for "description" [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSVUtilsClassBase.tsx:66-145]().
*   **`columnsWithMultipleValuesEscapeNeeded`**: Defines which columns (like `synonyms` or `tags`) require special escaping when they contain multiple semicolon-separated values [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSVUtilsClassBase.tsx:47-64]().

Sources: [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSV.utils.tsx:46-57](), [openmetadata-ui/src/main/resources/ui/src/utils/CSV/CSVUtilsClassBase.tsx:42-145]()

---

## Bulk Edit and Import Features

### EntityExportModalProvider
This component manages the lifecycle of export jobs. It handles both synchronous file downloads and asynchronous background jobs via WebSockets [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityExportModalProvider/EntityExportModalProvider.component.tsx:50-54]().

*   **`handleExport`**: Initiates the export. If the export is for "Bulk Edit", it defaults to CSV and calls the `onExport` callback provided by the entity page [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityExportModalProvider/EntityExportModalProvider.component.tsx:94-150]().
*   **`handleCSVExportJobUpdate`**: Listens for WebSocket updates. When a job status reaches `COMPLETED`, it triggers the download or updates the local state for bulk editing [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityExportModalProvider/EntityExportModalProvider.component.tsx:176-204]().

### BulkEntityImportPage Component
This component serves as the main entry point for bulk import operations. It orchestrates the steps of uploading a CSV, validating its content, and importing the data into OpenMetadata. It uses `react-papaparse` for CSV parsing and `react-data-grid` for displaying and editing the data. WebSocket connections are used to track the progress of asynchronous import jobs [openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/BulkEntityImportPage.tsx:38-39]().

The import process follows a multi-step wizard:
1.  **Upload**: Users upload a CSV file. The component uses `getEntityColumnsAndDataSourceFromCSV` to parse the file and populate the data grid [openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/BulkEntityImportPage.tsx:175-183]().
2.  **Validation**: The parsed data is sent to the backend for a `dryRun` validation. The results are displayed, highlighting any errors [openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/BulkEntityImportPage.tsx:300-302]().
3.  **Import**: If validation passes, the user can proceed to import the data. The component tracks the import status via WebSockets [openmetadata-ui/src/main/resources/ui/src/pages/EntityImport/BulkEntityImportPage/BulkEntityImportPage.tsx:304-306]().

### BulkEditEntity Component
This component provides the interface for editing entities in a spreadsheet-like view. It uses `useGridEditController` to manage the state of the `react-data-grid` [openmetadata-ui/src/main/resources/ui/src/components/BulkEditEntity/BulkEditEntity.component.tsx]().

**Bulk Edit Implementation Details**
| Feature | Implementation |
| :--- | :--- |
| **Grid Engine** | `inovua-react-toolkit-load-mask` and `rdg` (React Data Grid) [openmetadata-ui/src/main/resources/ui/playwright/utils/importUtils.ts:41-51]() |
| **Validation** | Performed via `dryRun=true` API calls before final update [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkEditEntity.spec.ts:176-178]() |
| **Navigation** | Custom keyboard navigation handling (Arrow keys, Enter for editing) [openmetadata-ui/src/main/resources/ui/playwright/utils/importUtils.ts:66-77]() |

Sources: [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityExportModalProvider/EntityExportModalProvider.component.tsx:176-204](), [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkEditEntity.spec.ts:131-180]()

---

## Glossary Import/Export Flow

The Glossary system utilizes the bulk framework to manage terms and their hierarchies.

1.  **Export**: The user triggers an export from the Glossary page. The system generates a CSV containing terms, descriptions, owners, reviewers, and related terms [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/CSVImportWithQuotesAndCommas.spec.ts:128-135]().
2.  **Edit**: The CSV is loaded into the grid. Users can add rows using `add-row-btn` or modify existing cells [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/BulkImport.spec.ts:182-183]().
3.  **Import**: The modified data is sent to the backend. The system validates the `parent` and `relatedTerms` relationships [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/CSVImportWithQuotesAndCommas.spec.ts:87-92]().

**Glossary Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language"
        A["Glossary Term"]
        B["Reviewer"]
        C["Custom Property"]
    end

    subgraph "Code Entity Space"
        A --> D["GlossaryTerm (Entity)"]
        D --> E["GlossaryRepository.java"]
        B --> F["User (EntityReference)"]
        C --> G["TypeRepository.java"]
        G --> H["CustomProperty (Schema)"]
    end
```
Sources: [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/CSVImportWithQuotesAndCommas.spec.ts:87-92](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TypeRepository.java:153-162]()

---

## Backend Implementation

### Schema Field Extraction
The backend uses `SchemaFieldExtractor` to dynamically determine which fields are available for an entity based on its JSON schema [openmetadata-service/src/main/java/org/openmetadata/service/util/SchemaFieldExtractor.java:40-43]().

*   **`initializeEntityFieldsCache`**: Scans the `json/schema/entity/` directory on startup to cache field definitions for all supported entities [openmetadata-service/src/main/java/org/openmetadata/service/util/SchemaFieldExtractor.java:56-91]().
*   **`extractFields`**: Combines core schema fields with dynamically defined `customProperties` for a specific entity type [openmetadata-service/src/main/java/org/openmetadata/service/util/SchemaFieldExtractor.java:93-105]().

### Custom Property Management
`TypeRepository` handles the persistence and validation of custom properties that appear as columns in the bulk import/export CSV [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TypeRepository.java:70-79]().

*   **`addCustomProperty`**: Adds a new metadata field to an entity type. It validates that only `Category.Entity` types (not `Category.Field`) can be extended [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TypeRepository.java:153-166]().
*   **`TypeRegistry`**: Maintains an in-memory map of all types and their custom properties to ensure fast lookups during CSV processing [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TypeRepository.java:128-132]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/util/SchemaFieldExtractor.java:56-105](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TypeRepository.java:153-186]()

---

# Page: Data Contracts UI

# Data Contracts UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openmetadata-ui/src/main/resources/ui/playwright/constant/dataContracts.ts](openmetadata-ui/src/main/resources/ui/playwright/constant/dataContracts.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DataContracts.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DataContracts.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DataContractsSemanticRules.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DataContractsSemanticRules.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/add-data-contract.less](openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/add-data-contract.less)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailFormTab/ContractDetailFormTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailFormTab/ContractDetailFormTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/contract-detail.less](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/contract-detail.less)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractQualityFormTab/ContractQualityFormTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractQualityFormTab/ContractQualityFormTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaFormTab/ContractScehmaFormTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaFormTab/ContractScehmaFormTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaFormTab/ContractSchemaFormTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaFormTab/ContractSchemaFormTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaTable/ContractSchemaTable.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaTable/ContractSchemaTable.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaTable/ContractSchemaTable.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaTable/ContractSchemaTable.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurity/ContractSecurityCard.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurity/ContractSecurityCard.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurity/ContractSecurityCard.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurity/ContractSecurityCard.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurityFormTab/ContractSecurityFormTab.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurityFormTab/ContractSecurityFormTab.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurityFormTab/ContractSecurityFormTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurityFormTab/ContractSecurityFormTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSemanticFormTab/ContractSemanticFormTab.tsx](openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSemanticFormTab/ContractSemanticFormTab.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/common/QueryBuilderWidgetV1/QueryBuilderWidgetV1.tsx](openmetadata-ui/src/main/resources/ui/src/components/common/QueryBuilderWidgetV1/QueryBuilderWidgetV1.tsx)
- [openmetadata-ui/src/main/resources/ui/src/constants/DataContract.constants.ts](openmetadata-ui/src/main/resources/ui/src/constants/DataContract.constants.ts)
- [openmetadata-ui/src/main/resources/ui/src/rest/contractAPI.ts](openmetadata-ui/src/main/resources/ui/src/rest/contractAPI.ts)
- [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts](openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts)

</details>



Data Contracts in OpenMetadata provide a mechanism to define and enforce agreements on data assets, ensuring data quality, consistency, and adherence to policies. This page details the UI components and workflows involved in managing data contracts, including defining schema, semantic rules, and security policies.

## Overview of Data Contracts

Data Contracts allow users to specify expectations for data assets. These expectations cover various aspects:
*   **Schema**: Defines the structure and types of data, including columns, their data types, and constraints.
*   **Semantics**: Specifies business rules and conditions that data must satisfy, such as ownership, description, or tag presence.
*   **Security**: Outlines access policies, data classification, and row-level filtering for data consumers.
*   **SLA (Service Level Agreement)**: Sets expectations for data freshness, latency, and retention.
*   **Terms of Use**: Documents the usage guidelines and legal agreements associated with the data.

The UI provides a comprehensive interface for creating, editing, viewing, and managing these contracts, supporting both a guided UI-based approach and a YAML-based approach for advanced users.

Sources:
*   [openmetadata-ui/src/main/resources/ui/playwright/e2e/Pages/DataContracts.spec.ts:125-128]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:30-38]()
*   [openmetadata-ui/src/main/resources/ui/src/constants/DataContract.constants.ts:31-39]()

## Data Contract Detail View (`ContractDetailTab`)

The `ContractDetailTab` component [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:97-115]() is responsible for displaying the comprehensive details of an existing data contract. It aggregates information from various aspects of the contract, including its schema, semantic rules, security policies, SLA, and terms of use.

This tab provides:
*   **Contract Metadata**: Displays the contract name, description, and owner.
*   **Execution Status**: Shows the latest execution results of the contract, indicating whether it passed, failed, or was aborted. This includes a `ContractExecutionChart` [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:77]() for historical trends.
*   **Constraint Status**: Summarizes the status of schema, semantic, and quality validations. The `getConstraintStatus` utility [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:57-84]() processes `DataContractResult` to provide this summary.
*   **Schema Details**: Renders the `ContractSchemaTable` [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:79]() to show the columns defined in the contract.
*   **Semantic Rules**: Displays the `ContractSemantics` [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:80]() component, which lists the defined semantic rules.
*   **Security Policies**: Uses `ContractSecurityCard` [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:78]() to show data classification and consumer policies.
*   **SLA Details**: Presents `ContractSLA` [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:81]() for freshness, latency, and retention.
*   **Terms of Use**: Shows the `termsOfUse` content using `RichTextEditorPreviewerV1` [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:74]().
*   **Actions**: Provides buttons for editing, deleting, running validation, and exporting the contract (both OpenMetadata and ODCS YAML formats).

The `ContractDetailTab` also supports switching between UI and YAML modes for viewing the contract definition [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:120-123]().

```mermaid
graph TD
    A[ContractDetailTab] --> B{Contract Data <br> `DataContract` object};
    B --> C[Contract Metadata];
    B --> D[Contract Execution Status];
    B --> E[Constraint Status];
    B --> F[Schema Details];
    B --> G[Semantic Rules];
    B --> H[Security Policies];
    B --> I[SLA Details];
    B --> J[Terms of Use];
    B --> K[Actions: Edit, Delete, Run, Export];

    D --> D1[ContractExecutionChart];
    E --> E1[getConstraintStatus];
    F --> F1[ContractSchemaTable];
    G --> G1[ContractSemantics];
    H --> H1[ContractSecurityCard];
    I --> I1[ContractSLA];
    J --> J1[RichTextEditorPreviewerV1];
    K --> K1[validateContractById];
    K --> K2[exportContractToODCSYaml];
    K --> K3[downloadContractYamlFile];
    K --> K4[ContractImportModal];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
```

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:97-115]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:77]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:57-84]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:79]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:80]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:78]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:81]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:74]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractDetailTab/ContractDetail.tsx:120-123]()

## Add Data Contract Workflow (`AddDataContract`)

The `AddDataContract` component [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:66-71]() orchestrates the creation and editing of data contracts through a multi-step form. It allows users to define various aspects of a contract using dedicated form tabs.

The workflow supports two modes:
1.  **UI Mode**: A guided form-based approach where users fill in details across different tabs.
2.  **YAML Mode**: Allows advanced users to define the contract directly using YAML, providing flexibility and version control capabilities.

The component dynamically filters inherited fields from data products, ensuring that only editable fields are presented in the form [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:86-166]().

### Workflow Steps

The `AddDataContract` component uses an Ant Design `Tabs` component [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:14]() to navigate through different contract definition steps. The available tabs are determined by the entity type using `getDataContractTabByEntity` [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:219-240]().

The main tabs include:

*   **Contract Details (`ContractDetailFormTab`)**: Basic information like name, description, and owner.
*   **Terms of Service (`ContractTermsOfService`)**: Defines the terms and conditions for using the data asset.
*   **Schema (`ContractSchemaFormTab`)**: Specifies the expected schema of the data asset.
*   **Semantics (`ContractSemanticFormTab`)**: Defines semantic rules using a query builder.
*   **Security (`ContractSecurityFormTab`)**: Configures data classification and access policies.
*   **Quality (`ContractQualityFormTab`)**: Allows adding data quality tests.
*   **SLA (`ContractSLAFormTab`)**: Sets Service Level Agreements for the data.

```mermaid
graph TD
    A[AddDataContract Component] --> B{Select Mode: UI / YAML};

    subgraph UI Mode Workflow
        B -- UI Mode --> C[Tabs Component];
        C --> C1[ContractDetailFormTab];
        C --> C2[ContractTermsOfService];
        C --> C3[ContractSchemaFormTab];
        C --> C4[ContractSemanticFormTab];
        C --> C5[ContractSecurityFormTab];
        C --> C6[ContractQualityFormTab];
        C --> C7[ContractSLAFormTab];
    end

    subgraph YAML Mode Workflow
        B -- YAML Mode --> D[SchemaEditor];
        D -- YAML Input --> E[Parse YAML];
    end

    C1 -- Form Data --> F[Internal State `formData`];
    C2 -- Form Data --> F;
    C3 -- Form Data --> F;
    C4 -- Form Data --> F;
    C5 -- Form Data --> F;
    C6 -- Form Data --> F;
    C7 -- Form Data --> F;

    F --> G[Save Contract];
    G -- `createContract` / `updateContract` --> H[Backend API];
    H -- Success --> I[onSave Callback];
    H -- Error --> J[showErrorToast];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
```

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:66-71]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:86-166]()
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:14]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:219-240]()

### Contract Detail Form Tab (`ContractDetailFormTab`)

This tab handles the basic metadata of the data contract.
It captures the contract's name, display name, description, and owner.

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:48]()

### Contract Terms of Service (`ContractTermsOfService`)

This tab allows users to define the terms of use for the data asset. It uses a rich text editor for detailed descriptions.

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:54]()

### Contract Schema Form Tab (`ContractSchemaFormTab`)

The `ContractSchemaFormTab` component [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaFormTab/ContractScehmaFormTab.tsx:71-77]() enables users to define the expected schema of the data asset. It fetches the actual schema of the associated entity (e.g., Table, Topic, API Endpoint) and allows users to select which columns should be part of the contract.

Key functionalities:
*   **Schema Fetching**: Retrieves columns/fields based on the `entityType` (e.g., `getTableColumnsByFQN` [openmetadata-ui/src/main/resources/ui/src/rest/tableAPI.ts](), `getTopicByFqn` [openmetadata-ui/src/main/resources/ui/src/rest/topicsAPI.ts](), `getApiEndPointByFQN` [openmetadata-ui/src/main/resources/ui/src/rest/apiEndpointsAPI.ts]()).
*   **Column Selection**: Users can select individual columns or fields to include in the contract.
*   **Inherited Columns**: Handles cases where columns might have been removed or modified in the underlying entity schema, displaying them appropriately.
*   **Pagination**: Supports pagination for entities with a large number of columns.

```mermaid
graph TD
    A[ContractSchemaFormTab] --> B{Entity Type};
    B -- Table / DashboardDataModel --> C[getTableColumnsByFQN];
    B -- Topic --> D[getTopicByFqn];
    B -- APIEndpoint --> E[getApiEndPointByFQN];

    C --> F[Raw Columns Data];
    D --> F;
    E --> F;

    F --> G[pruneEmptyChildren];
    G --> H[allColumnsData State];
    H --> I[Column Selection Table];
    I -- Selected Columns --> J[onChange Callback];
    J --> K[DataContract Object `schema` field];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
```

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSchemaFormTab/ContractScehmaFormTab.tsx:71-77]()
*   [openmetadata-ui/src/main/resources/ui/src/rest/tableAPI.ts]()
*   [openmetadata-ui/src/main/resources/ui/src/rest/topicsAPI.ts]()
*   [openmetadata-ui/src/main/resources/ui/src/rest/apiEndpointsAPI.ts]()

### Contract Semantic Form Tab (`ContractSemanticFormTab`)

The `ContractSemanticFormTab` component [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSemanticFormTab/ContractSemanticFormTab.tsx:53-69]() allows users to define semantic rules for the data contract. These rules are expressed using a query builder interface, which translates user selections into JSON Logic expressions.

Key functionalities:
*   **Rule Definition**: Users can add multiple semantic rules, each with a name, description, and a query builder for defining the rule logic.
*   **Query Builder (`QueryBuilderWidgetV1`)**: Integrates `QueryBuilderWidgetV1` [openmetadata-ui/src/main/resources/ui/src/components/common/QueryBuilderWidgetV1/QueryBuilderWidgetV1.tsx]() to construct complex logical expressions.
*   **Field Selection**: The query builder uses `getSematicRuleFields` [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:430-432]() to provide relevant fields for semantic rules (e.g., Owners, Description, Tags, Tier).
*   **JSON Logic Conversion**: The rules are stored as JSON Logic strings, which are then validated by `semanticRuleValidator` [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:39-51]().
*   **Enable/Disable Rules**: Each rule can be individually enabled or disabled.

```mermaid
graph TD
    A[ContractSemanticFormTab] --> B[Form Component];
    B --> C[Form.List "semantics"];
    C --> D[ExpandableCard for each Semantic Rule];
    D --> D1[Rule Name Input];
    D --> D2[Rule Description Input];
    D --> D3[Rule Enabled Switch];
    D --> D4[QueryBuilderWidgetV1];
    D4 -- `getSematicRuleFields` --> D4a[Available Fields];
    D4 -- User Input --> D4b[JSON Logic Rule String];
    D4b --> D5[semanticRuleValidator];
    D5 -- Validated Rule --> F[onChange Callback];
    F --> G[DataContract Object `semantics` field];

    B --> H[Add Semantic Button];
    H -- Click --> I[handleAddSemantic];
    I --> C;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D4 fill:#ccf,stroke:#333,stroke-width:2px
```

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSemanticFormTab/ContractSemanticFormTab.tsx:53-69]()
*   [openmetadata-ui/src/main/resources/ui/src/components/common/QueryBuilderWidgetV1/QueryBuilderWidgetV1.tsx]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:430-432]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:39-51]()

### Contract Security Form Tab (`ContractSecurityFormTab`)

The `ContractSecurityFormTab` component [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurityFormTab/ContractSecurityFormTab.tsx:63-63]() allows users to define security policies for the data contract. This includes specifying data classification and consumer access policies with optional row-level filters.

Key functionalities:
*   **Data Classification**: An input field for specifying the data classification (e.g., PII, Confidential).
*   **Consumer Policies**: Users can add multiple policies, each defining:
    *   **Access Policy Name**: The name of the policy.
    *   **Identities**: A list of users or teams who are consumers.
    *   **Row Filters**: Optional row-level filters based on columns and their values. This feature is supported for `Table` and `DashboardDataModel` entity types [openmetadata-ui/src/main/resources/ui/src/constants/DataContract.constants.ts:52-55]().
*   **Column Options**: For row filters, the component dynamically fetches column names from the associated entity using `getColumnOptionsFromTableColumn` [openmetadata-ui/src/main/resources/ui/src/utils/TableUtils.ts]().

```mermaid
graph TD
    A[ContractSecurityFormTab] --> B[Form Component];
    B --> C[Data Classification Input];
    B --> D[Form.List "policies"];
    D --> E[ExpandableCard for each Policy];
    E --> E1[Access Policy Name Input];
    E --> E2[Identities Select (multi-select)];
    E --> E3[Form.List "rowFilters"];
    E3 --> E4[Row Filter Group];
    E4 --> E4a[Column Name Select];
    E4a -- `getColumnOptionsFromTableColumn` --> E4a1[Available Columns];
    E4 --> E4b[Values Select (multi-select)];
    E -- Policy Data --> F[onChange Callback];
    F --> G[DataContract Object `security` field];

    B --> H[Add Policy Button];
    H -- Click --> I[handleAddPolicy];
    I --> D;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
```

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/ContractSecurityFormTab/ContractSecurityFormTab.tsx:63-63]()
*   [openmetadata-ui/src/main/resources/ui/src/constants/DataContract.constants.ts:52-55]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/TableUtils.ts]()

### Contract Quality Form Tab (`ContractQualityFormTab`)

This tab allows users to define data quality tests that are part of the contract. It integrates with the existing data quality framework to add and manage test cases.

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:50]()

### Contract SLA Form Tab (`ContractSLAFormTab`)

This tab is used to define Service Level Agreements for the data contract, including metrics like refresh frequency, maximum latency, and data retention.

Sources:
*   [openmetadata-ui/src/main/resources/ui/src/components/DataContract/AddDataContract/AddDataContract.tsx:53]()

## Data Contract Management Utilities

Several utility functions support the Data Contracts UI:

*   `saveAndTriggerDataContractValidation`: Saves a contract and immediately triggers its validation. This function is used in Playwright tests to simulate user actions [openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts:25-58]().
*   `waitForDataContractExecution`: Polls the backend to check the execution status of a data contract until it reaches a terminal state (Success, Failed, Aborted, Queued) [openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts:87-130]().
*   `waitForContractExecutionWithFallback`: A robust version of `waitForDataContractExecution` that falls back to checking the Data Quality Bundle Suites page if the contract's `latestResult` is not updated in time [openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts:140-199]().
*   `getUpdatedContractDetails`: Prepares a `DataContract` object for API calls by omitting read-only fields and converting `termsOfUse` to the expected string format [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:104-140]().
*   `downloadContractYamlFile`: Downloads the contract definition as a YAML file in OpenMetadata format [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:142-154]().
*   `downloadContractAsODCSYaml`: Downloads the contract definition as a YAML file in ODCS (Open Data Contract Standard) format [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:156-170]().
*   `getDataContractTabByEntity`: Determines which tabs are available for a data contract based on the associated entity type [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:219-240]().

Sources:
*   [openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts:25-58]()
*   [openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts:87-130]()
*   [openmetadata-ui/src/main/resources/ui/playwright/utils/dataContracts.ts:140-199]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:104-140]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:142-154]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:156-170]()
*   [openmetadata-ui/src/main/resources/ui/src/utils/DataContract/DataContractUtils.ts:219-240]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-for-docker-build-and-push/action.yml](.github/actions/prepare-for-docker-build-and-push/action.yml)
- [.github/workflows/airflow-apis-tests.yml](.github/workflows/airflow-apis-tests.yml)
- [.github/workflows/docker-openmetadata-db.yml](.github/workflows/docker-openmetadata-db.yml)
- [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](.github/workflows/docker-openmetadata-ingestion-base-slim.yml)
- [.github/workflows/docker-openmetadata-ingestion-base.yml](.github/workflows/docker-openmetadata-ingestion-base.yml)
- [.github/workflows/docker-openmetadata-ingestion.yml](.github/workflows/docker-openmetadata-ingestion.yml)
- [.github/workflows/docker-openmetadata-postgres.yml](.github/workflows/docker-openmetadata-postgres.yml)
- [.github/workflows/docker-openmetadata-server.yml](.github/workflows/docker-openmetadata-server.yml)
- [.github/workflows/py-sonarcloud-nightly.yml](.github/workflows/py-sonarcloud-nightly.yml)
- [.github/workflows/python-packages-publish.yml](.github/workflows/python-packages-publish.yml)
- [.github/workflows/ui-checkstyle.yml](.github/workflows/ui-checkstyle.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [common/pom.xml](common/pom.xml)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/docker-compose-quickstart/Dockerfile](docker/docker-compose-quickstart/Dockerfile)
- [docker/openmetadata-start.sh](docker/openmetadata-start.sh)
- [ingestion/README.md](ingestion/README.md)
- [ingestion/sonar-project.properties](ingestion/sonar-project.properties)
- [openmetadata-clients/openmetadata-java-client/pom.xml](openmetadata-clients/openmetadata-java-client/pom.xml)
- [openmetadata-clients/pom.xml](openmetadata-clients/pom.xml)
- [openmetadata-dist/pom.xml](openmetadata-dist/pom.xml)
- [openmetadata-service/pom.xml](openmetadata-service/pom.xml)
- [openmetadata-shaded-deps/elasticsearch-dep/pom.xml](openmetadata-shaded-deps/elasticsearch-dep/pom.xml)
- [openmetadata-shaded-deps/opensearch-dep/pom.xml](openmetadata-shaded-deps/opensearch-dep/pom.xml)
- [openmetadata-shaded-deps/pom.xml](openmetadata-shaded-deps/pom.xml)
- [openmetadata-spec/pom.xml](openmetadata-spec/pom.xml)
- [openmetadata-ui/pom.xml](openmetadata-ui/pom.xml)
- [pom.xml](pom.xml)
- [scripts/check_prerequisites.sh](scripts/check_prerequisites.sh)
- [scripts/update_version.py](scripts/update_version.py)

</details>



This page provides an overview of the development workflow, build processes, and deployment strategies for OpenMetadata. The platform uses a multi-language build system coordinating Java backend services, a React frontend, and Python ingestion components, all orchestrated through Maven and GitHub Actions.

**Key Development Components:**
- **Build System:** Maven multi-module project with frontend plugin integration ([Maven Build and Packaging](#5.1)).
- **CI/CD Pipeline:** GitHub Actions workflows with security gates and parallel testing ([CI/CD Workflows](#5.2)).
- **Testing Strategy:** Unit, integration, and E2E tests across all layers ([Testing Strategy](#5.3)).
- **Deployment:** Docker-based deployment with support for MySQL and PostgreSQL backends.

For backend service runtime configuration, see [Configuration and Deployment](#2.6). For system architecture details, see [System Architecture](#1.1).

## Development Workflow Overview

OpenMetadata follows a Git-based development workflow with automated quality gates. The development process integrates multiple technologies and build systems.

**Development Environment Setup - Java Backend**

```mermaid
graph LR
    Prerequisites["Prerequisites:<br/>- Java 21<br/>- Maven 3.8+<br/>- Docker"] --> Clone["git clone<br/>OpenMetadata repo"]
    Clone --> MavenBuild["mvn clean package"]
    MavenBuild --> RunLocal["docker/run_local_docker.sh"]
    RunLocal --> DevServer["OpenMetadataApplication<br/>localhost:8585"]
```

**Development Environment Setup - Python Ingestion**

```mermaid
graph LR
    PythonSetup["Python 3.10+"] --> VirtualEnv["python3 -m venv env"]
    VirtualEnv --> InstallDeps["make install_all"]
    InstallDeps --> RunTests["make run_python_tests"]
```

Sources: [docker/docker-compose-quickstart/Dockerfile:13-20](), [docker/development/Dockerfile:13-19](), [Makefile:10-11](), [Makefile:13-16](), [Makefile:18-20]()

### Build System Architecture

OpenMetadata uses Maven to coordinate builds across all components:

| Component | Build Tool | Entry Point |
|-----------|-----------|-------------|
| Java Backend | Maven | [openmetadata-service/pom.xml:11-13]() |
| React Frontend | Yarn via Maven | [openmetadata-ui/pom.xml:1-20]() |
| Python Ingestion | setup.py + pip | `ingestion/setup.py` |
| Distribution | Maven Assembly | [openmetadata-dist/pom.xml:1-50]() |

The root POM ([pom.xml:31-44]()) defines modules including `openmetadata-service`, `openmetadata-ui`, `openmetadata-spec`, `openmetadata-sdk`, and `openmetadata-dist`. The build system supports:
- **Parallel Module Builds:** Multi-threaded compilation.
- **Profile-Based Builds:** Support for release and packaging profiles ([openmetadata-clients/openmetadata-java-client/pom.xml:117-120]()).
- **Cross-Language Integration:** Maven frontend plugin for Node.js/Yarn execution.

**Key Build Properties:**
- Java 21 target ([pom.xml:72-75](), [openmetadata-clients/openmetadata-java-client/pom.xml:15-17]()).
- Dropwizard 5.0.0 ([pom.xml:77]()).
- React 18 with Vite build system.
- Python 3.10+ compatibility ([.github/workflows/py-sonarcloud-nightly.yml:27]()).

For detailed Maven configuration and build profiles, see [Maven Build and Packaging](#5.1).

Sources: [pom.xml:31-44](), [pom.xml:72-77](), [openmetadata-clients/openmetadata-java-client/pom.xml:15-17](), [openmetadata-clients/openmetadata-java-client/pom.xml:117-120](), [openmetadata-service/pom.xml:11-13](), [openmetadata-ui/pom.xml:1-20](), [openmetadata-dist/pom.xml:1-50](), [.github/workflows/py-sonarcloud-nightly.yml:27]()

## CI/CD Pipeline Overview

GitHub Actions orchestrates the entire CI/CD pipeline with security gates, parallel testing, and quality checks.

### CI/CD Workflow Architecture

```mermaid
graph TB
    PR["Pull Request<br/>pull_request_target"] --> SecurityGate["Security Gate:<br/>1. Team Label Check<br/>2. safe to test Label"]
    
    SecurityGate --> ParallelChecks["Parallel Validation"]
    
    ParallelChecks --> CodeStyle["Code Style:<br/>java-checkstyle.yml<br/>py-checkstyle.yml<br/>ui-checkstyle.yml"]
    ParallelChecks --> UnitTests["Unit Tests:<br/>maven-build.yml<br/>py-tests.yml<br/>airflow-apis-tests.yml"]
    ParallelChecks --> E2E["E2E Tests:<br/>playwright-mysql-e2e.yml<br/>playwright-postgresql-e2e.yml"]
    
    CodeStyle --> Quality["Quality Gates:<br/>SonarCloud Analysis"]
    UnitTests --> Quality
    E2E --> Quality
    
    Quality --> MergeGate["Merge Gate:<br/>All Checks Pass"]
```

**Security Model:** The security gate ([.github/workflows/docker-openmetadata-server.yml:48-64]()) requires:
1. Wait for `Team Label` check completion ([.github/workflows/docker-openmetadata-server.yml:53]()).
2. Verify `safe to test` label applied by a maintainer ([.github/workflows/docker-openmetadata-server.yml:62]()).

### Workflow Execution Matrix

| Workflow File | Trigger | Matrix |
|---------------|---------|--------|
| `py-tests.yml` | PR + label | Python 3.10, 3.11, 3.12 ([.github/workflows/py-sonarcloud-nightly.yml:27]()) |
| `playwright-mysql-e2e.yml` | PR + label | 2 shards ([.github/workflows/docker-openmetadata-db.yml:49-50]()) |
| `playwright-postgresql-e2e.yml` | PR + label | 6 shards ([.github/workflows/docker-openmetadata-postgres.yml:106-107]()) |

**Sharding Strategy:** Playwright E2E tests use sharding for parallelization. For example, PostgreSQL uses 6 shards where Shard 1 runs specific `DataAssetRules` and `Basic` tests, while Shards 2-6 distribute common chromium tests ([.github/workflows/docker-openmetadata-postgres.yml:152-170]()).

For detailed workflow configuration and test orchestration, see [CI/CD Workflows](#5.2).

Sources: [.github/workflows/docker-openmetadata-server.yml:48-64](), [.github/workflows/docker-openmetadata-postgres.yml:106-107](), [.github/workflows/docker-openmetadata-postgres.yml:152-170](), [.github/workflows/docker-openmetadata-db.yml:49-50](), [.github/workflows/py-sonarcloud-nightly.yml:27]()

## Testing Strategy Overview

OpenMetadata implements a multi-layered testing strategy including unit, integration, and comprehensive E2E testing.

### Testing Architecture by Layer

```mermaid
graph TB
    subgraph "Backend Testing - Java"
        JUnitTests["JUnit Jupiter 5.11.4<br/>Unit Tests"]
        Testcontainers["Testcontainers<br/>Integration Tests"]
    end
    
    subgraph "Ingestion Testing - Python"
        PyTestUnit["nox -s unit-tests<br/>Source/Sink tests"]
        PyTestIntegration["nox -s integration-tests<br/>Database connectors"]
        CLITests["CLI E2E Framework<br/>CliDBBase template"]
    end
    
    subgraph "Frontend Testing"
        PlaywrightE2E["Playwright 1.57.0<br/>E2E Tests"]
    end
    
    JUnitTests --> Sonar["SonarCloud<br/>Analysis"]
    PyTestUnit --> Sonar
    PlaywrightE2E --> Reports["Playwright HTML Reports"]
```

**Test Execution Details:**
- **Java Tests:** JUnit Jupiter 5.11.4 is the standard ([pom.xml:112-113]()).
- **Python Tests:** Uses `nox` for isolated test environments for unit and integration tests ([.github/workflows/py-sonarcloud-nightly.yml:111-193]()).
- **Frontend Tests:** Playwright 1.57.0 handles E2E scenarios ([.github/workflows/docker-openmetadata-postgres.yml:147]()).
- **Database Coverage:** Parallel testing for MySQL ([.github/workflows/docker-openmetadata-db.yml:98]()) and PostgreSQL ([.github/workflows/docker-openmetadata-postgres.yml:135]()).

For detailed test configuration, see [Testing Strategy](#5.3) and [CLI End-to-End Testing Framework](#5.4).

Sources: [pom.xml:112-113](), [.github/workflows/py-sonarcloud-nightly.yml:111-193](), [.github/workflows/docker-openmetadata-postgres.yml:147](), [.github/workflows/docker-openmetadata-db.yml:98](), [.github/workflows/docker-openmetadata-postgres.yml:135]()

## Local Development and Deployment

### Running OpenMetadata Locally

OpenMetadata provides `docker/run_local_docker.sh` for simplified local development. It utilizes Docker Compose to spin up dependencies.

**Docker Compose Configurations:**
- **MySQL Quickstart:** Uses `openmetadata_mysql` and `openmetadata_elasticsearch` ([docker/docker-compose-quickstart/docker-compose.yml:19-58]()).
- **PostgreSQL Quickstart:** Uses `openmetadata_postgresql` and `openmetadata_elasticsearch` ([docker/docker-compose-quickstart/docker-compose-postgres.yml:19-60]()).
- **Development Environment:** Includes an `execute-migrate-all` service that runs `openmetadata-ops.sh migrate` to prepare the database ([docker/development/docker-compose.yml:67-75]()).

### Configuration Files

The main configuration file is [conf/openmetadata.yaml](), which supports environment variable substitution:

```yaml
server:
  enableVirtualThreads: ${SERVER_ENABLE_VIRTUAL_THREAD:-true}
  applicationConnectors:
    - type: http
      port: ${SERVER_PORT:-8585}
```

**Key Configuration Sections:**
- **Server:** Virtual threads (Java 21+), connectors, and thread pools ([conf/openmetadata.yaml:24-83]()).
- **Quality of Service (QoS):** Request admission limits ([conf/openmetadata.yaml:157-163]()).
- **Logging:** Logback configuration with support for JSON and text formats ([conf/openmetadata.yaml:168-186]()).

Sources: [docker/docker-compose-quickstart/docker-compose.yml:19-75](), [docker/development/docker-compose.yml:67-75](), [conf/openmetadata.yaml:24-163]()

## Deployment Strategies

OpenMetadata supports various deployment strategies:
- **Bare Metal/VM:** Using the distribution tarball generated by `openmetadata-dist`.
- **Docker:** Official images for `server`, `db`, and `ingestion`.
- **Kubernetes:** Managed via the OpenMetadata Kubernetes Operator.

For detailed information on the Kubernetes controller and custom resources, see [Kubernetes Operator](#5.5). For programmatic interaction via Java, see [Java SDK](#5.6).

Sources: [pom.xml:31-44](), [docker/docker-compose-quickstart/docker-compose.yml:21-62]()

---

# Page: Maven Build and Packaging

# Maven Build and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/pom.xml](common/pom.xml)
- [docker/development/distributed-test/local/server1.yaml](docker/development/distributed-test/local/server1.yaml)
- [docker/development/distributed-test/local/server2.yaml](docker/development/distributed-test/local/server2.yaml)
- [docker/development/distributed-test/local/server3.yaml](docker/development/distributed-test/local/server3.yaml)
- [openmetadata-clients/openmetadata-java-client/pom.xml](openmetadata-clients/openmetadata-java-client/pom.xml)
- [openmetadata-clients/pom.xml](openmetadata-clients/pom.xml)
- [openmetadata-dist/pom.xml](openmetadata-dist/pom.xml)
- [openmetadata-integration-tests/pom.xml](openmetadata-integration-tests/pom.xml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AppsResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AppsResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ClassificationResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ClassificationResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DomainResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DomainResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionBatchProcessingIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionBatchProcessingIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryOntologyExportIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryOntologyExportIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IndexTemplateIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IndexTemplateIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageBrokenReferenceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageBrokenReferenceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexFieldLimitIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexFieldLimitIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexRetryQueueIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexRetryQueueIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/repositories/RecognizerFeedbackRepositoryTest.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/repositories/RecognizerFeedbackRepositoryTest.java)
- [openmetadata-integration-tests/src/test/resources/openmetadata-secure-test.yaml](openmetadata-integration-tests/src/test/resources/openmetadata-secure-test.yaml)
- [openmetadata-sdk/pom.xml](openmetadata-sdk/pom.xml)
- [openmetadata-service/pom.xml](openmetadata-service/pom.xml)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/EntityStatsTracker.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/EntityStatsTracker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/StageStatsTracker.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/StageStatsTracker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheBundle.java](openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheBundle.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRelationshipRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRelationshipRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RecognizerFeedbackRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RecognizerFeedbackRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logging/AbstractSwitchableLayoutFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/logging/AbstractSwitchableLayoutFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/EntityManagementClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/EntityManagementClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryQueue.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryQueue.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultRecreateHandlerTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultRecreateHandlerTest.java)
- [openmetadata-shaded-deps/elasticsearch-dep/pom.xml](openmetadata-shaded-deps/elasticsearch-dep/pom.xml)
- [openmetadata-shaded-deps/opensearch-dep/pom.xml](openmetadata-shaded-deps/opensearch-dep/pom.xml)
- [openmetadata-shaded-deps/pom.xml](openmetadata-shaded-deps/pom.xml)
- [openmetadata-spec/pom.xml](openmetadata-spec/pom.xml)
- [openmetadata-ui/pom.xml](openmetadata-ui/pom.xml)
- [pom.xml](pom.xml)

</details>



This document covers the multi-module Maven build system used for the Java components of OpenMetadata. It details the project structure, dependency management, code generation workflows, build profiles, and the integration of frontend assets into the final distribution.

## Overview

OpenMetadata uses Apache Maven as its primary build system for Java components. The project follows a multi-module structure with a parent POM that manages common configurations, dependencies, and build plugins across all modules. The build system handles code generation from JSON schemas, dependency shading for search engines, frontend asset compilation, and distribution packaging.

**Module Structure:**

```mermaid
graph TB
    subgraph "Root Project"
        parent["platform<br/>(Parent POM)"]
    end
    
    subgraph "Core Modules"
        spec["openmetadata-spec<br/>(Schema Generation)"]
        common["common<br/>(Shared Utilities)"]
        service["openmetadata-service<br/>(Main Backend)"]
        mcp["openmetadata-mcp<br/>(Model Context Protocol)"]
        sdk["openmetadata-sdk<br/>(Java SDK)"]
    end
    
    subgraph "UI Module"
        ui["openmetadata-ui<br/>(React Frontend)"]
        ui_core_components["openmetadata-ui-core-components"]
    end
    
    subgraph "Client Libraries"
        clients["openmetadata-clients<br/>(Parent)"]
        javaclient["openmetadata-java-client<br/>(Generated Client)"]
    end
    
    subgraph "Shaded Dependencies"
        shaded["openmetadata-shaded-deps<br/>(Parent)"]
        elasticsearch["elasticsearch-deps<br/>(Shaded ES)"]
        opensearch["opensearch-deps<br/>(Shaded OS)"]
    end
    
    subgraph "Integration Tests"
        integration_tests["openmetadata-integration-tests<br/>(Integration Tests)"]
    end

    subgraph "Kubernetes Operator"
        k8s_operator["openmetadata-k8s-operator<br/>(Kubernetes Operator)"]
    end
    
    subgraph "Distribution"
        dist["openmetadata-dist<br/>(Binary Package)"]
    end
    
    parent --> spec
    parent --> common
    parent --> service
    parent --> mcp
    parent --> sdk
    parent --> ui
    parent --> ui_core_components
    parent --> clients
    parent --> shaded
    parent --> integration_tests
    parent --> k8s_operator
    parent --> dist
    
    clients --> javaclient
    shaded --> elasticsearch
    shaded --> opensearch
    
    service --> spec
    service --> common
    service --> elasticsearch
    service --> opensearch
    javaclient --> spec
    sdk --> spec
    integration_tests --> service
    integration_tests --> sdk
    integration_tests --> mcp
    integration_tests --> k8s_operator
    dist --> service
    dist --> ui
```

**Sources:** [pom.xml:31-44](), [openmetadata-clients/pom.xml:5-9](), [openmetadata-service/pom.xml:5-9]()

## Multi-Module Structure

The build system is organized as a multi-module Maven project with a parent POM at the root that defines common properties, dependency management, and plugin configurations.

**Parent POM Configuration:**

| Property | Value | Purpose |
|----------|-------|---------|
| `groupId` | `org.open-metadata` | Maven group identifier [pom.xml:20-20]() |
| `artifactId` | `platform` | Root project artifact [pom.xml:21-21]() |
| `version` | `1.12.0-SNAPSHOT` | Current development version [pom.xml:29-29]() |
| `packaging` | `pom` | Multi-module parent packaging [pom.xml:45-45]() |

**Key Properties and Framework Versions:**

```mermaid
graph LR
    subgraph "Java Platform"
        java["Java 21<br/>Source & Target"]
    end
    
    subgraph "Framework Versions"
        dropwizard["Dropwizard 5.0.0<br/>(Web Framework)"]
        jackson["Jackson 2.18.7<br/>(JSON Processing)"]
        jersey["Jersey 3.1.11<br/>(REST Framework)"]
    end
    
    subgraph "Database Support"
        mysql["MySQL 9.3.0<br/>(Primary DB)"]
        postgres["PostgreSQL 42.7.11<br/>(Alternative DB)"]
    end
    
    subgraph "Search Engines"
        elasticsearch["Elasticsearch 7.17.25"]
        opensearch["OpenSearch 2.6.0"]
    end
    
    java -.-> dropwizard
    dropwizard -.-> jackson
    dropwizard -.-> jersey
```

**Sources:** [pom.xml:71-118](), [openmetadata-clients/openmetadata-java-client/pom.xml:14-17]()

## Build Profiles

The build system defines several profiles to handle different build scenarios, particularly for testing and releases.

**Profile Structure:**

```mermaid
graph TB
    subgraph "Testing Profiles"
        mysql_tests["mysql-tests<br/>(Default)"]
        postgres_tests["postgres-tests<br/>(PostgreSQL Integration)"]
    end
    
    subgraph "Quality & Release"
        sca["static-code-analysis<br/>(SonarCloud + JaCoCo)"]
        release["release<br/>(GPG Signing + Javadoc)"]
    end
    
    mysql_tests --> sca
    postgres_tests --> sca
    sca --> release
```

**Key Profile Configurations:**

*   **`release`**: Triggered during official releases. It executes `maven-source-plugin` and `maven-javadoc-plugin` to attach sources and documentation, and `maven-gpg-plugin` for artifact signing [openmetadata-clients/openmetadata-java-client/pom.xml:118-171](), [openmetadata-ui/pom.xml:24-79]().
*   **`static-code-analysis`**: Configures `sonar-maven-plugin` and `jacoco-maven-plugin` to report coverage to SonarCloud [pom.xml:127-136]().
*   **`postgres-tests`**: This profile is used to run integration tests against a PostgreSQL database. It is activated by setting the `database` property to `postgres` [openmetadata-integration-tests/pom.xml:201-206](). This profile ensures that the `TestSuiteBootstrap` class, which manages test infrastructure, starts a `PostgreSQLContainer` instead of `MySQLContainer` [openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java:76-77]().

**Sources:** [pom.xml:127-136](), [openmetadata-ui/pom.xml:23-80](), [openmetadata-clients/openmetadata-java-client/pom.xml:117-172](), [openmetadata-integration-tests/pom.xml:201-206](), [openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java:76-77]()

## Test Configuration

OpenMetadata uses both Maven Surefire and Failsafe plugins for unit and integration testing, respectively.

**Surefire Plugin (Unit Tests):**
The `maven-surefire-plugin` is configured in the parent `pom.xml` [pom.xml:400-400]() and in individual modules like `openmetadata-sdk` [openmetadata-sdk/pom.xml:185-185]().
*   It includes all classes ending with `Test.java` [openmetadata-sdk/pom.xml:189-191]().
*   Supports parallel test execution by methods [openmetadata-sdk/pom.xml:193-193]().

**Failsafe Plugin (Integration Tests):**
The `maven-failsafe-plugin` is configured in the `openmetadata-integration-tests` module [openmetadata-integration-tests/pom.xml:210-210]().
*   It includes classes ending with `IT.java` [openmetadata-integration-tests/pom.xml:214-216]().
*   Excludes specific integration tests based on system properties, for example, `ExcludeK8sITs` [openmetadata-integration-tests/pom.xml:217-220]().
*   The `TestSuiteBootstrap` class is a JUnit 5 `LauncherSessionListener` that sets up shared test infrastructure (database, Elasticsearch, OpenMetadata application) once per test session, enabling parallel execution of integration tests [openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java:93-97]().

**Sources:** [pom.xml:400-400](), [openmetadata-sdk/pom.xml:185-193](), [openmetadata-integration-tests/pom.xml:210-220](), [openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java:93-97]()

## Frontend Integration

The `openmetadata-ui` module integrates the React frontend build process into the Maven lifecycle using the `frontend-maven-plugin`. This ensures the UI is compiled and packaged as static assets within the Java application.

**Frontend Build Workflow:**

```mermaid
graph LR
    subgraph "Node.js Lifecycle"
        install["install-node-and-yarn<br/>Node v22.17.0"]
        yarn_install["yarn install<br/>--frozen-lockfile"]
        yarn_test["yarn run test"]
        yarn_build["yarn run build"]
    end
    
    subgraph "Maven Lifecycle"
        prep["prepare-package"]
        copy["maven-resources-plugin"]
    end
    
    install --> yarn_install
    yarn_install --> yarn_test
    yarn_test --> yarn_build
    yarn_build --> copy
    
    prep -.-> install
```

**Implementation Details:**
*   **Working Directory**: `src/main/resources/ui/` [openmetadata-ui/pom.xml:102-102]().
*   **Execution**: The plugin runs `yarn install`, `yarn run test`, and `yarn run build` during the `prepare-package` phase [openmetadata-ui/pom.xml:117-158]().
*   **Packaging**: Static assets from `src/main/resources/ui/dist` are copied to the `assets` target path in the final JAR [openmetadata-ui/pom.xml:84-87](), [openmetadata-ui/pom.xml:180-186]().

**Sources:** [openmetadata-ui/pom.xml:82-159](), [openmetadata-ui/pom.xml:171-195]()

## Dependency Shading and Search Engines

OpenMetadata supports both Elasticsearch and OpenSearch. To avoid classpath conflicts between these two similar but incompatible clients, the project uses the `openmetadata-shaded-deps` module.

**Shading Strategy:**
*   The project maintains separate modules for `elasticsearch-deps` [openmetadata-shaded-deps/elasticsearch-dep/pom.xml:11-11]() and `opensearch-deps` [openmetadata-shaded-deps/opensearch-dep/pom.xml:11-11]().
*   The `openmetadata-service` module includes both as dependencies to provide a unified search interface while keeping the underlying engine implementations isolated [openmetadata-service/pom.xml:144-153]().
*   The `maven-shade-plugin` is used in `elasticsearch-deps` and `opensearch-deps` to relocate conflicting packages. For example, `org.elasticsearch` is shaded to `es.org.elasticsearch` [openmetadata-shaded-deps/elasticsearch-dep/pom.xml:130-131]() and `org.opensearch` to `os.org.opensearch` [openmetadata-shaded-deps/opensearch-dep/pom.xml:121-122](). This ensures that the `ElasticSearchEntityManager` [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java:78-80]() and `OpenSearchEntityManager` [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java:78-80]() can coexist without issues.

**Sources:** [pom.xml:35-36](), [openmetadata-service/pom.xml:144-153](), [openmetadata-shaded-deps/elasticsearch-dep/pom.xml:11-11](), [openmetadata-shaded-deps/opensearch-dep/pom.xml:11-11](), [openmetadata-shaded-deps/elasticsearch-dep/pom.xml:130-131](), [openmetadata-shaded-deps/opensearch-dep/pom.xml:121-122](), [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java:78-80](), [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java:78-80]()

## Deployment and Artifacts

The final stage of the build process involves packaging the service for various deployment environments.

**Distribution Assembly:**
*   **`openmetadata-dist`**: This module assembles the executable JARs, configuration files, and scripts into a final package [pom.xml:42-42]().
*   **Configuration**: The `openmetadata.yaml` file provides the default configuration for the Dropwizard-based `OpenMetadataApplication` [docker/development/distributed-test/local/server1.yaml:24-94]().
*   **Docker**: Build artifacts are used to create Docker images for the server and database migrations, as seen in the development compose files [docker/development/distributed-test/local/server1.yaml:24-94](), [docker/development/distributed-test/local/server2.yaml:24-94](), [docker/development/distributed-test/local/server3.yaml:24-94]().

**Sources:** [pom.xml:42-42](), [docker/development/distributed-test/local/server1.yaml:24-94](), [docker/development/distributed-test/local/server2.yaml:24-94](), [docker/development/distributed-test/local/server3.yaml:24-94]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-for-docker-build-and-push/action.yml](.github/actions/prepare-for-docker-build-and-push/action.yml)
- [.github/workflows/airflow-apis-tests.yml](.github/workflows/airflow-apis-tests.yml)
- [.github/workflows/docker-openmetadata-db.yml](.github/workflows/docker-openmetadata-db.yml)
- [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](.github/workflows/docker-openmetadata-ingestion-base-slim.yml)
- [.github/workflows/docker-openmetadata-ingestion-base.yml](.github/workflows/docker-openmetadata-ingestion-base.yml)
- [.github/workflows/docker-openmetadata-ingestion.yml](.github/workflows/docker-openmetadata-ingestion.yml)
- [.github/workflows/docker-openmetadata-postgres.yml](.github/workflows/docker-openmetadata-postgres.yml)
- [.github/workflows/docker-openmetadata-server.yml](.github/workflows/docker-openmetadata-server.yml)
- [.github/workflows/java-checkstyle.yml](.github/workflows/java-checkstyle.yml)
- [.github/workflows/maven-build-collate.yml](.github/workflows/maven-build-collate.yml)
- [.github/workflows/maven-sonar-build.yml](.github/workflows/maven-sonar-build.yml)
- [.github/workflows/mysql-nightly-e2e.yml](.github/workflows/mysql-nightly-e2e.yml)
- [.github/workflows/playwright-docs-check.yml](.github/workflows/playwright-docs-check.yml)
- [.github/workflows/playwright-integration-tests-mysql.yml](.github/workflows/playwright-integration-tests-mysql.yml)
- [.github/workflows/playwright-integration-tests-postgres.yml](.github/workflows/playwright-integration-tests-postgres.yml)
- [.github/workflows/playwright-mysql-e2e-skip.yml](.github/workflows/playwright-mysql-e2e-skip.yml)
- [.github/workflows/playwright-mysql-e2e.yml](.github/workflows/playwright-mysql-e2e.yml)
- [.github/workflows/playwright-postgresql-e2e-skip.yml](.github/workflows/playwright-postgresql-e2e-skip.yml)
- [.github/workflows/playwright-postgresql-e2e.yml](.github/workflows/playwright-postgresql-e2e.yml)
- [.github/workflows/postgresql-nightly-e2e.yml](.github/workflows/postgresql-nightly-e2e.yml)
- [.github/workflows/publish-maven-package.yml](.github/workflows/publish-maven-package.yml)
- [.github/workflows/py-checkstyle.yml](.github/workflows/py-checkstyle.yml)
- [.github/workflows/py-cli-e2e-tests.yml](.github/workflows/py-cli-e2e-tests.yml)
- [.github/workflows/py-sonarcloud-nightly.yml](.github/workflows/py-sonarcloud-nightly.yml)
- [.github/workflows/py-tests-postgres.yml](.github/workflows/py-tests-postgres.yml)
- [.github/workflows/py-tests.yml](.github/workflows/py-tests.yml)
- [.github/workflows/python-packages-publish.yml](.github/workflows/python-packages-publish.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/trivy-scan-ingestion-base-slim-image.yml](.github/workflows/trivy-scan-ingestion-base-slim-image.yml)
- [.github/workflows/trivy-scan-ingestion-image.yml](.github/workflows/trivy-scan-ingestion-image.yml)
- [.github/workflows/trivy-scan-openmetadata-server.yml](.github/workflows/trivy-scan-openmetadata-server.yml)
- [.github/workflows/ui-checkstyle.yml](.github/workflows/ui-checkstyle.yml)
- [.github/workflows/yarn-coverage.yml](.github/workflows/yarn-coverage.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/docker-compose-quickstart/Dockerfile](docker/docker-compose-quickstart/Dockerfile)
- [docker/openmetadata-start.sh](docker/openmetadata-start.sh)
- [ingestion/README.md](ingestion/README.md)
- [ingestion/sonar-project.properties](ingestion/sonar-project.properties)
- [openmetadata-ui/src/main/resources/ui/playwright/slack-cli.config.json](openmetadata-ui/src/main/resources/ui/playwright/slack-cli.config.json)
- [scripts/check_prerequisites.sh](scripts/check_prerequisites.sh)
- [scripts/snyk_summary.py](scripts/snyk_summary.py)
- [scripts/update_version.py](scripts/update_version.py)

</details>



This page documents the continuous integration and continuous deployment (CI/CD) workflows used in the OpenMetadata repository. These workflows automate the process of testing, building, and deploying code changes, ensuring quality and reliability across the Java backend, Python ingestion framework, and React frontend.

## Overview

OpenMetadata implements CI/CD through GitHub Actions workflows defined in `.github/workflows/`. The system runs continuous integration across multiple technology stacks and database backends (MySQL and PostgreSQL).

### Workflow Architecture

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        subgraph "Python Stack"
            pyTests["py-tests.yml"]
            pyE2E["py-cli-e2e-tests.yml"]
            pyStyle["py-checkstyle.yml"]
            pySonarNightly["py-sonarcloud-nightly.yml"]
            pythonPackagesPublish["python-packages-publish.yml"]
            airflowAPIs["airflow-apis-tests.yml"]
        end

        subgraph "Java Stack"
            mavenBuild["maven-build-collate.yml"]
            javaStyle["java-checkstyle.yml"]
            mavenSonarBuild["maven-sonar-build.yml"]
            publishMavenPackage["publish-maven-package.yml"]
        end

        subgraph "Frontend & E2E"
            pwPostgres["playwright-postgresql-e2e.yml"]
            pwMySQL["playwright-mysql-e2e.yml"]
            pwNightlyMySQL["mysql-nightly-e2e.yml"]
            pwNightlyPostgres["postgresql-nightly-e2e.yml"]
            uiCheckstyle["ui-checkstyle.yml"]
            yarnCoverage["yarn-coverage.yml"]
            pwDocsCheck["playwright-docs-check.yml"]
        end

        subgraph "Docker Builds"
            dockerOMServer["docker-openmetadata-server.yml"]
            dockerOMIngestion["docker-openmetadata-ingestion.yml"]
            dockerOMIngestionBase["docker-openmetadata-ingestion-base.yml"]
            dockerOMIngestionBaseSlim["docker-openmetadata-ingestion-base-slim.yml"]
            dockerOMDB["docker-openmetadata-db.yml"]
            dockerOMPostgres["docker-openmetadata-postgres.yml"]
        end

        subgraph "Security Scans"
            securityScan["security-scan.yml"]
            trivyIngestion["trivy-scan-ingestion-image.yml"]
            trivyIngestionSlim["trivy-scan-ingestion-base-slim-image.yml"]
            trivyServer["trivy-scan-openmetadata-server.yml"]
        end
    end

    subgraph "Testing Infrastructure"
        cliE2E["CLI E2E Framework"]
        testSuites["CliDBBase.TestSuite"]
        playwrightConfig["playwright.config.ts"]
        setupOMTestEnv[".github/actions/setup-openmetadata-test-environment"]

        cliE2E --> testSuites
        pwPostgres --> playwrightConfig
        pwMySQL --> playwrightConfig
        pwNightlyMySQL --> playwrightConfig
        pwNightlyPostgres --> playwrightConfig
        pyE2E --> setupOMTestEnv
        pyTests --> setupOMTestEnv
        pwPostgres --> setupOMTestEnv
        pwMySQL --> setupOMTestEnv
        pwNightlyMySQL --> setupOMTestEnv
        pwNightlyPostgres --> setupOMTestEnv
    end

    pyE2E --> cliE2E
    securityScan --> Makefile[Makefile]
    trivyIngestion --> dockerOMIngestion
    trivyIngestionSlim --> dockerOMIngestionBaseSlim
    trivyServer --> dockerOMServer
```

Sources: [.github/workflows/py-tests.yml](), [.github/workflows/py-cli-e2e-tests.yml](), [.github/workflows/maven-build-collate.yml](), [.github/workflows/playwright-postgresql-e2e.yml](), [.github/workflows/playwright-mysql-e2e.yml](), [.github/workflows/mysql-nightly-e2e.yml](), [.github/workflows/postgresql-nightly-e2e.yml](), [.github/workflows/py-checkstyle.yml](), [.github/workflows/java-checkstyle.yml](), [.github/workflows/maven-sonar-build.yml](), [.github/workflows/py-sonarcloud-nightly.yml](), [.github/workflows/python-packages-publish.yml](), [.github/workflows/publish-maven-package.yml](), [.github/workflows/airflow-apis-tests.yml](), [.github/workflows/ui-checkstyle.yml](), [.github/workflows/yarn-coverage.yml](), [.github/workflows/playwright-docs-check.yml](), [.github/workflows/docker-openmetadata-server.yml](), [.github/workflows/docker-openmetadata-ingestion.yml](), [.github/workflows/docker-openmetadata-ingestion-base.yml](), [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](), [.github/workflows/docker-openmetadata-db.yml](), [.github/workflows/docker-openmetadata-postgres.yml](), [.github/workflows/security-scan.yml](), [.github/workflows/trivy-scan-ingestion-image.yml](), [.github/workflows/trivy-scan-ingestion-base-slim-image.yml](), [.github/workflows/trivy-scan-openmetadata-server.yml](), [Makefile](), [.github/actions/setup-openmetadata-test-environment/action.yml]()

## Testing Workflows

### Python Unit and Integration Tests

The `py-tests.yml` workflow executes tests across a matrix of Python versions (3.10, 3.11, 3.12) [[.github/workflows/py-tests.yml:69]](). It utilizes `nox` to manage test environments and execution.

- **Static Checks**: Runs `nox -s static-checks` for linting and type checking, specifically on Python 3.10 to avoid redundant work [[.github/workflows/py-tests.yml:101-111]]().
- **Unit Tests**: Executes `nox -s unit-tests` [[.github/workflows/py-tests.yml:113-118]]().
- **Integration Tests**: Sharded into two groups to optimize runtime. Shard 1 covers core connectors like `ometa`, `postgres`, `mysql`, `profiler`, and `data_quality`, while Shard 2 covers the remaining integrations by ignoring those in Shard 1 [[.github/workflows/py-tests.yml:138-152]](). These tests run with a timeout of 180 minutes [[.github/workflows/py-tests.yml:132]]().

Sources: [.github/workflows/py-tests.yml]()

### Playwright E2E Tests

End-to-end tests use Playwright to validate the UI against live backend instances. These are executed against both MySQL and PostgreSQL.

#### Sharding Strategy
To manage the large volume of E2E tests, OpenMetadata employs a sophisticated sharding strategy in `playwright-postgresql-e2e.yml` and `playwright-mysql-e2e.yml`:
- **Shard 1**: Dedicated to `DataAssetRules` (Enabled/Disabled) and `Basic` projects, as well as `SearchRBAC` in the PostgreSQL workflow [[.github/workflows/playwright-postgresql-e2e.yml:152-161]]().
- **Shards 2-6 (PostgreSQL)**: Distributed chromium tests, excluding `@dataAssetRules` tagged tests, using a 5-way sharding approach (`--shard=${CHROMIUM_SHARD}/5`) [[.github/workflows/playwright-postgresql-e2e.yml:163-169]]().
- **Shards 1-2 (MySQL)**: For MySQL, the sharding is simpler, with 2 shards. If changes are in `ingestion/`, it runs tests tagged `@ingestion`; otherwise, it runs all tests sharded [[.github/workflows/playwright-mysql-e2e.yml:113-117]]().

#### Playwright Configuration
The Playwright tests are run within the `openmetadata-ui/src/main/resources/ui/` directory [[.github/workflows/playwright-postgresql-e2e.yml:151]](). Environment variables are extensively used to pass sensitive credentials for various data sources (e.g., Snowflake, BigQuery, Redshift, Metabase, Superset, Kafka, Glue, MySQL, PostgreSQL, Airflow, MLflow, S3) to the Playwright tests [[.github/workflows/playwright-postgresql-e2e.yml:175-209]]().

Sources: [.github/workflows/playwright-postgresql-e2e.yml](), [.github/workflows/playwright-mysql-e2e.yml]()

### Nightly E2E Runs
Nightly workflows like `mysql-nightly-e2e.yml` and `postgresql-nightly-e2e.yml` run comprehensive test suites that are too heavy for standard PR checks.
- **Branch Support**: These workflows can be manually triggered on specific branches using the `workflow_dispatch` event with a `branch` input [[.github/workflows/mysql-nightly-e2e.yml:17-23]]().
- **Sharding**: Similar sharding strategies are applied, with Shard 1 handling `DataAssetRules` and subsequent shards handling chromium tests [[.github/workflows/mysql-nightly-e2e.yml:82-99]](), [[.github/workflows/postgresql-nightly-e2e.yml:82-99]]().
- **Test Environment Setup**: The `.github/actions/setup-openmetadata-test-environment` action is used to set up the Python environment, install dependencies, and start the OpenMetadata server with the specified database (MySQL or PostgreSQL) [[.github/workflows/mysql-nightly-e2e.yml:68-72]](), [[.github/workflows/postgresql-nightly-e2e.yml:68-72]]().

Sources: [.github/workflows/mysql-nightly-e2e.yml](), [.github/workflows/postgresql-nightly-e2e.yml](), [.github/actions/setup-openmetadata-test-environment/action.yml]()

## CLI End-to-End Testing Framework

The Python-based CLI E2E framework tests the ingestion connectors by simulating real-world usage. This is orchestrated by the `py-cli-e2e-tests.yml` workflow, which runs on a schedule (daily at midnight UTC) or can be manually dispatched [[.github/workflows/py-cli-e2e-tests.yml:14-26]](). It uses a matrix strategy to run tests for various connectors (e.g., `bigquery`, `snowflake`, `metabase`, `redshift`) [[.github/workflows/py-cli-e2e-tests.yml:47-48]]().

### Core Architecture

```mermaid
classDiagram
    class CliBase {
        +run_command()
        +build_config_file()
    }
    class CliDBBase {
        <<TestCase>>
    }
    class TestSuite {
        +test_vanilla_ingestion()
        +test_create_table_with_profiler()
        +test_auto_classify_data()
    }
    class CliCommonDB {
        +setUpClass()
        +assert_for_vanilla_ingestion()
    }
    class MysqlCliTest {
        +create_table_query
        +expected_tables()
    }

    CliBase <|-- TestSuite
    CliDBBase <|-- TestSuite
    TestSuite <|-- CliCommonDB
    CliCommonDB <|-- MysqlCliTest
```

- **CliDBBase.TestSuite**: Defines the template method pattern for database tests, including vanilla ingestion, profiling, and deletion checks. It provides methods like `test_vanilla_ingestion`, `test_create_table_with_profiler`, and `test_auto_classify_data` [[ingestion/tests/cli_e2e/base/test_cli_db.py:39-116]]().
- **CliCommonDB**: Provides common assertions for source and sink statuses, used by various connector tests [[ingestion/tests/cli_e2e/common/test_cli_db.py:72-88]]().
- **Connector Implementations**: Classes like `MysqlCliTest` inherit from `CliCommonDB` and provide the specific DDL and DML required to seed the test database for MySQL, along with expected tables and other connector-specific configurations [[ingestion/tests/cli_e2e/test_cli_mysql.py:21-48]]().
- **Test Orchestration**: The `py-cli-e2e-tests.yml` workflow sets up the OpenMetadata test environment (with or without the server, depending on the test type) using the `.github/actions/setup-openmetadata-test-environment` action [[.github/workflows/py-cli-e2e-tests.yml:75-87]](). It then runs Python unit tests, integration tests, or CLI E2E tests using `nox` commands [[.github/workflows/py-cli-e2e-tests.yml:93-110]](), [[.github/workflows/py-cli-e2e-tests.yml:114-119]]().

Sources: [ingestion/tests/cli_e2e/base/test_cli_db.py](), [ingestion/tests/cli_e2e/common/test_cli_db.py](), [ingestion/tests/cli_e2e/test_cli_mysql.py](), [.github/workflows/py-cli-e2e-tests.yml](), [.github/actions/setup-openmetadata-test-environment/action.yml]()

## Build and Security Gates

### Security Gates (Team Labels)
To prevent unauthorized code execution in `pull_request_target` workflows, OpenMetadata uses a mandatory label check. This is crucial for workflows that can write to the repository or trigger deployments.
1. **Wait for Labeler**: The workflow waits for the "Team Label" check to pass, ensuring a label has been applied to the PR [[.github/workflows/playwright-postgresql-e2e.yml:48-55]]().
2. **Verify Label**: The `jesusvasquez333/verify-pr-label-action@v1.4.0` action ensures the "safe to test" label is present before proceeding. This action also disables reviews to prevent auto-approval of changes [[.github/workflows/playwright-postgresql-e2e.yml:57-66]](). This mechanism is also present in `py-tests.yml` [[.github/workflows/py-tests.yml:72-89]]() and `java-checkstyle.yml` [[.github/workflows/java-checkstyle.yml:51-68]]().

### Maven Build System
The Java backend is built using Maven with JDK 21. The `maven-build-collate.yml` workflow handles the compilation and packaging. Artifacts (e.g., `openmetadata-*.tar.gz`) are uploaded using `actions/upload-artifact@v4` for downstream E2E jobs to ensure consistency and avoid rebuilding [[.github/workflows/playwright-postgresql-e2e.yml:71-97]]().

### Security Scanning
OpenMetadata uses Snyk and Trivy for comprehensive vulnerability scanning:
- **Snyk**: The `security-scan.yml` workflow runs on a schedule (every two days) or can be manually dispatched [[.github/workflows/security-scan.yml:15-16]](). It performs various Snyk scans:
    - **UI Dependencies**: Scans `openmetadata-ui/src/main/resources/ui/yarn.lock` for vulnerabilities [[Makefile:96-98]]().
    - **Ingestion**: Scans the ingestion Docker image (`ingestion/Dockerfile.ci`), Python dependencies (`ingestion/scan-requirements.txt`), and ingestion code [[Makefile:71-80]]().
    - **Airflow APIs**: Scans the `openmetadata-airflow-apis` code [[Makefile:82-86]]().
    - **Server**: Scans the server Docker image (`docker/development/Dockerfile`), all project dependencies, and server code [[Makefile:88-94]]().
    - **Ingestion Base Slim**: Scans the slim ingestion Docker image (`ingestion/operators/docker/Dockerfile.ci`) [[Makefile:107-111]]().
    - **Dependencies Images**: Scans common dependency images like `mysql/mysql-server`, `postgres`, and `docker.elastic.co/elasticsearch` [[Makefile:101-105]]().
    - The `Makefile` targets like `snyk-ingestion-report` orchestrate these scans [[Makefile:118]]().
    - A `snyk_summary.py` script is used to generate a summary of Snyk findings.
- **Retire.js**: The `security-scan.yml` workflow also includes a Retire.js scan for frontend JavaScript dependencies, generating a `retire-report.json` and publishing a summary to the GitHub step summary [[.github/workflows/security-scan.yml:39-125]]().
- **Trivy**: Dedicated workflows perform Trivy scans on Docker images:
    - `trivy-scan-ingestion-image.yml`: Scans the `openmetadata-ingestion` Docker image.
    - `trivy-scan-ingestion-base-slim-image.yml`: Scans the `openmetadata-ingestion-base-slim` Docker image.
    - `trivy-scan-openmetadata-server.yml`: Scans the `openmetadata-server` Docker image.

Sources: [.github/workflows/playwright-postgresql-e2e.yml](), [Makefile](), [.github/workflows/java-checkstyle.yml](), [.github/workflows/py-tests.yml](), [.github/workflows/security-scan.yml](), [.github/workflows/trivy-scan-ingestion-image.yml](), [.github/workflows/trivy-scan-ingestion-base-slim-image.yml](), [.github/workflows/trivy-scan-openmetadata-server.yml]()

## Deployment Pipelines

OpenMetadata uses GitHub Actions for building and publishing Docker images and Python packages.

### Docker Image Builds
Several workflows are dedicated to building and pushing Docker images to Docker Hub:
- `docker-openmetadata-server.yml`: Builds the main OpenMetadata server image.
- `docker-openmetadata-ingestion.yml`: Builds the standard ingestion image.
- `docker-openmetadata-ingestion-base.yml`: Builds the base ingestion image.
- `docker-openmetadata-ingestion-base-slim.yml`: Builds a slim version of the base ingestion image.
- `docker-openmetadata-db.yml`: Builds the database image.
- `docker-openmetadata-postgres.yml`: Builds the PostgreSQL database image.
These workflows often use the `.github/actions/prepare-for-docker-build-and-push` action to prepare the environment for Docker operations. The `docker/docker-compose-quickstart/Dockerfile` is an example of a Dockerfile used for building the OpenMetadata image for quickstart deployments.

### Python Package Publishing
The `python-packages-publish.yml` workflow is responsible for building and publishing Python packages to PyPI.

### Maven Package Publishing
The `publish-maven-package.yml` workflow handles the publishing of Maven artifacts to Maven Central.

Sources: [.github/workflows/docker-openmetadata-server.yml](), [.github/workflows/docker-openmetadata-ingestion.yml](), [.github/workflows/docker-openmetadata-ingestion-base.yml](), [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](), [.github/workflows/docker-openmetadata-db.yml](), [.github/workflows/docker-openmetadata-postgres.yml](), [.github/actions/prepare-for-docker-build-and-push/action.yml](), [docker/docker-compose-quickstart/Dockerfile](), [.github/workflows/python-packages-publish.yml](), [.github/workflows/publish-maven-package.yml]()

## Summary Table of Key Workflows

| Workflow | Purpose | Trigger |
| :--- | :--- | :--- |
| `py-tests.yml` | Python unit/integration tests & Sonar | PR/Push |
| `py-cli-e2e-tests.yml` | Ingestion connector E2E | Nightly/Manual |
| `playwright-postgresql-e2e.yml` | UI E2E tests on Postgres | PR (Labeled) |
| `playwright-mysql-e2e.yml` | UI E2E tests on MySQL | PR (Labeled) |
| `mysql-nightly-e2e.yml` | Nightly UI E2E tests on MySQL | Manual |
| `postgresql-nightly-e2e.yml` | Nightly UI E2E tests on PostgreSQL | Manual |
| `maven-build-collate.yml` | Java backend compilation | PR/Push |
| `java-checkstyle.yml` | Java code style checks | PR/Push |
| `py-checkstyle.yml` | Python code style checks | PR/Push |
| `ui-checkstyle.yml` | UI code style checks | PR/Push |
| `security-scan.yml` | Snyk & Retire.js security analysis | Schedule/Manual |
| `trivy-scan-ingestion-image.yml` | Trivy scan for ingestion Docker image | Push |
| `docker-openmetadata-server.yml` | Build & push OpenMetadata server Docker image | Push |
| `python-packages-publish.yml` | Publish Python packages to PyPI | Push (tags) |
| `publish-maven-package.yml` | Publish Maven packages to Maven Central | Push (tags) |

Sources: [.github/workflows/py-tests.yml](), [.github/workflows/playwright-postgresql-e2e.yml](), [.github/workflows/py-cli-e2e-tests.yml](), [.github/workflows/maven-build-collate.yml](), [.github/workflows/security-scan.yml](), [.github/workflows/playwright-mysql-e2e.yml](), [.github/workflows/mysql-nightly-e2e.yml](), [.github/workflows/postgresql-nightly-e2e.yml](), [.github/workflows/java-checkstyle.yml](), [.github/workflows/py-checkstyle.yml](), [.github/workflows/ui-checkstyle.yml](), [.github/workflows/trivy-scan-ingestion-image.yml](), [.github/workflows/docker-openmetadata-server.yml](), [.github/workflows/python-packages-publish.yml](), [.github/workflows/publish-maven-package.yml]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/java-checkstyle.yml](.github/workflows/java-checkstyle.yml)
- [.github/workflows/maven-build-collate.yml](.github/workflows/maven-build-collate.yml)
- [.github/workflows/maven-sonar-build.yml](.github/workflows/maven-sonar-build.yml)
- [.github/workflows/mysql-nightly-e2e.yml](.github/workflows/mysql-nightly-e2e.yml)
- [.github/workflows/playwright-docs-check.yml](.github/workflows/playwright-docs-check.yml)
- [.github/workflows/playwright-integration-tests-mysql.yml](.github/workflows/playwright-integration-tests-mysql.yml)
- [.github/workflows/playwright-integration-tests-postgres.yml](.github/workflows/playwright-integration-tests-postgres.yml)
- [.github/workflows/playwright-mysql-e2e-skip.yml](.github/workflows/playwright-mysql-e2e-skip.yml)
- [.github/workflows/playwright-mysql-e2e.yml](.github/workflows/playwright-mysql-e2e.yml)
- [.github/workflows/playwright-postgresql-e2e-skip.yml](.github/workflows/playwright-postgresql-e2e-skip.yml)
- [.github/workflows/playwright-postgresql-e2e.yml](.github/workflows/playwright-postgresql-e2e.yml)
- [.github/workflows/postgresql-nightly-e2e.yml](.github/workflows/postgresql-nightly-e2e.yml)
- [.github/workflows/publish-maven-package.yml](.github/workflows/publish-maven-package.yml)
- [.github/workflows/py-checkstyle.yml](.github/workflows/py-checkstyle.yml)
- [.github/workflows/py-cli-e2e-tests.yml](.github/workflows/py-cli-e2e-tests.yml)
- [.github/workflows/py-tests-postgres.yml](.github/workflows/py-tests-postgres.yml)
- [.github/workflows/py-tests.yml](.github/workflows/py-tests.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/trivy-scan-ingestion-base-slim-image.yml](.github/workflows/trivy-scan-ingestion-base-slim-image.yml)
- [.github/workflows/trivy-scan-ingestion-image.yml](.github/workflows/trivy-scan-ingestion-image.yml)
- [.github/workflows/trivy-scan-openmetadata-server.yml](.github/workflows/trivy-scan-openmetadata-server.yml)
- [.github/workflows/yarn-coverage.yml](.github/workflows/yarn-coverage.yml)
- [docker/development/distributed-test/local/server1.yaml](docker/development/distributed-test/local/server1.yaml)
- [docker/development/distributed-test/local/server2.yaml](docker/development/distributed-test/local/server2.yaml)
- [docker/development/distributed-test/local/server3.yaml](docker/development/distributed-test/local/server3.yaml)
- [ingestion/examples/sample_data/postgres/database.json](ingestion/examples/sample_data/postgres/database.json)
- [ingestion/examples/sample_data/postgres/database_schema.json](ingestion/examples/sample_data/postgres/database_schema.json)
- [ingestion/examples/sample_data/postgres/database_service.json](ingestion/examples/sample_data/postgres/database_service.json)
- [ingestion/examples/sample_data/postgres/dbt_data_models.json](ingestion/examples/sample_data/postgres/dbt_data_models.json)
- [ingestion/examples/sample_data/postgres/tables.json](ingestion/examples/sample_data/postgres/tables.json)
- [ingestion/examples/sample_data/tests/testCaseResults.json](ingestion/examples/sample_data/tests/testCaseResults.json)
- [ingestion/examples/sample_data/tests/testSuites.json](ingestion/examples/sample_data/tests/testSuites.json)
- [ingestion/src/metadata/ingestion/source/database/sample_data.py](ingestion/src/metadata/ingestion/source/database/sample_data.py)
- [ingestion/tests/integration/ometa/test_ometa_test_suite.py](ingestion/tests/integration/ometa/test_ometa_test_suite.py)
- [ingestion/tests/integration/test_suite/test_workflow.py](ingestion/tests/integration/test_suite/test_workflow.py)
- [openmetadata-integration-tests/pom.xml](openmetadata-integration-tests/pom.xml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/bootstrap/TestSuiteBootstrap.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AppsResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/AppsResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ClassificationResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/ClassificationResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DomainResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DomainResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionBatchProcessingIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/EventSubscriptionBatchProcessingIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryOntologyExportIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryOntologyExportIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IndexTemplateIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IndexTemplateIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageBrokenReferenceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageBrokenReferenceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/LineageResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexFieldLimitIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexFieldLimitIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexRetryQueueIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchIndexRetryQueueIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/SearchResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/repositories/RecognizerFeedbackRepositoryTest.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/repositories/RecognizerFeedbackRepositoryTest.java)
- [openmetadata-integration-tests/src/test/resources/openmetadata-secure-test.yaml](openmetadata-integration-tests/src/test/resources/openmetadata-secure-test.yaml)
- [openmetadata-sdk/pom.xml](openmetadata-sdk/pom.xml)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/EntityStatsTracker.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/EntityStatsTracker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/StageStatsTracker.java](openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/stats/StageStatsTracker.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheBundle.java](openmetadata-service/src/main/java/org/openmetadata/service/cache/CacheBundle.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRelationshipRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRelationshipRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RecognizerFeedbackRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/RecognizerFeedbackRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/logging/AbstractSwitchableLayoutFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/logging/AbstractSwitchableLayoutFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/EntityManagementClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/EntityManagementClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryQueue.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchIndexRetryQueue.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchEntityManager.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchEntityManager.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultRecreateHandlerTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/DefaultRecreateHandlerTest.java)
- [openmetadata-spec/src/main/resources/json/schema/api/tests/createTestSuite.json](openmetadata-spec/src/main/resources/json/schema/api/tests/createTestSuite.json)
- [openmetadata-spec/src/main/resources/json/schema/tests/testSuite.json](openmetadata-spec/src/main/resources/json/schema/tests/testSuite.json)
- [openmetadata-ui/src/main/resources/ui/playwright/slack-cli.config.json](openmetadata-ui/src/main/resources/ui/playwright/slack-cli.config.json)
- [scripts/snyk_summary.py](scripts/snyk_summary.py)

</details>



## Purpose and Scope

This document describes OpenMetadata's comprehensive testing strategy, which ensures quality across all platform layers through a multi-tiered testing pyramid. The strategy encompasses unit tests, integration tests, end-to-end tests, code quality gates, and security scanning across three main technology stacks: Java backend services, Python ingestion framework, and TypeScript UI.

For information about CI/CD workflow execution and automation, see [CI/CD Workflows](#5.2). For Maven build configuration, see [Maven Build and Packaging](#5.1).

---

## Testing Pyramid Overview

OpenMetadata implements a testing pyramid with three primary layers, supplemented by code quality gates and security scanning:

```mermaid
graph TB
    subgraph "Security & Quality Scanning"
        SNYK["Snyk Security Scan<br/>(Scheduled: Every 2 days)"]
        SONAR["SonarCloud Analysis<br/>(All Test Coverage)"]
        RETIREJS["Retire.js Scan<br/>(UI Dependencies)"]
    end
    
    subgraph "E2E Tests Layer"
        CLI_E2E["CLI E2E Tests<br/>19+ Connectors<br/>(Nightly)"]
        PW_PG["Playwright E2E<br/>PostgreSQL Backend<br/>6 Shards"]
        PW_MYSQL["Playwright E2E<br/>MySQL Backend<br/>2 Shards"]
    end
    
    subgraph "Integration Tests Layer"
        PY_INT["Python Integration Tests<br/>pytest & nox"]
        MAVEN_INT["Maven Integration Tests<br/>JUnit + Failsafe"]
        UI_INT["UI Integration Tests<br/>Jest"]
    end
    
    subgraph "Unit Tests Layer"
        PY_UNIT["Python Unit Tests<br/>3.10, 3.11, 3.12"]
        JAVA_UNIT["Java Unit Tests<br/>JUnit + Mockito"]
        UI_UNIT["UI Unit Tests<br/>Jest + RTL"]
    end
    
    subgraph "Code Quality Gates"
        JAVA_CHECK["Java Checkstyle<br/>mvn spotless:apply"]
        PY_CHECK["Python Checkstyle<br/>nox -s static-checks"]
        JSON_CHECK["JSON/YAML Validation"]
    end
    
    PY_UNIT --> PY_INT
    JAVA_UNIT --> MAVEN_INT
    UI_UNIT --> UI_INT
    
    PY_INT --> CLI_E2E
    MAVEN_INT --> PW_PG
    MAVEN_INT --> PW_MYSQL
    UI_INT --> PW_PG
    UI_INT --> PW_MYSQL
    
    CLI_E2E --> SONAR
    PW_PG --> SONAR
    PW_MYSQL --> SONAR
    PY_UNIT --> SONAR
    MAVEN_INT --> SONAR
    UI_UNIT --> SONAR

    RETIREJS --> SNYK
    
    JAVA_CHECK -.->|"Blocks PR"| JAVA_UNIT
    PY_CHECK -.->|"Blocks PR"| PY_UNIT
    JSON_CHECK -.->|"Blocks PR"| JAVA_UNIT
```

**Sources:** [.github/workflows/playwright-postgresql-e2e.yml:15-108](), [.github/workflows/py-tests.yml:12-147](), [.github/workflows/java-checkstyle.yml:12-105](), [.github/workflows/security-scan.yml:1-114]()

---

## Unit Testing Layer

### Java Unit Tests

Java unit tests use **JUnit** with **Surefire** for execution and **Mockito** for mocking. Tests run during Maven builds and cover the service layer, repository layer, and utilities.

**Execution:**
- Triggered on PR and push to `main`.
- Uses JDK 21 with Temurin distribution [.github/workflows/playwright-postgresql-e2e.yml:71-75]().
- Database-agnostic (tests run against both MySQL and PostgreSQL).

**Key Configuration:**
- Maven Surefire plugin executes tests.
- Test reports published via `scacap/action-surefire-report@v1` [openmetadata-sdk/pom.xml:1-100]().

**Sources:** [.github/workflows/playwright-postgresql-e2e.yml:88-90](), [openmetadata-sdk/pom.xml:1-100]()

---

### Python Unit Tests

Python unit tests use **pytest** managed by **nox** and run on multiple Python versions (3.10, 3.11, 3.12) to ensure compatibility [.github/workflows/py-tests.yml:65-68]().

```mermaid
graph LR
    PR["Pull Request"] --> NOX["nox -s unit-tests"]
    NOX --> PY310["Python 3.10<br/>with Coverage"]
    NOX --> PY311["Python 3.11<br/>Validation"]
    NOX --> PY312["Python 3.12<br/>Validation"]
    
    PY310 --> COV["coverage.py<br/>ingestion/.coverage"]
    COV --> ARTIFACT["Upload Artifact"]
```

**Test Execution Matrix:**
- Python 3.10: Full coverage measurement via `nox -s unit-tests` [.github/workflows/py-tests.yml:107-112]().
- Coverage configuration: `ingestion/pyproject.toml`.

**Coverage Process:**
1. Execute tests with coverage tracking using `nox` [.github/workflows/py-tests.yml:111]().
2. Upload coverage artifact for SonarCloud analysis [.github/workflows/py-tests.yml:114-121]().

**Sources:** [.github/workflows/py-tests.yml:59-121](), [ingestion/noxfile.py:1-100]()

---

## Integration Testing Layer

### Maven Integration Tests

Maven integration tests validate the OpenMetadata service with real database backends and search engines. These tests are defined in the `openmetadata-integration-tests` module [openmetadata-integration-tests/pom.xml:9-10](). They leverage Testcontainers for spinning up isolated environments for PostgreSQL, MySQL, Elasticsearch, and OpenSearch [openmetadata-integration-tests/pom.xml:62-91]().

**Integration Matrix:**

| Backend Combination | Workflow | Maven Profile |
|----------|----------|-------------------|
| MySQL + Elasticsearch | `integration-tests-mysql-elasticsearch.yml` | `-Pmysql-elasticsearch` |
| PostgreSQL + OpenSearch | `integration-tests-postgres-opensearch.yml` | `-Ppostgres-opensearch` |

**Execution Flow:**
1. Build for Integration Tests: `mvn -DskipTests clean install -pl :openmetadata-integration-tests -am` [openmetadata-sdk/pom.xml:1-100]().
2. Run Integration Tests: `mvn verify -pl :openmetadata-integration-tests -Pmysql-elasticsearch` [openmetadata-sdk/pom.xml:1-100]().

**Sources:** [openmetadata-integration-tests/pom.xml:1-201](), [openmetadata-sdk/pom.xml:1-100]()

---

### Python Integration Tests

Python integration tests validate connector functionality, profiling, and data quality. These are sharded to optimize execution time [.github/workflows/py-tests.yml:132-146]().

**Shard Strategy:**
- **Shard 1**: `ometa`, `postgres`, `mysql`, `profiler`, `data_quality` [.github/workflows/py-tests.yml:135-139]().
- **Shard 2**: All other integration tests (ignores Shard 1 paths) [.github/workflows/py-tests.yml:142-146]().

**Environment Setup:**
- Uses `setup-openmetadata-test-environment` action [.github/workflows/py-tests.yml:182-187]().
- Ingestion dependencies: `mysql,elasticsearch,sample-data` [.github/workflows/py-tests.yml:193-194]().

**Sources:** [.github/workflows/py-tests.yml:122-197]()

---

## End-to-End Testing Layer

### Playwright UI E2E Tests

Playwright E2E tests validate the **React UI** against both MySQL and PostgreSQL backends using parallel test sharding.

#### Sharding Strategy

| Backend | Shards | Shard Allocation |
|---------|--------|------------------|
| PostgreSQL | 6 | Shard 1: `DataAssetRules` and `Basic`<br/>Shards 2-6: Common `chromium` tests (5-way sharding) [.github/workflows/playwright-postgresql-e2e.yml:152-170]() |
| MySQL | 2 | Shard 1-2: Standard sharding, with `@ingestion` grep if ingestion code changed [.github/workflows/playwright-mysql-e2e.yml:113-118]() |

**Nightly Stateful Shard:**
On nightly runs, Shard 6 is dedicated to running stateful Playwright tests serially with `--workers=1` to avoid race conditions [.github/workflows/postgresql-nightly-e2e.yml:91-95]().

#### Test Architecture and Configuration

The Playwright configuration in `playwright.config.ts` defines project dependencies and setup routines [openmetadata-ui/src/main/resources/ui/playwright.config.ts:67-152]().

```mermaid
graph TD
    subgraph "Setup Phase"
        AUTH["auth.setup.ts<br/>(Admin Login)"]
        DATA["entity-data.setup.ts<br/>(Seed Metadata)"]
    end
    
    subgraph "Test Projects"
        CHROMIUM["chromium<br/>(Main UI Tests)"]
        RULES["DataAssetRulesEnabled/Disabled<br/>(Isolation)"]
        INSIGHT["Data Insight<br/>(App Testing)"]
    end
    
    subgraph "Teardown"
        CLEAN["entity-data.teardown.ts"]
    end
    
    AUTH --> DATA
    DATA --> CHROMIUM
    DATA --> INSIGHT
    AUTH --> RULES
    CHROMIUM --> CLEAN
```

**Key Configuration Parameters:**
- **Timeout**: 60 seconds per test [openmetadata-ui/src/main/resources/ui/playwright.config.ts:155]().
- **Navigation Timeout**: 60 seconds to prevent hangs [openmetadata-ui/src/main/resources/ui/playwright.config.ts:63]().
- **Retries**: 2 on CI [openmetadata-ui/src/main/resources/ui/playwright.config.ts:33]().

**Sources:** [.github/workflows/playwright-postgresql-e2e.yml:106-170](), [openmetadata-ui/src/main/resources/ui/playwright.config.ts:1-164]()

---

## Migration Testing Strategy

OpenMetadata employs a robust strategy for testing database migrations, ensuring compatibility across MySQL and PostgreSQL.

### Migration Workflow Execution

The `MigrationWorkflow` class orchestrates the execution of Flyway and native SQL migrations [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:46-78]().

```mermaid
sequenceDiagram
    participant MW as MigrationWorkflow
    participant DAO as MigrationDAO
    participant FW as Flyway
    
    MW->>DAO: checkExistingFlywayHistory()
    MW->>MW: migrateFlywayToServerChangeLogs()
    MW->>MW: loadMigrations()
    Note over MW: Sort by version: FW -> Native -> Extension
    MW->>MW: filterAndGetMigrationsToRun()
    loop For each MigrationFile
        MW->>MW: parseSQLFiles()
        MW->>DAO: executeStatements()
    end
```

**Key Components:**
- **Flyway Migration**: Legacy SQL files handled first [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:137]().
- **Native Migrations**: Java-based or native SQL migrations specific to OpenMetadata versions [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:138]().
- **Extension Migrations**: Pluggable migrations for custom extensions [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:139]().

**Sources:** [openmetadata-service/src/main/java/org/openmetadata/service/migration/api/MigrationWorkflow.java:80-149](), [openmetadata-service/src/main/java/org/openmetadata/service/migration/utils/MigrationFile.java:1-100]()

---

## Code Quality and Security

### Static Code Analysis

- **Java**: Enforced via `spotless:apply` which checks formatting and headers [.github/workflows/java-checkstyle.yml:80]().
- **Python**: Enforced via `nox -s static-checks` which includes linting and type checking [.github/workflows/py-tests.yml:104]().

### Security Scanning

OpenMetadata uses **Trivy**, **Snyk**, and **Retire.js** for security scanning.

- **Image Scanning**: Trivy scans ingestion and server Docker images for vulnerabilities [.github/workflows/trivy-scan-ingestion-image.yml:1-100]().
- **Dependency Scanning**: Snyk scans Java and Python dependencies [.github/workflows/security-scan.yml:1-114]().
- **UI Dependency Scanning**: Retire.js scans UI `node_modules` for known vulnerabilities and generates a report [.github/workflows/security-scan.yml:41-48](). This report is then summarized in the GitHub Actions workflow summary [.github/workflows/security-scan.yml:66-125]().

### SonarCloud Reporting

All test results (unit, integration, and UI) are reported to SonarCloud to maintain a high quality gate.

- **Java/Maven**: Triggered via `maven-sonar-build.yml` [openmetadata-sdk/pom.xml:1-100]().
- **UI Coverage**: Jest coverage is transformed and uploaded [.github/workflows/yarn-coverage.yml:89-129]().

**Sources:** [.github/workflows/java-checkstyle.yml:79-81](), [.github/workflows/py-tests.yml:100-105](), [.github/workflows/yarn-coverage.yml:89-129](), [.github/workflows/security-scan.yml:1-114]()

---

# Page: CLI End-to-End Testing Framework

# CLI End-to-End Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ingestion/src/metadata/profiler/processor/sample_data_handler.py](ingestion/src/metadata/profiler/processor/sample_data_handler.py)
- [ingestion/tests/cli_e2e/base/config_builders/builders.py](ingestion/tests/cli_e2e/base/config_builders/builders.py)
- [ingestion/tests/cli_e2e/base/e2e_types.py](ingestion/tests/cli_e2e/base/e2e_types.py)
- [ingestion/tests/cli_e2e/base/test_cli_db.py](ingestion/tests/cli_e2e/base/test_cli_db.py)
- [ingestion/tests/cli_e2e/common/test_cli_dashboard.py](ingestion/tests/cli_e2e/common/test_cli_dashboard.py)
- [ingestion/tests/cli_e2e/common/test_cli_db.py](ingestion/tests/cli_e2e/common/test_cli_db.py)
- [ingestion/tests/cli_e2e/dashboard/metabase/metabase.yaml](ingestion/tests/cli_e2e/dashboard/metabase/metabase.yaml)
- [ingestion/tests/cli_e2e/dashboard/powerbi/powerbi.yaml](ingestion/tests/cli_e2e/dashboard/powerbi/powerbi.yaml)
- [ingestion/tests/cli_e2e/dashboard/tableau/tableau.yaml](ingestion/tests/cli_e2e/dashboard/tableau/tableau.yaml)
- [ingestion/tests/cli_e2e/database/athena/athena.yaml](ingestion/tests/cli_e2e/database/athena/athena.yaml)
- [ingestion/tests/cli_e2e/database/bigquery/bigquery.yaml](ingestion/tests/cli_e2e/database/bigquery/bigquery.yaml)
- [ingestion/tests/cli_e2e/database/bigquery_multiple_project/bigquery_multiple_project.yaml](ingestion/tests/cli_e2e/database/bigquery_multiple_project/bigquery_multiple_project.yaml)
- [ingestion/tests/cli_e2e/database/datalake_s3/datalake_s3.yaml](ingestion/tests/cli_e2e/database/datalake_s3/datalake_s3.yaml)
- [ingestion/tests/cli_e2e/database/hive/hive.yaml](ingestion/tests/cli_e2e/database/hive/hive.yaml)
- [ingestion/tests/cli_e2e/database/mssql/mssql.yaml](ingestion/tests/cli_e2e/database/mssql/mssql.yaml)
- [ingestion/tests/cli_e2e/database/mysql/mysql.yaml](ingestion/tests/cli_e2e/database/mysql/mysql.yaml)
- [ingestion/tests/cli_e2e/database/oracle/oracle.yaml](ingestion/tests/cli_e2e/database/oracle/oracle.yaml)
- [ingestion/tests/cli_e2e/database/postgres/postgres.yaml](ingestion/tests/cli_e2e/database/postgres/postgres.yaml)
- [ingestion/tests/cli_e2e/database/redshift/redshift.yaml](ingestion/tests/cli_e2e/database/redshift/redshift.yaml)
- [ingestion/tests/cli_e2e/database/snowflake/snowflake.yaml](ingestion/tests/cli_e2e/database/snowflake/snowflake.yaml)
- [ingestion/tests/cli_e2e/test_cli_athena.py](ingestion/tests/cli_e2e/test_cli_athena.py)
- [ingestion/tests/cli_e2e/test_cli_bigquery.py](ingestion/tests/cli_e2e/test_cli_bigquery.py)
- [ingestion/tests/cli_e2e/test_cli_bigquery_multiple_project.py](ingestion/tests/cli_e2e/test_cli_bigquery_multiple_project.py)
- [ingestion/tests/cli_e2e/test_cli_datalake_s3.py](ingestion/tests/cli_e2e/test_cli_datalake_s3.py)
- [ingestion/tests/cli_e2e/test_cli_dbt_redshift.py](ingestion/tests/cli_e2e/test_cli_dbt_redshift.py)
- [ingestion/tests/cli_e2e/test_cli_hive.py](ingestion/tests/cli_e2e/test_cli_hive.py)
- [ingestion/tests/cli_e2e/test_cli_metabase.py](ingestion/tests/cli_e2e/test_cli_metabase.py)
- [ingestion/tests/cli_e2e/test_cli_mssql.py](ingestion/tests/cli_e2e/test_cli_mssql.py)
- [ingestion/tests/cli_e2e/test_cli_mysql.py](ingestion/tests/cli_e2e/test_cli_mysql.py)
- [ingestion/tests/cli_e2e/test_cli_oracle.py](ingestion/tests/cli_e2e/test_cli_oracle.py)
- [ingestion/tests/cli_e2e/test_cli_powerbi.py](ingestion/tests/cli_e2e/test_cli_powerbi.py)
- [ingestion/tests/cli_e2e/test_cli_quicksight.py](ingestion/tests/cli_e2e/test_cli_quicksight.py)
- [ingestion/tests/cli_e2e/test_cli_redash.py](ingestion/tests/cli_e2e/test_cli_redash.py)
- [ingestion/tests/cli_e2e/test_cli_redshift.py](ingestion/tests/cli_e2e/test_cli_redshift.py)
- [ingestion/tests/cli_e2e/test_cli_snowflake.py](ingestion/tests/cli_e2e/test_cli_snowflake.py)
- [ingestion/tests/cli_e2e/test_cli_tableau.py](ingestion/tests/cli_e2e/test_cli_tableau.py)
- [ingestion/tests/cli_e2e/test_cli_vertica.py](ingestion/tests/cli_e2e/test_cli_vertica.py)

</details>



## Purpose and Scope

The CLI End-to-End (E2E) testing framework validates the OpenMetadata metadata ingestion framework by executing complete workflows against real data sources. These tests verify that connectors can successfully extract, transform, and load metadata from databases, dashboards, and pipelines into OpenMetadata.

**Scope**: This document covers the automated Python-based testing framework used to validate connector functionality. It details the base test classes, the template method pattern used for multi-connector testing, and the orchestration via GitHub Actions.

**Coverage**: The framework tests database connectors (BigQuery, Snowflake, MySQL, Redshift, etc.) and dashboard connectors (Tableau, PowerBI, Metabase) against live instances with real credentials.

Sources: [.github/workflows/py-cli-e2e-tests.yml:12-25](), [ingestion/tests/cli_e2e/base/test_cli_db.py:34-43]()

## Architecture Overview

The CLI E2E testing system follows a layered architecture with base classes, common mixins, and connector-specific implementations. It bridges the gap between the high-level test definitions and the underlying `metadata` CLI commands.

### System Components Diagram

This diagram maps the natural language concepts of the testing framework to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        GHA["GitHub Actions Workflow<br/>py-cli-e2e-tests.yml"]
        MATRIX["Matrix Strategy<br/>19+ connectors"]
    end
    
    subgraph "Test Framework Base"
        CLI_BASE["CliBase<br/>base/test_cli.py"]
        CLI_DB_BASE["CliDBBase.TestSuite<br/>base/test_cli_db.py"]
        CLI_COMMON_DB["CliCommonDB.TestSuite<br/>common/test_cli_db.py"]
        CLI_COMMON_DASHBOARD["CliCommonDashboard.TestSuite<br/>common/test_cli_dashboard.py"]
    end
    
    subgraph "Configuration Management"
        BUILDERS["Config Builders<br/>builders.py"]
        E2E_TYPES["E2EType Enum<br/>e2e_types.py"]
        YAML_CONFIGS["YAML Configs<br/>database/{connector}/{connector}.yaml"]
    end
    
    subgraph "Connector Implementation"
        MYSQL_TEST["MysqlCliTest<br/>test_cli_mysql.py"]
        SNOWFLAKE_TEST["SnowflakeCliTest<br/>test_cli_snowflake.py"]
        BIGQUERY_TEST["BigQueryCliTest<br/>test_cli_bigquery.py"]
        TABLEAU_TEST["TableauCliTest<br/>test_cli_tableau.py"]
        POWERBI_TEST["PowerBICliTest<br/>test_cli_powerbi.py"]
        METABASE_TEST["MetabaseCliTest<br/>test_cli_metabase.py"]
    end
    
    GHA --> MATRIX
    MATRIX --> MYSQL_TEST
    MATRIX --> SNOWFLAKE_TEST
    MATRIX --> BIGQUERY_TEST
    MATRIX --> TABLEAU_TEST
    MATRIX --> POWERBI_TEST
    MATRIX --> METABASE_TEST
    
    MYSQL_TEST --> CLI_COMMON_DB
    SNOWFLAKE_TEST --> CLI_COMMON_DB
    BIGQUERY_TEST --> CLI_COMMON_DB
    
    TABLEAU_TEST --> CLI_COMMON_DASHBOARD
    POWERBI_TEST --> CLI_COMMON_DASHBOARD
    METABASE_TEST --> CLI_COMMON_DASHBOARD
    
    CLI_COMMON_DB --> CLI_DB_BASE
    CLI_COMMON_DASHBOARD --> CLI_BASE
    CLI_DB_BASE --> CLI_BASE
    
    CLI_BASE --> BUILDERS
    BUILDERS --> E2E_TYPES
    BUILDERS --> YAML_CONFIGS
```

Sources: [ingestion/tests/cli_e2e/base/test_cli_db.py:34-43](), [ingestion/tests/cli_e2e/common/test_cli_db.py:34-36](), [ingestion/tests/cli_e2e/test_cli_mysql.py:21-21](), [.github/workflows/py-cli-e2e-tests.yml:43-48](), [ingestion/tests/cli_e2e/common/test_cli_dashboard.py:22-24]()

## Test Class Hierarchy and Template Pattern

The framework uses a multi-level inheritance structure to share common test logic while allowing connector-specific customization. This follows the **Template Method Pattern**, where the base class defines the algorithm (test sequence) and subclasses provide specific implementations for data setup and assertions.

### Core Base Classes

1.  **`CliDBBase.TestSuite`**: Defines the ordered sequence of tests (vanilla ingestion, profiler, filters, lineage, etc.) using `pytest.mark.order` [ingestion/tests/cli_e2e/base/test_cli_db.py:39-45](). This class is specifically designed for database connectors.
2.  **`CliCommonDB.TestSuite`**: Extends `CliDBBase` to provide common setup/teardown logic, including OpenMetadata client initialization and database engine disposal for database connectors [ingestion/tests/cli_e2e/common/test_cli_db.py:35-71]().
3.  **`CliCommonDashboard.TestSuite`**: Extends `CliBase` (not shown in full, but implied by `CliDBBase`'s inheritance) and provides common setup/teardown logic for dashboard connectors, including running a prerequisite database ingestion if needed [ingestion/tests/cli_e2e/common/test_cli_dashboard.py:22-24]().
4.  **`SQACommonMethods`**: A mixin providing shared SQLAlchemy helpers for creating and deleting tables/views across different SQL dialects [ingestion/tests/cli_e2e/test_cli_mysql.py:21-21]().

### Test Execution Lifecycle

```mermaid
sequenceDiagram
    participant Test as "Connector Test Class (e.g. MysqlCliTest)"
    participant BaseDB as "CliDBBase.TestSuite"
    participant CommonDB as "CliCommonDB.TestSuite"
    participant CLI as "metadata CLI"
    participant OM as "OpenMetadata Server"

    Note over Test, CommonDB: 1. Setup Phase
    Test->>CommonDB: setUpClass()
    CommonDB->>Test: get_connector_name()
    CommonDB->>CommonDB: Initialize engine & OM client
    Test->>Test: create_table_and_view()

    Note over Test, BaseDB: 2. Vanilla Ingestion
    BaseDB->>BaseDB: test_vanilla_ingestion()
    BaseDB->>BaseDB: build_config_file(E2EType.INGEST)
    BaseDB->>CLI: metadata ingest -c config.yaml
    CLI->>OM: POST metadata
    BaseDB->>CommonDB: assert_for_vanilla_ingestion()

    Note over Test, BaseDB: 3. Profiler Ingestion
    BaseDB->>BaseDB: test_create_table_with_profiler()
    BaseDB->>BaseDB: build_config_file(E2EType.PROFILER)
    BaseDB->>CLI: metadata profile -c profile.yaml
    BaseDB->>OM: POST profile data
    BaseDB->>CommonDB: assert_for_table_with_profiler()

    Note over Test, BaseDB: 4. Auto Classification
    BaseDB->>BaseDB: test_auto_classify_data()
    BaseDB->>BaseDB: build_config_file(E2EType.AUTO_CLASSIFICATION)
    BaseDB->>CLI: metadata classify -c classify.yaml
    BaseDB->>CommonDB: assert_auto_classification_sample_data()

    Note over Test, CommonDB: 5. Cleanup Phase
    Test->>Test: delete_table_and_view()
    CommonDB->>CommonDB: tearDownClass()
    CommonDB->>OM: Hard delete service (if E2E_CLEAN_DB=true)
```

Sources: [ingestion/tests/cli_e2e/base/test_cli_db.py:44-77](), [ingestion/tests/cli_e2e/common/test_cli_db.py:38-71](), [ingestion/tests/cli_e2e/test_cli_mysql.py:78-83](), [ingestion/tests/cli_e2e/base/test_cli_db.py:80-96]()

## Connector Testing Implementation

Each connector test class must implement specific abstract methods and provide SQL queries or expected values tailored to its dialect or API.

### MySQL Test Example (`MysqlCliTest`)

The MySQL implementation defines specific SQL queries and expected metadata counts.

| Attribute/Method | Implementation Detail |
| :--- | :--- |
| `create_table_query` | SQL for `persons` table with multiple data types [ingestion/tests/cli_e2e/test_cli_mysql.py:22-48]() |
| `create_view_query` | SQL for `view_persons` [ingestion/tests/cli_e2e/test_cli_mysql.py:50-54]() |
| `get_connector_name()` | Returns `"mysql"` [ingestion/tests/cli_e2e/test_cli_mysql.py:75-76]() |
| `expected_tables()` | Returns `49` (total tables expected in the test DB) [ingestion/tests/cli_e2e/test_cli_mysql.py:85-86]() |
| `view_column_lineage_count()` | Returns `22` [ingestion/tests/cli_e2e/test_cli_mysql.py:91-92]() |
| `get_includes_schemas()` | Returns `["openmetadata_db.*"]` for schema filtering [ingestion/tests/cli_e2e/test_cli_mysql.py:103-104]() |

Sources: [ingestion/tests/cli_e2e/test_cli_mysql.py:21-132]()

### Snowflake Test Example (`SnowflakeCliTest`)

Snowflake tests include complex setups like transient tables and system profile validation.

| Feature | Implementation |
| :--- | :--- |
| **Setup** | Drops/Creates `E2E_DB` and multiple tables across `e2e_test` and `public` schemas [ingestion/tests/cli_e2e/test_cli_snowflake.py:41-58](). |
| **System Profiling** | Validates `DmlOperationType` (INSERT, UPDATE, DELETE) and `rowsAffected` [ingestion/tests/cli_e2e/test_cli_snowflake.py:174-191]().
| **Data Quality** | Tests `tableDiff` between two tables to ensure data consistency [ingestion/tests/cli_e2e/test_cli_snowflake.py:309-333]().
| **`prepare_db_setup`** | List of SQL statements to prepare the database for testing [ingestion/tests/cli_e2e/test_cli_snowflake.py:45-48]().
| **`prepare_snowflake_e2e`** | List of SQL statements to create specific tables and schemas for E2E tests [ingestion/tests/cli_e2e/test_cli_snowflake.py:50-64]().

Sources: [ingestion/tests/cli_e2e/test_cli_snowflake.py:36-333]()

### Tableau Test Example (`TableauCliTest`)

Tableau tests focus on dashboard-specific metadata and lineage.

| Feature | Implementation |
| :--- | :--- |
| **`prepare()`** | Runs a prerequisite Redshift ingestion to provide source tables for Tableau lineage [ingestion/tests/cli_e2e/test_cli_tableau.py:140-144]().
| **`get_connector_name()`** | Returns `"tableau"` [ingestion/tests/cli_e2e/test_cli_tableau.py:146-147]() |
| **`expected_dashboards_and_charts()`** | Returns `5` [ingestion/tests/cli_e2e/test_cli_tableau.py:175-176]() |
| **`expected_lineage()`** | Returns `3` [ingestion/tests/cli_e2e/test_cli_tableau.py:178-179]() |
| **`_validate_dashboard_metadata()`** | Custom validation method for Tableau dashboards, charts, and data models [ingestion/tests/cli_e2e/test_cli_tableau.py:202-203]() |
| **`TableauExpectedValues`** | A class centralizing all expected counts and names for Tableau entities, improving test maintainability [ingestion/tests/cli_e2e/test_cli_tableau.py:30-132]() |

Sources: [ingestion/tests/cli_e2e/test_cli_tableau.py:22-203]()

### Adding a New Connector Test

To add a new connector test, follow these steps:

1.  **Create a new test file**: For example, `ingestion/tests/cli_e2e/test_cli_myconnector.py`.
2.  **Inherit from `CliCommonDB.TestSuite` (for databases) or `CliCommonDashboard.TestSuite` (for dashboards)**:
    ```python
    from .common.test_cli_db import CliCommonDB
    # or
    from .common.test_cli_dashboard import CliCommonDashboard

    class MyConnectorCliTest(CliCommonDB.TestSuite):
        # ... implementation ...
    ```
3.  **Implement abstract methods**:
    *   `get_connector_name()`: Return the string name of your connector (e.g., `"myconnector"`) [ingestion/tests/cli_e2e/test_cli_mysql.py:75-76]().
    *   For database connectors, provide `create_table_query`, `create_view_query`, `insert_data_queries`, `drop_table_query`, `drop_view_query` [ingestion/tests/cli_e2e/test_cli_mysql.py:22-72]().
    *   Implement `expected_tables()`, `expected_sample_size()`, `view_column_lineage_count()`, `expected_lineage_node()`, `fqn_created_table()` to define expected counts and FQNs for assertions [ingestion/tests/cli_e2e/test_cli_mysql.py:85-100]().
    *   Implement filter methods like `get_includes_schemas()`, `get_excludes_schemas()`, `get_includes_tables()`, `get_excludes_tables()` and their corresponding `expected_filtered_*` counts [ingestion/tests/cli_e2e/test_cli_mysql.py:103-132]().
4.  **Create YAML configuration files**: Place `myconnector.yaml` and `test.yaml` in `ingestion/tests/cli_e2e/database/myconnector/` (or `dashboard/myconnector/`). These files define the service connection and ingestion workflow.
    *   Example: `ingestion/tests/cli_e2e/database/mysql/mysql.yaml`
5.  **Add to GitHub Actions workflow**: Update `.github/workflows/py-cli-e2e-tests.yml` to include your new connector in the `matrix.connector` list.

Sources: [ingestion/tests/cli_e2e/test_cli_mysql.py:21-132](), [ingestion/tests/cli_e2e/test_cli_tableau.py:135-203](), [ingestion/tests/cli_e2e/common/test_cli_db.py:35-36](), [ingestion/tests/cli_e2e/common/test_cli_dashboard.py:22-24]()

## Configuration Management

The framework uses a builder pattern to dynamically construct YAML configuration files for different test scenarios (ingestion, profiling, lineage, etc.).

### Configuration Builders

Builders modify the base connector YAML (e.g., `mysql.yaml`) to suit the specific test phase:
- **`INGEST`**: Standard metadata ingestion.
- **`PROFILER`**: Adds profiler configuration and processors. The `ProfilerConfigBuilder` automatically includes system metrics for connectors that support it (BigQuery, Databricks, Redshift, Snowflake) [ingestion/tests/cli_e2e/base/config_builders/builders.py:80-110]().
- **`INGEST_DB_FILTER_SCHEMA`**: Injects schema inclusion/exclusion patterns.
- **`AUTO_CLASSIFICATION`**: Configures the classification workflow, setting `storeSampleData` to `True` [ingestion/tests/cli_e2e/base/config_builders/builders.py:154-155]().
- **`DATA_QUALITY`**: Configures the data quality workflow, including `testCaseDefinition` and `entityFullyQualifiedName` [ingestion/tests/cli_e2e/base/config_builders/builders.py:182-184]().

Sources: [ingestion/tests/cli_e2e/base/test_cli_db.py:48-73](), [ingestion/tests/cli_e2e/common/test_cli_db.py:49-54](), [ingestion/tests/cli_e2e/base/config_builders/builders.py:24-200]()

## GitHub Actions Orchestration

The tests are executed nightly and on-demand using a parallel matrix strategy in GitHub Actions.

### Parallel Execution Matrix

The workflow runs 19+ different test suites in parallel, including:
- Database connectors: `mysql`, `snowflake`, `bigquery`, `redshift`, `postgres`, `oracle`, `athena`, `mssql`, `vertica`, `hive`.
- Dashboard connectors: `tableau`, `powerbi`, `metabase`, `redash`, `quicksight`.
- Integration tests: `dbt_redshift`, `datalake_s3`, `bigquery_multiple_project`.

Sources: [.github/workflows/py-cli-e2e-tests.yml:18-21](), [.github/workflows/py-cli-e2e-tests.yml:43-48]()

### Workflow Lifecycle

1.  **Setup Environment**: Starts the OpenMetadata server using the `setup-openmetadata-test-environment` action [.github/workflows/py-cli-e2e-tests.yml:82-87]().
2.  **Credential Injection**: Secrets for various cloud providers (AWS, GCP, Snowflake) are injected as environment variables [.github/workflows/py-cli-e2e-tests.yml:118-151]().
3.  **Execution**: Runs `pytest` for the specific matrix element.
4.  **Coverage Aggregation**: Collects `.coverage` files from all parallel jobs and combines them into a single report for SonarCloud [.github/workflows/py-cli-e2e-tests.yml:210-230]().

Sources: [.github/workflows/py-cli-e2e-tests.yml:1-265]()

## Key Implementation Details

### Common Assertions (`CliCommonDB`)

The `CliCommonDB.TestSuite` provides standardized assertions used across all SQL-based connectors:

- **`assert_for_vanilla_ingestion`**: Checks that there are zero failures/warnings and the record count meets the expected threshold [ingestion/tests/cli_e2e/common/test_cli_db.py:72-87]().
- **`assert_for_test_lineage`**: Validates that column-level lineage and downstream edges are correctly established in OpenMetadata [ingestion/tests/cli_e2e/common/test_cli_db.py:106-122]().
- **`assert_auto_classification_sample_data`**: Verifies that sample data is correctly extracted and stored during the classification phase [ingestion/tests/cli_e2e/common/test_cli_db.py:123-133]().
- **`assert_for_table_with_profiler_time_partition`**: Asserts that the table and column profiles match expected values when time-partitioning is applied [ingestion/tests/cli_e2e/common/test_cli_db.py:140-160]().
- **`assert_for_data_quality_test_case`**: Validates the results of data quality test cases, checking for `TestCaseResult` status and `testCaseParameterValues` [ingestion/tests/cli_e2e/common/test_cli_db.py:162-184]().

Sources: [ingestion/tests/cli_e2e/common/test_cli_db.py:72-184]()

### Topology Integration

The CLI E2E tests validate the `TopologyRunnerMixin` logic used in the `CommonDbSourceService`. This ensures that the hierarchical ingestion (Database -> Schema -> Table) correctly populates the `TopologyContextManager`.

```mermaid
graph LR
    subgraph "Topology Context"
        SVC["database_service"]
        DB["database"]
        SCH["database_schema"]
        TBL["table"]
    end
    
    subgraph "CLI Test Validation"
        ASSERT_DB["test_vanilla_ingestion<br/>validates Database entity"]
        ASSERT_SCH["test_schema_filter_includes<br/>validates Schema filtering"]
        ASSERT_TBL["test_table_filter_includes<br/>validates Table entities"]
    end
    
    SVC --> DB
    DB --> SCH
    SCH --> TBL
    
    ASSERT_DB -.-> DB
    ASSERT_SCH -.-> SCH
    ASSERT_TBL -.-> TBL
```

Sources: [ingestion/src/metadata/ingestion/source/database/database_service.py:88-195](), [ingestion/src/metadata/ingestion/api/topology_runner.py:66-75](), [ingestion/tests/cli_e2e/base/test_cli_db.py:44-164]()

---

# Page: Kubernetes Operator

# Kubernetes Operator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-for-docker-build-and-push/action.yml](.github/actions/prepare-for-docker-build-and-push/action.yml)
- [.github/workflows/airflow-apis-tests.yml](.github/workflows/airflow-apis-tests.yml)
- [.github/workflows/docker-openmetadata-db.yml](.github/workflows/docker-openmetadata-db.yml)
- [.github/workflows/docker-openmetadata-ingestion-base-slim.yml](.github/workflows/docker-openmetadata-ingestion-base-slim.yml)
- [.github/workflows/docker-openmetadata-ingestion-base.yml](.github/workflows/docker-openmetadata-ingestion-base.yml)
- [.github/workflows/docker-openmetadata-ingestion.yml](.github/workflows/docker-openmetadata-ingestion.yml)
- [.github/workflows/docker-openmetadata-postgres.yml](.github/workflows/docker-openmetadata-postgres.yml)
- [.github/workflows/docker-openmetadata-server.yml](.github/workflows/docker-openmetadata-server.yml)
- [.github/workflows/py-sonarcloud-nightly.yml](.github/workflows/py-sonarcloud-nightly.yml)
- [.github/workflows/python-packages-publish.yml](.github/workflows/python-packages-publish.yml)
- [.github/workflows/ui-checkstyle.yml](.github/workflows/ui-checkstyle.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/development/Dockerfile](docker/development/Dockerfile)
- [docker/docker-compose-quickstart/Dockerfile](docker/docker-compose-quickstart/Dockerfile)
- [docker/openmetadata-start.sh](docker/openmetadata-start.sh)
- [docs/streamable-logs.md](docs/streamable-logs.md)
- [ingestion/README.md](ingestion/README.md)
- [ingestion/sonar-project.properties](ingestion/sonar-project.properties)
- [ingestion/src/metadata/profiler/source/database/base/profiler_resolver.py](ingestion/src/metadata/profiler/source/database/base/profiler_resolver.py)
- [ingestion/src/metadata/profiler/source/profiler_source_interface.py](ingestion/src/metadata/profiler/source/profiler_source_interface.py)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/IngestionPipelineResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/Repository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/Repository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/automations/WorkflowResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/automations/WorkflowResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineMapper.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineMapper.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineResource.java)
- [openmetadata-service/src/main/resources/json/data/policy/IngestionBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/IngestionBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/LineageBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/LineageBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/ProfilerBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/ProfilerBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/QualityBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/QualityBotPolicy.json)
- [openmetadata-service/src/main/resources/json/data/policy/UsageBotPolicy.json](openmetadata-service/src/main/resources/json/data/policy/UsageBotPolicy.json)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/IngestionPipelineRepositoryTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/IngestionPipelineRepositoryTest.java)
- [openmetadata-spec/src/main/resources/json/schema/api/services/ingestionPipelines/createIngestionPipeline.json](openmetadata-spec/src/main/resources/json/schema/api/services/ingestionPipelines/createIngestionPipeline.json)
- [openmetadata-spec/src/main/resources/json/schema/entity/services/ingestionPipelines/ingestionPipeline.json](openmetadata-spec/src/main/resources/json/schema/entity/services/ingestionPipelines/ingestionPipeline.json)
- [openmetadata-spec/src/main/resources/json/schema/metadataIngestion/engine/nativeEngineConfig.json](openmetadata-spec/src/main/resources/json/schema/metadataIngestion/engine/nativeEngineConfig.json)
- [openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardBody/TestCaseFeed/TestCaseFeed.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/ActivityFeed/ActivityFeedCardV2/FeedCardBody/TestCaseFeed/TestCaseFeed.test.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.component.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.component.tsx)
- [openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.test.tsx](openmetadata-ui/src/main/resources/ui/src/components/Entity/EntityLineage/TestSuiteSummaryWidget/TestSuiteSummaryWidget.test.tsx)
- [scripts/check_prerequisites.sh](scripts/check_prerequisites.sh)
- [scripts/update_version.py](scripts/update_version.py)

</details>



The OpenMetadata Kubernetes Operator is a specialized controller designed to manage the lifecycle of ingestion jobs within a Kubernetes cluster. It introduces the `OMJob` Custom Resource Definition (CRD) to abstract the complexities of running metadata ingestion, profiling, and data quality workflows as native Kubernetes resources.

## Overview and Purpose

The Operator allows OpenMetadata to orchestrate ingestion pipelines without requiring a heavy dependency like Apache Airflow for all environments. It leverages the Kubernetes API to schedule pods, track execution status, and handle cleanups.

Key responsibilities include:
*   **CRD Management**: Defining and watching `OMJob` resources.
*   **Two-Stage Execution**: Managing a main ingestion pod and a mandatory exit handler pod for status reporting.
*   **State Synchronization**: Mapping Kubernetes Pod phases to OpenMetadata `PipelineStatus` phases.
*   **Integration**: Providing a backend for the `K8sPipelineClient` used by the OpenMetadata server.

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/k8s/K8sPipelineClient.java:1-50]()

## The OMJob Custom Resource

The `OMJob` CRD is the primary interface for the operator. It encapsulates the configuration required to run an ingestion framework container, including environment variables, secrets, and image specifications. The schema for `OMJob` is defined in `ingestionPipeline.json` and `createIngestionPipeline.json`.

### Execution Pattern: Main + Exit Handler
The operator implements a robust two-stage execution pattern to ensure that the status of a job is always reported back to the OpenMetadata server, even if the main ingestion process crashes or is OOM-killed.

1.  **Main Pod**: Runs the actual ingestion framework (Python) with the specific connector configuration.
2.  **Exit Handler Pod**: A lightweight container that triggers after the main pod completes. It captures the exit code and logs of the main pod and updates the OpenMetadata API.

### Logic Flow: Pipeline to Kubernetes
The following diagram illustrates how an Ingestion Pipeline request from the UI/API is transformed into Kubernetes resources via the Operator logic.

**Pipeline Deployment Sequence**
```mermaid
sequenceDiagram
    participant OM as "OpenMetadata Server"
    participant KPC as "K8sPipelineClient"
    participant K8s as "Kubernetes API"
    participant OP as "OMJobReconciler (Operator)"
    
    OM->>KPC: deployPipeline(IngestionPipeline)
    KPC->>K8s: Create/Update OMJob Resource
    K8s->>OP: Watch Event (New OMJob)
    OP->>K8s: Create Main Pod (Ingestion)
    OP->>K8s: Create Exit Handler Pod (Status Reporter)
    K8s-->>OP: Pod Phase Change (Running/Succeeded/Failed)
    OP->>OM: Update PipelineStatus via API
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/k8s/K8sPipelineClient.java:45-120](), [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java:115-117]()

## K8sPipelineClient Integration

The `K8sPipelineClient` is the Java implementation within the OpenMetadata service that communicates with the Kubernetes cluster. It is instantiated by the `PipelineServiceClientFactory` when the configuration specifies `kubernetes` as the pipeline service provider.

### Key Functions
*   **`deployPipeline`**: Translates the `IngestionPipeline` entity into an `OMJob` manifest. This involves setting up the container image, environment variables, and command arguments for the ingestion process [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/k8s/K8sPipelineClient.java:122-200]().
*   **`runPipeline`**: Triggers an immediate execution by creating a Kubernetes Job or updating the `OMJob` spec.
*   **`getPipelineStatus`**: Queries the Kubernetes API to retrieve the current state of the pods associated with a specific pipeline [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/k8s/K8sPipelineClient.java:202-240]().

### Mapping Code Entities to System Components
The following diagram bridges the high-level system names to the specific Java classes and Kubernetes resources.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Java Space (Service)"
        A["PipelineServiceClientInterface"] -- "implemented by" --> B["K8sPipelineClient"]
        B -- "uses" --> C["PipelineServiceClientConfiguration"]
        B -- "uses" --> D["OpenMetadataConnectionBuilder"]
    end

    subgraph "Kubernetes Space"
        E["OMJob (CRD)"]
        F["OMJobReconciler (Controller)"]
        G["Main Pod (Ingestion Container)"]
        H["Exit Handler Pod (Status Reporter Container)"]
    end

    B -- "creates/updates" --> E
    F -- "watches" --> E
    F -- "spawns" --> G
    F -- "spawns" --> H
    G -- "reports status to" --> OM["OpenMetadata Server"]
    H -- "reports status to" --> OM
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/k8s/K8sPipelineClient.java:1-100](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:98-98](), [openmetadata-service/src/main/java/org/openmetadata/service/resources/services/ingestionpipelines/IngestionPipelineResource.java:139-141]()

## Status Tracking and Phases

The Operator tracks the lifecycle of an ingestion task through several phases. These phases are synchronized with the OpenMetadata `PipelineStatus` entity. The `IngestionPipelineRepository` is responsible for managing and updating these statuses [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:140-143]().

| K8s Pod Phase | OM Pipeline Phase | Description |
| :--- | :--- | :--- |
| `Pending` | `Queued` | The pod is scheduled but hasn't started yet. |
| `Running` | `Running` | The ingestion framework is actively extracting metadata. |
| `Succeeded` | `Success` | The process finished with exit code 0. |
| `Failed` | `Failed` | The process crashed or returned a non-zero exit code. |
| `Unknown` | `Failed` | The operator lost track of the pod state. |

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/k8s/K8sPipelineClient.java:150-180](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/IngestionPipelineRepository.java:51-51]()

## Deployment via Helm

The Operator is typically deployed using the OpenMetadata Helm charts. It requires a ServiceAccount with sufficient RBAC permissions to:
1.  Watch and patch `OMJob` resources.
2.  Create, list, and delete `Pods`.
3.  Read `Secrets` and `ConfigMaps` for ingestion configuration.

### Configuration in `openmetadata.yaml`
To enable the Kubernetes Operator integration, the server must be configured to point to the Kubernetes API:

```yaml
pipelineServiceClientConfiguration:
  apiEndpoint: ${PIPELINE_SERVICE_CLIENT_ENDPOINT:-https://kubernetes.default.svc}
  metadataApiEndpoint: ${OPENMETADATA_API_ENDPOINT:-http://openmetadata-server:8585/api}
  parameters:
    additionalProperties:
      clusterName: ${K8S_CLUSTER_NAME:-default}
      namespace: ${K8S_NAMESPACE:-openmetadata}
```
The `pipelineServiceClientConfiguration` is processed by the `OpenMetadataApplicationConfig` [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java:46-46]() and used by the `PipelineServiceClientFactory` to create the appropriate client [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/PipelineServiceClientFactory.java:28-31]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java:46-46](), [openmetadata-service/src/main/java/org/openmetadata/service/clients/pipeline/PipelineServiceClientFactory.java:28-31]()

## Key Implementation Details

### Dependency Management
The operator relies on the `kubernetes-client` Java library to interact with the K8s API. This is managed in the service module's `pom.xml`.

Sources: [openmetadata-service/pom.xml:33-33]()

### Connection Building
When the operator spawns pods, it uses the `OpenMetadataConnectionBuilder` to inject the necessary environment variables into the pod spec, ensuring the ingestion container can authenticate back to the OpenMetadata API. This builder constructs the `OpenMetadataConnection` object, which contains details like the host, JWT token, and security configurations [openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataConnectionBuilder.java:30-30]().

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/util/OpenMetadataConnectionBuilder.java:1-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-openmetadata-test-environment/action.yml](.github/actions/setup-openmetadata-test-environment/action.yml)
- [.gitignore](.gitignore)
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
- [ingestion/.basedpyright/baseline.json](ingestion/.basedpyright/baseline.json)
- [ingestion/Dockerfile](ingestion/Dockerfile)
- [ingestion/Dockerfile.ci](ingestion/Dockerfile.ci)
- [ingestion/Makefile](ingestion/Makefile)
- [ingestion/airflow-constraints-3.2.1.txt](ingestion/airflow-constraints-3.2.1.txt)
- [ingestion/examples/sample_data/datasets/tables.json](ingestion/examples/sample_data/datasets/tables.json)
- [ingestion/ingestion_dependency.sh](ingestion/ingestion_dependency.sh)
- [ingestion/noxfile.py](ingestion/noxfile.py)
- [ingestion/operators/docker/Dockerfile](ingestion/operators/docker/Dockerfile)
- [ingestion/operators/docker/Dockerfile.ci](ingestion/operators/docker/Dockerfile.ci)
- [ingestion/pyproject.toml](ingestion/pyproject.toml)
- [ingestion/setup.py](ingestion/setup.py)
- [ingestion/src/airflow_provider_openmetadata/lineage/operator.py](ingestion/src/airflow_provider_openmetadata/lineage/operator.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/connection.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/metadata.py)
- [ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py](ingestion/src/metadata/ingestion/source/pipeline/airflow/utils.py)
- [ingestion/src/metadata/readers/dataframe/avro.py](ingestion/src/metadata/readers/dataframe/avro.py)
- [ingestion/src/metadata/readers/dataframe/mf4.py](ingestion/src/metadata/readers/dataframe/mf4.py)
- [ingestion/tests/unit/airflow/test_airflow_metadata.py](ingestion/tests/unit/airflow/test_airflow_metadata.py)
- [ingestion/tests/unit/test_mf4_reader.py](ingestion/tests/unit/test_mf4_reader.py)
- [ingestion/tests/unit/topology/pipeline/test_airflow.py](ingestion/tests/unit/topology/pipeline/test_airflow.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/ip.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py](openmetadata-airflow-apis/openmetadata_managed_apis/api/routes/run_automation.py)
- [openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py](openmetadata-airflow-apis/openmetadata_managed_apis/operations/deploy.py)
- [openmetadata-airflow-apis/pyproject.toml](openmetadata-airflow-apis/pyproject.toml)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DataProductResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/DatabaseServiceResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/GlossaryTermResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TableCertificationPropagationIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TagResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TeamResourceIT.java)
- [openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java](openmetadata-integration-tests/src/test/java/org/openmetadata/it/tests/TestCaseResourceIT.java)
- [openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java](openmetadata-service/src/main/java/org/openmetadata/csv/EntityCsv.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/Entity.java](openmetadata-service/src/main/java/org/openmetadata/service/Entity.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplication.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java](openmetadata-service/src/main/java/org/openmetadata/service/OpenMetadataApplicationConfig.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ClassificationRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DataProductRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseSchemaRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DatabaseServiceRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/DomainRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityDAO.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/FeedRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/LineageRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/ListFilter.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TagRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TeamRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestSuiteRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/EntityResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestCaseResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/dqtests/TestSuiteResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/feeds/FeedResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java](openmetadata-service/src/main/java/org/openmetadata/service/resources/search/SearchResource.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java](openmetadata-service/src/main/java/org/openmetadata/service/search/PropagationDescriptor.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchRepository.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/SearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/APIEndpointIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java](openmetadata-service/src/main/java/org/openmetadata/service/search/indexes/SearchIndex.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java](openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchSourceBuilderFactory.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/BedrockEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/DjlEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/EmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java](openmetadata-service/src/main/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClient.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/EntityUtil.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java](openmetadata-service/src/main/java/org/openmetadata/service/util/FullyQualifiedName.java)
- [openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java](openmetadata-service/src/main/java/org/openmetadata/service/util/LineageUtil.java)
- [openmetadata-service/src/main/resources/json/data/settings/searchSettings.json](openmetadata-service/src/main/resources/json/data/settings/searchSettings.json)
- [openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java](openmetadata-service/src/test/java/org/openmetadata/csv/EntityCsvTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/EntityRepositoryCertificationTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/ListFilterTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java](openmetadata-service/src/test/java/org/openmetadata/service/jdbi3/TestCaseRepositoryTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java](openmetadata-service/src/test/java/org/openmetadata/service/resources/teams/TeamResourceTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/SearchRepositoryBehaviorTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/indexes/SearchIndexTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/EmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/EmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/GoogleEmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClientTest.java](openmetadata-service/src/test/java/org/openmetadata/service/search/vector/client/OpenAIEmbeddingClientTest.java)
- [openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java](openmetadata-service/src/test/java/org/openmetadata/service/util/FullyQualifiedNameTest.java)
- [openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/adminOpsConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json](openmetadata-spec/src/main/resources/json/schema/configuration/elasticSearchConfiguration.json)
- [openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json](openmetadata-spec/src/main/resources/json/schema/configuration/searchSettings.json)
- [openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts](openmetadata-ui/src/main/resources/ui/playwright/e2e/Features/Glossary/GlossaryRelationsGraphPerf.spec.ts)
- [openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts](openmetadata-ui/src/main/resources/ui/playwright/utils/searchSettingUtils.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/adminOpsConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/elasticSearchConfiguration.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts](openmetadata-ui/src/main/resources/ui/src/generated/configuration/searchSettings.ts)
- [openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts](openmetadata-ui/src/main/resources/ui/src/generated/settings/settings.ts)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/de-de.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/de-de.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/he-he.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/he-he.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/nl-nl.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/nl-nl.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/pr-pr.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/pr-pr.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json)
- [openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json](openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json)

</details>



This page provides definitions and technical implementation details for codebase-specific terms, jargon, and domain concepts used throughout the OpenMetadata project. It serves as a reference for onboarding engineers to understand the vocabulary used across the backend, ingestion framework, and UI layers.

---

## Core Domain Entities

### Entity
The fundamental unit of metadata in OpenMetadata. Every data asset (Table, Dashboard, Pipeline) and governance concept (Glossary, Tag, Role) is an `Entity`.
- **Implementation**: Entities are defined as JSON Schemas and generated as Java classes. In the backend, they are managed by an `EntityRepository` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:141]().
- **Persistence**: Entities are stored in the `entity_extension` table as JSON blobs, while their relationships are stored in the `entity_relationship` table [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:291-300]().

### Fully Qualified Name (FQN)
A unique string identifier for an entity that encodes its hierarchy.
- **Structure**: For a table, it usually follows `serviceName.databaseName.schemaName.tableName`.
- **Logic**: Generated via `EntityInterfaceUtil.quoteName` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:28]().

### Glossary and GlossaryTerm
Governance entities used to define business concepts.
- **Glossary**: A collection of terms [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryRepository.java]().
- **GlossaryTerm**: Specific definitions that can be associated with data assets. They support hierarchical relationships (parent/child) [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java]().

**Entity Relationship Diagram: Governance to Assets**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Business Term" --> "Data Asset"
    end

    subgraph "Code Entity Space"
        GT["GlossaryTerm (Entity)"] -- "Relationship.GLOSSARY_TERM_TO_ASSET" --> T["Table (Entity)"]
        G["Glossary (Entity)"] -- "Relationship.CONTAINS" --> GT
        T -- "CollectionDAO.tableDAO()" --> DB["MySQL/PostgreSQL"]
    end

    GT -.-> |"defined in"| GTR["GlossaryTermRepository.java"]
    T -.-> |"defined in"| ER["EntityRepository.java"]
```
Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:17-20](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/GlossaryTermRepository.java](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java]()

---

## Backend Infrastructure

### CollectionDAO
The primary JDBI3 interface for database access. It contains nested interfaces (e.g., `TableDAO`, `EntityRelationshipDAO`) that map SQL queries to Java methods [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:50-62]().

### EntityRepository
The base class for all entity-specific CRUD logic. It handles:
- **Change Events**: Creating `ChangeDescription` objects for audit logs [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:77]().
- **Versioning**: Managing entity versions (e.g., `0.1` to `0.2`) when metadata changes [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:79-80]().
- **Relationships**: Using `EntityRelationshipDAO` to link entities [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:291]().

### SearchClient
An abstraction layer for search engine interactions.
- **Implementations**: `ElasticSearchClient` [openmetadata-service/src/main/java/org/openmetadata/service/search/elasticsearch/ElasticSearchClient.java:78]() and `OpenSearchClient` [openmetadata-service/src/main/java/org/openmetadata/service/search/opensearch/OpenSearchClient.java:82]().
- **Responsibility**: Indexing entities, performing complex aggregations, and building lineage graphs for the UI.

---

## Ingestion Framework

### Connector / Source
A Python module responsible for connecting to an external system (e.g., Snowflake, Tableau) and extracting metadata.
- **Base Class**: `Source` interface in the ingestion framework.
- **Database Logic**: Uses SQLAlchemy dialects to fetch metadata [ingestion/setup.py:167]().

### Profiler
A workflow that calculates data quality metrics (min, max, mean, null count) and runs data quality tests.
- **Metrics**: Computed via SQLAlchemy or Pandas [ingestion/setup.py:148]().
- **Test Case**: An entity representing a specific validation rule (e.g., `column_values_to_be_between`) [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java]().

---

## User Interface & Localization

### i18n (Internationalization)
The system used to provide multi-language support.
- **Structure**: Language files are stored as JSON in `openmetadata-ui/src/main/resources/ui/src/locale/languages/`.
- **Supported Languages**: Includes `en-us` [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json](), `fr-fr` [openmetadata-ui/src/main/resources/ui/src/locale/languages/fr-fr.json](), `zh-cn` [openmetadata-ui/src/main/resources/ui/src/locale/languages/zh-cn.json](), `es-es` [openmetadata-ui/src/main/resources/ui/src/locale/languages/es-es.json](), `ja-jp` [openmetadata-ui/src/main/resources/ui/src/locale/languages/ja-jp.json](), `pt-br` [openmetadata-ui/src/main/resources/ui/src/locale/languages/pt-br.json](), `ru-ru` [openmetadata-ui/src/main/resources/ui/src/locale/languages/ru-ru.json](), and others.

### Activity Feed
A real-time stream of changes and conversations related to data assets.
- **Logic**: Powered by `ChangeEvents` generated in the backend `EntityRepository` [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:18-24]().

---

## Native Applications

### App (NativeApplication)
Internal workflows packaged as "Apps" that run within the OpenMetadata ecosystem.
- **AppScheduler**: Uses Quartz to trigger app execution [openmetadata-service/src/main/java/org/openmetadata/service/apps/scheduler/AppScheduler.java]().
- **SearchIndexApp**: A native app responsible for reindexing data from the database into Elasticsearch/OpenSearch [openmetadata-service/src/main/java/org/openmetadata/service/apps/bundles/searchIndex/SearchIndexApp.java]().

**System Data Flow: Metadata Ingestion to Search**
```mermaid
sequenceDiagram
    participant S as External Source (Snowflake/Glue)
    participant I as Ingestion Framework (Python)
    participant API as OpenMetadata REST API (Java)
    participant DB as MySQL/PostgreSQL (JDBI3)
    participant E as Search Engine (ES/OS)

    I->>S: Fetch Metadata (SQLAlchemy)
    I->>API: POST /api/v1/tables
    API->>DB: CollectionDAO.tableDAO().insert()
    API->>E: SearchClient.updateEntity()
    E-->>API: Acknowledge Indexing
    API-->>I: 201 Created
```
Sources: [ingestion/setup.py:167](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:59](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](), [openmetadata-service/src/main/java/org/openmetadata/service/resources/databases/TableResource.java]()

---

## Summary Table of Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **DAO** | Data Access Object | Backend JDBI3 interfaces for SQL [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java]() |
| **FQN** | Fully Qualified Name | Unique entity identifier [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java:28]() |
| **ES / OS** | Elasticsearch / OpenSearch | Search and Indexing layer [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java]() |
| **JDBI** | Java Database Interface | Library used for SQL persistence [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java:47]() |
| **DQ** | Data Quality | Profiler and Test Case management [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/TestCaseRepository.java]() |
| **i18n** | Internationalization | Multi-language UI support [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json]() |

Sources: [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/CollectionDAO.java](), [openmetadata-service/src/main/java/org/openmetadata/service/jdbi3/EntityRepository.java](), [openmetadata-service/src/main/java/org/openmetadata/service/search/SearchClient.java](), [openmetadata-ui/src/main/resources/ui/src/locale/languages/en-us.json]()