<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · page 3 Automatic Differentiation · fetched 2026-11-17 -->

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/eager/api/manual/eager_manual/forwards/add_n_fwd_func.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/add_n_fwd_func.cc)
- [paddle/fluid/eager/api/manual/eager_manual/forwards/conv2d_fwd_function.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/conv2d_fwd_function.cc)
- [paddle/fluid/eager/api/manual/eager_manual/forwards/multiply_fwd_func.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/multiply_fwd_func.cc)
- [paddle/fluid/eager/api/manual/eager_manual/forwards/sync_batch_norm_fwd_func.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/sync_batch_norm_fwd_func.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/add_n_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/add_n_node.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/conv2d_nodes.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/conv2d_nodes.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/multiply_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/multiply_node.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/reshard_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/reshard_node.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/sync_batch_norm_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/sync_batch_norm_node.cc)
- [paddle/fluid/eager/api/utils/global_utils.h](paddle/fluid/eager/api/utils/global_utils.h)
- [paddle/fluid/eager/auto_code_generator/generator/eager_gen.py](paddle/fluid/eager/auto_code_generator/generator/eager_gen.py)
- [paddle/fluid/eager/backward.cc](paddle/fluid/eager/backward.cc)
- [paddle/fluid/eager/grad_tensor_holder.cc](paddle/fluid/eager/grad_tensor_holder.cc)
- [paddle/fluid/eager/pylayer/py_layer_node.cc](paddle/fluid/eager/pylayer/py_layer_node.cc)
- [paddle/fluid/eager/utils.cc](paddle/fluid/eager/utils.cc)
- [paddle/fluid/eager/utils.h](paddle/fluid/eager/utils.h)
- [paddle/fluid/framework/op_call_stack.cc](paddle/fluid/framework/op_call_stack.cc)
- [paddle/fluid/framework/op_call_stack.h](paddle/fluid/framework/op_call_stack.h)
- [paddle/fluid/pir/dialect/op_generator/decomp_interface_gen_op_list.py](paddle/fluid/pir/dialect/op_generator/decomp_interface_gen_op_list.py)
- [paddle/fluid/pir/dialect/op_generator/vjp_interface_black_list.py](paddle/fluid/pir/dialect/op_generator/vjp_interface_black_list.py)
- [paddle/fluid/prim/api/api.yaml](paddle/fluid/prim/api/api.yaml)
- [paddle/fluid/prim/api/auto_code_generated/eager_gen.py](paddle/fluid/prim/api/auto_code_generated/eager_gen.py)
- [paddle/fluid/prim/api/auto_code_generated/static_gen.py](paddle/fluid/prim/api/auto_code_generated/static_gen.py)
- [paddle/fluid/prim/api/auto_code_generated/tensor_operants_gen.py](paddle/fluid/prim/api/auto_code_generated/tensor_operants_gen.py)
- [paddle/fluid/prim/api/composite_backward/composite_backward_api.h](paddle/fluid/prim/api/composite_backward/composite_backward_api.h)
- [paddle/fluid/prim/api/composite_backward/composite_double_backward_api.h](paddle/fluid/prim/api/composite_backward/composite_double_backward_api.h)
- [paddle/fluid/prim/api/manual_prim/utils/utils.h](paddle/fluid/prim/api/manual_prim/utils/utils.h)
- [paddle/fluid/primitive/backend/manual/manual_eager_prim_backend.cc](paddle/fluid/primitive/backend/manual/manual_eager_prim_backend.cc)
- [paddle/fluid/primitive/backend/manual/manual_prim_backend.h](paddle/fluid/primitive/backend/manual/manual_prim_backend.h)
- [paddle/fluid/primitive/backend/manual/manual_static_prim_backend.cc](paddle/fluid/primitive/backend/manual/manual_static_prim_backend.cc)
- [paddle/fluid/primitive/base/decomp_trans.cc](paddle/fluid/primitive/base/decomp_trans.cc)
- [paddle/fluid/primitive/base/decomp_trans.h](paddle/fluid/primitive/base/decomp_trans.h)
- [paddle/fluid/primitive/base/primitive_ops.h](paddle/fluid/primitive/base/primitive_ops.h)
- [paddle/fluid/primitive/codegen/decomp_rule_gen.py](paddle/fluid/primitive/codegen/decomp_rule_gen.py)
- [paddle/fluid/primitive/codegen/decomp_vjp_gen.py](paddle/fluid/primitive/codegen/decomp_vjp_gen.py)
- [paddle/fluid/primitive/decomp_rule/decomp_rule/composite.h](paddle/fluid/primitive/decomp_rule/decomp_rule/composite.h)
- [paddle/fluid/primitive/decomp_rule/decomp_vjp/details.h](paddle/fluid/primitive/decomp_rule/decomp_vjp/details.h)
- [paddle/fluid/primitive/decomp_utils/decomp_utils.h](paddle/fluid/primitive/decomp_utils/decomp_utils.h)
- [paddle/fluid/primitive/primitive/primitive.yaml](paddle/fluid/primitive/primitive/primitive.yaml)
- [paddle/fluid/pybind/eager.cc](paddle/fluid/pybind/eager.cc)
- [paddle/fluid/pybind/eager_functions.cc](paddle/fluid/pybind/eager_functions.cc)
- [paddle/fluid/pybind/eager_method.cc](paddle/fluid/pybind/eager_method.cc)
- [paddle/fluid/pybind/eager_properties.cc](paddle/fluid/pybind/eager_properties.cc)
- [paddle/fluid/pybind/eager_py_layer.cc](paddle/fluid/pybind/eager_py_layer.cc)
- [paddle/fluid/pybind/eager_utils.cc](paddle/fluid/pybind/eager_utils.cc)
- [paddle/fluid/pybind/eager_utils.h](paddle/fluid/pybind/eager_utils.h)
- [paddle/fluid/pybind/slice_utils.h](paddle/fluid/pybind/slice_utils.h)
- [paddle/phi/kernels/cpu/allclose_kernel.cc](paddle/phi/kernels/cpu/allclose_kernel.cc)
- [paddle/phi/kernels/cpu/index_elementwise_get_grad_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_get_grad_kernel.cc)
- [paddle/phi/kernels/cpu/index_elementwise_get_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_get_kernel.cc)
- [paddle/phi/kernels/cpu/index_elementwise_put_grad_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_put_grad_kernel.cc)
- [paddle/phi/kernels/cpu/index_elementwise_put_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_put_kernel.cc)
- [paddle/phi/kernels/funcs/index_elementwise.cu.h](paddle/phi/kernels/funcs/index_elementwise.cu.h)
- [paddle/phi/kernels/funcs/index_elementwise_utils.h](paddle/phi/kernels/funcs/index_elementwise_utils.h)
- [paddle/phi/kernels/funcs/stride_utils.h](paddle/phi/kernels/funcs/stride_utils.h)
- [paddle/phi/kernels/gpu/allclose_kernel.cu](paddle/phi/kernels/gpu/allclose_kernel.cu)
- [paddle/phi/kernels/gpu/index_elementwise_get_grad_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_get_grad_kernel.cu)
- [paddle/phi/kernels/gpu/index_elementwise_get_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_get_kernel.cu)
- [paddle/phi/kernels/gpu/index_elementwise_put_grad_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_put_grad_kernel.cu)
- [paddle/phi/kernels/gpu/index_elementwise_put_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_put_kernel.cu)
- [paddle/phi/kernels/stride/indexing_kernel.cu](paddle/phi/kernels/stride/indexing_kernel.cu)
- [python/paddle/autograd/backward_utils.py](python/paddle/autograd/backward_utils.py)
- [python/paddle/base/core.py](python/paddle/base/core.py)
- [python/paddle/dataset/conll05.py](python/paddle/dataset/conll05.py)
- [test/auto_parallel/reshard_api.py](test/auto_parallel/reshard_api.py)
- [test/ir/inference/test_onednn_reshape_transpose_matmul_fuse_pass.py](test/ir/inference/test_onednn_reshape_transpose_matmul_fuse_pass.py)
- [test/ir/inference/test_trt_utils.py](test/ir/inference/test_trt_utils.py)
- [test/ir/pir/cinn/test_cinn_fused_rms_norm.py](test/ir/pir/cinn/test_cinn_fused_rms_norm.py)
- [test/legacy_test/test_allclose_op.py](test/legacy_test/test_allclose_op.py)
- [test/legacy_test/test_pylayer_op.py](test/legacy_test/test_pylayer_op.py)
- [test/prim/pir_prim/CMakeLists.txt](test/prim/pir_prim/CMakeLists.txt)
- [test/prim/pir_prim/test_decompose_control_flow.py](test/prim/pir_prim/test_decompose_control_flow.py)
- [test/prim/pir_prim/test_prim_jit_dynamic.py](test/prim/pir_prim/test_prim_jit_dynamic.py)
- [test/prim/pir_prim/test_prim_sub_graph_abcde_backward_dynamic_shape.py](test/prim/pir_prim/test_prim_sub_graph_abcde_backward_dynamic_shape.py)
- [test/prim/pir_prim/test_prim_sub_graph_backward_dynamic_shape.py](test/prim/pir_prim/test_prim_sub_graph_backward_dynamic_shape.py)
- [test/prim/pir_prim/test_prim_sub_graph_dynamic_shape.py](test/prim/pir_prim/test_prim_sub_graph_dynamic_shape.py)
- [test/prim/pir_prim/test_prim_sub_graph_fghij_backward_dynamic_shape.py](test/prim/pir_prim/test_prim_sub_graph_fghij_backward_dynamic_shape.py)
- [test/prim/pir_prim/test_prim_sub_graph_klmno_backward_dynamic_shape.py](test/prim/pir_prim/test_prim_sub_graph_klmno_backward_dynamic_shape.py)
- [test/prim/pir_prim/test_prim_sub_graph_pqrst_backward_dynamic_shape.py](test/prim/pir_prim/test_prim_sub_graph_pqrst_backward_dynamic_shape.py)
- [test/prim/pir_prim/test_prim_sub_graph_uvwxyz_backward_dynamic_shape.py](test/prim/pir_prim/test_prim_sub_graph_uvwxyz_backward_dynamic_shape.py)
- [test/prim/prim/vjp/test_comp_high_grad.py](test/prim/prim/vjp/test_comp_high_grad.py)

</details>



## Purpose and Scope

This document describes PaddlePaddle's automatic differentiation system, which enables automatic computation of gradients for training neural networks. The system supports both eager execution (immediate operation execution) and static graph compilation (PIR-based). 

For information about:
- Eager execution mode details, see [Dynamic Graph (Eager Mode)](#4.1)
- Static graph execution, see [Static Graph Execution](#4.2)
- Primitive operators used in decomposition, see [Primitive Operator Decomposition](#3.2)

---

## System Architecture

PaddlePaddle implements automatic differentiation through a gradient graph construction system that records forward operations and automatically generates backward operations. The system operates in two primary modes:

**Eager Mode**: Operations execute immediately and construct a gradient graph dynamically as the computation proceeds. Each operation creates a `GradNode` that stores the information needed to compute gradients.

**Static/PIR Mode**: Operations are first traced into a Program Intermediate Representation (PIR), then backward operations are generated through program transformation passes.

```mermaid
graph TB
    subgraph "User Code"
        Forward["Forward Computation<br/>paddle.nn.Linear, paddle.matmul"]
    end
    
    subgraph "Autograd System"
        AutoMeta["AutogradMeta<br/>Tracks gradient requirements"]
        GradNode["GradNode<br/>Stores backward function"]
        TensorWrapper["TensorWrapper<br/>Saves forward tensors"]
    end
    
    subgraph "Backward Execution"
        BackwardCall["Backward Trigger<br/>tensor.backward()"]
        TopoSort["Topological Sort<br/>DFS traversal"]
        GradAccum["Gradient Accumulation<br/>GradTensorHolder"]
        GradCompute["Gradient Computation<br/>GradNode::operator()"]
    end
    
    subgraph "VJP System"
        VJPRules["VJP Rules<br/>details::*_grad functions"]
        Decomposition["Primitive Decomposition<br/>DecompInterface"]
    end
    
    Forward --> AutoMeta
    AutoMeta --> GradNode
    GradNode --> TensorWrapper
    BackwardCall --> TopoSort
    TopoSort --> GradCompute
    GradCompute --> VJPRules
    VJPRules --> Decomposition
    GradCompute --> GradAccum
```

**Diagram: Autograd System Architecture**

Sources: [paddle/fluid/eager/backward.cc:1-500](), [paddle/fluid/eager/autograd_meta.h](), [paddle/fluid/eager/grad_node_info.h]()

---

## Core Data Structures

### AutogradMeta

Each `paddle::Tensor` that participates in gradient computation has an associated `AutogradMeta` object that tracks:
- Whether gradients should be computed (`stop_gradient` flag)
- The gradient accumulator node
- Output gradient edges connecting to dependent operations
- Whether the tensor is a leaf in the computation graph

[paddle/fluid/eager/autograd_meta.h]()

### GradNode

A `GradNode` represents a backward operation corresponding to a forward operation. It stores:
- Input tensors (wrapped in `TensorWrapper` for memory efficiency)
- Attributes required for gradient computation
- Edge connections to upstream gradient nodes
- The `operator()` method that computes gradients

```mermaid
graph LR
    subgraph "Forward Operation"
        OpForward["pd_op.matmul<br/>C = matmul(A, B)"]
    end
    
    subgraph "GradNode Creation"
        GradNodeClass["MatmulGradNode"]
        SetInput["SetTensorWrapper_x(A)<br/>SetTensorWrapper_y(B)"]
        SetAttr["SetAttribute_transpose_x<br/>SetAttribute_transpose_y"]
    end
    
    subgraph "Backward Execution"
        GradOp["operator()<br/>Compute dA, dB from dC"]
        VJPCall["matmul_grad<br/>VJP implementation"]
    end
    
    OpForward --> GradNodeClass
    GradNodeClass --> SetInput
    GradNodeClass --> SetAttr
    GradNodeClass --> GradOp
    GradOp --> VJPCall
```

**Diagram: GradNode Lifecycle for a Single Operation**

Sources: [paddle/fluid/eager/grad_node_info.h](), [paddle/fluid/eager/api/generated/eager_generated/backwards/nodes.h]()

### TensorWrapper

To avoid holding references to large intermediate tensors unnecessarily, the autograd system uses `TensorWrapper` to store tensors needed for backward computation. Wrappers can be cleared when no longer needed to free memory.

[paddle/fluid/eager/tensor_wrapper.h]()

---

## Backward Propagation Mechanism

### Triggering Backward Pass

Backward computation is initiated by calling `.backward()` on a tensor. The system then:

1. **Validates the output tensor** - must be a scalar or have `grad_tensors` specified
2. **Performs topological sort** - determines execution order using DFS
3. **Executes gradient nodes** - calls `operator()` on each `GradNode` in reverse topological order
4. **Accumulates gradients** - sums gradients when a tensor is used multiple times

```mermaid
graph TB
    Start["tensor.backward()"]
    Validate["Validate output tensor<br/>CheckTensorNotEmpty"]
    GetRoot["Get root AutogradMeta<br/>Find starting GradNode"]
    Topo["Topological Sort<br/>GeneralGrad::GetSortedGradNodes"]
    Execute["Execute GradNodes<br/>Call operator() in order"]
    Accum["Accumulate Gradients<br/>GradTensorHolder::add"]
    Hooks["Apply Gradient Hooks<br/>ApplyGradientHooks"]
    Done["Gradients available<br/>tensor.gradient()"]
    
    Start --> Validate
    Validate --> GetRoot
    GetRoot --> Topo
    Topo --> Execute
    Execute --> Accum
    Accum --> Hooks
    Hooks --> Done
```

**Diagram: Backward Propagation Flow**

Sources: [paddle/fluid/eager/backward.cc:25-200](), [paddle/fluid/eager/general_grad.cc]()

### Topological Sort Implementation

The backward pass requires executing gradient nodes in the correct order - a node can only execute after all its outputs' gradients have been computed. PaddlePaddle implements this using:

**Depth-First Search (DFS)**: Starting from the output tensor's gradient node, traverse backward through the computation graph, visiting each node after all its dependencies.

**Queue-based execution**: Maintains a queue of ready-to-execute nodes based on their topology.

[paddle/fluid/eager/backward.cc:100-300]()

### Gradient Accumulation

When a tensor is used as input to multiple operations, gradients from each operation must be summed. The `GradTensorHolder` class manages this:

```mermaid
graph LR
    subgraph "Multiple Uses"
        TensorX["Tensor x"]
        Op1["Operation 1<br/>y = x + 1"]
        Op2["Operation 2<br/>z = x * 2"]
    end
    
    subgraph "Gradient Accumulation"
        Grad1["grad_y_wrt_x"]
        Grad2["grad_z_wrt_x"]
        Accumulator["GradTensorHolder<br/>Accumulates gradients"]
        FinalGrad["x.grad = grad1 + grad2"]
    end
    
    TensorX --> Op1
    TensorX --> Op2
    Op1 --> Grad1
    Op2 --> Grad2
    Grad1 --> Accumulator
    Grad2 --> Accumulator
    Accumulator --> FinalGrad
```

**Diagram: Gradient Accumulation for Multiple Uses**

Sources: [paddle/fluid/eager/accumulation/accumulation_node.cc](), [paddle/fluid/eager/grad_tensor_holder.h]()

---

## VJP (Vector-Jacobian Product) Rules

### Concept

Vector-Jacobian Product (VJP) is the computational pattern for backward differentiation. For a function `y = f(x)`, the VJP computes:

```
vjp(x, v) = v^T * ∂f/∂x
```

where `v` is the gradient of the loss with respect to `y` (the "cotangent" or "adjoint"). PaddlePaddle implements VJP rules for each operator to enable automatic differentiation.

### VJP Rule Implementation

Each operator has a corresponding VJP rule implemented as a function. For example, the `abs` operation:

| Operation | VJP Rule |
|-----------|----------|
| `y = abs(x)` | `dx = dy * sign(x)` |
| `y = sin(x)` | `dx = dy * cos(x)` |
| `y = exp(x)` | `dx = dy * exp(x)` |
| `y = matmul(x, y)` | `dx = dy @ y^T`, `dy_grad = x^T @ dy` |

The VJP implementations are located in:
- Basic operations: [paddle/fluid/primitive/decomp_rule/decomp_vjp/details.h:34-500]()
- Composite operations: [paddle/fluid/prim/api/composite_backward/composite_backward_api.h:1-1000]()

### Dynamic Shape Considerations

VJP rules must handle dynamic shapes (dimensions that are -1 at compile time). The system includes special handling:

**Whitelist for dynamic shapes**: Only certain operations are enabled for VJP with dynamic shapes.

```python
ALLOW_DYNAMIC_SHAPE_VJP_OPS = [
    "pd_op.abs", "pd_op.add", "pd_op.matmul",
    "pd_op.reshape", "pd_op.transpose", ...
]
```

[python/paddle/autograd/backward_utils.py:31-115]()

**Dynamic shape detection**: The system checks input shapes and conditionally disables primitive-based VJP.

[python/paddle/autograd/backward_utils.py:347-379]()

---

## Primitive Operator Decomposition

### Purpose

Complex operators can be decomposed into compositions of primitive operators. This approach:
- Simplifies VJP implementation (only primitives need VJP rules)
- Enables compiler optimizations on primitive sequences
- Provides a path to custom backends that only support primitives

### Decomposition Interface

Operations that support decomposition implement the `DecompInterface`:

**Declaration Generation**: Operations are listed in configuration files that drive code generation.

[paddle/fluid/pir/dialect/op_generator/decomp_interface_gen_op_list.py:24-89]()

**Implementation**: Decomposition rules are implemented as functions that expand one operation into multiple primitive operations.

Example decomposition for `layer_norm`:
```cpp
template <typename T>
Tensor layer_norm_decomp(const Tensor& x, ...) {
  // Decompose into: mean, variance, subtract, divide, multiply, add
  auto mean_val = mean<T>(x, axis, true);
  auto var_val = variance<T>(x, axis, true);
  auto normalized = (x - mean_val) / sqrt(var_val + epsilon);
  return scale * normalized + bias;
}
```

[paddle/fluid/primitive/decomp_rule/decomp_rule/composite.h:200-400]()

### Integration with Backward

```mermaid
graph TB
    subgraph "Forward Pass Options"
        ForwardOp["High-level Operation<br/>pd_op.layer_norm"]
        Choice{{"Decompose?<br/>_set_prim_all_enabled()"}}
        DirectFwd["Direct Kernel<br/>phi::LayerNormKernel"]
        DecompFwd["Decomposed Operations<br/>mean, variance, divide..."]
    end
    
    subgraph "Backward Pass"
        DirectBwd["Direct Backward<br/>LayerNormGradKernel"]
        DecompBwd["VJP of Primitives<br/>mean_grad, divide_grad..."]
    end
    
    ForwardOp --> Choice
    Choice -->|"No"| DirectFwd
    Choice -->|"Yes"| DecompFwd
    DirectFwd --> DirectBwd
    DecompFwd --> DecompBwd
```

**Diagram: Decomposition in Forward and Backward**

Sources: [paddle/fluid/primitive/base/decomp_trans.cc:164-350](), [paddle/fluid/prim/utils/utils.cc]()

---

## Code Generation for Autograd

### Automatic Code Generation

PaddlePaddle uses code generation to create forward and backward operations from YAML specifications. The generator reads:

**Operator definitions**: [paddle/phi/api/yaml/ops.yaml]()
**Backward definitions**: [paddle/phi/api/yaml/backward.yaml]()

And produces:
- Forward operation C++ implementations
- Backward `GradNode` class definitions
- VJP calling code

### Generator Structure

```mermaid
graph LR
    subgraph "Input Files"
        OpsYAML["ops.yaml<br/>Forward op specs"]
        BackwardYAML["backward.yaml<br/>Backward op specs"]
    end
    
    subgraph "Generator"
        Parser["ParseYamlBackward<br/>Extract op info"]
        Templates["Code Templates<br/>NODE_DECLARATION_TEMPLATE<br/>GRAD_FUNCTION_TEMPLATE"]
        Generator["eager_gen.py<br/>Code generation logic"]
    end
    
    subgraph "Output Files"
        NodesH["nodes.h<br/>GradNode declarations"]
        NodesCC["nodes.cc<br/>operator() implementations"]
        ForwardH["dygraph_functions.h<br/>Forward API"]
        ForwardCC["dygraph_functions.cc"]
    end
    
    OpsYAML --> Parser
    BackwardYAML --> Parser
    Parser --> Generator
    Templates --> Generator
    Generator --> NodesH
    Generator --> NodesCC
    Generator --> ForwardH
    Generator --> ForwardCC
```

**Diagram: Code Generation Pipeline**

Sources: [paddle/fluid/eager/auto_code_generator/generator/eager_gen.py:1-1000]()

### Generated Code Structure

Each backward operation generates a `GradNode` class with:

**Member variables**: Store input tensors and attributes
```cpp
class AddGradNode : public GradNodeBase {
  egr::TensorWrapper x_;
  egr::TensorWrapper y_;
  int axis_;
};
```

**Setter methods**: Called during forward to save tensors
```cpp
void SetTensorWrapper_x(const paddle::Tensor& x) {
  x_ = egr::TensorWrapper(x, true);
}
```

**operator() method**: Computes gradients when called during backward
```cpp
paddle::small_vector<std::vector<paddle::Tensor>, egr::kSlotSmallVectorSize>
AddGradNode::operator()(
    paddle::small_vector<std::vector<paddle::Tensor>, egr::kSlotSmallVectorSize>& grads,
    bool create_graph) {
  // Call add_grad VJP implementation
  // Return gradients for x and y
}
```

[paddle/fluid/eager/api/generated/eager_generated/backwards/nodes.h](), [paddle/fluid/eager/api/generated/eager_generated/backwards/nodes.cc]()

---

## PIR Mode Autograd

### PIR Backward Utilities

In static graph (PIR) mode, backward operations are generated through program transformation rather than dynamic graph construction. The key utilities are:

**State Management**: Tracks relationships between forward values and backward values.

```python
class State:
    """Record relationship of forward op/value and backward op/value"""
    def __init__(self, block):
        self.value_to_valuegrad = ValueDict(default_factory=list)
        self.op_to_opgrad = collections.defaultdict(list)
```

[python/paddle/autograd/backward_utils.py:282-344]()

**ValueDict and ValueSet**: Special containers that use `pir.Value` objects as keys, handling equality correctly.

[python/paddle/autograd/backward_utils.py:147-280]()

### Backward Pass Generation

The PIR backward pass:

1. **Traverses forward operations** in reverse topological order
2. **Calls VJP interface** for each operation to generate gradient operations
3. **Handles control flow** (if/while) by recursively processing sub-blocks
4. **Manages gradient accumulation** when values are used multiple times
5. **Prunes unused gradients** to optimize the backward graph

[python/paddle/autograd/backward.py]()

### Control Flow Handling

Control flow operations (if/while) require special handling:

```mermaid
graph TB
    subgraph "Forward Program"
        IfOp["pd_op.if<br/>condition"]
        TrueBlock["True Block<br/>Operations"]
        FalseBlock["False Block<br/>Operations"]
    end
    
    subgraph "Backward Program"
        IfGrad["pd_op.if<br/>same condition"]
        TrueGrad["True Block Backward<br/>VJP of true operations"]
        FalseGrad["False Block Backward<br/>VJP of false operations"]
    end
    
    IfOp --> TrueBlock
    IfOp --> FalseBlock
    TrueBlock --> TrueGrad
    FalseBlock --> FalseGrad
    TrueGrad --> IfGrad
    FalseGrad --> IfGrad
```

**Diagram: Control Flow Backward Generation**

The backward of control flow reuses the same condition and generates backward operations for each branch.

[python/paddle/autograd/backward_utils.py:398-415](), [python/paddle/autograd/ir_backward.py]()

---

## Higher-Order Gradients

PaddlePaddle supports computing gradients of gradients (second-order, third-order, etc.) through double backward operations. 

### Double Backward Implementation

For an operation with backward `dy/dx`, the double backward computes:
- `d(dy)/dx` - how the gradient changes with respect to input
- `d(dy)/d(out_grad)` - how the gradient changes with respect to upstream gradient

Example for `tanh`:
```cpp
template <typename T>
void tanh_double_grad(const Tensor& out,
                      const Tensor& grad_out,
                      const Tensor& grad_x_grad,
                      Tensor* out_grad,
                      Tensor* grad_out_grad) {
  // tanh grad: dx = (1 - out^2) * dy
  // Double grad:
  // d(out) = -2 * dy * out * ddx
  // d(dy) = (1 - out^2) * ddx
  auto out_m_grad_x_grad = out * grad_x_grad;
  if (out_grad) {
    auto out_grad_tmp = -2 * grad_out * out_m_grad_x_grad;
    set_output<T>(out_grad_tmp, out_grad);
  }
  if (grad_out_grad) {
    auto grad_out_grad_tmp = grad_x_grad - out * out_m_grad_x_grad;
    set_output<T>(grad_out_grad_tmp, grad_out_grad);
  }
}
```

[paddle/fluid/prim/api/composite_backward/composite_double_backward_api.h:38-56]()

### Triple Backward

Some operations support third-order gradients for advanced optimization algorithms and physics simulations.

[paddle/fluid/prim/api/composite_backward/composite_double_backward_api.h]()

---

## Summary Table

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **AutogradMeta** | Track gradient requirements per tensor | [paddle/fluid/eager/autograd_meta.h]() |
| **GradNode** | Store backward function and inputs | [paddle/fluid/eager/grad_node_info.h]() |
| **TensorWrapper** | Memory-efficient tensor storage | [paddle/fluid/eager/tensor_wrapper.h]() |
| **Backward Engine** | Topological sort and execution | [paddle/fluid/eager/backward.cc]() |
| **VJP Rules** | Gradient computation for operators | [paddle/fluid/primitive/decomp_rule/decomp_vjp/details.h]() |
| **Decomposition** | Break complex ops into primitives | [paddle/fluid/primitive/decomp_rule/decomp_rule/composite.h]() |
| **Code Generator** | Auto-generate backward code | [paddle/fluid/eager/auto_code_generator/generator/eager_gen.py]() |
| **PIR Backward** | Static graph autograd | [python/paddle/autograd/backward_utils.py]() |

Sources: All files listed in the table above.

---

