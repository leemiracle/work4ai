<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/SPIRV-Cross · page 1 Overview · fetched 2026-11-16 -->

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

