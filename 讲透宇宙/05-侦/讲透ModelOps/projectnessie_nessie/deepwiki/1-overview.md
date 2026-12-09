<!-- source: DeepWiki mcp.deepwiki.com · repo projectnessie/nessie · page 1 Overview · fetched 2026-11-28 -->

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

