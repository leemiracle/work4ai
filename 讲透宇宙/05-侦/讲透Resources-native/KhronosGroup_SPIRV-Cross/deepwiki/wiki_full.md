# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [main.cpp](main.cpp)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



## Purpose and Scope

SPIRV-Cross is a shader cross-compilation tool designed for parsing and converting SPIR-V bytecode to other shader languages. The system serves as a critical bridge between the standardized SPIR-V intermediate representation and target-specific shader languages used by different graphics APIs and platforms.

The primary purpose is to enable shader portability across different graphics ecosystems by translating SPIR-V into readable, efficient target language code including GLSL (OpenGL), MSL (Metal), HLSL (DirectX), and C++. SPIRV-Cross emphasizes generating human-readable output that appears hand-written rather than machine-generated assembly-like code.

For information about specific target language backends, see [Target Language Backends](#3). For details about the memory management system, see [Memory Management](#2.2). For testing infrastructure details, see [Testing Infrastructure](#5).

## System Architecture

The following diagram illustrates the overall architecture of SPIRV-Cross, showing the flow from SPIR-V input through the core compilation engine to various target language outputs:

```mermaid
graph TB
    subgraph "Input Processing"
        A["SPIR-V Bytecode"]
        B["Parser"]
        C["ParsedIR"]
    end
    
    subgraph "Core Engine"
        D["Compiler"]
        E["CompilerGLSL"]
        F["CFG"]
        G["DominatorBuilder"]
    end
    
    subgraph "Target Backends"
        H["CompilerMSL"]
        I["CompilerHLSL"]
        J["CompilerCPP"]
        K["CompilerReflect"]
    end
    
    subgraph "Output Generation"
        L["GLSL Shaders"]
        M["MSL Shaders"]
        N["HLSL Shaders"]
        O["C++ Code"]
        P["JSON Reflection"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    
    E --> H
    E --> I
    E --> J
    E --> K
    
    H --> M
    I --> N
    J --> O
    K --> P
    E --> L
```

Sources: [spirv_cross.hpp:157-179](), [spirv_glsl.hpp:75-241](), [spirv_msl.hpp:291-292](), [spirv_hlsl.hpp:24-31](), [spirv_parser.hpp:32-35]()

## Compilation Pipeline Flow

The compilation process follows a structured pipeline from SPIR-V parsing through intermediate analysis to target-specific code generation:

```mermaid
graph LR
    subgraph "Parse Phase"
        A["spirv_parser.cpp::Parser::parse"]
        B["ParsedIR::spirv"]
        C["ParsedIR::ids"]
    end
    
    subgraph "Analysis Phase"
        D["spirv_cfg.cpp::CFG::build_post_order"]
        E["spirv_cfg.cpp::DominatorBuilder"]
        F["Compiler::get_shader_resources"]
    end
    
    subgraph "Backend Selection"
        G["CompilerGLSL::compile"]
        H["CompilerMSL::compile"]
        I["CompilerHLSL::compile"]
    end
    
    subgraph "Code Generation"
        J["emit_instruction"]
        K["emit_resources"]
        L["emit_function"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G
    F --> H
    F --> I
    
    G --> J
    H --> J
    I --> J
    
    J --> K
    K --> L
```

Sources: [spirv_parser.cpp:32-41](), [spirv_cross.cpp:37-76](), [spirv_glsl.cpp:672-751](), [spirv_msl.cpp:39-57](), [spirv_hlsl.cpp:25-31]()

## Core Components

### Compiler Base Class

The `Compiler` class in [spirv_cross.hpp:157-179]() serves as the foundation for all translation backends. It provides core functionality for SPIR-V analysis, resource discovery, and common compilation operations. Key responsibilities include:

- Managing the `ParsedIR` intermediate representation
- Providing reflection APIs via `get_shader_resources()`
- Handling cross-references and dependency tracking
- Managing variable storage and aliasing analysis

### ParsedIR Intermediate Representation

The `ParsedIR` structure represents the parsed SPIR-V module in a form optimized for analysis and transformation. It contains:

- `spirv` - the original SPIR-V bytecode
- `ids` - mapping of SPIR-V IDs to internal objects
- `meta` - decoration and metadata storage
- Type, variable, function, and constant definitions

### Control Flow Graph System

The CFG system in [spirv_cfg.hpp]() provides control flow analysis capabilities:

- `CFG::build_post_order()` - constructs control flow graphs
- `DominatorBuilder` - builds dominator trees for optimization
- Block predecessor/successor relationship tracking

Sources: [spirv_cross.hpp:157-179](), [spirv_cross_parsed_ir.hpp](), [spirv_cfg.hpp]()

## Memory Management Architecture

SPIRV-Cross employs a custom memory management system optimized for performance during shader compilation:

```mermaid
graph TD
    subgraph "Container System"
        A["SmallVector<T,N>"]
        B["ObjectPool<T>"]
        C["StringStream"]
        D["VectorView<T>"]
    end
    
    subgraph "Storage Strategy"
        E["Stack Storage"]
        F["Heap Storage"]
        G["Pool Allocation"]
    end
    
    subgraph "SPIR Objects"
        H["SPIRType"]
        I["SPIRVariable"]
        J["SPIRConstant"]
        K["SPIRFunction"]
    end
    
    A --> E
    A --> F
    B --> G
    
    A --> H
    A --> I
    A --> J
    A --> K
```

The system uses small object optimization where containers with fewer than N elements use stack storage, falling back to heap allocation for larger collections. This design minimizes allocation overhead during the compilation process.

Sources: [spirv_cross_containers.hpp](), [spirv_common.hpp:70-187]()

## Target Language Backend Architecture

Each target language is implemented as a specialized backend inheriting from `CompilerGLSL`:

| Backend | Class | Primary File | Purpose |
|---------|-------|--------------|---------|
| GLSL | `CompilerGLSL` | `spirv_glsl.cpp` | OpenGL Shading Language output |
| MSL | `CompilerMSL` | `spirv_msl.cpp` | Metal Shading Language for Apple platforms |
| HLSL | `CompilerHLSL` | `spirv_hlsl.cpp` | DirectX High Level Shading Language |
| C++ | `CompilerCPP` | `spirv_cpp.cpp` | C++ code generation (deprecated) |
| Reflection | `CompilerReflect` | `spirv_reflect.cpp` | JSON metadata output |

Each backend implements target-specific transformations, resource binding models, and language feature mappings while leveraging the common infrastructure provided by the base `Compiler` and `CompilerGLSL` classes.

Sources: [spirv_glsl.hpp:75-241](), [spirv_msl.hpp:291-292](), [spirv_hlsl.hpp:24-31](), [spirv_cpp.hpp](), [spirv_reflect.hpp]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)

</details>



This document provides a detailed explanation of the core compilation pipeline in SPIRV-Cross, from SPIR-V parsing through intermediate representation to code generation. It covers the fundamental classes, data structures, and compilation flow that form the foundation for all target language backends.

For information about specific target language implementations, see [Target Language Backends](#3). For details about memory optimization strategies, see [Memory Management](#2.2). For control flow analysis specifics, see [Control Flow Analysis](#2.3).

## Architecture Overview

SPIRV-Cross employs a multi-layered architecture that transforms SPIR-V bytecode through an intermediate representation before generating target language code. The system is designed around inheritance hierarchies and a shared compilation pipeline.

### System Components Diagram

```mermaid
graph TB
    subgraph "Input Processing"
        A["SPIR-V Bytecode"]
        B["Parser"]
        C["ParsedIR"]
    end
    
    subgraph "Core Compilation Engine"
        D["Compiler"]
        E["CompilerGLSL"]
        F["CFG"]
        G["DominatorBuilder"]
    end
    
    subgraph "Backend Implementations"
        H["CompilerMSL"]
        I["CompilerHLSL"]
        J["CompilerCPP"]
        K["CompilerReflect"]
    end
    
    subgraph "Output Generation"
        L["Metal Shaders"]
        M["HLSL Shaders"]
        N["C++ Code"]
        O["JSON Reflection"]
        P["GLSL Shaders"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    
    H --> L
    I --> M
    J --> N
    K --> O
    E --> P
    
    F --> E
    G --> E
```

Sources: [spirv_cross.hpp:157-400](), [spirv_glsl.hpp:75-300](), [spirv_parser.hpp:25-80](), [spirv_cfg.hpp:25-200]()

## Core Class Hierarchy

The compilation system is built around a clear inheritance hierarchy where each compiler backend extends `CompilerGLSL`, which itself extends the base `Compiler` class.

### Class Relationship Diagram

```mermaid
graph TD
    A["Compiler"] --> B["CompilerGLSL"]
    B --> C["CompilerMSL"]
    B --> D["CompilerHLSL"]
    B --> E["CompilerCPP"]
    B --> F["CompilerReflect"]
    
    G["Parser"] --> H["ParsedIR"]
    H --> A
    
    I["CFG"] --> A
    J["DominatorBuilder"] --> A
    
    subgraph "Data Structures"
        K["SPIRType"]
        L["SPIRVariable"]
        M["SPIRFunction"]
        N["SPIRConstant"]
        O["SPIRBlock"]
    end
    
    H --> K
    H --> L
    H --> M
    H --> N
    H --> O
```

The base `Compiler` class in [spirv_cross.hpp:157-174]() provides core functionality for SPIR-V analysis and transformation. `CompilerGLSL` in [spirv_glsl.hpp:75-242]() extends this with GLSL-specific code generation capabilities that serve as the foundation for other backends.

Key specializations include:
- `CompilerMSL` in [spirv_msl.hpp:291-292]() for Metal Shading Language output
- `CompilerHLSL` in [spirv_hlsl.hpp:97-134]() for DirectX HLSL generation  
- `CompilerCPP` in [spirv_cpp.hpp:25-60]() for C++ wrapper generation
- `CompilerReflect` for JSON metadata extraction

Sources: [spirv_cross.hpp:157-174](), [spirv_glsl.hpp:75-242](), [spirv_msl.hpp:291-292](), [spirv_hlsl.hpp:97-134]()

## Compilation Pipeline Flow

The compilation process follows a structured pipeline that transforms SPIR-V bytecode through multiple phases before generating the final output code.

### Pipeline Phases Diagram

```mermaid
graph LR
    A["SPIR-V Input"] --> B["Parser::parse()"]
    B --> C["ParsedIR Construction"]
    C --> D["Compiler::parse_fixup()"]
    
    D --> E["CFG::build_post_order()"]
    E --> F["DominatorBuilder::build()"]
    F --> G["analyze_image_and_sampler_usage()"]
    
    G --> H["Backend-Specific Analysis"]
    H --> I["emit_resources()"]
    I --> J["emit_function()"]
    J --> K["Target Language Output"]
    
    subgraph "Analysis Phase"
        E
        F
        G
    end
    
    subgraph "Generation Phase"
        I
        J
        K
    end
```

### Phase Details

1. **Parsing Phase**: The `Parser` class in [spirv_parser.cpp:32-40]() reads SPIR-V bytecode and constructs a `ParsedIR` representation containing all shader objects.

2. **Analysis Phase**: Control flow analysis through `CFG::build_post_order()` in [spirv_cfg.cpp]() and dominator tree construction via `DominatorBuilder` prepare the IR for optimization and code generation.

3. **Resource Discovery**: The `get_shader_resources()` method in [spirv_cross.cpp:555-700]() identifies uniforms, samplers, and other shader interface variables.

4. **Code Generation**: Backend-specific `emit_*()` functions generate target language code, starting with `emit_function()` in [spirv_glsl.cpp:2500-3000]().

Sources: [spirv_parser.cpp:32-40](), [spirv_cross.cpp:555-700](), [spirv_glsl.cpp:2500-3000](), [spirv_cfg.cpp]()

## Intermediate Representation Structure

The `ParsedIR` class serves as the central data structure that holds the parsed and analyzed SPIR-V module in a form suitable for transformation and code generation.

### ParsedIR Components Diagram

```mermaid
graph TB
    A["ParsedIR"]
    
    subgraph "Core Data"
        B["ids: vector<Variant>"]
        C["spirv: vector<uint32_t>"]
        D["meta: array<Meta>"]
    end
    
    subgraph "Object Pools"
        E["pool_group: ObjectPoolGroup"]
        F["ObjectPool<SPIRType>"]
        G["ObjectPool<SPIRVariable>"]
        H["ObjectPool<SPIRFunction>"]
        I["ObjectPool<SPIRConstant>"]
    end
    
    subgraph "Analysis Data"
        J["declared_capabilities: vector<Capability>"]
        K["declared_extensions: vector<string>"]
        L["addressing_model: AddressingModel"]
        M["memory_model: MemoryModel"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> J
    A --> K
    A --> L
    A --> M
    
    E --> F
    E --> G
    E --> H
    E --> I
```

The `ParsedIR` structure in [spirv_cross_parsed_ir.hpp:33-150]() contains:

- **ID Management**: The `ids` vector stores `Variant` objects that can hold different SPIR-V object types
- **Object Pools**: Efficient allocation through specialized pools for each object type
- **Metadata**: Decoration and type information associated with SPIR-V IDs
- **Module Properties**: Capabilities, extensions, and memory models declared in the shader

Key data structures include:
- `SPIRType` for type information and decorations
- `SPIRVariable` for variable declarations and storage classes  
- `SPIRFunction` for function definitions and call graphs
- `SPIRConstant` for compile-time constant values
- `SPIRBlock` for basic blocks in the control flow graph

Sources: [spirv_cross_parsed_ir.hpp:33-150](), [spirv_cross_parsed_ir.cpp:33-70](), [spirv_common.hpp:355-450]()

## Backend Extension Points

The `CompilerGLSL` base class provides numerous virtual methods that backend implementations override to customize code generation for their target languages.

### Extension Method Categories

| Category | Key Methods | Purpose |
|----------|-------------|---------|
| Type System | `type_to_glsl()`, `image_type_hlsl()` | Convert SPIR-V types to target language syntax |
| Variable Declaration | `variable_decl()`, `to_storage_qualifiers_glsl()` | Generate variable declarations with proper qualifiers |
| Expression Generation | `emit_instruction()`, `to_expression()` | Transform SPIR-V operations to target language expressions |
| Function Generation | `emit_function()`, `emit_function_prototype()` | Generate function definitions and declarations |
| Resource Binding | `emit_resources()`, `emit_uniform()` | Handle shader interface variables and bindings |

Backend-specific customizations include:
- **CompilerMSL**: Overrides `type_to_glsl()` in [spirv_msl.cpp:1200-1500]() for Metal-specific types
- **CompilerHLSL**: Customizes `emit_instruction()` in [spirv_hlsl.cpp:2000-2500]() for HLSL semantics
- **CompilerCPP**: Modifies `emit_function()` in [spirv_cpp.cpp:100-200]() for C++ wrapper generation

Sources: [spirv_glsl.hpp:400-800](), [spirv_msl.cpp:1200-1500](), [spirv_hlsl.cpp:2000-2500](), [spirv_cpp.cpp:100-200]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)

</details>



This page provides a detailed overview of SPIRV-Cross's core compilation pipeline, focusing on the `Compiler` class hierarchy, the `ParsedIR` intermediate representation system, and how SPIR-V bytecode is transformed into target shader languages. The pipeline consists of three main phases: parsing SPIR-V into an intermediate representation, analyzing and transforming the IR, and generating target language code through specialized compiler backends.

For information about control flow analysis and CFG construction, see [Control Flow Analysis](#2.3). For details about the custom memory management system used throughout the pipeline, see [Memory Management](#2.2).

## Architecture Overview

The compilation pipeline follows a layered architecture where SPIR-V bytecode is first parsed into a common intermediate representation (`ParsedIR`), then processed by target-specific compiler backends that inherit from a common base class hierarchy.

```mermaid
graph TB
    subgraph "Input Processing"
        A["SPIR-V Bytecode<br/>(vector&lt;uint32_t&gt;)"]
        B["Parser"]
        C["ParsedIR<br/>(Intermediate Representation)"]
    end
    
    subgraph "Compiler Hierarchy"
        D["Compiler<br/>(Base Class)"]
        E["CompilerGLSL<br/>(GLSL Backend)"]
        F["CompilerMSL<br/>(Metal Backend)"]
        G["CompilerHLSL<br/>(DirectX Backend)"]
        H["CompilerCPP<br/>(C++ Backend)"]
    end
    
    subgraph "Output Generation"
        I["GLSL Source"]
        J["MSL Source"]
        K["HLSL Source"]
        L["C++ Source"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
```

**Compilation Pipeline Architecture**

Sources: [spirv_cross.cpp:37-76](), [spirv_glsl.cpp:163-191](), [spirv_msl.cpp:39-57](), [spirv_hlsl.cpp:249-394]()

## Parser and ParsedIR System

The compilation pipeline begins with the `Parser` class, which takes raw SPIR-V bytecode and constructs a `ParsedIR` intermediate representation. The `ParsedIR` serves as the common data structure that all compiler backends operate on.

```mermaid
graph LR
    subgraph "Parser Class"
        A["Parser::parse()"]
        B["validate_spirv()"]
        C["parse_instruction()"]
    end
    
    subgraph "ParsedIR Structure"
        D["ObjectPoolGroup"]
        E["SPIRType Pool"]
        F["SPIRVariable Pool"]
        G["SPIRConstant Pool"]
        H["SPIRFunction Pool"]
        I["SPIRBlock Pool"]
    end
    
    subgraph "SPIR-V Data"
        J["Magic Number<br/>0x07230203"]
        K["Version"]
        L["Instruction Stream"]
    end
    
    J --> A
    K --> B
    L --> C
    
    A --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
```

**Parser and ParsedIR Construction Process**

The `Parser` class handles SPIR-V validation and instruction parsing:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Parser` | SPIR-V bytecode parsing | `parse()`, `parse_instruction()` |
| `ParsedIR` | Intermediate representation | Object pool management |
| `ObjectPoolGroup` | Memory-efficient storage | Type-specific pools |

Sources: [spirv_parser.cpp:32-40](), [spirv_cross_parsed_ir.cpp:33-50](), [spirv_parser.hpp:25-45]()

## Base Compiler Class

The `Compiler` base class provides the foundation for all target language backends. It manages the `ParsedIR`, provides common analysis functionality, and defines the virtual interface that backends implement.

```mermaid
graph TD
    subgraph "Compiler Base Class"
        A["Compiler::Compiler()"]
        B["set_ir(ParsedIR)"]
        C["virtual compile()"]
        D["parse_fixup()"]
    end
    
    subgraph "Core Functionality"
        E["expression_type()"]
        F["get&lt;T&gt;(ID)"]
        G["register_read()"]
        H["register_write()"]
        I["flush_dependees()"]
    end
    
    subgraph "Analysis Support"
        J["block_is_pure()"]
        K["function_is_pure()"]
        L["variable_storage_is_aliased()"]
    end
    
    A --> B
    B --> D
    C --> E
    E --> F
    
    G --> I
    H --> I
    
    J --> K
    K --> L
```

**Base Compiler Class Structure**

Key responsibilities of the base `Compiler` class:

- **IR Management**: Stores and provides access to the `ParsedIR` through template methods like `get<SPIRType>(id)`
- **Expression Tracking**: Manages expression dependencies and invalidation through `register_read()` and `register_write()`
- **Purity Analysis**: Determines if blocks and functions have side effects via `block_is_pure()` and `function_is_pure()`
- **Virtual Interface**: Defines `compile()` method that backends override

Sources: [spirv_cross.cpp:37-76](), [spirv_cross.cpp:340-356](), [spirv_cross.cpp:188-313]()

## GLSL Backend Foundation

`CompilerGLSL` serves as the base for most other backends and implements the core shader compilation logic. It provides extensive GLSL generation capabilities and common shader analysis functionality.

```mermaid
graph TB
    subgraph "CompilerGLSL Main Flow"
        A["CompilerGLSL::compile()"]
        B["reset(pass_count)"]
        C["emit_header()"]
        D["emit_resources()"]
        E["emit_function()"]
    end
    
    subgraph "Analysis Phase"
        F["find_static_extensions()"]
        G["build_function_control_flow_graphs_and_analyze()"]
        H["update_active_builtins()"]
        I["analyze_image_and_sampler_usage()"]
    end
    
    subgraph "Code Generation"
        J["emit_instruction()"]
        K["emit_block_chain()"]
        L["emit_resources()"]
        M["emit_uniform_blocks()"]
    end
    
    A --> B
    B --> F
    F --> G
    G --> H
    H --> I
    I --> C
    C --> D
    D --> E
    E --> J
    J --> K
    K --> L
    L --> M
```

**CompilerGLSL Compilation Flow**

The `CompilerGLSL::compile()` method implements a multi-pass compilation strategy:

1. **Reset Phase**: Clears temporary state and prepares for new compilation pass
2. **Analysis Phase**: Analyzes extensions, control flow, builtins, and resource usage
3. **Header Generation**: Emits GLSL version, extensions, and preprocessor directives
4. **Resource Declaration**: Generates uniform blocks, samplers, and other resources
5. **Function Emission**: Converts SPIR-V functions to GLSL code

Sources: [spirv_glsl.cpp:672-752](), [spirv_glsl.cpp:300-348](), [spirv_glsl.cpp:399-644]()

## MSL and HLSL Specialized Backends

Both `CompilerMSL` and `CompilerHLSL` inherit from `CompilerGLSL` and add target-specific functionality for Metal Shading Language and HLSL respectively.

```mermaid
graph LR
    subgraph "CompilerMSL Specializations"
        A["MSLResourceBinding"]
        B["MSLShaderInterfaceVariable"]
        C["build_implicit_builtins()"]
        D["emit_instruction() override"]
    end
    
    subgraph "CompilerHLSL Specializations"
        E["HLSLResourceBinding"]
        F["emit_header() override"]
        G["emit_builtin_outputs_in_struct()"]
        H["image_type_hlsl()"]
    end
    
    subgraph "Shared GLSL Base"
        I["CompilerGLSL::compile()"]
        J["emit_resources()"]
        K["Common analysis methods"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
```

**Specialized Backend Architecture**

### MSL Backend Features
- **Resource Binding**: Maps SPIR-V descriptors to Metal argument buffers via `MSLResourceBinding`
- **Interface Variables**: Handles vertex attributes and fragment outputs through `MSLShaderInterfaceVariable`
- **Implicit Builtins**: Automatically generates required Metal builtins in `build_implicit_builtins()`
- **Metal-Specific Instructions**: Overrides instruction emission for Metal syntax

### HLSL Backend Features  
- **Semantic Mapping**: Converts SPIR-V locations to HLSL semantics like `SV_Position`
- **Resource Registers**: Maps resources to HLSL register spaces (t, s, u, b registers)
- **Structured Output**: Generates HLSL input/output structures automatically
- **DirectX Compatibility**: Handles DirectX-specific type mappings and built-ins

Sources: [spirv_msl.cpp:39-57](), [spirv_msl.cpp:250-1013](), [spirv_hlsl.cpp:528-563](), [spirv_hlsl.cpp:565-760]()

## Complete Compilation Flow

The full compilation process integrates parsing, analysis, and code generation across the entire pipeline.

```mermaid
graph TD
    subgraph "Phase 1: Parsing"
        A["SPIR-V Input"] --> B["Parser::parse()"]
        B --> C["ParsedIR Creation"]
        C --> D["Instruction Validation"]
    end
    
    subgraph "Phase 2: Compiler Construction"
        D --> E["Compiler(ParsedIR)"]
        E --> F["set_ir()"]
        F --> G["parse_fixup()"]
    end
    
    subgraph "Phase 3: Analysis"
        G --> H["find_static_extensions()"]
        H --> I["build_function_control_flow_graphs()"]
        I --> J["update_active_builtins()"]
        J --> K["analyze_image_and_sampler_usage()"]
    end
    
    subgraph "Phase 4: Code Generation"
        K --> L["emit_header()"]
        L --> M["emit_resources()"]
        M --> N["emit_function(entry_point)"]
        N --> O["Target Language Output"]
    end
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#9f9,stroke:#333,stroke-width:2px
```

**Complete Compilation Pipeline Flow**

The compilation pipeline enforces a clear separation of concerns:

| Phase | Purpose | Key Classes |
|-------|---------|-------------|
| **Parsing** | SPIR-V → ParsedIR | `Parser`, `ParsedIR` |
| **Construction** | Setup compiler backend | `Compiler`, `CompilerGLSL` |
| **Analysis** | IR analysis and transformation | CFG, builtin analysis |
| **Generation** | Target code emission | Backend-specific emission |

This multi-phase approach allows for robust error handling, optimization passes, and clean separation between SPIR-V parsing and target language generation.

Sources: [spirv_cross.cpp:37-76](), [spirv_glsl.cpp:672-752](), [spirv_parser.cpp:32-40](), [spirv_cross_parsed_ir.cpp:33-50]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spirv_cross_containers.hpp](spirv_cross_containers.hpp)
- [spirv_cross_error_handling.hpp](spirv_cross_error_handling.hpp)
- [tests-other/small_vector.cpp](tests-other/small_vector.cpp)

</details>



SPIRV-Cross implements a custom memory management system designed to optimize performance during shader compilation. The system prioritizes minimizing dynamic allocations through stack-optimized containers, object pooling, and efficient string building. This page covers the core memory management components, their optimization strategies, and how they integrate with the compilation pipeline.

For information about the broader compilation architecture, see [Core Architecture](#2). For details on how memory-managed data structures store shader IR, see [Compilation Pipeline](#2.1).

## Memory Management Strategy

SPIRV-Cross employs several key strategies to reduce allocation overhead during shader compilation:

```mermaid
graph TD
    subgraph "Stack Optimization"
        A["SmallVector<T,N>"] --> B["Stack Storage"]
        A --> C["Heap Fallback"]
        B --> D["Fast Access"]
        C --> E["Dynamic Growth"]
    end
    
    subgraph "Object Pooling"
        F["ObjectPool<T>"] --> G["Pre-allocated Blocks"]
        G --> H["Reusable Objects"]
        H --> I["Reduced malloc/free"]
    end
    
    subgraph "String Optimization"
        J["StringStream"] --> K["Stack Buffer"]
        J --> L["Linked Buffers"]
        K --> M["No Small Allocations"]
        L --> N["Large Content Support"]
    end
    
    subgraph "Alignment Management"
        O["AlignedBuffer<T,N>"] --> P["Proper Alignment"]
        P --> Q["Efficient Access"]
    end
    
    A --> F
    J --> A
    O --> A
```

**Memory Management Strategy Overview**

The system combines multiple optimization techniques to minimize allocation overhead while maintaining type safety and correctness. Each component addresses specific performance bottlenecks common in shader compilation workloads.

**Sources:** [spirv_cross_containers.hpp:1-756]()

## SmallVector: Stack-Optimized Containers

The `SmallVector<T, N>` class is the foundation of SPIRV-Cross's memory optimization strategy. It stores up to `N` elements directly in stack memory before falling back to heap allocation.

```mermaid
graph TB
    subgraph "SmallVector Structure"
        A["SmallVector<T,N>"] --> B["VectorView<T>"]
        A --> C["AlignedBuffer<T,N>"]
        A --> D["buffer_capacity"]
        
        B --> E["ptr"]
        B --> F["buffer_size"]
        
        C --> G["stack_storage"]
    end
    
    subgraph "Memory Layout"
        H["N <= threshold"] --> I["Stack Storage"]
        J["N > threshold"] --> K["Heap Storage"]
        
        I --> L["stack_storage.data()"]
        K --> M["malloc() pointer"]
    end
    
    subgraph "Operations"
        N["push_back()"] --> O["Check Capacity"]
        O --> P["Grow if Needed"]
        P --> Q["Construct in Place"]
        
        R["reserve()"] --> S["Calculate Target"]
        S --> T["Allocate New Buffer"]
        T --> U["Move Existing Elements"]
    end
    
    A --> H
    A --> J
    E --> L
    E --> M
```

**SmallVector Memory Management**

### Key Implementation Details

| Operation | Stack Mode | Heap Mode |
|-----------|------------|-----------|
| **Storage** | `AlignedBuffer<T,N> stack_storage` | `malloc()`-allocated buffer |
| **Capacity Growth** | 2x growth when exceeding N | Continues 2x growth pattern |
| **Move Semantics** | Element-wise move to new buffer | Pointer swapping when possible |
| **Destruction** | Explicit destructor calls | Automatic cleanup via RAII |

The `VectorView<T>` base class provides a type-erased interface that allows different `SmallVector` instantiations to be used polymorphically without template parameter exposure.

**Sources:** [spirv_cross_containers.hpp:94-537](), [spirv_cross_containers.hpp:204-531]()

## Object Pool Allocation

The `ObjectPool<T>` class manages efficient allocation and reuse of frequently created objects, particularly important for IR node allocation during parsing.

```mermaid
graph LR
    subgraph "ObjectPool<T> Structure"
        A["ObjectPool<T>"] --> B["vacants"]
        A --> C["memory"]
        A --> D["start_object_count"]
        
        B --> E["Vector<T*>"]
        C --> F["SmallVector<unique_ptr<T>>"]
    end
    
    subgraph "Allocation Strategy"
        G["allocate()"] --> H["vacants.empty()?"]
        H -->|Yes| I["Allocate New Block"]
        H -->|No| J["Pop from vacants"]
        
        I --> K["Block Size = start_count << memory.size()"]
        K --> L["malloc(num_objects * sizeof(T))"]
        L --> M["Add Pointers to vacants"]
        
        J --> N["Construct Object"]
        M --> N
    end
    
    subgraph "Deallocation"
        O["deallocate()"] --> P["Call Destructor"]
        P --> Q["Push to vacants"]
        Q --> R["Ready for Reuse"]
    end
```

**ObjectPool Allocation and Reuse Strategy**

### Pool Growth Pattern

```mermaid
graph TD
    A["Initial Pool"] --> B["16 objects"]
    B --> C["Block 0: 16 objects"]
    
    D["First Expansion"] --> E["32 objects"]
    E --> F["Block 1: 32 objects"]
    
    G["Second Expansion"] --> H["64 objects"]
    H --> I["Block 2: 64 objects"]
    
    J["Growth Formula"] --> K["Block N: start_count << N objects"]
```

**ObjectPool Growth Strategy**

The pool doubles the block size with each expansion, providing amortized constant-time allocation while minimizing the number of `malloc()` calls needed for large object counts.

**Sources:** [spirv_cross_containers.hpp:550-622](), [spirv_cross_containers.hpp:560-601]()

## StringStream: Efficient String Building

The `StringStream` class optimizes string concatenation operations common during code generation, using a stack buffer with linked overflow blocks.

```mermaid
graph TB
    subgraph "StringStream<StackSize, BlockSize>"
        A["StringStream"] --> B["current_buffer"]
        A --> C["stack_buffer[StackSize]"]
        A --> D["saved_buffers"]
        
        B --> E["Buffer"]
        D --> F["SmallVector<Buffer>"]
        
        E --> G["char* buffer"]
        E --> H["size_t offset"]
        E --> I["size_t size"]
    end
    
    subgraph "Buffer Management"
        J["append()"] --> K["Fits in current?"]
        K -->|Yes| L["Direct Copy"]
        K -->|No| M["Save Current Buffer"]
        
        M --> N["Allocate New Buffer"]
        N --> O["Copy Remaining Data"]
        O --> P["Update current_buffer"]
    end
    
    subgraph "String Generation"
        Q["str()"] --> R["Calculate Total Size"]
        R --> S["Reserve std::string"]
        S --> T["Copy All Buffers"]
        T --> U["Return Complete String"]
    end
```

**StringStream Buffer Chain Management**

### Buffer Allocation Strategy

| Scenario | Buffer Source | Size |
|----------|---------------|------|
| **Initial** | `stack_buffer` | `StackSize` (default 4096) |
| **First Overflow** | `malloc()` | `max(remaining, BlockSize)` |
| **Subsequent** | `malloc()` | `max(remaining, BlockSize)` |

The `StringStream` eliminates many small string allocations by batching writes into larger buffers, significantly reducing allocation overhead during code emission.

**Sources:** [spirv_cross_containers.hpp:624-752](), [spirv_cross_containers.hpp:723-751]()

## Memory Alignment Support

The `AlignedBuffer<T, N>` class ensures proper memory alignment for stack-allocated storage, with special handling for MSVC 2013 compatibility.

```mermaid
graph LR
    subgraph "AlignedBuffer<T,N>"
        A["AlignedBuffer"] --> B["Modern Compilers"]
        A --> C["MSVC 2013"]
        
        B --> D["alignas(T) char[sizeof(T)*N]"]
        C --> E["Union with double"]
        
        E --> F["aligned_char[sizeof(T)*N]"]
        E --> G["double dummy_aligner"]
    end
    
    subgraph "Specialization"
        H["AlignedBuffer<T,0>"] --> I["data() returns nullptr"]
        I --> J["Zero-size optimization"]
    end
    
    subgraph "Usage"
        K["SmallVector"] --> L["stack_storage"]
        L --> M["AlignedBuffer<T,N>"]
        M --> N["Aligned Access"]
    end
```

**Memory Alignment Architecture**

The alignment system handles cross-platform compatibility while ensuring optimal memory access patterns for different data types used throughout the compilation pipeline.

**Sources:** [spirv_cross_containers.hpp:54-92](), [spirv_cross_containers.hpp:55-82]()

## Integration with Compilation Pipeline

The memory management system integrates throughout the SPIRV-Cross compilation pipeline, optimizing allocation patterns for different compilation phases.

```mermaid
graph TB
    subgraph "Parser Phase"
        A["spirv_parser"] --> B["ObjectPool<SPIRType>"]
        A --> C["ObjectPool<SPIRVariable>"]
        A --> D["ObjectPool<SPIRConstant>"]
        A --> E["ObjectPool<SPIRFunction>"]
    end
    
    subgraph "Analysis Phase"
        F["CFG Analysis"] --> G["SmallVector<uint32_t>"]
        F --> H["SmallVector<CFGNode>"]
        I["Resource Discovery"] --> J["Vector<Resource>"]
    end
    
    subgraph "Code Generation"
        K["CompilerGLSL"] --> L["StringStream"]
        K --> M["SmallVector<string>"]
        N["emit_instruction"] --> O["String Building"]
        O --> L
    end
    
    subgraph "Memory Reuse"
        P["Object Pooling"] --> Q["IR Node Reuse"]
        R["Stack Optimization"] --> S["Temporary Collections"]
        T["String Streaming"] --> U["Code Emission"]
    end
    
    B --> P
    C --> P
    G --> R
    H --> R
    L --> T
```

**Memory Management in Compilation Pipeline**

### Optimization Impact Areas

| Component | Primary Benefit | Usage Pattern |
|-----------|----------------|---------------|
| **ObjectPool** | IR node allocation | High-frequency create/destroy |
| **SmallVector** | Temporary collections | Short-lived containers |
| **StringStream** | Code generation | Sequential string building |
| **VectorView** | Type erasure | Interface boundaries |

The memory management system provides measurable performance improvements by reducing allocation overhead in critical compilation paths, particularly during parsing of large shader programs and code generation for complex target languages.

**Sources:** [spirv_cross_containers.hpp:1-756](), [tests-other/small_vector.cpp:1-227]()

## Container Selection Guidelines

Different memory management components are optimized for specific usage patterns within SPIRV-Cross:

| Use Case | Recommended Container | Reasoning |
|----------|----------------------|-----------|
| **Temporary ID lists** | `SmallVector<uint32_t, 8>` | Most ID collections are small |
| **IR node storage** | `ObjectPool<T>` | High allocation/deallocation frequency |
| **Shader code output** | `StringStream` | Sequential string building |
| **Resource arrays** | `Vector<T>` (SmallVector<T,0>) | Variable size, heap allocation expected |
| **Interface parameters** | `VectorView<T>` | Type-erased container access |

The system is designed to automatically select optimal storage strategies based on usage patterns, requiring minimal developer intervention while providing significant performance benefits.

**Sources:** [spirv_cross_containers.hpp:533-547](), [spirv_cross_containers.hpp:94-198]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spirv_cfg.cpp](spirv_cfg.cpp)
- [spirv_cfg.hpp](spirv_cfg.hpp)

</details>



Control Flow Analysis in SPIRV-Cross provides critical infrastructure for analyzing the structure and flow of shader programs. This system builds control flow graphs (CFGs) and computes dominator relationships that enable optimizations, variable scoping decisions, and correct code generation across different target languages.

The control flow analysis system is primarily implemented through the `CFG` class and `DominatorBuilder` utility, which work together to analyze SPIR-V function blocks and their relationships. For information about the broader compilation pipeline that uses this analysis, see [Compilation Pipeline](#2.1).

## CFG Class Architecture

The `CFG` class serves as the main control flow analysis engine, constructing and maintaining a complete view of how execution flows through a SPIR-V function.

```mermaid
graph TD
    subgraph "CFG Construction Process"
        A["CFG Constructor"] --> B["build_post_order_visit_order()"]
        B --> C["build_immediate_dominators()"]
        C --> D["CFG Ready for Queries"]
    end
    
    subgraph "Core Data Structures"
        E["preceding_edges<br/>unordered_map<uint32_t, SmallVector<uint32_t>>"]
        F["succeeding_edges<br/>unordered_map<uint32_t, SmallVector<uint32_t>>"]
        G["immediate_dominators<br/>unordered_map<uint32_t, uint32_t>"]
        H["visit_order<br/>unordered_map<uint32_t, VisitOrder>"]
        I["post_order<br/>SmallVector<uint32_t>"]
    end
    
    subgraph "Query Interface"
        J["get_immediate_dominator()"]
        K["find_common_dominator()"]
        L["get_preceding_edges()"]
        M["get_succeeding_edges()"]
        N["find_loop_dominator()"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    
    E --> L
    F --> M
    G --> J
    G --> K
    H --> N
```

The CFG constructor [spirv_cfg.cpp:33-39]() immediately triggers the two-phase analysis process that builds the complete control flow representation.

Sources: [spirv_cfg.hpp:33-147](), [spirv_cfg.cpp:33-39]()

## Post-Order Traversal System

The post-order traversal forms the foundation of CFG analysis by visiting blocks in a specific order that ensures dominance relationships can be correctly computed.

```mermaid
graph TD
    subgraph "Post-Order Visit Process"
        A["post_order_visit(block_id)"] --> B["Check if already visited"]
        B -->|"Forward edge"| C["Return true"]
        B -->|"Back edge"| D["Return false"]
        B -->|"New block"| E["Mark as visiting (visit_order = 0)"]
        E --> F["Process block terminators"]
        
        F --> G["SPIRBlock::Direct<br/>Visit next_block"]
        F --> H["SPIRBlock::Select<br/>Visit true_block, false_block"]
        F --> I["SPIRBlock::MultiSelect<br/>Visit all case blocks + default"]
        
        G --> J["Handle merge blocks"]
        H --> J
        I --> J
        
        J --> K["Assign final visit_order<br/>(++visit_count)"]
        K --> L["Add to post_order vector"]
    end
    
    subgraph "Edge Detection"
        M["is_back_edge()"] --> N["visit_order == 0"]
        O["has_visited_forward_edge()"] --> P["visit_order > 0"]
    end
    
    B --> M
    B --> O
```

The traversal algorithm [spirv_cfg.cpp:94-208]() handles complex control flow patterns including loops, selections, and multi-way branches while correctly identifying back edges and forward edges.

Sources: [spirv_cfg.cpp:210-217](), [spirv_cfg.cpp:94-208](), [spirv_cfg.cpp:79-92]()

## Dominator Tree Construction

Immediate dominator analysis enables the compiler to understand which blocks control the execution of other blocks, crucial for variable scoping and optimization decisions.

```mermaid
graph TD
    subgraph "Dominator Analysis Algorithm"
        A["build_immediate_dominators()"] --> B["Initialize entry_block as self-dominator"]
        B --> C["Process blocks in reverse post-order"]
        C --> D["For each block, examine preceding edges"]
        
        D --> E["First predecessor sets initial dominator"]
        E --> F["Subsequent predecessors refine via<br/>find_common_dominator()"]
        F --> G["Store final immediate dominator"]
        
        G --> H["find_common_dominator(a, b)"]
        H --> I["Walk up dominator tree from both nodes"]
        I --> J["Return first common ancestor"]
    end
    
    subgraph "Dominator Queries"
        K["get_immediate_dominator(block)"] --> L["Return stored immediate dominator"]
        M["find_loop_dominator(block)"] --> N["Walk predecessors looking for<br/>merge relationships"]
        N --> O["Return loop header block"]
    end
    
    G --> K
    J --> M
```

The dominator computation [spirv_cfg.cpp:53-77]() uses a standard algorithm that processes blocks in reverse post-order to efficiently compute the immediate dominator tree.

Sources: [spirv_cfg.cpp:53-77](), [spirv_cfg.cpp:41-51](), [spirv_cfg.cpp:230-278]()

## Edge Management and Graph Structure

The CFG maintains bidirectional edge information that enables both forward and backward traversal of the control flow graph.

| Edge Type | Data Structure | Purpose |
|-----------|---------------|---------|
| `preceding_edges` | `unordered_map<uint32_t, SmallVector<uint32_t>>` | Tracks which blocks can reach a given block |
| `succeeding_edges` | `unordered_map<uint32_t, SmallVector<uint32_t>>` | Tracks which blocks a given block can reach |

```mermaid
graph LR
    subgraph "Edge Addition Process"
        A["add_branch(from, to)"] --> B["Add 'from' to preceding_edges[to]"]
        B --> C["Add 'to' to succeeding_edges[from]"]
        C --> D["Ensure uniqueness with add_unique helper"]
    end
    
    subgraph "Special Edge Handling"
        E["Loop merge blocks"] --> F["Implicit edge from header to merge"]
        G["Selection merge blocks"] --> H["Conditional implicit edges"]
        I["Unreachable merge blocks"] --> J["Hallucinated edges for dominance"]
    end
    
    D --> E
    D --> G
    D --> I
```

The edge management system [spirv_cfg.cpp:219-228]() carefully handles special cases like merge blocks to ensure the CFG accurately represents both explicit and implicit control flow relationships.

Sources: [spirv_cfg.cpp:219-228](), [spirv_cfg.hpp:78-94](), [spirv_cfg.cpp:119-202]()

## DominatorBuilder Utility

The `DominatorBuilder` class provides a convenient interface for finding the dominator of a set of blocks, commonly needed during variable scoping analysis.

```mermaid
graph TD
    subgraph "DominatorBuilder Workflow"
        A["DominatorBuilder(cfg)"] --> B["add_block(block1)"]
        B --> C["add_block(block2)"]
        C --> D["add_block(blockN)"]
        D --> E["get_dominator()"]
        
        E --> F["Returns common dominator<br/>of all added blocks"]
    end
    
    subgraph "Special Handling"
        G["lift_continue_block_dominator()"] --> H["Detect back-edge dominators"]
        H --> I["Fallback to function entry_block<br/>for continue block issues"]
    end
    
    F --> G
```

The builder pattern [spirv_cfg.cpp:356-378]() allows incremental addition of blocks while maintaining the common dominator, with special handling for problematic continue block scenarios [spirv_cfg.cpp:379-429]().

Sources: [spirv_cfg.hpp:149-165](), [spirv_cfg.cpp:356-378](), [spirv_cfg.cpp:379-429]()

## Integration with Compilation Pipeline

Control flow analysis serves as a fundamental building block for multiple compiler subsystems that require understanding of program structure.

```mermaid
graph TB
    subgraph "CFG Consumers"
        A["Variable Scope Analysis"] --> B["CFG dominator queries"]
        C["Loop Detection"] --> D["CFG edge traversal"]
        E["Code Generation"] --> F["CFG post-order traversal"]
        G["Optimization Passes"] --> H["CFG reachability analysis"]
    end
    
    subgraph "CFG Interface Methods"
        I["is_reachable(block)"]
        J["get_visit_order(block)"]
        K["walk_from(block, operation)"]
        L["node_terminates_control_flow_in_sub_graph()"]
    end
    
    B --> I
    B --> J
    D --> K
    E --> J
    F --> J
    G --> I
    G --> L
```

The CFG provides specialized query methods [spirv_cfg.hpp:62-112]() that enable efficient analysis of control flow properties needed throughout the compilation process, particularly for determining variable lifetimes and generating structured control flow in target languages.

Sources: [spirv_cfg.hpp:62-112](), [spirv_cfg.cpp:280-354]()

---

# Page: Target Language Backends

# Target Language Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [reference/opt/shaders-hlsl/frag/io-block.frag](reference/opt/shaders-hlsl/frag/io-block.frag)
- [reference/opt/shaders-hlsl/vert/locations.vert](reference/opt/shaders-hlsl/vert/locations.vert)
- [reference/opt/shaders-hlsl/vert/qualifiers.vert](reference/opt/shaders-hlsl/vert/qualifiers.vert)
- [reference/shaders-hlsl-no-opt/asm/vert/block-struct-initializer.asm.vert](reference/shaders-hlsl-no-opt/asm/vert/block-struct-initializer.asm.vert)
- [reference/shaders-hlsl-no-opt/asm/vert/complex-link-by-name.asm.vert](reference/shaders-hlsl-no-opt/asm/vert/complex-link-by-name.asm.vert)
- [reference/shaders-hlsl-no-opt/vert/block-io-auto-location-assignment.vert](reference/shaders-hlsl-no-opt/vert/block-io-auto-location-assignment.vert)
- [reference/shaders-hlsl/frag/basic.frag](reference/shaders-hlsl/frag/basic.frag)
- [reference/shaders-hlsl/frag/builtins.frag](reference/shaders-hlsl/frag/builtins.frag)
- [reference/shaders-hlsl/frag/io-block.frag](reference/shaders-hlsl/frag/io-block.frag)
- [reference/shaders-hlsl/frag/mrt.frag](reference/shaders-hlsl/frag/mrt.frag)
- [reference/shaders-hlsl/frag/partial-write-preserve.frag](reference/shaders-hlsl/frag/partial-write-preserve.frag)
- [reference/shaders-hlsl/frag/resources.frag](reference/shaders-hlsl/frag/resources.frag)
- [reference/shaders-hlsl/vert/basic.vert](reference/shaders-hlsl/vert/basic.vert)
- [reference/shaders-hlsl/vert/instancing.vert](reference/shaders-hlsl/vert/instancing.vert)
- [reference/shaders-hlsl/vert/locations.vert](reference/shaders-hlsl/vert/locations.vert)
- [reference/shaders-hlsl/vert/qualifiers.vert](reference/shaders-hlsl/vert/qualifiers.vert)
- [shaders-hlsl/frag/builtins.frag](shaders-hlsl/frag/builtins.frag)
- [shaders-hlsl/frag/io-block.frag](shaders-hlsl/frag/io-block.frag)
- [shaders-hlsl/frag/mrt.frag](shaders-hlsl/frag/mrt.frag)
- [shaders-hlsl/frag/resources.frag](shaders-hlsl/frag/resources.frag)
- [shaders-hlsl/vert/instancing.vert](shaders-hlsl/vert/instancing.vert)
- [shaders-hlsl/vert/locations.vert](shaders-hlsl/vert/locations.vert)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)

</details>



## Purpose and Scope

This document covers SPIRV-Cross's target language backend system, which translates SPIR-V bytecode into various shader languages and representations. The backend architecture provides a unified compilation pipeline that can output GLSL, Metal Shading Language (MSL), HLSL, C++, and JSON reflection data from the same SPIR-V input.

For detailed information about specific backends, see [Metal Shading Language (MSL)](#3.1), [HLSL Backend](#3.2), and [GLSL Backend](#3.3). For information about the core compilation pipeline that feeds into these backends, see [Compilation Pipeline](#2.1).

## Backend Architecture Overview

SPIRV-Cross implements a layered backend architecture where specialized compiler classes inherit from a common base to provide target-specific code generation while sharing core functionality.

### Backend Class Hierarchy

```mermaid
classDiagram
    class Compiler {
        +compile() string
        +get_shader_resources() ShaderResources
        +set_name(id, name)
        +get_type(id) SPIRType
    }
    
    class CompilerGLSL {
        +compile() string
        +emit_function(func, bitset)
        +emit_resources()
        +type_to_glsl(type) string
        +Options options
    }
    
    class CompilerMSL {
        +compile() string
        +Options msl_options
        +add_msl_shader_input(var)
        +add_msl_resource_binding(binding)
    }
    
    class CompilerHLSL {
        +compile() string
        +Options hlsl_options
        +add_vertex_attribute_remap(remap)
        +set_root_constant_layouts(layouts)
    }
    
    class CompilerCPP {
        +compile() string
        +emit_buffer_block(var)
        +emit_uniform(var)
    }
    
    class CompilerReflect {
        +compile() string
        +set_format(format)
    }
    
    Compiler <|-- CompilerGLSL
    CompilerGLSL <|-- CompilerMSL
    CompilerGLSL <|-- CompilerHLSL
    CompilerGLSL <|-- CompilerCPP
    Compiler <|-- CompilerReflect
```

**Sources:** [spirv_cross.hpp:157-178](), [spirv_glsl.hpp:75-240](), [spirv_msl.hpp:291-570](), [spirv_hlsl.hpp:400-450](), [spirv_cpp.hpp:25-45](), [spirv_reflect.hpp:30-50]()

### Compilation Pipeline Flow

```mermaid
flowchart TD
    A["SPIR-V Input"] --> B["Parser::parse()"]
    B --> C["ParsedIR"]
    C --> D{Backend Selection}
    
    D -->|"--glsl"| E["CompilerGLSL"]
    D -->|"--msl"| F["CompilerMSL"] 
    D -->|"--hlsl"| G["CompilerHLSL"]
    D -->|"--cpp"| H["CompilerCPP"]
    D -->|"--reflect"| I["CompilerReflect"]
    
    E --> J["emit_header()"]
    F --> K["build_implicit_builtins()"]
    G --> L["emit_interface_block_globally()"]
    H --> M["emit_buffer_block()"]
    I --> N["emit_json()"]
    
    J --> O["GLSL Output"]
    K --> P["MSL Output"] 
    L --> Q["HLSL Output"]
    M --> R["C++ Output"]
    N --> S["JSON Output"]
```

**Sources:** [main.cpp:228-266](), [spirv_glsl.cpp:672-752](), [spirv_msl.cpp:39-57](), [spirv_hlsl.cpp:528-537](), [spirv_cpp.cpp:30-50](), [spirv_reflect.cpp:25-50]()

## Backend Implementation Patterns

### Common Base Functionality

The `CompilerGLSL` class serves as the primary base for most backends, providing:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Type System | `type_to_glsl()` | Converts SPIR-V types to target language types |
| Resource Management | `emit_resources()` | Handles uniforms, textures, buffers |
| Control Flow | `emit_function()` | Translates SPIR-V control flow graphs |
| Expression Generation | `emit_instruction()` | Converts SPIR-V opcodes to target syntax |

**Sources:** [spirv_glsl.hpp:241-600](), [spirv_glsl.cpp:672-752]()

### Backend-Specific Specializations

Each backend overrides specific methods to handle target language requirements:

```mermaid
flowchart LR
    A["CompilerGLSL Base"] --> B["type_to_glsl()"]
    A --> C["emit_instruction()"]
    A --> D["compile()"]
    
    B --> E["CompilerMSL::type_to_glsl()"]
    B --> F["CompilerHLSL::type_to_glsl()"]
    
    C --> G["CompilerMSL::emit_instruction()"]
    C --> H["CompilerHLSL::emit_instruction()"]
    
    D --> I["CompilerMSL::compile()"]
    D --> J["CompilerHLSL::compile()"]
    
    E --> K["Metal Types<br/>half, float4x4"]
    F --> L["HLSL Types<br/>float4, matrix"]
    
    G --> M["MSL Builtins<br/>[[position]], [[vertex_id]]"]
    H --> N["HLSL Semantics<br/>SV_Position, SV_VertexID"]
```

**Sources:** [spirv_msl.cpp:249-320](), [spirv_hlsl.cpp:399-526]()

## Target Language Support Matrix

| Backend | Primary Use Case | Key Features | Platform Focus |
|---------|------------------|--------------|----------------|
| `CompilerGLSL` | OpenGL/Vulkan | Base functionality, extensions | Cross-platform |
| `CompilerMSL` | Metal/Apple | Resource binding, argument buffers | macOS, iOS |
| `CompilerHLSL` | DirectX | Register binding, semantics | Windows |
| `CompilerCPP` | CPU execution | C++ code generation | Debug/analysis |
| `CompilerReflect` | Tooling | JSON metadata extraction | Build tools |

**Sources:** [spirv_glsl.hpp:78-193](), [spirv_msl.hpp:295-570](), [spirv_hlsl.hpp:33-200]()

## Backend Options and Configuration

Each backend provides extensive configuration through options structures:

### CompilerGLSL::Options
- Version targeting (`version`, `es`)
- Feature flags (`vulkan_semantics`, `separate_shader_objects`)
- Code generation (`force_temporary`, `flatten_multidimensional_arrays`)

### CompilerMSL::Options  
- Platform selection (`Platform::iOS`, `Platform::macOS`)
- MSL version (`msl_version`)
- Resource binding (`argument_buffers`, `force_active_argument_buffer_resources`)

### CompilerHLSL::Options
- Shader model (`shader_model`)
- Binding modes (`HLSLBindingFlags`)
- Platform features (`point_size_compat`, `force_storage_buffer_as_uav`)

**Sources:** [spirv_glsl.hpp:78-193](), [spirv_msl.hpp:295-570](), [spirv_hlsl.hpp:138-250]()

## Compilation Entry Points

The main compilation workflow follows this pattern across all backends:

1. **Initialization**: Backend constructor with SPIR-V input
2. **Configuration**: Set backend-specific options
3. **Resource Setup**: Configure bindings, remappings
4. **Compilation**: Call `compile()` method
5. **Output**: Retrieve generated target language code

```cpp
// Example usage pattern from main.cpp
CompilerMSL msl(spirv);
msl.set_msl_options(opts);
msl.add_msl_resource_binding(binding);
string result = msl.compile();
```

**Sources:** [main.cpp:600-800](), [spirv_msl.cpp:39-57](), [spirv_hlsl.cpp:30-50]()

The backend system's modular design allows SPIRV-Cross to support diverse target platforms while maintaining code reuse and consistent behavior across different shader languages.

---

# Page: Metal Shading Language (MSL)

# Metal Shading Language (MSL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [reference/opt/shaders-msl/asm/frag/extract-packed-from-composite.asm.frag](reference/opt/shaders-msl/asm/frag/extract-packed-from-composite.asm.frag)
- [reference/opt/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag](reference/opt/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag)
- [reference/opt/shaders-msl/comp/rmw-opt.comp](reference/opt/shaders-msl/comp/rmw-opt.comp)
- [reference/opt/shaders-msl/comp/struct-packing.comp](reference/opt/shaders-msl/comp/struct-packing.comp)
- [reference/opt/shaders-msl/frag/complex-expression-in-access-chain.frag](reference/opt/shaders-msl/frag/complex-expression-in-access-chain.frag)
- [reference/opt/shaders-msl/tesc/matrix-output.multi-patch.tesc](reference/opt/shaders-msl/tesc/matrix-output.multi-patch.tesc)
- [reference/opt/shaders-msl/tesc/struct-output.multi-patch.tesc](reference/opt/shaders-msl/tesc/struct-output.multi-patch.tesc)
- [reference/opt/shaders-msl/vert/buffer_device_address.msl2.vert](reference/opt/shaders-msl/vert/buffer_device_address.msl2.vert)
- [reference/opt/shaders-msl/vert/packed_matrix.vert](reference/opt/shaders-msl/vert/packed_matrix.vert)
- [reference/opt/shaders-msl/vert/ubo.alignment.vert](reference/opt/shaders-msl/vert/ubo.alignment.vert)
- [reference/opt/shaders/asm/comp/control-flow-hints.asm.comp](reference/opt/shaders/asm/comp/control-flow-hints.asm.comp)
- [reference/opt/shaders/asm/frag/vector-shuffle-oom.asm.frag](reference/opt/shaders/asm/frag/vector-shuffle-oom.asm.frag)
- [reference/shaders-msl-no-opt/comp/implicit-integer-promotion.comp](reference/shaders-msl-no-opt/comp/implicit-integer-promotion.comp)
- [reference/shaders-msl/asm/frag/extract-packed-from-composite.asm.frag](reference/shaders-msl/asm/frag/extract-packed-from-composite.asm.frag)
- [reference/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag](reference/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag)
- [reference/shaders-msl/comp/struct-packing.comp](reference/shaders-msl/comp/struct-packing.comp)
- [reference/shaders-msl/frag/complex-expression-in-access-chain.frag](reference/shaders-msl/frag/complex-expression-in-access-chain.frag)
- [reference/shaders-msl/tesc/matrix-output.multi-patch.tesc](reference/shaders-msl/tesc/matrix-output.multi-patch.tesc)
- [reference/shaders-msl/tesc/struct-output.multi-patch.tesc](reference/shaders-msl/tesc/struct-output.multi-patch.tesc)
- [reference/shaders-msl/vert/buffer_device_address.msl2.vert](reference/shaders-msl/vert/buffer_device_address.msl2.vert)
- [reference/shaders-msl/vert/packed_matrix.vert](reference/shaders-msl/vert/packed_matrix.vert)
- [reference/shaders/asm/comp/control-flow-hints.asm.comp](reference/shaders/asm/comp/control-flow-hints.asm.comp)
- [reference/shaders/asm/frag/vector-shuffle-oom.asm.frag](reference/shaders/asm/frag/vector-shuffle-oom.asm.frag)
- [shaders/asm/comp/control-flow-hints.asm.comp](shaders/asm/comp/control-flow-hints.asm.comp)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)

</details>



This document covers SPIRV-Cross's Metal Shading Language (MSL) backend, which translates SPIR-V bytecode into Apple's Metal Shading Language for use on iOS, tvOS, and macOS platforms. For general shader compilation concepts, see [Core Architecture](#2). For GLSL-specific features, see [GLSL Backend](#3.3).

## Core MSL Compiler Architecture

The MSL backend is built around the `CompilerMSL` class, which extends `CompilerGLSL` to provide Metal-specific shader generation. The compiler handles platform differences, resource binding models, and MSL language features while maintaining compatibility with SPIR-V semantics.

### CompilerMSL Class Hierarchy

```mermaid
graph TD
    A["Compiler"] --> B["CompilerGLSL"]
    B --> C["CompilerMSL"]
    
    C --> D["MSLResourceBinding"]
    C --> E["MSLShaderInterfaceVariable"] 
    C --> F["MSLConstexprSampler"]
    C --> G["MSLVertexAttr"]
    
    H["Options"] --> I["Platform"]
    H --> J["msl_version"]
    H --> K["argument_buffers"]
    H --> L["multiview"]
    
    C --> H
```

The `CompilerMSL` class serves as the main entry point for MSL compilation, providing Metal-specific transformations while leveraging the base GLSL infrastructure for common shader operations.

Sources: [spirv_msl.hpp:291-292](), [spirv_msl.cpp:39-57]()

### Core Compilation Pipeline

```mermaid
graph LR
    A["SPIR-V Input"] --> B["CompilerMSL::compile"]
    B --> C["build_implicit_builtins"]
    C --> D["emit_resources_msl"]
    D --> E["emit_function"]
    E --> F["Metal Shader Output"]
    
    G["MSLResourceBinding"] --> D
    H["MSLShaderInterfaceVariable"] --> D
    I["Options"] --> B
```

The compilation process extends the base GLSL pipeline with MSL-specific resource emission and builtin handling. The `compile()` method orchestrates platform-specific transformations and resource binding generation.

Sources: [spirv_msl.cpp:1017-1014](), [spirv_glsl.cpp:672-752]()

## MSL Options and Configuration

### Platform and Version Management

The MSL compiler supports multiple Apple platforms and MSL language versions through a comprehensive options system:

| Platform | MSL Versions | Key Features |
|----------|--------------|--------------|
| iOS | 1.0, 1.1, 1.2, 2.0-2.4, 3.0-3.2 | Mobile GPU optimizations |
| macOS | 1.1, 1.2, 2.0-2.4, 3.0-3.2 | Desktop GPU features |
| tvOS | 1.1, 1.2, 2.0-2.4, 3.0-3.2 | Apple TV constraints |

```mermaid
graph TD
    A["CompilerMSL::Options"] --> B["Platform"]
    A --> C["msl_version"]
    A --> D["argument_buffers"]
    A --> E["multiview"]
    
    B --> F["iOS"]
    B --> G["macOS"]
    B --> H["tvOS"]
    
    C --> I["supports_msl_version"]
    C --> J["make_msl_version"]
    
    K["ios_use_simdgroup_functions"] --> F
    L["emulate_cube_array"] --> F
```

The `Options` struct provides fine-grained control over MSL generation, with platform-specific flags like `ios_use_simdgroup_functions` and version checks through `supports_msl_version()`.

Sources: [spirv_msl.hpp:294-569](), [spirv_msl.cpp:565-568]()

### Resource Index Management

MSL uses a different resource binding model than Vulkan, requiring automatic index assignment:

```mermaid
graph LR
    A["SPIR-V Descriptor Sets"] --> B["MSLResourceBinding"]
    B --> C["msl_buffer"]
    B --> D["msl_texture"] 
    B --> E["msl_sampler"]
    
    F["swizzle_buffer_index"] --> G["Buffer Indices"]
    H["indirect_params_buffer_index"] --> G
    I["shader_output_buffer_index"] --> G
    
    C --> G
    D --> J["Texture Indices"]
    E --> K["Sampler Indices"]
```

The compiler automatically assigns Metal resource indices while preserving SPIR-V binding semantics through the `MSLResourceBinding` system.

Sources: [spirv_msl.hpp:105-115](), [spirv_msl.cpp:73-122]()

## Resource Binding System

### MSLResourceBinding Structure

The MSL backend uses a sophisticated resource binding system to map SPIR-V descriptor sets to Metal's resource model:

```mermaid
graph TD
    A["MSLResourceBinding"] --> B["stage"]
    A --> C["desc_set"]
    A --> D["binding"]
    A --> E["count"]
    
    A --> F["msl_buffer"]
    A --> G["msl_texture"]
    A --> H["msl_sampler"]
    
    I["StageSetBinding"] --> J["resource_bindings map"]
    B --> I
    C --> I
    D --> I
    
    K["add_msl_resource_binding"] --> J
    L["is_msl_resource_binding_used"] --> J
```

Each `MSLResourceBinding` maps a SPIR-V resource (identified by stage, descriptor set, and binding) to Metal resource indices. The system supports arrays and runtime-sized resources.

Sources: [spirv_msl.hpp:105-115](), [spirv_msl.cpp:73-122]()

### Argument Buffers

MSL 2.0+ supports argument buffers for efficient resource binding:

```mermaid
graph LR
    A["argument_buffers=true"] --> B["Descriptor Set"]
    B --> C["Metal Argument Buffer"]
    
    D["pad_argument_buffer_resources"] --> E["Padding Calculation"]
    F["force_active_argument_buffer_resources"] --> G["ABI Compatibility"]
    
    H["discrete_descriptor_set"] --> I["Classic Binding"]
    J["argument_buffer_device_storage_mask"] --> K["Device Storage"]
    
    C --> L["[[id(N)]] attributes"]
    I --> M["[[buffer(N)]] attributes"]
```

Argument buffers group multiple resources into a single buffer, reducing binding overhead. The `pad_argument_buffer_resources` option ensures consistent layouts across shaders.

Sources: [spirv_msl.hpp:342-404](), [spirv_msl.cpp:136-151]()

### Dynamic Buffer Management

The MSL compiler handles dynamic uniform buffer offsets through specialized buffer management:

```mermaid
graph TD
    A["add_dynamic_buffer"] --> B["buffers_requiring_dynamic_offset"]
    B --> C["SetBindingPair"]
    C --> D["index"]
    C --> E["arrayOffsetBinding"]
    
    F["Dynamic Offset Buffer"] --> G["spvDynamicOffsets"]
    G --> H["Runtime Offset Calculation"]
    
    I["buffer_size_buffer_index"] --> J["Buffer Size Information"]
    K["OpArrayLength"] --> J
```

Dynamic buffers enable efficient uniform buffer management by calculating offsets at runtime rather than creating separate bindings for each offset.

Sources: [spirv_msl.cpp:124-128](), [spirv_msl.hpp:313-315]()

## Shader Interface Management

### MSLShaderInterfaceVariable

The MSL backend provides detailed control over shader inputs and outputs through interface variables:

```mermaid
graph TD
    A["MSLShaderInterfaceVariable"] --> B["location"]
    A --> C["component"]
    A --> D["format"]
    A --> E["builtin"]
    A --> F["vecsize"]
    A --> G["rate"]
    
    H["MSL_SHADER_VARIABLE_FORMAT_UINT8"] --> D
    I["MSL_SHADER_VARIABLE_FORMAT_UINT16"] --> D
    J["MSL_SHADER_VARIABLE_FORMAT_ANY16"] --> D
    
    K["MSL_SHADER_VARIABLE_RATE_PER_VERTEX"] --> G
    L["MSL_SHADER_VARIABLE_RATE_PER_PRIMITIVE"] --> G
    M["MSL_SHADER_VARIABLE_RATE_PER_PATCH"] --> G
```

Interface variables allow precise control over vertex attribute formats and interpolation rates, enabling optimization for specific GPU architectures.

Sources: [spirv_msl.hpp:76-84](), [spirv_msl.cpp:59-71]()

### Builtin Variable Handling

The compiler automatically creates required builtin variables based on shader usage:

```mermaid
graph LR
    A["build_implicit_builtins"] --> B["Builtin Analysis"]
    B --> C["need_vertex_params"]
    B --> D["need_sample_pos"]
    B --> E["need_subgroup_mask"]
    
    F["builtin_vertex_idx_id"] --> G["gl_VertexIndex"]
    H["builtin_instance_idx_id"] --> I["gl_InstanceIndex"]
    J["builtin_frag_coord_id"] --> K["gl_FragCoord"]
    
    L["mark_implicit_builtin"] --> M["Interface Variables"]
```

The `build_implicit_builtins()` function analyzes shader requirements and creates necessary builtin variables, handling platform differences automatically.

Sources: [spirv_msl.cpp:250-1013]()

## Platform Adaptations

### iOS vs macOS Differences

The MSL compiler handles significant differences between Apple platforms:

```mermaid
graph TD
    A["Platform Detection"] --> B["is_ios"]
    A --> C["is_macos"]
    
    B --> D["Subgroup Limitations"]
    B --> E["Texture Cube Array Emulation"]
    B --> F["SIMD vs Quadgroup"]
    
    C --> G["Full Feature Support"]
    C --> H["Desktop GPU Optimizations"]
    
    I["ios_use_simdgroup_functions"] --> J["SIMD Group Operations"]
    K["emulate_cube_array"] --> L["texture2d_array Fallback"]
    M["use_quadgroup_operation"] --> N["Quadgroup Functions"]
```

iOS devices have hardware limitations that require software emulation or alternative implementations for certain features.

Sources: [spirv_msl.hpp:545-558](), [spirv_msl.cpp:261-262]()

### Metal Version Compatibility

```mermaid
graph LR
    A["supports_msl_version"] --> B["Feature Gates"]
    B --> C["Native Texel Buffers"]
    B --> D["Argument Buffers"]
    B --> E["Subgroup Operations"]
    
    F["MSL 1.2"] --> G["Basic Features"]
    H["MSL 2.0"] --> I["Argument Buffers"]
    J["MSL 2.1"] --> K["Native Texel Buffers"]
    L["MSL 2.4"] --> M["Advanced Subgroups"]
    
    N["make_msl_version"] --> O["Version Encoding"]
```

The compiler uses version checks to enable features only when the target MSL version supports them, ensuring compatibility across different Metal SDK versions.

Sources: [spirv_msl.hpp:560-568]()

## Advanced MSL Features

### Tessellation Support

MSL tessellation requires significant shader structure modifications:

```mermaid
graph TD
    A["Tessellation Shaders"] --> B["vertex_for_tessellation"]
    B --> C["Compute Kernel Translation"]
    
    D["multi_patch_workgroup"] --> E["Workgroup Optimization"]
    F["raw_buffer_tese_input"] --> G["Buffer-based Input"]
    
    H["TessLevelOuter"] --> I["spvTessLevel buffers"]
    H --> J["TessLevelInner"]
    
    K["PatchVertices"] --> L["Patch Size Calculation"]
    M["InvocationId"] --> N["Thread Index Mapping"]
```

Tessellation shaders are converted to compute kernels with specialized buffer layouts for patch data and tessellation factors.

Sources: [spirv_msl.hpp:415-428](), [spirv_msl.cpp:255-256]()

### Subgroup Operations

MSL provides multiple implementations for subgroup operations depending on platform capabilities:

```mermaid
graph LR
    A["Subgroup Operations"] --> B["SIMD Groups"]
    A --> C["Quadgroups"]
    A --> D["Emulation"]
    
    E["ios_use_simdgroup_functions"] --> B
    F["use_quadgroup_operation"] --> C
    G["emulate_subgroups"] --> D
    
    H["SubgroupSize"] --> I["thread_execution_width"]
    H --> J["fixed_subgroup_size"]
    
    K["SubgroupLocalInvocationId"] --> L["thread_index_in_simdgroup"]
```

The compiler automatically selects the appropriate subgroup implementation based on platform capabilities and options.

Sources: [spirv_msl.hpp:438-456](), [spirv_msl.cpp:275-278]()

### Framebuffer Fetch and Input Attachments

MSL supports efficient framebuffer fetch for reading previous pixel values:

```mermaid
graph TD
    A["use_framebuffer_fetch_subpasses"] --> B["Native FB Fetch"]
    A --> C["Texture-based Fallback"]
    
    D["input_attachment_is_ds_attachment"] --> E["Depth/Stencil Handling"]
    F["arrayed_subpass_input"] --> G["Layered Attachments"]
    
    H["SubpassData"] --> I["[[color(N)]] attribute"]
    J["gl_FragCoord"] --> K["Coordinate Calculation"]
    L["gl_Layer"] --> M["Layer Selection"]
```

Framebuffer fetch provides high-performance access to previous rendering results without explicit texture sampling.

Sources: [spirv_msl.hpp:373-434](), [spirv_msl.cpp:370-397]()

---

# Page: HLSL Backend

# HLSL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders-hlsl/frag/io-block.frag](reference/opt/shaders-hlsl/frag/io-block.frag)
- [reference/opt/shaders-hlsl/frag/sample-cmp-level-zero.frag](reference/opt/shaders-hlsl/frag/sample-cmp-level-zero.frag)
- [reference/opt/shaders-hlsl/frag/tex-sampling.frag](reference/opt/shaders-hlsl/frag/tex-sampling.frag)
- [reference/opt/shaders-hlsl/frag/texture-proj-shadow.frag](reference/opt/shaders-hlsl/frag/texture-proj-shadow.frag)
- [reference/opt/shaders-hlsl/vert/locations.vert](reference/opt/shaders-hlsl/vert/locations.vert)
- [reference/opt/shaders-hlsl/vert/qualifiers.vert](reference/opt/shaders-hlsl/vert/qualifiers.vert)
- [reference/opt/shaders-msl/frag/swizzle.frag](reference/opt/shaders-msl/frag/swizzle.frag)
- [reference/opt/shaders-msl/frag/texture-proj-shadow.frag](reference/opt/shaders-msl/frag/texture-proj-shadow.frag)
- [reference/opt/shaders/frag/swizzle.frag](reference/opt/shaders/frag/swizzle.frag)
- [reference/shaders-hlsl-no-opt/asm/vert/block-struct-initializer.asm.vert](reference/shaders-hlsl-no-opt/asm/vert/block-struct-initializer.asm.vert)
- [reference/shaders-hlsl-no-opt/asm/vert/complex-link-by-name.asm.vert](reference/shaders-hlsl-no-opt/asm/vert/complex-link-by-name.asm.vert)
- [reference/shaders-hlsl-no-opt/vert/block-io-auto-location-assignment.vert](reference/shaders-hlsl-no-opt/vert/block-io-auto-location-assignment.vert)
- [reference/shaders-hlsl/frag/basic.frag](reference/shaders-hlsl/frag/basic.frag)
- [reference/shaders-hlsl/frag/builtins.frag](reference/shaders-hlsl/frag/builtins.frag)
- [reference/shaders-hlsl/frag/io-block.frag](reference/shaders-hlsl/frag/io-block.frag)
- [reference/shaders-hlsl/frag/mrt.frag](reference/shaders-hlsl/frag/mrt.frag)
- [reference/shaders-hlsl/frag/partial-write-preserve.frag](reference/shaders-hlsl/frag/partial-write-preserve.frag)
- [reference/shaders-hlsl/frag/resources.frag](reference/shaders-hlsl/frag/resources.frag)
- [reference/shaders-hlsl/frag/sample-cmp-level-zero.frag](reference/shaders-hlsl/frag/sample-cmp-level-zero.frag)
- [reference/shaders-hlsl/frag/tex-sampling.frag](reference/shaders-hlsl/frag/tex-sampling.frag)
- [reference/shaders-hlsl/frag/texture-proj-shadow.frag](reference/shaders-hlsl/frag/texture-proj-shadow.frag)
- [reference/shaders-hlsl/vert/basic.vert](reference/shaders-hlsl/vert/basic.vert)
- [reference/shaders-hlsl/vert/instancing.vert](reference/shaders-hlsl/vert/instancing.vert)
- [reference/shaders-hlsl/vert/locations.vert](reference/shaders-hlsl/vert/locations.vert)
- [reference/shaders-hlsl/vert/qualifiers.vert](reference/shaders-hlsl/vert/qualifiers.vert)
- [reference/shaders-msl/frag/texture-proj-shadow.frag](reference/shaders-msl/frag/texture-proj-shadow.frag)
- [reference/shaders/desktop-only/frag/texture-proj-shadow.desktop.frag](reference/shaders/desktop-only/frag/texture-proj-shadow.desktop.frag)
- [shaders-hlsl/frag/builtins.frag](shaders-hlsl/frag/builtins.frag)
- [shaders-hlsl/frag/io-block.frag](shaders-hlsl/frag/io-block.frag)
- [shaders-hlsl/frag/mrt.frag](shaders-hlsl/frag/mrt.frag)
- [shaders-hlsl/frag/resources.frag](shaders-hlsl/frag/resources.frag)
- [shaders-hlsl/frag/sample-cmp-level-zero.frag](shaders-hlsl/frag/sample-cmp-level-zero.frag)
- [shaders-hlsl/frag/tex-sampling.frag](shaders-hlsl/frag/tex-sampling.frag)
- [shaders-hlsl/frag/texture-proj-shadow.frag](shaders-hlsl/frag/texture-proj-shadow.frag)
- [shaders-hlsl/vert/instancing.vert](shaders-hlsl/vert/instancing.vert)
- [shaders-hlsl/vert/locations.vert](shaders-hlsl/vert/locations.vert)
- [shaders-msl/frag/texture-proj-shadow.frag](shaders-msl/frag/texture-proj-shadow.frag)
- [shaders/desktop-only/frag/texture-proj-shadow.desktop.frag](shaders/desktop-only/frag/texture-proj-shadow.desktop.frag)

</details>



## Purpose and Scope

The HLSL Backend is responsible for translating SPIR-V intermediate representation into DirectX High-Level Shading Language (HLSL) code. This backend handles DirectX-specific semantics, register binding conventions, and HLSL language features required for compatibility with DirectX 11/12 graphics pipelines.

This document covers HLSL-specific translation features including resource binding, semantic assignment, and DirectX API conventions. For Metal Shading Language translation, see [MSL Backend](#3.1). For OpenGL GLSL translation, see [GLSL Backend](#3.3).

## HLSL Code Generation Architecture

The HLSL backend extends the base GLSL compiler infrastructure to provide DirectX-specific code generation. The translation process follows a structured pipeline that transforms SPIR-V constructs into HLSL equivalents while maintaining semantic correctness.

```mermaid
graph TB
    subgraph "HLSL Translation Pipeline"
        A["CompilerHLSL"] --> B["SPIR-V Analysis"]
        B --> C["Resource Discovery"]
        C --> D["Semantic Assignment"]
        D --> E["Register Mapping"]
        E --> F["Code Generation"]
        F --> G["HLSL Output"]
    end
    
    subgraph "Core Components"
        H["emit_instruction()"] --> I["emit_texture_op()"]
        I --> J["emit_sampled_image_op()"]
        J --> K["emit_uniform()"]
        K --> L["emit_interface_block()"]
    end
    
    subgraph "HLSL Specifics"
        M["SV_Position mapping"] --> N["Register allocation"]
        N --> O["Semantic decoration"]
        O --> P["Matrix layout"]
        P --> Q["Texture binding"]
    end
    
    A --> H
    D --> M
    E --> N
```

**HLSL Backend Core Architecture**

Sources: [reference/shaders-hlsl/vert/basic.vert:1-40](), [reference/shaders-hlsl/frag/basic.frag:1-33]()

## Resource Binding and Register Mapping

HLSL uses explicit register binding for resources, requiring the backend to map SPIR-V bindings to DirectX register spaces. The system automatically assigns `register(t#)` for textures, `register(s#)` for samplers, and `register(b#)` for constant buffers.

```mermaid
graph LR
    subgraph "SPIR-V Resources"
        A["binding = 0"] --> D["Texture2D register(t0)"]
        B["binding = 1"] --> E["SamplerState register(s0)"] 
        C["binding = 3"] --> F["cbuffer register(b3)"]
    end
    
    subgraph "HLSL Register Assignment"
        D --> G["_uTex_sampler naming"]
        E --> H["Combined sampler handling"]
        F --> I["packoffset calculation"]
    end
    
    subgraph "Binding Examples"
        J["uniform sampler2D"] --> K["Texture2D + SamplerState"]
        L["uniform buffer"] --> M["cbuffer with packoffset"]
        N["push_constant"] --> O["cbuffer PushMe"]
    end
```

**Resource Binding Translation Process**

The backend handles complex resource binding scenarios including:

| SPIR-V Resource Type | HLSL Translation | Register Type |
|---------------------|------------------|---------------|
| `sampler2D` | `Texture2D<float4>` + `SamplerState` | `t#` + `s#` |
| `sampler2DShadow` | `Texture2D<float4>` + `SamplerComparisonState` | `t#` + `s#` |
| `uniform buffer` | `cbuffer` with `packoffset` | `b#` |
| `push_constant` | `cbuffer` (unnamed) | Push constants |
| `texture2D` + `sampler` | Separate `Texture2D` + `SamplerState` | `t#` + `s#` |

Sources: [reference/shaders-hlsl/frag/tex-sampling.frag:1-25](), [reference/shaders-hlsl/frag/resources.frag:1-13]()

## Shader Stage I/O Handling

The HLSL backend generates structured input/output handling through `SPIRV_Cross_Input` and `SPIRV_Cross_Output` structures. This approach provides type safety while maintaining compatibility with DirectX pipeline state objects.

```mermaid
graph TB
    subgraph "Stage Function Generation"
        A["SPIR-V main()"] --> B["vert_main()/frag_main()"]
        B --> C["HLSL main() wrapper"]
    end
    
    subgraph "I/O Marshalling"
        D["SPIRV_Cross_Input"] --> E["Static global variables"]
        E --> F["Stage function execution"]
        F --> G["SPIRV_Cross_Output"]
    end
    
    subgraph "Semantic Assignment"
        H["gl_Position"] --> I["SV_Position"]
        J["location = 0 out"] --> K["SV_Target0"]
        L["gl_FragDepth"] --> M["SV_Depth"]
        N["location = N in/out"] --> O["TEXCOORD#"]
    end
    
    C --> D
    G --> H
```

**HLSL Stage I/O Architecture**

The wrapper function pattern isolates the core shader logic while providing DirectX-compatible interfaces:

```hlsl
// Generated wrapper structure
struct SPIRV_Cross_Input
{
    float4 aVertex : TEXCOORD0;
    float3 aNormal : TEXCOORD1;
};

struct SPIRV_Cross_Output
{
    float3 vNormal : TEXCOORD0;
    float4 gl_Position : SV_Position;
};

// Main wrapper function
SPIRV_Cross_Output main(SPIRV_Cross_Input stage_input)
{
    aVertex = stage_input.aVertex;
    aNormal = stage_input.aNormal;
    vert_main();  // Core logic
    SPIRV_Cross_Output stage_output;
    stage_output.gl_Position = gl_Position;
    stage_output.vNormal = vNormal;
    return stage_output;
}
```

Sources: [reference/shaders-hlsl/vert/basic.vert:12-39](), [reference/shaders-hlsl/frag/basic.frag:8-32]()

## Texture and Sampler Operations

HLSL texture operations require explicit sampler objects and use method-call syntax rather than GLSL's function-call approach. The backend maps SPIR-V texture instructions to appropriate HLSL texture methods.

| SPIR-V Operation | GLSL Function | HLSL Method |
|-----------------|---------------|-------------|
| `OpImageSample` | `texture()` | `.Sample()` |
| `OpImageSampleBias` | `texture(bias)` | `.SampleBias()` |
| `OpImageSampleLevel` | `textureLod()` | `.SampleLevel()` |
| `OpImageSampleGrad` | `textureGrad()` | `.SampleGrad()` |
| `OpImageSampleDref` | `texture(shadow)` | `.SampleCmp()` |
| `OpImageGather` | `textureGather()` | `.GatherRed/Green/Blue/Alpha()` |
| `OpImageFetch` | `texelFetch()` | `.Load()` |

```mermaid
graph LR
    subgraph "Texture Sampling Translation"
        A["texture(sampler2D, uv)"] --> B["tex2d.Sample(_sampler, uv)"]
        C["textureOffset(sampler, uv, offset)"] --> D["tex.Sample(_sampler, uv, offset)"]
        E["textureLod(sampler, uv, lod)"] --> F["tex.SampleLevel(_sampler, uv, lod)"]
    end
    
    subgraph "Shadow Sampling"
        G["texture(sampler2DShadow, uvw)"] --> H["tex.SampleCmp(_sampler, uv, w)"]
        I["SamplerState"] --> J["SamplerComparisonState"]
    end
    
    subgraph "Gather Operations"
        K["textureGather(tex, uv, component)"] --> L["tex.GatherRed/Green/Blue/Alpha()"]
    end
```

**Texture Operation Translation Process**

Sources: [reference/shaders-hlsl/frag/tex-sampling.frag:47-93](), [reference/shaders-hlsl/frag/sample-cmp-level-zero.frag:27-42]()

## HLSL-Specific Language Features

The HLSL backend handles DirectX-specific language constructs that differ from GLSL, including matrix layout specifications, interpolation qualifiers, and system value semantics.

### Matrix Layout and Operations

HLSL uses row-major matrix layout by default, requiring explicit `row_major` qualifiers for compatibility with GLSL's column-major conventions:

```hlsl
cbuffer UBO : register(b0)
{
    row_major float4x4 _16_uMVP : packoffset(c0);
};

gl_Position = mul(aVertex, _16_uMVP);  // Matrix multiplication order
```

### Interpolation Qualifiers

| GLSL Qualifier | HLSL Qualifier | Usage |
|---------------|----------------|--------|
| `flat` | `nointerpolation` | No interpolation |
| `smooth` | (default) | Linear interpolation |
| `noperspective` | `noperspective` | Screen-space linear |
| `centroid` | `centroid` | Centroid sampling |
| `sample` | `sample` | Per-sample evaluation |

Sources: [reference/shaders-hlsl/vert/basic.vert:3](), [reference/shaders-hlsl/vert/qualifiers.vert:18-25]()

## Semantic Assignment System

The HLSL backend implements automatic semantic assignment for vertex attributes and pixel shader outputs. The system manages both user-defined locations and system value semantics.

```mermaid
graph TB
    subgraph "Input Semantic Assignment"
        A["location = 0"] --> B["TEXCOORD0"]
        C["location = 1"] --> D["TEXCOORD1"]
        E["location = N"] --> F["TEXCOORD#"]
    end
    
    subgraph "Output Semantic Assignment"
        G["gl_Position"] --> H["SV_Position"]
        I["location = 0 out"] --> J["SV_Target0"]
        K["location = 1 out"] --> L["SV_Target1"]
        M["gl_FragDepth"] --> N["SV_Depth"]
    end
    
    subgraph "Complex I/O Handling"
        O["Interface blocks"] --> P["Flattened members"]
        Q["Array variables"] --> R["Multiple semantics"]
        S["Struct types"] --> T["Component expansion"]
    end
```

**Semantic Assignment Process**

The system handles complex scenarios including interface blocks, arrays, and nested structures:

```hlsl
// Interface block flattening
layout(location = 1) in VertexOut {
    vec4 a;
    vec4 b;
};

// Becomes:
struct SPIRV_Cross_Input {
    float4 VertexOut_a : TEXCOORD1;
    float4 VertexOut_b : TEXCOORD2;
};
```

Sources: [reference/shaders-hlsl/vert/locations.vert:25-41](), [reference/shaders-hlsl/frag/io-block.frag:10-14]()

## Built-in Variable Mapping

HLSL system values require specific semantic mappings that differ from GLSL built-in variables. The backend automatically handles these translations:

| GLSL Built-in | HLSL Semantic | Notes |
|--------------|---------------|--------|
| `gl_Position` | `SV_Position` | Vertex output position |
| `gl_FragCoord` | `SV_Position` | Fragment input (with w-correction) |
| `gl_FragDepth` | `SV_Depth` | Fragment output depth |
| `gl_VertexIndex` | `SV_VertexID` | Vertex index |
| `gl_InstanceIndex` | `SV_InstanceID` | Instance index |
| `gl_FrontFacing` | `SV_IsFrontFace` | Front face determination |

### Fragment Coordinate Handling

The backend applies automatic perspective correction for fragment coordinates:

```hlsl
gl_FragCoord = stage_input.gl_FragCoord;
gl_FragCoord.w = 1.0 / gl_FragCoord.w;  // Perspective correction
```

Sources: [reference/shaders-hlsl/frag/builtins.frag:26-27](), [reference/shaders-hlsl/vert/instancing.vert:6-7]()

## Multiple Render Target Support

The HLSL backend supports multiple render targets through automatic `SV_Target#` semantic assignment:

```hlsl
struct SPIRV_Cross_Output
{
    float4 RT0 : SV_Target0;
    float4 RT1 : SV_Target1;
    float4 RT2 : SV_Target2;
    float4 RT3 : SV_Target3;
};
```

Sources: [reference/shaders-hlsl/frag/mrt.frag:6-12]()

## Testing and Validation

The HLSL backend includes comprehensive test coverage through reference shader comparisons. The testing infrastructure validates:

- Basic vertex and fragment shader translation
- Complex texture sampling operations  
- Resource binding and semantic assignment
- Built-in variable mapping
- Interpolation qualifier handling
- Multiple render target support
- Matrix layout and operations

```mermaid
graph LR
    subgraph "Test Categories"
        A["reference/shaders-hlsl/"] --> B["Expected HLSL output"]
        C["shaders-hlsl/"] --> D["GLSL input shaders"]
        E["reference/opt/shaders-hlsl/"] --> F["Optimized variants"]
    end
    
    subgraph "Validation Process"
        G["GLSL → SPIR-V"] --> H["SPIR-V → HLSL"]
        H --> I["Reference comparison"]
        I --> J["Cross-platform testing"]
    end
```

**HLSL Testing Infrastructure**

Sources: [reference/shaders-hlsl/](), [reference/opt/shaders-hlsl/]()

---

# Page: GLSL Backend

# GLSL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [reference/shaders-hlsl/frag/boolean-mix.frag](reference/shaders-hlsl/frag/boolean-mix.frag)
- [reference/shaders-msl/frag/mix.frag](reference/shaders-msl/frag/mix.frag)
- [reference/shaders/asm/frag/undef-variable-store.asm.frag](reference/shaders/asm/frag/undef-variable-store.asm.frag)
- [reference/shaders/comp/cfg.comp](reference/shaders/comp/cfg.comp)
- [reference/shaders/comp/dowhile.comp](reference/shaders/comp/dowhile.comp)
- [reference/shaders/comp/generate_height.comp](reference/shaders/comp/generate_height.comp)
- [reference/shaders/comp/torture-loop.comp](reference/shaders/comp/torture-loop.comp)
- [reference/shaders/desktop-only/comp/fp64.desktop.comp](reference/shaders/desktop-only/comp/fp64.desktop.comp)
- [reference/shaders/desktop-only/comp/int64.desktop.comp](reference/shaders/desktop-only/comp/int64.desktop.comp)
- [reference/shaders/desktop-only/frag/in-block-qualifiers.frag](reference/shaders/desktop-only/frag/in-block-qualifiers.frag)
- [reference/shaders/desktop-only/vert/out-block-qualifiers.vert](reference/shaders/desktop-only/vert/out-block-qualifiers.vert)
- [reference/shaders/frag/constant-array.frag](reference/shaders/frag/constant-array.frag)
- [reference/shaders/frag/for-loop-init.frag](reference/shaders/frag/for-loop-init.frag)
- [reference/shaders/frag/ground.frag](reference/shaders/frag/ground.frag)
- [reference/shaders/frag/mix.frag](reference/shaders/frag/mix.frag)
- [reference/shaders/legacy/fragment/struct-varying.legacy.frag](reference/shaders/legacy/fragment/struct-varying.legacy.frag)
- [reference/shaders/tesc/basic.tesc](reference/shaders/tesc/basic.tesc)
- [reference/shaders/tesc/water_tess.tesc](reference/shaders/tesc/water_tess.tesc)
- [reference/shaders/tese/water_tess.tese](reference/shaders/tese/water_tess.tese)
- [reference/shaders/vert/ground.vert](reference/shaders/vert/ground.vert)
- [reference/shaders/vert/ocean.vert](reference/shaders/vert/ocean.vert)
- [shaders-hlsl/frag/boolean-mix.frag](shaders-hlsl/frag/boolean-mix.frag)
- [shaders/asm/frag/undef-variable-store.asm.frag](shaders/asm/frag/undef-variable-store.asm.frag)
- [shaders/desktop-only/frag/in-block-qualifiers.frag](shaders/desktop-only/frag/in-block-qualifiers.frag)
- [shaders/desktop-only/vert/out-block-qualifiers.vert](shaders/desktop-only/vert/out-block-qualifiers.vert)
- [shaders/frag/for-loop-init.frag](shaders/frag/for-loop-init.frag)
- [shaders/legacy/fragment/struct-varying.legacy.frag](shaders/legacy/fragment/struct-varying.legacy.frag)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)

</details>



## Purpose and Scope

The GLSL Backend is the core shader translation system in SPIRV-Cross that converts SPIR-V bytecode to OpenGL Shading Language (GLSL). It serves as the foundational backend from which other target language backends inherit, including MSL ([3.1](#3.1)) and HLSL ([3.2](#3.2)). The GLSL backend handles OpenGL and OpenGL ES compatibility, extension management, version targeting, and provides the base infrastructure for shader code generation.

For information about the overall compilation pipeline architecture, see [Core Architecture](#2). For details about other target language backends that build upon this foundation, see [Target Language Backends](#3).

## Architecture Overview

The GLSL backend is built around the `CompilerGLSL` class, which serves as both a complete GLSL compiler and the base class for other shader language backends.

### Class Hierarchy

```mermaid
graph TD
    Compiler["Compiler<br/>(spirv_cross.hpp)"] --> CompilerGLSL["CompilerGLSL<br/>(spirv_glsl.hpp)"]
    CompilerGLSL --> CompilerMSL["CompilerMSL<br/>(spirv_msl.hpp)"]
    CompilerGLSL --> CompilerHLSL["CompilerHLSL<br/>(spirv_hlsl.hpp)"]
    CompilerGLSL --> CompilerCPP["CompilerCPP<br/>(spirv_cpp.hpp)"]
    
    Compiler --> ParsedIR["ParsedIR<br/>Intermediate Representation"]
    ParsedIR --> SPIRType["SPIRType"]
    ParsedIR --> SPIRVariable["SPIRVariable"] 
    ParsedIR --> SPIRFunction["SPIRFunction"]
    ParsedIR --> SPIRConstant["SPIRConstant"]
```

**Sources:** [spirv_glsl.hpp:75-76](), [spirv_msl.hpp:291](), [spirv_hlsl.cpp:30-32](), [spirv_cross.hpp:157-174]()

### Core Components

```mermaid
graph LR
    subgraph "CompilerGLSL Core"
        Options["Options<br/>Configuration"]
        Backend["backend<br/>Target Info"]
        Buffer["StringStream<br/>Output Buffer"]
    end
    
    subgraph "Code Generation"
        EmitHeader["emit_header()<br/>Version & Extensions"]
        EmitResources["emit_resources()<br/>Variables & Buffers"]
        EmitFunction["emit_function()<br/>Shader Entry Point"]
    end
    
    subgraph "Utility Systems"
        Extensions["Extension Management"]
        Polyfills["Polyfill System"]
        TypeSystem["Type Conversion"]
    end
    
    Options --> EmitHeader
    Backend --> EmitResources
    Buffer --> EmitFunction
    Extensions --> EmitHeader
    Polyfills --> EmitHeader
    TypeSystem --> EmitResources
```

**Sources:** [spirv_glsl.hpp:78-193](), [spirv_glsl.cpp:818-751](), [spirv_glsl.cpp:672-751]()

## Compilation Pipeline

The GLSL compilation follows a multi-pass approach with dependency tracking and recompilation when necessary.

### Pipeline Flow

```mermaid
graph TD
    Start["compile() Entry"] --> Init["ir.fixup_reserved_names()"]
    Init --> Backend["Configure backend flags"]
    Backend --> Extensions["find_static_extensions()"]
    Extensions --> Analysis["analyze_image_and_sampler_usage()"]
    Analysis --> Loop{"Pass Loop"}
    
    Loop --> Reset["reset(pass_count)"]
    Reset --> EmitHeader["emit_header()"]
    EmitHeader --> EmitResources["emit_resources()"]
    EmitResources --> EmitPolyfills["emit_polyfills()"]
    EmitPolyfills --> EmitEntry["emit_function(entry_point)"]
    EmitEntry --> CheckRecompile{"is_forcing_recompilation()?"}
    
    CheckRecompile -->|Yes| Loop
    CheckRecompile -->|No| Finalize["Finalize output"]
    Finalize --> Return["return buffer.str()"]
```

**Sources:** [spirv_glsl.cpp:672-751](), [spirv_glsl.cpp:300-348](), [spirv_glsl.cpp:399-644]()

### Backend Configuration

The GLSL backend configures target-specific behaviors during initialization:

```mermaid
graph LR
    subgraph "Backend Flags"
        Vulkan["vulkan_semantics<br/>Vulkan vs OpenGL"]
        Precision["allow_precision_qualifiers<br/>ES precision support"]
        InOut["force_gl_in_out_block<br/>Interface blocks"]
        Extensions["supports_extensions<br/>Extension system"]
    end
    
    subgraph "Version Detection"
        ES["options.es<br/>OpenGL ES mode"]
        Version["options.version<br/>Target version"]
        Legacy["is_legacy_es()<br/>ES 100 detection"]
    end
    
    Vulkan --> Precision
    ES --> Precision
    Version --> Legacy
    Legacy --> InOut
```

**Sources:** [spirv_glsl.cpp:676-695](), [spirv_glsl.hpp:78-193]()

## Options and Configuration

The GLSL backend provides extensive configuration through the `Options` struct, allowing fine-grained control over output generation.

### Core Options

| Option | Type | Purpose |
|--------|------|---------|
| `version` | `uint32_t` | Target GLSL version (e.g., 450, 310) |
| `es` | `bool` | Generate OpenGL ES shaders |
| `vulkan_semantics` | `bool` | Use Vulkan-specific features |
| `separate_shader_objects` | `bool` | Enable GL_ARB_separate_shader_objects |
| `force_temporary` | `bool` | Debug option for temporary variables |
| `emit_push_constant_as_uniform_buffer` | `bool` | Convert push constants to UBOs |

**Sources:** [spirv_glsl.hpp:78-193]()

### Advanced Configuration

```mermaid
graph TD
    subgraph "Memory Layout"
        Flatten["flatten_multidimensional_arrays<br/>Array flattening"]
        BufferMode["emit_uniform_buffer_as_plain_uniforms<br/>UBO handling"]
    end
    
    subgraph "Precision & Quality"
        Precision["fragment.default_float_precision<br/>ES precision"]
        NaN["relax_nan_checks<br/>NaN behavior"]
        RowMajor["enable_row_major_load_workaround<br/>AMD workaround"]
    end
    
    subgraph "Extensions & Features"
        Pack420["enable_420pack_extension<br/>Binding support"]
        LineDir["emit_line_directives<br/>Debug info"]
        ZeroInit["force_zero_initialized_variables<br/>WebGPU compat"]
    end
```

**Sources:** [spirv_glsl.hpp:104-192](), [spirv_glsl.cpp:399-644]()

## Version and Extension Management

The GLSL backend automatically detects required extensions and manages version compatibility.

### Extension Detection System

```mermaid
graph TD
    Analyze["find_static_extensions()"] --> TypeScan["Scan SPIRType objects"]
    TypeScan --> Capabilities["Check declared_capabilities"]
    Capabilities --> ExecutionModel["Analyze execution_model"]
    
    TypeScan --> Extensions["Required Extensions"]
    Extensions --> FP64["GL_ARB_gpu_shader_fp64"]
    Extensions --> Int64["GL_ARB_gpu_shader_int64"]
    Extensions --> Int16["GL_EXT_shader_explicit_arithmetic_types_int16"]
    Extensions --> Compute["GL_ARB_compute_shader"]
    Extensions --> RayTracing["GL_EXT_ray_tracing"]
    
    Capabilities --> Subgroups["Subgroup Operations"]
    Capabilities --> RayQuery["Ray Query"]
    Capabilities --> Multiview["Multiview"]
```

**Sources:** [spirv_glsl.cpp:399-644](), [spirv_glsl.cpp:646-656]()

### Version Compatibility

The backend handles version-specific features through conditional compilation:

| Feature | Minimum Version | Extension Fallback |
|---------|----------------|-------------------|
| Compute Shaders | GLSL 430 / ES 310 | `GL_ARB_compute_shader` |
| Geometry Shaders | GLSL 150 / ES 320 | `GL_ARB_geometry_shader4` |
| Tessellation | GLSL 400 / ES 320 | `GL_ARB_tessellation_shader` |
| 64-bit Integers | No minimum | `GL_ARB_gpu_shader_int64` |
| Ray Tracing | GLSL 460 | `GL_EXT_ray_tracing` |

**Sources:** [spirv_glsl.cpp:435-512]()

## Code Generation Details

The GLSL backend implements comprehensive code generation covering all SPIR-V constructs.

### Resource Declaration

```mermaid
graph LR
    subgraph "Buffer Types"
        UBO["Uniform Buffer Objects<br/>emit_uniform_block()"]
        SSBO["Shader Storage Buffers<br/>emit_buffer_block()"]
        Push["Push Constants<br/>emit_push_constant_block()"]
    end
    
    subgraph "Texture Resources"
        Images["Images<br/>image_type_glsl()"]
        Samplers["Samplers<br/>SamplerState"]
        Combined["Combined Image Samplers<br/>sampler2D"]
    end
    
    subgraph "Interface Variables"
        Input["Input Variables<br/>StorageClassInput"]
        Output["Output Variables<br/>StorageClassOutput"]
        Builtins["Built-in Variables<br/>gl_Position, etc."]
    end
```

**Sources:** [spirv_glsl.cpp:2800-3200](), [spirv_glsl.cpp:4200-4600]()

### Instruction Translation

The backend translates SPIR-V operations to GLSL through the `emit_instruction()` method:

```mermaid
graph TD
    Instruction["SPIR-V Instruction"] --> Switch["Switch on Opcode"]
    Switch --> Arithmetic["OpFAdd, OpIMul, etc.<br/>emit_binary_op()"]
    Switch --> Memory["OpLoad, OpStore<br/>emit_load_store()"]
    Switch --> Control["OpBranch, OpReturn<br/>emit_control_flow()"]
    Switch --> Texture["OpImageSample<br/>emit_texture_op()"]
    Switch --> Builtin["OpExtInst<br/>emit_glsl_builtin()"]
    
    Arithmetic --> GLSLOp["GLSL Operators<br/>+, -, *, /"]
    Memory --> AccessChain["emit_access_chain()"]
    Control --> Blocks["Statement blocks"]
    Texture --> Sampling["texture(), texelFetch()"]
    Builtin --> Functions["sin(), cos(), etc."]
```

**Sources:** [spirv_glsl.cpp:5000-8000](), [spirv_glsl.cpp:8500-12000]()

## Integration with Other Backends

The GLSL backend provides the foundation for MSL and HLSL backends through inheritance and shared functionality.

### Shared Infrastructure

```mermaid
graph TD
    subgraph "CompilerGLSL Base"
        TypeSystem["type_to_glsl()<br/>Type conversion"]
        ExpressionGen["emit_expression()<br/>Expression generation"]
        AccessChains["emit_access_chain()<br/>Member access"]
        ControlFlow["emit_block_chain()<br/>Control flow"]
    end
    
    subgraph "MSL Override"
        MSLTypes["MSL-specific types<br/>Metal textures"]
        MSLBuiltins["MSL builtins<br/>[[position]]"]
        MSLResources["Argument buffers"]
    end
    
    subgraph "HLSL Override"
        HLSLTypes["HLSL types<br/>Texture2D, etc."]
        HLSLSemantics["HLSL semantics<br/>SV_Position"]
        HLSLRegisters["Register binding"]
    end
    
    TypeSystem --> MSLTypes
    TypeSystem --> HLSLTypes
    ExpressionGen --> MSLBuiltins
    ExpressionGen --> HLSLSemantics
    AccessChains --> MSLResources
    AccessChains --> HLSLRegisters
```

**Sources:** [spirv_msl.hpp:291](), [spirv_hlsl.hpp:27](), [spirv_glsl.hpp:75-76]()

### Backend Polymorphism

The inheritance model allows specialized backends to override specific functionality while reusing the core GLSL infrastructure:

| Method | GLSL Base | MSL Override | HLSL Override |
|--------|-----------|--------------|---------------|
| `type_to_glsl()` | GLSL types | Metal types | HLSL types |
| `emit_instruction()` | GLSL ops | Metal-specific | HLSL-specific |
| `emit_resources()` | OpenGL layout | Argument buffers | Register binding |
| `builtin_to_glsl()` | `gl_` prefix | `[[attribute]]` | Semantic suffix |

**Sources:** [spirv_glsl.cpp:1500-2000](), [spirv_msl.cpp:39-57](), [spirv_hlsl.cpp:399-526]()

---

# Page: Advanced Shader Features

# Advanced Shader Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk](reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp)
- [reference/shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp.vk](reference/shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp.vk)
- [reference/shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp.vk](reference/shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp.vk)
- [reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk](reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk)
- [reference/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk](reference/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp)
- [shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp](shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp)
- [shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp](shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp)
- [shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp](shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp)
- [shaders/comp/cooperative-matrix.vk.nocompat.comp](shaders/comp/cooperative-matrix.vk.nocompat.comp)

</details>



This document covers how SPIRV-Cross handles modern GPU shader features that go beyond basic graphics and compute operations. These features enable high-performance parallel computing, advanced data types, and hardware-specific optimizations across different target platforms.

For information about basic shader compilation and target language backends, see [Target Language Backends](#3). For compute-specific pipeline features, see [Compute Shader Features](#4.1).

## Subgroup Operations

Subgroup operations allow threads within a GPU's execution unit to communicate and coordinate efficiently. SPIRV-Cross translates SPIR-V subgroup instructions to platform-specific implementations, with particularly sophisticated support for Metal Shading Language through SIMD-group intrinsics.

### Translation Architecture

```mermaid
graph TB
    subgraph "SPIR-V Input"
        A["OpGroupNonUniformBroadcast"] 
        B["OpGroupNonUniformBallot"]
        C["OpGroupNonUniformShuffle"]
        D["OpGroupNonUniformArithmetic"]
    end
    
    subgraph "SPIRV-Cross Processing"
        E["CompilerMSL::emit_subgroup_op"]
        F["subgroup intrinsic mapping"]
        G["platform capability detection"]
    end
    
    subgraph "Metal Output"
        H["simd_broadcast"]
        I["simd_ballot"] 
        J["simd_shuffle"]
        K["simd_sum/simd_product"]
    end
    
    subgraph "Vulkan/GLSL Output"
        L["subgroupBroadcast"]
        M["subgroupBallot"]
        N["subgroupShuffle"] 
        O["subgroupAdd/subgroupMul"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> G
    
    G --> H
    G --> I
    G --> J
    G --> K
    
    G --> L
    G --> M
    G --> N
    G --> O
```

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:1-356](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:1-158]()

### Subgroup Basic Operations

Basic subgroup operations provide fundamental coordination primitives including barriers, election, and subgroup metadata access.

| SPIR-V Operation | Metal Translation | GLSL/Vulkan |
|------------------|------------------|--------------|
| `OpGroupNonUniformElect` | `simd_is_first()` | `subgroupElect()` |
| `OpControlBarrier` | `simdgroup_barrier()` | `subgroupBarrier()` |
| `gl_SubgroupSize` | `thread_execution_width` | `gl_SubgroupSize` |
| `gl_SubgroupInvocationID` | `thread_index_in_simdgroup` | `gl_SubgroupInvocationID` |

The Metal backend generates helper functions with template specializations to handle type conversions, particularly for boolean values that require casting to `ushort`.

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:267-273](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:26-36]()

### Subgroup Ballot Operations

Ballot operations enable bit-level voting and mask manipulation across subgroup threads.

```mermaid
graph LR
    subgraph "Ballot Operations Flow"
        A["spvSubgroupBallot"] --> B["simd_ballot"]
        B --> C["uint4 conversion"]
        C --> D["spvSubgroupBallotBitExtract"]
        D --> E["extract_bits"]
        
        F["spvSubgroupBallotFindLSB"] --> G["ctz + masking"]
        H["spvSubgroupBallotFindMSB"] --> I["clz + masking"]
    end
```

The Metal implementation includes sophisticated bit manipulation functions that handle subgroup sizes up to 128 lanes through `uint4` representation:

- `spvSubgroupBallotBitCount`: Population count with size masking
- `spvSubgroupBallotInclusiveBitCount`: Prefix population count
- `spvSubgroupBallotExclusiveBitCount`: Exclusive prefix population count

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:44-94](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:38-55]()

### Subgroup Shuffle Operations

Shuffle operations provide data exchange patterns between subgroup threads through various addressing modes.

| Operation Type | Metal Implementation | Description |
|----------------|---------------------|-------------|
| Direct shuffle | `simd_shuffle(value, lane)` | Read from specific lane |
| XOR shuffle | `simd_shuffle_xor(value, mask)` | XOR-based lane addressing |
| Up/Down shuffle | `simd_shuffle_up/down(value, delta)` | Relative lane addressing |
| Rotation | `simd_shuffle_rotate_down(value, delta)` | Circular data movement |

Template specializations handle boolean vectors by converting them to `ushort` vectors for Metal compatibility.

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:115-202](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:57-72]()

### Subgroup Arithmetic Operations

Arithmetic reductions perform parallel computations across subgroup threads with support for inclusive/exclusive scans and clustered operations.

```mermaid
graph TB
    subgraph "Reduction Types"
        A["simd_sum"] --> D["Parallel Addition"]
        B["simd_product"] --> D
        C["simd_min/simd_max"] --> D
    end
    
    subgraph "Scan Operations"
        E["simd_prefix_inclusive_sum"] --> F["Prefix Scan"]
        G["simd_prefix_exclusive_sum"] --> F
    end
    
    subgraph "Quad Operations"
        H["quad_sum"] --> I["4-thread Reduction"]
        J["quad_product"] --> I
    end
    
    D --> K["MSL Output"]
    F --> K
    I --> K
```

Metal provides native SIMD intrinsics for most arithmetic operations, while some operations like inclusive/exclusive min/max require fallback implementations on certain Metal versions.

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:309-342](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp:83-139]()

## Cooperative Matrices

Cooperative matrices enable efficient matrix operations distributed across multiple threads, particularly targeting tensor/ML workloads on modern GPUs.

### Matrix Type System

```mermaid
graph TD
    subgraph "Matrix Type Parameters"
        A["ElementType"] --> E["coopmat definition"]
        B["Scope"] --> E
        C["Rows/Columns"] --> E  
        D["MatrixUse"] --> E
    end
    
    subgraph "Matrix Uses"
        F["gl_MatrixUseA"] --> G["Input Matrix A"]
        H["gl_MatrixUseB"] --> I["Input Matrix B"] 
        J["gl_MatrixUseAccumulator"] --> K["Result Matrix C"]
    end
    
    subgraph "Element Types"
        L["float/float16_t"] --> M["Floating Point"]
        N["int/uint"] --> O["Integer Types"]
        P["int16_t/uint16_t"] --> Q["16-bit Types"]
        R["bfloat16_t"] --> S["BFloat16"]
    end
    
    E --> F
    E --> H  
    E --> J
    E --> L
    E --> N
    E --> P
    E --> R
```

Sources: [shaders/comp/cooperative-matrix.vk.nocompat.comp:20-26](), [reference/shaders-msl-no-opt/comp/cooperative-matrix.vk.nocompat.comp.vk:16-24]()

### Matrix Operations

Cooperative matrices support a comprehensive set of operations including loading, storing, arithmetic, and matrix multiplication.

| Operation Category | Functions | Description |
|-------------------|-----------|-------------|
| Memory Operations | `coopMatLoad`, `coopMatStore` | Transfer between memory and matrix |
| Arithmetic | `+`, `-`, `*`, `/` | Element-wise operations |
| Matrix Multiply | `coopMatMulAdd` | Fused multiply-add: C = A*B + C |
| Element Access | `matrix[index]`, `matrix.length()` | Individual element manipulation |
| Construction | `coopmat<type>(scalar)` | Matrix initialization |

The matrix multiply operation supports operand flags for saturation and other matrix-specific behaviors:

```glsl
C = coopMatMulAdd(A, B, C, gl_MatrixOperandsSaturatingAccumulation);
```

Sources: [shaders/comp/cooperative-matrix.vk.nocompat.comp:78-102](), [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:139-163]()

### Memory Layout Support

Cooperative matrices support multiple memory layouts to accommodate different data organization patterns:

- `gl_CooperativeMatrixLayoutColumnMajor`: Column-major memory layout
- `gl_CooperativeMatrixLayoutRowMajor`: Row-major memory layout  
- Configurable layout through specialization constants

The stride parameter in `coopMatLoad`/`coopMatStore` operations allows for non-contiguous memory access patterns, enabling submatrix operations and padding handling.

Sources: [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:38-42](), [shaders/comp/cooperative-matrix.vk.nocompat.comp:165-171]()

## Advanced Data Types

SPIRV-Cross supports modern shader data types that enable specialized computational workloads and improved precision/performance trade-offs.

### BFloat16 Support

BFloat16 (Brain Floating Point) provides a 16-bit floating-point format optimized for machine learning workloads with the same exponent range as float32 but reduced mantissa precision.

```mermaid
graph LR
    subgraph "BFloat16 Operations"
        A["bf16vec4 data"] --> B["dot product"]
        B --> C["bfloat16_t result"]
        C --> D["type conversions"]
        
        E["bfloat16BitsToIntEXT"] --> F["bit manipulation"]
        G["intBitsToBFloat16EXT"] --> F
    end
    
    subgraph "Conversion Targets"  
        H["float (f32)"]
        I["double (f64)"]
        J["float16_t (f16)"]
    end
    
    D --> H
    D --> I
    D --> J
```

BFloat16 includes specialized intrinsics for bit manipulation and type conversion, allowing efficient data interchange between different precision domains.

Sources: [shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp:19-37](), [reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk:28-42]()

## Platform-Specific Feature Adaptations

SPIRV-Cross adapts advanced shader features to platform capabilities, with particularly sophisticated handling for Apple's Metal ecosystem.

### Metal Platform Variations

```mermaid
graph TB
    subgraph "Metal Platform Detection"
        A["MSL 2.1+"] --> B["Full SIMD support"]
        C["MSL 2.2 iOS"] --> D["Quad-group fallback"]
        E["MSL 2.3 iOS"] --> F["SIMD with limitations"]
    end
    
    subgraph "Feature Mapping"
        G["simdgroups_per_threadgroup"] --> H["Full subgroup"]
        I["quadgroups_per_threadgroup"] --> J["Quad-only subgroup"] 
        K["thread_execution_width"] --> L["Subgroup size"]
    end
    
    B --> G
    D --> I
    F --> G
    
    G --> M["Desktop Metal"]
    I --> N["iOS Metal (older)"]
    K --> O["Universal"]
```

The Metal backend automatically selects appropriate intrinsics based on platform capabilities:
- Full SIMD-group support on macOS and newer iOS versions
- Quad-group fallback for older iOS devices
- Fixed subgroup sizes where hardware guarantees are available

Sources: [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp:251-311](), [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp:256-351]()

### Cross-Platform Compatibility

SPIRV-Cross ensures feature compatibility through capability detection and graceful degradation:

- Unsupported subgroup operations generate compilation warnings or alternative implementations
- Cooperative matrices require explicit capability checking in target environments  
- Advanced data types fall back to compatible formats when native support is unavailable

The compiler backends maintain feature matrices to validate operation support and select optimal translation strategies for each target platform.

Sources: [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp:101-124](), [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:1-14]()

---

# Page: Compute Shader Features

# Compute Shader Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk](reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp)
- [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp](reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp)
- [reference/shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp.vk](reference/shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp.vk)
- [reference/shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp.vk](reference/shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp.vk)
- [reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk](reference/shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp.vk)
- [reference/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk](reference/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.ios.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp)
- [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp](shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl23.ios.simd.comp)
- [shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp](shaders-no-opt/asm/comp/cooperative-matrix-insert-extract.vk.nocompat.asm.comp)
- [shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp](shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp)
- [shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp](shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp)
- [shaders/comp/cooperative-matrix.vk.nocompat.comp](shaders/comp/cooperative-matrix.vk.nocompat.comp)

</details>



This document covers SPIRV-Cross's support for modern compute shader features, including subgroup operations and cooperative matrices. These features enable efficient parallel computation by providing primitives for communication and coordination between threads within execution groups.

For general compute pipeline architecture, see [Core Architecture](#2). For target-specific shader generation, see [Target Language Backends](#3).

## Subgroup Operations

Subgroup operations allow threads within a subgroup (also called a wavefront or warp) to communicate and perform collective operations efficiently. SPIRV-Cross supports the full range of Vulkan subgroup extensions.

### Operation Categories

```mermaid
graph TD
    subgraph "Subgroup Extensions"
        A["GL_KHR_shader_subgroup_basic"]
        B["GL_KHR_shader_subgroup_ballot"] 
        C["GL_KHR_shader_subgroup_vote"]
        D["GL_KHR_shader_subgroup_shuffle"]
        E["GL_KHR_shader_subgroup_arithmetic"]
        F["GL_KHR_shader_subgroup_clustered"]
        G["GL_KHR_shader_subgroup_quad"]
    end
    
    subgraph "Core Operations"
        H["subgroupBarrier()"]
        I["subgroupElect()"]
        J["gl_SubgroupSize"]
        K["gl_SubgroupInvocationID"]
    end
    
    subgraph "Ballot Operations"
        L["subgroupBallot()"]
        M["subgroupBroadcast()"]
        N["subgroupBallotBitCount()"]
        O["gl_SubgroupEqMask"]
    end
    
    subgraph "Arithmetic Operations" 
        P["subgroupAdd()"]
        Q["subgroupMul()"]
        R["subgroupMin/Max()"]
        S["subgroupAnd/Or/Xor()"]
    end
    
    A --> H
    A --> I
    A --> J
    A --> K
    B --> L
    B --> M
    B --> N
    B --> O
    C --> T["subgroupAll()"]
    C --> U["subgroupAny()"]
    E --> P
    E --> Q
    E --> R
    E --> S
```

**Sources:** [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:1-157](), [shaders-no-opt/comp/subgroups.nocompat.invalid.vk.comp:1-137]()

### Metal Shading Language Translation

SPIRV-Cross translates subgroup operations to Metal's SIMD-group functions, with different implementations based on the target Metal version and hardware capabilities:

```mermaid
graph LR
    subgraph "GLSL Subgroup"
        A["subgroupBroadcast()"]
        B["subgroupShuffle()"] 
        C["subgroupBallot()"]
        D["subgroupAdd()"]
    end
    
    subgraph "MSL 2.1+ (SIMD)"
        E["simd_broadcast()"]
        F["simd_shuffle()"]
        G["simd_ballot()"]
        H["simd_sum()"]
    end
    
    subgraph "MSL 2.2 iOS (Quad)"
        I["quad_broadcast()"]
        J["quad_shuffle()"]
        K["quad_ballot()"]
        L["quad_sum()"]
    end
    
    A --> E
    A --> I
    B --> F  
    B --> J
    C --> G
    C --> K
    D --> H
    D --> L
```

**Sources:** [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:8-356](), [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl22.ios.comp:8-313]()

### Implementation Details

The MSL backend generates helper functions to handle type conversions and platform differences:

| Operation | MSL 2.1+ Function | MSL 2.2 iOS Function | Notes |
|-----------|-------------------|----------------------|-------|
| Broadcast | `spvSubgroupBroadcast()` | `spvSubgroupBroadcast()` | Bool handling via ushort conversion |
| Ballot | `spvSubgroupBallot()` | `spvSubgroupBallot()` | Returns uint4, maps to 64-bit vote |
| Shuffle | `spvSubgroupShuffle()` | `spvSubgroupShuffle()` | Template specializations for bool types |
| Arithmetic | `simd_sum()` | `quad_sum()` | Direct mapping for most types |

**Sources:** [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:8-25](), [reference/shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:44-52]()

## Cooperative Matrices

Cooperative matrices provide hardware-accelerated matrix operations for compute shaders, enabling efficient implementation of machine learning and linear algebra workloads.

### Matrix Type System

```mermaid
graph TD
    subgraph "Matrix Declaration"
        A["coopmat<Type, Scope, Rows, Cols, Use>"]
    end
    
    subgraph "Type Parameters"
        B["float, float16_t, int, uint"]
        C["gl_ScopeSubgroup, gl_ScopeWorkgroup"] 
        D["16, 32, 64 (spec constants)"]
        E["gl_MatrixUseA, gl_MatrixUseB, gl_MatrixUseAccumulator"]
    end
    
    subgraph "Core Operations"
        F["coopMatLoad()"]
        G["coopMatStore()"]
        H["coopMatMulAdd()"]
        I["matrix.length()"]
        J["matrix[index]"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
```

**Sources:** [shaders/comp/cooperative-matrix.vk.nocompat.comp:20-26](), [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:20-21]()

### Memory Layout Support

SPIRV-Cross handles different matrix memory layouts and storage types:

| Layout | Constant | Usage |
|--------|----------|-------|
| Row Major | `gl_CooperativeMatrixLayoutRowMajor` | Default for B matrices |
| Column Major | `gl_CooperativeMatrixLayoutColumnMajor` | Default for A matrices |
| Implementation Defined | `Layout` spec constant | Configurable at compile time |

**Sources:** [shaders/comp/cooperative-matrix.vk.nocompat.comp:25](), [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:38-42]()

### Element Access and Manipulation

Cooperative matrices support element-wise operations and indexing:

```mermaid
graph LR
    subgraph "Element Operations"
        A["matrix[i] = value"]
        B["value = matrix[i]"] 
        C["matrix.length()"]
    end
    
    subgraph "Arithmetic Operations"
        D["matrix + matrix"]
        E["matrix * scalar"]
        F["matrix / matrix"]
    end
    
    subgraph "Matrix Operations"
        G["coopMatMulAdd(A, B, C)"]
        H["coopMatMulAdd(A, B, C, flags)"]
    end
    
    A --> I["Individual element modification"]
    B --> J["Element extraction for computation"]
    C --> K["Dynamic loop bounds"]
    G --> L["Basic matrix multiply-accumulate"]
    H --> M["With saturation/precision flags"]
```

**Sources:** [shaders/comp/cooperative-matrix.vk.nocompat.comp:152-153](), [reference/opt/shaders/comp/cooperative-matrix.vk.nocompat.comp.vk:115-122]()

## Data Type Support

### Precision Variants

SPIRV-Cross supports multiple data types for both subgroup operations and cooperative matrices:

| Category | Types | Extensions Required |
|----------|-------|-------------------|
| Float | `float`, `float16_t`, `bfloat16_t` | `GL_EXT_shader_explicit_arithmetic_types_float16`, `GL_EXT_bfloat16` |
| Integer | `int`, `int16_t`, `uint`, `uint16_t` | `GL_EXT_shader_explicit_arithmetic_types_int16` |
| Boolean | `bool`, `bvec2`, `bvec3`, `bvec4` | Core language |

**Sources:** [shaders/comp/cooperative-matrix.vk.nocompat.comp:2-6](), [shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp:2-4]()

### Type Conversion Support

The system handles conversions between matrix types and provides bitwise reinterpretation functions:

```mermaid
graph TD
    subgraph "Matrix Conversions"
        A["coopmat<float> to coopmat<int>"]
        B["coopmat<uint> to coopmat<int>"]
        C["Scalar constructor coopmat<type>(value)"]
    end
    
    subgraph "BFloat16 Operations"
        D["bfloat16BitsToIntEXT()"]
        E["intBitsToBFloat16EXT()"]
        F["float to bfloat16_t conversion"]
    end
    
    A --> G["Explicit type casting"]
    B --> G
    C --> H["Uniform initialization"]
    D --> I["Bitwise reinterpretation"] 
    E --> I
    F --> J["Precision conversion"]
```

**Sources:** [shaders/comp/cooperative-matrix.vk.nocompat.comp:118-124](), [shaders-no-opt/vulkan/comp/bfloat16.vk.nocompat.comp:33-36]()

## Platform-Specific Considerations

### Metal Limitations

Some subgroup operations have limited support on iOS Metal:

- Subgroup size is fixed to 32 on macOS, 4 on iOS (quad-based)
- Inclusive/exclusive min/max operations are unsupported
- Ballot operations return truncated results on systems with >64 lanes

**Sources:** [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.fixed-subgroup.comp:101-124]()

### Vulkan Extensions

The implementation requires specific Vulkan extensions:

- `GL_KHR_cooperative_matrix` for matrix operations
- `GL_KHR_memory_scope_semantics` for scope semantics
- Various `GL_KHR_shader_subgroup_*` extensions for subgroup features

**Sources:** [shaders/comp/cooperative-matrix.vk.nocompat.comp:1-6](), [shaders-msl-no-opt/comp/subgroups.nocompat.invalid.vk.msl21.comp:1-10]()

---

# Page: Graphics Pipeline Features

# Graphics Pipeline Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders-msl/asm/tese/unnamed-builtin-array.asm.tese](reference/opt/shaders-msl/asm/tese/unnamed-builtin-array.asm.tese)
- [reference/opt/shaders-msl/mesh/mesh-shader-basic-lines.msl3.spv14.vk.nocompat.mesh](reference/opt/shaders-msl/mesh/mesh-shader-basic-lines.msl3.spv14.vk.nocompat.mesh)
- [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh](reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh)
- [reference/opt/shaders-msl/mesh/mesh-shader-flat-varying.msl3.spv14.vk.nocompat.mesh](reference/opt/shaders-msl/mesh/mesh-shader-flat-varying.msl3.spv14.vk.nocompat.mesh)
- [reference/opt/shaders-msl/task/task-basic.msl3.spv14.vk.nocompat.task](reference/opt/shaders-msl/task/task-basic.msl3.spv14.vk.nocompat.task)
- [reference/opt/shaders-msl/task/task-func.msl3.spv14.vk.nocompat.task](reference/opt/shaders-msl/task/task-func.msl3.spv14.vk.nocompat.task)
- [reference/opt/shaders-msl/tese/input-array.tese](reference/opt/shaders-msl/tese/input-array.tese)
- [reference/opt/shaders-msl/tese/quad.domain.tese](reference/opt/shaders-msl/tese/quad.domain.tese)
- [reference/opt/shaders-msl/tese/quad.tese](reference/opt/shaders-msl/tese/quad.tese)
- [reference/opt/shaders-msl/tese/water_tess.tese](reference/opt/shaders-msl/tese/water_tess.tese)
- [reference/shaders-msl-no-opt/tese/builtin-input-automatic-attribute-assignment.tese](reference/shaders-msl-no-opt/tese/builtin-input-automatic-attribute-assignment.tese)
- [reference/shaders-msl/asm/tese/unnamed-builtin-array.asm.tese](reference/shaders-msl/asm/tese/unnamed-builtin-array.asm.tese)
- [reference/shaders-msl/mesh/mesh-shader-basic-lines.msl3.spv14.vk.nocompat.mesh](reference/shaders-msl/mesh/mesh-shader-basic-lines.msl3.spv14.vk.nocompat.mesh)
- [reference/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh](reference/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh)
- [reference/shaders-msl/mesh/mesh-shader-flat-varying.msl3.spv14.vk.nocompat.mesh](reference/shaders-msl/mesh/mesh-shader-flat-varying.msl3.spv14.vk.nocompat.mesh)
- [reference/shaders-msl/task/task-basic.msl3.spv14.vk.nocompat.task](reference/shaders-msl/task/task-basic.msl3.spv14.vk.nocompat.task)
- [reference/shaders-msl/task/task-func.msl3.spv14.vk.nocompat.task](reference/shaders-msl/task/task-func.msl3.spv14.vk.nocompat.task)
- [reference/shaders-msl/tese/input-array.tese](reference/shaders-msl/tese/input-array.tese)
- [reference/shaders-msl/tese/quad.domain.tese](reference/shaders-msl/tese/quad.domain.tese)
- [reference/shaders-msl/tese/quad.tese](reference/shaders-msl/tese/quad.tese)
- [reference/shaders-msl/tese/water_tess.tese](reference/shaders-msl/tese/water_tess.tese)
- [shaders-msl-no-opt/tese/builtin-input-automatic-attribute-assignment.tese](shaders-msl-no-opt/tese/builtin-input-automatic-attribute-assignment.tese)
- [shaders-msl/mesh/mesh-shader-basic-lines.msl3.spv14.vk.nocompat.mesh](shaders-msl/mesh/mesh-shader-basic-lines.msl3.spv14.vk.nocompat.mesh)
- [shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh](shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh)
- [shaders-msl/mesh/mesh-shader-flat-varying.msl3.spv14.vk.nocompat.mesh](shaders-msl/mesh/mesh-shader-flat-varying.msl3.spv14.vk.nocompat.mesh)

</details>



This document covers SPIRV-Cross's support for modern graphics pipeline features including mesh shaders, tessellation shaders, and task shaders. These features represent the latest GPU capabilities that extend beyond the traditional vertex-fragment pipeline, enabling more flexible geometry processing and GPU-driven rendering workflows.

For information about compute shader features like subgroup operations, see [Compute Shader Features](#4.1). For texture and sampling operations, see [Texture Operations](#4.3).

## Overview

SPIRV-Cross provides comprehensive translation support for modern graphics pipeline stages that were introduced in recent graphics APIs. These features enable GPU-driven rendering, programmable primitive generation, and advanced tessellation techniques across different target platforms.

```mermaid
graph TB
    subgraph "Modern Graphics Pipeline"
        A[TaskShader] --> B[MeshShader]
        B --> C[FragmentShader]
        D[VertexShader] --> E[TessellationControl]
        E --> F[TessellationEvaluation]
        F --> G[GeometryShader]
        G --> C
    end
    
    subgraph "SPIRV-Cross Translation"
        H[SPIR-V Input]
        I[CompilerMSL]
        J[CompilerHLSL]
        K[CompilerGLSL]
        
        H --> I
        H --> J
        H --> K
    end
    
    subgraph "Target Outputs"
        L["MSL [[object]] Task"]
        M["MSL [[mesh]] Mesh"]
        N["MSL [[patch]] Tessellation"]
        O["HLSL [outputtopology] Mesh"]
        P["GLSL layout(triangles) Mesh"]
    end
    
    I --> L
    I --> M
    I --> N
    J --> O
    K --> P
```

**Sources:** [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh:1-200](), [reference/opt/shaders-msl/task/task-basic.msl3.spv14.vk.nocompat.task:1-25](), [reference/opt/shaders-msl/tese/quad.domain.tese:1-75]()

## Mesh Shaders

Mesh shaders represent a fundamental shift from the traditional vertex processing pipeline, allowing programmable primitive generation with flexible vertex and primitive counts determined at runtime.

### Mesh Shader Translation Architecture

```mermaid
graph LR
    subgraph "SPIR-V Mesh Shader"
        A["SetMeshOutputsEXT()"]
        B["gl_MeshVerticesEXT[]"]
        C["gl_PrimitiveTriangleIndicesEXT[]"]
        D["gl_MeshPrimitivesEXT[]"]
    end
    
    subgraph "MSL Translation"
        E["spvSetMeshOutputsEXT()"]
        F["spvMesh_t"]
        G["spvPerVertex"]
        H["spvPerPrimitive"]
        I["mesh<> template"]
    end
    
    subgraph "Generated Structures"
        J["gl_MeshPerVertexEXT"]
        K["gl_MeshPerPrimitiveEXT"]
        L["spvUnsafeArray<>"]
    end
    
    A --> E
    B --> G
    C --> I
    D --> H
    
    E --> J
    F --> K
    G --> L
```

The mesh shader implementation in SPIRV-Cross involves several key translation steps:

#### Output Size Management

SPIRV-Cross generates the `spvSetMeshOutputsEXT` function to handle dynamic vertex and primitive count specification:

```cpp
void spvSetMeshOutputsEXT(uint gl_LocalInvocationIndex, threadgroup uint2& spvMeshSizes, uint vertexCount, uint primitiveCount)
{
    if (gl_LocalInvocationIndex == 0)
    {
        spvMeshSizes.x = vertexCount;
        spvMeshSizes.y = primitiveCount;
    }
}
```

This translates the SPIR-V `SetMeshOutputsEXT` instruction to Metal's mesh shader output specification system.

#### Primitive Topology Support

SPIRV-Cross supports multiple primitive topologies with specialized handling:

| Topology | MSL Declaration | Index Pattern |
|----------|-----------------|---------------|
| Triangles | `topology::triangle` | `uvec3(0, 1, 2) + offset` |
| Lines | `topology::line` | `uvec2(0, 1) + offset` |
| Points | `topology::point` | Single vertex per primitive |

#### Per-Vertex and Per-Primitive Data

The translation creates separate structures for vertex and primitive data:

- `gl_MeshPerVertexEXT` - Contains built-in vertex outputs like `gl_Position`
- `gl_MeshPerPrimitiveEXT` - Contains built-in primitive outputs like `gl_PrimitiveID`
- `spvPerVertex` - Final vertex structure for Metal mesh object
- `spvPerPrimitive` - Final primitive structure for Metal mesh object

**Sources:** [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh:56-63](), [reference/opt/shaders-msl/mesh/mesh-shader-basic-lines.msl3.spv14.vk.nocompat.mesh:56-63](), [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh:123-124]()

### Task-Mesh Communication

Task shaders dispatch work to mesh shaders using payload structures that SPIRV-Cross translates with Metal's `object_data` storage class:

```mermaid
graph TB
    subgraph "Task Shader"
        A["taskPayloadSharedEXT TaskPayload"]
        B["EmitMeshTasksEXT()"]
    end
    
    subgraph "Mesh Shader"  
        C["const object_data TaskPayload& payload"]
        D["payload.a, payload.b, payload.c"]
    end
    
    subgraph "MSL Translation"
        E["[[object]] task function"]
        F["mesh_grid_properties spvMgp"]
        G["[[mesh]] mesh function"]
        H["[[payload]] attribute"]
    end
    
    A --> C
    B --> F
    C --> D
    E --> G
    F --> H
```

The `TaskPayload` structure maintains its layout across the task-mesh boundary, with SPIRV-Cross ensuring proper Metal attribute decoration.

**Sources:** [reference/opt/shaders-msl/task/task-basic.msl3.spv14.vk.nocompat.task:6-11](), [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh:84-89](), [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh:152]()

## Tessellation Shaders

Tessellation evaluation shaders (TESE) process tessellated patches to generate final vertex positions. SPIRV-Cross handles the complex translation of tessellation built-ins and patch data structures.

### Tessellation Control Flow

```mermaid
graph TD
    subgraph "SPIR-V Tessellation"
        A["gl_TessLevelOuter[]"]
        B["gl_TessLevelInner[]"] 
        C["gl_TessCoord"]
        D["gl_in[] patch data"]
    end
    
    subgraph "MSL Translation"
        E["main0_patchIn"]
        F["spvUnsafeArray<float, 4>"]
        G["spvUnsafeArray<float, 2>"]
        H["float3 gl_TessCoord"]
        I["patch_control_point<T>"]
    end
    
    subgraph "Metal Attributes"
        J["[[attribute(0)]] gl_TessLevelOuter"]
        K["[[attribute(1)]] gl_TessLevelInner"]
        L["[[position_in_patch]] gl_TessCoordIn"]
        M["[[patch(quad, 0)]] vertex"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    
    F --> J
    G --> K
    H --> L
    E --> M
```

### Built-in Tessellation Arrays

SPIRV-Cross translates SPIR-V tessellation level arrays to Metal's attribute-based input system:

```cpp
struct main0_patchIn
{
    float4 gl_TessLevelOuter [[attribute(0)]];
    float2 gl_TessLevelInner [[attribute(1)]];
};
```

The translation creates local `spvUnsafeArray` copies to maintain SPIR-V semantics:

```cpp
spvUnsafeArray<float, 2> gl_TessLevelInner = {};
spvUnsafeArray<float, 4> gl_TessLevelOuter = {};
gl_TessLevelInner[0] = patchIn.gl_TessLevelInner[0];
gl_TessLevelInner[1] = patchIn.gl_TessLevelInner[1];
// ... copying continues for all elements
```

### Tessellation Coordinate Handling

The `gl_TessCoord` built-in requires special handling as Metal provides only 2D coordinates but SPIR-V expects 3D:

```cpp
float3 gl_TessCoord = float3(gl_TessCoordIn.x, gl_TessCoordIn.y, 0.0);
```

Some implementations also apply coordinate transformations for compatibility:

```cpp
gl_TessCoord.y = 1.0 - gl_TessCoord.y;  // Y-axis flip for domain compatibility
```

**Sources:** [reference/opt/shaders-msl/tese/quad.domain.tese:52-56](), [reference/opt/shaders-msl/tese/quad.domain.tese:61-68](), [reference/opt/shaders-msl/tese/quad.domain.tese:69-71]()

### Advanced Tessellation Features

SPIRV-Cross supports complex tessellation scenarios including:

#### Multi-Level Tessellation
Water tessellation demonstrates level-of-detail (LOD) computation within tessellation shaders:

```cpp
static inline float2 lod_factor(thread const float2& tess_coord, thread float4& vPatchLods)
{
    float2 x = mix(vPatchLods.yx, vPatchLods.zw, float2(tess_coord.x));
    float level0 = mix(x.x, x.y, tess_coord.y);
    float floor_level = floor(level0);
    float fract_level = level0 - floor_level;
    return float2(floor_level, fract_level);
}
```

#### Height Displacement Sampling
Complex tessellation shaders can perform texture sampling with LOD:

```cpp
static inline float3 sample_height_displacement(thread const float2& uv, thread const float2& off, thread const float2& lod, texture2d<float> uHeightmapDisplacement, sampler uHeightmapDisplacementSmplr)
{
    return mix(uHeightmapDisplacement.sample(uHeightmapDisplacementSmplr, (uv + (off * 0.5)), level(lod.x)).xyz, 
               uHeightmapDisplacement.sample(uHeightmapDisplacementSmplr, (uv + (off * 1.0)), level(lod.x + 1.0)).xyz, 
               float3(lod.y));
}
```

**Sources:** [reference/shaders-msl/tese/water_tess.tese:37-44](), [reference/shaders-msl/tese/water_tess.tese:47-51]()

## Task Shaders

Task shaders enable GPU-driven rendering by allowing compute-like work dispatching that controls mesh shader invocation. SPIRV-Cross translates these to Metal's object shaders.

### Task Shader Architecture

```mermaid
graph LR
    subgraph "SPIR-V Task Shader"
        A["EmitMeshTasksEXT(x, y, z)"]
        B["taskPayloadSharedEXT"]
        C["gl_WorkGroupSize"]
    end
    
    subgraph "Metal Object Shader"
        D["mesh_grid_properties spvMgp"]
        E["set_threadgroups_per_grid()"]
        F["object_data TaskPayload&"]
        G["[[object]] attribute"]
    end
    
    subgraph "Generated Functions"
        H["threadgroup_barrier()"]
        I["[[payload]] parameter"]
    end
    
    A --> E
    B --> F
    C --> D
    
    E --> H
    F --> I
    G --> H
```

### Work Dispatch Translation

SPIRV-Cross translates `EmitMeshTasksEXT` calls to Metal's mesh grid properties:

```cpp
[[object]] void main0(mesh_grid_properties spvMgp, object_data TaskPayload& payload [[payload]])
{
    payload.a = 1.2000000476837158203125;
    payload.b = 2.2999999523162841796875;
    payload.c = 3;
    spvMgp.set_threadgroups_per_grid(uint3(1u, 2u, 3u));
    return;
}
```

The `mesh_grid_properties` parameter provides the interface for dispatching mesh shader threadgroups.

### Payload Data Management

Task shaders communicate with mesh shaders through payload structures that maintain their layout:

| SPIR-V Construct | Metal Translation | Purpose |
|------------------|-------------------|---------|
| `taskPayloadSharedEXT` | `object_data TaskPayload&` | Data passing |
| `[[payload]]` | `[[payload]]` attribute | Parameter decoration |
| Payload access | Direct member access | Data retrieval |

### Synchronization Handling

SPIRV-Cross inserts appropriate synchronization barriers when needed:

```cpp
static inline void foo(object_data TaskPayload& payload)
{
    payload.a = 1.2000000476837158203125;
    payload.b = 2.2999999523162841796875;
    payload.c = 3;
}

[[object]] void main0(mesh_grid_properties spvMgp, object_data TaskPayload& payload [[payload]])
{
    foo(payload);
    threadgroup_barrier(mem_flags::mem_threadgroup);  // Inserted barrier
    spvMgp.set_threadgroups_per_grid(uint3(1u, 2u, 3u));
}
```

**Sources:** [reference/opt/shaders-msl/task/task-basic.msl3.spv14.vk.nocompat.task:15-22](), [reference/shaders-msl/task/task-func.msl3.spv14.vk.nocompat.task:17-30](), [reference/shaders-msl/task/task-func.msl3.spv14.vk.nocompat.task:32-37]()

## Cross-Platform Considerations

### Platform Feature Matrix

| Feature | Metal (MSL) | DirectX (HLSL) | Vulkan (GLSL) |
|---------|-------------|----------------|---------------|
| Mesh Shaders | `[[mesh]]` attribute | `[outputtopology]` | `layout(triangles)` |
| Task Shaders | `[[object]]` attribute | Amplification shaders | Task shaders |
| Tessellation | `[[patch]]` attribute | Hull/Domain shaders | Control/Evaluation |

### Metal-Specific Features

SPIRV-Cross generates Metal-specific constructs that have no direct SPIR-V equivalent:

#### Unsafe Array Template
```cpp
template<typename T, size_t Num>
struct spvUnsafeArray
{
    T elements[Num ? Num : 1];
    // ... accessor methods for different address spaces
};
```

#### Mesh Type Declaration
```cpp
using spvMesh_t = mesh<spvPerVertex, spvPerPrimitive, 24, 22, topology::triangle>;
```

#### Threadgroup Memory Management
```cpp
threadgroup uint2 spvMeshSizes;
threadgroup spvUnsafeArray<gl_MeshPerVertexEXT, 24> gl_MeshVerticesEXT;
```

### Compatibility Handling

SPIRV-Cross includes compatibility mechanisms for features not directly supported:

- **Cull Distance**: Translated to user attributes when not natively supported
- **Primitive Shading Rate**: Conditionally compiled based on Metal version
- **Multiple Clip Planes**: Handled through array indexing and user attributes

**Sources:** [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh:9-54](), [reference/opt/shaders-msl/mesh/mesh-shader-basic-triangle.msl3.spv14.vk.nocompat.mesh:101-123]()

---

# Page: Texture Operations

# Texture Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders-hlsl/frag/sample-cmp-level-zero.frag](reference/opt/shaders-hlsl/frag/sample-cmp-level-zero.frag)
- [reference/opt/shaders-hlsl/frag/tex-sampling.frag](reference/opt/shaders-hlsl/frag/tex-sampling.frag)
- [reference/opt/shaders-hlsl/frag/texture-proj-shadow.frag](reference/opt/shaders-hlsl/frag/texture-proj-shadow.frag)
- [reference/opt/shaders-msl/comp/force-recompile-hooks.swizzle.comp](reference/opt/shaders-msl/comp/force-recompile-hooks.swizzle.comp)
- [reference/opt/shaders-msl/frag/gather-compare-const-offsets.frag](reference/opt/shaders-msl/frag/gather-compare-const-offsets.frag)
- [reference/opt/shaders-msl/frag/gather-const-offsets.frag](reference/opt/shaders-msl/frag/gather-const-offsets.frag)
- [reference/opt/shaders-msl/frag/swizzle.frag](reference/opt/shaders-msl/frag/swizzle.frag)
- [reference/opt/shaders-msl/frag/texture-proj-shadow.frag](reference/opt/shaders-msl/frag/texture-proj-shadow.frag)
- [reference/opt/shaders/frag/swizzle.frag](reference/opt/shaders/frag/swizzle.frag)
- [reference/shaders-hlsl/frag/sample-cmp-level-zero.frag](reference/shaders-hlsl/frag/sample-cmp-level-zero.frag)
- [reference/shaders-hlsl/frag/tex-sampling.frag](reference/shaders-hlsl/frag/tex-sampling.frag)
- [reference/shaders-hlsl/frag/texture-proj-shadow.frag](reference/shaders-hlsl/frag/texture-proj-shadow.frag)
- [reference/shaders-msl-no-opt/asm/frag/texture-access.swizzle.asm.frag](reference/shaders-msl-no-opt/asm/frag/texture-access.swizzle.asm.frag)
- [reference/shaders-msl-no-opt/frag/texture-access-int.swizzle.frag](reference/shaders-msl-no-opt/frag/texture-access-int.swizzle.frag)
- [reference/shaders-msl-no-opt/frag/texture-access-leaf.swizzle.frag](reference/shaders-msl-no-opt/frag/texture-access-leaf.swizzle.frag)
- [reference/shaders-msl-no-opt/frag/texture-access-uint.swizzle.frag](reference/shaders-msl-no-opt/frag/texture-access-uint.swizzle.frag)
- [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag](reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag)
- [reference/shaders-msl-no-opt/vulkan/frag/texture-access-function.swizzle.vk.frag](reference/shaders-msl-no-opt/vulkan/frag/texture-access-function.swizzle.vk.frag)
- [reference/shaders-msl/comp/force-recompile-hooks.swizzle.comp](reference/shaders-msl/comp/force-recompile-hooks.swizzle.comp)
- [reference/shaders-msl/frag/gather-compare-const-offsets.frag](reference/shaders-msl/frag/gather-compare-const-offsets.frag)
- [reference/shaders-msl/frag/gather-const-offsets.frag](reference/shaders-msl/frag/gather-const-offsets.frag)
- [reference/shaders-msl/frag/texture-proj-shadow.frag](reference/shaders-msl/frag/texture-proj-shadow.frag)
- [reference/shaders/desktop-only/frag/texture-proj-shadow.desktop.frag](reference/shaders/desktop-only/frag/texture-proj-shadow.desktop.frag)
- [shaders-hlsl/frag/sample-cmp-level-zero.frag](shaders-hlsl/frag/sample-cmp-level-zero.frag)
- [shaders-hlsl/frag/tex-sampling.frag](shaders-hlsl/frag/tex-sampling.frag)
- [shaders-hlsl/frag/texture-proj-shadow.frag](shaders-hlsl/frag/texture-proj-shadow.frag)
- [shaders-msl/frag/texture-proj-shadow.frag](shaders-msl/frag/texture-proj-shadow.frag)
- [shaders/desktop-only/frag/texture-proj-shadow.desktop.frag](shaders/desktop-only/frag/texture-proj-shadow.desktop.frag)

</details>



This document covers how SPIRV-Cross handles texture sampling, swizzling, and advanced texture operations across different target platforms. SPIRV-Cross translates SPIR-V texture instructions into platform-specific texture operations for Metal, HLSL, and GLSL, managing differences in texture coordinate systems, swizzling behaviors, and sampling semantics.

For information about buffer and memory layout operations, see [Memory Layout and Data Structures](#4.4). For compute-specific texture operations, see [Compute Shader Features](#4.1).

## Texture Type Support

SPIRV-Cross supports a comprehensive range of texture types across all target platforms, mapping SPIR-V texture declarations to appropriate platform-specific types.

```mermaid
graph TB
    subgraph "SPIR-V Texture Types"
        A["OpTypeImage 1D"] 
        B["OpTypeImage 2D"]
        C["OpTypeImage 3D"] 
        D["OpTypeImage Cube"]
        E["OpTypeImage 1DArray"]
        F["OpTypeImage 2DArray"]
        G["OpTypeImage CubeArray"]
        H["OpTypeImage Buffer"]
    end
    
    subgraph "MSL Translation"
        I["texture1d<T>"]
        J["texture2d<T>"]
        K["texture3d<T>"]
        L["texturecube<T>"]
        M["texture1d_array<T>"]
        N["texture2d_array<T>"]
        O["texturecube_array<T>"]
        P["texture2d<T> (buffer)"]
    end
    
    subgraph "HLSL Translation"
        Q["Texture1D<T>"]
        R["Texture2D<T>"]
        S["Texture3D<T>"]
        T["TextureCube<T>"]
        U["Texture1DArray<T>"]
        V["Texture2DArray<T>"]
        W["TextureCubeArray<T>"]
        X["Buffer<T>"]
    end
    
    A --> I --> Q
    B --> J --> R
    C --> K --> S
    D --> L --> T
    E --> M --> U
    F --> N --> V
    G --> O --> W
    H --> P --> X
```

The system handles depth/shadow textures through specialized type mappings, where `depth2d<float>` in MSL corresponds to `Texture2D<float4>` with `SamplerComparisonState` in HLSL.

Sources: [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:129](), [reference/shaders-hlsl/frag/tex-sampling.frag:1-24]()

## Texture Swizzling System

One of the most complex aspects of texture operations in SPIRV-Cross is the swizzling system, which handles channel remapping for textures across different platforms.

### Swizzle Implementation

```mermaid
graph LR
    subgraph "Swizzle Pipeline"
        A["SPIR-V OpImageRead/Sample"] --> B["spvTextureSwizzle()"]
        B --> C["spvGetSwizzle()"]
        C --> D["Final Color Output"]
    end
    
    subgraph "Swizzle Constants"
        E["spvSwizzleConstants buffer"]
        F["Per-texture swizzle mask"]
        G["Component mapping"]
    end
    
    subgraph "Swizzle Enum"
        H["spvSwizzle::none"]
        I["spvSwizzle::zero"]
        J["spvSwizzle::one"] 
        K["spvSwizzle::red"]
        L["spvSwizzle::green"]
        M["spvSwizzle::blue"]
        N["spvSwizzle::alpha"]
    end
    
    E --> B
    F --> C
    G --> C
    H --> C
    I --> C
    J --> C
    K --> C
    L --> C
    M --> C
    N --> C
```

The swizzling system uses a packed 32-bit representation where each 8-bit field represents swizzling for RGBA components respectively. The `spvTextureSwizzle` function extracts and applies these mappings at runtime.

Sources: [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:15-55](), [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:129-141]()

### Component Swizzle Functions

The core swizzling infrastructure consists of template functions that handle different texture return types:

| Function | Purpose | Input Types |
|----------|---------|-------------|
| `spvGetSwizzle<T>` | Extract single component | `vec<T,4>`, component enum |
| `spvTextureSwizzle<T>` (vec4 variant) | Apply full swizzle | `vec<T,4>`, swizzle mask |
| `spvTextureSwizzle<T>` (scalar variant) | Handle single-channel textures | `T`, swizzle mask |

Sources: [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:26-61]()

## Texture Sampling Operations

SPIRV-Cross handles various texture sampling modes, translating SPIR-V sampling instructions to platform-appropriate calls.

### Basic Sampling Operations

```mermaid
graph TD
    subgraph "SPIR-V Instructions"
        A["OpImageSampleImplicitLod"]
        B["OpImageSampleExplicitLod"] 
        C["OpImageSampleProjImplicitLod"]
        D["OpImageSampleDrefImplicitLod"]
        E["OpImageFetch"]
        F["OpImageGather"]
    end
    
    subgraph "MSL Translation"
        G["texture.sample()"]
        H["texture.sample(level())"]
        I["texture.sample(proj_coords)"]
        J["depth_texture.sample_compare()"]
        K["texture.read()"]
        L["texture.gather()"]
    end
    
    subgraph "HLSL Translation"
        M["Texture.Sample()"]
        N["Texture.SampleLevel()"]
        O["Texture.Sample(proj/w)"]
        P["Texture.SampleCmp()"]
        Q["Texture.Load()"]
        R["Texture.Gather*()"]
    end
    
    A --> G --> M
    B --> H --> N
    C --> I --> O
    D --> J --> P
    E --> K --> Q
    F --> L --> R
```

Sources: [reference/shaders-hlsl/frag/tex-sampling.frag:47-93](), [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:141-183]()

### Projective Texture Sampling

Projective texture sampling requires coordinate transformation, where texture coordinates are divided by a homogeneous coordinate before sampling:

```mermaid
graph LR
    subgraph "Coordinate Transformation"
        A["Input: vec4(x,y,z,w)"] --> B["Transform: (x/w, y/w, z/w)"]
        B --> C["Sample: texture.sample(coord)"]
    end
    
    subgraph "Shadow Projective"
        D["Input: vec4(x,y,z,w)"] --> E["Coord: (x/w, y/w)"]
        E --> F["Depth: z/w"]
        F --> G["Compare: depth_texture.sample_compare()"]
    end
```

Sources: [reference/shaders-msl/frag/texture-proj-shadow.frag:21-27](), [reference/shaders-hlsl/frag/texture-proj-shadow.frag:31-41]()

## Texture Gathering Operations

SPIRV-Cross supports texture gather operations for sampling multiple texels simultaneously, with special handling for swizzling and constant offsets.

### Gather with Swizzling

```mermaid
graph TB
    subgraph "Gather Functions"
        A["spvGatherSwizzle()"]
        B["spvGatherCompareSwizzle()"]
    end
    
    subgraph "Component Selection"
        C["component::x (red)"]
        D["component::y (green)"]
        E["component::z (blue)"]
        F["component::w (alpha)"]
    end
    
    subgraph "Swizzle Processing"
        G["Check swizzle mask"]
        H["Apply component remapping"]
        I["Return gathered texels"]
    end
    
    A --> C
    A --> D  
    A --> E
    A --> F
    C --> G
    D --> G
    E --> G
    F --> G
    G --> H
    H --> I
```

The gather functions handle both regular and depth comparison gathering, applying swizzle transformations to the component selection before performing the actual gather operation.

Sources: [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:69-127](), [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:175-182]()

### Constant Offset Arrays

For gather operations with constant offset arrays, SPIRV-Cross generates specialized wrapper functions:

| Function | Purpose | Platform Support |
|----------|---------|-------------------|
| `spvGatherConstOffsets` | Multi-offset gather | MSL template functions |
| `spvGatherCompareConstOffsets` | Multi-offset depth gather | MSL template functions |

These functions iterate through offset arrays and accumulate results from multiple gather operations.

Sources: [reference/shaders-msl/frag/gather-const-offsets.frag:51-126](), [reference/shaders-msl/frag/gather-compare-const-offsets.frag:51-84]()

## Buffer Texture Handling

Buffer textures require special coordinate transformation in Metal, as they are emulated using 2D textures.

### Buffer Coordinate Mapping

```mermaid
graph LR
    subgraph "Buffer Access Translation"
        A["1D Buffer Index"] --> B["spvTexelBufferCoord()"]
        B --> C["2D Coordinates (x,y)"]
        C --> D["texture2d.read()"]
    end
    
    subgraph "Coordinate Calculation"
        E["index % 4096 = x"]
        F["index / 4096 = y"]
        G["uint2(x, y)"]
    end
    
    B --> E
    B --> F
    E --> G
    F --> G
    G --> C
```

The `spvTexelBufferCoord` function maps linear buffer indices to 2D texture coordinates using a fixed width of 4096 texels per row.

Sources: [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:9-13](), [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:174]()

## Platform-Specific Adaptations

Different target platforms require specific handling of texture operations:

### Metal Shading Language (MSL)
- Requires explicit sampler objects paired with textures
- Uses specialized depth texture types (`depth2d<float>`)
- Implements swizzling through runtime wrapper functions
- Buffer textures emulated as 2D textures

### High-Level Shading Language (HLSL)
- Combines texture and sampler into single object declarations
- Uses comparison samplers for shadow operations (`SamplerComparisonState`)
- Direct gather component selection (`GatherRed`, `GatherGreen`, etc.)
- Native buffer texture support

### OpenGL Shading Language (GLSL)
- Traditional combined sampler approach
- Built-in swizzling support in texture access
- Standard shadow comparison functions
- Buffer textures via `samplerBuffer`

Sources: [reference/shaders-hlsl/frag/tex-sampling.frag:1-24](), [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:129]()

## Error Handling and Edge Cases

SPIRV-Cross includes safeguards for texture operations that may not translate directly between platforms:

- Swizzle validation ensures component mappings stay within valid ranges
- Buffer coordinate clamping prevents out-of-bounds access
- Template specialization handles different data types consistently
- Conditional compilation adapts to platform capabilities

The texture operation system represents one of the most sophisticated translation layers in SPIRV-Cross, ensuring consistent behavior across very different GPU programming models while maintaining optimal performance characteristics for each target platform.

Sources: [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:50-54](), [reference/shaders-msl-no-opt/frag/texture-access.swizzle.frag:70-104]()

---

# Page: Memory Layout and Data Structures

# Memory Layout and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders-msl/asm/comp/relaxed-block-layout.asm.comp](reference/opt/shaders-msl/asm/comp/relaxed-block-layout.asm.comp)
- [reference/opt/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag](reference/opt/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag)
- [reference/opt/shaders-msl/comp/struct-packing.comp](reference/opt/shaders-msl/comp/struct-packing.comp)
- [reference/opt/shaders-msl/vert/packed_matrix.vert](reference/opt/shaders-msl/vert/packed_matrix.vert)
- [reference/opt/shaders-msl/vert/ubo.alignment.vert](reference/opt/shaders-msl/vert/ubo.alignment.vert)
- [reference/opt/shaders/asm/comp/control-flow-hints.asm.comp](reference/opt/shaders/asm/comp/control-flow-hints.asm.comp)
- [reference/opt/shaders/asm/frag/vector-shuffle-oom.asm.frag](reference/opt/shaders/asm/frag/vector-shuffle-oom.asm.frag)
- [reference/shaders-msl-no-opt/packing/matrix-2x2-std140.comp](reference/shaders-msl-no-opt/packing/matrix-2x2-std140.comp)
- [reference/shaders-msl-no-opt/packing/matrix-2x3-scalar.comp](reference/shaders-msl-no-opt/packing/matrix-2x3-scalar.comp)
- [reference/shaders-msl-no-opt/packing/matrix-2x3-std140.comp](reference/shaders-msl-no-opt/packing/matrix-2x3-std140.comp)
- [reference/shaders-msl-no-opt/packing/matrix-2x4-std140.comp](reference/shaders-msl-no-opt/packing/matrix-2x4-std140.comp)
- [reference/shaders-msl-no-opt/packing/matrix-3x2-scalar.comp](reference/shaders-msl-no-opt/packing/matrix-3x2-scalar.comp)
- [reference/shaders-msl-no-opt/packing/matrix-3x2-std140.comp](reference/shaders-msl-no-opt/packing/matrix-3x2-std140.comp)
- [reference/shaders-msl-no-opt/packing/matrix-3x3-scalar.comp](reference/shaders-msl-no-opt/packing/matrix-3x3-scalar.comp)
- [reference/shaders-msl-no-opt/packing/matrix-3x4-scalar.comp](reference/shaders-msl-no-opt/packing/matrix-3x4-scalar.comp)
- [reference/shaders-msl-no-opt/packing/matrix-4x2-std140.comp](reference/shaders-msl-no-opt/packing/matrix-4x2-std140.comp)
- [reference/shaders-msl-no-opt/packing/matrix-4x3-scalar.comp](reference/shaders-msl-no-opt/packing/matrix-4x3-scalar.comp)
- [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp](reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp)
- [reference/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag](reference/shaders-msl/asm/frag/vector-shuffle-oom.asm.frag)
- [reference/shaders-msl/comp/struct-packing.comp](reference/shaders-msl/comp/struct-packing.comp)
- [reference/shaders-msl/flatten/basic.flatten.vert](reference/shaders-msl/flatten/basic.flatten.vert)
- [reference/shaders-msl/flatten/multiindex.flatten.vert](reference/shaders-msl/flatten/multiindex.flatten.vert)
- [reference/shaders-msl/flatten/push-constant.flatten.vert](reference/shaders-msl/flatten/push-constant.flatten.vert)
- [reference/shaders-msl/flatten/struct.flatten.vert](reference/shaders-msl/flatten/struct.flatten.vert)
- [reference/shaders-msl/flatten/swizzle.flatten.vert](reference/shaders-msl/flatten/swizzle.flatten.vert)
- [reference/shaders-msl/legacy/vert/transpose.legacy.vert](reference/shaders-msl/legacy/vert/transpose.legacy.vert)
- [reference/shaders-msl/vert/basic.vert](reference/shaders-msl/vert/basic.vert)
- [reference/shaders-msl/vert/copy.flatten.vert](reference/shaders-msl/vert/copy.flatten.vert)
- [reference/shaders-msl/vert/dynamic.flatten.vert](reference/shaders-msl/vert/dynamic.flatten.vert)
- [reference/shaders-msl/vert/packed_matrix.vert](reference/shaders-msl/vert/packed_matrix.vert)
- [reference/shaders-msl/vert/ubo.alignment.vert](reference/shaders-msl/vert/ubo.alignment.vert)
- [reference/shaders-msl/vert/ubo.vert](reference/shaders-msl/vert/ubo.vert)
- [reference/shaders-msl/vulkan/vert/vulkan-vertex.vk.vert](reference/shaders-msl/vulkan/vert/vulkan-vertex.vk.vert)
- [reference/shaders/asm/comp/control-flow-hints.asm.comp](reference/shaders/asm/comp/control-flow-hints.asm.comp)
- [reference/shaders/asm/frag/vector-shuffle-oom.asm.frag](reference/shaders/asm/frag/vector-shuffle-oom.asm.frag)
- [shaders-msl/asm/comp/relaxed-block-layout.asm.comp](shaders-msl/asm/comp/relaxed-block-layout.asm.comp)
- [shaders/asm/comp/control-flow-hints.asm.comp](shaders/asm/comp/control-flow-hints.asm.comp)

</details>



This page documents SPIRV-Cross's memory layout and data structure handling systems, covering buffer layout standards, struct packing, matrix transformations, and platform-specific memory optimizations. The system ensures correct data layout when translating shaders between different graphics APIs with varying memory layout requirements.

For information about the broader compilation pipeline, see [2.1](#2.1). For platform-specific shader features, see [4.1](#4.1) through [4.3](#4.3).

## Buffer Layout Standards

SPIRV-Cross supports multiple buffer layout standards that dictate how data is arranged in memory. Each standard has different alignment and padding requirements that must be respected during shader translation.

### Layout Standard Support Matrix

| Layout Standard | GLSL Support | MSL Support | HLSL Support | Key Characteristics |
|----------------|--------------|-------------|--------------|-------------------|
| `std140` | Native | Emulated | Emulated | 16-byte alignment for vectors |
| `std430` | Native | Emulated | Emulated | Tighter packing, 4-byte alignment |
| `scalar` | Extension | Emulated | Native-like | Component-level alignment |

### Buffer Layout Architecture

```mermaid
graph TB
    subgraph "SPIRV Input"
        A["OpDecorate Offset"]
        B["OpMemberDecorate"]
        C["BufferBlock/Block"]
    end
    
    subgraph "Layout Analysis"
        D["get_declared_struct_size()"]
        E["type_struct_member_offset()"]
        F["get_declared_struct_member_size()"]
    end
    
    subgraph "Target-Specific Generation"
        G["MSL: packed_float3"]
        H["MSL: char _m0_pad[8]"]
        I["HLSL: register mapping"]
        J["GLSL: layout(std140)"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    F --> J
```

Sources: [reference/shaders-msl/comp/struct-packing.comp:1-153](), [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp:1-23]()

## Struct Packing and Alignment

SPIRV-Cross handles complex struct packing scenarios where different target platforms have varying alignment requirements. The system generates appropriate padding and uses packed data types to maintain binary compatibility.

### Struct Packing Process

```mermaid
graph LR
    subgraph "Source Struct"
        A["struct S1 {"]
        B["  vec3 a;"]
        C["  float b;"]
        D["}"]
    end
    
    subgraph "Analysis Phase"
        E["calculate_member_offsets()"]
        F["determine_padding_requirements()"]
        G["select_packed_types()"]
    end
    
    subgraph "MSL Output"
        H["struct S1 {"]
        I["  packed_float3 a;"]
        J["  float b;"]
        K["}"]
    end
    
    subgraph "Std140 Output"
        L["struct S0_1 {"]
        M["  float2 a[1];"]
        N["  char _m1_pad[8];"]
        O["  float b;"]
        P["  char _m0_final_padding[12];"]
        Q["}"]
    end
    
    A --> E
    E --> F
    F --> G
    G --> I
    G --> N
    G --> P
```

### Common Packing Patterns

The system recognizes and handles several common struct packing scenarios:

**Vector Packing**: `vec3` types require special handling as they have different alignment requirements across platforms.

**Array Padding**: Arrays of structs may require additional padding between elements to maintain proper alignment.

**Final Padding**: Structs often need trailing padding to ensure proper alignment when used in arrays.

Sources: [reference/shaders-msl/comp/struct-packing.comp:6-49](), [reference/opt/shaders-msl/comp/struct-packing.comp:67-112]()

## Matrix Layout Handling

Matrix data can be stored in either column-major or row-major format, and SPIRV-Cross provides comprehensive support for converting between these layouts while maintaining mathematical correctness.

### Matrix Layout Transformation Pipeline

```mermaid
graph TB
    subgraph "Input Matrix Types"
        A["float4x4 col_major"]
        B["float2x3 row_major"]
        C["packed_float3[4] arrays"]
    end
    
    subgraph "Layout Functions"
        D["load_store_to_variable_col_major()"]
        E["load_store_to_variable_row_major()"]
        F["copy_col_major_to_row_major()"]
        G["copy_row_major_to_col_major()"]
    end
    
    subgraph "Target Representations"
        H["MSL: float4x4"]
        I["MSL: transpose() calls"]
        J["GLSL: layout(row_major)"]
        K["Packed arrays for scalar layout"]
    end
    
    A --> D
    B --> E
    D --> F
    E --> G
    F --> H
    G --> I
    F --> J
    E --> K
```

### Matrix Storage Formats

**Column-Major Storage**: Default matrix storage where each column is stored consecutively in memory.

**Row-Major Storage**: Alternative storage where each row is stored consecutively, requiring transpose operations for mathematical operations.

**Packed Matrix Arrays**: For scalar layout, matrices are often stored as arrays of packed vectors to ensure tight packing.

Sources: [reference/shaders-msl-no-opt/packing/matrix-4x2-std140.comp:22-94](), [reference/shaders-msl-no-opt/packing/matrix-3x2-std140.comp:22-91]()

## Packed Data Types

SPIRV-Cross extensively uses packed data types to ensure correct memory layout across different target platforms. These types provide precise control over data alignment and packing.

### Packed Type System

```mermaid
graph LR
    subgraph "Standard Types"
        A["float3"]
        B["uchar4"]
        C["half2"]
        D["float3x3"]
    end
    
    subgraph "Packed Equivalents"
        E["packed_float3"]
        F["packed_uchar4"]
        G["packed_half2"]
        H["packed_float3[3]"]
    end
    
    subgraph "Usage Contexts"
        I["Buffer members"]
        J["Function parameters"]
        K["Conversion operations"]
        L["Memory-mapped access"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    E --> I
    F --> J
    G --> K
    H --> L
```

### Packed Type Conversions

The system automatically inserts conversions between packed and unpacked types:

**Implicit Conversions**: `float3(packed_float3_var)` for reading packed data.

**Explicit Assignment**: Direct assignment to packed members where type-safe.

**Vector Swizzling**: Special handling for swizzle operations on packed vectors.

Sources: [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp:6-21](), [reference/shaders-msl/vert/packed_matrix.vert:6-25]()

## Platform-Specific Considerations

Different target platforms have unique memory layout requirements that SPIRV-Cross must accommodate through platform-specific code generation strategies.

### Platform Memory Layout Requirements

| Platform | Alignment Rules | Packed Types | Special Considerations |
|----------|----------------|--------------|----------------------|
| **Metal (MSL)** | Natural alignment | `packed_float3`, `packed_uchar4` | Device address space qualifiers |
| **DirectX (HLSL)** | 4-byte minimum | Register packing | CBUFFER vs TBUFFER layout |
| **OpenGL (GLSL)** | Standard layouts | Extension-based | `std140`/`std430` compliance |
| **Vulkan** | Flexible | Scalar layout support | Relaxed block layout |

### MSL-Specific Optimizations

```mermaid
graph TB
    subgraph "MSL Memory Spaces"
        A["device buffer"]
        B["constant buffer"]
        C["threadgroup memory"]
    end
    
    subgraph "Packing Strategies"
        D["packed_float3 for vec3"]
        E["char _mN_pad[] for alignment"]
        F["(device T&) casts for matrices"]
    end
    
    subgraph "Generated Code"
        G["struct with padding"]
        H["matrix access helpers"]
        I["type conversion functions"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
```

Sources: [reference/shaders-msl/vert/ubo.alignment.vert:6-38](), [reference/shaders-msl/flatten/swizzle.flatten.vert:6-46]()

## Memory Optimization Techniques

SPIRV-Cross employs several optimization techniques to minimize memory usage and improve performance while maintaining correctness across different target platforms.

### Optimization Strategy Overview

**Padding Minimization**: The system calculates minimal padding required for each target platform rather than using conservative universal padding.

**Packed Type Selection**: Automatic selection of the most efficient packed type for each data member based on usage patterns.

**Matrix Storage Optimization**: Choice between different matrix storage formats based on access patterns and target platform capabilities.

**Buffer Layout Selection**: Dynamic selection of buffer layout standards based on target platform support and performance characteristics.

### Memory Layout Validation

The system includes comprehensive validation to ensure generated layouts maintain binary compatibility:

**Offset Verification**: Validates that generated struct member offsets match SPIR-V decorations.

**Size Calculations**: Ensures total struct sizes are correctly calculated including all padding.

**Alignment Checking**: Verifies that all data members meet target platform alignment requirements.

Sources: [reference/shaders-msl-no-opt/packing/matrix-4x3-scalar.comp:24-97](), [reference/shaders-msl-no-opt/packing/matrix-3x3-scalar.comp:25-101]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [reference/opt/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag](reference/opt/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag)
- [reference/opt/shaders-msl/comp/composite-array-initialization.comp](reference/opt/shaders-msl/comp/composite-array-initialization.comp)
- [reference/opt/shaders-msl/comp/composite-construct.comp](reference/opt/shaders-msl/comp/composite-construct.comp)
- [reference/opt/shaders-msl/comp/copy-array-of-arrays.comp](reference/opt/shaders-msl/comp/copy-array-of-arrays.comp)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/opt/shaders-msl/frag/constant-array.frag](reference/opt/shaders-msl/frag/constant-array.frag)
- [reference/opt/shaders-msl/frag/constant-composites.frag](reference/opt/shaders-msl/frag/constant-composites.frag)
- [reference/opt/shaders-msl/frag/lut-promotion.frag](reference/opt/shaders-msl/frag/lut-promotion.frag)
- [reference/shaders-hlsl/frag/boolean-mix.frag](reference/shaders-hlsl/frag/boolean-mix.frag)
- [reference/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag](reference/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag)
- [reference/shaders-msl/asm/frag/op-constant-null.asm.frag](reference/shaders-msl/asm/frag/op-constant-null.asm.frag)
- [reference/shaders-msl/comp/composite-array-initialization.comp](reference/shaders-msl/comp/composite-array-initialization.comp)
- [reference/shaders-msl/comp/composite-construct.comp](reference/shaders-msl/comp/composite-construct.comp)
- [reference/shaders-msl/comp/copy-array-of-arrays.comp](reference/shaders-msl/comp/copy-array-of-arrays.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/frag/constant-array.frag](reference/shaders-msl/frag/constant-array.frag)
- [reference/shaders-msl/frag/constant-composites.frag](reference/shaders-msl/frag/constant-composites.frag)
- [reference/shaders-msl/frag/lut-promotion.frag](reference/shaders-msl/frag/lut-promotion.frag)
- [reference/shaders-msl/frag/mix.frag](reference/shaders-msl/frag/mix.frag)
- [reference/shaders-msl/vert/return-array.vert](reference/shaders-msl/vert/return-array.vert)
- [reference/shaders/asm/frag/undef-variable-store.asm.frag](reference/shaders/asm/frag/undef-variable-store.asm.frag)
- [reference/shaders/comp/cfg.comp](reference/shaders/comp/cfg.comp)
- [reference/shaders/comp/dowhile.comp](reference/shaders/comp/dowhile.comp)
- [reference/shaders/comp/generate_height.comp](reference/shaders/comp/generate_height.comp)
- [reference/shaders/comp/torture-loop.comp](reference/shaders/comp/torture-loop.comp)
- [reference/shaders/desktop-only/comp/fp64.desktop.comp](reference/shaders/desktop-only/comp/fp64.desktop.comp)
- [reference/shaders/desktop-only/comp/int64.desktop.comp](reference/shaders/desktop-only/comp/int64.desktop.comp)
- [reference/shaders/desktop-only/frag/in-block-qualifiers.frag](reference/shaders/desktop-only/frag/in-block-qualifiers.frag)
- [reference/shaders/desktop-only/vert/out-block-qualifiers.vert](reference/shaders/desktop-only/vert/out-block-qualifiers.vert)
- [reference/shaders/frag/constant-array.frag](reference/shaders/frag/constant-array.frag)
- [reference/shaders/frag/for-loop-init.frag](reference/shaders/frag/for-loop-init.frag)
- [reference/shaders/frag/ground.frag](reference/shaders/frag/ground.frag)
- [reference/shaders/frag/mix.frag](reference/shaders/frag/mix.frag)
- [reference/shaders/legacy/fragment/struct-varying.legacy.frag](reference/shaders/legacy/fragment/struct-varying.legacy.frag)
- [reference/shaders/tesc/basic.tesc](reference/shaders/tesc/basic.tesc)
- [reference/shaders/tesc/water_tess.tesc](reference/shaders/tesc/water_tess.tesc)
- [reference/shaders/tese/water_tess.tese](reference/shaders/tese/water_tess.tese)
- [reference/shaders/vert/ground.vert](reference/shaders/vert/ground.vert)
- [reference/shaders/vert/ocean.vert](reference/shaders/vert/ocean.vert)
- [shaders-hlsl/frag/boolean-mix.frag](shaders-hlsl/frag/boolean-mix.frag)
- [shaders-msl/comp/composite-array-initialization.comp](shaders-msl/comp/composite-array-initialization.comp)
- [shaders-msl/comp/composite-construct.comp](shaders-msl/comp/composite-construct.comp)
- [shaders-msl/comp/copy-array-of-arrays.comp](shaders-msl/comp/copy-array-of-arrays.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders/asm/frag/undef-variable-store.asm.frag](shaders/asm/frag/undef-variable-store.asm.frag)
- [shaders/desktop-only/frag/in-block-qualifiers.frag](shaders/desktop-only/frag/in-block-qualifiers.frag)
- [shaders/desktop-only/vert/out-block-qualifiers.vert](shaders/desktop-only/vert/out-block-qualifiers.vert)
- [shaders/frag/for-loop-init.frag](shaders/frag/for-loop-init.frag)
- [shaders/legacy/fragment/struct-varying.legacy.frag](shaders/legacy/fragment/struct-varying.legacy.frag)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This document covers SPIRV-Cross's comprehensive testing system, which validates shader cross-compilation across multiple target languages and optimization levels. The testing infrastructure ensures correctness through reference-based validation and regression testing across desktop and mobile platforms.

For information about the core compilation pipeline being tested, see [Compilation Pipeline](#2.1). For details about target-specific backends, see [Target Language Backends](#3).

## Overview and Architecture

SPIRV-Cross employs a reference-based testing system that compares generated output against known-good reference files. The system tests multiple shader languages (GLSL, MSL, HLSL), optimization levels, and platform-specific variants to ensure consistent cross-compilation behavior.

```mermaid
graph TB
    subgraph "Test Input Sources"
        A["Test Shaders<br/>shaders/"]
        B["MSL-Specific Tests<br/>shaders-msl/"]
        C["HLSL-Specific Tests<br/>shaders-hlsl/"]
        D["No-Opt Tests<br/>shaders-no-opt/"]
    end
    
    subgraph "Test Execution"
        E["test_shaders.sh<br/>Main Test Runner"]
        F["test_shaders.py<br/>Python Test Engine"]
        G["spirv-cross Binary<br/>CLI Tool"]
        H["External Dependencies<br/>glslang, SPIRV-Tools"]
    end
    
    subgraph "Reference Validation"
        I["Reference Files<br/>reference/"]
        J["Optimized References<br/>reference/opt/"]
        K["No-Opt References<br/>reference/no-opt/"]
        L["Platform-Specific<br/>reference/vulkan/"]
    end
    
    subgraph "CI/CD Pipeline"
        M["GitHub Actions<br/>Multi-Platform Testing"]
        N["CMake Integration<br/>ctest Support"]
        O["Travis CI<br/>Legacy Support"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    
    E --> F
    F --> G
    H --> F
    
    F --> I
    F --> J
    F --> K
    F --> L
    
    E --> M
    N --> F
    M --> O
```

**Sources:** [test_shaders.sh:1-32](), [README.md:473-511]()

## Test Organization and Structure

The testing system organizes shaders into categorized directories based on target language, optimization level, and platform requirements. Each category maintains separate reference outputs to validate specific compilation scenarios.

### Test Directory Structure

| Directory | Purpose | Optimization | Platform |
|-----------|---------|--------------|----------|
| `shaders/` | Base GLSL tests | Default + Optimized | Cross-platform |
| `shaders-no-opt/` | GLSL without optimization | None | Cross-platform |
| `shaders-msl/` | Metal Shading Language | Default + Optimized | macOS/iOS |
| `shaders-msl-no-opt/` | MSL without optimization | None | macOS/iOS |
| `shaders-hlsl/` | DirectX HLSL | Default + Optimized | Windows |
| `shaders-hlsl-no-opt/` | HLSL without optimization | None | Windows |
| `shaders-reflection/` | JSON reflection output | N/A | Cross-platform |
| `shaders-ue4/` | Unreal Engine 4 specific | Default + Optimized | Game engines |

### Reference File Organization

```mermaid
graph LR
    subgraph "Reference Structure"
        A["reference/<br/>Base References"]
        B["reference/opt/<br/>Optimized Output"]
        C["reference/no-opt/<br/>Unoptimized Output"]
        D["reference/shaders-msl/<br/>Metal References"]
        E["reference/shaders-hlsl/<br/>HLSL References"]
        F["reference/vulkan/<br/>Vulkan-Specific"]
        G["reference/desktop-only/<br/>Desktop Features"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

**Sources:** [test_shaders.sh:18-31](), [README.md:531-548]()

## Test Execution Pipeline

The test execution follows a multi-stage pipeline that builds dependencies, configures the environment, and runs comprehensive validation across all supported configurations.

### Dependency Management

```mermaid
graph TB
    subgraph "External Dependencies"
        A["checkout_glslang_spirv_tools.sh<br/>Fixed Revision Checkout"]
        B["glslang<br/>GLSL to SPIR-V Compiler"]
        C["SPIRV-Tools<br/>SPIR-V Optimization"]
        D["build_glslang_spirv_tools.sh<br/>Dependency Builder"]
    end
    
    subgraph "Environment Setup"
        E["PATH Configuration<br/>./external/glslang-build/output/bin"]
        F["Tool Detection<br/>which glslangValidator"]
        G["SPIRV_CROSS_PATH<br/>Binary Location Override"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> E
    E --> F
    F --> G
```

The system uses fixed revisions of external tools to ensure reproducible test results:

- **glslang**: Converts GLSL source to SPIR-V bytecode
- **SPIRV-Tools**: Provides optimization and validation utilities
- **Fixed Revisions**: Defined in `checkout_glslang_spirv_tools.sh` for consistency

**Sources:** [checkout_glslang_spirv_tools.sh:5-7](), [build_glslang_spirv_tools.sh:15-27](), [test_shaders.sh:13-16]()

### Test Runner Configuration

The main test runner `test_shaders.sh` orchestrates multiple test configurations:

```mermaid
graph TB
    subgraph "Test Configurations"
        A["Standard Tests<br/>shaders --spirv-cross"]
        B["Optimized Tests<br/>shaders --opt --spirv-cross"]
        C["No-Opt Tests<br/>shaders-no-opt --spirv-cross"]
        D["MSL Tests<br/>shaders-msl --msl --spirv-cross"]
        E["MSL Optimized<br/>shaders-msl --msl --opt"]
        F["HLSL Tests<br/>shaders-hlsl --hlsl --spirv-cross"]
        G["Reflection Tests<br/>shaders-reflection --reflect"]
        H["UE4 Tests<br/>shaders-ue4 --msl --spirv-cross"]
    end
    
    subgraph "Validation Process"
        I["Shader Compilation<br/>GLSL → SPIR-V → Target"]
        J["Reference Comparison<br/>diff against expected"]
        K["Regression Detection<br/>Unexpected changes"]
        L["CI Integration<br/>GitHub Actions/Travis"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    J --> K
    K --> L
```

**Sources:** [test_shaders.sh:18-30](), [README.md:473-511]()

## Reference Management System

The reference management system maintains known-good output files that serve as the ground truth for validation. These references are versioned alongside the codebase to track legitimate changes versus regressions.

### Reference File Types

```mermaid
graph LR
    subgraph "Reference Categories"
        A["Shader Output<br/>.vert, .frag, .comp"]
        B["MSL Output<br/>.metal files"]
        C["HLSL Output<br/>.hlsl files"]
        D["Reflection Data<br/>.json files"]
        E["Assembly Output<br/>.asm files"]
    end
    
    subgraph "Validation Process"
        F["test_shaders.py<br/>Comparison Engine"]
        G["Diff Detection<br/>Line-by-line comparison"]
        H["Update Mechanism<br/>--update flag"]
        I["Git Integration<br/>Version control"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
```

### Reference Update Workflow

When legitimate changes occur in the compiler output, references must be updated:

1. **Detection**: `test_shaders.sh` reports mismatches
2. **Validation**: Developer verifies changes are intentional  
3. **Update**: `update_test_shaders.sh` regenerates references
4. **Review**: Updated references included in pull request

**Sources:** [README.md:495-504](), [update_test_shaders.sh:1-6]()

## Platform-Specific Testing

The testing infrastructure accommodates platform-specific features and limitations through targeted test categories and conditional execution.

### Cross-Platform Considerations

```mermaid
graph TB
    subgraph "Desktop Platforms"
        A["Linux<br/>GCC/Clang builds"]
        B["Windows<br/>MSVC/MinGW builds"]
        C["macOS<br/>Xcode builds"]
    end
    
    subgraph "Mobile Platforms"
        D["iOS<br/>Metal backend"]
        E["Android<br/>Vulkan/OpenGL ES"]
        F["tvOS<br/>Metal variant"]
    end
    
    subgraph "Feature Categories"
        G["desktop-only/<br/>Advanced GPU features"]
        H["vulkan/<br/>Vulkan-specific tests"]
        I["legacy/<br/>Older API compatibility"]
    end
    
    A --> G
    B --> G
    C --> D
    D --> F
    E --> H
    
    G --> H
    H --> I
```

### Platform-Specific Test Organization

- **Desktop-only tests**: Advanced features like 64-bit integers, tessellation
- **Vulkan-specific**: Descriptor sets, subgroup operations
- **Legacy compatibility**: Older GLSL versions, ES compatibility
- **Mobile optimizations**: Resource constraints, performance considerations

**Sources:** [README.md:32-54](), [reference/desktop-only/comp/int64.desktop.comp:1-58](), [reference/vulkan/:1]()

## Continuous Integration Pipeline

The CI/CD pipeline ensures comprehensive testing across multiple platforms and configurations before code integration.

### CI Configuration Matrix

```mermaid
graph TB
    subgraph "GitHub Actions"
        A["Linux Builds<br/>GCC/Clang variants"]
        B["Windows Builds<br/>MSVC configurations"]
        C["macOS Builds<br/>Xcode versions"]
    end
    
    subgraph "Test Execution"
        D["CMake Build<br/>cmake --build"]
        E["CTest Integration<br/>ctest execution"]
        F["Manual Test Runner<br/>./test_shaders.sh"]
    end
    
    subgraph "Validation Gates"
        G["Compilation Success<br/>All targets build"]
        H["Test Pass Rate<br/>100% reference match"]
        I["Regression Detection<br/>No unexpected changes"]
        J["License Compliance<br/>REUSE validation"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    
    G --> H
    H --> I
    I --> J
```

### Integration Points

- **Pull Request Validation**: All tests must pass before merge
- **Multi-Platform Coverage**: Linux, Windows, macOS, mobile targets
- **Dependency Versioning**: Fixed external tool revisions
- **Performance Regression**: Optional Mali Offline Compiler cycle counting

**Sources:** [README.md:507-511](), [README.md:550-554](), [.github/workflows/:1]()

## Test Categories and Coverage

The test suite covers a comprehensive range of shader features and compilation scenarios to ensure robust cross-platform compatibility.

### Shader Stage Coverage

| Stage | Directory Examples | Coverage |
|-------|-------------------|----------|
| Vertex | `shaders/vert/` | Position transform, attributes |
| Fragment | `shaders/frag/` | Texture sampling, blending |
| Compute | `shaders/comp/` | Work groups, shared memory |
| Tessellation | `shaders/tesc/`, `shaders/tese/` | Control/evaluation shaders |
| Geometry | `shaders/geom/` | Primitive generation |

### Feature-Specific Testing

```mermaid
graph LR
    subgraph "Core Features"
        A["Basic Shader Types<br/>vert, frag, comp"]
        B["Control Flow<br/>loops, conditions"]
        C["Data Structures<br/>arrays, structs"]
    end
    
    subgraph "Advanced Features"
        D["Subgroup Operations<br/>ballot, shuffle"]
        E["Atomic Operations<br/>shared memory"]
        F["Image Operations<br/>texture sampling"]
    end
    
    subgraph "Platform Features"
        G["Metal-Specific<br/>argument buffers"]
        H["HLSL-Specific<br/>semantics mapping"]
        I["Vulkan Extensions<br/>descriptor indexing"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
```

**Sources:** [reference/shaders/comp/cfg.comp:1-82](), [reference/shaders/tesc/water_tess.tesc:1-117](), [reference/shaders-msl/comp/composite-construct.comp:1-76]()

## Performance and Optimization Testing

The testing infrastructure validates both correctness and performance characteristics through optimization-aware test categories.

### Optimization Test Matrix

```mermaid
graph TB
    subgraph "Optimization Levels"
        A["No Optimization<br/>--no-opt flag"]
        B["Standard Optimization<br/>Default SPIRV-Tools"]
        C["Aggressive Optimization<br/>--opt flag"]
    end
    
    subgraph "Performance Metrics"
        D["Mali Cycle Counts<br/>--malisc flag"]
        E["Instruction Count<br/>Generated code size"]
        F["Register Usage<br/>Target-specific metrics"]
    end
    
    subgraph "Validation Categories"
        G["Functional Correctness<br/>Output equivalence"]
        H["Performance Regression<br/>Cycle count comparison"]
        I["Code Quality<br/>Readability metrics"]
    end
    
    A --> G
    B --> G
    C --> G
    
    G --> H
    H --> I
    
    B --> D
    C --> D
    D --> E
    E --> F
```

### Optimization-Specific Directories

- **Standard tests**: Both optimized and unoptimized variants
- **No-opt specific**: Tests that require unoptimized output
- **Optimization validation**: Ensures correctness across optimization levels
- **Performance tracking**: Optional cycle counting for regression detection

**Sources:** [README.md:550-554](), [test_shaders.sh:19-22](), [reference/opt/:1]()

---

# Page: Reference Shader System

# Reference Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reference/opt/shaders-msl/asm/comp/relaxed-block-layout.asm.comp](reference/opt/shaders-msl/asm/comp/relaxed-block-layout.asm.comp)
- [reference/opt/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag](reference/opt/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag)
- [reference/opt/shaders-msl/comp/composite-array-initialization.comp](reference/opt/shaders-msl/comp/composite-array-initialization.comp)
- [reference/opt/shaders-msl/comp/composite-construct.comp](reference/opt/shaders-msl/comp/composite-construct.comp)
- [reference/opt/shaders-msl/comp/copy-array-of-arrays.comp](reference/opt/shaders-msl/comp/copy-array-of-arrays.comp)
- [reference/opt/shaders-msl/frag/constant-array.frag](reference/opt/shaders-msl/frag/constant-array.frag)
- [reference/opt/shaders-msl/frag/constant-composites.frag](reference/opt/shaders-msl/frag/constant-composites.frag)
- [reference/opt/shaders-msl/frag/lut-promotion.frag](reference/opt/shaders-msl/frag/lut-promotion.frag)
- [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp](reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp)
- [reference/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag](reference/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag)
- [reference/shaders-msl/asm/frag/op-constant-null.asm.frag](reference/shaders-msl/asm/frag/op-constant-null.asm.frag)
- [reference/shaders-msl/comp/composite-array-initialization.comp](reference/shaders-msl/comp/composite-array-initialization.comp)
- [reference/shaders-msl/comp/composite-construct.comp](reference/shaders-msl/comp/composite-construct.comp)
- [reference/shaders-msl/comp/copy-array-of-arrays.comp](reference/shaders-msl/comp/copy-array-of-arrays.comp)
- [reference/shaders-msl/flatten/basic.flatten.vert](reference/shaders-msl/flatten/basic.flatten.vert)
- [reference/shaders-msl/flatten/multiindex.flatten.vert](reference/shaders-msl/flatten/multiindex.flatten.vert)
- [reference/shaders-msl/flatten/push-constant.flatten.vert](reference/shaders-msl/flatten/push-constant.flatten.vert)
- [reference/shaders-msl/flatten/struct.flatten.vert](reference/shaders-msl/flatten/struct.flatten.vert)
- [reference/shaders-msl/flatten/swizzle.flatten.vert](reference/shaders-msl/flatten/swizzle.flatten.vert)
- [reference/shaders-msl/frag/constant-array.frag](reference/shaders-msl/frag/constant-array.frag)
- [reference/shaders-msl/frag/constant-composites.frag](reference/shaders-msl/frag/constant-composites.frag)
- [reference/shaders-msl/frag/lut-promotion.frag](reference/shaders-msl/frag/lut-promotion.frag)
- [reference/shaders-msl/legacy/vert/transpose.legacy.vert](reference/shaders-msl/legacy/vert/transpose.legacy.vert)
- [reference/shaders-msl/vert/basic.vert](reference/shaders-msl/vert/basic.vert)
- [reference/shaders-msl/vert/copy.flatten.vert](reference/shaders-msl/vert/copy.flatten.vert)
- [reference/shaders-msl/vert/dynamic.flatten.vert](reference/shaders-msl/vert/dynamic.flatten.vert)
- [reference/shaders-msl/vert/return-array.vert](reference/shaders-msl/vert/return-array.vert)
- [reference/shaders-msl/vert/ubo.alignment.vert](reference/shaders-msl/vert/ubo.alignment.vert)
- [reference/shaders-msl/vert/ubo.vert](reference/shaders-msl/vert/ubo.vert)
- [reference/shaders-msl/vulkan/vert/vulkan-vertex.vk.vert](reference/shaders-msl/vulkan/vert/vulkan-vertex.vk.vert)
- [shaders-msl/asm/comp/relaxed-block-layout.asm.comp](shaders-msl/asm/comp/relaxed-block-layout.asm.comp)
- [shaders-msl/comp/composite-array-initialization.comp](shaders-msl/comp/composite-array-initialization.comp)
- [shaders-msl/comp/composite-construct.comp](shaders-msl/comp/composite-construct.comp)
- [shaders-msl/comp/copy-array-of-arrays.comp](shaders-msl/comp/copy-array-of-arrays.comp)

</details>



The Reference Shader System provides a comprehensive collection of expected shader outputs that serve as ground truth for validating SPIRV-Cross translation accuracy. This system contains over 1,000 reference shaders across multiple target languages and optimization levels, ensuring that shader translation produces consistent and correct results across different platforms and compilation modes.

For information about how these reference shaders are executed and validated, see [Test Execution and Validation](#5.2). For details about the broader testing infrastructure, see [Testing Infrastructure](#5).

## Directory Structure and Organization

The reference shader system is organized in a hierarchical structure that separates shaders by target language, optimization level, and feature category.

```mermaid
graph TD
    A["reference/"] --> B["shaders-msl/"]
    A --> C["shaders-hlsl/"]
    A --> D["shaders-glsl/"]
    A --> E["opt/"]
    
    B --> F["vert/"]
    B --> G["frag/"]
    B --> H["comp/"]
    B --> I["asm/"]
    B --> J["flatten/"]
    B --> K["vulkan/"]
    B --> L["legacy/"]
    
    E --> M["shaders-msl/"]
    E --> N["shaders-hlsl/"]
    E --> O["shaders-glsl/"]
    
    F --> P["basic.vert"]
    F --> Q["ubo.vert"]
    F --> R["return-array.vert"]
    
    I --> S["comp/"]
    I --> T["frag/"]
    S --> U["relaxed-block-layout.asm.comp"]
    
    J --> V["swizzle.flatten.vert"]
    J --> W["struct.flatten.vert"]
```

**Directory Structure Overview**
- `reference/` - Root directory for all reference shaders
- `opt/` - Optimized variants of reference shaders
- Target language directories (`shaders-msl/`, `shaders-hlsl/`, `shaders-glsl/`)
- Shader stage directories (`vert/`, `frag/`, `comp/`, `tesc/`, `tese/`, `geom/`)
- Special category directories (`asm/`, `flatten/`, `vulkan/`, `legacy/`)

Sources: [reference/shaders-msl/vert/return-array.vert:1-82](), [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp:1-23](), [reference/shaders-msl/flatten/swizzle.flatten.vert:1-48]()

## Shader Variants and Optimization Levels

The reference system maintains multiple variants of each shader to validate different compilation modes and optimization strategies.

```mermaid
graph LR
    A["Input SPIR-V"] --> B["CompilerMSL"]
    B --> C["reference/shaders-msl/"]
    B --> D["reference/opt/shaders-msl/"]
    
    C --> E["basic.vert"]
    C --> F["constant-composites.frag"]
    C --> G["composite-construct.comp"]
    
    D --> H["basic.vert (optimized)"]
    D --> I["constant-composites.frag (optimized)"]
    D --> J["composite-construct.comp (optimized)"]
    
    E -.-> H
    F -.-> I
    G -.-> J
```

**Optimization Variants**
- **Standard references** (`reference/shaders-msl/`) - Default compilation output
- **Optimized references** (`reference/opt/shaders-msl/`) - Output with optimization passes enabled
- **No-optimization references** (`reference/no-opt/shaders-msl/`) - Explicitly disabled optimizations

Each variant tests different compiler behaviors and ensures optimization passes don't break correctness.

Sources: [reference/shaders-msl/frag/constant-composites.frag:1-75](), [reference/opt/shaders-msl/frag/constant-composites.frag:1-75](), [reference/shaders-msl/comp/composite-construct.comp:1-76](), [reference/opt/shaders-msl/comp/composite-construct.comp:1-67]()

## Shader Categories and Feature Coverage

The reference system organizes shaders by feature categories to provide comprehensive coverage of GPU functionality.

| Category | Directory | Purpose | Key Features |
|----------|-----------|---------|--------------|
| Basic Functionality | `vert/`, `frag/`, `comp/` | Core shader stages | Vertex processing, fragment output, compute dispatch |
| Assembly Tests | `asm/` | SPIR-V constructs | Low-level SPIR-V operations, edge cases |
| Flattened Structures | `flatten/` | Struct handling | UBO flattening, array flattening |
| Platform-Specific | `vulkan/`, `desktop-only/` | API differences | Vulkan semantics, desktop-only features |
| Legacy Compatibility | `legacy/` | Backward compatibility | Older MSL versions, deprecated features |

**Assembly Test Organization**
```mermaid
graph TD
    A["asm/"] --> B["comp/"]
    A --> C["frag/"]
    A --> D["vert/"]
    
    B --> E["relaxed-block-layout.asm.comp"]
    C --> F["op-constant-null.asm.frag"]
    C --> G["lut-promotion-initializer.asm.frag"]
```

Assembly tests focus on specific SPIR-V instruction sequences and edge cases that may not appear in high-level shader code.

Sources: [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp:1-23](), [reference/shaders-msl/asm/frag/op-constant-null.asm.frag:1-71](), [reference/shaders-msl/asm/frag/lut-promotion-initializer.asm.frag:1-93]()

## MSL-Specific Reference Constructs

The MSL reference shaders contain several key constructs that demonstrate SPIRV-Cross's Metal-specific translations.

### spvUnsafeArray Template

The `spvUnsafeArray` template provides array functionality across different Metal address spaces:

```mermaid
graph TD
    A["SPIR-V Array"] --> B["spvUnsafeArray<T, N>"]
    B --> C["thread address space"]
    B --> D["device address space"]
    B --> E["constant address space"]
    B --> F["threadgroup address space"]
    
    C --> G["operator[] implementations"]
    D --> G
    E --> G
    F --> G
```

This construct appears in most array-related reference shaders and handles Metal's strict address space requirements.

### Resource Binding Patterns

MSL references demonstrate Metal-specific resource binding:
- `[[buffer(N)]]` for uniform buffer objects
- `[[texture(N)]]` for texture resources
- `[[attribute(N)]]` for vertex attributes
- `[[user(locnN)]]` for user-defined vertex outputs

### Memory Layout Adaptations

Reference shaders show how SPIRV-Cross handles memory layout differences:
- `packed_float3` for tightly packed vectors
- Explicit padding with `char _mN_pad[N]` constructs
- Address space-specific struct layouts

Sources: [reference/shaders-msl/vert/return-array.vert:9-45](), [reference/shaders-msl/vert/ubo.alignment.vert:6-13](), [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp:6-13]()

## File Naming Conventions

Reference shaders follow consistent naming patterns that encode their purpose and variant information.

```mermaid
graph LR
    A["shader-name"] --> B[".stage"]
    B --> C[".variant"]
    C --> D[".extension"]
    
    E["basic"] --> F[".vert"]
    F --> G[""]
    G --> H[".vert"]
    
    I["swizzle"] --> J[".flatten"]
    J --> K[".vert"]
    K --> L[".vert"]
    
    M["relaxed-block-layout"] --> N[".asm"]
    N --> O[".comp"]
    O --> P[".comp"]
```

**Naming Pattern Components:**
- **Base name**: Descriptive feature name (`basic`, `constant-composites`, `ubo`)
- **Variant modifier**: Optional feature qualifier (`.flatten`, `.asm`, `.legacy`)
- **Stage extension**: Shader stage (`.vert`, `.frag`, `.comp`, `.tesc`, `.tese`, `.geom`)

**Special Variant Indicators:**
- `.asm` - Generated from SPIR-V assembly input
- `.flatten` - Tests structure flattening
- `.vk` - Vulkan-specific semantics
- `.legacy` - Legacy MSL version compatibility

Sources: [reference/shaders-msl/flatten/swizzle.flatten.vert:1-48](), [reference/shaders-msl/asm/comp/relaxed-block-layout.asm.comp:1-23](), [reference/shaders-msl/vulkan/vert/vulkan-vertex.vk.vert:1-18]()

## Reference Validation Process

The reference shader system integrates with the broader testing infrastructure to ensure translation accuracy.

```mermaid
sequenceDiagram
    participant Input as "Input Shader"
    participant Compiler as "CompilerMSL"
    participant Output as "Generated Output"
    participant Reference as "Reference Shader"
    participant Validator as "Test Validator"
    
    Input->>Compiler: "SPIR-V bytecode"
    Compiler->>Output: "Generated MSL"
    Reference->>Validator: "Expected MSL"
    Output->>Validator: "Actual MSL"
    Validator->>Validator: "Compare outputs"
    Validator-->>Input: "Pass/Fail result"
```

The validation process compares generated output against reference shaders character-by-character, ensuring that any changes to the compiler produce identical results or require explicit reference updates.

**Reference Update Process:**
1. Compiler changes that affect output require reference updates
2. New features require new reference shaders
3. Platform-specific changes may require variant-specific updates
4. Optimization changes affect both standard and optimized references

Sources: [reference/shaders-msl/vert/basic.vert:1-31](), [reference/opt/shaders-msl/comp/composite-construct.comp:1-67](), [reference/shaders-msl/comp/composite-array-initialization.comp:1-89]()

---

# Page: Test Execution and Validation

# Test Execution and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [GLSL.std.450.h](GLSL.std.450.h)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [gn/BUILD.gn](gn/BUILD.gn)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This document explains how SPIRV-Cross executes its comprehensive test suite and validates shader compilation results across multiple target platforms and languages. The system ensures code quality through extensive regression testing, reference comparison, and cross-platform validation.

For information about the organization and structure of test shaders themselves, see [Reference Shader System](#5.1). For details about the build system that supports testing, see [Build System and CI/CD](#6).

## Test Execution Workflow

SPIRV-Cross uses a multi-layered testing approach that validates shader compilation across different target languages, optimization levels, and platform configurations. The primary test execution is orchestrated through shell scripts that invoke Python-based test runners.

### Primary Test Scripts

The main test execution flows through several key scripts that handle different aspects of the testing process:

```mermaid
graph TD
    A["test_shaders.sh"] --> B["test_shaders.py"]
    A --> C["SPIRV_CROSS_PATH Environment Variable"]
    A --> D["External Tool Dependencies"]
    
    D --> E["external/glslang-build/output/bin/glslangValidator"]
    D --> F["external/spirv-tools-build/output/bin/spirv-opt"]
    
    B --> G["Shader Directory Processing"]
    B --> H["Reference Comparison"]
    B --> I["Cross-compilation Validation"]
    
    G --> J["shaders/"]
    G --> K["shaders-msl/"]
    G --> L["shaders-hlsl/"]
    G --> M["shaders-reflection/"]
    G --> N["shaders-ue4/"]
    
    H --> O["reference/ Directory"]
    I --> P["Target Language Output"]
```

**Test Execution Flow Diagram**

The `test_shaders.sh` script serves as the main orchestrator, running multiple test scenarios with different configurations. Each test scenario targets specific shader types and compilation modes.

Sources: [test_shaders.sh:1-32](), [README.md:473-548]()

### Test Scenario Matrix

SPIRV-Cross executes tests across multiple dimensions to ensure comprehensive coverage:

```mermaid
graph LR
    A["Test Matrix"] --> B["Target Languages"]
    A --> C["Optimization Levels"]
    A --> D["Shader Categories"]
    A --> E["Platform Variants"]
    
    B --> F["GLSL (--spirv-cross)"]
    B --> G["MSL (--msl)"]
    B --> H["HLSL (--hlsl)"]
    B --> I["Reflection (--reflect)"]
    
    C --> J["Optimized (--opt)"]
    C --> K["Non-optimized (shaders-no-opt)"]
    
    D --> L["shaders/"]
    D --> M["shaders-msl/"]
    D --> N["shaders-hlsl/"]
    D --> O["shaders-ue4/"]
    
    E --> P["Desktop Platforms"]
    E --> Q["Mobile Platforms"]
    E --> R["vulkan/ Specific"]
    E --> S["desktop-only/ Specific"]
```

**Test Coverage Matrix**

The testing system executes the following specific scenarios as defined in `test_shaders.sh`:

| Test Command | Target | Optimization | Purpose |
|--------------|--------|--------------|---------|
| `./test_shaders.py shaders` | GLSL | Standard | Basic GLSL validation |
| `./test_shaders.py shaders --opt` | GLSL | Optimized | SPIRV-Tools optimized GLSL |
| `./test_shaders.py shaders-no-opt` | GLSL | None | Unoptimized reference |
| `./test_shaders.py shaders-msl --msl` | MSL | Standard | Metal Shading Language |
| `./test_shaders.py shaders-hlsl --hlsl` | HLSL | Standard | DirectX HLSL |
| `./test_shaders.py shaders-reflection --reflect` | JSON | N/A | Reflection metadata |
| `./test_shaders.py shaders-ue4 --msl` | MSL | UE4-specific | Unreal Engine 4 compatibility |

Sources: [test_shaders.sh:18-30]()

## Continuous Integration Pipeline

The CI/CD system ensures tests run consistently across multiple platforms and configurations through GitHub Actions workflows.

### Multi-Platform Build Matrix

```mermaid
graph TB
    A["GitHub Actions Workflow"] --> B["Desktop Platforms"]
    A --> C["Mobile Platforms"]
    A --> D["Quality Checks"]
    
    B --> E["windows-latest"]
    B --> F["ubuntu-24.04"]
    B --> G["ubuntu-22.04"]
    B --> H["macos-15"]
    
    C --> I["iOS (iphoneos)"]
    C --> J["iOS Simulator (iphonesimulator)"]
    C --> K["tvOS (appletvos)"]
    C --> L["tvOS Simulator (appletvsimulator)"]
    
    D --> M["REUSE License Check"]
    D --> N["Build Validation"]
    D --> O["Test Execution"]
    
    B --> P["CMake Configuration"]
    C --> P
    P --> Q["SPIRV_CROSS_WERROR=ON"]
    P --> R["SPIRV_CROSS_MISC_WARNINGS=ON"]
    P --> S["CMAKE_BUILD_TYPE=Release"]
    
    O --> T["ctest --verbose -C Release"]
```

**CI/CD Pipeline Architecture**

The continuous integration pipeline performs several critical validation steps:

1. **Dependency Management**: Caches and builds external tools (`glslang`, `SPIRV-Tools`) to ensure consistent test environments
2. **Multi-Platform Builds**: Validates compilation across Windows, Linux, and macOS with different architectures
3. **Mobile Platform Support**: Tests iOS and tvOS builds with both device and simulator architectures
4. **Test Execution**: Runs comprehensive test suites using `ctest` integration

Sources: [.github/workflows/main.yml:12-153]()

## Dependency Management and Tool Chain

The testing system relies on specific versions of external tools to ensure reproducible results across different environments.

### External Tool Integration

```mermaid
graph TD
    A["checkout_glslang_spirv_tools.sh"] --> B["Fixed Revision Checkout"]
    A --> C["build_glslang_spirv_tools.sh"]
    
    B --> D["GLSLANG_REV=84581c2f..."]
    B --> E["SPIRV_TOOLS_REV=2550869855..."]
    B --> F["SPIRV_HEADERS_REV=7c2f5333..."]
    
    C --> G["external/glslang-build/"]
    C --> H["external/spirv-tools-build/"]
    
    G --> I["glslangValidator Binary"]
    H --> J["spirv-opt Binary"]
    
    I --> K["SPIR-V Generation from GLSL"]
    J --> L["SPIR-V Optimization"]
    
    K --> M["test_shaders.py Input"]
    L --> M
```

**External Dependency Management**

The system maintains specific tool versions to ensure consistent behavior:

- **glslang**: Converts GLSL source to SPIR-V bytecode for testing input
- **SPIRV-Tools**: Provides optimization and validation of SPIR-V modules
- **SPIRV-Headers**: Defines SPIR-V specification constants and enumerations

The checkout script ensures all environments use identical tool versions, preventing test failures due to tool version differences.

Sources: [checkout_glslang_spirv_tools.sh:5-7](), [build_glslang_spirv_tools.sh:15-27]()

## Validation and Reference Management

The testing system validates compilation results by comparing generated output against reference files stored in the repository.

### Reference Comparison Process

```mermaid
graph LR
    A["Input Shader"] --> B["glslangValidator"]
    B --> C["SPIR-V Bytecode"]
    C --> D["spirv-cross"]
    D --> E["Generated Output"]
    
    E --> F["Reference Comparison"]
    G["reference/ Directory"] --> F
    
    F --> H["Test Pass"]
    F --> I["Test Fail"]
    
    I --> J["update_test_shaders.sh"]
    J --> K["Updated References"]
    K --> G
    
    L["Mali Offline Compiler"] --> M["Performance Metrics"]
    E --> L
    M --> N["Cycle Count Analysis"]
```

**Reference Validation Workflow**

The validation process ensures that shader compilation output remains consistent:

1. **Reference Storage**: Expected output files stored in `reference/` directory hierarchy
2. **Automated Comparison**: `test_shaders.py` compares generated output with stored references
3. **Regression Detection**: Any differences indicate potential regressions or intended changes
4. **Reference Updates**: `update_test_shaders.sh` updates reference files when changes are legitimate

### Performance Validation

The system optionally integrates with Mali Offline Compiler for performance regression testing:

```bash
./test_shaders.py --malisc
```

This generates CSV reports of static shader cycle counts before and after SPIRV-Cross processing, enabling performance impact analysis.

Sources: [README.md:473-511](), [test_shaders.sh:5-32](), [update_test_shaders.sh:1-7]()

## Error Handling and Debugging

The testing infrastructure provides multiple mechanisms for debugging test failures and managing test execution in different environments.

### Environment Configuration

```mermaid
graph TD
    A["Test Environment Setup"] --> B["SPIRV_CROSS_PATH Variable"]
    A --> C["External Tool PATH"]
    A --> D["Build Configuration"]
    
    B --> E["Custom Binary Location"]
    B --> F["Default: ./spirv-cross"]
    
    C --> G["glslangValidator Location"]
    C --> H["spirv-opt Location"]
    
    D --> I["Make Build (Fallback)"]
    D --> J["CMake Build (Preferred)"]
    
    E --> K["Test Execution"]
    F --> L["Automatic Build"]
    L --> M["make -j$(nproc)"]
    M --> K
    
    N["Test Failure Handling"] --> O["Reference Mismatch"]
    N --> P["Compilation Error"]
    N --> Q["Tool Version Mismatch"]
    
    O --> R["Manual Reference Update"]
    P --> S["Debug Output Analysis"]
    Q --> T["Dependency Rebuild"]
```

**Test Environment and Error Handling**

The testing system provides flexible configuration options:

- **Binary Path Override**: `SPIRV_CROSS_PATH` environment variable allows testing custom builds
- **Automatic Fallback**: System automatically builds SPIRV-Cross if no binary specified
- **Tool Detection**: Verifies external tool availability and reports locations
- **Multi-Threading**: Uses `nproc` for parallel builds to improve test execution speed

Sources: [test_shaders.sh:7-16](), [README.md:487-511]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [GLSL.std.450.h](GLSL.std.450.h)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [gn/BUILD.gn](gn/BUILD.gn)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This document covers the build system architecture, dependency management, and continuous integration infrastructure for SPIRV-Cross. It explains how the project builds across multiple platforms, manages external dependencies, and maintains quality through automated testing pipelines.

For information about the testing infrastructure and reference shader validation, see [Testing Infrastructure](#5). For details about external tool integration, see [Dependencies and External Tools](#6.1).

## Build System Architecture

SPIRV-Cross supports multiple build systems to accommodate different development environments and integration requirements. The primary build system is CMake, with additional support for Make and GN.

```mermaid
graph TB
    subgraph "Build System Entry Points"
        A[CMakeLists.txt]
        B[Makefile]
        C[gn/BUILD.gn]
    end
    
    subgraph "Build Outputs"
        D[spirv-cross CLI]
        E[libspirv-cross-core]
        F[libspirv-cross-glsl]
        G[libspirv-cross-hlsl]
        H[libspirv-cross-msl]
        I[libspirv-cross-reflect]
        J[libspirv-cross-c]
    end
    
    subgraph "Configuration Options"
        K[SPIRV_CROSS_STATIC]
        L[SPIRV_CROSS_SHARED]
        M[SPIRV_CROSS_CLI]
        N[SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS]
        O[SPIRV_CROSS_WERROR]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> D
    C --> E
    
    K --> A
    L --> A
    M --> A
    N --> A
    O --> A
```

**CMake Configuration**

The primary CMake configuration supports flexible module building through boolean options. Key configuration variables include:

- `SPIRV_CROSS_STATIC`: Controls static library generation
- `SPIRV_CROSS_SHARED`: Controls shared library generation  
- `SPIRV_CROSS_CLI`: Controls command-line tool building
- `SPIRV_CROSS_ENABLE_TESTS`: Enables test suite compilation

**Alternative Build Systems**

The Make-based build system provides a fallback option for environments where CMake is not available, while the GN build system integrates with Google's build infrastructure.

Sources: [README.md:30-75](), [gn/BUILD.gn:17-68]()

## External Dependency Management

SPIRV-Cross relies on specific versions of external tools for compilation and testing. The dependency management system ensures reproducible builds across all platforms.

```mermaid
graph LR
    subgraph "Dependency Scripts"
        A[checkout_glslang_spirv_tools.sh]
        B[build_glslang_spirv_tools.sh]
    end
    
    subgraph "External Repositories"
        C["glslang@84581c2f"]
        D["spirv-tools@2550869"]
        E["spirv-headers@7c2f533"]
    end
    
    subgraph "Build Outputs"
        F[external/glslang-build/output]
        G[external/spirv-tools-build/output]
    end
    
    subgraph "CI Cache System"
        H[GitHub Actions Cache]
        I["Key: platform + hash(scripts)"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    
    C --> F
    D --> G
    E --> G
    
    H --> I
    I --> F
    I --> G
```

**Fixed Revision Strategy**

The build system uses fixed Git revisions for all external dependencies to ensure deterministic builds. These revisions are defined in [checkout_glslang_spirv_tools.sh:5-7]():

```bash
GLSLANG_REV=84581c2f9ec4c57775eef9794bc243b1a07c6e5f
SPIRV_TOOLS_REV=2550869855fcef23a96f67e8a9af9571c8fa1ac7
SPIRV_HEADERS_REV=7c2f5333e9c662620581361dffc327a99800bb52
```

**Caching Strategy**

The CI system implements aggressive caching to reduce build times. Cache keys incorporate both the platform identifier and content hashes of the dependency management scripts, ensuring cache invalidation when dependency versions change.

Sources: [checkout_glslang_spirv_tools.sh:1-53](), [build_glslang_spirv_tools.sh:1-29](), [.github/workflows/main.yml:29-47]()

## CI/CD Pipeline Architecture

The continuous integration pipeline implements a multi-stage build and test process across multiple platforms, with specialized mobile target support.

```mermaid
graph TB
    subgraph "Trigger Events"
        A[Push to main]
        B[Pull Request]
    end
    
    subgraph "Desktop Build Matrix"
        C[windows-latest]
        D[ubuntu-24.04]
        E[ubuntu-22.04]
        F[macos-15]
    end
    
    subgraph "Mobile Build Matrix"
        G[iOS iphoneos arm64]
        H[iOS iphonesimulator x86_64+arm64]
        I[tvOS appletvos arm64]
        J[tvOS appletvsimulator x86_64+arm64]
    end
    
    subgraph "Quality Gates"
        K[ctest Execution]
        L[REUSE License Check]
        M[Artifact Upload]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> K
    D --> K
    E --> K
    F --> K
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    K --> M
    L --> M
```

**Build Configuration**

Each platform uses standardized CMake configuration with platform-specific adaptations:

```cmake
cmake .. -DSPIRV_CROSS_WERROR=ON \
         -DSPIRV_CROSS_MISC_WARNINGS=ON \
         -DSPIRV_CROSS_SHARED=ON \
         -DCMAKE_INSTALL_PREFIX=output \
         -DCMAKE_BUILD_TYPE=Release \
         -DSPIRV_CROSS_ENABLE_TESTS=ON
```

**Mobile Platform Specialization**

Mobile builds include additional configuration for cross-compilation:

- `CMAKE_SYSTEM_NAME`: Set to iOS or tvOS
- `CMAKE_OSX_ARCHITECTURES`: Specifies target architectures
- `CMAKE_OSX_DEPLOYMENT_TARGET`: Sets minimum OS version
- `CMAKE_OSX_SYSROOT`: Points to platform-specific SDK

Sources: [.github/workflows/main.yml:1-153]()

## Cross-Platform Build Support

SPIRV-Cross maintains comprehensive cross-platform support through careful abstraction of platform-specific build requirements.

| Platform | Build System | Architecture Support | Special Requirements |
|----------|--------------|---------------------|---------------------|
| Windows | CMake + MSVC/MinGW | x86_64 | Visual Studio or MinGW-w64 |
| Linux | CMake/Make | x86_64, ARM64 | GCC 4.8+ or Clang 3.x+ |
| macOS | CMake | x86_64, ARM64 | Universal binary support |
| iOS | CMake | ARM64, x86_64 (sim) | Xcode SDK integration |
| tvOS | CMake | ARM64, x86_64 (sim) | Apple TV SDK |
| Android | CMake | ARM64, x86_64 | NDK integration |

**Compiler Requirements**

The build system enforces C++11 compatibility across all platforms. Platform-specific compiler flags are handled through CMake's built-in detection mechanisms and the GN configuration system for alternative builds.

**Exception Handling Configuration**

Both CMake and Make build systems support exception-to-assertion conversion for embedded environments:

```bash
# Make
make SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=1

# CMake  
cmake -DSPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=ON
```

Sources: [README.md:32-75](), [gn/BUILD.gn:52-67]()

## Testing Integration

The build system integrates tightly with the testing infrastructure to ensure quality across all supported configurations.

```mermaid
graph TB
    subgraph "Test Execution Scripts"
        A[test_shaders.sh]
        B[update_test_shaders.sh]
        C[test_shaders.py]
    end
    
    subgraph "Test Categories"
        D[shaders]
        E[shaders-opt]
        F[shaders-no-opt]
        G[shaders-msl]
        H[shaders-hlsl]
        I[shaders-reflection]
        J[shaders-ue4]
    end
    
    subgraph "Tool Dependencies"
        K[glslangValidator]
        L[spirv-opt]
        M[SPIRV_CROSS_PATH]
    end
    
    subgraph "CI Integration"
        N[ctest]
        O[GitHub Actions]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> A
    C --> K
    C --> L
    C --> M
    
    N --> A
    O --> N
```

**Test Script Architecture**

The [test_shaders.sh:1-32]() script orchestrates comprehensive testing across multiple shader backends:

- GLSL compilation with and without optimization
- MSL backend testing including UE4-specific shaders  
- HLSL backend validation
- Reflection API testing

**Environment Configuration**

Test execution requires proper PATH configuration to locate external tools:

```bash
export PATH="./external/glslang-build/output/bin:./external/spirv-tools-build/output/bin:.:$PATH"
```

**CI Test Execution**

The CI pipeline uses CMake's `ctest` for standardized test execution across all platforms, providing consistent reporting and failure detection.

Sources: [test_shaders.sh:1-32](), [update_test_shaders.sh:1-7](), [.github/workflows/main.yml:66-69]()

## Build Optimization and Caching

The build system implements several optimization strategies to reduce compilation times and resource usage.

**Dependency Caching**

GitHub Actions cache configuration uses content-addressable keys based on script hashes:

```yaml
key: ${{ matrix.platform }} externals ${{ hashFiles('checkout_glslang_spirv_tools.sh', 'build_glslang_spirv_tools.sh') }}
```

**Parallel Compilation**

Build scripts support configurable parallelism:

```bash
# Default parallel compilation
cmake --build . --config Release --parallel 4

# Configurable through script parameters
./build_glslang_spirv_tools.sh Release 4
```

**Artifact Management**

The CI system generates platform-specific build artifacts, enabling downstream consumption and debugging:

- Binary distributions for each platform
- Debug symbols for supported platforms
- Installation packages with proper directory structure

Sources: [.github/workflows/main.yml:29-46](), [build_glslang_spirv_tools.sh:7-19]()

# Build System and CI/CD

This document covers the build system architecture, dependency management, and continuous integration infrastructure for SPIRV-Cross. It explains how the project builds across multiple platforms, manages external dependencies, and maintains quality through automated testing pipelines.

For information about the testing infrastructure and reference shader validation, see [Testing Infrastructure](#5). For details about external tool integration, see [Dependencies and External Tools](#6.1).

## Build System Architecture

SPIRV-Cross supports multiple build systems to accommodate different development environments and integration requirements. The primary build system is CMake, with additional support for Make and GN.

```mermaid
graph TB
    subgraph "Build System Entry Points"
        A[CMakeLists.txt]
        B[Makefile]
        C[gn/BUILD.gn]
    end
    
    subgraph "Build Outputs"
        D[spirv-cross CLI]
        E[libspirv-cross-core]
        F[libspirv-cross-glsl]
        G[libspirv-cross-hlsl]
        H[libspirv-cross-msl]
        I[libspirv-cross-reflect]
        J[libspirv-cross-c]
    end
    
    subgraph "Configuration Options"
        K[SPIRV_CROSS_STATIC]
        L[SPIRV_CROSS_SHARED]
        M[SPIRV_CROSS_CLI]
        N[SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS]
        O[SPIRV_CROSS_WERROR]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> D
    C --> E
    
    K --> A
    L --> A
    M --> A
    N --> A
    O --> A
```

**CMake Configuration**

The primary CMake configuration supports flexible module building through boolean options. Key configuration variables include:

- `SPIRV_CROSS_STATIC`: Controls static library generation
- `SPIRV_CROSS_SHARED`: Controls shared library generation  
- `SPIRV_CROSS_CLI`: Controls command-line tool building
- `SPIRV_CROSS_ENABLE_TESTS`: Enables test suite compilation

**Alternative Build Systems**

The Make-based build system provides a fallback option for environments where CMake is not available, while the GN build system integrates with Google's build infrastructure.

Sources: [README.md:30-75](), [gn/BUILD.gn:17-68]()

## External Dependency Management

SPIRV-Cross relies on specific versions of external tools for compilation and testing. The dependency management system ensures reproducible builds across all platforms.

```mermaid
graph LR
    subgraph "Dependency Scripts"
        A[checkout_glslang_spirv_tools.sh]
        B[build_glslang_spirv_tools.sh]
    end
    
    subgraph "External Repositories"
        C["glslang@84581c2f"]
        D["spirv-tools@2550869"]
        E["spirv-headers@7c2f533"]
    end
    
    subgraph "Build Outputs"
        F[external/glslang-build/output]
        G[external/spirv-tools-build/output]
    end
    
    subgraph "CI Cache System"
        H[GitHub Actions Cache]
        I["Key: platform + hash(scripts)"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    
    C --> F
    D --> G
    E --> G
    
    H --> I
    I --> F
    I --> G
```

**Fixed Revision Strategy**

The build system uses fixed Git revisions for all external dependencies to ensure deterministic builds. These revisions are defined in [checkout_glslang_spirv_tools.sh:5-7]():

```bash
GLSLANG_REV=84581c2f9ec4c57775eef9794bc243b1a07c6e5f
SPIRV_TOOLS_REV=2550869855fcef23a96f67e8a9af9571c8fa1ac7
SPIRV_HEADERS_REV=7c2f5333e9c662620581361dffc327a99800bb52
```

**Caching Strategy**

The CI system implements aggressive caching to reduce build times. Cache keys incorporate both the platform identifier and content hashes of the dependency management scripts, ensuring cache invalidation when dependency versions change.

Sources: [checkout_glslang_spirv_tools.sh:1-53](), [build_glslang_spirv_tools.sh:1-29](), [.github/workflows/main.yml:29-47]()

## CI/CD Pipeline Architecture

The continuous integration pipeline implements a multi-stage build and test process across multiple platforms, with specialized mobile target support.

```mermaid
graph TB
    subgraph "Trigger Events"
        A[Push to main]
        B[Pull Request]
    end
    
    subgraph "Desktop Build Matrix"
        C[windows-latest]
        D[ubuntu-24.04]
        E[ubuntu-22.04]
        F[macos-15]
    end
    
    subgraph "Mobile Build Matrix"
        G[iOS iphoneos arm64]
        H[iOS iphonesimulator x86_64+arm64]
        I[tvOS appletvos arm64]
        J[tvOS appletvsimulator x86_64+arm64]
    end
    
    subgraph "Quality Gates"
        K[ctest Execution]
        L[REUSE License Check]
        M[Artifact Upload]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> K
    D --> K
    E --> K
    F --> K
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    K --> M
    L --> M
```

**Build Configuration**

Each platform uses standardized CMake configuration with platform-specific adaptations:

```cmake
cmake .. -DSPIRV_CROSS_WERROR=ON \
         -DSPIRV_CROSS_MISC_WARNINGS=ON \
         -DSPIRV_CROSS_SHARED=ON \
         -DCMAKE_INSTALL_PREFIX=output \
         -DCMAKE_BUILD_TYPE=Release \
         -DSPIRV_CROSS_ENABLE_TESTS=ON
```

**Mobile Platform Specialization**

Mobile builds include additional configuration for cross-compilation:

- `CMAKE_SYSTEM_NAME`: Set to iOS or tvOS
- `CMAKE_OSX_ARCHITECTURES`: Specifies target architectures
- `CMAKE_OSX_DEPLOYMENT_TARGET`: Sets minimum OS version
- `CMAKE_OSX_SYSROOT`: Points to platform-specific SDK

Sources: [.github/workflows/main.yml:1-153]()

## Cross-Platform Build Support

SPIRV-Cross maintains comprehensive cross-platform support through careful abstraction of platform-specific build requirements.

| Platform | Build System | Architecture Support | Special Requirements |
|----------|--------------|---------------------|---------------------|
| Windows | CMake + MSVC/MinGW | x86_64 | Visual Studio or MinGW-w64 |
| Linux | CMake/Make | x86_64, ARM64 | GCC 4.8+ or Clang 3.x+ |
| macOS | CMake | x86_64, ARM64 | Universal binary support |
| iOS | CMake | ARM64, x86_64 (sim) | Xcode SDK integration |
| tvOS | CMake | ARM64, x86_64 (sim) | Apple TV SDK |
| Android | CMake | ARM64, x86_64 | NDK integration |

**Compiler Requirements**

The build system enforces C++11 compatibility across all platforms. Platform-specific compiler flags are handled through CMake's built-in detection mechanisms and the GN configuration system for alternative builds.

**Exception Handling Configuration**

Both CMake and Make build systems support exception-to-assertion conversion for embedded environments:

```bash
# Make
make SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=1

# CMake  
cmake -DSPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=ON
```

Sources: [README.md:32-75](), [gn/BUILD.gn:52-67]()

## Testing Integration

The build system integrates tightly with the testing infrastructure to ensure quality across all supported configurations.

```mermaid
graph TB
    subgraph "Test Execution Scripts"
        A[test_shaders.sh]
        B[update_test_shaders.sh]
        C[test_shaders.py]
    end
    
    subgraph "Test Categories"
        D[shaders]
        E[shaders-opt]
        F[shaders-no-opt]
        G[shaders-msl]
        H[shaders-hlsl]
        I[shaders-reflection]
        J[shaders-ue4]
    end
    
    subgraph "Tool Dependencies"
        K[glslangValidator]
        L[spirv-opt]
        M[SPIRV_CROSS_PATH]
    end
    
    subgraph "CI Integration"
        N[ctest]
        O[GitHub Actions]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> A
    C --> K
    C --> L
    C --> M
    
    N --> A
    O --> N
```

**Test Script Architecture**

The [test_shaders.sh:1-32]() script orchestrates comprehensive testing across multiple shader backends:

- GLSL compilation with and without optimization
- MSL backend testing including UE4-specific shaders  
- HLSL backend validation
- Reflection API testing

**Environment Configuration**

Test execution requires proper PATH configuration to locate external tools:

```bash
export PATH="./external/glslang-build/output/bin:./external/spirv-tools-build/output/bin:.:$PATH"
```

**CI Test Execution**

The CI pipeline uses CMake's `ctest` for standardized test execution across all platforms, providing consistent reporting and failure detection.

Sources: [test_shaders.sh:1-32](), [update_test_shaders.sh:1-7](), [.github/workflows/main.yml:66-69]()

## Build Optimization and Caching

The build system implements several optimization strategies to reduce compilation times and resource usage.

**Dependency Caching**

GitHub Actions cache configuration uses content-addressable keys based on script hashes:

```yaml
key: ${{ matrix.platform }} externals ${{ hashFiles('checkout_glslang_spirv_tools.sh', 'build_glslang_spirv_tools.sh') }}
```

**Parallel Compilation**

Build scripts support configurable parallelism:

```bash
# Default parallel compilation
cmake --build . --config Release --parallel 4

# Configurable through script parameters
./build_glslang_spirv_tools.sh Release 4
```

**Artifact Management**

The CI system generates platform-specific build artifacts, enabling downstream consumption and debugging:

- Binary distributions for each platform
- Debug symbols for supported platforms
- Installation packages with proper directory structure

Sources: [.github/workflows/main.yml:29-46](), [build_glslang_spirv_tools.sh:7-19]()

---

# Page: Dependencies and External Tools

# Dependencies and External Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [GLSL.std.450.h](GLSL.std.450.h)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [gn/BUILD.gn](gn/BUILD.gn)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This document covers the external dependencies and tools required to build, test, and integrate SPIRV-Cross. For information about the build system configuration and cross-platform building, see [Cross-Platform Building](#6.2).

## Overview

SPIRV-Cross relies on several external libraries and tools to function as a shader cross-compilation system. The primary dependencies are maintained by the Khronos Group and include SPIR-V processing tools, while secondary dependencies support the build system, testing infrastructure, and platform integration.

## Core External Dependencies

### SPIR-V Ecosystem Dependencies

SPIRV-Cross integrates tightly with the Khronos SPIR-V toolchain ecosystem. These dependencies provide the foundation for SPIR-V parsing, validation, and optimization.

```mermaid
graph TB
    subgraph "External SPIR-V Ecosystem"
        A["glslang<br/>Shader Compiler"] 
        B["SPIRV-Tools<br/>Optimizer & Validator"]
        C["SPIRV-Headers<br/>Specification Headers"]
    end
    
    subgraph "SPIRV-Cross Integration"
        D["spirv_parser.cpp<br/>SPIR-V Binary Parser"]
        E["spirv.hpp / spirv.h<br/>Core SPIR-V Headers"]
        F["GLSL.std.450.h<br/>GLSL Extension Header"]
        G["test_shaders.py<br/>Test Infrastructure"]
    end
    
    subgraph "Generated Outputs"
        H["Reference Shaders<br/>SPIR-V Binaries"]
        I["Validation Results<br/>spirv-opt Output"]
        J["Test Coverage<br/>Cross-compiled Output"]
    end
    
    A --> H
    B --> I
    C --> E
    C --> F
    
    E --> D
    F --> D
    H --> G
    I --> G
    
    D --> J
    G --> J
```

**Sources:** [checkout_glslang_spirv_tools.sh:1-53](), [README.md:262-287](), [spirv.hpp:1-60](), [GLSL.std.450.h:1-115]()

#### glslang Integration

The `glslang` compiler serves as the primary tool for converting GLSL source shaders into SPIR-V binaries that SPIRV-Cross then processes. The system maintains a pinned revision to ensure reproducible builds and testing.

| Component | Purpose | Version Management |
|-----------|---------|-------------------|
| `glslangValidator` | GLSL to SPIR-V compilation | Fixed revision in checkout script |
| `glslang` library | Direct API integration (if needed) | CMake external project |
| Shader validation | Input validation for test suite | Integrated via PATH setup |

**Sources:** [checkout_glslang_spirv_tools.sh:5-23](), [test_shaders.sh:13-14]()

#### SPIRV-Tools Integration

SPIRV-Tools provides optimization and validation capabilities essential for the testing pipeline and optional preprocessing of SPIR-V inputs.

```mermaid
graph LR
    subgraph "SPIRV-Tools Components"
        A["spirv-opt<br/>Optimizer"]
        B["spirv-val<br/>Validator"] 
        C["spirv-dis<br/>Disassembler"]
        D["spirv-as<br/>Assembler"]
    end
    
    subgraph "SPIRV-Cross Testing"
        E["test_shaders.py<br/>Test Runner"]
        F["shaders/<br/>Reference Tests"]
        G["shaders-opt/<br/>Optimized Variants"]
    end
    
    subgraph "Build Integration"
        H["build_glslang_spirv_tools.sh<br/>Build Script"]
        I["external/spirv-tools-build/<br/>Build Directory"]
    end
    
    A --> E
    A --> G
    E --> F
    H --> I
    I --> A
```

**Sources:** [build_glslang_spirv_tools.sh:22-28](), [test_shaders.sh:18-19](), [.github/workflows/main.yml:29-35]()

#### SPIRV-Headers

The SPIRV-Headers repository provides the canonical SPIR-V specification headers that define opcodes, decorations, and other specification elements.

**Sources:** [checkout_glslang_spirv_tools.sh:39-49](), [spirv.hpp:47-61](), [spirv.h:53-66]()

## Build System Dependencies

### CMake Build System

CMake serves as the primary build system with support for multiple generators and platforms. The system requires CMake 3.5+ for basic functionality and utilizes modern CMake features for dependency management.

```mermaid
graph TB
    subgraph "CMake Configuration"
        A["CMakeLists.txt<br/>Root Configuration"]
        B["SPIRV_CROSS_*<br/>Build Options"]
        C["CMAKE_*<br/>Platform Variables"]
    end
    
    subgraph "External Tool Building"
        D["build_glslang_spirv_tools.sh<br/>Dependency Builder"]
        E["external/*-build/<br/>Build Directories"]
        F["external/*/output/<br/>Install Targets"]
    end
    
    subgraph "Platform Targets"
        G["Desktop Builds<br/>Windows/Linux/macOS"]
        H["Mobile Builds<br/>iOS/tvOS/Android"]
        I["Cross-compilation<br/>Architecture Variants"]
    end
    
    A --> B
    B --> C
    D --> E
    E --> F
    F --> G
    F --> H
    C --> I
```

**Sources:** [.github/workflows/main.yml:48-54](), [build_glslang_spirv_tools.sh:15-20](), [README.md:30-64]()

### Python Environment

Python 3.x is required for the test infrastructure and various automation scripts.

| Tool | Purpose | Requirements |
|------|---------|-------------|
| `test_shaders.py` | Primary test runner | Python 3.x |
| GitHub Actions | CI/CD automation | Python 3.x via setup-python |
| Build automation | Script execution | Cross-platform Python |

**Sources:** [.github/workflows/main.yml:25-27](), [test_shaders.sh:18]()

## Testing Infrastructure Dependencies

### Test Execution Pipeline

The testing system relies on a coordinated set of external tools to validate cross-compilation accuracy and performance.

```mermaid
graph TB
    subgraph "Input Generation"
        A["glslangValidator<br/>GLSL → SPIR-V"]
        B["spirv-as<br/>Assembly → SPIR-V"]
        C["Reference Shaders<br/>shaders/ directory"]
    end
    
    subgraph "Processing Pipeline"
        D["spirv-opt<br/>Optimization Pass"]
        E["SPIRV_CROSS_PATH<br/>Cross-compilation"]
        F["test_shaders.py<br/>Test Coordination"]
    end
    
    subgraph "Validation & Output"
        G["Reference Comparison<br/>--update mode"]
        H["Platform Testing<br/>MSL/HLSL/GLSL"]
        I["Performance Analysis<br/>Mali Offline Compiler"]
    end
    
    A --> D
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
```

**Sources:** [test_shaders.sh:13-31](), [README.md:473-511]()

### Platform-Specific Tool Integration

Different target platforms may require additional validation tools beyond the core SPIRV-Cross testing.

**Sources:** [README.md:550-554](), [.github/workflows/main.yml:71-138]()

## Dependency Version Management

### Pinned Revisions

SPIRV-Cross maintains specific revisions of external dependencies to ensure reproducible builds and consistent test results across different environments.

| Dependency | Current Revision | Update Frequency |
|------------|------------------|-----------------|
| glslang | `84581c2f9ec4c57775eef9794bc243b1a07c6e5f` | As needed for compatibility |
| SPIRV-Tools | `2550869855fcef23a96f67e8a9af9571c8fa1ac7` | Regular updates for features |
| SPIRV-Headers | `7c2f5333e9c662620581361dffc327a99800bb52` | Follows specification updates |

**Sources:** [checkout_glslang_spirv_tools.sh:5-7]()

### Cache Strategy

The CI system implements caching for external dependencies to reduce build times and improve reliability.

```mermaid
graph LR
    subgraph "CI Cache Strategy"
        A["Cache Key<br/>Script Hash"]
        B["external/*-build/output<br/>Built Dependencies"]
        C["Platform Matrix<br/>Per-OS Caching"]
    end
    
    subgraph "Cache Hit Flow"
        D["Restore Cache<br/>Skip Build"]
        E["Use Cached Tools<br/>PATH Setup"]
    end
    
    subgraph "Cache Miss Flow"
        F["checkout_glslang_spirv_tools.sh<br/>Download Sources"]
        G["build_glslang_spirv_tools.sh<br/>Build Dependencies"]
        H["Store Cache<br/>Save Results"]
    end
    
    A --> B
    B --> C
    A --> D
    D --> E
    A --> F
    F --> G
    G --> H
    H --> B
```

**Sources:** [.github/workflows/main.yml:29-35](), [.github/workflows/main.yml:101-107]()

## Package Manager Integration

### vcpkg Support

SPIRV-Cross provides integration with Microsoft's vcpkg package manager for simplified dependency management in Windows development environments.

**Sources:** [README.md:64-77]()

### System Package Integration

For Unix-like systems, SPIRV-Cross provides pkg-config files and CMake find modules to integrate with system package managers.

| Integration Type | Functionality | Use Case |
|-----------------|---------------|----------|
| pkg-config | `spirv-cross-c-shared.pc` | C API linking |
| CMake modules | `find_package(spirv_cross_c_shared)` | CMake projects |
| System installation | Standard library paths | Distribution packaging |

**Sources:** [README.md:216-244]()

## Build Environment Setup

### Automated Dependency Setup

The repository provides scripts for automated setup of the complete build environment including all external dependencies.

```mermaid
graph TB
    subgraph "Setup Scripts"
        A["checkout_glslang_spirv_tools.sh<br/>Download Dependencies"]
        B["build_glslang_spirv_tools.sh<br/>Build Dependencies"]
        C["test_shaders.sh<br/>Validate Setup"]
    end
    
    subgraph "Directory Structure"
        D["external/glslang/<br/>Source Code"]
        E["external/spirv-tools/<br/>Source Code"]
        F["external/*-build/<br/>Build Artifacts"]
        G["external/*/output/<br/>Install Location"]
    end
    
    subgraph "Environment Configuration"
        H["PATH Updates<br/>Tool Discovery"]
        I["SPIRV_CROSS_PATH<br/>Binary Location"]
        J["Platform Detection<br/>Build Configuration"]
    end
    
    A --> D
    A --> E
    B --> F
    F --> G
    C --> H
    H --> I
    B --> J
```

**Sources:** [checkout_glslang_spirv_tools.sh:10-52](), [build_glslang_spirv_tools.sh:15-28](), [test_shaders.sh:7-16]()

---

# Page: Cross-Platform Building

# Cross-Platform Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [GLSL.std.450.h](GLSL.std.450.h)
- [gn/BUILD.gn](gn/BUILD.gn)

</details>



## Purpose and Scope

This document covers the multi-platform build process for SPIRV-Cross, including desktop and mobile target platforms. It details the CMake-based build system, platform-specific configurations, and the continuous integration pipeline that ensures code quality across all supported platforms.

For information about external dependencies like glslang and SPIRV-Tools, see [Dependencies and External Tools](#6.1). For details about the testing infrastructure that validates these builds, see [Testing Infrastructure](#5).

## Build System Overview

SPIRV-Cross uses CMake as its primary build system with GN as an alternative option for specific integrations. The build process is designed to support multiple platforms simultaneously while maintaining consistent behavior and feature parity across targets.

### Primary Build Systems

```mermaid
graph TD
    A["CMake Build System"] --> B["Desktop Platforms"]
    A --> C["Mobile Platforms"]
    A --> D["CI/CD Pipeline"]
    
    E["GN Build System"] --> F["Chrome Integration"]
    E --> G["Fuchsia Support"]
    
    B --> H["Windows (MSVC)"]
    B --> I["Linux (GCC/Clang)"]
    B --> J["macOS (Clang)"]
    
    C --> K["iOS Device/Simulator"]
    C --> L["tvOS Device/Simulator"]
    
    D --> M["GitHub Actions"]
    M --> N["Artifact Generation"]
    M --> O["Cross-Platform Testing"]
```

**Build System Architecture**

The build system supports two primary workflows: CMake for general use and GN for specialized integrations. Each system handles platform-specific requirements while maintaining feature consistency.

Sources: [.github/workflows/main.yml:1-153](), [gn/BUILD.gn:1-69]()

## Desktop Platform Builds

Desktop builds target Windows, Linux, and macOS platforms using a unified CMake configuration with platform-specific adaptations.

### Platform Matrix

| Platform | Compiler | Architecture | CMake Generator |
|----------|----------|--------------|-----------------|
| Windows | MSVC | x64 | Visual Studio |
| Ubuntu 24.04 | GCC/Clang | x64 | Unix Makefiles |
| Ubuntu 22.04 | GCC/Clang | x64 | Unix Makefiles |
| macOS 15 | Clang | x64/ARM64 | Unix Makefiles |

### Common Build Configuration

The desktop build process follows this sequence:

```mermaid
graph LR
    A["checkout_glslang_spirv_tools.sh"] --> B["build_glslang_spirv_tools.sh"]
    B --> C["cmake configure"]
    C --> D["cmake build"]
    D --> E["cmake install"]
    E --> F["ctest execution"]
    
    G["Cache Check"] --> H{Cache Hit?}
    H -->|Yes| C
    H -->|No| A
```

**Desktop Build Pipeline**

Each desktop platform follows the same fundamental build steps, with platform-specific optimizations handled through CMake's cross-platform abstraction layer.

### Core CMake Configuration

Desktop builds use these essential CMake flags:

- `DSPIRV_CROSS_WERROR=ON` - Treat warnings as errors for code quality
- `DSPIRV_CROSS_MISC_WARNINGS=ON` - Enable additional warning checks  
- `DSPIRV_CROSS_SHARED=ON` - Build shared libraries
- `DCMAKE_BUILD_TYPE=Release` - Optimized release builds
- `DSPIRV_CROSS_ENABLE_TESTS=ON` - Include test suite
- `DCMAKE_OSX_ARCHITECTURES="x86_64;arm64"` - Universal binaries on macOS
- `DCMAKE_OSX_DEPLOYMENT_TARGET=10.15` - macOS compatibility target

Sources: [.github/workflows/main.yml:48-60]()

## Mobile Platform Builds

Mobile builds extend the desktop foundation to support iOS and tvOS platforms with architecture-specific configurations.

### Mobile Platform Matrix

```mermaid
graph TD
    A["Mobile Builds"] --> B["iOS Targets"]
    A --> C["tvOS Targets"]
    
    B --> D["iphoneos<br/>arm64"]
    B --> E["iphonesimulator<br/>x86_64;arm64"]
    
    C --> F["appletvos<br/>arm64"]
    C --> G["appletvsimulator<br/>x86_64;arm64"]
    
    H["Build Dependencies"] --> I["macOS 15 Runner"]
    H --> J["Xcode Toolchain"]
    H --> K["SDK Path Resolution"]
```

**Mobile Platform Architecture**

Mobile builds require specific SDK paths and architecture targeting, managed through CMake's iOS/tvOS support with custom deployment targets.

### Mobile-Specific Configuration

Mobile builds modify the base configuration with platform-specific settings:

- `DCMAKE_SYSTEM_NAME=${{ matrix.platform }}` - Target platform (iOS/tvOS)
- `DCMAKE_OSX_ARCHITECTURES="${{ matrix.architectures }}"` - Target architectures
- `DCMAKE_OSX_DEPLOYMENT_TARGET=13.0` - Minimum OS version support
- `DCMAKE_OSX_SYSROOT=\`xcodebuild -version -sdk ${{ matrix.sdk }} Path\`` - SDK path resolution
- `DBUILD_SHARED_LIBS=OFF` - Static linking for mobile deployment

The mobile build process requires dependency builds to complete first, ensuring stability before expensive iOS builds execute.

Sources: [.github/workflows/main.yml:71-137]()

## Build Configuration Options

SPIRV-Cross provides extensive CMake configuration options to customize builds for different use cases and deployment scenarios.

### Core Configuration Categories

| Category | Options | Purpose |
|----------|---------|---------|
| Code Quality | `SPIRV_CROSS_WERROR`, `SPIRV_CROSS_MISC_WARNINGS` | Enforce coding standards |
| Library Type | `SPIRV_CROSS_SHARED`, `BUILD_SHARED_LIBS` | Control linkage behavior |
| Testing | `SPIRV_CROSS_ENABLE_TESTS` | Include test infrastructure |
| Platform | `CMAKE_SYSTEM_NAME`, `CMAKE_OSX_*` | Target specific platforms |
| Optimization | `CMAKE_BUILD_TYPE` | Control optimization level |

### GN Alternative Configuration

The GN build system provides an alternative for projects requiring Ninja-based builds:

```mermaid
graph LR
    A["spirv_cross_public config"] --> B["Include Directories"]
    A --> C["Preprocessor Defines"]
    
    D["spirv_cross_sources"] --> E["Source File List"]
    D --> F["Compiler Flags"]
    D --> G["Platform Conditionals"]
    
    H["Platform Detection"] --> I{is_win?}
    I -->|No| J["-fno-exceptions"]
    I -->|Yes| K["Default Flags"]
    
    L["Compiler Detection"] --> M{is_clang?}
    M -->|Yes| N["Clang-specific Warnings"]
```

**GN Build Configuration**

The GN system provides fine-grained control over compilation flags and supports integration with Chrome and Fuchsia build systems.

Key GN configuration elements:
- `spirv_cross_public` config defines include paths and preprocessor settings
- `spirv_cross_sources` target lists all core source files
- Platform-specific flags disable exceptions on non-Windows platforms
- Clang-specific warning suppressions maintain code compatibility

Sources: [gn/BUILD.gn:17-68]()

## CI/CD Pipeline Integration

The continuous integration system orchestrates cross-platform builds through GitHub Actions, ensuring consistent behavior across all supported platforms.

### Pipeline Architecture

```mermaid
graph TD
    A["GitHub Actions Trigger"] --> B["Build Job Matrix"]
    A --> C["Mobile Build Dependencies"]
    A --> D["License Compliance Check"]
    
    B --> E["windows-latest"]
    B --> F["ubuntu-24.04"]
    B --> G["ubuntu-22.04"] 
    B --> H["macos-15"]
    
    C --> I["iOS Builds"]
    C --> J["tvOS Builds"]
    
    K["External Dependencies"] --> L["glslang Cache"]
    K --> M["SPIRV-Tools Cache"]
    L --> N["Cache Key Generation"]
    M --> N
    
    O["Build Artifacts"] --> P["Platform Binaries"]
    O --> Q["Test Results"]
    O --> R["Installation Packages"]
```

**CI/CD Pipeline Flow**

The pipeline uses job dependencies to optimize build times, with mobile builds depending on successful desktop builds and intelligent caching for external dependencies.

### Caching Strategy

The CI system implements sophisticated caching for external dependencies:

- **Cache Key**: Combines platform identifier with content hashes of dependency scripts
- **Cache Path**: `external/*-build/output` containing built glslang and SPIRV-Tools
- **Cache Scope**: Platform-specific to account for toolchain differences
- **Invalidation**: Automatic when dependency build scripts change

### Artifact Management

Each successful build generates platform-specific artifacts:
- Binary executables and libraries
- Installation packages with headers and documentation
- Platform-specific naming for easy identification
- Retention policies aligned with development workflow needs

Sources: [.github/workflows/main.yml:29-137](), [.github/workflows/main.yml:139-151]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [main.cpp](main.cpp)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This page provides comprehensive documentation for SPIRV-Cross APIs, covering both the C++ and C interfaces for shader cross-compilation. SPIRV-Cross offers programmatic access to convert SPIR-V bytecode into various target shader languages including GLSL, HLSL, Metal Shading Language (MSL), and reflection data.

For detailed C++ class documentation, see [C++ API](#7.1). For C wrapper functions and data structures, see [C API](#7.2). For build system integration and command-line usage, see [Build System and CI/CD](#6).

## API Architecture Overview

SPIRV-Cross provides two primary API interfaces: a native C++ API and a C wrapper API designed for foreign language bindings. Both APIs follow a similar compilation pipeline but differ in their interface design and memory management approaches.

```mermaid
graph TB
    subgraph "SPIR-V Input"
        A["SPIR-V Bytecode"]
        B["std::vector<uint32_t>"]
    end
    
    subgraph "C++ API Layer"
        C["Parser"]
        D["ParsedIR"]
        E["Compiler"]
        F["CompilerGLSL"]
        G["CompilerMSL"] 
        H["CompilerHLSL"]
        I["CompilerReflect"]
    end
    
    subgraph "C API Layer"
        J["spvc_context"]
        K["spvc_parser"]
        L["spvc_parsed_ir"]
        M["spvc_compiler"]
    end
    
    subgraph "Output"
        N["GLSL Source"]
        O["MSL Source"]
        P["HLSL Source"]
        Q["JSON Reflection"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
    E --> I
    
    F --> N
    G --> O
    H --> P
    I --> Q
    
    J --> K
    K --> L
    L --> M
    M --> N
    M --> O
    M --> P
    M --> Q
```

Sources: [spirv_cross.hpp:157-330](), [spirv_cross_c.h:66-150](), [spirv_parser.hpp:32-50]()

## Core Data Structures

The SPIRV-Cross API is built around several fundamental data structures that represent shader resources, compilation options, and intermediate representations.

### Resource Discovery and Reflection

```mermaid
graph LR
    subgraph "Shader Analysis"
        A["ShaderResources"]
        B["Resource"]
        C["BuiltInResource"]
        D["CombinedImageSampler"]
    end
    
    subgraph "Resource Types"
        E["uniform_buffers"]
        F["storage_buffers"]
        G["stage_inputs"]
        H["stage_outputs"]
        I["sampled_images"]
        J["storage_images"]
    end
    
    subgraph "Resource Properties"
        K["id"]
        L["type_id"]
        M["base_type_id"]
        N["name"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> K
    B --> L
    B --> M
    B --> N
    
    A --> B
    A --> C
    A --> D
```

Sources: [spirv_cross.hpp:36-112](), [spirv_cross.hpp:114-137]()

The `ShaderResources` structure contains categorized lists of all shader resources discovered during compilation. Each `Resource` provides SPIR-V IDs, type information, and naming data that can be used for pipeline layout creation and reflection.

| Structure | Purpose | Key Members |
|-----------|---------|-------------|
| `ShaderResources` | Container for all discovered resources | `uniform_buffers`, `storage_buffers`, `stage_inputs`, `sampled_images` |
| `Resource` | Individual resource description | `id`, `type_id`, `base_type_id`, `name` |
| `BuiltInResource` | Built-in variable information | `builtin`, `value_type_id`, `resource` |
| `CombinedImageSampler` | Combined sampler mapping | `combined_id`, `image_id`, `sampler_id` |

## Compilation Pipeline

The compilation process follows a consistent pattern across all language backends, with three main phases: parsing, analysis, and code generation.

```mermaid
graph TD
    subgraph "Phase 1: Parsing"
        A["SPIR-V Input"] --> B["Parser::parse()"]
        B --> C["ParsedIR"]
    end
    
    subgraph "Phase 2: Analysis"
        C --> D["get_shader_resources()"]
        D --> E["analyze_image_and_sampler_usage()"]
        E --> F["build_function_control_flow_graphs()"]
        F --> G["update_active_builtins()"]
    end
    
    subgraph "Phase 3: Code Generation"
        G --> H{"Target Language"}
        H -->|GLSL| I["CompilerGLSL::compile()"]
        H -->|MSL| J["CompilerMSL::compile()"]
        H -->|HLSL| K["CompilerHLSL::compile()"]
        H -->|Reflect| L["CompilerReflect::compile()"]
    end
    
    subgraph "Output"
        I --> M["GLSL String"]
        J --> N["MSL String"]  
        K --> O["HLSL String"]
        L --> P["JSON String"]
    end
```

Sources: [spirv_cross.cpp:37-76](), [spirv_glsl.cpp:672-751](), [spirv_msl.cpp:39-57]()

### Basic C++ Compilation Example

```cpp
// Parse SPIR-V
std::vector<uint32_t> spirv = read_spirv_file("shader.spv");
CompilerGLSL glsl(spirv);

// Configure options
CompilerGLSL::Options options;
options.version = 450;
options.vulkan_semantics = true;
glsl.set_common_options(options);

// Get resource information
ShaderResources resources = glsl.get_shader_resources();

// Compile to GLSL
std::string source = glsl.compile();
```

Sources: [main.cpp:244-266](), [spirv_glsl.hpp:207-241]()

## Language-Specific Compiler Classes

Each target language has a specialized compiler class that inherits from the base `Compiler` class, providing language-specific options and optimizations.

```mermaid
graph TB
    subgraph "Compiler Hierarchy"
        A["Compiler"]
        B["CompilerGLSL"]
        C["CompilerMSL"]
        D["CompilerHLSL"]
        E["CompilerReflect"]
        F["CompilerCPP"]
    end
    
    subgraph "Key Methods"
        G["compile()"]
        H["get_shader_resources()"]
        I["set_decoration()"]
        J["get_name()"]
    end
    
    subgraph "Language Options"
        K["CompilerGLSL::Options"]
        L["CompilerMSL::Options"]
        M["CompilerHLSL::Options"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> K
    C --> L
    D --> M
```

Sources: [spirv_cross.hpp:157-400](), [spirv_glsl.hpp:75-193](), [spirv_msl.hpp:291-580](), [spirv_hlsl.hpp:32-250]()

### Compiler Class Responsibilities

| Class | Purpose | Key Features |
|-------|---------|-------------|
| `Compiler` | Base functionality | Resource discovery, decoration management, name resolution |
| `CompilerGLSL` | OpenGL/Vulkan GLSL | Version targeting, extension management, vertex attribute handling |
| `CompilerMSL` | Metal Shading Language | Resource binding, argument buffers, platform-specific optimizations |
| `CompilerHLSL` | DirectX HLSL | Register allocation, semantic mapping, shader model targeting |
| `CompilerReflect` | JSON metadata | Complete reflection data export for external tools |

## C API Design

The C API provides a stable, foreign function interface (FFI) compatible wrapper around the C++ implementation. It uses opaque handles and explicit memory management to ensure ABI stability.

```mermaid
graph LR
    subgraph "C API Objects"
        A["spvc_context"]
        B["spvc_parser"]
        C["spvc_parsed_ir"]
        D["spvc_compiler"]
        E["spvc_resources"]
    end
    
    subgraph "C++ Implementation"
        F["Context"]
        G["Parser"]
        H["ParsedIR"]
        I["Compiler*"]
        J["ShaderResources"]
    end
    
    subgraph "Memory Management"
        K["spvc_context_create()"]
        L["spvc_context_destroy()"]
        M["Automatic cleanup"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    
    K --> A
    L --> M
```

Sources: [spirv_cross_c.h:112-200](), [spirv_cross_c.cpp:80-150]()

### C API Usage Pattern

The C API follows a consistent pattern of context creation, object allocation, operation, and cleanup:

```c
spvc_context context = NULL;
spvc_parsed_ir ir = NULL;
spvc_compiler compiler = NULL;

// Create context
spvc_context_create(&context);

// Parse SPIR-V
spvc_context_parse_spirv(context, spirv, word_count, &ir);

// Create compiler
spvc_context_create_compiler(context, SPVC_BACKEND_GLSL, ir, 
                           SPVC_CAPTURE_MODE_TAKE_OWNERSHIP, &compiler);

// Configure and compile
const char* source = NULL;
spvc_compiler_compile(compiler, &source);

// Cleanup (automatic via context)
spvc_context_destroy(context);
```

Sources: [spirv_cross_c.h:400-500](), [spirv_cross_c.cpp:200-300]()

## Error Handling and Diagnostics

SPIRV-Cross provides comprehensive error handling through both exception-based (C++) and return-code-based (C) mechanisms.

### C++ Exception Model

The C++ API uses standard exceptions for error reporting, with specific exception types for different error categories:

- Parse errors during SPIR-V processing
- Compilation errors during code generation  
- Invalid API usage errors
- Resource binding conflicts

Sources: [spirv_cross_error_handling.hpp:25-50]()

### C API Error Handling

The C API uses return codes and context-based error reporting:

```c
spvc_result result = spvc_compiler_compile(compiler, &source);
if (result != SPVC_SUCCESS) {
    const char* error = spvc_context_get_last_error_string(context);
    printf("Compilation failed: %s\n", error);
}
```

Sources: [spirv_cross_c.h:70-100](), [spirv_cross_c.cpp:112-150]()

## Resource Binding and Decoration Management

SPIRV-Cross provides extensive APIs for managing resource bindings and SPIR-V decorations, essential for pipeline layout creation and cross-platform compatibility.

```mermaid
graph TB
    subgraph "Decoration Management"
        A["set_decoration()"]
        B["get_decoration()"]
        C["unset_decoration()"]
        D["has_decoration()"]
    end
    
    subgraph "Resource Binding"
        E["MSLResourceBinding"]
        F["HLSLResourceBinding"]
        G["add_msl_resource_binding()"]
        H["add_hlsl_resource_binding()"]
    end
    
    subgraph "Specialization"
        I["SpecializationConstant"]
        J["get_specialization_constants()"]
        K["set_scalar_constant()"]
    end
    
    A --> E
    B --> F
    G --> E
    H --> F
    
    I --> J
    J --> K
```

Sources: [spirv_cross.hpp:184-250](), [spirv_msl.hpp:105-115](), [spirv_hlsl.hpp:88-130]()

The decoration and binding APIs allow fine-grained control over shader resource mapping, enabling optimal performance across different graphics APIs and hardware platforms.

---

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)

</details>



This document covers the C++ API for integrating SPIRV-Cross into applications that need to cross-compile SPIR-V bytecode to various target shading languages. The C++ API provides the core functionality through a set of compiler classes that handle parsing, analysis, and code generation.

For information about the C API wrapper, see [C API](#7.2). For details about specific target language backends, see [Target Language Backends](#3).

## Core Architecture

SPIRV-Cross implements a multi-stage compilation pipeline using an object-oriented design centered around compiler classes. The architecture separates parsing, intermediate representation, and target-specific code generation into distinct phases.

```mermaid
graph TB
    subgraph "Input Layer"
        A["SPIR-V Binary<br/>(vector&lt;uint32_t&gt;)"]
        B["Raw Data<br/>(uint32_t*, size_t)"]
        C["ParsedIR<br/>(move/copy)"]
    end
    
    subgraph "Core Classes"
        D["Parser"]
        E["ParsedIR"]
        F["Compiler<br/>(base class)"]
    end
    
    subgraph "Backend Compilers"
        G["CompilerGLSL"]
        H["CompilerMSL"]
        I["CompilerHLSL"]
        J["CompilerCPP"]
        K["CompilerReflect"]
    end
    
    subgraph "Output"
        L["GLSL Source"]
        M["MSL Source"]
        N["HLSL Source"]
        O["C++ Source"]
        P["JSON Reflection"]
    end
    
    A --> D
    B --> D
    C --> F
    D --> E
    E --> F
    
    F --> G
    G --> H
    G --> I
    G --> J
    F --> K
    
    G --> L
    H --> M
    I --> N
    J --> O
    K --> P
```

Sources: [spirv_cross.hpp:157-179](), [spirv_glsl.hpp:75](), [spirv_msl.hpp:291](), [spirv_hlsl.hpp:130]()

## Class Hierarchy

The compiler classes follow a clear inheritance pattern where `CompilerGLSL` serves as the base for most target-specific compilers, while `Compiler` provides the fundamental parsing and IR management functionality.

```mermaid
graph TD
    A["Compiler<br/>(spirv_cross.hpp)"] --> B["CompilerGLSL<br/>(spirv_glsl.hpp)"]
    B --> C["CompilerMSL<br/>(spirv_msl.hpp)"]
    B --> D["CompilerHLSL<br/>(spirv_hlsl.hpp)"]
    B --> E["CompilerCPP<br/>(spirv_cpp.hpp)"]
    A --> F["CompilerReflect<br/>(spirv_reflect.hpp)"]
    
    subgraph "Key Methods"
        G["compile()"]
        H["get_shader_resources()"]
        I["set_decoration()"]
        J["get_type()"]
    end
    
    A --> G
    A --> H
    A --> I
    A --> J
```

Sources: [spirv_cross.hpp:157](), [spirv_glsl.hpp:75](), [spirv_msl.hpp:291](), [spirv_hlsl.hpp:130](), [spirv_cpp.hpp:25]()

## Basic Usage Pattern

The typical usage involves creating a compiler instance, optionally configuring options, and calling `compile()` to generate target source code.

### Constructor Options

All compiler classes support multiple constructor patterns for different input scenarios:

| Constructor | Purpose | Source Location |
|-------------|---------|-----------------|
| `Compiler(std::vector<uint32_t>)` | Most common - takes ownership of SPIR-V data | [spirv_cross.hpp:166]() |
| `Compiler(const uint32_t*, size_t)` | Raw pointer interface for external data | [spirv_cross.hpp:167]() |
| `Compiler(const ParsedIR&)` | Copy from existing parsed IR | [spirv_cross.hpp:171]() |
| `Compiler(ParsedIR&&)` | Move from existing parsed IR | [spirv_cross.hpp:172]() |

### Compilation Flow

```mermaid
graph LR
    A["Create Compiler"] --> B["Set Options<br/>(optional)"]
    B --> C["Configure Resources<br/>(optional)"]
    C --> D["compile()"]
    D --> E["std::string<br/>(generated source)"]
    
    subgraph "Configuration Examples"
        F["CompilerGLSL::Options"]
        G["MSLResourceBinding"]
        H["HLSLResourceBinding"]
    end
    
    B --> F
    C --> G
    C --> H
```

Sources: [spirv_glsl.cpp:672-751](), [spirv_msl.cpp:39-57](), [spirv_hlsl.cpp:388-394]()

## Input and Output Management

### SPIR-V Input Processing

The `Parser` class handles SPIR-V bytecode validation and conversion to the internal `ParsedIR` representation. This separation allows for reusing parsed IR across multiple compiler instances.

```mermaid
graph TB
    subgraph "Parser Operations"
        A["Parser(spirv_data)"] --> B["parse()"]
        B --> C["get_parsed_ir()"]
    end
    
    subgraph "ParsedIR Contents"
        D["spirv: vector&lt;uint32_t&gt;"]
        E["ids: ObjectPoolGroup"]
        F["meta: unordered_map"]
        G["declared_capabilities"]
        H["addressing_model"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    
    subgraph "ID Types"
        I["SPIRType"]
        J["SPIRVariable"]
        K["SPIRFunction"]
        L["SPIRConstant"]
    end
    
    E --> I
    E --> J
    E --> K
    E --> L
```

Sources: [spirv_parser.hpp:32-47](), [spirv_cross_parsed_ir.hpp:33-82](), [spirv_common.hpp:355-372]()

### Output Generation

Each compiler backend implements the virtual `compile()` method to generate target-specific source code. The process involves multiple passes with potential recompilation for optimization.

Sources: [spirv_cross.cpp:73-76](), [spirv_glsl.cpp:672-751]()

## Configuration and Options

### Compiler-Specific Options

Each target compiler provides an `Options` struct for configuration:

| Compiler | Options Structure | Key Settings |
|----------|------------------|--------------|
| `CompilerGLSL` | `CompilerGLSL::Options` | `version`, `es`, `vulkan_semantics` |
| `CompilerMSL` | `CompilerMSL::Options` | `platform`, `msl_version`, `argument_buffers` |
| `CompilerHLSL` | `CompilerHLSL::Options` | `shader_model`, `point_size_compat` |

### Resource Binding Configuration

Target-specific resource binding structures map SPIR-V descriptors to platform conventions:

```mermaid
graph TB
    subgraph "MSL Resource Binding"
        A["MSLResourceBinding"]
        A1["stage: ExecutionModel"]
        A2["desc_set: uint32_t"]
        A3["binding: uint32_t"] 
        A4["msl_buffer: uint32_t"]
        A5["msl_texture: uint32_t"]
        A6["msl_sampler: uint32_t"]
        
        A --> A1
        A --> A2
        A --> A3
        A --> A4
        A --> A5
        A --> A6
    end
    
    subgraph "HLSL Resource Binding"
        B["HLSLResourceBinding"]
        B1["stage: ExecutionModel"]
        B2["desc_set: uint32_t"]
        B3["binding: uint32_t"]
        B4["cbv: Binding"]
        B5["srv: Binding"]
        B6["uav: Binding"]
        
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        B --> B5
        B --> B6
    end
```

Sources: [spirv_msl.hpp:105-115](), [spirv_hlsl.hpp:88-104]()

## Resource Reflection

The reflection system provides introspection into shader resources, built-ins, and type information without full compilation.

### Shader Resources

The `get_shader_resources()` method returns a comprehensive view of all shader resources:

```mermaid
graph TD
    subgraph "ShaderResources Structure"
        A["ShaderResources"]
        B["uniform_buffers"]
        C["storage_buffers"]
        D["stage_inputs"]
        E["stage_outputs"]
        F["sampled_images"]
        G["storage_images"]
        H["push_constant_buffers"]
        I["builtin_inputs"]
        J["builtin_outputs"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    subgraph "Resource Information"
        K["id: uint32_t"]
        L["type_id: TypeID"]
        M["base_type_id: TypeID"]
        N["name: string"]
    end
    
    B --> K
    B --> L
    B --> M
    B --> N
```

### Type System Integration

The reflection system integrates with SPIRV-Cross's type system for detailed type analysis:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_type(TypeID)` | Get type information | `const SPIRType&` |
| `get_name(ID)` | Get OpName identifier | `const std::string&` |
| `get_decoration(ID, Decoration)` | Get decoration value | `uint32_t` |
| `get_member_decoration(TypeID, uint32_t, Decoration)` | Get struct member decoration | `uint32_t` |

Sources: [spirv_cross.hpp:86-112](), [spirv_cross.hpp:182-193](), [spirv_cross.cpp:315-338]()

## Memory Management

SPIRV-Cross employs custom container types and object pooling for performance optimization during compilation.

### Custom Containers

The library uses specialized container types optimized for shader compilation workloads:

```mermaid
graph TD
    subgraph "Container System"
        A["SmallVector&lt;T,N&gt;<br/>(spirv_cross_containers.hpp)"]
        B["ObjectPool&lt;T&gt;<br/>(object pooling)"]
        C["StringStream&lt;&gt;<br/>(efficient string building)"]
        D["Bitset<br/>(decoration flags)"]
    end
    
    subgraph "Usage Patterns"
        E["Stack optimization<br/>for small collections"]
        F["Reduced allocations<br/>for repeated compilation"]
        G["Efficient IR manipulation"]
        H["Fast bit operations"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

### Object Pool Management

The `ParsedIR` uses object pools for different SPIR-V entity types, providing efficient allocation and type-safe access:

Sources: [spirv_cross_containers.hpp](), [spirv_cross_parsed_ir.cpp:33-50](), [spirv_common.hpp:70-187]()

## Error Handling

The C++ API uses exceptions for error reporting, with the option to compile with assertions instead for embedded environments.

Key exception types and error scenarios:
- Parse errors from malformed SPIR-V
- Unsupported feature combinations  
- Invalid resource binding configurations
- Type system inconsistencies

The `SPIRV_CROSS_THROW` macro abstracts between exception throwing and assertion failure based on build configuration.

Sources: [spirv_cross_error_handling.hpp](), [spirv_cross.cpp:311](), [main.cpp:55-63]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [main.cpp](main.cpp)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [spirv_common.hpp](spirv_common.hpp)
- [spirv_cpp.cpp](spirv_cpp.cpp)
- [spirv_cpp.hpp](spirv_cpp.hpp)
- [spirv_cross.cpp](spirv_cross.cpp)
- [spirv_cross.hpp](spirv_cross.hpp)
- [spirv_cross_c.cpp](spirv_cross_c.cpp)
- [spirv_cross_c.h](spirv_cross_c.h)
- [spirv_cross_parsed_ir.cpp](spirv_cross_parsed_ir.cpp)
- [spirv_cross_parsed_ir.hpp](spirv_cross_parsed_ir.hpp)
- [spirv_glsl.cpp](spirv_glsl.cpp)
- [spirv_glsl.hpp](spirv_glsl.hpp)
- [spirv_hlsl.cpp](spirv_hlsl.cpp)
- [spirv_hlsl.hpp](spirv_hlsl.hpp)
- [spirv_msl.cpp](spirv_msl.cpp)
- [spirv_msl.hpp](spirv_msl.hpp)
- [spirv_parser.cpp](spirv_parser.cpp)
- [spirv_parser.hpp](spirv_parser.hpp)
- [spirv_reflect.cpp](spirv_reflect.cpp)
- [spirv_reflect.hpp](spirv_reflect.hpp)
- [test_shaders.py](test_shaders.py)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This document covers the stable C API wrapper provided by SPIRV-Cross for foreign language bindings. The C API provides a C89-compatible interface that wraps the core C++ functionality, enabling integration with languages that cannot directly consume C++ APIs.

For information about the underlying C++ compiler classes, see [C++ API](#7.1). For details about specific shader language backends, see [Target Language Backends](#3).

## Purpose and Architecture

The C API serves as a stable ABI layer that abstracts the C++ implementation details while providing access to all major SPIRV-Cross functionality. It uses opaque pointer types and explicit resource management to ensure compatibility across different programming environments.

```mermaid
graph TB
    subgraph "Language Bindings"
        A["Python"] 
        B["C#"]
        C["Rust"]
        D["JavaScript"]
    end
    
    subgraph "C API Layer"
        E["spvc_context"]
        F["spvc_compiler"] 
        G["spvc_parsed_ir"]
        H["spvc_resources"]
    end
    
    subgraph "C++ Core"
        I["CompilerGLSL"]
        J["CompilerMSL"] 
        K["CompilerHLSL"]
        L["Compiler"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> I
    F --> I
    F --> J
    F --> K
    G --> L
    H --> L
    
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

**C API Architecture Overview**

Sources: [spirv_cross_c.h:1-70](), [spirv_cross_c.cpp:77-115]()

## Core API Components

The C API is built around several key opaque types that manage the compilation pipeline:

| Type | Purpose | Lifetime |
|------|---------|----------|
| `spvc_context` | Root context managing allocations and errors | Entire API session |
| `spvc_parsed_ir` | Parsed SPIR-V intermediate representation | Until compilation complete |
| `spvc_compiler` | Backend-specific compiler instance | During compilation |
| `spvc_resources` | Reflected shader resource information | After successful compilation |

```mermaid
graph LR
    subgraph "Context Management"
        A["spvc_context_create"]
        B["spvc_context_destroy"]
        C["spvc_context_get_last_error_string"]
    end
    
    subgraph "IR Parsing"
        D["spvc_context_parse_spirv"]
        E["spvc_parsed_ir_get_*"]
        F["spvc_parsed_ir_set_*"]
    end
    
    subgraph "Compiler Creation"
        G["spvc_context_create_compiler"]
        H["spvc_compiler_get_*_options"]
        I["spvc_compiler_set_*_options"]
    end
    
    subgraph "Compilation"
        J["spvc_compiler_compile"]
        K["spvc_compiler_get_resources"]
        L["spvc_compiler_get_*_decoration"]
    end
    
    A --> D
    D --> G
    G --> J
    J --> K
    
    style A fill:#e1f5fe
    style D fill:#f3e5f5
    style G fill:#fff3e0
    style J fill:#e8f5e8
```

**Core API Function Categories**

Sources: [spirv_cross_c.h:70-200](), [spirv_cross_c.cpp:200-500]()

## Compilation Workflow

The typical compilation workflow follows a structured pipeline from SPIR-V input to target language output:

```mermaid
flowchart TD
    A["spvc_context_create"] --> B["spvc_context_parse_spirv"]
    B --> C["spvc_context_create_compiler"]
    C --> D{"Backend Type?"}
    
    D -->|GLSL| E["spvc_compiler_get_glsl_options"]
    D -->|MSL| F["spvc_compiler_get_msl_options"] 
    D -->|HLSL| G["spvc_compiler_get_hlsl_options"]
    
    E --> H["spvc_compiler_set_glsl_options"]
    F --> I["spvc_compiler_set_msl_options"]
    G --> J["spvc_compiler_set_hlsl_options"]
    
    H --> K["spvc_compiler_compile"]
    I --> K
    J --> K
    
    K --> L["spvc_compiler_get_resources"]
    L --> M["Access compiled shader string"]
    M --> N["spvc_context_destroy"]
    
    style A fill:#ffcdd2
    style K fill:#c8e6c9
    style N fill:#ffcdd2
```

**Compilation Pipeline Flow**

Each backend type (`spvc_backend`) maps to specific option structures:
- `SPVC_BACKEND_GLSL` → `spvc_compiler_options_glsl`
- `SPVC_BACKEND_MSL` → `spvc_compiler_options_msl`  
- `SPVC_BACKEND_HLSL` → `spvc_compiler_options_hlsl`

Sources: [spirv_cross_c.h:300-400](), [spirv_cross_c.cpp:800-1200]()

## Backend-Specific Functionality

The C API provides backend-specific configuration through dedicated option structures and functions:

### GLSL Backend
```c
spvc_compiler_options_glsl options;
spvc_compiler_get_glsl_options(compiler, &options);
spvc_glsl_options_set_version(options, 450);
spvc_glsl_options_set_es(options, SPVC_FALSE);
```

### MSL Backend  
```c
spvc_compiler_options_msl options;
spvc_compiler_get_msl_options(compiler, &options);
spvc_msl_options_set_msl_version(options, 20000); // MSL 2.0
spvc_msl_options_set_platform(options, SPVC_MSL_PLATFORM_MACOS);
```

### HLSL Backend
```c
spvc_compiler_options_hlsl options;  
spvc_compiler_get_hlsl_options(compiler, &options);
spvc_hlsl_options_set_shader_model(options, 50);
```

```mermaid
graph TB
    subgraph "Backend Options"
        A["spvc_compiler_options_glsl"]
        B["spvc_compiler_options_msl"]
        C["spvc_compiler_options_hlsl"]
    end
    
    subgraph "Option Setters"
        D["spvc_glsl_options_set_*"]
        E["spvc_msl_options_set_*"]
        F["spvc_hlsl_options_set_*"]
    end
    
    subgraph "C++ Implementation"
        G["CompilerGLSL::Options"]
        H["CompilerMSL::Options"]
        I["CompilerHLSL::Options"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
    
    style A fill:#e3f2fd
    style B fill:#f3e5f5
    style C fill:#fff3e0
```

**Backend Option Mapping**

Sources: [spirv_cross_c.h:600-800](), [spirv_cross_c.cpp:1500-2500]()

## Memory Management and Error Handling

The C API uses a centralized memory management strategy through the `spvc_context` to ensure proper cleanup and error reporting:

```mermaid
graph TB
    subgraph "Context Memory Pool"
        A["spvc_context_s"]
        B["allocations: SmallVector"]
        C["last_error: string"]
    end
    
    subgraph "Allocation Types"
        D["StringAllocation"]
        E["TemporaryBuffer<T>"]
        F["ScratchMemoryAllocation"]
    end
    
    subgraph "Cleanup Strategy"
        G["spvc_context_destroy"]
        H["Automatic cleanup of all allocations"]
        I["RAII through unique_ptr"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> F
    
    G --> H
    H --> I
    
    style A fill:#ffcdd2
    style G fill:#c8e6c9
```

**Memory Management Architecture**

All temporary allocations are tracked in the context's allocation pool and automatically cleaned up when the context is destroyed. Error strings are allocated using `StringAllocation` and remain valid until the next error or context destruction.

Sources: [spirv_cross_c.cpp:80-115](), [spirv_cross_c.cpp:115-150]()

## Resource Reflection

The C API provides comprehensive reflection capabilities for examining shader resources:

```c
spvc_resources resources;
spvc_compiler_get_resources(compiler, &resources);

const spvc_reflected_resource *uniform_buffers;
size_t count;
spvc_resources_get_resource_list_for_type(
    resources, SPVC_RESOURCE_TYPE_UNIFORM_BUFFER, 
    &uniform_buffers, &count);
```

Resource types include:
- `SPVC_RESOURCE_TYPE_UNIFORM_BUFFER`
- `SPVC_RESOURCE_TYPE_STORAGE_BUFFER`  
- `SPVC_RESOURCE_TYPE_STAGE_INPUT`
- `SPVC_RESOURCE_TYPE_STAGE_OUTPUT`
- `SPVC_RESOURCE_TYPE_SAMPLED_IMAGE`
- `SPVC_RESOURCE_TYPE_STORAGE_IMAGE`

Each resource provides:
- `id` - SPIR-V ID of the resource
- `base_type_id` - Type ID for reflection
- `type_id` - Full type including arrays/pointers
- `name` - Resource name from OpName

Sources: [spirv_cross_c.h:400-500](), [spirv_cross_c.cpp:2500-3000]()

## Error Handling Patterns

The C API uses return codes and context-stored error messages for robust error handling:

```c
spvc_result result = spvc_compiler_compile(compiler, &source);
if (result != SPVC_SUCCESS) {
    const char* error = spvc_context_get_last_error_string(context);
    fprintf(stderr, "Compilation failed: %s\n", error);
    return -1;
}
```

All API functions return `spvc_result` with these possible values:
- `SPVC_SUCCESS` 
- `SPVC_ERROR_INVALID_SPIRV`
- `SPVC_ERROR_UNSUPPORTED_SPIRV` 
- `SPVC_ERROR_OUT_OF_MEMORY`
- `SPVC_ERROR_INVALID_ARGUMENT`

The implementation uses exception handling macros `SPVC_BEGIN_SAFE_SCOPE` and `SPVC_END_SAFE_SCOPE` to translate C++ exceptions into error codes.

Sources: [spirv_cross_c.h:80-120](), [spirv_cross_c.cpp:60-76]()