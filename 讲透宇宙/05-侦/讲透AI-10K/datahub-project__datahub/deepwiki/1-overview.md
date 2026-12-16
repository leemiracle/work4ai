<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/actions.yml](.github/workflows/actions.yml)
- [.github/workflows/agent-context.yml](.github/workflows/agent-context.yml)
- [.github/workflows/close-stale-issues.yml](.github/workflows/close-stale-issues.yml)
- [.github/workflows/contributor-open-pr-comment.yml](.github/workflows/contributor-open-pr-comment.yml)
- [.github/workflows/quickstart-test.yml](.github/workflows/quickstart-test.yml)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [datahub-frontend/build.gradle](datahub-frontend/build.gradle)
- [datahub-frontend/play.gradle](datahub-frontend/play.gradle)
- [datahub-upgrade/build.gradle](datahub-upgrade/build.gradle)
- [docker/datahub-frontend/Dockerfile](docker/datahub-frontend/Dockerfile)
- [docker/datahub-gms/Dockerfile](docker/datahub-gms/Dockerfile)
- [docker/datahub-mae-consumer/Dockerfile](docker/datahub-mae-consumer/Dockerfile)
- [docker/datahub-mce-consumer/Dockerfile](docker/datahub-mce-consumer/Dockerfile)
- [docker/datahub-upgrade/Dockerfile](docker/datahub-upgrade/Dockerfile)
- [docker/mariadb/docker-compose.mariadb.yml](docker/mariadb/docker-compose.mariadb.yml)
- [docker/mysql/docker-compose.mysql.yml](docker/mysql/docker-compose.mysql.yml)
- [docker/quickstart/quickstart_version_mapping.yaml](docker/quickstart/quickstart_version_mapping.yaml)
- [docker/snippets/ingestion/constraints.txt](docker/snippets/ingestion/constraints.txt)
- [docs-website/static/img/logos/companies/adevinta.png](docs-website/static/img/logos/companies/adevinta.png)
- [docs-website/static/img/logos/companies/udemy.png](docs-website/static/img/logos/companies/udemy.png)
- [docs-website/static/img/logos/companies/wikimedia-foundation.png](docs-website/static/img/logos/companies/wikimedia-foundation.png)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/townhall-history.md](docs/townhall-history.md)
- [docs/townhalls.md](docs/townhalls.md)
- [metadata-events/mxe-schemas/build.gradle](metadata-events/mxe-schemas/build.gradle)
- [metadata-events/mxe-utils-avro/build.gradle](metadata-events/mxe-utils-avro/build.gradle)
- [metadata-ingestion-modules/airflow-plugin/build.gradle](metadata-ingestion-modules/airflow-plugin/build.gradle)
- [metadata-ingestion-modules/dagster-plugin/build.gradle](metadata-ingestion-modules/dagster-plugin/build.gradle)
- [metadata-ingestion-modules/gx-plugin/build.gradle](metadata-ingestion-modules/gx-plugin/build.gradle)
- [metadata-ingestion-modules/gx-plugin/setup.cfg](metadata-ingestion-modules/gx-plugin/setup.cfg)
- [metadata-ingestion-modules/prefect-plugin/build.gradle](metadata-ingestion-modules/prefect-plugin/build.gradle)
- [metadata-ingestion-modules/prefect-plugin/setup.cfg](metadata-ingestion-modules/prefect-plugin/setup.cfg)
- [metadata-ingestion/build.gradle](metadata-ingestion/build.gradle)
- [metadata-ingestion/cli-ingestion.md](metadata-ingestion/cli-ingestion.md)
- [metadata-ingestion/constraints.txt](metadata-ingestion/constraints.txt)
- [metadata-ingestion/datahub-skills.md](metadata-ingestion/datahub-skills.md)
- [metadata-ingestion/developing.md](metadata-ingestion/developing.md)
- [metadata-ingestion/docs/sources/sac/sac_post.md](metadata-ingestion/docs/sources/sac/sac_post.md)
- [metadata-ingestion/pyproject.toml](metadata-ingestion/pyproject.toml)
- [metadata-ingestion/setup.py](metadata-ingestion/setup.py)
- [metadata-ingestion/sink_overview.md](metadata-ingestion/sink_overview.md)
- [metadata-ingestion/src/datahub/cli/docker_check.py](metadata-ingestion/src/datahub/cli/docker_check.py)
- [metadata-ingestion/src/datahub/cli/docker_cli.py](metadata-ingestion/src/datahub/cli/docker_cli.py)
- [metadata-ingestion/src/datahub/cli/quickstart_versioning.py](metadata-ingestion/src/datahub/cli/quickstart_versioning.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac.py)
- [metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py](metadata-ingestion/src/datahub/ingestion/source/sac/sac_common.py)
- [metadata-ingestion/src/datahub/utilities/logging_manager.py](metadata-ingestion/src/datahub/utilities/logging_manager.py)
- [metadata-ingestion/tests/integration/sac/test_sac.py](metadata-ingestion/tests/integration/sac/test_sac.py)
- [metadata-ingestion/tests/unit/cli/docker/test_docker_cli.py](metadata-ingestion/tests/unit/cli/docker/test_docker_cli.py)
- [metadata-ingestion/tests/unit/cli/docker/test_quickstart_version_mapping.py](metadata-ingestion/tests/unit/cli/docker/test_quickstart_version_mapping.py)
- [metadata-ingestion/uv.lock](metadata-ingestion/uv.lock)
- [metadata-integration/java/acryl-spark-lineage/gradle.lockfile](metadata-integration/java/acryl-spark-lineage/gradle.lockfile)
- [metadata-integration/java/datahub-client/gradle.lockfile](metadata-integration/java/datahub-client/gradle.lockfile)
- [metadata-io/build.gradle](metadata-io/build.gradle)
- [metadata-jobs/common/build.gradle](metadata-jobs/common/build.gradle)
- [metadata-jobs/common/src/main/java/io/datahubproject/metadata/jobs/common/health/kafka/KafkaHealthIndicator.java](metadata-jobs/common/src/main/java/io/datahubproject/metadata/jobs/common/health/kafka/KafkaHealthIndicator.java)
- [metadata-jobs/mae-consumer-job/build.gradle](metadata-jobs/mae-consumer-job/build.gradle)
- [metadata-jobs/mae-consumer-job/src/test/java/com/linkedin/metadata/kafka/MaeConsumerApplicationTest.java](metadata-jobs/mae-consumer-job/src/test/java/com/linkedin/metadata/kafka/MaeConsumerApplicationTest.java)
- [metadata-jobs/mae-consumer/build.gradle](metadata-jobs/mae-consumer/build.gradle)
- [metadata-jobs/mce-consumer-job/build.gradle](metadata-jobs/mce-consumer-job/build.gradle)
- [metadata-jobs/mce-consumer/build.gradle](metadata-jobs/mce-consumer/build.gradle)
- [metadata-jobs/pe-consumer/build.gradle](metadata-jobs/pe-consumer/build.gradle)
- [metadata-service/factories/build.gradle](metadata-service/factories/build.gradle)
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



DataHub is an open-source data catalog built for the modern data stack. It provides a comprehensive platform for data discovery, metadata management, and data governance. This document offers a high-level overview of DataHub, its purpose, key components, and architecture.

## What is DataHub?

DataHub is the central nervous system for a modern data stack, designed to help organizations gain visibility and understanding of their data assets across complex ecosystems. It serves as a centralized metadata platform that:

- Collects metadata from various data sources (warehouses, BI tools, orchestrators) via a pluggable ingestion framework. [README.md:121-125]()
- Organizes and indexes metadata in Elasticsearch and Neo4j for high-performance search and lineage queries. [metadata-ingestion/src/datahub/cli/docker_check.py:32-37]()
- Provides a React-based web UI for data discovery, exploration, and governance. [datahub-frontend/play.gradle:17-17]()
- Tracks data lineage and relationships between assets at table and column level. [metadata-ingestion/setup.py:133-146]()
- Supports governance workflows through tags, ownership, glossary terms, and documentation. [metadata-models/build.gradle:1-50]()

The platform was originally developed at LinkedIn and later open-sourced. It is now maintained by the DataHub community with significant contributions from Acryl Data. [README.md:121-121]()

Sources: [README.md:121-125](), [datahub-frontend/play.gradle:17-17](), [metadata-ingestion/setup.py:133-146]()

## Core Architecture

DataHub follows a modular architecture with several key components spread across multiple Gradle subprojects. The backend is primarily Java/Spring Boot, while the frontend is React/TypeScript.

**High-level platform diagram (module names match repository directories):**

```mermaid
graph TD
    subgraph "datahub-web-react"
        WebApp["React App (Vite/Yarn)"]
    end

    subgraph "datahub-frontend (Play)"
        FrontendProxy["datahub-frontend\nPlay Framework proxy"]
    end

    subgraph "datahub-gms (metadata-service)"
        GMS["GeneralMetadataService\n(Spring Boot)"]
        EntityService["EntityService.java"]
        GraphQL["GmsGraphQLEngine.java"]
        OpenAPI["OpenAPI EntityController"]
    end

    subgraph "Event Consumers (metadata-jobs)"
        MAEConsumer["MAE Consumer\n(MaeConsumerApplication.java)"]
        MCEConsumer["MCE Consumer\n(MceConsumerApplication.java)"]
    end

    subgraph "Storage Layer"
        MySQL[("MySQL / PostgreSQL\n(Ebean ORM)")]
        ES[("Elasticsearch /\nOpenSearch")]
        Neo4j[("Neo4j (optional)")]
        Kafka[("Apache Kafka")]
    end

    subgraph "metadata-ingestion (Python)"
        CLI["datahub CLI\n(acryl-datahub)"]
        Pipeline["Pipeline.py\nSource -> Transformer -> Sink"]
        Emitter["DatahubRestEmitter.py /\nDatahubKafkaEmitter.py"]
    end

    WebApp --> FrontendProxy
    FrontendProxy --> GraphQL
    FrontendProxy --> OpenAPI
    GraphQL --> EntityService
    OpenAPI --> EntityService
    EntityService --> MySQL
    EntityService --> Kafka

    Kafka --> MAEConsumer
    Kafka --> MCEConsumer
    MAEConsumer --> ES
    MAEConsumer --> Neo4j
    MCEConsumer --> MySQL

    CLI --> Pipeline
    Pipeline --> Emitter
    Emitter -->|"REST /openapi/v2"| GMS
    Emitter -->|"MetadataChangeProposal topic"| Kafka
```

Sources: [build.gradle:9-34](), [datahub-frontend/play.gradle:16-55](), [metadata-ingestion/src/datahub/cli/docker_cli.py:42-44]()

### Key Components

| Component | Repository Path | Language | Role |
|---|---|---|---|
| `datahub-web-react` | `datahub-web-react/` | TypeScript/React | User interface and entity profile pages. |
| `datahub-frontend` | `datahub-frontend/` | Scala/Play | Proxy for GMS, handles OIDC/SSO. [datahub-frontend/play.gradle:45-55]() |
| `datahub-gms` | `metadata-service/war/` | Java/Spring Boot | Core metadata service (General Metadata Service). [metadata-service/war/build.gradle:1-50]() |
| `datahub-upgrade` | `datahub-upgrade/` | Java | Handles DB migrations and reindexing. [datahub-upgrade/build.gradle:138-148]() |
| `mae-consumer` | `metadata-jobs/mae-consumer/` | Java | Processes Metadata Audit Events to update search/graph. [metadata-jobs/mae-consumer/build.gradle:1-30]() |
| `mce-consumer` | `metadata-jobs/mce-consumer/` | Java | Processes Metadata Change Events for ingestion. [metadata-jobs/mce-consumer/build.gradle:1-30]() |
| `metadata-ingestion` | `metadata-ingestion/` | Python | CLI and framework for metadata extraction. [metadata-ingestion/setup.py:15-43]() |

Sources: [datahub-frontend/play.gradle:45-55](), [metadata-service/war/build.gradle:1-50](), [datahub-upgrade/build.gradle:138-148](), [metadata-ingestion/setup.py:15-43]()

## Metadata Ingestion Framework

DataHub includes a Python-based ingestion framework (`acryl-datahub`) following a modular pipeline architecture.

**Ingestion pipeline component diagram (mapping code entities to system roles):**

```mermaid
graph LR
    subgraph "datahub CLI (datahub/cli/)"
        ingest["'datahub ingest'\n(ingest_cli.py)"]
        docker["'datahub docker'\n(docker_cli.py)"]
    end

    subgraph "Pipeline Execution (datahub/ingestion/run/)"
        Pipeline["Pipeline.py"]
        Source["Source.py\n(Abstract Base)"]
        Transformer["Transformer.py"]
        Sink["Sink.py"]
    end

    subgraph "Source Connectors (datahub/ingestion/source/)"
        BigQuery["BigQueryV2Source.py"]
        Snowflake["SnowflakeV2Source.py"]
        Tableau["TableauSource.py"]
    end

    subgraph "Emitters (datahub/emitter/)"
        REST["DatahubRestEmitter.py"]
        Kafka["DatahubKafkaEmitter.py"]
    end

    ingest --> Pipeline
    Pipeline --> Source
    Pipeline --> Transformer
    Pipeline --> Sink
    Source -.-> BigQuery
    Source -.-> Snowflake
    Source -.-> Tableau
    Sink -.-> REST
    Sink -.-> Kafka
```

The framework supports over 80 production-grade connectors. [README.md:134-134]() Connectors are declared as optional dependencies in `setup.py`. [metadata-ingestion/setup.py:156-250]()

Sources: [metadata-ingestion/src/datahub/cli/docker_cli.py:42-42](), [metadata-ingestion/setup.py:156-250](), [README.md:134-134]()

## Metadata Model

DataHub uses an **Entity-Aspect** model. Entities (like Datasets) are composed of multiple Aspects (like SchemaMetadata).

- **URNs**: Unique identifiers for every entity (e.g., `urn:li:dataset:...`).
- **Aspects**: Versioned metadata units defined in Pegasus Data Language (PDL).
- **Entity Registry**: The `entity-registry.yml` file defines which aspects are associated with which entities. [metadata-service/war/Dockerfile:27-27]()

**Metadata Model Hierarchy:**

```mermaid
graph TD
    subgraph "Entity Types (entity-registry.yml)"
        Dataset["Dataset Entity"]
        Dashboard["Dashboard Entity"]
        User["CorpUser Entity"]
    end

    subgraph "Aspects (PDL/Avro)"
        Schema["SchemaMetadata.pdl"]
        Ownership["Ownership.pdl"]
        Tags["GlobalTags.pdl"]
        Profile["DatasetProfile.pdl\n(Timeseries)"]
    end

    Dataset --> Schema
    Dataset --> Ownership
    Dataset --> Tags
    Dataset --> Profile
    Dashboard --> Ownership
    Dashboard --> Tags
    User --> Ownership
```

Sources: [metadata-service/war/Dockerfile:27-27](), [metadata-ingestion/build.gradle:138-156]()

## Deployment and Operations

DataHub is containerized and typically deployed via Docker Compose or Kubernetes.

- **Quickstart**: The `datahub docker quickstart` command provides a one-line setup for local evaluation. [docs/quickstart.md:81-81]()
- **Health Checks**: GMS provides a health endpoint at `/:base_path/health`. [docker/datahub-gms/Dockerfile:54-54]()
- **Upgrades**: The `datahub-upgrade` service handles automated system updates, including Elasticsearch reindexing and schema migrations. [datahub-upgrade/build.gradle:142-148]()

Sources: [docs/quickstart.md:81-81](), [docker/datahub-gms/Dockerfile:54-54](), [datahub-upgrade/build.gradle:142-148]()

## Community and Resources

- **Documentation**: [docs.datahub.com](https://docs.datahub.com)
- **Slack**: Join the community at [datahub.com/slack](https://datahub.com/slack). [README.md:45-47]()
- **GitHub**: [datahub-project/datahub](https://github.com/datahub-project/datahub)
- **License**: Apache 2.0. [README.md:60-62]()

Sources: [README.md:45-47](), [README.md:60-62]()

---

