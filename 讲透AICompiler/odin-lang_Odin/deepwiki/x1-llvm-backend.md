<!-- source: DeepWiki mcp.deepwiki.com · repo odin-lang/Odin · extra page LLVM Backend · fetched 2026-11-17 -->

# LLVM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/builtin/builtin.odin](base/builtin/builtin.odin)
- [base/intrinsics/intrinsics.odin](base/intrinsics/intrinsics.odin)
- [core/simd/simd.odin](core/simd/simd.odin)
- [src/check_builtin.cpp](src/check_builtin.cpp)
- [src/checker_builtin_procs.hpp](src/checker_builtin_procs.hpp)
- [src/llvm_backend.cpp](src/llvm_backend.cpp)
- [src/llvm_backend.hpp](src/llvm_backend.hpp)
- [src/llvm_backend_const.cpp](src/llvm_backend_const.cpp)
- [src/llvm_backend_expr.cpp](src/llvm_backend_expr.cpp)
- [src/llvm_backend_general.cpp](src/llvm_backend_general.cpp)
- [src/llvm_backend_proc.cpp](src/llvm_backend_proc.cpp)
- [src/llvm_backend_stmt.cpp](src/llvm_backend_stmt.cpp)
- [src/llvm_backend_type.cpp](src/llvm_backend_type.cpp)
- [src/llvm_backend_utility.cpp](src/llvm_backend_utility.cpp)

</details>



This page documents the LLVM Backend system in the Odin compiler, which transforms the Odin intermediate representation into LLVM IR (Intermediate Representation). The LLVM Backend is a critical component in the compilation pipeline, serving as the bridge between Odin's high-level language features and low-level machine code generation.

For information about the alternative backend, see [TB Backend](#2.2.2).

## Overview

The LLVM Backend takes typed abstract syntax trees (ASTs) from the Odin frontend and translates them into LLVM IR, which is then processed by LLVM's optimization and code generation pipeline to produce machine code. The backend handles various aspects of code generation, including type conversion, constant folding, memory layout, function calls, and platform-specific features.

```mermaid
flowchart TB
    subgraph "Odin Compiler"
        FE["Frontend (Parser, Type Checker)"]
        LLVM_BE["LLVM Backend"]
        
        FE -->|"Typed AST"| LLVM_BE
    end
    
    subgraph "LLVM Infrastructure"
        LLVM_IR["LLVM IR"]
        OPT["LLVM Optimization Passes"]
        CODEGEN["LLVM Code Generation"]
    end
    
    LLVM_BE -->|"Generates"| LLVM_IR
    LLVM_IR --> OPT
    OPT --> CODEGEN
    CODEGEN -->|"Object Files"| LINKER["Linker"]
    LINKER --> EXECUTABLE["Executable"]
```

Sources: [src/llvm_backend.hpp:59-66](), [src/llvm_backend.cpp:15-26]()

## Architecture

The LLVM Backend is comprised of several interrelated components that collectively transform Odin code into LLVM IR. The backend is integrated with LLVM through the LLVM-C API, which provides bindings to the core LLVM functionality.

```mermaid
classDiagram
    class lbGenerator {
        CheckerInfo* info
        PtrMap modules
        lbModule default_module
        MPSCQueue entities_to_correct_linkage
    }
    
    class lbModule {
        LLVMModuleRef mod
        LLVMContextRef ctx
        lbGenerator* gen
        PtrMap types
        PtrMap values
        StringMap members
        StringMap procedures
        Array procedures_to_generate
    }
    
    class lbProcedure {
        Entity* entity
        lbModule* module
        String name
        Type* type
        LLVMValueRef value
        LLVMBuilderRef builder
        lbAddr return_ptr
        Array defer_stmts
        Array blocks
    }
    
    class lbValue {
        LLVMValueRef value
        Type* type
    }
    
    class lbAddr {
        lbAddrKind kind
        lbValue addr
    }
    
    class lbBlock {
        LLVMBasicBlockRef block
        Scope* scope
        Array preds
        Array succs
    }
    
    lbGenerator "1" -- "*" lbModule : owns
    lbModule "1" -- "*" lbProcedure : contains
    lbProcedure "1" -- "*" lbBlock : contains
    lbProcedure --> lbValue : creates
    lbProcedure --> lbAddr : manages
```

Sources: [src/llvm_backend.hpp:70-386]()

### Core Components

1. **lbGenerator** - The top-level structure that manages the code generation process and holds references to all modules.
2. **lbModule** - Represents an LLVM module, which is a translation unit for code generation.
3. **lbProcedure** - Represents a procedure (function) and contains the state needed for generating its code.
4. **lbValue** - Pairs an LLVM value with its corresponding Odin type, simplifying type tracking.
5. **lbAddr** - Represents memory addresses with additional information about their nature (e.g., map elements, context, SIMD, etc.).
6. **lbBlock** - Represents a basic block in LLVM IR, which is a sequence of instructions with a single entry and exit.

Sources: [src/llvm_backend.hpp:70-255](), [src/llvm_backend_general.cpp:18-166]()

## Initialization and Setup

The LLVM Backend is initialized in a sequence of steps that prepare the necessary structures for code generation.

### Generator Initialization

The generator setup initializes the LLVM context, creates modules for packages, and prepares data structures for tracking entities and procedures.

```mermaid
sequenceDiagram
    participant C as "Compiler"
    participant G as "lbGenerator"
    participant M as "lbModule"
    participant LLVM as "LLVM API"
    
    C->>G: lb_init_generator(gen, c)
    G->>LLVM: Initialize LLVM infrastructure
    loop Each Package
        G->>M: lb_init_module(m, c)
        M->>LLVM: LLVMModuleCreateWithNameInContext()
        M->>LLVM: LLVMContextCreate()
        M->>M: Initialize maps and arrays
    end
    G->>G: Setup default module
```

Sources: [src/llvm_backend_general.cpp:116-177]()

### Module Setup

Each module is initialized with a module name, LLVM context, and data structures for tracking types, values, and procedures.

```
lb_init_module(m, c):
  1. Generate module name (from package/file name)
  2. Create LLVM context and module
  3. Setup debug metadata if debugging is enabled
  4. Initialize maps for types, values, procedures, etc.
  5. Create dummy builder for constant evaluation
```

Sources: [src/llvm_backend_general.cpp:18-114]()

## Type Management

The LLVM Backend must translate Odin's rich type system into LLVM's type system. This includes handling basic types, structs, arrays, slices, and more complex types like unions and polymorphic types.

### Type Conversion

The `lb_type` function is the core type conversion function that maps Odin types to LLVM types.

```
lb_type(module, type):
  1. Check for cached type
  2. Determine LLVM type based on Odin type kind:
     - Basic types → LLVM primitive types
     - Pointers → LLVM pointer types
     - Arrays → LLVM array types
     - Structs → LLVM struct types (handling field layout)
     - Unions → LLVM struct types with appropriate size
     - Procedures → LLVM function types
  3. Cache and return type
```

The backend also manages type information for runtime type reflection through the type information tables.

Sources: [src/llvm_backend_type.cpp:1-320]()

## Procedure Generation

Procedures (functions) are a fundamental unit of code generation in the LLVM Backend. The backend handles procedure creation, parameter passing, and body generation.

### Procedure Creation

```
lb_create_procedure(module, entity):
  1. Generate linkage name
  2. Create function type
  3. Add function to module
  4. Set linkage and calling convention
  5. Set function attributes (e.g., inline, noreturn)
  6. Setup debug information if needed
  7. Register procedure for code generation
```

Sources: [src/llvm_backend_proc.cpp:67-365]()

### Parameter Handling

The backend handles various parameter passing strategies based on the ABI and type characteristics:

- Value parameters (passed directly)
- Indirect parameters (passed by pointer)
- Context parameters (for closures)

Sources: [src/llvm_backend_proc.cpp:428-656]()

## Expression Code Generation

The LLVM Backend translates Odin expressions into LLVM IR instructions through a recursive process.

### Arithmetic Operations

Arithmetic operations on basic types are mapped to corresponding LLVM instructions:

```
lb_emit_arith(procedure, operation, lhs, rhs, type):
  1. Convert operands to same type if needed
  2. Based on operation and type:
     - For integers: LLVMBuildAdd, LLVMBuildSub, etc.
     - For floats: LLVMBuildFAdd, LLVMBuildFSub, etc.
     - For vectors: Vector versions of operations
     - For complex types: Component-wise operations
  3. Handle special cases (overflow, saturation, etc.)
```

The backend also implements SIMD operations through vector types and operations, with both software emulation and hardware-specific optimizations.

Sources: [src/llvm_backend_expr.cpp:102-424](), [src/llvm_backend_expr.cpp:496-570]()

### Control Flow

Logical expressions with short-circuit evaluation are handled specially:

```
lb_emit_logical_binary_expr(procedure, operation, left, right, type):
  1. Create blocks for right-hand side and result
  2. For AND: if left is false, skip right-hand side
  3. For OR: if left is true, skip right-hand side
  4. Build phi node to select result based on execution path
```

Sources: [src/llvm_backend_expr.cpp:3-99]()

## Statement Code Generation

Statements represent the control flow and effects in the program. The backend translates statements into appropriate LLVM IR sequences.

### Block Statements

Blocks introduce new scopes and contain sequences of statements:

```
lb_build_block_stmt(procedure, block_stmt):
  1. Open new scope
  2. Generate code for each statement in block
  3. Close scope (handling deferred statements)
```

Sources: [src/llvm_backend_stmt.cpp:726-737]()

### If Statements

If statements are translated to conditional branches:

```
lb_build_if_stmt(procedure, if_stmt):
  1. Create blocks for then, else, end
  2. Generate condition code
  3. Branch to then or else based on condition
  4. Generate code for then and else branches
  5. Jump to end block
```

Sources: [src/llvm_backend_stmt.cpp:739-793]()

### Loop Statements

Loops (for, while) are implemented using basic blocks and branches:

```
lb_build_for_stmt(procedure, for_stmt):
  1. Create loop header, body, done blocks
  2. Generate initialization code
  3. Generate condition check in header
  4. Branch to body or done based on condition
  5. Generate loop body code
  6. Generate update code
  7. Branch back to header
```

Sources: [src/llvm_backend_stmt.cpp:795-1030]()

## Memory Management

The LLVM Backend handles Odin's memory model, including stack allocations, heap allocations, and memory operations.

### Stack Allocations

Local variables are allocated on the stack:

```
lb_add_local(procedure, type, name, is_zero_init):
  1. Create alloca instruction in declaration block
  2. Set alignment based on type
  3. Initialize to zero if requested
  4. Return address wrapper
```

Sources: [src/llvm_backend_general.cpp:463-544]()

### Memory Operations

The backend provides various memory operations:

```
lb_mem_copy_non_overlapping(procedure, dst, src, len):
  - Use llvm.memcpy intrinsic

lb_mem_zero_ptr(procedure, ptr, type):
  - Use llvm.memset intrinsic for zeroing memory
```

Sources: [src/llvm_backend_proc.cpp:1-64](), [src/llvm_backend_utility.cpp:83-142]()

## Runtime Integration

The LLVM Backend integrates with the Odin runtime by generating calls to runtime functions for various operations.

```
lb_emit_runtime_call(procedure, name, args):
  1. Lookup runtime procedure by name
  2. Generate call instruction
  3. Return result
```

This enables support for dynamic features like type information, map operations, string handling, and more.

Sources: [src/llvm_backend.cpp:227-378](), [src/llvm_backend.cpp:790-937]()

## Optimization Support

The LLVM Backend leverages LLVM's powerful optimization infrastructure to improve the generated code.

```mermaid
flowchart LR
    IR["Generated LLVM IR"]
    MPM["Module Pass Manager"]
    FPM["Function Pass Manager"]
    
    subgraph "Function-Level Optimizations"
        InstCombine["Instruction Combining"]
        CFGSimplify["CFG Simplification"]
        SROA["SROA (Scalar Replacement of Aggregates)"]
        LoopOpt["Loop Optimizations"]
    end
    
    subgraph "Module-Level Optimizations"
        Inline["Function Inlining"]
        GVN["Global Value Numbering"]
        IPO["Interprocedural Optimizations"]
    end
    
    IR --> FPM
    IR --> MPM
    
    FPM --> InstCombine
    FPM --> CFGSimplify
    FPM --> SROA
    FPM --> LoopOpt
    
    MPM --> Inline
    MPM --> GVN
    MPM --> IPO
    
    InstCombine & CFGSimplify & SROA & LoopOpt --> OptIR["Optimized IR (Function)"]
    Inline & GVN & IPO --> OptIR2["Optimized IR (Module)"]
```

The backend configures optimization passes based on the requested optimization level and specific requirements of Odin code.

Sources: [src/llvm_backend.hpp:53-66]()

## Platform-Specific Features

The LLVM Backend supports various target platforms with specialized features.

### Target Selection

The backend selects appropriate target features based on the compilation target:

```
get_default_microarchitecture():
  - For amd64: "x86-64-v2" (default, Nehalem-level features)
  - For riscv64: "generic-rv64"
  - etc.

get_default_features():
  - Platform-specific feature selection
  - For RISC-V: add necessary extensions (64bit,a,c,d,f,m,...)
```

Sources: [src/llvm_backend.cpp:27-99]()

### ABI Handling

The backend implements platform-specific ABI requirements for function calls and data layout:

- Parameter passing (by value, by reference)
- Return value handling (direct, via pointer)
- Structure field layout and alignment

Sources: [src/llvm_backend_abi.cpp]()

## Advanced Features

### SIMD Support

The LLVM Backend provides robust support for SIMD (Single Instruction, Multiple Data) operations through vector types:

```
lb_emit_arith_matrix(procedure, operation, lhs, rhs, type):
  1. Check if operation can use SIMD
  2. Convert operands to vectors if possible
  3. Use SIMD instructions for computation
  4. Fall back to scalar operations if needed
```

The backend can convert compatible Odin array operations to SIMD vector operations for improved performance on supported hardware.

Sources: [src/llvm_backend_expr.cpp:286-424](), [core/simd/simd.odin:1-92]()

### Atomic Operations

The backend implements atomic operations for concurrent programming:

```
lb_emit_atomic_op(procedure, operation, address, operand, memory_order):
  1. Generate appropriate atomic instruction (load, store, rmw)
  2. Apply memory ordering constraints
  3. Return result
```

These operations correspond to Odin's intrinsic atomic functions and provide memory model guarantees.

Sources: [src/check_builtin.cpp:393-421](), [base/intrinsics/intrinsics.odin:85-97]()

## Conclusion

The LLVM Backend is a sophisticated component of the Odin compiler that leverages LLVM's infrastructure to generate efficient machine code. It handles the complex task of bridging Odin's high-level semantics with low-level execution models, providing a balance of performance, portability, and feature support.

The backend's modular design allows it to evolve with both Odin's language features and LLVM's capabilities, ensuring that Odin programs can benefit from cutting-edge compiler technology.

---

