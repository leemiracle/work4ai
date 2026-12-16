<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 8 Building and Integration · fetched 2026-11-12 -->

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