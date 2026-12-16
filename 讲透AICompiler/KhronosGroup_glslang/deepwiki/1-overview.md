<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [External/CMakeLists.txt](External/CMakeLists.txt)
- [SPIRV/CMakeLists.txt](SPIRV/CMakeLists.txt)
- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [StandAlone/CMakeLists.txt](StandAlone/CMakeLists.txt)
- [StandAlone/StandAlone.cpp](StandAlone/StandAlone.cpp)
- [Test/runtests](Test/runtests)
- [glslang/CMakeLists.txt](glslang/CMakeLists.txt)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/ShaderLang.cpp](glslang/MachineIndependent/ShaderLang.cpp)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/iomapper.cpp](glslang/MachineIndependent/iomapper.cpp)
- [glslang/MachineIndependent/iomapper.h](glslang/MachineIndependent/iomapper.h)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [glslang/OSDependent/Unix/CMakeLists.txt](glslang/OSDependent/Unix/CMakeLists.txt)
- [glslang/OSDependent/Windows/CMakeLists.txt](glslang/OSDependent/Windows/CMakeLists.txt)
- [glslang/Public/ShaderLang.h](glslang/Public/ShaderLang.h)
- [gtests/CMakeLists.txt](gtests/CMakeLists.txt)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)
- [gtests/TestFixture.h](gtests/TestFixture.h)

</details>



glslang is the reference shader compiler for the OpenGL Shading Language (GLSL), High-Level Shading Language (HLSL), and SPIR-V (Standard Portable Intermediate Representation - Vulkan). It provides a comprehensive infrastructure for validating, parsing, and transforming shader code into various output formats, with a focus on generating SPIR-V for use with the Vulkan API.

This document introduces the core architecture, components, and processes of the glslang codebase. For information about the compilation pipeline details, see [Compilation Pipeline](#2.1), and for information about using the public interfaces, see [Interfaces](#6).

## Purpose and Functionality

glslang serves several key purposes:

1. **Shader Validation** - Validates GLSL and HLSL shader code against the language specifications
2. **Shader Compilation** - Compiles shaders into an intermediate representation (IR)
3. **SPIR-V Generation** - Transforms the IR into SPIR-V binary format
4. **Cross-stage Linking** - Links multiple shader stages together and validates their interfaces
5. **Reflection** - Provides metadata about shader inputs, outputs, and resources

glslang can be used either as a standalone command-line tool (`glslangValidator`) or as a library integrated into other applications.

Sources: [StandAlone/StandAlone.cpp:39-76](). [SPIRV/GlslangToSpv.cpp:39-41](). [glslang/Public/ShaderLang.h:54-56]().

## Core Architecture

The glslang system is structured around a multi-stage pipeline that transforms shader source code into SPIR-V binary output.

```mermaid
graph TD
    subgraph "Frontend"
        Source["Shader Source\n(GLSL/HLSL)"]
        Parser["Parser"]
        SymTab["Symbol Table"]
        AST["Abstract Syntax Tree"]
        
        Source --> Parser
        Parser --> AST
        Parser <--> SymTab
    end
    
    subgraph "Middle-end"
        IR["Intermediate\nRepresentation"]
        Optimizer["Optimizer"]
        
        AST --> IR
        IR --> Optimizer
        Optimizer --> IR
    end
    
    subgraph "Backend"
        SPIRVGen["SPIR-V Generator"]
        SPIRVOpt["SPIR-V Optimizer"]
        SPIRVOut["SPIR-V Binary"]
        
        IR --> SPIRVGen
        SPIRVGen --> SPIRVOpt
        SPIRVOpt --> SPIRVOut
    end
    
    CLI["Command Line Interface\n(glslangValidator)"] --> Source
    API["C/C++ API"] --> Source
```

Sources: [glslang/MachineIndependent/ShaderLang.cpp:39-43](). [SPIRV/GlslangToSpv.cpp:39-41](). [StandAlone/StandAlone.cpp:39-43]().

## Key Components

glslang consists of several core components that work together to process shader code:

### 1. Parser and Scanner

The parser and scanner convert shader source code into an abstract syntax tree (AST), performing lexical analysis, syntactic parsing, and semantic analysis.

- The scanner tokenizes the source code
- The parser validates syntax and builds the AST
- Semantic analysis ensures type correctness and adherence to language rules

Sources: [glslang/MachineIndependent/ParseHelper.cpp:41-45](). [glslang/MachineIndependent/Scan.cpp:1-14](). [glslang/MachineIndependent/glslang.y:40-44]().

### 2. Symbol Table

The symbol table tracks variables, functions, types, and other symbols defined in the shader, providing lookup and validation capabilities.

- Stores information about all symbols in the shader
- Supports scoping rules and name resolution
- Enforces type compatibility rules

Sources: [glslang/MachineIndependent/SymbolTable.h](). [glslang/MachineIndependent/ShaderLang.cpp:238-296]().

### 3. Intermediate Representation (IR)

The AST is converted into an intermediate representation that is better suited for optimizations and backend code generation.

- Represents shader logic in a more structured form
- Facilitates optimizations like constant folding
- Acts as the bridge between the frontend and SPIR-V generation

Sources: [glslang/MachineIndependent/Intermediate.cpp:39-42](). [glslang/MachineIndependent/localintermediate.h:39-44]().

### 4. SPIR-V Generator

Transforms the intermediate representation into SPIR-V binary format suitable for Vulkan and other APIs.

- Maps IR constructs to SPIR-V instructions
- Handles capabilities and extensions
- Manages SPIR-V module layout and structure

Sources: [SPIRV/GlslangToSpv.cpp:39-41](). [SPIRV/SpvBuilder.cpp:38-40]().

### 5. Command-line Interface

`glslangValidator` provides a standalone tool for shader validation and compilation.

- Supports various input/output formats
- Provides detailed error reporting
- Offers extensive configuration options

Sources: [StandAlone/StandAlone.cpp:39-43]().

## Shader Compilation Pipeline

The shader compilation process in glslang follows a well-defined pipeline, translating source code into SPIR-V through multiple stages:

```mermaid
flowchart TD
    Source["Shader Source\n(GLSL/HLSL)"] --> Preprocessor["Preprocessor\n#include, #define, etc."]
    Preprocessor --> Scanner["Scanner\nTokenization"]
    Scanner --> Parser["Parser\nAST Construction"]
    Parser --> Validator["Semantic Validator\nType Checking"]
    Validator --> IR["Intermediate Representation\n(TIntermediate)"]
    IR --> Optimizer["IR Optimizer\nConstant Folding, etc."]
    Optimizer --> IOMapping["I/O Mapping\nVariable Locations"]
    IOMapping --> SPIRVGen["SPIR-V Generation\n(GlslangToSpv)"]
    SPIRVGen --> SPIRVOpt["SPIR-V Optimization\n(Optional)"]
    SPIRVOpt --> SPIRVBinary["SPIR-V Binary"]
    
    SymbolTable["Symbol Table\n(TSymbolTable)"] <--> Parser
    SymbolTable <--> Validator
    
    ResourceLimits["Resource Limits\n(TBuiltInResource)"] --> Validator
    Extensions["Extensions\n(TExtensionBehavior)"] --> Validator
```

Sources: [SPIRV/GlslangToSpv.cpp:118-290](). [glslang/MachineIndependent/ShaderLang.cpp:194-290](). [glslang/MachineIndependent/ParseHelper.cpp:187-203]().

## Language Support

glslang supports multiple shading languages and compilation targets:

### Source Languages

- **GLSL** - OpenGL Shading Language (including ESSL for OpenGL ES)
- **HLSL** - High-Level Shading Language (used by DirectX)

Sources: [glslang/Public/ShaderLang.h:133-139](). [glslang/MachineIndependent/Initialize.cpp:93-99]().

### Target Environments

- **Vulkan** - Primary target, generating SPIR-V for Vulkan applications
- **OpenGL** - Supporting OpenGL through SPIR-V or direct use

Sources: [glslang/Public/ShaderLang.h:140-145](). [glslang/MachineIndependent/Versions.cpp:294-315]().

### Shader Stages

glslang supports all shader stages used in modern graphics and compute pipelines:

| Shader Stage | Description | Execution Model |
|--------------|-------------|-----------------|
| Vertex | Processes vertices | `ExecutionModelVertex` |
| Fragment | Processes fragments (pixels) | `ExecutionModelFragment` |
| Compute | General-purpose computation | `ExecutionModelGLCompute` |
| Geometry | Processes primitives | `ExecutionModelGeometry` |
| Tessellation Control | Controls tessellation | `ExecutionModelTessellationControl` |
| Tessellation Evaluation | Evaluates tessellation | `ExecutionModelTessellationEvaluation` |
| Ray Generation | Ray tracing entry point | `ExecutionModelRayGenerationKHR` |
| Intersection | Ray-primitive intersection | `ExecutionModelIntersectionKHR` |
| Any Hit | Ray-primitive intersection handling | `ExecutionModelAnyHitKHR` |
| Closest Hit | Closest ray-primitive hit | `ExecutionModelClosestHitKHR` |
| Miss | Ray miss handling | `ExecutionModelMissKHR` |
| Callable | General ray tracing function | `ExecutionModelCallableKHR` |
| Mesh | Advanced geometry processing | `ExecutionModelMeshNV/EXT` |
| Task | Mesh shader task generation | `ExecutionModelTaskNV/EXT` |

Sources: [glslang/Public/ShaderLang.h:77-101](). [SPIRV/GlslangToSpv.cpp:317-339]().

## Using glslang

glslang can be used in two primary ways: as a standalone command-line tool or as a library integrated into another application.

### Command-line Usage

The `glslangValidator` tool provides a comprehensive interface for shader validation and compilation:

```bash
glslangValidator [options] file1 file2 ...
```

Common options include:
- `-V` - Output SPIR-V binary
- `-G` - Generate debug information
- `-H` - Output SPIR-V as human-readable disassembly
- `-e` - Specify entry point name (for HLSL)
- `-S` - Specify shader stage when input filename doesn't end with a stage-specific extension

Sources: [StandAlone/StandAlone.cpp:77-116](). [StandAlone/StandAlone.cpp:626-1018]().

### Library Usage

Applications can integrate glslang directly using its C/C++ API:

1. Initialize glslang: `ShInitialize()`
2. Create a shader: `ShConstructCompiler()`
3. Set shader source: `ShCompile()`
4. Generate SPIR-V if needed: `GlslangToSpv()`
5. Clean up: `ShDestruct()` and `ShFinalize()`

Sources: [glslang/Public/ShaderLang.h:60-73](). [glslang/MachineIndependent/ShaderLang.cpp:810-1005]().

## Build System

glslang uses CMake as its build system, supporting a variety of platforms and configurations:

- **Windows** - Visual Studio, MinGW
- **Linux** - GCC, Clang
- **macOS** - Clang
- **Android** - NDK
- **iOS** - Xcode
- **Web** - Emscripten

Key build options include:
- `BUILD_SHARED_LIBS` - Build as shared libraries instead of static
- `ENABLE_GLSLANG_BINARIES` - Build the command-line tools
- `ENABLE_HLSL` - Enable HLSL input support
- `ENABLE_OPT` - Enable SPIR-V optimizer capabilities

Sources: [CMakeLists.txt:33-86](). [glslang/CMakeLists.txt:1-17](). [SPIRV/CMakeLists.txt:1-6]().

## Testing Infrastructure

glslang includes a comprehensive test suite to ensure functionality and compatibility:

- **Unit Tests** - C++ tests using Google Test framework
- **Standalone Tests** - Shell-based tests that run the command-line tools
- **Reference Shader Tests** - Tests against known good results

The test infrastructure is designed to run on all supported platforms and validates both the correctness of the compiler and the generated SPIR-V code.

Sources: [gtests/Spv.FromFile.cpp:1-35](). [Test/runtests:1-32]().

## Relationship to Other Projects

glslang plays a key role in the Vulkan ecosystem:

- **Vulkan SDK** - glslang is part of the official Vulkan SDK
- **SPIRV-Tools** - Optional integration for optimization and validation
- **SPIRV-Cross** - Often used in tandem to convert SPIR-V back to high-level languages

Sources: [CMakeLists.txt:282-300]().

---

