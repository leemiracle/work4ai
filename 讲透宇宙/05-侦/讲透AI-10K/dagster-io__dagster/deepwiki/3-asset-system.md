<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 3 Asset System · fetched 2026-11-19 -->

# Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration_tests/test_suites/daemon-test-suite/auto_run_reexecution_tests/test_auto_run_reexecution.py](integration_tests/test_suites/daemon-test-suite/auto_run_reexecution_tests/test_auto_run_reexecution.py)
- [integration_tests/test_suites/daemon-test-suite/auto_run_reexecution_tests/utils.py](integration_tests/test_suites/daemon-test-suite/auto_run_reexecution_tests/utils.py)
- [python_modules/dagster/dagster/_core/asset_graph_view/asset_graph_view.py](python_modules/dagster/dagster/_core/asset_graph_view/asset_graph_view.py)
- [python_modules/dagster/dagster/_core/asset_graph_view/entity_subset.py](python_modules/dagster/dagster/_core/asset_graph_view/entity_subset.py)
- [python_modules/dagster/dagster/_core/asset_graph_view/serializable_entity_subset.py](python_modules/dagster/dagster/_core/asset_graph_view/serializable_entity_subset.py)
- [python_modules/dagster/dagster/_core/asset_graph_view/timing_metadata.py](python_modules/dagster/dagster/_core/asset_graph_view/timing_metadata.py)
- [python_modules/dagster/dagster/_core/definitions/__init__.py](python_modules/dagster/dagster/_core/definitions/__init__.py)
- [python_modules/dagster/dagster/_core/definitions/assets/definition/asset_dep.py](python_modules/dagster/dagster/_core/definitions/assets/definition/asset_dep.py)
- [python_modules/dagster/dagster/_core/definitions/assets/definition/asset_spec.py](python_modules/dagster/dagster/_core/definitions/assets/definition/asset_spec.py)
- [python_modules/dagster/dagster/_core/definitions/assets/graph/asset_graph.py](python_modules/dagster/dagster/_core/definitions/assets/graph/asset_graph.py)
- [python_modules/dagster/dagster/_core/definitions/assets/graph/base_asset_graph.py](python_modules/dagster/dagster/_core/definitions/assets/graph/base_asset_graph.py)
- [python_modules/dagster/dagster/_core/definitions/assets/graph/remote_asset_graph.py](python_modules/dagster/dagster/_core/definitions/assets/graph/remote_asset_graph.py)
- [python_modules/dagster/dagster/_core/definitions/assets/job/asset_out.py](python_modules/dagster/dagster/_core/definitions/assets/job/asset_out.py)
- [python_modules/dagster/dagster/_core/definitions/auto_materialize_rule_impls.py](python_modules/dagster/dagster/_core/definitions/auto_materialize_rule_impls.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/__init__.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/__init__.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/valid_asset_subset.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/legacy/valid_asset_subset.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/__init__.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/__init__.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/run_operands.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/run_operands.py)
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/subset_automation_condition.py](python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/subset_automation_condition.py)
- [python_modules/dagster/dagster/_core/definitions/dynamic_partitions_request.py](python_modules/dagster/dagster/_core/definitions/dynamic_partitions_request.py)
- [python_modules/dagster/dagster/_core/definitions/resolved_asset_deps.py](python_modules/dagster/dagster/_core/definitions/resolved_asset_deps.py)
- [python_modules/dagster/dagster/_core/execution/retries.py](python_modules/dagster/dagster/_core/execution/retries.py)
- [python_modules/dagster/dagster/_core/selector/subset_selector.py](python_modules/dagster/dagster/_core/selector/subset_selector.py)
- [python_modules/dagster/dagster/_core/storage/tags.py](python_modules/dagster/dagster/_core/storage/tags.py)
- [python_modules/dagster/dagster/_daemon/auto_run_reexecution/auto_run_reexecution.py](python_modules/dagster/dagster/_daemon/auto_run_reexecution/auto_run_reexecution.py)
- [python_modules/dagster/dagster/_utils/caching_instance_queryer.py](python_modules/dagster/dagster/_utils/caching_instance_queryer.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_asset_slice.py](python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_asset_slice.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_basic_asset_graph_view.py](python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_basic_asset_graph_view.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_latest_time_window.py](python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_latest_time_window.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_deps.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_deps.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_selection_error_informative.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_selection_error_informative.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_entity_subset.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_entity_subset.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_resolved_asset_deps.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_resolved_asset_deps.py)
- [python_modules/dagster/dagster_tests/core_tests/asset_graph_view_tests/test_serializable_entity_subset.py](python_modules/dagster/dagster_tests/core_tests/asset_graph_view_tests/test_serializable_entity_subset.py)
- [python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance_reexecution.py](python_modules/dagster/dagster_tests/core_tests/instance_tests/test_instance_reexecution.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_cron_tick_memoization.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_cron_tick_memoization.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_event_timestamps.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_event_timestamps.py)
- [python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_executed_with_tags_condition.py](python_modules/dagster/dagster_tests/declarative_automation_tests/automation_condition_tests/builtins/test_executed_with_tags_condition.py)
- [python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_job.py](python_modules/dagster/dagster_tests/definitions_tests/decorators_tests/test_job.py)
- [python_modules/dagster/dagster_tests/definitions_tests/test_tags.py](python_modules/dagster/dagster_tests/definitions_tests/test_tags.py)
- [python_modules/libraries/dagster-openai/dagster_openai/resources.py](python_modules/libraries/dagster-openai/dagster_openai/resources.py)
- [python_modules/libraries/dagster-openai/dagster_openai_tests/test_resources.py](python_modules/libraries/dagster-openai/dagster_openai_tests/test_resources.py)

</details>



## Purpose and Scope

The Asset System is Dagster's core framework for managing data assets as first-class objects. It encompasses the definition, execution, tracking, and monitoring of assets throughout their lifecycle. This document covers:

- Asset definition mechanisms (decorators and specifications)
- Asset graph structure and dependency tracking
- Partitioning strategies for assets
- Asset lifecycle events (materializations, observations)
- Asset health monitoring (staleness, freshness, data versions)
- Asset backfills and historical processing

For details on how assets are organized and tracked, see [Asset Graph and Dependencies](#3.1). For partitioning details, see [Asset Partitioning](#3.2). For historical processing, see [Asset Backfills](#3.3). For event recording, see [Asset Materialization and Events](#3.4). For monitoring, see [Asset Health and Status Tracking](#3.5).

---

## Asset Definition Layer

### Overview

Assets in Dagster are defined through Python decorators that transform regular Python functions into `AssetsDefinition` objects. The primary decorators are `@asset`, `@multi_asset`, and `@observable_source_asset`. These definitions are then resolved into an asset graph for orchestration.

**Asset Definition Flow**

```mermaid
graph TB
    UserFunc["User Python Function"]
    Decorator["@asset / @multi_asset"]
    Builder["DecoratorAssetsDefinitionBuilder"]
    AssetsDef["AssetsDefinition"]
    AssetSpec["AssetSpec"]
    OpDef["OpDefinition"]
    
    UserFunc --> Decorator
    Decorator --> Builder
    Builder --> AssetsDef
    AssetsDef --> AssetSpec
    AssetsDef --> OpDef
    
    AssetsDef -.contains.-> AssetSpec
    AssetsDef -.wraps.-> OpDef
```

Sources: [python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py:1-100]()

### AssetsDefinition Class

The `AssetsDefinition` class is the core container that holds all information about one or more assets. It encapsulates the underlying `OpDefinition` used for computation and the `AssetSpec` objects describing the metadata.

**Core Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `node_def` | `OpDefinition` | The underlying op that computes the assets |
| `keys_by_input_name` | `Mapping[str, AssetKey]` | Maps op inputs to asset keys |
| `keys_by_output_name` | `Mapping[str, AssetKey]` | Maps op outputs to asset keys |
| `asset_deps` | `Mapping[AssetKey, AbstractSet[AssetKey]]` | Dependency graph |
| `partitions_def` | `PartitionsDefinition` | Partitioning scheme |
| `can_subset` | `bool` | Whether subsetting is allowed |

Sources: [python_modules/dagster/dagster/_core/definitions/assets/definition/assets_definition.py:126-450]()

---

## Asset Graph and Dependencies

The Asset Graph represents the relationships between assets across a workspace. Dagster uses several graph implementations to handle different scopes, such as `BaseAssetGraph` for core logic and `RemoteAssetGraph` for cross-process metadata. The `AssetGraphView` provides a point-in-time view of this graph combined with instance data.

**Asset Graph Entity Mapping**

```mermaid
graph TB
    subgraph "Code Entity Space"
        BAG["BaseAssetGraph"]
        RAG["RemoteAssetGraph"]
        RWAG["RemoteWorkspaceAssetGraph"]
        AGV["AssetGraphView"]
        CIQ["CachingInstanceQueryer"]
    end

    subgraph "Natural Language Space"
        Logic["Dependency Logic"]
        Remote["Cross-Process Metadata"]
        Workspace["Global Asset View"]
        Temporal["Point-in-time View"]
        Storage["Instance Data Access"]
    end

    Logic --> BAG
    Remote --> RAG
    Workspace --> RWAG
    Temporal --> AGV
    Storage --> CIQ
    AGV --> CIQ
```

The `AssetGraphView` is specifically designed to provide a view of the asset graph from a specific temporal context, using an `effective_dt` and `last_event_id` [python_modules/dagster/dagster/_core/asset_graph_view/asset_graph_view.py:69-109]().

For details, see [Asset Graph and Dependencies](#3.1).

Sources: 
- [python_modules/dagster/dagster/_core/definitions/assets/graph/base_asset_graph.py:61-100]()
- [python_modules/dagster/dagster/_core/definitions/assets/graph/remote_asset_graph.py:145-170]()
- [python_modules/dagster/dagster/_core/asset_graph_view/asset_graph_view.py:69-109]()
- [python_modules/dagster/dagster/_utils/caching_instance_queryer.py:56-88]()

---

## Asset Partitioning

Dagster supports partitioning assets into discrete slices (e.g., by time or dynamic keys). This allows for incremental updates and targeted backfills. The system uses `PartitionsDefinition` to define the schema and `PartitionMapping` to resolve dependencies between assets with different partitioning schemes.

**Partitioning Classes**

| Class | Purpose |
|-------|---------|
| `TimeWindowPartitionsDefinition` | Slicing by time intervals (Hourly, Daily, etc.) [python_modules/dagster/dagster/_core/asset_graph_view/asset_graph_view.py:29-30]() |
| `DynamicPartitionsDefinition` | Slicing by keys added at runtime via the instance [python_modules/dagster/dagster_tests/asset_defs_tests/asset_graph_view_tests/test_basic_asset_graph_view.py:41-41]() |
| `MultiPartitionsDefinition` | Combining multiple dimensions (e.g., Date + Region) [python_modules/dagster/dagster/_core/definitions/auto_materialize_rule_impls.py:27-28]() |
| `PartitionMapping` | Translating keys between upstream and downstream assets [python_modules/dagster/dagster/_core/definitions/assets/graph/base_asset_graph.py:26-26]() |

For details, see [Asset Partitioning](#3.2).

Sources: 
- [python_modules/dagster/dagster/_core/asset_graph_view/asset_graph_view.py:27-35]()
- [python_modules/dagster/dagster/_core/definitions/assets/graph/base_asset_graph.py:25-33]()

---

## Asset Backfills

Asset backfills manage the execution of historical partitions. The system uses `AssetBackfillData` to track the state of a backfill. The `AssetGraphView` provides methods to compute which partitions are currently in progress for a backfill [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py:114-123]().

**Backfill and Re-execution Logic**
Dagster also supports automatic re-execution of failed runs through the `auto_run_reexecution` daemon logic, which checks the `WILL_RETRY_TAG` and `MAX_RETRIES_TAG` [python_modules/dagster/dagster/_daemon/auto_run_reexecution/auto_run_reexecution.py:31-55]().

For details, see [Asset Backfills](#3.3).

Sources: 
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py:114-123]()
- [python_modules/dagster/dagster/_daemon/auto_run_reexecution/auto_run_reexecution.py:15-23]()
- [python_modules/dagster/dagster/_core/storage/tags.py:18-20]()

---

## Asset Materialization and Events

Asset lifecycle events are recorded in the event log. A `Materialization` signifies that an asset was successfully computed. The `CachingInstanceQueryer` is used to efficiently query these events, such as checking if a partition has a materialization [python_modules/dagster/dagster/_utils/caching_instance_queryer.py:145-160]().

**Event Entity Mapping**

```mermaid
graph TB
    subgraph "Code Entity Space"
        AM["AssetMaterialization"]
        AO["AssetObservation"]
        DV["DataVersion"]
        SES["SerializableEntitySubset"]
        ARK["AssetKeyPartitionKey"]
    end

    subgraph "Natural Language Space"
        Write["Data Write Event"]
        Check["External Data Check"]
        Fingerprint["Data Fingerprint"]
        Subset["Serialized Partition Set"]
        Key["Specific Asset Partition"]
    end

    Write --> AM
    Check --> AO
    Fingerprint --> DV
    Subset --> SES
    Key --> ARK
```

For details, see [Asset Materialization and Events](#3.4).

Sources: 
- [python_modules/dagster/dagster/_utils/caching_instance_queryer.py:145-160]()
- [python_modules/dagster/dagster/_core/asset_graph_view/serializable_entity_subset.py:46-52]()
- [python_modules/dagster/dagster/_core/definitions/events.py:15-21]()

---

## Asset Health and Status Tracking

Asset health is determined by tracking materialization status and staleness. The `CachingInstanceQueryer` maintains an `AssetStatusCacheValue` to track which partitions are materialized, failed, or in progress [python_modules/dagster/dagster/_utils/caching_instance_queryer.py:115-143]().

**Health Signals:**
- **Missing:** The asset has never been materialized [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py:88-96]().
- **In Progress:** A run is currently executing for the asset [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py:101-109]().
- **Failed:** The last materialization attempt failed [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py:127-135]().
- **Stale:** Upstream data or code versions have changed [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py:28-41]().

For details, see [Asset Health and Status Tracking](#3.5).

Sources: 
- [python_modules/dagster/dagster/_utils/caching_instance_queryer.py:115-143]()
- [python_modules/dagster/dagster/_core/definitions/declarative_automation/operands/operands.py:28-135]()

---

