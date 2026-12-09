# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [api/README.md](api/README.md)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [servers/quarkus-server/README.md](servers/quarkus-server/README.md)
- [site/docs/blog/index.md](site/docs/blog/index.md)
- [site/docs/community.md](site/docs/community.md)
- [site/docs/develop/rest.md](site/docs/develop/rest.md)
- [site/docs/downloads/index.md](site/docs/downloads/index.md)
- [site/docs/guides/index.md](site/docs/guides/index.md)
- [site/docs/guides/introduction.md](site/docs/guides/introduction.md)
- [site/docs/guides/keycloak.md](site/docs/guides/keycloak.md)
- [site/docs/guides/spark-s3.md](site/docs/guides/spark-s3.md)
- [site/docs/guides/try-nessie.md](site/docs/guides/try-nessie.md)
- [site/docs/guides/ui.md](site/docs/guides/ui.md)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/img/nessie-banner-black.png](site/docs/img/nessie-banner-black.png)
- [site/docs/img/nessie-banner-blue.png](site/docs/img/nessie-banner-blue.png)
- [site/docs/img/nessie-git.png](site/docs/img/nessie-git.png)
- [site/docs/img/nessie-gnarly.png](site/docs/img/nessie-gnarly.png)
- [site/docs/img/nessie-look-left.png](site/docs/img/nessie-look-left.png)
- [site/docs/img/nessie-look-right.png](site/docs/img/nessie-look-right.png)
- [site/docs/img/nessie-look.png](site/docs/img/nessie-look.png)
- [site/docs/img/nessie-smile.png](site/docs/img/nessie-smile.png)
- [site/docs/img/uidemo.gif](site/docs/img/uidemo.gif)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/in-dev/configuration.md](site/in-dev/configuration.md)
- [site/in-dev/index-release.md](site/in-dev/index-release.md)
- [site/in-dev/index.md](site/in-dev/index.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [site/overrides/home.html](site/overrides/home.html)
- [site/overrides/main2.html](site/overrides/main2.html)
- [site/overrides/partials/footer.html](site/overrides/partials/footer.html)
- [site/requirements.txt](site/requirements.txt)
- [tools/content-generator/README.md](tools/content-generator/README.md)
- [version.txt](version.txt)

</details>



Project Nessie is a transactional catalog for data lakes that provides Git-like versioning semantics. This overview document explains the fundamental architecture, components, and design principles of Nessie to help developers and users understand the system.

For detailed configuration information, see the [Configuration page](#3.3), and for deployment options, refer to the [Deployment Guide](#3).

## Purpose and Scope

Project Nessie enables version control for data lakes, allowing you to:
- Manage multiple versions of your data using Git-like branches and tags
- Perform cross-table transactions with ACID guarantees
- Time travel to access historical versions of data
- Integrate with various data processing frameworks including Apache Spark, Flink, and Trino

Nessie primarily works with Apache Iceberg tables and views, providing a transactional layer that adds versioning capabilities while leveraging Iceberg's existing features.

Sources: `README.md`, `site/docs/guides/index.md`, `site/docs/guides/introduction.md`

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "Client Interfaces"
        CLI["CLI & REPL"]
        REST["REST API"]
        ICEBERG["Iceberg REST"]
        JAVA["Java Client"]
        SPARK["Spark Integration"]
    end

    subgraph "Nessie Server"
        direction TB
        API["REST API Layer"]
        IREST["Iceberg REST API"]
        API --> VS["Version Store"]
        IREST --> CS["Catalog Service"]
        API --> AUTH["Authentication/Authorization"]
        API --> EVENTS["Events System"]
        CS --> VS
    end

    subgraph "Storage"
        VS --> SB["Storage Backends"]
        CS --> OS["Object Storage"]
        
        SB --> MEM["In-Memory"]
        SB --> ROCKS["RocksDB"]
        SB --> DB["JDBC/MongoDB/DynamoDB/etc."]
        
        OS --> S3["Amazon S3"]
        OS --> GCS["Google Cloud Storage"]
        OS --> ADLS["Azure Data Lake Storage"]
    end

    CLI --> API
    REST --> API
    ICEBERG --> IREST
    JAVA --> API
    SPARK --> API
    SPARK --> ICEBERG
```

Nessie's architecture follows a layered design:
1. **Client Interfaces** - Various ways to interact with Nessie, including CLI, REST API, Java Client, and data processing framework integrations
2. **Nessie Server** - Core server components handling version control, authentication, and data management
3. **Storage Layer** - Pluggable backends for storing metadata and pointers to actual data files

Sources: Diagrams provided in the original instructions, `README.md`, `helm/nessie/README.md`

## Core Components

### Version Control System

The version control system is the heart of Nessie, providing Git-like semantics for data lakes.

```mermaid
flowchart LR
    subgraph "Version Control Core"
        direction TB
        REF["References<br>(Branches & Tags)"] --> COMMIT["Commits"]
        COMMIT --> CONTENTS["Contents"]
        
        CONTENTS --> KEYS["Content Keys"]
        CONTENTS --> VALUES["Content Values"]
        
        OPS["Operations"] --> PUT["Put"]
        OPS["Operations"] --> DEL["Delete"]
        OPS["Operations"] --> MERGE["Merge"]
        OPS["Operations"] --> TRANSPLANT["Transplant"]
        
        CONF["Conflict Resolution"] --> MERGEBEHAV["Merge Behavior"]
    end
```

Key version control concepts:
- **Reference** - A pointer to a specific commit (either a branch or tag)
- **Commit** - A consistent snapshot of the repository at a point in time
- **Content** - The actual data objects being versioned (tables, views, etc.)
- **Content Key** - Unique identifier for a content object
- **Operations** - Actions performed on the repository (put, delete, merge, transplant)

Sources: Diagrams provided in the original instructions, `site/docs/guides/introduction.md`, `api/README.md`

### Storage Backends

Nessie uses a pluggable storage system for the version store, supporting multiple backends:

| Backend Type | Description | Production Ready | Notes |
|--------------|-------------|------------------|-------|
| `IN_MEMORY` | In-memory storage | No | For development and testing only |
| `ROCKSDB` | RocksDB-based storage | Yes | Single node only |
| `BIGTABLE` | Google BigTable | Yes | |
| `MONGODB2` | MongoDB storage | Yes | Replaces deprecated `MONGODB` |
| `DYNAMODB` | Amazon DynamoDB | Beta | Not recommended for Nessie Catalog due to row-size limits |
| `JDBC2` | JDBC-based storage (PostgreSQL, MariaDB, etc.) | Yes | Replaces deprecated `JDBC` |
| `CASSANDRA2` | Apache Cassandra | Yes | Replaces deprecated `CASSANDRA` |

Each backend offers different trade-offs in terms of scalability, performance, and operational complexity.

Sources: `site/in-dev/configuration.md`, Diagrams provided in the original instructions

### Authentication and Authorization

```mermaid
sequenceDiagram
    participant Client
    participant NessieAPI as "Nessie API"
    participant Auth as "Auth Layer"
    participant OIDC as "OIDC Provider"
    participant VersionStore

    Client->>OIDC: 1. Request token
    OIDC-->>Client: 2. Return token
    Client->>NessieAPI: 3. API request with bearer token
    NessieAPI->>Auth: 4. Validate token
    Auth->>OIDC: 5. Verify token (if needed)
    OIDC-->>Auth: 6. Token validation result
    
    alt Valid Token
        Auth->>Auth: 7. Apply authorization rules based on CEL expressions
        alt Authorized
            Auth-->>NessieAPI: 8. Access granted
            NessieAPI->>VersionStore: 9. Execute operation
            VersionStore-->>NessieAPI: 10. Operation result
            NessieAPI-->>Client: 11. Success response
        else Not Authorized
            Auth-->>NessieAPI: 8. Access denied
            NessieAPI-->>Client: 9. 403 Forbidden
        end
    else Invalid Token
        Auth-->>NessieAPI: 7. Authentication failed
        NessieAPI-->>Client: 8. 401 Unauthorized
    end
```

Nessie supports:
- **Authentication** via OpenID Connect (OIDC)
- **Authorization** using Common Expression Language (CEL) rules
- **Anonymous access** when authentication is disabled

Authentication can be enabled by setting:
```
nessie.server.authentication.enabled=true
quarkus.oidc.auth-server-url=<OpenID Server URL>
quarkus.oidc.client-id=<Client ID>
```

Sources: Diagrams provided in the original instructions, `README.md`, `site/docs/guides/keycloak.md`

### Catalog Service and Object Storage

The Catalog Service is responsible for managing the actual data files that make up tables and views. Nessie doesn't store the data itself but maintains references to data files in object storage systems.

```mermaid
flowchart TD
    subgraph "Catalog Service"
        ICREST["Iceberg REST API"]
        CATALOG["Catalog Service"]
        ICREST --> CATALOG
    end

    subgraph "Object Storage Integration"
        CATALOG --> S3["S3 Integration"]
        CATALOG --> GCS["GCS Integration"]
        CATALOG --> ADLS["ADLS Integration"]
        
        S3 --> SIGN["Request Signing"]
        S3 --> ASSUME["Assume Role"]
        S3 --> VEND["Vended Credentials"]
        
        GCS --> GCRED["GCS Credentials"]
        
        ADLS --> AZCRED["Azure Credentials"]
    end

    subgraph "Storage Providers"
        S3 --> S3STORE["Amazon S3"]
        GCS --> GCSSTORE["Google Cloud Storage"]
        ADLS --> ADLSSTORE["Azure Data Lake Storage"]
    end
```

The Catalog Service:
- Integrates with Iceberg REST API to expose table management capabilities
- Manages connections to object storage systems
- Handles credential management for object storage access
- Supports different authentication mechanisms for each storage provider

Sources: Diagrams provided in the original instructions, `site/in-dev/configuration.md`, `helm/nessie/README.md`

## Client Interfaces

Nessie provides multiple ways to interact with the system:

### REST APIs

Nessie exposes two primary REST APIs:
1. **Nessie API** - Native API for version control operations
2. **Iceberg REST API** - API for Iceberg table management integrated with Nessie's version control

The REST APIs are documented in OpenAPI format and available at `/nessie-openapi/openapi.yaml` when running the server.

Sources: `api/README.md`, `site/docs/develop/rest.md`

### Command Line Interface (CLI)

Nessie provides a Java-based CLI and REPL that offers SQL-like syntax for interacting with Nessie repositories. The CLI supports:
- Repository browsing
- Branch and tag management
- Content operations
- Built-in help, auto-completion, and syntax highlighting

Sources: `site/docs/downloads/index.md`, `CHANGELOG.md`

### Client SDK Integrations

Nessie integrates with various data processing frameworks:

| Framework | Description | Compatibility |
|-----------|-------------|---------------|
| Apache Spark | Integration via Spark extensions and Iceberg | Spark 3.3+, Scala 2.12/2.13 |
| Apache Flink | Integration via Iceberg | Flink 1.16+ |
| Trino | Integration via Iceberg | Trino 419+ |

Sources: `README.md`, `site/docs/iceberg/iceberg.md`, `site/docs/iceberg/trino.md`

## Deployment Options

Nessie can be deployed in several ways:

### Docker Images

```bash
docker pull ghcr.io/projectnessie/nessie
docker run -p 19120:19120 ghcr.io/projectnessie/nessie
```

Note: Nessie docker images are available from both GitHub Container Registry (ghcr.io) and Quay.io.

Sources: `README.md`, `site/docs/downloads/index.md`

### Kubernetes with Helm

```bash
helm repo add nessie https://charts.projectnessie.org/
helm repo update
helm install --namespace nessie-ns nessie nessie-helm/nessie
```

The Helm chart provides extensive configuration options for all aspects of Nessie.

Sources: `helm/nessie/README.md`, `site/docs/downloads/index.md`

### Standalone JAR

```bash
java -jar nessie-quarkus-runner.jar
```

This approach is useful for development or simple deployments.

Sources: `README.md`, `site/docs/downloads/index.md`

## Additional Tools

Nessie includes several additional tools for management and maintenance:

### Garbage Collection Tool

The GC tool helps manage data files in object storage, identifying and optionally removing files that are no longer referenced by any live Nessie commit.

Sources: `site/docs/downloads/index.md`, `CHANGELOG.md`

### Server Admin Tool

The Server Admin Tool provides functionality for repository management:
- Import/export of repositories
- Repository migration between storage backends
- Repository cleanup and maintenance operations

Sources: `site/docs/downloads/index.md`, `CHANGELOG.md`

## Summary

Project Nessie provides a robust transactional catalog for data lakes with Git-like versioning semantics. Its modular architecture supports various deployment options, storage backends, and client integrations, making it a versatile solution for data versioning and management.

Key differentiators of Nessie include:
- Git-inspired version control for data lakes
- Cross-table transactions and consistent views
- Integration with modern data processing frameworks
- Cloud-native design with support for various object storage systems
- Pluggable storage backend for metadata management
- Comprehensive security model with OIDC integration

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/NESSIE-SPEC-2-0.md](api/NESSIE-SPEC-2-0.md)
- [api/model/src/main/java/org/projectnessie/error/ReferenceConflicts.java](api/model/src/main/java/org/projectnessie/error/ReferenceConflicts.java)
- [bom/build.gradle.kts](bom/build.gradle.kts)
- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [events/ri/build.gradle.kts](events/ri/build.gradle.kts)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/NatsJsonEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/NatsJsonEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/ViewAwareJsonPayloadMapper.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/ViewAwareJsonPayloadMapper.java)
- [events/ri/src/main/resources/application.properties](events/ri/src/main/resources/application.properties)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/AbstractMessagingEventSubscriberTests.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/AbstractMessagingEventSubscriberTests.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/avro/TestKafkaAvroEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/avro/TestKafkaAvroEventSubscriber.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/json/TestKafkaJsonEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/json/TestKafkaJsonEventSubscriber.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java)
- [gradle/projects.main.properties](gradle/projects.main.properties)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [nessie-iceberg/settings.gradle.kts](nessie-iceberg/settings.gradle.kts)
- [servers/quarkus-common/build.gradle.kts](servers/quarkus-common/build.gradle.kts)
- [servers/quarkus-secrets/build.gradle.kts](servers/quarkus-secrets/build.gradle.kts)
- [servers/quarkus-server/build.gradle.kts](servers/quarkus-server/build.gradle.kts)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)
- [servers/quarkus-tests/build.gradle.kts](servers/quarkus-tests/build.gradle.kts)
- [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java)
- [settings.gradle.kts](settings.gradle.kts)
- [tools/server-admin/build.gradle.kts](tools/server-admin/build.gradle.kts)
- [tools/server-admin/src/main/resources/application.properties](tools/server-admin/src/main/resources/application.properties)
- [versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceAlreadyExistsException.java](versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceAlreadyExistsException.java)
- [versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceConflictException.java](versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceConflictException.java)
- [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java](versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java)
- [versioned/storage/common-tests/src/main/java/org/projectnessie/versioned/storage/commontests/AbstractCommitLogicTests.java](versioned/storage/common-tests/src/main/java/org/projectnessie/versioned/storage/commontests/AbstractCommitLogicTests.java)
- [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java](versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java)
- [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java](versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java)
- [versioned/storage/common/src/test/java/org/projectnessie/versioned/storage/common/logic/TestCommitConflicts.java](versioned/storage/common/src/test/java/org/projectnessie/versioned/storage/common/logic/TestCommitConflicts.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Merge.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Merge.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeBehaviors.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeBehaviors.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeSquashImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeSquashImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/RefMapping.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/RefMapping.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Transplant.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Transplant.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/TransplantIndividualImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/TransplantIndividualImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java)
- [versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestRefMapping.java](versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestRefMapping.java)
- [versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestVersionStoreImpl.java](versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestVersionStoreImpl.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractAssign.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractAssign.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommitLog.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommitLog.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractContents.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractContents.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractDiff.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractDiff.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractEntries.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractEntries.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNestedVersionStore.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNestedVersionStore.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferenceNotFound.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferenceNotFound.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferences.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferences.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java)

</details>



This document provides a comprehensive overview of Project Nessie's architecture, explaining how its major components interact to provide Git-like versioning semantics for data lakes. It covers the core architectural components, storage backends, and integration points that form Nessie's distributed system architecture.

For specific information about individual components, please refer to the dedicated pages: [Version Control System](#2.1), [Storage Backends](#2.2), [Catalog Service](#2.3), [Events System](#2.4), and [Authentication & Authorization](#2.5).

## High-Level Architecture

The following diagram illustrates the high-level architecture of Project Nessie:

```mermaid
flowchart TD
    subgraph "Client Layer"
        CLI["CLI Client"]
        JavaClient["Java Client"]
        SparkExt["Spark Extensions"]
        IcebergCatalog["Iceberg API Catalog"]
        PythonClient["Python Client"]
    end
    
    subgraph "API Layer"
        RESTLayer["REST API Layer"]
        RESTLayer --> TreeAPI["TreeApiImpl"]
        RESTLayer --> CatalogAPI["Catalog API"]
    end
    
    subgraph "Core Services"
        TreeAPI --> VersionStore["VersionStore"]
        CatalogAPI --> CatalogService["Catalog Service"]
        
        AuthLayer["Authentication & Authorization"]
        RESTLayer <--> AuthLayer
        
        EventsSystem["Events System"]
        VersionStore --> EventsSystem
    end
    
    subgraph "Storage Layer"
        VersionStore --> CommitLogic["CommitLogic"]
        CommitLogic --> Storage["Storage Backend"]
        
        Storage --> InMemory["In-Memory"]
        Storage --> RocksDB["RocksDB"]
        Storage --> JDBC2["JDBC/PostgreSQL"]
        Storage --> MongoDB2["MongoDB"]
        Storage --> DynamoDB2["DynamoDB"]
        Storage --> Cassandra2["Cassandra"]
        Storage --> BigTable["BigTable"]
        
        CatalogService --> ObjectStorage["Object Storage"]
        ObjectStorage --> S3["S3"]
        ObjectStorage --> GCS["GCS"]
        ObjectStorage --> ADLS["ADLS"]
    end
    
    EventsSystem --> Kafka["Kafka/NATS"]
    
    CLI --> RESTLayer
    JavaClient --> RESTLayer
    SparkExt --> RESTLayer
    IcebergCatalog --> RESTLayer
    PythonClient --> RESTLayer
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:1-500](), [settings.gradle.kts:1-234](), [servers/quarkus-server/build.gradle.kts:1-314](), [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:1-146]()

## Core Components

### Version Control System Architecture

The Version Control System is the core of Nessie, providing Git-like versioning semantics for data lake assets:

```mermaid
flowchart TB
    subgraph "Version Control Model"
        References["References<br>(Branches & Tags)"]
        Commits["Commits"]
        Contents["Contents"]
        
        References --> Commits
        Commits --> Contents
        
        Operations["Operations"]
        Operations -->|"Apply"| Commits
        Operations --> Put["Put"]
        Operations --> Delete["Delete"]
        Operations --> Unchanged["Unchanged"]
        
        Contents --> ContentKeys["Content Keys"]
        Contents --> ContentValues["Content Values"]
        
        CommonAncestor["Common Ancestor"]
        
        Merge["Merge"] -->|"Creates"| MergeCommit["Merge Commit"]
        Transplant["Transplant"] -->|"Creates"| TransplantCommit["Transplant Commit"]
        
        ConflictResolution["Conflict Resolution"]
        MergeBehavior["Merge Behaviors<br>(NORMAL, DROP, FORCE)"]
        ConflictResolution --> MergeBehavior
    end
```

Sources: [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:1-399](), [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java:1-120](), [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java:1-115]()

### VersionStore Implementation

The VersionStore is the central interface for all version control operations. It uses a pluggable backend storage system and provides these key operations:

```mermaid
flowchart LR
    subgraph "VersionStore Interface"
        direction TB
        
        CreateRef["create(ref, hash)"]
        AssignRef["assign(ref, expectedHash, targetHash)"]
        DeleteRef["delete(ref, hash)"]
        
        CommitOp["commit(branch, referenceHash, metadata, operations)"]
        MergeOp["merge(MergeOp)"]
        TransplantOp["transplant(TransplantOp)"]
        
        GetValues["getValues(ref, keys, withValue)"]
        GetKeys["getKeys(ref, pagingToken, withContent)"]
        GetCommits["getCommits(ref, fetchAdditionalInfo)"]
        GetDiff["getDiffs(fromRef, toRef, pagingToken)"]
    end
    
    subgraph "VersionStoreImpl"
        CommitImpl["CommitImpl"]
        MergeImpl["MergeImpl"]
        TransplantImpl["TransplantImpl"]
        ContentMapping["ContentMapping"]
        RefMapping["RefMapping"]
    end
    
    subgraph "Storage Logic"
        CommitLogic["CommitLogic"]
        IndexesLogic["IndexesLogic"]
        ReferenceLogic["ReferenceLogic"]
        RepositoryLogic["RepositoryLogic"]
    end
    
    CommitOp --> CommitImpl
    MergeOp --> MergeImpl
    TransplantOp --> TransplantImpl
    
    CommitImpl --> CommitLogic
    MergeImpl --> CommitLogic
    TransplantImpl --> CommitLogic
    
    CommitLogic --> Persist["Persist Interface"]
    IndexesLogic --> Persist
    ReferenceLogic --> Persist
    RepositoryLogic --> Persist
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java:1-249](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:1-155](), [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java:1-109]()

### Storage Backend Architecture

Nessie supports multiple storage backends through a pluggable architecture:

```mermaid
flowchart TB
    subgraph "Persist Interface"
        PutObj["putObj(Obj)"]
        GetObj["getObj(ObjId, ObjType)"]
        DeleteObj["deleteObj(ObjId)"]
        
        PutReference["putReference(Reference, expected)"]
        GetReference["getReference(name)"]
        DeleteReference["deleteReference(name, expected)"]
        
        ListReferences["listReferences(prefix)"]
        ListObjIds["listObjIds(objType)"]
    end
    
    subgraph "Storage Implementations"
        InMemory["InMemoryPersist"]
        RocksDB["RocksDBPersist"]
        JDBC["JDBCPersist"]
        JDBC2["JDBC2Persist"]
        MongoDB["MongoDBPersist"]
        MongoDB2["MongoDB2Persist"]
        DynamoDB["DynamoDBPersist"]
        DynamoDB2["DynamoDB2Persist"]
        Cassandra["CassandraPersist"]
        Cassandra2["Cassandra2Persist"]
        BigTable["BigTablePersist"]
    end
    
    subgraph "Storage Objects"
        CommitObj["CommitObj"]
        ContentValueObj["ContentValueObj"]
        IndexStripe["IndexStripe"]
        UniqueIdObj["UniqueIdObj"]
    end
    
    Persist["Persist Interface"] --> InMemory
    Persist --> RocksDB
    Persist --> JDBC
    Persist --> JDBC2
    Persist --> MongoDB
    Persist --> MongoDB2
    Persist --> DynamoDB
    Persist --> DynamoDB2
    Persist --> Cassandra
    Persist --> Cassandra2
    Persist --> BigTable
```

Sources: [servers/quarkus-common/build.gradle.kts:1-105](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java:1-125](), [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java:1-20]()

### Catalog Service Architecture

The Catalog Service connects Nessie's version control with cloud object storage systems:

```mermaid
flowchart TB
    subgraph "Catalog Service"
        CatalogService["CatalogService"]
        
        CatalogService --> Warehouses["Warehouses"]
        Warehouses --> Warehouse1["Warehouse 1"]
        Warehouses --> Warehouse2["Warehouse 2"]
        
        CatalogService --> SecretsManager["Secrets Manager"]
        SecretsManager --> Vault["HashiCorp Vault"]
        SecretsManager --> AWSSecrets["AWS Secrets Manager"]
        SecretsManager --> GCPSecrets["GCP Secret Manager"]
        SecretsManager --> AzureKeyVault["Azure Key Vault"]
        
        CatalogService --> ObjectStoreService["Object Store Service"]
    end
    
    subgraph "Object Store Implementations"
        S3Service["S3 Service"]
        GCSService["GCS Service"]
        ADLSService["ADLS Service"]
        
        ObjectStoreService --> S3Service
        ObjectStoreService --> GCSService
        ObjectStoreService --> ADLSService
    end
    
    subgraph "Iceberg Integration"
        IcebergFormat["Iceberg Format"]
        IcebergConfig["Iceberg Configuration"]
        
        CatalogService --> IcebergFormat
        CatalogService --> IcebergConfig
    end
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:67-133](), [bom/build.gradle.kts:120-138]()

### Events System Architecture

The Events System provides asynchronous processing capabilities:

```mermaid
flowchart LR
    subgraph "Events System"
        EventsAPI["Events API"]
        EventsSPI["Events SPI"]
        EventsService["Events Service"]
        EventsQuarkus["Events Quarkus Integration"]
        EventsRI["Reference Implementation"]
        
        EventsAPI --> EventsSPI
        EventsSPI --> EventsService
        EventsService --> EventsQuarkus
        EventsQuarkus --> EventsRI
    end
    
    subgraph "Event Producers"
        VersionStore["VersionStore"] -->|"Generates Events"| EventsService
    end
    
    subgraph "Event Serialization"
        JSONSerializer["JSON Serializer"]
        AvroSerializer["Avro Serializer"]
        
        EventsRI --> JSONSerializer
        EventsRI --> AvroSerializer
    end
    
    subgraph "Messaging Transports"
        KafkaTransport["Kafka Transport"]
        NATSTransport["NATS Transport"]
        
        EventsRI --> KafkaTransport
        EventsRI --> NATSTransport
    end
    
    subgraph "Event Consumers"
        ExternalConsumers["External Consumers"]
        
        KafkaTransport --> ExternalConsumers
        NATSTransport --> ExternalConsumers
    end
```

Sources: [events/ri/build.gradle.kts:1-86](), [events/ri/src/main/resources/application.properties:1-50](), [events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java:1-20]()

## Server Architecture

Nessie is implemented as a Quarkus-based server with a modular architecture:

```mermaid
flowchart TB
    subgraph "Nessie Quarkus Server"
        REST["REST Layer"]
        TreeService["Tree Service"]
        CatalogService["Catalog Service"]
        Auth["Authentication & Authorization"]
        Config["Configuration Service"]
        Metrics["Metrics & Telemetry"]
    end
    
    subgraph "Core Libraries"
        VersionStore["Version Store"]
        VersionedStorage["Versioned Storage"]
        CatalogAPI["Catalog API"]
        EventsAPI["Events API"]
        Model["Data Model"]
    end
    
    subgraph "Framework Integration"
        Quarkus["Quarkus"]
        OpenTelemetry["OpenTelemetry"]
        OIDC["OpenID Connect"]
        Micrometer["Micrometer"]
    end
    
    REST --> TreeService
    REST --> CatalogService
    REST --> Auth
    
    TreeService --> VersionStore
    CatalogService --> CatalogAPI
    
    VersionStore --> VersionedStorage
    
    Auth --> OIDC
    Metrics --> OpenTelemetry
    Metrics --> Micrometer
    
    Quarkus --> REST
```

Sources: [servers/quarkus-server/build.gradle.kts:1-314](), [servers/quarkus-server/src/main/resources/application.properties:1-500]()

## Security Architecture

The authentication and authorization flow in Nessie:

```mermaid
sequenceDiagram
    participant Client
    participant NessieAPI as "Nessie API"
    participant Auth as "Authorization Layer"
    participant OIDC as "OIDC Provider"
    participant TreeService as "Tree Service"
    participant VersionStore as "Version Store"
    
    Client->>OIDC: 1. Request token
    OIDC-->>Client: 2. Return token
    Client->>NessieAPI: 3. API request with bearer token
    NessieAPI->>Auth: 4. Validate token
    Auth->>OIDC: 5. Verify token (if needed)
    OIDC-->>Auth: 6. Token validation result
    
    alt Valid Token
        Auth->>Auth: 7. Apply authorization rules<br>using CEL expressions
        alt Authorized
            Auth-->>NessieAPI: 8. Access granted
            NessieAPI->>TreeService: 9. Execute operation
            TreeService->>VersionStore: 10. Perform operation
            VersionStore-->>TreeService: 11. Operation result
            TreeService-->>NessieAPI: 12. Process result
            NessieAPI-->>Client: 13. Success response
        else Not Authorized
            Auth-->>NessieAPI: 8. Access denied
            NessieAPI-->>Client: 9. 403 Forbidden
        end
    else Invalid Token
        Auth-->>NessieAPI: 7. Authentication failed
        NessieAPI-->>Client: 8. 401 Unauthorized
    end
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:137-178](), [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:147-456]()

## Storage Implementation Details

Nessie's storage backends implement a common versioning model. The following diagram shows the core storage objects and their relationships:

```mermaid
flowchart TB
    subgraph "Storage Object Model"
        Ref["Reference"]
        Ref -->|"points to"| CommitObj["CommitObj"]
        
        CommitObj -->|"parent"| ParentCommit["CommitObj"]
        CommitObj -->|"contains"| CommitOps["CommitOp[]"]
        CommitObj -->|"contains"| CommitMeta["Commit Metadata"]
        
        CommitOps -->|"references"| ContentValueObj["ContentValueObj"]
        CommitOps -->|"has"| StoreKey["StoreKey"]
        
        IndexStripe["IndexStripe"] -->|"indexes"| StoreKey
    end
    
    subgraph "Commit Operations"
        Add["Add Operation"]
        Remove["Remove Operation"]
        Unchanged["Unchanged Operation"]
        
        CommitOps --> Add
        CommitOps --> Remove
        CommitOps --> Unchanged
    end
    
    subgraph "Object Store"
        PersistImpl["Persist Implementation"]
        PersistImpl -->|"stores"| CommitObj
        PersistImpl -->|"stores"| ContentValueObj
        PersistImpl -->|"stores"| Ref
        PersistImpl -->|"stores"| IndexStripe
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:1-155](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java:1-125](), [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java:1-109]()

## Key Operations

The following sections illustrate the core operations in Nessie.

### Commit Operation Flow

```mermaid
sequenceDiagram
    participant Client
    participant TreeAPI as "TreeApiImpl"
    participant CommitImpl as "CommitImpl"
    participant CommitLogic as "CommitLogic"
    participant Persist as "Persist"
    
    Client->>TreeAPI: commit(branch, hash, meta, operations)
    TreeAPI->>TreeAPI: Validate operations
    TreeAPI->>TreeAPI: Check authorization
    
    TreeAPI->>CommitImpl: commit(retryState, meta, operations)
    
    CommitImpl->>CommitImpl: Build CreateCommit with operations
    CommitImpl->>CommitImpl: Generate content IDs for new contents
    CommitImpl->>CommitImpl: Run commit validator
    
    CommitImpl->>CommitLogic: buildCommitObj(createCommit)
    CommitLogic-->>CommitImpl: New commit object
    
    CommitImpl->>CommitLogic: storeCommit(newHead, objectsToStore)
    CommitLogic->>Persist: putObj(contentValueObj)
    Persist-->>CommitLogic: Content stored
    CommitLogic->>Persist: putObj(commitObj)
    Persist-->>CommitLogic: Commit stored
    CommitLogic-->>CommitImpl: Storage result
    
    CommitImpl->>Persist: putReference(reference, expectedValue)
    Persist-->>CommitImpl: Reference updated
    
    CommitImpl-->>TreeAPI: CommitResult
    TreeAPI-->>Client: CommitResponse
```

Sources: [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:457-784](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:155-272](), [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java:1-168]()

### Merge Operation Flow

```mermaid
sequenceDiagram
    participant Client
    participant TreeAPI as "TreeApiImpl"
    participant MergeImpl as "MergeImpl"
    participant CommitLogic as "CommitLogic"
    participant Persist as "Persist"
    
    Client->>TreeAPI: merge(MergeOp)
    TreeAPI->>TreeAPI: Validate operation
    TreeAPI->>TreeAPI: Check authorization
    
    TreeAPI->>MergeImpl: merge(retryState, mergeOp)
    
    MergeImpl->>CommitLogic: findMergeBase(source, target)
    CommitLogic-->>MergeImpl: Common ancestor
    
    MergeImpl->>CommitLogic: buildIndex(source)
    CommitLogic-->>MergeImpl: Source index
    MergeImpl->>CommitLogic: buildIndex(target)
    CommitLogic-->>MergeImpl: Target index
    MergeImpl->>CommitLogic: buildIndex(commonAncestor)
    CommitLogic-->>MergeImpl: Ancestor index
    
    MergeImpl->>MergeImpl: Compute content changes
    
    alt Has conflicts
        MergeImpl->>MergeImpl: Process merge key behaviors
        MergeImpl->>MergeImpl: Resolve conflicts
    end
    
    alt No conflicts or all resolved
        MergeImpl->>CommitLogic: buildCommitObj(createCommit)
        CommitLogic-->>MergeImpl: Merge commit object
        
        MergeImpl->>CommitLogic: storeCommit(mergeCommit, objectsToStore)
        CommitLogic-->>MergeImpl: Storage result
        
        MergeImpl->>Persist: putReference(reference, expectedValue)
        Persist-->>MergeImpl: Reference updated
        
        MergeImpl-->>TreeAPI: MergeResult(success=true)
    else Unresolved conflicts
        MergeImpl-->>TreeAPI: MergeResult(success=false, conflicts)
    end
    
    TreeAPI-->>Client: MergeResponse
```

Sources: [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java:120-469](), [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java:1-40]()

## Deployment Architecture

Nessie can be deployed in various configurations:

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction TB
        
        Docker["Docker Images"]
        Docker --> Server["Nessie Server"]
        Docker --> GCTool["Garbage Collection Tool"]
        Docker --> AdminTool["Server Admin Tool"]
        Docker --> CLI["Nessie CLI"]
        
        Kubernetes["Kubernetes"]
        Kubernetes --> HelmChart["Helm Chart"]
        
        CICD["CI/CD"]
        CICD --> MavenCentral["Maven Central"]
        CICD --> DockerHub["Docker Hub"]
        CICD --> QuarkusJars["Quarkus JARs"]
    end
    
    subgraph "Scaling Pattern"
        StatelessServers["Stateless Server Instances"]
        SharedBackend["Shared Backend Storage"]
        
        StatelessServers --> SharedBackend
    end
    
    subgraph "Integration Pattern"
        DataEngineering["Data Engineering"]
        DataEngineering --> Spark["Apache Spark"]
        DataEngineering --> Flink["Apache Flink"]
        
        DataScience["Data Science"]
        DataScience --> Notebooks["Jupyter Notebooks"]
        DataScience --> Python["Python Libraries"]
        
        DataOps["DataOps"]
        DataOps --> CI["CI/CD Pipelines"]
        DataOps --> GitOps["GitOps Tools"]
    end
```

Sources: [tools/server-admin/build.gradle.kts:1-197](), [servers/quarkus-tests/build.gradle.kts:1-64](), [helm/nessie/ci/rocksdb-values.yaml:1-3]()

## Integration Architecture

Nessie integrates with various systems in the data ecosystem:

```mermaid
flowchart TB
    subgraph "Nessie Core"
        NessieServer["Nessie Server"]
    end
    
    subgraph "Data Formats"
        IcebergFormat["Apache Iceberg"]
        DeltaFormat["Delta Lake"]
        HudiFormat["Apache Hudi"]
    end
    
    subgraph "Processing Engines"
        SparkEngine["Apache Spark"]
        FlinkEngine["Apache Flink"]
        TrinoEngine["Trino"]
    end
    
    subgraph "Object Storage"
        S3Storage["Amazon S3"]
        GCSStorage["Google Cloud Storage"]
        ADLSStorage["Azure Data Lake Storage"]
    end
    
    subgraph "Client Tools"
        PythonClient["Python Client"]
        JavaClient["Java Client"]
        CLITool["CLI"]
        SparkExtensions["Spark Extensions"]
    end
    
    NessieServer <-->|"Tables"| IcebergFormat
    NessieServer <-->|"Tables"| DeltaFormat
    NessieServer <-->|"Tables"| HudiFormat
    
    IcebergFormat <-->|"Read/Write"| SparkEngine
    IcebergFormat <-->|"Read/Write"| FlinkEngine
    IcebergFormat <-->|"Read/Write"| TrinoEngine
    
    IcebergFormat <-->|"Store Files"| S3Storage
    IcebergFormat <-->|"Store Files"| GCSStorage
    IcebergFormat <-->|"Store Files"| ADLSStorage
    
    PythonClient -->|"API Calls"| NessieServer
    JavaClient -->|"API Calls"| NessieServer
    CLITool -->|"API Calls"| NessieServer
    SparkExtensions -->|"API Calls"| NessieServer
```

Sources: [nessie-iceberg/settings.gradle.kts:1-115](), [bom/build.gradle.kts:1-173]()

## Conclusion

Nessie's architecture provides a flexible, scalable, and extensible system for version control of data in data lakes. The modular design allows for customization and integration with various storage backends and client systems, making it adaptable to different deployment scenarios and requirements.

The separation between the version control metadata (stored in the VersionStore) and the actual data files (stored in object storage systems) enables efficient management of data assets while maintaining the versioning semantics similar to Git.

---

# Page: Version Control System

# Version Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/NESSIE-SPEC-2-0.md](api/NESSIE-SPEC-2-0.md)
- [api/model/src/main/java/org/projectnessie/error/ReferenceConflicts.java](api/model/src/main/java/org/projectnessie/error/ReferenceConflicts.java)
- [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java)
- [versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceAlreadyExistsException.java](versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceAlreadyExistsException.java)
- [versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceConflictException.java](versioned/spi/src/main/java/org/projectnessie/versioned/ReferenceConflictException.java)
- [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java](versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java)
- [versioned/storage/cassandra/src/intTest/java/org/projectnessie/versioned/storage/cassandra/AbstractTestCassandraBackendFactory.java](versioned/storage/cassandra/src/intTest/java/org/projectnessie/versioned/storage/cassandra/AbstractTestCassandraBackendFactory.java)
- [versioned/storage/cassandra/src/main/java/org/projectnessie/versioned/storage/cassandra/CassandraBackend.java](versioned/storage/cassandra/src/main/java/org/projectnessie/versioned/storage/cassandra/CassandraBackend.java)
- [versioned/storage/common-tests/src/main/java/org/projectnessie/versioned/storage/commontests/AbstractCommitLogicTests.java](versioned/storage/common-tests/src/main/java/org/projectnessie/versioned/storage/commontests/AbstractCommitLogicTests.java)
- [versioned/storage/common/src/jmh/java/org/projectnessie/versioned/storage/common/indexes/RandomUuidKeyIndexImplBench.java](versioned/storage/common/src/jmh/java/org/projectnessie/versioned/storage/common/indexes/RandomUuidKeyIndexImplBench.java)
- [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java](versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java)
- [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java](versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java)
- [versioned/storage/common/src/test/java/org/projectnessie/versioned/storage/common/logic/TestCommitConflicts.java](versioned/storage/common/src/test/java/org/projectnessie/versioned/storage/common/logic/TestCommitConflicts.java)
- [versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/AbstractJdbcBackendTestFactory.java](versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/AbstractJdbcBackendTestFactory.java)
- [versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/CockroachBackendTestFactory.java](versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/CockroachBackendTestFactory.java)
- [versioned/storage/jdbc-tests/src/main/resources/org/projectnessie/versioned/storage/jdbctests/Dockerfile-cockroach-version](versioned/storage/jdbc-tests/src/main/resources/org/projectnessie/versioned/storage/jdbctests/Dockerfile-cockroach-version)
- [versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackend.java](versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackend.java)
- [versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackendBaseConfig.java](versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackendBaseConfig.java)
- [versioned/storage/jdbc/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc/AbstractTestJdbcBackendFactory.java](versioned/storage/jdbc/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc/AbstractTestJdbcBackendFactory.java)
- [versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/AbstractJdbc2BackendTestFactory.java](versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/AbstractJdbc2BackendTestFactory.java)
- [versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/CockroachBackendTestFactory.java](versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/CockroachBackendTestFactory.java)
- [versioned/storage/jdbc2-tests/src/main/resources/org/projectnessie/versioned/storage/jdbc2tests/Dockerfile-cockroach-version](versioned/storage/jdbc2-tests/src/main/resources/org/projectnessie/versioned/storage/jdbc2tests/Dockerfile-cockroach-version)
- [versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Backend.java](versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Backend.java)
- [versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Persist.java](versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Persist.java)
- [versioned/storage/jdbc2/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc2/AbstractTestJdbc2BackendFactory.java](versioned/storage/jdbc2/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc2/AbstractTestJdbc2BackendFactory.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseMergeTransplantSquash.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Merge.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Merge.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeBehaviors.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeBehaviors.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeSquashImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/MergeSquashImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/RefMapping.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/RefMapping.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Transplant.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/Transplant.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/TransplantIndividualImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/TransplantIndividualImpl.java)
- [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java](versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java)
- [versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestRefMapping.java](versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestRefMapping.java)
- [versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestVersionStoreImpl.java](versioned/storage/store/src/test/java/org/projectnessie/versioned/storage/versionstore/TestVersionStoreImpl.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractAssign.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractAssign.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommitLog.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommitLog.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractContents.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractContents.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractDiff.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractDiff.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractEntries.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractEntries.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNestedVersionStore.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNestedVersionStore.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferenceNotFound.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferenceNotFound.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferences.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractReferences.java)
- [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java](versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java)

</details>



This page describes Nessie's Git-like version control system for data lakes, including its core components, operations, and conflict resolution mechanisms. For information about the physical storage of this system, see [Storage Backends](#2.2).

## Core Concepts

Nessie implements a Git-inspired version control system that provides branching, tagging, and commit history capabilities for data lake assets. Unlike traditional version control systems that operate on files, Nessie works at the level of tables, views, and other data assets, represented as content objects with metadata.

```mermaid
graph TD
    subgraph "Version Control Model"
        References["References<br>(Branches & Tags)"] --> Commits["Commits"]
        Commits --> Contents["Content Objects"]
        
        References --> |"Points to"| Commits
        Commits --> |"Parent"| Commits
        Contents --> |"References"| ContentKey["Content Keys"]
        Contents --> |"Stores"| ContentValue["Content Values"]
    end
```

Sources: [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:42-178](). [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java:1-100]().

### References

References are named pointers to specific commits in the history. Nessie supports two types of references:

1. **Branches** - Mutable references that can be updated through new commits or operations
2. **Tags** - Immutable references that permanently mark specific commit points

References are managed through operations like create, assign (update), and delete.

```mermaid
classDiagram
    class NamedRef {
        +getName(): String
    }
    class BranchName {
        +of(String): BranchName
    }
    class TagName {
        +of(String): TagName
    }
    NamedRef <|-- BranchName
    NamedRef <|-- TagName
```

Sources: [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:250-290](). [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:247-332]().

### Commits

Commits represent a point-in-time snapshot of the repository state. Each commit contains:

- A hash identifier
- Metadata (message, author, timestamp, etc.)
- Parent commit reference (except for root commits)
- Operations (content changes)

Commits form a directed acyclic graph (DAG) with each commit pointing to its parent(s).

```mermaid
graph LR
    subgraph "Commit Structure"
        Commit["Commit"] --> Hash["Hash Identifier"]
        Commit --> CommitMeta["Commit Metadata"]
        Commit --> ParentCommit["Parent Commit"]
        Commit --> Operations["Operations"]
        
        Operations --> Put["Put Operations"]
        Operations --> Delete["Delete Operations"]
        Operations --> Unchanged["Unchanged Operations"]
    end
```

Sources: [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java:98-150](). [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java:93-233]().

### Content Management

Content in Nessie is organized using:

1. **Content Keys** - Hierarchical identifiers for content objects
2. **Content Values** - The actual data or metadata associated with content keys
3. **Content IDs** - Unique identifiers for value objects to track identity through changes

Operations on content include:
- **Put** - Add or update content
- **Delete** - Remove content
- **Unchanged** - Explicitly mark content as not changing during a commit

```mermaid
graph LR
    subgraph "Content Operations"
        Put["Put(key, value)"] --> |"Adds/Updates"| ContentObj["Content Object"]
        Delete["Delete(key)"] --> |"Removes"| ContentObj
        Unchanged["Unchanged(key)"] --> |"Preserves"| ContentObj
        
        ContentObj --> ContentKey["Content Key<br>Hierarchical Identifier"]
        ContentObj --> ContentValue["Content Value<br>Payload Data"]
        ContentObj --> ContentID["Content ID<br>UUID"]
    end
```

Sources: [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java:234-300](). [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:100-200]().

## Version Control Operations

### Creating and Managing References

References (branches and tags) can be created, assigned (pointing to new commits), and deleted through API operations.

```mermaid
sequenceDiagram
    participant Client
    participant VersionStore as "VersionStore"
    participant Persist as "Storage Backend"
    
    Client->>VersionStore: create(namedRef, targetHash)
    VersionStore->>Persist: Create reference object
    Persist-->>VersionStore: Reference created
    VersionStore-->>Client: ReferenceCreatedResult
    
    Client->>VersionStore: assign(namedRef, expectedHash, targetHash)
    VersionStore->>Persist: Update reference pointer
    Persist-->>VersionStore: Reference updated
    VersionStore-->>Client: ReferenceAssignedResult
    
    Client->>VersionStore: delete(namedRef, hash)
    VersionStore->>Persist: Delete reference
    Persist-->>VersionStore: Reference deleted
    VersionStore-->>Client: ReferenceDeletedResult
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/VersionStoreImpl.java:210-275](). [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractAssign.java:50-100]().

### Committing Changes

The commit operation applies operations (Put, Delete, Unchanged) to content keys and creates a new commit in the commit history.

```mermaid
graph TD
    subgraph "Commit Process"
        Commit["commit()"] --> BuildOps["Build Operations"]
        BuildOps --> ConflictCheck["Check for Conflicts"]
        ConflictCheck --> |"No Conflicts"| CreateCommit["Create Commit Object"]
        ConflictCheck --> |"Conflicts"| ThrowException["Throw ReferenceConflictException"]
        CreateCommit --> StoreCommit["Store Commit"]
        StoreCommit --> UpdateReference["Update Branch Pointer"]
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:155-236](). [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractCommits.java:101-233]().

### Conflict Detection

Before a commit is accepted, Nessie performs conflict detection to ensure changes don't conflict with existing content or expected state. Conflicts can include:

1. **Value conflicts** - When the current value differs from the expected value
2. **Key existence conflicts** - When a key doesn't exist but is expected, or vice versa
3. **Content ID conflicts** - When content IDs don't match expectations
4. **Namespace conflicts** - When namespaces (key hierarchies) aren't properly managed

```mermaid
graph TD
    subgraph "Conflict Detection"
        Commit["commit()"] --> LoadHead["Load Head Commit"]
        LoadHead --> LoadExpected["Load Expected Commit"]
        LoadExpected --> BuildIndex["Build Store Indexes"]
        BuildIndex --> CheckOps["Check Operations"]
        
        CheckOps --> KeyExists["Check Key Exists"]
        CheckOps --> ValueMatch["Check Value Matches"]
        CheckOps --> ContentIdMatch["Check Content ID Matches"]
        
        KeyExists --> |"Mismatch"| Conflict["Conflict!"]
        ValueMatch --> |"Mismatch"| Conflict
        ContentIdMatch --> |"Mismatch"| Conflict
        
        Conflict --> ThrowException["Throw ReferenceConflictException"]
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:237-320](). [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java:271-500]().

## Advanced Operations

### Merging

Merging combines changes from one branch into another. Nessie supports fast-forward merges when possible and three-way merges when needed.

```mermaid
sequenceDiagram
    participant Client
    participant VersionStore as "VersionStore"
    
    Client->>VersionStore: merge(MergeOp)
    Note over VersionStore: Find common ancestor
    Note over VersionStore: Identify changes in source branch
    Note over VersionStore: Check for conflicts
    
    alt No Conflicts
        VersionStore-->>Client: MergeResult (successful)
    else Conflicts Detected
        VersionStore-->>Client: MergeConflictException
    end
```

Merge conflict resolution strategies:

- **NORMAL** - Default behavior, fails on conflicts
- **FORCE** - Force-apply changes from source branch
- **DROP** - Ignore changes from source branch for specific keys

Sources: [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractMerge.java:62-170](). [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:176-236]().

### Transplanting

Transplanting moves a sequence of commits from one branch to another. This is similar to Git's cherry-pick operation but for multiple sequential commits.

```mermaid
graph TD
    subgraph "Transplant Operation"
        Transplant["transplant()"] --> SourceCommits["Get Source Commits"]
        SourceCommits --> ReplayCommits["Replay Commits"]
        ReplayCommits --> CommitChanges["Commit Changes"]
        CommitChanges --> UpdateTarget["Update Target Branch"]
    end
```

Sources: [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractTransplant.java:117-239](). [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/TransplantIndividualImpl.java:1-100]().

## Implementation Details

### Commit Storage and Retrieval

Commits are stored in a persistent backend and organized for efficient retrieval. The storage structure includes:

```mermaid
graph LR
    subgraph "Storage Model"
        CommitObj["CommitObj"] --> ObjId["Object ID (Hash)"]
        CommitObj --> HeadersObj["Headers Object"]
        CommitObj --> OperationsObj["Operations Object"]
        CommitObj --> ParentIds["Parent IDs"]
        
        OperationsObj --> CommitOps["CommitOp Objects"]
        CommitOps --> Action["Action (ADD/REMOVE/NONE)"]
        CommitOps --> StoreKey["Store Key"]
        CommitOps --> Value["Value Reference"]
        CommitOps --> ContentId["Content ID"]
    end
```

Sources: [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogicImpl.java:98-200](). [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:1-100]().

### Consistency Guarantees

Nessie provides several consistency guarantees:

1. **Atomic commits** - All changes in a commit are applied atomically
2. **Reference consistency** - References always point to valid commits
3. **Conflict detection** - Prevents concurrent modifications from corrupting data
4. **Expected hash validation** - Operations can verify they're operating on expected states

```mermaid
sequenceDiagram
    participant Client
    participant VersionStore as "VersionStore"
    participant Persist as "Persist"
    
    Client->>VersionStore: commit(branch, expectedHash, operations)
    VersionStore->>Persist: Verify expectedHash matches current
    alt Hash Mismatch
        Persist-->>VersionStore: Conflict
        VersionStore-->>Client: ReferenceConflictException
    else Hash Matches
        VersionStore->>Persist: Store objects atomically
        Persist-->>VersionStore: Storage confirmed
        VersionStore->>Persist: Update reference pointer
        Persist-->>VersionStore: Reference updated
        VersionStore-->>Client: CommitResult
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java:100-200](). [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitLogic.java:1-100]().

## Transactions and Concurrency

Nessie uses optimistic concurrency control with retry mechanics:

```mermaid
graph TD
    subgraph "Commit Transaction Flow"
        Start["Start Commit"] --> Prepare["Prepare Operations"]
        Prepare --> Validate["Validate Operations"]
        Validate --> PerformChecks["Check for Conflicts"]
        PerformChecks --> |"No Conflicts"| StoreObjects["Store Objects"]
        PerformChecks --> |"Conflicts"| Fail["Throw Exception"]
        StoreObjects --> BumpReference["Bump Reference Pointer"]
        BumpReference --> |"Success"| Success["Return Result"]
        BumpReference --> |"Conflict"| Retry["Retry Operation"]
        Retry --> Prepare
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java:196-251](). [versioned/storage/common/src/main/java/org/projectnessie/versioned/storage/common/logic/CommitRetry.java]().

## Content Identification and Tracking

Nessie uses content IDs (UUIDs) to track the identity of content objects across operations:

```mermaid
graph LR
    subgraph "Content Identity"
        Put["Put Operation"] --> |"New Content"| GenerateID["Generate Content ID"]
        Put --> |"Update Content"| RequireID["Require Content ID"]
        GenerateID --> StoreContent["Store Content with ID"]
        RequireID --> VerifyID["Verify Content ID"]
        VerifyID --> |"ID Matches"| UpdateContent["Update Content"]
        VerifyID --> |"ID Mismatch"| ConflictError["Conflict Error"]
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/CommitImpl.java:420-557](). [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java:66-100]().

## Namespace Validation

Nessie supports hierarchical content keys with namespace validation to ensure integrity:

```mermaid
graph TD
    subgraph "Namespace Validation"
        Commit["Commit"] --> ValidateKeys["Validate Content Keys"]
        ValidateKeys --> CheckNamespaces["Check Parent Namespaces Exist"]
        ValidateKeys --> CheckDeletions["Check Namespace Deletions"]
        
        CheckNamespaces --> |"Missing Namespace"| NamespaceAbsent["NAMESPACE_ABSENT Conflict"]
        CheckNamespaces --> |"Wrong Type"| NotNamespace["NOT_A_NAMESPACE Conflict"]
        
        CheckDeletions --> |"Has Children"| NotEmpty["NAMESPACE_NOT_EMPTY Conflict"]
    end
```

Sources: [versioned/storage/store/src/main/java/org/projectnessie/versioned/storage/versionstore/BaseCommitHelper.java:267-387](). [versioned/tests/src/main/java/org/projectnessie/versioned/tests/AbstractNamespaceValidation.java:101-200]().

## Summary

Nessie's version control system provides Git-like functionality for data lakes:

1. **References (branches and tags)** for naming and navigating versions
2. **Commits** for capturing changes with metadata
3. **Content operations** (Put, Delete, Unchanged) for modifying data
4. **Advanced operations** like merging and transplanting for flexible workflows
5. **Conflict detection and resolution** for preserving data integrity
6. **Atomic operations** with optimistic concurrency control
7. **Namespace validation** for hierarchical content organization

This design enables data engineers to collaborate on data lakes with the same version control patterns they use for code, providing features like isolation, history tracking, and controlled integration of changes.

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/all-in-one/docker-compose.yml](docker/all-in-one/docker-compose.yml)
- [docker/authn-authelia/docker-compose.yml](docker/authn-authelia/docker-compose.yml)
- [docker/authn-keycloak/docker-compose.yml](docker/authn-keycloak/docker-compose.yml)
- [docker/catalog-auth-s3-otel/docker-compose.yml](docker/catalog-auth-s3-otel/docker-compose.yml)
- [docker/catalog-auth-s3/docker-compose.yml](docker/catalog-auth-s3/docker-compose.yml)
- [docker/catalog-nginx-https/docker-compose.yml](docker/catalog-nginx-https/docker-compose.yml)
- [docker/cli/docker-compose.yml](docker/cli/docker-compose.yml)
- [docker/dynamodb/docker-compose.yml](docker/dynamodb/docker-compose.yml)
- [docker/in_memory/docker-compose.yml](docker/in_memory/docker-compose.yml)
- [docker/mongodb/docker-compose.yml](docker/mongodb/docker-compose.yml)
- [docker/telemetry/docker-compose.yml](docker/telemetry/docker-compose.yml)
- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)
- [testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version](testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version)
- [testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version](testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version)
- [testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version](testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version)
- [versioned/storage/bigtable-tests/src/main/resources/org/projectnessie/versioned/storage/bigtabletests/Dockerfile-google-cloud-sdk-version](versioned/storage/bigtable-tests/src/main/resources/org/projectnessie/versioned/storage/bigtabletests/Dockerfile-google-cloud-sdk-version)
- [versioned/storage/cassandra/src/intTest/java/org/projectnessie/versioned/storage/cassandra/AbstractTestCassandraBackendFactory.java](versioned/storage/cassandra/src/intTest/java/org/projectnessie/versioned/storage/cassandra/AbstractTestCassandraBackendFactory.java)
- [versioned/storage/cassandra/src/main/java/org/projectnessie/versioned/storage/cassandra/CassandraBackend.java](versioned/storage/cassandra/src/main/java/org/projectnessie/versioned/storage/cassandra/CassandraBackend.java)
- [versioned/storage/common/src/jmh/java/org/projectnessie/versioned/storage/common/indexes/RandomUuidKeyIndexImplBench.java](versioned/storage/common/src/jmh/java/org/projectnessie/versioned/storage/common/indexes/RandomUuidKeyIndexImplBench.java)
- [versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/AbstractJdbcBackendTestFactory.java](versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/AbstractJdbcBackendTestFactory.java)
- [versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/CockroachBackendTestFactory.java](versioned/storage/jdbc-tests/src/main/java/org/projectnessie/versioned/storage/jdbctests/CockroachBackendTestFactory.java)
- [versioned/storage/jdbc-tests/src/main/resources/org/projectnessie/versioned/storage/jdbctests/Dockerfile-cockroach-version](versioned/storage/jdbc-tests/src/main/resources/org/projectnessie/versioned/storage/jdbctests/Dockerfile-cockroach-version)
- [versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackend.java](versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackend.java)
- [versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackendBaseConfig.java](versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackendBaseConfig.java)
- [versioned/storage/jdbc/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc/AbstractTestJdbcBackendFactory.java](versioned/storage/jdbc/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc/AbstractTestJdbcBackendFactory.java)
- [versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/AbstractJdbc2BackendTestFactory.java](versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/AbstractJdbc2BackendTestFactory.java)
- [versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/CockroachBackendTestFactory.java](versioned/storage/jdbc2-tests/src/main/java/org/projectnessie/versioned/storage/jdbc2tests/CockroachBackendTestFactory.java)
- [versioned/storage/jdbc2-tests/src/main/resources/org/projectnessie/versioned/storage/jdbc2tests/Dockerfile-cockroach-version](versioned/storage/jdbc2-tests/src/main/resources/org/projectnessie/versioned/storage/jdbc2tests/Dockerfile-cockroach-version)
- [versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Backend.java](versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Backend.java)
- [versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Persist.java](versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Persist.java)
- [versioned/storage/jdbc2/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc2/AbstractTestJdbc2BackendFactory.java](versioned/storage/jdbc2/src/testFixtures/java/org/projectnessie/versioned/storage/jdbc2/AbstractTestJdbc2BackendFactory.java)

</details>



This document provides a comprehensive guide to the storage backends available in Project Nessie. Storage backends are responsible for persisting the version control metadata (references, commits, and content information), while the actual data files are stored separately in object storage systems. For information about object storage integration, see [Catalog Service](#2.3).

## Overview

Nessie separates version control metadata from actual data files. The storage backends described in this document handle only the metadata, while data files are managed by the Catalog Service through object storage integrations. Nessie supports multiple storage backend options ranging from simple in-memory storage for development to highly scalable distributed databases for production environments.

```mermaid
graph TD
    subgraph "Nessie Server Components"
        API["API Layer"]
        Auth["Authentication/Authorization"]
        VersionStore["Version Store<br>Manages version control metadata"]
        Catalog["Catalog Service<br>Manages data files"]
        
        API --> VersionStore
        API --> Catalog
        Auth --> API
        
        VersionStore --> SB["Storage Backend<br>Interface"]
        Catalog --> OS["Object Storage<br>(S3/GCS/ADLS)"]
    end
    
    subgraph "Storage Backend Implementations"
        SB --> InMem["IN_MEMORY<br>Ephemeral, non-persistent"]
        SB --> RocksDB["ROCKSDB<br>Embedded, single-node"]
        SB --> JDBC["JDBC2<br>Relational databases"]
        SB --> Mongo["MONGODB2<br>Document database"]
        SB --> Dynamo["DYNAMODB2<br>AWS-managed NoSQL"]
        SB --> Cass["CASSANDRA2<br>Distributed NoSQL"]
        SB --> BT["BIGTABLE<br>Google Cloud-managed"]
    end
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:179-185]()

## Supported Storage Backends

### In-Memory Backend (IN_MEMORY)

The in-memory backend stores all metadata in the JVM heap. This is an ephemeral storage option where all data is lost when the server restarts.

**Use Cases:**
- Development and testing
- Demos and quick experiments
- CI/CD pipelines

**Configuration Example:**
```properties
nessie.version.store.type=IN_MEMORY
```

**Docker Example:**
```yaml
nessie:
  image: ghcr.io/projectnessie/nessie:0.104.1
  environment:
    - nessie.version.store.type=IN_MEMORY
```

Sources: [docker/in_memory/docker-compose.yml:17-27](), [docker/cli/docker-compose.yml:20-35]()

### RocksDB Backend (ROCKSDB)

RocksDB is a persistent, high-performance embedded key-value store. The RocksDB backend stores metadata on disk, making it suitable for single-node deployments where durability is needed without the operational overhead of a distributed database.

**Use Cases:**
- Single-node production deployments
- Development environments requiring persistence
- Scenarios with limited operational resources

**Configuration Example:**
```properties
nessie.version.store.type=ROCKSDB
nessie.version.store.persist.rocks.database-path=nessie-rocksdb
```

**Docker/Helm Example:**
```yaml
versionStoreType: ROCKSDB
extraVolumes:
  - name: temp2
    emptyDir: {}
extraVolumeMounts:
  - name: temp2
    mountPath: /tmp2
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:252-253](), [helm/nessie/ci/rocksdb-values.yaml:1-9]()

### JDBC Backend (JDBC/JDBC2)

The JDBC backend stores metadata in relational databases like PostgreSQL, MySQL, and others. Nessie supports two versions of this backend:

- `JDBC` (deprecated)
- `JDBC2` (current version)

**Note:** The `JDBC` backend type is deprecated. Use the Nessie Server Admin Tool to migrate to `JDBC2`.

**Supported Databases:**
- PostgreSQL
- MySQL/MariaDB
- H2 (testing)
- CockroachDB

**Use Cases:**
- Enterprise deployments with existing relational database infrastructure
- Environments where SQL access and tooling are preferred
- Multi-node deployments requiring shared state

**Configuration Example:**
```properties
nessie.version.store.type=JDBC2
nessie.version.store.persist.jdbc.datasource=postgresql
quarkus.datasource.postgresql.jdbc.url=jdbc:postgresql://postgres:5432/catalog
quarkus.datasource.postgresql.username=postgres
quarkus.datasource.postgresql.password=postgres
```

**Docker Example:**
```yaml
nessie:
  image: ghcr.io/projectnessie/nessie:0.104.1
  environment:
    - nessie.version.store.type=JDBC
    - nessie.version.store.persist.jdbc.datasource=postgresql
    - quarkus.datasource.postgresql.jdbc.url=jdbc:postgresql://postgres:5432/catalog
    - quarkus.datasource.postgresql.username=postgres
    - quarkus.datasource.postgresql.password=postgres
```

Sources: [docker/all-in-one/docker-compose.yml:71-123](), [servers/quarkus-server/src/main/resources/application.properties:202-249]()

### MongoDB Backend (MONGODB/MONGODB2)

The MongoDB backend stores metadata in MongoDB, a document-oriented NoSQL database. Nessie supports two versions of this backend:

- `MONGODB` (deprecated)
- `MONGODB2` (current version)

**Note:** The `MONGODB` backend type is deprecated. Use the Nessie Server Admin Tool to migrate to `MONGODB2`.

**Use Cases:**
- Deployments where MongoDB is already in use
- Scenarios requiring flexible schema design
- Environments where document storage is preferred

**Configuration Example:**
```properties
nessie.version.store.type=MONGODB2
quarkus.mongodb.database=nessie
quarkus.mongodb.connection-string=mongodb://root:password@mongo:27017
```

**Docker Example:**
```yaml
nessie:
  image: ghcr.io/projectnessie/nessie:0.104.1
  environment:
    - nessie.version.store.type=MONGODB
    - quarkus.mongodb.database=nessie
    - quarkus.mongodb.connection-string=mongodb://root:password@mongo:27017
```

Sources: [docker/mongodb/docker-compose.yml:16-38](), [servers/quarkus-server/src/main/resources/application.properties:254-259]()

### DynamoDB Backend (DYNAMODB/DYNAMODB2)

The DynamoDB backend stores metadata in AWS DynamoDB, a fully managed NoSQL database service. Nessie supports two versions of this backend:

- `DYNAMODB` (deprecated)
- `DYNAMODB2` (current version)

**Note:** The `DYNAMODB` backend type is deprecated. Use the Nessie Server Admin Tool to migrate to `DYNAMODB2`.

**Use Cases:**
- AWS-based deployments
- Environments requiring managed services with minimal operational overhead
- Deployments requiring high availability and elastic scaling

**Configuration Example:**
```properties
nessie.version.store.type=DYNAMODB2
quarkus.dynamodb.aws.region=us-west-2
quarkus.dynamodb.aws.credentials.type=DEFAULT
# Optional: for local testing or endpoint override
# quarkus.dynamodb.endpoint-override=http://dynamodb:8000
```

**Docker Example:**
```yaml
nessie:
  image: ghcr.io/projectnessie/nessie:0.104.1
  environment:
    - nessie.version.store.type=DYNAMODB
    - quarkus.dynamodb.endpoint-override=http://dynamodb:8000
    - quarkus.dynamodb.aws.region=us-west-2
    - quarkus.dynamodb.aws.credentials.type=STATIC
    - quarkus.dynamodb.aws.credentials.static-provider.access-key-id=fakeKeyId
    - quarkus.dynamodb.aws.credentials.static-provider.secret-access-key=fakeSecretAccessKey
```

Sources: [docker/dynamodb/docker-compose.yml:16-38](), [servers/quarkus-server/src/main/resources/application.properties:261-266]()

### Cassandra Backend (CASSANDRA/CASSANDRA2)

The Cassandra backend stores metadata in Apache Cassandra, a distributed NoSQL database designed for high availability and horizontal scalability. Nessie supports two versions of this backend:

- `CASSANDRA` (deprecated)
- `CASSANDRA2` (current version)

**Note:** The `CASSANDRA` backend type is deprecated. Use the Nessie Server Admin Tool to migrate to `CASSANDRA2`.

**Use Cases:**
- Large-scale deployments requiring linear scalability
- Multi-region deployments needing high availability
- Environments where tuning for write-heavy workloads is important

**Configuration Example:**
```properties
nessie.version.store.type=CASSANDRA2
quarkus.cassandra.keyspace=nessie
quarkus.cassandra.contact-points=<cassandra_ip>:9042
quarkus.cassandra.local-datacenter=<dc_name>
quarkus.cassandra.auth.username=<username>
quarkus.cassandra.auth.password=<password>
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:268-277](), [versioned/storage/cassandra/src/main/java/org/projectnessie/versioned/storage/cassandra/CassandraBackend.java:16-525]()

### BigTable Backend (BIGTABLE)

The BigTable backend stores metadata in Google Cloud Bigtable, a fully managed, scalable NoSQL database service.

**Use Cases:**
- Google Cloud-based deployments
- Environments requiring a fully managed scalable database
- Deployments handling large amounts of metadata

**Configuration Example:**
```properties
nessie.version.store.type=BIGTABLE
quarkus.google.cloud.project-id=<your-project-id>
nessie.version.store.persist.bigtable.instance-id=<your-instance-id>
nessie.version.store.persist.bigtable.app-profile-id=<your-profile-id>

# Optional: for using the emulator (for testing)
# nessie.version.store.persist.bigtable.emulator-host=localhost
# nessie.version.store.persist.bigtable.emulator-port=8086
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:279-296](), [versioned/storage/bigtable-tests/src/main/resources/org/projectnessie/versioned/storage/bigtabletests/Dockerfile-google-cloud-sdk-version:1-5]()

## Common Configuration Options

### Object Caching

Nessie provides object caching for all storage backends to improve performance. The cache size can be configured as a fraction of heap size or as a fixed value.

```properties
# Configure cache size as a fraction of JVM heap
nessie.version.store.persist.cache-capacity-fraction-of-heap=0.7
nessie.version.store.persist.cache-capacity-fraction-adjust-mb=256
nessie.version.store.persist.cache-capacity-fraction-min-size-mb=64

# OR configure a fixed cache size
nessie.version.store.persist.cache-capacity-mb=1024
```

**Note:** Disabling the cache completely is not recommended and will negatively affect performance.

Sources: [servers/quarkus-server/src/main/resources/application.properties:187-199]()

## Backend Implementation Architecture

Storage backends in Nessie implement a common interface hierarchy, allowing for pluggable persistence options while maintaining consistent behavior.

```mermaid
classDiagram
    class Backend {
        +setupSchema(): Optional~String~
        +createFactory(): PersistFactory
        +eraseRepositories(Set~String~ repositoryIds): void
        +close(): void
    }
    
    class PersistFactory {
        +newPersist(StoreConfig config): Persist
    }
    
    class Persist {
        +fetchReference(String name): Reference
        +addReference(Reference reference): Reference
        +storeObj(Obj obj): boolean
        +fetchTypedObj(ObjId id, ObjType type, Class typeClass): T
        +deleteObj(ObjId id): void
        ... other operations ...
    }
    
    Backend --> PersistFactory: creates
    PersistFactory --> Persist: creates
    
    JdbcBackend --|> Backend
    Jdbc2Backend --|> Backend
    CassandraBackend --|> Backend
    InMemoryBackend --|> Backend
    RocksDBBackend --|> Backend
    MongoDBBackend --|> Backend
    DynamoDBBackend --|> Backend
    BigTableBackend --|> Backend
    
    JdbcPersistFactory --|> PersistFactory
    Jdbc2PersistFactory --|> PersistFactory
    CassandraPersistFactory --|> PersistFactory
    ... other implementations ...
    
    JdbcPersist --|> Persist
    Jdbc2Persist --|> Persist
    CassandraPersist --|> Persist
    ... other implementations ...
```

Sources: [versioned/storage/jdbc/src/main/java/org/projectnessie/versioned/storage/jdbc/JdbcBackend.java:16-347](), [versioned/storage/cassandra/src/main/java/org/projectnessie/versioned/storage/cassandra/CassandraBackend.java:16-525](), [versioned/storage/jdbc2/src/main/java/org/projectnessie/versioned/storage/jdbc2/Jdbc2Backend.java:16-409]()

## Selection Criteria and Recommendations

When selecting a storage backend for Nessie, consider the following factors:

| Backend | Persistence | Scalability | Managed Service | Setup Complexity | Use Case |
|---------|-------------|-------------|----------------|------------------|----------|
| IN_MEMORY | ❌ None | ❌ Single node | ❌ No | ✅ Minimal | Development, testing, demos |
| ROCKSDB | ✅ On-disk | ❌ Single node | ❌ No | ✅ Low | Single-node production, development |
| JDBC2 | ✅ Persistent | ✅ Medium | ⚠️ Depends | ⚠️ Medium | Enterprise with SQL preference |
| MONGODB2 | ✅ Persistent | ✅ High | ⚠️ Optional | ⚠️ Medium | Flexible schema requirements |
| DYNAMODB2 | ✅ Persistent | ✅ High | ✅ Yes (AWS) | ⚠️ Medium | AWS deployments |
| CASSANDRA2 | ✅ Persistent | ✅ Very high | ❌ No | ❌ High | Large distributed deployments |
| BIGTABLE | ✅ Persistent | ✅ Very high | ✅ Yes (GCP) | ⚠️ Medium | Google Cloud deployments |

**General Recommendations:**

1. **Development/Testing:** Use `IN_MEMORY` for simplicity or `ROCKSDB` if persistence is needed.
2. **Small Production:** `ROCKSDB` provides good performance with minimal operational overhead.
3. **Cloud-native Deployments:**
   - AWS: Use `DYNAMODB2`
   - Google Cloud: Use `BIGTABLE`
   - Other clouds: Use `JDBC2` with a managed database service
4. **Enterprise Deployments:** `JDBC2` with PostgreSQL offers a good balance of performance and operational familiarity.
5. **Large Scale Deployments:** `CASSANDRA2` or cloud-native options (`DYNAMODB2`, `BIGTABLE`) offer the best horizontal scalability.

Sources: [docker/all-in-one/docker-compose.yml:71-123](), [docker/catalog-auth-s3-otel/docker-compose.yml:63-116](), [docker/cli/docker-compose.yml:20-35](), [docker/in_memory/docker-compose.yml:17-27]()

## Migration Between Backends

Nessie provides a Server Admin Tool for migrating between different storage backends. This is particularly important when migrating from deprecated backends (like `JDBC`) to their newer versions (like `JDBC2`).

**Migration Process:**
1. Set up the target backend
2. Use the Server Admin Tool to migrate from the source to the target
3. Update configuration to use the new backend
4. Verify that all data has been migrated correctly

Sources: [servers/quarkus-server/src/main/resources/application.properties:179-184]()

---

# Page: Catalog Service

# Catalog Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/README.md](api/README.md)
- [build-logic/src/main/kotlin/PublishingHelperPlugin.kt](build-logic/src/main/kotlin/PublishingHelperPlugin.kt)
- [build-logic/src/main/kotlin/nessie-common-src.gradle.kts](build-logic/src/main/kotlin/nessie-common-src.gradle.kts)
- [build.gradle.kts](build.gradle.kts)
- [docker/all-in-one/docker-compose.yml](docker/all-in-one/docker-compose.yml)
- [docker/authn-authelia/docker-compose.yml](docker/authn-authelia/docker-compose.yml)
- [docker/authn-keycloak/docker-compose.yml](docker/authn-keycloak/docker-compose.yml)
- [docker/catalog-auth-s3-otel/docker-compose.yml](docker/catalog-auth-s3-otel/docker-compose.yml)
- [docker/catalog-auth-s3/docker-compose.yml](docker/catalog-auth-s3/docker-compose.yml)
- [docker/catalog-nginx-https/docker-compose.yml](docker/catalog-nginx-https/docker-compose.yml)
- [docker/cli/docker-compose.yml](docker/cli/docker-compose.yml)
- [docker/dynamodb/docker-compose.yml](docker/dynamodb/docker-compose.yml)
- [docker/in_memory/docker-compose.yml](docker/in_memory/docker-compose.yml)
- [docker/mongodb/docker-compose.yml](docker/mongodb/docker-compose.yml)
- [docker/telemetry/docker-compose.yml](docker/telemetry/docker-compose.yml)
- [gc/gc-base/build.gradle.kts](gc/gc-base/build.gradle.kts)
- [gc/gc-iceberg-files/build.gradle.kts](gc/gc-iceberg-files/build.gradle.kts)
- [gc/gc-iceberg-inttest/build.gradle.kts](gc/gc-iceberg-inttest/build.gradle.kts)
- [gc/gc-iceberg-mock/build.gradle.kts](gc/gc-iceberg-mock/build.gradle.kts)
- [gc/gc-iceberg/build.gradle.kts](gc/gc-iceberg/build.gradle.kts)
- [gc/gc-tool-inttest/build.gradle.kts](gc/gc-tool-inttest/build.gradle.kts)
- [gc/gc-tool/build.gradle.kts](gc/gc-tool/build.gradle.kts)
- [nessie-iceberg/build.gradle.kts](nessie-iceberg/build.gradle.kts)
- [servers/quarkus-server/README.md](servers/quarkus-server/README.md)
- [site/docs/blog/index.md](site/docs/blog/index.md)
- [site/docs/community.md](site/docs/community.md)
- [site/docs/develop/rest.md](site/docs/develop/rest.md)
- [site/docs/downloads/index.md](site/docs/downloads/index.md)
- [site/docs/guides/index.md](site/docs/guides/index.md)
- [site/docs/guides/introduction.md](site/docs/guides/introduction.md)
- [site/docs/guides/keycloak.md](site/docs/guides/keycloak.md)
- [site/docs/guides/spark-s3.md](site/docs/guides/spark-s3.md)
- [site/docs/guides/try-nessie.md](site/docs/guides/try-nessie.md)
- [site/docs/guides/ui.md](site/docs/guides/ui.md)
- [site/docs/img/nessie-banner-black.png](site/docs/img/nessie-banner-black.png)
- [site/docs/img/nessie-banner-blue.png](site/docs/img/nessie-banner-blue.png)
- [site/docs/img/nessie-git.png](site/docs/img/nessie-git.png)
- [site/docs/img/nessie-gnarly.png](site/docs/img/nessie-gnarly.png)
- [site/docs/img/nessie-look-left.png](site/docs/img/nessie-look-left.png)
- [site/docs/img/nessie-look-right.png](site/docs/img/nessie-look-right.png)
- [site/docs/img/nessie-look.png](site/docs/img/nessie-look.png)
- [site/docs/img/nessie-smile.png](site/docs/img/nessie-smile.png)
- [site/docs/img/uidemo.gif](site/docs/img/uidemo.gif)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/in-dev/configuration.md](site/in-dev/configuration.md)
- [site/in-dev/index-release.md](site/in-dev/index-release.md)
- [site/in-dev/index.md](site/in-dev/index.md)
- [site/overrides/home.html](site/overrides/home.html)
- [site/overrides/main2.html](site/overrides/main2.html)
- [site/overrides/partials/footer.html](site/overrides/partials/footer.html)
- [site/requirements.txt](site/requirements.txt)
- [testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version](testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version)
- [testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version](testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version)
- [testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version](testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version)
- [tools/content-generator/README.md](tools/content-generator/README.md)
- [tools/storage/uri/build.gradle.kts](tools/storage/uri/build.gradle.kts)

</details>



## Purpose and Overview

The Catalog Service in Project Nessie provides integration between Nessie's versioning system and object storage systems where data lake assets are physically stored. It enables Nessie to manage and track versioned tables while the actual data files reside in cloud storage providers like Amazon S3, Google Cloud Storage (GCS), or Azure Data Lake Storage (ADLS).

For information about Version Store which manages metadata about these assets, see [Version Store Settings](#2.2).

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/all-in-one/docker-compose.yml]()

## Architecture

The Catalog Service is a core component of the Nessie server that bridges the gap between the API layer and object storage systems.

```mermaid
graph TD
    Client["Client Applications"] -->|"REST API"| API["Nessie API Layer"]
    API --> VersionStore["Version Store"]
    API --> CatalogService["Catalog Service"]
    
    CatalogService --> WarehouseManager["Warehouse Manager"]
    WarehouseManager --> StorageProviders["Storage Providers"]
    
    StorageProviders --> S3Provider["S3Provider"]
    StorageProviders --> GCSProvider["GCSProvider"]
    StorageProviders --> ADLSProvider["ADLSProvider"]
    
    S3Provider --> S3["Amazon S3/MinIO"]
    GCSProvider --> GCS["Google Cloud Storage"]
    ADLSProvider --> ADLS["Azure Data Lake"]
    
    CatalogService --> SecretsManager["Secrets Manager"]
    SecretsManager --> QuarkusSecrets["Quarkus Config"]
    SecretsManager --> VaultSecrets["HashiCorp Vault"]
    SecretsManager --> CloudSecrets["Cloud Secret Managers"]
```

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/all-in-one/docker-compose.yml](), [site/in-dev/configuration.md]()

## Warehouse Concept

A central concept in the Catalog Service is the "warehouse," which represents a location in object storage where data files are stored.

```mermaid
graph TD
    CatalogService["CatalogService"] --> Warehouses["Warehouses"]
    Warehouses --> DefaultWarehouse["default-warehouse"]
    Warehouses --> CustomWarehouses["Additional warehouses"]
    
    DefaultWarehouse --> DefaultLocation["Storage Location<br>s3://default-bucket/"]
    CustomWarehouses --> Location1["Storage Location<br>s3://custom-bucket/"]
    CustomWarehouses --> Location2["Storage Location<br>gs://gcs-bucket/"]
    
    DefaultLocation --> S3Config["S3 Configuration"]
    Location1 --> S3Config
    Location2 --> GCSConfig["GCS Configuration"]
    
    S3Config --> S3Credentials["Credentials"]
    S3Config --> S3Region["Region"]
    S3Config --> S3Endpoint["Endpoint"]
    
    S3Credentials --> SecretsManager["Secrets Manager"]
```

Sources: [docker/catalog-auth-s3/docker-compose.yml](), [docker/catalog-nginx-https/docker-compose.yml]()

## Supported Storage Systems

### Amazon S3 and Compatible Storage

The primary and most well-supported object storage system is Amazon S3 and compatible implementations (like MinIO). Configuration options include:

- Region configuration
- Endpoint configuration (with separate server and client endpoints)
- Path-style access options
- Authentication methods through the secrets management system
- Transport settings

Example configuration:
```
nessie.catalog.default-warehouse=warehouse
nessie.catalog.warehouses.warehouse.location=s3://demobucket/
nessie.catalog.service.s3.default-options.region=us-east-1
nessie.catalog.service.s3.default-options.path-style-access=true
nessie.catalog.service.s3.default-options.endpoint=http://minio:9000/
nessie.catalog.service.s3.default-options.external-endpoint=http://127.0.0.1:9002/
```

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/all-in-one/docker-compose.yml]()

### Google Cloud Storage (Experimental)

The Catalog Service provides experimental support for Google Cloud Storage, with settings for:
- Default bucket configuration
- Per-bucket configuration
- Transport configuration

Sources: [site/in-dev/configuration.md]()

### Azure Data Lake Storage (Experimental)

Similarly, there is experimental support for Azure Data Lake Storage, with settings for:
- Default file-system configuration
- Per file-system configuration
- Transport configuration

Sources: [site/in-dev/configuration.md]()

## Secrets Management

The Catalog Service includes a sophisticated secrets management system for securely handling object storage credentials.

```mermaid
graph TD
    CatalogService["Catalog Service"] --> SecretsManager["Secrets Manager"]
    
    SecretsManager -->|"urn:nessie-secret:<provider>:<name>"| SecretProviders["Secret Providers"]
    
    SecretProviders --> QuarkusConfig["Quarkus Configuration"]
    SecretProviders --> Vault["HashiCorp Vault"]
    SecretProviders --> GoogleSecrets["Google Secrets Manager"]
    SecretProviders --> AWSSecrets["AWS Secrets Manager"]
    SecretProviders --> AzureKeyVault["Azure Key Vault"]
    
    SecretsManager --> CredentialTypes["Credential Types"]
    CredentialTypes --> BasicCreds["Basic Credentials<br>(name/secret)"]
    CredentialTypes --> TokenCreds["Token Credentials<br>(token/expiresAt)"]
    CredentialTypes --> KeyCreds["Key Credentials<br>(key)"]
```

The system uses a URN-based notation for secrets: `urn:nessie-secret:<provider>:<secret-name>`. For example:
```
nessie.catalog.service.s3.default-options.access-key=urn:nessie-secret:quarkus:nessie.catalog.secrets.access-key
nessie.catalog.secrets.access-key.name=minioadmin
nessie.catalog.secrets.access-key.secret=minioadmin
```

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [site/in-dev/configuration.md]()

## Client Integration Flow

One key feature of the Catalog Service is that it provides configurations that enable clients to access the object storage directly, rather than proxying all data through Nessie.

```mermaid
sequenceDiagram
    participant Client as "Client (Spark/CLI)"
    participant Nessie as "Nessie Server"
    participant Catalog as "Catalog Service"
    participant ObjectStore as "Object Storage"

    Client->>Nessie: Request table metadata
    Nessie->>Catalog: Resolve storage location
    Catalog->>Catalog: Map to warehouse location
    Catalog->>Catalog: Get storage credentials
    Catalog-->>Nessie: Return location + credentials
    Nessie-->>Client: Return table metadata with storage info
    Client->>ObjectStore: Direct data access using provided info
```

The separation between the `endpoint` and `external-endpoint` configuration options shows this dual-access pattern, where the Nessie server uses one endpoint internally, but clients are configured to use a different (usually publicly accessible) endpoint.

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/catalog-auth-s3/docker-compose.yml]()

## Configuration Reference

The Catalog Service has a comprehensive configuration system, organized hierarchically:

| Configuration Section | Description | Example |
|------------------------|-------------|---------|
| `nessie.catalog.default-warehouse` | Defines the default warehouse name | `warehouse` |
| `nessie.catalog.warehouses.<name>.location` | Defines the storage location for a warehouse | `s3://demobucket/` |
| `nessie.catalog.service.s3.*` | S3-specific configuration options | |
| `nessie.catalog.service.gcs.*` | GCS-specific configuration options | |
| `nessie.catalog.service.adls.*` | ADLS-specific configuration options | |
| `nessie.catalog.secrets.*` | Secrets management configuration | |

Sources: [site/in-dev/configuration.md]()

## Integration with Spark SQL

The Catalog Service is designed to work seamlessly with Apache Spark and Iceberg. Here's an example of Spark SQL configuration that integrates with Nessie's Catalog Service:

```
spark-sql \
  --packages "org.projectnessie:nessie-spark-extensions-3.5_2.12:0.99.0,org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.6.0" \
  --conf spark.sql.extensions=org.projectnessie.spark.extensions.NessieSparkSessionExtensions,org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions \
  --conf spark.sql.catalog.nessie=org.apache.iceberg.spark.SparkCatalog \
  --conf spark.sql.catalog.nessie.catalog-impl=org.apache.iceberg.nessie.NessieCatalog \
  --conf spark.sql.catalog.nessie.uri=http://nessie:19120/iceberg/main \
  --conf spark.sql.catalog.nessie.warehouse=s3://bucket/path
```

Sources: [docker/all-in-one/docker-compose.yml](), [site/docs/guides/spark-s3.md]()

## Example Deployments

### Basic S3 Configuration

```
nessie.catalog.default-warehouse=warehouse
nessie.catalog.warehouses.warehouse.location=s3://bucket/path/
nessie.catalog.service.s3.default-options.region=us-east-1
nessie.catalog.service.s3.default-options.access-key=urn:nessie-secret:quarkus:nessie.catalog.secrets.access-key
nessie.catalog.secrets.access-key.name=ACCESS_KEY_ID
nessie.catalog.secrets.access-key.secret=SECRET_ACCESS_KEY
```

### MinIO Configuration

```
nessie.catalog.default-warehouse=warehouse
nessie.catalog.warehouses.warehouse.location=s3://demobucket/
nessie.catalog.service.s3.default-options.region=us-east-1
nessie.catalog.service.s3.default-options.path-style-access=true
nessie.catalog.service.s3.default-options.access-key=urn:nessie-secret:quarkus:nessie.catalog.secrets.access-key
nessie.catalog.secrets.access-key.name=minioadmin
nessie.catalog.secrets.access-key.secret=minioadmin
nessie.catalog.service.s3.default-options.endpoint=http://minio:9000/
nessie.catalog.service.s3.default-options.external-endpoint=http://127.0.0.1:9002/
```

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/all-in-one/docker-compose.yml](), [docker/catalog-auth-s3/docker-compose.yml]()

## Advanced Features

### Server vs Client Endpoints

A notable feature is the ability to configure different endpoints for the Nessie server and clients:

```
nessie.catalog.service.s3.default-options.endpoint=http://minio:9000/
nessie.catalog.service.s3.default-options.external-endpoint=http://127.0.0.1:9002/
```

This allows for scenarios where the Nessie server accesses the object store via an internal network, while clients access it via a public-facing endpoint.

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/catalog-auth-s3/docker-compose.yml]()

### Integration with Authentication

The Catalog Service integrates with Nessie's authentication system, allowing for secured access to both the Nessie API and underlying storage systems. The docker-compose examples show integration with Keycloak for authentication and authorization.

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/catalog-auth-s3/docker-compose.yml](), [docker/authn-keycloak/docker-compose.yml]()

### Vault Integration for Secrets

The Catalog Service can integrate with HashiCorp Vault for securely storing and retrieving object storage credentials:

```
nessie.catalog.service.s3.default-options.access-key=urn:nessie-secret:vault:secret/nessie-secrets/s3
```

Sources: [site/in-dev/configuration.md]()

## Summary

The Catalog Service is a crucial component of Project Nessie that bridges the gap between Nessie's version control system and the physical storage of data lake assets in cloud object stores. It provides a flexible configuration system, support for multiple storage backends, sophisticated secrets management, and seamless integration with client tools like Apache Spark.

Sources: [docker/catalog-auth-s3-otel/docker-compose.yml](), [docker/all-in-one/docker-compose.yml](), [site/in-dev/configuration.md]()

---

# Page: Events System

# Events System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [events/ri/build.gradle.kts](events/ri/build.gradle.kts)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/NatsJsonEventSubscriber.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/NatsJsonEventSubscriber.java)
- [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/ViewAwareJsonPayloadMapper.java](events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/ViewAwareJsonPayloadMapper.java)
- [events/ri/src/main/resources/application.properties](events/ri/src/main/resources/application.properties)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/AbstractMessagingEventSubscriberTests.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/AbstractMessagingEventSubscriberTests.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/avro/TestKafkaAvroEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/avro/TestKafkaAvroEventSubscriber.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/json/TestKafkaJsonEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/kafka/json/TestKafkaJsonEventSubscriber.java)
- [events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java](events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)

</details>



The Nessie Events System provides a framework for capturing and publishing operational events that occur within Nessie, such as commits, reference changes, and content modifications. This system enables real-time notifications about changes in the version store, supporting external integrations, audit trails, and reactive workflows.

## Overview

```mermaid
flowchart TD
    Operations["Nessie Operations<br>(Commits, Merges, etc.)"] --> VersionStore["Version Store"]
    VersionStore --> EventSystem["Events System"]
    EventSystem --> |"Generate Events"| EventPublishers["Event Publishers"]
    
    subgraph "Event Publishers"
        KafkaJSON["Kafka JSON Publisher"]
        KafkaAvro["Kafka Avro Publisher"]
        NATSJSON["NATS JSON Publisher"]
    end
    
    EventPublishers --> MessageBrokers["Message Brokers"]
    
    subgraph "Message Brokers"
        Kafka["Apache Kafka"]
        NATS["NATS JetStream"]
    end
    
    KafkaJSON --> Kafka
    KafkaAvro --> Kafka
    NATSJSON --> NATS
    
    MessageBrokers --> |"Consume Events"| Consumers["Event Consumers<br>(External Applications)"]
```

Sources: [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java:38-96](), [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java:28-50](), [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java:40-175]()

The Events System consists of several core components:

1. **Event Generation**: Events are created when operations occur in the Nessie version store
2. **Event Subscribers**: Components that receive events and transform them for publishing
3. **Message Brokers**: External systems (Kafka, NATS) that receive and distribute the events
4. **Event Consumers**: External applications that process the published events

## Event Types

Nessie captures several types of events representing different operations within the system:

| Event Type | Description |
|------------|-------------|
| `COMMIT` | A new commit has been created |
| `MERGE` | Two branches have been merged |
| `TRANSPLANT` | Commits have been transplanted from one branch to another |
| `CONTENT_STORED` | New content has been added to the repository |
| `CONTENT_REMOVED` | Content has been removed from the repository |
| `REFERENCE_CREATED` | A new branch or tag has been created |
| `REFERENCE_UPDATED` | A reference has been updated to point to a new commit |
| `REFERENCE_DELETED` | A reference has been deleted |

Sources: [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java:84-94]()

## Event Model

```mermaid
classDiagram
    class Event {
        +UUID id
        +String repositoryId
        +String eventInitiator
        +Instant eventCreationTimestamp
        +EventType type
        +getIdAsText()
    }
    
    Event <|-- CommitEvent
    Event <|-- MergeEvent
    Event <|-- TransplantEvent
    Event <|-- ContentEvent
    Event <|-- ReferenceEvent
    
    class CommitEvent {
        +Reference reference
        +String hashBefore
        +String hashAfter
        +CommitMeta commitMeta
    }
    
    class MergeEvent {
        +Reference sourceReference
        +Reference targetReference
        +String sourceHash
        +String hashBefore
        +String hashAfter
        +String commonAncestorHash
    }
    
    class TransplantEvent {
        +Reference targetReference
        +String hashBefore
        +String hashAfter
        +int commitCount
    }
    
    ContentEvent <|-- ContentStoredEvent
    ContentEvent <|-- ContentRemovedEvent
    
    class ContentEvent {
        +Reference reference
        +String hash
        +ContentKey contentKey
        +Instant commitCreationTimestamp
    }
    
    class ContentStoredEvent {
        +Content content
    }
    
    ReferenceEvent <|-- ReferenceCreatedEvent
    ReferenceEvent <|-- ReferenceUpdatedEvent
    ReferenceEvent <|-- ReferenceDeletedEvent
    
    class ReferenceEvent {
        +Reference reference
    }
    
    class ReferenceCreatedEvent {
        +String hashAfter
    }
    
    class ReferenceUpdatedEvent {
        +String hashBefore
        +String hashAfter
    }
    
    class ReferenceDeletedEvent {
        +String hashBefore
    }
```

Sources: [events/ri/src/test/java/org/projectnessie/events/ri/messaging/AbstractMessagingEventSubscriberTests.java:56-268]()

## Event Publishers

Nessie provides several built-in event publishers that transform and send events to different messaging systems:

### Kafka JSON Publisher

Publishes events to Kafka using JSON serialization. Events are published to the configured Kafka topic with appropriate headers.

Sources: [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java:28-50]()

### Kafka Avro Publisher

Publishes events to Kafka using Avro serialization, which provides schema evolution capabilities. Events are transformed into Avro-specific record types before being published.

Sources: [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java:40-175]()

### NATS JSON Publisher

Publishes events to NATS JetStream using JSON serialization. Events are published with subject names based on the event type.

Sources: [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/json/NatsJsonEventSubscriber.java:28-50](), [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java:38-96]()

## Message Structure

Each published event includes:

1. **Payload**: The event data in JSON or Avro format
2. **Headers**: Metadata about the event, including:
   - Event ID
   - Event Type
   - Repository ID
   - API/Spec Version
   - Initiator (user who triggered the event)
   - Timestamps

For NATS specifically, events are published to different subjects based on their type:

| Event Type | NATS Subject |
|------------|--------------|
| `MERGE` | `nessie.events.merge` |
| `TRANSPLANT` | `nessie.events.transplant` |
| `COMMIT` | `nessie.events.commit` |
| `CONTENT_STORED` | `nessie.events.commit.content.stored` |
| `CONTENT_REMOVED` | `nessie.events.commit.content.removed` |
| `REFERENCE_CREATED` | `nessie.events.reference.created` |
| `REFERENCE_UPDATED` | `nessie.events.reference.updated` |
| `REFERENCE_DELETED` | `nessie.events.reference.deleted` |

Sources: [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java:84-94](), [events/ri/src/test/java/org/projectnessie/events/ri/messaging/nats/json/TestNatsJsonEventSubscriber.java:67-82]()

## Event System Architecture

```mermaid
flowchart LR
    subgraph "Nessie Server"
        VersionStore["VersionStore"] --> |"generate"| Event["Event Objects"]
        Event --> EventSubscriber["EventSubscriber Interface"]
        
        subgraph "Event Publishers"
            direction TB
            KafkaJSON["KafkaJsonEventSubscriber"]
            KafkaAvro["KafkaAvroEventSubscriber"]
            NATSJSON["NatsJsonEventSubscriber"]
        end
        
        EventSubscriber --> |"dispatch to"| EventPublisher["AbstractMessagingEventSubscriber"]
        EventPublisher --> KafkaJSON
        EventPublisher --> KafkaAvro
        EventPublisher --> NATSJSON
    end
    
    KafkaJSON --> |"publish to"| KafkaBroker["Kafka (nessie-events-json)"]
    KafkaAvro --> |"publish to"| KafkaAvro["Kafka (nessie-events-avro)"]
    NATSJSON --> |"publish to"| NATS["NATS (nessie-events)"]
```

Sources: [events/ri/src/main/java/org/projectnessie/events/ri/messaging/nats/AbstractNatsEventSubscriber.java:38-96](), [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/json/KafkaJsonEventSubscriber.java:28-50](), [events/ri/src/main/java/org/projectnessie/events/ri/messaging/kafka/avro/KafkaAvroEventSubscriber.java:40-175]()

## Configuration

### Enabling the Events System

To enable the events system, add these configurations to your `application.properties`:

```properties
# Enable events
nessie.version.store.events.enable=true

# Optional: Enable metrics
nessie.version.store.events.metrics.enable=true

# Optional: Enable tracing
nessie.version.store.events.trace.enable=true
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:425-431]()

### Event Retry Configuration

```properties
# Configure maximum retry attempts
nessie.version.store.events.retry.max-attempts=1

# Initial delay between retries
nessie.version.store.events.retry.initial-delay=PT1S

# Maximum delay between retries
nessie.version.store.events.retry.max-delay=PT5S
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:425-431]()

### Kafka Configuration

```properties
# Kafka broker configuration
kafka.bootstrap.servers=kafka:9092

# Kafka Avro producer configuration
mp.messaging.outgoing.nessie-kafka-avro.connector=smallrye-kafka
mp.messaging.outgoing.nessie-kafka-avro.topic=nessie-events-avro
mp.messaging.outgoing.nessie-kafka-avro.value.serializer=io.apicurio.registry.serde.avro.AvroKafkaSerializer
mp.messaging.outgoing.nessie-kafka-avro.apicurio.registry.auto-register=true

# Kafka Json producer configuration
mp.messaging.outgoing.nessie-kafka-json.connector=smallrye-kafka
mp.messaging.outgoing.nessie-kafka-json.topic=nessie-events-json
mp.messaging.outgoing.nessie-kafka-json.value.serializer=org.projectnessie.events.ri.messaging.kafka.json.KafkaJsonEventSerialization$Serializer
```

Sources: [events/ri/src/main/resources/application.properties:24-42]()

### NATS Configuration

```properties
# NATS connection configuration
quarkus.messaging.nats.servers=nats://localhost:4242
quarkus.messaging.nats.username=guest
quarkus.messaging.nats.password=guest
quarkus.messaging.nats.ssl-enabled=false

# NATS Json producer configuration
mp.messaging.outgoing.nessie-nats-json.connector=quarkus-jetstream
mp.messaging.outgoing.nessie-nats-json.stream=nessie-events
quarkus.messaging.nats.jet-stream.streams[0].name=nessie-events
quarkus.messaging.nats.jet-stream.streams[0].subjects[0]=nessie.events.reference.created
quarkus.messaging.nats.jet-stream.streams[0].subjects[1]=nessie.events.reference.deleted
# ... additional subjects
```

Sources: [events/ri/src/main/resources/application.properties:26-56]()

### Subscriber Configuration

You can configure which repositories and event types each subscriber should handle:

```properties
# Repository IDs to watch. If unset, all repositories will be watched.
subscribers-config.nessie-kafka-avro.repository-ids[0]=
subscribers-config.nessie-kafka-avro.repository-ids[1]=repo1

# Event types to watch. If unset, all event types will be watched.
subscribers-config.nessie-kafka-avro.event-types[0]=COMMIT
subscribers-config.nessie-kafka-avro.event-types[1]=REFERENCE_CREATED
# ... additional event types
```

Sources: [events/ri/src/main/resources/application.properties:60-84]()

## Consuming Events

External applications can consume Nessie events by subscribing to the appropriate topics or subjects in Kafka or NATS. The events provide detailed information about changes in the Nessie repository, allowing consumers to:

1. Update derived data structures
2. Trigger downstream processing
3. Maintain audit logs
4. Implement cross-repository synchronization

### Kafka Consumer Example

For Kafka JSON events:

```java
// Configure Kafka consumer for topic "nessie-events-json"
// Deserialize using KafkaJsonEventSerialization.Deserializer
```

For Kafka Avro events:

```java
// Configure Kafka consumer for topic "nessie-events-avro"
// Deserialize using AvroKafkaDeserializer
```

### NATS Consumer Example

```java
// Subscribe to "nessie.events.*" subjects
// Parse JSON events using a Jackson ObjectMapper
```

Sources: [events/ri/src/main/resources/application.properties:96-112]()

## Event System Implementation Details

The Events System is implemented using the Quarkus Reactive Messaging extension, which provides integration with various messaging systems. The core components include:

1. **Event Interfaces**: Defined in the `events-api` module
2. **Event Subscribers**: Implemented in the `events-ri` module
3. **Messaging Integration**: Using Quarkus Reactive Messaging connectors

The system follows a publisher-subscriber pattern where:
- Version store operations generate events
- Subscribers receive and transform events
- Messages are published to external messaging systems

Sources: [events/ri/build.gradle.kts:16-85]()

## Best Practices

1. **Enable Metrics and Tracing**: For production deployments, enable metrics and tracing to monitor the event system's health and performance.

2. **Configure Appropriate Retry Policies**: Adjust retry policies based on your infrastructure and requirements.

3. **Monitor Message Brokers**: Ensure your Kafka or NATS installations are properly monitored and scaled.

4. **Filter Events**: Use the subscriber configuration to filter events by repository ID and event type to reduce unnecessary message traffic.

5. **Schema Management**: When using Avro serialization, properly manage schema evolution using a schema registry.

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/README.md](api/README.md)
- [api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java](api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java)
- [api/client/src/intTest/resources/org/projectnessie/client/auth/oauth2/Dockerfile-keycloak-version](api/client/src/intTest/resources/org/projectnessie/client/auth/oauth2/Dockerfile-keycloak-version)
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java)
- [api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java](api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java)
- [api/client/src/testFixtures/java/org/projectnessie/client/auth/oauth2/InteractiveResourceOwnerEmulator.java](api/client/src/testFixtures/java/org/projectnessie/client/auth/oauth2/InteractiveResourceOwnerEmulator.java)
- [api/client/src/testFixtures/java/org/projectnessie/client/auth/oauth2/ResourceOwnerEmulator.java](api/client/src/testFixtures/java/org/projectnessie/client/auth/oauth2/ResourceOwnerEmulator.java)
- [cli/cli/src/intTest/java/org/projectnessie/nessie/cli/commands/ITAuthAndIcebergREST.java](cli/cli/src/intTest/java/org/projectnessie/nessie/cli/commands/ITAuthAndIcebergREST.java)
- [cli/cli/src/intTest/resources/org/projectnessie/nessie/cli/commands/Dockerfile-keycloak-version](cli/cli/src/intTest/resources/org/projectnessie/nessie/cli/commands/Dockerfile-keycloak-version)
- [docker/all-in-one/docker-compose.yml](docker/all-in-one/docker-compose.yml)
- [docker/authn-authelia/docker-compose.yml](docker/authn-authelia/docker-compose.yml)
- [docker/authn-keycloak/docker-compose.yml](docker/authn-keycloak/docker-compose.yml)
- [docker/catalog-auth-s3-otel/docker-compose.yml](docker/catalog-auth-s3-otel/docker-compose.yml)
- [docker/catalog-auth-s3/docker-compose.yml](docker/catalog-auth-s3/docker-compose.yml)
- [docker/catalog-nginx-https/docker-compose.yml](docker/catalog-nginx-https/docker-compose.yml)
- [docker/cli/docker-compose.yml](docker/cli/docker-compose.yml)
- [docker/dynamodb/docker-compose.yml](docker/dynamodb/docker-compose.yml)
- [docker/in_memory/docker-compose.yml](docker/in_memory/docker-compose.yml)
- [docker/mongodb/docker-compose.yml](docker/mongodb/docker-compose.yml)
- [docker/telemetry/docker-compose.yml](docker/telemetry/docker-compose.yml)
- [servers/quarkus-server/src/intTest/java/org/projectnessie/server/ITBearerAuthentication.java](servers/quarkus-server/src/intTest/java/org/projectnessie/server/ITBearerAuthentication.java)
- [servers/quarkus-server/src/intTest/java/org/projectnessie/server/ITOAuth2Authentication.java](servers/quarkus-server/src/intTest/java/org/projectnessie/server/ITOAuth2Authentication.java)
- [servers/quarkus-server/src/test/java/org/projectnessie/server/TestBearerAuthentication.java](servers/quarkus-server/src/test/java/org/projectnessie/server/TestBearerAuthentication.java)
- [servers/quarkus-server/src/test/java/org/projectnessie/server/TestOAuth2Authentication.java](servers/quarkus-server/src/test/java/org/projectnessie/server/TestOAuth2Authentication.java)
- [servers/quarkus-server/src/testFixtures/java/org/projectnessie/server/AbstractBearerAuthentication.java](servers/quarkus-server/src/testFixtures/java/org/projectnessie/server/AbstractBearerAuthentication.java)
- [servers/quarkus-server/src/testFixtures/java/org/projectnessie/server/AbstractOAuth2Authentication.java](servers/quarkus-server/src/testFixtures/java/org/projectnessie/server/AbstractOAuth2Authentication.java)
- [servers/quarkus-tests/src/main/java/org/projectnessie/quarkus/tests/profiles/KeycloakTestResourceLifecycleManager.java](servers/quarkus-tests/src/main/java/org/projectnessie/quarkus/tests/profiles/KeycloakTestResourceLifecycleManager.java)
- [site/docs/develop/rest.md](site/docs/develop/rest.md)
- [site/docs/downloads/index.md](site/docs/downloads/index.md)
- [site/docs/guides/ui.md](site/docs/guides/ui.md)
- [site/docs/img/uidemo.gif](site/docs/img/uidemo.gif)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/in-dev/configuration.md](site/in-dev/configuration.md)
- [site/in-dev/index-release.md](site/in-dev/index-release.md)
- [site/in-dev/index.md](site/in-dev/index.md)
- [testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version](testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version)
- [testing/keycloak-container/build.gradle.kts](testing/keycloak-container/build.gradle.kts)
- [testing/keycloak-container/src/main/java/org/projectnessie/testing/keycloak/CustomKeycloakContainer.java](testing/keycloak-container/src/main/java/org/projectnessie/testing/keycloak/CustomKeycloakContainer.java)
- [testing/keycloak-container/src/main/resources/org/projectnessie/testing/keycloak/Dockerfile-keycloak-version](testing/keycloak-container/src/main/resources/org/projectnessie/testing/keycloak/Dockerfile-keycloak-version)
- [testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version](testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version)
- [testing/nessie-container/build.gradle.kts](testing/nessie-container/build.gradle.kts)
- [testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version](testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version)

</details>



This page documents the authentication and authorization mechanisms in Project Nessie. It covers how Nessie verifies user identity (authentication) and controls access to resources based on that identity (authorization). For information about general server configuration, see the [Configuration](#3.3) page.

## Authentication Overview

Nessie supports OAuth2/OpenID Connect (OIDC) as the primary authentication mechanism, with multiple grant type options for different client scenarios. Authentication is optional and can be enabled through configuration.

```mermaid
sequenceDiagram
    participant Client as "Nessie Client"
    participant NessieAPI as "Nessie API"
    participant Auth as "Auth Layer"
    participant OIDC as "OIDC Provider (e.g. Keycloak)"
    participant VersionStore as "Version Store"
    
    Client->>OIDC: 1. Request token
    OIDC-->>Client: 2. Return token
    Client->>NessieAPI: 3. API request with bearer token
    NessieAPI->>Auth: 4. Validate token
    Auth->>OIDC: 5. Verify token (if needed)
    OIDC-->>Auth: 6. Token validation result
    
    alt Valid Token
        Auth->>Auth: 7. Apply authorization rules
        alt Authorized
            Auth-->>NessieAPI: 8. Access granted
            NessieAPI->>VersionStore: 9. Execute operation
            VersionStore-->>NessieAPI: 10. Operation result
            NessieAPI-->>Client: 11. Success response
        else Not Authorized
            Auth-->>NessieAPI: 8. Access denied
            NessieAPI-->>Client: 9. 403 Forbidden
        end
    else Invalid Token
        Auth-->>NessieAPI: 7. Authentication failed
        NessieAPI-->>Client: 8. 401 Unauthorized
    end
```

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:17-111]()
- [docker/authn-keycloak/docker-compose.yml:17-69]()

## Server-Side Authentication Configuration

To enable authentication in the Nessie server, set the following configuration:

```
nessie.server.authentication.enabled=true
quarkus.oidc.auth-server-url=http://keycloak:8080/realms/iceberg
quarkus.oidc.client-id=client1
quarkus.oidc.token.issuer=http://127.0.0.1:8080/realms/iceberg
```

The `quarkus.oidc` properties configure Nessie to use the Quarkus OIDC extension for authentication.

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:80-86]()
- [docker/all-in-one/docker-compose.yml:95-99]()
- [docker/authn-keycloak/docker-compose.yml:36-42]()

## Authorization Model

When authorization is enabled, Nessie evaluates Common Expression Language (CEL) rules to determine if a user can access a resource. Rules are defined in the server configuration and can include conditions based on roles, paths, and other attributes.

```mermaid
flowchart TD
    Request["Incoming Request"] --> Token["Extract Token Claims"]
    Token --> Roles["Extract Roles"]
    Token --> Path["Extract Resource Path"]
    
    Roles --> RuleEngine["CEL Rule Engine"]
    Path --> RuleEngine
    
    RuleEngine --> Decision{"Evaluate Rules"}
    Decision -->|"Match Found (Allow)"| Allow["Allow Request"]
    Decision -->|"No Match (Deny)"| Deny["Deny Request 403"]
    
    subgraph "Authorization Rules"
        Rule1["client1=role=='service-account-client1'"]
        Rule2["client2=role=='service-account-client2' && !path.startsWith('sales')"]
        Rule3["client3=role=='service-account-client3' && !path.startsWith('eng')"]
    end
    
    Rule1 --> RuleEngine
    Rule2 --> RuleEngine
    Rule3 --> RuleEngine
```

### Server-Side Authorization Configuration

Enable authorization and define rules in the server configuration:

```
nessie.server.authorization.enabled=true
nessie.server.authorization.rules.client1=role=='service-account-client1'
nessie.server.authorization.rules.client2=role=='service-account-client2' && !path.startsWith('sales')
nessie.server.authorization.rules.client3=role=='service-account-client3' && !path.startsWith('eng')
```

Each rule is a CEL expression that evaluates to true if access should be granted. Rules can reference:

- `role`: The role claim from the token
- `path`: The path being accessed
- Other claims from the token

In the example above:
- `client1` can access all paths
- `client2` can access all paths except those starting with 'sales'
- `client3` can access all paths except those starting with 'eng'

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:107-111]()
- [docker/all-in-one/docker-compose.yml:119-122]()
- [docker/catalog-auth-s3/docker-compose.yml:98-106]()

## Identity Provider Integration

Nessie works with standard OIDC providers, with Keycloak being the most common choice for testing and deployment. Integration with other providers like Authelia is also supported.

### Keycloak Integration

Keycloak is a widely used open-source identity provider that works well with Nessie. A typical setup includes:

1. Creating a realm (e.g., "iceberg")
2. Defining clients with appropriate access type and scopes
3. Creating client roles and service accounts
4. Configuring Nessie to use the Keycloak instance

```mermaid
flowchart TD
    subgraph "Keycloak Configuration"
        direction TB
        Realm["Realm: iceberg"] --> Clients["Clients: client1, client2, client3"]
        Realm --> Roles["Roles: service-account-client1, etc."]
        Realm --> Scopes["Scopes: catalog, sign"]
        
        Clients --> ServiceAccounts["Service Accounts"]
        ServiceAccounts --> ClientRoles["Client Roles"]
    end
    
    subgraph "Nessie Server Configuration"
        direction TB
        AuthN["Authentication: Enabled
        quarkus.oidc.auth-server-url
        quarkus.oidc.client-id
        quarkus.oidc.token.issuer"]
        
        AuthZ["Authorization: Enabled
        Rules based on roles and paths"]
    end
    
    Realm --> AuthN
    Roles --> AuthZ
```

Sources:
- [docker/authn-keycloak/docker-compose.yml:17-69]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:210-230]()
- [docker/all-in-one/docker-compose.yml:214-243]()

## Client-Side Authentication

Nessie clients need to be configured to authenticate with the Nessie server. The client supports multiple OAuth2 grant types:

- Client Credentials (`client_credentials`): For service-to-service authentication
- Password (`password`): For user authentication with username/password
- Authorization Code (`authorization_code`): For interactive browser-based authentication
- Device Code (`device_code`): For devices without a browser
- Token Exchange (`token_exchange`): For token impersonation scenarios

```mermaid
classDiagram
    class OAuth2Authenticator {
        +authenticate(): AccessToken
        +start()
        +close()
        +copy(): OAuth2Authenticator
    }
    
    class OAuth2Client {
        -config: OAuth2ClientConfig
        -currentTokensStage: CompletionStage~Tokens~
        +authenticate(): AccessToken
        -fetchNewTokens(): Tokens
        -refreshTokens(Tokens): Tokens
    }
    
    class Flow {
        <<interface>>
        +fetchNewTokens(Tokens): Tokens
        +close()
    }
    
    OAuth2Authenticator <|.. OAuth2Client
    OAuth2Client --> Flow
    
    class GrantType {
        <<enumeration>>
        CLIENT_CREDENTIALS
        PASSWORD
        AUTHORIZATION_CODE
        DEVICE_CODE
        TOKEN_EXCHANGE
        REFRESH_TOKEN
    }
    
    Flow <|.. ClientCredentialsFlow
    Flow <|.. PasswordFlow
    Flow <|.. AuthorizationCodeFlow
    Flow <|.. DeviceCodeFlow
    Flow <|.. TokenExchangeFlow
    Flow <|.. RefreshTokensFlow
    
    GrantType --> Flow: creates
```

Sources:
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:49-331]()
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:16-474]()

### Client Configuration Examples

#### OAuth2 Client Credentials

```properties
nessie.authentication.type=OAUTH2
nessie.authentication.oauth2.issuer-url=http://127.0.0.1:8080/realms/iceberg/
nessie.authentication.oauth2.client-id=client1
nessie.authentication.oauth2.client-secret=s3cr3t
nessie.authentication.oauth2.client-scopes=catalog sign
```

#### OAuth2 Authorization Code Flow

```properties
nessie.authentication.type=OAUTH2
nessie.authentication.oauth2.grant-type=authorization_code
nessie.authentication.oauth2.issuer-url=http://127.0.0.1:8080/realms/iceberg/
nessie.authentication.oauth2.client-id=client1
nessie.authentication.oauth2.client-secret=s3cr3t
nessie.authentication.oauth2.auth-code-flow.web-port=8085
```

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:17-28]()
- [docker/all-in-one/docker-compose.yml:276-288]()
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:79-115]()

## Token Management and Security

The OAuth2 client automatically manages token acquisition, refresh, and expiration. Key features include:

1. **Token Refresh**: Automatically refreshes tokens before they expire
2. **Idle Mode**: Conserves resources when not actively used
3. **Error Handling**: Gracefully handles authentication failures
4. **Thread Safety**: Safe for use in multi-threaded environments

```mermaid
stateDiagram-v2
    [*] --> Initializing: create OAuth2Client
    Initializing --> Active: start()
    
    Active --> TokenAcquisition: authenticate()
    TokenAcquisition --> Active: token acquired
    Active --> TokenRefresh: token near expiry
    TokenRefresh --> Active: token refreshed
    
    Active --> Sleeping: idle timeout
    Sleeping --> TokenAcquisition: authenticate() called again
    
    Active --> Closed: close()
    Sleeping --> Closed: close()
    
    Closed --> [*]
```

Sources:
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:90-202]()
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java:95-142]()

## Example Docker Compose Configurations

Nessie provides several Docker Compose example configurations for authentication and authorization:

### Simple Keycloak Authentication

```yaml
nessie:
  environment:
    - nessie.server.authentication.enabled=true
    - quarkus.oidc.auth-server-url=http://keycloak:8080/realms/iceberg
    - quarkus.oidc.client-id=client1
    - quarkus.oidc.token.issuer=http://127.0.0.1:8080/realms/iceberg

keycloak:
  image: quay.io/keycloak/keycloak:26.2.4
  environment:
    KC_BOOTSTRAP_ADMIN_USERNAME: admin
    KC_BOOTSTRAP_ADMIN_PASSWORD: admin
  volumes:
    - ./config/iceberg-realm.json:/opt/keycloak/data/import/iceberg-realm.json
  command: [
    "start-dev",
    "--features=token-exchange",
    "--import-realm",
    "--health-enabled=true"
  ]
```

### Authentication with Authorization Rules

```yaml
nessie:
  environment:
    - nessie.server.authentication.enabled=true
    - quarkus.oidc.auth-server-url=http://keycloak:8080/realms/iceberg
    - quarkus.oidc.client-id=client1
    - quarkus.oidc.token.issuer=http://127.0.0.1:8080/realms/iceberg
    - nessie.server.authorization.enabled=true
    - nessie.server.authorization.rules.client1=role=='service-account-client1'
    - nessie.server.authorization.rules.client2=role=='service-account-client2' && !path.startsWith('sales')
    - nessie.server.authorization.rules.client3=role=='service-account-client3' && !path.startsWith('eng')
```

Sources:
- [docker/authn-keycloak/docker-compose.yml:17-69]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:63-116]()
- [docker/all-in-one/docker-compose.yml:71-122]()

## Testing Authentication

For testing Nessie's authentication features, you can:

1. **Request a token from Keycloak**:
   ```
   token=$(curl http://127.0.0.1:8080/realms/iceberg/protocol/openid-connect/token \
     --user client1:s3cr3t \
     -d 'grant_type=client_credentials' \
     -d 'scope=catalog' | jq -r .access_token)
   ```

2. **Use the token to access Nessie API**:
   ```
   curl http://127.0.0.1:19120/api/v2/config -H "Authorization: Bearer $token"
   ```

3. **Connect using Nessie CLI**:
   ```
   nessie --uri http://127.0.0.1:19120/api/v2 \
     --client-option "nessie.authentication.type=OAUTH2" \
     --client-option "nessie.authentication.oauth2.client-id=client1" \
     --client-option "nessie.authentication.oauth2.client-secret=s3cr3t" \
     --client-option "nessie.authentication.oauth2.issuer-url=http://127.0.0.1:8080/realms/iceberg/"
   ```

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:17-28]()
- [docker/all-in-one/docker-compose.yml:268-289]()
- [docker/authn-keycloak/docker-compose.yml:17-22]()

## Best Practices and Recommendations

1. **Use OAuth2/OIDC**: Prefer OAuth2/OIDC authentication over basic authentication for security.

2. **Secure Token Handling**: Treat tokens as sensitive information; use secure storage and transmission.

3. **Fine-grained Authorization**: Define specific rules for controlling access to different resources.

4. **Regular Token Rotation**: Configure tokens with reasonable lifetimes and refresh policies.

5. **Environment-specific Configuration**: Use different auth configurations for development, testing, and production.

6. **Monitor Authentication Failures**: Set up monitoring for authentication failures to detect potential attacks.

7. **Use Service Accounts**: For automated processes, use dedicated service accounts with limited permissions.

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:63-116]()
- [docker/all-in-one/docker-compose.yml:71-122]()
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:49-331]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| 401 Unauthorized | Invalid or expired token | Request a new token, check client ID and secret |
| 403 Forbidden | Authorization rule denying access | Verify the roles in the token, check authorization rules |
| Token refresh failures | Network issues, misconfigured OIDC provider | Check network connectivity, validate OIDC configuration |
| Authentication not working | Authentication not enabled on server | Verify `nessie.server.authentication.enabled=true` |
| Client can't obtain token | Incorrect client credentials | Verify client ID, secret, and grant type |

When troubleshooting, check:
- Logs on both client and server side
- Token contents (using tools like jwt.io)
- Network connectivity between client, server, and identity provider
- Configuration parameters for typos or incorrect values

Sources:
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:236-247]()
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java:222-330]()

---

# Page: Deployment Guide

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/README.md](api/README.md)
- [docker/all-in-one/docker-compose.yml](docker/all-in-one/docker-compose.yml)
- [docker/authn-authelia/docker-compose.yml](docker/authn-authelia/docker-compose.yml)
- [docker/authn-keycloak/docker-compose.yml](docker/authn-keycloak/docker-compose.yml)
- [docker/catalog-auth-s3-otel/docker-compose.yml](docker/catalog-auth-s3-otel/docker-compose.yml)
- [docker/catalog-auth-s3/docker-compose.yml](docker/catalog-auth-s3/docker-compose.yml)
- [docker/catalog-nginx-https/docker-compose.yml](docker/catalog-nginx-https/docker-compose.yml)
- [docker/cli/docker-compose.yml](docker/cli/docker-compose.yml)
- [docker/dynamodb/docker-compose.yml](docker/dynamodb/docker-compose.yml)
- [docker/in_memory/docker-compose.yml](docker/in_memory/docker-compose.yml)
- [docker/mongodb/docker-compose.yml](docker/mongodb/docker-compose.yml)
- [docker/telemetry/docker-compose.yml](docker/telemetry/docker-compose.yml)
- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [helm/nessie/ci/inmemory-values.yaml](helm/nessie/ci/inmemory-values.yaml)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [helm/nessie/templates/NOTES.txt](helm/nessie/templates/NOTES.txt)
- [helm/nessie/templates/_helpers.tpl](helm/nessie/templates/_helpers.tpl)
- [helm/nessie/templates/configmap.yaml](helm/nessie/templates/configmap.yaml)
- [helm/nessie/templates/deployment.yaml](helm/nessie/templates/deployment.yaml)
- [helm/nessie/templates/hpa.yaml](helm/nessie/templates/hpa.yaml)
- [helm/nessie/templates/ingress.yaml](helm/nessie/templates/ingress.yaml)
- [helm/nessie/templates/service.yaml](helm/nessie/templates/service.yaml)
- [helm/nessie/templates/serviceaccount.yaml](helm/nessie/templates/serviceaccount.yaml)
- [helm/nessie/templates/servicemonitor.yaml](helm/nessie/templates/servicemonitor.yaml)
- [helm/nessie/templates/storage.yaml](helm/nessie/templates/storage.yaml)
- [helm/nessie/templates/tests/test-connection.yaml](helm/nessie/templates/tests/test-connection.yaml)
- [helm/nessie/tests/configmap_test.yaml](helm/nessie/tests/configmap_test.yaml)
- [helm/nessie/values.yaml](helm/nessie/values.yaml)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)
- [site/docs/develop/rest.md](site/docs/develop/rest.md)
- [site/docs/downloads/index.md](site/docs/downloads/index.md)
- [site/docs/guides/ui.md](site/docs/guides/ui.md)
- [site/docs/img/uidemo.gif](site/docs/img/uidemo.gif)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/in-dev/configuration.md](site/in-dev/configuration.md)
- [site/in-dev/index-release.md](site/in-dev/index-release.md)
- [site/in-dev/index.md](site/in-dev/index.md)
- [testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version](testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version)
- [testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version](testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version)
- [testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version](testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version)

</details>



This guide provides comprehensive instructions for deploying Project Nessie in various environments. It covers Docker containers, Kubernetes with Helm, standalone JAR deployment, and explains key configuration options for each method. For information about storage backend configuration specifically, see [Storage Backends](#2.2).

## Overview of Deployment Options

Project Nessie can be deployed in several ways, each suited for different environments and use cases:

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction TB
        Docker["Docker Deployment"]
        K8s["Kubernetes Deployment"]
        Standalone["Standalone JAR"]
        
        Docker --> Compose["Docker Compose"]
        Docker --> SingleContainer["Single Container"]
        
        K8s --> Helm["Helm Chart"]
        
        subgraph "Storage Backends"
            InMem["In-Memory"]
            RocksDB["RocksDB"]
            Postgres["PostgreSQL/JDBC"]
            Mongo["MongoDB"]
            DynamoDB["DynamoDB"]
            Cassandra["Cassandra"]
            BigTable["BigTable"]
        end
        
        subgraph "Authentication"
            NoAuth["No Authentication"]
            Keycloak["Keycloak"]
            Authelia["Authelia"]
            Generic["Generic OIDC"]
        end
        
        Docker --> Storage1["Storage Selection"]
        K8s --> Storage2["Storage Selection"]
        Standalone --> Storage3["Storage Selection"]
        
        Storage1 & Storage2 & Storage3 --> "Storage Backends"
        
        Docker & K8s & Standalone --> Auth["Authentication Selection"]
        Auth --> "Authentication"
    end
```

Sources:
- [helm/nessie/values.yaml]()
- [docker/in_memory/docker-compose.yml]()
- [docker/all-in-one/docker-compose.yml]()
- [docker/catalog-auth-s3-otel/docker-compose.yml]()

## System Requirements

Before deploying Nessie, ensure your environment meets these requirements:

| Component | Requirement |
|-----------|-------------|
| Java      | Minimum Java 17, Java 21 recommended |
| CPU       | Minimum 4 CPUs, 8 CPUs recommended |
| Memory    | Minimum 4 GB RAM, 8 GB RAM recommended |
| Operating Systems | Linux (production), macOS (development), Windows (not supported) |

Sources:
- [site/in-dev/configuration.md:41-62]()
- [site/docs/downloads/index.md:62-63]()

## Docker Deployment

Docker is the simplest way to deploy Nessie, providing pre-configured images for various scenarios.

### Single Container Deployment

For a quick in-memory deployment:

```bash
docker run -p 19120:19120 -p 9000:9000 ghcr.io/projectnessie/nessie:0.104.1
```

The Nessie server exposes:
- Port 19120: API endpoint for client communications
- Port 9000: Management port for metrics and health checks

### Docker Compose Deployment

Nessie provides several Docker Compose examples for common deployment scenarios:

```mermaid
flowchart LR
    subgraph "Docker Compose Examples"
        direction TB
        All["All-in-One
        Comprehensive demo with Postgres, 
        Keycloak, Spark, CLI"]
        
        CatS3Auth["Catalog + S3 + Auth
        S3 catalog with Keycloak auth"]
        
        CLI["CLI Example
        Simple CLI integration"]
        
        HTTPS["NGINX HTTPS
        Secure TLS setup"]
        
        Backends["Storage Backends
        MongoDB, DynamoDB, etc."]
        
        Tel["Telemetry
        Jaeger tracing setup"]
    end
    
    Client["Client Applications"] --> All
    Client --> CatS3Auth
    Client --> CLI
    Client --> HTTPS
    Client --> Backends
    Client --> Tel
```

Sources:
- [docker/all-in-one/docker-compose.yml]()
- [docker/catalog-auth-s3-otel/docker-compose.yml]()
- [docker/cli/docker-compose.yml]()
- [docker/catalog-auth-s3/docker-compose.yml]()
- [docker/catalog-nginx-https/docker-compose.yml]()
- [docker/mongodb/docker-compose.yml]()
- [docker/dynamodb/docker-compose.yml]()
- [docker/telemetry/docker-compose.yml]()

#### Basic In-Memory Example

```bash
# Create a docker-compose.yml file
cat > docker-compose.yml << 'EOF'
version: '3'
services:
  nessie:
    image: ghcr.io/projectnessie/nessie:0.104.1
    ports:
      - "19120:19120"
      - "9000:9000"
    environment:
      - nessie.version.store.type=IN_MEMORY
EOF

# Start Nessie
docker-compose up
```

Sources:
- [docker/in_memory/docker-compose.yml]()

#### Authentication with Keycloak

```bash
# Create a docker-compose.yml file with Keycloak for authentication
cat > docker-compose.yml << 'EOF'
version: '3'
services:
  nessie:
    image: ghcr.io/projectnessie/nessie:0.104.1
    ports:
      - "19120:19120"
      - "9000:9000"
    depends_on:
      keycloak:
        condition: service_healthy
    environment:
      NESSIE_VERSION_STORE_TYPE: IN_MEMORY
      NESSIE_SERVER_AUTHENTICATION_ENABLED: true
      QUARKUS_OIDC_AUTH_SERVER_URL: http://keycloak:8080/realms/iceberg
      QUARKUS_OIDC_CLIENT_ID: client1
      QUARKUS_OIDC_TOKEN_ISSUER: http://127.0.0.1:8080/realms/iceberg
  
  keycloak:
    image: quay.io/keycloak/keycloak:26.2.4
    ports:
      - "8080:8080"
    environment:
      KC_BOOTSTRAP_ADMIN_USERNAME: admin
      KC_BOOTSTRAP_ADMIN_PASSWORD: admin
    volumes:
      - ./config:/opt/keycloak/data/import
    command: [
      "start-dev",
      "--features=token-exchange",
      "--import-realm",
      "--health-enabled=true"
    ]
EOF

# Start Nessie with Keycloak
docker-compose up
```

Sources:
- [docker/authn-keycloak/docker-compose.yml]()

#### Complete Data Lake Setup

For a comprehensive setup with S3 object storage, authentication, and observability:

```bash
# Use the catalog-auth-s3-otel example
docker-compose -f docker/catalog-auth-s3-otel/docker-compose.yml up
```

This setup includes:
- Nessie server with catalog service
- MinIO (S3-compatible object storage)
- Keycloak for authentication
- Jaeger for tracing
- Prometheus for metrics
- Grafana for dashboards

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml]()
- [docker/all-in-one/docker-compose.yml]()

### Docker Configuration Options

Configure Nessie in Docker using environment variables:

```bash
docker run -p 19120:19120 \
  --env NESSIE_VERSION_STORE_TYPE=JDBC \
  --env QUARKUS_DATASOURCE_POSTGRESQL_JDBC_URL="jdbc:postgresql://host.com:5432/db" \
  --env QUARKUS_DATASOURCE_POSTGRESQL_USERNAME="postgres" \
  --env QUARKUS_DATASOURCE_POSTGRESQL_PASSWORD="postgres" \
  ghcr.io/projectnessie/nessie
```

Note: Environment variable names are derived from the property names by converting to uppercase and replacing dots with underscores. For example, `nessie.version.store.type` becomes `NESSIE_VERSION_STORE_TYPE`.

Sources:
- [site/in-dev/configuration.md:12-38]()

## Kubernetes Deployment with Helm

Nessie provides a Helm chart for deploying on Kubernetes clusters.

### Installing the Helm Chart

```bash
# Add the Nessie Helm repository
helm repo add nessie https://charts.projectnessie.org/
helm repo update

# Install Nessie with default settings
helm install my-nessie nessie/nessie

# Install Nessie with custom values
helm install my-nessie nessie/nessie -f my-values.yaml
```

### Helm Chart Structure

```mermaid
flowchart TD
    subgraph "Helm Chart Components"
        Deployment["deployment.yaml
        Main Nessie server pod"]
        
        ConfigMap["configmap.yaml
        Configuration properties"]
        
        Service["service.yaml
        Kubernetes services"]
        
        Storage["storage.yaml
        PVCs for RocksDB/logs"]
        
        Ingress["ingress.yaml
        External access"]
        
        SA["serviceaccount.yaml
        Service account"]
        
        HPA["hpa.yaml
        Autoscaling"]
        
        SM["servicemonitor.yaml
        Prometheus integration"]
    end
    
    Values["values.yaml
    Configuration options"] --> ConfigMap
    Values --> Deployment
    Values --> Service
    Values --> Storage
    Values --> Ingress
    Values --> SA
    Values --> HPA
    Values --> SM
    
    ConfigMap --> Deployment
    SA --> Deployment
    Storage --> Deployment
    
    Deployment --> Service
    Service --> Ingress
    Deployment --> HPA
    Service --> SM
```

Sources:
- [helm/nessie/templates/deployment.yaml]()
- [helm/nessie/templates/configmap.yaml]()
- [helm/nessie/templates/service.yaml]()
- [helm/nessie/templates/storage.yaml]()
- [helm/nessie/templates/ingress.yaml]()
- [helm/nessie/templates/serviceaccount.yaml]()
- [helm/nessie/templates/hpa.yaml]()
- [helm/nessie/templates/servicemonitor.yaml]()

### Key Helm Chart Configuration Options

Below are the most important configuration options in `values.yaml`:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of Nessie server replicas | `1` |
| `versionStoreType` | Backend storage type (IN_MEMORY, ROCKSDB, JDBC2, MONGODB2, etc.) | `IN_MEMORY` |
| `image.repository` | Nessie server image repository | `ghcr.io/projectnessie/nessie` |
| `image.tag` | Nessie server image tag | Chart version |
| `service.type` | Kubernetes service type | `ClusterIP` |
| `ingress.enabled` | Enable Kubernetes ingress | `false` |
| `persistence.enabled` | Enable persistent storage (for RocksDB) | `false` |
| `catalog.enabled` | Enable catalog service | `false` |
| `catalog.iceberg.defaultWarehouse` | Default warehouse name for catalog | `""` |
| `authentication.enabled` | Enable authentication | `false` |
| `metrics.enabled` | Enable metrics collection | `true` |
| `tracing.enabled` | Enable distributed tracing | `false` |

For storage-specific configuration, refer to the respective sections in the `values.yaml` file:
- `rocksdb` - RocksDB settings
- `jdbc` - JDBC (PostgreSQL, MySQL, etc.) settings
- `mongodb` - MongoDB settings
- `dynamodb` - DynamoDB settings
- `cassandra` - Cassandra settings
- `bigtable` - Google BigTable settings

Sources:
- [helm/nessie/values.yaml]()
- [helm/nessie/ci/inmemory-values.yaml]()
- [helm/nessie/ci/rocksdb-values.yaml]()

### Example Helm Values File

```yaml
# Example values.yaml for PostgreSQL backend with catalog service
versionStoreType: JDBC2
replicaCount: 2

jdbc:
  jdbcUrl: jdbc:postgresql://postgres-svc:5432/nessie
  secret:
    name: nessie-db-creds
    username: username
    password: password

catalog:
  enabled: true
  iceberg:
    defaultWarehouse: warehouse1
    warehouses:
    - name: warehouse1
      location: s3://my-bucket/warehouse
  
  storage:
    s3:
      defaultOptions:
        region: us-west-2
        authType: STATIC
        accessKeySecret:
          name: nessie-s3-creds
          awsAccessKeyId: aws_access_key_id
          awsSecretAccessKey: aws_secret_access_key

authentication:
  enabled: true
  oidcAuthServerUrl: https://keycloak.example.com/realms/nessie
  oidcClientId: nessie-server

metrics:
  enabled: true
  tags:
    service: nessie
    environment: production
```

Sources:
- [helm/nessie/values.yaml]()

## Standalone JAR Deployment

For environments without containers, deploy Nessie as a standalone JAR:

```bash
# Download the Nessie server JAR
curl -L -o nessie-quarkus-0.104.1-runner.jar \
  https://github.com/projectnessie/nessie/releases/download/nessie-0.104.1/nessie-quarkus-0.104.1-runner.jar

# Start Nessie with default settings (in-memory backend)
java -jar nessie-quarkus-0.104.1-runner.jar

# Start Nessie with PostgreSQL backend
java -Dnessie.version.store.type=JDBC2 \
  -Dnessie.version.store.persist.jdbc.datasource=postgresql \
  -Dquarkus.datasource.postgresql.jdbc.url=jdbc:postgresql://localhost:5432/nessie \
  -Dquarkus.datasource.postgresql.username=postgres \
  -Dquarkus.datasource.postgresql.password=postgres \
  -jar nessie-quarkus-0.104.1-runner.jar
```

Sources:
- [site/docs/downloads/index.md:62-68]()
- [servers/quarkus-server/src/main/resources/application.properties]()

## Configuration Reference

Nessie's configuration is controlled through properties that can be set via:
- Environment variables in Docker/Kubernetes
- System properties when running the JAR
- `application.properties` file

### Core Configuration Options

| Property | Description | Default |
|----------|-------------|---------|
| `nessie.version.store.type` | Version store backend type | `IN_MEMORY` |
| `nessie.server.default-branch` | Default branch name | `main` |
| `quarkus.http.port` | API port | `19120` |
| `quarkus.management.port` | Management port | `9000` |
| `nessie.server.authentication.enabled` | Enable authentication | `false` |
| `nessie.server.authorization.enabled` | Enable authorization | `false` |

### Authentication Configuration

| Property | Description | Default |
|----------|-------------|---------|
| `quarkus.oidc.auth-server-url` | OIDC server URL | |
| `quarkus.oidc.client-id` | OIDC client ID | |
| `quarkus.oidc.credentials.secret` | OIDC client secret | |
| `quarkus.oidc.token.issuer` | OIDC token issuer | |

### Catalog Service Configuration

| Property | Description | Default |
|----------|-------------|---------|
| `nessie.catalog.default-warehouse` | Default warehouse name | |
| `nessie.catalog.warehouses.<name>.location` | Warehouse location URI | |
| `nessie.catalog.service.s3.default-options.*` | S3 settings | |
| `nessie.catalog.service.gcs.default-options.*` | GCS settings | |
| `nessie.catalog.service.adls.default-options.*` | ADLS settings | |

Sources:
- [servers/quarkus-server/src/main/resources/application.properties]()

## Monitoring and Observability

Nessie provides comprehensive monitoring and observability features:

```mermaid
flowchart TD
    subgraph "Observability Components"
        direction TB
        Metrics["Metrics
        Prometheus Endpoint
        /q/metrics"]
        
        Health["Health Checks
        Readiness & Liveness
        /q/health"]
        
        Logging["Logging
        Console & File"]
        
        Tracing["Distributed Tracing
        OpenTelemetry/Jaeger"]
        
        Events["Events System
        Catalog Events"]
    end
    
    Prometheus["Prometheus"] --> Metrics
    Grafana["Grafana"] --> Prometheus
    
    K8s["Kubernetes"] --> Health
    
    Jaeger["Jaeger"] --> Tracing
    
    Processor["Event Processor"] --> Events
```

### Metrics

Nessie exposes Prometheus metrics at `/q/metrics` on the management port (default: 9000). Enable metrics with:

```yaml
# In Helm values.yaml
metrics:
  enabled: true
  tags:
    service: nessie
    environment: production
```

### Logging

Configure logging with:

```yaml
# In Helm values.yaml
log:
  level: INFO
  console:
    enabled: true
    json: false
    format: "%d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%c{3.}] (%t) %s%e%n"
  file:
    enabled: true
    json: false
    fileName: nessie.log
    rotation:
      maxFileSize: 100Mi
      maxBackupIndex: 5
```

### Tracing

Enable distributed tracing with:

```yaml
# In Helm values.yaml
tracing:
  enabled: true
  endpoint: http://jaeger:4317
  sample: all  # all, none, or a ratio like 0.1
  attributes:
    service.name: nessie
```

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml]()
- [docker/telemetry/docker-compose.yml]()
- [helm/nessie/values.yaml]()

## Security Configuration

### Authentication Setup

Nessie supports OpenID Connect (OIDC) for authentication. Examples of supported providers:

1. **Keycloak**:
```yaml
# In Docker Compose
environment:
  - nessie.server.authentication.enabled=true
  - quarkus.oidc.auth-server-url=http://keycloak:8080/realms/iceberg
  - quarkus.oidc.client-id=client1
  - quarkus.oidc.token.issuer=http://127.0.0.1:8080/realms/iceberg
```

2. **Authelia**:
```yaml
# In Docker Compose
environment:
  NESSIE_SERVER_AUTHENTICATION_ENABLED: true
  QUARKUS_OIDC_AUTH_SERVER_URL: http://authelia:9091
  QUARKUS_OIDC_CLIENT_ID: nessie-client
  QUARKUS_OIDC_CREDENTIALS_SECRET: s3cr3t
```

Sources:
- [docker/authn-keycloak/docker-compose.yml]()
- [docker/authn-authelia/docker-compose.yml]()

### Authorization Rules

Nessie provides fine-grained authorization with CEL (Common Expression Language) rules:

```yaml
# In Docker Compose
environment:
  - nessie.server.authorization.enabled=true
  - nessie.server.authorization.rules.client1=role=='service-account-client1'
  - nessie.server.authorization.rules.client2=role=='service-account-client2' && !path.startsWith('sales')
  - nessie.server.authorization.rules.client3=role=='service-account-client3' && !path.startsWith('eng')
```

Available variables in rule expressions:
- `op`: Operation type (e.g., `VIEW_REFERENCE`, `COMMIT_CHANGE_AGAINST_REFERENCE`)
- `role`: User's role
- `ref`: Branch/tag name
- `path`: Content key path

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:104-111]()
- [servers/quarkus-server/src/main/resources/application.properties:138-178]()

### Secrets Management

Nessie supports various ways to manage secrets:

1. **Environment Variables**: Directly in container environments
2. **Java Keystore**: For standalone deployments
3. **External Secrets Managers**:
   - Hashicorp Vault
   - AWS Secrets Manager
   - Google Cloud Secret Manager
   - Azure Key Vault

Example with Vault:

```properties
# Reference secrets with URN notation
nessie.catalog.service.s3.default-options.access-key=urn:nessie-secret:vault:secret/nessie-secrets/s3
```

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:22-65]()
- [helm/nessie/values.yaml:373-389]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Server won't start | Check Java version (minimum Java 17), verify OS compatibility |
| Connection refused | Ensure ports 19120 and 9000 are accessible |
| Authentication failure | Verify OIDC configuration, check token issuer URL |
| Database connection error | Check database credentials and connection string |
| Out of memory | Increase JVM heap size with `-Xmx` option |

Health check endpoints:
- `/q/health/live`: Liveness check
- `/q/health/ready`: Readiness check
- `/q/metrics`: Prometheus metrics

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:112-116]()
- [helm/nessie/templates/deployment.yaml:132-152]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docker/README.md](docker/README.md)
- [docker/all-in-one/docker-compose.yml](docker/all-in-one/docker-compose.yml)
- [docker/authn-authelia/docker-compose.yml](docker/authn-authelia/docker-compose.yml)
- [docker/authn-keycloak/docker-compose.yml](docker/authn-keycloak/docker-compose.yml)
- [docker/catalog-auth-s3-otel/docker-compose.yml](docker/catalog-auth-s3-otel/docker-compose.yml)
- [docker/catalog-auth-s3/docker-compose.yml](docker/catalog-auth-s3/docker-compose.yml)
- [docker/catalog-nginx-https/docker-compose.yml](docker/catalog-nginx-https/docker-compose.yml)
- [docker/cli/docker-compose.yml](docker/cli/docker-compose.yml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/dynamodb/docker-compose.yml](docker/dynamodb/docker-compose.yml)
- [docker/in_memory/docker-compose.yml](docker/in_memory/docker-compose.yml)
- [docker/mongodb/docker-compose.yml](docker/mongodb/docker-compose.yml)
- [docker/telemetry/docker-compose.yml](docker/telemetry/docker-compose.yml)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version](testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version)
- [testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version](testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version)
- [testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version](testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version)
- [tools/dockerbuild/docker/Dockerfile-admintool](tools/dockerbuild/docker/Dockerfile-admintool)
- [tools/dockerbuild/docker/Dockerfile-cli](tools/dockerbuild/docker/Dockerfile-cli)
- [tools/dockerbuild/docker/Dockerfile-gctool](tools/dockerbuild/docker/Dockerfile-gctool)
- [tools/dockerbuild/docker/Dockerfile-server](tools/dockerbuild/docker/Dockerfile-server)
- [version.txt](version.txt)

</details>



This page details how to deploy Project Nessie using Docker containers. It covers basic usage, configuration options, and more advanced deployment scenarios with Docker Compose. For Kubernetes deployment, see [Kubernetes Deployment with Helm](3.2).

## Overview

Project Nessie provides official Docker images that allow you to quickly deploy and test Nessie servers with various configurations. Docker deployment is ideal for development, testing, and small production deployments where Kubernetes is not required.

```mermaid
flowchart TD
    subgraph "Docker Deployment Options"
        SingleContainer["Single Container<br>Basic deployment"]
        DockerCompose["Docker Compose<br>Multi-container deployment"]
        
        SingleContainer -->|"Simple setup"| BasicConfig["Basic Configuration<br>In-memory storage"]
        SingleContainer -->|"Persistence"| DBConfig["Database Configuration<br>MongoDB, PostgreSQL, etc."]
        
        DockerCompose -->|"Example templates"| Templates["Ready-to-use templates"]
        Templates -->|"Basic"| InMemory["In-Memory Storage"]
        Templates -->|"Persistence"| MongoDB["MongoDB Backend"]
        Templates -->|"Persistence"| DynamoDB["DynamoDB Backend"]
        Templates -->|"Authentication"| KeycloakAuth["Keycloak Authentication"]
        Templates -->|"Authentication"| AutheliaAuth["Authelia Authentication"]
        Templates -->|"Advanced"| CatalogS3["Catalog with S3 Storage"]
        Templates -->|"Advanced"| AllInOne["All-in-One Demo<br>(Nessie, DB, Auth, S3)"]
        Templates -->|"Monitoring"| Telemetry["Telemetry<br>(Prometheus, Jaeger)"]
        Templates -->|"HTTPS"| NginxHTTPS["Nginx with HTTPS"]
    end
```

Sources:
- [docker/README.md]()
- [README.md:26-31]()

## Docker Images

Nessie provides several Docker images for different components of the system:

```mermaid
flowchart LR
    subgraph "Nessie Docker Images"
        direction TB
        Server["nessie<br>Core Server"]
        CLI["nessie-cli<br>Command-line Interface"]
        GCTool["nessie-gc<br>Garbage Collection Tool"]
        AdminTool["nessie-server-admin<br>Admin Tool"]
    end

    subgraph "Container Registries"
        GHCR["ghcr.io/projectnessie"]
        Quay["quay.io/projectnessie"]
    end
    
    GHCR --> Server
    GHCR --> CLI
    GHCR --> GCTool
    GHCR --> AdminTool
    
    Quay --> Server
    Quay --> CLI
    Quay --> GCTool
    Quay --> AdminTool
```

Sources:
- [README.md:26-36]()
- [CHANGELOG.md:28-31]()
- [tools/dockerbuild/docker/Dockerfile-server]()
- [tools/dockerbuild/docker/Dockerfile-cli]()
- [tools/dockerbuild/docker/Dockerfile-gctool]()
- [tools/dockerbuild/docker/Dockerfile-admintool]()

### Image Repositories

Nessie Docker images are available in the following container registries:
- GitHub Container Registry: `ghcr.io/projectnessie/nessie`
- Quay.io: `quay.io/projectnessie/nessie`

> **Note**: Nessie has moved away from Docker Hub (`docker.io`). Recent releases are only available on GitHub Container Registry and Quay.io.

Sources:
- [README.md:28-31]()

### Available Images

| Image | Description | Usage |
|-------|-------------|-------|
| `ghcr.io/projectnessie/nessie` | Core Nessie server | Main server component |
| `ghcr.io/projectnessie/nessie-cli` | Command line interface | Client for interacting with Nessie server |
| `ghcr.io/projectnessie/nessie-gc` | Garbage collection tool | Manage data files in object storage |
| `ghcr.io/projectnessie/nessie-server-admin` | Server admin tool | Repository management and migration |

Sources:
- [README.md:40-42]()
- [CHANGELOG.md:588-590]()

### Container User

Nessie Docker images run as user `nessie` with UID 10000 and GID 10001. This is a security improvement over previous versions that ran as user `default` with UID 185 and GID 0.

Sources:
- [CHANGELOG.md:336-340]()
- [tools/dockerbuild/docker/Dockerfile-server:32-36]()

## Quick Start

The simplest way to start Nessie is with a single Docker command:

```bash
docker run -p 19120:19120 ghcr.io/projectnessie/nessie
```

This starts Nessie with the default in-memory configuration. The server will be accessible at http://localhost:19120.

For CLI usage:

```bash
docker run -it ghcr.io/projectnessie/nessie-cli
```

Sources:
- [README.md:33-36]()
- [docker/cli/docker-compose.yml:37-46]()

## Port Configuration

Nessie server exposes two ports:

- **19120**: API port (REST API endpoints)
- **9000**: Management port (health checks, metrics, etc.)

When running Nessie, you should map at least the API port:

```bash
docker run -p 19120:19120 -p 9000:9000 ghcr.io/projectnessie/nessie
```

Sources:
- [docker/in_memory/docker-compose.yml:20-26]()
- [docker/all-in-one/docker-compose.yml:71-79]()

## Configuration

Nessie can be configured using environment variables. All configuration properties follow the MicroProfile Config's mapping rules.

### Basic Configuration Examples

```bash
docker run -p 19120:19120 \
  -e NESSIE_VERSION_STORE_TYPE=IN_MEMORY \
  ghcr.io/projectnessie/nessie
```

Sources:
- [README.md:76-80]()
- [docker/in_memory/docker-compose.yml:20-27]()

### Version Store Configuration

One of the most important configuration options is the version store type, which determines where Nessie stores its metadata:

```mermaid
flowchart TD
    subgraph "Version Store Types"
        InMemory["IN_MEMORY<br>Ephemeral storage"]
        JDBC["JDBC/JDBC2<br>PostgreSQL, MySQL, etc."]
        MongoDB["MONGODB/MONGODB2<br>MongoDB database"]
        DynamoDB["DYNAMODB/DYNAMODB2<br>AWS DynamoDB"]
        Cassandra["CASSANDRA/CASSANDRA2<br>Apache Cassandra"]
    end
    
    Config["nessie.version.store.type"] --> InMemory
    Config --> JDBC
    Config --> MongoDB
    Config --> DynamoDB
    Config --> Cassandra
```

Sources:
- [CHANGELOG.md:380-387]()
- [docker/in_memory/docker-compose.yml:27]()
- [docker/mongodb/docker-compose.yml:29-31]()
- [docker/dynamodb/docker-compose.yml:29-34]()

#### In-Memory Store

```bash
docker run -p 19120:19120 \
  -e NESSIE_VERSION_STORE_TYPE=IN_MEMORY \
  ghcr.io/projectnessie/nessie
```

> **Warning**: In-memory storage is ephemeral. All data will be lost when the container stops.

Sources:
- [docker/in_memory/docker-compose.yml:26-27]()

#### MongoDB Store

```bash
docker run -p 19120:19120 \
  -e NESSIE_VERSION_STORE_TYPE=MONGODB \
  -e QUARKUS_MONGODB_DATABASE=nessie \
  -e QUARKUS_MONGODB_CONNECTION_STRING=mongodb://username:password@mongo-host:27017 \
  ghcr.io/projectnessie/nessie
```

Sources:
- [docker/mongodb/docker-compose.yml:28-31]()

#### PostgreSQL (JDBC) Store

```bash
docker run -p 19120:19120 \
  -e NESSIE_VERSION_STORE_TYPE=JDBC \
  -e NESSIE_VERSION_STORE_PERSIST_JDBC_DATASOURCE=postgresql \
  -e QUARKUS_DATASOURCE_POSTGRESQL_JDBC_URL=jdbc:postgresql://postgres-host:5432/nessie \
  -e QUARKUS_DATASOURCE_POSTGRESQL_USERNAME=postgres \
  -e QUARKUS_DATASOURCE_POSTGRESQL_PASSWORD=postgres \
  ghcr.io/projectnessie/nessie
```

Sources:
- [docker/all-in-one/docker-compose.yml:89-93]()

#### DynamoDB Store

```bash
docker run -p 19120:19120 \
  -e NESSIE_VERSION_STORE_TYPE=DYNAMODB \
  -e QUARKUS_DYNAMODB_ENDPOINT_OVERRIDE=http://dynamodb-host:8000 \
  -e QUARKUS_DYNAMODB_AWS_REGION=us-west-2 \
  -e QUARKUS_DYNAMODB_AWS_CREDENTIALS_TYPE=STATIC \
  -e QUARKUS_DYNAMODB_AWS_CREDENTIALS_STATIC_PROVIDER_ACCESS_KEY_ID=access-key \
  -e QUARKUS_DYNAMODB_AWS_CREDENTIALS_STATIC_PROVIDER_SECRET_ACCESS_KEY=secret-key \
  ghcr.io/projectnessie/nessie
```

Sources:
- [docker/dynamodb/docker-compose.yml:29-34]()

### Authentication Configuration

Nessie supports authentication using OpenID Connect (OIDC). By default, authentication is disabled.

#### Enabling Authentication (Keycloak Example)

```bash
docker run -p 19120:19120 \
  -e NESSIE_SERVER_AUTHENTICATION_ENABLED=true \
  -e QUARKUS_OIDC_AUTH_SERVER_URL=http://keycloak-host:8080/realms/nessie \
  -e QUARKUS_OIDC_CLIENT_ID=nessie \
  ghcr.io/projectnessie/nessie
```

Sources:
- [README.md:64-68]()
- [docker/authn-keycloak/docker-compose.yml:37-42]()
- [docker/catalog-auth-s3/docker-compose.yml:80-86]()

### Catalog Configuration

To enable the Nessie catalog service for Iceberg tables:

```bash
docker run -p 19120:19120 \
  -e NESSIE_CATALOG_DEFAULT_WAREHOUSE=warehouse \
  -e NESSIE_CATALOG_WAREHOUSES_WAREHOUSE_LOCATION=s3://bucket/ \
  -e NESSIE_CATALOG_SERVICE_S3_DEFAULT_OPTIONS_REGION=us-east-1 \
  -e NESSIE_CATALOG_SERVICE_S3_DEFAULT_OPTIONS_ACCESS_KEY=urn:nessie-secret:quarkus:nessie.catalog.secrets.access-key \
  -e NESSIE_CATALOG_SECRETS_ACCESS_KEY_NAME=access-key \
  -e NESSIE_CATALOG_SECRETS_ACCESS_KEY_SECRET=secret-key \
  -e NESSIE_CATALOG_SERVICE_S3_DEFAULT_OPTIONS_ENDPOINT=http://s3-host:9000/ \
  ghcr.io/projectnessie/nessie
```

Sources:
- [docker/catalog-auth-s3/docker-compose.yml:87-97]()
- [docker/all-in-one/docker-compose.yml:102-110]()

## Docker Compose Deployment

For more complex deployments, Nessie provides several Docker Compose templates in the [docker](https://github.com/projectnessie/nessie/tree/main/docker) directory.

### Example Templates

| Template | Description |
|----------|-------------|
| `in_memory` | Basic Nessie with in-memory storage |
| `mongodb` | Nessie with MongoDB backend |
| `dynamodb` | Nessie with DynamoDB backend |
| `authn-keycloak` | Nessie with Keycloak authentication |
| `authn-authelia` | Nessie with Authelia authentication |
| `catalog-auth-s3` | Nessie with catalog, auth, and S3 storage |
| `catalog-auth-s3-otel` | Adds OpenTelemetry (Jaeger) to catalog setup |
| `catalog-nginx-https` | Nessie with Nginx HTTPS proxy |
| `all-in-one` | Complete demo with Nessie, PostgreSQL, Keycloak, MinIO, etc. |
| `cli` | Nessie with CLI container |
| `telemetry` | Nessie with observability tools |

Sources:
- [docker/README.md:1-105]()

### Basic In-Memory Deployment

```bash
docker-compose -f docker/in_memory/docker-compose.yml up
```

Sources:
- [docker/README.md:51-55]()
- [docker/in_memory/docker-compose.yml]()

### MongoDB Deployment

```bash
docker-compose -f docker/mongodb/docker-compose.yml up
```

This sets up two containers:
- Nessie server with MongoDB backend
- MongoDB database

Sources:
- [docker/README.md:34-42]()
- [docker/mongodb/docker-compose.yml]()

### Authentication with Keycloak

```bash
docker-compose -f docker/authn-keycloak/docker-compose.yml up
```

This sets up two containers:
- Nessie server with authentication enabled
- Keycloak server with a preconfigured realm

Sources:
- [docker/README.md:61-69]()
- [docker/authn-keycloak/docker-compose.yml]()

### Catalog with S3 and Authentication

```bash
docker-compose -f docker/catalog-auth-s3/docker-compose.yml up
```

This sets up a more complex environment:
- Nessie server with catalog and authentication
- Keycloak for authentication
- MinIO for S3-compatible storage

Sources:
- [docker/catalog-auth-s3/docker-compose.yml]()

### All-in-One Demo Environment

```bash
docker-compose -f docker/all-in-one/docker-compose.yml up
```

This is a comprehensive demo environment that includes:
- Nessie server with JDBC (PostgreSQL) backend
- PostgreSQL database
- Keycloak for authentication
- MinIO for S3-compatible storage
- Prometheus and Grafana for monitoring
- Jaeger for tracing
- Spark SQL server for testing
- Nessie CLI container

Sources:
- [docker/all-in-one/docker-compose.yml]()
- [docker/README.md:21-33]()

## Advanced Topics

### Health Checks

Nessie Docker images include health checks to verify the server is running properly. The health check endpoint is available at:

```
http://localhost:9000/q/health
```

Docker Compose examples use this for service dependencies:

```yaml
healthcheck:
  test: "exec 3<>/dev/tcp/localhost/9000 && echo -e 'GET /q/health HTTP/1.1\\r\\nHost: localhost\\r\\nConnection: close\\r\\n\\r\\n' >&3 && cat <&3 | grep -q '200 OK'"
  interval: 5s
  timeout: 2s
  retries: 15
```

Sources:
- [docker/in_memory/docker-compose.yml:26-27]()
- [docker/authn-keycloak/docker-compose.yml:43-47]()

### Telemetry and Monitoring

Nessie can be configured to export telemetry data using OpenTelemetry:

```bash
docker-compose -f docker/telemetry/docker-compose.yml up
```

This includes:
- Nessie server with OpenTelemetry configured
- Jaeger for trace collection and visualization

Sources:
- [docker/telemetry/docker-compose.yml]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:100-113]()

### HTTPS with Nginx

For production deployments, you may want to add HTTPS support using Nginx:

```bash
docker-compose -f docker/catalog-nginx-https/docker-compose.yml up
```

This sets up:
- Nessie server
- Nginx as a reverse proxy with HTTPS support
- MinIO for S3-compatible storage

Sources:
- [docker/catalog-nginx-https/docker-compose.yml]()

### CLI Container

You can run the Nessie CLI in a Docker container:

```bash
docker-compose -f docker/cli/docker-compose.yml up
```

Or interactively:

```bash
docker-compose -f docker/cli/docker-compose.yml run nessie-cli
```

Sources:
- [docker/cli/docker-compose.yml]()
- [CHANGELOG.md:587-589]()

## Building Custom Docker Images

If you need to build custom Nessie Docker images:

```bash
./gradlew :nessie-quarkus:clean :nessie-quarkus:quarkusBuild
docker build -f ./tools/dockerbuild/docker/Dockerfile-server -t nessie-custom:latest ./servers/quarkus-server
```

Sources:
- [README.md:125-128]()

## Troubleshooting

### Common Issues

#### Container User Permissions

Nessie Docker images run as user `nessie` (UID 10000, GID 10001). If mounting volumes, ensure proper permissions are set.

Sources:
- [CHANGELOG.md:336-340]()
- [tools/dockerbuild/docker/Dockerfile-server:32-36]()

#### Environment Variable Naming

When passing configuration via environment variables, follow MicroProfile Config's mapping rules:
- Replace dots (`.`) with underscores (`_`)
- Use uppercase for all characters

Sources:
- [README.md:143-145]()

---

# Page: Kubernetes Deployment with Helm

# Kubernetes Deployment with Helm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [helm/nessie/ci/inmemory-values.yaml](helm/nessie/ci/inmemory-values.yaml)
- [helm/nessie/templates/NOTES.txt](helm/nessie/templates/NOTES.txt)
- [helm/nessie/templates/_helpers.tpl](helm/nessie/templates/_helpers.tpl)
- [helm/nessie/templates/configmap.yaml](helm/nessie/templates/configmap.yaml)
- [helm/nessie/templates/deployment.yaml](helm/nessie/templates/deployment.yaml)
- [helm/nessie/templates/hpa.yaml](helm/nessie/templates/hpa.yaml)
- [helm/nessie/templates/ingress.yaml](helm/nessie/templates/ingress.yaml)
- [helm/nessie/templates/service.yaml](helm/nessie/templates/service.yaml)
- [helm/nessie/templates/serviceaccount.yaml](helm/nessie/templates/serviceaccount.yaml)
- [helm/nessie/templates/servicemonitor.yaml](helm/nessie/templates/servicemonitor.yaml)
- [helm/nessie/templates/storage.yaml](helm/nessie/templates/storage.yaml)
- [helm/nessie/templates/tests/test-connection.yaml](helm/nessie/templates/tests/test-connection.yaml)
- [helm/nessie/tests/configmap_test.yaml](helm/nessie/tests/configmap_test.yaml)
- [helm/nessie/values.yaml](helm/nessie/values.yaml)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [version.txt](version.txt)

</details>



This document provides comprehensive guidance on deploying Project Nessie on Kubernetes using the official Helm chart. It covers installation procedures, configuration options, architecture diagrams, common usage patterns, and troubleshooting tips to help users successfully deploy and manage Nessie in Kubernetes environments.

For general information about Nessie's capabilities and features, see [Overview](#1). For Docker-based deployment options, see [Docker Deployment](#3.1).

## Prerequisites

Before deploying Nessie on Kubernetes, ensure you have:

- A Kubernetes cluster (version 1.19+)
- Helm 3 installed
- Required storage resources for your chosen version store type
- Namespace creation privileges
- (Optional) Ingress controller for external access
- (Optional) Prometheus Operator for monitoring with ServiceMonitor

Sources:
- [helm/nessie/README.md:42-60]()
- [helm/nessie/Chart.yaml:17-38]()

## Installation

### Adding the Helm Repository

```bash
helm repo add nessie-helm https://charts.projectnessie.org
helm repo update
```

### Basic Installation

```bash
# Create a namespace
kubectl create namespace nessie-ns

# Install Nessie with default values
helm install nessie nessie-helm/nessie --namespace nessie-ns
```

### Using Custom Configuration

Create a values file (e.g., `my-values.yaml`) with your custom configuration:

```bash
helm install nessie nessie-helm/nessie --namespace nessie-ns -f my-values.yaml
```

### Verifying the Installation

```bash
kubectl get pods -n nessie-ns
kubectl get svc -n nessie-ns
```

Sources:
- [helm/nessie/README.md:42-60]()
- [helm/nessie/templates/NOTES.txt:19-38]()

## Architecture

### Deployment Components

Below is a high-level diagram of Nessie's deployment architecture in Kubernetes:

```mermaid
flowchart TB
    subgraph "Kubernetes Cluster"
        subgraph "Nessie Namespace"
            NessiePods["Nessie Pods"]
            NessieConfigMap["ConfigMap\napplication.properties"]
            PVCs["Persistent Volumes\n(for RocksDB or logs)"]
            
            subgraph "Services"
                NessieService["Nessie Service\nport: 19120"]
                ManagementService["Management Service\nport: 9000"]
            end
            
            NessieSecret["Secrets\n(Credentials for external services)"]
        end
        
        Ingress["Ingress\n(Optional)"]
        ServiceMonitor["ServiceMonitor\n(Optional)"]
        
        HPA["HorizontalPodAutoscaler\n(Optional)"]
    end
    
    ExternalStorage["External Storage\n(DynamoDB, MongoDB, etc.)"]
    ObjectStorage["Object Storage\n(S3, GCS, ADLS)"]
    
    Clients["Clients\n(Spark, Flink, Trino, etc.)"]
    
    Ingress --> NessieService
    NessieService --> NessiePods
    ManagementService --> NessiePods
    ServiceMonitor --> ManagementService
    
    NessiePods --> NessieConfigMap
    NessiePods --> NessieSecret
    NessiePods --> PVCs
    
    HPA --> NessiePods
    
    NessiePods -.-> ExternalStorage
    NessiePods -.-> ObjectStorage
    
    Clients --> Ingress
    Clients -.-> NessieService
```

Sources:
- [helm/nessie/templates/deployment.yaml:19-194]()
- [helm/nessie/templates/service.yaml:1-118]()
- [helm/nessie/templates/configmap.yaml:1-230]()
- [helm/nessie/templates/ingress.yaml:1-76]()
- [helm/nessie/templates/hpa.yaml:1-66]()

### Internal Architecture

```mermaid
flowchart TB
    subgraph "Nessie Pod"
        API["REST API\n(port 19120)"]
        Management["Management API\n(port 9000)"]
        VersionStore["VersionStore"]
        Auth["Authentication/\nAuthorization"]
        Catalog["Catalog Service"]
        
        API --> VersionStore
        API --> Auth
        API --> Catalog
        Management --> VersionStore
    end
    
    subgraph "Version Store Types"
        INMEMORY["IN_MEMORY"]
        ROCKSDB["ROCKSDB"]
        JDBC2["JDBC2\n(PostgreSQL/MySQL/MariaDB)"]
        DYNAMODB2["DYNAMODB2"]
        MONGODB2["MONGODB2"]
        CASSANDRA2["CASSANDRA2"]
        BIGTABLE["BIGTABLE"]
    end
    
    subgraph "Storage Systems"
        S3["S3"]
        GCS["GCS"]
        ADLS["ADLS"]
    end
    
    VersionStore --> INMEMORY
    VersionStore --> ROCKSDB
    VersionStore --> JDBC2
    VersionStore --> DYNAMODB2
    VersionStore --> MONGODB2
    VersionStore --> CASSANDRA2
    VersionStore --> BIGTABLE
    
    Catalog --> S3
    Catalog --> GCS
    Catalog --> ADLS
```

Sources:
- [helm/nessie/values.yaml:117-121]()
- [README.md:22-56]()
- [CHANGELOG.md:395-417]()

## Configuration

The Nessie Helm chart provides extensive configuration options through values.yaml. Here are the main configuration categories:

### Basic Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of Nessie pods | `1` |
| `image.repository` | Nessie image repository | `ghcr.io/projectnessie/nessie` |
| `image.tag` | Nessie image tag | Chart version |
| `service.type` | Kubernetes service type | `ClusterIP` |
| `service.ports` | Service ports | `[{"name": "http", "number": 19120}]` |
| `managementService.portNumber` | Management port number | `9000` |
| `resources` | Pod resources requests/limits | `{}` |

Sources:
- [helm/nessie/values.yaml:17-36]()
- [helm/nessie/templates/deployment.yaml:62-69]()

### Version Store Configuration

Nessie supports several backend storage types for its version store. The version store type is specified with the `versionStoreType` parameter.

```yaml
# In-memory storage (for testing only)
versionStoreType: IN_MEMORY

# Other options:
# ROCKSDB - Uses local persistent storage
# JDBC2 - PostgreSQL, MySQL, or MariaDB
# DYNAMODB2 - AWS DynamoDB
# MONGODB2 - MongoDB
# CASSANDRA2 - Apache Cassandra
# BIGTABLE - Google Cloud Bigtable
```

Each version store type requires additional configuration:

#### ROCKSDB

```yaml
versionStoreType: ROCKSDB
rocksdb:
  storageClassName: standard
  storageSize: 1Gi
```

#### JDBC2 (PostgreSQL, MySQL, MariaDB)

```yaml
versionStoreType: JDBC2
jdbc:
  jdbcUrl: jdbc:postgresql://postgres:5432/nessie?currentSchema=nessie
  secret:
    name: jdbc-credentials
    username: username-key
    password: password-key
```

#### DYNAMODB2

```yaml
versionStoreType: DYNAMODB2
dynamodb:
  region: us-west-2
  profile: default  # Optional AWS profile
  secret:
    name: aws-credentials
    awsAccessKeyId: aws-key-id
    awsSecretAccessKey: aws-secret-key
```

#### MONGODB2

```yaml
versionStoreType: MONGODB2
mongodb:
  name: nessie
  connectionString: mongodb://mongodb:27017
  secret:
    name: mongodb-credentials
    username: mongodb-username
    password: mongodb-password
```

#### CASSANDRA2

```yaml
versionStoreType: CASSANDRA2
cassandra:
  keyspace: nessie
  contactPoints: cassandra:9042
  localDatacenter: datacenter1
  secret:
    name: cassandra-credentials
    username: cassandra-username
    password: cassandra-password
```

#### BIGTABLE

```yaml
versionStoreType: BIGTABLE
bigtable:
  projectId: my-gcp-project
  instanceId: nessie-bigtable
  appProfileId: default
  secret:
    name: bigtable-credentials
    key: service-account-json
```

Sources:
- [helm/nessie/values.yaml:116-220]()
- [helm/nessie/templates/configmap.yaml:36-144]()
- [CHANGELOG.md:380-386]()

### Catalog Service Configuration

The catalog service provides Iceberg REST API compatibility. To enable it:

```yaml
catalog:
  enabled: true
  iceberg:
    defaultWarehouse: warehouse1
    objectStoresHealthCheckEnabled: true
    warehouses:
    - name: warehouse1
      location: s3://my-bucket/warehouse
      configDefaults:
        io-impl: org.apache.iceberg.aws.s3.S3FileIO
    configDefaults:
      catalog-impl: org.apache.iceberg.nessie.NessieCatalog
```

For S3 storage configuration:

```yaml
catalog:
  storage:
    s3:
      defaultOptions:
        region: us-west-2
        endpoint: s3.amazonaws.com
        accessKeySecret:
          name: s3-credentials
          awsAccessKeyId: access-key
          awsSecretAccessKey: secret-key
```

For GCS storage:

```yaml
catalog:
  storage:
    gcs:
      defaultOptions:
        authType: SERVICE_ACCOUNT
        authCredentialsJsonSecret:
          name: gcs-credentials
          key: service-account-json
```

For ADLS storage:

```yaml
catalog:
  storage:
    adls:
      defaultOptions:
        authType: STORAGE_SHARED_KEY
        accountSecret:
          name: adls-credentials
          accountName: account-name
          accountKey: account-key
```

Sources:
- [helm/nessie/values.yaml:222-426]()
- [helm/nessie/templates/configmap.yaml:198-223]()
- [CHANGELOG.md:257-293]()

### Authentication and Authorization

Nessie supports OIDC-based authentication:

```yaml
authentication:
  enabled: true
  oidcAuthServerUrl: https://keycloak.example.com/realms/nessie
  oidcClientId: nessie
  oidcClientSecret:
    name: oidc-secret
    key: client-secret

authorization:
  enabled: true
  rules:
    rule1: |
      description: "Allow all operations for admins"
      expression: "'admin' in roles"
    rule2: |
      description: "Read-only for others"
      expression: "operation == 'GET_REFERENCE' || operation == 'GET_CONTENT'"
```

Sources:
- [helm/nessie/values.yaml:109-115]()
- [helm/nessie/templates/configmap.yaml:146-169]()
- [README.md:57-82]()

### Scaling and High Availability

Enable horizontal pod autoscaling:

```yaml
autoscaling:
  enabled: true
  minReplicas: 2
  maxReplicas: 5
  targetCPUUtilizationPercentage: 80
```

Configure deployment strategy:

```yaml
deploymentStrategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 1
    maxUnavailable: 0
```

Customize pod disruption budget (PDB):

```yaml
pdb:
  enabled: true
  minAvailable: 1
```

Sources:
- [helm/nessie/values.yaml:115-120]()
- [helm/nessie/templates/hpa.yaml:1-66]()
- [helm/nessie/templates/deployment.yaml:36-37]()
- [CHANGELOG.md:32-36]()

### Logging Configuration

Configure logging outputs and levels:

```yaml
log:
  level: INFO
  console:
    enabled: true
    threshold: INFO
    json: false
    format: "%d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%c{3.}] (%t) %s%e%n"
  file:
    enabled: true
    threshold: WARN
    json: false
    logsDir: /deployments/logs
    fileName: nessie.log
    rotation:
      maxFileSize: 100Mi
      maxBackupIndex: 5
  categories:
    org.projectnessie: DEBUG
```

Sources:
- [helm/nessie/values.yaml:40-115]()
- [helm/nessie/templates/configmap.yaml:46-94]()
- [CHANGELOG.md:389-397]()

### Metrics and Monitoring

Enable metrics collection and Prometheus integration:

```yaml
metrics:
  enabled: true
  tags:
    application: nessie
    environment: production

serviceMonitor:
  enabled: true
  interval: 15s
```

Sources:
- [helm/nessie/values.yaml:190-195]()
- [helm/nessie/templates/servicemonitor.yaml:1-49]()
- [helm/nessie/templates/configmap.yaml:190-196]()

## Example Configurations

### Minimal Testing Setup

```yaml
versionStoreType: IN_MEMORY
replicaCount: 1
service:
  type: ClusterIP
resources:
  requests:
    memory: 512Mi
    cpu: 500m
  limits:
    memory: 1Gi
    cpu: 1000m
```

### Production PostgreSQL Setup

```yaml
versionStoreType: JDBC2
jdbc:
  jdbcUrl: jdbc:postgresql://postgres.database:5432/nessie?currentSchema=nessie
  secret:
    name: postgres-credentials
    username: username
    password: password
replicaCount: 3
autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 10
resources:
  requests:
    memory: 2Gi
    cpu: 1
  limits:
    memory: 4Gi
    cpu: 2
ingress:
  enabled: true
  className: nginx
  hosts:
    - host: nessie.example.com
      paths:
        - /
```

### AWS Environment with DynamoDB and S3

```yaml
versionStoreType: DYNAMODB2
dynamodb:
  region: us-west-2
  secret:
    name: aws-credentials
    awsAccessKeyId: access-key-id
    awsSecretAccessKey: secret-access-key
catalog:
  enabled: true
  iceberg:
    defaultWarehouse: warehouse1
    warehouses:
    - name: warehouse1
      location: s3://my-bucket/warehouse
  storage:
    s3:
      defaultOptions:
        region: us-west-2
        accessKeySecret:
          name: aws-credentials
          awsAccessKeyId: access-key-id
          awsSecretAccessKey: secret-access-key
```

### Secure Setup with Authentication

```yaml
versionStoreType: MONGODB2
mongodb:
  name: nessie
  connectionString: mongodb://mongodb.database:27017
  secret:
    name: mongodb-credentials
    username: username
    password: password
authentication:
  enabled: true
  oidcAuthServerUrl: https://keycloak.example.com/realms/nessie
  oidcClientId: nessie
authorization:
  enabled: true
  rules:
    admin: |
      description: "Admin can do everything"
      expression: "'admin' in roles"
    reader: |
      description: "Readers can only read"
      expression: "operation.startsWith('GET_')"
```

Sources:
- [helm/nessie/ci/inmemory-values.yaml:1-149]()
- [helm/nessie/values.yaml:17-1500]()

## Upgrading

### Helm Chart Upgrades

To upgrade your Nessie deployment to a newer version:

```bash
helm repo update
helm upgrade nessie nessie-helm/nessie --namespace nessie-ns
```

For upgrades with custom values:

```bash
helm upgrade nessie nessie-helm/nessie --namespace nessie-ns -f my-values.yaml
```

### Compatibility Table

| From Version | To Version | Compatible |
|--------------|------------|------------|
| 0.61.0+ | 0.104.1+ | ✅ |
| 0.40.0+ | 0.60.0+ | ✅ |
| < 0.40.0 | 0.40.0+ | ❌ |

### Version Store Migration

When migrating between version store types, use the Nessie Server Admin Tool:

1. Export data from the current version store
2. Install Nessie with the new version store type
3. Import data into the new version store

For detailed migration instructions, see [Export and Import](#tools/export_import).

Sources:
- [site/docs/server-upgrade.md:1-55]()
- [CHANGELOG.md:8-55]()

## Troubleshooting

### Common Issues

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| Pods failing to start | Insufficient resources, configuration errors | Check pod events and logs |
| Connection errors | Network policies, incorrect endpoints | Verify network connectivity |
| Authentication failures | Misconfigured OIDC | Check OIDC server connectivity and credentials |
| Version store errors | Misconfigured backend storage | Verify storage backend configuration and connectivity |

### Accessing Logs

```bash
# Get pod logs
kubectl logs -n nessie-ns -l app.kubernetes.io/name=nessie

# Get specific pod logs with tail
kubectl logs -n nessie-ns nessie-pod-name --tail=100
```

### Checking Pod Status

```bash
# Describe pod for events and conditions
kubectl describe pod -n nessie-ns -l app.kubernetes.io/name=nessie

# Get pod environment variables
kubectl exec -n nessie-ns nessie-pod-name -- env
```

### Testing API Connectivity

```bash
# Forward port to local machine
kubectl port-forward -n nessie-ns svc/nessie 19120:19120

# Test API connectivity
curl http://localhost:19120/api/v2/health
```

### Checking Configuration

```bash
# View the ConfigMap
kubectl get cm -n nessie-ns nessie -o yaml

# Check application.properties
kubectl exec -n nessie-ns nessie-pod-name -- cat /deployments/config/application.properties
```

Sources:
- [helm/nessie/templates/NOTES.txt:1-38]()
- [helm/nessie/templates/deployment.yaml:19-194]()
- [README.md:113-147]()

## Best Practices

1. **Production Deployments**:
   - Use external version stores (JDBC2, DYNAMODB2, MONGODB2, CASSANDRA2, BIGTABLE)
   - Configure adequate resources and autoscaling
   - Enable authentication and authorization
   - Set up monitoring with metrics and health checks

2. **High Availability**:
   - Use multiple replicas with shared version store types
   - Configure pod disruption budgets
   - Use rolling update strategy
   - Deploy across multiple availability zones

3. **Security**:
   - Enable authentication with OIDC
   - Configure fine-grained authorization rules
   - Use secrets for storing credentials
   - Apply network policies to restrict access

4. **Performance**:
   - Choose the appropriate version store type for your workload
   - Allocate sufficient resources (CPU/memory)
   - Configure proper cache settings
   - Monitor performance metrics

Sources:
- [CHANGELOG.md:28-417]()
- [README.md:22-82]()
- [site/docs/releases.md:1-200]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/README.md](api/README.md)
- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [helm/nessie/ci/inmemory-values.yaml](helm/nessie/ci/inmemory-values.yaml)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [helm/nessie/templates/NOTES.txt](helm/nessie/templates/NOTES.txt)
- [helm/nessie/templates/_helpers.tpl](helm/nessie/templates/_helpers.tpl)
- [helm/nessie/templates/configmap.yaml](helm/nessie/templates/configmap.yaml)
- [helm/nessie/templates/deployment.yaml](helm/nessie/templates/deployment.yaml)
- [helm/nessie/templates/hpa.yaml](helm/nessie/templates/hpa.yaml)
- [helm/nessie/templates/ingress.yaml](helm/nessie/templates/ingress.yaml)
- [helm/nessie/templates/service.yaml](helm/nessie/templates/service.yaml)
- [helm/nessie/templates/serviceaccount.yaml](helm/nessie/templates/serviceaccount.yaml)
- [helm/nessie/templates/servicemonitor.yaml](helm/nessie/templates/servicemonitor.yaml)
- [helm/nessie/templates/storage.yaml](helm/nessie/templates/storage.yaml)
- [helm/nessie/templates/tests/test-connection.yaml](helm/nessie/templates/tests/test-connection.yaml)
- [helm/nessie/tests/configmap_test.yaml](helm/nessie/tests/configmap_test.yaml)
- [helm/nessie/values.yaml](helm/nessie/values.yaml)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)
- [site/docs/develop/rest.md](site/docs/develop/rest.md)
- [site/docs/downloads/index.md](site/docs/downloads/index.md)
- [site/docs/guides/ui.md](site/docs/guides/ui.md)
- [site/docs/img/uidemo.gif](site/docs/img/uidemo.gif)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/in-dev/configuration.md](site/in-dev/configuration.md)
- [site/in-dev/index-release.md](site/in-dev/index-release.md)
- [site/in-dev/index.md](site/in-dev/index.md)

</details>



This page provides detailed information about configuring the Nessie server and its components. It covers configuration options, environment variables, file-based configuration, and deployment methods. For information about deploying Nessie to different environments, see [Deployment Guide](#3), and for monitoring your Nessie deployment, see [Monitoring and Observability](#3.4).

## Configuration Methods

Nessie supports multiple methods to provide configuration:

```mermaid
flowchart TD
    subgraph "Configuration Methods"
        direction TB
        propFile["application.properties File"]
        envVars["Environment Variables"]
        cmdArgs["Command-Line Arguments"]
        helmValues["Helm Chart Values"]
        secrets["Secrets Management"]
    end
    
    subgraph "Deployment Types"
        docker["Docker Container"]
        k8s["Kubernetes"]
        jar["Standalone JAR"]
    end
    
    propFile --> jar
    envVars --> docker
    envVars --> k8s
    cmdArgs --> jar
    helmValues --> k8s
    secrets --> docker
    secrets --> k8s
    secrets --> jar
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:1-500](), [helm/nessie/values.yaml:1-30]()

### Property File

You can configure Nessie through a properties file when running as a standalone JAR.

### Environment Variables

Nessie can be configured using environment variables. The environment variable names are derived from the property names by:

1. Converting to uppercase
2. Replacing dots (`.`) with underscores (`_`)

For example, `nessie.version.store.type` becomes `NESSIE_VERSION_STORE_TYPE`.

### Helm Values

When deploying with Kubernetes, you can customize the Helm chart using the `values.yaml` file.

## Core Configuration Settings

The base configuration for Nessie includes settings for server behavior, default branch names, and HTTP settings.

### Server Settings

```properties
# Default branch name
nessie.server.default-branch=main

# Whether to send stack traces to clients (not recommended in production)
nessie.server.send-stacktrace-to-client=false

# HTTP port for the API
quarkus.http.port=19120

# Management port for health checks, metrics
quarkus.management.port=9000
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:17-21](), [servers/quarkus-server/src/main/resources/application.properties:315-356]()

## Version Store Configuration

The version store is the core storage system for Nessie's metadata. Nessie supports various backends for the version store.

```mermaid
flowchart LR
    config["nessie.version.store.type"] --> backends

    subgraph backends["Storage Backends"]
        inMem["IN_MEMORY<br>Development Only"]
        rocks["ROCKSDB<br>Single Node"]
        jdbc["JDBC2<br>PostgreSQL/MariaDB/MySQL"]
        mongo["MONGODB2<br>MongoDB"]
        dynamo["DYNAMODB2<br>Amazon DynamoDB"]
        cassandra["CASSANDRA2<br>Apache Cassandra"]
        bigtable["BIGTABLE<br>Google BigTable"]
    end
    
    subgraph persistent["Cache Configuration"]
        cacheFraction["cache-capacity-fraction-of-heap"]
        cacheFixed["cache-capacity-mb"]
        cacheMin["cache-capacity-fraction-min-size-mb"]
    end
    
    backends --> persistent
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:180-199](), [helm/nessie/values.yaml:116-121]()

### Version Store Types

Nessie supports the following storage backends:

| Version Store Type | Status | Suitable for Production | Notes |
|--------------------|--------|-------------------------|-------|
| `IN_MEMORY` | For development | No | In-memory storage that resets on restart |
| `ROCKSDB` | Stable | Yes (single node) | Local disk storage, not suitable for scaling horizontally |
| `JDBC2` | Stable | Yes | Works with PostgreSQL, MariaDB, MySQL |
| `MONGODB2` | Stable | Yes | MongoDB storage backend |
| `DYNAMODB2` | Beta | With caution | Amazon DynamoDB backend |
| `CASSANDRA2` | Experimental | With caution | Apache Cassandra backend |
| `BIGTABLE` | Stable | Yes | Google BigTable backend |

Sources: [servers/quarkus-server/src/main/resources/application.properties:180-185](), [site/in-dev/configuration.md:328-342]()

### Version Store Cache Configuration

Nessie uses object caching to improve performance. The cache can be configured in two ways:

1. **Fractional heap allocation**:
   ```properties
   # Use 70% of JVM heap, minus 256MB
   nessie.version.store.persist.cache-capacity-fraction-of-heap=0.7
   nessie.version.store.persist.cache-capacity-fraction-adjust-mb=256
   nessie.version.store.persist.cache-capacity-fraction-min-size-mb=64
   ```

2. **Fixed size allocation**:
   ```properties
   # Use a fixed size of 1GB
   nessie.version.store.persist.cache-capacity-mb=1024
   ```

Sources: [servers/quarkus-server/src/main/resources/application.properties:188-199](), [helm/nessie/values.yaml:602-616]()

### Backend-Specific Configuration

#### JDBC Configuration

```properties
# Select the datasource to use
nessie.version.store.persist.jdbc.datasource=postgresql

# PostgreSQL configuration
quarkus.datasource.postgresql.db-kind=postgresql
quarkus.datasource.postgresql.jdbc.url=jdbc:postgresql://localhost:5432/my_database
quarkus.datasource.postgresql.username=<username>
quarkus.datasource.postgresql.password=<password>
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:203-249](), [helm/nessie/values.yaml:182-193]()

#### RocksDB Configuration

```properties
# Directory for RocksDB files
nessie.version.store.persist.rocks.database-path=nessie-rocksdb
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:252](), [helm/nessie/values.yaml:138-149]()

#### MongoDB Configuration

```properties
# MongoDB database name
quarkus.mongodb.database=nessie
# Connection string
quarkus.mongodb.connection-string=mongodb://localhost:27017
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:255-259](), [helm/nessie/values.yaml:167-179]()

#### DynamoDB Configuration

```properties
# AWS Region
quarkus.dynamodb.aws.region=us-west-2
# Credentials type (DEFAULT uses environment credentials)
quarkus.dynamodb.aws.credentials.type=DEFAULT
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:262-266](), [helm/nessie/values.yaml:151-165]()

#### BigTable Configuration

```properties
# Google Cloud project ID
quarkus.google.cloud.project-id=my-project
# BigTable instance ID
nessie.version.store.persist.bigtable.instance-id=my-instance
# BigTable app profile ID
nessie.version.store.persist.bigtable.app-profile-id=default
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:279-295](), [helm/nessie/values.yaml:196-220]()

## Authentication and Authorization

Nessie supports OpenID Connect (OIDC) for authentication and Common Expression Language (CEL) for authorization rules.

```mermaid
flowchart TD
    auth["Authentication<br>nessie.server.authentication.enabled=true"] -->|OIDC| oidcConfig
    auth -->|Anonymous| anonymousPaths
    
    oidcConfig -->|"quarkus.oidc.auth-server-url"| authServer["OIDC Auth Server"]
    oidcConfig -->|"quarkus.oidc.client-id"| clientId["Client ID"]
    
    authz["Authorization<br>nessie.server.authorization.enabled=true"] --> rules["CEL Rules"]
    
    rules -->|"op=='VIEW_REFERENCE'"| viewRef["View References"]
    rules -->|"op=='COMMIT_CHANGE_AGAINST_REFERENCE'"| commit["Commit Changes"]
    rules -->|"role=='admin_user'"| adminRole["Admin Role"]
    rules -->|"ref.startsWith('allowedBranch')"| refPattern["Reference Pattern"]
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:138-178](), [servers/quarkus-server/src/main/resources/application.properties:328-345](), [helm/nessie/values.yaml:657-678]()

### Authentication Configuration

To enable authentication:

```properties
# Enable authentication
nessie.server.authentication.enabled=true

# OIDC configuration
quarkus.oidc.auth-server-url=https://keycloak.example.com/auth/realms/nessie
quarkus.oidc.client-id=nessie-client
quarkus.oidc.credentials.secret=client-secret

# Anonymous access paths
nessie.server.authentication.anonymous-paths=/iceberg/v1/oauth/tokens,/nessie-openapi/openapi.yaml
nessie.server.authentication.anonymous-path-prefixes=/tree,/content
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:328-352](), [helm/nessie/values.yaml:657-669]()

### Authorization Configuration

Nessie uses Common Expression Language (CEL) expressions for authorization rules:

```properties
# Enable authorization
nessie.server.authorization.enabled=true
nessie.server.authorization.type=CEL

# Example rules
nessie.server.authorization.rules.allow_branch_listing=op=='VIEW_REFERENCE' && role.startsWith('test_user') && ref.startsWith('allowedBranch')
nessie.server.authorization.rules.allow_commits=op=='COMMIT_CHANGE_AGAINST_REFERENCE' && role.startsWith('test_user') && ref.startsWith('allowedBranch')
nessie.server.authorization.rules.allow_all=op in ['VIEW_REFERENCE','CREATE_REFERENCE'] && role=='admin_user'
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:149-177](), [helm/nessie/values.yaml:671-678]()

## Catalog Service Configuration

The Nessie Catalog Service provides integration with Apache Iceberg and object storage systems for data files.

```mermaid
flowchart TD
    catalog["Nessie Catalog<br>nessie.catalog.enabled=true"] --> warehouse["Warehouses"]
    catalog --> objectStores["Object Stores"]
    
    warehouse -->|"nessie.catalog.default-warehouse"| defaultWarehouse["Default Warehouse"]
    warehouse -->|"nessie.catalog.warehouses.[name]"| namedWarehouses["Named Warehouses"]
    
    namedWarehouses --> location["location=s3://bucket/path"]
    namedWarehouses --> configDefaults["iceberg-config-defaults"]
    namedWarehouses --> configOverrides["iceberg-config-overrides"]
    
    objectStores --> s3["S3 Configuration"]
    objectStores --> gcs["GCS Configuration"]
    objectStores --> adls["ADLS Configuration"]
    
    s3 --> s3Default["Default Options"]
    s3 --> s3Buckets["Per-Bucket Config"]
    s3 --> s3Auth["Authentication"]
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:68-133](), [helm/nessie/values.yaml:222-599]()

### Warehouse Configuration

Warehouses define the locations where data is stored:

```properties
# Default warehouse
nessie.catalog.default-warehouse=warehouse1

# Warehouse definition
nessie.catalog.warehouses.warehouse1.location=s3://my-bucket/path
nessie.catalog.warehouses.warehouse1.iceberg-config-defaults.prop-name=prop-value
nessie.catalog.warehouses.warehouse1.iceberg-config-overrides.prop-name=prop-value
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:82-87](), [helm/nessie/values.yaml:233-264]()

### Object Storage Configuration

Nessie supports multiple object storage systems for data files:

#### S3 Configuration

```properties
# Default S3 settings
nessie.catalog.service.s3.default-options.endpoint=http://localhost:9000
nessie.catalog.service.s3.default-options.region=us-west-2
nessie.catalog.service.s3.default-options.access-key=urn:nessie-secret:quarkus:my-secrets.s3-default

# Per-bucket settings
nessie.catalog.service.s3.buckets.bucket1.endpoint=s3a://bucket1
nessie.catalog.service.s3.buckets.bucket1.region=us-east-1
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:91-103](), [helm/nessie/values.yaml:273-304]()

#### GCS Configuration

```properties
# Default GCS settings
nessie.catalog.service.gcs.default-options.host=http://localhost:4443
nessie.catalog.service.gcs.default-options.project-id=nessie
nessie.catalog.service.gcs.default-options.auth-type=access_token

# Per-bucket settings
nessie.catalog.service.gcs.buckets.bucket1.host=http://localhost:4443
nessie.catalog.service.gcs.buckets.bucket1.project-id=nessie
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:107-117](), [helm/nessie/values.yaml:425-511]()

#### ADLS Configuration

```properties
# Default ADLS settings
nessie.catalog.service.adls.default-options.endpoint=http://localhost/adlsgen2/bucket
nessie.catalog.service.adls.default-options.auth-type=none

# Per-filesystem settings
nessie.catalog.service.adls.file-systems.bucket1.endpoint=http://localhost/adlsgen2/bucket
nessie.catalog.service.adls.file-systems.bucket1.auth-type=none
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:121-133](), [helm/nessie/values.yaml:513-598]()

### Secrets Management

Nessie supports external secrets management for sensitive credentials and tokens:

```properties
# Secrets manager type
nessie.secrets.type=VAULT  # Options: VAULT, AMAZON, AZURE, GOOGLE

# Secrets cache settings
nessie.secrets.cache.max-elements=1000
nessie.secrets.cache.ttl=PT15M
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:48-65](), [site/in-dev/configuration.md:194-232]()

## Deployment Configurations

### Docker Configuration

When running Nessie in Docker, you can provide configuration via environment variables:

```bash
docker run -p 19120:19120 \
  -e NESSIE_VERSION_STORE_TYPE=JDBC \
  -e QUARKUS_DATASOURCE_POSTGRESQL_JDBC_URL="jdbc:postgresql://host.com:5432/db" \
  -e QUARKUS_DATASOURCE_POSTGRESQL_USERNAME="username" \
  -e QUARKUS_DATASOURCE_POSTGRESQL_PASSWORD="password" \
  ghcr.io/projectnessie/nessie
```

Or via Java options:

```bash
docker run -p 19120:19120 \
  -e JAVA_OPTS_APPEND="-Dnessie.version.store.type=JDBC -Dquarkus.datasource.postgresql.jdbc.url=jdbc:postgresql://host.com:5432/db" \
  ghcr.io/projectnessie/nessie
```

Sources: [site/in-dev/configuration.md:15-37](), [site/docs/downloads/index.md:33-37]()

### Kubernetes Helm Configuration

When deploying with Helm, you can customize settings in your `values.yaml` file:

```yaml
# Version store type
versionStoreType: JDBC2

# PostgreSQL configuration
jdbc:
  jdbcUrl: jdbc:postgresql://postgres:5432/nessie
  secret:
    name: nessie-db-credentials
    username: username
    password: password

# Authentication settings
authentication:
  enabled: true
  oidcAuthServerUrl: https://keycloak.example.com/auth/realms/nessie
  oidcClientId: nessie-client
```

Sources: [helm/nessie/values.yaml:116-121](), [helm/nessie/templates/configmap.yaml:35-229]()

### Advanced Configuration

For advanced use cases, you can specify additional configuration properties:

```yaml
# Advanced configuration section in Helm
advancedConfig:
  nessie.server.default-branch: custom-main
  nessie.version.store.persist.cache-capacity-mb: 2048
  quarkus:
    http:
      proxy:
        proxy-address-forwarding: "true"
```

Sources: [helm/nessie/values.yaml:601-640]()

## Logging Configuration

Nessie provides flexible logging configuration:

```properties
# Root logger level
quarkus.log.level=INFO

# Console logging
quarkus.log.console.level=INFO
quarkus.log.console.json=false
quarkus.log.console.format=%d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%c{3.}] (%t) %s%e%n

# File logging
quarkus.log.file.enable=true
quarkus.log.file.level=INFO
quarkus.log.file.path=/var/log/nessie/nessie.log
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:300-314](), [helm/nessie/values.yaml:40-64]()

## Monitoring and Observability

### Metrics Configuration

Nessie uses Micrometer with Prometheus for metrics:

```properties
# Enable metrics
quarkus.micrometer.enabled=true
quarkus.micrometer.export.prometheus.enabled=true
quarkus.micrometer.binder.jvm=true

# Custom tags
nessie.metrics.tags.application=Nessie
nessie.metrics.tags.service=nessie
nessie.metrics.tags.environment=prod
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:407-414](), [helm/nessie/values.yaml:680-692]()

### Tracing Configuration

Nessie supports OpenTelemetry for distributed tracing:

```properties
# OpenTelemetry endpoint
quarkus.otel.exporter.otlp.traces.endpoint=http://otlp-collector:4317
quarkus.otel.traces.sampler=parentbased_always_on
quarkus.otel.traces.sampler.arg=1.0d
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:419-423](), [helm/nessie/values.yaml:680-699]()

## Resource Requirements

Nessie has the following minimum resource recommendations:

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 4 cores | 8 cores |
| Memory | 4 GB | 8 GB |

Sources: [site/in-dev/configuration.md:42-66]()

## Operating System Support

Nessie supports the following operating systems:

| Operating System | Production | Development | Notes |
|------------------|------------|-------------|-------|
| Linux | ✅ | ✅ | Recommended for all deployments |
| macOS | ❌ | ✅ | For development and testing only |
| Windows | ❌ | ❌ | Not supported |

Sources: [site/in-dev/configuration.md:67-76]()

## Event System Configuration

Nessie provides an event system for integration with external systems:

```properties
# Enable events
nessie.version.store.events.enable=true
nessie.version.store.events.metrics.enable=true
nessie.version.store.events.trace.enable=true

# Static properties for events
nessie.version.store.events.static-properties.key1=value1

# Retry configuration
nessie.version.store.events.retry.max-attempts=1
nessie.version.store.events.retry.initial-delay=PT1S
nessie.version.store.events.retry.max-delay=PT5S
```

Sources: [servers/quarkus-server/src/main/resources/application.properties:425-431]()

---

# Page: Monitoring and Observability

# Monitoring and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/all-in-one/docker-compose.yml](docker/all-in-one/docker-compose.yml)
- [docker/authn-authelia/docker-compose.yml](docker/authn-authelia/docker-compose.yml)
- [docker/authn-keycloak/docker-compose.yml](docker/authn-keycloak/docker-compose.yml)
- [docker/catalog-auth-s3-otel/docker-compose.yml](docker/catalog-auth-s3-otel/docker-compose.yml)
- [docker/catalog-auth-s3/docker-compose.yml](docker/catalog-auth-s3/docker-compose.yml)
- [docker/catalog-nginx-https/docker-compose.yml](docker/catalog-nginx-https/docker-compose.yml)
- [docker/cli/docker-compose.yml](docker/cli/docker-compose.yml)
- [docker/dynamodb/docker-compose.yml](docker/dynamodb/docker-compose.yml)
- [docker/in_memory/docker-compose.yml](docker/in_memory/docker-compose.yml)
- [docker/mongodb/docker-compose.yml](docker/mongodb/docker-compose.yml)
- [docker/telemetry/docker-compose.yml](docker/telemetry/docker-compose.yml)
- [events/quarkus/src/test/resources/application.properties](events/quarkus/src/test/resources/application.properties)
- [helm/nessie/ci/inmemory-values.yaml](helm/nessie/ci/inmemory-values.yaml)
- [helm/nessie/ci/rocksdb-values.yaml](helm/nessie/ci/rocksdb-values.yaml)
- [helm/nessie/templates/NOTES.txt](helm/nessie/templates/NOTES.txt)
- [helm/nessie/templates/_helpers.tpl](helm/nessie/templates/_helpers.tpl)
- [helm/nessie/templates/configmap.yaml](helm/nessie/templates/configmap.yaml)
- [helm/nessie/templates/deployment.yaml](helm/nessie/templates/deployment.yaml)
- [helm/nessie/templates/hpa.yaml](helm/nessie/templates/hpa.yaml)
- [helm/nessie/templates/ingress.yaml](helm/nessie/templates/ingress.yaml)
- [helm/nessie/templates/service.yaml](helm/nessie/templates/service.yaml)
- [helm/nessie/templates/serviceaccount.yaml](helm/nessie/templates/serviceaccount.yaml)
- [helm/nessie/templates/servicemonitor.yaml](helm/nessie/templates/servicemonitor.yaml)
- [helm/nessie/templates/storage.yaml](helm/nessie/templates/storage.yaml)
- [helm/nessie/templates/tests/test-connection.yaml](helm/nessie/templates/tests/test-connection.yaml)
- [helm/nessie/tests/configmap_test.yaml](helm/nessie/tests/configmap_test.yaml)
- [helm/nessie/values.yaml](helm/nessie/values.yaml)
- [servers/quarkus-server/src/main/resources/application.properties](servers/quarkus-server/src/main/resources/application.properties)
- [testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version](testing/azurite-container/src/main/resources/org/projectnessie/testing/azurite/Dockerfile-azurite-version)
- [testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version](testing/minio-container/src/main/resources/org/projectnessie/minio/Dockerfile-minio-version)
- [testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version](testing/nessie-container/src/main/resources/org/projectnessie/testing/nessie/Dockerfile-nessie-version)

</details>



This page describes how to monitor Nessie using metrics, traces, and logs. It covers the monitoring architecture, configuration options, and integration with popular monitoring tools like Prometheus, Grafana, and Jaeger.

## Overview

Nessie provides comprehensive monitoring and observability capabilities through:

1. **Metrics** - Performance and utilization measurements using Prometheus
2. **Distributed Tracing** - Request flow visualization using OpenTelemetry
3. **Logging** - Structured and traditional logs with configurable levels
4. **Health Checks** - Endpoints for monitoring system health

Nessie exposes these features through a dedicated management port (9000 by default), separate from the API port (19120 by default), allowing for strict network separation between application traffic and monitoring.

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:353-357]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:67-70]()

## Monitoring Architecture

```mermaid
graph TD
    subgraph "Nessie Server"
        API["API Port (19120)"]
        ManagementPort["Management Port (9000)"]
        NessieCore["Nessie Core Services"]
        
        ManagementPort --> Health["Health Endpoints<br>/q/health/live<br>/q/health/ready"]
        ManagementPort --> Metrics["Metrics Endpoint<br>/q/metrics"]
    end
    
    subgraph "Monitoring Stack"
        Prometheus["Prometheus"]
        Grafana["Grafana"]
        Jaeger["Jaeger<br>(OTLP Collector)"]
        
        Prometheus --> |"scrapes"| Metrics
        Grafana --> |"visualizes"| Prometheus
        NessieCore --> |"sends traces"| Jaeger
    end
    
    subgraph "Health Checking"
        K8sProbes["Kubernetes Probes"]
        LoadBalancer["Load Balancer Checks"]
        
        K8sProbes --> Health
        LoadBalancer --> Health
    end
```

Nessie employs a management interface separate from the main API for monitoring and health check endpoints. The metrics endpoint exposes Prometheus-compatible metrics, while health endpoints provide liveness and readiness information.

Sources:
- [helm/nessie/templates/deployment.yaml:133-152]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:67-70]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:118-136]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:137-159]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:160-175]()

## Metrics Collection

Nessie uses Micrometer to collect and expose metrics in Prometheus format. These metrics provide insights into system performance, resource utilization, and operational behavior.

### Metrics Configuration

Metrics collection can be enabled or disabled through configuration:

```properties
# Enable or disable metrics collection
quarkus.micrometer.enabled=true
quarkus.micrometer.export.prometheus.enabled=true

# JVM metrics binding
quarkus.micrometer.binder.jvm=true

# Custom tags for metrics
nessie.metrics.tags.application=Nessie
nessie.metrics.tags.service=nessie
nessie.metrics.tags.environment=prod
nessie.metrics.tags.region=us-west-2
```

### Available Metrics

Nessie exposes several categories of metrics:

1. **JVM Metrics** - Memory usage, garbage collection, thread counts
2. **HTTP Metrics** - Request rates, response times, error rates
3. **System Metrics** - CPU usage, load averages
4. **Nessie-specific Metrics** - Version store operations, catalog operations

### HTTP Request Metrics

Nessie provides pattern-based HTTP metrics to properly categorize API calls with path variables. This ensures that similar endpoints are aggregated correctly in metrics:

```mermaid
graph LR
    subgraph "HTTP Request Metrics Examples"
        Pattern1["/api/v2/trees/branch1/contents/table1"] --> |"matches"| Template1["/api/v2/trees/{ref}/contents/{key}"]
        Pattern2["/api/v2/trees/master/entries"] --> |"matches"| Template2["/api/v2/trees/{ref}/entries"]
        Pattern3["/iceberg/v1/prod/namespaces/database/tables/table1"] --> |"matches"| Template3["/iceberg/v1/{prefix}/namespaces/{namespace}/tables/{table}"]
    end
```

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:406-412]()
- [servers/quarkus-server/src/main/resources/application.properties:434-476]()
- [helm/nessie/values.yaml:190-195]()

### Prometheus Integration

The metrics endpoint is accessible at `/q/metrics` on the management port. Prometheus can be configured to scrape this endpoint:

#### Prometheus Configuration Example

```yaml
scrape_configs:
  - job_name: 'nessie'
    static_configs:
      - targets: ['nessie:9000']
```

### Grafana Dashboards

Nessie provides pre-built Grafana dashboards that can be imported to visualize metrics:

```mermaid
graph TD
    subgraph "Nessie Grafana Dashboard Components"
        JVMStats["JVM Statistics"]
        APIUsage["API Usage"]
        HTTPRequests["HTTP Requests"]
        ErrorRates["Error Rates"]
        VersionStore["Version Store Metrics"]
        
        Dashboard["Nessie Dashboard"] --> JVMStats
        Dashboard --> APIUsage
        Dashboard --> HTTPRequests
        Dashboard --> ErrorRates
        Dashboard --> VersionStore
    end
```

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:118-136]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:137-159]()
- [docker/all-in-one/docker-compose.yml:129-159]()
- [helm/nessie/templates/servicemonitor.yaml:19-48]()

## Distributed Tracing

Nessie supports distributed tracing using OpenTelemetry (OTEL), which provides insights into request flow and performance across the system.

### OpenTelemetry Configuration

Tracing can be configured with the following properties:

```properties
# The trace collector endpoint URL to connect to
quarkus.otel.exporter.otlp.endpoint=http://jaeger:4317

# Sampling configuration
quarkus.otel.traces.sampler=parentbased_always_on
quarkus.otel.traces.sampler.arg=1.0d
```

By default, tracing is disabled until an endpoint is explicitly provided.

### Sampling Strategies

Nessie supports various sampling strategies for tracing:

1. **Always On** - Samples all traces
2. **Always Off** - Samples no traces
3. **Trace ID Ratio** - Samples a percentage of traces based on trace ID
4. **Parent Based** - Respects the parent span's sampling decision

### Trace Propagation

When a request traverses Nessie services, trace context is propagated, allowing for end-to-end visibility:

```mermaid
sequenceDiagram
    participant Client
    participant NessieAPI as "Nessie API"
    participant VersionStore as "Version Store"
    participant ObjectStorage as "Object Storage"
    
    Client->>NessieAPI: Request with trace context
    Note over NessieAPI: Create span with parent context
    NessieAPI->>VersionStore: Operation with propagated context
    Note over VersionStore: Create child span
    VersionStore->>ObjectStorage: Storage operation with context
    Note over ObjectStorage: Create child span
    ObjectStorage-->>VersionStore: Response
    Note over VersionStore: End span
    VersionStore-->>NessieAPI: Response
    Note over NessieAPI: End span
    NessieAPI-->>Client: Response
```

### Jaeger Integration

Nessie can be integrated with Jaeger for trace collection and visualization:

1. Deploy Jaeger with OTLP enabled
2. Configure Nessie to send traces to Jaeger
3. Access the Jaeger UI to visualize and analyze traces

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:416-422]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:100-102]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:160-175]()
- [docker/telemetry/docker-compose.yml:1-25]()
- [helm/nessie/templates/configmap.yaml:171-188]()

## Logging

Nessie provides flexible logging options with support for various output formats and destinations.

### Log Configuration

Basic log configuration options:

```properties
# Root log level
quarkus.log.level=INFO

# Console logging
quarkus.log.console.level=INFO
quarkus.log.console.json=false
quarkus.log.console.format=%d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%c{3.}] (%t) %s%e%n

# File logging
quarkus.log.file.level=INFO
quarkus.log.file.json=false
quarkus.log.file.format=%d{yyyy-MM-dd HH:mm:ss,SSS} %h %N[%i] %-5p [%c{3.}] (%t) %s%e%n
```

### Structured Logging

Nessie supports structured logging in JSON format, which is particularly useful for log aggregation and analysis:

```properties
quarkus.log.console.json=true
quarkus.log.file.json=true
```

### Log Categories

Specific log categories can be configured with different log levels:

```properties
# Examples of log category configuration
quarkus.log.category."io.netty".level=WARN
quarkus.log.category."org.projectnessie".level=DEBUG
```

### Log Integration with Observability

Logs can be enriched with trace identifiers for correlation with distributed traces:

```properties
quarkus.log.console.format=%d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%X{traceId},%X{spanId},%X{sampled}] [%c{3.}] (%t) %s%e%n
```

### External Log Aggregation with Sentry

Nessie supports sending error logs to Sentry for centralized error tracking:

```properties
quarkus.log.sentry=true
quarkus.log.sentry.level=ERROR
quarkus.log.sentry.dsn=https://<fillin>.ingest.sentry.io/<fillin>
quarkus.log.sentry.in-app-packages=org.projectnessie
```

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:300-315]()
- [servers/quarkus-server/src/main/resources/application.properties:379-383]()
- [helm/nessie/values.yaml:40-111]()

## Health Checks

Nessie provides health check endpoints for monitoring system health and readiness.

### Health Check Endpoints

1. **Liveness** - `/q/health/live` - Indicates if the application is running
2. **Readiness** - `/q/health/ready` - Indicates if the application is ready to serve requests

These endpoints return HTTP 200 status when healthy and non-200 status when unhealthy.

### Health Check Usage

Health checks are used by:

1. **Kubernetes** - For liveness and readiness probes
2. **Load Balancers** - To determine if a service is available
3. **Monitoring Tools** - To track system availability

```mermaid
graph TD
    subgraph "Health Check System"
        HealthCheck["Health Check Controller"]
        LivenessChecks["Liveness Checks"]
        ReadinessChecks["Readiness Checks"]
        
        HealthCheck --> LivenessChecks
        HealthCheck --> ReadinessChecks
        
        LivenessChecks --> JVM["JVM Health"]
        ReadinessChecks --> DB["Database Connection"]
        ReadinessChecks --> ObjectStore["Object Store Access"]
    end
    
    HTTP["HTTP Endpoint<br>/q/health/*"] --> HealthCheck
```

### Health Check Configuration

Nessie configures health checks in the application properties:

```properties
quarkus.smallrye-health.context-propagation=true
```

For object stores, health checks can be enabled or disabled:

```properties
nessie.catalog.object-stores.health-check.enabled=true
```

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:369-370]()
- [helm/nessie/templates/deployment.yaml:132-152]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:112-116]()
- [helm/nessie/values.yaml:266]()

## Deployment with Monitoring Stack

Nessie can be deployed with a complete monitoring stack using Docker Compose or Kubernetes.

### Docker Compose Deployment

The Nessie repository provides Docker Compose configurations that include monitoring components:

```mermaid
graph TD
    subgraph "Docker Compose Deployment"
        Nessie["Nessie Server<br>ports: 19120, 9000"]
        Prometheus["Prometheus<br>port: 9093"]
        Grafana["Grafana<br>port: 3000"]
        Jaeger["Jaeger<br>ports: 4317, 16686"]
        
        Nessie --> |"sends traces"| Jaeger
        Prometheus --> |"scrapes"| Nessie
        Grafana --> |"queries"| Prometheus
    end
```

The Docker Compose file `docker/catalog-auth-s3-otel/docker-compose.yml` sets up a complete monitoring stack:

1. **Prometheus** - For metrics collection
2. **Grafana** - For metrics visualization
3. **Jaeger** - For distributed tracing

### Kubernetes Deployment with Helm

For Kubernetes deployments, Nessie provides a Helm chart with monitoring integration:

```mermaid
graph TD
    subgraph "Kubernetes Deployment"
        NessiePod["Nessie Pod"]
        PrometheusOperator["Prometheus Operator"]
        ServiceMonitor["ServiceMonitor<br>Nessie"]
        GrafanaDashboard["Grafana Dashboard"]
        
        ServiceMonitor --> |"configures"| PrometheusOperator
        ServiceMonitor --> |"monitors"| NessiePod
        PrometheusOperator --> |"collects"| NessiePod
        GrafanaDashboard --> |"visualizes"| PrometheusOperator
    end
```

The Helm chart includes:

1. **ServiceMonitor** - For Prometheus Operator integration
2. **Health Probes** - For Kubernetes liveness and readiness checks
3. **Trace Configuration** - For OpenTelemetry trace collection

Sources:
- [docker/catalog-auth-s3-otel/docker-compose.yml:63-175]()
- [docker/all-in-one/docker-compose.yml:63-175]()
- [helm/nessie/templates/servicemonitor.yaml:19-48]()
- [helm/nessie/templates/deployment.yaml:132-152]()

## Configuration Reference

### Metrics Configuration Options

| Configuration Key | Description | Default |
|-------------------|-------------|---------|
| `quarkus.micrometer.enabled` | Enable metrics collection | `true` |
| `quarkus.micrometer.export.prometheus.enabled` | Enable Prometheus export | `true` |
| `quarkus.micrometer.binder.jvm` | Enable JVM metrics | `true` |
| `nessie.metrics.tags.*` | Custom tags for metrics | - |

### Tracing Configuration Options

| Configuration Key | Description | Default |
|-------------------|-------------|---------|
| `quarkus.otel.exporter.otlp.endpoint` | OTLP endpoint URL | - |
| `quarkus.otel.traces.sampler` | Trace sampling strategy | `parentbased_always_on` |
| `quarkus.otel.traces.sampler.arg` | Sampling parameter | `1.0d` |
| `quarkus.otel.sdk.disabled` | Disable OpenTelemetry | `false` |

### Logging Configuration Options

| Configuration Key | Description | Default |
|-------------------|-------------|---------|
| `quarkus.log.level` | Root log level | `INFO` |
| `quarkus.log.console.json` | Enable JSON console logging | `false` |
| `quarkus.log.file.json` | Enable JSON file logging | `false` |
| `quarkus.log.category.*` | Category-specific log levels | - |
| `quarkus.log.sentry` | Enable Sentry logging | `false` |

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:300-422]()
- [helm/nessie/values.yaml:40-195]()

## Best Practices

1. **Set Appropriate Log Levels** - Use `INFO` for production, `DEBUG` for troubleshooting
2. **Enable JSON Logging** - For better log processing in centralized logging systems
3. **Use Custom Metrics Tags** - Add environment, region, and application tags
4. **Configure Sampling Rate** - Adjust trace sampling based on traffic volume
5. **Implement Alerting** - Set up alerts for critical metrics and health check failures
6. **Review Dashboards Regularly** - Monitor trends and anomalies
7. **Correlate Across Signals** - Use trace IDs to link logs, metrics, and traces
8. **Ensure Management Port Security** - Restrict access to the management port

Sources:
- [servers/quarkus-server/src/main/resources/application.properties:300-422]()
- [helm/nessie/values.yaml:40-195]()
- [docker/catalog-auth-s3-otel/docker-compose.yml:63-175]()

---

# Page: Client Integration

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java](api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java)
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java)
- [api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java](api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [servers/quarkus-server/README.md](servers/quarkus-server/README.md)
- [site/docs/blog/index.md](site/docs/blog/index.md)
- [site/docs/community.md](site/docs/community.md)
- [site/docs/guides/index.md](site/docs/guides/index.md)
- [site/docs/guides/introduction.md](site/docs/guides/introduction.md)
- [site/docs/guides/keycloak.md](site/docs/guides/keycloak.md)
- [site/docs/guides/spark-s3.md](site/docs/guides/spark-s3.md)
- [site/docs/guides/try-nessie.md](site/docs/guides/try-nessie.md)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/img/nessie-banner-black.png](site/docs/img/nessie-banner-black.png)
- [site/docs/img/nessie-banner-blue.png](site/docs/img/nessie-banner-blue.png)
- [site/docs/img/nessie-git.png](site/docs/img/nessie-git.png)
- [site/docs/img/nessie-gnarly.png](site/docs/img/nessie-gnarly.png)
- [site/docs/img/nessie-look-left.png](site/docs/img/nessie-look-left.png)
- [site/docs/img/nessie-look-right.png](site/docs/img/nessie-look-right.png)
- [site/docs/img/nessie-look.png](site/docs/img/nessie-look.png)
- [site/docs/img/nessie-smile.png](site/docs/img/nessie-smile.png)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [site/overrides/home.html](site/overrides/home.html)
- [site/overrides/main2.html](site/overrides/main2.html)
- [site/overrides/partials/footer.html](site/overrides/partials/footer.html)
- [site/requirements.txt](site/requirements.txt)
- [tools/content-generator/README.md](tools/content-generator/README.md)
- [version.txt](version.txt)

</details>



This page documents how external applications can integrate with Nessie through its various client libraries and APIs. Project Nessie provides multiple integration options to accommodate different use cases, programming languages, and frameworks. For information about server deployment, see [Deployment Guide](#3).

## Overview of Client Integration Options

Nessie offers multiple integration paths based on your technology stack and requirements:

1. **REST APIs**: Direct HTTP interaction with Nessie's APIs
   - Nessie REST API - Nessie's native version control API
   - Iceberg REST API - Standard Iceberg catalog operations with Nessie version control

2. **Client Libraries**: Language-specific wrappers around the APIs
   - Java Client
   - Python Client
   - CLI Tool

3. **Framework Integrations**: Native support for data processing tools
   - Apache Spark
   - Apache Iceberg
   - Apache Flink
   - Trino

```mermaid
graph TD
    subgraph "Client Applications"
        SparkApp["Apache Spark Application"]
        FlinkApp["Apache Flink Application"]
        TrinoApp["Trino"]
        PythonApp["Python Application"]
        JavaApp["Java Application"]
        CLITool["Nessie CLI"]
    end

    subgraph "Client Integration Layer"
        SparkCatalog["NessieCatalog"]
        IcebergAPI["Iceberg API"]
        JavaClient["Nessie Java Client"]
        PythonClient["Nessie Python Client"]
        NessieREST["Nessie REST API"]
        IcebergREST["Iceberg REST API"]
    end

    subgraph "Nessie Server"
        NessieCore["Nessie Core Services"]
        AuthService["Authentication/Authorization"]
        VersionStore["Version Store"]
        CatalogService["Catalog Service"]
    end

    SparkApp --> SparkCatalog
    SparkCatalog --> JavaClient
    SparkCatalog --> IcebergAPI
    
    FlinkApp --> IcebergAPI
    IcebergAPI --> JavaClient
    
    TrinoApp --> IcebergAPI
    
    PythonApp --> PythonClient
    PythonClient --> NessieREST
    
    JavaApp --> JavaClient
    JavaClient --> NessieREST
    
    CLITool --> NessieREST
    CLITool --> IcebergREST

    NessieREST --> NessieCore
    IcebergREST --> CatalogService
    
    NessieCore --> AuthService
    NessieCore --> VersionStore
    CatalogService --> VersionStore
```

Sources: 
- [README.md:47-53](https://github.com/projectnessie/nessie/blob/main/README.md)
- [site/mkdocs.yml:85-113](https://github.com/projectnessie/nessie/blob/main/site/mkdocs.yml)
- Project architecture diagrams from the prompt

## Client Libraries

### Java Client

The Java client is the primary library for interacting with Nessie from JVM-based languages. It provides a programmatic interface to all Nessie operations, including version control (branches, tags, commits) and content operations.

The Java client includes:
- Full support for Nessie REST API operations
- Authentication mechanisms (Bearer tokens, OAuth2)
- Iceberg integration
- Exception handling
- Configurable HTTP client behaviors

```mermaid
classDiagram
    class NessieClient {
        +getReference(String)
        +getAllReferences()
        +createReference()
        +deleteReference()
        +commitMultiple()
        +getCommitLog()
        +getContent()
        +mergeRefIntoBranch()
        +assignTag()
    }
    
    class NessieApiV2 {
        +getReference()
        +listReferences()
        +createReference()
        +deleteReference()
        +commit()
        +getCommitLog()
        +getEntries()
        +mergeRefIntoBranch()
    }
    
    class OAuth2Authenticator {
        +authenticate()
        +close()
        +copy()
    }
    
    class OAuth2Client {
        -fetchNewTokens()
        -refreshTokens()
        -maybeImpersonate()
    }
    
    NessieClient --> NessieApiV2
    NessieClient --> OAuth2Authenticator
    OAuth2Authenticator <|-- OAuth2Client
```

Sources:
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)

### Python Client

Nessie provides a Python client for interacting with Nessie from Python applications. The Python client is published as `pynessie` on PyPI.

### Command Line Interface (CLI)

Nessie provides a CLI tool for interacting with Nessie servers from the command line. The CLI is available as a standalone JAR and as a Docker image.

```bash
# Using the CLI Docker image
docker run -it ghcr.io/projectnessie/nessie-cli
```

The CLI supports SQL-ish syntax with commands for repository management, content operations, and more.

Sources:
- [README.md:41-45](https://github.com/projectnessie/nessie/blob/main/README.md)
- [CHANGELOG.md:683-690](https://github.com/projectnessie/nessie/blob/main/CHANGELOG.md)

## Authentication

Nessie supports multiple authentication mechanisms for clients:

### Anonymous Authentication

By default, Nessie servers run with authentication disabled, and all requests are processed under the "anonymous" user identity.

### Bearer Token Authentication

Nessie supports bearer tokens and uses OpenID Connect for validation. To use bearer token authentication:

```java
NessieClientBuilder clientBuilder = NessieClient.builder()
    .withUri(URI.create("http://localhost:19120/api/v1"))
    .withAuthentication(
        BearerAuthenticationProvider.create("your-token-here"));
```

### OAuth2 Authentication

Nessie client supports OAuth2 authentication with various grant types:

1. **Client Credentials**: For server-to-server authentication
2. **Password**: For applications with username/password input
3. **Authorization Code**: For interactive web-based authentication
4. **Device Code**: For devices with limited input capabilities
5. **Token Exchange**: For impersonation scenarios

```mermaid
sequenceDiagram
    participant Client as "Nessie Client"
    participant OAuth as "OAuth2 Provider"
    participant Server as "Nessie Server"
    
    alt Client Credentials Grant
        Client->>OAuth: Request token with client_id/client_secret
        OAuth-->>Client: Access token + refresh token
    else Password Grant
        Client->>OAuth: Request token with username/password
        OAuth-->>Client: Access token + refresh token
    else Authorization Code Grant
        Client->>Client: Start local web server
        Client->>+OAuth: Authorization request
        OAuth-->>User: Authentication page
        User->>OAuth: Enter credentials
        OAuth-->>Client: Authorization code
        Client->>OAuth: Exchange code for token
        OAuth-->>Client: Access token + refresh token
        Client->>-Client: Stop local web server
    else Device Code Grant
        Client->>OAuth: Request device code
        OAuth-->>Client: User code + verification URL
        Client-->>User: Display code and URL
        User->>OAuth: Enter code at URL
        Client->>OAuth: Poll for token
        OAuth-->>Client: Access token + refresh token
    end
    
    Client->>Server: API request with bearer token
    Server->>Server: Validate token
    Server-->>Client: API response
    
    Note over Client,Server: Token refresh when needed
    Client->>OAuth: Refresh token request
    OAuth-->>Client: New access token
```

OAuth2 configuration can be specified programmatically or via configuration properties:

```java
// Configuration via properties
Map<String, String> config = new HashMap<>();
config.put("nessie.uri", "http://localhost:19120/api/v1");
config.put("nessie.authentication.oauth2.client-id", "my-client");
config.put("nessie.authentication.oauth2.client-secret", "my-secret");
config.put("nessie.authentication.oauth2.issuer-url", "https://auth.example.com/");
config.put("nessie.authentication.oauth2.grant-type", "client_credentials");

// Create client using config
NessieClient client = NessieClient.builder().fromConfig(config::get).build();
```

Sources:
- [README.md:57-81](https://github.com/projectnessie/nessie/blob/main/README.md)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:38-332](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java)
- [site/docs/guides/keycloak.md](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/keycloak.md)

## Framework Integrations

### Apache Spark Integration

Nessie integrates with Apache Spark through Iceberg, providing Git-like versioning capabilities to Spark tables. The `NessieCatalog` implementation connects Spark to Nessie.

Configuration example:

```
--packages org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0
--conf spark.sql.extensions=org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions
--conf spark.sql.catalog.nessie=org.apache.iceberg.spark.SparkCatalog
--conf spark.sql.catalog.nessie.catalog-impl=org.apache.iceberg.nessie.NessieCatalog
--conf spark.sql.catalog.nessie.uri=http://localhost:19120/api/v1
--conf spark.sql.catalog.nessie.ref=main
--conf spark.sql.catalog.nessie.authentication.type=BEARER
--conf spark.sql.catalog.nessie.authentication.token=your-token-here
```

Sources:
- [site/docs/guides/spark-s3.md:37-55](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/spark-s3.md)

### Object Storage Integration

Nessie can integrate with various object storage systems for storing table data:

1. **Amazon S3**: Using AWS SDK for Java
2. **Azure Data Lake Storage (ADLS)**: Using Azure Storage SDK
3. **Google Cloud Storage (GCS)**: Using Google Cloud Storage SDK

For S3, configuration example:

```
--conf spark.sql.catalog.nessie.warehouse=s3://your-bucket
--conf spark.sql.catalog.nessie.io-impl=org.apache.iceberg.aws.s3.S3FileIO
--conf spark.sql.catalog.nessie.s3.endpoint=https://s3.amazonaws.com
```

Sources:
- [site/docs/guides/spark-s3.md:26-37](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/spark-s3.md)
- [helm/nessie/README.md:127-225](https://github.com/projectnessie/nessie/blob/main/helm/nessie/README.md)

## Iceberg REST Integration

As of Nessie 0.90.0+, Nessie includes built-in support for the Iceberg REST Catalog API, allowing any client that can communicate with an Iceberg REST Catalog to work with Nessie.

```mermaid
graph TD
    subgraph "Clients"
        IcebergJava["Iceberg Java Client"]
        PyIceberg["PyIceberg Client"]
        SparkIceberg["Spark + Iceberg"]
        TrinoIceberg["Trino + Iceberg"]
    end
    
    subgraph "Nessie Server"
        IcebergREST["Iceberg REST API"]
        NessieCore["Nessie Core"]
        CatalogService["Catalog Service"]
        Storage["Object Storage"]
        
        IcebergREST --> NessieCore
        IcebergREST --> CatalogService
        CatalogService --> Storage
    end
    
    IcebergJava --> IcebergREST
    PyIceberg --> IcebergREST
    SparkIceberg --> IcebergREST
    TrinoIceberg --> IcebergREST
    
    subgraph "Object Storage"
        S3["Amazon S3"]
        ADLS["Azure Data Lake"]
        GCS["Google Cloud Storage"]
    end
    
    Storage --> S3
    Storage --> ADLS
    Storage --> GCS
```

Key features of the Iceberg REST integration:
- Supports all standard Iceberg operations (create table, load table, commit, etc.)
- Works with any client that supports Iceberg REST
- Automatically integrates with Nessie's version control
- Supports S3 request signing and vended credentials
- Adds time-travel capabilities to Iceberg REST

Sources:
- [CHANGELOG.md:631-661](https://github.com/projectnessie/nessie/blob/main/CHANGELOG.md)
- [site/docs/guides/try-nessie.md:1-7](https://github.com/projectnessie/nessie/blob/main/site/docs/guides/try-nessie.md)

## Authentication Configuration

### Client Authentication Settings

The Java client supports extensive configuration options for authentication, particularly for OAuth2:

| Configuration Property | Description |
|------------------------|-------------|
| `nessie.authentication.token` | Bearer token for direct authentication |
| `nessie.authentication.oauth2.client-id` | OAuth2 client ID |
| `nessie.authentication.oauth2.client-secret` | OAuth2 client secret |
| `nessie.authentication.oauth2.issuer-url` | OAuth2 issuer URL for discovery |
| `nessie.authentication.oauth2.token-endpoint` | Direct token endpoint URL |
| `nessie.authentication.oauth2.grant-type` | OAuth2 grant type (client_credentials, password, authorization_code, device_code) |
| `nessie.authentication.oauth2.username` | Username for password grant |
| `nessie.authentication.oauth2.password` | Password for password grant |
| `nessie.authentication.oauth2.extra-params` | Extra parameters for token requests |
| `nessie.authentication.oauth2.refresh-safety-window` | How long before token expiry to refresh |
| `nessie.authentication.oauth2.impersonation.enabled` | Enable token exchange impersonation |

Sources:
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:16-332](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java:80-180](https://github.com/projectnessie/nessie/blob/main/api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java)

## Docker-based Client Examples

Nessie provides Docker images for client tools:

```bash
# Run the CLI
docker run -it ghcr.io/projectnessie/nessie-cli

# Connect to a Nessie server
> CONNECT TO 'http://host.docker.internal:19120/api/v2';

# View remote references
> REMOTE SHOW;
```

Sources:
- [README.md:33-36](https://github.com/projectnessie/nessie/blob/main/README.md)
- [CHANGELOG.md:587-589](https://github.com/projectnessie/nessie/blob/main/CHANGELOG.md)

## Compatibility

Nessie client libraries and integrations maintain compatibility with specific versions of related tools:

| Nessie version | Iceberg version | Spark version | Flink version | Trino version |
|----------------|-----------------|---------------|---------------|---------------|
| 0.104.1        | 1.5.0           | 3.3.x, 3.4.x, 3.5.x | 1.16.x, 1.17.x, 1.18.x | 419 |

Sources:
- [README.md:103-109](https://github.com/projectnessie/nessie/blob/main/README.md)

## Conclusion

Project Nessie provides multiple integration options to fit diverse client environments, from direct API access to framework-specific integrations. The authentication mechanisms, particularly OAuth2, offer a secure and flexible approach to identity management across these integration points.

For more detailed information on specific integrations, refer to the following pages:
- [REST API](#4.1)
- [Java Client](#4.2)
- [Spark Integration](#4.3)
- [Python Client and Demos](#4.4)

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java](api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java)
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java)
- [api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java](api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java)
- [servers/quarkus-server/README.md](servers/quarkus-server/README.md)
- [servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java)
- [site/docs/blog/index.md](site/docs/blog/index.md)
- [site/docs/community.md](site/docs/community.md)
- [site/docs/guides/index.md](site/docs/guides/index.md)
- [site/docs/guides/introduction.md](site/docs/guides/introduction.md)
- [site/docs/guides/keycloak.md](site/docs/guides/keycloak.md)
- [site/docs/guides/spark-s3.md](site/docs/guides/spark-s3.md)
- [site/docs/guides/try-nessie.md](site/docs/guides/try-nessie.md)
- [site/docs/img/nessie-banner-black.png](site/docs/img/nessie-banner-black.png)
- [site/docs/img/nessie-banner-blue.png](site/docs/img/nessie-banner-blue.png)
- [site/docs/img/nessie-git.png](site/docs/img/nessie-git.png)
- [site/docs/img/nessie-gnarly.png](site/docs/img/nessie-gnarly.png)
- [site/docs/img/nessie-look-left.png](site/docs/img/nessie-look-left.png)
- [site/docs/img/nessie-look-right.png](site/docs/img/nessie-look-right.png)
- [site/docs/img/nessie-look.png](site/docs/img/nessie-look.png)
- [site/docs/img/nessie-smile.png](site/docs/img/nessie-smile.png)
- [site/docs/index.md](site/docs/index.md)
- [site/overrides/home.html](site/overrides/home.html)
- [site/overrides/main2.html](site/overrides/main2.html)
- [site/overrides/partials/footer.html](site/overrides/partials/footer.html)
- [site/requirements.txt](site/requirements.txt)
- [tools/content-generator/README.md](tools/content-generator/README.md)
- [versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java](versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java)

</details>



The Nessie REST API provides a comprehensive interface for interacting with Nessie repositories, enabling Git-like version control for data lakes. This document details the API endpoints, authentication methods, and integration patterns for developers building applications that interact with Nessie. For client library-specific information, see [Java Client](#4.2).

## API Overview

The Nessie REST API follows RESTful principles with a versioned API structure. All operations involve JSON-formatted requests and responses.

### Base URL Structure

```
http://<host>:<port>/api/v1/
```

The API is versioned with the `/api/v1/` path segment. This allows for future API changes while maintaining backward compatibility.

### API Versioning

Nessie uses explicit versioning in the URL path. The current version is v1. Clients can specify which version they want to use, allowing for smooth transitions when new API versions are introduced.

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:647-656](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:647-656)

## Authentication

Nessie supports multiple authentication methods to secure API access:

### Authentication Methods

Nessie supports the following authentication mechanisms:

1. **No Authentication** - For development and testing environments
2. **Basic Authentication** - Username and password (not recommended for production)
3. **Bearer Token** - Using JWT tokens
4. **OAuth2** - Full OAuth2 support with multiple grant types
5. **AWS Authentication** - For AWS environments

### Authentication Flow

```mermaid
sequenceDiagram
    participant "Client" as client
    participant "Nessie REST API" as api
    participant "Auth Provider" as auth

    Note over client, auth: Basic Authentication
    client->>api: Request with Basic Auth header
    api->>api: Validate credentials
    api-->>client: Response

    Note over client, auth: Bearer Token
    client->>api: Request with Bearer token
    api->>api: Validate token
    api-->>client: Response

    Note over client, auth: OAuth2 Flow
    client->>auth: Request token
    auth-->>client: Access token
    client->>api: Request with Bearer token
    api->>auth: Validate token
    auth-->>api: Token valid
    api-->>client: Response
```

### OAuth2 Authentication

Nessie provides comprehensive OAuth2 support with multiple grant types:

- Client Credentials
- Password
- Authorization Code
- Device Code
- Token Exchange

#### OAuth2 Configuration

```mermaid
flowchart TD
    A["Client Application"] -->|"1. Configure Auth" | B["OAuth2 Config"]
    B -->|"2. Request Token" | C["OAuth2 Provider"]
    C -->|"3. Return Token" | B
    B -->|"4. Use Token" | D["Nessie REST API"]
    
    subgraph "OAuth2 Configuration Options"
        B --- E["Grant Types:
        - client_credentials
        - password
        - authorization_code
        - device_code
        - token_exchange"]
        
        B --- F["Endpoints:
        - issuer_url
        - token_endpoint
        - auth_endpoint
        - device_auth_endpoint"]
        
        B --- G["Client Settings:
        - client_id
        - client_secret
        - scopes"]
    end
```

Sources:
[api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java:66-427](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java:66-427)
[api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:39-331](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:39-331)
[api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:25-136](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:25-136)

### Configuration Examples

#### Bearer Token Authentication

```
nessie.authentication.type=BEARER
nessie.authentication.token=<your-token>
```

#### OAuth2 Authentication

```
nessie.authentication.type=OAUTH2
nessie.authentication.oauth2.issuer-url=https://keycloak-server/realms/nessie
nessie.authentication.oauth2.client-id=nessie-client
nessie.authentication.oauth2.client-secret=<client-secret>
nessie.authentication.oauth2.grant-type=client_credentials
```

Sources:
[api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:493-510](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:493-510)
[site/docs/guides/keycloak.md:1-94](site/docs/guides/keycloak.md:1-94)

## Core API Endpoints

The REST API provides endpoints for managing references (branches and tags), commits, and content.

### Reference Operations

```mermaid
flowchart LR
    subgraph "Reference Endpoints"
        A["GET /trees"] -->|"List all references"| B["References"]
        C["GET /trees/{ref}"] -->|"Get specific reference"| D["Reference Details"]
        E["POST /trees/{type}/{ref}"] -->|"Create reference"| F["New Reference"]
        G["PUT /trees/{type}/{ref}"] -->|"Assign reference"| H["Updated Reference"]
        I["DELETE /trees/{type}/{ref}"] -->|"Delete reference"| J["Deleted Reference"]
    end
```

#### List References

`GET /api/v1/trees`

Returns a list of all references (branches and tags) in the repository.

#### Get Reference

`GET /api/v1/trees/{refName}`

Returns details of a specific reference.

#### Create Reference

`POST /api/v1/trees/{type}/{refName}`

Creates a new reference (branch or tag).

#### Assign Reference

`PUT /api/v1/trees/{type}/{refName}`

Updates a reference to point to a new hash.

#### Delete Reference

`DELETE /api/v1/trees/{type}/{refName}`

Deletes a reference.

Sources:
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:151-184](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:151-184)
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:249-260](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:249-260)
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:293-343](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:293-343)
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:341-379](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:341-379)
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:382-418](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:382-418)

### Commit Operations

```mermaid
flowchart LR
    subgraph "Commit Endpoints"
        A["GET /trees/{ref}/log"] -->|"Get commit history"| B["Commit Log"]
        C["POST /trees/branch/{ref}/commit"] -->|"Create commit"| D["New Commit"]
    end
```

#### Get Commit Log

`GET /api/v1/trees/{ref}/log`

Returns the commit history for a reference.

#### Create Commit

`POST /api/v1/trees/branch/{branchName}/commit`

Creates a new commit on a branch.

Sources:
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:421-489](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:421-489)
[versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:101-117](versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:101-117)

### Merge and Transplant Operations

```mermaid
flowchart LR
    subgraph "Merge and Transplant Endpoints"
        A["POST /trees/branch/{ref}/merge"] -->|"Merge references"| B["Merge Result"]
        C["POST /trees/branch/{ref}/transplant"] -->|"Transplant commits"| D["Transplant Result"]
    end
```

#### Merge

`POST /api/v1/trees/branch/{branchName}/merge`

Merges a source reference into a target branch.

#### Transplant

`POST /api/v1/trees/branch/{branchName}/transplant`

Transplants commits from a source reference to a target branch.

Sources:
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:722-793](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:722-793)
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:630-719](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:630-719)
[versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:211-235](versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:211-235)

### Content Operations

```mermaid
flowchart LR
    subgraph "Content Endpoints"
        A["GET /trees/{ref}/entries"] -->|"List entries"| B["Entries List"]
        C["GET /trees/{ref}/keys/{key}"] -->|"Get specific entry"| D["Entry Details"]
    end
```

#### List Entries

`GET /api/v1/trees/{ref}/entries`

Returns a list of entries (content keys) in a reference.

#### Get Entry

`GET /api/v1/trees/{ref}/keys/{key}`

Returns details of a specific entry.

Sources:
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:858-871](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:858-871)
[versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:363-375](versioned/spi/src/main/java/org/projectnessie/versioned/VersionStore.java:363-375)

## Client Integration

The REST API can be accessed using various client libraries and tools.

### API Client Architecture

```mermaid
flowchart TD
    subgraph "Client Applications"
        A["Java Client"]
        B["Python Client"]
        C["CLI Tool"]
        D["Custom REST Client"]
    end
    
    subgraph "Authentication Providers"
        E["NoAuth"]
        F["Basic Auth"]
        G["Bearer Auth"]
        H["OAuth2"]
        I["AWS Auth"]
    end
    
    subgraph "Nessie REST API"
        J["API Endpoints"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> G
    C --> G
    D --> G
    
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

### Java Client Configuration

The Java client can be configured with various authentication options:

```java
// Basic client configuration
NessieClientBuilder builder = NessieClient.builder()
    .withUri("http://localhost:19120/api/v1")
    .withDefaultBranch("main");

// Bearer token authentication
builder.withAuthentication(
    BearerAuthenticationProvider.create("your-token"));

// OAuth2 authentication
builder.withAuthentication(
    OAuth2AuthenticationProvider.create(config -> 
        config.apply("nessie.authentication.oauth2.issuer-url", "https://keycloak-server/realms/nessie")
              .apply("nessie.authentication.oauth2.client-id", "nessie-client")
              .apply("nessie.authentication.oauth2.client-secret", "client-secret")
              .apply("nessie.authentication.oauth2.grant-type", "client_credentials")));

NessieClient client = builder.build();
```

### HTTP Request/Response Format

All API requests and responses use JSON format. Here's an example of a reference response:

```json
{
  "name": "main",
  "hash": "abcd1234",
  "type": "BRANCH",
  "metadata": {
    "commitMetaOfHEAD": {
      "hash": "abcd1234",
      "author": "user",
      "message": "Initial commit",
      "commitTime": "2023-01-01T00:00:00Z"
    }
  }
}
```

Sources:
[api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:17-662](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:17-662)
[api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java:67-622](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java:67-622)

## Error Handling

The REST API uses standard HTTP status codes to indicate success or failure of requests:

- `200 OK`: Request succeeded
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Authentication failed
- `403 Forbidden`: Permission denied
- `404 Not Found`: Resource not found
- `409 Conflict`: Operation failed due to conflicts
- `500 Internal Server Error`: Server-side error

Error responses include a JSON body with details about the error:

```json
{
  "status": 404,
  "errorCode": "REFERENCE_NOT_FOUND",
  "message": "Reference 'non-existent-branch' not found",
  "serverStackTrace": "..."
}
```

Sources:
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:257-259](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:257-259)
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:375-376](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:375-376)
[servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:414-417](servers/services/src/main/java/org/projectnessie/services/impl/TreeApiImpl.java:414-417)

## Practical Examples

### Authentication with Keycloak

The following example shows how to authenticate with a Keycloak server and use the token to access Nessie:

```bash
# Obtain a token from Keycloak
export NESSIE_AUTH_TOKEN=$(curl -X POST \
  http://localhost:8080/realms/master/protocol/openid-connect/token \
  --user admin-cli:none \
  -d 'username=nessie' \
  -d 'password=nessie' \
  -d 'grant_type=password' | jq -r .access_token)

# Use the token with curl
curl 'http://localhost:19120/api/v1/trees' --oauth2-bearer "$NESSIE_AUTH_TOKEN"

# Or with the Nessie CLI
nessie --auth-token "$NESSIE_AUTH_TOKEN" remote show
```

### Creating a Branch and Committing Changes

```bash
# Create a new branch
curl -X POST 'http://localhost:19120/api/v1/trees/BRANCH/feature-branch' \
  --oauth2-bearer "$NESSIE_AUTH_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"sourceRefName": "main"}'

# Commit changes to the branch
curl -X POST 'http://localhost:19120/api/v1/trees/branch/feature-branch/commit' \
  --oauth2-bearer "$NESSIE_AUTH_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{
    "operations": [
      {
        "op": "PUT",
        "key": {"elements": ["example", "table"]},
        "contents": {"type": "ICEBERG_TABLE", "id": "table-id", "metadataLocation": "s3://bucket/path/metadata.json"}
      }
    ],
    "commitMeta": {
      "message": "Add example table",
      "author": "user"
    }
  }'
```

Sources:
[site/docs/guides/keycloak.md:33-93](site/docs/guides/keycloak.md:33-93)
[site/docs/guides/spark-s3.md:1-108](site/docs/guides/spark-s3.md:1-108)

## Conclusion

The Nessie REST API provides a comprehensive set of endpoints for interacting with Nessie repositories. With support for multiple authentication methods and a consistent JSON-based request/response format, it enables various clients to integrate with Nessie's version control capabilities for data lakes.

For more detailed information on specific clients, refer to the client-specific documentation, such as the [Java Client](#4.2), [Python Client](#4.4), or the [Command-Line Interface](#5.1).

---

# Page: Java Client

# Java Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java](api/client/src/intTest/java/org/projectnessie/client/auth/oauth2/ITOAuth2ClientKeycloak.java)
- [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AbstractFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AccessToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2ClientConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Utils.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshToken.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeConfig.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TokenExchangeFlow.java)
- [api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java](api/client/src/main/java/org/projectnessie/client/auth/oauth2/TypedToken.java)
- [api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java](api/client/src/main/java/org/projectnessie/client/http/impl/UriBuilder.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Client.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2ClientConfig.java)
- [api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java](api/client/src/test/java/org/projectnessie/client/auth/oauth2/TestOAuth2Utils.java)
- [build-tools-integration-tests/build.gradle](build-tools-integration-tests/build.gradle)
- [build-tools-integration-tests/pom.xml](build-tools-integration-tests/pom.xml)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java)
- [gradle/baselibs.versions.toml](gradle/baselibs.versions.toml)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java)
- [testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java](testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java)

</details>



The Nessie Java Client provides programmatic access to Nessie's API from Java applications. It handles connection management, authentication, API versioning, and provides a type-safe interface for interacting with Nessie repositories. This document focuses on how to configure and use the client to interact with Nessie servers.

For information about REST API capabilities, see [REST API](#4.1). For Spark integration details, see [Spark Integration](#4.3).

## Installation

You can add the Nessie Java client to your project using Maven or Gradle. The recommended approach is to use the Nessie BOM (Bill of Materials) to ensure version compatibility across Nessie dependencies.

### Maven

```xml
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>org.projectnessie.nessie</groupId>
      <artifactId>nessie-bom</artifactId>
      <version>${nessie.version}</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>

<dependencies>
  <dependency>
    <groupId>org.projectnessie.nessie</groupId>
    <artifactId>nessie-client</artifactId>
  </dependency>
</dependencies>
```

### Gradle

```groovy
dependencies {
  implementation platform("org.projectnessie.nessie:nessie-bom:${nessieVersion}")
  implementation "org.projectnessie.nessie:nessie-client"
}
```

Sources: [build-tools-integration-tests/pom.xml:30-40](), [gradle/libs.versions.toml:12-22](), [build-tools-integration-tests/build.gradle:24-29]()

## Client Architecture

```mermaid
flowchart TB
    subgraph "Nessie Java Client"
        NessieClient["NessieClient Interface"]
        ClientBuilder["NessieClientBuilder"]
        AuthProvider["NessieAuthenticationProvider"]
        
        HttpClient["HttpClient"]
        
        ClientBuilder --> NessieClient
        NessieClient --> HttpClient
        AuthProvider --> HttpClient
    end
    
    subgraph "Authentication Providers"
        NoAuth["NoAuthenticationProvider"]
        BasicAuth["BasicAuthenticationProvider"]
        BearerAuth["BearerAuthenticationProvider"]
        OAuth2Auth["OAuth2Authenticator"]
        AWSAuth["AWSAuthenticationProvider"]
        
        AuthProvider --- NoAuth
        AuthProvider --- BasicAuth
        AuthProvider --- BearerAuth
        AuthProvider --- OAuth2Auth
        AuthProvider --- AWSAuth
    end
    
    subgraph "OAuth2 Implementation"
        OAuth2Client["OAuth2Client"]
        OAuth2Config["OAuth2ClientConfig"]
        Flows["OAuth2 Flows"]
        
        OAuth2Auth --> OAuth2Client
        OAuth2Client --> OAuth2Config
        OAuth2Client --> Flows
        
        Flows --> ClientCredentials["ClientCredentialsFlow"]
        Flows --> PasswordFlow["PasswordFlow"]
        Flows --> AuthCodeFlow["AuthorizationCodeFlow"]
        Flows --> DeviceCodeFlow["DeviceCodeFlow"]
        Flows --> TokenExchangeFlow["TokenExchangeFlow"]
        Flows --> RefreshTokensFlow["RefreshTokensFlow"]
    end
    
    NessieClient --> NessieServer["Nessie Server"]
```

Sources: [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java](), [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java](), [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2AuthenticatorConfig.java]()

## Creating a Client

The Nessie client is created using a builder pattern with configuration supplied via properties. The minimum required configuration is the URI of the Nessie server.

```java
// Create client with builder
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .build();

// Create client from configuration
NessieClient client = NessieClient.fromConfig(properties::getProperty);
```

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:27-28]()

## Authentication

Nessie supports multiple authentication methods, configured through the client builder. The authentication provider is determined by the `nessie.authentication.type` property.

```mermaid
flowchart TB
    Start["Client Creation"] --> AuthType{"Authentication Type?"}
    
    AuthType -->|"None"| NoAuth["No Authentication"]
    AuthType -->|"BASIC"| BasicAuth["Basic Auth"]
    AuthType -->|"BEARER"| BearerAuth["Bearer Token Auth"]
    AuthType -->|"OAUTH2"| OAuth2Auth["OAuth2 Auth"]
    AuthType -->|"AWS"| AWSAuth["AWS Auth"]
    
    BasicAuth --> BasicAuthConfig["Configure username\nand password"]
    BearerAuth --> BearerAuthConfig["Configure Bearer token"]
    OAuth2Auth --> OAuth2Config["Configure OAuth2 parameters"]
    AWSAuth --> AWSConfig["Configure AWS region\nand profile"]
    
    BasicAuthConfig --> CreateClient["Create Client"]
    BearerAuthConfig --> CreateClient
    OAuth2Config --> CreateClient
    AWSConfig --> CreateClient
    NoAuth --> CreateClient
```

### No Authentication

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .build();
```

### Basic Authentication

Basic authentication is provided for development purposes but isn't recommended for production use.

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeBasic("username", "password")
    .build();
```

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:37-49]()

### Bearer Token Authentication

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeBearer("your-token-here")
    .build();
```

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:51-53]()

### OAuth2 Authentication

Nessie provides a sophisticated OAuth2 authentication system supporting various grant types:

- Client Credentials
- Password
- Authorization Code
- Device Code
- Token Exchange

The OAuth2 client also supports token refreshing and impersonation.

```java
// Client credentials example
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeOAuth2()
    .oauth2ClientId("client-id")
    .oauth2ClientSecret("client-secret")
    .oauth2IssuerUrl("https://auth.example.org/")
    .build();

// Password grant example
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeOAuth2()
    .oauth2GrantType("password")
    .oauth2ClientId("client-id")
    .oauth2ClientSecret("client-secret")
    .oauth2Username("username")
    .oauth2Password("password")
    .oauth2IssuerUrl("https://auth.example.org/")
    .build();
```

Sources: [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:50-154](), [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:69-489]()

### AWS Authentication

For Nessie servers running in AWS environments:

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeAWS()
    .awsRegion("us-west-2")
    .build();
```

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:489-497]()

## OAuth2 Configuration Details

OAuth2 authentication is highly configurable, with support for multiple grant types and token refresh strategies. Here's an overview of the OAuth2 authentication flow:

```mermaid
sequenceDiagram
    participant Client as "Java Client"
    participant OAuth2Client as "OAuth2Client"
    participant AuthServer as "OAuth2 Server"
    participant Nessie as "Nessie Server"
    
    Client->>OAuth2Client: authenticate()
    
    alt Initial Authentication
        OAuth2Client->>AuthServer: Request tokens (based on grant type)
        AuthServer-->>OAuth2Client: Access token + refresh token
    else Token Refresh
        OAuth2Client->>AuthServer: Refresh token request
        AuthServer-->>OAuth2Client: New access token + refresh token
    end
    
    OAuth2Client-->>Client: Access token
    Client->>Nessie: API request with bearer token
    Nessie-->>Client: API response
    
    note over OAuth2Client: Background token refresh<br/>to maintain valid tokens
```

### OAuth2 Grant Types

The Nessie Java client supports these OAuth2 grant types:

1. **Client Credentials**: For service-to-service authentication
2. **Password**: For username/password authentication
3. **Authorization Code**: Interactive browser-based authentication
4. **Device Code**: For devices without a browser
5. **Token Exchange**: For token-to-token exchanges and impersonation

### Authorization Code Flow

For interactive browser-based authentication:

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeOAuth2()
    .oauth2GrantType("authorization_code")
    .oauth2ClientId("client-id")
    .oauth2ClientSecret("client-secret")
    .oauth2IssuerUrl("https://auth.example.org/")
    .build();
```

This will open a web browser for user authentication and handle the callback with the authorization code.

Sources: [api/client/src/main/java/org/projectnessie/client/auth/oauth2/AuthorizationCodeFlow.java:48-240]()

### Device Code Flow

For devices without a browser:

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeOAuth2()
    .oauth2GrantType("device_code")
    .oauth2ClientId("client-id")
    .oauth2ClientSecret("client-secret")
    .oauth2IssuerUrl("https://auth.example.org/")
    .build();
```

This will display a device code and URL for the user to visit on another device, then poll for authentication completion.

Sources: [api/client/src/main/java/org/projectnessie/client/auth/oauth2/DeviceCodeFlow.java:34-156]()

### Token Refresh

The OAuth2 client automatically refreshes tokens before they expire, maintaining valid authentication without user intervention:

```mermaid
flowchart TD
    Start["OAuth2Client.authenticate()"] --> TokenCheck{"Tokens available?"}
    TokenCheck -->|"Yes"| ValidCheck{"Tokens valid?"}
    TokenCheck -->|"No"| FetchNew["Fetch new tokens"]
    
    ValidCheck -->|"Yes"| ReturnToken["Return Access Token"]
    ValidCheck -->|"No"| RefreshCheck{"Refresh Token available?"}
    
    RefreshCheck -->|"Yes"| RefreshToken["Refresh Tokens"]
    RefreshCheck -->|"No"| FetchNew
    
    RefreshToken --> TokensReceived{"Refresh successful?"}
    FetchNew --> TokensReceived
    
    TokensReceived -->|"Yes"| ScheduleRefresh["Schedule background refresh"]
    TokensReceived -->|"No"| RetryFetch["Retry with new tokens"]
    
    ScheduleRefresh --> ReturnToken
    RetryFetch --> TokensReceived
```

Sources: [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:176-219](), [api/client/src/main/java/org/projectnessie/client/auth/oauth2/RefreshTokensFlow.java:25-40]()

## Client Configuration

The Nessie client offers many configuration options:

| Category | Configuration Option | Property | Description |
|----------|---------------------|----------|-------------|
| Connection | Server URI | `nessie.uri` | URI of the Nessie server |
| | Read Timeout | `nessie.transport.read-timeout` | Timeout in milliseconds for read operations |
| | Connect Timeout | `nessie.transport.connect-timeout` | Timeout in milliseconds for connection establishment |
| | Disable Compression | `nessie.transport.disable-compression` | Whether to disable compression on the network layer |
| Authentication | Auth Type | `nessie.authentication.type` | Authentication provider type: BASIC, BEARER, OAUTH2, AWS |
| | Bearer Token | `nessie.authentication.token` | Token for bearer authentication |
| | OAuth2 Issuer URL | `nessie.authentication.oauth2.issuer-url` | Root URL of the OpenID Connect identity provider |
| | OAuth2 Grant Type | `nessie.authentication.oauth2.grant-type` | OAuth2 grant type to use |
| Reference | Default Reference | `nessie.ref` | Name of the initial Nessie reference, usually "main" |
| | Reference Hash | `nessie.ref.hash` | Commit ID on the reference |
| Commit Metadata | Commit Message | `nessie.commit-meta.message` | Override all commit messages |
| | Commit Author | `nessie.commit-meta.authors` | Set/override the author of all commits |
| | Signed-off-by | `nessie.commit-meta.signed-off-by` | Set/override the signed-off-by of all commits |
| API | API Version | `nessie.client-api-version` | Explicitly specify the Nessie API version |
| | API Compatibility Check | `nessie.enable-api-compatibility-check` | Enable API compatibility check when creating the client |

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:22-683]()

## Common Operations

Once you have created a Nessie client, you can perform various operations on the Nessie repository:

### References (Branches and Tags)

```java
// Get all references
client.getAllReferences().stream()
    .forEach(System.out::println);

// Get a specific branch
Reference branch = client.getReference().refName("main").get();

// Create a new branch
client.createReference()
    .sourceRefName("main")
    .name("new-branch")
    .create();

// Delete a branch
client.deleteReference()
    .name("old-branch")
    .delete();
```

### Contents

```java
// Get content keys at a reference
client.getEntries()
    .refName("main")
    .stream()
    .forEach(System.out::println);

// Get content for a specific key
Content content = client.getContent()
    .refName("main")
    .key(ContentKey.of("path", "to", "table"))
    .get();
```

### Commit Operations

```java
// Create a commit
client.commit()
    .refName("feature-branch")
    .hash(branch.getHash())
    .message("Adding new table")
    .addedContents(Arrays.asList(
        Put.of(ContentKey.of("path", "to", "table"), tableContent)
    ))
    .commit();

// Merge branches
client.mergeRefIntoBranch()
    .fromRef("feature-branch")
    .toBranch("main")
    .merge();
```

## Advanced Topics

### Custom HTTP Client Configuration

Nessie supports configuring the underlying HTTP client:

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .clientBuilderName("JavaHttp") // Use Java HTTP client
    .connectTimeout(10000) // 10 seconds
    .readTimeout(30000) // 30 seconds
    .disableCompression(false)
    .build();
```

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:528-648]()

### OAuth2 Token Refresh Strategy

The OAuth2 client implements a sophisticated token refresh strategy:

1. Access tokens are automatically refreshed in the background before they expire
2. Refresh is attempted using a refresh token if available
3. If refresh token is missing or expired, new tokens are obtained
4. Token refresh is paused during periods of inactivity to conserve resources
5. Token refresh automatically resumes when the client is used again

You can configure this behavior:

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .authenticationTypeOAuth2()
    .oauth2ClientId("client-id")
    .oauth2ClientSecret("client-secret")
    .oauth2IssuerUrl("https://auth.example.org/")
    .oauth2RefreshSafetyWindow("PT30S") // Refresh 30 seconds before expiry
    .oauth2PreemptiveTokenRefreshIdleTimeout("PT1M") // Pause refresh after 1 minute of inactivity
    .build();
```

Sources: [api/client/src/main/java/org/projectnessie/client/auth/oauth2/OAuth2Client.java:176-219](), [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:189-256]()

### Error Handling

The client throws appropriate exceptions for different error conditions:

- `NessieNotFoundException`: When a reference or content does not exist
- `NessieConflictException`: When there's a conflict during operations like commit or merge
- `NessieReferenceNotFoundException`: When a specified reference does not exist
- `NessieReferenceAlreadyExistsException`: When attempting to create a reference that already exists

```java
try {
    client.getReference().refName("non-existent").get();
} catch (NessieNotFoundException e) {
    // Handle reference not found
}
```

### Multi-Version API Support

The client supports different versions of the Nessie API:

```java
NessieClient client = NessieClient.builder()
    .uri("https://nessie.example.org/api/v2")
    .apiVersion(2) // Explicitly specify API version
    .enableApiCompatibilityCheck(true) // Check API compatibility
    .build();
```

Sources: [api/client/src/main/java/org/projectnessie/client/NessieConfigConstants.java:647-656]()

## Conclusion

The Nessie Java Client provides a rich and flexible API for interacting with Nessie repositories. With comprehensive authentication support (especially OAuth2), extensive configuration options, and a clean API for version control operations, it offers everything needed to integrate Nessie with Java applications.

For more information on specific integrations, refer to [Spark Integration](#4.3) and [Python Client](#4.4) documentation.

---

# Page: Spark Integration

# Spark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-logic/src/main/kotlin/PublishingHelperPlugin.kt](build-logic/src/main/kotlin/PublishingHelperPlugin.kt)
- [build-logic/src/main/kotlin/nessie-common-src.gradle.kts](build-logic/src/main/kotlin/nessie-common-src.gradle.kts)
- [build.gradle.kts](build.gradle.kts)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [gc/gc-base/build.gradle.kts](gc/gc-base/build.gradle.kts)
- [gc/gc-iceberg-files/build.gradle.kts](gc/gc-iceberg-files/build.gradle.kts)
- [gc/gc-iceberg-inttest/build.gradle.kts](gc/gc-iceberg-inttest/build.gradle.kts)
- [gc/gc-iceberg-mock/build.gradle.kts](gc/gc-iceberg-mock/build.gradle.kts)
- [gc/gc-iceberg/build.gradle.kts](gc/gc-iceberg/build.gradle.kts)
- [gc/gc-tool-inttest/build.gradle.kts](gc/gc-tool-inttest/build.gradle.kts)
- [gc/gc-tool/build.gradle.kts](gc/gc-tool/build.gradle.kts)
- [nessie-iceberg/build.gradle.kts](nessie-iceberg/build.gradle.kts)
- [servers/quarkus-server/README.md](servers/quarkus-server/README.md)
- [site/docs/blog/index.md](site/docs/blog/index.md)
- [site/docs/community.md](site/docs/community.md)
- [site/docs/guides/index.md](site/docs/guides/index.md)
- [site/docs/guides/introduction.md](site/docs/guides/introduction.md)
- [site/docs/guides/keycloak.md](site/docs/guides/keycloak.md)
- [site/docs/guides/spark-s3.md](site/docs/guides/spark-s3.md)
- [site/docs/guides/try-nessie.md](site/docs/guides/try-nessie.md)
- [site/docs/img/nessie-banner-black.png](site/docs/img/nessie-banner-black.png)
- [site/docs/img/nessie-banner-blue.png](site/docs/img/nessie-banner-blue.png)
- [site/docs/img/nessie-git.png](site/docs/img/nessie-git.png)
- [site/docs/img/nessie-gnarly.png](site/docs/img/nessie-gnarly.png)
- [site/docs/img/nessie-look-left.png](site/docs/img/nessie-look-left.png)
- [site/docs/img/nessie-look-right.png](site/docs/img/nessie-look-right.png)
- [site/docs/img/nessie-look.png](site/docs/img/nessie-look.png)
- [site/docs/img/nessie-smile.png](site/docs/img/nessie-smile.png)
- [site/docs/index.md](site/docs/index.md)
- [site/overrides/home.html](site/overrides/home.html)
- [site/overrides/main2.html](site/overrides/main2.html)
- [site/overrides/partials/footer.html](site/overrides/partials/footer.html)
- [site/requirements.txt](site/requirements.txt)
- [tools/content-generator/README.md](tools/content-generator/README.md)
- [tools/storage/uri/build.gradle.kts](tools/storage/uri/build.gradle.kts)

</details>



This page describes how to integrate Apache Spark with Nessie to leverage Git-like versioning semantics for your data lake. Nessie's Spark integration allows you to use Spark SQL to perform data operations while maintaining version control capabilities such as branches, tags, and commits.

For information about using the Nessie REST API directly, see [REST API](#4.1).

For information about using the Nessie Java client, see [Java Client](#4.2).

For information about Python integration, see [Python Client and Demos](#4.4).

## Architecture

The Nessie Spark integration consists of several key components that work together to provide version control capabilities for Apache Spark.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Client Applications"
        SparkSQL["Spark SQL"]
        SparkDF["Spark DataFrames"]
    end
    
    subgraph "Nessie Integration Layer"
        SparkExt["NessieSparkSessionExtensions"]
        NessieCatalog["NessieCatalog"]
    end
    
    subgraph "Storage Layer"
        IcebergAPI["Iceberg API"]
        NessieClient["Nessie Java Client"]
        NessieServer["Nessie Server"]
        ObjectStore["Object Storage (S3, GCS, ADLS)"]
    end
    
    SparkSQL --> SparkExt
    SparkDF --> SparkExt
    SparkExt --> NessieCatalog
    NessieCatalog --> IcebergAPI
    NessieCatalog --> NessieClient
    IcebergAPI --> ObjectStore
    NessieClient --> NessieServer
```

Sources: [site/docs/guides/spark-s3.md](site/docs/guides/spark-s3.md), [site/docs/guides/try-nessie.md](site/docs/guides/try-nessie.md)

### Components

- **NessieSparkSessionExtensions**: Extends Spark SQL with version control capabilities and registers custom SQL rules and commands
- **NessieCatalog**: Integrates with Apache Iceberg to provide versioned table access and translates between Spark catalog operations and Nessie operations
- **Nessie Java Client**: Handles communication with the Nessie server for version control operations
- **Iceberg API**: Manages table metadata and data files in the underlying storage system

## Configuration

To use Nessie with Spark, you need to configure your Spark session with appropriate dependencies and properties.

### Configuration Diagram

```mermaid
graph TB
    subgraph "Spark Session Configuration"
        SparkSession["Spark Session"]
        Extensions["spark.sql.extensions"]
        Catalog["spark.sql.catalog.nessie"]
    end
    
    subgraph "Catalog Configuration"
        Type["type"]
        URI["uri"]
        Warehouse["warehouse"]
        CatalogImpl["catalog-impl"]
        IOImpl["io-impl"]
        Ref["ref"]
        Auth["Authentication properties"]
    end
    
    SparkSession --> Extensions
    SparkSession --> Catalog
    
    Catalog --> Type
    Catalog --> URI
    Catalog --> Warehouse
    Catalog --> CatalogImpl
    Catalog --> IOImpl
    Catalog --> Ref
    Catalog --> Auth
```

Sources: [site/docs/guides/spark-s3.md:41-54](site/docs/guides/spark-s3.md:41-54), [site/docs/guides/try-nessie.md:24-35](site/docs/guides/try-nessie.md:24-35)

### Example Configuration

For S3 with direct catalog integration:

```
spark-sql \
 --packages \
org.projectnessie.nessie-integrations:nessie-spark-extensions-3.5_2.12:0.60.0,\
org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0,\
org.apache.iceberg:iceberg-aws-bundle:1.5.0 \
 --conf spark.sql.extensions=org.projectnessie.spark.extensions.NessieSparkSessionExtensions,org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions \
 --conf spark.sql.catalog.nessie=org.apache.iceberg.spark.SparkCatalog \
 --conf spark.sql.catalog.nessie.warehouse=s3://bucket-name \
 --conf spark.sql.catalog.nessie.catalog-impl=org.apache.iceberg.nessie.NessieCatalog \
 --conf spark.sql.catalog.nessie.io-impl=org.apache.iceberg.aws.s3.S3FileIO \
 --conf spark.sql.catalog.nessie.uri=http://nessie-server:19120/api/v1 \
 --conf spark.sql.catalog.nessie.ref=main \
 --conf spark.sql.catalog.nessie.cache-enabled=false
```

For REST API integration with authentication:

```
spark-sql \
 --packages \
org.projectnessie.nessie-integrations:nessie-spark-extensions-3.5_2.12:0.60.0,\
org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0,\
org.apache.iceberg:iceberg-aws-bundle:1.5.0 \
 --conf spark.sql.extensions=org.projectnessie.spark.extensions.NessieSparkSessionExtensions,org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions \
 --conf spark.sql.catalog.nessie=org.apache.iceberg.spark.SparkCatalog \
 --conf spark.sql.catalog.nessie.type=rest \
 --conf spark.sql.catalog.nessie.uri=http://nessie-server:19120/iceberg/main/ \
 --conf spark.sql.catalog.nessie.warehouse=s3://bucket-name \
 --conf spark.sql.catalog.nessie.scope=catalog sign \
 --conf spark.sql.catalog.nessie.oauth2-server-uri=http://auth-server:8080/token \
 --conf spark.sql.catalog.nessie.credential=username:password
```

Sources: [site/docs/guides/spark-s3.md:41-54](site/docs/guides/spark-s3.md:41-54), [site/docs/guides/try-nessie.md:24-35](site/docs/guides/try-nessie.md:24-35)

### Key Configuration Properties

| Property | Description | Example |
|----------|-------------|---------|
| spark.sql.extensions | Spark SQL extensions to load | org.projectnessie.spark.extensions.NessieSparkSessionExtensions |
| spark.sql.catalog.nessie | Catalog implementation class | org.apache.iceberg.spark.SparkCatalog |
| spark.sql.catalog.nessie.type | Integration type (REST or direct) | rest |
| spark.sql.catalog.nessie.warehouse | Location for data files | s3://bucket-name |
| spark.sql.catalog.nessie.catalog-impl | Nessie catalog implementation | org.apache.iceberg.nessie.NessieCatalog |
| spark.sql.catalog.nessie.io-impl | FileIO implementation for storage | org.apache.iceberg.aws.s3.S3FileIO |
| spark.sql.catalog.nessie.uri | Nessie server URI | http://nessie-server:19120/api/v1 |
| spark.sql.catalog.nessie.ref | Branch or tag to use | main |
| spark.sql.catalog.nessie.scope | Authentication scope | catalog sign |
| spark.sql.catalog.nessie.oauth2-server-uri | OAuth2 server URI | http://auth-server:8080/token |
| spark.sql.catalog.nessie.credential | Basic auth credentials | username:password |
| spark.sql.catalog.nessie.cache-enabled | Whether to cache metadata | false |

Sources: [site/docs/guides/spark-s3.md:41-54](site/docs/guides/spark-s3.md:41-54), [site/docs/guides/keycloak.md:75-93](site/docs/guides/keycloak.md:75-93)

## Usage

Once configured, you can use Spark SQL to interact with tables managed by Nessie.

### Basic Operations

```sql
-- Use the Nessie catalog
USE nessie;

-- Create a table
CREATE TABLE demo (id BIGINT, data STRING);

-- Insert data
INSERT INTO demo VALUES (1, 'a');

-- Query data
SELECT * FROM demo;
```

Sources: [site/docs/guides/spark-s3.md:113-131](site/docs/guides/spark-s3.md:113-131)

### Version Control Operations

The Nessie Spark integration enhances Spark SQL with Git-like version control capabilities:

```mermaid
graph LR
    Main["main branch"] --> Feature["feature branch"]
    Feature --> Changes["Make changes"]
    Changes --> Tag["Create tag v1.0"]
    Changes --> Merge["Merge to main"]
    Main --> Main2["Updated main"]
```

Example operations:

```sql
-- Access data at a specific reference (tag or commit)
SELECT * FROM nessie.`@v1.0`.demo;

-- Access data from a specific branch
SELECT * FROM nessie.feature_branch.demo;

-- Switch to a specific branch
USE nessie.feature_branch;
```

Sources: [site/docs/guides/introduction.md:38-66](site/docs/guides/introduction.md:38-66)

## Module Structure

The Nessie Spark integration is organized into multiple modules to support different Spark versions:

```mermaid
graph TB
    Base["nessie-spark-extensions-base_2.12"] --> V33["nessie-spark-extensions-3.3_2.12"]
    Base --> V34["nessie-spark-extensions-3.4_2.12"]
    Base --> V35["nessie-spark-extensions-3.5_2.12"]
    
    Tests["nessie-spark-extensions-basetests_2.12"] --> TestImpl["Version-specific tests"]
```

Sources: [gc/gc-iceberg-inttest/build.gradle.kts:61-70](gc/gc-iceberg-inttest/build.gradle.kts:61-70), [gc/gc-tool-inttest/build.gradle.kts:59-62](gc/gc-tool-inttest/build.gradle.kts:59-62)

Components:
- **Base Module**: Contains shared code for all Spark versions
- **Version-Specific Modules**: Implement functionality for specific Spark versions
- **Test Modules**: Provide testing utilities for the extensions

## Supported Spark Versions

The Nessie Spark integration supports multiple Spark versions:

| Spark Version | Scala Version | Module Name |
|---------------|--------------|-------------|
| 3.5 | 2.12 | nessie-spark-extensions-3.5_2.12 |
| 3.4 | 2.12 | nessie-spark-extensions-3.4_2.12 |
| 3.3 | 2.12 | nessie-spark-extensions-3.3_2.12 |

Sources: [gc/gc-iceberg-inttest/build.gradle.kts:26](gc/gc-iceberg-inttest/build.gradle.kts:26), [gc/gc-tool-inttest/build.gradle.kts:26](gc/gc-tool-inttest/build.gradle.kts:26)

## Integration with Object Storage

Nessie Spark integration supports various object storage systems for storing data files:

```mermaid
graph TB
    subgraph "Nessie + Spark"
        NessieSparkExt["NessieSparkSessionExtensions"]
        NessieCatalog["NessieCatalog"]
        IcebergFileIO["Iceberg FileIO"]
    end
    
    subgraph "Object Storage"
        S3["Amazon S3"]
        GCS["Google Cloud Storage"]
        ADLS["Azure Data Lake Storage"]
        MinIO["MinIO (S3-compatible)"]
    end
    
    NessieSparkExt --> NessieCatalog
    NessieCatalog --> IcebergFileIO
    IcebergFileIO --> S3
    IcebergFileIO --> GCS
    IcebergFileIO --> ADLS
    IcebergFileIO --> MinIO
```

Sources: [site/docs/guides/spark-s3.md:10-136](site/docs/guides/spark-s3.md:10-136), [gc/gc-iceberg-files/build.gradle.kts:35-50](gc/gc-iceberg-files/build.gradle.kts:35-50)

Each storage system requires specific configuration properties:

| Storage | FileIO Implementation | Additional Properties |
|---------|----------------------|----------------------|
| Amazon S3 | org.apache.iceberg.aws.s3.S3FileIO | AWS SDK dependencies required |
| Google Cloud Storage | org.apache.iceberg.gcp.gcs.GCSFileIO | GCS SDK dependencies required |
| Azure Data Lake | org.apache.iceberg.azure.adls.ADLSFileIO | Azure SDK dependencies required |
| MinIO | org.apache.iceberg.aws.s3.S3FileIO | s3.endpoint configuration required |

Sources: [site/docs/guides/spark-s3.md:66-104](site/docs/guides/spark-s3.md:66-104), [gc/gc-iceberg-files/build.gradle.kts:35-50](gc/gc-iceberg-files/build.gradle.kts:35-50)

---

# Page: Python Client and Demos

# Python Client and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [version.txt](version.txt)

</details>



This page provides an overview of the Python client for Nessie and demonstrates how Python developers can interact with Nessie's version control system for data lakes. For information about the Java client, see [Java Client](#4.2).

## Overview

The Python client for Nessie, known as `pynessie`, provides a Python interface to interact with Nessie repositories. It allows Python developers to manage branches, commits, tags, and content (tables, views) in a Nessie catalog.

The Python ecosystem integration with Nessie enables data scientists and engineers to incorporate version control into their Python-based data workflows.

## Architecture

The diagram below illustrates how the Python client fits into the Nessie architecture:

```mermaid
graph TD
    subgraph "Client Applications"
        PyClient["Python Client (pynessie)"]
        Notebooks["Jupyter Notebooks"]
        PySpark["PySpark Applications"]
        Scripts["Python Scripts"]
    end
    
    subgraph "Nessie Server"
        API["REST API Layer"]
        VersionStore["Version Store"]
        Catalog["Catalog Service"]
    end
    
    PyClient --> API
    Notebooks --> PyClient
    PySpark --> PyClient
    Scripts --> PyClient
    
    API --> VersionStore
    API --> Catalog
    
    Catalog --> ObjectStorage["Object Storage (S3/GCS/ADLS)"]
```

Sources: README.md

## Installation

You can install the Python client using pip:

```bash
pip install pynessie
```

Sources: README.md

## Client Usage

The Python client provides programmatic access to Nessie repositories through a simple API:

```mermaid
sequenceDiagram
    participant User as "Python Developer"
    participant Client as "pynessie Client"
    participant Server as "Nessie Server"
    participant Store as "Version Store"
    
    User->>Client: Create client instance
    Client->>Server: Authentication request
    Server-->>Client: Authentication response
    
    User->>Client: List branches
    Client->>Server: GET /api/v2/trees
    Server->>Store: Retrieve branches
    Store-->>Server: Branch data
    Server-->>Client: Branch listing
    Client-->>User: Branch objects
    
    User->>Client: Create branch
    Client->>Server: POST /api/v2/trees
    Server->>Store: Create branch
    Store-->>Server: Confirmation
    Server-->>Client: Success response
    Client-->>User: Branch created
    
    User->>Client: Commit changes
    Client->>Server: POST /api/v2/trees/{branch}/commit
    Server->>Store: Apply operations
    Store-->>Server: Commit hash
    Server-->>Client: Commit response
    Client-->>User: Commit result
```

Sources: README.md

## Python Client API

The Python client provides a set of core operations for interacting with Nessie:

| Operation | Description |
|-----------|-------------|
| Connect | Establish connection to a Nessie server |
| List branches/tags | Retrieve available branches and tags |
| Create/delete branch | Branch management operations |
| Create/delete tag | Tag management operations |
| List entries | List content entries at a path |
| Get entry | Retrieve specific content entry |
| Commit changes | Submit operations (add/update/delete) to a branch |
| View history | See commit history for a branch or content |
| Merge | Merge changes from one branch to another |

Sources: README.md

## Integration with Python Data Tools

Python developers can integrate Nessie with popular data processing tools through the Python client:

```mermaid
graph LR
    subgraph "Python Client"
        Pynessie["pynessie"]
    end
    
    subgraph "Data Processing Tools"
        Pandas["pandas"]
        PyIceberg["PyIceberg"]
        PyArrow["PyArrow"]
        PySpark["PySpark"]
    end
    
    Pynessie --> PyIceberg
    PyIceberg --> Pandas
    PyIceberg --> PyArrow
    Pynessie --> PySpark
```

Sources: README.md

### Integration with PySpark

When working with PySpark, you can use the Nessie catalog by configuring your SparkSession:

```python
from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Nessie PySpark Example") \
    .config("spark.sql.catalog.nessie", "org.apache.iceberg.spark.SparkCatalog") \
    .config("spark.sql.catalog.nessie.catalog-impl", "org.apache.iceberg.nessie.NessieCatalog") \
    .config("spark.sql.catalog.nessie.uri", "http://localhost:19120/api/v2") \
    .config("spark.sql.catalog.nessie.ref", "main") \
    .config("spark.sql.catalog.nessie.warehouse", "s3a://my-bucket/warehouse") \
    .getOrCreate()
```

Sources: README.md

### Integration with PyIceberg

Nessie also works with PyIceberg for Python-native Iceberg table operations:

```python
from pyiceberg.catalog import load_catalog

# Configure and load the Nessie catalog
catalog = load_catalog(
    "nessie",
    uri="http://localhost:19120/api/v2",
    ref="main",
    warehouse="s3://my-bucket/warehouse"
)

# List namespaces
namespaces = catalog.list_namespaces()

# List tables in a namespace
tables = catalog.list_tables("example")

# Load a table
table = catalog.load_table("example.table1")

# Read table into a pandas DataFrame
df = table.scan().to_pandas()
```

Sources: README.md

## Demo Scenarios

Below are some common workflows demonstrating how to use the Python client with Nessie.

### Basic Version Control Workflow

1. Connect to Nessie server
2. Create a feature branch from main
3. Make changes in your data processing code
4. Commit the changes to your feature branch
5. Merge the feature branch back to main

### Collaborative Data Science Workflow

```mermaid
graph TD
    Start["Start Project"] --> CreateBranch["Create Feature Branch"]
    CreateBranch --> WorkInNotebook["Work in Jupyter Notebook"]
    WorkInNotebook --> CommitChanges["Commit Table Changes"]
    CommitChanges --> PRReview["Pull Request & Review"]
    PRReview --> Merge["Merge to Main Branch"]
    Merge --> Production["Deploy to Production"]
    
    subgraph "Data Scientist A"
        CreateBranch
        WorkInNotebook
        CommitChanges
    end
    
    subgraph "Data Engineer"
        PRReview
        Merge
        Production
    end
```

Sources: README.md

### Time Travel Demonstration

```python
# Access data at a specific commit
from pyiceberg.catalog import load_catalog

# Load catalog pointing to a specific commit
catalog = load_catalog(
    "nessie",
    uri="http://localhost:19120/api/v2",
    ref="abcdef123456789", # Commit hash
    warehouse="s3://my-bucket/warehouse"
)

# Compare data across different points in time
current_data = load_catalog("nessie", ref="main").load_table("example.table").scan().to_pandas()
old_data = load_catalog("nessie", ref="abcdef123456789").load_table("example.table").scan().to_pandas()

# Analyze differences
differences = current_data.compare(old_data)
```

Sources: README.md

## Best Practices for Python Integration

When working with Nessie in Python environments:

1. **Automate commit management** - Use context managers or decorators to handle commits automatically
2. **Keep branches short-lived** - Merge feature branches promptly to reduce conflicts
3. **Use meaningful commit messages** - Include context about data changes
4. **Leverage tags for important milestones** - Tag stable versions of your data
5. **Maintain branch discipline** - Follow Git-like workflows with clear branch purposes
6. **Combine with CI/CD** - Automate testing and deployment of data changes

Sources: README.md

## Conclusion

The Python client for Nessie enables seamless integration of Git-like version control for data lakes into Python workflows. Whether you're using PySpark, PyIceberg, or other Python data tools, Nessie provides the capability to version your data assets alongside your code.

For more information on setting up Nessie with specific technologies like Spark, see [Spark Integration](#4.3).

Sources: README.md

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [build-logic/src/main/kotlin/PublishingHelperPlugin.kt](build-logic/src/main/kotlin/PublishingHelperPlugin.kt)
- [build-logic/src/main/kotlin/nessie-common-src.gradle.kts](build-logic/src/main/kotlin/nessie-common-src.gradle.kts)
- [build.gradle.kts](build.gradle.kts)
- [gc/gc-base/build.gradle.kts](gc/gc-base/build.gradle.kts)
- [gc/gc-iceberg-files/build.gradle.kts](gc/gc-iceberg-files/build.gradle.kts)
- [gc/gc-iceberg-inttest/build.gradle.kts](gc/gc-iceberg-inttest/build.gradle.kts)
- [gc/gc-iceberg-mock/build.gradle.kts](gc/gc-iceberg-mock/build.gradle.kts)
- [gc/gc-iceberg/build.gradle.kts](gc/gc-iceberg/build.gradle.kts)
- [gc/gc-tool-inttest/build.gradle.kts](gc/gc-tool-inttest/build.gradle.kts)
- [gc/gc-tool/build.gradle.kts](gc/gc-tool/build.gradle.kts)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [nessie-iceberg/build.gradle.kts](nessie-iceberg/build.gradle.kts)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [tools/dockerbuild/docker/Dockerfile-admintool](tools/dockerbuild/docker/Dockerfile-admintool)
- [tools/dockerbuild/docker/Dockerfile-cli](tools/dockerbuild/docker/Dockerfile-cli)
- [tools/dockerbuild/docker/Dockerfile-gctool](tools/dockerbuild/docker/Dockerfile-gctool)
- [tools/dockerbuild/docker/Dockerfile-server](tools/dockerbuild/docker/Dockerfile-server)
- [tools/storage/uri/build.gradle.kts](tools/storage/uri/build.gradle.kts)
- [version.txt](version.txt)

</details>



This page provides an overview of the auxiliary tools available in Project Nessie, their purpose, configuration options, and usage patterns. These tools complement the core Nessie server and help with management, maintenance, and data cleanup tasks.

## Overview of Nessie Tools

Project Nessie provides several standalone tools to help users interact with and maintain their Nessie deployments:

```mermaid
graph TD
    subgraph "Project Nessie Tools"
        CLI["Command-Line Interface (CLI)"]
        GC["Garbage Collection Tool"]
        Admin["Server Admin Tool"]
    end
    
    subgraph "Nessie Server"
        API[REST API Layer]
        VersionStore[Version Store]
        Catalog[Catalog Service]
    end
    
    subgraph "Object Storage"
        S3[Amazon S3]
        GCS[Google Cloud Storage]
        ADLS[Azure Data Lake]
    end
    
    CLI -->|Manages references<br>and content| API
    GC -->|Queries references<br>and content| API
    GC -->|Cleans up orphaned files| S3
    GC -->|Cleans up orphaned files| GCS
    GC -->|Cleans up orphaned files| ADLS
    Admin -->|Repository management| API
    Admin -->|Migration/Export/Import| VersionStore
    
    Catalog --> S3
    Catalog --> GCS
    Catalog --> ADLS
```

Sources:
- [README.md:15-23]()
- [build.gradle.kts:311-321]()
- [CHANGELOG.md:302-306]()
- [CHANGELOG.md:263-269]()

## Command-Line Interface (CLI)

The Nessie CLI is a Java-based command-line tool that provides a SQL-like interface for interacting with Nessie repositories. It replaced the older Python-based CLI tool.

### Installation and Usage

The CLI tool can be installed and used in various ways:

1. **Docker**:
   ```bash
   docker run -it ghcr.io/projectnessie/nessie-cli
   ```

2. **Java JAR**:
   Download the standalone JAR file and run:
   ```bash
   java -jar nessie-cli.jar
   ```

### Features

- SQL-like syntax for commands
- Interactive REPL (Read-Eval-Print Loop) with history
- Command auto-completion
- Syntax highlighting
- Built-in help and documentation
- Reference name completion
- Paging for long outputs

```mermaid
flowchart TD
    Start[CLI Start] --> REPL[Interactive REPL]
    REPL --> Commands
    
    subgraph "Commands"
        CONNECT["CONNECT - Connect to a Nessie server"]
        LIST["LIST - List references, tags, or content"]
        CREATE["CREATE - Create references"]
        MERGE["MERGE - Merge branches"]
        ASSIGN["ASSIGN - Update references"]
        DROP["DROP - Delete references"]
        REVERT["REVERT - Revert content to previous state"]
        HELP["HELP - Display help information"]
    end
    
    REPL --> Exit[Exit CLI]
```

Sources:
- [tools/dockerbuild/docker/Dockerfile-cli:1-26]()
- [CHANGELOG.md:687-689]()
- [CHANGELOG.md:521-522]()
- [README.md:41-45]()

## Garbage Collection Tool

The Nessie Garbage Collection (GC) tool is responsible for cleaning up orphaned data files in object storage systems that are no longer referenced by the Nessie metadata. It works with various object storage backends including Amazon S3, Google Cloud Storage, and Azure Data Lake Storage.

```mermaid
flowchart TD
    Start[Start GC Tool] --> Configuration[Configure GC Tool]
    Configuration --> Catalog[Connect to Nessie Catalog]
    Catalog --> Mark[Mark Phase: Identify Live Content]
    Mark --> Map[Map Live Content to Storage Files]
    Map --> Sweep[Sweep Phase: Remove Orphaned Files]
    Sweep --> Logging[Record GC Run Results]
    Logging --> End[End GC Process]

    subgraph "Configuration Options"
        Cutoff["Cutoff Policy (time or commits)"]
        Storage["Storage Backend (S3/GCS/ADLS)"]
        Auth["Authentication Options"]
        Policy["Retention Policy"]
    end
```

### Key Features

1. **Mark and Sweep Algorithm**: Identifies live content in Nessie, maps it to files in object storage, and removes orphaned files.
2. **Multiple Storage Backends**: Supports Amazon S3, Google Cloud Storage, and Azure Data Lake Storage.
3. **Configurable Retention Policies**: Can be configured to maintain a specific number of commits or data older than a certain time.
4. **Support for Iceberg Tables**: Specifically handles Iceberg table files, including metadata, manifests, and data files.
5. **Handles Special Files**: Properly manages statistics files and partition statistics.

### Usage

The GC tool can be run as a Docker container or directly as a Java application:

```bash
# Docker
docker run --rm ghcr.io/projectnessie/nessie-gc [options]

# Java
java -jar nessie-gc.jar [options]
```

Sources:
- [tools/dockerbuild/docker/Dockerfile-gctool:1-24]()
- [gc/gc-tool/build.gradle.kts:31-95]()
- [gc/gc-base/build.gradle.kts:22-23]()
- [CHANGELOG.md:412-416]()
- [CHANGELOG.md:534-536]()

## Server Admin Tool

The Server Admin Tool (formerly known as `nessie-quarkus-cli`) is used for repository management tasks such as export, import, migration, and maintenance. It provides administrative capabilities that aren't available through the standard CLI.

```mermaid
flowchart TD
    Start[Start Admin Tool] --> Commands

    subgraph "Commands"
        Export["export - Export repository content"]
        Import["import - Import repository content"]
        Cleanup["cleanup-repository - Remove unneeded objects"]
        CutHistory["cut-history - Detach commits from predecessors"]
    end

    Export --> Formats["Output Formats:<br>DIRECTORY, ZIP"]
    Import --> Formats
    Cleanup --> Objects["Object Types:<br>Commits, References, Content"]
    CutHistory --> CommitLog["Commit Log<br>Management"]
```

### Key Features

1. **Repository Export/Import**: Export and import repositories for backup, migration, or transfer between Nessie instances.
2. **Repository Cleanup**: Remove unneeded objects from the backend database to optimize storage.
3. **Cut History**: Advanced functionality to detach certain commits from their predecessors, allowing for history modification.
4. **Multiple Output Formats**: Support for directory-based and ZIP-based exports.

### Usage

The Server Admin Tool can be run as a Docker container or directly as a Java application:

```bash
# Docker
docker run --rm ghcr.io/projectnessie/nessie-server-admin-tool [command] [options]

# Java
java -jar nessie-server-admin-tool.jar [command] [options]
```

Sources:
- [tools/dockerbuild/docker/Dockerfile-admintool:1-28]()
- [CHANGELOG.md:182-183]()
- [CHANGELOG.md:263-269]()
- [CHANGELOG.md:302-306]()
- [CHANGELOG.md:367-369]()

## Docker Images

All Nessie tools are available as Docker images, making them easy to run in any environment that supports Docker. The images use security-enhanced configurations with non-root users:

```mermaid
graph TD
    subgraph "Nessie Docker Images"
        CLI_Image["ghcr.io/projectnessie/nessie-cli"]
        GC_Image["ghcr.io/projectnessie/nessie-gc"]
        Admin_Image["ghcr.io/projectnessie/nessie-server-admin-tool"]
        Server_Image["ghcr.io/projectnessie/nessie"]
    end
    
    User[/"User"/] --> CLI_Image
    User --> GC_Image
    User --> Admin_Image
    User --> Server_Image
    
    CLI_Image --> NessieAPI["Nessie API"]
    GC_Image --> NessieAPI
    GC_Image --> ObjectStorage["Object Storage"]
    Admin_Image --> NessieAPI
    Server_Image --> NessieAPI
```

### Security Notes

As of Nessie 0.96.0, all Docker images execute as user `nessie` (UID 10000 and GID 10001), a security improvement over the previous configuration. If you have custom configurations that rely on the previous user settings, you'll need to update them.

Sources:
- [tools/dockerbuild/docker/Dockerfile-server:32-42]()
- [tools/dockerbuild/docker/Dockerfile-cli:12-17]()
- [tools/dockerbuild/docker/Dockerfile-gctool:10-17]()
- [tools/dockerbuild/docker/Dockerfile-admintool:10-17]()
- [CHANGELOG.md:331-339]()

## Integration with Trino

Nessie tools can be used alongside Trino for data lake management. Specifically, the Nessie CLI can be used to manage branches and tags when working with Trino, as Trino currently lacks SQL support for managing catalog-level branches and tags related to Nessie.

Sample Trino configuration with Nessie:

```properties
connector.name=iceberg
iceberg.catalog.type=nessie
iceberg.nessie-catalog.uri=http://localhost:19120/api/v2
iceberg.nessie-catalog.ref=main
iceberg.nessie-catalog.default-warehouse-dir=s3://warehouse
```

Sources:
- [site/docs/iceberg/trino.md:25-30]()
- [site/docs/iceberg/iceberg.md:15-24]()

## Version Information

The latest stable version of Nessie tools is 0.104.1. For version-specific information and updates, refer to the release notes.

Sources:
- [version.txt:1]()
- [helm/nessie/Chart.yaml:21]()
- [site/mkdocs.yml:36-37]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [tools/dockerbuild/docker/Dockerfile-admintool](tools/dockerbuild/docker/Dockerfile-admintool)
- [tools/dockerbuild/docker/Dockerfile-cli](tools/dockerbuild/docker/Dockerfile-cli)
- [tools/dockerbuild/docker/Dockerfile-gctool](tools/dockerbuild/docker/Dockerfile-gctool)
- [tools/dockerbuild/docker/Dockerfile-server](tools/dockerbuild/docker/Dockerfile-server)
- [version.txt](version.txt)

</details>



The Nessie Command-Line Interface (CLI) is a tool that provides users with a way to interact with Nessie repositories directly from the command line. It supports operations like branch and tag management, content inspection, and repository administration. This page documents the Nessie CLI tool and its commands. For information about the Server Admin Tool, see [Server Admin Tool](#5.3).

## Overview

Nessie CLI is a Java-based command-line tool that replaced the previous Python-based CLI in version 0.83.2. It features an interactive REPL (Read-Eval-Print Loop) environment with SQL-like syntax, auto-completion, syntax highlighting, and built-in help functionality.

```mermaid
graph LR
    subgraph "Nessie CLI Architecture"
        CLI["Nessie CLI"]
        REPL["REPL Environment"]
        CommandProcessor["Command Processor"]
        NessieClient["Nessie Java Client"]
        OutputFormatter["Output Formatter"]
        
        CLI --> REPL
        REPL --> CommandProcessor
        CommandProcessor --> NessieClient
        CommandProcessor --> OutputFormatter
    end
    
    NessieClient --> |"REST API"| NessieServer["Nessie Server"]
```

Sources:
- CHANGELOG.md
- README.md

## Installation Methods

The Nessie CLI can be installed and used in multiple ways.

### Docker (Recommended)

Starting with version 0.91.3, Nessie CLI is available as a Docker image, making it simple to run without local installation:

```bash
docker run -it ghcr.io/projectnessie/nessie-cli
```

### Java JAR

The CLI can also be run as a Java JAR file, requiring Java 11 or newer:

```bash
java -jar nessie-cli.jar
```

### Building from Source

For developers, the CLI can be built from the Nessie source code using Gradle:

```bash
./gradlew :nessie-cli:build
java -jar cli/build/libs/nessie-cli-<version>.jar
```

Sources:
- CHANGELOG.md
- tools/dockerbuild/docker/Dockerfile-cli

## CLI Architecture and Integration

The CLI is a client application that communicates with the Nessie server through the REST API layer. It fits into the overall Nessie architecture as follows:

```mermaid
graph TD
    subgraph "Client Applications"
        CLI["Nessie CLI"]
        SparkClient["Spark"]
        FlinkClient["Flink"]
        TrinoPresto["Trino/Presto"]
        GCTool["GC Tool"]
    end
    
    subgraph "Nessie Server"
        RestAPI["REST API Layer"]
        Auth["Authentication/Authorization"]
        VersionStore["Version Store"]
        Catalog["Catalog Service"]
    end
    
    CLI -->|"REST API"| RestAPI
    SparkClient -->|"REST API"| RestAPI
    FlinkClient -->|"REST API"| RestAPI
    TrinoPresto -->|"REST API"| RestAPI
    GCTool -->|"REST API"| RestAPI
    
    RestAPI --> Auth
    RestAPI --> VersionStore
    RestAPI --> Catalog
```

Sources:
- README.md
- Project Nessie System Architecture diagrams in the prompt

## Command Structure

The Nessie CLI uses an SQL-like syntax for its commands. Here's an overview of the command structure:

```mermaid
graph TD
    subgraph "Command Categories"
        Connect["CONNECT - Server Connection"]
        Repo["Repository Commands<br>(BRANCH, TAG, MERGE, etc.)"]
        Content["Content Commands<br>(CONTENTS, ENTRIES, REVERT, etc.)"]
        General["General Commands<br>(HELP, EXIT, etc.)"]
    end
    
    CLI["Nessie CLI"] --> Connect
    CLI --> Repo
    CLI --> Content
    CLI --> General
    
    Connect --> ConnectParams["Parameters:<br>- URI<br>- Authentication options"]
    Repo --> RefOperations["Operations:<br>- CREATE<br>- DELETE<br>- ASSIGN<br>- MERGE<br>- TRANSPLANT"]
    Content --> ContentOperations["Operations:<br>- LIST<br>- SHOW<br>- REVERT"]
    General --> UtilityOps["Operations:<br>- HELP<br>- EXIT<br>- QUIT<br>- Shell completion"]
```

Sources:
- CHANGELOG.md

## Basic Usage

### Starting the CLI

When starting the CLI without any arguments, it enters an interactive REPL mode:

```bash
# Using Docker
docker run -it ghcr.io/projectnessie/nessie-cli

# Using Java JAR
java -jar nessie-cli.jar
```

The CLI will display a welcome message and a prompt where you can enter commands.

### Connecting to a Nessie Server

The first step is to connect to a Nessie server:

```sql
CONNECT TO 'http://localhost:19120/api/v2';
```

For servers with authentication:

```sql
CONNECT TO 'http://localhost:19120/api/v2' 
  WITH AUTHENTICATION BEARER 'your-token';
```

Sources:
- CHANGELOG.md

### Getting Help

The CLI includes a built-in help system. For general help:

```sql
HELP;
```

For help on a specific command:

```sql
HELP CONNECT;
HELP BRANCH;
HELP CONTENTS;
```

### Working with References (Branches and Tags)

List all branches and tags:

```sql
SHOW REFERENCES;
```

Create a new branch:

```sql
CREATE BRANCH feature-branch FROM main;
```

Create a tag:

```sql
CREATE TAG release-1.0 AT main;
```

Switch to a different branch:

```sql
USE REFERENCE feature-branch;
```

Merge changes from one branch to another:

```sql
MERGE feature-branch INTO main;
```

Delete a branch:

```sql
DROP BRANCH feature-branch;
```

Sources:
- CHANGELOG.md

### Working with Content

List content in the current reference:

```sql
SHOW CONTENTS;
```

Show details of a specific content:

```sql
SHOW CONTENT 'database.table';
```

Revert content to a previous state (added in version 0.93.1):

```sql
REVERT CONTENT 'database.table1', 'database.table2' TO '<commit-hash>';
```

### Shell Integration

The CLI supports shell completion features in the interactive mode, including:

1. Auto-completion of commands, keywords, and reference names
2. Command history navigation
3. Syntax highlighting
4. Paging of long results

Sources:
- CHANGELOG.md

## Command Reference

Below is a comprehensive reference of CLI commands and their parameters.

| Command Category | Command Syntax | Description |
|-----------------|----------------|-------------|
| Connection | `CONNECT TO '<url>' [WITH AUTHENTICATION ...]` | Connect to a Nessie server |
| | `DISCONNECT` | Disconnect from server |
| Reference Management | `SHOW REFERENCES [pattern]` | List branches and tags |
| | `CREATE BRANCH <name> FROM <ref>` | Create a new branch |
| | `CREATE TAG <name> AT <ref>` | Create a new tag |
| | `USE REFERENCE <ref>` | Switch to a reference |
| | `DROP BRANCH <name>` | Delete a branch |
| | `DROP TAG <name>` | Delete a tag |
| | `ASSIGN BRANCH <name> TO <hash>` | Assign branch to a specific commit |
| | `MERGE <source> INTO <target>` | Merge one branch into another |
| | `TRANSPLANT <source> INTO <target>` | Transplant commits from one branch to another |
| Content Management | `SHOW CONTENTS [pattern]` | List contents in current reference |
| | `SHOW CONTENT <name>` | Show details of specific content |
| | `REVERT CONTENT <name>[, <name>...] TO <ref>` | Revert content to a previous state |
| Utility | `HELP [command]` | Display help information |
| | `EXIT` or `QUIT` | Exit the CLI |

Sources:
- CHANGELOG.md

## Usage Examples

### Basic Repository Exploration

```sql
-- Connect to Nessie server
CONNECT TO 'http://localhost:19120/api/v2';

-- List all branches and tags
SHOW REFERENCES;

-- Switch to a specific branch
USE REFERENCE main;

-- List all content in the current branch
SHOW CONTENTS;

-- Show commit history
SHOW HISTORY;
```

### Creating and Merging Feature Branches

```sql
-- Create a feature branch from main
CREATE BRANCH feature-x FROM main;

-- Switch to the feature branch
USE REFERENCE feature-x;

-- After changes have been made to tables via Spark, Flink, etc.
-- Merge the feature branch back to main
USE REFERENCE main;
MERGE feature-x INTO main;

-- Clean up the feature branch if no longer needed
DROP BRANCH feature-x;
```

### Content Rollback

```sql
-- To revert a table to its state at a previous commit
REVERT CONTENT 'db.table1' TO '123abc456def';

-- To revert multiple tables simultaneously
REVERT CONTENT 'db.table1', 'db.table2' TO '123abc456def';
```

Sources:
- CHANGELOG.md

## Authentication Options

The CLI supports multiple authentication methods when connecting to a Nessie server:

```mermaid
graph TD
    subgraph "Authentication Methods"
        direction TB
        NoAuth["No Authentication<br>(Anonymous)"]
        BasicAuth["Basic Authentication"]
        BearerToken["Bearer Token"]
        OAuth["OAuth 2.0"]
    end
    
    Connect["CONNECT Command"] --> NoAuth
    Connect --> BasicAuth
    Connect --> BearerToken
    Connect --> OAuth
    
    BasicAuth --> |"username/password"| Server["Nessie Server"]
    BearerToken --> |"token"| Server
    OAuth --> |"interactive flow"| Server
    NoAuth --> Server
```

Examples:

```sql
-- Basic authentication
CONNECT TO 'http://localhost:19120/api/v2' 
  WITH AUTHENTICATION BASIC 'username' 'password';

-- Bearer token
CONNECT TO 'http://localhost:19120/api/v2' 
  WITH AUTHENTICATION BEARER 'your-token';

-- OAuth 2.0
CONNECT TO 'http://localhost:19120/api/v2' 
  WITH AUTHENTICATION OAUTH2;
```

Sources:
- CHANGELOG.md
- README.md

## Configuration

The CLI can be configured using environment variables or configuration files:

| Configuration Option | Description | Default Value |
|----------------------|-------------|---------------|
| `NESSIE_URI` | Default Nessie server URI | None |
| `NESSIE_REF` | Default reference name | 'main' |
| `NESSIE_AUTH_TYPE` | Authentication type (NONE, BASIC, BEARER, OAUTH2) | 'NONE' |
| `NESSIE_USERNAME` | Username for basic authentication | None |
| `NESSIE_PASSWORD` | Password for basic authentication | None |
| `NESSIE_TOKEN` | Token for bearer authentication | None |
| `NESSIE_OUTPUT_FORMAT` | Output format (TABLE, JSON, CSV) | 'TABLE' |
| `NESSIE_HISTORY_SIZE` | Number of history entries to retain | 1000 |

Sources:
- README.md

## Transitioning from the Old Python CLI

The Java-based Nessie CLI (introduced in version 0.83.2) replaced the previous Python-based CLI. While the commands are similar in concept, the syntax has changed to follow an SQL-like pattern. Here are some examples comparing the old Python CLI commands to the new Java CLI:

| Operation | Old Python CLI | New Java CLI |
|-----------|----------------|--------------|
| Connect | `nessie --endpoint http://localhost:19120/api/v2` | `CONNECT TO 'http://localhost:19120/api/v2';` |
| List branches | `nessie branch -l` | `SHOW REFERENCES;` |
| Create branch | `nessie branch -c feature-branch` | `CREATE BRANCH feature-branch FROM main;` |
| List content | `nessie contents -l` | `SHOW CONTENTS;` |
| View content | `nessie contents -v db.table` | `SHOW CONTENT 'db.table';` |

Sources:
- CHANGELOG.md
- README.md

## Scripting with the CLI

The Nessie CLI can also be used in non-interactive mode for scripting. You can pass SQL commands directly to the CLI:

```bash
# Using Docker
docker run -i ghcr.io/projectnessie/nessie-cli <<EOF
CONNECT TO 'http://localhost:19120/api/v2';
SHOW REFERENCES;
EOF

# Using Java JAR
java -jar nessie-cli.jar <<EOF
CONNECT TO 'http://localhost:19120/api/v2';
SHOW REFERENCES;
EOF
```

You can also save commands to a file and execute them:

```bash
# Create script file
cat > script.sql <<EOF
CONNECT TO 'http://localhost:19120/api/v2';
SHOW REFERENCES;
EOF

# Execute with Docker
docker run -i ghcr.io/projectnessie/nessie-cli < script.sql

# Execute with Java JAR
java -jar nessie-cli.jar < script.sql
```

Sources:
- tools/dockerbuild/docker/Dockerfile-cli

## Troubleshooting

### Common Issues

| Issue | Possible Solutions |
|-------|-------------------|
| Connection failed | Check server URL, network connectivity, and server status |
| Authentication error | Verify credentials and authentication configuration |
| Command not recognized | Check command syntax with `HELP <command>` |
| Operation not permitted | Ensure you have appropriate permissions for the operation |
| Performance issues | Consider using more specific filters to reduce result size |

### Verbose Logging

To enable verbose logging for troubleshooting:

```bash
# Using Docker
docker run -it -e JAVA_TOOL_OPTIONS="-Dnessie.log.level=DEBUG" ghcr.io/projectnessie/nessie-cli

# Using Java JAR
java -Dnessie.log.level=DEBUG -jar nessie-cli.jar
```

Sources:
- tools/dockerbuild/docker/Dockerfile-cli

## Conclusion

The Nessie CLI provides a powerful interface for interacting with Nessie repositories from the command line. Its SQL-like syntax, interactive mode with auto-completion, and comprehensive command set make it an essential tool for Nessie users who need to manage branches, tags, and content or view repository state.

For more advanced repository administration operations, such as exporting and importing repositories or performing garbage collection, see the [Server Admin Tool](#5.3) and [Garbage Collection Tool](#5.2) documentation.

Sources:
- CHANGELOG.md
- README.md
- tools/dockerbuild/docker/Dockerfile-cli

---

# Page: Garbage Collection Tool

# Garbage Collection Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [build-logic/src/main/kotlin/PublishingHelperPlugin.kt](build-logic/src/main/kotlin/PublishingHelperPlugin.kt)
- [build-logic/src/main/kotlin/nessie-common-src.gradle.kts](build-logic/src/main/kotlin/nessie-common-src.gradle.kts)
- [build.gradle.kts](build.gradle.kts)
- [gc/gc-base/build.gradle.kts](gc/gc-base/build.gradle.kts)
- [gc/gc-iceberg-files/build.gradle.kts](gc/gc-iceberg-files/build.gradle.kts)
- [gc/gc-iceberg-inttest/build.gradle.kts](gc/gc-iceberg-inttest/build.gradle.kts)
- [gc/gc-iceberg-mock/build.gradle.kts](gc/gc-iceberg-mock/build.gradle.kts)
- [gc/gc-iceberg/build.gradle.kts](gc/gc-iceberg/build.gradle.kts)
- [gc/gc-tool-inttest/build.gradle.kts](gc/gc-tool-inttest/build.gradle.kts)
- [gc/gc-tool/build.gradle.kts](gc/gc-tool/build.gradle.kts)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [nessie-iceberg/build.gradle.kts](nessie-iceberg/build.gradle.kts)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [tools/dockerbuild/docker/Dockerfile-admintool](tools/dockerbuild/docker/Dockerfile-admintool)
- [tools/dockerbuild/docker/Dockerfile-cli](tools/dockerbuild/docker/Dockerfile-cli)
- [tools/dockerbuild/docker/Dockerfile-gctool](tools/dockerbuild/docker/Dockerfile-gctool)
- [tools/dockerbuild/docker/Dockerfile-server](tools/dockerbuild/docker/Dockerfile-server)
- [tools/storage/uri/build.gradle.kts](tools/storage/uri/build.gradle.kts)
- [version.txt](version.txt)

</details>



The Nessie Garbage Collection (GC) Tool provides efficient management of data files in object storage for Nessie repositories. When tables and views are modified or deleted in Nessie, their underlying data files may become orphaned in storage. The GC Tool identifies and removes these orphaned files, freeing up storage space and reducing costs. This document covers the purpose, architecture, configuration, and usage of the Nessie GC Tool.

For information about managing Nessie repositories in the backend database, see the Server Admin Tool documentation.

## Overview

The Nessie GC Tool implements a mark-and-sweep algorithm to identify live and orphaned files in object storage:

1. **Mark**: Identifies all files referenced by live commits in the Nessie repository
2. **Sweep**: Removes any files in the configured storage locations that aren't marked as live

```mermaid
flowchart TD
    Start["Start GC Process"] --> ConfigureGC["Configure GC Tool"]
    ConfigureGC --> IdentifyLive["Identify Live Files\n(Mark Phase)"]
    IdentifyLive --> FindOrphaned["Find Orphaned Files\n(Compare with All Files)"]
    FindOrphaned --> RemoveOrphaned["Remove Orphaned Files\n(Sweep Phase)"]
    RemoveOrphaned --> End["End GC Process"]
    
    subgraph "Mark Phase"
        IdentifyLive --> QueryNessie["Query Nessie API\nfor Live Commits"]
        QueryNessie --> ProcessContent["Process Content Metadata"]
        ProcessContent --> ExtractPaths["Extract File Paths"]
    end
    
    subgraph "Sweep Phase"
        FindOrphaned --> ListStorage["List Files in Storage"]
        ListStorage --> CompareFiles["Compare with Live Files"]
        CompareFiles --> DeleteUnreferenced["Delete Unreferenced Files"]
    end
```

Sources:
- [gc/gc-base/build.gradle.kts]()
- [CHANGELOG.md:234-236]()
- [CHANGELOG.md:412-415]()

## Architecture

The GC Tool is a standalone application that interacts with both the Nessie API and object storage systems. It's designed to be run periodically to clean up orphaned files.

```mermaid
graph TD
    GCTool["Nessie GC Tool"] --> NessieAPI["Nessie API"]
    GCTool --> ObjStorage[("Object Storage\n(S3/GCS/ADLS)")]
    
    subgraph "GC Tool Components"
        GCBase["gc-base\n(Mark & Sweep Core)"]
        GCIceberg["gc-iceberg\n(Iceberg Content Handler)"]
        GCIcebergFiles["gc-iceberg-files\n(Storage FileIO)"]
        GCTool --> GCBase
        GCTool --> GCIceberg
        GCTool --> GCIcebergFiles
    end
    
    NessieAPI --> Repo[("Nessie Repository")]
    
    LiveCommits["Live Commits"] --> ContentMetadata["Content Metadata"]
    ContentMetadata --> FilePaths["Referenced File Paths"]
    
    GCTool --> LiveCommits
    GCTool --> FilePaths
```

Sources:
- [gc/gc-tool/build.gradle.kts:30-47]()
- [tools/dockerbuild/docker/Dockerfile-gctool]()
- [gc/gc-iceberg/build.gradle.kts]()
- [gc/gc-iceberg-files/build.gradle.kts]()

## Deployment Options

The Nessie GC Tool can be deployed in multiple ways:

### Docker (Recommended)

The GC Tool is available as a Docker image that can be pulled and run:

```bash
docker pull ghcr.io/projectnessie/nessie-gc
docker run ghcr.io/projectnessie/nessie-gc [options]
```

### Java JAR

The tool is also available as a standalone JAR file:

```bash
java -jar nessie-gc.jar [options]
```

Sources:
- [tools/dockerbuild/docker/Dockerfile-gctool]()
- [gc/gc-tool/build.gradle.kts:157-172]()
- [CHANGELOG.md:762-764]()

## Configuration

The GC Tool requires configuration for both Nessie connectivity and object storage access.

### Basic Configuration

| Parameter | Description | Required |
|-----------|-------------|----------|
| `--endpoint` | Nessie API endpoint URL | Yes |
| `--ref` | Branch or tag to analyze (default: main) | No |
| `--warehouse` | Object storage URI (e.g., s3://bucket/path) | Yes |
| `--execute` | Actually perform deletion (dry-run mode without this flag) | No |

### Storage-Specific Configuration

#### Amazon S3

```bash
--aws-region us-east-1 
--aws-access-key-id <access-key> 
--aws-secret-access-key <secret-key>
```

#### Google Cloud Storage

```bash
--gcp-project-id <project-id>
--gcp-service-account-key <key-file-path>
```

#### Azure Data Lake Storage

```bash
--adls-account-name <account-name>
--adls-account-key <account-key>
--adls-endpoint <endpoint>
```

Sources:
- [gc/gc-tool/build.gradle.kts:51-81]()
- [gc/gc-iceberg-files/build.gradle.kts:27-49]()
- [CHANGELOG.md:488-495]()

## GC Strategy and Policies

The GC Tool supports different strategies to determine which commits are considered "live" and which files can be safely removed:

### Cutoff Policies

| Policy | Description |
|--------|-------------|
| `--cutoff-policy=TIME` | Keep files referenced by commits younger than a specified time |
| `--cutoff-policy=NUM_COMMITS` | Keep files referenced by the last N commits |
| `--cutoff-policy=NAMED_REFS` | Keep files referenced by named references (branches/tags) |

### Example: Time-Based Cutoff

```bash
nessie-gc --endpoint http://nessie-server:19120/api/v2 \
  --warehouse s3://data-lake/ \
  --cutoff-policy=TIME \
  --cutoff-time=30d \
  --execute
```

This configuration would remove files not referenced by any commit made within the last 30 days.

Sources:
- [CHANGELOG.md:531-534]()
- [gc/gc-base/build.gradle.kts:21-23]()

## How GC Tool Identifies Files

The GC Tool processes different content types to identify all files that need to be preserved:

```mermaid
graph LR
    subgraph "Content Types"
        IcebergTable["Iceberg Tables"]
        IcebergView["Iceberg Views"]
    end
    
    subgraph "Referenced Files"
        Manifests["Manifest Files"]
        DataFiles["Data Files"]
        Statistics["Statistics Files"]
        Metadata["Metadata Files"]
    end
    
    IcebergTable --> |"references"| Manifests
    Manifests --> |"reference"| DataFiles
    IcebergTable --> |"references"| Metadata
    IcebergTable --> |"references"| Statistics
    IcebergView --> |"references"| Metadata
```

For Iceberg tables, the GC Tool identifies these file types:
- Metadata files (like metadata.json)
- Manifest lists
- Manifest files
- Data files referenced in manifests
- Statistics files
- Partition statistics files

Sources:
- [CHANGELOG.md:412-415]()
- [gc/gc-iceberg/build.gradle.kts:22-23]()
- [CHANGELOG.md:500-501]()

## Best Practices

### Scheduling

The GC Tool should be run periodically based on your data update frequency and retention requirements. Common approaches include:

- Run daily during off-peak hours
- Run weekly for repositories with less frequent changes
- Run after major data operations that create or delete many tables

### Dry Run Mode

Always run the GC Tool in dry-run mode first (without the `--execute` flag) to review what files would be deleted before performing actual deletion.

### Monitoring

Monitor GC Tool execution using the logs it produces. Failed runs are recorded in the repository and can be reviewed.

Sources:
- [CHANGELOG.md:535-536]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Authentication failures | Verify credentials for both Nessie API and object storage |
| Timeout errors | Increase timeout settings for large repositories |
| "Failed sweep runs" | Check repository for recorded failures and address root causes |

### Handling Large Repositories

For repositories with a large number of tables or files:

- Use more specific warehouse paths to limit the scope
- Increase memory allocation when running the JAR
- Use time-based cutoff to limit the historical data analysis

Sources:
- [CHANGELOG.md:535-536]()
- [gc/gc-tool-inttest/build.gradle.kts:123-127]()

## Integration with Workflows

The GC Tool can be integrated into data engineering workflows:

```mermaid
graph TD
    DataIngestion["Data Ingestion"] --> TableUpdate["Table Update in Nessie"]
    TableUpdate --> |"creates new files"| NewFiles["New Files Created"]
    TableUpdate --> |"makes old files orphaned"| OrphanedFiles["Old Files Orphaned"]
    OrphanedFiles --> |"scheduled cleanup"| GCTool["GC Tool"]
    GCTool --> |"removes"| Cleanup["Storage Cleanup"]
    Cleanup --> |"reduces"| Cost["Storage Costs"]
```

Sources:
- [gc/gc-tool/build.gradle.kts]()
- [tools/dockerbuild/docker/Dockerfile-gctool]()

## Example Usage Scenarios

### Basic Cleanup

```bash
java -jar nessie-gc.jar \
  --endpoint http://nessie-server:19120/api/v2 \
  --warehouse s3://my-bucket/warehouse \
  --aws-region us-east-1 \
  --execute
```

### Cleanup with Authentication

```bash
java -jar nessie-gc.jar \
  --endpoint http://nessie-server:19120/api/v2 \
  --auth-token <oauth-token> \
  --warehouse s3://my-bucket/warehouse \
  --aws-region us-east-1 \
  --aws-access-key-id <access-key> \
  --aws-secret-access-key <secret-key> \
  --execute
```

### Multiple Storage Locations

```bash
java -jar nessie-gc.jar \
  --endpoint http://nessie-server:19120/api/v2 \
  --warehouse s3://bucket1/path1 \
  --warehouse s3://bucket2/path2 \
  --aws-region us-east-1 \
  --execute
```

Sources:
- [gc/gc-tool/build.gradle.kts:65-81]()
- [tools/dockerbuild/docker/Dockerfile-gctool:21-23]()

## Conclusion

The Nessie GC Tool is an essential component for maintaining a healthy Nessie-based data lake. By regularly removing orphaned files, it helps optimize storage usage and reduce costs. The tool supports various object storage systems and offers flexible configuration options to suit different operational requirements.

For related tools, you may also be interested in:
- Command-Line Interface ([CLI](#5.1))
- Server Admin Tool ([Server Admin Tool](#5.3))

---

# Page: Server Admin Tool

# Server Admin Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [bom/build.gradle.kts](bom/build.gradle.kts)
- [gradle/projects.main.properties](gradle/projects.main.properties)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [nessie-iceberg/settings.gradle.kts](nessie-iceberg/settings.gradle.kts)
- [servers/quarkus-common/build.gradle.kts](servers/quarkus-common/build.gradle.kts)
- [servers/quarkus-secrets/build.gradle.kts](servers/quarkus-secrets/build.gradle.kts)
- [servers/quarkus-server/build.gradle.kts](servers/quarkus-server/build.gradle.kts)
- [servers/quarkus-tests/build.gradle.kts](servers/quarkus-tests/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [tools/dockerbuild/docker/Dockerfile-admintool](tools/dockerbuild/docker/Dockerfile-admintool)
- [tools/dockerbuild/docker/Dockerfile-cli](tools/dockerbuild/docker/Dockerfile-cli)
- [tools/dockerbuild/docker/Dockerfile-gctool](tools/dockerbuild/docker/Dockerfile-gctool)
- [tools/dockerbuild/docker/Dockerfile-server](tools/dockerbuild/docker/Dockerfile-server)
- [tools/server-admin/build.gradle.kts](tools/server-admin/build.gradle.kts)
- [tools/server-admin/src/main/resources/application.properties](tools/server-admin/src/main/resources/application.properties)
- [version.txt](version.txt)

</details>



The Nessie Server Admin Tool is a command-line utility designed for administrative management of Nessie repositories. It provides functionality for tasks such as repository export/import, cleanup operations, history manipulation, and migration between storage backends. Unlike the [Command-Line Interface](#5.1) which interacts with Nessie through its REST API, the Server Admin Tool connects directly to the storage backends, making it suitable for low-level maintenance and administrative tasks.

## Architecture

The Server Admin Tool is built as a standalone Quarkus application that directly interfaces with Nessie's versioned storage layer. It bypasses the REST API used by regular clients and instead connects directly to the underlying storage backends.

```mermaid
graph TD
    subgraph "Server Admin Tool"
        EntryPoint["EntryPoint"] --> Commands
        Commands --> |"Uses"| VersionStore["Version Store API"]
    end
    
    subgraph "Storage Backends"
        VersionStore --> JDBC[("JDBC/PostgreSQL/MySQL/MariaDB")]
        VersionStore --> MongoDB[("MongoDB/MongoDB2")]
        VersionStore --> Cassandra[("Cassandra/Cassandra2")]
        VersionStore --> DynamoDB[("DynamoDB/DynamoDB2")]
        VersionStore --> BigTable[("BigTable")]
        VersionStore --> RocksDB[("RocksDB")]
        VersionStore --> InMemory[("In-Memory")]
    end
    
    subgraph "Catalog Transfer"
        Commands --> CatalogService["Catalog Service Transfer"]
    end
```

Sources: [tools/server-admin/build.gradle.kts:36-67](), [servers/quarkus-common/build.gradle.kts:38-51]()

The Server Admin Tool shares much of the same versioned storage layer code as the main Nessie server, allowing it to interact with all supported storage backends.

## Installation and Setup

### Using the Docker Image

The simplest way to use the Server Admin Tool is through its Docker image:

```bash
docker run -it ghcr.io/projectnessie/nessie-server-admin-tool [COMMAND]
```

Sources: [tools/dockerbuild/docker/Dockerfile-admintool:1-28]()

### Configuration

The Server Admin Tool uses the same configuration settings as the Nessie server for connecting to the storage backends. These can be provided through:

1. Application properties file
2. Environment variables
3. Command-line arguments

The key configuration property is `nessie.version.store.type`, which specifies the storage backend to use (IN_MEMORY, ROCKSDB, DYNAMODB, MONGODB, CASSANDRA, JDBC, or BIGTABLE).

```mermaid
flowchart LR
    A["Server Admin Tool"] --> B{{"Configuration"}}
    B --> C["Environment Variables"]
    B --> D["Properties File"]
    B --> E["Command-line Args"]
    B --> F["Datasource Config"]
    F --> G["PostgreSQL"]
    F --> H["MariaDB/MySQL"]
    F --> I["Other JDBC"]
```

Sources: [tools/server-admin/src/main/resources/application.properties:17-195]()

## Commands and Functionality

The Server Admin Tool provides several commands for repository management and maintenance:

### Export and Import

Used to migrate data between different Nessie repositories or storage backends.

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Server Admin Tool"
    participant Source as "Source Repository"
    participant Target as "Target Repository"
    participant FileSystem
    
    User->>Tool: Run Export Command
    Tool->>Source: Connect
    Tool->>Source: Read Repository Data
    Tool->>FileSystem: Write to ZIP or Directory
    
    User->>Tool: Run Import Command
    Tool->>FileSystem: Read from ZIP or Directory
    Tool->>Target: Connect
    Tool->>Target: Write Repository Data
```

Sources: [CHANGELOG.md:201-202]()

### Repository Cleanup

The `cleanup-repository` command deletes unreferenced objects from a Nessie repository, freeing up space in the backend database.

Sources: [CHANGELOG.md:301-305]()

### History Manipulation

The `cut-history` command allows advanced users to detach certain commits from their predecessors, modifying the commit graph.

Sources: [CHANGELOG.md:263-269]()

## Command Reference

The following table summarizes the main commands available in the Server Admin Tool:

| Command | Description | Added In |
|---------|-------------|----------|
| `export` | Exports a repository to a file or directory | Prior to 0.92.1 |
| `import` | Imports a repository from a file or directory | Prior to 0.92.1 |
| `cleanup-repository` | Deletes unreferenced objects from a repository | 0.101.0 |
| `cut-history` | Detaches commits from their predecessors | 0.101.3 |

Sources: [CHANGELOG.md:263-269](), [CHANGELOG.md:301-305](), [CHANGELOG.md:396-399]()

## Use Cases

### Migrating Between Storage Backends

One of the primary use cases for the Server Admin Tool is migrating a Nessie repository from one storage backend to another, such as from JDBC to MongoDB2 or from the older storage types to newer ones.

```mermaid
flowchart TB
    A["Export Repository from Source Backend"] --> B["ZIP File or Directory"]
    B --> C["Import Repository to Target Backend"]
    
    subgraph "Source Storage"
        JDBC["JDBC"]
    end
    
    subgraph "Target Storage"
        JDBC2["JDBC2"]
    end
    
    A --> |"Reads From"| JDBC
    C --> |"Writes To"| JDBC2
```

Sources: [CHANGELOG.md:394-399]()

### Database Cleanup and Maintenance

For large repositories, you may need to clean up unreferenced data to improve performance and reduce storage costs. The `cleanup-repository` command helps with this task.

### Repository Recovery

In case of issues with the commit history, the `cut-history` command can be used to repair the repository by detaching problematic commits.

## Best Practices

1. **Always back up your data**: Before performing any administrative operations, especially those that modify the commit history, ensure you have a backup of your repository.

2. **Test on non-production environments**: Test any migration or maintenance operations on a test environment before applying them to production.

3. **Perform operations during low-usage periods**: Some operations may temporarily impact performance, so schedule them during times of low activity.

4. **Monitor resource usage**: The Server Admin Tool may require significant resources when operating on large repositories.

## Migration Examples

### Migrating from JDBC to JDBC2

```bash
# Step 1: Export from JDBC
java -jar nessie-server-admin-tool.jar export \
  --uri jdbc:postgresql://localhost:5432/nessie \
  --output-path /tmp/nessie-export \
  --output-format DIRECTORY

# Step 2: Import to JDBC2
java -jar nessie-server-admin-tool.jar import \
  --uri jdbc:postgresql://localhost:5432/nessie_new \
  --version-store-type JDBC2 \
  --input-path /tmp/nessie-export
```

## Docker Container Setup

The Server Admin Tool is packaged as a Docker container that runs as the `nessie` user (UID 10000, GID 10001) and uses OpenJDK 21 as its runtime environment.

```mermaid
graph TD
    subgraph "Container"
        A["Nessie Server Admin Tool<br>Java Application"]
        B["OpenJDK 21 Runtime"]
        C["User: nessie (UID 10000)"]
    end
    
    A --> B
    C --> A
```

Sources: [tools/dockerbuild/docker/Dockerfile-admintool:1-28]()

## Related Tools

The Server Admin Tool is part of Nessie's suite of management tools:

1. **[Command-Line Interface](#5.1)**: For day-to-day operations via the REST API
2. **[Garbage Collection Tool](#5.2)**: For managing data files in object storage
3. **Server Admin Tool**: For low-level repository management and maintenance

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-incr-build-cache-prepare/action.yml](.github/actions/ci-incr-build-cache-prepare/action.yml)
- [.github/actions/ci-incr-build-cache-save/action.yml](.github/actions/ci-incr-build-cache-save/action.yml)
- [.github/actions/dev-tool-java/action.yml](.github/actions/dev-tool-java/action.yml)
- [.github/actions/free-disk-space/action.yml](.github/actions/free-disk-space/action.yml)
- [.github/actions/patch-git/action.yml](.github/actions/patch-git/action.yml)
- [.github/docker-sync/regsync.sha512](.github/docker-sync/regsync.sha512)
- [.github/docker-sync/regsync.yml](.github/docker-sync/regsync.yml)
- [.github/renovate.json5](.github/renovate.json5)
- [.github/workflows/bump-version.yml](.github/workflows/bump-version.yml)
- [.github/workflows/ci-mac.yml](.github/workflows/ci-mac.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-sync.yml](.github/workflows/container-sync.yml)
- [.github/workflows/release-create.yml](.github/workflows/release-create.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/snapshot-publish.yml](.github/workflows/snapshot-publish.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [bom/build.gradle.kts](bom/build.gradle.kts)
- [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts](build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts)
- [build-logic/src/main/kotlin/nessie-testing.gradle.kts](build-logic/src/main/kotlin/nessie-testing.gradle.kts)
- [build-tools-integration-tests/build.gradle](build-tools-integration-tests/build.gradle)
- [build-tools-integration-tests/pom.xml](build-tools-integration-tests/pom.xml)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java)
- [gradle/baselibs.versions.toml](gradle/baselibs.versions.toml)
- [gradle/gradlew-include.sh](gradle/gradlew-include.sh)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/projects.main.properties](gradle/projects.main.properties)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [nessie-iceberg/settings.gradle.kts](nessie-iceberg/settings.gradle.kts)
- [servers/quarkus-common/build.gradle.kts](servers/quarkus-common/build.gradle.kts)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java)
- [servers/quarkus-secrets/build.gradle.kts](servers/quarkus-secrets/build.gradle.kts)
- [servers/quarkus-server/build.gradle.kts](servers/quarkus-server/build.gradle.kts)
- [servers/quarkus-tests/build.gradle.kts](servers/quarkus-tests/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)
- [site/README.md](site/README.md)
- [site/docs/img/branches.png](site/docs/img/branches.png)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java)
- [testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java](testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java)
- [tools/dockerbuild/README.md](tools/dockerbuild/README.md)
- [tools/dockerbuild/build-push-images.sh](tools/dockerbuild/build-push-images.sh)
- [tools/server-admin/build.gradle.kts](tools/server-admin/build.gradle.kts)
- [tools/server-admin/src/main/resources/application.properties](tools/server-admin/src/main/resources/application.properties)

</details>



The Developer Guide provides comprehensive information for developers interested in contributing to Project Nessie. This guide covers the project structure, development environment setup, building and testing procedures, and the release process. For user-facing documentation and deployment information, see the [Deployment Guide](#3).

## Project Structure

Nessie uses a modular architecture with clear separation of concerns. The codebase is organized into several key directories, each containing related components.

```mermaid
graph TD
    Root["Project Root"]
    Root --> API["api/"]
    Root --> Servers["servers/"]
    Root --> Versioned["versioned/"]
    Root --> Testing["testing/"]
    Root --> Tools["tools/"]
    Root --> GC["gc/"]
    Root --> CLI["cli/"]
    Root --> Events["events/"]
    Root --> Catalog["catalog/"]
    Root --> Integrations["integrations/"]
    
    API --> Model["model/: Data models"]
    API --> Client["client/: Java client"]
    
    Servers --> QuarkusServer["quarkus-server/: Main server implementation"]
    Servers --> Rest["rest-services/: REST API implementation"]
    Servers --> Services["services/: Core business logic"]
    
    Versioned --> SPI["spi/: Storage provider interface"]
    Versioned --> Storage["storage/: Storage backend implementations"]
    Versioned --> Tests["tests/: Versioning tests"]
    
    Storage --> JDBC["jdbc/, jdbc2/: JDBC storage"]
    Storage --> MongoDB["mongodb/, mongodb2/: MongoDB storage"]
    Storage --> DynamoDB["dynamodb/, dynamodb2/: DynamoDB storage"]
    Storage --> RocksDB["rocksdb/: RocksDB storage"]
    Storage --> InMemory["inmemory/: In-memory storage"]
    Storage --> Cassandra["cassandra/, cassandra2/: Cassandra storage"]
    Storage --> BigTable["bigtable/: BigTable storage"]
    
    Tools --> ServerAdmin["server-admin/: Admin tool"]
    Tools --> DocGenerator["doc-generator/: API doc generator"]
    Tools --> Immutables["immutables/: Immutable objects"]
    
    CLI --> CLIMain["cli/: Command-line interface"]
    CLI --> Grammar["grammar/: Command grammar"]
    
    GC --> GCBase["gc-base/: Garbage collection framework"]
    GC --> GCTool["gc-tool/: GC CLI tool"]
    GC --> Iceberg["gc-iceberg/: Iceberg GC integration"]
```

Sources: [gradle/projects.main.properties:1-123](), [settings.gradle.kts:1-234]()

## Development Environment Setup

### Prerequisites

Before you start developing for Nessie, ensure you have the following prerequisites installed:

1. **Java Development Kit (JDK):**
   - Java 21 is required for building
   - Java 11 is also needed for some Spark-related tests

2. **Git:**
   - Latest version recommended

3. **Gradle:**
   - The project uses Gradle Wrapper, so no separate installation is required

### IDE Setup

#### IntelliJ IDEA

For IntelliJ IDEA, simply import the project as a Gradle project. The Gradle wrapper will handle the rest.

#### Eclipse

For Eclipse, import as a Gradle project.

```mermaid
flowchart LR
    Clone["Clone Repository"] --> SetupJDK["Setup JDK 21"]
    SetupJDK --> GradleImport["Import as Gradle Project"]
    GradleImport --> BuildProject["Build Project"]
    BuildProject --> DevCycle["Start Development Cycle"]
```

Sources: [CONTRIBUTING.md:32-41](), [settings.gradle.kts:21-24]()

## Building and Testing

### Common Gradle Tasks

Nessie uses Gradle as its build system. Here are the common Gradle tasks you'll use during development:

| Task | Description | Command |
|------|-------------|---------|
| Build | Compile the entire project | `./gradlew build` |
| Quick Compile | Compile without checks | `./gradlew jar testClasses` |
| Code Checks | Run style and license checks | `./gradlew codeChecks` |
| Fix Code Style | Automatically fix code style issues | `./gradlew spotlessApply` (or `sAp`) |
| Run Tests | Execute unit tests | `./gradlew test` |
| Run Integration Tests | Execute integration tests | `./gradlew intTest` |
| Local Maven Publish | Publish to local Maven repo | `./gradlew publishToLocalMaven` |

You can abbreviate Gradle task names. For example, `./gradlew spotlessApply` can be shortened to `./gradlew sAp`.

Sources: [CONTRIBUTING.md:41-59](), [.github/workflows/ci.yml:62-96]()

### Project Structure

The Nessie build system uses a multi-module Gradle setup. The main project consists of several subprojects defined in `gradle/projects.main.properties`.

For Spark/Iceberg integration, there's a separate set of projects in `integrations/` that handle different Spark and Scala versions.

Sources: [gradle/projects.main.properties:1-123](), [settings.gradle.kts:147-224]()

### Running Tests

Nessie has several types of tests:

1. **Unit Tests** - Fast tests that don't require external resources
2. **Integration Tests** - Tests that require external resources (databases, etc.)
3. **NesQuEIT Tests** - Nessie-Quarkus-ExtensionsIntegration tests for Spark/Iceberg

```mermaid
flowchart LR
    Developer["Developer"] -- "Code Changes" --> LocalBuild["Local Build"]
    LocalBuild -- "Unit Tests" --> UnitValidation["Unit Test Validation"]
    UnitValidation -- "Success" --> IntTests["Integration Tests"]
    IntTests -- "Success" --> CreatePR["Create Pull Request"]
    CreatePR --> CIBuild["CI Build"]
    CIBuild -- "All Tests" --> Merge["Merge to main"]
```

#### Test Parallelism

Tests are run in parallel to speed up execution. You can control the level of parallelism:

- For integration tests: `-DnessieIntTestParallelism=<number>`
- For unit tests: `-DnessieTestParallelism=<number>`

Sources: [build-logic/src/main/kotlin/nessie-testing.gradle.kts:29-51](), [.github/workflows/ci.yml:113-487]()

### Special Test Considerations

#### Platform Limitations

- Some integration tests may not run on Windows or macOS due to testcontainers limitations
- Linux is the primary development platform
- Docker is required for running integration tests

#### Testcontainers on macOS

```bash
# Install podman using Homebrew
brew install podman
# Initialize and start the podman machine
podman machine init
podman machine start
# Symlink and export environment variables
ln -s /usr/local/bin/podman /usr/local/bin/docker
export DOCKER_HOST="unix://${HOME}/.local/share/containers/podman/machine/podman-machine-default/podman.sock"
```

Sources: [CONTRIBUTING.md:143-176](), [servers/quarkus-server/build.gradle.kts:305-313]()

## Workflow and Contribution Process

### Development Workflow

```mermaid
flowchart LR
    subgraph "Development Process"
        Clone["Clone Repository"]
        Setup["Setup Environment"]
        Branch["Create Branch"]
        Code["Make Changes"]
        Test["Run Tests"]
        Style["Fix Style Issues"]
        PR["Create Pull Request"]
        Review["Address Reviews"]
        Merge["PR Merged"]
    end
    
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    Code --> Test
    Test --> Style
    Style --> PR
    PR --> Review
    Review --> Merge
```

### Code Style and Formatting

Nessie enforces coding standards for all languages:

- **Java**: Google Style
- **Kotlin**: ktfmt with Google Style
- **Scala**: scalafmt
- **Python**: pep8/black

Style checking is automated through Spotless and other tools. Run `./gradlew spotlessApply` to automatically fix style issues.

Sources: [CONTRIBUTING.md:213-220](), [.github/workflows/ci.yml:91-94]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and style checks
5. Create a pull request
6. Address review comments
7. PR will be merged once approved

For larger changes, create an issue first and discuss the approach with the community.

Sources: [CONTRIBUTING.md:126-133](), [.github/workflows/ci.yml:1-55]()

## Release Process

Nessie uses an automated release process managed through GitHub Actions. The release process involves two main workflows:

1. **Release Creation** - Creates a Git tag for a release
2. **Release Publishing** - Publishes artifacts to Maven Central, Docker images, etc.

### Release Creation Workflow

```mermaid
flowchart TD
    TriggerRelease["Trigger Release Workflow"] --> BumpVersion["Bump to Release Version"]
    BumpVersion --> UpdateDocs["Update Documentation"]
    UpdateDocs --> CreateCommit["Create Release Commit"]
    CreateCommit --> TagRelease["Create Release Tag"]
    TagRelease --> BumpNext["Bump to Next SNAPSHOT Version"]
    BumpNext --> PushChanges["Push Changes"]
    PushChanges --> PublishWorkflow["Trigger Publish Workflow"]
```

The release creation workflow:
1. Bumps the version to a release version
2. Updates documentation files
3. Creates a Git tag
4. Bumps to the next SNAPSHOT version
5. Pushes changes to trigger the publish workflow

Sources: [.github/workflows/release-create.yml:46-244]()

### Release Publishing Workflow

```mermaid
flowchart TD
    TriggeredByTag["Triggered by Tag Push"] --> PrepareRelease["Prepare Artifacts"]
    
    PrepareRelease --> MavenPublish["Publish to Maven Central"]
    PrepareRelease --> OpenAPIPublish["Publish OpenAPI Spec"]
    PrepareRelease --> DockerPublish["Publish Docker Images"]
    PrepareRelease --> HelmPublish["Publish Helm Chart"]
    
    MavenPublish --> CreateGHRelease["Create GitHub Release"]
    OpenAPIPublish --> CreateGHRelease
    DockerPublish --> CreateGHRelease
    HelmPublish --> CreateGHRelease
```

The release publishing workflow:
1. Publishes artifacts to Maven Central
2. Publishes OpenAPI specification
3. Builds and publishes Docker images
4. Publishes Helm chart
5. Creates a GitHub release with release notes

Sources: [.github/workflows/release-publish.yml:38-425]()

### Versioning Strategy

Nessie follows semantic versioning (MAJOR.MINOR.PATCH). The version is stored in `version.txt` at the root of the project.

Sources: [.github/workflows/release-create.yml:73-94](), [.github/workflows/bump-version.yml:77-83]()

## Docker Image Building

Nessie provides Docker images for several components:

1. Nessie Server
2. Nessie GC Tool
3. Nessie Server Admin Tool
4. Nessie CLI

### Building Docker Images Locally

You can build Docker images locally using the provided scripts:

```bash
./tools/dockerbuild/build-push-images.sh \
  --local \
  --gradle-project :nessie-quarkus \
  --project-dir servers/quarkus-server \
  nessie-local
```

For publishing images to registries:

```bash
./tools/dockerbuild/build-push-images.sh \
  --gradle-project :nessie-quarkus \
  --project-dir servers/quarkus-server \
  ghcr.io/projectnessie/nessie
```

The script builds multi-platform images (amd64 and arm64) by default when not in local mode.

Sources: [tools/dockerbuild/build-push-images.sh:25-175](), [.github/workflows/release-publish.yml:157-229]()

## Advanced Topics

### Custom Test Environments

Nessie uses a custom JUnit test engine for running tests in multiple environments:

```mermaid
flowchart TD
    MultiEnvEngine["MultiEnvTestEngine"] --> TestDiscovery["Test Discovery"]
    TestDiscovery --> EnvSetup["Environment Setup"]
    EnvSetup --> Execution["Test Execution"]
    Execution --> EnvCleanup["Environment Cleanup"]
```

The `MultiEnvTestEngine` allows running the same tests across multiple storage backends and configurations.

Sources: [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java]()

### Build System Structure

The Nessie build system uses Gradle with a custom build-logic module that defines common configurations:

```mermaid
flowchart TD
    Settings["settings.gradle.kts"] --> BuildLogic["build-logic/"]
    BuildLogic --> Conventions["Conventions Plugins"]
    Conventions --> Projects["Project Modules"]
    
    subgraph "Conventions"
        Base["nessie-common-base"]
        Java["nessie-conventions-java"]
        Testing["nessie-testing"]
        Quarkus["nessie-conventions-quarkus"]
    end
    
    subgraph "Key Modules"
        API["API Modules"]
        Server["Server Modules"]
        Storage["Storage Modules"]
        Tools["Tool Modules"]
    end
```

Sources: [settings.gradle.kts:20-21](), [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts:27-41]()

### Multi-Environment Testing

Nessie supports running tests across multiple storage backends:

- In-memory
- RocksDB
- JDBC (PostgreSQL, H2)
- MongoDB
- DynamoDB
- Cassandra
- BigTable

This is managed through a test extension system that configures different environments for each test run.

Sources: [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](), [servers/quarkus-tests/build.gradle.kts:25-36]()

## Troubleshooting

### Common Build Issues

| Issue | Solution |
|-------|----------|
| Build failing with "Java 21 required" | Install JDK 21 and set JAVA_HOME |
| Integration tests failing | Ensure Docker is running and you have sufficient disk space |
| Style check failures | Run `./gradlew spotlessApply` to fix automatically |
| Native image build failing | Increase heap size with `-DquarkusNativeImageXmx=8g` |
| Spark tests failing | Ensure JDK 11 is installed and accessible |

### Useful Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `ORG_GRADLE_PROJECT_testHeapSize` | Set test heap size | `export ORG_GRADLE_PROJECT_testHeapSize=4g` |
| `ORG_GRADLE_PROJECT_testJvmArgs` | Set JVM args for tests | `export ORG_GRADLE_PROJECT_testJvmArgs="-Xmx8g"` |
| `withMavenLocal` | Use local Maven repo | `-DwithMavenLocal=true` |
| `nessie.intTestParallelism` | Control integration test parallelism | `-Dnessie.intTestParallelism=2` |

Sources: [CONTRIBUTING.md:91-101](), [build-logic/src/main/kotlin/nessie-testing.gradle.kts:29-51]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bom/build.gradle.kts](bom/build.gradle.kts)
- [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts](build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts)
- [build-logic/src/main/kotlin/nessie-testing.gradle.kts](build-logic/src/main/kotlin/nessie-testing.gradle.kts)
- [build-tools-integration-tests/build.gradle](build-tools-integration-tests/build.gradle)
- [build-tools-integration-tests/pom.xml](build-tools-integration-tests/pom.xml)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java)
- [gradle/baselibs.versions.toml](gradle/baselibs.versions.toml)
- [gradle/gradlew-include.sh](gradle/gradlew-include.sh)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/projects.main.properties](gradle/projects.main.properties)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [nessie-iceberg/settings.gradle.kts](nessie-iceberg/settings.gradle.kts)
- [servers/quarkus-common/build.gradle.kts](servers/quarkus-common/build.gradle.kts)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java)
- [servers/quarkus-secrets/build.gradle.kts](servers/quarkus-secrets/build.gradle.kts)
- [servers/quarkus-server/build.gradle.kts](servers/quarkus-server/build.gradle.kts)
- [servers/quarkus-tests/build.gradle.kts](servers/quarkus-tests/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)
- [site/README.md](site/README.md)
- [site/docs/img/branches.png](site/docs/img/branches.png)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java)
- [testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java](testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java)
- [tools/server-admin/build.gradle.kts](tools/server-admin/build.gradle.kts)
- [tools/server-admin/src/main/resources/application.properties](tools/server-admin/src/main/resources/application.properties)

</details>



This document provides an overview of the Project Nessie codebase organization, explaining how the code is structured, the major components, and how they interact with each other. For information about building and testing the system, see [Building and Testing](#6.2).

## Overview

Project Nessie is structured as a multi-module Gradle project with several major components:

- API client libraries
- Server implementations
- Versioned storage backends
- Catalog services
- Event handling system
- Testing frameworks
- CLI and administration tools

### High-Level Structure Diagram

```mermaid
graph TD
    Root["Nessie Root Project"] --> API["API Modules"]
    Root --> Servers["Server Modules"]
    Root --> Versioned["Versioned Storage"]
    Root --> Events["Events System"]
    Root --> Catalog["Catalog Services"]
    Root --> Tools["Tools & Utilities"]
    Root --> Testing["Testing Modules"]
    Root --> GC["Garbage Collection"]
    Root --> Integrations["External Integrations"]
    
    API --> ApiClient["nessie-client"]
    API --> ApiModel["nessie-model"]
    
    Servers --> QuarkusServer["nessie-quarkus"]
    Servers --> RestServices["nessie-rest-services"]
    Servers --> Services["nessie-services"]
    
    Versioned --> VersionedSPI["nessie-versioned-spi"]
    Versioned --> VersionedStorage["Storage Implementations"]
    Versioned --> VersionedTest["nessie-versioned-tests"]
    
    Events --> EventsAPI["nessie-events-api"]
    Events --> EventsSPI["nessie-events-spi"]
    Events --> EventsService["nessie-events-service"]
    Events --> EventsQuarkus["nessie-events-quarkus"]
    
    Catalog --> CatalogModel["nessie-catalog-model"]
    Catalog --> CatalogService["nessie-catalog-service-*"]
    Catalog --> CatalogFiles["nessie-catalog-files-*"]
    Catalog --> CatalogSecrets["nessie-catalog-secrets-*"]
    
    Tools --> CLI["nessie-cli"]
    Tools --> AdminTool["nessie-server-admin-tool"]
    Tools --> Notice["nessie-notice"]
    
    Testing --> TestContainers["nessie-*-testcontainer"]
    Testing --> MultiEnvTest["nessie-multi-env-test-engine"]
    
    GC --> GCBase["nessie-gc-base"]
    GC --> GCTool["nessie-gc-tool"]
    
    Integrations --> SparkExt["nessie-spark-extensions-*"]
```

Each component serves a specific purpose and follows a standardized naming convention, with modules prefixed with `nessie-`.

Sources: [gradle/projects.main.properties:1-122](), [settings.gradle.kts:1-234](), [bom/build.gradle.kts:1-173]()

## Build System

Nessie uses Gradle as its build system, with a sophisticated setup for managing multi-module builds.

### Build System Structure

```mermaid
graph TD
    Settings["settings.gradle.kts"] --> BuildLogic["build-logic/"]
    Settings --> GradleProps["gradle.properties"]
    Settings --> VersionTxt["version.txt"]
    Settings --> ProjectsProps["gradle/projects.main.properties"]
    Settings --> SparkScala["integrations/spark-scala.properties"]
    
    BuildLogic --> Conventions["Conventions Plugins"]
    BuildLogic --> Testing["nessie-testing.gradle.kts"]
    
    Conventions --> CommonBase["nessie-common-base"]
    Conventions --> Root["nessie-conventions-root"]
    Conventions --> Java["nessie-conventions-java"]
    Conventions --> Quarkus["nessie-conventions-quarkus"]
    
    GradleLibs["gradle/libs.versions.toml"] --> Dependencies["Project Dependencies"]
    GradleBaseLibs["gradle/baselibs.versions.toml"] --> BuildLogicDeps["Build Logic Dependencies"]
```

### Key Build Files

| File | Purpose |
|------|---------|
| settings.gradle.kts | Main configuration file for multi-module project structure |
| gradle/projects.main.properties | Defines module structure and file paths |
| gradle/libs.versions.toml | Declares external dependencies with versions |
| gradle/baselibs.versions.toml | Dependencies for build-logic |
| build-logic/ | Custom Gradle plugins and build configuration |
| version.txt | Contains the current version of the project |

The build system includes Java 21 verification to ensure the build environment is compatible.

Sources: [settings.gradle.kts:17-234](), [gradle/libs.versions.toml:1-171](), [gradle/baselibs.versions.toml:1-12](), [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts:1-181](), [build-logic/src/main/kotlin/nessie-testing.gradle.kts:1-190]()

## Module Structure

Nessie is organized into several categories of modules that are defined in the projects.main.properties file:

### Module Categories

| Category | Purpose | Example Modules |
|----------|---------|----------------|
| API | Client interfaces and data models | nessie-model, nessie-client |
| Servers | Server implementation | nessie-quarkus, nessie-services |
| Versioned | Version control implementation | nessie-versioned-spi, nessie-versioned-storage-* |
| Catalog | Data catalog functionality | nessie-catalog-model, nessie-catalog-service-* |
| Events | Event system | nessie-events-api, nessie-events-service |
| Tools | CLI and admin tools | nessie-cli, nessie-server-admin-tool |
| Testing | Test infrastructure | nessie-multi-env-test-engine, nessie-*-testcontainer |
| GC | Garbage collection | nessie-gc-base, nessie-gc-tool |
| Integrations | External integrations | nessie-spark-extensions-* |

Sources: [gradle/projects.main.properties:1-122](), [bom/build.gradle.kts:27-173]()

### API Modules

The API modules provide client interfaces and data models:

- **nessie-model**: Core data models used throughout the system
- **nessie-client**: Java client library for interacting with Nessie servers
- **nessie-client-testextension**: Test extensions for the client

Sources: [gradle/projects.main.properties:7-8]()

### Server Modules

Server modules implement the Nessie server components:

- **nessie-quarkus**: Main Quarkus-based server implementation
- **nessie-quarkus-rest**: REST API implementation
- **nessie-quarkus-authz**: Authorization implementation
- **nessie-quarkus-authn**: Authentication implementation
- **nessie-quarkus-common**: Common utilities for Quarkus components
- **nessie-services**: Core service implementations
- **nessie-rest-services**: REST service implementations

The Quarkus server integrates all server components and provides dependency management for various backend services.

Sources: [servers/quarkus-server/build.gradle.kts:42-157](), [servers/quarkus-common/build.gradle.kts:23-104](), [gradle/projects.main.properties:37-54]()

### Versioned Storage Modules

The versioned storage system is a critical part of Nessie that manages version control operations. It supports multiple storage backends:

```mermaid
graph TD
    VersionedSPI["nessie-versioned-spi\nBackend Interface"] --> Common["nessie-versioned-storage-common\nCommon Utilities"]
    Common --> Store["nessie-versioned-storage-store\nVersionStoreImpl"]
    
    Store --> InMemory["nessie-versioned-storage-inmemory\nInMemoryBackendFactory"]
    Store --> RocksDB["nessie-versioned-storage-rocksdb\nRocksDBBackendFactory"]
    Store --> JDBC["nessie-versioned-storage-jdbc\nJDBCBackendFactory"]
    Store --> MongoDB["nessie-versioned-storage-mongodb\nMongoDBBackendFactory"]
    Store --> MongoDB2["nessie-versioned-storage-mongodb2\nMongoDB2BackendFactory"]
    Store --> DynamoDB["nessie-versioned-storage-dynamodb\nDynamoDBBackendFactory"]
    Store --> Cassandra["nessie-versioned-storage-cassandra\nCassandraBackendFactory"]
    Store --> BigTable["nessie-versioned-storage-bigtable\nBigTableBackendFactory"]
    
    Cache["nessie-versioned-storage-cache\nPersistCaches"] --> Store
```

Each storage backend implements the `Backend` interface defined in the `nessie-versioned-spi` module. The `VersionStoreImpl` class provides high-level operations for version control and communicates with the configured backend.

Sources: [gradle/projects.main.properties:67-101](), [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java:1-53](), [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java:1-52]()

### Catalog Modules

Catalog modules implement Nessie's data catalog functionality:

- **nessie-catalog-model**: Data models for catalog functionality
- **nessie-catalog-service-common**: Common utilities for catalog services
- **nessie-catalog-service-impl**: Implementation of catalog services
- **nessie-catalog-files-api**: API for file-based catalogs
- **nessie-catalog-files-impl**: Implementation of file-based catalogs
- **nessie-catalog-secrets-api**: API for secrets management
- **nessie-catalog-secrets-***: Implementations of secrets management for various platforms (AWS, GCS, Azure, Vault)

The catalog modules integrate with object storage systems like S3, GCS, and ADLS to manage data files.

Sources: [gradle/projects.main.properties:104-122](), [servers/quarkus-secrets/build.gradle.kts:28-64]()

### Event Modules

Event modules implement Nessie's event system:

- **nessie-events-api**: API for the events system
- **nessie-events-spi**: Service Provider Interface for events
- **nessie-events-service**: Implementation of event services
- **nessie-events-quarkus**: Quarkus integration for events
- **nessie-events-ri**: Reference implementation for events

Sources: [gradle/projects.main.properties:17-21]()

### Tool Modules

Tool modules provide command-line and administrative tools:

- **nessie-cli**: Command-line interface for Nessie
- **nessie-server-admin-tool**: Server administration tool for repository management
- **nessie-gc-tool**: Garbage collection tool for cleaning up unused data

The Server Admin Tool provides functionality for managing repositories and performing maintenance operations.

Sources: [tools/server-admin/build.gradle.kts:35-97](), [gradle/projects.main.properties:5-6](), [gradle/projects.main.properties:58]()

## Testing Infrastructure

Nessie includes a comprehensive testing infrastructure for ensuring code quality:

```mermaid
graph TD
    MultiEnv["nessie-multi-env-test-engine\nMultiEnvTestEngine"] --> JUnitEngine["JUnit Jupiter Engine"]
    MultiEnv --> ThreadPerClass["ThreadPerTestClassExecutionTestEngine"]
    
    MultiEnv --> MultiEnvExt["MultiEnvTestExtension\nInterface"]
    MultiEnvExt --> AbstractMultiVer["AbstractMultiVersionExtension"]
    
    TestContainers["TestContainers"] --> Keycloak["nessie-keycloak-testcontainer"]
    TestContainers --> MinIO["nessie-minio-testcontainer"]
    TestContainers --> Nessie["nessie-nessie-testcontainer"]
    TestContainers --> GCS["nessie-gcs-testcontainer"]
    TestContainers --> Azure["nessie-azurite-testcontainer"]
    TestContainers --> Trino["nessie-trino-testcontainer"]
```

The Multi-Environment Test Engine (`nessie-multi-env-test-engine`) is a key component that allows tests to run against multiple environments. It uses the `ThreadPerTestClassExecutionTestEngine` to execute tests in isolation, preventing class/classloader leaks via ThreadLocals.

The testing framework includes specialized test containers for various services and a multi-environment test engine that enables testing against different versions and configurations.

Sources: [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java:45-187](), [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java:35-85](), [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java:52-182](), [gradle/projects.main.properties:32-35](), [gradle/projects.main.properties:51-52]()

## Server Architecture

The Nessie server is built on Quarkus and provides a REST API for client interactions:

```mermaid
graph TD
    Client["Client Applications"] -->|REST API| Server["Nessie Server (nessie-quarkus)"]
    
    Server --> RESTLayer["REST Layer\nnessie-quarkus-rest"]
    Server --> AuthzLayer["Authorization\nnessie-quarkus-authz"]
    Server --> AuthnLayer["Authentication\nnessie-quarkus-authn"]
    Server --> Services["Core Services\nnessie-services"]
    Server --> Events["Events System\nnessie-events-*"]
    Server --> Catalog["Catalog Services\nnessie-catalog-*"]
    
    Services --> VersionStore["Version Store\nVersionStoreImpl"]
    
    VersionStore --> StorageBackends["Storage Backends\nBackend Interface"]
    StorageBackends --> BackendImplementations["Backend Implementations"]
    
    Catalog --> ObjectStorage["Object Storage\n(S3, GCS, ADLS)"]
    
    Events --> EventPublishers["Event Publishers\n(Kafka, NATS)"]
```

### Key Server Components

- **REST Layer**: Implements the REST API using Quarkus REST
- **Authentication**: Handles user authentication via OAuth2/OIDC
- **Authorization**: Implements access control using CEL (Common Expression Language)
- **Core Services**: Implements core functionality like branching, committing, and merging
- **Version Store**: Manages versioned data via the `VersionStoreImpl` class
- **Events System**: Publishes and processes events using configurable publishers
- **Catalog Services**: Manages data lake catalog information

Sources: [servers/quarkus-server/build.gradle.kts:42-157](), [servers/quarkus-common/build.gradle.kts:23-104]()

### Storage Backend Configuration

The storage backend is configured using the `nessie.version.store.type` property:

| Backend Type | Description | Module |
|--------------|-------------|--------|
| IN_MEMORY | Transient in-memory storage | nessie-versioned-storage-inmemory |
| ROCKSDB | Embedded key-value store | nessie-versioned-storage-rocksdb |
| JDBC | SQL database backend | nessie-versioned-storage-jdbc |
| MONGODB | MongoDB document database | nessie-versioned-storage-mongodb |
| MONGODB2 | MongoDB document database (v2) | nessie-versioned-storage-mongodb2 |
| DYNAMODB | AWS DynamoDB backend | nessie-versioned-storage-dynamodb |
| CASSANDRA | Cassandra database backend | nessie-versioned-storage-cassandra |
| BIGTABLE | Google Cloud BigTable backend | nessie-versioned-storage-bigtable |

Each backend has specific configuration properties for connection details and performance tuning.

Sources: [tools/server-admin/src/main/resources/application.properties:40-145]()

## Build Tools Integration Tests

Nessie includes integration tests to ensure that published artifacts can be correctly consumed:

```mermaid
graph TD
    BuildToolsTests["Build Tools Integration Tests"] --> MavenTests["Maven Integration Tests"]
    BuildToolsTests --> GradleTests["Gradle Integration Tests"]
    
    MavenTests --> DependencyResolver["MavenRepositorySystemUtils"]
    MavenTests --> PublishedPoms["TestPublishedPoms"]
    
    GradleTests --> ClassAvailability["TestClassesAvailability"]
```

These tests verify:
- Published artifacts have correct POM files (via `TestPublishedPoms`)
- Dependencies resolve correctly
- Required classes are available (via `TestClassesAvailability`)

Sources: [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java:46-141](), [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java:23-48](), [build-tools-integration-tests/build.gradle:27-45](), [build-tools-integration-tests/pom.xml:52-112]()

## Conclusion

Nessie's project structure follows a modular design with clear separation of concerns. Each module focuses on a specific aspect of the system, allowing for flexibility in deployment and extension. The project uses Gradle with custom conventions to maintain consistency across modules, and provides multiple storage backend options to accommodate different deployment scenarios.

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/dev-tool-python/action.yml](.github/actions/dev-tool-python/action.yml)
- [.github/actions/setup-runner/action.yml](.github/actions/setup-runner/action.yml)
- [.gitignore](.gitignore)
- [api/model/src/intTest/resources/org/projectnessie/model/Dockerfile-redocly-version](api/model/src/intTest/resources/org/projectnessie/model/Dockerfile-redocly-version)
- [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts](build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts)
- [build-logic/src/main/kotlin/nessie-testing.gradle.kts](build-logic/src/main/kotlin/nessie-testing.gradle.kts)
- [build-tools-integration-tests/build.gradle](build-tools-integration-tests/build.gradle)
- [build-tools-integration-tests/pom.xml](build-tools-integration-tests/pom.xml)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java)
- [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java](build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java)
- [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java](compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/DependencyResolver.java)
- [gc/gc-repository-jdbc/src/intTest/resources/org/projectnessie/gc/contents/jdbc/Dockerfile-postgres-version](gc/gc-repository-jdbc/src/intTest/resources/org/projectnessie/gc/contents/jdbc/Dockerfile-postgres-version)
- [gradle/baselibs.versions.toml](gradle/baselibs.versions.toml)
- [gradle/gradlew-include.sh](gradle/gradlew-include.sh)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDB2BackendBuilder.java)
- [servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java](servers/quarkus-common/src/main/java/org/projectnessie/quarkus/providers/storage/MongoDBBackendBuilder.java)
- [site/README.md](site/README.md)
- [site/docs/img/branches.png](site/docs/img/branches.png)
- [testing/gcs-container/src/main/resources/org/projectnessie/testing/gcs/Dockerfile-fake-gcs-server-version](testing/gcs-container/src/main/resources/org/projectnessie/testing/gcs/Dockerfile-fake-gcs-server-version)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/JUnitCompat.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDelegatingJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvDisplayNameGenerator.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvExtensionRegistry.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvJupiterConfiguration.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestFilter.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java)
- [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java](testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionTestEngine.java)
- [testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java](testing/multi-env-test-engine/src/test/java/org/projectnessie/tools/compatibility/engine/TestMultiEnvTestEngine.java)
- [versioned/storage/jdbc-tests/src/main/resources/org/projectnessie/versioned/storage/jdbctests/Dockerfile-postgres-version](versioned/storage/jdbc-tests/src/main/resources/org/projectnessie/versioned/storage/jdbctests/Dockerfile-postgres-version)
- [versioned/storage/jdbc2-tests/src/main/resources/org/projectnessie/versioned/storage/jdbc2tests/Dockerfile-postgres-version](versioned/storage/jdbc2-tests/src/main/resources/org/projectnessie/versioned/storage/jdbc2tests/Dockerfile-postgres-version)

</details>



This document provides a comprehensive guide for developers on how to build Project Nessie from source and run its test suite. It covers the build system configuration, dependency management, testing frameworks, and execution patterns used in the project.

## Overview

Project Nessie uses Gradle as its primary build system, with a comprehensive test framework built on top of JUnit 5. This page explains how to:

1. Set up your development environment
2. Build the project using Gradle
3. Understand the testing architecture
4. Run different types of tests (unit tests, integration tests)
5. Debug common build and test issues

Sources: [gradle/wrapper/gradle-wrapper.properties](), [gradlew]()

## Prerequisites

Before building Project Nessie, ensure you have the following prerequisites installed:

- **Java Development Kit (JDK)**: Version 11 or newer
- **Git**: For source code management

Additional tools that are automatically downloaded:
- Gradle (via the Gradle wrapper)
- Project dependencies

Sources: [gradle/wrapper/gradle-wrapper.properties]()

## Build System Architecture

```mermaid
flowchart TD
    subgraph "Build Infrastructure"
        GradleWrapper["Gradle Wrapper\n(./gradlew)"] --> GradleExec["Gradle Execution"]
        GradleExec --> ProjectSetup["Project Setup"]
        
        ProjectSetup --> Dependencies["Dependency Management\n(libs.versions.toml)"]
        ProjectSetup --> CompileConfig["Compile Configuration"]
        ProjectSetup --> TestConfig["Test Configuration\n(nessie-testing.gradle.kts)"]
        
        Dependencies --> ExternalDeps["External Dependencies"]
        Dependencies --> VersionCatalogs["Version Catalogs"]
        
        TestConfig --> UnitTests["Unit Tests"]
        TestConfig --> IntTests["Integration Tests"]
        
        CompileConfig --> JavaCompile["Java Compilation"]
        CompileConfig --> KotlinCompile["Kotlin Compilation"]
    end
```

Nessie uses a Gradle-based build system with the following structure:

1. **Gradle Wrapper**: Provides a consistent build environment across different machines
2. **Version Catalogs**: Centralized dependency management via `libs.versions.toml`
3. **Build Logic**: Custom Gradle plugins in the `build-logic` directory
4. **Multi-project Setup**: Composed of many subprojects with different purposes

Sources: [gradle/wrapper/gradle-wrapper.properties](), [gradle/libs.versions.toml](), [gradle/baselibs.versions.toml](), [gradle/gradlew-include.sh]()

## Building Project Nessie

### Basic Build

To build the entire project:

```bash
./gradlew build
```

This command compiles the code, runs the unit tests, and packages the artifacts.

### Building Specific Components

To build specific components:

```bash
./gradlew :component:path:build
```

For example, to build just the versioned storage components:

```bash
./gradlew :versioned:storage:build
```

### Common Build Tasks

| Task | Description |
|------|-------------|
| `./gradlew assemble` | Compiles code and creates packages without running tests |
| `./gradlew check` | Runs verification tasks including tests |
| `./gradlew test` | Runs unit tests |
| `./gradlew intTest` | Runs integration tests |
| `./gradlew codeChecks` | Runs code style and license checks |

Sources: [build-logic/src/main/kotlin/nessie-conventions-root.gradle.kts]()

## Dependency Management

Nessie uses Gradle's version catalog feature to centrally manage dependencies. The main catalogs are:

- `libs.versions.toml`: Main dependencies for the project
- `baselibs.versions.toml`: Dependencies needed by build-logic

These catalogs define versions for all third-party libraries to ensure consistency across the project.

Example of how versions are defined:

```toml
[versions]
junit = "5.12.2"
quarkusPlatform = "3.21.3"

[libraries]
junit-jupiter-api = { module = "org.junit.jupiter:junit-jupiter-api" }
```

Sources: [gradle/libs.versions.toml](), [gradle/baselibs.versions.toml]()

## Testing Architecture

Project Nessie employs a sophisticated testing architecture to ensure code quality across different environments and configurations.

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        JUnitPlatform["JUnit Platform"] --> NessieEngines["Nessie Test Engines"]
        
        NessieEngines --> MultiEnvEngine["MultiEnvTestEngine\n(Run tests in multiple environments)"]
        NessieEngines --> ThreadPerClass["ThreadPerTestClassExecution\n(Run each test class in separate thread)"]
        
        MultiEnvEngine --> TestExtensions["Test Extensions"]
        TestExtensions --> EnvIds["Environment IDs"]
        
        subgraph "Test Organization"
            UnitTests["Unit Tests\n(test directory)"]
            IntegTests["Integration Tests\n(intTest directory)"]
            TestFixtures["Test Fixtures\n(shared test code)"]
        end
        
        subgraph "Parallelism Control"
            ParallelService["Shared Services"]
            ParallelService --> TestParallelism["testParallelismConstraint\n(unit tests)"]
            ParallelService --> IntTestParallelism["intTestParallelismConstraint\n(integration tests)"]
        end
    end
```

### Key Components of the Testing Architecture

1. **Test Suites**: Tests are organized into separate suites:
   - **Unit Tests**: Quick tests that verify individual components
   - **Integration Tests**: Comprehensive tests that verify component interaction

2. **Multi-Environment Testing Engine**: A custom JUnit 5 engine that allows running tests across multiple environments/configurations

3. **Thread Per Test Class Execution**: Runs each test class in its own thread to prevent class loader leakage issues

4. **Parallelism Control**: Manages how many tests run in parallel based on available processors

Sources: [build-logic/src/main/kotlin/nessie-testing.gradle.kts](), [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](), [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/ThreadPerTestClassExecutionExecutorService.java]()

## Running Tests

Nessie separates tests into unit tests and integration tests, with different commands to run each.

### Running Unit Tests

```bash
./gradlew test
```

Unit tests are quick tests that verify the behavior of individual components. They typically don't require external resources.

### Running Integration Tests

```bash
./gradlew intTest
```

Integration tests verify the interaction between components and may require external resources like databases. These tests take longer to run.

### Running Both Test Types

```bash
./gradlew check
```

The `check` task runs both unit tests and integration tests.

### Test Configuration Options

You can configure test execution using the following properties:

| Property | Description | Default |
|----------|-------------|---------|
| `nessie.testParallelism` | Number of parallel unit test executions | Half of available processors |
| `nessie.intTestParallelism` | Number of parallel integration test executions | Quarter of available processors |
| `testJvmArgs` | JVM arguments for tests | - |
| `testHeapSize` | Heap size for tests | `768m` min, `2g` max for Quarkus tests |
| `test.log.level` | Logging level for tests | - |

Example of running tests with custom configuration:

```bash
./gradlew test -Pnessie.testParallelism=4 -PtestHeapSize=1g
```

Sources: [build-logic/src/main/kotlin/nessie-testing.gradle.kts]()

## Multi-Environment Testing

Nessie supports running tests across multiple environments using its custom test engine.

```mermaid
flowchart TD
    subgraph "Multi-Environment Testing"
        TestDiscovery["Test Discovery"] --> EnvironmentDetection["Environment Detection"]
        EnvironmentDetection --> TestReplication["Test Replication"]
        TestReplication --> EnvExecution["Environment-Specific Execution"]
        
        subgraph "Test Extension Architecture"
            MultiEnvExt["MultiEnvTestExtension"] --> SegmentType["segmentType()"]
            MultiEnvExt --> EnvIDs["allEnvironmentIds()"]
            
            Extensions["Concrete Extensions"] --> StorageExts["Storage Backend Extensions"]
            Extensions --> VersionExts["Version-Specific Extensions"]
        end
        
        EnvExecution --> ParallelExec["Parallel Execution"]
        ParallelExec --> ThreadPerClass["Thread Per Test Class"]
    end
```

### How It Works

1. The `MultiEnvTestEngine` discovers tests and identifies which ones need to run in multiple environments
2. Test extensions implementing `MultiEnvTestExtension` define environments where tests should run
3. The engine replicates tests for each environment, creating a unique test ID for each environment
4. Tests run in parallel with controlled parallelism
5. Each test class runs in its own thread to prevent class loader leakage issues

### Using Multi-Environment Tests

To create a multi-environment test:

1. Create a test extension that implements `MultiEnvTestExtension`
2. Define the environments by implementing `allEnvironmentIds()`
3. Apply the extension to your test class using `@ExtendWith(YourExtension.class)`

Sources: [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestEngine.java](), [testing/multi-env-test-engine/src/main/java/org/projectnessie/junit/engine/MultiEnvTestExtension.java](), [compatibility/common/src/main/java/org/projectnessie/tools/compatibility/internal/AbstractMultiVersionExtension.java]()

## Build and Testing Maven Integration

While Gradle is the primary build system, Nessie includes Maven integration tests to ensure compatibility with Maven builds.

```mermaid
flowchart TD
    subgraph "Gradle-Maven Integration"
        GradleBuild["Gradle Build"] --> MavenTests["Maven Integration Tests"]
        
        MavenTests --> MavenPomTests["Test Published POMs"]
        MavenTests --> MavenDependencies["Resolve Maven Dependencies"]
        MavenTests --> ClassAvailability["Test Class Availability"]
        
        MavenDependencies --> MavenResolver["Maven Resolver"]
        MavenDependencies --> MavenCentral["Maven Central"]
        MavenDependencies --> NessieMaven["Nessie Maven Repository"]
    end
```

### Maven Integration Tests

The `build-tools-integration-tests` module contains tests to verify the Maven integration:

1. **POM Validation**: Tests that published POMs are valid and can be resolved
2. **Class Availability**: Tests that expected classes are available in the built artifacts
3. **Dependency Resolution**: Tests that dependencies can be resolved correctly

These tests ensure that Nessie artifacts can be used in Maven projects without issues.

Sources: [build-tools-integration-tests/pom.xml](), [build-tools-integration-tests/build.gradle](), [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestPublishedPoms.java](), [build-tools-integration-tests/src/test/java/org/projectnessie/buildtools/TestClassesAvailability.java]()

## Integration with CI/CD

Nessie has built-in support for CI/CD integration. Some customizations include:

1. **GitHub Actions Support**: Actions for Python setup, runner configuration, and more
2. **Docker Support**: Docker images for testing with Postgres, Keycloak, GCS, and more
3. **Memory Management**: Configuration for adding more memory to CI runners when needed

Sources: [.github/actions/dev-tool-python/action.yml](), [.github/actions/setup-runner/action.yml](), [api/model/src/intTest/resources/org/projectnessie/model/Dockerfile-redocly-version](), [testing/gcs-container/src/main/resources/org/projectnessie/testing/gcs/Dockerfile-fake-gcs-server-version]()

## Troubleshooting Common Issues

### Gradle Wrapper Issues

If you encounter issues with the Gradle wrapper, you can manually verify the wrapper jar checksum:

```bash
# The verification is automatically done when running ./gradlew
# The script at gradle/gradlew-include.sh handles this
```

See [gradle/gradlew-include.sh]() for the implementation.

### Test Failures in Multi-Environment Tests

If you encounter failures in multi-environment tests:

1. Check if the appropriate environment is configured
2. Look for environment-specific settings in the test class
3. Use `--info` or `--debug` flags to get more detailed logging

To ignore empty environments in multi-environment tests, set this system property:

```bash
./gradlew test -Dorg.projectnessie.junit.engine.ignore-empty-environments=true
```

### High Memory Usage

If you encounter memory issues during builds or tests:

1. Configure the heap size using `-PtestHeapSize=2g`
2. Reduce parallelism using `-Pnessie.testParallelism=2 -Pnessie.intTestParallelism=1`
3. For CI environments, use the setup-runner action with more-memory flag

Sources: [build-logic/src/main/kotlin/nessie-testing.gradle.kts](), [.github/actions/setup-runner/action.yml]()

## Conclusion

This document provided an overview of how to build and test Project Nessie. The project uses Gradle as its build system with comprehensive testing support through JUnit 5 and custom test engines.

For more information about related topics:
- For information about the project structure, see [Project Structure](#6.1)
- For details about the release process, see [Release Process](#6.3)

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ci-incr-build-cache-prepare/action.yml](.github/actions/ci-incr-build-cache-prepare/action.yml)
- [.github/actions/ci-incr-build-cache-save/action.yml](.github/actions/ci-incr-build-cache-save/action.yml)
- [.github/actions/dev-tool-java/action.yml](.github/actions/dev-tool-java/action.yml)
- [.github/actions/free-disk-space/action.yml](.github/actions/free-disk-space/action.yml)
- [.github/actions/patch-git/action.yml](.github/actions/patch-git/action.yml)
- [.github/docker-sync/regsync.sha512](.github/docker-sync/regsync.sha512)
- [.github/docker-sync/regsync.yml](.github/docker-sync/regsync.yml)
- [.github/renovate.json5](.github/renovate.json5)
- [.github/workflows/bump-version.yml](.github/workflows/bump-version.yml)
- [.github/workflows/ci-mac.yml](.github/workflows/ci-mac.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-sync.yml](.github/workflows/container-sync.yml)
- [.github/workflows/release-create.yml](.github/workflows/release-create.yml)
- [.github/workflows/release-publish.yml](.github/workflows/release-publish.yml)
- [.github/workflows/snapshot-publish.yml](.github/workflows/snapshot-publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [helm/nessie/Chart.yaml](helm/nessie/Chart.yaml)
- [helm/nessie/README.md](helm/nessie/README.md)
- [site/docs/iceberg/iceberg.md](site/docs/iceberg/iceberg.md)
- [site/docs/iceberg/trino.md](site/docs/iceberg/trino.md)
- [site/docs/releases.md](site/docs/releases.md)
- [site/docs/server-upgrade.md](site/docs/server-upgrade.md)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/nav.yml](site/nav.yml)
- [tools/dockerbuild/README.md](tools/dockerbuild/README.md)
- [tools/dockerbuild/build-push-images.sh](tools/dockerbuild/build-push-images.sh)
- [version.txt](version.txt)

</details>



This document describes the automated process for creating and publishing releases of Project Nessie. It covers the GitHub Actions workflows, the artifacts generated, and how they are published to various destinations including Maven Central, container registries, and Helm charts repository.

For information about the Nessie Server Admin Tool that's used for export and import operations, see [Server Admin Tool](#5.3).

## Release Workflow Overview

Project Nessie uses GitHub Actions workflows to automate the release process. The process consists of two main workflows and a post-release synchronization activity:

1. **Release Creation** (`release-create.yml`): Manually triggered workflow that bumps the version, updates files, and creates Git commits and tags
2. **Release Publishing** (`release-publish.yml`): Automatically triggered by the tag push, publishes artifacts to multiple destinations
3. **Container Synchronization** (`container-sync.yml`): Copies container images from GitHub Container Registry to Quay.io

```mermaid
flowchart TD
    Start([Start Release Process]) --> ManualTrigger["Manual Workflow Trigger
    - Select branch
    - Select bump type"]
    ManualTrigger --> ReleaseCreate["release-create.yml Workflow
    - Bump version
    - Update files
    - Create commits and tag"]
    ReleaseCreate --> TagPush["Push Tag (e.g., nessie-0.104.2)"]
    TagPush --> ReleasePublish["release-publish.yml Workflow
    - Build and test
    - Publish artifacts"]
    ReleasePublish -->|Job 1| MavenCentral["Publish to Maven Central"]
    ReleasePublish -->|Job 2| DockerImages["Publish Docker Images"]
    ReleasePublish -->|Job 3| HelmChart["Publish Helm Chart"]
    ReleasePublish -->|Job 4| OpenAPI["Publish OpenAPI"]
    ReleasePublish -->|Job 5| GitHubRelease["Create GitHub Release"]
    GitHubRelease --> ContainerSync["container-sync.yml Workflow
    - Sync images to Quay.io"]
    ContainerSync --> End([End Release Process])
```

Sources: [.github/workflows/release-create.yml](), [.github/workflows/release-publish.yml](), [.github/workflows/container-sync.yml]()

## Release Creation Process

The release creation process is handled by the `release-create.yml` GitHub Actions workflow, which is manually triggered from the GitHub UI.

### How to Create a Release

1. Go to the Nessie GitHub repository
2. Navigate to Actions > "Create Release" workflow
3. Click "Run workflow"
4. Configure the workflow:
   - **releaseFromBranch**: The branch to create the release from (default is main)
   - **bumpType**: Choose whether to bump the patch, minor, or major version (default is minor)
5. Click "Run workflow" to start the release creation process

### Release Creation Workflow

```mermaid
flowchart TD
    Start([Start]) --> Checkout["Checkout repository"]
    Checkout --> SetupJava["Setup Java, Gradle"]
    SetupJava --> ConfigGit["Configure git user as
    'Nessie Release Workflow [bot]'"]
    ConfigGit --> BumpVersion["Run ./gradlew :bumpVersion
    --bumpType TYPE --bumpToRelease"]
    BumpVersion --> GetVersion["Extract release version and tag"]
    GetVersion --> UpdateFiles["Update version references in
    - SECURITY.md
    - README.md
    - server-upgrade.md"]
    UpdateFiles --> VerifyFiles["Verify version in files"]
    VerifyFiles --> PatchChangelog["Run ./gradlew :patchChangelog"]
    PatchChangelog --> UpdateSite["Update website files"]
    UpdateSite --> UpdateHelm["Update Helm chart version"]
    UpdateHelm --> UpdateReleasesMd["Update releases.md with
    release notes and commits"]
    UpdateReleasesMd --> RecordRelease["Commit changes with message
    '[release] release nessie-VERSION'"]
    RecordRelease --> CreateTag["Create git tag with message
    'Release VERSION from BRANCH with bump-type TYPE'"]
    CreateTag --> BumpNext["Run ./gradlew :bumpVersion
    --bumpType patch
    (Creates next SNAPSHOT version)"]
    BumpNext --> RecordNext["Commit changes with message
    '[release] next development iteration VERSION'"]
    RecordNext --> PushAll["Push commits and tag"]
    PushAll --> End([End])
```

Sources: [.github/workflows/release-create.yml:47-245](), [version.txt](), [CHANGELOG.md](), [helm/nessie/Chart.yaml](), [site/nav.yml](), [site/docs/releases.md](), [site/docs/server-upgrade.md](), [SECURITY.md]()

## Release Publishing Process

The release publishing process is automatically triggered when a release tag (matching pattern "nessie-*") is pushed to the repository. This process is handled by the `release-publish.yml` GitHub Actions workflow.

### Release Artifacts Diagram

```mermaid
flowchart TD
    Release["Nessie Release"] --> Maven["Maven Central Artifacts"]
    Maven --> BOM["Bill of Materials (BOM)"]
    Maven --> JavaLibs["Java Libraries"]
    Maven --> QuarkusExt["Quarkus Extensions"]
    
    Release --> Docker["Docker Images"]
    Docker --> ServerImage["nessie
    (Nessie Server)"]
    Docker --> GCImage["nessie-gc
    (Garbage Collection Tool)"]
    Docker --> AdminImage["nessie-server-admin
    (Server Admin Tool)"]
    Docker --> CLIImage["nessie-cli
    (CLI Tool)"]
    
    Release --> Helm["Helm Chart"]
    Release --> OpenAPI["OpenAPI Specification"]
    
    Release --> GitHub["GitHub Release
    - Release Notes
    - Changelog
    - Downloadable JARs:
      - nessie-quarkus-runner.jar
      - nessie-cli.jar
      - nessie-server-admin-tool.jar
      - nessie-gc.jar"]
```

Sources: [.github/workflows/release-publish.yml:53-426](), [README.md:26-37](), [helm/nessie/README.md]()

### Release Publishing Workflow

```mermaid
flowchart TD
    Start([Start]) --> Prepare["Prepare job
    - Extract version from tag"]
    
    Prepare --> MavenJob["Publish to Maven Central job"]
    Prepare --> ImagesJob["Publish Docker images job"]
    Prepare --> HelmJob["Publish Helm chart job"]
    Prepare --> OpenAPIJob["Publish OpenAPI job"]
    
    subgraph "Maven Central Publishing"
        MavenJob --> MavenSetup["Setup build environment"]
        MavenSetup --> MavenBuild["Run ./gradlew compileAll jar"]
        MavenBuild --> MavenPublish["Run ./gradlew publishAggregateMavenCentralDeployment
        (Signs and publishes to Maven Central)"]
        MavenPublish --> MavenCollect["Collect artifacts:
        - Runner JARs
        - License report
        - Changelog"]
    end
    
    subgraph "Docker Images Publishing"
        ImagesJob --> ImagesBuild["Build Docker images using
        tools/dockerbuild/build-push-images.sh"]
        ImagesBuild --> ServerImage["Build and push nessie server image"]
        ServerImage --> GCImage["Build and push nessie-gc image"]
        GCImage --> AdminImage["Build and push nessie-server-admin image"]
        AdminImage --> CLIImage["Build and push nessie-cli image"]
    end
    
    subgraph "Helm Chart Publishing"
        HelmJob --> HelmPackage["Package Helm chart"]
        HelmPackage --> HelmIndex["Generate Helm index.yaml"]
        HelmIndex --> HelmPublish["Publish to charts.projectnessie.org"]
    end
    
    subgraph "OpenAPI Publishing"
        OpenAPIJob --> OpenAPIGen["Generate OpenAPI specification"]
        OpenAPIGen --> OpenAPIPublish["Publish to SwaggerHub"]
    end
    
    MavenCollect --> GitHubReleaseJob["Create GitHub release job"]
    CLIImage --> GitHubReleaseJob
    HelmPublish --> GitHubReleaseJob
    OpenAPIPublish --> GitHubReleaseJob
    
    GitHubReleaseJob --> ReleaseNotes["Create release notes"]
    ReleaseNotes --> CreateRelease["Create GitHub release with
    - Release notes
    - Artifacts"]
    CreateRelease --> End([End])
```

Sources: [.github/workflows/release-publish.yml:53-426](), [tools/dockerbuild/build-push-images.sh]()

### Container Synchronization

After a release is published, the container images are synchronized from GitHub Container Registry to Quay.io using the `container-sync.yml` workflow.

```mermaid
flowchart LR
    PublishWorkflow["release-publish.yml
    completion"] --> TriggerSync["Trigger
    container-sync.yml"]
    
    TriggerSync --> SyncImages["Sync images with regsync tool"]
    
    SyncImages --> GHCR["ghcr.io/projectnessie
    - nessie
    - nessie-gc
    - nessie-server-admin
    - nessie-cli"]
    
    SyncImages --> Quay["quay.io/projectnessie
    - nessie
    - nessie-gc
    - nessie-server-admin
    - nessie-cli"]
```

Sources: [.github/workflows/container-sync.yml](), [.github/docker-sync/regsync.yml]()

## Version Management

Nessie uses semantic versioning (MAJOR.MINOR.PATCH) with a "-SNAPSHOT" suffix for development versions. The current version is stored in `version.txt` at the root of the repository.

### Version Bumping Process

```mermaid
flowchart TD
    Development["Development Version
    (e.g., 0.104.2-SNAPSHOT)"] --> |"Release Creation
    --bumpType patch/minor/major
    --bumpToRelease"| ReleaseVersion["Release Version
    (e.g., 0.104.2)"]
    
    ReleaseVersion --> |"After Release
    ./gradlew :bumpVersion --bumpType patch"| NextDevelopment["Next Development Version
    (e.g., 0.104.3-SNAPSHOT)"]
    
    NextDevelopment --> |"Development
    continues"| Development
```

In addition to the regular release process, there is a separate workflow (`bump-version.yml`) for manually bumping the development version on a branch.

Sources: [version.txt](), [.github/workflows/release-create.yml:84-94](), [.github/workflows/bump-version.yml]()

## Troubleshooting and Manual Interventions

If a release publication job fails, the workflow can be manually rerun using the workflow dispatch trigger in `release-publish.yml`:

1. Navigate to Actions > "Publish release" workflow
2. Click "Run workflow"
3. Enter the release tag name (e.g., "nessie-0.104.2")
4. Click "Run workflow"

This will retry the publication process without needing to recreate the release tag.

Sources: [.github/workflows/release-publish.yml:46-51]()

## CI Pipeline and Release Quality

Before creating a release, ensure that the CI pipeline is passing for the branch you want to release from. The CI pipeline runs various tests and checks to ensure code quality.

```mermaid
flowchart TD
    CITrigger["CI Trigger:
    - Push to main/release branch
    - Pull request"] --> CodeChecks["Code Checks job
    - Spotless checks
    - Compilation
    - Code quality"]
    
    CITrigger --> Tests["Test jobs
    - Unit tests
    - Integration tests
    - Quarkus tests"]
    
    CITrigger --> DockerTests["Docker & Helm tests"]
    
    CodeChecks --> QualityGate{"All checks
    passing?"}
    Tests --> QualityGate
    DockerTests --> QualityGate
    
    QualityGate -->|Yes| ReadyForRelease["Ready for release"]
    QualityGate -->|No| FixIssues["Fix issues before release"]
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/ci-mac.yml]()