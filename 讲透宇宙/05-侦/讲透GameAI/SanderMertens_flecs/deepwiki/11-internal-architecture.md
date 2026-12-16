<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 11 Internal Architecture · fetched 2026-11-12 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- include/flecs.h
- src/bootstrap.c
- src/entity.c
- src/observer.c
- src/stage.c
- src/storage/sparse_storage.c
- src/world.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



This document provides a deep dive into the internal implementation details of Flecs. It covers the core architectural patterns, internal data structures, and subsystem organization that powers the ECS framework. For information about user-facing APIs, see [Core ECS System](#2).

## Purpose and Scope

The internal architecture of Flecs is designed for high performance, cache efficiency, and modularity. The codebase is organized into distinct subsystems that handle storage, queries, entity management, and platform abstraction. 

This page serves as a high-level entry point to the following detailed technical topics:
- [Bootstrap Process](#11.1) — How the world initializes its own core components and entities.
- [Storage Implementation](#11.2) — The archetype-based table storage and sparse set indexing.
- [Data Structures](#11.3) — The custom, performance-oriented containers like `ecs_vec_t` and `ecs_sparse_t`.
- [API Defines and Macros](#11.4) — Low-level encoding, flags, and platform abstraction layers.

## Internal Subsystem Organization

The Flecs internal architecture is organized into several key modules. The central coordination point is the private API, which orchestrates access to all internal subsystems.

```mermaid
graph TB
    subgraph "Internal Coordination"
        PrivateAPI["private_api.h<br/>Central Coordination"]
    end
    
    subgraph "Storage Layer"
        Table["ecs_table_t<br/>Archetype Tables"]
        EntityIndex["ecs_entity_index_t<br/>Sparse Set Lookup"]
        SparseStorage["ecs_sparse_t<br/>Generic Sparse Sets"]
    end
    
    subgraph "Execution & Staging"
        World["ecs_world_t<br/>World Management"]
        Stage["ecs_stage_t<br/>Command Buffering"]
        Pipeline["ecs_pipeline_t<br/>System Scheduling"]
    end
    
    subgraph "Data Structures"
        Vector["ecs_vec_t<br/>Contiguous Array"]
        Map["ecs_map_t<br/>Hash Map"]
        Bitset["ecs_bitset_t<br/>Compact Booleans"]
    end
    
    PrivateAPI --> Table
    PrivateAPI --> EntityIndex
    PrivateAPI --> World
    PrivateAPI --> Stage
    PrivateAPI --> Vector
    PrivateAPI --> Map
    
    Table --> Vector
    EntityIndex --> SparseStorage
    Stage --> World
```

Sources: [distr/flecs.c:3-134](), [src/private_api.h:1-41]()

## Core Data Flow: Entity Mutation

When an entity is modified (e.g., adding a component), the system follows a path from the API through the entity index to the archetype table graph. If the world is in a readonly state (e.g., during system execution), operations are routed through a stage.

```mermaid
graph LR
    subgraph "API Entry"
        EcsNew["ecs_new_id()"]
        EcsCommit["flecs_commit()"]
    end
    
    subgraph "Indexing"
        EIS["flecs_entity_index_get()<br/>ecs_record_t lookup"]
    end
    
    subgraph "Storage Transition"
        TableMove["flecs_table_move()<br/>Archetype Shift"]
        TableAppend["flecs_table_append()<br/>Data Migration"]
    end
    
    subgraph "Deferred Path"
        StageOp["flecs_defer_begin()<br/>ecs_stage_t"]
        CmdBuffer["flecs_commands_t<br/>Command Queue"]
    end
    
    EcsNew --> EIS
    EcsCommit --> EIS
    EIS --> TableMove
    TableMove --> TableAppend
    
    EcsCommit -.-> StageOp
    StageOp --> CmdBuffer
```

Sources: [src/entity.c:66-92](), [src/entity.c:161-208](), [src/stage.c:1-16](), [distr/flecs.c:208-222]()

## Subsystem Overviews

### Bootstrap and Initialization
Before the ECS storage can be used, core entities (like `EcsComponent` and `EcsIdentifier`) must be initialized. This is a "self-hosting" process where Flecs uses low-level internal APIs to create the very structures it needs to function.
For details, see [Bootstrap Process](#11.1).

Sources: [src/bootstrap.c:1-17](), [src/world.c:15-81]()

### Archetype Storage
Flecs uses an archetype-based storage model where entities with the same set of components are stored together in contiguous arrays (tables). This layout is optimized for CPU cache efficiency during iteration. The `ecs_entity_index_t` provides O(1) lookup to find which table an entity belongs to.
For details, see [Storage Implementation](#11.2).

Sources: [distr/flecs.c:202-222](), [src/entity.c:16-55]()

### Internal Data Structures
To minimize dependencies and maximize performance, Flecs implements its own suite of data structures. These include `ecs_vec_t` for dynamic arrays, `ecs_sparse_t` for sparse sets, and `ecs_bitset_t` for compact boolean tracking.
For details, see [Data Structures](#11.3).

Sources: [distr/flecs.c:26-38](), [distr/flecs.c:136-144]()

### Staging and Multi-threading
To support safe multi-threaded mutations, Flecs uses a staging architecture. Each thread operates on its own `ecs_stage_t`, which contains a command buffer. These commands are merged back into the main world during a sync point.
For details, see [API Defines and Macros](#11.4).

Sources: [src/stage.c:89-118](), [src/stage.c:197-235]()

## Key Internal Constants

Flecs reserves a range of entity IDs for internal use and built-in components. These are defined using the `FLECS_HI_COMPONENT_ID` offset to avoid collisions with user-defined IDs.

| Constant | Entity ID | Purpose |
|----------|-----------|---------|
| `EcsComponent` | 1 | Metadata for component types |
| `EcsIdentifier`| 2 | Stores entity names and symbols |
| `EcsPoly`      | 3 | Base for polymorphic objects (Query, System) |
| `EcsChildOf`   | `HI + 30` | Built-in relationship for hierarchies |
| `EcsIsA`       | `HI + 31` | Built-in relationship for inheritance |

Sources: [src/world.c:16-72]()

---

