<!-- source: DeepWiki mcp.deepwiki.com · repo opensearch-project/OpenSearch · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/bwcVersions](.ci/bwcVersions)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/integTest/groovy/org/opensearch/gradle/OpenSearchTestBasePluginFuncTest.groovy](buildSrc/src/integTest/groovy/org/opensearch/gradle/OpenSearchTestBasePluginFuncTest.groovy)
- [buildSrc/src/main/groovy/org/opensearch/gradle/test/TestWithDependenciesPlugin.groovy](buildSrc/src/main/groovy/org/opensearch/gradle/test/TestWithDependenciesPlugin.groovy)
- [buildSrc/src/main/java/org/opensearch/gradle/Architecture.java](buildSrc/src/main/java/org/opensearch/gradle/Architecture.java)
- [buildSrc/src/main/java/org/opensearch/gradle/Jdk.java](buildSrc/src/main/java/org/opensearch/gradle/Jdk.java)
- [buildSrc/src/main/java/org/opensearch/gradle/JdkDownloadPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/JdkDownloadPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/LoggedExec.java](buildSrc/src/main/java/org/opensearch/gradle/LoggedExec.java)
- [buildSrc/src/main/java/org/opensearch/gradle/RepositoriesSetupPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/RepositoriesSetupPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditPrecommitPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditPrecommitPlugin.java)
- [buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditTask.java](buildSrc/src/main/java/org/opensearch/gradle/precommit/ThirdPartyAuditTask.java)
- [buildSrc/src/main/java/org/opensearch/gradle/test/DistroTestPlugin.java](buildSrc/src/main/java/org/opensearch/gradle/test/DistroTestPlugin.java)
- [buildSrc/src/test/java/org/opensearch/gradle/ArchitectureTests.java](buildSrc/src/test/java/org/opensearch/gradle/ArchitectureTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginDependencyNotationTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginDependencyNotationTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginSetupRepositoryTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginSetupRepositoryTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginTests.java](buildSrc/src/test/java/org/opensearch/gradle/JdkDownloadPluginTests.java)
- [buildSrc/src/test/java/org/opensearch/gradle/plugin/OptionalDependenciesPluginTests.java](buildSrc/src/test/java/org/opensearch/gradle/plugin/OptionalDependenciesPluginTests.java)
- [buildSrc/src/test/resources/plugin/optional-dependencies.gradle](buildSrc/src/test/resources/plugin/optional-dependencies.gradle)
- [buildSrc/src/testKit/opensearch.build/build.gradle](buildSrc/src/testKit/opensearch.build/build.gradle)
- [buildSrc/src/testKit/testingConventions/build.gradle](buildSrc/src/testKit/testingConventions/build.gradle)
- [buildSrc/src/testKit/thirdPartyAudit/build.gradle](buildSrc/src/testKit/thirdPartyAudit/build.gradle)
- [buildSrc/src/testKit/thirdPartyAudit/sample_jars/build.gradle](buildSrc/src/testKit/thirdPartyAudit/sample_jars/build.gradle)
- [buildSrc/version.properties](buildSrc/version.properties)
- [distribution/archives/build.gradle](distribution/archives/build.gradle)
- [distribution/build.gradle](distribution/build.gradle)
- [distribution/docker/build.gradle](distribution/docker/build.gradle)
- [distribution/docker/docker-build-context/build.gradle](distribution/docker/docker-build-context/build.gradle)
- [distribution/docker/src/docker/Dockerfile](distribution/docker/src/docker/Dockerfile)
- [doc-tools/build.gradle](doc-tools/build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/code-coverage.gradle](gradle/code-coverage.gradle)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/runtime-jdk-provision.gradle](gradle/runtime-jdk-provision.gradle)
- [libs/build.gradle](libs/build.gradle)
- [libs/core/src/main/java/org/opensearch/Version.java](libs/core/src/main/java/org/opensearch/Version.java)
- [plugins/ingest-attachment/build.gradle](plugins/ingest-attachment/build.gradle)
- [plugins/repository-azure/build.gradle](plugins/repository-azure/build.gradle)
- [plugins/repository-gcs/build.gradle](plugins/repository-gcs/build.gradle)
- [plugins/repository-hdfs/build.gradle](plugins/repository-hdfs/build.gradle)
- [plugins/repository-hdfs/licenses/commons-configuration2-2.15.0.jar.sha1](plugins/repository-hdfs/licenses/commons-configuration2-2.15.0.jar.sha1)
- [plugins/repository-hdfs/src/test/resources/org/opensearch/bootstrap/test.policy](plugins/repository-hdfs/src/test/resources/org/opensearch/bootstrap/test.policy)
- [plugins/transport-reactor-netty4/build.gradle](plugins/transport-reactor-netty4/build.gradle)
- [rest-api-spec/src/main/resources/rest-api-spec/test/indices.delete_index_template/10_basic.yml](rest-api-spec/src/main/resources/rest-api-spec/test/indices.delete_index_template/10_basic.yml)
- [server/build.gradle](server/build.gradle)
- [server/src/internalClusterTest/java/org/opensearch/cluster/routing/allocation/decider/ShardsLimitAllocationDeciderRemoteStoreEnabledIT.java](server/src/internalClusterTest/java/org/opensearch/cluster/routing/allocation/decider/ShardsLimitAllocationDeciderRemoteStoreEnabledIT.java)
- [server/src/internalClusterTest/java/org/opensearch/index/shard/IndexShardIT.java](server/src/internalClusterTest/java/org/opensearch/index/shard/IndexShardIT.java)
- [server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationBaseIT.java](server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationBaseIT.java)
- [server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationClusterSettingIT.java](server/src/internalClusterTest/java/org/opensearch/indices/replication/SegmentReplicationClusterSettingIT.java)
- [server/src/internalClusterTest/java/org/opensearch/remotestore/CreateRemoteIndexIT.java](server/src/internalClusterTest/java/org/opensearch/remotestore/CreateRemoteIndexIT.java)
- [server/src/internalClusterTest/java/org/opensearch/snapshots/SegmentReplicationSnapshotIT.java](server/src/internalClusterTest/java/org/opensearch/snapshots/SegmentReplicationSnapshotIT.java)
- [server/src/main/java/org/opensearch/bootstrap/SystemCallFilter.java](server/src/main/java/org/opensearch/bootstrap/SystemCallFilter.java)
- [server/src/main/java/org/opensearch/cluster/metadata/MetadataCreateIndexService.java](server/src/main/java/org/opensearch/cluster/metadata/MetadataCreateIndexService.java)
- [server/src/main/java/org/opensearch/cluster/metadata/MetadataIndexTemplateService.java](server/src/main/java/org/opensearch/cluster/metadata/MetadataIndexTemplateService.java)
- [server/src/main/java/org/opensearch/cluster/metadata/MetadataUpdateSettingsService.java](server/src/main/java/org/opensearch/cluster/metadata/MetadataUpdateSettingsService.java)
- [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java](server/src/main/java/org/opensearch/common/settings/ClusterSettings.java)
- [server/src/main/java/org/opensearch/index/IndexModule.java](server/src/main/java/org/opensearch/index/IndexModule.java)
- [server/src/main/java/org/opensearch/index/IndexService.java](server/src/main/java/org/opensearch/index/IndexService.java)
- [server/src/main/java/org/opensearch/indices/IndicesModule.java](server/src/main/java/org/opensearch/indices/IndicesModule.java)
- [server/src/main/java/org/opensearch/indices/IndicesService.java](server/src/main/java/org/opensearch/indices/IndicesService.java)
- [server/src/main/java/org/opensearch/indices/cluster/IndicesClusterStateService.java](server/src/main/java/org/opensearch/indices/cluster/IndicesClusterStateService.java)
- [server/src/main/java/org/opensearch/indices/mapper/MapperRegistry.java](server/src/main/java/org/opensearch/indices/mapper/MapperRegistry.java)
- [server/src/main/java/org/opensearch/node/Node.java](server/src/main/java/org/opensearch/node/Node.java)
- [server/src/test/java/org/opensearch/action/admin/indices/rollover/MetadataRolloverServiceTests.java](server/src/test/java/org/opensearch/action/admin/indices/rollover/MetadataRolloverServiceTests.java)
- [server/src/test/java/org/opensearch/cluster/metadata/MetadataCreateIndexServiceTests.java](server/src/test/java/org/opensearch/cluster/metadata/MetadataCreateIndexServiceTests.java)
- [server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceRemoteStoreTests.java](server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceRemoteStoreTests.java)
- [server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceTests.java](server/src/test/java/org/opensearch/cluster/metadata/MetadataIndexTemplateServiceTests.java)
- [server/src/test/java/org/opensearch/index/IndexModuleTests.java](server/src/test/java/org/opensearch/index/IndexModuleTests.java)
- [server/src/test/java/org/opensearch/indices/IndicesModuleTests.java](server/src/test/java/org/opensearch/indices/IndicesModuleTests.java)
- [server/src/test/java/org/opensearch/indices/cluster/ClusterStateChanges.java](server/src/test/java/org/opensearch/indices/cluster/ClusterStateChanges.java)
- [server/src/test/java/org/opensearch/indices/cluster/IndicesClusterStateServiceRandomUpdatesTests.java](server/src/test/java/org/opensearch/indices/cluster/IndicesClusterStateServiceRandomUpdatesTests.java)
- [server/src/test/java/org/opensearch/search/aggregations/bucket/terms/SignificantTextAggregatorTests.java](server/src/test/java/org/opensearch/search/aggregations/bucket/terms/SignificantTextAggregatorTests.java)
- [server/src/test/java/org/opensearch/snapshots/SnapshotResiliencyTests.java](server/src/test/java/org/opensearch/snapshots/SnapshotResiliencyTests.java)
- [settings.gradle](settings.gradle)
- [test/fixtures/azure-fixture/build.gradle](test/fixtures/azure-fixture/build.gradle)
- [test/fixtures/gcs-fixture/build.gradle](test/fixtures/gcs-fixture/build.gradle)
- [test/fixtures/hdfs-fixture/build.gradle](test/fixtures/hdfs-fixture/build.gradle)
- [test/fixtures/hdfs-fixture/src/main/java/hdfs/MiniHDFS.java](test/fixtures/hdfs-fixture/src/main/java/hdfs/MiniHDFS.java)
- [test/fixtures/krb5kdc-fixture/build.gradle](test/fixtures/krb5kdc-fixture/build.gradle)
- [test/fixtures/krb5kdc-fixture/docker-compose.yml](test/fixtures/krb5kdc-fixture/docker-compose.yml)
- [test/fixtures/krb5kdc-fixture/src/main/resources/env.properties](test/fixtures/krb5kdc-fixture/src/main/resources/env.properties)
- [test/fixtures/minio-fixture/build.gradle](test/fixtures/minio-fixture/build.gradle)
- [test/fixtures/s3-fixture/build.gradle](test/fixtures/s3-fixture/build.gradle)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the OpenSearch repository architecture, major subsystems, and how they interact to form a distributed search and analytics engine. It covers the build system, core runtime components, storage layer, remote storage capabilities, and plugin ecosystem.

For specific subsystem details:
- Build and distribution processes: see [Build and Distribution System](#2)
- Node lifecycle and settings: see [Node Lifecycle and Settings Management](#3.1)
- Storage and replication: see [Index and Shard Management](#3.2), [Engine Architecture and Variants](#3.3)
- Remote storage features: see [Remote Storage Integration](#5)
- Stream ingestion: see [Data Ingestion](#6)

## What is OpenSearch?

OpenSearch is a distributed, Apache 2.0-licensed search and analytics suite that brings order to unstructured data at scale. Built on Apache Lucene, the codebase is organized as a Gradle multi-project build with the core server at `server/` and extensions at `plugins/` and `modules/`.

**Key Capabilities:**
- **Distributed Indexing**: Managed via `IndexShard` with configurable shard and replica counts.
- **Near Real-Time Search**: Leverages Lucene's indexing capabilities with configurable refresh intervals.
- **Pluggable Replication**: Supports document-based replication via `InternalEngine` or segment-based replication using `NRTReplicationEngine`.
- **Remote Storage**: Disaggregated storage capabilities including `RemoteClusterStateService` for cluster metadata [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:112-112]() and remote translog support.
- **Snapshot/Restore**: Extensible via `BlobStoreRepository` for S3, Azure, GCS, and HDFS [plugins/repository-azure/build.gradle:41-44]().
- **Pull-Based Ingestion**: Support for stream-based ingestion with components like `IngestionEngine`.
- **Sandbox Analytics**: Experimental framework utilizing Apache Calcite for query planning and DataFusion for native analytics.

**Core Packages:**
- `org.opensearch.node` - Node lifecycle and initialization [server/src/main/java/org/opensearch/node/Node.java:33-150]().
- `org.opensearch.cluster` - Cluster coordination and state management.
- `org.opensearch.indices` - Index and shard orchestration [server/src/main/java/org/opensearch/indices/IndicesService.java:1-100]().
- `org.opensearch.index.engine` - Abstractions for storage engines (Lucene wrappers).
- `org.opensearch.index.shard` - Individual shard operations and lifecycle.

Sources: [plugins/repository-azure/build.gradle:41-44](), [server/src/main/java/org/opensearch/node/Node.java:33-150](), [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:112-112](), [server/src/main/java/org/opensearch/indices/IndicesService.java:1-100]()

## Repository Structure

The repository is organized as a Gradle multi-project build with subprojects defined in `settings.gradle`.

| Directory | Purpose | Key Artifacts / Examples |
|-----------|---------|---------------|
| `buildSrc/` | Custom Gradle plugins and build logic | [buildSrc/build.gradle:1-38]() |
| `server/` | Core server implementation | `opensearch-<version>.jar` |
| `modules/` | Internal modules (e.g., `transport-netty4`) | [plugins/repository-azure/build.gradle:59-59]() |
| `plugins/` | External integrations (Azure, GCS, HDFS) | [plugins/repository-azure/build.gradle:41-44]() |
| `distribution/` | Packaging for TAR, ZIP, RPM, DEB, and Docker | [build.gradle:56-57]() |
| `libs/` | Shared libraries (`core`, `cli`, `agent-sm`) | [libs/core/src/main/java/org/opensearch/Version.java:33-59]() |
| `sandbox/` | Experimental features (Analytics, DataFusion) | |
| `test/fixtures/` | Integration test fixtures (HDFS, GCS, etc.) | [test/fixtures/hdfs-fixture/build.gradle:40-62]() |
| `.ci/` | CI configuration and BWC version matrix | [.ci/bwcVersions:1-63]() |

**Build Entry Points:**
- **Root Project**: [build.gradle:54-62]() - Defines global lifecycle tasks and plugin applications.
- **Version Catalog**: [buildSrc/version.properties:1-3]() - Centralized versioning for the project (currently `3.9.0`).
- **Build Logic**: [buildSrc/build.gradle:60-67]() - Loads version properties and configures the build environment.

Sources: [build.gradle:54-62](), [buildSrc/build.gradle:1-67](), [buildSrc/version.properties:1-3](), [.ci/bwcVersions:1-63](), [libs/core/src/main/java/org/opensearch/Version.java:33-59](), [test/fixtures/hdfs-fixture/build.gradle:40-62]()

## Core Architecture Overview

### Node Initialization and Request Flow

The following diagram bridges high-level system components to the specific code entities that implement them during the node startup and coordination phases.

Title: Node Bootstrap and Coordination Architecture
```mermaid
graph TB
    subgraph "Node Bootstrap [server/src/main/java/org/opensearch/node]"
        Node["Node<br/>(Initialization)"]
        PluginsService["PluginsService<br/>(Plugin Loading)"]
        Environment["Environment<br/>(Config/Paths)"]
    end
    
    subgraph "Cluster Management [server/src/main/java/org/opensearch/cluster]"
        ClusterService["ClusterService<br/>(State Management)"]
        Coordinator["Coordinator<br/>(Leader Election)"]
        RemoteState["RemoteClusterStateService<br/>(Cloud Persistence)"]
    end
    
    subgraph "Indices & Shards [server/src/main/java/org/opensearch/indices]"
        IndicesService["IndicesService<br/>(Lifecycle)"]
        IndexShard["IndexShard<br/>(Shard Operations)"]
    end
    
    subgraph "Storage Engine [server/src/main/java/org/opensearch/index/engine]"
        Engine["Engine (Abstraction)"]
        InternalEngine["InternalEngine<br/>(Lucene IndexWriter)"]
        NRTRepEngine["NRTReplicationEngine<br/>(Segment Rep)"]
    end
    
    Node --> PluginsService
    Node --> Environment
    Node --> ClusterService
    Node --> IndicesService
    
    ClusterService --> Coordinator
    Coordinator --> RemoteState
    
    IndicesService --> IndexShard
    IndexShard --> Engine
    Engine --> InternalEngine
    Engine --> NRTRepEngine
```

**Class Hierarchy and Responsibilities:**

| Class | File Path | Responsibility |
|-------|-----------|----------------|
| `Node` | [server/src/main/java/org/opensearch/node/Node.java:33-150]() | Orchestrates bootstrap and service initialization. |
| `Version` | [libs/core/src/main/java/org/opensearch/Version.java:59-110]() | Manages version compatibility IDs (XXYYZZAA) and Lucene version mapping. |
| `IndicesService` | [server/src/main/java/org/opensearch/indices/IndicesService.java:1-100]() | Central point for index management and shard orchestration. |
| `ClusterSettings` | [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:32-133]() | Manages dynamic and static cluster-wide settings. |
| `RemoteClusterStateService` | [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:112-112]() | Manages persistence of cluster state to remote stores. |

Sources: [libs/core/src/main/java/org/opensearch/Version.java:59-110](), [server/src/main/java/org/opensearch/node/Node.java:33-150](), [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:32-133]()

## Major Subsystems

### Build System and Distribution

OpenSearch uses a Gradle-based build system designed for multi-platform distribution and backward compatibility (BWC). It requires JDK 21+ to build the Gradle tools [buildSrc/build.gradle:77-79]().

Title: Build and Versioning Flow
```mermaid
graph LR
    subgraph "Build Config"
        VP["version.properties<br/>(3.9.0)"]
        BWC["bwcVersions<br/>(2.0.0 to 3.8.0)"]
    end

    subgraph "Build Tasks [build.gradle]"
        UCIBWC["updateCIBwcVersions<br/>(lines 150-159)"]
        GP["generateVersionProperties<br/>(buildSrc line 63)"]
    end

    subgraph "Distribution [distribution/]"
        Docker["Docker Builds<br/>(multi-arch)"]
        Archives["Tar/Zip Archives"]
    end

    VP --> GP
    BWC --> UCIBWC
    GP --> Archives
    UCIBWC --> Archives
    Archives --> Docker
```

**Key Build Components:**
- **Version Tracking**: The `Version` class tracks released vs. unreleased versions to ensure proper cluster communication [libs/core/src/main/java/org/opensearch/Version.java:101-110]().
- **BWC Matrix**: The `.ci/bwcVersions` file defines the compatibility surface for rolling upgrades and mixed-cluster tests [.ci/bwcVersions:1-63]().
- **CI Integration**: Gradle tasks like `updateCIBwcVersions` dynamically update CI environment variables based on the current build parameters [build.gradle:150-159]().

Sources: [buildSrc/version.properties:1-3](), [.ci/bwcVersions:1-63](), [build.gradle:150-159](), [libs/core/src/main/java/org/opensearch/Version.java:101-110](), [buildSrc/build.gradle:77-79]()

### Remote Storage Integration

OpenSearch supports disaggregated storage where data and metadata can be offloaded to cloud object stores.

**Key Components:**
- **Segment Replication**: Moves the replication boundary from the document level to the Lucene segment level.
- **Remote Cluster State**: Periodically persists cluster state manifests to remote storage [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:112-112]().
- **Snapshot Repositories**: Pluggable backends for Azure, GCS, and HDFS.

| Backend | Implementation Class | Key Dependencies |
|---------|----------------------|------------------|
| **Azure** | `AzureRepositoryPlugin` | `azure-storage-blob`, `azure-identity` [plugins/repository-azure/build.gradle:43-61]() |
| **GCS** | `GoogleCloudStoragePlugin` | `google-cloud-storage`, `google-auth-library` [plugins/repository-gcs/build.gradle:54-79]() |
| **HDFS** | `HdfsPlugin` | `hadoop-client-api`, `hadoop-hdfs` [plugins/repository-hdfs/build.gradle:47-66]() |

Sources: [plugins/repository-azure/build.gradle:43-61](), [plugins/repository-gcs/build.gradle:54-79](), [plugins/repository-hdfs/build.gradle:47-66](), [server/src/main/java/org/opensearch/common/settings/ClusterSettings.java:112-112]()

### Testing Infrastructure

The repository includes a comprehensive testing framework spanning unit, integration, and backward compatibility tests.

- **Test Fixtures**: Subprojects in `test/fixtures/` provide isolated environments for external dependencies like HDFS [test/fixtures/hdfs-fixture/build.gradle:40-62](), GCS [plugins/repository-gcs/build.gradle:99-99](), or Azure [plugins/repository-azure/build.gradle:88-88]().
- **Randomized Testing**: Leverages `randomizedtesting-runner` for flaky test detection and coverage [buildSrc/build.gradle:154-154]().
- **Compatibility Testing**: Specific tasks ensure that the current version can interact with older versions listed in the BWC matrix [.ci/bwcVersions:1-63]().

Sources: [test/fixtures/hdfs-fixture/build.gradle:40-62](), [plugins/repository-gcs/build.gradle:99-99](), [plugins/repository-azure/build.gradle:88-88](), [buildSrc/build.gradle:154-154](), [.ci/bwcVersions:1-63]()

---

