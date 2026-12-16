# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [StandAlone/Worklist.h](StandAlone/Worklist.h)
- [glslang/GenericCodeGen/CodeGen.cpp](glslang/GenericCodeGen/CodeGen.cpp)
- [glslang/GenericCodeGen/Link.cpp](glslang/GenericCodeGen/Link.cpp)
- [glslang/HLSL/pch.h](glslang/HLSL/pch.h)
- [glslang/Include/InitializeGlobals.h](glslang/Include/InitializeGlobals.h)
- [glslang/Include/PoolAlloc.h](glslang/Include/PoolAlloc.h)
- [glslang/Include/ShHandle.h](glslang/Include/ShHandle.h)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/PoolAlloc.cpp](glslang/MachineIndependent/PoolAlloc.cpp)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/SymbolTable.cpp](glslang/MachineIndependent/SymbolTable.cpp)
- [glslang/MachineIndependent/SymbolTable.h](glslang/MachineIndependent/SymbolTable.h)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [glslang/OSDependent/Unix/ossource.cpp](glslang/OSDependent/Unix/ossource.cpp)
- [glslang/OSDependent/Windows/ossource.cpp](glslang/OSDependent/Windows/ossource.cpp)
- [glslang/OSDependent/osinclude.h](glslang/OSDependent/osinclude.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)

</details>



This document describes the overall architecture of glslang, focusing on the compilation pipeline and the key components that transform shader code from GLSL/HLSL into SPIR-V. For more specific details about the intermediate representation, see [Intermediate Representation](#4).

## High-Level Architecture Overview

Glslang is a shader compiler infrastructure that translates shader source code (primarily GLSL and HLSL) into SPIR-V, the intermediate language used by Vulkan and other graphics APIs. The architecture follows a traditional compiler design with frontend parsing, intermediate representation, and backend code generation stages.

```mermaid
flowchart TD
    subgraph "Input"
        GLSL["GLSL Source"]
        HLSL["HLSL Source"]
    end

    subgraph "Frontend"
        PP["Preprocessor<br>TppContext"]
        Scanner["Scanner<br>TInputScanner"]
        Parser["Parser<br>TParseContext"]
    end

    subgraph "Middle-End"
        SymTab["Symbol Table<br>TSymbolTable"]
        IR["Intermediate<br>Representation<br>TIntermediate"]
    end

    subgraph "Backend"
        SPIRVGen["SPIR-V Generator<br>TGlslangToSpvTraverser"]
        SPIRVOpt["SPIR-V Optimizer"]
    end

    subgraph "Output"
        SPIRV["SPIR-V Binary"]
    end

    GLSL --> PP
    HLSL --> PP
    PP --> Scanner
    Scanner --> Parser
    Parser --> IR
    Parser <--> SymTab
    IR <--> SymTab
    IR --> SPIRVGen
    SPIRVGen --> SPIRVOpt
    SPIRVOpt --> SPIRV
```

The system uses several key abstraction classes that manage the compilation process:

- **TParseContext**: Manages the parsing process and builds the AST
- **TSymbolTable**: Stores and manages symbols (variables, functions, types)
- **TIntermediate**: Holds the intermediate representation of the shader
- **TGlslangToSpvTraverser**: Traverses the IR and generates SPIR-V instructions

Sources: [glslang/MachineIndependent/ParseHelper.h:42-96]()), [SPIRV/GlslangToSpv.cpp:121-289]()), [glslang/Include/intermediate.h:39-109]()

## Compilation Pipeline

The compilation process follows these steps:

```mermaid
flowchart TD
    subgraph "1. Preprocessing"
        Source["Shader Source"] --> 
        Preproc["Preprocessor<br>TPpContext"] -->
        TokenStream["Token Stream"]
    end

    subgraph "2. Parsing"
        TokenStream -->
        Scan["Scanner/Lexer<br>TInputScanner"] -->
        Parse["Parser<br>TParseContext"] -->
        AST["Abstract Syntax Tree"]
    end

    subgraph "3. IR Building"
        AST -->
        BuildIR["IR Construction<br>TIntermediate"] -->
        Optimize["Optimizations<br>- Constant Folding<br>- Dead Code Elimination"] -->
        FinalIR["Optimized IR"]
    end

    subgraph "4. SPIR-V Generation"
        FinalIR -->
        Traverse["IR Traversal<br>TGlslangToSpvTraverser"] -->
        GenInst["SPIR-V Instruction<br>Generation<br>SpvBuilder"] -->
        SPIRVMod["SPIR-V Module"]
    end

    subgraph "5. Post-Processing"
        SPIRVMod -->
        Remap["SPIR-V Remapping<br>SPVRemapper"] -->
        FinalBinary["Final SPIR-V Binary"]
    end
```

### Preprocessing and Lexical Analysis

The compilation begins with preprocessing, which handles directives like `#include` and `#define`. This is performed by the preprocessor component which then feeds tokens to the scanner.

```cpp
bool TParseContext::parseShaderStrings(TPpContext& ppContext, TInputScanner& input, bool versionWillBeError)
{
    currentScanner = &input;
    ppContext.setInput(input, versionWillBeError);
    yyparse(this);
    
    finish();
    
    return numErrors == 0;
}
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:194-203]()), [glslang/MachineIndependent/Scan.cpp]()

### Parsing and AST Building

The parser uses Bison grammar definitions to analyze the token stream and build an abstract syntax tree (AST). During this phase, the system also performs semantic analysis, symbol table construction, and type checking.

Sources: [glslang/MachineIndependent/glslang.y]()), [glslang/MachineIndependent/ParseHelper.cpp]()

### Intermediate Representation

The AST is transformed into an intermediate representation (IR), which is a tree structure of `TIntermNode` objects representing the program logic in a form that's easier to analyze and optimize.

Sources: [glslang/Include/intermediate.h]()), [glslang/MachineIndependent/Intermediate.cpp]()), [glslang/MachineIndependent/localintermediate.h]()

### SPIR-V Generation

The IR is traversed to generate SPIR-V instructions. This is handled by `TGlslangToSpvTraverser`, which visits each IR node and emits corresponding SPIR-V code.

```cpp
class TGlslangToSpvTraverser : public glslang::TIntermTraverser {
public:
    // Various traverser methods for different IR node types
    bool visitAggregate(glslang::TVisit, glslang::TIntermAggregate*);
    bool visitBinary(glslang::TVisit, glslang::TIntermBinary*);
    void visitConstantUnion(glslang::TIntermConstantUnion*);
    // ...

    // Methods to generate and finalize SPIR-V
    void finishSpv(bool compileOnly);
    void dumpSpv(std::vector<unsigned int>& out);

private:
    // SPIR-V builder to create instructions
    spv::Builder builder;
    // ...
};
```

Sources: [SPIRV/GlslangToSpv.cpp:120-289]()), [SPIRV/SpvBuilder.h](), [SPIRV/SpvBuilder.cpp]()

## Core Components and Their Relationships

The architecture revolves around several key components that work together during the compilation process:

```mermaid
graph TD
    subgraph "Parser & Frontend"
        ParseCtx["TParseContext<br>- Main parsing driver"]
        Scanner["TInputScanner<br>- Token generation"]
        SymTab["TSymbolTable<br>- Symbol management"]
    end

    subgraph "Intermediate Representation"
        Interm["TIntermediate<br>- IR container"]
        IntermNodes["IR Node Types<br>- TIntermNode hierarchy"]
        Types["Type System<br>- TType, TSampler"]
    end

    subgraph "SPIR-V Generation"
        SpvTraverser["TGlslangToSpvTraverser<br>- IR to SPIR-V translation"]
        SpvBuilder["spv::Builder<br>- SPIR-V instruction builder"]
        SpvModule["SPIR-V Module<br>- Final output container"]
    end

    subgraph "Memory Management"
        PoolAlloc["TPoolAllocator<br>- Efficient memory allocation"]
    end

    ParseCtx --> Interm
    ParseCtx <--> SymTab
    Scanner --> ParseCtx
    Interm <--> IntermNodes
    IntermNodes <--> Types
    Interm --> SpvTraverser
    SpvTraverser --> SpvBuilder
    SpvBuilder --> SpvModule
    
    PoolAlloc -.-> ParseCtx
    PoolAlloc -.-> SymTab
    PoolAlloc -.-> Interm
```

Sources: [glslang/MachineIndependent/ParseHelper.h]()), [glslang/Include/intermediate.h]()), [SPIRV/GlslangToSpv.cpp]()), [glslang/Include/PoolAlloc.h]()

### Symbol Table

The symbol table manages all symbols (variables, functions, types) during compilation and provides lookup services to other components.

Key features:
- Hierarchical symbol management with nested scopes
- Support for different shader stages and profiles
- Built-in symbol declarations

```cpp
class TSymbolTable {
public:
    // Level management for nested scopes
    void push() { ... }
    void pop() { ... }
    
    // Symbol manipulation
    bool insert(TSymbol& symbol) { ... }
    TSymbol* find(const TString& name) const { ... }
    // ...
};
```

Sources: [glslang/MachineIndependent/SymbolTable.h]()), [glslang/MachineIndependent/SymbolTable.cpp]()

### Intermediate Representation

The IR is central to the compilation pipeline, serving as the link between the frontend parser and backend SPIR-V generator.

Key IR classes:
- **TIntermediate**: Container for the entire shader representation
- **TIntermNode**: Base class for all IR nodes
- **TIntermOperator**, **TIntermBinary**, **TIntermUnary**: Different expression types
- **TIntermAggregate**: Represents sequences and function calls

```cpp
class TIntermediate {
public:
    // IR construction methods
    TIntermSymbol* addSymbol(const TVariable& variable, const TSourceLoc& loc);
    TIntermTyped* addBinaryMath(TOperator op, TIntermTyped* left, TIntermTyped* right, const TSourceLoc& loc);
    TIntermTyped* addAssign(TOperator op, TIntermTyped* left, TIntermTyped* right, const TSourceLoc& loc);
    // ...
    
    // Optimization and traversal
    void optimize();
    void removeTree();
    // ...
};
```

Sources: [glslang/MachineIndependent/Intermediate.cpp]()), [glslang/MachineIndependent/localintermediate.h]()

### SPIR-V Generator

The SPIR-V generator traverses the IR tree and emits corresponding SPIR-V instructions using the SpvBuilder component.

Key aspects:
- Visits each IR node type and translates operations
- Maps GLSL/HLSL constructs to SPIR-V equivalents
- Manages capabilities, extensions, and execution models

Sources: [SPIRV/GlslangToSpv.cpp]()), [SPIRV/SpvBuilder.cpp]()

## Memory Management

Glslang uses a specialized memory allocator (`TPoolAllocator`) to efficiently handle the many small allocations that occur during shader compilation.

Key features:
- Pool-based allocation for fast memory management
- Different pools for different allocation lifetimes
- Push/pop mechanism for scope-based allocation

```cpp
class TPoolAllocator {
public:
    void push();  // Push a new allocation frame
    void pop();   // Pop and free an allocation frame
    void* allocate(size_t size);  // Allocate from current frame
    // ...
};
```

Sources: [glslang/Include/PoolAlloc.h]()), [glslang/MachineIndependent/PoolAlloc.cpp]()

## Extension and Version Management

Glslang supports various GLSL/HLSL versions, profiles, and extensions. The `TParseVersions` class handles version and extension validation.

Key aspects:
- Profile-specific feature validation
- Extension requirement checking
- Version compatibility validation

```cpp
void TParseVersions::initializeExtensionBehavior()
{
    // Setup for various extensions
    extensionBehavior[E_GL_OES_texture_3D] = EBhDisable;
    extensionBehavior[E_GL_OES_standard_derivatives] = EBhDisable;
    // ...
}
```

Sources: [glslang/MachineIndependent/Versions.cpp]()), [glslang/MachineIndependent/Versions.h]()

## Data Flow Through the System

This diagram illustrates how data flows through the main components of the system during compilation:

```mermaid
sequenceDiagram
    participant Source as "Shader Source"
    participant Scanner as "Scanner (TInputScanner)"
    participant Parser as "Parser (TParseContext)"
    participant SymTab as "Symbol Table (TSymbolTable)"
    participant IR as "IR (TIntermediate)"
    participant SPIRVGen as "SPIR-V Generator (TGlslangToSpvTraverser)"
    participant Builder as "SPIR-V Builder (spv::Builder)"
    
    Source->>Scanner: Raw text
    Scanner->>Parser: Tokens
    
    loop Parsing Phase
        Parser->>SymTab: Symbol declaration/lookup
        Parser->>IR: Build IR nodes
    end
    
    IR->>SPIRVGen: Traversal for SPIR-V generation
    
    loop Node Traversal
        SPIRVGen->>Builder: Create SPIR-V instructions
    end
    
    Builder->>Builder: Finalize SPIR-V module
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp]()), [SPIRV/GlslangToSpv.cpp]()), [SPIRV/SpvBuilder.h]()

## Type System

Glslang's type system is a key part of the architecture, supporting complex type checking and SPIR-V type generation.

Key type classes:
- **TType**: Represents shader data types (scalars, vectors, matrices, structures)
- **TSampler**: Specialized type for handling samplers and images
- **TArraySizes**: Represents array dimensions

```cpp
class TType {
public:
    TBasicType getBasicType() const { ... }
    TQualifier& getQualifier() { ... }
    int getVectorSize() const { ... }
    int getMatrixCols() const { ... }
    int getMatrixRows() const { ... }
    // ...
};
```

Sources: [glslang/Include/Types.h]()), [glslang/MachineIndependent/Intermediate.cpp]()

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [StandAlone/StandAlone.cpp](StandAlone/StandAlone.cpp)
- [Test/120.frag](Test/120.frag)
- [Test/120.vert](Test/120.vert)
- [Test/130.frag](Test/130.frag)
- [Test/330.frag](Test/330.frag)
- [Test/400.frag](Test/400.frag)
- [Test/400.geom](Test/400.geom)
- [Test/440.vert](Test/440.vert)
- [Test/baseResults/120.frag.out](Test/baseResults/120.frag.out)
- [Test/baseResults/120.vert.out](Test/baseResults/120.vert.out)
- [Test/baseResults/130.frag.out](Test/baseResults/130.frag.out)
- [Test/baseResults/330.frag.out](Test/baseResults/330.frag.out)
- [Test/baseResults/400.frag.out](Test/baseResults/400.frag.out)
- [Test/baseResults/400.geom.out](Test/baseResults/400.geom.out)
- [Test/baseResults/440.vert.out](Test/baseResults/440.vert.out)
- [Test/baseResults/functionSemantics.frag.out](Test/baseResults/functionSemantics.frag.out)
- [Test/functionSemantics.frag](Test/functionSemantics.frag)
- [Test/runtests](Test/runtests)
- [Test/spv.builtInXFB.vert](Test/spv.builtInXFB.vert)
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
- [glslang/Public/ShaderLang.h](glslang/Public/ShaderLang.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)
- [gtests/TestFixture.h](gtests/TestFixture.h)

</details>



This document describes the end-to-end shader compilation pipeline in glslang, from source code input through to SPIR-V generation. The pipeline transforms shader source code (GLSL or HLSL) into intermediate representations and finally into SPIR-V binary format for consumption by graphics drivers.

For information about memory management used during compilation, see [Memory Management](#2.2). For details about the Symbol Table, see [Symbol Table](#2.3).

## Overview

The glslang compilation pipeline processes shaders through multiple phases, transforming source code into progressively lower-level representations until finally producing SPIR-V. Each phase handles specific aspects of the compilation process, from initial text processing to final binary code generation.

```mermaid
flowchart TD
    ShaderSource["Shader Source Code<br>(GLSL/HLSL)"] --> Preprocessor
    Preprocessor --> Scanner["Scanner/Lexer"]
    Scanner --> Parser
    Parser --> SymbolTable["Symbol Table"]
    Parser --> TypeCheck["Type Checking"]
    TypeCheck --> IR["Intermediate Representation<br>(TIntermediate)"]
    IR --> IO["I/O Mapping<br>(IOMapper)"]
    IO --> SPIRVGen["SPIR-V Generation<br>(GlslangToSpv)"]
    SPIRVGen --> PostProcess["Post-Processing<br>(Optional)"]
    PostProcess --> SPIRVBinary["SPIR-V Binary"]
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:186-203](), [SPIRV/GlslangToSpv.cpp:119-221]()

## Input Phase

The compilation process begins with shader source code and an optional set of compilation parameters. The source code can be provided as a string or a file, and parameters can include target environment, compiler options, and resource limits.

### API Entry Points

Compilation begins through API entry points in the `ShaderLang.h` interface. The main entry point for standalone compilation is the `ShCompile` function, while more complex applications might use the C++ interface provided by `TShader` and `TProgram` classes.

```mermaid
flowchart TD
    CLI["Command Line<br>(StandAlone.cpp)"] --> ShaderLangAPI["ShaderLang API<br>(ShCompile, TShader)"]
    Applications["External Applications"] --> ShaderLangAPI
    ShaderLangAPI --> ParseContext["Parse Context<br>(TParseContext)"]
    ParseContext --> CompilationPipeline["Compilation Pipeline"]
```

Sources: [StandAlone/StandAlone.cpp:555-626](), [glslang/MachineIndependent/ShaderLang.cpp:71-171](), [glslang/Public/ShaderLang.h:1060-1136]()

## Preprocessing

The preprocessor handles directives like `#include`, `#define`, and `#if` before the main compilation begins. It transforms the raw source code into a form that can be properly tokenized and parsed.

### Preprocessor Context

The preprocessor is encapsulated in the `TPpContext` class, which handles directive processing, macro expansion, and conditional compilation. It processes the source code line by line, handling directives and expanding macros as it encounters them.

```cpp
// Preprocessor initialization in ParseHelper.cpp
TPpContext ppContext(*parseContext, "", includer);
```

### Preprocessor Directives

Common preprocessor directives include:
- `#define` - Define macros
- `#include` - Include external files
- `#if`, `#ifdef`, `#else`, `#endif` - Conditional compilation
- `#version` - Specify GLSL version
- `#extension` - Enable/disable extensions

Sources: [glslang/MachineIndependent/ParseHelper.cpp:194-195](), [glslang/MachineIndependent/Versions.cpp:84-95]()

## Lexical Analysis

The scanner (lexer) converts the preprocessed source code into a stream of tokens that can be processed by the parser. It recognizes keywords, identifiers, literals, and operators defined in the shader language grammar.

### Scanner Context

The `TScanContext` class manages the scanning process, while the actual token recognition is performed by a flex-generated scanner. The scanner identifies tokens according to the language grammar and passes them to the parser.

```cpp
// Scanner initialization in ParseHelper.cpp
TScanContext scanContext(*parseContext);
parseContext->setScanContext(&scanContext);
```

### Token Types

The scanner recognizes various token types, including:
- Keywords (e.g., `void`, `float`, `if`)
- Identifiers (variable and function names)
- Literals (numeric values)
- Operators and punctuation

Sources: [glslang/MachineIndependent/ParseHelper.cpp:196-197](), [glslang/MachineIndependent/Scan.cpp:75-200]()

## Parsing

The parser processes the token stream to build an Abstract Syntax Tree (AST) representation of the shader. It verifies the syntactic correctness of the code and organizes it into a hierarchical structure.

### Parser Implementation

The parser is implemented using a bison-generated parser from the grammar defined in `glslang.y`. The `TParseContext` class provides context and helper functions for the parsing process.

```cpp
// Parsing invocation in ParseHelper.cpp
bool TParseContext::parseShaderStrings(TPpContext& ppContext, TInputScanner& input, bool versionWillBeError)
{
    currentScanner = &input;
    ppContext.setInput(input, versionWillBeError);
    yyparse(this);
    finish();
    return numErrors == 0;
}
```

### AST Construction

During parsing, the AST is constructed using various node types:
- `TIntermNode` - Base class for all AST nodes
- `TIntermSymbol` - Represents a symbol (variable, function)
- `TIntermOperator` - Represents an operation
- `TIntermBinary` - Binary operations
- `TIntermUnary` - Unary operations
- `TIntermAggregate` - Aggregates like function calls, constructors, etc.

Sources: [glslang/MachineIndependent/ParseHelper.cpp:194-203](), [glslang/MachineIndependent/glslang.y:65-115]()

## Semantic Analysis

After parsing, semantic analysis is performed to verify the correctness of the shader beyond syntax. This includes type checking, validating operations, and enforcing language rules.

### Type Checking

Type checking verifies that operations are performed on compatible types and that type conversions are valid. The `TParseContext` handles much of this functionality, working with type information stored in the symbol table.

### Symbol Resolution

During semantic analysis, identifiers are resolved to their declarations in the symbol table. This includes variables, functions, types, and other named entities.

### Error Reporting

Semantic errors are reported through the `infoSink` object, which collects error messages for later reporting.

```cpp
// Example of error reporting
error(loc, "undefined variable", variableName, "");
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:204-215](), [glslang/MachineIndependent/Intermediate.cpp:116-159]()

## Intermediate Representation

The AST is then transformed into an Intermediate Representation (IR) that serves as a bridge between the high-level shader language and the target SPIR-V format. The IR is designed to be easily optimized and translated to SPIR-V.

### TIntermediate Structure

The `TIntermediate` class represents the intermediate form of the shader. It contains the processed AST and provides methods for traversing and manipulating it.

```mermaid
flowchart TD
    AST["Abstract Syntax Tree"] --> IR["Intermediate Representation<br>(TIntermediate)"]
    IR --> IRNodes["IR Nodes<br>(TIntermNode hierarchy)"]
    IRNodes --> TIntermSymbol["TIntermSymbol<br>(Variables)"]
    IRNodes --> TIntermOperator["TIntermOperator<br>(Operations)"]
    IRNodes --> TIntermAggregate["TIntermAggregate<br>(Function calls, etc.)"]
    IRNodes --> TIntermBinary["TIntermBinary<br>(Binary operations)"]
    IRNodes --> TIntermUnary["TIntermUnary<br>(Unary operations)"]
```

### IR Optimizations

The IR can be optimized to improve the efficiency of the generated code. Optimizations may include:
- Constant folding
- Dead code elimination
- Common subexpression elimination

Sources: [glslang/MachineIndependent/Intermediate.cpp:67-103](), [glslang/MachineIndependent/localintermediate.h:95-221]()

## I/O Mapping

The I/O mapper is responsible for mapping shader inputs and outputs, particularly important for linking multiple shader stages together. It assigns locations to interface variables and ensures compatibility between stages.

### IOMapper Class

The `TIoMapper` class handles the I/O mapping process. It analyzes the shader's input and output variables and assigns appropriate locations.

```cpp
// IOMapper usage example
TIoMapper ioMapper;
ioMapper.addStage(intermediate, stage, infoSink);
ioMapper.doMap(infoSink);
```

### Location Assignment

The I/O mapper assigns locations to shader inputs and outputs, ensuring that they match between connected stages (e.g., vertex shader outputs match fragment shader inputs).

Sources: [glslang/MachineIndependent/iomapper.cpp:16-89](), [glslang/MachineIndependent/iomapper.h:16-60]()

## SPIR-V Generation

The final major stage of the compilation pipeline is the conversion from the intermediate representation to SPIR-V binary format. This is handled by the `GlslangToSpv` module.

### SPIR-V Traverser

The `TGlslangToSpvTraverser` class traverses the IR and generates corresponding SPIR-V instructions. It visits each node in the IR and translates it to one or more SPIR-V operations.

```mermaid
flowchart TD
    IR["Intermediate Representation"] --> Traverser["TGlslangToSpvTraverser"]
    Traverser --> SpvBuilder["SpvBuilder"]
    SpvBuilder --> Module["SPIR-V Module"]
    Module --> Instructions["SPIR-V Instructions"]
    Instructions --> Capabilities["Capabilities"]
    Instructions --> EntryPoints["Entry Points"]
    Instructions --> TypesAndVars["Types & Variables"]
    Instructions --> Functions["Functions"]
```

### SPIR-V Builder

The `spv::Builder` class is used to construct the SPIR-V module, creating instructions and managing the structure of the output. It handles details like type creation, function definition, and control flow.

```cpp
// SPIR-V generation (simplified)
void GlslangToSpv(const glslang::TIntermediate& intermediate, std::vector<unsigned int>& spirv)
{
    TGlslangToSpvTraverser traverser(spirv_version, &intermediate, logger, options);
    
    traverser.createBuildPointForMain();
    traverser.traverseMainTree();
    traverser.finishSpv();
    traverser.dumpSpv(spirv);
}
```

Sources: [SPIRV/GlslangToSpv.cpp:121-272](), [SPIRV/SpvBuilder.cpp:56-72]()

## Post-Processing

After SPIR-V generation, optional post-processing steps can be applied to the binary output. These may include optimization, validation, and remapping.

### SPIR-V Remapper

The SPIR-V remapper can be used to optimize the use of SPIR-V IDs and optionally strip debug information. This is implemented in the `SPVRemapper` class.

### SPIR-V Optimizer

The SPIR-V optimizer performs various optimizations on the generated code to improve its efficiency. This functionality is provided through integration with the SPIRV-Tools library.

### SPIR-V Validation

The generated SPIR-V can be validated to ensure it conforms to the SPIR-V specification. This is typically done using the SPIRV-Tools validator.

Sources: [SPIRV/SpvTools.cpp:15-200](), [SPIRV/GlslangToSpv.cpp:273-290]()

## Complete Pipeline Flow

The complete compilation pipeline involves several phases, each transforming the shader representation into a lower-level form. Here's a detailed view of the entire process:

```mermaid
flowchart TD
    ShaderSource["Shader Source Code"] --> PreprocessorPhase
    
    subgraph PreprocessorPhase["1. Preprocessing Phase"]
        Preprocessor["Preprocessor<br>TPpContext"] --> IncludeProcessing["Process #include"]
        IncludeProcessing --> MacroExpansion["Expand Macros"]
        MacroExpansion --> ConditionalCompilation["Handle Conditional Compilation"]
    end
    
    PreprocessorPhase --> LexicalPhase
    
    subgraph LexicalPhase["2. Lexical Analysis Phase"]
        Scanner["Scanner<br>TScanContext"] --> Tokenization["Tokenize Source"]
        Tokenization --> KeywordIdentification["Identify Keywords"]
        KeywordIdentification --> TokenStream["Generate Token Stream"]
    end
    
    LexicalPhase --> SyntaxPhase
    
    subgraph SyntaxPhase["3. Syntax Analysis Phase"]
        Parser["Parser<br>TParseContext"] --> Grammar["Apply Grammar Rules"]
        Grammar --> ASTConstruction["Construct AST"]
    end
    
    SyntaxPhase --> SemanticPhase
    
    subgraph SemanticPhase["4. Semantic Analysis Phase"]
        SymbolTable["Symbol Table<br>TSymbolTable"] --> TypeChecking["Type Checking"]
        TypeChecking --> ScopeAnalysis["Scope Analysis"]
        ScopeAnalysis --> ValidationChecks["Language-Specific Validation"]
    end
    
    SemanticPhase --> IRPhase
    
    subgraph IRPhase["5. IR Generation Phase"]
        IR["Intermediate Representation<br>TIntermediate"] --> IRConstruction["Build IR Tree"]
        IRConstruction --> IROptimization["Optimize IR"]
    end
    
    IRPhase --> IOPhase
    
    subgraph IOPhase["6. I/O Mapping Phase"]
        IOMapper["I/O Mapper<br>TIoMapper"] --> LocationAssignment["Assign Locations"]
        LocationAssignment --> InterfaceMatching["Match Interfaces"]
    end
    
    IOPhase --> SPIRVPhase
    
    subgraph SPIRVPhase["7. SPIR-V Generation Phase"]
        SPIRVGen["SPIR-V Generator<br>TGlslangToSpvTraverser"] --> SPIRVTraversal["Traverse IR"]
        SPIRVTraversal --> SPIRVInstructionGen["Generate SPIR-V Instructions"]
        SPIRVInstructionGen --> SPIRVModule["Build SPIR-V Module"]
    end
    
    SPIRVPhase --> PostProcessPhase
    
    subgraph PostProcessPhase["8. Post-Processing Phase"]
        SPIRVRemapper["SPIR-V Remapper"] --> SPIRVOptimizer["SPIR-V Optimizer"]
        SPIRVOptimizer --> SPIRVValidator["SPIR-V Validator"]
    end
    
    PostProcessPhase --> FinalOutput["SPIR-V Binary Output"]
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:194-203](), [SPIRV/GlslangToSpv.cpp:121-290](), [StandAlone/StandAlone.cpp:146-167]()

## API Usage Examples

### Basic Compilation

The following shows a simplified example of using the glslang API to compile a shader:

```cpp
// Initialize glslang
ShInitialize();

// Create shader
const char* shaderSource = "void main() { ... }";
EShLanguage stage = EShLangVertex;
glslang::TShader shader(stage);
shader.setStrings(&shaderSource, 1);

// Set options
shader.setEnvInput(glslang::EShSourceGlsl, stage, glslang::EShClientVulkan, 100);
shader.setEnvClient(glslang::EShClientVulkan, glslang::EShTargetVulkan_1_0);
shader.setEnvTarget(glslang::EShTargetSpv, glslang::EShTargetSpv_1_0);

// Parse the shader
if (!shader.parse(&DefaultTBuiltInResource, 100, false, EShMsgDefault))
    return false;

// Link the shader (program with a single shader)
glslang::TProgram program;
program.addShader(&shader);
if (!program.link(EShMsgDefault))
    return false;

// Generate SPIR-V
std::vector<unsigned int> spirv;
glslang::GlslangToSpv(*program.getIntermediate(stage), spirv);

// Clean up
ShFinalize();
```

Sources: [StandAlone/StandAlone.cpp:146-167](), [glslang/Public/ShaderLang.h:1060-1136]()

## Error Handling and Diagnostics

The compilation pipeline includes comprehensive error handling and diagnostics. Errors and warnings are collected through an `infoSink` object and can be reported to the user.

### Error Messages

Error messages include:
- Source location (file, line, column)
- Error type (syntax error, semantic error, etc.)
- Detailed description of the issue

### Warning System

The warning system can be configured to report various levels of warnings, from strict (all warnings) to relaxed (only critical warnings).

Sources: [glslang/MachineIndependent/ParseHelper.cpp:209-215](), [StandAlone/StandAlone.cpp:144-160]()

## Summary

The glslang compilation pipeline transforms shader source code through multiple stages:
1. **Preprocessing** - Handles directives and macro expansion
2. **Lexical Analysis** - Tokenizes the source code
3. **Syntax Analysis** - Parses tokens into an AST
4. **Semantic Analysis** - Performs type checking and validation
5. **IR Generation** - Creates an intermediate representation
6. **I/O Mapping** - Maps shader inputs and outputs
7. **SPIR-V Generation** - Converts IR to SPIR-V instructions
8. **Post-Processing** - Optimizes and validates SPIR-V

This pipeline provides a robust and efficient mechanism for compiling shader code for various graphics APIs, with a focus on generating SPIR-V for Vulkan and OpenGL.

Sources: [glslang/MachineIndependent/ParseHelper.cpp:194-203](), [SPIRV/GlslangToSpv.cpp:121-290](), [StandAlone/StandAlone.cpp:146-167]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [StandAlone/Worklist.h](StandAlone/Worklist.h)
- [glslang/GenericCodeGen/CodeGen.cpp](glslang/GenericCodeGen/CodeGen.cpp)
- [glslang/GenericCodeGen/Link.cpp](glslang/GenericCodeGen/Link.cpp)
- [glslang/HLSL/pch.h](glslang/HLSL/pch.h)
- [glslang/Include/InitializeGlobals.h](glslang/Include/InitializeGlobals.h)
- [glslang/Include/PoolAlloc.h](glslang/Include/PoolAlloc.h)
- [glslang/Include/ShHandle.h](glslang/Include/ShHandle.h)
- [glslang/MachineIndependent/PoolAlloc.cpp](glslang/MachineIndependent/PoolAlloc.cpp)
- [glslang/OSDependent/Unix/ossource.cpp](glslang/OSDependent/Unix/ossource.cpp)
- [glslang/OSDependent/Windows/ossource.cpp](glslang/OSDependent/Windows/ossource.cpp)
- [glslang/OSDependent/osinclude.h](glslang/OSDependent/osinclude.h)

</details>



## Overview

The glslang memory management system provides efficient allocation strategies for shader compilation, which typically involves many small, short-lived allocations followed by bulk deallocation. This document describes the pool-based memory allocation system used throughout glslang to optimize memory usage during shader compilation.

This page covers the internal memory management architecture. For information about how this system integrates with the Symbol Table, see [Symbol Table](#2.3).

Sources: [glslang/Include/PoolAlloc.h:44-62]()

## Core Concepts

Glslang's memory management is built around a custom pool allocator designed with the following goals:

1. Make individual allocations efficient by pre-allocating blocks of memory
2. Avoid the overhead of individual deallocations
3. Prevent memory leaks through collective deallocation
4. Support debug features for memory corruption detection

The system addresses the specific memory patterns of shader compilation, where many small objects are created during parsing and semantic analysis, and then all can be released at once after compilation completes.

Sources: [glslang/Include/PoolAlloc.h:44-62](), [glslang/MachineIndependent/PoolAlloc.cpp:69-72]()

## Pool Allocator Architecture

```mermaid
classDiagram
    class TPoolAllocator {
        -pageSize: size_t
        -alignment: size_t
        -alignmentMask: size_t
        -currentPageOffset: size_t
        -tHeader* freeList
        -tHeader* inUseList
        -tAllocStack stack
        +push()
        +pop()
        +popAll()
        +allocate(size_t numBytes): void*
    }
    
    class tHeader {
        +tHeader* nextPage
        +size_t pageCount
        +TAllocation* lastAllocation
    }
    
    class TAllocation {
        -size_t size
        -unsigned char* mem
        -TAllocation* prevAlloc
        +check()
        +checkAllocList()
    }
    
    class pool_allocator~T~ {
        +allocate(size_t n): T*
        +deallocate(T* p, size_t n): void
        +construct(T* p, const T& val): void
        +destroy(T* p): void
    }
    
    TPoolAllocator "1" -- "many" tHeader : manages
    tHeader "1" -- "many" TAllocation : tracks
    pool_allocator~T~ --> TPoolAllocator : uses
```

The `TPoolAllocator` class manages memory in fixed-size "pages" that are allocated from the system heap. Instead of allocating each object individually, the pool allocator maintains these larger blocks and allocates smaller pieces from them as needed.

Sources: [glslang/Include/PoolAlloc.h:154-254](), [glslang/MachineIndependent/PoolAlloc.cpp:69-106]()

### Memory Page Management

```mermaid
graph TD
    subgraph "TPoolAllocator"
        Pages["Memory Pages"]
        InUseList["inUseList<br>(Pages in Use)"]
        FreeList["freeList<br>(Available Pages)"]
        CurrentOffset["currentPageOffset<br>(Next Available Byte)"]
        
        Pages --> InUseList
        Pages --> FreeList
        InUseList --> CurrentOffset
    end
    
    subgraph "Allocation States"
        A["Initial State"]
        B["After Allocations"]
        C["After pop()"]
        
        A --> B
        B --> C
        C -->|"push() -> new state"| A
    end
    
    Client["Client Code"] --> |"allocate()"| Pages
    Client --> |"push()/pop()"| Pages
```

Memory in the pool allocator is organized as follows:

1. **Pages**: Fixed-size memory blocks (default 8KB, but at least 4KB)
2. **inUseList**: Linked list of pages currently in use
3. **freeList**: Linked list of previously allocated but now available pages
4. **currentPageOffset**: Pointer to the next available byte in the current page

When an allocation is made:
1. If there's enough space in the current page, memory is allocated from it
2. If not, a new page is either taken from the free list or allocated from the system
3. For large allocations (exceeding page size), a multi-page block is allocated directly

Sources: [glslang/MachineIndependent/PoolAlloc.cpp:224-295](), [glslang/Include/PoolAlloc.h:234-246]()

### Push/Pop Memory Model

The pool allocator implements a stack-based memory model with push/pop operations:

- `push()`: Saves the current allocation state on a stack
- `pop()`: Restores the previous allocation state, effectively freeing all memory allocated since the matching push
- `popAll()`: Frees all allocated memory

This model allows for efficient allocation and deallocation of memory in nested scopes, which is particularly useful during recursive parsing and semantic analysis.

```mermaid
sequenceDiagram
    participant C as Client Code
    participant P as TPoolAllocator
    participant OS as Operating System
    
    Note over C,P: Initial state (empty pool)
    
    C->>P: push()
    P->>P: Save current state
    
    C->>P: allocate(size1)
    P->>OS: Allocate page (if needed)
    P->>C: Return memory pointer
    
    C->>P: allocate(size2)
    P->>C: Return memory pointer
    
    C->>P: push()
    P->>P: Save current state
    
    C->>P: allocate(size3)
    P->>C: Return memory pointer
    
    C->>P: pop()
    P->>P: Restore previous state
    Note right of P: Memory from size3 allocation<br>is available for reuse
    
    C->>P: allocate(size4)
    P->>C: Return memory pointer (might reuse memory from size3)
    
    C->>P: pop()
    P->>P: Restore initial state
    Note right of P: All allocations are now available for reuse
```

Sources: [glslang/MachineIndependent/PoolAlloc.cpp:167-222](), [glslang/Include/PoolAlloc.h:164-178]()

## Thread Safety and Global Access

The memory management system provides thread-specific pool allocators to ensure thread safety:

```mermaid
graph TD
    subgraph "Thread Management"
        GetThreadPoolAllocator["GetThreadPoolAllocator()"]
        SetThreadPoolAllocator["SetThreadPoolAllocator()"]
        ThreadLocal["thread_local TPoolAllocator*<br>threadPoolAllocator"]
        DefaultAllocator["GetDefaultThreadPoolAllocator()"]
        
        GetThreadPoolAllocator --> ThreadLocal
        ThreadLocal --> DefaultAllocator
        SetThreadPoolAllocator --> ThreadLocal
    end
    
    subgraph "Client Usage"
        Client1["Thread 1"] --> GetThreadPoolAllocator
        Client2["Thread 2"] --> GetThreadPoolAllocator
        Client3["Thread 3"] --> GetThreadPoolAllocator
    end
```

Each thread has its own pool allocator, accessed through `GetThreadPoolAllocator()`. This function returns either:
1. A thread-specific allocator set via `SetThreadPoolAllocator()`
2. A default thread-local allocator if none has been explicitly set

This ensures that different threads can perform shader compilations without interfering with each other's memory allocations.

Sources: [glslang/MachineIndependent/PoolAlloc.cpp:47-67](), [glslang/Include/PoolAlloc.h:256-263]()

## STL Compatibility

The memory system includes an STL-compatible allocator wrapper (`pool_allocator<T>`) that can be used with standard containers:

```cpp
// Example usage with STL containers
std::vector<int, glslang::pool_allocator<int>> myVector;
std::map<std::string, float, std::less<std::string>, 
         glslang::pool_allocator<std::pair<const std::string, float>>> myMap;
```

The `pool_allocator<T>` class implements the standard allocator interface but uses the pool allocator internally. This allows STL containers to benefit from the pool allocation strategy while maintaining standard container semantics.

Key characteristics:
- Allocates memory from the thread's pool allocator
- Does not actually free memory on deallocation (as per the pool allocator design)
- Still calls destructors for objects when they are removed from containers

Sources: [glslang/Include/PoolAlloc.h:272-324]()

## Debug Features

In debug builds, the memory management system includes guard blocks to detect memory corruption:

```mermaid
graph LR
    subgraph "Debug Allocation Layout"
        direction LR
        Header["tHeader"]
        PreGuard["Pre-Guard Block<br>(16 bytes, 0xFB)"]
        UserData["User Data<br>(Filled with 0xCD)"]
        PostGuard["Post-Guard Block<br>(16 bytes, 0xFE)"]
        
        Header --> PreGuard
        PreGuard --> UserData
        UserData --> PostGuard
    end
    
    subgraph "Release Allocation Layout"
        direction LR
        UserDataOnly["User Data"]
    end
```

When `GUARD_BLOCKS` is defined (by default in debug builds):
1. Each allocation includes guard blocks before and after the user data
2. Guard blocks are filled with sentinel values (0xFB/0xFE)
3. User data is filled with a pattern (0xCD)
4. Allocations are tracked in a linked list
5. The `check()` method can verify guard blocks are intact

This helps detect memory corruption issues like buffer overflows and use-after-free errors during development.

Sources: [glslang/Include/PoolAlloc.h:40-42](), [glslang/Include/PoolAlloc.h:76-138](), [glslang/MachineIndependent/PoolAlloc.cpp:141-165]()

## Integration With Compiler Components

The pool allocator is integrated into various compiler components:

```mermaid
graph TD
    subgraph "Compiler Components"
        TShHandleBase["TShHandleBase"]
        TCompiler["TCompiler"]
        TLinker["TLinker"]
        TUniformMap["TUniformMap"]
        
        TShHandleBase --> TCompiler
        TShHandleBase --> TLinker
        TShHandleBase --> TUniformMap
    end
    
    subgraph "Memory Management"
        TPoolAllocator["TPoolAllocator"]
    end
    
    TShHandleBase --> TPoolAllocator
```

Each major compiler component derived from `TShHandleBase` contains its own `TPoolAllocator` instance. This allows each component to manage its memory independently while using the efficient pool allocation strategy.

The shader compilation process uses the pool allocator for:
1. Symbol table entries
2. Abstract syntax tree nodes
3. Intermediate representation structures
4. Type information
5. Various temporary data structures

Sources: [glslang/Include/ShHandle.h:57-67]()

## Memory Usage Diagnostics

The system includes basic memory usage diagnostics:

- `OS_DumpMemoryCounters()`: Platform-specific function to report memory usage
- Statistics tracking in `TPoolAllocator` (number of calls, total bytes allocated)

These features can be used to monitor memory consumption during shader compilation, especially useful for performance optimization and debugging memory-intensive operations.

Sources: [glslang/OSDependent/Unix/ossource.cpp:50-60](), [glslang/OSDependent/Windows/ossource.cpp:56-65](), [glslang/OSDependent/osinclude.h:41]()

## Performance Considerations

The pool allocator significantly improves performance in several ways:

1. **Reduced Allocation Overhead**: Minimizes system calls for memory allocation
2. **Improved Cache Locality**: Related objects tend to be allocated together in memory
3. **Eliminated Free Operations**: No need to individually free each allocation
4. **Efficient Memory Reuse**: Pages are kept in a free list for reuse

These characteristics make the pool allocator particularly well-suited for the shader compilation process, which involves many small, temporary allocations with predictable lifetimes.

Sources: [glslang/Include/PoolAlloc.h:50-55](), [glslang/MachineIndependent/PoolAlloc.cpp:224-238]()

---

# Page: Symbol Table

# Symbol Table

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [glslang/MachineIndependent/SymbolTable.cpp](glslang/MachineIndependent/SymbolTable.cpp)
- [glslang/MachineIndependent/SymbolTable.h](glslang/MachineIndependent/SymbolTable.h)

</details>



The Symbol Table is a core component of the glslang parsing infrastructure that tracks identifiers (variables, functions, types) during shader compilation. It manages name resolution, scoping, and type information necessary for semantic analysis of GLSL and HLSL shaders.

The symbol table is hierarchically organized as a stack of scopes that handle name visibility rules, allowing for efficient symbol lookup while respecting shader language scoping semantics. For information about how the symbol table interacts with the preprocessor, see [Preprocessor](#3.3), and for details on how parsed symbols are used in the intermediate representation, see [Intermediate Representation](#4).

## Design and Architecture

The symbol table is designed with these key characteristics:

- **Reusability**: The same symbol table can be used for multiple shader compilations, preserving built-in symbols
- **Name mangling**: Used to create unique identifiers for functions, allowing for overloading
- **Hierarchical scoping**: Implemented as a stack of symbol tables, with lookups starting from the top
- **Constant tracking**: Compile-time constants are stored in the symbol table to enable constant folding

```mermaid
classDiagram
    direction LR
    TSymbol <|-- TVariable
    TSymbol <|-- TFunction
    TSymbol <|-- TAnonMember
    
    TSymbolTable "1" *-- "many" TSymbolTableLevel
    TSymbolTableLevel "1" *-- "many" TSymbol
    
    class TSymbol {
        -TString* name
        -TString* mangledName
        -long long uniqueId
        +getType() : const TType&
        +getName() : const TString&
    }
    class TVariable {
        -TType type
        -TConstUnionArray constArray
        +getAsVariable() : TVariable*
    }
    class TFunction {
        -TParamList parameters
        -TType returnType
        -TOperator op
        +getAsFunction() : TFunction*
        +addParameter(TParameter&)
    }
    class TAnonMember {
        -TVariable& anonContainer
        -unsigned int memberNumber
        +getAsAnonMember() : TAnonMember*
    }
    class TSymbolTableLevel {
        -tLevel level
        +insert(TSymbol&) : bool
        +find(const TString&) : TSymbol*
    }
    class TSymbolTable {
        -vector~TSymbolTableLevel*~ table
        +push()
        +pop()
        +find(const TString&) : TSymbol*
    }
```

Sources: [glslang/MachineIndependent/SymbolTable.h:77-144](), [glslang/MachineIndependent/SymbolTable.h:156-217](), [glslang/MachineIndependent/SymbolTable.h:243-359](), [glslang/MachineIndependent/SymbolTable.h:367-407](), [glslang/MachineIndependent/SymbolTable.h:409-606](), [glslang/MachineIndependent/SymbolTable.h:608-953]()

## Symbol Class Hierarchy

### Base Symbol Class

The `TSymbol` class serves as the foundation for all symbols in the shader. It provides common properties like name, mangled name, and a unique identifier, along with methods for accessing symbol information.

Key properties of all symbols:
- **Name**: The original identifier as it appears in shader code
- **Mangled Name**: Uniquely identifies the symbol, particularly important for functions
- **Unique ID**: Used for cross-scope comparisons during code generation
- **Extensions**: Optional language extensions required for this symbol
- **Read-only Flag**: Prevents modification of shared symbols

### Symbol Types

| Symbol Type | Purpose | Key Features |
| ----------- | ------- | ------------ |
| `TVariable` | Represents variables, parameters, and constants | Stores type information and optional constant values |
| `TFunction` | Represents function declarations and definitions | Manages parameter list, return type, and overloading |
| `TAnonMember` | Represents members of anonymous blocks | Points to its container and tracks member number |

Sources: [glslang/MachineIndependent/SymbolTable.h:84-144](), [glslang/MachineIndependent/SymbolTable.h:156-217](), [glslang/MachineIndependent/SymbolTable.h:243-359](), [glslang/MachineIndependent/SymbolTable.h:367-407]()

## Symbol Table Structure and Scoping

The symbol table is organized as a stack of levels, where each level represents a scope. The `TSymbolTable` class manages this stack, providing methods to push and pop scopes as well as to find symbols across all scopes.

```mermaid
graph TD
    subgraph "Symbol Table Levels"
        direction TB
        L0["Level 0:<br>Common Built-ins"]
        L1["Level 1:<br>Per-stage Built-ins"]
        L2["Level 2:<br>Compile-specific Built-ins"]
        L3["Level 3:<br>User Globals"]
        L4["Level 4+:<br>User Local Scopes"]
        
        L0 --> L1 --> L2 --> L3 --> L4
    end
    
    subgraph "Symbol Lookup Flow"
        direction TB
        ID["Shader Identifier"]
        CL["Check Current Level"]
        PL["Check Previous Level"]
        NF["Symbol Not Found"]
        SF["Symbol Found"]
        
        ID --> CL
        CL -->|Not Found| PL
        PL -->|Not Found| NF
        CL -->|Found| SF
        PL -->|Found| SF
    end
    
    subgraph "Symbol Types in Table"
        V["Variables<br>(TVariable)"]
        F["Functions<br>(TFunction)"]
        AM["Anonymous Members<br>(TAnonMember)"]
    end
    
    L3 -.-> V & F & AM
    L4 -.-> V & F & AM
```

Sources: [glslang/MachineIndependent/SymbolTable.h:608-953](), [glslang/MachineIndependent/SymbolTable.h:647-650]()

### Symbol Table Levels

The symbol table uses a convention for different levels in the stack:

| Level | Purpose | Characteristics |
| ----- | ------- | --------------- |
| 0 | Common built-ins | Shared across all stages and compilations |
| 1 | Per-stage built-ins | Shared across compilations but specific to each shader stage |
| 2 | Compile-specific built-ins | Context-dependent built-ins or redeclarations |
| 3 | User shader globals | Global variables and functions defined in the shader |
| 4+ | Local scopes | Function bodies, compound statements, etc. |

Each level is represented by a `TSymbolTableLevel` instance, which manages a map of symbols at that scope.

Sources: [glslang/MachineIndependent/SymbolTable.h:644-650]()

## Symbol Lookup and Insertion

### Symbol Insertion

When a symbol is inserted into the symbol table:

1. It is assigned a unique ID
2. The system checks for name conflicts (function/variable with same name)
3. For functions, it checks for built-in redeclarations if needed
4. The symbol is inserted into the current (top) level of the table

Anonymous blocks receive special handling, with their members being exposed in the current scope.

### Symbol Lookup

Symbol lookup is performed hierarchically:

1. Start at the current (top) level
2. If the symbol is not found, proceed to the next level down
3. Continue until the symbol is found or all levels are searched
4. Return the first matching symbol found

For functions, the system can return a list of all overloaded functions with the same name.

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant SymTable as "TSymbolTable"
    participant Level as "TSymbolTableLevel"
    participant Symbol as "TSymbol"
    
    Parser->>SymTable: find(name)
    activate SymTable
    
    SymTable->>Level: find(name) at current level
    activate Level
    Level-->>SymTable: symbol or nullptr
    deactivate Level
    
    alt symbol not found
        SymTable->>Level: find(name) at previous level
        activate Level
        Level-->>SymTable: symbol or nullptr
        deactivate Level
    end
    
    SymTable-->>Parser: found symbol or nullptr
    deactivate SymTable
    
    alt inserting new symbol
        Parser->>SymTable: insert(symbol)
        activate SymTable
        
        SymTable->>SymTable: assign uniqueId
        SymTable->>Level: insert(symbol) at current level
        activate Level
        Level-->>SymTable: success/failure
        deactivate Level
        
        SymTable-->>Parser: success/failure
        deactivate SymTable
    end
```

Sources: [glslang/MachineIndependent/SymbolTable.h:698-725](), [glslang/MachineIndependent/SymbolTable.h:783-806]()

## Name Mangling

Name mangling is used to create unique identifiers for functions, enabling support for function overloading. The mangled name includes:

1. The function's base name
2. A representation of parameter types

For types (used in mangling), the system uses a convention that encodes:
- Basic type (float, int, etc.)
- Vector/matrix size
- Array dimensions
- Struct/block information
- Sampler characteristics

The `buildMangledName` method in `TType` generates these type encodings for mangling.

Sources: [glslang/MachineIndependent/SymbolTable.cpp:56-203]()

## Special Features

### Constant Tracking

Variables can hold constant values in the symbol table, enabling compile-time constant folding and propagation. The `TVariable` class includes a `constArray` field to store these values.

### Extension Requirements

Symbols can have associated extension requirements, indicating that specific language extensions must be enabled to use them. Both functions and variables can track required extensions.

### Anonymous Blocks

The symbol table has special handling for anonymous blocks (like interface blocks in GLSL), making their members visible in the enclosing scope through `TAnonMember` objects.

### Symbol Table Cloning

The symbol table supports cloning to preserve effort in creating and loading built-in symbols while allowing modifications for specific compilations. This is implemented through `clone()` methods in each class.

Sources: [glslang/MachineIndependent/SymbolTable.h:110-119](), [glslang/MachineIndependent/SymbolTable.h:183-199](), [glslang/MachineIndependent/SymbolTable.h:367-407](), [glslang/MachineIndependent/SymbolTable.cpp:446-488](), [glslang/MachineIndependent/SymbolTable.cpp:490-500]()

## Integration with Compilation Pipeline

The symbol table is a critical component in the shader compilation pipeline, interfacing with:

1. **Parser**: Populates the symbol table during parsing
2. **Type Checking**: Uses the symbol table to verify type correctness
3. **Intermediate Representation**: References symbols in the symbol table
4. **Error Reporting**: Reports issues with symbol redefinitions, type mismatches, etc.

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        PP["Preprocessor"]
        Scanner["Scanner/Lexer"]
        Parser["Parser"]
        TypeCheck["Type Checking"]
        IR["Intermediate Representation"]
        SPIRV["SPIR-V Generation"]
    end
    
    subgraph "Symbol Table Components"
        ST["TSymbolTable"]
        STL["TSymbolTableLevel"]
        Sym["TSymbol"]
        Var["TVariable"]
        Func["TFunction"]
        Anon["TAnonMember"]
    end
    
    PP --> Scanner --> Parser
    Parser -->|"insert/find"| ST
    Parser --> TypeCheck
    TypeCheck -->|"find/getType"| ST
    TypeCheck --> IR
    IR -->|"getUniqueId/getType"| ST
    IR --> SPIRV
    
    ST -->|"manages"| STL
    STL -->|"contains"| Sym
    Sym -->|"specializes as"| Var
    Sym -->|"specializes as"| Func
    Sym -->|"specializes as"| Anon
```

Sources: Based on the architectural diagrams provided in the prompt

## Debugging Support

The symbol table includes debugging capabilities that allow for inspection of its contents:

- `dump()` methods in all classes to print symbol information
- Support for detailed or concise dumping of symbols
- Extension information dumping

These features are useful for troubleshooting parsing issues and for understanding the internal structure of shaders.

Sources: [glslang/MachineIndependent/SymbolTable.cpp:209-236](), [glslang/MachineIndependent/SymbolTable.cpp:238-260](), [glslang/MachineIndependent/SymbolTable.cpp:262-266](), [glslang/MachineIndependent/SymbolTable.cpp:268-281]()

---

# Page: Frontend Parsing

# Frontend Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [Test/badMacroArgs.frag](Test/badMacroArgs.frag)
- [Test/baseResults/badMacroArgs.frag.out](Test/baseResults/badMacroArgs.frag.out)
- [Test/baseResults/cppComplexExpr.vert.out](Test/baseResults/cppComplexExpr.vert.out)
- [Test/baseResults/cppNest.vert.out](Test/baseResults/cppNest.vert.out)
- [Test/baseResults/cppSimple.vert.out](Test/baseResults/cppSimple.vert.out)
- [Test/cppComplexExpr.vert](Test/cppComplexExpr.vert)
- [Test/cppIndent.vert](Test/cppIndent.vert)
- [Test/cppNest.vert](Test/cppNest.vert)
- [Test/cppSimple.vert](Test/cppSimple.vert)
- [glslang/Include/Common.h](glslang/Include/Common.h)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/Scan.h](glslang/MachineIndependent/Scan.h)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [glslang/MachineIndependent/preprocessor/Pp.cpp](glslang/MachineIndependent/preprocessor/Pp.cpp)
- [glslang/MachineIndependent/preprocessor/PpAtom.cpp](glslang/MachineIndependent/preprocessor/PpAtom.cpp)
- [glslang/MachineIndependent/preprocessor/PpContext.cpp](glslang/MachineIndependent/preprocessor/PpContext.cpp)
- [glslang/MachineIndependent/preprocessor/PpContext.h](glslang/MachineIndependent/preprocessor/PpContext.h)
- [glslang/MachineIndependent/preprocessor/PpScanner.cpp](glslang/MachineIndependent/preprocessor/PpScanner.cpp)
- [glslang/MachineIndependent/preprocessor/PpTokens.cpp](glslang/MachineIndependent/preprocessor/PpTokens.cpp)
- [glslang/MachineIndependent/preprocessor/PpTokens.h](glslang/MachineIndependent/preprocessor/PpTokens.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)

</details>



This page documents the front-end parsing infrastructure in glslang, which is responsible for transforming shader source code (GLSL or HLSL) into an internal Abstract Syntax Tree (AST) representation. This is the first major phase in the shader compilation pipeline, preceding the Intermediate Representation (IR) generation and SPIR-V code generation.

For information about the Intermediate Representation that parsing produces, see [Intermediate Representation](#4). For details on HLSL-specific parsing, see [HLSL Parsing](#3.2).

## 1. Frontend Parsing Architecture

The frontend parsing subsystem in glslang consists of several components that work together to process shader source code:

```mermaid
flowchart TD
    ShaderSource["Shader Source Code"]
    PP["Preprocessor (Pp.cpp)"]
    Scanner["Scanner/Lexer (Scan.cpp)"]
    Parser["Parser (glslang.y)"]
    SymbolTable["Symbol Table (SymbolTable.cpp)"]
    AST["Abstract Syntax Tree"]
    
    ShaderSource --> PP
    PP --> Scanner
    Scanner --> Parser
    Parser <--> SymbolTable
    Parser --> AST

    subgraph ParseContext
        direction TB
        ParseHelper["ParseHelper (ParseHelper.cpp)"]
        Tokens["Token Processing"]
        ErrorHandling["Error Reporting"]
        
        ParseHelper --- Tokens
        ParseHelper --- ErrorHandling
    end

    Parser <--> ParseContext
```

**Diagram: Frontend Parsing Architecture**

The parsing process involves the following key components:

1. **Preprocessor**: Handles directives like `#include`, `#define`, and conditional compilation.
2. **Scanner/Lexer**: Breaks down the preprocessed source into tokens.
3. **Parser**: Applies grammar rules to build an Abstract Syntax Tree (AST).
4. **Parse Context**: Provides helper functions and state for the parsing process.
5. **Symbol Table**: Tracks identifiers, their types, and scopes.

Sources: [glslang/MachineIndependent/ParseHelper.cpp:186-203](), [glslang/MachineIndependent/preprocessor/Pp.cpp](), [glslang/MachineIndependent/Scan.cpp]()

## 2. Parsing Process

The following diagram shows the detailed sequence of how shader code moves through the parsing pipeline:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant TParseContext as TParseContext
    participant TPpContext as TPpContext
    participant TInputScanner as TInputScanner
    participant yy as Parser (yyparse)
    participant ST as Symbol Table
    
    Client->>TParseContext: parseShaderStrings()
    activate TParseContext
    TParseContext->>TPpContext: setInput()
    activate TPpContext
    TParseContext->>yy: yyparse()
    activate yy
    
    loop For each token
        yy->>TPpContext: Get next token
        TPpContext->>TInputScanner: Read
        TInputScanner-->>TPpContext: Token
        
        alt Token requires symbol lookup
            yy->>ST: Find symbol
            ST-->>yy: Symbol info
        end
        
        yy->>TParseContext: Build AST node
    end
    
    yy-->>TParseContext: Return success/fail
    deactivate yy
    TParseContext->>TParseContext: finish()
    TParseContext-->>Client: Return result
    deactivate TParseContext
```

**Diagram: Parsing Process Sequence**

The primary entry point for the parsing process is the `parseShaderStrings` method in `TParseContext`, which:

1. Sets up the preprocessor context with the input source code
2. Calls the Bison-generated `yyparse` function to initiate parsing
3. Processes tokens and builds the AST
4. Performs final processing with the `finish` method

Sources: [glslang/MachineIndependent/ParseHelper.cpp:192-203](), [glslang/MachineIndependent/glslang.y]()

## 3. Key Components

### 3.1 Preprocessor

The preprocessor handles preprocessing directives in the shader source before actual parsing begins. It handles:

- Macro definitions and expansions
- Conditional compilation (`#ifdef`, `#if`, etc.)
- File inclusion
- Pragma directives

The preprocessor is implemented primarily in `Pp.cpp` and related files in the `preprocessor` directory. It's controlled by the `TPpContext` class, which maintains the preprocessor state.

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp](), [glslang/MachineIndependent/preprocessor/PpContext.h]()

### 3.2 Scanner/Lexer

The scanner (or lexer) reads the preprocessed input and converts it into a stream of tokens for the parser. It handles:

- Identifying lexical tokens (identifiers, literals, operators, etc.)
- Tracking source locations for error reporting
- Handling whitespace and comments

The lexical scanner is implemented in `Scan.cpp` and is defined with the `TInputScanner` class. The scanner and preprocessor work closely together.

Sources: [glslang/MachineIndependent/Scan.cpp](), [glslang/MachineIndependent/Scan.h]()

### 3.3 Parser

The parser is the core of the frontend processing. It:

- Applies grammar rules to the token stream
- Builds the Abstract Syntax Tree (AST)
- Performs semantic checking during parsing
- Reports syntax errors

The parser is generated from the grammar defined in `glslang.y` using Bison. The grammar file defines productions for all GLSL language constructs. The generated parser function is `yyparse()`, which is called from `parseShaderStrings()`.

```
Sample Grammar Rules (simplified):

translation_unit:
    external_declaration
    | translation_unit external_declaration

external_declaration:
    function_definition
    | declaration
```

Sources: [glslang/MachineIndependent/glslang.y](), [glslang/MachineIndependent/glslang_tab.cpp]()

### 3.4 Parse Context

The `TParseContext` class provides a context for the parsing process, including:

- Error reporting and recovery
- Symbol table management
- Type checking
- Setting up built-in functions and variables
- Handling language-specific features

It's a critical component that holds the state needed throughout the parsing process and provides helper functions for the parser.

The context is implemented in `ParseHelper.cpp` and its header.

Sources: [glslang/MachineIndependent/ParseHelper.cpp](), [glslang/MachineIndependent/ParseHelper.h]()

## 4. Symbol Table

The symbol table is a key data structure that:

- Tracks all identifiers (variables, functions, types, etc.)
- Manages scoping information
- Stores type information
- Facilitates name lookup during parsing

The symbol table is implemented in `SymbolTable.cpp` and is represented by the `TSymbolTable` class. It works closely with the parse context.

```mermaid
classDiagram
    class TSymbolTable {
        +push()
        +pop()
        +find()
        +insert()
        +insertBuilder()
        +copyUpDeferredInsert()
        +makeGlobalBuiltins()
    }
    
    class TSymbol {
        +getUniqueId()
        +getName()
        +getType()
    }
    
    class TVariable {
        +getConstArray()
        +getQualifier()
    }
    
    class TFunction {
        +getReturnType()
        +getParamCount()
    }
    
    TSymbolTable --> "0..*" TSymbol : contains
    TSymbol <|-- TVariable
    TSymbol <|-- TFunction
```

**Diagram: Symbol Table Class Structure**

Sources: [glslang/MachineIndependent/SymbolTable.cpp](), [glslang/MachineIndependent/ParseHelper.cpp:429-437]()

## 5. Error Handling

The frontend parsing system includes extensive error handling mechanisms:

1. **Error Detection**: The parser detects and reports syntax errors during parsing.
2. **Error Messages**: The parse context provides formatting and output of error messages.
3. **Recovery**: The system attempts to continue parsing after errors to find as many issues as possible.

Error handling is primarily implemented in the `TParseContext` class with methods like:

```cpp
void TParseContext::error(const TSourceLoc& loc, const char* message, const char* token)
void TParseContext::warn(const TSourceLoc& loc, const char* message, const char* token)
void TParseContext::ppError(const TSourceLoc& loc, const char* message, const char* token)
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:206-215]()

## 6. Integration with Downstream Stages

After the frontend parsing is complete, the resulting AST is ready for:

1. **Validation**: Checking for semantic errors and constraints
2. **Optimization**: Optional transformations on the AST
3. **IR Generation**: Converting the AST to glslang's Intermediate Representation
4. **SPIR-V Generation**: Final code generation for Vulkan/OpenGL consumption

The main integration point is the `TIntermediate` class, which the parser populates with the AST. This class then serves as the basis for all subsequent compilation stages.

Sources: [glslang/MachineIndependent/Intermediate.cpp](), [glslang/MachineIndependent/localintermediate.h]()

## 7. Initialization Process

Before parsing begins, the system initializes:

1. **Built-in Functions**: Sets up signatures for all built-in functions
2. **Built-in Variables**: Registers built-in variables like `gl_Position`
3. **Extension Support**: Prepares for handling extensions encountered in code
4. **Version/Profile Support**: Sets up environment based on language version and profile

This initialization process is critical to properly parse language features that depend on built-ins and extensions.

Sources: [glslang/MachineIndependent/Initialize.cpp](), [glslang/MachineIndependent/Versions.cpp]()

---

The frontend parsing system in glslang is a sophisticated multi-stage pipeline that transforms shader source code into an AST while providing robust error checking and recovery. It forms the foundation upon which the rest of the shader compilation process is built.

---

# Page: GLSL Parsing

# GLSL Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [Test/300layout.frag](Test/300layout.frag)
- [Test/300layout.vert](Test/300layout.vert)
- [Test/420.vert](Test/420.vert)
- [Test/430.vert](Test/430.vert)
- [Test/440.frag](Test/440.frag)
- [Test/badMacroArgs.frag](Test/badMacroArgs.frag)
- [Test/baseResults/300layout.frag.out](Test/baseResults/300layout.frag.out)
- [Test/baseResults/300layout.vert.out](Test/baseResults/300layout.vert.out)
- [Test/baseResults/420.vert.out](Test/baseResults/420.vert.out)
- [Test/baseResults/430.vert.out](Test/baseResults/430.vert.out)
- [Test/baseResults/440.frag.out](Test/baseResults/440.frag.out)
- [Test/baseResults/badMacroArgs.frag.out](Test/baseResults/badMacroArgs.frag.out)
- [Test/baseResults/cppComplexExpr.vert.out](Test/baseResults/cppComplexExpr.vert.out)
- [Test/baseResults/cppNest.vert.out](Test/baseResults/cppNest.vert.out)
- [Test/baseResults/cppSimple.vert.out](Test/baseResults/cppSimple.vert.out)
- [Test/baseResults/specExamples.frag.out](Test/baseResults/specExamples.frag.out)
- [Test/baseResults/specExamples.vert.out](Test/baseResults/specExamples.vert.out)
- [Test/cppComplexExpr.vert](Test/cppComplexExpr.vert)
- [Test/cppIndent.vert](Test/cppIndent.vert)
- [Test/cppNest.vert](Test/cppNest.vert)
- [Test/cppSimple.vert](Test/cppSimple.vert)
- [Test/specExamples.vert](Test/specExamples.vert)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)

</details>



This document details the GLSL parsing process within the glslang compiler. It explains how GLSL source code is tokenized, syntactically analyzed, and transformed into an intermediate representation (IR) that can later be converted to SPIR-V. For information about HLSL parsing, see [HLSL Parsing](#3.2), and for details about preprocessor handling, see [Preprocessor](#3.3).

## GLSL Parsing Overview

The GLSL parsing system takes shader source code as input and produces an Abstract Syntax Tree (AST), which is then converted to glslang's intermediate representation. The parsing process involves several key components:

1. **Token Scanner** - Breaks down GLSL source code into tokens
2. **Bison Parser** - Applies grammar rules to tokens to construct the AST
3. **Parse Context** - Manages parsing state and provides helper functions
4. **Symbol Table** - Tracks variables, functions, and types
5. **Type Manager** - Validates and manages GLSL types

The parsing process is integrated with the preprocessor, allowing for proper handling of preprocessing directives like `#include` and `#define`.

Sources: [glslang/MachineIndependent/ParseHelper.cpp:186-203](), [glslang/MachineIndependent/glslang.y:39-44]()

## Parser Architecture

### GLSL Parsing Pipeline

```mermaid
flowchart LR
    A["GLSL Source Code"] --> B["Preprocessor\n(TPpContext)"]
    B --> C["Scanner\n(TScanner)"]
    C -->|"tokens"| D["Parser\n(yyparse)"]
    D -->|"grammar rules"| E["Parse Context\n(TParseContext)"]
    E -->|"build nodes"| F["Intermediate\n(TIntermediate)"]
    F --> G["AST/IR"]
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:186-203](), [glslang/MachineIndependent/Scan.cpp:1-60]()

### Parser Component Interaction

```mermaid
flowchart TD
    A["TParseContext"] -->|"inherits from"| B["TParseContextBase"]
    A -->|"uses"| C["TSymbolTable"]
    A -->|"builds"| D["TIntermediate"]
    A -->|"calls"| E["yyparse()"]
    E -->|"generates"| F["AST Nodes"]
    F -->|"added to"| D
    A -->|"sets up"| G["TScanner"]
    G -->|"provides tokens to"| E
    D -->|"represents"| H["Final AST/IR"]
```

Sources: [glslang/MachineIndependent/ParseHelper.h:41-43](), [glslang/MachineIndependent/ParseHelper.cpp:186-203]()

## Parsing Process Flow

The parsing process in glslang follows these steps:

1. **Initialization**: Create parsing context and symbol table
2. **Preprocessing**: Handle includes, defines, and other preprocessing directives
3. **Scanning**: Break down source into tokens
4. **Parsing**: Apply GLSL grammar rules using Bison-generated parser
5. **AST Construction**: Build abstract syntax tree nodes
6. **IR Generation**: Transform AST into intermediate representation
7. **Validation**: Perform semantic checks on the built IR

Sources: [glslang/MachineIndependent/ParseHelper.cpp:186-203](), [glslang/MachineIndependent/Initialize.cpp:430-445]()

### Entry Point and Setup

The parsing process begins with the `parseShaderStrings` method in `TParseContext`:

```
bool TParseContext::parseShaderStrings(TPpContext& ppContext, TInputScanner& input, bool versionWillBeError)
{
    currentScanner = &input;
    ppContext.setInput(input, versionWillBeError);
    yyparse(this);

    finish();

    return numErrors == 0;
}
```

This function sets up the input scanner, passes it to the preprocessor context, and calls the Bison-generated `yyparse` function with the current parse context. After parsing completes, the `finish()` method is called to finalize the process.

Sources: [glslang/MachineIndependent/ParseHelper.cpp:194-203]()

### Grammar Definition and Parsing Rules

The GLSL grammar is defined in `glslang.y`, which is a Bison grammar file. This file contains:

1. Terminal symbols (tokens) like `INT`, `FLOAT`, `IDENTIFIER`
2. Non-terminal symbols like expressions, statements, and declarations
3. Production rules defining how tokens combine into larger syntactic structures
4. Semantic actions that build AST nodes when rules are matched

When the Bison parser is generated from this grammar, it creates a state machine that consumes tokens and builds an abstract syntax tree according to the grammar rules.

Sources: [glslang/MachineIndependent/glslang.y:40-143]()

## Key Components in Detail

### TParseContext

`TParseContext` is the central class for managing the parsing process. It inherits from `TParseContextBase` and provides:

1. **Error handling functions** - Reports syntax and semantic errors
2. **Symbol management** - Interacts with the symbol table
3. **Type checking** - Validates type correctness
4. **AST building helpers** - Constructs intermediate representation nodes

It acts as the bridge between the Bison parser and the rest of the glslang compiler, maintaining state and providing helper functions for building the IR.

Sources: [glslang/MachineIndependent/ParseHelper.h:130-766](), [glslang/MachineIndependent/ParseHelper.cpp:52-128]()

### Scanner and Lexical Analysis

The scanner (`TScanner` class) is responsible for lexical analysis - breaking the source code into tokens. It:

1. Recognizes language elements like keywords, identifiers, and literals
2. Handles comments and whitespace
3. Processes string and numeric literals
4. Provides tokens to the parser when requested

The scanner uses a state machine to recognize tokens and is integrated with the preprocessor to handle preprocessor directives correctly.

Sources: [glslang/MachineIndependent/Scan.cpp:1-60]()

### Symbol Table Management

The `TSymbolTable` handles the management of symbols (variables, functions, and types) during parsing. It provides:

1. Symbol insertion and lookup
2. Scope management (pushing/popping scopes)
3. Symbol redefinition checking
4. Built-in symbol initialization

This enables proper variable referencing and type checking during the parsing process.

Sources: [glslang/MachineIndependent/SymbolTable.h](), [glslang/MachineIndependent/ParseHelper.cpp:438-538]()

### Intermediate Representation Building

During parsing, glslang builds an intermediate representation (IR) of the shader. Key classes involved are:

1. **TIntermediate** - The top-level container for the IR
2. **TIntermNode** - Base class for all IR nodes
3. **TIntermSymbol** - Represents variables and constants
4. **TIntermBinary/TIntermUnary** - Represents operations
5. **TIntermAggregate** - Represents function calls and declarations

The IR is a tree structure that represents the shader program, which can be traversed for optimization, code generation, or other analyses.

```mermaid
classDiagram
    class TIntermNode {
        +getAsSymbolNode() TIntermSymbol*
        +getAsBinaryNode() TIntermBinary*
        +getAsUnaryNode() TIntermUnary*
        +getAsAggregate() TIntermAggregate*
    }
    class TIntermSymbol {
        +getId() long long
        +getName() TString
        +getType() TType
    }
    class TIntermBinary {
        +getLeft() TIntermTyped*
        +getRight() TIntermTyped*
        +getOp() TOperator
    }
    class TIntermUnary {
        +getOperand() TIntermTyped*
        +getOp() TOperator
    }
    class TIntermAggregate {
        +getSequence() TIntermSequence
        +getOp() TOperator
    }
    
    TIntermNode <|-- TIntermSymbol
    TIntermNode <|-- TIntermBinary
    TIntermNode <|-- TIntermUnary
    TIntermNode <|-- TIntermAggregate
```

Sources: [glslang/Include/intermediate.h:42-47](), [glslang/MachineIndependent/Intermediate.cpp:62-104]()

## Common Parsing Operations

### Variable Declaration Handling

When a variable declaration is encountered in GLSL code, the parser:

1. Creates a type object (`TType`) representing the variable's type
2. Verifies the variable can be declared in the current scope
3. Adds the variable to the symbol table
4. Creates a symbol node in the IR if needed

Sources: [glslang/MachineIndependent/ParseHelper.cpp:438-538]()

### Expression Parsing

Expressions (like `a + b * c`) are parsed using grammar rules that handle operator precedence. The process involves:

1. Recognizing operands (variables, literals) and operators
2. Building a tree structure that represents the expression
3. Performing type checking and implicit conversions
4. Creating IR nodes for the expression

Sources: [glslang/MachineIndependent/Intermediate.cpp:118-227]()

### Function Handling

Function declarations and calls involve:

1. Parsing the function signature (return type, parameters)
2. Adding the function to the symbol table
3. For function definitions, parsing the function body
4. For function calls, verifying argument types and creating call nodes

Sources: [glslang/MachineIndependent/ParseHelper.cpp:438-538]()

## Error Handling

The parser provides detailed error reporting through the `TParseContext::error()` method. Common errors include:

1. Syntax errors (invalid token sequences)
2. Type mismatch errors
3. Undeclared identifier errors
4. Invalid operation errors

Error messages include source location information to help pinpoint the issue in the source code.

```
// Example error reporting
void TParseContext::error(const TSourceLoc& loc, const char* message, const char* token)
{
    infoSink.info.prefix(EPrefixError);
    infoSink.info.location(loc);
    infoSink.info << message << " '" << token << "'\n";
    ++numErrors;
}
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:107-115]()

## Integration with the Preprocessor

The parser works closely with the preprocessor, which:

1. Handles include files and macro expansion
2. Processes conditional compilation directives (#if, #ifdef)
3. Manages line number tracking for error reporting
4. Provides the scanner with preprocessed source code

This integration ensures that preprocessing directives are handled correctly before parsing begins.

Sources: [glslang/MachineIndependent/ParseHelper.cpp:186-203]()

## Type System and Validation

GLSL has a rich type system with:

1. Basic types (int, float, bool)
2. Vector and matrix types
3. Opaque types (samplers, images)
4. Structs and arrays

The parser validates type correctness during parsing, checking:

1. Operand type compatibility
2. Function argument types
3. Assignment compatibility
4. Qualifier validity (in, out, uniform)

Sources: [glslang/Include/Types.h:62-226]()

## Conclusion

The GLSL parsing system in glslang provides a robust framework for analyzing GLSL shader code and transforming it into an intermediate representation. This IR can then be optimized and converted to SPIR-V for use with Vulkan and other graphics APIs that consume SPIR-V. 

Understanding this parsing process is essential for adding new language features, fixing bugs, or extending the compiler to support new targets. The intermediate representation is a critical bridge between the high-level GLSL source code and the low-level SPIR-V bytecode.

Sources: [glslang/MachineIndependent/ParseHelper.cpp](), [glslang/MachineIndependent/glslang.y](), [glslang/MachineIndependent/Intermediate.cpp]()

---

# Page: HLSL Parsing

# HLSL Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/baseResults/hlsl.comparison.vec.frag.out](Test/baseResults/hlsl.comparison.vec.frag.out)
- [Test/baseResults/hlsl.float1.frag.out](Test/baseResults/hlsl.float1.frag.out)
- [Test/baseResults/hlsl.float4.frag.out](Test/baseResults/hlsl.float4.frag.out)
- [Test/baseResults/hlsl.frag.out](Test/baseResults/hlsl.frag.out)
- [Test/baseResults/hlsl.intrinsics.comp.out](Test/baseResults/hlsl.intrinsics.comp.out)
- [Test/baseResults/hlsl.intrinsics.frag.out](Test/baseResults/hlsl.intrinsics.frag.out)
- [Test/baseResults/hlsl.intrinsics.vert.out](Test/baseResults/hlsl.intrinsics.vert.out)
- [Test/baseResults/hlsl.matType.frag.out](Test/baseResults/hlsl.matType.frag.out)
- [Test/baseResults/hlsl.shapeConv.frag.out](Test/baseResults/hlsl.shapeConv.frag.out)
- [Test/baseResults/hlsl.swizzle.frag.out](Test/baseResults/hlsl.swizzle.frag.out)
- [Test/baseResults/hlsl.typedef.frag.out](Test/baseResults/hlsl.typedef.frag.out)
- [Test/hlsl.comparison.vec.frag](Test/hlsl.comparison.vec.frag)
- [Test/hlsl.frag](Test/hlsl.frag)
- [Test/hlsl.intrinsics.comp](Test/hlsl.intrinsics.comp)
- [Test/hlsl.intrinsics.frag](Test/hlsl.intrinsics.frag)
- [Test/hlsl.intrinsics.vert](Test/hlsl.intrinsics.vert)
- [Test/hlsl.shapeConv.frag](Test/hlsl.shapeConv.frag)
- [gtests/Hlsl.FromFile.cpp](gtests/Hlsl.FromFile.cpp)

</details>



## Purpose and Scope

This document describes how High-Level Shading Language (HLSL) source code is parsed in the glslang system. It covers the parsing process, key components, and supported language features. The scope includes the initial parsing of HLSL syntax through translation to glslang's intermediate representation (IR), which serves as input to the SPIR-V generator. For information about GLSL parsing, see [GLSL Parsing](#3.1). For details about the intermediate representation, see [Intermediate Representation](#4).

## Architecture Overview

The HLSL parsing subsystem fits into glslang's compilation pipeline as a front-end language parser that transforms HLSL shader code into the common glslang intermediate representation.

```mermaid
flowchart TB
    subgraph "HLSL Parsing System"
        direction TB
        HLSLSource["HLSL Source Code"] --> Preprocessor
        Preprocessor --> Scanner["Scanner/Lexer"]
        Scanner --> HlslParseHelper["HLSL Parse Helper"]
        HlslParseHelper -- "Builds" --> SymbolTable
        HlslParseHelper -- "Generates" --> TIntermediate["Intermediate Representation"]
    end
    
    subgraph "External Interfaces"
        direction TB
        CLI["Command-Line Interface"] --> HLSLSource
        CAPI["C API"] --> HLSLSource
        CPPAPI["C++ API"] --> HLSLSource
    end
    
    TIntermediate --> SPIRVGen["SPIR-V Generation"]
    
    classDef components fill:#f9f,stroke:#333,stroke-width:2px
    class HlslParseHelper,Scanner,Preprocessor,TIntermediate components
```

Sources: [Test/hlsl.shapeConv.frag](), [Test/hlsl.intrinsics.frag](), [gtests/Hlsl.FromFile.cpp]()

## Parsing Process

The HLSL parsing process transforms HLSL source code into glslang's intermediate representation through a series of stages:

```mermaid
sequenceDiagram
    participant Source as "HLSL Source"
    participant Scanner as "Scanner/Lexer"
    participant Parser as "HLSL Parse Helper"
    participant SymTab as "Symbol Table"
    participant IR as "Intermediate Representation"
    
    Source->>Scanner: Raw source text
    Scanner->>Parser: Token stream
    
    loop For each declaration/statement
        Parser->>SymTab: Register symbols
        Parser->>Parser: Semantic analysis
        Parser->>IR: Build IR nodes
    end
    
    Note over Parser,IR: Translation of HLSL-specific constructs
    
    Parser->>IR: Complete IR tree
```

Sources: [Test/baseResults/hlsl.intrinsics.frag.out](), [Test/baseResults/hlsl.shapeConv.frag.out]()

### Key Components

1. **HLSL Parse Helper**: The central component that processes the HLSL grammar, verifies semantics, and builds IR nodes. It handles HLSL-specific constructs and types.

2. **Symbol Table**: Tracks all declared identifiers including variables, functions, and types. It enables the parser to resolve symbols during semantic analysis.

3. **Intermediate Representation Builder**: Creates IR nodes that represent the parsed HLSL code in a language-agnostic form that can be used by the SPIR-V generator.

## HLSL Language Features

The HLSL parser supports a comprehensive set of language features, including:

### Types and Variables

| Feature | Description | Example from Tests |
|---------|-------------|-------------------|
| Scalar Types | Basic types like float, int, uint, bool | `float scalar = 2.0;` |
| Vector Types | Vector types with 1-4 components | `float4 v = 1;` |
| Matrix Types | Matrix types of various dimensions | `float4x4 matrix;` |
| Type Conversion | Implicit and explicit type conversions | `float3 MyVal = V;` (scalar to vector) |
| Type Definitions | Custom type aliases using typedef | `typedef float4 ColorType;` |

Sources: [Test/hlsl.float1.frag](), [Test/hlsl.shapeConv.frag](), [Test/baseResults/hlsl.matType.frag.out]()

### Expressions and Operators

The parser supports various operators, including:

- Arithmetic operators (+, -, *, /, %)
- Comparison operators (==, !=, <, >, <=, >=)
- Logical operators (&&, ||, !)
- Bitwise operators (&, |, ^, ~, <<, >>)
- Assignment operators (=, +=, -=, *=, /=, %=, etc.)
- Swizzle operations (e.g., `.xyz`, `.wwaa`)
- Type constructors (e.g., `float4(1.0, 2.0, 3.0, 4.0)`)

Sources: [Test/hlsl.swizzle.frag.out](), [Test/hlsl.comparison.vec.frag](), [Test/baseResults/hlsl.shapeConv.frag.out]()

### Intrinsic Functions

The HLSL parser supports a wide range of intrinsic functions. Some examples include:

| Category | Examples |
|----------|----------|
| Trigonometric | sin, cos, tan, asin, acos, atan, atan2 |
| Exponential | exp, exp2, log, log2, log10, pow |
| Geometric | dot, cross, length, normalize, distance |
| Type Conversion | asint, asfloat, asuint |
| Bit Manipulation | countbits, firstbithigh, firstbitlow, reversebits |
| Math | abs, ceil, floor, round, trunc, frac, clamp, lerp, step, smoothstep |
| Vector | all, any |
| Atomic | InterlockedAdd, InterlockedAnd, InterlockedOr, InterlockedXor |

Sources: [Test/hlsl.intrinsics.frag](), [Test/baseResults/hlsl.intrinsics.frag.out](), [Test/hlsl.intrinsics.vert](), [Test/baseResults/hlsl.intrinsics.comp.out]()

### Control Flow

The parser supports standard control flow statements:

- Conditional statements (if-else)
- Loops (for, while, do-while)
- Jump statements (break, continue, return)
- Switch statements

### Shader-Specific Features

- Entry point declarations with semantic annotations
- Uniform buffers (cbuffer, tbuffer)
- Resource binding (register annotations)
- Shader stage-specific built-ins

## Test Infrastructure

The glslang repository includes an extensive test suite for the HLSL parser, implemented in the gtests directory. The test infrastructure loads HLSL files, parses them, and verifies the results.

```mermaid
flowchart LR
    TestFiles["HLSL Test Files"]
    TestFramework["HlslCompileTest Framework"]
    ExpectedOutput["Expected Output Files"]
    ActualOutput["Actual Parse Output"]

    TestFiles --> TestFramework
    TestFramework --> ActualOutput
    ActualOutput -- "Compare" --> ExpectedOutput
    
    subgraph "Test Categories"
        BasicParsing["Basic Parsing"]
        Intrinsics["Intrinsic Functions"]
        TypeSystem["Type System"]
        Semantics["Semantic Analysis"]
        ControlFlow["Control Flow"]
        Vulkan["Vulkan-Specific Features"]
        Debug["Debug Information"]
    end
    
    TestFramework --> BasicParsing & Intrinsics & TypeSystem & Semantics & ControlFlow & Vulkan & Debug
```

Sources: [gtests/Hlsl.FromFile.cpp:156-464]()

## HLSL to IR Translation Examples

The following examples illustrate how HLSL constructs are translated into the intermediate representation:

### 1. Vector Type Conversion

HLSL allows implicit conversion between scalar and vector types. This example shows how a scalar is converted to a vector:

```hlsl
float V = 1;
float3 MyVal = V; // Scalar to vector conversion
```

This is translated into IR operations that construct a vector from the scalar value:

```
move second child to first child (temp 3-component vector of float)
  'MyVal' (temp 3-component vector of float)
  Construct vec3 (temp 3-component vector of float)
    'V' (temp float)
```

Sources: [Test/hlsl.shapeConv.frag:12-13](), [Test/baseResults/hlsl.shapeConv.frag.out:220-223]()

### 2. Intrinsic Function Call

HLSL intrinsic functions are mapped to corresponding operations in the IR:

```hlsl
float r053 = sin(inF0);
```

This translates to:

```
Sequence
  move second child to first child (temp float)
    'r053' (temp float)
    sine (temp float)
      'inF0' (in float)
```

Sources: [Test/hlsl.intrinsics.frag:76-77](), [Test/baseResults/hlsl.intrinsics.frag.out:307-309]()

## Supported Shader Stages

The HLSL parser supports all major shader stages:

- Vertex Shader
- Pixel/Fragment Shader
- Compute Shader
- Geometry Shader
- Hull/Tessellation Control Shader
- Domain/Tessellation Evaluation Shader
- Ray Tracing Shaders (Ray Generation, Miss, Any Hit, Closest Hit, Intersection, Callable)

Sources: [gtests/Hlsl.FromFile.cpp:73-77](), [gtests/Hlsl.FromFile.cpp:147-153]()

## Limitations and Challenges

While the HLSL parser in glslang is comprehensive, there are some challenges in translating HLSL to Vulkan SPIR-V:

1. **Resource Model Differences**: HLSL's resource model differs from SPIR-V/Vulkan, requiring special handling for resources and bindings.

2. **Matrix Layout**: HLSL uses row-major matrices by default, while GLSL/SPIR-V uses column-major, requiring adjustments during translation.

3. **Entry Point Adaptation**: HLSL entry points must be adapted to fit the Vulkan execution model.

4. **Semantics Mapping**: HLSL semantics must be mapped to corresponding SPIR-V/Vulkan concepts.

The parser includes specialized handling for these challenges to ensure correct translation to the intermediate representation.

Sources: [Test/baseResults/hlsl.float4.frag.out:58-74](), [Test/baseResults/hlsl.matType.frag.out:59-73]()

---

# Page: Preprocessor

# Preprocessor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/badMacroArgs.frag](Test/badMacroArgs.frag)
- [Test/baseResults/badMacroArgs.frag.out](Test/baseResults/badMacroArgs.frag.out)
- [Test/baseResults/cppComplexExpr.vert.out](Test/baseResults/cppComplexExpr.vert.out)
- [Test/baseResults/cppNest.vert.out](Test/baseResults/cppNest.vert.out)
- [Test/baseResults/cppSimple.vert.out](Test/baseResults/cppSimple.vert.out)
- [Test/cppComplexExpr.vert](Test/cppComplexExpr.vert)
- [Test/cppIndent.vert](Test/cppIndent.vert)
- [Test/cppNest.vert](Test/cppNest.vert)
- [Test/cppSimple.vert](Test/cppSimple.vert)
- [glslang/Include/Common.h](glslang/Include/Common.h)
- [glslang/MachineIndependent/Scan.h](glslang/MachineIndependent/Scan.h)
- [glslang/MachineIndependent/preprocessor/Pp.cpp](glslang/MachineIndependent/preprocessor/Pp.cpp)
- [glslang/MachineIndependent/preprocessor/PpAtom.cpp](glslang/MachineIndependent/preprocessor/PpAtom.cpp)
- [glslang/MachineIndependent/preprocessor/PpContext.cpp](glslang/MachineIndependent/preprocessor/PpContext.cpp)
- [glslang/MachineIndependent/preprocessor/PpContext.h](glslang/MachineIndependent/preprocessor/PpContext.h)
- [glslang/MachineIndependent/preprocessor/PpScanner.cpp](glslang/MachineIndependent/preprocessor/PpScanner.cpp)
- [glslang/MachineIndependent/preprocessor/PpTokens.cpp](glslang/MachineIndependent/preprocessor/PpTokens.cpp)
- [glslang/MachineIndependent/preprocessor/PpTokens.h](glslang/MachineIndependent/preprocessor/PpTokens.h)

</details>



The glslang preprocessor is a critical component of the shader compilation pipeline that handles preprocessing directives in GLSL/HLSL shader source code. This module processes directives like `#define`, `#include`, `#if`, and others before the actual parsing begins. It supports macro definitions, conditional compilation, token pasting, source file inclusion, and other standard preprocessing features.

For information about the parsing phase that follows preprocessing, see [GLSL Parsing](#3.1) and [HLSL Parsing](#3.2).

## Preprocessor in the Compilation Pipeline

The preprocessor sits at the beginning of the shader compilation process, immediately handling the raw source code before any language-specific parsing occurs.

```mermaid
flowchart LR
    ShaderSource["Shader Source<br>(GLSL/HLSL)"] --> Preprocessor
    
    subgraph "Preprocessing Phase"
        Preprocessor["Preprocessor<br>TPpContext"] --> TokenStream["Preprocessed<br>Token Stream"]
    end
    
    TokenStream --> Parser["Parser<br>TParseHelper"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> IR["Intermediate<br>Representation"]
    IR --> SPIRVGen["SPIR-V Generation"]
```

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:78-213](), [glslang/MachineIndependent/preprocessor/PpContext.h:82-99]()

## Preprocessor Architecture

The preprocessor's core is implemented through a series of interrelated components, with the `TPpContext` class serving as the central coordinator.

```mermaid
classDiagram
    class TPpContext {
        -TStringAtomMap atomStrings
        -TSymbolMap macroDefs
        -std::vector~tInput*~ inputStack
        -TShader::Includer& includer
        +int tokenize(TPpToken*)
        +int scanToken(TPpToken*)
        +MacroExpandResult MacroExpand(TPpToken*, bool, bool)
        +pushInput(tInput*)
        +popInput()
    }
    
    class tInput {
        +scan(TPpToken*): int
        +getch(): int
        +ungetch(): void
        +peekPasting(): bool
    }
    
    class tStringInput {
        +scan(TPpToken*): int
        +getch(): int
        +ungetch(): void
    }
    
    class tMacroInput {
        +scan(TPpToken*): int
        +getch(): int
        +ungetch(): void
        +MacroSymbol* mac
    }
    
    class TStringAtomMap {
        +getAtom(const char*): int
        +getAddAtom(const char*): int
        +getString(int): const char*
    }
    
    class MacroSymbol {
        +TVector~int~ args
        +TokenStream body
        +unsigned functionLike
        +unsigned busy
        +unsigned undef
    }
    
    class TPpToken {
        +TSourceLoc loc
        +bool space
        +char name[MaxTokenLength + 1]
        +union { int ival; double dval; long long i64val; }
    }

    tInput <|-- tStringInput
    tInput <|-- tMacroInput
    TPpContext "1" *-- "many" tInput : contains
    TPpContext "1" *-- "1" TStringAtomMap : uses
    TPpContext "1" *-- "many" MacroSymbol : maps
    tMacroInput -- MacroSymbol : references
    TPpContext -- TPpToken : processes
```

Sources: [glslang/MachineIndependent/preprocessor/PpContext.h:93-187](), [glslang/MachineIndependent/preprocessor/PpContext.h:195-206](), [glslang/MachineIndependent/preprocessor/PpContext.h:326-334]()

## Key Preprocessor Components

### TPpContext

The `TPpContext` class serves as the main controller for the preprocessing phase. It maintains:

- A symbol map for macro definitions
- A stack of input sources
- Methods for handling each preprocessor directive
- Evaluation functions for preprocessor expressions
- State tracking for conditional directives

### Input Handling

The preprocessor uses a stack-based approach to handle different input sources:

- `tInput`: Abstract base class for all input sources
- `tStringInput`: Handles raw source text input
- `tMacroInput`: Handles input from macro expansions
- `tTokenInput`: Handles token streams for macro body playback
- `TokenizableIncludeFile`: Handles included files

The input stack allows for seamless switching between different input sources, which is essential for macro expansion and handling include directives.

Sources: [glslang/MachineIndependent/preprocessor/PpContext.h:206-227](), [glslang/MachineIndependent/preprocessor/PpContext.h:547-627]()

## Directive Processing

The preprocessor handles various directives through specialized methods in `TPpContext`:

| Directive | Handling Method | Description |
|-----------|-----------------|-------------|
| `#define` | `CPPdefine()` | Defines a macro (object-like or function-like) |
| `#undef` | `CPPundef()` | Removes a macro definition |
| `#if` | `CPPif()` | Conditional compilation based on expression evaluation |
| `#ifdef` | `CPPifdef()` | Conditional compilation based on defined macros |
| `#ifndef` | `CPPifdef()` | Conditional compilation for undefined macros |
| `#else` | `CPPelse()` | Alternative code section for conditionals |
| `#elif` | `readCPPline()` | Combines else and if conditions |
| `#endif` | `readCPPline()` | Ends a conditional block |
| `#include` | `CPPinclude()` | Includes external file content |
| `#line` | `CPPline()` | Sets line number and source file name |
| `#error` | `CPPerror()` | Generates a compile-time error message |
| `#pragma` | `CPPpragma()` | Compiler-specific features and hints |
| `#version` | `CPPversion()` | Specifies GLSL version and profile |
| `#extension` | `CPPextension()` | Enables/disables extensions |

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:96-213](), [glslang/MachineIndependent/preprocessor/Pp.cpp:215-235](), [glslang/MachineIndependent/preprocessor/Pp.cpp:242-318](), [glslang/MachineIndependent/preprocessor/Pp.cpp:569-587](), [glslang/MachineIndependent/preprocessor/Pp.cpp:590-619](), [glslang/MachineIndependent/preprocessor/Pp.cpp:621-705]()

### Directive Flow

```mermaid
flowchart TD
    Start["Input Token"] --> CheckHash{"Token is '#'?"}
    CheckHash -->|Yes| GetDirective["Get directive identifier"]
    CheckHash -->|No| RegularToken["Process as regular token"]
    
    GetDirective --> DirectiveSwitch{"Which directive?"}
    
    DirectiveSwitch -->|"#define"| ProcessDefine["CPPdefine():<br>- Store macro name<br>- Parse parameters if any<br>- Store replacement text"]
    
    DirectiveSwitch -->|"#if"| ProcessIf["CPPif():<br>- Evaluate expression<br>- Skip to matching #endif/#else if false"]
    
    DirectiveSwitch -->|"#ifdef<br>#ifndef"| ProcessIfdef["CPPifdef():<br>- Check if macro is defined<br>- Skip to matching #endif/#else if needed"]
    
    DirectiveSwitch -->|"#include"| ProcessInclude["CPPinclude():<br>- Get header name<br>- Find and read included file<br>- Push on input stack"]
    
    DirectiveSwitch -->|"#else<br>#elif"| ProcessElse["CPPelse():<br>- Skip to matching #endif if in true section<br>- Start processing if in false section"]
    
    DirectiveSwitch -->|"#endif"| ProcessEndif["Process #endif:<br>- Close conditional block<br>- Decrease nesting depth"]
    
    DirectiveSwitch -->|"Other directives"| ProcessOther["Process other directives:<br>- #error, #pragma, #line, etc."]
    
    ProcessDefine --> Continue
    ProcessIf --> Continue
    ProcessIfdef --> Continue
    ProcessInclude --> Continue
    ProcessElse --> Continue
    ProcessEndif --> Continue
    ProcessOther --> Continue
    RegularToken --> Continue
    
    Continue["Continue processing"]
```

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:925-999]()

## Macro Handling

### Macro Definition Storage

Macros are stored in the `macroDefs` map in `TPpContext`, which maps atom identifiers to `MacroSymbol` structures:

```mermaid
classDiagram
    class MacroSymbol {
        +vector~int~ args
        +TokenStream body
        +unsigned functionLike : 1
        +unsigned busy : 1
        +unsigned undef : 1
    }
    
    class TokenStream {
        +vector~Token~ stream
        +size_t currentPos
        +putToken(int, TPpToken*)
        +getToken(TParseContextBase&, TPpToken*)
        +reset()
        +atEnd()
    }
    
    MacroSymbol "1" *-- "1" TokenStream : contains
```

Sources: [glslang/MachineIndependent/preprocessor/PpContext.h:326-334](), [glslang/MachineIndependent/preprocessor/PpContext.h:248-320]()

### Macro Expansion Process

Macro expansion is a critical and complex part of the preprocessor. When an identifier is encountered, the preprocessor checks if it's a defined macro and, if so, expands it.

```mermaid
flowchart TD
    Start["Identifier found in input"] --> IsMacro{"Is it a defined macro?"}
    
    IsMacro -->|No| NotMacro["Continue as normal identifier"]
    
    IsMacro -->|Yes| IsFunctionLike{"Is function-like macro?"}
    
    IsFunctionLike -->|No| ExpandObjectLike["Expand object-like macro:<br>1. Push macro body as token input<br>2. Continue scanning"]
    
    IsFunctionLike -->|Yes| CheckArgs["Check for opening parenthesis"]
    CheckArgs -->|Not found| NotMacro
    
    CheckArgs -->|Found| CollectArgs["Collect macro arguments:<br>1. Scan tokens between parentheses<br>2. Split by commas<br>3. Handle nested parentheses"]
    
    CollectArgs --> ProcessArgs["Process arguments:<br>1. Expand macros in arguments if needed<br>2. Replace formal parameters with actual arguments<br>3. Handle token pasting (##)"]
    
    ProcessArgs --> PushMacroInput["Push expanded token stream to input stack"]
    
    PushMacroInput --> Continue["Continue tokenizing from expanded input"]
    
    ExpandObjectLike --> Continue
    NotMacro --> End["Continue processing"]
```

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:537-566]()

### Function-like Macro Example

For a function-like macro such as:
```glsl
#define ADD(a, b) a + b
```

The preprocessor would:
1. Store "ADD" as the macro name
2. Store "a" and "b" as formal parameters
3. Store "a + b" as the replacement body
4. When used (e.g., `ADD(x, y*2)`), replace each occurrence of "a" with "x" and "b" with "y*2"

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:96-213]()

## Expression Evaluation

The preprocessor needs to evaluate expressions for `#if` and `#elif` directives. This is handled by the `eval()` method in `TPpContext`.

```mermaid
flowchart TD
    Start["Expression Token"] --> TokenType{"Token Type?"}
    
    TokenType -->|"Identifier"| CheckDefined{"Is 'defined'?"}
    TokenType -->|"Constant"| ReturnValue["Return numeric value"]
    TokenType -->|"Parenthesis"| EvalSubExpr["Evaluate sub-expression:<br>1. Parse inner expression<br>2. Return result"]
    TokenType -->|"Operator"| EvalUnary["Evaluate unary operation"]
    
    CheckDefined -->|Yes| EvalDefined["Evaluate 'defined(X)':<br>1. Check if X is defined<br>2. Return 1 or 0"]
    CheckDefined -->|No| ExpandMacro["Expand macro:<br>1. Replace with definition<br>2. Re-evaluate"]
    
    EvalDefined --> NextToken["Get next token"]
    ExpandMacro --> NextToken
    ReturnValue --> NextToken
    EvalSubExpr --> NextToken
    EvalUnary --> NextToken
    
    NextToken --> CheckBinary{"Binary Operator?"}
    CheckBinary -->|Yes| EvalBinary["Evaluate binary operation:<br>1. Check precedence<br>2. Apply operator<br>3. Check for short-circuit"]
    CheckBinary -->|No| Done["Return result"]
    
    EvalBinary --> NextToken
```

The preprocessor supports:
- Arithmetic operators: `+`, `-`, `*`, `/`, `%`
- Logical operators: `&&`, `||`, `!`
- Bitwise operators: `&`, `|`, `^`, `~`, `<<`, `>>`
- Comparison operators: `==`, `!=`, `<`, `>`, `<=`, `>=`

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:352-435](), [glslang/MachineIndependent/preprocessor/Pp.cpp:419-535]()

## Conditional Compilation

The preprocessor maintains a stack to track nested `#if`, `#ifdef`, and `#ifndef` directives, along with a flag to track whether `#else` has been seen for each nesting level.

```mermaid
flowchart LR
    subgraph "TPpContext State"
        direction TB
        ifDepth["ifdepth: current nesting level"]
        elseTracker["elsetracker: tracks nesting position"]
        elseSeen["elseSeen[]: whether #else seen at each level"]
        inElseSkip["inElseSkip: skip due to condition being false"]
    end
    
    InputLine["Input Line"] --> IsDirective{"Is #directive?"}
    
    IsDirective -->|Yes| DirectiveType{"Which directive?"}
    IsDirective -->|No| CheckSkipping{"In skip mode?"}
    
    CheckSkipping -->|Yes| SkipLine["Skip Line"]
    CheckSkipping -->|No| ProcessLine["Process Line"]
    
    DirectiveType -->|"#if<br>#ifdef<br>#ifndef"| CheckCondition["Evaluate condition"]
    DirectiveType -->|"#else<br>#elif"| UpdateCondition["Update condition state"]
    DirectiveType -->|"#endif"| PopCondition["Pop condition state"]
    
    CheckCondition -->|True| ContinueProcessing["Continue Processing"]
    CheckCondition -->|False| EnterSkipMode["Enter Skip Mode"]
```

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:242-318](), [glslang/MachineIndependent/preprocessor/Pp.cpp:569-587](), [glslang/MachineIndependent/preprocessor/PpContext.h:412-417]()

## #include Directive Handling

The preprocessor supports including external files via the `#include` directive. This is processed by:

1. Parsing the included filename
2. Searching for the file (local paths first, then system paths)
3. Loading and preprocessing the included content
4. Continuing with the original file

```mermaid
flowchart TD
    Start["#include directive"] --> ParseHeader["Parse header name"]
    
    ParseHeader --> HeaderType{"Header format?"}
    
    HeaderType -->|"\"filename\""| SearchLocal["Search in local paths first"]
    HeaderType -->|"<filename>"| SearchSystem["Search only in system paths"]
    
    SearchLocal --> FileFound{"File found?"}
    SearchSystem --> FileFound
    
    FileFound -->|No| ErrorNotFound["Error: File not found"]
    
    FileFound -->|Yes| PushInclude["Push include on stack:<br>1. Create new input source<br>2. Process included content<br>3. Resume original file when done"]
    
    PushInclude --> Done["Continue processing"]
```

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:621-705]()

## Error Handling

Error reporting in the preprocessor is handled through the `TParseContextBase::ppError()` method, which is used to report various preprocessing errors:

- Undefined macros in expressions
- Syntax errors in directives
- Mismatched directive nesting
- Division by zero in expressions
- Invalid include path
- Macro redefinition errors

The preprocessor also includes warning reporting through `TParseContextBase::ppWarn()` for less severe issues.

Sources: [glslang/MachineIndependent/preprocessor/Pp.cpp:323-350](), [glslang/MachineIndependent/preprocessor/Pp.cpp:767-794](), [glslang/MachineIndependent/preprocessor/Pp.cpp:102-204]()

## Preprocessor Phases

The overall processing flow of the preprocessor involves multiple phases:

1. **Scanning Phase**: Raw characters are converted to tokens
2. **Directive Processing**: Preprocessor directives are handled
3. **Macro Expansion**: Macros are expanded when encountered
4. **Conditional Skipping**: Code is included or excluded based on conditions
5. **Token Output**: Final preprocessed tokens are passed to the parser

Sources: [glslang/MachineIndependent/preprocessor/PpContext.h:363-400](), [glslang/MachineIndependent/preprocessor/Pp.cpp:925-999]()

## Testing and Examples

The glslang repository includes comprehensive test cases for the preprocessor functionality. Examples of preprocessor features can be found in files like:

- `Test/cppSimple.vert`: Tests basic preprocessor functionality
- `Test/cppNest.vert`: Tests nested conditional directives
- `Test/cppComplexExpr.vert`: Tests complex expressions in #if directives

These test files demonstrate the preprocessor's capabilities and error handling.

Sources: [Test/cppSimple.vert:1-350](), [Test/cppNest.vert:1-178](), [Test/cppComplexExpr.vert:1-183]()

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [Test/baseResults/constErrors.frag.out](Test/baseResults/constErrors.frag.out)
- [Test/baseResults/constFold.frag.out](Test/baseResults/constFold.frag.out)
- [Test/baseResults/hlsl.automap.frag.out](Test/baseResults/hlsl.automap.frag.out)
- [Test/baseResults/hlsl.reflection.binding.frag.out](Test/baseResults/hlsl.reflection.binding.frag.out)
- [Test/baseResults/hlsl.reflection.vert.out](Test/baseResults/hlsl.reflection.vert.out)
- [Test/baseResults/hlsl.shift.per-set.frag.out](Test/baseResults/hlsl.shift.per-set.frag.out)
- [Test/baseResults/numeral.frag.out](Test/baseResults/numeral.frag.out)
- [Test/baseResults/reflection.options.vert.out](Test/baseResults/reflection.options.vert.out)
- [Test/baseResults/reflection.vert.out](Test/baseResults/reflection.vert.out)
- [Test/baseResults/tokenLength.vert.out](Test/baseResults/tokenLength.vert.out)
- [Test/constErrors.frag](Test/constErrors.frag)
- [Test/constFold.frag](Test/constFold.frag)
- [Test/numeral.frag](Test/numeral.frag)
- [Test/reflection.options.vert](Test/reflection.options.vert)
- [Test/reflection.vert](Test/reflection.vert)
- [Test/tokenLength.vert](Test/tokenLength.vert)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Constant.cpp](glslang/MachineIndependent/Constant.cpp)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [glslang/MachineIndependent/parseConst.cpp](glslang/MachineIndependent/parseConst.cpp)
- [glslang/MachineIndependent/reflection.cpp](glslang/MachineIndependent/reflection.cpp)
- [glslang/MachineIndependent/reflection.h](glslang/MachineIndependent/reflection.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)

</details>



The Intermediate Representation (IR) is a core component in the glslang compiler architecture. It serves as the bridge between front-end language parsing (GLSL/HLSL) and back-end SPIR-V code generation. This document describes the structure, purpose, and capabilities of the IR system within glslang.

For information about the SPIR-V generation from the IR, see [SPIR-V Generation](#5).

## Purpose of the Intermediate Representation

The IR provides several critical functions in the shader compilation process:

1. Serves as a language-agnostic representation of shader programs after parsing
2. Provides a structure that facilitates shader optimization and transformation
3. Enables linking of multiple shader compilation units
4. Serves as the source for generating SPIR-V code

Unlike a traditional compiler's IR, glslang's IR retains its tree-based structure throughout compilation, rather than being lowered to a linear representation. This tree structure mirrors the original shader's syntax while providing a platform to perform analysis, optimizations, and transformations.

Sources: [glslang/MachineIndependent/localintermediate.h:63-367](glslang/MachineIndependent/localintermediate.h:63-367), [glslang/Include/intermediate.h:39-47](glslang/Include/intermediate.h:39-47)

## IR in the Compilation Pipeline

The IR is positioned at the center of the glslang compilation process:

```mermaid
flowchart TB
    subgraph "Front End"
        GLSL["GLSL Source Code"]
        HLSL["HLSL Source Code"]
        Parser[/"Parser & Scanner"/]
        SymTable["Symbol Table"]
    end
    
    subgraph "Intermediate Processing"
        IR[("Intermediate Representation\n(TIntermediate)")]
        Validate["Validation"]
        Optimize["Optimization"]
        Link["Linking"]
    end
    
    subgraph "Back End"
        SpvGen["SPIR-V Generator\n(TGlslangToSpvTraverser)"]
        SpvOpt["SPIR-V Optimizer"]
        SpvOut["SPIR-V Binary"]
    end
    
    GLSL --> Parser
    HLSL --> Parser
    Parser <--> SymTable
    Parser --> IR
    
    IR <--> Validate
    IR <--> Optimize
    IR <--> Link
    
    IR --> SpvGen
    SpvGen --> SpvOpt
    SpvOpt --> SpvOut
```

Sources: [SPIRV/GlslangToSpv.cpp:39-41](SPIRV/GlslangToSpv.cpp:39-41), [glslang/MachineIndependent/ParseHelper.cpp:187-203](glslang/MachineIndependent/ParseHelper.cpp:187-203), [glslang/MachineIndependent/Intermediate.cpp:56-60](glslang/MachineIndependent/Intermediate.cpp:56-60)

## IR Structure

The Intermediate Representation is structured as a hierarchical tree of nodes, with each node representing a program element.

```mermaid
classDiagram
    class TIntermNode {
        +getAsOperator()
        +getAsSymbolNode()
        +getAsConstantUnion()
        +getAsUnaryNode()
        +getAsBinaryNode()
        +getAsAggregate()
        +getAsSelectionNode()
        +getAsSwitchNode()
        +getAsBranchNode()
        +getAsLoopNode()
        +getLine()
        +traverse()
    }
    
    class TIntermOperator {
        +getOp()
        +setOp()
        +getIsMuliplieEntrypoint()
    }
    
    class TIntermSymbol {
        +getId()
        +getName()
        +getType()
        +getQualifier()
        +getConstArray()
    }
    
    class TIntermConstantUnion {
        +getConstArray()
        +getConstSubtree()
        +fold()
    }
    
    class TIntermUnary {
        +getOperand()
        +setOperand()
    }
    
    class TIntermBinary {
        +getLeft()
        +getRight()
        +setLeft()
        +setRight()
    }
    
    class TIntermAggregate {
        +getOp()
        +setOp()
        +getSequence()
        +setName()
        +getName()
    }
    
    class TIntermSelection {
        +getCondition()
        +getTrueBlock()
        +getFalseBlock()
    }
    
    class TIntermSwitch {
        +getCondition()
        +getBody()
    }
    
    class TIntermBranch {
        +getExpression()
        +getFunctionName()
    }
    
    class TIntermLoop {
        +getTest()
        +getBody()
        +getTerminal()
    }
    
    TIntermNode <|-- TIntermOperator
    TIntermNode <|-- TIntermSymbol
    TIntermNode <|-- TIntermConstantUnion
    TIntermOperator <|-- TIntermUnary
    TIntermOperator <|-- TIntermBinary
    TIntermOperator <|-- TIntermAggregate
    TIntermOperator <|-- TIntermSelection
    TIntermOperator <|-- TIntermSwitch
    TIntermOperator <|-- TIntermBranch
    TIntermOperator <|-- TIntermLoop
```

Each node represents a different element of the shader program:

| Node Type | Description | Example |
|-----------|-------------|---------|
| TIntermSymbol | Variables and identifiers | `position`, `gl_Position` |
| TIntermConstantUnion | Literal constants | `5`, `3.14`, `true` |
| TIntermUnary | Unary operations | `-x`, `!condition` |
| TIntermBinary | Binary operations | `a + b`, `x * y` |
| TIntermAggregate | Function calls, constructors, etc. | `sin(x)`, `vec4(1.0)` |
| TIntermSelection | Conditional statements | `if (condition) {...} else {...}` |
| TIntermSwitch | Switch statements | `switch (value) {...}` |
| TIntermBranch | Control flow changes | `break`, `continue`, `return` |
| TIntermLoop | Loop structures | `for (...)`, `while (...)` |

Sources: [glslang/Include/intermediate.h:62-300](glslang/Include/intermediate.h:62-300), [glslang/MachineIndependent/Intermediate.cpp:68-126](glslang/MachineIndependent/Intermediate.cpp:68-126), [glslang/MachineIndependent/intermOut.cpp:75-137](glslang/MachineIndependent/intermOut.cpp:75-137)

## The TIntermediate Class

The `TIntermediate` class is the container for the entire IR tree and provides methods to build, manipulate, and traverse the IR.

```mermaid
classDiagram
    class TIntermediate {
        -treeRoot: TIntermNode*
        -numErrors: int
        -numPushConstants: int
        -source: EShSource
        -language: EShLanguage
        -version: int
        -profile: EProfile
        -spvVersion: SpvVersion
        +addSymbol(id, name, type, ...)
        +addBinaryMath(op, left, right, loc)
        +addUnaryMath(op, node, loc)
        +addAssign(op, left, right, loc)
        +addBranch(branchType, node, loc)
        +addLoop(test, body, terminal, loc)
        +addSwitch(condition, body, loc)
        +buildFunctionCall(call, returnType, loc)
        +promoteConstantUnion(type, node)
        +setTreeRoot(node)
        +getTreeRoot()
        +removeTree()
    }
```

### Key Operations on the IR

The `TIntermediate` class provides numerous methods to build and manipulate the IR:

#### Node Creation
- `addSymbol`: Create a symbol node representing a variable
- `addBinaryMath`: Create a binary operator node (e.g., addition, multiplication)
- `addUnaryMath`: Create a unary operator node (e.g., negation, not)
- `addAssign`: Create an assignment node
- `addBranch`: Create a branch node (break, continue, return)
- `addLoop`: Create a loop node (for, while, do-while)
- `addSwitch`: Create a switch node

#### IR Manipulation
- `promote`: Determine result type of an operator
- `promoteConstantUnion`: Convert a constant to a different type
- `foldConstantUnion`: Evaluate constant expressions
- `specializationCheck`: Check for valid specialization constants
- `removeTree`: Remove the IR tree

#### IR Traversal and Analysis
- `postProcess`: Perform optimizations on the IR
- `removeUnreferencedFunctions`: Dead function elimination
- `incrLocalArraySize`: Update array sizes for geometry shader inputs

#### IR Optimization
- `optimize`: Apply optimizations to the IR
- `performLinkTimeOptimization`: Optimize across compilation units
- `propagateNoContraction`: Handle precision qualifiers

Sources: [glslang/MachineIndependent/localintermediate.h:300-1099](glslang/MachineIndependent/localintermediate.h:300-1099), [glslang/MachineIndependent/Intermediate.cpp:118-227](glslang/MachineIndependent/Intermediate.cpp:118-227)

## Building the IR

The IR is built during parsing through calls to the appropriate `TIntermediate` methods. The parser calls these methods as it recognizes grammar constructs, creating and connecting the nodes of the IR tree. For example:

1. When a variable is encountered, `addSymbol` is called to create a `TIntermSymbol` node
2. When an expression like `a + b` is encountered, `addBinaryMath` is called with the operator `EOpAdd` and the nodes for `a` and `b`
3. When a function call like `sin(x)` is encountered, `addAggregate` is called to create a `TIntermAggregate` node

```mermaid
sequenceDiagram
    participant Parser as "Parser (glslang.y)"
    participant Helper as "ParseHelper"
    participant IR as "TIntermediate"
    
    Parser->>Helper: handleBinaryMath(loc, "+", left, right)
    Helper->>IR: addBinaryMath(EOpAdd, left, right, loc)
    IR-->>Helper: Return new TIntermBinary node
    Helper-->>Parser: Return node
    
    Parser->>Helper: handleFunction(loc, "sin", args)
    Helper->>IR: addAggregate(EOpSin, args, loc)
    IR-->>Helper: Return new TIntermAggregate node
    Helper-->>Parser: Return node
    
    Parser->>Helper: handleVariable(loc, "x")
    Helper->>IR: addSymbol(x.getId(), "x", x.getType(), loc)
    IR-->>Helper: Return new TIntermSymbol node
    Helper-->>Parser: Return node
```

Sources: [glslang/MachineIndependent/ParseHelper.cpp:437-538](glslang/MachineIndependent/ParseHelper.cpp:437-538), [glslang/MachineIndependent/glslang.y:1000-2000](glslang/MachineIndependent/glslang.y:1000-2000), [glslang/MachineIndependent/Intermediate.cpp:68-126](glslang/MachineIndependent/Intermediate.cpp:68-126)

## Type System in the IR

The IR maintains a rich type system that captures all the type information from the original shader code:

```mermaid
classDiagram
    class TType {
        -basicType: TBasicType
        -qualifier: TQualifier
        -arraySizes: TArraySizes*
        -structure: TTypeList*
        +getBasicType()
        +getQualifier()
        +isArray()
        +isMatrix()
        +isVector()
        +isStruct()
        +getSampler()
        +getVectorSize()
        +getMatrixCols()
        +getMatrixRows()
        +isOpaque()
    }
    
    class TQualifier {
        -storage: TStorageQualifier
        -precision: TPrecisionQualifier
        -layoutQualifier: TLayoutQualifier
        -invariant: bool
        -centroid: bool
        -smooth: bool
        -flat: bool
        -nopersp: bool
        -patch: bool
        -sample: bool
        -readonly: bool
        -writeonly: bool
        -specConstant: bool
    }
    
    class TBasicType {
        <<enumeration>>
        EbtVoid
        EbtFloat
        EbtDouble
        EbtInt
        EbtUint
        EbtBool
        EbtSampler
        EbtStruct
        EbtBlock
        EbtReference
    }
    
    class TSampler {
        -type: TBasicType
        -dim: TSamplerDim
        -arrayed: bool
        -shadow: bool
        -ms: bool
        -image: bool
        -combined: bool
    }
    
    TType --> TQualifier
    TType --> TBasicType
    TType --> TSampler
```

Type information is tracked at each node in the IR. For example:
- A `TIntermSymbol` node for a variable has a `TType` that describes the variable's type
- A `TIntermBinary` node for an addition operation has a `TType` that describes the result type

Sources: [glslang/Include/Types.h:66-286](glslang/Include/Types.h:66-286), [glslang/Include/Types.h:500-1200](glslang/Include/Types.h:500-1200)

## IR Analysis and Optimization

The IR supports various forms of analysis and optimization:

### Constant Folding

Expressions with constant operands are evaluated at compile-time:

```
// Original code
float a = 3.0 + 4.0 * 2.0;

// After constant folding in IR
float a = 11.0;
```

The `TIntermConstantUnion::fold()` method handles constant folding for various operators.

### Dead Code Elimination

Code that has no effect on outputs is removed:

```
// Original code
if (false) {
    doSomething();  // This will never execute
}

// After dead code elimination in IR
// The entire if statement is removed
```

### Function Inlining

Small functions can be inlined at their call sites to reduce function call overhead.

### Type Checking and Conversion

The IR verifies type compatibility and inserts necessary conversions:

```
// Original code
int a = 5;
float b = a;  // Implicit conversion

// In IR
// A conversion node is inserted between variable 'a' and assignment to 'b'
```

Sources: [glslang/MachineIndependent/Constant.cpp:117-236](glslang/MachineIndependent/Constant.cpp:117-236), [glslang/MachineIndependent/Intermediate.cpp:250-350](glslang/MachineIndependent/Intermediate.cpp:250-350)

## IR Traversal

The IR can be traversed using visitor patterns through the `TIntermTraverser` class and its derivatives:

```mermaid
classDiagram
    class TIntermTraverser {
        +visitSymbol()
        +visitConstantUnion()
        +visitBinary()
        +visitUnary()
        +visitSelection()
        +visitSwitch()
        +visitLoop()
        +visitBranch()
        +visitAggregate()
    }
    
    class TGlslangToSpvTraverser {
        +visitAggregate()
        +visitBinary()
        +visitConstantUnion()
        +visitSelection() 
        +visitSwitch()
        +visitSymbol()
        +visitUnary()
        +visitLoop()
        +visitBranch()
        +dumpSpv()
    }
    
    TIntermTraverser <|-- TGlslangToSpvTraverser
```

Traversers can:
1. Perform depth-first traversal of the IR tree
2. Visit each node type with a specific handler
3. Pre-visit and post-visit nodes to handle parent-child relationships
4. Transform the tree by replacing or modifying nodes

The most important traverser is `TGlslangToSpvTraverser`, which converts the IR to SPIR-V.

Sources: [SPIRV/GlslangToSpv.cpp:120-141](SPIRV/GlslangToSpv.cpp:120-141), [glslang/Include/intermediate.h:302-325](glslang/Include/intermediate.h:302-325)

## Linking with the IR

When multiple shaders are linked together, their individual IRs are merged into a single IR:

1. Global variables with the same name are verified to have compatible types
2. Function declarations are matched with their definitions
3. Interface variables between stages are verified to be compatible
4. A call graph is built to detect recursive function calls

The IR provides methods to validate linkage:
- `validateVariables`: Check that variables with the same name have compatible types
- `validateLinkage`: Verify interface compatibility between stages
- `buildCallGraph`: Build the function call graph for recursion detection

Sources: [glslang/MachineIndependent/linkValidate.cpp:59-74](glslang/MachineIndependent/linkValidate.cpp:59-74), [glslang/MachineIndependent/linkValidate.cpp:200-300](glslang/MachineIndependent/linkValidate.cpp:200-300)

## From IR to SPIR-V

The final step in the compilation process is converting the IR to SPIR-V. This is performed by the `TGlslangToSpvTraverser` class, which traverses the IR tree and emits SPIR-V instructions:

```mermaid
flowchart LR
    IR["IR Tree"]
    Traverse["TGlslangToSpvTraverser"]
    Builder["spv::Builder"]
    SPIRV["SPIR-V Binary"]
    
    IR --> Traverse
    Traverse --> Builder
    Builder --> SPIRV
    
    subgraph "Translation Steps"
        Types["1. Translate Types"]
        Functions["2. Translate Functions"]
        Globals["3. Translate Globals"]
        Variables["4. Translate Variables"]
        Instructions["5. Translate Instructions"]
    end
    
    Traverse -.-> Types
    Types -.-> Functions
    Functions -.-> Globals
    Globals -.-> Variables
    Variables -.-> Instructions
```

For each node type in the IR, the traverser has a specific visit method:
- `visitSymbol`: Translates variables to SPIR-V IDs
- `visitConstantUnion`: Translates constants to SPIR-V constant instructions
- `visitBinary`: Translates binary operations to SPIR-V arithmetic or logical instructions
- `visitUnary`: Translates unary operations
- `visitAggregate`: Translates function calls, constructors, etc.
- `visitSelection`: Translates if-else constructs to SPIR-V branch instructions
- `visitLoop`: Translates loops to SPIR-V branch and merge instructions

Sources: [SPIRV/GlslangToSpv.cpp:125-141](SPIRV/GlslangToSpv.cpp:125-141), [SPIRV/GlslangToSpv.cpp:1000-3000](SPIRV/GlslangToSpv.cpp:1000-3000)

## Reflection Through the IR

The IR supports shader reflection, which extracts metadata about shader inputs, outputs, and uniforms:

```mermaid
flowchart TB
    IR["IR Tree"]
    Reflection["Reflection System"]
    Uniforms["Uniform Variables"]
    UBOs["Uniform Blocks"]
    Inputs["Input Variables"]
    Outputs["Output Variables"]
    
    IR --> Reflection
    Reflection --> Uniforms
    Reflection --> UBOs
    Reflection --> Inputs
    Reflection --> Outputs
```

The reflection system traverses the IR to collect information about:
- Shader uniform variables and their types, sizes, and offsets
- Uniform blocks (UBOs) and shader storage blocks (SSBOs)
- Shader input and output variables
- Resource bindings (samplers, images, etc.)

This information can be used by applications to:
- Set up descriptor sets and bindings
- Allocate uniform buffer memory
- Map application data to shader inputs and outputs

Sources: [glslang/MachineIndependent/reflection.cpp:10-17](glslang/MachineIndependent/reflection.cpp:10-17), [glslang/MachineIndependent/reflection.h:10-15](glslang/MachineIndependent/reflection.h:10-15)

## Extensions and the IR

The IR supports various extensions to GLSL and SPIR-V through specialized nodes and attributes. Extension functionality is integrated into the IR through:

1. Additional type information (e.g., 16-bit floats, 8-bit integers)
2. New operators for extension-specific functionality
3. Specialized qualifier and decoration handling

When an extension is enabled, the IR generates appropriate SPIR-V capabilities and extensions when translated to SPIR-V.

Sources: [glslang/MachineIndependent/Versions.cpp:154-159](glslang/MachineIndependent/Versions.cpp:154-159), [SPIRV/GlslangToSpv.cpp:534-552](SPIRV/GlslangToSpv.cpp:534-552)

## Conclusion

The Intermediate Representation in glslang is a comprehensive, tree-based structure that:

1. Represents the entire shader program in a language-independent form
2. Provides facilities for type checking, optimization, and transformation
3. Serves as the foundation for SPIR-V code generation
4. Supports shader linking and reflection

As the central component in the glslang compiler pipeline, the IR bridges the gap between high-level shader languages like GLSL/HLSL and the low-level SPIR-V representation required by modern graphics APIs like Vulkan.

---

# Page: Constant Folding

# Constant Folding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/baseResults/constErrors.frag.out](Test/baseResults/constErrors.frag.out)
- [Test/baseResults/constFold.frag.out](Test/baseResults/constFold.frag.out)
- [Test/baseResults/numeral.frag.out](Test/baseResults/numeral.frag.out)
- [Test/baseResults/tokenLength.vert.out](Test/baseResults/tokenLength.vert.out)
- [Test/constErrors.frag](Test/constErrors.frag)
- [Test/constFold.frag](Test/constFold.frag)
- [Test/numeral.frag](Test/numeral.frag)
- [Test/tokenLength.vert](Test/tokenLength.vert)
- [glslang/MachineIndependent/Constant.cpp](glslang/MachineIndependent/Constant.cpp)
- [glslang/MachineIndependent/parseConst.cpp](glslang/MachineIndependent/parseConst.cpp)

</details>



Constant folding is an optimization technique used in the glslang compiler that evaluates constant expressions at compile time rather than runtime. This process replaces expressions containing constant values with their computed results, which reduces computational overhead during shader execution. For example, an expression like `5 + 3` would be replaced with the constant `8` during compilation.

This page explains how constant folding is implemented in glslang, the different types of operations that can be folded, and how it fits into the overall compilation pipeline. For information about the related reflection system, see [Reflection System](#4.2).

## Overview and Requirements

In glslang, constant folding is not merely an optional optimization but a mandatory requirement as specified in the GLSL specification:

> "As of version 1.2, all constant operations must be folded. It is not opportunistic, but rather a semantic requirement."

Sources: [glslang/MachineIndependent/Constant.cpp:57-63]()

This requirement ensures consistent behavior across different implementations and allows the use of constant expressions in contexts that require compile-time constants, such as array sizes and layout specifications.

## Position in the Compilation Pipeline

Constant folding occurs during the intermediate representation (IR) phase of the compilation pipeline, after parsing but before SPIR-V generation.

```mermaid
flowchart TD
    ShaderSource["Shader Source"] --> Parser
    Parser["Parser\n(ParseHelper.cpp)"] --> TypeCheck["Type Checking"]
    TypeCheck --> IR["Intermediate Representation"]
    
    subgraph "Constant Folding"
        IR --> ConstantExprDetection["Constant Expression Detection"]
        ConstantExprDetection --> ConstantEvaluation["Constant Evaluation\n(Constant.cpp)"]
        ConstantEvaluation --> FoldedIR["Folded IR"]
    end
    
    FoldedIR --> SPIRVGeneration["SPIR-V Generation"]
    SPIRVGeneration --> SPIRVBinary["SPIR-V Binary"]
```

Sources: [glslang/MachineIndependent/Constant.cpp]()

## Types of Constant Folding

Glslang implements several types of constant folding operations to handle different expression patterns:

### 1. Binary Operations

Binary operations involve two operands and an operator, such as addition, subtraction, multiplication, etc. These are handled by the `TIntermConstantUnion::fold()` method that takes an operator and a right-hand-side constant node.

```mermaid
classDiagram
    class TIntermConstantUnion {
        +fold(TOperator op, const TIntermTyped* rightNode) TIntermTyped*
    }
    
    note for TIntermConstantUnion "Left-hand operand is 'this'"
```

Sources: [glslang/MachineIndependent/Constant.cpp:72-361]()

### 2. Unary Operations

Unary operations involve a single operand and an operator, such as negation, logical not, etc. These are handled by another overload of the `fold()` method that takes an operator and a return type.

```mermaid
classDiagram
    class TIntermConstantUnion {
        +fold(TOperator op, const TType& returnType) TIntermTyped*
    }
```

Sources: [glslang/MachineIndependent/Constant.cpp:368-842]()

### 3. Aggregate Operations

Aggregate operations involve multiple operands, such as constructors or function calls with constant arguments. These are handled by the `TIntermediate::fold()` method that takes an aggregate node.

```mermaid
classDiagram
    class TIntermediate {
        +fold(TIntermAggregate* aggrNode) TIntermTyped*
    }
```

Sources: [glslang/MachineIndependent/Constant.cpp:848-915]()

## Implementation Details

### Binary Operation Folding

Binary operation folding handles operations between two constant values. The implementation in `TIntermConstantUnion::fold(TOperator op, const TIntermTyped* rightConstantNode)` supports a wide range of operations:

| Category | Operations |
|----------|------------|
| Arithmetic | Add, Subtract, Multiply, Divide, Modulo |
| Bitwise | And, Or, Xor, Left Shift, Right Shift |
| Logical | And, Or, Xor |
| Comparison | Less Than, Greater Than, Equal, Not Equal |
| Matrix/Vector | Matrix-Matrix Multiply, Matrix-Vector Multiply, Vector-Matrix Multiply |

The function handles type-specific behavior for operations, including:
- Special handling for division by zero
- Precision considerations for different numeric types
- Proper handling of matrix and vector operations

Sources: [glslang/MachineIndependent/Constant.cpp:72-361]()

### Unary Operation Folding

Unary operation folding handles operations on a single constant value. The implementation in `TIntermConstantUnion::fold(TOperator op, const TType& returnType)` supports operations such as:

| Category | Operations |
|----------|------------|
| Arithmetic | Negative, Absolute Value, Sign |
| Trigonometric | Sin, Cos, Tan, ASin, ACos, ATan |
| Exponential | Exp, Log, Exp2, Log2 |
| Bitwise | Not |
| Logical | Not |
| Rounding | Floor, Ceil, Round, Trunc, RoundEven, Fract |
| Type Conversion | All numeric type conversions |
| Geometry | Length, Normalize |
| Special Functions | IsNan, IsInf |

Sources: [glslang/MachineIndependent/Constant.cpp:368-842]()

### Aggregate Operation Folding

Aggregate operation folding handles constructors and function calls with constant arguments. The implementation in `TIntermediate::fold(TIntermAggregate* aggrNode)` supports operations such as:

| Category | Operations |
|----------|------------|
| Functions | Min, Max, Clamp, Mix, Step, SmoothStep |
| Geometric | Cross, Reflect, Refract, FaceForward, Distance, Dot, OuterProduct |
| Constructors | Vector and matrix constructors |

Sources: [glslang/MachineIndependent/Constant.cpp:848-915]()

### Constant Tree Traversal

For more complex constant expressions that form a tree structure, glslang uses a dedicated traverser to collect and fold all constants in the tree:

```mermaid
classDiagram
    class TConstTraverser {
        +index: int
        +unionArray: TConstUnionArray
        +tOp: TOperator
        +type: TType
        +constructorType: TOperator
        +singleConstantParam: bool
        +error: bool
        +size: int
        +isMatrix: bool
        +matrixCols: int
        +matrixRows: int
        +visitConstantUnion(TIntermConstantUnion* node)
        +visitAggregate(TVisit, TIntermAggregate* node): bool
    }
    
    class TIntermediate {
        +parseConstTree(TIntermNode* root, TConstUnionArray unionArray, TOperator constructorType, const TType& t, bool singleConstantParam): bool
    }
    
    TIntermediate --> TConstTraverser: creates
```

The traverser visits each node in the constant expression tree and accumulates the results in a union array. This is particularly useful for handling constructor expressions with multiple arguments.

Sources: [glslang/MachineIndependent/parseConst.cpp:44-211]()

## Examples of Constant Folding

The following table shows examples of expressions that get constant-folded in glslang:

| Original Expression | Folded Result | Operation Type |
|---------------------|---------------|----------------|
| `const int a = 1; const int b = 2; const int c = a + b;` | `c = 3` | Binary (Addition) |
| `const vec2 v = vec2(3.0, 4.0); const float len = length(v);` | `len = 5.0` | Unary (Length) |
| `const float rad = 3.0; const float deg = degrees(rad);` | `deg = 171.887339` | Unary (Degrees) |
| `const mat2 m = mat2(1.0, 2.0, 3.0, 4.0); const vec2 v = vec2(1.0, 2.0); const vec2 res = m * v;` | `res = vec2(5.0, 11.0)` | Binary (Matrix-Vector Multiply) |
| `const bool all_true = all(bvec4(true, true, true, true));` | `all_true = true` | Aggregate (All) |

These examples demonstrate how different types of expressions are evaluated at compile time, resulting in constants in the final shader code.

Sources: [Test/constFold.frag:1-152](), [Test/baseResults/constFold.frag.out:1-152]()

## Special Cases and Edge Conditions

Constant folding in glslang includes special handling for various edge cases:

### Division by Zero

```
// Integer division by zero results in maximum INT value
int result = someInt / 0;  // Results in 0x7FFFFFFF (2147483647)

// Float division by zero follows IEEE 754 rules
float posInf = somePositiveFloat / 0.0;  // Results in +Infinity
float negInf = someNegativeFloat / 0.0;  // Results in -Infinity
float nan = 0.0 / 0.0;  // Results in NaN
```

Sources: [glslang/MachineIndependent/Constant.cpp:148-185]()

### Integer Overflow

```
// Overflow in integer arithmetic is handled according to GLSL rules
int minInt = -2147483648;
int result = minInt / -1;  // Special case, remains -2147483648
```

Sources: [glslang/MachineIndependent/Constant.cpp:166-171]()

### Precision Considerations

Constant folding operations maintain precision according to the GLSL specification, including proper handling of floating-point operations and type conversions.

Sources: [glslang/MachineIndependent/Constant.cpp:496-653]()

## Conclusion

Constant folding is a crucial optimization in glslang that evaluates constant expressions at compile time, improving runtime performance and enabling the use of constants in contexts that require compile-time values. The implementation in glslang handles a wide range of operations and edge cases, ensuring consistent behavior across different platforms and conformance with the GLSL specification.

---

# Page: Reflection System

# Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/baseResults/hlsl.automap.frag.out](Test/baseResults/hlsl.automap.frag.out)
- [Test/baseResults/hlsl.reflection.binding.frag.out](Test/baseResults/hlsl.reflection.binding.frag.out)
- [Test/baseResults/hlsl.reflection.vert.out](Test/baseResults/hlsl.reflection.vert.out)
- [Test/baseResults/hlsl.shift.per-set.frag.out](Test/baseResults/hlsl.shift.per-set.frag.out)
- [Test/baseResults/reflection.options.vert.out](Test/baseResults/reflection.options.vert.out)
- [Test/baseResults/reflection.vert.out](Test/baseResults/reflection.vert.out)
- [Test/reflection.options.vert](Test/reflection.options.vert)
- [Test/reflection.vert](Test/reflection.vert)
- [glslang/MachineIndependent/reflection.cpp](glslang/MachineIndependent/reflection.cpp)
- [glslang/MachineIndependent/reflection.h](glslang/MachineIndependent/reflection.h)

</details>



The glslang Reflection System extracts and organizes metadata about shader resources, including uniform variables, uniform blocks, input/output variables, buffer variables, and atomic counters. This information enables applications to programmatically understand and interact with shaders, such as determining buffer layouts, locating uniform variables, and handling shader interfaces.

## Overview

The reflection system analyzes the Intermediate Representation (IR) of a shader program to collect information about its resources. This analysis happens after parsing but before SPIR-V generation, making it part of the middle phase of shader compilation. The reflection system supports both single-stage and multi-stage shader programs, combining information across stages when necessary.

```mermaid
flowchart TD
    subgraph "Reflection System Context"
        direction TB
        Parser["GLSL/HLSL Parser"] --> IR["Intermediate Representation"]
        IR --> Reflection["Reflection System"]
        IR --> SPIRVGen["SPIR-V Generator"]
        
        Reflection -. "Provides metadata to" .-> Application["Application"]
    end
```

Sources: [glslang/MachineIndependent/reflection.h:36-220](), [glslang/MachineIndependent/reflection.cpp:35-679]()

## Core Components

The reflection system consists of two primary components:

1. **Reflection Database** (`TReflection`): Stores and provides access to collected reflection data
2. **Reflection Traverser** (`TReflectionTraverser`): Traverses the IR to collect reflection data

```mermaid
classDiagram
    class TReflection {
        -TMapIndexToReflection indexToUniform
        -TMapIndexToReflection indexToUniformBlock
        -TMapIndexToReflection indexToPipeInput
        -TMapIndexToReflection indexToPipeOutput
        -TMapIndexToReflection indexToBufferVariable
        -TMapIndexToReflection indexToBufferBlock
        -TIndices atomicCounterUniformIndices
        -TNameToIndex nameToIndex
        +addStage(EShLanguage, TIntermediate)
        +getNumUniforms()
        +getUniform(int)
        +getNumUniformBlocks()
        +getUniformBlock(int)
        +getNumPipeInputs()
        +getPipeInput(int)
        +getNumPipeOutputs()
        +getPipeOutput(int)
        +getNumBufferVariables()
        +getBufferVariable(int)
        +getNumStorageBuffers()
        +getStorageBufferBlock(int)
        +getIndex(const char*)
    }
    
    class TReflectionTraverser {
        -TIntermediate intermediate
        -TReflection reflection
        +visitBinary(TVisit, TIntermBinary*)
        +visitSymbol(TIntermSymbol*)
        +addUniform(TIntermSymbol&)
        +addPipeIOVariable(TIntermSymbol&)
        +blowUpActiveAggregate(...)
        +blowUpIOAggregate(...)
        +addDereferencedUniform(TIntermBinary*)
    }
    
    class TObjectReflection {
        +name
        +type
        +size
        +index
        +offset
        +glDefineType
        +stages
        +arrayStride
        +topLevelArraySize
        +topLevelArrayStride
        +numMembers
    }
    
    TReflection *-- TObjectReflection : contains
    TReflection <-- TReflectionTraverser : populates
```

Sources: [glslang/MachineIndependent/reflection.h:56-216](), [glslang/MachineIndependent/reflection.cpp:78-694]()

## Reflection Process

The reflection process involves analyzing shader code to identify and record information about all resources used within the shader. This process occurs in several steps:

1. **Initialization**: A reflection database (`TReflection`) is created
2. **Stage Addition**: Each shader stage's intermediate representation is added to the database using `TReflection::addStage()`
3. **Traversal**: The traverser walks through the IR, identifying variables and dereferencing operations
4. **Resource Collection**: Information about variables is collected based on their storage qualifiers (uniform, input, output, etc.)
5. **Aggregate Processing**: Complex types (arrays, structures) are recursively "blown up" to capture each component
6. **Storage**: All collected data is stored in the reflection database for later retrieval

```mermaid
flowchart TD
    Init["Initialize TReflection"] --> AddStage["Add Shader Stage"]
    AddStage --> Traverse["Traverse IR"]
    
    subgraph "Traversal Process"
        Traverse --> FindSymbol["Find Symbol Node"]
        FindSymbol --> CheckQualifier["Check Storage Qualifier"]
        CheckQualifier --> |"uniform/buffer"| ProcessUniform["Process Uniform Variable"]
        CheckQualifier --> |"input/output"| ProcessIO["Process I/O Variable"]
        
        ProcessUniform --> HandleAggregate["Handle Aggregate Type"]
        ProcessIO --> HandleAggregate
        
        HandleAggregate --> |"Array"| ProcessArray["Process Array"]
        HandleAggregate --> |"Struct"| ProcessStruct["Process Structure"]
        HandleAggregate --> |"Basic Type"| StoreInfo["Store Reflection Info"]
        
        ProcessArray --> HandleAggregate
        ProcessStruct --> HandleAggregate
    end
    
    StoreInfo --> Complete["Complete Reflection Database"]
```

Sources: [glslang/MachineIndependent/reflection.cpp:46-63](), [glslang/MachineIndependent/reflection.cpp:78-240]()

### Handling Complex Types

One of the most complex aspects of the reflection system is how it handles aggregate types (arrays, structures, blocks). The system uses recursive "blow up" functions to break down these aggregates into their components:

1. **blowUpActiveAggregate()**: Handles uniforms and buffer variables
2. **blowUpIOAggregate()**: Handles input/output variables

These functions traverse complex types, recording information about each component and handling nested types appropriately. The system also keeps track of offsets, array strides, and other layout information.

Sources: [glslang/MachineIndependent/reflection.cpp:249-479](), [glslang/MachineIndependent/reflection.cpp:481-540]()

## Reflection Data Types

The reflection system collects and organizes information into several categories:

| Category | Description | Access Method |
|----------|-------------|---------------|
| Uniforms | Shader uniform variables | `getNumUniforms()`, `getUniform(i)` |
| Uniform Blocks | UBO (Uniform Buffer Object) blocks | `getNumUniformBlocks()`, `getUniformBlock(i)` |
| Pipeline Inputs | Shader stage input variables | `getNumPipeInputs()`, `getPipeInput(i)` |
| Pipeline Outputs | Shader stage output variables | `getNumPipeOutputs()`, `getPipeOutput(i)` |
| Buffer Variables | SSBO (Shader Storage Buffer Object) variables | `getNumBufferVariables()`, `getBufferVariable(i)` |
| Storage Buffers | SSBO blocks | `getNumStorageBuffers()`, `getStorageBufferBlock(i)` |
| Atomic Counters | Atomic counter uniforms | `getNumAtomicCounters()`, `getAtomicCounter(i)` |

Sources: [glslang/MachineIndependent/reflection.h:72-166]()

### Object Reflection Information

For each reflected object, the system collects the following information:

| Field | Description |
|-------|-------------|
| name | Name of the variable/block |
| type | Type information |
| offset | Byte offset within a block (if applicable) |
| glDefineType | Corresponding GL type enum value |
| size | Array size (if applicable) |
| index | Index in the reflection database |
| binding | Resource binding point (if specified) |
| stages | Shader stages where the resource is used |
| arrayStride | Stride for array elements |
| topLevelArraySize | Size of the top-level array |
| topLevelArrayStride | Stride for top-level array elements |
| numMembers | Number of members (for blocks) |

Sources: [Test/baseResults/reflection.vert.out:1-145]()

## Reflection Options

The reflection system supports several options that control its behavior:

1. **EShReflectionDefault**: Default behavior
2. **EShReflectionStrictArraySuffix**: Follows ARB_program_interface_query rules for array suffixes
3. **EShReflectionBasicArraySuffix**: Always gives [0] suffix for arrays
4. **EShReflectionSeparateBuffers**: Separate buffer variables from uniforms
5. **EShReflectionAllBlockVariables**: Include all variables in blocks, not just used ones
6. **EShReflectionUnwrapIOBlocks**: Unwrap input/output blocks into individual variables

These options can be combined using bitwise OR operations to customize the reflection behavior.

Sources: [glslang/MachineIndependent/reflection.cpp:258-259](), [glslang/MachineIndependent/reflection.cpp:433-520]()

## Usage Example

The reflection system is typically used after shader compilation to query information about shader resources. Here's the typical workflow:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Compiler as "glslang Compiler"
    participant Reflection as "Reflection System"
    
    App->>Compiler: Parse shader source
    Compiler->>App: Return intermediate representation
    
    App->>Reflection: Create TReflection
    App->>Reflection: Add shader stage(s)
    Reflection->>Reflection: Traverse IR and collect data
    
    App->>Reflection: Query uniform count
    Reflection->>App: Return count
    
    App->>Reflection: Get uniform info (by index)
    Reflection->>App: Return TObjectReflection
    
    App->>Reflection: Get block info (by name)
    Reflection->>App: Return block data
    
    App->>App: Set up shader interfaces using reflection data
```

## Example Reflection Output

The reflection system generates detailed information about shader resources. Here's an example of reflection output for a uniform:

```
UBO.verts[0].position[0]: offset 0, type 1406, size 3, index 0, binding -1, stages 1, arrayStride 4, topLevelArrayStride 24
```

This shows:
- A uniform named `UBO.verts[0].position[0]`
- At offset 0 in its block
- Of type 1406 (corresponds to GL_FLOAT)
- With size 3
- At index 0 in the reflection database
- No explicit binding
- Used in stage 1 (vertex shader)
- With array stride of 4 bytes
- Top-level array stride of 24 bytes

Sources: [Test/baseResults/reflection.options.vert.out:1-74]()

## Integration with Other Systems

The reflection system is integrated with other components of glslang:

1. **Intermediate Representation**: The reflection system traverses the IR to collect data
2. **Memory Management**: Uses glslang's pool allocator
3. **SPIR-V Generation**: The reflection data complements the SPIR-V output, providing metadata that may not be directly accessible from SPIR-V

The reflection system is particularly useful for applications that need to set up buffer bindings, vertex attribute mappings, and other shader interfaces programmatically.

Sources: [glslang/MachineIndependent/reflection.cpp:36-40]()

---

# Page: SPIR-V Generation

# SPIR-V Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/continuous_deployment.yml](.github/workflows/continuous_deployment.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/deploy.js](.github/workflows/deploy.js)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [CHANGES.md](CHANGES.md)
- [README-spirv-remap.txt](README-spirv-remap.txt)
- [README.md](README.md)
- [SPIRV/GLSL.ext.KHR.h](SPIRV/GLSL.ext.KHR.h)
- [SPIRV/GlslangToSpv.cpp](SPIRV/GlslangToSpv.cpp)
- [SPIRV/InReadableOrder.cpp](SPIRV/InReadableOrder.cpp)
- [SPIRV/SPVRemapper.cpp](SPIRV/SPVRemapper.cpp)
- [SPIRV/SPVRemapper.h](SPIRV/SPVRemapper.h)
- [SPIRV/SpvBuilder.cpp](SPIRV/SpvBuilder.cpp)
- [SPIRV/SpvBuilder.h](SPIRV/SpvBuilder.h)
- [SPIRV/SpvPostProcess.cpp](SPIRV/SpvPostProcess.cpp)
- [SPIRV/doc.cpp](SPIRV/doc.cpp)
- [SPIRV/spirv.hpp](SPIRV/spirv.hpp)
- [SPIRV/spvIR.h](SPIRV/spvIR.h)
- [StandAlone/spirv-remap.cpp](StandAlone/spirv-remap.cpp)
- [Test/baseResults/spv.300layout.vert.out](Test/baseResults/spv.300layout.vert.out)
- [Test/baseResults/spv.bool.vert.out](Test/baseResults/spv.bool.vert.out)
- [Test/baseResults/spv.branch-return.vert.out](Test/baseResults/spv.branch-return.vert.out)
- [Test/baseResults/spv.deepRvalue.frag.out](Test/baseResults/spv.deepRvalue.frag.out)
- [Test/baseResults/spv.for-complex-condition.vert.out](Test/baseResults/spv.for-complex-condition.vert.out)
- [Test/baseResults/spv.matrix.frag.out](Test/baseResults/spv.matrix.frag.out)
- [Test/baseResults/spv.matrix2.frag.out](Test/baseResults/spv.matrix2.frag.out)
- [Test/find_package/CMakeLists.txt](Test/find_package/CMakeLists.txt)
- [Test/find_package/example.c](Test/find_package/example.c)
- [Test/find_package/stub.cpp](Test/find_package/stub.cpp)
- [Test/spv.300layout.vert](Test/spv.300layout.vert)
- [Test/spv.branch-return.vert](Test/spv.branch-return.vert)
- [Test/spv.for-complex-condition.vert](Test/spv.for-complex-condition.vert)
- [Test/spv.matrix.frag](Test/spv.matrix.frag)
- [Test/spv.matrix2.frag](Test/spv.matrix2.frag)
- [glslang/Include/Types.h](glslang/Include/Types.h)
- [glslang/Include/intermediate.h](glslang/Include/intermediate.h)
- [glslang/MachineIndependent/Initialize.cpp](glslang/MachineIndependent/Initialize.cpp)
- [glslang/MachineIndependent/Intermediate.cpp](glslang/MachineIndependent/Intermediate.cpp)
- [glslang/MachineIndependent/ParseHelper.cpp](glslang/MachineIndependent/ParseHelper.cpp)
- [glslang/MachineIndependent/ParseHelper.h](glslang/MachineIndependent/ParseHelper.h)
- [glslang/MachineIndependent/Scan.cpp](glslang/MachineIndependent/Scan.cpp)
- [glslang/MachineIndependent/Versions.cpp](glslang/MachineIndependent/Versions.cpp)
- [glslang/MachineIndependent/Versions.h](glslang/MachineIndependent/Versions.h)
- [glslang/MachineIndependent/glslang.y](glslang/MachineIndependent/glslang.y)
- [glslang/MachineIndependent/glslang_tab.cpp](glslang/MachineIndependent/glslang_tab.cpp)
- [glslang/MachineIndependent/glslang_tab.cpp.h](glslang/MachineIndependent/glslang_tab.cpp.h)
- [glslang/MachineIndependent/intermOut.cpp](glslang/MachineIndependent/intermOut.cpp)
- [glslang/MachineIndependent/linkValidate.cpp](glslang/MachineIndependent/linkValidate.cpp)
- [glslang/MachineIndependent/localintermediate.h](glslang/MachineIndependent/localintermediate.h)
- [gtests/Spv.FromFile.cpp](gtests/Spv.FromFile.cpp)

</details>



This document describes how glslang transforms its intermediate representation (IR) into SPIR-V binary code. The SPIR-V generation is the final phase of the compilation pipeline, occurring after parsing, semantic analysis, and optimization of the intermediate representation. For information about the intermediate representation itself, see [Intermediate Representation](#4).

## Overview

The SPIR-V generation subsystem takes the glslang intermediate representation, traverses it, and emits SPIR-V instructions and data structures. It handles all aspects of SPIR-V generation including types, variables, functions, control flow, and expressions. The system supports multiple targets including different SPIR-V versions and Vulkan/OpenGL environments.

Sources: [SPIRV/GlslangToSpv.cpp:38-41]()

## Architecture

The SPIR-V generation system consists of three main components:

1. **TGlslangToSpvTraverser**: A tree traverser that walks the glslang AST (Abstract Syntax Tree) and generates corresponding SPIR-V instructions
2. **SpvBuilder**: A utility that builds and manages SPIR-V instructions and modules
3. **SPIR-V Remapper**: An optional post-processing component for optimizing and remapping the generated SPIR-V

### SPIR-V Generation in the Compilation Pipeline

```mermaid
flowchart TD
    subgraph "Front-end"
        Source["GLSL/HLSL Source"]
        Preprocessor["Preprocessor"]
        Scanner["Scanner/Lexer"]
        Parser["Parser"]
        SymTable["Symbol Table"]
        IR["Intermediate Representation"]
        
        Source --> Preprocessor
        Preprocessor --> Scanner
        Scanner --> Parser
        Parser --> SymTable
        Parser --> IR
    end
    
    subgraph "Back-end (SPIR-V Generation)"
        Traverser["TGlslangToSpvTraverser"]
        Builder["SpvBuilder"]
        SPIRVMod["SPIR-V Module"]
        SPIRVOpt["SPIR-V Optimizer (Optional)"]
        SPIRVRemap["SPIR-V Remapper (Optional)"]
        SPIRVBin["SPIR-V Binary"]
        
        Traverser --> Builder
        Builder --> SPIRVMod
        SPIRVMod --> SPIRVOpt
        SPIRVOpt --> SPIRVRemap
        SPIRVRemap --> SPIRVBin
        SPIRVMod --> SPIRVBin
    end
    
    IR --> Traverser
```

Sources: [SPIRV/GlslangToSpv.cpp:118-140](), [SPIRV/GlslangToSpv.cpp:43-57](), [SPIRV/SPVRemapper.cpp]()

## SPIR-V Generation Process

The SPIR-V generation process follows these key steps:

1. Create a SPIR-V traverser for the intermediate representation
2. Traverse the IR, visiting each node type and generating corresponding SPIR-V instructions
3. Finalize the SPIR-V module
4. Optionally optimize and remap the SPIR-V code
5. Output the final SPIR-V binary

### Entry Point

The main entry point for SPIR-V generation is the `GlslangToSpv` function, which orchestrates the entire SPIR-V generation process.

```mermaid
flowchart TD
    GlslangToSpv["GlslangToSpv()"] --> CreateTraverser["Create TGlslangToSpvTraverser"]
    CreateTraverser --> VisitTree["Visit IR Tree"]
    VisitTree --> FinishSpv["finishSpv()"]
    FinishSpv --> DumpSpv["dumpSpv()"]
    
    subgraph "Tree Traversal"
        VisitFunctions["visitFunctions()"]
        HandleEntryPoint["handleFunctionEntry()"]
        VisitStatements["Visit statements and expressions"]
        
        VisitFunctions --> HandleEntryPoint
        HandleEntryPoint --> VisitStatements
    end
    
    VisitTree --> VisitFunctions
```

Sources: [SPIRV/GlslangToSpv.cpp:43-57]()

## Key Components

### TGlslangToSpvTraverser

This is the core class for SPIR-V generation. It inherits from `glslang::TIntermTraverser` and implements visitor methods for different types of nodes in the intermediate representation.

The traverser handles:
- Type translation (converting glslang types to SPIR-V types)
- Variable declarations and initialization
- Function declarations and definitions
- Expression translation
- Control flow constructs
- Built-in functions and operations

Key methods include:
- `visitAggregate`: Handles function definitions, blocks, and other aggregate nodes
- `visitBinary`: Translates binary operations
- `visitUnary`: Translates unary operations
- `visitSelection`: Handles if-else statements
- `visitSwitch`: Handles switch statements
- `visitLoop`: Handles loop constructs
- `visitBranch`: Handles break and continue statements

Sources: [SPIRV/GlslangToSpv.cpp:118-140](), [SPIRV/GlslangToSpv.cpp:478-493]()

### SpvBuilder

The `SpvBuilder` class provides utilities for constructing SPIR-V modules. It encapsulates the details of SPIR-V instruction formats and provides a higher-level interface for creating SPIR-V constructs.

Key responsibilities:
- Creating SPIR-V types
- Adding variables, functions, and constants
- Building control flow constructs
- Managing the SPIR-V module structure
- Adding decorations and metadata

Sources: [SPIRV/SpvBuilder.cpp:57-75](), [SPIRV/SpvBuilder.h:39-44]()

### AccessChain Handling

An important aspect of SPIR-V generation is handling access chains for complex data types like arrays, structures, and matrices. The SpvBuilder provides an AccessChain class that keeps track of the base object and indices used to access elements within composite objects.

Sources: [SPIRV/SpvBuilder.h:606-652]()

### SPIR-V Remapper

The SPIR-V Remapper is an optional post-processing step that optimizes the generated SPIR-V code:

- Remapping IDs to make them more compact
- Eliminating duplicates
- Stripping debug information
- Reordering instructions for better performance

Sources: [SPIRV/SPVRemapper.cpp:1-7](), [SPIRV/SPVRemapper.h:1-6]()

## Type Translation

One of the core functions of the SPIR-V generator is translating glslang types to SPIR-V types. This translation handles:

- Basic types (int, float, bool)
- Vector and matrix types
- Array types
- Structure types
- Image and sampler types
- Function types
- Pointer types

The main method responsible for this is `convertGlslangToSpvType()`.

```mermaid
flowchart TD
    GlslangType["Glslang Type"] --> CheckCache["Check type cache"]
    CheckCache -->|"Not found"| TypeCategory["Determine type category"]
    CheckCache -->|"Found"| ReturnCached["Return cached type"]
    
    TypeCategory -->|"Basic type"| CreateBasicType["Create basic type"]
    TypeCategory -->|"Vector"| CreateVectorType["Create vector type"]
    TypeCategory -->|"Matrix"| CreateMatrixType["Create matrix type"]
    TypeCategory -->|"Structure"| CreateStructType["Create struct type"]
    TypeCategory -->|"Array"| CreateArrayType["Create array type"]
    TypeCategory -->|"Sampler/Image"| CreateSamplerType["Create sampler/image type"]
    
    CreateBasicType --> CacheType["Cache and return type"]
    CreateVectorType --> CacheType
    CreateMatrixType --> CacheType
    CreateStructType --> CacheType
    CreateArrayType --> CacheType
    CreateSamplerType --> CacheType
```

Sources: [SPIRV/GlslangToSpv.cpp:166-177]()

## Expression Translation

The traverser translates expressions by recursively visiting the expression tree and generating appropriate SPIR-V instructions. Common expression types include:

- Constant expressions
- Variable references
- Binary operations
- Unary operations
- Function calls
- Constructors
- Aggregate initializers

For binary and unary operations, the traverser determines the appropriate SPIR-V opcode based on the operation type and operand types.

Sources: [SPIRV/GlslangToSpv.cpp:202-241]()

## Function and Control Flow Translation

Functions and control flow constructs are translated to SPIR-V as follows:

### Functions
- Entry points are specially marked in SPIR-V
- Function parameters, return types, and bodies are translated
- Local variables are allocated at the beginning of function bodies

### Control Flow
- Selection (if/else) statements are translated to SPIR-V selection constructs
- Switch statements are translated to SPIR-V switch constructs
- Loops are translated to SPIR-V loop constructs
- Break and continue statements are handled with appropriate branch instructions

Sources: [SPIRV/GlslangToSpv.cpp:131-137](), [SPIRV/GlslangToSpv.cpp:191-195]()

## Extensions and Capabilities

The SPIR-V generator automatically adds required SPIR-V capabilities and extensions based on the features used in the shader. For example:

- Geometry shaders require the Geometry capability
- Tessellation shaders require the Tessellation capability
- Some specific functions or operations require extensions
- Image formats may require specific capabilities

The traverser tracks what capabilities and extensions are needed and adds them to the SPIR-V module.

Sources: [SPIRV/GlslangToSpv.cpp:667-682]()

## Usage and Integration

To generate SPIR-V from glslang's intermediate representation, use the `GlslangToSpv` function:

```cpp
void GlslangToSpv(const glslang::TIntermediate& intermediate, std::vector<unsigned int>& spirv)
```

This function takes the intermediate representation and populates the provided vector with the SPIR-V binary code.

Sources: [SPIRV/GlslangToSpv.h:44-45]()

## SPIR-V Debugging and Optimization Options

The SPIR-V generation process supports various options for debugging and optimization:

- Debug information can be included in the SPIR-V output
- Optimizations can be enabled or disabled
- Validation can be performed on the generated SPIR-V

These options can be configured through the `SpvOptions` structure.

Sources: [SPIRV/GlslangToSpv.cpp:245-250]()

## Examples of Translation

Here are some examples of how glslang constructs are translated to SPIR-V:

### Variable Declaration
A global variable declaration in glslang is translated to:
1. A SPIR-V type definition (if needed)
2. A SPIR-V variable declaration with appropriate storage class
3. Decorations for layout qualifiers, built-ins, etc.

### Function Call
A function call in glslang is translated to:
1. SPIR-V instructions to evaluate all arguments
2. A SPIR-V OpFunctionCall instruction

### Control Flow
An if-else statement in glslang is translated to:
1. SPIR-V instructions to evaluate the condition
2. OpSelectionMerge and OpBranchConditional instructions
3. SPIR-V blocks for the then and else clauses
4. Branches to the merge block

Sources: [SPIRV/GlslangToSpv.cpp:128-136](), [SPIRV/GlslangToSpv.cpp:195-201]()

---

# Page: SPIR-V Remapper

# SPIR-V Remapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/continuous_deployment.yml](.github/workflows/continuous_deployment.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/deploy.js](.github/workflows/deploy.js)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [CHANGES.md](CHANGES.md)
- [README-spirv-remap.txt](README-spirv-remap.txt)
- [README.md](README.md)
- [SPIRV/SPVRemapper.cpp](SPIRV/SPVRemapper.cpp)
- [SPIRV/SPVRemapper.h](SPIRV/SPVRemapper.h)
- [StandAlone/spirv-remap.cpp](StandAlone/spirv-remap.cpp)
- [Test/find_package/CMakeLists.txt](Test/find_package/CMakeLists.txt)
- [Test/find_package/example.c](Test/find_package/example.c)
- [Test/find_package/stub.cpp](Test/find_package/stub.cpp)

</details>



## Purpose and Scope

The SPIR-V Remapper is a utility within the glslang framework that transforms SPIR-V binary files into more optimized SPIR-V binary files. Its primary functions include:

- Remapping IDs to improve entropy for better compression
- Stripping debug information
- Optimizing load/store operations
- Dead code elimination (unused functions, variables, and types)

This document describes the architecture, capabilities, and usage of the SPIR-V Remapper component. For information about SPIR-V generation, see [SPIR-V Generation](#5).

Sources: [SPIRV/SPVRemapper.h:58-102](), [README-spirv-remap.txt:7-23]()

## Architecture Overview

The SPIR-V Remapper sits in the post-processing phase of the shader compilation pipeline, operating after the SPIR-V generation but before the final output.

```mermaid
flowchart LR
    subgraph "Shader Input"
        Shader["Shader Source<br>(GLSL/HLSL)"]
    end
    
    subgraph "Compilation Pipeline"
        Parser["Parser & AST"]
        SPIRV["SPIR-V Generation"]
        Remapper["SPIR-V Remapper"]
    end
    
    subgraph "Output"
        OptimizedSPIRV["Optimized SPIR-V Binary"]
    end
    
    Shader --> Parser
    Parser --> SPIRV
    SPIRV --> Remapper
    Remapper --> OptimizedSPIRV
```

The SPIR-V Remapper is implemented as a standalone module that can be used either:
1. Programmatically through its C++ API
2. Via the command-line utility `spirv-remap`

Sources: [SPIRV/SPVRemapper.h](), [StandAlone/spirv-remap.cpp]()

## Core Components

The main components of the SPIR-V Remapper system are:

```mermaid
classDiagram
    class spirvbin_t {
        +remap(std::vector<uint32_t>&, options)
        +stripDebug()
        +mapNames()
        +dceFuncs()
        +dceVars()
        +dceTypes()
        +optLoadStore()
    }
    
    class spirvbin_base_t {
        +enum Options
    }
    
    class "spirv-remap" {
        +main()
        +execute()
        +parseCmdLine()
    }
    
    spirvbin_t --|> spirvbin_base_t : inherits
    "spirv-remap" --> spirvbin_t : uses
```

### Key Classes

1. **spirvbin_base_t**: Base class defining optimization and remapping options
2. **spirvbin_t**: Main remapper implementation class that handles SPIR-V transformations
3. **spirv-remap**: Command-line tool that provides a user interface to the remapper

Sources: [SPIRV/SPVRemapper.h:61-82](), [SPIRV/SPVRemapper.h:101-296](), [StandAlone/spirv-remap.cpp:365-402]()

## Remapping Process

The remapping process follows these steps:

```mermaid
flowchart TD
    A["Read SPIR-V binary"] --> B["Build local ID maps"]
    B --> C["Strip debug info (optional)"]
    C --> D["Map types and constants"]
    D --> E["Map function bodies"]
    E --> F["Dead code elimination (optional)"]
    F --> G["Load/store optimization (optional)"]
    G --> H["Apply ID mapping"]
    H --> I["Write optimized SPIR-V binary"]
```

When remapping a SPIR-V binary, the system:

1. Analyzes the structure of the input SPIR-V module
2. Builds internal maps of identifiers, functions, types, etc.
3. Applies requested transformations (stripping, DCE, optimizations)
4. Remaps IDs to improve the entropy characteristics
5. Produces the optimized output SPIR-V binary

Sources: [SPIRV/SPVRemapper.cpp:126-250](), [SPIRV/SPVRemapper.cpp:326-375]()

## Remapping Operations

The SPIR-V Remapper supports several transformation operations:

| Operation | Description | Option Flag |
|-----------|-------------|-------------|
| ID Mapping | Remaps IDs for better compression | `MAP_ALL` |
| Debug Stripping | Removes debug information | `STRIP` |
| Dead Function Elimination | Removes unused functions | `DCE_FUNCS` |
| Dead Variable Elimination | Removes unused variables | `DCE_VARS` |
| Dead Type Elimination | Removes unused types | `DCE_TYPES` |
| Load/Store Optimization | Optimizes memory operations | `OPT_LOADSTORE` |

These operations can be combined as needed using bitwise OR operations on the option flags.

Sources: [SPIRV/SPVRemapper.h:64-80](), [README-spirv-remap.txt:120-135]()

## API Usage

The main API for the SPIR-V Remapper is through the `spirvbin_t` class:

```cpp
// Create a remapper instance (optional verbosity level)
spv::spirvbin_t remapper(verbosityLevel);

// Remap a SPIR-V binary with specified options
remapper.remap(spirvVector, spv::spirvbin_t::DO_EVERYTHING);

// Register custom error/log handlers if needed
spv::spirvbin_t::registerErrorHandler(errorHandlerFn);
spv::spirvbin_t::registerLogHandler(logHandlerFn);
```

The remapper operates directly on an `std::vector<std::uint32_t>` containing the SPIR-V binary words.

Sources: [SPIRV/SPVRemapper.h:109-122](), [README-spirv-remap.txt:63-104]()

## Command-Line Usage

The `spirv-remap` command-line tool provides a user-friendly interface to the SPIR-V Remapper functionality:

```mermaid
flowchart LR
    A["Command-Line Arguments"] --> B["spirv-remap"]
    B --> C["Parse Options"]
    C --> D["Read Input Files"]
    D --> E["Create spirvbin_t"]
    E --> F["Remap SPIR-V"]
    F --> G["Write Output Files"]
```

Basic command-line usage:

```
spirv-remap --map all --input shader.spv --output optimized.spv
```

For comprehensive operations:

```
spirv-remap --do-everything --input shader.spv --output optimized.spv
```

Sources: [StandAlone/spirv-remap.cpp:164-361](), [README-spirv-remap.txt:35-55]()

## Implementation Details

### ID Mapping

The remapper traverses the SPIR-V module and builds two key mappings:
- Old-to-New ID mappings (for transformation)
- Position mappings (tracking instruction locations)

```mermaid
flowchart TD
    A["spirvbin_t::buildLocalMaps()"] --> B["Process all instructions"]
    B --> C["Map IDs"]
    B --> D["Identify types & constants"]
    B --> E["Track function boundaries"]
    C --> F["spirvbin_t::localId()"]
    F --> G["Map old ID to new ID"]
```

The process maintains a map of original IDs to remapped IDs, ensuring consistent remapping throughout the module.

Sources: [SPIRV/SPVRemapper.cpp:417-503](), [SPIRV/SPVRemapper.cpp:258-302]()

### Instruction Processing

The remapper processes SPIR-V instructions individually, handling various instruction formats:

```mermaid
flowchart TD
    A["spirvbin_t::process()"] --> B["For each instruction"]
    B --> C["spirvbin_t::processInstruction()"]
    C --> D{"Determine instruction type"}
    D --> E["Process type & result IDs"]
    E --> F["Process operands by class"]
    F --> G["Apply transformation functions"]
```

The `processInstruction()` method analyzes each SPIR-V instruction and applies appropriate transformations based on the instruction type and operands.

Sources: [SPIRV/SPVRemapper.cpp:530-727](), [SPIRV/SPVRemapper.cpp:729-750]()

### Debug Stripping

When debug information stripping is requested, the remapper identifies and marks instructions to be removed:

```cpp
// Strip instructions in the stripOp set: debug info.
process(
    [&](spv::Op opCode, unsigned start) {
        // remember opcodes we want to strip later
        if (isStripOp(opCode, start))
            stripInst(start);
        return true;
    },
    op_fn_nop);
```

This includes instructions like `OpSource`, `OpSourceExtension`, `OpName`, and `OpLine` that provide debug information but aren't needed for execution.

Sources: [SPIRV/SPVRemapper.cpp:378-389](), [SPIRV/SPVRemapper.cpp:158-182]()

### Dead Code Elimination

The DCE (Dead Code Elimination) process removes unused functions, variables, and types:

1. **Function DCE**: Identifies functions that are never called and removes them
2. **Variable DCE**: Removes variables that are never referenced
3. **Type DCE**: Removes types that are no longer used by any remaining code

The process builds dependency graphs and iteratively removes elements that have no dependencies until reaching a fixed point.

Sources: [SPIRV/SPVRemapper.cpp:230-234]()

## Recent Enhancements

Recent updates to the SPIR-V Remapper include:

- Support for ray tracing extension types (OpTypeRayQueryKHR and OpTypeAccelerationStructureKHR)
- Improved whitelist filtering for debug comments
- Support for remapping OpExtInst instruction set IDs
- Output file per module option

Sources: [CHANGES.md:15-19](), [CHANGES.md:261-262](), [CHANGES.md:300-301]()

## Conclusion

The SPIR-V Remapper is a powerful tool for optimizing SPIR-V shaders, offering both programmatic and command-line interfaces. It provides a comprehensive set of optimization techniques that can significantly reduce the size of shader binaries and improve their compression characteristics, especially when multiple shaders are compressed together.

By canonicalizing representations and removing unnecessary information, the SPIR-V Remapper helps improve overall shader performance and storage efficiency in graphics applications.

---

# Page: SPIR-V Optimization

# SPIR-V Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/continuous_deployment.yml](.github/workflows/continuous_deployment.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/deploy.js](.github/workflows/deploy.js)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [CHANGES.md](CHANGES.md)
- [README-spirv-remap.txt](README-spirv-remap.txt)
- [README.md](README.md)
- [SPIRV/CInterface/spirv_c_interface.cpp](SPIRV/CInterface/spirv_c_interface.cpp)
- [SPIRV/GlslangToSpv.h](SPIRV/GlslangToSpv.h)
- [SPIRV/InReadableOrder.cpp](SPIRV/InReadableOrder.cpp)
- [SPIRV/Logger.cpp](SPIRV/Logger.cpp)
- [SPIRV/Logger.h](SPIRV/Logger.h)
- [SPIRV/SPVRemapper.cpp](SPIRV/SPVRemapper.cpp)
- [SPIRV/SPVRemapper.h](SPIRV/SPVRemapper.h)
- [SPIRV/SpvTools.cpp](SPIRV/SpvTools.cpp)
- [SPIRV/SpvTools.h](SPIRV/SpvTools.h)
- [SPIRV/disassemble.h](SPIRV/disassemble.h)
- [SPIRV/doc.h](SPIRV/doc.h)
- [StandAlone/spirv-remap.cpp](StandAlone/spirv-remap.cpp)
- [Test/baseResults/spv.300layout.vert.out](Test/baseResults/spv.300layout.vert.out)
- [Test/baseResults/spv.bool.vert.out](Test/baseResults/spv.bool.vert.out)
- [Test/baseResults/spv.branch-return.vert.out](Test/baseResults/spv.branch-return.vert.out)
- [Test/baseResults/spv.deepRvalue.frag.out](Test/baseResults/spv.deepRvalue.frag.out)
- [Test/baseResults/spv.for-complex-condition.vert.out](Test/baseResults/spv.for-complex-condition.vert.out)
- [Test/baseResults/spv.matrix.frag.out](Test/baseResults/spv.matrix.frag.out)
- [Test/baseResults/spv.matrix2.frag.out](Test/baseResults/spv.matrix2.frag.out)
- [Test/find_package/CMakeLists.txt](Test/find_package/CMakeLists.txt)
- [Test/find_package/example.c](Test/find_package/example.c)
- [Test/find_package/stub.cpp](Test/find_package/stub.cpp)
- [Test/spv.300layout.vert](Test/spv.300layout.vert)
- [Test/spv.branch-return.vert](Test/spv.branch-return.vert)
- [Test/spv.for-complex-condition.vert](Test/spv.for-complex-condition.vert)
- [Test/spv.matrix.frag](Test/spv.matrix.frag)
- [Test/spv.matrix2.frag](Test/spv.matrix2.frag)
- [glslang/CInterface/glslang_c_interface.cpp](glslang/CInterface/glslang_c_interface.cpp)
- [glslang/Include/glslang_c_interface.h](glslang/Include/glslang_c_interface.h)
- [glslang/Include/glslang_c_shader_types.h](glslang/Include/glslang_c_shader_types.h)
- [glslang/Include/visibility.h](glslang/Include/visibility.h)
- [known_good.json](known_good.json)

</details>



This page describes how glslang performs optimizations on SPIR-V code after it has been generated from the glslang intermediate representation. For information about SPIR-V remapping, which is a different post-processing technique focused on ID reassignment, see [SPIR-V Remapper](#5.1).

## Overview

The SPIR-V optimization functionality in glslang leverages the SPIRV-Tools library to apply a series of performance-improving transformations to the generated SPIR-V code. These optimizations can reduce code size, improve runtime performance, and eliminate dead code.

Optimization is an optional step in the SPIR-V generation process - by default, the optimizer is disabled, but it can be enabled by setting appropriate options.

```mermaid
flowchart TD
    IR["Intermediate Representation"]
    SPIRV["Raw SPIR-V Generation"]
    OPT["SPIR-V Optimization"]
    VAL["SPIR-V Validation"]
    OUT["Optimized SPIR-V"]
    
    IR --> SPIRV
    SPIRV --> OPT
    OPT --> VAL
    VAL --> OUT
    
    class IR,SPIRV,OPT,VAL,OUT normal
```

Sources: [SPIRV/SpvTools.cpp:182-234](), [SPIRV/GlslangToSpv.h:47-58]()

## Optimization Configuration

Optimizations are controlled through the `SpvOptions` structure, which allows fine-grained control over which optimizations are applied.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `generateDebugInfo` | bool | false | Generate debug information |
| `stripDebugInfo` | bool | false | Strip debug information from SPIR-V |
| `disableOptimizer` | bool | true | Disable all optimization passes |
| `optimizeSize` | bool | false | Optimize for size rather than performance |
| `disassemble` | bool | false | Disassemble SPIR-V after optimization |
| `validate` | bool | false | Validate SPIR-V after optimization |
| `emitNonSemanticShaderDebugInfo` | bool | false | Generate non-semantic debug info |
| `emitNonSemanticShaderDebugSource` | bool | false | Generate non-semantic debug source |
| `compileOnly` | bool | false | Compile only, do not link |
| `optimizerAllowExpandedIDBound` | bool | false | Allow optimizer to expand ID bound |

Sources: [SPIRV/GlslangToSpv.h:47-58]()

## SPIRV-Tools Integration

Glslang integrates with the SPIRV-Tools library to perform optimizations. The main optimization function is `SpirvToolsTransform`, which applies a series of optimization passes to the generated SPIR-V code.

```mermaid
graph TD
    subgraph "glslang"
        GLS["GlslangToSpv"]
        SPV["SPIR-V Generation"]
    end
    
    subgraph "SPIRV-Tools"
        OPT["Optimizer"]
        PASS1["DeadBranchElimination"]
        PASS2["MergeReturn"]
        PASS3["InlineExhaustive"]
        PASS4["EliminateDeadFunctions"]
        PASS5["ScalarReplacement"]
        PASS6["LocalAccessChainConvert"]
        PASS7["LocalSingleBlockLoadStoreElim"]
        PASS8["LocalSingleStoreElim"]
        PASS9["SimplificationPass"]
        PASS10["AggressiveDCE"]
        PASS11["VectorDCE"]
        PASS12["DeadInsertElim"]
        PASS13["BlockMerge"]
        PASS14["LocalMultiStoreElim"]
        PASS15["IfConversion"]
        PASS16["InterpolateFixup"]
        PASS17["RedundancyElimination"]
        PASS18["EliminateDeadInputComponents"]
        
        OPT --> PASS1
        OPT --> PASS2
        OPT --> PASS3
        OPT --> PASS4
        OPT --> PASS5
        OPT --> PASS6
        OPT --> PASS7
        OPT --> PASS8
        OPT --> PASS9
        OPT --> PASS10
        OPT --> PASS11
        OPT --> PASS12
        OPT --> PASS13
        OPT --> PASS14
        OPT --> PASS15
        OPT --> PASS16
        OPT --> PASS17
        OPT --> PASS18
    end
    
    GLS --> SPV
    SPV --> OPT
```

Sources: [SPIRV/SpvTools.cpp:182-234](), [SPIRV/SpvTools.h:77-79]()

### Optimization Passes

The SPIRV-Tools optimizer applies the following optimization passes:

1. **Strip Debug Info**: Removes debug information if requested
2. **Dead Branch Elimination**: Removes unreachable code blocks
3. **Merge Return**: Merges multiple return statements into a single one
4. **Inline Functions**: Inlines function calls for better optimization
5. **Eliminate Dead Functions**: Removes functions that are never called
6. **Scalar Replacement**: Breaks down aggregates (structs, arrays) into scalars
7. **Local Access Chain Conversion**: Optimizes chains of access operations
8. **Load/Store Elimination**: Eliminates redundant loads and stores
9. **Simplification**: Simplifies arithmetic expressions
10. **Aggressive Dead Code Elimination**: Eliminates unused code
11. **Vector Dead Code Elimination**: Eliminates unused vector components
12. **Dead Insert Elimination**: Eliminates unused struct/array element insertions
13. **Block Merging**: Merges basic blocks where possible
14. **If Conversion**: Converts if-else constructs to select operations
15. **Interpolate Fixup**: Fixes interpolation issues

Sources: [SPIRV/SpvTools.cpp:199-228]()

## Special-Purpose Optimization Functions

In addition to the general-purpose optimizer, glslang provides several specialized optimization functions for specific needs:

### Dead Code Elimination

Functions for eliminating dead code:

1. **SpirvToolsEliminateDeadInputComponents**: Eliminates unused input components
2. **SpirvToolsAnalyzeDeadOutputStores**: Analyzes dead output stores
3. **SpirvToolsEliminateDeadOutputStores**: Eliminates dead output stores

Sources: [SPIRV/SpvTools.cpp:261-294](), [SPIRV/SpvTools.h:81-97]()

### Debug Information Stripping

The `SpirvToolsStripDebugInfo` function strips debug information from SPIR-V:

```cpp
void SpirvToolsStripDebugInfo(const glslang::TIntermediate& intermediate,
                             std::vector<unsigned int>& spirv, spv::SpvBuildLogger*);
```

This function is automatically called as part of optimization if `stripDebugInfo` is enabled in `SpvOptions`, but can also be called separately if optimization is disabled.

Sources: [SPIRV/SpvTools.cpp:296-313](), [SPIRV/SpvTools.h:98-103]()

## C Interface

The glslang C interface provides functions for generating optimized SPIR-V. The main functions are:

```cpp
void glslang_program_SPIRV_generate(glslang_program_t* program, glslang_stage_t stage);
void glslang_program_SPIRV_generate_with_options(glslang_program_t* program, glslang_stage_t stage, glslang_spv_options_t* spv_options);
```

The `glslang_spv_options_t` structure mirrors the `SpvOptions` structure and allows control over the optimization process from the C API.

Sources: [SPIRV/CInterface/spirv_c_interface.cpp:86-105](), [glslang/Include/glslang_c_interface.h:230-242]()

## Example Usage

Here's an example of how to use the optimization functionality:

1. Create and configure SpvOptions:

```cpp
glslang::SpvOptions options;
options.disableOptimizer = false;  // Enable optimizer
options.optimizeSize = true;       // Optimize for size
options.stripDebugInfo = true;     // Strip debug info
```

2. Apply optimization when generating SPIR-V:

```cpp
std::vector<unsigned int> spirv;
glslang::GlslangToSpv(*intermediate, spirv, logger, &options);
```

3. For separate optimization (if SPIR-V is already generated):

```cpp
glslang::SpirvToolsTransform(intermediate, spirv, logger, &options);
```

## Validation

After optimization, it's often useful to validate the SPIR-V code to ensure that it's still valid according to the SPIR-V specification. This can be done using the `SpirvToolsValidate` function:

```cpp
void SpirvToolsValidate(const glslang::TIntermediate& intermediate, 
                        std::vector<unsigned int>& spirv,
                        spv::SpvBuildLogger* logger, 
                        bool prelegalization);
```

Validation can also be enabled by setting the `validate` option in `SpvOptions`.

Sources: [SPIRV/SpvTools.cpp:155-181](), [SPIRV/SpvTools.h:73-75]()

## Optimization vs. Remapping

SPIR-V optimization should not be confused with SPIR-V remapping. While optimization focuses on improving performance and reducing code size, remapping (provided by the `spirvbin_t` class) focuses on improving compression ratios by canonicalizing IDs.

To learn more about SPIR-V remapping, see [SPIR-V Remapper](#5.1).

Sources: [SPIRV/SPVRemapper.h:58-81](), [README-spirv-remap.txt:8-15]()

---

# Page: Interfaces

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

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [glslang/MachineIndependent/ShaderLang.cpp](glslang/MachineIndependent/ShaderLang.cpp)
- [glslang/MachineIndependent/iomapper.cpp](glslang/MachineIndependent/iomapper.cpp)
- [glslang/MachineIndependent/iomapper.h](glslang/MachineIndependent/iomapper.h)
- [glslang/Public/ShaderLang.h](glslang/Public/ShaderLang.h)
- [gtests/TestFixture.h](gtests/TestFixture.h)

</details>



This document describes the command-line interface in glslang, focusing on the standalone executable `glslangValidator` for validating and preprocessing GLSL/HLSL shaders, as well as compiling them into SPIR-V. For information about programmatic C/C++ interfaces, see the [C/C++ Interface](#6.2) documentation.

## Overview

The glslang command-line interface provides direct access to the glslang compiler from the command line, allowing users to:

1. Validate GLSL or HLSL shaders against relevant specifications
2. Preprocess shader source files
3. Compile shaders into SPIR-V binary format
4. Link multiple shaders into a program
5. Perform reflection on shader inputs/outputs
6. Apply optimizations to generated SPIR-V code

The tool is typically used within build systems, shader development workflows, and testing frameworks to verify shader correctness and generate deployable SPIR-V code.

Sources: [StandAlone/StandAlone.cpp:77-139](), [Test/runtests:1-33]()

## Basic Usage

### Command Structure

The basic command structure follows this pattern:

```
glslangValidator [options] file1 file2 ...
```

Where each input file is processed according to the specified options. The tool determines the shader stage based on the file extension or through explicit stage specification.

### Standard File Extensions

| Extension | Stage |
|-----------|-------|
| .vert | Vertex Shader |
| .tesc | Tessellation Control Shader |
| .tese | Tessellation Evaluation Shader |
| .geom | Geometry Shader |
| .frag | Fragment Shader |
| .comp | Compute Shader |
| .rgen | Ray Generation Shader |
| .rint | Ray Intersection Shader |
| .rahit | Any Hit Shader |
| .rchit | Closest Hit Shader |
| .rmiss | Miss Shader |
| .rcall | Callable Shader |
| .mesh | Mesh Shader |
| .task | Task Shader |

Sources: [StandAlone/StandAlone.cpp:297-322](), [Test/runtests:43-44]()

## Command-Line Interface Architecture

### Command Flow Diagram

```mermaid
flowchart TD
    input["Input Files"] --> args["Process Arguments"]
    args --> workItems["Create Work Items"]
    workItems --> compile["Compile Shaders"]
    workItems --> link["Link Shaders (if enabled)"]
    compile --> |"Success"| output["Generate Output"]
    compile --> |"Failure"| error["Report Errors"]
    link --> |"Success"| output
    link --> |"Failure"| error
    output --> binFile["SPIR-V Binary File"]
    output --> hexOutput["Hex Output (if requested)"]
    output --> reflection["Reflection Data (if requested)"]
```

Sources: [StandAlone/StandAlone.cpp:556-1179](), [StandAlone/StandAlone.cpp:1748-1989]()

### Interface to Core Components

```mermaid
graph TD
    subgraph "Command-Line Interface"
        CLI["StandAlone.cpp<br>Main Entry Point"]
        Args["ProcessArguments()"]
        Compile["CompileFile()"]
        Link["LinkProgram()"]
    end
    
    subgraph "Core Compiler Components"
        SL["glslang::TShader"]
        PP["Preprocessor"]
        Parser["Parser"]
        Interm["Intermediate"]
        Reflect["Reflection"]
        SPIRV["SPIR-V Generator"]
    end
    
    CLI --> Args
    Args --> Compile
    Args --> Link
    
    Compile --> SL
    SL --> PP
    PP --> Parser
    Parser --> Interm
    Interm --> SPIRV
    Interm --> Reflect
```

Sources: [StandAlone/StandAlone.cpp:145-149](), [glslang/MachineIndependent/ShaderLang.cpp:92-131](), [glslang/Public/ShaderLang.h:450-464]()

## Command-Line Options

The command-line tool accepts numerous options that control its behavior. These options are defined in the `TOptions` enum in StandAlone.cpp.

### Input/Output Options

| Option | Description |
|--------|-------------|
| `-I<path>` | Add directory to include search path |
| `-o <file>` | Output file name |
| `-e <name>` | Specify entry-point name |
| `--source-entrypoint <name>` | Specify source entry point name (distinct from -e) |
| `--stdin` | Read from standard input |
| `-S <stage>` | Specify shader stage (instead of using file extension) |
| `--variable-name <name>` | Specify variable name for hex output |
| `--depfile <file>` | Output dependency file (for build systems) |

Sources: [StandAlone/StandAlone.cpp:183-193](), [StandAlone/StandAlone.cpp:626-647](), [Test/runtests:118-124]()

### Language and Target Options

| Option | Description |
|--------|-------------|
| `-D<macro>[=<def>]` | Define preprocessor macro |
| `-U<macro>` | Undefine preprocessor macro |
| `-P<text>` | Add text to preamble |
| `--glsl-version <num>` | Force GLSL version to a specific value |
| `--target-env <env>` | Set target environment: vulkan1.0-1.3, opengl, spirv1.0-1.6 |
| `--client <client>` | Specify client (vulkan100, opengl100) |
| `-V` | Generate SPIR-V binary, under Vulkan semantics |
| `-G` | Generate SPIR-V binary, under OpenGL semantics |
| `-H` | Process HLSL input |

Sources: [StandAlone/StandAlone.cpp:626-647](), [StandAlone/StandAlone.cpp:834-875](), [Test/runtests:226-234]()

### Resource Binding Options

| Option | Description |
|--------|-------------|
| `--shift-binding [stage] <binding>` | Base binding number for given resource type |
| `--ssb <num>` | Set SSBO binding base |
| `--sub <num>` | Set UBO binding base |
| `--sbb <num>` | Set buffer binding base |
| `--stb <num>` | Set texture binding base |
| `--sib <num>` | Set image binding base |
| `--rsb <name> <set> <binding>` | Set descriptor set and binding for named resources |
| `--auto-map-bindings` | Automatically map bindings |
| `--auto-map-locations` | Automatically map locations |

Sources: [StandAlone/StandAlone.cpp:359-402](), [StandAlone/StandAlone.cpp:635-640](), [Test/runtests:142-148]()

### Optimization and Reflection Options

| Option | Description |
|--------|-------------|
| `-Od` | Disable optimization |
| `-Os` | Optimize for size |
| `--lto` | Perform link-time optimization |
| `-r` | Dump reflection information |
| `--reflect-strict-array-suffix` | Reflect strict array suffix |
| `--reflect-basic-array-suffix` | Reflect basic array suffix |
| `--reflect-intermediate-io` | Reflect intermediate I/O |
| `--reflect-separate-buffers` | Reflect buffers separately |
| `--reflect-all-block-variables` | Reflect all block variables |
| `--reflect-unwrap-io-blocks` | Unwrap I/O blocks in reflection |
| `--reflect-all-io-variables` | Reflect all I/O variables |

Sources: [StandAlone/StandAlone.cpp:107-116](), [StandAlone/StandAlone.cpp:758-776](), [Test/runtests:59-73]()

### Debug and Validation Options

| Option | Description |
|--------|-------------|
| `-g` | Generate debug information |
| `--spirv-dis` | Output SPIR-V disassembly |
| `--spirv-val` | Validate generated SPIR-V |
| `--validate-io` | Validate cross-stage I/O |
| `-l` | Link shaders into a single program |
| `-C` | Cascading errors enabled |
| `--enhanced-msgs` | Enhanced error messages |
| `--suppress-warnings` | Suppress warnings |
| `-w` | Suppress warnings (short form) |

Sources: [StandAlone/StandAlone.cpp:107-116](), [StandAlone/StandAlone.cpp:704-712](), [Test/runtests:172-177]()

## Common Usage Examples

### Basic Validation

```
glslangValidator shader.vert
```

Validates a vertex shader against the appropriate specification without generating output.

### Compiling to SPIR-V

```
glslangValidator -V shader.frag -o shader.frag.spv
```

Compiles a fragment shader to SPIR-V binary format for Vulkan.

### HLSL Compilation

```
glslangValidator -H -e main -V -D -Od shader.hlsl -o shader.spv
```

Compiles an HLSL shader with entry point "main" to SPIR-V for Vulkan with debug information.

### Linking Multiple Shaders

```
glslangValidator -l -V vertex.vert fragment.frag -o program.spv
```

Links a vertex and fragment shader into a single SPIR-V binary.

### Reflection

```
glslangValidator -l -q -C reflection.vert > reflection.out
```

Generates reflection information for shader inputs, outputs, and uniform resources.

Sources: [Test/runtests:49-52](), [Test/runtests:59-73](), [Test/runtests:97-99](), [Test/runtests:142-148]()

## Error Handling and Return Codes

The command-line tool returns specific exit codes to indicate success or various failure conditions:

| Return Code | Enumeration | Meaning |
|-------------|-------------|---------|
| 0 | ESuccess | Command completed successfully |
| 1 | EFailUsage | Incorrect command-line usage |
| 2 | EFailCompile | Compilation failed |
| 3 | EFailLink | Linking failed |
| 4 | EFailCompilerCreate | Failed to create compiler |
| 5 | EFailThreadCreate | Failed to create thread (for multi-threading) |
| 6 | EFailLinkerCreate | Failed to create linker |

Sources: [StandAlone/StandAlone.cpp:131-139](), [StandAlone/StandAlone.cpp:343-349]()

## Multi-threading Support

The command-line interface supports multi-threaded compilation with the `-t` option, which distributes shader compilation tasks across multiple worker threads. This can significantly improve performance when compiling multiple shaders.

```mermaid
graph TD
    subgraph "Multi-Threaded Compilation"
        Main["Main Thread"]
        WorkItems["Work Items Collection"]
        Thread1["Worker Thread 1"]
        Thread2["Worker Thread 2"]
        ThreadN["Worker Thread N"]
        Results["Compilation Results"]
    end
    
    Main --> WorkItems
    WorkItems --> Thread1
    WorkItems --> Thread2
    WorkItems --> ThreadN
    Thread1 --> Results
    Thread2 --> Results
    ThreadN --> Results
    Results --> Main
```

Sources: [StandAlone/StandAlone.cpp:157-163](), [StandAlone/StandAlone.cpp:2030-2200](), [Test/runtests:84-92]()

## Preprocessor Control

The command-line interface provides extensive control over the preprocessor behavior:

1. Adding include directories (`-I`)
2. Defining macros (`-D`)
3. Undefining macros (`-U`)
4. Adding preamble text (`-P`)
5. Outputting preprocessed source (`-E`)

Example:
```
glslangValidator -DVALUE=100 -UIN_SHADER --preamble-text "#define TEST" -I./include shader.frag
```

Sources: [StandAlone/StandAlone.cpp:661-663](), [StandAlone/StandAlone.cpp:749-755](), [Test/runtests:210-220]()

## Integration with Build Systems

The command-line interface is designed for easy integration with build systems. It supports:

1. Dependency file generation (`--depfile`) for build systems like make, ninja, etc.
2. Standard error output for error reporting
3. Predictable exit codes
4. Batch processing of multiple files

Example in a Makefile:
```
%.spv: %.frag
	glslangValidator -V $< -o $@ --depfile $@.d
```

Sources: [StandAlone/StandAlone.cpp:899-902](), [Test/runtests:201-205]()

## Conclusion

The command-line interface in glslang provides a comprehensive set of options for validating, preprocessing, compiling, and linking GLSL and HLSL shaders. It serves as a critical frontend to the glslang compiler infrastructure, making it accessible for manual use, build system integration, and automated testing.

For more advanced programmatic access to the glslang compiler, see the [C/C++ Interface](#6.2) documentation.

---

# Page: C/C++ Interface

# C/C++ Interface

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



This page documents the C and C++ programming interfaces for integrating glslang into applications. These interfaces allow applications to compile GLSL (OpenGL Shading Language) and HLSL (High-Level Shading Language) source code into SPIR-V for use with graphics APIs like Vulkan and OpenGL.

For command-line usage information, see [Command-Line Interface](#6.1).

## Interface Overview

glslang provides two primary interfaces:

1. **C++ Interface** - The native interface offering full functionality and direct access to all features
2. **C Interface** - A C-compatible wrapper around the C++ interface for use with non-C++ applications

Both interfaces support the same core functionality:
- Shader compilation (GLSL/HLSL to Intermediate Representation)
- Program linking (combining multiple shader stages)
- SPIR-V code generation
- Optimization and validation

```mermaid
flowchart TD
    subgraph "Application"
        CApp["C Application"]
        CPPApp["C++ Application"]
    end
    
    subgraph "Interface Layer"
        CAPI["C API<br>(glslang_c_interface.h)"]
        CPPAPI["C++ API<br>(ShaderLang.h)"]
    end
    
    subgraph "glslang Core"
        Compiler["Compiler<br>(Parsing, Analysis)"]
        IR["Intermediate<br>Representation"]
        SPIRVGen["SPIR-V Generation"]
    end
    
    CApp --> CAPI
    CPPApp --> CPPAPI
    CAPI --> CPPAPI
    CPPAPI --> Compiler
    Compiler --> IR
    IR --> SPIRVGen
```

Sources: [glslang/Include/glslang_c_interface.h](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h), [glslang/Public/ShaderLang.h](https://github.com/KhronosGroup/glslang/blob/main/glslang/Public/ShaderLang.h)

## Initialization and Cleanup

Both interfaces require process-wide initialization before use and cleanup after completion.

### C++ Interface

```cpp
// Initialize glslang
bool success = glslang::InitializeProcess();

// Use glslang...

// Clean up when finished
glslang::FinalizeProcess();
```

### C Interface

```c
// Initialize glslang
int success = glslang_initialize_process();

// Use glslang...

// Clean up when finished
glslang_finalize_process();
```

Sources: [glslang/Public/ShaderLang.h:424-427](https://github.com/KhronosGroup/glslang/blob/main/glslang/Public/ShaderLang.h#L424-L427), [glslang/Include/glslang_c_interface.h:250-251](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h#L250-L251)

## Compilation Workflow

The overall compilation workflow is similar for both interfaces:

```mermaid
flowchart TD
    Init["Initialize Process"] --> Create["Create Shader Object"]
    Create --> SetOptions["Set Shader Options"]
    SetOptions --> Preprocess["Preprocess Shader Source"]
    Preprocess --> Parse["Parse Shader"]
    Parse -- "Single Shader" --> GenSpv["Generate SPIR-V"]
    Parse -- "Multiple Shaders" --> CreateProg["Create Program"]
    CreateProg --> LinkProg["Link Program"]
    LinkProg --> GenSpvProg["Generate Program SPIR-V"]
    GenSpv --> OptSpv["Optimize SPIR-V (Optional)"]
    GenSpvProg --> OptSpv
    OptSpv --> Cleanup["Finalize Process"]
```

Sources: [glslang/CInterface/glslang_c_interface.cpp](https://github.com/KhronosGroup/glslang/blob/main/glslang/CInterface/glslang_c_interface.cpp), [SPIRV/GlslangToSpv.h](https://github.com/KhronosGroup/glslang/blob/main/SPIRV/GlslangToSpv.h)

## C++ Interface

The C++ interface is defined in `ShaderLang.h` and provides two styles:
1. **Opaque Handle-Based Interface** (older style)
2. **Deferred-Lowering Interface** (newer style, recommended)

### Core Classes

The primary classes used in the deferred-lowering interface are:

| Class | Purpose |
|-------|---------|
| `TShader` | Represents a single shader stage (vertex, fragment, etc.) |
| `TProgram` | Represents a linked program containing multiple shader stages |
| `TIntermediate` | Intermediate representation of a compiled shader |

### TShader - Shader Compilation

The `TShader` class handles compilation of individual shader stages:

```cpp
// Create shader for a specific stage
glslang::TShader shader(EShLangVertex);

// Set shader source
const char* shaderSource = "...";
shader.setStrings(&shaderSource, 1);

// Configure environment and target
shader.setEnvInput(glslang::EShSourceGlsl, EShLangVertex, 
                   glslang::EShClientVulkan, 100);
shader.setEnvClient(glslang::EShClientVulkan, glslang::EShTargetVulkan_1_0);
shader.setEnvTarget(glslang::EShTargetSpv, glslang::EShTargetSpv_1_0);

// Set options
int messages = EShMsgSpvRules | EShMsgVulkanRules;
shader.setAutoMapBindings(true);

// Parse shader
const TBuiltInResource* resources = GetDefaultResources();
bool success = shader.parse(resources, 100, false, messages);
```

### TProgram - Program Linking

The `TProgram` class links multiple shader stages together:

```cpp
// Create program
glslang::TProgram program;

// Add shaders
program.addShader(&vertexShader);
program.addShader(&fragmentShader);

// Link program
bool linkSuccess = program.link(EShMsgDefault);

// Get intermediate results if needed
const glslang::TIntermediate* vertIntermediate = 
    program.getIntermediate(EShLangVertex);
```

### SPIR-V Generation

Generate SPIR-V from either a shader or program intermediate:

```cpp
// Generate SPIR-V from program intermediate
std::vector<unsigned int> spirv;
glslang::GlslangToSpv(*program.getIntermediate(EShLangVertex), spirv);

// Or with options
glslang::SpvOptions options;
options.generateDebugInfo = true;
options.optimize = true;
glslang::GlslangToSpv(*program.getIntermediate(EShLangVertex), spirv, &options);
```

Sources: [glslang/Public/ShaderLang.h:466-517](https://github.com/KhronosGroup/glslang/blob/main/glslang/Public/ShaderLang.h#L466-L517), [SPIRV/GlslangToSpv.h:62-65](https://github.com/KhronosGroup/glslang/blob/main/SPIRV/GlslangToSpv.h#L62-L65)

## C Interface

The C interface provides C-compatible functions for all operations available in the C++ interface.

### Shader Compilation

```c
// Create input configuration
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
input.resource = GetDefaultResources();

// Create shader
glslang_shader_t* shader = glslang_shader_create(&input);

// Set options
glslang_shader_set_options(shader, GLSLANG_SHADER_AUTO_MAP_BINDINGS);

// Preprocess and parse
bool success = glslang_shader_preprocess(shader, &input);
success = success && glslang_shader_parse(shader, &input);

// Get information
const char* infoLog = glslang_shader_get_info_log(shader);
```

### Program Linking

```c
// Create program
glslang_program_t* program = glslang_program_create();

// Add shaders
glslang_program_add_shader(program, vertexShader);
glslang_program_add_shader(program, fragmentShader);

// Link program
bool linkSuccess = glslang_program_link(program, GLSLANG_MSG_DEFAULT);

// Get information
const char* infoLog = glslang_program_get_info_log(program);
```

### SPIR-V Generation

```c
// Configure SPIR-V options
glslang_spv_options_t options = {0};
options.generate_debug_info = true;
options.validate = true;

// Generate SPIR-V for a specific stage
glslang_program_SPIRV_generate_with_options(program, GLSLANG_STAGE_VERTEX, &options);

// Get the generated SPIR-V
size_t spirvSize = 0;
const unsigned int* spirvData = glslang_program_SPIRV_get(program, &spirvSize);
```

### Resource Management

```c
// Clean up
glslang_shader_delete(shader);
glslang_program_delete(program);
```

Sources: [glslang/Include/glslang_c_interface.h:210-242](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h#L210-L242), [glslang/CInterface/glslang_c_interface.cpp:63-74](https://github.com/KhronosGroup/glslang/blob/main/glslang/CInterface/glslang_c_interface.cpp#L63-L74)

## Resource Limits Configuration

Both interfaces allow configuration of resource limits through the `TBuiltInResource` structure (C++) or `glslang_resource_t` structure (C).

```cpp
// Default resource limits
const TBuiltInResource DefaultTBuiltInResource = {
    /* .maxLights = */ 32,
    /* .maxClipPlanes = */ 6,
    /* .maxTextureUnits = */ 32,
    // ... many more configuration options
};
```

These limits define the maximum resources allowed in the compiled shaders, matching the capabilities of the target hardware.

Sources: [glslang/Public/ResourceLimits.h](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/ResourceLimits.h), [glslang/Include/glslang_c_interface.h:69-180](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h#L69-L180)

## Input/Output Mapping

glslang provides functionality to map shader variables to specific bindings and locations:

```mermaid
flowchart LR
    subgraph "Application"
        Map["IO Mapper"]
    end
    
    subgraph "glslang"
        Shader["TShader/glslang_shader_t"]
        Program["TProgram/glslang_program_t"]
        IOMapper["IO Mapper<br>(iomapper.cpp)"]
    end
    
    Map -->|"Set Bindings"| Shader
    Shader -->|"Update Variables"| IOMapper
    Program -->|"Map Variables"| IOMapper
```

### C++ Interface IO Mapping

```cpp
// Set binding manually
shader.setShiftBinding(glslang::EResUbo, uboBase);
shader.setShiftBindingForSet(glslang::EResSsbo, ssboBase, set);

// Automatic binding/location mapping
shader.setAutoMapBindings(true);
shader.setAutoMapLocations(true);
```

### C Interface IO Mapping

```c
// Set binding manually
glslang_shader_shift_binding(shader, GLSLANG_RESOURCE_UBO, uboBase);
glslang_shader_shift_binding_for_set(shader, GLSLANG_RESOURCE_SSBO, ssboBase, set);

// Automatic binding/location mapping
glslang_shader_set_options(shader, GLSLANG_SHADER_AUTO_MAP_BINDINGS | 
                                  GLSLANG_SHADER_AUTO_MAP_LOCATIONS);
```

Sources: [glslang/MachineIndependent/iomapper.h:52-151](https://github.com/KhronosGroup/glslang/blob/main/glslang/MachineIndependent/iomapper.h#L52-L151), [glslang/MachineIndependent/iomapper.cpp](https://github.com/KhronosGroup/glslang/blob/main/glslang/MachineIndependent/iomapper.cpp)

## SPIR-V Tools Integration

glslang integrates with SPIRV-Tools for additional SPIR-V functionality:

```mermaid
flowchart TD
    subgraph "glslang"
        GL2SPV["GlslangToSpv<br>(SPIRV/GlslangToSpv.h)"]
    end
    
    subgraph "SPIRV-Tools Integration"
        SpvTools["SpvTools<br>(SPIRV/SpvTools.cpp)"]
        Disassembler["Disassembler"]
        Validator["Validator"]
        Optimizer["Optimizer"]
    end
    
    GL2SPV --> SpvTools
    SpvTools --> Disassembler
    SpvTools --> Validator
    SpvTools --> Optimizer
```

### Available Tools

- **Disassembler**: Convert SPIR-V binary to human-readable assembly
- **Validator**: Validate generated SPIR-V for correctness
- **Optimizer**: Apply optimizations to SPIR-V code

### Usage Examples

```cpp
// C++ interface SPIR-V tools
std::vector<unsigned int> spirv;
glslang::GlslangToSpv(*intermediate, spirv);

// Validate
glslang::SpirvToolsValidate(*intermediate, spirv, &logger, false);

// Optimize
glslang::SpvOptions options;
options.optimizeSize = true;
glslang::SpirvToolsTransform(*intermediate, spirv, &logger, &options);

// Disassemble
std::ostringstream os;
glslang::SpirvToolsDisassemble(os, spirv);
```

Sources: [SPIRV/SpvTools.h:62-89](https://github.com/KhronosGroup/glslang/blob/main/SPIRV/SpvTools.h#L62-L89), [SPIRV/SpvTools.cpp:126-244](https://github.com/KhronosGroup/glslang/blob/main/SPIRV/SpvTools.cpp#L126-L244)

## Include Handling

Both interfaces provide mechanisms for handling `#include` directives:

### C++ Interface Include Handling

```cpp
// Custom includer class
class MyIncluder : public glslang::TShader::Includer {
public:
    // Handle #include "path"
    virtual IncludeResult* includeLocal(const char* headerName,
                                      const char* includerName,
                                      size_t inclusionDepth) override
    {
        // Load file content
        std::string content = LoadFile(headerName);
        return new IncludeResult(headerName, content.c_str(), 
                               content.size(), nullptr);
    }
    
    // Handle clean-up
    virtual void releaseInclude(IncludeResult* result) override
    {
        delete result;
    }
};

// Usage
MyIncluder includer;
bool success = shader.parse(resources, 100, false, messages, &includer);
```

### C Interface Include Handling

```c
// Callback functions
glsl_include_result_t* include_local(void* ctx, const char* header,
                                   const char* includer, size_t depth)
{
    // Load file content
    char* content = LoadFile(header);
    size_t length = strlen(content);
    
    // Create result
    glsl_include_result_t* result = malloc(sizeof(glsl_include_result_t));
    result->header_name = strdup(header);
    result->header_data = content;
    result->header_length = length;
    
    return result;
}

void free_include_result(void* ctx, glsl_include_result_t* result)
{
    free((void*)result->header_name);
    free((void*)result->header_data);
    free(result);
}

// Set up callbacks
input.callbacks.include_local = include_local;
input.callbacks.free_include_result = free_include_result;
input.callbacks_ctx = myContext;
```

Sources: [glslang/Public/ShaderLang.h:584-616](https://github.com/KhronosGroup/glslang/blob/main/glslang/Public/ShaderLang.h#L584-L616), [glslang/Include/glslang_c_interface.h:182-209](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h#L182-L209), [glslang/CInterface/glslang_c_interface.cpp:86-142](https://github.com/KhronosGroup/glslang/blob/main/glslang/CInterface/glslang_c_interface.cpp#L86-L142)

## Common Usage Patterns

The following diagrams illustrate common usage patterns:

### Basic GLSL to SPIR-V Compilation

```mermaid
sequenceDiagram
    participant App as Application
    participant API as glslang API
    participant Compiler as Shader Compiler
    participant SPIRV as SPIR-V Generator

    App->>API: InitializeProcess()
    App->>API: Create Shader(EShLangVertex)
    App->>API: Set Shader Source
    App->>API: Configure Environment (Vulkan, SPIR-V)
    App->>API: Parse Shader
    API->>Compiler: Preprocess, Parse, Analyze
    Compiler-->>API: Compilation Success/Failure
    App->>API: Generate SPIR-V
    API->>SPIRV: Convert to SPIR-V
    SPIRV-->>API: SPIR-V Binary
    API-->>App: SPIR-V Data
    App->>API: FinalizeProcess()
```

### Multi-Stage Program Compilation

```mermaid
sequenceDiagram
    participant App as Application
    participant API as glslang API
    participant Compiler as Shader Compiler
    participant Linker as Program Linker
    participant SPIRV as SPIR-V Generator

    App->>API: InitializeProcess()
    App->>API: Create VertexShader(EShLangVertex)
    App->>API: Create FragmentShader(EShLangFragment)
    App->>API: Parse VertexShader
    App->>API: Parse FragmentShader
    App->>API: Create Program
    App->>API: Add VertexShader to Program
    App->>API: Add FragmentShader to Program
    App->>API: Link Program
    API->>Linker: Validate compatibility & link
    Linker-->>API: Link Success/Failure
    App->>API: Generate Vertex SPIR-V
    API->>SPIRV: Convert Vertex to SPIR-V
    SPIRV-->>API: Vertex SPIR-V Binary
    App->>API: Generate Fragment SPIR-V
    API->>SPIRV: Convert Fragment to SPIR-V
    SPIRV-->>API: Fragment SPIR-V Binary
    API-->>App: SPIR-V Data for both stages
    App->>API: FinalizeProcess()
```

Sources: [glslang/Public/ShaderLang.h:450-568](https://github.com/KhronosGroup/glslang/blob/main/glslang/Public/ShaderLang.h#L450-L568), [glslang/Include/glslang_c_interface.h:253-356](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h#L253-L356)

## Version and Environment Configuration

Both interfaces offer detailed configuration for the source language, client environment, and target environment:

```cpp
// C++ Interface
shader.setEnvInput(glslang::EShSourceGlsl, EShLangVertex, 
                  glslang::EShClientVulkan, 100);
shader.setEnvClient(glslang::EShClientVulkan, glslang::EShTargetVulkan_1_2);
shader.setEnvTarget(glslang::EShTargetSpv, glslang::EShTargetSpv_1_5);
```

```c
// C Interface
input.language = GLSLANG_SOURCE_GLSL;
input.stage = GLSLANG_STAGE_VERTEX;
input.client = GLSLANG_CLIENT_VULKAN;
input.client_version = GLSLANG_TARGET_VULKAN_1_2;
input.target_language = GLSLANG_TARGET_SPV;
input.target_language_version = GLSLANG_TARGET_SPV_1_5;
```

Sources: [glslang/Public/ShaderLang.h:520-567](https://github.com/KhronosGroup/glslang/blob/main/glslang/Public/ShaderLang.h#L520-L567), [glslang/Include/glslang_c_interface.h:211-226](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h#L211-L226)

## Error Handling

Both interfaces provide methods to retrieve error and warning messages:

### C++ Interface

```cpp
// After parse/link operations
if (!shader.parse(...)) {
    // Get shader info log with errors
    std::string log = shader.getInfoLog();
    std::string debugLog = shader.getInfoDebugLog();
}

if (!program.link(...)) {
    // Get program info log with errors
    std::string log = program.getInfoLog();
    std::string debugLog = program.getInfoDebugLog();
}
```

### C Interface

```c
if (!glslang_shader_parse(shader, &input)) {
    // Get shader info log with errors
    const char* log = glslang_shader_get_info_log(shader);
    const char* debugLog = glslang_shader_get_info_debug_log(shader);
}

if (!glslang_program_link(program, messages)) {
    // Get program info log with errors
    const char* log = glslang_program_get_info_log(program);
    const char* debugLog = glslang_program_get_info_debug_log(program);
}
```

Sources: [glslang/Public/ShaderLang.h](https://github.com/KhronosGroup/glslang/blob/main/glslang/Public/ShaderLang.h), [glslang/Include/glslang_c_interface.h:285-294](https://github.com/KhronosGroup/glslang/blob/main/glslang/Include/glslang_c_interface.h#L285-L294)

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android.mk](Android.mk)
- [BUILD.gn](BUILD.gn)
- [CMakeLists.txt](CMakeLists.txt)
- [External/CMakeLists.txt](External/CMakeLists.txt)
- [SPIRV/CMakeLists.txt](SPIRV/CMakeLists.txt)
- [StandAlone/CMakeLists.txt](StandAlone/CMakeLists.txt)
- [glslang/CMakeLists.txt](glslang/CMakeLists.txt)
- [glslang/OSDependent/Unix/CMakeLists.txt](glslang/OSDependent/Unix/CMakeLists.txt)
- [glslang/OSDependent/Web/CMakeLists.txt](glslang/OSDependent/Web/CMakeLists.txt)
- [glslang/OSDependent/Windows/CMakeLists.txt](glslang/OSDependent/Windows/CMakeLists.txt)
- [gtests/CMakeLists.txt](gtests/CMakeLists.txt)
- [ndk_test/Android.mk](ndk_test/Android.mk)

</details>



The glslang build system provides infrastructure for compiling the glslang shader compiler library and associated tools. This page describes the build configuration options, supported platforms, and build systems available for compiling glslang from source code. For information about using the compiled binaries, see [Command-Line Interface](#6.1) and [C/C++ Interface](#6.2).

## Overview

The glslang project uses multiple build systems to support different platforms and integration scenarios:

1. **CMake (primary)**: Main build system supporting all platforms (Windows, Linux, macOS)
2. **GN**: Used for integration with Chromium and Fuchsia projects
3. **Android.mk**: Used for building on Android or integrating with Android NDK

The build system allows configuration of various features like HLSL support, SPIR-V optimization, and library type selection (static vs. shared).

```mermaid
flowchart TD
    subgraph "Build Systems"
        CMake["CMake<br>CMakeLists.txt"]
        GN["GN<br>BUILD.gn"]
        Android["Android<br>Android.mk"]
    end

    subgraph "Core Components"
        glslang["glslang library"]
        SPIRV["SPIRV library"]
        SPVRemapper["SPV Remapper library"]
        ResourceLimits["Default Resource Limits"]
    end

    subgraph "Executables"
        Validator["glslangValidator<br>(command-line tool)"]
        SpirvRemap["spirv-remap<br>(command-line tool)"]
    end

    CMake --> CoreDeps
    GN --> CoreDeps
    Android --> CoreDeps

    subgraph "Dependencies"
        CoreDeps["SPIRV-Tools (optional)<br>googletest (for tests)"]
    end

    CoreDeps --> glslang
    CoreDeps --> SPIRV

    glslang --> Validator
    SPIRV --> Validator
    ResourceLimits --> Validator
    
    SPIRV --> SpirvRemap
    SPVRemapper --> SpirvRemap
```

Sources: [CMakeLists.txt:33-401](), [BUILD.gn:33-354](), [Android.mk:33-146]()

## CMake Build System

CMake is the primary build system for glslang. It supports all major platforms and provides the most configuration options.

### Project Structure

The build system is organized hierarchically with a main CMakeLists.txt in the root directory and additional CMakeLists.txt files in subdirectories:

```mermaid
graph TD
    Root["Root CMakeLists.txt"] --> External["External/CMakeLists.txt"]
    Root --> SPIRV["SPIRV/CMakeLists.txt"]
    Root --> glslang["glslang/CMakeLists.txt"]
    Root --> StandAlone["StandAlone/CMakeLists.txt"]
    Root --> gtests["gtests/CMakeLists.txt"]
    
    glslang --> OSWin["glslang/OSDependent/Windows/CMakeLists.txt"]
    glslang --> OSUnix["glslang/OSDependent/Unix/CMakeLists.txt"]
    glslang --> OSWeb["glslang/OSDependent/Web/CMakeLists.txt"]
```

Sources: [CMakeLists.txt:277-323](), [glslang/CMakeLists.txt:33-278](), [SPIRV/CMakeLists.txt:33-136](), [StandAlone/CMakeLists.txt:33-123](), [gtests/CMakeLists.txt:33-114]()

### Key Build Targets

The CMake build system generates several library and executable targets:

| Target | Type | Description | Source |
|--------|------|-------------|--------|
| `glslang` | Library | Core glslang functionality | [glslang/CMakeLists.txt:169-190]() |
| `SPIRV` | Library | SPIR-V generation functionality | [SPIRV/CMakeLists.txt:84-120]() |
| `SPVRemapper` | Library | SPIR-V remapping functionality | [SPIRV/CMakeLists.txt:97-104]() |
| `glslang-default-resource-limits` | Library | Default resource limits | [glslang/CMakeLists.txt:219-230]() |
| `glslang-standalone` | Executable | Command-line compiler (also known as glslangValidator) | [StandAlone/CMakeLists.txt:50-76]() |
| `spirv-remap` | Executable | SPIR-V remapping tool | [StandAlone/CMakeLists.txt:79-85]() |

Sources: [CMakeLists.txt:315-318]()

### Build Configuration Options

The CMake build system provides various options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | OFF | Build shared libraries instead of static libraries |
| `BUILD_EXTERNAL` | ON | Build external dependencies in /External directory |
| `ENABLE_HLSL` | ON | Enable HLSL input support |
| `ENABLE_SPIRV` | ON | Enable SPIR-V output support |
| `ENABLE_OPT` | ON | Enable SPIR-V optimization (requires SPIRV-Tools) |
| `ENABLE_SPVREMAPPER` | ON | Enable building of SPVRemapper |
| `ENABLE_GLSLANG_BINARIES` | ON | Build glslang and spirv-remap executables |
| `GLSLANG_TESTS` | ON | Enable testing |
| `ENABLE_RTTI` | Platform-dependent | Enable run-time type information |
| `ENABLE_EXCEPTIONS` | Platform-dependent | Enable C++ exceptions |
| `ENABLE_PCH` | ON | Enable precompiled headers |
| `GLSLANG_ENABLE_INSTALL` | ON (OFF when included as subdirectory) | Enable installation of libraries and tools |

Sources: [CMakeLists.txt:48-124]()

### Building with CMake

Here's the typical workflow for building glslang with CMake:

1. Configure the build with CMake
2. Build the project
3. Install (optional)

```bash
# Configure
cmake -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr/local

# Build
cmake --build build --config Release

# Install (optional)
cmake --install build
```

The build system automatically handles platform-specific configurations. For Windows, it adds appropriate debug postfixes, and for both Windows and Unix, it sets the necessary OS include definitions.

Sources: [CMakeLists.txt:133-140](), [CMakeLists.txt:210-214]()

## Alternative Build Systems

### GN Build System

The GN build system is used primarily for integration with Chromium and Fuchsia projects. It defines targets equivalent to those in the CMake build system.

Key features:
- Configuration through `BUILD.gn` 
- Compiler flag management for Chromium/Fuchsia compatibility
- Same component structure as CMake

The GN build system organizes targets in a similar manner to CMake but with GN-specific syntax and configuration.

Sources: [BUILD.gn:33-354]()

### Android Build System

The Android.mk build files enable integration with the Android NDK build system. This allows glslang to be built as part of an Android application project.

Key features:
- Android-specific configuration
- Streamlined component build for Android environments
- Support for cross-compilation targeting Android devices

Sources: [Android.mk:33-146](), [ndk_test/Android.mk:33-46]()

## Build System Architecture

The build system implements a modular architecture that allows components to be built independently or together. Below is a diagram showing the dependencies between the main targets:

```mermaid
graph TD
    subgraph "Core Libraries"
        glslang["glslang<br>Core library"]
        SPIRV["SPIRV<br>SPIR-V generation"]
        SPVRemapper["SPVRemapper<br>SPIR-V remapping"]
        ResourceLimits["glslang-default-resource-limits<br>Default limits"]
    end
    
    subgraph "OS-Dependent Components"
        OSDepWin["OSDependent (Windows)<br>Windows implementation"]
        OSDepUnix["OSDependent (Unix)<br>Unix implementation"]
        OSDepWeb["Web<br>Emscripten support"]
    end
    
    subgraph "Tools"
        Validator["glslangValidator<br>Command-line tool"]
        SpirvRemap["spirv-remap<br>SPIR-V remapping tool"]
    end
    
    subgraph "External Dependencies"
        SPIRVTools["SPIRV-Tools-opt<br>Optimization library"]
        GMock["Google Mock/Test<br>Testing framework"]
    end
    
    glslang --> OSDepWin
    glslang --> OSDepUnix
    glslang --> OSDepWeb
    
    SPIRV --> glslang
    SPIRV -.-> SPIRVTools
    
    Validator --> glslang
    Validator --> SPIRV
    Validator --> ResourceLimits
    
    SpirvRemap --> SPVRemapper
    SpirvRemap --> glslang
    
    Tests --> GMock
    Tests --> glslang
    Tests --> SPIRV
    
    subgraph "Testing"
        Tests["glslangtests<br>Test suite"]
    end
```

Sources: [CMakeLists.txt:277-323](), [glslang/CMakeLists.txt:169-190](), [SPIRV/CMakeLists.txt:113-120](), [StandAlone/CMakeLists.txt:60-85](), [gtests/CMakeLists.txt:68-99]()

## Platform-Specific Configurations

The build system applies different configurations based on the target platform:

### Windows Configuration

For Windows builds:
- Adds debug postfix ("d") to debug builds
- Sets Windows-specific defines (GLSLANG_OSINCLUDE_WIN32)
- Uses MSVC-specific compiler flags when applicable
- Provides special handling for MinGW builds

Sources: [CMakeLists.txt:133-135](), [CMakeLists.txt:177-187](), [glslang/OSDependent/Windows/CMakeLists.txt:33-63]()

### Unix Configuration

For Unix/Linux builds:
- Sets Unix-specific defines (GLSLANG_OSINCLUDE_UNIX)
- Configures GCC/Clang compiler flags
- Links against pthread when needed

Sources: [CMakeLists.txt:136-137](), [CMakeLists.txt:142-160](), [glslang/OSDependent/Unix/CMakeLists.txt:33-49]()

### Android/iOS Configuration

For mobile platforms:
- Disables building of binaries (only builds libraries)
- Disables tests by default
- Has specialized configurations for cross-compilation

Sources: [CMakeLists.txt:67-78]()

### Emscripten Configuration

For WebAssembly/JavaScript builds:
- Adds special optimization flags
- Configures for single-file or multi-file output
- Sets up environment (Node.js or web browser)

Sources: [CMakeLists.txt:98-109](), [glslang/OSDependent/Web/CMakeLists.txt:33-75]()

## Advanced Configuration

### Custom Resource Limits

The build system provides a `glslang-default-resource-limits` library that can be replaced with custom implementations:

Sources: [glslang/CMakeLists.txt:209-230]()

### SPIRV-Tools Integration

When `ENABLE_OPT` is enabled, the build system incorporates the SPIRV-Tools library for optimization:

1. Tries to find external SPIRV-Tools if `ALLOW_EXTERNAL_SPIRV_TOOLS` is enabled
2. Otherwise, uses the version in the External directory if available
3. Disables optimization if SPIRV-Tools is not available

Sources: [CMakeLists.txt:282-310]()

### Testing Infrastructure

The build system configures testing when `GLSLANG_TESTS` is enabled:

1. Builds the glslangtests executable using Google Test
2. Sets up CTest test cases
3. Configures test paths and environment

Sources: [CMakeLists.txt:320-355](), [gtests/CMakeLists.txt:33-114](), [External/CMakeLists.txt:37-69]()

## Installation

When `GLSLANG_ENABLE_INSTALL` is enabled, the build system configures installation of libraries, executables, and headers:

1. Installs libraries with correct version information
2. Installs executables (if enabled)
3. Installs public headers
4. Generates and installs CMake configuration files for find_package compatibility

This allows glslang to be easily consumed by other CMake projects.

Sources: [CMakeLists.txt:357-401](), [glslang/CMakeLists.txt:252-277](), [SPIRV/CMakeLists.txt:127-135](), [StandAlone/CMakeLists.txt:105-122]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [External/CMakeLists.txt](External/CMakeLists.txt)
- [SPIRV/CMakeLists.txt](SPIRV/CMakeLists.txt)
- [StandAlone/CMakeLists.txt](StandAlone/CMakeLists.txt)
- [glslang/CMakeLists.txt](glslang/CMakeLists.txt)
- [glslang/OSDependent/Unix/CMakeLists.txt](glslang/OSDependent/Unix/CMakeLists.txt)
- [glslang/OSDependent/Windows/CMakeLists.txt](glslang/OSDependent/Windows/CMakeLists.txt)
- [gtests/CMakeLists.txt](gtests/CMakeLists.txt)

</details>



This document describes the CMake-based build system for glslang, including build options, dependencies, platform considerations, and typical usage scenarios. For information about alternative build systems such as GN or Bazel, see [Other Build Systems](#7.2).

## Overview

The glslang project uses CMake as its primary build system. CMake provides a cross-platform way to generate native build files (Makefiles, Visual Studio solutions, Xcode projects, etc.) from a common configuration. The minimum required CMake version is 3.22.1.

```mermaid
flowchart TD
    CMake["CMake Configuration<br>CMakeLists.txt"] --> Build["Build System Generation"]
    Build --> |Windows| VS["Visual Studio Solution"]
    Build --> |Linux/macOS| Make["Makefiles"]
    Build --> |macOS| Xcode["Xcode Project"]
    Build --> |Other| Ninja["Ninja"]
    
    VS --> |build| Binaries["Libraries and Executables"]
    Make --> |build| Binaries
    Xcode --> |build| Binaries
    Ninja --> |build| Binaries
```

Sources: [CMakeLists.txt:33-34]()

## Prerequisites

To build glslang using CMake, you need:

1. CMake 3.22.1 or newer
2. A C++17 compliant compiler (specified in the root CMakeLists.txt)
3. Python 3 (required for certain build steps)

If you want to enable the optimizer, you also need SPIRV-Tools, which can be either built as part of the glslang build or found as an external dependency.

Sources: [CMakeLists.txt:33-34](), [CMakeLists.txt:210-213](), [StandAlone/CMakeLists.txt:34]()

## Basic Build Configuration

Here's the typical workflow to build glslang using CMake:

```
mkdir build
cd build
cmake ..
cmake --build .
```

By default, this will build in Debug mode. For a Release build:

```
cmake -DCMAKE_BUILD_TYPE=Release ..
cmake --build .
```

Sources: [CMakeLists.txt:58-65]()

## Build Directory Structure

```mermaid
graph TD
    subgraph "Build Directory"
        direction TB
        bin["bin/<br>Executables"]
        lib["lib/<br>Libraries"]
        include["include/<br>Generated headers"]
        CMakeFiles["CMakeFiles/<br>CMake internals"]
        TestResults["localResults/<br>Test outputs"]
    end
    
    subgraph "Executables"
        glslang["glslang<br>glslangValidator"]
        spirv-remap["spirv-remap"]
        tests["glslangtests"]
    end
    
    subgraph "Libraries"
        libglslang["libglslang"]
        libSPIRV["libSPIRV"]
        libSPVRemapper["libSPVRemapper"]
    end
    
    bin --> glslang
    bin --> spirv-remap
    bin --> tests
    lib --> libglslang
    lib --> libSPIRV
    lib --> libSPVRemapper
```

Sources: [CMakeLists.txt:331-339]()

## Build Options

glslang's CMake configuration provides several options to customize the build. These options can be set using `-D` when invoking CMake:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | OFF | Build shared libraries instead of static |
| `BUILD_EXTERNAL` | ON | Build external dependencies in /External |
| `BUILD_WERROR` | OFF | Enable warnings as errors |
| `ENABLE_GLSLANG_BINARIES` | ON | Build glslang and spirv-remap executables |
| `ENABLE_GLSLANG_JS` | OFF | Build glslang.js when using Emscripten |
| `ENABLE_HLSL` | ON | Enable HLSL input support |
| `ENABLE_SPIRV` | ON | Enable SPIR-V output support |
| `ENABLE_SPVREMAPPER` | ON | Enable building of SPVRemapper |
| `ENABLE_OPT` | ON (if SPIRV) | Enable SPIRV-Tools optimizer |
| `ENABLE_PCH` | ON | Enable Precompiled Headers |
| `ENABLE_RTTI` | OFF | Enable RTTI |
| `ENABLE_EXCEPTIONS` | OFF | Enable C++ Exceptions |
| `GLSLANG_TESTS` | ON | Enable testing |
| `GLSLANG_ENABLE_INSTALL` | ON | Enable installation |

Sources: [CMakeLists.txt:48-50](), [CMakeLists.txt:76-78](), [CMakeLists.txt:90](), [CMakeLists.txt:94](), [CMakeLists.txt:96-101](), [CMakeLists.txt:111-114](), [CMakeLists.txt:123]()

### Example Option Usage

```
# Build shared libraries
cmake -DBUILD_SHARED_LIBS=ON ..

# Disable HLSL support
cmake -DENABLE_HLSL=OFF ..

# Disable tests
cmake -DGLSLANG_TESTS=OFF ..
```

Sources: [CMakeLists.txt:48-50](), [CMakeLists.txt:111](), [CMakeLists.txt:90]()

## Component Configuration

The glslang repository is organized into several components, each with its own CMakeLists.txt:

```mermaid
graph TD
    Root["Root CMakeLists.txt"] --> External["External/<br>Third-party dependencies"]
    Root --> SPIRV["SPIRV/<br>SPIR-V generation"]
    Root --> Glslang["glslang/<br>Core compiler"]
    Root --> StandAlone["StandAlone/<br>Command-line tools"]
    Root --> GTests["gtests/<br>Test suite"]
    
    Glslang --> OSDWindows["OSDependent/Windows"]
    Glslang --> OSDUnix["OSDependent/Unix"]
    Glslang --> OSDWeb["OSDependent/Web"]
```

Sources: [CMakeLists.txt:277-280](), [CMakeLists.txt:313-318](), [CMakeLists.txt:321-323]()

### External Dependencies

If `BUILD_EXTERNAL` is enabled, the build system will compile dependencies like Google Test and SPIRV-Tools from source code in the `External` directory. For SPIRV-Tools, you can alternatively use an external installation by enabling `ALLOW_EXTERNAL_SPIRV_TOOLS`.

Sources: [CMakeLists.txt:277-280](), [CMakeLists.txt:282-300](), [External/CMakeLists.txt:37-76]()

### SPIRV Component

The SPIRV component is built if `ENABLE_SPIRV` is enabled. It includes the SPIR-V code generator and, optionally, the SPIR-V remapper if `ENABLE_SPVREMAPPER` is enabled.

Sources: [CMakeLists.txt:313-314](), [SPIRV/CMakeLists.txt:84-105]()

### Core glslang Component

The core glslang component includes the parser, intermediate representation, and platform-specific code. It automatically selects the appropriate OS-dependent implementation based on the target platform.

Sources: [CMakeLists.txt:315](), [glslang/CMakeLists.txt:34-45](), [glslang/CMakeLists.txt:170-180]()

### StandAlone Component

The StandAlone component builds the command-line tools: `glslang` (also accessible as `glslangValidator` for backward compatibility) and `spirv-remap`. These are built if `ENABLE_GLSLANG_BINARIES` is enabled.

Sources: [CMakeLists.txt:316-318](), [StandAlone/CMakeLists.txt:50-57](), [StandAlone/CMakeLists.txt:80-83](), [StandAlone/CMakeLists.txt:92-102]()

### Testing Component

The testing component is built if `GLSLANG_TESTS` is enabled. It includes Google Test-based unit tests and the test driver for running the glslang test suite.

Sources: [CMakeLists.txt:320-354](), [gtests/CMakeLists.txt:34-114]()

## Platform-Specific Configurations

The build system includes platform-specific configurations for different operating systems:

### Windows

On Windows:
- Adds the `GLSLANG_OSINCLUDE_WIN32` definition
- Sets debug postfix "d" for debug builds
- Uses Visual Studio-specific compiler options
- Creates symbolic links for backward compatibility

Sources: [CMakeLists.txt:133-135](), [CMakeLists.txt:177-187](), [StandAlone/CMakeLists.txt:92-102]()

### Unix/Linux

On Unix-like systems:
- Adds the `GLSLANG_OSINCLUDE_UNIX` definition
- Uses GCC/Clang specific compiler options
- Links against pthread

Sources: [CMakeLists.txt:136-137](), [CMakeLists.txt:142-160](), [glslang/CMakeLists.txt:200-204]()

### Android/iOS

For mobile platforms:
- Disables building of executables
- Disables tests
- Focuses on library builds only

Sources: [CMakeLists.txt:75-78]()

## Generated Files

The build process generates several files that are required during compilation:

1. Build info header (`build_info.h`) - contains version information extracted from CHANGES.md
2. GLSL intrinsic header (`glsl_intrinsic_header.h`) - generated from extension headers

Sources: [CMakeLists.txt:227-245](), [StandAlone/CMakeLists.txt:36-46]()

## Testing Configuration

When `GLSLANG_TESTS` is enabled, the build system sets up two types of tests:

1. **Unit Tests**: Google Test-based C++ tests in the `gtests` directory
2. **Integration Tests**: Shell script-based tests that run `glslangValidator` on shader test cases

The tests are executed using `ctest` or directly running the test binaries.

```
# Running all tests
ctest

# Running just the unit tests
./glslangtests

# Running the integration test suite
cd Test && ./runtests.sh
```

Sources: [CMakeLists.txt:321-354](), [gtests/CMakeLists.txt:68-111]()

## Installation

When `GLSLANG_ENABLE_INSTALL` is enabled, the build system sets up installation targets:

- Libraries (static or shared)
- Executables (if enabled)
- Headers
- CMake configuration files for downstream projects

The installation follows GNU filesystem layout conventions, installing libraries to `${CMAKE_INSTALL_LIBDIR}`, executables to `${CMAKE_INSTALL_BINDIR}`, and headers to `${CMAKE_INSTALL_INCLUDEDIR}/glslang/`.

Sources: [CMakeLists.txt:357-401](), [glslang/CMakeLists.txt:252-277](), [SPIRV/CMakeLists.txt:128-135]()

## Integration with Other Projects

glslang generates CMake config files that make it easy to use in other CMake projects:

```cmake
find_package(glslang REQUIRED)
target_link_libraries(your_target glslang::glslang glslang::SPIRV)
```

Sources: [CMakeLists.txt:358-400]()

## Troubleshooting Common Issues

### SPIRV-Tools Not Found

If you see an error about SPIRV-Tools not being found:

1. Run `update_glslang_sources.py` to fetch the dependencies
2. Set `ALLOW_EXTERNAL_SPIRV_TOOLS=ON` to use a locally installed version
3. Set `ENABLE_OPT=OFF` to disable the optimizer

Sources: [CMakeLists.txt:282-300]()

### Windows DLL Issues

When building shared libraries on Windows:
- DLLs are generated without a "lib" prefix
- Running tests with shared libraries requires CMake 3.27 or higher

Sources: [glslang/CMakeLists.txt:187-189](), [CMakeLists.txt:342-354](), [gtests/CMakeLists.txt:102-112]()

---

# Page: Other Build Systems

# Other Build Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android.mk](Android.mk)
- [BUILD.gn](BUILD.gn)
- [CMakeLists.txt](CMakeLists.txt)
- [External/CMakeLists.txt](External/CMakeLists.txt)
- [SPIRV/CMakeLists.txt](SPIRV/CMakeLists.txt)
- [StandAlone/CMakeLists.txt](StandAlone/CMakeLists.txt)
- [glslang/CMakeLists.txt](glslang/CMakeLists.txt)
- [glslang/OSDependent/Unix/CMakeLists.txt](glslang/OSDependent/Unix/CMakeLists.txt)
- [glslang/OSDependent/Web/CMakeLists.txt](glslang/OSDependent/Web/CMakeLists.txt)
- [glslang/OSDependent/Windows/CMakeLists.txt](glslang/OSDependent/Windows/CMakeLists.txt)
- [gtests/CMakeLists.txt](gtests/CMakeLists.txt)
- [ndk_test/Android.mk](ndk_test/Android.mk)

</details>



This page documents alternative build systems for glslang beyond the primary CMake build system. For information about the main CMake configuration and options, see [CMake Configuration](#7.1).

## Overview

While CMake is the primary build system for glslang, the project supports several alternative build systems to accommodate different platforms, integration scenarios, and developer preferences. These include:

- GN (Generate Ninja) build system
- Android build system (Android.mk)
- Web/Emscripten build support
- Platform-specific considerations for Windows, Unix, iOS, and more

The build systems generate similar artifacts but may have platform-specific optimizations or limitations.

```mermaid
flowchart TD
    subgraph "Build Systems"
        direction LR
        CMake["CMake<br>Primary build system"]
        GN["GN (Generate Ninja)<br>For integration with Chromium"]
        Android["Android.mk<br>For Android platforms"]
        Web["Emscripten<br>For WebAssembly"]
    end

    subgraph "Build Artifacts"
        direction TB
        glslang["libglslang<br>(Core library)"]
        SPIRV["libSPIRV<br>(SPIR-V generation)"]
        SPVRemapper["libSPVRemapper<br>(SPIR-V remapping)"]
        OSDependent["libOSDependent<br>(Platform abstraction)"]
        Validator["glslangValidator<br>(Command-line tool)"]
        SPIRVRemap["spirv-remap<br>(Command-line tool)"]
    end

    CMake --> glslang & SPIRV & SPVRemapper & OSDependent & Validator & SPIRVRemap
    GN --> glslang & SPIRV & SPVRemapper & OSDependent & Validator & SPIRVRemap
    Android --> glslang & SPIRV & OSDependent
    Web --> glslang
```

Sources: [CMakeLists.txt:1-401](), [BUILD.gn:1-354](), [Android.mk:1-147](), [glslang/OSDependent/Web/CMakeLists.txt:1-75]()

## GN Build System

The GN (Generate Ninja) build system is provided primarily for integration with Chromium and Fuchsia projects. It allows glslang to be built as part of larger projects that use the GN build system.

### Configuration

The GN build system is defined in `BUILD.gn` at the repository root. It generates build files that are consumed by the Ninja build tool.

```mermaid
flowchart TD
    subgraph "GN Build Components"
        direction TB
        Config["glslang_public<br>Common configuration"]
        BuildInfo["glslang_build_info<br>Version information"]
        ExtHeaders["glslang_extension_headers<br>GLSL extension headers"]
        
        LibSources["glslang_sources_common<br>Common source template"]
        
        LibTarget["glslang_lib_sources<br>Main library sources"]
        DefaultResourceLimits["glslang_default_resource_limits_sources<br>Default limits"]
        
        Tools["Executables:<br>glslang_validator<br>spirv-remap"]
    end

    LibSources --> LibTarget
    Config --> LibTarget
    BuildInfo --> LibTarget
    Config --> DefaultResourceLimits
    
    LibTarget & DefaultResourceLimits & BuildInfo & ExtHeaders --> Tools
```

Sources: [BUILD.gn:34-99](), [BUILD.gn:290-354]()

### Key Features

1. **Environment Adaptation**:
   - Special handling for Chromium and Fuchsia warning flags
   - Platform detection (Windows vs. Unix)

2. **Building Options**:
   - HLSL support can be enabled/disabled
   - SPIRV optimization support
   - Compiler-specific warning suppression

3. **Target Output**:
   - Core libraries (glslang, SPIRV, etc.)
   - Command-line tools

Sources: [BUILD.gn:100-289]()

## Android Build System

The Android build system uses the traditional Android.mk build files to compile glslang for Android platforms. This system integrates with the Android NDK build tools.

### Structure

```mermaid
flowchart TD
    subgraph "Android Build Targets"
        direction TB
        BuildInfo["build_info.h<br>Generation"]
        OSLib["OSDependent<br>Static Library"]
        MainLib["glslang<br>Static Library"]
        SpvLib["SPIRV<br>Static Library"]
    end
    
    BuildInfo --> MainLib
    OSLib --> MainLib
```

Sources: [Android.mk:36-146]()

### Key Components

1. **Build Information Generation**:
   - The build system generates `build_info.h` dynamically
   - Uses Python script to extract version information from `CHANGES.md`

2. **Library Configuration**:
   - Builds static libraries for core components
   - Sets Android-specific compiler flags
   - Enables HLSL by default

3. **NDK Test Integration**:
   - Sample NDK test application demonstrates integration

Sources: [Android.mk:36-53](), [Android.mk:58-146](), [ndk_test/Android.mk:1-46]()

## Web/Emscripten Support

glslang can be compiled to WebAssembly using the Emscripten toolchain, allowing it to run in browsers or Node.js environments.

### Configuration Options

Emscripten-specific options are defined in the CMake configuration:

- `ENABLE_GLSLANG_JS` - Enables building the JavaScript/WebAssembly version
- `ENABLE_EMSCRIPTEN_SINGLE_FILE` - Builds as a single file
- `ENABLE_EMSCRIPTEN_ENVIRONMENT_NODE` - Targets Node.js instead of web browsers

```mermaid
flowchart TD
    subgraph "Emscripten Build"
        direction TB
        EmConfig["Emscripten Configuration<br>CMake options"]
        JSBuild["glslang.js<br>WebAssembly build"]
        
        subgraph "Environment Options"
            WebTarget["Web & Worker<br>Default target"]
            NodeTarget["Node.js<br>Optional target"]
            SingleFile["Single File<br>Optional packaging"]
        end
    end
    
    EmConfig --> JSBuild
    JSBuild --> WebTarget
    JSBuild --> NodeTarget
    JSBuild --> SingleFile
```

Sources: [CMakeLists.txt:101-109](), [glslang/OSDependent/Web/CMakeLists.txt:34-75]()

### Build Settings

When building with Emscripten, several optimizations are applied:

- Aggressive size optimization (`-Os`)
- LLVM LTO (Link Time Optimization)
- Closure Compiler for JavaScript
- Module encapsulation
- Memory growth support

Sources: [glslang/OSDependent/Web/CMakeLists.txt:42-73]()

## Platform-Specific Considerations

Different platforms have specific build system adaptations in glslang:

### Windows Build Specifics

- Uses `.d` suffix for debug libraries
- Special handling for DLL exports using `GLSLANG_EXPORTING` definition
- MinGW static linking with `-static -static-libgcc -static-libstdc++`
- Different compiler flags for MSVC vs. GCC/Clang

Sources: [CMakeLists.txt:133-195](), [CMakeLists.txt:215-222]()

### Unix/Linux Build Specifics

- POSIX thread library integration using `pthread`
- Different compiler warning flags
- Special handling for OpenBSD

Sources: [CMakeLists.txt:142-160](), [CMakeLists.txt:196-202]()

### iOS and Android Specifics

Both platforms have limited build configurations:

- Binary executables are disabled
- Testing is disabled by default
- Only library builds are supported
- Special runtime considerations

Sources: [CMakeLists.txt:67-78]()

## Cross-System Build Configuration Equivalence

To help developers use multiple build systems, this table shows equivalent configuration options across different build systems:

| Feature | CMake Option | GN Option | Android.mk |
|---------|--------------|-----------|------------|
| HLSL Support | `ENABLE_HLSL=ON` | `enable_hlsl=true` | Enabled by default |
| SPIR-V Output | `ENABLE_SPIRV=ON` | `defines=["ENABLE_SPIRV=1"]` | Enabled by default |
| Optimization | `ENABLE_OPT=ON` | `enable_opt=true` | Not directly supported |
| RTTI | `ENABLE_RTTI=ON` | Not directly configurable | Disabled by default |
| Exceptions | `ENABLE_EXCEPTIONS=ON` | Not directly configurable | Disabled by default |

Sources: [CMakeLists.txt:89-114](), [BUILD.gn:108-242](), [Android.mk:54-56]()

## Usage Recommendations

- **For general development**: Use CMake as it's the most flexible and well-supported
- **For Chromium/Fuchsia integration**: Use GN build
- **For Android development**: Use Android.mk
- **For Web/JavaScript applications**: Use CMake with Emscripten

Each build system has its specific strengths and limitations that make it suitable for different use cases. Choose the one that best integrates with your broader development environment.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/continuous_deployment.yml](.github/workflows/continuous_deployment.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/deploy.js](.github/workflows/deploy.js)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [CHANGES.md](CHANGES.md)
- [README-spirv-remap.txt](README-spirv-remap.txt)
- [README.md](README.md)
- [SPIRV/SPVRemapper.cpp](SPIRV/SPVRemapper.cpp)
- [SPIRV/SPVRemapper.h](SPIRV/SPVRemapper.h)
- [StandAlone/spirv-remap.cpp](StandAlone/spirv-remap.cpp)
- [Test/120.frag](Test/120.frag)
- [Test/120.vert](Test/120.vert)
- [Test/130.frag](Test/130.frag)
- [Test/300layout.frag](Test/300layout.frag)
- [Test/300layout.vert](Test/300layout.vert)
- [Test/330.frag](Test/330.frag)
- [Test/400.frag](Test/400.frag)
- [Test/400.geom](Test/400.geom)
- [Test/420.vert](Test/420.vert)
- [Test/430.vert](Test/430.vert)
- [Test/440.frag](Test/440.frag)
- [Test/440.vert](Test/440.vert)
- [Test/baseResults/120.frag.out](Test/baseResults/120.frag.out)
- [Test/baseResults/120.vert.out](Test/baseResults/120.vert.out)
- [Test/baseResults/130.frag.out](Test/baseResults/130.frag.out)
- [Test/baseResults/300layout.frag.out](Test/baseResults/300layout.frag.out)
- [Test/baseResults/300layout.vert.out](Test/baseResults/300layout.vert.out)
- [Test/baseResults/330.frag.out](Test/baseResults/330.frag.out)
- [Test/baseResults/400.frag.out](Test/baseResults/400.frag.out)
- [Test/baseResults/400.geom.out](Test/baseResults/400.geom.out)
- [Test/baseResults/420.vert.out](Test/baseResults/420.vert.out)
- [Test/baseResults/430.vert.out](Test/baseResults/430.vert.out)
- [Test/baseResults/440.frag.out](Test/baseResults/440.frag.out)
- [Test/baseResults/440.vert.out](Test/baseResults/440.vert.out)
- [Test/baseResults/functionSemantics.frag.out](Test/baseResults/functionSemantics.frag.out)
- [Test/baseResults/specExamples.frag.out](Test/baseResults/specExamples.frag.out)
- [Test/baseResults/specExamples.vert.out](Test/baseResults/specExamples.vert.out)
- [Test/find_package/CMakeLists.txt](Test/find_package/CMakeLists.txt)
- [Test/find_package/example.c](Test/find_package/example.c)
- [Test/find_package/stub.cpp](Test/find_package/stub.cpp)
- [Test/functionSemantics.frag](Test/functionSemantics.frag)
- [Test/specExamples.vert](Test/specExamples.vert)
- [Test/spv.builtInXFB.vert](Test/spv.builtInXFB.vert)

</details>



This page provides an overview of the testing infrastructure used in the glslang repository, covering test organization, test execution methods, and the continuous integration setup.

For information about building the codebase, see [Build System](#7).

## Overview

Glslang's testing infrastructure serves to validate shader compilation, linking, and SPIR-V generation. The system includes unit tests, integration tests for shader compilation, and specialized tests for the SPIR-V remapper. Tests run both locally during development and in CI/CD pipelines to ensure code quality.

```mermaid
flowchart TD
    subgraph "Testing Components"
        direction TB
        GTests["Google Tests<br>Unit & Integration"]
        RunTests["runtests Script<br>Multi-shader & MT Tests"]
        BaseResults["Reference Output<br>/Test/baseResults"]
        TestFiles["Test Input<br>/Test/*.vert,*.frag,etc"]
        Validation["SPIRV-Tools Validation"]
    end
    
    subgraph "CI Infrastructure"
        GHActions["GitHub Actions<br>Workflows"]
        BuildMatrix["Build Matrix<br>OS/Compiler/Config"]
        Artifacts["Build Artifacts"]
    end
    
    Developer --> GTests
    Developer --> RunTests
    GTests --> BaseResults
    RunTests --> BaseResults
    TestFiles --> GTests
    TestFiles --> RunTests
    GTests --> Validation
    GHActions --> GTests
    GHActions --> RunTests
    BuildMatrix --> GHActions
    GHActions --> Artifacts
```

Sources: [README.md:260-334](), [.github/workflows/continuous_integration.yml]()

## Test Harnesses

Glslang uses two main test harnesses:

1. **Google Test Framework**: Unit tests and single-shader, single-threaded integration tests
2. **runtests Script**: Multiple-shader linking tests and multi-threaded tests

### Google Test (gtest)

Located in the `gtests/` directory, these tests include:
- Unit tests for individual components
- Integration tests that compile shaders and verify against expected outputs
- Tests registered in `gtests/*.FromFile.cpp` files

The tests use the file-based approach where input shaders are compiled and outputs compared against expected results in the `baseResults/` directory.

```mermaid
flowchart LR
    Input["Test Input Files"] --> GTest["glslangtests<br>Binary"]
    GTest --> Compare["Compare Results"]
    BaseResults["baseResults<br>Reference Output"] --> Compare
    Compare --> |Pass/Fail| Results["Test Report"]
    
    subgraph "Update Mode"
        direction TB
        GTestUpdate["glslangtests<br>--update-mode"] --> UpdateBase["Update<br>baseResults"]
    end
```

Sources: [README.md:262-270](), [README.md:316-324]()

### runtests Script

The `Test/runtests` script:
- Runs multiple-shader linking tests
- Executes multi-threaded tests
- Generates output in the `localResults/` directory
- Compares results against `baseResults/` using `diff`

To update the tracked test results, the `bump` shell script is used to copy from `localResults/` to `baseResults/`.

Sources: [README.md:260-270](), [README.md:325-333]()

## Test Organization

```mermaid
flowchart TD
    TestDir["Test/ Directory"] --> |Input| TestFiles["Shader Source Files<br>(.vert, .frag, etc)"]
    TestDir --> |Expected Output| BaseResults["baseResults/<br>Reference Output Files"]
    TestDir --> |Script| RunTests["runtests Script"]
    TestDir --> |Generated| LocalResults["localResults/<br>Test Run Output"]
    
    GTestDir["gtests/ Directory"] --> UnitTests["Unit Tests"]
    GTestDir --> IntegrationTests["Integration Tests<br>FromFile.cpp"]
    
    LocalResults --> |Compare| Diff["diff"]
    BaseResults --> |Compare| Diff
    Diff --> |Differences| TestResult["Test Results"]
```

### Test Input Files

Test inputs are organized in the `Test/` directory as shader source files with appropriate extensions:
- `.vert` - Vertex shaders
- `.frag` - Fragment shaders
- `.geom` - Geometry shaders
- `.comp` - Compute shaders
- `.tesc` - Tessellation control shaders
- `.tese` - Tessellation evaluation shaders
- Various ray tracing extensions (`.rgen`, `.rint`, etc.)

### Expected Results

The `Test/baseResults/` directory contains expected outputs from running the tests. These files include:
- Compiler warnings and errors
- Abstract Syntax Tree (AST) representations
- Any other relevant compilation output

### Private Test Lists

You can create a private list of additional tests not tracked publicly by using the `localtestlist` file. These tests are automatically included in the `diff` and `bump` processes.

Sources: [README.md:331-333]()

## Running Tests

### Google Test Execution

```bash
# From the build directory
ctest

# For Windows, specify the build configuration
ctest -C {Debug|Release|RelWithDebInfo|MinSizeRel}

# Run the test binary directly for more control
<dir-to-glslangtests-in-build-dir>/glslangtests
```

### runtests Script Execution

```bash
cd $SOURCE_DIR/Test && ./runtests
```

Note: If some tests fail with validation errors, there may be a mismatch between the version of `spirv-val` on the system and the version of glslang. In this case, run `update_glslang_sources.py` to sync the required dependencies.

Sources: [README.md:277-303]()

## Continuous Integration

Glslang uses GitHub Actions for continuous integration, testing the codebase across multiple platforms, compilers, and configurations.

### Key Workflows

1. **Continuous Integration** ([.github/workflows/continuous_integration.yml]())
   - Triggered by pull requests to the main branch
   - Tests across multiple platforms (Linux, macOS, Windows)
   - Various compiler configurations (gcc, clang, MSVC)
   - Multiple build types (Debug, Release)
   - Sanitizer builds (Address, Thread, Undefined Behavior)

2. **Continuous Deployment** ([.github/workflows/continuous_deployment.yml]())
   - Triggered by pushes to the main branch
   - Builds and packages the code for distribution
   - Creates downloadable artifacts

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["Continuous Integration<br>Workflow"]
    Push["Push to main"] --> CD["Continuous Deployment<br>Workflow"]
    
    subgraph "CI Matrix"
        Linux["Ubuntu<br>GCC/Clang<br>Debug/Release"]
        MacOS["macOS<br>Clang<br>Debug/Release"]
        Windows["Windows<br>MSVC<br>Debug/Release"]
        iOS["iOS Build"]
        Android["Android Build"]
        Emscripten["Emscripten Build"]
        ASAN["Linux Sanitizers<br>Address/Thread/UB"]
    end
    
    CI --> Linux & MacOS & Windows & iOS & Android & Emscripten & ASAN
    
    Linux --> RunTests["Run Tests"]
    MacOS --> RunTests
    Windows --> RunTests
    ASAN --> RunTests
    
    CD --> Build["Build Packages"]
    Build --> Test["Test Packages"]
    Test --> Deploy["Deploy Artifacts"]
```

Sources: [.github/workflows/continuous_integration.yml](), [.github/workflows/continuous_deployment.yml]()

### CI Job Structure

The CI workflow includes several job types:

1. **Platform-specific builds**
   - Linux (Ubuntu) with GCC and Clang
   - macOS with Clang
   - Windows with MSVC

2. **Specialized builds**
   - Shared library builds
   - Sanitizer builds (Address, Thread, Undefined Behavior)
   - Backward compatibility tests

3. **Platform-specific deployment**
   - iOS
   - Android
   - Emscripten (Web/WASM)

Each job:
1. Checks out the code
2. Sets up the build environment
3. Runs `update_glslang_sources.py` to sync dependencies
4. Configures the build with CMake
5. Builds the code
6. Runs the tests
7. Verifies that the known validation failures match expectations

Sources: [.github/workflows/continuous_integration.yml:12-321]()

## Contributing Tests

When making changes that modify functionality, test results should always be included with pull requests.

### Adding Unit Tests

To add unit tests:
1. Use the Google Test framework
2. Place tests in the `gtests/` directory
3. Follow existing test patterns

### Adding Integration Tests

For integration tests:
1. Add test input files to the `Test/` directory
2. Register them in the appropriate `gtests/*.FromFile.cpp` file
3. Run with `--update-mode` to generate initial expected outputs
4. Review the generated outputs for correctness

### Updating Expected Results

To update expected test results:
1. For Google Test: Use the `--update-mode` flag which will overwrite the golden files in `baseResults/`
2. For `runtests`: Run the tests, then use the `bump` script to copy results from `localResults/` to `baseResults/`

Sources: [README.md:305-333]()

## SPIR-V Remapper Testing

The SPIR-V remapper (`SPVRemapper`) is tested as part of the overall test suite.

```mermaid
flowchart TD
    spirvbin["SPVRemapper<br>SPIRV/SPVRemapper.cpp"] --> |Optimizations| DoEverything["DO_EVERYTHING<br>All Optimizations"]
    
    subgraph "SPVRemapper Options"
        STRIP["STRIP<br>Strip Debug Info"]
        MAP_TYPES["MAP_TYPES<br>Remap Type IDs"]
        MAP_NAMES["MAP_NAMES<br>Remap Name IDs"]
        MAP_FUNCS["MAP_FUNCS<br>Remap Function IDs"]
        DCE_FUNCS["DCE_FUNCS<br>Dead Function Elimination"]
        DCE_VARS["DCE_VARS<br>Dead Variable Elimination"]
        DCE_TYPES["DCE_TYPES<br>Dead Type Elimination"]
        OPT_LOADSTORE["OPT_LOADSTORE<br>Optimize Load/Store"]
    end
    
    DoEverything --> STRIP & MAP_TYPES & MAP_NAMES & MAP_FUNCS & DCE_FUNCS & DCE_VARS & DCE_TYPES & OPT_LOADSTORE
    
    SPIR-V["SPIR-V Binary"] --> spirvbin
    spirvbin --> OptimizedSPIRV["Optimized SPIR-V"]
```

The remapper is used to:
- Strip debug information
- Remap IDs for optimal SPIR-V size
- Perform dead code elimination
- Optimize load/store operations

The spirv-remap tool provides a command-line interface to the remapper functionality, and tests for this functionality are included in the general test suite.

Sources: [SPIRV/SPVRemapper.h:61-81](), [SPIRV/SPVRemapper.cpp](), [StandAlone/spirv-remap.cpp]()

## Test Execution Details

When tests are run through CMake's CTest, the following steps occur:

1. The test executable `glslangtests` is run
2. For each test case, input shader files are compiled
3. The output is compared with expected results in `baseResults/`
4. If there are differences, the test fails

Additionally, the system checks for validation failures and compares them against a known list of expected validation failures:

```bash
grep -l 'Validation failed' Test/baseResults/* | sort -fd | diff -u Test/baseResults/validation_fails.txt -
```

This ensures that any validation failures are either expected or caught as errors.

Sources: [.github/workflows/continuous_integration.yml:45-46]()

## Summary

The testing infrastructure in glslang combines unit tests, integration tests, and continuous integration to maintain code quality across multiple platforms and configurations. By following the established patterns for adding and updating tests, contributors can ensure that their changes are properly validated.

---

# Page: Test Suite Overview

# Test Suite Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/120.frag](Test/120.frag)
- [Test/120.vert](Test/120.vert)
- [Test/130.frag](Test/130.frag)
- [Test/300layout.frag](Test/300layout.frag)
- [Test/300layout.vert](Test/300layout.vert)
- [Test/330.frag](Test/330.frag)
- [Test/400.frag](Test/400.frag)
- [Test/400.geom](Test/400.geom)
- [Test/420.vert](Test/420.vert)
- [Test/430.vert](Test/430.vert)
- [Test/440.frag](Test/440.frag)
- [Test/440.vert](Test/440.vert)
- [Test/baseResults/120.frag.out](Test/baseResults/120.frag.out)
- [Test/baseResults/120.vert.out](Test/baseResults/120.vert.out)
- [Test/baseResults/130.frag.out](Test/baseResults/130.frag.out)
- [Test/baseResults/300layout.frag.out](Test/baseResults/300layout.frag.out)
- [Test/baseResults/300layout.vert.out](Test/baseResults/300layout.vert.out)
- [Test/baseResults/330.frag.out](Test/baseResults/330.frag.out)
- [Test/baseResults/400.frag.out](Test/baseResults/400.frag.out)
- [Test/baseResults/400.geom.out](Test/baseResults/400.geom.out)
- [Test/baseResults/420.vert.out](Test/baseResults/420.vert.out)
- [Test/baseResults/430.vert.out](Test/baseResults/430.vert.out)
- [Test/baseResults/440.frag.out](Test/baseResults/440.frag.out)
- [Test/baseResults/440.vert.out](Test/baseResults/440.vert.out)
- [Test/baseResults/functionSemantics.frag.out](Test/baseResults/functionSemantics.frag.out)
- [Test/baseResults/hlsl.frag.out](Test/baseResults/hlsl.frag.out)
- [Test/baseResults/specExamples.frag.out](Test/baseResults/specExamples.frag.out)
- [Test/baseResults/specExamples.vert.out](Test/baseResults/specExamples.vert.out)
- [Test/functionSemantics.frag](Test/functionSemantics.frag)
- [Test/hlsl.frag](Test/hlsl.frag)
- [Test/specExamples.vert](Test/specExamples.vert)
- [Test/spv.builtInXFB.vert](Test/spv.builtInXFB.vert)
- [gtests/Hlsl.FromFile.cpp](gtests/Hlsl.FromFile.cpp)

</details>



## Purpose and Scope

The glslang test suite is a comprehensive collection of tests designed to validate the functionality, correctness, and compatibility of the glslang shader compiler. The test suite covers various aspects of GLSL and HLSL shader compilation, SPIR-V generation, validation of error messages, and language feature support across different shader stages and API targets.

This page describes the organization and operational mechanisms of the test infrastructure. For information about running tests as part of the build system, see [Build System](#7), and for details about the Continuous Integration setup, see [CI/CD Pipeline](#8.2).

## Test Suite Organization

The test suite is divided into two main categories:

1. **Google Test based tests** (`gtests/`) - C++ unit tests using the Google Test framework
2. **Stand-alone shader tests** (`Test/`) - Shader files with known results for standalone validation

```mermaid
graph TD
    subgraph "Test Infrastructure"
        direction TB
        TestFiles["Test Files<br>(/Test/*.{frag,vert,geom,comp})"]
        BaseResults["Expected Results<br>(/Test/baseResults/*.out)"]
        GTests["Google Tests<br>(/gtests/*.cpp)"]
        
        TestDriver["Test Driver<br>(StandAlone executable)"]
        
        TestFiles --> TestDriver
        TestDriver --> ActualResults["Actual Results"]
        
        ActualResults --> Comparison["Result Comparison"]
        BaseResults --> Comparison
        
        GTests --> GoogleTestRunner["Google Test Runner"]
        GoogleTestRunner --> GTResults["GTest Results"]
    end
    
    subgraph "glslang Components"
        Parser["GLSL/HLSL Parser"]
        IR["Intermediate Representation"]
        SPIRVGen["SPIR-V Generator"]
    end
    
    TestDriver --> Parser
    GTests --> Parser
    
    classDef primary fill:#f9f,stroke:#333,stroke-width:1px
    class TestFiles,BaseResults,GTests primary
```

Sources: [gtests/Hlsl.FromFile.cpp:36-48](), [gtests/Hlsl.FromFile.cpp:73-156](), [Test/baseResults/420.vert.out:1-62]()

## Google Test Framework Integration

The project uses Google Test to manage test cases and assertions. The primary test types for HLSL compilation include:

| Test Class | Purpose | Target |
|------------|---------|--------|
| `HlslCompileTest` | Basic HLSL compilation | Vulkan 1.0, SPIR-V 1.0 |
| `HlslVulkan1_1CompileTest` | HLSL for Vulkan 1.1 | Vulkan 1.1, SPIR-V 1.3 |
| `HlslVulkan1_2CompileTest` | HLSL for Vulkan 1.2 | Vulkan 1.2, SPIR-V 1.4 |
| `HlslSpv1_6CompileTest` | HLSL for SPIR-V 1.6 | Vulkan 1.3, SPIR-V 1.6 |
| `HlslCompileAndFlattenTest` | Uniform flattening tests | SPIR-V with uniform flattening |
| `HlslLegalizeTest` | SPIR-V legalization tests | Legalized SPIR-V for Vulkan |
| `HlslDebugTest` | Debug info generation tests | SPIR-V with debug info |
| `HlslLegalDebugTest` | Debug info through legalization | Legalized SPIR-V with debug info |

Sources: [gtests/Hlsl.FromFile.cpp:60-69](), [gtests/Hlsl.FromFile.cpp:72-153]()

Tests are parameterized with file names and entry points:

```mermaid
graph LR
    subgraph "Test Registration"
        TestSuite["Test Suite<br>(e.g., ToSpirv)"]
        TestClass["Test Class<br>(e.g., HlslCompileTest)"]
        TestParams["Test Parameters<br>(Shader Files + Entry Points)"]
        
        TestSuite -->|contains| TestClass
        TestClass -->|instantiated with| TestParams
        
        TestParams -->|file 1| Param1["hlsl.array.frag + PixelShaderFunction"]
        TestParams -->|file 2| Param2["hlsl.basic.comp + main"]
        TestParams -->|file 3| Param3["hlsl.float1.frag + PixelShaderFunction"]
        TestParams -->|...| ParamN["..."]
    end
```

Sources: [gtests/Hlsl.FromFile.cpp:156-466](), [gtests/Hlsl.FromFile.cpp:470-484](), [gtests/Hlsl.FromFile.cpp:486-492]()

## Shader Test Files Structure

The `Test/` directory contains actual shader source files used in testing, with corresponding expected output files in `Test/baseResults/`:

| Shader Type | Naming Pattern | Purpose |
|-------------|----------------|---------|
| GLSL | `[version].{frag,vert,geom,comp}` | GLSL shader for specific version |
| HLSL | `hlsl.[feature].{frag,vert,geom,comp}` | HLSL shader testing specific feature |
| Error tests | Various | Test compiler error handling |
| Spec examples | `specExamples.{frag,vert}` | Test examples from the spec |

Sources: [Test/120.frag:1-248](), [Test/420.vert:1-190](), [Test/baseResults/specExamples.vert.out:1-580]()

## Test Results Validation

For each shader test, the compiler's output is compared against expected output in the `baseResults` directory:

```mermaid
flowchart LR
    subgraph "Test Execution Flow"
        direction TB
        ShaderFile["Shader Source File<br>(e.g., 120.frag)"]
        Compiler["glslang Compiler"]
        ActualOutput["Actual Compiler Output"]
        ExpectedOutput["Expected Output<br>(e.g., 120.frag.out)"]
        
        ShaderFile -->|input| Compiler
        Compiler -->|generates| ActualOutput
        ActualOutput -->|compared with| Comparison{Matches?}
        ExpectedOutput -->|reference| Comparison
        
        Comparison -->|Yes| Pass["Test Passes"]
        Comparison -->|No| Fail["Test Fails"]
    end
```

The expected outputs include:
- Compilation errors and warnings
- AST representation
- Symbol table contents
- Generated SPIR-V validation

Sources: [Test/baseResults/420.vert.out:1-62](), [Test/baseResults/400.frag.out:38-61](), [Test/baseResults/120.frag.out:1-62]()

## Test File Output Format

The output files in `baseResults/` follow a specific format:

1. **Header**: File name being tested
2. **Errors/Warnings**: Compilation errors and warnings with line numbers
3. **Shader Version**: Version of the shader
4. **AST**: Abstract Syntax Tree representation
5. **Linker Objects**: Global variables and their properties
6. **Linked Shader Stage**: Information about the linked shader

Example (truncated):

```
120.frag
ERROR: 0:9: 'in for stage inputs' : not supported for this version or the enabled extensions 
ERROR: 0:10: 'out for stage outputs' : not supported for this version or the enabled extensions 
...
Shader version: 120
Requested GL_ARB_shader_texture_lod
Requested GL_ARB_texture_rectangle
...
0:21  Function Definition: main( ( global void)
0:21    Function Parameters: 
0:23    Sequence
...
0:?   Linker Objects
0:?     'inVar' ( smooth in 4-component vector of float)
...
```

Sources: [Test/baseResults/120.frag.out:1-62](), [Test/baseResults/400.frag.out:1-37]()

## Test Execution Mechanisms

The test system uses two primary mechanisms for test execution:

### 1. Google Test Execution (HLSL Tests)

```mermaid
flowchart TB
    subgraph "HLSL Test Execution"
        TestFile["HLSL Test File"]
        TestParams["Parameterized Test<br>(File + Entry Point)"] 
        TestFunction["loadFileCompileAndCheck()"]
        CompilerInvocation["Compiler Invocation"]
        Results["Test Pass/Fail"]
        
        TestFile -->|input| TestParams
        TestParams -->|calls| TestFunction
        TestFunction -->|setup and execute| CompilerInvocation
        CompilerInvocation -->|assert on results| Results
    end
```

Tests use `loadFileCompileAndCheck()` to process shaders and validate results against expectations:

- Shader parsing
- AST generation
- SPIR-V conversion
- Validation of error messages

Sources: [gtests/Hlsl.FromFile.cpp:74-78](), [gtests/Hlsl.FromFile.cpp:80-85](), [gtests/Hlsl.FromFile.cpp:87-92]()

### 2. Stand-alone Shader Testing

```mermaid
flowchart TB
    subgraph "Stand-alone Testing"
        InputShader["Input Shader File"]
        StandAloneExe["glslangValidator<br>(Stand-alone executable)"]
        ActualOutput["Actual Output"]
        ExpectedOutput["Expected Output File"]
        Comparison{Compare}
        
        InputShader -->|compile| StandAloneExe
        StandAloneExe -->|generate| ActualOutput
        ActualOutput -->|compare with| Comparison
        ExpectedOutput -->|reference| Comparison
        
        Comparison -->|match| TestPass["Pass"]
        Comparison -->|different| TestFail["Fail"]
    end
```

The stand-alone testing framework:
- Compiles shader files using the glslangValidator tool
- Captures actual output including errors and AST
- Compares against expected output in the baseResults directory

Sources: [Test/baseResults/120.vert.out:1-86](), [Test/baseResults/specExamples.frag.out:1-49]()

## Error Testing Strategy

Many tests are specifically designed to validate error detection and reporting:

| Error Type | Test Purpose |
|------------|--------------|
| Syntax errors | Test parser's ability to catch invalid syntax |
| Semantic errors | Test type checking and validation |
| Version compatibility | Test version-specific feature availability |
| Extension requirements | Test proper extension dependency checking |
| API limitations | Test enforcement of API-specific constraints |

Sources: [Test/baseResults/420.vert.out:2-58](), [Test/baseResults/400.frag.out:2-40](), [Test/baseResults/130.frag.out:2-18]()

## Feature Validation Test Matrix

Tests are organized to provide coverage across shader stages and language features:

```mermaid
graph TD
    subgraph "Test Coverage Matrix"
        direction TB
        
        subgraph "Shader Stages"
            Vertex["Vertex<br>(.vert)"]
            Fragment["Fragment<br>(.frag)"]
            Geometry["Geometry<br>(.geom)"]
            Compute["Compute<br>(.comp)"]
            TessControl["Tessellation Control<br>(.tesc)"]
            TessEval["Tessellation Evaluation<br>(.tese)"]
        end
        
        subgraph "Language Features"
            Types["Data Types"]
            Layout["Layout Qualifiers"]
            ControlFlow["Control Flow"]
            Functions["Functions"]
            TextureFuncs["Texture Functions"]
            Intrinsics["Intrinsic Functions"]
            IOAD["Image Load/Store"]
            Atomics["Atomic Operations"]
        end
        
        subgraph "Shader Versions"
            GLSL120["GLSL 120"]
            GLSL130["GLSL 130"]
            GLSL330["GLSL 330"]
            GLSL400["GLSL 400"]
            GLSL420["GLSL 420"]
            GLSL430["GLSL 430"]
            GLSL440["GLSL 440"]
            GLSL300ES["GLSL 300 ES"]
        end
        
        FeatureTests["Feature-specific Tests"]
        ErrorTests["Error Condition Tests"]
        
        Vertex & Fragment & Geometry & Compute & TessControl & TessEval -->|test across| FeatureTests
        Types & Layout & ControlFlow & Functions & TextureFuncs & Intrinsics & IOAD & Atomics -->|implemented in| FeatureTests
        GLSL120 & GLSL130 & GLSL330 & GLSL400 & GLSL420 & GLSL430 & GLSL440 & GLSL300ES -->|version-specific| FeatureTests
        
        FeatureTests -->|also test| ErrorTests
    end
```

Sources: [gtests/Hlsl.FromFile.cpp:156-466](), [Test/baseResults/120.frag.out:1-20](), [Test/baseResults/330.frag.out:1-41](), [Test/baseResults/440.vert.out:1-64]()

## Adding New Tests

New tests can be added in two ways:

1. **HLSL Tests**: Add new shaders to the `Test/` directory and register them in the test parameter list in `gtests/Hlsl.FromFile.cpp`

2. **Stand-alone Tests**: Add new shader files to the `Test/` directory and generate expected output files for the `Test/baseResults/` directory

When adding new tests, the following approach is recommended:
- Create a minimal test case that isolates the feature or bug
- Test both valid and invalid usage
- For error tests, ensure error messages are appropriate and accurate
- Update expected outputs if compiler behavior intentionally changes

Sources: [gtests/Hlsl.FromFile.cpp:156-466](), [gtests/Hlsl.FromFile.cpp:470-484](), [gtests/Hlsl.FromFile.cpp:486-492]()

## Test Suite Maintenance

The test suite requires maintenance when:
1. Language features are added or changed
2. Compiler behavior is modified
3. Error messages are improved
4. New target environments (Vulkan versions, SPIR-V versions) are added

The expected output files (`*.out`) may need to be updated when legitimate changes to compiler output occur.

Sources: [Test/baseResults/420.vert.out:1-62](), [Test/baseResults/400.frag.out:1-67]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/continuous_deployment.yml](.github/workflows/continuous_deployment.yml)
- [.github/workflows/continuous_integration.yml](.github/workflows/continuous_integration.yml)
- [.github/workflows/deploy.js](.github/workflows/deploy.js)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [CHANGES.md](CHANGES.md)
- [README-spirv-remap.txt](README-spirv-remap.txt)
- [README.md](README.md)
- [SPIRV/SPVRemapper.cpp](SPIRV/SPVRemapper.cpp)
- [SPIRV/SPVRemapper.h](SPIRV/SPVRemapper.h)
- [StandAlone/spirv-remap.cpp](StandAlone/spirv-remap.cpp)
- [Test/find_package/CMakeLists.txt](Test/find_package/CMakeLists.txt)
- [Test/find_package/example.c](Test/find_package/example.c)
- [Test/find_package/stub.cpp](Test/find_package/stub.cpp)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline used in the glslang project. It covers the automated build, test, and deployment infrastructure implemented through GitHub Actions.

## Overview

The glslang project employs a comprehensive CI/CD pipeline to ensure code quality and provide automated releases. The pipeline consists of three main components:

1. **Continuous Integration** - Automatically builds and tests code changes across multiple platforms
2. **Continuous Deployment** - Automatically builds and releases artifacts when changes are merged to the main branch
3. **Security Scanning** - Analyzes the codebase for security vulnerabilities and best practices

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"]
        Merge["Merge to main"]
        
        subgraph "Continuous Integration"
            BuildMatrix["Build Matrix<br>Multiple platforms, compilers, configurations"]
            Test["Run Tests"]
            FindPackage["Test find_package support"]
        end
        
        subgraph "Continuous Deployment"
            BuildRelease["Build Release Artifacts"]
            Package["Package Binaries"]
            Deploy["Deploy to GitHub Release"]
        end
        
        subgraph "Security Scanning"
            Scorecard["OSSF Scorecard Checks"]
        end
        
        PR --> BuildMatrix
        BuildMatrix --> Test
        Test --> FindPackage
        
        Merge --> BuildRelease
        BuildRelease --> Package
        Package --> Deploy
        
        Merge --> Scorecard
    end
```

Sources:
- [.github/workflows/continuous_integration.yml:1-322]()
- [.github/workflows/continuous_deployment.yml:1-212]()
- [.github/workflows/scorecard.yml:1-54]()

## Continuous Integration

The CI system automatically builds and tests the codebase on multiple platforms whenever a pull request is created or updated. This ensures that changes don't break functionality across the supported platforms.

### Triggers

The CI workflow is triggered on:
- Pull requests to the main branch
- Manual triggering via the GitHub UI ("workflow_dispatch")

```mermaid
flowchart LR
    PR["Pull Request to main"] --> CI["CI Workflow"]
    Manual["Manual Trigger<br>workflow_dispatch"] --> CI
```

Sources:
- [.github/workflows/continuous_integration.yml:3-8]()

### Build Matrix

The CI system tests across a comprehensive matrix of combinations:

| Platform | Compilers | Build Types | Variants |
|----------|-----------|-------------|----------|
| Linux | GCC, Clang | Debug, Release | Static, Shared, ASAN |
| macOS | Clang | Debug, Release | Static, Shared |
| Windows | MSVC | Debug, Release | Static, Shared |
| iOS | Clang | Debug | Universal Binary |
| Android | NDK Clang | Release | Legacy, Modern toolchains |
| Emscripten | Emscripten | Release | - |

Additionally, a special "Linux Backcompat" job tests compatibility with older build tools (CMake 3.22.1, Python 3.7).

```mermaid
flowchart TD
    Build["Build Process"] --> Platforms
    
    subgraph "Platforms"
        Linux
        MacOS["macOS"]
        Windows
        iOS
        Android
        Emscripten["Web/Emscripten"]
    end
    
    subgraph "Compilers"
        GCC
        Clang
        MSVC
        NDK["Android NDK"]
        Emcc["Emscripten Compiler"]
    end
    
    subgraph "Build Types"
        Debug
        Release
        ASan["Address Sanitizer"]
        TSan["Thread Sanitizer"]
        UBSan["Undefined Behavior Sanitizer"]
    end
    
    Linux --> GCC & Clang
    Linux --> Debug & Release & ASan & TSan & UBSan
    
    MacOS --> Clang
    MacOS --> Debug & Release
    
    Windows --> MSVC
    Windows --> Debug & Release
    
    iOS --> Clang
    iOS --> Debug
    
    Android --> NDK
    Android --> Release
    
    Emscripten --> Emcc
    Emscripten --> Release
```

Sources:
- [.github/workflows/continuous_integration.yml:12-19]() (Linux)
- [.github/workflows/continuous_integration.yml:48-54]() (Linux shared)
- [.github/workflows/continuous_integration.yml:82-90]() (Linux ASAN)
- [.github/workflows/continuous_integration.yml:122-126]() (Linux Backcompat)
- [.github/workflows/continuous_integration.yml:154-162]() (macOS)
- [.github/workflows/continuous_integration.yml:178-186]() (macOS shared)
- [.github/workflows/continuous_integration.yml:202-210]() (Windows)
- [.github/workflows/continuous_integration.yml:226-234]() (Windows shared)
- [.github/workflows/continuous_integration.yml:250-252]() (iOS)
- [.github/workflows/continuous_integration.yml:274-280]() (Android)
- [.github/workflows/continuous_integration.yml:302-304]() (Emscripten)

### Build and Test Workflow

For each platform/compiler/configuration combination, the CI performs:

1. **Setup**: Checkout code, install dependencies (CMake, Python)
2. **Update Sources**: Run `update_glslang_sources.py` to download external dependencies
3. **Configure**: Run CMake to configure the build
4. **Build**: Compile the code
5. **Install**: Test installation process
6. **Test find_package**: Verify CMake `find_package` support
7. **Run Tests**: Execute test suite via CTest

```mermaid
flowchart TD
    Checkout["Checkout Code"] --> UpdateSources["update_glslang_sources.py"]
    UpdateSources --> Configure["CMake Configure"]
    Configure --> Build["Build Code"]
    Build --> Install["Install"]
    Install --> FindPackage["Test find_package support"]
    FindPackage --> RunTests["Run Tests"]
```

Sources:
- [.github/workflows/continuous_integration.yml:20-46]() (Linux build steps)
- [.github/workflows/continuous_integration.yml:72-74]() (Test find_package)
- [.github/workflows/continuous_integration.yml:44-46]() (Run tests)

## Continuous Deployment

The CD pipeline automatically builds and deploys release artifacts when changes are merged to the main branch.

### Triggers

The CD workflow is triggered on:
- Pushes to the main branch (except when only documentation files change)
- Manual triggering via the GitHub UI ("workflow_dispatch")

```mermaid
flowchart LR
    Push["Push to main<br>(code changes only)"] --> CD["CD Workflow"]
    Manual["Manual Trigger<br>workflow_dispatch"] --> CD
```

Sources:
- [.github/workflows/continuous_deployment.yml:13-29]()

### Build and Deployment Process

The CD workflow:

1. **Build**: Creates builds for Linux, macOS, and Windows in both Debug and Release configurations
2. **Test**: Runs tests to ensure quality
3. **Package**: Creates ZIP archives with binaries, headers, and libraries
4. **Deploy**: Updates the `main-tot` tag and release with the new artifacts

```mermaid
flowchart TD
    subgraph "Continuous Deployment Workflow"
        BuildPlatforms["Build for multiple platforms"]
        RunTests["Run Tests"]
        CreatePackages["Create ZIP archives<br>Binaries, Headers, Libraries"]
        UpdateTag["Update main-tot tag"]
        UpdateRelease["Update Release"]
        UploadAssets["Upload Assets"]
    end
    
    BuildPlatforms --> RunTests
    RunTests --> CreatePackages
    CreatePackages --> UpdateTag
    UpdateTag --> UpdateRelease
    UpdateRelease --> UploadAssets
```

Sources:
- [.github/workflows/continuous_deployment.yml:33-211]() (Build jobs)
- [.github/workflows/continuous_deployment.yml:59-78]() (Linux package and deploy)
- [.github/workflows/continuous_deployment.yml:114-133]() (macOS package and deploy)
- [.github/workflows/continuous_deployment.yml:164-203]() (Windows package and deploy)
- [.github/workflows/deploy.js:1-73]() (Deployment script)

### Release Artifacts

The continuous deployment creates the following artifacts per platform:

**Linux and macOS**:
- Executables: `glslang`, `glslangValidator`
- Libraries: libGenericCodeGen, libglslang, libglslang-default-resource-limits, libMachineIndependent, libOSDependent, libSPIRV, libSPVRemapper, libSPIRV-Tools, libSPIRV-Tools-opt

**Windows**:
- Executables: glslang.exe, glslangValidator.exe, spirv-remap.exe
- Libraries: GenericCodeGen(d).lib, glslang(d).lib, glslang-default-resource-limits(d).lib, MachineIndependent(d).lib, OSDependent(d).lib, SPIRV(d).lib, SPVRemapper(d).lib, SPIRV-Tools(d).lib, SPIRV-Tools-opt(d).lib

All packages include the header files from the `include/glslang` directory.

Sources:
- [.github/workflows/continuous_deployment.yml:65-78]() (Linux artifacts)
- [.github/workflows/continuous_deployment.yml:120-133]() (macOS artifacts)
- [.github/workflows/continuous_deployment.yml:170-184]() (Windows Debug artifacts)
- [.github/workflows/continuous_deployment.yml:190-203]() (Windows Release artifacts)

## Deployment Mechanism

The CD pipeline deploys artifacts to a GitHub Release tagged `main-tot`. This provides a continuous "latest main branch" release that users can download.

```mermaid
flowchart TD
    CD["CD Workflow"] --> DeployJS["deploy.js Script"]
    
    subgraph "deploy.js Actions"
        UpdateTag["Update main-tot tag<br>to current commit"]
        GetRelease["Get or create main-tot release"]
        RemoveOldAssets["Remove old assets<br>with same names"]
        UploadNewAssets["Upload new assets"]
    end
    
    DeployJS --> UpdateTag
    UpdateTag --> GetRelease
    GetRelease --> RemoveOldAssets
    RemoveOldAssets --> UploadNewAssets
```

Sources:
- [.github/workflows/deploy.js:1-73]()
- [.github/workflows/continuous_deployment.yml:79-88]() (Linux deploy)
- [.github/workflows/continuous_deployment.yml:134-141]() (macOS deploy)
- [.github/workflows/continuous_deployment.yml:204-211]() (Windows deploy)

## Security Scanning

The repository uses the OSSF Scorecard to automatically evaluate security best practices.

### Scorecard Workflow

The Scorecard workflow runs:
- On a weekly schedule (every Friday)
- On branch protection rule changes
- On pushes to the main branch

It performs security checks and uploads results to:
- GitHub as an artifact
- GitHub Code Scanning dashboard
- OSSF Scorecard public dashboard

```mermaid
flowchart TD
    subgraph "Scorecard Workflow Triggers"
        Schedule["Weekly Schedule<br>Friday"]
        BranchProtection["Branch Protection<br>Rule Changes"]
        Push["Push to main"]
    end
    
    subgraph "Scorecard Process"
        Analysis["Run Scorecard Analysis"]
        Upload["Upload Results"]
        
        subgraph "Results Destinations"
            Artifact["GitHub Artifact"]
            CodeScanning["GitHub Code Scanning"]
            Public["Public Dashboard"]
        end
    end
    
    Schedule & BranchProtection & Push --> Analysis
    Analysis --> Upload
    Upload --> Artifact & CodeScanning & Public
```

Sources:
- [.github/workflows/scorecard.yml:1-54]()
- [README.md:1-3]() (Badges)

## Dependency Management

The repository uses Dependabot to keep GitHub Action versions up-to-date. This ensures the CI/CD pipeline uses the latest stable versions of all actions.

```mermaid
flowchart LR
    Dependabot["Dependabot"] --> ScanActions["Scan GitHub Actions"]
    ScanActions --> CreatePR["Create PRs for<br>Action Updates"]
```

Sources:
- [.github/dependabot.yml:1-23]()

## Troubleshooting CI/CD Issues

When CI/CD issues occur, follow these troubleshooting steps:

1. **Identify failing job**: Check which specific platform/compiler/configuration is failing
2. **Check build logs**: Look for compilation errors or failing tests
3. **Reproduce locally**: Try to reproduce the issue on your local machine using the same configuration
4. **Check recent changes**: Review recent changes that might have caused the failure
5. **Verify test results**: For test failures, check `Test/baseResults` against `Test/localResults`

Common issues include:
- Compilation errors on specific platforms
- Test failures due to platform differences
- Missing dependencies
- CMake configuration issues

For more information about specific test procedures, see [Testing Infrastructure Overview](#8.1).

Sources:
- [.github/workflows/continuous_integration.yml:44-46]() (Test execution)
- [README.md:260-334]() (Testing information)