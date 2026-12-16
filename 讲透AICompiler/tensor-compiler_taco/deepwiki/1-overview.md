<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [include/taco/taco_tensor_t.h](include/taco/taco_tensor_t.h)
- [include/taco/tensor.h](include/taco/tensor.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [src/tensor.cpp](src/tensor.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/taco-cli-test.bats](test/taco-cli-test.bats)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/taco.cpp](tools/taco.cpp)

</details>



TACO (Tensor Algebra Compiler) is a C++ library and code generation tool for computing tensor algebra expressions on sparse and dense tensors. It uses novel compiler techniques to achieve performance competitive with hand-optimized libraries for both sparse tensor algebra and sparse linear algebra.

This page provides a high-level overview of TACO's architecture, key components, and execution flow. For information about installation and getting started, see [Getting Started](#1.1). For details about the command line interface, see [Command Line Interface](#1.2).

## Architecture Overview

TACO transforms high-level tensor expressions into efficient low-level code through a multi-stage compilation pipeline.

```mermaid
flowchart TD
    User["User Code/CLI"] --> IndexNotation["Index Notation"]
    IndexNotation --> Transformations["Transformations/Scheduling"]
    Transformations --> Lowering["Lowering"]
    Lowering --> IR["Intermediate Representation"]
    IR --> CodeGen["Code Generation"]
    CodeGen --> Execution["Execution"]
    
    TensorRep["Tensor Representation"] --> IndexNotation
    TensorRep --> Lowering
    TensorRep --> Execution
    
    subgraph "Input/Output"
        User
        Execution
    end
    
    subgraph "Core Components"
        IndexNotation
        Transformations
        Lowering
        IR
        CodeGen
    end
    
    subgraph "Storage"
        TensorRep
    end
```

Sources: [src/index_notation/index_notation.cpp:1-109](), [src/lower/lowerer_impl.cpp:1-81](), [tools/taco.cpp:1-50](), [src/tensor.cpp:1-50]()

## Key Components

### Tensor Representation

Tensors in TACO are represented by the `TensorBase` class, which provides the foundation for storing and manipulating tensor data.

```mermaid
classDiagram
    class TensorBase {
        +Format format
        +TensorStorage storage
        +operator()
        +compile()
        +assemble()
        +compute()
    }
    
    class TensorStorage {
        +Index index
        +Array values
        +Format format
    }
    
    class Format {
        +ModeFormatPack[] modeFormatPacks
        +int[] modeOrdering
    }
    
    TensorBase --> TensorStorage : contains
    TensorStorage --> Format : has
```

TACO supports various tensor formats, including:
- Dense formats
- Sparse formats (CSR, CSC, COO, etc.)
- Custom formats through mode format composition

Sources: [include/taco/tensor.h:30-60](), [src/tensor.cpp:50-150]()

### Index Notation

Index notation provides a high-level language for expressing tensor computations. Users can write expressions like `A(i,j) = B(i,k) * C(k,j)` for matrix multiplication.

```mermaid
classDiagram
    class IndexExpr {
        +accept(visitor)
        +getDataType()
    }
    
    class IndexStmt {
        +transform()
        +split()
        +reorder()
        +parallelize()
    }
    
    class Access {
        +TensorVar tensor
        +IndexVar[] indices
    }
    
    class Assignment {
        +Access lhs
        +IndexExpr rhs
    }
    
    IndexExpr <|-- Access
    IndexStmt <|-- Assignment
```

Sources: [include/taco/index_notation/index_notation.h:115-220](), [src/index_notation/index_notation.cpp:40-140]()

### Transformation and Scheduling

TACO provides a set of transformations that can be applied to index notation to optimize performance:

| Transformation | Purpose | Example |
|----------------|---------|---------|
| `split`        | Splits an index variable into two nested variables | `split(i, i0, i1, 16)` |
| `reorder`      | Changes the order of nested loops | `reorder({i0, j0, k0})` |
| `parallelize`  | Parallelizes a loop | `parallelize(i, CPUThread)` |
| `precompute`   | Stores intermediate results | `precompute(expr, i, iw)` |
| `fuse`         | Combines two indices | `fuse(i, j, f)` |

Sources: [src/index_notation/transformations.cpp:23-60](), [tools/taco.cpp:207-268]()

### Lowering Process

The lowering process converts index notation into a low-level intermediate representation (IR) that can be used for code generation.

```mermaid
flowchart LR
    IndexStmt["IndexStmt"] --> Lowerer["Lowerer"]
    Lowerer --> LowererImpl["LowererImpl"]
    LowererImpl --> MergeLattice["MergeLattice"]
    MergeLattice --> IRStmt["IR Stmt"]
```

A key innovation in TACO is the `MergeLattice` data structure, which determines efficient iteration strategies for sparse tensors.

Sources: [include/taco/lower/lowerer_impl.h:1-20](), [src/lower/lowerer_impl.cpp:25-80]()

### Code Generation

TACO generates C or CUDA code from the intermediate representation:

```mermaid
flowchart TD
    IRStmt["IR Stmt"] --> Module["Module"]
    Module --> CodeGen["CodeGen"]
    CodeGen --> CodeGen_C["CodeGen_C"]
    CodeGen --> CodeGen_CUDA["CodeGen_CUDA"]
    
    CodeGen_C --> SourceCode["C Source Code"]
    CodeGen_CUDA --> CUDACode["CUDA Source Code"]
    
    SourceCode --> SystemCompiler["System Compiler"]
    CUDACode --> NVCCCompiler["NVCC Compiler"]
    
    SystemCompiler --> SharedLibrary["Shared Library"]
    NVCCCompiler --> SharedLibrary
    
    SharedLibrary --> Kernel["Kernel"]
```

The generated code can target CPUs (using C) or GPUs (using CUDA).

Sources: [include/taco/index_notation/kernel.h:1-40](), [src/index_notation/kernel.cpp:1-40]()

## Compilation Pipeline

```mermaid
graph LR
    Index["Index Expression
    A(i,j) = B(i,k) * C(k,j)"] --> Transformations["Transformations
    split/reorder/parallelize"]
    
    Transformations --> Lowering["Lowering
    iteration graph & merge lattice"]
    
    Lowering --> IR["IR Generation
    loops & memory access"]
    
    IR --> CodeGen["Code Generation
    C/CUDA code"]
    
    CodeGen --> Compilation["Compilation
    executable code"]
    
    Compilation --> Execution["Execution
    compute result"]
```

The compilation pipeline follows these steps:

1. **Index Expression**: Users express computations using index notation
2. **Transformation**: Users can apply transformations to optimize the computation
3. **Lowering**: The system converts index notation to low-level IR
4. **Code Generation**: The system generates C or CUDA code
5. **Compilation**: The generated code is compiled into a shared library
6. **Execution**: The compiled code is executed to compute results

Sources: [src/tensor.cpp:605-674](), [test/tests-scheduling-eval.cpp:40-100]()

## Usage Example

The following shows a basic example of using TACO to define and compute tensor expressions:

```cpp
// Create formats
Format csr({Dense, Sparse});
Format vec({Dense});

// Create tensors
Tensor<double> A({m, n}, csr);
Tensor<double> x({n}, vec);
Tensor<double> y({m}, vec);

// Load or fill with data
A.insert({0, 0}, 1.0);
A.insert({1, 2}, 2.0);
x.insert({0}, 3.0);
x.insert({2}, 4.0);
A.pack();
x.pack();

// Define computation
IndexVar i, j;
y(i) = A(i, j) * x(j);

// Compile and compute
y.compile();
y.assemble();
y.compute();
```

This example expresses sparse matrix-vector multiplication, defines input data, and computes the result.

Sources: [README.md:139-148](), [test/tests-scheduling.cpp:125-160]()

## Extensibility

TACO is designed to be extensible in several ways:

1. **Custom Formats**: Users can define custom tensor storage formats
2. **Transformations**: The system can be extended with new transformations
3. **Code Generation**: New backends can be added for different targets

This extensibility allows TACO to support a wide range of tensor computations and optimization strategies.

Sources: [include/taco/index_notation/transformations.h](), [src/index_notation/transformations.cpp]()

---

