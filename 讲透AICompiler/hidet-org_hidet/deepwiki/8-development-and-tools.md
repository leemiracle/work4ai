<!-- source: DeepWiki mcp.deepwiki.com · repo hidet-org/hidet · page 8 Development and Tools · fetched 2026-11-17 -->

# Development and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/hidet/ir/cute/ops/__init__.py](python/hidet/ir/cute/ops/__init__.py)
- [python/hidet/ir/cute/ops/algorithm.py](python/hidet/ir/cute/ops/algorithm.py)
- [python/hidet/ir/cute/ops/misc.py](python/hidet/ir/cute/ops/misc.py)
- [python/hidet/ir/cute/ops/tensor.py](python/hidet/ir/cute/ops/tensor.py)
- [python/hidet/ir/functors/cute_functor.py](python/hidet/ir/functors/cute_functor.py)
- [python/hidet/ir/tools/printer.py](python/hidet/ir/tools/printer.py)
- [python/hidet/kernels/__init__.py](python/hidet/kernels/__init__.py)
- [python/hidet/transforms/cute/cuda/cost_model.py](python/hidet/transforms/cute/cuda/cost_model.py)
- [python/hidet/transforms/cute/cuda/lower_cute_dialect.py](python/hidet/transforms/cute/cuda/lower_cute_dialect.py)
- [python/hidet/transforms/cute/cuda/lower_ops/__init__.py](python/hidet/transforms/cute/cuda/lower_ops/__init__.py)
- [python/hidet/transforms/cute/cuda/lower_ops/copy.py](python/hidet/transforms/cute/cuda/lower_ops/copy.py)
- [python/hidet/transforms/cute/cuda/lower_ops/misc.py](python/hidet/transforms/cute/cuda/lower_ops/misc.py)
- [python/hidet/transforms/cute/cuda/lower_ops/partition.py](python/hidet/transforms/cute/cuda/lower_ops/partition.py)
- [python/hidet/transforms/cute/cuda/lower_ops/registry.py](python/hidet/transforms/cute/cuda/lower_ops/registry.py)
- [python/hidet/transforms/cute/cuda/resolve_bank_conflict.py](python/hidet/transforms/cute/cuda/resolve_bank_conflict.py)
- [python/hidet/transforms/cute/cuda/shared_memory_allocation.py](python/hidet/transforms/cute/cuda/shared_memory_allocation.py)
- [python/hidet/utils/__init__.py](python/hidet/utils/__init__.py)
- [python/hidet/utils/benchmark/__init__.py](python/hidet/utils/benchmark/__init__.py)
- [python/hidet/utils/benchmark/bench.py](python/hidet/utils/benchmark/bench.py)
- [python/hidet/utils/benchmark/gpu_freq.py](python/hidet/utils/benchmark/gpu_freq.py)
- [python/hidet/utils/benchmark/utils.py](python/hidet/utils/benchmark/utils.py)
- [python/hidet/utils/gc.py](python/hidet/utils/gc.py)
- [python/hidet/utils/py.py](python/hidet/utils/py.py)
- [tests/utils/benchmark/example.py](tests/utils/benchmark/example.py)

</details>



This section covers the development tools, utilities, and analysis frameworks that support Hidet's compilation pipeline and debugging workflow. These tools enable developers to profile performance, visualize intermediate representations, analyze transformations, and benchmark kernels.

For information about the core compilation pipeline, see [Compilation Pipeline](#4). For testing and CI/CD infrastructure, see [CI/CD Pipeline](#7.3).

## Overview of Development Infrastructure

Hidet provides a comprehensive suite of development tools organized into three main categories: general utilities and helpers, IR analysis and visualization tools, and development infrastructure for extending the compiler.

```mermaid
graph TB
    subgraph "General Utilities"
        Timer["Timer"]
        Profiler["HidetProfiler"]
        Colors["Color Functions"]
        TableBuilder["TableBuilder"]
        MathUtils["Math Utilities"]
    end
    
    subgraph "Benchmarking Framework"
        Bench["Bench"]
        BenchData["BenchData"]
        GPUFreq["GPUSetFrequencyForBenchmarking"]
        BenchUtils["Benchmark Utils"]
    end
    
    subgraph "IR Tools"
        IRPrinter["IRPrinter"]
        CostModel["LatencyModel"]
        BankConflict["ResolveBankConflict"]
        MemoryAnalysis["SharedMemoryAllocationAnalysis"]
    end
    
    subgraph "Development Infrastructure"
        OpRegistry["OpEmitter Registry"]
        Buffer["Buffer Management"]
        TmaTensor["TMA Tensor Utils"]
        LowerOps["Operation Lowering"]
    end
    
    Timer --> Profiler
    Bench --> BenchData
    Bench --> GPUFreq
    IRPrinter --> CostModel
    CostModel --> BankConflict
    OpRegistry --> Buffer
    Buffer --> TmaTensor
    OpRegistry --> LowerOps
```

**Development Tools Architecture**

Sources: [python/hidet/utils/__init__.py:1-29](), [python/hidet/utils/py.py:1-573](), [python/hidet/utils/benchmark/__init__.py:1-14](), [python/hidet/ir/tools/printer.py:1-825]()

## Utilities and Helpers

### Core Utility Functions

The `hidet.utils.py` module provides essential utility functions for development and debugging:

**Timing and Profiling:**
- `Timer` - Context manager for measuring execution time with human-readable output
- `HidetProfiler` - Python profiler wrapper with automatic result formatting
- `repeat_until_converge` - Utility for iterative algorithms

**Display and Formatting:**
- Color functions (`green`, `red`, `blue`, `cyan`, `bold`) for terminal output
- `TableBuilder` - Formatted table creation with multiple output formats
- `str_indent` - String indentation utility

**Mathematical Utilities:**
- `gcd`, `lcm` - Greatest common divisor and least common multiple
- `factorize` - Integer factorization
- `cdiv` - Ceiling division
- `prod` - Product of sequence elements

```mermaid
graph LR
    subgraph "Timing Tools"
        TimerClass["Timer"]
        ProfilerClass["HidetProfiler"]
    end
    
    subgraph "Display Tools"
        ColorFuncs["Color Functions"]
        TableBuilderClass["TableBuilder"]
    end
    
    subgraph "Math Utils"
        GcdLcm["gcd/lcm"]
        Factorize["factorize"]
        CeilDiv["cdiv"]
    end
    
    TimerClass --> ProfilerClass
    ColorFuncs --> TableBuilderClass
    GcdLcm --> Factorize
```

**Core Utility Classes and Functions**

Sources: [python/hidet/utils/py.py:171-209](), [python/hidet/utils/py.py:288-306](), [python/hidet/utils/py.py:332-357](), [python/hidet/utils/py.py:384-458]()

### Benchmarking Framework

Hidet includes a sophisticated benchmarking framework for performance measurement and comparison:

**Key Components:**
- `Bench` - Main benchmarking class for running comparative performance tests
- `BenchData` - Data container with plotting and analysis capabilities
- `do_bench` - Low-level function benchmarking with statistical analysis
- `GPUSetFrequencyForBenchmarking` - GPU frequency control for consistent measurements

**Benchmarking Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant Bench
    participant GPUFreq as "GPUSetFrequencyForBenchmarking"
    participant BenchData
    
    User->>Bench: "Configure benchmark"
    User->>Bench: "Register functions to test"
    Bench->>GPUFreq: "Set fixed GPU frequency"
    Bench->>Bench: "Run warmup iterations"
    Bench->>Bench: "Measure execution times"
    Bench->>BenchData: "Collect results"
    GPUFreq->>GPUFreq: "Restore original frequency"
    BenchData->>User: "Return analysis results"
```

**Benchmark Execution Flow**

The framework supports both simple function timing and complex comparative analysis with statistical significance testing.

Sources: [python/hidet/utils/benchmark/bench.py:1-385](), [python/hidet/utils/benchmark/gpu_freq.py:1-87](), [python/hidet/utils/benchmark/utils.py:1-190]()

## IR Tools and Analysis

### IR Printing and Visualization

The `IRPrinter` class provides human-readable representation of Hidet's intermediate representation:

**Printer Capabilities:**
- **IR Module Printing** - Complete module structure with functions and metadata
- **Function Printing** - Parameter lists, return types, attributes, and body statements
- **Expression Printing** - All IR expression types with proper precedence
- **Statement Printing** - Control flow, declarations, and operations
- **Type Printing** - Data types, tensor types, and layout representations

```mermaid
graph TB
    subgraph "IR Printer System"
        IRPrinter["IRPrinter"]
        IRFunctor["IRFunctor"]
        Namer["Namer"]
        DocSystem["Doc System"]
    end
    
    subgraph "Printable IR Nodes"
        IRModule["IRModule"]
        Function["Function"]
        Stmt["Statements"]
        Expr["Expressions"]
        Type["Types"]
    end
    
    subgraph "CuTe Dialect Support"
        TiledOps["Tiled Operations"]
        TensorLayout["Tensor Layouts"]
        CuteOps["CuTe Operations"]
    end
    
    IRPrinter --> IRFunctor
    IRPrinter --> Namer
    IRPrinter --> DocSystem
    IRModule --> IRPrinter
    Function --> IRPrinter
    Stmt --> IRPrinter
    Expr --> IRPrinter
    Type --> IRPrinter
    TiledOps --> IRPrinter
    TensorLayout --> IRPrinter
    CuteOps --> IRPrinter
```

**IR Printer Architecture**

The printer uses a visitor pattern to traverse IR nodes and generates formatted text output with proper indentation and syntax highlighting.

Sources: [python/hidet/ir/tools/printer.py:92-825](), [python/hidet/ir/functors/cute_functor.py:1-598]()

### Performance Analysis Tools

**Cost Model for Performance Prediction:**

The `LatencyModel` provides instruction-level performance estimation for CuTe dialect operations:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Instruction Modeling** | Maps operations to PTX instructions | `Opcode`, `independent_cpi_lut`, `dependent_cpi_lut` |
| **Operation Analysis** | Analyzes tile-level operations | `LatencyModel.visit_*` methods |
| **Pipeline Modeling** | Models instruction overlap and dependencies | `ops_on_the_fly`, `var2op` |

**Bank Conflict Analysis:**

The `ResolveBankConflict` pass analyzes and resolves shared memory bank conflicts:

```mermaid
graph LR
    subgraph "Analysis Phase"
        TensorAlias["Tensor Alias Analysis"]
        CopyAnalysis["Copy Operation Analysis"]
        ConflictDetection["Bank Conflict Detection"]
    end
    
    subgraph "Resolution Phase"
        SwizzleGeneration["Swizzle Function Generation"]
        ConflictTesting["Conflict Testing"]
        LayoutUpdate["Layout Update"]
    end
    
    TensorAlias --> CopyAnalysis
    CopyAnalysis --> ConflictDetection
    ConflictDetection --> SwizzleGeneration
    SwizzleGeneration --> ConflictTesting
    ConflictTesting --> LayoutUpdate
```

**Bank Conflict Resolution Pipeline**

Sources: [python/hidet/transforms/cute/cuda/cost_model.py:1-913](), [python/hidet/transforms/cute/cuda/resolve_bank_conflict.py:1-392]()

## Development Infrastructure

### Operation Registry System

The operation lowering infrastructure uses a registry pattern to map high-level operations to implementation emitters:

**Registry Components:**
- `OpEmitter` - Base class for operation implementations
- `register_impl` - Decorator for registering emitter classes
- `Buffer` - Abstraction for memory management during lowering
- `TmaTensor` - Specialized tensor representation for TMA operations

```mermaid
graph TB
    subgraph "Registry System"
        OpEmitter["OpEmitter"]
        RegisterImpl["@register_impl"]
        Registry["_registered_implementations"]
    end
    
    subgraph "Buffer Management"
        Buffer["Buffer"]
        TmaTensor["TmaTensor"]
        SharedMem["Shared Memory Utils"]
    end
    
    subgraph "Operation Emitters"
        CopyEmitter["CopyEmitter"]
        MmaEmitter["MmaEmitter"]
        PartitionEmitter["PartitionEmitter"]
        ArithmeticEmitter["ArithmeticEmitter"]
    end
    
    RegisterImpl --> Registry
    OpEmitter --> Buffer
    Buffer --> TmaTensor
    OpEmitter --> CopyEmitter
    OpEmitter --> MmaEmitter
    OpEmitter --> PartitionEmitter
    OpEmitter --> ArithmeticEmitter
    Registry --> CopyEmitter
    Registry --> MmaEmitter
    Registry --> PartitionEmitter
    Registry --> ArithmeticEmitter
```

**Operation Registry Architecture**

**Buffer Abstraction:**

The `Buffer` class provides a unified interface for memory management during operation lowering:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `buffer` | `Var` | Variable representing the memory buffer |
| `offset` | `Expr` | Offset within the buffer |
| `dtype` | `DataType` | Element data type |
| `layout` | `TensorLayout` | Memory layout specification |
| `scope` | `DeclareScope` | Memory scope (register/shared/global) |

Sources: [python/hidet/transforms/cute/cuda/lower_ops/registry.py:1-217](), [python/hidet/transforms/cute/cuda/lower_ops/__init__.py:1-26]()

### Memory Analysis Infrastructure

**Shared Memory Allocation:**

The shared memory allocation system implements the Gergov algorithm for optimal memory layout:

```mermaid
graph TB
    subgraph "Analysis Phase"
        LivenessAnalysis["Liveness Analysis"]
        TensorAlias["Tensor Alias Analysis"]
        SizeCalculation["Size Calculation"]
    end
    
    subgraph "Allocation Algorithm"
        IntervalSet["Interval Set J"]
        AuxiliarySet["Auxiliary Set H"]
        Allocation["Buffer Allocation"]
    end
    
    subgraph "Conflict Resolution"
        InterferenceGraph["Interference Graph"]
        GraphColoring["Graph Coloring"]
        OffsetUpdate["Offset Update"]
    end
    
    LivenessAnalysis --> IntervalSet
    TensorAlias --> IntervalSet
    SizeCalculation --> IntervalSet
    IntervalSet --> AuxiliarySet
    AuxiliarySet --> Allocation
    Allocation --> InterferenceGraph
    InterferenceGraph --> GraphColoring
    GraphColoring --> OffsetUpdate
```

**Shared Memory Allocation Algorithm**

The system tracks tensor lifetimes and applies the Gergov algorithm to minimize memory usage while avoiding conflicts.

Sources: [python/hidet/transforms/cute/cuda/shared_memory_allocation.py:1-487](), [python/hidet/transforms/cute/cuda/lower_cute_dialect.py:1-473]()

---

