<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 2 Compiler Architecture · fetched 2026-11-19 -->

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/slang/core.meta.slang](source/slang/core.meta.slang)
- [source/slang/glsl.meta.slang](source/slang/glsl.meta.slang)
- [source/slang/hlsl.meta.slang](source/slang/hlsl.meta.slang)
- [source/slang/slang-ast-base.h](source/slang/slang-ast-base.h)
- [source/slang/slang-ast-decl.h](source/slang/slang-ast-decl.h)
- [source/slang/slang-ast-dump.cpp](source/slang/slang-ast-dump.cpp)
- [source/slang/slang-ast-modifier.h](source/slang/slang-ast-modifier.h)
- [source/slang/slang-ast-support-types.h](source/slang/slang-ast-support-types.h)
- [source/slang/slang-capabilities.capdef](source/slang/slang-capabilities.capdef)
- [source/slang/slang-check-conformance.cpp](source/slang/slang-check-conformance.cpp)
- [source/slang/slang-check-constraint.cpp](source/slang/slang-check-constraint.cpp)
- [source/slang/slang-check-conversion.cpp](source/slang/slang-check-conversion.cpp)
- [source/slang/slang-check-decl.cpp](source/slang/slang-check-decl.cpp)
- [source/slang/slang-check-expr.cpp](source/slang/slang-check-expr.cpp)
- [source/slang/slang-check-impl.h](source/slang/slang-check-impl.h)
- [source/slang/slang-check-modifier.cpp](source/slang/slang-check-modifier.cpp)
- [source/slang/slang-check-overload.cpp](source/slang/slang-check-overload.cpp)
- [source/slang/slang-emit-c-like.cpp](source/slang/slang-emit-c-like.cpp)
- [source/slang/slang-emit-c-like.h](source/slang/slang-emit-c-like.h)
- [source/slang/slang-emit-glsl.cpp](source/slang/slang-emit-glsl.cpp)
- [source/slang/slang-emit-glsl.h](source/slang/slang-emit-glsl.h)
- [source/slang/slang-emit-hlsl.cpp](source/slang/slang-emit-hlsl.cpp)
- [source/slang/slang-emit-hlsl.h](source/slang/slang-emit-hlsl.h)
- [source/slang/slang-emit-spirv.cpp](source/slang/slang-emit-spirv.cpp)
- [source/slang/slang-emit.cpp](source/slang/slang-emit.cpp)
- [source/slang/slang-ir-glsl-legalize.cpp](source/slang/slang-ir-glsl-legalize.cpp)
- [source/slang/slang-ir-insts-stable-names.lua](source/slang/slang-ir-insts-stable-names.lua)
- [source/slang/slang-ir-insts.h](source/slang/slang-ir-insts.h)
- [source/slang/slang-ir-insts.lua](source/slang/slang-ir-insts.lua)
- [source/slang/slang-ir-lower-buffer-element-type.cpp](source/slang/slang-ir-lower-buffer-element-type.cpp)
- [source/slang/slang-ir-spirv-legalize.cpp](source/slang/slang-ir-spirv-legalize.cpp)
- [source/slang/slang-ir-util.cpp](source/slang/slang-ir-util.cpp)
- [source/slang/slang-ir-util.h](source/slang/slang-ir-util.h)
- [source/slang/slang-ir.cpp](source/slang/slang-ir.cpp)
- [source/slang/slang-ir.h](source/slang/slang-ir.h)
- [source/slang/slang-lookup.cpp](source/slang/slang-lookup.cpp)
- [source/slang/slang-lookup.h](source/slang/slang-lookup.h)
- [source/slang/slang-lower-to-ir.cpp](source/slang/slang-lower-to-ir.cpp)
- [source/slang/slang-parser.cpp](source/slang/slang-parser.cpp)
- [source/slang/slang-syntax.cpp](source/slang/slang-syntax.cpp)
- [source/slang/slang-syntax.h](source/slang/slang-syntax.h)

</details>



This document describes the overall architecture of the Slang shading language compiler, covering the multi-stage compilation pipeline from source code through intermediate representations to target-specific code generation. It focuses on the high-level organization of compiler components and their relationships.

For details about specific language features and capabilities, see [Language Features](#4). For information about the public compilation API and session management, see [Session Management & Compilation API](#3).

## Overview

The Slang compiler implements a traditional multi-stage architecture that transforms source code through several distinct intermediate representations before generating platform-specific output. The pipeline consists of five major stages: front-end parsing and semantic analysis, IR lowering, IR optimization and specialization, backend selection, and code emission.

### Compilation Pipeline Stages

The following diagram shows the complete compilation flow from source files to target code with key system components identified by their code entities and filenames:

```mermaid
flowchart LR
    subgraph Stage1["Stage 1: Front-End"]
        Source["Source Files<br/>(.slang, .hlsl)"] --> Lexer["TokenReader (tokenReader)<br/>source/slang/slang-parser.cpp:133"]
        Lexer --> Parser["Parser (Parser class)<br/>source/slang/slang-parser.cpp:109-235"]
        Parser --> AST["AST Nodes<br/>(Decl, Expr, Stmt)<br/>source/slang/slang-ast-decl.h"]
        AST --> SemCheck["SemanticsVisitor (slang-check-*.cpp)<br/>source/slang/slang-check-decl.cpp:1-179, slang-check-expr.cpp:1-184"]
        SemCheck --> TypedAST["Typed AST"]
    end
    
    subgraph Stage2["Stage 2: IR Lowering"]
        TypedAST --> IRGen["lowerDeclToIR() & IRGenContext<br/>source/slang/slang-lower-to-ir.cpp:52-170"]
        IRGen --> IRModule["IRModule (SSA Form)<br/>source/slang/slang-ir.cpp:1-280"]
        IRModule --> IRPass["IR Passes (e.g. SCCP, DCE, Inline)<br/>source/slang/slang-lower-to-ir.cpp,#slang-emit.cpp"]
    end
    
    subgraph Stage3["Stage 3: Specialization"]
        IRPass --> Link["linkIR(), specializeIRForEntryPoint()<br/>source/slang/slang-lower-to-ir.cpp"]
        Link --> SpecIR["Specialized IR"]
    end
    
    subgraph Stage4["Stage 4: Backend Selection"]
        SpecIR --> Select["CodeGenTarget enum<br/>source/slang/slang-emit.cpp"]
    end
    
    subgraph Stage5["Stage 5: Code Emission"]
        Select --> SPIRV["SPIRVEmitContext<br/>source/slang/slang-emit-spirv.cpp:1-160"]
        Select --> HLSL["HLSLSourceEmitter<br/>source/slang/slang-emit-hlsl.cpp"]
        Select --> GLSL["GLSLSourceEmitter<br/>source/slang/slang-emit-glsl.cpp"]
        Select --> Metal["MetalSourceEmitter<br/>source/slang/slang-emit-metal.cpp"]
        Select --> CPP["CPPSourceEmitter<br/>source/slang/slang-emit-cpp.cpp"]
        Select --> CUDA["CUDASourceEmitter<br/>source/slang/slang-emit-cuda.cpp"]
        Select --> WGSL["WGSLSourceEmitter<br/>source/slang/slang-emit-wgsl.cpp"]
    end
```

| Stage | Key Components | Output |
|-------|----------------|--------|
| Front-End | `Parser` (source/slang/slang-parser.cpp), `SemanticsVisitor` (source/slang/slang-check-decl.cpp, slang-check-expr.cpp) | Typed AST with resolved types and symbols |
| IR Lowering | `IRGenContext`, `LoweredValInfo` (source/slang/slang-lower-to-ir.cpp) | SSA-form `IRModule` (source/slang/slang-ir.cpp) |
| Specialization | `linkIR()`, `specializeIRForEntryPoint()` (source/slang/slang-lower-to-ir.cpp) | Specialized IR with resolved generics |
| Backend Selection | `CodeGenTarget` enumeration (source/slang/slang-emit.cpp) | Selected emitter for target platform |
| Code Emission | Emitter classes such as `SPIRVEmitContext` (source/slang/slang-emit-spirv.cpp) and `CLikeSourceEmitter` (source/slang/slang-emit-c-like.cpp) | Platform-specific shader code (SPIR-V, HLSL, GLSL, Metal, C++, CUDA, WGSL) |

Sources:  
[source/slang/slang-lower-to-ir.cpp:52-170](), [source/slang/slang-emit.cpp:1-140](), [source/slang/slang-check-decl.cpp:1-179](), [source/slang/slang-check-expr.cpp:1-184](), [source/slang/slang-parser.cpp:109-235](), [source/slang/slang-ir.cpp:1-280](), [source/slang/slang-emit-spirv.cpp:1-160]()

---

## Front-End: Parsing and Semantic Analysis

The front-end transforms source text into a typed Abstract Syntax Tree (AST) through lexical analysis, parsing, and multi-pass semantic checking. It produces a fully typed AST with resolved declarations, types, and semantic information.

For detailed coverage, see the child pages: [Front-End: Parsing & AST Construction](#2.1) and [Semantic Analysis & Type Checking](#2.2).

### Parser Architecture

The `Parser` class (defined in `source/slang/slang-parser.cpp`) reads tokens from a `TokenReader` and builds the AST via the `ASTBuilder`. It maintains parsing state including the current scope and error diagnostics [source/slang/slang-parser.cpp:109-235]().

```mermaid
flowchart TD
    Source["Source Text"] --> TokenReader["TokenReader (tokenReader)<br/>source/slang/slang-parser.cpp:133"]
    TokenReader --> Parser["Parser class<br/>source/slang/slang-parser.cpp:109-235"]
    Parser --> ASTBuilder["ASTBuilder (astBuilder)"]
    ASTBuilder --> Decls["Declarations<br/>(FuncDecl, VarDecl, AggTypeDecl)"]
    ASTBuilder --> Exprs["Expressions<br/>(InvokeExpr, VarExpr, MemberExpr)"]
    ASTBuilder --> Stmts["Statements<br/>(BlockStmt, IfStmt, ForStmt)"]
    Decls --> ModuleDecl["ModuleDecl"]
    Exprs --> ModuleDecl
    Stmts --> ModuleDecl
```

Key fields in `Parser` include:  
- `TokenReader tokenReader` — token stream reader [source/slang/slang-parser.cpp:133]()  
- `ASTBuilder* astBuilder` — factory for AST nodes [source/slang/slang-parser.cpp:114]()  
- `Scope* currentScope` — current declaration context [source/slang/slang-parser.cpp:134]()  
- `DiagnosticSink* sink` — error reporting sink [source/slang/slang-parser.cpp:211]()  

### Semantic Analysis Passes

Semantic analysis is performed by the `SemanticsVisitor`, implemented across files such as `slang-check-decl.cpp` and `slang-check-expr.cpp`. Semantic passes progressively resolve modifiers, attributes, declaration headers, base types, and then bodies.

```mermaid
flowchart LR
    AST["Raw AST"] --> Modifiers["Check Modifiers"]
    Modifiers --> Attributes["Check Attributes"]
    Attributes --> Header["Check Headers"]
    Header --> Bases["Resolve Base Types"]
    Bases --> TypeRes["Resolve Types"]
    TypeRes --> Body["Check Bodies"]
    Body --> TypedAST["Fully Typed AST"]
```

Declarations go through various validation steps, ensuring legal nesting, type resolution, and overload resolution. Semantic logic includes handling interfaces, existence opening, and complex expressions [source/slang/slang-check-decl.cpp:1-179](), [source/slang/slang-check-expr.cpp:1-184]().

Sources:  
[source/slang/slang-parser.cpp:109-235](), [source/slang/slang-check-decl.cpp:1-179](), [source/slang/slang-check-expr.cpp:1-184]()

---

## Intermediate Representation (IR)

Slang uses a typed Static Single Assignment (SSA) intermediate representation (IR) to represent code at a lower level than the AST, preparing for optimization and backend code generation.

### IR Instruction Hierarchy

The IR instruction class hierarchy is centered on the base class `IRInst` (defined in `source/slang/slang-ir.cpp`). Subtypes represent constants, types, global values, functions, and decorations [source/slang/slang-ir.cpp:1-280]():

```mermaid
flowchart TD
    IRInst["IRInst<br/>(base class)"] --> IRConstant["IRConstant<br/>(IntLit, FloatLit, StringLit)"]
    IRInst --> IRType["IRType<br/>(IRBasicType, IRPtrType, etc)"]
    IRInst --> IRGlobalValue["IRGlobalValue"]
    IRInst --> IRDecoration["IRDecoration<br/>(IRLinkageDecoration, etc)"]
    IRGlobalValue --> IRFunc["IRFunc"]
    IRGlobalValue --> IRGlobalVar["IRGlobalVar"]
    IRGlobalValue --> IRGlobalParam["IRGlobalParam"]
    IRGlobalValue --> IRStructType["IRStructType"]
    IRFunc --> IRBlock["IRBlock<br/>(basic blocks)"]
    IRBlock --> IRParam["IRParam"]
    IRBlock --> IRInsts["Instructions<br/>(IRCall, IRLoad, IRStore, IRAdd, IRMul, etc)"]
```

### IR Use-Def Chain

The IR uses a use-def chain to track all references to each instruction. `IRUse` objects form a linked list of all uses pointing back to an `IRInst`.

```mermaid
flowchart LR
    IRInst1["IRInst"] --> firstUse["firstUse:<br/>IRUse*"]
    firstUse --> Use1["IRUse"]
    Use1 --> nextUse1["nextUse"]
    nextUse1 --> Use2["IRUse"]
    Use2 --> nextUse2["nextUse"]
    nextUse2 --> UseN["..."]
    Use1 --> user1["user:<br/>IRInst*"]
    Use2 --> user2["user:<br/>IRInst*"]
```

This structure enables efficient def-use queries and transformations during later passes [source/slang/slang-ir.cpp:136-180](). Decorations (`IRDecoration`s) provide metadata and instructions annotations [source/slang/slang-ir-insts.h:35-40]().

Sources:  
[source/slang/slang-ir.cpp:1-280](), [source/slang/slang-ir-insts.h:1-218]()

---

## IR Lowering: AST to IR Translation

The front-end typed AST is lowered to the SSA-form IR by traversing declarations, statements, and expressions and emitting IR instructions.

### Lowering Context

The `IRGenContext` class tracks the current insertion point in the IR and holds context objects needed for lowering, such as `ASTBuilder*` and `IRBuilder*` [source/slang/slang-lower-to-ir.cpp:52-83]().

```mermaid
flowchart TD
    IRGenContext["IRGenContext<br/>(main context)"] --> astBuilder["astBuilder:<br/>ASTBuilder*"]
    IRGenContext --> shared["shared:<br/>SharedIRGenContext*"]
    IRGenContext --> env["env:<br/>IRGenEnv*"]
    IRGenContext --> irBuilder["irBuilder:<br/>IRBuilder*"]
    IRGenContext --> thisVal["thisVal:<br/>LoweredValInfo"]
```

### LoweredValInfo Value Flavors

Because Slang supports complex l-values like swizzles and subscripts, lowering expressions returns a `LoweredValInfo` rather than a single IR value pointer. This struct tracks the flavor of value it represents, such as simple r-value, pointer l-value, bound member, or subscripts [source/slang/slang-lower-to-ir.cpp:120-170]():

```mermaid
flowchart TD
    LoweredValInfo["LoweredValInfo"] --> Flavor["Flavor enum"]
    Flavor --> None["None<br/>(no value)"]
    Flavor --> Simple["Simple<br/>(IRInst* val)"]
    Flavor --> Ptr["Ptr<br/>(pointer to l-value)"]
    Flavor --> BoundMember["BoundMember<br/>(Member + this object)"]
    Flavor --> Subscript["Subscript<br/>(SubscriptDecl ref)"]
    Flavor --> BoundStorage["BoundStorage<br/>(property/subscript + args)"]
    Flavor --> SwizzledLValue["SwizzledLValue<br/>(base + element indices)"]
    Flavor --> ExtractedExistential["ExtractedExistential<br/>(extracted value + witness)"]
```

Lowering handles both r-values and l-values, including splitting types not representable natively in the IR, such as mixed ordinary/resource structs or complex l-values [source/slang/slang-lower-to-ir.cpp:66-81]().

Sources:  
[source/slang/slang-lower-to-ir.cpp:52-203]()

---

## IR Transformation and Optimization

Once the IR is generated, it undergoes a series of transformation and optimization passes. These improve performance, legalize constructs for target backends, and prepare the IR for specialization and code emission.

### Pass Phases and Examples

```mermaid
flowchart LR
    subgraph Early["Early Passes"]
        Link["linkIR()<br/>source/slang/slang-lower-to-ir.cpp"]
        Inline["Early Inlining"]
        Generic["Lower Generics"]
    end
    
    subgraph Middle["Middle Passes"]
        SCCP["performSCCP()<br/>Sparse Conditional Constant Propagation"]
        DCE["eliminateDeadCode()"]
        SSA["constructSSA()"]
        Spec["specializeIRForEntryPoint()"]
    end
    
    subgraph Late["Late/Target Passes"]
        Legal["Target Legalization Passes"]
        GLSL["GLSL Legalization"]
        SPIRV["SPIR-V Legalization"]
        TypeLegal["Type Legalization"]
    end
    
    Early --> Middle
    Middle --> Late
```

Common passes include:  
- `performSCCP()` for constant propagation [source/slang/slang-lower-to-ir.cpp:33]()  
- Dead code elimination (DCE) [source/slang/slang-lower-to-ir.cpp:18]()  
- SSA construction and simplification  
- Backend-specific legalization for SPIR-V, GLSL, etc. [source/slang/slang-emit-spirv.cpp:1-160](), [source/slang/slang-emit.cpp:1-171]()

Sources:  
[source/slang/slang-lower-to-ir.cpp:1-47](), [source/slang/slang-emit.cpp:1-171]()

---

## Code Generation Backends

The backend generates target-specific output code from the optimized IR. The architecture uses a common emitter interface with subclasses per target language or binary format.

### Emitter Class Hierarchy

Key code generation classes are organized as follows [source/slang/slang-emit-c-like.cpp:104-118](), [source/slang/slang-emit-spirv.cpp:120-135]():

```mermaid
flowchart TD
    SourceEmitterBase["SourceEmitterBase"]
    SourceEmitterBase --> CLikeSourceEmitter["CLikeSourceEmitter<br/>source/slang/slang-emit-c-like.cpp:104-118"]
    SourceEmitterBase --> SPIRVEmitContext["SPIRVEmitContext<br/>source/slang/slang-emit-spirv.cpp:120-135"]
    
    CLikeSourceEmitter --> GLSLSourceEmitter["GLSLSourceEmitter<br/>source/slang/slang-emit-glsl.cpp"]
    CLikeSourceEmitter --> HLSLSourceEmitter["HLSLSourceEmitter<br/>source/slang/slang-emit-hlsl.cpp"]
    CLikeSourceEmitter --> CPPSourceEmitter["CPPSourceEmitter<br/>source/slang/slang-emit-cpp.cpp"]
    CLikeSourceEmitter --> MetalSourceEmitter["MetalSourceEmitter<br/>source/slang/slang-emit-metal.cpp"]
    CLikeSourceEmitter --> WGSLSourceEmitter["WGSLSourceEmitter<br/>source/slang/slang-emit-wgsl.cpp"]
```

### SPIR-V Module Generation

The SPIR-V backend uses `SPIRVEmitContext` to organize instructions into logically ordered sections mandated by the SPIR-V spec, including capabilities, entry points, debug info, types, variables, and functions [source/slang/slang-emit-spirv.cpp:77-94]().

```mermaid
flowchart TD
    SpvLogicalSectionID["SpvLogicalSectionID<br/>source/slang/slang-emit-spirv.cpp:77-94"] --> Capabilities["Capabilities"]
    SpvLogicalSectionID --> Extensions["Extensions"]
    SpvLogicalSectionID --> MemoryModel["MemoryModel"]
    SpvLogicalSectionID --> EntryPoints["EntryPoints"]
    SpvLogicalSectionID --> DebugNames["DebugNames"]
    SpvLogicalSectionID --> ConstantsAndTypes["ConstantsAndTypes"]
    SpvLogicalSectionID --> GlobalVariables["GlobalVariables"]
    SpvLogicalSectionID --> FunctionDefinitions["FunctionDefinitions"]
```

SPIR-V instructions are represented in an intermediate linked structure (`SpvInst`) that aids with ordering and modularization [source/slang/slang-emit-spirv.cpp:115-132]().

Sources:  
[source/slang/slang-emit-spirv.cpp:1-160](), [source/slang/slang-emit.cpp:1-171](), [source/slang/slang-emit-c-like.cpp:104-118]()

---

## Compilation Session Management

Slang’s compilation state and procedures are managed by a session system that establishes contexts for modules, types, and program layouts.

### Session Hierarchy and Program Layout

The session system defines:  
- **GlobalSession**: compiler-wide state and shared resources  
- **ISession/IModule/IComponentType**: abstraction of compilation contexts, modules, and composed program entities  
- **ProgramLayout**: resource binding layout information for entry points [source/slang/slang-emit.cpp:158-171]()

Entry points’ profiles and target capabilities are resolved by combining module, program, and target constraints to determine the effective compilation configuration.

Sources:  
[source/slang/slang-emit.cpp:1-171]()

---

This parent page outlines the major components of the Slang shader compiler architecture. Each stage and subsystem is covered in depth across its respective child pages, as listed below:

- [Front-End: Parsing & AST Construction](#2.1)  
- [Semantic Analysis & Type Checking](#2.2)  
- [Intermediate Representation (IR)](#2.3)  
- [IR Lowering & Value Translation](#2.4)  
- [IR Transformations & Optimization](#2.5)  
- [Code Generation Backends](#2.6)  
- [Slang VM & Bytecode Interpreter](#2.7)  

For deeper technical details of each subsystem, please refer to the corresponding pages.

---

Sources:  
[source/slang/slang-lower-to-ir.cpp](), [source/slang/slang-check-decl.cpp](), [source/slang/slang-check-expr.cpp](), [source/slang/slang-parser.cpp](), [source/slang/slang-ir.cpp](), [source/slang/slang-ir-insts.h](), [source/slang/slang-emit-spirv.cpp](), [source/slang/slang-emit.cpp](), [source/slang/slang-emit-c-like.cpp]()

---

