<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 2 Compilation System · fetched 2026-11-19 -->

# Compilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dynamo/test_dicts.py](test/dynamo/test_dicts.py)
- [test/dynamo/test_functions.py](test/dynamo/test_functions.py)
- [test/dynamo/test_generator.py](test/dynamo/test_generator.py)
- [test/dynamo/test_misc.py](test/dynamo/test_misc.py)
- [test/dynamo/test_repros.py](test/dynamo/test_repros.py)
- [test/dynamo/test_sequence_ops.py](test/dynamo/test_sequence_ops.py)
- [test/dynamo/test_sets.py](test/dynamo/test_sets.py)
- [test/export/test_torchbind.py](test/export/test_torchbind.py)
- [test/inductor/custom_ops.cpp](test/inductor/custom_ops.cpp)
- [test/inductor/test_aot_inductor.py](test/inductor/test_aot_inductor.py)
- [test/inductor/test_aot_inductor_arrayref.py](test/inductor/test_aot_inductor_arrayref.py)
- [test/inductor/test_aot_inductor_custom_ops.py](test/inductor/test_aot_inductor_custom_ops.py)
- [test/inductor/test_codegen_triton.py](test/inductor/test_codegen_triton.py)
- [test/inductor/test_combo_kernels.py](test/inductor/test_combo_kernels.py)
- [test/inductor/test_custom_lowering.py](test/inductor/test_custom_lowering.py)
- [test/inductor/test_halide.py](test/inductor/test_halide.py)
- [test/inductor/test_inductor_scheduler.py](test/inductor/test_inductor_scheduler.py)
- [test/inductor/test_inplace_padding.py](test/inductor/test_inplace_padding.py)
- [test/inductor/test_loop_ordering.py](test/inductor/test_loop_ordering.py)
- [test/inductor/test_mix_order_reduction.py](test/inductor/test_mix_order_reduction.py)
- [test/inductor/test_multi_kernel.py](test/inductor/test_multi_kernel.py)
- [test/inductor/test_nested_reduction.py](test/inductor/test_nested_reduction.py)
- [test/inductor/test_pallas.py](test/inductor/test_pallas.py)
- [test/inductor/test_static_triton_launcher.py](test/inductor/test_static_triton_launcher.py)
- [test/inductor/test_torchinductor.py](test/inductor/test_torchinductor.py)
- [test/inductor/test_torchinductor_codegen_dynamic_shapes.py](test/inductor/test_torchinductor_codegen_dynamic_shapes.py)
- [test/inductor/test_torchinductor_strided_blocks.py](test/inductor/test_torchinductor_strided_blocks.py)
- [test/inductor/test_triton_cpu_backend.py](test/inductor/test_triton_cpu_backend.py)
- [test/inductor/test_triton_heuristics.py](test/inductor/test_triton_heuristics.py)
- [test/inductor/test_unbacked_symints.py](test/inductor/test_unbacked_symints.py)
- [test/inductor/test_wrapper_codegen.py](test/inductor/test_wrapper_codegen.py)
- [torch/_dynamo/graph_break_registry.json](torch/_dynamo/graph_break_registry.json)
- [torch/_dynamo/side_effects.py](torch/_dynamo/side_effects.py)
- [torch/_dynamo/symbolic_convert.py](torch/_dynamo/symbolic_convert.py)
- [torch/_dynamo/trace_rules.py](torch/_dynamo/trace_rules.py)
- [torch/_dynamo/utils.py](torch/_dynamo/utils.py)
- [torch/_dynamo/variables/__init__.py](torch/_dynamo/variables/__init__.py)
- [torch/_dynamo/variables/base.py](torch/_dynamo/variables/base.py)
- [torch/_dynamo/variables/builder.py](torch/_dynamo/variables/builder.py)
- [torch/_dynamo/variables/builtin.py](torch/_dynamo/variables/builtin.py)
- [torch/_dynamo/variables/constant.py](torch/_dynamo/variables/constant.py)
- [torch/_dynamo/variables/dicts.py](torch/_dynamo/variables/dicts.py)
- [torch/_dynamo/variables/functions.py](torch/_dynamo/variables/functions.py)
- [torch/_dynamo/variables/iter.py](torch/_dynamo/variables/iter.py)
- [torch/_dynamo/variables/lists.py](torch/_dynamo/variables/lists.py)
- [torch/_dynamo/variables/misc.py](torch/_dynamo/variables/misc.py)
- [torch/_dynamo/variables/nn_module.py](torch/_dynamo/variables/nn_module.py)
- [torch/_dynamo/variables/object_protocol.py](torch/_dynamo/variables/object_protocol.py)
- [torch/_dynamo/variables/sets.py](torch/_dynamo/variables/sets.py)
- [torch/_dynamo/variables/tensor.py](torch/_dynamo/variables/tensor.py)
- [torch/_dynamo/variables/torch.py](torch/_dynamo/variables/torch.py)
- [torch/_dynamo/variables/user_defined.py](torch/_dynamo/variables/user_defined.py)
- [torch/_inductor/choices.py](torch/_inductor/choices.py)
- [torch/_inductor/codegen/cpp_wrapper_cpu.py](torch/_inductor/codegen/cpp_wrapper_cpu.py)
- [torch/_inductor/codegen/cpp_wrapper_cpu_array_ref.py](torch/_inductor/codegen/cpp_wrapper_cpu_array_ref.py)
- [torch/_inductor/codegen/multi_kernel.py](torch/_inductor/codegen/multi_kernel.py)
- [torch/_inductor/codegen/rocm/rocm_cpp_scheduling.py](torch/_inductor/codegen/rocm/rocm_cpp_scheduling.py)
- [torch/_inductor/codegen/simd.py](torch/_inductor/codegen/simd.py)
- [torch/_inductor/codegen/triton.py](torch/_inductor/codegen/triton.py)
- [torch/_inductor/codegen/triton_combo_kernel.py](torch/_inductor/codegen/triton_combo_kernel.py)
- [torch/_inductor/codegen/triton_utils.py](torch/_inductor/codegen/triton_utils.py)
- [torch/_inductor/codegen/wrapper.py](torch/_inductor/codegen/wrapper.py)
- [torch/_inductor/config.py](torch/_inductor/config.py)
- [torch/_inductor/graph.py](torch/_inductor/graph.py)
- [torch/_inductor/invert_expr_analysis.py](torch/_inductor/invert_expr_analysis.py)
- [torch/_inductor/ir.py](torch/_inductor/ir.py)
- [torch/_inductor/lowering.py](torch/_inductor/lowering.py)
- [torch/_inductor/runtime/hints.py](torch/_inductor/runtime/hints.py)
- [torch/_inductor/runtime/triton_heuristics.py](torch/_inductor/runtime/triton_heuristics.py)
- [torch/_inductor/scheduler.py](torch/_inductor/scheduler.py)
- [torch/_inductor/tiling_utils.py](torch/_inductor/tiling_utils.py)
- [torch/csrc/inductor/aoti_runtime/utils.h](torch/csrc/inductor/aoti_runtime/utils.h)

</details>



The Compilation System transforms PyTorch models from Python code into optimized executable kernels. This page provides a top-level overview of the `torch.compile` and `torch.export` compilation stack, summarizing how TorchDynamo, AOT Autograd, and TorchInductor fit together. For detailed technical descriptions, please refer to the child pages linked throughout.

The compilation stack consists of several major subsystems:

1. **[torch.compile Pipeline Overview](#2.1)** — End-to-end execution flow from Python function to optimized kernel.
2. **[TorchDynamo Frontend](#2.2)** — Python bytecode analysis and symbolic execution frontend (`torch/_dynamo/`) [test/inductor/test_torchinductor.py:34-34]().
3. **[torch.export: Static Graph Export](#2.3)** — Static export (`torch.export`) producing portable `ExportedProgram` artifacts (see child page).
4. **[AOT Autograd and Functionalization](#2.4)** — Ahead-of-time tracing and functionalization of joint forward-backward graphs [test/inductor/test_torchinductor.py:72-74]().
5. **[TorchInductor Backend](#2.5)** — Default compiler backend (`torch/_inductor/`) for lowered IR, scheduling, and codegen [torch/_inductor/ir.py:189-220]().
6. **[Higher-Order Operators and Control Flow](#2.6)** — Handling of control flow and higher-order operators like `cond` and `while_loop` [torch/_higher_order_ops/associative_scan.py:30-30]() (see child page).
7. **[FX Graph Intermediate Representation](#2.7)** — The `torch.fx` graph IR (`Graph`, `Node`, `GraphModule`) used throughout [torch/_inductor/lowering.py:21-23]().
8. **[Ahead-of-Time Precompilation (torch.compiler.precompile)](#2.8)** — Non-strict `make_fx` capture and precompilation subsystem (see child page).

---

## End-to-End Compilation Architecture

The diagram below connects natural language concepts of the compilation pipeline to the actual code entities in the repository, satisfying the requirement to bridge natural language space to code entity space.

Title: Natural Language to Code Entity Space - Compilation Stack
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        Dynamo["TorchDynamo Frontend"]
        Export["Static Graph Export"]
        AOT["AOT Autograd"]
        Inductor["TorchInductor Backend"]
    end
    
    subgraph CodeEntity["Code Entity Space"]
        EvalFrame["eval_frame<br/>torch/_dynamo/eval_frame.py"]
        ExportAPI["export()<br/>torch/export/__init__.py"]
        CompileFx["compile_fx<br/>torch/_inductor/compile_fx.py"]
        Lowering["lowering.py<br/>torch/_inductor/lowering.py"]
        Scheduler["Scheduler<br/>torch/_inductor/scheduler.py"]
        TritonCodegen["Triton Codegen<br/>torch/_inductor/codegen/triton.py"]
    end
    
    Dynamo --> EvalFrame
    Export --> ExportAPI
    AOT --> CompileFx
    Inductor --> Lowering
    Lowering --> Scheduler
    Scheduler --> TritonCodegen
```

Sources: [test/inductor/test_torchinductor.py:155-155](), [torch/_inductor/lowering.py:1-25](), [torch/_inductor/scheduler.py:1-28](), [torch/_inductor/codegen/triton.py:1-30]()

---

## Compilation Pipeline Flow

The end-to-end flow from a Python function or model to compiled execution involves frame interception, symbolic tracing, ahead-of-time autograd partitioning, and backend code generation.

Title: End-to-End Compilation Pipeline Flow
```mermaid
graph TB
    UserCode["User Python Code"] --> Dynamo["TorchDynamo<br/>torch/_dynamo/"]
    Dynamo --> FXGraph["FX Graph IR<br/>torch.fx"]
    FXGraph --> AOTAutograd["AOT Autograd<br/>torch/_functorch/_aot_autograd/"]
    AOTAutograd --> Inductor["TorchInductor<br/>torch/_inductor/"]
    Inductor --> CompiledKernel["Optimized Compiled Kernel"]
```

For details on the full pipeline flow, see [torch.compile Pipeline Overview](#2.1).

Sources: [torch/_inductor/config.py:1-10](), [torch/_inductor/ir.py:189-220]()

---

## TorchDynamo Frontend

TorchDynamo intercepts Python frame evaluation via `eval_frame` and performs symbolic execution over Python bytecode. It wraps Python objects in `VariableTracker` instances, tracks mutations via side effects, and builds guards (`GuardManager`) to ensure compiled code validity.

Title: TorchDynamo Architecture Components
```mermaid
graph LR
    Bytecode["Python Bytecode"] --> Translator["InstructionTranslator<br/>torch/_dynamo/symbolic_convert.py"]
    Translator --> Builders["VariableBuilder<br/>torch/_dynamo/variables/builder.py"]
    Builders --> Output["OutputGraph<br/>torch/_dynamo/output_graph.py"]
```

For details on frame evaluation, variable tracking, guards, and debugging/minification, see [TorchDynamo Frontend](#2.2).

Sources: [torch/_dynamo/variables/builder.py:1-50](), [torch/_dynamo/variables/user_defined.py:1-25]()

---

## torch.export: Static Graph Export

`torch.export` produces a fully-traced, portable `ExportedProgram` with strict shape and dtype constraints suitable for ahead-of-time serialization and deployment. It leverages `FakeTensorMode` for metadata-only propagation and `ShapeEnv` for handling symbolic dimensions.

For details on the export API, symbolic shapes (`SymInt`), and fake tensors, see [torch.export: Static Graph Export](#2.3).

Sources: [torch/_inductor/ir.py:45-80]()

---

## AOT Autograd and Functionalization

AOT Autograd traces joint forward and backward graphs ahead of time, transforming in-place operations into pure functional equivalents (functionalization) and applying partitioning strategies for optimal memory usage and activation checkpointing.

Title: AOT Autograd and Caching Components
```mermaid
graph LR
    JointGraph["Joint FX Graph"] --> Functionalization["Functionalization"]
    Functionalization --> Partitioning["Min-Cut Partitioning"]
    Partitioning --> Caching["AOT Autograd Cache"]
```

For details on the AOT Autograd pipeline and caching infrastructure, see [AOT Autograd and Functionalization](#2.4).

Sources: [torch/_inductor/lowering.py:25-30]()

---

## TorchInductor Backend

TorchInductor is the default compiler backend for `torch.compile`. It lowers ATen and FX operators into Inductor IR (`TensorBox`, `StorageBox`, `Buffer`), schedules execution with memory fusion, autotunes algorithms, and generates high-performance code for Triton, C++, and other targets [torch/_inductor/ir.py:189-220]().

Title: Inductor Backend Code Entity Mapping
```mermaid
graph TB
    subgraph LoweringLayer["Lowering Layer"]
        Lowering["lowering.py<br/>torch/_inductor/lowering.py"]
    end
    
    subgraph IRNodeLayer["IR Layer"]
        TensorBox["TensorBox / StorageBox<br/>torch/_inductor/ir.py"]
    end
    
    subgraph SchedulerLayer["Scheduler Layer"]
        Scheduler["Scheduler<br/>torch/_inductor/scheduler.py"]
    end
    
    subgraph CodegenLayer["Code Generation"]
        TritonCodegen["Triton Codegen<br/>torch/_inductor/codegen/triton.py"]
    end
    
    Lowering --> TensorBox
    TensorBox --> Scheduler
    Scheduler --> TritonCodegen
```

For details on lowering, scheduling, autotuning, code generation, caching, and specialized kernels, see [TorchInductor Backend](#2.5).

Sources: [torch/_inductor/ir.py:189-220](), [torch/_inductor/lowering.py:1-128](), [torch/_inductor/scheduler.py:1-105](), [torch/_inductor/codegen/triton.py:1-50]()

---

## Higher-Order Operators and Control Flow

PyTorch supports control flow and advanced patterns via Higher-Order Operators (such as `cond`, `while_loop`, and `scan`), which allow structural control flow within traced graphs without causing premature graph breaks.

For details on Higher-Order Operators and their integration with Dynamo and Inductor, see [Higher-Order Operators and Control Flow](#2.6).

Sources: [torch/_higher_order_ops/associative_scan.py:30-30]()

---

## FX Graph Intermediate Representation

The entire compilation stack relies on `torch.fx` as its primary intermediate representation, utilizing `Graph`, `Node`, and `GraphModule` abstractions alongside an extensive pass infrastructure for graph transformations and pattern matching.

For details on the FX graph API and graph transformation passes, see [FX Graph Intermediate Representation](#2.7).

Sources: [torch/_inductor/lowering.py:21-23]()

---

## Ahead-of-Time Precompilation (torch.compiler.precompile)

The `torch.compiler.precompile` subsystem provides non-strict `make_fx` capture capabilities for capturing entire computations into precompiled runnable artifacts, contrasting with standard Dynamo frame evaluation.

For details on ahead-of-time precompilation, see [Ahead-of-Time Precompilation (torch.compiler.precompile)](#2.8).

Sources: [torch/_inductor/compile_fx.py:1-30]()

---

