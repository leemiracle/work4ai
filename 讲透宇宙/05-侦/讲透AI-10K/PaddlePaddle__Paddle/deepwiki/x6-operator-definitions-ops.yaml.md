<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page Operator Definitions (ops.yaml) · fetched 2026-11-19 -->

# Operator Definitions (ops.yaml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.h)
- [paddle/phi/ops/yaml/ops.yaml](paddle/phi/ops/yaml/ops.yaml)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_binary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_binary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_multinary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_multinary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_nullary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_nullary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_unary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_unary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_utils.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_utils.py)
- [test/legacy_test/test_empty_op.py](test/legacy_test/test_empty_op.py)

</details>



This document describes the YAML-based operator definition system in PaddlePaddle, centered around the `ops.yaml` file. This file serves as the single source of truth for defining operators, their inputs/outputs, metadata inference rules, kernel implementations, and automatic differentiation rules. It drives code generation for both dynamic and static execution modes.

For information about operator execution and kernel dispatch, see [Operator System](#2.1). For details on backward operator definitions, see the `backward.yaml` file (not covered here). For InferMeta implementation details, see [InferMeta and Type Inference](#2.1.3).

## Overview and Purpose

The `ops.yaml` file defines the interface and behavior of operators in a declarative format. Each operator definition specifies:
- Input arguments and output tensors
- Metadata inference functions for determining output shapes and data types
- Kernel implementations for different backends
- Distributed execution rules (SPMD)
- Backward operator linkage for automatic differentiation
- Optional inplace operations and traits

This YAML-based approach ensures consistency across Python API, dynamic graph execution, and static graph compilation, and enables automated code generation for operator registration and bindings.

**Sources:** [paddle/phi/ops/yaml/ops.yaml:1-7]()

## YAML File Structure

The `ops.yaml` file contains a list of operator definitions, each represented as a YAML dictionary. Here's the canonical structure:

```mermaid
graph TB
    YAML["ops.yaml"]
    OpDef["Operator Definition"]
    
    Args["args: Input tensors<br/>and attributes"]
    Output["output: Output tensor<br/>specifications"]
    InferMeta["infer_meta: Metadata<br/>inference function"]
    Kernel["kernel: Kernel function<br/>and data type"]
    
    Optional["Optional Fields"]
    Backward["backward: Link to<br/>backward operator"]
    Inplace["inplace: In-place<br/>mappings"]
    Interfaces["interfaces: Interface<br/>implementations"]
    Traits["traits: Operator<br/>characteristics"]
    SPMD["spmd_rule: Distributed<br/>execution rules"]
    
    YAML --> OpDef
    OpDef --> Args
    OpDef --> Output
    OpDef --> InferMeta
    OpDef --> Kernel
    OpDef --> Optional
    
    Optional --> Backward
    Optional --> Inplace
    Optional --> Interfaces
    Optional --> Traits
    Optional --> SPMD
```

**Sources:** [paddle/phi/ops/yaml/ops.yaml:10-72]()

## Core Operator Definition Fields

### Minimal Example

```yaml
- op : abs
  args : (Tensor x)
  output : Tensor(out)
  infer_meta :
    func : RealAndImagInferMeta
  kernel :
    func : abs
    data_type : x
```

**Sources:** [paddle/phi/ops/yaml/ops.yaml:10-18]()

### Field Descriptions

| Field | Required | Description |
|-------|----------|-------------|
| `op` | Yes | Operator name used in Python API and IR |
| `args` | Yes | Function signature: tensors, scalars, attributes |
| `output` | Yes | Output tensor names and types |
| `infer_meta.func` | Yes | C++ function to infer output metadata |
| `kernel.func` | Yes | Kernel implementation function name |
| `kernel.data_type` | No | Which input determines kernel data type |
| `backward` | No | Name of corresponding backward operator |
| `inplace` | No | Input-to-output inplace mappings |
| `interfaces` | No | Interfaces implemented by operator |
| `traits` | No | Operator traits/properties |
| `optional` | No | Optional input/output tensors |

**Sources:** [paddle/phi/ops/yaml/ops.yaml:10-100]()

### Arguments Field Format

The `args` field specifies operator inputs in a C++-style function signature:

```yaml
# Single tensor input
args : (Tensor x)

# Multiple inputs with attributes
args : (Tensor x, Tensor y, float alpha=1.0, bool inplace=false)

# IntArray and Scalar types
args : (Tensor x, IntArray shape, Scalar value=0)

# Variadic inputs
args : (Tensor[] inputs, int axis=0)

# Optional inputs
args : (Tensor x, Tensor bias)  # bias can be optional if listed in 'optional' field
```

**Sources:** [paddle/phi/ops/yaml/ops.yaml:11,74-76,100-102,139-140,814-816]()

### Output Field Format

The `output` field specifies operator outputs:

```yaml
# Single output
output : Tensor(out)

# Multiple outputs
output : Tensor(out), Tensor(indices)

# Variadic outputs with size
output : Tensor[](out){num_outputs}

# Multiple named outputs
output : Tensor(softmax), Tensor(loss)
```

**Sources:** [paddle/phi/ops/yaml/ops.yaml:12,361,284,877]()

## Code Generation Pipeline

The YAML definitions drive automatic code generation through several Python scripts:

```mermaid
graph LR
    YAML["ops.yaml"]
    OpGen["op_gen.py"]
    EagerGen["eager_gen.py"]
    
    OpClasses["C++ Operator Classes<br/>pd_op.h, pd_op.cc"]
    EagerAPI["Eager API<br/>eager/api/*.cc"]
    PyBind["Python Bindings<br/>_C_ops"]
    
    YAML --> OpGen
    YAML --> EagerGen
    
    OpGen --> OpClasses
    EagerGen --> EagerAPI
    EagerAPI --> PyBind
```

Generated artifacts include:
- **PIR Operator Classes**: `pd_op.h` and `pd_op.cc` containing `paddle::dialect::AbsOp`, etc.
- **Eager Forward Functions**: Functions in `paddle/fluid/eager/api/generated/eager_generated/forwards/` 
- **Python Bindings**: `_C_ops` module exposing operators to Python

**Sources:** [paddle/phi/ops/yaml/ops.yaml:1-7]()

## InferMeta: Shape and Type Inference

The `infer_meta` field specifies how to compute output tensor metadata (shape, dtype, layout) from input metadata.

### InferMeta Function Structure

```yaml
- op : concat
  args : (Tensor[] x, Scalar axis=0)
  output : Tensor
  infer_meta :
    func : ConcatInferMeta
    param : [x, axis]
    spmd_rule : ConcatInferSpmdDynamic
```

- **`func`**: C++ function name implementing metadata inference
- **`param`**: Optional parameter mapping if function signature differs from `args`
- **`spmd_rule`**: Optional SPMD rule for distributed execution (see [SPMD Rules for Distributed Operations](#2.1.4))

### InferMeta Implementation Categories

InferMeta functions are organized by operator arity in the codebase:

| Category | Header Files | Description |
|----------|--------------|-------------|
| Unary | [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.h:20-174]() | Single input operators |
| Binary | [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.h:21-106]() | Two input operators |
| Multiary | [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.h:21-145]() | Multiple input operators |
| Nullary | [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.h:20-42]() | No input operators (generators) |

**Sources:** [paddle/phi/ops/yaml/ops.yaml:1085-1094]()

## Symbolic Shape Inference

PaddlePaddle supports symbolic shape inference for dynamic shapes using the `InferSymbolicShapeInterface`. This enables shape reasoning at compile time even when concrete dimensions are unknown.

### Symbolic Shape Interface

```yaml
- op : abs
  interfaces : paddle::dialect::InferSymbolicShapeInterface
```

When this interface is declared, the operator must implement symbolic shape inference logic:

```mermaid
graph TB
    Op["pd_op.abs"]
    Interface["InferSymbolicShapeInterface"]
    InferFunc["AbsOpInferSymbolicShape()"]
    
    ShapeAnalysis["ShapeConstraintIRAnalysis"]
    DimExpr["symbol::DimExpr<br/>S0, S1, S0*S1, etc."]
    Constraints["Equality and Broadcast<br/>Constraints"]
    
    Op --> Interface
    Interface --> InferFunc
    InferFunc --> ShapeAnalysis
    ShapeAnalysis --> DimExpr
    ShapeAnalysis --> Constraints
```

### Implementation Example

For element-wise unary operators:

```cpp
bool AbsOpInferSymbolicShape(
    pir::Operation *op, 
    pir::InferSymbolicShapeContext *infer_context) {
  const auto &operand_shape =
      infer_context->GetShapeOrDataForValue(op->operand_source(0)).shape();
  infer_context->SetShapeOrDataForValue(
      op->result(0),
      symbol::ShapeOrDataDimExprs{
          symbol::TensorShapeOrDataDimExprs(operand_shape)});
  return true;
}
```

**Sources:** [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc:20-34](), [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc:224-275]()

### Symbolic Dimension Expressions

Symbolic shapes are represented using `symbol::DimExpr`, which can encode:
- Concrete integers: `symbol::DimExpr{64}`
- Symbolic dimensions: `S0`, `S1`, `S2` (unique symbols per unknown dimension)
- Arithmetic operations: `S0 * S1`, `(S0 + S1) / 2`, `Max(S0, S1)`
- Relationships: `Broadcast(S0, S1)` for broadcasting compatibility

**Sources:** [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc:19-86](), [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.cc:18-77]()

## Kernel Dispatch Configuration

The `kernel` field specifies how to select and dispatch to kernel implementations.

### Basic Kernel Configuration

```yaml
- op : abs
  kernel :
    func : abs
    data_type : x
```

- **`func`**: Kernel function name in `phi::kernels`
- **`data_type`**: Which input tensor determines the kernel's data type

### Multiple Kernel Signatures

Some operators support different input/output layouts:

```yaml
- op : adagrad_
  kernel :
    func : adagrad {dense, dense, dense, dense, dense -> dense, dense, dense}
           adagrad_dense_param_sparse_grad {dense, selected_rows, dense, dense, dense -> dense, dense, dense}
    data_type : param
```

This declares two kernel variants:
1. All dense tensors
2. Sparse gradient input (`selected_rows` format)

**Sources:** [paddle/phi/ops/yaml/ops.yaml:87-98]()

### Backend and Data Type Selection

```yaml
- op : assign_value_
  kernel :
    func : assign_value
    param : [shape, dtype, values]
    data_type : dtype
    backend : place > output
```

- **`param`**: Kernel parameter mapping
- **`data_type`**: Attribute or tensor determining dtype
- **`backend`**: Device placement priority (`place > output` means prefer `place` attribute, fallback to `output` tensor's device)

**Sources:** [paddle/phi/ops/yaml/ops.yaml:466-479]()

## Backward Operators and Automatic Differentiation

The `backward` field links forward operators to their corresponding gradient operators defined in `backward.yaml`.

### Forward-Backward Linkage

```yaml
# Forward operator
- op : abs
  backward : abs_grad

# In backward.yaml:
# - backward_op : abs_grad
#   forward : abs(Tensor x) -> Tensor(out)
#   args : (Tensor x, Tensor out_grad)
#   output : Tensor(x_grad)
```

This linkage enables automatic gradient computation during backpropagation.

**Sources:** [paddle/phi/ops/yaml/ops.yaml:20,56,79]()

### No-Gradient Operators

Operators without `backward` field cannot be differentiated:

```yaml
- op : accuracy
  traits : paddle::dialect::ForwardOnlyTrait
```

The `ForwardOnlyTrait` explicitly marks operators that don't support gradients.

**Sources:** [paddle/phi/ops/yaml/ops.yaml:33]()

## Inplace Operations

The `inplace` field specifies input-to-output inplace mappings for memory optimization:

```yaml
- op : abs
  inplace: (x -> out)

- op : adam_
  inplace : (param -> param_out), (moment1 -> moment1_out), (moment2 -> moment2_out)
```

This allows the kernel to reuse input memory for output, reducing memory footprint. The trailing underscore in `adam_` conventionally indicates an inplace operator.

**Sources:** [paddle/phi/ops/yaml/ops.yaml:19,111]()

## Interfaces and Traits

### Operator Interfaces

Interfaces declare additional capabilities that operators implement:

| Interface | Purpose |
|-----------|---------|
| `paddle::dialect::InferSymbolicShapeInterface` | Symbolic shape inference support |
| `paddle::dialect::LayoutTransformationInterface` | Layout transformation support (NCHW/NHWC) |
| `paddle::dialect::GetKernelTypeForVarInterface` | Custom kernel type selection |

```yaml
- op : abs
  interfaces : paddle::dialect::InferSymbolicShapeInterface, paddle::dialect::LayoutTransformationInterface
```

**Sources:** [paddle/phi/ops/yaml/ops.yaml:21,57,193]()

### Operator Traits

Traits describe operator properties:

| Trait | Meaning |
|-------|---------|
| `pir::UnaryElementWiseTrait` | Element-wise unary operation |
| `pir::BinaryElementWiseTrait` | Element-wise binary operation |
| `pir::SideEffectTrait` | Has side effects (modifies state) |
| `paddle::dialect::ForwardOnlyTrait` | Cannot be differentiated |

```yaml
- op : abs
  traits: pir::UnaryElementWiseTrait

- op : adam_
  traits : pir::SideEffectTrait, paddle::dialect::ForwardOnlyTrait
```

**Sources:** [paddle/phi/ops/yaml/ops.yaml:22,112]()

## Optional Tensors

The `optional` field lists inputs/outputs that may be null:

```yaml
- op : adam_
  args : (..., Tensor moment2_max, Tensor master_param, ...)
  output : (..., Tensor(moment2_max_out), Tensor(master_param_out))
  optional : moment2_max, master_param, skip_update, moment2_max_out, master_param_out
```

This is used for conditional features (e.g., mixed precision training only uses `master_param` when enabled).

**Sources:** [paddle/phi/ops/yaml/ops.yaml:110]()

## Data Transformation Hints

The `data_transform` field provides hints for automatic type casting:

```yaml
- op : asgd_
  data_transform :
    support_trans_dtype : learning_rate, n
```

This allows automatic casting of `learning_rate` and `n` inputs to match the primary data type.

**Sources:** [paddle/phi/ops/yaml/ops.yaml:410-411]()

## Complete Operator Example

Here's a fully-featured operator definition showing all major fields:

```yaml
- op : adam_
  args : (Tensor param, Tensor grad, Tensor learning_rate, Tensor moment1, 
          Tensor moment2, Tensor moment2_max, Tensor beta1_pow, Tensor beta2_pow, 
          Tensor master_param, Tensor skip_update, 
          Scalar beta1 = 0.9f, Scalar beta2 = 0.999f, Scalar epsilon = 1.0e-8f, 
          bool lazy_mode = false, int64_t min_row_size_to_use_multithread = 1000, 
          bool multi_precision = false, bool use_global_beta_pow = false, 
          bool amsgrad = false)
  output : Tensor(param_out), Tensor(moment1_out), Tensor(moment2_out), 
           Tensor(moment2_max_out), Tensor(beta1_pow_out), Tensor(beta2_pow_out), 
           Tensor(master_param_out)
  infer_meta :
    func : AdamInferMeta
    spmd_rule : AdamInferSpmdDynamic
  kernel :
    func : adam {dense, dense, dense, dense, dense, dense, dense, dense, dense, dense -> dense, dense, dense, dense, dense, dense, dense},
           adam_dense_param_sparse_grad {dense, selected_rows, dense, dense, dense, dense, dense, dense, dense, dense -> dense, dense, dense, dense, dense, dense, dense}
    data_type : param
  optional : moment2_max, master_param, skip_update, moment2_max_out, master_param_out
  inplace : (param -> param_out), (moment1 -> moment1_out), (moment2 -> moment2_out), 
            (moment2_max -> moment2_max_out), (beta1_pow -> beta1_pow_out), 
            (beta2_pow -> beta2_pow_out), (master_param -> master_param_out)
  traits : pir::SideEffectTrait, paddle::dialect::ForwardOnlyTrait
```

This optimizer operator demonstrates:
- Multiple required and optional tensor inputs
- Scalar hyperparameters with defaults
- Multiple outputs with inplace mappings
- SPMD rule for distributed execution
- Multiple kernel variants (dense/sparse gradient)
- Forward-only trait (optimizer has no backward)
- Side effect trait (modifies parameters)

**Sources:** [paddle/phi/ops/yaml/ops.yaml:100-112]()

## Operator Execution Flow

```mermaid
graph TB
    Python["Python API<br/>paddle.abs(x)"]
    COps["_C_ops.abs()"]
    Eager["EagerAPI<br/>abs_impl()"]
    
    InferMeta["InferMeta<br/>RealAndImagInferMeta()"]
    KernelFactory["KernelFactory"]
    KernelKey["KernelKey<br/>backend, dtype, layout"]
    
    PhiKernel["phi::AbsKernel<br/>CPU, GPU, XPU"]
    
    InferSym["InferSymbolicShape<br/>AbsOpInferSymbolicShape()"]
    ShapeAnalysis["ShapeConstraintIRAnalysis"]
    
    Python --> COps
    COps --> Eager
    
    Eager --> InferMeta
    Eager --> KernelFactory
    
    InferMeta --> KernelFactory
    KernelFactory --> KernelKey
    KernelKey --> PhiKernel
    
    Eager -.PIR mode.-> InferSym
    InferSym --> ShapeAnalysis
    ShapeAnalysis --> PhiKernel
```

**Execution Stages:**

1. **Python Layer**: User calls `paddle.abs(x)`
2. **C++ Binding**: Dispatches to `_C_ops.abs()` (generated from YAML)
3. **Eager Execution**: Calls generated eager API implementation
4. **Metadata Inference**: `RealAndImagInferMeta()` computes output shape/dtype
5. **Symbolic Shape** (PIR mode): `AbsOpInferSymbolicShape()` infers symbolic dimensions
6. **Kernel Selection**: `KernelFactory` selects kernel based on device/dtype
7. **Kernel Execution**: Dispatches to `phi::AbsKernel<T, Context>` on target backend

**Sources:** [paddle/phi/ops/yaml/ops.yaml:10-22](), [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc:20-34]()

## Testing Symbolic Shape Inference

The symbolic shape inference system is tested extensively:

```python
# From test_infer_sym_shape_unary_op.py
class ArgMaxMinNet(paddle.nn.Layer):
    def forward(self, x):
        argmax_out = paddle.argmax(x)
        argmin_out = paddle.argmin(x, axis=-1)
        return argmax_out, argmin_out

# Expected symbolic shapes
expected = [
    'shape[], data[NULL]',          # argmax reduces all dims
    'shape[S0, S1], data[NULL]',    # argmin keeps dims except last
]
```

Tests verify that:
- Dimension symbols (`S0`, `S1`) are correctly propagated
- Reduction operations compute correct output shapes
- Broadcasting constraints are properly established
- Data-dependent shapes (e.g., `arange`) are handled

**Sources:** [test/ir/pir/cinn/symbolic/test_infer_sym_shape_unary_op.py:37-73](), [test/ir/pir/cinn/symbolic/test_infer_sym_shape_nullary_op.py:32-68]()

## Summary

The `ops.yaml` file provides a declarative, single-source-of-truth definition for PaddlePaddle operators. Key aspects include:

- **Declarative Syntax**: YAML format describes operator interface, not implementation
- **Code Generation**: Drives automatic generation of C++ operators, eager APIs, and Python bindings
- **Metadata Inference**: Links to InferMeta functions for static shape/type analysis
- **Symbolic Shapes**: Supports dynamic shape inference through symbolic dimension expressions
- **Distributed Execution**: Integrates SPMD rules for automatic parallelization
- **Automatic Differentiation**: Links forward operators to backward gradients
- **Optimization Hints**: Declares inplace operations, optional tensors, and data transformations

This design ensures consistency across execution modes (eager, static graph, JIT), enables powerful compiler optimizations, and provides a maintainable foundation for adding new operators to the framework.

**Sources:** [paddle/phi/ops/yaml/ops.yaml:1-7](), [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc:1-219](), [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.cc:1-63]()

---

