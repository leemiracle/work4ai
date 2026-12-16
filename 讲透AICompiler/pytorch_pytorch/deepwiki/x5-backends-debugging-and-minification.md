<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Backends, Debugging, and Minification · fetched 2026-11-17 -->

# Backends, Debugging, and Minification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/distributed/tensor/test_dynamic.py](test/distributed/tensor/test_dynamic.py)
- [test/distributed/test_dynamo_distributed.py](test/distributed/test_dynamo_distributed.py)
- [test/dynamo/_test_compiler_bisector_run_helper.py](test/dynamo/_test_compiler_bisector_run_helper.py)
- [test/dynamo/_triton_extra_import_kernel.py](test/dynamo/_triton_extra_import_kernel.py)
- [test/dynamo/test_after_aot.py](test/dynamo/test_after_aot.py)
- [test/dynamo/test_backends.py](test/dynamo/test_backends.py)
- [test/dynamo/test_compile.py](test/dynamo/test_compile.py)
- [test/dynamo/test_compiler_bisector.py](test/dynamo/test_compiler_bisector.py)
- [test/dynamo/test_debug_utils.py](test/dynamo/test_debug_utils.py)
- [test/dynamo/test_export.py](test/dynamo/test_export.py)
- [test/dynamo/test_fx_graph_runnable.py](test/dynamo/test_fx_graph_runnable.py)
- [test/dynamo/test_minifier.py](test/dynamo/test_minifier.py)
- [test/functorch/test_minifier.py](test/functorch/test_minifier.py)
- [test/inductor/test_choices_composition.py](test/inductor/test_choices_composition.py)
- [test/inductor/test_compile_to_python.py](test/inductor/test_compile_to_python.py)
- [test/inductor/test_config.py](test/inductor/test_config.py)
- [test/inductor/test_debug_graph_dump.py](test/inductor/test_debug_graph_dump.py)
- [test/inductor/test_minifier_utils.py](test/inductor/test_minifier_utils.py)
- [test/inductor/test_provenance_tracing.py](test/inductor/test_provenance_tracing.py)
- [test/lazy/test_generator.py](test/lazy/test_generator.py)
- [test/test_opaque_obj_v2.py](test/test_opaque_obj_v2.py)
- [test/test_utils_config_module.py](test/test_utils_config_module.py)
- [torch/_custom_op/impl.py](torch/_custom_op/impl.py)
- [torch/_dynamo/backends/common.py](torch/_dynamo/backends/common.py)
- [torch/_dynamo/backends/cudagraphs.py](torch/_dynamo/backends/cudagraphs.py)
- [torch/_dynamo/backends/debugging.py](torch/_dynamo/backends/debugging.py)
- [torch/_dynamo/backends/distributed.py](torch/_dynamo/backends/distributed.py)
- [torch/_dynamo/backends/registry.py](torch/_dynamo/backends/registry.py)
- [torch/_dynamo/backends/tvm.py](torch/_dynamo/backends/tvm.py)
- [torch/_dynamo/debug_utils.py](torch/_dynamo/debug_utils.py)
- [torch/_dynamo/repro/__init__.py](torch/_dynamo/repro/__init__.py)
- [torch/_dynamo/repro/after_aot.py](torch/_dynamo/repro/after_aot.py)
- [torch/_dynamo/repro/after_dynamo.py](torch/_dynamo/repro/after_dynamo.py)
- [torch/_dynamo/repro/aoti.py](torch/_dynamo/repro/aoti.py)
- [torch/_dynamo/test_minifier_common.py](torch/_dynamo/test_minifier_common.py)
- [torch/_dynamo/types.py](torch/_dynamo/types.py)
- [torch/_dynamo/variables/script_object.py](torch/_dynamo/variables/script_object.py)
- [torch/_export/serde/schema_check.py](torch/_export/serde/schema_check.py)
- [torch/_functorch/compilers.py](torch/_functorch/compilers.py)
- [torch/_functorch/fx_minifier.py](torch/_functorch/fx_minifier.py)
- [torch/_inductor/__init__.py](torch/_inductor/__init__.py)
- [torch/_inductor/codegen/pallas.py](torch/_inductor/codegen/pallas.py)
- [torch/_inductor/codegen/subgraph.py](torch/_inductor/codegen/subgraph.py)
- [torch/_inductor/compiler_bisector.py](torch/_inductor/compiler_bisector.py)
- [torch/_inductor/debug.py](torch/_inductor/debug.py)
- [torch/_inductor/heuristics/template/tlx.py](torch/_inductor/heuristics/template/tlx.py)
- [torch/_inductor/standalone_compile.py](torch/_inductor/standalone_compile.py)
- [torch/_inductor/subgraph_lowering.py](torch/_inductor/subgraph_lowering.py)
- [torch/_inductor/virtualized.py](torch/_inductor/virtualized.py)
- [torch/_opaque_base.py](torch/_opaque_base.py)
- [torch/_prims/rng_prims.py](torch/_prims/rng_prims.py)
- [torch/ao/ns/fx/n_shadows_utils.py](torch/ao/ns/fx/n_shadows_utils.py)
- [torch/ao/pruning/_experimental/pruner/parametrization.py](torch/ao/pruning/_experimental/pruner/parametrization.py)
- [torch/ao/pruning/sparsifier/utils.py](torch/ao/pruning/sparsifier/utils.py)
- [torch/csrc/Generator.cpp](torch/csrc/Generator.cpp)
- [torch/csrc/Generator.h](torch/csrc/Generator.h)
- [torch/csrc/Module.cpp](torch/csrc/Module.cpp)
- [torch/distributed/fsdp/_optim_utils.py](torch/distributed/fsdp/_optim_utils.py)
- [torch/distributed/pipelining/_IR.py](torch/distributed/pipelining/_IR.py)
- [torch/fx/_lazy_graph_module.py](torch/fx/_lazy_graph_module.py)
- [torch/nn/parallel/distributed.py](torch/nn/parallel/distributed.py)
- [torch/testing/_internal/distributed/distributed_test.py](torch/testing/_internal/distributed/distributed_test.py)
- [torch/utils/_config_module.py](torch/utils/_config_module.py)
- [torch/utils/_config_typing.pyi](torch/utils/_config_typing.pyi)

</details>



This page covers the technical implementation of PyTorch's Dynamo compilation backends registry, debugging utilities, reproduction and minification workflows (`after_dynamo`, `after_aot`), structured logging subsystems (`TORCH_LOGS`), and compiler bisection mechanisms across `torch/_dynamo/`, `torch/_inductor/`, and related packages.

---

## 1. Dynamo Backend Registry and Built-in Backends

TorchDynamo decouples Python frame analysis and graph extraction from backend execution. Any compilation backend registers itself with the central backend registry using `register_backend`, mapping a string name to a compiler callable that accepts an FX `GraphModule` and example inputs.

The core registry functions are defined in `torch/_dynamo/backends/registry.py`, while specialized built-in backends reside across several submodules:
- `eager` and `eager_noexcept`: Execute the extracted FX graph using standard PyTorch eager execution.
- `aot_eager`: Wraps the graph with AOT Autograd for ahead-of-time joint tracing without an external compiler.
- `inductor`: The default PyTorch compiler backend (`torch._inductor`), lowering FX graphs into optimized Triton or C++ kernels.
- `tvm`: Integrates Apache TVM via the Relax frontend (`torch/_dynamo/backends/tvm.py:30-46`).
- `distributed`: Integrates distributed parallel wrappers like `DDPOptimizer` (`torch/_dynamo/backends/distributed.py`).

### Backend Lookup and Invocation Flow (Code Entity Space)

```mermaid
graph TD
    UserCall["torch.compile(model, backend=\"name\")"] --> LookupRegistry["torch._dynamo.backends.registry.lookup_backend(name)"]
    LookupRegistry --> EagerImpl["eager: torch._dynamo.backends.debugging.eager"]
    LookupRegistry --> AotEagerImpl["aot_eager: torch._functorch.aot_autograd.aot_eager"]
    LookupRegistry --> InductorImpl["inductor: torch._inductor.compile_fx.compile_fx"]
    LookupRegistry --> TvmImpl["tvm: torch._dynamo.backends.tvm.tvm"]
    LookupRegistry --> DistImpl["distributed: torch._dynamo.backends.distributed.DDPOptimizer"]
```
Sources: `torch/_dynamo/backends/registry.py`, `torch/_dynamo/backends/tvm.py:28-46`, `test/dynamo/test_backends.py:108-169`

---

## 2. Debugging Utilities and Explain API

When analyzing why a function graph breaks or how many subgraphs are generated, TorchDynamo provides introspection tools like `ExplainWithBackend` and compiler explanation counters.

The `ExplainWithBackend` class (`torch/_dynamo/backends/debugging.py`) intercepts compilation to report graph breaks, execution counts, and reason strings without fully optimizing the code. Developers can inspect graph break explanations, trace user code locations, and evaluate performance bottlenecks via configuration modules (`torch.utils._config_module`).

### Explanation Flow

```mermaid
graph TD
    ExplainCall["torch._dynamo.explain(fn)(*args)"] --> ExplainWrapper["torch._dynamo.backends.debugging.ExplainWithBackend"]
    ExplainWrapper --> TransOp["torch._dynamo.symbolic_convert.InstructionTranslator"]
    TransOp --> CollectReasons["Collect Graph Breaks & Reasons"]
    CollectReasons --> ReportOut["Return Explanation Report"]
```
Sources: `torch/_dynamo/backends/debugging.py`, `test/dynamo/test_backends.py:11-12`

---

## 3. Repro and Minification Flows (`after_dynamo`, `after_aot`)

When compilation fails or produces incorrect results (e.g., accuracy divergence or C++ compilation errors in Inductor), PyTorch captures the graph state and generates a standalone reproduction script.

### Repro Generation and Saving Arguments
- `save_graph_repro` (`torch/_dynamo/repro/after_aot.py:189-194`) serializes the failing FX `GraphModule` and inputs into a self-contained Python script.
- `InputWriter` and `InputReader` (`torch/_dynamo/debug_utils.py:14-17`) handle serialization of complex inputs, including tensor shapes, symbolic dimensions (`ShapeEnv`), strides, storages, and custom opaque classes.
- Distributed execution states (such as process group sizes and ranks) are extracted via `_extract_distributed_info` (`torch/_dynamo/repro/after_aot.py:160-210`) to reconstruct fake process groups during debugging.

### Minification
If a graph is too large to debug, the minification pipeline (`repro_minify` in `torch/_dynamo/repro/after_aot.py:22`) reduces the FX graph by systematically removing nodes while preserving the failure condition (such as compilation crashes or accuracy failures).

### Repro and Minification Pipeline (Code Entity Space)

```mermaid
graph TD
    FailureState["Compilation Exception / Accuracy Failure"] --> SaveRepro["torch._dynamo.repro.after_aot.save_graph_repro / InputWriter"]
    SaveRepro --> StandaloneScript["Standalone Repro Script (.py)"]
    StandaloneScript --> MinifyCall["torch._dynamo.repro.after_aot.repro_minify(options, mod, load_args)"]
    MinifyCall --> FxMinifier["torch._functorch.fx_minifier / Node Elimination"]
    FxMinifier --> MinimalGraph["Minimal Failing FX Graph"]
```
Sources: `torch/_dynamo/repro/after_aot.py:16-25`, `torch/_dynamo/debug_utils.py:14-17`, `test/dynamo/test_after_aot.py:186-194`

---

## 4. Structured Logging and Artifact Registration

PyTorch uses a centralized logging subsystem (`torch._logging`) controlled via the `TORCH_LOGS` environment variable.

### LogRegistry and LogState
The logging configuration is managed by `LogRegistry` and `LogState` in `torch/_logging/_internal.py`. It maps shorthand aliases (e.g., `dynamo`, `inductor`, `fusion`, `recompiles`, `output_code`, `bytecode`, `aot_graphs`) to qualified logger namespaces.

```mermaid
graph TD
    EnvVar["Env Var: TORCH_LOGS=dynamo,inductor,output_code"] --> LogRegistry["torch._logging._internal.LogRegistry"]
    LogRegistry --> LogState["LogState: enable_log() & enable_artifact()"]
    LogState --> FileOutput["Dedicated Trace / File Output: torch.__trace"]
```
Sources: `torch/_logging/_internal.py`, `test/dynamo/test_logging.py:164-196`

---

## 5. Compiler Bisector

To identify which compiler pass, graph transformation, or commit introduced a regression, PyTorch provides bisection utilities that run intermediate representations across different compiler flags or git commits. By integrating with `TORCH_LOGS` trace artifacts and graph IDs (`torch/_dynamo/graph_id_filter.py`), developers can automatically bisect down to the exact failing sub-graph transformation or fused kernel sequence.

Sources: `torch/_dynamo/graph_id_filter.py`, `torch/_logging/_internal.py`

---

