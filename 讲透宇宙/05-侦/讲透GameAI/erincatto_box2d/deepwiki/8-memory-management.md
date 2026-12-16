<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 8 Memory Management · fetched 2026-11-12 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/container.h
- src/core.c
- src/physics_world.c
- test/test_container.c

</details>



## Purpose and Scope

This page provides an overview of Box2D's memory management strategies and data-oriented design principles. Box2D employs a carefully crafted memory architecture to achieve high performance through cache efficiency, SIMD parallelism, and minimal allocations. The engine uses a combination of custom allocators, dynamic arrays, ID pools, and Structure-of-Arrays (SoA) layouts to organize simulation data.

For detailed information about providing custom allocation functions and the internal pooling strategy, see [Custom Allocators](#8.1). For details on the data-oriented design, contiguous arrays, bitsets, and hash tables, see [Internal Data Structures](#8.2).

## Design Philosophy

Box2D follows a **data-oriented design** approach that prioritizes:

1.  **Cache-friendly memory layouts**: Data is organized to minimize cache misses during iteration.
2.  **Structure-of-Arrays (SoA)**: Separate arrays for different component types enable efficient SIMD operations.
3.  **Minimal allocations**: Custom allocators and object pools reduce dynamic allocation overhead.
4.  **Stable handles**: ID-based indirection provides stable references despite internal data movement.

The memory system is designed to support a multithreaded solver architecture, where multiple worker threads process independent subsets of data in parallel.

Sources: [src/core.c:1-237]()

## Memory Allocation Architecture

Box2D provides a centralized allocation system that can be overridden by the user to integrate with custom memory managers.

```mermaid
graph TB
    subgraph "Public API Layer"
        SetAlloc["b2SetAllocator"]
        GetCount["b2GetByteCount"]
    end
    
    subgraph "Internal Core (core.c)"
        b2Alloc["b2Alloc<br/>32-byte aligned"]
        b2Free["b2Free"]
        b2GrowAlloc["b2GrowAlloc<br/>(realloc-style)"]
    end
    
    subgraph "Internal Subsystems"
        World["b2World<br/>physics_world.c"]
        BroadPhase["b2BroadPhase<br/>broad_phase.c"]
        Graph["b2ConstraintGraph<br/>constraint_graph.c"]
        IdPool["b2IdPool<br/>id_pool.c"]
        SolverSets["b2SolverSet<br/>solver_set.c"]
        BitSet["b2BitSet<br/>bitset.c"]
        Array["b2Array<br/>container.h"]
    end
    
    SetAlloc -->|"Registers callbacks"| b2Alloc
    b2Alloc -->|"Used by"| World
    b2Alloc -->|"Used by"| BroadPhase
    b2Alloc -->|"Used by"| Graph
    b2Alloc -->|"Used by"| IdPool
    b2Alloc -->|"Used by"| SolverSets
    b2Alloc -->|"Used by"| BitSet
    b2Alloc -->|"Used by"| Array
    GetCount -->|"Reads b2_byteCount"| b2Alloc
```

Sources: [src/core.c:124-237](), [src/physics_world.c:186-203](), [src/physics_world.c:111-118](), [src/physics_world.c:131-135]()

### Alignment and SIMD

All allocations in Box2D are enforced to be **32-byte aligned** [src/core.c:141](). This is a strict requirement to support 256-bit SIMD (AVX2) operations without segmentation faults [src/core.c:148-149](). If a user provides a custom allocator via `b2SetAllocator`, the provided `b2AllocFcn` must respect the `alignment` parameter [src/core.c:145]().

### Allocation Tracking

The engine tracks the total number of bytes currently allocated via a global atomic counter `b2_byteCount` [src/core.c:122-123](). Users can query this at any time using `b2GetByteCount()` to monitor the physics engine's memory footprint [src/core.c:234-237]().

Sources: [src/core.c:122-237]()

## Data-Oriented Memory Layout

### Structure-of-Arrays (SoA)

Box2D utilizes SoA patterns to ensure that "hot" simulation data is packed contiguously, improving cache hit rates during the constraint solving phase. For example, a body's simulation data (transform, mass) is often stored separately from its state data (velocity).

| Data Type | Role |
| :--- | :--- |
| `b2BodySim` | Static/Kinematic/Dynamic simulation data (Hot) |
| `b2BodyState` | Velocity and motion deltas (Very Hot) |
| `b2TreeNode` | AABB tree nodes for collision |

Sources: [src/physics_world.c:193-194]()

### Dynamic Tree Memory

The `b2DynamicTree` manages its own pool of `b2TreeNode` structures. It uses a linked-list based free list to manage holes in the node array. When the tree needs to grow, it uses `b2Alloc` to create a larger buffer and copies the existing nodes.

Sources: [src/physics_world.c:187]()

## Stable Handles and Indirection

Box2D uses a two-level indirection model. Users interact with `b2BodyId`, `b2ShapeId`, etc., which are stable handles. Internally, these IDs map to indices in contiguous arrays.

```mermaid
graph LR
    subgraph "User Space"
        Handle["b2BodyId<br/>(index, world, generation)"]
    end
    
    subgraph "Internal Storage"
        World["b2World"]
        IdPool["b2IdPool"]
        BodiesArray["b2Array<b2Body>"]
    end
    
    Handle -- "Maps to" --> IdPool
    IdPool -- "Provides index for" --> BodiesArray
    BodiesArray -- "Contains actual data" --> "b2Body"
```

This design allows Box2D to move data internally (e.g., for cache optimization or during "swap-and-pop" deletions) without invalidating the handles held by the user. For example, `b2World` manages `b2BodyIdPool` to allocate and free body IDs, which then correspond to indices in its `bodies` array [src/physics_world.c:191-193]().

Sources: [src/physics_world.c:40-65](), [src/physics_world.c:191-193]()

## Summary of Subsystems

- **Custom Allocators**: The entry point for all memory operations. Allows integration with engine-specific memory pools. For details, see [Custom Allocators](#8.1).
- **Internal Data Structures**: The implementation of SoA, bitsets, and free-list arrays that power the high-speed simulation. For details, see [Internal Data Structures](#8.2).
- **Arena Allocation**: Used for transient per-frame data, such as contact manifolds and temporary solver constraints, to avoid heap fragmentation.

Sources: [src/core.c:1-237](), [src/physics_world.c:1-30]()

---

