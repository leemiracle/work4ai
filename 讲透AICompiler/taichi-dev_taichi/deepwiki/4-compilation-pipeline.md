<!-- source: DeepWiki mcp.deepwiki.com · repo taichi-dev/taichi · page 4 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/inc/statements.inc.h](taichi/inc/statements.inc.h)
- [taichi/ir/expr.cpp](taichi/ir/expr.cpp)
- [taichi/ir/expr.h](taichi/ir/expr.h)
- [taichi/ir/expression.h](taichi/ir/expression.h)
- [taichi/ir/frontend_ir.cpp](taichi/ir/frontend_ir.cpp)
- [taichi/ir/frontend_ir.h](taichi/ir/frontend_ir.h)
- [taichi/ir/ir.cpp](taichi/ir/ir.cpp)
- [taichi/ir/ir.h](taichi/ir/ir.h)
- [taichi/ir/statements.cpp](taichi/ir/statements.cpp)
- [taichi/ir/statements.h](taichi/ir/statements.h)
- [taichi/ir/transforms.h](taichi/ir/transforms.h)
- [taichi/program/compile_config.cpp](taichi/program/compile_config.cpp)
- [taichi/program/compile_config.h](taichi/program/compile_config.h)
- [taichi/python/export_lang.cpp](taichi/python/export_lang.cpp)
- [taichi/transforms/compile_to_offloads.cpp](taichi/transforms/compile_to_offloads.cpp)
- [taichi/transforms/ir_printer.cpp](taichi/transforms/ir_printer.cpp)
- [taichi/transforms/lower_ast.cpp](taichi/transforms/lower_ast.cpp)
- [taichi/transforms/offload.cpp](taichi/transforms/offload.cpp)
- [taichi/transforms/scalarize.cpp](taichi/transforms/scalarize.cpp)
- [taichi/transforms/simplify.cpp](taichi/transforms/simplify.cpp)
- [taichi/transforms/type_check.cpp](taichi/transforms/type_check.cpp)
- [tests/cpp/ir/frontend_type_inference_test.cpp](tests/cpp/ir/frontend_type_inference_test.cpp)
- [tests/cpp/transforms/half2_vectorization_test.cpp](tests/cpp/transforms/half2_vectorization_test.cpp)
- [tests/cpp/transforms/scalarize_test.cpp](tests/cpp/transforms/scalarize_test.cpp)
- [tests/python/test_get_external_tensor_shape.py](tests/python/test_get_external_tensor_shape.py)
- [tests/python/test_matrix.py](tests/python/test_matrix.py)
- [tests/python/test_mpm88.py](tests/python/test_mpm88.py)
- [tests/python/test_type_check.py](tests/python/test_type_check.py)

</details>



This document explains the compilation pipeline in Taichi, which transforms Python code into executable kernels for various backends. The pipeline consists of multiple stages that progressively lower high-level Taichi code into optimized, device-specific code.

For information about specific backend implementations, see [Backend Systems](#5).

## Overview of the Compilation Process

Taichi's compilation pipeline transforms Python code decorated with `@ti.kernel` into optimized code that can run on various hardware backends. The process involves several key stages:

```mermaid
flowchart TD
    subgraph "Python Code"
        PY["Python with @ti.kernel"]
    end

    subgraph "Frontend IR"
        AST["Python AST"]
        FIR["Frontend IR"]
    end

    subgraph "Core IR"
        CIR["Core IR (SSA Form)"]
        OPT["IR Optimization Passes"]
    end

    subgraph "Backend-Specific"
        OFF["Offloaded Tasks"]
        LLVM["LLVM IR (CPU/CUDA)"]
        SPIRV["SPIRV (Vulkan/Metal)"]
        EXE["Executable Code"]
    end

    PY --> AST
    AST --> FIR
    FIR --> CIR
    CIR --> OPT
    OPT --> OFF
    OFF --> LLVM
    OFF --> SPIRV
    LLVM --> EXE
    SPIRV --> EXE
```

Sources: [taichi/transforms/compile_to_offloads.cpp:16-334](), [taichi/ir/frontend_ir.cpp:1-855](), [taichi/python/export_lang.cpp:1-100]()

## Frontend Processing

When a Taichi kernel is invoked, the Python code is first processed by the frontend:

1. **AST Transformation**: The Python AST is captured and transformed into Taichi's frontend IR
2. **Type Checking**: Types are inferred and checked for consistency
3. **Frontend IR Construction**: A tree-like structure representing the program is built

```mermaid
flowchart LR
    subgraph "Python Code"
        PY_KERNEL["@ti.kernel def func()"]
    end

    subgraph "AST Processing"
        PY_AST["Python AST"]
        TRANSFORM["AST Transformer"]
    end

    subgraph "Frontend IR"
        FIR_STMTS["Frontend Statements
        - FrontendForStmt
        - FrontendIfStmt
        - FrontendAssignStmt"]
        FIR_EXPRS["Frontend Expressions
        - BinaryOpExpression
        - UnaryOpExpression
        - FieldExpression"]
    end

    PY_KERNEL --> PY_AST
    PY_AST --> TRANSFORM
    TRANSFORM --> FIR_STMTS
    TRANSFORM --> FIR_EXPRS
```

Sources: [taichi/ir/frontend_ir.h:15-768](), [taichi/python/export_lang.cpp:298-351]()

### Frontend IR

The Frontend IR consists of high-level statements and expressions that closely mirror the structure of the original Python code. Key components include:

- **Statements**: `FrontendForStmt`, `FrontendIfStmt`, `FrontendAssignStmt`, etc.
- **Expressions**: `BinaryOpExpression`, `UnaryOpExpression`, `FieldExpression`, etc.

Frontend IR nodes contain type information and debug information from the original Python code.

Sources: [taichi/ir/frontend_ir.h:36-768](), [taichi/ir/frontend_ir.cpp:26-855]()

## IR Lowering

The Frontend IR is then lowered to Core IR, which is in Static Single Assignment (SSA) form:

```mermaid
flowchart TD
    subgraph "Frontend IR"
        FIR["Frontend IR Tree"]
    end

    subgraph "Lowering Process"
        LOWER["lower_ast Transform"]
        TYPE_CHECK["frontend_type_check"]
    end

    subgraph "Core IR"
        SSA["SSA Form Statements"]
        ALLOCA["AllocaStmt"]
        BINARY["BinaryOpStmt"]
        UNARY["UnaryOpStmt"]
        GLOBAL["GlobalPtrStmt"]
        STORE["GlobalStoreStmt"]
        LOAD["GlobalLoadStmt"]
    end

    FIR --> TYPE_CHECK
    TYPE_CHECK --> LOWER
    LOWER --> SSA
    SSA --> ALLOCA
    SSA --> BINARY
    SSA --> UNARY
    SSA --> GLOBAL
    SSA --> STORE
    SSA --> LOAD
```

Sources: [taichi/transforms/lower_ast.cpp:31-656](), [taichi/transforms/compile_to_offloads.cpp:42-46](), [taichi/ir/statements.h:19-1000]()

### Core IR Structure

The Core IR is a flat list of statements in SSA form. Key statement types include:

- **AllocaStmt**: Allocates local variables
- **BinaryOpStmt/UnaryOpStmt**: Arithmetic and logical operations
- **GlobalPtrStmt**: Pointers to global data (fields)
- **GlobalLoadStmt/GlobalStoreStmt**: Memory operations
- **IfStmt/WhileStmt**: Control flow

Sources: [taichi/ir/statements.h:19-650](), [taichi/ir/ir.h:227-1000]()

## Type Checking and Inference

Taichi performs type checking and inference throughout the compilation pipeline:

1. **Frontend Type Checking**: Initial type inference during AST transformation
2. **Core IR Type Checking**: Rigorous type checking after lowering
3. **Type Promotion**: Automatic promotion of types in binary operations

```mermaid
flowchart LR
    subgraph "Type Checking Phases"
        FTC["Frontend Type Check"]
        CTC["Core IR Type Check"]
    end

    subgraph "Type Operations"
        INFER["Type Inference"]
        PROMOTE["Type Promotion"]
        CAST["Implicit/Explicit Casting"]
    end

    FTC --> INFER
    INFER --> PROMOTE
    PROMOTE --> CAST
    CAST --> CTC
```

Sources: [taichi/transforms/type_check.cpp:17-500](), [taichi/ir/frontend_ir.cpp:163-289](), [taichi/ir/frontend_ir.cpp:350-441]()

### Type Promotion Rules

Taichi follows specific rules for type promotion in binary operations:

- Integer + Float → Float
- Different precision levels are promoted to the higher precision
- Tensor operations follow element-wise promotion rules

Sources: [taichi/transforms/type_check.cpp:290-387](), [taichi/ir/frontend_ir.cpp:350-441]()

## IR Optimization Passes

After lowering, the Core IR undergoes multiple optimization passes:

```mermaid
flowchart TD
    subgraph "Core IR"
        IR["Initial Core IR"]
    end

    subgraph "Optimization Passes"
        CONST_FOLD["Constant Folding"]
        CSE["Common Subexpression Elimination"]
        SIMPLIFY["Algebraic Simplification"]
        LOOP_OPT["Loop Optimization"]
        VECTORIZE["Vectorization"]
    end

    subgraph "Optimized IR"
        OPT_IR["Optimized Core IR"]
    end

    IR --> CONST_FOLD
    CONST_FOLD --> CSE
    CSE --> SIMPLIFY
    SIMPLIFY --> LOOP_OPT
    LOOP_OPT --> VECTORIZE
    VECTORIZE --> OPT_IR
```

Sources: [taichi/transforms/compile_to_offloads.cpp:82-151](), [taichi/transforms/simplify.cpp:18-100](), [taichi/transforms/constant_fold.cpp]()

### Key Optimization Passes

- **Constant Folding**: Evaluates constant expressions at compile time
- **Common Subexpression Elimination**: Eliminates redundant computations
- **Algebraic Simplification**: Simplifies mathematical expressions
- **Loop Optimization**: Includes loop invariant code motion
- **Vectorization**: Transforms scalar operations into vector operations

Sources: [taichi/transforms/compile_to_offloads.cpp:82-151](), [taichi/transforms/simplify.cpp:18-100]()

## Offloading

The optimized IR is then transformed into offloaded tasks that can be executed on the target device:

```mermaid
flowchart TD
    subgraph "Optimized IR"
        OPT_IR["Optimized Core IR"]
    end

    subgraph "Offloading"
        OFFLOAD["Offload Transform"]
        TASK_SERIAL["Serial Tasks"]
        TASK_RANGE["Range-For Tasks"]
        TASK_STRUCT["Struct-For Tasks"]
    end

    subgraph "Backend Preparation"
        LOWER_ACCESS["Lower Access"]
        DEMOTE_ATOMIC["Demote Atomics"]
        THREAD_LOCAL["Make Thread Local"]
        BLOCK_LOCAL["Make Block Local"]
    end

    OPT_IR --> OFFLOAD
    OFFLOAD --> TASK_SERIAL
    OFFLOAD --> TASK_RANGE
    OFFLOAD --> TASK_STRUCT
    
    TASK_SERIAL --> LOWER_ACCESS
    TASK_RANGE --> LOWER_ACCESS
    TASK_STRUCT --> LOWER_ACCESS
    
    LOWER_ACCESS --> DEMOTE_ATOMIC
    DEMOTE_ATOMIC --> THREAD_LOCAL
    THREAD_LOCAL --> BLOCK_LOCAL
```

Sources: [taichi/transforms/offload.cpp:67-171](), [taichi/transforms/compile_to_offloads.cpp:139-151](), [taichi/transforms/compile_to_offloads.cpp:154-312]()

### Offloaded Task Types

- **Serial Tasks**: Sequential code blocks
- **Range-For Tasks**: Parallel loops over ranges
- **Struct-For Tasks**: Parallel loops over structured data (fields)

Each task type has specific properties that determine how it's executed on the target device.

Sources: [taichi/transforms/offload.cpp:67-171](), [taichi/ir/statements.h:1000-1100]()

## Backend Code Generation

The final stage is backend-specific code generation:

```mermaid
flowchart TD
    subgraph "Offloaded Tasks"
        TASKS["Offloaded Tasks"]
    end

    subgraph "Backend Selection"
        BACKEND["Backend Dispatcher"]
    end

    subgraph "LLVM-based Backends"
        LLVM_GEN["LLVM IR Generation"]
        CPU["CPU Codegen"]
        CUDA["CUDA Codegen"]
        AMDGPU["AMDGPU Codegen"]
    end

    subgraph "Graphics API Backends"
        SPIRV_GEN["SPIRV Generation"]
        VULKAN["Vulkan Codegen"]
        METAL["Metal Codegen"]
        OPENGL["OpenGL Codegen"]
    end

    TASKS --> BACKEND
    BACKEND --> LLVM_GEN
    BACKEND --> SPIRV_GEN
    
    LLVM_GEN --> CPU
    LLVM_GEN --> CUDA
    LLVM_GEN --> AMDGPU
    
    SPIRV_GEN --> VULKAN
    SPIRV_GEN --> METAL
    SPIRV_GEN --> OPENGL
```

Sources: [taichi/transforms/compile_to_offloads.cpp:314-334](), [taichi/program/compile_config.h:8-100]()

### Compilation Configuration

The compilation process is guided by the `CompileConfig` class, which contains various options:

| Option | Description |
|--------|-------------|
| `arch` | Target architecture (CPU, CUDA, Vulkan, etc.) |
| `debug` | Enable debug mode |
| `print_ir` | Print IR during compilation |
| `opt_level` | Optimization level |
| `advanced_optimization` | Enable advanced optimizations |
| `real_matrix_scalarize` | Scalarize matrix operations |
| `default_fp` | Default floating-point type |
| `default_ip` | Default integer type |

Sources: [taichi/program/compile_config.h:8-100](), [taichi/program/compile_config.cpp:9-40]()

## Complete Compilation Pipeline

The following diagram shows the complete compilation pipeline from Python code to executable code:

```mermaid
flowchart TD
    subgraph "Python Frontend"
        PY_CODE["Python Code with @ti.kernel"]
        AST_TRANS["AST Transformation"]
        FRONTEND_IR["Frontend IR"]
    end

    subgraph "IR Processing"
        LOWER_AST["Lower AST"]
        CORE_IR["Core IR (SSA Form)"]
        TYPE_CHECK["Type Checking"]
        SIMPLIFY1["Simplify I"]
        AUTO_DIFF["Auto Differentiation (Optional)"]
        SIMPLIFY2["Simplify II"]
        OFFLOAD["Offload to Tasks"]
        SIMPLIFY3["Simplify III"]
    end

    subgraph "Backend Preparation"
        DEMOTE["Demote Operations"]
        LOWER_ACCESS["Lower Access"]
        THREAD_LOCAL["Make Thread Local"]
        BLOCK_LOCAL["Make Block Local"]
        SCALARIZE["Scalarize"]
        FINAL_CHECK["Final Type Check"]
    end

    subgraph "Backend Compilation"
        BACKEND_SELECT["Backend Selection"]
        LLVM_CODEGEN["LLVM Codegen"]
        SPIRV_CODEGEN["SPIRV Codegen"]
        EXECUTABLE["Executable Code"]
    end

    PY_CODE --> AST_TRANS
    AST_TRANS --> FRONTEND_IR
    FRONTEND_IR --> LOWER_AST
    LOWER_AST --> CORE_IR
    CORE_IR --> TYPE_CHECK
    TYPE_CHECK --> SIMPLIFY1
    SIMPLIFY1 --> AUTO_DIFF
    AUTO_DIFF --> SIMPLIFY2
    SIMPLIFY2 --> OFFLOAD
    OFFLOAD --> SIMPLIFY3
    
    SIMPLIFY3 --> DEMOTE
    DEMOTE --> LOWER_ACCESS
    LOWER_ACCESS --> THREAD_LOCAL
    THREAD_LOCAL --> BLOCK_LOCAL
    BLOCK_LOCAL --> SCALARIZE
    SCALARIZE --> FINAL_CHECK
    
    FINAL_CHECK --> BACKEND_SELECT
    BACKEND_SELECT --> LLVM_CODEGEN
    BACKEND_SELECT --> SPIRV_CODEGEN
    LLVM_CODEGEN --> EXECUTABLE
    SPIRV_CODEGEN --> EXECUTABLE
```

Sources: [taichi/transforms/compile_to_offloads.cpp:16-334](), [taichi/transforms/offload.cpp:67-171]()

## Key Components and Their Roles

| Component | Role |
|-----------|------|
| `ASTBuilder` | Constructs Frontend IR from Python AST |
| `FrontendIR` | High-level representation close to Python |
| `CoreIR` | SSA-form statements for optimization |
| `TypeCheck` | Ensures type correctness |
| `Simplify` | Performs algebraic simplifications |
| `Offloader` | Transforms IR into device-specific tasks |
| `CompileConfig` | Controls compilation options |

Sources: [taichi/python/export_lang.cpp:298-351](), [taichi/ir/frontend_ir.h:15-768](), [taichi/transforms/type_check.cpp:17-500](), [taichi/transforms/simplify.cpp:18-100](), [taichi/transforms/offload.cpp:67-171](), [taichi/program/compile_config.h:8-100]()

## Conclusion

Taichi's compilation pipeline transforms high-level Python code into optimized, device-specific executable code through a series of well-defined stages. This multi-stage approach allows Taichi to support multiple backends while providing high-performance computing capabilities with a simple Python interface.

The pipeline's flexibility enables various optimizations and transformations that would be difficult to achieve with direct code generation, making Taichi suitable for a wide range of computational tasks across different hardware platforms.

---

