<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 3 Queries and Iteration · fetched 2026-11-12 -->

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

