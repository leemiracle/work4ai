# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pages.yml
- README.md
- docs/BuildingFlecs.md
- docs/DesignWithFlecs.md
- docs/Docs.md
- docs/FAQ.md
- docs/Manual.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- docs/cfg/Doxyfile
- docs/img/explorer.png
- docs/img/playground.png
- docs/img/projects/after_sun.png
- docs/img/projects/city.png
- docs/img/projects/equilibrium_engine.png
- docs/img/projects/extermination_shock.png
- docs/img/projects/sol_survivor.png
- docs/img/projects/tempest_rising.png
- docs/img/projects/the_forge.jpg
- docs/img/projects/tower_defense.png
- include/flecs/private/addons.h
- project.json

</details>



Flecs is a fast and lightweight Entity Component System (ECS) framework written in C99 for building games and simulations. The framework provides a data-oriented architecture optimized for cache-friendly iteration, parallel execution, and flexible entity relationships.

## Design Philosophy

Flecs is designed around six core principles:

1.  **Performance**: Archetype storage enables vectorizable iteration with minimal cache misses.
2.  **Portability**: C99 core with C89-compatible API runs on everything from embedded systems to web browsers via Emscripten.
3.  **Reusability**: Modular addon system allows projects to include only needed features.
4.  **Usability**: Features like hierarchies, prefabs, and time management are integrated with the core ECS.
5.  **Extensibility**: Clean separation between core and addons makes features easy to extend or replace.
6.  **Correctness**: Verified on all major compilers with more than 13,000 tests.

The codebase structure reflects this philosophy: a minimal core provides entity, component, query, and table management, while optional addons ([include/flecs/private/addons.h:1-193]()) provide systems, pipelines, reflection, scripting, REST APIs, and statistics.

For detailed architecture information, see [Architecture](#1.1). For build instructions, see [Building and Installation](#1.2).

Sources: [README.md:9-30](), [docs/Manual.md:6-26](), [include/flecs/private/addons.h:1-193]()

## Core Concepts

Flecs implements an archetype-based ECS where:

*   **World** (`ecs_world_t`): The container for all ECS data, entities, and components [docs/Quickstart.md:12-25]().
*   **Entities** (`ecs_entity_t`): 64-bit unique identifiers for objects in the world [docs/Quickstart.md:70-82]().
*   **Components**: Datatypes that can be added to entities, registered via `ECS_COMPONENT` [docs/Quickstart.md:218-245]().
*   **Systems**: Functions that run for all entities matching a component query [README.md:32-38]().
*   **Pairs**: A combination of two IDs used to encode entity relationships [docs/Quickstart.md:213-217]().

Sources: [README.md:32-38](), [docs/Quickstart.md:12-245]()

## Entity and Component Data Model

Entities and components map to concrete data structures that enable efficient storage and lookup. Entities are grouped into archetypes (tables) based on their component composition.

```mermaid
graph TB
    subgraph ApplicationLayer["Application Code"]
        Entity["Entity 'Bob'<br/>via ecs_entity()"]
        Component["Position{x,y}<br/>via ecs_set()"]
    end
    
    subgraph CoreTypes["Core Types - include/flecs.h"]
        EntityID["ecs_entity_t<br/>uint64_t identifier"]
        World["ecs_world_t<br/>ECS container"]
        Record["ecs_record_t<br/>Sparse set entry"]
        ComponentID["ecs_id(Position)<br/>Component entity"]
    end
    
    subgraph StorageLayer["Storage - src/storage/"]
        Table["ecs_table_t<br/>Archetype bucket"]
        TableData["ecs_data_t<br/>Column arrays"]
        Column["Position[] array<br/>Dense storage"]
    end
    
    Entity -->|"assigned"| EntityID
    Component -->|"registered as"| ComponentID
    EntityID -->|"lookup"| Record
    Record -->|"table ptr"| Table
    Table -->|"storage"| TableData
    TableData -->|"column access"| Column
    World -->|"manages"| Table
    
    style World stroke:#333,stroke-width:2px
    style Table stroke:#333,stroke-width:2px
    style Record stroke:#333,stroke-width:2px
```

Key functions for entity/component operations:
*   `ecs_init()`: Create a new world [docs/Quickstart.md:20]().
*   `ecs_new()`: Allocate a new entity ID [docs/Quickstart.md:77]().
*   `ecs_add()`: Add a component to an entity without a value [docs/Quickstart.md:232]().
*   `ecs_set()`: Assign a value to a component [docs/Quickstart.md:236]().

Sources: [docs/Quickstart.md:12-245](), [docs/Manual.md:30-75]()

## Key Features

### Archetype Storage Model
Flecs uses archetype storage, meaning entities with exactly the same components are grouped together in a table (`ecs_table_t`). This allows for efficient CPU cache utilization and vectorization [docs/Queries.md:53-70]().

### Query System
Queries enable games to quickly find entities matching specific conditions. They support `and`, `or`, `not`, and `optional` operators [docs/Queries.md:1-15](). Queries can be cached for high performance or uncached for ad-hoc lookups [docs/Queries.md:78-93]().

### Entity Relationships
Flecs is the first open-source ECS with full support for Entity Relationships [README.md:13](). Relationships use **Pairs**—a combination of a relationship and a target (e.g., `(ChildOf, Parent)`)—to describe entity graphs natively [docs/Relationships.md:1-6]().

```mermaid
graph LR
    subgraph PairEncoding["Pair Encoding - ecs_pair(R, T)"]
        R["Relationship ID<br/>(e.g. Eats)"]
        T["Target ID<br/>(e.g. Apples)"]
    end

    subgraph Operations["API Operations"]
        Add["ecs_add_pair()"]
        Has["ecs_has_pair()"]
        Iter["ecs_query() with (R,T)"]
    end

    R --> PairEncoding
    T --> PairEncoding
    PairEncoding --> Add
    Add --> Has
    Has --> Iter

    style PairEncoding stroke:#333,stroke-width:2px
```

### Systems and Pipelines
Systems combine a query with a callback. They are ordered into **Pipelines** using phases like `EcsOnUpdate` [docs/Systems.md:1-25](). The scheduler handles multi-threaded execution and ensures thread safety through sync points [README.md:20]().

Sources: [docs/Queries.md:1-93](), [docs/Relationships.md:1-25](), [docs/Systems.md:1-25](), [README.md:13-20]()

## Multi-Language Support

Flecs provides a fast C99 API and a modern type-safe C++17 API.

| Feature | C99 API | C++17 API |
| :--- | :--- | :--- |
| **World** | `ecs_world_t*` | `flecs::world` |
| **Component** | `ECS_COMPONENT(world, T)` | `world.component<T>()` |
| **System** | `ECS_SYSTEM(world, Fn, Phase, ...)` | `world.system<T...>().each(Fn)` |
| **Entity** | `ecs_new(world)` | `world.entity()` |

Sources: [README.md:41-101](), [docs/Quickstart.md:12-275]()

## Addon System

Flecs is modular. Many features are implemented as addons that can be disabled to reduce binary size [project.json:7-46]().

*   **Meta**: Runtime type reflection and JSON serialization [README.md:22]().
*   **Units**: Unit annotations (e.g., meters, seconds) for components [README.md:23]().
*   **Script**: A declarative DSL for defining entities and scenes [docs/Docs.md:28]().
*   **REST**: A web-based API for monitoring apps via the Flecs Explorer [README.md:26-28]().

Sources: [project.json:7-46](), [README.md:22-28](), [include/flecs/private/addons.h:1-193]()

## When to Use Flecs

**Use Flecs if you need:**
*   High-performance iteration over millions of entities [README.md:9]().
*   Complex relationships and hierarchies (e.g., scene graphs, social networks) [docs/Relationships.md:1-6]().
*   A portable library that works across C and C++ with no dependencies [README.md:11]().
*   Powerful tooling like a web-based inspector (Flecs Explorer) [README.md:26]().

**Consider alternatives if:**
*   You require a pure sparse-set ECS (EnTT is a common alternative) [docs/FAQ.md:28-38]().
*   Your project cannot use C99 or C++17.

Sources: [README.md:9-30](), [docs/FAQ.md:28-38]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pages.yml
- README.md
- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- docs/BuildingFlecs.md
- docs/Docs.md
- docs/cfg/Doxyfile
- include/flecs.h
- include/flecs/private/addons.h
- project.json
- src/bootstrap.c
- src/entity.c
- src/observer.c
- src/private_api.h
- src/stage.c
- src/storage/sparse_storage.c
- src/world.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



## Purpose and Scope

This document provides a high-level overview of the Flecs architecture, focusing on the core storage model, entity management, and system organization. It covers the fundamental architectural patterns that enable Flecs to provide high-performance entity-component-system (ECS) functionality.

For specific implementation details of subsystems, see:
- Entity and component operations: [Entities and Components](#2.2)
- Table storage implementation: [Tables and Archetypes](#2.3)
- Command queue system: [Staging and Deferred Operations](#2.4)
- Query execution: [Query Execution Engine](#3.3)

## Fundamental Concepts

Flecs is built around several core architectural concepts that work together to provide ECS functionality:

```mermaid
graph TB
    World["ecs_world_t<br/>Container for all ECS data"]
    Entity["ecs_entity_t<br/>64-bit unique identifier"]
    Component["Component<br/>Data type that can be attached"]
    Table["ecs_table_t<br/>Archetype storage"]
    Record["ecs_record_t<br/>Entity lookup metadata"]
    
    World -->|"contains"| Entity
    World -->|"organizes data in"| Table
    Entity -->|"has"| Component
    Entity -->|"points to via"| Record
    Record -->|"references"| Table
    Table -->|"stores instances of"| Component
    
    style World fill:#f9f9f9
    style Table fill:#f9f9f9
```

**Core Architectural Elements:**

| Element | Type | Purpose |
|---------|------|---------|
| `ecs_world_t` | Container | Top-level container for all ECS data, systems, and configuration |
| `ecs_entity_t` | 64-bit ID | Unique identifier for entities, encodes generation counter |
| `ecs_table_t` | Storage | Stores entities with identical component sets (archetypes) |
| `ecs_record_t` | Index | Maps entity IDs to their table and row location |
| `ecs_component_record_t` | Index | Tracks all tables containing a specific component |

Sources: [src/world.c:16-133](), [src/entity.c:1-8](), [include/flecs.h:34-97]()

## Archetype Storage Model

Flecs uses an **archetype-based storage model** where entities with identical component sets are stored together in tables. This provides excellent iteration performance through cache-friendly memory layouts.

### Table Organization

```mermaid
graph TB
    subgraph "Entity Index"
        E1["Entity 1<br/>ID: 100"]
        E2["Entity 2<br/>ID: 101"]
        E3["Entity 3<br/>ID: 102"]
        E4["Entity 4<br/>ID: 103"]
    end
    
    subgraph "Table A: [Position, Velocity]"
        TA_Type["Type: [Position, Velocity]"]
        TA_Entities["Entities: [100, 101]"]
        TA_PosCol["Position Column<br/>[{x:1,y:2}, {x:3,y:4}]"]
        TA_VelCol["Velocity Column<br/>[{x:0.1,y:0.2}, {x:0.3,y:0.4}]"]
    end
    
    subgraph "Table B: [Position, Mass]"
        TB_Type["Type: [Position, Mass]"]
        TB_Entities["Entities: [102, 103]"]
        TB_PosCol["Position Column<br/>[{x:5,y:6}, {x:7,y:8}]"]
        TB_MassCol["Mass Column<br/>[10, 20]"]
    end
    
    E1 -.->|"row 0"| TA_Entities
    E2 -.->|"row 1"| TA_Entities
    E3 -.->|"row 0"| TB_Entities
    E4 -.->|"row 1"| TB_Entities
```

**Key Properties:**

- **Type Identity**: Each unique combination of components maps to exactly one table.
- **Columnar Storage**: Components stored in separate arrays (Structure of Arrays pattern).
- **Contiguous Memory**: All component instances for a type stored contiguously.
- **Sorted Types**: Component IDs in table type are sorted for deterministic table identity.

The table system utilizes `ecs_table_t` to manage the lifecycle of archetype data. Functions like `flecs_table_append` [src/entity.c:105-105]() and `flecs_table_move` [src/entity.c:148-149]() handle the physical shifting of entity data between these structures.

Sources: [src/entity.c:16-55](), [distr/flecs.c:208-210](), [include/flecs.h:32-37]()

### Storage vs. Logical Tables

Flecs optimizes memory by distinguishing between **logical tables** and **storage tables**:

```mermaid
graph LR
    subgraph "Logical Tables"
        T1["Table: [Position, Velocity, Tag1]"]
        T2["Table: [Position, Velocity, Tag2]"]
    end
    
    subgraph "Storage Table"
        ST["Storage Table<br/>[Position, Velocity]<br/>(shared by T1 and T2)"]
        PosCol["Position Column"]
        VelCol["Velocity Column"]
        ST --> PosCol
        ST --> VelCol
    end
    
    T1 -.->|"references"| ST
    T2 -.->|"references"| ST
```

- **Tags** (zero-sized components) are stored only in the type, not in columns.
- Multiple tables with different tag combinations share the same storage table.
- The `column_index` in `flecs_table_get_component` [src/entity.c:16-27]() identifies which physical data array corresponds to a component in a specific table.

Sources: [src/entity.c:16-55](), [distr/flecs.c:208-210]()

## Entity and ID Structure

### 64-bit Entity ID Format

Entities use a 64-bit identifier that encodes both identity and generation information:

```mermaid
graph TB
    subgraph "Entity ID: 64 bits"
        Lower["Bits 0-31<br/>Entity Index<br/>(4 billion entities)"]
        Upper["Bits 32-63<br/>Generation Counter<br/>(detects recycled IDs)"]
    end
    
    Lower -.->|"combined into"| EntityID["ecs_entity_t<br/>uint64_t"]
    Upper -.->|"combined into"| EntityID
```

**Entity Lifecycle:**

1. **Creation**: Allocate new ID from entity index using `flecs_new_id` [src/entity.c:66-92]().
2. **Deletion**: Mark as not alive and increment generation via the `ecs_entity_index_t` structure [distr/flecs.c:212-222]().
3. **Recycling**: Reuse ID with new generation counter through `flecs_entity_index_new_id` [distr/flecs.c:289-290]().

The entity index is implemented as a paged structure `ecs_entity_index_t` [distr/flecs.c:212-222]().

Sources: [src/entity.c:66-92](), [distr/flecs.c:202-222](), [include/flecs.h:34-40]()

### Entity Record Lookup

Each entity has an associated `ecs_record_t` that stores its location:

```mermaid
graph LR
    Entity["Entity ID<br/>0x0000000100000042"]
    Index["Entity Index<br/>(paged sparse set)"]
    Record["ecs_record_t<br/>table: 0x...<br/>row: 5"]
    Table["ecs_table_t"]
    
    Entity -->|"lookup"| Index
    Index -->|"returns"| Record
    Record -->|"points to"| Table
```

The `ecs_record_t` stores the table pointer and row index. Row indices also encode flags like `EcsEntityIsTraversable` [src/entity.c:177-177]().

Sources: [src/entity.c:94-116](), [distr/flecs.c:208-210](), [src/world.c:59-59]()

## Table Graph and Traversal

The table graph enables fast component add/remove operations by caching edges between tables.

### Graph Edge Structure

```mermaid
graph TB
    subgraph "Table Graph"
        T_Empty["Root Table<br/>[]"]
        T_A["Table<br/>[Position]"]
        T_AB["Table<br/>[Position, Velocity]"]
        T_AC["Table<br/>[Position, Mass]"]
        T_B["Table<br/>[Velocity]"]
    end
    
    T_Empty -->|"add Position"| T_A
    T_Empty -->|"add Velocity"| T_B
    T_A -->|"add Velocity"| T_AB
    T_A -->|"add Mass"| T_AC
    T_AB -->|"remove Position"| T_B
    T_AC -->|"remove Velocity"| T_A
```

**Edge Caching Mechanism:**

The graph allows Flecs to transition an entity from one table to another efficiently. When `flecs_commit` is called, the system calculates the `dst_table` using the table graph [src/entity.c:161-168]().

**Traversal Optimization:**

- **Non-fragmenting components**: If a component is marked with `EcsIdDontFragment`, it may trigger specific logic during table transitions [src/entity.c:185-197]().
- **Journaling**: Transitions are recorded in the journal for debugging and consistency [src/entity.c:171-172]().

Sources: [src/entity.c:161-208](), [src/bootstrap.c:133-135](), [src/world.c:106-106]()

### Component Add Flow

```mermaid
sequenceDiagram
    participant API as "ecs_add(e, C)"
    participant World as "ecs_world_t"
    participant Record as "ecs_record_t"
    participant Graph as "Table Graph"
    participant SrcTable as "Source Table"
    participant DstTable as "Dest Table"
    
    API->>World: Find entity record
    World->>Record: Lookup entity
    Record-->>World: Current table + row
    
    World->>Graph: Find table with +C
    Graph->>Graph: Check cached edge
    
    alt Edge cached
        Graph-->>World: Return cached table
    else No cache
        Graph->>Graph: Create new table
        Graph->>Graph: Cache edge
        Graph-->>World: Return new table
    end
    
    World->>SrcTable: Remove entity from row
    World->>DstTable: Append entity
    World->>DstTable: Move component data
    World->>Record: Update table+row
```

The `flecs_move_entity` function handles the transition logic, calling `flecs_table_append` on the destination and `flecs_table_delete` on the source [src/entity.c:118-159]().

Sources: [src/entity.c:94-159](), [src/entity.c:161-208]()

## Staging and Command Queue

Flecs uses a **staging system** to enable safe mutations during iteration and from multiple threads.

### Deferred Execution Model

```mermaid
graph TB
    subgraph "World (Read-Only Mode)"
        World["ecs_world_t<br/>flags: EcsWorldReadonly"]
        Table1["Table A"]
        Table2["Table B"]
    end
    
    subgraph "Stage (Thread-Local)"
        Stage["ecs_stage_t"]
        CmdQueue["Command Queue"]
        Cmd1["ecs_add(e1, C)"]
        Cmd2["ecs_set(e2, P, {...})"]
        Cmd3["ecs_delete(e3)"]
    end
    
    subgraph "Merge Phase"
        Merge["flecs_stage_merge()"]
    end
    
    Stage --> CmdQueue
    CmdQueue --> Cmd1
    CmdQueue --> Cmd2
    CmdQueue --> Cmd3
    
    World -.->|"readonly_begin()"| Stage
    Stage -->|"readonly_end()"| Merge
    Merge -->|"apply commands"| World
```

**Command Queue Structure:**

Stages contain command stacks and local allocators. The `ecs_stage_t` structure [src/stage.c:89-118]() holds these resources. Commands are flushed to the world during `flecs_stage_merge` [src/stage.c:20-64]().

**Deferred Operations:**

When the world is in readonly mode (e.g., during system execution), operations are deferred. `flecs_defer_end` is called to process these operations [src/stage.c:41-41]().

Sources: [src/stage.c:1-16](), [src/stage.c:20-64](), [src/stage.c:89-118]()

### Multi-threading Support

Each thread gets its own stage to enable lock-free parallel execution:

```mermaid
graph TB
    subgraph "Main Thread"
        World["ecs_world_t"]
        Stage0["Stage 0<br/>(main)"]
    end
    
    subgraph "Worker Threads"
        Thread1["Thread 1"]
        Stage1["Stage 1"]
        
        Thread2["Thread 2"]
        Stage2["Stage 2"]
        
        Thread3["Thread 3"]
        Stage3["Stage 3"]
    end
    
    World --> Stage0
    World --> Stage1
    World --> Stage2
    World --> Stage3
    
    Thread1 --> Stage1
    Thread2 --> Stage2
    Thread3 --> Stage3
    
    Stage1 -.->|"merge"| World
    Stage2 -.->|"merge"| World
    Stage3 -.->|"merge"| World
```

Stage management is handled by `ecs_set_stage_count` [src/stage.c:197-233](), which creates the necessary `ecs_stage_t` instances. Each stage has its own `ecs_allocator_t` [src/stage.c:100-100]() and command buffers to prevent contention.

Sources: [src/stage.c:197-233](), [src/stage.c:89-118](), [src/stage.c:158-172]()

## Component Index

The component index provides fast lookup of all tables containing a specific component.

### Component Record Structure

```mermaid
graph TB
    subgraph "Component Records"
        CR_Pos["Component Record<br/>ID: Position"]
        CR_Vel["Component Record<br/>ID: Velocity"]
        CR_Mass["Component Record<br/>ID: Mass"]
    end
    
    subgraph "Table Cache"
        Cache_Pos["Table Cache<br/>(for Position)"]
        TR1["Table Record<br/>table: T1, column: 0"]
        TR2["Table Record<br/>table: T2, column: 0"]
        TR3["Table Record<br/>table: T3, column: 0"]
    end
    
    subgraph "Tables"
        T1["Table [Pos, Vel]"]
        T2["Table [Pos, Mass]"]
        T3["Table [Pos]"]
    end
    
    CR_Pos --> Cache_Pos
    Cache_Pos --> TR1
    Cache_Pos --> TR2
    Cache_Pos --> TR3
    
    TR1 --> T1
    TR2 --> T2
    TR3 --> T3
```

**Component Record Management:**

Component metadata is stored in `ecs_component_record_t`. This structure tracks flags such as `EcsIdSparse` or `EcsIdDontFragment` [src/bootstrap.c:127-135](). The function `flecs_get_component` [src/entity.c:57-64]() uses these records to resolve component data pointers within tables.

Sources: [src/entity.c:29-64](), [src/bootstrap.c:119-145](), [src/observer.c:82-85]()

## Modular Design

Flecs uses a **core + addons** architecture where the minimal ECS core can be extended with optional modules.

### Core vs. Addons

```mermaid
graph TB
    subgraph "Minimal Core"
        World["World Management"]
        Entity["Entity/Component API"]
        Table["Archetype Storage"]
        Query["Query Engine"]
        Stage["Staging System"]
    end
    
    subgraph "Optional Addons"
        System["Systems<br/>FLECS_SYSTEM"]
        Pipeline["Pipeline<br/>FLECS_PIPELINE"]
        Observer["Observers<br/>Built-in"]
        Meta["Reflection<br/>FLECS_META"]
        Script["Flecs Script<br/>FLECS_SCRIPT"]
        REST["REST API<br/>FLECS_REST"]
        Stats["Statistics<br/>FLECS_STATS"]
        Module["Modules<br/>FLECS_MODULE"]
    end
    
    System --> Query
    System --> Pipeline
    Observer --> World
    Meta --> Entity
    Script --> Meta
    REST --> Meta
    Stats --> Query
    Module --> World
```

**Compilation Flags:**

Addons are controlled via compile-time flags in `flecs.h` [include/flecs.h:193-210](). If `FLECS_CUSTOM_BUILD` is defined, only explicitly selected addons are included.

**Addon Categories:**

| Category | Addons | Purpose |
|----------|--------|---------|
| **Execution** | System, Pipeline, Timer | Scheduled execution of logic |
| **Reactivity** | Observer | Event-driven programming [src/observer.c:1-9]() |
| **Reflection** | Meta, JSON, Script | Runtime type information and data interchange |
| **Organization** | Module | Code organization and reusability |

Sources: [include/flecs.h:193-210](), [src/observer.c:1-9](), [src/bootstrap.c:1-17]()

### Bootstrap and Initialization

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Init as "ecs_init()"
    participant Bootstrap as "Bootstrap"
    participant Addons as "Addon Init"
    participant Ready as "World Ready"
    
    App->>Init: Create world
    Init->>Bootstrap: Initialize core entities
    
    Bootstrap->>Bootstrap: Create EcsComponent
    Bootstrap->>Bootstrap: Create EcsIdentifier
    Bootstrap->>Bootstrap: Create builtin relationships
    Bootstrap->>Bootstrap: Register hooks/observers
    
    Bootstrap->>Addons: Load enabled addons
    
    Addons->>Addons: Initialize System addon
    Addons->>Addons: Initialize Pipeline addon
    Addons->>Addons: Initialize Meta addon
    Addons->>Addons: Initialize other addons
    
    Addons->>Ready: World initialized
    Ready-->>App: Return world
```

The bootstrap sequence [src/bootstrap.c:1-17]() initializes core entities like `EcsComponent` [src/world.c:16-16]() and `EcsIdentifier` [src/world.c:17-17](). It also sets up lifecycle hooks for `EcsIdentifier` [src/bootstrap.c:22-47]() and `EcsPoly` [src/bootstrap.c:52-75]().

Sources: [src/bootstrap.c:1-75](), [src/world.c:16-117](), [src/stage.c:89-118]()

## Summary

The Flecs architecture centers on these key design principles:

1. **Archetype Storage**: Entities grouped by component composition in cache-friendly tables.
2. **Graph-based Traversal**: Cached edges between tables for O(1) component add/remove.
3. **Deferred Execution**: Command queues in `ecs_stage_t` enable safe mutation during iteration.
4. **Component Indexing**: Fast lookup of tables containing specific components via `ecs_component_record_t`.
5. **Modular Design**: Minimal core extended by optional addons using compile-time defines.

Sources: [src/entity.c:1-8](), [src/stage.c:1-16](), [src/bootstrap.c:1-17](), [include/flecs.h:1-97]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .bazelignore
- .bazelrc
- .github/workflows/ci.yml
- .github/workflows/pages.yml
- .gitignore
- BUILD
- CMakeLists.txt
- CMakePresets.json
- MODULE.bazel
- README.md
- WORKSPACE
- WORKSPACE.bzlmod
- cmake/target_default_compile_functions.cmake
- cmake/target_default_compile_options.cmake
- cmake/target_default_compile_warnings.cmake
- docs/BuildingFlecs.md
- docs/Docs.md
- docs/cfg/Doxyfile
- examples/BUILD.bazel
- examples/build/bazel/.bazelrc
- examples/build/bazel/MODULE.bazel
- examples/build/bazel/README.md
- examples/build/bazel/example/BUILD
- examples/build/cmake/CMakeLists.txt
- examples/c/CMakeLists.txt
- examples/cpp/.bazelrc
- examples/cpp/CMakeLists.txt
- examples/cpp/hello_world/project.json
- examples/cpp/reflection/ser_std_optional/BUILD
- include/flecs/addons/cpp/mixins/app/mixin.inl
- include/flecs/bake_config.h
- include/flecs/private/addons.h
- meson.build
- project.json
- test/BUILD
- test/CMakeLists.txt
- test/collections/include/collections/bake_config.h

</details>



This page covers the various methods for integrating Flecs into your project, supported build systems, platform-specific requirements, and build configuration options. For API usage and programming concepts, see the core documentation pages (e.g., [Core ECS System](#2)).

## Integration Methods

Flecs provides multiple integration approaches depending on project requirements and build complexity:

### Amalgamated Distribution Files

The simplest integration method uses the pre-built amalgamated files `distr/flecs.c` and `distr/flecs.h`. These single-file distributions contain the entire Flecs codebase and all addons.

```mermaid
graph LR
    DistFiles["distr/flecs.c<br/>distr/flecs.h"]
    UserC["User C Code"]
    UserCpp["User C++ Code"]
    Compiler["Compiler"]
    Linker["Linker"]
    Binary["Executable/Library"]
    
    DistFiles --> Compiler
    UserC --> Compiler
    UserCpp --> Compiler
    Compiler --> Linker
    Linker --> Binary
```

**Build Requirements:**
- C files must be compiled with a C compiler (`gcc`/`clang` not `g++`/`clang++`) [docs/BuildingFlecs.md:37-37]().
- C standard: `-std=gnu99` (ensures time and socket functions compile correctly) [docs/BuildingFlecs.md:41-41]().
- C++ files: `-std=c++17` or higher [docs/BuildingFlecs.md:43-43]().
- Windows non-MSVC: Add `-lws2_32 -ldbghelp` to linker [docs/BuildingFlecs.md:39-39]().

**Static vs. Shared Library:**
- **Static (default):** Amalgamated headers define `flecs_STATIC` by default [include/flecs/bake_config.h:24-36]().
- **Shared:** Remove the `flecs_STATIC` define from the top of `flecs.h` and compile `flecs.c` with `-Dflecs_EXPORTS` to export symbols [docs/BuildingFlecs.md:153-159]().

Sources: [docs/BuildingFlecs.md:34-147](), [include/flecs/bake_config.h:24-36]()

### Build From Source

Building from the source tree (`src/` and `include/` directories) enables modification of Flecs internals and custom addon configurations.

```mermaid
graph TB
    SrcDir["src/ directory<br/>(Core + Addons)"]
    IncDir["include/flecs/ directory<br/>(Public Headers)"]
    BuildSystem["Build System<br/>(CMake/Meson/Bake)"]
    Output["Library Artifacts<br/>(Static/Dynamic)"]
    
    SrcDir --> BuildSystem
    IncDir --> BuildSystem
    BuildSystem --> Output
```

To regenerate amalgamated distribution files after modifying source:
1. Run `bake` in the repository root [docs/BuildingFlecs.md:172-172]().
2. The `project.json` file defines the amalgamation rules, including prefixing and disabling specific flags for the `flecs_no_addons` variant [project.json:7-46]().

Sources: [docs/BuildingFlecs.md:168-178](), [project.json:7-46]()

## Build Systems

### CMake Configuration

CMake is the primary build system for Flecs integration. It supports building both static and shared libraries simultaneously.

**Basic Build:**
```bash
cmake -S . -B cmake_build
cmake --build cmake_build
```

**CMake Options:**
| Option | Description | Default |
|--------|-------------|---------|
| `FLECS_STATIC` | Build static flecs lib | ON [CMakeLists.txt:6]() |
| `FLECS_SHARED` | Build shared flecs lib | ON [CMakeLists.txt:7]() |
| `FLECS_PIC` | Compile with Position Independent Code | ON [CMakeLists.txt:8]() |
| `FLECS_TESTS` | Build flecs tests | OFF [CMakeLists.txt:9]() |
| `FLECS_STRICT` | Stricter warning options and Werror | OFF [cmake/target_default_compile_options.cmake:7]() |

Sources: [CMakeLists.txt:1-104](), [cmake/target_default_compile_options.cmake:1-28]()

### Meson Configuration

Meson provides a modern build alternative. The [meson.build]() file handles platform-specific dependencies, such as linking `ws2_32` and `dbgHelp` on Windows [meson.build:17-20]().

**Basic Build:**
```bash
meson setup build
meson compile -C build
```

Sources: [meson.build:1-203]()

### Bake Build System

Bake is Flecs' native build system. It is used to generate the amalgamated files and manage the modular addon system.

**Usage:**
- `bake setup`: Configures the bake environment [docs/BuildingFlecs.md:183-183]().
- `bake --strict`: Enables strict warning checks during build [.github/workflows/ci.yml:43-43]().

Sources: [.github/workflows/ci.yml:35-62](), [docs/BuildingFlecs.md:179-185]()

## Platform Dependencies

Different platforms require specific system libraries for core Flecs functionality and addons.

| Platform | Library | Used By | Purpose |
|----------|---------|---------|---------|
| **Windows** | `dbghelp` | Core | Logging stack traces [docs/BuildingFlecs.md:13]() |
| **Windows** | `ws2_32` | HTTP Addon | Explorer connectivity [docs/BuildingFlecs.md:14]() |
| **Linux** | `rt` | Core | Time functions [docs/BuildingFlecs.md:21]() |
| **Linux** | `pthread` | OS_API | Threading functions [docs/BuildingFlecs.md:22]() |
| **Linux** | `m` | Core | Math functions [docs/BuildingFlecs.md:23]() |

Sources: [docs/BuildingFlecs.md:4-32](), [meson.build:17-20](), [project.json:60-76]()

## Custom Builds and Addon Configuration

Flecs is highly modular. Addons are included via `include/flecs/private/addons.h` and can be toggled using preprocessor defines [include/flecs/private/addons.h:1-193]().

### Addon Dependency Graph
Addons often have internal dependencies. For example, the `REST` addon requires `HTTP` and `JSON`.

```mermaid
graph TD
    subgraph "Addon Definitions"
        FLECS_REST["FLECS_REST"]
        FLECS_HTTP["FLECS_HTTP"]
        FLECS_JSON["FLECS_JSON"]
        FLECS_SYSTEM["FLECS_SYSTEM"]
        FLECS_PIPELINE["FLECS_PIPELINE"]
        FLECS_META["FLECS_META"]
        FLECS_SCRIPT["FLECS_SCRIPT"]
    end

    FLECS_REST --> FLECS_HTTP [include/flecs/private/addons.h:57-62]()
    FLECS_REST --> FLECS_JSON [include/flecs/private/addons.h:106-111]()
    FLECS_PIPELINE --> FLECS_SYSTEM [include/flecs/private/addons.h:71-83]()
    FLECS_SCRIPT --> FLECS_META [include/flecs/private/addons.h:146-165]()
```

**Minimal Build:**
The `flecs_no_addons` distribution variant disables a comprehensive list of features, including `FLECS_SYSTEM`, `FLECS_PIPELINE`, `FLECS_META`, and `FLECS_SCRIPT` [project.json:11-45]().

Sources: [include/flecs/private/addons.h:1-193](), [project.json:11-45]()

## Continuous Integration Pipeline

Flecs uses GitHub Actions for extensive cross-platform validation.

**CI Scope:**
- **Compilers:** GCC (9-14), Clang (14-18), MSVC, and MinGW [.github/workflows/ci.yml:153-165]().
- **Platforms:** Ubuntu, macOS, Windows [.github/workflows/ci.yml:27-64]().
- **Build Systems:** Bake, CMake, and Meson [.github/workflows/ci.yml:122-145]().
- **Sanitizers:** ASAN/UBSAN validation for memory safety [.github/workflows/ci.yml:994-1020]().

Sources: [.github/workflows/ci.yml:1-1234]()

## Command Line Build Examples

### Windows (MSVC)
```bash
cl /nologo /c my_project.c /Fo:my_project.obj
cl /nologo /c flecs.c /Fo:flecs.obj
cl /nologo my_project.obj flecs.obj dbghelp.lib ws2_32.lib /Fe:my_project.exe
```
Sources: [docs/BuildingFlecs.md:67-71]()

### Linux (GCC)
```bash
gcc my_project.c -std=gnu99 -c -o my_project.o
gcc flecs.c -std=gnu99 -c -o flecs.o
gcc my_project.o flecs.o -lrt -lpthread -lm -o my_project
```
Sources: [docs/BuildingFlecs.md:84-88]()

## Source File Organization

The internal architecture is reflected in the directory structure, which Meson and CMake use to collect sources.

```mermaid
graph TD
    subgraph "src/ Implementation"
        DS["datastructures/<br/>(vec.c, map.c, sparse.c)"]
        ST["storage/<br/>(table.c, entity_index.c)"]
        QU["query/<br/>(compiler.c, engine/eval.c)"]
        AD["addons/<br/>(system.c, meta.c, script.c)"]
    end

    DS --- ST [meson.build:114-132]()
    ST --- QU [meson.build:133-157]()
    QU --- AD [meson.build:23-113]()
```

Sources: [meson.build:22-177]()

---

# Page: Core ECS System

# Core ECS System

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



## Purpose and Scope

The Core ECS System provides the fundamental Entity Component System implementation in Flecs. This includes entity management, archetype-based component storage, deferred command execution, and component indexing. These features form the foundation upon which all other Flecs functionality is built.

For details on specific subsystems, see the following child pages:
*   [World Management](#2.1) — Management of `ecs_world_t` and global configuration.
*   [Entities and Components](#2.2) — Entity lifecycle and component modification.
*   [Tables and Archetypes](#2.3) — The SoA storage model and table graph.
*   [Staging and Deferred Operations](#2.4) — Command buffers and thread safety.
*   [Component Index and Monitoring](#2.5) — Component records and change tracking.
*   [Memory Management](#2.6) — Internal allocation strategies and block allocators.

## Core Data Structures

The Core ECS System is built around several key data structures that work together to provide efficient entity-component storage and manipulation.

```mermaid
graph TB
    World["ecs_world_t<br/>World Container"]
    EntityIndex["ecs_entity_index_t<br/>Entity Lookup"]
    Record["ecs_record_t<br/>Entity Metadata"]
    Table["ecs_table_t<br/>Archetype Storage"]
    ComponentRecord["ecs_component_record_t<br/>Component Index"]
    Stage["ecs_stage_t<br/>Command Buffer"]
    
    World --> EntityIndex
    World --> Stage
    EntityIndex --> Record
    Record --> Table
    ComponentRecord --> Table
    Stage --> World
    
    World -.->|"contains many"| Table
    World -.->|"indexes"| ComponentRecord
```

**Entity-Table Relationship**

Sources: [src/entity.c:1-8]()

### ecs_world_t
The world is the top-level container that holds all ECS data. It is initialized via `ecs_init()` and cleaned up via `ecs_fini()`. It contains the entity index, table storage, and component records.

Sources: [src/world.c:1-4](), [include/flecs.h:34-41]()

### ecs_entity_t
Entities are represented as 64-bit identifiers. The lower bits contain the unique entity ID, while the upper bits are used for generation counting and ID flags such as `ECS_PAIR` [src/world.c:10-14]().

Sources: [src/world.c:10-14](), [include/flecs.h:34-41]()

### ecs_record_t
Each entity has a record that stores its current table and row position. This enables O(1) entity lookups. Records are stored in the entity index [distr/flecs.c:208-212]().

Sources: [distr/flecs.c:208-212]()

### ecs_table_t
Tables implement the archetype storage pattern, grouping entities with identical component sets. Component data is stored in columnar arrays (`ecs_column_t`) for cache efficiency [src/entity.c:22-27]().

Sources: [src/entity.c:16-27]()

### ecs_stage_t
Stages provide thread-local command buffers for deferred operations. Each stage has its own allocator and command stack to ensure thread safety during the parallel execution of systems [src/stage.c:89-118]().

Sources: [src/stage.c:1-16](), [src/stage.c:89-118]()

## Entity Lifecycle

Entities in Flecs follow a well-defined lifecycle from creation through modification to deletion.

```mermaid
stateDiagram-v2
    [*] --> Allocated: flecs_new_id()
    Allocated --> InTable: flecs_new_entity()
    InTable --> InTable: flecs_move_entity()
    InTable --> Deleted: ecs_delete()
    Deleted --> [*]
    
    note right of Allocated
        ID generated by
        flecs_entities_new_id()
    end note
    
    note right of InTable
        Stored in ecs_table_t
        Row indexed in ecs_record_t
    end note
```

**Entity State Transitions**

Sources: [src/entity.c:66-92](), [src/entity.c:94-116]()

### Entity Creation
Entity creation involves allocating a unique ID via `flecs_new_id()` [src/entity.c:66-92](). The entity is then appended to a table using `flecs_table_append()`, and its position is tracked in the entity record [src/entity.c:94-116]().

Sources: [src/entity.c:66-92](), [src/entity.c:94-116]()

### Component Operations
Adding or removing components triggers table transitions. The system moves the entity from a source table to a destination table using `flecs_move_entity()`, which handles data migration and invokes lifecycle actions [src/entity.c:118-159]().

Sources: [src/entity.c:118-159](), [src/entity.c:161-209]()

## Archetype Storage Model

Flecs uses an archetype-based storage model where entities with identical component sets are stored together in tables.

```mermaid
graph TB
    subgraph "Table [Position, Velocity]"
        Entities1["Entity IDs<br/>[e1, e2, e3]"]
        PosColumn["Position Column<br/>[x1, x2, x3]"]
        VelColumn["Velocity Column<br/>[v1, v2, v3]"]
    end
    
    subgraph "Table [Position]"
        Entities2["Entity IDs<br/>[e4, e5]"]
        PosColumn2["Position Column<br/>[x4, x5]"]
    end
    
    Record1["ecs_record_t (e1)<br/>table=[Pos,Vel], row=0"]
    Record4["ecs_record_t (e4)<br/>table=[Pos], row=0"]
    
    Record1 --> Entities1
    Record4 --> Entities2
```

**Archetype Table Layout**

Sources: [src/entity.c:16-27](), [src/entity.c:29-55]()

### Columnar Storage
Component data is stored in SoA (Structure of Arrays) format. The function `flecs_table_get_component` retrieves a specific component pointer for an entity by accessing the correct column and row index [src/entity.c:16-27]().

Sources: [src/entity.c:16-27]()

## Command Queue and Staging

Flecs uses a command queue system to enable deferred mutations and thread-safe operations.

```mermaid
sequenceDiagram
    participant App as Application
    participant Stage as ecs_stage_t
    participant World as ecs_world_t
    
    App->>Stage: ecs_add_id(e, C)
    Note over Stage: Enqueue command
    
    App->>World: ecs_progress()
    World->>Stage: flecs_stage_merge()
    Note over Stage: Process commands
    Stage->>World: Apply mutations
    World-->>App: Sync Complete
```

**Deferred Command Flow**

Sources: [src/stage.c:20-64](), [src/stage.c:174-183]()

### Staging Logic
When the world is in a readonly state (e.g., during system execution), operations are stored in `ecs_stage_t`. These stages are later merged into the world via `flecs_stage_merge()`, which ensures all mutations are applied in a deterministic order [src/stage.c:20-64]().

Sources: [src/stage.c:20-64](), [src/stage.c:1-16]()

## Component Index and Monitoring

The component index tracks which tables contain which components, enabling efficient query matching and event propagation.

### Component Records
`ecs_component_record_t` stores metadata for a component, including its `type_info` and flags such as `EcsIdSparse` or `EcsIdDontFragment` [src/bootstrap.c:119-145](). These records are used by the observer system to trigger events like `EcsOnAdd` or `EcsOnSet` [src/observer.c:54-135]().

Sources: [src/bootstrap.c:119-145](), [src/observer.c:54-135]()

### Observers
Observers react to component changes. When a component is added, `flecs_register_observer_for_event_and_id` ensures the observer is notified for the specific event and entity [src/observer.c:170-201]().

Sources: [src/observer.c:1-9](), [src/observer.c:170-201]()

## Bootstrap Process

Before the ECS storage can be used, core entities in the `flecs.core` namespace must be initialized.

### Self-Hosted Initialization
The bootstrap process initializes fundamental components like `EcsIdentifier` and `EcsPoly` [src/bootstrap.c:22-75](). It uses lower-level APIs to set up the data structures before regular ECS operations are available [src/bootstrap.c:1-17]().

Sources: [src/bootstrap.c:1-17](), [src/bootstrap.c:22-75]()

## Memory Management

Flecs utilizes specialized allocators for different lifecycle requirements.

### Allocator Types
*   **Stage Allocator**: Used for temporary, thread-local allocations during a frame [src/stage.c:99-100]().
*   **Block Allocator**: Used for command entries and query implementations to minimize fragmentation [src/stage.c:101-106]().
*   **Stack Allocator**: Used for iterator memory [src/stage.c:99]().

Sources: [src/stage.c:89-118](), [src/stage.c:158-172]()

---

# Page: World Management

# World Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs.h
- src/bootstrap.c
- src/entity.c
- src/poly.c
- src/poly.h
- src/stage.c
- src/storage/entity_index.c
- src/storage/entity_index.h
- src/world.c
- test/core/src/World.c
- test/cpp/src/World.cpp

</details>



This page documents the `ecs_world_t` structure and its associated lifecycle, configuration, and state management operations. The world is the top-level container for all ECS data including entities, components, tables, queries, systems, and observers.

## Overview

The `ecs_world_t` type represents an isolated ECS instance. Applications typically create a single world, though multiple worlds are supported for scenarios like unit testing or running independent simulations. Worlds are isolated from each other with separate entity storage, component registrations, and systems.

**Key Responsibilities:**
- Entity and component storage allocation and management.
- Query and system registration.
- Frame progression and time management.
- Multithreading coordination via readonly mode and staging.
- Component monitor tracking for query invalidation.

Sources: [include/flecs.h:403-425](), [src/world.c:537-557]()

## World Lifecycle

### Creation and Initialization

```mermaid
graph TB
    AppStart["Application Start"]
    EcsInit["ecs_init()"]
    Bootstrap["flecs_bootstrap()"]
    InitStore["flecs_init_store()"]
    InitEntities["flecs_entities_init()"]
    InitTables["Initialize table sparse set"]
    InitMonitors["Initialize component monitors"]
    WorldReady["World Ready"]
    
    AppStart --> EcsInit
    EcsInit --> Bootstrap
    Bootstrap --> InitStore
    InitStore --> InitEntities
    InitStore --> InitTables
    InitStore --> InitMonitors
    Bootstrap --> WorldReady
```

The world initialization sequence consists of:

1.  **Memory Allocation**: `ecs_init()` allocates the `ecs_world_t` structure [src/world.c:537-557]().
2.  **Storage Initialization**: `flecs_init_store()` sets up entity index, table storage, and component monitors [src/world.c:537-557]().
3.  **Bootstrap**: `flecs_bootstrap()` registers builtin components and entities like `EcsComponent`, `EcsIdentifier`, `EcsChildOf`, and `EcsIsA` [src/bootstrap.c:1-17]().
4.  **Stage Creation**: At least one default stage (stage 0) is created for deferred operations [src/stage.c:203-205]().

Sources: [src/world.c:537-557](), [src/bootstrap.c:1-17](), [src/stage.c:203-205]()

### Configuration

World configuration should occur immediately after creation and before entities are created:

| Configuration | Function | Description |
| :--- | :--- | :--- |
| Stage Count | `ecs_set_stage_count()` | Number of stages for multithreading [src/stage.c:197-236]() |
| Target FPS | `ecs_set_target_fps()` | Frame rate limiting |
| Entity Range | `ecs_entity_range_set()` | Min/max entity id constraints [test/core/src/World.c:112-113]() |
| Context | `ecs_set_ctx()` | Set user-defined global context [test/core/src/World.c:35]() |

**World Flags** (set during initialization or progression):
- `EcsWorldInit`: World is being initialized [src/bootstrap.c:85-87]().
- `EcsWorldFini`: World is being finalized [src/bootstrap.c:85-87]().
- `EcsWorldReadonly`: World is in readonly mode [src/entity.c:170]().
- `EcsWorldMeasureFrameTime`: Track frame time statistics [src/stage.c:26-27]().

Sources: [src/stage.c:197-236](), [src/entity.c:170](), [src/stage.c:26-27](), [test/core/src/World.c:35]()

### Destruction and Cleanup

```mermaid
graph TB
    FinI["ecs_fini()"]
    FiniWorld["flecs_fini_world()"]
    FiniRoots["flecs_fini_roots()"]
    DeletePairTargets["Delete entities used as pair targets"]
    DeleteRemaining["Delete remaining entities"]
    CleanTables["flecs_clean_tables()"]
    FiniStore["flecs_fini_store()"]
    FreeWorld["Free world memory"]
    
    FinI --> FiniWorld
    FiniWorld --> FiniRoots
    FiniRoots --> DeletePairTargets
    DeletePairTargets --> DeleteRemaining
    FiniRoots --> CleanTables
    CleanTables --> FiniStore
    FiniStore --> FreeWorld
```

The world finalization process ensures proper cleanup order, deleting entities and freeing internal storage like the `ecs_entity_index_t` [src/storage/entity_index.c:44-58]().

Sources: [src/world.c:585-657](), [src/storage/entity_index.c:44-58]()

## World Progression

### Frame Advancement

The `ecs_progress()` function advances the world by one frame, executing all systems in the active pipeline.

```mermaid
graph TB
    Progress["ecs_progress(delta_time)"]
    ReadonlyBegin["ecs_readonly_begin()"]
    RunPipeline["ecs_run_pipeline()"]
    ReadonlyEnd["ecs_readonly_end()"]
    Merge["flecs_stage_merge()"]
    
    Progress --> ReadonlyBegin
    ReadonlyBegin --> RunPipeline
    RunPipeline --> ReadonlyEnd
    ReadonlyEnd --> Merge
```

**Delta Time Management:**
- If `delta_time` is 0, the actual elapsed time since last frame is measured [test/core/src/World.c:40]().
- If `delta_time` > 0, it is used as-is for deterministic simulation [test/core/src/World.c:80]().

**Frame Statistics** (stored in `world->info`):
- `merge_time_total`: Cumulative time spent merging stages [src/stage.c:53]().
- `merge_count_total`: Total number of merge operations [src/stage.c:56]().

Sources: [src/stage.c:20-64](), [test/core/src/World.c:40-80]()

## Readonly Mode and Staging

### Readonly Mode Mechanics

Readonly mode prevents direct structural changes to the world storage during system execution or multithreaded iteration. Structural operations (add/remove/set) are deferred to stage command queues.

```mermaid
graph TB
    subgraph "Normal Mode"
        NormalOps["Direct operations<br/>ecs_add, ecs_remove, ecs_set"]
        ImmediateExec["Immediate execution"]
        NormalOps --> ImmediateExec
    end
    
    subgraph "Readonly Mode"
        ReadonlyOps["Operations in readonly mode"]
        QueueCmd["Queue command in stage"]
        DeferEnd["Readonly end / Merge"]
        ExecuteCmd["Execute deferred commands"]
        
        ReadonlyOps --> QueueCmd
        QueueCmd --> DeferEnd
        DeferEnd --> ExecuteCmd
    end
```

Sources: [src/entity.c:170](), [src/stage.c:4-16](), [src/stage.c:37-50]()

### Stage Architecture

A stage (`ecs_stage_t`) is an object used to temporarily store mutations while the world is in readonly mode [src/stage.c:5-9]().

```mermaid
graph TB
    World["ecs_world_t"]
    Stage0["stages[0]<br/>Default Stage"]
    StageN["stages[n]<br/>Thread N Stage"]
    
    CmdStack0["cmd_stack[2]<br/>Command Buffers"]
    Allocator0["allocator<br/>Stage-local memory"]
    
    World --> Stage0
    World --> StageN
    
    Stage0 --> CmdStack0
    Stage0 --> Allocator0
```

**Stage Components:**
- **Command Stacks**: Two buffers (`cmd_stack[0]` and `cmd_stack[1]`) for command batching [src/stage.c:112-117]().
- **Stage Allocator**: Thread-local memory allocation to avoid contention [src/stage.c:100]().
- **Poly System**: Stages are poly objects with the `ecs_stage_t_magic` type identifier [src/poly.c:33-38]().

Sources: [src/stage.c:1-16](), [src/stage.c:89-118](), [src/poly.c:33-38]()

### Poly Reference Counting

Flecs uses a "poly" system to generalize common functionality across API objects like worlds, stages, and queries [src/poly.c:5-13]().

| Function | Role |
| :--- | :--- |
| `flecs_poly_init` | Initializes a poly header with type magic and mixins [src/poly.c:74-90]() |
| `flecs_poly_claim` | Increments the reference count (thread-safe if threading enabled) [src/poly.c:107-119]() |
| `flecs_poly_release` | Decrements the reference count [src/poly.c:121-133]() |
| `flecs_poly_assert` | Validates that a pointer is of the expected poly type [src/poly.h:97-103]() |

The `EcsPoly` component allows binding these API objects to entities for easy querying [src/poly.c:145-172]().

Sources: [src/poly.c:1-13](), [src/poly.c:74-133](), [src/poly.c:145-172](), [src/poly.h:97-103]()

## Multithreading

### Thread Safety Model

1.  **World Access**: Only one thread may have mutable world access at a time.
2.  **Stage Isolation**: Each thread has its own stage, allowing mutations without locking the administration [src/stage.c:14-16]().
3.  **Merge Point**: Stages are merged during sync points or at the end of `ecs_progress()` [src/stage.c:44-50]().

```mermaid
sequenceDiagram
    participant App as Worker Thread
    participant Stage as ecs_stage_t
    participant World as ecs_world_t
    
    App->>Stage: ecs_add(e, Position)
    Stage->>Stage: Enqueue Command
    App->>World: flecs_stage_merge()
    World->>Stage: Process Queue
    Stage->>World: flecs_commit()
```

Sources: [src/stage.c:1-16](), [src/stage.c:44-50](), [src/entity.c:161-168]()

## Component Monitors

Component monitors track changes to components to invalidate query caches. When a structural change occurs, the monitor is marked dirty, triggering query rematches during the next merge phase.

Sources: [src/world.c:383-498]()

---

# Page: Entities and Components

# Entities and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ComponentTraits.md
- docs/EntitiesComponents.md
- docs/PrefabsManual.md
- include/flecs.h
- src/bootstrap.c
- src/component_actions.c
- src/component_actions.h
- src/entity.c
- src/stage.c
- src/type_info.c
- src/world.c
- test/core/src/ComponentLifecycle.c
- test/cpp/src/ComponentLifecycle.cpp

</details>



## Purpose and Scope

This page documents the core concepts of entities and components in Flecs, including entity lifecycle management, component registration and manipulation, and the fundamental relationship between entities and their components. For information about the underlying archetype storage model, see [Tables and Archetypes](#2.3). For details about deferred component operations and command queues, see [Staging and Deferred Operations](#2.4).

## Entity Fundamentals

### Entity IDs

An entity in Flecs is represented by a 64-bit identifier (`ecs_entity_t`). The entity ID contains two parts:
- **Lower 32 bits**: Unique entity identifier (the "id").
- **Upper 32 bits**: Generation counter for detecting entity recycling (the "version").

When an entity is deleted, its ID becomes available for reuse. The generation counter is incremented to ensure that old entity handles can be distinguished from recycled ones. This allows the framework to detect when an application is using a stale entity handle.

```c
typedef uint64_t ecs_entity_t;
```

**Sources:** [include/flecs.h:14-15](), [docs/EntitiesComponents.md:11-17]()

### Entity Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Created: ecs_new_id()
    Created --> InRootTable: flecs_table_append(root)
    InRootTable --> InArchetypeTable: ecs_add_id() / ecs_set_id()
    InArchetypeTable --> InArchetypeTable: flecs_commit()
    InArchetypeTable --> Deleted: ecs_delete()
    Deleted --> [*]
    
    note right of Created
        Entity ID allocated via 
        flecs_entities_new_id()
    end note
    
    note right of InRootTable
        Entity in world->store.root
        (no components)
    end note
    
    note right of InArchetypeTable
        Entity in table matching
        its component set (Archetype)
    end note
```

**Sources:** [src/entity.c:66-92](), [src/entity.c:94-116](), [src/entity.c:161-232](), [docs/EntitiesComponents.md:60-98]()

Entities transition through the following states:

1. **Created**: Entity ID is allocated via `flecs_new_id()`, which calls `flecs_entities_new_id()` to obtain a unique ID from the entity index. [src/entity.c:66-92]()
2. **In Root Table**: Initial structural placement via `flecs_new_entity()` sets the record table to `world->store.root`. [src/entity.c:104-105]()
3. **In Archetype Table**: As components are added/removed, the entity moves between tables via `flecs_commit()`, which invokes `flecs_move_entity()`. [src/entity.c:118-159]()
4. **Deleted**: Entity is removed from storage via `ecs_delete()`, which clears components and recycles the ID. [docs/EntitiesComponents.md:60-98]()

### Entity Records

Each entity is tracked by an `ecs_record_t` structure stored in the entity index. This record maintains the mapping between the global ID and the specific storage location:

- **table**: Pointer to the current table (`ecs_table_t*`).
- **row**: Packed integer containing the row index and flags.
- **dense**: Index in the dense entity array (for entity index implementation).

The row field uses a packed format where the upper bits store entity flags like `EcsEntityIsTraversable`.

```c
typedef struct ecs_record_t {
    ecs_table_t *table;  
    uint32_t row;        
    int32_t dense;       
} ecs_record_t;
```

**Sources:** [src/entity.c:104-108](), [src/entity.c:176-177](), [src/entity.c:234-237]()

### Entity Names and Lookup

Entities can optionally have names assigned via the `EcsIdentifier` component with the `EcsName` tag. Flecs uses lifecycle hooks (`ECS_COPY`, `ECS_MOVE`, `ECS_DTOR`) on `EcsIdentifier` to manage the underlying string memory and ensure the name index stays in sync.

**Sources:** [src/bootstrap.c:21-48](), [src/world.c:69-71]()

## Components

### Component Registration

Components are entities that have the `EcsComponent` component attached. This builtin component stores the memory requirements for the type:

```c
typedef struct EcsComponent {
    ecs_size_t size;       
    ecs_size_t alignment;  
} EcsComponent;
```

In the C API, registration is typically performed via the `ECS_COMPONENT` macro, which creates the entity and sets the `EcsComponent` data. [src/world.c:16-17]().

**Sources:** [include/flecs.h:469-487](), [src/world.c:16-17]()

### Component Type Information

The `ecs_type_info_t` structure contains metadata and lifecycle hooks for a component. This is used by the storage engine to correctly construct, destruct, copy, and move component data when entities change tables.

```c
typedef struct ecs_type_info_t {
    ecs_size_t size;           
    ecs_size_t alignment;      
    ecs_type_hooks_t hooks;    
    ecs_entity_t component;    
    const char *name;          
} ecs_type_info_t;
```

**Sources:** [src/type_info.c:19-41](), [include/flecs.h:484-487]()

### Component Lifecycle Hooks

Hooks allow components to behave like C++ objects with constructors and destructors.

| Hook | Internal Function | Description |
|------|-------------|-------------|
| **ctor** | `flecs_type_info_ctor` | Called when a component is added to an entity. |
| **dtor** | `flecs_type_info_dtor` | Called when a component is removed or entity deleted. |
| **copy** | `flecs_type_info_copy` | Called when component data is copied. |
| **move** | `flecs_type_info_move` | Called when component data is moved between tables. |

Flecs provides default implementations (like `flecs_default_ctor` which memsets to zero) but these can be overridden via `ecs_set_hooks()`.

**Sources:** [src/type_info.c:19-91](), [test/core/src/ComponentLifecycle.c:242-264]()

## Adding and Removing Components

### Component Addition Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "ecs_add_id()"
    participant Defer as "flecs_defer_add()"
    participant Commit as "flecs_commit()"
    participant Table as "ecs_table_t"
    participant Hook as "flecs_invoke_hook()"
    
    App->>API: ecs_add_id(world, e, comp)
    API->>Defer: Check if deferred
    alt Not Deferred
        API->>Commit: Structural change
        Commit->>Table: flecs_table_append()
        Commit->>Hook: Trigger OnAdd hooks
    else Deferred
        Defer-->>App: Operation queued in ecs_stage_t
    end
```

**Sources:** [src/entity.c:457-478](), [src/entity.c:161-200](), [src/component_actions.c:16-29]()

The component addition process involves:

1. **Deferred Mode Check**: If the world is in a sync point or multithreaded mode, structural changes are queued in the `ecs_stage_t`. [src/stage.c:1-16]()
2. **Table Traversal**: The system identifies the destination table (archetype) containing the new component set.
3. **Entity Migration**: `flecs_move_entity()` moves data from the source table to the destination table. [src/entity.c:118-159]()
4. **Lifecycle Execution**: `flecs_actions_move_add()` triggers the `ctor` and `OnAdd` events. [src/entity.c:155-156]()

### Component Removal

Component removal (`ecs_remove_id`) triggers `flecs_actions_move_remove()`, which executes `dtor` hooks and `OnRemove` observers before the entity is moved to a table without that component.

**Sources:** [src/entity.c:480-500](), [src/component_actions.c:86-93]()

## Setting and Getting Components

### Component Set Operations

The `ecs_set_id()` operation ensures a component exists and then updates its value.

```mermaid
graph TD
    Set["ecs_set_id()"] --> Ensure["flecs_ensure()"]
    Ensure --> Add{"Exists?"}
    Add -->|No| AddId["ecs_add_id()"]
    Add -->|Yes| GetPtr["Get data pointer"]
    AddId --> GetPtr
    GetPtr --> Copy["flecs_copy_id()"]
    Copy --> Notify["flecs_notify_on_set()"]
```

**Sources:** [src/entity.c:525-586](), [src/component_actions.c:96-102]()

The process:
1. `flecs_ensure()` guarantees the entity is in a table containing the component. [src/entity.c:525-586]()
2. `flecs_copy_id()` copies the user data into the table's column memory, invoking the `copy` lifecycle hook if present. [src/type_info.c:59-74]()
3. `flecs_notify_on_set()` triggers `OnSet` observers and hooks. [src/component_actions.c:96-102]()

### Component Get Operations

Getting a component (`ecs_get_id`) returns a `const void*` to the memory stored in the table column. 

1. `flecs_entities_get()` retrieves the `ecs_record_t`. [src/entity.c:136-137]()
2. `flecs_get_component()` calculates the pointer using the table column and row index. [src/entity.c:57-64]()

For **Sparse Components** (marked with `EcsSparse`), Flecs bypasses the archetype table columns and retrieves data from a separate sparse set via `flecs_component_sparse_get()`.

**Sources:** [src/entity.c:29-55](), [src/entity.c:57-64](), [src/component_actions.c:147-184]()

## Component Traits

Traits are tags or pairs that modify component behavior:

*   **EcsCanToggle**: Allows components to be enabled/disabled without moving the entity between tables, using a bitset in the table. [docs/ComponentTraits.md:11-33]()
*   **EcsSparse**: Stores the component in a sparse set instead of a table column to prevent archetype fragmentation for rare components. [src/entity.c:41-47](), [src/component_actions.c:147-154]()
*   **EcsDontFragment**: Prevents the component from creating new archetypes. [src/entity.c:41-47]()
*   **EcsExclusive**: Ensures only one instance of a relationship with this component can exist on an entity. [src/bootstrap.c:137-140]()

**Sources:** [docs/ComponentTraits.md:1-130](), [src/bootstrap.c:119-145](), [src/world.c:105-106]()

---

# Page: Tables and Archetypes

# Tables and Archetypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- src/observer.c
- src/search.c
- src/storage/sparse_storage.c
- src/storage/table.c
- src/storage/table.h
- src/storage/table_cache.c
- src/storage/table_cache.h
- src/storage/table_graph.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



This page documents the archetype storage model used by Flecs, focusing on how tables organize entities and component data for cache-efficient access. Tables are the fundamental storage unit in Flecs, grouping entities by their unique combination of components.

## Archetype Storage Model

Flecs uses an **archetype-based storage** model where entities are grouped into tables based on their component composition. Each unique combination of components defines an archetype, represented by a single table. When a component is added or removed from an entity, the entity moves to a different table.

```mermaid
graph TB
    Entity1["Entity 1<br/>[Position, Velocity]"]
    Entity2["Entity 2<br/>[Position, Velocity]"]
    Entity3["Entity 3<br/>[Position, Velocity, Mass]"]
    Entity4["Entity 4<br/>[Position]"]
    
    Table1["Table: [Position, Velocity]<br/>Type: {Position, Velocity}"]
    Table2["Table: [Position, Velocity, Mass]<br/>Type: {Position, Velocity, Mass}"]
    Table3["Table: [Position]<br/>Type: {Position}"]
    
    Entity1 --> Table1
    Entity2 --> Table1
    Entity3 --> Table2
    Entity4 --> Table3
    
    Table1 -.->|"add Mass"| Table2
    Table2 -.->|"remove Mass"| Table1
    Table1 -.->|"remove Velocity"| Table3
```

**Diagram: Archetype Storage Organization**

Sources: [src/storage/table.c:5-18](), [distr/flecs.h:2032-2051]()

### Key Properties

| Property | Description |
|----------|-------------|
| **Unique archetypes** | Each unique component set has exactly one table [src/storage/table.c:10-12]() |
| **Sorted types** | Component IDs in a type are sorted, ensuring deterministic table assignment [src/storage/table.c:11-12]() |
| **Entity mobility** | Entities move between tables when components are added/removed [src/storage/table.c:8-9]() |
| **Cache-friendly** | Component arrays enable efficient iteration and cache utilization [src/storage/table.c:14-18]() |

## Table Structure

The `ecs_table_t` structure is the core data container. Each table maintains its type, component data, and metadata for optimization.

```mermaid
graph TB
    subgraph "ecs_table_t Structure"
        TableID["id: uint64_t<br/>(Table identifier)"]
        Type["type: ecs_type_t<br/>(Sorted component IDs)"]
        Data["data: ecs_data_t<br/>(Entity and component storage)"]
        Flags["flags: ecs_flags32_t<br/>(Properties & optimization hints)"]
        ColumnCount["column_count: int16_t<br/>(Number of component columns)"]
        ComponentMap["component_map: int16_t*<br/>(Fast component → column lookup)"]
        ColumnMap["column_map: int16_t*<br/>(Bidirectional type ↔ column mapping)"]
        GraphNode["node: ecs_graph_node_t<br/>(Add/remove edges to other tables)"]
        TableMeta["_: ecs_table__t*<br/>(Infrequently accessed metadata)"]
    end
    
    TableID --> Type
    Type --> Data
    Data --> Flags
    Flags --> ColumnCount
    ColumnCount --> ComponentMap
    ComponentMap --> ColumnMap
    ColumnMap --> GraphNode
    GraphNode --> TableMeta
```

**Diagram: Table Structure Components**

Sources: [distr/flecs.h:2032-2051](), [src/storage/table.c:27-89]()

### Core Fields

**`type: ecs_type_t`** - The archetype definition
- Array of sorted component IDs.
- Count of IDs in the type.
- Used for table lookup and matching via `flecs_type_hash` [src/storage/table_graph.c:19-24]() and `flecs_type_compare` [src/storage/table_graph.c:26-49]().

**`data: ecs_data_t`** - The actual storage
- Entity array and component column arrays [distr/flecs.h:2020-2026]().
- Count and size (capacity).

**`column_count: int16_t`** - Number of component columns
- Excludes tags (zero-size components).
- Determines size of `data.columns` array [src/storage/table.c:141-142]().

**`component_map: int16_t*`** - Fast lookup array for low component IDs
- Indexed by component ID (only for IDs < `FLECS_HI_COMPONENT_ID`) [src/storage/table.c:132-135]().
- Maps component ID → column index.
- Positive values: column_index = value - 1 [src/storage/table.c:168]().
- Negative values: index into records array [src/storage/table.c:133]().

Sources: [distr/flecs.h:2032-2051](), [src/storage/table.c:127-187]()

## Table Data Layout

Tables use a **Structure of Arrays (SoA)** layout, storing each component type in a separate contiguous array. This enables efficient iteration and cache utilization.

```mermaid
graph TB
    subgraph "ecs_data_t Memory Layout"
        direction TB
        EntitiesArray["entities: ecs_entity_t*<br/>[e1, e2, e3, e4, ...]"]
        ColumnsArray["columns: ecs_column_t*"]
        
        subgraph "Component Columns (SoA)"
            Col0["Column 0: Position*<br/>[p1, p2, p3, p4, ...]"]
            Col1["Column 1: Velocity*<br/>[v1, v2, v3, v4, ...]"]
            Col2["Column 2: Mass*<br/>[m1, m2, m3, m4, ...]"]
        end
        
        EntitiesArray -.-> E1["Row 0: Entity e1"]
        EntitiesArray -.-> E2["Row 1: Entity e2"]
        
        Col0 -.-> P1["Row 0: Position p1"]
        Col0 -.-> P2["Row 1: Position p2"]
        
        Col1 -.-> V1["Row 0: Velocity v1"]
        Col1 -.-> V2["Row 1: Velocity v2"]
        
        Col2 -.-> M1["Row 0: Mass m1"]
        Col2 -.-> M2["Row 1: Mass m2"]
    end
    
    ColumnsArray --> Col0
    ColumnsArray --> Col1
    ColumnsArray --> Col2
```

**Diagram: SoA Component Storage Layout**

Sources: [distr/flecs.h:2020-2026](), [src/storage/table.c:141-173]()

### Column Structure

Each `ecs_column_t` contains:

```c
typedef struct ecs_column_t {
    void *data;              // Component array
    ecs_type_info_t *ti;     // Type info (size, hooks, alignment)
} ecs_column_t;
```

The data pointer references a contiguous array where:
- Element at index `i` corresponds to the entity at `entities[i]`.
- Array count matches `data.count` [src/storage/table.c:30]().

### Component Access

```mermaid
sequenceDiagram
    participant App as "Application"
    participant EntityAPI as "flecs_entity_index_get"
    participant ComponentRecord as "ecs_component_record_t"
    participant TableRecord as "ecs_table_record_t"
    participant Column as "ecs_column_t"
    
    App->>EntityAPI: Get Position for entity
    EntityAPI->>ComponentRecord: Lookup Position ID
    ComponentRecord->>TableRecord: Get table record for entity's table
    TableRecord-->>EntityAPI: column = 0
    EntityAPI->>Column: Access column 0
    Column-->>EntityAPI: Return data[row]
    EntityAPI-->>App: Position pointer
```

**Diagram: Component Access Flow**

Sources: [distr/flecs.c:234-237](), [src/search.c:26-43]()

## Storage Tables vs Full Tables

To optimize memory and performance, Flecs distinguishes between a table's **full type** (all IDs) and its **storage type** (only components with data).

### Concept

**Tags** are IDs without associated data (zero-size). Since they don't require storage, they're excluded from the storage table, but remain in the full table's type for query matching [src/storage/table.c:14-18]().

```mermaid
graph LR
    subgraph "Full Table"
        FullType["type.array:<br/>[Position, Velocity, IsEnemy, Prefab]"]
    end
    
    subgraph "Storage Table"
        StorageType["type.array:<br/>[Position, Velocity]"]
        StorageColumns["columns:<br/>[Position[], Velocity[]]"]
    end
    
    FullType -.->|"References"| StorageType
    StorageType --> StorageColumns
```

**Diagram: Full Table vs Storage Table**

### Implementation

Tables maintain a `column_map` to translate between type indices and column indices. `t2s` (type to storage) maps type index to column index, while `s2t` (storage to type) performs the reverse [src/storage/table.c:147-162]().

| Type Index | Component | Column Index | In column_map |
|-----------|-----------|--------------|---------------|
| 0 | Position | 0 | `t2s[0] = 0` |
| 1 | Velocity | 1 | `t2s[1] = 1` |
| 2 | IsEnemy (tag) | -1 | `t2s[2] = -1` |

Sources: [src/storage/table.c:147-173](), [distr/flecs.h:2046-2048]()

## Table Graph and Transitions

The **table graph** is a critical optimization that caches edges between tables to avoid expensive type computations during add/remove operations [src/storage/table_graph.c:5-9]().

```mermaid
graph TB
    T0["Table 0<br/>[Position]"]
    T1["Table 1<br/>[Position, Velocity]"]
    T2["Table 2<br/>[Position, Velocity, Mass]"]
    T3["Table 3<br/>[Position, Mass]"]
    
    T0 -->|"add Velocity"| T1
    T1 -->|"add Mass"| T2
    T1 -->|"remove Velocity"| T0
    T2 -->|"remove Velocity"| T3
    T3 -->|"add Velocity"| T2
    T2 -->|"remove Mass"| T1
```

**Diagram: Table Graph Edge Structure**

### Transition Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant AddAPI as "ecs_add_id"
    participant Graph as "flecs_table_traverse_add"
    participant EdgeCache as "Graph Edge Cache"
    participant TableFind as "flecs_table_find_or_create"
    
    App->>AddAPI: ecs_add(e, Velocity)
    AddAPI->>Graph: Find destination table
    
    alt Edge exists
        Graph->>EdgeCache: Check cached edges
        EdgeCache-->>Graph: Return cached table
    else No edge
        Graph->>TableFind: Compute new type via flecs_type_new_with
        TableFind-->>Graph: New table
    end
    
    Graph-->>AddAPI: Destination table
```

**Diagram: Table Transition via Graph**

Sources: [src/storage/table_graph.c:137-166](), [src/storage/table_graph.c:208-262]()

## Special Storage Types

### Sparse Components

Components marked with `EcsSparse` are not stored in table columns. Instead, they use a separate sparse set indexed by entity ID [src/storage/table.c:155-158]().

```mermaid
graph TB
    subgraph "Normal Component Storage"
        TableA["Table [Position, Velocity]"]
        ColumnA["columns: [Position[], Velocity[]]"]
        TableA --> ColumnA
    end
    
    subgraph "Sparse Component Storage"
        TableB["Table [Position, LargeData]"]
        ColumnB["columns: [Position[]]"]
        SparseSet["Sparse Set<br/>component_record.sparse"]
        TableB --> ColumnB
        TableB -.->|"LargeData not in columns"| SparseSet
    end
```

**Diagram: Sparse vs Regular Component Storage**

Sources: [src/storage/table.c:155-158](), [test/core/src/Sparse.c:102-105]()

## Table Operations and Traversal

### Search and Inheritance

Search functions like `flecs_table_search` find the column index of a component ID [src/search.c:26-43](). Flecs also supports searching through relationships, such as following `IsA` edges to find inherited components [src/search.c:213-225]().

```mermaid
sequenceDiagram
    participant Search as "flecs_table_search_relation"
    participant Table as "ecs_table_t"
    participant Rel as "IsA Relationship"
    participant Target as "Base Entity"
    
    Search->>Table: Search for component locally
    alt Not found
        Search->>Table: Find IsA relationship
        Table-->>Search: Target = BaseEntity
        Search->>Target: Search BaseEntity for component
    end
```

**Diagram: Relationship Traversal Search**

Sources: [src/search.c:177-205](), [src/search.c:213-225]()

### Lifecycle Hooks

Tables track if their components have lifecycle hooks (ctors, dtors, copy, move) using flags [src/storage/table.c:96-121](). This allows table operations to conditionally execute logic only when hooks are present [src/storage/table.c:171]().

Sources: [src/storage/table.c:96-121](), [src/storage/table.c:171]()

---

**Key Implementation Files:**
- [src/storage/table.c]() - Core table storage and SoA management.
- [src/storage/table_graph.c]() - Table transitions and type manipulation.
- [src/search.c]() - Component lookup and relationship traversal logic.
- [distr/flecs.h]() - Public table and data structure definitions.

---

# Page: Staging and Deferred Operations

# Staging and Deferred Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs.h
- src/bootstrap.c
- src/commands.c
- src/commands.h
- src/entity.c
- src/entity.h
- src/on_delete.c
- src/stage.c
- src/stage.h
- src/storage/component_index.c
- src/storage/non_fragmenting_childof.c
- src/world.c
- src/world.h
- test/core/src/Commands.c
- test/core/src/NonFragmentingChildOf.c

</details>



## Purpose and Scope

This document describes Flecs' staging and deferred operations system, which enables safe mutation queueing and multithreaded access to the ECS world. Staging allows operations to be queued in command buffers rather than executed immediately, with these commands later merged into the world state at designated sync points.

For system execution and pipeline phases that utilize staging for multithreading, see [Systems and Pipeline](#5). For the world state management that stages interact with, see [World Management](#2.1). For iteration during readonly mode, see [Iterators and Field Access](#3.4).

## Core Concepts

### Stages

A **stage** (`ecs_stage_t`) is a thread-local context that can queue mutations to the world without requiring locks. Each stage maintains its own command buffer and allocators. The world always has at least one stage (stage 0, the main stage), but can have multiple stages for multithreaded execution.

Sources: [src/stage.c:1-16](), [src/stage.c:174-183]()

### Deferred Operations

**Deferred operations** are ECS mutations (add/remove component, set component, delete entity, etc.) that are queued in a command buffer instead of executed immediately. Operations are deferred when:
- The application explicitly enters defer mode via `ecs_defer_begin` [src/commands.c:84-94]()
- The world is in readonly mode (multithreaded iteration) [src/stage.c:20-50]()
- Operations are called from a stage during system execution [src/stage.c:80-87]()

### Command Queue

The **command queue** stores deferred operations as a sequence of `ecs_cmd_t` structures. Commands are batched per entity and executed in order during merge. The queue uses efficient allocation strategies to minimize overhead.

Sources: [src/commands.c:1-4](), [src/commands.c:23-34]()

## Stage Architecture

```mermaid
graph TB
    World["ecs_world_t<br/>(Main World)"]
    Stage0["ecs_stage_t<br/>(Stage 0 - Main)"]
    Stage1["ecs_stage_t<br/>(Stage 1)"]
    StageN["ecs_stage_t<br/>(Stage N)"]
    
    World -->|"stages[0]"| Stage0
    World -->|"stages[1]"| Stage1
    World -->|"stages[N]"| StageN
    
    subgraph "Stage Components"
        CmdStack["cmd_stack[2]<br/>ecs_commands_t"]
        CmdQueue["queue<br/>vec&lt;ecs_cmd_t&gt;"]
        CmdEntries["entries<br/>sparse&lt;ecs_cmd_entry_t&gt;"]
        Allocator["allocator<br/>ecs_allocator_t"]
        IterStack["iter_stack<br/>ecs_stack_t"]
    end
    
    Stage0 --> CmdStack
    CmdStack --> CmdQueue
    CmdStack --> CmdEntries
    Stage0 --> Allocator
    Stage0 --> IterStack
    
    CmdQueue -->|"contains"| Cmd1["ecs_cmd_t"]
    CmdQueue -->|"contains"| Cmd2["ecs_cmd_t"]
    CmdQueue -->|"contains"| CmdN["ecs_cmd_t"]
    
    CmdEntries -->|"maps entity to"| Entry["ecs_cmd_entry_t<br/>{first, last}"]
```

**Diagram: Stage and Command Queue Structure**

The `ecs_stage_t` structure contains two command stacks (`cmd_stack[0]` and `cmd_stack[1]`) to support double buffering during merges. Each command stack has a queue of commands and a sparse set mapping entities to their first/last command indices for batching.

Sources: [src/stage.c:89-118](), [src/commands.c:36-82]()

## Deferred Operation Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant API as "ecs_add_id /<br/>ecs_set / etc"
    participant Stage as ecs_stage_t
    participant Defer as "flecs_defer_*"
    participant CmdQueue as Command Queue
    participant World as ecs_world_t
    participant Merge as flecs_defer_end
    
    App->>API: ecs_defer_begin(world)
    API->>Stage: stage->defer++
    Note over Stage: defer = 1 (active)
    
    App->>API: ecs_add_id(e, Component)
    API->>API: Check defer > 0?
    API->>Defer: flecs_defer_add(stage, e, id)
    Defer->>CmdQueue: Enqueue ADD command
    Note over CmdQueue: Command queued
    
    App->>API: ecs_set(e, Position, {x, y})
    API->>Defer: flecs_defer_set(stage, e, id, data)
    Defer->>CmdQueue: Enqueue SET command
    Note over CmdQueue: Command with data
    
    App->>API: ecs_defer_end(world)
    API->>Stage: stage->defer--
    Note over Stage: defer = 0
    API->>Merge: flecs_defer_end(world, stage)
    Merge->>CmdQueue: Iterate commands
    loop For each command
        Merge->>World: Execute command
        Note over World: Mutation applied
    end
    Merge->>CmdQueue: Clear queue
```

**Diagram: Deferred Operation Execution Flow**

When defer mode is active (`defer > 0`), ECS operations are routed to `flecs_defer_*` functions which enqueue commands. When defer mode ends (`defer == 0`), `flecs_defer_end` processes the queue and applies mutations to the world.

Sources: [src/commands.c:84-94](), [src/commands.c:247-261](), [src/stage.c:20-50]()

### Defer Mode Control

Defer mode is controlled by the `defer` counter in `ecs_stage_t`. The counter allows nested defer scopes. The merge only occurs when the counter reaches zero.

Sources: [src/commands.c:84-94](), [test/core/src/Commands.c:58-73]()

## Readonly Mode and Automatic Deferring

```mermaid
graph LR
    subgraph "Readonly Begin"
        RB_Call["ecs_readonly_begin<br/>(world, multi_threaded)"]
        RB_SetFlag["Set EcsWorldReadonly flag"]
        RB_Defer["flecs_defer_begin<br/>on all stages"]
    end
    
    subgraph "Iteration Phase"
        Query["Query/System Iteration"]
        Mutation["ECS Operation<br/>(add/remove/set)"]
        Enqueue["Enqueue to Stage<br/>Command Queue"]
    end
    
    subgraph "Readonly End"
        RE_Call["ecs_readonly_end(world)"]
        RE_Merge["flecs_stage_merge(world)"]
        RE_ClearFlag["Clear EcsWorldReadonly flag"]
    end
    
    RB_Call --> RB_SetFlag
    RB_SetFlag --> RB_Defer
    RB_Defer --> Query
    
    Query --> Mutation
    Mutation -->|"Deferred"| Enqueue
    Enqueue --> Query
    
    Query --> RE_Call
    RE_Call --> RE_Merge
    RE_Merge --> RE_ClearFlag
```

**Diagram: Readonly Mode Lifecycle**

Readonly mode is entered via `ecs_readonly_begin`, which sets the `EcsWorldReadonly` flag and activates defer mode on all stages. This prevents direct mutations during iteration (e.g., in multithreaded queries). When `ecs_readonly_end` is called, `flecs_stage_merge` processes all queued commands and clears the readonly flag.

Sources: [src/stage.c:20-64](), [src/entity.c:170-172]()

## Command Structure and Batching

### Command Representation

Each command in the queue is represented by `ecs_cmd_t`, which contains:
- `entity`: The target entity
- `id`: The component/id being operated on
- `is._1.value`: Pointer to component data (for SET operations)
- `next_for_entity`: Index of next command for same entity (batching)
- `entry`: Pointer to `ecs_cmd_entry_t` for this entity
- `system`: The system that created the command (for debugging)

Sources: [src/commands.c:23-34]()

### Command Batching

```mermaid
graph TB
    subgraph "Command Entry Sparse Set"
        E1["Entity 100:<br/>{first: 0, last: 2}"]
        E2["Entity 200:<br/>{first: 3, last: 4}"]
    end
    
    subgraph "Command Queue (vec)"
        C0["[0] ADD Position<br/>entity=100<br/>next_for_entity=1"]
        C1["[1] SET Position {x,y}<br/>entity=100<br/>next_for_entity=2"]
        C2["[2] ADD Velocity<br/>entity=100<br/>next_for_entity=0"]
        C3["[3] ADD Position<br/>entity=200<br/>next_for_entity=4"]
        C4["[4] REMOVE Tag<br/>entity=200<br/>next_for_entity=0"]
    end
    
    E1 -->|first| C0
    E1 -->|last| C2
    E2 -->|first| C3
    E2 -->|last| C4
    
    C0 -->|next_for_entity| C1
    C1 -->|next_for_entity| C2
    C3 -->|next_for_entity| C4
```

**Diagram: Command Batching via Linked Lists**

Commands for the same entity are linked via `next_for_entity` indices, forming per-entity linked lists. The `ecs_cmd_entry_t` sparse set maps each entity to the first and last command in its chain. This allows efficient batching: all operations for an entity can be processed together, optimizing table traversal.

Sources: [src/commands.c:36-82]()

## Merge Process

During merge, commands are processed in batches per entity. For each entity:
1. A `ecs_table_diff_builder_t` accumulates all component additions/removals [src/commands.c:8-21]()
2. The table graph is traversed to find the destination table [src/entity.c:161-208]()
3. The entity is moved via `flecs_commit` [src/entity.c:161-172]()
4. SET operations are applied and OnSet events are emitted [src/entity.c:207-220]()

Sources: [src/stage.c:20-50](), [src/entity.c:161-208]()

## Implementation Details

### Double Buffering

Each stage has two command stacks (`cmd_stack[0]` and `cmd_stack[1]`). The active stack is referenced by `stage->cmd`.

Sources: [src/stage.c:112-117]()

### Non-Fragmenting ChildOf

Special handling exists for `ChildOf` relationships when they are marked as non-fragmenting. Instead of moving entities between tables when a parent is added, Flecs uses a `dont_fragment_tables` vector in the `ecs_component_record_t`.

Sources: [src/storage/non_fragmenting_childof.c:8-37](), [src/storage/component_index.c:176-195]()

### Post-Frame Actions

Stages maintain a `post_frame_actions` vector for callbacks that should execute after the frame completes. These are processed by `flecs_stage_merge_post_frame`.

Sources: [src/stage.c:66-78]()

### Memory Management

Each stage has its own allocators to eliminate contention:
- `allocator`: General-purpose allocator for command data.
- `iter_stack`: Stack allocator for temporary iteration data.
- `cmd_entry_chunk`: Block allocator for command entries.

Sources: [src/stage.c:95-108](), [src/stage.c:158-172]()

### OnDelete Actions

Deferred operations include support for `OnDelete` and `OnDeleteTarget` traits. When an entity is deleted, Flecs checks these traits to determine if related entities should also be deleted or have components removed.

Sources: [src/on_delete.c:34-72](), [src/commands.c:184-199]()

---

# Page: Component Index and Monitoring

# Component Index and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- include/flecs/private/addon_defines.h
- src/addons/constraint_traits/constraint_traits.h
- src/addons/stats/monitor.c
- src/commands.c
- src/commands.h
- src/entity.h
- src/observer.c
- src/on_delete.c
- src/storage/component_index.c
- src/storage/non_fragmenting_childof.c
- src/storage/sparse_storage.c
- src/world.h
- test/core/project.json
- test/core/src/Commands.c
- test/core/src/NonFragmentingChildOf.c
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



This page documents the component index and monitoring systems, which provide fast lookup of tables by component ID and enable efficient query invalidation when entity relationships change. For information about table storage and archetype organization, see [Tables and Archetypes](#2.3). For query matching and caching, see [Query Caching](#3.2).

## Purpose and Scope

The component index maintains metadata for each component ID that has been added to at least one entity. The primary responsibilities are:

1.  **Fast Table Lookup**: Enable O(1) lookup of all tables containing a specific component.
2.  **Component Metadata**: Store type information, flags, and sparse storage for components.
3.  **Query Monitoring**: Track which queries depend on specific entities to enable selective rematch.
4.  **Reference Counting**: Manage lifecycle of component records and associated resources.

The monitoring system works in conjunction with the component index to propagate changes from "traversable" entities (those with relationships like `IsA` or `ChildOf`) to queries that depend on them.

Sources: [src/storage/component_index.c:1-15](), [src/observer.c:74-112]()

## Component Record Structure

### Core Data Structures

"Component Index to Table Cache Relationship"
```mermaid
graph TB
    World["ecs_world_t"]
    CRIndex["Component Record Index<br/>(world->cr_index)"]
    
    CR["ecs_component_record_t"]
    TableCache["ecs_table_cache_t<br/>(cache)"]
    TypeInfo["ecs_type_info_t*<br/>(type_info)"]
    Sparse["void* sparse<br/>(sparse storage)"]
    PairRecord["ecs_pair_record_t*<br/>(pair metadata)"]
    
    TR1["ecs_table_record_t<br/>(table 1)"]
    TR2["ecs_table_record_t<br/>(table 2)"]
    TRN["ecs_table_record_t<br/>(table N)"]
    
    Table1["ecs_table_t"]
    Table2["ecs_table_t"]
    
    World --> CRIndex
    CRIndex -->|"flecs_components_get"| CR
    CR --> TableCache
    CR --> TypeInfo
    CR --> Sparse
    CR --> PairRecord
    
    TableCache --> TR1
    TableCache --> TR2
    TableCache --> TRN
    
    TR1 -->|"hdr.table"| Table1
    TR2 -->|"hdr.table"| Table2
    
    subgraph "ecs_component_record_t fields"
        CRId["id: ecs_id_t"]
        CRFlags["flags: ecs_flags32_t"]
        CRRefcount["refcount: int32_t"]
    end
```
Sources: [distr/flecs.c:208-210](), [src/storage/component_index.c:5-15]()

The `ecs_component_record_t` structure serves as the central metadata container for component IDs. It includes a `cache` for fast table lookup and optional `sparse` storage for components that do not fragment tables.

Sources: [src/storage/component_index.c:138-174](), [src/storage/component_index.c:176-195]()

### Table Record Structure

Each table that contains a component has an entry in that component's table cache. The `ecs_table_record_t` structure maps the component ID to the actual column index in the table's data storage.

Sources: [src/storage/component_index.c:8-12]()

## Component Lookup and Indexing

### Lookup Flow

"Entity ID to Component Record Resolution"
```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "ecs_world_t"
    participant Index as "Component Index<br/>cr_index/cr_index_hi"
    participant CR as "ecs_component_record_t"
    participant Cache as "ecs_table_cache_t"
    participant TR as "ecs_table_record_t"
    
    App->>World: flecs_components_get(id)
    
    alt "id < FLECS_HI_COMPONENT_ID"
        World->>Index: cr_index[id]
        Index-->>World: component_record*
    else "id >= FLECS_HI_COMPONENT_ID"
        World->>Index: map_get(cr_index_hi, id)
        Index-->>World: component_record*
    end
    
    World-->>App: ecs_component_record_t*
    
    App->>CR: flecs_component_get_table(cr, table)
    CR->>Cache: ecs_table_cache_get(cache, table)
    Cache-->>CR: ecs_table_cache_hdr_t*
    CR-->>App: ecs_table_record_t*
    
    Note over App,TR: "Table record provides<br/>column index for component"
```
Sources: [src/storage/component_index.c:154-156](), [src/storage/component_index.c:187-190]()

The lookup process uses a two-tier indexing strategy. For IDs below `FLECS_HI_COMPONENT_ID`, a direct array lookup is used. Higher IDs are resolved via a hashmap.

Sources: [src/storage/component_index.c:154-156](), [src/storage/component_index.c:187-190]()

### Component Record Initialization

Component records are created lazily when a component ID is first used. This includes initializing sparse storage if the `EcsIdSparse` flag is present.

Sources: [src/storage/component_index.c:138-152](), [src/storage/component_index.c:157-173]()

## Monitor System

### Purpose and Architecture

The monitor system tracks changes to "traversable" entities - entities that have relationships (like `IsA`, `ChildOf`) that queries may traverse. When such an entity changes its components, any query that depends on it needs to rematch tables.

Sources: [src/observer.c:54-60](), [src/observer.c:76-90]()

### Monitoring Flow

"Component Change to Query Invalidation Flow"
```mermaid
sequenceDiagram
    participant Entity as "Traversable Entity"
    participant Commit as "flecs_commit"
    participant Update as "flecs_notify_tables"
    participant Mark as "flecs_inc_observer_count"
    participant Monitor as "ecs_event_id_record_t"
    participant World as "world->observable"
    
    Entity->>Commit: Components added/removed
    Commit->>Update: EcsTableTriggersForId
    
    loop "For each added/removed ID"
        Update->>Mark: Increment/Decrement observer count
        Mark->>World: Get event record for ID
        
        alt "Observer exists"
            Mark->>Monitor: Update idt->observer_count
            Mark->>World: Notify framework (skip eval optimization)
        end
    end
```
Sources: [src/observer.c:62-112](), [src/observer.c:170-201]()

The monitoring system operates by tracking the number of observers registered for specific component/event pairs. If a component is marked with `EcsIdHasUpNotify`, it indicates that changes to this component may require notifying tables further up a relationship hierarchy.

Sources: [src/observer.c:76-86](), [src/observer.c:115-120]()

## Component Flags and Traits

Component records cache flags that control storage and behavior:

*   **EcsIdSparse**: Component uses sparse storage instead of table columns.
*   **EcsIdDontFragment**: Component stored separately to prevent table fragmentation.
*   **EcsIdTraversable**: Indicates the component/relationship can be traversed by queries.
*   **EcsIdHasOnAdd / EcsIdHasOnRemove / EcsIdHasOnSet**: Cached flags indicating if observers exist for these events.

Sources: [src/observer.c:29-52](), [src/storage/component_index.c:144-150](), [src/storage/component_index.c:183-185]()

## Non-Fragmenting Storage

For components or pairs marked with `EcsDontFragment`, Flecs uses a specialized storage mechanism that avoids creating new archetypes for every unique combination of these components.

Sources: [src/storage/component_index.c:176-195](), [test/core/src/NonFragmentingChildOf.c:30-41]()

### Sparse Storage Initialization

When a component is initialized as sparse, Flecs allocates an `ecs_sparse_t` structure. If the component has type information, the sparse set is initialized with the correct element size.

Sources: [src/storage/component_index.c:143-152](), [test/core/src/Sparse.c:99-114]()

## Performance Characteristics

| Operation | Complexity | Notes |
| :--- | :--- | :--- |
| Component record lookup | O(1) | Array lookup for IDs < 256, hashmap otherwise. |
| Table record lookup | O(1) | Cached in the component record. |
| Observer registration | O(E * I) | E = event count, I = ID count. |
| Sparse component access | O(1) | Direct access via sparse set. |

Sources: [src/storage/component_index.c:154-156](), [src/observer.c:213-225](), [src/storage/component_index.c:143-152]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/datastructures/block_allocator.h
- include/flecs/datastructures/hashmap.h
- include/flecs/datastructures/sparse.h
- include/flecs/datastructures/vec.h
- include/flecs/os_api.h
- src/datastructures/block_allocator.c
- src/datastructures/hashmap.c
- src/datastructures/map.c
- src/datastructures/sparse.c
- src/datastructures/strbuf.c
- src/datastructures/vec.c
- src/misc.c
- src/os_api.c
- test/collections/project.json
- test/collections/src/Map.c
- test/collections/src/Sparse.c
- test/collections/src/Strbuf.c
- test/collections/src/main.c

</details>



## Purpose and Scope

This page documents Flecs' memory management system, including the allocator hierarchy, allocation strategies for different use cases, and memory tracking capabilities. The memory system is designed to minimize allocations, improve cache locality, and provide specialized allocators for different allocation patterns. Flecs provides an Operating System abstraction layer (`ecs_os_api_t`) to allow users to override standard memory functions like `malloc`, `calloc`, and `free` [include/flecs/os_api.h:79-98]().

---

## Allocator Hierarchy

Flecs uses a hierarchical allocator system where different scopes have different allocators optimized for their usage patterns.

### OS API Abstraction
The foundation of Flecs memory management is the `ecs_os_api_t` struct, which contains function pointers for memory operations [include/flecs/os_api.h:19-228](). By default, these point to standard library implementations, but they can be overridden using `ecs_os_set_api` [src/os_api.c:29-36]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        OS_API["ecs_os_api_t"]
        MALLOC["ecs_os_api.malloc_"]
        FREE["ecs_os_api.free_"]
        REALLOC["ecs_os_api.realloc_"]
    end

    subgraph "Natural Language Space"
        OS_ALLOC["OS Allocator Abstraction"]
        CUSTOM_ALLOC["Custom Memory Hooks"]
    end

    OS_API --> MALLOC
    OS_API --> FREE
    OS_API --> REALLOC
    OS_ALLOC --- OS_API
    CUSTOM_ALLOC --- OS_API
```
Sources: [include/flecs/os_api.h:19-228](), [src/os_api.c:29-36]()

### World and Stage Allocators
Memory management is partitioned between the `ecs_world_t` and `ecs_stage_t`. The world contains allocators for global structures, while stages contain thread-local allocators to enable lock-free operations during multithreaded execution.

**Specialized Block Allocators**:
Flecs uses `ecs_block_allocator_t` for fixed-size internal structures to reduce fragmentation and improve performance [src/datastructures/block_allocator.c:5-7]().

| Allocator Name | Structure Type | Usage |
|:---|:---|:---|
| `sparse_chunk` | `ecs_sparse_page_t` | Pages for sparse sets [src/datastructures/sparse.c:38-39]() |
| `graph_edge` | `ecs_graph_edge_t` | Edges in the table graph |
| `query_impl` | `ecs_query_impl_t` | Query implementation objects |

Sources: [src/datastructures/block_allocator.c:28-61](), [src/datastructures/sparse.c:11-55]()

---

## Allocator Types

### Block Allocator
The `ecs_block_allocator_t` is a fast, fixed-size allocator. It allocates large "blocks" of memory from the OS and carves them into "chunks" of a specific size [src/datastructures/block_allocator.c:28-61]().

**Key Functions**:
- `flecs_ballocator_init`: Initializes the allocator with a specific chunk size [src/datastructures/block_allocator.c:65-87]().
- `flecs_balloc`: Returns a pointer to a free chunk in $O(1)$ time [src/datastructures/block_allocator.c:132-180]().
- `flecs_bfree`: Returns a chunk to the free list [src/datastructures/block_allocator.c:205-253]().

Sources: [src/datastructures/block_allocator.c:65-253](), [include/flecs/datastructures/block_allocator.h]()

### Vector (`ecs_vec_t`)
The vector is a dynamic array that supports custom allocators. It is used extensively for component data in tables [src/datastructures/vec.c:1-4]().

**Growth Strategy**:
When a vector needs to grow, it doubles its size using `flecs_next_pow_of_2` to minimize reallocations [src/datastructures/vec.c:186-204]().

Sources: [src/datastructures/vec.c:8-64](), [src/datastructures/vec.c:174-206]()

### Sparse Set (`ecs_sparse_t`)
Sparse sets are used for entity-to-record lookups and sparse component storage. They manage memory in pages to avoid massive contiguous allocations [src/datastructures/sparse.c:1-4]().

**Page Management**:
- `flecs_sparse_page_new`: Allocates a new page of sparse and dense indices [src/datastructures/sparse.c:11-55]().
- `FLECS_SPARSE_PAGE_SIZE`: Defines the number of elements per page [src/datastructures/sparse.c:39]().

Sources: [src/datastructures/sparse.c:11-102](), [include/flecs/datastructures/sparse.h]()

### String Buffer (`ecs_strbuf_t`)
A utility for building strings efficiently. It uses a small-string optimization (stack buffer) for small strings and switches to a heap-allocated buffer that grows geometrically for larger strings [src/datastructures/strbuf.c:5-12]().

**Key Functions**:
- `ecs_strbuf_append`: Appends a formatted string [src/datastructures/strbuf.c:257-300]().
- `flecs_strbuf_grow`: Doubles the internal buffer size [src/datastructures/strbuf.c:232-247]().
- `ecs_strbuf_get`: Returns the final string and resets the buffer [src/datastructures/strbuf.c:8-9]().

Sources: [src/datastructures/strbuf.c:1-247](), [test/collections/src/Strbuf.c]()

---

## Resource Management Patterns

### OS API Hooks
Flecs allows tracking memory usage by overriding the `ecs_os_api_t` functions. The framework provides global counters for allocation tracking:
- `ecs_os_api_malloc_count` [src/os_api.c:24]()
- `ecs_os_api_free_count` [src/os_api.c:27]()

### Memory Flow Diagram
This diagram shows how a component allocation request flows from the high-level ECS API down to the OS-specific memory calls.

```mermaid
graph TD
    subgraph "High-Level API"
        NEW["ecs_new()"]
        SET["ecs_set_id()"]
    end

    subgraph "Storage Logic"
        TABLE["flecs_table_append()"]
        VEC["ecs_vec_set_size()"]
    end

    subgraph "Data Structures"
        VEC_ALLOC["flecs_vec_alloc()"]
    end

    subgraph "OS Abstraction"
        OS_MALLOC["ecs_os_malloc()"]
        LIBC_MALLOC["malloc()"]
    end

    NEW --> TABLE
    SET --> TABLE
    TABLE --> VEC
    VEC --> VEC_ALLOC
    VEC_ALLOC --> OS_MALLOC
    OS_MALLOC --> LIBC_MALLOC
```
Sources: [src/datastructures/vec.c:17-33](), [src/os_api.c:29-36](), [src/datastructures/vec.c:174-206]()

### Custom Allocators in Maps
The `ecs_map_t` data structure (a hashmap) can be initialized with a custom `ecs_allocator_t`. This is used to ensure that map entries are allocated from the correct memory pool (e.g., world-persistent vs. stage-temporary) [src/datastructures/map.c:164-173]().

Sources: [src/datastructures/map.c:164-182](), [include/flecs/datastructures/map.h]()

---

## Memory Tracking and Debugging

Flecs includes built-in leak detection and memory sanitization features, primarily active in debug builds.

### Sanitization
The block allocator can track "outstanding" allocations using an internal map when `FLECS_SANITIZE` is defined. This allows Flecs to report exactly which pointers were leaked and their associated type names [src/datastructures/block_allocator.c:96-118]().

### Memory Statistics
The framework tracks the following metrics:
- **Malloc/Free Counts**: Global counters in `os_api.c` [src/os_api.c:24-27]().
- **Block Allocator Counts**: `ecs_block_allocator_alloc_count` and `ecs_block_allocator_free_count` [src/datastructures/block_allocator.c:15-16]().

Sources: [src/os_api.c:24-27](), [src/datastructures/block_allocator.c:15-16](), [src/datastructures/block_allocator.c:96-118]()

---

# Page: Queries and Iteration

# Queries and Iteration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/DesignWithFlecs.md
- docs/FAQ.md
- docs/Manual.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- src/query/api.c
- src/query/compiler/compiler_term.c
- src/query/engine/engine.h
- src/query/engine/eval.c
- src/query/engine/eval_iter.c
- src/query/engine/eval_sparse.c
- src/query/engine/eval_tree.c
- src/query/engine/eval_up.c
- src/query/types.h
- src/query/util.c
- src/query/validator.c
- test/query/project.json
- test/query/src/Basic.c
- test/query/src/DontFragment.c
- test/query/src/NonFragmentingChildOf.c
- test/query/src/Variables.c
- test/query/src/main.c

</details>



Queries provide a declarative way to efficiently retrieve and iterate over entities that match specific component patterns. A query is compiled once and can be reused multiple times, with the query engine optimizing iteration based on archetype storage and optional caching strategies.

This page covers query definition, matching, iteration, and field access. For system scheduling that uses queries, see [Systems and Pipeline](#5). For observer-based reactive queries, see [Observers and Events](#6).

## Query Fundamentals

A query consists of one or more **terms** that specify component patterns to match. Each term describes a component (or pair) and constraints on how it should be matched. Queries are created using `ecs_query_desc_t` and compiled into an execution plan that efficiently iterates matched entities.

### Query Structure

```mermaid
graph TB
    QueryDesc["ecs_query_desc_t<br/>Query Descriptor"]
    Query["ecs_query_t<br/>Compiled Query"]
    QueryImpl["ecs_query_impl_t<br/>Implementation"]
    
    Terms["ecs_term_t[]<br/>Query Terms"]
    TermRef["ecs_term_ref_t<br/>src/first/second"]
    
    Validator["flecs_query_validator_ctx_t<br/>Validation Context"]
    Cache["ecs_query_cache_t<br/>Cached Matches"]
    
    QueryDesc -->|"ecs_query_init()"| Validator
    Validator -->|"validates & finalizes"| Query
    Query -->|"contains"| QueryImpl
    
    QueryImpl -->|"stores"| Terms
    Terms -->|"each has"| TermRef
    
    Query -.->|"optionally has"| Cache
    
    subgraph "Term Components"
        TermRef
        TermId["term.id<br/>Component ID"]
        TermFlags["term.flags_<br/>Operators & Flags"]
    end
    
    subgraph "Validation"
        Validator
        ValidateRefs["flecs_term_refs_finalize()<br/>Resolve identifiers"]
        ValidateFlags["flecs_term_finalize()<br/>Set flags"]
    end
```

**Query Compilation Flow:**

Sources: [src/query/validator.c:1-1000](), [src/query/api.c:1-500](), [include/flecs.h:433-437]()

### Term Structure

Each query term specifies what to match using three term references:

| Term Reference | Purpose | Default |
|---------------|---------|---------|
| `src` | Source entity to match on | `EcsThis` (current entity) |
| `first` | Component or first pair element | Required |
| `second` | Second pair element | Optional |

```mermaid
graph LR
    Term["ecs_term_t"]
    
    Src["src: ecs_term_ref_t<br/>Source"]
    First["first: ecs_term_ref_t<br/>Component/Relation"]
    Second["second: ecs_term_ref_t<br/>Target"]
    
    Term --> Src
    Term --> First
    Term --> Second
    
    subgraph "Term Reference Flags"
        Entity["EcsIsEntity<br/>Fixed entity"]
        Variable["EcsIsVariable<br/>Query variable"]
        Name["EcsIsName<br/>String name"]
        Self["EcsSelf<br/>Match on entity itself"]
        Up["EcsUp<br/>Traverse upward"]
        Trav["EcsTrav<br/>Transitive traversal"]
    end
    
    subgraph "Term Operators"
        And["EcsAnd<br/>Must match"]
        Or["EcsOr<br/>Alternative"]
        Not["EcsNot<br/>Must not match"]
        Optional["EcsOptional<br/>May match"]
    end
```

Sources: [include/flecs.h:793-825](), [src/query/validator.c:69-114]()

## Query Definition and Validation

### Creating Queries

Queries are created using `ecs_query()` or `ecs_query_init()`:

```c
// Simple query from expression
ecs_query_t *q = ecs_query(world, {
    .expr = "Position, Velocity"
});

// Query with explicit terms
ecs_query_t *q = ecs_query(world, {
    .terms = {
        { .id = ecs_id(Position) },
        { .id = ecs_id(Velocity) }
    }
});
```

Sources: [src/query/api.c:280-400]()

### Validation Process

Query validation occurs in multiple phases:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "ecs_query_init()"
    participant Validator as "Validator"
    participant Finalizer as "Finalizer"
    participant Compiler as "Compiler"
    
    App->>API: ecs_query_desc_t
    API->>Validator: flecs_query_validate()
    
    Validator->>Validator: flecs_term_refs_finalize()<br/>Resolve identifiers
    Note over Validator: Converts names to entity IDs<br/>Sets EcsIsEntity/EcsIsVariable
    
    Validator->>Validator: flecs_term_finalize()<br/>Set term flags
    Note over Validator: Determines cacheable<br/>Sets traversal flags
    
    Validator->>Validator: flecs_query_validate_term()<br/>Semantic checks
    Note over Validator: Validates operators<br/>Checks inheritance
    
    Validator->>Finalizer: flecs_query_finalize()
    Finalizer->>Finalizer: Determine cache policy
    Finalizer->>Finalizer: Set query flags
    
    Finalizer->>Compiler: Compile if needed
    Compiler-->>API: ecs_query_t
    API-->>App: Compiled query
```

**Validation Steps:**

1. **Identifier Resolution** - Convert names to entity IDs, determine if entity/variable/name. Uses `flecs_term_ref_lookup` to resolve string names to `ecs_entity_t` [src/query/validator.c:120-222]().
2. **Flag Finalization** - Set term flags based on component traits (inheritance, sparse, etc.) via `flecs_term_refs_finalize` [src/query/validator.c:224-260]().
3. **Semantic Validation** - Check for invalid combinations, resolve traversal relationships.
4. **Query Finalization** - Determine caching strategy, set query-level flags.
5. **Compilation** - Generate query execution plan (if cacheable).

For details, see [Query Definition and Validation](#3.1).

Sources: [src/query/validator.c:220-800](), [src/query/api.c:69-250]()

### Term Flags and Cacheability

The validator determines which terms are **cacheable** based on component traits:

```mermaid
graph TB
    Term["Query Term"]
    
    Traits["Component Traits"]
    Sparse["EcsIdSparse"]
    Transitive["Transitive"]
    Reflexive["Reflexive"]
    
    Flags["Term Flags"]
    Cacheable["EcsTermIsCacheable"]
    NotCacheable["Not Cacheable"]
    
    Term --> Traits
    Traits --> Sparse
    Traits --> Transitive
    Traits --> Reflexive
    
    Sparse -->|"requires runtime lookup"| NotCacheable
    Transitive -->|"requires traversal"| NotCacheable
    Reflexive -->|"may match self"| Cacheable
    
    Term --> Flags
    Flags --> Cacheable
    Flags --> NotCacheable
```

A term is cacheable if:
- Component is not sparse (`EcsIdSparse`)
- No transitive traversal required
- No wildcard matching with variables
- Fixed source entity or `$this`

Sources: [src/query/validator.c:1000-1200]()

## Query Caching Strategies

Flecs supports multiple caching policies that trade off memory usage versus iteration performance. Policies are defined in `ecs_query_cache_kind_t` [docs/Queries.md:99-104]().

### Cache Policy Types

| Policy | Description | Use Case |
|--------|-------------|----------|
| `EcsQueryCacheDefault` | Context-dependent (auto or none) | Let Flecs decide |
| `EcsQueryCacheAuto` | Cache only cacheable terms | Balanced approach |
| `EcsQueryCacheAll` | Require all terms be cached | Maximum performance |
| `EcsQueryCacheNone` | No caching, runtime evaluation | Minimum memory |

For details, see [Query Caching](#3.2).

Sources: [src/query/api.c:69-180](), [docs/Queries.md:94-106]()

### Cached Query Structure

Cached queries pre-match tables and store the results. Archetypes (tables) are the unit of caching [docs/Queries.md:54-70]().

```mermaid
graph TB
    Query["ecs_query_t"]
    Cache["ecs_query_cache_t"]
    
    Match["ecs_query_cache_match_t<br/>Table Match"]
    TrivMatch["ecs_query_triv_cache_match_t<br/>Base Match Data"]
    
    Table["ecs_table_t<br/>Matched Table"]
    TRS["table_records[]<br/>Column Mappings"]
    Fields["set_fields<br/>Which fields are set"]
    
    Query -->|"has"| Cache
    Cache -->|"contains vec of"| Match
    Match -->|"inherits"| TrivMatch
    
    TrivMatch --> Table
    TrivMatch --> TRS
    TrivMatch --> Fields
    
    subgraph "Cache Organization"
        Groups["Groups<br/>ecs_query_cache_group_t"]
        Tables["Table Vector<br/>vec<ecs_query_cache_match_t>"]
        Empty["Empty Tables<br/>(if MatchEmptyTables)"]
        
        Cache --> Groups
        Groups --> Tables
        Cache --> Empty
    end
```

Sources: [src/query/types.h:54-55](), [docs/Queries.md:72-77]()

## Query Execution Engine

For uncached queries or terms that cannot be cached, the query execution engine evaluates matches at runtime using a compiled query plan. This involves a bytecode dispatch loop defined in the engine [src/query/engine/eval.c:16-19]().

### Query Operations

The query plan consists of operations (`ecs_query_op_t`) that are executed sequentially [src/query/types.h:136-145]().

```mermaid
graph TB
    QueryPlan["Query Plan<br/>ecs_query_op_t[]"]
    
    Op1["And<br/>Match component"]
    Op2["Up<br/>Traverse parent"]
    Op3["Sparse<br/>Sparse component"]
    Op4["Yield<br/>Return match"]
    
    QueryPlan --> Op1
    Op1 --> Op2
    Op2 --> Op3
    Op3 --> Op4
    
    subgraph "Operation Types"
        And["EcsQueryAnd<br/>Standard matching"]
        Up["EcsQueryUp<br/>Upward traversal"]
        SelfUp["EcsQuerySelfUp<br/>Self then upward"]
        Sparse["EcsQuerySparse<br/>Non-fragmented components"]
        Yield["EcsQueryYield<br/>Output result"]
        Not["EcsQueryNot<br/>Negation"]
    end
    
    subgraph "Operation Context"
        OpCtx["ecs_query_run_ctx_t<br/>Per-run state"]
        AndCtx["ecs_query_and_ctx_t<br/>And iteration state"]
    end
```

For details, see [Query Execution Engine](#3.3).

Sources: [src/query/types.h:48-117](), [src/query/engine/eval.c:16-19]()

## Iterator API

Iteration is the primary way to access query results. The `ecs_iter_t` structure provides all information needed to access matched entities and components.

### Iteration Pattern

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Query as "ecs_query_t"
    participant Iter as "ecs_iter_t"
    participant Cache as "Cache / Engine"
    
    App->>Query: ecs_query_iter(world, query)
    Query-->>App: ecs_iter_t
    
    loop While has results
        App->>Iter: ecs_query_next(&it)
        
        alt Cached Query
            Iter->>Cache: Get next cached match
            Cache-->>Iter: Table + match data
        else Uncached Query
            Iter->>Cache: Execute query plan
            Cache-->>Iter: Runtime match
        end
        
        Iter-->>App: true (with it.count entities)
        
        loop For each term
            App->>Iter: ecs_field(&it, Type, term_idx)
            Iter-->>App: Component array ptr
        end
        
        App->>App: Process entities[0..count-1]
    end
    
    Iter-->>App: false (no more results)
    App->>Iter: ecs_query_fini(&it)
```

**Iteration Batching:**
Queries iterate table-by-table for cache efficiency. All entities in `it.entities[0..it.count-1]` are from the same table [docs/Systems.md:203-207]().

For details, see [Iterators and Field Access](#3.4).

Sources: [docs/Systems.md:186-221](), [src/query/engine/eval_iter.c:1-145]()

### Field Access Functions

| Function | Purpose | When to Use |
|----------|---------|-------------|
| `ecs_field(it, T, idx)` | Get component array | Regular components [docs/Systems.md:13-14]() |
| `ecs_field_id(it, idx)` | Get matched component ID | Wildcard queries [test/query/src/Basic.c:61]() |
| `ecs_field_src(it, idx)` | Get source entity | Non-this sources [test/query/src/Basic.c:62]() |
| `ecs_field_is_set(it, idx)` | Check if field set | Optional/Not terms [test/query/src/Basic.c:63]() |

Sources: [docs/Systems.md:13-21](), [test/query/src/Basic.c:58-65]()

---

**Key Files Referenced:**
- Query API: [src/query/api.c](), [src/query/validator.c]()
- Internal Types: [src/query/types.h]()
- Execution Engine: [src/query/engine/eval.c](), [src/query/engine/eval_iter.c]()
- Manuals: [docs/Queries.md](), [docs/Systems.md]()

---

# Page: Query Definition and Validation

# Query Definition and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FlecsQueryLanguage.md
- src/addons/parser/tokenizer.c
- src/addons/parser/tokenizer.h
- src/addons/query_dsl/parser.c
- src/query/api.c
- src/query/compiler/compiler_term.c
- src/query/engine/engine.h
- src/query/engine/eval.c
- src/query/engine/eval_iter.c
- src/query/engine/eval_sparse.c
- src/query/engine/eval_tree.c
- src/query/engine/eval_up.c
- src/query/types.h
- src/query/util.c
- src/query/validator.c
- test/core/src/Id.c
- test/query/project.json
- test/query/src/Basic.c
- test/query/src/Cascade.c
- test/query/src/DontFragment.c
- test/query/src/NonFragmentingChildOf.c
- test/query/src/Operators.c
- test/query/src/Parser.c
- test/query/src/Plan.c
- test/query/src/Validator.c
- test/query/src/Variables.c
- test/query/src/main.c

</details>



## Purpose and Scope

This page covers the front-end of the Flecs query system: how queries are specified through descriptors, how terms are structured, what operators are available, and how the validator ensures queries are semantically correct before compilation. This includes the syntax of `ecs_query_desc_t`, the structure of `ecs_term_t`, operator semantics, identifier resolution, and the validation pipeline that catches errors early.

For information about query caching strategies, see Query Caching. For query execution and matching algorithms, see Query Execution Engine. For iterator usage and field access, see Iterators and Field Access.

## Query Definition Pipeline

Queries are defined through descriptors and validated before being compiled into executable queries. The definition and validation pipeline ensures queries are semantically correct and optimizable:

```mermaid
graph TB
    subgraph "Definition Layer"
        StringExpr["Query Expression<br/>(string DSL)"]
        DescInit["ecs_query_desc_t<br/>(descriptor)"]
        TermArray["ecs_term_t[]<br/>(terms)"]
    end
    
    subgraph "Parsing Layer"
        DSLParser["flecs_query_parse_expr<br/>(parser.c)"]
        Tokenizer["flecs_tokenize<br/>(tokenizer.c)"]
        BuildDesc["Build descriptor"]
    end
    
    subgraph "Validation Layer"
        ValidatorCtx["ecs_query_validator_ctx_t"]
        RefFlags["flecs_term_ref_finalize_flags"]
        RefLookup["flecs_term_ref_lookup"]
        TermVerify["flecs_term_verify"]
        PopulateId["flecs_term_populate_id"]
    end
    
    subgraph "Output"
        ValidQuery["Validated Query<br/>(ready for compilation)"]
        ErrorReport["Validation Error<br/>(flecs_query_validator_error)"]
    end
    
    StringExpr --> DSLParser
    DSLParser --> Tokenizer
    DescInit --> TermArray
    Tokenizer --> BuildDesc
    BuildDesc --> TermArray
    
    TermArray --> ValidatorCtx
    ValidatorCtx --> RefFlags
    RefFlags --> RefLookup
    RefLookup --> TermVerify
    TermVerify --> PopulateId
    
    PopulateId --> ValidQuery
    RefFlags -.error.-> ErrorReport
    RefLookup -.error.-> ErrorReport
    TermVerify -.error.-> ErrorReport
```

**Query Definition and Validation Pipeline**

Sources: [src/query/validator.c:1-67](), [src/addons/parser/tokenizer.c:1-240](), [src/query/api.c:73-187]()

## Query Descriptor Structure

The `ecs_query_desc_t` structure defines all parameters needed to create a query. Applications can specify queries using descriptors directly or via the query DSL:

| Field | Type | Purpose |
|-------|------|---------|
| `entity` | `ecs_entity_t` | Entity to associate with query (enables naming) [src/query/api.c:11-15]() |
| `terms` | `ecs_term_t[32]` | Array of query terms (conditions to match) [src/query/api.c:87-95]() |
| `expr` | `const char*` | Query DSL expression (alternative to terms array) [src/query/validator.c:19-23]() |
| `cache_kind` | `ecs_query_cache_kind_t` | Caching policy (None, Auto, All) [src/query/api.c:73-81]() |
| `flags` | `ecs_flags32_t` | Query behavior flags [src/query/api.c:125-130]() |
| `group_by` | `ecs_entity_t` | Component to group results by [src/query/api.c:82-85]() |
| `order_by` | `ecs_order_by_action_t` | Callback to order results [src/query/api.c:82-85]() |

Sources: [src/query/api.c:73-201](), [src/query/validator.c:12-23]()

## Term Structure

Each query term (`ecs_term_t`) represents a single condition. The validator populates the final `id` based on `first` and `second` references.

### Term Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | `ecs_id_t` | Computed component/pair ID (populated by `flecs_term_populate_id`) [src/query/validator.c:323-348]() |
| `first` | `ecs_term_ref_t` | First element (component or relationship) [src/query/validator.c:229-231]() |
| `second` | `ecs_term_ref_t` | Second element (pair target, if applicable) [src/query/validator.c:231-232]() |
| `src` | `ecs_term_ref_t` | Source to match on (defaults to `$this`) [src/query/validator.c:245-250]() |
| `trav` | `ecs_entity_t` | Relationship to traverse (for `up`/`down` modifiers) [src/query/validator.c:234-240]() |
| `oper` | `ecs_oper_kind_t` | Operator: `And`, `Or`, `Not`, `Optional`, etc. [src/query/validator.c:38-42]() |
| `inout` | `ecs_inout_kind_t` | Access modifier: `In`, `Out`, `InOut`, `None` [src/query/validator.c:89-91]() |

### Term Reference Fields (`ecs_term_ref_t`)

Each reference can point to a concrete entity or a variable:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `ecs_id_t` | Entity ID or variable ID with flags [src/query/validator.c:74-79]() |
| `name` | `const char*` | Name for lookup (resolved during validation) [src/query/validator.c:126-130]() |

**Reference Flags:**
- `EcsIsEntity`: Reference is a concrete entity ID [src/query/validator.c:106-107]()
- `EcsIsVariable`: Reference is a query variable (e.g., `$parent`) [src/query/validator.c:92-93]()
- `EcsIsName`: Reference is an unresolved name [src/query/validator.c:181-182]()
- `EcsSelf`, `EcsUp`, `EcsDown`, `EcsCascade`: Traversal modifiers [src/query/validator.c:234-244]()

Sources: [src/query/validator.c:67-112](), [src/query/validator.c:224-255]()

## Operators

Query operators control how terms are evaluated. The `oper` field in `ecs_term_t` determines the logical relationship.

| Operator | Constant | DSL Syntax | Behavior |
|----------|-----------|------------|----------|
| **And** | `EcsAnd` | `,` | Term must match (default) [src/query/validator.c:40-42]() |
| **Or** | `EcsOr` | `\|\|` | Forms or-chain; one term must match [src/query/validator.c:38-39]() |
| **Not** | `EcsNot` | `!` | Term must not match [src/query/types.h:75]() |
| **Optional** | `EcsOptional` | `?` | Term may match; provides data if present [src/query/types.h:72]() |

### Or-Chain Behavior
Terms with `EcsOr` form a contiguous chain. The validator processes these to ensure they are logically sound before the compiler generates instructions like `EcsQueryOr` [src/query/types.h:71]().

Sources: [src/query/validator.c:38-44](), [src/query/types.h:47-117]()

## Term Validation and Finalization

Validation is handled primarily in `src/query/validator.c`. It follows a strict sequence to ensure all identifiers are resolved and flags are consistent.

### 1. Flag Finalization
`flecs_term_ref_finalize_flags` [src/query/validator.c:67-112]() determines if a reference is an entity or a variable.
- Names starting with `$` are automatically marked as `EcsIsVariable` [src/query/validator.c:81-94]().
- Builtin IDs like `EcsThis`, `EcsWildcard`, and `EcsAny` default to variables [src/query/validator.c:98-103]().

### 2. Identifier Resolution
`flecs_term_ref_lookup` [src/query/validator.c:120-222]() performs the lookup:
1. **Special names**: `"#0"` [src/query/validator.c:156-164](), `"this"` [src/query/validator.c:132-136]().
2. **Scoped lookup**: `ecs_lookup_child` [src/query/validator.c:167-169]().
3. **Global lookup**: `ecs_lookup` [src/query/validator.c:171-173]().
4. **Symbol lookup**: `ecs_lookup_symbol` [src/query/validator.c:175-177]().

If `EcsQueryAllowUnresolvedByName` is set, unresolved names are kept as `EcsIsName` instead of failing [src/query/validator.c:179-183]().

### 3. ID Population
`flecs_term_populate_id` [src/query/validator.c:323-348]() merges `first` and `second` into a single `ecs_id_t`. If a `second` element exists, it constructs a pair using `ecs_pair(first, second)`.

Sources: [src/query/validator.c:67-112](), [src/query/validator.c:120-222](), [src/query/validator.c:323-348]()

## Variable Definition

Variables allow queries to join different entities. The system supports both named and anonymous variables.

```mermaid
classDiagram
    class ecs_query_var_t {
        +int8_t kind
        +bool anonymous
        +ecs_var_id_t id
        +ecs_var_id_t table_id
        +const char* name
    }
    class ecs_var_kind_t {
        <<enumeration>>
        EcsVarEntity
        EcsVarTable
    }
    ecs_query_var_t --> ecs_var_kind_t
```
**Variable Structure** [src/query/types.h:30-41]()

- **Entity Variables**: Store a specific entity ID (`EcsVarEntity`) [src/query/types.h:25]().
- **Table Variables**: Store a range/table (`EcsVarTable`) [src/query/types.h:26]().
- **This Variable**: The implicit `$this` variable (ID 0) used for the entities being iterated [src/query/api.c:57-60]().

Sources: [src/query/types.h:24-41](), [src/query/api.c:26-60]()

## Validation Rules and Errors

The validator catches semantic errors before the query reaches the execution engine.

| Rule | Implementation / Check |
|------|-----------------------|
| **No Dead Entities** | `ecs_is_alive` check in `flecs_term_ref_lookup` [src/query/validator.c:211-219]() |
| **Mutually Exclusive Flags** | Cannot set `EcsIsEntity` and `EcsIsVariable` simultaneously [src/query/validator.c:74-79]() |
| **Valid Variable Names** | Cannot contain `..` or start/end with `.` [src/query/validator.c:138-145]() |
| **Caching Constraints** | Uncached queries cannot use `group_by` or `order_by` [src/query/api.c:125-130]() |

### Error Context
When a validation error occurs, `flecs_query_validator_error` [src/query/validator.c:12-65]() generates a diagnostic message. It uses `ecs_strbuf_t` to highlight the specific term index that failed within the expression [src/query/validator.c:30-44]().

Sources: [src/query/validator.c:12-65](), [src/query/validator.c:74-79](), [src/query/validator.c:138-145](), [src/query/api.c:125-130]()

---

# Page: Query Caching

# Query Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/query/cache/cache.c
- src/query/cache/cache.h
- src/query/cache/cache_iter.c
- src/query/cache/cache_iter.h
- src/query/cache/change_detection.c
- src/query/cache/group.c
- src/query/cache/match.c
- src/query/cache/order_by.c
- src/query/engine/trav_down_cache.c
- test/query/src/Cached.c
- test/query/src/GroupBy.c
- test/query/src/Traversal.c

</details>



Query caching is a performance optimization mechanism in Flecs that pre-matches queries with tables and stores the results for fast iteration. This document describes the caching architecture, cache policy decisions, match structure, rematch behavior, and the component monitor system that keeps caches synchronized with world state.

For information about query definition and validation, see Query Definition and Validation. For information about query execution and evaluation strategies, see Query Execution Engine. For information about iteration patterns and field access, see Iterators and Field Access.

## Cache Policy Overview

Queries can operate in cached or uncached mode, controlled by the `cache_kind` field in the query descriptor. The caching policy determines whether the query pre-matches tables at creation time or evaluates them at runtime during iteration.

**Cache Policy Enumeration:**

| Policy | Description |
|--------|-------------|
| `EcsQueryCacheDefault` | Behavior determined by query creation context (typically uncached unless query has entity handle or requires caching) |
| `EcsQueryCacheAuto` | Cache query terms that are cacheable; mixed cached/uncached evaluation |
| `EcsQueryCacheAll` | Require that all query terms can be cached; fails if any term is uncacheable |
| `EcsQueryCacheNone` | No caching; runtime evaluation per iteration |

**Features That Require Caching:**

- `group_by` / `group_by_callback` - Table grouping [src/query/cache/cache.h:95-102]()
- `order_by` / `order_by_callback` - Component ordering [src/query/cache/cache.h:88-93]()
- `EcsQueryDetectChanges` flag - Change detection [src/query/cache/change_detection.c:137-140]()
- Terms with `EcsCascade` flag - Hierarchical cascade queries [src/query/cache/cache.h:103-103]()

Sources: [src/query/cache/cache.c:66-130](), [src/query/cache/cache.h:88-103]()

## Cache Architecture

The query cache stores pre-matched tables in a hierarchical structure organized by groups (if `group_by` is used). Each table is represented by a match object that contains table records, component sources, and field metadata.

```mermaid
graph TB
    subgraph "ecs_query_cache_t"
        QueryCache["ecs_query_cache_t"]
        QueryCache --> Query["query: ecs_query_t*"]
        QueryCache --> Groups["groups: ecs_map_t<br/>map&lt;group_id, ecs_query_cache_group_t&gt;"]
        QueryCache --> TablesMap["tables: ecs_map_t<br/>map&lt;table_id, ecs_query_cache_table_t&gt;"]
        QueryCache --> Allocators["allocators: ecs_query_cache_allocators_t"]
    end
    
    subgraph "ecs_query_cache_group_t"
        Group["ecs_query_cache_group_t"]
        Group --> GroupInfo["info: ecs_query_group_info_t"]
        Group --> TablesVec["tables: ecs_vec_t<br/>vec&lt;ecs_query_cache_match_t&gt;"]
    end
    
    subgraph "ecs_query_cache_match_t"
        Match["ecs_query_cache_match_t"]
        Match --> BaseMatch["base: ecs_query_triv_cache_match_t"]
        Match --> MatchFields["_offset: int32_t<br/>_ids: ecs_id_t*<br/>_sources: ecs_entity_t*"]
        Match --> MonitorFields["_monitor: int32_t*"]
        Match --> Wildcards["wildcard_matches: ecs_vec_t*"]
    end
    
    subgraph "ecs_query_triv_cache_match_t"
        TrivMatch["ecs_query_triv_cache_match_t"]
        TrivMatch --> Table["table: ecs_table_t*"]
        TrivMatch --> Columns["columns: int16_t*"]
        TrivMatch --> SetFields["set_fields: ecs_termset_t"]
    end
    
    Groups -.->|contains| Group
    TablesVec -.->|contains| Match
    Match --> TrivMatch
    TrivMatch --> Table
```

Sources: [src/query/cache/cache.h:26-117](), [src/query/cache/cache.c:36-45]()

## Cache Match Structure

Each cached match represents a table matched by the query. The match stores indices to table columns where components are stored.

**Match Components:**

| Field | Type | Description |
|-------|------|-------------|
| `table` | `ecs_table_t*` | The matched table [src/query/cache/cache.h:27-27]() |
| `columns` | `int16_t*` | Array of column indices for query fields [src/query/cache/cache.h:28-28]() |
| `set_fields` | `ecs_termset_t` | Bitset indicating which optional/not fields are set [src/query/cache/cache.h:29-29]() |
| `_offset` | `int32_t` | Starting point in table for sorted slices [src/query/cache/cache.h:35-35]() |
| `_ids` | `ecs_id_t*` | Resolved IDs for current table (wildcard resolution) [src/query/cache/cache.h:37-37]() |
| `_sources` | `ecs_entity_t*` | Sources of IDs (traversal) [src/query/cache/cache.h:38-38]() |
| `_monitor` | `int32_t*` | Dirty state tracking for change detection [src/query/cache/cache.h:40-40]() |
| `wildcard_matches` | `ecs_vec_t*` | Additional matches for wildcard queries [src/query/cache/cache.h:41-41]() |

**Trivial vs Non-Trivial Matches:**
A trivial cache is used when the query has no wildcards, no traversal, and simple operators. It uses `ecs_query_triv_cache_match_t` to save memory [src/query/cache/cache.c:25-35]().

Sources: [src/query/cache/cache.h:26-42](), [src/query/cache/cache.c:138-143]()

## Change Detection and Monitoring

Cached queries use monitors to detect changes in components matched from outside the table (e.g., parents or singletons).

```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "ecs_world_t"
    participant Monitor as "flecs_query_get_match_monitor"
    participant Dirty as "flecs_table_get_dirty_state"
    
    App->>World: Modify component (ecs_set)
    World->>World: Increment table dirty state
    App->>World: Iterate query (ecs_query_next)
    World->>Monitor: Check if field is monitored
    Monitor->>Dirty: Compare match->_monitor[field] with table->dirty_state
    alt Changed
        World->>World: Mark iterator as changed
    end
```

**Key Functions:**
- `flecs_query_get_match_monitor`: Initializes the monitor array for a match [src/query/cache/change_detection.c:78-140]().
- `flecs_query_check_match_monitor`: Compares stored dirty state with current table state [src/query/cache/change_detection.c:239-272]().
- `flecs_query_update_match_monitor`: Synchronizes the monitor with current table state [src/query/cache/change_detection.c:275-303]().

Sources: [src/query/cache/change_detection.c:1-303]()

## Grouping and Sorting

### Group By
`group_by` assigns tables to groups based on a `group_id` computed by `group_by_callback` [src/query/cache/group.c:31-37]().
- Groups are stored in a linked list `first_group` ordered by ID [src/query/cache/group.c:65-88]().
- Tables are looked up via `cache->tables` map to find their group and index [src/query/cache/cache.h:52-55]().
- `ecs_iter_set_group` restricts iteration to a specific group [src/query/cache/cache.c:70-74]().

### Order By
`order_by` sorts entities across all matched tables.
- Sorting is performed using `qsort` or a custom `sort_table` action [src/query/cache/order_by.c:12-45]().
- The result is a list of `table_slices` stored in the cache [src/query/cache/order_by.c:92-97]().
- Sorting is only triggered if change detection indicates the table or ordered-by component has changed [src/query/cache/cache.c:97-102]().

Sources: [src/query/cache/group.c:1-235](), [src/query/cache/order_by.c:1-228]()

## Cache Iteration

The cache iterator alternates between groups and tables. For wildcard queries, it iterates the `wildcard_matches` vector for each table match.

```mermaid
flowchart TD
    Start["flecs_query_cache_next()"] --> CheckGroup{"End of current group?"}
    CheckGroup -->|Yes| NextGroup["Move to qit->group->next"]
    CheckGroup -->|No| GetMatch["Get ecs_query_cache_match_t"]
    
    GetMatch --> CheckWildcard{"Has wildcard_matches?"}
    CheckWildcard -->|Yes| IterWildcard["Iterate qm->wildcard_matches"]
    CheckWildcard -->|No| ReturnMatch["Return match for table"]
    
    IterWildcard --> ReturnMatch
    NextGroup --> GetMatch
```

**Trivial Iteration:**
`flecs_query_trivial_cache_next` is a specialized path that skips group/wildcard logic for maximum performance [src/query/cache/cache_iter.c:131-161]().

Sources: [src/query/cache/cache_iter.c:40-161](), [src/query/cache/cache_iter.h:11-14]()

## Rematch Behavior

Rematching occurs when the cache needs to be revalidated, typically due to structural changes in the world or ancestry changes.
- `flecs_query_cache_match_next`: Adds a new match for a table [src/query/cache/match.c:151-185]().
- `flecs_query_cache_rematch_next`: Updates existing matches, handling cases where the number of wildcard matches for a table changes [src/query/cache/match.c:189-239]().

Sources: [src/query/cache/match.c:1-239]()

---

# Page: Query Execution Engine

# Query Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/addons/script/vars.c
- src/iter.c
- src/query/api.c
- src/query/compiler/compiler_term.c
- src/query/engine/engine.h
- src/query/engine/eval.c
- src/query/engine/eval_iter.c
- src/query/engine/eval_member.c
- src/query/engine/eval_pred.c
- src/query/engine/eval_sparse.c
- src/query/engine/eval_trav.c
- src/query/engine/eval_tree.c
- src/query/engine/eval_up.c
- src/query/engine/eval_utils.c
- src/query/engine/trav_cache.c
- src/query/engine/trav_cache.h
- src/query/types.h
- src/query/util.c
- src/query/validator.c
- test/query/project.json
- test/query/src/Basic.c
- test/query/src/DontFragment.c
- test/query/src/NonFragmentingChildOf.c
- test/query/src/Variables.c
- test/query/src/main.c

</details>



The Query Execution Engine is responsible for evaluating query operations and retrieving matching entities from the ECS storage. It implements specialized evaluation strategies for different component types and relationship traversal modes, optimizing iteration performance through intelligent caching and direct table access.

For information about query definition and compilation, see [Query Definition and Validation](#3.1). For details on how tables are matched and cached, see [Query Caching](#3.2). For information about the iterator interface and field access, see [Iterators and Field Access](#3.4).

## Execution Strategy Overview

The query execution engine employs different evaluation strategies based on the characteristics of query terms. The engine utilizes a bytecode-like dispatch loop where `ecs_query_op_t` instructions are processed by `flecs_query_dispatch` [src/query/engine/eval.c:16-19]().

| Strategy | Component Type | Characteristics | Primary Use Case |
|----------|---------------|-----------------|------------------|
| **Standard Archetype** | Regular components | Dense storage, direct table column access | Most common components |
| **Sparse Evaluation** | Sparse components (`EcsDontFragment`) | Sparse set storage, entity-based lookup | Union relationships, sparsely populated components |
| **Up Traversal** | Components with `EcsUp` flag | Follows IsA/ChildOf relationships upward | Component inheritance, parent lookups |
| **Trivial Iteration** | Match-only-self queries | Skips complex VM evaluation for simple patterns | High-performance simple queries |
| **Wildcard Matching** | Wildcard pairs | Matches multiple pair targets via table records | Relationship queries |

```mermaid
graph TB
    QueryPlan["ecs_query_op_t[]<br/>Query Plan Operations"]
    
    QueryPlan --> StandardOp["Standard Ops<br/>flecs_query_select()"]
    QueryPlan --> SparseOp["Sparse Ops<br/>flecs_query_sparse_select()"]
    QueryPlan --> UpOp["Up Traversal Ops<br/>flecs_query_up_select()"]
    QueryPlan --> TrivialOp["Trivial Iteration<br/>EcsIterTrivialSearch"]
    
    StandardOp --> TableIter["Table Iteration<br/>ecs_table_t"]
    SparseOp --> SparseSet["Sparse Set Iteration<br/>flecs_sparse_t"]
    UpOp --> TravCache["Traversal Cache<br/>ecs_trav_up_cache_t"]
    
    TableIter --> ColumnAccess["Column Data Access<br/>ecs_table_column_t"]
    SparseSet --> EntityLookup["Entity Lookup<br/>flecs_sparse_get()"]
    
    ColumnAccess --> IterResult["ecs_iter_t Results"]
    EntityLookup --> IterResult
    TrivialOp --> IterResult
```

Sources: [src/query/engine/eval.c:82-93](), [src/query/engine/eval_sparse.c:1-50](), [src/query/engine/eval_iter.c:60-108](), [src/query/types.h:48-117]()

## Query Operation Execution

Queries are compiled into a sequence of operations (`ecs_query_op_t`) that form an execution plan. Each operation has associated context data maintained in `op_ctx` [src/query/types.h:140-141]().

```mermaid
graph LR
    QueryImpl["ecs_query_impl_t<br/>Query Implementation"]
    
    QueryImpl --> Ops["ops<br/>ecs_vec_t<br/>ecs_query_op_t[]"]
    QueryImpl --> OpCtx["op_ctx<br/>void*[]"]
    QueryImpl --> Vars["vars<br/>ecs_query_var_t[]"]
    
    Ops --> OpType1["Op: EcsQueryAnd"]
    Ops --> OpType2["Op: EcsQuerySparse"]
    Ops --> OpType3["Op: EcsQueryUp"]
    
    OpCtx --> Ctx1["ecs_query_and_ctx_t"]
    OpCtx --> Ctx2["ecs_query_sparse_ctx_t"]
    OpCtx --> Ctx3["ecs_query_up_ctx_t"]
    
    Vars --> ThisVar["$this Variable"]
    Vars --> UserVars["Named Variables"]
    
    OpType1 --> Execute["flecs_query_select()"]
    OpType2 --> Execute2["flecs_query_sparse_select()"]
    OpType3 --> Execute3["flecs_query_up_select()"]
```

Sources: [src/query/types.h:136-155](), [src/query/engine/eval.c:21-80](), [src/query/engine/eval_sparse.c:166-220]()

## Trivial Iteration and Optimization

The engine can bypass the full VM dispatch loop if a query is "trivial." This is determined in `flecs_query_iter_constrain` [src/query/engine/eval_iter.c:28-145]().

*   **EcsIterTrivialTest**: Used when testing if a specific entity matches a query [src/query/engine/eval_iter.c:83]().
*   **EcsIterTrivialSearch**: Used for simple queries that only match "self" components without wildcards [src/query/engine/eval_iter.c:113-114]().
*   **EcsIterTrivialSparse**: Optimized path for queries matching a single sparse component [src/query/engine/eval_iter.c:117-118]().

When these flags are set, `ecs_query_next` uses optimized fast-paths that directly access table caches or sparse sets without executing the instruction stream.

Sources: [src/query/engine/eval_iter.c:68-144](), [src/query/engine/eval_iter.c:161-185]()

## Sparse Component Evaluation

Sparse components (marked with `EcsDontFragment`) are evaluated using `flecs_query_sparse_select` [src/query/engine/eval_sparse.c:166](). Unlike archetype components, these are not stored in the table's main data columns.

### Sparse Iteration Process

1.  **Initialize Range**: The engine identifies the entity range to check within a table [src/query/engine/eval_sparse.c:34-48]().
2.  **Check Presence**: It calls `flecs_sparse_get` or `flecs_sparse_has` for each entity in the range [src/query/engine/eval_sparse.c:68-77]().
3.  **Data Retrieval**: If data is requested, it retrieves the pointer from the sparse set via `flecs_field_sparse` [src/iter.c:189-209]().

```mermaid
sequenceDiagram
    participant VM as "Query VM"
    participant Ctx as "ecs_query_sparse_ctx_t"
    participant Sparse as "ecs_sparse_t"
    participant Table as "ecs_table_t"
    
    VM->>Ctx: flecs_query_sparse_select()
    Ctx->>Table: Get entities in range
    loop For each entity
        Ctx->>Sparse: flecs_sparse_get(entity)
        alt Found
            Ctx-->>VM: Yield match
        else Not Found
            Ctx->>Ctx: Continue
        end
    end
```

Sources: [src/query/engine/eval_sparse.c:50-90](), [src/iter.c:189-206]()

## Traversal and Relationship Execution

Traversal operations follow relationships (like `IsA` or `ChildOf`) to find components on other entities.

### Up Traversal
Up traversal searches parents or base entities. The `EcsQueryUp` instruction uses `ecs_trav_up_cache_t` to avoid redundant graph walks [src/query/engine/eval_up.c:10-456]().

### Down Traversal (Cascade)
The `EcsQueryChildren` and `EcsQueryChildrenWc` instructions facilitate downward traversal, typically used for hierarchical processing where order matters [src/query/types.h:105-106]().

Sources: [src/query/types.h:56-60](), [src/query/engine/eval_up.c:1-456]()

## Field and Data Access

Once a match is found, the engine populates `ecs_iter_t`. Data is retrieved lazily or via direct column pointers.

*   **Direct Access**: `ecs_field_w_size` checks if data is in a table column [src/iter.c:106-135]().
*   **Shared Access**: `flecs_field_shared` handles components inherited from other entities or singletons [src/iter.c:142-162]().
*   **Stack Management**: Iterator resources (ids, sources, columns) are allocated from a high-performance stack allocator `iter_stack` to avoid heap fragmentation [src/iter.c:18-34](), [src/iter.c:44-73]().

```mermaid
graph LR
    Iter["ecs_iter_t"]
    
    Iter --> Columns["columns[]<br/>int16_t[]"]
    Iter --> Trs["trs[]<br/>ecs_table_record_t*[]"]
    Iter --> Sources["sources[]<br/>ecs_entity_t[]"]
    
    Columns --> Direct["Direct Table Column"]
    Sources --> Shared["Shared / Inherited Component"]
    
    Direct --> Data["table->data.columns[col].data"]
    Shared --> SharedData["flecs_field_shared()"]
```

Sources: [src/iter.c:36-74](), [src/iter.c:127-162]()

## Execution Flow Summary

The complete query execution flow integrates all strategies:

```mermaid
graph TB
    Start["ecs_query_next()"]
    
    Start --> TrivialCheck["Is Trivial?<br/>EcsIterTrivialSearch"]
    TrivialCheck -->|Yes| TrivialPath["Fast-path table cache iteration"]
    
    TrivialCheck -->|No| VMDispatch["flecs_query_dispatch() loop"]
    
    VMDispatch --> OpAnd["EcsQueryAnd<br/>flecs_query_select()"]
    VMDispatch --> OpUp["EcsQueryUp<br/>flecs_query_up_select()"]
    VMDispatch --> OpSparse["EcsQuerySparse<br/>flecs_query_sparse_select()"]
    
    OpAnd --> Match["Find table matches"]
    OpUp --> Match
    OpSparse --> Match
    
    Match --> Yield["Populate ecs_iter_t<br/>Set it.count, it.entities"]
    Yield --> UserCode["Execute System/Loop"]
```

Sources: [src/query/engine/eval.c:16-151](), [src/query/engine/eval_iter.c:74-144](), [src/iter.c:211-230]()

---

# Page: Iterators and Field Access

# Iterators and Field Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/DesignWithFlecs.md
- docs/FAQ.md
- docs/Manual.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- include/flecs/addons/cpp/impl/iter.hpp
- include/flecs/addons/cpp/iter.hpp
- include/flecs/addons/cpp/mixins/query/impl.hpp
- include/flecs/addons/cpp/utils/iterable.hpp
- src/iter.c

</details>



## Purpose and Scope

This page describes how to use iterators to access query results and retrieve component data. It covers the iterator lifecycle, field access functions, and common iteration patterns. Iterators are the primary mechanism for accessing entities and components that match a query, providing direct access to component arrays stored in tables to enable cache-friendly iteration with minimal indirection.

For information about defining queries, see [Query Definition and Validation](#3.1). For details on internal execution, see [Query Execution Engine](#3.3).

## Iterator Structure and Lifecycle

An iterator is represented by the `ecs_iter_t` structure, which contains all information needed to iterate query results and access component data.

```mermaid
graph TB
    subgraph "Iterator Lifecycle"
        Init["flecs_iter_init()<br/>(internal)"]
        Next["ecs_query_next()<br/>ecs_iter_next()"]
        Access["Field Access Functions<br/>ecs_field(), ecs_field_at()"]
        Fini["ecs_iter_fini()"]
    end
    
    Init --> Next
    Next -->|"has results"| Access
    Access --> Next
    Next -->|"no more results"| Fini
    
    subgraph "Iterator State"
        Valid["EcsIterIsValid flag"]
        Table["it->table<br/>Current archetype"]
        Offset["it->offset<br/>Start row in table"]
        Count["it->count<br/>Number of entities"]
    end
    
    Next -->|"sets"| Valid
    Valid --> Access
    
    subgraph "Field Data"
        FieldIDs["it->ids[index]<br/>Component IDs"]
        Sources["it->sources[index]<br/>Source entities"]
        TRs["it->trs[index]<br/>Table records"]
        Ptrs["it->ptrs[index]<br/>Precomputed pointers"]
    end
    
    Access --> FieldIDs
    Access --> Sources
    Access --> TRs
    Access --> Ptrs
```

Sources: [src/iter.c:36-74](), [src/iter.c:76-102](), [include/flecs/addons/cpp/iter.hpp:68-117]()

### Iterator Initialization

Iterators are initialized by query iteration functions. The initialization allocates storage for field metadata on a stack allocator and sets up the iterator's cursor position.

**Key initialization steps:**
- `flecs_iter_init` allocates `ids`, `sources`, `trs`, and `columns` arrays based on `field_count` using the stage's `iter_stack` [src/iter.c:50-73]().
- Sets the `stack_cursor` to enable rapid restoration during cleanup [src/iter.c:48]().
- Clears the `EcsIterIsValid` flag until the first `next()` call to prevent premature access [src/iter.c:41-42]().

### Iterator Finalization

Iterators must be finalized to release resources. Finalization restores the stack allocator cursor and calls any registered cleanup callbacks.

```c
// Finalizing an iterator in C
ecs_iter_fini(&it);
```

**Key operations:**
- Calls the `it->fini` callback if defined [src/iter.c:79-81]().
- Clears the `EcsIterIsValid` flag [src/iter.c:83]().
- Restores the `iter_stack` cursor to the point before iterator allocation [src/iter.c:99-101]().

Sources: [src/iter.c:76-102]()

## Field Access Functions

Field access functions retrieve component data from the current iterator position. The iterator provides multiple access patterns depending on component storage characteristics.

### Dense Component Access

The `ecs_field()` function (or `ecs_field_w_size()` in C) retrieves a pointer to component data for dense components stored in the table.

**Function signature:**
`void* ecs_field_w_size(const ecs_iter_t *it, size_t size, int8_t index);` [src/iter.c:106-110]()

**Access logic:**
1. Validates that the iterator is valid and the index is within bounds [src/iter.c:111-116]().
2. If `it->ptrs` is set, it returns the pre-cached pointer directly [src/iter.c:127-129]().
3. If the component is in the current table (`column >= 0`), it uses `ECS_ELEM` to calculate the pointer based on the table's column data and `it->offset` [src/iter.c:131-135]().
4. If the component is shared (e.g., from a parent), it calls `flecs_field_shared` [src/iter.c:137]().

**Shared Component Access:**
`flecs_field_shared` performs a lookup on the source entity's record to find the specific table and column containing the data [src/iter.c:142-162]().

Sources: [src/iter.c:106-162]()

### Sparse Component Access

Sparse components are stored separately from the archetype table. Accessing them requires the row index.

**Function signature:**
`void* ecs_field_at_w_size(const ecs_iter_t *it, size_t size, int8_t index, int32_t row);` [src/iter.c:211-215]()

**Access pattern:**
1. Validates iterator and index [src/iter.c:217-222]().
2. Determines the specific entity ID at the given row [src/iter.c:237-240]().
3. Retrieves the component record and accesses the `sparse` set directly [src/iter.c:242-248]().

Sources: [src/iter.c:211-250]()

### Field Metadata and Traits

| Function | Purpose | Implementation Source |
| :--- | :--- | :--- |
| `ecs_field_id` | Get ID matched for field | [src/iter.c:282-294]() |
| `ecs_field_src` | Get source entity (0 for self) | [src/iter.c:315-331]() |
| `ecs_field_is_set` | Check if field is matched | [src/iter.c:252-266]() |
| `ecs_field_is_self` | Check if field is matched on self | [src/iter.c:268-280]() |
| `ecs_field_is_readonly` | Check if field is read-only | [src/iter.c:296-304]() |

## C++ API Wrappers

The C++ API provides the `flecs::iter` struct to wrap the underlying `ecs_iter_t`.

```mermaid
graph LR
    subgraph "C++ Entity Access"
        CppIter["flecs::iter"]
        EntityFunc["iter.entity(row)"]
        SrcFunc["iter.src(index)"]
        IdFunc["iter.id(index)"]
    end
    
    subgraph "C Internal Mapping"
        CEntity["iter_->entities[row]"]
        CSrc["ecs_field_src(iter_, index)"]
        CId["ecs_field_id(iter_, index)"]
    end
    
    EntityFunc --> CEntity
    SrcFunc --> CSrc
    IdFunc --> CId
```

**Key C++ Methods:**
- `iter::count()`: Returns number of entities in current result [include/flecs/addons/cpp/iter.hpp:111-117]().
- `iter::field<T>(index)`: Returns a `flecs::field<T>` wrapper for the component array [include/flecs/addons/cpp/impl/iter.hpp:79-98]().
- `iter::begin()` / `iter::end()`: Support for range-based for loops over rows [include/flecs/addons/cpp/iter.hpp:81-88]().

Sources: [include/flecs/addons/cpp/iter.hpp:68-270](), [include/flecs/addons/cpp/impl/iter.hpp:11-136]()

## Iteration Patterns

### Table-Based Iteration (The "Run" Pattern)
Flecs iteration typically follows a two-level loop. The outer loop iterates through matching tables, and the inner loop iterates through entities in those tables.

```c
void Move(ecs_iter_t *it) {
    // Outer loop: called per table
    Position *p = ecs_field(it, Position, 0);
    Velocity *v = ecs_field(it, Velocity, 1);

    // Inner loop: iterate matched entities in this table
    for (int i = 0; i < it->count; i++) {
        p[i].x += v[i].x;
        p[i].y += v[i].y;
    }
}
```
Sources: [docs/Systems.md:11-21](), [docs/Systems.md:209-221]()

### The "Each" Pattern
The `each` pattern abstracts the inner loop, invoking a callback for every individual entity.

- **C++**: `world.system<Position, Velocity>().each([](Position& p, Velocity& v) { ... });` [docs/Systems.md:47-53]()
- **Implementation**: The `iterable::each` method creates an iterator and uses `_::each_delegate` to invoke the function per entity [include/flecs/addons/cpp/utils/iterable.hpp:33-40]().

## Direct Component Array Access

For maximum performance, Flecs provides direct access to the underlying Data Storage (SoA).

1. **Table Access**: `it->table` provides access to the `ecs_table_t` structure [include/flecs/addons/cpp/impl/iter.hpp:63-65]().
2. **Column Extraction**: `it->columns[index]` stores the index of the column within the table's `data.columns` array [src/iter.c:131-135]().
3. **Pointer Math**: `ECS_ELEM` is used to offset into the raw data buffer based on the component size and entity row [src/iter.c:133-134]().

Sources: [src/iter.c:127-140](), [include/flecs/addons/cpp/impl/iter.hpp:63-76]()

---

# Page: Relationships and Graph Traversal

# Relationships and Graph Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/DesignWithFlecs.md
- docs/FAQ.md
- docs/Manual.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- test/core/src/New_w_Count.c
- test/core/src/Pairs.c

</details>



Relationships enable entities to form directed graphs by establishing typed connections between them. A relationship is expressed as a pair `(Relationship, Target)` where both elements are entity identifiers. This system allows expressing hierarchies, dependencies, inheritance, and arbitrary entity connections without custom data structures.

For query syntax and iteration patterns, see [Queries and Iteration](#3). For relationship storage internals, see [Tables and Archetypes](#2.3). For IsA inheritance specifically, see [Prefabs and Instantiation](#4.3).

## Overview

**Entity Graph Structure**

```mermaid
graph TB
    subgraph "Relationship Primitives"
        Pair["ecs_pair(Relationship, Target)<br/>64-bit Encoded Pair"]
        First["ECS_PAIR_FIRST(id)<br/>Extract Relationship"]
        Second["ECS_PAIR_SECOND(id)<br/>Extract Target"]
    end
    
    subgraph "Graph Operations"
        AddPair["ecs_add_pair()<br/>Create Edge"]
        HasPair["ecs_has_pair()<br/>Test Edge"]
        RemovePair["ecs_remove_pair()<br/>Delete Edge"]
        GetTarget["ecs_get_target()<br/>Navigate Edge"]
    end
    
    subgraph "Built-in Relationships"
        ChildOf["EcsChildOf<br/>Parent-Child Trees"]
        IsA["EcsIsA<br/>Inheritance"]
        DependsOn["EcsDependsOn<br/>Execution Order"]
    end
    
    Pair --> AddPair
    AddPair --> ChildOf
    AddPair --> IsA
    HasPair --> First
    HasPair --> Second
    GetTarget --> ChildOf
```

Sources: [docs/Relationships.md:1-27](), [docs/Relationships.md:95-96]()

Relationships provide several key capabilities:

| Feature | Description | Use Cases |
|---------|-------------|-----------|
| Directed Edges | Connect source entity to target entity | Scene graphs, state machines |
| Pair Storage | Both elements stored in single 64-bit id | Memory efficient, fast matching |
| Wildcards | Match patterns like `(*, Target)` or `(Rel, *)` | Find all connections, cleanup |
| Traversal | Navigate graph with `up`, `cascade` modifiers | Transform hierarchies, prefabs |
| Cleanup Policies | Automatic cascade deletion via `OnDelete` | Reference integrity |

Sources: [docs/Relationships.md:1-20](), [docs/Quickstart.md:213-217]()

## Relationship Pairs

Pairs encode two entity identifiers into a single 64-bit id. The first element is the relationship, the second is the target. This encoding allows pairs to be stored like components in archetype tables while maintaining graph semantics.

**Pair Encoding and Extraction**

```mermaid
graph TB
    subgraph "Pair Creation"
        Rel["Relationship Entity<br/>ecs_entity_t rel"]
        Tgt["Target Entity<br/>ecs_entity_t tgt"]
        Encode["ecs_pair(rel, tgt)<br/>Combine into 64-bit"]
    end
    
    subgraph "Pair Representation"
        PairId["ecs_id_t pair<br/>Encoded Pair ID"]
        HighBits["Upper 32 bits<br/>Relationship ID"]
        LowBits["Lower 32 bits<br/>Target ID"]
    end
    
    subgraph "Pair Extraction"
        IsPair["ECS_IS_PAIR(id)<br/>Test if Pair"]
        GetFirst["ECS_PAIR_FIRST(id)<br/>Extract Relationship"]
        GetSecond["ECS_PAIR_SECOND(id)<br/>Extract Target"]
    end
    
    Rel --> Encode
    Tgt --> Encode
    Encode --> PairId
    
    PairId --> HighBits
    PairId --> LowBits
    
    PairId --> IsPair
    IsPair --> GetFirst
    IsPair --> GetSecond
```

Sources: [docs/Relationships.md:95-114](), [test/core/src/Pairs.c:77-87]()

Basic pair operations:

```c
// Create relationship and entities
ecs_entity_t Likes = ecs_new(world);
ecs_entity_t Bob = ecs_new(world);
ecs_entity_t Alice = ecs_new(world);

// Add pair: Bob Likes Alice
ecs_add_pair(world, Bob, Likes, Alice);

// Check existence
bool exists = ecs_has_pair(world, Bob, Likes, Alice);

// Get target of relationship
ecs_entity_t target = ecs_get_target(world, Bob, Likes, 0);

// Remove pair
ecs_remove_pair(world, Bob, Likes, Alice);
```

Sources: [docs/Relationships.c:34-44](), [test/core/src/Pairs.c:189-209]()

### Wildcard Queries

Wildcards allow matching relationship patterns. Use `EcsWildcard` (or `*` in query strings) to match any relationship or target.

| Pattern | Description | Matches |
|---------|-------------|---------|
| `(Eats, Apples)` | Exact pair | Entities that eat apples |
| `(Eats, *)` | Any target | Entities that eat anything |
| `(*, Apples)` | Any relationship | Entities with any relation to apples |
| `(*, *)` | Any pair | Entities with any relationship pair |

```c
// Find all entities that eat anything
ecs_query_t *q = ecs_query(world, { .expr = "(Eats, *)" });

// Or with the descriptor:
ecs_query_t *q_desc = ecs_query(world, {
    .terms = {{ ecs_pair(Eats, EcsWildcard) }}
});
```

Sources: [docs/Relationships.md:179-186](), [test/core/src/Pairs.c:39-40]()

For details, see [Relationship Pairs](#4.1).

## Hierarchies and Traversal

The `EcsChildOf` relationship creates parent-child hierarchies. Flecs provides traversal modifiers to efficiently query components up and down hierarchy chains.

**Parent-Child Hierarchy**

```mermaid
graph TB
    subgraph "Hierarchy Structure"
        Parent["Parent Entity"]
        Child1["Child Entity 1<br/>(ChildOf, Parent)"]
        Child2["Child Entity 2<br/>(ChildOf, Parent)"]
        Grandchild["Grandchild<br/>(ChildOf, Child1)"]
    end
    
    subgraph "Hierarchy Operations"
        AddChild["ecs_new_w_pair(world, EcsChildOf, parent)"]
        GetTarget["ecs_get_target(entity, EcsChildOf, 0)"]
        Lookup["ecs_lookup(world, 'parent.child')"]
    end
    
    Parent --> Child1
    Parent --> Child2
    Child1 --> Grandchild
    
    AddChild --> Child1
    GetTarget --> Parent
    Lookup --> Child1
```

Sources: [docs/Relationships.md:875-938](), [docs/Quickstart.md:130-140]()

Creating hierarchies:

```c
// Create parent entity
ecs_entity_t parent = ecs_new(world);

// Create child with ChildOf relationship
ecs_entity_t child = ecs_new_w_pair(world, EcsChildOf, parent);

// Named hierarchy for lookup
ecs_entity_t e = ecs_entity(world, { .name = "Bob" });
```

Sources: [docs/Quickstart.md:130-140](), [docs/Quickstart.md:183-184]()

### Traversal Modifiers

Traversal modifiers allow queries to access components from related entities by following relationship paths. Modifiers like `up` and `cascade` are central to scene graph processing.

| Modifier | Behavior | Use Case |
|----------|----------|----------|
| `Self` | Match on source entity (default) | Direct component access |
| `Up` | Traverse up relationship chain | Inherit from parents |
| `Down` | Traverse down to children | Propagate to subtree |
| `Cascade` | Depth-first iteration order | Process by tree level |

Sources: [docs/Queries.md:16-17](), [docs/Queries.md:101-104]()

For details, see [Hierarchies and Traversal](#4.2).

## Prefabs and Instantiation

The `EcsIsA` relationship implements prefab inheritance. Entities with `IsA` pairs automatically share components from their base entity. This enables efficient component reuse and data-driven entity creation.

**Prefab Instantiation Model**

```mermaid
graph TB
    subgraph "Prefab Definition"
        Prefab["Prefab Entity<br/>+EcsPrefab Tag"]
        BaseCmp["Base Components<br/>Position, Health, etc"]
    end
    
    subgraph "Instance Creation"
        Instance["Instance Entity<br/>(IsA, Prefab)"]
        SharedAccess["Shared Component Access<br/>ecs_get() returns prefab data"]
        Override["Override Component<br/>ecs_set() creates local copy"]
    end
    
    Prefab --> BaseCmp
    Prefab -->|"IsA"| Instance
    Instance --> SharedAccess
    Instance --> Override
```

Sources: [docs/DesignWithFlecs.md:12-13](), [docs/FAQ.md:100-104]()

Creating and using prefabs:

```c
// Define prefab
ecs_entity_t SpaceShip = ecs_new(world);
ecs_add(world, SpaceShip, EcsPrefab);
ecs_set(world, SpaceShip, Position, { 10, 20 });

// Create instance - inherits Position
ecs_entity_t my_ship = ecs_new_w_pair(world, EcsIsA, SpaceShip);

// Access inherited component
const Position *p = ecs_get(world, my_ship, Position);
```

Sources: [docs/DesignWithFlecs.md:12-13](), [docs/FAQ.md:100-104]()

For details, see [Prefabs and Instantiation](#4.3).

## Non-Fragmenting Storage

By default, entities with different parents are stored in different tables, causing archetype fragmentation. Non-fragmenting storage stores children contiguously regardless of parent, optimizing for deep hierarchies with many small parent groups.

**Storage Optimization**

```mermaid
graph TB
    subgraph "Standard ChildOf (Fragmenting)"
        Standard1["Table: [Pos, (ChildOf, P1)]"]
        Standard2["Table: [Pos, (ChildOf, P2)]"]
        StandardNote["Many tables, poor cache locality"]
    end
    
    subgraph "Non-Fragmenting Storage"
        NonFrag["Single Table: [Pos, EcsParent]"]
        NonFragNote["One table, sequential iteration"]
    end
    
    Standard1 --> StandardNote
    Standard2 --> StandardNote
    NonFrag --> NonFragNote
```

Sources: [docs/Manual.md:8-9](), [docs/FAQ.md:21-22]()

For details, see [Non-Fragmenting Storage](#4.4).

---

# Page: Relationship Pairs

# Relationship Pairs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- include/flecs/addons/cpp/pair.hpp
- include/flecs/addons/cpp/utils/utils.hpp
- src/observer.c
- src/storage/sparse_storage.c
- test/core/project.json
- test/core/src/New_w_Count.c
- test/core/src/Observer.c
- test/core/src/Pairs.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



## Purpose and Scope

Relationship pairs are the fundamental mechanism in Flecs for creating typed connections between entities. This document focuses on the technical implementation of pairs: their 64-bit encoding scheme, wildcard matching semantics, variable binding in pair queries, and the API surface for pair manipulation.

For hierarchical relationships and graph traversal, see Hierarchies and Traversal. For component inheritance and instantiation, see Prefabs and Instantiation.

## Pair ID Encoding

### 64-Bit ID Structure

A pair ID (`ecs_id_t`) is a 64-bit unsigned integer encoding two entity IDs plus control flags. The encoding uses the following layout:

| Bits | Field | Description |
|------|-------|-------------|
| 63 | `ECS_PAIR` flag | Set to 1 to indicate this ID is a pair |
| 62-32 | Relationship entity ID | First element (relationship type) |
| 31-0 | Target entity ID | Second element (relationship target) |

**Diagram: Pair ID Bit Layout**

```mermaid
graph LR
    PairID["ecs_id_t<br/>(64-bit)"]
    Bit63["Bit 63:<br/>ECS_PAIR (1ull << 63)"]
    RelBits["Bits 62-32:<br/>Relationship<br/>Entity ID"]
    TgtBits["Bits 31-0:<br/>Target<br/>Entity ID"]
    
    PairID --> Bit63
    PairID --> RelBits
    PairID --> TgtBits
```

Sources: [distr/flecs.h:373-381](), [distr/flecs.c:10]()

### Encoding Macros

Flecs provides macros for constructing and deconstructing pair IDs:

**`ecs_pair(relationship, target)`** - Constructs a pair ID from two entity IDs:
```c
ecs_entity_t likes = /* ... */;
ecs_entity_t apples = /* ... */;
ecs_id_t pair = ecs_pair(likes, apples);
// Sets ECS_PAIR flag and packs both IDs into 64 bits
```

**`ECS_PAIR_FIRST(pair_id)`** - Extracts the relationship (first element) from a pair ID.

**`ECS_PAIR_SECOND(pair_id)`** - Extracts the target (second element) from a pair ID.

**`ecs_pair_first(world, pair_id)`** - Extracts the relationship, resolving generation counter for liveness checking.

**`ecs_pair_second(world, pair_id)`** - Extracts the target, resolving generation counter.

Sources: [distr/flecs.h:383-400](), [distr/flecs.c:685-710]()

### ID Flag Combinations

Pair IDs can be combined with additional flags in the upper bits to modify behavior:

| Flag | Bit | Purpose |
|------|-----|---------|
| `ECS_PAIR` | 63 | Marks ID as a pair |
| `ECS_OVERRIDE` | 62 | Component overrides inherited value |
| `ECS_TOGGLE` | 61 | Pair can be enabled/disabled without removal |

These flags are defined as constants in the core API defines.

Sources: [distr/flecs.h:373-381](), [distr/flecs.c:10-13]()

## Pair Manipulation API

### Core Operations

The pair API provides operations for adding, removing, testing, and manipulating pairs on entities. Functions follow the pattern `ecs_<operation>_pair` or `ecs_<operation>_id` (which accepts both components and pairs).

**Diagram: Pair Operation Flow**

```mermaid
graph TD
    AddPair["ecs_add_pair(world, e, Rel, Tgt)"]
    AddId["ecs_add_id(world, e, pair_id)"]
    FindTable["flecs_table_traverse_add()"]
    TableGraph["Table Graph"]
    CommitEntity["flecs_commit()"]
    
    AddPair -->|"Constructs pair ID"| AddId
    AddId --> FindTable
    FindTable --> TableGraph
    TableGraph -->|"Find/create destination table"| CommitEntity
    CommitEntity -->|"Move entity to new table"| NewTable["New Archetype Table"]
```

Sources: [distr/flecs.c:457-478](), [distr/flecs.c:439-455]()

### Adding and Removing Pairs

**`ecs_add_pair(world, entity, relationship, target)`** - Adds a pair to an entity. If the pair already exists, this is a no-op (idempotent). Multiple pairs with the same relationship but different targets coexist on a single entity.

**`ecs_remove_pair(world, entity, relationship, target)`** - Removes a specific pair from an entity.

Implementation: [distr/flecs.c:457-478](), [distr/flecs.c:480-500]()

Sources: [distr/flecs.c:457-500]()

### Setting and Getting Pair Data

When a pair's relationship has an associated component (`EcsComponent`), pair instances can store data. This is stored in the table column corresponding to that specific pair ID.

**`ecs_set_pair(world, entity, Relationship, target, {data})`** - Sets component data for a relationship pair. Adds the pair if it doesn't exist.

**`ecs_get_pair(world, entity, Relationship, target)`** - Retrieves a pointer to the component data for a pair. Returns NULL if the pair doesn't exist or has no data.

```c
typedef struct { float amount; } Likes;
ecs_set_pair(world, bob, Likes, alice, {.amount = 100});
const Likes *l = ecs_get_pair(world, bob, Likes, alice);
```

Sources: [distr/flecs.c:525-586](), [distr/flecs.c:61-68]()

## Wildcard Queries

Wildcards enable pattern matching over sets of pairs, allowing queries to match multiple pair instances without enumerating each target explicitly.

### Wildcard Entities

Flecs defines two wildcard entities:
- **`EcsWildcard` (or `*`)**: Matches any entity in the wildcard position.
- **`EcsAny`**: Matches zero or one entity (used for optional matching).

Sources: [distr/flecs.c:41-42](), [test/core/project.json:18-20]()

### Wildcard Patterns

Wildcards can appear in either position of a pair:

| Pattern | Matches |
|---------|---------|
| `(Rel, EcsWildcard)` | All pairs with relationship `Rel` and any target |
| `(EcsWildcard, Tgt)` | All pairs with any relationship and target `Tgt` |
| `(EcsWildcard, EcsWildcard)` | All pairs on the entity |

**Diagram: Wildcard Query Evaluation**

```mermaid
graph TD
    Query["Query: (Likes, *)"]
    CompRecord["ecs_component_record_t<br/>for pair (Likes, *)"]
    TableCache["Component cache<br/>tables with matching pairs"]
    IterTables["Iterate cached tables"]
    ExtractPair["For each table:<br/>ecs_field_id() extracts<br/>actual pair ID"]
    
    Query --> CompRecord
    CompRecord --> TableCache
    TableCache --> IterTables
    IterTables --> ExtractPair
```

Sources: [src/storage/sparse_storage.c:16-51](), [src/observer.c:47-50]()

## Pair Storage and Indexing

### Component Records for Pairs

Each unique pair pattern has an associated `ecs_component_record_t` that indexes all tables containing that pair. This enables fast lookups and query matching.

**Key fields in `ecs_component_record_t`:**
- `cache`: `ecs_table_cache_t` storing all tables with this pair.
- `sparse`: Sparse storage if the pair is marked with `EcsIdSparse`.
- `flags`: Includes metadata like `EcsIdDontFragment` or `EcsIdExclusive`.

Sources: [distr/flecs.h:493](), [src/storage/sparse_storage.c:8-57]()

### Sparse Storage for Pairs

If a component is marked as `EcsSparse`, it is stored in a `ecs_sparse_t` structure instead of archetype table columns. This is useful for relationships that are rarely present on entities to avoid table fragmentation.

**`flecs_component_sparse_get`**: Retrieves data from the sparse set associated with the component record.
**`flecs_component_sparse_remove`**: Removes an entity's data from the sparse set.

Sources: [src/storage/sparse_storage.c:59-120](), [src/storage/sparse_storage.c:201-220]()

### Table Records

Each table maintains `ecs_table_record_t` entries for every pair it contains. The `column` field indicates where the pair data is stored in the table's SoA (Structure of Arrays) layout.

Sources: [distr/flecs.h:526](), [distr/flecs.c:33-68]()

## Advanced Pair Features

### Exclusive Relationships

Relationships marked with the `EcsExclusive` trait allow only one target per entity. Adding a new pair with the same relationship automatically removes the previous one.

Sources: [src/storage/sparse_storage.c:87-94](), [src/storage/sparse_storage.c:189-199]()

### Non-Fragmenting Pairs

By default, adding a pair creates a new archetype table. If a pair is marked with `EcsDontFragment`, it is stored in sparse storage, allowing entities to stay in the same table regardless of how many such pairs are added.

Sources: [src/storage/sparse_storage.c:18-31](), [test/core/src/Sparse.c:105-106]()

### Observers and Pairs

Observers can trigger on pair events. The system resolves wildcards to specific pairs during event emission.

**`flecs_register_observer_for_id`**: Internal function that sets up observer tracking for specific pair IDs or wildcard patterns.

Sources: [src/observer.c:203-225](), [test/core/src/Observer.c:211-238]()

---

# Page: Hierarchies and Traversal

# Hierarchies and Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/DesignWithFlecs.md
- docs/FAQ.md
- docs/Manual.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- src/datastructures/name_index.c
- src/datastructures/name_index.h
- src/entity_name.c
- src/query/compiler/compiler.c
- src/query/engine/trav_down_cache.c
- test/core/src/Hierarchies.c
- test/core/src/Lookup.c
- test/query/src/Cached.c
- test/query/src/Traversal.c

</details>



## Purpose and Scope

This page covers hierarchical entity relationships in Flecs using the `ChildOf` relationship and query traversal modifiers. It explains how to create parent-child entity structures, query them efficiently, and understand the traversal mechanisms that enable matching components along hierarchical paths.

For general relationship concepts and pair manipulation, see [Relationship Pairs](#4.1). For component inheritance using the `IsA` relationship, see [Prefabs and Instantiation](#4.3). For optimized storage of hierarchical data, see [Non-Fragmenting Storage](#4.4).

## The ChildOf Relationship

The `ChildOf` relationship is a builtin Flecs relationship that establishes parent-child hierarchies between entities. When an entity has a `(ChildOf, Parent)` pair, it becomes a child of the `Parent` entity. This relationship has special cleanup semantics: when a parent entity is deleted, all its children are automatically deleted as well.

### Creating Hierarchies

Hierarchies are created by adding the `ChildOf` relationship pair to entities:

**C API:**
```c
ecs_entity_t parent = ecs_new(world);
ecs_entity_t child = ecs_new_w_pair(world, EcsChildOf, parent);

// Or using the entity descriptor
ecs_entity_t child2 = ecs_entity(world, {
    .parent = parent
});
```

**C++ API:**
```cpp
auto parent = world.entity();
auto child = world.entity().child_of(parent);

// The parent can also be specified in the constructor
auto child2 = world.entity().is_a(parent);
```

The `ChildOf` relationship automatically manages entity lifecycle - deleting a parent recursively deletes all descendants.

**Sources:** [docs/Quickstart.md:876-938](), [docs/Relationships.md:1-100]()

### Hierarchy Diagram

```mermaid
graph TD
    Root["Root Entities"]
    Parent1["Parent Entity"]
    Parent2["Parent Entity"]
    Child1["Child (ChildOf, Parent1)"]
    Child2["Child (ChildOf, Parent1)"]
    Child3["Child (ChildOf, Parent2)"]
    GrandChild1["GrandChild (ChildOf, Child1)"]
    
    Root --> Parent1
    Root --> Parent2
    Parent1 -->|EcsChildOf| Child1
    Parent1 -->|EcsChildOf| Child2
    Parent2 -->|EcsChildOf| Child3
    Child1 -->|EcsChildOf| GrandChild1
    
    Note1["Deleting Parent1\ndeletes Child1, Child2,\nand GrandChild1"]
```

**Sources:** [docs/Quickstart.md:876-938](), [docs/Manual.md:214-288]()

## Path Names and Hierarchical Lookup

Named entities in hierarchies form path structures that enable scoped lookups. Entity names must be unique within their parent's scope, allowing hierarchical addressing similar to file systems.

### Path Construction

The default path separator is `.` in C and `::` in C++. Paths can be absolute (from root) or relative (from a scope):

```c
// C: Create named hierarchy
ecs_entity_t parent = ecs_entity(world, { .name = "parent" });
ecs_entity_t child = ecs_entity(world, {
    .name = "child",
    .parent = parent
});

// Get full path
char *path = ecs_get_path(world, child);
// Returns: "parent.child"
ecs_os_free(path);

// Absolute lookup
ecs_entity_t e = ecs_lookup(world, "parent.child");

// Relative lookup from parent scope
ecs_entity_t e2 = ecs_lookup_from(world, parent, "child");
```

Path lookup uses internal hashmaps for O(1) performance. The naming system is separate from the doc addon's user-friendly names, which do not require uniqueness.

**Sources:** [docs/Quickstart.md:940-1006](), [docs/Manual.md:280-288](), [src/entity_name.c:10-65]()

## Query Traversal Modifiers

Traversal modifiers control how queries match components along hierarchical relationships. They enable matching components on entities reached by following relationship edges, not just on the queried entity itself.

### Traversal Modes

| Modifier | Description | Use Case |
|----------|-------------|----------|
| `Self` | Match component on the entity itself (default) | Direct component access |
| `Up` | Traverse up the hierarchy (toward root) | Inherit from ancestors |
| `Down` | Traverse down the hierarchy (toward leaves) | Access child components |
| `Cascade` | Breadth-first traversal down | Ordered hierarchy processing |

### Self Traversal

The `Self` flag is the default behavior - components are matched directly on entities.

### Up Traversal

The `Up` modifier follows a relationship toward the root, searching ancestor entities for components. This enables component inheritance from parents. In C, this is configured via `ecs_term_t::src.id` [src/query/compiler/compiler.c:162-210]().

```cpp
// C++ syntax for up traversal
auto q = world.query_builder<const Position>()
    .term_at(0).up()
    .build();
```

When a query term has `Up` traversal, the engine walks up the hierarchy until a matching component is found or the root is reached.

**Sources:** [docs/Queries.md:1-500](), [test/query/src/Traversal.c:18-90]()

### Down Traversal

The `Down` modifier searches descendant entities. This is useful for accessing child entity components. It is supported via the `FLECS_QUERY_PLANS` addon which handles advanced traversal [docs/Queries.md:24-27]().

### Cascade Traversal

`Cascade` is a specialized down traversal that orders results breadth-first, ensuring parents are processed before their children. This is critical for transform systems where parent transforms must be calculated before child transforms.

```cpp
// C++ cascade query for transform hierarchy
auto q = world.query_builder<Position, Position>()
    .term_at(1).parent().cascade()
    .build();

q.each([](Position& p, Position& p_parent) {
    // Parent position (p_parent) is guaranteed to be 
    // processed before children
});
```

**Sources:** [docs/Quickstart.md:1008-1086](), [test/query/src/Traversal.c:1-500]()

### Traversal Modifiers Diagram

```mermaid
graph TB
    subgraph "Query Term Configuration"
        Term["ecs_term_t"]
        Term --> SrcConfig["src.id (traversal mode)"]
        Term --> TravConfig["trav (relationship to follow)"]
    end
    
    subgraph "Traversal Modes"
        SrcConfig --> Self["EcsSelf - Match on entity"]
        SrcConfig --> Up["EcsUp - Search ancestors"]
        SrcConfig --> Down["EcsDown - Search descendants"]
        SrcConfig --> Cascade["EcsCascade - Breadth-first descendants"]
    end
    
    subgraph "Example: Position Inheritance"
        Entity["Child Entity"]
        Parent["Parent Entity\n(has Position)"]
        GrandParent["GrandParent Entity\n(has Position)"]
        
        Entity -->|"Up traversal\nvia ChildOf"| Parent
        Parent -->|"Up traversal\nvia ChildOf"| GrandParent
        
        QueryResult["Query finds Position\non GrandParent"]
    end
    
    Up -.->|enables| Entity
    Entity -.->|returns| QueryResult
```

**Sources:** [src/query/compiler/compiler.c:162-210](), [docs/Queries.md:1-500]()

## Traversal Implementation

### Query Compilation and Discovery

During query creation, the compiler discovers variables and traversal requirements. The function `flecs_query_discover_vars` [src/query/compiler/compiler.c:162-210]() analyzes terms to determine if they require table variables or entity variables based on the source and traversal flags.

If a query is not "trivial" (e.g., it uses traversal or wildcards), the engine generates a query plan [src/query/compiler/compiler.c:8-29]().

### Traversal Cache

For `Up` traversal, Flecs maintains a traversal cache. The function `flecs_query_needs_plan` determines if a query can be fully cached or needs runtime evaluation [src/query/compiler/compiler.c:8-29]().

Cached queries (`EcsQueryCacheAll`) require all terms to be cacheable. If a query uses `EcsQueryCacheAuto`, the engine will attempt to cache traversal terms where possible [docs/Queries.md:94-105]().

### Traversal Cache Structure

```mermaid
graph LR
    subgraph "Traversal Cache Implementation"
        Cache["Query Cache"]
        Cache --> Match["flecs_query_match_table"]
        Match --> Trav["Hierarchy Traversal"]
        
        Trav --> UpEval["eval_up.c logic"]
        Trav --> DownEval["trav_down_cache.c logic"]
    end
    
    subgraph "Cache Invalidation"
        Invalidate["Triggers"]
        Invalidate --> AddPair["ChildOf pair added/removed"]
        Invalidate --> CompChange["Component added/removed\non ancestor"]
    end
    
    Cache -.->|"invalidated by"| Invalidate
```

**Sources:** [src/query/compiler/compiler.c:8-29](), [docs/Queries.md:130-140]()

## Traversal Performance Considerations

### Rematching Overhead

Queries with traversal can trigger rematching when hierarchy structures change. This involves re-evaluating which archetypes match the query. Flecs optimizes this by grouping entities with the same components into archetypes, allowing queries to match entire tables at once [docs/Queries.md:53-77]().

### Traversal vs Direct Component Access

Direct component access (`Self`) is the fastest. `Up` traversal adds overhead as the engine must resolve the source entity. However, cached queries minimize this by pre-calculating the source for each matched archetype [docs/Queries.md:70-76]().

**Sources:** [docs/Queries.md:78-93](), [src/query/compiler/compiler.c:8-29]()

## Practical Use Cases

### Transform Hierarchies

The most common use of cascade traversal is transform systems where world-space transforms depend on parent transforms.

### Scene Graph Queries

Hierarchies enable scene graph patterns where entities inherit properties from ancestors. Lookups using `ecs_lookup` or `ecs_get_path` allow navigating this graph by name [src/entity_name.c:10-121]().

**Sources:** [docs/Quickstart.md:1008-1086](), [docs/DesignWithFlecs.md:1-100](), [src/entity_name.c:1-121]()

## Code Entity Reference

### Key Functions and Operations

| Function/Operation | Location | Purpose |
|-------------------|----------|---------|
| `ecs_get_path` | [src/entity_name.c:10-121]() | Recursively construct entity path |
| `flecs_path_append` | [src/entity_name.c:10-65]() | Internal recursive path builder |
| `flecs_query_add_var` | [src/query/compiler/compiler.c:52-133]() | Register variables for traversal |
| `flecs_query_discover_vars`| [src/query/compiler/compiler.c:162-210]() | Discover traversal requirements |
| `EcsChildOf` | Builtin | The ChildOf relationship constant |
| `EcsCascade` | Builtin | Cascade traversal modifier |
| `EcsUp` | Builtin | Up traversal modifier |

**Sources:** [src/entity_name.c:1-121](), [src/query/compiler/compiler.c:1-210]()

### Query Traversal Flow

```mermaid
graph TD
    UserQuery["ecs_query_init"]
    
    UserQuery --> Compiler["flecs_query_discover_vars\nsrc/query/compiler/compiler.c"]
    
    Compiler --> Plan["flecs_query_needs_plan\nsrc/query/compiler/compiler.c"]
    
    Plan --> Cache["Query Cache (if applicable)"]
    
    Cache --> Iter["ecs_query_next"]
    
    Iter --> Traversal["Hierarchy Traversal Logic"]
    
    Traversal --> Result["Matched Entities & Components"]
```

**Sources:** [src/query/compiler/compiler.c:1-210](), [docs/Queries.md:53-93]()

---

# Page: Prefabs and Instantiation

# Prefabs and Instantiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/ComponentTraits.md
- docs/EntitiesComponents.md
- docs/PrefabsManual.md
- include/flecs.h
- src/bootstrap.c
- src/entity.c
- src/stage.c
- src/world.c
- test/core/src/Prefab.c
- test/cpp/src/ComponentLifecycle.cpp

</details>



## Purpose and Scope

Prefabs are entities that serve as templates for creating instances through the `IsA` relationship. This document covers component inheritance mechanisms, override semantics, auto-override behavior, and hierarchical instantiation using tree spawners. The prefab pattern enables memory-efficient entity creation by sharing component data across instances while allowing selective per-instance overrides.

For general information about the `IsA` relationship and relationship pairs, see [Hierarchies and Traversal](#4.2). For query mechanics with inherited components, see [Query Execution Engine](#3.3).

## Overview

Prefabs are entities marked with the `EcsPrefab` tag that serve as templates. Instances are created by adding an `(IsA, PrefabEntity)` pair to an entity. The prefab pattern supports:

- **Component Inheritance**: Instances inherit component values from prefabs without duplicating storage.
- **Selective Override**: Instances can override specific components while inheriting others.
- **Auto-Override**: Components configured with `(OnInstantiate, EcsOverride)` are automatically copied to instances.
- **Hierarchical Instantiation**: The `EcsTreeSpawner` component enables instantiation of prefab hierarchies.

Sources: [src/entity.c:1-7](), [src/world.c:33-35](), [docs/PrefabsManual.md:1-17]()

### Prefab-Instance Relationship Model

```mermaid
graph TB
    Prefab["Prefab Entity<br/>(EcsPrefab tag)"]
    Instance1["Instance 1<br/>(IsA, Prefab)"]
    Instance2["Instance 2<br/>(IsA, Prefab)"]
    Instance3["Instance 3<br/>(IsA, Prefab)<br/>+ Override"]
    
    SharedComponent["Shared Component Data<br/>Defense{50}"]
    OverrideComponent["Overridden Component<br/>Defense{75}"]
    
    Prefab --> SharedComponent
    Instance1 -.inherits.-> SharedComponent
    Instance2 -.inherits.-> SharedComponent
    Instance3 --> OverrideComponent
    Instance3 -.inherits.-> SharedComponent
```

**Prefab Entity-Instance Component Inheritance Model**

Sources: [docs/PrefabsManual.md:18-41](), [src/world.c:63-66]()

## Component Inheritance Mechanism

### Inheritance Lookup Process

Component access for instances follows the logic in `flecs_get_component_ptr` and its internal callers. When an entity with an `IsA` relationship accesses a component it doesn't own, Flecs performs an inheritance traversal.

```mermaid
graph TB
    GetComponent["ecs_get_id(world, entity, id)"]
    CheckLocal{"Has component<br/>locally?"}
    CheckIsA{"Has IsA<br/>relationship?"}
    GetBase["flecs_get_base_component()"]
    RecursiveSearch["Recursive search<br/>up IsA chain"]
    ReturnPtr["Return component<br/>ptr"]
    ReturnNull["Return NULL"]
    
    GetComponent --> CheckLocal
    CheckLocal -->|Yes| ReturnPtr
    CheckLocal -->|No| CheckIsA
    CheckIsA -->|Yes| GetBase
    CheckIsA -->|No| ReturnNull
    GetBase --> RecursiveSearch
    RecursiveSearch --> ReturnPtr
```

**Component Inheritance Lookup Flow**

The implementation uses the following code paths:

| Function | Location | Responsibility |
|----------|----------|----------------|
| `flecs_get_component_ptr` | [src/entity.c:29-55]() | Primary entry for component pointer resolution. |
| `flecs_get_component` | [src/entity.c:57-64]() | Wrapper to return raw pointer from component record. |
| `flecs_table_get_component` | [src/entity.c:16-27]() | Accesses component data directly from table columns. |

Sources: [src/entity.c:16-64](), [src/world.c:65-65]()

### Inheritance Rules

Component inheritance is controlled by the `OnInstantiate` trait, configured as a relationship pair. These traits are registered as flags on the component record during bootstrap.

| Trait | Symbol | Behavior |
|-------|--------|----------|
| Inherit | `EcsInherit` | Component is inherited from prefab (default). |
| Override | `EcsOverride` | Component is auto-copied to instance on creation. |
| DontInherit | `EcsDontInherit` | Component is not inherited. |

Example configuration in C:
```c
// Configure Position to auto-override
ecs_add_pair(world, ecs_id(Position), EcsOnInstantiate, EcsOverride);

// Create prefab
ecs_entity_t prefab = ecs_new_w_id(world, EcsPrefab);
ecs_set(world, prefab, Position, {10, 20});

// Instantiate - Position is automatically copied to instance
ecs_entity_t instance = ecs_new_w_pair(world, EcsIsA, prefab);
```

Sources: [src/world.c:51-56](), [src/bootstrap.c:193-238](), [test/core/src/Prefab.c:63-83]()

## Component Override Semantics

### Shared vs. Owned Components

When an instance overrides a component, it moves from an archetype that inherits the component to one that explicitly contains it.

```mermaid
graph LR
    subgraph "Shared (Inherited)"
        PrefabTable["Prefab Table<br/>[EcsPrefab, Defense]"]
        PrefabData["Defense{50}"]
        PrefabTable --> PrefabData
    end
    
    subgraph "Instance 1 (Shared)"
        I1Table["Instance Table<br/>[(IsA,Prefab)]"]
        I1Record["Entity Record"]
        I1Table --> I1Record
        I1Record -.reads.-> PrefabData
    end
    
    subgraph "Instance 2 (Override)"
        I2Table["Instance Table<br/>[(IsA,Prefab), Defense]"]
        I2Data["Defense{75}<br/>(owned)"]
        I2Record["Entity Record"]
        I2Table --> I2Record
        I2Table --> I2Data
    end
```

**Component Storage: Shared vs. Overridden**

Sources: [src/entity.c:118-159](), [docs/PrefabsManual.md:200-206]()

### Auto-Override Mechanism

The `ECS_AUTO_OVERRIDE` flag can be applied to a component ID to force an override when creating an instance. This is often used for components that should always be unique per instance (like `Velocity`).

Implementation of entity movement during commit (adding components or IsA pairs) triggers the transition:
1. `flecs_move_entity` handles the physical move between tables [src/entity.c:118-159]().
2. `flecs_commit` coordinates the journal and table traversable flags [src/entity.c:161-212]().

Sources: [src/world.c:11-11](), [src/entity.c:161-212](), [test/core/src/Prefab.c:162-175]()

## Hierarchical Instantiation with Tree Spawners

### Tree Spawner Component

The `EcsTreeSpawner` component enables automatic instantiation of prefab hierarchies. It is a builtin component registered during world initialization.

```mermaid
graph TB
    TreeSpawner["EcsTreeSpawner Component"]
    Prefab["Prefab Entity<br/>(EcsPrefab, EcsTreeSpawner)"]
    Child1["Child 1<br/>(ChildOf, Prefab)"]
    Child2["Child 2<br/>(ChildOf, Prefab)"]
    
    Prefab --> Child1
    Prefab --> Child2
```

**EcsTreeSpawner Component Structure**

Sources: [src/world.c:20-20](), [src/world.c:33-34]()

## OnInstantiate Trait System

### Trait Implementation

The `OnInstantiate` relationship pair controls inheritance behavior through component record flags. The `flecs_register_flag_for_trait` function is responsible for translating these traits into internal flags.

| Code Element | Location | Purpose |
|--------------|----------|---------|
| `EcsInherit` | [src/world.c:54-54]() | Relationship target for inheritance. |
| `EcsOverride` | [src/world.c:53-53]() | Relationship target for auto-override. |
| `EcsDontInherit` | [src/world.c:56-56]() | Relationship target to block inheritance. |
| `flecs_register_flag_for_trait` | [src/bootstrap.c:177-238]() | Sets internal flags like `EcsIdOnInstantiateInherit` on component records. |

Sources: [src/world.c:51-56](), [src/bootstrap.c:177-238]()

## Implementation Architecture

### Storage Layer Implementation

Key data structures used in the implementation of prefabs and instantiation:

| Structure | File | Purpose |
|-----------|------|---------|
| `ecs_record_t` | [src/entity.c:94-116]() | Maps an entity to its current table and row. |
| `ecs_table_t` | [src/entity.c:16-27]() | Stores component data in SoA format. |
| `ecs_stage_t` | [src/stage.c:89-118]() | Buffers mutations (like `IsA` additions) in multithreaded mode. |

Sources: [src/entity.c:94-116](), [src/stage.c:89-118]()

### Lifecycle and Staging

When creating entities or instantiating prefabs in multithreaded mode, operations are deferred to a stage.
- `ecs_stage_new` creates a new stage for buffering [src/stage.c:174-183]().
- `flecs_stage_merge` flushes these operations back to the main world [src/stage.c:20-64]().
- `flecs_new_id` is thread-safe as it uses atomic increments for ID generation [src/entity.c:66-92]().

Sources: [src/stage.c:20-64](), [src/stage.c:174-183](), [src/entity.c:66-92]()

## Integration with Core Systems

### Query System Integration

Queries by default ignore entities with the `EcsPrefab` tag. This is handled by the query engine matching logic. To match prefabs, the `EcsPrefab` tag must be explicitly included in the query terms.

Sources: [docs/PrefabsManual.md:109-153](), [src/world.c:34-34]()

### Component Lifecycle Hooks

Instantiation triggers component lifecycle hooks (ctors, dtors, copy, move).
- **Copy**: Triggered when a component is overridden from a prefab [test/cpp/src/ComponentLifecycle.cpp:134-168]().
- **Ctor**: Triggered when a new component is added locally to an instance [test/cpp/src/ComponentLifecycle.cpp:21-38]().

Sources: [test/cpp/src/ComponentLifecycle.cpp:21-38](), [test/cpp/src/ComponentLifecycle.cpp:134-168]()

---

# Page: Non-Fragmenting Storage

# Non-Fragmenting Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- src/commands.c
- src/commands.h
- src/entity.h
- src/observer.c
- src/on_delete.c
- src/query/api.c
- src/query/compiler/compiler_term.c
- src/query/engine/engine.h
- src/query/engine/eval.c
- src/query/engine/eval_iter.c
- src/query/engine/eval_sparse.c
- src/query/engine/eval_tree.c
- src/query/engine/eval_up.c
- src/query/types.h
- src/query/util.c
- src/query/validator.c
- src/storage/component_index.c
- src/storage/non_fragmenting_childof.c
- src/storage/sparse_storage.c
- src/world.h
- test/core/project.json
- test/core/src/Commands.c
- test/core/src/NonFragmentingChildOf.c
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c
- test/query/project.json
- test/query/src/Basic.c
- test/query/src/DontFragment.c
- test/query/src/NonFragmentingChildOf.c
- test/query/src/Variables.c
- test/query/src/main.c

</details>



## Overview

Non-Fragmenting Storage is an optimization mechanism that prevents table fragmentation for hierarchical relationships. When multiple entities share the same parent in a `ChildOf` relationship, traditional archetype storage would create separate tables for each unique parent. Non-fragmenting storage centralizes these entities in an ordered list, significantly reducing memory overhead and improving iteration performance for hierarchical queries.

This page covers the storage mechanism, data structures, and operations for non-fragmenting `ChildOf` relationships, primarily driven by the `EcsDontFragment` trait and the `EcsParent` component.

**Sources**: [src/storage/non_fragmenting_childof.c:1-260](), [test/core/src/NonFragmentingChildOf.c:1-112]()

## Motivation and Problem Statement

### The Fragmentation Problem

In standard archetype storage, adding a `(ChildOf, Parent)` pair to an entity creates a unique table signature. Consider 1000 entities with different parents but identical component sets:

```
Entity 1: [Position, Velocity, (ChildOf, ParentA)]  → Table 1
Entity 2: [Position, Velocity, (ChildOf, ParentB)]  → Table 2
...
Entity 1000: [Position, Velocity, (ChildOf, ParentZ)] → Table 1000
```

This creates 1000 separate tables, each with potentially just one entity, leading to:
- **Memory fragmentation**: Each table has overhead for metadata and column storage.
- **Query performance degradation**: Queries must iterate over many small tables.
- **Cache inefficiency**: Poor spatial locality when iterating entities.

### The Non-Fragmenting Solution

Non-fragmenting storage replaces the `(ChildOf, Parent)` pair with an `EcsParent` component that stores the parent entity as data. Children are tracked in a centralized ordered list rather than being partitioned into tables by parent ID.

```
All Entities: [Position, Velocity, EcsParent{parent}] → Single Table
Parent Tracking: ordered_children vector [e1, e2, ..., e1000]
```

**Sources**: [src/storage/non_fragmenting_childof.c:1-50](), [distr/flecs.c:443-462]()

## Architecture

### Component Model

```mermaid
graph TB
    subgraph "Traditional ChildOf"
        E1["Entity 1"]
        E2["Entity 2"]
        T1["Table: [Pos, (ChildOf, P1)]"]
        T2["Table: [Pos, (ChildOf, P2)]"]
        E1 --> T1
        E2 --> T2
    end
    
    subgraph "Non-Fragmenting ChildOf"
        E3["Entity 3"]
        E4["Entity 4"]
        T3["Table: [Pos, EcsParent]"]
        P["Parent Entity"]
        OC["ordered_children: [e3, e4]"]
        E3 --> T3
        E4 --> T3
        P --> OC
        OC -.stores.-> E3
        OC -.stores.-> E4
    end
```
**Diagram: Traditional vs Non-Fragmenting Storage Models**

**Sources**: [src/storage/non_fragmenting_childof.c:1-32](), [distr/flecs.c:256-260]()

### Data Structures

The non-fragmenting system relies on several interconnected data structures:

| Structure | Location | Purpose |
|-----------|----------|---------|
| `EcsParent` | Component | Stores parent entity as component data. |
| `ordered_children` | `ecs_pair_record_t` | Vec of child entity IDs in order. |
| `children_tables` | `ecs_pair_record_t` | Map of tables containing children for a specific parent. |
| `ecs_parent_record_t` | Map value | Tracks entities per table for a parent. |
| `non_fragmenting` | `ecs_component_record_t` | Linked list of non-fragmenting IDs in the world. |

**Sources**: [distr/flecs.c:443-475](), [src/storage/non_fragmenting_childof.c:4-32]()

### Storage Hierarchy

```mermaid
graph TB
    CR["ecs_component_record_t<br/>for (ChildOf, Parent)"]
    PR["ecs_pair_record_t"]
    OC["ordered_children<br/>ecs_vec_t"]
    CT["children_tables<br/>ecs_map_t"]
    
    CR -->|"pair"| PR
    PR -->|"ordered_children"| OC
    PR -->|"children_tables"| CT
    
    OC --> E1["ecs_entity_t"]
    OC --> E2["ecs_entity_t"]
    OC --> E3["ecs_entity_t"]
    
    CT --> TPR1["table_id → ecs_parent_record_t"]
    CT --> TPR2["table_id → ecs_parent_record_t"]
    
    TPR1 -.contains.-> REC["entity: first_entity<br/>count: num_entities"]
```
**Diagram: Non-Fragmenting Storage Data Structure Hierarchy**

**Sources**: [src/storage/non_fragmenting_childof.c:4-32](), [distr/flecs.c:443-475]()

## Core Operations

### Adding a Child

When setting `EcsParent{parent}` on an entity, Flecs uses the non-fragmenting path if the component has the `EcsDontFragment` trait.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "ecs_world_t"
    participant CR as "Component Record"
    participant OC as "ordered_children"
    participant CT as "children_tables"
    
    App->>World: ecs_set(child, EcsParent, {parent})
    World->>CR: flecs_add_non_fragmenting_child_w_records
    CR->>OC: flecs_ordered_entities_append(child)
    OC->>OC: ecs_vec_append(child)
    CR->>CT: flecs_add_non_fragmenting_child_to_table
    CT->>CT: Update ecs_parent_record_t
```
**Diagram: Adding a Non-Fragmenting Child Sequence**

The key function `flecs_add_non_fragmenting_child_to_table` tracks the first entity in the table for this parent and the total count.

**Sources**: [src/storage/non_fragmenting_childof.c:4-32](), [src/storage/non_fragmenting_childof.c:143-194]()

### Removing a Child

Removing a child involves updating both the ordered list and table tracking:

```mermaid
graph TB
    REMOVE["ecs_remove(child, EcsParent)"]
    UNPARENT["flecs_non_fragmenting_childof_unparent"]
    REMOVE_OC["flecs_ordered_entities_remove"]
    REMOVE_TABLE["flecs_remove_non_fragmenting_child_from_table"]
    
    REMOVE --> UNPARENT
    UNPARENT --> REMOVE_OC
    UNPARENT --> REMOVE_TABLE
    
    REMOVE_OC --> FIND["Find child in ordered_children"]
    FIND --> SWAP["Swap with last element"]
    SWAP --> POP["ecs_vec_remove_last"]
    
    REMOVE_TABLE --> DECREMENT["Decrement count in ecs_parent_record_t"]
    DECREMENT --> CHECK{"count == 0?"}
    CHECK -->|Yes| CLEANUP["Remove table from children_tables"]
```
**Diagram: Removing a Child Operation Flow**

**Sources**: [src/storage/non_fragmenting_childof.c:34-67](), [src/storage/non_fragmenting_childof.c:143-194]()

### Reparenting

Reparenting moves a child from one parent to another efficiently. The `flecs_non_fragmenting_childof_reparent` function handles this atomically to maintain consistency between the `ordered_children` vectors of both the old and new parent.

**Sources**: [src/storage/non_fragmenting_childof.c:91-141](), [test/core/src/NonFragmentingChildOf.c:186-217]()

## Table Tracking

### Parent Record Structure

Each parent maintains a map of tables containing its children via `ecs_parent_record_t`:

```c
typedef struct ecs_parent_record_t {
    uint32_t entity;  // First entity in table (if count == 1), else 0
    uint32_t count;   // Number of entities in table for this parent
} ecs_parent_record_t;
```

**Sources**: [src/storage/non_fragmenting_childof.c:4-32]()

### Disabled and Prefab Tracking

The `ecs_pair_record_t` tracks special table types to optimize queries:
- `disabled_tables`: Count of tables with the `EcsDisabled` flag.
- `prefab_tables`: Count of tables with the `EcsIsPrefab` flag.

**Sources**: [distr/flecs.c:456-459](), [src/storage/non_fragmenting_childof.c:20-26]()

## Integration with Event System

### Event Propagation Optimization

The observable system has special-case handling for non-fragmenting `ChildOf` to avoid iterating all child tables during event propagation.

```mermaid
graph TB
    EVENT["Event Emission"]
    CHECK{"ChildOf with<br/>non-fragmenting?"}
    ORDERED["Iterate ordered_children"]
    TABLES["Iterate children_tables"]
    
    EVENT --> CHECK
    CHECK -->|Yes| ORDERED
    CHECK -->|No| TABLES
    
    ORDERED --> E1["Entity 1"]
    ORDERED --> E2["Entity 2"]
    ORDERED --> EN["Entity N"]
```
**Diagram: Event Propagation Path Selection**

**Sources**: [src/observer.c:141-153](), [src/observer.c:170-201]()

## Performance Characteristics

### Memory Overhead

| Traditional ChildOf | Non-Fragmenting ChildOf |
|---------------------|-------------------------|
| One table per unique parent | One table for all entities with `EcsParent`. |
| Table metadata × N parents | Single table metadata + parent tracking records. |
| ~1-2 KB per table overhead | Vec + Map overhead per parent. |

### Iteration Performance

| Operation | Traditional | Non-Fragmenting |
|-----------|-------------|-----------------|
| Iterate all children | O(M table lookups + N entities) | O(N entities) direct access. |
| Find children of parent | O(1) table lookup + O(K entities) | O(1) vec access + O(K entities). |
| Event propagation | O(M tables) | O(N children) from vec. |

**Sources**: [src/storage/non_fragmenting_childof.c:4-150](), [test/core/src/NonFragmentingChildOf.c:30-97]()

## Usage Patterns

### Enabling Non-Fragmenting Hierarchies

Entities can be assigned to a parent using the `EcsParent` component. If the parent entity has `EcsOrderedChildren`, the children will be tracked in the ordered list.

```c
ecs_entity_t parent = ecs_new(world);
ecs_add_id(world, parent, EcsOrderedChildren);

ecs_entity_t child = ecs_new(world);
ecs_set(world, child, EcsParent, {parent});
```

### Retrieving Ordered Children

```c
ecs_entities_t children = ecs_get_ordered_children(world, parent);
for (int i = 0; i < children.count; i++) {
    ecs_entity_t child = children.ids[i];
}
```

**Sources**: [test/core/src/NonFragmentingChildOf.c:30-97](), [src/storage/non_fragmenting_childof.c:210-260]()

---

# Page: Systems and Pipeline

# Systems and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/DesignWithFlecs.md
- docs/FAQ.md
- docs/Manual.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- include/flecs/addons/http.h
- include/flecs/addons/rest.h
- src/addons/pipeline/pipeline.c
- src/addons/pipeline/pipeline.h
- src/addons/pipeline/worker.c
- src/addons/rest.c
- src/addons/system/system.c
- test/addons/project.json
- test/addons/src/Pipeline.c
- test/addons/src/Rest.c
- test/addons/src/main.c

</details>



This document covers the system and pipeline functionality in Flecs, which provides automated scheduling and execution of queries with callbacks. Systems are queries combined with functions that can be invoked manually or automatically scheduled within a pipeline. Pipelines organize systems into ordered execution phases and manage synchronization points for deferred operations.

For information about creating and using queries directly, see [Queries and Iteration](#3). For information about event-driven reactive behavior, see [Observers and Events](#6). For multithreading details specific to query execution, see [Multithreading and Staging](#5.3).

## Overview

A system combines three core elements:
1. A **query** that matches entities with specific components.
2. A **callback function** (`ecs_iter_action_t`) invoked with matching entities [[src/addons/system/system.c:108-109]]().
3. **Ordering information** that determines when the system executes [[docs/Systems.md:116-117]]().

Systems can be executed manually via `ecs_run` [[src/addons/system/system.c:187-201]]() or automatically by adding them to a pipeline. The pipeline addon schedules systems based on their assigned phase and declaration order, automatically inserting synchronization points where needed to merge deferred operations [[src/addons/pipeline/pipeline.c:131-216]]().

**Sources:** [docs/Systems.md:1-185](), [src/addons/system/system.c:22-163](), [src/addons/pipeline/pipeline.c:6-11]()

## System Definition

### Basic System Creation
Systems are created by specifying a query descriptor and a callback function. The callback receives an `ecs_iter_t` iterator containing matched entities and component arrays.

```mermaid
graph TB
    subgraph "System Definition Space"
        SystemDesc["ecs_system_desc_t"]
        QueryDesc["ecs_query_desc_t"]
        Callback["ecs_iter_action_t"]
        Phase["EcsOnUpdate / EcsPreUpdate"]
    end
    
    subgraph "Code Entity Space"
        SystemEntity["ecs_entity_t (System)"]
        SystemData["ecs_system_t"]
        QueryObj["ecs_query_t"]
        DependsOn["(DependsOn, Phase)"]
    end
    
    SystemDesc -->|contains| QueryDesc
    SystemDesc -->|contains| Callback
    
    SystemEntity -->|has| SystemData
    SystemData -->|owns| QueryObj
    SystemEntity -->|has relationship| DependsOn
```
**Diagram: System Definition and Code Entities**

Systems are entities with the `ecs_system_t` component, which stores the query and callback [[src/addons/system/system.c:13-18]]().

**Sources:** [docs/Systems.md:1-81](), [src/addons/system/system.c:168-201](), [src/addons/system/system.h:1-20]()

### System Callbacks and Iteration
System callbacks follow the same iteration pattern as queries. The engine handles the table iteration and invokes the `action` callback [[src/addons/system/system.c:107-152]]().

```mermaid
sequenceDiagram
    participant Pipeline as "ecs_progress"
    participant System as "ecs_run_system"
    participant Query as "ecs_query_next"
    participant Callback as "system_data->action"
    
    Pipeline->>System: Invoke system
    System->>Query: Iterate matched tables
    loop For each table
        Query->>Callback: Invoke callback(it)
        Note right of Callback: User logic: p[i].x += v[i].x
    end
    Callback-->>Pipeline: Return interrupted_by
```
**Diagram: System Execution Flow**

**Sources:** [docs/Systems.md:186-221](), [src/addons/system/system.c:84-163]()

For details on defining queries and managing system lifecycles, see [System Definition](#5.1).

## Pipeline and Phases

### Pipeline Architecture
A pipeline is an entity that manages the execution of systems. The default pipeline includes built-in phases like `EcsOnUpdate`, `EcsPostUpdate`, and `EcsPreFrame` [[docs/Systems.md:116-147]]().

| Phase | Built-in Constant | Purpose |
|-------|-------------------|---------|
| Pre Frame | `EcsPreFrame` | Preparation before logic |
| On Update | `EcsOnUpdate` | Main game logic |
| Post Update| `EcsPostUpdate` | Corrections/cleanup |

**Sources:** [docs/Systems.md:116-147](), [src/addons/pipeline/pipeline.c:1-11]()

### System Ordering and Sync Points
The pipeline analyzes component access (`[in]`, `[out]`) to determine when sync points (merges) are needed [[src/addons/pipeline/pipeline.c:131-216]](). If a system writes to a component that a subsequent system reads, a merge is automatically inserted [[src/addons/pipeline/pipeline.c:152-160]]().

```mermaid
graph LR
    subgraph "Pipeline Execution"
        S1["SysA: Write Position"]
        Sync["Sync Point (Merge)"]
        S2["SysB: Read Position"]
    end
    
    S1 --> Sync
    Sync --> S2
```
**Diagram: Automatic Sync Point Insertion**

**Sources:** [src/addons/pipeline/pipeline.c:57-101](), [test/addons/src/Pipeline.c:70-99]()

For details on phase hierarchy and ordering logic, see [Pipeline and Phases](#5.2).

## Multithreading and Staging

### Thread Execution
Flecs supports multithreaded system execution via worker threads or tasks [[src/addons/system/system.c:102-105]](). When running multithreaded, each thread has its own stage (`ecs_stage_t`) to defer operations [[src/addons/system/system.c:76-80]]().

**Sources:** [src/addons/system/system.c:168-185](), [test/addons/src/main.c:59-65]()

### Staging Behavior
Operations like `ecs_add` or `ecs_set` performed inside a system are deferred to a stage to ensure thread safety [[src/addons/system/system.c:179-184]](). These changes are merged back to the main world at the next sync point [[src/addons/pipeline/pipeline.c:154-160]]().

For details on worker coordination and staging, see [Multithreading and Staging](#5.3).

## Timer and Periodic Systems

Systems can be rate-limited or set to run at specific intervals using `EcsTickSource` [[src/addons/system/system.c:41-45]](). The system check logic determines if enough time has elapsed before invoking the callback [[src/addons/system/system.c:48-50]]().

```c
// Example timer logic in system execution
if (tick_source) {
    const EcsTickSource *tick = ecs_get(world, tick_source, EcsTickSource);
    if (tick && !tick->tick) {
        return 0; // Don't run system yet
    }
}
```
[[src/addons/system/system.c:41-50]]()

For details on rate limiting and time management, see [Timer and Periodic Systems](#5.4).

---

# Page: System Definition

# System Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/flecs_c.h
- include/flecs/addons/http.h
- include/flecs/addons/module.h
- include/flecs/addons/rest.h
- include/flecs/addons/system.h
- include/flecs/addons/timer.h
- src/addons/pipeline/pipeline.c
- src/addons/pipeline/pipeline.h
- src/addons/pipeline/worker.c
- src/addons/rest.c
- src/addons/system/system.c
- src/addons/timer.c
- test/addons/project.json
- test/addons/src/Pipeline.c
- test/addons/src/Rest.c
- test/addons/src/SystemMisc.c
- test/addons/src/Timer.c
- test/addons/src/main.c

</details>



## Purpose and Scope

This page covers the technical implementation of creating and defining systems in Flecs. A system is a query combined with a callback function that operates on matched entities. This page focuses on system creation APIs, callback patterns, iteration modes, context management, and system lifecycle.

For scheduling systems in pipelines, see Pipeline and Phases (5.2). For multithreaded execution, see Multithreading and Staging (5.3). For rate-limited execution, see Timer and Periodic Systems (5.4).

## System Architecture

A Flecs system consists of an entity with the `ecs_system_t` component, which stores the query, callback, and execution state.

```mermaid
graph TB
    System["ecs_system_t<br/>System Entity"]
    Query["ecs_query_t<br/>System Query"]
    Callback["System Callback<br/>ecs_iter_action_t"]
    RunAction["Run Action<br/>ecs_run_action_t"]
    Context["System Context<br/>ctx / callback_ctx / run_ctx"]
    
    System -->|"contains"| Query
    System -->|"invokes"| Callback
    System -->|"manages"| RunAction
    System -->|"provides"| Context
    
    Query -->|"matches"| Tables["Matched Tables<br/>(Archetypes)"]
    Callback -->|"receives"| Iterator["ecs_iter_t<br/>Iterator State"]
    Iterator -->|"provides access to"| Tables
    Iterator -->|"provides access to"| Context
    Iterator -->|"provides"| DeltaTime["delta_time<br/>Frame Time"]
```

**System Architecture Overview**

The system entity holds the query and callback together. During execution, the query identifies matching archetypes, and the callback is invoked once per archetype (or per entity depending on the API used) with an iterator providing access to component data.

Sources: [include/flecs/addons/system.h:139-198](), [src/addons/system/system.c:13-18]()

## System Creation Flow

Systems are created using `ecs_system_init`, which processes a descriptor to configure the system entity and its underlying query.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "ecs_system_init"
    participant QueryAPI as "ecs_query_init"
    participant EntityAPI as "ecs_entity_init"
    participant World as "World / Stage"
    
    App->>API: "ecs_system_init(world, &desc)"
    API->>EntityAPI: "Initialize system entity"
    EntityAPI-->>API: "ecs_entity_t"
    
    API->>QueryAPI: "Create query from desc.query"
    QueryAPI-->>API: "ecs_query_t*"
    
    alt Interval/Rate set
        API->>World: "Initialize EcsTickSource"
    end
    
    API->>World: "Add EcsSystem component to entity"
    API-->>App: "Return ecs_entity_t"
```

**System Creation Sequence**

The system creation process involves initializing a backing entity, compiling the query expression, and setting up lifecycle hooks for context management.

Sources: [src/addons/system/system.c:114-116](), [src/addons/system/system.c:229-261]()

## Creating Systems

### C API - Descriptor Pattern

Systems in C are created using `ecs_system_desc_t`, providing configuration for the query, callbacks, and execution parameters.

```c
// [include/flecs/addons/system.h:38-102]
typedef struct ecs_system_desc_t {
    ecs_entity_t entity;        // Existing entity to associate (optional)
    ecs_query_desc_t query;     // Query parameters
    ecs_entity_t phase;         // Optional pipeline phase
    ecs_iter_action_t callback; // Callback for each result
    ecs_run_action_t run;       // Optional custom runner
    void *ctx;                  // User context
    ecs_ftime_t interval;       // Periodic execution interval
    bool multi_threaded;        // Enable multithreading
} ecs_system_desc_t;

// Usage
ecs_entity_t sys = ecs_system_init(world, &(ecs_system_desc_t){
    .entity = ecs_entity(world, { .name = "Move" }),
    .query.expr = "Position, Velocity",
    .callback = Move
});
```

Sources: [include/flecs/addons/system.h:38-102](), [include/flecs/addons/system.h:114-116]()

### C API - ECS_SYSTEM Macro

The `ECS_SYSTEM` macro is a convenience wrapper that forward declares a function and defines the system in one step.

```c
// [include/flecs/addons/system.h:234-245]
#define ECS_SYSTEM(world, id, phase, ...)\
    ecs_entity_t ecs_id(id) = 0;\
    ECS_SYSTEM_DEFINE(world, id, phase, __VA_ARGS__);\
    ecs_entity_t id = ecs_id(id);
```

Example usage:
```c
void Move(ecs_iter_t *it) {
    Position *p = ecs_field(it, Position, 0);
    Velocity *v = ecs_field(it, Velocity, 1);
    for (int i = 0; i < it->count; i++) {
        p[i].x += v[i].x;
    }
}

// Defines a system named 'Move' in 'EcsOnUpdate' phase
ECS_SYSTEM(world, Move, EcsOnUpdate, Position, Velocity);
```

Sources: [include/flecs/addons/system.h:234-245](), [test/addons/src/Pipeline.c:77-79]()

## System Callbacks and Iteration

### Callback Signatures

Systems support two primary callback types:
1. **`callback` (`ecs_iter_action_t`)**: Invoked for each matched table (archetype).
2. **`run` (`ecs_run_action_t`)**: The entry point for system execution. If not provided, a default runner invokes `callback`.

```c
// [include/flecs/addons/system.h:54-67]
void (*ecs_iter_action_t)(ecs_iter_t *it);
void (*ecs_run_action_t)(ecs_iter_t *it);
```

### Execution Data Flow

When `ecs_run` or `ecs_progress` is called, the system execution engine prepares an `ecs_iter_t`.

```c
// [src/addons/system/system.c:22-163]
ecs_entity_t flecs_run_system(
    ecs_world_t *world,
    ecs_stage_t *stage,
    ecs_entity_t system,
    ecs_system_t *system_data,
    /* ... */) 
{
    // 1. Prepare query iterator
    ecs_iter_t qit = ecs_query_iter(thread_ctx, system_data->query);
    
    // 2. Set system-specific context
    qit.system = system;
    qit.delta_time = delta_time;
    qit.ctx = system_data->ctx;
    
    // 3. Execute 'run' action or default iteration loop
    if (system_data->run) {
        system_data->run(&qit);
    } else {
        while (ecs_query_next(&qit)) {
            system_data->action(&qit);
        }
    }
    return qit.interrupted_by;
}
```

Sources: [src/addons/system/system.c:22-163](), [src/addons/system/system.c:187-201]()

## Context Management

Systems provide multiple context pointers to store data and handle language bindings. Flecs manages the lifecycle of these pointers via optional free callbacks.

| Field | Purpose |
|-------|---------|
| `ctx` | User-defined data passed to the callback. |
| `callback_ctx` | Context for the `callback` function (used by bindings). |
| `run_ctx` | Context for the `run` function (used by bindings). |

```c
// [src/addons/system/system.c:204-221]
static void flecs_system_fini(ecs_system_t *sys) {
    if (sys->ctx_free) sys->ctx_free(sys->ctx);
    if (sys->callback_ctx_free) sys->callback_ctx_free(sys->callback_ctx);
    if (sys->run_ctx_free) sys->run_ctx_free(sys->run_ctx);
    ecs_os_free(ECS_CONST_CAST(char*, sys->name));
    flecs_poly_free(sys, ecs_system_t);
}
```

Sources: [include/flecs/addons/system.h:69-85](), [src/addons/system/system.c:204-221]()

## System Lifecycle

### Initialization and Destruction
Systems are registered as components on their entity. The `ecs_system_t` component is managed via mixins for destruction.

Sources: [src/addons/system/system.c:13-18](), [src/addons/system/system.c:224-227]()

### Enabling/Disabling
Systems can be toggled using `ecs_enable`. A disabled system is tagged with `EcsDisabled` and skipped by the pipeline.

```c
// [test/addons/src/Pipeline.c:112-115]
ecs_enable(world, SysB, false);
test_assert(ecs_has_id(world, SysB, EcsDisabled));
```

### Activation State
Systems are automatically monitored. If no entities match a system's query, it is tagged with `EcsEmpty` and skipped to save processing time.

Sources: [test/addons/src/Pipeline.c:208-213](), [test/addons/src/Pipeline.c:226-226]()

## Internal Implementation: `ecs_system_t`

The internal representation of a system includes performance tracking and query group filtering.

```c
// [include/flecs/addons/system.h:139-198]
typedef struct ecs_system_t {
    ecs_header_t hdr;
    ecs_run_action_t run;
    ecs_iter_action_t action;
    ecs_query_t *query;
    uint64_t group_id;      // Filter for grouped queries
    bool group_id_set;
    ecs_ftime_t time_spent; // Accumulated execution time
    /* ... */
} ecs_system_t;
```

Sources: [include/flecs/addons/system.h:139-198](), [src/addons/system/system.c:97-100]()

## Pipeline Interaction

When systems are created with a `phase`, Flecs automatically adds relationship pairs to define execution order.

```mermaid
graph LR
    System["System Entity"]
    Phase["Phase Entity (e.g. EcsOnUpdate)"]
    
    System -- "ChildOf" --> Phase
    System -- "DependsOn" --> Phase
```

Sources: [include/flecs/addons/system.h:47-49](), [src/addons/pipeline/pipeline.c:131-135]()

---

# Page: Pipeline and Phases

# Pipeline and Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/c/queries/change_tracking/src/main.c
- examples/c/systems/custom_phases/src/main.c
- examples/c/systems/custom_phases_no_builtin/src/main.c
- examples/c/systems/sync_point/src/main.c
- examples/c/systems/sync_point_delete/src/main.c
- examples/cpp/queries/change_tracking/src/main.cpp
- examples/cpp/systems/sync_point/src/main.cpp
- examples/cpp/systems/sync_point_delete/src/main.cpp
- include/flecs/addons/cpp/mixins/pipeline/builder.hpp
- include/flecs/addons/cpp/mixins/pipeline/impl.hpp
- include/flecs/addons/cpp/mixins/pipeline/mixin.inl
- include/flecs/addons/http.h
- include/flecs/addons/rest.h
- src/addons/pipeline/pipeline.c
- src/addons/pipeline/pipeline.h
- src/addons/pipeline/worker.c
- src/addons/rest.c
- src/addons/system/system.c
- test/addons/project.json
- test/addons/src/Pipeline.c
- test/addons/src/Rest.c
- test/addons/src/main.c

</details>



## Purpose and Scope

This document describes the pipeline and phase system in Flecs, which provides automated scheduling and ordering of systems. It covers the pipeline entity, phase hierarchy, system ordering via `DependsOn`, automatic sync point insertion, and pipeline rebuild logic.

For information on defining individual systems, see [System Definition](#5.1). For details on multithreaded system execution, see [Multithreading and Staging](#5.3).

## What is a Pipeline

A pipeline is an entity with an `EcsPipeline` component that manages a query matching system entities and orders them for execution [src/addons/pipeline/pipeline.h:38-41](). When `ecs_progress()` is called, the active pipeline query is evaluated, and matched systems are run in order. The pipeline state tracks the schedule, system IDs, and rebuild status [src/addons/pipeline/pipeline.h:22-36]().

**Pipeline Execution Flow**

```mermaid
graph TB
    subgraph "ecs_progress() Implementation"
        Start["ecs_progress(world, delta_time)"]
        GetPipeline["Retrieve ecs_pipeline_state_t"]
        RunOps["flecs_run_pipeline_ops()"]
        IterOps["Iterate ecs_pipeline_op_t"]
        RunSys["flecs_run_system()"]
        SyncPoint["Sync Point Check"]
        Merge["flecs_stage_merge()"]
        NextOp["Next Op"]
        End["Return"]
    end
    
    Start --> GetPipeline
    GetPipeline --> RunOps
    RunOps --> IterOps
    IterOps --> RunSys
    RunSys --> SyncPoint
    SyncPoint -->|"Sync required"| Merge
    SyncPoint -->|"No sync"| NextOp
    Merge --> NextOp
    NextOp -->|"More ops"| IterOps
    NextOp -->|"Complete"| End
```
Sources: [src/addons/pipeline/pipeline.c:14-36](), [src/addons/pipeline/pipeline.h:13-36](), [src/addons/pipeline/worker.c:223-238]()

## Built-in Phases

Flecs provides a default pipeline with built-in phases. Phases are regular entities tagged with `EcsPhase` and ordered using the `DependsOn` relationship.

### Default Pipeline Phases

| Phase | Entity Name | Typical Use Case |
|-------|------------|------------------|
| OnLoad | `EcsOnLoad` | Loading input data (keyboard, mouse, network) |
| PostLoad | `EcsPostLoad` | Processing loaded input into high-level actions |
| PreUpdate | `EcsPreUpdate` | Preparation work before main logic |
| OnUpdate | `EcsOnUpdate` | Core game logic (default phase) |
| OnValidate | `EcsOnValidate` | Validation of game state (collision detection) |
| PostUpdate | `EcsPostUpdate` | Corrections based on validation |
| PreStore | `EcsPreStore` | Preparation for rendering (transform matrices) |
| OnStore | `EcsOnStore` | Rendering and output |

Sources: [test/addons/src/Pipeline.c:135-162](), [src/addons/pipeline/pipeline.c:1-100]()

## System Ordering

Systems are ordered first by their phase assignment (via `DependsOn`) and then by declaration order within each phase [test/addons/src/Pipeline.c:70-99]().

### Assignment and Ordering Logic
If a system does not specify a phase, it defaults to `EcsOnUpdate`. Within a phase, Flecs ensures that systems run in the order they were created.

**Code to Entity Space Mapping**
This diagram shows how system functions and macros map to internal pipeline state.

```mermaid
graph LR
    subgraph "Code Space"
        SysA["ECS_SYSTEM(world, SysA, EcsOnUpdate, Position)"]
        SysB["ECS_SYSTEM(world, SysB, EcsOnUpdate, Position)"]
    end

    subgraph "Entity Space"
        EntA["Entity: 'SysA'<br/>Components: EcsSystem, (DependsOn, EcsOnUpdate)"]
        EntB["Entity: 'SysB'<br/>Components: EcsSystem, (DependsOn, EcsOnUpdate)"]
    end

    subgraph "Pipeline State (ecs_pipeline_state_t)"
        Ops["ops: ecs_vec_t&lt;ecs_pipeline_op_t&gt;"]
        Systems["systems: ecs_vec_t&lt;ecs_entity_t&gt;"]
    end

    SysA --> EntA
    SysB --> EntB
    EntA --> Systems
    EntB --> Systems
    Systems --> Ops
```
Sources: [src/addons/pipeline/pipeline.h:22-36](), [test/addons/src/Pipeline.c:70-79](), [src/addons/system/system.c:22-30]()

## Sync Points and Merging

Flecs automatically inserts sync points (merges) where deferred operations are committed to the world. The pipeline analyzes component access to minimize these points.

### Automatic Sync Point Insertion
The function `flecs_pipeline_check_term` determines if a system term requires a merge [src/addons/pipeline/pipeline.c:131-216]().
- **Read-after-Write**: If System A writes `Position` and System B reads `Position`, a sync point is inserted between them.
- **Staged Writes**: If a system writes to a component that was already staged by a previous system, a merge is triggered to prevent data loss [src/addons/pipeline/pipeline.c:154-160]().

**Sync Point Decision Logic**
```mermaid
graph TB
    Start["Check System Term"]
    IsInOut{"inout == EcsOut or EcsInOut?"}
    SetWrite["flecs_pipeline_set_write_state()"]
    CheckWS{"flecs_pipeline_get_write_state() == WriteStateToStage?"}
    NeedMerge["Return: Needs Merge"]
    NoMerge["Return: No Merge"]

    Start --> IsInOut
    IsInOut -->|"Yes"| SetWrite
    IsInOut -->|"No"| CheckWS
    CheckWS -->|"Yes"| NeedMerge
    CheckWS -->|"No"| NoMerge
    SetWrite --> NoMerge
```
Sources: [src/addons/pipeline/pipeline.c:57-101](), [src/addons/pipeline/pipeline.c:131-216]()

## Pipeline Rebuild Logic

The pipeline is not static. If a system is enabled, disabled, or its matching status changes (e.g., via `EcsEmpty` tag), the pipeline query triggers a rebuild [src/addons/pipeline/pipeline.h:29-30]().

- `match_count`: Tracks the number of systems currently matching the pipeline query [src/addons/pipeline/pipeline.h:28]().
- `rebuild_count`: Incremented every time the pipeline schedule is recalculated [src/addons/pipeline/pipeline.h:29]().
- `ecs_pipeline_state_t` stores the current operation (`cur_op`) to allow resuming execution if a rebuild happens mid-progress [src/addons/pipeline/pipeline.h:32-34]().

Sources: [src/addons/pipeline/pipeline.h:22-36](), [test/addons/src/Pipeline.c:208-230]()

## Multithreading and Workers

When multiple threads are used, the pipeline coordinates workers using a sync mutex and condition variables [src/addons/pipeline/worker.c:13-31]().

- `flecs_worker`: The main loop for worker threads, which calls `flecs_run_pipeline_ops` [src/addons/pipeline/worker.c:34-75]().
- `flecs_wait_for_sync`: Blocks the main thread until all workers reach a sync point [src/addons/pipeline/worker.c:138-161]().
- `ecs_pipeline_op_t`: Contains a `multi_threaded` flag indicating if the specific set of systems can be parallelized [src/addons/pipeline/pipeline.h:18]().

**Worker Synchronization Diagram**
```mermaid
graph TD
    Main["Main Thread (Stage 0)"]
    W1["Worker 1 (Stage 1)"]
    W2["Worker 2 (Stage 2)"]
    Sync["Sync Point (Merge)"]

    Main -->|"flecs_signal_workers()"| W1
    Main -->|"flecs_signal_workers()"| W2
    W1 -->|"flecs_sync_worker()"| Sync
    W2 -->|"flecs_sync_worker()"| Sync
    Sync -->|"flecs_wait_for_sync()"| Main
    Main -->|"flecs_stage_merge()"| Main
```
Sources: [src/addons/pipeline/worker.c:13-31](), [src/addons/pipeline/worker.c:138-176](), [src/addons/pipeline/pipeline.h:13-20]()

## Advanced Configuration

### Immediate Mode
Systems can be marked as `immediate` [src/addons/pipeline/pipeline.h:19](). These systems run without staging, meaning they have direct access to the world and do not trigger deferred commands. This is useful for systems that need to perform structural changes that should be visible immediately to subsequent systems in the same phase [test/addons/src/Pipeline.c:111-119]().

### Disabling Phases
Disabling a phase entity (e.g., `ecs_enable(world, EcsOnUpdate, false)`) effectively disables all systems that depend on it [test/addons/src/Pipeline.c:91-98](). The pipeline query will no longer match these systems, and they will be removed from the schedule during the next rebuild.

Sources: [src/addons/pipeline/pipeline.h:19](), [test/addons/src/Pipeline.c:91-98](), [test/addons/src/Pipeline.c:111-119]()

---

# Page: Multithreading and Staging

# Multithreading and Staging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs.h
- include/flecs/addons/http.h
- include/flecs/addons/rest.h
- src/addons/pipeline/pipeline.c
- src/addons/pipeline/pipeline.h
- src/addons/pipeline/worker.c
- src/addons/rest.c
- src/addons/system/system.c
- src/bootstrap.c
- src/entity.c
- src/stage.c
- src/world.c
- test/addons/project.json
- test/addons/src/Pipeline.c
- test/addons/src/Rest.c
- test/addons/src/main.c

</details>



This page documents Flecs' staging system and multithreading support. Staging enables thread-safe, deferred mutations to the world while it is in readonly mode during system execution. This mechanism is fundamental to both single-threaded deferred operations and multithreaded system execution.

For information about system definition and scheduling, see System Definition and Pipeline and Phases. For query execution patterns, see Query Execution Engine.

---

## Overview

Staging in Flecs solves a critical problem: how to allow mutations (entity creation, component addition/removal, etc.) while the world is actively being iterated by systems. Without staging, concurrent modifications would invalidate iterators and cause data corruption.

The staging system provides:
- **Command queueing** during readonly mode [src/stage.c:1-16]()
- **Per-thread isolation** for multithreaded execution [src/stage.c:14-16]()
- **Deterministic merge points** where staged operations are applied [src/stage.c:20-64]()
- **Thread safety** without requiring fine-grained locking [src/stage.c:14-16]()

### Coordination Model Diagram

```mermaid
graph TB
    subgraph "Single Threaded Execution"
        World1["ecs_world_t (Writable)"]
        System1["System A Execution"]
        Readonly1["World Readonly Flag Set"]
        Stage1["Stage 0 Commands Queued"]
        Merge1["Merge Point: flecs_stage_merge"]
    end
    
    subgraph "Multi Threaded Execution"
        World2["ecs_world_t (Readonly)"]
        Thread1["Worker Thread 1"]
        Thread2["Worker Thread 2"]
        Stage2["ecs_stage_t: Stage 1"]
        Stage3["ecs_stage_t: Stage 2"]
        Merge2["Merge All Stages: flecs_defer_end"]
    end
    
    World1 --> Readonly1
    Readonly1 --> System1
    System1 --> Stage1
    Stage1 --> Merge1
    Merge1 --> World1
    
    World2 --> Thread1
    World2 --> Thread2
    Thread1 --> Stage2
    Thread2 --> Stage3
    Stage2 --> Merge2
    Stage3 --> Merge2
    Merge2 --> World2
```

**Sources:** [src/stage.c:1-64](), [src/world.c:298-342]()

---

## Stage Structure

A stage (`ecs_stage_t`) is a lightweight container that holds command queues and local allocators. In a multithreaded application, each thread has its own stage to allow mutations without locking [src/stage.c:14-16]().

### Code Entity Relationship Diagram

```mermaid
classDiagram
    class ecs_world_t {
        +ecs_stage_t** stages
        +int32_t stage_count
        +ecs_flags32_t flags
    }
    class ecs_stage_t {
        +int32_t id
        +ecs_world_t* world
        +ecs_commands_t* cmd
        +int32_t defer
        +ecs_allocator_t allocator
    }
    class ecs_commands_t {
        +ecs_vec_t queue
        +ecs_sparse_t entries
    }
    ecs_world_t "1" *-- "n" ecs_stage_t : managed stages
    ecs_stage_t "1" *-- "2" ecs_commands_t : cmd_stack
```

**Sources:** [src/stage.c:89-118](), [src/stage.c:197-234]()

### Stage Types

| Stage ID | Type | Description |
|----------|------|-------------|
| -1 | Unmanaged | Created via `ecs_stage_new()`, manually merged [src/stage.c:174-183]() |
| 0 | Main Stage | Default stage for single-threaded execution [src/stage.c:208-210]() |
| 1+ | Worker Stage | Created for worker threads/tasks [src/stage.c:232-234]() |

---

## Readonly Mode

When the world enters readonly mode, direct mutations are prohibited. ECS operations are instead queued as commands in the active stage.

### Entering Readonly Mode

Readonly mode is typically triggered by `ecs_progress()` or manually via `ecs_readonly_begin()`. This sets the `EcsWorldReadonly` flag and increments the `defer` counter on stages [src/world.c:298-324]().

### Key Functions

| Function | Purpose |
|----------|---------|
| `ecs_readonly_begin` | Locks world for writing, enables deferred mode [src/world.c:298-324]() |
| `ecs_readonly_end` | Unlocks world, triggers `flecs_stage_merge` [src/world.c:383-417]() |
| `ecs_stage_is_readonly` | Checks if a world or stage is in readonly mode [src/stage.c:437-460]() |
| `flecs_check_exclusive_world_access_write` | Internal check to prevent illegal writes [src/entity.c:71-72]() |

**Sources:** [src/world.c:298-417](), [src/stage.c:437-460]()

---

## Command Queueing

Commands are stored in an `ecs_commands_t` structure within the stage. This structure uses an `ecs_sparse_t` to batch commands for the same entity, improving merge performance [src/stage.c:101-102]().

### Command Flow Diagram

```mermaid
graph LR
    subgraph "API Call Space"
        API["ecs_add_id(world, e, id)"]
    end
    
    subgraph "Logic Space"
        Check{"Is Readonly?"}
        Immediate["flecs_commit"]
        Defer["flecs_defer_add"]
    end
    
    subgraph "Entity Entity Space"
        CmdQueue["ecs_stage_t.cmd.queue"]
        CmdEntry["ecs_cmd_t"]
    end
    
    API --> Check
    Check -->|No| Immediate
    Check -->|Yes| Defer
    Defer --> CmdQueue
    CmdQueue --> CmdEntry
```

**Sources:** [src/entity.c:161-169](), [src/stage.c:101-116]()

---

## Multithreaded Execution

Flecs provides worker thread management to parallelize system execution.

### Worker Threads vs Tasks

1.  **Worker Threads**: Persistent OS threads created via `ecs_set_threads()`. Each thread is pinned to a specific `ecs_stage_t` [src/stage.c:218-222]().
2.  **Tasks**: Work units that can be executed by an external scheduler. Flecs provides `ecs_worker_iter()` to split query results across stages [src/addons/system/system.c:102-105]().

### System Execution Logic

When a system is run in a multithreaded context, `flecs_run_system` checks if `multi_threaded` is enabled. If so, it uses `ecs_worker_iter` to partition the entities [src/addons/system/system.c:102-105]().

```mermaid
sequenceDiagram
    participant World as ecs_world_t
    participant System as flecs_run_system
    participant Worker as ecs_worker_iter
    participant Stage as ecs_stage_t
    
    World->>System: Invoke system
    System->>Worker: Partition query for worker index
    Worker-->>System: Return sliced iterator
    System->>Stage: flecs_stage_set_system
    System->>System: Execute action(it)
    System->>Stage: Restore old system
```

**Sources:** [src/addons/system/system.c:22-163](), [src/stage.c:80-87]()

---

## Merge Process

Merging occurs when `flecs_stage_merge` is called. It iterates through all managed stages and applies their command buffers to the main world [src/stage.c:20-50]().

### Merge Sequence

1.  **Deferred End**: `flecs_defer_end` is called for each stage [src/stage.c:41-49]().
2.  **Command Execution**: Commands are replayed against the main world using writable access.
3.  **Post-Frame Actions**: Actions queued via `flecs_stage_merge_post_frame` are executed [src/stage.c:66-78]().
4.  **Statistics**: `merge_count_total` is incremented [src/stage.c:56]().

**Sources:** [src/stage.c:20-78]()

---

## Thread Safety and Constraints

### Safe Operations
- **Read-only access**: `ecs_get`, `ecs_has`, and query iteration are thread-safe during readonly mode [src/entity.c:57-64]().
- **Deferred mutations**: `ecs_add`, `ecs_remove`, `ecs_set`, and `ecs_delete` are safe because they queue to per-thread stages [src/stage.c:14-16]().

### Unsafe Operations
- **Entity Creation**: `ecs_new_id` cannot be called in multithreaded mode as it may modify world state (unless using a stage with a reserved ID range) [src/entity.c:79-80]().
- **Direct World Access**: Modifying the `ecs_world_t` directly while `EcsWorldReadonly` is set will trigger an assertion [src/entity.c:170]().

### Component Monitors
Mutations applied during a merge may trigger component monitors. These monitors invalidate cached queries, ensuring that subsequent frames see the updated state [src/stage.c:20-64]().

**Sources:** [src/entity.c:79-80](), [src/entity.c:170](), [src/stage.c:20-64]()

---

# Page: Timer and Periodic Systems

# Timer and Periodic Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/app.h
- include/flecs/addons/cpp/mixins/app/builder.hpp
- include/flecs/addons/flecs_c.h
- include/flecs/addons/module.h
- include/flecs/addons/system.h
- include/flecs/addons/timer.h
- src/addons/app.c
- src/addons/timer.c
- test/addons/src/Timer.c

</details>



This page documents the timer and rate limiting features in Flecs, which control the execution frequency of systems and enable time-based behaviors. Timers allow systems to run at fixed intervals, run once after a delay, or execute at a reduced rate relative to the main loop.

For general system definition and callbacks, see System Definition. For information about pipeline execution order, see Pipeline and Phases.

## Overview

Flecs provides two primary mechanisms for controlling temporal execution:

- **Timers** (`EcsTimer`): Components that track elapsed time and trigger execution after a timeout or at regular intervals.
- **Rate Filters** (`EcsRateFilter`): Components that reduce execution frequency by sampling tick sources and ticking at a configurable multiple.
- **Tick Sources** (`EcsTickSource`): A shared component used to communicate a "tick" event between timers, filters, and systems.

These mechanisms can be applied to systems to control when they execute, or to regular entities to create time-based game logic.

**Sources:** [include/flecs/addons/timer.h:35-50](), [include/flecs/addons/system.h:32-35]()

## Timer Component

### EcsTimer Structure

The `EcsTimer` component stores timing state for both one-shot and repeating timers:

```c
typedef struct EcsTimer {
    ecs_ftime_t timeout;         /**< Timer timeout period. */
    ecs_ftime_t time;            /**< Incrementing time value. */
    ecs_ftime_t overshoot;       /**< Used to correct returned interval time. */
    int32_t fired_count;         /**< Number of times ticked. */
    bool active;                 /**< Is the timer active or not. */
    bool single_shot;            /**< Is this a single-shot timer. */
} EcsTimer;
```

**Key Fields:**
- `timeout`: The interval or delay duration.
- `time`: Accumulates delta time each frame until reaching `timeout`.
- `overshoot`: Tracks time beyond the interval boundary to maintain precision across frames [src/addons/timer.c:38-39]().
- `single_shot`: Distinguishes timeout (one-shot) from interval (repeating) timers.

**Sources:** [include/flecs/addons/timer.h:35-42]()

### Timer Execution Flow

The internal function `ProgressTimers` [src/addons/timer.c:12-48]() iterates over entities with `EcsTimer` and `EcsTickSource`.

```mermaid
graph TB
    Progress["ecs_progress(delta_time)"]
    TimerSys["ProgressTimers()"]
    CheckActive{"timer.active?"}
    Accumulate["time += delta_time_raw"]
    CheckFired{"time >= timeout?"}
    SetTick["tick_source.tick = true"]
    CheckSingleShot{"single_shot?"}
    ResetInterval["time = remainder<br/>overshoot = remainder"]
    Deactivate["active = false"]
    
    Progress --> TimerSys
    TimerSys --> CheckActive
    CheckActive -->|Yes| Accumulate
    CheckActive -->|No| TimerSys
    Accumulate --> CheckFired
    CheckFired -->|No| TimerSys
    CheckFired -->|Yes| SetTick
    SetTick --> CheckSingleShot
    CheckSingleShot -->|No| ResetInterval
    CheckSingleShot -->|Yes| Deactivate
    ResetInterval --> TimerSys
    Deactivate --> TimerSys
```

**Sources:** [src/addons/timer.c:12-48]()

## Timer Types

### Timeout (One-Shot Timer)

A timeout executes once after a specified delay. It is created using `ecs_set_timeout()` [src/addons/timer.c:99-123]().

```c
// Example: Create entity that triggers once after 3.0 seconds
ecs_entity_t timer = ecs_set_timeout(world, 0, 3.0);
```

**Characteristics:**
- `single_shot` is set to `true` [src/addons/timer.c:112]().
- Automatically sets `active = false` after firing [src/addons/timer.c:42]().
- If the target entity is a system, it will run once when the timer expires [src/addons/timer.c:116-119]().

**Sources:** [src/addons/timer.c:99-123](), [include/flecs/addons/timer.h:72-75]()

### Interval (Repeating Timer)

An interval timer executes repeatedly at a fixed rate. It is created using `ecs_set_interval()` [src/addons/timer.c:140-163]().

```c
// Example: Create entity that triggers every 3.0 seconds
ecs_entity_t timer = ecs_set_interval(world, 0, 3.0);
```

**Characteristics:**
- `single_shot` is `false` (default).
- Resets `time` while preserving the remainder (overshoot) to prevent drift [src/addons/timer.c:36-39]().
- Remains `active` indefinitely unless stopped.

**Sources:** [src/addons/timer.c:140-163](), [include/flecs/addons/timer.h:112-115]()

## Rate Filters

### EcsRateFilter Component

Rate filters reduce execution frequency by running logic every N ticks of a source. They are initialized via `ecs_set_rate()` [src/addons/timer.c:217-241]().

```c
typedef struct EcsRateFilter {
    ecs_entity_t src;            /**< Source of the rate filter. */
    int32_t rate;                /**< Rate of the rate filter. */
    int32_t tick_count;          /**< Number of times the rate filter ticked. */
    ecs_ftime_t time_elapsed;    /**< Time elapsed since last tick. */
} EcsRateFilter;
```

**Key Fields:**
- `rate`: Number of source ticks between executions.
- `src`: The entity to sample. If `0`, it defaults to the frame tick (every `ecs_progress`) [src/addons/timer.c:69-71]().
- `tick_count`: Incremented every time the source ticks [src/addons/timer.c:74]().

**Sources:** [include/flecs/addons/timer.h:45-50](), [src/addons/timer.c:217-241]()

### Rate Filter Execution Pattern

The `ProgressRateFilters` function [src/addons/timer.c:50-86]() manages the logic for these filters.

```mermaid
graph TB
    Progress["ecs_progress()"]
    RateSys["ProgressRateFilters()"]
    GetSrc{"filter.src set?"}
    WorldTick["inc = true (every frame)"]
    SrcTick["inc = src.EcsTickSource.tick"]
    IncCount["filter.tick_count++"]
    CheckRate{"tick_count % rate == 0?"}
    Trigger["tick_dst.tick = true"]
    
    Progress --> RateSys
    RateSys --> GetSrc
    GetSrc -->|No| WorldTick
    GetSrc -->|Yes| SrcTick
    WorldTick --> IncCount
    SrcTick --> IncCount
    IncCount --> CheckRate
    CheckRate -->|Yes| Trigger
    CheckRate -->|No| RateSys
```

**Sources:** [src/addons/timer.c:50-86]()

## Tick Source Management

The `EcsTickSource` component is the bridge between the timer/filter logic and the system runner.

```c
typedef struct EcsTickSource {
    bool tick;                 /**< True if providing a tick. */
    ecs_ftime_t time_elapsed;  /**< Time elapsed since the last tick. */
} EcsTickSource;
```

When a system is associated with a tick source (via `ecs_set_tick_source` [src/addons/timer.c:243-258]()), the pipeline check `tick` before executing the system's logic.

**Sources:** [include/flecs/addons/system.h:32-35](), [src/addons/timer.c:243-258]()

## System Integration

### Defining Timers in Systems

Systems can be configured with an interval or rate directly in the `ecs_system_desc_t` [include/flecs/addons/system.h:38-102]().

| Field | Type | Description |
|:---|:---|:---|
| `interval` | `ecs_ftime_t` | Sets an interval timer for the system [include/flecs/addons/system.h:88](). |
| `rate` | `int32_t` | Sets a rate filter for the system [include/flecs/addons/system.h:91](). |
| `tick_source` | `ecs_entity_t` | Sets an external entity as the tick source [include/flecs/addons/system.h:94](). |

**Code Example:**
```c
ECS_SYSTEM(world, MySystem, EcsOnUpdate, Position);
ecs_set_interval(world, MySystem, 2.0); // Run every 2 seconds
```

**Sources:** [include/flecs/addons/system.h:87-95](), [test/addons/src/Timer.c:63]()

## Timer Control API

### Basic Operations

| Function | Purpose |
|:---|:---|
| `ecs_start_timer` | Resets `time` to 0 and sets `active` to true [src/addons/timer.c:183-193](). |
| `ecs_stop_timer` | Sets `active` to false [src/addons/timer.c:195-204](). |
| `ecs_reset_timer` | Resets `time` to 0 [src/addons/timer.c:206-215](). |
| `ecs_randomize_timers` | Initializes timers with a random start time to prevent spikes [src/addons/timer.c:269-281](). |

**Sources:** [include/flecs/addons/timer.h:130-171](), [src/addons/timer.c:183-215]()

## Data Flow: From Timer to System

This diagram illustrates how the `EcsTimer` logic in `ProgressTimers` flows through `EcsTickSource` to affect a `ecs_system_t`.

```mermaid
graph LR
    subgraph "Timer Logic (ProgressTimers)"
        T["EcsTimer"]
        TS_A["EcsTickSource (on Timer Entity)"]
    end

    subgraph "System Logic"
        SYS["ecs_system_t"]
        TS_B["EcsTickSource (on System Entity)"]
    end

    T -- "Sets tick=true" --> TS_A
    TS_A -- "Optional: Rate Filter Source" --> RF["EcsRateFilter"]
    RF -- "Sets tick=true" --> TS_B
    TS_A -- "Direct Tick Source Link" --> SYS
    SYS -- "Checks tick" --> TS_B
```

**Sources:** [src/addons/timer.c:12-48](), [src/addons/timer.c:50-86](), [include/flecs/addons/system.h:157-158]()

## Implementation Details

### Time Management in Systems
When a system runs via a timer, the `ecs_iter_t` provided to the callback contains specific time information:
- `it->delta_time`: The time elapsed for the current frame.
- `it->delta_system_time`: The time elapsed since the system last ticked (useful for interval-based physics) [test/addons/src/Timer.c:9]().

**Sources:** [test/addons/src/Timer.c:7-11]()

### App Addon Integration
The `app` addon can set a target FPS for the world, which influences how `ecs_progress` calculates time increments [src/addons/app.c:89-91]().

```c
ecs_app_run(world, &(ecs_app_desc_t){
    .target_fps = 60,
    .enable_stats = true
});
```

**Sources:** [src/addons/app.c:82-123](), [include/flecs/addons/app.h:37-50]()

---

# Page: Observers and Events

# Observers and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- src/observable.c
- src/observer.c
- src/storage/sparse_storage.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



This page documents the observer and event system in Flecs, which provides event-driven reactive programming capabilities. Observers are callbacks that execute in response to specific ECS events such as adding or removing components. For information about the lifecycle hooks (ctor, dtor, copy, move) that execute during component operations, see [Lifecycle Hooks and Triggers](#6.3). For information about systems that execute on a schedule, see [Systems and Pipeline](#5).

## Overview

The Flecs observer system enables reactive programming by allowing applications to register callbacks that execute when specific events occur. The implementation is optimized for fast event emission with minimal overhead when no observers are registered for an event/id combination.

**Key components:**
- **Observers** (`ecs_observer_t`): Callbacks registered to respond to events.
- **Events**: Lifecycle events like `EcsOnAdd`, `EcsOnRemove`, `EcsOnSet`, and custom events.
- **Observable** (`ecs_observable_t`): Registry that maps events and component IDs to observers.
- **Event Propagation**: Mechanism for forwarding events through entity hierarchies.

The observer system integrates with the core ECS storage through event id records (`ecs_event_id_record_t`) that track which component IDs have observers registered for specific events.

Sources: [src/observer.c:1-10](), [src/observable.c:1-12]()

## Core Architecture

```mermaid
graph TB
    subgraph "Observable Registry"
        Observable["ecs_observable_t<br/>Event Registry"]
        EventRecord["ecs_event_record_t<br/>Per-Event Storage"]
        EventIdRecord["ecs_event_id_record_t<br/>Per-Event+ID Storage"]
        ObserverMaps["Observer Maps<br/>self, up, self_up"]
    end
    
    subgraph "Observers"
        Observer["ecs_observer_t<br/>Observer Definition"]
        ObserverImpl["ecs_observer_impl_t<br/>Internal Data"]
        ObserverQuery["ecs_query_t<br/>Optional Filter"]
    end
    
    subgraph "Event Sources"
        TableOps["Table Operations<br/>add/remove/set"]
        EmitEntity["ecs_emit<br/>Entity Events"]
        EmitTable["flecs_emit_propagate<br/>Table Events"]
    end
    
    subgraph "Component Index"
        ComponentRecord["ecs_component_record_t<br/>Component Metadata"]
        IdFlags["flags: EcsIdHasOnAdd<br/>EcsIdHasOnRemove<br/>EcsIdHasOnSet"]
    end
    
    Observable --> EventRecord
    EventRecord --> EventIdRecord
    EventIdRecord --> ObserverMaps
    ObserverMaps --> Observer
    Observer --> ObserverImpl
    Observer --> ObserverQuery
    
    TableOps --> EmitEntity
    EmitEntity --> Observable
    EmitTable --> Observable
    
    ComponentRecord --> IdFlags
    IdFlags -.->|"Fast check"| TableOps
    
    Observer -.->|"Registers with"| EventIdRecord
```

**Diagram: Observer and Event System Architecture**

The `ecs_observable_t` maintains separate event records (`ecs_event_record_t`) for each event type. Each event record contains event id records (`ecs_event_id_record_t`) that map component IDs to collections of observers. Observers can filter on entity sources (`self`), inherited components (`up`), or both (`self_up`).

Sources: [src/observer.c:145-206](), [src/observable.c:56-88](), [src/observable.c:116-150]()

## Event Types

Flecs defines several built-in event types that correspond to ECS lifecycle operations:

| Event | Description | When Triggered |
|-------|-------------|----------------|
| `EcsOnAdd` | Component added | After component is added to entity table [src/observer.c:32-34]() |
| `EcsOnRemove` | Component removed | Before component is removed from entity table [src/observer.c:35-37]() |
| `EcsOnSet` | Component value set | After component data is modified [src/observer.c:38-40]() |
| `EcsOnTableCreate` | Table created | When new archetype table is created [src/observer.c:41-43]() |
| `EcsOnTableDelete` | Table deleted | Before archetype table is deleted [src/observer.c:44-46]() |
| `EcsWildcard` | Any event | Matches all event types [src/observer.c:47-50]() |

Custom events can also be defined and emitted using the `ecs_emit` API.

**Event ID Flags**: When observers are registered for a component ID, flags are set on the component record to enable fast early-out checks during component operations.

Sources: [src/observer.c:29-52](), [src/observer.c:76-95]()

## Observer Types

### Single-Term Observers

Single-term observers match on a single component or ID pattern. They are the most common and performant type of observer. They are registered directly in the event id record maps based on their source flags.

Sources: [src/observer.c:208-239]()

### Multi-Term Observers

Multi-term observers match on multiple components using a query. They are implemented by creating a single-term observer for a "pivot" term. When the pivot term matches, the observer evaluates the full query to determine if all conditions are met before invoking the user callback.

Sources: [src/observer.c:530-649]()

## Observer Registration

```mermaid
sequenceDiagram
    participant App as "Application"
    participant World as "ecs_world_t"
    participant Observer as "flecs_observer_init"
    participant Register as "flecs_uni_observer_register"
    participant EventRec as "ecs_event_record_t"
    participant EventIdRec as "ecs_event_id_record_t"
    participant CompRec as "ecs_component_record_t"
    
    App->>World: ecs_observer()
    World->>Observer: Initialize observer
    Observer->>Observer: Create observer entity
    Observer->>Observer: Compile query (if multi-term)
    
    Observer->>Register: Register for events
    
    loop For each event
        Register->>EventRec: Get/create event record
        Register->>EventIdRec: Get/create event+id record
        Register->>EventIdRec: Insert into observer map<br/>(self/up/self_up)
        Register->>EventIdRec: Increment observer_count
        
        alt observer_count == 1
            EventIdRec->>CompRec: Set flags EcsIdHasOn*
            EventIdRec->>World: Notify tables (EcsTableTriggersForId)
        end
    end
    
    Register-->>Observer: Registration complete
    Observer-->>App: Return observer entity
```

**Diagram: Observer Registration Flow**

The registration process involves:
1. **Event Record Lookup**: Get or create the `ecs_event_record_t` using `flecs_event_record_ensure` [src/observable.c:76-92]().
2. **Event ID Record Lookup**: Get or create the `ecs_event_id_record_t` for the component ID [src/observable.c:154-178]().
3. **Observer Map Insertion**: Insert the observer into the appropriate map (`self`, `up`, or `self_up`) [src/observer.c:190-194]().
4. **Observer Count Tracking**: Increment the count using `flecs_inc_observer_count` [src/observer.c:54-153]().

Sources: [src/observer.c:170-201](), [src/observable.c:76-92](), [src/observable.c:154-178]()

## Event Emission and Propagation

### Direct Event Emission

```mermaid
graph TB
    subgraph "Event Emission Entry Points"
        TableAppend["flecs_table_append<br/>on_add=true"]
        TableDelete["flecs_table_delete<br/>destruct=true"]
        SetOperation["ecs_set_id<br/>Component data modified"]
        EmitAPI["ecs_emit<br/>Custom events"]
    end
    
    subgraph "Event Emission Logic"
        NotifyTable["flecs_notify_on_add/remove/set"]
        GetObservers["flecs_event_observers_get<br/>Find matching observers"]
        InvokeLoop["Loop over observer maps"]
    end
    
    subgraph "Observer Invocation"
        UniObserver["flecs_uni_observer_invoke<br/>Single-term"]
        MultiObserver["flecs_multi_observer_invoke<br/>Multi-term query eval"]
        UserCallback["User callback<br/>ecs_iter_t"]
    end
    
    TableAppend --> NotifyTable
    TableDelete --> NotifyTable
    SetOperation --> NotifyTable
    EmitAPI --> NotifyTable
    
    NotifyTable --> GetObservers
    GetObservers --> InvokeLoop
    
    InvokeLoop --> UniObserver
    InvokeLoop --> MultiObserver
    
    UniObserver --> UserCallback
    MultiObserver --> UserCallback
```

**Diagram: Event Emission Flow**

When a component operation occurs, the system looks up matching observers via `flecs_event_observers_get` [src/observable.c:206-240]() and invokes them.

Sources: [src/observable.c:206-240](), [src/observer.c:386-502]()

### Hierarchical Event Propagation

Events can propagate through entity hierarchies when observers use the `Up` source flag. This is triggered by relationship changes (like `ChildOf`) and uses internal reachable caches to speed up propagation.

Sources: [src/observable.c:5-9](), [src/observer.c:141-152]()

## Implementation Details

### Observable Data Structures

The `ecs_observable_t` struct manages the event registry [src/observable.c:13-23](). It uses a `ecs_sparse_t` for user-defined events and specialized records for built-in events like `EcsOnAdd` [src/observable.c:65-70]().

### Observer Count Management

`flecs_inc_observer_count` tracks the number of observers for a specific ID and event [src/observer.c:54-153](). When the count for a component ID reaches 1, the system sets flags like `EcsIdHasOnAdd` on the `ecs_component_record_t` [src/observer.c:92-98]().

### Sparse Component Events

Sparse components use `flecs_component_sparse_remove` to handle component destruction, which involves invoking `on_remove` lifecycle hooks and removing the entity from the sparse storage [src/storage/sparse_storage.c:122-157]().

Sources: [src/storage/sparse_storage.c:122-157](), [src/observer.c:54-153]()

For detailed information on specific topics, see:
- [Observer System](#6.1)
- [Event Propagation](#6.2)
- [Lifecycle Hooks and Triggers](#6.3)

---

# Page: Observer System

# Observer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- src/observable.c
- src/observable.h
- src/observer.c
- src/storage/sparse_storage.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



Observers provide event-driven reactive programming capabilities in Flecs, allowing applications to respond to specific events such as component additions, removals, and modifications. Unlike systems which iterate all matching entities periodically, observers execute callbacks only when matching events occur.

## Observer vs. Component Hooks

While both respond to entity mutations, they serve distinct roles in the Flecs architecture.

### Component Hooks
Component hooks are part of the component's interface (`ecs_type_hooks_t`) and define low-level lifecycle behavior. They are registered once per component type.
*   **Invocation Point**: Directly tied to storage operations (e.g., `ctor` before memory access, `dtor` after removal).
*   **Scope**: Always single-component, no query support.

Sources: [src/observer.c:1-9](), [distr/flecs.h:2760-2780]()

### Observers
Observers are query-based subscriptions that can match complex patterns.
*   **Multiplicity**: Multiple observers can react to the same event.
*   **Query Support**: Full support for `And`, `Or`, `Not`, and `Optional` operators.
*   **Lifecycle**: Observers execute after `on_add`/`on_set` hooks and before `on_remove` hooks.

Sources: [src/observer.c:5-9](), [src/observer.c:141-152]()

## Observer Architecture

Observers are built on the query system and integrated into the world's `observable` interface.

### Data Flow: From Event to Callback
When an operation like `ecs_add` occurs, the framework identifies matching observers through a hierarchical lookup:
1.  **Event Record**: Finds all observers for a specific event (e.g., `EcsOnAdd`).
2.  **Event ID Record**: Filters observers by the specific component ID being mutated.
3.  **Observer Maps**: Categorizes observers by their relationship to the entity (`self`, `up`, or `self_up`).

### Observer Registry Diagram
This diagram maps the natural language event flow to the internal C structures.

```mermaid
graph TD
    subgraph "Event Emission Space"
        Emit["flecs_emit()"]
        Desc["ecs_event_desc_t"]
    end

    subgraph "Registry Code Space"
        Observable["ecs_observable_t"]
        ER["ecs_event_record_t"]
        EIDR["ecs_event_id_record_t"]
        Map["ecs_map_t (observers)"]
    end

    subgraph "Execution Space"
        Invoke["flecs_observers_invoke()"]
        Callback["ecs_iter_action_t"]
    end

    Emit --> Desc
    Desc --> Observable
    Observable -- "find by event entity" --> ER
    ER -- "find by component id" --> EIDR
    EIDR -- "select map (self/up)" --> Map
    Map --> Invoke
    Invoke --> Callback
```
Sources: [src/observable.c:58-74](), [src/observable.c:119-136](), [src/observer.c:1112-1117](), [src/observable.h:10-20]()

## Observer Types & Matching Strategies

### Single-term Observers
Optimized for monitoring a single component. These bypass the heavy query engine and are invoked directly via `flecs_uni_observer_invoke`.

Sources: [src/observer.c:334-340](), [src/observer.c:720-730]()

### Multi-term Observers (Pivot-Term Strategy)
For queries with multiple terms, Flecs uses a **Pivot-Term** strategy. One term in the query is designated as the "triggering" term. When an event occurs for that ID, the observer checks if the entity matches the *rest* of the query.

| Component | Role |
|-----------|------|
| **Pivot Term** | The term that triggers the event evaluation. |
| **Filter Terms** | The remaining terms used to validate the match via `ecs_query_has_table`. |

Sources: [src/observer.c:474-490](), [src/observer.c:784-800]()

### Monitor Observers
Monitors implement **Enter/Leave** semantics. They trigger `EcsOnAdd` when an entity *starts* matching a query and `EcsOnRemove` when it *stops* matching.
*   **Implementation**: During initialization, `EcsMonitor` is expanded into `EcsOnAdd` and `EcsOnRemove` subscriptions.
*   **Logic**: Uses `ecs_query_has_table` to compare the state before and after the mutation.

Sources: [src/observer.c:532-550](), [src/observer.c:1016-1025]()

## Observer Lifecycle

### Initialization and `yield_existing`
When an observer is created with the `yield_existing` flag, it immediately triggers for all entities that already match the query.

```mermaid
graph TD
    subgraph "API: ecs_observer()"
        Init["flecs_observer_init()"]
        Parse["Query Parsing"]
        Reg["flecs_register_observer_for_id()"]
    end

    subgraph "Logic: yield_existing"
        CheckYield["desc->yield_existing == true?"]
        Iter["ecs_query_iter()"]
        EmitExist["flecs_emit(EcsOnAdd)"]
    end

    Init --> Parse
    Parse --> Reg
    Reg --> CheckYield
    CheckYield -- "Yes" --> Iter
    Iter --> EmitExist
```
Sources: [src/observer.c:1195-1210](), [src/observer.c:1275-1290]()

### Event Propagation
Observers can track components through relationships (e.g., `(ChildOf, Parent)`).
*   **Self**: Triggers when the component is on the entity itself.
*   **Up**: Triggers when the component is inherited from a parent via a relationship.
*   **SelfUp**: Triggers for both.

Sources: [src/observer.c:195-201](), [src/observable.h:10-14]()

## Implementation Details

### Optimization: The `non_trivial_set`
To avoid overhead during `ecs_set` operations, the world maintains a `non_trivial_set` boolean array. If no `EcsOnSet` observers exist for a component ID, the framework takes a fast path.

Sources: [src/observer.c:99-111]()

### Duplicate Prevention
Multi-term observers could potentially trigger multiple times for the same operation if multiple terms match the event. The `ecs_observer_impl_t` structure uses `last_event_id` to ensure the callback is only invoked once per event.

Sources: [src/observer.c:275-290](), [src/observable.h:22-33]()

### Summary of Key Functions

| Function | File | Description |
|----------|------|-------------|
| `flecs_emit` | [src/observable.h:102-105]() | Entry point for event emission. |
| `flecs_observers_invoke` | [src/observer.c:1112-1117]() | Dispatches events to observer callbacks. |
| `flecs_inc_observer_count` | [src/observer.c:54-65]() | Updates reference counts and sets world optimization flags. |
| `flecs_observer_init` | [src/observer.c:984-995]() | Allocates and configures the `ecs_observer_t` entity. |

Sources: [src/observer.c:1-1374](), [src/observable.c:1-250](), [src/observable.h:1-145]()

---

# Page: Event Propagation

# Event Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- include/flecs/addons/cpp/mixins/event/builder.hpp
- include/flecs/addons/cpp/mixins/event/decl.hpp
- include/flecs/addons/cpp/mixins/event/entity_builder.inl
- include/flecs/addons/cpp/mixins/event/entity_view.inl
- include/flecs/addons/cpp/mixins/event/impl.hpp
- include/flecs/addons/cpp/mixins/json/entity_builder.inl
- include/flecs/addons/cpp/mixins/meta/entity_builder.inl
- src/observable.c
- src/observer.c
- src/storage/sparse_storage.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c

</details>



This page describes how events propagate through the ECS when entities are modified, including event types, registration mechanisms, and hierarchical propagation through relationships. For information about creating and managing observers that react to events, see [Observer System](#6.1). For component lifecycle hooks invoked during events, see [Lifecycle Hooks and Triggers](#6.3).

## Purpose and Scope

Event propagation is the mechanism by which changes to entities (adding/removing/setting components) trigger notifications to registered observers. The system supports propagating events through entity hierarchies via traversable relationships like `IsA` and `ChildOf`, enabling inheritance-like patterns where child entities react to changes in their parents.

**Sources:** [src/observable.c:1-11]()

## Event Types

Flecs provides several built-in event types that represent different lifecycle moments for components and tables:

| Event Type | Triggered When | Common Use Cases |
|------------|---------------|------------------|
| `EcsOnAdd` | Component added to entity | Initialize relationships, validate constraints |
| `EcsOnRemove` | Component removed from entity | Cleanup resources, break relationships |
| `EcsOnSet` | Component value modified | Recompute derived values, invalidate caches |
| `EcsOnTableCreate` | New archetype table created | Register table with systems |
| `EcsOnTableDelete` | Archetype table deleted | Cleanup table-specific data |
| `EcsWildcard` | Any of the above events | Catch-all event monitoring |

The event system also supports custom user-defined events beyond these built-in types via the `ecs_emit` and `ecs_enqueue` APIs.

**Sources:** [src/observer.c:31-54](), [src/observable.c:17-21](), [include/flecs/addons/cpp/mixins/event/builder.hpp:116-129]()

## Event Registration and Delivery

### Event Records

Events are organized in a two-level structure for efficient lookup within the `ecs_observable_t` structure:

```mermaid
graph TB
    Observable["ecs_observable_t"]
    EventRecord["ecs_event_record_t<br/>(per event type)"]
    EventIdRecord["ecs_event_id_record_t<br/>(per component ID)"]
    ObserverMaps["Observer Maps<br/>self, up, self_up"]
    
    Observable -->|"sparse set: events"| EventRecord
    EventRecord -->|"map: event_ids"| EventIdRecord
    EventIdRecord -->|"three categories"| ObserverMaps
    
    EventRecord -.->|"fast lookup"| OnAdd["on_add (EcsOnAdd)"]
    EventRecord -.->|"fast lookup"| OnRemove["on_remove (EcsOnRemove)"]
    EventRecord -.->|"fast lookup"| OnSet["on_set (EcsOnSet)"]
```

**Diagram: Event record structure for fast observer lookup**

The `ecs_event_record_t` stores all observers for a specific event type, while `ecs_event_id_record_t` further subdivides by component ID and traversal flags (`self`, `up`, `self_up`).

**Sources:** [src/observable.c:13-23](), [src/observable.c:58-88](), [src/observable.c:119-152]()

### Observer Registration

When an observer is created, it registers itself in the appropriate event/ID records using `flecs_register_observer_for_event_and_id`:

```mermaid
sequenceDiagram
    participant Observer as "ecs_observer_t"
    participant Registration as "flecs_register_observer_<br/>for_event_and_id"
    participant EventRecord as "ecs_event_record_t"
    participant EventIdRecord as "ecs_event_id_record_t"
    participant ComponentRecord as "ecs_component_record_t"
    
    Observer->>Registration: "Register for events"
    Registration->>EventRecord: "flecs_event_record_ensure(event)"
    Registration->>EventIdRecord: "flecs_event_id_record_ensure(id)"
    Registration->>EventIdRecord: "Insert into observer map"
    Registration->>ComponentRecord: "Set event flags<br/>(EcsIdHasOnAdd, etc.)"
    Registration->>Registration: "flecs_inc_observer_count()"
    
    Note over Registration,ComponentRecord: "Tracks observer_count<br/>for optimization"
```

**Diagram: Observer registration flow**

The registration process updates metadata that enables fast early-out checks during event emission. When `observer_count` reaches 1 for an ID/event pair, tables are notified via `EcsTableTriggersForId`.

**Sources:** [src/observer.c:170-201](), [src/observer.c:54-127]()

## Event Propagation Mechanics

### Basic Emission Flow

When a component operation occurs (add/remove/set), the event propagation follows this sequence:

```mermaid
graph TB
    Operation["Component Operation<br/>ecs_add, ecs_set, etc."]
    EmitCheck["Check observer_count > 0"]
    GetObservers["flecs_event_observers_get"]
    InvokeObservers["flecs_observers_invoke"]
    Propagate["flecs_emit_propagate<br/>(if traversable target)"]
    
    Operation --> EmitCheck
    EmitCheck -->|"has observers"| GetObservers
    EmitCheck -->|"no observers"| Skip["Skip emission"]
    GetObservers --> InvokeObservers
    InvokeObservers --> Propagate
    Propagate -->|"recursive"| GetObservers
```

**Diagram: Event emission and observer invocation flow**

The emission process collects all relevant observer sets for the event and ID combination, including wildcards:

1. Observers for `EcsAny` (if not querying for `EcsAny`)
2. Observers for the exact ID
3. Observers for wildcard pairs: `(R, *)`, `(*, T)`, `(*, *)`
4. Observers for `EcsWildcard` (non-pair IDs)

**Sources:** [src/observable.c:206-250](), [src/observer.c:504-527]()

### Event ID Record Flags

Three observer categories determine propagation behavior within `ecs_event_id_record_t`:

| Map Offset | Behavior | Use Case |
|------------|----------|----------|
| `self` | Match on entity itself | Direct component ownership |
| `up` | Match via traversal up hierarchy | Inherited components from parents |
| `self_up` | Match both self and hierarchy | Components that can be owned or inherited |

**Sources:** [src/observer.c:191-194](), [src/observer.c:209-239]()

## Hierarchical Propagation

### Traversable Relationships

Events propagate through relationships marked with the `EcsTraversable` trait. The two primary traversable relationships are:

- **`IsA`**: Inheritance relationships (prefab instantiation)
- **`ChildOf`**: Parent-child hierarchies

```mermaid
graph TB
    Parent["Parent Entity<br/>(has Position)"]
    Child1["Child 1"]
    Child2["Child 2"]
    Grandchild["Grandchild"]
    
    Observer["Observer<br/>watches Position<br/>with Up traversal"]
    
    Parent -->|"ChildOf"| Child1
    Parent -->|"ChildOf"| Child2
    Child1 -->|"ChildOf"| Grandchild
    
    Observer -.->|"event propagates"| Parent
    Observer -.->|"event propagates"| Child1
    Observer -.->|"event propagates"| Child2
    Observer -.->|"event propagates"| Grandchild
    
    Note1["When Position is added to Parent,<br/>observers on children are invoked"]
```

**Diagram: Event propagation through ChildOf hierarchy**

**Sources:** [src/observable.c:378-416]()

### Propagation Algorithm

The propagation algorithm recursively visits all entities that reference the event target through traversable relationships:

```mermaid
sequenceDiagram
    participant Event as "Event Source<br/>(component added)"
    participant Propagate as "flecs_emit_propagate"
    participant ComponentRecord as "Target Component Record"
    participant IterateTables as "flecs_emit_propagate_id"
    participant EmitRange as "flecs_emit_propagate_id_<br/>for_range"
    participant InvokeObservers as "flecs_observers_invoke<br/>(up observers)"
    
    Event->>Propagate: "Event for component C"
    Propagate->>ComponentRecord: "Get (*, C) record"
    
    loop "For each traversable relationship R"
        ComponentRecord->>IterateTables: "Get tables with (R, C)"
        
        loop "For each table T with (R, C)"
            IterateTables->>EmitRange: "Emit for entities in T"
            EmitRange->>InvokeObservers: "Invoke 'up' observers"
            
            alt "Entity has (*, E) pairs"
                EmitRange->>Propagate: "Recursive propagation"
            end
        end
    end
```

**Diagram: Recursive event propagation through hierarchies**

The propagation continues recursively when an entity itself is used as a target in other traversable relationships, creating multi-level propagation chains.

**Sources:** [src/observable.c:255-317](), [src/observable.c:319-376]()

### Non-Fragmenting ChildOf Optimization

For `ChildOf` relationships marked with `EcsDontFragment`, the system uses optimized ordered children storage instead of iterating tables:

```mermaid
graph LR
    Parent["Parent Entity"]
    OrderedChildren["ordered_children<br/>vec&lt;ecs_entity_t&gt;"]
    Child1["Child 1"]
    Child2["Child 2"]
    Child3["Child 3"]
    
    Parent -->|"pair->ordered_children"| OrderedChildren
    OrderedChildren --> Child1
    OrderedChildren --> Child2
    OrderedChildren --> Child3
    
    Note1["Direct array iteration<br/>instead of table cache"]
```

**Diagram: Non-fragmenting ChildOf propagation optimization**

This optimization avoids table iteration overhead when propagating events through large hierarchies.

**Sources:** [src/observable.c:331-351]()

## Reachable Cache

### Cache Purpose

The reachable cache optimizes repeated propagation by memoizing which components are reachable from a target through traversable relationships. It is stored in `ecs_reachable_cache_t`:

```c
typedef struct ecs_reachable_cache_t {
    int32_t generation;       // Cache version
    int32_t current;          // Current generation being built
    ecs_vec_t ids;            // vec<reachable_elem_t> - cached reachable IDs
} ecs_reachable_cache_t;
```

Each `ecs_pair_record_t` (for traversable relationships) contains a reachable cache that is invalidated when the hierarchy changes.

**Sources:** [src/observable.c:7-9](), [distr/flecs.c:436-440]()

### Cache Invalidation

When entities with traversable relationships are modified, the cache generation is incremented to invalidate dependent caches:

```mermaid
graph TB
    AddRelationship["Add (Rel, Target)<br/>where Rel is traversable"]
    GetTargetRecord["Get (*, Target)<br/>component record"]
    IncrementGen["Increment reachable.generation"]
    InvalidateSubtrees["flecs_emit_propagate_<br/>invalidate_tables"]
    
    AddRelationship --> GetTargetRecord
    GetTargetRecord --> IncrementGen
    IncrementGen --> InvalidateSubtrees
    
    InvalidateSubtrees -->|"recursive"| InvalidateSubtrees
    
    Note1["All component records<br/>for (R, Target) pairs<br/>get generation++"]
```

**Diagram: Reachable cache invalidation on hierarchy changes**

This ensures that queries and observers using `Up` traversal re-evaluate their cache when the hierarchy structure changes.

**Sources:** [src/observable.c:418-479]()

## Event Flags and Optimization

### Component Record Flags

To enable fast early-out checks, component records (`ecs_component_record_t`) track which events have active observers:

| Flag | Meaning | Set When |
|------|---------|----------|
| `EcsIdHasOnAdd` | Has OnAdd observers | `observer_count` > 0 for OnAdd |
| `EcsIdHasOnRemove` | Has OnRemove observers | `observer_count` > 0 for OnRemove |
| `EcsIdHasOnSet` | Has OnSet observers | `observer_count` > 0 for OnSet |
| `EcsIdHasOnTableCreate` | Has OnTableCreate observers | `observer_count` > 0 for OnTableCreate |
| `EcsIdHasOnTableDelete` | Has OnTableDelete observers | `observer_count` > 0 for OnTableDelete |

**Sources:** [src/observer.c:30-54](), [src/observer.c:76-95]()

### Non-Trivial Set Tracking

When `EcsOnSet` or `EcsWildcard` observers are registered, the world tracks this in the `non_trivial_set` array for component IDs below `FLECS_HI_COMPONENT_ID`:

```c
// src/observer.c:101-110
if (event == EcsOnSet || event == EcsWildcard) {
    if (id < FLECS_HI_COMPONENT_ID) {
        world->non_trivial_set[id] = true;
    }

    if (id == EcsWildcard || id == EcsAny) {
        ecs_os_memset_n(world->non_trivial_set, true, bool,
            FLECS_HI_COMPONENT_ID);
    }
}
```

This allows `ecs_set` operations to take a fast path when no `OnSet` observers are registered.

**Sources:** [src/observer.c:101-110]()

### Table Notification

When the first observer for an event/ID pair is registered (or the last is unregistered), all tables containing that ID are notified:

```mermaid
graph LR
    RegisterObserver["Register first observer<br/>for (Event, ID)"]
    NotifyTables["flecs_notify_tables<br/>(EcsTableTriggersForId)"]
    UpdateTable["Table updates internal<br/>event tracking flags"]
    
    RegisterObserver --> NotifyTables
    NotifyTables -->|"for all tables with ID"| UpdateTable
    
    Note1["Enables table-level<br/>fast path checks"]
```

**Diagram: Table notification on observer registration**

**Sources:** [src/observer.c:76-80](), [src/observer.c:87-91]()

## Event API

### C API: ecs_emit

The `ecs_emit` function is the primary entry point for triggering events. It takes an `ecs_event_desc_t` which describes the event type, the components (ids) it applies to, and the target entity or table.

```c
// Example of manual emission
ecs_emit(world, &(ecs_event_desc_t){
    .event = MyCustomEvent,
    .ids = &(ecs_type_t){ .count = 1, .array = (ecs_id_t[]){ MyComponent } },
    .entity = my_entity
});
```

**Sources:** [distr/flecs.c:3286-3300](), [src/observable.c:646-655]()

### C++ API: event_builder

The C++ API provides a fluent `event_builder` for emitting events:

```cpp
world.event<MyEvent>()
    .id<MyComponent>()
    .entity(e)
    .emit();
```

**Sources:** [include/flecs/addons/cpp/mixins/event/builder.hpp:144-168]()

### Event Forwarding

The `flecs_emit_forward_up` function handles forwarding events up hierarchies when a component change affects entities that inherit from or reference the modified entity.

**Sources:** [src/observable.c:542-623]()

---

**Page Sources:**
- [src/observable.c:1-700]() - Core event propagation implementation
- [src/observer.c:1-350]() - Observer registration and event flag management
- [include/flecs/addons/cpp/mixins/event/builder.hpp:1-172]() - C++ Event Builder implementation
- [src/storage/sparse_storage.c:1-220]() - Sparse component event handling
- [distr/flecs.c:436-440]() - Internal structure definitions for reachable cache

---

# Page: Lifecycle Hooks and Triggers

# Lifecycle Hooks and Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/addons/meta/rtt_lifecycle.c
- src/addons/meta/value.c
- src/component_actions.c
- src/component_actions.h
- src/type_info.c
- test/core/src/ComponentLifecycle.c
- test/meta/src/RuntimeTypes.c
- test/meta/src/SetRttHooks.c

</details>



This page documents the component lifecycle hook system and its relationship to event-driven triggers. Lifecycle hooks are callbacks registered on component types that execute synchronously during table operations (construction, destruction, addition, removal). This page covers hook types, registration, execution mechanics, and runtime type lifecycle management.

For reactive event-based programming with observers, see [Observer System](#6.1). For event propagation through entity hierarchies, see [Event Propagation](#6.2).

---

## Overview

Flecs provides two mechanisms for reacting to component state changes:

| Mechanism | Scope | Execution | Use Case |
|-----------|-------|-----------|----------|
| **Lifecycle Hooks** | Component type | Synchronous, inline | Resource management, data initialization |
| **Observers/Triggers** | Query/event | Deferred, event-driven | Game logic, cross-entity reactions |

Lifecycle hooks execute immediately when components are added, removed, constructed, or copied. They are registered on the component type itself and apply to all instances of that component. The logic is primarily handled in `component_actions.c` which coordinates hook invocation and sparse storage updates [src/component_actions.c:1-12]().

**Sources:** [src/component_actions.c:1-12](), [src/type_info.c:1-4](), [src/component_actions.h:1-4]()

---

## Hook Types

### Construction and Destruction Hooks

Construction and destruction hooks manage the raw memory lifecycle of a component.

```mermaid
graph LR
    subgraph "Entity Lifecycle"
        A["ecs_add(e, T)"] --> B["Table Transition"]
        B --> C{"Has ctor?"}
        C -->|Yes| D["ctor(ptr)"]
        C -->|No| E["Zero-init"]
        D --> F["Component Ready"]
        E --> F
        
        G["ecs_remove(e, T)"] --> H{"Has dtor?"}
        H -->|Yes| I["dtor(ptr)"]
        H -->|No| J["No cleanup"]
        I --> K["Component Freed"]
        J --> K
    end
```

**Constructor (`ctor`)**
- Called when component memory is allocated.
- If no custom `ctor` is provided, Flecs uses `flecs_default_ctor` which zero-initializes the memory [src/type_info.c:19-25]().
- The framework uses `flecs_type_info_ctor` to safely invoke the registered callback [src/type_info.c:27-41]().

**Destructor (`dtor`)**
- Called when component memory is freed or an entity is deleted.
- Invoked via `flecs_type_info_dtor` [src/type_info.c:43-57]().
- Cleans up resources like strings or heap-allocated buffers.

**Sources:** [src/type_info.c:19-57](), [test/core/src/ComponentLifecycle.c:35-64]()

### Copy and Move Hooks

Copy and move hooks handle data transfer between memory locations, such as during table migrations or entity cloning.

```mermaid
graph TB
    subgraph "Data Transfer Operations"
        Clone["ecs_clone(dst, src)"] --> CopyHook{"Has copy?"}
        CopyHook -->|Yes| CopyExec["copy(dst, src)"]
        CopyHook -->|No| Memcpy["memcpy(dst, src)"]
        
        Move["Table Migration"] --> MoveHook{"Has move?"}
        MoveHook -->|Yes| MoveExec["move(dst, src)"]
        MoveHook -->|No| MemMove["memmove(dst, src)"]
    end
```

**Copy Hooks (`copy`, `copy_ctor`)**
- `copy`: Used for assignment to an existing component.
- `copy_ctor`: Used for initializing a new component from an existing one. If not provided, it defaults to calling `ctor` followed by `copy` [src/type_info.c:93-108](), [src/type_info.c:187-193]().

**Move Hooks (`move`, `move_ctor`, `move_dtor`)**
- `move`: Standard move assignment.
- `move_ctor`: Move into new memory. Defaults to `ctor` + `move` [src/type_info.c:195-201]().
- `move_dtor`: Moves data and then destructs the source. This is a common optimization for table transitions [src/type_info.c:144-159](), [src/type_info.c:212-218]().

**Sources:** [src/type_info.c:59-159](), [src/type_info.c:187-218](), [test/core/src/ComponentLifecycle.c:66-128]()

### Event Hooks

Event hooks are invoked during higher-level ECS operations and receive an `ecs_iter_t`.

**`on_add` Hook**
- Called after a component is added and constructed.
- Invoked via `flecs_invoke_hook` with `EcsOnAdd` [src/component_actions.c:16-66]().

**`on_remove` Hook**
- Called before a component is removed and destructed.
- Last chance to access component data in the context of the entity.

**`on_set` Hook**
- Called after a component value is modified via `ecs_set`.
- Triggers notification logic in `flecs_notify_on_set` [src/component_actions.h:96-102]().

**Sources:** [src/component_actions.c:16-66](), [src/component_actions.h:96-102](), [test/core/src/ComponentLifecycle.c:158-175]()

---

## Hook vs Observer Distinction

While both react to events like `OnAdd`, they operate at different levels of the engine.

| Aspect | Lifecycle Hooks | Observers |
|--------|-----------------|-----------|
| **Entity** | Registered on `ecs_type_info_t` | Registered as an `ecs_observer_t` entity |
| **Scope** | Always single component | Can be multi-term queries |
| **Execution** | Synchronous, deep in storage logic | Event-driven, higher level |
| **Context** | Direct pointer access (`ctor`/`dtor`) | Iterator-based (`ecs_iter_t`) |

**Sources:** [src/type_info.c:35-40](), [src/component_actions.c:16-29](), [src/component_actions.h:12-24]()

---

## Runtime Type Lifecycle (RTT)

For types defined at runtime (e.g., via Flecs Script or the Meta API), Flecs automatically generates lifecycle hooks. This is managed by the `rtt_lifecycle.c` addon [src/addons/meta/rtt_lifecycle.c:1-4]().

### RTT Struct Logic
When a struct is defined at runtime, Flecs inspects its members. If any member has a lifecycle hook (like a string or a nested struct with hooks), the parent struct automatically receives a generated hook that iterates through its members and calls their respective hooks [src/addons/meta/rtt_lifecycle.c:80-99]().

```mermaid
graph TD
    subgraph "RTT Hook Generation"
        Define["ecs_struct(world, {members})"] --> Inspect["Inspect Members"]
        Inspect --> HasHooks{"Any member has hooks?"}
        HasHooks -->|Yes| GenHook["Generate flecs_rtt_struct_ctor/dtor"]
        GenHook --> Store["Store in ecs_rtt_struct_ctx_t"]
        Store --> Bind["Bind to ecs_type_info_t->hooks"]
    end
```

**RTT Contexts:**
- `ecs_rtt_struct_ctx_t`: Stores vectors of member hook data (`vctor`, `vdtor`, `vmove`, etc.) [src/addons/meta/rtt_lifecycle.c:27-35]().
- `ecs_rtt_array_ctx_t`: Handles fixed-size arrays of types with hooks [src/addons/meta/rtt_lifecycle.c:38-41]().

**Sources:** [src/addons/meta/rtt_lifecycle.c:27-50](), [src/addons/meta/rtt_lifecycle.c:80-154](), [test/meta/src/RuntimeTypes.c:39-89]()

---

## Implementation Details

### Hook Invocation
The function `flecs_invoke_hook` prepares a specialized `ecs_iter_t` to call the hook. It ensures that the world is in a safe state by temporarily adjusting the `defer` count [src/component_actions.c:16-33]().

### Sparse Storage Integration
For components using sparse storage (`EcsIdSparse`), hooks are triggered during `flecs_sparse_on_add` and `flecs_sparse_on_remove`. The engine ensures that sparse slots are properly constructed before `on_add` and destructed after `on_remove` [src/component_actions.c:147-229]().

```mermaid
sequenceDiagram
    participant World as ecs_world_t
    participant Actions as component_actions.c
    participant Sparse as sparse_storage.c
    participant Hook as User Hook

    World->>Actions: flecs_sparse_on_add()
    Actions->>Sparse: flecs_component_sparse_insert()
    Sparse-->>Actions: ptr to memory
    Actions->>Hook: flecs_invoke_hook(EcsOnAdd)
    Hook-->>Actions: return
    Actions-->>World: success
```

**Sources:** [src/component_actions.c:16-66](), [src/component_actions.c:147-229](), [src/component_actions.h:36-53]()

### Comparison and Equality Hooks
Flecs also supports `cmp` and `equals` hooks, which are used by the Meta API and `ecs_value_t` for generic data operations [src/type_info.c:161-185](), [src/addons/meta/value.c:206-256]().

**Sources:** [src/type_info.c:161-185](), [src/addons/meta/value.c:206-256](), [test/meta/src/SetRttHooks.c:51-89]()

---

## Hook Registration Summary

Hooks are registered using `ecs_set_hooks`. In C++, this is often automated via template traits.

```c
// Example hook registration
ecs_set_hooks(world, Position, {
    .ctor = pos_ctor,
    .dtor = pos_dtor,
    .on_add = pos_on_add
});
```

The registration process updates the `ecs_type_info_t` structure, which the storage engine checks during every entity mutation [src/type_info.c:34-40](), [test/core/src/ComponentLifecycle.c:242-264]().

**Sources:** [src/type_info.c:8-17](), [test/core/src/ComponentLifecycle.c:242-264](), [src/addons/meta/value.c:258-277]()

---

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/entity.hpp
- include/flecs/addons/cpp/entity_view.hpp
- include/flecs/addons/cpp/flecs.hpp
- include/flecs/addons/cpp/impl/world.hpp
- include/flecs/addons/cpp/mixins/entity/builder.hpp
- include/flecs/addons/cpp/mixins/entity/impl.hpp
- include/flecs/addons/cpp/world.hpp
- test/cpp/project.json
- test/cpp/src/Entity.cpp
- test/cpp/src/Enum.cpp
- test/cpp/src/Observer.cpp
- test/cpp/src/Query.cpp
- test/cpp/src/main.cpp

</details>



The C++ API provides a modern C++17 interface that wraps the core C API of Flecs. It offers type-safe component registration, fluent entity builder patterns, compile-time enum reflection, and a module system for code organization. The API leverages templates and metaprogramming to provide automatic type registration while maintaining zero-cost abstractions over the underlying C implementation.

## Architecture and Design

The C++ API is implemented as a thin wrapper layer that translates C++ constructs into C API calls. All C++ types ultimately resolve to `flecs::entity_t` identifiers in the C world, enabling seamless interoperation.

### API Layer Structure

```mermaid
graph TB
    subgraph "User Code Layer"
        App["Application Code"]
        UserComp["User Components<br/>struct Position { ... }"]
    end
    
    subgraph "C++ API Layer"
        World["flecs::world<br/>RAII world wrapper"]
        Entity["flecs::entity<br/>Entity handle"]
        Component["flecs::component<T><br/>Type registration"]
        Builder["flecs::entity_builder<br/>Fluent API (CRTP)"]
        Module["Module system<br/>_::import<T>()"]
    end
    
    subgraph "Type Registration Layer"
        TypeImpl["_::type_impl<T><br/>Static component data"]
        TypeHooks["ecs_type_hooks_t<br/>Lifecycle callbacks"]
        Registration["ecs_cpp_component_register()<br/>C registration bridge"]
        EnumReflect["_::enum_type<E><br/>Compile-time enum data"]
    end
    
    subgraph "C Core Layer"
        WorldT["ecs_world_t*<br/>World container"]
        EntityT["ecs_entity_t<br/>64-bit ID"]
        ComponentT["EcsComponent<br/>Component metadata"]
    end
    
    App --> World
    App --> UserComp
    UserComp --> Component
    World --> Entity
    Entity --> Builder
    World --> Module
    
    Component --> TypeImpl
    Entity --> TypeImpl
    Module --> TypeImpl
    TypeImpl --> Registration
    TypeImpl --> TypeHooks
    TypeImpl --> EnumReflect
    
    Registration --> ComponentT
    World --> WorldT
    Entity --> EntityT
    Module --> WorldT
    
    style TypeImpl fill:#f9f9f9
    style Registration fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/world.hpp:233-276](), [include/flecs/addons/cpp/flecs.hpp:16-45](), [include/flecs/addons/cpp/entity_view.hpp:30-54]()

### Core Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `flecs::world` | RAII world container with reference counting | `entity()`, `component<T>()`, `import<T>()`, `progress()` |
| `flecs::entity_view` | Readonly entity handle | `get<T>()`, `has<T>()`, `each()`, `target()` |
| `flecs::entity` | Mutable entity handle extending entity_view | Inherits builder operations |
| `flecs::entity_builder<Self>` | CRTP base providing fluent operations | `add<T>()`, `set<T>()`, `remove<T>()` |
| `flecs::component<T>` | Component registration and hooks | `on_add()`, `on_set()`, `on_remove()` |

**Sources:** [include/flecs/addons/cpp/world.hpp:236](), [include/flecs/addons/cpp/entity_view.hpp:30](), [include/flecs/addons/cpp/mixins/entity/builder.hpp:14-15](), [include/flecs/addons/cpp/entity.hpp:29-30]()

## Child Pages

This page provides a high-level overview of the C++ API. For deep technical details, refer to the following child pages:

- **[Component Registration](#7.1)**: Detailed documentation on template-based component registration, type reflection via `_::type<T>`, and lifecycle hooks.
- **[Entity Builder API](#7.2)**: Comprehensive guide to the fluent entity builder interface, method chaining, and the `entity_view` hierarchy.
- **[Enum Reflection](#7.3)**: Details on compile-time enum reflection, automatic registration of constants, and using enums as components or tags.
- **[Query and System Builders](#7.4)**: Documentation for type-safe query and system builders, lambda integration, and the delegate bridge.
- **[World and Modules](#7.5)**: Overview of the C++ world interface, RAII lifecycle, and the module import system.

## World Management

The `flecs::world` class is the primary entry point for the C++ API. It wraps `ecs_world_t*` and manages world lifecycle with reference counting, ensuring proper cleanup when the last reference is released.

### World Lifecycle

```mermaid
graph LR
    subgraph "World Construction"
        Ctor1["world()<br/>Default constructor"]
        Ctor2["world(argc, argv)<br/>With arguments"]
        Ctor3["world(ecs_world_t*)<br/>Wrap existing"]
    end
    
    subgraph "Reference Management"
        Claim["flecs_poly_claim()<br/>Increment refcount"]
        Release["flecs_poly_release()<br/>Decrement refcount"]
        Fini["ecs_fini()<br/>Destroy world"]
    end
    
    subgraph "World Operations"
        InitBuiltin["init_builtin_components()<br/>Register core types"]
        Entity["entity()<br/>Create entities"]
        Component["component<T>()<br/>Register components"]
        Import["import<Module>()<br/>Load modules"]
        Progress["progress(delta)<br/>Frame tick"]
    end
    
    Ctor1 --> InitBuiltin
    Ctor2 --> InitBuiltin
    Ctor3 --> Claim
    
    InitBuiltin --> Entity
    InitBuiltin --> Component
    InitBuiltin --> Import
    
    Entity --> Progress
    Component --> Progress
    Import --> Progress
    
    Progress --> Release
    Release --> Fini
    
    style InitBuiltin fill:#f9f9f9
    style Claim fill:#f9f9f9
    style Release fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/world.hpp:236-320](), [include/flecs/addons/cpp/impl/world.hpp:12-50]()

For details on managing world state and stages, see **[World and Modules](#7.5)**.

## Component Registration

Component registration in the C++ API uses template metaprogramming to automatically extract type information and register components with the world. Each component type `T` has associated static data managed by `_::type<T>`.

### Component Registration Flow

```mermaid
graph TB
    subgraph "Template Entry Point"
        CompCall["world.component<Position>()"]
        TypeID["_::type<Position>::id(world)"]
    end
    
    subgraph "Type Implementation Layer"
        TypeImpl["_::type<Position><br/>Static component data"]
        SizeAlign["size()<br/>alignment()"]
    end
    
    subgraph "Registration Logic"
        RegisterID["type::id(world)<br/>Register with world"]
        CppRegister["ecs_cpp_component_register()<br/>C bridge function"]
    end
    
    subgraph "C World Registration"
        EntityInit["ecs_entity_init()<br/>Create entity"]
        CompInit["ecs_component_init()<br/>Register as component"]
    end
    
    CompCall --> TypeID
    TypeID --> TypeImpl
    TypeImpl --> RegisterID
    
    RegisterID --> CppRegister
    CppRegister --> EntityInit
    EntityInit --> CompInit
    
    style TypeImpl fill:#f9f9f9
    style CppRegister fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/world.hpp:81-97](), [include/flecs/addons/cpp/impl/world.hpp:12-30]()

For details on type reflection and lifecycle hooks, see **[Component Registration](#7.1)**.

## Entity Builder API

The entity builder API provides a fluent interface for entity construction using the CRTP (Curiously Recurring Template Pattern). This allows method chaining while maintaining the correct return type.

### Builder Pattern Structure

```mermaid
graph TB
    subgraph "Hierarchy"
        EntityView["flecs::entity_view<br/>Readonly operations"]
        EntityBuilder["flecs::entity_builder&lt;Self&gt;<br/>Mutable operations (CRTP)"]
        Entity["flecs::entity<br/>Final entity type"]
    end
    
    subgraph "Builder Operations"
        Add["add&lt;T&gt;()<br/>Add component/tag"]
        Set["set&lt;T&gt;(value)<br/>Set component value"]
        Emplace["emplace&lt;T&gt;(args...)<br/>Construct in-place"]
    end
    
    subgraph "Method Chaining"
        ToBase["to_base()<br/>Return Self&"]
        Chain["return to_base();"]
    end
    
    EntityView --> EntityBuilder
    EntityBuilder --> Entity
    
    EntityBuilder --> Add
    EntityBuilder --> Set
    EntityBuilder --> Emplace
    
    Add --> ToBase
    Set --> ToBase
    
    ToBase --> Chain
    
    style EntityBuilder fill:#f9f9f9
    style ToBase fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/mixins/entity/builder.hpp:14-17](), [include/flecs/addons/cpp/entity.hpp:29-32]()

For details on fluent entity construction and deferred operations, see **[Entity Builder API](#7.2)**.

## Enum Reflection

The C++ API provides compile-time enum reflection using template metaprogramming. This allows enums to be automatically registered as components or tags with the ECS.

### Enum Usage Example
The system supports both standard enums and `enum class` types. Constants can be added as pairs or checked for validity at runtime.

**Sources:** [test/cpp/src/Enum.cpp:3-13](), [include/flecs/addons/cpp/mixins/entity/builder.hpp:32-49]()

For details on constant discovery and registration, see **[Enum Reflection](#7.3)**.

## Queries and Systems

The C++ API provides type-safe builders for queries, systems, and observers. These builders support lambda integration and automatic type deduction for parameters.

### Query Iteration Example
```cpp
world.each<Position>([&](flecs::entity e, Position& p) {
    // Logic here
});
```

**Sources:** [test/cpp/src/Query.cpp:53-69](), [include/flecs/addons/cpp/entity_view.hpp:172-173]()

For details on building queries and systems with lambdas, see **[Query and System Builders](#7.4)**.

## Summary

The Flecs C++ API provides:

1.  **World Management**: RAII world container with reference counting and staging.
2.  **Component Registration**: Template-based automatic registration.
3.  **Entity Builder**: Fluent API for entity construction with method chaining.
4.  **Enum Reflection**: Compile-time reflection of enum constants.
5.  **Query Builders**: Type-safe query and system construction using lambdas.

**Sources:** [include/flecs/addons/cpp/flecs.hpp:1-190](), [include/flecs/addons/cpp/world.hpp:233-250](), [include/flecs/addons/cpp/entity.hpp:24-32]()

---

# Page: Component Registration

# Component Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/c_types.hpp
- include/flecs/addons/cpp/component.hpp
- include/flecs/addons/cpp/mixins/id/decl.hpp
- include/flecs/addons/cpp/mixins/id/impl.hpp
- include/flecs/addons/cpp/mixins/id/mixin.inl
- include/flecs/addons/cpp/utils/enum.hpp
- include/flecs/addons/flecs_cpp.h
- src/addons/flecs_cpp.c

</details>



This document covers the C++ component registration system in Flecs, which enables automatic registration of C++ types as ECS components with full type safety and reflection capabilities. The system handles type name extraction, lifecycle management, enum reflection, and cross-translation unit symbol management.

For information about using registered components in queries and iteration, see [Queries and Iteration](). For details about enum constants and reflection metadata, see [Enum Reflection]().

## Overview

The C++ component registration system provides automatic registration of C++ types as Flecs components using template metaprogramming and compiler introspection. Registration occurs through the `flecs::_::type_impl<T>` template class, which manages component IDs, size/alignment information, and lifecycle hooks [include/flecs/addons/cpp/component.hpp:157-234](). The system uses `__PRETTY_FUNCTION__` (GCC/Clang) or `__FUNCSIG__` (MSVC) to extract type names at compile time without RTTI [include/flecs/addons/flecs_cpp.h:22-36]().

**Component Registration Flow**
```mermaid
graph TD
    App["Application Code"] --> TypeUsageId["flecs::_::type&lt;T&gt;::id(world)"]
    TypeUsageId --> TypeImpl["flecs::_::type_impl&lt;T&gt;"]
    TypeImpl --> CheckIndex["flecs_component_ids_get(world, index())"]
    
    CheckIndex -->|"Not Found"| RegisterCall["type_impl&lt;T&gt;::register_id(world)"]
    CheckIndex -->|"Found & Alive"| ReturnId["Return entity_t"]
    
    RegisterCall --> CPPComponentRegister["ecs_cpp_component_register(world, desc)"]
    CPPComponentRegister --> EntityInit["ecs_entity_init(world, desc)"]
    EntityInit --> ComponentInit["ecs_component_init(world, desc)"]
    
    ComponentInit --> LifecycleAction["desc.lifecycle_action"]
    LifecycleAction --> RegisterLifecycleActions["register_lifecycle_actions&lt;T&gt;(world, id)"]
    RegisterLifecycleActions --> SetHooks["ecs_set_hooks_id(world, id, hooks)"]
    
    ComponentInit --> EnumAction["desc.enum_action"]
    EnumAction --> InitEnum["init_enum&lt;E&gt;(world, id)"]
    
    SetHooks --> StoreId["flecs_component_ids_set(world, index(), id)"]
    StoreId --> ReturnId
```

Sources: [include/flecs/addons/cpp/component.hpp:192-224](), [src/addons/flecs_cpp.c:214-439]()

## Core Registration Classes

The registration system centers around several key template classes that manage type information and registration state:

| Class | Purpose | Key Static Members | Key Methods |
|-------|---------|-------------------|-------------|
| `flecs::_::type_impl<T>` | Core type registration logic | `s_size`, `s_alignment`, `s_id` | `register_id()`, `init()`, `init_builtin()` |
| `flecs::_::type<T>` | Front-facing type interface | Inherits from `type_impl<base_type_t<T>>` | `id(world)` |  
| `flecs::component<T>` | Component configuration API | Inherits from `entity` | `on_add()`, `on_remove()`, `on_set()` |
| `flecs::id` | ID Wrapper | `world_`, `id_` | `is_pair()`, `is_entity()`, `raw_id()` |

**Type Registration Class Hierarchy**
```mermaid
graph TB
    subgraph "Template Classes"
        TypeImpl["flecs::_::type_impl&lt;T&gt;"]
        Type["flecs::_::type&lt;T&gt;"]
        Component["flecs::component&lt;T&gt;"]
        Entity["flecs::entity"]
        Id["flecs::id"]
    end
    
    subgraph "Registration Logic"
        RegisterId["entity_t register_id(world, name, allow_tag, is_component, explicit_registration, id)"]
        Init["void init(allow_tag)"]
        InitBuiltin["void init_builtin(world, id, allow_tag)"]
    end
    
    Type -.->|"inherits"| TypeImpl
    Component -.->|"inherits"| Entity
    Entity -.->|"inherits"| Id
    
    TypeImpl --> RegisterId
    TypeImpl --> Init
    TypeImpl --> InitBuiltin
```

Sources: [include/flecs/addons/cpp/component.hpp:157-234](), [include/flecs/addons/cpp/mixins/id/decl.hpp:27-150]()

## Type Name Extraction

The system uses compiler-specific introspection macros to extract type names at compile time. Each compiler provides different macros and formats for function signatures containing template type information.

**Compiler-Specific Macro Configuration**

| Compiler | Macro | Front Length Calculation | Back Length |
|----------|-------|--------------------------|-------------|
| Clang | `__PRETTY_FUNCTION__` | `ECS_FUNC_NAME_FRONT(type, name)` | `sizeof("]") - 1` |
| GCC | `__PRETTY_FUNCTION__` | `ECS_FUNC_NAME_FRONT(type, name)` | `sizeof("]") - 1` |
| MSVC | `__FUNCSIG__` | `ECS_FUNC_NAME_FRONT(type, name)` | `sizeof(">(void)") - 1` |

**Type Name Extraction Pipeline**
```mermaid
graph TD
    subgraph "Compile-Time Extraction"
        FuncName["ECS_FUNC_NAME macro"]
        FuncNameFront["ECS_FUNC_NAME_FRONT(type, name)"]
        FuncNameBack["ECS_FUNC_NAME_BACK"]
    end
    
    subgraph "Runtime Processing"
        GetTypeName["ecs_cpp_get_type_name(type_name, func_name, len, front_len)"]
        TrimTypeName["ecs_cpp_trim_type_name(typeName)"]
        StripPrefix["ecs_cpp_strip_prefix(typeName, prefix, prefix_len)"]
    end
    
    subgraph "Symbol Generation"
        GetSymbolName["ecs_cpp_get_symbol_name(symbol_name, type_name, len)"]
        ColonToDot["Replace :: with ."]
        TrimModule["ecs_cpp_trim_module(world, type_name)"]
    end
    
    FuncName --> GetTypeName
    GetTypeName --> TrimTypeName
    TrimTypeName --> StripPrefix
    
    TrimTypeName --> GetSymbolName
    GetSymbolName --> ColonToDot
    GetSymbolName --> TrimModule
```

The system strips common C++ type prefixes (`const`, `struct`, `class`, `enum`) [src/addons/flecs_cpp.c:15-23]() and trailing qualifiers (`*`, `&`, `const`) [src/addons/flecs_cpp.c:49-63]() to produce clean type names. Symbol names convert C++ namespace separators (`::`) to dots (`.`) for language-agnostic identifiers [src/addons/flecs_cpp.c:112-117]().

Sources: [include/flecs/addons/flecs_cpp.h:22-41](), [src/addons/flecs_cpp.c:25-91](), [src/addons/flecs_cpp.c:93-123](), [src/addons/flecs_cpp.c:177-212]()

## Lifecycle Hook Management

The system automatically registers lifecycle hooks based on type traits. Trivial types skip hook registration entirely to ease compiler burden [include/flecs/addons/cpp/component.hpp:56-59](). Non-trivial types receive hooks for construction, destruction, copying, and moving [include/flecs/addons/cpp/component.hpp:69-81]().

**Lifecycle Hook Registration Logic**
```mermaid
graph TD
    RegisterLifecycle["register_lifecycle_actions&lt;T&gt;(world, component)"]
    CheckTrivial["if constexpr (!std::is_trivially_default_constructible&lt;T&gt;::value)"]
    
    RegisterLifecycle --> CheckTrivial
    CheckTrivial -->|"false (trivial)"| SkipHooks["No hooks registered"]
    CheckTrivial -->|"true (non-trivial)"| CreateHooks["ecs_type_hooks_t cl = {}"]
    
    CreateHooks --> AssignCtor["cl.ctor = ctor&lt;T&gt;(cl.flags)"]
    AssignCtor --> AssignDtor["cl.dtor = dtor&lt;T&gt;(cl.flags)"]
    AssignDtor --> AssignCopy["cl.copy = copy&lt;T&gt;(cl.flags)"]
    AssignCopy --> AssignMove["cl.move = move&lt;T&gt;(cl.flags)"]
    
    AssignMove --> MaskFlags["cl.flags &= ECS_TYPE_HOOKS_ILLEGAL"]
    MaskFlags --> SetHooks["ecs_set_hooks_id(world, component, &cl)"]
```

If a type's move operations are illegal, the component is automatically marked with `flecs::Sparse` [include/flecs/addons/cpp/component.hpp:86-89]().

Sources: [include/flecs/addons/cpp/component.hpp:60-91](), [include/flecs/addons/cpp/component.hpp:93-102]()

## Enum Reflection System

Flecs provides compile-time enum reflection to automatically register enum constants as ECS entities. This system uses compiler-specific string parsing to extract constant names from template arguments.

**Enum Discovery Logic**
```mermaid
graph TD
    EnumAction["enum_action&lt;T&gt;()"] --> InitEnum["_::init_enum&lt;T&gt;"]
    InitEnum --> EnumData["enum_data&lt;T&gt;::register_for_world(world, id)"]
    
    subgraph "Validation"
        IsValid["enum_constant_is_valid&lt;E, C&gt;()"]
        GetConstName["ecs_cpp_get_constant_name()"]
    end
    
    EnumData --> IsValid
    IsValid -->|"Valid"| GetConstName
    GetConstName --> RegisterConst["ecs_cpp_enum_constant_register()"]
```

The system iterates through a range of values (up to `FLECS_ENUM_MAX`) to discover valid constants [include/flecs/addons/cpp/utils/enum.hpp:13-14](). It uses `__builtin_bit_cast` on modern compilers for safe conversion between integral values and enum types [include/flecs/addons/cpp/utils/enum.hpp:34-41]().

Sources: [include/flecs/addons/cpp/component.hpp:113-129](), [include/flecs/addons/cpp/utils/enum.hpp:48-217](), [src/addons/flecs_cpp.c:147-169](), [src/addons/flecs_cpp.c:481-537]()

## Bridge Layer (flecs_cpp.c)

The `flecs_cpp.c` file serves as the bridge between C++ template logic and the C core. It provides stable C symbols for complex string manipulation and registration logic that would be too heavy for headers.

| Function | Purpose |
|----------|---------|
| `ecs_cpp_component_register` | Core registration logic called by `type_impl<T>::register_id` [src/addons/flecs_cpp.c:214-217]() |
| `ecs_cpp_get_type_name` | Extracts type string from function signature [src/addons/flecs_cpp.c:81-91]() |
| `ecs_cpp_trim_module` | Trims module prefix if component is registered within a module scope [src/addons/flecs_cpp.c:177-212]() |
| `ecs_cpp_set` / `ecs_cpp_assign` | High-level component data setters [include/flecs/addons/flecs_cpp.h:183-205]() |

**Bridge Data Structures**
The `ecs_cpp_component_desc_t` structure passes all C++ type metadata to the C registration engine:
```c
typedef struct ecs_cpp_component_desc_t {
    ecs_entity_t id;
    // ...
    const char *name;
    const char *cpp_name;
    const char *cpp_symbol;
    size_t size;
    size_t alignment;
    ecs_cpp_type_action_t lifecycle_action;
    ecs_cpp_type_action_t enum_action;
    bool is_component;
    bool explicit_registration;
} ecs_cpp_component_desc_t;
```
Sources: [include/flecs/addons/flecs_cpp.h:104-120](), [src/addons/flecs_cpp.c:214-439]()

---

# Page: Entity Builder API

# Entity Builder API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/entity.hpp
- include/flecs/addons/cpp/entity_view.hpp
- include/flecs/addons/cpp/mixins/entity/builder.hpp
- include/flecs/addons/cpp/mixins/entity/impl.hpp
- include/flecs/addons/cpp/ref.hpp
- include/flecs/addons/cpp/type.hpp
- test/cpp/project.json
- test/cpp/src/Entity.cpp
- test/cpp/src/Enum.cpp
- test/cpp/src/Observer.cpp
- test/cpp/src/Query.cpp
- test/cpp/src/Refs.cpp
- test/cpp/src/main.cpp

</details>



This document covers the C++ fluent entity builder interface in Flecs. It focuses on the CRTP-based builder pattern, method chaining architecture, and the relationship between `entity_view`, `entity_builder`, and `entity` classes.

## Purpose and Architecture

The entity builder API provides a fluent, type-safe interface for constructing and modifying entities. It uses the Curiously Recurring Template Pattern (CRTP) to enable method chaining while maintaining type safety across inheritance hierarchies. The API is organized into three primary classes that form an inheritance chain, each adding progressively more functionality.

## Class Hierarchy and Inheritance

The entity builder API is structured as a three-tier inheritance hierarchy:

### Entity Builder Class Hierarchy

```mermaid
graph TB
    entity_view["entity_view<br/>Readonly operations"]
    entity_builder["entity_builder&lt;Self&gt;<br/>CRTP builder pattern"]
    entity["entity<br/>Full entity handle"]
    
    entity_view --> entity_builder
    entity_builder --> entity
    
    subgraph "entity_view capabilities"
        EVGet["get(), try_get()"]
        EVHas["has()"]
        EVEach["each()"]
        EVTarget["target()"]
    end
    
    subgraph "entity_builder capabilities"
        EBAdd["add(), remove()"]
        EBSet["set(), emplace()"]
        EBPairs["Pair operations"]
        EBChaining["Method chaining"]
    end
    
    subgraph "entity capabilities"
        EDestruct["destruct()"]
        EClone["clone()"]
        EMut["mut()"]
    end
    
    entity_view --> EVGet
    entity_view --> EVHas
    entity_view --> EVEach
    entity_view --> EVTarget
    
    entity_builder --> EBAdd
    entity_builder --> EBSet
    entity_builder --> EBPairs
    entity_builder --> EBChaining
    
    entity --> EDestruct
    entity --> EClone
    entity --> EMut
```
Sources: [include/flecs/addons/cpp/entity_view.hpp:30-30](), [include/flecs/addons/cpp/mixins/entity/builder.hpp:14-15](), [include/flecs/addons/cpp/entity.hpp:29-30]()

### CRTP Pattern for Method Chaining

The `entity_builder` class uses CRTP to enable fluent method chaining while preserving the actual derived type. This ensures that calling `.add<T>()` on an `entity` object returns an `entity` reference, not a base builder reference.

```mermaid
graph LR
    subgraph "Code Structure"
        EB["entity_builder&lt;Self&gt;"]
        to_base["to_base() const"]
        SelfRef["static_cast&lt;const Self&&gt;(*this)"]
    end
    
    subgraph "Fluent Call Chain"
        E["entity e"]
        Add[".add&lt;Position&gt;()"]
        Set[".set&lt;Velocity&gt;({1, 1})"]
        Dest[".destruct()"]
    end
    
    EB --> to_base
    to_base --> SelfRef
    E --> Add
    Add -- "returns const entity&" --> Set
    Set -- "returns const entity&" --> Dest
```
The `to_base()` method implementation enables this pattern by casting back to the derived type:
[include/flecs/addons/cpp/mixins/entity/builder.hpp:1094-1096]()

Sources: [include/flecs/addons/cpp/mixins/entity/builder.hpp:14-17](), [include/flecs/addons/cpp/mixins/entity/builder.hpp:29-30]()

## Component Operations

The entity builder provides several categories of component operations, each with specific semantics and use cases.

### Add and Remove Operations

The builder supports adding and removing components, tags, and pairs. These operations typically wrap the underlying C API functions like `ecs_add_id` and `ecs_add_pair`.

*   **Tags/Components**: `add<T>()` or `add(id)`. [include/flecs/addons/cpp/mixins/entity/builder.hpp:24-30]()
*   **Pairs**: `add<First, Second>()` or `add(first, second)`. [include/flecs/addons/cpp/mixins/entity/builder.hpp:67-81]()
*   **Conditional**: `add_if(cond, id)` adds if true, removes if false. [include/flecs/addons/cpp/mixins/entity/builder.hpp:128-134]()

Sources: [include/flecs/addons/cpp/mixins/entity/builder.hpp:19-70](), [include/flecs/addons/cpp/mixins/entity/builder.hpp:128-134]()

### Component Modification Operations

The builder provides multiple patterns for modifying component data:

| Operation | Purpose | Data Flow |
|-----------|---------|-----------|
| `set<T>(value)` | Sets a component value. | Calls `ecs_cpp_set` internally. [include/flecs/addons/cpp/mixins/entity/builder.hpp:538-542]() |
| `emplace<T>(args...)` | Constructs component in-place. | Uses `FLECS_PLACEMENT_NEW`. [include/flecs/addons/cpp/mixins/entity/builder.hpp:623-633]() |
| `ensure<T>()` | Gets or adds mutable component. | Calls `ecs_ensure_id`. [include/flecs/addons/cpp/entity.hpp:138-144]() |
| `insert(callback)` | Runs a delegate to populate data. | Uses `entity_with_delegate`. [include/flecs/addons/cpp/mixins/entity/impl.hpp:23-27]() |

Sources: [include/flecs/addons/cpp/mixins/entity/builder.hpp:532-657](), [include/flecs/addons/cpp/entity.hpp:129-160]()

## Pair and Relationship Operations

Pairs are a core feature of Flecs relationships. The builder API provides specific overloads for handling them efficiently.

### Enum Constant Pairs
If a type is an enum, `add(value)` automatically creates a pair of `(EnumType, EnumConstant)`.
[include/flecs/addons/cpp/mixins/entity/builder.hpp:41-49]()

### Relationship Shortcuts
The builder includes dedicated methods for common Flecs relationships:
*   `child_of(parent)`: Adds `(ChildOf, parent)`. [include/flecs/addons/cpp/mixins/entity/builder.hpp:226-229]()
*   `is_a(parent)`: Adds `(IsA, parent)`. [include/flecs/addons/cpp/mixins/entity/builder.hpp:209-212]()
*   `depends_on(entity)`: Adds `(DependsOn, entity)`. [include/flecs/addons/cpp/mixins/entity/builder.hpp:249-252]()
*   `slot()`: Adds a `SlotOf` relationship to the current parent. [include/flecs/addons/cpp/mixins/entity/builder.hpp:286-296]()

Sources: [include/flecs/addons/cpp/mixins/entity/builder.hpp:209-296]()

## Entity View and Mutability

The `entity_view` class provides read-only access to an entity. To perform mutable operations from a view (e.g., inside a system iteration), the `mut()` method must be used to create a mutable `entity` handle for a specific stage.

```mermaid
graph LR
    EV["entity_view (Read-only)"]
    Stage["flecs::world (Stage)"]
    E["entity (Mutable)"]
    
    EV -- "mut(stage)" --> E
    E -- "add&lt;T&gt;()" --> Defer["Deferred Operation Queue"]
```
Implementation of `mut()`: [include/flecs/addons/cpp/mixins/entity/impl.hpp:72-76]()

Sources: [include/flecs/addons/cpp/entity_view.hpp:1-11](), [include/flecs/addons/cpp/mixins/entity/impl.hpp:72-92]()

## Component Refs
For high-performance access where the same component is retrieved multiple times for the same entity, the `ref<T>` class caches the component location.

*   `ref<T>` is constructed from an entity and component ID. [include/flecs/addons/cpp/ref.hpp:119-121]()
*   It uses `ecs_ref_init_id` to initialize the internal cache. [include/flecs/addons/cpp/ref.hpp:48-48]()
*   Access via `get()` or `operator->()` uses `ecs_ref_get_id`. [include/flecs/addons/cpp/ref.hpp:67-69]()

Sources: [include/flecs/addons/cpp/ref.hpp:19-151]()

---

# Page: Enum Reflection

# Enum Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/component.hpp
- include/flecs/addons/cpp/utils/enum.hpp
- include/flecs/addons/flecs_cpp.h
- src/addons/flecs_cpp.c
- test/meta/src/BitmaskTypes.c
- test/meta/src/EnumTypes.c

</details>



This page documents the compile-time enum reflection system in Flecs' C++ API, which automatically discovers enumeration constants and their names without requiring manual registration. This feature enables enums to be registered as ECS types with their constants represented as child entities.

For general component registration (non-enum types), see [Component Registration](). For runtime type metadata and serialization, see [Meta Reflection]().

## Overview and Purpose

Enum reflection allows C++ enum types to be automatically registered in a Flecs world with all their constants discovered at compile time. The system uses template metaprogramming and compiler intrinsics to extract enum constant names and values, then creates corresponding entities in the ECS world hierarchy. This enables enums to participate in queries, serialization, and other reflection-based features without manual constant enumeration.

The reflection process occurs in two phases:
1. **Compile-time**: Template machinery iterates potential enum values, validates them, and extracts their names from compiler function signatures.
2. **Runtime**: Valid constants are registered as entities with `EcsConstant` relationships to the parent enum entity.

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:1-593]()

## Compiler Support Detection

Enum reflection requires specific compiler features to extract type names from function signatures. Support is automatically detected and can be disabled via compile-time flags.

### Supported Compilers

| Compiler | Minimum Version | Detection Macro |
|----------|----------------|-----------------|
| Clang | Any | `__clang__` |
| GCC | 7.5+ | `__GNUC__ > 7` or `(__GNUC__ == 7 && __GNUC_MINOR__ >= 5)` |
| MSVC | Any | `_WIN32` (when not Clang/GCC) |

The support flag `FLECS_CPP_ENUM_REFLECTION_SUPPORT` is set to 1 if reflection is available, 0 otherwise. Applications can define `FLECS_CPP_NO_ENUM_REFLECTION` to disable reflection even on supported compilers [include/flecs/addons/cpp/utils/enum.hpp:16-32]().

```mermaid
graph TB
    Preprocessor["Preprocessor Check"]
    UserDisable["FLECS_CPP_NO_ENUM_REFLECTION<br/>defined?"]
    CompilerCheck["Compiler Detection"]
    
    Clang["Clang Compiler"]
    GCC["GCC >= 7.5"]
    MSVC["MSVC Compiler"]
    Unsupported["Unsupported Compiler"]
    
    SupportEnabled["FLECS_CPP_ENUM_REFLECTION_SUPPORT = 1"]
    SupportDisabled["FLECS_CPP_ENUM_REFLECTION_SUPPORT = 0"]
    
    Preprocessor --> UserDisable
    UserDisable -->|Yes| SupportDisabled
    UserDisable -->|No| CompilerCheck
    
    CompilerCheck --> Clang
    CompilerCheck --> GCC
    CompilerCheck --> MSVC
    CompilerCheck --> Unsupported
    
    Clang --> SupportEnabled
    GCC --> SupportEnabled
    MSVC --> SupportEnabled
    Unsupported --> SupportDisabled
    
    SupportEnabled --> EnabledFeatures["enum_reflection<br/>enum_constant_is_valid<br/>enum_constant_to_name"]
    SupportDisabled --> ManualReg["Manual Registration<br/>register_constant()"]
```

**Diagram: Compile-time support detection flow**

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:16-32](), [include/flecs/addons/cpp/component.hpp:114-129]()

## Constant Validation Mechanism

The core of enum reflection is the ability to determine at compile time whether an integral value represents a valid enum constant. This is accomplished by analyzing compiler-generated function signatures.

### Function Signature Analysis

Each compiler produces distinct function signature patterns when instantiating templates with enum constants:

**Clang (< 13)**:
```
bool enum_constant_is_valid() [T = MyEnum, C = MyEnum::Value]  // Valid
bool enum_constant_is_valid() [T = MyEnum, C = 42]              // Invalid (numeric)
```

**Clang (>= 13)**:
```
bool enum_constant_is_valid() [E C = MyEnum::Value]  // Valid
bool enum_constant_is_valid() [E C = (MyEnum)42]     // Invalid (cast syntax)
```

**GCC**:
```
constexpr bool enum_constant_is_valid() [with T = MyEnum, E C = MyEnum::Value]  // Valid
constexpr bool enum_constant_is_valid() [with T = MyEnum, E C = (MyEnum)42]     // Invalid
```

**MSVC**:
```
bool __cdecl enum_constant_is_valid<MyEnum,MyEnum::Value>(void)  // Valid
bool __cdecl enum_constant_is_valid<MyEnum,(MyEnum)0x2a>(void)   // Invalid (hex)
```

The `enum_constant_is_valid<E, C>()` template function examines specific positions in `ECS_FUNC_NAME` to detect these patterns. Valid constants show the enum constant name, while invalid values show numeric literals or cast syntax [include/flecs/addons/cpp/utils/enum.hpp:134-196]().

```mermaid
graph LR
    Template["enum_constant_is_valid&lt;E, C&gt;()"]
    
    FuncName["ECS_FUNC_NAME<br/>__PRETTY_FUNCTION__<br/>or __FUNCSIG__"]
    
    Parse["Parse Signature<br/>at Offset"]
    
    CheckChar{"Character at<br/>Position"}
    
    Digit["0-9"]
    OpenParen["'('"]
    EnumName["Enum Constant<br/>Name"]
    
    Invalid["return false"]
    Valid["return true"]
    
    Template --> FuncName
    FuncName --> Parse
    Parse --> CheckChar
    
    CheckChar --> Digit
    CheckChar --> OpenParen
    CheckChar --> EnumName
    
    Digit --> Invalid
    OpenParen --> Invalid
    EnumName --> Valid
```

**Diagram: Constant validation logic using function signature inspection**

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:123-196](), [include/flecs/addons/flecs_cpp.h:19-41]()

## Iteration Strategy

To discover all enum constants, the reflection system must iterate through potential values. Two iteration strategies are employed: range iteration for sequential values and bitmask iteration for flag enums.

### Range and Bitmask Iteration

The `enum_reflection<E, Handler>` class template provides iteration methods that recursively divide the search space to minimize template instantiation depth:

*   `each_enum_range<Low, High>`: Iterates sequential values from Low to High using divide-and-conquer [include/flecs/addons/cpp/utils/enum.hpp:239-270]().
*   `each_mask_range<Low, High>`: Iterates power-of-2 bitmask values by repeatedly shifting right [include/flecs/addons/cpp/utils/enum.hpp:272-303]().

The iteration process calls `Handler::handle_constant<Value>()` for each potential value, allowing different handlers to count constants or collect names [include/flecs/addons/cpp/utils/enum.hpp:219-237]().

```mermaid
graph TB
    Start["each_enum()"]
    
    Sequential["each_enum_range&lt;0, MAX&gt;<br/>Sequential Values"]
    Bitmasks["each_mask_range&lt;MAX, high_bit&gt;<br/>Bitmask Values"]
    
    DivideSeq["Divide Range<br/>Recursively"]
    ShiftBits["Shift Bits<br/>Right"]
    
    HandleConst["Handler::handle_constant&lt;V&gt;()"]
    
    CheckValid{"enum_constant_is_valid&lt;V&gt;()"}
    
    Process["Process Valid<br/>Constant"]
    Skip["Skip Invalid<br/>Value"]
    
    Start --> Sequential
    Sequential --> DivideSeq
    DivideSeq --> HandleConst
    
    Start --> Bitmasks
    Bitmasks --> ShiftBits
    ShiftBits --> HandleConst
    
    HandleConst --> CheckValid
    CheckValid -->|true| Process
    CheckValid -->|false| Skip
    
    Process --> Increment["Increment Counter<br/>Store Metadata<br/>etc."]
```

**Diagram: Two-phase enum constant iteration strategy**

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:239-303]()

### Maximum Enum Value

By default, the system searches values up to 126 (the maximum value representable by `int8_t`). This limit can be overridden per-enum using the `FLECS_ENUM_LAST` macro [include/flecs/addons/cpp/utils/enum.hpp:11-14]():

```cpp
FLECS_ENUM_LAST(MyEnum, MyEnum::CustomMax)
```

This specializes the `enum_last<E>` trait to provide a custom upper bound [include/flecs/addons/cpp/utils/enum.hpp:69-84]().

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:11-84]()

## Compile-time Metadata Collection

The `enum_type<E>` class template instantiates at compile time to build a metadata array for each enum type. This array contains information about each discovered constant.

### The enum_constant Structure

Each constant is represented by an `enum_constant<T>` struct containing [include/flecs/addons/cpp/utils/enum.hpp:306-312]():

| Field | Type | Description |
|-------|------|-------------|
| `index` | `int32_t` | Global index for world-local entity ID lookup |
| `value` | `T` | The actual enum value |
| `offset` | `T` | Difference from previous value (for iteration) |
| `name` | `const char*` | Constant name extracted from signature |

### Reflection Handlers

Two handler types are used during initialization:
*   `reflection_count`: Counts valid constants to determine array size at compile time [include/flecs/addons/cpp/utils/enum.hpp:322-332]().
*   `reflection_init`: Populates the `constants[]` array with metadata for each valid constant [include/flecs/addons/cpp/utils/enum.hpp:334-385]().

The `reflection_init` handler also tracks whether constants are contiguous (sequential starting from 0), which enables faster lookup optimization [include/flecs/addons/cpp/utils/enum.hpp:362-371]().

```mermaid
graph TB
    EnumType["enum_type&lt;E&gt;::get()"]
    
    CountPhase["reflection_count<br/>Handler"]
    CountLoop["each_enum()"]
    CountArray["constants_size = N"]
    
    InitPhase["reflection_init<br/>Handler"]
    InitLoop["each_enum()"]
    
    ExtractName["enum_constant_to_name&lt;E, V&gt;()"]
    ParseSig["ecs_cpp_get_constant_name()"]
    
    StoreMetadata["constants[i].value<br/>constants[i].offset<br/>constants[i].name<br/>constants[i].index"]
    
    CheckContig{"Contiguous?"}
    SetContig["has_contiguous = true<br/>contiguous_until = N"]
    SetSparse["has_contiguous = false"]
    
    EnumType --> CountPhase
    CountPhase --> CountLoop
    CountLoop --> CountArray
    
    EnumType --> InitPhase
    InitPhase --> InitLoop
    InitLoop --> ExtractName
    ExtractName --> ParseSig
    ParseSig --> StoreMetadata
    
    StoreMetadata --> CheckContig
    CheckContig -->|Yes| SetContig
    CheckContig -->|No| SetSparse
```

**Diagram: Two-pass compilation process for building enum metadata**

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:314-404](), [src/addons/flecs_cpp.c:150-169]()

## Runtime Registration

Once compile-time reflection has built the enum metadata, runtime registration creates entities for the enum type and its constants.

### Registration Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant TypeImpl as "_::type_impl&lt;E&gt;"
    participant ComponentReg as "ecs_cpp_component_register"
    participant EnumInit as "ecs_cpp_enum_init"
    participant EnumType as "_::enum_type&lt;E&gt;"
    participant ConstReg as "ecs_cpp_enum_constant_register"
    participant World as "ecs_world_t"
    
    App->>TypeImpl: "register_id(world)"
    TypeImpl->>ComponentReg: "Register enum type"
    
    alt "enum_action is set"
        ComponentReg->>EnumInit: "enum_action(world, id)"
        EnumInit->>World: "ecs_ensure(id, EcsEnum)"
        EnumInit->>World: "Set underlying_type"
    end
    
    EnumInit->>EnumType: "register_for_world()"
    
    loop "For each constant"
        EnumType->>ConstReg: "Register constant entity"
        ConstReg->>World: "ecs_entity() with parent scope"
        ConstReg->>World: "ecs_set_id(Constant, value)"
    end
```

**Diagram: Runtime enum registration sequence**

**Sources**: [include/flecs/addons/cpp/component.hpp:192-224](), [src/addons/flecs_cpp.c:214-230](), [src/addons/flecs_cpp.c:459-479](), [src/addons/flecs_cpp.c:481-537](), [include/flecs/addons/cpp/utils/enum.hpp:414-433]()

### Entity Hierarchy

When an enum `MyEnum` is registered, the following entity structure is created:

```
MyEnum (entity with EcsComponent, EcsEnum)
├── MyEnum::ConstantA (entity with Constant<underlying_type>)
├── MyEnum::ConstantB (entity with Constant<underlying_type>)
└── MyEnum::ConstantC (entity with Constant<underlying_type>)
```

Each constant entity is a child of the enum entity (via `ChildOf` relationship) and contains a `(Constant, underlying_type)` pair component with the constant's value [src/addons/flecs_cpp.c:481-537]().

### Constant Name Trimming

The registration process automatically removes redundant enum prefixes from constant names. If a constant name starts with the enum name (optionally followed by `_`), that prefix is stripped [src/addons/flecs_cpp.c:497-504]():

```cpp
enum MyEnum { MyEnum_First, MyEnum_Second };
// Registered as: MyEnum::First, MyEnum::Second
```

**Sources**: [src/addons/flecs_cpp.c:481-537]()

## Runtime Enum Access

After registration, applications can query enum metadata through the `enum_data<E>` class, which wraps the compile-time `enum_type<E>` singleton with a world pointer.

### enum_data Interface

```cpp
auto data = flecs::enum_type<MyEnum>(world);

// Check if value is valid
bool valid = data.is_valid(MyEnum::Value);

// Find constant index
int idx = data.index_by_value(MyEnum::Value);

// Get entity handles
flecs::entity enum_entity = data.entity();
flecs::entity const_entity = data.entity(MyEnum::Value);
```

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:470-590]()

### Value Lookup Strategy

The `index_by_value()` method uses an optimized lookup strategy based on whether constants are contiguous [include/flecs/addons/cpp/utils/enum.hpp:511-528]():
*   **Contiguous case**: Direct array indexing if `value < contiguous_until`.
*   **Sparse case**: Linear search through `constants[]` array, accumulating offsets.

```mermaid
graph TB
    Lookup["index_by_value(value)"]
    
    CheckContig{"value &lt; contiguous_until<br/>&&<br/>has_contiguous?"}
    
    DirectIndex["return value"]
    
    LinearSearch["Iterate constants[]"]
    Accumulate["accumulator += offset"]
    Compare{"accumulator == value?"}
    Found["return index"]
    NotFound["return -1"]
    
    Lookup --> CheckContig
    CheckContig -->|Yes| DirectIndex
    CheckContig -->|No| LinearSearch
    
    LinearSearch --> Accumulate
    Accumulate --> Compare
    Compare -->|Yes| Found
    Compare -->|No| LinearSearch
    LinearSearch -->|End| NotFound
```

**Diagram: Hybrid lookup algorithm for enum constant indices**

**Sources**: [include/flecs/addons/cpp/utils/enum.hpp:511-528]()

## Integration with Component Registration

Enum reflection integrates with the general component registration system through the `enum_action<T>()` function selector.

### Registration Hook

The `type_impl<T>::register_id()` function checks if a type is an enum and sets the appropriate action [include/flecs/addons/cpp/component.hpp:192-224]():

```cpp
ecs_cpp_component_desc_t desc = {
    // ...
    .lifecycle_action = lifecycle_action<T>(),
    .enum_action = enum_action<T>(),
    // ...
};
```

The `enum_action<T>()` function returns `&_::init_enum<T>` if `T` is an enum type [include/flecs/addons/cpp/component.hpp:114-129]().

**Sources**: [include/flecs/addons/cpp/component.hpp:114-224]()

## Implementation Details

### Bit Cast Utilities

To safely convert integral values to enum values during template instantiation, the system uses bit cast operations when available [include/flecs/addons/cpp/utils/enum.hpp:34-41]():

```cpp
#if defined(__clang__) && __clang_major__ >= 16
#define flecs_enum_cast(T, v) __builtin_bit_cast(T, v)
#elif defined(__GNUC__) && __GNUC__ > 10
#define flecs_enum_cast(T, v) __builtin_bit_cast(T, v)
#else
#define flecs_enum_cast(T, v) static_cast<T>(v)
#endif
```

### Type Name Extraction

Constant names are extracted by parsing `ECS_FUNC_NAME` at runtime, looking for the last occurrence of specific delimiters before the function name suffix [src/addons/flecs_cpp.c:150-169]():

```cpp
const char *start = flecs_cpp_func_rchr(func_name, f_len, fb_len, ' ');
start = flecs_cpp_func_max(start, flecs_cpp_func_rchr(func_name, f_len, fb_len, ')'));
start = flecs_cpp_func_max(start, flecs_cpp_func_rchr(func_name, f_len, fb_len, ':'));
start = flecs_cpp_func_max(start, flecs_cpp_func_rchr(func_name, f_len, fb_len, ','));
```

**Sources**: [src/addons/flecs_cpp.c:150-169](), [include/flecs/addons/cpp/utils/enum.hpp:199-207]()

---

# Page: Query and System Builders

# Query and System Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/delegate.hpp
- include/flecs/addons/cpp/impl/iter.hpp
- include/flecs/addons/cpp/iter.hpp
- include/flecs/addons/cpp/mixins/observer/builder_i.hpp
- include/flecs/addons/cpp/mixins/observer/impl.hpp
- include/flecs/addons/cpp/mixins/query/builder_i.hpp
- include/flecs/addons/cpp/mixins/query/impl.hpp
- include/flecs/addons/cpp/mixins/system/builder.hpp
- include/flecs/addons/cpp/mixins/system/builder_i.hpp
- include/flecs/addons/cpp/mixins/system/impl.hpp
- include/flecs/addons/cpp/mixins/term/builder_i.hpp
- include/flecs/addons/cpp/utils/iterable.hpp
- include/flecs/addons/cpp/utils/node_builder.hpp
- test/cpp/src/QueryBuilder.cpp
- test/cpp/src/SystemBuilder.cpp

</details>



This page documents the C++ builder interfaces for creating type-safe queries, systems, and observers in Flecs. The builders provide template-based, fluent APIs that wrap the underlying C descriptors with compile-time type checking and automatic callback bridging via a delegate mechanism.

## Overview

The C++ API provides builder classes that enable type-safe construction of queries and systems through template metaprogramming and method chaining. The builders serve two primary functions:

1.  **Type Safety**: Encode component types in template parameters to verify at compile-time that callback signatures match query terms.
2.  **Callback Bridging**: Convert C++ lambdas and functors to C function pointers through a delegate mechanism that handles context management and field extraction.

The builders integrate with the C++ component registration system to automatically map template types to their registered entity IDs.

**Sources:** [include/flecs/addons/cpp/mixins/query/builder_i.hpp:18-23](), [include/flecs/addons/cpp/delegate.hpp:1-4]()

---

## Builder Architecture

```mermaid
graph TB
    subgraph "C++ Template Layer"
        QueryBuilder["flecs::query_builder&lt;Components...&gt;"]
        SystemBuilder["flecs::system_builder&lt;Components...&gt;"]
        ObserverBuilder["flecs::observer_builder&lt;Components...&gt;"]
        EachFunc["Lambda/Functor<br/>void(Comp1&, Comp2&)"]
    end
    
    subgraph "Delegate Bridge"
        DelegateType["_::each_delegate&lt;Func, Components...&gt;"]
        DelegateInvoke["static void run(ecs_iter_t*)"]
        FieldPtrs["_::field_ptrs&lt;Components...&gt;"]
    end
    
    subgraph "C API Layer"
        QueryDesc["ecs_query_desc_t"]
        SystemDesc["ecs_system_desc_t"]
        ObsDesc["ecs_observer_desc_t"]
        IterCallback["void(*)(ecs_iter_t*)"]
    end
    
    subgraph "Type Resolution"
        TypeImpl["flecs::_::type&lt;T&gt;::id(world)"]
    end
    
    QueryBuilder --> DelegateType
    SystemBuilder --> DelegateType
    ObserverBuilder --> DelegateType
    EachFunc --> DelegateType
    
    DelegateType --> DelegateInvoke
    DelegateType --> FieldPtrs
    DelegateInvoke --> IterCallback
    
    QueryBuilder --> TypeImpl
    SystemBuilder --> TypeImpl
    
    QueryBuilder --> QueryDesc
    SystemBuilder --> SystemDesc
    ObserverBuilder --> ObsDesc
    
    IterCallback --> QueryDesc
    IterCallback --> SystemDesc
    IterCallback --> ObsDesc
```

### Builder Lifecycle Flow

1.  **Template Instantiation**: The user creates a builder (e.g., `ecs.query_builder<Position, Velocity>()`) which inherits from `query_builder_i` [include/flecs/addons/cpp/mixins/query/builder_i.hpp:17-18]().
2.  **Method Chaining**: Methods like `.with<T>()` or `.term()` populate the underlying C descriptor [include/flecs/addons/cpp/mixins/query/builder_i.hpp:63-71]().
3.  **Delegate Creation**: When a callback is provided (e.g., via `.each()`), a `_::each_delegate` is created. This delegate captures the lambda and provides a static `run` function compatible with the C API [include/flecs/addons/cpp/delegate.hpp:178-185]().
4.  **Field Extraction**: The delegate uses `_::field_ptrs` to map the `ecs_iter_t` fields to the component types requested in the template [include/flecs/addons/cpp/delegate.hpp:56-68]().
5.  **Finalization**: The `.build()` call (or implicit conversion) triggers the corresponding C init function (e.g., `ecs_query_init`, `ecs_system_init`, `ecs_observer_init`) [include/flecs/addons/cpp/mixins/query/impl.hpp:45-46](), [include/flecs/addons/cpp/mixins/system/impl.hpp:88-91]().

**Sources:** [include/flecs/addons/cpp/delegate.hpp:17-46](), [include/flecs/addons/cpp/mixins/query/builder_i.hpp:17-35](), [include/flecs/addons/cpp/mixins/system/builder_i.hpp:17-25]()

---

## Query Builder Pattern

The `query_builder_i` provides a fluent interface for constructing complex query patterns. It manages an internal `ecs_query_desc_t` [include/flecs/addons/cpp/mixins/query/builder_i.hpp:20-23]().

### Core Builder Methods

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `with<T>()` | Add a required component | Resolves ID via `_::type<T>::id()` [include/flecs/addons/cpp/mixins/query/builder_i.hpp:64-71]() |
| `without<T>()` | Exclude a component | Shorthand for `.with<T>().not_()` [include/flecs/addons/cpp/mixins/query/builder_i.hpp:162-165]() |
| `cached()` | Enable auto-caching | Sets `cache_kind` to `QueryCacheAuto` [include/flecs/addons/cpp/mixins/query/builder_i.hpp:38-40]() |
| `expr(str)` | Use DSL string | Sets `desc_->expr` [include/flecs/addons/cpp/mixins/query/builder_i.hpp:49-57]() |
| `term()` | Next term | Increments `term_index_` and returns `term_builder_i` [include/flecs/addons/cpp/mixins/query/builder_i.hpp:243-252]() |

### Term Customization
The builder inherits from `term_builder_i`, allowing fine-grained control over individual terms:
*   **Traversal**: `.up(relationship)` allows searching up the hierarchy [include/flecs/addons/cpp/mixins/term/builder_i.hpp:225-231]().
*   **References**: `.src()`, `.first()`, `.second()` select which part of the term to modify [include/flecs/addons/cpp/mixins/term/builder_i.hpp:118-139]().
*   **Variables**: `.var("name")` marks a term as a query variable [include/flecs/addons/cpp/mixins/term/builder_i.hpp:66-71]().

**Sources:** [include/flecs/addons/cpp/mixins/query/builder_i.hpp:17-100](), [include/flecs/addons/cpp/mixins/term/builder_i.hpp:102-140]()

---

## System and Observer Builders

System and Observer builders extend the query builder, adding scheduling and event-specific configuration.

### System Builder
The `system_builder_i` manages `ecs_system_desc_t` [include/flecs/addons/cpp/mixins/system/builder_i.hpp:17-25]().

*   **Scheduling**: `.kind(phase)` assigns the system to a pipeline phase [include/flecs/addons/cpp/mixins/system/builder_i.hpp:31-34]().
*   **Execution**: `.interval(sec)` or `.rate(n)` controls frequency [include/flecs/addons/cpp/mixins/system/builder_i.hpp:82-111]().
*   **Threading**: `.multi_threaded(bool)` toggles worker thread execution [include/flecs/addons/cpp/mixins/system/builder_i.hpp:61-64]().

### Observer Builder
The `observer_builder_i` manages `ecs_observer_desc_t` [include/flecs/addons/cpp/mixins/observer/builder_i.hpp:16-29]().

*   **Events**: `.event<T>()` or `.event(id)` specifies which events trigger the observer [include/flecs/addons/cpp/mixins/observer/builder_i.hpp:34-46]().
*   **Yield Existing**: `.yield_existing()` triggers the observer for entities already matching the query [include/flecs/addons/cpp/mixins/observer/builder_i.hpp:49-52]().

**Sources:** [include/flecs/addons/cpp/mixins/system/builder_i.hpp:17-155](), [include/flecs/addons/cpp/mixins/observer/builder_i.hpp:16-82]()

---

## Delegate Bridge and Lambda Integration

The delegate bridge is the core mechanism that allows C++ lambdas to be used as C callbacks.

```mermaid
graph LR
    subgraph "Delegate Logic"
        Iter["ecs_iter_t*"]
        Ctx["binding_ctx"]
        Func["Stored Lambda"]
    end
    
    subgraph "Field Mapping"
        FieldPtrs2["field_ptrs&lt;T...&gt;"]
        EachField["each_field&lt;T&gt;"]
        EachRef["each_ref_field&lt;T&gt;"]
    end
    
    Iter --> Ctx
    Ctx --> Func
    Iter --> FieldPtrs2
    FieldPtrs2 --> EachField
    EachField --> Invoke["func(args...)"]
    EachRef --> Invoke
```

### Type-Safe Argument Resolution
The `each_field` template determines how to pass data to the lambda based on the argument type [include/flecs/addons/cpp/delegate.hpp:117-118]():
*   **References (`T&`)**: Returns a direct reference to the component in the table [include/flecs/addons/cpp/delegate.hpp:132-143]().
*   **Pointers (`T*`)**: Handles optional components by returning `nullptr` if the component is missing [include/flecs/addons/cpp/delegate.hpp:179-194]().
*   **Tags**: If a type is empty, it returns a default-constructed temporary since there is no data to point to [include/flecs/addons/cpp/delegate.hpp:163-174]().
*   **References (`field.is_ref`)**: If the term matches a shared component or a component from another entity, the `each_ref_field` ensures the index is pinned to 0 [include/flecs/addons/cpp/delegate.hpp:199-221]().

### Delegate Invocation
The `each_delegate::run` method iterates over the `ecs_iter_t` count, populating arguments for each row and invoking the user lambda [include/flecs/addons/cpp/delegate.hpp:255-278]().

**Sources:** [include/flecs/addons/cpp/delegate.hpp:49-221](), [include/flecs/addons/cpp/delegate.hpp:240-280]()

---

## Node Builder Pattern

The `node_builder` (found in `include/flecs/addons/cpp/utils/node_builder.hpp`) provides a hierarchical way to define queries or entities within a scope. It is used to implement the `.scope_open()` and `.scope_close()` methods in the query builder [include/flecs/addons/cpp/mixins/query/builder_i.hpp:235-241]().

This pattern allows the builder to track nesting levels, which is translated to `flecs::ScopeOpen` and `flecs::ScopeClose` terms in the underlying C query [include/flecs/addons/cpp/mixins/query/builder_i.hpp:236,241]().

**Sources:** [include/flecs/addons/cpp/mixins/query/builder_i.hpp:234-242](), [include/flecs/addons/cpp/utils/node_builder.hpp:1-10]()

---

## Iteration and Field Access

Once a query is built, it can be iterated using `each()`, `run()`, or by manually obtaining an `iter` object [include/flecs/addons/cpp/utils/iterable.hpp:22-52]().

### Iterable Interface
Classes like `query` and `system` inherit from `iterable`, providing:
*   **`.each(func)`**: Iterates over every entity individually [include/flecs/addons/cpp/utils/iterable.hpp:33-40]().
*   **`.run(func)`**: Invokes the callback once per table/match, passing a `flecs::iter` object [include/flecs/addons/cpp/utils/iterable.hpp:49-53]().
*   **`.page(offset, limit)`**: Returns a `page_iterable` for pagination [include/flecs/addons/cpp/utils/iterable.hpp:93-100]().

### The `flecs::iter` Wrapper
The `flecs::iter` struct wraps the C `ecs_iter_t` and provides C++ friendly accessors [include/flecs/addons/cpp/iter.hpp:68-78]():
*   **`.field<T>(index)`**: Returns a `flecs::field<T>` wrapper around the component array [include/flecs/addons/cpp/impl/iter.hpp:79-98]().
*   **`.entity(row)`**: Returns the `flecs::entity` handle for a specific row in the current table [include/flecs/addons/cpp/impl/iter.hpp:32-36]().
*   **`.delta_time()`**: Accesses the frame time [include/flecs/addons/cpp/iter.hpp:123-125]().

**Sources:** [include/flecs/addons/cpp/utils/iterable.hpp:21-176](), [include/flecs/addons/cpp/iter.hpp:68-268](), [include/flecs/addons/cpp/impl/iter.hpp:8-136]()

---

# Page: World and Modules

# World and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/flecs.hpp
- include/flecs/addons/cpp/impl/world.hpp
- include/flecs/addons/cpp/mixins/module/impl.hpp
- include/flecs/addons/cpp/world.hpp
- test/addons/src/Modules.c
- test/cpp/src/Module.cpp
- test/cpp/src/World.cpp

</details>



This document covers the C++ wrapper for the Flecs world container and the module system for organizing code into reusable units. The `flecs::world` class provides RAII lifecycle management and a fluent API for world operations, while modules enable hierarchical organization of components, systems, and other entities.

## World Wrapper

The `flecs::world` class is a C++ wrapper around `ecs_world_t*` that provides automatic lifetime management through RAII and reference counting.

### Construction and Lifecycle

The world can be constructed in multiple ways:

**Default Construction**
```cpp
flecs::world world;  // Calls ecs_init()
```

**Construction with Arguments**
```cpp
flecs::world world(argc, argv);  // Calls ecs_init_w_args()
```

**Wrapping Existing World**
```cpp
flecs::world world(existing_world_ptr);  // Claims reference
```

The constructor automatically calls `init_builtin_components()` to register core C++ types and initialize enabled addons like System, Timer, Doc, and Meta.

Sources: [include/flecs/addons/cpp/world.hpp:177-198](), [include/flecs/addons/cpp/impl/world.hpp:12-50]()

### Reference Counting

The world uses reference counting to manage shared ownership. Multiple `flecs::world` objects can reference the same underlying `ecs_world_t*`:

```mermaid
graph LR
    A["flecs::world a"] --> W["ecs_world_t*<br/>refcount=3"]
    B["flecs::world b"] --> W
    C["flecs::world c"] --> W
    
    W --> D["flecs_poly_claim()<br/>Increment"]
    W --> E["flecs_poly_release()<br/>Decrement"]
    E --> F{"refcount == 0?"}
    F -->|Yes| G["ecs_fini()"]
    F -->|No| H["Continue"]
```

**Reference Counting Operations (flecs::world lifecycle)**

| Operation | Function | Description |
|-----------|----------|-------------|
| Constructor from pointer | `flecs_poly_claim()` | Increments reference count |
| Copy constructor | `flecs_poly_claim()` | Creates new reference |
| Destructor | `flecs_poly_release()` | Decrements and destroys if zero |
| Move constructor | Transfer pointer | No refcount change |

Sources: [include/flecs/addons/cpp/world.hpp:202-247]()

### Implicit Conversion

The world wrapper provides implicit conversion to `world_t*` for seamless integration with C API functions:

```cpp
operator world_t*() const { return world_; }
```

This allows passing `flecs::world` directly to any C function expecting `ecs_world_t*`.

Sources: [include/flecs/addons/cpp/world.hpp:250]()

## World Operations

### Frame Control

Frame-based applications can manually control frame boundaries:

```mermaid
graph LR
    A["frame_begin()"] --> B["System Execution"]
    B --> C["frame_end()"]
    C --> D["Sleep for FPS"]
    D --> A
    
    A --> E["ecs_frame_begin()"]
    C --> F["ecs_frame_end()"]
```

**Frame Control Methods**

| Method | Underlying C Function | Purpose |
|--------|----------------------|---------|
| `frame_begin(delta_time)` | `ecs_frame_begin()` | Start frame, measure time |
| `frame_end()` | `ecs_frame_end()` | End frame, sleep if needed |
| `quit()` | `ecs_quit()` | Signal application exit |
| `should_quit()` | `ecs_should_quit()` | Check quit flag |

Sources: [include/flecs/addons/cpp/world.hpp:278-333]()

### Readonly and Deferred Operations

To ensure thread safety during iteration, the world can be put in readonly or deferred mode:

```mermaid
graph TB
    subgraph "Readonly Mode"
        A["readonly_begin()"] --> B["Queries can iterate<br/>Mutations deferred"]
        B --> C["readonly_end()"]
        C --> D["Merge deferred ops"]
    end
    
    subgraph "Deferred Mode"
        E["defer_begin()"] --> F["Operations queued<br/>Not executed"]
        F --> G["defer_end()"]
        G --> H["Execute queue"]
    end
    
    I["is_readonly()"]
    J["is_deferred()"]
```

**Deferring Operations**

| Method | C Function | Returns |
|--------|-----------|---------|
| `defer_begin()` | `ecs_defer_begin()` | `true` if state changed to deferred |
| `defer_end()` | `ecs_defer_end()` | `true` if state changed to non-deferred |
| `is_deferred()` | `ecs_is_deferred()` | Current defer state |
| `is_defer_suspended()` | `ecs_is_defer_suspended()` | Whether deferring is suspended |

Sources: [include/flecs/addons/cpp/world.hpp:335-428]()

### Staging for Multi-threading

Flecs supports multi-threaded execution through stages - isolated defer queues per thread:

```mermaid
graph TB
    W["flecs::world<br/>Main world"] --> S1["Stage 0<br/>Thread 0"]
    W --> S2["Stage 1<br/>Thread 1"]
    W --> S3["Stage 2<br/>Thread 2"]
    
    S1 --> Q1["Defer Queue"]
    S2 --> Q2["Defer Queue"]
    S3 --> Q3["Defer Queue"]
    
    Q1 --> M["merge()<br/>Sync point"]
    Q2 --> M
    Q3 --> M
    
    M --> W
```

**Stage Management**

| Method | C Function | Description |
|--------|-----------|-------------|
| `set_stage_count(n)` | `ecs_set_stage_count()` | Initialize N stages |
| `get_stage_count()` | `ecs_get_stage_count()` | Get stage count |
| `get_stage(id)` | `ecs_get_stage()` | Get stage for thread |
| `async_stage()` | `ecs_stage_new()` | Create async stage |
| `merge()` | `ecs_merge()` | Merge stage to world |

Sources: [include/flecs/addons/cpp/world.hpp:430-537]()

## Singleton Operations

Singleton components are components stored on their own entity (typically the component ID itself). The world provides convenient methods for singleton operations:

```mermaid
graph LR
    W["world"] --> S["Singleton Entity<br/>id == component_id"]
    S --> C["Component Data"]
    
    W --> SET["set&lt;T&gt;(value)"]
    W --> GET["get&lt;T&gt;()"]
    W --> HAS["has&lt;T&gt;()"]
    W --> MOD["modified&lt;T&gt;()"]
    
    SET --> S
    GET --> S
    HAS --> S
    MOD --> S
```

**Singleton Component Operations (on world)**

| Operation | Description | Example |
|-----------|-------------|---------|
| `set<T>(value)` | Set singleton component | `world.set<Config>({...})` |
| `get<T>()` | Get singleton component | `const Config& c = world.get<Config>()` |
| `has<T>()` | Check singleton exists | `if (world.has<Config>())` |
| `ensure<T>()` | Get mutable singleton | `Config& c = world.ensure<Config>()` |
| `modified<T>()` | Mark singleton modified | `world.modified<Config>()` |
| `singleton<T>()` | Get singleton entity | `auto e = world.singleton<Config>()` |

The implementation delegates to entity operations on the singleton entity using `_::type<T>::id(world_)`.

Sources: [include/flecs/addons/cpp/world.hpp:702-764](), [include/flecs/addons/cpp/impl/world.hpp:99-129]()

## Scope Management

Scopes determine the parent entity for newly created entities, enabling hierarchical organization.

**Scope Methods**

| Method | Description |
|--------|-------------|
| `set_scope(entity)` | Set current scope, returns previous. Calls `ecs_set_scope`. |
| `get_scope()` | Get current scope entity. Calls `ecs_get_scope`. |
| `scope(entity)` | Create scoped_world for RAII scope. |
| `use(entity, alias)` | Import an entity as an alias in the current scope. Calls `ecs_set_alias`. |

Sources: [include/flecs/addons/cpp/world.hpp:658-1167](), [include/flecs/addons/cpp/impl/world.hpp:81-105]()

## Module System

Modules organize components, systems, and other entities into reusable units with hierarchical namespacing.

### Module Registration Pattern

A module is defined as a C++ type with a constructor that takes `flecs::world&`.

```cpp
struct MyModule {
    MyModule(flecs::world& world) {
        // Register module entity
        world.module<MyModule>();
        
        // Register components in module scope
        world.component<MyComponent>();
    }
};
```

Sources: [test/cpp/src/World.cpp:12-17](), [test/cpp/src/Module.cpp:120-125]()

### Module Import Flow

The import process ensures modules are loaded once and properly registered.

```mermaid
graph TB
    START["world.import&lt;Module&gt;()"] --> LOOKUP["ecs_lookup_symbol()"]
    LOOKUP --> REGISTERED{"Module registered<br/>in this world?"}
    
    REGISTERED -->|No| IMPORT["_::do_import&lt;Module&gt;()"]
    IMPORT --> REGISTER["Register component&lt;Module&gt;()"]
    REGISTER --> SPARSE["Add flecs::Sparse"]
    SPARSE --> SINGLETON["Add flecs::Singleton"]
    SINGLETON --> SETSCOPE["Set scope to module"]
    SETSCOPE --> CTOR["world.emplace&lt;Module&gt;(world)"]
    CTOR --> ADDTAG["Add EcsModule tag"]
    ADDTAG --> RETURN["Return module entity"]
    
    REGISTERED -->|Yes| RETURN
```

**Implementation Details:**
- **do_import**: Initializes the module component type. It is added with `flecs::Sparse` so it never moves in memory, ensuring the module destructor can safely clean up resources.
- **Singleton**: Modules are added with `flecs::Singleton` if `FLECS_CONSTRAINT_TRAITS` is defined.
- **EcsModule**: The entity is tagged with `EcsModule` via `ecs_add_id`.

Sources: [include/flecs/addons/cpp/mixins/module/impl.hpp:12-72]()

### Module Registration Method

The `world.module<T>()` method registers a module and optionally sets a custom path.

```cpp
template <typename Module>
inline flecs::entity world::module(const char *name) const {
    flecs::entity result = this->entity(
        _::type<Module>::register_id(world_, nullptr, false));

    if (name) {
        flecs::entity prev_parent = result.parent();
        ecs_add_path_w_sep(world_, result, 0, name, "::", "::");
        // ... reparenting cleanup ...
    }
    return result;
}
```

If the module is reparented via a custom name, the code iteratively cleans up the old parent hierarchy by calling `destruct()` on empty parent namespaces.

Sources: [include/flecs/addons/cpp/mixins/module/impl.hpp:84-106]()

### Module Lifecycle and Destructors

Modules are constructed in-place using `world.emplace<T>(world)`. Because they are registered with `flecs::Sparse`, their memory address remains stable. This allows C++ module destructors to be reliably invoked when the world is destroyed.

Sources: [include/flecs/addons/cpp/mixins/module/impl.hpp:23-33](), [test/cpp/src/Module.cpp:237-265]()

### Cross-World Behavior

The module system handles multi-world scenarios by checking if a module type has already been registered with the world's symbol table. If the module has been registered in one world but not the current one, `_::import` will perform the `do_import` logic for the new world.

Sources: [include/flecs/addons/cpp/mixins/module/impl.hpp:48-72](), [test/cpp/src/World.cpp:199-214]()

---

# Page: Flecs Script

# Flecs Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FlecsScript.md
- docs/FlecsScriptTutorial.md
- examples/script/expressions.flecs
- src/addons/script/expr/visit.h
- src/addons/script/expr/visit_refs.c
- src/addons/script/parser.c
- src/addons/script/script.c
- src/addons/script/script.h
- src/addons/script/template.c
- src/addons/script/visit_check.c
- src/addons/script/visit_eval.c
- src/addons/script/visit_eval.h
- test/script/project.json
- test/script/src/Error.c
- test/script/src/Eval.c
- test/script/src/Refs.c
- test/script/src/Template.c
- test/script/src/main.c

</details>



Flecs Script is a declarative domain-specific language (DSL) for defining entities, components, hierarchies, and scenes in Flecs. It provides a text-based format for creating ECS data structures without writing C/C++ code, enabling rapid prototyping, data-driven design, and runtime entity creation. The script system includes an expression language for computed values, templates for parameterized entity blueprints, and a visitor-based execution model.

**Scope:** This page provides a high-level overview of the script language, templates, expressions, and the internal parser/evaluator. For detailed technical specifications, refer to the child pages linked in each section.

## Script Execution Pipeline

Flecs Script follows a multi-stage pipeline from text to ECS entities. The main entry point `ecs_script_run` [src/addons/script/script.c:316-335]() orchestrates this flow:

```mermaid
graph LR
    ScriptText["Script Text<br/>(const char*)"]
    Tokenizer["flecs_token()<br/>src/addons/parser/tokenizer.c"]
    Parser["flecs_script_stmt()<br/>src/addons/script/parser.c"]
    AST["ecs_script_impl_t<br/>AST Representation"]
    Validator["flecs_script_check_scope()<br/>src/addons/script/visit_check.c"]
    Evaluator["flecs_script_eval_scope()<br/>src/addons/script/visit_eval.c"]
    Entities["ecs_entity_t[]<br/>Created Entities"]
    
    ScriptText --> Tokenizer
    Tokenizer --> Parser
    Parser --> AST
    AST --> Validator
    Validator --> Evaluator
    Evaluator --> Entities
```

**Pipeline Stages:**
1.  **Tokenization**: `flecs_token` scans text into tokens like `EcsTokIdentifier` or `EcsTokScopeOpen`.
2.  **Parsing**: `flecs_script_stmt` [src/addons/script/parser.c:159-161]() builds AST nodes from tokens, such as `ecs_script_entity_t` [src/addons/script/ast.h:46-56]().
3.  **Validation**: `flecs_script_check_scope` [src/addons/script/visit_check.c:97-128]() validates references and type compatibility before execution.
4.  **Evaluation**: `flecs_script_eval_scope` [src/addons/script/visit_eval.c:567-607]() executes the AST, calling world operations like `ecs_new` and `ecs_set_id`.

Sources: [src/addons/script/script.c:316-335](), [src/addons/script/visit_eval.c:1-100](), [src/addons/script/parser.c:52-102]()

## Script Language
The Flecs Script language provides a concise syntax for describing ECS data. It supports named and anonymous entities, nested hierarchies using `{}` scopes, and component assignments using the `Identifier: {value}` syntax. It also includes control flow constructs like `if` and `for` to enable procedural generation of scenes.

For details on syntax, entity declarations, and control flow, see [Script Language](#8.1).

Sources: [docs/FlecsScript.md:37-170](), [src/addons/script/parser.c:313-431]()

## Templates
Templates are parameterized entity blueprints that can be instantiated with different property values. They allow for the definition of complex entity structures that react to changes in their input properties. When a template property is updated, Flecs Script can re-evaluate the template body to update the resulting entity hierarchy.

For details on `prop`/`mut` variables and instantiation, see [Templates](#8.2).

Sources: [src/addons/script/template.c:79-156](), [test/script/src/Template.c:65-95]()

## Expression System
The expression system allows scripts to compute values dynamically. It supports standard arithmetic, logical, and bitwise operators, as well as member access and array indexing. The system includes a type inference engine and a constant folder to optimize expressions at parse time.

For details on operators, type inference, and swizzling, see [Expression System](#8.3).

Sources: [src/addons/script/expr/ast.h:11-122](), [docs/FlecsScript.md:296-310]()

## Parser and Evaluator
The parser converts script text into an Abstract Syntax Tree (AST) using a recursive descent approach. The evaluator then traverses this AST using a visitor pattern. The system separates the "check" phase (validation) from the "eval" phase (execution) to ensure scripts are safe to run against the world.

For details on tokenization, AST generation, and the visitor implementation, see [Parser and Evaluator](#8.4).

Sources: [src/addons/script/visit_eval.c:1579-1727](), [src/addons/script/visit_check.c:1-174]()

## Internal Data Structures

The `ecs_script_impl_t` [src/addons/script/script.h:64-76]() represents the internal state of a parsed script, containing the root scope and an allocator for AST nodes.

| Struct | Purpose |
| :--- | :--- |
| `ecs_script_node_t` | Base structure for all AST nodes [src/addons/script/ast.h:20-23](). |
| `ecs_script_scope_t` | Represents a block of statements within `{}` [src/addons/script/ast.h:37-44](). |
| `ecs_script_eval_visitor_t` | The runtime context used during script evaluation [src/addons/script/visit_eval.h:12-25](). |
| `ecs_script_runtime_t` | Holds evaluation state like the `with` and `using` stacks [src/addons/script/script.h:94-111](). |

```mermaid
graph TB
    subgraph "AST Node Hierarchy"
        Base["ecs_script_node_t"]
        Entity["ecs_script_entity_t"]
        Comp["ecs_script_component_t"]
        Template["ecs_script_template_node_t"]
        
        Base --> Entity
        Base --> Comp
        Base --> Template
    end

    subgraph "Evaluation Context"
        Visitor["ecs_script_eval_visitor_t"]
        Runtime["ecs_script_runtime_t"]
        Vars["ecs_script_vars_t"]
        
        Visitor --> Runtime
        Visitor --> Vars
    end
```

Sources: [src/addons/script/ast.h:1-140](), [src/addons/script/script.h:1-219]()

---

# Page: Script Language

# Script Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FlecsScript.md
- docs/FlecsScriptTutorial.md
- examples/script/expressions.flecs
- src/addons/script/ast.c
- src/addons/script/ast.h
- src/addons/script/expr/visit.h
- src/addons/script/expr/visit_refs.c
- src/addons/script/parser.c
- src/addons/script/script.c
- src/addons/script/script.h
- src/addons/script/template.c
- src/addons/script/visit_check.c
- src/addons/script/visit_eval.c
- src/addons/script/visit_eval.h
- src/addons/script/visit_free.c
- src/addons/script/visit_to_str.c
- test/script/project.json
- test/script/src/Error.c
- test/script/src/Eval.c
- test/script/src/Refs.c
- test/script/src/Template.c
- test/script/src/main.c

</details>



Flecs Script is a declarative DSL for defining entities, components, tags, and relationships at runtime. It is optimized for defining scenes, assets, and configuration without requiring code compilation.

## Purpose and Scope

Flecs Script provides a runtime-interpreted language that bridges the gap between static data and the Flecs ECS engine. It supports named entities, hierarchies, inheritance, variables, and control flow. This page covers the core syntax, entity declarations, component assignments, and the underlying evaluation mechanisms.

## Language Overview

The language is statement-based, where each statement declares or modifies entities. The script is processed into an Abstract Syntax Tree (AST) by the parser and then evaluated by a visitor that performs world operations.

```mermaid
graph TD
    Input["Script Source Text"]
    Tokenizer["flecs_token<br/>src/addons/script/parser.c"]
    Parser["flecs_script_parse<br/>src/addons/script/parser.c"]
    AST["ecs_script_t<br/>src/addons/script/ast.h"]
    Check["flecs_script_check_scope<br/>src/addons/script/visit_check.c"]
    Evaluator["flecs_script_eval_scope<br/>src/addons/script/visit_eval.c"]
    World["ecs_world_t<br/>Entities Created"]
    
    Input --> Tokenizer
    Tokenizer --> Parser
    Parser --> AST
    AST --> Check
    Check --> Evaluator
    Evaluator --> World
```

**Script Processing Pipeline**

Sources: [src/addons/script/parser.c:1-50](), [src/addons/script/visit_eval.c:1-50](), [src/addons/script/visit_check.c:97-128]()

## Entity Declarations

Entities are declared using an identifier followed by a scope `{}`.

### Basic Entity Syntax

```cpp
// Named entity
Player {}

// Anonymous entity
_ {}

// Entity with string name (allows spaces)
"Space Station" {}
```

Sources: [docs/FlecsScript.md:37-90](), [src/addons/script/visit_eval.c:661-750](), [test/script/src/Eval.c:133-184]()

### Entity Kinds

Entities can be declared with a "kind" prefix, which is a component or tag added to the entity immediately upon creation.

```cpp
// Adds SpaceShip tag to 'my_ship'
SpaceShip my_ship {}

// Prefab is a builtin kind
prefab AlienShip {} 
```

Sources: [docs/FlecsScript.md:201-260](), [src/addons/script/parser.c:163-180]()

## Tags and Components

### Tags and Pairs
Tags and pairs are added by specifying their identifier or pair tuple within a scope.

```cpp
my_entity {
    Active          // Tag
    (Likes, Pizza)  // Pair
}
```

### Component Assignments
Components are assigned values using a colon. The values are parsed as expressions and mapped to component members via the Flecs Meta system.

```cpp
my_entity {
    Position: {x: 10, y: 20}
    Mass: 100
}
```

```mermaid
graph TD
    Node["ecs_script_component_t"]
    ID["flecs_script_eval_id"]
    TypeInfo["flecs_script_get_type_info"]
    Expr["flecs_expr_visit_eval"]
    Set["ecs_set_id"]
    
    Node --> ID
    ID --> TypeInfo
    TypeInfo --> Set
    Node --> Expr
    Expr --> Set
```

**Component Assignment Data Flow**

Sources: [src/addons/script/visit_eval.c:751-880](), [src/addons/script/visit_eval.c:121-144](), [docs/FlecsScript.md:123-170]()

## Hierarchies and Scopes

By default, nested scopes create a `ChildOf` relationship between the outer and inner entities.

```cpp
Sun {
    Earth {
        Moon {}
    }
}
```

### Managed vs Unmanaged Scripts
*   **Managed Scripts**: Entities created by a script are tracked. If the script is updated or deleted, Flecs can automatically clean up or update the entities it owns. This is facilitated by `EcsScriptUpdateEvent` and reference tracking.
*   **Unmanaged Scripts**: One-off execution using `ecs_script_run` where the script does not persist in the world.

Sources: [src/addons/script/script.c:84-126](), [src/addons/script/script.h:30-33](), [src/addons/script/visit_eval.c:1680-1720]()

## Using and With Statements

### Using
The `using` statement imports a namespace for identifier resolution.

```cpp
using flecs.meta
struct MyType { ... } // Resolves to flecs.meta.struct
```

### With
The `with` statement applies a set of tags or components to all entities defined within its scope. It uses a stack-based approach during evaluation.

```cpp
with (IsA, Prefab) {
    Ship1 {}
    Ship2 {}
}
```

Sources: [src/addons/script/visit_eval.c:58-106](), [src/addons/script/visit_eval.c:1329-1395](), [docs/FlecsScript.md:171-180]()

## Variables and Control Flow

### Const and Variables
Scripts support constants and variables that can be used in expressions via the `$` prefix.

```cpp
const PI = 3.14
const Radius = 10

Circle {
    Stats: { area: $PI * $Radius * $Radius }
}
```

### Control Flow
Scripts support `if` and `for` statements, evaluated during the script's execution phase.

```cpp
for i in 0..3 {
    "Entity_$i" {}
}

if $debug_mode {
    DebugMarker {}
}
```

Sources: [src/addons/script/visit_eval.c:1397-1500](), [docs/FlecsScript.md:314-323](), [test/script/src/Eval.c:6287-6360]()

## Reference Tracking

Flecs Script tracks references to entities and components to support reactive updates. If a script depends on an entity's component value (e.g., in a template), Flecs creates observers to trigger re-evaluation when that value changes.

*   `ecs_script_ref_t`: Stores entity/component references used by the script.
*   `flecs_script_create_ref_observer`: Internal function that creates `OnSet` observers for script dependencies.

Sources: [src/addons/script/script.h:18-23](), [src/addons/script/script.c:196-223](), [src/addons/script/script.c:225-260]()

## Annotations

Annotations provide metadata to entities, often used for documentation or editor integration.

```cpp
@brief "A simple player"
@color "#ff0000"
Player {}
```

Sources: [docs/FlecsScript.md:476-531](), [src/addons/script/visit_eval.c:174-176](), [test/script/src/Eval.c:3214-3275]()

## Syntax Summary

| Feature | Syntax | Description |
| :--- | :--- | :--- |
| **Entity** | `Name {}` | Declares a named entity. |
| **Anonymous** | `_ {}` | Declares an entity without a name. |
| **Component** | `Name: value` | Assigns a component value. |
| **Pair** | `(Rel, Obj)` | Adds a relationship pair. |
| **Hierarchy** | `P { C {} }` | `C` is a child of `P`. |
| **Variable** | `const x = 1` | Defines a constant. |
| **Reference** | `$x` | Accesses a variable or constant. |
| **Loop** | `for i in 0..N` | Repeats a block N times. |
| **Conditional** | `if expr {}` | Conditional block execution. |

Sources: [docs/FlecsScript.md:1-600](), [src/addons/script/parser.c:1-200]()

---

# Page: Templates

# Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FlecsScript.md
- include/flecs/addons/cpp/mixins/script/decl.hpp
- include/flecs/addons/cpp/mixins/script/impl.hpp
- src/addons/script/expr/visit.h
- src/addons/script/expr/visit_refs.c
- src/addons/script/parser.c
- src/addons/script/script.c
- src/addons/script/script.h
- src/addons/script/template.c
- src/addons/script/visit_check.c
- src/addons/script/visit_eval.c
- src/addons/script/visit_eval.h
- test/cpp_addons/project.json
- test/cpp_addons/src/Misc.cpp
- test/cpp_addons/src/main.cpp
- test/custom_builds/cpp/no_auto_registration/src/main.cpp
- test/script/project.json
- test/script/src/Error.c
- test/script/src/Eval.c
- test/script/src/Refs.c
- test/script/src/Template.c
- test/script/src/main.c

</details>



Templates in Flecs Script provide a mechanism for creating parameterized entity blueprints. They enable the definition of reusable entity structures with configurable properties that can be instantiated multiple times with different values. Templates are compile-time constructs that are evaluated during script execution to generate entities.

For information about prefabs and entity inheritance, see [Prefabs and Instantiation](#4.3). For details on script language syntax, see [Script Language](#8.1).

## Overview

Templates are declared using the `template` keyword and can define typed properties using the `prop` keyword. When a template is instantiated, property values are bound to the instance, and the template body is evaluated with those values. The template system integrates with Flecs' component system to create type-safe, parameterized entity definitions.

**Key Characteristics:**
- Templates are entities with the `EcsScriptTemplate` tag [src/addons/script/template.c:13]().
- Properties are defined via the `prop` keyword and stored as component members on the template entity [src/addons/script/template.c:128-156]().
- Template instantiation creates a component on the target entity containing the property values [src/addons/script/template.c:158-174]().
- Template bodies are evaluated with property values substituted at runtime via the expression system [src/addons/script/visit_eval.c:708-850]().
- Templates support default property values initialized via specialized constructors [src/addons/script/template.c:98-156]().

Sources: [src/addons/script/template.c:1-291](), [src/addons/script/script.h:1-219]()

## Template Definition

### Basic Template Structure

Templates are defined with the `template` keyword followed by a name and optional scope containing the template body:

```flecs
template TreeNode {
    prop height: flecs.meta.f32 = 10.0
    
    Child {
        Height: {$height}
    }
}
```

The template definition creates an entity with:
- `EcsScriptTemplate` tag identifying it as a template [src/addons/script/template.c:13]().
- `EcsScript` component containing the parsed script and `ecs_script_template_t` metadata [src/addons/script/script.c:19-58]().
- `EcsStruct` component defining property types as struct members [src/addons/script/template.c:128-142]().
- Component hooks (`ctor`) for construction with default values [src/addons/script/template.c:98-156]().

Sources: [src/addons/script/template.c:48-95](), [test/script/src/Template.c:78-95]()

### Property Declaration

Properties are declared using the `prop` keyword with type and optional default value:

```
prop <name>: <type> = <default_value>
```

Properties become:
- Struct members on the template entity (via `EcsStruct`) [src/addons/script/template.c:142-156]().
- Variables accessible within the template scope using `$<name>` syntax [src/addons/script/visit_eval.c:146-160]().
- Constructor parameters when instantiating the template [src/addons/script/template.c:191-210]().

The property defaults are stored in `ecs_script_template_vars_t::defaults` within the template implementation [src/addons/script/template.c:134-143]().

Sources: [src/addons/script/template.c:71-94](), [test/script/src/Template.c:142-162]()

## Template Instantiation

### Instantiation Syntax

Templates are instantiated by referencing the template entity as a component:

```flecs
// With default values
TreeNode instance_1()

// With custom property values  
TreeNode instance_2 {
    height: 25.0
}
```

The instantiation process:
1. Creates a component of the template type on the target entity [src/addons/script/template.c:158-174]().
2. Initializes component with property values (defaults or specified) via `flecs_script_template_ctor` [src/addons/script/template.c:98-156]().
3. If in deferred mode, queues instantiation via `EcsScriptTemplateSetEvent` [src/addons/script/template.c:177-206]().
4. Evaluates template body with property values bound using `flecs_script_template_instantiate` [src/addons/script/template.c:239-283]().

Sources: [src/addons/script/template.c:99-126](), [src/addons/script/template.c:128-237]()

### Instantiation Flow

```mermaid
graph TD
    Instantiate["Template Instance Created<br/>TreeNode instance()"]
    SetHook["OnSet Hook Triggered<br/>flecs_script_template_ref_on_set"]
    CheckDeferred{"Deferred Mode?"}
    QueueEvent["Queue EcsScriptTemplateSetEvent<br/>flecs_script_template_defer_on_set"]
    DirectEval["Direct Instantiation<br/>flecs_script_template_instantiate"]
    
    EventFlush["Event Flush<br/>flecs_script_template_on_set_event"]
    EvalVisitor["Create eval_visitor<br/>flecs_script_eval_visit_init"]
    BindProps["Bind Property Values<br/>to template variables"]
    EvalBody["Evaluate Template Scope<br/>flecs_script_eval_scope"]
    CreateEntities["Create Child Entities<br/>flecs_script_create_entity"]
    
    Instantiate --> SetHook
    SetHook --> CheckDeferred
    CheckDeferred -->|Yes| QueueEvent
    CheckDeferred -->|No| DirectEval
    QueueEvent --> EventFlush
    EventFlush --> DirectEval
    DirectEval --> EvalVisitor
    EvalVisitor --> BindProps
    BindProps --> EvalBody
    EvalBody --> CreateEntities
```

Sources: [src/addons/script/template.c:128-237](), [src/addons/script/template.c:239-283](), [src/addons/script/visit_eval.c:162-216]()

## Property System

### Property Storage and Access

```mermaid
graph LR
    TemplateEntity["Template Entity<br/>(e.g., TreeNode)"]
    EcsStruct["EcsStruct Component<br/>members: height, width"]
    EcsScript["EcsScript Component<br/>script, template_"]
    TemplateStruct["ecs_script_template_t"]
    PropDefaults["defaults: vec&lt;ecs_script_var_t&gt;<br/>default values"]
    TypeInfo["type_info<br/>component type info"]
    
    Instance["Instance Entity"]
    InstanceComponent["TreeNode Component<br/>{height: 25.0, width: 10.0}"]
    
    TemplateEntity --> EcsStruct
    TemplateEntity --> EcsScript
    EcsScript --> TemplateStruct
    TemplateStruct --> PropDefaults
    TemplateStruct --> TypeInfo
    
    Instance --> InstanceComponent
    InstanceComponent -.->|"type from"| EcsStruct
```

**Property Data Structures:**

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `EcsStruct` | Defines property types as struct members | `members: ecs_vec_t` [src/addons/script/template.c:128-142]() |
| `EcsScript::template_` | Points to template metadata | `ecs_script_template_t*` [src/addons/script/script.c:19-41]() |
| `ecs_script_template_vars_t::defaults` | Stores default values | `ecs_vec_t<ecs_script_var_t>` [src/addons/script/template.c:134-143]() |
| `ecs_type_info_t` | Component lifecycle hooks | `hooks: ecs_type_hooks_t` [src/addons/script/template.c:98-126]() |

Sources: [src/addons/script/template.c:48-95](), [src/addons/script/script.h:94-111]()

### Default Value Initialization

The template constructor `flecs_script_template_ctor` initializes instances with default property values:

1. Retrieves `EcsStruct` and `EcsScript` from template entity [src/addons/script/template.c:113-128]().
2. Validates member count matches property count [src/addons/script/template.c:134-140]().
3. For each instance being constructed:
   - Iterates through struct members [src/addons/script/template.c:142-155]().
   - Copies default value from `defaults` to member offset [src/addons/script/template.c:152-154]().
   - Uses `ecs_ptr_copy_w_type_info` for proper copy semantics [src/addons/script/template.c:152-154]().

Sources: [src/addons/script/template.c:98-156]()

### Property Variable Binding

During template evaluation, properties become script variables:

```c
// In flecs_script_template_instantiate
for (m = 0; m < member_count; m ++) {
    const ecs_member_t *member = &members[m];
    ecs_script_var_t *var = flecs_script_vars_declare(v.vars, member->name);
    var->value.type = member->type;
    var->value.ptr = ECS_OFFSET(data, member->offset);
}
```

Properties are accessed in template bodies using `$<name>` syntax, which resolves to the bound variable value via `flecs_script_find_var` [src/addons/script/visit_eval.c:146-160]().

Sources: [src/addons/script/template.c:239-283]()

## Template Scope

### Allowed Constructs

Template scopes can contain most script statements:

- **Entity declarations**: Named or anonymous entities [src/addons/script/visit_eval.c:162-216]().
- **Component assignments**: Tags and component values [src/addons/script/visit_eval.c:121-144]().
- **Nested scopes**: Child entities using hierarchy [src/addons/script/parser.c:52-102]().
- **With blocks**: Applying components to multiple entities [src/addons/script/visit_eval.c:58-120]().
- **Variable references**: Using property values via `$<name>` [src/addons/script/visit_eval.c:146-160]().

Example showing multiple constructs:

```flecs
template Vehicle {
    prop speed: flecs.meta.f32 = 100.0
    prop wheels: flecs.meta.i32 = 4
    
    Engine {
        MaxSpeed: {$speed}
    }
}
```

Sources: [test/script/src/Template.c:219-240](), [src/addons/script/visit_eval.c:708-850]()

## Implementation Architecture

### Core Data Structures

```mermaid
graph TB
    subgraph "Template Entity"
        TemplateId["Entity ID<br/>(e.g., TreeNode)"]
        TagTemplate["Tag: EcsScriptTemplate"]
        CompScript["EcsScript Component"]
        CompStruct["EcsStruct Component"]
    end
    
    subgraph "EcsScript Component"
        ScriptPtr["script: ecs_script_t*"]
        TemplatePtr["template_: ecs_script_template_t*"]
    end
    
    subgraph "ecs_script_template_t"
        NodeRef["node: ecs_script_template_node_t*"]
        PropDefs["props.defaults: ecs_vec_t"]
        MutDefs["muts.defaults: ecs_vec_t"]
    end
    
    TemplateId --> TagTemplate
    TemplateId --> CompScript
    TemplateId --> CompStruct
    
    CompScript --> ScriptPtr
    CompScript --> TemplatePtr
    TemplatePtr --> NodeRef
    TemplatePtr --> PropDefs
    TemplatePtr --> MutDefs
```

Sources: [src/addons/script/script.h:94-111](), [src/addons/script/template.c:11-28]()

### Reactive Re-instantiation

Templates support reactive re-instantiation when dependencies change. The system tracks dynamic references and uses observers to trigger updates:

1. **Reference Tracking**: During script checking, `flecs_expr_visit_refs` collects component references [src/addons/script/visit_check.c:80-86]().
2. **Observer Creation**: `flecs_script_template_update_instance_observers` creates observers for dynamic properties [src/addons/script/template.c:214-237]().
3. **Trigger**: When a referenced component changes, the observer calls `flecs_script_template_instance_ref_on_set`, triggering re-evaluation of the template instance [src/addons/script/template.c:211-212]().

Sources: [src/addons/script/template.c:214-237](), [src/addons/script/visit_check.c:80-86](), [src/addons/script/script.c:128-161]()

### Deferred Template Evaluation

To maintain consistency during world iteration, template instantiation is deferred if the world is in a deferred state:

- `flecs_script_template_defer_on_set` enqueues an `EcsScriptTemplateSetEvent` [src/addons/script/template.c:177-206]().
- The event stores a copy of the component data and target entities [src/addons/script/template.c:184-196]().
- When the event is processed, `flecs_script_template_on_set_event` calls the actual instantiation logic [src/addons/script/template.c:239-283]().

Sources: [src/addons/script/template.c:177-206](), [src/addons/script/template.c:239-283]()

---

# Page: Expression System

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/script.h
- src/addons/script/expr/ast.c
- src/addons/script/expr/ast.h
- src/addons/script/expr/expr.h
- src/addons/script/expr/parser.c
- src/addons/script/expr/util.c
- src/addons/script/expr/visit_eval.c
- src/addons/script/expr/visit_fold.c
- src/addons/script/expr/visit_free.c
- src/addons/script/expr/visit_type.c
- src/addons/script/function.c
- src/addons/script/functions_math.c
- src/addons/script/functions_math_perlin.c
- test/script/src/Expr.c
- test/script/src/Function.c

</details>



## Purpose and Scope

The Expression System provides runtime evaluation of mathematical, logical, and construction expressions within Flecs Script. It handles type inference, implicit type casting, operator precedence, function calls, initializer syntax, and variable references. Expressions can compute values from literals, variables, component data, and function calls.

Related pages:
- For Flecs Script entity and component syntax, see [Script Language](#8.1)
- For template property expressions and hoisting, see [Templates](#8.2)
- For the meta reflection system that enables type operations, see [Meta Reflection](#9.1)

## Expression AST

The expression system uses an Abstract Syntax Tree (AST) to represent parsed expressions. Each node type in the AST corresponds to a specific expression construct and implements a common interface for type checking, constant folding, and evaluation.

### AST Node Types

```mermaid
graph TB
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprValue (Literal Value)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprInterpolatedString (String with Variables)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprInitializer (Composite/Collection Init)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprUnary (Unary Operator)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprBinary (Binary Operator)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprIdentifier (Entity Reference)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprVariable (Variable Reference)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprFunction (Function Call)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprMethod (Method Call)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprMember (Member Access)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprElement (Array Element)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprComponent (Component Value)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprCast (Type Cast)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprMatch (Match Expression)"]
    ["ecs_expr_node_t (Base Node)"] --> ["EcsExprNew (Entity Creation)"]
```

**Sources:** [src/addons/script/expr/ast.h:11-30]()

### Base Node Structure

All expression nodes inherit from `ecs_expr_node_t`, which contains the common metadata required for type resolution and source tracking.

| Field | Type | Description |
|-------|------|-------------|
| `kind` | `ecs_expr_node_kind_t` | Discriminator for node type |
| `type` | `ecs_entity_t` | Resulting type after evaluation |
| `type_info` | `const ecs_type_info_t*` | Type metadata for operations |
| `pos` | `const char*` | Source position for error reporting |

**Sources:** [src/addons/script/expr/ast.h:32-37]()

### Value Nodes

Value nodes represent literal constants parsed from the script source:

- **`EcsExprValue`**: Stores a typed literal value. It uses an internal `ecs_expr_small_value_t` for inline storage of primitive types. [src/addons/script/expr/ast.h:39-43]()
- **`EcsExprInterpolatedString`**: String with embedded variable expressions (e.g., `"value: $x"`). It stores fragments and expressions separately for runtime formatting. [src/addons/script/expr/ast.h:57-65]()
- **`EcsExprInitializer`**: Composite or collection initialization (e.g., `{x: 10, y: 20}` or `[1, 2, 3]`). [src/addons/script/expr/ast.h:75-82]()

### Operator Nodes

- **`EcsExprUnary`**: Unary operators like `-` (negation) and `!` (logical NOT). [src/addons/script/expr/ast.h:99-103]()
- **`EcsExprBinary`**: Binary operators like `+`, `-`, `*`, `/`. Includes support for vector operations if `vector_type` is set. [src/addons/script/expr/ast.h:105-114]()

### Reference Nodes

- **`EcsExprIdentifier`**: Reference to an entity by name. [src/addons/script/expr/ast.h:92-97]()
- **`EcsExprVariable`**: Reference to a script variable. It caches a stack pointer (`sp`) for fast lookups. [src/addons/script/expr/ast.h:84-90]()
- **`EcsExprMember`**: Member access on a composite value (e.g., `position.x`). Supports **swizzle** operations for vector types. [src/addons/script/expr/ast.h:116-128]()
- **`EcsExprElement`**: Array element access (e.g., `array[0]`). [src/addons/script/expr/ast.h:138-144]()
- **`EcsExprComponent`**: Component value access on an entity. [src/addons/script/expr/ast.h:146-150]()

## Type System

The expression type system performs type inference and validates implicit type conversions. It ensures type safety while allowing automatic casting between compatible types.

### Type Inference Flow

```mermaid
graph TB
    ["Expression Parser<br/>flecs_script_parse_expr"] --> ["Type Visitor<br/>flecs_expr_visit_type_priv"]
    ["Type Visitor<br/>flecs_expr_visit_type_priv"] --> ["Type Checking<br/>flecs_expr_type_for_operator"]
    ["Type Checking<br/>flecs_expr_type_for_operator"] --> ["Implicit Cast Check<br/>flecs_expr_implicit_cast_allowed"]
    ["Implicit Cast Check<br/>flecs_expr_implicit_cast_allowed"] --> ["Cast Insertion<br/>flecs_expr_cast"]
    ["Cast Insertion<br/>flecs_expr_cast"] --> ["Constant Folding<br/>flecs_expr_visit_fold"]
```

**Sources:** [src/addons/script/expr/visit_type.c:12-16](), [src/addons/script/expr/visit_fold.c:11-20]()

### Expressiveness Scoring

The type system assigns an "expressiveness score" to primitive types. Implicit casts are only allowed to types with equal or greater expressiveness.

| Type | Expressiveness Score | Notes |
|------|---------------------|-------|
| `bool` | 1 | Least expressive |
| `char` | 2 | Single byte character |
| `u8` | 2 | 8-bit unsigned |
| `u64` | 6 | 64-bit unsigned |
| `i64` | 11 | 64-bit signed |
| `f64` | 13 | 64-bit float (most expressive) |

**Sources:** [src/addons/script/expr/visit_type.c:46-70]()

### Storage Scoring

In addition to expressiveness, "storage scoring" ensures values fit in the target type's range. For example, `u8` (score 2) has a larger positive range than `i8` (score 1). [src/addons/script/expr/visit_type.c:76-105]()

### Implicit Cast Rules

An implicit cast from type A to type B is allowed if:
1. **Type B has greater or equal expressiveness** than type A.
2. **Type B has greater or equal storage score** than type A.

**Sources:** [src/addons/script/expr/visit_type.c:137-152]()

## Constant Folding

The constant folding pass (`flecs_expr_visit_fold`) evaluates sub-trees that consist entirely of literal values at parse-time.

- **Unary/Binary Folding**: `10 + 20` is replaced by a single `EcsExprValue` node containing `30`. [src/addons/script/expr/visit_fold.c:70-120]()
- **String Interpolation**: If all expressions in an interpolated string are literals, the entire string is folded. [src/addons/script/expr/visit_fold.c:179-232]()
- **Casting**: Literal values are cast to their final required type during folding. [src/addons/script/expr/visit_fold.c:122-177]()

## Swizzle Operations

The expression system supports **swizzle** operations for vector-like types. This allows accessing and reordering components of a struct using a shorthand syntax.

- Swizzles are handled in `EcsExprMember` nodes. [src/addons/script/expr/ast.h:123-125]()
- The parser identifies swizzle patterns (e.g., `.xyz`, `.rbga`) and calculates the necessary byte offsets. [src/addons/script/expr/visit_type.c:726-888]()
- **Expansion**: Swizzles can be expanded to multiple assignments in initializers. [src/addons/script/expr/visit_eval.c:181-206]()

## Expression Parsing

The parser (`flecs_script_parse_expr`) uses a precedence climbing algorithm.

### Operator Precedence Table

| Precedence | Operators |
|-----------|-----------|
| 1 | `()`, `.`, `[]` |
| 2 | `!` |
| 3 | `*`, `/`, `%` |
| 4 | `+`, `-` |
| 6 | `<`, `<=`, `>`, `>=` |
| 7 | `==`, `!=` |
| 11 | `&&` |
| 12 | `\|\|` |

**Sources:** [src/addons/script/expr/parser.c:15-37]()

## Evaluation Engine

The evaluation engine (`flecs_expr_visit_eval_priv`) uses a visitor pattern and a stack allocator for intermediate results.

### Evaluation Architecture

```mermaid
graph TB
    ["ecs_script_eval_ctx_t (Context)"] --> ["flecs_expr_visit_eval_priv (Dispatcher)"]
    ["flecs_expr_visit_eval_priv (Dispatcher)"] --> ["Binary Evaluation<br/>flecs_value_binary"]
    ["flecs_expr_visit_eval_priv (Dispatcher)"] --> ["Initializer Evaluation<br/>flecs_expr_initializer_eval"]
    ["flecs_expr_visit_eval_priv (Dispatcher)"] --> ["String Interpolation<br/>flecs_expr_interpolated_string_visit_eval"]
    
    ["Binary Evaluation<br/>flecs_value_binary"] --> ["ecs_expr_stack_t (Stack Allocator)"]
    ["Initializer Evaluation<br/>flecs_expr_initializer_eval"] --> ["ecs_meta_cursor_t (Meta Access)"]
```

**Sources:** [src/addons/script/expr/visit_eval.c:13-23](), [src/addons/script/expr/util.c:93-110]()

### Interpolated Strings

Interpolated strings (e.g., `"Hello ${$name}"`) are evaluated by:
1. Iterating through fragments (static text) and expressions.
2. Evaluating each expression into the stack.
3. Formatting the result using `flecs_expr_format_value`.
4. Appending all parts to an `ecs_strbuf_t`.

**Sources:** [src/addons/script/expr/visit_eval.c:37-115]()

### Match Expressions

Match expressions provide a way to select a value based on a condition:
```
match $x {
    1: "one",
    2: "two",
    _: "unknown"
}
```
The evaluator iterates through the `elements` vector, compares the input `expr` with each `compare` node, and returns the corresponding `expr` result upon the first match. [src/addons/script/expr/visit_eval.c:704-747]()

### Function and Method Calls

Functions (`EcsScriptFunction`) and Methods (`EcsScriptMethod`) are entities with a specific component that defines a C callback.

- **`ecs_function_callback_t`**: The standard callback for script functions. [include/flecs/addons/script.h:116-120]()
- **Vector Callbacks**: Optimized callbacks for handling vector/array operations. [include/flecs/addons/script.h:123-128]()
- **Context**: Callbacks receive an `ecs_function_ctx_t` containing the world and function entity. [include/flecs/addons/script.h:109-113]()

**Sources:** [src/addons/script/function.c:93-157](), [src/addons/script/expr/visit_eval.c:577-666]()

## Global Constants

Global constants are entities with the `EcsScriptConstVar` component. They can be looked up by name and used within expressions as variables.

- **`ecs_const_var_init`**: Creates a constant variable entity. [src/addons/script/function.c:159-199]()
- **`ecs_const_var_get`**: Retrieves the value of a constant variable. [src/addons/script/function.c:201-214]()

**Sources:** [include/flecs/addons/script.h:139-142]()

---

# Page: Parser and Evaluator

# Parser and Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FlecsScript.md
- src/addons/parser/parser.h
- src/addons/parser/tokenizer.c
- src/addons/parser/tokenizer.h
- src/addons/script/expr/visit.h
- src/addons/script/expr/visit_refs.c
- src/addons/script/parser.c
- src/addons/script/script.c
- src/addons/script/script.h
- src/addons/script/template.c
- src/addons/script/visit.c
- src/addons/script/visit.h
- src/addons/script/visit_check.c
- src/addons/script/visit_eval.c
- src/addons/script/visit_eval.h
- test/script/project.json
- test/script/src/Error.c
- test/script/src/Eval.c
- test/script/src/Fuzzing.c
- test/script/src/Refs.c
- test/script/src/Template.c
- test/script/src/main.c

</details>



The **Parser and Evaluator** system transforms Flecs Script text into executable operations that create and modify entities in the ECS world. This system consists of three main phases: tokenization (lexical analysis), parsing (syntax analysis and AST construction), and evaluation (AST execution). The parser handles both the script grammar (entity/component declarations, scopes, control flow) and embedded expressions (arithmetic, logic, member access, function calls).

For information about the script language syntax and features, see [Script Language](). For template-specific parsing and instantiation, see [Templates](). For expression syntax and operators, see [Expression System]().

## Architecture Overview

The parser and evaluator form a multi-stage pipeline that processes script text into ECS operations:

**Flecs Script Processing Pipeline**

```mermaid
graph TB
    ScriptText["Script Text<br/>(const char*)"]
    Tokenizer["flecs_token()<br/>Tokenization"]
    Tokens["Token Stream<br/>(ecs_token_t)"]
    ScriptParser["flecs_script_stmt()<br/>Script Grammar Parser"]
    ExprParser["flecs_script_parse_expr()<br/>Expression Parser"]
    AST["Abstract Syntax Tree<br/>(ecs_script_node_t)"]
    TypeCheck["flecs_expr_visit_type()<br/>Type Checking"]
    ConstFold["flecs_expr_visit_fold()<br/>Constant Folding"]
    Evaluator["flecs_script_eval_node()<br/>AST Evaluator"]
    World["ECS World<br/>(entities created/modified)"]
    
    ScriptText --> Tokenizer
    Tokenizer --> Tokens
    Tokens --> ScriptParser
    Tokens --> ExprParser
    ScriptParser --> AST
    ExprParser --> AST
    AST --> TypeCheck
    TypeCheck --> ConstFold
    ConstFold --> Evaluator
    Evaluator --> World
```

Sources: [src/addons/parser/tokenizer.c:1-50](), [src/addons/script/parser.c:1-12](), [src/addons/script/visit_eval.c:1-10]()

## Tokenization

The tokenizer converts raw script text into a stream of typed tokens, handling comments, whitespace, keywords, identifiers, literals, and operators.

**Tokenizer Components**

```mermaid
graph TB
    Input["Script Text"]
    ScanWS["flecs_scan_whitespace()<br/>Skip whitespace"]
    ScanComment["flecs_scan_line_comment()<br/>flecs_scan_multi_line_comment()<br/>Handle comments"]
    TokenMain["flecs_token()<br/>Main tokenization"]
    KeywordCheck["Keyword matching<br/>(with, using, if, for, etc)"]
    OperatorCheck["Operator matching<br/>(+, -, *, /, ==, etc)"]
    LiteralScan["Literal scanning<br/>(numbers, strings, chars)"]
    IdentScan["flecs_scan_identifier()<br/>Identifier scanning"]
    TokenOut["ecs_token_t<br/>{kind, value, pos}"]
    
    Input --> ScanWS
    ScanWS --> ScanComment
    ScanComment --> TokenMain
    TokenMain --> KeywordCheck
    TokenMain --> OperatorCheck
    TokenMain --> LiteralScan
    TokenMain --> IdentScan
    KeywordCheck --> TokenOut
    OperatorCheck --> TokenOut
    LiteralScan --> TokenOut
    IdentScan --> TokenOut
```

Sources: [src/addons/parser/tokenizer.c:227-580]()

### Token Types

The tokenizer recognizes distinct token kinds defined in the parser:

| Category | Token Kinds | Examples |
|----------|-------------|----------|
| **Delimiters** | `EcsTokScopeOpen`, `EcsTokScopeClose`, `EcsTokParenOpen`, `EcsTokParenClose` | `{`, `}`, `(`, `)` |
| **Keywords** | `EcsTokKeywordWith`, `EcsTokKeywordUsing`, `EcsTokKeywordTemplate`, `EcsTokKeywordConst` | `with`, `using`, `template`, `const` |
| **Literals** | `EcsTokNumber`, `EcsTokString` | `42`, `"text"` |
| **Identifiers** | `EcsTokIdentifier` | `Position`, `foo` |
| **Special** | `EcsTokNewline`, `EcsTokComma`, `EcsTokColon` | `\n`, `,`, `:` |

Sources: [src/addons/parser/tokenizer.c:86-225](), [src/addons/parser/parser.h:18-28]()

## Parsing - Script Grammar

The script grammar parser constructs an Abstract Syntax Tree (AST) representing the structure of entity declarations, component assignments, and scopes.

### Key Parsing Functions

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `flecs_script_stmt()` | Parse top-level statement | Handles `using`, `with`, `template`, `const`, and entity declarations [src/addons/script/parser.c:159-161]() |
| `flecs_script_scope()` | Parse scope block `{ ... }` | Tracks `parser->scope_depth` to prevent recursion overflow [src/addons/script/parser.c:52-69]() |
| `flecs_script_with()` | Parse `with` expressions | Accumulates expressions to apply to the following scope [src/addons/script/parser.c:210-243]() |
| `flecs_script_comma_expr()` | Parse identifier lists | Used for `IsA` inheritance lists [src/addons/script/parser.c:105-139]() |

Sources: [src/addons/script/parser.c:52-243]()

### Custom Visitors for Type Definitions
Flecs Script uses a `EcsScriptVisitor` component to customize how initializers are interpreted. This is used to implement `struct`, `enum`, and `bitmask` definitions in script.

- **Structs**: `flecs_script_struct_visit` [src/addons/script/script.h:180-181]()
- **Enums**: `flecs_script_enum_visit` [src/addons/script/script.h:183-184]()
- **Bitmasks**: `flecs_script_bitmask_visit` [src/addons/script/script.h:186-187]()

## Evaluation - AST Execution

The evaluation phase visits the AST and performs operations on the `ecs_world_t`.

**Evaluation Logic association**

```mermaid
graph LR
    subgraph "Natural Language"
        S1["'with TagA { ... }'"]
        S2["'Foo { Position: {x: 10} }'"]
        S3["'using Namespace'"]
    end

    subgraph "Code Entity Space"
        E1["flecs_script_eval_with()"]
        E2["flecs_script_eval_component()"]
        E3["flecs_script_eval_using()"]
        V1["ecs_script_eval_visitor_t"]
    end

    S1 --> E1
    S2 --> E2
    S3 --> E3
    E1 --> V1
    E2 --> V1
    E3 --> V1
```

Sources: [src/addons/script/visit_eval.c:1-10](), [src/addons/script/script.h:94-111]()

### Variable and Entity Resolution

The evaluator maintains a `ecs_script_runtime_t` which tracks `using` scopes, `with` component stacks, and active variables.

- **Entity Lookup**: `flecs_script_find_entity` handles resolving identifiers by checking variables (`$name`), `using` scopes, and global lookup [src/addons/script/visit_eval.c:218-270]().
- **Variable Lookup**: `flecs_script_find_var` retrieves variables from the stack by name or stack pointer [src/addons/script/visit_eval.c:146-160]().
- **Path Validation**: `flecs_script_valid_lookup_path` ensures template nesting in paths (e.g., `Foo<Bar>`) is balanced [src/addons/script/visit_eval.c:11-28]().

Sources: [src/addons/script/visit_eval.c:11-270](), [src/addons/script/script.h:94-111]()

### Component Evaluation

When a component is assigned a value in a script (e.g., `Position: {x: 10}`), the evaluator:
1. Ensures the ID is a valid component using `flecs_components_ensure` [src/addons/script/visit_eval.c:126-129]().
2. Retrieves the `ecs_type_info_t` via `flecs_script_get_type_info` [src/addons/script/visit_eval.c:121-144]().
3. Evaluates the expression and applies it to the entity.

Sources: [src/addons/script/visit_eval.c:121-144]()

## Template Instantiation

Templates are specialized script fragments that can be instantiated with parameters. The evaluation of templates involves:
- **Property Initialization**: `flecs_script_template_ctor` initializes `prop` or `mut` values using default values defined in the script [src/addons/script/template.c:98-156]().
- **Dynamic Observers**: `flecs_script_template_update_instance_observers` creates observers that react to changes in template variables, allowing reactive re-instantiation [src/addons/script/template.c:214-233]().
- **Deferred Instantiation**: If the world is in a deferred state, `flecs_script_template_defer_on_set` enqueues an `EcsScriptTemplateSetEvent` [src/addons/script/template.c:177-206]().

Sources: [src/addons/script/template.c:98-233]()

## Error Handling

The evaluator tracks errors using `flecs_script_eval_error_`. It associates the error with the source code position stored in the `ecs_script_node_t`.

```c
void flecs_script_eval_error_(
    ecs_script_eval_visitor_t *v,
    ecs_script_node_t *node,
    const char *fmt,
    ...)
{
    // ... captures va_args ...
    const char *code = v->base.script->pub.code;
    const char *pos = node ? node->pos : NULL;

    if (code && pos) {
        ecs_parser_error(name, code, pos - code, "%s", msg);
    }
}
```

Sources: [src/addons/script/visit_eval.c:30-56]()

## Runtime Lifecycle

Scripts can be "managed" entities in the Flecs world. The `EcsScript` component manages the lifecycle of the parsed AST and associated resources.

- **Initialization**: `flecs_script_new` initializes the `ecs_script_impl_t` and the root scope [src/addons/script/script.c:71-82]().
- **Cleanup**: The `ECS_DTOR` for `EcsScript` frees the script implementation, template data, and observers [src/addons/script/script.c:43-58]().
- **Updates**: `flecs_script_ref_on_set` triggers a re-evaluation of a script when its source code or dependencies change [src/addons/script/script.c:128-161]().

Sources: [src/addons/script/script.c:43-161](), [src/addons/script/script.h:64-76]()

---

# Page: Meta and Serialization

# Meta and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/mixins/meta/decl.hpp
- include/flecs/addons/json.h
- include/flecs/addons/meta.h
- src/addons/json/deserialize.c
- src/addons/json/json.c
- src/addons/json/json.h
- src/addons/json/serialize_value.c
- src/addons/meta/cursor.c
- src/addons/meta/meta.c
- test/meta/project.json
- test/meta/src/Cursor.c
- test/meta/src/DeserializeFromJson.c
- test/meta/src/SerializeToJson.c
- test/meta/src/main.c

</details>



The Meta and Serialization system provides runtime type reflection, JSON serialization/deserialization, and HTTP-based remote access to ECS data. This enables data inspection, persistence, network communication, and integration with external tools without requiring compile-time code generation.

**Scope**: This page covers the type reflection system (`EcsType`, `EcsTypeSerializer`), meta cursor API for type-agnostic data manipulation, JSON serialization/deserialization of entities and components, and the REST API for remote access. For entity-related metadata like names and documentation, see [Entities and Components](#2.2). For the declarative Flecs Script DSL, see [Flecs Script](#8).

## Type Reflection System

Flecs uses a reflection system where types are represented as entities with specialized components. When a type is registered, it receives an `EcsType` component that identifies its kind, along with additional components that store structural information.

### Type Component Hierarchy

```mermaid
graph TB
    UserType["User Type (Struct/Enum/etc.)"]
    
    subgraph "Core Components"
        EcsComponent["EcsComponent<br/>size, alignment"]
        EcsType["EcsType<br/>kind, existing, partial"]
    end
    
    subgraph "Type Kind Components"
        EcsPrimitive["EcsPrimitive<br/>primitive_kind"]
        EcsStruct["EcsStruct<br/>members: vec&lt;ecs_member_t&gt;"]
        EcsEnum["EcsEnum<br/>underlying_type"]
        EcsBitmask["EcsBitmask"]
        EcsArray["EcsArray<br/>type, count"]
        EcsVector["EcsVector<br/>type"]
        EcsOpaque["EcsOpaque<br/>as_type, callbacks"]
    end
    
    subgraph "Member/Constant Entities"
        EcsMember["EcsMember<br/>type, count, offset, unit"]
        EcsConstant["EcsConstant<br/>value"]
    end
    
    subgraph "Generated Metadata"
        EcsTypeSerializer["EcsTypeSerializer<br/>ops: vec&lt;ecs_meta_op_t&gt;"]
    end
    
    UserType --> EcsComponent
    UserType --> EcsType
    
    EcsType -.->|kind=PrimitiveType| EcsPrimitive
    EcsType -.->|kind=StructType| EcsStruct
    EcsType -.->|kind=EnumType| EcsEnum
    EcsType -.->|kind=BitmaskType| EcsBitmask
    EcsType -.->|kind=ArrayType| EcsArray
    EcsType -.->|kind=VectorType| EcsVector
    EcsType -.->|kind=OpaqueType| EcsOpaque
    
    EcsStruct -.->|child entities| EcsMember
    EcsEnum -.->|child entities| EcsConstant
    EcsBitmask -.->|child entities| EcsConstant
    
    UserType --> EcsTypeSerializer
```

**Type Registration Flow**: When `ecs_struct_init`, `ecs_enum_init`, or similar functions are called, Flecs creates a type entity with `EcsComponent` (for use as a component) and `EcsType` (metadata). An observer on `EcsType` automatically generates the `EcsTypeSerializer` component containing pre-compiled reflection operations.

Sources: [include/flecs/addons/meta.h:113-125](), [src/addons/meta/meta.c:173-225]()

### Type Kind Categories

| Type Kind | Description | Example |
|-----------|-------------|---------|
| `EcsPrimitiveType` | Built-in scalar types | `ecs_i32_t`, `ecs_f64_t`, `ecs_bool_t`, `ecs_string_t` |
| `EcsStructType` | Composite types with named members | C structs with reflection data |
| `EcsEnumType` | Integer types with named constants | C enums with automatic or manual values |
| `EcsBitmaskType` | Flag types with named bits | Bit flags with combinable constants |
| `EcsArrayType` | Fixed-size inline arrays | `Position[10]` |
| `EcsVectorType` | Dynamic arrays | `ecs_vec_t` wrapper |
| `EcsOpaqueType` | Custom types with user callbacks | Types requiring custom serialization |

Sources: [include/flecs/addons/meta.h:95-110](), [src/addons/meta/meta.c:80-95]()

### Type Serializer Generation

The `EcsTypeSerializer` component stores a sequence of operations (`ecs_meta_op_t`) that describe how to traverse a type's structure. These operations are generated once when the type is registered and cached for efficient repeated use.

```mermaid
graph LR
    subgraph "Type Registration"
        StructInit["ecs_struct_init()"]
        TypeComponent["Add EcsType component"]
    end
    
    subgraph "Observer Triggered"
        OnSetObserver["OnSet(EcsType) observer"]
        OpGen["flecs_meta_type_serializer_init()"]
    end
    
    subgraph "Operation Generation"
        Analyze["Analyze type structure"]
        GenOps["Generate op sequence"]
        PushOp["EcsOpPushStruct"]
        MemberOps["Member ops (Forward/Primitive)"]
        PopOp["EcsOpPop"]
    end
    
    subgraph "Result"
        Serializer["EcsTypeSerializer<br/>cached operations"]
    end
    
    StructInit --> TypeComponent
    TypeComponent --> OnSetObserver
    OnSetObserver --> OpGen
    OpGen --> Analyze
    Analyze --> GenOps
    GenOps --> PushOp
    GenOps --> MemberOps
    GenOps --> PopOp
    PushOp --> Serializer
    MemberOps --> Serializer
    PopOp --> Serializer
```

**Operation Types**: The serializer uses operations like `EcsOpPushStruct` (enter struct), `EcsOpPushArray`/`EcsOpPushVector` (collections), and `EcsOpPop` (exit scope). For structs, `EcsOpPushStruct` includes a name index for member lookup.

Sources: [src/addons/meta/meta.c:11-28](), [src/addons/meta/meta.c:45-67]()

### Meta Operation Sequence Example

For a struct `Position { i32 x; i32 y; }`, the operation sequence would be:

| Index | Op Kind | Name | Type | Offset | Size |
|-------|---------|------|------|--------|------|
| 0 | `EcsOpPushStruct` | - | Position | 0 | 8 |
| 1 | `EcsOpI32` | "x" | ecs_i32_t | 0 | 4 |
| 2 | `EcsOpI32` | "y" | ecs_i32_t | 4 | 4 |
| 3 | `EcsOpPop` | - | - | - | - |

Sources: [test/meta/src/SerializeToJson.c:131-152]()

## Meta Cursor

The meta cursor API (`ecs_meta_cursor_t`) provides type-agnostic navigation and manipulation of typed data. It interprets `EcsTypeSerializer` operations to traverse structures, arrays, and other type constructs at runtime.

### Cursor Architecture

```mermaid
graph TB
    subgraph "Cursor State"
        Cursor["ecs_meta_cursor_t"]
        Scope["scope[32]<br/>stack of scopes"]
        Depth["depth<br/>current nesting level"]
    end
    
    subgraph "Scope Information"
        ScopeData["ecs_meta_scope_t"]
        Ops["ops: ecs_meta_op_t*<br/>operation array"]
        OpsCur["ops_cur<br/>current operation index"]
        Ptr["ptr: void*<br/>data pointer"]
        ElemCount["elem_count/elem<br/>for collections"]
    end
    
    subgraph "Navigation Operations"
        Push["ecs_meta_push()<br/>Enter struct/array"]
        Next["ecs_meta_next()<br/>Move to next member/elem"]
        Pop["ecs_meta_pop()<br/>Exit scope"]
        Member["ecs_meta_member()<br/>Jump to member by name"]
        Elem["ecs_meta_elem()<br/>Jump to array element"]
    end
    
    subgraph "Value Operations"
        SetInt["ecs_meta_set_int()"]
        SetFloat["ecs_meta_set_float()"]
        SetString["ecs_meta_set_string()"]
        SetEntity["ecs_meta_set_entity()"]
        GetPtr["ecs_meta_cursor_get_ptr()"]
    end
    
    Cursor --> Scope
    Scope --> ScopeData
    ScopeData --> Ops
    ScopeData --> OpsCur
    ScopeData --> Ptr
    
    Push -.-> Depth
    Next -.-> OpsCur
    Pop -.-> Depth
    Member -.-> OpsCur
    
    SetInt --> GetPtr
    SetFloat --> GetPtr
    SetString --> GetPtr
```

**Cursor Creation**: `ecs_meta_cursor(world, type, ptr)` initializes a cursor for a type entity and data pointer. The cursor maintains a stack of scopes (max depth 32) as it navigates nested structures.

Sources: [src/addons/meta/cursor.c:38-45](), [src/addons/meta/cursor.c:102-152]()

### Cursor Navigation Pattern

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Cursor as "ecs_meta_cursor_t"
    participant Scope as "Current Scope"
    participant Ops as "Operation Array"
    participant Memory as "Data Memory"
    
    App->>Cursor: ecs_meta_cursor(world, type, ptr)
    Cursor->>Scope: Initialize scope[0]
    Scope->>Ops: Load type serializer ops
    
    App->>Cursor: ecs_meta_push()
    Cursor->>Scope: depth++, create child scope
    Scope->>Ops: Advance to first member op
    
    App->>Cursor: ecs_meta_set_int(value)
    Cursor->>Ops: Get current op
    Ops->>Memory: Calculate ptr + offset via flecs_meta_cursor_get_ptr
    Memory->>Memory: Write value
    
    App->>Cursor: ecs_meta_next()
    Cursor->>Ops: ops_cur += op_count
    
    App->>Cursor: ecs_meta_pop()
    Cursor->>Scope: depth--
```

**Dotmember Navigation**: The cursor supports nested member access, automatically pushing/popping scopes as needed. The cursor temporarily adjusts depth and restores it after the operation.

Sources: [src/addons/meta/cursor.c:15-35](), [src/addons/meta/cursor.c:102-152]()

## JSON Serialization

The JSON addon provides serialization and deserialization of entities, components, query results, and type information. It builds on the meta reflection system to convert typed data to/from JSON format.

### Serialization Architecture

```mermaid
graph TB
    subgraph "Serialization Entry Points"
        PtrToJson["ecs_ptr_to_json()<br/>Serialize typed value"]
        EntityToJson["ecs_entity_to_json()<br/>Serialize entity"]
        IterToJson["ecs_iter_to_json()<br/>Serialize query results"]
        WorldToJson["ecs_world_to_json()<br/>Serialize all entities"]
        TypeInfoToJson["ecs_type_info_to_json()<br/>Serialize type schema"]
    end
    
    subgraph "Type Serialization"
        SerCtx["ecs_json_ser_ctx_t<br/>cached serializers"]
        TypeSer["EcsTypeSerializer"]
        OpExec["Execute ops"]
        SerValue["flecs_json_ser_value()<br/>per type kind"]
    end
    
    subgraph "Entity Serialization"
        GetType["Get entity type"]
        SerName["Serialize name/path"]
        SerTags["Serialize tags"]
        SerPairs["Serialize pairs"]
        SerComponents["Serialize component values"]
    end
    
    subgraph "Output"
        StrBuf["ecs_strbuf_t<br/>string builder"]
        JsonString["JSON string"]
    end
    
    PtrToJson --> SerCtx
    EntityToJson --> GetType
    IterToJson --> EntityToJson
    WorldToJson --> IterToJson
    
    SerCtx --> TypeSer
    TypeSer --> OpExec
    OpExec --> SerValue
    
    GetType --> SerName
    GetType --> SerTags
    GetType --> SerPairs
    GetType --> SerComponents
    
    SerValue --> StrBuf
    SerComponents --> SerValue
    StrBuf --> JsonString
```

**Serialization Workflow**: Functions like `ecs_ptr_to_json()` use the `EcsTypeSerializer` to walk the type structure, executing operations sequentially. For each primitive, the appropriate JSON representation is written. For structs, JSON objects are created. Arrays become JSON arrays.

Sources: [include/flecs/addons/json.h:169-188](), [src/addons/json/serialize_value.c:232-247]()

### JSON Serialization Functions

| Function | Serializes | Example Output |
|----------|------------|----------------|
| `ecs_ptr_to_json()` | Typed value | `{"x":10, "y":20}` |
| `ecs_array_to_json()` | Array of values | `[{"x":1}, {"x":2}]` |
| `ecs_entity_to_json()` | Single entity | `{"name":"Foo", "components":{...}}` |
| `ecs_type_info_to_json()` | Type schema | `{"struct":{"members":[{"name":"x", "type":"i32"}]}}` |

Sources: [include/flecs/addons/json.h:136-203]()

### JSON Entity Format

An entity serialized with `ecs_entity_to_json()` produces this structure:

```json
{
  "name": "EntityName",
  "tags": ["Tag1", "Tag2"],
  "pairs": {
    "Relationship": "Target",
    "ChildOf": "Parent"
  },
  "components": {
    "Position": {"x": 10, "y": 20},
    "Velocity": {"x": 1, "y": 0}
  }
}
```

**Serialization Options** (`ecs_entity_to_json_desc_t`):
- `serialize_entity_id`: Include numeric entity ID
- `serialize_doc`: Include documentation metadata
- `serialize_full_paths`: Use full paths vs. simple names
- `serialize_values`: Include component values (else just names)

Sources: [include/flecs/addons/json.h:220-234]()

### Deserialization Architecture

```mermaid
graph TB
    subgraph "Deserialization Entry Points"
        PtrFromJson["ecs_ptr_from_json()<br/>Deserialize to typed value"]
        EntityFromJson["ecs_entity_from_json()<br/>Deserialize to entity"]
        WorldFromJson["ecs_world_from_json()<br/>Deserialize world state"]
    end
    
    subgraph "JSON Parsing"
        Tokenizer["flecs_json_parse()<br/>Token extraction"]
        TokenType["ecs_json_token_t<br/>type detection"]
        Expect["flecs_json_expect()<br/>validation"]
    end
    
    subgraph "Type Deserialization"
        MetaCursor["ecs_meta_cursor_t"]
        CursorSet["ecs_meta_set_*()<br/>value assignment"]
    end
    
    subgraph "Entity Deserialization"
        ParseIds["Parse 'ids' array"]
        ParseValues["Parse 'values' object"]
        ApplyIds["ecs_add_id() per tag/pair"]
        EnsureEntity["flecs_json_ensure_entity()<br/>create/lookup"]
    end
    
    PtrFromJson --> Tokenizer
    EntityFromJson --> ParseIds
    WorldFromJson --> EntityFromJson
    
    Tokenizer --> TokenType
    TokenType --> Expect
    
    Expect --> MetaCursor
    MetaCursor --> CursorSet
    
    ParseIds --> ApplyIds
    ParseValues --> MetaCursor
    EnsureEntity --> ApplyIds
```

**Deserialization Process**: JSON input is tokenized into structural elements (braces, brackets, commas) and values (strings, numbers, booleans). For typed values, a meta cursor navigates the type structure while parsing JSON, setting values as it goes. For entities, IDs are added first, then component values are deserialized using cursors.

Sources: [src/addons/json/deserialize.c:104-159](), [src/addons/json/json.c:42-134]()

### JSON Token Types

| Token Type | Description | Example |
|------------|-------------|---------|
| `JsonObjectOpen` | `{` | Start of object |
| `JsonObjectClose` | `}` | End of object |
| `JsonArrayOpen` | `[` | Start of array |
| `JsonArrayClose` | `]` | End of array |
| `JsonString` | `"text"` | String literal |
| `JsonNumber` | `123.45` | Numeric value |
| `JsonLargeInt` | Large integer | Detected when > 15 digits |
| `JsonBoolean` | `true`/`false` | Boolean value |
| `JsonNull` | `null` | Null value |

Sources: [src/addons/json/json.h:14-30](), [src/addons/json/json.c:93-109]()

## REST API

The REST addon provides an HTTP server that exposes ECS data and operations through REST endpoints. It leverages JSON serialization to enable remote inspection, modification, and querying of entities.

### REST Endpoint Reference

| Endpoint | Method | Purpose | Example |
|----------|--------|---------|---------|
| `/entity/:path` | GET | Serialize entity | `/entity/Player` → entity JSON |
| `/query` | GET | Execute query | `?expr=Position, Velocity` |
| `/world` | GET | Serialize world | Returns all entities |
| `/type_info/:path` | GET | Get type schema | `/type_info/Position` |

**Query Parameters**: GET requests support serialization parameters like `?values=true` to control output format. Query endpoints support `?offset=0&limit=1000` for pagination.

Sources: [include/flecs/addons/json.h:236-263]()

### Custom Type Serialization

For types requiring special handling, use `EcsOpaque` to provide custom serialization callbacks:

```c
ecs_opaque(world, {
    .entity = ecs_id(MyType),
    .type.as_type = ecs_id(MySerializableType),
    .type.serialize = my_serialize_fn
});
```

Opaque types delegate serialization to another type or provide custom per-member assignment logic via the `ecs_serializer_t` interface.

Sources: [include/flecs/addons/meta.h:125](), [src/addons/json/serialize_value.c:99-104]()

---

**Related Pages**:
- For details on type registration and metadata, see [Meta Reflection](#9.1).
- For details on JSON formats and conversion, see [JSON Serialization](#9.2).
- For details on the HTTP server and remote access, see [REST API](#9.3).

---

# Page: Meta Reflection

# Meta Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/mixins/meta/decl.hpp
- include/flecs/addons/json.h
- include/flecs/addons/meta.h
- src/addons/json/deserialize.c
- src/addons/json/json.c
- src/addons/json/json.h
- src/addons/json/serialize_value.c
- src/addons/meta/cursor.c
- src/addons/meta/definitions.c
- src/addons/meta/meta.c
- src/addons/meta/rtt_lifecycle.c
- src/addons/meta/serializer.c
- src/addons/meta/type_support/array_ts.c
- src/addons/meta/type_support/enum_ts.c
- src/addons/meta/type_support/opaque_ts.c
- src/addons/meta/type_support/primitive_ts.c
- src/addons/meta/type_support/struct_ts.c
- src/addons/meta/type_support/units_ts.c
- src/addons/meta/value.c
- test/meta/project.json
- test/meta/src/Cursor.c
- test/meta/src/DeserializeFromJson.c
- test/meta/src/MetaUtils.c
- test/meta/src/RuntimeTypes.c
- test/meta/src/SerializeToJson.c
- test/meta/src/SetRttHooks.c
- test/meta/src/StructTypes.c
- test/meta/src/main.c

</details>



## Purpose and Scope

The Meta addon provides runtime type introspection for Flecs components. It enables registering type metadata (structs, enums, bitmasks, arrays, vectors, maps, primitives) as entities with reflection components, allowing generic serialization, deserialization, and value manipulation without compile-time type knowledge. This reflection data is used by the JSON serialization addon ([9.2]()), REST API ([9.3]()), and other systems requiring runtime type information.

Sources: [include/flecs/addons/meta.h:1-55]()

## Type System Architecture

### Type Components

The meta addon represents types as entities with specific components that describe their structure. Every type entity has at minimum two components: `EcsComponent` (size/alignment) and `EcsType` (type kind).

```mermaid
graph TB
    subgraph "Type Entity Components"
        EcsComponent["EcsComponent<br/>size, alignment"]
        EcsType["EcsType<br/>kind, existing, partial"]
        EcsTypeSerializer["EcsTypeSerializer<br/>serialization ops"]
    end
    
    subgraph "Type Kind-Specific Components"
        EcsPrimitive["EcsPrimitive<br/>primitive_kind"]
        EcsEnum["EcsEnum<br/>underlying_type"]
        EcsBitmask["EcsBitmask<br/>constants"]
        EcsStruct["EcsStruct<br/>members vector"]
        EcsArray["EcsArray<br/>type, count"]
        EcsVector["EcsVector<br/>type"]
        EcsMap["EcsMap<br/>key_type, value_type"]
        EcsOpaque["EcsOpaque<br/>custom serializers"]
    end
    
    subgraph "Member/Constant Entities"
        EcsMember["EcsMember<br/>type, offset, count"]
        EcsConstants["EcsConstants<br/>constant map"]
        MemberRanges["EcsMemberRanges<br/>value ranges"]
    end
    
    EcsComponent --> EcsType
    EcsType --> EcsTypeSerializer
    
    EcsType -.PrimitiveType.-> EcsPrimitive
    EcsType -.EnumType.-> EcsEnum
    EcsType -.BitmaskType.-> EcsBitmask
    EcsType -.StructType.-> EcsStruct
    EcsType -.ArrayType.-> EcsArray
    EcsType -.VectorType.-> EcsVector
    EcsType -.MapType.-> EcsMap
    EcsType -.OpaqueType.-> EcsOpaque
    
    EcsStruct --> EcsMember
    EcsEnum --> EcsConstants
    EcsBitmask --> EcsConstants
    EcsMember --> MemberRanges
```

Sources: [include/flecs/addons/meta.h:112-127](), [include/flecs/addons/meta.h:150-196](), [include/flecs/addons/meta.h:263-327]()

### Type Kind Enumeration

The `ecs_type_kind_t` enum defines the supported type categories:

| Type Kind | Component | Description |
|-----------|-----------|-------------|
| `EcsPrimitiveType` | `EcsPrimitive` | Built-in primitive types (bool, int, float, string, etc.) |
| `EcsEnumType` | `EcsEnum` | Enumeration with named constants |
| `EcsBitmaskType` | `EcsBitmask` | Bitmask with named flags |
| `EcsStructType` | `EcsStruct` | Composite struct with members |
| `EcsArrayType` | `EcsArray` | Fixed-size array of elements |
| `EcsVectorType` | `EcsVector` | Dynamic vector of elements |
| `EcsMapType` | `EcsMap` | Key-value map (ecs_map_t) |
| `EcsOpaqueType` | `EcsOpaque` | Custom type with user-defined serialization |

Sources: [include/flecs/addons/meta.h:150-160](), [src/addons/meta/meta.c:80-95]()

### Primitive Types

Built-in primitive types are available as entities and can be used as regular components. They are defined in the `flecs.meta` module.

| Entity | C Typedef | Source |
|--------|-----------|--------|
| `ecs_id(ecs_bool_t)` | `bool` | [include/flecs/addons/meta.h:95]() |
| `ecs_id(ecs_char_t)` | `char` | [include/flecs/addons/meta.h:96]() |
| `ecs_id(ecs_i32_t)` | `int32_t` | [include/flecs/addons/meta.h:105]() |
| `ecs_id(ecs_u64_t)` | `uint64_t` | [include/flecs/addons/meta.h:101]() |
| `ecs_id(ecs_f32_t)` | `float` | [include/flecs/addons/meta.h:108]() |
| `ecs_id(ecs_string_t)` | `char*` | [include/flecs/addons/meta.h:110]() |
| `ecs_id(ecs_entity_t)` | `uint64_t` | [include/flecs/addons/meta.h:142]() |

Sources: [include/flecs/addons/meta.h:95-148]()

## Type Registration API

### Struct Registration

Structs are registered using `ecs_struct_init()`. Members are defined as child entities with the `EcsMember` component. The system automatically calculates offsets and alignment if not explicitly provided.

**Member Definition Structure:**
```c
typedef struct ecs_member_t {
    const char *name;        // Member name
    ecs_entity_t type;       // Member type entity
    int32_t count;           // Array element count (0 for non-array)
    int32_t offset;          // Byte offset in struct
    ecs_entity_t unit;       // Optional unit annotation
    // ... ranges for validation
} ecs_member_t;
```

Sources: [include/flecs/addons/meta.h:220-261](), [include/flecs/addons/meta.h:599-604]()

### Enum and Bitmask Registration

Enums and Bitmasks store named constants. Constants are child entities with the `(Constant, i32)` or `(Constant, u32)` pair to store values.

**Key Functions:**
- `ecs_enum_init()` - Register enum type [include/flecs/addons/meta.h:612-615]()
- `ecs_bitmask_init()` - Register bitmask type [include/flecs/addons/meta.h:623-626]()

Sources: [include/flecs/addons/meta.h:269-307]()

### Collection Types (Array, Vector, Map)

Collections store sequences or mappings of elements.

- **Array**: Fixed-size, stored inline in the parent struct or component. [include/flecs/addons/meta.h:318-322]()
- **Vector**: Dynamic-size, uses `ecs_vec_t`. [include/flecs/addons/meta.h:324-327]()
- **Map**: Key-value pairs, uses `ecs_map_t`. [include/flecs/addons/meta.h:329-333]()

Sources: [include/flecs/addons/meta.h:634-648]()

## Type Serializer

### EcsTypeSerializer Component

The `EcsTypeSerializer` component contains a "bytecode" representation of the type's structure using `ecs_meta_op_t`. This allows serializers (like JSON) to iterate through data without recursive function calls or complex reflection logic at every step.

```mermaid
graph LR
    Serializer["EcsTypeSerializer"]
    Ops["ops (ecs_vec_t)"]
    Op1["ecs_meta_op_t (PushStruct)"]
    Op2["ecs_meta_op_t (I32)"]
    Op3["ecs_meta_op_t (Pop)"]

    Serializer --> Ops
    Ops --> Op1
    Ops --> Op2
    Ops --> Op3
```

Sources: [include/flecs/addons/meta.h:114](), [src/addons/meta/meta.c:11-28]()

### Serialization Operations (Bytecode)

The `ecs_meta_op_t` structure defines a single step in the serialization process.

| Operation Kind | Purpose |
|----------------|---------|
| `EcsOpPushStruct` | Start a new struct scope |
| `EcsOpPushArray` | Start an array scope |
| `EcsOpPop` | End current scope |
| `EcsOpI32`, `EcsOpF32`, etc. | Serialize a primitive value at current offset |
| `EcsOpEnum`, `EcsOpBitmask` | Handle named constants |

Sources: [include/flecs/addons/meta.h:458-528]()

## Meta Cursor API

The Meta Cursor is a high-level API for navigating and modifying component data at runtime. It manages the stack of scopes (nested structs/collections) and handles pointer arithmetic.

### Cursor Navigation

```mermaid
sequenceDiagram
    participant User
    participant Cursor as ecs_meta_cursor_t
    participant Scope as ecs_meta_scope_t

    User->>Cursor: ecs_meta_cursor(world, type, ptr)
    User->>Cursor: ecs_meta_push()
    Cursor->>Scope: Push new scope to stack
    User->>Cursor: ecs_meta_member("x")
    Cursor->>Scope: Lookup member "x" in ops
    User->>Cursor: ecs_meta_set_float(10.5)
    Cursor->>Scope: Write 10.5 to ptr + offset
    User->>Cursor: ecs_meta_pop()
    Cursor->>Scope: Restore parent scope
```

Sources: [include/flecs/addons/meta.h:538-551](), [src/addons/meta/cursor.c:38-59]()

### Key Cursor Functions

- `ecs_meta_cursor()`: Initialize a cursor for a specific type and data pointer. [src/addons/meta/cursor.c:254-274]()
- `ecs_meta_push()` / `ecs_meta_pop()`: Navigate into and out of nested structures. [src/addons/meta/cursor.c:475-546]()
- `ecs_meta_next()`: Move to the next element or member in the current scope. [src/addons/meta/cursor.c:304-339]()
- `ecs_meta_set_int()` / `ecs_meta_get_int()`: Type-safe access to primitive data. [src/addons/meta/cursor.c:646-724]()

Sources: [src/addons/meta/cursor.c:1-196]()

## Opaque Types

Opaque types allow users to provide custom serialization logic for types that Flecs cannot reflect automatically (e.g., C++ `std::vector` or third-party containers).

### Registration

Users define an `EcsOpaque` component with callbacks for:
- `serialize`: Custom serialization logic.
- `assign_int`, `assign_float`, etc.: How to write primitives to the type.
- `ensure_element` / `ensure_member`: How to access internal fields.

Sources: [include/flecs/addons/meta.h:330-456](), [src/addons/meta/cursor.c:157-196]()

## Implementation Details

### Data Flow: JSON to Component

When `ecs_ptr_from_json` is called, the following data flow occurs:

1.  **Parser**: `flecs_json_parse` tokenizes the input string. [src/addons/json/json.c:42-134]()
2.  **Cursor**: The deserializer creates an `ecs_meta_cursor_t`. [src/addons/json/deserialize.c:689-700]()
3.  **Mapping**: For each JSON field, the cursor calls `ecs_meta_member` or `ecs_meta_push`. [src/addons/json/deserialize.c:702-750]()
4.  **Assignment**: The cursor writes the parsed value to the component memory. [src/addons/meta/cursor.c:475-500]()

Sources: [src/addons/json/deserialize.c:1-887](), [src/addons/json/json.c:1-246]()

### Lifecycle and Memory

Reflection data is stored in the world as regular components. When a type is registered at runtime, Flecs ensures it has the correct lifecycle hooks (constructors/destructors) via `flecs_meta_rtt_init_default_hooks`.

Sources: [src/addons/meta/meta.c:173-246](), [src/addons/meta/rtt_lifecycle.c:1-100]()

---

# Page: JSON Serialization

# JSON Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/c/reflection/custom_serializer/src/main.c
- examples/cpp/reflection/custom_serializer/src/main.cpp
- include/flecs/addons/cpp/mixins/meta/decl.hpp
- include/flecs/addons/cpp/mixins/meta/untyped_component.inl
- include/flecs/addons/json.h
- include/flecs/addons/meta.h
- src/addons/json/deserialize.c
- src/addons/json/json.c
- src/addons/json/json.h
- src/addons/json/serialize_iter.c
- src/addons/json/serialize_iter_result.c
- src/addons/json/serialize_iter_result_query.c
- src/addons/json/serialize_iter_result_table.c
- src/addons/json/serialize_query_info.c
- src/addons/json/serialize_type_info.c
- src/addons/json/serialize_value.c
- src/addons/meta/cursor.c
- src/addons/meta/meta.c
- src/addons/script/serialize.c
- test/cpp/src/Meta.cpp
- test/meta/project.json
- test/meta/src/Cursor.c
- test/meta/src/DeserializeFromJson.c
- test/meta/src/SerializeEntityToJson.c
- test/meta/src/SerializeIterToJson.c
- test/meta/src/SerializeQueryInfoToJson.c
- test/meta/src/SerializeToJson.c
- test/meta/src/SerializeTypeInfoToJson.c
- test/meta/src/main.c
- test/script/src/Serialize.c

</details>



The JSON Serialization addon provides functionality for converting Flecs entities, components, and query results to and from JSON format. This enables data persistence, network transmission, debugging, and integration with external tools. The addon relies on the Meta addon ([9.1]()) for runtime type reflection and requires reflection data to serialize/deserialize component values.

For script-based entity definition, see [Flecs Script](#8). For REST API endpoints that expose JSON serialization, see [REST API](#9.3). For the underlying reflection system, see [Meta Reflection](#9.1).

## Architecture and Dependencies

The JSON addon is implemented as a layer on top of the Meta reflection system, using type serializers to traverse component structures and convert values to/from JSON representation.

```mermaid
graph TB
    subgraph "Public API Layer"
        PtrToJson["ecs_ptr_to_json()"]
        EntityToJson["ecs_entity_to_json()"]
        IterToJson["ecs_iter_to_json()"]
        WorldToJson["ecs_world_to_json()"]
        
        PtrFromJson["ecs_ptr_from_json()"]
        EntityFromJson["ecs_entity_from_json()"]
        WorldFromJson["ecs_world_from_json()"]
    end
    
    subgraph "Serialization Layer"
        SerValue["serialize_value.c<br/>flecs_json_ser_type()"]
        SerEntity["serialize_entity.c<br/>flecs_entity_to_json_buf()"]
        SerIter["serialize_iter.c<br/>flecs_json_serialize_iter()"]
        SerIterResult["serialize_iter_result.c<br/>flecs_json_serialize_iter_result()"]
        SerIterTable["serialize_iter_result_table.c<br/>flecs_json_serialize_table_*()"]
    end
    
    subgraph "Deserialization Layer"
        DeserValue["deserialize.c<br/>json_deser_type()"]
        DeserEntity["deserialize.c<br/>flecs_json_deser_entity()"]
        DeserWorld["deserialize.c<br/>flecs_json_deser_world()"]
    end
    
    subgraph "Support Layer"
        JsonParser["json.c<br/>flecs_json_parse()"]
        StrBuf["ecs_strbuf_t<br/>String builder"]
        MetaCursor["cursor.c<br/>ecs_meta_cursor_t"]
    end
    
    subgraph "Meta Addon"
        TypeSerializer["EcsTypeSerializer<br/>Serialization ops"]
        TypeInfo["EcsType<br/>Type metadata"]
        Reflection["Struct/Enum/Array<br/>definitions"]
    end
    
    PtrToJson --> SerValue
    EntityToJson --> SerEntity
    IterToJson --> SerIter
    WorldToJson --> SerIter
    
    PtrFromJson --> DeserValue
    EntityFromJson --> DeserEntity
    WorldFromJson --> DeserWorld
    
    SerValue --> StrBuf
    SerEntity --> SerValue
    SerIter --> SerIterResult
    SerIterResult --> SerIterTable
    SerIterTable --> SerValue
    
    DeserValue --> JsonParser
    DeserValue --> MetaCursor
    DeserEntity --> DeserValue
    
    SerValue --> TypeSerializer
    DeserValue --> TypeSerializer
    TypeSerializer --> TypeInfo
    TypeInfo --> Reflection
```

**Sources:** [include/flecs/addons/json.h:1-296](), [src/addons/json/json.h:1-200]()

## Serialization Functions

The serialization API provides functions to convert ECS data to JSON strings. All serialization functions return dynamically allocated strings that must be freed with `ecs_os_free()`, or use `_buf` variants that write to an `ecs_strbuf_t`.

### Component Value Serialization

```mermaid
graph LR
    Input["Component<br/>void* + type"]
    PtrToJson["ecs_ptr_to_json()"]
    SerType["flecs_json_ser_type()"]
    TypeSer["EcsTypeSerializer"]
    Ops["Meta Operations"]
    Output["JSON String"]
    
    Input --> PtrToJson
    PtrToJson --> SerType
    SerType --> TypeSer
    TypeSer --> Ops
    Ops --> Output
    
    Ops --> PrimOp["Primitive:<br/>int, float, etc"]
    Ops --> StructOp["Struct:<br/>Push/Pop members"]
    Ops --> ArrayOp["Array:<br/>Iterate elements"]
    Ops --> EnumOp["Enum:<br/>Constant name"]
```

- **`ecs_ptr_to_json(world, type, data)`** - Serialize a single component value [include/flecs/addons/json.h:169-172]()
- **`ecs_array_to_json(world, type, data, count)`** - Serialize array of values [include/flecs/addons/json.h:136-140]()
- **`ecs_ptr_to_json_buf(world, type, data, buf_out)`** - Buffer variant [include/flecs/addons/json.h:184-188]()

These functions require the type to have reflection data (`EcsStruct`, `EcsEnum`, etc.). Primitive types like `ecs_i32_t`, `ecs_f32_t`, `ecs_string_t` have built-in support.

**Sources:** [include/flecs/addons/json.h:160-188](), [src/addons/json/serialize_value.c:1-519]()

### Entity Serialization

```mermaid
graph TB
    Entity["Entity ID"]
    EntityToJson["ecs_entity_to_json()"]
    GetRecord["ecs_record_find()"]
    CreateIter["Create iterator<br/>for single entity"]
    SerResult["flecs_json_serialize_iter_result()"]
    
    SerName["Serialize name"]
    SerTags["Serialize tags"]
    SerPairs["Serialize pairs"]
    SerComponents["Serialize components<br/>with values"]
    SerInherited["Serialize inherited<br/>from base"]
    SerTypeInfo["Serialize type info"]
    SerAlerts["Serialize alerts"]
    SerRefs["Serialize references"]
    
    Entity --> EntityToJson
    EntityToJson --> GetRecord
    GetRecord --> CreateIter
    CreateIter --> SerResult
    
    SerResult --> SerName
    SerResult --> SerTags
    SerResult --> SerPairs
    SerResult --> SerComponents
    SerResult --> SerInherited
    SerResult --> SerTypeInfo
    SerResult --> SerAlerts
    SerResult --> SerRefs
    
    SerComponents --> SerValue["ecs_ptr_to_json()"]
```

**Configuration via `ecs_entity_to_json_desc_t`:** [include/flecs/addons/json.h:220-258]()

| Field | Description |
|-------|-------------|
| `serialize_entity_id` | Include numeric entity ID |
| `serialize_doc` | Include documentation (label, brief, etc.) |
| `serialize_full_paths` | Use full paths vs. names |
| `serialize_inherited` | Include components from base entities |
| `serialize_values` | Include component values |
| `serialize_builtin` | Include builtin components |
| `serialize_type_info` | Include type metadata |
| `serialize_alerts` | Include active alerts |

**Sources:** [include/flecs/addons/json.h:220-296](), [test/meta/src/SerializeEntityToJson.c:7-250]()

### Iterator Serialization

The iterator serialization function converts query results to JSON, supporting both row-based and table-based output.

```mermaid
graph TB
    Query["Query/Filter"]
    Iter["ecs_iter_t"]
    IterToJson["ecs_iter_to_json()"]
    
    SerQueryInfo["Serialize query info<br/>terms, variables"]
    SerFieldInfo["Serialize field info<br/>types, sources"]
    SerTypeInfo["Serialize type info"]
    
    Loop["Iterate results"]
    SerResult["flecs_json_serialize_iter_result()"]
    
    SerEntity["Entity data"]
    SerFields["Field values"]
    SerVars["Variables"]
    SerRefs["References"]
    
    Query --> Iter
    Iter --> IterToJson
    
    IterToJson --> SerQueryInfo
    IterToJson --> SerFieldInfo
    IterToJson --> SerTypeInfo
    IterToJson --> Loop
    
    Loop --> SerResult
    SerResult --> SerEntity
    SerResult --> SerFields
    SerResult --> SerVars
    SerResult --> SerRefs
```

**Configuration via `ecs_iter_to_json_desc_t`:** [include/flecs/addons/json.h:299-368]()

| Field | Description |
|-------|-------------|
| `serialize_values` | Include component values |
| `serialize_table` | Serialize entire table vs. matched components |
| `serialize_field_info` | Include field metadata |
| `serialize_query_info` | Include query terms |
| `dont_serialize_results` | Skip results (query info only) |

**Sources:** [include/flecs/addons/json.h:299-396](), [test/meta/src/SerializeIterToJson.c:6-250]()

## Deserialization Functions

Deserialization parses JSON strings and populates ECS data structures using the meta cursor API for type-safe value assignment.

### Deserialization Flow

```mermaid
graph TB
    JSON["JSON String"]
    Parse["flecs_json_parse()<br/>Tokenizer"]
    Token["Token stream"]
    
    PtrFromJson["ecs_ptr_from_json()"]
    DeserType["json_deser_type()"]
    Cursor["ecs_meta_cursor_t"]
    
    DeserPrim["Deserialize primitive"]
    DeserStruct["Deserialize struct"]
    DeserArray["Deserialize array"]
    DeserEnum["Deserialize enum"]
    
    SetValue["ecs_meta_set_*()"]
    Component["Component data"]
    
    JSON --> Parse
    Parse --> Token
    Token --> PtrFromJson
    PtrFromJson --> DeserType
    DeserType --> Cursor
    
    Cursor --> DeserPrim
    Cursor --> DeserStruct
    Cursor --> DeserArray
    Cursor --> DeserEnum
    
    DeserPrim --> SetValue
    DeserStruct --> SetValue
    DeserArray --> SetValue
    DeserEnum --> SetValue
    
    SetValue --> Component
```

- **`ecs_ptr_from_json(world, type, ptr, json, desc)`** - Deserialize JSON to component value [include/flecs/addons/json.h:70-75]()
- **`ecs_entity_from_json(world, entity, json, desc)`** - Deserialize entity definition [include/flecs/addons/json.h:88-92]()
- **`ecs_world_from_json(world, json, desc)`** - Deserialize multiple entities [include/flecs/addons/json.h:103-106]()

**Configuration via `ecs_from_json_desc_t`:** [include/flecs/addons/json.h:41-56]()

| Field | Description |
|-------|-------------|
| `lookup_action` | Custom entity lookup function |
| `strict` | Require reflection data, fail on unknown components |

**Sources:** [include/flecs/addons/json.h:41-106](), [src/addons/json/deserialize.c:1-500]()

### Entity Reference Handling

Entities in JSON can be represented as names or anonymous IDs. The deserializer maintains a mapping of serialized IDs to deserialized IDs to preserve entity relationships.

```mermaid
graph LR
    SerEntity["Serialized<br/>#1234"]
    AnonymousMap["anonymous_ids<br/>map"]
    Lookup["Entity lookup"]
    
    NamedEntity["Named<br/>MyEntity"]
    AnonNew["New entity<br/>created"]
    AnonExisting["Existing entity<br/>reused"]
    
    SerEntity --> AnonymousMap
    AnonymousMap --> AnonNew
    AnonymousMap --> AnonExisting
    
    NamedEntity --> Lookup
    Lookup --> LookupExisting["Existing entity"]
    Lookup --> CreateNew["Create new"]
```

The function `flecs_json_ensure_entity()` implements this logic:
- Named entities: Look up by name, create if not found [src/addons/json/deserialize.c:151-156]()
- Anonymous entities (`#ID`): Check `anonymous_ids` map [src/addons/json/deserialize.c:112-149]()
  - If mapping exists, use mapped ID
  - If ID is available and unused, reuse it
  - Otherwise, create new ID and add mapping

**Sources:** [src/addons/json/deserialize.c:104-159]()

## Type Mapping

Flecs types map to JSON using the Meta reflection system:

| Flecs Type | JSON Representation | Example |
|------------|---------------------|---------|
| `ecs_bool_t` | Boolean | `true`, `false` |
| Integer types | Number | `42`, `-10` |
| Float types | Number | `3.14` |
| `ecs_string_t` | String | `"hello"` |
| `ecs_entity_t` | String (name) | `"MyEntity"`, `"#1234"` |
| `EcsEnum` | String (constant) | `"Red"` |
| `EcsStruct` | Object | `{"x": 10, "y": 20}` |
| `EcsArray` | Array | `[1, 2, 3]` |

### Special Value Handling

- **Large integers**: Initial check in tokenizer [src/addons/json/json.c:101-107]()
- **Strings**: Escaped and parsed using `flecs_chrparse` [src/addons/json/json.c:79-84]()
- **Null entities**: Handled during lookup [src/addons/json/deserialize.c:166-171]()

**Sources:** [src/addons/json/json.c:42-134](), [src/addons/json/deserialize.c:800-887]()

## Implementation Architecture

### Serialization Implementation

The serialization layer uses the `EcsTypeSerializer` component to traverse type structures. The core logic resides in `flecs_json_ser_type()` which iterates over metadata operations.

```mermaid
graph TB
    Type["Type with<br/>EcsTypeSerializer"]
    Ops["ops vector<br/>ecs_meta_op_t[]"]
    
    OpEnum["EcsOpEnum"]
    OpStruct["EcsOpPushStruct"]
    OpArray["EcsOpPushArray"]
    OpPrimitive["EcsOpU32, EcsOpF32, etc"]
    
    Serialize["flecs_json_ser_type()"]
    Loop["Loop through ops"]
    
    HandleOp["Handle operation"]
    WriteValue["Write to ecs_strbuf_t"]
    
    Type --> Ops
    Ops --> OpEnum
    Ops --> OpStruct
    Ops --> OpArray
    Ops --> OpPrimitive
    
    Serialize --> Loop
    Loop --> HandleOp
    
    HandleOp --> OpEnum
    HandleOp --> OpStruct
    HandleOp --> OpArray
    HandleOp --> OpPrimitive
    
    OpEnum --> WriteValue
    OpStruct --> WriteValue
    OpArray --> WriteValue
    OpPrimitive --> WriteValue
```

**Sources:** [src/addons/json/serialize_value.c:1-100](), [src/addons/meta/meta.c:11-28]()

### Deserialization Implementation

Deserialization uses the meta cursor API (`ecs_meta_cursor_t`) for type-safe value assignment. The cursor maintains a scope stack that tracks the current position in the type hierarchy.

```mermaid
graph TB
    JSON["JSON string"]
    Tokenize["flecs_json_parse()"]
    Token["Token + type"]
    
    DeserType["json_deser_type()"]
    Cursor["ecs_meta_cursor_t"]
    
    PushScope["ecs_meta_push()"]
    SetValue["ecs_meta_set_*()"]
    NextMember["ecs_meta_member()"]
    PopScope["ecs_meta_pop()"]
    
    StructBegin["Object open: {"]
    StructMember["Member: name"]
    StructValue["Value"]
    StructEnd["Object close: }"]
    
    ArrayBegin["Array open: ["]
    ArrayElement["Element"]
    ArrayEnd["Array close: ]"]
    
    JSON --> Tokenize
    Tokenize --> Token
    Token --> DeserType
    DeserType --> Cursor
    
    Cursor --> PushScope
    Cursor --> SetValue
    Cursor --> NextMember
    Cursor --> PopScope
    
    StructBegin --> PushScope
    StructMember --> NextMember
    StructValue --> SetValue
    StructEnd --> PopScope
    
    ArrayBegin --> PushScope
    ArrayElement --> SetValue
    ArrayEnd --> PopScope
```

**Sources:** [src/addons/json/deserialize.c:1-500](), [src/addons/meta/cursor.c:38-196]()

### Context and State Management

Deserialization maintains context for entity mapping and error handling via `ecs_from_json_ctx_t`.

```c
typedef struct {
    ecs_allocator_t *a;
    ecs_vec_t table_type;              // Build table type during parsing
    ecs_vec_t remove_ids;              // IDs to remove before adding new
    ecs_map_t anonymous_ids;           // Serialized -> deserialized ID map
    ecs_map_t missing_reflection;      // Track types without reflection
    const char *expr;                  // Original expression for errors
} ecs_from_json_ctx_t;
```

**Sources:** [src/addons/json/deserialize.c:12-32]()

### String Building and Output

All serialization uses `ecs_strbuf_t` for efficient string construction. The JSON addon provides helper functions to handle object/array brackets and separators.

- `flecs_json_parse()`: Tokenizes JSON input [src/addons/json/json.c:42-134]()
- `flecs_json_expect()`: Validates expected tokens [src/addons/json/json.c:199-230]()
- `flecs_json_parse_next_member()`: Handles comma and colon in objects [src/addons/json/json.c:162-197]()

**Sources:** [src/addons/json/json.c:42-250]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/FlecsRemoteApi.md
- examples/c/script/rest_call/include/rest_call.h
- examples/c/script/rest_call/include/rest_call/bake_config.h
- examples/c/script/rest_call/project.json
- examples/c/script/rest_call/src/main.c
- examples/os_api/stdcpp/src/flecs-os_api-stdcpp.cpp
- include/flecs/addons/http.h
- include/flecs/addons/rest.h
- src/addons/http/http.c
- src/addons/os_api_impl/posix_impl.inl
- src/addons/os_api_impl/windows_impl.inl
- src/addons/pipeline/pipeline.c
- src/addons/pipeline/pipeline.h
- src/addons/pipeline/worker.c
- src/addons/rest.c
- src/addons/system/system.c
- test/addons/project.json
- test/addons/src/Http.c
- test/addons/src/Pipeline.c
- test/addons/src/Rest.c
- test/addons/src/main.c

</details>



The REST API addon provides HTTP endpoints for remote access to world data, enabling inspection and mutation of entities, execution of queries, and retrieval of statistics. It integrates the HTTP server addon with JSON serialization to expose ECS functionality over a network interface.

For information about JSON serialization formats, see [9.2 JSON Serialization](). For information about the underlying HTTP server, see [10. Addons](). For query execution details, see [3. Queries and Iteration]().

## Overview

The REST addon is implemented in [src/addons/rest.c:1-4]() and exposes the world state through a set of HTTP endpoints. It requires the HTTP, JSON, and Pipeline addons, which are automatically enabled when `FLECS_REST` is defined [include/flecs/addons/rest.h:21-34]().

### Component Structure

The `EcsRest` component instantiates a REST server instance:

| Field | Type | Description |
|-------|------|-------------|
| `ipaddr` | `char*` | IP address to bind to |
| `port` | `uint16_t` | Port number (default: 27750) |
| `impl` | `ecs_rest_ctx_t*` | Internal server context |

The internal context `ecs_rest_ctx_t` manages the HTTP server instance, request handlers, and maintains reference counting for proper cleanup [include/flecs/addons/rest.h:50-56](), [src/addons/rest.c:25-51]().

**Sources:** [include/flecs/addons/rest.h:44-63](), [src/addons/rest.c:15-51]()

## Architecture

```mermaid
graph TB
    subgraph "REST Addon"
        RestComponent["EcsRest Component"]
        RestContext["ecs_rest_ctx_t"]
        RequestHandlers["Request Handlers"]
    end
    
    subgraph "HTTP Addon"
        HTTPServer["ecs_http_server_t"]
        HTTPRequest["ecs_http_request_t"]
        HTTPReply["ecs_http_reply_t"]
    end
    
    subgraph "JSON Addon"
        EntityToJson["ecs_entity_to_json"]
        IterToJson["ecs_iter_to_json"]
        PtrToJson["ecs_ptr_to_json"]
        PtrFromJson["ecs_ptr_from_json"]
        EntityFromJson["ecs_entity_from_json"]
    end
    
    subgraph "Core ECS"
        World["ecs_world_t"]
        Query["ecs_query_t"]
        Entity["Entity Operations"]
    end
    
    RestComponent --> RestContext
    RestContext --> HTTPServer
    RequestHandlers --> HTTPRequest
    RequestHandlers --> HTTPReply
    
    RequestHandlers --> EntityToJson
    RequestHandlers --> IterToJson
    RequestHandlers --> PtrToJson
    RequestHandlers --> PtrFromJson
    RequestHandlers --> EntityFromJson
    
    RequestHandlers --> World
    RequestHandlers --> Query
    RequestHandlers --> Entity
```

**Diagram: REST Addon Architecture**

The REST addon sits between the HTTP server and the core ECS, using JSON serialization as the data interchange format. Request handlers translate HTTP requests into ECS operations and serialize responses back to JSON.

**Sources:** [src/addons/rest.c:1-9](), [include/flecs/addons/rest.h:1-9](), [include/flecs/addons/rest.h:21-38]()

## HTTP Endpoints

The REST API exposes several categories of endpoints for different operations. Each endpoint is registered with the HTTP server and dispatched based on the request path.

### Entity Endpoints

```mermaid
graph LR
    subgraph "Entity Operations"
        GetEntity["GET /entity/{path}"]
        PutEntity["PUT /entity/{path}"]
        DeleteEntity["DELETE /entity/{path}"]
    end
    
    subgraph "Handlers"
        GetHandler["flecs_rest_get_entity"]
        PutHandler["flecs_rest_put_entity"]
        DeleteHandler["flecs_rest_delete_entity"]
    end
    
    subgraph "ECS Operations"
        Lookup["ecs_lookup_path_w_sep"]
        Create["ecs_entity"]
        Delete["ecs_delete"]
        Serialize["ecs_entity_to_json"]
    end
    
    GetEntity --> GetHandler
    PutEntity --> PutHandler
    DeleteEntity --> DeleteHandler
    
    GetHandler --> Lookup
    GetHandler --> Serialize
    PutHandler --> Create
    DeleteHandler --> Lookup
    DeleteHandler --> Delete
```

**Diagram: Entity Endpoint Flow**

| Endpoint | Method | Handler | Description |
|----------|--------|---------|-------------|
| `/entity/{path}` | GET | `flecs_rest_get_entity` | Retrieve entity data as JSON |
| `/entity/{path}` | PUT | `flecs_rest_put_entity` | Create entity at path |
| `/entity/{path}` | DELETE | `flecs_rest_delete_entity` | Delete entity |

The entity path uses forward slashes as separators. Entity lookup is performed using `ecs_lookup_path_w_sep()` with `/` as the separator [src/addons/rest.c:219-220]().

**Sources:** [src/addons/rest.c:211-250](), [src/addons/rest.c:253-277](), [src/addons/rest.c:445-458]()

### Component Endpoints

Component operations require the `component` query parameter to specify which component to operate on:

| Endpoint | Method | Handler |
|----------|--------|---------|
| `/entity/{path}` | GET | `flecs_rest_get_component` |
| `/entity/{path}` | PUT | `flecs_rest_put_component` |
| `/entity/{path}` | DELETE | `flecs_rest_delete_component` |
| `/entity/{path}/toggle` | PUT | `flecs_rest_toggle` |

The component parameter is parsed to support both simple component names and relationship pairs [src/addons/rest.c:330-334]().

**Sources:** [src/addons/rest.c:311-353](), [src/addons/rest.c:356-411](), [src/addons/rest.c:414-442](), [src/addons/rest.c:461-504]()

### Query Endpoints

Query execution supports both ad-hoc queries via expression and named queries:

```mermaid
graph TB
    QueryRequest["GET /query"]
    
    subgraph "Query Types"
        NamedQuery["?name={query_name}"]
        ExprQuery["?expr={expression}"]
    end
    
    subgraph "Query Handlers"
        GetQuery["flecs_rest_get_query"]
        ReplyExisting["flecs_rest_reply_existing_query"]
    end
    
    subgraph "Query Execution"
        LookupQuery["ecs_lookup"]
        CreateQuery["ecs_query"]
        QueryIter["ecs_query_iter"]
        PageIter["ecs_page_iter"]
    end
    
    QueryRequest --> NamedQuery
    QueryRequest --> ExprQuery
    
    NamedQuery --> GetQuery
    ExprQuery --> GetQuery
    GetQuery --> ReplyExisting
    GetQuery --> CreateQuery
    
    ReplyExisting --> LookupQuery
    ReplyExisting --> QueryIter
    CreateQuery --> QueryIter
    QueryIter --> PageIter
```

**Diagram: Query Endpoint Processing**

The query endpoint supports pagination through `offset` and `limit` parameters [src/addons/rest.c:666-676](). Query results are serialized using `ecs_iter_to_json()` with configurable serialization parameters.

**Sources:** [src/addons/rest.c:654-798](), [test/addons/src/Rest.c:144-203]()

### Statistics Endpoints

The REST API exposes performance statistics when the `FLECS_STATS` addon is enabled:

| Endpoint | Description | Handler |
|----------|-------------|---------|
| `/stats/world` | World-level statistics | `flecs_rest_reply_world_stats` |
| `/stats/pipeline` | Pipeline execution statistics | `flecs_rest_reply_pipeline_stats` |

**Sources:** [src/addons/rest.c:882-1098]()

### Script and Call Endpoints

When `FLECS_SCRIPT` is enabled, the REST API supports script execution and remote function calls:

| Endpoint | Method | Handler | Description |
|----------|--------|---------|-------------|
| `/script/{name}` | POST | `flecs_rest_script` | Execute script code [src/addons/rest.c:507-602]() |
| `/call/{fn}` | GET | `flecs_rest_call` | Invoke a script function [src/addons/rest.c:1101-1188]() |

The `/call` endpoint parses arguments from URL parameters and returns the function result as JSON [test/addons/src/Rest.c:205-246]().

**Sources:** [src/addons/rest.c:507-602](), [src/addons/rest.c:1101-1188](), [test/addons/src/Rest.c:205-246]()

## Query Parameters

The REST API uses query parameters to control serialization and filtering behavior.

### Serialization Parameters

These parameters are parsed by `flecs_rest_parse_json_ser_entity_params()` and `flecs_rest_parse_json_ser_iter_params()`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `entity_id` | false | Include entity ID in output [src/addons/rest.c:171]() |
| `doc` | false | Include documentation attributes [src/addons/rest.c:172]() |
| `full_paths` | true | Use full paths for names [src/addons/rest.c:173]() |
| `inherited` | false | Include inherited components [src/addons/rest.c:174]() |
| `values` | true | Serialize component values [src/addons/rest.c:175]() |
| `type_info` | false | Include type reflection data [src/addons/rest.c:177]() |
| `results` | true | Serialize iterator results [src/addons/rest.c:206-208]() |

**Sources:** [src/addons/rest.c:166-209]()

## Request Processing Flow

```mermaid
graph TB
    HTTPRequest["HTTP Request"]
    
    subgraph "Error Capture"
        SetupLog["flecs_rest_set_prev_log"]
        CaptureLog["flecs_rest_capture_log"]
        GetError["flecs_rest_get_captured_log"]
    end
    
    subgraph "Request Handling"
        RouteHandler["Route to Handler"]
        ParseParams["Parse Parameters"]
        ExecuteOp["Execute ECS Operation"]
    end
    
    subgraph "Response Generation"
        BuildReply["Build HTTP Reply"]
        ErrorReply["flecs_reply_error"]
        SuccessReply["Success with JSON"]
    end
    
    HTTPRequest --> SetupLog
    SetupLog --> CaptureLog
    CaptureLog --> RouteHandler
    RouteHandler --> ParseParams
    ParseParams --> ExecuteOp
    
    ExecuteOp -->|Success| SuccessReply
    ExecuteOp -->|Error| GetError
    
    GetError --> ErrorReply
```

**Diagram: Request Processing Pipeline**

The REST API wraps request execution with error capturing to intercept log messages and return them as structured error responses [src/addons/rest.c:65-106]().

**Sources:** [src/addons/rest.c:57-134](), [src/addons/rest.c:640-652]()

## Initialization and Configuration

The REST server is initialized by setting the `EcsRest` component on a singleton entity or via manual init:

```c
// Manual initialization
ecs_http_server_t *srv = ecs_rest_server_init(world, &(ecs_http_server_desc_t){
    .port = 27750,
    .cache_timeout = 1.0 // Enable caching
});
```

The `ecs_rest_server_init` function creates an HTTP server instance and registers all REST endpoints [include/flecs/addons/rest.h:73-76](), [src/addons/rest.c:1193-1256]().

**Sources:** [include/flecs/addons/rest.h:73-76](), [src/addons/rest.c:1193-1256](), [test/addons/src/Rest.c:13-33]()

## Request Caching

The REST API supports response caching. Cached responses are stored based on the request URL and remain valid for a configurable timeout period [test/addons/src/Rest.c:35-73]().

**Sources:** [test/addons/src/Rest.c:35-73](), [include/flecs/addons/http.h:130]()

## Try Mode

Query endpoints support a `try` parameter. When `try=true`, errors return HTTP 200 with error details in the JSON response rather than HTTP 400, preventing log spam for interactive tools [test/addons/src/Rest.c:115-142]().

**Sources:** [src/addons/rest.c:772-787](), [test/addons/src/Rest.c:115-142]()

---

# Page: Addons

# Addons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pages.yml
- README.md
- docs/BuildingFlecs.md
- docs/Docs.md
- docs/cfg/Doxyfile
- include/flecs/private/addon_defines.h
- include/flecs/private/addons.h
- project.json
- src/addons/constraint_traits/constraint_traits.h
- src/addons/stats/monitor.c

</details>



Flecs addons are optional modular extensions that add specialized functionality to the core ECS engine. Addons are conditionally compiled using preprocessor macros, allowing applications to include only the features they need. This page provides an overview of the addon system architecture and build configuration.

For detailed information about specific addon categories, see the child pages:
- [Units](#10.1) — Unit annotation system and dimensional analysis.
- [Statistics and Metrics](#10.2) — Stats collection, monitoring, and alerts.
- [Modules](#10.3) — Module system, imports, and entity documentation.

## Addon System Overview

The Flecs addon ecosystem provides functionality across several categories. The core configuration and inclusion of these addons are managed in [include/flecs/private/addons.h:1-193]().

| Category | Addons | Macro |
|----------|--------|-------|
| **Core Systems** | System, Pipeline, Timer | `FLECS_SYSTEM`, `FLECS_PIPELINE`, `FLECS_TIMER` |
| **Reflection** | Meta, Units, Doc | `FLECS_META`, `FLECS_UNITS`, `FLECS_DOC` |
| **Serialization** | JSON, Script, Parser | `FLECS_JSON`, `FLECS_SCRIPT`, `FLECS_PARSER` |
| **Remote Access** | Http, Rest | `FLECS_HTTP`, `FLECS_REST` |
| **Monitoring** | Stats, Metrics, Alerts | `FLECS_STATS`, `FLECS_METRICS`, `FLECS_ALERTS` |
| **Platform** | App, OS API Impl | `FLECS_APP`, `FLECS_OS_API_IMPL` |

Sources: [include/flecs/private/addons.h:11-180](), [project.json:13-44]()

### Addon Dependency Structure

Addons often depend on one another. These dependencies are automatically resolved in [include/flecs/private/addon_defines.h:103-266](). For example, enabling `FLECS_REST` automatically enables `FLECS_HTTP`, `FLECS_JSON`, and `FLECS_PIPELINE` [include/flecs/private/addon_defines.h:112-122]().

```mermaid
graph TD
    subgraph "Core Addons"
        Module["FLECS_MODULE<br/>src/addons/module.c"]
        System["FLECS_SYSTEM<br/>src/addons/system.c"]
        Pipeline["FLECS_PIPELINE<br/>src/addons/pipeline.c"]
        Timer["FLECS_TIMER<br/>src/addons/timer.c"]
    end
    
    subgraph "Reflection & Data"
        Meta["FLECS_META<br/>src/addons/meta/"]
        Units["FLECS_UNITS<br/>src/addons/units.c"]
        JSON["FLECS_JSON<br/>src/addons/json/"]
    end
    
    subgraph "Monitoring"
        Stats["FLECS_STATS<br/>src/addons/stats/"]
        Metrics["FLECS_METRICS<br/>src/addons/metrics.c"]
        Alerts["FLECS_ALERTS<br/>src/addons/alerts.c"]
    end
    
    System --> Pipeline
    Pipeline --> Timer
    Module --> Meta
    Meta --> Units
    Meta --> JSON
    Stats --> Metrics
    Metrics --> Alerts
    
    style Module stroke-dasharray: 5 5
```

Sources: [include/flecs/private/addon_defines.h:103-266](), [include/flecs/private/addons.h:1-193]()

## Build Configuration

Addons are conditionally compiled. By default, the standard distribution ([distr/flecs.c]()) includes all addons [project.json:7-9]().

### Customizing the Build

To exclude addons, you can use the `FLECS_NO_` prefix macros. If a required dependency is missing, the build will trigger an `#error` [include/flecs/private/addons.h:16-20]().

- **Amalgamation Options**: The `project.json` defines a `flecs_no_addons` target which disables 32+ optional features to minimize binary size [project.json:10-46]().
- **Dependency Resolution**: If you enable a high-level addon like `FLECS_STATS`, the system ensures `FLECS_MODULE`, `FLECS_PIPELINE`, and `FLECS_TIMER` are also defined [include/flecs/private/addon_defines.h:151-161]().

Sources: [project.json:10-46](), [include/flecs/private/addon_defines.h:11-101](), [include/flecs/private/addons.h:16-180]()

## Addon Categories

### Monitoring and Performance
The monitoring stack allows for real-time inspection of the ECS world.
- **Stats** (`FLECS_STATS`): Collects world and system performance data using the `FlecsStats` component [src/addons/stats/monitor.c:12]().
- **Metrics** (`FLECS_METRICS`): Provides gauges and counters for user-defined data, often used with `FLECS_UNITS` for dimensional analysis.
- **Alerts** (`FLECS_ALERTS`): Monitors queries for specific conditions and triggers notifications.

For details, see [Statistics and Metrics](#10.2).

Sources: [src/addons/stats/monitor.c:8-36](), [include/flecs/private/addon_defines.h:124-137]()

### Reflection and Serialization
These addons bridge the gap between C/C++ types and runtime data.
- **Meta** (`FLECS_META`): The foundation for type reflection, enabling other addons like JSON and Script to understand component layouts.
- **JSON** (`FLECS_JSON`): Provides functions to serialize entities and worlds to JSON strings.
- **Units** (`FLECS_UNITS`): Allows annotating components with physical units (e.g., Meters, Seconds) [src/addons/units.c:1-14]().

For details, see [Units](#10.1) and [Meta and Serialization](#page:9).

Sources: [include/flecs/private/addon_defines.h:178-215](), [src/addons/units.c:8-14]()

### Organization and Logic
- **Modules** (`FLECS_MODULE`): Allows grouping entities, components, and systems into namespaces [include/flecs/private/addons.h:174-179]().
- **Systems & Pipeline** (`FLECS_SYSTEM`, `FLECS_PIPELINE`): The standard way to execute logic across archetypes.

For details, see [Modules](#10.3) and [Systems and Pipeline](#page:5).

Sources: [include/flecs/private/addon_defines.h:217-240](), [include/flecs/private/addons.h:71-83]()

## Addon Initialization Flow

Addons typically register their own components and systems during the world initialization or via an explicit import function.

```mermaid
graph LR
    WorldInit["ecs_init()<br/>src/world.c"] --> Bootstrap["flecs_bootstrap()<br/>src/bootstrap.c"]
    Bootstrap --> AddonCheck["Check FLECS_... Macros<br/>include/flecs/private/addons.h"]
    
    subgraph "Addon Initialization"
        StatsInit["flecs_stats_api_import()<br/>src/addons/stats/monitor.c:250"]
        MetaInit["flecs_meta_init()<br/>src/addons/meta/meta.c"]
        UnitsInit["FlecsUnitsImport()<br/>src/addons/units.c"]
    end
    
    AddonCheck --> StatsInit
    AddonCheck --> MetaInit
    MetaInit --> UnitsInit
```

Sources: [src/addons/stats/monitor.c:250-265](), [include/flecs/private/addons.h:1-193](), [include/flecs/private/addon_defines.h:202-209]()

---

# Page: Units

# Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/mixins/units/decl.hpp
- include/flecs/addons/cpp/mixins/units/impl.hpp
- include/flecs/addons/units.h
- src/addons/meta/type_support/array_ts.c
- src/addons/meta/type_support/enum_ts.c
- src/addons/meta/type_support/opaque_ts.c
- src/addons/meta/type_support/primitive_ts.c
- src/addons/meta/type_support/struct_ts.c
- src/addons/meta/type_support/units_ts.c
- src/addons/units.c
- test/meta/src/StructTypes.c

</details>



The Units addon provides standardized unit annotations for component types in Flecs. It enables applications to associate physical units (meters, seconds, kilograms, etc.) with component members, improving introspection capabilities and enabling tools like the Flecs Explorer to display and validate values with correct units. The addon is built on top of the Meta reflection system and must be explicitly imported to use.

For general information about component reflection and serialization, see [Meta Reflection](#9.1). For using units in the Flecs Script DSL, see [Flecs Script](#8).

## Core Concepts

The Units addon is structured around three hierarchical entity types: **prefixes**, **quantities**, and **units**.

### Unit Prefixes

Prefixes modify the magnitude of base units using multiplication factors and power exponents. Flecs provides both SI metric prefixes (Kilo, Mega, Giga) and binary prefixes (Kibi, Mebi, Gibi). Each prefix entity contains an `EcsUnitPrefix` component that stores:
- `symbol`: Short text representation (e.g., "k" for Kilo) [src/addons/meta/type_support/units_ts.c:47-52]()
- `translation.factor`: Numeric base (10 for SI, 1024 for binary) [src/addons/units.c:27-31]()
- `translation.power`: Exponent applied to the factor [src/addons/units.c:27-31]()

### Quantities

Quantities represent categories of measurement (Length, Mass, Time, etc.). They serve as parent scopes for organizing related units and do not contain conversion information themselves. Examples include `EcsDuration`, `EcsLength`, `EcsMass`, and `EcsTemperature`.

### Units

Units represent specific measurement standards within a quantity. Each unit entity contains an `EcsUnit` component specifying:
- `quantity`: Parent quantity entity [src/addons/meta/type_support/units_ts.c:233-239]()
- `base`: Base unit for derived units [src/addons/meta/type_support/units_ts.c:78-83]()
- `over`: Denominator unit for rate/ratio units [src/addons/meta/type_support/units_ts.c:91-102]()
- `prefix`: Prefix entity for scaled units [src/addons/meta/type_support/units_ts.c:104-116]()
- `symbol`: Standard abbreviation [src/addons/meta/type_support/units_ts.c:75-76]()
- `translation`: Conversion factor to base unit [src/addons/meta/type_support/units_ts.c:81]()

**Sources:** [src/addons/units.c:1-868](), [include/flecs/addons/units.h:1-356](), [src/addons/meta/type_support/units_ts.c:1-240]()

## Architecture

```mermaid
graph TB
    subgraph "Flecs Core"
        World["ecs_world_t"]
        Entity["Entity System"]
    end
    
    subgraph "Meta Addon (Dependency)"
        MetaModule["FlecsMeta"]
        TypeInfo["EcsTypeSerializer"]
        Reflection["Type Reflection"]
    end
    
    subgraph "Units Addon"
        UnitsModule["FlecsUnits Module"]
        UnitPrefixes["EcsUnitPrefixes Scope"]
        Quantities["Quantity Entities"]
        Units["Unit Entities"]
    end
    
    subgraph "Components"
        EcsUnitPrefix["EcsUnitPrefix<br/>{symbol, translation}"]
        EcsUnit["EcsUnit<br/>{quantity, base, over, prefix, symbol}"]
        EcsPrimitive["EcsPrimitive<br/>{kind: F32/U32/etc}"]
    end
    
    World --> Entity
    Entity --> MetaModule
    MetaModule --> Reflection
    Reflection --> TypeInfo
    
    UnitsModule --> MetaModule
    UnitsModule --> UnitPrefixes
    UnitsModule --> Quantities
    Quantities --> Units
    
    UnitPrefixes --> EcsUnitPrefix
    Units --> EcsUnit
    Units --> EcsPrimitive
    Units --> Quantities
```

The Units addon builds upon the Meta reflection system, requiring `FLECS_META` to be enabled. During module initialization, `FlecsUnitsImport()` creates a hierarchy of entities representing the unit system. All unit entities are also registered as primitive types using `ecs_primitive_init()`, making them compatible with serialization and other reflection features.

**Sources:** [src/addons/units.c:10-15](), [include/flecs/addons/units.h:35-41](), [src/addons/units.c:181-184]()

## Unit Definition and Relationships

Units are defined through a compositional system where complex units derive from simpler base units through prefixes and relationships.

```mermaid
graph LR
    subgraph "Prefix Application"
        Meters["EcsMeters<br/>base unit"]
        KiloPrefix["EcsKilo<br/>factor=10, power=3"]
        KiloMeters["EcsKiloMeters<br/>base=EcsMeters<br/>prefix=EcsKilo"]
        
        Meters --> KiloMeters
        KiloPrefix --> KiloMeters
    end
    
    subgraph "Rate Units"
        Seconds["EcsSeconds"]
        MPS["EcsMetersPerSecond<br/>base=EcsMeters<br/>over=EcsSeconds"]
        
        Meters --> MPS
        Seconds --> MPS
    end
    
    subgraph "Derived Units"
        KMPH["EcsKiloMetersPerHour<br/>base=EcsKiloMeters<br/>over=EcsHours"]
        Hours["EcsHours"]
        
        KiloMeters --> KMPH
        Hours --> KMPH
    end
```

### Prefix-Based Units

Prefix-based units reference both a base unit and a prefix entity. The initialization code demonstrates this pattern:

[src/addons/units.c:423-431]()

The `ecs_unit_init()` function calls `flecs_unit_validate()`, which applies the prefix's translation to derive the magnitude. For `EcsKiloMeters`, this computes 10^3 meters = 1000 meters [src/addons/meta/type_support/units_ts.c:104-129]().

### Rate and Ratio Units

Units representing rates (speed, data rate) use the `over` field to specify a denominator unit:

[src/addons/units.c:482-490]()

This creates a unit representing meters/second without requiring explicit calculation of the ratio. The validation logic ensures that if an `over` unit is specified, a `base` unit must also be present [src/addons/meta/type_support/units_ts.c:91-96]().

### Custom Translation Factors

Some units require custom conversion factors that don't follow prefix patterns:

[src/addons/units.c:226-232]()

Minutes are defined as 60 seconds using an explicit translation factor rather than a prefix.

**Sources:** [src/addons/units.c:177-258](), [src/addons/units.c:364-452](), [src/addons/meta/type_support/units_ts.c:70-190]()

## Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Import as "FlecsUnitsImport"
    participant Meta as "FlecsMeta"
    participant Scope as "Scope Management"
    participant Init as "Unit Initializers"
    
    App->>Import: "ECS_IMPORT(world, FlecsUnits)"
    Import->>Meta: "ECS_IMPORT(world, FlecsMeta)"
    Note over Meta: Meta addon must be available
    
    Import->>Scope: "ecs_entity(EcsUnitPrefixes)"
    Import->>Scope: "ecs_set_scope(world, EcsUnitPrefixes)"
    
    loop For each prefix
        Import->>Init: "ecs_unit_prefix_init(Yocto/Zepto/...)"
        Init-->>Import: "Prefix entity with translation"
    end
    
    Import->>Scope: "ecs_quantity_init(EcsDuration/EcsMass/...)"
    Import->>Scope: "ecs_set_scope(world, EcsDuration)"
    
    loop For each unit in quantity
        Import->>Init: "ecs_unit_init(EcsSeconds/...)"
        Init-->>Import: "Unit entity"
        Import->>Init: "ecs_primitive_init(entity, F32/U32)"
        Init-->>Import: "Reflection metadata added"
    end
    
    Import->>Scope: "ecs_set_scope(world, prev_scope)"
```

The module initialization follows a strict sequence:
1. Import `FlecsMeta` dependency [src/addons/units.c:14]()
2. Create `EcsUnitPrefixes` scope and populate all prefix entities [src/addons/units.c:18-25]()
3. For each quantity (Duration, Mass, Length, etc.):
   - Create quantity entity [src/addons/units.c:173-174]()
   - Set as current scope [src/addons/units.c:175]()
   - Create all units within that quantity [src/addons/units.c:177-180]()
   - Register each unit as a primitive type for reflection [src/addons/units.c:181-184]()

This creates a hierarchical entity structure visible in the Flecs Explorer and accessible through entity path queries.

**Sources:** [src/addons/units.c:10-169]()

## API Usage

### C API

The C API requires explicit module import and uses entity handles to reference units:

```c
// Import the Units module
ECS_IMPORT(world, FlecsUnits);

// Units are now available as entity handles
ecs_entity_t meters = EcsMeters;
ecs_entity_t kilograms = EcsKiloGrams;
ecs_entity_t seconds = EcsSeconds;
```

All unit entities are declared as `extern ecs_entity_t` variables in [include/flecs/addons/units.h:58-331](). Components can be annotated with units using the Meta reflection API via `ecs_member_t` [src/addons/meta/type_support/struct_ts.c:42-60]().

### C++ API

The C++ API provides type-safe wrappers organized in namespaces:

```cpp
// Import via template
world.import<flecs::units>();

// Access units through nested namespaces
auto meters = world.entity<flecs::units::length::Meters>();
auto kg = world.entity<flecs::units::mass::KiloGrams>();
auto mps = world.entity<flecs::units::speed::MetersPerSecond>();
```

The C++ types are bridged to C entities during module initialization as shown in [include/flecs/addons/cpp/mixins/units/impl.hpp:10-218](). Each C++ type corresponds to a specific entity path in the units hierarchy.

### Conditional Compilation

The Units addon is wrapped in `#ifdef FLECS_UNITS` [include/flecs/addons/units.h:25](). It can be disabled by not defining this macro during build or using standard Flecs build options.

**Sources:** [include/flecs/addons/units.h:7-23](), [include/flecs/addons/cpp/mixins/units/impl.hpp:10-18](), [include/flecs/addons/cpp/mixins/units/decl.hpp:8-11]()

## Built-in Units

The Units addon provides comprehensive coverage of standard SI units, binary data units, and domain-specific measurements.

### Unit Prefixes

| Category | Prefixes | Factor Base | Range |
|----------|----------|-------------|--------|
| **SI Metric** | Yocto, Zepto, Atto, Femto, Pico, Nano, Micro, Milli, Centi, Deci, Deca, Hecto, Kilo, Mega, Giga, Tera, Peta, Exa, Zetta, Yotta | 10 | 10^-24 to 10^24 |
| **Binary (IEC)** | Kibi, Mebi, Gibi, Tebi, Pebi, Exbi, Zebi, Yobi | 1024 | 1024^1 to 1024^8 |

### Physical Quantities

| Quantity | Units | Symbol Examples |
|----------|-------|-----------------|
| **Duration** | PicoSeconds, NanoSeconds, MicroSeconds, MilliSeconds, Seconds, Minutes, Hours, Days | ps, ns, μs, ms, s, min, h, d |
| **Length** | PicoMeters, NanoMeters, MicroMeters, MilliMeters, CentiMeters, Meters, KiloMeters, Miles, Pixels | pm, nm, μm, mm, cm, m, km, mi, px |
| **Mass** | Grams, KiloGrams | g, kg |
| **Speed** | MetersPerSecond, KiloMetersPerSecond, KiloMetersPerHour, MilesPerHour | m/s, km/s, km/h, mph |
| **Temperature** | Kelvin, Celsius, Fahrenheit | K, °C, F |
| **Pressure** | Pascal, Bar | Pa, bar |
| **Force** | Newton | N |

### Digital Data

| Quantity | Units | Symbol Examples |
|----------|-------|-----------------|
| **Data** | Bits, KiloBits, MegaBits, GigaBits, Bytes, KiloBytes, MegaBytes, GigaBytes, KibiBytes, MebiBytes, GibiBytes | bit, Kb, Mb, Gb, B, KB, MB, GB, KiB, MiB, GiB |
| **DataRate** | BitsPerSecond, KiloBitsPerSecond, MegaBitsPerSecond, GigaBitsPerSecond, BytesPerSecond, KiloBytesPerSecond, MegaBytesPerSecond, GigaBytesPerSecond | bit/s, Kb/s, Mb/s, Gb/s, B/s, KB/s, MB/s, GB/s |

The complete list of entities is defined in [src/addons/units.c:23-868]() and declared in [include/flecs/addons/units.h:50-331]().

**Sources:** [src/addons/units.c:23-868](), [include/flecs/addons/units.h:50-331]()

## Integration with Meta and Serialization

Units integrate seamlessly with Flecs' reflection infrastructure through the `EcsUnit` and `EcsQuantity` components.

```mermaid
graph TB
    Component["Component Type<br/>struct Position { float x, y, z; }"]
    MetaDesc["ecs_struct_init<br/>describe members"]
    MemberUnit["ecs_member_t<br/>{name='x', type=f32, unit=EcsMeters}"]
    
    TypeSerializer["EcsTypeSerializer<br/>serialization ops"]
    JSONOutput["JSON Serialization<br/>{x: '10.5m', y: '20.0m', z: '5.5m'}"]
    Explorer["Flecs Explorer<br/>displays with units"]
    
    Component --> MetaDesc
    MetaDesc --> MemberUnit
    MemberUnit --> TypeSerializer
    MemberUnit --> Explorer
    TypeSerializer --> JSONOutput
    
    EcsMeters["EcsMeters Entity<br/>symbol='m'"] --> MemberUnit
```

### Unit Assignment in Reflection

When registering component types with the Meta addon, member fields can reference unit entities. The `flecs_add_member_to_struct` function validates that the provided unit entity actually has the `EcsUnit` component [src/addons/meta/type_support/struct_ts.c:101-107](). If a member's type itself is a unit, the system automatically assigns that unit to the member [src/addons/meta/type_support/struct_ts.c:115-123]().

### Type Registration with Primitives

All unit entities are registered as primitive types during initialization. For example, `EcsSeconds` is initialized as an `EcsF32` primitive [src/addons/units.c:181-184](). This dual registration enables units to function both as metadata annotations and as standalone reflection types. The `EcsQuantity` relationship is used to group units by their physical dimension [src/addons/meta/type_support/units_ts.c:204-219]().

**Sources:** [src/addons/units.c:177-258](), [src/addons/meta/type_support/struct_ts.c:62-130](), [src/addons/meta/type_support/units_ts.c:204-240]()

---

# Page: Statistics and Metrics

# Statistics and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/alerts.h
- include/flecs/addons/cpp/mixins/alerts/builder_i.hpp
- include/flecs/addons/cpp/mixins/metrics/impl.hpp
- include/flecs/addons/metrics.h
- include/flecs/addons/stats.h
- include/flecs/private/addon_defines.h
- src/addons/alerts.c
- src/addons/constraint_traits/constraint_traits.h
- src/addons/metrics.c
- src/addons/stats/memory.c
- src/addons/stats/monitor.c
- test/addons/src/Alerts.c
- test/addons/src/Metrics.c

</details>



This page documents the statistics collection, metrics, and alert systems in Flecs. These addons provide observability and monitoring capabilities for ECS worlds, allowing applications to track performance, resource usage, and application-specific metrics, and to trigger alerts based on defined conditions.

**Related pages:**
- For pipeline execution and system scheduling, see [5. Systems and Pipeline]().
- For REST API endpoints that expose statistics, see [9.3. REST API]().
- For module system concepts, see [10.3. Modules]().

**Scope:**
- **Statistics Collection**: Built-in statistics about world state, memory, and pipeline execution.
- **Metrics System**: Custom metrics (gauges and counters) tracking application-specific data.
- **Alert System**: Condition monitoring and notification based on queries and metric thresholds.
- **Monitor System**: Time-series data tracking (seconds, minutes, hours, days, weeks).

---

## Statistics Collection System

The statistics addon provides high-resolution tracking for the world, systems, and pipelines. When imported as a module, it tracks data points for multiple time tiers (frame, second, minute, hour, day, and week) with 60 samples per window [include/flecs/addons/stats.h:5-13]().

### World Statistics
World statistics are stored in `ecs_world_stats_t` and track the overall state of the ECS world [include/flecs/addons/stats.h:63-63]().

| Statistic Category | Data Entity | Description |
|-------------------|-------------|-------------|
| **Entities** | `entities.count` | Total number of entities in the world [include/flecs/addons/stats.h:68-68](). |
| **Components** | `components.tag_count` | Number of tag IDs (IDs without data) [include/flecs/addons/stats.h:74-74](). |
| **Tables** | `tables.count` | Number of tables in the world [include/flecs/addons/stats.h:84-84](). |
| **Queries** | `queries.system_count` | Total number of systems registered [include/flecs/addons/stats.h:94-94](). |
| **Performance** | `performance.fps` | Current frames per second [include/flecs/addons/stats.h:132-132](). |

### Memory Statistics
Flecs provides granular memory tracking, categorized by subsystem. The `ecs_entity_memory_get` function populates `ecs_entities_memory_t` with data regarding the entity index and name storage [src/addons/stats/memory.c:180-186]().

- **Entity Index**: Tracks bytes used by the dense and page arrays [src/addons/stats/memory.c:191-194]().
- **Component Records**: Tracks memory used by the table cache and component-to-table mappings [src/addons/stats/memory.c:226-235]().
- **Allocator Stats**: Monitors block, stack, and OS allocation counts [include/flecs/addons/stats.h:136-150]().

### Pipeline and System Statistics
The `ecs_pipeline_stats_t` structure tracks the performance of the active pipeline [include/flecs/addons/stats.h:207-207]().
- **System Time**: Total time spent executing systems in a frame [include/flecs/addons/stats.h:216-216]().
- **Merge Time**: Time spent merging commands from stages [include/flecs/addons/stats.h:217-217]().

---

## Metrics System

The metrics system enables the creation of custom application-specific metrics. Metrics are implemented as entities with the `EcsMetric` tag [include/flecs/addons/metrics.h:42-42]().

### Metric Kinds
Flecs supports several metric kinds defined in `ecs_metric_desc_t` [include/flecs/addons/metrics.h:76-76]():

| Kind | Code Symbol | Description |
|------|-------------|-------------|
| **Gauge** | `EcsGauge` | Represents a value at a specific point in time (e.g., Velocity) [include/flecs/addons/metrics.h:54-54](). |
| **Counter** | `EcsCounter` | A monotonically increasing value (e.g., MilesDriven) [include/flecs/addons/metrics.h:45-45](). |
| **Increment** | `EcsCounterIncrement` | Increments the metric by `member_value * delta_time` [include/flecs/addons/metrics.h:48-48](). |
| **ID Counter** | `EcsCounterId` | Counts the number of entities that possess a specific ID [include/flecs/addons/metrics.h:51-51](). |

### Metric Implementation Logic
Metrics use observers to manage instances. For example, a member metric creates an `EcsMetricMemberInstance` for every entity matching the component [src/addons/metrics.c:91-95]().

```mermaid
flowchart TD
    MetricInit["ecs_metric_init()"] --> MetricEntity["Metric Entity (EcsMetric)"]
    MetricEntity --> Obs["flecs_metrics_on_member_metric"]
    Obs -->|Match Entity| Inst["Metric Instance Entity"]
    Inst --> Val["EcsMetricValue"]
    Inst --> Src["EcsMetricSource"]

    subgraph Components
        Val["EcsMetricValue (double)"]
        Src["EcsMetricSource (ecs_entity_t)"]
    end
```
**Metric Entity Space Mapping**
Sources: [include/flecs/addons/metrics.h:57-73](), [src/addons/metrics.c:154-175]()

---

## Alert System

Alerts monitor queries and trigger when entities match the specified criteria. Alerts are created using `ecs_alert_init` [include/flecs/addons/alerts.h:161-164]().

### Alert Components
- **`EcsAlert`**: The base component for an alert definition [include/flecs/addons/alerts.h:39-39]().
- **`EcsAlertInstance`**: Added to an entity when an alert is triggered, containing the `message` [include/flecs/addons/alerts.h:51-53]().
- **`EcsAlertsActive`**: Added to the source entity to track the count of info, warning, and error alerts [include/flecs/addons/alerts.h:56-61]().

### Severity and Filtering
Alerts support four severity levels: `EcsAlertInfo`, `EcsAlertWarning`, `EcsAlertError`, and `EcsAlertCritical` [include/flecs/addons/alerts.h:45-48](). Severity filters can dynamically adjust the severity based on whether an entity has a specific component [include/flecs/addons/alerts.h:69-75]().

### Member Range Monitoring
Alerts can monitor if a component member is out of range by referencing an `EcsMemberRanges` component [src/addons/alerts.c:183-187](). The evaluation logic converts the member value to a double and compares it against the error/warning bounds [src/addons/alerts.c:190-224]().

```mermaid
flowchart LR
    Alert["EcsAlert Entity"] --> Query["ecs_query_t"]
    Query -->|Match| Instance["Alert Instance"]
    Instance --> Msg["EcsAlertInstance.message"]
    
    Source["Source Entity"] -->|Has| Active["EcsAlertsActive"]
    Active -->|Tracks| Instance
    
    subgraph Severity
        Info["EcsAlertInfo"]
        Warn["EcsAlertWarning"]
        Err["EcsAlertError"]
    end
```
**Alert System Flow**
Sources: [include/flecs/addons/alerts.h:39-61](), [src/addons/alerts.c:105-128]()

---

## The Monitor System

The monitor system aggregates statistics over time. It uses a set of built-in periods: `EcsPeriod1s`, `EcsPeriod1m`, `EcsPeriod1h`, `EcsPeriod1d`, and `EcsPeriod1w` [src/addons/stats/monitor.c:14-18]().

### Data Flow
1. **`MonitorStats`**: The primary system that collects raw data from the world and stores it in the `EcsStatsHeader` [src/addons/stats/monitor.c:37-45]().
2. **Reduction**: The `ReduceStats` system combines data points within the same interval [src/addons/stats/monitor.c:130-135]().
3. **Aggregation**: The `AggregateStats` system moves data from higher-resolution tiers (e.g., seconds) to lower-resolution tiers (e.g., minutes) [src/addons/stats/monitor.c:156-162]().

### Metric Storage
Metrics use a windowed storage model defined by `ecs_gauge_t` and `ecs_counter_t` [include/flecs/addons/stats.h:44-54]().
- **Gauges**: Store `avg`, `min`, and `max` values for the window [include/flecs/addons/stats.h:45-47]().
- **Counters**: Store the monotonically increasing `value` and a `rate` (gauge) [include/flecs/addons/stats.h:51-54]().

Sources: [include/flecs/addons/stats.h:40-60](), [src/addons/stats/monitor.c:37-226]()

---

# Page: Modules

# Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/mixins/doc/decl.hpp
- include/flecs/addons/cpp/mixins/doc/entity_builder.inl
- include/flecs/addons/cpp/mixins/doc/entity_view.inl
- include/flecs/addons/cpp/mixins/doc/impl.hpp
- include/flecs/addons/cpp/mixins/json/entity_view.inl
- include/flecs/addons/cpp/mixins/module/impl.hpp
- include/flecs/addons/cpp/mixins/rest/decl.hpp
- include/flecs/addons/cpp/mixins/rest/impl.hpp
- include/flecs/addons/doc.h
- include/flecs/addons/log.h
- src/addons/doc.c
- src/addons/log.c
- src/addons/module.c
- test/addons/src/Modules.c
- test/cpp/src/Module.cpp
- test/custom_builds/cpp/doc/src/main.cpp

</details>



Modules are a mechanism for organizing and packaging ECS code into reusable, self-contained units. A module encapsulates related components, tags, systems, and other entities, providing namespace isolation and dependency management. Modules enable large codebases to be split into logical functional areas that can be easily shared across projects.

For information about the pipeline system that schedules module systems, see [5.2]().

## Module Architecture

The module system provides two primary capabilities: **namespace isolation** and **import registration**. When a module is imported into a world, it creates a namespace scope for all module contents and executes an initialization function that registers the module's components, systems, and other entities with the world.

### Module Logic Flow

```mermaid
graph TB
    subgraph "Module Definition"
        ModuleHeader["Module Header<br/>(declarations)"]
        ModuleImpl["Module Implementation<br/>(import function)"]
    end
    
    subgraph "Module Contents"
        Components["Components<br/>ECS_COMPONENT_DEFINE"]
        Tags["Tags<br/>ECS_TAG_DEFINE"]
        Systems["Systems<br/>ECS_SYSTEM_DEFINE"]
        Entities["Entities<br/>ecs_entity_init"]
    end
    
    subgraph "Application"
        World["ecs_world_t"]
        Import["ecs_import()"]
    end
    
    ModuleHeader -->|"extern declarations"| ModuleImpl
    ModuleImpl --> Components
    ModuleImpl --> Tags
    ModuleImpl --> Systems
    ModuleImpl --> Entities
    
    Import -->|"calls module(world)"| ModuleImpl
    World -->|"provides context"| Import
    
    Components -.->|"registered in"| World
    Tags -.->|"registered in"| World
    Systems -.->|"registered in"| World
    Entities -.->|"created in"| World
```

**Module Definition Flow**

Sources: [src/addons/module.c:33-65](), [include/flecs/addons/cpp/mixins/module/impl.hpp:12-46]()

### Module Components

A module consists of these elements:

| Component | Purpose | C API Symbol | C++ Equivalent |
|-----------|---------|---------|----------------|
| Header declarations | Forward-declare module contents | `ECS_COMPONENT_DECLARE` | Class forward declarations |
| Import function | Initialize and register contents | `ecs_import()` | `world::import<T>()` |
| Module definition | Mark entity as module | `ECS_MODULE()` | `world::module<T>()` |
| Content definitions | Register components/systems | `ECS_COMPONENT_DEFINE` | `world::component<T>()` |

Sources: [src/addons/module.c:189-230](), [include/flecs/addons/cpp/mixins/module/impl.hpp:84-112]()

## Creating Modules

### C API Module Structure

In C, modules require explicit declaration and definition macros. The module structure follows a header/implementation pattern. The function `ecs_import` handles the logic of ensuring a module is only loaded once [src/addons/module.c:48-56]().

**Module Implementation (vehicles.c)**
```c
void VehiclesImport(ecs_world_t *world) {
    // Define the module - creates namespace entity
    ECS_MODULE(world, Vehicles);
    
    // Define and assign components to module
    ECS_COMPONENT_DEFINE(world, Car);
    
    // Define systems
    ECS_SYSTEM_DEFINE(world, Move, EcsOnUpdate, Car);
}
```

Sources: [src/addons/module.c:33-68](), [test/addons/src/Modules.c:49-78]()

### C++ API Module Structure

In C++, modules are implemented as classes where the constructor serves as the import function. The C++ implementation uses `world::emplace<T>` to instantiate the module as a singleton component [include/flecs/addons/cpp/mixins/module/impl.hpp:33]().

**Module Definition**
```cpp
class vehicles {
public:
    vehicles(flecs::world& world) {
        // Creates the module entity and sets scope
        world.module<vehicles>();
        
        world.component<Car>();
        world.system<Car>("Move").each([](Car& c) { /* ... */ });
    }
};
```

Sources: [include/flecs/addons/cpp/mixins/module/impl.hpp:12-46](), [test/cpp/src/Module.cpp:14-21]()

## Module Namespace and Scoping

Module contents are stored in a hierarchical namespace using the `ChildOf` relationship. The function `flecs_module_path_from_c` converts C-style PascalCase names into snake_case paths [src/addons/module.c:12-31]().

```mermaid
graph TD
    Root["Root Scope"]
    VehiclesModule["vehicles namespace<br/>(EcsModule tag)"]
    Car["Car component"]
    MoveSystem["Move system"]
    
    Root -->|"ChildOf"| VehiclesModule
    VehiclesModule -->|"ChildOf"| Car
    VehiclesModule -->|"ChildOf"| MoveSystem
    
    VehiclesModule -.->|"has EcsModule tag"| ModuleTag["EcsModule"]
    
    Lookup["ecs_lookup(world, 'vehicles.Car')"]
    Lookup -.->|"resolves to"| Car
```

**Module Scoping Hierarchy**

Sources: [src/addons/module.c:213](), [src/addons/module.c:45-46](), [test/addons/src/Modules.c:134-144]()

### Name Resolution

| Language | Declaration Format | Stored Format | Example |
|----------|-------------------|---------------|---------|
| C | `SimpleModule` | `simple.module` | `SimpleModule` → `simple.module` |
| C++ | `ns::SimpleModule` | `ns::SimpleModule` | `ns::SimpleModule` → `::ns::SimpleModule` |

Sources: [src/addons/module.c:12-31](), [test/cpp/src/Module.cpp:127-138]()

## Module Import Mechanism

The `ecs_import` function performs the following steps:
1. Converts the C name to a path [src/addons/module.c:45]().
2. Checks if the entity already exists via `ecs_lookup` [src/addons/module.c:46]().
3. If not found, sets the scope to 0 (root) and calls the module function [src/addons/module.c:52]().
4. Restores the previous scope [src/addons/module.c:62]().

In C++, `do_import` additionally marks the module component as `flecs::Sparse` to ensure it never moves in memory, facilitating safe destructor usage [include/flecs/addons/cpp/mixins/module/impl.hpp:26]().

Sources: [src/addons/module.c:33-68](), [include/flecs/addons/cpp/mixins/module/impl.hpp:12-46]()

## Dynamic Library Loading

Flecs supports loading modules from shared libraries (.so, .dll) using `ecs_import_from_library` [src/addons/module.c:81](). This requires the OS API to be populated with `dlopen`, `dlclose`, and `dlproc` callbacks [src/addons/module.c:91-96]().

The function automatically searches for an entry point named `<ModuleName>Import` if no specific function name is provided [src/addons/module.c:101-128]().

Sources: [src/addons/module.c:81-187]()

## Doc Addon

The `doc` addon provides a standardized way to attach metadata to entities (components, systems, or modules) for tooling and documentation.

### Data Model

Documentation is stored using the `EcsDocDescription` component in pairs with specific tags:

| Kind | Function | Description |
|------|----------|-------------|
| `EcsName` | `ecs_doc_set_name` | Human-readable name (non-unique) |
| `EcsDocBrief` | `ecs_doc_set_brief` | Short description |
| `EcsDocDetail` | `ecs_doc_set_detail` | Long-form description |
| `EcsDocLink` | `ecs_doc_set_link` | URL to external docs |
| `EcsDocColor` | `ecs_doc_set_color` | UI hint color |

Sources: [include/flecs/addons/doc.h:32-69](), [src/addons/doc.c:49-87]()

### Implementation Details

Documentation strings are managed via lifecycle hooks (copy/move/dtor) to handle string memory within the `EcsDocDescription` struct [src/addons/doc.c:10-23](). The component is also marked with `EcsDontInherit` to prevent documentation from leaking to instances in prefabs [src/addons/doc.c:197]().

Sources: [src/addons/doc.c:167-201](), [include/flecs/addons/cpp/mixins/doc/impl.hpp:19-81]()

## Logging Addon

The `log` addon manages internal tracing and error reporting. It allows capturing logs into a buffer via `ecs_log_start_capture` and `ecs_log_stop_capture` [src/addons/log.c:91-119]().

### Log Levels
- **Debug/Trace**: Detailed internal state (can be disabled in release) [include/flecs/addons/log.h:12-19]().
- **Warning/Error**: Operational issues [src/addons/log.c:104]().
- **Fatal**: Critical failures that trigger `ecs_abort_` [include/flecs/addons/log.h:189-202]().

Sources: [src/addons/log.c:1-120](), [include/flecs/addons/log.h:1-252]()

---

# Page: Internal Architecture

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

# Page: Bootstrap Process

# Bootstrap Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- include/flecs.h
- src/addons/meta/definitions.c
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



## Purpose and Scope

The bootstrap process initializes Flecs' core entities and components before regular ECS operations can be used. This page documents how Flecs solves the circular dependency problem of storing components as entities, the initialization sequence, and the special handling required for builtin types.

For information about the world creation API, see [World Management](#2.1). For details on entity creation after bootstrap completes, see [Entities and Components](#2.2). For storage layer implementation details, see [Storage Implementation](#11.2).

Sources: [src/bootstrap.c:1-17]()

## The Circular Dependency Problem

Flecs stores components as entities in the ECS storage itself. Each component entity has an `EcsComponent` component that stores metadata like size and alignment. This creates a circular dependency:

- To store a component, you need a table with `EcsComponent`.
- To create a table with `EcsComponent`, you need `EcsComponent` to already exist.
- But `EcsComponent` is itself a component that needs to be stored.

The bootstrap process solves this by using low-level APIs to manually construct the initial data structures before the regular entity/component API is available.

Sources: [src/bootstrap.c:5-12]()

## Bootstrap Sequence Overview

The initialization sequence follows a precise order to ensure that fundamental storage structures exist before entities are placed within them.

### Sequence Diagram: World Initialization

```mermaid
sequenceDiagram
    participant Init as "ecs_init()"
    participant Store as "flecs_init_store"
    participant Root as "Root Table"
    participant CompTable as "Component Table"
    participant Builtin as "Builtin Bootstrap"
    participant Hooks as "Lifecycle Hooks"
    participant Observers as "Trait Observers"

    Init->>Store: Initialize storage structures
    Store->>Store: flecs_entities_init()
    Store->>Store: flecs_sparse_init tables
    
    Init->>Root: Setup id record flags
    Root->>Root: Set ChildOf, Identifier flags
    Root->>Root: flecs_init_root_table()
    
    Init->>CompTable: flecs_bootstrap_component_table()
    CompTable->>CompTable: Create type [EcsComponent, (Identifier,Name), (Identifier,Symbol), (ChildOf,EcsFlecsCore)]
    
    Init->>Builtin: Bootstrap core components
    Builtin->>Builtin: flecs_bootstrap_builtin(EcsComponent)
    Builtin->>Builtin: flecs_bootstrap_builtin(EcsIdentifier)
    Builtin->>Builtin: flecs_bootstrap_builtin(EcsPoly)
    
    Init->>Hooks: Register lifecycle hooks
    Hooks->>Hooks: EcsIdentifier dtor/copy/move
    Hooks->>Hooks: EcsPoly dtor/copy/move
    
    Init->>Builtin: Bootstrap entities and tags
    Builtin->>Builtin: flecs_bootstrap_entity(EcsFlecs)
    Builtin->>Builtin: flecs_bootstrap_entity(EcsWorld)
    
    Init->>Observers: Register trait observers
    Observers->>Observers: flecs_register_trait for EcsSparse
    Observers->>Observers: flecs_register_symmetric for EcsSymmetric
```

Sources: [src/world.c:538-800](), [src/bootstrap.c:639-768]()

## Builtin Entity ID Allocation

Flecs reserves entity IDs in the low range for builtin components, tags, and entities. Core component IDs are defined as small integers, while others are offset from `FLECS_HI_COMPONENT_ID` (default: 256).

| ID / Range | Purpose | Examples |
|----------|---------|----------|
| 1 | `EcsComponent` | Stores component metadata (size, alignment) |
| 2 | `EcsIdentifier` | Stores entity names and symbols |
| 3 | `EcsPoly` | Stores polymorphic objects (Queries, Systems) |
| 4 | `EcsParent` | Used for hierarchy tracking |
| FLECS_HI_COMPONENT_ID + 0-2 | Poly targets | `EcsQuery`, `EcsObserver`, `EcsSystem` |
| FLECS_HI_COMPONENT_ID + 14-17 | Query markers | `EcsWildcard`, `EcsAny`, `EcsThis`, `EcsVariable` |
| FLECS_HI_COMPONENT_ID + 18-29 | Traits | `EcsTransitive`, `EcsReflexive`, `EcsInheritable`, `EcsExclusive` |
| FLECS_HI_COMPONENT_ID + 30-32 | Relationships | `EcsChildOf`, `EcsIsA`, `EcsDependsOn` |
| FLECS_HI_COMPONENT_ID + 36-42 | Events | `EcsOnAdd`, `EcsOnRemove`, `EcsOnSet`, `EcsOnDelete` |

Sources: [src/world.c:10-188](), [include/flecs.h:34-36]()

## Component Table Manual Construction

### Table Structure

The component table is the first table created during bootstrap. It stores all component entities and must be manually constructed because regular table creation requires components to already exist.

```mermaid
graph TB
    subgraph "flecs_bootstrap_component_table"
        SetFlags["Set component record flags<br/>world->cr_childof_wildcard<br/>world->cr_identifier_name"]
        
        InitRoot["flecs_init_root_table<br/>Create empty root table"]
        
        DefineType["Define table type<br/>[EcsComponent,<br/>(Identifier, Name),<br/>(Identifier, Symbol),<br/>(ChildOf, EcsFlecsCore)]"]
        
        CreateTable["flecs_table_find_or_create<br/>Create table with type"]
        
        PreAlloc["Pre-allocate storage<br/>ecs_vec_init_t for<br/>EcsFirstUserComponentId entities"]
        
        SetFlags --> InitRoot
        InitRoot --> DefineType
        DefineType --> CreateTable
        CreateTable --> PreAlloc
    end
```

The table type array contains specific IDs required for component metadata and identification:
1. `ecs_id(EcsComponent)` [src/world.c:16]()
2. `ecs_pair(EcsIdentifier, EcsName)` [src/world.c:69]()
3. `ecs_pair(EcsIdentifier, EcsSymbol)` [src/world.c:70]()
4. `ecs_pair(EcsChildOf, EcsFlecsCore)` [src/world.c:64,31]()

Sources: [src/bootstrap.c:696-768]()

### Pre-Allocation Strategy

The component table pre-allocates arrays sized for `EcsFirstUserComponentId` entities to avoid repeated reallocations during bootstrap. It directly initializes `ecs_vec_t` structures for the entity array and each column.

Sources: [src/bootstrap.c:734-766]()

## Builtin Component Bootstrap Process

### Bootstrap Functions

Each builtin component is registered via `flecs_bootstrap_builtin`. This function bypasses the high-level `ecs_add` API to avoid circular dependencies.

```mermaid
graph TB
    subgraph "flecs_bootstrap_builtin logic"
        Input["Input: ID, Symbol, Size, Alignment"]
        
        Ensure["flecs_entities_ensure<br/>Create entity record"]
        
        Append["flecs_table_append<br/>Add to component table"]
        
        SetData["Directly set EcsComponent data<br/>(Size, Alignment)"]
        
        SetIdent["Directly set EcsIdentifier data<br/>(Name, Symbol)"]
        
        Input --> Ensure
        Ensure --> Append
        Append --> SetData
        SetData --> SetIdent
    end
```

Sources: [src/bootstrap.c:639-687]()

### Bootstrap Make Alive

Before components are bootstrapped, entities must be made alive in the root table using `flecs_bootstrap_make_alive`. This ensures the entity exists in the entity index before it is moved to the component table.

Sources: [src/bootstrap.c:772-795]()

## Lifecycle Hooks Registration

After core components are bootstrapped, lifecycle hooks are registered for types requiring special memory management.

### EcsIdentifier Hooks

The `EcsIdentifier` component stores strings and requires proper cleanup to prevent leaks.
- **Destructor**: Frees the string value using `ecs_os_strset` [src/bootstrap.c:22-24]().
- **Copy**: Duplicates the string to the destination [src/bootstrap.c:26-32]().
- **Move**: Transfers ownership of the string and nulls the source [src/bootstrap.c:34-47]().

### EcsPoly Hooks

The `EcsPoly` component stores pointers to internal objects like Queries or Systems.
- **Destructor**: Calls the internal polymorphic destructor [src/bootstrap.c:69-75]().
- **Move**: Transfers the polymorphic pointer [src/bootstrap.c:58-67]().
- **Copy**: Explicitly forbidden; throws `ECS_INVALID_OPERATION` [src/bootstrap.c:52-56]().

## Trait Observer System

Flecs uses observers to automatically configure component records when trait tags (like `EcsSparse` or `EcsSymmetric`) are added to component entities.

### Trait Application Flow

1. **Trigger**: An observer reacts to `EcsOnAdd` for a trait on a component entity [src/bootstrap.c:192]().
2. **Flag Setting**: `flecs_set_id_flag` is called to update the `ecs_component_record_t` [src/bootstrap.c:119-145]().
3. **Initialization**: If the flag is `EcsIdSparse`, `flecs_component_init_sparse` is called [src/bootstrap.c:130]().
4. **Validation**: `flecs_assert_relation_unused` ensures the trait isn't changed if the component is already in use by tables [src/bootstrap.c:80-117]().

Sources: [src/bootstrap.c:119-238]()

## Entity Bootstrap Process

Non-component builtin entities (scopes, tags, relationships, events) are registered using `flecs_bootstrap_entity`. Unlike component bootstrap, this function can use `ecs_add_pair` because the core components already exist.

Sources: [src/bootstrap.c:798-902]()

## Root Table

The root table is a special empty table (type count 0) that serves as the initial location for newly created entities.

```mermaid
graph TB
    NewEntity["ecs_new_id()<br/>Allocate ID"]
    
    InitRecord["flecs_entities_ensure<br/>Create record"]
    
    AssignRoot["record->table = &world->store.root<br/>record->row = root->count"]
    
    Append["Append ID to root entities array"]
    
    NewEntity --> InitRecord
    InitRecord --> AssignRoot
    AssignRoot --> Append
```

Sources: [src/bootstrap.c:772-795](), [src/entity.c:65-92]()

## Post-Bootstrap World State

After `flecs_bootstrap` completes, the world is in a fully operational state where:
- Core relationships like `EcsChildOf` and `EcsIsA` are functional [src/world.c:64-65]().
- Name lookups work via the `EcsName` index [src/bootstrap.c:678]().
- Component metadata is available for all builtin types [src/bootstrap.c:671]().
- The world is ready for user component registration and system creation.

Sources: [src/bootstrap.c:904-984]()

---

# Page: Storage Implementation

# Storage Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- src/observer.c
- src/storage/entity_index.c
- src/storage/entity_index.h
- src/storage/sparse_storage.c
- src/storage/table.c
- src/storage/table.h
- src/storage/table_cache.c
- src/storage/table_cache.h
- src/storage/table_graph.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/World.c
- test/core/src/main.c

</details>



This page documents the low-level storage mechanisms that underpin Flecs' archetype-based entity storage system. These mechanisms provide fast component lookups, efficient table caching, and optimized memory layouts.

For information about the high-level table storage and archetype model, see [Tables and Archetypes](#2.3). For bootstrap initialization of these structures, see [Bootstrap Process](#11.1). For the underlying data structures (vectors, maps, sparse sets), see [Data Structures](#11.3).

---

## Overview

Flecs employs several interconnected storage subsystems to achieve high performance:

- **Entity Index**: Paged storage for entity metadata and location tracking.
- **Component Index**: Two-tier indexing (array + hashmap) for fast component record lookup.
- **Component Records**: Per-component metadata and table caching.
- **Pair Records**: Extended metadata for relationship pairs with wildcard matching.
- **Sparse Storage**: Alternative storage for rarely-used components.
- **Table Record Caching**: Pre-computed mappings between components and tables.
- **Graph Edges**: Cached table transitions for add/remove operations.

```mermaid
graph TB
    subgraph "Entity Index (ecs_entity_index_t)"
        Pages["pages<br/>ecs_vec_t<br/>(ecs_entity_index_page_t)"]
        Dense["dense<br/>ecs_vec_t<br/>(recycled IDs)"]
    end

    subgraph "Component Index (id_index)"
        IdIndexLo["id_index_lo[1024]<br/>Fast array lookup"]
        IdIndexHi["id_index_hi<br/>Hashmap for high IDs"]
    end
    
    subgraph "Component Record (ecs_component_record_t)"
        CR["hdr.cr"]
        TableCache["table_cache<br/>List of tables with this component"]
        Flags["flags<br/>EcsIdSparse, EcsIdDontFragment, etc"]
        TypeInfo["type_info<br/>Size, alignment, hooks"]
        Sparse["sparse<br/>ecs_sparse_t for sparse storage"]
        Pair["pair<br/>ecs_pair_record_t for pairs"]
    end
    
    Pages -->|"index"| Record["ecs_record_t"]
    Record -->|"table"| Table["ecs_table_t"]
    IdIndexLo --> CR
    IdIndexHi --> CR
    CR --> TableCache
    CR --> Sparse
    CR --> Pair
```
Sources: [distr/flecs.c:208-222](), [distr/flecs.c:478-510](), [src/storage/entity_index.h:23-35]()

---

## Entity Index: Paged Storage

The Entity Index (`ecs_entity_index_t`) is the primary mechanism for locating an entity's data. It maps an `ecs_entity_t` ID to an `ecs_record_t`, which contains the entity's current table and row index.

### Paging Strategy
To avoid massive contiguous allocations, the index is split into pages of 4096 records (`FLECS_ENTITY_PAGE_SIZE`). This allows the index to grow incrementally.

```mermaid
graph LR
    EntityID["Entity ID<br/>(64-bit)"] --> Split["Split ID"]
    Split --> PageIdx["Page Index<br/>(ID >> 12)"]
    Split --> RecordIdx["Record Index<br/>(ID & 0xFFF)"]
    
    PageIdx --> PageArray["ecs_vec_t pages"]
    PageArray --> Page["ecs_entity_index_page_t"]
    Page --> Records["records[4096]"]
    RecordIdx --> Records
    Records --> Final["ecs_record_t"]
```

**Key Data Structures:**
- `ecs_record_t`: Stores `ecs_table_t*` and `int32_t row`. The row index uses the upper 24 bits for the row and lower 8 bits for flags [distr/flecs.c:208-210]().
- `ecs_entity_index_page_t`: A fixed-size array of records [distr/flecs.c:208-210]().

Sources: [distr/flecs.c:205-222](), [src/storage/entity_index.c:140-180]()

---

## Component Index: Two-Tier Lookup

The component index provides O(1) lookup of component records (`ecs_component_record_t`) by component ID. It uses a hybrid strategy to balance memory efficiency with access speed.

### Index Structure
The two-tier approach optimizes for the common case where most component IDs are small:

| Tier | ID Range | Storage | Access Time | Memory |
|------|----------|---------|-------------|---------|
| `id_index_lo` | 0 - 1023 | Array | O(1) direct | Fixed 8KB |
| `id_index_hi` | 1024+ | Hashmap | O(1) hash | Dynamic |

Sources: [distr/flecs.c:283-286](), [src/storage/component_index.c:120-142]()

---

## Component Records and Table Cache

Each `ecs_component_record_t` stores metadata and caching information for a specific component ID. The `table_cache` is a linked list of `ecs_table_record_t` objects, one for every table that contains this component.

### Table Record Caching
When a table is created, it is registered with the `id_record` (component record) of every ID in its type. This allows queries to instantly find all tables matching a specific component without scanning the entire world.

```mermaid
graph TB
    subgraph "ecs_component_record_t (Position)"
        Cache["table_cache"]
    end
    
    subgraph "ecs_table_record_t (Table A)"
        TRA["column: 0<br/>index: 0"]
    end
    
    subgraph "ecs_table_record_t (Table B)"
        TRB["column: 2<br/>index: 1"]
    end
    
    Cache --> TRA
    TRA -->|next| TRB
    TRA -->|"table"| TableA["Table [Position, Velocity]"]
    TRB -->|"table"| TableB["Table [Tag, Position]"]
```

**Implementation Details:**
- `ecs_table_record_t`: Contains the `column` index (where the data is stored) and the `index` (position in the archetype's sorted ID array) [src/storage/table_cache.h:40-60]().
- `flecs_table_cache_insert()`: Adds a table to a component's cache during table initialization [src/storage/table_cache.c:20-50]().

Sources: [src/storage/table_cache.h:1-64](), [src/storage/table.c:149-186]()

---

## Sparse Component Storage

Components marked with the `EcsSparse` trait are stored outside of archetype tables in a separate sparse set structure (`ecs_sparse_t`). This prevents table fragmentation for rarely-used components.

### Implementation
When `EcsIdSparse` is set on a component record, the world does not allocate a column for it in archetype tables. Instead, it uses `flecs_component_sparse_get` to retrieve data from a global sparse set indexed by entity ID.

```c
// src/storage/sparse_storage.c:10-25
void* flecs_component_sparse_get(
    const ecs_world_t *world,
    ecs_component_record_t *cr,
    ecs_table_t *table,
    ecs_entity_t entity)
{
    ecs_sparse_t *sparse = cr->sparse;
    return flecs_sparse_get(sparse, NULL, entity);
}
```

Sources: [src/storage/sparse_storage.c:1-166](), [src/storage/table.c:155-160]()

---

## Table Graph and Optimization

The table graph speeds up table transitions (adding/removing components). Instead of recalculating the destination archetype, Flecs follows pre-computed edges.

### Graph Edges
Each `ecs_table_t` has a `node` containing `add` and `remove` edges. Edges are stored in a two-tier structure: an array for IDs `< 256` (`FLECS_HI_COMPONENT_ID`) and a hashmap for higher IDs.

```mermaid
graph LR
    TableA["Table [A, B]"] -- "Add C" --> Edge["ecs_graph_edge_t"]
    Edge --> TableB["Table [A, B, C]"]
    
    subgraph "Edge Internals"
        EdgeID["id: C"]
        EdgeDiff["diff: +C"]
    end
```

**Key Functions:**
- `flecs_table_traverse_add()`: Finds or creates a destination table when adding an ID [src/storage/table_graph.c:694-750]().
- `flecs_table_traverse_remove()`: Finds or creates a destination table when removing an ID [src/storage/table_graph.c:752-810]().

Sources: [src/storage/table_graph.c:1-818](), [distr/flecs.c:641-669]()

---

## Dirty State Tracking

Flecs tracks "dirty" states for table columns to optimize systems and queries that only need to process changed data.

### Implementation
Each table maintains a `dirty_state` array, with one version number per column.
- When `ecs_set()` or `ecs_get_mut()` is called, the version for that column is incremented.
- Queries store the last observed version and can skip tables that haven't changed.

```c
// src/storage/table.c:2310-2325
void flecs_table_mark_dirty(
    ecs_table_t *table,
    ecs_id_t id)
{
    int32_t column = flecs_table_get_column(table, id);
    if (column != -1) {
        table->dirty_state[column] ++;
    }
}
```

Sources: [src/storage/table.c:2300-2350](), [src/storage/table.h:100-120]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/datastructures/block_allocator.h
- include/flecs/datastructures/hashmap.h
- include/flecs/datastructures/sparse.h
- include/flecs/datastructures/vec.h
- src/datastructures/block_allocator.c
- src/datastructures/hashmap.c
- src/datastructures/map.c
- src/datastructures/name_index.c
- src/datastructures/name_index.h
- src/datastructures/sparse.c
- src/datastructures/strbuf.c
- src/datastructures/vec.c
- src/entity_name.c
- src/query/compiler/compiler.c
- test/collections/project.json
- test/collections/src/Map.c
- test/collections/src/Sparse.c
- test/collections/src/Strbuf.c
- test/collections/src/main.c
- test/core/src/Hierarchies.c
- test/core/src/Lookup.c

</details>



This page documents the core data structures used internally by Flecs. These low-level containers provide the foundation for higher-level ECS operations such as table storage, query caching, and entity management. All structures integrate with Flecs' custom allocator system to enable precise memory control.

For information about how these structures are used in table storage, see [Storage Implementation](#11.2). For the macros and utility definitions that support these structures, see [API Defines and Macros](#11.4).

## Overview and Design Philosophy

Flecs implements its own collection types rather than depending on external libraries to maintain:

- **Zero dependencies**: No STL or third-party container libraries.
- **Allocator integration**: All structures accept custom `ecs_allocator_t` for fine-grained memory control.
- **Deterministic behavior**: Predictable growth strategies and memory layouts.
- **Debug support**: Built-in sanitization modes to detect misuse.
- **Cache-friendly layouts**: Designed for optimal CPU cache utilization.

The core data structures are:

| Structure | File | Purpose |
|-----------|------|---------|
| `ecs_vec_t` | [src/datastructures/vec.c]() | Dynamic array with allocator support. |
| `ecs_sparse_t` | [src/datastructures/sparse.c]() | Sparse set for O(1) access with stable pointers. |
| `ecs_map_t` | [src/datastructures/map.c]() | Hash map for 64-bit keys and 64-bit payloads. |
| `ecs_block_allocator_t` | [src/datastructures/block_allocator.c]() | Fixed-size block memory allocator. |
| `ecs_strbuf_t` | [src/datastructures/strbuf.c]() | String builder for efficient construction. |

Sources: [src/datastructures/vec.c:1-6]() [src/datastructures/sparse.c:1-4]() [src/datastructures/map.c:1-6]() [src/datastructures/block_allocator.c:1-7]() [src/datastructures/strbuf.c:1-12]()

## Vector (ecs_vec_t)

The `ecs_vec_t` structure provides a dynamic array implementation with automatic growth and allocator awareness.

```mermaid
graph TB
    subgraph "ecs_vec_t Memory Layout"
        VecStruct["ecs_vec_t struct"]
        Array["array: void* (heap allocated)"]
        Count["count: int32_t (used elements)"]
        Size["size: int32_t (allocated capacity)"]
        
        VecStruct --> Array
        VecStruct --> Count
        VecStruct --> Size
        
        subgraph "Heap Memory"
            Elements["[elem0][elem1][elem2]...[elemN]<br/>contiguous element storage"]
        end
        
        Array -.->|points to| Elements
    end
    
    subgraph "Sanitization Fields (Debug Only)"
        ElemSize["elem_size: ecs_size_t"]
        TypeName["type_name: const char*"]
    end
```
**Diagram: ecs_vec_t structure and memory organization**

### Growth Strategy
Vectors grow using a power-of-2 allocation strategy to minimize reallocations. The growth logic is implemented in `ecs_vec_set_size` [src/datastructures/vec.c:174-206](). If the requested size exceeds the current capacity, it is rounded to the next power of 2 via `flecs_next_pow_of_2` [src/datastructures/vec.c:186]().

### Removal Strategies
Flecs vectors support two removal strategies:
1.  **`ecs_vec_remove()`**: Fast O(1) removal by swapping the target element with the last element [src/datastructures/vec.c:432-447]().
2.  **`ecs_vec_remove_ordered()`**: O(n) removal that preserves element order by shifting trailing elements down [src/datastructures/vec.c:455-461]().

Sources: [src/datastructures/vec.c:8-64]() [src/datastructures/vec.c:174-206]() [src/datastructures/vec.c:432-461]()

## Sparse Set (ecs_sparse_t)

The `ecs_sparse_t` structure provides O(1) access to data by ID while maintaining stable pointers. It is the backbone of entity and component storage.

```mermaid
graph TD
    SparseSet["ecs_sparse_t"]
    Dense["dense: ecs_vec_t<br/>(Stores IDs)"]
    Pages["pages: ecs_vec_t<br/>(Stores ecs_sparse_page_t)"]
    
    SparseSet --> Dense
    SparseSet --> Pages
    
    subgraph "Page Structure"
        Page["ecs_sparse_page_t"]
        SArr["sparse: int32_t*<br/>(Indices into Dense)"]
        DArr["data: void*<br/>(Actual component data)"]
        Page --> SArr
        Page --> DArr
    end
    
    Pages -.->|contains| Page
```
**Diagram: Sparse Set Paging and Indirection**

### Paging Mechanism
To avoid massive contiguous allocations for sparse arrays, Flecs uses a paged approach. The ID is split into a page index and an offset:
- `FLECS_SPARSE_PAGE(id)`: `(id >> 12)` [include/flecs/datastructures/sparse.h:19]()
- `FLECS_SPARSE_OFFSET(id)`: `(id & 0xFFF)` [include/flecs/datastructures/sparse.h:22]()

When an element is added, Flecs ensures the page exists via `flecs_sparse_get_or_create_page` [src/datastructures/sparse.c:90-102]().

### Stable Pointers
Because data is stored within the paged `ecs_sparse_page_t` structures rather than a single contiguous vector, pointers to elements remain stable even as the `dense` array grows or other elements are added/removed [include/flecs/datastructures/sparse.h:27-31]().

Sources: [include/flecs/datastructures/sparse.h:25-43]() [src/datastructures/sparse.c:11-55]() [src/datastructures/sparse.c:149-165]()

## Map (ecs_map_t)

The `ecs_map_t` is a hash map optimized for 64-bit keys (typically `ecs_entity_t`). It uses a bucket-based approach with a configurable load factor.

### Bucket and Hashing
The map uses a power-of-2 number of buckets. The bucket index is calculated using a multiplicative hash: `(11400714819323198485ull * key) >> bucket_shift` [src/datastructures/map.c:47-53]().

### Rehashing
When the load factor (default 12) is exceeded, the map triggers a rehash via `flecs_map_rehash` [src/datastructures/map.c:131-162](). This doubles the bucket count and redistributes all existing entries.

Sources: [src/datastructures/map.c:10-12]() [src/datastructures/map.c:47-53]() [src/datastructures/map.c:131-162]()

## Block Allocator (ecs_block_allocator_t)

The block allocator is designed for high-frequency, fixed-size allocations (e.g., map entries or query variables). It reduces fragmentation and allocation overhead by allocating large "blocks" of memory and carving them into smaller "chunks".

```mermaid
graph LR
    BA["ecs_block_allocator_t"]
    BHead["block_head"]
    ChunkHead["head (Free List)"]
    
    subgraph "Memory Block"
        Block["ecs_block_allocator_block_t"]
        C1["Chunk 1 (Free)"]
        C2["Chunk 2 (Allocated)"]
        C3["Chunk 3 (Free)"]
    end
    
    BA --> BHead
    BA --> ChunkHead
    BHead --> Block
    ChunkHead --> C1
    C1 --> C3
    C3 -->|next| Null[NULL]
```
**Diagram: Block Allocator Free List Management**

### Allocation Flow
1.  **`flecs_balloc`**: Checks the `head` of the free list. If empty, it allocates a new block via `flecs_balloc_block` [src/datastructures/block_allocator.c:28-61]().
2.  **`flecs_bfree`**: Returns a chunk to the allocator by prepending it to the `head` free list [src/datastructures/block_allocator.c:205-274]().

Sources: [src/datastructures/block_allocator.c:28-61]() [src/datastructures/block_allocator.c:132-180]() [src/datastructures/block_allocator.c:205-274]()

## String Buffer (ecs_strbuf_t)

`ecs_strbuf_t` provides an efficient way to build strings without frequent reallocations. It starts with a small stack-allocated buffer and transitions to the heap as needed.

- **Small String Optimization**: Uses `small_string` (512 bytes) to avoid heap allocation for short strings [src/datastructures/strbuf.c:235-238]().
- **Growth**: When the limit is reached, it doubles the heap buffer size [src/datastructures/strbuf.c:239-246]().
- **Formatting**: Includes custom, high-performance implementations for integer (`flecs_strbuf_itoa`) and floating-point (`flecs_strbuf_ftoa`) conversion to avoid `printf` overhead [src/datastructures/strbuf.c:44-83]() [src/datastructures/strbuf.c:85-229]().

Sources: [src/datastructures/strbuf.c:5-12]() [src/datastructures/strbuf.c:232-247]()

## Name Index

The `ecs_hashmap_t` (used as a name index) allows Flecs to resolve entity names to IDs. It is used in the query compiler to track variables [src/query/compiler/compiler.c:121-130]() and in the world for named entity lookups.

Sources: [src/query/compiler/compiler.c:52-133]() [src/entity_name.c:159-173]()

## Summary of Data Flow

```mermaid
graph TD
    subgraph "Entity Management"
        World["ecs_world_t"]
        EIndex["Entity Index (ecs_sparse_t)"]
        NIndex["Name Index (ecs_hashmap_t)"]
    end
    
    subgraph "Storage"
        Table["ecs_table_t"]
        Columns["Columns (ecs_vec_t)"]
    end
    
    World --> EIndex
    World --> NIndex
    EIndex -->|contains| Table
    Table --> Columns
    
    subgraph "Internal Utilities"
        BAlloc["Block Allocator"]
        SBuf["String Buffer"]
    end
    
    NIndex -.->|uses| BAlloc
    World -.->|serialization| SBuf
```
**Diagram: Data Structure Integration in Flecs Core**

Sources: [include/flecs/datastructures/sparse.h:32-43]() [src/datastructures/vec.c:8-15]() [src/datastructures/map.c:164-173]() [src/query/compiler/compiler.c:121-130]()

---

# Page: API Defines and Macros

# API Defines and Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/flecs_c.h
- include/flecs/addons/module.h
- include/flecs/addons/system.h
- include/flecs/addons/timer.h
- include/flecs/os_api.h
- include/flecs/private/api_defines.h
- include/flecs/private/api_flags.h
- include/flecs/private/api_support.h
- include/flecs/private/api_types.h
- src/addons/timer.c
- src/misc.c
- src/os_api.c
- test/addons/src/Timer.c

</details>



This document covers the low-level API definitions, macros, and constants that support the Flecs public API. These constructs are defined in [include/flecs/private/api_defines.h:1-498]() and provide platform abstraction, entity ID encoding/decoding, type utilities, and convenience macros for implementing component lifecycle hooks. While typically not used directly by applications, understanding these definitions is essential for low-level integration work, custom allocators, and advanced engine extensions.

For information about the high-level C API functions built on these definitions, see the Core ECS System section (#2). For C++ template-based APIs and type registration, see C++ API (#7). For internal data structures that use these macros, see Internal Architecture (#11).

## Platform Detection and Compiler Abstraction

Flecs provides comprehensive platform and compiler detection macros to enable portable code across operating systems and toolchains. These macros are used throughout the codebase to conditionally compile platform-specific implementations.

### Platform Target Macros

The following diagram shows how platform detection macros map to operating systems and compiler toolchains:

```mermaid
graph TB
    subgraph "Operating System Detection"
        Windows["ECS_TARGET_WINDOWS<br/>Windows platforms"]
        Linux["ECS_TARGET_LINUX<br/>Linux systems"]
        Darwin["ECS_TARGET_DARWIN<br/>macOS/iOS"]
        FreeBSD["ECS_TARGET_FREEBSD<br/>FreeBSD"]
        Android["ECS_TARGET_ANDROID<br/>Android"]
        Emscripten["ECS_TARGET_EM<br/>WebAssembly"]
        POSIX["ECS_TARGET_POSIX<br/>POSIX-compliant"]
    end
    
    subgraph "Compiler Detection"
        MSVC["ECS_TARGET_MSVC<br/>Microsoft Visual C++"]
        Clang["ECS_TARGET_CLANG<br/>Clang/LLVM"]
        GNU["ECS_TARGET_GNU<br/>GCC"]
        MinGW["ECS_TARGET_MINGW<br/>MinGW toolchain"]
    end
    
    subgraph "Version Handling"
        ClangVer["ECS_CLANG_VERSION<br/>Normalized version"]
        AppleClang["Apple Clang 13<br/>Special handling"]
    end
    
    Linux --> POSIX
    Darwin --> POSIX
    FreeBSD --> POSIX
    Android --> POSIX
    Emscripten --> POSIX
    
    ClangVer --> AppleClang
    
    style POSIX fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ClangVer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Platform Detection Logic**

The platform detection macros [include/flecs/private/api_defines.h:15-34]() follow a hierarchical pattern:

- `ECS_TARGET_WINDOWS`: Defined for Windows platforms (`_WIN32` or `_MSC_VER`) [include/flecs/private/api_defines.h:15-16]()
- `ECS_TARGET_POSIX`: Umbrella macro for all POSIX-compliant systems [include/flecs/private/api_defines.h:18-34]()
- Specific POSIX variants: `ECS_TARGET_LINUX`, `ECS_TARGET_DARWIN`, `ECS_TARGET_FREEBSD`, `ECS_TARGET_ANDROID`, `ECS_TARGET_EM` [include/flecs/private/api_defines.h:19-33]()

**Compiler Detection**

Compiler-specific macros [include/flecs/private/api_defines.h:36-50]() enable toolchain-specific optimizations:

- `ECS_TARGET_MSVC`: Microsoft Visual C++ (excluding Clang-CL) [include/flecs/private/api_defines.h:40-42]()
- `ECS_TARGET_CLANG`: Clang/LLVM compiler [include/flecs/private/api_defines.h:44-46]()
- `ECS_TARGET_GNU`: GCC compiler [include/flecs/private/api_defines.h:48-50]()
- `ECS_TARGET_MINGW`: MinGW/MinGW64 toolchains [include/flecs/private/api_defines.h:36-38]()

**Clang Version Normalization**

Lines [include/flecs/private/api_defines.h:54-68]() handle the discrepancy between Apple Clang and mainline Clang versioning. Apple Clang 13 minor versions below 13.1 are normalized to version 12, as they have different `__PRETTY_FUNCTION__` formatting that affects enum reflection.

**Sources**: [include/flecs/private/api_defines.h:15-70]()

### Compiler Attributes and Warning Suppression

```mermaid
graph LR
    subgraph "Function Attributes"
        NoReturn["ECS_NORETURN<br/>__attribute__((noreturn))"]
        AlwaysInline["FLECS_ALWAYS_INLINE<br/>Force inlining"]
        Deprecated["ECS_DEPRECATED(msg)<br/>Deprecation warnings"]
    end
    
    subgraph "Conditional Compilation"
        DebugAPI["FLECS_DBG_API<br/>Debug-only exports"]
        NoAssertions["FLECS_SOFT_ASSERT<br/>Soft assertion mode"]
        NoDeprecated["FLECS_NO_DEPRECATED_WARNINGS<br/>Suppress deprecation"]
    end
    
    subgraph "Warning Pragmas"
        ClangWarnings["Clang Diagnostics<br/>-Wextra-semi-stmt, etc"]
        GCCWarnings["GCC Diagnostics<br/>-Wmissing-field-initializers"]
        MSVCWarnings["MSVC Pragmas<br/>#pragma warning(disable: 4717)"]
    end
    
    NoReturn -.->|GCC/Clang only| ClangWarnings
    AlwaysInline -.->|Compiler-specific| GCCWarnings
    Deprecated -.->|Can be disabled| NoDeprecated
```

**Function Attribute Macros**

- `ECS_NORETURN` [include/flecs/private/api_defines.h:71-75](): Marks functions that never return (e.g., abort handlers). Maps to `__attribute__((noreturn))` on GCC/Clang, empty on other compilers.
- `FLECS_ALWAYS_INLINE` [include/flecs/private/api_defines.h:271-281](): Forces function inlining for performance-critical code paths.
- `ECS_DEPRECATED(msg)` [include/flecs/private/api_defines.h:283-293](): Marks deprecated APIs with custom messages.

**Warning Suppression Strategy**

Flecs suppresses numerous compiler warnings [include/flecs/private/api_defines.h:78-161]() that produce false positives or conflict with valid C99 patterns:

| Warning | Reason for Suppression |
|---------|------------------------|
| `-Wextra-semi-stmt` | Legitimate use of semicolons after macros [include/flecs/private/api_defines.h:87]() |
| `-Wdeclaration-after-statement` | Valid in C99 [include/flecs/private/api_defines.h:89]() |
| `-Wcovered-switch-default` | Prevents catching invalid enum values [include/flecs/private/api_defines.h:97]() |
| `-Wmissing-field-initializers` | Descriptor pattern requires partial initialization [include/flecs/private/api_defines.h:150]() |
| `-Wunsafe-buffer-usage` | Difficult to avoid in ECS architecture [include/flecs/private/api_defines.h:120]() |

**Sources**: [include/flecs/private/api_defines.h:72-168](), [include/flecs/private/api_defines.h:192-196]()

## OS API Abstraction

The `ecs_os_api_t` structure provides an overridable interface for operating system specific functions [include/flecs/os_api.h:351-454](). This allows Flecs to remain portable by deferring tasks like memory allocation, threading, and logging to the user or platform-specific defaults.

### Memory and Threading Hooks

The OS API defines function pointers for core operations:
- **Memory**: `malloc_`, `free_`, `realloc_`, `calloc_` [include/flecs/os_api.h:355-358]().
- **Threading**: `thread_new_`, `thread_join_`, `thread_self_` [include/flecs/os_api.h:361-363]().
- **Synchronization**: `mutex_new_`, `mutex_lock_`, `cond_wait_`, `cond_signal_` [include/flecs/os_api.h:370-384]().

### Logging and Diagnostics

The logging interface supports different severity levels and formatting [src/os_api.c:144-268]():
- `ecs_os_dbg`, `ecs_os_log`, `ecs_os_warn`, `ecs_os_err`, `ecs_os_fatal` [src/os_api.c:270-324]().
- `flecs_log_msg` handles timestamping, delta time, and color output based on `ecs_os_api.flags_` [src/os_api.c:155-218]().
- Backtrace support is provided via `flecs_dump_backtrace`, using `DbgHelp` on Windows [src/os_api.c:82-110]() or `execinfo` on POSIX [src/os_api.c:112-134]().

**Sources**: [include/flecs/os_api.h:351-454](), [src/os_api.c:19-268]()

## Entity ID and Flag Encoding

Flecs uses bit-packing to store metadata within 64-bit entity IDs and 32-bit row indices.

### Entity ID Flags

Entity IDs (`ecs_entity_t`) use the upper 4 bits for flags [include/flecs/private/api_defines.h:357-363]():
- `ECS_ID_FLAGS_MASK`: `0xF000000000000000llu` [include/flecs/private/api_defines.h:360]().
- `ECS_PAIR`: Indicates a relationship pair [include/flecs/private/api_defines.h:364]().
- `ECS_TOGGLE`: Indicates a component that can be disabled [include/flecs/private/api_defines.h:366]().

### Internal API Flags

The file `api_flags.h` defines bitsets used for internal state management:
- **World Flags**: `EcsWorldReadonly`, `EcsWorldMultiThreaded`, `EcsWorldFrameInProgress` [include/flecs/private/api_flags.h:18-26]().
- **Entity Flags**: Set in `ecs_record_t::row` upper bits, such as `EcsEntityIsId` and `EcsEntityIsTarget` [include/flecs/private/api_flags.h:42-43]().
- **ID Flags**: Configuration for components/tags like `EcsIdOnDeleteRemove`, `EcsIdExclusive`, and `EcsIdTraversable` [include/flecs/private/api_flags.h:52-73]().

**Sources**: [include/flecs/private/api_defines.h:357-372](), [include/flecs/private/api_flags.h:1-100]()

## Convenience Macros (flecs_c.h)

The `flecs_c.h` header provides a "sugar" layer over the low-level C API to reduce boilerplate.

### Creation and Declaration

| Macro | Purpose | Implementation |
|-------|---------|----------------|
| `ECS_TAG` | Declare and define a tag | Calls `ecs_entity_init` [include/flecs/addons/flecs_c.h:59-62]() |
| `ECS_COMPONENT` | Declare and define a component | Calls `ecs_component_init` [include/flecs/addons/flecs_c.h:98-101]() |
| `ECS_OBSERVER` | Create an observer | Calls `ecs_observer_init` [include/flecs/addons/flecs_c.h:136-141]() |
| `ECS_SYSTEM` | Create a system | Calls `ecs_system_init` [include/flecs/addons/system.h:236-241]() |

### Type-Safe Wrappers

Macros like `ecs_add(world, entity, T)` expand to `ecs_add_id(world, entity, ecs_id(T))` [include/flecs/addons/flecs_c.h:271-272](), providing a pseudo-type-safe interface in C by leveraging the `ecs_id` global variable convention.

**Sources**: [include/flecs/addons/flecs_c.h:25-231](), [include/flecs/addons/system.h:231-241]()

## Private API Types

The `api_types.h` file contains internal structures that support the public API.

### Iterator Internals

The `ecs_iter_t` structure relies on `ecs_iter_private_t` for state tracking [include/flecs/private/api_types.h:174-184](). It includes:
- `ecs_query_iter_t`: State for query execution, including variable storage and operation indices [include/flecs/private/api_types.h:146-170]().
- `ecs_page_iter_t`: Logic for `limit` and `offset` pagination [include/flecs/private/api_types.h:93-97]().

### Command Buffering

The `ecs_commands_t` structure manages deferred operations [include/flecs/private/api_types.h:187-195]():
- `queue`: A vector of commands [include/flecs/private/api_types.h:188]().
- `stack`: Temporary memory for command arguments [include/flecs/private/api_types.h:189]().

**Sources**: [include/flecs/private/api_types.h:93-195]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pages.yml
- README.md
- distr/flecs.c
- distr/flecs.h
- distr/flecs_no_addons.c
- distr/flecs_no_addons.h
- docs/BuildingFlecs.md
- docs/DesignWithFlecs.md
- docs/Docs.md
- docs/FAQ.md
- docs/Manual.md
- docs/MigrationGuide.md
- docs/ObserversManual.md
- docs/Queries.md
- docs/Quickstart.md
- docs/Relationships.md
- docs/Systems.md
- docs/cfg/Doxyfile
- include/flecs.h
- include/flecs/addons/cpp/mixins/meta/decl.hpp
- include/flecs/addons/json.h
- include/flecs/addons/meta.h
- include/flecs/private/addons.h
- project.json
- src/addons/json/deserialize.c
- src/addons/json/json.c
- src/addons/json/json.h
- src/addons/json/serialize_value.c
- src/addons/meta/cursor.c
- src/addons/meta/meta.c
- src/bootstrap.c
- src/entity.c
- src/observer.c
- src/query/api.c
- src/query/compiler/compiler_term.c
- src/query/engine/engine.h
- src/query/engine/eval.c
- src/query/engine/eval_iter.c
- src/query/engine/eval_sparse.c
- src/query/engine/eval_tree.c
- src/query/engine/eval_up.c
- src/query/types.h
- src/query/util.c
- src/query/validator.c
- src/stage.c
- src/storage/sparse_storage.c
- src/world.c
- test/core/project.json
- test/core/src/Observer.c
- test/core/src/Sparse.c
- test/core/src/main.c
- test/meta/project.json
- test/meta/src/Cursor.c
- test/meta/src/DeserializeFromJson.c
- test/meta/src/SerializeToJson.c
- test/meta/src/main.c
- test/query/project.json
- test/query/src/Basic.c
- test/query/src/DontFragment.c
- test/query/src/NonFragmentingChildOf.c
- test/query/src/Variables.c
- test/query/src/main.c

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Flecs ECS framework. It is intended to help onboarding engineers navigate the internal data structures and architectural patterns.

## Core ECS Concepts

### World (`ecs_world_t`)
The container for all ECS data, including entities, components, tables, and systems. It manages the global state and lifecycle of the application [distr/flecs.c:3794-3801]().
*   **Source Code**: Defined in `ecs_world_t` [distr/flecs.c:3794]().
*   **Initialization**: `ecs_init()` [src/world.c:1340]().

### Entity (`ecs_entity_t`)
A unique 64-bit identifier. In Flecs, entities can represent objects, components, or even relationships [include/flecs.h:34-41]().
*   **Generation**: The upper 32 bits of an entity ID often contain a "generation" count to handle ID recycling [distr/flecs.c:269-272]().
*   **Source Code**: Type defined in `include/flecs.h`.

### Component
A data type associated with an entity. In the Flecs C API, components are entities with the `EcsComponent` tag [src/world.c:16]().
*   **Registration**: `ECS_COMPONENT(world, Type)` macro.

### Archetype / Table (`ecs_table_t`)
A unique combination of components. All entities with the exact same set of components are stored together in a **Table**. This allows for cache-friendly Structure-of-Arrays (SoA) storage [distr/flecs.c:17-18]().
*   **Source Code**: Defined in `ecs_table_t` [distr/flecs.c:4516]().

## Storage Internals

### Entity Index
A mapping from entity IDs to their location in memory (the Table and the Row within that table).
*   **Record**: An `ecs_record_t` stores the pointer to the `ecs_table_t` and the specific row index [distr/flecs.c:208-211]().
*   **Implementation**: Uses a paged sparse set approach for $O(1)$ lookups [distr/flecs.c:205-210]().

### Structure of Arrays (SoA)
Flecs stores component data in columns. Each component type in a table has its own contiguous array.
*   **Column**: Represented by `ecs_column_t`, containing the raw data and type information [src/entity.c:22-27]().

### Table Graph
A graph where nodes are tables and edges represent the addition or removal of a component. This allows Flecs to quickly find the "destination" table when an entity's type changes [distr/flecs.c:1.1 Architecture]().

## Relationships & Pairs

### Pair (`ecs_id_t`)
A 64-bit ID that encodes a relationship between two entities: `(Relationship, Object)`.
*   **Encoding**: Uses the high bit of the 64-bit ID to distinguish pairs from regular entities [src/world.c:10]().
*   **Macro**: `ECS_PAIR(rel, obj)` [src/world.c:10]().

### Traversal
The process of following relationship links (like `ChildOf` or `IsA`) during a query.
*   **Upward Traversal**: Looking for components on parents or prefabs [src/world.c:64-65]().

## Query System

### Query (`ecs_query_t`)
A persistent, cached search for entities matching a specific pattern of components.
*   **Caching**: Queries are automatically rematched when tables change, ensuring high-performance iteration [distr/flecs.c:3.2 Query Caching]().

### Iterator (`ecs_iter_t`)
The primary structure for looping over query results. It provides access to component arrays and entity metadata [include/flecs.h:47-55]().
*   **Field Access**: `ecs_field(it, Type, index)` retrieves the SoA array for a specific query term [include/flecs.h:48-49]().

## System Architecture

### Pipeline (`ecs_pipeline_t`)
An entity that organizes systems into phases (e.g., `EcsOnUpdate`, `EcsPostUpdate`) and executes them in order [src/world.c:123-131]().

### Staging
A mechanism for deferred operations. When the world is "readonly" (e.g., during system execution), changes are written to a stage and merged later to ensure thread safety [src/stage.c:1-10]().

## Data Mapping Diagram

The following diagram maps high-level ECS concepts to their specific implementation structs and index mechanisms.

### Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Entity"]
        B["Component Data"]
        C["Grouping"]
        D["Relationship"]
    end

    subgraph "Code Entity Space"
        A --> E["ecs_entity_t (uint64)"]
        E --> F["flecs_entity_index_t"]
        F --> G["ecs_record_t"]
        
        B --> H["ecs_column_t"]
        H --> I["ecs_table_t.data.columns"]
        
        C --> J["ecs_table_t"]
        J --> K["ecs_archetype_t"]
        
        D --> L["ECS_PAIR(rel, obj)"]
        L --> M["ecs_id_t"]
    end

    G -->|"points to row in"| J
```
**Sources**: [distr/flecs.c:208-222](), [distr/flecs.c:4516-4520](), [src/entity.c:22-27](), [src/world.c:10-14]().

### Storage Flow Diagram
This diagram shows how Flecs resolves an entity ID to its component data via the internal index.

```mermaid
graph LR
    subgraph "Lookup Process"
        ID["ecs_entity_t"] -->|Index Lookup| REC["ecs_record_t"]
        REC -->|"table"| TBL["ecs_table_t"]
        REC -->|"row"| ROW["int32"]
    end

    subgraph "Data Access"
        TBL -->|"columns[N]"| COL["ecs_column_t"]
        COL -->|"data[row]"| PTR["void* (Component Data)"]
    end

    subgraph "Code Pointers"
        REC_CODE["flecs_entity_index_get()"]
        COL_CODE["flecs_table_get_component()"]
    end

    ID -.-> REC_CODE
    COL -.-> COL_CODE
```
**Sources**: [src/entity.c:16-27](), [distr/flecs.c:234-237](), [distr/flecs.c:208-211]().

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SoA** | Structure of Arrays. Storage where component fields are stored in separate contiguous arrays. | [src/entity.c:22-25]() |
| **Archetype** | A unique set of component IDs. Used as a key to find or create a table. | [distr/flecs.c:4516]() |
| **Poly** | Flecs' internal type-erasure/polymorphism system for world objects. | [src/bootstrap.c:52-75]() |
| **Id Flag** | High bits in a 64-bit ID used to indicate if it's a Pair, Toggle, or Overriden. | [src/world.c:10-13]() |
| **Stage** | A thread-local buffer for storing commands (add/remove/set) during readonly mode. | [src/stage.c:1-5]() |
| **Observer** | A system that triggers immediately on events like `OnAdd` or `OnSet`. | [src/world.c:74-78]() |
| **Trait** | A relationship that modifies the behavior of a component (e.g., `EcsExclusive`). | [src/world.c:48-61]() |

**Sources**: [src/world.c:10-13](), [src/world.c:48-61](), [src/entity.c:22-25](), [src/bootstrap.c:52-75]().