<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 2 Getting Started · fetched 2026-11-12 -->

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

