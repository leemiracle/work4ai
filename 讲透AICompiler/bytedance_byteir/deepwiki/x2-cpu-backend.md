<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page CPU Backend · fetched 2026-11-17 -->

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/README.md](compiler/README.md)
- [compiler/include/byteir-c/Translation.h](compiler/include/byteir-c/Translation.h)
- [compiler/include/byteir/Dialect/SCF/Util/Util.h](compiler/include/byteir/Dialect/SCF/Util/Util.h)
- [compiler/include/byteir/Utils/ModuleUtils.h](compiler/include/byteir/Utils/ModuleUtils.h)
- [compiler/lib/CAPI/Translation.cpp](compiler/lib/CAPI/Translation.cpp)
- [compiler/lib/Utils/ModuleUtils.cpp](compiler/lib/Utils/ModuleUtils.cpp)
- [compiler/python/ByteIRModules.cpp](compiler/python/ByteIRModules.cpp)
- [compiler/python/byteir/__init__.py](compiler/python/byteir/__init__.py)
- [compiler/python/byteir/compile.py](compiler/python/byteir/compile.py)
- [compiler/python/byteir/dialects/cat/ir_processor.py](compiler/python/byteir/dialects/cat/ir_processor.py)
- [compiler/python/byteir/tools/compiler.py](compiler/python/byteir/tools/compiler.py)
- [compiler/python/byteir/utils.py](compiler/python/byteir/utils.py)
- [compiler/python/test/api/test_py_api.py](compiler/python/test/api/test_py_api.py)
- [compiler/test/Utils/testMergeTwoModulesCase2.mlir](compiler/test/Utils/testMergeTwoModulesCase2.mlir)
- [compiler/test/Utils/testMergeTwoModulesCase2_1.mlir](compiler/test/Utils/testMergeTwoModulesCase2_1.mlir)
- [runtime/README.md](runtime/README.md)
- [runtime/python/brt/backend.py](runtime/python/brt/backend.py)
- [tests/numerical_test/execute.py](tests/numerical_test/execute.py)
- [tests/numerical_test/main.py](tests/numerical_test/main.py)

</details>



## Purpose and Scope

The CPU Backend is responsible for compiling MHLO/StableHLO models to executable code for x86_64 and aarch64 CPU architectures. This document covers the compilation pipeline, pass sequence, LLVM code generation, and runtime integration specific to CPU targets. For GPU compilation, see [CUDA Backend](#4.1.1). For information about the Byre runtime dialect and execution, see [Byre Dialect](#4.2.2) and [BRT Execution Engine](#5.1).

## Compilation Overview

The CPU backend transforms MHLO/StableHLO operations through a series of MLIR dialect lowerings, ultimately generating LLVM bitcode that can be executed by the ByteIR Runtime (BRT). Unlike the CUDA backend, the CPU path does not require device-specific kernel generation (no PTX) and uses a simplified host-centric compilation strategy.

### CPU Backend Registration

The CPU compilation backend is registered in the compiler with the target identifier `"cpu"` and device identifier `"cpu"`. The main compilation function `_compile_cpu` is decorated with the `@register_byteir_compiler_backend` decorator.

```mermaid
graph TB
    subgraph "Frontend Output"
        MHLO["MHLO/StableHLO Module"]
    end
    
    subgraph "CPU Compilation Pipeline"
        HLO_GRAPH["hlo-graph-opt<br/>Canonicalization<br/>Shape Analysis"]
        HLO_FUSION["hlo-fusion-opt<br/>Elementwise Fusion<br/>Reduction Fusion"]
        LINALG_TENSOR["linalg-tensor-opt<br/>Tiling<br/>Vectorization"]
        BYRE_TENSOR["byre-tensor-opt<br/>Device Clustering"]
        BUFFERIZE["byteir-bufferize-opt<br/>Tensor → MemRef"]
        LINALG_MEMREF["linalg-memref-opt<br/>Memory Opts"]
        SCF_OPT["scf-opt<br/>Loop Optimization"]
        HOST_OPT["host-opt<br/>CPU-specific opts<br/>Kernel extraction"]
        SET_SPACE["set-op-space<br/>set-arg-space<br/>Mark CPU space"]
        BYRE_OPT["byre-opt<br/>Finalize Byre IR"]
    end
    
    subgraph "LLVM Generation"
        TO_LLVM["to-llvm<br/>MLIR → LLVM Dialect"]
        LLVM_BC["translate_to_llvmbc<br/>Generate .ll.bc"]
        LLVM_IR["translate_to_llvmir<br/>Generate .ll"]
    end
    
    subgraph "Output Artifacts"
        HOST_MLIR["Host ByRE MLIR<br/>{prefix}.mlir"]
        BC_FILE["LLVM Bitcode<br/>{prefix}.kernel.ll.bc"]
        IR_FILE["LLVM IR<br/>{prefix}.kernel.ll"]
    end
    
    MHLO --> HLO_GRAPH
    HLO_GRAPH --> HLO_FUSION
    HLO_FUSION --> LINALG_TENSOR
    LINALG_TENSOR --> BYRE_TENSOR
    BYRE_TENSOR --> BUFFERIZE
    BUFFERIZE --> LINALG_MEMREF
    LINALG_MEMREF --> SCF_OPT
    SCF_OPT --> HOST_OPT
    HOST_OPT --> SET_SPACE
    SET_SPACE --> BYRE_OPT
    
    BYRE_OPT --> TO_LLVM
    TO_LLVM --> LLVM_BC
    TO_LLVM --> LLVM_IR
    
    BYRE_OPT --> HOST_MLIR
    LLVM_BC --> BC_FILE
    LLVM_IR --> IR_FILE
```

**Sources:** [compiler/python/byteir/compile.py:405-489]()

## Compilation Pipeline Stages

The CPU backend compilation is invoked through the `compile` or `compile_from_string` functions in the ByteIR Python API. The pipeline is implemented in the `_compile_cpu` function.

### High-Level Graph Optimization

The first stage performs high-level MHLO optimizations including canonicalization, constant folding, and shape inference.

**Pass:** `hlo-graph-opt`

**Options:**
- `entry-func`: Specifies the entry function name (default: `"main"`)
- `target`: Set to `"cpu"`

This pass prepares the MHLO IR for fusion by applying graph-level transformations.

**Sources:** [compiler/python/byteir/compile.py:427-429]()

### Fusion Optimization

The fusion pass identifies patterns for operation fusion, particularly elementwise operations and reductions. For CPU, the pass uses target-specific fusion strategies.

**Pass:** `hlo-fusion-opt`

**Options:**
- `entry-func`: Entry function name
- `target`: `"cpu"`
- `outline-single-elemwise-op`: Outlines single elementwise operations

CPU-specific fusion is more conservative than GPU fusion, focusing on operations that benefit from cache locality and vectorization.

**Sources:** [compiler/python/byteir/compile.py:430-432]()

### Linalg Tensor Optimization

Converts MHLO operations to Linalg dialect operations on tensors, applies tiling strategies, and prepares for vectorization. CPU-specific optimizations consider cache sizes and vector instruction sets.

**Pass:** `linalg-tensor-opt`

**Options:**
- `target`: `"cpu"`
- `arch`: CPU architecture string (e.g., `"x86_64"`, `"aarch64"`)

The architecture parameter enables architecture-specific optimizations such as AVX2/AVX512 for x86_64 or NEON for aarch64.

**Sources:** [compiler/python/byteir/compile.py:433-435]()

### Byre Tensor Optimization

Groups operations into device-specific compute regions and prepares for bufferization.

**Pass:** `byre-tensor-opt`

**Options:**
- `append-arg-types`: Appends argument type information
- `entry-func`: Entry function name

This pass marks CPU-specific compute regions and handles argument type metadata.

**Sources:** [compiler/python/byteir/compile.py:436-438]()

### Bufferization

Converts tensor operations to buffer (MemRef) operations. This transformation is critical for CPU execution as it makes memory access patterns explicit.

**Pass:** `byteir-bufferize-opt`

The bufferization strategy for CPU aims to minimize memory copies and maximize data reuse in CPU cache hierarchies.

**Sources:** [compiler/python/byteir/compile.py:439-441]()

### MemRef Optimization

Optimizes buffer access patterns, eliminates redundant copies, and performs alias analysis. CPU-specific optimizations focus on:
- Minimizing cache misses
- Eliminating unnecessary copies
- Optimizing memory layouts for vectorization

**Pass:** `linalg-memref-opt`

**Sources:** [compiler/python/byteir/compile.py:442-444]()

### Control Flow Optimization

Optimizes SCF (Structured Control Flow) dialect operations, including loop transformations, parallelization hints, and control flow simplification.

**Pass:** `scf-opt`

For CPU targets, this pass may apply loop unrolling, vectorization, and other transformations that improve instruction-level parallelism.

**Sources:** [compiler/python/byteir/compile.py:445-447]()

## Host-Specific Optimization and Code Generation

The `host-opt` pass is CPU-backend specific and performs the critical task of extracting compute kernels into separate functions and preparing them for LLVM translation.

### Host Optimization Pass

**Pass:** `host-opt`

**Options:**
- `file-name`: Specifies the output LLVM bitcode filename (e.g., `"{prefix}.kernel.ll.bc"`)

This pass:
1. Identifies compute-intensive regions suitable for separate compilation
2. Extracts these regions into standalone functions
3. Prepares the module for LLVM lowering
4. Sets up the infrastructure for CPU kernel execution

**Sources:** [compiler/python/byteir/compile.py:449-451]()

### Space Assignment

After host optimization, operations and arguments are marked with the CPU execution space. This distinguishes CPU operations from potential GPU operations in mixed-device scenarios.

**Passes:**
- `set-op-space`: Marks operations with space attribute `"cpu"`
- `set-arg-space`: Marks function arguments with space attribute `"cpu"`

**Options:**
- `entry-func`: Entry function name
- `space`: Set to `"cpu"`
- `all-space`: Set to `"cpu"` for arguments

**Sources:** [compiler/python/byteir/compile.py:452-456]()

### Byre Optimization

Finalizes the Byre dialect representation, performing canonicalization and preparing for serialization.

**Pass:** `byre-opt`

**Options:**
- `append-arg-types`: Ensures argument types are included
- `entry-func`: Entry function name

**Sources:** [compiler/python/byteir/compile.py:458-460]()

## LLVM Translation and Bitcode Generation

The CPU backend generates two LLVM artifacts: LLVM bitcode (binary format) and LLVM IR (text format). These are created by translating the MLIR module to LLVM dialect and then exporting.

```mermaid
graph LR
    subgraph "MLIR Module"
        BYRE_MODULE["Byre Module<br/>(MemRef operations)"]
    end
    
    subgraph "LLVM Translation"
        TO_LLVM_PASS["to-llvm pass<br/>MLIR → LLVM Dialect"]
        LLVM_MODULE["LLVM Dialect Module"]
    end
    
    subgraph "C API Translation"
        TRANSLATE_BC["byteirTranslateToLLVMBC<br/>mlir::translateModuleToLLVMIR<br/>llvm::WriteBitcodeToFile"]
        TRANSLATE_IR["byteirTranslateToLLVMIR<br/>mlir::translateModuleToLLVMIR<br/>llvmModule->print"]
    end
    
    subgraph "Output Files"
        BC["LLVM Bitcode<br/>.kernel.ll.bc<br/>(Binary)"]
        IR["LLVM IR<br/>.kernel.ll<br/>(Text, Debug)"]
    end
    
    BYRE_MODULE --> TO_LLVM_PASS
    TO_LLVM_PASS --> LLVM_MODULE
    LLVM_MODULE --> TRANSLATE_BC
    LLVM_MODULE --> TRANSLATE_IR
    TRANSLATE_BC --> BC
    TRANSLATE_IR --> IR
```

**Sources:** [compiler/python/byteir/compile.py:462-473](), [compiler/lib/CAPI/Translation.cpp:66-98]()

### LLVM Dialect Lowering

**Pass:** `to-llvm`

This pass converts MLIR operations in various dialects (MemRef, SCF, Arith, Func, etc.) to the LLVM dialect. The resulting module is in MLIR's LLVM dialect representation.

**Sources:** [compiler/python/byteir/compile.py:464-466]()

### Bitcode Translation

The `translate_to_llvmbc` function translates the LLVM dialect module to native LLVM IR and writes it as bitcode. The implementation:

1. Creates an `llvm::LLVMContext`
2. Calls `mlir::translateModuleToLLVMIR` to convert MLIR LLVM dialect to native LLVM IR
3. Uses `llvm::WriteBitcodeToFile` to write the binary bitcode file

**Python API:** `byteir.translate_to_llvmbc(module, output_file_path)`

**C API:** `byteirTranslateToLLVMBC(MlirModule module, MlirStringRef outputFile)`

**Sources:** [compiler/lib/CAPI/Translation.cpp:66-81](), [compiler/python/ByteIRModules.cpp:258-266]()

### LLVM IR Translation

The `translate_to_llvmir` function generates human-readable LLVM IR text format, useful for debugging and inspection.

**Python API:** `byteir.translate_to_llvmir(module, output_file_path)`

**C API:** `byteirTranslateToLLVMIR(MlirModule module, MlirStringRef outputFile)`

**Sources:** [compiler/lib/CAPI/Translation.cpp:83-98](), [compiler/python/ByteIRModules.cpp:268-277]()

## Host Module Generation

After LLVM translation, the original Byre module is processed to create the host module. This module contains the entry point and references to the CPU kernel.

### Byre Host Pass

**Pass:** `byre-host`

This pass:
1. Creates Byre compute operations that reference the CPU kernels
2. Establishes the entry point with argument bindings
3. Sets up the runtime execution structure

After this pass, the module is in the final Byre format suitable for serialization and runtime execution.

**Sources:** [compiler/python/byteir/compile.py:476-478]()

### Output Files

The CPU backend produces three output files:

| File | Format | Content | Purpose |
|------|--------|---------|---------|
| `{prefix}.mlir` | MLIR Text | Host Byre module with entry point and compute ops | Runtime loads this to execute the model |
| `{prefix}.kernel.ll.bc` | LLVM Bitcode | Compiled CPU kernels | BRT loads and JITs this for CPU execution |
| `{prefix}.kernel.ll` | LLVM IR Text | Human-readable CPU kernel code | Debugging and inspection |

Optionally, if `output_type` is `OutputType.MLIRBC`, a serialized Byre bytecode file `{prefix}.mlirbc` is also generated using `byteir.serialize_byre()`.

**Sources:** [compiler/python/byteir/compile.py:480-489]()

## Compilation Options

The CPU backend accepts several configuration options through `CompileOptions`:

### Required Options

- **`target`**: Must be `"cpu"`
- **`module`**: The input MLIR module (MHLO/StableHLO)
- **`output_dir`**: Directory for output files
- **`output_file_prefix`**: Prefix for output filenames
- **`entry_func`**: Entry function name (default: `"main"`)

### CPU-Specific Options

- **`cpu_arch`**: Target CPU architecture string
  - `"x86_64"`: x86-64 architecture (default)
  - `"aarch64"`: ARM 64-bit architecture
  - Affects vectorization and instruction selection

### Optional Configuration

- **`output_type`**: Output format (`OutputType.MLIR` or `OutputType.MLIRBC`)
- **`verbose`**: Enable verbose output showing IR after each pass
- **`byre_serial_version`**: Byre serialization version (e.g., `"1.0.0"`)

**Sources:** [compiler/python/byteir/compile.py:17-48](), [compiler/python/byteir/compile.py:405-421]()

## Usage Examples

### Python API Usage

```python
import byteir
from byteir import ir

# Compile from file
byteir.compile(
    input_file_path="model.mlir",
    output_file_path="./output/model.mlir",
    entry_func="main",
    target="cpu",
    cpu_arch="x86_64",
    verbose=False
)

# Compile from string
mlir_code = """
module {
  func.func @main(%arg0: tensor<4x4xf32>) -> tensor<4x4xf32> {
    %0 = mhlo.add %arg0, %arg0 : tensor<4x4xf32>
    return %0 : tensor<4x4xf32>
  }
}
"""

byteir.compile_from_string(
    input_string_or_bytes=mlir_code,
    output_file_path="./output/model.mlir",
    entry_func="main",
    target="cpu",
    cpu_arch="x86_64"
)
```

**Sources:** [compiler/python/byteir/compile.py:563-595](), [compiler/python/test/api/test_py_api.py:25-31]()

### Command-Line Tool

The ByteIR compiler provides a command-line interface through `byteir.tools.compiler`:

```bash
# Basic CPU compilation
python3 -m byteir.tools.compiler input.mlir \
  -o output.mlir \
  --entry_func main \
  --target cpu \
  --cpu_arch x86_64

# Verbose output (show IR after each pass)
python3 -m byteir.tools.compiler input.mlir \
  -o output.mlir \
  --target cpu \
  -v

# Generate MLIR bytecode output
python3 -m byteir.tools.compiler input.mlir \
  -o output.mlirbc \
  --target cpu \
  --serial_version 1.0.0
```

**Sources:** [compiler/python/byteir/tools/compiler.py:1-46]()

## Integration with ByteIR Runtime

The CPU backend generates artifacts that are consumed by the ByteIR Runtime (BRT) for execution.

```mermaid
graph TB
    subgraph "Compiler Output"
        HOST_MLIR["Host Byre MLIR<br/>model.mlir"]
        LLVM_BC["LLVM Bitcode<br/>model.kernel.ll.bc"]
    end
    
    subgraph "BRT Session Initialization"
        SESSION["brt.Session(device='cpu')"]
        LOAD["session.load(model.mlir)"]
        PARSE["Parse Byre Module<br/>Extract entry point"]
    end
    
    subgraph "CPU Executor"
        LLVM_JIT["LLVM JIT Compiler<br/>Load .ll.bc<br/>JIT compile to native"]
        CPU_EXEC["CPU Kernel Execution<br/>Call JIT-compiled functions"]
    end
    
    subgraph "Runtime Execution"
        REQ_CTX["Request Context<br/>I/O Binding"]
        EXEC["Execute Byre Compute Ops<br/>Call CPU kernels"]
        SYNC["Synchronization"]
    end
    
    HOST_MLIR --> SESSION
    SESSION --> LOAD
    LOAD --> PARSE
    LLVM_BC --> LLVM_JIT
    LLVM_JIT --> CPU_EXEC
    
    PARSE --> REQ_CTX
    REQ_CTX --> EXEC
    EXEC --> CPU_EXEC
    CPU_EXEC --> SYNC
```

**Sources:** [runtime/python/brt/backend.py:1-145](), [tests/numerical_test/execute.py:104-196]()

### BRTBackend for CPU

The `BRTBackend` class provides a high-level interface for executing CPU-compiled models:

```python
from brt.backend import BRTBackend
import torch

# Initialize backend for CPU
backend = BRTBackend(
    byre_file_path="./output/model.mlir",
    device="cpu"
)

# Prepare inputs (must match compiled model signature)
inputs = [torch.randn(4, 4, dtype=torch.float32)]

# Execute
outputs = backend.run(inputs)

# Profile performance
outputs, avg_time_ms = backend.profile(
    inputs,
    warmup_trials=10,
    run_trials=50
)
print(f"Average execution time: {avg_time_ms:.3f} ms")
```

**Sources:** [runtime/python/brt/backend.py:8-141]()

### Memory Management

For CPU execution, the BRT backend uses standard CPU memory allocation (malloc/free). Unlike CUDA, no special caching allocator is required:

- **Allocator**: Standard malloc (no custom allocator needed for CPU)
- **Stream**: No stream concept for CPU (synchronous execution)
- **Synchronization**: Operations execute synchronously; `sync()` is a no-op

**Sources:** [runtime/python/brt/backend.py:9-27]()

### Execution Flow

The BRT CPU execution follows this sequence:

1. **Load**: Parse the host Byre MLIR file and extract entry point metadata
2. **JIT Compile**: Load LLVM bitcode and JIT-compile to native machine code
3. **Bind I/O**: Bind input/output tensor data pointers to Byre arguments
4. **Execute**: Call the entry function, which invokes CPU kernels
5. **Synchronize**: Wait for completion (typically synchronous for CPU)

**Sources:** [runtime/python/brt/backend.py:62-119]()

## Testing and Validation

CPU backend correctness is validated through the numerical testing framework.

### Numerical Testing

The test infrastructure compares CPU execution results against golden references:

```python
# From tests/numerical_test/execute.py
def compile_and_run_mlir(mhlo_file, target="cpu", ...):
    # 1. Generate test inputs
    data_generator = MLIRDataGenerator(mhlo_file, target)
    np_inputs = data_generator.generate_np_inputs()
    
    # 2. Compute golden outputs using reference implementation
    interp = Interpreter.load_from_file(mhlo_file)
    golden_outputs = interp.call_function(entry_func_name, np_inputs)
    
    # 3. Compile with ByteIR CPU backend
    byteir.compile(mhlo_file, output_mlir_file_name, 
                   target="cpu", entry_func=entry_func_name)
    
    # 4. Execute with BRT
    backend = BRTBackend(output_mlir_file_name, "cpu")
    outputs = backend.run(torch_inputs)
    
    # 5. Compare results
    torch.testing.assert_close(golden_outputs, outputs)
```

**Sources:** [tests/numerical_test/execute.py:104-196]()

### Test Categories

CPU tests are organized into test sets defined in the numerical test framework:

- **CPU_ALL_SET**: Complete set of CPU operations and models
- **CPU_MLIR_TEST_DIR**: Directory containing MLIR test cases

Tests cover:
- Basic arithmetic operations (add, mul, div, etc.)
- Reductions (sum, max, min)
- Elementwise functions (exp, log, tanh, etc.)
- Matrix operations (matmul, dot)
- Special operations (convert, slice, transpose)

**Sources:** [tests/numerical_test/main.py:1-155]()

## Architecture-Specific Optimizations

The CPU backend supports multiple CPU architectures through the `cpu_arch` parameter.

### x86_64 Optimizations

For x86-64 CPUs, the backend enables:
- AVX/AVX2/AVX512 vectorization
- FMA (Fused Multiply-Add) instructions
- Cache-aware tiling strategies
- Architecture-specific instruction selection in LLVM

### AArch64 Optimizations

For ARM 64-bit CPUs:
- NEON SIMD instructions
- ARM-specific memory ordering
- Cache hierarchy optimizations for ARM designs

The architecture is specified during compilation and affects the `linalg-tensor-opt` pass behavior and LLVM target triple.

**Sources:** [compiler/python/byteir/compile.py:426-435](), [compiler/python/byteir/tools/compiler.py:21-25]()

## Comparison with CUDA Backend

The CPU backend differs from the CUDA backend in several key aspects:

| Aspect | CPU Backend | CUDA Backend |
|--------|-------------|--------------|
| Target Device | x86_64, aarch64 CPUs | NVIDIA GPUs |
| Output Format | LLVM Bitcode (.ll.bc) | PTX (.ptx) |
| Device Pass | `host-opt` | `gpu-opt`, `nvvm-codegen` |
| Kernel Extraction | Implicit in host-opt | Explicit device module |
| Memory Model | Unified memory space | Separate host/device spaces |
| Execution | LLVM JIT compilation | PTX → CUDA driver |
| Synchronization | Synchronous | Asynchronous (streams) |
| Special Libraries | None | AIT, Triton for fused ops |

The CPU backend provides a simpler compilation path focused on sequential and vector execution, while the CUDA backend targets massively parallel GPU architectures.

**Sources:** [compiler/python/byteir/compile.py:83-173](), [compiler/python/byteir/compile.py:405-489]()

---

