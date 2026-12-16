<!-- source: DeepWiki mcp.deepwiki.com · repo open-metadata/OpenMetadata · page 1 Overview · fetched 2026-11-19 -->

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

