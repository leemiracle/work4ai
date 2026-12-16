<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page CUDA Backend · fetched 2026-11-17 -->

# CUDA Backend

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

The CUDA Backend is responsible for compiling MLIR modules to executable CUDA code for NVIDIA GPUs. It transforms high-level MHLO/StableHLO operations through a series of lowering passes and ultimately generates PTX (Parallel Thread Execution) assembly code for GPU execution. The backend supports three compilation strategies: standard CUDA compilation, AITemplate integration for optimized GEMM/BMM operations, and Triton integration for custom kernel generation.

This document covers the CUDA compilation pipeline, pass ordering, code generation, and integration with external kernel libraries. For runtime execution of compiled CUDA modules, see [BRT Execution Engine](#5.1). For the CPU compilation path, see [CPU Backend](#4.1.2).

## Compilation Paths

The CUDA backend provides three distinct compilation strategies, each registered as a separate backend target:

| Target | Device | Purpose | Key Features |
|--------|---------|---------|--------------|
| `cuda` | `cuda` | Standard CUDA compilation | PTX generation via NVVM, generic kernel support |
| `cuda_with_ait` | `cuda` | AITemplate integration | Optimized GEMM/BMM with AIT, requires Cat dialect fusion |
| `cuda_with_triton` | `cuda` | Triton integration | Custom kernel generation with Triton compiler |

**Sources:** [compiler/python/byteir/compile.py:83-402]()

## Standard CUDA Backend Pipeline

The standard CUDA backend (`_compile_cuda`) implements a progressive lowering from MHLO to GPU-executable code through a series of transformation passes.

### Compilation Pipeline Diagram

```mermaid
graph TB
    Input["MHLO/StableHLO Module"]
    HloGraph["hlo-graph-opt<br/>Canonicalization & Fusion Prep"]
    HloFusion["hlo-fusion-opt<br/>Element Fusion & Matmul Epilogue"]
    LinalgTensor["linalg-tensor-opt<br/>Tiling & Vectorization"]
    ByreTensor["byre-tensor-opt<br/>Device Clustering & TF32"]
    Bufferize["byteir-bufferize-opt<br/>Tensor to MemRef"]
    LinalgMemref["linalg-memref-opt<br/>Memory Optimizations"]
    ScfOpt["scf-opt<br/>Control Flow"]
    GpuOpt["gpu-opt<br/>Kernel Launch Config"]
    SetSpace["set-op-space & set-arg-space<br/>Device Assignment"]
    ByreOpt["byre-opt<br/>Final Runtime Dialect"]
    
    DeviceModule["Device Module<br/>GPU Kernels"]
    NvvmCodegen["nvvm-codegen<br/>LLVM IR to PTX"]
    PtxOutput["PTX File<br/>.ptx"]
    
    HostModule["Host Module"]
    ByreHost["byre-host<br/>Entry Points"]
    HostOutput["Host MLIR<br/>.mlir or .mlirbc"]
    
    Input --> HloGraph
    HloGraph --> HloFusion
    HloFusion --> LinalgTensor
    LinalgTensor --> ByreTensor
    ByreTensor --> Bufferize
    Bufferize --> LinalgMemref
    LinalgMemref --> ScfOpt
    ScfOpt --> GpuOpt
    GpuOpt --> SetSpace
    SetSpace --> ByreOpt
    
    ByreOpt --> DeviceModule
    DeviceModule --> NvvmCodegen
    NvvmCodegen --> PtxOutput
    
    ByreOpt --> HostModule
    HostModule --> ByreHost
    ByreHost --> HostOutput
```

### Pass-by-Pass Breakdown

#### 1. HLO Graph Optimization

**Pass:** `hlo-graph-opt{entry-func=<name> target=cuda}`

Performs canonicalization and prepares the graph for fusion operations. This pass identifies fusion opportunities and normalizes MHLO operations.

**Sources:** [compiler/python/byteir/compile.py:104]()

#### 2. HLO Fusion Optimization

**Pass:** `hlo-fusion-opt{outline-single-elemwise-op}`

Implements fusion strategies including element-wise fusion and matmul epilogue fusion. Operations that can be fused into a single kernel are identified and outlined.

**Sources:** [compiler/python/byteir/compile.py:107]()

#### 3. Linalg Tensor Optimization

**Pass:** `linalg-tensor-opt`

Applies tensor-level transformations including tiling and vectorization strategies for efficient GPU execution.

**Sources:** [compiler/python/byteir/compile.py:110]()

#### 4. Byre Tensor Optimization

**Pass:** `byre-tensor-opt{append-arg-types [enable-tf32] entry-func=<name>}`

Performs device clustering and optionally enables TF32 (TensorFloat-32) computation for NVIDIA Ampere and later architectures. TF32 provides approximately 8x speedup for matrix operations while maintaining acceptable numerical accuracy.

**Configuration:**
- `enable_tf32`: Requires GPU architecture >= sm_80 (Ampere or later)
- Validated at compile time in [compiler/python/byteir/compile.py:513-514]()

**Sources:** [compiler/python/byteir/compile.py:113-116]()

#### 5. Bufferization

**Pass:** `byteir-bufferize-opt`

Converts tensor-based operations to memref-based operations, transitioning from value semantics to memory semantics required for GPU execution.

**Sources:** [compiler/python/byteir/compile.py:119]()

#### 6. Linalg Memref Optimization

**Pass:** `linalg-memref-opt`

Optimizes memory access patterns, including copy removal and memory space assignment.

**Sources:** [compiler/python/byteir/compile.py:122]()

#### 7. SCF Optimization

**Pass:** `scf-opt`

Optimizes structured control flow operations including loop transformations and parallelization.

**Sources:** [compiler/python/byteir/compile.py:125]()

#### 8. GPU Optimization

**Pass:** `gpu-opt{use-bare-ptr-memref-call-conv=true device-file-name=<prefix>.ptx}`

Configures GPU kernel launches, including grid and block dimensions. The `use-bare-ptr-memref-call-conv` option uses bare pointer calling conventions, requiring all tensors to have static shapes.

**Sources:** [compiler/python/byteir/compile.py:128-131]()

#### 9. Space Assignment

**Passes:**
- `inline`: Inlines function calls
- `lccl-to-byre`: Converts CCL operations to Byre dialect
- `gpu-launch-func-to-byre`: Converts GPU launch operations to Byre custom calls
- `set-op-space{entry-func=<name> space=cuda}`: Assigns operation space
- `set-arg-space{entry-func=<name> all-space=cuda}`: Assigns argument space

**Sources:** [compiler/python/byteir/compile.py:134-138]()

#### 10. Final Byre Optimization

**Pass:** `byre-opt{append-arg-types entry-func=<name>}`

Performs final canonicalization and prepares the module for serialization or execution.

**Sources:** [compiler/python/byteir/compile.py:141]()

### Device and Host Module Generation

After the main pipeline, the compilation splits into two parallel paths:

```mermaid
graph LR
    Optimized["Optimized Module"]
    
    subgraph "Device Path"
        DeviceCopy["Clone Module"]
        NvvmPass["nvvm-codegen<br/>gpu-arch=smXX"]
        TranslatePTX["byteirTranslateToPTX"]
        PTXFile["output.ptx"]
    end
    
    subgraph "Host Path"
        ByreHostPass["byre-host"]
        RemoveTags["remove-module-tag"]
        SerializeByre["byteirSerializeByre<br/>(optional)"]
        MLIRFile["output.mlir/.mlirbc"]
    end
    
    Optimized --> DeviceCopy
    DeviceCopy --> NvvmPass
    NvvmPass --> TranslatePTX
    TranslatePTX --> PTXFile
    
    Optimized --> ByreHostPass
    ByreHostPass --> RemoveTags
    RemoveTags --> SerializeByre
    SerializeByre --> MLIRFile
```

**Device Module:**
1. Clone the optimized module (line 145-146)
2. Apply `nvvm-codegen` pass with target GPU architecture (line 149-151)
3. Translate to PTX using `byteirTranslateToPTX` (line 154)

**Host Module:**
1. Apply `byre-host` pass to create host entry points (line 158)
2. Remove module tags (line 159-160)
3. Optionally serialize to MLIR bytecode (line 169)

**Sources:** [compiler/python/byteir/compile.py:144-172](), [compiler/lib/CAPI/Translation.cpp:56-64]()

## CUDA with AITemplate Backend

The AITemplate (AIT) integration path (`_compile_cuda_with_ait`) generates optimized `.so` libraries for GEMM and BMM operations using the AITemplate framework. This path is particularly effective for matrix multiplication-heavy workloads.

### AITemplate Pipeline Extensions

```mermaid
graph TB
    Input["MHLO Module"]
    HloGraph["hlo-graph-opt"]
    
    subgraph "Cat Dialect Processing"
        IRProcessor["IRProcessor<br/>ir_processor.py"]
        Preprocess["preprocess_pass<br/>cat-preprocess"]
        CatOpt["cat_opt_pass<br/>convert-hlo-to-cat"]
        HloFusion["hlo-fusion-opt<br/>outline-cat-op"]
    end
    
    subgraph "AIT Library Generation"
        AITCache["AITCache<br/>Check cache"]
        ParallelCompile["Parallel AIT Compilation<br/>_parallel_ait_compile"]
        AITSo["Cat Function .so Files"]
        GenConfig["gen-ait-config<br/>Attach AIT metadata"]
    end
    
    ContinuePipeline["Continue Standard Pipeline<br/>linalg-tensor-opt onwards"]
    
    Input --> HloGraph
    HloGraph --> IRProcessor
    IRProcessor --> Preprocess
    Preprocess --> CatOpt
    CatOpt --> HloFusion
    HloFusion --> AITCache
    AITCache --> ParallelCompile
    ParallelCompile --> AITSo
    AITSo --> GenConfig
    GenConfig --> ContinuePipeline
```

### Cat Dialect Fusion

The `IRProcessor` class manages the Cat dialect workflow:

**Key Operations:**
1. **Preprocessing:** Applies `cat-preprocess` pass to prepare MHLO for Cat conversion
2. **Cat Optimization:** Runs `convert-hlo-to-cat` with supported operations:
   - `cat.gemm_rrr`, `cat.gemm_rcr`, `cat.gemm_rrr_bias`, `cat.gemm_rcr_bias`, `cat.gemm_rcr_bias_relu`
   - `cat.bmm_rrr`, `cat.bmm_rcr`, `cat.bmm_crr`, `cat.bmm_ccr`
   - `cat.bmm_rrr_add`, `cat.bmm_rcr_add`, `cat.bmm_crr_add`, `cat.bmm_ccr_add`
   - `cat.softmax`, `cat.layernorm`

3. **Outlining:** Fuses Cat operations into separate functions with `__byteir_cat_fusion__` attribute

**Sources:** [compiler/python/byteir/dialects/cat/ir_processor.py:17-36](), [compiler/python/byteir/dialects/cat/ir_processor.py:90-104]()

### AIT Compilation and Caching

```mermaid
graph LR
    CatFuncs["Cat Functions"]
    HashCheck["Compute Hash<br/>GPU + Function Body"]
    
    subgraph "Cache Lookup"
        CheckCache["AITCache.find"]
        CacheHit["Cache Hit<br/>Copy .so"]
        CacheMiss["Cache Miss<br/>Compile Required"]
    end
    
    subgraph "Parallel Compilation"
        AITBuilder["AITBuilder<br/>Translate to AIT"]
        AITCompile["AIT Compile"]
        AITBenchmark["AIT Benchmark"]
        GenerateSo[".so Library"]
    end
    
    UpdateCache["Update Cache"]
    AttachMeta["Attach lib path to MLIR"]
    
    CatFuncs --> HashCheck
    HashCheck --> CheckCache
    CheckCache --> CacheHit
    CheckCache --> CacheMiss
    
    CacheMiss --> AITBuilder
    AITBuilder --> AITCompile
    AITCompile --> AITBenchmark
    AITBenchmark --> GenerateSo
    
    GenerateSo --> UpdateCache
    CacheHit --> AttachMeta
    UpdateCache --> AttachMeta
```

**Caching Strategy:**

The AIT cache uses a hash-based system to avoid recompiling identical Cat functions:
- **Hash Key:** GPU type + function body ASM (line 45-50)
- **Cache File:** `~/.byteir/ait_cache` managed by `AITCache` class
- **Cache Lookup:** Checks before compilation (line 123-130)
- **Cache Update:** After successful compilation (line 151-155)

**Parallel Compilation:**

AIT supports parallel compilation across multiple GPUs:
- **Parallelism:** Configured via `compile_parallelism` parameter (default: 1, max: `torch.cuda.device_count()`)
- **Worker Pool:** `multiprocessing.Pool` for parallel execution (line 140-146)
- **Function:** `_parallel_ait_compile` builds and benchmarks each Cat function (line 279-286)

**Configuration Attachment:**

After compilation, the `gen-ait-config` pass attaches AIT library metadata to each Cat function:
```
func.func @cat_gemm(...) attributes {
  ait.config = {lib_path = "cat_gemm.so", ...}
}
```

**Sources:** [compiler/python/byteir/dialects/cat/ir_processor.py:106-162](), [compiler/python/byteir/dialects/cat/ait_cache.py]()

## CUDA with Triton Backend

The Triton integration path (`_compile_cuda_with_triton`) generates PTX kernels using the Triton compiler framework, providing an alternative to AIT with different performance characteristics.

### Triton Pipeline

The Triton pipeline follows a similar structure to AIT but generates PTX files instead of `.so` libraries:

```mermaid
graph TB
    HloGraph["hlo-graph-opt"]
    
    subgraph "Cat Processing"
        Preprocess["cat-preprocess"]
        CatOpt["convert-hlo-to-cat"]
        Outline["hlo-fusion-opt<br/>outline-cat-op"]
    end
    
    subgraph "Triton Compilation"
        TITCache["TITCache<br/>Check cache"]
        TITBuilder["TITBuilder<br/>Translate to Triton"]
        TritonCompile["Triton Compile<br/>Generate PTX"]
        PTXFiles["Cat Function .ptx Files"]
    end
    
    GenConfig["gen-tit-config<br/>Attach PTX + Launch Config"]
    Continue["Continue Pipeline"]
    
    HloGraph --> Preprocess
    Preprocess --> CatOpt
    CatOpt --> Outline
    Outline --> TITCache
    TITCache --> TITBuilder
    TITBuilder --> TritonCompile
    TritonCompile --> PTXFiles
    PTXFiles --> GenConfig
    GenConfig --> Continue
```

### Triton Configuration

Unlike AIT which produces `.so` libraries, Triton generates PTX with explicit launch configuration:

**Configuration Parameters:**
- `ptx_path`: Path to generated PTX file
- `gridsize`: Tuple of (x, y, z) grid dimensions
- `blocksize`: Block size (typically x-dimension only)
- `smemsize`: Shared memory size in bytes

**Cache Structure:**

The Triton cache stores: `(ptx_path, gridsize, blocksize, smemsize)` tuples keyed by GPU type and function hash.

**Configuration Pass:**

The `gen-tit-config` pass attaches launch parameters:
```
gen-tit-config{
  func-names=<names>
  tit-ptx-paths=<paths>
  gridsize-x-args=<x> gridsize-y-args=<y> gridsize-z-args=<z>
  blocksize-x-args=<x> blocksize-y-args=<y> blocksize-z-args=<z>
  smemsize-args=<sizes>
}
```

**Sources:** [compiler/python/byteir/dialects/cat/ir_processor.py:164-255](), [compiler/python/byteir/compile.py:290-402]()

## PTX Generation

PTX (Parallel Thread Execution) is NVIDIA's virtual instruction set architecture. The ByteIR compiler generates PTX through the NVVM dialect and LLVM infrastructure.

### Translation Path

```mermaid
graph LR
    GpuDialect["GPU Dialect<br/>gpu.module, gpu.func"]
    NVVMDialect["NVVM Dialect<br/>nvvm operations"]
    LLVMIR["LLVM IR<br/>PTX target"]
    PTXAsm["PTX Assembly<br/>.ptx file"]
    
    GpuDialect --> NVVMDialect
    NVVMDialect --> LLVMIR
    LLVMIR --> PTXAsm
```

### NVVM Codegen Pass

**Pass:** `nvvm-codegen{use-bare-ptr-memref-call-conv=true gpu-arch=<arch>}`

This pass converts GPU dialect operations to NVVM dialect, which is then lowered to LLVM IR targeting PTX:

1. **GPU Module Extraction:** Identifies `gpu.module` operations containing GPU kernels
2. **NVVM Translation:** Converts `gpu.func` to NVVM function definitions
3. **Memory Conventions:** Applies bare pointer calling convention for memrefs
4. **Architecture Targeting:** Generates code for specific GPU architecture (sm_70, sm_75, sm_80, etc.)

**Sources:** [compiler/python/byteir/compile.py:149-151]()

### PTX Translation API

The C API function `byteirTranslateToPTX` performs the final translation:

**Function Signature:**
```c
bool byteirTranslateToPTX(MlirModule module, 
                          MlirStringRef ptxFilePrefixName,
                          MlirStringRef gpuArch);
```

**Implementation:**
- Calls `translateToPTX` from [compiler/lib/Target/PTX/ToPTX.cpp]()
- Uses LLVM optimization level O3
- Writes PTX to file with specified prefix name

**Python Binding:**
```python
byteir.translate_to_ptx(device_module, 
                        output_file_dir + "/" + output_file_prefix, 
                        gpu_arch)
```

**Sources:** [compiler/lib/CAPI/Translation.cpp:56-64](), [compiler/python/ByteIRModules.cpp:244-256]()

### GPU Architecture Detection

The compiler can automatically detect the local GPU architecture:

**Detection Function:** `detect_gpu_arch_with_nvidia_smi()`

Queries `nvidia-smi --query-gpu=gpu_name --format=csv` and maps to SM architectures:

| GPU Models | SM Architecture |
|------------|-----------------|
| V100 | sm_70 |
| T4, Quadro T2000 | sm_75 |
| A100, A10, A30, A16, RTX 30/40 | sm_80 |
| H100, H800 | sm_90 |

**Fallback:** If detection fails or user specifies `gpu_arch="local"`, the system attempts automatic detection and fails with an error if no GPU is found.

**Sources:** [compiler/python/byteir/utils.py:154-174](), [compiler/python/byteir/compile.py:506-517]()

## Output Artifacts

The CUDA backend generates multiple output files depending on the compilation target:

### Standard CUDA Output

```mermaid
graph TB
    Compile["byteir.compile"]
    
    subgraph "Generated Files"
        HostMLIR["<prefix>.mlir<br/>Host entry points"]
        HostMLIRBC["<prefix>.mlirbc<br/>Serialized Byre (optional)"]
        DevicePTX["<prefix>.ptx<br/>GPU kernels"]
    end
    
    Compile --> HostMLIR
    Compile --> HostMLIRBC
    Compile --> DevicePTX
```

**File Descriptions:**

| File | Format | Content |
|------|--------|---------|
| `<prefix>.mlir` | MLIR text | Byre dialect host module with entry points |
| `<prefix>.mlirbc` | MLIR bytecode | Serialized Byre module (when `output_type=MLIRBC`) |
| `<prefix>.ptx` | PTX assembly | GPU kernels for CUDA execution |

### CUDA with AIT Output

```mermaid
graph TB
    Compile["byteir.compile<br/>target=cuda_with_ait"]
    
    subgraph "Generated Files"
        HostMLIR["<prefix>.mlir"]
        HostMLIRBC["<prefix>.mlirbc (optional)"]
        DevicePTX["<prefix>.ptx"]
        CatLibs["<cat_func>.so (per Cat function)<br/>AIT libraries"]
    end
    
    Compile --> HostMLIR
    Compile --> HostMLIRBC
    Compile --> DevicePTX
    Compile --> CatLibs
```

**Additional AIT Files:**
- One `.so` file per Cat function (e.g., `cat_gemm_123.so`)
- Libraries compiled with AITemplate framework
- Referenced in host MLIR via `ait.config` attributes

### CUDA with Triton Output

```mermaid
graph TB
    Compile["byteir.compile<br/>target=cuda_with_triton"]
    
    subgraph "Generated Files"
        HostMLIR["<prefix>.mlir"]
        HostMLIRBC["<prefix>.mlirbc (optional)"]
        DevicePTX["<prefix>.ptx<br/>Standard kernels"]
        CatPTX["<cat_func>.ptx (per Cat function)<br/>Triton kernels"]
    end
    
    Compile --> HostMLIR
    Compile --> HostMLIRBC
    Compile --> DevicePTX
    Compile --> CatPTX
```

**Additional Triton Files:**
- One `.ptx` file per Cat function with embedded launch configuration
- Referenced in host MLIR via `tit.config` attributes

**Sources:** [compiler/python/byteir/compile.py:163-172](), [compiler/python/byteir/compile.py:278-287](), [compiler/python/byteir/compile.py:393-402]()

## Compilation Options

The `CompileOptions` class configures CUDA backend behavior:

**Key Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target` | str | `"cuda"` | Backend target: `cuda`, `cuda_with_ait`, `cuda_with_triton` |
| `gpu_arch` | str | `"local"` | GPU architecture: `local`, `sm_70`, `sm_75`, `sm_80`, `sm_86`, `sm_90` |
| `enable_tf32` | bool | `False` | Enable TF32 computation (requires sm_80+) |
| `output_type` | OutputType | `MLIR` | Output format: `MLIR` or `MLIRBC` |
| `byre_serial_version` | str | `"1.0.0"` | Byre serialization version |
| `verbose` | bool | `False` | Print IR after each pass |
| `parallelism` | int | `1` | Number of parallel workers for AIT/Triton compilation |
| `disable_byteir_ait_cache` | bool | `False` | Disable AIT/Triton cache |

**Usage Example:**

```python
byteir.compile(
    "input.mlir",
    "output.mlir",
    target="cuda_with_ait",
    gpu_arch="sm_80",
    enable_tf32=True,
    parallelism=4,
    verbose=True
)
```

**Sources:** [compiler/python/byteir/compile.py:17-48](), [compiler/python/byteir/compile.py:563-595]()

## Integration with Runtime

The compiled CUDA artifacts are executed by the ByteIR Runtime (BRT):

```mermaid
graph LR
    subgraph "Compilation Output"
        HostMLIR["Host MLIR<br/>.mlir/.mlirbc"]
        DevicePTX["Device PTX<br/>.ptx"]
        AITLibs["AIT Libraries<br/>.so files (optional)"]
        TritonPTX["Triton PTX<br/>.ptx files (optional)"]
    end
    
    subgraph "Runtime Execution"
        Session["brt.Session<br/>device='cuda'"]
        ReqCtx["RequestContext"]
        
        subgraph "Executors"
            PTXExec["PTX Executor<br/>Launch CUDA kernels"]
            AITExec["AIT Executor<br/>dlopen/dlsym"]
            TritonExec["Triton PTX Executor<br/>Launch with config"]
        end
    end
    
    HostMLIR --> Session
    DevicePTX --> PTXExec
    AITLibs --> AITExec
    TritonPTX --> TritonExec
    
    Session --> ReqCtx
    ReqCtx --> PTXExec
    ReqCtx --> AITExec
    ReqCtx --> TritonExec
```

**Execution Flow:**
1. `brt.Session` loads the host MLIR file
2. PTX files are loaded for GPU kernel execution
3. AIT `.so` libraries are dynamically loaded when needed
4. Triton PTX is launched with embedded grid/block configuration

For detailed runtime execution information, see [BRT Execution Engine](#5.1).

**Sources:** [runtime/python/brt/backend.py:8-142](), [tests/numerical_test/execute.py:104-195]()

---

