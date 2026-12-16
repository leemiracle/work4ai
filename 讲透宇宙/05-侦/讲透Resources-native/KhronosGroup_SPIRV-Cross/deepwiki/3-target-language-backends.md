<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/SPIRV-Cross · page 3 Target Language Backends · fetched 2026-11-16 -->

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

