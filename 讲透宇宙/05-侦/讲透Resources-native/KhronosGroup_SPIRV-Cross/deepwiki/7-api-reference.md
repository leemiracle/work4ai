<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/SPIRV-Cross · page 7 API Reference · fetched 2026-11-16 -->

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

