<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page AOT Autograd Pipeline · fetched 2026-11-17 -->

# AOT Autograd Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/FunctionalStorageImpl.h](aten/src/ATen/FunctionalStorageImpl.h)
- [aten/src/ATen/core/VariableHooksInterface.h](aten/src/ATen/core/VariableHooksInterface.h)
- [test/dynamo/test_aot_autograd.py](test/dynamo/test_aot_autograd.py)
- [test/dynamo/test_structured_trace.py](test/dynamo/test_structured_trace.py)
- [test/dynamo/test_utils.py](test/dynamo/test_utils.py)
- [test/functorch/common_utils.py](test/functorch/common_utils.py)
- [test/functorch/test_ac_knapsack.py](test/functorch/test_ac_knapsack.py)
- [test/functorch/test_ac_logging.py](test/functorch/test_ac_logging.py)
- [test/functorch/test_aotdispatch.py](test/functorch/test_aotdispatch.py)
- [test/functorch/test_codegen_backward_epilogue.py](test/functorch/test_codegen_backward_epilogue.py)
- [test/functorch/test_codegen_backward_prologue.py](test/functorch/test_codegen_backward_prologue.py)
- [test/functorch/test_codegen_debug_assert.py](test/functorch/test_codegen_debug_assert.py)
- [test/functorch/test_codegen_dedup.py](test/functorch/test_codegen_dedup.py)
- [test/functorch/test_codegen_mutation_epilogue.py](test/functorch/test_codegen_mutation_epilogue.py)
- [test/functorch/test_codegen_output_alias.py](test/functorch/test_codegen_output_alias.py)
- [test/functorch/test_codegen_runtime_wrapper.py](test/functorch/test_codegen_runtime_wrapper.py)
- [test/functorch/test_eager_transforms.py](test/functorch/test_eager_transforms.py)
- [test/functorch/test_source_emit.py](test/functorch/test_source_emit.py)
- [test/functorch/test_subclass_codegen.py](test/functorch/test_subclass_codegen.py)
- [test/inductor/test_alignment.py](test/inductor/test_alignment.py)
- [test/inductor/test_auto_functionalize.py](test/inductor/test_auto_functionalize.py)
- [test/inductor/test_backward_symint_guards.py](test/inductor/test_backward_symint_guards.py)
- [test/test_functionalization.py](test/test_functionalization.py)
- [torch/_C/_functionalization.pyi](torch/_C/_functionalization.pyi)
- [torch/_dynamo/compiled_autograd.py](torch/_dynamo/compiled_autograd.py)
- [torch/_functorch/_activation_checkpointing/ac_logging_utils.py](torch/_functorch/_activation_checkpointing/ac_logging_utils.py)
- [torch/_functorch/_activation_checkpointing/min_cut.py](torch/_functorch/_activation_checkpointing/min_cut.py)
- [torch/_functorch/_aot_autograd/aot_autograd_result.py](torch/_functorch/_aot_autograd/aot_autograd_result.py)
- [torch/_functorch/_aot_autograd/collect_metadata_analysis.py](torch/_functorch/_aot_autograd/collect_metadata_analysis.py)
- [torch/_functorch/_aot_autograd/functional_utils.py](torch/_functorch/_aot_autograd/functional_utils.py)
- [torch/_functorch/_aot_autograd/graph_capture_wrappers.py](torch/_functorch/_aot_autograd/graph_capture_wrappers.py)
- [torch/_functorch/_aot_autograd/graph_compile.py](torch/_functorch/_aot_autograd/graph_compile.py)
- [torch/_functorch/_aot_autograd/input_output_analysis.py](torch/_functorch/_aot_autograd/input_output_analysis.py)
- [torch/_functorch/_aot_autograd/runtime_wrappers.py](torch/_functorch/_aot_autograd/runtime_wrappers.py)
- [torch/_functorch/_aot_autograd/schemas.py](torch/_functorch/_aot_autograd/schemas.py)
- [torch/_functorch/_aot_autograd/source_emit.py](torch/_functorch/_aot_autograd/source_emit.py)
- [torch/_functorch/_aot_autograd/subclass_codegen.py](torch/_functorch/_aot_autograd/subclass_codegen.py)
- [torch/_functorch/_aot_autograd/subclass_utils.py](torch/_functorch/_aot_autograd/subclass_utils.py)
- [torch/_functorch/partitioners.py](torch/_functorch/partitioners.py)
- [torch/csrc/autograd/variable.h](torch/csrc/autograd/variable.h)
- [torch/nativert/OVERVIEW.md](torch/nativert/OVERVIEW.md)
- [torchgen/gen_functionalization_type.py](torchgen/gen_functionalization_type.py)

</details>



## Purpose and Scope

This page provides an in-depth technical description of the AOT (Ahead-Of-Time) Autograd pipeline within PyTorch's compilation system (`torch._functorch._aot_autograd`). The pipeline transforms Python functions capturing both forward and backward computations into optimized compiled graphs, ready for backend code generation (such as TorchInductor). The pipeline handles key challenges including in-place mutation functionalization, aliasing/view analysis, joint graph tracing of forward and backward passes, runtime wrapper generation, tensor subclass handling, and min-cut graph partitioning for memory-performance tradeoffs.

---

## Pipeline Overview

The AOT Autograd pipeline consists primarily of functionalization, metadata collection, graph capture, partitioning, compilation, and runtime wrapper generation. The pipeline flow can be summarized as follows:

**Diagram: AOT Autograd Pipeline Flow**
```mermaid
flowchart TD
  A["aot_function / aot_module"] --> B["create_aot_state\n(torch/_functorch/aot_autograd.py)"]
  B --> C["run_functionalized_fw_and_collect_metadata\n(torch/_functorch/_aot_autograd/collect_metadata_analysis.py)"]
  C --> D["ViewAndMutationMeta\n(torch/_functorch/_aot_autograd/schemas.py)"]
  D --> E["aot_stage1_graph_capture\n(torch/_functorch/_aot_autograd/graph_compile.py)"]
  E --> F{"needs_autograd?"}
  F -- "Yes" --> G["aot_dispatch_autograd_graph\n(torch/_functorch/_aot_autograd/graph_capture_wrappers.py)"]
  F -- "No" --> H["aot_dispatch_base_graph\n(torch/_functorch/_aot_autograd/graph_capture_wrappers.py)"]
  G --> I["Joint FX Graph (forward + backward ops)"]
  H --> J["Inference FX Graph (forward ops only)"]
  I --> K["aot_stage2_compile\n(torch/_functorch/_aot_autograd/graph_compile.py)"]
  J --> K
  K --> L{"needs_autograd?"}
  L -- "Yes" --> M["aot_stage2_autograd\n(partition joint graph into fwd/bwd)"]
  L -- "No" --> N["aot_stage2_inference\n(compile forward-only graph)"]
  M --> O["Compiled forward + backward functions\n(wrapped in AOTDispatchAutograd)"]
  N --> P["Compiled inference function\n(wrapped in RuntimeWrapper)"]
```

Sources: [torch/_functorch/_aot_autograd/graph_compile.py:1-196](), [torch/_functorch/_aot_autograd/runtime_wrappers.py:184-210]()

---

## Key Data Structures and Configurations

### Core Data Classes

| Dataclass | Description | File Location |
| --- | --- | --- |
| `AOTConfig` | Static configuration parameters for the pipeline including compilers, partitioners, decompositions, and flags. | `torch/_functorch/_aot_autograd/schemas.py` |
| `ViewAndMutationMeta` | Provides per-input and per-output aliasing and mutation metadata that guides downstream handling. | `torch/_functorch/_aot_autograd/schemas.py` |
| `InputAliasInfo` | Metadata per input tensor describing mutations and autograd flags. | `torch/_functorch/_aot_autograd/schemas.py` |
| `OutputAliasInfo` | Enumerates how each output relates to inputs or intermediates, indicating alias type and whether requires grad. | `torch/_functorch/_aot_autograd/schemas.py` |
| `SubclassMeta` | Metadata enabling support for tensor subclasses through the pipeline. | `torch/_functorch/_aot_autograd/schemas.py` |
| `RuntimeWrapper` | Wrapper class adding mutation and aliasing handling at runtime after compiled graph invocation. | `torch/_functorch/_aot_autograd/runtime_wrappers.py` |

Sources: [torch/_functorch/_aot_autograd/schemas.py:83-148](), [torch/_functorch/_aot_autograd/runtime_wrappers.py:193-210]()

---

## Stage 1: Functionalization and Metadata Collection

The initial step runs a functionalized pass to inspect mutations and aliasing:
- Inputs are wrapped via `FakeTensorMode` for tracing compatibility.
- In-place mutations are functionalized into out-of-place operations.
- `run_functionalized_fw_and_collect_metadata` collects a `ViewAndMutationMeta` object describing tensor aliasing, mutations, and grad requirements [torch/_functorch/_aot_autograd/collect_metadata_analysis.py:1-63](), [torch/_functorch/_aot_autograd/schemas.py:83-127]().

Sources: [torch/_functorch/_aot_autograd/collect_metadata_analysis.py:1-63](), [torch/_functorch/_aot_autograd/schemas.py:83-127]()

---

## Stage 2: Pre-Compile Wrappers

Before graph capture, pre-compile wrappers are applied via `_create_wrappers_for_dispatch` [torch/_functorch/_aot_autograd/graph_compile.py:190-195]():
- `AOTDedupeWrapper`: Deduplicates repeated input tensors to reduce graph input size [torch/_functorch/_aot_autograd/graph_compile.py:68-75]().
- `AOTSyntheticBaseWrapper`: Collapses aliased inputs into synthetic base tensors to enable functionalization, reconstructing them at runtime [torch/_functorch/_aot_autograd/graph_compile.py:68-75]().

Sources: [torch/_functorch/_aot_autograd/graph_compile.py:68-75](), [torch/_functorch/_aot_autograd/graph_compile.py:190-195]()

---

## Stage 3: Joint Graph Tracing

Graph capture is handled in `torch/_functorch/_aot_autograd/graph_capture.py`:
- **Inference Path**: Traces a pure forward FX graph via `aot_dispatch_base_graph` [torch/_functorch/_aot_autograd/graph_capture.py:66-66]().
- **Training Path**: Constructs a joint forward-backward function via `create_joint` and traces it via `aot_dispatch_autograd_graph` into a single joint FX graph containing both forward and backward computations [torch/_functorch/_aot_autograd/graph_capture.py:66-66](), [torch/_functorch/_aot_autograd/graph_capture_wrappers.py:73-81]().

Sources: [torch/_functorch/_aot_autograd/graph_capture.py:66-66](), [torch/_functorch/_aot_autograd/graph_capture_wrappers.py:73-81]()

---

## Stage 4: Graph Partitioning and Min-Cut

The joint forward-backward FX graph is partitioned into separate forward and backward graphs using partitioners like `min_cut_rematerialization_partition` [torch/_functorch/partitioners.py:107-175]().

**Diagram: Partition Flow**
```mermaid
flowchart TD
  A["Joint GraphModule"] --> B["_extract_fwd_bwd_outputs\nSplit outputs by num_fwd_outputs"]
  B --> C["Classify nodes (NodeInfo):\nrequired_fw_nodes, required_bw_nodes, unclaimed_nodes"]
  C --> D["Construct reachability graph\nwith per-node memory costs"]
  D --> E["Apply MinCutOptions bans:\n ban_if_used_far_apart,\n ban_if_long_fusible_chains,\n ban_if_materialized_backward,\n ban_if_reduction"]
  E --> F["Run min_cut solver (networkx.minimum_cut)"]
  F --> G["Nodes on forward side of cut = tensors saved"]
  G --> H["_extract_graph_with_inputs_outputs\nBuild forward GraphModule"]
  G --> I["_extract_graph_with_inputs_outputs\nBuild backward GraphModule"]
```

Sources: [torch/_functorch/partitioners.py:52-74](), [torch/_functorch/partitioners.py:107-175]()

---

## Stage 5: Compilation and Runtime Wrappers

Compiled graphs are wrapped with runtime infrastructure:
- `RuntimeWrapper`: Manages mutation epilogues, view replaying, output aliasing, and RNG state restoration [torch/_functorch/_aot_autograd/runtime_wrappers.py:184-210]().
- `_codegen_unwrap_subclass` (`subclass_codegen.py`): Generates straight-line code to unwrap and rewrap tensor subclasses with compiled metadata [torch/_functorch/_aot_autograd/subclass_codegen.py:79-176]().

**Diagram: Runtime Wrapper Stack for Training**
```mermaid
flowchart BT
  A["Compiled forward_graph + backward_graph"] --> B["RuntimeWrapper\n(handle mutations and alias epilogue)"]
  B --> C["FunctionalizedRngRuntimeWrapper\n(restore RNG state)"]
  C --> D["EffectTokensWrapper\n(inject and sink effect tokens)"]
  D --> E["AOTDispatchSubclassWrapper\n(unwrap and rewrap tensor subclasses)"]
  E --> F["AOTDispatchAutograd\n(wrapped with an autograd.Function)"]
  F --> G["AOTSyntheticBaseWrapper post_compile\n(undo synthetic base merging)"]
  G --> H["AOTDedupeWrapper post_compile\n(restore deduplicated inputs)"]
  H --> I["Final callable returned to user"]
```

Sources: [torch/_functorch/_aot_autograd/runtime_wrappers.py:184-210](), [torch/_functorch/_aot_autograd/subclass_codegen.py:79-176]()

---

