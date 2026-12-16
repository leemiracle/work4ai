<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 7 C++ API · fetched 2026-11-12 -->

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/flecs/addons/cpp/entity.hpp
- include/flecs/addons/cpp/entity_view.hpp
- include/flecs/addons/cpp/flecs.hpp
- include/flecs/addons/cpp/impl/world.hpp
- include/flecs/addons/cpp/mixins/entity/builder.hpp
- include/flecs/addons/cpp/mixins/entity/impl.hpp
- include/flecs/addons/cpp/world.hpp
- test/cpp/project.json
- test/cpp/src/Entity.cpp
- test/cpp/src/Enum.cpp
- test/cpp/src/Observer.cpp
- test/cpp/src/Query.cpp
- test/cpp/src/main.cpp

</details>



The C++ API provides a modern C++17 interface that wraps the core C API of Flecs. It offers type-safe component registration, fluent entity builder patterns, compile-time enum reflection, and a module system for code organization. The API leverages templates and metaprogramming to provide automatic type registration while maintaining zero-cost abstractions over the underlying C implementation.

## Architecture and Design

The C++ API is implemented as a thin wrapper layer that translates C++ constructs into C API calls. All C++ types ultimately resolve to `flecs::entity_t` identifiers in the C world, enabling seamless interoperation.

### API Layer Structure

```mermaid
graph TB
    subgraph "User Code Layer"
        App["Application Code"]
        UserComp["User Components<br/>struct Position { ... }"]
    end
    
    subgraph "C++ API Layer"
        World["flecs::world<br/>RAII world wrapper"]
        Entity["flecs::entity<br/>Entity handle"]
        Component["flecs::component<T><br/>Type registration"]
        Builder["flecs::entity_builder<br/>Fluent API (CRTP)"]
        Module["Module system<br/>_::import<T>()"]
    end
    
    subgraph "Type Registration Layer"
        TypeImpl["_::type_impl<T><br/>Static component data"]
        TypeHooks["ecs_type_hooks_t<br/>Lifecycle callbacks"]
        Registration["ecs_cpp_component_register()<br/>C registration bridge"]
        EnumReflect["_::enum_type<E><br/>Compile-time enum data"]
    end
    
    subgraph "C Core Layer"
        WorldT["ecs_world_t*<br/>World container"]
        EntityT["ecs_entity_t<br/>64-bit ID"]
        ComponentT["EcsComponent<br/>Component metadata"]
    end
    
    App --> World
    App --> UserComp
    UserComp --> Component
    World --> Entity
    Entity --> Builder
    World --> Module
    
    Component --> TypeImpl
    Entity --> TypeImpl
    Module --> TypeImpl
    TypeImpl --> Registration
    TypeImpl --> TypeHooks
    TypeImpl --> EnumReflect
    
    Registration --> ComponentT
    World --> WorldT
    Entity --> EntityT
    Module --> WorldT
    
    style TypeImpl fill:#f9f9f9
    style Registration fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/world.hpp:233-276](), [include/flecs/addons/cpp/flecs.hpp:16-45](), [include/flecs/addons/cpp/entity_view.hpp:30-54]()

### Core Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `flecs::world` | RAII world container with reference counting | `entity()`, `component<T>()`, `import<T>()`, `progress()` |
| `flecs::entity_view` | Readonly entity handle | `get<T>()`, `has<T>()`, `each()`, `target()` |
| `flecs::entity` | Mutable entity handle extending entity_view | Inherits builder operations |
| `flecs::entity_builder<Self>` | CRTP base providing fluent operations | `add<T>()`, `set<T>()`, `remove<T>()` |
| `flecs::component<T>` | Component registration and hooks | `on_add()`, `on_set()`, `on_remove()` |

**Sources:** [include/flecs/addons/cpp/world.hpp:236](), [include/flecs/addons/cpp/entity_view.hpp:30](), [include/flecs/addons/cpp/mixins/entity/builder.hpp:14-15](), [include/flecs/addons/cpp/entity.hpp:29-30]()

## Child Pages

This page provides a high-level overview of the C++ API. For deep technical details, refer to the following child pages:

- **[Component Registration](#7.1)**: Detailed documentation on template-based component registration, type reflection via `_::type<T>`, and lifecycle hooks.
- **[Entity Builder API](#7.2)**: Comprehensive guide to the fluent entity builder interface, method chaining, and the `entity_view` hierarchy.
- **[Enum Reflection](#7.3)**: Details on compile-time enum reflection, automatic registration of constants, and using enums as components or tags.
- **[Query and System Builders](#7.4)**: Documentation for type-safe query and system builders, lambda integration, and the delegate bridge.
- **[World and Modules](#7.5)**: Overview of the C++ world interface, RAII lifecycle, and the module import system.

## World Management

The `flecs::world` class is the primary entry point for the C++ API. It wraps `ecs_world_t*` and manages world lifecycle with reference counting, ensuring proper cleanup when the last reference is released.

### World Lifecycle

```mermaid
graph LR
    subgraph "World Construction"
        Ctor1["world()<br/>Default constructor"]
        Ctor2["world(argc, argv)<br/>With arguments"]
        Ctor3["world(ecs_world_t*)<br/>Wrap existing"]
    end
    
    subgraph "Reference Management"
        Claim["flecs_poly_claim()<br/>Increment refcount"]
        Release["flecs_poly_release()<br/>Decrement refcount"]
        Fini["ecs_fini()<br/>Destroy world"]
    end
    
    subgraph "World Operations"
        InitBuiltin["init_builtin_components()<br/>Register core types"]
        Entity["entity()<br/>Create entities"]
        Component["component<T>()<br/>Register components"]
        Import["import<Module>()<br/>Load modules"]
        Progress["progress(delta)<br/>Frame tick"]
    end
    
    Ctor1 --> InitBuiltin
    Ctor2 --> InitBuiltin
    Ctor3 --> Claim
    
    InitBuiltin --> Entity
    InitBuiltin --> Component
    InitBuiltin --> Import
    
    Entity --> Progress
    Component --> Progress
    Import --> Progress
    
    Progress --> Release
    Release --> Fini
    
    style InitBuiltin fill:#f9f9f9
    style Claim fill:#f9f9f9
    style Release fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/world.hpp:236-320](), [include/flecs/addons/cpp/impl/world.hpp:12-50]()

For details on managing world state and stages, see **[World and Modules](#7.5)**.

## Component Registration

Component registration in the C++ API uses template metaprogramming to automatically extract type information and register components with the world. Each component type `T` has associated static data managed by `_::type<T>`.

### Component Registration Flow

```mermaid
graph TB
    subgraph "Template Entry Point"
        CompCall["world.component<Position>()"]
        TypeID["_::type<Position>::id(world)"]
    end
    
    subgraph "Type Implementation Layer"
        TypeImpl["_::type<Position><br/>Static component data"]
        SizeAlign["size()<br/>alignment()"]
    end
    
    subgraph "Registration Logic"
        RegisterID["type::id(world)<br/>Register with world"]
        CppRegister["ecs_cpp_component_register()<br/>C bridge function"]
    end
    
    subgraph "C World Registration"
        EntityInit["ecs_entity_init()<br/>Create entity"]
        CompInit["ecs_component_init()<br/>Register as component"]
    end
    
    CompCall --> TypeID
    TypeID --> TypeImpl
    TypeImpl --> RegisterID
    
    RegisterID --> CppRegister
    CppRegister --> EntityInit
    EntityInit --> CompInit
    
    style TypeImpl fill:#f9f9f9
    style CppRegister fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/world.hpp:81-97](), [include/flecs/addons/cpp/impl/world.hpp:12-30]()

For details on type reflection and lifecycle hooks, see **[Component Registration](#7.1)**.

## Entity Builder API

The entity builder API provides a fluent interface for entity construction using the CRTP (Curiously Recurring Template Pattern). This allows method chaining while maintaining the correct return type.

### Builder Pattern Structure

```mermaid
graph TB
    subgraph "Hierarchy"
        EntityView["flecs::entity_view<br/>Readonly operations"]
        EntityBuilder["flecs::entity_builder&lt;Self&gt;<br/>Mutable operations (CRTP)"]
        Entity["flecs::entity<br/>Final entity type"]
    end
    
    subgraph "Builder Operations"
        Add["add&lt;T&gt;()<br/>Add component/tag"]
        Set["set&lt;T&gt;(value)<br/>Set component value"]
        Emplace["emplace&lt;T&gt;(args...)<br/>Construct in-place"]
    end
    
    subgraph "Method Chaining"
        ToBase["to_base()<br/>Return Self&"]
        Chain["return to_base();"]
    end
    
    EntityView --> EntityBuilder
    EntityBuilder --> Entity
    
    EntityBuilder --> Add
    EntityBuilder --> Set
    EntityBuilder --> Emplace
    
    Add --> ToBase
    Set --> ToBase
    
    ToBase --> Chain
    
    style EntityBuilder fill:#f9f9f9
    style ToBase fill:#f9f9f9
```

**Sources:** [include/flecs/addons/cpp/mixins/entity/builder.hpp:14-17](), [include/flecs/addons/cpp/entity.hpp:29-32]()

For details on fluent entity construction and deferred operations, see **[Entity Builder API](#7.2)**.

## Enum Reflection

The C++ API provides compile-time enum reflection using template metaprogramming. This allows enums to be automatically registered as components or tags with the ECS.

### Enum Usage Example
The system supports both standard enums and `enum class` types. Constants can be added as pairs or checked for validity at runtime.

**Sources:** [test/cpp/src/Enum.cpp:3-13](), [include/flecs/addons/cpp/mixins/entity/builder.hpp:32-49]()

For details on constant discovery and registration, see **[Enum Reflection](#7.3)**.

## Queries and Systems

The C++ API provides type-safe builders for queries, systems, and observers. These builders support lambda integration and automatic type deduction for parameters.

### Query Iteration Example
```cpp
world.each<Position>([&](flecs::entity e, Position& p) {
    // Logic here
});
```

**Sources:** [test/cpp/src/Query.cpp:53-69](), [include/flecs/addons/cpp/entity_view.hpp:172-173]()

For details on building queries and systems with lambdas, see **[Query and System Builders](#7.4)**.

## Summary

The Flecs C++ API provides:

1.  **World Management**: RAII world container with reference counting and staging.
2.  **Component Registration**: Template-based automatic registration.
3.  **Entity Builder**: Fluent API for entity construction with method chaining.
4.  **Enum Reflection**: Compile-time reflection of enum constants.
5.  **Query Builders**: Type-safe query and system construction using lambdas.

**Sources:** [include/flecs/addons/cpp/flecs.hpp:1-190](), [include/flecs/addons/cpp/world.hpp:233-250](), [include/flecs/addons/cpp/entity.hpp:24-32]()

---

