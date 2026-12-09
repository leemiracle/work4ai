<!-- source: DeepWiki mcp.deepwiki.com · repo projectnessie/nessie · page 5 Tools · fetched 2026-11-28 -->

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

