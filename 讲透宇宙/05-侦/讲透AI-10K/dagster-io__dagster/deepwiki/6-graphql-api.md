<!-- source: DeepWiki mcp.deepwiki.com · repo dagster-io/dagster · page 6 GraphQL API · fetched 2026-11-19 -->

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js_modules/ui-core/client.json](js_modules/ui-core/client.json)
- [js_modules/ui-core/src/app/Permissions.tsx](js_modules/ui-core/src/app/Permissions.tsx)
- [js_modules/ui-core/src/code-location/CodeLocationComponentTypesQuery.tsx](js_modules/ui-core/src/code-location/CodeLocationComponentTypesQuery.tsx)
- [js_modules/ui-core/src/code-location/types/CodeLocationComponentTypesQuery.types.ts](js_modules/ui-core/src/code-location/types/CodeLocationComponentTypesQuery.types.ts)
- [js_modules/ui-core/src/graphql/builders.ts](js_modules/ui-core/src/graphql/builders.ts)
- [js_modules/ui-core/src/graphql/permissions.json](js_modules/ui-core/src/graphql/permissions.json)
- [js_modules/ui-core/src/graphql/possibleTypes.generated.json](js_modules/ui-core/src/graphql/possibleTypes.generated.json)
- [js_modules/ui-core/src/graphql/schema.graphql](js_modules/ui-core/src/graphql/schema.graphql)
- [js_modules/ui-core/src/graphql/types.ts](js_modules/ui-core/src/graphql/types.ts)
- [python_modules/dagster-cloud/dagster_cloud/storage/runs/storage.py](python_modules/dagster-cloud/dagster_cloud/storage/runs/storage.py)
- [python_modules/dagster-graphql/dagster_graphql/implementation/fetch_asset_checks.py](python_modules/dagster-graphql/dagster_graphql/implementation/fetch_asset_checks.py)
- [python_modules/dagster-graphql/dagster_graphql/implementation/fetch_assets.py](python_modules/dagster-graphql/dagster_graphql/implementation/fetch_assets.py)
- [python_modules/dagster-graphql/dagster_graphql/implementation/fetch_component_types.py](python_modules/dagster-graphql/dagster_graphql/implementation/fetch_component_types.py)
- [python_modules/dagster-graphql/dagster_graphql/implementation/fetch_runs.py](python_modules/dagster-graphql/dagster_graphql/implementation/fetch_runs.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/__init__.py](python_modules/dagster-graphql/dagster_graphql/schema/__init__.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/asset_checks.py](python_modules/dagster-graphql/dagster_graphql/schema/asset_checks.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/asset_graph.py](python_modules/dagster-graphql/dagster_graphql/schema/asset_graph.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/component_types.py](python_modules/dagster-graphql/dagster_graphql/schema/component_types.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/external.py](python_modules/dagster-graphql/dagster_graphql/schema/external.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/pipelines/pipeline.py](python_modules/dagster-graphql/dagster_graphql/schema/pipelines/pipeline.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/roots/mutation.py](python_modules/dagster-graphql/dagster_graphql/schema/roots/mutation.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/roots/query.py](python_modules/dagster-graphql/dagster_graphql/schema/roots/query.py)
- [python_modules/dagster-graphql/dagster_graphql/schema/runs_feed.py](python_modules/dagster-graphql/dagster_graphql/schema/runs_feed.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/__snapshots__/test_all_snapshot_ids.ambr](python_modules/dagster-graphql/dagster_graphql_tests/graphql/__snapshots__/test_all_snapshot_ids.ambr)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/__snapshots__/test_assets.ambr](python_modules/dagster-graphql/dagster_graphql_tests/graphql/__snapshots__/test_assets.ambr)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/__snapshots__/test_solids.ambr](python_modules/dagster-graphql/dagster_graphql_tests/graphql/__snapshots__/test_solids.ambr)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/components/test_component_types.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/components/test_component_types.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/repo.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/repo.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_asset_checks.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_asset_checks.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_assets.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_assets.py)
- [python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_runs_feed.py](python_modules/dagster-graphql/dagster_graphql_tests/graphql/test_runs_feed.py)
- [python_modules/dagster/dagster/_core/remote_representation/external.py](python_modules/dagster/dagster/_core/remote_representation/external.py)
- [python_modules/dagster/dagster/_core/remote_representation/external_data.py](python_modules/dagster/dagster/_core/remote_representation/external_data.py)
- [python_modules/dagster/dagster/_core/workspace/context.py](python_modules/dagster/dagster/_core/workspace/context.py)
- [python_modules/dagster/dagster/_core/workspace/permissions.py](python_modules/dagster/dagster/_core/workspace/permissions.py)
- [python_modules/dagster/dagster/components/core/load_defs.py](python_modules/dagster/dagster/components/core/load_defs.py)
- [python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_graph.py](python_modules/dagster/dagster_tests/asset_defs_tests/test_asset_graph.py)
- [python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_form_schema.py](python_modules/dagster/dagster_tests/components_tests/resolution_tests/test_form_schema.py)
- [python_modules/dagster/dagster_tests/core_tests/host_representation_tests/test_external_data.py](python_modules/dagster/dagster_tests/core_tests/host_representation_tests/test_external_data.py)
- [python_modules/libraries/dagster-rest-resources/dagster_rest_resources/__generated__/enums.py](python_modules/libraries/dagster-rest-resources/dagster_rest_resources/__generated__/enums.py)
- [python_modules/libraries/dagster-rest-resources/dagster_rest_resources/__generated__/input_types.py](python_modules/libraries/dagster-rest-resources/dagster_rest_resources/__generated__/input_types.py)

</details>



This document describes the GraphQL API layer that powers the Dagster UI and enables programmatic access to Dagster data. The GraphQL API provides a unified interface for querying asset metadata, run information, execution history, and triggering materializations and backfills.

For information about the UI components that consume this API, see [User Interface](#7). For details about the storage layer that the GraphQL resolvers query, see [Storage and Persistence](#5).

## Purpose and Architecture

The GraphQL API serves as the primary interface between the Dagster UI and the Dagster instance. It exposes queries for reading asset status, run history, and execution events, as well as mutations for launching runs, managing backfills, and reporting asset events.

**Key Characteristics:**
- **Schema-first design**: The complete schema is defined and mirrored in Python using Graphene.
- **Python resolvers**: All GraphQL resolvers are implemented in Python, primarily within the `dagster-graphql` package.
- **Workspace-aware**: Queries are scoped to the current workspace and respect code location boundaries via the `BaseWorkspaceRequestContext` [dagster/_core/workspace/context.py:119-128]().
- **Permission-gated**: All operations check user permissions before execution via `Permissions` [dagster/_core/workspace/permissions.py:1-50]().
- **Event-driven**: Supports fetching real-time updates on runs and asset materializations from the event log.

**Architecture Overview:**

```mermaid
graph TB
    UI["React UI<br/>(Apollo Client)"]
    Schema["GraphQL Schema<br/>(Graphene Definitions)"]
    Server["GraphQL Server<br/>(dagster-webserver)"]
    Query["Query Root<br/>GrapheneQuery"]
    Mutation["Mutation Root<br/>GrapheneMutation"]
    Context["BaseWorkspaceRequestContext<br/>(context.py)"]
    Storage["Storage Layer<br/>(DagsterInstance)"]
    AssetGraph["RemoteWorkspaceAssetGraph"]
    
    UI -->|GraphQL Query/Mutation| Server
    Server -->|Schema Definition| Schema
    Server -->|Route to| Query
    Server -->|Route to| Mutation
    Query -->|Access via| Context
    Mutation -->|Access via| Context
    Context -->|Queries| Storage
    Context -->|Access| AssetGraph
    
    subgraph "Request Lifecycle"
        Query
        Mutation
        Context
    end
```

Sources: [dagster_graphql/schema/roots/query.py:1-150](), [dagster/_core/workspace/context.py:119-225]()

## Schema Structure and Core Types

The GraphQL schema is organized around several core domain types that mirror Dagster's conceptual model. It defines types, interfaces, unions, and enums for the entire API surface.

**Schema File Organization:**

```mermaid
graph LR
    subgraph "Core Domain Types"
        Asset["GrapheneAsset<br/>GrapheneAssetNode"]
        Run["GrapheneRun<br/>DagsterRun"]
        Events["GrapheneMaterializationEvent<br/>GrapheneObservationEvent"]
        Backfill["GraphenePartitionBackfill<br/>AssetBackfillData"]
    end
    
    subgraph "Metadata Types"
        Repo["GrapheneRepository<br/>GraphenePipeline"]
        Partition["GraphenePartitionDefinition<br/>PartitionsSnap"]
        Check["GrapheneAssetCheck<br/>GrapheneAssetCheckExecution"]
    end
    
    subgraph "Result Unions"
        OrError["*OrError unions<br/>(GrapheneAssetOrError)"]
    end
    
    Asset ---|depends on| Partition
    Asset ---|has| Check
    Run ---|produces| Events
    Run ---|references| Repo
    Backfill ---|creates| Run
    Asset ---|queried via| OrError
    Run ---|queried via| OrError
```

Sources: [dagster_graphql/schema/asset_graph.py:146-200](), [dagster_graphql/schema/pipelines/pipeline.py:159-200]()

### Asset Types

The `GrapheneAsset` and `GrapheneAssetNode` types are central to the API. `GrapheneAsset` represents runtime information (materializations, observations), while `GrapheneAssetNode` represents definition-time information (dependencies, partitions, metadata).

**Asset Type Hierarchy:**

| Type | Purpose | Key Fields | Source |
|------|---------|------------|--------|
| `GrapheneAsset` | Runtime asset record | `assetMaterializations`, `assetObservations` | [dagster_graphql/implementation/fetch_assets.py:111-150]() |
| `GrapheneAssetNode` | Asset definition metadata | `assetKey`, `dependencies`, `partitionDefinition` | [dagster_graphql/schema/asset_graph.py:228-344]() |
| `GrapheneAssetKey` | Asset identifier | `path: [String!]!` | [dagster_graphql/schema/entity_key.py:1-50]() |
| `GrapheneAssetStaleStatus` | Staleness state | `StaleStatus` enum mapping | [dagster_graphql/schema/asset_graph.py:146-146]() |

For details, see [Schema and Type System](#6.1).

Sources: [dagster_graphql/schema/asset_graph.py:228-344](), [dagster_graphql/implementation/fetch_assets.py:104-150]()

### Run and Event Types

Runs and events track execution history. The event type system uses GraphQL unions to represent different event types with shared interfaces.

**Event Type Structure:**

- **GrapheneMaterializationEvent**: Represents a successful materialization of an asset [dagster_graphql/schema/asset_graph.py:107-107]().
- **GrapheneObservationEvent**: Represents data quality or metadata observations [dagster_graphql/schema/asset_graph.py:108-108]().
- **GrapheneRun**: Wraps `RunRecord` and `DagsterRun` data from storage [dagster_graphql/schema/pipelines/pipeline.py:130-130]().

**DagsterEventType Enum:**

The `DagsterEventType` enum defines all possible event types that can occur during execution, such as `ASSET_MATERIALIZATION`, `STEP_START`, and `RUN_SUCCESS` [dagster_graphql/schema/pipelines/pipeline.py:15-15]().

For details, see [Asset and Run Queries](#6.2).

Sources: [dagster_graphql/schema/pipelines/pipeline.py:112-132](), [dagster/_core/events/__init__.py:1-100]()

## Query Root and Resolver Implementation

The query root is implemented in the `GrapheneQuery` class, which defines all top-level queries. Each field resolves to implementation functions that interact with the `DagsterInstance` and `BaseWorkspaceRequestContext`.

**Key Resolver Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `get_asset_records()` | Fetch asset keys and IDs from storage | [dagster_graphql/implementation/fetch_assets.py:74-101]() |
| `get_assets()` | Fetch asset entities with definition/runtime info | [dagster_graphql/implementation/fetch_assets.py:104-150]() |
| `gen_run_by_id()` | Asynchronously fetch a run by its ID | [dagster_graphql/implementation/fetch_runs.py:43-54]() |
| `get_runs()` | Query runs with filters and pagination | [dagster_graphql/implementation/fetch_runs.py:129-148]() |
| `fetch_workspace()` | Retrieve the current workspace status | [dagster_graphql/schema/roots/query.py:31-31]() |

For details, see [Asset and Run Queries](#6.2).

Sources: [dagster_graphql/schema/roots/query.py:105-450](), [dagster_graphql/implementation/fetch_assets.py:74-150]()

## Mutation Root and Operations

Mutations enable write operations such as launching runs, triggering backfills, and reporting events. All mutations check permissions before executing.

**Mutation Root Structure:**

- **launchPipelineExecution**: The primary mutation for starting a job or asset run.
- **launchPartitionBackfill**: Triggers a backfill for partitioned assets.
- **wipeAssets**: Clears materialization history for specific assets [dagster_graphql_tests/graphql/test_assets.py:207-209]().
- **reportRunlessAssetEvents**: Allows external systems to report asset metadata without a Dagster run.

For details, see [Mutations and Execution](#6.3).

Sources: [dagster_graphql/schema/roots/mutation.py:1-200](), [dagster_graphql_tests/graphql/test_assets.py:207-230]()

## Workspace Context and Permissions

Every GraphQL request executes within a `BaseWorkspaceRequestContext`, which provides access to the `DagsterInstance`, code locations, and the `RemoteWorkspaceAssetGraph`.

**Key Context Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `instance` | `DagsterInstance` | Access to storage backends [dagster/_core/workspace/context.py:134-134]() |
| `asset_graph` | `RemoteWorkspaceAssetGraph` | Merged view of all assets in the workspace [dagster/_core/workspace/context.py:161-162]() |
| `instance_queryer` | `CachingInstanceQueryer` | Optimized storage access for the request [dagster/_core/workspace/context.py:164-170]() |
| `permissions` | `Mapping[str, PermissionResult]` | Map of allowed actions for the user [dagster/_core/workspace/context.py:198-198]() |

For details, see [Workspace Context and Permissions](#6.4).

Sources: [dagster/_core/workspace/context.py:119-225]()

## Performance Optimizations

The GraphQL API implements several performance optimizations to handle large asset graphs and high query volumes.

### Batch Loading

The GraphQL layer uses a batch loading pattern (via `RepositoryScopedBatchLoader`) to group multiple storage requests into single database queries, mitigating the "N+1" query problem [dagster_graphql/implementation/loader.py:1-100]().

### Caching Resolvers

- **CachingInstanceQueryer**: Batches and caches repeated queries to the event log and run storage within a single request context [dagster/_core/workspace/context.py:164-170]().
- **CachingStaleStatusResolver**: Memoizes the results of asset staleness computations across the asset graph [dagster/_core/workspace/context.py:177-182]().

Sources: [dagster/_core/workspace/context.py:164-192](), [dagster_graphql/schema/pipelines/pipeline.py:52-52]()

## Error Handling and Union Types

The GraphQL API uses union types (e.g., `GrapheneAssetOrError`) for error handling. This allows clients to handle specific error states (like `AssetNotFoundError`) as part of the data payload rather than relying on top-level GraphQL errors.

Sources: [dagster_graphql/schema/roots/query.py:115-115](), [dagster_graphql/schema/errors.py:1-100]()

---

