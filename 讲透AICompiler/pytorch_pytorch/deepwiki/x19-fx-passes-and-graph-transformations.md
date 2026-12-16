<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page FX Passes and Graph Transformations · fetched 2026-11-17 -->

# FX Passes and Graph Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/pytorch/torch_trace.sh](.ci/pytorch/torch_trace.sh)
- [aten/src/ATen/detail/MTIAHooksInterface.h](aten/src/ATen/detail/MTIAHooksInterface.h)
- [docs/source/checkpoint.md](docs/source/checkpoint.md)
- [docs/source/mtia.mtia_graph.md](docs/source/mtia.mtia_graph.md)
- [test/autograd/test_logging.py](test/autograd/test_logging.py)
- [test/cpp_extensions/mtia_extension.cpp](test/cpp_extensions/mtia_extension.cpp)
- [test/dynamo/test_activation_checkpointing.py](test/dynamo/test_activation_checkpointing.py)
- [test/dynamo/test_exc.py](test/dynamo/test_exc.py)
- [test/dynamo/test_fx_annotate.py](test/dynamo/test_fx_annotate.py)
- [test/dynamo/test_logging.py](test/dynamo/test_logging.py)
- [test/dynamo/test_regional_inductor.py](test/dynamo/test_regional_inductor.py)
- [test/dynamo/test_wrap_inductor_compiled_regions.py](test/dynamo/test_wrap_inductor_compiled_regions.py)
- [test/functorch/test_aot_joint_with_descriptors.py](test/functorch/test_aot_joint_with_descriptors.py)
- [test/inductor/pallas_expected_failures/CpuTests.test_index_ops_on_expanded_tensor_cpu](test/inductor/pallas_expected_failures/CpuTests.test_index_ops_on_expanded_tensor_cpu)
- [test/inductor/test_benchmark_fusion.py](test/inductor/test_benchmark_fusion.py)
- [test/inductor/test_control_deps.py](test/inductor/test_control_deps.py)
- [test/inductor/test_control_flow.py](test/inductor/test_control_flow.py)
- [test/inductor/test_fp8.py](test/inductor/test_fp8.py)
- [test/inductor/test_fused_attention.py](test/inductor/test_fused_attention.py)
- [test/inductor/test_inplacing_pass.py](test/inductor/test_inplacing_pass.py)
- [test/inductor/test_kernel_benchmark.py](test/inductor/test_kernel_benchmark.py)
- [test/inductor/test_memory.py](test/inductor/test_memory.py)
- [test/inductor/test_pattern_matcher.py](test/inductor/test_pattern_matcher.py)
- [test/inductor/test_torchinductor_opinfo_properties.py](test/inductor/test_torchinductor_opinfo_properties.py)
- [test/inductor/test_utils.py](test/inductor/test_utils.py)
- [test/inductor/test_warnings.py](test/inductor/test_warnings.py)
- [test/jit/test_recursive_script.py](test/jit/test_recursive_script.py)
- [test/test_cpp_extensions_mtia_backend.py](test/test_cpp_extensions_mtia_backend.py)
- [test/test_fx_experimental.py](test/test_fx_experimental.py)
- [test/test_logging.py](test/test_logging.py)
- [test/test_maskedtensor.py](test/test_maskedtensor.py)
- [test/test_triton_utils.py](test/test_triton_utils.py)
- [torch/_dynamo/device_interface.py](torch/_dynamo/device_interface.py)
- [torch/_functorch/_activation_checkpointing/remat_using_tags_for_fwd_loss_bwd_graph_pass.py](torch/_functorch/_activation_checkpointing/remat_using_tags_for_fwd_loss_bwd_graph_pass.py)
- [torch/_functorch/_aot_autograd/graph_capture.py](torch/_functorch/_aot_autograd/graph_capture.py)
- [torch/_functorch/_aot_autograd/logging_utils.py](torch/_functorch/_aot_autograd/logging_utils.py)
- [torch/_higher_order_ops/passes/inline_invoke_subgraph.py](torch/_higher_order_ops/passes/inline_invoke_subgraph.py)
- [torch/_higher_order_ops/wrap.py](torch/_higher_order_ops/wrap.py)
- [torch/_inductor/fx_passes/control_dependencies.py](torch/_inductor/fx_passes/control_dependencies.py)
- [torch/_inductor/fx_passes/freezing_patterns.py](torch/_inductor/fx_passes/freezing_patterns.py)
- [torch/_inductor/fx_passes/fuse_attention.py](torch/_inductor/fx_passes/fuse_attention.py)
- [torch/_inductor/fx_passes/post_grad.py](torch/_inductor/fx_passes/post_grad.py)
- [torch/_inductor/fx_passes/reduced_atomic_contention.py](torch/_inductor/fx_passes/reduced_atomic_contention.py)
- [torch/_inductor/fx_passes/reinplace.py](torch/_inductor/fx_passes/reinplace.py)
- [torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_28.py](torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_28.py)
- [torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_29.py](torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_29.py)
- [torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_30.py](torch/_inductor/fx_passes/serialized_patterns/_sfdp_pattern_30.py)
- [torch/_inductor/fx_utils.py](torch/_inductor/fx_utils.py)
- [torch/_inductor/pattern_matcher.py](torch/_inductor/pattern_matcher.py)
- [torch/_inductor/utils.py](torch/_inductor/utils.py)
- [torch/_logging/_internal.py](torch/_logging/_internal.py)
- [torch/_logging/_registrations.py](torch/_logging/_registrations.py)
- [torch/_subclasses/_fake_tensor_utils.py](torch/_subclasses/_fake_tensor_utils.py)
- [torch/csrc/mtia/Module.cpp](torch/csrc/mtia/Module.cpp)
- [torch/distributed/_composable/checkpoint_activation.py](torch/distributed/_composable/checkpoint_activation.py)
- [torch/fx/experimental/recording.py](torch/fx/experimental/recording.py)
- [torch/fx/experimental/sym_node.py](torch/fx/experimental/sym_node.py)
- [torch/fx/experimental/validator.py](torch/fx/experimental/validator.py)
- [torch/fx/passes/dialect/common/cse_pass.py](torch/fx/passes/dialect/common/cse_pass.py)
- [torch/fx/passes/graph_manipulation.py](torch/fx/passes/graph_manipulation.py)
- [torch/fx/passes/infra/pass_manager.py](torch/fx/passes/infra/pass_manager.py)
- [torch/fx/passes/pass_manager.py](torch/fx/passes/pass_manager.py)
- [torch/fx/passes/regional_inductor.py](torch/fx/passes/regional_inductor.py)
- [torch/fx/passes/regional_inductor_invoke_subgraph.py](torch/fx/passes/regional_inductor_invoke_subgraph.py)
- [torch/fx/passes/split_module.py](torch/fx/passes/split_module.py)
- [torch/fx/proxy.py](torch/fx/proxy.py)
- [torch/fx/traceback.py](torch/fx/traceback.py)
- [torch/jit/_script.py](torch/jit/_script.py)
- [torch/mtia/__init__.py](torch/mtia/__init__.py)
- [torch/mtia/mtia_graph.py](torch/mtia/mtia_graph.py)
- [torch/testing/_internal/inductor_utils.py](torch/testing/_internal/inductor_utils.py)
- [torch/utils/_triton.py](torch/utils/_triton.py)
- [torch/utils/checkpoint.py](torch/utils/checkpoint.py)

</details>



The FX pass infrastructure forms a critical part of PyTorch's compilation stack, providing a flexible and extensible mechanism for transforming, optimizing, and canonicalizing `torch.fx.GraphModule` artifacts. These passes operate across various compilation phases, including before gradient computation (pre-grad), during joint forward-backward graph construction, and after functionalization (post-grad), preparing the graph for efficient lowering and backend code generation.

---

## FX Pass Pipeline Overview

PyTorch’s compilation pipeline utilizes FX passes organized by their timing relative to autograd and graph transformations:

| Phase           | Description                                                           | Key Entry Point                                                                                  |
|-----------------|-----------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| **Pre-Grad**    | High-level graph simplifications, normalization, and fusions before autograd. | `pre_grad_passes` in `torch._inductor.fx_passes.pre_grad` (referenced via `torch._inductor.fx_passes.post_grad`) [torch/_inductor/fx_passes/post_grad.py:69]() |
| **Joint Graph** | Optimizations on the combined forward-backward graph, including constant folding and pattern-based transforms. | `joint_graph_passes` in `torch._inductor.fx_passes.joint_graph` [torch/_inductor/fx_passes/joint_graph.py:47-60]() |
| **Post-Grad**   | Final optimizations and cleanups on the normalized, functionalized graph, typically right before lowering to Inductor IR. | `post_grad_passes` in `torch._inductor.fx_passes.post_grad` [torch/_inductor/fx_passes/post_grad.py:179-184]()  |

Each phase maintains independent patterns and transformations relevant to its compilation context. The passes are modular and extendable, often wrapped by observers to track transformations and diagnostics.

### Data Flow through FX Passes in torch.compile

Compilation Pipeline Pass Ordering
```mermaid
graph TD
    subgraph "Tracing and FX Graph Generation"
        A["Python code / TorchDynamo capture"] --> B["torch.fx.GraphModule"]
    end

    subgraph "Pre-Grad Passes"
        B --> PG["pre_grad_passes (normalization, fusion)"]
    end

    subgraph "Joint Graph Passes"
        PG --> JG["joint_graph_passes"]
        JG --> CF["ConstantFolder"]
        JG --> INIT["lazy_init (pad_mm, sfdp, misc)"]
    end

    subgraph "Post-Grad Passes"
        INIT --> RP["_remove_profiler_ops"]
        RP --> PM["PatternMatcherPass (post_grad_passes)"]
        PM --> RI["reinplace_inplaceable_ops"]
        RI --> PO["partitioned_scatter_optimization_pass"]
        PO --> DDP["fuse_ddp_communication"]
    end

    subgraph "Backend Lowering"
        DDP --> L["GraphLowering (to Inductor IR)"]
    end
```

**Sources:** [torch/_inductor/fx_passes/post_grad.py:66-74](), [torch/_inductor/fx_passes/post_grad.py:179-184](), [torch/_inductor/fx_passes/joint_graph.py:16](), [torch/_inductor/fx_passes/joint_graph.py:47-60]()

---

## Pattern Matcher Infrastructure

The core mechanism driving most FX graph transformations is the **Pattern Matcher**, implemented primarily in `torch._inductor.pattern_matcher`.

### Overview

- Patterns are defined as pairs of **search** and **replacement** functions.
- Registration is done via `register_replacement` or `register_graph_pattern`, which convert search functions into internal graph patterns for matching [torch/_inductor/pattern_matcher.py:6-14]() [torch/_inductor/pattern_matcher.py:50-51]().
- The match DAG is represented by a graph of `PatternExpr` nodes [torch/_inductor/pattern_matcher.py:31-34]().
- `PatternMatcherPass` is parameterized by a **subsystem** name, enabling independent pattern sets (e.g., joint graph, post-grad) [torch/_inductor/fx_passes/post_grad.py:79-81]().

### Key Classes and Concepts

| Symbol / Class               | Description                                                                                  |
|-----------------------------|----------------------------------------------------------------------------------------------|
| `PatternMatcherPass`         | Container for a group of patterns applied sequentially; constructed with a `subsystem` name. [torch/_inductor/pattern_matcher.py:49-50]() [torch/_inductor/fx_passes/post_grad.py:79-81]() |
| `register_replacement`       | Decorates search/replace functions to trace them into a graph transformation. [torch/_inductor/pattern_matcher.py:51]() |
| `Match`                     | Holds successful match results, including nodes and matched arguments. [torch/_inductor/pattern_matcher.py:32-33]() [torch/_inductor/pattern_matcher.py:46]() |
| `Arg`, `KeywordArg`          | Placeholders within pattern definitions to match nodes or keyword-arguments. [torch/_inductor/pattern_matcher.py:35-36]() [torch/_inductor/pattern_matcher.py:44]() |
| `MULTIPLE`                   | Sentinel symbol indicating multiple quantities can be matched. [torch/_inductor/pattern_matcher.py:157-158]() |

### Metadata and Provenance
When a match is found, metadata is transferred from the old nodes to the new nodes using `_transfer_meta`. This includes `stack_trace`, `val` (FakeTensor metadata), and provenance tracking if enabled via `config.effective_provenance_tracking_level` [torch/_inductor/pattern_matcher.py:161-190]().

**Sources:** [torch/_inductor/pattern_matcher.py:6-34](), [torch/_inductor/pattern_matcher.py:46-51](), [torch/_inductor/pattern_matcher.py:157-190](), [torch/_inductor/fx_passes/post_grad.py:79-81]()

---

## Important Optimization Passes

### Joint Graph Passes
These operate on the combined forward-backward graph to optimize across the autograd boundary.

- **No-op Removal**: Eliminates trivial arithmetic like `x + 0`, `x * 1`, or `x / 1`. It uses `fake_tensors_eq` to ensure the replacement is safe, checking shape, device, and dtype [torch/_inductor/fx_passes/joint_graph.py:95-172]().
- **Lossless Cast Widening**: Identifies floating-point casts that do not discard precision or range (e.g., `float16` to `float32`) and simplifies them if redundant [torch/_inductor/fx_passes/joint_graph.py:63-81]().
- **Initialization**: `lazy_init` sets up patterns for specialized kernels like `pad_mm` (matrix multiplication padding) and `sfdp` (scaled dot product attention) [torch/_inductor/fx_passes/joint_graph.py:84-93]().

### Post-Grad Passes
Applied after functionalization and differentiation, right before lowering to Inductor IR.

- **Profiler Ops Removal**: Erases `record_function` enter/exit nodes from the graph to prevent them from blocking fusion [torch/_inductor/fx_passes/post_grad.py:95-116]().
- **Random Ops Ordering**: If `config.fallback_random` is set, this pass chains nondeterministic seeded nodes (e.g., random generators) using `control_deps` to preserve their original program order [torch/_inductor/fx_passes/post_grad.py:126-144]().
- **Reinplace Transformation**: The `reinplace_inplaceable_ops` pass converts functional ATen ops back to their in-place versions (e.g., `aten.add` to `aten.add_`) when it is safe to mutate the input buffer [torch/_inductor/fx_passes/reinplace.py:71]() [torch/_inductor/fx_passes/post_grad.py:71]().

**Sources:** [torch/_inductor/fx_passes/joint_graph.py:63-172](), [torch/_inductor/fx_passes/post_grad.py:95-144](), [torch/_inductor/fx_passes/reinplace.py:71]()

---

## Code Entity Mapping

This diagram maps high-level pass concepts to the specific code entities that implement them in the Inductor subsystem.

Pass Infrastructure Code Mapping
```mermaid
graph LR
    subgraph "Pattern Matcher Core"
        PM_BASE["PatternMatcherPassBase"]
        REG_REP["register_replacement"]
        MATCH_OBJ["Match"]
    end

    subgraph "Inductor Pass Definitions"
        PG_PASS["post_grad_passes"]
        JG_PASS["joint_graph_passes"]
        REINPLACE["reinplace_inplaceable_ops"]
    end

    subgraph "Pattern Matcher Utilities"
        ARG["Arg"]
        KWARG["KeywordArg"]
        MULT["MULTIPLE"]
    end

    PG_PASS -- "uses" --> PM_BASE
    JG_PASS -- "uses" --> PM_BASE
    REINPLACE -- "invoked by" --> PG_PASS
    REG_REP -- "produces" --> MATCH_OBJ
    MATCH_OBJ -- "contains" --> ARG
```

**Sources:** [torch/_inductor/pattern_matcher.py:20-53](), [torch/_inductor/pattern_matcher.py:78-80](), [torch/_inductor/fx_passes/post_grad.py:79-81](), [torch/_inductor/fx_passes/reinplace.py:71]()

---

## Pattern Matching Examples

### Matrix Multiplication Fusion
The pattern matcher is used to find sequences of matrix multiplications that can be fused. For instance, `torch.add(torch.mm(a, b), torch.mm(c, d))` can be matched and replaced with a single fused kernel if the dimensions are compatible [test/inductor/test_pattern_matcher.py:118-138]().

### Scatter Optimization
`partitioned_scatter_optimization_pass` targets scatter operations to reduce atomic contention, which is critical for performance on high-end GPUs [torch/_inductor/fx_passes/post_grad.py:70]().

### Specialized Dtypes (FP8)
Pattern matching facilitates the lowering of FP8 operations. For example, `scaled_mm` patterns are registered to handle specialized hardware support for FP8 on SM90 (H100) and other architectures [test/inductor/test_fp8.py:18-24]().

---

## Debugging and Observability

The `GraphTransformObserver` is used to monitor transformations within the FX passes. It tracks which passes are applied and can be used to debug why a specific optimization did or did not trigger [torch/_inductor/pattern_matcher.py:78-80]().

Additionally, Inductor provides structured logging via `trace_structured` to record the state of the graph before and after passes [torch/_inductor/fx_passes/post_grad.py:24]().

**Sources:** [torch/_inductor/fx_passes/post_grad.py:24](), [torch/_inductor/pattern_matcher.py:78-80](), [test/inductor/test_pattern_matcher.py:118-138]()

---

