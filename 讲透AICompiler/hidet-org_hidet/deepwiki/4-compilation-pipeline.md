<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 4 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/backend/build.py](python/hidet/backend/build.py)
- [python/hidet/backend/codegen.py](python/hidet/backend/codegen.py)
- [python/hidet/graph/operator.py](python/hidet/graph/operator.py)
- [python/hidet/graph/transforms/fuse_operator.py](python/hidet/graph/transforms/fuse_operator.py)
- [python/hidet/ir/__init__.py](python/hidet/ir/__init__.py)
- [python/hidet/ir/builders/func_builder.py](python/hidet/ir/builders/func_builder.py)
- [python/hidet/ir/dialects/pattern.py](python/hidet/ir/dialects/pattern.py)
- [python/hidet/ir/expr.py](python/hidet/ir/expr.py)
- [python/hidet/ir/func.py](python/hidet/ir/func.py)
- [python/hidet/ir/stmt.py](python/hidet/ir/stmt.py)
- [python/hidet/ir/task.py](python/hidet/ir/task.py)
- [python/hidet/ir/type.py](python/hidet/ir/type.py)
- [python/hidet/lang/__init__.py](python/hidet/lang/__init__.py)
- [python/hidet/lang/transpiler.py](python/hidet/lang/transpiler.py)

</details>



The compilation pipeline is Hidet's core system that transforms high-level computational graphs and tasks into optimized, executable code for target hardware. This system takes input from the frontend integration layers and produces compiled kernels that can be executed by the runtime system.

For information about graph-level operations and operator fusion, see [Graph System](#3.2). For details about the runtime execution of compiled code, see [Runtime System](#3.4). For specifics about IR transformation passes, see [Pass System](#4.2).

## Pipeline Overview

The compilation pipeline operates on multiple levels, transforming representations from symbolic graphs down to hardware-specific machine code. The process involves graph optimization, task compilation, IR transformation, code generation, and source compilation.

```mermaid
graph TB
    subgraph "Input"
        FG["FlowGraph"]
        TASK["Task"]
    end
    
    subgraph "Graph Level"
        FUSE["FuseOperatorPass"]
        PART["Graph Partitioning"]
    end
    
    subgraph "Task Level"
        IMPL["task.implement()"]
        SCHED["Auto Scheduler"]
        IRMOD["IRModule"]
    end
    
    subgraph "IR Level"
        TRANS["IR Transformations"]
        PASS["Pass Pipeline"]
        OPT["Optimization"]
    end
    
    subgraph "Code Generation"
        CODEGEN["Codegen"]
        CUDA_CG["CUDACodegen"]
        CPU_CG["CPUCodegen"]
        HIP_CG["HIPCodegen"]
    end
    
    subgraph "Source Compilation"
        SRC["Source Code"]
        NVCC["NVCC"]
        GCC["GCC"] 
        HIPCC["HIPCC"]
        BIN["Compiled Binary"]
    end
    
    FG --> FUSE
    FUSE --> PART
    PART --> TASK
    TASK --> IMPL
    IMPL --> SCHED
    SCHED --> IRMOD
    IRMOD --> TRANS
    TRANS --> PASS
    PASS --> OPT
    OPT --> CODEGEN
    CODEGEN --> CUDA_CG
    CODEGEN --> CPU_CG
    CODEGEN --> HIP_CG
    CUDA_CG --> SRC
    CPU_CG --> SRC
    HIP_CG --> SRC
    SRC --> NVCC
    SRC --> GCC
    SRC --> HIPCC
    NVCC --> BIN
    GCC --> BIN
    HIPCC --> BIN
```

Sources: [python/hidet/graph/transforms/fuse_operator.py:333-343](), [python/hidet/ir/task.py:257-278](), [python/hidet/backend/codegen.py:41-58](), [python/hidet/backend/build.py:355-414]()

## Task Compilation

The `Task` class represents the fundamental compilation unit in Hidet. Each task defines a computational operator with inputs, outputs, and implementation logic. The compilation process transforms tasks into executable functions through several stages.

```mermaid
graph LR
    subgraph "Task Structure"
        TASK_NAME["task.name"]
        INPUTS["task.inputs"]
        OUTPUTS["task.outputs"]
        ATTRS["task.attrs"]
        INV_MAP["task.inverse_map"]
    end
    
    subgraph "Implementation Methods"
        IMPL_CUDA["implement_cuda()"]
        IMPL_HIP["implement_hip()"]
        IMPL_CPU["implement_cpu()"]
        AUTO_SCHED["AutoScheduler"]
    end
    
    subgraph "Build Process"
        BUILD["task.build()"]
        TARGET["Target"]
        COMPILED["CompiledTask"]
    end
    
    TASK_NAME --> BUILD
    INPUTS --> IMPL_CUDA
    OUTPUTS --> IMPL_CUDA
    ATTRS --> IMPL_CUDA
    INV_MAP --> IMPL_CUDA
    
    IMPL_CUDA --> BUILD
    IMPL_HIP --> BUILD
    IMPL_CPU --> BUILD
    AUTO_SCHED --> BUILD
    
    BUILD --> TARGET
    TARGET --> COMPILED
```

Sources: [python/hidet/ir/task.py:72-124](), [python/hidet/ir/task.py:279-306](), [python/hidet/ir/task.py:257-278]()

### Task Implementation Pipeline

The task implementation follows a structured approach where each task can provide target-specific implementations or fall back to automatic scheduling:

| Stage | Purpose | Key Classes |
|-------|---------|-------------|
| Task Definition | Define computation and metadata | `Task`, `TensorInput`, `TensorNode` |
| Implementation | Provide target-specific IR modules | `implement_cuda()`, `implement_hip()`, `implement_cpu()` |
| Scheduling | Automatic optimization when no manual implementation | `GpuAutoScheduler`, `CpuAutoScheduler` |
| Module Generation | Produce `IRModule` with functions | `IRModule`, `Function` |

Sources: [python/hidet/ir/task.py:279-306]()

## IR Transformation and Code Generation

The Intermediate Representation (IR) transformation system processes `IRModule` objects through a series of optimization passes before generating target-specific source code.

```mermaid
graph TB
    subgraph "IR Components"
        IRMOD["IRModule"]
        FUNC["Function"]
        STMT["Stmt"]
        EXPR["Expr"]
        TYPE["BaseType"]
    end
    
    subgraph "Transpilation"
        PY_AST["Python AST"]
        TRANS["PythonToHidetTranslator"]
        SCOPE["Scope Management"]
    end
    
    subgraph "Code Generation"
        BASE_CG["Codegen"]
        CUDA_GEN["CUDACodegen"]
        HIP_GEN["HIPCodegen"]
        CPU_GEN["CPUCodegen"]
    end
    
    subgraph "Output"
        CUDA_SRC["CUDA Source"]
        HIP_SRC["HIP Source"] 
        CPU_SRC["C++ Source"]
    end
    
    PY_AST --> TRANS
    TRANS --> SCOPE
    SCOPE --> IRMOD
    
    IRMOD --> FUNC
    FUNC --> STMT
    STMT --> EXPR
    EXPR --> TYPE
    
    IRMOD --> BASE_CG
    BASE_CG --> CUDA_GEN
    BASE_CG --> HIP_GEN
    BASE_CG --> CPU_GEN
    
    CUDA_GEN --> CUDA_SRC
    HIP_GEN --> HIP_SRC
    CPU_GEN --> CPU_SRC
```

Sources: [python/hidet/lang/transpiler.py:341-358](), [python/hidet/backend/codegen.py:41-58](), [python/hidet/backend/codegen.py:801-842](), [python/hidet/ir/module.py]()

### Code Generation Architecture

The code generation system uses a visitor pattern to traverse IR nodes and emit target-specific code. The base `Codegen` class provides common functionality, with specialized subclasses for different targets:

```mermaid
graph LR
    subgraph "Codegen Hierarchy"
        BASE["Codegen"]
        CUDA["CUDACodegen"]
        HIP["HIPCodegen"]
    end
    
    subgraph "Visitor Methods"
        VISIT_FUNC["visit_Function()"]
        VISIT_STMT["visit_*Stmt()"]
        VISIT_EXPR["visit_*Expr()"]
        VISIT_TYPE["visit_*Type()"]
    end
    
    subgraph "Code Emission"
        DOC["Doc"]
        TEXT["Text"]
        NEWLINE["NewLine"]
        HEADERS["require_headers()"]
    end
    
    BASE --> CUDA
    BASE --> HIP
    
    BASE --> VISIT_FUNC
    BASE --> VISIT_STMT
    BASE --> VISIT_EXPR
    BASE --> VISIT_TYPE
    
    VISIT_FUNC --> DOC
    VISIT_STMT --> TEXT
    VISIT_EXPR --> NEWLINE
    VISIT_TYPE --> HEADERS
```

Sources: [python/hidet/backend/codegen.py:41-58](), [python/hidet/backend/codegen.py:292-325](), [python/hidet/backend/codegen.py:801-843]()

## Source Compilation

The final stage transforms generated source code into executable binaries using platform-specific compilers. The compilation system supports multiple toolchains and handles target-specific optimizations.

```mermaid
graph TB
    subgraph "Compiler Classes"
        BASE_COMP["SourceCompiler"]
        NVCC_COMP["NVCC"]
        HIPCC_COMP["HIPCC"]
        GCC_COMP["GCC"]
    end
    
    subgraph "Compilation Process"
        SRC_PATH["source_file"]
        OUT_PATH["output_library_file"]
        TARGET_CFG["Target"]
        CMD["compile_command"]
    end
    
    subgraph "Compiler Features"
        ARCH["Architecture Selection"]
        OPT["Optimization Flags"]
        LIBS["Library Linking"]
        HEADERS["Include Directories"]
    end
    
    subgraph "Output"
        SO_FILE[".so Library"]
        OBJ_FILE[".o Object"]
        LOG["Compilation Log"]
    end
    
    BASE_COMP --> NVCC_COMP
    BASE_COMP --> HIPCC_COMP
    BASE_COMP --> GCC_COMP
    
    SRC_PATH --> CMD
    OUT_PATH --> CMD
    TARGET_CFG --> CMD
    
    NVCC_COMP --> ARCH
    NVCC_COMP --> OPT
    NVCC_COMP --> LIBS
    NVCC_COMP --> HEADERS
    
    CMD --> SO_FILE
    CMD --> OBJ_FILE
    CMD --> LOG
```

Sources: [python/hidet/backend/build.py:39-54](), [python/hidet/backend/build.py:103-204](), [python/hidet/backend/build.py:355-414]()

### Compiler Configuration

The compilation system automatically configures compiler flags and options based on the target platform and user settings:

| Compiler | Target | Key Flags | Purpose |
|----------|--------|-----------|---------|
| NVCC | CUDA | `-gencode`, `-arch`, `--ptxas-options` | GPU architecture targeting |
| HIPCC | HIP/ROCm | `--offload-arch`, `-std=c++11` | AMD GPU compilation |
| GCC | CPU | `-mavx2`, `-fopenmp`, `-march` | CPU optimization |

The compilation process includes:
- Architecture detection and targeting
- Optimization level configuration (`-O3`)
- Library linking (`-lhidet_runtime`)
- Error handling and logging

Sources: [python/hidet/backend/build.py:123-204](), [python/hidet/backend/build.py:226-282](), [python/hidet/backend/build.py:300-352]()

## Pattern Matching and Optimization

The compilation pipeline includes sophisticated pattern matching capabilities for IR optimization and transformation. The pattern matching system enables rule-based transformations and constant folding.

```mermaid
graph LR
    subgraph "Pattern Components"
        PLACEHOLDER["PlaceholderExpr"]
        PATTERN["Pattern Expression"]
        TARGET["Target Expression"]
    end
    
    subgraph "Matching Process"
        MATCHER["PatternMatcher"]
        CONTEXT["MatchContext"]
        DISPATCH["match_dispatch()"]
    end
    
    subgraph "Match Types"
        BINARY["Binary Expressions"]
        COMMUTATIVE["Commutative Operations"]
        CONSTANT["Constant Matching"]
        CONDITIONAL["IfThenElse"]
    end
    
    PLACEHOLDER --> PATTERN
    PATTERN --> MATCHER
    TARGET --> MATCHER
    
    MATCHER --> CONTEXT
    CONTEXT --> DISPATCH
    
    DISPATCH --> BINARY
    DISPATCH --> COMMUTATIVE
    DISPATCH --> CONSTANT
    DISPATCH --> CONDITIONAL
```

Sources: [python/hidet/ir/dialects/pattern.py:22-29](), [python/hidet/ir/dialects/pattern.py:99-125](), [python/hidet/ir/dialects/pattern.py:129-201]()

The compilation pipeline integrates these components to transform high-level computational descriptions into efficient, hardware-optimized executable code, supporting the full spectrum from graph-level operator fusion down to instruction-level optimization.

---

