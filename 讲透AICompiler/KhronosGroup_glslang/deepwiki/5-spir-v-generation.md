<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 5 SPIR-V Generation · fetched 2026-11-17 -->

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

