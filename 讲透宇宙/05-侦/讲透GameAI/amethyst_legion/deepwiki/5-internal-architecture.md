<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/legion · page 5 Internal Architecture · fetched 2026-11-12 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/internals/insert.rs
- src/internals/permissions.rs
- src/internals/query/filter/mod.rs
- src/internals/query/mod.rs
- src/internals/subworld.rs

</details>



## Purpose and Scope

This document explains the internal architecture and implementation details of Legion's core systems. It covers the fundamental data structures, execution pipelines, and design patterns that enable Legion's performance and safety guarantees.

For specific details about world partitioning and access control, see [SubWorld and Permissions](#5.1). For individual entity manipulation APIs, see [Entry API and Component Access](#5.2).

## Query Execution Pipeline

Legion's query system follows a multi-stage pipeline that efficiently resolves entity archetypes, validates access permissions, and provides optimized iteration over matching data.

### Query Resolution Architecture

```mermaid
graph TB
    subgraph "Query Construction"
        QC["Query&lt;V,F&gt;::new()"] --> QF["Query::filter()"]
        QF --> QFinal["Configured Query"]
    end
    
    subgraph "Archetype Resolution"
        QFinal --> EQ["evaluate_query()"]
        EQ --> CM["Cache::Unordered"] 
        EQ --> CO["Cache::Ordered"]
        CM --> LSI["LayoutIndex::search_from()"]
        CO --> GP["Group::exact_match()"]
        LSI --> QR["QueryResult::unordered()"]
        GP --> QRO["QueryResult::ordered()"]
    end
    
    subgraph "Access Validation"
        QR --> VAA["validate_archetype_access()"]
        QRO --> VAA
        VAA --> SA["StorageAccessor::can_access_archetype()"]
    end
    
    subgraph "Iteration"
        SA --> CI["ChunkIter&lt;V,F&gt;"]
        CI --> CV["ChunkView&lt;F::Fetch&gt;"]
        CV --> FE["F::Element"]
    end
```

The query execution begins when `Query::evaluate_query()` is called, which performs archetype resolution through either unordered search via `LayoutIndex` or optimized group lookup. The system validates archetype access through `StorageAccessor` before constructing iterators.

Sources: [src/internals/query/mod.rs:180-230]()

### Fetch and View System

```mermaid
graph LR
    subgraph "View Types"
        IV["IntoView"] --> V["View&lt;'world&gt;"]
        V --> VF["View::Fetch"]
        V --> VE["View::Element"]
    end
    
    subgraph "Fetch Implementation"
        VF --> F["Fetch::find&lt;T&gt;()"]
        VF --> FM["Fetch::find_mut&lt;T&gt;()"]
        VF --> IC["Fetch::into_components()"]
        F --> CS["Component Slices"]
        FM --> CSM["Mutable Component Slices"]
    end
    
    subgraph "Iteration Interface"
        IC --> CV["ChunkView&lt;Fetch&gt;"]
        CV --> IIE["into_iter_entities()"]
        CV --> II["into_iter()"]
        IIE --> TupleEnt["(Entity, Components)"]
        II --> Components["Components"]
    end
```

The view system abstracts component access through the `Fetch` trait, which provides type-safe component slice access. `ChunkView` wraps fetch results to provide both entity-component tuples and raw component iteration.

Sources: [src/internals/query/mod.rs:766-857](), [src/internals/query/view/mod.rs]()

## Storage Access Control Architecture

Legion implements a sophisticated permission system that enables safe concurrent access to world data through compile-time and runtime validation.

### Permission Resolution Flow

```mermaid
graph TD
    subgraph "Permission Definition"
        P["Permissions&lt;ComponentTypeId&gt;"] --> PR["reads()"]
        P --> PW["writes()"]
        P --> PRO["reads_only()"]
        P --> PWO["writes_only()"]
        P --> PRW["readwrite()"]
    end
    
    subgraph "Access Control"
        CA["ComponentAccess::All"] --> VRAC["validate_read_access()"]
        CAA["ComponentAccess::Allow"] --> VRAC
        CAD["ComponentAccess::Disallow"] --> VRAC
        CAA --> VWAC["validate_write_access()"]
        CAD --> VWAC
    end
    
    subgraph "Access Validation"
        VRAC --> AR["allows_read()"]
        VWAC --> AW["allows_write()"]
        AR --> SAD["StorageAccessor"]
        AW --> SAD
    end
    
    subgraph "Archetype Filtering"
        SAD --> AAA["with_allowed_archetypes()"]
        AAA --> BS["BitSet filtering"]
        BS --> SAAF["Filtered StorageAccessor"]
    end
```

The permission system tracks read and write access through `Permissions<ComponentTypeId>`, which maintains separate categories for read-only, write-only, and read-write access. `ComponentAccess` enums provide different access strategies (All, Allow specific, Disallow specific).

Sources: [src/internals/permissions.rs:16-256](), [src/internals/subworld.rs:52-146]()

### SubWorld Splitting Mechanism

```mermaid
graph TB
    subgraph "World Splitting"
        W["World"] --> SW["SubWorld::split&lt;T&gt;()"]
        SW --> VRPT["T::View::requires_permissions()"]
        VRPT --> CS["ComponentAccess::split()"]
    end
    
    subgraph "Permission Splitting Logic"
        CS --> AI["append_incompatible()"]
        CS --> INC["incompatible()"]
        AI --> LD["Left: Allow(access)"]
        INC --> RD["Right: Disallow(denied)"]
    end
    
    subgraph "Validation"
        LD --> SWL["SubWorld (left)"]
        RD --> SWR["SubWorld (right)"]
        SWL --> VAL["validate_archetype_access()"]
        SWR --> VAR["validate_archetype_access()"]
    end
    
    subgraph "Access Control"
        VAL --> ESCL["EntityStore for left"]
        VAR --> ESCR["EntityStore for right"]
        ESCL --> GCSL["get_component_storage()"]
        ESCR --> GCSR["get_component_storage()"]
    end
```

World splitting creates disjoint `SubWorld` instances by calculating incompatible permissions. The left subworld receives the requested permissions, while the right receives everything that doesn't conflict.

Sources: [src/internals/subworld.rs:209-228](), [src/internals/subworld.rs:84-146]()

## Component Insertion Architecture

Legion provides multiple strategies for efficient entity insertion, supporting both Array of Structures (AoS) and Structure of Arrays (SoA) patterns.

### Insertion Pipeline

```mermaid
graph TB
    subgraph "Source Types"
        ICS["IntoComponentSource"] --> AOS["Aos&lt;T, Iter&gt;"]
        ICS --> SOA["Soa&lt;Components&gt;"]
        VT["Vec&lt;T&gt; tuples"] --> IS["IntoSoa::into_soa()"]
        IS --> SOA
    end
    
    subgraph "Archetype Resolution"
        AOS --> AS["ArchetypeSource::layout()"]
        SOA --> AS
        AS --> EL["EntityLayout"]
        EL --> AF["ArchetypeSource::filter()"]
        AF --> CSF["ComponentSourceFilter&lt;T&gt;"]
    end
    
    subgraph "Writer Construction"
        CSF --> AW["ArchetypeWriter"]
        AW --> CC["claim_components&lt;T&gt;()"]
        CC --> CW["ComponentWriter&lt;T&gt;"]
        AW --> CCU["claim_components_unknown()"]
        CCU --> UCW["UnknownComponentWriter"]
    end
    
    subgraph "Data Transfer"
        CW --> EM["extend_memcopy()"]
        UCW --> EMR["extend_memcopy_raw()"]
        EM --> CS["Component Storage"]
        EMR --> CS
    end
```

The insertion system abstracts over different data layouts through `ComponentSource`, which can handle both iterator-based (AoS) and vector-based (SoA) insertion patterns. `ArchetypeWriter` coordinates the insertion process by claiming component storages and managing entity placement.

Sources: [src/internals/insert.rs:199-233](), [src/internals/insert.rs:16-109]()

### Memory Management Strategy

```mermaid
graph LR
    subgraph "SoA Implementation"
        VEC["Vec&lt;T&gt;"] --> SE["SoaElement&lt;T&gt;"]
        SE --> PTR["raw pointer"]
        SE --> LEN["length"]
        SE --> CAP["capacity"]
    end
    
    subgraph "Transfer Process"
        PTR --> CW["ComponentWriter"]
        CW --> EMC["extend_memcopy(ptr, len)"]
        EMC --> TS["Target Storage"]
        LEN --> ZERO["len = 0"]
    end
    
    subgraph "Memory Safety"
        ZERO --> DROP["SoaElement::drop()"]
        DROP --> VFRP["Vec::from_raw_parts()"]
        VFRP --> CLEANUP["Automatic cleanup"]
    end
```

SoA insertion uses `SoaElement` wrappers that manage raw pointers from deconstructed vectors. After memcopy transfer, the source length is zeroed to prevent double-free, and `Drop` implementation reconstructs the vector for proper cleanup.

Sources: [src/internals/insert.rs:235-258](), [src/internals/insert.rs:389-487]()

## Filter System Architecture

The filter system provides a two-stage filtering mechanism: layout-based filtering for archetype selection and dynamic filtering for runtime data validation.

### Filter Type Hierarchy

```mermaid
graph TD
    subgraph "Filter Traits"
        EF["EntityFilter"] --> LF["LayoutFilter"]
        EF --> DF["DynamicFilter"] 
        EF --> GM["GroupMatcher"]
    end
    
    subgraph "Filter Implementation"
        EFT["EntityFilterTuple&lt;L,F&gt;"] --> EF
        LF --> ML["matches_layout()"]
        DF --> PA["prepare()"]
        DF --> MA["matches_archetype()"]
        GM --> CMG["can_match_group()"]
        GM --> GC["group_components()"]
    end
    
    subgraph "Filter Results"
        ML --> FR["FilterResult"]
        MA --> FR
        FR --> MATCH["Match(bool)"]
        FR --> DEFER["Defer"]
        MATCH --> IP["is_pass()"]
        DEFER --> IP
    end
    
    subgraph "Filter Composition"
        FR --> CA["coalesce_and()"]
        FR --> CO["coalesce_or()"]
        CA --> CFR["Combined FilterResult"]
        CO --> CFR
    end
```

`EntityFilter` combines layout and dynamic filtering through `EntityFilterTuple`. Layout filters operate on component type lists, while dynamic filters access archetype data. `FilterResult` provides composable boolean logic with deferred evaluation.

Sources: [src/internals/query/filter/mod.rs:138-201](), [src/internals/query/filter/mod.rs:47-106]()

### Filter Execution Pipeline

```mermaid
graph LR
    subgraph "Layout Phase"
        CT["ComponentTypeId[]"] --> LF["LayoutFilter::matches_layout()"]
        LF --> LFR["Layout FilterResult"]
    end
    
    subgraph "Dynamic Phase"
        F["Fetch"] --> DF["DynamicFilter::matches_archetype()"]
        DF --> DFR["Dynamic FilterResult"]
    end
    
    subgraph "Result Combination"
        LFR --> AND["FilterResult::coalesce_and()"]
        DFR --> AND
        AND --> FINAL["Final FilterResult"]
        FINAL --> PASS["is_pass()"]
    end
    
    subgraph "Query Integration"
        PASS --> CI["ChunkIter::next()"]
        CI --> CV["ChunkView or None"]
    end
```

Filter execution occurs in two phases: layout filtering during archetype resolution, and dynamic filtering during iteration. Results are combined using boolean logic, with the final result determining whether a chunk is yielded to the iterator.

Sources: [src/internals/query/mod.rs:890-906](), [src/internals/query/filter/mod.rs:152-177]()

---

