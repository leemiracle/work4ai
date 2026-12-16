<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 12 Glossary · fetched 2026-11-12 -->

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