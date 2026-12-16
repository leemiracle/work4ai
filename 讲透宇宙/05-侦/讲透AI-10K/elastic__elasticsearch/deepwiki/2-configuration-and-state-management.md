<!-- source: DeepWiki mcp.deepwiki.com · repo elastic/elasticsearch · page 2 Configuration and State Management · fetched 2026-11-19 -->

# Configuration and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipelines/intake.yml](.buildkite/pipelines/intake.yml)
- [.buildkite/pipelines/periodic-java-ea.yml](.buildkite/pipelines/periodic-java-ea.yml)
- [.buildkite/pipelines/periodic-packaging.yml](.buildkite/pipelines/periodic-packaging.yml)
- [.buildkite/pipelines/periodic.yml](.buildkite/pipelines/periodic.yml)
- [.ci/bwcVersions](.ci/bwcVersions)
- [.ci/snapshotBwcVersions](.ci/snapshotBwcVersions)
- [benchmarks/src/main/java/org/elasticsearch/benchmark/routing/allocation/ShardsAvailabilityHealthIndicatorBenchmark.java](benchmarks/src/main/java/org/elasticsearch/benchmark/routing/allocation/ShardsAvailabilityHealthIndicatorBenchmark.java)
- [modules/health-shards-availability/src/main/java/org/elasticsearch/health/plugin/ShardsAvailabilityPlugin.java](modules/health-shards-availability/src/main/java/org/elasticsearch/health/plugin/ShardsAvailabilityPlugin.java)
- [server/src/internalClusterTest/java/org/elasticsearch/cluster/ClusterStateDiffIT.java](server/src/internalClusterTest/java/org/elasticsearch/cluster/ClusterStateDiffIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/cluster/action/shard/ShardStateActionIT.java](server/src/internalClusterTest/java/org/elasticsearch/cluster/action/shard/ShardStateActionIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/cluster/allocation/WriteLoadConstraintMonitorIT.java](server/src/internalClusterTest/java/org/elasticsearch/cluster/allocation/WriteLoadConstraintMonitorIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/cluster/routing/allocation/decider/WriteLoadConstraintDeciderIT.java](server/src/internalClusterTest/java/org/elasticsearch/cluster/routing/allocation/decider/WriteLoadConstraintDeciderIT.java)
- [server/src/internalClusterTest/java/org/elasticsearch/cluster/routing/allocation/shards/StatefulShardsAvailabilityHealthIndicatorServiceIT.java](server/src/internalClusterTest/java/org/elasticsearch/cluster/routing/allocation/shards/StatefulShardsAvailabilityHealthIndicatorServiceIT.java)
- [server/src/main/java/org/elasticsearch/Version.java](server/src/main/java/org/elasticsearch/Version.java)
- [server/src/main/java/org/elasticsearch/cluster/ClusterState.java](server/src/main/java/org/elasticsearch/cluster/ClusterState.java)
- [server/src/main/java/org/elasticsearch/cluster/DiffableUtils.java](server/src/main/java/org/elasticsearch/cluster/DiffableUtils.java)
- [server/src/main/java/org/elasticsearch/cluster/ProjectState.java](server/src/main/java/org/elasticsearch/cluster/ProjectState.java)
- [server/src/main/java/org/elasticsearch/cluster/action/shard/FailedShardEntry.java](server/src/main/java/org/elasticsearch/cluster/action/shard/FailedShardEntry.java)
- [server/src/main/java/org/elasticsearch/cluster/action/shard/NoLongerPrimaryShardException.java](server/src/main/java/org/elasticsearch/cluster/action/shard/NoLongerPrimaryShardException.java)
- [server/src/main/java/org/elasticsearch/cluster/action/shard/ShardFailedTaskExecutor.java](server/src/main/java/org/elasticsearch/cluster/action/shard/ShardFailedTaskExecutor.java)
- [server/src/main/java/org/elasticsearch/cluster/action/shard/ShardStartedTaskExecutor.java](server/src/main/java/org/elasticsearch/cluster/action/shard/ShardStartedTaskExecutor.java)
- [server/src/main/java/org/elasticsearch/cluster/action/shard/ShardStateAction.java](server/src/main/java/org/elasticsearch/cluster/action/shard/ShardStateAction.java)
- [server/src/main/java/org/elasticsearch/cluster/action/shard/StartedShardEntry.java](server/src/main/java/org/elasticsearch/cluster/action/shard/StartedShardEntry.java)
- [server/src/main/java/org/elasticsearch/cluster/block/ClusterBlock.java](server/src/main/java/org/elasticsearch/cluster/block/ClusterBlock.java)
- [server/src/main/java/org/elasticsearch/cluster/block/ClusterBlockLevel.java](server/src/main/java/org/elasticsearch/cluster/block/ClusterBlockLevel.java)
- [server/src/main/java/org/elasticsearch/cluster/block/ClusterBlocks.java](server/src/main/java/org/elasticsearch/cluster/block/ClusterBlocks.java)
- [server/src/main/java/org/elasticsearch/cluster/coordination/CoordinationState.java](server/src/main/java/org/elasticsearch/cluster/coordination/CoordinationState.java)
- [server/src/main/java/org/elasticsearch/cluster/coordination/Join.java](server/src/main/java/org/elasticsearch/cluster/coordination/Join.java)
- [server/src/main/java/org/elasticsearch/cluster/coordination/JoinRequest.java](server/src/main/java/org/elasticsearch/cluster/coordination/JoinRequest.java)
- [server/src/main/java/org/elasticsearch/cluster/coordination/Publication.java](server/src/main/java/org/elasticsearch/cluster/coordination/Publication.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/IndexMetadata.java](server/src/main/java/org/elasticsearch/cluster/metadata/IndexMetadata.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java](server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/ProjectId.java](server/src/main/java/org/elasticsearch/cluster/metadata/ProjectId.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/ProjectMetadata.java](server/src/main/java/org/elasticsearch/cluster/metadata/ProjectMetadata.java)
- [server/src/main/java/org/elasticsearch/cluster/metadata/RepositoriesMetadata.java](server/src/main/java/org/elasticsearch/cluster/metadata/RepositoriesMetadata.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/WriteLoadConstraintMonitor.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/WriteLoadConstraintMonitor.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/WriteLoadConstraintSettings.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/WriteLoadConstraintSettings.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/decider/WriteLoadConstraintDecider.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/decider/WriteLoadConstraintDecider.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/shards/ShardsAvailabilityHealthIndicatorService.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/shards/ShardsAvailabilityHealthIndicatorService.java)
- [server/src/main/java/org/elasticsearch/cluster/routing/allocation/shards/StatefulShardsAvailabilityHealthIndicatorService.java](server/src/main/java/org/elasticsearch/cluster/routing/allocation/shards/StatefulShardsAvailabilityHealthIndicatorService.java)
- [server/src/main/java/org/elasticsearch/common/settings/ClusterSettings.java](server/src/main/java/org/elasticsearch/common/settings/ClusterSettings.java)
- [server/src/main/java/org/elasticsearch/common/settings/ProjectScopedSettings.java](server/src/main/java/org/elasticsearch/common/settings/ProjectScopedSettings.java)
- [server/src/main/java/org/elasticsearch/indices/recovery/package-info.java](server/src/main/java/org/elasticsearch/indices/recovery/package-info.java)
- [server/src/main/resources/org/elasticsearch/TransportVersions.csv](server/src/main/resources/org/elasticsearch/TransportVersions.csv)
- [server/src/main/resources/org/elasticsearch/index/IndexVersions.csv](server/src/main/resources/org/elasticsearch/index/IndexVersions.csv)
- [server/src/main/resources/transport/definitions/referable/project_creation_global_block.csv](server/src/main/resources/transport/definitions/referable/project_creation_global_block.csv)
- [server/src/main/resources/transport/upper_bounds/8.19.csv](server/src/main/resources/transport/upper_bounds/8.19.csv)
- [server/src/main/resources/transport/upper_bounds/9.2.csv](server/src/main/resources/transport/upper_bounds/9.2.csv)
- [server/src/main/resources/transport/upper_bounds/9.3.csv](server/src/main/resources/transport/upper_bounds/9.3.csv)
- [server/src/test/java/org/elasticsearch/action/admin/cluster/reroute/ClusterRerouteResponseTests.java](server/src/test/java/org/elasticsearch/action/admin/cluster/reroute/ClusterRerouteResponseTests.java)
- [server/src/test/java/org/elasticsearch/cluster/ClusterStateTests.java](server/src/test/java/org/elasticsearch/cluster/ClusterStateTests.java)
- [server/src/test/java/org/elasticsearch/cluster/block/ClusterBlockTests.java](server/src/test/java/org/elasticsearch/cluster/block/ClusterBlockTests.java)
- [server/src/test/java/org/elasticsearch/cluster/block/ClusterBlocksSerializationTests.java](server/src/test/java/org/elasticsearch/cluster/block/ClusterBlocksSerializationTests.java)
- [server/src/test/java/org/elasticsearch/cluster/coordination/CoordinationStateTests.java](server/src/test/java/org/elasticsearch/cluster/coordination/CoordinationStateTests.java)
- [server/src/test/java/org/elasticsearch/cluster/coordination/PublicationTests.java](server/src/test/java/org/elasticsearch/cluster/coordination/PublicationTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/IndexMetadataTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/IndexMetadataTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/MetadataPersistentTasksTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/MetadataPersistentTasksTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/MetadataRepositoriesMetadataTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/MetadataRepositoriesMetadataTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/MetadataTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/MetadataTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/ProjectIdTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/ProjectIdTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/ProjectMetadataTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/ProjectMetadataTests.java)
- [server/src/test/java/org/elasticsearch/cluster/metadata/ToAndFromJsonMetadataTests.java](server/src/test/java/org/elasticsearch/cluster/metadata/ToAndFromJsonMetadataTests.java)
- [server/src/test/java/org/elasticsearch/cluster/routing/allocation/ShardsAvailabilityActionGuideTests.java](server/src/test/java/org/elasticsearch/cluster/routing/allocation/ShardsAvailabilityActionGuideTests.java)
- [server/src/test/java/org/elasticsearch/cluster/routing/allocation/WriteLoadConstraintMonitorTests.java](server/src/test/java/org/elasticsearch/cluster/routing/allocation/WriteLoadConstraintMonitorTests.java)
- [server/src/test/java/org/elasticsearch/cluster/routing/allocation/decider/WriteLoadConstraintDeciderTests.java](server/src/test/java/org/elasticsearch/cluster/routing/allocation/decider/WriteLoadConstraintDeciderTests.java)
- [server/src/test/java/org/elasticsearch/cluster/routing/allocation/shards/StatefulShardsAvailabilityHealthIndicatorServiceTests.java](server/src/test/java/org/elasticsearch/cluster/routing/allocation/shards/StatefulShardsAvailabilityHealthIndicatorServiceTests.java)
- [server/src/test/java/org/elasticsearch/cluster/serialization/DiffableTests.java](server/src/test/java/org/elasticsearch/cluster/serialization/DiffableTests.java)
- [test/framework/src/main/java/org/elasticsearch/action/support/replication/ClusterStateCreationUtils.java](test/framework/src/main/java/org/elasticsearch/action/support/replication/ClusterStateCreationUtils.java)
- [x-pack/plugin/core/src/internalClusterTest/java/org/elasticsearch/xpack/cluster/routing/allocation/DataTierShardAvailabilityHealthIndicatorIT.java](x-pack/plugin/core/src/internalClusterTest/java/org/elasticsearch/xpack/cluster/routing/allocation/DataTierShardAvailabilityHealthIndicatorIT.java)
- [x-pack/plugin/voting-only-node/src/main/java/org/elasticsearch/cluster/coordination/votingonly/VotingOnlyNodePlugin.java](x-pack/plugin/voting-only-node/src/main/java/org/elasticsearch/cluster/coordination/votingonly/VotingOnlyNodePlugin.java)

</details>



This document provides an overview of Elasticsearch's cluster configuration and state management system. It covers how Elasticsearch maintains both cluster-wide and node-specific configuration, manages versioning for backward compatibility, and uses feature gating to control functionality rollout.

This page introduces the core concepts. For detailed information:
- See [Cluster State and Metadata Management](#2.1) for `ClusterState`, `Metadata`, `ProjectMetadata`, and state diffing mechanisms.
- See [Version Management and Compatibility](#2.2) for `TransportVersions`, `IndexVersions`, and backward compatibility maintenance.
- See [Node and Cluster Coordination](#3) for cluster coordination and state distribution.

## Overview

The configuration and state management system provides:

- **Cluster-wide settings** via persistent and transient settings in `Metadata` [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:238-240]().
- **Node-specific configuration** via `Settings` loaded at node startup [server/src/main/java/org/elasticsearch/common/settings/Settings.java:1-20]().
- **Versioning systems** (`TransportVersion`, `IndexVersion`) to ensure compatibility across cluster upgrades [server/src/main/java/org/elasticsearch/Version.java:37-50](), [server/src/main/java/org/elasticsearch/index/IndexVersion.java:25-28]().
- **Feature gating** to control when new features are enabled via version constants.
- **State persistence** via XContent serialization that survives cluster restarts [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:74-80]().
- **Efficient state distribution** via binary diffing to minimize network overhead [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:95-99]().

## Core State Structures

Elasticsearch maintains cluster state in a hierarchical structure with both persistent and ephemeral components.

### State Containment Hierarchy

```mermaid
graph TB
    ["ClusterState"] -- contains --> ["Metadata<br/>(persistent)"]
    ["ClusterState"] -- contains --> ["GlobalRoutingTable<br/>(ephemeral)"]
    ["ClusterState"] -- contains --> ["DiscoveryNodes<br/>(ephemeral)"]
    
    ["Metadata"] -- contains --> ["persistentSettings"]
    ["Metadata"] -- contains --> ["transientSettings"]
    ["Metadata"] -- contains --> ["CoordinationMetadata"]
    ["Metadata"] -- contains --> ["ProjectMetadata:<br/>Map&lt;ProjectId, ProjectMetadata&gt;"]
```

**Sources:**
- [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:156-246]()
- [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:224-262]()

### ClusterState and Metadata

`ClusterState` is the root container for all cluster information. It is conceptually immutable; updates create new instances via the `ClusterState.Builder` [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:77-80]().

| Component | Type | Persistence | Purpose |
|-----------|------|-------------|---------|
| `metadata` | `Metadata` | Persistent (XContent) | Settings, indices, templates [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:74-80]() |
| `routingTable` | `RoutingTable` | Ephemeral | Shard assignments and states [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:211-213]() |
| `nodes` | `DiscoveryNodes` | Ephemeral | Node membership and roles [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:207-209]() |
| `version` | `long` | Ephemeral | Monotonically increasing version [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:203-205]() |
| `stateUUID` | `String` | Ephemeral | Unique identifier per state [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:244-246]() |

`Metadata` contains the persistent portion of cluster state:
- **`clusterUUID`**: Cluster identifier; nodes refuse to join clusters with different UUIDs [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:224-226]().
- **`coordinationMetadata`**: Raft coordination state (term, voting configurations) [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:236-237]().
- **`persistentSettings`/`transientSettings`**: Cluster-wide configuration [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:238-240]().
- **`projectMetadata`**: Map of `ProjectId` to `ProjectMetadata` for multi-project isolation [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:252-253]().

**Sources:**
- [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:156-246]()
- [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:224-262]()

## Settings Management

Elasticsearch provides multiple layers of configuration with different scopes and persistence characteristics.

### Cluster-Wide Settings

Cluster-wide settings are stored in `Metadata` and apply to all nodes in the cluster. The `ClusterSettings` class manages the registry of all available cluster-level settings [server/src/main/java/org/elasticsearch/common/settings/ClusterSettings.java:11-120]().

Settings precedence (highest to lowest):
1. **Transient settings**: Applied via API, lost on cluster restart [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:240]().
2. **Persistent settings**: Applied via API, persisted to disk [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:238]().
3. **Default values**: Hard-coded defaults in setting definitions.

**Sources:**
- [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:238-240]()
- [server/src/main/java/org/elasticsearch/common/settings/ClusterSettings.java:11-120]()

### Node-Specific Settings

Node-specific settings are loaded at node startup. These settings cannot be changed via API and require a node restart to modify. Node settings are accessed via the `Settings` class and are validated at startup.

**Sources:**
- [server/src/main/java/org/elasticsearch/common/settings/Settings.java]()

### Settings Validation and Updates

Settings are defined using the `Setting<T>` class, which provides:
- Type validation [server/src/main/java/org/elasticsearch/common/settings/Setting.java:64-66]()
- Dynamic update support via `Property.Dynamic` [server/src/main/java/org/elasticsearch/common/settings/Setting.java:98-100]()
- Scope constraints (Cluster, Index, or Node) [server/src/main/java/org/elasticsearch/common/settings/Setting.java:124-136]()

Example setting definition:
```java
public static final Setting<Boolean> SETTING_READ_ONLY_SETTING = Setting.boolSetting(
    "cluster.blocks.read_only",
    false,
    Property.Dynamic,
    Property.NodeScope
);
```
[server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:161-166]()

## Versioning and Compatibility

Elasticsearch uses multiple versioning systems to maintain backward compatibility during rolling upgrades. For details, see [Version Management and Compatibility](#2.2).

### Version Types

```mermaid
graph TB
    ["Version Systems"] --> ["TransportVersion<br/>(wire protocol)"]
    ["Version Systems"] --> ["IndexVersion<br/>(index format)"]
    ["Version Systems"] --> ["Version.java<br/>(release version)"]
    
    ["TransportVersion"] -- controls --> ["Wire format changes"]
    ["IndexVersion"] -- controls --> ["Index format changes"]
    ["Version.java"] -- controls --> ["Feature availability"]
```

**TransportVersion:**
- Represents the version of the wire protocol used between nodes.
- Mapped from release versions in `TransportVersions.csv` [server/src/main/resources/org/elasticsearch/TransportVersions.csv:1-226]().
- Used to determine if the cluster as a whole understands a new feature via `ClusterState#getMinTransportVersion`.

**IndexVersion:**
- Separates the index format version from the running node version [server/src/main/java/org/elasticsearch/index/IndexVersion.java:27-28]().
- Mapped in `IndexVersions.csv` [server/src/main/resources/org/elasticsearch/index/IndexVersions.csv:1-226]().
- Stored in `IndexMetadata` and used to ensure index compatibility [server/src/main/java/org/elasticsearch/index/IndexVersion.java:32-35]().

**Sources:**
- [server/src/main/java/org/elasticsearch/Version.java:37-50]()
- [server/src/main/java/org/elasticsearch/index/IndexVersion.java:25-54]()
- [server/src/main/resources/org/elasticsearch/TransportVersions.csv:1-226]()
- [server/src/main/resources/org/elasticsearch/index/IndexVersions.csv:1-226]()

## State Persistence and Distribution

### XContent Serialization

`Metadata` implements `ChunkedToXContent` for disk persistence via JSON/CBOR. Persistence behavior is governed by `XContentContext` [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:91-104]():

| Context | Purpose | What's Serialized |
|---------|---------|-------------------|
| `GATEWAY` | Disk persistence | Persistent metadata that survives restarts [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:96-97]() |
| `SNAPSHOT` | Snapshot storage | Global state stored in a snapshot [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:98-99]() |
| `API` | REST API responses | Metadata returned as part of API calls [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:92-93]() |

### Binary Diffing for Network Transfer

Cluster state updates are distributed efficiently using binary diffs via the `Diffable` interface [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:95-99](). The `DiffableUtils` class provides helpers for diffing complex structures like maps via `MapDiff` [server/src/main/java/org/elasticsearch/cluster/DiffableUtils.java:36-254]().

**Sources:**
- [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:95-99]()
- [server/src/main/java/org/elasticsearch/cluster/DiffableUtils.java:36-254]()

## Configuration and State Code Entity Map

```mermaid
graph TB
    subgraph "State Containers"
        ["ClusterState<br/>cluster/ClusterState.java"]
        ["Metadata<br/>cluster/metadata/Metadata.java"]
        ["ProjectMetadata<br/>cluster/metadata/ProjectMetadata.java"]
    end
    
    subgraph "Versioning"
        ["TransportVersions.csv<br/>TransportVersions.csv"]
        ["IndexVersion<br/>index/IndexVersion.java"]
        ["IndexVersions.csv<br/>index/IndexVersions.csv"]
    end
    
    subgraph "Diffing"
        ["Diffable<T><br/>cluster/Diffable.java"]
        ["DiffableUtils<br/>cluster/DiffableUtils.java"]
    end
    
    subgraph "Settings"
        ["Setting<T><br/>common/settings/Setting.java"]
        ["Settings<br/>common/settings/Settings.java"]
        ["ClusterSettings<br/>common/settings/ClusterSettings.java"]
    end
    
    ["ClusterState"] --> ["Metadata"]
    ["Metadata"] --> ["ProjectMetadata"]
    ["Metadata"] -- uses --> ["Diffable"]
    ["Diffable"] -- uses --> ["DiffableUtils"]
    ["ClusterSettings"] -- manages --> ["Setting"]
```

**Sources:**
- [server/src/main/java/org/elasticsearch/cluster/ClusterState.java:1-113]()
- [server/src/main/java/org/elasticsearch/cluster/metadata/Metadata.java:1-152]()
- [server/src/main/java/org/elasticsearch/common/settings/ClusterSettings.java:11-120]()
- [server/src/main/resources/org/elasticsearch/TransportVersions.csv:1-226]()

---

