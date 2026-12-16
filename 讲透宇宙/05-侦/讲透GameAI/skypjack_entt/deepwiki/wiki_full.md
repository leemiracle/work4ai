# Page: Overview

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

# Page: Getting Started

# Getting Started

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

This page covers the installation of EnTT and demonstrates basic usage of its Entity-Component System (ECS). By the end of this page, you will understand how to integrate EnTT into your project and perform fundamental operations such as creating entities, attaching components, and accessing component data.

For detailed information about the ECS architecture and advanced features, see [Entity Component System (ECS)](#3). For reflection and runtime type operations, see [Meta Reflection System](#4).

---

## Requirements

EnTT requires a C++17-compliant compiler. The library is header-only and does not require linking against any binaries. Optional dependencies include:

| Requirement | Version | Purpose |
|------------|---------|---------|
| C++ Compiler | C++17 or later | Required for compilation |
| CMake | 3.15.7 or later | Optional build system integration |
| Doxygen | 1.8 or later | Optional documentation generation |

Sources: [README.md:217-226](), [CMakeLists.txt:3]()

---

## Installation Options

EnTT provides multiple integration methods to suit different project structures:

```mermaid
graph TB
    subgraph "Installation Methods"
        HO["Header-Only<br/>Include entt.hpp"]
        CM["CMake Integration<br/>find_package or add_subdirectory"]
        PKG["Package Managers<br/>vcpkg, Conan, Homebrew"]
    end
    
    subgraph "Project Integration"
        INC["Include Directories<br/>-I flag to src/"]
        LINK["Link Target<br/>EnTT::EnTT"]
        INSTALL["System Install<br/>/usr/local/include"]
    end
    
    HO --> INC
    CM --> LINK
    PKG --> INSTALL
    
    INC --> APP["Your Application"]
    LINK --> APP
    INSTALL --> APP
```

Sources: [README.md:196-243](), [CMakeLists.txt:86-96]()

### Header-Only Integration

The simplest approach is to include the library directly:

```cpp
#include <entt/entt.hpp>
```

For projects that only need the ECS functionality:

```cpp
#include <entt/entity/registry.hpp>
```

Add the `src` directory to your compiler's include path using the `-I` flag.

Sources: [README.md:198-215]()

### CMake Integration

EnTT provides a `CMake` target for seamless integration:

```cmake
# Using find_package (if EnTT is installed)
find_package(EnTT REQUIRED)
target_link_libraries(your_target PRIVATE EnTT::EnTT)

# Using add_subdirectory (if EnTT is a submodule)
add_subdirectory(external/entt)
target_link_libraries(your_target PRIVATE EnTT::EnTT)

# Using FetchContent
include(FetchContent)
FetchContent_Declare(
    entt
    GIT_REPOSITORY https://github.com/skypjack/entt.git
    GIT_TAG v3.x.x
)
FetchContent_MakeAvailable(entt)
target_link_libraries(your_target PRIVATE EnTT::EnTT)
```

The library defines the `EnTT::EnTT` alias target that automatically sets up include directories and compiler features.

Sources: [README.md:232-248](), [CMakeLists.txt:86-96]()

### Package Managers

EnTT is available through several package managers:

| Package Manager | Installation Command |
|----------------|---------------------|
| **vcpkg** | `vcpkg install entt` |
| **Conan** | Add `entt/3.x.x` to `conanfile.txt` |
| **Homebrew** | `brew install skypjack/entt/entt` |
| **Bazel** | `bazel_dep(name = "entt", version = "3.12.2")` |

Sources: [README.md:257-333]()

---

## Core Concepts Overview

EnTT's ECS architecture consists of three primary elements:

```mermaid
graph LR
    subgraph "ECS Components"
        E["Entity<br/>entt::entity<br/>Opaque identifier (uint32_t)"]
        C["Component<br/>Any C++ type<br/>Data without constraints"]
        S["System<br/>Plain functions/lambdas<br/>Logic over components"]
    end
    
    subgraph "Central Manager"
        R["basic_registry<br/>src/entt/entity/registry.hpp<br/>Manages entities & components"]
    end
    
    E --> R
    C --> R
    S -.operates on.-> R
    
    R --> STOR["Component Storages<br/>basic_storage<T><br/>Dense arrays per type"]
```

Sources: [docs/md/entity.md:132-146](), [src/entt/entity/registry.hpp:232-238]()

### Entities

An entity is a lightweight identifier represented by `entt::entity` (a `uint32_t` wrapper). Entities contain:
- **Entity ID**: 20 bits identifying the entity
- **Version**: 12 bits tracking reuse/recycling

Sources: [docs/md/entity.md:135-136](), [src/entt/entity/registry.hpp:308]()

### Components

Components are plain C++ types with no restrictions. They can be:
- Aggregate types (structs without constructors)
- Class types with constructors
- Empty types (tags)
- Non-movable types

Sources: [docs/md/entity.md:137-138]()

### Registry

The `basic_registry` class (aliased as `entt::registry` for `entt::entity`) is the central manager that:
- Creates and destroys entities
- Assigns and removes components
- Provides views and groups for iteration
- Emits lifecycle signals

Sources: [src/entt/entity/registry.hpp:237-238](), [docs/md/entity.md:147-153]()

---

## Basic Usage Example

### Creating a Registry and Entities

```mermaid
graph TB
    START["Start Program"] --> CREATE_REG["Create Registry<br/>entt::registry registry"]
    CREATE_REG --> CREATE_ENT["Create Entity<br/>auto entity = registry.create()"]
    CREATE_ENT --> ADD_COMP["Add Components<br/>registry.emplace<position>(entity, x, y)<br/>registry.emplace<velocity>(entity, dx, dy)"]
    ADD_COMP --> ACCESS["Access Components<br/>auto& pos = registry.get<position>(entity)"]
    ACCESS --> UPDATE["Modify Components<br/>pos.x += 1.0f"]
    UPDATE --> QUERY["Query Entities<br/>auto view = registry.view<position, velocity>()"]
    QUERY --> ITERATE["Iterate View<br/>for(auto entity : view) { ... }"]
    ITERATE --> DESTROY["Destroy Entity<br/>registry.destroy(entity)"]
    DESTROY --> END["End Program"]
```

Sources: [test/entt/entity/registry.cpp:100-249](), [README.md:112-157]()

### Step 1: Define Component Types

Components are ordinary C++ structs:

```cpp
struct position {
    float x;
    float y;
};

struct velocity {
    float dx;
    float dy;
};
```

These types require no inheritance or special registration. The registry detects aggregate types and uses aggregate initialization automatically.

Sources: [README.md:115-123](), [docs/md/entity.md:229-231]()

### Step 2: Create Registry and Entities

The registry is instantiated as a local or member variable:

```cpp
entt::registry registry;

// Create a single entity
auto entity = registry.create();

// Create multiple entities at once
std::array<entt::entity, 10> entities;
registry.create(entities.begin(), entities.end());
```

Entity creation returns an `entt::entity` identifier. The `create` function has multiple overloads:
- **`create()`**: Creates a new entity or recycles a destroyed one
- **`create(hint)`**: Attempts to use the provided identifier if available
- **`create(first, last)`**: Creates multiple entities in a range

Sources: [src/entt/entity/registry.hpp:500-532](), [test/entt/entity/registry.cpp:118-120]()

### Step 3: Assign Components

Components are assigned using the `emplace` function:

```cpp
registry.emplace<position>(entity, 0.f, 0.f);
registry.emplace<velocity>(entity, 1.f, 1.f);

// Alternative: emplace returns a reference
auto& vel = registry.emplace<velocity>(entity);
vel.dx = 0.5f;
vel.dy = 0.5f;
```

The `emplace` function constructs the component in-place, forwarding arguments to the component's constructor or using aggregate initialization.

Sources: [src/entt/entity/registry.hpp:607-611](), [docs/md/entity.md:219-227]()

### Step 4: Access Component Data

Components are retrieved using `get` or `try_get`:

```cpp
// get: assumes entity has the component (undefined behavior if not)
auto& pos = registry.get<position>(entity);
pos.x += 1.0f;

// get multiple components at once
auto [pos, vel] = registry.get<position, velocity>(entity);

// try_get: returns nullptr if component doesn't exist
if(auto* vel = registry.try_get<velocity>(entity)) {
    vel->dx *= 0.99f;
}

// check component existence
if(registry.all_of<position, velocity>(entity)) {
    // entity has both components
}
```

Sources: [src/entt/entity/registry.hpp:904-922](), [src/entt/entity/registry.hpp:955-973]()

### Step 5: Query and Iterate Entities

Views provide efficient iteration over entities with specific components:

```cpp
auto view = registry.view<position, velocity>();

// Iterate with callback
view.each([](auto entity, position& pos, velocity& vel) {
    pos.x += vel.dx;
    pos.y += vel.dy;
});

// Range-based for loop
for(auto [entity, pos, vel]: view.each()) {
    pos.x += vel.dx;
    pos.y += vel.dy;
}

// Iterator access
for(auto entity: view) {
    auto& pos = view.get<position>(entity);
    auto& vel = view.get<velocity>(entity);
    pos.x += vel.dx;
    pos.y += vel.dy;
}
```

Views do not own data and are lightweight to create. They automatically select the smallest component storage for optimal iteration.

Sources: [README.md:125-144](), [src/entt/entity/view.hpp:619-649]()

### Step 6: Update and Remove Components

Components can be modified or removed:

```cpp
// Replace: construct new instance in-place
registry.replace<position>(entity, 10.f, 20.f);

// Patch: modify in-place with callback
registry.patch<position>(entity, [](auto& pos) {
    pos.x = 0.f;
    pos.y = 0.f;
});

// Emplace or replace: assign regardless of existence
registry.emplace_or_replace<velocity>(entity, 2.f, 2.f);

// Remove component (returns count removed)
registry.remove<velocity>(entity);

// Erase component (assumes it exists)
registry.erase<position>(entity);
```

Sources: [src/entt/entity/registry.hpp:702-790](), [docs/md/entity.md:254-306]()

### Step 7: Destroy Entities

Entities are destroyed using the `destroy` function:

```cpp
// Destroy single entity (removes all components)
registry.destroy(entity);

// Destroy range of entities
std::vector<entt::entity> to_destroy;
registry.destroy(to_destroy.begin(), to_destroy.end());

// Clear all entities
registry.clear();
```

Destruction automatically removes all components and recycles the entity identifier with an incremented version.

Sources: [src/entt/entity/registry.hpp:544-590](), [docs/md/entity.md:166-168]()

---

## Complete Example Program

```cpp
#include <entt/entt.hpp>
#include <iostream>

struct position {
    float x;
    float y;
};

struct velocity {
    float dx;
    float dy;
};

void update(entt::registry& registry) {
    auto view = registry.view<position, velocity>();
    
    for(auto [entity, pos, vel]: view.each()) {
        pos.x += vel.dx;
        pos.y += vel.dy;
    }
}

int main() {
    entt::registry registry;
    
    // Create entities
    for(auto i = 0u; i < 10u; ++i) {
        const auto entity = registry.create();
        registry.emplace<position>(entity, i * 1.f, i * 1.f);
        
        // Only even entities get velocity
        if(i % 2 == 0) {
            registry.emplace<velocity>(entity, i * 0.1f, i * 0.1f);
        }
    }
    
    // Update moving entities
    update(registry);
    
    // Query and display
    auto view = registry.view<const position, const velocity>();
    std::cout << "Moving entities: " << view.size_hint() << std::endl;
    
    for(auto [entity, pos, vel]: view.each()) {
        std::cout << "Entity " << entt::to_integral(entity) 
                  << " at (" << pos.x << ", " << pos.y << ")" << std::endl;
    }
    
    return 0;
}
```

This example demonstrates:
- Registry creation
- Entity creation in a loop
- Conditional component assignment
- View creation for iteration
- Component access with `const` correctness
- Using `entt::to_integral` to convert entity identifiers

Sources: [README.md:112-157](), [test/entt/entity/registry.cpp:100-249]()

---

## Registry Architecture

The following diagram illustrates how the registry manages entities and components:

```mermaid
graph TB
    subgraph "basic_registry"
        REG["Registry Instance<br/>src/entt/entity/registry.hpp:237-238"]
        POOLS["Pool Container<br/>dense_map<id_type, shared_ptr<storage>>"]
        ENTITIES["Entity Storage<br/>basic_sparse_set<Entity>"]
    end
    
    subgraph "Component Storages"
        STOR_POS["storage<position><br/>Component pool"]
        STOR_VEL["storage<velocity><br/>Component pool"]
        STOR_N["storage<T><br/>Additional pools"]
    end
    
    subgraph "Storage Implementation"
        SPARSE["Sparse Array<br/>Entity → Index<br/>Paged allocation"]
        PACKED["Packed Array<br/>Dense entity list"]
        PAYLOAD["Payload Array<br/>Component instances"]
    end
    
    REG --> POOLS
    REG --> ENTITIES
    
    POOLS --> STOR_POS
    POOLS --> STOR_VEL
    POOLS --> STOR_N
    
    STOR_POS --> SPARSE
    STOR_POS --> PACKED
    STOR_POS --> PAYLOAD
    
    ENTITIES -.manages.-> ENT1["entity{id=0, ver=0}"]
    ENTITIES -.manages.-> ENT2["entity{id=1, ver=0}"]
    ENTITIES -.manages.-> ENT3["entity{id=2, ver=0}"]
```

Sources: [src/entt/entity/registry.hpp:237-277](), [src/entt/entity/storage.hpp]()

**Key Points:**

1. **Registry**: Central manager that holds a map of component storages indexed by type hash
2. **Entity Storage**: Special storage that tracks all entity identifiers and their versions
3. **Component Storages**: One `storage<T>` instance per component type, created on-demand
4. **Sparse Set**: Each storage uses a sparse set data structure for O(1) lookups and cache-friendly iteration

Sources: [src/entt/entity/registry.hpp:243-277](), [src/entt/entity/sparse_set.hpp]()

---

## Common Operations Reference

| Operation | Function | Description |
|-----------|----------|-------------|
| **Create entity** | `create()` | Returns new or recycled entity |
| **Destroy entity** | `destroy(entity)` | Removes all components and recycles ID |
| **Check validity** | `valid(entity)` | Returns `true` if entity exists |
| **Add component** | `emplace<T>(entity, args...)` | Constructs component with arguments |
| **Get component** | `get<T>(entity)` | Returns reference (UB if missing) |
| **Try get component** | `try_get<T>(entity)` | Returns pointer or `nullptr` |
| **Check component** | `all_of<T...>(entity)` | Returns `true` if entity has all types |
| **Remove component** | `remove<T>(entity)` | Removes component if present (safe) |
| **Erase component** | `erase<T>(entity)` | Removes component (assumes exists) |
| **Create view** | `view<T...>()` | Returns lightweight view for iteration |
| **Clear storage** | `clear<T>()` | Removes all instances of component type |
| **Clear registry** | `clear()` | Destroys all entities |

Sources: [src/entt/entity/registry.hpp:481-991]()

---

## Next Steps

Now that you have integrated EnTT and understand basic operations, explore:

- [Entity Component System (ECS)](#3) - Advanced ECS patterns and features
- [Storage and Sparse Sets](#3.2) - Understanding the underlying data structures  
- [Views and Groups](#3.3) - Efficient query patterns and cache optimization
- [Signals and Component Lifecycle](#3.5) - Reactive programming with component events

For runtime type reflection and serialization:
- [Meta Reflection System](#4) - Non-intrusive runtime type information

Sources: [docs/md/entity.md]()

---

# Page: Entity Component System (ECS)

# Entity Component System (ECS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- docs/md/entity.md
- src/entt/entity/group.hpp
- src/entt/entity/registry.hpp
- src/entt/entity/sparse_set.hpp
- src/entt/entity/storage.hpp
- src/entt/entity/view.hpp
- test/entt/entity/group.cpp
- test/entt/entity/registry.cpp
- test/entt/entity/sparse_set.cpp
- test/entt/entity/storage.cpp
- test/entt/entity/view.cpp

</details>



## Purpose and Scope

This document provides an overview of EnTT's Entity Component System architecture, design patterns, and core concepts. It covers the high-level organization of entities, components, and the systems that manage them. For detailed information about specific subsystems, see:

- Registry operations and lifecycle: [Registry](#3.1)
- Component storage implementation: [Storage and Sparse Sets](#3.2)
- Component queries and iteration: [Views and Groups](#3.3)
- Dynamic queries and utilities: [Runtime Views and Helpers](#3.4)
- Event-driven component updates: [Signals and Component Lifecycle](#3.5)
- State persistence: [Snapshot and Serialization](#3.6)

## Core Architecture

EnTT implements a sparse set-based ECS where entities are lightweight identifiers, components are plain data structures, and systems are functions that operate on components. The architecture centers around `basic_registry` as the primary manager coordinating all ECS operations.

### ECS Component Hierarchy

```mermaid
graph TB
    Entity["entt::entity<br/>(32-bit identifier)"]
    Registry["basic_registry<br/>(Central Manager)"]
    Storage["basic_storage<Type><br/>(Component Data)"]
    SparseSet["basic_sparse_set<br/>(Entity Index)"]
    View["basic_view<br/>(Component Query)"]
    Group["basic_group<br/>(Cached Query)"]
    
    Entity -->|"managed by"| Registry
    Registry -->|"owns"| Storage
    Storage -->|"inherits from"| SparseSet
    Registry -->|"creates"| View
    Registry -->|"creates"| Group
    View -->|"queries"| Storage
    Group -->|"queries"| Storage
    
    SparseSet -->|"sparse array"| SparseArray["Paged Sparse Array<br/>(entity → index)"]
    SparseSet -->|"packed array"| PackedArray["Dense Packed Array<br/>(entities)"]
    Storage -->|"payload array"| PayloadArray["Component Data<br/>(parallel to packed)"]
```

**Sources:** [src/entt/entity/registry.hpp:238-332](), [src/entt/entity/storage.hpp:228-444](), [src/entt/entity/sparse_set.hpp:158-440]()

### Primary Classes and Responsibilities

| Class | Location | Primary Responsibility |
|-------|----------|----------------------|
| `basic_registry<Entity, Allocator>` | [src/entt/entity/registry.hpp:238]() | Central ECS coordinator managing entity lifecycle and component pools |
| `basic_sparse_set<Entity, Allocator>` | [src/entt/entity/sparse_set.hpp:158]() | Base storage providing O(1) entity-to-index mapping |
| `basic_storage<Type, Entity, Allocator>` | [src/entt/entity/storage.hpp:228]() | Component storage inheriting sparse set with typed payload data |
| `basic_view<Get, Exclude>` | [src/entt/entity/view.hpp:432]() | Non-owning compile-time query over component sets |
| `basic_group<Owned, Get, Exclude>` | [src/entt/entity/group.hpp:281]() | Owning cached query with optimized iteration |

**Sources:** [src/entt/entity/registry.hpp:238](), [src/entt/entity/storage.hpp:228](), [src/entt/entity/sparse_set.hpp:158](), [src/entt/entity/view.hpp:432](), [src/entt/entity/group.hpp:281]()

## Design Principles

### Type-less and Bitset-free

EnTT does not require compile-time declaration of component types. The registry is instantiated simply as `entt::registry` without template parameters listing all possible components. Component types are registered automatically on first use.

```cpp
// No need to declare: entt::registry<Position, Velocity, ...>
entt::registry registry;  // Works with any component types
```

**Sources:** [docs/md/entity.md:77-95]()

### Sparse Set Foundation

All component storage is built on the sparse set data structure, providing O(1) entity lookup and cache-friendly iteration. Each component type maintains its own storage instance.

```mermaid
graph LR
    subgraph "Entity e1"
        E1["Entity ID: 3"]
    end
    
    subgraph "Sparse Set Storage"
        Sparse["sparse[3] = 0"]
        Packed0["packed[0] = Entity(3)"]
        Component0["component[0] = {...}"]
    end
    
    E1 -->|"lookup"| Sparse
    Sparse -->|"index"| Packed0
    Packed0 -->|"parallel index"| Component0
```

**Sources:** [src/entt/entity/sparse_set.hpp:138-147](), [docs/md/entity.md:79-95]()

### Pay Per Use

Features are optional and incur cost only when used. Signal support can be disabled, storage can be customized, and query types provide different performance tradeoffs.

**Sources:** [docs/md/entity.md:108-122]()

## Entity Model

### Entity Structure

Entities are represented by `entt::entity`, which combines an entity ID and a version number in a single 32-bit value.

```mermaid
graph LR
    EntityBits["entt::entity (32 bits)"]
    EntityID["Entity ID<br/>(20 bits)"]
    Version["Version<br/>(12 bits)"]
    
    EntityBits --> EntityID
    EntityBits --> Version
    
    EntityID -->|"identifies"| Slot["Entity Slot"]
    Version -->|"tracks"| Recycling["Recycling Count"]
```

**Sources:** [src/entt/entity/entity.hpp](), [docs/md/entity.md:155-158]()

### Entity Lifecycle

Entities follow a create-use-destroy lifecycle managed by `basic_registry`.

```mermaid
stateDiagram-v2
    [*] --> Created: registry.create()
    Created --> Active: registry.emplace<T>()
    Active --> Active: registry.patch<T>()<br/>registry.replace<T>()
    Active --> Modified: registry.remove<T>()
    Modified --> Active: registry.emplace<T>()
    Active --> Destroyed: registry.destroy()
    Destroyed --> Recycled: version++
    Recycled --> Created: reuse with new version
    Modified --> Destroyed: registry.destroy()
```

**Sources:** [src/entt/entity/registry.hpp:503-551](), [docs/md/entity.md:160-168]()

## Component Management

### Component Operations

The registry provides several operations for component manipulation:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Create | `emplace<Type>(entity, args...)` | Construct and assign component |
| Update | `patch<Type>(entity, func)` | Modify existing component |
| Replace | `replace<Type>(entity, args...)` | Reconstruct component in-place |
| Upsert | `emplace_or_replace<Type>(entity, args...)` | Create or update component |
| Remove | `erase<Type>(entity)` | Remove component (fails if missing) |
| Try Remove | `remove<Type>(entity)` | Remove component if present |
| Query | `get<Type>(entity)` | Access component reference |
| Check | `all_of<Types...>(entity)` | Test component presence |

**Sources:** [src/entt/entity/registry.hpp:607-726](), [docs/md/entity.md:214-321]()

### Storage Pool Management

Each component type gets its own storage pool, created on-demand and managed through a type-erased map.

```mermaid
graph TB
    Registry["basic_registry"]
    PoolMap["pools<br/>(dense_map)"]
    
    Storage1["storage<Position>"]
    Storage2["storage<Velocity>"]
    Storage3["storage<Health>"]
    
    Registry -->|"owns"| PoolMap
    PoolMap -->|"type_hash<Position>()"| Storage1
    PoolMap -->|"type_hash<Velocity>()"| Storage2
    PoolMap -->|"type_hash<Health>()"| Storage3
    
    Storage1 -->|"inherits"| SparseSet1["basic_sparse_set"]
    Storage2 -->|"inherits"| SparseSet2["basic_sparse_set"]
    Storage3 -->|"inherits"| SparseSet3["basic_sparse_set"]
```

**Sources:** [src/entt/entity/registry.hpp:243-277](), [src/entt/entity/registry.hpp:454-468]()

## Query Systems

EnTT provides two query mechanisms: views and groups.

### View Architecture

Views provide compile-time queries without data reorganization.

```mermaid
graph TB
    UserCode["User Code"]
    Registry["registry"]
    View["basic_view<get_t<Position, Velocity>>"]
    
    StoragePos["storage<Position>"]
    StorageVel["storage<Velocity>"]
    
    UserCode -->|"registry.view<Position, Velocity>()"| Registry
    Registry -->|"creates"| View
    View -->|"points to"| StoragePos
    View -->|"points to"| StorageVel
    
    View -->|"iterate"| ViewIterator["view_iterator"]
    ViewIterator -->|"validates entities"| StoragePos
    ViewIterator -->|"validates entities"| StorageVel
```

**Sources:** [src/entt/entity/view.hpp:432-510](), [src/entt/entity/registry.hpp:1023-1042]()

### Group Architecture

Groups maintain cached entity lists for faster iteration, particularly with owned components.

```mermaid
graph TB
    UserCode["User Code"]
    Registry["registry"]
    Group["basic_group<owned_t<Position>, get_t<Velocity>>"]
    Handler["group_handler"]
    
    UserCode -->|"registry.group<Position>(entt::get<Velocity>)"| Registry
    Registry -->|"creates"| Group
    Group -->|"references"| Handler
    
    Handler -->|"maintains prefix"| StoragePos["storage<Position>"]
    Handler -->|"observes"| StorageVel["storage<Velocity>"]
    
    StoragePos -->|"on_construct signal"| Handler
    StorageVel -->|"on_construct signal"| Handler
    Handler -->|"swaps entities"| StoragePos
```

**Sources:** [src/entt/entity/group.hpp:281-330](), [src/entt/entity/group.hpp:103-179](), [src/entt/entity/registry.hpp:1044-1181]()

### Query Comparison

| Feature | Views | Groups |
|---------|-------|--------|
| Performance | Validates each entity during iteration | Pre-validated contiguous prefix |
| Memory | No additional storage | Maintains entity list (non-owning) or reorders storage (owning) |
| Setup Cost | Zero | Signal connections and initial scan |
| Maintenance | None | Updates on component add/remove |
| Use Case | General queries | Performance-critical hot paths |

**Sources:** [src/entt/entity/view.hpp:221-427](), [src/entt/entity/group.hpp:259-280]()

## Data Flow

### Component Add Operation

```mermaid
sequenceDiagram
    participant User
    participant Registry as "basic_registry"
    participant Storage as "basic_storage<T>"
    participant SparseSet as "basic_sparse_set"
    participant Signal as "sigh (on_construct)"
    
    User->>Registry: emplace<T>(entity, args...)
    Registry->>Registry: assure<T>()
    Note over Registry: Creates storage if needed
    Registry->>Storage: emplace(entity, args...)
    Storage->>SparseSet: try_emplace(entity)
    SparseSet->>SparseSet: Update sparse/packed arrays
    Storage->>Storage: Construct component in payload
    Storage->>Signal: publish(registry, entity)
    Signal-->>User: Notify observers
    Storage-->>Registry: Return component reference
    Registry-->>User: Return component reference
```

**Sources:** [src/entt/entity/registry.hpp:607-611](), [src/entt/entity/storage.hpp:263-277](), [src/entt/entity/sparse_set.hpp:344-379]()

### Component Query Flow

```mermaid
sequenceDiagram
    participant User
    participant View as "basic_view"
    participant Iterator as "view_iterator"
    participant Storage1 as "storage<Position>"
    participant Storage2 as "storage<Velocity>"
    
    User->>View: for (entity : view)
    View->>Iterator: begin()
    Note over Iterator: Selects leading storage (smallest)
    
    loop Each entity in leading storage
        Iterator->>Storage1: contains(entity)?
        Storage1-->>Iterator: true/false
        Iterator->>Storage2: contains(entity)?
        Storage2-->>Iterator: true/false
        
        alt All storages contain entity
            Iterator-->>User: yield entity
        else Skip
            Iterator->>Iterator: ++it (seek next)
        end
    end
```

**Sources:** [src/entt/entity/view.hpp:69-98](), [src/entt/entity/view.hpp:344-354]()

## Storage Policies

### Deletion Policies

Components support three deletion policies defined by `component_traits<T>::in_place_delete`:

| Policy | Value | Behavior | Use Case |
|--------|-------|----------|----------|
| `swap_and_pop` | `false` | Swaps with last, then removes | Default, best iteration performance |
| `in_place` | `true` | Marks as tombstone, keeps position | Pointer-stable components |
| `swap_only` | N/A | Used by sparse_set base | Special internal use |

**Sources:** [src/entt/entity/sparse_set.hpp:423-438](), [src/entt/entity/storage.hpp:432](), [src/entt/entity/component.hpp]()

### Paged Memory Allocation

Storage uses paged allocation to avoid reallocation and support large entity counts.

```mermaid
graph TB
    Storage["basic_storage<T>"]
    PayloadVector["payload (vector of pages)"]
    
    Page0["Page 0<br/>(ENTT_PACKED_PAGE elements)"]
    Page1["Page 1<br/>(ENTT_PACKED_PAGE elements)"]
    PageN["Page N<br/>(ENTT_PACKED_PAGE elements)"]
    
    Storage -->|"contains"| PayloadVector
    PayloadVector -->|"[0]"| Page0
    PayloadVector -->|"[1]"| Page1
    PayloadVector -->|"[N]"| PageN
    
    Page0 -->|"element 0"| Comp0["Component 0"]
    Page0 -->|"element 1"| Comp1["Component 1"]
    Page1 -->|"element 0"| Comp2["Component 2"]
```

**Sources:** [src/entt/entity/storage.hpp:232-261](), [src/entt/entity/storage.hpp:237-239]()

## Integration Points

### Signal System

Storage classes integrate with EnTT's signal system to emit events on component lifecycle changes.

```mermaid
graph LR
    Storage["basic_storage<T>"]
    Mixin["signal_mixin"]
    
    OnConstruct["on_construct()<br/>sigh<void(registry&, entity)>"]
    OnUpdate["on_update()<br/>sigh<void(registry&, entity)>"]
    OnDestroy["on_destroy()<br/>sigh<void(registry&, entity)>"]
    
    Storage -.->|"via mixin"| Mixin
    Mixin -->|"provides"| OnConstruct
    Mixin -->|"provides"| OnUpdate
    Mixin -->|"provides"| OnDestroy
    
    OnConstruct -->|"emitted by"| EmplaceOp["emplace()"]
    OnUpdate -->|"emitted by"| PatchOp["patch()"]
    OnDestroy -->|"emitted by"| EraseOp["erase()"]
```

For detailed information on signal usage, see [Signals and Component Lifecycle](#3.5).

**Sources:** [src/entt/entity/mixin.hpp](), [src/entt/entity/storage.hpp:228]()

### Context Variables

The registry provides a context system for storing global state accessed via `registry.ctx()`.

**Sources:** [src/entt/entity/registry.hpp:159-227](), [docs/md/entity.md:420-477]()

## Performance Characteristics

### Operation Complexity

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| Entity creation | O(1) amortized | May allocate from free list |
| Entity destruction | O(n) where n = component count | Removes from all storages |
| Component add | O(1) amortized | May allocate page |
| Component remove | O(1) | Swap-and-pop or mark tombstone |
| Component access | O(1) | Direct sparse set lookup |
| View iteration | O(n) | n = entities in smallest storage |
| Group iteration | O(n) | n = matching entities (pre-filtered) |

**Sources:** [src/entt/entity/sparse_set.hpp:172-194](), [src/entt/entity/view.hpp:239-254]()

### Memory Layout

Components are stored in paged arrays parallel to entity arrays, providing:
- Cache-friendly iteration (components stored contiguously)
- Stable page pointers (pages never reallocate)
- Memory efficiency (allocate only needed pages)

**Sources:** [src/entt/entity/storage.hpp:236-261]()

## Usage Patterns

### Basic Entity-Component Operations

```cpp
// Registry manages all ECS state
entt::registry registry;

// Create entity
auto entity = registry.create();

// Add components
registry.emplace<Position>(entity, 0.0f, 0.0f);
registry.emplace<Velocity>(entity, 1.0f, 1.0f);

// Query components
auto [pos, vel] = registry.get<Position, Velocity>(entity);

// Update component
registry.patch<Position>(entity, [](auto& pos) {
    pos.x += 1.0f;
});

// Remove component
registry.erase<Velocity>(entity);

// Destroy entity
registry.destroy(entity);
```

**Sources:** [docs/md/entity.md:160-321](), [test/entt/entity/registry.cpp:100-249]()

### Querying Entities

Views and groups provide different query patterns:

```cpp
// View: flexible, no setup cost
auto view = registry.view<Position, Velocity>();
for (auto entity : view) {
    auto& pos = view.get<Position>(entity);
    // Process entity
}

// Group: cached, faster iteration
auto group = registry.group<Position>(entt::get<Velocity>);
for (auto entity : group) {
    auto [pos, vel] = group.get<Position, Velocity>(entity);
    // Process entity (faster iteration)
}
```

**Sources:** [docs/md/entity.md:578-687](), [test/entt/entity/view.cpp:15-213](), [test/entt/entity/group.cpp:18-80]()

## Thread Safety

EnTT's ECS is not thread-safe by default. Concurrent operations require external synchronization. However, certain patterns are safe:

- Multiple threads can read the same const registry
- Multiple threads can iterate the same view/group without modification
- Separate registries can be used independently across threads

For detailed multithreading information, see the main documentation.

**Sources:** [docs/md/entity.md:1038-1066]()

---

# Page: Registry

# Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- docs/md/entity.md
- src/entt/entity/group.hpp
- src/entt/entity/registry.hpp
- src/entt/entity/view.hpp
- test/entt/entity/group.cpp
- test/entt/entity/registry.cpp
- test/entt/entity/view.cpp

</details>



The `basic_registry` class template is the central coordinator of EnTT's Entity-Component-System architecture. It manages entity lifecycles, maintains component storage pools, coordinates signal emissions, and provides context variables for global state. The class is typically instantiated as `entt::registry`, an alias for `basic_registry<entt::entity>`.

The registry coordinates multiple subsystems: entity storage for identifier management, a dynamic map of component pools, group descriptors for optimized queries, and a context system for user data. All component operations route through the registry's storage management layer.

For underlying storage mechanisms, see Storage and Sparse Sets. For entity querying, see Views and Groups. For reactive programming, see Signals and Component Lifecycle. For serialization, see Snapshot and Serialization.

## Class Template Structure

The `basic_registry` template is defined as:

```cpp
template<typename Entity, typename Allocator>
class basic_registry;
```

Where `Entity` is the entity identifier type (typically `entt::entity`) and `Allocator` is the allocator type for memory management.

### Registry Data Members

**Registry System Overview**

```mermaid
graph TB
    subgraph "basic_registry Members"
        BR["basic_registry<Entity, Allocator>"]
        ENTITIES["entities<br/>storage_for_type<entity_type>"]
        POOLS["pools<br/>dense_map<id_type, shared_ptr<base_type>>"]
        GROUPS["groups<br/>dense_map<id_type, shared_ptr<group_descriptor>>"]
        VARS["vars<br/>registry_context<allocator_type>"]
    end
    
    subgraph "Entity API"
        CREATE["create()"]
        DESTROY["destroy(entity)"]
        VALID["valid(entity)"]
        CURRENT["current(entity)"]
    end
    
    subgraph "Component API"
        EMPLACE["emplace<T>(entity, args...)"]
        GET["get<T>(entity)"]
        TRY_GET["try_get<T>(entity)"]
        PATCH["patch<T>(entity, func)"]
        REMOVE["remove<T>(entity)"]
        ERASE["erase<T>(entity)"]
        ALL_OF["all_of<T...>(entity)"]
        ANY_OF["any_of<T...>(entity)"]
    end
    
    subgraph "Storage Management"
        STORAGE_T["storage<T>()"]
        STORAGE_ID["storage(id_type)"]
        ASSURE["assure<T>(id)"]
        RESET["reset(id_type)"]
    end
    
    subgraph "Context API"
        CTX["ctx()"]
        CTX_GET["ctx().get<T>()"]
        CTX_EMPLACE["ctx().emplace<T>(args...)"]
    end
    
    BR --> ENTITIES
    BR --> POOLS
    BR --> GROUPS
    BR --> VARS
    
    CREATE --> ENTITIES
    DESTROY --> ENTITIES
    DESTROY --> POOLS
    VALID --> ENTITIES
    CURRENT --> ENTITIES
    
    EMPLACE --> ASSURE
    GET --> ASSURE
    TRY_GET --> ASSURE
    PATCH --> ASSURE
    REMOVE --> ASSURE
    ERASE --> ASSURE
    ALL_OF --> ASSURE
    ANY_OF --> ASSURE
    
    STORAGE_T --> ASSURE
    STORAGE_ID --> POOLS
    ASSURE --> POOLS
    RESET --> POOLS
    
    CTX --> VARS
    CTX_GET --> VARS
    CTX_EMPLACE --> VARS
```

Sources: [src/entt/entity/registry.hpp:238-352]()

### The `assure()` Function

The private `assure<Type>()` member function is the core of the registry's storage management. It ensures a storage for a given component type exists, creating it lazily if necessary.

**Storage Resolution via `assure<Type>()`**

```mermaid
flowchart TD
    START["assure<Type>(id)"]
    IS_ENTITY{"Type == entity_type?"}
    RETURN_ENTITIES["return entities storage"]
    FIND_POOL["pools.find(id)"]
    FOUND{"pool exists?"}
    VALIDATE_TYPE["ASSERT: pool->info() == type_id<Type>()"]
    RETURN_EXISTING["return static_cast<storage_type&>(*pool)"]
    
    ALLOC_SHARED["allocate_shared<storage_type>(allocator)"]
    EMPLACE_POOL["pools.emplace(id, pool)"]
    BIND_REGISTRY["pool->bind(*this)"]
    RETURN_NEW["return static_cast<storage_type&>(*pool)"]
    
    START --> IS_ENTITY
    IS_ENTITY -->|Yes| RETURN_ENTITIES
    IS_ENTITY -->|No| FIND_POOL
    FIND_POOL --> FOUND
    FOUND -->|Yes| VALIDATE_TYPE
    VALIDATE_TYPE --> RETURN_EXISTING
    FOUND -->|No| ALLOC_SHARED
    ALLOC_SHARED --> EMPLACE_POOL
    EMPLACE_POOL --> BIND_REGISTRY
    BIND_REGISTRY --> RETURN_NEW
```

The `bind(*this)` call connects the storage's signal handlers to the registry, enabling reactive features. All component operations (`emplace`, `get`, `remove`, etc.) internally call `assure<Type>()` to access or create the appropriate storage.

Sources: [src/entt/entity/registry.hpp:247-277]()

## Entity Lifecycle Management

The Registry provides comprehensive entity lifecycle management through a well-defined API that ensures proper resource cleanup and version tracking.

### Entity Operations

| Operation | Purpose | Return Type |
|-----------|---------|-------------|
| `create()` | Creates a new entity or recycles a destroyed one | `entity_type` |
| `create(hint)` | Creates entity with preferred identifier | `entity_type` |
| `destroy(entity)` | Destroys entity and all components | `version_type` |
| `valid(entity)` | Checks if entity identifier is valid | `bool` |
| `current(entity)` | Returns current version for entity | `version_type` |

### Entity Creation Process

```mermaid
flowchart TD
    START["Registry::create()"]
    GENERATE["entities.generate()"]
    CHECK_HINT{"hint provided?"}
    USE_HINT["entities.generate(hint)"]
    RETURN["return entity_id"]
    
    START --> CHECK_HINT
    CHECK_HINT -->|No| GENERATE
    CHECK_HINT -->|Yes| USE_HINT
    GENERATE --> RETURN
    USE_HINT --> RETURN
```

Sources: [src/entt/entity/registry.hpp:502-532]()

### Entity Destruction Process

```mermaid
flowchart TD
    START["Registry::destroy(entity)"]
    ITERATE["for each pool in pools"]
    REMOVE_COMP["pool->remove(entity)"]
    ERASE_ENTITY["entities.erase(entity)"]
    GET_VERSION["entities.current(entity)"]
    RETURN_VERSION["return version"]
    
    START --> ITERATE
    ITERATE --> REMOVE_COMP
    REMOVE_COMP --> ITERATE
    ITERATE --> ERASE_ENTITY
    ERASE_ENTITY --> GET_VERSION
    GET_VERSION --> RETURN_VERSION
```

Sources: [src/entt/entity/registry.hpp:544-551]()

## Component Operations

The Registry provides a comprehensive component management interface supporting both individual and batch operations with strong type safety guarantees.

### Core Component Methods

| Method | Purpose | Constraints |
|--------|---------|-------------|
| `emplace<T>(entity, args...)` | Creates and assigns component | Entity must be valid, component must not exist |
| `emplace_or_replace<T>(entity, args...)` | Creates or updates component | Entity must be valid |
| `get<T>(entity)` | Retrieves component reference | Entity must have component |
| `try_get<T>(entity)` | Safe component retrieval | Returns pointer or nullptr |
| `patch<T>(entity, func)` | Modifies existing component | Entity must have component |
| `remove<T>(entity)` | Removes component if exists | Returns count of removed components |
| `erase<T>(entity)` | Removes component (must exist) | Entity must have component |

### Batch Component Operations

In addition to single-entity operations, the registry provides efficient batch methods:

| Method | Purpose | Signature |
|--------|---------|-----------|
| `insert<T>(first, last)` | Assigns default-constructed component to range | Iterator-based |
| `insert<T>(first, last, value)` | Assigns same component instance to range | Value-based copy |
| `insert<T>(efirst, elast, cfirst)` | Assigns components from parallel range | Paired iterators |
| `remove<T>(first, last)` | Removes components from entity range | Returns removal count |
| `erase<T>(first, last)` | Erases components from entity range | No return value |

**Batch Insert Operation Flow**

```mermaid
flowchart TD
    START["insert<T>(first, last, ...)"]
    VALIDATE["ASSERT: all entities valid"]
    ASSURE_POOL["assure<T>()"]
    DELEGATE["storage.insert(first, last, ...)"]
    DONE["Operation complete"]
    
    START --> VALIDATE
    VALIDATE --> ASSURE_POOL
    ASSURE_POOL --> DELEGATE
    DELEGATE --> DONE
```

Sources: [src/entt/entity/registry.hpp:624-662](), [src/entt/entity/registry.hpp:752-775](), [src/entt/entity/registry.hpp:805-823]()

## Storage Management System

The Registry maintains a dynamic collection of component storages, automatically creating and managing them based on component type requirements.

### Pool Management and `rebind()`

The `rebind()` private method is called after move operations to reconnect all storage signal handlers to the registry:

```cpp
void rebind() {
    entities.bind(*this);
    for(auto &&curr: pools) {
        curr.second->bind(*this);
    }
}
```

**Registry Move and Rebind Process**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant OldReg as "Old Registry"
    participant NewReg as "New Registry"
    participant Storage as "Component Storages"
    
    User->>NewReg: registry = std::move(other)
    NewReg->>OldReg: Move vars, pools, groups, entities
    NewReg->>NewReg: rebind()
    NewReg->>Storage: entities.bind(*this)
    loop For each pool
        NewReg->>Storage: pool->bind(*this)
    end
    Note over NewReg,Storage: All signals now route to new registry
```

This ensures signal handlers maintain correct registry references after move construction or move assignment. The `swap()` method also calls `rebind()` on both registries.

Sources: [src/entt/entity/registry.hpp:296-302](), [src/entt/entity/registry.hpp:361-367](), [src/entt/entity/registry.hpp:383-402]()

### Storage Iterator Interface

The registry provides iteration over all registered component pools via the `storage()` method (without template parameters):

```cpp
auto iterable = registry.storage();
for(auto [id, pool]: iterable) {
    // id is entt::id_type (type hash)
    // pool is entt::sparse_set& (base type reference)
}
```

**Storage Iteration Implementation**

```mermaid
classDiagram
    class registry_storage_iterator~It~ {
        -It it
        +value_type: pair~id_type, storage_ref~
        +operator++() iterator&
        +operator*() pair~id_type, storage_ref~
        +operator->() pointer
        +operator-(other) ptrdiff_t
    }
    
    class basic_registry {
        -pool_container_type pools
        +storage() iterable
        +storage() const const_iterable
        +storage(id_type) common_type*
        +storage~T~(id_type) storage_for_type~T~&
        +reset(id_type) bool
    }
    
    class iterable_adaptor~Iterator~ {
        +begin() iterator
        +end() iterator
        +cbegin() const_iterator
        +cend() const_iterator
    }
    
    basic_registry --> registry_storage_iterator
    basic_registry --> iterable_adaptor
    registry_storage_iterator --|> iterable_adaptor : used by
```

The iterator dereferences to a `std::pair<id_type, storage_ref>` where the first element is the type hash and the second is a reference to the storage (const or non-const depending on registry constness).

Sources: [src/entt/entity/registry.hpp:37-157](), [src/entt/entity/registry.hpp:318-321](), [src/entt/entity/registry.hpp:420-446]()

## Signal Integration

The Registry integrates closely with EnTT's signal system to provide reactive component management capabilities.

### Component Lifecycle Signals

| Signal | Trigger | Signature |
|--------|---------|-----------|
| `on_construct<T>()` | After component creation | `void(registry&, entity)` |
| `on_update<T>()` | After component modification | `void(registry&, entity)` |
| `on_destroy<T>()` | Before component destruction | `void(registry&, entity)` |

### Signal Connection Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Registry as "Registry"
    participant Storage as "Component Storage"
    participant Signal as "Signal Handler"
    
    App->>Registry: on_construct<T>().connect(callback)
    Registry->>Storage: get storage<T>()
    Registry->>Storage: storage.on_construct().connect(callback)
    
    Note over App,Signal: Later, when component is created...
    
    App->>Registry: emplace<T>(entity, args)
    Registry->>Storage: storage.emplace(entity, args)
    Storage->>Signal: emit on_construct(registry, entity)
    Signal->>App: callback(registry, entity)
```

Sources: [src/entt/entity/registry.hpp:1040-1080]()

## Context Variables

The registry provides a context system for storing arbitrary global data with type-safe access. The context is implemented via the `registry_context` helper class.

### Context API

**Context Variable Storage**

```mermaid
graph TB
    subgraph "registry_context Internal"
        CTX_MAP["ctx: dense_map<id_type, basic_any<0u>>"]
    end
    
    subgraph "Context Methods"
        EMPLACE["emplace<T>(args...)"]
        EMPLACE_AS["emplace_as<T>(id, args...)"]
        INSERT_ASSIGN["insert_or_assign<T>(value)"]
        INSERT_ASSIGN_ID["insert_or_assign<T>(id, value)"]
        ERASE["erase<T>(id)"]
        GET["get<T>(id)"]
        FIND["find<T>(id)"]
        CONTAINS["contains<T>(id)"]
        CLEAR["clear()"]
    end
    
    subgraph "Type Resolution"
        TYPE_HASH["type_id<T>().hash()"]
        ANY_CAST["any_cast<T&>(any)"]
    end
    
    EMPLACE --> TYPE_HASH
    EMPLACE_AS --> CTX_MAP
    INSERT_ASSIGN --> TYPE_HASH
    INSERT_ASSIGN_ID --> CTX_MAP
    ERASE --> CTX_MAP
    GET --> CTX_MAP
    FIND --> CTX_MAP
    CONTAINS --> CTX_MAP
    CLEAR --> CTX_MAP
    
    TYPE_HASH --> CTX_MAP
    CTX_MAP --> ANY_CAST
```

All context methods use `type_id<Type>().hash()` as the default identifier, but also support custom `id_type` values for aliasing.

**Example Usage:**

```cpp
registry.ctx().emplace<game_config>(width, height);
auto &config = registry.ctx().get<game_config>();

// With custom ID for aliasing
using namespace entt::literals;
registry.ctx().emplace_as<int>("score"_hs, 0);
int score = registry.ctx().get<int>("score"_hs);
```

Sources: [src/entt/entity/registry.hpp:159-227](), [src/entt/entity/registry.hpp:1081-1103]()

## Performance Characteristics

The Registry is designed for high-performance ECS operations with several optimization strategies:

### Complexity Analysis

| Operation | Time Complexity | Space Complexity | Notes |
|-----------|----------------|------------------|-------|
| Entity creation | O(1) amortized | O(1) | Uses free list for recycling |
| Component access | O(1) | O(1) | Direct storage lookup via type hash |
| Component iteration | O(n) | O(1) | Linear in component count |
| Storage creation | O(1) | O(storage_size) | Lazy allocation |

### Memory Layout Optimizations

```mermaid
graph TB
    subgraph "Registry Memory Layout"
        REG_HEADER["Registry Header<br/>- entity_storage<br/>- pools map<br/>- groups map<br/>- context"]
    end
    
    subgraph "Entity Storage"
        ENTITY_DATA["Packed Entities<br/>Contiguous Array"]
        FREE_LIST["Free List<br/>Recycled IDs"]
    end
    
    subgraph "Component Pools"
        STORAGE_A["Storage<CompA><br/>Sparse Set + Dense Array"]
        STORAGE_B["Storage<CompB><br/>Sparse Set + Dense Array"]  
        STORAGE_C["Storage<CompC><br/>Sparse Set + Dense Array"]
    end
    
    REG_HEADER --> ENTITY_DATA
    REG_HEADER --> FREE_LIST
    REG_HEADER --> STORAGE_A
    REG_HEADER --> STORAGE_B
    REG_HEADER --> STORAGE_C
```

Sources: [src/entt/entity/registry.hpp:237-276](), [test/entt/entity/registry.cpp:100-249]()

---

# Page: Storage and Sparse Sets

# Storage and Sparse Sets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/core/type_traits.hpp
- src/entt/entity/entity.hpp
- src/entt/entity/sparse_set.hpp
- src/entt/entity/storage.hpp
- test/entt/core/type_traits.cpp
- test/entt/entity/entity.cpp
- test/entt/entity/sparse_set.cpp
- test/entt/entity/storage.cpp
- test/example/custom_identifier.cpp

</details>



## Purpose and Scope

This document covers the storage layer of EnTT's Entity Component System, specifically the implementation and architecture of `basic_sparse_set` and `basic_storage`. These data structures provide O(1) entity lookup and cache-friendly component iteration through a specialized dual-array design with paged memory allocation.

For information about how the Registry manages multiple storage instances, see [Registry](#3.1). For query systems that operate on storage, see [Views and Groups](#3.3).

**Sources:** [src/entt/entity/sparse_set.hpp:138-157](), [src/entt/entity/storage.hpp:213-227]()

## Core Architecture

### Entity Representation and Traits

Entities in EnTT are lightweight identifiers composed of two parts: an entity ID and a version number. The `entt_traits` system defines how these parts are packed into a single integral value.

```mermaid
graph TB
    subgraph "Entity Structure"
        Entity["entity (32-bit or 64-bit)"]
        EntityBits["Entity ID Bits<br/>(20 or 32 bits)"]
        VersionBits["Version Bits<br/>(12 or 32 bits)"]
        
        Entity --> EntityBits
        Entity --> VersionBits
    end
    
    subgraph "entt_traits Template"
        Traits["entt_traits&lt;Entity&gt;"]
        Methods["to_entity()<br/>to_version()<br/>to_integral()<br/>construct()<br/>combine()<br/>next()"]
        PageSize["page_size<br/>(ENTT_SPARSE_PAGE)"]
        
        Traits --> Methods
        Traits --> PageSize
    end
    
    subgraph "Special Values"
        Null["null<br/>(all entity bits set)"]
        Tombstone["tombstone<br/>(all version bits set)"]
    end
    
    EntityBits -.used by.-> Methods
    VersionBits -.used by.-> Methods
```

**Sources:** [src/entt/entity/entity.hpp:56-169](), [test/entt/entity/entity.cpp:8-33]()

### Sparse Set Dual-Array Design

The `basic_sparse_set` uses two arrays to achieve O(1) lookup while maintaining iteration-friendly packed storage:

```mermaid
graph LR
    subgraph "Sparse Array (Paged)"
        SP0["Page 0<br/>[indices]"]
        SP1["Page 1<br/>[indices]"]
        SP2["Page 2<br/>[indices]"]
        SPn["Page N<br/>[indices]"]
    end
    
    subgraph "Packed Array"
        P0["[entity 0]"]
        P1["[entity 1]"]
        P2["[entity 2]"]
        Pn["[entity N]"]
    end
    
    Entity["entity = 0x0205"]
    
    Entity -->|"entity_to_pos()"| SP0
    SP0 -->|"sparse[page][offset] = 2"| P2
    P2 -->|"returns entity"| Result["Entity found<br/>at index 2"]
    
    P0 -.reverse lookup.-> SP1
    P1 -.reverse lookup.-> SP2
    P2 -.reverse lookup.-> SP0
```

**Implementation Details:**

| Component | Type | Purpose |
|-----------|------|---------|
| `sparse` | `std::vector<pointer>` | Pages of indices mapping entity → packed position |
| `packed` | `std::vector<Entity>` | Dense array of entities for fast iteration |
| `mode` | `deletion_policy` | Strategy for handling removals |
| `head` | `size_type` | Free list head or marker (policy-dependent) |

**Sources:** [src/entt/entity/sparse_set.hpp:157-163](), [src/entt/entity/sparse_set.hpp:196-212]()

## basic_sparse_set Class

### Key Methods and Operations

The `basic_sparse_set` template provides core entity set operations:

```mermaid
graph TB
    subgraph "Query Operations"
        Contains["contains(entity)<br/>O(1) membership test"]
        Find["find(entity)<br/>returns iterator"]
        Index["index(entity)<br/>packed position"]
        Current["current(entity)<br/>version check"]
    end
    
    subgraph "Modification Operations"
        Push["push(entity)<br/>push(first, last)"]
        Erase["erase(entity)<br/>erase(first, last)"]
        Remove["remove(entity)<br/>checked removal"]
        Clear["clear()<br/>remove all"]
        Bump["bump(entity)<br/>increment version"]
    end
    
    subgraph "Bulk Operations"
        Sort["sort(compare)<br/>sort_n(length, compare)"]
        Swap["swap_elements(lhs, rhs)"]
        Compact["compact()<br/>remove tombstones"]
    end
    
    subgraph "Memory Management"
        Reserve["reserve(capacity)"]
        ShrinkToFit["shrink_to_fit()"]
        Extent["extent()<br/>sparse array size"]
    end
```

**Sources:** [src/entt/entity/sparse_set.hpp:707-856](), [src/entt/entity/sparse_set.hpp:921-1044]()

### Paged Allocation Mechanism

Entities are mapped through a paged sparse array to avoid allocating massive contiguous memory for sparse entity IDs:

```mermaid
graph TD
    subgraph "Entity to Sparse Array Mapping"
        E1["entity = 0x003F"]
        E2["entity = 0x0140"]
        E3["entity = 0x0241"]
        
        E1 -->|"pos = to_entity(entity)"| Pos1["pos = 63"]
        E2 -->|"pos = to_entity(entity)"| Pos2["pos = 320"]
        E3 -->|"pos = to_entity(entity)"| Pos3["pos = 577"]
        
        Pos1 -->|"page = pos / page_size"| Page1["page = 0"]
        Pos2 -->|"page = pos / page_size"| Page2["page = 1"]
        Pos3 -->|"page = pos / page_size"| Page3["page = 2"]
        
        Pos1 -->|"offset = pos % page_size"| Offset1["offset = 63"]
        Pos2 -->|"offset = pos % page_size"| Offset2["offset = 64"]
        Pos3 -->|"offset = pos % page_size"| Offset3["offset = 65"]
    end
    
    subgraph "Sparse Array Structure"
        SparseVec["sparse: vector&lt;pointer&gt;"]
        Page0["sparse[0] = page ptr"]
        Page1_["sparse[1] = page ptr"]
        Page2_["sparse[2] = page ptr"]
        
        SparseVec --> Page0
        SparseVec --> Page1_
        SparseVec --> Page2_
    end
    
    Page1 -.allocates on demand.-> Page0
    Page2 -.allocates on demand.-> Page1_
    Page3 -.allocates on demand.-> Page2_
```

The page size is configurable via `entt_traits<Entity>::page_size`, defaulting to `ENTT_SPARSE_PAGE` (typically 4096).

**Sources:** [src/entt/entity/sparse_set.hpp:172-212](), [src/entt/entity/entity.hpp:162-168]()

## Deletion Policies

The `deletion_policy` enum determines how `basic_sparse_set` handles entity removal, affecting performance, memory usage, and iteration characteristics.

### Policy Comparison

| Policy | `size()` After Delete | Iteration Order | Tombstones | Use Case |
|--------|----------------------|-----------------|------------|----------|
| `swap_and_pop` | Decreases | Unstable | None | Default, fastest removal |
| `in_place` | Unchanged | Stable | Yes | Stable iteration, requires `compact()` |
| `swap_only` | Unchanged | Partially stable | Version bumps | Groups/observers |

**Sources:** [src/entt/entity/sparse_set.hpp:253-311]()

### swap_and_pop Policy

Default policy: swaps the removed entity with the last entity, then pops:

```mermaid
sequenceDiagram
    participant User
    participant SparseSet as basic_sparse_set
    participant Packed as packed array
    participant Sparse as sparse array
    
    Note over Packed: [e1, e2, e3, e4]
    
    User->>SparseSet: erase(e2)
    SparseSet->>Sparse: sparse_ref(e2) gets index 1
    SparseSet->>Sparse: sparse_ref(e4) = 1
    SparseSet->>Packed: packed[1] = packed[3]
    SparseSet->>Packed: pop_back()
    
    Note over Packed: [e1, e4, e3]
    Note over SparseSet: size() = 3
```

**Sources:** [src/entt/entity/sparse_set.hpp:264-276](), [test/entt/entity/sparse_set.cpp:184-199]()

### in_place Policy

Leaves tombstones in the packed array, maintaining stable positions:

```mermaid
sequenceDiagram
    participant User
    participant SparseSet as basic_sparse_set
    participant Packed as packed array
    participant Sparse as sparse array
    participant Head as free list head
    
    Note over Packed: [e1, e2, e3, e4]
    Note over Head: head = max_size
    
    User->>SparseSet: erase(e2)
    SparseSet->>Sparse: pos = entity_to_pos(e2)
    SparseSet->>Sparse: sparse_ref(e2) = null
    SparseSet->>Packed: packed[1] = combine(head, tombstone)
    SparseSet->>Head: head = 1
    
    Note over Packed: [e1, tombstone, e3, e4]
    Note over Head: head = 1
    Note over SparseSet: size() = 4, free_list() = 1
```

**Sources:** [src/entt/entity/sparse_set.hpp:282-286](), [test/entt/entity/sparse_set.cpp:200-215]()

### swap_only Policy

Swaps to create a "valid/invalid" prefix structure without decreasing size:

```mermaid
graph LR
    subgraph "Before erase(e2)"
        B1["[0] e1"]
        B2["[1] e2"]
        B3["[2] e3"]
        B4["[3] e4"]
        BH["head = 4"]
    end
    
    subgraph "After erase(e2)"
        A1["[0] e1"]
        A2["[1] e3"]
        A3["[2] next(e2)"]
        A4["[3] e4"]
        AH["head = 3"]
    end
    
    subgraph "Valid Region"
        V1["[0] e1"]
        V2["[1] e3"]
    end
    
    subgraph "Invalid Region"
        I1["[2] next(e2)"]
        I2["[3] e4"]
    end
    
    B1 --> A1
    B2 --> A2
    B3 --> A3
    B4 --> A4
    BH --> AH
    
    A1 -.part of.-> V1
    A2 -.part of.-> V2
    A3 -.part of.-> I1
    A4 -.part of.-> I2
```

**Sources:** [src/entt/entity/sparse_set.hpp:253-258](), [test/entt/entity/sparse_set.cpp:216-241]()

## basic_storage Class

### Architecture

`basic_storage<Type, Entity, Allocator>` extends `basic_sparse_set` to store component data alongside entities:

```mermaid
graph TB
    subgraph "basic_storage Inheritance"
        Storage["basic_storage&lt;Type&gt;"]
        BaseSparseSet["basic_sparse_set&lt;Entity&gt;"]
        
        Storage --|inherits| BaseSparseSet
    end
    
    subgraph "Storage Data Members"
        Payload["payload<br/>vector&lt;pointer&gt;<br/>paged component data"]
        TraitsType["component_traits&lt;Type&gt;"]
    end
    
    subgraph "Parallel Arrays"
        PackedArr["packed array<br/>[e0, e1, e2, ...]<br/>from base class"]
        PayloadArr["payload pages<br/>[c0, c1, c2, ...]<br/>parallel to packed"]
    end
    
    Storage --> Payload
    Storage -.uses.-> TraitsType
    BaseSparseSet --> PackedArr
    Payload --> PayloadArr
    
    PackedArr -.same indices.-> PayloadArr
```

**Sources:** [src/entt/entity/storage.hpp:228-233](), [src/entt/entity/storage.hpp:237-261]()

### Component Access Methods

`basic_storage` provides type-safe component access:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get(entity)` | `Type&` or `const Type&` | Retrieve component reference |
| `get_as_tuple(entity)` | `std::tuple<Type&>` | Component as tuple |
| `emplace(entity, args...)` | `Type&` | Construct component in-place |
| `patch(entity, func...)` | `Type&` | Modify with callback(s) |
| `insert(first, last, value)` | `iterator` | Batch insert with copy |
| `insert(first, last, from)` | `iterator` | Batch insert from range |

**Sources:** [src/entt/entity/storage.hpp:644-748]()

### Storage Iterators

`basic_storage` provides specialized iterators over component data:

```mermaid
graph TB
    subgraph "Iterator Types"
        BaseIter["base_type::iterator<br/>(entity iterator)"]
        StorageIter["storage_iterator<br/>(component iterator)"]
        ExtendedIter["extended_storage_iterator<br/>(entity + component)"]
    end
    
    subgraph "Iterable Adaptors"
        Each["each()<br/>returns iterable"]
        Reach["reach()<br/>returns reverse_iterable"]
    end
    
    subgraph "Iterator Tuple"
        Tuple["std::tuple&lt;entity, Type&amp;&gt;"]
    end
    
    BaseIter -.combined with.-> StorageIter
    StorageIter --> ExtendedIter
    ExtendedIter --> Each
    ExtendedIter --> Reach
    ExtendedIter --> Tuple
```

**Sources:** [src/entt/entity/storage.hpp:26-210](), [src/entt/entity/storage.hpp:751-781]()

### Paged Component Storage

Components are stored in pages parallel to the entity packed array:

```mermaid
graph LR
    subgraph "Entity Index 0-127"
        E0["Entity Packed[0]"]
        E127["Entity Packed[127]"]
    end
    
    subgraph "Entity Index 128-255"
        E128["Entity Packed[128]"]
        E255["Entity Packed[255]"]
    end
    
    subgraph "Component Page 0"
        P0["payload[0]<br/>[Component 0..127]"]
    end
    
    subgraph "Component Page 1"
        P1["payload[1]<br/>[Component 128..255]"]
    end
    
    E0 -->|parallel index| P0
    E127 -->|parallel index| P0
    E128 -->|parallel index| P1
    E255 -->|parallel index| P1
```

The function `element_at(pos)` computes: `payload[pos / page_size][pos % page_size]`

**Sources:** [src/entt/entity/storage.hpp:237-261]()

## Component Traits

### component_traits Template

The `component_traits<Type, Entity>` template customizes storage behavior per component type:

```mermaid
graph TB
    subgraph "component_traits&lt;Type&gt;"
        PageSize["page_size<br/>(default ENTT_SPARSE_PAGE)"]
        InPlace["in_place_delete<br/>(default false)"]
    end
    
    subgraph "Impact on basic_storage"
        Policy["deletion_policy<br/>in_place vs swap_and_pop"]
        Allocation["Page allocation size"]
    end
    
    subgraph "Example Specializations"
        SmallPage["component_traits&lt;Widget&gt;<br/>page_size = 4"]
        InPlaceDelete["component_traits&lt;HeavyType&gt;<br/>in_place_delete = true"]
        Default["component_traits&lt;int&gt;<br/>uses defaults"]
    end
    
    InPlace --> Policy
    PageSize --> Allocation
```

**Trait Configuration Example:**

```cpp
template<>
struct entt::component_traits<MyType> {
    static constexpr auto page_size = 512u;
    static constexpr auto in_place_delete = true;
};
```

**Sources:** [src/entt/entity/storage.hpp:232-235](), [test/entt/entity/storage.cpp:64-74]()

### Empty Type Optimization

When `component_traits<Type>::page_size == 0u`, a specialized `basic_storage` implementation is used that stores no component data (only entity membership):

```mermaid
graph TB
    subgraph "Normal Storage"
        NormalStorage["basic_storage&lt;int&gt;"]
        NormalPayload["payload array<br/>(stores components)"]
        
        NormalStorage --> NormalPayload
    end
    
    subgraph "Empty Type Storage"
        EmptyStorage["basic_storage&lt;EmptyTag&gt;"]
        NoPayload["NO payload array<br/>(tag component)"]
        OnlySet["only basic_sparse_set"]
        
        EmptyStorage --> NoPayload
        EmptyStorage --> OnlySet
    end
    
    subgraph "Specialization"
        Condition["component_traits&lt;Type&gt;::page_size == 0"]
    end
    
    Condition -.selects.-> EmptyStorage
```

**Sources:** [src/entt/entity/storage.hpp:788-817]()

## Iterator Design

### sparse_set_iterator

The `sparse_set_iterator` provides reverse iteration over the packed array (newest entities first):

```mermaid
graph LR
    subgraph "Iterator State"
        Packed["const Container* packed"]
        Offset["difference_type offset"]
    end
    
    subgraph "Operations"
        Deref["operator*<br/>returns packed[index()]"]
        Index["index() = offset - 1"]
        Incr["operator++<br/>decrements offset"]
        Decr["operator--<br/>increments offset"]
    end
    
    subgraph "Reverse Iteration"
        Begin["begin() → offset = size()"]
        End["end() → offset = 0"]
    end
    
    Packed --> Deref
    Offset --> Index
    Index --> Deref
    Incr -.moves toward.-> End
    Decr -.moves toward.-> Begin
```

**Sources:** [src/entt/entity/sparse_set.hpp:23-134]()

### storage_iterator

The `storage_iterator` navigates paged component data:

```mermaid
graph TB
    subgraph "storage_iterator Implementation"
        PayloadPtr["Container* payload<br/>(vector of pages)"]
        Offset["difference_type offset"]
    end
    
    subgraph "Element Access"
        Index["index() = offset - 1"]
        PageCalc["page = index / Page"]
        OffsetCalc["page_offset = index % Page"]
        Access["(*payload)[page][page_offset]"]
    end
    
    Index --> PageCalc
    Index --> OffsetCalc
    PageCalc --> Access
    OffsetCalc --> Access
```

**Sources:** [src/entt/entity/storage.hpp:26-147]()

### extended_storage_iterator

Combines entity and component iterators for the `each()` pattern:

```mermaid
graph LR
    subgraph "Tuple of Iterators"
        BaseIt["base_type::iterator<br/>(entities)"]
        CompIt["component iterator<br/>(components)"]
        
        Tuple["std::tuple&lt;BaseIt, CompIt&gt;"]
    end
    
    subgraph "Dereferenced Value"
        EntityRef["entity reference"]
        ComponentRef["component reference"]
        
        Result["std::tuple&lt;entity, Type&amp;&gt;"]
    end
    
    BaseIt --> Tuple
    CompIt --> Tuple
    
    Tuple -->|operator*| EntityRef
    Tuple -->|operator*| ComponentRef
    
    EntityRef --> Result
    ComponentRef --> Result
```

**Usage:**
```cpp
for(auto [entity, position] : storage.each()) {
    // entity is the entity ID
    // position is Position& component
}
```

**Sources:** [src/entt/entity/storage.hpp:148-209](), [src/entt/entity/storage.hpp:758-765]()

## Performance Characteristics

### Operation Complexity

| Operation | Sparse Set | Storage (with payload) | Notes |
|-----------|------------|------------------------|-------|
| `contains(entity)` | O(1) | O(1) | Version check avoids packed access |
| `index(entity)` | O(1) | O(1) | Direct sparse array lookup |
| `get(entity)` | N/A | O(1) | Parallel array indexing |
| `push(entity)` | O(1) amortized | O(1) amortized | Page allocation if needed |
| `erase(entity)` | O(1) | O(1) | Depends on policy |
| `iteration` | O(n) | O(n) | Cache-friendly sequential access |
| `sort(n)` | O(n log n) | O(n log n) | Updates sparse array indices |

**Sources:** [src/entt/entity/sparse_set.hpp:721-727](), [src/entt/entity/storage.hpp:644-651]()

### Memory Layout Benefits

The parallel array design optimizes cache usage during iteration:

```mermaid
graph TB
    subgraph "Cache-Friendly Iteration"
        direction TB
        View["view.each()"]
        
        EntitiesSequential["Entities: contiguous memory<br/>[e0|e1|e2|e3|...]"]
        ComponentsSequential["Components: contiguous per page<br/>[c0|c1|c2|c3|...]"]
        
        CacheLine["CPU Cache Line<br/>loads sequential data"]
    end
    
    View --> EntitiesSequential
    View --> ComponentsSequential
    EntitiesSequential --> CacheLine
    ComponentsSequential --> CacheLine
```

**Sources:** [src/entt/entity/storage.hpp:216-219]()

## Virtual Interface

### Polymorphic Operations

`basic_sparse_set` provides virtual methods to enable type-erased operations through base class pointers:

| Virtual Method | Override Location | Purpose |
|----------------|-------------------|---------|
| `get_at(pos)` | `basic_storage` | Return opaque pointer to component |
| `swap_or_move(from, to)` | `basic_storage` | Swap or move components |
| `pop(first, last)` | `basic_storage` | Erase range with component destruction |
| `pop_all()` | `basic_storage` | Clear all with component destruction |
| `try_emplace(entity, force_back, value)` | `basic_storage` | Construct component from opaque pointer |

These enable the registry to manipulate storage polymorphically without knowing component types.

**Sources:** [src/entt/entity/sparse_set.hpp:237-244](), [src/entt/entity/storage.hpp:313-394]()

## Advanced Features

### Sorting and Swapping

`basic_sparse_set::sort()` reorders the packed array while maintaining correct sparse array mappings:

```mermaid
sequenceDiagram
    participant User
    participant SparseSet as basic_sparse_set
    participant Packed as packed array
    participant Sparse as sparse array
    
    User->>SparseSet: sort(compare_func)
    Note over Packed: [e3, e1, e2] (unsorted)
    
    SparseSet->>Packed: std::sort with compare
    Note over Packed: [e1, e2, e3] (sorted)
    
    SparseSet->>Sparse: Update indices
    Note over Sparse: sparse_ref(e1) = 0<br/>sparse_ref(e2) = 1<br/>sparse_ref(e3) = 2
    
    SparseSet->>User: Sorted
```

**Sources:** [src/entt/entity/sparse_set.hpp:998-1019]()

### Compact Operation

The `compact()` method removes tombstones from in-place deletion:

```mermaid
graph TB
    subgraph "Before compact()"
        B0["[0] e1"]
        B1["[1] tombstone"]
        B2["[2] e3"]
        B3["[3] tombstone"]
        B4["[4] e5"]
    end
    
    subgraph "After compact()"
        A0["[0] e1"]
        A1["[1] e3"]
        A2["[2] e5"]
    end
    
    subgraph "Free List"
        Head["head = 1"]
        Points["→ tombstone at 1"]
        Then["→ tombstone at 3"]
    end
    
    B0 --> A0
    B2 --> A1
    B4 --> A2
    
    Head -.traverses.-> Points
    Points -.traverses.-> Then
```

**Sources:** [src/entt/entity/sparse_set.hpp:921-944]()

### Pinned Types

Types that are not move-constructible or move-assignable cannot be used with operations that require swapping:

```cpp
struct Pinned {
    Pinned(int v) : value(v) {}
    Pinned(const Pinned&) = delete;
    Pinned(Pinned&&) = delete;
    int value;
};

// storage<Pinned> will fail assertions on swap_or_move
```

**Sources:** [src/entt/entity/storage.hpp:318-330]()

---

# Page: Views and Groups

# Views and Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- docs/md/entity.md
- src/entt/entity/group.hpp
- src/entt/entity/registry.hpp
- src/entt/entity/view.hpp
- test/entt/entity/group.cpp
- test/entt/entity/registry.cpp
- test/entt/entity/view.cpp

</details>



Views and groups are compile-time query systems that enable efficient iteration over entities with specific component combinations. They provide different performance/flexibility tradeoffs for accessing entity-component data.

**Scope:** This page covers `basic_view` and `basic_group` query systems. For dynamic runtime queries, see [Runtime Views and Helpers](#3.4). For the underlying storage architecture, see [Storage and Sparse Sets](#3.2). For obtaining views and groups from a registry, see [Registry](#3.1).

---

## Query System Architecture

The query systems in EnTT operate on component storage pools managed by the registry. Both views and groups provide filtered access to entities, but differ in their performance characteristics and memory overhead.

```mermaid
graph TB
    subgraph Registry["basic_registry"]
        R_CREATE["create()/destroy()"]
        R_EMPLACE["emplace<T>()"]
        R_VIEW["view<Get...>()"]
        R_GROUP["group<Owned...>(get<Get...>)"]
    end
    
    subgraph Storage_Pools["Component Storage Pools"]
        S_INT["storage<int>"]
        S_CHAR["storage<char>"]
        S_VEL["storage<velocity>"]
    end
    
    subgraph View_System["View System"]
        V_COMMON["basic_common_view"]
        V_SINGLE["basic_view (single)"]
        V_MULTI["basic_view (multi)"]
        V_ITER["view_iterator"]
    end
    
    subgraph Group_System["Group System"]
        G_HANDLER["group_handler"]
        G_NONOWN["basic_group (non-owning)"]
        G_OWN["basic_group (owning)"]
        G_ITER["extended_group_iterator"]
    end
    
    R_VIEW --> V_SINGLE
    R_VIEW --> V_MULTI
    R_GROUP --> G_NONOWN
    R_GROUP --> G_OWN
    
    V_SINGLE --> S_INT
    V_MULTI --> S_INT
    V_MULTI --> S_CHAR
    
    G_HANDLER --> S_INT
    G_HANDLER --> S_CHAR
    G_HANDLER --> S_VEL
    G_NONOWN --> G_HANDLER
    G_OWN --> G_HANDLER
    
    R_EMPLACE --> S_INT
    R_EMPLACE --> S_CHAR
    
    V_ITER -.iterates.-> S_INT
    G_ITER -.iterates.-> G_HANDLER
```

**Diagram: Query System Integration with Registry and Storage**

Sources: [src/entt/entity/registry.hpp:232-1589](), [src/entt/entity/view.hpp:221-222](), [src/entt/entity/group.hpp:250-257]()

---

## Views

Views are lightweight, non-owning query objects that iterate entities possessing specific components. They perform filtering during iteration without maintaining internal state.

### View Template Specializations

```mermaid
graph TB
    subgraph View_Base["View Type Hierarchy"]
        COMMON["basic_common_view<Type, Checked, Get, Exclude>"]
        VIEW_PRIMARY["basic_view (primary template - undefined)"]
    end
    
    subgraph Single_Storage["Single Storage Specialization"]
        STORAGE_VIEW["basic_storage_view<Type, Policy>"]
        SINGLE["basic_view<get_t<Storage>, exclude_t<>>"]
    end
    
    subgraph Multi_Storage["Multi Storage Specialization"]
        MULTI["basic_view<get_t<Get...>, exclude_t<Exclude...>>"]
        MULTI_BASE["inherits basic_common_view"]
    end
    
    subgraph Iterator_Types["Iterator Types"]
        V_ITER["view_iterator<Type, Checked, Get, Exclude>"]
        EXT_ITER["extended_view_iterator<It, Get...>"]
    end
    
    VIEW_PRIMARY -.specializes.-> STORAGE_VIEW
    VIEW_PRIMARY -.specializes.-> SINGLE
    VIEW_PRIMARY -.specializes.-> MULTI
    
    MULTI --> MULTI_BASE
    SINGLE --> STORAGE_VIEW
    
    SINGLE --> V_ITER
    MULTI --> V_ITER
    MULTI --> EXT_ITER
    
    STORAGE_VIEW -.policy: swap_and_pop.-> V_ITER
    STORAGE_VIEW -.policy: in_place.-> V_ITER
```

**Diagram: View Template Structure and Specializations**

Sources: [src/entt/entity/view.hpp:221-222](), [src/entt/entity/view.hpp:232-417](), [src/entt/entity/view.hpp:432-674](), [src/entt/entity/view.hpp:682-843]()

### Creating Views

Views are obtained from the registry using template parameters that specify components to include and exclude:

| Method | Description | File Reference |
|--------|-------------|----------------|
| `registry.view<T>()` | Single component view | [src/entt/entity/registry.hpp:1000-1018]() |
| `registry.view<T1, T2>()` | Multi-component view | [src/entt/entity/registry.hpp:1000-1018]() |
| `registry.view<T>(entt::exclude<E>)` | View with exclusion filter | [src/entt/entity/registry.hpp:1000-1018]() |

Views use `get_t<...>` for components to retrieve and `exclude_t<...>` for components to filter out.

Sources: [src/entt/entity/registry.hpp:1000-1018](), [src/entt/entity/view.hpp:490-501]()

### View Iteration Strategy

Views automatically select the smallest storage as the leading pool and validate entities during iteration:

```mermaid
graph LR
    subgraph Leading_Selection["Leading Storage Selection"]
        REFRESH["refresh()"]
        SMALLEST["Find smallest storage"]
        INDEX["Set index to smallest"]
    end
    
    subgraph Iteration_Flow["Iteration Process"]
        BEGIN["begin()"]
        ITERATOR["view_iterator"]
        VALIDATE["valid(entity)"]
        CHECK_ALL["all_of() on other pools"]
        CHECK_NONE["none_of() on exclude"]
        NEXT["++iterator"]
    end
    
    subgraph Validation_Logic["Entity Validation"]
        TOMB["Check != tombstone"]
        ALL_POOLS["Check all get pools"]
        NO_EXCLUDE["Check no exclude pools"]
    end
    
    REFRESH --> SMALLEST
    SMALLEST --> INDEX
    
    BEGIN --> ITERATOR
    ITERATOR --> VALIDATE
    VALIDATE --> TOMB
    VALIDATE --> ALL_POOLS
    VALIDATE --> NO_EXCLUDE
    TOMB --> NEXT
    ALL_POOLS --> NEXT
    NO_EXCLUDE --> NEXT
```

**Diagram: View Iteration and Leading Storage Selection**

Sources: [src/entt/entity/view.hpp:239-254](), [src/entt/entity/view.hpp:311-319](), [src/entt/entity/view.hpp:62-128]()

The `view_iterator` validates each entity by checking:
1. Tombstone status (for in-place deletion policies)
2. Presence in all "get" pools
3. Absence from all "exclude" pools

Sources: [src/entt/entity/view.hpp:69-73]()

### Single-Storage Views

Single-storage views iterate a single component type. They are optimized based on the storage's deletion policy:

| Deletion Policy | Iterator Type | Tombstone Check | File Reference |
|-----------------|---------------|-----------------|----------------|
| `swap_and_pop` | `storage::iterator` | No | [src/entt/entity/view.hpp:706]() |
| `swap_only` | `storage::iterator` | No | [src/entt/entity/view.hpp:706]() |
| `in_place` | `view_iterator<Checked=true>` | Yes | [src/entt/entity/view.hpp:706]() |

Single-storage views provide direct access to the underlying storage via `handle()` and the arrow operator `operator->()`:

Sources: [src/entt/entity/view.hpp:682-843](), [src/entt/entity/view.hpp:714-716]()

### Multi-Storage Views

Multi-storage views iterate entities present in all specified "get" storages while absent from "exclude" storages:

```mermaid
graph TB
    subgraph View_Construction["Multi-Storage View Creation"]
        POOLS["pools: array<Type*, Get>"]
        FILTER["filter: array<Type*, Exclude>"]
        PLACEHOLDER["placeholder (for uninitialized)"]
    end
    
    subgraph Leading_Storage["Leading Storage Management"]
        INIT_INDEX["index = Get (invalid)"]
        REFRESH_CALL["refresh()"]
        SELECT["Select smallest pool"]
        UPDATE_INDEX["Update index"]
    end
    
    subgraph Storage_Access["Storage Access Methods"]
        POOL_AT["pool_at(pos)"]
        FILTER_AT["filter_at(pos)"]
        STORAGE_T["storage<Type>()"]
        STORAGE_IDX["storage<Index>()"]
    end
    
    POOLS --> INIT_INDEX
    FILTER --> INIT_INDEX
    INIT_INDEX --> REFRESH_CALL
    REFRESH_CALL --> SELECT
    SELECT --> UPDATE_INDEX
    
    UPDATE_INDEX --> POOL_AT
    UPDATE_INDEX --> FILTER_AT
    POOL_AT --> STORAGE_T
    POOL_AT --> STORAGE_IDX
    FILTER_AT --> STORAGE_T
```

**Diagram: Multi-Storage View Internal Structure**

Sources: [src/entt/entity/view.hpp:258-296](), [src/entt/entity/view.hpp:432-674]()

The `basic_view` specialization for multiple storages inherits from `basic_common_view` which provides:
- Leading storage selection via `refresh()`
- Iterator creation with validation logic
- Component access via `get<T>()` or `get<Index>()`

Sources: [src/entt/entity/view.hpp:232-417]()

### View Combination

Views can be combined using the `operator|` to create more specific views:

```mermaid
graph LR
    subgraph View_Combination["View Combination Operation"]
        V1["view<Position, Velocity>"]
        V2["view<Renderable>"]
        OP["|"]
        RESULT["view<Position, Velocity, Renderable>"]
    end
    
    V1 --> OP
    V2 --> OP
    OP --> RESULT
    
    subgraph Implementation["view_pack Function"]
        POOLS["Merge pools arrays"]
        FILTERS["Merge filter arrays"]
        REFRESH["Call refresh()"]
    end
    
    OP --> POOLS
    POOLS --> FILTERS
    FILTERS --> REFRESH
```

**Diagram: View Combination with Pipe Operator**

Sources: [src/entt/entity/view.hpp:657-673](), [src/entt/entity/view.hpp:50-59]()

The `view_pack` internal function merges the storage pointers and filter arrays from both views, then refreshes to select the new leading storage.

---

## Groups

Groups are pre-computed query objects that maintain entity lists through signal handlers. Owning groups additionally reorganize component data in memory for cache-optimized access.

### Group Types and Ownership

```mermaid
graph TB
    subgraph Group_Hierarchy["Group Type Hierarchy"]
        PRIMARY["basic_group (primary - undefined)"]
        NON_OWN["basic_group<owned_t<>, get_t<Get...>, exclude_t<Exclude...>>"]
        OWN["basic_group<owned_t<Owned...>, get_t<Get...>, exclude_t<Exclude...>>"]
    end
    
    subgraph Handler_Types["Group Handler Types"]
        HANDLER_BASE["group_descriptor (base)"]
        HANDLER_NON["group_handler<Type, 0, Get, Exclude>"]
        HANDLER_OWN["group_handler<Type, Owned, Get, Exclude>"]
    end
    
    subgraph Storage_Management["Storage Organization"]
        SPARSE_SET["sparse_set (for non-owning)"]
        PREFIX["Contiguous prefix (for owning)"]
        LENGTH["len: size_t"]
    end
    
    PRIMARY -.specializes.-> NON_OWN
    PRIMARY -.specializes.-> OWN
    
    NON_OWN --> HANDLER_NON
    OWN --> HANDLER_OWN
    
    HANDLER_BASE --> HANDLER_NON
    HANDLER_BASE --> HANDLER_OWN
    
    HANDLER_NON --> SPARSE_SET
    HANDLER_NON --> LENGTH
    HANDLER_OWN --> PREFIX
    HANDLER_OWN --> LENGTH
```

**Diagram: Group Type Hierarchy and Handler Relationships**

Sources: [src/entt/entity/group.hpp:256-257](), [src/entt/entity/group.hpp:94-100](), [src/entt/entity/group.hpp:103-179](), [src/entt/entity/group.hpp:182-245]()

### Group Handler Mechanism

Groups use signal handlers to maintain their entity lists automatically:

```mermaid
sequenceDiagram
    participant Registry
    participant Storage
    participant Handler as group_handler
    participant Group as basic_group
    
    Note over Registry,Handler: Group Creation Phase
    Registry->>Handler: Construct handler
    Handler->>Storage: on_construct().connect<push_on_construct>
    Handler->>Storage: on_destroy().connect<remove_if>
    Handler->>Handler: common_setup() - initial scan
    
    Note over Registry,Group: Component Lifecycle
    Registry->>Storage: emplace<T>(entity)
    Storage->>Handler: push_on_construct(entity)
    Handler->>Handler: Check all conditions
    alt Entity matches criteria
        Handler->>Handler: Add to entity list / swap
    end
    
    Registry->>Storage: erase<T>(entity)
    Storage->>Handler: remove_if(entity)
    Handler->>Handler: Remove from entity list / swap back
```

**Diagram: Group Handler Signal Connection and Lifecycle**

Sources: [src/entt/entity/group.hpp:132-149](), [src/entt/entity/group.hpp:106-130]()

The `group_handler` connects to storage signals during construction:
- `on_construct` → `push_on_construct`: Adds entities matching criteria
- `on_destroy` → `remove_if`: Removes entities from the group
- `on_construct` (exclude) → `remove_if`: Removes entities gaining excluded components
- `on_destroy` (exclude) → `push_on_destroy`: Re-adds entities losing excluded components

Sources: [src/entt/entity/group.hpp:147-148](), [src/entt/entity/group.hpp:219-220]()

### Non-Owning Groups

Non-owning groups maintain a separate `sparse_set` containing entities that match the query criteria:

| Characteristic | Implementation | File Reference |
|----------------|----------------|----------------|
| Storage type | `sparse_set<entity_type>` | [src/entt/entity/group.hpp:244]() |
| Memory overhead | Additional sparse set per group | [src/entt/entity/group.hpp:242-244]() |
| Iteration | Iterate internal sparse set | [src/entt/entity/group.hpp:400-411]() |
| Component access | Indirection through storage pools | [src/entt/entity/group.hpp:508-519]() |

Non-owning groups are created when no components are specified in the `owned_t<>` parameter:

Sources: [src/entt/entity/group.hpp:281-662](), [src/entt/entity/registry.hpp:1046-1082]()

### Owning Groups

Owning groups rearrange component data in owned storages to maintain a contiguous prefix of entities matching the group criteria:

```mermaid
graph TB
    subgraph Owned_Storage["Owned Storage Memory Layout"]
        ENTITIES["Entity Array"]
        COMPONENTS["Component Array"]
        
        subgraph Prefix["Group Prefix (len entities)"]
            E_PREFIX["Entities in group"]
            C_PREFIX["Components in group"]
        end
        
        subgraph Suffix["Remaining Entities"]
            E_SUFFIX["Other entities"]
            C_SUFFIX["Other components"]
        end
        
        ENTITIES --> E_PREFIX
        ENTITIES --> E_SUFFIX
        COMPONENTS --> C_PREFIX
        COMPONENTS --> C_SUFFIX
    end
    
    subgraph Operations["Swap Operations"]
        ADD["push_on_construct()"]
        REMOVE["remove_if()"]
        SWAP["swap_elements()"]
    end
    
    ADD --> SWAP
    REMOVE --> SWAP
    SWAP --> E_PREFIX
    SWAP --> C_PREFIX
```

**Diagram: Owning Group Memory Layout and Swap Operations**

Sources: [src/entt/entity/group.hpp:106-110](), [src/entt/entity/group.hpp:112-130]()

When an entity enters or exits the group, `swap_elements()` is called on all owned storages to maintain the contiguous prefix:

Sources: [src/entt/entity/group.hpp:106-110]()

### Full-Owning vs Partial-Owning Groups

| Group Type | Owned Components | Get Components | Performance | File Reference |
|------------|------------------|----------------|-------------|----------------|
| Full-owning | All queried components | None | Fastest iteration | [src/entt/entity/group.hpp:695-892]() |
| Partial-owning | Subset of components | Remaining components | Fast owned access, indirect get access | [src/entt/entity/group.hpp:695-892]() |

Full-owning groups provide direct array access to all components via `raw()`:

Sources: [test/entt/entity/group.cpp:806-807]()

### Group Sorting

Groups can be sorted by entity ID, component values, or according to another container's order:

| Sort Method | Signature | File Reference |
|-------------|-----------|----------------|
| By entity | `sort([](entity, entity) -> bool)` | [src/entt/entity/group.hpp:623-641]() |
| By component(s) | `sort<T...>([](const T&...) -> bool)` | [src/entt/entity/group.hpp:623-641]() |
| As container | `sort_as(begin, end)` | [src/entt/entity/group.hpp:653-658]() |

Sorting affects the order of entities in the group's entity list and the order of components in owned storages.

Sources: [src/entt/entity/group.hpp:573-641](), [src/entt/entity/group.hpp:653-658]()

---

## Performance Characteristics

```mermaid
graph LR
    subgraph Query_Types["Query Type Performance"]
        V["View"]
        NG["Non-Owning Group"]
        PG["Partial-Owning Group"]
        FG["Full-Owning Group"]
    end
    
    subgraph Characteristics["Performance Metrics"]
        ITER["Iteration Speed"]
        MEM["Memory Overhead"]
        MAINT["Maintenance Cost"]
        FLEX["Flexibility"]
    end
    
    V -.slowest.-> ITER
    V -.zero.-> MEM
    V -.zero.-> MAINT
    V -.highest.-> FLEX
    
    NG -.medium.-> ITER
    NG -.sparse_set.-> MEM
    NG -.signal_handlers.-> MAINT
    NG -.medium.-> FLEX
    
    PG -.fast.-> ITER
    PG -.sparse_set + prefixes.-> MEM
    PG -.signal_handlers + swaps.-> MAINT
    PG -.low.-> FLEX
    
    FG -.fastest.-> ITER
    FG -.sparse_set + prefixes.-> MEM
    FG -.signal_handlers + swaps.-> MAINT
    FG -.lowest.-> FLEX
```

**Diagram: Performance Trade-offs Between Query Types**

| Feature | View | Non-Owning Group | Owning Group |
|---------|------|------------------|--------------|
| Creation cost | None | Signal connection + scan | Signal connection + scan |
| Iteration speed | Validates each entity | Direct entity list | Contiguous component access |
| Memory overhead | None | One sparse set | Sparse set + reorganized storage |
| Cache efficiency | Poor to medium | Medium | Excellent |
| Component add/remove | No overhead | Entity list update | Swap operations in owned pools |
| Sorting support | Via storage | Via internal list | Via internal list + owned pools |
| Constraints | None | Cannot own components of other groups | Cannot own components with in-place deletion |

Sources: [docs/md/entity.md:48-62](), [src/entt/entity/group.hpp:697]()

### When to Use Each

**Use Views when:**
- Query patterns are dynamic or infrequent
- Memory is constrained
- Component add/remove is frequent
- Maximum flexibility is required

**Use Non-Owning Groups when:**
- Query is performed frequently
- Components shouldn't be reorganized in memory
- Moderate performance improvement is sufficient

**Use Owning Groups when:**
- Query is in hot path (e.g., every frame)
- Cache efficiency is critical
- Component combinations are stable
- Memory overhead is acceptable

Sources: [docs/md/entity.md:48-62]()

---

## Common Iteration Patterns

Both views and groups provide multiple iteration interfaces:

### Range-Based Iteration

```cpp
// View iteration
for(auto entity : view) {
    // Process entity
}

// Group iteration  
for(auto entity : group) {
    // Process entity
}
```

Sources: [test/entt/entity/view.cpp:48-52](), [test/entt/entity/group.cpp:52-56]()

### Each with Components

```cpp
// View with callback
view.each([](auto entity, auto& comp1, auto& comp2) {
    // Use components
});

// Group with callback
group.each([](auto entity, auto& owned, auto& get) {
    // Use components
});
```

Sources: [src/entt/entity/view.hpp:633-636](), [src/entt/entity/group.hpp:543-552]()

### Iterable Objects

The `each()` method returns iterable objects that provide tuples containing the entity and component references:

```cpp
// Structured binding iteration
for(auto [entity, comp1, comp2] : view.each()) {
    // Use components
}

for(auto [entity, owned, get] : group.each()) {
    // Use components
}
```

Sources: [src/entt/entity/view.hpp:647-649](), [src/entt/entity/group.hpp:567-570]()

The iterable objects use `extended_view_iterator` and `extended_group_iterator` which bundle component access with iteration.

Sources: [src/entt/entity/view.hpp:140-198](), [src/entt/entity/group.hpp:24-92]()

---

## Storage Access

Both views and groups provide direct access to underlying storage pools:

| Method | Return Type | Description | File Reference |
|--------|-------------|-------------|----------------|
| `storage<T>()` | `storage<T>*` | Access by component type | [src/entt/entity/view.hpp:534-537]() |
| `storage<Index>()` | `auto*` | Access by template index | [src/entt/entity/view.hpp:544-551]() |
| `handle()` | `const common_type*` | Leading storage for views | [src/entt/entity/view.hpp:325-327]() |
| `handle()` | `const common_type&` | Group's internal storage | [src/entt/entity/group.hpp:336-338]() |

Groups distinguish between owned, get, and exclude storages based on the template parameter index.

Sources: [src/entt/entity/view.hpp:534-578](), [src/entt/entity/group.hpp:345-359]()

---

## Exclusion Filters

Both views and groups support exclusion filters via `exclude_t<>`:

```cpp
// View excluding components
auto view = registry.view<Position>(entt::exclude<Dead, Hidden>);

// Group excluding components  
auto group = registry.group<Velocity>(entt::get<Position>, entt::exclude<Dead>);
```

Excluded components are validated during iteration for views and tracked through signal handlers for groups.

Sources: [src/entt/entity/view.hpp:432-674](), [src/entt/entity/group.hpp:281-662](), [test/entt/entity/group.cpp:462-508]()

---

## Group Constraints and Limitations

### Owning Group Restrictions

1. **Deletion Policy Constraint**: Owned components cannot use `in_place` deletion policy
   Sources: [src/entt/entity/group.hpp:697]()

2. **Exclusive Ownership**: A component can only be owned by one group at a time
   Sources: [src/entt/entity/registry.hpp:1046-1082]()

3. **Sorting Limitations**: Sorting an owned storage directly affects all groups owning it
   Sources: [docs/md/entity.md:698-699]()

### Group Creation

Groups must be created through the registry using:
- `registry.group<Owned...>(entt::get<Get...>, entt::exclude<Exclude...>)` - Creates or returns existing group
- `registry.group_if_exists<Owned...>(...)` - Returns existing group or invalid group

The registry maintains shared ownership of group handlers to ensure they persist.

Sources: [src/entt/entity/registry.hpp:1046-1082](), [src/entt/entity/registry.hpp:1095-1130]()

---

## Advanced View Features

### Using Specific Storage

Multi-storage views can be directed to use a specific storage as leading:

```cpp
view.use<ComponentType>();  // By type
view.use<Index>();          // By index
```

This overrides the automatic smallest-storage selection.

Sources: [src/entt/entity/view.hpp:515-527]()

### View Refresh

Views can be refreshed to recompute the leading storage:

```cpp
view.refresh();
```

This is necessary after swapping storage pointers or when storage sizes change significantly.

Sources: [src/entt/entity/view.hpp:311-319]()

### Const-Correctness

Views preserve const-correctness through template parameters:

```cpp
auto view = registry.view<int>();              // Non-const access
auto cview = registry.view<const int>();       // Const access
auto mixed = registry.view<int, const char>(); // Mixed access
```

Sources: [src/entt/entity/view.hpp:490-509](), [test/entt/entity/view.cpp:215-254]()

---

## Iterator Types and Characteristics

### View Iterators

| Iterator Type | Policy | Validation | File Reference |
|---------------|--------|------------|----------------|
| `storage::iterator` | `swap_and_pop`, `swap_only` | None | [src/entt/entity/view.hpp:706-708]() |
| `view_iterator<Checked=true>` | `in_place` | Tombstone check | [src/entt/entity/view.hpp:62-128]() |
| `view_iterator<Checked=false>` | Multi-storage | All/none checks | [src/entt/entity/view.hpp:62-128]() |

### Group Iterators

Groups use the iterator type from their internal storage (owning) or sparse set (non-owning), wrapped in `extended_group_iterator` for component access.

Sources: [src/entt/entity/group.hpp:305-307](), [src/entt/entity/group.hpp:24-92]()

---

Sources: [src/entt/entity/view.hpp:1-1411](), [src/entt/entity/group.hpp:1-958](), [src/entt/entity/registry.hpp:1000-1130](), [docs/md/entity.md:48-62](), [test/entt/entity/view.cpp:1-1478](), [test/entt/entity/group.cpp:1-1742]()

---

# Page: Runtime Views and Helpers

# Runtime Views and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- docs/md/entity.md
- src/entt/entity/fwd.hpp
- src/entt/entity/group.hpp
- src/entt/entity/helper.hpp
- src/entt/entity/registry.hpp
- src/entt/entity/runtime_view.hpp
- src/entt/entity/view.hpp
- test/benchmark/benchmark.cpp
- test/entt/entity/group.cpp
- test/entt/entity/helper.cpp
- test/entt/entity/registry.cpp
- test/entt/entity/runtime_view.cpp
- test/entt/entity/view.cpp

</details>



This document covers EnTT's runtime view system and helper utilities that provide dynamic entity querying capabilities and convenience functions for working with the ECS at runtime. These systems enable flexible entity iteration when component types are not known at compile-time and provide utilities for registry manipulation.

For compile-time views and groups, see [Views and Groups](#3.3). For component lifecycle events, see [Signals and Reactive Extensions](#3.5).

## Runtime Views

Runtime views provide dynamic entity querying capabilities when component types cannot be determined at compile-time. Unlike compile-time views that use template parameters, runtime views use type erasure to construct queries dynamically.

### Basic Runtime View Architecture

The `basic_runtime_view` class template provides the core runtime querying functionality:

```mermaid
graph TB
    subgraph "Runtime View System"
        RV["basic_runtime_view<br/>Dynamic entity queries<br/>Type-erased storage"]
        IT["runtime_view_iterator<br/>Bidirectional iteration<br/>Validity checking"]
        POOLS["pools: vector<Type*><br/>Required storages<br/>Intersection logic"]
        FILTER["filter: vector<Type*><br/>Excluded storages<br/>Exclusion logic"]
    end
    
    subgraph "Storage Integration"
        SPARSE["basic_sparse_set<br/>Base storage type<br/>Common interface"]
        STORAGE["basic_storage<br/>Component containers<br/>Type-specific data"]
    end
    
    RV --> IT
    RV --> POOLS
    RV --> FILTER
    POOLS --> SPARSE
    FILTER --> SPARSE
    STORAGE --> SPARSE
    
    style RV fill:#f9f,stroke:#333,stroke-width:2px
```

**Runtime View Construction Process**

```mermaid
sequenceDiagram
    participant Client
    participant RuntimeView as "runtime_view"
    participant Storage1 as "storage<Position>"
    participant Storage2 as "storage<Velocity>"
    
    Client->>RuntimeView: create()
    Client->>RuntimeView: iterate(pos_storage)
    RuntimeView->>Storage1: size()
    RuntimeView->>RuntimeView: add to pools vector
    
    Client->>RuntimeView: iterate(vel_storage) 
    RuntimeView->>Storage2: size()
    RuntimeView->>RuntimeView: optimize pool order
    
    Client->>RuntimeView: begin()
    RuntimeView->>Storage1: end() - offset
    RuntimeView->>RuntimeView: create iterator
    
    loop For each entity
        RuntimeView->>Storage1: contains(entity)
        RuntimeView->>Storage2: contains(entity)
        RuntimeView->>RuntimeView: validate entity
    end
```

Sources: [src/entt/entity/runtime_view.hpp:123-324](), [src/entt/entity/fwd.hpp:49-50](), [src/entt/entity/fwd.hpp:130-133]()

### Runtime View Usage Patterns

Runtime views support the same iteration patterns as compile-time views but require manual component access:

| Operation | Runtime View | Compile-time View |
|-----------|--------------|-------------------|
| Construction | `runtime_view.iterate(storage)` | `registry.view<Component>()` |
| Iteration | `for(auto entity : view)` | `for(auto entity : view)` |
| Component Access | `registry.get<T>(entity)` | Direct parameter unpacking |
| Exclusion | `view.exclude(storage)` | Template exclude parameter |

The runtime view automatically selects the smallest storage as the leading container for optimal iteration performance.

Sources: [src/entt/entity/runtime_view.hpp:229-247](), [test/benchmark/benchmark.cpp:482-627]()

## Registry Conversion Helpers

The helper system provides convenient conversion utilities for transforming registries into views and groups with proper constness handling.

### Registry to View Conversion

The `as_view` class template converts registries to appropriately typed views:

```mermaid
graph LR
    subgraph "as_view Helper"
        AV["as_view<Registry><br/>Registry converter<br/>Type deduction"]
        DISPATCH["dispatch()<br/>Template parameter<br/>resolution"]
    end
    
    subgraph "Registry Integration"
        REG["basic_registry<br/>Entity management<br/>Storage coordination"]
        VIEW["basic_view<br/>Compile-time queries<br/>Template-based"]
    end
    
    subgraph "Type Lists"
        GET["get_t<Components...><br/>Required components<br/>Template list"]
        EXCLUDE["exclude_t<Components...><br/>Excluded components<br/>Template list"]
    end
    
    AV --> DISPATCH
    DISPATCH --> REG
    REG --> VIEW
    GET --> DISPATCH
    EXCLUDE --> DISPATCH
    
    style AV fill:#e1f5fe,stroke:#333,stroke-width:2px
```

The conversion process handles constness propagation automatically, ensuring that const registries produce const views.

Sources: [src/entt/entity/helper.hpp:17-54]()

### Registry to Group Conversion  

The `as_group` class template provides similar functionality for group creation:

```mermaid
graph TB
    subgraph "as_group Helper"
        AG["as_group<Registry><br/>Group converter<br/>Ownership handling"]
        GD["dispatch()<br/>Owned/Get/Exclude<br/>Parameter resolution"]
    end
    
    subgraph "Group Types"
        OWNED["owned_t<Components...><br/>Owned components<br/>Rearranged storage"]
        GET_G["get_t<Components...><br/>Observed components<br/>Read-only access"]
        EXCLUDE_G["exclude_t<Components...><br/>Filtered components<br/>Exclusion logic"]
    end
    
    subgraph "Registry Methods"
        GROUP["registry.group()<br/>Create new group<br/>Mutable registry"]
        GROUP_IF["registry.group_if_exists()<br/>Existing group only<br/>Const registry"]
    end
    
    AG --> GD
    GD --> OWNED
    GD --> GET_G
    GD --> EXCLUDE_G
    GD --> GROUP
    GD --> GROUP_IF
    
    style AG fill:#f3e5f5,stroke:#333,stroke-width:2px
```

The helper automatically selects between `group()` and `group_if_exists()` based on registry constness.

Sources: [src/entt/entity/helper.hpp:57-98]()

## Utility Functions

### Component to Entity Mapping

The `to_entity` function provides reverse lookup from component instances to their associated entities:

```mermaid
graph TD
    subgraph "Component-Entity Mapping"
        COMP["Component Instance<br/>Memory address<br/>Value reference"]
        TOENT["to_entity()<br/>Reverse lookup<br/>Address calculation"]
        ENT["Entity Identifier<br/>Associated entity<br/>null if not found"]
    end
    
    subgraph "Storage Layout"
        PAGES["Paged Storage<br/>Component pages<br/>Parallel entity arrays"]
        TRAITS["component_traits<br/>Page size info<br/>Layout parameters"]
        CALC["Address Calculation<br/>Pointer arithmetic<br/>Offset computation"]
    end
    
    COMP --> TOENT
    TOENT --> PAGES
    TOENT --> TRAITS
    PAGES --> CALC
    CALC --> ENT
```

**Address Calculation Process**

The function works by:
1. Iterating through storage pages using `component_traits::page_size`
2. Calculating pointer differences within each page
3. Using parallel entity storage to find the corresponding entity
4. Returning `entt::null` if the component is not found

**Implementation Details**

The function signature is:
```cpp
template<typename... Args>
typename basic_storage<Args...>::entity_type 
to_entity(const basic_storage<Args...> &storage, 
          const typename basic_storage<Args...>::value_type &instance)
```

It requires that the component type has a non-zero `page_size` in its traits and uses pointer arithmetic to locate the entity within the paged storage structure.

Sources: [src/entt/entity/helper.hpp:125-140](), [test/entt/entity/helper.cpp:68-122]()

### Member Function Invocation

The `invoke` template function provides automatic member function calling for component lifecycle events:

```mermaid
graph LR
    subgraph "Member Function Invocation"
        INV["invoke<Member><br/>Template function<br/>Member pointer"]
        GET["registry.get()<br/>Component retrieval<br/>Type deduction"]
        CALL["Member Function Call<br/>(component.*Member)<br/>Registry + Entity args"]
    end
    
    subgraph "Signal Integration"
        SIG["Signal Handler<br/>on_construct/update/destroy<br/>Event callbacks"]
        REG_SIG["Registry Events<br/>Component lifecycle<br/>Automatic triggers"]
    end
    
    INV --> GET
    GET --> CALL
    SIG --> INV
    REG_SIG --> SIG
```

This utility automatically extracts the correct component type from the member function pointer and calls the member function with registry and entity parameters.

**Function Signature**
```cpp
template<auto Member, typename Registry = std::decay_t<nth_argument_t<0u, decltype(Member)>>>
void invoke(Registry &reg, const typename Registry::entity_type entt)
```

The function uses template metaprogramming to deduce the registry type from the member function's first parameter and requires that `Member` is a pointer to a non-static member function.

Sources: [src/entt/entity/helper.hpp:101-111](), [test/entt/entity/helper.cpp:58-66]()

## Entity Handles

Entity handles provide a convenient wrapper around entity identifiers with direct access to registry operations. The `basic_handle` class template encapsulates an entity and its associated registry.

### Handle Architecture

```mermaid
graph TB
    subgraph "Handle Types"
        BASIC["basic_handle<Registry, Scope...><br/>Entity wrapper<br/>Registry reference"]
        HANDLE["handle<br/>Alias for basic_handle<registry>"]
        CONST["const_handle<br/>Alias for basic_handle<const registry>"]
        VIEW["handle_view<Args...><br/>Scoped handle variant"]
    end
    
    subgraph "Registry Operations"
        GET["get()<br/>Component retrieval"]
        EMPLACE["emplace()<br/>Component creation"]
        REMOVE["remove()<br/>Component deletion"]
        PATCH["patch()<br/>Component update"]
    end
    
    subgraph "Entity Reference"
        ENTITY["entity_type<br/>Wrapped identifier"]
        VALID["valid()<br/>Validity check"]
        ORPHAN["orphan()<br/>Check components"]
    end
    
    BASIC --> HANDLE
    BASIC --> CONST
    BASIC --> VIEW
    
    BASIC --> GET
    BASIC --> EMPLACE
    BASIC --> REMOVE
    BASIC --> PATCH
    
    BASIC --> ENTITY
    BASIC --> VALID
    BASIC --> ORPHAN
```

### Handle Usage Patterns

Handles provide a more object-oriented interface to entity operations:

| Operation | Direct Registry | Handle |
|-----------|----------------|---------|
| Component Access | `registry.get<T>(entity)` | `handle.get<T>()` |
| Component Creation | `registry.emplace<T>(entity, args...)` | `handle.emplace<T>(args...)` |
| Component Removal | `registry.remove<T>(entity)` | `handle.remove<T>()` |
| Validity Check | `registry.valid(entity)` | `handle.valid()` or `bool(handle)` |

Handles maintain a reference to the registry and the entity identifier, eliminating the need to pass both parameters to every operation.

### Handle Type Aliases

The library provides several type aliases for common handle configurations:

- `entt::handle` - Mutable handle for `entt::registry`
- `entt::const_handle` - Immutable handle for `const entt::registry`
- `entt::handle_view<Args...>` - Scoped handle with additional template parameters
- `entt::const_handle_view<Args...>` - Const scoped handle variant

Sources: [src/entt/entity/fwd.hpp:58-59](), [src/entt/entity/fwd.hpp:100-118]()

## Observers

Entity observers provide a mechanism for monitoring component changes across multiple storage types. Observers complement the signal system by offering a higher-level interface for reactive programming patterns.

For detailed information on component lifecycle observation, see Signals and Component Lifecycle, which covers:
- Component construction, update, and destruction signals
- Signal connection patterns with `on_construct()`, `on_update()`, and `on_destroy()`
- Reactive mixins for automated event handling
- Observer patterns for cross-component change detection

The observer system builds upon the signal infrastructure described in Signal and Event System to provide specialized component monitoring capabilities.

Sources: [docs/md/entity.md:340-412](), [src/entt/entity/fwd.hpp:55-56]()

## Signal Helpers

The `sigh_helper` class template provides a fluent interface for connecting component lifecycle signals:

### Signal Helper Architecture

```mermaid
graph TB
    subgraph "sigh_helper System"
        SH["sigh_helper<Registry><br/>Base helper<br/>Registry reference"]
        SHT["sigh_helper<Registry, Type><br/>Type-specific helper<br/>Storage targeting"]
    end
    
    subgraph "Signal Operations"
        CONSTRUCT["on_construct()<br/>Component creation<br/>Signal connection"]
        UPDATE["on_update()<br/>Component modification<br/>Signal connection"]
        DESTROY["on_destroy()<br/>Component removal<br/>Signal connection"]
    end
    
    subgraph "Registry Signals"
        STORAGE_SIG["Storage Signals<br/>Component events<br/>Lifecycle hooks"]
        ID_TYPE["id_type<br/>Storage naming<br/>Optional identifier"]
    end
    
    SH --> SHT
    SHT --> CONSTRUCT
    SHT --> UPDATE
    SHT --> DESTROY
    CONSTRUCT --> STORAGE_SIG
    UPDATE --> STORAGE_SIG
    DESTROY --> STORAGE_SIG
    SHT --> ID_TYPE
    
    style SH fill:#f3e5f5,stroke:#333,stroke-width:2px
```

### Fluent Interface Pattern

The helper provides a chainable interface for signal connection:

```mermaid
sequenceDiagram
    participant Client
    participant Helper as "sigh_helper"
    participant Registry
    participant Storage as "storage<Component>"
    
    Client->>Helper: sigh_helper(registry)
    Client->>Helper: with<Component>()
    Helper->>Helper: create typed helper
    
    Client->>Helper: on_construct<&callback>()
    Helper->>Registry: on_construct<Component>()
    Registry->>Storage: construction_signal()
    Helper->>Storage: connect<&callback>()
    
    Client->>Helper: on_update<&callback>()
    Helper->>Registry: on_update<Component>()
    Registry->>Storage: update_signal()
    Helper->>Storage: connect<&callback>()
```

The helper supports optional storage naming through `id_type` parameters, allowing connection to specific named storage instances.

Sources: [src/entt/entity/helper.hpp:142-254]()

### Usage Patterns

| Pattern | Description | Use Case |
|---------|-------------|----------|
| Default Storage | `helper.with<T>().on_construct<&func>()` | Standard component events |
| Named Storage | `helper.with<T>(name).on_construct<&func>()` | Multiple storage instances |
| Chained Connections | `helper.with<T>().on_construct<&f1>().on_update<&f2>()` | Multiple event types |
| Multiple Components | `helper.with<T1>()...with<T2>()...` | Different component types |

The signal helper automatically forwards connection parameters and maintains proper type safety throughout the fluent interface.

Sources: [test/entt/entity/helper.cpp:124-163]()

---

# Page: Signals and Component Lifecycle

# Signals and Component Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TODO
- docs/md/entity.md
- src/entt/entity/group.hpp
- src/entt/entity/registry.hpp
- src/entt/entity/view.hpp
- src/entt/signal/delegate.hpp
- src/entt/signal/dispatcher.hpp
- src/entt/signal/emitter.hpp
- src/entt/signal/fwd.hpp
- src/entt/signal/sigh.hpp
- test/entt/entity/group.cpp
- test/entt/entity/registry.cpp
- test/entt/entity/view.cpp
- test/entt/signal/delegate.cpp
- test/entt/signal/dispatcher.cpp
- test/entt/signal/emitter.cpp
- test/entt/signal/sigh.cpp

</details>



EnTT's component storage automatically emits signals during component lifecycle operations, enabling reactive programming patterns within the ECS. The registry provides access to these signals through `on_construct()`, `on_update()`, and `on_destroy()` methods that return connection interfaces for attaching listeners.

For core ECS operations, see [Registry](#3.1) and [Storage and Sparse Sets](#3.2). For general event handling outside the ECS, see [Signal and Event System](#5).

## Component Lifecycle Signals

The `basic_registry` provides access to component lifecycle signals through storage pools. Each component type's storage is wrapped with `basic_sigh_mixin`, which automatically publishes signals during component operations.

### Diagram: Component Lifecycle Signal Flow

```mermaid
graph TB
    User["User Code"]
    Registry["basic_registry"]
    Storage["basic_storage<Component>"]
    SighMixin["basic_sigh_mixin<Storage>"]
    
    User -->|"registry.emplace<Type>(entity)"| Registry
    Registry -->|"storage<Type>().emplace(entity)"| SighMixin
    SighMixin -->|"underlying.emplace(entity)"| Storage
    Storage -->|"component created"| SighMixin
    SighMixin -->|"construction.publish(registry, entity)"| ConstructSignal["sigh construction"]
    
    User -->|"registry.patch<Type>(entity, func)"| Registry
    Registry -->|"storage<Type>().patch(entity, func)"| SighMixin
    SighMixin -->|"underlying.patch(entity, func)"| Storage
    Storage -->|"component modified"| SighMixin
    SighMixin -->|"update.publish(registry, entity)"| UpdateSignal["sigh update"]
    
    User -->|"registry.erase<Type>(entity)"| Registry
    Registry -->|"storage<Type>().erase(entity)"| SighMixin
    SighMixin -->|"destruction.publish(registry, entity)"| DestroySignal["sigh destruction"]
    SighMixin -->|"underlying.pop(entity)"| Storage
    
    ConstructSignal -->|"notify"| Listeners["Connected Listeners"]
    UpdateSignal -->|"notify"| Listeners
    DestroySignal -->|"notify"| Listeners
```

Sources: [src/entt/entity/mixin.hpp:56-164](), [src/entt/entity/registry.hpp:1]()

### Accessing Lifecycle Signals

The registry exposes lifecycle signals through `on_construct()`, `on_update()`, and `on_destroy()` methods that return a `sink` interface for connection management.

```mermaid
graph LR
    Registry["registry"]
    
    Registry -->|"on_construct<Type>()"| ConstructSink["sink construction"]
    Registry -->|"on_update<Type>()"| UpdateSink["sink update"]
    Registry -->|"on_destroy<Type>()"| DestroySink["sink destruction"]
    
    ConstructSink -->|"connect<&func>()"| ConnectFree["Free Function"]
    ConstructSink -->|"connect<&Class::method>(instance)"| ConnectMember["Member Function"]
    
    UpdateSink -->|"connect<&func>()"| ConnectFree
    UpdateSink -->|"connect<&Class::method>(instance)"| ConnectMember
    
    DestroySink -->|"connect<&func>()"| ConnectFree
    DestroySink -->|"connect<&Class::method>(instance)"| ConnectMember
```

All listener functions must have the signature `void(entt::registry &, entt::entity)` or be compatible with partial application.

Sources: [docs/md/entity.md:340-380](), [test/entt/entity/registry.cpp:689-712]()

## Lifecycle Event Timing

Each lifecycle signal is emitted at a specific point relative to the component operation, with important timing guarantees for listener behavior.

### Signal Emission Timing

| Signal | Emission Timing | Registry Operations |
|--------|----------------|---------------------|
| `on_construct` | **After** component created | `emplace()`, `insert()`, `emplace_or_replace()` |
| `on_update` | **After** component modified | `patch()`, `replace()`, `emplace_or_replace()` |
| `on_destroy` | **Before** component removed | `erase()`, `remove()`, `destroy()`, `clear()` |

### Diagram: Signal Emission Sequence

```mermaid
sequenceDiagram
    participant User
    participant Registry
    participant SighMixin["sigh_mixin"]
    participant Storage["storage<Type>"]
    participant Signal["sigh"]
    participant Listener
    
    Note over User,Listener: emplace() operation
    User->>Registry: registry.emplace<Type>(entity, args)
    Registry->>SighMixin: storage.emplace(entity, args)
    SighMixin->>Storage: underlying.emplace(entity, args)
    Storage-->>SighMixin: component created
    SighMixin->>Signal: construction.publish(registry, entity)
    Signal->>Listener: listener(registry, entity)
    Note over Listener: Component already exists
    
    Note over User,Listener: patch() operation
    User->>Registry: registry.patch<Type>(entity, func)
    Registry->>SighMixin: storage.patch(entity, func)
    SighMixin->>Storage: underlying.patch(entity, func)
    Storage-->>SighMixin: component modified
    SighMixin->>Signal: update.publish(registry, entity)
    Signal->>Listener: listener(registry, entity)
    Note over Listener: Component modified, still exists
    
    Note over User,Listener: erase() operation
    User->>Registry: registry.erase<Type>(entity)
    Registry->>SighMixin: storage.erase(entity)
    SighMixin->>Signal: destruction.publish(registry, entity)
    Signal->>Listener: listener(registry, entity)
    Note over Listener: Component still exists (cleanup possible)
    SighMixin->>Storage: underlying.pop(entity)
    Storage-->>SighMixin: component removed
```

Sources: [src/entt/entity/mixin.hpp:108-116](), [src/entt/entity/mixin.hpp:352-357](), [src/entt/entity/mixin.hpp:73-84](), [docs/md/entity.md:382-406]()

### Listener Constraints

Listeners have important constraints based on the signal type:

| Constraint | on_construct | on_update | on_destroy |
|------------|--------------|-----------|------------|
| Remove component | ❌ Not allowed | ❌ Not allowed | ⚠️ Avoid (undefined behavior) |
| Add other components | ✅ Allowed | ✅ Allowed | ⚠️ Avoid (undefined behavior) |
| Access component | ✅ Safe | ✅ Safe | ✅ Safe (still exists) |
| Modify component | ✅ Safe | ✅ Safe | ✅ Safe (before removal) |
| Connect/disconnect | ⚠️ Avoid (undefined behavior) | ⚠️ Avoid (undefined behavior) | ⚠️ Avoid (undefined behavior) |

Sources: [docs/md/entity.md:393-406]()

## Auto-Binding Listeners

Component types can define static lifecycle methods that are automatically connected when the storage is created. The `basic_sigh_mixin` detects these methods at compile time using SFINAE traits.

### Diagram: Auto-Binding Detection

```mermaid
graph TB
    StorageCreation["Storage Creation"]
    
    StorageCreation --> CheckConstruct{"has_on_construct<Type, Registry>"}
    StorageCreation --> CheckUpdate{"has_on_update<Type, Registry>"}
    StorageCreation --> CheckDestroy{"has_on_destroy<Type, Registry>"}
    
    CheckConstruct -->|"true"| ConnectConstruct["construction.connect<&Type::on_construct>()"]
    CheckConstruct -->|"false"| SkipConstruct["Skip"]
    
    CheckUpdate -->|"true"| ConnectUpdate["update.connect<&Type::on_update>()"]
    CheckUpdate -->|"false"| SkipUpdate["Skip"]
    
    CheckDestroy -->|"true"| ConnectDestroy["destruction.connect<&Type::on_destroy>()"]
    CheckDestroy -->|"false"| SkipDestroy["Skip"]
    
    ConnectConstruct --> StorageReady["Storage Ready"]
    ConnectUpdate --> StorageReady
    ConnectDestroy --> StorageReady
    SkipConstruct --> StorageReady
    SkipUpdate --> StorageReady
    SkipDestroy --> StorageReady
```

Sources: [src/entt/entity/mixin.hpp:18-39](), [src/entt/entity/mixin.hpp:152-162]()

### Component Auto-Binding Methods

Components implementing auto-binding must define static methods with exact signatures:

```cpp
struct my_component {
    // Called after component is added to entity
    static void on_construct(entt::registry &registry, entt::entity entity);
    
    // Called after component is modified via patch/replace
    static void on_update(entt::registry &registry, entt::entity entity);
    
    // Called before component is removed from entity
    static void on_destroy(entt::registry &registry, entt::entity entity);
    
    // Component data
    int value;
};
```

The trait system checks for these exact signatures during storage initialization and automatically connects any present methods.

Sources: [docs/md/entity.md:413-432](), [src/entt/entity/mixin.hpp:152-162]()

## Entity Lifecycle Signals

The registry also provides lifecycle signals for entity creation and destruction, accessible through `registry.on_construct<entt::entity>()` and similar methods.

### Entity Signal Operations

| Signal | Emission Timing | Registry Operations |
|--------|----------------|---------------------|
| `on_construct<entt::entity>` | After entity created | `create()` |
| `on_update<entt::entity>` | Manual trigger only | `patch<entt::entity>(entity)` |
| `on_destroy<entt::entity>` | **After** all components removed | `destroy()`, `clear()` |

Unlike component signals, entity destruction signals are emitted **after** all components have been removed, not before.

Sources: [docs/md/entity.md:434-462]()

## sigh_helper Utility

The `sigh_helper` class template provides a fluent interface for connecting component lifecycle listeners directly from the registry without manually accessing storage pools.

### Diagram: sigh_helper Connection Pattern

```mermaid
graph LR
    Registry["registry"]
    Helper["sigh_helper<Registry>"]
    Storage["storage<Component>"]
    Signal["sigh"]
    
    Registry -->|"constructed using"| Helper
    Helper -->|"with<Component>()"| HelperChain["sigh_helper chain"]
    HelperChain -->|"connect<&listener>(args...)"| Storage
    Storage -->|"on_construct().connect()"| Signal
    
    Helper -->|"where() returns"| Registry
```

The helper allows method chaining for compact listener registration and automatically manages the type resolution to the correct storage.

Sources: [src/entt/entity/helper.hpp:1]()

## Reactive Mixin System

The `basic_reactive_mixin` extends storage to automatically respond to lifecycle events from other component types, enabling automatic entity management based on cross-component dependencies.

### Diagram: Reactive Storage Architecture

```mermaid
graph TB
    ComponentA["Component A Storage"]
    ComponentB["Component B Storage"]
    ReactiveStorage["basic_reactive_mixin<Storage>"]
    
    ComponentA -->|"on_construct signal"| ReactiveStorage
    ComponentB -->|"on_update signal"| ReactiveStorage
    ComponentA -->|"on_destroy signal"| ReactiveStorage
    
    ReactiveStorage -->|"emplace_element(registry, entity)"| ReactivePool["Reactive Tag Component"]
    ReactiveStorage -->|"managed via"| Connections["connection vector"]
    
    Connections -->|"stores"| Conn1["scoped_connection"]
    Connections -->|"stores"| Conn2["scoped_connection"]
    Connections -->|"stores"| Conn3["scoped_connection"]
    
    Conn1 -->|"RAII cleanup"| AutoDisconnect["Automatic disconnection"]
    Conn2 -->|"RAII cleanup"| AutoDisconnect
    Conn3 -->|"RAII cleanup"| AutoDisconnect
```

Sources: [src/entt/entity/mixin.hpp:393-448]()

### Reactive Connection Methods

The reactive mixin provides methods to establish automatic reactions to other components' lifecycle events.

| Method | Default Behavior | Custom Handler Parameter |
|--------|------------------|--------------------------|
| `on_construct<Type>(id)` | Emplaces entity into reactive storage | `Candidate` template parameter |
| `on_update<Type>(id)` | Emplaces entity into reactive storage | `Candidate` template parameter |
| `on_destroy<Type>(id)` | Emplaces entity into reactive storage | `Candidate` template parameter |

### Diagram: Reactive Connection Flow

```mermaid
sequenceDiagram
    participant User
    participant ReactiveStorage["reactive_storage<Tag>"]
    participant TargetStorage["storage<Component>"]
    participant Signal["sigh"]
    
    User->>ReactiveStorage: on_construct<Component>()
    ReactiveStorage->>TargetStorage: registry.storage<Component>()
    ReactiveStorage->>Signal: storage.on_construct()
    ReactiveStorage->>Signal: sink.connect<&emplace_element>()
    Signal-->>ReactiveStorage: scoped_connection
    ReactiveStorage->>ReactiveStorage: connections.push_back(connection)
    
    Note over TargetStorage,Signal: Later when Component is added
    TargetStorage->>Signal: construction.publish(registry, entity)
    Signal->>ReactiveStorage: emplace_element(registry, entity)
    ReactiveStorage->>ReactiveStorage: emplace(entity)
    Note over ReactiveStorage: Tag component now exists on entity
```

The default `emplace_element` handler only adds the entity if it's not already present in the reactive storage, preventing duplicate insertions.

Sources: [src/entt/entity/mixin.hpp:504-537](), [src/entt/entity/mixin.hpp:409-413]()

### Connection Lifetime Management

Reactive mixins store all signal connections in a `std::vector<scoped_connection>`, providing automatic RAII-based cleanup.

### Diagram: Reactive Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "reactive_mixin constructed"
    Created --> Bound: "bind(registry) called"
    Bound --> Connected: "on_construct/update/destroy() adds connections"
    Connected --> Connected: "Additional connections added"
    Connected --> Reset: "reset() called"
    Reset --> Bound: "Connections cleared"
    Connected --> [*]: "Destructor called (automatic cleanup)"
    Reset --> [*]: "Destructor called"
```

The `reset()` method manually clears all connections:
```cpp
void reset() {
    connections.clear();  // Destroys all scoped_connection objects
}
```

Each `scoped_connection` automatically disconnects its signal listener when destroyed, ensuring no dangling references.

Sources: [src/entt/entity/mixin.hpp:584-590](), [src/entt/entity/mixin.hpp:593-594](), [src/entt/signal/sigh.hpp:271-295]()

## Registry Integration

Both mixin types integrate seamlessly with the registry system through type specialization and automatic registration. The registry uses these mixins as the default storage implementation for component types, enabling lifecycle events throughout the ECS.

```mermaid
graph TB
    subgraph "Registry Storage Integration"
        Registry["basic_registry&lt;Entity, Allocator&gt;"]
        
        Registry --> StorageFor["storage&lt;ComponentType&gt;()"]
        StorageFor --> TypeCheck{"Component has signals?"}
        
        TypeCheck -->|"Default"| SighMixin["sigh_mixin&lt;storage&lt;T&gt;&gt;"]
        TypeCheck -->|"Reactive tag"| ReactiveMixin["reactive_mixin&lt;storage&lt;T&gt;&gt;"]
        
        SighMixin --> AutoSignals["Automatic lifecycle events"]
        ReactiveMixin --> AutoReactions["Automatic entity management"]
        
        Registry --> BindOperation["bind(storage) during creation"]
        BindOperation --> OwnerPointer["Mixin stores registry pointer"]
    end
```

The registry automatically binds mixin instances during storage creation, establishing the bidirectional relationship needed for event publishing and reaction management.

Sources: [src/entt/entity/mixin.hpp:118-128](), [src/entt/entity/mixin.hpp:416-426]()

---

# Page: Snapshot and Serialization

# Snapshot and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/entity/handle.hpp
- src/entt/entity/snapshot.hpp
- test/entt/entity/handle.cpp
- test/entt/entity/snapshot.cpp
- test/snapshot/snapshot.cpp

</details>



This document covers EnTT's snapshot and serialization system for persisting and restoring ECS registry state. The system enables save/restore functionality, state synchronization between registries, and incremental updates for scenarios like client-server communication.

For information about component lifecycle events and reactive programming, see [Signals and Reactive Extensions](#3.5).

## Purpose and Architecture

The snapshot system provides three complementary classes for serializing registry state to archives and restoring it later. The system supports both complete registry serialization and selective component serialization with flexible entity ID management strategies.

### Core Classes Architecture

```mermaid
graph TB
    subgraph "Snapshot Creation"
        SNAPSHOT["basic_snapshot&lt;Registry&gt;"]
        ARCHIVE_OUT["Output Archive<br/>(e.g., cereal)"]
    end
    
    subgraph "Loading Strategies"
        SNAPSHOT_LOADER["basic_snapshot_loader&lt;Registry&gt;"]
        CONTINUOUS_LOADER["basic_continuous_loader&lt;Registry&gt;"]
        ARCHIVE_IN["Input Archive<br/>(e.g., cereal)"]
    end
    
    subgraph "Registry States"
        SOURCE_REG["Source Registry<br/>(read-only)"]
        DEST_REG["Destination Registry<br/>(clean or existing)"]
        MAPPED_ENTITIES["Entity ID Mapping<br/>(remote → local)"]
    end
    
    SOURCE_REG --> SNAPSHOT
    SNAPSHOT --> ARCHIVE_OUT
    
    ARCHIVE_IN --> SNAPSHOT_LOADER
    ARCHIVE_IN --> CONTINUOUS_LOADER
    
    SNAPSHOT_LOADER --> DEST_REG
    CONTINUOUS_LOADER --> DEST_REG
    CONTINUOUS_LOADER --> MAPPED_ENTITIES
    
    DEST_REG -.->|"requires empty"| SNAPSHOT_LOADER
    DEST_REG -.->|"can be populated"| CONTINUOUS_LOADER
```

Sources: [src/entt/entity/snapshot.hpp:46-163](), [src/entt/entity/snapshot.hpp:175-287](), [src/entt/entity/snapshot.hpp:305-508]()

## Snapshot Creation

The `basic_snapshot` class creates serialized representations of registry state. It operates on a source registry and writes data to any compatible archive through a generic interface.

### Basic Snapshot Class

```mermaid
graph LR
    subgraph "basic_snapshot Interface"
        CONSTRUCTOR["basic_snapshot(const registry_type&)"]
        GET_ALL["get&lt;Type&gt;(Archive&)"]
        GET_RANGE["get&lt;Type&gt;(Archive&, Iterator, Iterator)"]
    end
    
    subgraph "Serialization Data"
        SIZE["Entity Count"]
        ENTITIES["Entity List"]
        COMPONENTS["Component Data"]
        FREE_LIST["Free List Info"]
    end
    
    subgraph "Storage Types"
        IN_PLACE["In-Place Storage<br/>(with tombstones)"]
        PACKED["Packed Storage<br/>(dense data)"]
        ENTITY_STORAGE["Entity Storage<br/>(with free list)"]
    end
    
    GET_ALL --> SIZE
    GET_ALL --> ENTITIES  
    GET_ALL --> COMPONENTS
    GET_ALL --> FREE_LIST
    
    COMPONENTS --> IN_PLACE
    COMPONENTS --> PACKED
    ENTITIES --> ENTITY_STORAGE
```

The `get` method serializes all elements of a specified type. For entity types, it includes free list information for proper restoration. Component serialization handles both in-place deletion policy (with tombstone markers) and packed storage formats.

Sources: [src/entt/entity/snapshot.hpp:86-125](), [src/entt/entity/snapshot.hpp:139-159]()

### Archive-Agnostic Design

```mermaid
graph TB
    subgraph "Archive Requirements"
        ARCHIVE_INTERFACE["Archive Interface<br/>operator()(T&&)"]
        SERIALIZATION["Component Serialization<br/>archive(args...)"]
    end
    
    subgraph "Supported Archives"
        CEREAL["Cereal Archives<br/>(JSON, Binary, XML)"]
        CUSTOM["Custom Archives<br/>(User-defined)"]
        STREAM["Stream Archives<br/>(std::ostream)"]
    end
    
    subgraph "Component Handling"
        TUPLE_EXPANSION["get_as_tuple() → std::apply()"]
        EMPTY_COMPONENTS["Empty Components<br/>(tag types)"]
        VALUE_COMPONENTS["Value Components<br/>(data types)"]
    end
    
    ARCHIVE_INTERFACE --> CEREAL
    ARCHIVE_INTERFACE --> CUSTOM
    ARCHIVE_INTERFACE --> STREAM
    
    SERIALIZATION --> TUPLE_EXPANSION
    TUPLE_EXPANSION --> EMPTY_COMPONENTS
    TUPLE_EXPANSION --> VALUE_COMPONENTS
```

Sources: [src/entt/entity/snapshot.hpp:93-124](), [test/snapshot/snapshot.cpp:25-38]()

## Loading Strategies

EnTT provides two distinct loading strategies optimized for different use cases: complete registry restoration and continuous incremental updates.

### Snapshot Loader - Complete Restoration

The `basic_snapshot_loader` performs complete registry restoration, requiring an empty destination registry and preserving original entity identifiers.

```mermaid
graph TB
    subgraph "basic_snapshot_loader Process"
        EMPTY_CHECK["Verify Empty Registry<br/>ENTT_ASSERT(free_list == 0)"]
        ENTITY_RESTORE["Restore Entity Storage<br/>preserve original IDs"]
        COMPONENT_RESTORE["Restore Components<br/>direct assignment"]
        ORPHAN_CLEANUP["orphans()<br/>remove entities without components"]
    end
    
    subgraph "Entity ID Preservation"
        ORIGINAL_IDS["Original Entity IDs"]
        GENERATE_ENTITY["storage.generate(entity)"]
        START_FROM["storage.start_from(next_id)"]
        FREE_LIST_RESTORE["storage.free_list(count)"]
    end
    
    subgraph "Component Restoration"
        CHECK_ENTITY["other.contains(entt)"]
        EMPLACE_COMPONENT["storage.emplace(entity, elem)"]
        EMPTY_EMPLACE["storage.emplace(entity)"]
    end
    
    EMPTY_CHECK --> ENTITY_RESTORE
    ENTITY_RESTORE --> COMPONENT_RESTORE
    COMPONENT_RESTORE --> ORPHAN_CLEANUP
    
    ENTITY_RESTORE --> ORIGINAL_IDS
    ORIGINAL_IDS --> GENERATE_ENTITY
    GENERATE_ENTITY --> START_FROM
    START_FROM --> FREE_LIST_RESTORE
    
    COMPONENT_RESTORE --> CHECK_ENTITY
    CHECK_ENTITY --> EMPLACE_COMPONENT
    CHECK_ENTITY --> EMPTY_EMPLACE
```

Sources: [src/entt/entity/snapshot.hpp:225-267](), [src/entt/entity/snapshot.hpp:280-283]()

### Continuous Loader - Incremental Updates

The `basic_continuous_loader` supports loading into populated registries with entity ID mapping from remote to local identifiers.

```mermaid
graph TB
    subgraph "basic_continuous_loader Features"
        ID_MAPPING["Entity ID Mapping<br/>dense_map&lt;entity, pair&lt;remote,local&gt;&gt;"]
        INCREMENTAL["Incremental Loading<br/>append to existing registry"]
        MEMBER_UPDATE["Member Update<br/>entity references in components"]
    end
    
    subgraph "Entity Mapping Process"
        RESTORE["restore(remote_entity)"]
        MAP_CHECK["remloc.contains(entity)"]
        CREATE_LOCAL["reg->create()"]
        UPDATE_MAPPING["remloc[entity] = {remote, local}"]
    end
    
    subgraph "Component Member Updates"
        DETECT_ENTITY["std::is_same_v&lt;Member, entity_type&gt;"]
        DETECT_CONTAINER["Container::value_type == entity_type"]
        MAP_MEMBER["instance.*member = map(instance.*member)"]
        UPDATE_CONTAINER["update(0, container)"]
    end
    
    ID_MAPPING --> RESTORE
    RESTORE --> MAP_CHECK
    MAP_CHECK --> CREATE_LOCAL
    CREATE_LOCAL --> UPDATE_MAPPING
    
    MEMBER_UPDATE --> DETECT_ENTITY
    MEMBER_UPDATE --> DETECT_CONTAINER
    DETECT_ENTITY --> MAP_MEMBER
    DETECT_CONTAINER --> UPDATE_CONTAINER
```

The continuous loader automatically detects entity references within components and updates them to use local entity IDs through the `update` method overloads.

Sources: [src/entt/entity/snapshot.hpp:310-363](), [src/entt/entity/snapshot.hpp:414-465]()

## Entity ID Management

Different loading strategies handle entity identifiers in distinct ways to serve their intended use cases.

| Aspect | Snapshot Loader | Continuous Loader |
|--------|----------------|------------------|
| Registry State | Must be empty | Can be populated |
| Entity IDs | Preserved from source | Mapped to new local IDs |
| Use Case | Save/restore, backup | Client-server sync, merging |
| ID Conflicts | Not applicable | Resolved through mapping |
| Component References | Direct restoration | Automatically remapped |

### Entity Mapping Implementation

```mermaid
graph LR
    subgraph "Mapping Data Structure"
        REMLOC["dense_map&lt;entity_type, pair&lt;entity_type, entity_type&gt;&gt;<br/>remloc"]
        KEY["Key: to_entity(remote)"]
        VALUE["Value: {remote_full, local_full}"]
    end
    
    subgraph "Mapping Operations"
        CONTAINS["contains(remote) → bool"]
        MAP["map(remote) → local"]
        RESTORE_FUNC["restore(remote) → void"]
    end
    
    subgraph "Version Handling"
        TO_ENTITY["to_entity() extracts ID"]
        FULL_ENTITY["Full entity with version"]
        COMPARISON["pair.first == remote_full"]
    end
    
    REMLOC --> KEY
    REMLOC --> VALUE
    
    CONTAINS --> TO_ENTITY
    MAP --> COMPARISON
    RESTORE_FUNC --> FULL_ENTITY
```

Sources: [src/entt/entity/snapshot.hpp:487-503](), [src/entt/entity/snapshot.hpp:506]()

## Usage Patterns

### Complete Registry Serialization

```mermaid
graph TB
    subgraph "Save Process"
        SOURCE["Source Registry"]
        CREATE_SNAPSHOT["basic_snapshot snapshot{source}"]
        SERIALIZE_ENTITIES["snapshot.get&lt;entity_type&gt;(archive)"]
        SERIALIZE_COMPONENTS["snapshot.get&lt;ComponentType&gt;(archive)"]
        ARCHIVE_OUTPUT["Archive Output"]
    end
    
    subgraph "Restore Process"
        ARCHIVE_INPUT["Archive Input"]
        CLEAN_REGISTRY["Empty Destination Registry"]
        CREATE_LOADER["basic_snapshot_loader loader{dest}"]
        RESTORE_ENTITIES["loader.get&lt;entity_type&gt;(archive)"]
        RESTORE_COMPONENTS["loader.get&lt;ComponentType&gt;(archive)"]
        FINAL_REGISTRY["Restored Registry"]
    end
    
    SOURCE --> CREATE_SNAPSHOT
    CREATE_SNAPSHOT --> SERIALIZE_ENTITIES
    SERIALIZE_ENTITIES --> SERIALIZE_COMPONENTS
    SERIALIZE_COMPONENTS --> ARCHIVE_OUTPUT
    
    ARCHIVE_INPUT --> CREATE_LOADER
    CLEAN_REGISTRY --> CREATE_LOADER
    CREATE_LOADER --> RESTORE_ENTITIES
    RESTORE_ENTITIES --> RESTORE_COMPONENTS
    RESTORE_COMPONENTS --> FINAL_REGISTRY
```

Sources: [test/snapshot/snapshot.cpp:70-86](), [test/entt/entity/snapshot.cpp:300-349]()

### Incremental Synchronization

For scenarios requiring entity reference updates (like parent-child relationships), the continuous loader provides automatic remapping:

```mermaid
graph TB
    subgraph "Component with Entity References"
        RELATIONSHIP["struct relationship { entity parent; }"]
        SERIALIZE_REF["archive(relationship.parent)"]
    end
    
    subgraph "Continuous Loading with Mapping"
        CUSTOM_ARCHIVE["Custom Archive Function"]
        MAP_ENTITIES["loader.map(value.parent)"]
        UPDATED_COMPONENT["Component with Local IDs"]
    end
    
    subgraph "Automatic Member Detection"
        MEMBER_TYPE_CHECK["std::is_same_v&lt;Member, entity_type&gt;"]
        CONTAINER_CHECK["Container::value_type == entity_type"]
        UPDATE_CALL["update(instance.*member)"]
    end
    
    RELATIONSHIP --> CUSTOM_ARCHIVE
    SERIALIZE_REF --> CUSTOM_ARCHIVE
    CUSTOM_ARCHIVE --> MAP_ENTITIES
    MAP_ENTITIES --> UPDATED_COMPONENT
    
    UPDATED_COMPONENT --> MEMBER_TYPE_CHECK
    MEMBER_TYPE_CHECK --> CONTAINER_CHECK
    CONTAINER_CHECK --> UPDATE_CALL
```

Sources: [test/snapshot/snapshot.cpp:158-171](), [src/entt/entity/snapshot.hpp:353-363]()

### Orphan Entity Management

Both loaders provide `orphans()` functionality to clean up entities that exist but have no components after partial restoration:

```mermaid
graph LR
    subgraph "Orphan Detection"
        CHECK_ORPHAN["registry.orphan(entity)"]
        STORAGE_ERASE["storage.erase(entity)"]
    end
    
    subgraph "Use Cases"
        PARTIAL_LOAD["Partial Component Loading"]
        CLEANUP["Entity Cleanup"]
        MEMORY_OPT["Memory Optimization"]
    end
    
    CHECK_ORPHAN --> STORAGE_ERASE
    
    PARTIAL_LOAD --> CHECK_ORPHAN
    CLEANUP --> CHECK_ORPHAN  
    MEMORY_OPT --> CHECK_ORPHAN
```

Sources: [src/entt/entity/snapshot.hpp:22-31](), [src/entt/entity/snapshot.hpp:280-283](), [src/entt/entity/snapshot.hpp:477-480]()

---

# Page: Meta Reflection System

# Meta Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/meta.md
- src/entt/meta/factory.hpp
- src/entt/meta/meta.hpp
- src/entt/meta/node.hpp
- src/entt/meta/policy.hpp
- src/entt/meta/utility.hpp
- test/entt/meta/meta_any.cpp
- test/entt/meta/meta_data.cpp
- test/entt/meta/meta_func.cpp
- test/entt/meta/meta_handle.cpp
- test/entt/meta/meta_type.cpp
- test/entt/meta/meta_utility.cpp

</details>



## Purpose and Scope

The Meta Reflection System provides runtime type introspection and manipulation capabilities for C++ types in EnTT. This system is non-intrusive (no modification of reflected types required), macro-free, and supports reflecting data members, functions, constructors, base classes, and conversion functions. Users can query type information, invoke functions, and manipulate data at runtime through a unified interface.

This page provides an architectural overview of the reflection system. For detailed information on specific aspects:
- Type registration and runtime resolution: see [Type Registration and Resolution](#4.1)
- Working with type-erased values: see [Meta Any and Type Operations](#4.2)
- Container and pointer support: see [Container and Pointer Traits](#4.3)
- Return policies and context management: see [Policies and Context Management](#4.4)

## System Architecture

The reflection system operates in two distinct phases: a **registration phase** (typically at startup) where type metadata is collected, and a **runtime phase** where this metadata is queried and used.

### Component Overview

```mermaid
graph TB
    subgraph "Registration Phase"
        UserCode["User Registration Code"]
        Factory["meta_factory&lt;Type&gt;"]
    end
    
    subgraph "Metadata Storage"
        Context["meta_context<br/>Global Type Database"]
        TypeNode["meta_type_node<br/>Type Metadata"]
        Descriptor["meta_type_descriptor<br/>Members & Functions"]
    end
    
    subgraph "Runtime Query Phase"
        Resolve["resolve&lt;T&gt;()<br/>resolve(id)"]
        MetaType["meta_type<br/>Type Interface"]
        MetaData["meta_data<br/>Data Member"]
        MetaFunc["meta_func<br/>Function"]
    end
    
    subgraph "Runtime Values"
        MetaAny["meta_any<br/>Type-Erased Value"]
        MetaHandle["meta_handle<br/>Instance Wrapper"]
    end
    
    UserCode -->|"creates"| Factory
    Factory -->|"populates"| Context
    Context -->|"stores"| TypeNode
    TypeNode -->|"contains"| Descriptor
    
    Resolve -->|"queries"| Context
    Resolve -->|"returns"| MetaType
    MetaType -->|"provides access to"| MetaData
    MetaType -->|"provides access to"| MetaFunc
    
    MetaData -->|"returns"| MetaAny
    MetaFunc -->|"returns"| MetaAny
    MetaFunc -->|"accepts"| MetaHandle
```

**Sources:** [src/entt/meta/meta.hpp:1-1600](), [src/entt/meta/factory.hpp:1-600](), [src/entt/meta/node.hpp:1-300]()

### Registration Phase Architecture

During registration, the `meta_factory<Type>` class template is used to build metadata for types. This metadata is stored in a global `meta_context` database, indexed by type identifiers.

```mermaid
graph LR
    subgraph "Factory API"
        Type["meta_factory&lt;MyType&gt;"]
        TypeReg[".type(id, name)"]
        DataReg[".data&lt;member&gt;(id)"]
        FuncReg[".func&lt;function&gt;(id)"]
        CtorReg[".ctor&lt;Args...&gt;()"]
        BaseReg[".base&lt;Base&gt;()"]
        ConvReg[".conv&lt;To&gt;()"]
    end
    
    subgraph "Internal Storage Nodes"
        DataNode["meta_data_node"]
        FuncNode["meta_func_node"]
        CtorNode["meta_ctor_node"]
        BaseNode["meta_base_node"]
        ConvNode["meta_conv_node"]
    end
    
    Type --> TypeReg
    Type --> DataReg
    Type --> FuncReg
    Type --> CtorReg
    Type --> BaseReg
    Type --> ConvReg
    
    DataReg -.creates.-> DataNode
    FuncReg -.creates.-> FuncNode
    CtorReg -.creates.-> CtorNode
    BaseReg -.creates.-> BaseNode
    ConvReg -.creates.-> ConvNode
```

**Sources:** [src/entt/meta/factory.hpp:153-503](), [src/entt/meta/node.hpp:64-149]()

## Core Components

### meta_factory

The `meta_factory<Type>` class template is the primary interface for registering type metadata. It provides a fluent API that returns itself from all member functions, enabling method chaining.

| Method | Purpose | Example |
|--------|---------|---------|
| `type(id, name)` | Assigns identifier and optional name | `.type("MyClass"_hs, "MyClass")` |
| `data<Member>(id)` | Registers data member or property | `.data<&MyType::value>("value"_hs)` |
| `func<Function>(id)` | Registers member or free function | `.func<&MyType::compute>("compute"_hs)` |
| `ctor<Args...>()` | Registers constructor | `.ctor<int, double>()` |
| `base<Base>()` | Registers base class relationship | `.base<BaseClass>()` |
| `conv<To>()` | Registers conversion function | `.conv<int>()` |
| `traits(value)` | Sets user-defined trait flags | `.traits(my_traits::serializable)` |
| `custom<T>(args)` | Attaches custom user data | `.custom<char>('x')` |

**Sources:** [src/entt/meta/factory.hpp:158-503]()

### meta_type

The `meta_type` class represents a reflected type at runtime. It provides methods to query type properties and access registered metadata.

```mermaid
graph TB
    MetaType["meta_type"]
    
    Properties["Type Properties<br/>• id()<br/>• name()<br/>• size_of()<br/>• is_arithmetic()<br/>• is_class()<br/>• is_pointer()"]
    
    Access["Metadata Access<br/>• data(id)<br/>• func(id)<br/>• base()<br/>• construct(args)"]
    
    TypeOps["Type Operations<br/>• can_cast(other)<br/>• can_convert(other)<br/>• from_void(ptr)"]
    
    MetaType --> Properties
    MetaType --> Access
    MetaType --> TypeOps
```

**Sources:** [src/entt/meta/meta.hpp:1141-1500]()

### meta_any

The `meta_any` class is a type-erased container that wraps values of any type while maintaining their meta type information. It extends `entt::any` with reflection-aware operations.

Key capabilities:
- **Type conversion**: `allow_cast<T>()` attempts conversion through registered conversion functions or base class casts
- **Member access**: `get(id)` and `set(id, value)` for data members
- **Function invocation**: `invoke(id, args...)` for member functions
- **Container proxies**: `as_sequence_container()` and `as_associative_container()` for reflected containers
- **Dereferencing**: `operator*()` for pointer-like types

**Sources:** [src/entt/meta/meta.hpp:158-637]()

### meta_data and meta_func

These classes represent reflected data members and functions respectively.

```mermaid
graph LR
    subgraph "meta_data Operations"
        DataType["type()"]
        DataGet["get(instance)"]
        DataSet["set(instance, value)"]
        DataTraits["is_const()<br/>is_static()"]
    end
    
    subgraph "meta_func Operations"
        FuncRet["ret()"]
        FuncArg["arg(index)"]
        FuncInvoke["invoke(instance, args)"]
        FuncTraits["is_const()<br/>is_static()<br/>arity()"]
    end
```

**Sources:** [src/entt/meta/meta.hpp:784-1140]()

## Type Metadata Storage

Internally, the reflection system stores metadata in a hierarchical node structure managed by `meta_context`.

### Storage Architecture

```mermaid
graph TB
    Context["meta_context<br/>std::map&lt;id_type, unique_ptr&lt;meta_type_node&gt;&gt;"]
    
    TypeNode["meta_type_node<br/>• type_info* info<br/>• id_type id<br/>• const char* name<br/>• meta_traits traits<br/>• size_of<br/>• default_constructor<br/>• conversion_helper<br/>• from_void"]
    
    Descriptor["meta_type_descriptor<br/>• vector&lt;meta_ctor_node&gt; ctor<br/>• vector&lt;meta_base_node&gt; base<br/>• vector&lt;meta_conv_node&gt; conv<br/>• vector&lt;meta_data_node&gt; data<br/>• vector&lt;meta_func_node&gt; func"]
    
    DataNode["meta_data_node<br/>• id, name<br/>• traits<br/>• set, get function pointers<br/>• custom data"]
    
    FuncNode["meta_func_node<br/>• id, name<br/>• traits<br/>• invoke function pointer<br/>• next (overload chain)<br/>• custom data"]
    
    Context -->|"contains"| TypeNode
    TypeNode -->|"owns unique_ptr to"| Descriptor
    Descriptor -->|"contains vector of"| DataNode
    Descriptor -->|"contains vector of"| FuncNode
```

**Sources:** [src/entt/meta/node.hpp:126-149](), [src/entt/meta/context.hpp:1-100]()

### Type Traits System

The `meta_traits` enum defines both built-in and user-defined type characteristics:

| Trait Category | Flags | Usage |
|----------------|-------|-------|
| **Type Classification** | `is_arithmetic`, `is_integral`, `is_signed`, `is_array`, `is_enum`, `is_class`, `is_pointer` | Automatically set based on C++ type traits |
| **Member Classification** | `is_const`, `is_static` | Set for data members and functions |
| **Special Properties** | `is_pointer_like`, `is_sequence_container`, `is_associative_container` | Set based on trait specializations |
| **User-Defined** | Upper 16 bits available | Custom application-specific traits |

**Sources:** [src/entt/meta/node.hpp:29-61]()

## Registration and Resolution Flow

### Complete Registration Example

```mermaid
sequenceDiagram
    participant User as User Code
    participant Factory as meta_factory<MyClass>
    participant Context as meta_context
    participant Storage as meta_type_node
    
    User->>Factory: meta_factory<MyClass>{}
    Factory->>Storage: setup_node_for<MyClass>()
    Factory->>Context: emplace(type_hash, node)
    
    User->>Factory: .type("MyClass"_hs)
    Factory->>Storage: node.id = hash
    
    User->>Factory: .data<&MyClass::value>("value"_hs)
    Factory->>Storage: descriptor->data.push_back(data_node)
    
    User->>Factory: .func<&MyClass::compute>("compute"_hs)
    Factory->>Storage: descriptor->func.push_back(func_node)
    
    User->>Factory: .ctor<int>()
    Factory->>Storage: descriptor->ctor.push_back(ctor_node)
```

**Sources:** [src/entt/meta/factory.hpp:134-503](), [src/entt/meta/node.hpp:214-271]()

### Runtime Resolution Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant Resolve as resolve<T>()
    participant Context as meta_context
    participant Type as meta_type
    participant Data as meta_data
    
    User->>Resolve: resolve<MyClass>()
    Resolve->>Context: find(type_hash<MyClass>)
    Context-->>Resolve: meta_type_node*
    Resolve-->>User: meta_type
    
    User->>Type: .data("value"_hs)
    Type->>Context: look_for<data>(node, id)
    Context-->>Type: meta_data_node*
    Type-->>User: meta_data
    
    User->>Data: .get(instance)
    Data->>Data: invoke getter function
    Data-->>User: meta_any
```

**Sources:** [src/entt/meta/resolve.hpp:1-100](), [src/entt/meta/node.hpp:167-186]()

## Helper Utilities

The reflection system provides helper functions for common operations:

| Utility | Purpose | File |
|---------|---------|------|
| `meta_dispatch<Policy>(value)` | Wraps a value as `meta_any` with specified policy | [src/entt/meta/utility.hpp:167-191]() |
| `meta_arg<TypeList>(index)` | Gets the meta type of the i-th type in a type list | [src/entt/meta/utility.hpp:250-265]() |
| `meta_setter<Type, Member>` | Internal function to set data member values | [src/entt/meta/utility.hpp:275-306]() |
| `meta_getter<Type, Member>` | Internal function to get data member values | [src/entt/meta/utility.hpp:308-360]() |
| `meta_invoke<Type, Func>` | Internal function to invoke member/free functions | [src/entt/meta/utility.hpp:206-227]() |
| `meta_construct<Type, Args...>` | Internal function to construct instances | [src/entt/meta/utility.hpp:229-238]() |
| `forward_as_meta(value)` | Creates non-owning `meta_any` reference | [src/entt/meta/meta.hpp:646-660]() |

**Sources:** [src/entt/meta/utility.hpp:1-400]()

## Policy System

Return value policies control how values are wrapped when returned from functions or data member access:

```mermaid
graph LR
    subgraph "Policy Types"
        AsValue["as_value_t<br/>Returns by value (copy/move)"]
        AsVoid["as_void_t<br/>Discards return value"]
        AsRef["as_ref_t<br/>Returns non-const reference"]
        AsCRef["as_cref_t<br/>Returns const reference"]
        AsIs["as_is_t<br/>Preserves value category"]
    end
    
    subgraph "Default Behaviors"
        DataDefault["data() uses as_value_t"]
        FuncDefault["func() uses as_value_t"]
    end
    
    AsValue -.used by.-> DataDefault
    AsValue -.used by.-> FuncDefault
```

Policies are specified as template parameters when registering members:
- `factory.data<&Type::member, as_ref_t>("member")` returns references
- `factory.func<&Type::method, as_void_t>("method")` discards return value

**Sources:** [src/entt/meta/policy.hpp:1-75](), [src/entt/meta/utility.hpp:167-191]()

## Meta Context

The `meta_context` class provides the storage backend for all type metadata. By default, a global context is used via `locator<meta_ctx>`, but users can create and manage separate contexts for isolation.

```mermaid
graph TB
    Locator["locator&lt;meta_ctx&gt;<br/>Global context accessor"]
    
    Context1["meta_context #1<br/>(default global)"]
    Context2["meta_context #2<br/>(user-managed)"]
    
    Types1["Type metadata set A"]
    Types2["Type metadata set B"]
    
    Locator -->|"provides access to"| Context1
    Context1 --> Types1
    Context2 --> Types2
```

**Sources:** [src/entt/meta/context.hpp:1-100](), [src/entt/locator/locator.hpp:1-200]()

## Summary

The Meta Reflection System in EnTT provides:

1. **Two-phase operation**: Compile-time registration via `meta_factory`, runtime querying via `resolve()`
2. **Type-erased storage**: `meta_any` wraps values while preserving type information
3. **Complete type metadata**: Data members, functions, constructors, base classes, conversions
4. **Non-intrusive design**: No macros, no modification to reflected types
5. **Flexible policies**: Control how values are returned from operations
6. **Container support**: Built-in reflection for sequence and associative containers
7. **Context isolation**: Support for multiple independent reflection databases

For implementation details on specific features, refer to the related sub-pages listed at the beginning of this document.

**Sources:** [src/entt/meta/meta.hpp:1-1600](), [src/entt/meta/factory.hpp:1-600](), [src/entt/meta/node.hpp:1-300](), [docs/md/meta.md:1-500]()

---

# Page: Type Registration and Resolution

# Type Registration and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/meta.md
- src/entt/meta/factory.hpp
- src/entt/meta/meta.hpp
- src/entt/meta/node.hpp
- src/entt/meta/policy.hpp
- src/entt/meta/utility.hpp
- test/entt/meta/meta_any.cpp
- test/entt/meta/meta_data.cpp
- test/entt/meta/meta_func.cpp
- test/entt/meta/meta_handle.cpp
- test/entt/meta/meta_type.cpp
- test/entt/meta/meta_utility.cpp

</details>



**Purpose**: This page describes how to register C++ types into EnTT's runtime reflection system using `meta_factory`, and how to resolve and query those types at runtime using `resolve` functions. Registration creates metadata that enables runtime introspection, dynamic invocation, and type-safe operations without compile-time knowledge of types.

**Scope**: Covers type registration mechanics, metadata storage structures, and resolution APIs. For working with registered types and their instances at runtime, see [Meta Any and Type Operations](#4.2). For container-specific registration, see [Container and Pointer Traits](#4.3). For advanced configuration options, see [Policies and Context Management](#4.4).

## Registration Overview

Type registration in EnTT is performed using the `meta_factory<Type>` template class. The factory provides a fluent API where each registration method returns the factory itself, enabling method chaining. All registration happens at compile time or program initialization, building a runtime type database stored in a `meta_context`.

```mermaid
graph TB
    User["User Code"] -->|"meta_factory&lt;T&gt;{}"| Factory["meta_factory&lt;Type&gt;"]
    Factory -->|".type(id)"| TypeReg["Type Identity"]
    Factory -->|".ctor&lt;Args...&gt;()"| CtorReg["Constructor Registration"]
    Factory -->|".data&lt;Ptr&gt;(id)"| DataReg["Data Member Registration"]
    Factory -->|".func&lt;Ptr&gt;(id)"| FuncReg["Function Registration"]
    Factory -->|".base&lt;Base&gt;()"| BaseReg["Base Class Registration"]
    Factory -->|".conv&lt;Target&gt;()"| ConvReg["Conversion Registration"]
    
    TypeReg --> Node["meta_type_node"]
    CtorReg --> Node
    DataReg --> Node
    FuncReg --> Node
    BaseReg --> Node
    ConvReg --> Node
    
    Node --> Context["meta_context"]
    Context -->|"stored in"| Database["Type Database<br/>map&lt;id, unique_ptr&lt;node&gt;&gt;"]
    
    Database -->|"resolve(id)"| Query["Runtime Resolution"]
    Query --> MetaType["meta_type<br/>Runtime Interface"]
```

**Sources**: [src/entt/meta/factory.hpp:157-174](), [src/entt/meta/node.hpp:126-149](), [src/entt/meta/context.hpp]()

## Factory Construction and Type Identity

The `meta_factory<Type>` template is instantiated for each type to register. By default, types are identified by EnTT's runtime type identification hash. Custom identifiers can be assigned using the `type()` method.

### Factory Construction

| Method | Description |
|--------|-------------|
| `meta_factory<Type>{}` | Default constructor using global context |
| `meta_factory<Type>{ctx}` | Context-aware constructor for isolated type databases |

### Type Identity Registration

The `type()` method assigns a custom identifier and optional name to the reflected type:

```cpp
// Using string literal identifier (generates hash)
entt::meta_factory<my_type>{}.type("my_type");

// Using explicit numeric identifier
entt::meta_factory<my_type>{}.type(42u, "MyType");

// Chained registration
entt::meta_factory<my_type>{}
    .type("my_type")
    .data<&my_type::value>("value");
```

**Key Points**:
- String literals are hashed using `hashed_string::value()` to generate numeric IDs
- The optional second parameter provides a human-readable name (should be a string literal)
- Types without `type()` calls are not searchable but can still be used in the reflection system
- Identifiers must be unique within a context

**Sources**: [src/entt/meta/factory.hpp:176-194](), [docs/md/meta.md:78-91]()

## Constructor Registration

Constructors are registered using the `ctor<>()` template method. Both actual constructors (specified by argument types) and factory functions (specified by function pointer) are supported.

### Registration Syntax

```cpp
// Register constructor by argument types
entt::meta_factory<my_type>{}
    .ctor<int, std::string>()        // my_type(int, std::string)
    .ctor<>();                        // Default constructor (explicit)

// Register factory function as constructor
my_type make_instance(int value);
entt::meta_factory<my_type>{}
    .ctor<&make_instance>();          // Factory function
```

### Constructor Node Structure

```mermaid
graph LR
    MetaTypeNode["meta_type_node"] --> Descriptor["meta_type_descriptor"]
    Descriptor -->|"vector of"| CtorList["ctor: vector&lt;meta_ctor_node&gt;"]
    
    CtorNode["meta_ctor_node"] -->|"id"| ArgsHash["type_hash of args_type"]
    CtorNode -->|"arity"| ArgCount["Number of arguments"]
    CtorNode -->|"arg(idx)"| ArgType["meta_type of arg[idx]"]
    CtorNode -->|"invoke(args)"| Constructor["Construction function"]
```

**Field Details**:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `id_type` | Hash of argument type list for overload resolution |
| `arity` | `size_type` | Number of constructor arguments |
| `arg` | Function pointer | Returns meta_type of i-th argument |
| `invoke` | Function pointer | Constructs instance from meta_any arguments |

**Notes**:
- Default constructors are implicitly generated if the type is default-constructible
- Factory functions must return the registered type (or implicitly convertible)
- Constructor resolution at runtime matches arguments using `allow_cast`
- Policies like `as_ref_t` can control return value handling

**Sources**: [src/entt/meta/factory.hpp:249-290](), [src/entt/meta/node.hpp:81-88](), [src/entt/meta/utility.hpp:229-238]()

## Data Member Registration

Data members (instance variables, static variables, and global variables) are registered using the `data<>()` template method. Registration requires a unique identifier and supports various access patterns.

### Direct Member Registration

```cpp
struct my_type {
    int value;
    static int global_var;
    const int constant = 42;
};

entt::meta_factory<my_type>{}
    .data<&my_type::value>("value")           // Instance member
    .data<&my_type::global_var>("global")     // Static member
    .data<&my_type::constant>("const");       // Const member
```

### Setter/Getter Registration

Data can be registered using setter and getter pairs for computed properties:

```cpp
struct my_type {
    int get_computed() const { return internal * 2; }
    void set_computed(int val) { internal = val / 2; }
    int internal;
};

entt::meta_factory<my_type>{}
    .data<&my_type::set_computed, &my_type::get_computed>("computed")
    .data<nullptr, &my_type::get_computed>("readonly");  // Read-only
```

### Data Node Structure

```mermaid
graph TB
    DataNode["meta_data_node"] -->|"id"| Identifier["Numeric identifier"]
    DataNode -->|"name"| NameStr["Optional string literal"]
    DataNode -->|"traits"| Traits["meta_traits flags"]
    DataNode -->|"arity"| SetterCount["Number of setters: 0 or 1"]
    DataNode -->|"type()"| DataType["meta_type_node of data type"]
    DataNode -->|"arg(0)"| SetterArg["meta_type of setter argument"]
    DataNode -->|"set(inst, val)"| Setter["Sets value on instance"]
    DataNode -->|"get(inst)"| Getter["Gets value from instance"]
    DataNode -->|"custom"| Custom["User-defined metadata"]
    
    Traits -->|"is_const"| IsConst["Read-only data"]
    Traits -->|"is_static"| IsStatic["Static/global variable"]
```

**Access Patterns**:

| Pattern | Arity | set() | get() | Use Case |
|---------|-------|-------|-------|----------|
| Direct member | 1 | Modifies field | Returns field | Simple data access |
| Setter/Getter | 1 | Calls setter | Calls getter | Computed properties |
| Read-only | 0 | Returns false | Calls getter | Immutable data |
| Global variable | 1 | Modifies global | Returns global | Static/global access |

**Policies**:
- `as_value_t` (default): Returns by value
- `as_ref_t`: Returns by reference (allows modification through returned value)
- `as_cref_t`: Returns by const reference
- `as_void_t`: Discards return value

**Sources**: [src/entt/meta/factory.hpp:292-428](), [src/entt/meta/node.hpp:90-102](), [src/entt/meta/utility.hpp:268-306]()

## Function Registration

Member functions, static functions, and free functions are registered using the `func<>()` template method. Overloaded functions are supported and resolved at runtime based on argument types.

### Registration Patterns

```cpp
struct my_type {
    int compute(int a, int b) { return a + b; }
    int compute(int a) const { return a * 2; }
    static void reset() { /* ... */ }
};

void free_function(my_type& inst, int val) { /* ... */ }

entt::meta_factory<my_type>{}
    .func<&my_type::compute>("compute")              // Non-const overload
    .func<&my_type::compute>("compute")              // Const overload (chained)
    .func<&my_type::reset>("reset")                  // Static function
    .func<&free_function>("free_func");              // Free function as member
```

### Overload Resolution

```mermaid
graph TB
    FuncCall["func.invoke(instance, args...)"] --> FindFunc["Lookup by identifier"]
    FindFunc --> FirstOverload["First meta_func_node"]
    
    FirstOverload -->|"match args?"| TryInvoke1["Try invoke with args"]
    TryInvoke1 -->|"success"| Return1["Return meta_any result"]
    TryInvoke1 -->|"fail"| NextNode1["node.next"]
    
    NextNode1 -->|"exists"| SecondOverload["Next meta_func_node"]
    SecondOverload -->|"match args?"| TryInvoke2["Try invoke with args"]
    TryInvoke2 -->|"success"| Return2["Return meta_any result"]
    TryInvoke2 -->|"fail"| NextNode2["node.next"]
    
    NextNode1 -->|"null"| Failure["Return invalid meta_any"]
    NextNode2 -->|"continue..."| More["More overloads..."]
```

### Function Node Structure

```mermaid
graph LR
    FuncNode["meta_func_node"] -->|"id"| Identifier["Function identifier"]
    FuncNode -->|"name"| NameStr["Optional name"]
    FuncNode -->|"traits"| Traits["meta_traits<br/>is_const, is_static"]
    FuncNode -->|"arity"| ArgCount["Number of arguments"]
    FuncNode -->|"ret()"| RetType["Return type node"]
    FuncNode -->|"arg(idx)"| ArgType["Argument type"]
    FuncNode -->|"invoke"| InvokePtr["Invocation function pointer"]
    FuncNode -->|"next"| NextOverload["unique_ptr to next overload"]
    FuncNode -->|"custom"| Custom["User metadata"]
```

**Function Properties**:

| Property | Check | Description |
|----------|-------|-------------|
| Const | `is_const()` | Can be called on const instances |
| Static | `is_static()` | Doesn't require instance |
| Arity | `arity()` | Number of parameters |
| Return Type | `ret()` | Meta type of return value |
| Argument Type | `arg(index)` | Meta type of i-th parameter |

**Overload Chain**:
- Functions with same identifier form a linked list via `next` pointer
- Runtime resolution iterates the chain, trying each overload
- First successful match is invoked
- Order matters: register more specific overloads first

**Sources**: [src/entt/meta/factory.hpp:430-472](), [src/entt/meta/node.hpp:104-116](), [src/entt/meta/utility.hpp:196-227](), [test/entt/meta/meta_func.cpp:117-145]()

## Base Class Registration

Base class relationships are registered using the `base<>()` template method. This enables automatic casting and member lookup through the inheritance hierarchy at runtime.

### Registration

```cpp
struct base_type {
    int base_value = 10;
};

struct derived_type : base_type {
    int derived_value = 20;
};

entt::meta_factory<derived_type>{}
    .type("derived")
    .base<base_type>();

entt::meta_factory<base_type>{}
    .type("base")
    .data<&base_type::base_value>("base_value");
```

### Base Class Mechanics

```mermaid
graph TB
    DerivedNode["meta_type_node<br/>derived_type"] --> Descriptor["meta_type_descriptor"]
    Descriptor -->|"base vector"| BaseList["vector&lt;meta_base_node&gt;"]
    
    BaseNode["meta_base_node"] -->|"type"| BaseHash["type_hash&lt;base_type&gt;"]
    BaseNode -->|"resolve(ctx)"| BaseTypeNode["meta_type_node<br/>base_type"]
    BaseNode -->|"cast(ptr)"| CastFunc["static_cast&lt;const base_type*&gt;"]
    
    Query["resolve&lt;derived_type&gt;()<br/>.data('base_value')"] -->|"recursive search"| BaseLookup["Searches base classes"]
    BaseLookup --> BaseTypeNode
    BaseTypeNode -->|"has data"| BaseData["Returns meta_data"]
```

**Cast Behavior**:
- `meta_any` containing `derived_type` automatically casts to `base_type` when needed
- `try_cast<base_type>()` succeeds on derived instances
- `allow_cast<base_type>()` returns true for derived types
- Base class members are accessible through derived meta_type

**Recursive Lookup**:
- `data(id)` and `func(id)` search the inheritance chain by default
- Pass `false` as second argument to disable recursive search
- Multiple inheritance is supported

**Sources**: [src/entt/meta/factory.hpp:196-210](), [src/entt/meta/node.hpp:70-74](), [src/entt/meta/node.hpp:199-211]()

## Conversion Function Registration

Conversion functions enable automatic type conversions in the reflection system. They're registered using the `conv<>()` template method and invoked implicitly when needed.

### Registration Patterns

```cpp
struct my_type {
    operator int() const { return value; }
    double to_double() const { return static_cast<double>(value); }
    int value;
};

// Register conversion operator
entt::meta_factory<my_type>{}
    .conv<int>();

// Register conversion member function
entt::meta_factory<my_type>{}
    .conv<&my_type::to_double>();

// Register explicit cast
entt::meta_factory<my_type>{}
    .conv<double>();  // Uses static_cast
```

### Conversion Node Structure

```mermaid
graph LR
    ConvNode["meta_conv_node"] -->|"type"| TargetHash["Hash of target type"]
    ConvNode -->|"conv(ctx, ptr)"| ConvFunc["Conversion function"]
    
    ConvFunc -->|"invokes"| Converter["std::invoke or<br/>static_cast"]
    Converter -->|"returns"| MetaAny["meta_any with<br/>converted value"]
```

**Implicit Conversion Usage**:
- Called by `meta_any::allow_cast<Target>()`
- Used in function argument matching
- Applied in constructor resolution
- Enabled for `meta_data::set()` operations

**Conversion Chain**:
1. Direct type match (no conversion)
2. Base class cast (if registered)
3. Registered conversion functions
4. Arithmetic conversions (for arithmetic types)

**Sources**: [src/entt/meta/factory.hpp:212-247](), [src/entt/meta/node.hpp:76-79](), [src/entt/meta/meta.hpp:470-499]()

## Type Resolution

Type resolution retrieves registered metadata at runtime using various lookup methods. The `resolve` function returns a `meta_type` object that provides access to all registered metadata.

### Resolution Methods

| Function | Lookup Method | Example |
|----------|---------------|---------|
| `resolve<Type>()` | By compile-time type | `auto type = entt::resolve<my_type>();` |
| `resolve(id)` | By numeric identifier | `auto type = entt::resolve("my_type"_hs);` |
| `resolve(type_info)` | By type_info object | `auto type = entt::resolve(entt::type_id<my_type>());` |
| `resolve()` | All registered types | `for(auto [id, type] : entt::resolve()) { }` |

### Resolution Architecture

```mermaid
graph TB
    subgraph "Registration Time"
        Factory["meta_factory&lt;Type&gt;"] -->|"creates"| Node["meta_type_node"]
        Node -->|"stored in"| Context["meta_context::value<br/>map&lt;id_type, unique_ptr&lt;node&gt;&gt;"]
    end
    
    subgraph "Resolution Time"
        ResolveByType["resolve&lt;Type&gt;()"] -->|"1. type_hash&lt;Type&gt;"| Hash["Get type hash"]
        ResolveById["resolve(id)"] -->|"2. Direct lookup"| Hash
        Hash -->|"3. map.find(hash)"| Context
        Context -->|"4. Returns node*"| NodePtr["const meta_type_node*"]
        NodePtr -->|"5. Wraps in"| MetaType["meta_type object"]
    end
    
    MetaType -->|"provides access"| Data["data(id) -> meta_data"]
    MetaType -->|"provides access"| Func["func(id) -> meta_func"]
    MetaType -->|"provides access"| Base["base() -> range"]
    MetaType -->|"provides access"| Ctor["construct(args) -> meta_any"]
```

### Resolution Process Details

**Static Resolution** (`resolve<Type>()`):
```cpp
template<typename Type>
const meta_type_node &resolve(const meta_context &context) noexcept {
    static const meta_type_node node = setup_node_for<Type>();
    const auto *elem = try_resolve(context, *node.info);
    return (elem == nullptr) ? node : *elem;
}
```

- Always returns a valid node (default or registered)
- Default nodes have no registered metadata but provide type info
- Registered nodes include all metadata from factory

**Dynamic Resolution** (`resolve(id)`):
```cpp
inline const meta_type_node *try_resolve(const meta_context &context, const type_info &info) noexcept {
    const auto it = context.value.find(info.hash());
    return (it != context.value.end()) ? it->second.get() : nullptr;
}
```

- Returns `nullptr` if type not registered
- Requires explicit `type()` call during registration
- Used for runtime type lookup by name/id

**Sources**: [src/entt/meta/node.hpp:273-284](), [src/entt/meta/meta.hpp:1141-1177](), [src/entt/meta/resolve.hpp]()

## Type Metadata Storage

The meta system stores type metadata in a hierarchical node structure within a `meta_context`. Each registered type has a `meta_type_node` containing all its metadata.

### Storage Hierarchy

```mermaid
graph TB
    Context["meta_context"] -->|"value map"| Map["map&lt;id_type,<br/>unique_ptr&lt;meta_type_node&gt;&gt;"]
    
    Map --> Node["meta_type_node"]
    Node -->|"info"| TypeInfo["const type_info*<br/>Type identity"]
    Node -->|"id"| CustomId["Custom identifier"]
    Node -->|"name"| NameStr["Optional string name"]
    Node -->|"traits"| Traits["Type traits flags"]
    Node -->|"size_of"| Size["sizeof(Type)"]
    Node -->|"details"| Descriptor["unique_ptr&lt;meta_type_descriptor&gt;"]
    Node -->|"default_constructor"| DefaultCtor["Default ctor function"]
    Node -->|"from_void"| FromVoid["Void pointer conversion"]
    Node -->|"templ"| Template["Template specialization info"]
    Node -->|"custom"| Custom["User-defined data"]
    
    Descriptor -->|"ctor"| Ctors["vector&lt;meta_ctor_node&gt;"]
    Descriptor -->|"base"| Bases["vector&lt;meta_base_node&gt;"]
    Descriptor -->|"conv"| Convs["vector&lt;meta_conv_node&gt;"]
    Descriptor -->|"data"| DataMembers["vector&lt;meta_data_node&gt;"]
    Descriptor -->|"func"| Functions["vector&lt;meta_func_node&gt;"]
```

### Node Initialization

The `setup_node_for<Type>()` function creates default metadata for any type:

```cpp
template<typename Type>
auto setup_node_for() noexcept {
    meta_type_node node{
        &type_id<Type>(),                    // Type identity
        type_id<Type>().hash(),              // Default identifier
        nullptr,                              // No name
        /* traits computed from Type */,     // Automatic trait detection
        size_of_v<Type>,                     // Type size
        &resolve<remove_pointer<Type>>       // Pointer dereference
    };
    
    // Add default constructor if available
    if constexpr(std::is_default_constructible_v<Type>) {
        node.default_constructor = /* ... */;
    }
    
    // Add arithmetic conversion if applicable
    if constexpr(std::is_arithmetic_v<Type> || std::is_enum_v<Type>) {
        node.conversion_helper = /* ... */;
    }
    
    return node;
}
```

**Automatic Trait Detection**:
- `is_arithmetic`: Arithmetic types (int, float, etc.)
- `is_integral`: Integer types
- `is_signed`: Signed types
- `is_array`: Array types
- `is_enum`: Enumeration types
- `is_class`: Class types
- `is_pointer`: Pointer types
- `is_pointer_like`: Smart pointers
- `is_sequence_container`: Sequence containers (vector, list, etc.)
- `is_associative_container`: Associative containers (map, set, etc.)

**Sources**: [src/entt/meta/node.hpp:134-149](), [src/entt/meta/node.hpp:214-271](), [src/entt/meta/context.hpp]()

## Additional Metadata

The meta system supports attaching additional metadata to types, data members, and functions through traits and custom data.

### User-Defined Traits

Traits are enum-based bitmasks stored alongside metadata:

```cpp
enum class my_traits {
    serializable = 1 << 0,
    networked = 1 << 1,
    editor_visible = 1 << 2
};

entt::meta_factory<my_type>{}
    .type("my_type")
    .traits(my_traits::serializable | my_traits::networked)
    .data<&my_type::value>("value")
    .traits(my_traits::editor_visible);

// Query traits at runtime
auto type = entt::resolve<my_type>();
auto traits = type.traits<my_traits>();
if(!!(traits & my_traits::serializable)) { /* ... */ }
```

**Trait Storage**:
- Stored in upper bits of internal `meta_traits` enum
- 16 bits reserved for user-defined traits
- Applied to types, data members, and functions
- Queried using `traits<EnumType>()` method

### Custom Data Attachment

Custom data allows attaching arbitrary objects to metadata:

```cpp
struct editor_config {
    std::string display_name;
    float min_value, max_value;
};

entt::meta_factory<my_type>{}
    .type("my_type")
    .custom<editor_config>("My Type", 0.0f, 100.0f)
    .data<&my_type::value>("value")
    .custom<float>(42.0f);

// Retrieve custom data
auto type = entt::resolve<my_type>();
const auto* config = static_cast<const editor_config*>(type.custom());
if(config) {
    // Use config->display_name, etc.
}
```

**Custom Data Storage**:
```mermaid
graph LR
    CustomNode["meta_custom_node"] -->|"type"| TypeHash["type_hash&lt;T&gt;"]
    CustomNode -->|"value"| SharedPtr["shared_ptr&lt;void&gt;<br/>Type-erased data"]
    
    Query["custom()"] -->|"returns"| Wrapper["meta_custom wrapper"]
    Wrapper -->|"operator T*()"| Cast["Checks type hash<br/>and returns pointer"]
```

**Sources**: [src/entt/meta/factory.hpp:474-502](), [src/entt/meta/node.hpp:29-61](), [src/entt/meta/node.hpp:65-68](), [test/entt/meta/meta_type.cpp:289-295]()

## Unregistering Types

Types can be removed from the reflection system using `meta_reset` functions. This clears all registered metadata for the specified types.

### Reset Functions

| Function | Scope | Usage |
|----------|-------|-------|
| `meta_reset<Type>(ctx)` | Single type | Remove specific type from context |
| `meta_reset<Type>()` | Single type | Remove from global context |
| `meta_reset(ctx, id)` | By identifier | Remove type with given ID |
| `meta_reset(ctx)` | All types | Clear entire context |
| `meta_reset()` | All types | Clear global context |

### Reset Behavior

```cpp
// Reset specific type
entt::meta_reset<my_type>();

// Reset by identifier
entt::meta_reset("my_type"_hs);

// Reset all types in context
entt::meta_reset();

// After reset, type is no longer resolvable by ID
auto type = entt::resolve("my_type"_hs);  // Returns invalid meta_type

// But compile-time resolution still works (returns default node)
auto type2 = entt::resolve<my_type>();     // Returns valid but empty meta_type
```

**Implementation Details**:
- Removes node from `meta_context::value` map
- Does not affect other types referencing the removed type
- Base class relationships are severed but bases aren't removed
- Default constructors remain available via default nodes
- Safe to call multiple times

**Sources**: [src/entt/meta/factory.hpp:505-587](), [test/entt/meta/meta_type.cpp:781-803]()

## Context-Aware Registration

The meta system supports multiple isolated type databases through context objects. This enables different parts of an application to maintain separate reflection metadata.

### Context Usage

```mermaid
graph TB
    GlobalCtx["locator&lt;meta_ctx&gt;<br/>Global Context"] -->|"default"| Factory1["meta_factory&lt;Type&gt;{}"]
    CustomCtx["Custom meta_ctx"] -->|"explicit"| Factory2["meta_factory&lt;Type&gt;{ctx}"]
    
    Factory1 -->|"stores in"| GlobalMap["Global Type Database"]
    Factory2 -->|"stores in"| CustomMap["Custom Type Database"]
    
    GlobalMap -->|"resolve&lt;Type&gt;()"| GlobalResolve["Uses global context"]
    CustomMap -->|"resolve(ctx, ...)"| CustomResolve["Uses custom context"]
```

**Multi-Context Example**:
```cpp
// Create isolated context
entt::meta_ctx custom_ctx;

// Register in custom context
entt::meta_factory<my_type>{custom_ctx}
    .type("my_type")
    .data<&my_type::value>("value");

// Resolve from custom context
auto type = entt::resolve(custom_ctx, "my_type"_hs);

// Global context remains unaffected
auto global_type = entt::resolve("my_type"_hs);  // Not found
```

**Context Benefits**:
- Isolate plugin/module reflection data
- Support multiple configurations
- Enable context switching at runtime
- Prevent global namespace pollution

**Sources**: [src/entt/meta/factory.hpp:169-174](), [src/entt/meta/context.hpp](), [src/entt/locator/locator.hpp]()

---

# Page: Meta Any and Type Operations

# Meta Any and Type Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/core.md
- docs/md/meta.md
- src/entt/core/any.hpp
- src/entt/meta/factory.hpp
- src/entt/meta/meta.hpp
- src/entt/meta/node.hpp
- src/entt/meta/policy.hpp
- src/entt/meta/utility.hpp
- test/entt/core/any.cpp
- test/entt/meta/meta_any.cpp
- test/entt/meta/meta_data.cpp
- test/entt/meta/meta_func.cpp
- test/entt/meta/meta_handle.cpp
- test/entt/meta/meta_type.cpp
- test/entt/meta/meta_utility.cpp

</details>



This page documents the type-erased container `meta_any` and its associated operations within EnTT's reflection system. `meta_any` extends the core `entt::any` class with meta type integration, enabling runtime type queries, conversions, and member access. The page also covers `meta_handle` for instance manipulation and the underlying vtable architecture.

For information about registering types and their members, see [Type Registration and Resolution](#4.1). For container-specific traits and pointer-like type support, see [Container and Pointer Traits](#4.3). For return value policies and context management, see [Policies and Context Management](#4.4).

## Architecture Overview

`meta_any` serves as the primary value container in the meta system, wrapping `entt::any` and adding reflection capabilities through a custom vtable mechanism.

```mermaid
graph TB
    subgraph "Value Container Hierarchy"
        MetaAny["meta_any<br/>Type-erased reflection container"]
        CoreAny["any (storage)<br/>Core type-erased container"]
        VTable["vtable_type*<br/>Meta operations dispatch"]
        Node["meta_type_node*<br/>Cached type info"]
        Ctx["meta_ctx*<br/>Context reference"]
    end
    
    subgraph "Storage Policies"
        Embedded["embedded<br/>Small buffer optimization"]
        Dynamic["dynamic<br/>Heap allocation"]
        Ref["ref<br/>Non-const reference"]
        CRef["cref<br/>Const reference"]
        Empty["empty<br/>No value"]
    end
    
    subgraph "Operations"
        TypeOp["type()<br/>Get meta_type"]
        CastOp["try_cast/cast<br/>Type conversion"]
        AllowCast["allow_cast<br/>Enable conversion"]
        Invoke["invoke/get/set<br/>Member access"]
        AsRef["as_ref<br/>Create alias"]
    end
    
    MetaAny --> CoreAny
    MetaAny --> VTable
    MetaAny --> Node
    MetaAny --> Ctx
    
    CoreAny --> Embedded
    CoreAny --> Dynamic
    CoreAny --> Ref
    CoreAny --> CRef
    CoreAny --> Empty
    
    MetaAny --> TypeOp
    MetaAny --> CastOp
    MetaAny --> AllowCast
    MetaAny --> Invoke
    MetaAny --> AsRef
```

**Diagram: meta_any Architecture**

Sources: [src/entt/meta/meta.hpp:159-637](), [src/entt/core/any.hpp:59-536]()

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `storage` | `any` | Underlying value storage with SBO |
| `ctx` | `const meta_ctx*` | Context for type resolution |
| `node` | `const internal::meta_type_node*` | Cached type metadata (lazy) |
| `vtable` | `vtable_type*` | Function pointer for meta operations |

Sources: [src/entt/meta/meta.hpp:632-637]()

## Construction and Initialization

`meta_any` supports multiple construction modes to accommodate different use cases and ownership semantics.

```mermaid
graph LR
    subgraph "Construction Modes"
        Direct["Direct Construction<br/>meta_any{value}"]
        InPlaceType["In-Place Type<br/>std::in_place_type<T>"]
        InPlaceOwn["Ownership Transfer<br/>std::in_place, ptr"]
        AsRef["Reference Wrapper<br/>forward_as_meta()"]
    end
    
    subgraph "Resulting Policy"
        EmbedPolicy["embedded/dynamic<br/>Owning copy/move"]
        DynPolicy["dynamic<br/>Owns pointer"]
        RefPolicy["ref/cref<br/>Non-owning alias"]
    end
    
    Direct --> EmbedPolicy
    InPlaceType --> EmbedPolicy
    InPlaceOwn --> DynPolicy
    AsRef --> RefPolicy
```

**Diagram: Construction Modes and Storage Policies**

### Construction Examples

```cpp
// Direct construction - owning
entt::meta_any value{42};
entt::meta_any obj{MyClass{}};

// In-place type construction
entt::meta_any typed{std::in_place_type<int>, 42};

// Ownership transfer (takes pointer ownership)
entt::meta_any owned{std::in_place, new MyClass{}};

// Reference wrapper (non-owning)
int variable = 42;
entt::meta_any ref = entt::forward_as_meta(variable);
const int& cvar = variable;
entt::meta_any cref = entt::forward_as_meta(cvar);

// Context-aware construction
entt::meta_ctx ctx{};
entt::meta_any scoped{ctx, 42};
```

Sources: [src/entt/meta/meta.hpp:220-314](), [src/entt/meta/meta.hpp:646-660]()

### Context Awareness

Every `meta_any` is associated with a `meta_ctx` for type resolution. By default, it uses `locator<meta_ctx>::value_or()`, but can be explicitly constructed with a specific context:

```cpp
entt::meta_any any{entt::meta_ctx_arg, custom_ctx};
```

The context affects type resolution when calling `type()`, `allow_cast()`, and other reflection operations.

Sources: [src/entt/meta/meta.hpp:227-229](), [src/entt/meta/meta.hpp:295-314](), [src/entt/meta/meta.hpp:628-630]()

## Type Information and Casting

`meta_any` provides type-safe casting with automatic conversion support through the meta type system.

```mermaid
graph TB
    subgraph "Type Query"
        TypeMethod["type()<br/>Returns meta_type"]
        FetchNode["fetch_node()<br/>Lazy node resolution"]
        TypeInfo["Cached node or vtable lookup"]
    end
    
    subgraph "Direct Casting"
        TryCast["try_cast<T>()<br/>Returns T* or nullptr"]
        Cast["cast<T>()<br/>Returns T, asserts on failure"]
        CheckType["Check storage.has_value<T>()"]
        TryCastInternal["internal::try_cast<br/>Base class traversal"]
    end
    
    subgraph "Conversion"
        AllowCast["allow_cast<T>()<br/>Attempt conversion"]
        ArithConv["Arithmetic conversion<br/>via conversion_helper"]
        UserConv["User conversion<br/>via conv nodes"]
        BaseConv["Base class conversion<br/>via base nodes"]
    end
    
    TypeMethod --> FetchNode
    FetchNode --> TypeInfo
    
    TryCast --> CheckType
    CheckType -->|Not found| TryCastInternal
    TryCastInternal -->|Found| ReturnPtr["Return pointer"]
    
    AllowCast --> ArithConv
    AllowCast --> UserConv
    AllowCast --> BaseConv
    AllowCast -->|Success| NewAny["Return converted meta_any"]
```

**Diagram: Type Query and Casting Flow**

### Type Query

The `type()` method returns the `meta_type` associated with the contained value:

```cpp
entt::meta_any any{42};
entt::meta_type t = any.type();
// t == entt::resolve<int>()
```

Type information is lazily resolved through the vtable and cached in the `node` member.

Sources: [src/entt/meta/meta.hpp:376-377](), [src/entt/meta/meta.hpp:203-211]()

### Casting Operations

| Operation | Return Type | Behavior on Failure |
|-----------|-------------|---------------------|
| `try_cast<T>()` | `T*` or `const T*` | Returns `nullptr` |
| `cast<T>()` | `T` (value or reference) | Asserts in debug, UB in release |

**Direct Casting**

```cpp
entt::meta_any any{42};

// try_cast returns pointer
if (auto* ptr = any.try_cast<int>(); ptr) {
    *ptr = 100;
}

// cast returns value (asserts if invalid)
int value = any.cast<int>();
```

The `try_cast` operation first checks if the storage contains the requested type directly. If not, it traverses base classes using `internal::try_cast()` to find a valid conversion path.

Sources: [src/entt/meta/meta.hpp:418-449]()

### Const-Correctness

`meta_any` enforces const-correctness based on the storage policy:

```cpp
int value = 42;
const int cvalue = 42;

entt::meta_any ref{std::in_place_type<int&>, value};
entt::meta_any cref{std::in_place_type<const int&>, cvalue};

// ref allows mutable access
int* p1 = ref.try_cast<int>();          // Valid
const int* p2 = ref.try_cast<const int>(); // Valid

// cref only allows const access
int* p3 = cref.try_cast<int>();         // Returns nullptr
const int* p4 = cref.try_cast<const int>(); // Valid
```

Sources: [src/entt/meta/meta.hpp:425-428]()

## Conversion System

`allow_cast()` enables conversions when direct casting is not viable. It searches for valid conversion paths through the meta type system.

```mermaid
graph TB
    subgraph "Conversion Search Order"
        Direct["1. Check direct type match<br/>storage.has_value<T>()"]
        Arith["2. Arithmetic conversion<br/>if T is arithmetic/enum"]
        UserConv["3. User conversion<br/>Search conv nodes"]
        BaseConv["4. Base class conversion<br/>Traverse base nodes recursively"]
    end
    
    subgraph "Arithmetic Conversion"
        ConvHelper["node.conversion_helper<br/>Converts via double"]
        Result1["Return meta_any{T(value)}"]
    end
    
    subgraph "User Conversion"
        FindConv["Find conv node with type hash"]
        InvokeConv["elem->conv(ctx, data)"]
        Result2["Return converted meta_any"]
    end
    
    subgraph "Base Conversion"
        TraverseBase["For each base in node.details->base"]
        CastBase["curr.cast(data)"]
        RecurseBase["Recursive allow_cast on base"]
        Result3["Return base meta_any"]
    end
    
    Direct -->|Match| ReturnRef["Return as_ref()"]
    Direct -->|No match| Arith
    Arith --> ConvHelper
    Arith --> Result1
    Arith -->|Not arithmetic| UserConv
    UserConv --> FindConv
    FindConv --> InvokeConv
    InvokeConv --> Result2
    UserConv -->|No conversion| BaseConv
    BaseConv --> TraverseBase
    TraverseBase --> CastBase
    CastBase --> RecurseBase
    RecurseBase --> Result3
```

**Diagram: Conversion Search Algorithm**

### Conversion Examples

```cpp
// Arithmetic conversion
entt::meta_any dbl{3.14};
auto as_int = dbl.allow_cast<int>();
// Uses conversion_helper to convert double -> int

// User-defined conversion
struct A { operator int() const { return 42; } };
entt::meta_factory<A>{}.conv<int>();

entt::meta_any a{A{}};
auto as_int = a.allow_cast<int>();
// Uses registered conv function

// Base class conversion
struct Base {};
struct Derived : Base {};

entt::meta_any derived{Derived{}};
auto as_base = derived.allow_cast<Base>();
// Traverses base class hierarchy
```

Sources: [src/entt/meta/meta.hpp:470-523]()

### Arithmetic Conversions

For arithmetic and enum types, conversions use the `conversion_helper` function pointer stored in the meta type node. This converts through `double` as an intermediate type:

```cpp
// Arithmetic types have conversion_helper set
node.conversion_helper = +[](void *lhs, const void *rhs) {
    return lhs 
        ? static_cast<double>(*static_cast<Type*>(lhs) = static_cast<Type>(*static_cast<const double*>(rhs)))
        : static_cast<double>(*static_cast<const Type*>(rhs));
};
```

Sources: [src/entt/meta/node.hpp:238-246](), [src/entt/meta/meta.hpp:476-480]()

### User Conversions

User-defined conversions are registered via `meta_factory<T>::conv()` and stored as `meta_conv_node` entries. The conversion search uses `internal::find_member` to locate the appropriate conversion function by target type hash.

Sources: [src/entt/meta/meta.hpp:482-485](), [src/entt/meta/factory.hpp:224-247]()

### Base Class Conversions

When searching for base class conversions, the system recursively traverses the inheritance hierarchy using the `base` nodes. Each base provides a `cast` function to obtain a pointer to the base class subobject:

```cpp
for(auto &&curr: from.details->base) {
    if(auto other = curr.resolve(ctx).from_void(ctx, nullptr, curr.cast(storage.data())); 
       curr.type == type_hash<T>::value()) {
        return other;
    } else if(auto from_base = std::as_const(other).template allow_cast<T>(); from_base) {
        return from_base;
    }
}
```

Sources: [src/entt/meta/meta.hpp:487-494]()

## Meta Handle

`meta_handle` provides a lightweight wrapper for passing instances to meta operations. It automatically converts both raw values and `meta_any` objects to non-owning references.

```mermaid
graph LR
    subgraph "Input Types"
        Value["T& (raw value)"]
        MetaAnyRef["meta_any&"]
        ConstMetaAnyRef["const meta_any&"]
    end
    
    subgraph "meta_handle Construction"
        Dispatch["Constructor dispatch<br/>via int/char overload"]
        CreateRef["Create reference meta_any"]
    end
    
    subgraph "Usage"
        MetaFunc["meta_func::invoke(handle, ...)"]
        MetaData["meta_data::get/set(handle, ...)"]
        AccessOp["handle->member_operation()"]
    end
    
    Value --> Dispatch
    MetaAnyRef --> Dispatch
    ConstMetaAnyRef --> Dispatch
    Dispatch --> CreateRef
    CreateRef --> MetaFunc
    CreateRef --> MetaData
    CreateRef --> AccessOp
```

**Diagram: meta_handle Usage Pattern**

### Construction Behavior

`meta_handle` uses template constructor dispatch to handle both raw values and `meta_any` objects:

```cpp
// For meta_any, creates as_ref()
template<typename Type, typename... Args>
meta_handle(int, Type &value, Args &&...args)
    : any{std::forward<Args>(args)..., value.as_ref()} {}

// For raw values, creates reference meta_any
template<typename Type, typename... Args>
meta_handle(char, Type &value, Args &&...args)
    : any{std::forward<Args>(args)..., std::in_place_type<Type &>, value} {}
```

The `int`/`char` overload trick ensures `meta_any` gets priority via better conversion.

Sources: [src/entt/meta/meta.hpp:664-670](), [src/entt/meta/meta.hpp:682-693]()

### Usage Examples

```cpp
struct MyClass { int value = 0; };
entt::meta_factory<MyClass>{}
    .data<&MyClass::value>("value"_hs);

MyClass instance;

// Can pass raw reference
entt::meta_handle h1{instance};
h1->set("value"_hs, 42);

// Can pass meta_any
entt::meta_any any{instance};
entt::meta_handle h2{any};
auto result = h2->get("value"_hs);

// Arrow operator for meta_any access
entt::meta_type t = h1->type();
```

Sources: [src/entt/meta/meta.hpp:735-743](), [test/entt/meta/meta_handle.cpp:36-65]()

## Container and Pointer Support

`meta_any` provides specialized support for standard containers and pointer-like types through proxy objects and dereferencing operations.

```mermaid
graph TB
    subgraph "Container Detection"
        CheckTraits["Check meta_sequence_container_traits<br/>or meta_associative_container_traits"]
        VTableCall["vtable(is_sequence_container | is_const, ...)"]
    end
    
    subgraph "Proxy Creation"
        SeqProxy["meta_sequence_container<br/>size, resize, insert, erase, []"]
        AssocProxy["meta_associative_container<br/>size, insert, erase, find"]
        StoreCtx["Store meta_ctx reference"]
        StoreFn["Store operation function pointers"]
    end
    
    subgraph "Pointer Dereferencing"
        CheckPtrLike["Check is_meta_pointer_like_v<T>"]
        DerefOp["operator*()<br/>Returns dereferenced meta_any"]
        HandleNull["Handle nullable pointers"]
    end
    
    CheckTraits --> VTableCall
    VTableCall --> SeqProxy
    VTableCall --> AssocProxy
    SeqProxy --> StoreCtx
    SeqProxy --> StoreFn
    AssocProxy --> StoreCtx
    AssocProxy --> StoreFn
    
    CheckPtrLike --> DerefOp
    DerefOp --> HandleNull
```

**Diagram: Container and Pointer Type Support**

### Sequence Containers

```cpp
entt::meta_any vec{std::vector<int>{1, 2, 3}};
auto container = vec.as_sequence_container();

if (container) {
    auto size = container.size();        // 3
    auto elem = container[1];            // meta_any{2}
    container.resize(5);
    
    // Iterate
    for (auto it = container.begin(); it != container.end(); ++it) {
        entt::meta_any value = *it;
    }
}
```

The proxy stores function pointers to container operations extracted from `meta_sequence_container_traits`.

Sources: [src/entt/meta/meta.hpp:31-89](), [src/entt/meta/meta.hpp:550-561]()

### Associative Containers

```cpp
entt::meta_any map{std::map<int, std::string>{{1, "one"}}};
auto container = map.as_associative_container();

if (container) {
    auto key_t = container.key_type();
    auto val_t = container.mapped_type();
    
    container.insert(entt::meta_any{2}, entt::meta_any{"two"});
    
    auto it = container.find(entt::meta_any{1});
    if (it != container.end()) {
        auto pair = *it;  // meta_any containing std::pair
    }
}
```

Sources: [src/entt/meta/meta.hpp:92-156](), [src/entt/meta/meta.hpp:567-578]()

### Pointer Dereferencing

For pointer-like types (raw pointers, `std::shared_ptr`, `std::unique_ptr`, etc.), `operator*` dereferences and returns a `meta_any` containing the pointee:

```cpp
entt::meta_any ptr{std::make_shared<int>(42)};
entt::meta_any deref = *ptr;

if (deref) {
    int value = deref.cast<int>();  // 42
}

// Handles null pointers
entt::meta_any null_ptr{std::shared_ptr<int>{}};
entt::meta_any deref_null = *null_ptr;  // Invalid meta_any
```

Sources: [src/entt/meta/meta.hpp:585-589](), [src/entt/meta/meta.hpp:170-186]()

## Vtable Architecture

The vtable mechanism enables `meta_any` to perform meta-specific operations without modifying the underlying `any` storage.

```mermaid
graph TB
    subgraph "Vtable Structure"
        VTablePtr["vtable_type* vtable<br/>Function pointer"]
        VTableSig["void(meta_traits, const meta_any&, const void*)"]
    end
    
    subgraph "basic_vtable<Type> Implementation"
        TraitSwitch["Switch on meta_traits request"]
        IsNone["is_none: Resolve type node"]
        IsPtrLike["is_pointer_like: Dereference"]
        IsSeqCont["is_sequence_container: Wrap"]
        IsAssocCont["is_associative_container: Wrap"]
    end
    
    subgraph "Operations"
        FetchNode["Resolve and cache meta_type_node"]
        Deref["Dereference via adl_meta_pointer_like"]
        WrapSeq["Create meta_sequence_container"]
        WrapAssoc["Create meta_associative_container"]
    end
    
    VTablePtr --> VTableSig
    VTableSig --> TraitSwitch
    TraitSwitch --> IsNone
    TraitSwitch --> IsPtrLike
    TraitSwitch --> IsSeqCont
    TraitSwitch --> IsAssocCont
    
    IsNone --> FetchNode
    IsPtrLike --> Deref
    IsSeqCont --> WrapSeq
    IsAssocCont --> WrapAssoc
```

**Diagram: Vtable Dispatch Mechanism**

### Vtable Dispatch

The `basic_vtable` template function is instantiated for each stored type and handles meta-specific operations:

```cpp
template<typename Type>
static void basic_vtable(const internal::meta_traits req, 
                        const meta_any &value, 
                        const void *other) {
    if(req == internal::meta_traits::is_none) {
        // Resolve and cache type node
        value.node = &internal::resolve<Type>(internal::meta_context::from(*value.ctx));
    }
    
    if constexpr(is_meta_pointer_like_v<Type>) {
        if(req == internal::meta_traits::is_pointer_like) {
            // Dereference pointer-like type
            // ...
        }
    }
    
    if constexpr(is_complete_v<meta_sequence_container_traits<Type>>) {
        if(!!(req & internal::meta_traits::is_sequence_container)) {
            // Create proxy for sequence container
            // ...
        }
    }
}
```

Sources: [src/entt/meta/meta.hpp:162-201]()

### Lazy Type Resolution

Type node resolution is deferred until first needed. The `fetch_node()` method invokes the vtable with `is_none` to populate the cached `node` pointer:

```cpp
[[nodiscard]] const auto &fetch_node() const {
    if(node == nullptr) {
        vtable(internal::meta_traits::is_none, *this, nullptr);
    }
    return *node;
}
```

This lazy approach avoids unnecessary type lookups for operations that don't require meta type information.

Sources: [src/entt/meta/meta.hpp:203-211]()

### Meta Traits Flags

The `meta_traits` enum uses bitflags to combine multiple trait queries in a single vtable call:

| Trait | Purpose |
|-------|---------|
| `is_none` | Trigger type node resolution |
| `is_const` | Indicate const-qualified operation |
| `is_pointer_like` | Request pointer dereferencing |
| `is_sequence_container` | Request sequence container proxy |
| `is_associative_container` | Request associative container proxy |

These flags are combined with bitwise OR for compound operations.

Sources: [src/entt/meta/node.hpp:29-45](), [src/entt/meta/meta.hpp:189-200]()

## Member Access Operations

`meta_any` supports direct member access through `invoke()`, `get()`, and `set()` methods that delegate to the associated `meta_type`.

### Member Functions

```cpp
entt::meta_any obj{MyClass{}};

// Invoke member function by identifier
auto result = obj.invoke("method"_hs, arg1, arg2);

// Const and non-const overloads
auto const_result = std::as_const(obj).invoke("getter"_hs);
auto mutate_result = obj.invoke("setter"_hs, value);
```

The `invoke` method forwards to `meta_type::invoke()` after resolving the type through `fetch_node()`.

Sources: [src/entt/meta/meta.hpp:386-411]()

### Data Members

```cpp
entt::meta_any obj{MyClass{}};

// Get data member value
auto value = obj.get("field"_hs);

// Set data member value
bool success = obj.set("field"_hs, 42);
```

These operations query the `meta_type` for the corresponding `meta_data` and perform the access.

Sources: [src/entt/meta/meta.hpp:400-411]()

## Assignment and Transfer

`meta_any` supports assigning values without replacing the underlying object, useful for aliased references.

### Assign vs Emplace

| Operation | Behavior |
|-----------|----------|
| `assign(const meta_any&)` | Copy-assign to existing object |
| `assign(meta_any&&)` | Move-assign to existing object |
| `emplace<T>(args...)` | Destroy and reconstruct with new value |
| `operator=(value)` | Destroy and reconstruct (calls `emplace`) |

**Assignment Example**

```cpp
int x = 1, y = 2;
entt::meta_any ref_x{std::in_place_type<int&>, x};
entt::meta_any ref_y{std::in_place_type<int&>, y};

// Assign through reference - modifies x
ref_x.assign(ref_y);  // x now equals 2

// Emplace replaces the reference itself
ref_x.emplace<int&>(y);  // ref_x now aliases y
```

Sources: [src/entt/meta/meta.hpp:534-537]()

### Conversion During Assignment

The `assign` method uses `allow_cast()` internally to enable conversions during assignment:

```cpp
entt::meta_any int_any{42};
entt::meta_any double_any{3.14};

// Assigns after converting double to int
int_any.assign(double_any);  // int_any now contains 3
```

Sources: [test/entt/meta/meta_any.cpp:405-416](), [test/entt/meta/meta_any.cpp:470-479]()

## Advanced Features

### Reference Semantics

The `as_ref()` method creates a non-owning alias of the contained value:

```cpp
entt::meta_any owner{42};
entt::meta_any ref = owner.as_ref();

// ref does not own the value
assert(!ref.base().owner());
assert(ref.base().policy() == entt::any_policy::ref);

// Modifying through ref affects owner
*ref.try_cast<int>() = 100;
assert(owner.cast<int>() == 100);
```

Sources: [src/entt/meta/meta.hpp:607-614]()

### Context Rebinding

When copying or moving `meta_any` across contexts, the cached type node is invalidated if contexts differ:

```cpp
entt::meta_ctx ctx1{}, ctx2{};
entt::meta_any any1{ctx1, 42};

// Copy to different context - node not copied
entt::meta_any any2{ctx2, any1};
assert(any2.context() == &ctx2);
// any2.node is nullptr until re-resolved
```

This ensures type resolution always uses the correct context.

Sources: [src/entt/meta/meta.hpp:299-303](), [src/entt/meta/meta.hpp:310-314]()

### Equality Comparison

`meta_any` objects are equal if they have the same context and equal underlying values:

```cpp
entt::meta_any a{42}, b{42};
assert(a == b);

// Different contexts are never equal
entt::meta_ctx ctx{};
entt::meta_any c{ctx, 42};
assert(a != c);
```

Empty and void-initialized `meta_any` objects are distinct:

```cpp
entt::meta_any empty{};
entt::meta_any void_any{std::in_place_type<void>};
assert(empty != void_any);
```

Sources: [src/entt/meta/meta.hpp:597-604]()

---

Sources: [src/entt/meta/meta.hpp](), [src/entt/core/any.hpp](), [src/entt/meta/node.hpp](), [src/entt/meta/factory.hpp](), [test/entt/meta/meta_any.cpp](), [test/entt/meta/meta_type.cpp](), [test/entt/meta/meta_handle.cpp](), [docs/md/meta.md]()

---

# Page: Container and Pointer Traits

# Container and Pointer Traits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/meta.md
- src/entt/meta/factory.hpp
- src/entt/meta/meta.hpp
- src/entt/meta/node.hpp
- src/entt/meta/policy.hpp
- src/entt/meta/utility.hpp
- test/entt/meta/meta_utility.cpp

</details>



This page describes the trait-based system that enables EnTT's meta reflection system to work with containers and pointer-like types. Container traits (`meta_sequence_container_traits` and `meta_associative_container_traits`) allow uniform access to standard and custom containers through proxy objects. Pointer traits (`is_meta_pointer_like` and `adl_meta_pointer_like`) enable dereferencing pointer-like types stored in `meta_any` objects.

For information about the core meta reflection system, see [Meta Reflection System](#4). For information about `meta_any` and type operations, see [Meta Any and Type Operations](#4.2).

## Overview

The meta system provides non-intrusive support for containers and pointer-like types through a trait-based customization mechanism. This allows containers and smart pointers to be used transparently within the reflection system without requiring inheritance or special registration.

Two parallel trait systems are provided:

| Trait System | Purpose | Proxy Type |
|--------------|---------|------------|
| `meta_sequence_container_traits<T>` | Sequence containers (vector, list, array) | `meta_sequence_container` |
| `meta_associative_container_traits<T>` | Associative containers (map, set, unordered variants) | `meta_associative_container` |
| `is_meta_pointer_like<T>` | Pointer-like types | Direct dereference via `operator*` |
| `adl_meta_pointer_like<T>` | Custom dereference operations | Direct dereference via `operator*` |

Sources: [src/entt/meta/meta.hpp:30-156](), [docs/md/meta.md:331-632]()

## Architecture

### Trait Detection and Integration

```mermaid
graph TB
    subgraph "Type Registration"
        Type["User Type<br/>(e.g., std::vector<int>)"]
        SetupNode["setup_node_for<Type>()"]
        TypeNode["meta_type_node"]
    end
    
    subgraph "Trait Detection"
        IsComplete["is_complete_v<traits<Type>>"]
        SeqTraits["meta_sequence_container_traits<T>"]
        AssocTraits["meta_associative_container_traits<T>"]
        PtrTraits["is_meta_pointer_like_v<T>"]
    end
    
    subgraph "Meta Traits Flags"
        SeqFlag["meta_traits::is_sequence_container"]
        AssocFlag["meta_traits::is_associative_container"]
        PtrFlag["meta_traits::is_pointer_like"]
    end
    
    subgraph "Runtime Access"
        MetaAny["meta_any"]
        SeqProxy["meta_sequence_container"]
        AssocProxy["meta_associative_container"]
        Deref["operator* (dereference)"]
    end
    
    Type --> SetupNode
    SetupNode --> IsComplete
    
    IsComplete --> SeqTraits
    IsComplete --> AssocTraits
    IsComplete --> PtrTraits
    
    SeqTraits -->|"specialized"| SeqFlag
    AssocTraits -->|"specialized"| AssocFlag
    PtrTraits -->|"true"| PtrFlag
    
    SeqFlag --> TypeNode
    AssocFlag --> TypeNode
    PtrFlag --> TypeNode
    
    TypeNode --> MetaAny
    MetaAny -->|"as_sequence_container()"| SeqProxy
    MetaAny -->|"as_associative_container()"| AssocProxy
    MetaAny -->|"operator*"| Deref
```

**Diagram: Trait Detection and Proxy Creation Flow**

The meta system detects specialized traits during type node setup and stores appropriate flags. At runtime, `meta_any` uses these flags to provide proxy objects or enable dereferencing.

Sources: [src/entt/meta/node.hpp:214-271](), [src/entt/meta/meta.hpp:162-201]()

## Sequence Container Traits

### Trait Structure

The `meta_sequence_container_traits` class template must be specialized to enable sequence container support. It defines function pointers for container operations that the meta system can invoke.

```mermaid
graph LR
    subgraph "Trait Specialization"
        Traits["meta_sequence_container_traits<Container>"]
        SizeFn["static size_type (*size)(const void*)"]
        ClearFn["static bool (*clear)(void*)"]
        ReserveFn["static bool (*reserve)(void*, size_type)"]
        ResizeFn["static bool (*resize)(void*, size_type)"]
        IterFn["static iterator (*iter)(...)"]
        InsertFn["static iterator (*insert)(...)"]
        EraseFn["static iterator (*erase)(...)"]
    end
    
    subgraph "Proxy Construction"
        ProxyCtor["meta_sequence_container(ctx, instance)"]
        FnPtrs["Function Pointer Storage"]
    end
    
    subgraph "Operations"
        Size["size()"]
        Clear["clear()"]
        Reserve["reserve(n)"]
        Resize["resize(n)"]
        Begin["begin()/end()"]
        Insert["insert(iter, value)"]
        Erase["erase(iter)"]
        Index"operator["]
    end
    
    Traits --> SizeFn
    Traits --> ClearFn
    Traits --> ReserveFn
    Traits --> ResizeFn
    Traits --> IterFn
    Traits --> InsertFn
    Traits --> EraseFn
    
    SizeFn --> FnPtrs
    ClearFn --> FnPtrs
    ReserveFn --> FnPtrs
    ResizeFn --> FnPtrs
    IterFn --> FnPtrs
    InsertFn --> FnPtrs
    EraseFn --> FnPtrs
    
    ProxyCtor --> FnPtrs
    FnPtrs --> Size
    FnPtrs --> Clear
    FnPtrs --> Reserve
    FnPtrs --> Resize
    FnPtrs --> Begin
    FnPtrs --> Insert
    FnPtrs --> Erase
    FnPtrs --> Index
```

**Diagram: Sequence Container Trait Function Pointers**

Sources: [src/entt/meta/meta.hpp:49-62](), [src/entt/meta/meta.hpp:76-88]()

### Proxy Object: meta_sequence_container

The `meta_sequence_container` class provides a uniform interface to sequence containers. It stores function pointers obtained from the trait specialization and the container instance.

**Key Members:**

| Member | Purpose |
|--------|---------|
| `ctx` | Context for resolving meta types |
| `data` | Pointer to the actual container instance |
| `value_type_node` | Function to resolve element meta type |
| `size_fn` | Returns container size |
| `clear_fn` | Clears container contents |
| `reserve_fn` | Reserves capacity |
| `resize_fn` | Resizes container |
| `begin_end_fn` | Creates begin/end iterators |
| `insert_fn` | Inserts elements |
| `erase_fn` | Erases elements |
| `const_only` | Whether container is const |

**Operations:**

- `value_type()` - Returns the meta type of elements
- `size()` - Returns the number of elements
- `resize(size)` - Resizes the container
- `clear()` - Removes all elements
- `reserve(size)` - Reserves capacity
- `begin()` / `end()` - Returns meta iterators for traversal
- `insert(iterator, value)` - Inserts element at position
- `erase(iterator)` - Removes element at position
- `operator` - Accesses element by index

Sources: [src/entt/meta/meta.hpp:30-89](), [docs/md/meta.md:385-467]()

### Iterator Implementation

```mermaid
graph TB
    subgraph "Meta Iterator"
        MetaIter["meta_sequence_container::meta_iterator"]
        IterData["const void* data<br/>const void* ref<br/>value_type_node fn"]
    end
    
    subgraph "Iteration Operations"
        Deref["operator*()"]
        Inc["operator++()"]
        Cmp["operator==/!="]
    end
    
    subgraph "Element Access"
        MetaAnyVal["meta_any (element)"]
        ValueType["value_type meta type"]
    end
    
    MetaIter --> IterData
    IterData --> Deref
    IterData --> Inc
    IterData --> Cmp
    
    Deref --> MetaAnyVal
    ValueType --> MetaAnyVal
```

**Diagram: Sequence Container Iterator Structure**

The meta iterator wraps container iterators and provides type-erased iteration. Each dereferenced element is wrapped in a `meta_any` that refers to the actual element in the container.

Sources: [src/entt/meta/meta.hpp:32]()

## Associative Container Traits

### Trait Structure

The `meta_associative_container_traits` class template must be specialized for associative containers (maps and sets). It differs from sequence container traits by providing key/value operations.

```mermaid
graph LR
    subgraph "Trait Specialization"
        Traits["meta_associative_container_traits<Container>"]
        KeyOnly["static constexpr bool key_only"]
        SizeFn["static size_type (*size)(const void*)"]
        ClearFn["static bool (*clear)(void*)"]
        ReserveFn["static bool (*reserve)(void*, size_type)"]
        IterFn["static iterator (*iter)(...)"]
        InsertFn["static bool (*insert)(void*, key, value)"]
        EraseFn["static size_type (*erase)(void*, key)"]
        FindFn["static iterator (*find)(void*, key)"]
    end
    
    subgraph "Key-Only Containers"
        Set["std::set<T>"]
        UnorderedSet["std::unordered_set<T>"]
        KeyOnlyTrue["key_only = true"]
    end
    
    subgraph "Key-Value Containers"
        Map["std::map<K,V>"]
        UnorderedMap["std::unordered_map<K,V>"]
        KeyOnlyFalse["key_only = false"]
    end
    
    Set --> KeyOnlyTrue
    UnorderedSet --> KeyOnlyTrue
    KeyOnlyTrue --> Traits
    
    Map --> KeyOnlyFalse
    UnorderedMap --> KeyOnlyFalse
    KeyOnlyFalse --> Traits
    
    Traits --> SizeFn
    Traits --> ClearFn
    Traits --> ReserveFn
    Traits --> IterFn
    Traits --> InsertFn
    Traits --> EraseFn
    Traits --> FindFn
```

**Diagram: Associative Container Trait Variants**

Sources: [src/entt/meta/meta.hpp:111-127](), [docs/md/meta.md:342-349]()

### Proxy Object: meta_associative_container

The `meta_associative_container` class provides a uniform interface to associative containers, handling both key-only containers (sets) and key-value containers (maps).

**Key Members:**

| Member | Purpose |
|--------|---------|
| `ctx` | Context for resolving meta types |
| `data` | Pointer to the actual container instance |
| `key_type_node` | Function to resolve key meta type |
| `mapped_type_node` | Function to resolve mapped value meta type (nullptr for sets) |
| `value_type_node` | Function to resolve element meta type |
| `size_fn` | Returns container size |
| `clear_fn` | Clears container contents |
| `reserve_fn` | Reserves capacity (if supported) |
| `begin_end_fn` | Creates begin/end iterators |
| `insert_fn` | Inserts key-value pairs |
| `erase_fn` | Erases elements by key |
| `find_fn` | Finds elements by key |
| `const_only` | Whether container is const |

**Operations:**

- `key_type()` - Returns the meta type of keys
- `mapped_type()` - Returns the meta type of mapped values (invalid for sets)
- `value_type()` - Returns the meta type of elements
- `size()` - Returns the number of elements
- `clear()` - Removes all elements
- `reserve(size)` - Reserves capacity (if supported)
- `begin()` / `end()` - Returns meta iterators for traversal
- `insert(key, value)` - Inserts key-value pair
- `erase(key)` - Removes element by key
- `find(key)` - Finds element by key

Sources: [src/entt/meta/meta.hpp:92-156](), [docs/md/meta.md:469-551]()

### Key-Value Iteration

```mermaid
graph TB
    subgraph "Meta Iterator"
        MetaIter["meta_associative_container::meta_iterator"]
        IterData["const void* data<br/>key_type_node fn<br/>value_type_node fn"]
    end
    
    subgraph "Iteration Result"
        Deref["operator*()"]
        KeyValue["std::pair<meta_any, meta_any>"]
    end
    
    subgraph "Key-Only vs Key-Value"
        KeyOnly["Sets: value is invalid meta_any"]
        KeyValue2["Maps: value wraps mapped_type"]
    end
    
    MetaIter --> IterData
    IterData --> Deref
    Deref --> KeyValue
    
    KeyValue --> KeyOnly
    KeyValue --> KeyValue2
```

**Diagram: Associative Container Iterator Returns**

For sets, the iterator returns `{key, invalid_meta_any}`. For maps, it returns `{key, value}` where both are wrapped in `meta_any` objects.

Sources: [src/entt/meta/meta.hpp:93](), [docs/md/meta.md:500-516]()

## Pointer Traits

### is_meta_pointer_like

The `is_meta_pointer_like` trait determines whether a type should be treated as pointer-like by the meta system. Types marked as pointer-like can be dereferenced through `meta_any::operator*()`.

**Default Specializations:**

EnTT automatically recognizes the following as pointer-like:
- Raw pointers (`T*`)
- `std::unique_ptr<T>`
- `std::shared_ptr<T>`
- Any type with a nested `is_meta_pointer_like` type alias

**Custom Marker:**

```cpp
struct custom_ptr {
    using is_meta_pointer_like = void;  // Type doesn't matter
    // ...
};
```

Sources: [docs/md/meta.md:555-574](), [src/entt/meta/meta.hpp:170-186]()

### Dereference Mechanism

```mermaid
graph TB
    subgraph "Dereference Request"
        MetaAny["meta_any containing pointer"]
        OpStar["operator*()"]
    end
    
    subgraph "Trait Check"
        Vtable["basic_vtable<Type>()"]
        IsPtr["is_meta_pointer_like_v<Type>"]
    end
    
    subgraph "Dereference Logic"
        StdPtr["std::pointer_traits<Type>"]
        ADL["ADL: dereference_meta_pointer_like(ptr)"]
        Specialization["adl_meta_pointer_like<Type>::dereference(ptr)"]
        DefaultOp["*ptr"]
    end
    
    subgraph "Result"
        DerefAny["meta_any wrapping referenced object"]
        RefType["Type: element_type&"]
    end
    
    MetaAny --> OpStar
    OpStar --> Vtable
    Vtable --> IsPtr
    
    IsPtr -->|"true"| StdPtr
    StdPtr --> ADL
    ADL --> Specialization
    Specialization --> DefaultOp
    
    DefaultOp --> DerefAny
    DerefAny --> RefType
```

**Diagram: Pointer Dereference Resolution**

The vtable checks if the type is pointer-like, then attempts dereference in order: ADL lookup, explicit specialization, standard `operator*`.

Sources: [src/entt/meta/meta.hpp:170-186](), [src/entt/meta/meta.hpp:585-589]()

### adl_meta_pointer_like

The `adl_meta_pointer_like` class template provides a customization point for types that don't support standard `operator*` but need custom dereference logic.

**Customization Options:**

1. **ADL Function:** Define a free function in the type's namespace
   ```cpp
   template<typename T>
   T& dereference_meta_pointer_like(const custom_ptr<T>& ptr) {
       return ptr.get_ref();
   }
   ```

2. **Specialization:** Specialize `adl_meta_pointer_like` in the `entt` namespace
   ```cpp
   namespace entt {
       template<typename T>
       struct adl_meta_pointer_like<custom_ptr<T>> {
           static T& dereference(const custom_ptr<T>& ptr) {
               return ptr.get_ref();
           }
       };
   }
   ```

Sources: [docs/md/meta.md:605-630](), [src/entt/meta/meta.hpp:175]()

## Integration with meta_any

### Container Access

```mermaid
graph TB
    subgraph "Container in meta_any"
        Any["meta_any{std::vector<int>}"]
        TypeCheck["type().is_sequence_container()"]
    end
    
    subgraph "Proxy Creation"
        AsSeq["as_sequence_container()"]
        ProxyCtor["meta_sequence_container(ctx, instance)"]
        FunctionPtrs["Extract trait function pointers"]
    end
    
    subgraph "Proxy Operations"
        Proxy["meta_sequence_container proxy"]
        Operations["size(), begin(), end()<br/>insert(), erase(), etc."]
    end
    
    subgraph "Element Access"
        Iterator["Meta iterator"]
        Element["meta_any{int&}"]
    end
    
    Any --> TypeCheck
    TypeCheck --> AsSeq
    AsSeq --> ProxyCtor
    ProxyCtor --> FunctionPtrs
    FunctionPtrs --> Proxy
    
    Proxy --> Operations
    Operations --> Iterator
    Iterator --> Element
```

**Diagram: Container Access Flow in meta_any**

The `as_sequence_container()` and `as_associative_container()` methods create proxy objects that delegate operations to trait-defined functions.

Sources: [src/entt/meta/meta.hpp:550-578](), [src/entt/meta/meta.hpp:188-200]()

### Pointer Dereferencing

```mermaid
graph TB
    subgraph "Pointer in meta_any"
        PtrAny["meta_any{std::shared_ptr<Type>}"]
        OpStar["operator*()"]
    end
    
    subgraph "Vtable Dispatch"
        Vtable["basic_vtable<std::shared_ptr<Type>>"]
        TraitCheck["is_meta_pointer_like_v"]
        DerefCall["adl_meta_pointer_like::dereference"]
    end
    
    subgraph "Result Construction"
        DerefResult["Dereferenced object"]
        RefAny["meta_any{Type&}"]
        InPlaceType["std::in_place_type<Type&>"]
    end
    
    subgraph "Validation"
        NullCheck["Constructible as bool?"]
        ValidPtr["Pointer is valid"]
        InvalidAny["Return invalid meta_any"]
    end
    
    PtrAny --> OpStar
    OpStar --> Vtable
    Vtable --> TraitCheck
    TraitCheck -->|"true"| NullCheck
    
    NullCheck -->|"yes"| ValidPtr
    NullCheck -->|"no, always deref"| DerefCall
    ValidPtr -->|"true"| DerefCall
    ValidPtr -->|"false"| InvalidAny
    
    DerefCall --> DerefResult
    DerefResult --> InPlaceType
    InPlaceType --> RefAny
```

**Diagram: Pointer Dereference in meta_any**

Dereferencing checks if the pointer is constructible as bool (testable), validates it if so, then creates a reference-wrapping `meta_any`.

Sources: [src/entt/meta/meta.hpp:585-589](), [src/entt/meta/meta.hpp:170-186]()

## Trait Checking at Compile Time

### Type Node Setup

The `setup_node_for<Type>()` function checks for trait specializations during type node creation and sets appropriate flags.

```mermaid
graph LR
    subgraph "Compile-Time Checks"
        Type["Type T"]
        IsComplete["is_complete_v<traits<T>>"]
    end
    
    subgraph "Trait Templates"
        SeqTraits["meta_sequence_container_traits<T>"]
        AssocTraits["meta_associative_container_traits<T>"]
        PtrTraits["is_meta_pointer_like<T>"]
    end
    
    subgraph "Meta Traits Flags"
        TraitsEnum["internal::meta_traits"]
        SeqFlag["is_sequence_container = 0x0400"]
        AssocFlag["is_associative_container = 0x0800"]
        PtrFlag["is_pointer_like = 0x0200"]
    end
    
    subgraph "Type Node"
        Node["meta_type_node"]
        TraitsField["traits field (bitmask)"]
    end
    
    Type --> IsComplete
    IsComplete --> SeqTraits
    IsComplete --> AssocTraits
    IsComplete --> PtrTraits
    
    SeqTraits -->|"specialized"| SeqFlag
    AssocTraits -->|"specialized"| AssocFlag
    PtrTraits -->|"true"| PtrFlag
    
    SeqFlag --> TraitsEnum
    AssocFlag --> TraitsEnum
    PtrFlag --> TraitsEnum
    
    TraitsEnum --> TraitsField
    TraitsField --> Node
```

**Diagram: Trait Detection During Type Registration**

The `is_complete_v` template detects whether a trait specialization exists. If so, the corresponding flag is set in the type node's traits bitmask.

Sources: [src/entt/meta/node.hpp:214-230](), [src/entt/meta/node.hpp:29-45]()

### Runtime Queries

```mermaid
graph TB
    subgraph "Meta Type Query"
        MetaType["meta_type"]
        IsSeq["is_sequence_container()"]
        IsAssoc["is_associative_container()"]
        IsPtr["is_pointer_like()"]
    end
    
    subgraph "Type Node"
        Node["meta_type_node"]
        Traits["traits (bitmask)"]
    end
    
    subgraph "Trait Flags"
        SeqBit["0x0400"]
        AssocBit["0x0800"]
        PtrBit["0x0200"]
    end
    
    subgraph "Results"
        SeqResult["true/false"]
        AssocResult["true/false"]
        PtrResult["true/false"]
    end
    
    MetaType --> IsSeq
    MetaType --> IsAssoc
    MetaType --> IsPtr
    
    IsSeq --> Node
    IsAssoc --> Node
    IsPtr --> Node
    
    Node --> Traits
    
    Traits --> SeqBit
    Traits --> AssocBit
    Traits --> PtrBit
    
    SeqBit --> SeqResult
    AssocBit --> AssocResult
    PtrBit --> PtrResult
```

**Diagram: Runtime Trait Queries on meta_type**

The `meta_type` class provides query methods that check the stored trait flags to determine type capabilities.

Sources: [src/entt/meta/node.hpp:134-149]()

## Standard Library Specializations

EnTT provides trait specializations for common standard library types. These must be made available by including the appropriate headers:

| Header | Specializations Provided |
|--------|-------------------------|
| `container.hpp` (referenced) | `std::vector`, `std::array`, `std::deque`, `std::list`, `std::map`, `std::set`, `std::unordered_map`, `std::unordered_set` |
| `pointer.hpp` (referenced) | Raw pointers, `std::unique_ptr`, `std::shared_ptr` |

**Note:** `std::forward_list` is not supported as a sequence container because it lacks required operations (e.g., size).

Sources: [docs/md/meta.md:342-354](), [docs/md/meta.md:562-579]()

## Function Pointer Storage Pattern

Both container proxies use the same pattern: store function pointers to trait-defined operations in the proxy object, initialized from the trait class.

```mermaid
graph LR
    subgraph "Trait Class (Compile-Time)"
        Trait["meta_sequence_container_traits<T>"]
        StaticFn["static size_type size(const void*)"]
    end
    
    subgraph "Proxy Constructor"
        Ctor["meta_sequence_container(ctx, T& instance)"]
        InitPtr["size_fn = &traits<T>::size"]
    end
    
    subgraph "Proxy Object (Runtime)"
        Proxy["meta_sequence_container"]
        FnPtr["size_type (*size_fn)(const void*)"]
        Data["const void* data"]
    end
    
    subgraph "Member Function Call"
        SizeMember["size()"]
        Invoke["return size_fn(data)"]
    end
    
    Trait --> StaticFn
    StaticFn --> InitPtr
    Ctor --> InitPtr
    InitPtr --> FnPtr
    
    Proxy --> FnPtr
    Proxy --> Data
    
    SizeMember --> FnPtr
    FnPtr --> Invoke
    Invoke --> Data
```

**Diagram: Function Pointer Delegation Pattern**

This pattern enables type-erased operations: the proxy stores `void*` to the container and function pointers from the trait, allowing uniform interface regardless of container type.

Sources: [src/entt/meta/meta.hpp:49-62](), [src/entt/meta/meta.hpp:111-127]()

## Use Cases

**Container Traits:**
- Serialize/deserialize containers in meta data members
- Iterate container contents without knowing concrete type
- Modify containers through reflection system
- Implement generic algorithms over reflected containers

**Pointer Traits:**
- Dereference smart pointers in reflected data members
- Navigate object graphs through pointer chains
- Access pointed-to objects without knowing pointer type
- Support custom pointer-like resource handles

Sources: [docs/md/meta.md:331-341](), [docs/md/meta.md:555-604]()

---

# Page: Policies and Context Management

# Policies and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/meta.md
- src/entt/meta/factory.hpp
- src/entt/meta/meta.hpp
- src/entt/meta/node.hpp
- src/entt/meta/policy.hpp
- src/entt/meta/utility.hpp
- test/entt/meta/meta_any.cpp
- test/entt/meta/meta_data.cpp
- test/entt/meta/meta_func.cpp
- test/entt/meta/meta_handle.cpp
- test/entt/meta/meta_type.cpp
- test/entt/meta/meta_utility.cpp

</details>



This page covers the meta reflection system's policy mechanisms for controlling return value behavior, context management for type database isolation, custom data attachment, and function overload resolution. For information about type registration and basic reflection usage, see [Type Registration and Resolution](#4.1). For details on type-erased containers and operations, see [Meta Any and Type Operations](#4.2).

## Overview

The meta system provides several cross-cutting mechanisms that affect how reflected types behave:

- **Return Value Policies**: Control how function return values and data members are wrapped in `meta_any` objects
- **Meta Contexts**: Isolate type databases to prevent interference between different parts of an application
- **Custom Data**: Attach arbitrary user-defined data to reflected types, members, and functions
- **Function Overloading**: Register and resolve multiple functions with the same name but different signatures

These mechanisms work together to provide fine-grained control over reflection behavior without requiring changes to the underlying C++ types.

Sources: [src/entt/meta/policy.hpp:1-75](), [src/entt/meta/factory.hpp:1-591](), [src/entt/meta/meta.hpp:1-100]()

## Return Value Policies

### Policy Types

The meta system defines five policy types that control how return values are wrapped when functions are invoked or data members are accessed. All policies inherit from `internal::meta_policy` and provide compile-time validation.

```mermaid
graph TB
    Policy["meta_policy base"]
    
    AsValue["as_value_t<br/>Returns by value<br/>Always valid"]
    AsVoid["as_void_t<br/>Discards return value<br/>Always valid"]
    AsRef["as_ref_t<br/>Returns non-const reference<br/>Requires non-const ref return"]
    AsCref["as_cref_t<br/>Returns const reference<br/>Requires reference return"]
    AsIs["as_is_t<br/>Returns as-is<br/>Always valid"]
    
    Policy --> AsValue
    Policy --> AsVoid
    Policy --> AsRef
    Policy --> AsCref
    Policy --> AsIs
```

Sources: [src/entt/meta/policy.hpp:16-54]()

| Policy | Purpose | Validation |
|--------|---------|------------|
| `as_value_t` | Returns values by copy (default) | Always valid |
| `as_void_t` | Discards return value, wraps as `void` | Always valid |
| `as_ref_t` | Returns mutable references | Requires non-const reference type |
| `as_cref_t` | Returns const references | Requires reference type |
| `as_is_t` | Preserves reference vs value semantics | Always valid |

The validation is enforced at compile-time through the `Policy::value<Type>` member template, which is checked during registration.

Sources: [src/entt/meta/policy.hpp:17-54]()

### Policy Application

Policies are specified as template parameters when registering data members and functions. The policy affects how the `meta_any` wrapper is created when the member is accessed or the function is invoked.

**Data Member Registration:**

```cpp
// Default policy (as_value_t) - returns a copy
factory.data<&MyClass::member>("member");

// as_ref_t - returns a mutable reference
factory.data<&MyClass::member, entt::as_ref_t>("member_ref");

// as_cref_t - returns a const reference
factory.data<&MyClass::member, entt::as_cref_t>("member_cref");

// as_void_t - access is write-only, get returns void
factory.data<&MyClass::member, entt::as_void_t>("member_void");
```

**Function Registration:**

```cpp
// Default policy - returns value by copy
factory.func<&MyClass::compute>("compute");

// as_ref_t - returns reference to internal state
factory.func<&MyClass::get_ref, entt::as_ref_t>("get_ref");

// as_void_t - discards return value
factory.func<&MyClass::process, entt::as_void_t>("process");
```

Sources: [src/entt/meta/factory.hpp:299-356](), [src/entt/meta/factory.hpp:437-472](), [test/entt/meta/meta_data.cpp:85-105]()

### Runtime Behavior

The `meta_dispatch` function template implements policy behavior at runtime. It wraps values in `meta_any` objects according to the specified policy.

```mermaid
graph LR
    Input["Return Value"]
    
    Dispatch["meta_dispatch<Policy>"]
    
    AsValueOut["meta_any<br/>Owns copy"]
    AsVoidOut["meta_any<br/>void type"]
    AsRefOut["meta_any<br/>Reference wrapper"]
    AsCrefOut["meta_any<br/>Const reference"]
    AsIsOut["meta_any<br/>Preserves semantics"]
    
    Input --> Dispatch
    
    Dispatch -->|as_value_t| AsValueOut
    Dispatch -->|as_void_t| AsVoidOut
    Dispatch -->|as_ref_t| AsRefOut
    Dispatch -->|as_cref_t| AsCrefOut
    Dispatch -->|as_is_t| AsIsOut
```

**Policy Implementation:**

- `as_value_t`: Creates an owning `meta_any` by forwarding the value
- `as_void_t`: Creates a `meta_any{ctx, std::in_place_type<void>}` instance
- `as_ref_t`: Creates a `meta_any{ctx, std::in_place_type<Type>, value}` with reference semantics
- `as_cref_t`: Creates a `meta_any{ctx, std::in_place_type<const Type &>, value}` 
- `as_is_t`: For lvalue references, creates reference wrapper; otherwise creates owning copy

Sources: [src/entt/meta/utility.hpp:167-179](), [test/entt/meta/meta_utility.cpp:59-100]()

## Meta Context Management

### Context Architecture

A `meta_ctx` is an opaque handle to an `internal::meta_context`, which contains the actual type database. Each context maintains an independent set of registered types, allowing complete isolation between different subsystems.

```mermaid
graph TB
    subgraph "Application Space"
        MainApp["Main Application"]
        PluginA["Plugin A"]
        PluginB["Plugin B"]
    end
    
    subgraph "Context Layer"
        DefaultCtx["Default Context<br/>locator&lt;meta_ctx&gt;"]
        CtxA["Context A"]
        CtxB["Context B"]
    end
    
    subgraph "Type Database Layer"
        DefaultDB["meta_context::value<br/>map&lt;id_type, meta_type_node&gt;"]
        DbA["meta_context::value<br/>map&lt;id_type, meta_type_node&gt;"]
        DbB["meta_context::value<br/>map&lt;id_type, meta_type_node&gt;"]
    end
    
    MainApp --> DefaultCtx
    PluginA --> CtxA
    PluginB --> CtxB
    
    DefaultCtx --> DefaultDB
    CtxA --> DbA
    CtxB --> DbB
```

**Context Structure:**

- `meta_ctx`: Public opaque handle type
- `internal::meta_context`: Implementation containing `std::unordered_map<id_type, std::unique_ptr<meta_type_node>>`
- `locator<meta_ctx>`: Service locator for the default global context

Sources: [src/entt/meta/context.hpp:1-50](), [src/entt/meta/node.hpp:273-284]()

### Context-Aware APIs

Most meta system classes provide context-aware constructors and operations. This allows working with types registered in different contexts without interference.

**Context-Aware Construction:**

| Class | Constructor Signature | Purpose |
|-------|----------------------|---------|
| `meta_any` | `meta_any(const meta_ctx &, Type &&)` | Create with specific context |
| `meta_handle` | `meta_handle(const meta_ctx &, Type &)` | Create handle in context |
| `meta_factory<T>` | `meta_factory(meta_ctx &)` | Register types to context |
| `meta_sequence_container` | `meta_sequence_container(const meta_ctx &, Type &)` | Wrap container with context |
| `meta_associative_container` | `meta_associative_container(const meta_ctx &, Type &)` | Wrap container with context |

**Context Propagation:**

When a `meta_any` is created or copied with a different context, the context is either preserved or updated:

```cpp
// Same context - node pointer preserved
meta_any copy{area, other}; // if area == other.context()

// Different context - node pointer reset, will be resolved on demand
meta_any rebind{new_ctx, other}; // if new_ctx != other.context()
```

Sources: [src/entt/meta/meta.hpp:224-314](), [src/entt/meta/factory.hpp:169-174](), [test/entt/meta/meta_any.cpp:134-145]()

### Multiple Context Usage

Applications can create and use multiple independent contexts to isolate type registrations. This is particularly useful for plugins or dynamically loaded modules.

```cpp
// Create isolated contexts
entt::meta_ctx plugin_ctx{};
entt::meta_ctx main_ctx{};

// Register types in different contexts
entt::meta_factory<MyType>{plugin_ctx}
    .type("my_type")
    .data<&MyType::value>("value");

entt::meta_factory<MyType>{main_ctx}
    .type("my_type") 
    .data<&MyType::value>("value")
    .func<&MyType::compute>("compute");

// Resolve from specific context
auto plugin_type = entt::resolve(plugin_ctx, "my_type");
auto main_type = entt::resolve(main_ctx, "my_type");

// These are different meta_type instances with different members
```

**Context Reset:**

Each context can be independently cleared without affecting others:

```cpp
// Reset specific context
entt::meta_reset(plugin_ctx);

// Reset default context
entt::meta_reset();
```

Sources: [src/entt/meta/factory.hpp:517-587](), [src/entt/meta/resolve.hpp:1-100]()

## Custom Data Attachment

### Custom Data Storage

The meta system allows attaching arbitrary user-defined data to types, data members, and functions. This data is stored as type-erased shared pointers and can be retrieved at runtime with type-safe casting.

```mermaid
graph TB
    subgraph "Meta Object Hierarchy"
        MetaType["meta_type_node"]
        MetaData["meta_data_node"]
        MetaFunc["meta_func_node"]
    end
    
    subgraph "Custom Data Storage"
        CustomNode["meta_custom_node<br/>{ type: id_type<br/>  value: shared_ptr&lt;void&gt; }"]
    end
    
    subgraph "User Data"
        UserData["User-Defined Type<br/>int, char, struct, etc."]
    end
    
    MetaType -->|custom field| CustomNode
    MetaData -->|custom field| CustomNode
    MetaFunc -->|custom field| CustomNode
    
    CustomNode -->|shared_ptr| UserData
```

**Storage Structure:**

- `meta_custom_node`: Contains `id_type type` (hash of stored type) and `shared_ptr<void> value`
- Each reflectable entity (`meta_type_node`, `meta_data_node`, `meta_func_node`) has a `meta_custom_node custom` field
- Type safety is ensured by checking `type_hash<T>::value()` against stored `type`

Sources: [src/entt/meta/node.hpp:65-68](), [src/entt/meta/node.hpp:101](), [src/entt/meta/node.hpp:115](), [src/entt/meta/node.hpp:147]()

### Attaching Custom Data

Custom data is attached using the `custom<Type, Args...>()` method on the factory, which constructs the custom object in place.

```cpp
// Attach to type
entt::meta_factory<MyClass>{}
    .type("my_class")
    .custom<char>('c')                    // Attach a char
    .custom<std::string>("metadata");     // Attach a string

// Attach to data member
entt::meta_factory<MyClass>{}
    .data<&MyClass::value>("value")
    .custom<int>(42);                     // Attach an int

// Attach to function
entt::meta_factory<MyClass>{}
    .func<&MyClass::compute>("compute")
    .custom<MyMetadata>(args...);         // Attach custom struct
```

The `custom()` method creates a `meta_custom_node` with:
- `type`: `type_id<Value>().hash()`
- `value`: `std::make_shared<Value>(std::forward<Args>(args)...)`

Sources: [src/entt/meta/factory.hpp:498-502](), [test/entt/meta/meta_type.cpp:289-295](), [test/entt/meta/meta_data.cpp:149-157]()

### Retrieving Custom Data

Custom data is retrieved through the `meta_custom` wrapper, which provides type-safe casting operators.

```cpp
// Retrieve from meta type
auto type = entt::resolve<MyClass>();
auto custom = type.custom();

// Cast to expected type
if (const char *c = custom) {
    // Successfully cast to char*
}

// Cast using reference syntax
const char &ref = custom;  // Asserts if type mismatch
```

**Conversion Operators:**

- `operator Type *()`: Returns `nullptr` if type mismatch, pointer to data otherwise
- `operator Type &()`: Returns reference, asserts on type mismatch

The conversion checks `type_hash<Type>::value() == node->type` before casting.

Sources: [src/entt/meta/meta.hpp:749-782](), [test/entt/meta/meta_type.cpp:289-295](), [test/entt/meta/meta_func.cpp:195-210]()

## Function Overload Resolution

### Overload Storage

Function overloads are stored as a singly-linked list within the type descriptor. Each `meta_func_node` contains a `unique_ptr<meta_func_node> next` field pointing to the next overload.

```mermaid
graph LR
    FuncMap["meta_type_descriptor::func<br/>vector&lt;meta_func_node&gt;"]
    
    First["meta_func_node<br/>{ id: hash('compute')<br/>  invoke: ptr1<br/>  next: -&gt; }"]
    
    Second["meta_func_node<br/>{ id: hash('compute')<br/>  invoke: ptr2<br/>  next: -&gt; }"]
    
    Third["meta_func_node<br/>{ id: hash('compute')<br/>  invoke: ptr3<br/>  next: nullptr }"]
    
    FuncMap -->|"find id"| First
    First -->|next| Second
    Second -->|next| Third
```

**Overload Chain Structure:**

- Primary node is stored in `meta_type_descriptor::func` vector
- Each overload has different `invoke` function pointer
- Overloads share the same `id` (name hash)
- Chain ends with `next == nullptr`

Sources: [src/entt/meta/node.hpp:104-116](), [src/entt/meta/factory.hpp:96-107]()

### Registration of Overloads

Multiple functions with the same name but different signatures are registered sequentially. The factory appends them to the chain.

```cpp
entt::meta_factory<MyClass>{}
    .func<entt::overload<int(int)>(&MyClass::compute)>("compute")
    .func<entt::overload<float(float)>(&MyClass::compute)>("compute")  
    .func<entt::overload<int(int, int)>(&MyClass::compute)>("compute");
```

**Registration Logic** ([src/entt/meta/factory.hpp:96-107]()):

```cpp
void func(meta_func_node node) {
    if (auto *member = find_member<&meta_func_node::id>(func_list, node.id); 
        member == nullptr) {
        // First overload - add to vector
        func_list.emplace_back(std::move(node));
    } else if (auto *overload = find_overload(member, node.invoke); 
               overload == nullptr) {
        // Additional overload - append to chain
        while (member->next != nullptr) { member = member->next.get(); }
        member->next = std::make_unique<meta_func_node>(std::move(node));
    }
}
```

Sources: [src/entt/meta/factory.hpp:96-107](), [test/entt/meta/meta_type.cpp:531-584]()

### Runtime Resolution

When a function is invoked through the meta system, overloads are tried in registration order until one matches the provided arguments.

```mermaid
graph TD
    Start["Invoke 'compute' with args"]
    
    GetFirst["Get first overload from map"]
    TryInvoke["Try invoke(args)"]
    Success["Return result"]
    
    HasNext{"Has next<br/>overload?"}
    GetNext["Get next overload"]
    Failed["Return empty meta_any"]
    
    Start --> GetFirst
    GetFirst --> TryInvoke
    
    TryInvoke -->|"Args match"| Success
    TryInvoke -->|"Args don't match"| HasNext
    
    HasNext -->|Yes| GetNext
    HasNext -->|No| Failed
    
    GetNext --> TryInvoke
```

**Resolution Process:**

1. Look up first overload by function name/id
2. Attempt to invoke with provided arguments
3. If argument types don't match or count differs, try next overload
4. Return first successful invocation result
5. Return invalid `meta_any` if no overload matches

The argument matching in `meta_invoke` ([src/entt/meta/utility.hpp:206-227]()) checks:
- Argument count matches function arity
- Each argument can be cast to expected parameter type
- Instance type is valid for member functions

Sources: [src/entt/meta/utility.hpp:206-227](), [src/entt/meta/node.hpp:162-165](), [test/entt/meta/meta_type.cpp:531-644]()

### Overload Traversal

Applications can iterate through all overloads of a function using the `next()` method on `meta_func`.

```cpp
auto func = type.func("compute");
for (auto curr = func; curr; curr = curr.next()) {
    // Process each overload
    std::cout << "Arity: " << curr.arity() << "\n";
    std::cout << "Const: " << curr.is_const() << "\n";
    std::cout << "Return: " << curr.ret().id() << "\n";
}
```

This allows inspecting all available signatures and choosing an appropriate overload based on application logic.

Sources: [src/entt/meta/meta.hpp:1006-1010](), [test/entt/meta/meta_type.cpp:646-684]()

---

# Page: Signal and Event System

# Signal and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/signal/delegate.hpp
- src/entt/signal/dispatcher.hpp
- src/entt/signal/emitter.hpp
- src/entt/signal/fwd.hpp
- src/entt/signal/sigh.hpp
- test/entt/signal/delegate.cpp
- test/entt/signal/dispatcher.cpp
- test/entt/signal/emitter.cpp
- test/entt/signal/sigh.cpp

</details>



EnTT provides a comprehensive signal and event system that implements the observer pattern and event dispatching mechanisms. This system enables decoupled communication between components through signal/slot connections, immediate event triggering, and queued event dispatching.

The signal system consists of four primary components that work together to provide flexible event handling:

| Component | Purpose | Key Feature |
|-----------|---------|-------------|
| `delegate<Ret(Args...)>` | Type-erased callable wrapper | Zero-overhead function storage |
| `sigh<Ret(Args...), Allocator>` | Signal handler with multiple listeners | Multi-cast event broadcasting |
| `basic_dispatcher<Allocator>` | Event queue manager | Immediate and deferred dispatch |
| `emitter<Derived, Allocator>` | CRTP-based event publisher | Type-safe event publishing |

**Related Pages:**
- For detailed information on delegates, signal handlers, sinks, and connection management, see [Delegates and Signal Handlers](#5.1)
- For event queuing, dispatchers, and emitters, see [Dispatchers and Emitters](#5.2)
- For ECS-integrated component lifecycle signals, see [Signals and Component Lifecycle](#3.5)

Sources: [src/entt/signal/delegate.hpp:50-66](), [src/entt/signal/sigh.hpp:38-54](), [src/entt/signal/dispatcher.hpp:94-107](), [src/entt/signal/emitter.hpp:16-35]()

## System Architecture

**System Component Relationships**

```mermaid
graph TB
    subgraph "Low-Level Signal Components"
        DELEGATE["delegate&lt;Ret(Args...)&gt;"]
        SIGH["sigh&lt;Ret(Args...), Allocator&gt;"]
        SINK["sink&lt;sigh&lt;...&gt;&gt;"]
    end
    
    subgraph "High-Level Event Systems"
        DISPATCHER["basic_dispatcher&lt;Allocator&gt;"]
        EMITTER["emitter&lt;Derived, Allocator&gt;"]
    end
    
    subgraph "Connection Management"
        CONNECTION["connection"]
        SCOPED["scoped_connection"]
    end
    
    DELEGATE -->|"stored in"| SIGH
    SIGH -->|"accessed via"| SINK
    SINK -->|"returns"| CONNECTION
    CONNECTION -->|"wrapped by"| SCOPED
    
    DISPATCHER -->|"uses internally"| SIGH
    EMITTER -->|"manages handlers"| DISPATCHER
    
    style DELEGATE fill:#f9f9f9
    style SIGH fill:#f9f9f9
    style DISPATCHER fill:#e8e8e8
    style EMITTER fill:#e8e8e8
```

The system is layered with low-level primitives (`delegate`, `sigh`, `sink`) providing the foundation for high-level event systems (`basic_dispatcher`, `emitter`). Connection objects manage listener lifecycles through manual (`connection`) or automatic (`scoped_connection`) disconnection.

Sources: [src/entt/signal/delegate.hpp:50-66](), [src/entt/signal/sigh.hpp:38-67](), [src/entt/signal/dispatcher.hpp:107-119](), [src/entt/signal/emitter.hpp:35-48]()

## Signal/Slot Pattern

The signal/slot pattern is implemented through `sigh` (signal handler) and `sink` (connection interface). A signal can have multiple listeners (slots) that are invoked when the signal is published.

**Basic Signal/Slot Usage**

| Step | Code | Purpose |
|------|------|---------|
| 1. Create signal | `sigh<void(int)> signal;` | Define signal type |
| 2. Get sink | `sink connector{signal};` | Obtain connection interface |
| 3. Connect listener | `connector.connect<&handler>();` | Add listener function |
| 4. Publish signal | `signal.publish(42);` | Invoke all listeners |
| 5. Disconnect | `connector.disconnect<&handler>();` | Remove listener |

**Example: Simple Signal Handler**

```cpp
// Define a signal that passes an integer reference
entt::sigh<void(int&)> signal;
entt::sink sink{signal};

// Connect a free function
void increment(int& value) { ++value; }
sink.connect<&increment>();

// Publish the signal
int count = 0;
signal.publish(count);  // count is now 1
```

Sources: [src/entt/signal/sigh.hpp:53-220](), [src/entt/signal/sigh.hpp:359-558](), [test/entt/signal/sigh.cpp:163-182]()

## Event Dispatching

EnTT provides two event dispatching mechanisms: immediate dispatch and queued dispatch.

**Event Dispatch Comparison**

```mermaid
graph LR
    subgraph "Immediate Dispatch"
        TRIGGER["trigger&lt;Event&gt;(args)"]
        IMMEDIATE_PROCESS["Listeners invoked<br/>immediately"]
    end
    
    subgraph "Queued Dispatch"
        ENQUEUE["enqueue&lt;Event&gt;(args)"]
        QUEUE["Event stored<br/>in queue"]
        UPDATE["update()"]
        DEFERRED_PROCESS["Listeners invoked<br/>later"]
    end
    
    TRIGGER --> IMMEDIATE_PROCESS
    ENQUEUE --> QUEUE
    QUEUE --> UPDATE
    UPDATE --> DEFERRED_PROCESS
```

**Immediate Dispatch:**
- Events are processed synchronously when `trigger()` is called
- Listeners execute immediately in the calling context
- Used for critical events requiring immediate response

**Queued Dispatch:**
- Events are stored in a queue when `enqueue()` is called
- Listeners execute when `update()` is called, typically once per frame
- Used for events that can be batched for better performance
- Allows event processing to be deferred to specific points in the application loop

Sources: [src/entt/signal/dispatcher.hpp:273-332](), [test/entt/signal/dispatcher.cpp:29-91]()

## Reactive Programming Support

The signal system enables reactive programming patterns where components respond automatically to changes in other components. This is achieved through:

**Observer Pattern:**
- Components subscribe to signals from other components
- Automatic notification when events occur
- Decoupled communication without direct references

**Event-Driven Architecture:**
- Systems communicate through events rather than direct calls
- Events can be queued and processed in batches
- Loose coupling between systems

**CRTP-Based Publishers:**
- The `emitter` class uses CRTP to provide type-safe event publishing
- Derived classes inherit publishing capabilities
- Listeners receive both the event and a reference to the emitter

Sources: [src/entt/signal/emitter.hpp:16-84](), [test/entt/signal/emitter.cpp:123-138]()

## Core Components Overview

### Delegate: Type-Erased Callable Wrapper

The `delegate<Ret(Args...)>` class provides a lightweight wrapper for callables without heap allocation or virtual dispatch. It stores a function pointer and an optional payload pointer, enabling it to wrap:

- Free functions: `delegate.connect<&free_function>()`
- Member functions: `delegate.connect<&Class::method>(instance)`
- Functions with payload: `delegate.connect<&function>(payload)`
- Raw function pointers: `delegate.connect(fn_ptr, payload_ptr)`

The delegate achieves zero overhead by storing only two pointers: one for the callable and one for the instance/payload data.

Sources: [src/entt/signal/delegate.hpp:65-286](), [test/entt/signal/delegate.cpp:64-111]()

### Sigh: Multi-Listener Signal Handler

The `sigh<Ret(Args...), Allocator>` class manages multiple listeners for a single signal. It internally stores a `std::vector` of `delegate` objects. Key operations:

- `publish(args...)`: Broadcasts to all listeners in reverse order
- `collect(func, args...)`: Invokes listeners and collects return values
- `size()` / `empty()`: Query listener count

The `sink<sigh<...>>` class provides the connection interface to safely add/remove listeners without exposing the publish functionality.

Sources: [src/entt/signal/sigh.hpp:38-220](), [src/entt/signal/sigh.hpp:340-558]()

### Dispatcher: Event Queue Manager

The `basic_dispatcher<Allocator>` maintains per-type event queues and signal handlers. It supports:

- **Immediate dispatch**: `trigger<Event>(args)` invokes listeners immediately
- **Queued dispatch**: `enqueue<Event>(args)` stores events for later processing via `update()`
- **Named queues**: Multiple queues per event type using `id_type` identifiers
- **Selective processing**: `update<Event>()` processes specific event types

Internally, the dispatcher uses a `dense_map` to store type-erased `dispatcher_handler` instances, each containing a `sigh` and event queue.

Sources: [src/entt/signal/dispatcher.hpp:107-394](), [src/entt/signal/dispatcher.hpp:31-88]()

### Emitter: CRTP Event Publisher

The `emitter<Derived, Allocator>` base class uses CRTP to provide type-safe event publishing. Derived classes inherit:

- `publish<Event>(event)`: Publishes event to registered listeners
- `on<Event>(std::function<void(Event&, Derived&)>)`: Registers listener
- `erase<Event>()`: Removes listener for event type
- `contains<Event>()` / `empty()`: Query handler registration

Listeners receive both the event and a reference to the derived emitter, enabling bidirectional communication.

Sources: [src/entt/signal/emitter.hpp:16-142](), [test/entt/signal/emitter.cpp:11-98]()

## Integration Patterns

### Signal Handler Integration

```mermaid
graph LR
    subgraph "Application Code"
        USER_FUNC["User Functions<br/>&my_handler"]
        USER_OBJECT["User Objects<br/>instance.method()"]
    end
    
    subgraph "EnTT Signal System"
        DELEGATE_WRAP["delegate<br/>Function wrapper"]
        SIGH_STORE["sigh<br/>Signal storage"]
        SINK_MGMT["sink<br/>Connection management"]
    end
    
    subgraph "Event Publishing"
        PUBLISH_CALL["signal.publish(args)"]
        DELEGATE_INVOKE["delegate(args)"]
    end
    
    USER_FUNC --> DELEGATE_WRAP
    USER_OBJECT --> DELEGATE_WRAP
    DELEGATE_WRAP --> SIGH_STORE
    SIGH_STORE --> SINK_MGMT
    
    PUBLISH_CALL --> SIGH_STORE
    SIGH_STORE --> DELEGATE_INVOKE
    DELEGATE_INVOKE --> USER_FUNC
    DELEGATE_INVOKE --> USER_OBJECT
```

Sources: [src/entt/signal/sigh.hpp:173-177](), [src/entt/signal/delegate.hpp:260-263](), [test/entt/signal/sigh.cpp:163-182]()

### Cross-Component Event Flow

The signal system integrates with other EnTT components to provide comprehensive event handling:

```mermaid
graph TB
    subgraph "ECS Integration"
        REGISTRY_SIGNALS["Registry signals<br/>on_construct/destroy"]
        OBSERVER_MIXIN["Observer patterns<br/>Reactive components"]
    end
    
    subgraph "Signal System Core"
        DISPATCHER_QUEUE["Dispatcher<br/>Event queuing"]
        SIGH_BROADCAST["Signal handlers<br/>Multi-cast events"]
        EMITTER_CRTP["Emitters<br/>CRTP publishing"]
    end
    
    subgraph "Application Layer"
        GAME_EVENTS["Game events<br/>User-defined types"]
        SYSTEM_EVENTS["System events<br/>Cross-system communication"]
    end
    
    REGISTRY_SIGNALS --> SIGH_BROADCAST
    OBSERVER_MIXIN --> DISPATCHER_QUEUE
    
    GAME_EVENTS --> DISPATCHER_QUEUE
    GAME_EVENTS --> EMITTER_CRTP
    SYSTEM_EVENTS --> SIGH_BROADCAST
    
    DISPATCHER_QUEUE --> SIGH_BROADCAST
    EMITTER_CRTP --> SIGH_BROADCAST
```

Sources: [src/entt/signal/dispatcher.hpp:107-119](), [src/entt/signal/emitter.hpp:35-45](), [src/entt/signal/sigh.hpp:53-67]()

---

# Page: Delegates and Signal Handlers

# Delegates and Signal Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/signal/delegate.hpp
- src/entt/signal/dispatcher.hpp
- src/entt/signal/emitter.hpp
- src/entt/signal/fwd.hpp
- src/entt/signal/sigh.hpp
- test/entt/signal/delegate.cpp
- test/entt/signal/dispatcher.cpp
- test/entt/signal/emitter.cpp
- test/entt/signal/sigh.cpp

</details>



## Purpose and Scope

This page documents EnTT's foundational signal/slot implementation, consisting of type-erased delegates, signal handlers, and connection management utilities. These components provide the building blocks for implementing observer patterns and event-driven architectures.

The `delegate` class provides type-erased storage for callable objects without memory overhead. The `sigh` class (signal handler) manages collections of delegates and broadcasts events to them. The `sink` interface provides a safe way to connect and disconnect listeners. For higher-level event systems, see [Dispatchers and Emitters](#5.2). For component lifecycle signals specifically, see [Signals and Component Lifecycle](#3.5).

**Sources:** [src/entt/signal/delegate.hpp](), [src/entt/signal/sigh.hpp](), [src/entt/signal/fwd.hpp]()

---

## Delegate: Type-Erased Callable Wrapper

The `delegate<Ret(Args...)>` class is a lightweight, type-erased container for callable objects. Unlike `std::function`, delegates have no heap allocation overhead and store only a function pointer and an optional payload pointer.

### Supported Callable Types

```mermaid
graph TB
    Delegate["delegate&lt;Ret(Args...)&gt;"]
    
    Free["Free Functions<br/>void foo(int)"]
    Payload["Free Functions with Payload<br/>void foo(Data&, int)"]
    Bound["Bound Member Functions<br/>&MyClass::method"]
    Unbound["Unbound Member Functions<br/>&MyClass::method"]
    DataMember["Data Members<br/>&MyClass::value"]
    
    Delegate -->|"connect&lt;&foo&gt;()"| Free
    Delegate -->|"connect&lt;&foo&gt;(data)"| Payload
    Delegate -->|"connect&lt;&MyClass::method&gt;(instance)"| Bound
    Delegate -->|"connect&lt;&MyClass::method&gt;()"| Unbound
    Delegate -->|"connect&lt;&MyClass::value&gt;(instance)"| DataMember
    
    style Delegate fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/entt/signal/delegate.hpp:44-51](), [src/entt/signal/delegate.hpp:65-66]()

### Internal Structure

The delegate stores exactly two pointers:

| Field | Type | Purpose |
|-------|------|---------|
| `instance` | `const void*` | Pointer to object instance or payload |
| `fn` | `delegate_type*` | Function pointer to trampoline wrapper |

The function pointer `fn` has signature `Ret(const void*, Args...)` where the first parameter receives the `instance` pointer. Template metaprogramming generates optimal trampoline functions that unwrap the payload and invoke the target callable.

**Sources:** [src/entt/signal/delegate.hpp:67-68](), [src/entt/signal/delegate.hpp:283-285]()

### Connection Methods

```mermaid
graph LR
    subgraph "Connection API"
        C1["connect&lt;Candidate&gt;()"]
        C2["connect&lt;Candidate&gt;(instance)"]
        C3["connect(fn, payload)"]
    end
    
    subgraph "Free Functions"
        F1["No payload"]
        F2["With payload"]
    end
    
    subgraph "Member Functions"
        M1["Bound to instance"]
        M2["Unbound"]
    end
    
    subgraph "Manual"
        MAN["Custom function pointer"]
    end
    
    C1 --> F1
    C1 --> M2
    C2 --> F2
    C2 --> M1
    C3 --> MAN
```

**Sources:** [src/entt/signal/delegate.hpp:132-148](), [src/entt/signal/delegate.hpp:165-201](), [src/entt/signal/delegate.hpp:216-220]()

#### Free Function Connection

```cpp
// Free function: int power_of_two(const int&)
delegate<int(int)> del;
del.connect<&power_of_two>();
int result = del(3);  // Returns 9
```

**Sources:** [test/entt/signal/delegate.cpp:7-9](), [test/entt/signal/delegate.cpp:74]()

#### Member Function Connection

```cpp
struct Functor {
    int mul(int value) const { return value * data; }
    int data = 4;
};

Functor functor;
delegate<int(int)> del;

// Bound member function
del.connect<&Functor::mul>(functor);
int result = del(3);  // Returns 12

// Data member access
del.connect<&Functor::data>(functor);
int value = del();  // Returns 4
```

**Sources:** [test/entt/signal/delegate.cpp:27-39](), [test/entt/signal/delegate.cpp:121-128]()

#### Unbound Member Functions

Unbound member functions allow the instance to be passed as the first argument at invocation time:

```cpp
// Unbound: instance becomes first parameter
delegate<int(Functor*, int)> del;
del.connect<&Functor::mul>();
Functor functor;
int result = del(&functor, 3);  // Returns 12
```

**Sources:** [src/entt/signal/delegate.hpp:143-147](), [test/entt/signal/delegate.cpp:434-440]()

### Argument Handling and Type Deduction

The delegate implementation uses compile-time introspection to determine whether arguments should be consumed or passed through. When connecting a free function with payload where the payload is the first parameter, the delegate automatically adjusts the signature:

```cpp
// Function signature: int sum_with_ref(const int& payload, int value)
// Delegate signature: int(int)
const int data = 5;
delegate<int(int)> del;
del.connect<&sum_with_ref>(data);
del(10);  // Calls sum_with_ref(data, 10), returns 15
```

**Sources:** [src/entt/signal/delegate.hpp:70-96](), [test/entt/signal/delegate.cpp:11-13](), [test/entt/signal/delegate.cpp:156-168]()

---

## Signal Handler (sigh)

The `sigh<Ret(Args...), Allocator>` class manages a collection of delegates and provides mechanisms to broadcast events to all connected listeners.

### Core Architecture

```mermaid
graph TB
    subgraph "sigh Structure"
        SIGH["sigh&lt;void(Event&)&gt;"]
        CALLS["calls: vector&lt;delegate&lt;void(Event&)&gt;&gt;"]
    end
    
    subgraph "Operations"
        PUB["publish(event)<br/>Notify all delegates"]
        COLL["collect(collector, event)<br/>Gather return values"]
        SIZE["size() / empty()<br/>Query state"]
    end
    
    SIGH --> CALLS
    SIGH --> PUB
    SIGH --> COLL
    SIGH --> SIZE
    
    style SIGH fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CALLS fill:#e8f5e9,stroke:#333,stroke-width:1px
```

**Sources:** [src/entt/signal/sigh.hpp:53-59](), [src/entt/signal/sigh.hpp:218-220]()

### Publishing Events

The `publish` method invokes all connected delegates in reverse order (LIFO):

```cpp
sigh<void(int&)> signal;
// ... connect listeners ...

int value = 0;
signal.publish(value);  // All listeners invoked
```

The iteration happens in reverse to allow listeners to safely disconnect themselves during notification without invalidating the iteration.

**Sources:** [src/entt/signal/sigh.hpp:173-177]()

### Collecting Return Values

The `collect` method allows gathering results from listeners, with optional early termination:

```cpp
sigh<bool(int)> signal;
// ... connect listeners that return bool ...

// Collector that stops on first true
auto collector = [](bool result) -> bool {
    return result;  // Stop if true
};

signal.collect(collector, 42);
```

The collector function can:
- Return `void` to process all results without early exit
- Return `bool` where `true` stops iteration
- Take the listener's return value as a parameter (if not `void`)
- Take no parameters (called after each listener, useful for counting)

**Sources:** [src/entt/signal/sigh.hpp:179-216](), [test/entt/signal/sigh.cpp:243-275]()

### Signal Storage and Allocation

The signal handler uses a `std::vector` internally with a customizable allocator. This allows control over memory allocation strategies:

```cpp
// Custom allocator support
std::allocator<void> alloc;
sigh<void(int), std::allocator<void>> signal{alloc};
```

**Sources:** [src/entt/signal/sigh.hpp:57-59](), [src/entt/signal/sigh.hpp:77-78]()

---

## Sink: Connection Interface

The `sink<sigh<Ret(Args...), Allocator>>` class provides the interface for connecting and disconnecting listeners from a signal. This separation prevents accidental publishing by code that should only manage connections.

### Separation of Concerns

```mermaid
graph LR
    subgraph "Signal Owner"
        PRIV["Private sigh member<br/>class has control"]
    end
    
    subgraph "Public Interface"
        SINK["sink exposed via<br/>public method"]
    end
    
    subgraph "External Code"
        CONN["Can connect/disconnect"]
        NO_PUB["Cannot publish"]
    end
    
    PRIV -->|"get_sink()"| SINK
    SINK --> CONN
    SINK -.blocked.-> NO_PUB
    
    style PRIV fill:#ffe1e1,stroke:#333,stroke-width:2px
    style SINK fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [src/entt/signal/sigh.hpp:340-349](), [src/entt/signal/sigh.hpp:55]()

### Connection Operations

The sink provides template methods for connecting various callable types:

| Method | Purpose |
|--------|---------|
| `connect<Candidate>()` | Connect free function or unbound member |
| `connect<Candidate>(instance)` | Connect with object or payload |
| `disconnect<Candidate>()` | Disconnect specific free function |
| `disconnect<Candidate>(instance)` | Disconnect specific bound callable |
| `disconnect(instance_ptr)` | Disconnect all listeners using this instance |
| `disconnect()` | Disconnect all listeners |

**Sources:** [src/entt/signal/sigh.hpp:417-457](), [src/entt/signal/sigh.hpp:487-546]()

### Connection Example

```cpp
struct Listener {
    void on_event(int value) { /* ... */ }
};

sigh<void(int)> signal;
sink<sigh<void(int)>> connection{signal};
Listener listener;

// Connect member function
connection.connect<&Listener::on_event>(listener);

// Signal can now be published
signal.publish(42);

// Disconnect specific listener
connection.disconnect<&Listener::on_event>(listener);

// Or disconnect all listeners using this instance
connection.disconnect(&listener);
```

**Sources:** [test/entt/signal/sigh.cpp:94-138]()

### Connection Return Values

All `connect` methods return a `connection` object that can be used to disconnect later without keeping a reference to the sink:

```cpp
auto conn = connection.connect<&Listener::on_event>(listener);
// Later...
conn.release();  // Disconnects this specific listener
```

**Sources:** [src/entt/signal/sigh.hpp:417-428](), [test/entt/signal/sigh.cpp:296-315]()

---

## Connection Management

### The connection Class

The `connection` class is an opaque handle that allows disconnecting a listener without holding a reference to the original signal or sink. It stores:

- A `delegate<void(void*)>` that knows how to disconnect
- A `void*` pointer to the signal

```mermaid
graph TB
    subgraph "connection Object"
        DISC["disconnect:<br/>delegate&lt;void(void*)&gt;"]
        SIG["signal: void*"]
    end
    
    subgraph "Operations"
        REL["release()<br/>Disconnect and reset"]
        BOOL["operator bool()<br/>Check validity"]
    end
    
    subgraph "Implementation"
        SINK_REL["sink::release&lt;Candidate&gt;<br/>Static disconnect function"]
    end
    
    DISC --> SINK_REL
    SIG --> SINK_REL
    DISC --> REL
    DISC --> BOOL
    
    style DISC fill:#fff4e1,stroke:#333,stroke-width:1px
    style SIG fill:#fff4e1,stroke:#333,stroke-width:1px
```

**Sources:** [src/entt/signal/sigh.hpp:229-260](), [src/entt/signal/sigh.hpp:365-373]()

### Creating Connections

When a sink connects a listener, it creates a connection object that wraps a static member function capable of disconnecting that specific listener:

```cpp
template<auto Candidate, typename Type>
connection sink::connect(Type& instance) {
    // ... add delegate to signal ...
    
    delegate<void(void*)> conn{};
    conn.template connect<&release<Candidate, Type&>>(instance);
    return {conn, signal};
}
```

The `release` static function is a template instantiation that knows how to disconnect the specific candidate/instance pair.

**Sources:** [src/entt/signal/sigh.hpp:446-457](), [src/entt/signal/sigh.hpp:365-373]()

### Scoped Connection (RAII)

The `scoped_connection` struct provides RAII-style connection management, automatically disconnecting when it goes out of scope:

```cpp
{
    scoped_connection conn = sink.connect<&Listener::on_event>(listener);
    signal.publish(1);  // Listener is called
}  // conn destructor disconnects

signal.publish(2);  // Listener NOT called
```

Key characteristics:
- Move-only (copy constructor/assignment deleted)
- Automatically calls `release()` in destructor
- Can be manually released early via `release()`
- Can be moved to transfer ownership

**Sources:** [src/entt/signal/sigh.hpp:271-338](), [test/entt/signal/sigh.cpp:317-337]()

### Move Semantics

Scoped connections can be moved to transfer ownership:

```cpp
scoped_connection outer = sink.connect<&Listener::on_event>(listener);

{
    scoped_connection inner{std::move(outer)};
    // outer is now invalid
    // inner owns the connection
}  // Connection released here

// outer is still invalid after inner's destruction
```

**Sources:** [src/entt/signal/sigh.hpp:289-310](), [test/entt/signal/sigh.cpp:339-389]()

---

## Internal Implementation Details

### Delegate Storage Layout

The delegate class has exactly two pointers, making it the same size as a typical fat pointer:

```
+------------------+------------------+
|   instance ptr   |    fn ptr        |
| (void*)          | (Ret(*)(void*,   |
|                  |  Args...))       |
+------------------+------------------+
    8 bytes             8 bytes
         (on 64-bit systems)
```

This layout ensures delegates have minimal overhead compared to raw function pointers.

**Sources:** [src/entt/signal/delegate.hpp:283-285]()

### Signal Handler Disconnect Implementation

The sink's `disconnect_if` method uses a backward iteration strategy to safely remove elements:

```cpp
void disconnect_if(Func callback) {
    auto& ref = signal_or_assert();
    
    for(auto pos = ref.calls.size(); pos; --pos) {
        if(auto& elem = ref.calls[pos - 1u]; callback(elem)) {
            elem = std::move(ref.calls.back());
            ref.calls.pop_back();
        }
    }
}
```

This approach:
- Iterates backwards to maintain valid indices
- Uses move semantics to avoid copies
- Allows O(1) removal by swapping with the back element

**Sources:** [src/entt/signal/sigh.hpp:375-385]()

### Argument Offset Detection

The delegate's `wrap` functions use compile-time detection to determine whether arguments need to be shifted:

```cpp
constexpr auto offset = !std::is_invocable_r_v<Ret, decltype(Candidate), 
    type_list_element_t<Index, type_list<Args...>>...> 
    * (sizeof...(Args) - sizeof...(Index));
```

This calculation:
- Tests if the candidate is directly invocable with the delegate's arguments
- If not, calculates an offset to skip leading arguments
- Enables automatic payload injection without runtime overhead

**Sources:** [src/entt/signal/delegate.hpp:74-75](), [src/entt/signal/delegate.hpp:84-85]()

---

## Usage Patterns

### Observer Pattern Implementation

```cpp
class Subject {
private:
    sigh<void(int)> on_change;
    
public:
    auto observer() {
        return sink{on_change};
    }
    
    void notify(int value) {
        on_change.publish(value);
    }
};

struct Observer {
    void handle_change(int value) { /* ... */ }
};

Subject subject;
Observer observer;
auto conn = subject.observer().connect<&Observer::handle_change>(observer);
subject.notify(42);
```

**Sources:** [src/entt/signal/sigh.hpp:340-354]()

### Voting/Consensus Collection

```cpp
sigh<bool(const Proposal&)> voting_signal;
// ... connect voters ...

int approvals = 0;
voting_signal.collect([&approvals](bool vote) {
    if(vote) ++approvals;
}, proposal);

bool passed = approvals >= threshold;
```

**Sources:** [src/entt/signal/sigh.hpp:44-48](), [src/entt/signal/sigh.hpp:193-216]()

### Self-Disconnecting Listeners

Listeners can safely disconnect themselves during notification:

```cpp
void one_shot_handler(entt::sigh<void(int&)>& signal, const int& data) {
    entt::sink sink{signal};
    sink.connect<&listener_function>();
    sink.disconnect<&one_shot_handler>(signal);
}

sink.connect<&listener_function>();
sink.connect<&one_shot_handler>(signal);
signal.publish(value);  // one_shot_handler disconnects itself after first call
```

The reverse iteration order in `publish` ensures this is safe.

**Sources:** [test/entt/signal/sigh.cpp:50-54](), [test/entt/signal/sigh.cpp:481-505]()

---

## Performance Characteristics

### Delegate Performance

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Construction | O(1) | Two pointer assignments |
| Connection | O(1) | Template instantiation at compile time |
| Invocation | O(1) | Single indirect call through function pointer |
| Comparison | O(1) | Two pointer comparisons |
| Memory | 16 bytes | Two pointers (64-bit systems) |

**Sources:** [src/entt/signal/delegate.hpp:283-285]()

### Signal Handler Performance

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Connect | O(1) amortized | Vector push_back |
| Disconnect specific | O(n) | Linear search, then O(1) removal |
| Disconnect all | O(n) | Clear vector |
| Publish | O(n) | Invoke each delegate once |
| Collect | O(n) or less | Early termination possible |

The signal handler trades disconnect performance for optimal publish performance, as publishing typically occurs more frequently than connection changes.

**Sources:** [src/entt/signal/sigh.hpp:173-177](), [src/entt/signal/sigh.hpp:375-385]()

### Memory Overhead

```mermaid
graph LR
    subgraph "sigh Memory Layout"
        VEC["std::vector<br/>24 bytes overhead"]
        DEL1["delegate 16 bytes"]
        DEL2["delegate 16 bytes"]
        DEL3["delegate 16 bytes"]
        DELN["..."]
    end
    
    VEC --> DEL1
    VEC --> DEL2
    VEC --> DEL3
    VEC --> DELN
```

Total memory: 24 bytes (vector) + 16 bytes × number of delegates

**Sources:** [src/entt/signal/sigh.hpp:218-220]()

---

## Type Safety and Compile-Time Checking

All connections are validated at compile time. Attempting to connect an incompatible callable results in a compilation error:

```cpp
sigh<void(int)> signal;
sink s{signal};

// OK: Compatible signature
void handler(int value) { }
s.connect<&handler>();

// Compile error: Incompatible signature
void wrong_handler(float value) { }
s.connect<&wrong_handler>();  // ❌ Error
```

The delegate's template metaprogramming ensures type safety without runtime overhead.

**Sources:** [src/entt/signal/delegate.hpp:139-147](), [src/entt/signal/delegate.hpp:169-176]()

---

# Page: Dispatchers and Emitters

# Dispatchers and Emitters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/signal/delegate.hpp
- src/entt/signal/dispatcher.hpp
- src/entt/signal/emitter.hpp
- src/entt/signal/fwd.hpp
- src/entt/signal/sigh.hpp
- test/entt/signal/delegate.cpp
- test/entt/signal/dispatcher.cpp
- test/entt/signal/emitter.cpp
- test/entt/signal/sigh.cpp

</details>



This page covers EnTT's event queuing and publishing mechanisms. The `basic_dispatcher` provides centralized event queue management with dual-mode operation (immediate trigger or deferred enqueue), while the `emitter` class template provides a CRTP-based pattern for creating custom event publishers. For information about the underlying signal connection mechanism, see [Delegates and Signal Handlers](#5.1).

## Overview

EnTT provides two complementary approaches for event handling:

- **Dispatcher**: A centralized event queue manager that can either trigger events immediately or enqueue them for batch processing
- **Emitter**: A CRTP base class for creating custom event publishers that pass self-references to listeners

Both systems build on top of the `sigh` signal handler infrastructure covered in [page 5.1](#5.1), but provide higher-level patterns for event-driven architectures.

Sources: [src/entt/signal/dispatcher.hpp:93-107](), [src/entt/signal/emitter.hpp:16-34]()

## Basic Dispatcher Architecture

The `basic_dispatcher` template class provides a type-indexed event queue system. It maintains separate queues for each event type and supports both immediate and deferred event processing.

### Core Components

```mermaid
graph TB
    subgraph "basic_dispatcher Public API"
        SINK["sink&lt;Type&gt;()<br/>Returns sink for connections"]
        TRIGGER["trigger&lt;Type&gt;(event)<br/>Immediate dispatch"]
        ENQUEUE["enqueue&lt;Type&gt;(args...)<br/>Queue for later"]
        UPDATE["update()<br/>Process all queues"]
        CLEAR["clear()<br/>Discard queued events"]
    end
    
    subgraph "Internal Storage"
        POOLS["compressed_pair<br/>dense_map<id_type, shared_ptr<handler>>"]
        HANDLER1["dispatcher_handler<EventA>"]
        HANDLER2["dispatcher_handler<EventB>"]
    end
    
    subgraph "dispatcher_handler<Type>"
        SIGNAL["sigh<void(Type &)><br/>Signal for listeners"]
        EVENTS["vector<Type><br/>Event queue"]
        PUBLISH["publish()<br/>Emit all queued"]
        BUCKET["bucket()<br/>Returns sink"]
    end
    
    SINK --> BUCKET
    TRIGGER --> SIGNAL
    ENQUEUE --> EVENTS
    UPDATE --> PUBLISH
    CLEAR --> EVENTS
    
    POOLS --> HANDLER1
    POOLS --> HANDLER2
    HANDLER1 --> SIGNAL
    HANDLER1 --> EVENTS
    HANDLER2 --> SIGNAL
    HANDLER2 --> EVENTS
```

**Dispatcher Internal Architecture**

The dispatcher maintains a `dense_map` that maps type identifiers to handler objects. Each `dispatcher_handler<Type>` instance manages both a signal for immediate emission and a queue for deferred events.

Sources: [src/entt/signal/dispatcher.hpp:107-119](), [src/entt/signal/dispatcher.hpp:31-88]()

### Dual-Mode Operation

The dispatcher supports two distinct event processing modes:

| Mode | Method | Behavior | Use Case |
|------|--------|----------|----------|
| **Immediate** | `trigger<Type>(event)` | Synchronously invokes all connected listeners | Real-time event handling, critical notifications |
| **Deferred** | `enqueue<Type>(args...)` | Adds event to queue, processes on `update()` | Batch processing, frame-based systems, avoiding mid-iteration mutations |

```mermaid
sequenceDiagram
    participant User
    participant Dispatcher
    participant Handler["dispatcher_handler<T>"]
    participant Signal["sigh<void(T&)>"]
    participant Listeners
    
    Note over User,Listeners: Immediate Mode - trigger()
    User->>Dispatcher: trigger<Event>(value)
    Dispatcher->>Handler: trigger(value)
    Handler->>Signal: publish(value)
    Signal->>Listeners: listener1(value)
    Signal->>Listeners: listener2(value)
    
    Note over User,Listeners: Deferred Mode - enqueue() + update()
    User->>Dispatcher: enqueue<Event>(args)
    Dispatcher->>Handler: enqueue(args)
    Handler->>Handler: events.push_back(Event{args})
    
    User->>Dispatcher: enqueue<Event>(more_args)
    Dispatcher->>Handler: enqueue(more_args)
    Handler->>Handler: events.push_back(Event{more_args})
    
    User->>Dispatcher: update()
    Dispatcher->>Handler: publish()
    
    loop For each queued event
        Handler->>Signal: publish(events[i])
        Signal->>Listeners: listener1(events[i])
        Signal->>Listeners: listener2(events[i])
    end
    
    Handler->>Handler: events.clear() processed events
```

**Dispatcher Event Processing Flow**

Sources: [src/entt/signal/dispatcher.hpp:268-287](), [src/entt/signal/dispatcher.hpp:289-331](), [src/entt/signal/dispatcher.hpp:379-389]()

### Connection Management

Listeners connect to dispatcher event queues through the `sink` interface:

```cpp
// Connect a listener
auto sink = dispatcher.sink<MyEvent>();
sink.connect<&MyClass::handler>(instance);

// Trigger immediate dispatch
dispatcher.trigger<MyEvent>(/* args */);

// Enqueue for batch processing
dispatcher.enqueue<MyEvent>(/* args */);

// Process all queued events
dispatcher.update();
```

The `sink<Type>()` method returns a temporary sink object that provides the connection interface documented in [page 5.1](#5.1). The dispatcher creates the underlying `dispatcher_handler<Type>` lazily on first access.

Sources: [src/entt/signal/dispatcher.hpp:244-266](), [src/entt/signal/dispatcher.hpp:120-131]()

### Named Event Queues

The dispatcher supports multiple independent queues for the same event type, identified by `id_type` values:

```cpp
using namespace entt::literals;

// Default queue
dispatcher.sink<Event>().connect<&handler>(obj);
dispatcher.trigger<Event>(data);

// Named queue using custom identifier
dispatcher.sink<Event>("physics"_hs).connect<&physics_handler>(sys);
dispatcher.trigger("physics"_hs, Event{data});

// Update specific queue
dispatcher.update<Event>("physics"_hs);
```

This allows logical separation of event streams while reusing the same event types.

Sources: [src/entt/signal/dispatcher.hpp:224-228](), [src/entt/signal/dispatcher.hpp:278-287](), [test/entt/signal/dispatcher.cpp:152-185]()

### Memory Management

The dispatcher uses `std::shared_ptr` to manage handler lifetime and supports custom allocators:

```cpp
template<typename Allocator>
class basic_dispatcher {
    using mapped_type = std::shared_ptr<internal::basic_dispatcher_handler>;
    using container_type = dense_map<key_type, mapped_type, ...>;
    // ...
};

// Usage with custom allocator
std::allocator<void> alloc;
basic_dispatcher<std::allocator<void>> dispatcher{alloc};
```

The use of `shared_ptr` provides type-erased storage for handlers of different event types within the same container.

Sources: [src/entt/signal/dispatcher.hpp:112-118](), [src/entt/signal/dispatcher.hpp:145-159]()

## Emitter CRTP Pattern

The `emitter` class template uses the Curiously Recurring Template Pattern (CRTP) to create event publishers that automatically pass self-references to listeners.

### CRTP Structure

```mermaid
graph TB
    subgraph "User Code"
        DERIVED["class MyEmitter :<br/>public emitter<MyEmitter>"]
    end
    
    subgraph "emitter<Derived> Base"
        ON["on<Type>(func)<br/>Register listener"]
        PUBLISH["publish<Type>(event)<br/>Emit event"]
        ERASE["erase<Type>()<br/>Remove listener"]
        HANDLERS["dense_map<id_type,<br/>function<void(void*)>>"]
    end
    
    subgraph "Listener Signature"
        LISTENER["void(Event&, Derived&)<br/>Receives event + emitter reference"]
    end
    
    DERIVED --|inherits| ON
    DERIVED --|inherits| PUBLISH
    DERIVED --|inherits| ERASE
    ON --> HANDLERS
    PUBLISH --> HANDLERS
    PUBLISH --> LISTENER
    
    style DERIVED fill:#f9f9f9,stroke:#333
    style LISTENER fill:#f9f9f9,stroke:#333
```

**Emitter CRTP Architecture**

The key feature is that listeners receive both the event and a reference to the derived emitter type:

```cpp
struct GameEmitter : emitter<GameEmitter> {
    int game_state = 0;
};

struct PlayerEvent { int player_id; };

// Listener receives both event and emitter reference
void handler(PlayerEvent& event, GameEmitter& emitter) {
    // Can access emitter's state and methods
    if (emitter.game_state == ACTIVE) {
        // process event
    }
}

GameEmitter emitter;
emitter.on<PlayerEvent>(handler);
emitter.publish(PlayerEvent{42});
```

Sources: [src/entt/signal/emitter.hpp:16-34](), [src/entt/signal/emitter.hpp:125-142]()

### Internal Implementation

The emitter stores type-erased function wrappers that capture the listener and perform the type conversions:

```mermaid
graph LR
    subgraph "Registration - on<Type>(func)"
        FUNC["std::function<<br/>void(Event&, Derived&)>"]
        WRAPPER["lambda captures func<br/>[func, this](void* value)"]
        STORE["handlers[type_id<Type>]<br/>= wrapper"]
    end
    
    subgraph "Publication - publish<Type>(event)"
        CHECK["handlers.contains(type_id)?"]
        INVOKE"handlers[type_id"]
        UNWRAP["Wrapper casts void*<br/>calls func(event, *this)"]
    end
    
    FUNC --> WRAPPER
    WRAPPER --> STORE
    CHECK --> INVOKE
    INVOKE --> UNWRAP
```

**Emitter Handler Registration and Invocation**

The wrapper lambda performs the necessary conversions:
1. Captures the user's listener function and the `this` pointer
2. Accepts a `void*` for type erasure
3. Casts back to the actual event type
4. Invokes the listener with the event and `static_cast<Derived&>(*this)`

Sources: [src/entt/signal/emitter.hpp:137-142](), [src/entt/signal/emitter.hpp:125-130]()

### Lifecycle Operations

The emitter provides methods to manage listeners:

| Method | Purpose | Effect |
|--------|---------|--------|
| `on<Type>(func)` | Register listener | Replaces any existing listener for `Type` |
| `publish<Type>(event)` | Emit event | Invokes listener if registered, no-op otherwise |
| `erase<Type>()` | Unregister listener | Removes listener for `Type` |
| `clear()` | Unregister all | Removes all listeners |
| `contains<Type>()` | Check registration | Returns true if listener exists for `Type` |
| `empty()` | Check if any listeners | Returns true if no listeners registered |

Note that `on<Type>()` uses `insert_or_assign`, so registering a new listener replaces any previous one for that event type. Only one listener per event type is supported.

Sources: [src/entt/signal/emitter.hpp:137-142](), [src/entt/signal/emitter.hpp:148-151](), [src/entt/signal/emitter.hpp:153-156](), [src/entt/signal/emitter.hpp:163-166]()

## Comparison: Dispatcher vs Emitter

```mermaid
graph TB
    subgraph "Dispatcher Characteristics"
        D1["Centralized event hub"]
        D2["Multiple listeners per event"]
        D3["Queue-based + immediate modes"]
        D4["Global/shared instance pattern"]
        D5["Type-indexed storage"]
    end
    
    subgraph "Emitter Characteristics"
        E1["Per-object event source"]
        E2["Single listener per event type"]
        E3["Immediate-only dispatch"]
        E4["CRTP inheritance pattern"]
        E5["Passes self-reference"]
    end
    
    subgraph "Common Foundation"
        C1["Built on delegate/sigh"]
        C2["Type-safe event handling"]
        C3["Custom allocator support"]
    end
    
    D1 -.-> C1
    D2 -.-> C1
    D3 -.-> C1
    E1 -.-> C1
    E2 -.-> C1
    E3 -.-> C1
    
    D5 --> C2
    E4 --> C2
    
    D4 --> C3
    E4 --> C3
```

**Architectural Differences: Dispatcher vs Emitter**

### When to Use Each

**Use `basic_dispatcher` when:**
- You need centralized event management
- Multiple listeners should respond to each event
- Deferred/batch event processing is required (e.g., frame-based updates)
- Events should be decoupled from their sources
- You want to avoid mid-iteration collection modifications

**Use `emitter` when:**
- Each object should be its own event source
- Listeners need access to the emitting object's state
- Immediate-only dispatch is sufficient
- You want tight coupling between emitter and listener
- One listener per event type is acceptable

Sources: [src/entt/signal/dispatcher.hpp:93-107](), [src/entt/signal/emitter.hpp:16-34]()

## Type Safety and Error Handling

Both systems are fully type-safe at compile time:

```cpp
// Dispatcher: Event type must match
dispatcher.sink<EventA>().connect<&handler_a>(obj);
dispatcher.trigger<EventA>(data);  // OK
// dispatcher.trigger<EventB>(data);  // Compile error if handler_a expects EventA

// Emitter: Listener signature must match
struct E : emitter<E> {};
E e;
e.on<Event>([](Event& evt, E& emitter) { /* OK */ });
// e.on<Event>([](WrongType& evt, E& em) { /* Compile error */ });
```

Runtime behavior:

- **Dispatcher**: Publishing to a type with no listeners is a no-op. Queued events persist until `update()` or `clear()`.
- **Emitter**: Publishing to a type with no listener is a no-op (checked with `contains()`).

Sources: [src/entt/signal/dispatcher.hpp:268-287](), [src/entt/signal/emitter.hpp:125-130]()

## Advanced Usage

### Dispatcher: Disconnecting All Events from an Instance

The dispatcher provides a convenience method to disconnect all events associated with an object:

```cpp
MySystem system;
dispatcher.sink<EventA>().connect<&MySystem::handle_a>(system);
dispatcher.sink<EventB>().connect<&MySystem::handle_b>(system);

// Disconnect system from all event types
dispatcher.disconnect(system);
```

This iterates through all handler pools and removes connections matching the given pointer.

Sources: [src/entt/signal/dispatcher.hpp:334-355]()

### Emitter: Dynamic Handler Replacement

Since `on<Type>()` replaces existing handlers, you can dynamically change behavior:

```cpp
struct StateMachine : emitter<StateMachine> {
    void enter_state_a() {
        on<InputEvent>([](InputEvent& e, StateMachine& sm) {
            // State A input handling
        });
    }
    
    void enter_state_b() {
        on<InputEvent>([](InputEvent& e, StateMachine& sm) {
            // State B input handling (replaces State A handler)
        });
    }
};
```

Sources: [src/entt/signal/emitter.hpp:137-142]()

### Event Queue Size Monitoring

The dispatcher exposes queue size information:

```cpp
// Size of specific event queue
auto event_count = dispatcher.size<MyEvent>();

// Total events across all queues
auto total_events = dispatcher.size();
```

This is useful for monitoring event backlog and debugging event flow.

Sources: [src/entt/signal/dispatcher.hpp:218-242]()

## Implementation Details

### Dispatcher Handler Type Erasure

The dispatcher uses a two-level type erasure strategy:

1. **Virtual interface**: `basic_dispatcher_handler` provides pure virtual methods (`publish()`, `disconnect()`, `clear()`, `size()`)
2. **Template implementation**: `dispatcher_handler<Type>` implements the interface for each specific event type
3. **Shared pointer storage**: Handlers stored as `std::shared_ptr<basic_dispatcher_handler>` in `dense_map`

This allows the dispatcher to store handlers for different event types in the same container while maintaining type safety within each handler.

Sources: [src/entt/signal/dispatcher.hpp:23-29](), [src/entt/signal/dispatcher.hpp:31-88](), [src/entt/signal/dispatcher.hpp:112-114]()

### Emitter Function Object Storage

The emitter stores listeners as `std::function<void(void*)>` in a `dense_map<id_type, mapped_type>`:

```cpp
using mapped_type = std::function<void(void *)>;
using container_type = dense_map<key_type, mapped_type, ...>;
```

The lambda wrapper created in `on<Type>()` captures:
- The user's `std::function<void(Type&, Derived&)>` listener
- The `this` pointer to the emitter base class

When invoked, it casts the `void*` back to `Type*` and the base `this` to `Derived&`.

Sources: [src/entt/signal/emitter.hpp:37-42](), [src/entt/signal/emitter.hpp:137-142]()

### Allocator Support

Both systems support custom allocators throughout their implementation:

```cpp
template<typename Allocator>
class basic_dispatcher { /* ... */ };

template<typename Derived, typename Allocator>  
class emitter { /* ... */ };

// Default std::allocator<void>
using dispatcher = basic_dispatcher<>;
```

The allocator is propagated to internal containers (`dense_map`, `vector`) through allocator traits rebinding.

Sources: [src/entt/signal/dispatcher.hpp:107](), [src/entt/signal/emitter.hpp:35-46](), [src/entt/signal/fwd.hpp:27-28]()

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/core.md
- src/entt/config/config.h
- src/entt/core/any.hpp
- src/entt/core/hashed_string.hpp
- src/entt/core/type_info.hpp
- src/entt/core/type_traits.hpp
- src/entt/entity/entity.hpp
- test/entt/core/any.cpp
- test/entt/core/hashed_string.cpp
- test/entt/core/type_info.cpp
- test/entt/core/type_traits.cpp
- test/entt/entity/entity.cpp
- test/example/custom_identifier.cpp

</details>



The Core Utilities system provides fundamental infrastructure that supports the entire EnTT framework. This includes type identification and hashing systems, compile-time string utilities, configuration management, and foundational data structures. These utilities enable compile-time type operations, runtime type introspection, and efficient resource management throughout the library.

For information about meta-programming type traits used specifically for entity identifiers, see [Type System](#6.1). For runtime reflection capabilities, see [Meta Reflection System](#4). For signal handling and event systems, see [Signal and Event System](#5).

## Type Identification System

EnTT's type identification system provides both compile-time and runtime mechanisms for uniquely identifying C++ types. This system forms the backbone of the ECS's component storage and retrieval mechanisms.

### Type System Architecture

```mermaid
graph TB
    subgraph "Compile-Time Type Operations"
        TYPE_INDEX["type_index&lt;Type&gt;"<br/>"Sequential identifier generation"]
        TYPE_HASH["type_hash&lt;Type&gt;"<br/>"Hash-based type identification"]
        TYPE_NAME["type_name&lt;Type&gt;"<br/>"Human-readable type names"]
    end
    
    subgraph "Runtime Type Information"
        TYPE_INFO["type_info"<br/>"Unified type descriptor"]
        TYPE_ID_FUNC["type_id&lt;Type&gt;()"<br/>"Global type info instances"]
    end
    
    subgraph "Internal Implementation"
        INTERNAL_INDEX["internal::type_index"<br/>"Global counter management"]
        PRETTY_FUNCTION["ENTT_PRETTY_FUNCTION"<br/>"Compiler-specific introspection"]
        STRIPPED_NAME["stripped_type_name&lt;Type&gt;"<br/>"Name extraction from signatures"]
    end
    
    TYPE_INDEX --> INTERNAL_INDEX
    TYPE_HASH --> PRETTY_FUNCTION
    TYPE_NAME --> STRIPPED_NAME
    TYPE_INFO --> TYPE_INDEX
    TYPE_INFO --> TYPE_HASH
    TYPE_INFO --> TYPE_NAME
    TYPE_ID_FUNC --> TYPE_INFO
    
    STRIPPED_NAME --> PRETTY_FUNCTION
```

Sources: [src/entt/core/type_info.hpp:75-278]()

The `type_info` struct serves as a unified descriptor that combines sequential indexing, hash-based identification, and human-readable names for any type. It automatically strips cv-qualifiers and reference types to ensure consistent identification across different type contexts.

### Type Index Generation

```mermaid
graph LR
    subgraph "Sequential ID Generation"
        GLOBAL_COUNTER["internal::type_index::next()"<br/>"Atomic counter increment"]
        STATIC_STORAGE["static const id_type value"<br/>"Per-type storage"]
    end
    
    subgraph "Type-Specific Access"
        TYPE_INDEX_T["type_index&lt;int&gt;::value()"<br/>"Returns: 42"]
        TYPE_INDEX_U["type_index&lt;char&gt;::value()"<br/>"Returns: 43"]
    end
    
    GLOBAL_COUNTER --> STATIC_STORAGE
    STATIC_STORAGE --> TYPE_INDEX_T
    STATIC_STORAGE --> TYPE_INDEX_U
```

Sources: [src/entt/core/type_info.hpp:17-22](), [src/entt/core/type_info.hpp:79-94]()

The `type_index<Type>` template generates unique sequential identifiers for each type. The implementation uses a global atomic counter managed by `internal::type_index::next()` to ensure thread-safe ID assignment. Each type's ID is stored in static storage, ensuring consistent values across program execution.

### Hash-Based Type Identification

The `type_hash<Type>` system provides compile-time type hashing when compiler introspection is available, falling back to sequential IDs otherwise. This enables efficient type lookups in hash-based containers.

| Compiler Support | Hash Method | Implementation |
|------------------|-------------|----------------|
| GCC/Clang | `__PRETTY_FUNCTION__` | FNV-1a hash of mangled name |
| MSVC | `__FUNCSIG__` | FNV-1a hash of function signature |
| Others | Sequential fallback | Uses `type_index<Type>::value()` |

Sources: [src/entt/core/type_info.hpp:100-119](), [src/entt/config/config.h:87-95]()

### Type Name Extraction

```mermaid
graph TB
    subgraph "Compiler-Specific Extraction"
        PRETTY_FUNC["ENTT_PRETTY_FUNCTION"<br/>"__PRETTY_FUNCTION__ or __FUNCSIG__"]
        FIND_PREFIX["find_first_of(ENTT_PRETTY_FUNCTION_PREFIX)"<br/>"Locate type name start"]
        FIND_SUFFIX["find_last_of(ENTT_PRETTY_FUNCTION_SUFFIX)"<br/>"Locate type name end"]
    end
    
    subgraph "Name Processing"
        STRIPPED["stripped_type_name&lt;Type&gt;()"<br/>"Extract substring"]
        CONSTEXPR_PATH["constexpr path"<br/>"Compile-time extraction"]
        RUNTIME_PATH["runtime path"<br/>"Static storage caching"]
    end
    
    PRETTY_FUNC --> FIND_PREFIX
    FIND_PREFIX --> FIND_SUFFIX
    FIND_SUFFIX --> STRIPPED
    STRIPPED --> CONSTEXPR_PATH
    STRIPPED --> RUNTIME_PATH
```

Sources: [src/entt/core/type_info.hpp:25-31](), [src/entt/core/type_info.hpp:34-55]()

The type name extraction system parses compiler-generated function signatures to extract clean type names. It handles both compile-time constant expressions and runtime scenarios with static caching for performance.

## Hashed String System

The hashed string system provides zero-overhead compile-time string hashing using the FNV-1a algorithm. This enables efficient string-based lookups with minimal runtime cost.

### Hashed String Architecture

```mermaid
graph TB
    subgraph "FNV-1a Algorithm Parameters"
        FNV_PARAMS_32["fnv_1a_params&lt;uint32_t&gt;"<br/>"offset: 2166136261"<br/>"prime: 16777619"]
        FNV_PARAMS_64["fnv_1a_params&lt;uint64_t&gt;"<br/>"offset: 14695981039346656037"<br/>"prime: 1099511628211"]
    end
    
    subgraph "Basic Implementation"
        BASIC_HASHED["basic_hashed_string&lt;Char&gt;"<br/>"Template base class"]
        INTERNAL_BASE["internal::basic_hashed_string&lt;Char&gt;"<br/>"Storage: repr, hash, length"]
    end
    
    subgraph "Type Aliases"
        HASHED_STRING["hashed_string"<br/>"basic_hashed_string&lt;char&gt;"]
        HASHED_WSTRING["hashed_wstring"<br/>"basic_hashed_string&lt;wchar_t&gt;"]
    end
    
    subgraph "Compile-Time Literals"
        LITERAL_HS["operator\"\"_hs"<br/>"\"hello\"_hs"]
        LITERAL_HWS["operator\"\"_hws"<br/>"L\"hello\"_hws"]
    end
    
    BASIC_HASHED --> INTERNAL_BASE
    BASIC_HASHED --> FNV_PARAMS_32
    BASIC_HASHED --> FNV_PARAMS_64
    HASHED_STRING --> BASIC_HASHED
    HASHED_WSTRING --> BASIC_HASHED
    LITERAL_HS --> HASHED_STRING
    LITERAL_HWS --> HASHED_WSTRING
```

Sources: [src/entt/core/hashed_string.hpp:13-40](), [src/entt/core/hashed_string.hpp:57-197](), [src/entt/core/hashed_string.hpp:294-313]()

### Hash Computation Process

The FNV-1a algorithm implementation iterates through each character, applying XOR and multiplication operations to produce a consistent hash value:

```mermaid
graph LR
    subgraph "Hash Computation Flow"
        INIT["Initialize with FNV offset"]
        CHAR["For each character"]
        XOR["hash ^= char"]
        MULT["hash *= FNV prime"]
        NEXT["Next character"]
    end
    
    INIT --> CHAR
    CHAR --> XOR
    XOR --> MULT
    MULT --> NEXT
    NEXT --> CHAR
```

Sources: [src/entt/core/hashed_string.hpp:118-159]()

The `basic_hashed_string` class supports multiple construction patterns:
- Array literals: `hashed_string{"literal"}`
- String view with length: `hashed_string{ptr, length}`
- Explicit wrapper: `hashed_string{const_wrapper{ptr}}`
- User-defined literals: `"text"_hs` and `L"text"_hws`

## Configuration System

The configuration system manages compile-time options and platform-specific adaptations across the entire EnTT framework.

### Configuration Options

| Macro | Default | Purpose |
|-------|---------|---------|
| `ENTT_ID_TYPE` | `std::uint32_t` | Base type for entity and type identifiers |
| `ENTT_SPARSE_PAGE` | 4096 | Page size for sparse set structures |
| `ENTT_PACKED_PAGE` | 1024 | Page size for packed arrays |
| `ENTT_USE_ATOMIC` | undefined | Enable atomic operations for thread safety |
| `ENTT_DISABLE_ASSERT` | undefined | Disable assertion macros |
| `ENTT_NO_ETO` | undefined | Disable Empty Type Optimization |
| `ENTT_STANDARD_CPP` | undefined | Disable compiler-specific extensions |

Sources: [src/entt/config/config.h:39-96]()

### Exception and Assertion Handling

The configuration system provides conditional compilation for exception handling and assertions:

```mermaid
graph TB
    subgraph "Exception Handling"
        CPP_EXCEPTIONS["__cpp_exceptions defined"]
        ENTT_NOEXCEPTION["ENTT_NOEXCEPTION defined"]
        THROW_ENABLED["ENTT_THROW = throw"]
        THROW_DISABLED["ENTT_THROW = (empty)"]
    end
    
    subgraph "Assertion System"
        DISABLE_ASSERT["ENTT_DISABLE_ASSERT"]
        ASSERT_ENABLED["ENTT_ASSERT(condition, msg)"]
        ASSERT_DISABLED["ENTT_ASSERT = (void(0))"]
    end
    
    CPP_EXCEPTIONS --> THROW_ENABLED
    ENTT_NOEXCEPTION --> THROW_DISABLED
    DISABLE_ASSERT --> ASSERT_DISABLED
    ASSERT_DISABLED -.-> ASSERT_ENABLED
```

Sources: [src/entt/config/config.h:8-18](), [src/entt/config/config.h:54-67]()

## Integration with ECS System

The core utilities integrate seamlessly with EnTT's ECS architecture to provide type-safe component management and efficient entity operations.

### Type System Integration Points

```mermaid
graph TB
    subgraph "ECS Components"
        REGISTRY["basic_registry"]
        STORAGE["basic_storage&lt;Component&gt;"]
        SPARSE_SET["basic_sparse_set"]
    end
    
    subgraph "Type Utilities"
        TYPE_INFO_COMP["type_info for Component types"]
        TYPE_ID_COMP["type_id&lt;Component&gt;()"]
        HASHED_KEYS["hashed_string keys"]
    end
    
    subgraph "Runtime Operations"
        COMPONENT_LOOKUP["Component type lookup"]
        STORAGE_SELECTION["Storage container selection"]
        TYPE_ERASURE_SUPPORT["Meta system integration"]
    end
    
    REGISTRY --> TYPE_INFO_COMP
    STORAGE --> TYPE_ID_COMP
    SPARSE_SET --> HASHED_KEYS
    TYPE_INFO_COMP --> COMPONENT_LOOKUP
    TYPE_ID_COMP --> STORAGE_SELECTION
    HASHED_KEYS --> TYPE_ERASURE_SUPPORT
```

Sources: [src/entt/core/type_info.hpp:259-274]()

The `type_id<Type>()` function provides global access to consistent `type_info` instances, ensuring that component types are identified uniformly across the entire ECS system. This enables the registry to maintain type-safe storage containers while supporting both compile-time and runtime component access patterns.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/config/config.h
- src/entt/core/hashed_string.hpp
- src/entt/core/type_info.hpp
- test/entt/core/hashed_string.cpp
- test/entt/core/type_info.cpp

</details>



EnTT's type system provides fundamental utilities for type identification, hashing, and compile-time type manipulation. This system forms the foundation for the entire library, enabling efficient type-based operations, runtime type information, and template metaprogramming capabilities.

The type system consists of three core components: runtime type identification (`type_info`, `type_index`, `type_hash`), compile-time type traits (`type_traits.hpp` utilities), and string hashing (`hashed_string`). These work together to support EnTT's meta-reflection system, ECS storage optimization, and other core functionality.

## Type System Architecture

```mermaid
graph TD
    subgraph "Runtime Type Identification"
        type_index["type_index&lt;Type&gt;<br/>Sequential ID generation"]
        type_hash["type_hash&lt;Type&gt;<br/>FNV-1a hash computation"]
        type_name["type_name&lt;Type&gt;<br/>Pretty function name extraction"]
        type_info["type_info<br/>Aggregated type data"]
        type_id_func["type_id() function<br/>Static type_info access"]
    end
    
    subgraph "Compile-time Type Traits"
        type_list["type_list&lt;Types...&gt;<br/>Compile-time type container"]
        value_list["value_list&lt;Values...&gt;<br/>Compile-time value container"]
        choice_t["choice_t&lt;N&gt;<br/>Overload resolution helper"]
        type_identity["type_identity&lt;Type&gt;<br/>Non-deduced context"]
        is_complete["is_complete&lt;Type&gt;<br/>Complete type detection"]
    end
    
    subgraph "String Hashing"
        basic_hashed_string["basic_hashed_string&lt;Char&gt;<br/>Compile-time string hashing"]
        hashed_string["hashed_string<br/>Char specialization"]
        fnv_1a_params["fnv_1a_params<br/>Hash algorithm parameters"]
    end
    
    type_index --> type_info
    type_hash --> type_info
    type_name --> type_info
    type_info --> type_id_func
    
    basic_hashed_string --> fnv_1a_params
    basic_hashed_string --> hashed_string
    fnv_1a_params --> type_hash
    
    type_list --> "basic_registry storage"
    type_info --> "meta_type registration"
    choice_t --> "delegate overload resolution"
```

Sources: [src/entt/core/type_info.hpp:79-274](), [src/entt/core/type_traits.hpp:18-906](), [src/entt/core/hashed_string.hpp:57-197]()

The type system provides three essential capabilities:

1. **Runtime Type Identification**: Unique IDs, hash values, and names for types
2. **Compile-time Type Traits**: Template utilities for type manipulation and querying  
3. **String Hashing**: Compile-time string to hash conversion for identifiers

These systems enable type-safe operations, efficient lookups, and template metaprogramming throughout EnTT.

## Runtime Type Identification

EnTT's runtime type identification system provides unique identifiers and metadata for types, enabling efficient type-based operations and runtime reflection capabilities.

### Type Index and Hash Generation

```mermaid
graph LR
    subgraph "Type ID Generation"
        type_index_next["internal::type_index::next()<br/>Atomic counter increment"]
        type_index_value["type_index&lt;Type&gt;::value()<br/>Static ID storage"]
        type_hash_compute["internal::type_hash&lt;Type&gt;<br/>FNV-1a hash calculation"]
        type_name_extract["internal::type_name&lt;Type&gt;<br/>__PRETTY_FUNCTION__ parsing"]
    end
    
    subgraph "Configuration"
        ENTT_ID_TYPE["ENTT_ID_TYPE<br/>std::uint32_t or std::uint64_t"]
        ENTT_PRETTY_FUNCTION["ENTT_PRETTY_FUNCTION<br/>Compiler-specific macro"]
    end
    
    type_index_next --> type_index_value
    ENTT_ID_TYPE --> type_index_value
    ENTT_ID_TYPE --> type_hash_compute
    ENTT_PRETTY_FUNCTION --> type_hash_compute
    ENTT_PRETTY_FUNCTION --> type_name_extract
```

Sources: [src/entt/core/type_info.hpp:17-72](), [src/entt/config/config.h:39-96]()

The runtime type identification system uses three core components:

- `type_index<Type>`: Generates sequential IDs using an atomic counter for uniqueness
- `type_hash<Type>`: Computes FNV-1a hash values from type names when available
- `type_name<Type>`: Extracts type names from compiler-specific pretty function macros
- `type_info`: Aggregates all three pieces of information into a single object
- `type_id<Type>()`: Provides static access to `type_info` instances

The system falls back to using sequential IDs for hashing when pretty function support is unavailable.

### String Hashing System

EnTT provides compile-time string hashing capabilities that integrate with the type identification system:

```mermaid
graph TD
    subgraph "Hashed String Implementation"
        basic_hashed_string["basic_hashed_string&lt;Char&gt;<br/>Template implementation"]
        const_wrapper["const_wrapper<br/>Overload helper"]
        fnv_1a_offset["fnv_1a_params::offset<br/>Hash initialization value"]
        fnv_1a_prime["fnv_1a_params::prime<br/>Hash multiplication constant"]
    end
    
    subgraph "String Literal Support"
        operator_hs["operator&quot;&quot;_hs()<br/>String literal conversion"]
        operator_hws["operator&quot;&quot;_hws()<br/>Wide string literal conversion"]
        hashed_string_alias["hashed_string<br/>char specialization"]
        hashed_wstring_alias["hashed_wstring<br/>wchar_t specialization"]
    end
    
    basic_hashed_string --> const_wrapper
    fnv_1a_offset --> basic_hashed_string
    fnv_1a_prime --> basic_hashed_string
    
    operator_hs --> hashed_string_alias
    operator_hws --> hashed_wstring_alias
    hashed_string_alias --> basic_hashed_string
    hashed_wstring_alias --> basic_hashed_string
```

Sources: [src/entt/core/hashed_string.hpp:13-313]()

The string hashing system provides several key features:

- **Compile-time Evaluation**: Hash computation occurs during compilation when possible
- **FNV-1a Algorithm**: Uses industry-standard hash function with good distribution
- **Multiple Character Types**: Supports both `char` and `wchar_t` through templates
- **Literal Operators**: Provides `_hs` and `_hws` suffixes for convenient usage
- **Integration with Type System**: Used internally for type name hashing

The system automatically selects appropriate hash parameters based on the `id_type` configuration.

### Value Lists

Similar to type lists, value lists are compile-time containers for values:

```mermaid
classDiagram
    class value_list~Values...~ {
        +type: value_list
        +size: constexpr auto
        +Compile-time value container
    }
    
    class value_list_element~Index, List~ {
        +type: Element_Type
        +value: constexpr auto
        +Access values by index
    }
    
    class value_list_index~Value, List~ {
        +value: std::size_t
        +Find index of a value
    }
    
    class value_list_contains~List, Value~ {
        +value: bool
        +Check if value exists
    }
    
    class value_list_cat~Lists...~ {
        +type: value_list
        +Concatenate value lists
    }
    
    class value_list_unique~List~ {
        +type: value_list
        +Remove duplicates
    }
    
    class value_list_diff~List1, List2~ {
        +type: value_list
        +Subtract values
    }
    
    value_list <-- value_list_element: accesses
    value_list <-- value_list_index: searches
    value_list <-- value_list_contains: checks
    value_list <-- value_list_cat: creates
    value_list <-- value_list_unique: creates
    value_list <-- value_list_diff: creates
```

Sources: [src/entt/core/type_traits.hpp:361-597]()

Value lists support operations similar to type lists, including element access, value lookup, containment checking, concatenation, duplicate removal, and value difference.

### Type Checkers

EnTT provides numerous type traits for checking specific properties of types:

```mermaid
graph TD
    subgraph "Type Checking Traits"
        IsApplicable["is_applicable<br>Can function be called with args?"]
        IsComplete["is_complete<br>Is type complete?"]
        IsIterator["is_iterator<br>Is type an iterator?"]
        IsEBCO["is_ebco_eligible<br>Can use Empty Base Class Optimization?"]
        IsTransparent["is_transparent<br>Has transparent comparator?"]
        IsEqualityComparable["is_equality_comparable<br>Can be compared for equality?"]
    end
```

Sources: [src/entt/core/type_traits.hpp:598-815]()

These type checkers include:

- `is_applicable<Func, Args>`: Checks if a function is callable with given arguments
- `is_complete<Type>`: Determines if a type is complete (not forward-declared)
- `is_iterator<Type>`: Checks if a type is an iterator
- `is_ebco_eligible<Type>`: Determines if a type can be used with Empty Base Class Optimization
- `is_transparent<Type>`: Checks if a type has a transparent comparator
- `is_equality_comparable<Type>`: Verifies if a type can be compared for equality

### Other Utilities

Additional utility traits for various purposes:

```mermaid
classDiagram
    class constness_as~To, From~ {
        +type: To (with From's constness)
        +Transfers constness
    }
    
    class member_class~Member~ {
        +type: Class
        +Gets class of member pointer
    }
    
    class nth_argument~Index, Func~ {
        +type: Argument_Type
        +Extracts function parameter type
    }
    
    class unpack_as_type~Type, TypePack~ {
        +Repeats type for parameter pack
    }
    
    class unpack_as_value~Value, TypePack~ {
        +Repeats value for parameter pack
    }
```

Sources: [src/entt/core/type_traits.hpp:816-907]()

These utilities include:

- `constness_as<To, From>`: Transfers constness from one type to another
- `member_class<Member>`: Extracts the class type of a member pointer
- `nth_argument<Index, Func>`: Extracts the type of the Nth argument of a function
- `unpack_as_type<Type, TypePack>`: Creates an alias that repeats a type for parameter pack expansion
- `unpack_as_value<Value, TypePack>`: Creates a compile-time constant that repeats a value for parameter pack expansion

## Runtime Type Information

EnTT provides a lightweight runtime type information system that serves as the basis for the meta-reflection system.

```mermaid
classDiagram
    class type_index~Type~ {
        +value(): id_type
        +operator id_type()
        +Sequential ID for type
    }
    
    class type_hash~Type~ {
        +value(): id_type
        +operator id_type()
        +Hash value for type
    }
    
    class type_name~Type~ {
        +value(): string_view
        +operator string_view()
        +String name of type
    }
    
    class type_info {
        +index(): id_type
        +hash(): id_type
        +name(): string_view
        +Combines all type information
    }
    
    type_index --> type_info: provides ID
    type_hash --> type_info: provides hash
    type_name --> type_info: provides name
```

Sources: [src/entt/core/type_info.hpp:66-258]()

## Compile-time Type Traits

EnTT provides extensive compile-time type manipulation utilities that extend the standard library's capabilities with specialized functionality for template metaprogramming.

### Core Type Traits

| Trait | Purpose | Usage |
|-------|---------|-------|
| `choice_t<N>` | Overload resolution hierarchy | Tag dispatching for function selection |
| `type_identity<T>` | Non-deduced context | Preventing template argument deduction |
| `size_of<T>` | Safe sizeof wrapper | Returns 0 for incomplete types |
| `integral_constant<V>` | Constant wrapper | Compile-time value containers |
| `tag<V>` | Named constant alias | Creating compile-time identifiers |

Sources: [src/entt/core/type_traits.hpp:18-104]()

### Type Container System

```mermaid
graph LR
    subgraph "Type Containers"
        type_list["type_list&lt;Types...&gt;<br/>Compile-time type storage"]
        value_list["value_list&lt;Values...&gt;<br/>Compile-time value storage"]
    end
    
    subgraph "Operations"
        type_list_element["type_list_element_t&lt;I, List&gt;<br/>Index-based access"]
        type_list_index["type_list_index_v&lt;T, List&gt;<br/>Type position lookup"]
        type_list_contains["type_list_contains_v&lt;List, T&gt;<br/>Membership testing"]
        type_list_cat["type_list_cat_t&lt;Lists...&gt;<br/>List concatenation"]
        type_list_unique["type_list_unique_t&lt;List&gt;<br/>Duplicate removal"]
        type_list_diff["type_list_diff_t&lt;L1, L2&gt;<br/>Set difference"]
        type_list_transform["type_list_transform_t&lt;List, Op&gt;<br/>Type mapping"]
    end
    
    subgraph "STL Integration"
        tuple_size["std::tuple_size&lt;type_list&gt;<br/>Size access"]
        tuple_element["std::tuple_element&lt;I, type_list&gt;<br/>Element access"]
    end
    
    type_list --> type_list_element
    type_list --> type_list_index
    type_list --> type_list_contains
    type_list --> type_list_cat
    type_list --> type_list_unique
    type_list --> type_list_diff
    type_list --> type_list_transform
    
    type_list --> tuple_size
    type_list --> tuple_element
    
    value_list --> "value_list_element_v"
    value_list --> "value_list_index_v"
    value_list --> "value_list_contains_v"
```

Sources: [src/entt/core/type_traits.hpp:110-597](), [src/entt/core/type_traits.hpp:910-919]()

### Type Checking and Analysis

The type trait system provides comprehensive type analysis capabilities:

| Category | Traits | Purpose |
|----------|--------|---------|
| **Completeness** | `is_complete<T>` | Detects forward-declared types |
| **Iterator Support** | `is_iterator<T>` | Identifies iterator types |
| **Optimization** | `is_ebco_eligible<T>` | Empty Base Class Optimization detection |
| **Comparability** | `is_equality_comparable<T>` | Equality operator detection |
| **Function Analysis** | `is_applicable<F, Args>` | Function invocability testing |
| **Transparency** | `is_transparent<T>` | Transparent comparator detection |

Sources: [src/entt/core/type_traits.hpp:658-815]()

### Advanced Type Utilities

EnTT provides specialized utilities for complex type manipulation scenarios:

```mermaid
classDiagram
    class constness_as~To, From~ {
        +type: modified To
        +Transfers constness between types
    }
    
    class member_class~Member~ {
        +type: Class
        +Extracts class from member pointer
    }
    
    class nth_argument~Index, Func~ {
        +type: argument type
        +Extracts function parameter types
    }
    
    class unpack_as_type~Type, Pack~ {
        +Repeats type for parameter packs
    }
    
    class unpack_as_value~Value, Pack~ {
        +Repeats value for parameter packs
    }
```

Sources: [src/entt/core/type_traits.hpp:822-906]()

These utilities enable:
- **Constness Transfer**: `constness_as<To, From>` applies constness from one type to another
- **Member Analysis**: `member_class<Member>` extracts the owning class from member pointers  
- **Function Inspection**: `nth_argument<Index, Func>` retrieves specific parameter types
- **Parameter Pack Utilities**: `unpack_as_type` and `unpack_as_value` for template expansions

## Entity Type System Integration

EnTT's type system extends to support entity identification through specialized entity traits:

```mermaid
graph TD
    subgraph "Entity Traits System"
        entt_traits["entt_traits&lt;Entity&gt;<br/>Entity type configuration"]
        basic_entt_traits["basic_entt_traits&lt;Traits&gt;<br/>Common entity operations"]
        internal_entt_traits["internal::entt_traits&lt;Type&gt;<br/>Type-specific implementations"]
    end
    
    subgraph "Entity Operations"
        to_integral["to_integral(entity)<br/>Convert to underlying type"]
        to_entity["to_entity(entity)<br/>Extract entity part"]
        to_version["to_version(entity)<br/>Extract version part"]
    end
    
    subgraph "Special Values"
        null_t["null_t<br/>Null entity representation"]
        tombstone_t["tombstone_t<br/>Tombstone entity representation"]
    end
    
    entt_traits --> basic_entt_traits
    basic_entt_traits --> internal_entt_traits
    
    entt_traits --> to_integral
    entt_traits --> to_entity  
    entt_traits --> to_version
    
    entt_traits --> null_t
    entt_traits --> tombstone_t
```

Sources: [src/entt/entity/entity.hpp:60-385]()

## Type System Usage in EnTT Components

The type system provides foundational support for EnTT's major subsystems:

| System | Type System Usage | Key Components |
|--------|------------------|----------------|
| **ECS Storage** | Component type identification, storage selection | `type_id<Component>()`, `type_hash<Component>` |
| **Meta Reflection** | Runtime type registration, dynamic operations | `type_info`, `type_name<Type>` |
| **Signal System** | Type-safe delegate creation, overload resolution | `choice_t<N>`, `nth_argument<I, Func>` |
| **Resource Cache** | Resource type identification, hash-based lookup | `type_hash<Resource>`, `hashed_string` |
| **View/Group System** | Component filtering, type list operations | `type_list<Components...>`, type checking traits |

The integration ensures type safety while enabling efficient runtime operations across all EnTT systems.

Sources: [src/entt/core/type_info.hpp:259-274](), [src/entt/core/type_traits.hpp]()

## Configuration and Customization

The type system can be configured and customized through several mechanisms:

### Global Configuration

| Configuration | Purpose | Default |
|---------------|---------|---------|
| `ENTT_ID_TYPE` | Underlying type for IDs and hashes | `std::uint32_t` |
| `ENTT_PRETTY_FUNCTION` | Compiler-specific type name extraction | Compiler-dependent |
| `ENTT_STANDARD_CPP` | Disable non-standard features | Undefined |

Sources: [src/entt/config/config.h:39-96]()

### Type Specialization

```mermaid
graph LR
    subgraph "Customizable Components"
        type_name_spec["type_name&lt;Type&gt; specialization<br/>Custom type names"]
        type_hash_spec["type_hash&lt;Type&gt; specialization<br/>Custom hash computation"]
        type_index_spec["type_index&lt;Type&gt; specialization<br/>Custom ID generation"]
        entt_traits_spec["entt_traits&lt;Entity&gt; specialization<br/>Custom entity traits"]
    end
    
    subgraph "Use Cases"
        readable_names["More readable type names<br/>for debug/reflection"]
        custom_hashing["Domain-specific hashing<br/>strategies"]
        external_ids["Integration with external<br/>type ID systems"]
        entity_customization["Custom entity layouts<br/>and behaviors"]
    end
    
    type_name_spec --> readable_names
    type_hash_spec --> custom_hashing
    type_index_spec --> external_ids
    entt_traits_spec --> entity_customization
```

Sources: [src/entt/core/type_info.hpp:125-139](), [src/entt/entity/entity.hpp:162-168]()

The type traits and type info systems form the foundation for several key EnTT systems:

1. **Meta System**: Uses type information to implement runtime reflection
2. **ECS System**: Leverages type traits for storage optimizations and component management
3. **Signal System**: Uses type traits for delegate implementation and event handling

## Type Identification in Entity Component System

EnTT's entity traits system defines how entity IDs are structured and manipulated. The entity trait system relies on the type traits infrastructure and provides specialized functionality for entity types.

For entities, EnTT uses the `entt_traits<Type>` template to define:

- Value type (the entity type itself)
- Entity and version types (typically unsigned integers)
- Entity and version masks
- Page size for sparse sets

These traits allow EnTT to handle different entity types and customize the entity-component-system behavior based on the entity's characteristics.

Sources: [src/entt/entity/entity.hpp:54-168]()

For more details on the entity system, see [Entity](#2).

## Customizing Type Information

EnTT allows customizing type information by specializing the appropriate templates:

```cpp
// Custom type name for a specific type
template<>
struct entt::type_name<MyType> {
    static constexpr std::string_view value() noexcept {
        return "CustomTypeName";
    }
};
```

This can be useful for:

1. Providing more readable names for template types
2. Adding type information for third-party types
3. Controlling the hashing behavior for specific types

Sources: [test/entt/core/type_info.cpp:8-13]()

## Type Traits in Use

The type traits and information systems are used throughout EnTT. Here are some common use cases:

| System | How Type Traits/Info is Used |
|--------|------------------------------|
| Meta System | Type identification, reflection capabilities, runtime type conversions |
| Registry | Component type identification, storage selection, component relationship tracking |
| Storage | Component layout optimization, empty component optimization |
| Views/Groups | Type-based filtering and access optimization |
| Signals | Type-safe callback/delegate implementation |
| Resource Cache | Type-based resource management |

Sources: [src/entt/core/type_traits.hpp](), [src/entt/core/type_info.hpp]()

## Summary

EnTT's type traits and type information systems provide:

1. **Compile-time Type Manipulation**: Through type lists, value lists, and various type traits
2. **Runtime Type Identification**: Via type indices, hashes, and names
3. **Foundation for Meta-Reflection**: Supporting runtime type inspection and manipulation
4. **Entity Trait Customization**: Allowing control over entity identification and behavior
5. **Optimization Tools**: Such as empty base class optimization detection

These systems form the foundation upon which the higher-level capabilities of EnTT are built, enabling type-safe and efficient template-based programming throughout the library.

---

# Page: Type Erasure

# Type Erasure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/core.md
- src/entt/core/any.hpp
- test/entt/core/any.cpp

</details>



This page documents EnTT's type erasure container `basic_any`, which provides type-safe storage for values of any type with Small Buffer Optimization. The `basic_any` class serves as a fundamental utility for storing heterogeneous data without requiring inheritance-based polymorphism.

For information about the Meta Reflection System, which uses type erasure internally via `meta_any`, see Meta Reflection System.

## Overview

EnTT's type erasure is implemented through the `basic_any` class template, which provides:

- **Type-safe storage** for values of any type
- **Small Buffer Optimization** to minimize heap allocations 
- **Reference semantics** for aliasing external objects
- **Integration** with EnTT's type system

## basic_any Architecture

The `basic_any` class template uses a virtual table approach combined with configurable storage to implement type erasure:

```mermaid
graph TD
    subgraph "basic_any<Len,Align> Structure"
        storage_union["storage union<br>- instance: const void*<br>- storage: storage_type"]
        vtable_ptr["vtable: vtable_type*<br>Function dispatch table"]
        descriptor["descriptor: const type_info*<br>Type information"]
        mode["mode: any_policy<br>Storage policy"]
        
        storage_union --> vtable_ptr
        vtable_ptr --> descriptor  
        descriptor --> mode
    end
    
    subgraph "Vtable Operations"
        basic_vtable["basic_vtable<Type>()<br>Static function implementing:<br>- transfer/assign<br>- destroy/copy/move<br>- compare/get"]
    end
    
    subgraph "Helper Functions"
        any_cast["any_cast<T>()<br>Type-safe access"]
        make_any["make_any<T>()<br>Construction helper"]
        forward_as_any["forward_as_any()<br>Reference forwarding"]
    end
    
    basic_vtable --> storage_union
    storage_union --> any_cast
    storage_union --> make_any
    storage_union --> forward_as_any
```

Sources: [src/entt/core/any.hpp:37-458](), [src/entt/core/any.hpp:468-518](), [src/entt/core/any.hpp:529-545]()

## Storage Policies and Management

The `basic_any` class operates in different storage modes based on object characteristics and construction patterns:

### Storage Policy Types

| Policy | Description | Ownership | Use Case |
|--------|-------------|-----------|----------|
| `empty` | No object stored | - | Default constructed `basic_any` |
| `embedded` | Object in internal buffer | Owning | Small objects fitting in SBO |
| `dynamic` | Heap allocated object | Owning | Large objects or non-moveable types |  
| `ref` | Reference to external object | Non-owning | Mutable aliasing |
| `cref` | Const reference to external object | Non-owning | Immutable aliasing |

### Internal Structure and Vtable System

```mermaid
classDiagram
    class basic_any {
        +storage_type storage
        +vtable_type* vtable
        +const type_info* descriptor  
        +any_policy mode
        --
        +info() type_info
        +data() void*
        +reset() void
        +emplace~T~() void
        +assign() bool
        +as_ref() basic_any
        +operator==() bool
    }
    
    class storage_type {
        +data: alignas(Align) std::byte[Len]
    }
    
    class vtable_type {
        +request req
        +basic_any value  
        +void* other
        --
        +transfer/assign operations
        +destroy/copy/move operations  
        +compare/get operations
    }
    
    basic_any --> storage_type : "contains"
    basic_any --> vtable_type : "dispatches through"
```

Sources: [src/entt/core/any.hpp:37-458](), [src/entt/core/any.hpp:42-150](), [test/entt/core/any.cpp:49-58]()

## Small Buffer Optimization

The `basic_any` class template is parameterized with buffer size and alignment requirements:

```cpp
template<std::size_t Len, std::size_t Align>
class basic_any;

// Default alias
using any = basic_any</* implementation defined */>;
```

### SBO Decision Logic

The SBO decision is made at compile-time based on type characteristics:

```mermaid
flowchart TD
    TypeCheck["Type T to store"]
    
    LenCheck{"Len != 0?"}
    AlignCheck{"alignof(T) <= Align?"}  
    SizeCheck{"sizeof(T) <= Len?"}
    NoThrowMove{"is_nothrow_move_constructible_v<T>?"}
    
    EmbeddedStorage["embedded policy<br>Store in internal buffer"]
    DynamicStorage["dynamic policy<br>Heap allocate"]
    
    TypeCheck --> LenCheck
    LenCheck -->|No| DynamicStorage
    LenCheck -->|Yes| AlignCheck
    AlignCheck -->|No| DynamicStorage  
    AlignCheck -->|Yes| SizeCheck
    SizeCheck -->|No| DynamicStorage
    SizeCheck -->|Yes| NoThrowMove
    NoThrowMove -->|Yes| EmbeddedStorage
    NoThrowMove -->|No| DynamicStorage
```

### Buffer Configuration

The buffer size and alignment can be customized:

```cpp
// Custom buffer size  
using large_any = entt::basic_any<sizeof(double[4])>;

// Custom alignment
using aligned_any = entt::basic_any<sizeof(double[2]), alignof(double[4])>;  

// Disable SBO completely
using dynamic_any = entt::basic_any<0>;
```

Sources: [src/entt/core/any.hpp:47-49](), [src/entt/core/any.hpp:159-162](), [test/entt/core/any.cpp:1728-1740]()

## Construction Patterns

The `basic_any` supports multiple construction patterns for different use cases:

### Value Construction

```cpp
// Direct construction
entt::any value{42};
entt::any text{std::string{"hello"}};

// In-place type construction  
entt::any obj{std::in_place_type<MyClass>, arg1, arg2};

// Make function (explicit type)
entt::any made = entt::make_any<int>(42);
```

### Reference Construction

```cpp
int number = 10;

// Forward as reference (preserves value category)
entt::any ref = entt::forward_as_any(number);          // mutable reference
entt::any cref = entt::forward_as_any(std::as_const(number)); // const reference

// Explicit reference construction
entt::any explicit_ref{std::in_place_type<int&>, number};
```

### Ownership Transfer Construction

```cpp  
// Take ownership of dynamically allocated object
auto ptr = std::make_unique<MyClass>(args);
entt::any owner{std::in_place, ptr.release()};
```

Sources: [src/entt/core/any.hpp:164-204](), [src/entt/core/any.hpp:529-545](), [test/entt/core/any.cpp:83-103](), [test/entt/core/any.cpp:135-172]()

## Type-Safe Access

The `any_cast` functions provide type-safe access to stored values:

### Cast Variants

```cpp
entt::any value{42};

// Value access (asserts on type mismatch in debug)
int x = entt::any_cast<int>(value);                    // copy
int& ref = entt::any_cast<int&>(value);               // reference
const int& cref = entt::any_cast<const int&>(value);  // const reference

// Pointer access (returns nullptr on type mismatch)  
int* ptr = entt::any_cast<int>(&value);               // mutable pointer
const int* cptr = entt::any_cast<int>(&std::as_const(value)); // const pointer

// Move access
int moved = entt::any_cast<int>(std::move(value));
```

### Reference Policy Behavior

The behavior of `any_cast` depends on the storage policy:

| Policy | `any_cast<T>(&any)` | `any_cast<T>(&const_any)` | `data()` |
|--------|---------------------|---------------------------|----------|
| `embedded`/`dynamic` | Returns pointer | Returns pointer | Returns pointer |
| `ref` | Returns pointer | Returns pointer | Returns pointer |
| `cref` | Returns `nullptr` | Returns pointer | Returns `nullptr` |

Sources: [src/entt/core/any.hpp:468-518](), [test/entt/core/any.cpp:1446-1463](), [test/entt/core/any.cpp:183-211]()

## Assignment and Value Management

The `basic_any` provides flexible assignment and value management operations:

### Direct Assignment

```cpp
entt::any container;

// Assignment replaces the stored object
container = 42;                    // Now contains int
container = std::string{"text"};   // Now contains string (previous int destroyed)

// Copy/move assignment
entt::any other{3.14};  
container = other;                 // Copy assignment
container = std::move(other);      // Move assignment
```

### In-Place Assignment

```cpp  
entt::any container{42};

// In-place assignment to existing object (no type change)
entt::any source{100};
bool success = container.assign(source);           // Copy assign: 42 -> 100
bool success = container.assign(std::move(source)); // Move assign

// Direct value assignment  
bool success = container.assign(200);              // Direct assignment: 100 -> 200
```

### Lifecycle Management

```cpp
// Reset to empty state
container.reset();  // Destroys contained object, policy becomes 'empty'

// Replace with new object  
container.emplace<std::string>("new value");       // Destroys old, constructs new

// Query state
bool has_value = static_cast<bool>(container);     // false if empty
bool owns_object = container.owner();              // false for ref/cref policies
entt::any_policy current_policy = container.policy();
```

Sources: [src/entt/core/any.hpp:244-291](), [src/entt/core/any.hpp:346-389](), [src/entt/core/any.hpp:434-448](), [test/entt/core/any.cpp:311-363]()

## Reference Semantics and Aliasing

The `basic_any` supports creating non-owning references to external objects:

### Creating References

```cpp
int value = 42;

// Create mutable reference
entt::any ref_any{std::in_place_type<int&>, value};

// Create const reference  
entt::any cref_any{std::in_place_type<const int&>, value};

// Forward references (preserves const-ness)
entt::any auto_ref = entt::forward_as_any(value);           // ref policy
entt::any auto_cref = entt::forward_as_any(std::as_const(value)); // cref policy
```

### Reference From Existing Objects

```cpp
entt::any owning{42};

// Create non-owning reference to existing any
entt::any ref = owning.as_ref();      // mutable reference
entt::any cref = std::as_const(owning).as_ref(); // const reference

// References share the same data
assert(ref.data() == owning.data());
```

### Reference Behavior and Restrictions

References have special behaviors compared to owning objects:

| Operation | Owning Object | Reference (`ref`) | Const Reference (`cref`) |
|-----------|---------------|-------------------|--------------------------|
| `data()` | Returns pointer | Returns pointer | Returns `nullptr` |
| `data() const` | Returns pointer | Returns pointer | Returns pointer |
| `assign()` | Modifies contained object | Modifies referenced object | Always fails |
| Lifetime | Owns object | Must not outlive referenced object | Must not outlive referenced object |

Sources: [src/entt/core/any.hpp:422-432](), [src/entt/core/any.hpp:310-338](), [test/entt/core/any.cpp:1230-1318](), [test/entt/core/any.cpp:339-400]()

## Type Information Integration

The `basic_any` integrates with EnTT's type system rather than relying on standard RTTI:

### Type Query Methods

```cpp
entt::any container{42};

// Get type information
const entt::type_info& info = container.info();    // EnTT's type_info
auto type_index = info.index();                    // Unique type index  
auto type_hash = info.hash();                      // Type hash value
std::string_view type_name = info.name();          // Human-readable name

// Compare types
entt::any other{3.14};
bool same_type = (container.info() == other.info());
```

### Comparison Operations

The `basic_any` supports equality comparison that first checks type compatibility:

```cpp
entt::any int_value{42};
entt::any other_int{42};  
entt::any double_value{42.0};

bool equal = (int_value == other_int);      // true (same type and value)
bool different = (int_value == double_value); // false (different types)
```

### Comparison with `std::any`

| Feature | `entt::basic_any` | `std::any` |
|---------|------------------|------------|
| Type system | EnTT `type_info` | `std::type_info` |
| SBO configuration | Template parameters | Implementation-defined |  
| Reference support | `ref`/`cref` policies | No equivalent |
| Error handling | Assertions in debug | Exception-based |
| Customization | Buffer size, alignment, vtable | Limited |

Sources: [src/entt/core/any.hpp:294-304](), [src/entt/core/any.hpp:404-419](), [test/entt/core/any.cpp:1320-1444]()

## Performance Considerations

When using type erasure components, consider:

1. **Memory allocation**: 
   - Use appropriate small buffer sizes to minimize heap allocations
   - Consider zero-sized buffers for large objects that would never fit in SBO

2. **Function dispatch overhead**:
   - Each virtual call involves indirection
   - For performance-critical code paths, consider direct typed access

3. **Reference vs. ownership**:
   - Use references (`as_ref()`) when possible to avoid copies
   - Be mindful of lifetime issues with non-owning references

Sources: [src/entt/core/any.hpp:48-49](), [src/entt/poly/poly.hpp:310-311](), [docs/md/poly.md:333-351]()

## Integration with EnTT ECS

The type erasure components can be integrated with EnTT's Entity Component System:

1. Use `any` to store heterogeneous component data when needed
2. Create `poly`-based interfaces for components that need runtime polymorphism
3. Implement systems that work with concepts rather than concrete types

This allows for flexible architectures without sacrificing the performance benefits of the ECS pattern where it matters most.

Sources: [test/entt/poly/poly.cpp:12-43](), [test/entt/poly/poly.cpp:224-269]()

---

# Page: Type Traits and Metaprogramming

# Type Traits and Metaprogramming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/core/type_traits.hpp
- src/entt/entity/entity.hpp
- test/entt/core/type_traits.cpp
- test/entt/entity/entity.cpp
- test/example/custom_identifier.cpp

</details>



## Purpose and Scope

This page documents EnTT's compile-time metaprogramming utilities located in [src/entt/core/type_traits.hpp](). These utilities provide foundational type manipulation, compile-time type lists, value lists, type predicates, and the entity traits system. These tools enable the entire library to perform zero-overhead compile-time computation and type introspection.

For runtime type identification and hashing, see [Type System](#6.1). For type erasure mechanisms, see [Type Erasure](#6.2).

## Core Type Lists

The `type_list<Type...>` template provides a compile-time container for type manipulation, similar to `std::tuple` but designed purely for metaprogramming without any runtime overhead.

### Basic Operations

```mermaid
graph TB
    TypeList["type_list&lt;Type...&gt;<br/>[src/entt/core/type_traits.hpp:110-116]"]
    
    Element["type_list_element&lt;Index, List&gt;<br/>Indexed access<br/>[type_traits.hpp:119-149]"]
    Index["type_list_index&lt;Type, List&gt;<br/>Type-to-index lookup<br/>[type_traits.hpp:152-201]"]
    Cat["type_list_cat&lt;List...&gt;<br/>Concatenation<br/>[type_traits.hpp:215-252]"]
    Unique["type_list_unique&lt;List&gt;<br/>Remove duplicates<br/>[type_traits.hpp:256-287]"]
    Contains["type_list_contains&lt;List, Type&gt;<br/>Membership test<br/>[type_traits.hpp:295-313]"]
    Diff["type_list_diff&lt;List1, List2&gt;<br/>Set difference<br/>[type_traits.hpp:316-335]"]
    Transform["type_list_transform&lt;List, Op&gt;<br/>Apply operation<br/>[type_traits.hpp:338-359]"]
    
    TypeList --> Element
    TypeList --> Index
    TypeList --> Cat
    TypeList --> Unique
    TypeList --> Contains
    TypeList --> Diff
    TypeList --> Transform
```

**Diagram: Type List Operations**

The `type_list` structure provides a `size` member indicating the number of types [src/entt/core/type_traits.hpp:115](), and supports standard metaprogramming operations:

| Operation | Purpose | Helper Alias |
|-----------|---------|--------------|
| `type_list_element` | Access type at index | `type_list_element_t<Index, List>` |
| `type_list_index` | Find index of type | `type_list_index_v<Type, List>` |
| `type_list_cat` | Concatenate lists | `type_list_cat_t<List...>` |
| `type_list_unique` | Remove duplicates | `type_list_unique_t<List>` |
| `type_list_contains` | Check membership | `type_list_contains_v<List, Type>` |
| `type_list_diff` | Compute difference | `type_list_diff_t<List1, List2>` |
| `type_list_transform` | Apply metafunction | `type_list_transform_t<List, Op>` |

Sources: [src/entt/core/type_traits.hpp:110-359](), [test/entt/core/type_traits.cpp:91-133]()

### Concatenation and Composition

Type lists support concatenation through both the `operator+` [src/entt/core/type_traits.hpp:209-212]() and the `type_list_cat` metafunction. The concatenation operator provides a convenient syntax for combining two lists, while `type_list_cat` handles an arbitrary number of lists recursively [src/entt/core/type_traits.hpp:231-235]().

The `type_list_unique` metafunction removes duplicate types by recursively checking each type against the remaining types [src/entt/core/type_traits.hpp:260-262](). Combined with concatenation, this enables set-like operations on types at compile time.

Sources: [src/entt/core/type_traits.hpp:209-287](), [test/entt/core/type_traits.cpp:98-102]()

### Transform Operations

The `type_list_transform` metafunction applies a template metafunction to each type in a list [src/entt/core/type_traits.hpp:346-351](). The operation must be a template class with a `type` member alias. This enables batch type transformations like adding `const` qualifiers or removing references:

```cpp
// Example usage from tests
type_list_transform_t<type_list<int, char>, std::add_const>
// Results in: type_list<const int, const char>
```

Sources: [src/entt/core/type_traits.hpp:338-359](), [test/entt/core/type_traits.cpp:122-124]()

## Value Lists

The `value_list<Value...>` template provides compile-time manipulation of non-type template parameters, parallel to `type_list` but operating on values rather than types.

```mermaid
graph TB
    ValueList["value_list&lt;Value...&gt;<br/>[src/entt/core/type_traits.hpp:365-371]"]
    
    Element["value_list_element&lt;Index, List&gt;<br/>Access value at index<br/>[type_traits.hpp:374-414]"]
    Index["value_list_index&lt;Value, List&gt;<br/>Value-to-index lookup<br/>[type_traits.hpp:417-466]"]
    Cat["value_list_cat&lt;List...&gt;<br/>Concatenation<br/>[type_traits.hpp:479-517]"]
    Unique["value_list_unique&lt;List&gt;<br/>Remove duplicates<br/>[type_traits.hpp:520-549]"]
    Contains["value_list_contains&lt;List, Value&gt;<br/>Membership test<br/>[type_traits.hpp:557-575]"]
    Diff["value_list_diff&lt;List1, List2&gt;<br/>Set difference<br/>[type_traits.hpp:577-597]"]
    
    ValueList --> Element
    ValueList --> Index
    ValueList --> Cat
    ValueList --> Unique
    ValueList --> Contains
    ValueList --> Diff
```

**Diagram: Value List Operations**

| Operation | Purpose | Helper Variable |
|-----------|---------|-----------------|
| `value_list_element` | Access value at index | `value_list_element_v<Index, List>` |
| `value_list_index` | Find index of value | `value_list_index_v<Value, List>` |
| `value_list_cat` | Concatenate lists | `value_list_cat_t<List...>` |
| `value_list_unique` | Remove duplicates | `value_list_unique_t<List>` |
| `value_list_contains` | Check membership | `value_list_contains_v<List, Value>` |
| `value_list_diff` | Compute difference | `value_list_diff_t<List1, List2>` |

The structure mirrors `type_list` but `value_list_element` provides both a `type` member (the type of the value) and a `value` member (the actual compile-time value) [src/entt/core/type_traits.hpp:392-398]().

Sources: [src/entt/core/type_traits.hpp:365-597](), [test/entt/core/type_traits.cpp:135-173]()

## Utility Traits

### Choice Trick

The `choice_t<N>` template implements the "choice trick" for controlling overload resolution priority [src/entt/core/type_traits.hpp:18-33](). Each instantiation inherits from the previous one, creating a hierarchy where `choice_t<2>` derives from `choice_t<1>` which derives from `choice_t<0>`. This enables SFINAE-based overload selection where higher-numbered choices are preferred.

```mermaid
graph BT
    Choice0["choice_t&lt;0&gt;"]
    Choice1["choice_t&lt;1&gt;"]
    Choice2["choice_t&lt;2&gt;"]
    ChoiceN["choice_t&lt;N&gt;"]
    
    Choice1 -.inherits.-> Choice0
    Choice2 -.inherits.-> Choice1
    ChoiceN -.inherits.-> Choice2
```

**Diagram: Choice Hierarchy**

Sources: [src/entt/core/type_traits.hpp:18-33](), [test/entt/core/type_traits.cpp:86-89]()

### Type Identity and Size Utilities

The `type_identity<Type>` template establishes non-deduced contexts in template argument deduction [src/entt/core/type_traits.hpp:43-54](). This is useful when you want to prevent a template parameter from being deduced.

The `size_of<Type>` template is a safe `sizeof` wrapper that returns 0 for incomplete types instead of failing to compile [src/entt/core/type_traits.hpp:60-74](). It uses SFINAE to detect whether `sizeof(Type)` is valid.

The `unpack_as_type<Type, ...>` alias and `unpack_as_value<Value, ...>` variable template repeat a type or value for each element in a parameter pack [src/entt/core/type_traits.hpp:81-90](), enabling patterns like creating tuples with repeated types.

Sources: [src/entt/core/type_traits.hpp:43-90](), [test/entt/core/type_traits.cpp:42-77]()

### Integral Constants and Tags

The `integral_constant<Value>` alias wraps `std::integral_constant` for convenience [src/entt/core/type_traits.hpp:96-97](). The `tag<Value>` alias specializes this for `id_type` values [src/entt/core/type_traits.hpp:103-104](), commonly used with hashed strings for creating compile-time named values.

Sources: [src/entt/core/type_traits.hpp:96-104](), [test/entt/core/type_traits.cpp:275-279]()

## Type Predicates

EnTT provides several type predicates for compile-time type inspection and validation.

### Applicability Predicates

```mermaid
graph LR
    IsApplicable["is_applicable&lt;Func, TupleArgs&gt;<br/>Checks std::is_invocable<br/>[type_traits.hpp:599-627]"]
    IsApplicableR["is_applicable_r&lt;Ret, Func, TupleArgs&gt;<br/>Checks std::is_invocable_r<br/>[type_traits.hpp:629-651]"]
    
    Tuple["std::tuple&lt;Args...&gt;<br/>or const std::tuple&lt;Args...&gt;"]
    
    Tuple --> IsApplicable
    Tuple --> IsApplicableR
```

**Diagram: Applicability Type Traits**

The `is_applicable` and `is_applicable_r` predicates check whether a function can be called with arguments from a tuple [src/entt/core/type_traits.hpp:599-651](). These are tuple-aware versions of `std::is_invocable` and `std::is_invocable_r`, supporting both mutable and const tuples.

Sources: [src/entt/core/type_traits.hpp:599-651](), [test/entt/core/type_traits.cpp:175-182]()

### Type Property Predicates

| Predicate | Purpose | Line Reference |
|-----------|---------|----------------|
| `is_complete<Type>` | Checks if type is complete | [type_traits.hpp:658-670]() |
| `is_iterator<Type>` | Checks if type is an iterator | [type_traits.hpp:677-702]() |
| `is_ebco_eligible<Type>` | Checks if eligible for EBCO | [type_traits.hpp:709-718]() |
| `is_transparent<Type>` | Checks for `is_transparent` member | [type_traits.hpp:725-737]() |
| `is_equality_comparable<Type>` | Comprehensive equality check | [type_traits.hpp:803-815]() |

The `is_complete` predicate uses SFINAE to detect whether `sizeof(Type)` is valid [src/entt/core/type_traits.hpp:662-663]().

The `is_iterator` predicate checks for the presence of `iterator_category` in `std::iterator_traits` [src/entt/core/type_traits.hpp:686-687](), excluding void pointers [src/entt/core/type_traits.hpp:694-695]().

The `is_ebco_eligible` predicate identifies types suitable for Empty Base Class Optimization - empty, non-final classes [src/entt/core/type_traits.hpp:710-711]().

The `is_transparent` predicate detects transparent comparators by checking for a `is_transparent` member type [src/entt/core/type_traits.hpp:729-730]().

Sources: [src/entt/core/type_traits.hpp:658-737](), [test/entt/core/type_traits.cpp:184-213]()

### Equality Comparable Predicate

The `is_equality_comparable` predicate performs deep inspection to determine if a type supports `operator==` [src/entt/core/type_traits.hpp:803-815](). The implementation recursively checks:

- Arrays (always false) [src/entt/core/type_traits.hpp:775-776]()
- Tuple-like types with recursive element checking [src/entt/core/type_traits.hpp:777-782]()
- Container types with `value_type`, avoiding infinite recursion on self-referential types [src/entt/core/type_traits.hpp:783-788]()
- Basic types with direct operator== check [src/entt/core/type_traits.hpp:789-791]()

This comprehensive approach handles complex nested types like `std::vector<std::vector<int>>` and `std::unordered_map<int, std::unordered_map<int, char>>` correctly.

Sources: [src/entt/core/type_traits.hpp:740-815](), [test/entt/core/type_traits.cpp:215-240]()

## Type Manipulation

### Constness Transcription

The `constness_as<To, From>` metafunction transcribes the constness of one type to another [src/entt/core/type_traits.hpp:822-841](). If `From` is const, the result is `const To`; otherwise, it is `To`:

```cpp
constness_as_t<int, char>        // -> int
constness_as_t<int, const char>  // -> const int
```

This is useful when you need to preserve constness through type transformations.

Sources: [src/entt/core/type_traits.hpp:822-841](), [test/entt/core/type_traits.cpp:242-247]()

### Member Extraction

```mermaid
graph TB
    MemberPtr["Member Pointer<br/>Type Class::*<br/>or Ret (Class::*)(Args...)"]
    
    MemberClass["member_class&lt;Member&gt;<br/>Extracts Class<br/>[type_traits.hpp:847-870]"]
    NthArg["nth_argument&lt;Index, Callable&gt;<br/>Extracts argument type<br/>[type_traits.hpp:877-905]"]
    
    MemberPtr --> MemberClass
    MemberPtr --> NthArg
```

**Diagram: Member Pointer Utilities**

The `member_class<Member>` template extracts the class type from a pointer to member [src/entt/core/type_traits.hpp:847-870](). It handles:
- Pointers to non-const member functions [type_traits.hpp:851-852]()
- Pointers to const member functions [type_traits.hpp:854-855]()
- Pointers to data members [type_traits.hpp:857-858]()

The `nth_argument<Index, Callable>` template extracts the type of the nth argument from a callable [src/entt/core/type_traits.hpp:877-905](). It works with:
- Free functions [type_traits.hpp:880]()
- Member functions (const and non-const) [type_traits.hpp:882-886]()
- Data members [type_traits.hpp:888-889]()
- Lambda expressions via `operator()` [type_traits.hpp:891-892]()

Sources: [src/entt/core/type_traits.hpp:847-905](), [test/entt/core/type_traits.cpp:249-273]()

## Entity Traits System

The entity traits system provides compile-time configuration for entity identifiers, defining the bit layout for entity IDs and versions.

```mermaid
graph TB
    subgraph "Internal Traits [entity.hpp:16-53]"
        Internal["internal::entt_traits&lt;Type&gt;<br/>Specializations for uint32_t, uint64_t"]
        Uint32["uint32_t traits<br/>20-bit entity, 12-bit version<br/>[entity.hpp:32-40]"]
        Uint64["uint64_t traits<br/>32-bit entity, 32-bit version<br/>[entity.hpp:43-51]"]
        
        Internal --> Uint32
        Internal --> Uint64
    end
    
    subgraph "Public Interface"
        BasicTraits["basic_entt_traits&lt;Traits&gt;<br/>Common operations<br/>[entity.hpp:60-156]"]
        EnttTraits["entt_traits&lt;Type&gt;<br/>Public traits + page_size<br/>[entity.hpp:162-168]"]
    end
    
    subgraph "Operations [entity.hpp:80-155]"
        ToIntegral["to_integral(value)<br/>Convert to underlying type"]
        ToEntity["to_entity(value)<br/>Extract entity part"]
        ToVersion["to_version(value)<br/>Extract version part"]
        Construct["construct(entity, version)<br/>Build identifier"]
        Combine["combine(lhs, rhs)<br/>Merge entity and version"]
        Next["next(value)<br/>Increment version"]
    end
    
    Internal --> BasicTraits
    BasicTraits --> EnttTraits
    EnttTraits --> Operations
```

**Diagram: Entity Traits Architecture**

### Trait Structure

The `entt_traits<Type>` template defines the layout of entity identifiers [src/entt/entity/entity.hpp:162-168]():

| Member | Description |
|--------|-------------|
| `value_type` | The entity identifier type |
| `entity_type` | Underlying integral type for entity storage |
| `version_type` | Underlying integral type for version storage |
| `entity_mask` | Bitmask for entity ID (e.g., 0xFFFFF for 20 bits) |
| `version_mask` | Bitmask for version (e.g., 0xFFF for 12 bits) |
| `page_size` | Sparse set page size (defaults to `ENTT_SPARSE_PAGE`) |

The default configuration for `std::uint32_t` uses a 20-bit entity ID and 12-bit version [src/entt/entity/entity.hpp:38-39](), allowing 1,048,576 concurrent entities with 4,096 version cycles per ID slot.

Sources: [src/entt/entity/entity.hpp:16-168]()

### Custom Entity Types

Users can define custom entity types by specializing `entt_traits` [test/example/custom_identifier.cpp:6-27]():

```cpp
// Custom entity wrapper
struct entity_id {
    using entity_type = std::uint32_t;
    static constexpr auto null = entt::null;
    
    constexpr entity_id(entity_type value = null) noexcept
        : entt{value} {}
    
    constexpr operator entity_type() const noexcept {
        return entt;
    }
private:
    entity_type entt;
};
```

The wrapper can then be used directly with `basic_registry<entity_id>` [test/example/custom_identifier.cpp:30](). The library automatically detects the wrapped entity type through `internal::entt_traits` specialization for class types [src/entt/entity/entity.hpp:26-29]().

For fully custom bit layouts, specialize `entt_traits` with a custom `basic_entt_traits` instantiation [test/entt/entity/entity.cpp:24-32]():

```cpp
struct custom_entity_traits {
    using value_type = custom_entity;
    using entity_type = std::uint32_t;
    using version_type = std::uint16_t;
    static constexpr entity_type entity_mask = 0x3FFFF;  // 18 bits
    static constexpr entity_type version_mask = 0x0FFF;  // 12 bits
};

template<>
struct entt::entt_traits<custom_entity>
    : entt::basic_entt_traits<custom_entity_traits> {
    static constexpr std::size_t page_size = ENTT_SPARSE_PAGE;
};
```

Sources: [src/entt/entity/entity.hpp:26-29](), [test/entt/entity/entity.cpp:8-32](), [test/example/custom_identifier.cpp:6-58]()

### Entity Operations

The `basic_entt_traits` class provides static methods for entity manipulation [src/entt/entity/entity.hpp:80-155]():

```mermaid
graph LR
    Entity["Entity Identifier<br/>Combined bits"]
    
    ToIntegral["to_integral()<br/>Full value<br/>[entity.hpp:85-87]"]
    ToEntity["to_entity()<br/>Entity part only<br/>[entity.hpp:94-96]"]
    ToVersion["to_version()<br/>Version part only<br/>[entity.hpp:103-109]"]
    
    Construct["construct(entity, version)<br/>Build from parts<br/>[entity.hpp:131-137]"]
    Combine["combine(lhs, rhs)<br/>Mix two values<br/>[entity.hpp:149-155]"]
    Next["next(value)<br/>Successor<br/>[entity.hpp:116-119]"]
    
    Entity --> ToIntegral
    Entity --> ToEntity
    Entity --> ToVersion
    
    ToEntity --> Construct
    ToVersion --> Construct
    Construct --> Entity
    
    Entity --> Combine
    Entity --> Next
```

**Diagram: Entity Trait Operations**

The `to_integral` function converts an entity to its underlying representation [src/entt/entity/entity.hpp:85-87](). The `to_entity` function extracts just the entity ID bits using the entity mask [src/entt/entity/entity.hpp:94-96](). The `to_version` function extracts and shifts the version bits [src/entt/entity/entity.hpp:103-109](), accounting for configurations with zero version bits.

The `construct` function builds an entity from separate entity and version values [src/entt/entity/entity.hpp:131-137](), properly masking and shifting the components. The `combine` function merges the entity part of one identifier with the version part of another [src/entt/entity/entity.hpp:149-155]().

The `next` function increments the version, wrapping to zero when the version mask is reached [src/entt/entity/entity.hpp:116-119](). This is used when recycling entity IDs.

Sources: [src/entt/entity/entity.hpp:80-155](), [test/entt/entity/entity.cpp:43-117]()

### Null and Tombstone Values

EnTT provides two special entity values:

- `entt::null` - represents an invalid/uninitialized entity [src/entt/entity/entity.hpp:204-257]()
- `entt::tombstone` - represents a deleted entity slot [src/entt/entity/entity.hpp:284-342]()

Both are implemented as types convertible to any entity type [src/entt/entity/entity.hpp:210-215](), [src/entt/entity/entity.hpp:290-295](), constructed with maximum entity and version bits set. The null value uses the entity part for comparison [src/entt/entity/entity.hpp:242-245](), while tombstone uses the version part [src/entt/entity/entity.hpp:322-330]().

These values integrate seamlessly with custom entity types through the conversion operator and comparison operators.

Sources: [src/entt/entity/entity.hpp:204-385](), [test/entt/entity/entity.cpp:119-163]()

## Integration with Standard Library

EnTT's type lists and value lists integrate with the C++ standard library through `std::tuple_size` and `std::tuple_element` specializations.

For `type_list`, the specializations enable structured binding and tuple-like operations [src/entt/core/type_traits.hpp:910-913]():

```cpp
template<typename... Type>
struct std::tuple_size<entt::type_list<Type...>>
    : std::integral_constant<std::size_t, entt::type_list<Type...>::size> {};

template<std::size_t Index, typename... Type>
struct std::tuple_element<Index, entt::type_list<Type...>>
    : entt::type_list_element<Index, entt::type_list<Type...>> {};
```

Similarly, `value_list` provides the same interface [src/entt/core/type_traits.hpp:915-919](), though `tuple_element<Index, value_list<Value...>>` provides only a `type` member (the type of the value at that index).

These specializations allow type and value lists to be used with standard library facilities expecting tuple-like types, such as `std::get`, `std::tuple_size_v`, and `std::tuple_element_t`.

Sources: [src/entt/core/type_traits.hpp:909-921](), [test/entt/core/type_traits.cpp:126-133](), [test/entt/core/type_traits.cpp:166-172]()

---

# Page: Advanced Features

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

# Page: Process and Task Scheduling

# Process and Task Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/entt/process/fwd.hpp
- src/entt/process/process.hpp
- src/entt/process/scheduler.hpp
- test/entt/process/process.cpp
- test/entt/process/scheduler.cpp

</details>



## Purpose and Scope

The Process and Task Scheduling system provides cooperative scheduling of time-based tasks through a state machine-based process model. This system enables:

- **Cooperative process execution**: Tasks that run incrementally over multiple update cycles
- **Process lifecycle management**: Automatic handling of process states and transitions
- **Process chaining**: Sequential execution of processes based on success/failure outcomes
- **Flexible scheduling**: Managing multiple concurrent processes with a centralized scheduler

For event-driven reactive programming, see [Signal and Event System](#5). For ECS-based component lifecycle hooks, see [Signals and Component Lifecycle](#3.5).

**Sources:** [src/entt/process/process.hpp:23-70](), [src/entt/process/scheduler.hpp:16-34]()

---

## Core Components

The process system consists of two primary classes:

| Component | Purpose | Location |
|-----------|---------|----------|
| `basic_process<Delta, Allocator>` | Base class for all processes with state machine | [src/entt/process/process.hpp:72-288]() |
| `basic_scheduler<Delta, Allocator>` | Manages and executes multiple processes | [src/entt/process/scheduler.hpp:36-223]() |
| `process_adaptor<Delta, Func, Allocator>` | Internal adaptor for lambda/functor processes | [src/entt/process/process.hpp:293-309]() |

Common type aliases for `std::uint32_t` delta time:
- `entt::process` = `basic_process<std::uint32_t>`
- `entt::scheduler` = `basic_scheduler<std::uint32_t>`

**Sources:** [src/entt/process/fwd.hpp:9-19]()

---

## Process State Machine

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> idle: "Process created"
    idle --> running: "tick() called"
    running --> paused: "pause()"
    paused --> running: "unpause()"
    running --> succeeded: "succeed()"
    running --> failed: "fail()"
    running --> aborted: "abort()"
    paused --> aborted: "abort()"
    succeeded --> finished: "tick() invokes succeeded()"
    failed --> rejected: "tick() invokes failed()"
    aborted --> rejected: "tick() invokes aborted()"
    finished --> [*]
    rejected --> [*]
```

### State Enumeration

The process state is managed by an internal enum at [src/entt/process/process.hpp:73-82]():

| State | Meaning | Query Method |
|-------|---------|--------------|
| `idle` | Process created but not yet started | N/A |
| `running` | Process actively executing | `alive()` returns `true` |
| `paused` | Process temporarily suspended | `alive()` and `paused()` return `true` |
| `succeeded` | Process requested success termination | Internal transition state |
| `failed` | Process requested failure termination | Internal transition state |
| `aborted` | Process explicitly aborted | Internal transition state |
| `finished` | Process completed successfully | `finished()` returns `true` |
| `rejected` | Process terminated with errors | `rejected()` returns `true` |

**Sources:** [src/entt/process/process.hpp:73-82](), [src/entt/process/process.hpp:186-212]()

---

## Basic Process Class

### Class Definition and Lifecycle Hooks

The `basic_process` template at [src/entt/process/process.hpp:72]() provides the foundation for all processes:

#### Key Type Definitions

```cpp
// From src/entt/process/process.hpp:93-98
using allocator_type = Allocator;
using delta_type = Delta;
using handle_type = std::shared_ptr<basic_process>;
```

#### Virtual Lifecycle Methods

Derived classes override these methods to implement custom behavior:

| Method | Signature | When Called | Purpose |
|--------|-----------|-------------|---------|
| `update` | `void update(const Delta, void *)` | Every tick while running | Main process logic |
| `succeeded` | `void succeeded()` | After `succeed()` transition | Success cleanup hook |
| `failed` | `void failed()` | After `fail()` transition | Failure cleanup hook |
| `aborted` | `void aborted()` | After `abort()` transition | Abort cleanup hook |

**Default behavior:** If `update()` is not overridden, the process automatically aborts at [src/entt/process/process.hpp:84-86]().

**Sources:** [src/entt/process/process.hpp:84-90](), [src/entt/process/process.hpp:23-60]()

### Control Methods

#### State Transition Methods

```cpp
// From src/entt/process/process.hpp
void abort();     // Lines 142-146
void succeed();   // Lines 152-156
void fail();      // Lines 162-166
void pause();     // Lines 169-173
void unpause();   // Lines 176-180
```

All control methods only affect processes in the `alive()` state (running or paused).

#### State Query Methods

```cpp
bool alive() const;     // Returns true if running or paused
bool finished() const;  // Returns true if successfully completed
bool paused() const;    // Returns true if paused
bool rejected() const;  // Returns true if failed/aborted
```

**Sources:** [src/entt/process/process.hpp:142-212]()

### Process Execution: The tick() Method

The `tick()` method at [src/entt/process/process.hpp:253-283]() drives the state machine:

```mermaid
flowchart TD
    Start["tick(delta, data)"] --> CheckState{"Current State?"}
    CheckState -->|"idle or running"| SetRunning["Set state = running"]
    CheckState -->|"paused"| Skip["Skip update"]
    SetRunning --> CallUpdate["Call update(delta, data)"]
    CallUpdate --> CheckTransition{"State after update?"}
    Skip --> CheckTransition
    CheckTransition -->|"succeeded"| CallSucceeded["Call succeeded()"]
    CheckTransition -->|"failed"| CallFailed["Call failed()"]
    CheckTransition -->|"aborted"| CallAborted["Call aborted()"]
    CheckTransition -->|"still running/paused"| End["Return"]
    CallSucceeded --> SetFinished["Set state = finished"]
    CallFailed --> SetRejected1["Set state = rejected"]
    CallAborted --> SetRejected2["Set state = rejected"]
    SetFinished --> End
    SetRejected1 --> End
    SetRejected2 --> End
```

**Note:** State transitions occur in two phases:
1. The `update()` method calls `succeed()`, `fail()`, or `abort()`
2. The `tick()` method then invokes the corresponding lifecycle hook

**Sources:** [src/entt/process/process.hpp:253-283]()

---

## Process Chaining

### The then() Method

Processes can be chained to execute sequentially. When a process completes successfully, it's replaced by its child process. The child is discarded if the parent fails or is aborted.

#### Creating Child Processes

```cpp
// From src/entt/process/process.hpp:221-238

// Chain with a specific process type
template<typename Type, typename... Args>
basic_process& then(Args&&... args);

// Chain with a lambda or functor
template<typename Func>
basic_process& then(Func func);
```

#### Accessing the Child

```cpp
// From src/entt/process/process.hpp:244-246
handle_type peek();  // Returns shared_ptr to child without releasing ownership
```

**Sources:** [src/entt/process/process.hpp:215-246]()

### Chaining Mechanism

```mermaid
flowchart LR
    subgraph "Process A"
        A_Update["update()"]
        A_Succeed["succeed()"]
    end
    
    subgraph "Process B (child)"
        B_State["State: idle"]
        B_Update["Activated on A success"]
    end
    
    subgraph "Process C (grandchild)"
        C_State["State: idle"]
        C_Update["Activated on B success"]
    end
    
    A_Update --> A_Succeed
    A_Succeed -.->|"finished() = true"| B_Update
    B_Update -.->|"If successful"| C_Update
    
    A_Succeed -->|"fail() or abort()"| Discard["B and C discarded"]
```

The chain is stored as a linked list via the `next` member at [src/entt/process/process.hpp:286]().

**Sources:** [src/entt/process/process.hpp:221-246](), [src/entt/process/process.hpp:286]()

---

## Basic Scheduler

### Class Structure

The `basic_scheduler` at [src/entt/process/scheduler.hpp:36]() manages a collection of processes:

#### Internal Storage

```cpp
// From src/entt/process/scheduler.hpp:37-40
using container_type = std::vector<std::shared_ptr<base_type>, container_allocator>;
// Stored in: compressed_pair<container_type, allocator_type> handlers
```

#### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `attach<Type>(Args...)` | Returns `type&` | Schedule a new process |
| `attach(Func)` | Returns `type&` | Schedule a lambda/functor |
| `update(delta, data)` | `void` | Execute all processes for one tick |
| `abort(immediate)` | `void` | Abort all scheduled processes |
| `clear()` | `void` | Discard all processes without aborting |
| `size()` | `size_type` | Number of currently scheduled processes |
| `empty()` | `bool` | Returns true if no processes scheduled |

**Sources:** [src/entt/process/scheduler.hpp:42-223]()

### Scheduler Update Cycle

The `update()` method at [src/entt/process/scheduler.hpp:183-199]() implements the cooperative scheduling:

```mermaid
flowchart TD
    Start["update(delta, data)"] --> Loop["Iterate all processes (reverse)"]
    Loop --> Tick["Call process->tick(delta, data)"]
    Tick --> CheckFinished{"process->finished()?"}
    CheckFinished -->|"Yes"| ReplaceWithChild["Replace with child<br/>elem = elem->peek()"]
    CheckFinished -->|"No"| CheckRejected{"process->rejected()?"}
    ReplaceWithChild --> CheckRejected
    CheckRejected -->|"Yes or null"| SwapAndRemove["Swap with back()<br/>and pop_back()"]
    CheckRejected -->|"No"| NextProcess["Continue to next"]
    SwapAndRemove --> NextProcess
    NextProcess --> MoreProcesses{"More processes?"}
    MoreProcesses -->|"Yes"| Loop
    MoreProcesses -->|"No"| End["Return"]
```

**Key behaviors:**
1. **Reverse iteration** prevents issues when processes spawn new processes
2. **Finished processes** are replaced by their child (if any)
3. **Rejected or null processes** are removed via swap-and-pop
4. **Active processes** remain in the scheduler

**Sources:** [src/entt/process/scheduler.hpp:183-199]()

### Scheduling Processes

#### Attaching Process Types

```cpp
// From src/entt/process/scheduler.hpp:153-157
template<typename Type, typename... Args>
type& attach(Args&&... args) {
    const auto& allocator = handlers.second();
    return *handlers.first().emplace_back(
        std::allocate_shared<Type>(allocator, allocator, std::forward<Args>(args)...)
    );
}
```

#### Attaching Lambda/Functor

```cpp
// From src/entt/process/scheduler.hpp:165-170
template<typename Func>
type& attach(Func func) {
    const auto& allocator = handlers.second();
    using process_type = internal::process_adaptor<delta_type, Func, allocator_type>;
    return *handlers.first().emplace_back(
        std::allocate_shared<process_type>(allocator, allocator, std::move(func))
    );
}
```

**Sources:** [src/entt/process/scheduler.hpp:146-170]()

### Aborting Processes

The `abort()` method at [src/entt/process/scheduler.hpp:211-219]() provides two modes:

```cpp
void abort(const bool immediate = false);
```

- **Deferred abort** (`immediate = false`): Calls `abort()` on all processes, lifecycle hooks invoked on next `update()`
- **Immediate abort** (`immediate = true`): Calls `abort()` and immediately `tick({})` to invoke hooks

**Sources:** [src/entt/process/scheduler.hpp:211-219]()

---

## Lambda and Functor Support

### Process Adaptor Pattern

The `process_adaptor` at [src/entt/process/process.hpp:293-309]() wraps callables into processes:

```mermaid
classDiagram
    class basic_process~Delta Allocator~ {
        <<abstract>>
        +update(delta, data)* void
        +tick(delta, data) void
    }
    
    class process_adaptor~Delta Func Allocator~ {
        -Func func
        +update(delta, data) void
    }
    
    class "User Lambda" {
        operator()(process&, delta, data)
    }
    
    basic_process <|-- process_adaptor
    process_adaptor --> "User Lambda" : stores and invokes
```

### Adaptor Implementation

```cpp
// From src/entt/process/process.hpp:294-309
template<typename Delta, typename Func, typename Allocator>
struct process_adaptor: public basic_process<Delta, Allocator> {
    void update(const delta_type delta, void* data) override {
        func(*this, delta, data);  // Invokes the lambda with process reference
    }
private:
    Func func;
};
```

**Lambda signature:** `void(basic_process&, Delta, void*)`

The lambda receives:
1. A reference to the process itself (for calling `succeed()`, `fail()`, etc.)
2. The elapsed time delta
3. Optional user data pointer

**Sources:** [src/entt/process/process.hpp:293-309]()

---

## Memory Management

### Allocator Support

Both `basic_process` and `basic_scheduler` are allocator-aware:

```cpp
// Process allocator
explicit basic_process(const allocator_type& allocator);
allocator_type get_allocator() const noexcept;

// Scheduler allocator
explicit basic_scheduler(const allocator_type& allocator);
allocator_type get_allocator() const noexcept;
```

Child processes created with `then()` inherit the parent's allocator at [src/entt/process/process.hpp:223-224]().

**Sources:** [src/entt/process/process.hpp:108-139](), [src/entt/process/scheduler.hpp:60-118]()

### Shared Pointer Ownership

```mermaid
graph TD
    subgraph "Scheduler"
        Vector["vector&lt;shared_ptr&lt;process&gt;&gt;"]
    end
    
    subgraph "Process A"
        NextA["shared_ptr&lt;Process B&gt;<br/>(next child)"]
    end
    
    subgraph "Process B"
        NextB["shared_ptr&lt;Process C&gt;<br/>(next child)"]
    end
    
    subgraph "User Code"
        UserHandle["shared_ptr from<br/>shared_from_this()"]
    end
    
    Vector -->|"owns"| NextA
    NextA -->|"owns"| NextB
    UserHandle -.->|"optional reference"| NextA
```

Processes use `std::enable_shared_from_this` at [src/entt/process/process.hpp:72]() to allow user code to obtain handles:

```cpp
auto process = std::make_shared<MyProcess>();
auto handle = process->shared_from_this();
```

**Sources:** [src/entt/process/process.hpp:72](), [src/entt/process/process.hpp:98]()

---

## Usage Patterns

### Custom Process Class

```cpp
// Typical derived process implementation
class MyProcess : public entt::process {
    void update(const delta_type delta, void* data) override {
        elapsed_time += delta;
        
        if (elapsed_time >= target_time) {
            succeed();  // Terminate successfully
        }
    }
    
    void succeeded() override {
        // Cleanup or notification logic
    }
    
private:
    float elapsed_time = 0.0f;
    float target_time = 5.0f;
};
```

**Sources:** [test/entt/process/process.cpp:7-36]()

### Basic Scheduler Usage

```cpp
entt::scheduler scheduler;

// Attach a custom process type
scheduler.attach<MyProcess>();

// Attach a lambda process
scheduler.attach([](entt::process& proc, std::uint32_t delta, void* data) {
    // Process logic
    if (/* some condition */) {
        proc.succeed();
    }
});

// Update all processes each frame
while (!scheduler.empty()) {
    scheduler.update(elapsed_delta_time);
}
```

**Sources:** [test/entt/process/scheduler.cpp:51-81](), [test/entt/process/scheduler.cpp:151-177]()

### Process Chaining

```cpp
scheduler.attach<FirstProcess>()
    .then<SecondProcess>()
    .then<ThirdProcess>()
    .then([](entt::process& proc, auto delta, void* data) {
        // Final process in chain
        proc.succeed();
    });

// Execution flow:
// 1. FirstProcess runs until succeed() or fail()
// 2. If succeeded -> SecondProcess starts
// 3. If succeeded -> ThirdProcess starts
// 4. If succeeded -> Lambda runs
// If any process fails/aborts, the chain is broken
```

**Sources:** [test/entt/process/scheduler.cpp:124-149]()

### Passing User Data

```cpp
struct GameState {
    int score;
    float time_remaining;
};

GameState state{100, 60.0f};

scheduler.attach([](entt::process& proc, std::uint32_t delta, void* data) {
    auto* game_state = static_cast<GameState*>(data);
    game_state->time_remaining -= delta / 1000.0f;
    
    if (game_state->time_remaining <= 0.0f) {
        proc.succeed();
    }
});

scheduler.update(delta_milliseconds, &state);
```

**Sources:** [test/entt/process/process.cpp:267-286](), [test/entt/process/scheduler.cpp:31-49]()

### Spawning Processes from Within Processes

```cpp
scheduler.attach([&scheduler](entt::process& proc, auto delta, void* data) {
    // Spawn another process during update
    scheduler.attach<SomeOtherProcess>();
    proc.succeed();
});
```

The scheduler's reverse iteration at [src/entt/process/scheduler.hpp:184]() ensures newly spawned processes don't execute in the same tick.

**Sources:** [test/entt/process/scheduler.cpp:179-194]()

### Immediate vs Deferred Abort

```cpp
// Deferred abort - aborted() hooks called on next update()
scheduler.abort(false);
scheduler.update(0);  // Hooks invoked here

// Immediate abort - aborted() hooks called immediately
scheduler.abort(true);  // Hooks invoked before return
```

**Sources:** [src/entt/process/scheduler.hpp:211-219]()

---

## Integration Points

### Relationship to Other Systems

```mermaid
graph TB
    Process["basic_process<br/>basic_scheduler"]
    Signal["Signal System<br/>(delegate, sigh)"]
    Registry["Registry<br/>(ECS)"]
    UserCode["User Application Code"]
    
    Process -.->|"No direct dependency"| Signal
    Process -.->|"No direct dependency"| Registry
    UserCode -->|"Uses"| Process
    UserCode -->|"May combine with"| Signal
    UserCode -->|"May combine with"| Registry
    
    Note1["Processes can trigger signals<br/>or modify registry"]
    Note2["Signals can control processes"]
    
    Process -.-> Note1
    Signal -.-> Note2
```

The process system is **independent** from other EnTT systems. Common integration patterns:

- **With Registry**: Processes manipulate entities/components during `update()`
- **With Signals**: Processes emit signals when state changes occur
- **With Dispatcher**: Processes handle or trigger events

**Sources:** [src/entt/process/process.hpp:1-16](), [src/entt/process/scheduler.hpp:1-14]()

---

## Type Aliases and Forward Declarations

Default type aliases for common use cases:

```cpp
// From src/entt/process/fwd.hpp:13-19
using process = basic_process<std::uint32_t>;
using scheduler = basic_scheduler<std::uint32_t>;
```

Custom delta types are supported:

```cpp
// Float-based delta time
using float_process = entt::basic_process<float>;
using float_scheduler = entt::basic_scheduler<float>;

// Custom time type
struct GameTime { /* ... */ };
using game_process = entt::basic_process<GameTime>;
```

**Sources:** [src/entt/process/fwd.hpp:9-19]()

---

# Page: Building and Integration

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- LICENSE
- README.md
- build/.gitignore
- src/entt/entt.hpp
- test/CMakeLists.txt

</details>



This document covers EnTT's debugging and development utilities, primarily the `davey` inspector tool for runtime introspection of ECS data. The davey tool provides an ImGui-based interface for examining entities, components, and storage systems at runtime.

For information about the meta reflection system that powers these tools, see [Meta Reflection System](#4). For core ECS concepts, see [Entity Component System](#3).

## Purpose and Scope

EnTT's development tools focus on runtime debugging and introspection capabilities. The primary tool is the `davey` inspector, which leverages EnTT's meta reflection system to provide deep inspection of ECS state through an interactive ImGui interface. These tools are designed for development and debugging scenarios where understanding runtime ECS state is critical.

## Davey Inspector Architecture

The `davey` inspector is the core development tool in EnTT, providing ImGui-based introspection for all major ECS types. It operates through a set of overloaded functions that can inspect registries, views, storage objects, and individual components.

### Core Components

```mermaid
graph TB
    subgraph "Davey Inspector System"
        DAVEY_API["davey()"]
        PRESENT_ELEMENT["present_element()"]
        PRESENT_STORAGE["present_storage()"]
        PRESENT_ENTITY["present_entity()"] 
        PRESENT_VIEW["present_view()"]
    end
    
    subgraph "Target ECS Objects"
        REGISTRY["basic_registry"]
        STORAGE["basic_storage"]
        VIEW["basic_view"]
        COMPONENTS["Component Objects"]
    end
    
    subgraph "Supporting Systems"
        META_CTX["meta_ctx"]
        META_TYPE["meta_type"]
        META_ANY["meta_any"]
        IMGUI["ImGui Framework"]
    end
    
    DAVEY_API --> PRESENT_STORAGE
    DAVEY_API --> PRESENT_ENTITY
    DAVEY_API --> PRESENT_VIEW
    PRESENT_ELEMENT --> META_ANY
    PRESENT_STORAGE --> PRESENT_ELEMENT
    PRESENT_ENTITY --> PRESENT_ELEMENT
    PRESENT_VIEW --> PRESENT_ELEMENT
    
    REGISTRY --> DAVEY_API
    STORAGE --> DAVEY_API
    VIEW --> DAVEY_API
    COMPONENTS --> PRESENT_ELEMENT
    
    META_CTX --> PRESENT_STORAGE
    META_TYPE --> PRESENT_ELEMENT
    PRESENT_ELEMENT --> IMGUI
```

Sources: [src/entt/tools/davey.hpp:1-326]()

### Function Overloads and Entry Points

The `davey` function provides multiple entry points for different ECS objects:

| Function Signature | Purpose | Context Required |
|-------------------|---------|------------------|
| `davey(const meta_ctx&, const basic_registry&)` | Registry inspection with custom meta context | Yes |
| `davey(const basic_registry&)` | Registry inspection using default context | No |
| `davey(const meta_ctx&, const basic_storage&)` | Storage inspection with custom meta context | Yes |
| `davey(const basic_storage&)` | Storage inspection using default context | No |
| `davey(const meta_ctx&, const basic_view&)` | View inspection with custom meta context | Yes |
| `davey(const basic_view&)` | View inspection using default context | No |

Sources: [src/entt/tools/davey.hpp:232-322]()

## Meta Reflection Integration

The davey inspector relies heavily on EnTT's meta reflection system to provide meaningful component introspection. Without proper meta registration, components appear as raw type names without detailed field inspection.

### Meta Registration Requirements

```mermaid
flowchart TD
    subgraph "Component Registration Flow"
        COMPONENT["Component Type"]
        META_FACTORY["meta_factory<T>()"]
        TYPE_REG[".type(name)"]
        DATA_REG[".data<&T::field>(name)"]
        REGISTERED["Registered Meta Type"]
    end
    
    subgraph "Davey Inspection Flow"
        DAVEY_CALL["davey(registry)"]
        RESOLVE["resolve(ctx, type_info)"]
        PRESENT["present_element()"]
        IMGUI_OUTPUT["ImGui Display"]
    end
    
    COMPONENT --> META_FACTORY
    META_FACTORY --> TYPE_REG
    TYPE_REG --> DATA_REG
    DATA_REG --> REGISTERED
    
    REGISTERED --> RESOLVE
    DAVEY_CALL --> RESOLVE
    RESOLVE --> PRESENT
    PRESENT --> IMGUI_OUTPUT
```

Sources: [testbed/meta/meta.cpp:10-36](), [src/entt/tools/davey.hpp:138-160]()

### Component Data Type Support

The `present_element` function handles various data types automatically:

| Data Type Category | Display Method | Example |
|-------------------|----------------|---------|
| String types (`const char*`, `std::string`) | Direct text display | `name: "EntityName"` |
| Entity references | Entity ID formatting | `parent: 42 [42/1]` |
| Enumerations | Enum name lookup | `state: IDLE` |
| Arithmetic types | Type-specific formatting | `health: 100.0` |
| Pointer-like types | Recursive expansion | Expandable tree node |
| Sequence containers | Indexed elements | `[0]`, `[1]`, etc. |
| Associative containers | Key-value pairs | `key`/`value` nodes |
| Class types | Recursive field inspection | Expandable tree node |

Sources: [src/entt/tools/davey.hpp:28-135]()

## Integration with ImGui

The davey inspector integrates seamlessly with ImGui applications, requiring minimal setup beyond ImGui initialization and component meta registration.

### Basic Integration Pattern

The typical integration involves creating ImGui windows that call davey functions:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ImGui as "ImGui Framework"
    participant Davey as "davey()"
    participant Meta as "Meta System"
    participant Registry as "ECS Registry"
    
    App->>ImGui: ImGui::Begin("Inspector")
    App->>Davey: davey(registry)
    Davey->>Meta: resolve(type_info)
    Davey->>Registry: iterate entities/storage
    Davey->>ImGui: ImGui::TreeNode(), ImGui::Text()
    Meta->>Davey: component field data
    Registry->>Davey: entity/component data
    ImGui->>App: rendered inspection UI
    App->>ImGui: ImGui::End()
```

Sources: [testbed/system/imgui_system.cpp:11-23]()

## Registry Inspection Interface

When inspecting a registry, davey provides a tabbed interface with two main views:

### Entity Tab
Displays all entities with expandable component trees. Each entity shows:
- Entity ID in format: `integral_id [entity_id/version]`
- All attached components as expandable nodes
- Component field data with recursive expansion

### Storage Tab  
Shows all component storage pools with:
- Storage type name and entity count
- Expandable list of all entities in each storage
- Component data for each entity

Sources: [src/entt/tools/davey.hpp:281-310]()

## Usage Examples

### Complete Integration Example

A complete davey integration requires meta registration and ImGui window creation:

```mermaid
graph LR
    subgraph "Setup Phase"
        SETUP["meta_setup()"]
        FACTORY["meta_factory calls"]
        REGISTRATION["Component registration"]
    end
    
    subgraph "Runtime Phase"
        IMGUI_BEGIN["ImGui::Begin()"]
        DAVEY_CALL["davey(registry)"]
        IMGUI_END["ImGui::End()"]
    end
    
    subgraph "Display Features"
        ENTITY_TAB["Entity inspection"]
        STORAGE_TAB["Storage pools"]
        COMPONENT_FIELDS["Field-level data"]
    end
    
    SETUP --> FACTORY
    FACTORY --> REGISTRATION
    REGISTRATION --> IMGUI_BEGIN
    IMGUI_BEGIN --> DAVEY_CALL
    DAVEY_CALL --> ENTITY_TAB
    DAVEY_CALL --> STORAGE_TAB
    DAVEY_CALL --> COMPONENT_FIELDS
    COMPONENT_FIELDS --> IMGUI_END
```

The testbed demonstrates this pattern with separate windows for registry, view, and storage inspection.

Sources: [testbed/system/imgui_system.cpp:1-25](), [testbed/meta/meta.cpp:1-38]()

## Advanced Inspection Features

### Recursive Entity References
When components contain entity references, davey automatically creates expandable nodes that show the referenced entity's components, preventing infinite recursion through careful tree management.

### Container Support
The inspector handles standard containers (vectors, maps, etc.) by creating indexed or key-value tree nodes, allowing inspection of complex component data structures.

### Context-Aware Display
Different overloads allow specifying custom meta contexts, enabling inspection of components registered in specific contexts rather than the global meta registry.

Sources: [src/entt/tools/davey.hpp:162-185](), [src/entt/tools/davey.hpp:79-124]()

## Tool Header Organization

The tools module is accessed through a single header that includes all development utilities:

| Header | Purpose |
|--------|---------|
| `entt/tools.hpp` | Main tools include |
| `entt/tools/davey.hpp` | Davey inspector implementation |

Sources: [src/entt/tools.hpp:1-4]()