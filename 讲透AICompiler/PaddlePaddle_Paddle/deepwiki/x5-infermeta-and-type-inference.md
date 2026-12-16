<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page InferMeta and Type Inference · fetched 2026-11-17 -->

# InferMeta and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/pir/dialect/op_generator/ops_api_gen.py](paddle/fluid/pir/dialect/op_generator/ops_api_gen.py)
- [paddle/fluid/pir/dialect/operator/utils/utils.cc](paddle/fluid/pir/dialect/operator/utils/utils.cc)
- [paddle/fluid/pir/serialize_deserialize/patch/0.yaml](paddle/fluid/pir/serialize_deserialize/patch/0.yaml)
- [paddle/fluid/pybind/auto_parallel_py.cc](paddle/fluid/pybind/auto_parallel_py.cc)
- [paddle/phi/core/compat/op_utils.h](paddle/phi/core/compat/op_utils.h)
- [paddle/phi/core/distributed/auto_parallel/inferspmd_utils.cc](paddle/phi/core/distributed/auto_parallel/inferspmd_utils.cc)
- [paddle/phi/core/distributed/auto_parallel/inferspmd_utils.h](paddle/phi/core/distributed/auto_parallel/inferspmd_utils.h)
- [paddle/phi/infermeta/backward.cc](paddle/phi/infermeta/backward.cc)
- [paddle/phi/infermeta/backward.h](paddle/phi/infermeta/backward.h)
- [paddle/phi/infermeta/binary.cc](paddle/phi/infermeta/binary.cc)
- [paddle/phi/infermeta/binary.h](paddle/phi/infermeta/binary.h)
- [paddle/phi/infermeta/multiary.cc](paddle/phi/infermeta/multiary.cc)
- [paddle/phi/infermeta/multiary.h](paddle/phi/infermeta/multiary.h)
- [paddle/phi/infermeta/spmd_rules/put_along_axis.cc](paddle/phi/infermeta/spmd_rules/put_along_axis.cc)
- [paddle/phi/infermeta/spmd_rules/put_along_axis.h](paddle/phi/infermeta/spmd_rules/put_along_axis.h)
- [paddle/phi/infermeta/spmd_rules/rules.cc](paddle/phi/infermeta/spmd_rules/rules.cc)
- [paddle/phi/infermeta/spmd_rules/rules.h](paddle/phi/infermeta/spmd_rules/rules.h)
- [paddle/phi/infermeta/spmd_rules/topk.cc](paddle/phi/infermeta/spmd_rules/topk.cc)
- [paddle/phi/infermeta/spmd_rules/topk.h](paddle/phi/infermeta/spmd_rules/topk.h)
- [paddle/phi/infermeta/ternary.cc](paddle/phi/infermeta/ternary.cc)
- [paddle/phi/infermeta/ternary.h](paddle/phi/infermeta/ternary.h)
- [paddle/phi/infermeta/unary.cc](paddle/phi/infermeta/unary.cc)
- [paddle/phi/infermeta/unary.h](paddle/phi/infermeta/unary.h)
- [paddle/phi/ops/yaml/backward.yaml](paddle/phi/ops/yaml/backward.yaml)
- [paddle/phi/ops/yaml/inconsistent/dygraph_backward.yaml](paddle/phi/ops/yaml/inconsistent/dygraph_backward.yaml)
- [paddle/phi/ops/yaml/inconsistent/dygraph_ops.yaml](paddle/phi/ops/yaml/inconsistent/dygraph_ops.yaml)
- [paddle/phi/ops/yaml/inconsistent/static_backward.yaml](paddle/phi/ops/yaml/inconsistent/static_backward.yaml)
- [paddle/phi/ops/yaml/inconsistent/static_ops.yaml](paddle/phi/ops/yaml/inconsistent/static_ops.yaml)
- [paddle/phi/ops/yaml/inconsistent/update_ops.yaml](paddle/phi/ops/yaml/inconsistent/update_ops.yaml)
- [paddle/phi/ops/yaml/legacy/backward_exclude.yaml](paddle/phi/ops/yaml/legacy/backward_exclude.yaml)
- [paddle/phi/ops/yaml/legacy/ops_exclude.yaml](paddle/phi/ops/yaml/legacy/ops_exclude.yaml)
- [paddle/phi/ops/yaml/legacy/static_backward.yaml](paddle/phi/ops/yaml/legacy/static_backward.yaml)
- [paddle/phi/ops/yaml/legacy/static_ops.yaml](paddle/phi/ops/yaml/legacy/static_ops.yaml)
- [paddle/phi/ops/yaml/op_compat.yaml](paddle/phi/ops/yaml/op_compat.yaml)
- [test/auto_parallel/spmd_rules/CMakeLists.txt](test/auto_parallel/spmd_rules/CMakeLists.txt)
- [test/auto_parallel/spmd_rules/test_put_along_axis_rule.py](test/auto_parallel/spmd_rules/test_put_along_axis_rule.py)
- [test/auto_parallel/spmd_rules/test_topk_rule.py](test/auto_parallel/spmd_rules/test_topk_rule.py)
- [test/cpp/auto_parallel/spmd_rule_test.cc](test/cpp/auto_parallel/spmd_rule_test.cc)
- [test/ir/pir/translator/CMakeLists.txt](test/ir/pir/translator/CMakeLists.txt)
- [test/prim/prim/vjp/eager/test_comp_eager_pow_grad.py](test/prim/prim/vjp/eager/test_comp_eager_pow_grad.py)
- [test/white_list/pir_op_test_white_list](test/white_list/pir_op_test_white_list)

</details>



## Purpose and Scope

This document describes the InferMeta system in PaddlePaddle, which is responsible for determining output tensor properties (shape, data type, layout) from input tensors and operator attributes at **graph construction time**. InferMeta functions perform static type and shape inference before kernel execution, enabling the framework to allocate output tensors and validate operator usage.

For **runtime dynamic shape handling**, see [Symbolic Shape Inference](#2.1.2). For the **YAML operator definition system** that references InferMeta functions, see [Operator Definitions (ops.yaml)](#2.1.1). For **distributed tensor partitioning rules**, see [SPMD Rules for Distributed Operations](#2.1.4).

---

## InferMeta Function Overview

InferMeta functions are C++ functions that compute output tensor metadata (dimensions, data type, layout, LoD) from input tensors and operator attributes. They are called during graph construction, before any kernel execution.

### Function Signature Pattern

InferMeta functions follow a standard signature pattern:

```cpp
void [OpName]InferMeta(const MetaTensor& input1,
                       const MetaTensor& input2,
                       <attributes>,
                       MetaTensor* output,
                       MetaConfig config = MetaConfig())
```

**Key components:**
- **Input parameters**: `const MetaTensor&` for input tensors
- **Attributes**: Operator-specific parameters (scalars, arrays, enums)
- **Output parameters**: `MetaTensor*` for output tensors (modified in-place)
- **MetaConfig**: Optional configuration for runtime vs compile-time behavior

Sources: [paddle/phi/infermeta/unary.cc:49-57](), [paddle/phi/infermeta/binary.cc:95-104]()

---

## MetaTensor Abstraction

`MetaTensor` is a lightweight tensor metadata container used during shape inference. It provides access to tensor properties without requiring actual data:

| Method | Purpose |
|--------|---------|
| `dims()` | Get tensor dimensions (DDim) |
| `dtype()` | Get data type (DataType enum) |
| `layout()` | Get memory layout (DataLayout) |
| `set_dims(DDim)` | Set output dimensions |
| `set_dtype(DataType)` | Set output data type |
| `set_layout(DataLayout)` | Set output layout |
| `share_lod(MetaTensor)` | Copy LoD from another tensor |

```mermaid
graph LR
    subgraph "Input MetaTensors"
        Input1["MetaTensor x<br/>dims, dtype, layout"]
        Input2["MetaTensor y<br/>dims, dtype, layout"]
    end
    
    subgraph "InferMeta Function"
        Compute["Compute Output Properties<br/>- Shape calculation<br/>- Type promotion<br/>- Layout inference"]
    end
    
    subgraph "Output MetaTensor"
        Output["MetaTensor* out<br/>set_dims()<br/>set_dtype()<br/>set_layout()"]
    end
    
    Input1 --> Compute
    Input2 --> Compute
    Compute --> Output
```

**Diagram: MetaTensor flow through InferMeta functions**

Sources: [paddle/phi/core/meta_tensor.h](), [paddle/phi/infermeta/unary.cc:514-524]()

---

## MetaConfig: Runtime vs Compile-Time Behavior

`MetaConfig` controls whether InferMeta executes in **compile-time** (graph construction) or **runtime** (execution) mode:

```cpp
struct MetaConfig {
  bool is_runtime = false;  // true = runtime, false = compile-time
};
```

**Compile-time mode** (`is_runtime = false`):
- Allows unknown dimensions (-1)
- Skips validation that requires concrete tensor values
- Used during static graph construction

**Runtime mode** (`is_runtime = true`):
- Requires concrete dimensions
- Performs full validation
- Used when shape information is only available at execution time

Example from `ArgMinMaxInferMeta`:

```cpp
if (!config.is_runtime && axis.FromTensor()) {
  // Compile-time: set all dimensions to -1 if axis is dynamic
  vec = std::vector<int64_t>(x.dims().size(), -1);
} else {
  // Runtime: compute exact output dimensions
  for (int64_t i = 0; i < int_axis; i++)
    vec.emplace_back(x_dims[i]);
  // ...
}
```

Sources: [paddle/phi/infermeta/unary.cc:274-294]()

---

## Organization by Operator Arity

InferMeta functions are organized into separate files based on the number of input tensors:

```mermaid
graph TB
    subgraph "InferMeta Organization"
        Unary["paddle/phi/infermeta/unary.cc<br/>Single input operations<br/>abs, relu, transpose, etc."]
        Binary["paddle/phi/infermeta/binary.cc<br/>Two input operations<br/>add, matmul, concat, etc."]
        Ternary["paddle/phi/infermeta/ternary.cc<br/>Three input operations<br/>addmm, baddbmm, etc."]
        Multiary["paddle/phi/infermeta/multiary.cc<br/>Multiple input operations<br/>add_n, stack, etc."]
        Backward["paddle/phi/infermeta/backward.cc<br/>Gradient operations<br/>*_grad functions"]
    end
    
    Headers["Header Files<br/>unary.h, binary.h<br/>ternary.h, multiary.h<br/>backward.h"]
    
    Unary --> Headers
    Binary --> Headers
    Ternary --> Headers
    Multiary --> Headers
    Backward --> Headers
```

**Diagram: InferMeta file organization**

### Unary InferMeta Examples

**Simple shape-preserving operations:**
```cpp
void CastInferMeta(const MetaTensor& x, DataType out_dtype, MetaTensor* out) {
  out->set_dims(x.dims());
  out->set_layout(x.layout());
  out->share_lod(x);
  out->set_dtype(out_dtype);  // Only dtype changes
}
```

**Shape-changing operations:**
```cpp
void FlattenInferMeta(const MetaTensor& x, int start_axis, int stop_axis, 
                      MetaTensor* out) {
  auto x_dims = x.dims();
  // Compute flattened dimensions
  int64_t outer = product(slice(x_dims, 0, start_axis));
  int64_t inner = product(slice(x_dims, start_axis, stop_axis));
  out->set_dims({outer, inner, ...});
  out->set_dtype(x.dtype());
}
```

Sources: [paddle/phi/infermeta/unary.cc:514-524](), [paddle/phi/infermeta/unary.cc:2096-2145]()

### Binary InferMeta Examples

**Broadcasting operations:**
```cpp
void ElementwiseInferMeta(const MetaTensor& x, const MetaTensor& y, 
                          MetaTensor* out) {
  auto x_dims = x.dims();
  auto y_dims = y.dims();
  // Compute broadcast dimensions
  auto out_dims = BroadcastTwoDims(x_dims, y_dims);
  out->set_dims(out_dims);
  out->set_dtype(PromoteTypes(x.dtype(), y.dtype()));
}
```

**Matrix operations:**
```cpp
void MatmulInferMeta(const MetaTensor& x, const MetaTensor& y,
                     bool transpose_x, bool transpose_y, MetaTensor* out) {
  auto x_dims = x.dims();
  auto y_dims = y.dims();
  // Compute output dimensions based on matrix multiply rules
  std::vector<int64_t> out_dims = {x_dims[0], y_dims[1]};
  out->set_dims(out_dims);
  out->set_dtype(x.dtype());
}
```

Sources: [paddle/phi/infermeta/binary.cc:1-50]()

### Backward InferMeta Pattern

Backward operations typically restore the input shape:

```cpp
void AbsGradInferMeta(const MetaTensor& x, const MetaTensor& out_grad,
                      MetaTensor* x_grad) {
  // Gradient has same shape as forward input
  UnchangedInferMeta(x, x_grad);
}
```

Sources: [paddle/phi/infermeta/backward.cc:36-40]()

---

## Integration with YAML Operator Definitions

InferMeta functions are referenced in operator YAML definitions through the `infer_meta` field:

```yaml
- op : abs
  args : (Tensor x)
  output : Tensor(out)
  infer_meta :
    func : UnchangedInferMeta  # InferMeta function name
    param : [x]                 # Parameters passed to function
  kernel :
    func : abs
```

### InferMeta Configuration in YAML

| Field | Purpose |
|-------|---------|
| `func` | Name of InferMeta function (must match C++ function name) |
| `param` | List of parameters passed to InferMeta (optional, defaults to all inputs + attrs) |
| `spmd_rule` | SPMD rule for distributed inference (see [2.1.4](#2.1.4)) |

**Example with explicit parameters:**
```yaml
- op : reduce_sum
  args : (Tensor x, IntArray axis, bool keepdim)
  output : Tensor(out)
  infer_meta :
    func : ReduceInferMeta
    param : [x, axis, keepdim]  # Explicit parameter mapping
  kernel :
    func : reduce_sum
```

Sources: [paddle/phi/ops/yaml/backward.yaml:18-30](), [paddle/phi/ops/yaml/inconsistent/static_ops.yaml:6-17]()

---

## Common InferMeta Patterns

### Pattern 1: UnchangedInferMeta

Used when output has identical properties to input:

```cpp
void UnchangedInferMeta(const MetaTensor& x, MetaTensor* out) {
  out->share_meta(x);  // Copy all metadata
}
```

**Used by:** `abs`, `relu`, `exp`, `tanh`, and many activation functions.

Sources: [paddle/phi/infermeta/unary.cc:3829-3831]()

### Pattern 2: Reduction Operations

Computing reduced dimensions:

```cpp
void ReduceInferMeta(const MetaTensor& x, const IntArray& axis, 
                     bool keepdim, MetaTensor* out) {
  auto x_dims = x.dims();
  std::vector<int64_t> out_dims;
  
  for (int i = 0; i < x_dims.size(); i++) {
    if (!is_in_axis(i, axis)) {
      out_dims.push_back(x_dims[i]);
    } else if (keepdim) {
      out_dims.push_back(1);  // Keep dimension with size 1
    }
  }
  out->set_dims(out_dims);
}
```

**Used by:** `sum`, `mean`, `max`, `min`, etc.

Sources: [paddle/phi/infermeta/unary.cc:3300-3400]()

### Pattern 3: Type Promotion

Determining output dtype from inputs:

```cpp
void AddInferMeta(const MetaTensor& x, const MetaTensor& y, MetaTensor* out) {
  out->set_dims(BroadcastDims(x.dims(), y.dims()));
  
  // Promote to wider type
  if (x.dtype() == DataType::INT32 && y.dtype() == DataType::INT64) {
    out->set_dtype(DataType::INT64);
  } else if (x.dtype() == DataType::FLOAT16 && y.dtype() == DataType::FLOAT32) {
    out->set_dtype(DataType::FLOAT32);
  } else {
    out->set_dtype(x.dtype());
  }
}
```

### Pattern 4: Validation

InferMeta functions validate operator constraints:

```cpp
void BatchNormInferMeta(const MetaTensor& x, const MetaTensor& scale, ...) {
  auto x_dims = x.dims();
  
  PADDLE_ENFORCE_GE(x_dims.size(), 2,
                    "Input X must have at least 2 dimensions");
  PADDLE_ENFORCE_EQ(scale.dims()[0], x_dims[1],
                    "Scale dimension must match channels");
  
  out->set_dims(x_dims);
}
```

Sources: [paddle/phi/infermeta/unary.cc:683-750]()

---

## InferMeta Execution Flow

```mermaid
graph TB
    subgraph "Operator Definition Phase"
        YAML["ops.yaml<br/>Operator definition<br/>with infer_meta spec"]
        CodeGen["Code Generator<br/>op_gen.py"]
        OpClass["Generated Op Class<br/>MatmulOp::InferMeta()"]
    end
    
    subgraph "Graph Construction Phase"
        OpCreate["Op Creation<br/>program.append_op()"]
        CallInfer["Call InferMeta<br/>MatmulInferMeta(x, y, out)"]
        SetMeta["Set Output Metadata<br/>out->set_dims()<br/>out->set_dtype()"]
    end
    
    subgraph "Kernel Execution Phase"
        SelectKernel["Kernel Selection<br/>Based on dtype, place"]
        AllocOutput["Allocate Output Tensor<br/>Using inferred metadata"]
        Execute["Execute Kernel<br/>Compute actual values"]
    end
    
    YAML --> CodeGen
    CodeGen --> OpClass
    OpClass --> OpCreate
    OpCreate --> CallInfer
    CallInfer --> SetMeta
    SetMeta --> SelectKernel
    SelectKernel --> AllocOutput
    AllocOutput --> Execute
```

**Diagram: InferMeta execution flow from definition to execution**

### Execution Timeline

| Phase | When | Purpose |
|-------|------|---------|
| **Code Generation** | Build time | Generate op classes with InferMeta calls |
| **Graph Construction** | Program build time | Infer shapes for all ops in graph |
| **Kernel Selection** | First execution / JIT | Choose kernel based on inferred dtype/place |
| **Tensor Allocation** | Each execution | Allocate output tensors with inferred shapes |
| **Runtime InferMeta** | Dynamic shape ops | Re-infer shapes when inputs change |

Sources: [paddle/fluid/pir/dialect/op_generator/ops_api_gen.py:229-304]()

---

## Relationship to Other Systems

### InferMeta vs Symbolic Shape Inference

| Aspect | InferMeta | Symbolic Shape (2.1.2) |
|--------|-----------|------------------------|
| **Purpose** | Static shape inference | Dynamic/symbolic shape tracking |
| **When** | Graph construction | Compile + runtime |
| **Output** | Concrete dimensions or -1 | Symbolic expressions (DimExpr) |
| **Use Case** | Fixed shapes or compile-time unknown | Runtime-varying shapes |

InferMeta handles the simpler case where shapes are either known or completely unknown. Symbolic shape inference builds on InferMeta by tracking relationships between dimensions symbolically.

Sources: [paddle/phi/infermeta/unary.cc:256-367]()

### InferMeta and Kernel Execution

```mermaid
graph LR
    subgraph "Pre-Execution"
        IM["InferMeta<br/>Compute metadata"]
        Alloc["Allocate Tensors<br/>Based on metadata"]
    end
    
    subgraph "Execution"
        Kernel["Kernel Function<br/>phi::kernels::*"]
        Compute["Compute<br/>Fill tensor data"]
    end
    
    IM --> Alloc
    Alloc --> Kernel
    Kernel --> Compute
    
    IM -.provides.-> Kernel
```

**Diagram: InferMeta provides metadata for kernel execution**

**Key points:**
- InferMeta runs **before** kernel selection
- Kernel selection uses inferred dtype/layout to choose implementation
- Output tensors are allocated using inferred shapes before kernel runs
- Kernels assume output tensors are pre-allocated

Sources: [paddle/fluid/pir/dialect/operator/utils/utils.cc:1-100]()

---

## Advanced InferMeta Features

### Optional Inputs and Outputs

InferMeta functions handle optional tensors:

```cpp
void BiasAddInferMeta(const MetaTensor& x, const MetaTensor& bias,
                      MetaTensor* out) {
  out->set_dims(x.dims());
  
  if (bias) {  // Bias is optional
    PADDLE_ENFORCE_EQ(bias.dims()[0], x.dims()[1],
                      "Bias size must match channels");
  }
  
  out->set_dtype(x.dtype());
}
```

YAML marks optional inputs:
```yaml
- op : bias_add
  args : (Tensor x, Tensor bias)
  output : Tensor(out)
  optional : bias  # Bias can be nullptr
  infer_meta :
    func : BiasAddInferMeta
```

Sources: [paddle/phi/ops/yaml/backward.yaml:296-304]()

### Multiple Outputs

InferMeta functions can set metadata for multiple outputs:

```cpp
void BatchNormInferMeta(const MetaTensor& x,
                        const MetaTensor& scale,
                        const MetaTensor& bias,
                        const MetaTensor& mean,
                        const MetaTensor& variance,
                        float momentum,
                        float epsilon,
                        const std::string& data_layout,
                        bool is_test,
                        bool use_global_stats,
                        bool trainable_statistics,
                        bool fuse_with_relu,
                        MetaTensor* y,           // Output 1
                        MetaTensor* mean_out,    // Output 2
                        MetaTensor* variance_out,// Output 3
                        MetaTensor* saved_mean,  // Output 4
                        MetaTensor* saved_variance, // Output 5
                        MetaTensor* reserve_space) { // Output 6
  auto x_dims = x.dims();
  y->set_dims(x_dims);
  mean_out->set_dims(mean.dims());
  variance_out->set_dims(variance.dims());
  // ... set other outputs
}
```

Sources: [paddle/phi/infermeta/multiary.cc:1-100]()

### Vector Inputs

For operators with variable numbers of inputs:

```cpp
void ConcatInferMeta(const std::vector<const MetaTensor*>& x,
                     const Scalar& axis_scalar,
                     MetaTensor* out) {
  int axis = axis_scalar.to<int>();
  
  std::vector<DDim> input_dims;
  for (auto* tensor : x) {
    input_dims.push_back(tensor->dims());
  }
  
  DDim out_dims = ComputeConcatShape(input_dims, axis);
  out->set_dims(out_dims);
}
```

Sources: [paddle/phi/infermeta/multiary.cc:38-46]()

---

## Implementation Examples

### Example 1: MatmulInferMeta

```cpp
void MatmulInferMeta(const MetaTensor& x,
                     const MetaTensor& y,
                     bool trans_x,
                     bool trans_y,
                     MetaTensor* out) {
  std::vector<int64_t> x_dims = common::vectorize(x.dims());
  std::vector<int64_t> y_dims = common::vectorize(y.dims());
  
  // Get actual matrix dimensions after transpose
  auto x_mat_dims = trans_x ? std::vector{x_dims[1], x_dims[0]} 
                             : std::vector{x_dims[0], x_dims[1]};
  auto y_mat_dims = trans_y ? std::vector{y_dims[1], y_dims[0]} 
                             : std::vector{y_dims[0], y_dims[1]};
  
  // Validate compatible dimensions
  PADDLE_ENFORCE_EQ(x_mat_dims[1], y_mat_dims[0],
                    "Matrix multiply requires matching inner dimensions");
  
  // Output is [M, N] where inputs are [M, K] and [K, N]
  std::vector<int64_t> out_dims{x_mat_dims[0], y_mat_dims[1]};
  out->set_dims(common::make_ddim(out_dims));
  out->set_dtype(x.dtype());
  out->set_layout(x.layout());
}
```

Sources: [paddle/phi/infermeta/binary.cc:2500-2650]()

### Example 2: ReduceSumInferMeta

```cpp
void ReduceInferMeta(const MetaTensor& x,
                     const IntArray& axis,
                     bool keepdim,
                     MetaTensor* out) {
  auto x_dims = x.dims();
  auto axis_vec = axis.GetData();
  
  std::vector<int64_t> out_dims;
  for (int i = 0; i < x_dims.size(); i++) {
    bool is_reduced = std::find(axis_vec.begin(), axis_vec.end(), i) 
                      != axis_vec.end();
    
    if (!is_reduced) {
      out_dims.push_back(x_dims[i]);
    } else if (keepdim) {
      out_dims.push_back(1);
    }
  }
  
  if (out_dims.empty()) {
    out_dims.push_back(1);  // Scalar output
  }
  
  out->set_dims(common::make_ddim(out_dims));
  out->set_dtype(x.dtype());
}
```

Sources: [paddle/phi/infermeta/unary.cc:3300-3400]()

---

## Summary

The InferMeta system provides **static type and shape inference** at graph construction time:

- **Functions** in `paddle/phi/infermeta/*.cc` compute output metadata from inputs
- **MetaTensor** abstraction provides shape/dtype without actual data
- **MetaConfig** controls compile-time vs runtime behavior
- **YAML integration** connects InferMeta functions to operator definitions
- **Organized by arity** (unary, binary, ternary, multiary, backward)
- **Complements** symbolic shape inference for dynamic shapes
- **Enables** kernel selection and tensor allocation before execution

InferMeta ensures type safety and enables optimizations by determining tensor properties before any computation occurs.

Sources: [paddle/phi/infermeta/unary.cc](), [paddle/phi/infermeta/binary.cc](), [paddle/phi/infermeta/multiary.cc](), [paddle/phi/ops/yaml/backward.yaml](), [paddle/fluid/pir/dialect/op_generator/ops_api_gen.py]()

---

