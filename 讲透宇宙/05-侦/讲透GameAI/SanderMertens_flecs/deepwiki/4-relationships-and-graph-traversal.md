<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 4 Relationships and Graph Traversal · fetched 2026-11-12 -->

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

