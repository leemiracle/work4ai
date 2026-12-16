<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 1 Overview · fetched 2026-11-12 -->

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

