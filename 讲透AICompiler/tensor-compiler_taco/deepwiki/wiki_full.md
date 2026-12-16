# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/taco/taco_tensor_t.h](include/taco/taco_tensor_t.h)
- [include/taco/tensor.h](include/taco/tensor.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/tensor.cpp](src/tensor.cpp)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/taco-cli-test.bats](test/taco-cli-test.bats)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/taco.cpp](tools/taco.cpp)

</details>



This document explains how to build TACO (Tensor Algebra Compiler) from source and use it for basic tensor operations. This guide focuses on setting up the environment and getting familiar with core functionality. For a comprehensive architectural overview, see [Overview](#1). For information on the command-line interface, see [Command Line Interface](#1.2).

## Building TACO

### Prerequisites

- CMake 3.4.0+
- C++ compiler with C++14 support (GCC 5.0+ or Clang 3.9+)
- Git (for cloning the repository and submodules)
- Optional: Python 3.x with NumPy/SciPy (for Python bindings)
- Optional: OpenMP development headers (for parallel execution)
- Optional: CUDA toolkit (for GPU support)

Sources: [README.md:26-40](), [CMakeLists.txt:1-18]()

### Building from Source

```bash
git clone https://github.com/tensor-compiler/taco.git
cd taco
mkdir build
cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
make -j8
```

Run tests to verify your build:
```bash
make test
```

Sources: [README.md:32-100](), [CMakeLists.txt:37-112]()

### Build Options

TACO supports several build options that can be enabled during the CMake configuration:

| Option | Description | CMake Flag |
|--------|-------------|------------|
| Python Bindings | Enable Python API (pytaco) | `-DPYTHON=ON` |
| OpenMP | Enable parallel execution | `-DOPENMP=ON` |
| CUDA | Enable GPU support | `-DCUDA=ON` |
| Debug Build | Include debug symbols | `-DCMAKE_BUILD_TYPE=Debug` |

Example with multiple options:
```bash
cmake -DCMAKE_BUILD_TYPE=Release -DPYTHON=ON -DOPENMP=ON ..
```

For Python bindings, add the module to your Python path:
```bash
export PYTHONPATH=<taco-directory>/build/lib:$PYTHONPATH
```

For CUDA support, set the environment variables:
```bash
export PATH=/usr/local/cuda/bin:$PATH
export LD_LIBRARY_PATH=/usr/local/cuda/lib64:$LD_LIBRARY_PATH
```

Sources: [README.md:44-81](), [CMakeLists.txt:12-35]()

## TACO Workflow

The diagram below shows the typical workflow when using TACO as a library:

```mermaid
graph LR
    Define["Define Tensors"] --> SetFormat["Set Formats"]
    SetFormat --> InsertData["Insert Data"]
    InsertData --> Pack["Pack Data"]
    Pack --> DefineExpr["Define Expression"]
    DefineExpr --> Compile["Compile"]
    Compile --> Assemble["Assemble"]
    Assemble --> Compute["Compute"]
    Compute --> AccessResults["Access Results"]
```

Sources: [include/taco/tensor.h:39-446](), [src/tensor.cpp:52-463]()

## TACO Architecture

The following diagram shows the main components of TACO and how they interact:

```mermaid
graph TD
    TensorBase["TensorBase/Tensor<T>"] --> Format["Format"]
    TensorBase --> TensorStorage["TensorStorage"]
    TensorBase --> IndexNotation["IndexExpr/IndexStmt"]
    IndexNotation --> Lowerer["Lowerer"]
    Lowerer --> MergeLattice["MergeLattice"]
    Lowerer --> IR["IR"]
    IR --> CodeGen["CodeGen"]
    CodeGen --> Module["Module"]
    Module --> Execution["Execution"]
```

Sources: [include/taco/tensor.h:42-555](), [src/tensor.cpp:50-903]()

## Using TACO as a Library

### Creating and Manipulating Tensors

```cpp
// Create formats
Format csr({Dense, Sparse});          // CSR matrix format
Format csf({Sparse, Sparse, Sparse}); // Compressed sparse fiber tensor format
Format vec({Sparse});                 // Sparse vector format

// Create tensors with specified formats
Tensor<double> A({2, 3}, csr);        // 2×3 sparse matrix in CSR format
Tensor<double> B({2, 3, 4}, csf);     // 3D sparse tensor
Tensor<double> c({4}, vec);           // Sparse vector

// Insert data
B.insert({0, 0, 0}, 1.0);
B.insert({1, 2, 0}, 2.0);
B.insert({1, 2, 1}, 3.0);
c.insert({0}, 4.0);
c.insert({1}, 5.0);

// Pack inserted data into the specified format
B.pack();
c.pack();
```

The `pack()` method compresses the inserted coordinates according to the tensor's format, building the necessary index data structures. This is defined in [src/tensor.cpp:293-463]().

Sources: [include/taco/tensor.h:134-156](), [README.md:139-156]()

### Computing Tensor Expressions

```cpp
// Define an index variable for each dimension
IndexVar i, j, k;

// Define a tensor-vector multiplication expression
A(i, j) = B(i, j, k) * c(k);

// Compile the expression
A.compile();

// Assemble A's indices and compute the result
A.assemble();
A.compute();

// Alternative: do all three steps at once
// A.evaluate();

// Print the result
std::cout << A << std::endl;
```

The computation process involves three steps:
1. `compile()`: Generates efficient code for the expression [src/tensor.cpp:604-674]()
2. `assemble()`: Allocates memory and builds index structures [src/tensor.cpp:808-827]()
3. `compute()`: Executes the computation [src/tensor.cpp:829-850]()

Sources: [include/taco/tensor.h:417-446](), [README.md:166-172]()

## Using the TACO Command-Line Tool

The TACO command-line tool generates code for tensor operations without writing C++ code:

```mermaid
graph LR
    Expression["Expression String"] --> Parser["Parser"]
    Parser --> IndexNotation["Index Notation"]
    IndexNotation --> Transformations["Transformations"]
    Transformations --> Lowerer["Lowerer"]
    Lowerer --> CodeGen["Code Generator"]
    CodeGen --> Output["C/CUDA Code"]
```

Sources: [tools/taco.cpp:85-206](), [tools/taco.cpp:310-651]()

### Basic Usage

```bash
./build/bin/taco "expression" [options]
```

Example commands:
```bash
# Dense vector addition
./build/bin/taco "a(i) = b(i) + c(i)"

# Sparse vector addition
./build/bin/taco "a(i) = b(i) + c(i)" -f=b:s -f=c:s -f=a:s

# Sparse matrix-vector multiplication
./build/bin/taco "a(i) = B(i,j) * c(j)" -f=B:ds

# MTTKRP operation with sparse formats
./build/bin/taco "A(i,l) = B(i,j,k) * C(j,l) * D(k,l)" -f=B:sss
```

Sources: [tools/taco.cpp:85-206](), [README.md:185-195]()

### Common Options

| Option | Description | Example |
|--------|-------------|---------|
| `-f=tensor:format` | Set tensor format | `-f=B:ds` (CSR matrix) |
| `-t=tensor:type` | Set data type | `-t=B:float` |
| `-d=var:dim` | Set dimension | `-d=i:100` |
| `-s="command"` | Apply scheduling | `-s="split(i,i0,i1,16)"` |
| `-write-source=file` | Write code to file | `-write-source=kernel.c` |
| `-print-compute` | Print compute kernel | |
| `-cuda` | Generate CUDA code | |

Format specifiers:
- `d`: Dense mode
- `s`: Sparse mode (compressed)
- `u`: Sparse mode (not unique)
- `q`: Singleton mode
- `c`: Singleton mode (not unique)

For a full list of options, run `./build/bin/taco -help` which displays the usage information defined in [tools/taco.cpp:84-206]().

Sources: [tools/taco.cpp:95-206](), [test/taco-cli-test.bats:77-382]()

## Understanding taco_tensor_t

The `taco_tensor_t` struct is the C representation of tensors used in the generated code:

```cpp
typedef struct taco_tensor_t {
  int32_t      order;         // tensor order (number of modes)
  int32_t*     dimensions;    // tensor dimensions
  int32_t      csize;         // component size
  int32_t*     mode_ordering; // mode storage ordering
  taco_mode_t* mode_types;    // mode storage types
  uint8_t***   indices;       // tensor index data (per mode)
  uint8_t*     vals;          // tensor values
  uint8_t*     fill_value;    // tensor fill value
  int32_t      vals_size;     // values array size
} taco_tensor_t;
```

This structure bridges between the high-level C++ interface and the low-level generated code.

Sources: [include/taco/taco_tensor_t.h:6-30]()

## Next Steps

Now that you have TACO set up and running, explore:

- [Tensor Representation](#2): Learn about storage formats
- [Index Notation](#3): Explore the expression language
- [Transformations and Scheduling](#3.3): Optimize computations
- [Lowering Process](#4): Understand compilation
- [Code Generation](#6): Learn about generated code

Sources: [README.md:134-197]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/tensor.h](include/taco/tensor.h)
- [src/tensor.cpp](src/tensor.cpp)
- [tools/taco.cpp](tools/taco.cpp)

</details>



This document describes the command-line interface (CLI) for the TACO (Tensor Algebra Compiler) project. The TACO CLI enables users to define, compile, and execute tensor algebra expressions directly from the command line. This tool is useful for quick testing, benchmarking, and code generation of tensor operations without writing a full C++ program.

For information about using TACO as a library in your C++ code, see [Overview](#1).

## Basic Usage

The basic structure of the TACO command-line interface is:

```
taco <index expression> [options]
```

Where `<index expression>` is a tensor algebra expression like `a(i) = b(i) + c(i)` for vector addition.

### Examples

Here are some basic examples of using the TACO command line:

```
# Dense vector addition
taco "a(i) = b(i) + c(i)"

# Sparse vector addition
taco "a(i) = b(i) + c(i)" -f=b:s -f=c:s -f=a:s

# Sparse matrix-vector multiplication
taco "a(i) = B(i,j) * c(j)" -f=B:ds

# MTTKRP (Matricized tensor times Khatri-Rao product)
taco "A(i,l) = B(i,j,k) * C(j,l) * D(k,l)" -f=B:sss
```

Sources: [tools/taco.cpp:89-94]()

## Command Line Interface Architecture

Below is a diagram showing how the TACO CLI interacts with the rest of the TACO system:

```mermaid
flowchart TD
    subgraph "CLI Interface"
        CLI["taco <expression> [options]"]
        Parser["Parser"]
        ArgHandler["Command Line\nArgument Handler"]
    end
    
    subgraph "Core TACO Components"
        IndexNotation["Index Notation"]
        Transformations["Transformations/Scheduling"]
        Lowering["Lowering"]
        IR["Intermediate Representation"]
        CodeGen["Code Generation"]
    end
    
    subgraph "I/O Operations"
        FileIO["File I/O (.tns, .mtx, .rb)"]
        OutputGen["Output Generation"]
    end
    
    CLI --> ArgHandler
    ArgHandler --> Parser
    Parser --> IndexNotation
    ArgHandler --> Transformations
    IndexNotation --> Transformations
    Transformations --> Lowering
    Lowering --> IR
    IR --> CodeGen
    
    ArgHandler --> FileIO
    FileIO --> IndexNotation
    CodeGen --> OutputGen
    
    class CLI,ArgHandler,Parser emphasis
```

Sources: [tools/taco.cpp:652-1505]()

## Command Line Options

The TACO command line supports various options for specifying tensor formats, dimensions, data types, and behavior. These options are broadly categorized into:

1. Tensor specification options
2. Input/output options
3. Code generation and execution options
4. Visualization and debugging options

### Tensor Specification Options

```mermaid
classDiagram
    class "TensorSpecification" {
        -d: Dimensions
        -f: Format
        -t: DataType
        -g: Generator
    }
    
    class "Dimensions" {
        -Size per mode
        -Example: -d=A:10,10
    }
    
    class "Format" {
        -Format per mode
        -Mode ordering
        -Example: -f=A:ds:1,0
    }
    
    class "DataType" {
        -Scalar data type
        -Example: -t=A:double
    }
    
    class "Generator" {
        -Data generation method
        -Example: -g=B:s
    }
    
    TensorSpecification --> Dimensions
    TensorSpecification --> Format
    TensorSpecification --> DataType
    TensorSpecification --> Generator
```

| Option | Description | Example |
|--------|-------------|---------|
| `-d=<var/tensor>:<size>` | Specify dimensions of tensor modes or variables | `-d=i:5` or `-d=A:10,10` |
| `-f=<tensor>:<format>` | Specify the format of a tensor | `-f=A:ds` (CSR) or `-f=B:ds:1,0` (CSC) |
| `-t=<tensor>:<data type>` | Specify data type | `-t=A:double` or `-t=B:int32` |
| `-g=<tensor>:<fill>` | Generate data for a tensor | `-g=B:s` (sparse) or `-g=c:r` (random) |

Sources: [tools/taco.cpp:96-143]()

#### Format Specifiers

The tensor format is specified using letter codes for each dimension:
- `d`: Dense 
- `s`: Sparse (unique)
- `u`: Sparse (not unique)
- `q`: Singleton 
- `c`: Singleton (not unique)
- `p`: Singleton (padded)

The ordering of modes can also be specified as a comma-delimited list.

Sources: [tools/taco.cpp:102-110]()

### Input/Output Options

| Option | Description | Example |
|--------|-------------|---------|
| `-i=<tensor>:<filename>` | Read a tensor from a file | `-i=B:matrix.mtx` |
| `-o=<tensor>:<filename>` | Write a tensor to a file | `-o=A:result.tns` |
| `-O=<directory path>` | Write all tensors to a directory | `-O=/tmp/tensors` |

Supported file formats:
- `.tns`: The frostt sparse tensor format
- `.mtx`: The matrix market matrix format
- `.ttx`: Tensor format derived from matrix market
- `.rb`: Rutherford-Boeing sparse matrix format

Sources: [tools/taco.cpp:130-138](), [include/taco/tensor.h:712-732]()

### Code Generation and Execution Options

| Option | Description | Example |
|--------|-------------|---------|
| `-c` | Generate compute kernel that simultaneously does assembly | `-c` |
| `-cuda` | Generate CUDA code for NVIDIA GPUs | `-cuda` |
| `-schedule` | Specify parallel execution schedule | `-schedule=dynamic,16` |
| `-nthreads` | Specify number of threads for parallel execution | `-nthreads=4` |
| `-time=<repeat>` | Time compilation, assembly, and computation | `-time=10` |
| `-write-compute=<filename>` | Write the compute kernel to a file | `-write-compute=kernel.c` |
| `-write-assembly=<filename>` | Write the assembly kernel to a file | `-write-assembly=assembly.c` |
| `-write-source=<filename>` | Write the C source code to a file | `-write-source=source.c` |
| `-read-source=<filename>` | Read C kernels from a file | `-read-source=custom.c` |

Sources: [tools/taco.cpp:126-166]()

### Visualization and Debugging Options

| Option | Description | Example |
|--------|-------------|---------|
| `-print-compute` | Print the compute kernel (default) | `-print-compute` |
| `-print-assembly` | Print the assembly kernel | `-print-assembly` |
| `-print-evaluate` | Print the evaluate kernel | `-print-evaluate` |
| `-print-kernels` | Print all kernels as a C library | `-print-kernels` |
| `-print-concrete` | Print the concrete index notation | `-print-concrete` |
| `-print-iteration-graph` | Print the iteration graph in dot format | `-print-iteration-graph` |
| `-print-nocolor` | Print without colors | `-print-nocolor` |
| `-verify` | Compare results of generated and read kernels | `-verify` |

Sources: [tools/taco.cpp:171-190]()

## Scheduling Commands

TACO supports advanced scheduling commands that can be specified via the `-s` option. These commands allow for loop transformations, memory optimizations, and parallelization.

```mermaid
flowchart LR
    subgraph "Scheduling Commands"
        direction LR
        LoopTrans["Loop Transformations"]
        Memory["Memory Optimizations"]
        Parallel["Parallelization"]
    end
    
    subgraph "Loop Transformations"
        direction TB
        Split["split(i, i0, i1, factor)"]
        Reorder["reorder(i1, i2, ...)"]
        Fuse["fuse(i, j, f)"]
    end
    
    subgraph "Memory Optimizations"
        direction TB
        Precompute["precompute(expr, i, iw)"]
        Bound["bound(i, ib, b, type)"]
    end
    
    subgraph "Parallelization"
        direction TB
        Parallelize["parallelize(i, u, strat)"]
        Unroll["unroll(index, factor)"]
    end
    
    LoopTrans --> Split
    LoopTrans --> Reorder
    LoopTrans --> Fuse
    
    Memory --> Precompute
    Memory --> Bound
    
    Parallel --> Parallelize
    Parallel --> Unroll
```

### Loop Transformation Commands

| Command | Description | Example |
|---------|-------------|---------|
| `split(i, i0, i1, factor)` | Splits (strip-mines) an index variable `i` into two nested variables `i0` and `i1` | `-s="split(i, i0, i1, 32)"` |
| `reorder(i1, i2, ...)` | Takes in a new ordering for index variables | `-s="reorder(j, i)"` |
| `fuse(i, j, f)` | Collapses two index variables `i` and `j` into a fused variable `f` | `-s="fuse(i, j, f)"` |
| `pos(i, ipos, tensor)` | Replaces `i` with a position space iterator `ipos` | `-s="pos(i, ipos, A)"` |

Sources: [tools/taco.cpp:221-248](), [tools/taco.cpp:331-369](), [tools/taco.cpp:488-497]()

### Memory Optimization Commands

| Command | Description | Example |
|---------|-------------|---------|
| `precompute(expr, i, iw)` | Precomputes a subexpression `expr` over index `i` with workspace index `iw` | `-s="precompute(A(i,j)*x(j), i, i)"` |
| `bound(i, ib, b, type)` | Adds compile-time constraints on index variable `i` | `-s="bound(i, ib, 100, MaxExact)"` |

Sources: [tools/taco.cpp:237-242](), [tools/taco.cpp:384-486](), [tools/taco.cpp:516-540]()

### Parallelization Commands

| Command | Description | Example |
|---------|-------------|---------|
| `parallelize(i, u, strat)` | Tags an index variable `i` for parallel execution on hardware type `u` | `-s="parallelize(i0, CPUThread, NoRaces)"` |
| `unroll(index, factor)` | Unrolls the loop for index variable `index` by `factor` iterations | `-s="unroll(i, 4)"` |

Hardware units:
- `NotParallel`: Sequential execution
- `GPUBlock`, `GPUWarp`, `GPUThread`: GPU parallelism
- `CPUThread`, `CPUVector`: CPU parallelism

Output race strategies:
- `IgnoreRaces`, `NoRaces`, `Atomics`, `Temporary`, `ParallelReduction`

Sources: [tools/taco.cpp:260-267](), [tools/taco.cpp:542-595]()

## Command Execution Flow

The following diagram illustrates the execution flow of the TACO command-line tool:

```mermaid
flowchart TD
    Start[/"taco command execution"/] --> ParseArgs["Parse command-line arguments"]
    ParseArgs --> ParseExpr["Parse tensor expression"]
    ParseExpr --> LoadTensors["Load tensors from files\nor generate data"]
    LoadTensors --> ApplySchedule{"Apply scheduling\ncommands?"}
    
    ApplySchedule -->|Yes| Schedule["Apply transformations\nto index statement"]
    ApplySchedule -->|No| DefaultSched["Apply default\noptimizations"]
    
    Schedule --> Compile["Compile expression\nto lowered IR"]
    DefaultSched --> Compile
    
    Compile --> GenCode["Generate code\n(C or CUDA)"]
    GenCode --> Execution{"Execute?"}
    
    Execution -->|Yes| Assemble["Assemble tensor storage"]
    Execution -->|No| Output["Output code or IR"]
    
    Assemble --> Compute["Compute tensor values"]
    Compute --> WriteOutput["Write results to files\nor print to console"]
    
    Output --> End[/"Exit"/]
    WriteOutput --> End
```

Sources: [tools/taco.cpp:1041-1503]()

## Examples with Full Command Lines

Here are some examples of complete TACO command lines with explanations:

### Example 1: Sparse Matrix-Vector Multiplication

```
taco "y(i) = A(i,j) * x(j)" -f=A:ds -f=x:d -f=y:d -d=A:1000,1000 -d=x:1000 -g=A:s -g=x:d
```

This command:
- Computes the sparse matrix-vector product `y = A * x`
- Sets `A` as a sparse matrix in CSR format (`ds`)
- Sets `x` and `y` as dense vectors
- Makes `A` a 1000×1000 matrix and `x` a vector of length 1000
- Generates sparse data for `A` and dense data for `x`

### Example 2: Tensor Contraction with Timing

```
taco "C(i,j) = A(i,k) * B(k,j)" -f=A:ds -f=B:ds -f=C:ds -time=10 -write-time=results.csv
```

This command:
- Computes the matrix multiplication `C = A * B`
- Uses CSR format for all matrices
- Times the execution, repeating computation 10 times
- Writes timing results to `results.csv`

### Example 3: Complex Expression with Scheduling

```
taco "D(i,j) = A(i,k) * B(k,j) + C(i,j)" -f=A:ds -f=B:ds -f=C:ds -f=D:ds -s="split(i, i0, i1, 32)" -s="parallelize(i0, CPUThread, NoRaces)"
```

This command:
- Computes `D = A * B + C`
- Uses CSR format for all matrices
- Splits the `i` loop into blocks of size 32
- Parallelizes the outer loop across CPU threads

## Version Information

The TACO command-line tool also supports querying version information with `-version`:

```
$ taco -version
TACO version: <major>.<minor>[+git <hash>]
[Built with OpenMP support.]
[Built with Python support.]
[Built with CUDA support.]

Built on: <date>
CMake build type: <type>
Built with compiler: <compiler_id> C++ version <compiler_version>
```

Sources: [tools/taco.cpp:270-286]()

## Helper Functions

For detailed information about scheduling commands, use:

```
taco -help=scheduling
```

This will display all available scheduling commands with explanations of their parameters and effects.

Sources: [tools/taco.cpp:208-268]()

For general usage information, use:

```
taco -help
```

Sources: [tools/taco.cpp:86-206]()

---

# Page: Tensor Representation

# Tensor Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/format.h](include/taco/format.h)
- [include/taco/storage/pack.h](include/taco/storage/pack.h)
- [include/taco/storage/storage.h](include/taco/storage/storage.h)
- [include/taco/tensor.h](include/taco/tensor.h)
- [src/format.cpp](src/format.cpp)
- [src/storage/pack.cpp](src/storage/pack.cpp)
- [src/storage/storage.cpp](src/storage/storage.cpp)
- [src/tensor.cpp](src/tensor.cpp)
- [tools/taco.cpp](tools/taco.cpp)

</details>



This page describes the tensor representation system in TACO (Tensor Algebra Compiler), explaining how tensors are stored, formatted, and accessed throughout the compiler infrastructure. For information about tensor storage implementation details, see [Tensor Storage](#2.1), and for details about available tensor formats, see [Tensor Formats](#2.2).

## Overview

The tensor representation system in TACO provides a flexible way to define and manipulate tensors with different storage formats, enabling efficient computation of tensor algebraic expressions across various sparsity patterns. The system includes abstractions for tensor objects, storage formats, and efficient data layout.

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
    
    class Tensor~T~ {
        +operator()
        +at()
        +insert()
    }
    
    class Format {
        +vector~ModeFormatPack~ modeFormatPacks
        +vector~int~ modeOrdering
    }
    
    class ModeFormat {
        +isOrdered()
        +isUnique()
        +isCompact()
    }
    
    class ModeFormatPack {
        +vector~ModeFormat~ modeFormats
    }
    
    class TensorStorage {
        +Index index
        +Array values
        +Datatype componentType
        +Literal fillValue
    }
    
    Tensor~T~ --|> TensorBase : inherits from
    TensorBase --> TensorStorage : contains
    TensorBase --> Format : has
    Format --> ModeFormatPack : contains
    ModeFormatPack --> ModeFormat : contains
```

Sources: [include/taco/tensor.h:42-686](), [include/taco/format.h:21-74](), [include/taco/storage/storage.h:27-77]()

## Key Classes

### TensorBase and Tensor\<T\>

The `TensorBase` class serves as the foundational class for all tensors in TACO. It provides functionality common to all tensors regardless of their data type. The templated `Tensor<T>` class inherits from `TensorBase` and provides type-specific operations.

Key features of the `TensorBase` class include:

- Tensor creation with various formats
- Storage management
- Compilation of tensor operations
- Assembly and computation mechanisms
- Index notation construction (through the `operator()` method)

```mermaid
classDiagram
    class TensorBase {
        -Content* content
        +TensorBase()
        +TensorBase(Datatype ctype)
        +TensorBase(string name, Datatype ctype)
        +TensorBase(Datatype ctype, vector~int~ dimensions, Format format)
        +getOrder()
        +getDimension(int mode)
        +getFormat()
        +getStorage()
        +operator()(vector~IndexVar~ indices)
        +compile()
        +assemble()
        +compute()
        +pack()
    }
    
    class Tensor~T~ {
        +Tensor()
        +Tensor(string name)
        +Tensor(T value)
        +Tensor(vector~int~ dimensions, Format format)
        +at(vector~int~ coords)
        +insert(vector~int~ coords, T value)
        +begin()
        +end()
    }
    
    class Content {
        +string name
        +Datatype dataType
        +vector~int~ dimensions
        +TensorStorage storage
        +Assignment assignment
        +shared_ptr~Module~ module
    }
    
    Tensor~T~ --|> TensorBase : inherits from
    TensorBase --> Content : contains
```

Sources: [include/taco/tensor.h:42-555](), [src/tensor.cpp:52-205]()

### Format

The `Format` class describes the data layout of a tensor and the sparse index data structures that define the locations of non-zero tensor components. It specifies how each mode (dimension) of the tensor is stored.

```mermaid
classDiagram
    class Format {
        -vector~ModeFormatPack~ modeFormatPacks
        -vector~int~ modeOrdering
        -vector~vector~Datatype~~ levelArrayTypes
        +Format()
        +Format(ModeFormat modeFormat)
        +Format(vector~ModeFormatPack~ modeFormatPacks)
        +Format(vector~ModeFormatPack~ modeFormatPacks, vector~int~ modeOrdering)
        +getOrder()
        +getModeFormats()
        +getModeFormatPacks()
        +getModeOrdering()
        +getLevelArrayTypes()
    }
    
    class ModeFormat {
        -shared_ptr~ModeFormatImpl~ impl
        +static ModeFormat Dense
        +static ModeFormat Compressed
        +static ModeFormat Sparse
        +static ModeFormat Singleton
        +getName()
        +isOrdered()
        +isUnique()
        +isBranchless()
        +isCompact()
    }
    
    class ModeFormatPack {
        -vector~ModeFormat~ modeFormats
        +ModeFormatPack(vector~ModeFormat~ modeFormats)
        +ModeFormatPack(ModeFormat modeFormat)
        +getModeFormats()
    }
    
    Format --> ModeFormatPack : contains
    ModeFormatPack --> ModeFormat : contains
```

Sources: [include/taco/format.h:21-74](), [include/taco/format.h:84-165](), [include/taco/format.h:168-180](), [src/format.cpp:20-134]()

### TensorStorage

The `TensorStorage` class manages the concrete storage for tensor data. It consists of a value array that contains the tensor values and an index structure for each mode.

```mermaid
classDiagram
    class TensorStorage {
        -Content* content
        +TensorStorage(Datatype componentType, vector~int~ dimensions, Format format, Literal fillVal)
        +getFormat()
        +getComponentType()
        +getOrder()
        +getDimensions()
        +getIndex()
        +getValues()
        +getFillValue()
        +getSizeInBytes()
        +setIndex(Index index)
        +setValues(Array values)
    }
    
    class Content {
        +Datatype componentType
        +vector~int~ dimensions
        +Format format
        +taco_tensor_t* tensorData
        +Index index
        +Array values
        +Literal fillValue
    }
    
    class Index {
        +Format format
        +vector~ModeIndex~ modeIndices
    }
    
    class Array {
        +void* data
        +Datatype type
        +size_t size
    }
    
    TensorStorage --> Content : contains
    Content --> Index : contains
    Content --> Array : contains
    Content --> Format : contains
```

Sources: [include/taco/storage/storage.h:27-77](), [src/storage/storage.cpp:20-69](), [src/storage/storage.cpp:71-196]()

## Storage Formats

TACO supports multiple storage formats for tensors, allowing efficient representation of different sparsity patterns. The format system is designed to be extensible, supporting both built-in formats and custom formats.

### Built-in Formats

TACO provides several built-in formats:

| Format | Description | Application |
|--------|-------------|-------------|
| Dense | Stores all elements contiguously | Dense vectors and matrices |
| Compressed/Sparse | Stores only non-zero elements using compressed storage | Sparse matrices and tensors (CSR, CSC, etc.) |
| Singleton | Stores coordinates of non-zero elements | Used in coordinate format (COO) |

```mermaid
graph TD
    subgraph "Format Hierarchy"
        F["Format"] --> P["ModeFormatPack"]
        P --> M["ModeFormat"]
        M --> |"Built-in Types"| Types
    end
    
    subgraph "Types"
        D["Dense"] 
        C["Compressed/Sparse"]
        S["Singleton"]
    end
    
    subgraph "Common Formats"
        CSR["CSR (Dense, Sparse)"]
        CSC["CSC (Dense, Sparse)"]
        DCSR["DCSR (Sparse, Sparse)"]
        DCSC["DCSC (Sparse, Sparse)"]
        COO["COO (coordinates)"]
    end
```

Sources: [include/taco/format.h:187-206](), [src/format.cpp:383-440]()

### Format Configuration

A tensor's format is defined by:

1. **Mode Formats**: How each mode (dimension) is stored
2. **Mode Ordering**: The order in which modes are stored
3. **Level Array Types**: Data types used for index arrays

The `Format` class allows you to configure these aspects:

```cpp
// CSR format (Dense row, Sparse column)
Format csr({Dense, Sparse}, {0, 1});

// CSC format (Dense column, Sparse row)
Format csc({Dense, Sparse}, {1, 0});

// DCSR format (Sparse row, Sparse column)
Format dcsr({Sparse, Sparse}, {0, 1});
```

Sources: [include/taco/format.h:21-74](), [src/format.cpp:23-45](), [src/format.cpp:402-406]()

## Tensor Packing

Tensor packing is the process of organizing tensor coordinates and values according to the specified format. This process is crucial for efficient storage and computation.

```mermaid
flowchart TB
    subgraph "Packing Process"
        coords["Coordinates (i,j,k,...) -> value"]
        pack["Pack Function"]
        storage["TensorStorage"]
        
        coords --> pack
        pack --> storage
    end
    
    subgraph "Storage Components"
        idx["Index Structure"]
        vals["Values Array"]
        
        storage --> idx
        storage --> vals
    end
```

The packing process:

1. Takes coordinates and values as input
2. Organizes them according to the specified format
3. Creates appropriate index structures based on mode formats
4. Stores the values in a contiguous array

Sources: [src/storage/pack.cpp:57-196](), [src/tensor.cpp:294-463]()

### Coordinate Sorting and Processing

Before packing, coordinates are sorted lexicographically according to the mode ordering specified in the format. This ensures efficient iteration during computation.

For sparse formats, the packing process:
1. Identifies unique entries in each mode
2. Creates appropriate index arrays (e.g., position and index arrays for compressed formats)
3. Recursively processes each segment of coordinates

Sources: [src/storage/pack.cpp:36-55](), [src/storage/pack.cpp:121-196](), [src/tensor.cpp:399-422]()

## Tensor Operations

Tensors in TACO support various operations:

1. **Creation**: Creating tensors with specific formats
2. **Access**: Reading tensor elements using coordinates
3. **Insertion**: Adding values at specific coordinates
4. **Computation**: Evaluating expressions involving tensors

```mermaid
sequenceDiagram
    participant U as User
    participant T as Tensor
    participant S as TensorStorage
    participant P as PackingSystem
    
    U->>T: Create tensor with format
    T->>S: Initialize storage
    
    U->>T: Insert(coords, value)
    T->>T: Store in coordinate buffer
    
    U->>T: Pack()
    T->>P: Process coordinates
    P->>S: Create index structure
    P->>S: Store values
    
    U->>T: Access/Compute
    T->>S: Query storage
    S->>U: Return value/result
```

Sources: [include/taco/tensor.h:134-145](), [src/tensor.cpp:294-463](), [src/tensor.cpp:804-858]()

## Integration with the TACO System

The tensor representation system integrates with other components of TACO:

1. **Index Notation**: Tensors are used to create index expressions through the `operator()` method
2. **Compilation**: Tensor operations are compiled into efficient code
3. **Execution**: Compiled code operates on the tensor storage

```mermaid
graph LR
    subgraph "Tensor Representation System"
        TB["TensorBase"]
        TS["TensorStorage"]
        F["Format"]
    end
    
    subgraph "Other TACO Components"
        IN["Index Notation"]
        L["Lowering"]
        CG["Code Generation"]
        E["Execution"]
    end
    
    TB --> IN
    TB --> TS
    TS --> F
    IN --> L
    L --> CG
    CG --> E
    E --> TS
```

Sources: [src/tensor.cpp:473-577](), [src/tensor.cpp:605-672](), [src/tensor.cpp:777-858]()

## Memory Management

The tensor representation system uses shared pointers (`std::shared_ptr`) to manage the lifetime of tensor data. This allows multiple `Tensor` objects to reference the same underlying data without copying. When the last reference to a tensor's data is released, the memory is automatically deallocated.

```mermaid
graph TD
    T1["Tensor A"] --> C["Shared Content"]
    T2["Tensor B (copy of A)"] --> C
    C --> S["TensorStorage"]
    C --> M["Module (Compiled Code)"]
    S --> I["Index"]
    S --> V["Values"]
```

Sources: [include/taco/tensor.h:541-542](), [src/tensor.cpp:51-150]()

## Conclusion

The tensor representation system in TACO provides a flexible and efficient way to store and manipulate tensors with different storage formats. It forms the foundation of TACO's ability to generate efficient code for tensor algebra operations on both dense and sparse tensors.

---

# Page: Tensor Storage

# Tensor Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/storage/array.h](include/taco/storage/array.h)
- [include/taco/storage/index.h](include/taco/storage/index.h)
- [include/taco/storage/pack.h](include/taco/storage/pack.h)
- [include/taco/storage/storage.h](include/taco/storage/storage.h)
- [src/storage/array.cpp](src/storage/array.cpp)
- [src/storage/index.cpp](src/storage/index.cpp)
- [src/storage/pack.cpp](src/storage/pack.cpp)
- [src/storage/storage.cpp](src/storage/storage.cpp)

</details>



The Tensor Storage system in TACO provides data structures for storing tensor data efficiently in various formats, with particular emphasis on sparse tensor representations. It manages both the values of a tensor and the indices that describe its structure. This page describes the core components of the tensor storage system and how they work together. For information about the tensor formats themselves, see [Tensor Formats](#2.2).

## Core Components

The tensor storage system consists of these main components:

1. **TensorStorage** - The primary class that holds tensor data
2. **Array** - A low-level data container for storing values and indices
3. **Index** - Represents the structure of indices for a tensor
4. **ModeIndex** - Represents indices for a single mode (dimension)

### TensorStorage Class

The `TensorStorage` class is the central component that maintains all data needed to represent a tensor:

```mermaid
classDiagram
    class TensorStorage {
        +Datatype componentType
        +vector<int> dimensions
        +Format format
        +Index index
        +Array values
        +Literal fillValue
        +getSizeInBytes()
        +getComponentType()
        +getOrder()
        +getDimensions()
        +getIndex()
        +getValues()
        +getFillValue()
    }
```

Key responsibilities of the `TensorStorage` class include:

- Storing the tensor's component type, dimensions, and format
- Managing the index structure that describes non-zero elements
- Storing the tensor's actual values in an Array
- Providing a fillValue for default values in sparse representations
- Converting to a C-compatible `taco_tensor_t` structure for kernel execution

The `TensorStorage` class uses the PIMPL (Pointer to Implementation) pattern with a private `Content` struct that holds the actual data, allowing for efficient memory management and API stability.

Sources: [include/taco/storage/storage.h:23-77](), [src/storage/storage.cpp:19-69]()

### Array Class

The `Array` class is a smart container for raw memory with type information:

```mermaid
classDiagram
    class Array {
        +Datatype type
        +void* data
        +size_t size
        +Policy policy
        +getData()
        +getSize()
        +getType()
        +get(size_t)
        +operator[](int)
        +zero()
    }
    
    class Policy {
        <<enumeration>>
        UserOwns
        Free
        Delete
    }
    
    Array --> Policy
```

The `Array` class features:

- Type-aware memory management with different reclamation policies
- Support for various data types (integers, floats, complex numbers)
- Access methods to retrieve typed values
- Memory ownership management through the Policy enum

Sources: [include/taco/storage/array.h:12-50](), [src/storage/array.cpp:16-127]()

## Index Structure

The index structure in TACO enables efficient navigation of tensor data, especially for sparse tensors.

### Index Class

The `Index` class represents the complete indexing structure of a tensor:

```mermaid
classDiagram
    class Index {
        +Format format
        +vector<ModeIndex> indices
        +getFormat()
        +numModeIndices()
        +getModeIndex(int)
        +getSize()
    }
    
    class ModeIndex {
        +vector<Array> indexArrays
        +numIndexArrays()
        +getIndexArray(int)
    }
    
    Index --> ModeIndex : contains
```

The `Index` class:
- Stores the format of the tensor
- Contains a collection of ModeIndex objects (one per mode/dimension)
- Provides methods to access mode indices
- Calculates the total size (number of elements) in the tensor

Sources: [include/taco/storage/index.h:15-48](), [src/storage/index.cpp:14-67]()

### ModeIndex Class

The `ModeIndex` class represents the indexing for a single mode (dimension):

- Contains arrays that store the index data for a specific mode
- The number and purpose of these arrays depend on the mode's format
- For dense modes: typically contains one array storing the dimension size
- For sparse modes: typically contains two arrays (position/pointer and indices)

Sources: [include/taco/storage/index.h:53-76](), [src/storage/index.cpp:84-106]()

## Tensor Storage Structure Diagram

The following diagram shows how these components fit together to form the complete tensor storage system:

```mermaid
classDiagram
    class TensorStorage {
        +Datatype componentType
        +vector<int> dimensions
        +Format format
        +Index index
        +Array values
    }
    
    class Index {
        +Format format
        +vector<ModeIndex> indices
    }
    
    class ModeIndex {
        +vector<Array> indexArrays
    }
    
    class Array {
        +Datatype type
        +void* data
        +size_t size
        +Policy policy
    }
    
    TensorStorage --> Index : contains
    TensorStorage --> Array : contains values
    Index --> ModeIndex : contains
    ModeIndex --> Array : contains
```

Sources: [include/taco/storage/storage.h:23-77](), [include/taco/storage/index.h:15-76]()

## Memory Layout for Different Formats

The storage layout varies significantly depending on the tensor format:

```mermaid
graph TD
    subgraph "Dense Format"
        DenseTensor["Dense Tensor"] --> DenseIndex["Index (dimension sizes only)"]
        DenseTensor --> DenseValues["Values Array (all elements)"]
    end
    
    subgraph "CSR Format (Sparse Matrix)"
        SparseTensor["Sparse Tensor"] --> RowIndex["Mode 0 Index (dimension size)"]
        SparseTensor --> ColIndex["Mode 1 Index (pos + idx arrays)"]
        SparseTensor --> SparseValues["Values Array (non-zeros only)"]
        
        RowIndex --> RowSize["Size Array"]
        ColIndex --> PosArray["Position Array"]
        ColIndex --> IdxArray["Index Array"]
    end
```

For a dense tensor, values are stored contiguously, and the index only contains dimension sizes.

For a sparse tensor, the index contains more complex structures:
- Position arrays that mark the start of each segment
- Index arrays that store the coordinates of non-zero values
- Only non-zero values are stored in the values array

Sources: [src/storage/storage.cpp:134-176](), [src/storage/index.cpp:53-67]()

## Packing Tensors

The `pack` function is responsible for converting tensor coordinates and values into the storage format:

```mermaid
graph TD
    InputCoords["Coordinates (vector<TypedIndexVector>)"] --> Pack["pack function"]
    InputVals["Values (raw pointer)"] --> Pack
    Format["Format object"] --> Pack
    Dimensions["Dimensions (vector<int>)"] --> Pack
    ComponentType["Datatype"] --> Pack
    
    Pack --> Storage["TensorStorage"]
    
    Storage --> IndexObj["Index"]
    Storage --> ValuesArray["Values Array"]
    
    IndexObj --> ModeIndices["Mode Indices"]
    ModeIndices --> IndexArrays["Index Arrays"]
```

The packing process:
1. Takes coordinate vectors and values as input
2. Creates appropriate index structures based on the format
3. Packs values into a format-appropriate array
4. Creates and returns a complete TensorStorage object

The process is format-aware, with different packing strategies for different format types (Dense, Sparse, etc.).

Sources: [include/taco/storage/pack.h:26-52](), [src/storage/pack.cpp:58-196]()

## Memory Management

The tensor storage system uses smart memory management with various policies:

| Policy | Description | Effect |
|--------|-------------|--------|
| UserOwns | User manages memory | Array doesn't free memory |
| Free | C-style allocation | Array uses `free()` to release memory |
| Delete | C++ allocation | Array uses `delete[]` to release memory |

The `Array` class handles memory reclamation based on these policies, while the `TensorStorage` class manages the lifetime of the overall structure.

Sources: [include/taco/storage/array.h:16-19](), [src/storage/array.cpp:22-88]()

## Interacting with TensorStorage

The TensorStorage class provides methods to access its components:

```cpp
// Getting the format, dimensions, and component type
const Format& format = storage.getFormat();
const vector<int>& dimensions = storage.getDimensions();
Datatype type = storage.getComponentType();

// Accessing index and values
const Index& index = storage.getIndex();
const Array& values = storage.getValues();

// Converting to C-compatible structure
taco_tensor_t* tensorData = storage; // Implicit conversion
```

It also provides a way to calculate the memory usage of the tensor:

```cpp
size_t memoryUsage = storage.getSizeInBytes();
```

Sources: [src/storage/storage.cpp:76-125]()

## Integration with the Rest of TACO

The TensorStorage system serves as a foundation for the TACO tensor compiler:

1. It provides the data structures needed to represent tensors in various formats
2. It enables efficient storage and traversal of sparse tensors
3. It interfaces with the code generation system through the `taco_tensor_t` C structure
4. It supports the transformation and lowering processes through its index structures

This abstraction allows TACO to generate efficient code for tensor operations regardless of the underlying storage format.

---

# Page: Tensor Formats

# Tensor Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/format.h](include/taco/format.h)
- [include/taco/tensor.h](include/taco/tensor.h)
- [src/format.cpp](src/format.cpp)
- [src/tensor.cpp](src/tensor.cpp)
- [tools/taco.cpp](tools/taco.cpp)

</details>



## Purpose

This document describes the tensor format system in TACO, which defines how tensors are laid out in memory and accessed. Tensor formats specify the data structures used to store tensor values and the associated indices that enable efficient operations on sparse tensors.

For information about the actual storage of tensor data, see [Tensor Storage](#2.1). For information about data types used in tensors, see [Data Types and Dimensions](#2.3).

## Format Overview

In TACO, a tensor's format defines:
1. How each dimension (mode) of the tensor is stored (dense, sparse, singleton)
2. The ordering of dimensions in memory
3. Properties of each dimension's storage (ordered, unique, etc.)

```mermaid
classDiagram
    class Format {
        +vector~ModeFormatPack~ modeFormatPacks
        +vector~int~ modeOrdering
        +getOrder()
        +getModeFormats()
    }
    
    class ModeFormatPack {
        +vector~ModeFormat~ modeFormats
        +getModeFormats()
    }
    
    class ModeFormat {
        +Property properties
        +isFull()
        +isOrdered()
        +isUnique()
        +isBranchless()
        +isCompact()
        +isZeroless()
        +isPadded()
    }
    
    Format --> ModeFormatPack : contains
    ModeFormatPack --> ModeFormat : contains
```
Sources: [include/taco/format.h:20-74](), [src/format.cpp:20-102]()

## Format Class

The `Format` class describes the overall format of a tensor, specifying how each mode (dimension) is stored and the ordering of modes.

```mermaid
flowchart LR
    subgraph "Format Definition"
        F["Format"] --> |"consists of"| MFP["ModeFormatPacks"]
        F --> |"defines"| MO["Mode Ordering"]
        MFP --> |"contains"| MF["ModeFormats"]
    end
```
Sources: [include/taco/format.h:21-74](), [src/format.cpp:20-102]()

A Format can be created in several ways:
- For a scalar (0th-order tensor): `Format()`
- For a vector (1st-order tensor): `Format(ModeFormat)`
- For higher-order tensors: `Format(vector<ModeFormatPack>)` or `Format(vector<ModeFormatPack>, vector<int>)`

Key Format methods:
- `getOrder()`: Returns the number of modes (dimensions) in the format
- `getModeFormats()`: Returns the storage types of all modes
- `getModeFormatPacks()`: Returns the mode format packs
- `getModeOrdering()`: Returns the ordering of modes in storage

## Mode Formats

Mode formats define how individual dimensions of a tensor are stored. TACO provides several predefined mode formats:

```mermaid
classDiagram
    class ModeFormat {
        +getName()
        +hasProperties()
        +isFull()
        +isOrdered()
        +isUnique()
        +isBranchless()
        +isCompact()
    }
    
    class DenseModeFormat {
    }
    
    class CompressedModeFormat {
    }
    
    class SingletonModeFormat {
    }
    
    ModeFormat <|-- DenseModeFormat : implementation
    ModeFormat <|-- CompressedModeFormat : implementation
    ModeFormat <|-- SingletonModeFormat : implementation
    
    note for ModeFormat "Predefined formats:\n- Dense\n- Compressed (Sparse)\n- Singleton"
```
Sources: [include/taco/format.h:84-165](), [src/format.cpp:136-331]()

### Dense Format

The Dense format stores all elements of a mode, including zeros, in a contiguous array. It's efficient for dimensions with few zeros.

### Compressed/Sparse Format

The Compressed format (also called Sparse) only stores non-zero elements along with index information. It uses two arrays:
- Position array: Stores the starting position of each row/slice in the values array
- Index array: Stores the column/position indices of non-zero values

### Singleton Format

The Singleton format is used for dimensions where each coordinate has at most one non-zero value. It's often used in COO (Coordinate) format for secondary dimensions.

## Mode Format Properties

Mode formats can have various properties that affect their behavior:

| Property | Description |
|----------|-------------|
| FULL / NOT_FULL | Whether all elements (including zeros) are stored |
| ORDERED / NOT_ORDERED | Whether elements are stored in order of their coordinates |
| UNIQUE / NOT_UNIQUE | Whether duplicate coordinates are allowed |
| BRANCHLESS / NOT_BRANCHLESS | Whether iteration requires branching |
| COMPACT / NOT_COMPACT | Whether the storage is memory-efficient |
| ZEROLESS / NOT_ZEROLESS | Whether explicit zeros are stored |
| PADDED / NOT_PADDED | Whether padding is added for alignment |

These properties can be queried with methods like `isOrdered()`, `isUnique()`, etc.

Sources: [include/taco/format.h:98-102](), [src/format.cpp:144-233]()

## Mode Format Packs

A `ModeFormatPack` groups multiple `ModeFormat` objects that share the same physical storage. This allows for more efficient storage representations.

```mermaid
flowchart TD
    subgraph "Example: 3D Tensor Format"
        F["Format"] --> MFP1["ModeFormatPack #1"]
        F --> MFP2["ModeFormatPack #2"]
        MFP1 --> MF1["Dense"]
        MFP2 --> MF2["Compressed"]
        MFP2 --> MF3["Singleton"]
    end
```
Sources: [include/taco/format.h:168-184](), [src/format.cpp:334-379]()

## Predefined Formats

TACO provides several predefined formats for common tensor storage patterns:

```mermaid
flowchart LR
    subgraph "Predefined Matrix Formats"
        CSR["CSR (Compressed Sparse Row)"] --> |"modes"| CSR_MODES["Dense, Sparse"]
        CSR --> |"ordering"| CSR_ORD["0, 1"]
        
        CSC["CSC (Compressed Sparse Column)"] --> |"modes"| CSC_MODES["Dense, Sparse"]
        CSC --> |"ordering"| CSC_ORD["1, 0"]
        
        DCSR["DCSR (Doubly Compressed Sparse Row)"] --> |"modes"| DCSR_MODES["Sparse, Sparse"]
        DCSR --> |"ordering"| DCSR_ORD["0, 1"]
        
        DCSC["DCSC (Doubly Compressed Sparse Column)"] --> |"modes"| DCSC_MODES["Sparse, Sparse"]
        DCSC --> |"ordering"| DCSC_ORD["1, 0"]
    end
```
Sources: [include/taco/format.h:187-206](), [src/format.cpp:383-440]()

### CSR and CSC Formats

CSR (Compressed Sparse Row) and CSC (Compressed Sparse Column) are common formats for sparse matrices:

- **CSR**: The first mode is Dense, and the second mode is Sparse with mode ordering [0,1]
- **CSC**: The first mode is Dense, and the second mode is Sparse with mode ordering [1,0]

### DCSR and DCSC Formats

DCSR (Doubly Compressed Sparse Row) and DCSC (Doubly Compressed Sparse Column) are similar to CSR and CSC but with both modes stored as Sparse:

- **DCSR**: Both modes are Sparse with mode ordering [0,1]
- **DCSC**: Both modes are Sparse with mode ordering [1,0]

### COO Format

The COO (Coordinate) format is a flexible format for any tensor order. It's created with:

```
COO(int order, bool isUnique = true, bool isOrdered = true, 
    bool isAoS = false, const std::vector<int>& modeOrdering = {})
```

For a 2D tensor, it typically consists of a Compressed first mode and a Singleton second mode.

Sources: [src/format.cpp:408-431]()

## Format in Tensor Storage

The Format class is crucial for the TensorBase and TensorStorage classes, determining how tensor data is stored and accessed.

```mermaid
classDiagram
    class TensorBase {
        +Format format
        +TensorStorage storage
        +getFormat()
    }
    
    class TensorStorage {
        +Format format
        +Index index
        +Array values
    }
    
    class Index {
        +Format format
        +vector~ModeIndex~ modeIndices
    }
    
    class ModeIndex {
        +vector~Array~ indexArrays
    }
    
    TensorBase --> TensorStorage : contains
    TensorStorage --> Index : contains
    TensorStorage --> Format : has format
    Index --> Format : references
    Index --> ModeIndex : contains
```
Sources: [include/taco/tensor.h:45-165](), [src/tensor.cpp:51-165]()

When a tensor is created, its format determines:
1. How indices are initialized ([src/tensor.cpp:129-137]())
2. How coordinates are packed ([src/tensor.cpp:294-463]())
3. How values are accessed during iteration ([include/taco/tensor.h:342-367]())

## Example Format Usage

Creating a tensor with a specific format:

```cpp
// Create a CSR matrix
Tensor<double> A({100, 100}, CSR);

// Create a tensor with custom format
std::vector<ModeFormatPack> modeTypes = {Dense, Compressed};
Format customFormat(modeTypes, {0, 1});
Tensor<double> B({100, 100}, customFormat);
```

The format information is stored in the TensorBase class ([include/taco/tensor.h:108-108]()) and is used during tensor operations to determine how to:
1. Pack coordinates ([src/tensor.cpp:294-463]())
2. Generate iteration code ([src/tensor.cpp:953-1020]())
3. Compile tensor expressions ([src/tensor.cpp:604-674]())

Sources: [include/taco/tensor.h:67-70](), [src/tensor.cpp:112-146]()

## Format Initialization

When a format is specified without explicit coordinate types, TACO automatically initializes appropriate types:

```cpp
// Initialize coordinate types for the format
static Format initFormat(Format format) {
  // Sets appropriate array types for each mode format
  // Dense: Int32
  // Sparse: Int32, Int32
  // Singleton: Int32, Int32
}
```

This initialization occurs when a tensor is created with a specific format ([src/tensor.cpp:87-110]()).

Sources: [src/tensor.cpp:87-110]()

---

# Page: Data Types and Dimensions

# Data Types and Dimensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/type.h](include/taco/type.h)
- [src/type.cpp](src/type.cpp)
- [test/test_tensors.cpp](test/test_tensors.cpp)
- [test/test_tensors.h](test/test_tensors.h)

</details>



This page documents TACO's type system, including the `Datatype`, `Dimension`, `Shape`, and `Type` classes. These components are fundamental to representing tensors in TACO and are used throughout the system to specify tensor properties. For information about tensor formats and storage, see [Tensor Formats](#2.2) and [Tensor Storage](#2.1).

## Datatype Class

The `Datatype` class represents the primitive data types of tensor components in TACO. These types include boolean, integers, unsigned integers, floating-point, and complex numbers at various precisions.

```mermaid
classDiagram
    class Datatype {
        +Kind kind
        +Kind getKind()
        +bool isBool()
        +bool isUInt()
        +bool isInt()
        +bool isFloat()
        +bool isComplex()
        +int getNumBytes()
        +int getNumBits()
    }
    
    class "Datatype::Kind" {
        Bool
        UInt8, UInt16, UInt32, UInt64, UInt128
        Int8, Int16, Int32, Int64, Int128
        Float32, Float64
        Complex64, Complex128
        Undefined
    }
    
    Datatype --> "Datatype::Kind" : contains
```

Sources: [include/taco/type.h:16-64](), [src/type.cpp:16-111]()

### Available Data Types

TACO provides the following predefined data types:

| Type Name | Description | Size (bits) |
|-----------|-------------|-------------|
| `Bool` | Boolean values | Platform-dependent |
| `UInt8`, `UInt16`, `UInt32`, `UInt64`, `UInt128` | Unsigned integers | 8, 16, 32, 64, 128 |
| `Int8`, `Int16`, `Int32`, `Int64`, `Int128` | Signed integers | 8, 16, 32, 64, 128 |
| `Float32`, `Float64` | Floating-point numbers | 32, 64 |
| `Complex64`, `Complex128` | Complex numbers | 64, 128 |

These types can be accessed through global variables (e.g., `Bool`, `Int32`, `Float64`) or through helper functions:

```
Int(bits)     // Create an integer type with specified bits
UInt(bits)    // Create an unsigned integer type with specified bits
Float(bits)   // Create a floating-point type with specified bits
Complex(bits) // Create a complex type with specified bits
```

Sources: [include/taco/type.h:71-89](), [src/type.cpp:155-219]()

### Type Detection and Promotion

TACO includes a template system that automatically maps C++ types to TACO data types:

```mermaid
flowchart LR
    subgraph "C++ Types"
        bool --> type["type<T>()"]
        char --> type
        int --> type
        long --> type
        float --> type
        double --> type
        complex["std::complex<T>"] --> type
    end
    
    subgraph "TACO Datatypes"
        type --> Bool
        type --> Int["Int8/16/32/64/128"]
        type --> UInt["UInt8/16/32/64/128"]
        type --> Float["Float32/64"]
        type --> Complex["Complex64/128"]
    end
```

The system also provides a `max_type()` function to determine the higher-precision type between two types, which is useful for type promotion in operations.

Sources: [include/taco/type.h:93-160](), [src/type.cpp:48-78]()

## Dimension Class

The `Dimension` class represents a single dimension of a tensor. Dimensions can be:
- Fixed size (with a specific size)
- Variable size (determined at runtime)
- Sized by an index variable

```mermaid
classDiagram
    class Dimension {
        +bool isVariable()
        +bool isFixed()
        +size_t getSize()
        +bool isIndexVarSized()
        +IndexVar getIndexVarSize()
    }
    
    class "Dimension::Content" {
        +size_t size
        +IndexVar indexVar
        +bool indexVarDefined
    }
    
    Dimension --> "Dimension::Content" : contains
```

Sources: [include/taco/type.h:209-236](), [src/type.cpp:221-278]()

### Dimension Types

| Dimension Type | Constructor | Description |
|----------------|-------------|-------------|
| Variable | `Dimension()` | Size determined at runtime |
| Fixed | `Dimension(size_t size)` | Fixed size known at compile time |
| Index-var sized | `Dimension(IndexVar indexVar)` | Size defined by an index variable |

Fixed dimensions enable compile-time optimizations, while variable dimensions provide flexibility for runtime-determined sizes.

Sources: [src/type.cpp:228-243]()

## Shape Class

The `Shape` class represents the complete shape of a tensor, consisting of a collection of dimensions. It defines the size along each mode of the tensor.

```mermaid
classDiagram
    class Shape {
        +Shape()
        +Shape(initializer_list<Dimension>)
        +Shape(vector<Dimension>)
        +int getOrder()
        +Dimension getDimension(size_t i)
        +begin()
        +end()
    }
    
    class Dimension {
        +bool isFixed()
        +bool isVariable()
        +size_t getSize()
    }
    
    Shape --> Dimension : contains many
```

The order of a shape (number of dimensions) determines the tensor's rank. For example, a matrix has order 2, while a scalar has order 0.

Sources: [include/taco/type.h:246-271](), [src/type.cpp:281-330]()

### Creating Shapes

Shapes can be created in multiple ways:

```
Shape()                               // Empty shape (for scalars)
Shape({Dimension(3), Dimension(4)})   // 3×4 matrix
Shape(vector<Dimension>{...})         // From vector of dimensions
```

Sources: [src/type.cpp:282-289]()

## Type Class

The `Type` class combines a `Datatype` with a `Shape` to fully describe a tensor's type. It represents both what kind of data the tensor stores and its dimensionality.

```mermaid
classDiagram
    class Type {
        +Type()
        +Type(Datatype, Shape)
        +Datatype getDataType()
        +int getOrder()
        +Shape getShape()
    }
    
    class Datatype {
        +Kind getKind()
        +int getNumBits()
    }
    
    class Shape {
        +int getOrder()
        +Dimension getDimension(size_t)
    }
    
    Type --> Datatype : has
    Type --> Shape : has
```

The default type is a double-precision floating-point scalar.

Sources: [include/taco/type.h:281-301](), [src/type.cpp:334-374]()

### Type System in Action

The following diagram shows how the type system components work together to define tensor types in TACO:

```mermaid
flowchart TD
    subgraph "Tensor Type Definition"
        Tensor["Tensor<double>"] --> |"has"| TensorType["Type"]
        TensorType --> |"contains"| DType["Datatype (Float64)"]
        TensorType --> |"contains"| TShape["Shape"]
        TShape --> |"contains"| Dim1["Dimension(5)"]
        TShape --> |"contains"| Dim2["Dimension()"]
        TShape --> |"contains"| Dim3["Dimension(IndexVar)"]
    end
    
    subgraph "Memory Representation"
        TensorType -.-> |"determines"| Storage["TensorStorage"]
        DType -.-> |"determines"| ElementSize["Element Size"]
        TShape -.-> |"determines"| ArraySize["Array Dimensions"]
    end
```

Sources: [include/taco/type.h:281-305]()

## Usage in TACO

In TACO, types and dimensions are used to define tensors and their properties. Here's how they're typically used:

1. **Tensor Creation**: When creating a tensor, you specify its data type and dimensions
2. **Type Checking**: Operations between tensors validate type compatibility
3. **Code Generation**: The type system influences code generation for efficient tensor operations

### Type Unions

TACO also provides two union types for internal use:

1. `ComponentTypeUnion`: Stores values of any supported data type for tensor components
2. `IndexTypeUnion`: Stores values for tensor indices (limited to 64-bits for better performance)

These unions are used internally for representing tensor data and indices in a type-generic way.

Sources: [include/taco/type.h:162-201]()

## Related Functions

The type system includes several utility functions:

- Equality operators for comparing types, dimensions, and shapes
- Stream operators for printing readable representations
- The `isScalar()` function to check if a type represents a scalar (0-order tensor)

Sources: [src/type.cpp:113-145](), [src/type.cpp:267-278](), [src/type.cpp:307-323](), [src/type.cpp:352-374]()

---

# Page: Index Notation

# Index Notation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/index_notation_nodes.h](include/taco/index_notation/index_notation_nodes.h)
- [include/taco/index_notation/index_notation_printer.h](include/taco/index_notation/index_notation_printer.h)
- [include/taco/index_notation/index_notation_rewriter.h](include/taco/index_notation/index_notation_rewriter.h)
- [include/taco/index_notation/index_notation_visitor.h](include/taco/index_notation/index_notation_visitor.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/index_notation_printer.cpp](src/index_notation/index_notation_printer.cpp)
- [src/index_notation/index_notation_rewriter.cpp](src/index_notation/index_notation_rewriter.cpp)
- [src/index_notation/index_notation_visitor.cpp](src/index_notation/index_notation_visitor.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)

</details>



Index Notation is the core representation system in TACO (Tensor Algebra Compiler) that allows users to express tensor computations in a mathematical notation similar to Einstein summation convention. This page explains the structure and components of Index Notation, how to use it to express tensor computations, and how it serves as the foundation for TACO's transformation and lowering systems.

For information about transformations and scheduling operations on Index Notation, see [Transformations and Scheduling](#3.3). For details on how Index Notation is lowered to executable code, see [Lowering Process](#4).

## Core Concepts

Index Notation in TACO consists of expressions (IndexExpr) and statements (IndexStmt) that together form a domain-specific language for tensor algebra. This representation allows users to express complex tensor operations concisely and enables the compiler to optimize and generate efficient code.

The key components of Index Notation are:

- **IndexVar**: Index variables that represent dimensions of tensors
- **TensorVar**: Variables that represent tensors in expressions
- **IndexExpr**: Expressions involving tensors and operations
- **IndexStmt**: Statements that assign expressions to tensors or organize computations

Sources: [include/taco/index_notation/index_notation.h:102-220](), [src/index_notation/index_notation.cpp:40-100]()

### Index Notation Hierarchy

```mermaid
classDiagram
    class IndexExprNode {
        +getDataType(): Datatype
        +accept(visitor): void
    }
    
    class AccessNode {
        +tensorVar: TensorVar
        +indexVars: IndexVar[]
        +isAccessingStructure: bool
    }
    
    class LiteralNode {
        +val: void*
        +getVal<T>(): T
    }
    
    class BinaryExprNode {
        +a: IndexExpr
        +b: IndexExpr
    }
    
    class UnaryExprNode {
        +a: IndexExpr
    }
    
    class NegNode
    class SqrtNode
    class AddNode
    class SubNode
    class MulNode
    class DivNode
    class ReductionNode
    
    class IndexStmtNode {
        +accept(visitor): void
    }
    
    class AssignmentNode {
        +lhs: Access
        +rhs: IndexExpr
        +op: IndexExpr
    }
    
    class ForallNode {
        +indexVar: IndexVar
        +stmt: IndexStmt
        +parallel_unit: ParallelUnit
    }
    
    class WhereNode {
        +consumer: IndexStmt
        +producer: IndexStmt
    }
    
    class SequenceNode {
        +definition: IndexStmt
        +mutation: IndexStmt
    }
    
    IndexExprNode <|-- AccessNode
    IndexExprNode <|-- LiteralNode
    IndexExprNode <|-- UnaryExprNode
    IndexExprNode <|-- BinaryExprNode
    IndexExprNode <|-- ReductionNode
    
    UnaryExprNode <|-- NegNode
    UnaryExprNode <|-- SqrtNode
    
    BinaryExprNode <|-- AddNode
    BinaryExprNode <|-- SubNode
    BinaryExprNode <|-- MulNode
    BinaryExprNode <|-- DivNode
    
    IndexStmtNode <|-- AssignmentNode
    IndexStmtNode <|-- ForallNode
    IndexStmtNode <|-- WhereNode
    IndexStmtNode <|-- SequenceNode
```

Sources: [include/taco/index_notation/index_notation_nodes.h:94-272](). [include/taco/index_notation/index_notation.h:133-600]()

## Expressing Tensor Computations

Index Notation allows users to express tensor computations in a natural mathematical notation. For example, matrix multiplication can be expressed as:

```
C(i,j) = A(i,k) * B(k,j);
```

This concise notation specifies that element `(i,j)` of tensor `C` is the sum of the products of elements from row `i` of tensor `A` and column `j` of tensor `B`.

### IndexExpr Hierarchy

Index expressions represent calculations on tensor elements and come in several forms:

1. **Access**: References to tensor elements, e.g., `A(i,j)`
2. **Literal**: Constant values, e.g., `42.0`
3. **Unary operations**: Single-operand operations, e.g., `-A(i,j)` or `sqrt(A(i,j))`
4. **Binary operations**: Two-operand operations, e.g., `A(i,j) + B(i,j)`, `A(i,j) - B(i,j)`, `A(i,j) * B(i,j)`, `A(i,j) / B(i,j)`
5. **Reduction**: Summation over indices, e.g., `sum(k, A(i,k) * B(k,j))`

Sources: [include/taco/index_notation/index_notation.h:135-585](). [src/index_notation/index_notation.cpp:1010-1065]()

### IndexStmt Hierarchy

Index statements represent the structure of computations and come in several forms:

1. **Assignment**: Assigns an expression to a tensor access, e.g., `A(i,j) = B(i,j) + C(i,j)`
2. **Forall**: Iteration over an index, e.g., `forall(i, A(i) = B(i))`
3. **Where**: Producer-consumer relationship, e.g., `where(consumer, producer)`
4. **Sequence**: Ordered sequence of statements, e.g., `sequence(definition, mutation)`
5. **Multi**: Multiple independent statements, e.g., `multi(stmt1, stmt2)`

```mermaid
graph TD
    User["User Code"] -->|"Creates" | Expr["IndexExpr/IndexStmt"]
    Expr -->|"Assignments" | Assign["A(i,j) = B(i,k) * C(k,j)"]
    Expr -->|"Reductions" | Sum["sum(k, A(i,k) * B(k,j))"]
    Expr -->|"Iterations" | Forall["forall(i, ...)"]
    Expr -->|"Producer-Consumer" | Where["where(stmt1, stmt2)"]
    
    Assign -->|"Transformed via" | Schedule["Scheduling Operations"]
    Schedule -->|"split" | Split["Split(i, i0, i1, factor)"]
    Schedule -->|"reorder" | Reorder["Reorder(i, j)"]
    Schedule -->|"parallelize" | Parallel["Parallelize(i, unit, strategy)"]
    
    Expr -->|"processed by" | Lower["Lowering"]
    Lower -->|"produces" | IR["IR Code"]
```

Sources: [include/taco/index_notation/index_notation.h:600-800](). [test/tests-scheduling.cpp:15-190]()

## Operations and Operators

TACO's Index Notation provides a variety of operations for tensor algebra:

### Arithmetic Operators

- Addition: `A(i,j) + B(i,j)`
- Subtraction: `A(i,j) - B(i,j)`
- Multiplication: `A(i,j) * B(i,j)` (element-wise)
- Division: `A(i,j) / B(i,j)` (element-wise)
- Negation: `-A(i,j)`

### Mathematical Functions

- Square root: `sqrt(A(i,j))`
- Type casting: `cast<type>(A(i,j))`
- Other intrinsics: `sin`, `cos`, `exp`, `log`, etc.

### Reductions

Reductions sum over indices that appear in the expression but not in the result:

```
// Matrix-vector multiplication
a(i) = B(i,j) * c(j);  // j is implicitly summed over
```

The system automatically recognizes that `j` is a reduction variable since it appears on the right-hand side but not on the left.

Sources: [include/taco/index_notation/index_notation.h:226-258](). [src/index_notation/index_notation.cpp:1009-1130]()

## Visitors and Rewriters

The Index Notation system includes a comprehensive visitor pattern implementation that allows for traversing and rewriting index expressions and statements. This is the foundation for transformations, optimizations, and code generation.

### Visitors

Visitors traverse the index notation tree without modifying it:

- `IndexNotationVisitor`: Base class for visitors
- `IndexExprVisitorStrict` and `IndexStmtVisitorStrict`: Strict visitor interfaces
- `IndexNotationPrinter`: Visitor for printing expressions and statements

### Rewriters

Rewriters traverse and potentially modify the index notation tree:

- `IndexNotationRewriter`: Base class for rewriters
- `IndexExprRewriterStrict` and `IndexStmtRewriterStrict`: Strict rewriter interfaces

```mermaid
graph TD
    subgraph "Index Notation Traversal"
        Visitor["IndexNotationVisitor"] -->|"visit" | Expr["IndexExpr/IndexStmt"]
        Rewriter["IndexNotationRewriter"] -->|"rewrite" | Expr
    end
    
    subgraph "Traversal Types"
        Visitor --> ExprVisitor["IndexExprVisitorStrict"]
        Visitor --> StmtVisitor["IndexStmtVisitorStrict"]
        Rewriter --> ExprRewriter["IndexExprRewriterStrict"]
        Rewriter --> StmtRewriter["IndexStmtRewriterStrict"]
    end
    
    subgraph "Applications"
        ExprVisitor --> Printer["IndexNotationPrinter"]
        ExprRewriter --> Transform["Transformations"]
        StmtRewriter --> Lower["Lowerer"]
    end
```

Sources: [include/taco/index_notation/index_notation_visitor.h:10-146](). [include/taco/index_notation/index_notation_rewriter.h:10-140]()

## Integration with TACO

Index Notation is a central component in TACO's compilation pipeline. Here's how it fits into the overall architecture:

```mermaid
graph TB
    subgraph "User Interface"
        User["User Code"] --> TensorVar["TensorVar Creation"]
        TensorVar --> IndexVar["IndexVar Definition"]
        IndexVar --> Expr["IndexExpr Creation"]
        Expr --> Stmt["IndexStmt Creation"]
    end
    
    subgraph "Index Notation System"
        Stmt --> Assign["Assignment"]
        Stmt --> ForallStmt["Forall"]
        Stmt --> WhereStmt["Where"]
        
        Assign -->|"uses" | ExprTree["Expression Tree"]
        ExprTree -->|"contains" | Access["Access"]
        ExprTree -->|"contains" | Literal["Literal"]
        ExprTree -->|"contains" | Operations["Operations"]
    end
    
    subgraph "Transformation"
        Stmt -->|"apply" | Transform["Transformations"]
        Transform -->|"produces" | TransformedStmt["Transformed IndexStmt"]
    end
    
    subgraph "Code Generation"
        TransformedStmt -->|"lower" | Lowerer["Lowerer"]
        Lowerer -->|"produces" | IR["IR Code"]
        IR -->|"compiles to" | Module["Executable Code"]
    end
```

Sources: [src/lower/lowerer_impl.cpp:25-80](). [src/index_notation/kernel.cpp:111-128]()

## Example Usage

Here are some examples of how Index Notation is used in TACO to express common tensor operations:

### Matrix Addition

```cpp
// C = A + B
C(i,j) = A(i,j) + B(i,j);
```

### Matrix-Vector Multiplication

```cpp
// a = B * c
a(i) = B(i,j) * c(j);
```

### Matrix Multiplication

```cpp
// C = A * B
C(i,j) = A(i,k) * B(k,j);
```

### Tensor Contraction

```cpp
// A = B * C (where B is order-3 and C is order-2)
A(i,j) = B(i,j,k) * C(k,j);
```

### MTTKRP (Matricized Tensor Times Khatri-Rao Product)

```cpp
// A = B * C * D (specialized tensor operation)
A(i,j) = B(i,k,l) * C(k,j) * D(l,j);
```

Sources: [include/taco/index_notation/index_notation.h:116-132](). [test/tests-scheduling-eval.cpp:397-526]()

## Transformations and Optimizations

Index Notation serves as the foundation for TACO's transformation system. Transformations like `split`, `reorder`, and `parallelize` modify the Index Notation representation to optimize computations for specific hardware or access patterns.

For example, the following code splits an index variable and reorders the computation:

```cpp
IndexVar i0, i1, j0, j1;
IndexStmt stmt = C(i,j) = A(i,k) * B(k,j);
stmt = stmt.split(i, i0, i1, 2)
         .split(j, j0, j1, 2)
         .reorder({i0, j0, i1, j1});
```

This transformations modify the original statement to optimize the computation pattern, potentially improving performance by enhancing locality or enabling parallelism.

Sources: [src/index_notation/transformations.cpp:23-240](). [test/tests-scheduling.cpp:54-123]()

## Lowering to Executable Code

Index Notation is eventually lowered to TACO's Intermediate Representation (IR), which is then compiled to executable code. The lowering process traverses the Index Notation tree and generates corresponding IR operations.

The `LowererImpl` class and its subclasses are responsible for this process:

```mermaid
graph TD
    subgraph "Lowering Process"
        IndexStmt["IndexStmt"] -->|"lower()" | Lowerer["LowererImpl"]
        IndexExpr["IndexExpr"] -->|"lower()" | Lowerer
        
        Lowerer -->|"for each node" | Visitor["Visitor Pattern"]
        Visitor -->|"generates" | IRStmt["IR Statements"]
        
        IRStmt -->|"compiled by" | Module["Module"]
        Module -->|"produces" | Kernel["Executable Kernel"]
    end
```

The lowering process handles details such as:
- Loop generation for index variables
- Memory allocation for result tensors
- Efficient iteration over sparse tensor formats
- Generation of efficient code for specific operations

Sources: [include/taco/lower/lowerer_impl.h:52-130](). [src/lower/lowerer_impl.cpp:25-80]()

## Conclusion

Index Notation is the central representation system in TACO that enables the expression of tensor algebra computations. It provides:

1. A natural syntax for expressing tensor operations
2. A hierarchical structure for representing expressions and statements
3. A foundation for transformations and optimizations
4. A starting point for the lowering process that generates executable code

By understanding Index Notation, users can effectively express complex tensor computations and leverage TACO's optimization capabilities to generate efficient code for various hardware platforms.

---

# Page: Expression and Statement Nodes

# Expression and Statement Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/index_notation_nodes.h](include/taco/index_notation/index_notation_nodes.h)
- [include/taco/index_notation/index_notation_printer.h](include/taco/index_notation/index_notation_printer.h)
- [include/taco/index_notation/index_notation_rewriter.h](include/taco/index_notation/index_notation_rewriter.h)
- [include/taco/index_notation/index_notation_visitor.h](include/taco/index_notation/index_notation_visitor.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/index_notation_printer.cpp](src/index_notation/index_notation_printer.cpp)
- [src/index_notation/index_notation_rewriter.cpp](src/index_notation/index_notation_rewriter.cpp)
- [src/index_notation/index_notation_visitor.cpp](src/index_notation/index_notation_visitor.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)

</details>



This page documents the core Index Notation system in TACO, focusing on the Expression and Statement nodes that form the foundation of tensor algebra representation. The Index Notation system provides a high-level language for describing tensor computations that can be transformed, optimized, and lowered to executable code. For more information about the Index Notation system as a whole, see [Index Notation](#3).

## Overview

The TACO compiler represents tensor operations through a system of expression and statement nodes. These nodes form an Abstract Syntax Tree (AST) that captures tensor computations in a high-level, mathematical form. There are two main categories of nodes:

1. **Expression Nodes (`IndexExpr`)**: Represent tensor expressions that compute values, such as `A(i,j) + B(i,j)`.
2. **Statement Nodes (`IndexStmt`)**: Represent control flow and assignments, such as loops (`forall`) and tensor assignments (`A(i,j) = B(i,j)`).

Together, these nodes allow TACO to represent complex tensor algebra operations in a form that can be analyzed, transformed, and ultimately compiled to efficient code.

Sources: [include/taco/index_notation/index_notation.h:136-220](), [include/taco/index_notation/index_notation.h:600-776]()

## Class Hierarchy

The following diagram shows the core class hierarchy of the Expression and Statement nodes in TACO:

```mermaid
classDiagram
    class IndexExprNode {
        +accept(IndexExprVisitorStrict*)
        +getDataType(): Datatype
    }

    class IndexStmtNode {
        +accept(IndexStmtVisitorStrict*)
    }

    IndexExprNode <|-- AccessNode
    IndexExprNode <|-- LiteralNode
    IndexExprNode <|-- UnaryExprNode
    IndexExprNode <|-- BinaryExprNode
    IndexExprNode <|-- ReductionNode
    IndexExprNode <|-- CastNode
    IndexExprNode <|-- CallNode
    IndexExprNode <|-- CallIntrinsicNode
    IndexExprNode <|-- IndexVarNode

    UnaryExprNode <|-- NegNode
    UnaryExprNode <|-- SqrtNode

    BinaryExprNode <|-- AddNode
    BinaryExprNode <|-- SubNode
    BinaryExprNode <|-- MulNode
    BinaryExprNode <|-- DivNode

    IndexStmtNode <|-- AssignmentNode
    IndexStmtNode <|-- YieldNode
    IndexStmtNode <|-- ForallNode
    IndexStmtNode <|-- WhereNode
    IndexStmtNode <|-- SequenceNode
    IndexStmtNode <|-- MultiNode
    IndexStmtNode <|-- AssembleNode
    IndexStmtNode <|-- SuchThatNode
```

Above this node hierarchy, TACO defines wrapper classes `IndexExpr` and `IndexStmt` that use the intrusive pointer pattern to reference these nodes. These wrapper classes provide a high-level interface for working with index notation.

Sources: [include/taco/index_notation/index_notation.h:136-140](), [include/taco/index_notation/index_notation.h:600-603](), [include/taco/index_notation/index_notation_nodes.h:95-331]()

## Expression Nodes

Expression nodes represent tensor expressions that compute values. All expression nodes derive from `IndexExprNode` and are wrapped by the `IndexExpr` class. Here's a detailed breakdown of the main expression node types:

### Access Node

The `AccessNode` represents tensor accesses like `A(i,j)`. It holds a reference to a tensor variable and the index variables used to access it.

```cpp
AccessNode(TensorVar tensorVar, const std::vector<IndexVar>& indices,
           const std::map<int, std::shared_ptr<IndexVarIterationModifier>>& modifiers,
           bool isAccessingStructure)
```

Access expressions can also include window modifiers (for accessing a slice of a tensor) and index set modifiers (for accessing specific indices).

Sources: [include/taco/index_notation/index_notation_nodes.h:95-143]()

### Literal Node

The `LiteralNode` represents scalar constants like `5.0` or `42`. It can store values of various types (int, float, etc.).

```cpp
template <typename T> LiteralNode(T val)
```

Sources: [include/taco/index_notation/index_notation_nodes.h:145-166]()

### Unary Expression Nodes

These nodes represent operations with a single operand:

- `NegNode`: Negation (`-A`)
- `SqrtNode`: Square root (`sqrt(A)`)

Sources: [include/taco/index_notation/index_notation_nodes.h:168-182](), [include/taco/index_notation/index_notation_nodes.h:254-261]()

### Binary Expression Nodes

These nodes represent operations with two operands:

- `AddNode`: Addition (`A + B`)
- `SubNode`: Subtraction (`A - B`)
- `MulNode`: Multiplication (`A * B`)
- `DivNode`: Division (`A / B`)

All binary expressions derive from `BinaryExprNode` which provides common functionality.

Sources: [include/taco/index_notation/index_notation_nodes.h:185-251]()

### Other Expression Nodes

- `CastNode`: Type casting (`cast<float>(A)`)
- `CallNode`: Calls to tensor operations
- `CallIntrinsicNode`: Calls to intrinsic functions (like `abs`, `sin`, etc.)
- `ReductionNode`: Represents reductions over an index variable (e.g., `sum(i, A(i,j))`)
- `IndexVarNode`: Represents an index variable

Sources: [include/taco/index_notation/index_notation_nodes.h:262-325](), [src/index_notation/index_notation.cpp:585-589]()

## Statement Nodes

Statement nodes represent control flow and assignments. All statement nodes derive from `IndexStmtNode` and are wrapped by the `IndexStmt` class. Here's a breakdown of the main statement node types:

### Assignment Node

The `AssignmentNode` represents tensor assignments like `A(i,j) = B(i,j)`. It connects a left-hand side expression (usually an Access) with a right-hand side expression.

Sources: [src/index_notation/index_notation.cpp:865-877]()

### Yield Node

The `YieldNode` is used to yield values from nested computations, primarily in conjunction with reduction operations.

Sources: [src/index_notation/index_notation.cpp:879-900]()

### Forall Node

The `ForallNode` represents iteration over an index variable. It's equivalent to a loop like `for i in range(...)`.

```mermaid
graph TD
    A["ForallNode"] --> B["IndexVar (loop variable)"]
    A --> C["IndexStmt (loop body)"]
    A --> D["ParallelUnit (optional)"]
    A --> E["OutputRaceStrategy (optional)"]
    A --> F["UnrollFactor (optional)"]
```

The `ForallNode` is central to TACO's ability to parallelize computations and apply various loop optimizations.

Sources: [src/index_notation/index_notation.cpp:902-917]()

### Where Node

The `WhereNode` represents a producer-consumer relationship between statements. It's used to implement temporary workspaces and separates computation into a producer part and a consumer part.

```mermaid
graph TD
    A["WhereNode"] --> B["Consumer Stmt"]
    A --> C["Producer Stmt"]
```

Sources: [src/index_notation/index_notation.cpp:919-932]()

### Other Statement Nodes

- `SequenceNode`: Represents sequential execution of statements
- `AssembleNode`: Controls tensor assembly (separate from computation)
- `MultiNode`: Represents multiple statements executed in parallel
- `SuchThatNode`: Adds constraints or predicates to a statement (used in transformations)

Sources: [src/index_notation/index_notation.cpp:933-987]()

## Expression and Statements in the Compilation Pipeline

The following diagram shows how the Expression and Statement nodes fit into TACO's compilation pipeline:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCode["User Code (e.g., A(i,j) = B(i,k) * C(k,j))"]
    end

    subgraph "Code Entity Space - Index Notation"
        IndexExpr["IndexExpr Nodes (Access, Binary Ops, etc.)"]
        IndexStmt["IndexStmt Nodes (Assignment, Forall, etc.)"]
        IndexExpr --- IndexStmt
    end

    subgraph "Code Entity Space - Transformation"
        Transform["Transformations (Split, Reorder, etc.)"]
    end

    subgraph "Code Entity Space - Lowering"
        IR["Intermediate Representation (IR)"]
        Compile["Kernel Compilation"]
        Execute["Execution"]
    end

    UserCode --> IndexExpr
    UserCode --> IndexStmt
    IndexStmt --> Transform
    Transform --> IndexStmt
    IndexStmt --> IR
    IR --> Compile
    Compile --> Execute
```

The compilation process starts with user code being parsed into Expression and Statement nodes. These nodes can then be transformed through various optimizations (split, reorder, parallelize, etc.) before being lowered to IR and compiled to executable code.

Sources: [src/lower/lowerer_impl.cpp:25-79](), [test/tests-scheduling.cpp:159-164]()

## Visitors and Rewriters

TACO provides visitor and rewriter mechanisms to traverse and transform the Expression and Statement node trees:

### Visitors

The visitor pattern is implemented through classes like `IndexExprVisitorStrict`, `IndexStmtVisitorStrict`, and their common subclass `IndexNotationVisitorStrict`. These allow traversal of the node hierarchy.

```mermaid
classDiagram
    class IndexExprVisitorStrict {
        +visit(IndexExpr)
        +visit(AccessNode*): abstract
        +visit(LiteralNode*): abstract
        +visit(NegNode*): abstract
        +visit(AddNode*): abstract
        +...
    }

    class IndexStmtVisitorStrict {
        +visit(IndexStmt)
        +visit(AssignmentNode*): abstract
        +visit(ForallNode*): abstract
        +visit(WhereNode*): abstract
        +...
    }

    class IndexNotationVisitorStrict {
        +...
    }

    class IndexNotationVisitor {
        +visit(AccessNode*)
        +visit(LiteralNode*)
        +visit(NegNode*)
        +...
    }

    IndexExprVisitorStrict <|-- IndexNotationVisitorStrict
    IndexStmtVisitorStrict <|-- IndexNotationVisitorStrict
    IndexNotationVisitorStrict <|-- IndexNotationVisitor
```

The `IndexNotationVisitor` provides default implementations that simply traverse the tree, allowing you to override only the specific node types you're interested in.

Sources: [include/taco/index_notation/index_notation_visitor.h:39-146](), [src/index_notation/index_notation_visitor.cpp:8-135]()

### Rewriters

The rewriter pattern extends the visitor pattern to allow modification of nodes during traversal. Classes like `IndexExprRewriterStrict`, `IndexStmtRewriterStrict`, and their common subclass `IndexNotationRewriterStrict` implement this functionality.

```mermaid
classDiagram
    class IndexExprRewriterStrict {
        +rewrite(IndexExpr): IndexExpr
        +visit(AccessNode*): abstract
        +visit(LiteralNode*): abstract
        +...
    }

    class IndexStmtRewriterStrict {
        +rewrite(IndexStmt): IndexStmt
        +visit(AssignmentNode*): abstract
        +visit(ForallNode*): abstract
        +...
    }

    class IndexNotationRewriterStrict {
        +...
    }

    class IndexNotationRewriter {
        +visit(AccessNode*)
        +visit(LiteralNode*)
        +...
    }

    IndexExprRewriterStrict <|-- IndexNotationRewriterStrict
    IndexStmtRewriterStrict <|-- IndexNotationRewriterStrict
    IndexNotationRewriterStrict <|-- IndexNotationRewriter
```

The rewriter framework is used extensively in TACO's transformation system to implement optimizations like loop reordering, fusion, and parallelization.

Sources: [include/taco/index_notation/index_notation_rewriter.h:13-139](), [src/index_notation/index_notation_rewriter.cpp:12-244]()

## Example: Building and Transforming Index Notation

Here's an example of how TACO's Expression and Statement nodes are used to represent a matrix multiplication and apply optimizations:

```mermaid
graph TD
    subgraph "Original Computation"
        A["C(i,j) = A(i,k) * B(k,j)"]
    end

    subgraph "Index Notation AST"
        Assign["AssignmentNode"]
        Access1["AccessNode: C(i,j)"]
        Mul["MulNode"]
        Access2["AccessNode: A(i,k)"]
        Access3["AccessNode: B(k,j)"]

        Assign --> Access1
        Assign --> Mul
        Mul --> Access2
        Mul --> Access3
    end

    subgraph "Transformed with Tiling"
        Forall1["ForallNode: i0"]
        Forall2["ForallNode: j0"]
        Forall3["ForallNode: k0"]
        Forall4["ForallNode: i1"]
        Forall5["ForallNode: j1"]
        Forall6["ForallNode: k1"]
        Assign2["AssignmentNode: C(i,j) = A(i,k) * B(k,j)"]

        Forall1 --> Forall2
        Forall2 --> Forall3
        Forall3 --> Forall4
        Forall4 --> Forall5
        Forall5 --> Forall6
        Forall6 --> Assign2
    end

    A --> Assign
    Assign --> Forall1
```

This example shows how a simple matrix multiplication is represented as an `AssignmentNode` with nested `AccessNode` and `MulNode` expressions. It's then transformed by splitting loops and reordering them to improve performance through tiling.

Sources: [test/tests-scheduling.cpp:125-164]()

## Compilation and Kernel Creation

After expressions and statements are built and transformed, they are compiled into executable kernels:

```mermaid
graph TD
    IndexStmt["IndexStmt (Transformed)"] --> LowerToIR["lower() to IR"]
    LowerToIR --> Module["ir::Module"]
    Module --> Kernel["Kernel"]
    Kernel --> Execution["execute(args)"]
```

The compilation process starts with lowering the index statement to an IR representation. This IR is then compiled into a module containing assembly, compute, and evaluate functions. These functions are wrapped in a `Kernel` object that can be executed with tensor arguments.

Sources: [src/index_notation/kernel.cpp:111-128]()

## Using Expression and Statement Nodes

Here's a more concrete example of how you might build and use the Expression and Statement nodes in TACO:

1. Create tensor variables:
   ```cpp
   TensorVar A("A", {n,n}, Format({Dense,Dense}));
   TensorVar B("B", {n,n}, Format({Dense,Dense}));
   TensorVar C("C", {n,n}, Format({Dense,Dense}));
   ```

2. Create index variables:
   ```cpp
   IndexVar i, j, k;
   ```

3. Create an index notation expression:
   ```cpp
   C(i,j) = A(i,k) * B(k,j);
   ```

4. Apply transformations:
   ```cpp
   IndexStmt stmt = C.getAssignment().concretize();
   stmt = stmt.split(i, i0, i1, 8)
              .split(j, j0, j1, 8)
              .split(k, k0, k1, 8)
              .reorder({i0, j0, k0, i1, j1, k1});
   ```

5. Compile and execute:
   ```cpp
   C.compile(stmt);
   C.compute();
   ```

This example demonstrates how TACO's Expression and Statement nodes provide a powerful way to represent and optimize tensor computations.

Sources: [test/tests-scheduling.cpp:125-164](), [test/tests-scheduling-eval.cpp:125-164]()

---

# Page: Parsing Tensor Expressions

# Parsing Tensor Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/parser/lexer.h](include/taco/parser/lexer.h)
- [include/taco/parser/parser.h](include/taco/parser/parser.h)
- [src/parser/lexer.cpp](src/parser/lexer.cpp)
- [src/parser/parser.cpp](src/parser/parser.cpp)

</details>



This page documents the tensor expression parsing subsystem in TACO. This subsystem handles the conversion of string-based tensor expressions into TACO's internal index notation representation, which is the foundation for further processing, optimization, and compilation. For information about how index notation is represented internally, see [Expression and Statement Nodes](#3.1).

## Overview

The parsing system converts tensor expressions written in a familiar mathematical notation into TACO's index notation representation. This facilitates a user-friendly interface for defining complex tensor operations while leveraging TACO's powerful optimization and code generation capabilities.

```mermaid
graph TD
    subgraph "Parsing System"
        direction LR
        StringExpr["String Expression"]
        Lexer["Lexer"]
        Parser["Parser"]
        IndexNotation["Index Notation"]
        
        StringExpr --> Lexer
        Lexer --> |"Tokens"| Parser
        Parser --> |"Constructs"| IndexNotation
    end
    
    subgraph "Next Phases"
        Transformations["Transformations/Scheduling"]
        Lowering["Lowering"]
    end
    
    IndexNotation --> Transformations
    Transformations --> Lowering
```

**Diagram: High-level parsing pipeline**

Sources: [include/taco/parser/parser.h:23-27](), [src/parser/parser.cpp:60-62]()

## Lexical Analysis

The first phase of parsing is lexical analysis, performed by the `Lexer` class. It converts the input string into a sequence of tokens that the parser can process.

### Tokens

The lexer recognizes various token types defined in the `Token` enum:

| Token Type | Description | Example |
|------------|-------------|---------|
| `identifier` | Variable and tensor names | `A`, `i`, `val` |
| `int_scalar` | Integer values | `42` |
| `uint_scalar` | Unsigned integers | `42u` |
| `float_scalar` | Floating-point values | `3.14` |
| `complex_scalar` | Complex numbers | `(1.2,3.4)` |
| Operators | Mathematical operations | `+`, `-`, `*`, `/`, `=` |
| Delimiters | Structural elements | `(`, `)`, `{`, `}`, `,`, `_` |

Sources: [include/taco/parser/lexer.h:9-28]()

### Lexing Process

The lexer processes the input string character by character, identifying tokens based on patterns:

```mermaid
graph LR
    Input["Input String"] --> Lexer["Lexer.getToken()"]
    Lexer --> Identifier["identifier"]
    Lexer --> Number["Numeric scalar"]
    Lexer --> Operator["Operator"]
    Lexer --> Delimiter["Delimiter"]
    
    Identifier --> Token["Token Stream"]
    Number --> Token
    Operator --> Token
    Delimiter --> Token
```

**Diagram: Lexical analysis process**

Sources: [src/parser/lexer.cpp:11-100]()

## Syntactic Analysis

The `Parser` class performs syntactic analysis, converting the token stream into TACO's index notation representation. It implements a recursive descent parser that follows a grammar defined implicitly in its methods.

### Grammar

The parser recognizes tensor expressions following this grammar:

```mermaid
graph TD
    Assign["assign"] --> Access["access"]
    Assign --> EQ["="]
    Assign --> Expr["expr"]
    
    Expr --> Term["term"]
    Expr --> AddTerm["term + term"]
    Expr --> SubTerm["term - term"]
    
    Term --> Factor["factor"]
    Term --> MulFactor["factor * factor"]
    Term --> DivFactor["factor / factor"]
    
    Factor --> Final["final"]
    Factor --> ParenExpr["( expr )"]
    Factor --> NegFactor["- factor"]
    
    Final --> Access
    Final --> Scalar["scalar"]
    
    Access --> ID_Paren["identifier ( varlist )"]
    Access --> ID_Underscore["identifier _ { varlist }"]
    Access --> ID_UnderscoreVar["identifier _ var"]
    
    VarList["varlist"] --> Var["var"]
    VarList --> VarCommaList["var, varlist"]
    
    Var --> ID["identifier"]
```

**Diagram: Grammar representation**

Sources: [include/taco/parser/parser.h:65-94]()

### Parser Implementation

The parser is implemented with a set of mutually recursive methods that handle different parts of the grammar:

```mermaid
classDiagram
    class Parser {
        +parse()
        -parseAssign()
        -parseExpr()
        -parseTerm()
        -parseFactor()
        -parseFinal()
        -parseAccess()
        -parseVarList()
        -parseVar()
    }
    
    Parser --> "1" Lexer : uses
    Parser ..> IndexExpr : constructs
    Parser ..> IndexVar : constructs
    Parser ..> Access : constructs
    
    class Lexer {
        +getToken()
        +getIdentifier()
    }
    
    class IndexExpr {
        +accept()
    }
    
    class Access {
        +getTensorVar()
        +getIndexVars()
    }
    
    class IndexVar {
        +getName()
    }
```

**Diagram: Parser class structure**

Sources: [src/parser/parser.cpp:68-176](), [src/parser/parser.cpp:178-271]()

## Parsing Process

The parsing process involves several steps:

1. **Initialization**: The parser is created with input expression, formats, data types, dimensions, and existing tensors
2. **Expression Parsing**: The expression is parsed using recursive descent
3. **Index Variable Dimension Tracking**: The parser tracks and verifies dimensions of index variables
4. **Expression Rewriting**: The expression may be rewritten to handle dimension changes
5. **Result Construction**: The result tensor is constructed with the parsed expression

### Expression Format Support

The parser supports different notations for tensor access:

| Notation | Example | Description |
|----------|---------|-------------|
| Parentheses | `A(i,j)` | Traditional function-like notation |
| Subscript | `A_{i,j}` | Mathematical subscript notation |
| Single index | `A_i` | Single index subscript notation |

Sources: [src/parser/parser.cpp:277-348]()

### Index Variable Handling

Index variables are central to TACO's tensor algebra representation. The parser:

1. Identifies index variables in tensor accesses
2. Tracks dimensions for each index variable
3. Ensures dimensional consistency across tensor uses
4. Creates appropriate `IndexVar` objects for the index notation system

```mermaid
graph TD
    ParseAccess["parseAccess()"] --> VarList["parseVarList()"]
    VarList --> Var["parseVar()"]
    Var --> GetIndexVar["getIndexVar()"]
    GetIndexVar --> IndexVarMap["indexVars map"]
    GetIndexVar --> |"Create if new"| NewIndexVar["Create IndexVar"]
    GetIndexVar --> |"Retrieve if exists"| ExistingIndexVar["Existing IndexVar"]
```

**Diagram: Index variable handling**

Sources: [src/parser/parser.cpp:349-385]()

## Dimensional Analysis and Tensor Construction

An important part of parsing is handling tensor dimensions:

1. **Dimension Sources**:
   - Explicitly provided tensor dimensions
   - Dimensions inferred from index variables
   - Default dimensions when not specified

2. **Dimension Consistency**:
   - The parser ensures index variables have consistent dimensions across uses
   - Incompatible dimensions trigger errors

3. **Tensor Construction**:
   - Tensors are created with appropriate dimensions, formats, and data types
   - The parser handles both new tensors and existing tensors

```mermaid
graph TD
    ParseAccess["parseAccess()"] --> CheckFormat["Check format"]
    ParseAccess --> CheckTensor["Check if tensor exists"]
    
    CheckTensor --> |"Exists"| ExistingTensor["Use existing tensor"]
    CheckTensor --> |"New"| DetermineFormat["Determine format"]
    DetermineFormat --> DetermineDimensions["Determine dimensions"]
    DetermineDimensions --> CreateTensor["Create new tensor"]
    
    DetermineDimensions --> FromTensorDim["From tensorDimensions"]
    DetermineDimensions --> FromIndexVarDim["From indexVarDimensions"]
    DetermineDimensions --> FromDefault["From defaultDimension"]
```

**Diagram: Tensor construction process**

Sources: [src/parser/parser.cpp:303-346]()

## Expression Rewriting

After parsing the basic expression, the parser performs rewriting:

1. **Dimension Collection**: Collects dimensions from all tensors in the expression
2. **Dimension Validation**: Validates dimensional consistency
3. **Expression Rewriting**: Rewrites expressions to handle dimension changes
4. **Result Construction**: Builds the final tensor expression

This process ensures that the resulting index notation is dimensionally consistent and properly structured for subsequent processing.

Sources: [src/parser/parser.cpp:84-168]()

## Integration with TACO

The parser integrates with the rest of TACO through:

1. **Constructing Index Notation**: Creates the internal representation used by TACO
2. **Tensor Management**: Manages tensors referenced in expressions
3. **Format Handling**: Respects tensor formats in the parsed expression
4. **Dimensional Analysis**: Ensures consistent dimensions throughout

Sources: [src/parser/parser.cpp:168-175]()

## Error Handling

The parser provides error handling through the `ParseError` class, which is thrown when:
- Unexpected tokens are encountered
- Dimensional inconsistencies are detected
- Unknown tensors are referenced
- Other syntax or semantic errors occur

Sources: [include/taco/parser/parser.h:105-114](), [src/parser/parser.cpp:410-417]()

---

# Page: Transformations and Scheduling

# Transformations and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/index_notation/provenance_graph.h](include/taco/index_notation/provenance_graph.h)
- [include/taco/index_notation/transformations.h](include/taco/index_notation/transformations.h)
- [include/taco/ir_tags.h](include/taco/ir_tags.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/provenance_graph.cpp](src/index_notation/provenance_graph.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/ir_tags.cpp](src/ir_tags.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [test/tests-index_notation.cpp](test/tests-index_notation.cpp)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)
- [test/tests-transformation.cpp](test/tests-transformation.cpp)
- [test/tests-workspaces.cpp](test/tests-workspaces.cpp)

</details>



This document explains the transformation and scheduling system in TACO (Tensor Algebra Compiler). Transformations in TACO allow users to rewrite tensor expressions to optimize performance without changing the mathematical meaning. Scheduling is the process of applying these transformations to determine how tensor computations are executed. For information about the underlying Index Notation system these transformations operate on, see [Index Notation](#3).

## Transformation System Overview

In TACO, transformations modify an index statement to produce a new statement that computes the same result but potentially in a more efficient way. These transformations primarily affect:

1. The order of computation (loop ordering)
2. Where temporary results are stored (memory hierarchy)
3. How computation is parallelized (CPU threads, GPU utilization)
4. How sparse tensors are iterated

The transformation system builds on TACO's index notation, enabling a wide range of optimizations from simple loop reordering to complex tiling and parallelization strategies.

Diagram: TACO Transformation System Architecture

```mermaid
graph TD
    IN["Index Notation"] --> TR["Transformation System"]
    TR --> CIN["Concrete Index Notation"]
    
    subgraph "Transformation Types"
        LP["Loop Transformations\n(reorder, split, fuse)"]
        ST["Storage Transformations\n(precompute)"]
        PT["Parallelization\n(parallelize)"]
        IT["Iteration Transformations\n(pos, bound)"]
        MS["Merge Strategy\n(TwoFinger, Gallop)"]
    end
    
    TR --> LP
    TR --> ST
    TR --> PT
    TR --> IT
    TR --> MS
    
    CIN --> LW["Lowering"]
    LW --> CG["Code Generation"]
```

Sources: [include/taco/index_notation/transformations.h:28-48](). [src/index_notation/transformations.cpp:23-56]().

## Transformation Interface

All transformations in TACO implement a common interface defined by the `TransformationInterface` class, with the main method being `apply()` which transforms an `IndexStmt`. The `Transformation` class serves as a wrapper with various constructors for different transformation types.

Diagram: Transformation Class Hierarchy

```mermaid
classDiagram
    class TransformationInterface {
        +apply(IndexStmt, string*) : IndexStmt
        +print(ostream&) : void
    }
    
    class Transformation {
        +apply(IndexStmt, string*) : IndexStmt
    }
    
    class Reorder {
        +apply(IndexStmt, string*) : IndexStmt
    }
    
    class Precompute {
        +apply(IndexStmt, string*) : IndexStmt
    }
    
    class ForAllReplace {
        +apply(IndexStmt, string*) : IndexStmt
    }
    
    class Parallelize {
        +apply(IndexStmt, string*) : IndexStmt
    }
    
    class SetMergeStrategy {
        +apply(IndexStmt, string*) : IndexStmt
    }
    
    Transformation --> TransformationInterface : uses
    TransformationInterface <|-- Reorder
    TransformationInterface <|-- Precompute
    TransformationInterface <|-- ForAllReplace
    TransformationInterface <|-- Parallelize
    TransformationInterface <|-- SetMergeStrategy
```

Sources: [include/taco/index_notation/transformations.h:51-57](). [src/index_notation/transformations.cpp:49-56]().

## Core Transformations

### Reorder

The `Reorder` transformation changes the order of nested loops, allowing computation to be performed in a different order. This can improve performance by changing the memory access patterns or enabling other optimizations.

```mermaid
graph LR
    subgraph "Before Reorder"
        A["forall(i)"] --> B["forall(j)"]
        B --> C["A(i,j) = B(i,j)"]
    end
    
    subgraph "After Reorder(i,j)"
        D["forall(j)"] --> E["forall(i)"]
        E --> F["A(i,j) = B(i,j)"]
    end
```

Sources: [src/index_notation/transformations.cpp:59-136](). [include/taco/index_notation/transformations.h:64-85]().

### Split and Divide

The `Split` and `Divide` transformations break a loop into two nested loops. These are useful for tiling operations and for parallelization.

- `Split`: Divides a loop with index variable `i` into outer `i0` and inner `i1` loops, where the inner loop has fixed size (`splitFactor`).
- `Divide`: Similar to split, but the outer loop has fixed size (`divideFactor`).

```mermaid
graph LR
    subgraph "Before Split"
        A["forall(i from 0 to N)"]
        A --> B["A(i) = B(i)"]
    end
    
    subgraph "After Split(i, i0, i1, 4)"
        C["forall(i0 from 0 to N/4)"]
        C --> D["forall(i1 from 0 to 4)"]
        D --> E["A(i0*4 + i1) = B(i0*4 + i1)"]
    end
```

Sources: [include/taco/index_notation/index_notation.h:631-647](). [src/index_notation/provenance_graph.cpp:125-154]().

### Fuse

The `Fuse` transformation collapses two nested loops into a single loop. This is useful for reducing loop overhead and enabling other optimizations.

```mermaid
graph LR
    subgraph "Before Fuse"
        A["forall(i from 0 to N)"]
        A --> B["forall(j from 0 to M)"]
        B --> C["A(i,j) = B(i,j)"]
    end
    
    subgraph "After Fuse(i, j, f)"
        D["forall(f from 0 to N*M)"]
        D --> E["A(f/M, f%M) = B(f/M, f%M)"]
    end
```

Sources: [include/taco/index_notation/index_notation.h:748-764](). [src/index_notation/provenance_graph.cpp:398-428]().

### Precompute

The `Precompute` transformation stores the result of a subexpression in a temporary workspace. This can improve locality and avoid redundant computation.

```mermaid
graph TD
    subgraph "Before Precompute"
        A["A(i,j) = B(i,j) + C(i,j) + D(i,j)"]
    end
    
    subgraph "After Precompute(B(i,j) + C(i,j), i, iw, ws)"
        B["Where"]
        B --> C["A(i,j) = ws(i,j) + D(i,j)"]
        B --> D["ws(iw,j) = B(iw,j) + C(iw,j)"]
    end
```

Sources: [src/index_notation/transformations.cpp:236-682](). [include/taco/index_notation/transformations.h:90-115]().

### Parallelize

The `Parallelize` transformation marks a loop for parallel execution on a specific hardware unit (CPU threads, GPU blocks, etc.). It also requires a strategy for handling output races.

```mermaid
graph TD
    subgraph "Before Parallelize"
        A["forall(i)"]
        A --> B["A(i) = B(i)"]
    end
    
    subgraph "After Parallelize(i, CPUThread, NoRaces)"
        C["forall(i, parallel=CPUThread, outputRaceStrategy=NoRaces)"]
        C --> D["A(i) = B(i)"]
    end
```

Sources: [include/taco/index_notation/transformations.h:166-187](). [include/taco/ir_tags.h:6-24]().

### Other Transformations

- `Pos`: Changes iteration from coordinate space to position space
- `Bound`: Specifies compile-time constraints on index variable iteration spaces
- `Unroll`: Unrolls a loop by a statically-known factor
- `Assemble`: Specifies how a result tensor should be assembled (append vs. insert)
- `SetMergeStrategy`: Specifies how sparse iterators are merged (two-finger vs. galloping)

Sources: [include/taco/index_notation/index_notation.h:634-798](). [include/taco/ir_tags.h:36-42]().

## Scheduling

Scheduling in TACO is the process of applying transformations to optimize tensor expressions. Users can build schedules by chaining transformation operations on index expressions.

Diagram: Scheduling Process

```mermaid
graph LR
    A["Original Expression\nA(i,j) = B(i,k) * C(k,j)"] --> |"stmt.split(i, i0, i1, 4)"| B["Split i"]
    B --> |"stmt.split(j, j0, j1, 4)"| C["Split j"]
    C --> |"stmt.split(k, k0, k1, 4)"| D["Split k"]
    D --> |"stmt.reorder({i0, j0, k0, i1, j1, k1})"| E["Reordered Loops"]
    E --> |"stmt.parallelize(i0, CPUThread, NoRaces)"| F["Parallelized"]
```

### Example Scheduling Patterns

TACO provides several common scheduling patterns for different tensor operations:

#### Matrix Multiplication

```
IndexStmt stmt = C.getAssignment().concretize();
stmt = stmt.split(i, i0, i1, 2)
           .split(j, j0, j1, 2)
           .split(k, k0, k1, 2)
           .reorder({i0, j0, k0, i1, j1, k1});
```

#### Sparse Matrix-Vector Multiplication (SpMV)

```
IndexStmt scheduleSpMVCPU(IndexStmt stmt, int CHUNK_SIZE=16) {
  IndexVar i0("i0"), i1("i1");
  return stmt.split(i, i0, i1, CHUNK_SIZE)
            .parallelize(i0, ParallelUnit::CPUThread, OutputRaceStrategy::NoRaces);
}
```

Sources: [test/tests-scheduling-eval.cpp:41-46](). [test/tests-scheduling.cpp:165-164]().

#### SpMV on GPU

```
return stmt.fuse(i, j, f)
          .pos(f, fpos, A(i, j))
          .split(fpos, block, fpos1, NNZ_PER_TB)
          .split(fpos1, warp, fpos2, NNZ_PER_WARP)
          .split(fpos2, thread, thread_nz, NNZ_PER_THREAD)
          .parallelize(block, ParallelUnit::GPUBlock, OutputRaceStrategy::IgnoreRaces)
          .parallelize(warp, ParallelUnit::GPUWarp, OutputRaceStrategy::IgnoreRaces)
          .parallelize(thread, ParallelUnit::GPUThread, OutputRaceStrategy::Atomics);
```

Sources: [test/tests-scheduling-eval.cpp:193-209]().

## Transformation Application Pipeline

When transformations are applied to an index statement, TACO follows a pipeline to validate and perform the transformation:

1. Check if the input statement is valid concrete index notation
2. Apply transformation-specific preconditions (e.g., forall loops must be nested correctly for reordering)
3. Rewrite the statement according to the transformation
4. Return the transformed statement or an error message if the transformation cannot be applied

```mermaid
graph TD
    A["Input IndexStmt"] --> B["Validation Checks"]
    B -->|"Valid"| C["Transformation-specific Preconditions"]
    C -->|"Passed"| D["Apply Transformation"]
    D --> E["Transformed IndexStmt"]
    
    B -->|"Invalid"| F["Error: Not valid concrete index notation"]
    C -->|"Failed"| G["Error: Transformation-specific precondition failure"]
```

Sources: [src/index_notation/transformations.cpp:91-126](). [src/index_notation/transformations.cpp:156-224]().

## ProvenanceGraph and Index Variable Relationships

The `ProvenanceGraph` tracks relationships between index variables as transformations are applied. These relationships are represented by `IndexVarRel` objects that capture how index variables are derived from one another.

```mermaid
classDiagram
    class IndexVarRel {
        +print(ostream&)
        +equals(IndexVarRel&)
        +getRelType()
    }
    
    class SplitRelNode {
        +getParentVar()
        +getOuterVar()
        +getInnerVar()
        +getSplitFactor()
    }
    
    class FuseRelNode {
        +getParentVars()
        +getFusedVar()
    }
    
    class ProvenanceGraph {
        +addRelation(IndexVarRel)
        +getUnderivedAncestors(IndexVar)
        +getChildren(IndexVar)
    }
    
    IndexVarRel <|-- SplitRelNode
    IndexVarRel <|-- FuseRelNode
    ProvenanceGraph --> IndexVarRel : contains
```

Sources: [include/taco/index_notation/provenance_graph.h:11-31](). [src/index_notation/provenance_graph.cpp:25-79]().

## Integration with TACO Compilation

Transformations are a key part of TACO's compilation pipeline, sitting between the initial index notation and the code generation phase:

```mermaid
graph TD
    A["Index Notation Expression"] --> B["Apply Transformations/Schedule"]
    B --> C["Concrete Index Notation"]
    C --> D["Lowering to IR"]
    D --> E["Code Generation"]
    E --> F["Compiled Kernel"]
```

The `compile` function in `kernel.cpp` shows how a scheduled index statement is compiled into a runnable kernel:

```
Kernel compile(IndexStmt stmt) {
  string reason;
  taco_uassert(isConcreteNotation(stmt, &reason))
      << "Statement not valid concrete index notation and cannot be compiled. "
      << reason << endl << stmt;

  shared_ptr<ir::Module> module(new ir::Module);
  IndexStmt parallelStmt = parallelizeOuterLoop(stmt);
  module->addFunction(lower(parallelStmt, "compute",  false, true));
  module->addFunction(lower(stmt, "assemble", true, false));
  module->addFunction(lower(stmt, "evaluate", true, true));
  module->compile();
}
```

Sources: [src/index_notation/kernel.cpp:111-124](). [src/lower/lowerer_impl.cpp:1-81]().

## Summary

TACO's transformation and scheduling system provides a powerful way to optimize tensor computations by specifying how they should be executed. The system includes a variety of transformations for loop ordering, tiling, parallelization, and memory management. These transformations can be combined to create complex schedules that target specific hardware and tensor format combinations.

The key components of this system are:
- The `Transformation` interface and its implementations
- The `IndexStmt` methods that apply transformations 
- The `ProvenanceGraph` that tracks relationships between index variables
- The lowering process that converts transformed statements to executable code

By properly scheduling tensor computations, users can achieve significant performance improvements without changing the mathematical specification of their algorithms.

Sources: [include/taco/index_notation/transformations.h:1-254](). [src/index_notation/transformations.cpp:1-684]().

---

# Page: Lowering Process

# Lowering Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/lower/lower.h](include/taco/lower/lower.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/lower/iteration_graph.cpp](src/lower/iteration_graph.cpp)
- [src/lower/iteration_graph.h](src/lower/iteration_graph.h)
- [src/lower/lower.cpp](src/lower/lower.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [src/lower/merge_lattice.cpp](src/lower/merge_lattice.cpp)
- [src/util/files.cpp](src/util/files.cpp)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)

</details>



The lowering process in TACO (Tensor Algebra Compiler) transforms high-level index notation into a lower-level Intermediate Representation (IR) that can be used for code generation. This crucial step bridges the gap between the mathematical representation of tensor operations and the executable code that implements them. The lowering process handles the complexities of sparse tensor formats, iteration strategies, and optimization opportunities.

## Overview of the Lowering Flow

The lowering process in TACO follows a structured pipeline that transforms high-level tensor expressions into executable code.

```mermaid
flowchart TD
    IndexStmt["Index Statement"] --> LowerStep["Lowering Process"]
    LowerStep --> IR["Intermediate Representation"]
    
    IndexStmt -- "isLowerable()" --> LowerStep
    
    subgraph "Lowering Process"
        Lowerer["Lowerer"] --> LowererImpl["LowererImpl"]
        LowererImpl --> VisitStmts["Visit Statements\n(Assignment, Forall, etc.)"]
        LowererImpl --> VisitExprs["Visit Expressions\n(Access, Literal, etc.)"]
        VisitStmts --> MergeLattice["Merge Lattice Construction"]
        VisitExprs --> MergeLattice
        MergeLattice --> IRGeneration["IR Code Generation"]
    end
    
    IR --> CodeGen["Code Generation"]
    IR --> Execution["Execution"]
```

Sources: [src/lower/lower.cpp:47-64](), [src/lower/lowerer_impl.cpp:25-79]()

### Key Components of the Lowering System

```mermaid
classDiagram
    class Lowerer {
        +LowererImpl* impl
        +Lowerer()
        +Lowerer(LowererImpl*)
        +getLowererImpl()
    }
    
    class LowererImpl {
        +lower(IndexStmt, string, bool, bool, bool, bool) IR::Stmt
        #lowerAssignment(Assignment) IR::Stmt
        #lowerForall(Forall) IR::Stmt
        #lowerAccess(Access) IR::Expr
        #lowerLiteral(Literal) IR::Expr
        -Visitor visitor
    }
    
    class MergeLattice {
        +points() vector~MergePoint~
        +iterators() set~Iterator~
        +tensorRegionsToKeep() set~set~Iterator~~
        +make(Forall, Iterators, ProvenanceGraph, set~IndexVar~)
    }
    
    class MergePoint {
        +iterators() vector~Iterator~
        +locators() vector~Iterator~
        +results() vector~Iterator~
        +isOmitter() bool
    }
    
    Lowerer --> LowererImpl : contains
    LowererImpl --> MergeLattice : creates
    MergeLattice --> MergePoint : contains
```

Sources: [include/taco/lower/lowerer_impl.h:52-133](), [src/lower/merge_lattice.cpp:20-42]()

## The Lowering Pipeline

### 1. Preparation for Lowering

Before lowering begins, TACO ensures that the index statement is in a form that can be lowered:

```cpp
ir::Stmt lower(IndexStmt stmt, std::string name, 
               bool assemble, bool compute, bool pack, bool unpack,
               Lowerer lowerer) {
  string reason;
  taco_iassert(isLowerable(stmt, &reason))
      << "Not lowerable, because " << reason << ": " << stmt;
  
  ir::Stmt lowered = lowerer.getLowererImpl()->lower(stmt, name, assemble, compute, pack, unpack);
  return lowered;
}
```

The `isLowerable` function performs checks to ensure the index statement is in concrete index notation, which is a prerequisite for lowering.

Sources: [src/lower/lower.cpp:47-64]()

### 2. The Lowerer Interface

The `Lowerer` class acts as an interface to the actual lowering implementation, allowing for different lowering strategies:

```cpp
Lowerer::Lowerer() : impl(new LowererImplImperative()) {}

Lowerer::Lowerer(LowererImpl* impl) : impl(impl) {}

std::shared_ptr<LowererImpl> Lowerer::getLowererImpl() {
  return impl;
}
```

Sources: [src/lower/lower.cpp:36-45]()

### 3. LowererImpl and the Visitor Pattern

The core of the lowering process is in the `LowererImpl` class, which uses the visitor pattern to traverse the index notation tree:

```mermaid
flowchart TD
    IndexStmt["IndexStmt"] --> Visitor["LowererImpl::Visitor"]
    Visitor --> AssignmentNode["AssignmentNode"]
    Visitor --> ForallNode["ForallNode"]
    Visitor --> WhereNode["WhereNode"]
    Visitor --> SequenceNode["SequenceNode"]
    
    IndexExpr["IndexExpr"] --> Visitor
    Visitor --> AccessNode["AccessNode"]
    Visitor --> LiteralNode["LiteralNode"]
    Visitor --> BinaryOpNodes["Binary Op Nodes\n(Add, Mul, etc.)"]
    Visitor --> UnaryOpNodes["Unary Op Nodes\n(Neg, Sqrt, etc.)"]
    
    AssignmentNode --> LowerAssignment["lowerAssignment()"]
    ForallNode --> LowerForall["lowerForall()"]
    WhereNode --> LowerWhere["lowerWhere()"]
    SequenceNode --> LowerSequence["lowerSequence()"]
    
    AccessNode --> LowerAccess["lowerAccess()"]
    LiteralNode --> LowerLiteral["lowerLiteral()"]
    BinaryOpNodes --> LowerBinaryOps["lowerAdd(), lowerMul(), etc."]
    UnaryOpNodes --> LowerUnaryOps["lowerNeg(), lowerSqrt(), etc."]
    
    LowerAssignment --> IR["IR"]
    LowerForall --> IR
    LowerWhere --> IR
    LowerSequence --> IR
    LowerAccess --> IR
    LowerLiteral --> IR
    LowerBinaryOps --> IR
    LowerUnaryOps --> IR
```

The visitor traverses the index notation tree and calls the appropriate lowering method for each node type, which then generates the corresponding IR.

Sources: [src/lower/lowerer_impl.cpp:25-79]()

## Merge Lattice: Optimizing Sparse Tensor Iteration

One of the key components in the lowering process is the `MergeLattice`, which optimizes the iteration over sparse tensors.

### What is a Merge Lattice?

A merge lattice is a data structure that represents different ways to iterate over sparse tensors. It optimizes sparse tensor operations by determining the optimal iteration strategy based on the tensor formats and the operations being performed.

```mermaid
flowchart TD
    ForallNode["Forall Node"] --> MergeLatticeBuilder["MergeLatticeBuilder"]
    MergeLatticeBuilder --> BuildLattice["Build Lattice"]
    
    BuildLattice --> IntersectNode["Intersect Node\n(e.g., Multiplication)"]
    BuildLattice --> UnionNode["Union Node\n(e.g., Addition)"]
    BuildLattice --> RegionNode["Region Node"]
    BuildLattice --> ComplementNode["Complement Node"]
    
    IntersectNode --> IntersectLattices["Intersect Lattices"]
    UnionNode --> UnionLattices["Union Lattices"]
    RegionNode --> BuildRegion["Build Region Lattice"]
    ComplementNode --> FlipPoints["Flip Points"]
    
    IntersectLattices --> MergeLattice["Merge Lattice"]
    UnionLattices --> MergeLattice
    BuildRegion --> MergeLattice
    FlipPoints --> MergeLattice
    
    MergeLattice --> LowerForall["Lower Forall"]
```

Sources: [src/lower/merge_lattice.cpp:20-244]()

### Creating Merge Lattices

The `MergeLattice::make` method is responsible for creating a merge lattice for a `Forall` node:

```cpp
MergeLattice MergeLattice::make(Forall forall, Iterators iterators, 
                                ProvenanceGraph provGraph, 
                                std::set<IndexVar> definedIndexVars) {
  MergeLatticeBuilder builder(forall.getIndexVar(), iterators, provGraph, 
                             definedIndexVars);
  return builder.build(forall.getStmt());
}
```

The `MergeLatticeBuilder` visits the index notation beneath the `Forall` node and builds up the merge lattice.

Sources: [src/lower/merge_lattice.cpp:538-616]()

### Operations on Merge Lattices

The merge lattice supports several operations to combine and modify lattices:

1. **Intersect Lattices**: Used for tensor multiplication and similar operations where only the common elements are processed.

```cpp
static MergeLattice intersectLattices(MergeLattice left, MergeLattice right)
```

2. **Union Lattices**: Used for tensor addition and similar operations where all elements from both tensors are processed.

```cpp
static MergeLattice unionLattices(MergeLattice left, MergeLattice right)
```

Sources: [src/lower/merge_lattice.cpp:538-616](), [src/lower/merge_lattice.cpp:622-694]()

## Handling Different Tensor Operations

The lowering process handles different tensor operations by generating the appropriate iteration code based on the operation type and tensor formats.

### Binary Operations

Binary operations like addition and multiplication are handled by different merge lattice operations:

```cpp
void visit(const AddNode* node) {
  lattice = build(new UnionNode(Region(node->a), Region(node->b)));
}

void visit(const MulNode* expr) {
  lattice = build(new IntersectNode(Region(expr->a), Region(expr->b)));
}
```

Addition uses a union of lattices because we need to iterate over all elements from both operands, while multiplication uses an intersection because we only need elements that are present in both operands.

Sources: [src/lower/merge_lattice.cpp:276-290]()

### Tensor Access

Accessing tensor elements involves building a merge point that represents how to iterate through the tensor:

```cpp
void visit(const AccessNode* access) {
  // ... (setup code)
  
  Iterator iterator = getIterator(access, i);
  vector<Iterator> pointIterators = {iterator};
  
  // ... (additional logic based on iterator capabilities)
  
  MergePoint point = (!iterator.hasCoordIter() && !iterator.hasPosIter())
                     ? MergePoint({iterators.modeIterator(i)}, {iterator}, {})
                     : MergePoint(pointIterators, {}, {});
  lattice = MergeLattice({point});
}
```

Sources: [src/lower/merge_lattice.cpp:186-264]()

## Transformations Before Lowering

Before lowering, index notation can be transformed to optimize the computation. These transformations modify the structure of the computation while preserving its semantics.

```mermaid
flowchart TD
    Original["Original IndexStmt"] --> Transformations["Transformations"]
    Transformations --> Transformed["Transformed IndexStmt"]
    Transformed --> Lowering["Lowering Process"]
    
    subgraph "Common Transformations"
        Reorder["Reorder\nChange loop ordering"]
        Split["Split\nDivide loop into nested loops"]
        Parallelize["Parallelize\nTag loop for parallel execution"]
        Precompute["Precompute\nCache intermediate results"]
        Fuse["Fuse\nCombine nested loops"]
    end
    
    Transformations --> Reorder
    Transformations --> Split
    Transformations --> Parallelize
    Transformations --> Precompute
    Transformations --> Fuse
```

Sources: [src/index_notation/transformations.cpp:23-290](), [test/tests-scheduling.cpp:16-123]()

### Common Transformations

1. **Reorder**: Changes the order of index variables to improve locality or enable other optimizations.

```cpp
IndexStmt Reorder::apply(IndexStmt stmt, string* reason) const {
  // ... (validation)
  return ForAllReplace(currentOrdering, getreplacepattern()).apply(stmt, reason);
}
```

2. **Split**: Divides an index variable into two nested variables, often to enable parallelization or blocking.

3. **Parallelize**: Tags an index variable for parallel execution on different hardware units.

```cpp
IndexStmt Parallelize::apply(IndexStmt stmt, string* reason) const {
  // ... (validation and setup)
  Forall parallelForall(foralli.getIndexVar(), 
                       newBody, 
                       geti_parallel_unit(), 
                       getOutputRaceStrategy());
  return parallelForall;
}
```

4. **Precompute**: Computes a subexpression once and stores it in a temporary to avoid redundant computation.

5. **Fuse**: Collapses two nested index variables into one, enabling different optimization opportunities.

Sources: [src/index_notation/transformations.cpp:59-127](), [src/index_notation/transformations.cpp:291-622]()

## Integration with Code Generation

The lowered IR is then passed to the code generation system, which converts it into executable code.

```cpp
Kernel compile(IndexStmt stmt) {
  // ... (validation)
  shared_ptr<ir::Module> module(new ir::Module);
  IndexStmt parallelStmt = parallelizeOuterLoop(stmt);
  module->addFunction(lower(parallelStmt, "compute",  false, true));
  module->addFunction(lower(stmt, "assemble", true, false));
  module->addFunction(lower(stmt, "evaluate", true, true));
  module->compile();

  void* evaluate = module->getFuncPtr("evaluate");
  void* assemble = module->getFuncPtr("assemble");
  void* compute  = module->getFuncPtr("compute");
  return Kernel(stmt, module, evaluate, assemble, compute);
}
```

The result of the lowering process is a set of IR functions for assembly, computation, and evaluation that can be compiled into executable code.

Sources: [src/index_notation/kernel.cpp:111-128]()

## Example: Lowering a Simple Tensor Expression

Let's walk through the lowering process for a simple tensor expression:

```
A(i,j) = B(i,k) * C(k,j)
```

1. The expression is validated using `isLowerable` to ensure it's in concrete index notation.
2. The lowerer creates a visitor to traverse the index notation tree.
3. For the assignment node, the lowerer generates code to store the result in tensor A.
4. For the multiplication, the lowerer builds a merge lattice using the intersection of B and C's lattices.
5. The forall nodes for i, j, and k generate the appropriate loop structures.
6. Access nodes for B and C generate code to read from these tensors.
7. The resulting IR represents the computation with the appropriate loops and tensor accesses.

Sources: [test/tests-lower.cpp:254-307](), [test/tests-scheduling.cpp:125-164]()

## Debugging Lowering Issues

Common issues in the lowering process include:

1. **Non-Lowerable Index Notation**: Ensure your index statement is in concrete index notation.
2. **Incompatible Transformations**: Some transformations may not be compatible with specific tensor formats or operations.
3. **Memory Management**: Ensure proper memory management for temporary tensors and workspaces.

TACO provides several tools to help debug lowering issues:

- `isLowerable` checks if an index statement can be lowered and provides a reason if not.
- The `toString` and `print` methods for index notation and IR help inspect the intermediate representations.
- Test cases in `tests-lower.cpp` and `tests-scheduling.cpp` provide examples of correct lowering.

Sources: [src/lower/lower.cpp:66-84](), [test/tests-lower.cpp:254-307]()

## Summary

The lowering process is a critical step in TACO's compilation pipeline, transforming high-level tensor expressions into efficient low-level code. It handles the complexities of sparse tensor formats, optimizes iteration strategies using merge lattices, and supports various transformations to improve performance. Understanding this process is essential for effective use of TACO and for developing custom tensor operations and optimizations.

Sources: [src/lower/lower.cpp:47-64](), [src/lower/lowerer_impl.cpp:25-79](), [src/lower/merge_lattice.cpp:20-42]()

---

# Page: The Lowerer Framework

# The Lowerer Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/ir/ir_generators.h](include/taco/ir/ir_generators.h)
- [include/taco/lower/lowerer_impl_imperative.h](include/taco/lower/lowerer_impl_imperative.h)
- [src/ir/ir_generators.cpp](src/ir/ir_generators.cpp)
- [src/lower/lower.cpp](src/lower/lower.cpp)
- [src/lower/lowerer_impl_imperative.cpp](src/lower/lowerer_impl_imperative.cpp)
- [src/lower/merge_lattice.cpp](src/lower/merge_lattice.cpp)
- [src/lower/mode_format_compressed.cpp](src/lower/mode_format_compressed.cpp)
- [src/lower/mode_format_singleton.cpp](src/lower/mode_format_singleton.cpp)

</details>



The Lowerer Framework is a core component of TACO (Tensor Algebra Compiler) responsible for transforming high-level index notation into low-level intermediate representation (IR) that can be subsequently compiled to executable code. This page documents the design and functionality of the Lowerer Framework, explaining its role in the compilation pipeline, key components, and how it handles different tensor operations.

For information about the Merge Lattice data structure used during the lowering process, see [Merge Lattice](#4.2). For details on how the system navigates through tensor data during computation, see [Iteration and Tensor Paths](#4.3).

## Lowerer Architecture

The Lowerer Framework follows a modular design with a clean separation between interface and implementation. This allows for different lowering strategies while maintaining a consistent API.

```mermaid
classDiagram
    class Lowerer {
        -std::shared_ptr<LowererImpl> impl
        +Lowerer()
        +Lowerer(LowererImpl* impl)
        +std::shared_ptr<LowererImpl> getLowererImpl()
    }
    
    class LowererImpl {
        <<interface>>
        +lower(IndexStmt, string, bool, bool, bool, bool): ir::Stmt
    }
    
    class LowererImplImperative {
        -bool assemble
        -bool compute
        -Iterators iterators
        -ProvenanceGraph provGraph
        +lower(IndexStmt, string, bool, bool, bool, bool): ir::Stmt
        +lowerAssignment(Assignment): ir::Stmt
        +lowerForall(Forall): ir::Stmt
        +lowerAccess(Access): ir::Expr
        +lowerMergeLattice(MergeLattice, IndexVar, IndexStmt, ...): ir::Stmt
    }
    
    Lowerer o-- LowererImpl : contains
    LowererImpl <|-- LowererImplImperative : implements
```

**Diagram: Lowerer Class Hierarchy**

Sources: [src/lower/lower.cpp:36-45](), [include/taco/lower/lowerer_impl_imperative.h:52-605]()

## Lowering Process

The lowering process transforms tensor algebra expressions in index notation form to low-level IR code. This transformation follows a recursive descent pattern, handling each index notation construct and generating appropriate IR code.

```mermaid
flowchart TD
    A["IndexStmt"] --> B["Lowerer.lower()"]
    B --> C["Check if lowerable"]
    C -->|"Yes"| D["LowererImpl.lower()"]
    C -->|"No"| E["Error: Not lowerable"]
    
    D --> F["Create Iterators & Tensors"]
    F --> G["Build Iteration Structure"]
    G --> H["Generate IR Code"]
    H --> I["Optimize IR"]
    I --> J["Return IR Stmt"]
    
    subgraph "Implementation-specific"
        F
        G
        H
        I
    end
```

**Diagram: Lowering Process Flow**

Sources: [src/lower/lower.cpp:47-64](), [src/lower/lowerer_impl_imperative.cpp:233-447]()

## Core Components

### 1. Lowerer Class

The `Lowerer` class serves as the primary interface for the lowering process. It contains a reference to an implementation object that handles the actual lowering operations.

```cpp
// Interface for lowering index statements to IR
Lowerer::Lowerer() : impl(new LowererImplImperative()) {}
Lowerer::Lowerer(LowererImpl* impl) : impl(impl) {}

// Main function to lower an index statement
ir::Stmt lower(IndexStmt stmt, std::string name, 
               bool assemble, bool compute, bool pack, bool unpack,
               Lowerer lowerer)
```

Sources: [src/lower/lower.cpp:36-64]()

### 2. LowererImpl and LowererImplImperative

The `LowererImpl` interface defines the contract for lowering implementations, while `LowererImplImperative` provides a concrete implementation that lowers index notation to imperative IR code.

The `LowererImplImperative` class contains a large number of specialized lowering methods for different index notation constructs:

| Method | Purpose |
|--------|---------|
| `lower(IndexStmt, string, bool, bool, bool, bool)` | Main lowering entry point |
| `lowerAssignment(Assignment)` | Handle tensor assignments |
| `lowerForall(Forall)` | Handle for-all loops over index variables |
| `lowerYield(Yield)` | Handle yield statements |
| `lowerAccess(Access)` | Handle tensor access expressions |
| `lowerMergeLattice(MergeLattice, ...)` | Lower merge lattice for sparse iteration |

Sources: [include/taco/lower/lowerer_impl_imperative.h:52-603](), [src/lower/lowerer_impl_imperative.cpp:72-607]()

## Lowering Process Stages

The lowering process consists of several key stages, each handling different aspects of the transformation from index notation to IR.

```mermaid
flowchart TD
    A["IndexStmt"] --> B["1. Analyze & Validate"]
    B --> C["2. Create Variables & Iterators"]
    C --> D["3. Setup Storage & Dimensions"]
    D --> E["4. Generate Loop Structure"]
    E --> F["5. Generate Computation Code"]
    F --> G["6. Finalize Result Arrays"]
    G --> H["7. Post-processing"]
    H --> I["Final IR Stmt"]
    
    subgraph "Key Data Structures"
        J["Iterators"]
        K["MergeLattice"]
        L["ProvenanceGraph"]
    end
    
    C -.-> J
    E -.-> K
    B -.-> L
```

**Diagram: Detailed Lowering Process Stages**

Sources: [src/lower/lowerer_impl_imperative.cpp:233-447]()

### 1. Analysis and Validation

Before lowering begins, the system checks if the index statement is lowerable using the `isLowerable` function, which verifies that the statement is in concrete index notation form.

```cpp
bool isLowerable(IndexStmt stmt, std::string* reason) {
  // Must be concrete index notation
  string r;
  if (!isConcreteNotation(stmt, &r)) {
    *reason = "the index statement is not in concrete index notation, because " + r;
    return false;
  }
  return true;
}
```

Sources: [src/lower/lower.cpp:67-84]()

### 2. Creating Variables and Iterators

The `LowererImplImperative::lower` method begins by setting up the necessary data structures:

1. Creates result, parameter, and temporary variables
2. Converts tensor variables to IR variables
3. Creates iterators for each tensor dimension
4. Sets up the provenance graph to track relationships between index variables

Sources: [src/lower/lowerer_impl_imperative.cpp:244-311]()

### 3. Handling Different Index Notation Constructs

The lowering process handles different index notation constructs recursively, with specialized methods for each construct type:

#### Assignment Lowering

Assignments are lowered to store operations in the IR, with special handling for different tensor types and reduction operations:

```cpp
Stmt LowererImplImperative::lowerAssignment(Assignment assignment) {
  // Determine if computation is needed
  // Get the right-hand side expression
  // For scalar assignments: generate scalar assignment code
  // For tensor assignments: generate code to store into tensor at specific indices
  // Handle compound assignments (+=, etc.)
}
```

Sources: [src/lower/lowerer_impl_imperative.cpp:450-607]()

#### ForAll Lowering

ForAll loops are a key construct in index notation. The lowering process generates the appropriate loop structure based on the iteration space:

```cpp
Stmt LowererImplImperative::lowerForall(Forall forall) {
  // Recover derived index variables
  // Initialize the index variable
  // Split iterators into different categories (appenders, inserters, etc.)
  // Generate the appropriate loop structure based on iterator types
  // Handle parallel loops if needed
}
```

Sources: [src/lower/lowerer_impl_imperative.cpp:647-758]()

## Merge Lattice Integration

A critical aspect of the Lowerer Framework is its integration with the Merge Lattice system for handling sparse tensor operations efficiently. The `lowerMergeLattice` method translates the merge lattice into IR code that implements the sparse iteration strategy.

```cpp
Stmt LowererImplImperative::lowerMergeLattice(MergeLattice lattice, 
                                             IndexVar coordinateVar,
                                             IndexStmt statement, 
                                             const std::set<Access>& reducedAccesses, 
                                             MergeStrategy mergeStrategy) {
  // Generate code to iterate over the sparse iteration space described by the lattice
  // Handle different merge points in the lattice
  // Generate code for each region in the sparse iteration space
}
```

The merge lattice is created from an index statement and guides how the code iterates through sparse tensor data structures:

```cpp
MergeLattice MergeLattice::make(Forall forall, Iterators iterators, 
                               ProvenanceGraph provGraph, 
                               std::set<IndexVar> definedIndexVars,
                               std::map<TensorVar, const AccessNode *> whereTempsToResult)
```

Sources: [src/lower/merge_lattice.cpp:1005-1017](), [include/taco/lower/lowerer_impl_imperative.h:155-158]()

## Code Generation

After determining the iteration structure using the merge lattice, the lowerer generates IR code for the computation. This includes:

1. Generating code to access tensor elements
2. Generating computation code for expressions
3. Generating code to store results back to tensors
4. Handling special cases like reductions

The IR generators provide utilities for common operations:

```cpp
// Generate compound store operations (e.g., a[i] += val)
Stmt compoundStore(Expr a, Expr i, Expr val, bool use_atomics, ParallelUnit atomic_parallel_unit)

// Generate compound assignments (e.g., a += val)
Stmt compoundAssign(Expr a, Expr val, bool use_atomics, ParallelUnit atomic_parallel_unit)

// Generate dynamic memory allocation operations
Stmt doubleSizeIfFull(Expr a, Expr size, Expr needed)
```

Sources: [src/ir/ir_generators.cpp:10-47](), [include/taco/ir/ir_generators.h:14-28]()

## Integration with Tensor Formats

The Lowerer Framework works with different tensor formats through the iterator interface. Each format provides specific implementations for operations like accessing coordinates, positions, and inserting new elements.

For example, the Compressed format (used for sparse matrices) implements:

```cpp
// Get iterator bounds for the positions in a compressed format
ModeFunction CompressedModeFormat::posIterBounds(Expr parentPos, Mode mode) const {
  Expr pbegin = Load::make(getPosArray(mode.getModePack()), parentPos);
  Expr pend = Load::make(getPosArray(mode.getModePack()),
                         ir::Add::make(parentPos, 1));
  return ModeFunction(Stmt(), {pbegin, pend});
}

// Access coordinate at a position
ModeFunction CompressedModeFormat::posIterAccess(ir::Expr pos,
                                               std::vector<ir::Expr> coords,
                                               Mode mode) const {
  Expr idxArray = getCoordArray(mode.getModePack());
  Expr stride = (int)mode.getModePack().getNumModes();
  Expr idx = Load::make(idxArray, ir::Mul::make(pos, stride));
  return ModeFunction(Stmt(), {idx, true});
}
```

The Singleton format (for single elements) implements similar methods with different behavior:

```cpp
ModeFunction SingletonModeFormat::posIterBounds(Expr parentPos, Mode mode) const {
  return ModeFunction(Stmt(), {parentPos, ir::Add::make(parentPos, 1)});
}
```

Sources: [src/lower/mode_format_compressed.cpp:80-105](), [src/lower/mode_format_singleton.cpp:74-88]()

## Summary

The Lowerer Framework is a central component of TACO that transforms high-level tensor algebra expressions into efficient low-level IR code. It handles the complexities of sparse tensor operations through the merge lattice system and provides specialized code generation for different tensor formats and operations.

Key features of the framework include:
- Modular design separating interface (Lowerer) from implementation (LowererImplImperative)
- Support for different tensor formats through a common iterator interface
- Efficient handling of sparse iteration spaces using the merge lattice
- Specialized lowering for different index notation constructs
- Integration with IR generation utilities for common operations

Understanding the Lowerer Framework is essential for understanding how TACO optimizes tensor algebra operations and generates efficient code for diverse tensor formats and operations.

---

# Page: Merge Lattice

# Merge Lattice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/lower/iterator.h](include/taco/lower/iterator.h)
- [include/taco/lower/merge_lattice.h](include/taco/lower/merge_lattice.h)
- [include/taco/util/collections.h](include/taco/util/collections.h)
- [src/lower/iterator.cpp](src/lower/iterator.cpp)
- [src/lower/lower.cpp](src/lower/lower.cpp)
- [src/lower/merge_lattice.cpp](src/lower/merge_lattice.cpp)
- [test/tests-merge_lattice.cpp](test/tests-merge_lattice.cpp)

</details>



## Purpose and Scope

This document explains the Merge Lattice data structure in TACO (Tensor Algebra Compiler) and its role in the compilation pipeline. The merge lattice is a critical component in TACO's lowering phase that determines how to efficiently iterate over sparse and dense tensors during code generation. It's responsible for creating effective execution plans for tensor expressions by managing the coordination of different iteration spaces across multiple tensor formats.

For information about the overall lowering process, see [The Lowerer Framework](#4.1). For details on how tensors are navigated during computation, see [Iteration and Tensor Paths](#4.3).

## Position in the Compilation Pipeline

```mermaid
graph TD
    IndexStmt[IndexStmt Expression] --> |"transformation"| ConcreteForms[Concrete Index Notation]
    ConcreteForms --> |"lowering"| Lowerer[Lowerer]
    Lowerer --> |"constructs"| MergeLattice["MergeLattice"]
    MergeLattice --> |"guides iteration strategy"| IRGeneration[IR Code Generation]
    IRGeneration --> CompiledCode[Executable Code]
    
    subgraph "Lowering Phase"
        Lowerer
        MergeLattice
        IRGeneration
    end
```

Sources: [src/lower/lower.cpp:47-64](), [src/lower/merge_lattice.cpp:1004-1012]()

## Key Concepts

The merge lattice represents a structured approach to iterating over tensor coordinates when executing tensor algebra expressions. It solves a fundamental problem: given multiple tensors with different storage formats (dense, sparse, compressed, etc.), how do we efficiently iterate through the necessary coordinates to perform computation?

### Merge Points and Lattice Structure

```mermaid
classDiagram
    class MergeLattice {
        +vector~MergePoint~ points_
        +set~set~Iterator~~ regionsToKeep
        +make(Forall, Iterators, ProvenanceGraph, set~IndexVar~)
        +points()
        +iterators()
        +locators()
        +results()
        +subLattice(MergePoint)
    }
    
    class MergePoint {
        +vector~Iterator~ iterators()
        +vector~Iterator~ locators()
        +vector~Iterator~ results()
        +set~Iterator~ tensorRegion()
        +bool isOmitter()
        +vector~Iterator~ rangers()
        +vector~Iterator~ mergers()
    }
    
    MergeLattice *-- MergePoint : "contains"
    
    class Iterator {
        +bool isDimensionIterator()
        +bool isModeIterator()
        +bool hasCoordIter()
        +bool hasPosIter()
        +bool hasLocate()
        +bool isOrdered()
        +getIndexVar()
        +getMode()
    }
    
    MergePoint o-- Iterator : "uses"
```

Sources: [include/taco/lower/merge_lattice.h:23-140](), [include/taco/lower/merge_lattice.h:166-220]()

A merge lattice consists of merge points, each representing a specific iteration strategy for a subset of the tensor expression. The design encapsulates the following key aspects:

1. **MergeLattice**: A collection of merge points that collectively define the complete iteration strategy for an expression
2. **MergePoint**: A point in the lattice that specifies:
   - **Iterators**: Tensors to co-iterate through
   - **Locators**: Tensors to locate into (using binary search or other locate operations)
   - **Results**: Output tensors to write results into

Sources: [include/taco/lower/merge_lattice.h:147-165]()

## Iterator Classification

```mermaid
graph TD
    Iterator["Iterator"] --> DimensionIterator["Dimension Iterator"]
    Iterator --> ModeIterator["Mode Iterator"]
    
    ModeIterator --> |"Properties"| Properties["Properties:
    - isFull()
    - isOrdered()
    - isUnique()
    - isBranchless()
    - isCompact()
    - isZeroless()"]
    
    ModeIterator --> |"Capabilities"| Capabilities["Capabilities:
    - hasCoordIter()
    - hasPosIter()
    - hasLocate()
    - hasInsert()
    - hasAppend()"]
    
    subgraph "Iterator Classification"
        DimensionIterator
        ModeIterator
        Properties
        Capabilities
    end
```

Sources: [include/taco/lower/iterator.h:62-86](), [src/lower/iterator.cpp:174-246]()

The merge lattice relies heavily on the Iterator abstraction in TACO. Iterators are classified into:

1. **Dimension Iterators**: Iterate over all possible coordinates in a dimension (dense space)
2. **Mode Iterators**: Iterate over coordinates in a specific tensor mode with properties like:
   - **Full**: Iterates over the entire dimension space
   - **Ordered**: Iterates in coordinate order
   - **Sparse**: Iterates only over stored (non-zero) coordinates

Iterators also have different capabilities that influence how they can be used in a merge lattice:
- **Coordinate Iteration**: Iterate by coordinate values (`hasCoordIter()`)
- **Position Iteration**: Iterate by positions in the data structure (`hasPosIter()`)
- **Locate**: Find the position of a coordinate (`hasLocate()`)

Sources: [src/lower/iterator.cpp:174-246]()

## Lattice Construction

The process of constructing a merge lattice involves analyzing an expression and creating appropriate merge points based on the expression's structure and the formats of the tensors involved.

```mermaid
flowchart TD
    IndexStmt["Index Statement"] --> MergeLatticeBuilder["MergeLatticeBuilder"]
    MergeLatticeBuilder --> |"builds lattice for"| ExprNode["Expression Node"]
    
    ExprNode --> |"types"| ExprType["Access, Literal, Add, Mul, etc."]
    
    MergeLatticeBuilder --> |"creates"| MergeLattice["Merge Lattice"]
    
    subgraph "Expression Analysis"
        ExprType --> AddNode["AddNode → Union Lattices"]
        ExprType --> MulNode["MulNode → Intersect Lattices"]
        ExprType --> AccessNode["AccessNode → Create Access Iterator"]
    end
    
    AddNode --> MergeLattice
    MulNode --> MergeLattice
    AccessNode --> MergeLattice
```

Sources: [src/lower/merge_lattice.cpp:22-996]()

The construction process follows these key steps:

1. **Expression Analysis**: MergeLatticeBuilder visits expression nodes and builds merge lattices based on node types
2. **Operation Handling**:
   - **Addition**: Creates a union of lattices (representing a "OR" over iteration spaces)
   - **Multiplication**: Creates an intersection of lattices (representing a "AND" over iteration spaces)
   - **Access**: Creates iterators for accessing tensor elements

Sources: [src/lower/merge_lattice.cpp:274-288](), [src/lower/merge_lattice.cpp:232-279]()

## Lattice Operations

Two fundamental operations combine merge lattices:

### Intersection of Lattices

```mermaid
graph LR
    L1["Lattice A"] --> |"intersectLattices"| Result["A ∩ B"]
    L2["Lattice B"] --> |"intersectLattices"| Result
    
    subgraph "Intersection Process"
        Result --> MP["Merge all combinations of points"]
        MP --> |"locateFromLeft()"| Choose["Choose side to locate from"]
        Choose --> Intersect["Intersect each pair of points"]
    end
```

Sources: [src/lower/merge_lattice.cpp:538-616]()

Intersection represents the common iteration space between two lattices, used when tensors are multiplied. Key characteristics:

- Creates combinations of points from both lattices
- Must decide which side to "locate" from (binary search)
- Represents the requirement to visit coordinates present in both lattices

### Union of Lattices

```mermaid
graph LR
    L1["Lattice A"] --> |"unionLattices"| Result["A ∪ B"]
    L2["Lattice B"] --> |"unionLattices"| Result
    
    subgraph "Union Process"
        Result --> Intersect["Find intersections first"]
        Intersect --> AddPoints["Append A's points"]
        AddPoints --> AddPointsB["Append B's points"]
        AddPointsB --> Optimize["Optimize point placement"]
    end
```

Sources: [src/lower/merge_lattice.cpp:622-706]()

Union represents the combined iteration space, used when tensors are added. Key characteristics:

- Includes points from both lattices
- Includes intersections of the lattices
- Optimizes by moving iterators to appropriate sets

## Example: Building a Merge Lattice

Let's examine how a merge lattice is constructed for a simple tensor expression:

```
C(i) = A(i) + B(i)  // Where A is dense and B is sparse
```

For this expression, the merge lattice would contain:

```mermaid
graph TD
    subgraph "Merge Lattice for C(i) = A(i) + B(i)"
        MP1["MergePoint 1: {i, B(i)} iterators, {A(i)} locators, {C(i)} results"]
        MP2["MergePoint 2: {i} iterators, {A(i)} locators, {C(i)} results"]
    end
    
    MP1 --> |"represents"| Desc1["Iterate where both A and B have values"]
    MP2 --> |"represents"| Desc2["Iterate where only A has values"]
```

Sources: [test/tests-merge_lattice.cpp:305-322]()

This lattice has two merge points:
1. First point handles coordinates where both A and B have values
2. Second point handles coordinates where only A has values (since A is dense)

The resulting generated code would iterate over all coordinates in the dense space (for A) and also efficiently process the sparse coordinates from B.

## Advanced Features

### Point Types and Optimization

Merge lattice points can be classified as producers or omitters, indicating whether they produce a value or should be omitted from the final computation:

```mermaid
graph TD
    Point["Merge Point"] --> |"can be"| Producer["Producer Point
    - Generates a value at this coordinate"]
    Point --> |"can be"| Omitter["Omitter Point
    - Skips computation at this coordinate"]
    
    subgraph "Optimization"
        Producer --> Deduplicate["Deduplicate regions"]
        Omitter --> RemoveUnnecessary["Remove unnecessary points"]
    end
```

Sources: [src/lower/merge_lattice.cpp:936-994]()

The merge lattice performs several optimizations:

1. **Deduplication**: Removes points that iterate over identical regions
2. **Dimension Iterator Management**: Ensures dimension iterators are properly included when needed
3. **Point Type Correction**: Ensures correct handling of producer/omitter points when combining lattices

Sources: [src/lower/merge_lattice.cpp:515-532](), [src/lower/merge_lattice.cpp:902-994]()

### Regions to Keep

The merge lattice tracks regions that must be preserved during optimization:

```mermaid
graph LR
    Lattice["Merge Lattice"] --> |"contains"| RegionsToKeep["Regions To Keep
    - Sets of iterators that must be preserved"]
    
    RegionsToKeep --> |"ensures"| Correctness["Correctness of special operations"]
    
    subgraph "Region Tracking"
        Special["Special Regions"] --> |"tracked in"| Calls["Function Calls"]
        Special --> |"preserved during"| Optimization["Lattice Optimization"]
    end
```

Sources: [src/lower/merge_lattice.cpp:307-326](), [include/taco/lower/merge_lattice.h:122-123]()

## Relationship to Tensor Formats

The behavior of the merge lattice varies significantly depending on the formats of the tensors involved:

| Format | Iterator Properties | Merge Lattice Behavior |
|--------|---------------------|------------------------|
| Dense  | isFull() = true<br>isOrdered() = true | Often placed in locator set<br>Must iterate entire space |
| Sparse/Compressed | isFull() = false<br>isOrdered() = true | Often in iterator set<br>Enables sparse iteration |
| Hashed | isOrdered() = false<br>hasLocate() = true | Typically used as locator<br>Requires dimension iterator |

Sources: [test/tests-merge_lattice.cpp:43-63](), [test/tests-merge_lattice.cpp:543-616]()

The merge lattice automatically adapts to different tensor formats by:

1. Placing iterators in appropriate sets based on their capabilities
2. Adding dimension iterators when required (e.g., for unordered formats)
3. Optimizing iteration strategy based on format properties

Sources: [src/lower/merge_lattice.cpp:792-812]()

## Conclusion

The merge lattice is a powerful abstraction in TACO that enables efficient iteration over mixed sparse and dense tensors. By analyzing tensor expressions and formats, it creates an optimized execution plan that minimizes redundant computation and maximizes performance through selective iteration over non-zero elements.

Understanding how merge lattices work is essential for comprehending TACO's approach to sparse tensor algebra and the performance characteristics of the generated code.

---

# Page: Iteration and Tensor Paths

# Iteration and Tensor Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/lower/iterator.h](include/taco/lower/iterator.h)
- [include/taco/lower/merge_lattice.h](include/taco/lower/merge_lattice.h)
- [include/taco/util/collections.h](include/taco/util/collections.h)
- [src/lower/iterator.cpp](src/lower/iterator.cpp)
- [src/lower/tensor_path.cpp](src/lower/tensor_path.cpp)
- [src/lower/tensor_path.h](src/lower/tensor_path.h)
- [test/tests-merge_lattice.cpp](test/tests-merge_lattice.cpp)

</details>



This page explains how TACO navigates through tensor data structures during computation. It describes the tensor path abstraction, iterator design, and merge lattice construction that enable efficient iteration over sparse and dense tensor formats.

For information about the Merge Lattice data structure specifically, see [Merge Lattice](#4.2). For lowering process details, see [The Lowerer Framework](#4.1).

## 1. Tensor Paths

A tensor path represents the traversal route through a tensor's storage hierarchy when accessing elements. In TACO, when you have a tensor access expression like `A(i,j,k)`, this results in a path through the index variables. The exact path order (e.g., `i->j->k` or `j->k->i`) is determined by the ordering of levels in the tensor storage tree.

```mermaid
graph TD
    subgraph "Tensor Access Example"
        ACC["Access A(i,j,k)"]
    end
    
    subgraph "Tensor Path Components"
        TP["TensorPath"]
        TPS1["TensorPathStep<br>(Level 0)"]
        TPS2["TensorPathStep<br>(Level 1)"]
        TPS3["TensorPathStep<br>(Level 2)"]
    end
    
    ACC --> TP
    TP --> TPS1
    TP --> TPS2
    TP --> TPS3
    
    subgraph "Key Properties"
        TP --- |"getAccess()"| ACC
        TP --- |"getVariables()"| VARS["Index Variables [i,j,k]"]
        TP --- |"getStep(i)"| STEP["Step at position i"]
        TPS1 --- |"getPath()"| TP
        TPS1 --- |"getStep()"| LEVEL["Level in tensor hierarchy"]
    end
```

Sources: [src/lower/tensor_path.h:10-82](), [src/lower/tensor_path.cpp:15-113]()

### 1.1 TensorPath Class

The `TensorPath` class connects tensor access expressions to the iteration path through the tensor's storage hierarchy. It provides:

- Access to the original tensor access expression via `getAccess()`
- The ordered list of index variables in the path via `getVariables()`
- Methods to retrieve individual steps along the path via `getStep()`

Each tensor path step corresponds to a level in the tensor storage hierarchy and is represented by the `TensorPathStep` class.

```cpp
// Creating a tensor path from an access expression A(i,j,k)
TensorPath path({i, j, k}, Access(A, {i, j, k}));

// Getting information about the path
const Access& access = path.getAccess();          // Returns the access A(i,j,k)
const vector<IndexVar>& vars = path.getVariables(); // Returns [i,j,k]
size_t pathSize = path.getSize();                 // Returns 3
TensorPathStep step = path.getStep(1);            // Returns step at level 1 (j)
```

Sources: [src/lower/tensor_path.h:22-54](), [src/lower/tensor_path.cpp:16-76]()

### 1.2 TensorPathStep Class

The `TensorPathStep` class represents a single step along a tensor path, corresponding to one level in the tensor storage hierarchy. It provides:

- A reference to the parent path via `getPath()`
- The position of this step in the path via `getStep()`

Sources: [src/lower/tensor_path.h:59-79](), [src/lower/tensor_path.cpp:80-113]()

## 2. Iterators

Iterators in TACO provide a way to navigate through the storage hierarchy of tensors. They encapsulate the details of different storage formats and allow for format-agnostic iteration over tensor data.

```mermaid
classDiagram
    class Iterator {
        +isRoot() bool
        +isLeaf() bool
        +getParent() Iterator
        +getChild() Iterator
        +getIndexVar() IndexVar
        +getTensor() Expr
        +getMode() Mode
        +getPosVar() Expr
        +getCoordVar() Expr
        +getIteratorVar() Expr
        +getEndVar() Expr
        +isDimensionIterator() bool
        +isModeIterator() bool
        +isFull() bool
        +isOrdered() bool
        +hasCoordIter() bool
        +hasPosIter() bool
        +hasLocate() bool
        +hasInsert() bool
        +hasAppend() bool
    }
    
    class Iterators {
        +levelIterator(ModeAccess) Iterator
        +levelIterators() map~ModeAccess,Iterator~
        +modeAccess(Iterator) ModeAccess
        +modeIterator(IndexVar) Iterator
        +modeIterators() map~IndexVar,Iterator~
    }
    
    Iterators --> Iterator : manages
```

Sources: [include/taco/lower/iterator.h:35-235](), [src/lower/iterator.cpp:17-485]()

### 2.1 Iterator Types

TACO has several types of iterators:

1. **Dimension Iterator**: Iterates over an index variable's dimension. Created when an index variable appears in a forall statement.
2. **Mode Iterator**: Iterates over a specific mode of a tensor. Contains information about the tensor mode's properties.
3. **Root Iterator**: The top-level iterator for a tensor access.
4. **Leaf Iterator**: The bottom-level iterator for a tensor access.

The `Iterator` class provides several methods to query the capabilities of the iterator:

```
hasCoordIter()  - Has coordinate value iteration capability
hasPosIter()    - Has coordinate position iteration capability
hasLocate()     - Has locate capability
hasInsert()     - Has insert capability
hasAppend()     - Has append capability
```

Sources: [src/lower/iterator.cpp:174-258]()

### 2.2 Iterator Variables

Each iterator has associated variables for navigating the tensor:

- `posVar`: Position variable (e.g., `p_i`) for indexing into levels
- `coordVar`: Coordinate variable (e.g., `i`) for the actual index
- `endVar`: Variable marking the end bound for iteration
- `beginVar`: Variable marking the starting bound for iteration

These variables are used during code generation to produce the iteration logic.

```mermaid
graph TD
    subgraph "Iterator Hierarchy Example"
        ROOT["Root Iterator"]
        MODE1["Mode Iterator (Level 1)"]
        MODE2["Mode Iterator (Level 2)"]
        
        ROOT --> MODE1
        MODE1 --> MODE2
    end
    
    subgraph "Iterator Variables"
        POS["posVar: p_i"]
        COORD["coordVar: i"]
        END["endVar: p_i_end"]
        BEGIN["beginVar: p_i_begin"]
    end
    
    MODE1 --- POS
    MODE1 --- COORD
    MODE1 --- END
    MODE1 --- BEGIN
```

Sources: [src/lower/iterator.cpp:136-173]()

### 2.3 Iterators Collection Class

The `Iterators` class manages collections of iterators:

- **Level Iterators**: Map from mode accesses to iterators that iterate over tensor coordinate hierarchies
- **Mode Iterators**: Map from index variables to iterators that iterate over tensor modes

This class creates and organizes the appropriate iterators based on a concrete index notation statement, establishing the connection between the index notation and the iteration strategy.

```cpp
// Creating iterators from a statement
Iterators iterators(stmt);

// Retrieving a level iterator for a specific mode access
Iterator levelIterator = iterators.levelIterator(ModeAccess(access, level));

// Retrieving a mode iterator for an index variable
Iterator modeIterator = iterators.modeIterator(indexVar);
```

Sources: [include/taco/lower/iterator.h:245-288](), [src/lower/iterator.cpp:500-684]()

## 3. Merge Lattice

The merge lattice is a key data structure in TACO that determines the iteration strategy for sparse tensor operations. It represents the sequence of operations needed to iterate through the potentially sparse iteration space.

```mermaid
graph TD
    subgraph "Merge Lattice Structure"
        ML["MergeLattice"]
        MP1["MergePoint 1"]
        MP2["MergePoint 2"]
        MP3["MergePoint 3"]
        
        ML --- MP1
        ML --- MP2
        ML --- MP3
    end
    
    subgraph "MergePoint Components"
        IT["iterators()"]
        RA["rangers()"]
        ME["mergers()"]
        LO["locators()"]
        RE["results()"]
    end
    
    MP1 --- IT
    MP1 --- RA
    MP1 --- ME
    MP1 --- LO
    MP1 --- RE
```

Sources: [include/taco/lower/merge_lattice.h:23-144]()

### 3.1 Merge Points

A merge point represents a specific iteration subspace within the larger computation. It divides iterators into several categories:

1. **Rangers**: Iterators that must be iterated until exhaustion
2. **Mergers**: Iterators whose coordinates must be merged with the min function
3. **Locators**: Iterators that are queried to retrieve positions
4. **Results**: Iterators for tensor results that are being written to

```cpp
// A merge point combines different types of iterators
MergePoint point(
    {it1, it2},     // iterators (rangers and mergers)
    {it3},          // locators
    {resultIt}      // results
);

// Retrieving components
std::vector<Iterator> rangers = point.rangers();
std::vector<Iterator> mergers = point.mergers();
std::vector<Iterator> locators = point.locators();
std::vector<Iterator> results = point.results();
```

Sources: [include/taco/lower/merge_lattice.h:147-224]()

### 3.2 Merge Lattice Construction

The merge lattice is constructed by analyzing a forall statement's expression tree and creating merge points based on the operation types and tensor formats:

- For **multiply** operations, the operands must be co-iterated (all present at the same time)
- For **addition** operations, separate merge points are created for different combinations of operands
- Sparse and dense format differences affect how the lattice is constructed

The `MergeLattice::make` static method creates the lattice by analyzing the index notation:

```cpp
// Create a merge lattice from a forall statement
MergeLattice lattice = MergeLattice::make(forall, iterators, provGraph, {});
```

The constructor analyzes the statement to determine how to iterate efficiently over the sparse data structures involved.

Sources: [include/taco/lower/merge_lattice.h:49-50](), [test/tests-merge_lattice.cpp:124-126]()

## 4. Iteration Strategy

The iteration strategy in TACO combines tensor paths, iterators, and the merge lattice to efficiently navigate through tensor data during computation.

```mermaid
flowchart TD
    subgraph "Iteration Strategy Overview"
        IN["Index Notation"]
        TP["Tensor Paths"]
        IT["Iterators"]
        ML["Merge Lattice"]
        IR["IR Generation"]
        
        IN --> TP
        TP --> IT
        IT --> ML
        ML --> IR
    end
    
    subgraph "Iteration Process"
        MP1["MergePoint 1"]
        MP2["MergePoint 2"]
        MP3["MergePoint 3"]
        
        COND1{"Exhausted?"}
        COND2{"Exhausted?"}
        
        LOOP["Iterate Next Point"]
        
        MP1 --> COND1
        COND1 --"Yes"--> MP2
        COND1 --"No"--> LOOP
        LOOP --> MP1
        
        MP2 --> COND2
        COND2 --"Yes"--> MP3
        COND2 --"No"--> LOOP
    end
```

Sources: [test/tests-merge_lattice.cpp:120-127](), [include/taco/lower/merge_lattice.h:49-50]()

### 4.1 From Index Notation to Iteration

The process of converting index notation to iteration occurs through these steps:

1. **Access Expressions** in index notation are analyzed to create **Tensor Paths**
2. **Tensor Paths** are used to create appropriate **Iterators** for each tensor access
3. **Iterators** are organized into a **Merge Lattice** that determines the iteration strategy
4. The **Merge Lattice** is used during code generation to produce the iteration logic

This process handles the complexity of different tensor formats (dense, sparse, compressed) by encapsulating format-specific details within the iterators and the merge lattice construction.

### 4.2 Co-iteration and Merged Iteration

TACO uses two primary approaches to iterate through the sparse iteration space:

1. **Co-iteration**: When multiple iterators must access the same coordinate simultaneously (e.g., in multiplication)
2. **Merged Iteration**: When merging coordinates from multiple iterators (e.g., in addition)

The merge lattice represents this iteration strategy through its merge points, where each point represents a specific part of the iteration space to visit.

```
For a computation like: C(i) = A(i) * B(i) + D(i)

The merge lattice might have these points:
- Point 1: Co-iterate A(i) and B(i) for multiplication
- Point 2: Iterate remaining elements in D(i)
```

Sources: [test/tests-merge_lattice.cpp:162-229](), [test/tests-merge_lattice.cpp:232-323]()

### 4.3 Handling Different Format Combinations

The iteration strategy changes based on the formats of the tensors involved:

- **Dense + Dense**: Simple nested loops through the entire dimension
- **Sparse + Sparse**: Coordinate-based merging of sparse data structures
- **Dense + Sparse**: Combination of iteration and lookup operations
- **Sparse Formats** (compressed, hashed, etc.): Format-specific iteration patterns

These strategies are captured in the merge lattice and implemented through the iterator methods during code generation.

Sources: [test/tests-merge_lattice.cpp:129-159](), [test/tests-merge_lattice.cpp:375-541](), [test/tests-merge_lattice.cpp:543-616]()

## Summary

TACO's iteration and tensor path system provides a flexible and efficient way to navigate through tensor data structures. The key components are:

1. **Tensor Paths**: Connect tensor access expressions to the traversal path through tensor storage
2. **Iterators**: Provide a uniform interface for iterating over different tensor formats
3. **Merge Lattice**: Determines the optimal iteration strategy for sparse tensor operations

This approach allows TACO to generate efficient code for a wide variety of tensor operations, formats, and sparsity patterns, which is a crucial capability for a tensor algebra compiler.

---

# Page: Workspace Management

# Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation.h](include/taco/index_notation/index_notation.h)
- [include/taco/index_notation/kernel.h](include/taco/index_notation/kernel.h)
- [include/taco/index_notation/provenance_graph.h](include/taco/index_notation/provenance_graph.h)
- [include/taco/lower/lowerer_impl.h](include/taco/lower/lowerer_impl.h)
- [src/index_notation/index_notation.cpp](src/index_notation/index_notation.cpp)
- [src/index_notation/kernel.cpp](src/index_notation/kernel.cpp)
- [src/index_notation/provenance_graph.cpp](src/index_notation/provenance_graph.cpp)
- [src/index_notation/transformations.cpp](src/index_notation/transformations.cpp)
- [src/lower/lowerer_impl.cpp](src/lower/lowerer_impl.cpp)
- [test/tests-lower.cpp](test/tests-lower.cpp)
- [test/tests-scheduling-eval.cpp](test/tests-scheduling-eval.cpp)
- [test/tests-scheduling.cpp](test/tests-scheduling.cpp)
- [test/tests-workspaces.cpp](test/tests-workspaces.cpp)

</details>



## Purpose and Overview

The Workspace Management system in TACO (Tensor Algebra Compiler) provides mechanisms for creating and managing temporary storage spaces (workspaces) used during tensor computations. Workspaces store intermediate results to avoid recomputing expensive expressions and to facilitate optimizations like tiling, fusion, and precomputation. This page documents how workspaces are defined, implemented, and used within the TACO system.

For information about the overall lowering process, see [The Lowering Process](#4), and for details about iteration through tensor data, see [Iteration and Tensor Paths](#4.3).

Sources: [include/taco/index_notation/index_notation.h:186-204](), [src/index_notation/index_notation.cpp:88-100]()

## Workspace Concepts

### What are Workspaces?

Workspaces in TACO are temporary tensors that store intermediate results of subexpressions. They serve several important purposes:

1. **Avoiding redundant computation** - By computing a value once and reusing it
2. **Enabling loop optimizations** - Supporting tiling and fusion optimizations
3. **Memory hierarchy utilization** - Enabling data to be held in faster memory levels

A workspace is created by transforming an index expression to store its results in a temporary tensor variable, which is then used in place of the original expression in subsequent computations.

Sources: [src/index_notation/transformations.cpp:236-264](), [test/tests-workspaces.cpp:13-186]()

### Workspace in the TACO System Architecture

```mermaid
graph TD
    subgraph "Index Notation Layer"
        IndexExpr["IndexExpr"]
        IndexStmt["IndexStmt"]
        TensorVar["TensorVar"]
        Workspace["Workspace TensorVar"]
    end

    subgraph "Transformation Layer" 
        Precompute["Precompute Transformation"]
        WorkspaceMethods["workspace() Methods"]
    end

    subgraph "Lowering Layer"
        LowerImpl["LowererImpl"]
        MergeLattice["MergeLattice"]
        WorkspaceRewriter["WorkspaceRewriter"]
    end

    IndexExpr -->|"stores result to"| Workspace
    Workspace -->|"replaces expression in"| IndexStmt
    IndexExpr -->|"calls"| WorkspaceMethods
    WorkspaceMethods -->|"creates"| Workspace
    IndexStmt -->|"applies"| Precompute
    Precompute -->|"creates/manages"| Workspace
    Workspace -->|"lowered by"| LowerImpl
    LowerImpl -->|"uses"| WorkspaceRewriter
    WorkspaceRewriter -->|"optimizes"| MergeLattice
```

Sources: [include/taco/index_notation/index_notation.h:186-204](), [src/index_notation/transformations.cpp:236-264]()

## Workspace API

TACO provides several methods for creating workspaces:

### IndexExpr Workspace Methods

```cpp
// Store index expression to workspace w.r.t. index variable i
void workspace(IndexVar i, IndexVar iw, std::string name="");

// Store with specific format
void workspace(IndexVar i, IndexVar iw, Format format, std::string name="");

// Store to a provided workspace tensor
void workspace(IndexVar i, IndexVar iw, TensorVar workspace);
```

These methods capture an index expression's result in a workspace tensor, with `i` being the index variable in the original expression and `iw` being the index variable used in the workspace computation.

Sources: [include/taco/index_notation/index_notation.h:186-204](), [src/index_notation/index_notation.cpp:88-100]()

### The Precompute Transformation

A more powerful way to use workspaces is through the `precompute` transformation:

```cpp
// Precompute an expression with respect to specific index variables
IndexStmt precompute(IndexExpr expr, IndexVar i, IndexVar iw, TensorVar workspace);

// Precompute with multiple index variables
IndexStmt precompute(IndexExpr expr, std::vector<IndexVar> i_vars, 
                   std::vector<IndexVar> iw_vars, TensorVar workspace);
```

The `precompute` transformation splits the computation into two parts:
1. A **producer** statement that computes the expression results and stores them in the workspace
2. A **consumer** statement that uses the precomputed values from the workspace

Sources: [src/index_notation/transformations.cpp:236-264](), [src/index_notation/transformations.cpp:391-682]()

## Workspace Implementation Details

### Workspace Creation and Management Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant IndexExpr as "IndexExpr"
    participant Precompute as "Precompute Transformation"
    participant Where as "Where Node"
    participant Kernel as "Kernel"
    
    User->>IndexExpr: Create expression
    User->>Precompute: Apply precompute(expr, i, iw, workspace)
    Precompute->>Where: Create Where(consumer, producer)
    Where->>Kernel: Lower for computation
    Kernel-->>User: Execute computation with workspace
```

Sources: [src/index_notation/transformations.cpp:391-682](), [src/index_notation/kernel.cpp:1-131]()

### Internal Representation

When a workspace is created, TACO internally:

1. Creates a `TensorVar` to represent the workspace
2. Builds a new computation to fill the workspace (producer)
3. Replaces the original expression with a reference to the workspace (consumer)
4. Wraps these in a `Where` node to coordinate execution

The workspace technique internally leverages the relationship between index variables in the original computation and in the workspace computation.

Sources: [src/index_notation/transformations.cpp:412-568]()

## Workspace Usage Patterns

### Common Workspace Transformations

| Transformation | Description | Primary Use Case |
|----------------|-------------|------------------|
| Simple Precompute | Stores a single expression result | Avoid recomputing expensive expressions |
| Tiled Precompute | Stores results for a tile of the iteration space | Improve cache locality |
| Multi-dimensional Precompute | Stores results across multiple dimensions | Complex optimizations |
| Fused Precompute | Combines multiple operations into a workspace | Reduce memory traffic |

Sources: [test/tests-workspaces.cpp:13-309]()

### Workspace Relationship with Other Transformations

Workspaces often work in combination with other transformations:

```mermaid
graph TD
    subgraph "Scheduling Transformations"
        Split["split(i, i0, i1, ...)"]
        Reorder["reorder(i, j, ...)"]
        Precompute["precompute(expr, i, iw, ...)"]
        Fuse["fuse(i, j, f)"]
        Bound["bound(i, i1, bound, ...)"]
    end

    Split -->|"creates tiles"| Precompute
    Precompute -->|"stores intermediate results"| Reorder
    Bound -->|"constrains iteration space"| Precompute
    Fuse -->|"combines loops"| Precompute

    subgraph "Example Transformation Sequence"
        direction LR
        Step1["1. Split Loop"]
        Step2["2. Precompute Result"]
        Step3["3. Reorder Loops"]
        Step1 --> Step2 --> Step3
    end
```

Sources: [test/tests-workspaces.cpp:13-309](), [test/tests-scheduling-eval.cpp:42-56]()

## Workspace Implementation Internals

The workspace implementation involves several components working together:

### Workspace Transformation Process

```mermaid
flowchart TD
    subgraph "Precompute Transformation"
        IndexStmt["Original IndexStmt"]
        PrecomputeRewriter["PrecomputeRewriter"]
        TargetExpr["Target Expression"]
        WorkspaceTensor["Workspace TensorVar"]
        
        IndexStmt -->|"identifies"| TargetExpr
        TargetExpr -->|"stores in"| WorkspaceTensor
        PrecomputeRewriter -->|"creates producer"| ProducerStmt["Producer Statement"]
        PrecomputeRewriter -->|"creates consumer"| ConsumerStmt["Consumer Statement"]
        ProducerStmt -->|"populates"| WorkspaceTensor
        WorkspaceTensor -->|"used in"| ConsumerStmt
        ProducerStmt -->|"wrapped in"| WhereStmt["Where Statement"]
        ConsumerStmt -->|"wrapped in"| WhereStmt
    end
    
    subgraph "Lowering Phase"
        Lowerer["Lowerer"]
        WorkspaceRewriter["WorkspaceRewriter"]
        IRGen["IR Generation"]
        
        WhereStmt -->|"lowered by"| Lowerer
        Lowerer -->|"applies"| WorkspaceRewriter
        WorkspaceRewriter -->|"generates"| IRGen
    end
```

Sources: [src/index_notation/transformations.cpp:412-568](), [src/lower/lowerer_impl.cpp:1-82]()

### Key Components in Implementation

The implementation of workspace management relies on several key components:

1. **IndexExpr::setWorkspace** - Internal method that associates a workspace with an expression
2. **PrecomputeRewriter** - Transformation class that handles rewriting statements to use workspaces
3. **Where** node - Used to structure producer-consumer relationships in the computation
4. **IndexVarRel** - Tracks relationships between index variables (including workspace-related ones)

The `PrecomputeRelNode` in the provenance graph tracks relationships between index variables in the original computation and in workspace computations.

Sources: [src/index_notation/index_notation.cpp:96-99](), [src/index_notation/provenance_graph.cpp:1-116]()

## Workspace Use Cases and Examples

### Example 1: Simple Vector Expression Precomputation

```cpp
IndexVar i("i"), iw("iw");
IndexExpr precomputedExpr = B(i) * C(i);
A(i) = precomputedExpr;

// Create workspace tensor
TensorVar workspace("workspace", Type(Float64, {Dimension(i)}), taco::dense);

// Transform statement to use workspace
IndexStmt stmt = A.getAssignment().concretize();
stmt = stmt.precompute(precomputedExpr, i, iw, workspace);
```

In this example, the expression `B(i) * C(i)` is precomputed and stored in the workspace tensor, which is then used in place of the original expression.

### Example 2: Tiled Matrix Multiplication with Workspace

```cpp
// Matrix multiplication with tiling
IndexVar i0("i0"), i1("i1"), j0("j0"), j1("j1"), k0("k0"), k1("k1");
IndexStmt stmt = C.getAssignment().concretize();

// Split dimensions for tiling
stmt = stmt.split(i, i0, i1, 16)
         .split(j, j0, j1, 16)
         .split(k, k0, k1, 16);

// Define workspace for inner tile computation
TensorVar workspace("workspace", Type(Float64, {16, 16, 16}), Format{Dense, Dense, Dense});

// Precompute part of the expression for the inner tile
IndexExpr precomputedExpr = A(i, k) * B(k, j);
stmt = stmt.precompute(precomputedExpr, {i1, j1, k1}, {i1, j1, k1}, workspace);
```

This example shows a more complex use of workspaces for tiled matrix multiplication, where intermediate results for each tile are precomputed and stored.

Sources: [test/tests-workspaces.cpp:138-186](), [test/tests-workspaces.cpp:189-222]()

## Conclusion

Workspace management is a critical optimization technique in TACO that enables temporary storage of intermediate results. By using workspaces, TACO can avoid redundant computations, enable locality-enhancing optimizations like tiling, and provide a foundation for more complex transformations. 

The workspace API, centered around the `precompute` transformation, provides a flexible mechanism for developers to express these optimizations in a high-level manner while letting TACO handle the low-level details of workspace creation, management, and coordination.

Sources: [include/taco/index_notation/index_notation.h:186-204](), [src/index_notation/transformations.cpp:236-264]()

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/ir/ir.h](include/taco/ir/ir.h)
- [include/taco/ir/ir_printer.h](include/taco/ir/ir_printer.h)
- [include/taco/ir/ir_rewriter.h](include/taco/ir/ir_rewriter.h)
- [include/taco/ir/ir_visitor.h](include/taco/ir/ir_visitor.h)
- [src/ir/ir.cpp](src/ir/ir.cpp)
- [src/ir/ir_printer.cpp](src/ir/ir_printer.cpp)
- [src/ir/ir_rewriter.cpp](src/ir/ir_rewriter.cpp)
- [src/ir/ir_visitor.cpp](src/ir/ir_visitor.cpp)

</details>



## Purpose and Scope

The Intermediate Representation (IR) system in TACO provides a structured way to represent computations in a form that's amenable to analysis, optimization, and code generation. It serves as the bridge between high-level tensor algebra expressions (defined in the [Index Notation](#3) system) and low-level executable code (produced by the [Code Generation](#6) system).

This document describes the architecture of TACO's IR system, including its class hierarchy, node types, and manipulation patterns.

## IR System Overview

TACO's IR is structured as a tree of nodes representing computations and control flow. IR nodes are used to express operations ranging from simple arithmetic to complex control structures and memory management.

```mermaid
graph TD
    subgraph "TACO Compilation Pipeline"
        IndexNotation["Index Notation"] --> Lowering["Lowering Process"]
        Lowering --> IR["Intermediate Representation"]
        IR --> CodeGen["Code Generation"]
        CodeGen --> ExecutableCode["Executable Code"]
    end
    
    subgraph "IR Components"
        IRNode["IRNode Base Class"]
        IRExpr["Expressions (Expr)"]
        IRStmt["Statements (Stmt)"]
        IRVisitors["IR Visitors/Rewriters"]
        
        IRNode --> IRExpr
        IRNode --> IRStmt
        IRNode --- IRVisitors
    end
```

Sources: [include/taco/ir/ir.h:87-106](), [src/ir/ir.cpp:9-16]()

## IR Class Hierarchy

The IR system is built around a core set of classes that define a tree-based representation of computations:

```mermaid
classDiagram
    IRNode <|-- BaseExprNode
    IRNode <|-- BaseStmtNode
    BaseExprNode <|-- ExprNode
    BaseStmtNode <|-- StmtNode
    
    IRHandle <|-- Expr
    IRHandle <|-- Stmt
    
    class IRNode {
        +accept(IRVisitorStrict)
        +type_info(): IRNodeType
    }
    
    class BaseExprNode {
        +Datatype type
    }
    
    class BaseStmtNode {
    }
    
    class ExprNode~T~ {
        +accept(IRVisitorStrict)
        +type_info(): IRNodeType
    }
    
    class StmtNode~T~ {
        +accept(IRVisitorStrict)
        +type_info(): IRNodeType
    }
    
    class IRHandle {
        +as~T~(): T*
        +accept(IRVisitorStrict)
    }
    
    class Expr {
        +type(): Datatype
    }
    
    class Stmt {
    }
```

Sources: [include/taco/ir/ir.h:87-203]()

### Key Classes

- **IRNode**: The abstract base class for all IR nodes
- **BaseExprNode**: Base class for expression nodes, which have a type
- **BaseStmtNode**: Base class for statement nodes
- **ExprNode<T>**: Template class for specific expression node types
- **StmtNode<T>**: Template class for specific statement node types
- **IRHandle**: Smart pointer for IR nodes with type checking
- **Expr**: Handle for expression nodes
- **Stmt**: Handle for statement nodes

## IR Node Types

TACO's IR system includes a comprehensive set of node types to represent various computations and operations.

### Expression Nodes

Expression nodes represent computations that produce values. They can be categorized into several groups:

```mermaid
graph TD
    Expr["Expr (Expression)"]
    
    subgraph "Literals and Variables"
        Literal["Literal (constants)"]
        Var["Var (variables)"]
    end
    
    subgraph "Arithmetic"
        Neg["Neg (negation)"]
        Sqrt["Sqrt (square root)"]
        Add["Add (addition)"]
        Sub["Sub (subtraction)"]
        Mul["Mul (multiplication)"]
        Div["Div (division)"]
        Rem["Rem (remainder)"]
        Min["Min (minimum)"]
        Max["Max (maximum)"]
    end
    
    subgraph "Logical and Bitwise"
        BitAnd["BitAnd (bitwise and)"]
        BitOr["BitOr (bitwise or)"]
        Eq["Eq (equality)"]
        Neq["Neq (inequality)"]
        Gt["Gt (greater than)"]
        Lt["Lt (less than)"]
        Gte["Gte (greater or equal)"]
        Lte["Lte (less or equal)"]
        And["And (logical and)"]
        Or["Or (logical or)"]
    end
    
    subgraph "Memory and Other"
        Cast["Cast (type casting)"]
        Call["Call (function call)"]
        Load["Load (array access)"]
        Malloc["Malloc (memory allocation)"]
        Sizeof["Sizeof (type size)"]
        GetProperty["GetProperty (tensor property)"]
    end
    
    Expr --> Literal
    Expr --> Var
    Expr --> Neg
    Expr --> Sqrt
    Expr --> Add
    Expr --> Sub
    Expr --> Mul
    Expr --> Div
    Expr --> Rem
    Expr --> Min
    Expr --> Max
    Expr --> BitAnd
    Expr --> BitOr
    Expr --> Eq
    Expr --> Neq
    Expr --> Gt
    Expr --> Lt
    Expr --> Gte
    Expr --> Lte
    Expr --> And
    Expr --> Or
    Expr --> Cast
    Expr --> Call
    Expr --> Load
    Expr --> Malloc
    Expr --> Sizeof
    Expr --> GetProperty
```

Sources: [include/taco/ir/ir.h:204-797](), [src/ir/ir.cpp:12-184](), [src/ir/ir.cpp:274-400]()

#### Common Expression Nodes

- **Literal**: Represents constant values of various types
- **Var**: Represents variables, which can be scalar or tensor
- **Add, Sub, Mul, Div**: Arithmetic operations
- **Eq, Neq, Gt, Lt, Gte, Lte**: Comparison operations
- **And, Or**: Logical operations
- **Load**: Array element access (`arr[loc]`)
- **Call**: Function call
- **GetProperty**: Access to tensor properties

### Statement Nodes

Statement nodes represent operations with side effects. They can be categorized as follows:

```mermaid
graph TD
    Stmt["Stmt (Statement)"]
    
    subgraph "Control Flow"
        IfThenElse["IfThenElse (conditional)"]
        Case["Case (multi-branch)"]
        Switch["Switch (switch statement)"]
        For["For (for loop)"]
        While["While (while loop)"]
    end
    
    subgraph "Variable Management"
        VarDecl["VarDecl (variable declaration)"]
        Assign["Assign (assignment)"]
    end
    
    subgraph "Memory Management"
        Store["Store (array store)"]
        Allocate["Allocate (memory allocation)"]
        Free["Free (memory deallocation)"]
    end
    
    subgraph "Structure"
        Block["Block (statement sequence)"]
        Scope["Scope (variable scope)"]
        Function["Function (function definition)"]
    end
    
    subgraph "Miscellaneous"
        Yield["Yield (result component)"]
        Comment["Comment (code comment)"]
        BlankLine["BlankLine (empty line)"]
        Continue["Continue (loop continue)"]
        Break["Break (loop break)"]
        Print["Print (debug print)"]
        Sort["Sort (sort operation)"]
    end
    
    Stmt --> IfThenElse
    Stmt --> Case
    Stmt --> Switch
    Stmt --> For
    Stmt --> While
    Stmt --> VarDecl
    Stmt --> Assign
    Stmt --> Store
    Stmt --> Allocate
    Stmt --> Free
    Stmt --> Block
    Stmt --> Scope
    Stmt --> Function
    Stmt --> Yield
    Stmt --> Comment
    Stmt --> BlankLine
    Stmt --> Continue
    Stmt --> Break
    Stmt --> Print
    Stmt --> Sort
```

Sources: [include/taco/ir/ir.h:546-767](), [src/ir/ir.cpp:546-852]()

#### Common Statement Nodes

- **Block**: Sequence of statements
- **IfThenElse**: Conditional statement
- **For, While**: Loop constructs
- **VarDecl**: Variable declaration
- **Assign**: Variable assignment
- **Store**: Array element assignment (`arr[loc] = data`)
- **Allocate, Free**: Memory management
- **Function**: Function definition
- **Comment, Print**: Debugging aids

## IR Node Creation

IR nodes are created using static `make` methods defined on each node type. These methods ensure proper initialization of the nodes.

### Example: Creating Expression Nodes

```cpp
// Create a literal with value 42
Expr lit = Literal::make(42);

// Create a variable 'x' of type Int32
Expr x = Var::make("x", Int32);

// Create an addition expression: x + 1
Expr add = Add::make(x, Literal::make(1));

// Create a greater-than comparison: x > 0
Expr gt = Gt::make(x, Literal::make(0));
```

Sources: [include/taco/ir/ir.h:210-217](), [include/taco/ir/ir.h:246-257](), [include/taco/ir/ir.h:297-304](), [include/taco/ir/ir.h:433-443]()

### Example: Creating Statement Nodes

```cpp
// Create a variable declaration: int x = 0
Stmt decl = VarDecl::make(x, Literal::make(0));

// Create an if statement: if (x > 0) { ... }
Stmt ifStmt = IfThenElse::make(gt, thenBlock);

// Create a for loop: for (int i = 0; i < n; i++) { ... }
Expr i = Var::make("i", Int32);
Stmt forLoop = For::make(i, Literal::make(0), n, Literal::make(1), loopBody);
```

Sources: [include/taco/ir/ir.h:677-684](), [include/taco/ir/ir.h:592-596](), [include/taco/ir/ir.h:628-641]()

## IR Manipulation

TACO provides several mechanisms for manipulating IR:

### The Visitor Pattern

TACO uses the visitor pattern to traverse and manipulate IR trees:

```mermaid
classDiagram
    class IRVisitorStrict {
        +visit(Literal*)
        +visit(Var*)
        +visit(Add*)
        +visit(For*)
        ...
    }
    
    class IRVisitor {
        +visit(Literal*)
        +visit(Var*)
        +visit(Add*)
        +visit(For*)
        ...
    }
    
    class IRPrinter {
        -ostream& stream
        -int indent
        +print(Stmt)
        ...
    }
    
    class IRRewriter {
        -Expr expr
        -Stmt stmt
        +rewrite(Expr): Expr
        +rewrite(Stmt): Stmt
        ...
    }
    
    IRVisitorStrict <|-- IRVisitor
    IRVisitor <|-- IRPrinter
    IRVisitorStrict <|-- IRRewriter
```

Sources: [include/taco/ir/ir_visitor.h:55-163](), [include/taco/ir/ir_printer.h:15-116](), [include/taco/ir/ir_rewriter.h:11-74]()

#### Key Visitor Classes

- **IRVisitorStrict**: Interface with visit methods for all node types
- **IRVisitor**: Default implementation that recursively visits child nodes
- **IRPrinter**: Visitor that prints IR to a stream
- **IRRewriter**: Visitor for transforming IR trees

### IR Printing

The `IRPrinter` class allows pretty-printing of IR for debugging purposes. It handles proper indentation, operator precedence, and can optionally colorize the output.

```cpp
// Print a statement to std::cout
IRPrinter printer(std::cout);
printer.print(stmt);
```

Sources: [src/ir/ir_printer.cpp:33-45](), [src/ir/ir_printer.cpp:47-59]()

### IR Rewriting

The `IRRewriter` class allows systematic transformation of IR trees. Subclasses can override the visit methods to implement specific transformations.

```cpp
// Rewrite an expression
IRRewriter rewriter;
Expr rewritten = rewriter.rewrite(expr);

// Rewrite a statement
Stmt rewritten = rewriter.rewrite(stmt);
```

Sources: [src/ir/ir_rewriter.cpp:16-40]()

## Integration in the Compilation Pipeline

In TACO's compilation pipeline, the IR system serves as a bridge between the high-level Index Notation representation and the low-level code generation:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Index as "Index Notation"
    participant Lower as "Lowering Process"
    participant IR as "IR System"
    participant CodeGen as "Code Generation"
    participant Exec as "Execution"
    
    User->>Index: Create tensor expressions
    Index->>Lower: Lower to concrete iteration
    Lower->>IR: Generate IR
    
    Note over IR: Represent computation in<br>target-independent form
    
    IR->>CodeGen: Generate target code
    CodeGen->>Exec: Compile and execute
```

Sources: [include/taco/ir/ir.h:87-106]()

### From Lowering to IR

The [Lowering Process](#4) translates high-level index notation into concrete IR constructs:
- Index variables become `For` loops
- Tensor accesses become `Load` and `Store` operations
- Expressions become IR expression trees

### From IR to Code

The [Code Generation](#6) system translates IR into executable code:
- IR nodes are visited and translated to corresponding code in the target language
- `IRPrinter` subclasses can generate C or CUDA code
- Memory management is handled appropriately for the target platform

## Conclusion

TACO's IR system provides a flexible and powerful intermediate representation for tensor computations. It bridges the gap between high-level tensor algebra expressions and low-level executable code, enabling various optimizations and supporting multiple target platforms.

The visitor-based design allows for easy traversal and manipulation of IR trees, making it straightforward to implement analysis, optimization, and code generation passes.

---

# Page: IR Nodes

# IR Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/ir/ir.h](include/taco/ir/ir.h)
- [include/taco/ir/ir_printer.h](include/taco/ir/ir_printer.h)
- [include/taco/ir/ir_rewriter.h](include/taco/ir/ir_rewriter.h)
- [include/taco/ir/ir_visitor.h](include/taco/ir/ir_visitor.h)
- [src/ir/ir.cpp](src/ir/ir.cpp)
- [src/ir/ir_printer.cpp](src/ir/ir_printer.cpp)
- [src/ir/ir_rewriter.cpp](src/ir/ir_rewriter.cpp)
- [src/ir/ir_visitor.cpp](src/ir/ir_visitor.cpp)

</details>



## Introduction to IR Nodes in TACO

This page documents the Intermediate Representation (IR) node system in TACO. IR nodes form the backbone of TACO's internal representation of tensor algebra computations, serving as a bridge between high-level tensor expressions and low-level executable code. For information about the IR visitors and rewriters that manipulate these nodes, see [IR Visitors and Rewriters](#5.2).

The IR system in TACO is designed to represent a wide range of computations, from simple arithmetic operations to complex control flow and memory management. It provides a language-agnostic representation that can be analyzed, transformed, and optimized before being lowered to target languages like C or CUDA.

Sources: [include/taco/ir/ir.h:86-107]()

## IR Node Hierarchy

TACO's IR node hierarchy follows a well-structured object-oriented design, with a base class and specialized derived classes for different types of nodes.

```mermaid
classDiagram
    class IRNode {
        +virtual ~IRNode()
        +virtual accept(IRVisitorStrict* v)
        +virtual IRNodeType type_info()
        +long ref
    }
    
    class BaseExprNode {
        +Datatype type
    }
    
    class BaseStmtNode {
    }
    
    class ExprNode~T~ {
        +void accept(IRVisitorStrict* v)
        +IRNodeType type_info()
    }
    
    class StmtNode~T~ {
        +void accept(IRVisitorStrict* v)
        +IRNodeType type_info()
    }
    
    class IRHandle {
        +template<typename T> const T* as()
        +void accept(IRVisitorStrict* v)
    }
    
    class Expr {
        +Datatype type()
    }
    
    class Stmt {
    }
    
    IRNode <|-- BaseExprNode
    IRNode <|-- BaseStmtNode
    BaseExprNode <|-- ExprNode
    BaseStmtNode <|-- StmtNode
    IRHandle <|-- Expr
    IRHandle <|-- Stmt

    IRHandle --o IRNode : references
```

Sources: [include/taco/ir/ir.h:87-199]()

### Base Classes

The IR hierarchy begins with the abstract `IRNode` class, which provides:
- Reference counting through `ref` field and the `acquire`/`release` functions
- The visitor pattern interface through the `accept` method
- Type identification through the `type_info` method

From this base class, two main categories emerge:
- `BaseExprNode`: For nodes that represent expressions which compute values and have a `type` field
- `BaseStmtNode`: For nodes that represent statements which have side effects but don't compute values

Template classes `ExprNode<T>` and `StmtNode<T>` use the "curiously recurring template pattern" to avoid code duplication across the many concrete node types.

The client-facing classes `Expr` and `Stmt` are handles that use reference counting to manage the underlying IR nodes, providing a convenient interface for creating and manipulating IR.

Sources: [include/taco/ir/ir.h:87-199](), [src/ir/ir.cpp:12-50]()

## Expression Nodes

Expression nodes in TACO represent operations that compute values. They all inherit from `BaseExprNode` and have a `type` field that indicates the data type of the value they compute.

```mermaid
classDiagram
    class BaseExprNode {
        +Datatype type
    }
    
    class Literal {
        +TypedComponentPtr value
        +static Expr make(T val)
        +static Expr zero(Datatype)
        +template<typename T> T getValue()
    }
    
    class Var {
        +string name
        +bool is_ptr
        +bool is_tensor
        +bool is_parameter
    }
    
    class BinaryOp {
        +Expr a
        +Expr b
    }
    
    class UnaryOp {
        +Expr a
    }
    
    BaseExprNode <|-- Literal
    BaseExprNode <|-- Var
    BaseExprNode <|-- BinaryOp
    BaseExprNode <|-- UnaryOp
    
    BinaryOp <|-- Add
    BinaryOp <|-- Sub
    BinaryOp <|-- Mul
    BinaryOp <|-- Div
    BinaryOp <|-- BitAnd
    BinaryOp <|-- BitOr
    BinaryOp <|-- Eq
    BinaryOp <|-- Neq
    
    UnaryOp <|-- Neg
    UnaryOp <|-- Sqrt
    UnaryOp <|-- Cast
```

Sources: [include/taco/ir/ir.h:205-262](), [include/taco/ir/ir.h:264-275](), [include/taco/ir/ir.h:278-297]()

### Literals and Variables

- `Literal`: Represents constant values of any supported data type (booleans, integers, floating-point, complex). Includes special methods for creating zero values.
- `Var`: Represents a named variable, with flags for pointer, tensor, and parameter status.

Sources: [include/taco/ir/ir.h:206-262](), [include/taco/ir/ir.h:264-275](), [src/ir/ir.cpp:52-261]()

### Arithmetic and Logical Operators

TACO's IR includes a comprehensive set of operators:

| Category | Operators |
|----------|-----------|
| Arithmetic | `Add`, `Sub`, `Mul`, `Div`, `Rem`, `Min`, `Max`, `Neg`, `Sqrt` |
| Bitwise | `BitAnd`, `BitOr` |
| Comparison | `Eq`, `Neq`, `Gt`, `Lt`, `Gte`, `Lte` |
| Logical | `And`, `Or` |
| Type Conversion | `Cast` |
| Generic | `BinOp` (for extensibility) |

Each operator node typically contains references to its operands as `Expr` objects.

Sources: [include/taco/ir/ir.h:278-497](), [src/ir/ir.cpp:260-497]()

### Memory Access and Function Calls

- `Load`: Represents loading a value from an array at a specified location
- `Call`: Represents function calls with a name and a list of arguments
- `GetProperty`: Accesses properties of tensors, such as dimensions, values, or indices

Sources: [include/taco/ir/ir.h:499-529](), [include/taco/ir/ir.h:782-797](), [src/ir/ir.cpp:515-545](), [src/ir/ir.cpp:829-900]()

## Statement Nodes

Statement nodes represent operations with side effects. They inherit from `BaseStmtNode` and don't have a value type.

```mermaid
classDiagram
    class BaseStmtNode {
    }
    
    class Block {
        +vector<Stmt> contents
        +static Stmt make()
        +static Stmt make(vector<Stmt>)
        +static Stmt blanks(vector<Stmt>)
    }
    
    class ControlFlow {
    }
    
    class MemoryOp {
    }
    
    class Assignment {
    }
    
    BaseStmtNode <|-- Block
    BaseStmtNode <|-- ControlFlow
    BaseStmtNode <|-- MemoryOp
    BaseStmtNode <|-- Assignment
    
    ControlFlow <|-- For
    ControlFlow <|-- While
    ControlFlow <|-- IfThenElse
    ControlFlow <|-- Case
    ControlFlow <|-- Switch
    ControlFlow <|-- Continue
    ControlFlow <|-- Break
    
    MemoryOp <|-- Allocate
    MemoryOp <|-- Free
    MemoryOp <|-- Store
    
    Assignment <|-- VarDecl
    Assignment <|-- Assign
```

Sources: [include/taco/ir/ir.h:542-770]()

### Blocks and Scopes

- `Block`: Contains a sequence of statements to be executed in order
- `Scope`: Represents a variable scope, containing a single statement
- `Function`: Top-level function for code generation, with inputs, outputs, and a body

Sources: [include/taco/ir/ir.h:542-570](), [include/taco/ir/ir.h:661-675](), [src/ir/ir.cpp:546-601](), [src/ir/ir.cpp:691-737]()

### Control Flow

TACO's IR supports a variety of control flow constructs:

| Node Type | Description |
|-----------|-------------|
| `IfThenElse` | Conditional execution based on a boolean condition |
| `Case` | Multi-way branching based on multiple conditions |
| `Switch` | Multi-way branching based on a control expression |
| `For` | Loop with initialization, condition, increment, and body |
| `While` | Loop with condition and body |
| `Continue` | Skips to the next iteration of a loop |
| `Break` | Exits from a loop |

The `For` loop node is particularly rich, supporting different loop kinds (Serial, Static, Dynamic, Runtime, Vectorized) and parallelization options.

Sources: [include/taco/ir/ir.h:586-647](), [src/ir/ir.cpp:614-690]()

### Memory Management

Memory management is handled through several node types:

- `Allocate`: Allocates memory for a pointer variable
- `Free`: Frees previously allocated memory
- `Store`: Stores a value to a memory location
- `Malloc`: Expression that returns a pointer to allocated memory
- `Sizeof`: Expression that returns the size of a type

Sources: [include/taco/ir/ir.h:520-539](), [include/taco/ir/ir.h:573-585](), [include/taco/ir/ir.h:710-730](), [src/ir/ir.cpp:530-544](), [src/ir/ir.cpp:604-612](), [src/ir/ir.cpp:773-797]()

### Variable Declaration and Assignment

- `VarDecl`: Declares and initializes a variable
- `Assign`: Assigns a value to an existing variable

Both of these nodes support atomic operations for parallel execution.

Sources: [include/taco/ir/ir.h:677-697](), [src/ir/ir.cpp:739-759]()

### Miscellaneous Statements

- `Yield`: Returns a result component from a function
- `Comment`: Adds a comment in the generated code
- `BlankLine`: Adds a blank line in the generated code
- `Print`: Generates print statements for debugging
- `Sort`: Sorts elements based on provided arguments

Sources: [include/taco/ir/ir.h:699-780](), [src/ir/ir.cpp:761-852]()

## IR Node Lifecycle

IR nodes in TACO follow a specific lifecycle pattern:

```mermaid
flowchart LR
    subgraph "Creation"
        Create["Static make() method"]
        -->|"returns"| Handle["Expr/Stmt handle"]
    end
    
    subgraph "Usage"
        Handle -->|"passed to"| Visitor["IRVisitor"]
        Handle -->|"modified by"| Rewriter["IRRewriter"]
        Handle -->|"printed with"| Printer["IRPrinter"]
    end
    
    subgraph "Destruction"
        Handle -->|"reference count = 0"| Destroy["~IRNode()"]
    end
```

Sources: [include/taco/ir/ir.h:96-105](), [include/taco/ir/ir_visitor.h:55-163](), [include/taco/ir/ir_rewriter.h:10-74](), [include/taco/ir/ir_printer.h:15-116]()

### Creation and Reference Counting

All IR nodes are created using static `make()` methods, which return `Expr` or `Stmt` handles. These handles use reference counting through the `IntrusivePtr` class to manage the lifecycle of the underlying nodes.

When a handle is copied, the reference count of the node is incremented. When a handle goes out of scope, the reference count is decremented, and when it reaches zero, the node is deleted.

Sources: [include/taco/ir/ir.h:87-105](), [include/taco/ir/ir.h:140-157]()

### Node Visitation

The IR uses the visitor pattern to traverse and operate on nodes. There are two visitor base classes:

- `IRVisitorStrict`: Abstract base class requiring implementation of visit methods for all node types
- `IRVisitor`: Concrete class with default implementations that traverse the node structure

Visitors are used for analysis, transformation, and code generation.

Sources: [include/taco/ir/ir_visitor.h:55-163](), [src/ir/ir_visitor.cpp:8-253]()

### Node Printing

The `IRPrinter` class implements the visitor pattern to print the IR in a C-like syntax, which is useful for debugging and visualization. It handles proper indentation, precedence for expressions, and colorization.

Sources: [include/taco/ir/ir_printer.h:15-116](), [src/ir/ir_printer.cpp:15-700]()

## IR in the TACO Compilation Pipeline

The IR nodes fit into TACO's overall compilation pipeline as follows:

```mermaid
flowchart TD
    IndexNotation["Index Notation\n(High-level Tensor Algebra)"]
    -->|"lowering"| IR["IR Nodes\n(Intermediate Representation)"]
    -->|"code generation"| Target["Target Code\n(C/CUDA)"]
    
    subgraph "IR Operations"
        Analysis["Analysis\n(IRVisitor)"]
        Transformation["Transformation\n(IRRewriter)"]
        Printing["Printing\n(IRPrinter)"]
    end
    
    IR --- Analysis
    IR --- Transformation
    IR --- Printing
```

Sources: [src/ir/ir.cpp:1000-1013]()

In this pipeline:
1. High-level tensor algebra expressions in index notation are lowered to IR
2. The IR is analyzed, transformed, and optimized
3. The optimized IR is then used to generate target code (C or CUDA)

The IR layer is critical because it serves as a common representation that can be analyzed and transformed independently of both the high-level tensor algebra and the low-level target code.

## Summary

TACO's IR node system provides a comprehensive intermediate representation for tensor algebra computations. It includes:

- A clear hierarchy with base classes for expressions and statements
- A wide variety of node types for different operations
- Support for the visitor pattern for traversal and transformation
- Reference counting for memory management

This design allows TACO to represent, analyze, and optimize tensor computations efficiently before generating target code.

Sources: [include/taco/ir/ir.h:1-836](), [src/ir/ir.cpp:1-1017]()

---

# Page: IR Visitors and Rewriters

# IR Visitors and Rewriters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/taco/index_notation/index_notation_nodes.h](include/taco/index_notation/index_notation_nodes.h)
- [include/taco/index_notation/index_notation_printer.h](include/taco/index_notation/index_notation_printer.h)
- [include/taco/index_notation/index_notation_rewriter.h](include/taco/index_notation/index_notation_rewriter.h)
- [include/taco/index_notation/index_notation_visitor.h](include/taco/index_notation/index_notation_visitor.h)
- [include/taco/ir/ir.h](include/taco/ir/ir.h)
- [include/taco/ir/ir_printer.h](include/taco/ir/ir_printer.h)
- [include/taco/ir/ir_rewriter.h](include/taco/ir/ir_rewriter.h)
- [include/taco/ir/ir_visitor.h](include/taco/ir/ir_visitor.h)
- [src/index_notation/index_notation_printer.cpp](src/index_notation/index_notation_printer.cpp)
- [src/index_notation/index_notation_rewriter.cpp](src/index_notation/index_notation_rewriter.cpp)
- [src/index_notation/index_notation_visitor.cpp](src/index_notation/index_notation_visitor.cpp)
- [src/ir/ir.cpp](src/ir/ir.cpp)
- [src/ir/ir_printer.cpp](src/ir/ir_printer.cpp)
- [src/ir/ir_rewriter.cpp](src/ir/ir_rewriter.cpp)
- [src/ir/ir_visitor.cpp](src/ir/ir_visitor.cpp)

</details>



This document explains the IR (Intermediate Representation) visitor and rewriter patterns used in TACO. These patterns enable traversing and transforming the IR tree structure and form the foundation for many IR-based optimizations and transformations. For information about the IR nodes themselves, see [IR Nodes](#5.1).

## Overview of the Visitor and Rewriter Patterns

TACO implements the visitor and rewriter patterns to provide a structured way to traverse and manipulate IR trees.

```mermaid
graph TD
    subgraph "Visitor Pattern"
        V["Visit IR Tree"] --> VA["Apply Operations\nWithout Modifying Tree"]
    end
    
    subgraph "Rewriter Pattern"
        R["Visit IR Tree"] --> RA["Create New Tree with\nModified Nodes"]
    end
```

Sources:
- [include/taco/ir/ir_visitor.h:55-107]()
- [include/taco/ir/ir_rewriter.h:10-74]()

### Visitor vs. Rewriter

- **Visitors** traverse IR nodes to extract information without modifying the IR.
- **Rewriters** traverse IR nodes and create a new IR tree with modified nodes.

Both patterns leverage the same traversal mechanism, but while visitors only observe nodes, rewriters return new nodes to replace existing ones.

## IR Visitor Class Hierarchy

The IR visitor classes enable traversal of an IR tree. Each node in the IR accepts a visitor, which calls the appropriate visit method based on the node type.

```mermaid
classDiagram
    class IRNode {
        +accept(IRVisitorStrict*)
    }
    
    class IRVisitorStrict {
        <<interface>>
        +visit(const Literal*)
        +visit(const Var*)
        +visit(const Add*)
        +...other node types...
    }
    
    class IRVisitor {
        +visit(const Literal*)
        +visit(const Var*)
        +visit(const Add*)
        +...other node types...
    }
    
    IRVisitorStrict <|-- IRVisitor
    IRNode --> IRVisitorStrict : accepts
```

Sources:
- [include/taco/ir/ir_visitor.h:55-163]()
- [src/ir/ir_visitor.cpp:8-252]()
- [include/taco/ir/ir.h:87-106]()

### IRVisitorStrict

`IRVisitorStrict` is an abstract base class that defines the interface for visiting every node in the IR. Each type of IR node has a corresponding `visit` method, which is pure virtual in this class.

```cpp
class IRVisitorStrict {
public:
  virtual ~IRVisitorStrict();
  virtual void visit(const Literal*) = 0;
  virtual void visit(const Var*) = 0;
  // ... other node types
};
```

Sources:
- [include/taco/ir/ir_visitor.h:55-107]()

### IRVisitor

`IRVisitor` extends `IRVisitorStrict` and provides default implementations for all visit methods. These implementations typically visit the child nodes of each IR node, enabling a complete traversal of the IR tree.

```cpp
class IRVisitor : public IRVisitorStrict {
public:
  virtual ~IRVisitor();
  using IRVisitorStrict::visit;
  virtual void visit(const Literal* op);
  virtual void visit(const Var* op);
  // ... other node types
};
```

Sources:
- [include/taco/ir/ir_visitor.h:110-163]()
- [src/ir/ir_visitor.cpp:13-252]()

## IR Rewriter Class Hierarchy

The IR rewriter classes enable transformation of an IR tree. Like visitors, rewriters traverse the IR tree, but they also create new IR nodes to replace existing ones.

```mermaid
classDiagram
    class IRVisitorStrict {
        <<interface>>
        +visit(const Literal*)
        +visit(const Var*)
        +visit(const Add*)
        +...other node types...
    }
    
    class IRRewriter {
        +rewrite(Expr) : Expr
        +rewrite(Stmt) : Stmt
        +visit(const Literal*)
        +visit(const Var*)
        +visit(const Add*)
        +...other node types...
        #Expr expr
        #Stmt stmt
    }
    
    IRVisitorStrict <|-- IRRewriter
```

Sources:
- [include/taco/ir/ir_rewriter.h:10-74]()
- [src/ir/ir_rewriter.cpp:12-515]()

### IRRewriter

`IRRewriter` extends `IRVisitorStrict` and provides methods to rewrite IR nodes. It has `rewrite` methods for both `Expr` and `Stmt` nodes and overrides all the `visit` methods from `IRVisitorStrict`.

The rewriter maintains `expr` and `stmt` member variables, which are used to store the result of rewriting operations.

```cpp
class IRRewriter : public IRVisitorStrict {
public:
  virtual ~IRRewriter();
  Expr rewrite(Expr);
  Stmt rewrite(Stmt);
protected:
  // Visit methods store results in these variables
  Expr expr;
  Stmt stmt;
  // ... visit methods for all node types
};
```

Sources:
- [include/taco/ir/ir_rewriter.h:10-74]()
- [src/ir/ir_rewriter.cpp:12-515]()

## How the Visitor Pattern Works in TACO

The visitor pattern in TACO follows a typical implementation: each IR node has an `accept` method that takes a visitor and calls the appropriate `visit` method on it.

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant N as "IR Node"
    participant V as "IR Visitor"
    
    C->>N: node.accept(visitor)
    N->>V: visitor.visit(this)
    Note over V: Process current node
    
    V->>N: For each child node
    N->>N: child.accept(visitor)
    Note over V: Process child nodes recursively
```

Sources:
- [include/taco/ir/ir.h:87-106]()
- [src/ir/ir_visitor.cpp:13-252]()

### Traversal Process

1. The visitor is created and passed to an IR node's `accept` method.
2. The node calls the visitor's `visit` method, passing itself.
3. The visitor processes the node and may recursively visit child nodes.
4. This continues until the entire IR tree has been traversed.

## How the Rewriter Pattern Works in TACO

The rewriter pattern builds on the visitor pattern but adds the ability to create and return new IR nodes.

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant R as "IR Rewriter"
    participant N1 as "Original Node"
    participant N2 as "New Node"
    
    C->>R: rewriter.rewrite(node)
    R->>N1: node.accept(this)
    N1->>R: rewriter.visit(this)
    
    Note over R: Rewrite child nodes recursively
    
    R->>N2: Create new node if needed
    R-->>C: Return new node
```

Sources:
- [src/ir/ir_rewriter.cpp:16-40]()

### Rewriting Process

1. The rewriter is created and its `rewrite` method is called with an IR node.
2. The node's `accept` method is called, which calls the appropriate `visit` method.
3. The visitor processes the node, possibly recursively rewriting child nodes.
4. If changes are needed, a new node is created and stored in the `expr` or `stmt` member.
5. The rewritten node is returned to the caller.

## Index Notation Visitors and Rewriters

In addition to the IR visitors and rewriters, TACO also provides similar patterns for index notation, which is a higher-level representation used for tensor expressions.

```mermaid
classDiagram
    class IndexExprVisitorStrict {
        <<interface>>
        +visit(const IndexExpr&)
        +visit(const AccessNode*)
        +...other expr nodes...
    }
    
    class IndexStmtVisitorStrict {
        <<interface>>
        +visit(const IndexStmt&)
        +visit(const AssignmentNode*)
        +...other stmt nodes...
    }
    
    class IndexNotationVisitorStrict {
        <<interface>>
    }
    
    class IndexNotationVisitor {
        +visit(const AccessNode*)
        +visit(const AssignmentNode*)
        +...other nodes...
    }
    
    IndexExprVisitorStrict <|-- IndexNotationVisitorStrict
    IndexStmtVisitorStrict <|-- IndexNotationVisitorStrict
    IndexNotationVisitorStrict <|-- IndexNotationVisitor
```

Sources:
- [include/taco/index_notation/index_notation_visitor.h:9-230]()
- [src/index_notation/index_notation_visitor.cpp:8-135]()

### Index Notation Visitors

The index notation visitor classes follow the same pattern as the IR visitors, but they operate on the index notation representation.

- `IndexExprVisitorStrict`: Abstract base class for visiting index expressions
- `IndexStmtVisitorStrict`: Abstract base class for visiting index statements
- `IndexNotationVisitorStrict`: Combines the above two interfaces
- `IndexNotationVisitor`: Provides default implementations for all visit methods

Sources:
- [include/taco/index_notation/index_notation_visitor.h:9-134]()
- [src/index_notation/index_notation_visitor.cpp:8-135]()

### Index Notation Rewriters

Similarly, the index notation rewriter classes follow the same pattern as the IR rewriters.

```mermaid
classDiagram
    class IndexExprRewriterStrict {
        <<interface>>
        +rewrite(IndexExpr) : IndexExpr
    }
    
    class IndexStmtRewriterStrict {
        <<interface>>
        +rewrite(IndexStmt) : IndexStmt
    }
    
    class IndexNotationRewriterStrict {
        <<interface>>
    }
    
    class IndexNotationRewriter {
        +visit(const AccessNode*)
        +visit(const AssignmentNode*)
        +...other nodes...
    }
    
    IndexExprRewriterStrict <|-- IndexNotationRewriterStrict
    IndexStmtRewriterStrict <|-- IndexNotationRewriterStrict
    IndexNotationRewriterStrict <|-- IndexNotationRewriter
```

Sources:
- [include/taco/index_notation/index_notation_rewriter.h:9-140]()
- [src/index_notation/index_notation_rewriter.cpp:10-481]()

## Implementing Custom Visitors and Rewriters

To implement a custom visitor or rewriter, you typically extend one of the base classes and override the relevant `visit` methods.

### Custom Visitor Example

```cpp
class MyVisitor : public IRVisitor {
public:
  // Override methods for nodes of interest
  void visit(const Add* op) override {
    // Process an Add node
    // Visit children to continue traversal
    op->a.accept(this);
    op->b.accept(this);
  }
};
```

### Custom Rewriter Example

```cpp
class MyRewriter : public IRRewriter {
public:
  // Override methods for nodes you want to transform
  void visit(const Add* op) override {
    // Rewrite child nodes
    Expr a = rewrite(op->a);
    Expr b = rewrite(op->b);
    
    // Create a new node if needed
    if (a == op->a && b == op->b) {
      expr = op;  // No change needed
    } else {
      expr = Add::make(a, b);  // Create new node
    }
  }
};
```

## The Replace Function for Index Notation

TACO provides utility functions for common rewriting operations on index notation:

```mermaid
graph TD
    ReplaceExpr["replace(IndexExpr, substitutions)"] --> RP["ReplaceRewriter"]
    ReplaceStmt["replace(IndexStmt, substitutions)"] --> RP
    ReplaceIdxVars["replace(Expr/Stmt, idxvar_substitutions)"] --> RIV["ReplaceIndexVars"]
    ReplaceTVars["replace(IndexStmt, tensorvar_substitutions)"] --> RTV["ReplaceTensorVars"]
    
    subgraph "Internal Rewriters"
        RP["ReplaceRewriter"]
        RIV["ReplaceIndexVars"]
        RTV["ReplaceTensorVars"]
    end
```

Sources:
- [src/index_notation/index_notation_rewriter.cpp:271-479]()

The `replace` functions enable replacing expressions, statements, index variables, or tensor variables in index notation. These functions use specialized rewriters internally:

- `ReplaceRewriter`: Replaces expressions or statements based on a map of substitutions
- `ReplaceIndexVars`: Replaces index variables based on a map of substitutions
- `ReplaceTensorVars`: Replaces tensor variables based on a map of substitutions

## IR Printer: A Practical Application of IR Visitors

A practical application of the visitor pattern is the `IRPrinter` class, which visits an IR tree and prints it in a human-readable form.

```mermaid
classDiagram
    class IRVisitorStrict {
        <<interface>>
    }
    
    class IRPrinter {
        +IRPrinter(std::ostream&)
        +print(Stmt)
        -std::ostream& stream
        -int indent
        -bool color
        -bool simplify
    }
    
    IRVisitorStrict <|-- IRPrinter
```

Sources:
- [include/taco/ir/ir_printer.h:15-116]()
- [src/ir/ir_printer.cpp:15-700]()

`IRPrinter` extends `IRVisitorStrict` and implements all visit methods to print each node type. It maintains state such as the output stream, indentation level, and formatting options.

## Summary

The IR Visitors and Rewriters in TACO provide a powerful framework for traversing and transforming IR trees. The visitor pattern enables traversing the tree without modifying it, while the rewriter pattern enables creating a new tree with modifications. These patterns are used extensively throughout TACO for tasks such as optimization, code generation, and analysis.

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen.h](src/codegen/codegen.h)
- [src/codegen/codegen_c.cpp](src/codegen/codegen_c.cpp)
- [src/codegen/codegen_c.h](src/codegen/codegen_c.h)
- [src/codegen/codegen_cuda.cpp](src/codegen/codegen_cuda.cpp)
- [src/codegen/codegen_cuda.h](src/codegen/codegen_cuda.h)
- [src/codegen/module.cpp](src/codegen/module.cpp)
- [src/target.cpp](src/target.cpp)

</details>



This page documents the code generation system in TACO (Tensor Algebra Compiler), which translates the compiler's intermediate representation (IR) into executable code. The code generation is the final stage of the compilation pipeline, following [Lowering Process](#4) and using the [Intermediate Representation](#5) as input.

## Overview

The code generation subsystem takes IR produced by the lowering process and transforms it into executable code for different target architectures. TACO currently supports generating C code for CPU execution and CUDA code for GPU execution.

```mermaid
graph TD
    IR["Intermediate Representation"] --> CodeGen["Code Generation"]
    CodeGen --> COutput["C Code"]
    CodeGen --> CUDAOutput["CUDA Code"]
    COutput --> Compiler["System Compiler"]
    CUDAOutput --> NVCompiler["NVCC Compiler"]
    Compiler --> SharedLib["Shared Library"]
    NVCompiler --> SharedLib
    SharedLib --> Execution["Runtime Execution"]
```

Sources: [src/codegen/module.cpp:111-167](), [src/codegen/codegen.h:12-70]()

## Code Generation Architecture

The code generation system uses a class hierarchy to support multiple target platforms:

```mermaid
classDiagram
    class CodeGen {
        <<abstract>>
        +compile(Stmt stmt, bool isFirst)
        #printType(Datatype type, bool is_ptr)
        #printDecls(...)
        #printPack(...)
        #restrictKeyword()
    }
    
    class CodeGen_C {
        +compile(Stmt stmt, bool isFirst)
        +generateShim(Stmt func, stringstream stream)
        #visit(IR nodes...)
        -restrictKeyword(): "restrict"
    }
    
    class CodeGen_CUDA {
        +compile(Stmt stmt, bool isFirst)
        +generateShim(Stmt func, stringstream stream)
        #visit(IR nodes...)
        -restrictKeyword(): "__restrict__"
        -printDeviceFunctions(Function func)
    }
    
    CodeGen <|-- CodeGen_C
    CodeGen <|-- CodeGen_CUDA
    
    class Module {
        +addFunction(Stmt func)
        +compile(): string
        +compileToSource(string path, string prefix)
        +getFuncPtr(string name): void*
        +callFuncPackedRaw(string name, void** args): int
    }
    
    Module --> CodeGen: uses
```

Sources: [src/codegen/codegen.h:12-70](), [src/codegen/codegen_c.h:14-59](), [src/codegen/codegen_cuda.h:15-91]()

## Main Components

### CodeGen Base Class

The `CodeGen` base class defines the interface for all code generators and provides common utilities:

- Variable name generation and management
- Tensor property access (for unpacking and packing tensor data)
- Memory allocation and deallocation utilities
- Variable declaration printing

This abstract class implements many helper methods shared across backends, and defines an abstract `compile` method that derived classes must implement.

Sources: [src/codegen/codegen.h:12-70](), [src/codegen/codegen.cpp:24-657]()

### CodeGen_C Class

The `CodeGen_C` class generates C code for CPU execution:

- Implements visitor pattern for various IR node types
- Generates appropriate C syntax for loops, conditionals, etc.
- Handles variable declaration and memory management
- Supports OpenMP pragmas for parallelization

The generated C code uses standard C memory management (malloc/free) and can leverage OpenMP for parallelization.

Sources: [src/codegen/codegen_c.h:14-59](), [src/codegen/codegen_c.cpp:265-628]()

### CodeGen_CUDA Class

The `CodeGen_CUDA` class generates CUDA code for GPU execution:

- Builds on the C code generator but adds CUDA-specific features
- Identifies and extracts device functions for kernel launches
- Manages device memory allocation and synchronization
- Handles thread/block/grid coordination

Important components specific to CUDA code generation include:

- `DeviceFunctionCollector`: Finds kernels that should be run on the GPU
- `FindVars`: Identifies variables needed in device functions
- `printDeviceFunc*` methods: Generate kernel launch code and function declarations

Sources: [src/codegen/codegen_cuda.h:15-91](), [src/codegen/codegen_cuda.cpp:167-1021]()

## Code Generation Process

The code generation process follows these steps:

```mermaid
flowchart TD
    IR["IR Input"] --> CompileFn["compile() function"]
    CompileFn --> HeaderGen{"OutputKind?"}
    HeaderGen -->|"HeaderGen"| GenHeader["Generate Header File"]
    HeaderGen -->|"ImplementationGen"| GenImpl["Generate Implementation"]
    GenImpl --> VisitIR["Visit IR Nodes"]
    VisitIR --> |"For GPU code"| FindDevice["Find Device Functions"]
    FindDevice --> GenDeviceFn["Generate Device Functions"]
    GenDeviceFn --> GenHostFn["Generate Host Code"]
    VisitIR --> |"For CPU code"| GenCPUCode["Generate CPU Code"]
    GenHostFn --> OutStr["Output String"]
    GenCPUCode --> OutStr
    GenHeader --> OutStr
```

Sources: [src/codegen/codegen_c.cpp:270-283](), [src/codegen/codegen_cuda.cpp:619-643]()

### Module Compilation

The `Module` class manages the overall compilation process:

1. Collects functions to be compiled
2. Generates source code (C or CUDA)
3. Compiles the source code into a shared library
4. Provides function pointers to call the compiled code

```mermaid
sequenceDiagram
    participant Client
    participant Module
    participant CodeGen
    participant Compiler as "System Compiler/NVCC"
    participant SharedLib as "Shared Library"

    Client->>Module: addFunction(Stmt func)
    Client->>Module: compile()
    Module->>CodeGen: compile(func, isFirst)
    CodeGen-->>Module: sourcecode
    Module->>Module: writeShims()
    Module->>Compiler: System call to compile
    Compiler-->>Module: Compiled shared library
    Module->>SharedLib: dlopen()
    Module-->>Client: Path to shared library
    Client->>Module: getFuncPtr(name)
    Module->>SharedLib: dlsym()
    SharedLib-->>Module: Function pointer
    Module-->>Client: Function pointer
    Client->>Module: callFuncPackedRaw(name, args)
    Module->>SharedLib: Call function
    SharedLib-->>Module: Result
    Module-->>Client: Result
```

Sources: [src/codegen/module.cpp:39-218]()

## Target Architecture Specification

TACO can target different architectures through the `Target` class:

- C99: Default CPU target using standard C99
- CUDA: GPU target using NVIDIA CUDA
  
The target architecture affects which code generator is used and which compiler flags are applied.

Sources: [src/target.cpp:11-81](), [src/codegen/module.cpp:111-167]()

## Variable Management

A crucial part of code generation is managing variables and their declarations. The code generator tracks:

- Input and output tensor variables
- Temporary variables created during computation
- Tensor properties (indices, dimensions, values)

The `FindVars` class is used to collect variables in the IR and assign unique names to them:

```mermaid
classDiagram
    class FindVars {
        +map~Expr, string~ varMap
        +map~Expr, string~ varDecls
        +vector~Expr~ localVars
        +map~tuple~Expr,TensorProperty,int,int~, string~ canonicalPropertyVar
        +map~tuple~Expr,TensorProperty,int,int~, string~ outputProperties
        +vector~Expr~ outputTensors
        +FindVars(vector~Expr~ inputs, vector~Expr~ outputs, CodeGen* codeGen)
    }
```

Sources: [src/codegen/codegen_c.cpp:169-263](), [src/codegen/codegen_cuda.cpp:167-275]()

## CUDA Specific Features

When generating CUDA code, several additional steps are performed:

### Device Function Collection

The `DeviceFunctionCollector` class identifies loops tagged for GPU execution and extracts them as device functions:

```mermaid
classDiagram
    class DeviceFunctionCollector {
        +vector~Stmt~ blockFors
        +vector~Stmt~ threadFors
        +vector~Stmt~ warpFors
        +map~Expr, string~ scopeMap
        +vector~vector~pair~string, Expr~~~ functionParameters
        +vector~pair~string, Expr~~ threadIDVars
        +vector~pair~string, Expr~~ blockIDVars
        +vector~pair~string, Expr~~ warpIDVars
        +vector~Expr~ numThreads
        +vector~Expr~ numWarps
    }
```

The collector identifies:
- Loops marked with `GPUBlock` parallel unit (for CUDA blocks)
- Loops marked with `GPUThread` parallel unit (for CUDA threads)
- Loops marked with `GPUWarp` parallel unit (for CUDA warps)
- Variables needed within each kernel

Sources: [src/codegen/codegen_cuda.cpp:280-420]()

### Kernel Generation

For each identified device function, the code generator produces:

1. A CUDA kernel with appropriate thread/block indexing
2. Host code that launches the kernel
3. Memory management code for device memory

```mermaid
flowchart TD
    DevFn["Device Function Collection"] --> ExtractFn["Extract Parallel Loops"]
    ExtractFn --> GenKernel["Generate Kernel Function"]
    GenKernel --> ThreadIdx["Generate Thread/Block ID Variables"]
    ThreadIdx --> BoundCheck["Generate Bound Checks"]
    BoundCheck --> GenBody["Generate Kernel Body"]
    ExtractFn --> GenLaunch["Generate Kernel Launch"]
    GenLaunch --> MemMgmt["Generate Memory Management"]
    MemMgmt --> SyncCode["Generate Synchronization"]
```

Sources: [src/codegen/codegen_cuda.cpp:647-737](), [src/codegen/codegen_cuda.cpp:561-611]()

## Function Generation

For generating complete functions, the code generator:

1. Creates function declarations (headers)
2. Generates variable declarations
3. Emits the function body by visiting IR nodes
4. Adds cleanup code (e.g., tensor packing)

Sources: [src/codegen/codegen_c.cpp:283-348](), [src/codegen/codegen_cuda.cpp:740-812]()

## Memory Management

The code generator handles allocation and deallocation of memory:

- For CPU targets: `malloc`/`free`
- For GPU targets: `cudaMallocManaged`/`cudaFree`

The `Allocate` node in the IR triggers memory allocation code:

```mermaid
flowchart TD
    Allocate["Allocate IR Node"] --> CheckTarget{"Target?"}
    CheckTarget -->|"CPU"| Malloc["Generate malloc()"]
    CheckTarget -->|"GPU"| CudaMalloc["Generate cudaMallocManaged()"]
    Malloc --> CheckClear{"clear flag?"}
    CudaMalloc --> CheckClear
    CheckClear -->|"true"| InitZero["Initialize with zeros"]
    CheckClear -->|"false"| Skip["Skip initialization"]
```

Sources: [src/codegen/codegen_c.cpp:536-564](), [src/codegen/codegen_cuda.cpp:1023-1146](), [src/codegen/codegen.cpp:116-154]()

## JIT Compilation

The `Module` class provides just-in-time compilation functionality:

1. Generates source files (.c/.cu and .h)
2. Invokes the appropriate compiler (gcc/clang or nvcc)
3. Loads the compiled shared library
4. Provides function pointers to the compiled functions

The compiled functions can then be called directly from C++ or accessed through the TACO API.

Sources: [src/codegen/module.cpp:111-218]()

## Generated Code Structure

The generated code typically includes:

1. Headers with type definitions and utility functions
2. Function declarations
3. Device function declarations (for CUDA)
4. Function implementations that:
   - Unpack tensor properties
   - Execute the computation logic
   - Pack results back into output tensors

Sources: [src/codegen/codegen_c.cpp:27-164](), [src/codegen/codegen_cuda.cpp:30-163]()

## Conclusion

The code generation system in TACO is modular and extensible, supporting different target architectures. It bridges the gap between TACO's IR and executable code, allowing tensor algebra expressions to be efficiently executed on CPUs and GPUs.

For the next steps in the compilation process, including how to use the compiled code, see [Python Bindings](#7).

---

# Page: C Code Generation

# C Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen.h](src/codegen/codegen.h)
- [src/codegen/codegen_c.cpp](src/codegen/codegen_c.cpp)
- [src/codegen/codegen_c.h](src/codegen/codegen_c.h)
- [src/codegen/codegen_cuda.cpp](src/codegen/codegen_cuda.cpp)
- [src/codegen/codegen_cuda.h](src/codegen/codegen_cuda.h)
- [src/codegen/module.cpp](src/codegen/module.cpp)
- [src/target.cpp](src/target.cpp)

</details>



## Purpose and Scope

This document details TACO's C code generation system, which transforms the intermediate representation (IR) into executable C code. The C code generation is the final step in TACO's compilation pipeline before the code is compiled by a system compiler and executed. This document focuses on the standard C code generation for CPU execution; for GPU code generation, see [CUDA Code Generation](#6.2).

## Overview of C Code Generation

The C code generation system translates TACO's IR into standard C99 code that can be compiled and executed on target systems. It handles:

1. Converting IR nodes (loops, conditionals, expressions) to C syntax
2. Managing variable declarations and memory allocation
3. Generating proper tensor access code
4. Optimizing the generated code with pragmas for vectorization and parallelization
5. Producing both headers and implementation files

```mermaid
graph TD
    IR["IR (Intermediate Representation)"] --> CG["C Code Generation"]
    CG --> CS["C Source Code (.c)"]
    CG --> CH["C Header (.h)"]
    CS --> CC["System Compiler"]
    CH --> CC
    CC --> SL["Shared Library (.so)"]
    SL --> EX["Execution"]
    
    subgraph "Code Generation System"
        CG
        CS
        CH
    end
```

Sources: [src/codegen/module.cpp:41-78](), [src/codegen/codegen_c.cpp:264-280]()

## Architecture and Class Hierarchy

The C code generation system is built around a class hierarchy that supports multiple target languages while sharing common functionality:

```mermaid
classDiagram
    class IRPrinter {
        +visit(IR nodes)
        +print(stmt)
        +stream
    }
    
    class CodeGen {
        +compile(stmt, isFirst)
        +printDecls()
        +printPack()
        +printType()
        +OutputKind
    }
    
    class CodeGen_C {
        +compile(stmt, isFirst)
        +generateShim()
        -FindVars
    }
    
    class CodeGen_CUDA {
        +compile(stmt, isFirst)
        +generateShim()
        -FindVars
        -DeviceFunctionCollector
    }
    
    class Module {
        +addFunction(func)
        +compile()
        +compileToSource()
        +getFuncPtr()
    }
    
    IRPrinter <|-- CodeGen
    CodeGen <|-- CodeGen_C
    CodeGen <|-- CodeGen_CUDA
    CodeGen .. Module : uses
```

Sources: [src/codegen/codegen.h:12-70](), [src/codegen/codegen_c.h:14-59](), [src/codegen/codegen_cuda.h:15-91](), [src/codegen/module.cpp:21-32]()

## Main Components

### CodeGen Base Class

The `CodeGen` base class (defined in `codegen.h`) provides common functionality for code generation across different targets:

- Abstract method `compile()` for generating code from IR statements
- Helper methods for printing types, allocations, and tensor properties
- Methods for variable management and unique name generation
- Support for coroutines through yield statements
- Utility methods for printing variable declarations and tensor packing

Sources: [src/codegen/codegen.h:12-70](), [src/codegen/codegen.cpp:25-32](), [src/codegen/codegen.cpp:155-194]()

### CodeGen_C Implementation

`CodeGen_C` extends the base `CodeGen` class with C-specific implementations:

- Generates C code for all IR node types by overriding `visit()` methods
- Handles C-specific constructs like pragmas for vectorization
- Provides different output modes for header vs. implementation generation
- Includes the internal `FindVars` class to collect and manage variables
- Generates appropriate C declarations and memory management code

Sources: [src/codegen/codegen_c.h:14-59](), [src/codegen/codegen_c.cpp:167-263]()

### Module Class

The `Module` class manages the compilation and execution of generated code:

- Holds generated code in memory before writing to files
- Provides methods to compile to source or libraries
- Handles dynamic loading of compiled code
- Manages temporary file generation and cleanup
- Supports executing functions from compiled code

Sources: [src/codegen/module.cpp:21-218]()

## Code Generation Process

The code generation process involves several key steps:

```mermaid
sequenceDiagram
    participant IR as "IR Statement"
    participant CG as "CodeGen_C"
    participant FV as "FindVars"
    participant SC as "System Compiler"
    participant Exe as "Execution"
    
    IR->>CG: compile(stmt)
    CG->>FV: collect variables
    FV-->>CG: varMap, varDecls
    CG->>CG: print headers
    
    loop for each IR node
        CG->>CG: visit(node)
        CG->>CG: print C code
    end
    
    CG-->>SC: C source & header
    SC->>SC: compile
    SC-->>Exe: shared library
```

Sources: [src/codegen/codegen_c.cpp:270-281](), [src/codegen/codegen_c.cpp:283-347]()

### Variable Collection and Management

Before generating the actual code, the system collects and categorizes variables:

1. `FindVars` traverses the IR to identify input, output, and local variables
2. Variables for tensor properties are extracted and given unique names
3. Variables are mapped to their generated names to be used in code generation
4. Output tensor properties are tracked for later packing

Sources: [src/codegen/codegen_c.cpp:167-263](), [src/codegen/codegen.cpp:167-186]()

### C Code Generation

The core code generation happens through a visitor pattern implementation:

1. `CodeGen_C::compile()` starts the process
2. Each IR node is visited via its corresponding `visit()` method
3. The visitor emits C code for each node to the output stream
4. Special constructs like loops get appropriate C syntax and pragmas

For example, here's how different loop types are handled:

```mermaid
graph TD
    Loop["For Loop"] --> CheckKind["Check Loop Kind"]
    CheckKind -->|"Vectorized"| VecP["Add Vectorization Pragma"]
    CheckKind -->|"Static/Dynamic"| ParP["Add OpenMP Parallel Pragma"]
    CheckKind -->|"Unroll Factor > 0"| UnrP["Add Unroll Pragma"]
    CheckKind -->|"Serial"| NoP["No Pragma"]
    
    VecP --> PrintLoop["Print For Loop Structure"]
    ParP --> PrintLoop
    UnrP --> PrintLoop
    NoP --> PrintLoop
```

Sources: [src/codegen/codegen_c.cpp:428-482](), [src/codegen/codegen.cpp:382-391]()

### Function Generation

Function generation involves:

1. Printing the function signature with appropriate types
2. Generating variable declarations from collected variables
3. Emitting the function body by traversing IR nodes
4. Adding tensor repacking code if needed
5. Adding return statement

Sources: [src/codegen/codegen_c.cpp:283-347](), [src/codegen/codegen.cpp:516-584]()

## Generated Code Structure

The generated C code follows a consistent structure:

### Headers

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
// Other standard headers
// TACO tensor_t structure definition
// Utility functions (min, max, binary search)
```

Sources: [src/codegen/codegen_c.cpp:27-164]()

### Function Signature

```c
int function_name(taco_tensor_t *output_tensors, taco_tensor_t *input_tensors, scalar_params...);
```

Sources: [src/codegen/codegen.cpp:516-584]()

### Variable Declarations

```c
// Tensor property unpacking
int dimensions = input_tensor->dimensions[0];
int* indices = (int*)(input_tensor->indices[mode][level]);
// Local variable declarations
int i, j, k;
```

Sources: [src/codegen/codegen.cpp:317-382]()

### Computation Code

```c
// Loop structures with optimization pragmas
#pragma omp parallel for
for(int i = 0; i < n; i++) {
    // Computation
}

// Memory allocation
result_values = (double*)malloc(sizeof(double) * num_elements);

// Tensor access and computation
```

Sources: [src/codegen/codegen_c.cpp:428-482](), [src/codegen/codegen_c.cpp:536-564]()

### Tensor Repacking

```c
// Save computed indices and values back to output tensor
output_tensor->indices[0][0] = pos_array;
output_tensor->vals = (uint8_t*)vals_array;
output_tensor->vals_size = vals_size;
```

Sources: [src/codegen/codegen.cpp:386-428]()

## Special Features

### Vectorization and Parallelization Support

The C code generator can emit optimization pragmas for loops:

| Loop Kind      | Generated Pragma                                 |
|----------------|--------------------------------------------------|
| Vectorized     | `#pragma clang loop interleave(enable) vectorize(enable)` |
| Static         | `#pragma omp parallel for schedule(static, 1)`   |
| Dynamic        | `#pragma omp parallel for schedule(dynamic, 1)`  |
| Unroll Factor N| `#pragma unroll N`                               |

Sources: [src/codegen/codegen_c.cpp:382-413](), [src/codegen/codegen_c.cpp:428-482]()

### Coroutine Support via Yield

The code generator supports coroutines through yield statements:

1. A context structure is generated to store local state
2. Yield points are marked with labels
3. Upon yield, the state is saved and execution can be resumed later

Sources: [src/codegen/codegen.cpp:155-194](), [src/codegen/codegen.cpp:592-656](), [src/codegen/codegen_c.cpp:364-366]()

### Tensor Property Access

The system provides efficient access to tensor properties:

1. Properties like dimensions, indices, and values are unpacked at the beginning
2. Local variables are used for faster access during computation
3. Modified properties are packed back to output tensors at the end

Sources: [src/codegen/codegen.cpp:197-230](), [src/codegen/codegen.cpp:231-262](), [src/codegen/codegen.cpp:276-309]()

## Integration with Compilation Pipeline

The generated C code is integrated into the execution pipeline through the `Module` class:

```mermaid
graph TD
    IR["IR Statement"] --> CodeGen["CodeGen_C"]
    CodeGen --> SrcCode["C Source Code"]
    CodeGen --> Header["C Header"]
    
    SrcCode --> Module["Module"]
    Header --> Module
    
    Module --> CompileCmd["System Compiler Command"]
    CompileCmd --> SharedLib["Shared Library (.so)"]
    SharedLib --> DynLoad["Dynamic Loading (dlopen)"]
    DynLoad --> FuncPtr["Function Pointer (dlsym)"]
    FuncPtr --> Execute["Execute Function"]
```

Sources: [src/codegen/module.cpp:110-167](), [src/codegen/module.cpp:168-180](), [src/codegen/module.cpp:182-218]()

### Compilation Process

1. `Module::compileToSource()` writes the generated code to C source and header files
2. `Module::compile()` invokes the system compiler to build a shared library
3. The shared library is loaded using `dlopen()`
4. Function pointers are obtained with `dlsym()`
5. Functions are called via these pointers

The build command is customized based on environment variables:

```
CC TACO_CFLAGS -O3 -ffast-math -std=c99 -shared -fPIC code.c -o code.so -lm
```

Sources: [src/codegen/module.cpp:110-167]()

### Shim Generation

For easier interoperability, the system generates shim functions that handle parameter packing/unpacking:

```c
int _shim_function_name(void** parameterPack) {
  return function_name(
    (taco_tensor_t*)(parameterPack[0]),
    (taco_tensor_t*)(parameterPack[1]),
    ...
  );
}
```

Sources: [src/codegen/codegen_c.cpp:591-628]()

## Target Support

The code generation system supports different target architectures through the `Target` class:

| Architecture | Operating System | Compiler           |
|--------------|------------------|-------------------|
| C99          | Linux            | gcc               |
| C99          | macOS            | clang             |
| C99          | Windows          | cl.exe            |

The target affects compiler flags and certain language features but not the general structure of the generated code.

Sources: [src/target.cpp:11-80]()

---

# Page: CUDA Code Generation

# CUDA Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen.h](src/codegen/codegen.h)
- [src/codegen/codegen_c.cpp](src/codegen/codegen_c.cpp)
- [src/codegen/codegen_c.h](src/codegen/codegen_c.h)
- [src/codegen/codegen_cuda.cpp](src/codegen/codegen_cuda.cpp)
- [src/codegen/codegen_cuda.h](src/codegen/codegen_cuda.h)
- [src/codegen/module.cpp](src/codegen/module.cpp)

</details>



## Purpose and Scope

This document describes the CUDA code generation subsystem in TACO (Tensor Algebra Compiler), which enables tensor computations to be executed on NVIDIA GPUs. The CUDA code generator translates TACO's intermediate representation (IR) into CUDA C++ code with appropriate kernel launches and memory management. For information about the intermediate representation itself, see [Intermediate Representation](#5) and for general C code generation, see [C Code Generation](#6.1).

## Architecture Overview

The CUDA code generation system extends TACO's base code generation infrastructure to support GPU execution. It introduces specialized handling for GPU parallelism constructs, device memory management, and kernel launch coordination.

```mermaid
classDiagram
    class CodeGen {
        +compile(stmt, isFirst)
        #printType()
        #printAlloc()
        #printFree()
        #resetUniqueNameCounters()
        #genUniqueName()
    }
    
    class CodeGen_C {
        +compile(stmt, isFirst)
        +generateShim()
        #visit(Function*)
        #visit(Var*)
        #visit(For*)
        #restrictKeyword()
    }
    
    class CodeGen_CUDA {
        +compile(stmt, isFirst)
        +generateShim()
        #printDeviceFunctions()
        #printDeviceFuncCall()
        #printThreadIDVariable()
        #printBlockIDVariable()
        #printWarpIDVariable()
        #simplifyFunctionBodies()
        #visit(Function*)
        #visit(Var*)
        #visit(For*)
        #restrictKeyword()
    }
    
    class FindVars {
        +varMap
        +varDecls
        +localVars
        +canonicalPropertyVar
        +outputProperties
        +outputTensors
    }
    
    class DeviceFunctionCollector {
        +blockFors
        +threadFors
        +warpFors
        +functionParameters
        +blockIDVars
        +threadIDVars
        +warpIDVars
        +numThreads
        +numWarps
    }
    
    CodeGen <|-- CodeGen_C
    CodeGen <|-- CodeGen_CUDA
    CodeGen_CUDA *-- FindVars
    CodeGen_CUDA *-- DeviceFunctionCollector
```

Sources: [src/codegen/codegen.h:12-70](), [src/codegen/codegen_c.h:14-59](), [src/codegen/codegen_cuda.h:15-91]()

## CUDA Code Generation Process

The CUDA code generation process involves several key steps to transform TACO's IR into executable CUDA code:

```mermaid
flowchart TD
    IR[IR Statement] --> Simplify["Simplify Function Bodies"]
    Simplify --> Collect["Collect Device Functions"]
    Collect --> GenDevice["Generate Device Kernels"]
    GenDevice --> GenHost["Generate Host Code"]
    GenHost --> CompileLink["Compile and Link"]
    
    subgraph "Device Function Collection"
        Collect --> BlockFor["Identify GPUBlock Fors"]
        BlockFor --> ThreadFor["Identify GPUThread Fors"]
        ThreadFor --> WarpFor["Identify GPUWarp Fors"]
        WarpFor --> Params["Collect Function Parameters"]
    end
    
    subgraph "Kernel Generation"
        GenDevice --> KernelDecl["Generate Kernel Declaration"]
        KernelDecl --> IDVars["Generate ID Variables"]
        IDVars --> ThreadCheck["Generate Thread Bound Check"]
        ThreadCheck --> KernelBody["Generate Kernel Body"]
    end
    
    subgraph "Host Code Generation"
        GenHost --> DeviceCall["Generate Kernel Launch"]
        DeviceCall --> Sync["Add Synchronization"]
    end
```

Sources: [src/codegen/codegen_cuda.cpp:619-644](), [src/codegen/codegen_cuda.cpp:645-738](), [src/codegen/codegen_cuda.cpp:739-812]()

### Device Function Collection

The first step in CUDA code generation is identifying portions of the code that should be executed on the GPU. The `DeviceFunctionCollector` class traverses the IR looking for `For` loops annotated with GPU parallel units:

1. **GPUBlock**: Outermost parallel unit mapping to CUDA blocks
2. **GPUWarp**: (Optional) Middle-level parallel unit mapping to CUDA warps
3. **GPUThread**: Innermost parallel unit mapping to CUDA threads

For each GPU-parallel region, the collector also identifies variables that need to be passed as parameters to the kernel function.

Sources: [src/codegen/codegen_cuda.cpp:280-418](), [src/codegen/codegen_cuda.cpp:645-664]()

### Kernel Generation

For each identified GPU-parallel region, a CUDA kernel function is generated. The kernel generation process includes:

1. **Function Header Generation**: Creating the appropriate `__global__` function declaration with parameters
2. **ID Variable Handling**: Translating loop variables to appropriate CUDA thread/block indices
3. **Thread Bound Checks**: Adding bounds checking for thread indices
4. **Body Generation**: Generating the kernel body code

```mermaid
flowchart TB
    subgraph "CUDA Kernel Structure"
        Header["__global__ void kernelName(parameters...)"]
        BlockID["int blockVar = blockIdx.x * increment + start;"]
        ThreadID["int threadVar = threadIdx.x * increment + start;"]
        OptWarpID["int warpVar = (threadIdx.x / warpSize) * increment + start;"]
        BoundCheck["if (threadIdx.x >= blockSize) return;"]
        Body["Kernel body..."]
    end
    
    Header --> BlockID
    BlockID --> ThreadID
    ThreadID --> OptWarpID
    OptWarpID --> BoundCheck
    BoundCheck --> Body
```

Sources: [src/codegen/codegen_cuda.cpp:440-468](), [src/codegen/codegen_cuda.cpp:470-496](), [src/codegen/codegen_cuda.cpp:498-523](), [src/codegen/codegen_cuda.cpp:525-546](), [src/codegen/codegen_cuda.cpp:548-559](), [src/codegen/codegen_cuda.cpp:645-738]()

### Kernel Launch Generation

For GPU-parallel regions, the code generator replaces the original loops with CUDA kernel launches. The kernel launch includes:

1. **Grid and Block Size Calculation**: Determining appropriate execution configuration
2. **Parameter Passing**: Passing all required variables to the kernel
3. **Synchronization**: Adding appropriate device synchronization

```cpp
kernelName<<<gridSize, blockSize>>>(param1, param2, ...);
cudaDeviceSynchronize();
```

Sources: [src/codegen/codegen_cuda.cpp:561-611](), [src/codegen/codegen_cuda.cpp:894-900]()

## CUDA Parallelization Model

TACO maps its parallel execution model to CUDA's hierarchical threading model:

```mermaid
flowchart TB
    subgraph "TACO Parallel Units"
        GPUBlock["ParallelUnit::GPUBlock"]
        GPUWarp["ParallelUnit::GPUWarp"]
        GPUThread["ParallelUnit::GPUThread"]
        GPUWarpRed["ParallelUnit::GPUWarpReduction"]
        GPUBlockRed["ParallelUnit::GPUBlockReduction"]
    end
    
    subgraph "CUDA Parallel Units"
        CUDABlock["CUDA Blocks (blockIdx.x)"]
        CUDAWarp["CUDA Warps (threadIdx.x / warpSize)"]
        CUDAThread["CUDA Threads (threadIdx.x)"]
        CUDASyncWarp["__syncwarp()"]
        CUDASyncThreads["__syncthreads()"]
    end
    
    GPUBlock --> CUDABlock
    GPUWarp --> CUDAWarp
    GPUThread --> CUDAThread
    GPUWarpRed --> CUDASyncWarp
    GPUBlockRed --> CUDASyncThreads
```

Sources: [src/codegen/codegen_cuda.cpp:861-966]()

### Block-Thread Mapping

TACO maps its parallel units to CUDA's execution hierarchy as follows:

| TACO Parallel Unit | CUDA Construct | Description |
|--------------------|----------------|-------------|
| `GPUBlock` | `blockIdx.x` | Outermost parallel level, maps to CUDA blocks |
| `GPUWarp` | `threadIdx.x / warpSize` | Optional middle level, maps to CUDA warps |
| `GPUThread` | `threadIdx.x` | Innermost parallel level, maps to CUDA threads |
| `GPUWarpReduction` | With `__syncwarp()` | Reduction operations at warp level |
| `GPUBlockReduction` | With `__syncthreads()` | Reduction operations at block level |

Sources: [src/codegen/codegen_cuda.cpp:874-890](), [src/codegen/codegen_cuda.cpp:470-523]()

### Loop to Kernel Transformation

When the code generator encounters a loop with a GPU parallel unit annotation, it transforms the loop into either:

1. A kernel definition (for device code generation)
2. A kernel launch (for host code generation)

This transformation replaces the traditional loop iteration with parallel execution across GPU blocks and threads.

Sources: [src/codegen/codegen_cuda.cpp:861-966]()

## Memory Management

The CUDA code generator implements GPU memory management with the following strategies:

```mermaid
flowchart TB
    subgraph "Memory Allocation Strategies"
        direction TB
        Host["Host Variables"]
        Global["Global Device Memory<br>(cudaMallocManaged)"]
        Shared["Shared Memory<br>(__shared__)"]
        Thread["Thread-Local Variables"]
    end
    
    subgraph "Memory Allocation Context"
        HostFunc["Host Function"]
        DeviceFunc["Device Function"]
        ThreadBlock["Thread Block"]
        Thread["Thread"]
    end
    
    Host --- HostFunc
    Global --- HostFunc
    Global --- DeviceFunc
    Shared --- ThreadBlock
    Thread --- Thread
```

Sources: [src/codegen/codegen_cuda.cpp:1023-1138]()

### Unified Memory

For host-allocated memory that needs to be accessible on the device, TACO uses CUDA Unified Memory via `cudaMallocManaged`:

```cpp
gpuErrchk(cudaMallocManaged((void**) &pointer, sizeof(type) * size));
```

This allows seamless access to the same memory from both host and device code.

Sources: [src/codegen/codegen_cuda.cpp:1083-1099]()

### Shared Memory

For variables that need to be shared among threads in a block, TACO uses CUDA shared memory:

```cpp
__shared__ type variable[size];
```

For variables that need to be shared and accessed per warp, TACO generates more complex code:

```cpp
__shared__ type variable_ALL[size * numWarps];
type* variable = variable_ALL + warpId * warpSize;
```

Sources: [src/codegen/codegen_cuda.cpp:1036-1068]()

### Thread-Local Memory

For variables local to a thread, TACO uses standard variable declarations:

```cpp
type variable[size];
```

Sources: [src/codegen/codegen_cuda.cpp:1027-1035]()

## Error Handling and Utility Functions

TACO provides CUDA-specific error handling and utility functions to support GPU execution.

### Error Checking Macro

A CUDA error checking macro is included in the generated code:

```cpp
#define gpuErrchk(ans) { gpuAssert((ans), __FILE__, __LINE__); }
inline void gpuAssert(cudaError_t code, const char *file, int line, bool abort=true) {
  if (code != cudaSuccess) {
    fprintf(stderr,"GPUassert: %s %s %d\n", cudaGetErrorString(code), file, line);
    if (abort) exit(code);
  }
}
```

Sources: [src/codegen/codegen_cuda.cpp:58-67]()

### Utility Functions

TACO provides utility functions for common CUDA operations:

1. Binary search functions for sparse tensor traversal
2. Atomic operations optimized for warp-level execution

Sources: [src/codegen/codegen_cuda.cpp:68-159]()

## Integration with Module System

The CUDA code generation system integrates with TACO's module system to compile and execute the generated code.

```mermaid
flowchart TD
    IRStmt["IR Statement"] --> Module["Module.addFunction()"]
    Module --> Compile["Module.compile()"]
    Compile --> CompileToSource["Module.compileToSource()"]
    CompileToSource --> CodegenCUDA["CodeGen_CUDA.compile()"]
    CompileToSource --> WriteSource["Write .cu and .h files"]
    WriteSource --> SystemCompile["nvcc compilation"]
    SystemCompile --> LoadLib["Load shared library"]
    LoadLib --> GetFuncPtr["Get function pointer"]
    GetFuncPtr --> Execute["Execute function"]
```

Sources: [src/codegen/module.cpp:111-167](), [src/codegen/module.cpp:43-78](), [src/codegen/module.cpp:119-125]()

### Compilation Process

The module system handles the complete compilation process:

1. Generate CUDA source code using `CodeGen_CUDA`
2. Write the source to temporary files
3. Compile using NVCC (the NVIDIA CUDA Compiler)
4. Load the resulting shared library
5. Obtain function pointers for execution

The compilation command includes NVCC-specific flags set via environment variables:

```cpp
cc = util::getFromEnv("TACO_NVCC", "nvcc");
cflags = util::getFromEnv("TACO_NVCCFLAGS", get_default_CUDA_compiler_flags());
```

Sources: [src/codegen/module.cpp:119-141](), [src/codegen/module.cpp:144-157]()

## CUDA-Specific Data Types

The CUDA code generator supports CUDA-specific data types, particularly for complex numbers using the Thrust library:

```cpp
if (type.isComplex()) {
  if (type.getKind() == Complex64) {
    return "thrust::complex<float>";
  } else if (type.getKind() == Complex128) {
    return "thrust::complex<double>";
  }
}
```

Sources: [src/codegen/codegen.cpp:82-101]()

## Advanced CUDA Features

The CUDA code generator supports several advanced CUDA features:

### Warp-Level Primitives

For warp-level operations, TACO uses CUDA's warp primitives like `__shfl_sync` and `__ballot_sync`:

```cpp
__device__ inline void atomicAddWarp(T *array, int index, T val) {
  int leader_index = __shfl_sync(-1, index, 0);
  int mask = __ballot_sync(-1, leader_index == index);
  // Implementation...
}
```

Sources: [src/codegen/codegen_cuda.cpp:142-159]()

### Atomic Operations

TACO supports atomic operations for parallel reductions:

```cpp
template<typename T>
__device__ inline void atomicAddWarp(T *array, int index, T val) {
  // Implementation that optimizes atomic operations within a warp
}
```

Sources: [src/codegen/codegen_cuda.cpp:142-159]()

---

# Page: Target Architecture Specification

# Target Architecture Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/target.cpp](src/target.cpp)

</details>



## Purpose and Scope

This page documents TACO's target architecture specification system, which enables the compiler to generate code for different computing architectures and operating systems. This subsystem bridges the gap between TACO's intermediate representation and the specific code generation requirements of various target platforms.

For details about actual code generation implementations, see [C Code Generation](#6.1) and [CUDA Code Generation](#6.2).

## Target Class Overview

TACO's target specification is primarily handled through the `Target` class, which encapsulates the architecture and operating system information required for code generation.

```mermaid
classDiagram
    class Target {
        +Arch arch
        +OS os
        +Target(string targetString)
        +validateTargetString(string)
    }
    
    class "Arch (enum)" {
        C99
        X86
    }
    
    class "OS (enum)" {
        OSUnknown
        Linux
        MacOS
        Windows
    }
    
    Target --> "Arch (enum)" : contains
    Target --> "OS (enum)" : contains
```

**Target Composition Diagram**

Sources: [src/target.cpp:11-18]()

The `Target` class is a simple structure that contains two primary components:
- `Arch`: An enumeration representing the target architecture (C99, X86)
- `OS`: An enumeration representing the target operating system (Linux, MacOS, Windows, or OSUnknown)

## Target String Format

Target strings in TACO use a hyphen-separated format to specify architecture and operating system. The general format is:

```
arch-os
```

For example:
- `c99-linux`: C99 architecture on Linux OS
- `x86-windows`: X86 architecture on Windows OS

### Target String Parsing

The target string parsing process is handled by the `parseTargetString` function, which extracts the architecture and OS components and validates them against known options.

```mermaid
flowchart TD
    A["Target String Input"] --> B["Split by '-' delimiter"]
    B --> C["Extract Architecture Token"]
    C --> D{"Valid Architecture?"}
    D -->|Yes| E["Set Target.arch"]
    D -->|No| F["Return False"]
    E --> G["Extract OS Token"]
    G --> H{"Valid OS?"}
    H -->|Yes| I["Set Target.os"]
    H -->|No| J["Return False"]
    I --> K["Return True"]
```

**Target String Parsing Process**

Sources: [src/target.cpp:20-47](), [src/target.cpp:57-76]()

## Supported Target Architectures and Operating Systems

TACO currently supports the following architectures and operating systems:

| Architecture | Description |
|--------------|-------------|
| C99          | Standard C99 code generation |
| X86          | x86 architecture-specific code |

| Operating System | Description |
|------------------|-------------|
| OSUnknown        | Generic OS target |
| Linux            | Linux operating system |
| MacOS            | macOS operating system |
| Windows          | Windows operating system |

Sources: [src/target.cpp:11-18]()

## Target-Code Generation Relationship

The target specification influences how TACO generates code, directing the code generation subsystem to produce appropriately formatted and optimized code for the specified platform.

```mermaid
graph TD
    subgraph "Target Specification"
        Target["Target Class"]
        TargetArch["Architecture (C99, X86)"]
        TargetOS["OS (Linux, MacOS, Windows)"]
    end

    subgraph "Code Generation"
        CodeGen["CodeGen Base Class"]
        CCodeGen["CodeGen_C"]
        CUDACodeGen["CodeGen_CUDA"]
        Module["Module"]
    end

    Target --> TargetArch
    Target --> TargetOS
    
    TargetArch --> CodeGen
    TargetOS --> CodeGen
    
    CodeGen --> CCodeGen
    CodeGen --> CUDACodeGen
    
    CCodeGen --> Module
    CUDACodeGen --> Module
    
    Module --> CompiledCode["Compiled Executable Code"]
```

**Target-Based Code Generation Flow**

Sources: [src/target.cpp]()

## Default Target Selection

TACO provides a function `getTargetFromEnvironment()` that returns a default target based on the current environment. Currently, this function returns a target with C99 architecture and MacOS operating system.

```cpp
Target getTargetFromEnvironment() {
  return Target(Target::Arch::C99, Target::OS::MacOS);
}
```

Sources: [src/target.cpp:78-80]()

## Target Validation

The `validateTargetString` function is used to check if a target string is valid without actually creating a Target object. This is useful for validating user input before attempting to create a target.

The validation process:
1. Searches for a valid architecture substring
2. Searches for a valid OS substring after the architecture
3. Returns true only if both components are found

Sources: [src/target.cpp:57-76]()

## Target Usage in the Compilation Pipeline

The Target specification fits into TACO's broader compilation pipeline as follows:

```mermaid
graph LR
    IndexExpr["Index Expressions"] --> Lowering["Lowering Process"]
    Lowering --> IR["IR Generation"]
    IR --> TargetSpec["Target Specification"]
    TargetSpec --> CodeGen["Code Generation"]
    CodeGen --> Execution["Compiled Execution"]
    
    subgraph "Target Components"
        TargetArch["Architecture (C99, X86)"]
        TargetOS["OS (Linux, MacOS, Windows)"]
        TargetArch --> TargetSpec
        TargetOS --> TargetSpec
    end
```

**Target in Compilation Pipeline**

Sources: [src/target.cpp]()

## Future Expansion

The current target architecture specification in TACO is relatively simple, providing basic support for C99 and X86 architectures across three major operating systems. The design, however, is modular and allows for straightforward expansion to support additional architectures and operating systems in the future.

To add new targets, the architecture and OS maps would need to be updated with the new options, and the corresponding code generation facilities would need to be implemented.

Sources: [src/target.cpp:11-18]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_bindings/CMakeLists.txt](python_bindings/CMakeLists.txt)
- [python_bindings/pytaco/pytensor/taco_tensor.py](python_bindings/pytaco/pytensor/taco_tensor.py)
- [python_bindings/src/pyDatatypes.cpp](python_bindings/src/pyDatatypes.cpp)
- [python_bindings/src/pyFormat.cpp](python_bindings/src/pyFormat.cpp)
- [python_bindings/src/pyIndexNotation.cpp](python_bindings/src/pyIndexNotation.cpp)
- [python_bindings/src/pyTensor.cpp](python_bindings/src/pyTensor.cpp)
- [python_bindings/src/pytaco.cpp](python_bindings/src/pytaco.cpp)
- [python_bindings/unit_tests.py](python_bindings/unit_tests.py)

</details>



This document describes the Python interface to TACO (Tensor Algebra Compiler), providing access to TACO's tensor algebra capabilities through a package called `pytaco`. The Python bindings allow users to define, manipulate, and compute tensor expressions using TACO's efficient sparse tensor algebra compilation system from Python.

## Architecture Overview

The pytaco module bridges the Python language with TACO's C++ core. This bridge is implemented using pybind11, which generates Python bindings for C++ code.

### Diagram: Python Bindings Architecture

```mermaid
graph TD
    subgraph "Python Layer"
        PT["Python User Code"] --> TensorClass["tensor class<br>(taco_tensor.py)"]
        TensorClass --> IndexNotation["Index Expression API"]
        IndexNotation --> CorePython["pytaco.core (core_modules)"]
    end
    
    subgraph "C++ Binding Layer"
        CorePython --> PyTensor["pyTensor.cpp<br>Tensor bindings"]
        CorePython --> PyFormat["pyFormat.cpp<br>Format bindings"]
        CorePython --> PyDataTypes["pyDatatypes.cpp<br>DataType bindings"]
        CorePython --> PyIndexNotation["pyIndexNotation.cpp<br>Index Notation bindings"]
    end
    
    subgraph "TACO Core C++"
        PyTensor --> TacoTensor["TACO Tensor<T>"]
        PyFormat --> TacoFormat["TACO Format"]
        PyDataTypes --> TacoDatatype["TACO Datatype"]
        PyIndexNotation --> TacoIndexNotation["TACO Index Notation"]
    end
```

Sources: [python_bindings/src/pytaco.cpp:1-163](), [python_bindings/CMakeLists.txt:1-35]()

## Module Structure

The pytaco package consists of a Python layer that provides a user-friendly API and a C++ binding layer that interfaces with the TACO core library.

### Diagram: pytaco Module Structure

```mermaid
graph TD
    subgraph "pytaco Module"
        PyTacoPkg["pytaco Package"]
        PyTensor["pytaco.tensor"]
        PyCore["pytaco.core<br>(core_modules)"]
        PythonFuncs["Tensor Functions<br>- from_array<br>- to_array<br>- from_sp_csr<br>- to_sp_csr"]
        
        PyTacoPkg --> PyTensor
        PyTacoPkg --> PyCore
        PyTacoPkg --> PythonFuncs
    end
    
    subgraph "C++ Binding Implementation"
        PyCore --> PyTensorImpl["Tensor Bindings<br>(pyTensor.cpp)"]
        PyCore --> PyFormatImpl["Format Bindings<br>(pyFormat.cpp)"]
        PyCore --> PyDatatypesImpl["Datatype Bindings<br>(pyDatatypes.cpp)"]
        PyCore --> PyIndexImpl["Index Notation Bindings<br>(pyIndexNotation.cpp)"]
    end
    
    subgraph "External Libraries"
        NumPy["NumPy"]
        SciPy["SciPy Sparse"]
        PythonFuncs --> NumPy
        PythonFuncs --> SciPy
    end
```

Sources: [python_bindings/CMakeLists.txt:1-35](), [python_bindings/src/pytaco.cpp:1-163]()

## The Tensor Class

The central class in the pytaco interface is the `tensor` class, which provides a high-level Python interface to TACO tensors.

### Key Features of the Tensor Class

- Creation of tensors with different data types and formats
- Overloaded operators for tensor operations (+, -, *, /, etc.)
- Conversion to/from NumPy arrays and SciPy sparse matrices
- Index notation for expressing tensor algebra operations
- Methods for inserting values, removing zeros, and other tensor manipulations

### Diagram: Tensor Class Structure

```mermaid
classDiagram
    class tensor {
        +_tensor: TensorBase
        +order: int
        +name: str
        +shape: list
        +dtype: Datatype
        +format: Format
        +T: tensor
        +insert(coords, val)
        +pack()
        +compile()
        +assemble()
        +compute()
        +evaluate()
        +to_dense()
        +to_array()
        +to_sp_csr()
        +to_sp_csc()
        +copy()
        +remove_explicit_zeros()
        +transpose(new_ordering, new_format, name)
    }
    
    class TensorBase {
        +get_name(): str
        +set_name(name: str)
        +order(): int
        +get_dimensions(): list
        +dtype(): Datatype
        +format(): Format
    }
    
    tensor --> TensorBase : wraps
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:23-474](), [python_bindings/src/pyTensor.cpp:323-492]()

## Creating Tensors

There are multiple ways to create tensors in pytaco:

1. **Direct construction with shape and format**:
   ```python
   t = pt.tensor([2, 3], pt.csr)  # 2x3 tensor in CSR format
   ```

2. **From NumPy arrays**:
   ```python
   array = np.array([[1, 0], [0, 2]])
   t = pt.from_array(array)
   ```

3. **From SciPy sparse matrices**:
   ```python
   csr_matrix = scipy.sparse.csr_matrix([[1, 0], [0, 2]])
   t = pt.from_sp_csr(csr_matrix)
   ```

4. **Scalar tensors**:
   ```python
   s = pt.tensor(42)  # Scalar tensor with value 42
   ```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:130-153](), [python_bindings/pytaco/pytensor/taco_tensor.py:583-823]()

## Data Types and Formats

### Data Types

pytaco supports the following data types:

| Datatype | Description |
|----------|-------------|
| `pt.bool` | Boolean values |
| `pt.int8`, `pt.int16`, `pt.int32`, `pt.int64` | Signed integers of different sizes |
| `pt.uint8`, `pt.uint16`, `pt.uint32`, `pt.uint64` | Unsigned integers of different sizes |
| `pt.float32`, `pt.float` | 32-bit floating point |
| `pt.float64`, `pt.double` | 64-bit floating point |

### Formats

Tensor formats define how tensors are stored in memory. pytaco supports:

| Format | Description |
|--------|-------------|
| `pt.dense` | Dense storage (all elements stored) |
| `pt.compressed` | Compressed/sparse storage (only non-zeros stored) |
| `pt.csr` | Compressed Sparse Row (for matrices) |
| `pt.csc` | Compressed Sparse Column (for matrices) |
| Custom formats | Created using `pt.format([mode_formats], [mode_ordering])` |

Sources: [python_bindings/src/pyDatatypes.cpp:148-164](), [python_bindings/src/pyFormat.cpp:301-305]()

## Tensor Operations

pytaco supports various tensor operations through operator overloading and index notation.

### Element-wise Operations

```python
# Element-wise addition
c = a + b

# Element-wise multiplication
c = a * b

# Element-wise subtraction
c = a - b

# Element-wise division
c = a / b
```

### Index Notation

Index notation allows for more complex operations like tensor contractions:

```python
# Matrix-vector multiplication
i, j = pt.get_index_vars(2)
c[i] = A[i, j] * b[j]

# Matrix multiplication
i, j, k = pt.get_index_vars(3)
C[i, j] = A[i, k] * B[k, j]
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:324-374](), [python_bindings/src/pyIndexNotation.cpp:389-427]()

## Conversion Between Formats

pytaco provides functions for converting between different tensor representations:

### Diagram: Tensor Conversion Flow

```mermaid
graph LR
    NumPy["NumPy Array"] -- "from_array()" --> TacoTensor["TACO Tensor"]
    TacoTensor -- "to_array()" --> NumPy
    
    CSR["SciPy CSR Matrix"] -- "from_sp_csr()" --> TacoTensor
    TacoTensor -- "to_sp_csr()" --> CSR
    
    CSC["SciPy CSC Matrix"] -- "from_sp_csc()" --> TacoTensor
    TacoTensor -- "to_sp_csc()" --> CSC
    
    TacoTensor -- "to_dense()" --> DenseTensor["Dense TACO Tensor"]
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:583-774]()

## C++ Binding Implementation

The Python bindings are implemented using pybind11, which creates Python wrappers for C++ classes and functions.

### Tensor Bindings

The core of the tensor binding is in `pyTensor.cpp`, which uses templated functions to create Python bindings for different data types:

```cpp
template<typename CType>
static void declareTensor(py::module &m, const std::string typestr) {
    // Create Python class for Tensor<CType>
    py::class_<typedTensor, TensorBase>(m, pyClassName.c_str(), py::buffer_protocol())
        .def(py::init<>())
        // ... methods and properties ...
}
```

The `declareTensor` function is called for each supported data type (bool, int8, int16, etc.) to create the corresponding Python class.

Sources: [python_bindings/src/pyTensor.cpp:304-492](), [python_bindings/src/pyTensor.cpp:495-516]()

### Format and DataType Bindings

Similar to tensors, the format and data type classes are bound to Python using pybind11:

```cpp
void defineModeFormats(py::module &m) {
    py::class_<taco::ModeFormat>(m, "mode_format", /* docstring */)
        // ... methods and properties ...
}

void defineFormat(py::module &m) {
    py::class_<taco::Format>(m, "format", /* docstring */)
        // ... methods and properties ...
}

void defineTacoTypes(py::module &m) {
    py::class_<taco::Datatype> dtype(m, "dtype", /* docstring */)
        // ... methods and properties ...
}
```

Sources: [python_bindings/src/pyFormat.cpp:55-305](), [python_bindings/src/pyDatatypes.cpp:24-165]()

## Index Notation System

The index notation system is a key part of TACO, allowing users to express tensor algebra operations in a mathematical notation.

### Diagram: Index Notation Components

```mermaid
classDiagram
    class index_var {
        +name: str
    }
    
    class index_expression {
        +datatype: dtype
    }
    
    class Access {
        +tensor_var(): TensorVar
        +index_vars(): list
    }
    
    class tensor {
        +__getitem__(index_var): Access
        +__setitem__(index_var, index_expression)
    }
    
    index_expression <|-- Access
    tensor --> Access : creates
    Access --> index_var : uses
```

Sources: [python_bindings/src/pyIndexNotation.cpp:29-111](), [python_bindings/src/pyIndexNotation.cpp:266-363](), [python_bindings/src/pyIndexNotation.cpp:378-385]()

## NumPy and SciPy Integration

pytaco includes functions for converting between TACO tensors and NumPy arrays or SciPy sparse matrices.

### NumPy Integration

```python
# Convert NumPy array to TACO tensor
array = np.array([[1, 0], [0, 2]])
t = pt.from_array(array)

# Convert TACO tensor to NumPy array
array = t.to_array()
```

### SciPy Integration

```python
# Convert SciPy CSR matrix to TACO tensor
csr = scipy.sparse.csr_matrix([[1, 0], [0, 2]])
t = pt.from_sp_csr(csr)

# Convert TACO tensor to SciPy CSR matrix
csr = t.to_sp_csr()
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:583-774](), [python_bindings/src/pyTensor.cpp:49-104](), [python_bindings/src/pyTensor.cpp:106-147](), [python_bindings/src/pyTensor.cpp:149-219]()

## Example Usage

Here's a simple example showing how to create tensors and perform operations:

```python
import pytaco as pt
import numpy as np

# Create tensors
A = pt.tensor([2, 3], pt.csr)
A.insert([0, 0], 1.0)
A.insert([1, 2], 2.0)

B = pt.tensor([3, 2], pt.csr)
B.insert([0, 1], 3.0)
B.insert([2, 0], 4.0)

# Define index variables
i, j, k = pt.get_index_vars(3)

# Perform matrix multiplication using index notation
C = pt.tensor([2, 2], pt.csr)
C[i, j] = A[i, k] * B[k, j]

# Convert result to NumPy array
C_array = C.to_array()
print(C_array)
```

Sources: [python_bindings/pytaco/pytensor/taco_tensor.py:110-126](), [python_bindings/unit_tests.py:241-263]()

## Conclusion

The Python bindings for TACO provide a flexible and powerful interface for working with dense and sparse tensors in Python. They combine the performance benefits of TACO's C++ implementation with the convenience of Python, making it easy to express and compute complex tensor algebra operations.

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/gtest/gtest-all.cc](test/gtest/gtest-all.cc)
- [test/test.cpp](test/test.cpp)
- [test/test.h](test/test.h)
- [test/test_tensors.cpp](test/test_tensors.cpp)
- [test/test_tensors.h](test/test_tensors.h)

</details>



This page documents TACO's testing infrastructure, which provides a framework for testing tensor operations, formats, and transformations. It covers the core test utilities, test tensor creation mechanisms, custom assertions, and testing patterns used throughout the codebase.

## Overview

TACO uses Google Test as its primary testing framework with additional custom utilities specifically designed for tensor algebra testing. The testing infrastructure consists of:

1. Core test utilities for assertion and directory management
2. Tensor data creation utilities for test cases
3. Custom assertions for tensor comparison
4. Predefined test tensors with various dimensions and sparsity patterns

```mermaid
graph TD
    GoogleTest["GoogleTest (gtest)"] --> TacoTest["TACO Test Infrastructure"]
    TacoTest --> TestUtils["Test Utilities (test.h/cpp)"]
    TacoTest --> TestTensors["Test Tensor Utilities (test_tensors.h/cpp)"]
    
    TestUtils --> Assertions["Custom Assertions"]
    TestUtils --> TestDirectory["Test Directory Management"]
    
    Assertions --> AssertArrayEq["ASSERT_ARRAY_EQ"]
    Assertions --> AssertVectorEq["ASSERT_VECTOR_EQ"] 
    Assertions --> AssertStorageEq["ASSERT_STORAGE_EQ"]
    Assertions --> AssertTensorEq["ASSERT_TENSOR_EQ"]
    Assertions --> AssertComponentsEquals["ASSERT_COMPONENTS_EQUALS"]
    Assertions --> AssertThrowsExceptionWithError["ASSERT_THROWS_EXCEPTION_WITH_ERROR"]
    Assertions --> AssertNotationEq["ASSERT_NOTATION_EQ"]
    
    TestTensors --> TensorDataClass["TensorData<T> Class"]
    TestTensors --> GenerateModeTypes["generateModeTypes()"]
    TestTensors --> GenerateModeOrderings["generateModeOrderings()"]
    TestTensors --> PredefinedTensors["Predefined Test Tensors"]
    TestTensors --> ReadTestTensor["readTestTensor()"]
```

Sources: [test/test.h](), [test/test_tensors.h](), [test/gtest/gtest-all.cc]()

## Core Test Utilities

### Test Directory Management

The test infrastructure includes functions to access test directories and data files:

```cpp
std::string testDirectory();      // Returns the test directory path
std::string testDataDirectory();  // Returns the test data directory path
```

These functions are used to locate test-related files, particularly when loading test data.

Sources: [test/test.h:35-37](), [test/test.cpp:41-47]()

### Custom Assertions

TACO extends Google Test with specialized assertions for tensor operations:

| Assertion | Purpose |
|-----------|---------|
| `ASSERT_ARRAY_EQ` | Compare arrays of values |
| `ASSERT_VECTOR_EQ` | Compare vectors of values |
| `ASSERT_STORAGE_EQ` | Compare tensor storage objects |
| `ASSERT_TENSOR_EQ` | Compare tensor objects |
| `ASSERT_COMPONENTS_EQUALS` | Verify tensor components (indices and values) |
| `ASSERT_THROWS_EXCEPTION_WITH_ERROR` | Test that code throws an exception with a specific error message |
| `ASSERT_NOTATION_EQ` | Compare index notation expressions for equality |

```mermaid
graph TD
    TestCode["Test Code"] -->|"uses"| TacoAssertions["TACO Custom Assertions"]
    TacoAssertions -->|"utilize"| GTestBase["Google Test Framework"]
    
    TacoAssertions --> AssertTensorEq["ASSERT_TENSOR_EQ"]
    AssertTensorEq -->|"calls"| EqualsFunction["equals(expected, actual)"]
    
    TacoAssertions --> AssertThrows["ASSERT_THROWS_EXCEPTION_WITH_ERROR"]
    AssertThrows -->|"catches"| TacoException["TacoException"]
    AssertThrows -->|"checks"| ErrorMessage["Error message content"]
```

Sources: [test/test.h:38-113](), [test/test.cpp:29-68]()

## Test Tensor Utilities

### TensorData Class

The `TensorData<T>` class is a key component for creating test tensors with predefined data:

```mermaid
classDiagram
    class TensorData {
        +vector~int~ dimensions
        +vector~pair~vector~int~,T~~ values
        +makeTensor(string name, ModeFormat modeType)
        +makeTensor(string name, Format format)
        +compare(Tensor<T> tensor)
    }
```

`TensorData<T>` stores:
- `dimensions`: The shape of the tensor
- `values`: The non-zero values and their indices

It provides methods to:
- Create a tensor with the stored data in a specified format
- Compare a tensor against the stored data

Example usage:
```cpp
// Create test data for a 3×3 matrix
TensorData<double> data = d33a_data();

// Create a tensor with this data
Tensor<double> tensor = data.makeTensor("A", Format({Dense, Dense}));
```

Sources: [test/test_tensors.h:21-86]()

### Predefined Test Tensors

The testing infrastructure includes numerous predefined test tensors of different dimensions:

| Tensor Functions | Description |
|------------------|-------------|
| `da`, `db` | 0-order tensors (scalars) |
| `d1a`, `d3a`, `d4a`, etc. | 1-order tensors (vectors) of various sizes |
| `d33a`, `d34a`, `d44a`, etc. | 2-order tensors (matrices) of various sizes |
| `d233a`, `d333a`, etc. | Higher-order tensors |

Each predefined tensor has:
1. A data function (e.g., `d33a_data()`) that returns `TensorData<double>`
2. A tensor creation function (e.g., `d33a(string, Format)`) that returns a `Tensor<double>`

Example test tensor data creation flow:

```mermaid
graph LR
    TensorDataFunctions["Data Functions (d33a_data(), etc.)"] -->|"creates"| TensorData["TensorData<double>"]
    TensorData -->|"creates via makeTensor()"| Tensor["Tensor<double>"]
    
    TensorHelperFunctions["Helper Functions (d33a(), etc.)"] -->|"calls"| TensorDataFunctions
    TensorHelperFunctions -->|"returns"| Tensor
```

Sources: [test/test_tensors.h:88-195](), [test/test_tensors.cpp:57-563]()

### Format Generation

For testing tensor formats, the testing infrastructure includes:

- `generateModeTypes()`: Generates combinations of dense and sparse mode formats
- `generateModeOrderings()`: Generates permutations of mode orders

These functions are useful for testing tensor operations across different storage formats.

Sources: [test/test_tensors.h:18-19](), [test/test_tensors.cpp:8-55]()

## Test Execution Flow

The following diagram illustrates how tests are typically executed in TACO:

```mermaid
sequenceDiagram
    participant TestCase as "Test Case"
    participant TestUtils as "Test Utilities"
    participant TensorOps as "Tensor Operations"
    participant Assertions as "Custom Assertions"

    TestCase->>TestUtils: Create test tensors (TensorData/predefined)
    TestUtils->>TestCase: Return initialized tensors
    TestCase->>TensorOps: Perform tensor operations
    TensorOps->>TestCase: Return result tensors
    TestCase->>Assertions: Verify results
    Assertions->>TestCase: Report success/failure
```

Sources: [test/test.h](), [test/test_tensors.h]()

## Writing Tests

When writing tests for TACO, the typical pattern is:

1. Create test tensors using `TensorData<T>` or predefined test tensors
2. Perform tensor operations
3. Verify results using TACO custom assertions

Example test pattern:
```cpp
TEST(TensorTest, SimpleAdd) {
  // Create test tensors
  Tensor<double> a = d33a("a", Format({Dense, Dense}));
  Tensor<double> b = d33b("b", Format({Dense, Dense}));
  
  // Define the computation
  Tensor<double> c("c", {3,3}, Format({Dense, Dense}));
  IndexVar i, j;
  c(i,j) = a(i,j) + b(i,j);
  
  // Perform the computation
  c.compile();
  c.assemble();
  c.compute();
  
  // Verify the result
  TensorData<double> expected = /* expected data */;
  ASSERT_TENSOR_EQ(expected.makeTensor("expected", c.getFormat()), c);
}
```

## Running Tests

Tests can be run using the TACO test executable, which supports Google Test filtering options:

```bash
# Run all tests
./taco-test

# Run tests matching a pattern (Google Test filter)
./taco-test --gtest_filter=*TensorTest*

# Run tests with a simple filter (custom shorthand)
./taco-test TensorTest
```

The custom shorthand filter is implemented in the main function in `test.cpp`, which translates a single argument into a `--gtest_filter=*argument*` pattern.

Sources: [test/test.cpp:9-22]()

## Reading Test Tensors from Files

The testing infrastructure also supports loading tensors from files:

```cpp
// Reads a tensor from a file in the test/data directory
TensorBase readTestTensor(std::string filename, Format format=Sparse);
```

This is useful for testing with larger tensors stored in external files.

Sources: [test/test_tensors.h:194](), [test/test_tensors.cpp:565-567]()