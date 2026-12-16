<!-- source: DeepWiki mcp.deepwiki.com · repo arrayfire/arrayfire · page 4 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/details/algorithm.dox](docs/details/algorithm.dox)
- [docs/details/arith.dox](docs/details/arith.dox)
- [docs/details/blas.dox](docs/details/blas.dox)
- [docs/details/data.dox](docs/details/data.dox)
- [docs/details/random.dox](docs/details/random.dox)
- [include/af/algorithm.h](include/af/algorithm.h)
- [include/af/arith.h](include/af/arith.h)
- [include/af/blas.h](include/af/blas.h)
- [include/af/random.h](include/af/random.h)
- [src/api/c/binary.cpp](src/api/c/binary.cpp)
- [src/api/c/complex.cpp](src/api/c/complex.cpp)
- [src/api/c/implicit.cpp](src/api/c/implicit.cpp)
- [src/api/c/implicit.hpp](src/api/c/implicit.hpp)
- [src/api/c/norm.cpp](src/api/c/norm.cpp)
- [src/api/c/optypes.hpp](src/api/c/optypes.hpp)
- [src/api/c/unary.cpp](src/api/c/unary.cpp)
- [src/api/cpp/unary.cpp](src/api/cpp/unary.cpp)
- [src/backend/cpu/binary.hpp](src/backend/cpu/binary.hpp)
- [src/backend/cpu/unary.hpp](src/backend/cpu/unary.hpp)
- [src/backend/cuda/binary.hpp](src/backend/cuda/binary.hpp)
- [src/backend/cuda/kernel/jit.cuh](src/backend/cuda/kernel/jit.cuh)
- [src/backend/cuda/unary.hpp](src/backend/cuda/unary.hpp)
- [src/backend/opencl/binary.hpp](src/backend/opencl/binary.hpp)
- [src/backend/opencl/cast.hpp](src/backend/opencl/cast.hpp)
- [src/backend/opencl/kernel/jit.cl](src/backend/opencl/kernel/jit.cl)
- [src/backend/opencl/unary.hpp](src/backend/opencl/unary.hpp)
- [test/binary.cpp](test/binary.cpp)
- [test/math.cpp](test/math.cpp)
- [test/norm.cpp](test/norm.cpp)

</details>



The Core Components of ArrayFire provide the fundamental computational building blocks that power the library's high-performance tensor operations. This page gives an overview of the main functional components that form the backbone of ArrayFire's computational capabilities. For information about the underlying array system, memory management, and JIT compilation, see [Architecture](#2).

## Overview

ArrayFire's core components consist of several categories of operations that can be performed on arrays. These operations are implemented across different backends (CPU, CUDA, OpenCL, OneAPI) to enable seamless cross-platform acceleration.

```mermaid
flowchart TD
    User["User Application"] --> |Uses| API["ArrayFire API"]
    
    subgraph "Core Components"
        direction LR
        Arith["Arithmetic Operations"] --> |Uses| Array["Array System"]
        BLAS["BLAS Operations"] --> |Uses| Array
        Algo["Algorithm Operations"] --> |Uses| Array
        Random["Random Number Generation"] --> |Uses| Array
        Image["Image Processing"] --> |Uses| Array
        Graphics["Graphics System"] --> |Uses| Array
        
        Array --> JIT["JIT Compilation Engine"]
        JIT --> Backend["Backend System"]
    end
    
    API --> |Calls| Arith
    API --> |Calls| BLAS
    API --> |Calls| Algo
    API --> |Calls| Random
    API --> |Calls| Image
    API --> |Calls| Graphics
    
    Backend --> CPU["CPU Backend"]
    Backend --> CUDA["CUDA Backend"]
    Backend --> OpenCL["OpenCL Backend"]
    Backend --> OneAPI["OneAPI Backend"]
```

Sources: [include/af/arith.h:1-603](), [include/af/algorithm.h:1-317](), [include/af/blas.h:1-379](), [include/af/random.h:1-16]()

## Arithmetic Operations

Arithmetic operations form the foundation of ArrayFire's computational capabilities, ranging from basic arithmetic to advanced mathematical functions.

### Operation Categories

ArrayFire provides several categories of arithmetic operations:

| Category | Examples | Implementation |
|----------|----------|----------------|
| Basic Arithmetic | add, subtract, multiply, divide | Binary operations |
| Comparison | greater than, less than, equal to | Binary operations |
| Trigonometric | sin, cos, tan, asin, acos, atan | Unary operations |
| Exponential & Logarithmic | exp, log, pow | Unary/binary operations |
| Complex Number | complex, real, imag, conjg | Specialized functions |
| Rounding & Truncation | round, floor, ceil, trunc | Unary operations |
| Statistical | min, max | Binary operations |
| Logical | and, or, not | Binary/unary operations |
| Bitwise | bitand, bitor, bitnot | Binary/unary operations |

Sources: [include/af/arith.h:11-603](), [src/api/c/binary.cpp:1-179](), [src/api/c/unary.cpp:1-96]()

### Implementation Architecture

Arithmetic operations in ArrayFire follow a unified implementation pattern:

```mermaid
flowchart TD
    subgraph "Arithmetic Operation Flow"
        direction LR
        CPP["C++ API (af::add)"] --> C["C API (af_add)"]
        C --> Type["Type Determination"]
        Type --> Mode["Operation Mode Selection"]
        
        Mode --> |"Batch mode or same dims"| Regular["Regular Operation"]
        Mode --> |"Different dimensions"| Broadcast["Broadcast Operation"]
        Mode --> |"Sparse arrays"| Sparse["Sparse Operation"]
        
        Regular --> Backend["Backend Implementation"]
        Broadcast --> Backend
        Sparse --> Backend
        
        Backend --> JIT["JIT Compilation"]
        JIT --> Result["Result Array"]
    end
```

Sources: [src/api/c/binary.cpp:120-180](), [src/api/c/unary.cpp:52-64]()

### Operation Types

Arithmetic operations are broadly categorized into:

1. **Unary Operations**: Functions that take a single input array (e.g., `sin`, `exp`, `abs`)
   ```cpp
   // Generic unary operation pattern
   template<typename T, af_op_t op>
   Array<T> unaryOp(const Array<T> &in, dim4 outDim = dim4(-1, -1, -1, -1))
   ```

2. **Binary Operations**: Functions that take two input arrays (e.g., `add`, `mul`, `min`)
   ```cpp
   // Generic binary operation pattern
   template<typename T, af_op_t op>
   static inline af_array arithOp(const af_array lhs, const af_array rhs, const dim4 &odims)
   ```

Sources: [src/backend/cpu/unary.hpp:87-96](), [src/backend/cuda/unary.hpp:80-95](), [src/backend/opencl/unary.hpp:79-94](), [src/api/c/binary.cpp:52-66]()

## BLAS Operations

BLAS (Basic Linear Algebra Subprograms) operations provide efficient implementations of common linear algebra functions.

### Key BLAS Operations

| Operation | Description | API Functions |
|-----------|-------------|---------------|
| Matrix Multiplication | Multiplies two matrices | `matmul`, `matmulNT`, `matmulTN`, `matmulTT` |
| Dot Product | Computes the scalar dot product between vectors | `dot` |
| Matrix Transpose | Transposes a matrix | `transpose`, `transposeInPlace` |

Sources: [include/af/blas.h:18-192]()

### GEMM Implementation

The BLAS implementation supports the generalized matrix multiplication (GEMM) operation with full control over alpha and beta parameters:

```mermaid
flowchart LR
    A["Input Matrix A"] --> |"Optional transform\n(none/transpose/conjugate)"| TransA["Transformed A"]
    B["Input Matrix B"] --> |"Optional transform\n(none/transpose/conjugate)"| TransB["Transformed B"]
    TransA --> |"alpha * A"| AlphaA["Scaled A"]
    TransB --> |"B"| B2["B"]
    AlphaA --> |"*"| Multiply["Matrix Multiplication"]
    B2 --> |"*"| Multiply
    C["Input Matrix C"] --> |"beta * C"| BetaC["Scaled C"]
    Multiply --> |"+"| Add["Addition"]
    BetaC --> |"+"| Add
    Add --> Result["Result Matrix"]
```

Sources: [include/af/blas.h:202-268]()

### Batched Operations

ArrayFire BLAS operations support batched matrix multiplications, where multiple matrix multiplications are performed in parallel:

| Matrix A Size | Matrix B Size | Output Size | Description |
|---------------|---------------|-------------|-------------|
| (M, K, 1, 1) | (K, N, 1, 1) | (M, N, 1, 1) | Standard matrix multiplication |
| (M, K, b2, b3) | (K, N, b2, b3) | (M, N, b2, b3) | Batched multiplication with matching batch dimensions |
| (M, K, 1, 1) | (K, N, b2, b3) | (M, N, b2, b3) | Broadcasting A across batch dimensions |
| (M, K, b2, b3) | (K, N, 1, 1) | (M, N, b2, b3) | Broadcasting B across batch dimensions |

Sources: [include/af/blas.h:18-40](), [docs/details/blas.dox:17-26]()

## Algorithm Operations

Algorithm operations provide higher-level computational building blocks that operate on arrays, often involving reduction operations along specified dimensions.

### Reduction Operations

Reduction operations combine array elements along a specified dimension:

| Operation | Description | Function |
|-----------|-------------|----------|
| Sum | Sums array elements | `sum` |
| Product | Multiplies array elements | `product` |
| Minimum | Finds the minimum value | `min` |
| Maximum | Finds the maximum value | `max` |
| All True | Checks if all elements are true | `allTrue` |
| Any True | Checks if any elements are true | `anyTrue` |
| Count | Counts non-zero elements | `count` |

Sources: [include/af/algorithm.h:18-317](), [docs/details/algorithm.dox:13-133]()

### Key-Based Reductions

ArrayFire also supports reduction operations based on keys, where values are grouped by consecutive equal keys:

```mermaid
flowchart TD
    Keys["Input Keys:\n1, 1, 2, 2, 2, 3, 1, 1"]
    Values["Input Values:\n5, 6, 3, 4, 5, 8, 9, 2"]
    
    Keys --> Operation["sumByKey Operation"]
    Values --> Operation
    
    Operation --> OutKeys["Output Keys:\n1, 2, 3, 1"]
    Operation --> OutValues["Output Values:\n11, 12, 8, 11"]
    
    style Keys fill:#f9f9f9,stroke:#333
    style Values fill:#f9f9f9,stroke:#333
    style OutKeys fill:#f9f9f9,stroke:#333
    style OutValues fill:#f9f9f9,stroke:#333
```

Sources: [include/af/algorithm.h:59-78](), [docs/details/algorithm.dox:34-65]()

## Random Number Generation

ArrayFire provides comprehensive facilities for generating random numbers with various distributions.

### Random Engine

The random engine manages the state for random number generation:

```mermaid
flowchart TD
    Create["af::randomEngine()"] --> Engine["Random Engine"]
    Engine --> Seed["setSeed()"]
    Engine --> Type["setType()"]
    
    Engine --> |"Generate"| Uniform["randu()"]
    Engine --> |"Generate"| Normal["randn()"]
    
    Uniform --> Array1["Uniform Random Array"]
    Normal --> Array2["Normal Random Array"]
```

Sources: [include/af/random.h:1-16](), [docs/details/random.dox:1-18]()

## Integration with JIT System

A key aspect of ArrayFire's core components is their integration with the Just-In-Time (JIT) compilation system, which optimizes operations by fusing them into specialized kernels.

```mermaid
flowchart TD
    subgraph "JIT Compilation Flow"
        direction TB
        Op1["Array Operation 1\n(e.g., af::sin)"] --> JN1["JIT Node 1"]
        Op2["Array Operation 2\n(e.g., af::add)"] --> JN2["JIT Node 2"]
        Op3["Array Operation 3\n(e.g., af::exp)"] --> JN3["JIT Node 3"]
        
        JN1 --> AST["JIT Abstract Syntax Tree"]
        JN2 --> AST
        JN3 --> AST
        
        AST --> |"eval() called"| CodeGen["Code Generation"]
        CodeGen --> Backend["Backend-Specific Compilation"]
        Backend --> Execute["Execute Kernel"]
        Execute --> Result["Result Array"]
    end
```

The operation identifiers used in the JIT system are defined in `optypes.hpp`:

| Operation Type | Enumeration Value | Example Functions |
|----------------|-------------------|-------------------|
| Arithmetic | `af_add_t`, `af_sub_t`, etc. | `add`, `sub`, `mul`, `div` |
| Comparison | `af_lt_t`, `af_gt_t`, etc. | `lt`, `gt`, `le`, `ge` |
| Trigonometric | `af_sin_t`, `af_cos_t`, etc. | `sin`, `cos`, `tan` |
| Exponential | `af_exp_t`, `af_log_t`, etc. | `exp`, `log`, `pow` |

Sources: [src/api/c/optypes.hpp:12-102](), [src/backend/cuda/kernel/jit.cuh:29-48](), [src/backend/opencl/kernel/jit.cl:14-28]()

## Cross-Backend Implementation

Each core component is implemented across multiple backends, with specialized optimizations for each target platform.

```mermaid
flowchart LR
    subgraph "Core Operation Implementation"
        direction TB
        API["API Interface\n(e.g., af::add)"] --> CInterface["C Interface\n(e.g., af_add)"]
        CInterface --> BackendSelect["Backend Selection"]
        
        BackendSelect --> CPU["CPU Backend Implementation"]
        BackendSelect --> CUDA["CUDA Backend Implementation"]
        BackendSelect --> OpenCL["OpenCL Backend Implementation"]
        BackendSelect --> OneAPI["OneAPI Backend Implementation"]
        
        CPU --> CPUKernel["CPU Kernel"]
        CUDA --> CUDAKernel["CUDA Kernel"]
        OpenCL --> OpenCLKernel["OpenCL Kernel"]
        OneAPI --> OneAPIKernel["OneAPI Kernel"]
        
        CPUKernel --> Result["Result Array"]
        CUDAKernel --> Result
        OpenCLKernel --> Result
        OneAPIKernel --> Result
    end
```

Implementation across backends:

| Backend | Binary Operations | Unary Operations | JIT Support |
|---------|-----------------|-----------------|------------|
| CPU | `src/backend/cpu/binary.hpp` | `src/backend/cpu/unary.hpp` | Template-based |
| CUDA | `src/backend/cuda/binary.hpp` | `src/backend/cuda/unary.hpp` | NVRTC compilation |
| OpenCL | `src/backend/opencl/binary.hpp` | `src/backend/opencl/unary.hpp` | OpenCL runtime compilation |

Sources: [src/backend/cpu/unary.hpp:1-124](), [src/backend/cuda/unary.hpp:1-114](), [src/backend/opencl/unary.hpp:1-114](), [src/backend/cuda/binary.hpp:1-133](), [src/backend/opencl/binary.hpp:1-134](), [src/backend/cpu/binary.hpp:1-6039]()

## Testing Infrastructure

ArrayFire's core components are extensively tested to ensure correctness across different data types and operations:

```mermaid
flowchart TD
    Test["Test Framework"] --> |"Binary Operations"| BinaryTests["Binary Operation Tests"]
    Test --> |"Unary Operations"| UnaryTests["Unary Operation Tests"]
    Test --> |"Math Functions"| MathTests["Math Function Tests"]
    
    BinaryTests --> |"Generate Test Cases"| TestCases1["Test Cases\n(different types)"]
    UnaryTests --> |"Generate Test Cases"| TestCases2["Test Cases\n(different types)"]
    MathTests --> |"Generate Test Cases"| TestCases3["Test Cases\n(different types)"]
    
    TestCases1 --> Execute1["Execute Tests"]
    TestCases2 --> Execute2["Execute Tests"]
    TestCases3 --> Execute3["Execute Tests"]
    
    Execute1 --> Verify1["Verify Results"]
    Execute2 --> Verify2["Verify Results"]
    Execute3 --> Verify3["Verify Results"]
```

The testing framework uses macros to generate tests for different data types and operations:

| Test Macro | Purpose | Example |
|------------|---------|---------|
| `BINARY_TESTS_FLOAT` | Tests binary operations with float | `BINARY_TESTS_FLOAT(add)` |
| `BINARY_TESTS_DOUBLE` | Tests binary operations with double | `BINARY_TESTS_DOUBLE(sub)` |
| `UNARY_TEST` | Tests unary operations | `UNARY_TEST(float, sin)` |
| `MATH_TEST` | Tests math functions | `MATH_TEST(float, exp, 1e-5, 0.05f, 0.95f)` |

Sources: [test/binary.cpp:56-104](), [test/math.cpp:48-77]()

## Conclusion

ArrayFire's core components provide a comprehensive set of operations for tensor computation, designed for high performance across multiple hardware platforms. These components leverage the JIT compilation system and backend-specific optimizations to achieve efficient execution. The modular design allows for easy extension to new operations and backends while maintaining a consistent API.

---

