<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/glslang · page 2 Architecture · fetched 2026-11-17 -->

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

