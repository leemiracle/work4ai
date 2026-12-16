<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/SPIRV-Cross · page 2 Core Architecture · fetched 2026-11-16 -->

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

