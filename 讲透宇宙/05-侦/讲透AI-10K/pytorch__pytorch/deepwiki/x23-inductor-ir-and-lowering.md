<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Inductor IR and Lowering · fetched 2026-11-19 -->

# Inductor IR and Lowering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/diffusion/compile_benchmark.py](benchmarks/diffusion/compile_benchmark.py)
- [benchmarks/dynamo/benchmarks.py](benchmarks/dynamo/benchmarks.py)
- [benchmarks/dynamo/check_accuracy.py](benchmarks/dynamo/check_accuracy.py)
- [benchmarks/dynamo/check_graph_breaks.py](benchmarks/dynamo/check_graph_breaks.py)
- [benchmarks/dynamo/ci_expected_accuracy/update_expected.py](benchmarks/dynamo/ci_expected_accuracy/update_expected.py)
- [benchmarks/dynamo/torchbench.yaml](benchmarks/dynamo/torchbench.yaml)
- [test/dynamo/test_benchmark_runner.py](test/dynamo/test_benchmark_runner.py)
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
- [test/inductor/test_op_dtype_prop.py](test/inductor/test_op_dtype_prop.py)
- [test/inductor/test_pallas.py](test/inductor/test_pallas.py)
- [test/inductor/test_static_triton_launcher.py](test/inductor/test_static_triton_launcher.py)
- [test/inductor/test_torchinductor.py](test/inductor/test_torchinductor.py)
- [test/inductor/test_torchinductor_codegen_dynamic_shapes.py](test/inductor/test_torchinductor_codegen_dynamic_shapes.py)
- [test/inductor/test_torchinductor_strided_blocks.py](test/inductor/test_torchinductor_strided_blocks.py)
- [test/inductor/test_triton_cpu_backend.py](test/inductor/test_triton_cpu_backend.py)
- [test/inductor/test_triton_heuristics.py](test/inductor/test_triton_heuristics.py)
- [test/inductor/test_unbacked_symints.py](test/inductor/test_unbacked_symints.py)
- [test/inductor/test_wrapper_codegen.py](test/inductor/test_wrapper_codegen.py)
- [torch/_inductor/choices.py](torch/_inductor/choices.py)
- [torch/_inductor/codegen/common.py](torch/_inductor/codegen/common.py)
- [torch/_inductor/codegen/cpp_wrapper_cpu.py](torch/_inductor/codegen/cpp_wrapper_cpu.py)
- [torch/_inductor/codegen/cpp_wrapper_cpu_array_ref.py](torch/_inductor/codegen/cpp_wrapper_cpu_array_ref.py)
- [torch/_inductor/codegen/halide.py](torch/_inductor/codegen/halide.py)
- [torch/_inductor/codegen/multi_kernel.py](torch/_inductor/codegen/multi_kernel.py)
- [torch/_inductor/codegen/rocm/rocm_cpp_scheduling.py](torch/_inductor/codegen/rocm/rocm_cpp_scheduling.py)
- [torch/_inductor/codegen/simd.py](torch/_inductor/codegen/simd.py)
- [torch/_inductor/codegen/triton.py](torch/_inductor/codegen/triton.py)
- [torch/_inductor/codegen/triton_combo_kernel.py](torch/_inductor/codegen/triton_combo_kernel.py)
- [torch/_inductor/codegen/triton_utils.py](torch/_inductor/codegen/triton_utils.py)
- [torch/_inductor/codegen/wrapper.py](torch/_inductor/codegen/wrapper.py)
- [torch/_inductor/config.py](torch/_inductor/config.py)
- [torch/_inductor/dtype_propagation.py](torch/_inductor/dtype_propagation.py)
- [torch/_inductor/graph.py](torch/_inductor/graph.py)
- [torch/_inductor/index_propagation.py](torch/_inductor/index_propagation.py)
- [torch/_inductor/invert_expr_analysis.py](torch/_inductor/invert_expr_analysis.py)
- [torch/_inductor/ir.py](torch/_inductor/ir.py)
- [torch/_inductor/lowering.py](torch/_inductor/lowering.py)
- [torch/_inductor/ops_handler.py](torch/_inductor/ops_handler.py)
- [torch/_inductor/runtime/hints.py](torch/_inductor/runtime/hints.py)
- [torch/_inductor/runtime/triton_heuristics.py](torch/_inductor/runtime/triton_heuristics.py)
- [torch/_inductor/scheduler.py](torch/_inductor/scheduler.py)
- [torch/_inductor/tiling_utils.py](torch/_inductor/tiling_utils.py)
- [torch/csrc/inductor/aoti_runtime/utils.h](torch/csrc/inductor/aoti_runtime/utils.h)

</details>



This page describes Inductor's intermediate representation (IR) and the lowering process that transforms FX graph operations into this IR. The IR provides a functional, buffer-based representation of tensor operations that enables optimization and code generation.

## Purpose and Scope

Inductor IR serves as the bridge between PyTorch's high-level FX graph representation and low-level generated code. This page covers:

- **IR Structure**: The core classes (`TensorBox`, `Buffer`, `BaseView`, `StorageBox`) and their relationships [torch/_inductor/ir.py:189-220]().
- **Buffer Types**: Different buffer categories (`InputBuffer`, `ComputedBuffer`, `Constant`) and their purposes [torch/_inductor/ir.py:70-92]().
- **Lowering Process**: How ATen operations from FX graphs are converted to IR nodes via the `lowerings` registry [torch/_inductor/lowering.py:127-157]().
- **Operation Types**: Pointwise operations (`Pointwise`), reductions (`Reduction`), and other computational patterns in IR [torch/_inductor/ir.py:81-83]().

The IR design follows a functional programming model where mutation is handled through buffer reallocation, enabling aggressive optimization while maintaining correctness [torch/_inductor/ir.py:189-220]().

Sources: [torch/_inductor/ir.py:189-220](), [torch/_inductor/lowering.py:127-157]()

---

## IR Class Hierarchy

Inductor IR models PyTorch tensors and their memory using a layered abstraction that separates tensor views, storage metadata, and buffers. This structure reflects PyTorch's semantics where multiple `torch.Tensor` views can share underlying storage.

### Core IR Structure

Inductor's IR is produced by executing lowering code [torch/_inductor/ir.py:189-195](). Lowerings expect `TensorBox` inputs and produce `TensorBox` outputs [torch/_inductor/ir.py:189-195](). A `TensorBox` represents an abstract tensor with possible indirections through view and storage nodes [torch/_inductor/ir.py:203-212]().

The ownership hierarchy modeled is:
- **Direct storage tensors**: `TensorBox` → `StorageBox` → `Buffer` [torch/_inductor/ir.py:210-211]()
- **View tensors**: `TensorBox` → `View` → `StorageBox` → `Buffer` [torch/_inductor/ir.py:218-219]()

Views share the underlying `StorageBox` and `Buffer` with their base tensor [torch/_inductor/ir.py:218-219]().

```mermaid
graph TB
    subgraph "Tensor Layer"
        TensorBox["TensorBox<br/>(torch/_inductor/ir.py:84)"]
    end
    
    subgraph "View and Storage Layer"
        BaseView["BaseView<br/>(torch/_inductor/ir.py:71)"]
        StorageBox["StorageBox<br/>(torch/_inductor/ir.py:89)"]
    end
    
    subgraph "Buffer Layer"
        InputBuffer["InputBuffer<br/>(torch/_inductor/ir.py:85)"]
        ComputedBuffer["ComputedBuffer<br/>(torch/_inductor/ir.py:26)"]
        ConstantBuffer["Constant<br/>(torch/_inductor/graph.py:81)"]
    end
    
    TensorBox --> BaseView
    TensorBox --> StorageBox
    BaseView --> StorageBox
    StorageBox --> InputBuffer
    StorageBox --> ComputedBuffer
    StorageBox --> ConstantBuffer
```

Sources: [torch/_inductor/ir.py:189-220](), [torch/_inductor/ir.py:70-92]()

---

### TensorBox: Top-Level Representation

`TensorBox` is the core IR type representing a `torch.Tensor` abstraction. It encapsulates either direct ownership of storage via a `StorageBox` or a view of a tensor via a `View` node [torch/_inductor/ir.py:203-212]().

Each `TensorBox` provides APIs to query its shape, strides, device, and dtype [torch/_inductor/ir.py:203-220](). The method `realize()` forces materialization of all pending changes to underlying buffers.

Sources: [torch/_inductor/ir.py:203-220](), [torch/_inductor/ir.py:84]()

---

### Buffer Types

Buffers are IR nodes that represent memory allocations or computation results. They reside at the base of the ownership hierarchy and carry concrete layout information.

| Buffer Type | Description | Reference Range |
|---|---|---|
| `InputBuffer` | Buffers corresponding to graph inputs or parameters. | [torch/_inductor/ir.py:85]() |
| `ComputedBuffer` | Buffers produced by computational operations like pointwise or reduction ops. | [torch/_inductor/ir.py:26]() |
| `Constant` | Buffers backed by compile-time constant data. | [torch/_inductor/graph.py:81]() |

Each buffer maintains a `Layout` describing its shape, strides, device, offset, and dtype.

Sources: [torch/_inductor/ir.py:70-92](), [torch/_inductor/graph.py:81]()

---

## Operation IR Nodes

Inductor represents computation using IR nodes modeling different operation types.

### Pointwise Operations

`Pointwise` nodes model elementwise operations independently applied over each index of the output tensor [torch/_inductor/ir.py:81]().

Key characteristics:
- Defined by an `inner_fn` lambda which accepts an index vector and returns an `OpsValue` symbolic computation.
- Iteration space is described by `ranges`, typically corresponding to output dimensions.

Sources: [torch/_inductor/ir.py:81]()

---

### Reduction Operations

`Reduction` nodes represent accumulation operations over one or more input dimensions, producing a smaller-dimensional tensor (e.g., `sum`, `max`) [torch/_inductor/ir.py:82]().

Important attributes:
- `reduction_ranges`: symbolic dimensions to reduce.
- `reduction_type`: specific reduction kind (`sum`, `min`, `max`, `any`, etc.).
- `init_val`: initial value for the reduction neutral element.
- `inner_fn`: lambda taking output index and reduction index to produce the reduction operand.

Specialized variants like `OnlineSoftmaxReduction` exist for numerical stability and performance [torch/_inductor/ir.py:78]().

Sources: [torch/_inductor/ir.py:82](), [torch/_inductor/ir.py:78]()

---

## Lowering Process

Lowering is the process of converting PyTorch's FX nodes (high-level operators) into Inductor IR nodes.

### Flow from FX Node to IR Node

```mermaid
graph TD
    FXNode["FX Node<br/>(torch.fx.Node)"]
    GraphLowering["GraphLowering.run_node()<br/>(torch/_inductor/graph.py:240)"]
    LoweringsDict["lowerings Registry<br/>(torch/_inductor/lowering.py:127)"]
    IRNode["IR Node<br/>(TensorBox / ComputedBuffer)"]
    
    FXNode --> GraphLowering
    GraphLowering --> LoweringsDict
    LoweringsDict --> IRNode
    
    subgraph "Lowering Supporting Modules"
        Decomp["get_decompositions()<br/>(torch/_inductor/decomposition.py:69)"]
        Layout["maybe_layout_constraints()<br/>(torch/_inductor/lowering.py:188)"]
    end
    
    GraphLowering -.-> Decomp
    GraphLowering -.-> Layout
```

- `GraphLowering` is the main driver that takes an FX node and produces one or more IR nodes [torch/_inductor/graph.py:65-92]().
- Lowerings for each supported operator are registered in the global `lowerings` dictionary [torch/_inductor/lowering.py:127]().
- Decompositions replace complex FX ops with simpler components before lowering [torch/_inductor/lowering.py:69-70]().

Sources: [torch/_inductor/lowering.py:127-157](), [torch/_inductor/graph.py:65-92]()

---

### Lowering Registration System

Inductor employs a registry-based system mapping operators to corresponding lowering implementations.

- **`lowerings` dictionary**: Keys are ATen operator overloads or strings representing symbols; values are lowering functions [torch/_inductor/lowering.py:127]().
- **`user_lowerings`**: User-registered lowerings that take priority over built-in ones [torch/_inductor/lowering.py:129]().

This modular design enables incremental additions and overrides of operator lowering behavior.

Sources: [torch/_inductor/lowering.py:127-144]()

---

### Layout Constraints

Many ATen operators specify layout constraints via tags:

- `needs_exact_strides`: Requires strides to match eager-mode tensor exactly [torch/_inductor/lowering.py:205-206]().
- `needs_contiguous_strides`: Requires standard contiguous memory layout [torch/_inductor/lowering.py:207-208]().
- `needs_fixed_stride_order`: Requires fixed relative stride ordering [torch/_inductor/lowering.py:209-210]().

Inductor supports inspecting these tags and applying necessary runtime layout enforcement via `maybe_layout_constraints` [torch/_inductor/lowering.py:188-200]().

Sources: [torch/_inductor/lowering.py:188-212]()

---

## Decompositions

To simplify lowering, Inductor integrates decompositions that transform complex FX nodes into simpler graph fragments:

- The `decompositions` registry maps ops to decomposition functions generating simpler building blocks [torch/_inductor/lowering.py:69]().
- Inductor relies on common decompositions to expand unsupported or compound ATen ops [torch/_inductor/lowering.py:69-70]().
- During lowering, decompositions are checked and applied before invoking registered lowering logic [torch/_inductor/graph.py:25-26]().

Sources: [torch/_inductor/lowering.py:69-70](), [torch/_inductor/graph.py:25-26]()

---

## Template-Based Lowering

Certain high-performance kernels, such as matrix multiplies or large reductions, are implemented using Triton templates rather than generic IR [torch/_inductor/codegen/triton.py:33]().

- `TritonTemplateCallerBase` represents a call to a Triton template kernel [torch/_inductor/scheduler.py:48]().
- `TritonTemplate` defines the actual kernel source and metadata for these specialized calls [torch/_inductor/codegen/triton.py:33]().

Example: matrix multiplications often lower to template calls that can be autotuned for specific hardware shapes [torch/_inductor/runtime/triton_heuristics.py:56-70]().

Sources: [torch/_inductor/scheduler.py:48](), [torch/_inductor/codegen/triton.py:33](), [torch/_inductor/runtime/triton_heuristics.py:56-70]()

---

