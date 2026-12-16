<!-- source: DeepWiki mcp.deepwiki.com · repo google/XNNPACK · page 5 Microkernel Architecture · fetched 2026-11-17 -->

# Microkernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/f32-gemm-minmax.cc](bench/f32-gemm-minmax.cc)
- [bench/f32-gemm.cc](bench/f32-gemm.cc)
- [bench/f32-igemm.cc](bench/f32-igemm.cc)
- [scripts/generate-f32-gemm.sh](scripts/generate-f32-gemm.sh)
- [scripts/generate-f32-igemm.sh](scripts/generate-f32-igemm.sh)
- [src/qs8-gemm/c4-hvx.c.in](src/qs8-gemm/c4-hvx.c.in)
- [src/qs8-igemm/c4-hvx.c.in](src/qs8-igemm/c4-hvx.c.in)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c)
- [test/f32-gemm-minmax-2.cc](test/f32-gemm-minmax-2.cc)
- [test/f32-gemm-minmax.cc](test/f32-gemm-minmax.cc)
- [test/f32-gemm-minmax.yaml](test/f32-gemm-minmax.yaml)
- [test/f32-igemm-minmax-2.cc](test/f32-igemm-minmax-2.cc)
- [test/f32-igemm-minmax.cc](test/f32-igemm-minmax.cc)
- [test/f32-igemm-minmax.yaml](test/f32-igemm-minmax.yaml)
- [test/gemm-microkernel-tester.cc](test/gemm-microkernel-tester.cc)
- [test/gemm-microkernel-tester.h](test/gemm-microkernel-tester.h)
- [tools/generate-gemm-test.py](tools/generate-gemm-test.py)

</details>



This document describes the microkernel architecture within XNNPACK, which forms the computational core of the library. Microkernels are the lowest-level optimized functions that implement fundamental operations such as matrix multiplication and convolution across various hardware architectures. For information about operator implementations that use these microkernels, see [Operator System](#4).

## Overview of Microkernels

Microkernels in XNNPACK are small, highly optimized functions that execute the inner loops of neural network operations. They are designed to:

1. Maximize computational efficiency for specific hardware architectures
2. Operate on small tiles of data that fit in CPU registers
3. Leverage SIMD (Single Instruction Multiple Data) instructions
4. Support various data types (floating-point, quantized integer)

The microkernel approach allows XNNPACK to adapt to different hardware while maintaining a consistent API and operator implementation.

```mermaid
flowchart TD
    subgraph "Microkernel System"
        MK["Microkernels"]
        PARAM["Parameters<br>mr, nr, kr, sr"]
        IMPL["Architecture-Specific<br>Implementations"]
        DATATYPE["Data Types<br>f32, f16, qs8, etc."]
        
        MK --- PARAM
        MK --- IMPL
        MK --- DATATYPE
    end
    
    subgraph "Operation Types"
        GEMM["GEMM<br>(Matrix Multiplication)"]
        IGEMM["IGEMM<br>(Indirect GEMM)"]
        PPMM["PPMM<br>(Packed-Packed MM)"]
        OTHER["Other Operations"]
        
        MK --> GEMM
        MK --> IGEMM
        MK --> PPMM
        MK --> OTHER
    end
    
    subgraph "Hardware Architectures"
        ARM["ARM (32/64-bit)<br>NEON, SVE"]
        X86["x86 (32/64-bit)<br>SSE, AVX, AVX512"]
        WASM["WebAssembly<br>SIMD"]
        RISCV["RISC-V<br>Vector Extension"]
        HVX["Hexagon HVX"]
        
        IMPL --> ARM
        IMPL --> X86
        IMPL --> WASM
        IMPL --> RISCV
        IMPL --> HVX
    end
```

Sources: [test/gemm-microkernel-tester.h:28-386](), [scripts/generate-f32-gemm.sh:1-116]()

## Microkernel Parameters and Naming Convention

Microkernels are parameterized by several key dimensions that define how they process data:

| Parameter | Description |
|-----------|-------------|
| mr | Number of rows processed per microkernel call |
| nr | Number of columns processed per microkernel call |
| kr | Block size in the reduction dimension |
| sr | Stride in the reduction dimension for memory access |

The naming convention for microkernels follows a pattern that encodes these parameters along with other important characteristics:

```
{datatype}_{operation}_{activation}_ukernel_{dimensions}__{implementation}
```

For example, `f32_gemm_minmax_ukernel_4x8__asm_aarch64_neonfma_ld64` represents:
- `f32`: 32-bit floating-point data type
- `gemm`: General matrix multiplication operation
- `minmax`: Min/max activation function
- `4x8`: Processes 4 rows and 8 columns per call (mr=4, nr=8)
- `asm_aarch64_neonfma_ld64`: AArch64 assembly implementation using NEON FMA instructions with 64-bit loads

Sources: [test/gemm-microkernel-tester.h:28-63](), [tools/generate-gemm-test.py:43-84]()

## Microkernel Types

XNNPACK includes several types of microkernels for different operations:

```mermaid
classDiagram
    class "Microkernel Types" {
        +GEMM
        +IGEMM
        +PPMM
        +GEMMInc
        +Others
    }
    
    class "GEMM" {
        "General Matrix Multiplication"
        +Direct matrix multiplication
        +A[m,k] × B[k,n] → C[m,n]
    }
    
    class "IGEMM" {
        "Indirect GEMM"
        +For convolution operations
        +Uses indirection buffer
    }
    
    class "PPMM" {
        "Packed-Packed Matrix Multiplication"
        +Both matrices pre-packed
        +Higher performance
    }
    
    class "GEMMInc" {
        "GEMM with Accumulation"
        +Adds to existing output
        +Used in iterative algorithms
    }
    
    "Microkernel Types" --> "GEMM"
    "Microkernel Types" --> "IGEMM"
    "Microkernel Types" --> "PPMM"
    "Microkernel Types" --> "GEMMInc"
```

### GEMM Microkernels

GEMM (General Matrix Multiplication) microkernels are the most fundamental, computing:
C[m,n] = A[m,k] × B[k,n] + bias[n]

They typically process tiles of the output matrix, with each call computing an mr×nr block of results.

### IGEMM Microkernels

IGEMM (Indirect GEMM) microkernels are used for convolution operations. They use an indirection buffer to handle non-contiguous memory access patterns in convolution.

### Other Specialized Microkernels

XNNPACK also includes specialized variants like PPMM (Packed-Packed Matrix Multiplication) and GEMMInc (GEMM with accumulation of results).

Sources: [bench/f32-gemm.cc:36-108](), [bench/f32-igemm.cc:26-148](), [test/f32-gemm-minmax.yaml:1-133]()

## Tiling and Register Blocking

Microkernels achieve high performance through efficient use of CPU registers and cache. The key strategy is tiling:

```mermaid
graph TD
    subgraph "Matrix Multiplication C = A × B"
        A["Matrix A<br>[M×K]"] --- MM["Multiplication"] 
        B["Matrix B<br>[K×N]"] --- MM
        MM --- C["Matrix C<br>[M×N]"]
    end
    
    subgraph "Tiled Execution"
        BM["Block of M<br>(mr rows)"] --- BMM["Block<br>Multiplication"]
        BK["Block of K<br>(kr elements)"] --- BMM
        BN["Block of N<br>(nr columns)"] --- BMM
        BMM --- BC["Block of C<br>(mr×nr)"]
    end
    
    C -.- BC
```

1. **Outer Loops**: The surrounding code loops over the matrices in tiles of size mr×nr
2. **Register Blocking**: Each microkernel loads a block of the input into registers
3. **Inner Loop**: Processes the reduction dimension (K) in steps of kr
4. **SIMD Utilization**: Uses SIMD instructions to process multiple elements simultaneously

This approach ensures:
- Data remains in registers as long as possible
- Memory access follows cache-friendly patterns
- SIMD instructions are used efficiently

Sources: [bench/f32-gemm.cc:90-97](), [bench/f32-igemm.cc:125-135]()

## Data Formats and Packing

To maximize performance, XNNPACK uses specialized memory layouts for weights and activations:

### Weight Packing

Before computation, weights are reorganized into optimized layouts:

```mermaid
graph LR
    subgraph "Original Weights"
        W["Weights Matrix<br>[K×N]"]
    end
    
    subgraph "Packed Weights"
        PW["Packed for SIMD<br>Processing"]
        
        KB1["K Block 1"] --> NB1["Nr Block 1"]
        KB1 --> NB2["Nr Block 2"]
        KB1 --> NBN["..."]
        
        KB2["K Block 2"] --> NB1
        KB2 --> NB2
        KB2 --> NBN
        
        KBN["..."] --> NB1
        KBN --> NB2
        KBN --> NBN
    end
    
    W -- "Pack Function<br>xnn_pack_f32_gemm_goi_w" --> PW
```

Packing functions like `xnn_pack_f32_gemm_goi_w` reorder weights to:
- Group columns for efficient SIMD processing
- Interleave elements for better cache utilization
- Add padding to ensure proper alignment
- Pre-compute certain values to reduce runtime overhead

### Indirection Buffers for IGEMM

IGEMM operations use indirection buffers to handle non-contiguous memory access patterns:

1. An indirection buffer contains pointers to input data
2. The microkernel follows these pointers to access input elements
3. This enables efficient implementation of operations like convolution

Sources: [test/gemm-microkernel-tester.cc:70-96](), [bench/f32-gemm.cc:69-73](), [bench/f32-igemm.cc:98-111]()

## Code Generation System

XNNPACK uses an extensive code generation system to produce optimized microkernels for different architectures and configurations:

```mermaid
flowchart TD
    TMPL["Template Files<br>.c.in, .S.in"] --> GEN["Generation Scripts<br>generate-f32-gemm.sh"]
    GEN --> IMPL["Generated Implementations<br>.c, .S files"]
    PARAM["Parameters<br>MR, NR, ACTIVATION,<br>ARCHITECTURE"] --> GEN
    TMPL2["Python Generation<br>generate-gemm-test.py"] --> TESTS["Test Code"]
    
    IMPL --> REG["Registration<br>in configs"]
    REG --> DISP["Runtime Dispatch"]
    
    HWDET["Hardware Detection"] --> DISP
    DISP --> RUN["Execution"]
```

### Code Generation Process

1. **Templates**: Base files with placeholders (e.g., `src/f32-gemm/scalar.c.in`)
2. **Generation Scripts**: Shell scripts that invoke code generators with specific parameters
3. **Parameters**: Values like MR, NR, activation function, architecture-specific optimizations
4. **Generated Code**: Specialized implementations for each configuration

This system allows XNNPACK to maintain hundreds of specialized microkernel variants without code duplication, ensuring:
- Consistent implementation across variants
- Architecture-specific optimizations
- Specialized code paths for different scenarios

Sources: [scripts/generate-f32-gemm.sh:1-116](), [scripts/generate-f32-igemm.sh:1-79](), [tools/generate-gemm-test.py:87-342]()

## Testing Infrastructure

XNNPACK includes a comprehensive testing infrastructure for microkernels to ensure correctness across architectures:

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        TESTER["GemmMicrokernelTester<br>Class"]
        PARAMS["Test Parameters<br>M, N, K, Strides"]
        GEN["Test Generation<br>create-gemm-test.py"]
        
        TESTER --> TEST["Test Methods"]
        PARAMS --> TEST
        GEN --> TESTCASES["Generated Test Cases"]
        TESTCASES --> TEST
    end
    
    TEST --> REF["Reference Implementation<br>Computation"]
    TEST --> OPT["Optimized Microkernel<br>Execution"]
    
    REF --> CMP["Compare Results"]
    OPT --> CMP
    
    CMP --> VALID["Validation"]
```

The `GemmMicrokernelTester` class provides:
- Parameterized tests for different input configurations
- Reference implementations for result verification
- Support for all microkernel types and data formats
- Tolerance handling for different numeric precision

Tests verify:
- Correctness for different tile sizes
- Handling of edge cases
- Performance optimizations
- Architecture-specific features

Sources: [test/gemm-microkernel-tester.h:216-355](), [test/gemm-microkernel-tester.cc:98-848](), [test/f32-gemm-minmax.cc:34-201]()

## Benchmarking System

XNNPACK includes a benchmarking system to measure and optimize microkernel performance:

```mermaid
flowchart TD
    subgraph "Benchmark System"
        BENCH["Benchmark Function"]
        PARAMS["Parameters<br>M, N, K, Strides"]
        DATA["Test Data Generation"]
        
        BENCH --> SETUP["Setup Phase"]
        PARAMS --> SETUP
        DATA --> SETUP
        
        SETUP --> LOOP["Measurement Loop"]
        LOOP --> TIMING["Performance Metrics"]
    end
    
    subgraph "Cache Control"
        PREFETCH["Prefetch Control"]
        BUFFERS["Circular Buffers"]
        
        PREFETCH --> LOOP
        BUFFERS --> LOOP
    end
    
    TIMING --> ANALYSIS["Performance Analysis"]
```

Key features of the benchmarking system:
- Measures performance in FLOPS (floating point operations per second)
- Controls cache state for consistent measurements
- Supports different microkernel configurations
- Enables comparison between different implementations

Sources: [bench/f32-gemm.cc:36-108](), [bench/f32-igemm.cc:26-148]()

## Architecture-Specific Optimizations

Microkernels are heavily optimized for different CPU architectures:

### ARM NEON

- Vector load/store operations (LD64, LD128)
- NEON SIMD instructions for parallel computation
- Architecture-specific tuning (Cortex-A53, A55, A73, A75)
- Use of FMA (Fused Multiply-Add) on supported processors
- Prefetching optimizations

### x86 SSE/AVX

- SSE, AVX, AVX2, AVX-512 vector instructions
- Different register widths (128-bit, 256-bit, 512-bit)
- FMA instructions when available
- Cache optimization techniques

### WebAssembly SIMD

- WebAssembly SIMD128 instruction set
- Load-splat and load-lane operations
- Platform-agnostic SIMD optimizations

### Other Architectures

- RISC-V Vector Extension
- Hexagon HVX (Digital Signal Processor)

Each architecture implementation is carefully tuned to:
- Maximize instruction-level parallelism
- Optimize register usage
- Minimize memory access latency
- Leverage specialized instructions

Sources: [scripts/generate-f32-gemm.sh:43-126](), [scripts/generate-f32-igemm.sh:48-73](), [test/f32-gemm-minmax.yaml:6-133]()

## Integration with Operators

Microkernels are integrated into higher-level operators through a carefully designed interface:

```mermaid
flowchart TD
    OP["Operator<br>(e.g., Convolution)"] --> PREP["Input Preparation<br>Packing, Indirection"]
    PREP --> LOOP["Tiling Loop<br>mr × nr blocks"]
    LOOP --> MK["Microkernel<br>Execution"]
    MK --> POST["Post-processing<br>Activation functions"]
    POST --> OUT["Output"]
    
    subgraph "Microkernel Interface"
        MKI["Function Pointer<br>xnn_*_ukernel_fn"]
        PARAMS["Operation Parameters<br>Dimensions, strides"]
        MEM["Memory Pointers<br>Input, weights, output"]
        
        MKI --- PARAMS
        MKI --- MEM
    end
    
    LOOP -.- MKI
```

The integration follows these steps:
1. **Preparation**: Data packing and arrangement
2. **Tiled Execution**: Loop over the output in blocks of size mr×nr
3. **Microkernel Invocation**: Call architecture-specific microkernels
4. **Post-processing**: Apply activation functions and other transformations

This abstraction allows the operator implementations to be architecture-agnostic while still benefiting from the highly optimized microkernels.

Sources: [bench/f32-gemm.cc:90-97](), [bench/f32-igemm.cc:125-135](), [test/gemm-microkernel-tester.cc:427-467]()

## Conclusion

The microkernel architecture is a fundamental component of XNNPACK that enables high-performance neural network computation across diverse hardware platforms. By combining:

1. Carefully designed tiling strategies
2. Architecture-specific SIMD optimizations 
3. Efficient memory access patterns
4. Code generation for specialization

XNNPACK achieves state-of-the-art performance while maintaining portability across platforms ranging from mobile devices to web browsers.

The microkernels serve as the computational foundation upon which the rest of XNNPACK is built, providing the low-level performance needed for efficient neural network inference.

---

