<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/RegisterTritonDialects.h](bin/RegisterTritonDialects.h)
- [docs/python-api/triton-semantics.rst](docs/python-api/triton-semantics.rst)
- [include/triton/Dialect/TritonGPU/IR/Dialect.h](include/triton/Dialect/TritonGPU/IR/Dialect.h)
- [include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h](include/triton/Dialect/TritonGPU/IR/LinearLayoutConversions.h)
- [include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td](include/triton/Dialect/TritonGPU/IR/TritonGPUAttrDefs.td)
- [include/triton/Dialect/TritonGPU/Transforms/Utility.h](include/triton/Dialect/TritonGPU/Transforms/Utility.h)
- [lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp](lib/Conversion/TritonGPUToLLVM/ElementwiseOpToLLVM.cpp)
- [lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp](lib/Conversion/TritonToTritonGPU/TritonToTritonGPUPass.cpp)
- [lib/Dialect/TritonGPU/IR/Dialect.cpp](lib/Dialect/TritonGPU/IR/Dialect.cpp)
- [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp](lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp](lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp)
- [lib/Dialect/TritonGPU/Transforms/Utility.cpp](lib/Dialect/TritonGPU/Transforms/Utility.cpp)
- [python/src/ir.cc](python/src/ir.cc)
- [python/test/unit/language/test_compile_errors.py](python/test/unit/language/test_compile_errors.py)
- [python/test/unit/language/test_core.py](python/test/unit/language/test_core.py)
- [python/test/unit/language/test_frontend.py](python/test/unit/language/test_frontend.py)
- [python/test/unit/runtime/test_cache.py](python/test/unit/runtime/test_cache.py)
- [python/triton/compiler/code_generator.py](python/triton/compiler/code_generator.py)
- [python/triton/compiler/compiler.py](python/triton/compiler/compiler.py)
- [python/triton/language/__init__.py](python/triton/language/__init__.py)
- [python/triton/language/core.py](python/triton/language/core.py)
- [python/triton/language/semantic.py](python/triton/language/semantic.py)
- [python/triton/runtime/interpreter.py](python/triton/runtime/interpreter.py)
- [python/triton/runtime/jit.py](python/triton/runtime/jit.py)
- [test/TritonGPU/combine.mlir](test/TritonGPU/combine.mlir)
- [third_party/amd/backend/compiler.py](third_party/amd/backend/compiler.py)
- [third_party/amd/include/TritonAMDGPUToLLVM/Passes.h](third_party/amd/include/TritonAMDGPUToLLVM/Passes.h)
- [third_party/amd/include/TritonAMDGPUToLLVM/Passes.td](third_party/amd/include/TritonAMDGPUToLLVM/Passes.td)
- [third_party/amd/include/TritonAMDGPUTransforms/Passes.h](third_party/amd/include/TritonAMDGPUTransforms/Passes.h)
- [third_party/amd/include/TritonAMDGPUTransforms/Passes.td](third_party/amd/include/TritonAMDGPUTransforms/Passes.td)
- [third_party/amd/lib/TritonAMDGPUToLLVM/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUToLLVM/CMakeLists.txt)
- [third_party/amd/lib/TritonAMDGPUToLLVM/PatternTritonGPUOpToLLVM.h](third_party/amd/lib/TritonAMDGPUToLLVM/PatternTritonGPUOpToLLVM.h)
- [third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp](third_party/amd/lib/TritonAMDGPUToLLVM/TritonGPUToLLVM.cpp)
- [third_party/amd/lib/TritonAMDGPUTransforms/CMakeLists.txt](third_party/amd/lib/TritonAMDGPUTransforms/CMakeLists.txt)
- [third_party/amd/python/triton_amd.cc](third_party/amd/python/triton_amd.cc)
- [unittest/Dialect/TritonGPU/DialectTest.cpp](unittest/Dialect/TritonGPU/DialectTest.cpp)
- [unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp](unittest/Dialect/TritonGPU/LinearLayoutConversionsTest.cpp)

</details>





This page provides definitions for codebase-specific terms, hardware-specific jargon, and architectural concepts used within the Triton compiler.

## IR Stages and Dialects

Triton uses a multi-stage compilation pipeline based on MLIR. Each stage lowers the abstraction level closer to the hardware.

| Stage | Name | Description |
| :--- | :--- | :--- |
| **TTIR** | Triton Dialect | The highest-level IR, directly generated from Python AST. Represents operations on infinite-precision tensors without hardware-specific layouts. [python/triton/compiler/code_generator.py:15-16]() |
| **TTGIR** | TritonGPU Dialect | Extends TTIR with **Layout Encoding Attributes**. This stage is where most optimizations (pipelining, coalescing, layout propagation) occur. [lib/Dialect/TritonGPU/IR/Dialect.cpp:14-18]() |
| **LLIR** | LLVM IR | The final software IR stage before being handed off to backend-specific assemblers (PTX for NVIDIA, GCN for AMD). [third_party/amd/backend/compiler.py:2-3]() |

### Compilation Data Flow
```mermaid
graph TD
    subgraph "Frontend"
        A["Python AST"] -- "CodeGenerator" --> B["TTIR (tt.load, tt.dot)"]
    end
    subgraph "Middle-end"
        B -- "TritonToTritonGPUPass" --> C["TTGIR (ttg.convert_layout)"]
        C -- "Optimization Passes" --> D["Optimized TTGIR"]
    end
    subgraph "Backend"
        D -- "TritonGPUToLLVM" --> E["LLVM IR"]
        E -- "NVPTX / AMDGPU" --> F["Binary (cubin / hsaco)"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
```
*Sources: [python/triton/compiler/code_generator.py:15-16](), [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-59](), [third_party/amd/backend/compiler.py:140-150]()*

---

## Layout Concepts

Layouts define how tensor elements are distributed across threads, warps, and memory.

*   **LinearLayout**: A canonical representation for layout conversions using a matrix-based mapping of input dimensions to output dimensions. It is the core abstraction for the `ttg.convert_layout` operation. [lib/Dialect/TritonGPU/IR/Dialect.cpp:46-59](), [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:10-12]()
*   **BlockedEncoding**: Distributes a tensor across a grid of threads. Defined by `sizePerThread`, `threadsPerWarp`, and `warpsPerCTA`. [test/TritonGPU/combine.mlir:3-4]()
*   **SwizzledShared**: A shared memory layout that applies a XOR-based swizzle pattern to avoid bank conflicts during matrix operand loading. [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:50-51]()
*   **DotOperand**: A specialized encoding for tensors that are used as inputs to a `tt.dot` operation, often matching the specific hardware requirements of MMA or MFMA instructions. [lib/Dialect/TritonGPU/IR/Dialect.cpp:96-97]()

---

## Hardware Terms

### General & NVIDIA
*   **CTA (Cooperative Thread Array)**: Equivalent to a CUDA Thread Block. Triton kernels can launch multiple CTAs per grid. [python/test/unit/language/test_core.py:69-70]()
*   **SM (Streaming Multiprocessor)**: The hardware unit that executes CTAs.
*   **TMA (Tensor Memory Accelerator)**: Hardware in NVIDIA Hopper (sm_90+) for asynchronous multidimensional memory copies between global and shared memory.
*   **TMEM (Tensor Memory)**: A specialized high-bandwidth memory buffer in NVIDIA Blackwell (sm_100+) used by the TCGen5 engine.
*   **mbarrier**: Hardware synchronization primitive used to track the completion of asynchronous TMA operations.
*   **WGMMA (Warp Group MMA)**: Large-scale matrix-multiply-accumulate instructions that operate at the warp-group level (128 threads) on Hopper GPUs.
*   **TCGen5**: Tensor Core Generation 5, a feature on NVIDIA Blackwell GPUs for accelerated matrix operations.

### AMD Specific
*   **MFMA / WMMA**: Matrix-fused-multiply-add instructions. MFMA is used on CDNA (gfx9) architectures, while WMMA is used on RDNA (gfx11/12). [python/test/unit/language/test_core.py:82-86]()
*   **LDS (Local Data Share)**: The AMD term for on-chip shared memory.
*   **HSACO**: The binary executable format for AMD GPU kernels. [third_party/amd/backend/compiler.py:167]()
*   **VGPR / SGPR**: Vector and Scalar General Purpose Registers.
*   **Buffer Ops**: AMD-specific memory operations for efficient data access.
*   **TDM (Tensor Data Movement)**: AMD-specific hardware features for efficient data movement, particularly on `gfx1250`.
*   **Block Pingpong**: A scheduling strategy on AMD GPUs to overlap memory loads and computation by alternating between two sets of buffers. [third_party/amd/backend/compiler.py:25-26]()
*   **CDNA**: AMD's architecture for data center GPUs (e.g., CDNA2, CDNA3, CDNA4). [python/test/unit/language/test_core.py:35-38]()
*   **RDNA**: AMD's architecture for consumer GPUs (e.g., RDNA3, RDNA4). [python/test/unit/language/test_core.py:39-41]()
*   **GFX1250**: The architecture identifier for AMD CDNA5 GPUs. [python/test/unit/language/test_core.py:42]()

---

## Compiler Concepts

*   **constexpr**: A value known at compile-time. In Triton, `tl.constexpr` allows for meta-programming, such as specialization and compile-time branching. [python/triton/language/core.py:143-146](), [python/triton/compiler/code_generator.py:60-61]()
*   **Specialization**: The process of generating a specific version of a kernel based on the values of `constexpr` arguments or the alignment/type of pointer arguments. [python/triton/runtime/jit.py:22-23]()
*   **Mangling**: The generation of unique strings for function names based on their argument types and `constexpr` values to prevent collisions in the kernel cache. [python/triton/compiler/code_generator.py:32-41]()
*   **CGA (Cooperative Grid Array)**: A mechanism for CTAs to communicate and synchronize across the entire grid. [lib/Dialect/TritonGPU/IR/LinearLayoutConversions.cpp:30]()

### Code Entity Mapping: Semantic Analysis
```mermaid
classDiagram
    class JITFunction {
        +fn: Callable
        +src: str
        +arg_names: List[str]
        +run(*args, **kwargs)
    }
    class TritonSemantic {
        +builder: ir.builder
        +to_tensor(x)
        +computation_type_impl(a_ty, b_ty)
    }
    class CodeGenerator {
        +visit_Module(node)
        +visit_BinOp(node)
        +scf_stack: List
    }
    JITFunction --> CodeGenerator : triggers
    CodeGenerator --> TritonSemantic : uses for MLIR creation
    TritonSemantic --> ir_builder : calls create_*
```
*Sources: [python/triton/runtime/jit.py:136-140](), [python/triton/compiler/code_generator.py:129-140](), [python/triton/language/semantic.py:26-34]()*

---

## Tools and Sanitizers

*   **Proton**: A lightweight profiling tool for Triton kernels.
*   **GSan (Global Sanitizer)**: A tool for detecting out-of-bounds accesses in global memory.
*   **ConSan (Control Flow Sanitizer)**: Detects divergent control flow issues that might lead to deadlocks or incorrect results in synchronized blocks. [third_party/amd/backend/compiler.py:70-71]()
*   **FpSan (Floating Point Sanitizer)**: Detects numerical issues like NaNs or Infs during kernel execution. [third_party/amd/backend/compiler.py:66-67]()
*   **triton_kernels**: A reference library of high-performance kernels (matmul, reduce, etc.) implemented in Triton.
*   **triton-to-gluon translator**: A tool for converting standard Triton kernels to the hardware-aware Gluon IR.

### Code Entity Mapping: Runtime and Backend
```mermaid
graph LR
    subgraph "Runtime"
        JIT["JITFunction (jit.py)"]
        Cache["CacheManager (cache.py)"]
    end
    subgraph "Compiler Backend"
        CUDAB["CUDABackend (nvidia/compiler.py)"]
        HIPB["HIPBackend (amd/compiler.py)"]
    end
    JIT --> Cache
    JIT -- "compile" --> CUDAB
    JIT -- "compile" --> HIPB
    CUDAB -- "ptxas" --> Bin["Binary (cubin)"]
    HIPB -- "llvm" --> HSACO["Binary (hsaco)"]
```
*Sources: [python/triton/runtime/jit.py:15-23](), [third_party/amd/backend/compiler.py:149]()*