<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 6 Interfaces · fetched 2026-11-17 -->

# Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/CInterface/spirv_c_interface.cpp](SPIRV/CInterface/spirv_c_interface.cpp)
- [SPIRV/GlslangToSpv.h](SPIRV/GlslangToSpv.h)
- [SPIRV/Logger.cpp](SPIRV/Logger.cpp)
- [SPIRV/Logger.h](SPIRV/Logger.h)
- [SPIRV/SpvTools.cpp](SPIRV/SpvTools.cpp)
- [SPIRV/SpvTools.h](SPIRV/SpvTools.h)
- [SPIRV/disassemble.h](SPIRV/disassemble.h)
- [SPIRV/doc.h](SPIRV/doc.h)
- [StandAlone/StandAlone.cpp](StandAlone/StandAlone.cpp)
- [Test/100.frag](Test/100.frag)
- [Test/300.frag](Test/300.frag)
- [Test/300.vert](Test/300.vert)
- [Test/310.comp](Test/310.comp)
- [Test/310.frag](Test/310.frag)
- [Test/310.vert](Test/310.vert)
- [Test/baseResults/100.frag.out](Test/baseResults/100.frag.out)
- [Test/baseResults/300.frag.out](Test/baseResults/300.frag.out)
- [Test/baseResults/300.vert.out](Test/baseResults/300.vert.out)
- [Test/baseResults/310.comp.out](Test/baseResults/310.comp.out)
- [Test/baseResults/310.frag.out](Test/baseResults/310.frag.out)
- [Test/baseResults/310.vert.out](Test/baseResults/310.vert.out)
- [Test/runtests](Test/runtests)
- [glslang/CInterface/glslang_c_interface.cpp](glslang/CInterface/glslang_c_interface.cpp)
- [glslang/Include/glslang_c_interface.h](glslang/Include/glslang_c_interface.h)
- [glslang/Include/glslang_c_shader_types.h](glslang/Include/glslang_c_shader_types.h)
- [glslang/Include/visibility.h](glslang/Include/visibility.h)
- [glslang/MachineIndependent/ShaderLang.cpp](glslang/MachineIndependent/ShaderLang.cpp)
- [glslang/MachineIndependent/iomapper.cpp](glslang/MachineIndependent/iomapper.cpp)
- [glslang/MachineIndependent/iomapper.h](glslang/MachineIndependent/iomapper.h)
- [glslang/Public/ShaderLang.h](glslang/Public/ShaderLang.h)
- [gtests/TestFixture.h](gtests/TestFixture.h)
- [known_good.json](known_good.json)

</details>



This document provides an overview of the different ways to interface with glslang, the Khronos reference compiler for GLSL and HLSL shaders. Glslang provides multiple interfaces to support different use cases, from command-line shader validation to embedding within applications through programming APIs.

For information about the internal architecture and compilation pipeline, see [Architecture](#2).

## Interface Overview

The glslang system provides three primary interfaces:

```mermaid
graph TD
    subgraph "External Applications"
        CLI["Command-Line Tool<br>glslangValidator"]
        CAPI["C API<br>glslang_c_interface"]
        CPPAPI["C++ API<br>ShaderLang.h"]
    end
    
    subgraph "glslang Core"
        Parser["Parser & Compiler"]
        IR["Intermediate Representation"]
        SPIRV["SPIR-V Generator"]
    end
    
    CLI --> Parser
    CAPI --> Parser
    CPPAPI --> Parser
    
    Parser --> IR
    IR --> SPIRV
```

Sources: [StandAlone/StandAlone.cpp:1-184](), [glslang/Public/ShaderLang.h:382-465](), [glslang/Include/glslang_c_interface.h:230-279]()

## Command-Line Interface

The command-line interface is implemented as the standalone executable `glslangValidator`. It provides a comprehensive set of options for validating, compiling, and translating GLSL/HLSL shaders to SPIR-V.

### Key Command-Line Options

| Option Category | Examples | Description |
|-----------------|----------|-------------|
| Input Control | `-S <stage>`, `--stdin` | Specify shader stage or read from stdin |
| Language Selection | `-G`, `-V`, `-D` | Select target language (OpenGL, Vulkan, HLSL) |
| Output Options | `-o <file>`, `-l` | Control output file or display line info |
| Binding Options | `--ssb`, `--stb` | Set bindings for shader resources |
| Optimization | `--lto`, `-Od` | Control optimization levels |
| Debug | `-g`, `--spirv-dis` | Generate debug info, disassemble SPIR-V |

```mermaid
flowchart TD
    Input["Shader Source<br>GLSL/HLSL"] --> CLI["glslangValidator<br>Command-Line Options"]
    CLI --> Processing["Processing Pipeline"]
    Processing --> Validation["Shader Validation"]
    Processing --> Compilation["SPIR-V Compilation"]
    Processing --> Optimization["SPIR-V Optimization"]
    Validation --> Output["Output:<br>Validation Results<br>SPIR-V Binary<br>Disassembly"]
    Compilation --> Output
    Optimization --> Output
```

Sources: [StandAlone/StandAlone.cpp:78-116](), [Test/runtests:1-385]()

### Command-Line Usage Example

The command-line tool is often used for shader validation, offline compilation, or testing:

```
glslangValidator -V shader.vert -o shader.spv
```

The above command compiles a GLSL vertex shader for Vulkan and outputs SPIR-V binary.

Sources: [StandAlone/StandAlone.cpp:554-925]()

## C++ API

The C++ API is the primary programmatic interface to glslang. It's designed for applications that need to compile shaders at runtime or integrate shader compilation into their build pipelines.

### Key Classes

```mermaid
classDiagram
    class TShader {
        +TShader(EShLanguage)
        +setStrings(const char* const*, int)
        +setEnvInput(EShSource, EShLanguage, EShClient, int)
        +setEnvClient(EShClient, EShTargetClientVersion)
        +setEnvTarget(EShTargetLanguage, EShTargetLanguageVersion)
        +parse(TBuiltInResource*, int, bool, EShMessages)
    }
    
    class TProgram {
        +TProgram()
        +addShader(TShader*)
        +link(EShMessages)
        +getIntermediate(EShLanguage)
    }
    
    class TBuiltInResource {
        +int maxLights
        +int maxClipPlanes
        +int maxTextureUnits
        +~other resource limits
    }
    
    TProgram --> TShader: uses
    TShader --> TBuiltInResource: uses
```

Sources: [glslang/Public/ShaderLang.h:466-576](), [glslang/Public/ShaderLang.h:629-686]()

### C++ API Usage Flow

The typical usage pattern involves:

1. Creating `TShader` objects for each shader stage
2. Setting shader source and configuration
3. Parsing shaders
4. Creating a `TProgram` object to link shaders
5. Optional: generating SPIR-V from the intermediate representation

```mermaid
sequenceDiagram
    participant App as Application
    participant Shader as TShader
    participant Program as TProgram
    participant SPIRV as GlslangToSpv
    
    App->>+Shader: TShader(EShLangVertex)
    App->>Shader: setStrings(source)
    App->>Shader: setEnvInput/setEnvClient/setEnvTarget
    App->>Shader: parse(resources, defaultVersion, ...)
    
    App->>+Program: TProgram()
    App->>Program: addShader(vertexShader)
    App->>Program: link(messages)
    
    App->>+SPIRV: GlslangToSpv(program.getIntermediate(), spirv)
    SPIRV-->>-App: spirv vector filled with binary
```

Sources: [glslang/MachineIndependent/ShaderLang.cpp:784-812](), [glslang/Public/ShaderLang.h:466-587]()

## C API

The C API provides a C-compatible interface to glslang, useful for applications written in languages that cannot directly interface with C++ code or for stability across binary interfaces.

### Key Structures and Functions

| Category | Key Elements | Description |
|----------|--------------|-------------|
| Setup | `glslang_initialize_process()`, `glslang_finalize_process()` | Initialize/finalize glslang |
| Shader Operations | `glslang_shader_create()`, `glslang_shader_delete()` | Create/destroy shader objects |
| Program Operations | `glslang_program_create()`, `glslang_program_link()` | Create and link program objects |
| SPIR-V Generation | `glslang_program_SPIRV_generate()` | Generate SPIR-V from a program |
| I/O Control | `glsl_include_callbacks_t` | Callbacks for include handling |

```mermaid
flowchart TD
    Initialize["glslang_initialize_process()"] --> CreateShader["glslang_shader_create()"]
    CreateShader --> SetOptions["Set Shader Options<br>glslang_shader_set_*()"]
    SetOptions --> PreprocessShader["glslang_shader_preprocess()"]
    PreprocessShader --> ParseShader["glslang_shader_parse()"]
    ParseShader --> CreateProgram["glslang_program_create()"]
    CreateProgram --> AddShader["glslang_program_add_shader()"]
    AddShader --> LinkProgram["glslang_program_link()"]
    LinkProgram --> GenerateSPIRV["glslang_program_SPIRV_generate()"]
    GenerateSPIRV --> CleanUp["Cleanup<br>glslang_program_delete()<br>glslang_shader_delete()<br>glslang_finalize_process()"]
```

Sources: [glslang/Include/glslang_c_interface.h:155-243](), [glslang/CInterface/glslang_c_interface.cpp:327-381]()

## Relationship Between Interfaces

All three interfaces ultimately use the same core glslang functionality, but they offer different levels of abstraction and control:

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["Command-Line Interface<br>StandAlone.cpp"]
        CAPI["C API<br>glslang_c_interface.cpp"]
        CPPAPI["C++ API<br>ShaderLang.h"]
    end
    
    subgraph "Core Functionality"
        Parser["Parser<br>ParseHelper.cpp"]
        SymbolTable["Symbol Table<br>SymbolTable.cpp"]
        Intermediate["Intermediate Representation<br>Intermediate.cpp"]
        IO["I/O Mapping<br>iomapper.cpp"]
        SPIRV["SPIR-V Generation<br>GlslangToSpv.cpp"]
        SPIRV_Opt["SPIR-V Optimization<br>SpvTools.cpp"]
    end
    
    CLI --> CPPAPI
    CAPI --> CPPAPI
    
    CPPAPI --> Parser
    Parser --> SymbolTable
    Parser --> Intermediate
    Intermediate --> IO
    IO --> SPIRV
    SPIRV --> SPIRV_Opt
```

Sources: [glslang/CInterface/glslang_c_interface.cpp:326-493](), [StandAlone/StandAlone.cpp:1-184](), [SPIRV/SpvTools.cpp:183-271]()

### Interface Selection

The choice of interface depends on your needs:

1. **Command-Line Interface**: Best for offline shader compilation, validation, or integration with build systems
2. **C++ API**: Provides the most control and is ideal for C++ applications that need to compile shaders at runtime
3. **C API**: Best for language bindings, FFI, or situations where ABI stability is important

## I/O Mapping

An important aspect of glslang is the mapping of shader inputs and outputs, especially when linking multiple shader stages. The I/O mapper is responsible for resolving bindings, locations, and other shader interface properties.

```mermaid
flowchart TD
    subgraph "Interface Resolution Process"
        TShader["TShader Parsed Shaders"] --> TProgram["TProgram Link"]
        TProgram --> IOMapper["I/O Mapper<br>iomapper.cpp"]
        IOMapper --> Resolvers["Resource Resolvers"]
        Resolvers --> Bindings["Resolve Bindings"]
        Resolvers --> Locations["Resolve Locations"]
        Resolvers --> Sets["Resolve Sets"]
    end
    
    Bindings --> LinkedProgram["Linked Program<br>with Resolved Interfaces"]
    Locations --> LinkedProgram
    Sets --> LinkedProgram
```

Sources: [glslang/MachineIndependent/iomapper.cpp:47-207](), [glslang/MachineIndependent/iomapper.h:36-173]()

## SPIR-V Generation and Tooling

After compilation and linking, glslang can generate SPIR-V code. It also provides interfaces to SPIRV-Tools for optimization, validation, and disassembly:

```mermaid
flowchart TD
    TProgram["TProgram<br>Linked Program"] --> GlslangToSpv["GlslangToSpv<br>SPIR-V Generation"]
    GlslangToSpv --> SPIRVBinary["SPIR-V Binary"]
    
    SPIRVBinary --> SpirvToolsDisassemble["SPIRV-Tools Disassembler<br>SpvTools.cpp"]
    SPIRVBinary --> SpirvToolsValidate["SPIRV-Tools Validator<br>SpvTools.cpp"]
    SPIRVBinary --> SpirvToolsOptimize["SPIRV-Tools Optimizer<br>SpvTools.cpp"]
    
    SpirvToolsDisassemble --> Disassembly["SPIR-V Disassembly"]
    SpirvToolsValidate --> ValidationResults["Validation Results"]
    SpirvToolsOptimize --> OptimizedSPIRV["Optimized SPIR-V"]
```

Sources: [SPIRV/GlslangToSpv.h:36-69](), [SPIRV/SpvTools.cpp:126-244](), [SPIRV/SpvTools.h:60-96]()

## Integration Examples

### Using the C++ API

```cpp
// Initialize glslang
glslang::InitializeProcess();

// Create a shader
glslang::TShader shader(EShLangVertex);

// Set shader source
const char* shaderSource = "...";
shader.setStrings(&shaderSource, 1);

// Set environment
shader.setEnvInput(glslang::EShSourceGlsl, EShLangVertex, glslang::EShClientVulkan, 100);
shader.setEnvClient(glslang::EShClientVulkan, glslang::EShTargetVulkan_1_0);
shader.setEnvTarget(glslang::EShTargetSpv, glslang::EShTargetSpv_1_0);

// Parse the shader
if (shader.parse(&TBuiltInResource, 100, false, EShMsgDefault)) {
    glslang::TProgram program;
    program.addShader(&shader);
    
    if (program.link(EShMsgDefault)) {
        // Generate SPIR-V
        std::vector<unsigned int> spirv;
        glslang::GlslangToSpv(*program.getIntermediate(EShLangVertex), spirv);
        
        // Use the SPIR-V...
    }
}

// Cleanup
glslang::FinalizeProcess();
```

Sources: [glslang/Public/ShaderLang.h:466-587](), [SPIRV/GlslangToSpv.h:62-65]()

### Using the C API

```c
// Initialize glslang
glslang_initialize_process();

// Input shader configuration
glslang_input_t input = {0};
input.language = GLSLANG_SOURCE_GLSL;
input.stage = GLSLANG_STAGE_VERTEX;
input.client = GLSLANG_CLIENT_VULKAN;
input.client_version = GLSLANG_TARGET_VULKAN_1_0;
input.target_language = GLSLANG_TARGET_SPV;
input.target_language_version = GLSLANG_TARGET_SPV_1_0;
input.code = shaderSource;
input.default_version = 100;
input.default_profile = GLSLANG_NO_PROFILE;
input.resource = &resources;

// Create shader
glslang_shader_t* shader = glslang_shader_create(&input);

// Preprocess and parse
if (glslang_shader_preprocess(shader, &input)) {
    if (glslang_shader_parse(shader, &input)) {
        // Create program
        glslang_program_t* program = glslang_program_create();
        glslang_program_add_shader(program, shader);
        
        // Link program
        if (glslang_program_link(program, GLSLANG_MSG_DEFAULT)) {
            // Generate SPIR-V
            glslang_program_SPIRV_generate(program, input.stage);
            
            // Get SPIR-V
            size_t size = glslang_program_SPIRV_get_size(program);
            unsigned int* spirv = malloc(size * sizeof(unsigned int));
            glslang_program_SPIRV_get(program, spirv);
            
            // Use SPIR-V...
            free(spirv);
        }
        
        // Cleanup
        glslang_program_delete(program);
    }
}
glslang_shader_delete(shader);
glslang_finalize_process();
```

Sources: [glslang/Include/glslang_c_interface.h:230-279](), [glslang/CInterface/glslang_c_interface.cpp:381-493]()

## Conclusion

Glslang provides flexible interfaces to meet a variety of use cases, from command-line shader validation to deep integration within graphics applications. All interfaces provide access to the same core functionality, allowing for shader parsing, compilation, linking, and SPIR-V generation.

The choice of interface depends on your specific requirements:
- Command-line for offline validation and compilation
- C++ API for deep integration in C++ applications
- C API for language bindings and ABI stability

---

