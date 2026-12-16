<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page Sanitizers: ConSan, FpSan, and GSan · fetched 2026-11-19 -->

# Sanitizers: ConSan, FpSan, and GSan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/programming-guide/chapter-3/fpsan.rst](docs/programming-guide/chapter-3/fpsan.rst)
- [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h](include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h)
- [include/triton/Dialect/TritonInstrument/IR/TritonInstrument.md](include/triton/Dialect/TritonInstrument/IR/TritonInstrument.md)
- [include/triton/Dialect/TritonInstrument/IR/TritonInstrumentOps.td](include/triton/Dialect/TritonInstrument/IR/TritonInstrumentOps.td)
- [include/triton/Dialect/TritonInstrument/IR/Utility.h](include/triton/Dialect/TritonInstrument/IR/Utility.h)
- [include/triton/Dialect/TritonInstrument/Transforms/ConSanTargetHooks.h](include/triton/Dialect/TritonInstrument/Transforms/ConSanTargetHooks.h)
- [include/triton/Dialect/TritonInstrument/Transforms/Passes.td](include/triton/Dialect/TritonInstrument/Transforms/Passes.td)
- [lib/Conversion/TritonInstrumentToLLVM/FpSanToLLVM.cpp](lib/Conversion/TritonInstrumentToLLVM/FpSanToLLVM.cpp)
- [lib/Conversion/TritonInstrumentToLLVM/GSanToLLVM.cpp](lib/Conversion/TritonInstrumentToLLVM/GSanToLLVM.cpp)
- [lib/Conversion/TritonInstrumentToLLVM/InstrumentationToLLVM.cpp](lib/Conversion/TritonInstrumentToLLVM/InstrumentationToLLVM.cpp)
- [lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp](lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp)
- [lib/Dialect/TritonInstrument/IR/Utility.cpp](lib/Dialect/TritonInstrument/IR/Utility.cpp)
- [lib/Dialect/TritonInstrument/Transforms/CMakeLists.txt](lib/Dialect/TritonInstrument/Transforms/CMakeLists.txt)
- [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp](lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp)
- [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp](lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp)
- [lib/Dialect/TritonInstrument/Transforms/GlobalSanitizer.cpp](lib/Dialect/TritonInstrument/Transforms/GlobalSanitizer.cpp)
- [lib/Dialect/TritonNvidiaGPU/IR/TensorMemoryUtils.cpp](lib/Dialect/TritonNvidiaGPU/IR/TensorMemoryUtils.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/CheckMatmulTwoCTAs.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/CheckMatmulTwoCTAs.cpp)
- [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp](lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp)
- [python/examples/gluon/05-moe-bmm1-fused-gather.py](python/examples/gluon/05-moe-bmm1-fused-gather.py)
- [python/examples/gluon/06-overlapping-accumulator.py](python/examples/gluon/06-overlapping-accumulator.py)
- [python/test/gluon/test_consan.py](python/test/gluon/test_consan.py)
- [python/test/gluon/test_fpsan.py](python/test/gluon/test_fpsan.py)
- [python/test/gsan/test_allocator.py](python/test/gsan/test_allocator.py)
- [python/test/gsan/test_gsan.py](python/test/gsan/test_gsan.py)
- [python/test/gsan/test_gsan_failures.py](python/test/gsan/test_gsan_failures.py)
- [python/test/gsan/test_symmetric_memory.py](python/test/gsan/test_symmetric_memory.py)
- [python/test/gsan/test_utils.py](python/test/gsan/test_utils.py)
- [python/triton/experimental/gsan/__init__.py](python/triton/experimental/gsan/__init__.py)
- [python/triton/experimental/gsan/_allocator.py](python/triton/experimental/gsan/_allocator.py)
- [python/triton/experimental/gsan/_stream_sync.py](python/triton/experimental/gsan/_stream_sync.py)
- [python/triton/experimental/gsan/_utils.py](python/triton/experimental/gsan/_utils.py)
- [python/triton/experimental/gsan/src/GSan.h](python/triton/experimental/gsan/src/GSan.h)
- [python/triton/experimental/gsan/src/GSanAllocator.cc](python/triton/experimental/gsan/src/GSanAllocator.cc)
- [python/triton/experimental/gsan/src/GSanLibrary.cu](python/triton/experimental/gsan/src/GSanLibrary.cu)
- [python/triton/experimental/gsan/src/gsan_testing.cc](python/triton/experimental/gsan/src/gsan_testing.cc)
- [python/triton/experimental/gsan/symmetric_memory.py](python/triton/experimental/gsan/symmetric_memory.py)
- [test/Conversion/atomic_ldst.mlir](test/Conversion/atomic_ldst.mlir)
- [test/Conversion/tritongpu_to_llvm_gsan.mlir](test/Conversion/tritongpu_to_llvm_gsan.mlir)
- [test/Conversion/tritoninstrument_to_llvm.mlir](test/Conversion/tritoninstrument_to_llvm.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-mfma-decompose-scaled-dot.mlir](test/TritonGPU/amd/accelerate-amd-matmul-mfma-decompose-scaled-dot.mlir)
- [test/TritonGPU/amd/accelerate-amd-matmul-wmma-gfx1250.mlir](test/TritonGPU/amd/accelerate-amd-matmul-wmma-gfx1250.mlir)
- [test/TritonGPU/amd/amd-consan.mlir](test/TritonGPU/amd/amd-consan.mlir)
- [test/TritonGPU/amd/amd-fpsan.mlir](test/TritonGPU/amd/amd-fpsan.mlir)
- [test/TritonGPU/consan.mlir](test/TritonGPU/consan.mlir)
- [test/TritonGPU/fpsan.mlir](test/TritonGPU/fpsan.mlir)
- [test/TritonGPU/gsan.mlir](test/TritonGPU/gsan.mlir)
- [test/TritonGPU/nvidia-fpsan.mlir](test/TritonGPU/nvidia-fpsan.mlir)
- [third_party/amd/lib/TritonAMDGPUTransforms/FpSanitizer.cpp](third_party/amd/lib/TritonAMDGPUTransforms/FpSanitizer.cpp)

</details>



This page documents the TritonInstrument dialect and its associated sanitizer passes: the Concurrency Sanitizer (ConSan), the Floating-Point Sanitizer (FpSan), and the Global Memory Sanitizer (GSan). These tools are designed to help developers identify and debug common issues in GPU kernels, such as data races, floating-point inaccuracies, and memory errors.

## TritonInstrument Dialect

The TritonInstrument dialect provides operations and attributes specifically for instrumentation purposes. These operations are inserted into the MLIR IR by the sanitizer passes to track and verify program behavior at runtime.

Sources:
* [include/triton/Dialect/TritonInstrument/IR/TritonInstrumentOps.td]()
* [include/triton/Dialect/TritonInstrument/IR/TritonInstrument.md]()

## Concurrency Sanitizer (ConSan)

The Concurrency Sanitizer (ConSan) is designed to detect data races and other concurrency-related issues in Triton GPU kernels. It instruments shared memory accesses and barrier operations to verify correct synchronization and visibility.

### ConSan Architecture and Data Flow

ConSan operates by inserting instrumentation calls around memory accesses and synchronization primitives. It tracks the "visibility" of writes and reads across threads and CTAs (Cooperative Thread Arrays) to ensure that memory operations are correctly ordered and synchronized.

The core idea is to maintain state for each memory region, indicating which threads have written to it and which threads have read from it. When a thread performs a memory operation, ConSan checks this state against expected visibility rules. If a violation is detected (e.g., a thread reads data that hasn't been "published" by a writer, or multiple threads write to the same location without proper synchronization), an assertion is triggered.

ConSan uses a `FunctionBuilder` to create helper functions for instrumentation. These functions are called from the instrumented kernel to perform checks and update state.

```mermaid
graph TD
    A[Triton MLIR Module] --> B{TritonInstrumentPrepareConSanCaptures Pass};
    B --> C{ConcurrencySanitizer Pass};
    C --> D[Instrumented MLIR Module];

    subgraph ConSan Pass
        C1[Identify Memory Accesses] --> C2[Identify Barrier Operations];
        C2 --> C3[Allocate Global Scratch Memory for State];
        C3 --> C4[Insert Instrumentation Calls];
        C4 --> C5[Generate Helper Functions];
    end

    subgraph Runtime Checks
        R1[Instrumented Load/Store] --> R2{Check Write Visibility};
        R1 --> R3{Check Read Visibility};
        R2 -- Violation --> R4[Trigger Assertion];
        R3 -- Violation --> R4;
        R5[Instrumented Barrier] --> R6{Update Barrier State};
        R6 --> R7{Check for Deadlock};
        R7 -- Deadlock --> R4;
    end

    D --> R1;
    D --> R5;
```
**Diagram 1: Concurrency Sanitizer Data Flow**

Sources:
* [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:1-178]()
* [lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp:1-188]()
* [include/triton/Dialect/TritonInstrument/IR/Utility.h:1-170]()
* [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:1-76]()

### Key Components

*   **`ConcurrencySanitizer.cpp`**: This file contains the main implementation of the Concurrency Sanitizer pass. It walks the MLIR module, identifies memory operations (`tt.load`, `tt.store`), and synchronization primitives (`ttng.init_barrier`, `ttng.wait_barrier`, `ttng.inval_barrier`, `ttng.cluster_barrier`), and inserts instrumentation calls.
    *   `isTensorCoreOp(Operation *op)`: Checks if an operation is a Tensor Core operation, which might have special synchronization requirements. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:81-83]()
    *   `maybeGetPartitionIdx(Operation *op)`: Determines the warp specialization partition index for an operation. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:86-94]()
    *   `getCurrentThread(...)`: Calculates a unique thread identifier based on warp specialization partition and thread class (TMA, TC, CLC). [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:96-118]()
    *   `getThreadPeersMask(...)`: Generates a bitmask representing peer threads for a given thread. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:128-140]()
    *   `createBufferStateMask(...)`: Creates a mask for buffer state based on memory type and candidates. [lib/Dialect/TritonInstrument/Transforms/ConcurrencySanitizer.cpp:167-178]()
*   **`ConSanTargetHooks.h` / `ConSanNVIDIA.cpp`**: These files define an interface (`ConSanTargetHooks`) for target-specific ConSan instrumentation. The NVIDIA implementation (`NVIDIAConSanHooks`) provides details on how to instrument NVIDIA-specific operations like TMA, CLC, and mbarrier.
    *   `isTMAOp(Operation *op)`: Checks if an operation is a TMA (Tensor Memory Accelerator) operation. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:43-45]()
    *   `isCLCOp(Operation *op)`: Checks if an operation is a CLC (Cluster Launch Control) operation. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:47-49]()
    *   `getBarrierInitInfo(Operation *op)`: Extracts information for barrier initialization. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:51-61]()
    *   `getBarrierWaitInfo(Operation *op)`: Extracts information for barrier wait operations. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:63-68]()
    *   `getIssuerCTAPred(ImplicitLocOpBuilder &b, Operation *op)`: Determines the predicate for the CTA that issues an operation, used for broadcast masks. [lib/Dialect/TritonNvidiaGPU/Transforms/ConSanNVIDIA.cpp:103-146]()
*   **`FunctionBuilder.h` / `FunctionBuilder.cpp`**: This utility class helps in generating the instrumentation helper functions. It provides methods to create calls to functions like `fill_global_tensor`, `verify_write_visibility`, `set_waiting`, etc.
    *   `mangleType(Type t)`: Generates a mangled string representation of an MLIR type, used for function naming. [lib/Dialect/TritonInstrument/IR/FunctionBuilder.cpp:28-49]()
    *   `ManglingArgs`: A helper class for constructing mangled function names. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:27-71]()
    *   `createFillGlobalTensorCall(...)`: Creates a call to a helper function that fills a global tensor with a scalar value. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:83-85]()
    *   `createVerifyLocalScatterDestinationsCall(...)`: Verifies local scatter destinations. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:87-90]()
    *   `createSetWaitingCall(...)`: Marks a base thread as waiting on a barrier. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:92-94]()
    *   `createClusterBarrierRendezvousCall(...)`: Models a cluster barrier as a virtual entry in ConSan barrier tables. [include/triton/Dialect/TritonInstrument/IR/FunctionBuilder.h:105-115]()
*   **`Utility.h` / `Utility.cpp`**: Provides common utility functions for ConSan, such as creating scratch memory allocations and estimating capture counts.
    *   `estimateConSanCaptureCount(...)`: Estimates the number of `WarpSpecialize` captures required by ConSan. [include/triton/Dialect/TritonInstrument/IR/Utility.h:55-77]()
    *   `createThirdPartyScratchAlloc(...)`: Allocates global scratch memory for instrumentation state. [include/triton/Dialect/TritonInstrument/IR/Utility.h:90-93]()
    *   `createInitStateTensor(...)`: Creates and initializes a tensor in global scratch memory. [lib/Dialect/TritonInstrument/IR/Utility.cpp:83-116]()
    *   `AuxDataMap`: Stores auxiliary data for ConSan, including thread layout information and mappings from regions to instrumentation values. [include/triton/Dialect/TritonInstrument/IR/Utility.h:146-170]()

### ConSan in Action

The `test/TritonGPU/consan.mlir` file demonstrates how ConSan instruments a simple kernel with local allocations and calls.
For example, a `ttg.local_alloc` operation will be preceded by `ttg.global_scratch_alloc` calls to set up the necessary tracking buffers.
The `tt.func public @single_local_alloc()` example shows the insertion of `ttg.global_scratch_alloc` and `fill_global_tensor` calls for `WRITE_VISIBILITY_GLOB`, `READ_VISIBILITY_GLOB`, `WRITE_TRACKING_GLOB`, and `READ_TRACKING_GLOB`. [test/TritonGPU/consan.mlir:21-31]()

The `test/gluon/test_consan.py` file contains Python tests for ConSan, including scenarios that are expected to fail due to concurrency issues.
For instance, `test_cache_miss_knob` and `test_cache_miss_env` verify that a kernel with a data race (double `async_load` without proper `wait_group`) fails when ConSan is enabled. [python/test/gluon/test_consan.py:134-159]()

Sources:
* [test/TritonGPU/consan.mlir:21-31]()
* [python/test/gluon/test_consan.py:134-159]()

## Floating-Point Sanitizer (FpSan)

The Floating-Point Sanitizer (FpSan) is designed to detect and diagnose floating-point inaccuracies and non-determinism. It works by replacing floating-point operations with instrumented versions that track additional "payload" bits alongside the numerical value. These payload bits encode information about the origin and transformations of the floating-point numbers, allowing FpSan to identify when precision is lost or when non-deterministic behavior occurs.

### FpSan Architecture and Data Flow

FpSan transforms floating-point types into integer types of a larger bitwidth. For example, `f32` might become `i64`. The lower bits of this integer store the original floating-point value (bit-casted to an integer), while the higher bits store the "payload" information. When a floating-point operation is encountered, FpSan:
1.  **Unembeds**: Extracts the payload and the original floating-point bits.
2.  **Performs Operation**: Executes the floating-point operation on the original bits.
3.  **Mixes Payload**: Updates the payload based on the operation and its inputs.
4.  **Embeds**: Combines the result and the new payload back into the larger integer type.

This process allows FpSan to track the "taint" of floating-point values and report issues like:
*   **Loss of precision**: When a high-precision value is cast to a lower-precision type.
*   **Non-determinism**: When the payload indicates that the value's origin is ambiguous or has been affected by non-deterministic operations.

```mermaid
graph TD
    A[Triton MLIR Module] --> B{FpSanitizer Pass};
    B --> C[Instrumented MLIR Module];

    subgraph FpSan Pass
        B1[Identify Floating-Point Operations] --> B2[Replace FP Types with Instrumented Types];
        B2 --> B3[Insert Embed/Unembed Operations];
        B3 --> B4[Instrument Arithmetic Operations];
        B4 --> B5[Instrument Casts and Conversions];
    end

    subgraph Instrumented FP Operation (e.g., `arith.addf`)
        I1[Input Value (Instrumented Type)] --> I2[tti.experimental_fpsan_unembed];
        I2 --> I3[Original FP Bits];
        I2 --> I4[Payload Bits];
        I3 --> I5[Original FP Operation (e.g., `arith.addf`)];
        I5 --> I6[Result FP Bits];
        I4 --> I7[Payload Mixing Logic];
        I7 --> I8[New Payload Bits];
        I6 --> I9[tti.experimental_fpsan_embed];
        I8 --> I9;
        I9 --> I10[Output Value (Instrumented Type)];
    end

    C --> I1;
```
**Diagram 2: Floating-Point Sanitizer Data Flow**

Sources:
* [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:1-185]()
* [python/test/gluon/test_fpsan.py:1-176]()

### Key Components

*   **`FpSanitizer.cpp`**: This file contains the main implementation of the Floating-Point Sanitizer pass. It defines patterns to rewrite floating-point operations (`arith.addf`, `arith.mulf`, `tt.dot`, `ttng.packed_arith`, etc.) into their instrumented equivalents.
    *   `isFloatLike(Type ty)`: Checks if a type is a floating-point type. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:33]()
    *   `getMmaEmulationTileShape(...)`: Determines the tile shape for MMA emulation, which is relevant for instrumenting dot products. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:78-104]()
    *   `createGlobalScratchBarrier(...)`: Creates a global scratch barrier, used for synchronization in some instrumentation scenarios. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:106-114]()
    *   `UnaryOpId`: Enum for identifying unary floating-point operations. [lib/Dialect/TritonInstrument/Transforms/FpSanitizer.cpp:125-138]()
*   **`test_fpsan.py`**: This Python test file contains various tests for FpSan, including:
    *   `_mix_float_bits_to_payload_u64` and `_unmix_payload_u64_to_float_bits`: Functions that simulate the embedding and unembedding of payload bits into floating-point values. These are crucial for verifying the correctness of the FpSan logic. [python/test/gluon/test_fpsan.py:93-114]()
    *   `test_float_payload_common_constant_valuation`: Tests the payload mixing for common floating-point constants. [python/test/gluon/test_fpsan.py:137-142]()
    *   `test_float_payload_upcast_downcast_identity`: Verifies that payload bits are preserved correctly during upcasting and downcasting. [python/test/gluon/test_fpsan.py:167-175]()

### FpSan in Action

The `test/TritonGPU/fpsan.mlir` file shows examples of how FpSan transforms MLIR code.
For example, a simple `arith.addf` operation is replaced with `tti.experimental_fpsan_embed`, `arith.addi` (on the payload), and `tti.experimental_fpsan_unembed` calls. [test/TritonGPU/fpsan.mlir:18-21]()
Similarly, `tt.dot` operations are replaced with `scf.for` loops and `ttg.convert_layout` operations, indicating an emulation strategy. [test/TritonGPU/fpsan.mlir:35-41]()
`ttng.packed_arith` operations are also rewritten to use `tti.experimental_fpsan_embed` and `arith.addi`/`arith.muli` on the payload. [test/TritonGPU/fpsan.mlir:57-65]()

Sources:
* [test/TritonGPU/fpsan.mlir:18-21]()
* [test/TritonGPU/fpsan.mlir:35-41]()
* [test/TritonGPU/fpsan.mlir:57-65]()

## Global Memory Sanitizer (GSan)

The Global Memory Sanitizer (GSan) is a runtime tool designed to detect memory errors in global memory accesses, such as out-of-bounds accesses, use-after-free, and double-free. It achieves this by instrumenting memory allocations and accesses, maintaining metadata about allocated memory regions, and performing checks at runtime.

### GSan Architecture and Data Flow

GSan consists of two main parts:
1.  **Compiler Pass**: Instruments memory allocation and access operations in the Triton MLIR. This involves replacing `tt.alloc` and `tt.free` with GSan-specific allocation/deallocation calls and wrapping `tt.load` and `tt.store` with bounds checking logic.
2.  **Runtime Library**: Provides the actual memory management and checking functions. This library intercepts memory requests, allocates extra memory for metadata (redzones), and performs checks during memory operations.

When a `tt.alloc` is encountered, GSan allocates a larger block of memory than requested, including "redzones" before and after the user-requested buffer. These redzones are filled with a magic value. When a `tt.load` or `tt.store` occurs, GSan checks if the access falls within the allocated buffer and does not touch the redzones. If a redzone is corrupted or an access is out-of-bounds, an error is reported.

```mermaid
graph TD
    A[Triton MLIR Module] --> B{GlobalSanitizer Pass};
    B --> C[Instrumented MLIR Module];

    subgraph GSan Pass
        B1[Identify Memory Allocations] --> B2[Replace `tt.alloc`/`tt.free` with GSan Calls];
        B2 --> B3[Identify Memory Accesses] --> B4[Insert Bounds Checking Logic];
    end

    subgraph GSan Runtime Library
        R1[GSan Allocator (`GSanAllocator.cc`)] --> R2[Allocate Memory with Redzones];
        R2 --> R3[Store Metadata (Size, State)];
        R4[GSan Access Check] --> R5{Check Bounds};
        R5 -- Out-of-Bounds --> R6[Report Error];
        R5 -- Redzone Corruption --> R6;
        R7[GSan Deallocator] --> R8[Check Redzones on Free];
        R8 -- Corruption --> R6;
        R8 --> R9[Mark Memory as Freed];
    end

    C -- `tt.alloc` --> R1;
    C -- `tt.load`/`tt.store` --> R4;
    C -- `tt.free` --> R7;
```
**Diagram 3: Global Memory Sanitizer Data Flow**

Sources:
* [lib/Dialect/TritonInstrument/Transforms/GlobalSanitizer.cpp]()
* [python/triton/experimental/gsan/src/GSanAllocator.cc]()
* [python/triton/experimental/gsan/src/GSanLibrary.cu]()

### Key Components

*   **`GlobalSanitizer.cpp`**: This file implements the MLIR pass that instruments global memory operations. It rewrites `tt.alloc`, `tt.free`, `tt.load`, and `tt.store` operations to interact with the GSan runtime.
*   **`GSanAllocator.cc`**: This C++ file implements the core GSan allocator logic. It manages memory allocations, inserts redzones, and stores metadata about each allocated block.
    *   `GSanAllocator::allocate(...)`: Allocates memory, including redzones, and initializes metadata. [python/triton/experimental/gsan/src/GSanAllocator.cc]()
    *   `GSanAllocator::free(...)`: Deallocates memory, performs redzone checks, and updates metadata. [python/triton/experimental/gsan/src/GSanAllocator.cc]()
*   **`GSanLibrary.cu`**: This CUDA C++ file contains the device-side runtime functions for GSan, including the actual bounds checking logic that is called from the instrumented kernels.
    *   `__gsan_check_load(...)`: Device-side function to check memory bounds before a load. [python/triton/experimental/gsan/src/GSanLibrary.cu]()
    *   `__gsan_check_store(...)`: Device-side function to check memory bounds before a store. [python/triton/experimental/gsan/src/GSanLibrary.cu]()
*   **`test_gsan.py`**: This Python test file contains tests for GSan, verifying its ability to detect various memory errors.
    *   `test_gsan_oob_load_failure`: Tests for out-of-bounds load detection. [python/test/gsan/test_gsan.py]()
    *   `test_gsan_oob_store_failure`: Tests for out-of-bounds store detection. [python/test/gsan/test_gsan.py]()
    *   `test_gsan_use_after_free_failure`: Tests for use-after-free detection. [python/test/gsan/test_gsan.py]()
    *   `test_gsan_double_free_failure`: Tests for double-free detection. [python/test/gsan/test_gsan.py]()

### GSan in Action

The `test/TritonGPU/gsan.mlir` file shows how GSan instruments a kernel.
For example, a `tt.alloc` operation will be replaced by a call to a GSan allocation function, and `tt.load`/`tt.store` operations will be wrapped with GSan checking calls.

Sources:
* [test/TritonGPU/gsan.mlir]()
* [python/test/gsan/test_gsan.py]()

---

