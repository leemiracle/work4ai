<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 3 Session Management & Compilation API · fetched 2026-11-19 -->

# Session Management & Compilation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/command-line-slangc-reference.md](docs/command-line-slangc-reference.md)
- [include/slang-deprecated.h](include/slang-deprecated.h)
- [include/slang.h](include/slang.h)
- [source/core/slang-type-text-util.cpp](source/core/slang-type-text-util.cpp)
- [source/core/slang-type-text-util.h](source/core/slang-type-text-util.h)
- [source/slang/slang-check-shader.cpp](source/slang/slang-check-shader.cpp)
- [source/slang/slang-compiler-options.cpp](source/slang/slang-compiler-options.cpp)
- [source/slang/slang-compiler-options.h](source/slang/slang-compiler-options.h)
- [source/slang/slang-compiler.cpp](source/slang/slang-compiler.cpp)
- [source/slang/slang-compiler.h](source/slang/slang-compiler.h)
- [source/slang/slang-diagnostics.lua](source/slang/slang-diagnostics.lua)
- [source/slang/slang-options.cpp](source/slang/slang-options.cpp)
- [source/slang/slang-parameter-binding.cpp](source/slang/slang-parameter-binding.cpp)
- [source/slang/slang-reflection-api.cpp](source/slang/slang-reflection-api.cpp)
- [source/slang/slang-type-layout.cpp](source/slang/slang-type-layout.cpp)
- [source/slang/slang-type-layout.h](source/slang/slang-type-layout.h)
- [source/slang/slang.cpp](source/slang/slang.cpp)
- [tests/reflection/content-var-layout.slang](tests/reflection/content-var-layout.slang)
- [tests/spirv/cmd-arg-debug-info.slang](tests/spirv/cmd-arg-debug-info.slang)
- [tools/slang-static-unit-test/unit-test-downstream-args.cpp](tools/slang-static-unit-test/unit-test-downstream-args.cpp)
- [tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp](tools/slang-unit-test/unit-test-content-var-layout-reflection.cpp)

</details>



## Purpose and Scope

This document provides a high-level overview of the public API for managing Slang compilation sessions, modules, and compilation requests. It focuses on key abstractions and workflow concepts: compiler sessions, module management, component types, and the compilation request model. Details on specific subsystems such as module loading, program composition, type layout, and reflection are deferred to dedicated child pages.

For comprehensive coverage of the compilation pipeline itself (parsing, semantic analysis, IR generation, optimization, and code generation), refer to [Compiler Architecture](#2). For backend-specific code generation details, see [Target Platforms & Code Generation](#5).

The API is declared primarily in [include/slang.h:1-250]() and implemented in [source/slang/slang.cpp:1-188](), [source/slang/slang-compiler.cpp:1-48](), and related files.

---

## API Architecture Overview

The Slang compilation API is organized around a hierarchical set of core interface types that represent the state and products of compilation. The hierarchy consists of:

- **Global Session Layer:** Represents the global compiler environment and entry point.
- **Session Layer:** Represents a compilation context (a linkage) managing loaded modules and code generation targets.
- **Component Layer:** Represents compilable entities such as modules, entry points, and compositions.

Below is a high-level diagram illustrating this arrangement and the relationships between key interfaces:

```mermaid
%% Diagram: Session and Component Type Hierarchy
graph TB
    subgraph "Global_Layer"
        IGlobalSession["IGlobalSession (include/slang.h)"]
    end
    
    subgraph "Session_Layer"
        ISession["ISession / Linkage (source/slang/slang-compiler.h)"]
        IModule["IModule (source/slang/slang-compiler.h)"]
    end
    
    subgraph "Component_Layer"
        IComponentType["IComponentType (include/slang.h)"]
        IEntryPoint["IEntryPoint (include/slang.h)"]
        ICompositeComponentType["ICompositeComponentType (include/slang.h)"]
    end
    
    subgraph "Compilation_Products"
        IArtifact["IArtifact (compiler-core/slang-artifact-impl.h)"]
        ProgramLayout["ProgramLayout (source/slang/slang-compiler.h)"]
    end
    
    IGlobalSession --> ISession
    ISession --> IModule
    ISession --> IEntryPoint
    
    IComponentType <|-- IModule
    IComponentType <|-- IEntryPoint
    IComponentType <|-- ICompositeComponentType
    
    ICompositeComponentType --> IComponentType
    
    IComponentType --> IArtifact
    IComponentType --> ProgramLayout
```
Sources: [include/slang.h:1-250](), [source/slang/slang-compiler.h:40-58](), [source/slang/slang.cpp:73-74]()

The API interfaces use COM-style reference counting and inheritance from `ISlangUnknown`. Sessions manage loaded modules and requests, while modules and entry points expose component-level interfaces for linking and reflection.

**Typical Workflow:**
1. Create a global compiler session via `spCreateSession()` or the `IGlobalSession` interface.
2. Use the global session to create a compilation session (`ISession` / linkage).
3. Load source modules and standard library modules into the session.
4. Create or discover entry points.
5. Compose multiple components together if needed.
6. Link and generate code for chosen target platforms.

---

## Global Session Management

### IGlobalSession Interface

The `IGlobalSession` interface represents the global state of the Slang compiler instance. It serves as the starting point for all compiler API interactions.

```mermaid
%% Diagram: Global Session Initialization
graph LR
    App["Application"] --> |"spCreateSession"| IGlobalSession["IGlobalSession"]
    IGlobalSession --> |"createSession"| ISession1["ISession"]
    IGlobalSession --> |"loadBuiltinModule"| BuiltinMod["Builtin Module Cache"]
    
    IGlobalSession --> FileSystem["ISlangFileSystem"]
    IGlobalSession --> DownstreamCompilers["IDownstreamCompiler (compiler-core/slang-downstream-compiler.h)"]
```
Sources: [source/slang/slang-compiler.h:45-58](), [source/slang/slang.cpp:57-79]()

The global session:
- Manages initialization and shutdown of global compiler resources.
- Provides creation of new compiler sessions (`ISession`) to host compilation contexts.
- Manages loading of built-in standard library modules.
- Manages filesystem abstractions and any configured downstream compilers (e.g., DXC for DXIL).

It tracks build version information via build tags [source/slang/slang.cpp:57-79](). Diagnostic reporting is channeled through a global sink [source/slang/slang-compiler.h:219-222]().

| Key Method                     | Purpose                                            |
|-------------------------------|---------------------------------------------------|
| `createSession()`              | Creates a new `ISession` compilation context.     |
| `loadBuiltinModule()`          | Loads the standard core/built-in module.          |
| `setDownstreamCompilerPath()` | Configures paths to external compilers like DXC. |
| `checkCompileTargetSupport()` | Checks if a compilation target (e.g. SPIR-V) is supported. |

Sources: [source/slang/slang-compiler.h:45-58](), [source/slang/slang.cpp:57-79]()

### Session Creation and Configuration

A session (`ISession`, concretely `Linkage`) represents a compilation context with its own loaded modules and configured targets [source/slang/slang-compiler.h:142-143]().

- The session maintains loaded modules and manages compilation requests.
- Targets are represented by `TargetRequest` objects describing output format and profile information (e.g., HLSL, SPIRV, CUDA) [source/slang/slang-compiler.h:71-72]().
- Compiler options control aspects such as optimization level, debug info, and language version.

Sessions provide an environment where code can be parsed, specialized, linked, and compiled to various targets in isolation from other sessions.

Sources: [source/slang/slang-compiler.h:41-58](), [source/slang/slang-compiler.h:142-143]()

---

## Component Type Model

### IComponentType Hierarchy

The core concept to represent compilable entities is `IComponentType`. This interface is the common abstraction for:
- **Modules (`IModule`)** — compiled translation units.
- **Entry Points (`IEntryPoint`)** — single shader/function entry points.
- **Composite Components (`ICompositeComponentType`)** — linked/combined programs.

All component types support operations like reflection, specialization, and linking.

| Operation          | Functionality                                               |
|--------------------|-------------------------------------------------------------|
| `getLayout()`      | Returns reflection data as a `ProgramLayout` object [source/slang/slang-compiler.h:68]() |
| `link()`           | Resolves references and prepares the component for codegen  |
| `specialize()`     | Creates a specialized variant with concrete generic parameters |

Component types allow uniform handling of simple or complex compilation results, enabling linking and further composition.

Sources: [source/slang/slang-compiler.h:48-55](), [source/slang/slang-compiler.h:68]()

### Module Loading and Management

Modules (`IModule`) encapsulate compiled units, including source or precompiled `.slang-module` files.

The session maintains loaded module records and supports:
1. **Module Search:** Searching for modules by name and path among search directories.
2. **Module Reuse:** Avoiding redundant module loading via caching [source/slang/slang-compiler.h:202-204]().
3. **Semantic Validation:** Validating module contents using functions like `checkTranslationUnit` [source/slang/slang-compiler.h:202-204]().

Modules form the base for constructing higher-level components like programs or entry points.

Sources: [source/slang/slang-compiler.h:202-218]()

---

## Type Layout and Parameter Binding

### Type Layout System

Type layout defines how data types are represented in memory: size, alignment, and offsets.
- Slang supports multiple `LayoutRules` sets customized for HLSL, std140, std430, CPU memory, etc. [source/slang/slang-type-layout.cpp:194-222]()
- `LayoutSize` represents finite, infinite, or invalid sizes [source/slang/slang-type-layout.h:41-82]().
- `LayoutOffset` tracks valid or invalid offsets.
- Matrix types have layout modes for row-major vs. column-major storage [source/slang/slang-compiler.h:104-108]().

This system ensures consistent packing rules across shader languages and hardware platforms.

Sources: [source/slang/slang-type-layout.cpp:194-222](), [source/slang/slang-type-layout.h:41-300](), [source/slang/slang-compiler.h:99-108]()

### Parameter Binding

Slang implements a robust parameter binding system for allocating resource slots (registers, descriptor indices) during shader compilation.
- The system tracks `UsedRange` objects to detect overlapping resource assignments [source/slang/slang-parameter-binding.cpp:19-52]().
- Slang maps AST types to specific `ShaderParameterKind` such as `Texture`, `SamplerState`, `RawBuffer`, or `StructuredBuffer` based on their resource usage [source/slang/slang-type-layout.cpp:106-190]().
- Binding is performed with semantic checking to ensure resource conflicts are caught and reported.

Sources: [source/slang/slang-parameter-binding.cpp:19-52](), [source/slang/slang-type-layout.cpp:106-190](), [source/slang/slang-reflection-api.cpp:216-245]()

---

## Profile and Target Resolution

During compilation, the effective profile (shader model or language version) is resolved by merging settings from the entry point and the target request.
- The function `getEffectiveProfile` evaluates these inputs and applies target-specific defaults and constraints. For example, SPIR-V targets force GLSL-family profiles; DXIL targets default to shader model 6.0 or 6.3 when whole-program compilation is enabled [source/slang/slang.cpp:81-200]().
- This profile resolution ensures code generation is consistent with target capabilities and user expectations.

Sources: [source/slang/slang.cpp:81-200](), [source/slang/slang-compiler.h:165-178]()

---

## Child Pages

Detailed coverage of subsystems within the Session Management & Compilation API is available in these child pages:

- [Session & Module System](#3.1) — Covers `ISession`, `IModule`, module lifecycle, precompilation, the `GlobalSession`, module discovery, and module serialization.
- [ComponentType & Composition](#3.2) — Explores the `IComponentType` hierarchy, program composition and linking, shader entry points, type conformances, and linking internals.
- [Type Layout System](#3.3) — Details on `TypeLayout`, `LayoutRules` implementations for different targets, size and alignment computation, and matrix layout options.
- [Parameter Binding & Reflection](#3.4) — Discusses parameter binding strategies, resource assignment, reflection APIs (`spReflection*`), JSON serialization of reflection data, and bindless descriptor heaps.
- [Profile & Target Resolution](#3.5) — Examination of the profile system, shader model selection, capability matching, and target resolution logic.
- [Record & Replay System](#3.6) — Infrastructure for API call recording and replay to facilitate debugging and regression testing.

Sources: [source/slang/slang.cpp](), [source/slang/slang-compiler.h](), [include/slang.h]()

---

