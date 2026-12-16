<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Compilation Cache and Code Storage · fetched 2026-11-19 -->

# Compilation Cache and Code Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dynamo/_test_compiler_bisector_run_helper.py](test/dynamo/_test_compiler_bisector_run_helper.py)
- [test/dynamo/test_aot_autograd_cache.py](test/dynamo/test_aot_autograd_cache.py)
- [test/dynamo/test_compiler_bisector.py](test/dynamo/test_compiler_bisector.py)
- [test/dynamo/test_export.py](test/dynamo/test_export.py)
- [test/functorch/test_compile_to_python.py](test/functorch/test_compile_to_python.py)
- [test/inductor/test_codecache.py](test/inductor/test_codecache.py)
- [test/inductor/test_compile_to_python.py](test/inductor/test_compile_to_python.py)
- [test/inductor/test_config.py](test/inductor/test_config.py)
- [test/test_utils_config_module.py](test/test_utils_config_module.py)
- [tools/linter/adapters/docstring_linter-grandfather.json](tools/linter/adapters/docstring_linter-grandfather.json)
- [torch/_functorch/_aot_autograd/autograd_cache.py](torch/_functorch/_aot_autograd/autograd_cache.py)
- [torch/_functorch/_aot_autograd/codegen.py](torch/_functorch/_aot_autograd/codegen.py)
- [torch/_functorch/_aot_autograd/frontend_utils.py](torch/_functorch/_aot_autograd/frontend_utils.py)
- [torch/_functorch/_aot_autograd/standalone_runtime.py](torch/_functorch/_aot_autograd/standalone_runtime.py)
- [torch/_functorch/_aot_autograd/to_standalone_python.py](torch/_functorch/_aot_autograd/to_standalone_python.py)
- [torch/_functorch/_aot_autograd/utils.py](torch/_functorch/_aot_autograd/utils.py)
- [torch/_functorch/aot_autograd.py](torch/_functorch/aot_autograd.py)
- [torch/_inductor/__init__.py](torch/_inductor/__init__.py)
- [torch/_inductor/autoheuristic/artifacts/_PadMMA100.py](torch/_inductor/autoheuristic/artifacts/_PadMMA100.py)
- [torch/_inductor/autoheuristic/artifacts/_PadMMH200.py](torch/_inductor/autoheuristic/artifacts/_PadMMH200.py)
- [torch/_inductor/codecache.py](torch/_inductor/codecache.py)
- [torch/_inductor/codegen/xpu/compile_utils.py](torch/_inductor/codegen/xpu/compile_utils.py)
- [torch/_inductor/codegen/xpu/xpu_env.py](torch/_inductor/codegen/xpu/xpu_env.py)
- [torch/_inductor/compiler_bisector.py](torch/_inductor/compiler_bisector.py)
- [torch/_inductor/cpu_vec_isa.py](torch/_inductor/cpu_vec_isa.py)
- [torch/_inductor/standalone_compile.py](torch/_inductor/standalone_compile.py)
- [torch/_inductor/test_case.py](torch/_inductor/test_case.py)
- [torch/utils/_config_module.py](torch/utils/_config_module.py)
- [torch/utils/_config_typing.pyi](torch/utils/_config_typing.pyi)

</details>



This document describes the multi-layered caching infrastructure, code storage mechanisms, standalone compilation pipeline, asynchronous workers, and static Triton launchers within TorchInductor and PyTorch's compilation stack (`torch.compile`). It provides technical details on how compiled FX graphs, AOT Autograd graphs, generated Python wrappers, GPU binaries (`cubins`/`hsaco`), and persistent autotuning metadata are stored, retrieved, and managed.

---

## 1. Overview of Caching Layers

TorchInductor's caching hierarchy eliminates redundant compilation overhead across different granularities, supporting fast repeated execution, offline serialization, and distributed training synchronization.

| Cache Layer            | Cached Entity                        | Purpose                                                              | Key File & Implementation                              |
|-----------------------|------------------------------------|----------------------------------------------------------------------|--------------------------------------------------------|
| **Graph Level Cache**  | `CompiledFxGraph`                  | Caches entire compiled FX graphs + wrappers keyed on FX graph & metadata | `torch._inductor.codecache.FxGraphCache` [torch/_inductor/codecache.py:48-48]() |
| **AOT Autograd Cache** | Forward/backward joint graphs      | Caches result of AOTAutograd joint tracing and compilation             | `torch._functorch._aot_autograd.autograd_cache.AOTAutogradCache` [torch/_functorch/_aot_autograd/autograd_cache.py:32-32]() |
| **Python Wrapper Cache** | Python/Triton kernel wrapper code | Stores generated Python wrappers and Triton kernel source text        | `torch._inductor.codecache.PyCodeCache` [torch/_inductor/codecache.py:51-51]()  |
| **GPU Binary Cache**   | Compiled CUDA/ROCm binary libraries | Stores compiled binary objects (`.so`/`.dll`/`.dylib` & GPU cubin/hsaco) | `torch._inductor.codecache.CUDACodeCache` [torch/_inductor/codecache.py:47-47]() |
| **Autotuning Cache**   | Kernel runtime configurations      | Stores optimal kernel launch parameters (block sizes, tiling, etc.)   | `torch._inductor.runtime.autotune_cache` [torch/_inductor/codecache.py:148-148]() |

Sources: [torch/_inductor/codecache.py:44-51](), [torch/_functorch/_aot_autograd/autograd_cache.py:30-49](), [torch/_inductor/codecache.py:143-150]()

---

## 2. FxGraphCache and AOTAutogradCache

### AOTAutogradCache: Caching AOT Autograd Outputs

The `AOTAutogradCache` [torch/_functorch/_aot_autograd/autograd_cache.py:32-32]() caches the outputs of the AOT Autograd transformation phase, which produces both forward and backward FX graphs wrapped in an `AOTAutogradResult` [torch/_functorch/_aot_autograd/autograd_cache.py:73-83]().

- Uses the `AOTAutogradCachePickler` [torch/_functorch/_aot_autograd/autograd_cache.py:33-33]() to serialize and deserialize artifacts.
- Performs strict cacheability checks via `check_node_safe` [torch/_functorch/_aot_autograd/autograd_cache.py:37-37]() to ensure FX graph nodes contain only safe, cacheable operators.
- Computes cache keys by hashing the input FX graph and `CacheableAOTConfig` [torch/_functorch/_aot_autograd/autograd_cache.py:40-40]() using `autograd_cache_key` [torch/_functorch/_aot_autograd/autograd_cache.py:34-34]().
- Supports distributed synchronization via `sync_cache_decision_cross_ranks` [torch/_functorch/_aot_autograd/autograd_cache.py:152-204]() to ensure all ranks agree on a cache hit before proceeding, preventing hangs during collective operations.

Sources: [torch/_functorch/_aot_autograd/autograd_cache.py:30-49](), [torch/_functorch/_aot_autograd/autograd_cache.py:152-204]()

### FxGraphCache: Caching Complete Compiled FxGraph Results

`FxGraphCache` [torch/_inductor/codecache.py:48-48]() caches fully compiled FX graphs encompassing the lowered FX `GraphModule`, metadata guards, and the compiled `CompiledFxGraph` [torch/_inductor/codecache.py:146-146]() output code object.

Keys for this cache are constructed using specific strategies defined in `torch._inductor.cache_key`:
- `FX_GRAPH_CACHE_KEY_STRATEGY` [torch/_inductor/codecache.py:143-143]() handles structural details of the FX graph.
- `SYSTEM_CACHE_KEY_STRATEGY` [torch/_inductor/codecache.py:144-144]() hashes the system/device environment, including CUDA versions and hardware properties [torch/_inductor/codecache.py:161-175]().
- `ShapeEnv` [torch/_inductor/codecache.py:134-135]() constraints are hashed to ensure compatibility with dynamic shape specialization.

Sources: [torch/_inductor/codecache.py:39-51](), [torch/_inductor/cache_key.py:33-40]()

### Diagram: Cache Key Computation and FxGraphCache Data Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLGM["UserGraphModule"]
        NLSHAPE["ShapeEnvAndGuards"]
        NLCFG["CompilerConfig"]
        NLDEVICE["SystemDeviceInfo"]
    end

    subgraph "CodeEntitySpace"
        GMHASH["FX_GRAPH_CACHE_KEY_STRATEGY"]
        SHAPEHASH["CacheKeyStrategy"]
        CFGHASH["CODE_CACHE_KEY_STRATEGY"]
        SYSINFO["SYSTEM_CACHE_KEY_STRATEGY"]
        COMBINE["sha256_hash"]
        FGCACHE["FxGraphCache"]
        FPICKLER["FxGraphCachePickler"]
        CFGOBJ["CompiledFxGraph"]
    end

    NLGM --> GMHASH
    NLSHAPE --> SHAPEHASH
    NLCFG --> CFGHASH
    NLDEVICE --> SYSINFO

    GMHASH --> COMBINE
    SHAPEHASH --> COMBINE
    CFGHASH --> COMBINE
    SYSINFO --> COMBINE

    COMBINE --> FGCACHE
    FGCACHE --> FPICKLER
    FPICKLER --> CFGOBJ
```

Sources: [torch/_inductor/codecache.py:45-50](), [torch/_inductor/cache_key.py:33-40](), [torch/_inductor/codecache.py:141-146]()

---

## 3. Code Cache and Binary Storage

### PyCodeCache: Python and Triton Wrapper Code

`PyCodeCache` [torch/_inductor/codecache.py:51-51]() manages the caching and retrieval of generated Python source files that wrap compiled kernels. Loading is performed via `_reload_python_module` [torch/_inductor/codecache.py:102-102](), which dynamically imports the generated Python file as a module.

Sources: [torch/_inductor/codecache.py:48-52](), [torch/_inductor/runtime/compile_tasks.py:102-102]()

### CUDACodeCache: GPU Binary Caching and Compilation

`CUDACodeCache` [torch/_inductor/codecache.py:47-47]() stores compiled binaries such as CUDA cubin objects or ROCm hsaco shared libraries. It interfaces with `CppBuilder` [torch/_inductor/cpp_builder.py:80-81]() which invokes toolchain compilers like `nvcc` or `g++`.

- `convert_cubin_to_obj` [torch/_inductor/cpp_builder.py:79-79]() and `batch_convert_cubins_to_obj` [torch/_inductor/cpp_builder.py:78-78]() package GPU binaries into host object files.
- Compilation outputs are cached and linked into shared libraries using `CppBuilder`.

Sources: [torch/_inductor/codecache.py:44-48](), [torch/_inductor/cpp_builder.py:74-90]()

### Diagram: Compilation Code Generation and Linking Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GENCODE["GeneratedTritonAndCppSource"]
    end

    subgraph "CodeEntitySpace"
        PYCACHE["PyCodeCache"]
        CUCACHE["CUDACodeCache"]
        BUILDER["CppBuilder"]
        COMPILER["get_cpp_compiler"]
        SHAREDLIB["CDLLLoadedLibrary"]
    end

    GENCODE --> PYCACHE
    GENCODE --> CUCACHE
    CUCACHE --> BUILDER
    BUILDER --> COMPILER
    COMPILER --> SHAREDLIB
```

Sources: [torch/_inductor/codecache.py:44-52](), [torch/_inductor/cpp_builder.py:74-90]()

---

## 4. Standalone Compile and Cache Artifacts

PyTorch supports standalone compilation via `standalone_compile`, which serializes and packages inductor artifacts independently of live Dynamo tracing sessions [torch/_inductor/standalone_compile.py:49-65]().

- **`CompiledArtifact`**: Abstract base class representing inductor cache artifacts that can be invoked, saved, or loaded [torch/_inductor/standalone_compile.py:49-76]().
- **`CacheCompiledArtifact`**: Subclass tied to `torch.compiler.save_cache_artifacts` and `torch.compiler.load_cache_artifacts` [torch/_inductor/standalone_compile.py:125-128](). Serializes artifacts into binary streams or unpacked folders for ahead-of-time deployment.

Sources: [torch/_inductor/standalone_compile.py:49-122](), [torch/_inductor/standalone_compile.py:125-176]()

---

## 5. Asynchronous Compilation and Worker Interaction

Inductor uses process pools and asynchronous primitives to offload heavy compilation tasks asynchronously, preventing the main thread from blocking during graph lowering and autotuning.

- **`AsyncCompile`**: Manages asynchronous submission of compilation tasks.
- **`SubprocPool`**: Handles subprocess worker lifecycle, task queueing, and liveness monitoring.
- **`CodeCacheFuture`**: Represents the asynchronous result of a compilation task; calling `.result()` blocks until the worker thread or subprocess completes building the binary or shared library.

Sources: [torch/_inductor/codecache.py:26-36](), [torch/_inductor/standalone_compile.py:49-76]()

---

## 6. Static Triton Launchers and Persistent Autotuning Cache

- **Static Triton Launchers**: Optimized C++ and Python launch paths bypass dynamic Python overhead when invoking Triton kernels, binding grid dimensions and arguments directly at compile time.
- **Autotuning Cache**: Kernel runtime configurations and benchmarking choices are persisted via `autotune_cache` [torch/_inductor/codecache.py:148-148]() and packaged using `AutotuneCacheBundler` [torch/_inductor/codecache.py:149-149]() into the compiled graph structure for reuse across process boundaries.

Sources: [torch/_inductor/codecache.py:146-150](), [test/inductor/test_codecache.py:171-173]()

---

