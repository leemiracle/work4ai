<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 7 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- LICENSE
- README.md
- build/.gitignore
- src/entt/entt.hpp
- src/entt/process/fwd.hpp
- src/entt/process/process.hpp
- src/entt/process/scheduler.hpp
- test/CMakeLists.txt
- test/entt/process/process.cpp
- test/entt/process/scheduler.cpp

</details>



## Purpose and Scope

This document covers additional systems and utilities in EnTT beyond the core Entity Component System, Meta Reflection, and Signal/Event systems. These specialized features provide solutions for common game development and application patterns, including:

- **Process and Task Scheduling**: Cooperative state machines for managing time-based operations (detailed in [7.1](#7.1))
- **Resource Management**: Caching, loading, and lifetime management of resources
- **Graph Utilities**: Data structures for graph algorithms and visualization
- **Service Locator**: Minimal dependency injection pattern
- **Static Polymorphism**: Type-erased polymorphism without virtual functions
- **Container Utilities**: High-performance specialized containers

For core ECS functionality, see [Entity Component System](#3). For runtime reflection, see [Meta Reflection System](#4). For reactive programming, see [Signal and Event System](#5).

---

## Advanced Systems Architecture

The following diagram shows how advanced features integrate with EnTT's core systems:

```mermaid
graph TB
    subgraph "Core Foundation"
        Registry["registry<br/>ECS Core"]
        Meta["meta_context<br/>Reflection"]
        Signals["sigh/dispatcher<br/>Events"]
    end
    
    subgraph "Advanced Features"
        Process["basic_process<br/>State Machine"]
        Scheduler["basic_scheduler<br/>Process Manager"]
        Cache["basic_resource_cache<br/>Resource Storage"]
        Loader["basic_resource_loader<br/>Resource Factory"]
        Handle["basic_resource_handle<br/>Resource Reference"]
        Locator["service_locator<br/>Dependency Injection"]
        Poly["poly<br/>Type Erasure"]
        Graph["adjacency_matrix<br/>flow<br/>Graph Structures"]
        Containers["dense_map<br/>dense_set<br/>table"]
    end
    
    subgraph "Supporting Infrastructure"
        TypeInfo["type_info<br/>Type Identity"]
        Any["basic_any<br/>Type Erasure"]
        CompressedPair["compressed_pair<br/>Memory Optimization"]
    end
    
    Process --> CompressedPair
    Scheduler --> Process
    Scheduler --> CompressedPair
    
    Cache --> Handle
    Cache --> Loader
    Handle --> Any
    
    Locator --> Any
    
    Poly --> TypeInfo
    Poly --> Any
    
    Graph --> Registry
    
    Containers --> TypeInfo
    
    Registry -.used by.-> Graph
    Registry -.used by.-> Scheduler
    
    Meta -.reflected by.-> Process
    Meta -.reflected by.-> Cache
    
    Signals -.integrated with.-> Scheduler
```

**Sources:** [README.md:78-98](), [src/entt/entt.hpp:1-68]()

---

## System Components Overview

| System | Primary Classes | Purpose | Section |
|--------|----------------|---------|---------|
| Process/Scheduling | `basic_process`, `basic_scheduler` | Cooperative task execution with state management | [7.1](#7.1) |
| Resource Management | `basic_resource_cache`, `basic_resource_loader`, `basic_resource_handle` | Asset lifecycle and dependency management | Below |
| Graph Utilities | `adjacency_matrix`, `basic_flow`, `dot` | Graph algorithms and visualization | Below |
| Service Locator | `service_locator` | Global service access pattern | Below |
| Static Polymorphism | `poly` | Runtime polymorphism without inheritance | Below |
| Containers | `dense_map`, `dense_set`, `table` | Specialized data structures | Below |

---

## Process and Task Scheduling

EnTT provides a cooperative scheduling system for managing time-based state machines. This is covered in detail in [Process and Task Scheduling](#7.1).

### Quick Overview

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> running: tick()
    running --> running: update()
    running --> paused: pause()
    paused --> running: unpause()
    running --> succeeded: succeed()
    running --> failed: fail()
    running --> aborted: abort()
    succeeded --> finished: auto
    failed --> rejected: auto
    aborted --> rejected: auto
    finished --> [*]
    rejected --> [*]
```

**Key Components:**
- `basic_process<Delta, Allocator>`: Base class for state machines at [src/entt/process/process.hpp:72-288]()
- `basic_scheduler<Delta, Allocator>`: Manages process execution at [src/entt/process/scheduler.hpp:36-223]()
- Type aliases: `process` and `scheduler` for `std::uint32_t` delta type at [src/entt/process/fwd.hpp:13-19]()

**State Machine Operations:**
- `tick(delta, data)`: Advances process state
- `succeed()`, `fail()`, `abort()`: Terminate with different outcomes
- `pause()`, `unpause()`: Control execution flow
- `then<Type>(args...)`: Chain successor processes

See [Process and Task Scheduling](#7.1) for detailed documentation.

**Sources:** [src/entt/process/process.hpp:23-288](), [src/entt/process/scheduler.hpp:16-223](), [src/entt/process/fwd.hpp:1-23]()

---

## Resource Management System

EnTT provides a resource management framework for loading, caching, and lifetime management of assets.

### Architecture

```mermaid
graph LR
    subgraph "User Code"
        UC["Application"]
    end
    
    subgraph "Resource System"
        Cache["basic_resource_cache<Resource>"]
        Loader["basic_resource_loader<Resource>"]
        Handle["basic_resource_handle<Resource>"]
    end
    
    subgraph "Storage"
        Map["dense_map<id_type, Resource>"]
        Any["entt::any<br/>Type-erased storage"]
    end
    
    UC -->|"load(id)"| Cache
    UC -->|"handle(id)"| Handle
    Cache -->|"uses"| Loader
    Cache -->|"stores in"| Map
    Handle -->|"references"| Cache
    Loader -->|"creates"| Resource["Resource Instance"]
    Map -->|"holds"| Resource
```

### Resource Cache

The `basic_resource_cache` template manages resource instances:

**Location:** [src/entt/resource/cache.hpp]()

**Key Operations:**
- `load(id, args...)`: Load resource using registered loader
- `reload(id, args...)`: Force reload of existing resource
- `handle(id)`: Get handle to resource
- `contains(id)`: Check if resource exists
- `discard(id)`: Remove resource from cache

### Resource Loader

Custom loaders implement the loading logic:

**Location:** [src/entt/resource/loader.hpp]()

Loaders must provide:
```cpp
std::shared_ptr<Resource> operator()(Args&&... args) const
```

### Resource Handle

The `basic_resource_handle` provides RAII-based access:

**Location:** [src/entt/resource/resource.hpp]()

**Characteristics:**
- Automatic lifetime management
- Pointer-like interface
- Dereference to access resource
- Implicit conversion to bool for validity checks

**Sources:** [src/entt/entt.hpp:61-63](), [README.md:94]()

---

## Graph Utilities

EnTT includes graph data structures and algorithms for workflow management and dependency resolution.

### Graph Components

```mermaid
graph TB
    subgraph "Graph Structures"
        AdjMatrix["adjacency_matrix<Category>"]
        Flow["basic_flow<Allocator>"]
        Dot["dot<Writer>"]
    end
    
    subgraph "Use Cases"
        Deps["Dependency<br/>Resolution"]
        Sched["Task<br/>Scheduling"]
        Viz["GraphViz<br/>Output"]
    end
    
    subgraph "Integration"
        Registry["registry<br/>Entity references"]
        Organizer["organizer<br/>System ordering"]
    end
    
    AdjMatrix --> Deps
    Flow --> Sched
    Dot --> Viz
    
    Flow --> Registry
    Organizer --> Flow
```

### Adjacency Matrix

**Location:** [src/entt/graph/adjacency_matrix.hpp]()

Provides O(1) edge queries for dense graphs:
- `insert(vertex_lhs, vertex_rhs)`: Add directed edge
- `erase(vertex_lhs, vertex_rhs)`: Remove edge  
- `contains(vertex_lhs, vertex_rhs)`: Check edge existence
- `out_edges(vertex)`: Iterate outgoing edges
- `in_edges(vertex)`: Iterate incoming edges

### Flow Graph

**Location:** [src/entt/graph/flow.hpp]()

Builds execution graphs for optimal task scheduling:
- `basic_flow<Allocator>`: Manages task dependencies
- `bind<Candidate>(reg)`: Register callable as task node
- `sync()`: Build graph from dependencies
- Can be used with `organizer` for system scheduling

### DOT Export

**Location:** [src/entt/graph/dot.hpp]()

Exports graphs to GraphViz DOT format for visualization:
```cpp
template<typename Writer>
class dot;
```

**Sources:** [src/entt/entt.hpp:41-43](), [README.md:88]()

---

## Service Locator

The service locator provides global access to services without explicit dependency passing.

### Architecture

```mermaid
graph TB
    subgraph "Service Locator Pattern"
        Locator["service_locator<Service>"]
        Storage["entt::any<br/>Service instance"]
    end
    
    subgraph "Lifecycle"
        Alloc["allocate_emplace<Type>()"]
        Ref["ref<Type>()"]
        Value["value<Type>()"]
        Reset["reset()"]
    end
    
    subgraph "Consumers"
        System1["System A"]
        System2["System B"]
        System3["System C"]
    end
    
    Alloc --> Locator
    Ref --> Locator
    Value --> Locator
    Reset --> Locator
    
    Locator --> Storage
    
    System1 -.get.-> Locator
    System2 -.get.-> Locator
    System3 -.get.-> Locator
```

### Service Locator Interface

**Location:** [src/entt/locator/locator.hpp]()

**Key Operations:**
- `allocate_emplace<Type>(args...)`: Create service instance
- `ref<Type>(instance)`: Register external reference
- `value<Type>(instance)`: Register value copy
- `get()`: Access current service
- `reset()`: Clear service

**Characteristics:**
- Header-only implementation
- Thread-local or global storage (configuration dependent)
- Type-safe access through template parameters
- Minimal overhead using `entt::any` for type erasure

**Sources:** [src/entt/entt.hpp:44](), [README.md:89]()

---

## Static Polymorphism (Poly)

The `poly` system provides runtime polymorphism without inheritance or vtables.

### Concept-Based Polymorphism

```mermaid
graph TB
    subgraph "Poly System"
        Poly["poly<Concept>"]
        Storage["entt::any<br/>Concrete type"]
        VTable["Static vtable"]
    end
    
    subgraph "Concept Definition"
        Concept["struct Concept<Base, Impl>"]
        Members["Member functions<br/>as static dispatch"]
    end
    
    subgraph "Concrete Types"
        TypeA["ConcreteA"]
        TypeB["ConcreteB"]
        TypeC["ConcreteC"]
    end
    
    Concept --> Poly
    VTable --> Poly
    
    TypeA -.stored in.-> Storage
    TypeB -.stored in.-> Storage
    TypeC -.stored in.-> Storage
    
    Storage --> Poly
    
    Poly -->|"call(args)"| VTable
    VTable -->|"dispatch"| Storage
```

### Poly Interface

**Location:** [src/entt/poly/poly.hpp]()

**Usage Pattern:**
1. Define concept with required operations as static members
2. Create `poly<Concept>` instance
3. Assign any type implementing the concept
4. Call operations through uniform interface

**Characteristics:**
- No inheritance required for concrete types
- Compile-time concept validation
- Small buffer optimization for storage
- Type erasure using `entt::any`

**Sources:** [src/entt/entt.hpp:58](), [README.md:91]()

---

## Container Utilities

EnTT provides specialized containers optimized for game development use cases.

### Container Types

```mermaid
graph TB
    subgraph "Container Family"
        DenseMap["dense_map<Key, Value>"]
        DenseSet["dense_set<Value>"]
        Table["table<Key, Value>"]
    end
    
    subgraph "Underlying Structure"
        SparseSet["sparse_set<br/>Entity indexing"]
        Paged["Paged allocation"]
    end
    
    subgraph "Features"
        FastLookup["O(1) lookup"]
        StableIter["Stable iteration"]
        CacheFriendly["Cache-friendly<br/>packed data"]
    end
    
    DenseMap --> SparseSet
    DenseSet --> SparseSet
    Table --> SparseSet
    
    SparseSet --> Paged
    
    DenseMap --> FastLookup
    DenseMap --> StableIter
    DenseMap --> CacheFriendly
    
    DenseSet --> FastLookup
    DenseSet --> StableIter
    DenseSet --> CacheFriendly
    
    Table --> FastLookup
    Table --> StableIter
    Table --> CacheFriendly
```

### Dense Map

**Location:** [src/entt/container/dense_map.hpp]()

Sparse set-based hash map with:
- O(1) insertion, deletion, lookup
- Stable iteration order
- Packed value storage for cache efficiency
- Compatible with standard map interface

### Dense Set

**Location:** [src/entt/container/dense_set.hpp]()

Sparse set-based hash set with:
- O(1) operations
- Efficient iteration
- Paged memory allocation
- Standard set-like interface

### Table

**Location:** [src/entt/container/table.hpp]()

Multi-column table structure:
- Row-based access pattern
- Type-safe column access
- Efficient bulk operations
- Useful for database-like operations

**Sources:** [src/entt/entt.hpp:8-10](), [README.md:92]()

---

## Configuration and Integration

### Build Configuration

EnTT's advanced features can be configured through CMake options and compile-time macros.

**Location:** [CMakeLists.txt:1-359]()

**Key Build Options:**
- `ENTT_USE_LIBCPP`: Use libc++ standard library
- `ENTT_USE_SANITIZER`: Enable address/undefined behavior sanitizers
- `ENTT_USE_CLANG_TIDY`: Enable static analysis
- `ENTT_INCLUDE_HEADERS`: Add all headers to target
- `ENTT_INCLUDE_NATVIS`: Include Visual Studio debugger visualizations
- `ENTT_BUILD_TESTING`: Build test suite
- `ENTT_BUILD_BENCHMARK`: Build benchmarks
- `ENTT_BUILD_DOCS`: Build documentation

### Compile-Time Configuration

**Location:** [src/entt/config/config.h]()

Configuration macros control:
- Entity ID types
- Allocation policies  
- Mixin system behavior
- API export/import for DLL boundaries
- Standard library compatibility

### Integration with Core Systems

Advanced features leverage core utilities:

| Advanced Feature | Core Dependencies | Purpose |
|-----------------|------------------|---------|
| `basic_process` | `compressed_pair`, `type_traits` | Memory optimization, type safety |
| `basic_scheduler` | `compressed_pair`, allocators | Container management |
| `basic_resource_cache` | `dense_map`, `type_info` | Storage and type identity |
| `poly` | `basic_any`, `type_info` | Type erasure and dispatch |
| Graph utilities | `entity` types, `organizer` | ECS integration |
| Containers | `sparse_set` internals | Shared implementation |

**Sources:** [CMakeLists.txt:22-358](), [src/entt/config/config.h]()

---

## Summary

EnTT's advanced features extend the library beyond its ECS core to provide:

1. **Process Scheduling**: Cooperative state machines for time-based logic (see [7.1](#7.1))
2. **Resource Management**: Asset loading, caching, and lifetime control
3. **Graph Utilities**: Dependency resolution and workflow visualization
4. **Service Locator**: Global service access with minimal coupling
5. **Static Polymorphism**: Type-safe runtime polymorphism without inheritance
6. **Specialized Containers**: High-performance data structures

These systems integrate seamlessly with the core ECS ([3](#3)), reflection system ([4](#4)), and signal/event system ([5](#5)), while maintaining EnTT's design principles of header-only implementation, pay-for-what-you-use performance, and modern C++ idioms.

**Sources:** [README.md:74-98](), [src/entt/entt.hpp:1-68]()

---

