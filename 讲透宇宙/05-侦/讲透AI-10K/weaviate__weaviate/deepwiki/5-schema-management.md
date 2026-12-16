<!-- source: DeepWiki mcp.deepwiki.com · repo weaviate/weaviate · page 5 Schema Management · fetched 2026-11-19 -->

# Schema Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adapters/handlers/rest/handlers_schema.go](adapters/handlers/rest/handlers_schema.go)
- [cluster/schema/types.go](cluster/schema/types.go)
- [usecases/fakes/fake_schema_executor.go](usecases/fakes/fake_schema_executor.go)
- [usecases/schema/authorization_test.go](usecases/schema/authorization_test.go)
- [usecases/schema/class.go](usecases/schema/class.go)
- [usecases/schema/class_test.go](usecases/schema/class_test.go)
- [usecases/schema/executor.go](usecases/schema/executor.go)
- [usecases/schema/executor_test.go](usecases/schema/executor_test.go)
- [usecases/schema/fakes_test.go](usecases/schema/fakes_test.go)
- [usecases/schema/handler.go](usecases/schema/handler.go)
- [usecases/schema/handler_test.go](usecases/schema/handler_test.go)
- [usecases/schema/helpers_test.go](usecases/schema/helpers_test.go)
- [usecases/schema/manager.go](usecases/schema/manager.go)
- [usecases/schema/migrator.go](usecases/schema/migrator.go)
- [usecases/schema/parser.go](usecases/schema/parser.go)
- [usecases/schema/parser_test.go](usecases/schema/parser_test.go)
- [usecases/schema/property.go](usecases/schema/property.go)
- [usecases/schema/property_test.go](usecases/schema/property_test.go)
- [usecases/schema/tenant.go](usecases/schema/tenant.go)
- [usecases/schema/tenant_test.go](usecases/schema/tenant_test.go)

</details>



Schema Management in Weaviate provides the foundation for defining, modifying, and maintaining the structure of data within the database. This document covers the core concepts, components, and operations related to schema management, including class and property definitions, multi-tenancy configuration, validation rules, and distributed schema operations via Raft consensus.

## Core Architecture

The Schema Management subsystem defines, validates, and evolves the structure of data collections (classes) and their properties. It ensures schema consistency and propagation across distributed nodes using Raft consensus.

### Component Architecture

Schema management is organized into three layers: API request handling, schema coordination, and distributed consensus.

**Schema Management Component Diagram:**

```mermaid
flowchart TB
    subgraph "API_Layer"
        REST["REST_Handlers<br/>(adapters/handlers/rest/handlers_schema.go)"]
        gRPC["gRPC_Handlers"]
    end

    subgraph "Request_Processing_Layer"
        Handler["Handler<br/>(usecases/schema/handler.go)"]
        Parser["Parser<br/>(usecases/schema/parser.go)"]
    end

    subgraph "Coordination_Layer"
        SchemaManager["SchemaManager_Interface<br/>(usecases/schema/handler.go)"]
        SchemaReader["SchemaReader_Interface<br/>(usecases/schema/handler.go)"]
        ClusterStore["Cluster_Store<br/>(cluster/store.go)"]
    end

    subgraph "Execution_Layer"
        Executor["Executor<br/>(usecases/schema/executor.go)"]
        Migrator["Migrator_Interface<br/>(usecases/schema/migrator.go)"]
        LocalDB["Local_DB_Indices"]
    end

    REST --> Handler
    gRPC --> Handler
    
    Handler --> Parser
    Handler --> SchemaManager
    Handler --> SchemaReader
    
    SchemaManager --> ClusterStore
    SchemaReader --> ClusterStore
    
    ClusterStore -- "Raft_FSM_Apply" --> Executor
    Executor --> Migrator
    Migrator --> LocalDB
```

**Component Responsibilities:**

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Handler** | `schema.Handler` [usecases/schema/handler.go:13-35]() | Entry point for schema mutations; coordinates validation and authorization. |
| **Parser** | `schema.Parser` [usecases/schema/parser.go:46-53]() | Validates class/property configurations, including sharding and vector index configs. |
| **SchemaManager** | `schema.SchemaManager` [usecases/schema/handler.go:48-109]() | Interface for **strongly consistent** writes. Routes requests to the Raft leader. |
| **SchemaReader** | `schema.SchemaReader` [usecases/schema/handler.go:112-142]() | Interface for **eventually consistent** reads from the local in-memory schema. |
| **Executor** | `schema.executor` [usecases/schema/executor.go:34-43]() | Receives committed commands from Raft and applies them to the local node. |
| **Migrator** | `schema.Migrator` [usecases/schema/migrator.go:1-10]() | Low-level interface for physical storage changes (creating shards, updating LSM buckets). |

Sources:
- [usecases/schema/handler.go:48-155]()
- [usecases/schema/parser.go:46-84]()
- [usecases/schema/executor.go:34-55]()
- [cluster/store.go:143-155]()

## Schema Components

A Weaviate schema is composed of classes, properties, and configuration objects that define how data is structured, indexed, and partitioned.

### Schema Entity Structure Diagram

```mermaid
flowchart TD
    subgraph "Logical_Schema_Space"
        Schema["models.Schema"]
        Class["models.Class"]
        Property["models.Property"]
        MTConfig["models.MultiTenancyConfig"]
    end

    subgraph "Physical_State_Space"
        ShardState["sharding.State"]
        PhysicalShard["sharding.Physical"]
        Tenant["models.Tenant"]
    end

    Schema --> Class
    Class --> Property
    Class --> MTConfig
    Class -- "Associated_With" --> ShardState
    ShardState --> PhysicalShard
    MTConfig -- "Enabled_For" --> Tenant
```

**Key Schema Components:**

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Class** | `models.Class` [usecases/schema/class.go:56-64]() | Defines a collection (like a table) with vector and inverted index settings. |
| **Property** | `models.Property` [usecases/schema/property.go:1-20]() | A field within a class, supporting primitives, arrays, and cross-references. |
| **Multi-Tenancy** | `models.MultiTenancyConfig` [entities/models/multi_tenancy_config.go:1-10]() | Configures isolation for multiple tenants within a single class. |
| **Sharding State** | `sharding.State` [usecases/schema/manager.go:100-101]() | Tracks the mapping of logical data to physical shards across cluster nodes. |

Sources:
- [usecases/schema/class.go:115-170]()
- [usecases/schema/manager.go:98-101]()
- [usecases/schema/tenant.go:40-116]()

## Schema Operations and Raft

All schema modifications (Add Class, Add Property, Update Tenant) must be committed via the Raft consensus log to ensure cluster-wide consistency.

### Schema Change Lifecycle

1.  **Request**: The `Handler` receives a request and performs local validation using the `Parser` [usecases/schema/class.go:168-170]().
2.  **Proposal**: The `SchemaManager` sends an `ApplyRequest` to the Raft leader [usecases/schema/handler.go:50-81]().
3.  **Consensus**: The leader replicates the command to a majority of nodes using the `cluster.Store` [cluster/store/store.go:71-155]().
4.  **Application**: The Raft FSM triggers the `Executor` to perform physical migrations on each node [usecases/schema/executor.go:100-160]().

For details on coordination and consensus, see [Schema Manager and Raft Consensus](#5.2).

## Sub-Topics

### Class and Property Management
Documents the lifecycle of collections, including property validation, nested object support, and index configuration updates.
For details, see [Class and Property Management](#5.1).

### Schema Manager and Raft Consensus
Explains how the `ClusterStore` manages the distributed state machine, ensures linearizable writes, and handles node catch-up via snapshots.
For details, see [Schema Manager and Raft Consensus](#5.2).

### Multi-Tenancy and Tenant Lifecycle
Covers the architecture for massive scale isolation, including tenant activity statuses (`HOT`, `COLD`, `FROZEN`) and offloading to S3.
For details, see [Multi-Tenancy and Tenant Lifecycle](#5.3).

### Aliases and Schema Utilities
Explains the alias system which allows classes to be referred to by alternative names without duplicating data.
For details, see [Aliases and Schema Utilities](#5.4).

### Namespaces
Documents the namespaces control plane: namespace creation/limits, home-node placement, namespaced roles and users, cleanup coordinator, and Raft namespace endpoints.
For details, see [Namespaces](#5.5).

Sources:
- [usecases/schema/class.go:56-173]()
- [usecases/schema/tenant.go:40-116]()
- [cluster/schema/types.go:78]()
- [usecases/schema/handler.go:48-109]()

---

