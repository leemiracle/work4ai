<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- LICENSE
- README.md
- TODO
- build/.gitignore
- docs/md/entity.md
- src/entt/entity/group.hpp
- src/entt/entity/registry.hpp
- src/entt/entity/view.hpp
- src/entt/entt.hpp
- test/CMakeLists.txt
- test/entt/entity/group.cpp
- test/entt/entity/registry.cpp
- test/entt/entity/view.cpp

</details>



## Purpose and Scope

EnTT is a header-only, modern C++ library (C++17+) that provides a fast and reliable entity-component system (ECS) along with supporting utilities for game development and high-performance applications. This document introduces the library's architecture, core features, and design principles.

For installation and basic usage instructions, see [Getting Started](#2). For detailed coverage of specific subsystems, see [Entity Component System (ECS)](#3), [Meta Reflection System](#4), [Signal and Event System](#5), [Core Utilities](#6), and [Advanced Features](#7).

**Sources:** [README.md:1-109](), [docs/md/entity.md:68-146]()

## Library Architecture

EnTT is organized as a collection of independent, composable modules built on a layered architecture. The library does not impose a main loop or control structure on user code—instead, it provides containers and utilities to be used as needed.

### System Organization

```mermaid
graph TB
    subgraph "Foundation Layer"
        CONFIG["config.h<br/>Build Configuration"]
        TYPE_INFO["type_info<br/>type_hash<br/>hashed_string"]
        TYPE_TRAITS["type_traits<br/>type_list<br/>entity traits"]
        ANY_CORE["basic_any<br/>Type Erasure"]
    end
    
    subgraph "Storage Infrastructure"
        SPARSE["basic_sparse_set<br/>Entity-Index Mapping"]
        STORAGE["basic_storage<br/>Component Storage"]
    end
    
    subgraph "ECS Core"
        REGISTRY["basic_registry<br/>Entity & Component Manager"]
        VIEW["basic_view<br/>Component Queries"]
        GROUP["basic_group<br/>Optimized Queries"]
    end
    
    subgraph "Meta System"
        META_CTX["meta_context<br/>Type Database"]
        META_TYPE["meta_type<br/>Type Reflection"]
        META_ANY["meta_any<br/>Type-Erased Values"]
    end
    
    subgraph "Signal System"
        DELEGATE["delegate<br/>Type-Erased Callable"]
        SIGH["sigh<br/>Signal Handler"]
        DISPATCHER["dispatcher<br/>Event Queue"]
    end
    
    CONFIG -.->TYPE_INFO
    CONFIG -.->TYPE_TRAITS
    CONFIG -.->ANY_CORE
    
    TYPE_INFO --> REGISTRY
    TYPE_INFO --> META_CTX
    TYPE_TRAITS --> SPARSE
    TYPE_TRAITS --> STORAGE
    ANY_CORE --> META_ANY
    
    SPARSE --> STORAGE
    STORAGE --> REGISTRY
    STORAGE --> SIGH
    
    REGISTRY --> VIEW
    REGISTRY --> GROUP
    
    DELEGATE --> SIGH
    SIGH --> DISPATCHER
    SIGH --> REGISTRY
    
    META_TYPE --> META_ANY
```

**Major Components:**

| Layer | Primary Classes | Purpose |
|-------|----------------|---------|
| Foundation | `type_info`, `type_hash`, `hashed_string`, `basic_any` | Type identification, hashing, and type erasure |
| Storage | `basic_sparse_set`, `basic_storage` | Efficient entity-component storage with O(1) lookup |
| ECS Core | `basic_registry`, `basic_view`, `basic_group` | Entity lifecycle and component query systems |
| Meta System | `meta_context`, `meta_type`, `meta_any` | Runtime reflection and type introspection |
| Signal System | `delegate`, `sigh`, `dispatcher` | Type-erased callbacks and event dispatch |

**Sources:** [src/entt/entt.hpp:1-69](), [src/entt/entity/registry.hpp:1-32](), [docs/md/entity.md:96-131]()

## Core Features

### Entity-Component System

The ECS implementation centers on `basic_registry`, which manages entities (represented by the `entity` type) and their associated components. Components can be any C++ type without constraints.

**Key Classes:**
- `basic_registry<Entity, Allocator>` [src/entt/entity/registry.hpp:238-1590]() - Central manager for entities and components
- `basic_view<Get, Exclude>` [src/entt/entity/view.hpp:221-222]() - Compile-time queries over component types
- `basic_group<Owned, Get, Exclude>` [src/entt/entity/group.hpp:256-257]() - Cache-optimized queries with ownership semantics
- `basic_sparse_set<Entity, Allocator>` [src/entt/entity/sparse_set.hpp]() - Underlying storage using sparse set data structure
- `basic_storage<Type, Entity, Allocator>` [src/entt/entity/storage.hpp]() - Typed component storage with paged allocation

```mermaid
graph LR
    USER["User Code"]
    REGISTRY["basic_registry"]
    STORAGE_POS["storage&lt;Position&gt;"]
    STORAGE_VEL["storage&lt;Velocity&gt;"]
    VIEW["basic_view"]
    GROUP["basic_group"]
    
    USER -->|"create()"| REGISTRY
    USER -->|"emplace&lt;T&gt;()"| REGISTRY
    USER -->|"view&lt;T...&gt;()"| REGISTRY
    USER -->|"group&lt;...&gt;()"| REGISTRY
    
    REGISTRY -->|manages| STORAGE_POS
    REGISTRY -->|manages| STORAGE_VEL
    REGISTRY -->|returns| VIEW
    REGISTRY -->|returns| GROUP
    
    VIEW -->|iterates| STORAGE_POS
    VIEW -->|iterates| STORAGE_VEL
    GROUP -->|optimized access| STORAGE_POS
    GROUP -->|optimized access| STORAGE_VEL
```

**Design Characteristics:**
- **Type-less:** No compile-time component list required—use `entt::registry` directly without template parameters
- **Sparse set based:** O(1) component lookup via paged sparse arrays mapped to dense packed arrays
- **Pay for what you use:** Groups provide higher performance at the cost of maintenance overhead; views have zero overhead

For detailed information on entity lifecycle, component operations, views, and groups, see [Entity Component System (ECS)](#3).

**Sources:** [src/entt/entity/registry.hpp:232-370](), [src/entt/entity/view.hpp:203-222](), [docs/md/entity.md:147-232]()

### Meta Reflection System

EnTT provides a non-intrusive runtime reflection system that allows registration and inspection of types, members, and functions without modifying original class definitions.

**Key Classes:**
- `meta_factory<Type>` [src/entt/meta/factory.hpp]() - Fluent API for type registration
- `meta_type` [src/entt/meta/meta.hpp]() - Handle to registered type with introspection capabilities
- `meta_any` [src/entt/meta/meta.hpp]() - Type-erased value container for reflected values
- `meta_context` [src/entt/meta/context.hpp]() - Global type registry database

```mermaid
graph TB
    USER_REG["User Registration Code"]
    FACTORY["meta_factory&lt;MyClass&gt;"]
    CONTEXT["meta_context<br/>Type Database"]
    USER_QUERY["User Query Code"]
    META_TYPE["meta_type"]
    META_ANY["meta_any"]
    
    USER_REG -->|"entt::meta&lt;MyClass&gt;()<br/>.type()<br/>.data()<br/>.func()"| FACTORY
    FACTORY -->|stores in| CONTEXT
    USER_QUERY -->|"entt::resolve&lt;MyClass&gt;()"| CONTEXT
    CONTEXT -->|returns| META_TYPE
    META_TYPE -->|"invoke()<br/>get()<br/>set()"| META_ANY
```

**Registration Example Structure:**
```cpp
entt::meta<MyClass>()
    .type("MyClass"_hs)
    .data<&MyClass::value>("value"_hs)
    .func<&MyClass::method>("method"_hs);
```

For detailed information on type registration, meta operations, and reflection capabilities, see [Meta Reflection System](#4).

**Sources:** [src/entt/meta/factory.hpp](), [src/entt/meta/meta.hpp](), [README.md:90]()

### Signal and Event System

EnTT includes a signal/slot mechanism and event dispatcher for reactive programming patterns. The system integrates with the ECS to provide lifecycle hooks for components.

**Key Classes:**
- `delegate<Ret(Args...)>` [src/entt/signal/delegate.hpp]() - Type-erased callable wrapper
- `sigh<Ret(Args...)>` [src/entt/signal/sigh.hpp]() - Signal handler managing multiple listeners
- `sink<Sig>` [src/entt/signal/sigh.hpp]() - Connection interface for attaching/detaching listeners
- `basic_dispatcher<Allocator>` [src/entt/signal/dispatcher.hpp]() - Event queue with trigger and enqueue modes

```mermaid
graph LR
    COMPONENT["Component Lifecycle"]
    STORAGE["basic_storage"]
    SIGH_CONSTRUCT["sigh on_construct"]
    SIGH_DESTROY["sigh on_destroy"]
    SIGH_UPDATE["sigh on_update"]
    SINK["sink"]
    USER_LISTENER["User Listener"]
    
    COMPONENT -->|emplace| STORAGE
    COMPONENT -->|erase| STORAGE
    COMPONENT -->|patch| STORAGE
    
    STORAGE -->|emits via| SIGH_CONSTRUCT
    STORAGE -->|emits via| SIGH_DESTROY
    STORAGE -->|emits via| SIGH_UPDATE
    
    USER_LISTENER -->|"connect()"| SINK
    SINK -->|provides access to| SIGH_CONSTRUCT
    SINK -->|provides access to| SIGH_DESTROY
    SINK -->|provides access to| SIGH_UPDATE
```

**Integration with ECS:**
- Each component storage contains `sigh` instances for `on_construct`, `on_destroy`, and `on_update` signals
- Signals fire automatically during component lifecycle operations
- Access via `registry.on_construct<Component>()`, returning a `sink` for connection management

For detailed information on delegates, signal handlers, and event dispatching, see [Signal and Event System](#5).

**Sources:** [src/entt/signal/sigh.hpp](), [src/entt/signal/delegate.hpp](), [docs/md/entity.md:339-411]()

### Core Utilities

The foundation layer provides essential utilities used throughout the library.

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `type_info` | [src/entt/core/type_info.hpp]() | Compile-time type identification with guaranteed uniqueness |
| `type_hash<T>` | [src/entt/core/type_info.hpp]() | FNV-1a hash computation for type identifiers |
| `hashed_string` | [src/entt/core/hashed_string.hpp]() | Compile-time string hashing using `operator""_hs` |
| `basic_any<Size>` | [src/entt/core/any.hpp]() | Type-erased container with small buffer optimization |
| `type_list<Types...>` | [src/entt/core/type_traits.hpp]() | Compile-time type manipulation utilities |

**Type Identification Flow:**
```mermaid
graph LR
    TYPE["C++ Type T"]
    TYPE_ID["type_id&lt;T&gt;()"]
    TYPE_INFO["type_info"]
    HASH["hash()"]
    ID["id_type value"]
    
    TYPE -->|"compile-time"| TYPE_ID
    TYPE_ID -->|returns| TYPE_INFO
    TYPE_INFO -->|"hash()"| HASH
    HASH -->|produces| ID
```

For detailed information on type identification, type erasure, and metaprogramming utilities, see [Core Utilities](#6).

**Sources:** [src/entt/core/type_info.hpp](), [src/entt/core/any.hpp](), [src/entt/core/type_traits.hpp]()

## Design Principles

### Header-Only Architecture

EnTT is distributed as header files with no separate compilation required. Including `<entt/entt.hpp>` provides access to all library features, while individual headers like `<entt/entity/registry.hpp>` allow selective inclusion.

**Sources:** [README.md:198-215](), [src/entt/entt.hpp:1-69]()

### Type-Less Design

The registry does not require users to specify component types at compile time or runtime. No bitsets or type registrations are needed:

```cpp
entt::registry registry;  // No template parameters
registry.emplace<Position>(entity, x, y);  // Components used on-demand
```

This contrasts with template-heavy designs like `registry<Position, Velocity, ...>`.

**Sources:** [docs/md/entity.md:76-95]()

### Pay Per Use

The library provides multiple access patterns with different performance characteristics:

| Feature | Cost | Benefit |
|---------|------|---------|
| `basic_view` | Zero maintenance overhead | Flexible iteration with on-the-fly filtering |
| `basic_group` (non-owning) | Maintenance of entity list | Tightly packed entity iteration |
| `basic_group` (owning) | Maintenance + element swapping | Contiguous component data (SoA) for cache locality |

Users choose the appropriate level based on performance requirements.

**Sources:** [docs/md/entity.md:108-122]()

### Storage-Based Model

Components are stored in independent pools managed by `basic_storage` instances. The registry acts as a coordinator rather than a monolithic container:

```mermaid
graph TB
    REGISTRY["basic_registry"]
    POOLS["dense_map&lt;id_type, storage_ptr&gt;"]
    STORAGE_A["storage&lt;ComponentA&gt;"]
    STORAGE_B["storage&lt;ComponentB&gt;"]
    STORAGE_C["storage&lt;ComponentC&gt;"]
    
    REGISTRY -->|"contains"| POOLS
    POOLS -->|"id_A"| STORAGE_A
    POOLS -->|"id_B"| STORAGE_B
    POOLS -->|"id_C"| STORAGE_C
```

Each storage is:
- Independently extensible via static mixins [docs/md/entity.md:103-106]()
- Customizable through specialization [src/entt/entity/storage.hpp]()
- Optionally disableable (e.g., signal support can be removed)

**Sources:** [src/entt/entity/registry.hpp:243-276](), [docs/md/entity.md:96-107]()

### All-or-Nothing Access

A `T **` pointer to all component instances is always available through storage's `raw()` method. Many algorithms and tools are designed around direct array access for maximum performance.

**Sources:** [docs/md/entity.md:124-131]()

## Integration and Usage

### Basic Integration

EnTT requires only C++17 support. Include the main header:

```cpp
#include <entt/entt.hpp>
```

Or include specific modules:

```cpp
#include <entt/entity/registry.hpp>  // ECS only
#include <entt/meta/factory.hpp>     // Reflection only
#include <entt/signal/sigh.hpp>      // Signals only
```

**CMake Integration:**

```cmake
find_package(EnTT REQUIRED)
target_link_libraries(my_target PRIVATE EnTT::EnTT)
```

**Sources:** [README.md:198-242](), [CMakeLists.txt:82-115]()

### Typical Usage Pattern

```mermaid
graph TB
    CREATE["Create Registry<br/>entt::registry registry"]
    ENTITY["Create Entities<br/>auto entity = registry.create()"]
    COMPONENT["Add Components<br/>registry.emplace&lt;Position&gt;(entity, x, y)"]
    QUERY["Query Entities<br/>auto view = registry.view&lt;Position, Velocity&gt;()"]
    ITERATE["Iterate and Process<br/>for(auto [entity, pos, vel] : view.each())"]
    UPDATE["Update Components<br/>pos.x += vel.dx"]
    
    CREATE --> ENTITY
    ENTITY --> COMPONENT
    COMPONENT --> QUERY
    QUERY --> ITERATE
    ITERATE --> UPDATE
    UPDATE --> QUERY
```

**Minimal Example:**
1. Create a `basic_registry` instance [src/entt/entity/registry.hpp:329-338]()
2. Generate entities with `create()` [src/entt/entity/registry.hpp:502-532]()
3. Attach components using `emplace<T>()` [src/entt/entity/registry.hpp:607-611]()
4. Query with `view<T...>()` or `group<...>()` [src/entt/entity/registry.hpp:1048-1107]()
5. Iterate using range-for or `.each()` [src/entt/entity/view.hpp:633-636]()

For complete usage examples and API details, see [Getting Started](#2).

**Sources:** [README.md:110-157](), [test/entt/entity/registry.cpp:100-249]()

## Performance Characteristics

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Entity creation | O(1) amortized | Free-list reuse with version increment |
| Component add/remove | O(1) | Direct sparse array access |
| Component lookup | O(1) | Sparse set index mapping |
| View iteration | O(N) | N = entities in smallest component set |
| Group iteration | O(M) | M = entities matching all criteria (pre-filtered) |
| Group owned access | O(1) per entity | Contiguous SoA layout |

**Sources:** [docs/md/entity.md:113-122](), System diagrams

## Platform Support

EnTT is header-only and platform-agnostic. It is used in production in:
- **Minecraft** (all platforms) [README.md:20-22]()
- **ArcGIS Runtime SDKs** [README.md:21]()
- Cross-platform game engines and applications

The library is DLL-friendly and supports boundary crossing [README.md:102-103]().

**Sources:** [README.md:105-108](), [README.md:20-24]()

---

**Next Steps:**
- For installation instructions, build configuration, and first examples, see [Getting Started](#2)
- For detailed ECS concepts and API reference, see [Entity Component System (ECS)](#3)
- For reflection system usage, see [Meta Reflection System](#4)
- For reactive programming with signals, see [Signal and Event System](#5)
- For advanced features like process scheduling and resource management, see [Advanced Features](#7)

---

