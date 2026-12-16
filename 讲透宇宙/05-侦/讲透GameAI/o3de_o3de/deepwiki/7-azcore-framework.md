<!-- source: DeepWiki mcp.deepwiki.com · repo o3de/o3de · page 7 AzCore Framework · fetched 2026-11-12 -->

# AzCore Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Code/Framework/AzCore/AzCore/Math/ColorGradient.cpp
- Code/Framework/AzCore/AzCore/Math/ColorGradient.h
- Code/Framework/AzCore/AzCore/Math/CrcSerializer.cpp
- Code/Framework/AzCore/AzCore/Math/CrcSerializer.h
- Code/Framework/AzCore/AzCore/Math/MathReflection.cpp
- Code/Framework/AzCore/AzCore/RTTI/TypeInfo.h
- Code/Framework/AzCore/AzCore/RTTI/TypeInfoSimple.h
- Code/Framework/AzCore/AzCore/azcore_files.cmake
- Code/Framework/AzCore/AzCore/std/azstd_files.cmake
- Code/Framework/AzCore/AzCore/std/bit.h
- Code/Framework/AzCore/AzCore/std/containers/span.h
- Code/Framework/AzCore/AzCore/std/containers/span_fwd.h
- Code/Framework/AzCore/AzCore/std/ranges/filter_view.h
- Code/Framework/AzCore/AzCore/std/ranges/reverse_view.h
- Code/Framework/AzCore/AzCore/std/utility/expected.h
- Code/Framework/AzCore/Tests/AZStd/BitTests.cpp
- Code/Framework/AzCore/Tests/AZStd/RangesViewTests.cpp
- Code/Framework/AzCore/Tests/Math/ColorGradientTests.cpp
- Code/Framework/AzCore/Tests/Math/MathTest.h
- Code/Framework/AzCore/Tests/RTTI/IsTypeofBenchmarks.cpp
- Code/Framework/AzCore/Tests/Serialization/Json/CrcSerializerTests.cpp
- Code/Framework/AzCore/Tests/azcoretests_files.cmake
- Code/Framework/AzFramework/AzFramework/AzFrameworkModule.cpp
- Code/Framework/AzFramework/AzFramework/Quality/QualityCVarGroup.cpp
- Code/Framework/AzFramework/AzFramework/Quality/QualityCVarGroup.h
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyColorGradientCtrl.cpp
- Code/Framework/AzToolsFramework/AzToolsFramework/UI/PropertyEditor/PropertyColorGradientCtrl.hxx

</details>



The **AzCore Framework** is the foundational C++ library for the Open 3D Engine (O3DE). It provides essential low-level systems including memory management, a specialized entity-component model, a high-performance messaging system (EBus), and a robust reflection and serialization engine. AzCore is designed to be platform-agnostic and provides the core `AZStd` library (`Code/Framework/AzCore/AzCore/std/azstd_files.cmake`), which implements a subset of the C++ Standard Template Library (STL) optimized for game development.

As a parent page, this document provides a high-level overview of AzCore's major subsystems. For deep technical details, see the child pages:
- **[Entity and Component System](#7.1)** — AzCore entity-component model, ComponentApplication lifecycle, TransformComponent, entity contexts, EBus events, BehaviorContext reflection, Spawnable entities manager.
- **[Memory, Debugging, and Profiling](#7.2)** — AzCore allocators (SystemAllocator, PoolAllocator), debug trace infrastructure, CPU/GPU profiling via ImGui, the DOM value system, and asset manager loading.

Sources: [`Code/Framework/AzCore/AzCore/azcore_files.cmake:1-228](), [`Code/Framework/AzCore/AzCore/std/azstd_files.cmake:1-231]()

---

## Core Application Lifecycle

The lifecycle of an O3DE application is managed by `AZ::ComponentApplication` (`Code/Framework/AzCore/AzCore/Component/ComponentApplication.h`). It orchestrates the initialization of core systems, modules, and the main game loop. The application uses a `Descriptor` to configure memory limits and module loading. At runtime, the `Launcher` initializes the application and manages the tick loop (`Code/LauncherUnified/Launcher.cpp`).

### Application Startup Sequence
The startup sequence involves initializing the `AZ::Environment`, setting up memory allocators, and registering core components.

| Stage | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Pre-Init** | Sets up the `AZ::Environment` and basic tracing. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:177-183]() |
| **Memory Init** | Initializes the `SystemAllocator` and `AllocatorManager`. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:21-23]() |
| **Reflection** | Initializes the `ReflectionEnvironment` for RTTI and serialization. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:180-183]() |
| **Module Loading** | Loads engine modules and Gems via `ModuleManager`. | [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:52-53]() |

Sources: [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp:1-190](), [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.h:16-16]()

---

## EBus Messaging System

The **EBus** (Event Bus) is O3DE's primary communication pattern. It is a high-performance, type-safe notification and request system that replaces traditional singleton patterns and direct class dependencies (`Code/Framework/AzCore/AzCore/EBus/EBus.h`).

### EBus Architecture
EBuses are defined using `AZ::EBus<Interface>` (`Code/Framework/AzCore/AzCore/EBus/EBus.h`). They can be configured with different storage policies (e.g., `SingleHandler` vs `MultipleHandlers`) and addressing schemes (e.g., `AddressPolicy::ById`) defined in `AZ::EBus/Policies.h` (`Code/Framework/AzCore/AzCore/EBus/Policies.h`).

Diagram: EBus Component Interaction
```mermaid
graph TD
    subgraph "EBus_Core_Logic"
        Bus["AZ::EBus<Interface>"]
        Handler["AZ::EBus<Interface>::Handler"]
        Address["AZ::EBusId"]
    end

    Caller["AZ::Interface<T>::Get()"] -- "Broadcast/Event" --> Bus
    Bus -- "Dispatch" --> Handler
    Handler -- "BusConnect()" --> Bus
    
    style Bus stroke-width:2px
```

For details on EBus implementation and usage within the entity system, see **[Entity and Component System](#7.1)**.

Sources: [`Code/Framework/AzCore/AzCore/EBus/EBus.h:135-140](), [`Code/Framework/AzCore/AzCore/EBus/Policies.h:147-147]()

---

## Memory Management

AzCore implements a specialized memory allocation system to minimize fragmentation. The `AZ::SystemAllocator` serves as the primary entry point for engine allocations (`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.h`).

### Key Allocators
* **SystemAllocator**: The default allocator for engine-wide systems (`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.h`). It can be configured to use `MimallocSchema` or `AZ_OS_MALLOC` (`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp`).
* **PoolAllocator**: Optimized for frequent, fixed-size allocations (`Code/Framework/AzCore/AzCore/Memory/PoolAllocator.h`).
* **HphaAllocator**: A High Performance Heap Allocator, often implemented by `MimallocAllocator` (`Code/Framework/AzCore/Tests/Memory/AllocatorBenchmarks.cpp`).

For details on debugging leaks and profiling memory, see **[Memory, Debugging, and Profiling](#7.2)**.

Sources: [`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.h:16-16](), [`Code/Framework/AzCore/AzCore/Memory/PoolAllocator.h:15-15](), [`Code/Framework/AzCore/Tests/Memory/AllocatorBenchmarks.cpp:48-48](), [`Code/Framework/AzCore/AzCore/Memory/SystemAllocator.cpp:29-33]()

---

## Reflection and Serialization

AzCore provides a reflection system that allows C++ code to be inspected and manipulated at runtime. This is primarily used for serialization (saving/loading), UI generation, and scripting (`Code/Framework/AzCore/AzCore/RTTI/TypeInfo.h`).

### Contexts
Reflection is managed via specific contexts:
1. **SerializeContext**: Handles data persistence to XML, JSON, or Binary formats (`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp`).
2. **EditContext**: Provides metadata for property appearance in the Editor (`Code/Framework/AzCore/AzCore/Component/ComponentApplication.cpp`).
3. **BehaviorContext**: Bridges C++ classes and EBuses to scripting via `BehaviorClass` and `BehaviorMethod` (`Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h`).

### Data Object Model (DOM)
The `AZ::Dom::Value` (`Code/Framework/AzCore/AzCore/DOM/DomValue.h`) class provides a hierarchical, copy-on-write data structure. It supports types like `Object`, `Array`, and `Node` (`Code/Framework/AzCore/AzCore/DOM/DomValue.h`).

Diagram: DOM Code Entity Mapping
```mermaid
graph TD
    subgraph "AZ::Dom_Namespace"
        Value["AZ::Dom::Value"]
        Visitor["AZ::Dom::Visitor"]
        Backend["AZ::Dom::Backend"]
    end

    subgraph "Storage_Types"
        Obj["AZ::Dom::Object"]
        Arr["AZ::Dom::Array"]
        Node["AZ::Dom::Node"]
    end

    Value -- "holds" --> Obj
    Value -- "holds" --> Arr
    Value -- "Accepts" --> Visitor
    Backend -- "produces" --> Value
```

Sources: [`Code/Framework/AzCore/AzCore/RTTI/BehaviorContext.h:43-152](), [`Code/Framework/AzCore/AzCore/DOM/DomValue.h:32-160](), [`Code/Framework/AzCore/AzCore/DOM/DomUtils.h:43-53]()

---

## Settings Registry

The **Settings Registry** (`AZ::SettingsRegistryInterface`) is a centralized service for managing configuration data. It merges settings from `.setreg` files, `engine.json`, and `project.json` (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`).

### Configuration Hierarchy
The registry resolves settings using a path-based key system. The `ALLOW_SETTINGS_REGISTRY_DEVELOPMENT_OVERRIDES` CMake variable (`Code/Framework/AzCore/CMakeLists.txt`) controls which development settings are allowed to override defaults.

| Key Type | Example Path | Priority |
| :--- | :--- | :--- |
| **Command Line** | `/O3DE/Runtime/CommandLine` | Highest (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`) |
| **Project Root** | `/O3DE/Runtime/Internal/project_root_scan_up_path` | Medium (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`) |
| **Bootstrap** | `/Amazon/AzCore/Bootstrap/project_path` | Lowest (`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp`) |

Diagram: Settings Registry Merge Process
```mermaid
graph TD
    A["User Registry Files"] --> B["Project Registry Files"]
    B --> C["Gem Registry Files"]
    C --> D["Engine Registry Files"]
    D --> E["Command Line Arguments"]
    E --> F["Final Settings Registry"]

    subgraph "Merge Order (Lowest to Highest Priority)"
        A -- "Overrides" --> B
        B -- "Overrides" --> C
        C -- "Overrides" --> D
        D -- "Overrides" --> E
    end
```

Sources: [`Code/Framework/AzCore/AzCore/Settings/SettingsRegistryMergeUtils.cpp:46-130](), [`Code/LauncherUnified/Launcher.cpp:131-134](), [`Code/Framework/AzCore/CMakeLists.txt:29-41]()

---

## Sub-Pages

For more detailed technical documentation on specific AzCore subsystems, refer to the following child pages:

* **[Entity and Component System](#7.1)**: Detailed look at `AZ::Entity`, `AZ::Component`, and the `ComponentApplication` lifecycle.
* **[Memory, Debugging, and Profiling](#7.2)**: In-depth coverage of allocators, `AZ_Trace`, and performance monitoring tools.

Sources: [`Code/Framework/AzCore/AzCore/Component/ComponentApplication.h:16-16]()

---

