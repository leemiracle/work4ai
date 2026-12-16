<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 6 IR Canonicalization · fetched 2026-11-16 -->

# IR Canonicalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/ABI/DefaultFunctionPrototype.h](include/revng/ABI/DefaultFunctionPrototype.h)
- [include/revng/ABI/ModelHelpers.h](include/revng/ABI/ModelHelpers.h)
- [include/revng/LocalVariables/LocalVariableBuilder.h](include/revng/LocalVariables/LocalVariableBuilder.h)
- [include/revng/LocalVariables/LocalVariableHelpers.h](include/revng/LocalVariables/LocalVariableHelpers.h)
- [include/revng/LocalVariables/Statements.h](include/revng/LocalVariables/Statements.h)
- [include/revng/Model/FunctionTags.h](include/revng/Model/FunctionTags.h)
- [lib/ABI/DefaultFunctionPrototype.cpp](lib/ABI/DefaultFunctionPrototype.cpp)
- [lib/ABI/ModelHelpers.cpp](lib/ABI/ModelHelpers.cpp)
- [lib/Canonicalize/SwitchToStatements.cpp](lib/Canonicalize/SwitchToStatements.cpp)
- [lib/LocalVariables/CMakeLists.txt](lib/LocalVariables/CMakeLists.txt)
- [lib/LocalVariables/LocalVariableBuilder.cpp](lib/LocalVariables/LocalVariableBuilder.cpp)
- [lib/LocalVariables/Statements.cpp](lib/LocalVariables/Statements.cpp)
- [lib/Model/FunctionTags.cpp](lib/Model/FunctionTags.cpp)

</details>



IR Canonicalization is the process of transforming LLVM IR from a function-level, low-level representation into a canonical, decompilation-friendly form. This stage bridges the gap between ABI-compliant LLVM functions and the high-level C-like constructs needed for final code generation and emission. The canonicalization subsystem handles local variable allocation, stack organization, model-aware annotations, scalar analyses, and control flow restructuring.

As a parent page, this document provides a high-level overview of the canonicalization phases. For deep technical details, see the respective child pages linked below.

## Canonicalization Pipeline Overview

The IR Canonicalization pipeline transforms LLVM IR through multiple interconnected phases:

```mermaid
graph TB
    subgraph "Input"
        FUNCS["Function IR
        CSVs promoted
        ABI-compliant"]
    end
    
    subgraph "Stack Management"
        STACK["Stack Management
        Child 6.2"]
    end
    
    subgraph "Model Integration"
        MODEL["Model-Aware Ops & Tags
        Child 6.3"]
    end
    
    subgraph "Scalar & Types"
        TYPES["Type Shrinking & Analyses
        Child 6.4"]
    end
    
    subgraph "Statement Form & Vars"
        VARS["Local Variables & Statements
        Child 6.1"]
    end
    
    subgraph "Control Flow"
        CFG["Control Flow Restructuring
        Child 6.5"]
    end
    
    subgraph "Output"
        CANON["Canonical IR
        Ready for Clift"]
    end
    
    FUNCS --> STACK
    STACK --> MODEL
    MODEL --> TYPES
    TYPES --> VARS
    VARS --> CFG
    CFG --> CANON
```

**Purpose**: This pipeline systematically strips away lifting artifacts, promotes stack accesses, integrates binary model types, optimizes scalar expressions, and structures control flow into lexical scopes suitable for the Clift MLIR dialect and the C backend.

Sources: [lib/Canonicalize/SwitchToStatements.cpp:53-56](), [lib/Model/FunctionTags.cpp:118-125]()

---

## 6.1 Local Variables and Statement Form

The local variables and statement form phase prepares the IR for C-like code generation by eliminating SSA constructs, converting explicit loads and stores into assignments and copies, and organizing allocations via helper utilities such as `LocalVariableBuilder`.

For complete details, see [Local Variables and Statement Form](#6.1).

Sources: [include/revng/LocalVariables/LocalVariableBuilder.h:58-173](), [lib/LocalVariables/LocalVariableBuilder.cpp:50-107]()

---

## 6.2 Stack Management

Stack management canonicalizes stack pointer handling by promoting global stack pointer variables into function-local allocas, detecting stack frame sizes, and segregating stack memory accesses into distinct regions (stack frame, incoming arguments, and outgoing call arguments).

For complete details, see [Stack Management](#6.2).

Sources: [include/revng/LocalVariables/LocalVariableHelpers.h:14-22](), [lib/Model/FunctionTags.cpp:120-122]()

---

## 6.3 Model-Aware Operations and FunctionTags

This phase enriches the IR with domain-specific metadata using `FunctionTags`, opaque function pools (such as `OpaqueExtractValue` and `SegmentGlobalGetter`), and segment references. These constructs prevent premature LLVM optimizations and preserve high-level semantic intent throughout lowering and analysis.

For complete details, see [Model-Aware Operations and FunctionTags](#6.3).

Sources: [lib/Model/FunctionTags.cpp:39-116](), [include/revng/Model/FunctionTags.h:38-66]()

---

## 6.4 Type Shrinking and Scalar Analyses

Scalar analyses and type shrinking optimize integer widths and liveness properties across the IR. Components such as `BitLiveness` and `TypeShrinking` use monotone frameworks to infer minimal required bit widths and remove redundant operations.

For complete details, see [Type Shrinking and Scalar Analyses](#6.4).

Sources: [lib/Canonicalize/SwitchToStatements.cpp:56-57]()

---

## 6.5 Control Flow Restructuring

Control flow restructuring transforms arbitrary unstructured CFGs into well-nested scope graphs and structural regions. Passes like `RestructureCFG`, `DAGify`, and `EnforceSingleExit` organize basic blocks into hierarchies of loops, conditionals, and sequential blocks required by structured C emission.

For complete details, see [Control Flow Restructuring](#6.5).

Sources: [lib/Canonicalize/SwitchToStatements.cpp:18-22]()

---

