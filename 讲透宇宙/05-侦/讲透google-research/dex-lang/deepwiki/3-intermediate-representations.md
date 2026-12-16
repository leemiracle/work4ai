<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 3 Intermediate Representations · fetched 2026-11-24 -->

# Intermediate Representations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Builder.hs](src/lib/Builder.hs)
- [src/lib/CheapReduction.hs](src/lib/CheapReduction.hs)
- [src/lib/CheckType.hs](src/lib/CheckType.hs)
- [src/lib/Core.hs](src/lib/Core.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/Linearize.hs](src/lib/Linearize.hs)
- [src/lib/Name.hs](src/lib/Name.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/QueryType.hs](src/lib/QueryType.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)
- [src/lib/Transpose.hs](src/lib/Transpose.hs)
- [src/lib/Types/Core.hs](src/lib/Types/Core.hs)

</details>



This document provides an overview of Dex's intermediate representations (IRs), which are the different forms that code takes as it progresses through the compilation pipeline. These IRs serve as the backbone of the compiler's architecture, enabling type checking, optimization, automatic differentiation, and code generation. For details about specific transformations between IRs, see [Compiler Pipeline](#2).

## Overview of Dex's IR System

Dex uses three main intermediate representations that progressively lower the level of abstraction from a high-level functional language to low-level imperative code:

1. **CoreIR**: The high-level typed representation produced after type inference, supporting first-class functions and effects
2. **SimpIR**: A simplified representation that eliminates first-class functions and prepares for lower-level operations 
3. **ImpIR**: An imperative representation focused on memory operations and control flow, used for code generation

```mermaid
flowchart TB
    subgraph "Compilation Pipeline"
        direction TB
        Source["Source Code (.dx)"] --> Parser["Parser"]
        Parser --> TypeInference["Type Inference (Inference.hs)"]
        TypeInference --> CoreIR["CoreIR"]
        CoreIR --> Simplification["Simplification (Simplify.hs)"]
        Simplification --> SimpIR["SimpIR"]
        SimpIR --> Lowering["Lowering (Imp.hs)"]
        Lowering --> ImpIR["ImpIR"]
        ImpIR --> CodeGen["Code Generation (ImpToLLVM.hs)"]
        CodeGen --> LLVM["LLVM IR"]
    end
    
    subgraph "Automatic Differentiation"
        SimpIR -- "Linearize.hs" --> SimpIR
        SimpIR -- "Transpose.hs" --> SimpIR
    end
    
    style CoreIR fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SimpIR fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ImpIR fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/lib/Inference.hs:1-587](). [src/lib/Simplify.hs:1-60](). [src/lib/Imp.hs:1-75]().

## CoreIR

CoreIR is the first IR in the compilation pipeline, produced by the type inference phase. It provides a typed representation of the program that maintains high-level language features.

### Key Characteristics

- **First-class functions**: Supports lambda expressions and function application
- **Rich type system**: Includes dependent types, sum types, product types
- **Effect tracking**: Tracks computational effects (State, IO, Exception)
- **Dictionary passing**: Handles type classes through dictionary passing

### Core Data Structures

```mermaid
classDiagram
    class "Atom CoreIR" {
        Con(Con CoreIR)
        Stuck(Type CoreIR, Stuck CoreIR)
    }
    
    class "Type CoreIR" {
        TyCon(TyCon CoreIR)
        StuckTy(CType, CStuck)
    }
    
    class "Expr CoreIR" {
        Block(EffTy CoreIR, Block CoreIR)
        App(EffTy CoreIR, CAtom, [CAtom])
        Case(Atom CoreIR, [Alt CoreIR], EffTy CoreIR)
        Atom(Atom CoreIR)
        PrimOp(PrimOp CoreIR)
        ...
    }
    
    class "EffTy CoreIR" {
        EffTy(EffectRow CoreIR, Type CoreIR)
    }
    
    "Atom CoreIR" --> "Type CoreIR" : has type
    "Expr CoreIR" --> "Atom CoreIR" : contains
    "Expr CoreIR" --> "EffTy CoreIR" : contains
```

Sources: [src/lib/Types/Core.hs:37-78](). [src/lib/Types/Core.hs:112-138]().

### Key Components

1. **Atoms**: Core values (literals, functions, products, etc.)
2. **Types**: Type representations including base types, functions, etc.
3. **Expressions**: Program operations (application, case analysis, etc.)
4. **Effect Types**: Types decorated with effect information

CoreIR is designed to be a faithful representation of the source program with all type information preserved, making it suitable for type checking and high-level optimizations.

Sources: [src/lib/Types/Core.hs:38-78](). [src/lib/Types/Core.hs:112-138](). [src/lib/CheckType.hs:87-95]().

## SimpIR

SimpIR (Simplified IR) eliminates first-class functions and other high-level constructs, moving the program representation closer to imperative code.

### Key Characteristics

- **No first-class functions**: Functions are specialized and defunctionalized
- **Simplified effect handling**: Effects are made explicit
- **Linearized operations**: Support for automatic differentiation
- **Explicit memory operations**: References and memory access are made explicit

### Transformation from CoreIR

The transformation from CoreIR to SimpIR primarily involves:

1. **Function inlining**: First-class functions are inlined at their use sites
2. **Function specialization**: Non-inlined functions are specialized to first-order
3. **Effect elaboration**: Effects are transformed into explicit operations
4. **Peephole optimizations**: Local optimizations like constant folding

```mermaid
flowchart LR
    subgraph "CoreIR"
        CExpr["λx. λy. x + y"]
        CApp["f 3 4"]
    end
    
    subgraph "SimpIR"
        SExpr["Specialized or Inlined Functions"]
        SOps["Explicit Operations"]
    end
    
    CExpr --> SExpr
    CApp --> SOps
    
    style SExpr fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SOps fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/lib/Simplify.hs:38-60](). [src/lib/Simplify.hs:363-401]().

### Automatic Differentiation

SimpIR is the level at which automatic differentiation is implemented:

1. **Forward-mode AD (Linearize)**: Implemented as a transformation on SimpIR
2. **Reverse-mode AD (Transpose)**: Implemented as a transformation on SimpIR

These transformations produce new SimpIR expressions that compute derivatives.

Sources: [src/lib/Linearize.hs:46-111](). [src/lib/Transpose.hs:27-56]().

## ImpIR

ImpIR (Imperative IR) is the lowest-level IR, providing an imperative representation focused on memory operations and control flow.

### Key Characteristics

- **Explicit memory management**: Buffer allocation, deallocation, addressing
- **Imperative control flow**: Loops, conditionals, and sequential operations
- **Low-level operations**: Arithmetic, buffer manipulation, etc.
- **Direct correspondence to machine operations**: Maps closely to hardware capabilities

### Data Structures

```mermaid
classDiagram
    class "IExpr" {
        IBinOp(BinOp, IExpr, IExpr)
        IUnOp(UnOp, IExpr)
        ILitVal(LitVal)
        IRef(IExpr)
        ...
    }
    
    class "IType" {
        Scalar(ScalarBaseType)
        PtrType(AddrSpace, IType)
        ...
    }
    
    class "ImpDecl" {
        ImpLet(Nest IBinder, ImpInstr)
        ...
    }
    
    class "Buffer Abstraction" {
        BufferType
        BufferElementType
        IndexStructure
    }
    
    "IExpr" --> "IType" : has type
    "ImpDecl" --> "IExpr" : contains
    "IExpr" --> "Buffer Abstraction" : uses
```

Sources: [src/lib/Imp.hs:165-224](). [src/lib/Imp.hs:583-685]().

### Memory Model

A key aspect of ImpIR is its explicit memory model:

1. **Destinations (Dest)**: Locations where values are stored
2. **References**: Pointers to memory locations
3. **Buffers**: Contiguous memory regions
4. **Indexing**: Explicit addressing into buffers

```mermaid
flowchart TB
    subgraph "Memory Abstraction in ImpIR"
        Dest["Dest
        - Location for storing values
        - Has type and memory tree"]
        
        BufferType["BufferType
        - Index structure
        - Element type"]
        
        IExpr["IExpr
        - Concrete values
        - References to memory"]
        
        Dest --- BufferType
        Dest --- IExpr
    end
```

Sources: [src/lib/Imp.hs:583-685](). [src/lib/Types/Imp.hs]().

### Transformation from SimpIR to ImpIR

The lowering process from SimpIR to ImpIR involves:

1. **Memory allocation**: Explicit buffer allocation for data structures
2. **Control flow translation**: Converting functional constructs to imperative ones
3. **Effect realization**: Making effects concrete as operations
4. **Reference handling**: Explicit management of references and pointers

Sources: [src/lib/Imp.hs:49-76](). [src/lib/Imp.hs:270-325]().

## IR Design for Automatic Differentiation

Dex's IRs are specifically designed to support automatic differentiation (AD) as a first-class compiler feature. This is implemented through two key transformations on SimpIR:

### Linearize (Forward-mode AD)

The `linearize` function transforms a SimpIR lambda expression into a new SimpIR expression that computes both the original function and its derivative:

```mermaid
flowchart LR
    LamExpr["LamExpr SimpIR"] --> Linearize["linearize
    (src/lib/Linearize.hs)"]
    Linearize --> PairResult["Pair of:
    - Original result
    - Derivative"]
```

The transformation tracks "active" variables (those that contribute to derivatives) and builds tangent expressions for them.

Sources: [src/lib/Linearize.hs:57-86](). [src/lib/Linearize.hs:163-174]().

### Transpose (Reverse-mode AD)

The `transpose` function transforms a SimpIR lambda expression into its adjoint, which computes the reverse-mode derivative:

```mermaid
flowchart LR
    LamExpr["LamExpr SimpIR"] --> CT["Cotangent"] --> Transpose["transpose
    (src/lib/Transpose.hs)"]
    Transpose --> Result["Adjoint function"]
```

The transformation uses a monadic approach with accumulators to build the adjoint function that propagates derivatives backward.

Sources: [src/lib/Transpose.hs:27-35](). [src/lib/Transpose.hs:89-113]().

## IR Representation Equivalence

Each IR has equivalence relationships with the others, allowing for transformation between them:

| Transformation | Purpose | Implementation |
|----------------|---------|----------------|
| CoreIR → SimpIR | Eliminate first-class functions | `simplifyTopFunction`, `simplifyTopBlock` in Simplify.hs |
| SimpIR → ImpIR | Convert to imperative form | `toImpFunction` in Imp.hs |
| SimpIR ↔ CoreIR | Allow interoperability | `liftSimpAtom`, `repValAtom` |
| CoreIR/SimpIR ⟲ | Automatic differentiation | `linearize`, `transpose` |

Sources: [src/lib/Simplify.hs:326-335](). [src/lib/Imp.hs:49-76](). [src/lib/CheapReduction.hs:212-241]().

## Memory Representation Across IRs

The representation of memory and values changes significantly across the IRs:

```mermaid
flowchart TB
    subgraph "CoreIR"
        CVal["Values
        - First-class functions
        - Dependent pairs
        - Sum/product types"]
        
        CRef["References
        - Abstract references
        - Effect-tracked access"]
    end
    
    subgraph "SimpIR"
        SVal["Values
        - No first-class functions
        - Explicit data structures"]
        
        SRef["References
        - Explicit reference types
        - Region-based allocation"]
    end
    
    subgraph "ImpIR"
        IVal["Values
        - Raw scalar values
        - Trees of scalars"]
        
        IBuf["Buffers
        - Explicit allocation
        - Pointer arithmetic
        - Buffer types with indices"]
    end
    
    CVal --> SVal --> IVal
    CRef --> SRef --> IBuf
```

Sources: [src/lib/Types/Core.hs:37-91](). [src/lib/Imp.hs:583-685]().

## Conclusion

Dex's intermediate representations form a carefully designed progression from high-level functional code to low-level imperative code. The three main IRs—CoreIR, SimpIR, and ImpIR—each serve distinct purposes in the compilation pipeline, enabling type checking, optimization, automatic differentiation, and efficient code generation.

The IR system is a key component of Dex's architecture, allowing it to combine the expressiveness of a high-level functional language with the performance of low-level compiled code. For more details on how these IRs are processed through the compilation pipeline, see [Compiler Pipeline](#2).

---

