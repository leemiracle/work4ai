<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · page 7 Advanced Topics · fetched 2026-11-17 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/README.md](compiler/README.md)
- [compiler/include/byteir/Dialect/SCF/Util/Util.h](compiler/include/byteir/Dialect/SCF/Util/Util.h)
- [compiler/include/byteir/Dialect/mhlo/Passes.h](compiler/include/byteir/Dialect/mhlo/Passes.h)
- [compiler/include/byteir/Dialect/mhlo/Passes.td](compiler/include/byteir/Dialect/mhlo/Passes.td)
- [compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h](compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h](compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h)
- [compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h](compiler/include/byteir/Dialect/mhlo/Transforms/HloFuser.h)
- [compiler/lib/Dialect/mhlo/CMakeLists.txt](compiler/lib/Dialect/mhlo/CMakeLists.txt)
- [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp](compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp)
- [compiler/lib/Pipelines/HloGraphOpt.cpp](compiler/lib/Pipelines/HloGraphOpt.cpp)
- [compiler/python/byteir/__init__.py](compiler/python/byteir/__init__.py)
- [compiler/python/byteir/compile.py](compiler/python/byteir/compile.py)
- [compiler/python/byteir/dialects/cat/ir_processor.py](compiler/python/byteir/dialects/cat/ir_processor.py)
- [compiler/python/byteir/tools/compiler.py](compiler/python/byteir/tools/compiler.py)
- [compiler/python/byteir/utils.py](compiler/python/byteir/utils.py)
- [compiler/scripts/gen_testcases_and_check_diff.sh](compiler/scripts/gen_testcases_and_check_diff.sh)
- [compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir](compiler/test/Dialect/Mhlo/transforms/aggressiveFusion.mlir)
- [compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir](compiler/test/Dialect/Mhlo/transforms/elementFusion.mlir)
- [compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir](compiler/test/Pipelines/LinalgTensorOpt/elementwiseCodegen.mlir)
- [runtime/README.md](runtime/README.md)
- [runtime/python/brt/backend.py](runtime/python/brt/backend.py)
- [tests/numerical_test/execute.py](tests/numerical_test/execute.py)
- [tests/numerical_test/main.py](tests/numerical_test/main.py)
- [tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir](tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir)

</details>



This page covers advanced usage patterns and extension mechanisms in ByteIR. Topics include device-specific graph clustering, integration with specialized kernel generators (AIT/Triton), adding custom operations and fusion patterns, and managing serialization versioning for deployment compatibility.

For information about the core compilation pipeline, see [Compilation Pipeline](#4.1). For runtime execution details, see [Runtime Execution](#5). For testing infrastructure, see [Testing and Development](#6).

## 7.1 Graph Clustering

Graph clustering partitions computation graphs into device-specific subgraphs. The `GraphClusteringByDevice` pass analyzes operations and groups them based on target execution devices, enabling efficient multi-device execution and specialized optimization pipelines.

### Device-Specific Partitioning

The `byre-tensor-opt` pipeline includes device clustering as a key transformation stage. Operations are analyzed for their execution requirements and grouped accordingly:

```mermaid
graph TB
    subgraph "Input IR"
        OPS["Mixed Operations<br/>MHLO/Linalg/Cat"]
    end
    
    subgraph "Device Analysis"
        ANALYZE["Analyze Op Requirements<br/>- Compute intensity<br/>- Memory patterns<br/>- Device capabilities"]
        CLASSIFY["Classify Operations<br/>- CPU ops<br/>- CUDA ops<br/>- Custom ops"]
    end
    
    subgraph "Clustering"
        GROUP["Group by Device<br/>byre.compute ops<br/>with device annotation"]
        BOUNDARY["Insert Boundaries<br/>byre.copy for<br/>device transfers"]
    end
    
    subgraph "Output IR"
        CUDA_CLUSTER["CUDA Cluster<br/>space='cuda'"]
        CPU_CLUSTER["CPU Cluster<br/>space='cpu'"]
        TRANSFERS["Data Transfers<br/>byre.copy ops"]
    end
    
    OPS --> ANALYZE
    ANALYZE --> CLASSIFY
    CLASSIFY --> GROUP
    GROUP --> BOUNDARY
    BOUNDARY --> CUDA_CLUSTER
    BOUNDARY --> CPU_CLUSTER
    BOUNDARY --> TRANSFERS
```

**Device Clustering Pipeline**

The clustering process occurs during the `byre-tensor-opt` pass, which is invoked in all compilation backends:

| Compilation Target | Clustering Invocation | Device Assignment |
|-------------------|----------------------|-------------------|
| `cuda` | Line 116: `byre-tensor-opt{append-arg-types}` | Operations assigned `space=cuda` |
| `cuda_with_ait` | Line 229: `byre-tensor-opt{append-arg-types}` | Cat ops to AIT, others to CUDA |
| `cuda_with_triton` | Line 344: `byre-tensor-opt{append-arg-types}` | Cat ops to Triton, others to CUDA |
| `cpu` | Line 437: `byre-tensor-opt{append-arg-types}` | All operations assigned `space=cpu` |

**Space Assignment**

After clustering, the `set-op-space` and `set-arg-space` passes explicitly annotate operations and arguments with their target execution device:

```
// Example: CUDA space assignment at compiler/python/byteir/compile.py:137-138
PassManager.parse("builtin.module(func.func(set-op-space{entry-func=main space=cuda}))").run(module.operation)
PassManager.parse("builtin.module(set-arg-space{entry-func=main all-space=cuda})").run(module.operation)
```

This produces Byre IR with explicit device annotations:

```mlir
func.func @main(%arg0: tensor<4xf32> {byre.argtype = 1 : i32, byre.argname = "Input0"}) 
    -> (tensor<4xf32> {byre.argtype = 2 : i32, byre.argname = "Output0"}) {
  %0 = byre.compute @some_kernel(%arg0) {device = "cuda"} : tensor<4xf32> -> tensor<4xf32>
  return %0 : tensor<4xf32>
}
```

**Sources:** [compiler/python/byteir/compile.py:114-142](), [compiler/python/byteir/compile.py:229-257](), [compiler/python/byteir/compile.py:344-372](), [compiler/python/byteir/compile.py:437-460]()

## 7.2 AIT and Triton Integration

ByteIR integrates with AITemplate (AIT) and Triton to generate high-performance kernels for specialized operations. These integrations target operations in the Cat dialect, producing optimized .so libraries (AIT) or .ptx kernels (Triton) that are loaded at runtime.

### Compilation Targets and Selection

Three CUDA compilation targets are available, selected via the `target` parameter in `byteir.compile()`:

| Target | Kernel Generator | Output Artifacts | Use Case |
|--------|-----------------|------------------|----------|
| `cuda` | NVVM (PTX) | `.ptx` files | Standard CUDA kernels via MLIR lowering |
| `cuda_with_ait` | AITemplate | `.so` shared libraries | Optimized GEMM/BMM operations |
| `cuda_with_triton` | Triton | `.ptx` files with grid/block config | GPU kernel generation via Triton DSL |

```mermaid
graph TB
    subgraph "Compilation Entry"
        COMPILE["byteir.compile()<br/>target parameter"]
    end
    
    subgraph "Target Selection"
        CUDA["target='cuda'<br/>_compile_cuda()"]
        AIT["target='cuda_with_ait'<br/>_compile_cuda_with_ait()"]
        TRITON["target='cuda_with_triton'<br/>_compile_cuda_with_triton()"]
    end
    
    subgraph "Cat Operation Handling"
        CAT_OPS["Cat Dialect Ops<br/>cat.gemm_rrr<br/>cat.bmm_rcr<br/>cat.softmax"]
        PREPROCESS["cat-preprocess pass<br/>convert-hlo-to-cat pass"]
        OUTLINE["hlo-fusion-opt<br/>outline-cat-op"]
    end
    
    subgraph "Kernel Generation"
        AIT_COMPILE["AIT Compilation<br/>AITBuilder.compile()<br/>Benchmark & Select"]
        TIT_COMPILE["Triton Compilation<br/>TITBuilder.compile()<br/>Get grid/block config"]
        PTX_GEN["NVVM Codegen<br/>nvvm-codegen pass<br/>translate_to_ptx"]
    end
    
    subgraph "Artifacts"
        SO_FILES["*.so files<br/>Dynamic libraries"]
        PTX_FILES["*.ptx files<br/>CUDA kernels"]
        CONFIG["Configuration<br/>gen-ait-config<br/>gen-tit-config"]
    end
    
    COMPILE --> CUDA
    COMPILE --> AIT
    COMPILE --> TRITON
    
    AIT --> CAT_OPS
    TRITON --> CAT_OPS
    CAT_OPS --> PREPROCESS
    PREPROCESS --> OUTLINE
    
    OUTLINE --> AIT_COMPILE
    OUTLINE --> TIT_COMPILE
    CUDA --> PTX_GEN
    
    AIT_COMPILE --> SO_FILES
    TIT_COMPILE --> PTX_FILES
    PTX_GEN --> PTX_FILES
    
    SO_FILES --> CONFIG
    PTX_FILES --> CONFIG
```

**AIT vs Triton Compilation Flow**

**Sources:** [compiler/python/byteir/compile.py:83-173](), [compiler/python/byteir/compile.py:175-288](), [compiler/python/byteir/compile.py:290-402]()

### AITemplate Integration

AITemplate integration targets high-performance matrix operations (GEMM/BMM) by generating specialized CUDA kernels compiled into shared libraries.

#### Supported Operations

The Cat dialect defines operations that can be offloaded to AIT:

```python
SUPPORTED_CAT_OPS = [
    "cat.gemm_rrr",      # GEMM: row-major × row-major = row-major
    "cat.gemm_rcr",      # GEMM: row-major × col-major = row-major
    "cat.gemm_rrr_bias", # GEMM with bias addition
    "cat.gemm_rcr_bias", # GEMM with bias (col-major B)
    "cat.gemm_rcr_bias_relu", # GEMM with bias and ReLU
    "cat.bmm_rrr",       # Batched matrix multiply variants
    "cat.bmm_rcr",
    "cat.bmm_crr",
    "cat.bmm_ccr",
    "cat.bmm_rrr_add",   # Batched MM with addition
    "cat.bmm_rcr_add",
    "cat.bmm_crr_add",
    "cat.bmm_ccr_add",
    "cat.softmax",       # Fused softmax
    "cat.layernorm",     # Fused layer normalization
]
```

#### AIT Compilation Pipeline

```mermaid
graph TB
    subgraph "IR Preparation"
        MHLO["MHLO Operations<br/>mhlo.dot_general<br/>mhlo.batch_matmul"]
        CAT_CONVERT["convert-hlo-to-cat pass<br/>Pattern matching"]
        CAT_OPS["Cat Operations<br/>Marked with<br/>__byteir_cat_fusion__"]
    end
    
    subgraph "IR Processing"
        PROCESSOR["IRProcessor<br/>job_name, workdir"]
        PREPROCESS["preprocess_pass()<br/>cat-preprocess"]
        CAT_OPT["cat_opt_pass()<br/>Convert to Cat ops"]
        FUSION["hlo-fusion-opt<br/>outline-cat-op"]
    end
    
    subgraph "Cache Check"
        HASH["func_hash_str()<br/>GPU type + ops ASM"]
        CACHE_LOOKUP["AITCache.find()<br/>Check for cached .so"]
        HIT["Cache Hit<br/>Copy .so to output"]
        MISS["Cache Miss<br/>Add to work_items"]
    end
    
    subgraph "Parallel Compilation"
        POOL["multiprocessing.Pool<br/>compile_parallelism"]
        AIT_BUILD["AITBuilder<br/>Translate Cat to AIT IR"]
        AIT_COMPILE["builder.compile()<br/>Generate CUDA code"]
        BENCHMARK["builder.benchmark()<br/>Select best kernel"]
        SO_OUTPUT["*.so library"]
    end
    
    subgraph "Configuration"
        GEN_CONFIG["gen-ait-config pass<br/>func-names + ait-lib-paths"]
        CACHE_UPDATE["AITCache.add()<br/>Store for future use"]
        BYRE_IR["Byre IR with AIT config<br/>byre.compute @ait_call"]
    end
    
    MHLO --> CAT_CONVERT
    CAT_CONVERT --> CAT_OPS
    CAT_OPS --> PROCESSOR
    PROCESSOR --> PREPROCESS
    PREPROCESS --> CAT_OPT
    CAT_OPT --> FUSION
    
    FUSION --> HASH
    HASH --> CACHE_LOOKUP
    CACHE_LOOKUP --> HIT
    CACHE_LOOKUP --> MISS
    
    MISS --> POOL
    POOL --> AIT_BUILD
    AIT_BUILD --> AIT_COMPILE
    AIT_COMPILE --> BENCHMARK
    BENCHMARK --> SO_OUTPUT
    
    SO_OUTPUT --> GEN_CONFIG
    HIT --> GEN_CONFIG
    GEN_CONFIG --> CACHE_UPDATE
    CACHE_UPDATE --> BYRE_IR
```

**AIT Compilation and Caching Flow**

#### Cache Management

AIT compilation is expensive, so ByteIR maintains a persistent cache keyed by GPU type and operation hash:

```python
# Cache key generation at compiler/python/byteir/dialects/cat/ir_processor.py:45-50
def func_hash_str(func, gpu_type):
    hash_str = gpu_type + "_"
    ops = func.entry_block.operations
    for op in ops:
        hash_str += f"{op.get_asm(large_elements_limit=None)};"
    return hash_str
```

Cache lookup and storage:

```python
# Cache lookup at compiler/python/byteir/dialects/cat/ir_processor.py:123-130
cached_lib = self.byteir_cache.find(gpu_type, hash_str)
if cached_lib:
    print(f"func {func.name.value} cache hit")
    copyfile(cached_lib, output_lib_path)
    copymode(cached_lib, output_lib_path)
else:
    work_items.append(func)
    libs_to_add_to_cache[hash_str] = output_lib_path
```

#### Parallel Compilation

Multiple Cat functions can be compiled in parallel using multiprocessing:

```python
# Parallel compilation at compiler/python/byteir/dialects/cat/ir_processor.py:134-147
print("compile ait module using {} processes".format(min(len(work_items), self.compile_parallelism)))
for func in work_items:
    output_lib_path = os.path.join(output_dir, func.name.value + ".so")
    if self.pool:
        self.pool.apply_async(_parallel_ait_compile, (self.workdir, func, output_lib_path, self.enable_tf32))
    else:
        _parallel_ait_compile(self.workdir, func, output_lib_path, self.enable_tf32)
if self.pool:
    self.pool.close()
    self.pool.join()
```

The compilation parallelism is controlled by the `parallelism` parameter in `CompileOptions` and capped at the number of available GPUs.

**Sources:** [compiler/python/byteir/dialects/cat/ir_processor.py:19-36](), [compiler/python/byteir/dialects/cat/ir_processor.py:45-50](), [compiler/python/byteir/dialects/cat/ir_processor.py:106-162](), [compiler/python/byteir/dialects/cat/ir_processor.py:279-286]()

### Triton Integration

Triton integration provides an alternative kernel generation path that uses the Triton DSL for GPU kernel authoring. Unlike AIT (which produces .so files), Triton generates .ptx files with explicit grid and block configurations.

#### Triton Compilation Pipeline

```mermaid
graph TB
    subgraph "Triton Flow Differences"
        CAT_OPS["Cat Operations<br/>Same as AIT"]
        TIT_CACHE["TITCache<br/>Stores .ptx + configs"]
    end
    
    subgraph "Compilation"
        TIT_BUILD["TITBuilder<br/>Translate to Triton DSL"]
        TIT_COMPILE["builder.compile()<br/>Generate PTX"]
        GRID_BLOCK["Extract Configuration<br/>gridsize, blocksize, smemsize"]
    end
    
    subgraph "Configuration Storage"
        PTX_FILE["*.ptx kernel file"]
        CONFIG_DATA["(gridsize, blocksize, smemsize)<br/>(x,y,z), threads, shared_mem"]
        CACHE_ENTRY["TITCache.add()<br/>(ptx_path, grid, block, smem)"]
    end
    
    subgraph "Byre Integration"
        GEN_TIT["gen-tit-config pass<br/>func-names, ptx-paths,<br/>gridsize-args, blocksize-args,<br/>smemsize-args"]
        BYRE_TRITON["Byre IR with Triton config<br/>Explicit launch parameters"]
    end
    
    CAT_OPS --> TIT_BUILD
    TIT_BUILD --> TIT_COMPILE
    TIT_COMPILE --> GRID_BLOCK
    
    GRID_BLOCK --> PTX_FILE
    GRID_BLOCK --> CONFIG_DATA
    PTX_FILE --> CACHE_ENTRY
    CONFIG_DATA --> CACHE_ENTRY
    
    CACHE_ENTRY --> GEN_TIT
    GEN_TIT --> BYRE_TRITON
    TIT_CACHE --> CACHE_ENTRY
```

**Triton Compilation and Configuration Flow**

#### Triton Configuration

Unlike AIT, Triton requires explicit grid and block dimensions to be stored with the kernel:

```python
# Configuration decoupling at compiler/python/byteir/dialects/cat/ir_processor.py:166-186
def decouple_triton_args(triton_args):
    func_name_args = []
    ptx_path_args = []
    gridsize_x_args = []
    gridsize_y_args = []
    gridsize_z_args = []
    blocksize_x_args = []
    blocksize_y_args = []
    blocksize_z_args = []
    smemsize_args = []
    for func_name,ptx_path,gridsize,blocksize,smem_size in triton_args:
        func_name_args.append(func_name)
        ptx_path_args.append(ptx_path)
        gridsize_x_args.append(str(gridsize[0]))
        # ... (grid and block x, y, z extraction)
        smemsize_args.append(str(smem_size))
    return func_name_args, ptx_path_args, gridsize_x_args, ...
```

The pass manager receives all configuration parameters:

```python
# Configuration pass at compiler/python/byteir/dialects/cat/ir_processor.py:248-252
pm_str="builtin.module(func.func(gen-tit-config{{func-names={} tit-ptx-paths={} smemsize-args={} \
        gridsize-x-args={} gridsize-y-args={} gridsize-z-args={} \
        blocksize-x-args={} blocksize-y-args={} blocksize-z-args={}}}))".format(
    ",".join(func_name_args), ",".join(ptx_path_args), ",".join(smemsize_args), ...)
```

#### Cache Structure Comparison

| Aspect | AITCache | TITCache |
|--------|----------|----------|
| Cache Key | `gpu_type + func_hash_str` | `gpu_type + func_hash_str` |
| Cached Value | `.so` file path | Tuple: `(ptx_path, gridsize, blocksize, smemsize)` |
| Artifact Type | Shared library | PTX + launch config |
| Runtime Loading | `dlopen()` / `dlsym()` | CUDA driver API with explicit launch |

**Sources:** [compiler/python/byteir/dialects/cat/ir_processor.py:164-255](), [compiler/python/byteir/dialects/cat/ir_processor.py:288-297]()

### Disabling Kernel Generation Caching

Both AIT and Triton caching can be disabled via the `disable_byteir_ait_cache` parameter:

```python
# At compiler/python/byteir/compile.py:32, 47, 189, 209
disable_byteir_ait_cache: bool = False

# Usage in IRProcessor at compiler/python/byteir/dialects/cat/ir_processor.py:108-109
if not self.disable_byteir_cache:
    self.byteir_cache.load_or_create_cache()
```

When caching is disabled, all Cat functions are recompiled on every invocation, which is useful for development and debugging but significantly slower.

**Sources:** [compiler/python/byteir/compile.py:32](), [compiler/python/byteir/compile.py:189](), [compiler/python/byteir/dialects/cat/ir_processor.py:58-73](), [compiler/python/byteir/dialects/cat/ir_processor.py:106-110]()

## 7.3 Custom Operations

ByteIR provides multiple extension points for adding custom operations, from high-level MHLO custom calls to specialized fusion patterns and backend implementations.

### Custom Call Interface

Custom operations are exposed at the MHLO level via `mhlo.custom_call`:

```mlir
%0 = stablehlo.custom_call @byteir.addn(%arg0, %arg1, %arg2) 
     {byteir_attrs = {}} : (tensor<128xf32>, tensor<128xf32>, tensor<128xf32>) -> tensor<128xf32>
```

This provides a stable interface between frontends and the compiler without modifying core MLIR dialects.

### Adding Custom Operations via Fusion Patterns

Custom operations can be registered through the generic fusion framework, which identifies and clusters operation patterns into `mhlo.fusion` operations.

#### Generic Fusion Configuration

The fusion system is driven by a `GenericFuserConfig` structure:

```cpp
// Structure at compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:37-45
struct GenericFuserConfig {
  StringRef fuse_attr;
  std::function<bool(Operation *)> fuse_candidate;
  std::function<bool(Operation *)> fuse_start;
  std::function<bool(Operation *)> fuse_trigger;
  std::function<bool(Operation *, Operation *)> fuse_with;
  std::function<bool(Operation *)> valid_single_op;
  std::function<bool(MhloFusionPattern)> valid_fusion_pattern;
};
```

Each field defines a different aspect of the fusion logic:

| Field | Purpose | Example |
|-------|---------|---------|
| `fuse_attr` | Attribute name for annotated fusion group | `"__byteir_elementwise_fusion__"` |
| `fuse_candidate` | Predicate: can this op participate in fusion? | `isMhloElementwiseOp(op)` |
| `fuse_start` | Predicate: can this op start a fusion cluster? | `isa<mhlo::ReduceOp>(op)` |
| `fuse_trigger` | Predicate: should fusion begin at this op? | `isMhloElementwiseOp(op) && !isSplat` |
| `fuse_with` | Predicate: can target fuse with start? | `target->hasOneUse()` |
| `valid_single_op` | Predicate: valid as single-op fusion? | `isa<mhlo::ReduceOp>(op)` |
| `valid_fusion_pattern` | Predicate: is complete pattern valid? | Check pattern doesn't contain only aliases |

#### Fusion Pattern Examples

**Elementwise Fusion:**

```cpp
// Elementwise fusion config at compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:135-139
static GenericFuserConfig config{
    getByteIRElementwiseFusionAttrName(), // "__byteir_elementwise_fusion__"
    elementwise::isFusibleCandidate,
    elementwise::isFusibleStart,
    elementwise::isFusibleTrigger,
    elementwise::isFusibleWith,
    elementwise::isValidSingleOp,
    elementwise::isValidFusionPattern};
```

Candidate operations include elementwise ops, broadcasts, and reshapes:

```cpp
// Candidate check at compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:83-88
bool isFusibleCandidate(Operation *op) {
  return isMhlo(op) &&
         (isMhloElementwiseOp(op) || isSplatMhloConstantLike(op) ||
          isa<mhlo::BroadcastInDimOp, mhlo::ReshapeOp>(op) ||
          isCustomMhloRngOp(op));
}
```

**Reduction Fusion:**

```cpp
// Reduction fusion at compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:329-333
static GenericFuserConfig config{
    getByteIRReductionFusionAttrName(), // "__byteir_reduction_fusion__"
    reduction::isFusibleCandidate,
    reduction::isFusibleStart,
    reduction::isFusibleTrigger,
    reduction::isFusibleWith,
    reduction::isValidSingleOp,
    reduction::isValidFusionPattern};
```

Reduction fusion captures producer elementwise ops feeding into a reduction:

```cpp
// Validation at compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:308-327
bool isValidFusionPattern(const MhloFusionPattern &pattern) {
  SmallVector<Value, 4> outputs = getOutputsOfCluster(pattern);
  if (outputs.size() == 1) {
    if (auto reduceOp = outputs[0].getDefiningOp<mhlo::ReduceOp>()) {
      ValueRange inputs = reduceOp.getInputs();
      auto reduceDims = reduceOp.getDimensionsAttr();
      for (Value in : inputs) {
        auto inputShape = cast<ShapedType>(in.getType()).getShape();
        for (auto iter = reduceDims.begin(); iter != reduceDims.end(); iter++) {
          APInt reDim = *iter;
          if (inputShape[reDim.getSExtValue()] != 1) {
            return true; // Valid: actually reducing non-trivial dimensions
          }
        }
      }
      return false; // Invalid: only reducing size-1 dimensions
    }
  }
  return false;
}
```

**Aggressive Fusion:**

The aggressive fusion mode fuses most MHLO operations together, useful for creating large fused regions:

```cpp
// Aggressive fusion at compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:374-380
static GenericFuserConfig config{
    getByteIRHloAggressiveFusionAttrName(),
    aggressive_fusion::isFusibleCandidate,
    aggressive_fusion::isFusibleStart,
    aggressive_fusion::isFusibleTrigger,
    aggressive_fusion::isFusibleWith,
    aggressive_fusion::isValidSingleOp,
    aggressive_fusion::isValidFusionPattern};
```

Candidates include all MHLO ops except most custom calls:

```cpp
// At compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:342-349
bool isFusibleCandidate(Operation *op) {
  if (isCustomMhloRngOp(op) || isCustomMhloByteirRepeatOp(op))
    return true;
  if (llvm::isa<mhlo::CustomCallOp>(op))
    return false;
  return isMhlo(op);
}
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:37-45](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:80-139](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:263-333](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:341-390]()

### Creating Custom Fusion Passes

Custom fusion passes are created by deriving from `GenericFusionPass` and implementing the `getConfig()` method:

```mermaid
graph TB
    subgraph "Pass Definition"
        DERIVE["Derive from GenericFusionPass<DerivedT>"]
        METHODS["Implement:<br/>- getArgumentName()<br/>- getDescription()<br/>- getConfig()"]
        CONFIG["Return GenericFuserConfig<br/>with custom predicates"]
    end
    
    subgraph "Fusion Execution"
        REPLICATE["deepReplicateAncestorOps<br/>Replicate foldable code"]
        PLANNER["ProducerFusionPlanner<br/>Analyze op dependencies"]
        PATTERN["Generate MhloFusionPattern<br/>Groups of fusible ops"]
        VALIDATE["Validate patterns<br/>valid_fusion_pattern()"]
    end
    
    subgraph "Pattern Application"
        APPLY["applyMhloFusionPattern<br/>Create mhlo.fusion op"]
        MOVE["Move operations<br/>into fusion region"]
        ANNOTATE["Add fusion attribute<br/>e.g., __byteir_elementwise_fusion__"]
    end
    
    DERIVE --> METHODS
    METHODS --> CONFIG
    CONFIG --> REPLICATE
    REPLICATE --> PLANNER
    PLANNER --> PATTERN
    PATTERN --> VALIDATE
    VALIDATE --> APPLY
    APPLY --> MOVE
    MOVE --> ANNOTATE
```

**Custom Fusion Pass Creation and Execution**

Example pass structure:

```cpp
// At compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:445-484
struct ElementwiseFusionPass : public GenericFusionPass<ElementwiseFusionPass> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(ElementwiseFusionPass)
  
  ElementwiseFusionPass(bool clusterSingleOp, bool disableElementwiseFusion)
      : GenericFusionPass(clusterSingleOp) {
    this->disableElementwiseFusion = disableElementwiseFusion;
  }
  
  static constexpr ::llvm::StringLiteral getArgumentName() {
    return ::llvm::StringLiteral("fuse-element");
  }
  
  ::llvm::StringRef getDescription() const override {
    return "Fuse elementwise op";
  }
  
  const GenericFuserConfig &getConfig() {
    return this->disableElementwiseFusion
               ? elementwise::config_no_elementwise_fuse
               : elementwise::config;
  }
  
  ::mlir::Pass::Option<bool> disableElementwiseFusion{
      *this, "disable-elementwise-fusion",
      ::llvm::cl::desc("disable fusion strategy, only outline single operation"),
      ::llvm::cl::init(false)};
};
```

The pass execution logic is inherited from `GenericFusionPass::runOnOperation()`:

```cpp
// At compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:97-129
void runOnOperation() override {
    func::FuncOp funcOp = this->getOperation();
    if (funcOp.isPrivate())
      return;

    // Replicate foldable code for optimization
    for (auto &block : funcOp.getBlocks()) {
      deepReplicateAncestorOps(block.getTerminator(), isDeepMhloFoldable);
    }

    auto fuse_config = static_cast<DerivedT *>(this)->getConfig();
    ProducerFusionPlanner planner(
        funcOp, fuse_config.fuse_candidate, fuse_config.fuse_start,
        fuse_config.fuse_trigger, fuse_config.fuse_with);
    planner.run();

    const MhloFusionPlan &plan = planner.getFusionPlan();

    for (auto it = plan.rbegin(); it != plan.rend(); ++it) {
      auto &pattern = *it;
      if (!fuse_config.valid_fusion_pattern(pattern))
        continue;

      if (pattern.size() > 1) {
        applyMhloFusionPattern(pattern, fuse_config.fuse_attr);
      } else if (this->clusterSingleOp.getValue()) {
        if (pattern.size() == 1 && fuse_config.valid_single_op(pattern[0])) {
          applyMhloFusionPattern(pattern, fuse_config.fuse_attr);
        }
      }
    }
  }
```

**Sources:** [compiler/include/byteir/Dialect/mhlo/Transforms/GenericFusionCommon.h:51-131](), [compiler/lib/Dialect/mhlo/Transforms/GenericFusion.cpp:445-484]()

### Backend Implementation for Custom Operations

After fusion, custom operations must be lowered to executable code. This typically happens during the `linalg-tensor-opt` or backend-specific passes.

#### Lowering Path

```mermaid
graph LR
    subgraph "High-Level IR"
        FUSION["mhlo.fusion with<br/>custom ops"]
    end
    
    subgraph "Lowering Stages"
        LINALG["linalg-tensor-opt<br/>Convert to Linalg"]
        BUFFERIZE["byteir-bufferize-opt<br/>Tensor to MemRef"]
        BACKEND["Backend passes<br/>gpu-opt or host-opt"]
    end
    
    subgraph "Executable"
        PTX["PTX kernels<br/>nvvm-codegen"]
        LLVM["LLVM IR<br/>to-llvm"]
        BYRE["Byre compute ops<br/>Custom call dispatch"]
    end
    
    FUSION --> LINALG
    LINALG --> BUFFERIZE
    BUFFERIZE --> BACKEND
    BACKEND --> PTX
    BACKEND --> LLVM
    BACKEND --> BYRE
```

**Custom Operation Lowering Pipeline**

#### Example: Decomposing Custom Calls

For CPU targets, custom calls are decomposed to standard MHLO operations:

```cpp
// At compiler/lib/Pipelines/HloGraphOpt.cpp:57-61
if (target == "cpu") {
  pm.addNestedPass<func::FuncOp>(
      createDecomposeMhloCustomCallOpsPass(/*legalOps=*/{}));
  pm.addPass(createCanonicalizerPass());
}
```

The `DecomposeMhloCustomCallOps` pass provides pattern-based decomposition. Custom patterns can be added to decompose specific `mhlo.custom_call` operations to simpler MHLO ops.

**Sources:** [compiler/lib/Pipelines/HloGraphOpt.cpp:57-61](), [compiler/include/byteir/Dialect/mhlo/Transforms/DecomposeMhloCustomCallOps.h:30-32]()

### Testing Custom Operations

Custom operations should be tested at multiple levels:

1. **Pattern Matching Tests**: Verify fusion patterns correctly identify operation groups
2. **Lowering Tests**: Verify custom ops lower correctly to target backends
3. **Numerical Tests**: Verify correctness against reference implementations

Example numerical test structure:

```python
# At tests/numerical_test/execute.py:104-129
def compile_and_run_mlir(mhlo_file, target, workdir, verbose, mode="numerical", unique_name=None, **kwargs):
    # Generate test inputs
    data_generator = MLIRDataGenerator(mhlo_file, target)
    np_inputs = data_generator.generate_np_inputs()
    
    if mode == "numerical":
        # Run golden (reference implementation)
        from mhlo_tools.ir_executor import Interpreter
        interp = Interpreter.load_from_file(mhlo_file, is_stablehlo=True)
        golden_outputs = interp.call_function(entry_func_name, np_inputs)
    
    # ByteIR compile
    byteir.compile(mhlo_file, output_mlir_file_name, entry_func=entry_func_name, 
                   target=target, verbose=verbose)
    
    # Run with BRT
    brt_backend = BRTBackend(output_mlir_file_name, cur_device)
    brt_backend.run_with_outputs(torch_inputs, torch_outputs)
    
    # Numerical comparison
    for golden_output, output in zip(golden_outputs, torch_outputs):
        torch.testing.assert_close(golden, output)
```

**Sources:** [tests/numerical_test/execute.py:104-195](), [tests/numerical_test/mlir_tests/cpu_ops/custom_call_byteir_addn.mlir:1-4]()

## 7.4 Versioning and Compatibility

The Byre dialect supports versioned serialization to enable forward and backward compatibility between compiler versions and runtime deployments. This allows models compiled with one version of ByteIR to execute on different runtime versions.

### Serialization Format

Byre modules can be serialized to a bytecode format (`.mlirbc` files) with an explicit version string:

```python
# Serialization at compiler/python/byteir/compile.py:169
byteir.serialize_byre(module, compile_options.byre_serial_version, output_host_mlirbc_path)

# Deserialization at compiler/python/byteir/compile.py:170
deserialized_module = byteir.deserialize_byre(open(output_host_mlirbc_path, "rb").read(), context)
```

The serialization version is specified via `CompileOptions`:

```python
# At compiler/python/byteir/compile.py:27, 42
byre_serial_version: str = "1.0.0"
```

### Version String Format

Version strings follow semantic versioning: `"MAJOR.MINOR.PATCH"`

```python
# Default version at compiler/python/byteir/compile.py:498
byre_serial_version: str = "1.0.0"

# Command-line specification at compiler/python/byteir/tools/compiler.py:26
parser.add_argument("--serial_version", type=str, default="1.0.0", help="byre serialize version")
```

### Compilation with Versioning

All three CUDA backends serialize with the specified version:

```python
# CUDA serialization at compiler/python/byteir/compile.py:168-172
if output_type is OutputType.MLIRBC:
    byteir.serialize_byre(module, compile_options.byre_serial_version, output_host_mlirbc_path)
    deserialized_module = byteir.deserialize_byre(open(output_host_mlirbc_path, "rb").read(), context)
    if (module.operation.get_asm() != deserialized_module.operation.get_asm()):
        raise ValueError("module asm has be changed after byre serialization")
```

The same pattern appears in:
- `_compile_cuda` [compiler/python/byteir/compile.py:168-172]()
- `_compile_cuda_with_ait` [compiler/python/byteir/compile.py:283-287]()
- `_compile_cuda_with_triton` [compiler/python/byteir/compile.py:398-402]()
- `_compile_cpu` [compiler/python/byteir/compile.py:485-489]()

### Serialization Validation

After serialization, ByteIR verifies that deserialization preserves the IR exactly:

```python
# Validation at compiler/python/byteir/compile.py:171-172
if (module.operation.get_asm() != deserialized_module.operation.get_asm()):
    raise ValueError("module asm has be changed after byre serialization")
```

This check ensures:
1. Serialization is lossless
2. Version compatibility is maintained
3. No information is corrupted during encoding/decoding

### Output Type Selection

Users select between human-readable MLIR (`.mlir`) and versioned bytecode (`.mlirbc`):

```python
# Output type enum at compiler/python/byteir/compile.py:13-15
class OutputType(Enum):
    MLIR = "mlir"
    MLIRBC = "mlirbc"

# Selection logic at compiler/python/byteir/compile.py:532-537
output_type = OutputType.MLIR
if output_file_basename.endswith(".mlirbc"):
    output_type = OutputType.MLIRBC
else:
    assert output_file_basename.endswith(".mlir")
```

Only `.mlirbc` files undergo versioned serialization; `.mlir` files remain as text.

### Loading Serialized Artifacts

The runtime and testing infrastructure can load both formats:

```python
# Loading logic at compiler/python/byteir/compile.py:578-582
from byteir._mlir_libs._stablehlo import deserialize_portable_artifact
if input_file_path.endswith(".mlirbc"):
    module_bytes = deserialize_portable_artifact(open(input_file_path, "rb").read())
else:
    module_bytes = open(input_file_path, "r").read()
```

The BRT runtime loads serialized Byre modules:

```python
# Runtime loading at runtime/python/brt/backend.py:25
self.session.load(byre_file_path)
```

### Compatibility Strategy

```mermaid
graph TB
    subgraph "Versioned Artifacts"
        V100["Model v1.0.0<br/>.mlirbc file"]
        V101["Model v1.0.1<br/>.mlirbc file"]
        V110["Model v1.1.0<br/>.mlirbc file"]
    end
    
    subgraph "Runtime Versions"
        RT100["BRT Runtime 1.0.0<br/>Supports: 1.0.x"]
        RT110["BRT Runtime 1.1.0<br/>Supports: 1.0.x, 1.1.x"]
        RT200["BRT Runtime 2.0.0<br/>Supports: 2.0.x"]
    end
    
    subgraph "Compatibility Matrix"
        COMPAT["Compatible<br/>Minor version tolerance"]
        INCOMPAT["Incompatible<br/>Major version mismatch"]
    end
    
    V100 --> COMPAT
    V101 --> COMPAT
    COMPAT --> RT100
    COMPAT --> RT110
    
    V110 --> COMPAT
    
    V100 --> INCOMPAT
    V110 --> INCOMPAT
    INCOMPAT --> RT200
```

**Versioning Compatibility Strategy**

The versioning system follows these compatibility rules:

1. **Major version changes**: Breaking changes, incompatible with previous versions
2. **Minor version changes**: New features, backward compatible
3. **Patch version changes**: Bug fixes, fully compatible

### Version Upgrade Path

When upgrading between versions:

1. **Recompile models**: Generate new `.mlirbc` with updated version
2. **Test compatibility**: Run numerical tests to verify correctness
3. **Deploy incrementally**: Use version-specific runtimes during transition

```python
# Version specification at compiler/python/byteir/tools/compiler.py:35-45
byteir.compile(args.input_mlir_path,
               args.output_host_mlir_path,
               entry_func=args.entry_func,
               target=args.target,
               gpu_arch=args.gpu_arch,
               cpu_arch=args.cpu_arch,
               byre_serial_version=args.serial_version,  # Version control point
               verbose=args.verbose,
               enable_tf32=args.enable_tf32,
               parallelism=args.ait_parallelism,
               disable_byteir_ait_cache=args.disable_byteir_cache)
```

**Sources:** [compiler/python/byteir/compile.py:13-15](), [compiler/python/byteir/compile.py:27](), [compiler/python/byteir/compile.py:168-172](), [compiler/python/byteir/compile.py:498](), [compiler/python/byteir/compile.py:532-537](), [compiler/python/byteir/compile.py:578-582](), [compiler/python/byteir/tools/compiler.py:26]()

---

