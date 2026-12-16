<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page SPMD Rules for Distributed Operations · fetched 2026-11-17 -->

# SPMD Rules for Distributed Operations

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

This document describes the SPMD (Single Program Multiple Data) rule system in PaddlePaddle, which defines how operators are partitioned and executed across multiple devices in distributed training. SPMD rules automatically infer distributed tensor attributes, enabling operations to be sharded across devices without manual intervention.

For information about the broader distributed training architecture, see [Distributed Training](#5). For details on how operations are executed after SPMD rules are applied, see [Auto-Parallel Engine](#5.1).

## System Overview

The SPMD rule system provides a declarative way to specify how an operation's inputs and outputs should be distributed across devices. Each rule takes input tensor distribution attributes and infers the output distribution attributes (forward inference), and can also infer input requirements from output constraints (reverse inference).

```mermaid
graph TB
    OpDef["Operator Definition<br/>(ops.yaml)"]
    SpmdRule["SPMD Rule Function<br/>(e.g., MatmulInferSpmd)"]
    DistAttr["TensorDistAttr<br/>dims_mapping, process_mesh, partial_status"]
    
    OpDef -->|"spmd_rule field"| SpmdRule
    
    subgraph "Forward Inference"
        InputDist["Input DistMetaTensor<br/>with TensorDistAttr"]
        InferCtx["InferSpmdContext<br/>inputs + attributes"]
        OutputDist["Output TensorDistAttr<br/>inferred distribution"]
        
        InputDist --> InferCtx
        InferCtx --> SpmdRule
        SpmdRule --> OutputDist
    end
    
    subgraph "Reverse Inference"
        OutputConstraint["Output Distribution<br/>Constraint"]
        InferReverse["InferSpmdReverse"]
        InputRequirement["Input Distribution<br/>Requirements"]
        
        OutputConstraint --> InferReverse
        InferReverse --> InputRequirement
    end
    
    DistAttr -.describes.-> InputDist
    DistAttr -.describes.-> OutputDist
```

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.h:1-85](), [paddle/phi/infermeta/spmd_rules/rules.cc:17-32]()

## Core Data Structures

### TensorDistAttr

The `TensorDistAttr` class encapsulates how a tensor is distributed across devices:

| Field | Type | Description |
|-------|------|-------------|
| `process_mesh` | `ProcessMesh` | Defines device topology (shape and device IDs) |
| `dims_mapping` | `std::vector<int64_t>` | Maps each tensor dimension to a mesh dimension (-1 = not sharded) |
| `partial_status` | `std::vector<ReduceType>` | Which mesh dimensions require reduction operations |
| `dynamic_dims` | `std::vector<bool>` | Whether dimensions are dynamic |

**Example dims_mapping interpretation:**
- `[1, -1]` for a 2D tensor on a 2D mesh means: first tensor dimension sharded along mesh dimension 1, second tensor dimension replicated
- `[-1, 0]` means: first dimension replicated, second dimension sharded along mesh dimension 0

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:32-40](), [paddle/fluid/pir/dialect/distributed/ir/dist_attribute.h]()

### ProcessMesh

Defines the logical topology of devices:

```mermaid
graph LR
    PM["ProcessMesh"]
    
    PM --> Shape["mesh_shape<br/>[2, 4] = 2x4 grid"]
    PM --> IDs["process_ids<br/>[0,1,2,3,4,5,6,7]"]
    PM --> Names["dim_names<br/>['x', 'y']"]
    
    Shape -.example.-> Grid["Device Grid:<br/>0 1 2 3<br/>4 5 6 7"]
```

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:27-30]()

### DistMetaTensor

Extends `MetaTensor` with distributed information:

```mermaid
graph TB
    DMT["DistMetaTensor"]
    DMT --> DDim["DDim<br/>logical shape"]
    DMT --> TDA["TensorDistAttr<br/>distribution info"]
    
    TDA --> DM["dims_mapping"]
    TDA --> PM["process_mesh"]
    TDA --> PS["partial_status"]
```

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:45-46]()

## SPMD Rule Interface

### InferSpmdContext

The context object passed to SPMD rules contains:

```mermaid
graph LR
    ISC["InferSpmdContext"]
    
    ISC --> Inputs["inputs<br/>std::vector<DistMetaTensor>"]
    ISC --> Attrs["attributes<br/>operation-specific"]
    
    Inputs -.example.-> Example["matmul context:<br/>inputs: [x, y]<br/>attrs: [trans_x, trans_y]"]
```

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:52-53](), [paddle/phi/core/distributed/auto_parallel/inferspmd_utils.h]()

### Forward Inference Signature

```cpp
SpmdInfo InferForward(const InferSpmdContext& ctx)
```

Returns:
- `SpmdInfo.first`: `std::vector<TensorDistAttr>` - inferred input distributions
- `SpmdInfo.second`: `std::vector<TensorDistAttr>` - inferred output distributions

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:37-54]()

### Reverse Inference Signature

```cpp
SpmdInfo InferReverse(const InferSpmdContext& ctx)
```

Given output distribution requirements, infers what input distributions are needed.

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:37-42]()

## Rule Registration System

### Registration Macro

SPMD rules are registered using the `PD_REGISTER_SPMD_RULE` macro:

```mermaid
graph TB
    Macro["PD_REGISTER_SPMD_RULE<br/>(op_name, forward_fn, reverse_fn)"]
    
    Macro --> Factory["SpmdRuleFactory<br/>singleton registry"]
    
    Factory --> Lookup["GetSpmdRule(name)<br/>returns SpmdRule object"]
    
    Lookup --> Forward["InferForward method"]
    Lookup --> Reverse["InferReverse method"]
    
    Example["Example Registration:<br/>PD_REGISTER_SPMD_RULE(matmul,<br/>  MatmulInferSpmd,<br/>  MatmulInferSpmdReverse)"]
    
    Example -.creates.-> Macro
```

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:37-335]()

### Major Registered Rules

| Rule Name | Forward Function | Reverse Function |
|-----------|------------------|------------------|
| `matmul` | `MatmulInferSpmd` | `MatmulInferSpmdReverse` |
| `elementwise_unary` | `ElementwiseUnaryInferSpmd` | `ElementwiseUnaryInferSpmdReverse` |
| `elementwise_binary` | `ElementwiseBinaryInferSpmd` | `ElementwiseBinaryInferSpmdReverse` |
| `softmax` | `SoftmaxInferSpmd` | `SoftmaxInferSpmdReverse` |
| `layer_norm` | `LayerNormInferSpmd` | `LayerNormInferSpmdReverse` |
| `embedding` | `EmbeddingInferSpmd` | `EmbeddingInferSpmdReverse` |
| `reduction` | `ReductionInferSpmd` | `ReductionInferSpmdReverse` |

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:37-335](), [paddle/phi/infermeta/spmd_rules/rules.h:1-85]()

## Integration with Operator Definitions

### YAML Configuration

Operators specify their SPMD rule in the `infer_meta` section of YAML definitions:

```yaml
- op : matmul
  args : (Tensor x, Tensor y, bool transpose_x, bool transpose_y)
  output : Tensor
  infer_meta :
    func : MatmulInferMeta
    spmd_rule : MatmulInferSpmd
  kernel :
    func : matmul
```

The `spmd_rule` field links to the registered SPMD function name.

**Sources:** [paddle/phi/ops/yaml/inconsistent/static_ops.yaml:470-481]()

### InferMeta Integration

The `spmd_rule` parameter in InferMeta functions:

```mermaid
graph TB
    OpYAML["ops.yaml<br/>defines spmd_rule"]
    
    InferMeta["InferMeta Function<br/>(e.g., MatmulInferMeta)"]
    
    SpmdCall["SPMD Rule Invocation<br/>in distributed mode"]
    
    DistAttrInfer["Infer distributed attributes<br/>for inputs and outputs"]
    
    OpYAML --> InferMeta
    InferMeta -.when distributed.-> SpmdCall
    SpmdCall --> DistAttrInfer
    
    Examples["Examples with spmd_rule:<br/>- ElementwiseInferMeta + ElementwiseBinaryInferSpmd<br/>- MatmulInferMeta + MatmulInferSpmd<br/>- SoftmaxInferMeta + SoftmaxInferSpmd"]
```

**Sources:** [paddle/phi/ops/yaml/backward.yaml:10-30](), [paddle/phi/ops/yaml/inconsistent/static_ops.yaml:6-18]()

## Common SPMD Rule Categories

### Elementwise Unary Rules

For operations that process each element independently (e.g., `abs`, `relu`, `exp`):

**Rule:** Output distribution matches input distribution exactly.

```
Input:  [batch, features] with dims_mapping [0, 1]
Output: [batch, features] with dims_mapping [0, 1]
```

**Registered operators:**
- `abs`, `acos`, `acosh`, `asin`, `asinh`, `atan`, `atanh`
- `ceil`, `cos`, `cosh`, `erf`, `exp`, `floor`
- `hardswish`, `log`, `relu`, `sigmoid`, `sin`, `tanh`

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:88-265]()

### Elementwise Binary Rules

For operations between two tensors with broadcasting (e.g., `add`, `multiply`, `subtract`):

**Rule:** Align dimensions through broadcasting, then apply compatible sharding.

```
Input X: [batch, 1, features] dims_mapping [0, -1, 1]
Input Y: [1, seq, features]   dims_mapping [-1, -1, 1]
Output:  [batch, seq, features] dims_mapping [0, -1, 1]
```

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:51-54](), [paddle/phi/infermeta/spmd_rules/elementwise.h]()

### Reduction Rules

For operations that reduce dimensions (e.g., `sum`, `mean`, `max`):

**Rule:** Reduced dimensions become replicated; reduction along sharded dimension requires collective communication (partial).

```
Input:  [batch, seq, hidden] dims_mapping [0, 1, -1]
Reduce along axis=1
Output: [batch, hidden] dims_mapping [0, -1], partial on mesh dim 1
```

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.cc:268-285]()

### Matmul Rules

Matrix multiplication with special handling for batch dimensions and contracting dimensions:

```mermaid
graph TB
    MatmulRule["Matmul SPMD Rule"]
    
    MatmulRule --> BatchDims["Batch Dimensions<br/>Must match between inputs"]
    MatmulRule --> ContractDim["Contracting Dimension<br/>If sharded, requires reduction"]
    MatmulRule --> OuterDims["Outer Dimensions<br/>Can be independently sharded"]
    
    Example1["Example 1: No Communication<br/>X: [M, K] dims_mapping [0, -1]<br/>Y: [K, N] dims_mapping [-1, 1]<br/>Out: [M, N] dims_mapping [0, 1]"]
    
    Example2["Example 2: Requires Reduction<br/>X: [M, K] dims_mapping [0, 1]<br/>Y: [K, N] dims_mapping [1, -1]<br/>Out: [M, N] dims_mapping [0, -1] partial on 1"]
```

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:22-162](), [paddle/phi/infermeta/spmd_rules/matmul.h]()

## Detailed Example: Matmul SPMD Rule

### Test Case 1: Simple Column Sharding

```cpp
// Input configuration
x_shape = [64, 32]     // M=64, K=32
y_shape = [32, 48]     // K=32, N=48
process_mesh = [2, 4]  // 2x4 device grid

// Input distributions
x: dims_mapping [1, -1]  // M sharded on mesh dim 1, K replicated
y: dims_mapping [-1, -1] // Both dims replicated

// Inferred output
out: dims_mapping [1, -1]  // M sharded on mesh dim 1, N replicated
partial_status: []          // No reduction needed
```

**Reasoning:** The contracting dimension K is replicated on both inputs, so no communication is needed. The M dimension sharding on x propagates to output.

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:51-62]()

### Test Case 2: Contracting Dimension Sharded

```cpp
// Input configuration
x: dims_mapping [1, 0]  // M on mesh dim 1, K on mesh dim 0
y: dims_mapping [-1, -1]

// SPMD rule adjusts y to align K dimension
y_adjusted: dims_mapping [0, -1]  // K now on mesh dim 0

// Output
out: dims_mapping [1, -1]
partial_status: [0]  // Reduction needed on mesh dim 0
```

**Reasoning:** When K is sharded, each device only has a partial result. An AllReduce across mesh dimension 0 is required.

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:77-90]()

### Test Case 3: Batch Dimensions

```cpp
// Input configuration
x_shape = [512, 48, 64, 32]  // [batch1, batch2, M, K]
y_shape = [32, 48]            // [K, N]

// Input distributions
x: dims_mapping [0, 1, -1, -1]  // Batch dims sharded
y: dims_mapping [-1, -1]

// Output
out: dims_mapping [0, 1, -1, -1]  // Batch sharding preserved
```

**Reasoning:** Batch dimensions are treated as independent, parallel operations. Their sharding propagates directly to output.

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:107-121]()

## InferMeta Functions with SPMD Rules

### Linking InferMeta to SPMD Rules

```mermaid
graph TB
    OpCode["Operation Execution"]
    
    OpCode --> CheckMode{"Distributed<br/>Mode?"}
    
    CheckMode -->|Yes| InferSpmd["Call SPMD Rule<br/>InferForward(ctx)"]
    CheckMode -->|No| InferMeta["Call Standard<br/>InferMeta"]
    
    InferSpmd --> DistAttr["Set TensorDistAttr<br/>on outputs"]
    InferMeta --> ShapeType["Set shape/dtype<br/>on outputs"]
    
    DistAttr --> Proceed["Proceed to<br/>kernel execution"]
    ShapeType --> Proceed
    
    Example["Example from ops.yaml:<br/>infer_meta:<br/>  func: MatmulInferMeta<br/>  spmd_rule: MatmulInferSpmd"]
```

### Common InferMeta + SPMD Pairings

| InferMeta Function | SPMD Rule | Operator Examples |
|--------------------|-----------|-------------------|
| `UnchangedInferMeta` | `ElementwiseUnaryInferSpmd` | `abs`, `relu`, `exp` |
| `ElementwiseInferMeta` | `ElementwiseBinaryInferSpmd` | `add`, `multiply`, `divide` |
| `MatmulInferMeta` | `MatmulInferSpmd` | `matmul`, `bmm` |
| `SoftmaxInferMeta` | `SoftmaxInferSpmd` | `softmax`, `log_softmax` |
| `LayerNormInferMeta` | `LayerNormInferSpmd` | `layer_norm` |
| `ReduceInferMeta` | `ReductionInferSpmd` | `sum`, `mean`, `max` |

**Sources:** [paddle/phi/ops/yaml/backward.yaml:18-638](), [paddle/phi/infermeta/unary.cc:1-6000]()

## Backward Pass SPMD Rules

### Gradient SPMD Rule Pattern

Backward operations have corresponding SPMD rules suffixed with `Grad`:

```mermaid
graph LR
    Forward["Forward Op<br/>MatmulInferSpmd"]
    Backward["Backward Op<br/>MatmulGradInferSpmd"]
    
    Forward -.derives.-> Backward
    
    GradRule["Gradient SPMD Rule:<br/>- Input: output_grad dist attr<br/>- Input: saved forward inputs<br/>- Output: input_grads dist attr"]
```

**Example from YAML:**
```yaml
- backward_op : abs_grad
  forward : abs (Tensor x) -> Tensor(out)
  args : (Tensor x, Tensor out_grad)
  output : Tensor(x_grad)
  infer_meta :
    func : UnchangedInferMeta
    param : [x]
    spmd_rule : ElementwiseUnaryGradInferSpmd
```

**Sources:** [paddle/phi/ops/yaml/backward.yaml:18-30](), [paddle/phi/infermeta/spmd_rules/rules.cc:46-49]()

## Testing Infrastructure

### Unit Test Structure

```mermaid
graph TB
    TestFile["spmd_rule_test.cc"]
    
    TestFile --> Setup["Test Setup:<br/>- Create ProcessMesh<br/>- Create DistMetaTensor<br/>- Set dims_mapping"]
    
    Setup --> Execute["Execute:<br/>rule.InferForward(ctx)"]
    
    Execute --> Verify["Verify:<br/>- check_dim_mapping()<br/>- is_partial()<br/>- check_partial_dims()"]
    
    Helpers["Test Utilities:<br/>- check_dim_mapping(attr, expected)<br/>- is_partial(attr)<br/>- check_partial_dims(attr, dims)"]
```

**Test utility functions:**

| Function | Purpose |
|----------|---------|
| `check_dim_mapping(dist_attr, expected)` | Verifies dims_mapping matches expected vector |
| `is_partial(dist_attr)` | Checks if any partial status is set |
| `check_partial_dims(dist_attr, dims)` | Verifies which mesh dimensions require reduction |

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:1-300]()

### Example Test Case

```cpp
TEST(MatmulSPMDRule, Ctor) {
  // Setup mesh and tensors
  std::vector<int64_t> mesh_shape = {2, 4};
  ProcessMesh process_mesh(mesh_shape, process_ids, dim_names);
  
  x_dist_attr.set_dims_mapping({1, -1});
  y_dist_attr.set_dims_mapping({-1, -1});
  
  // Get rule and execute
  auto matmul_spmd_rule = 
      SpmdRuleFactory::Instance().GetSpmdRule("matmul");
  auto inferred_dist_attrs = matmul_spmd_rule.InferForward(ctx);
  
  // Verify
  check_dim_mapping(inferred_dist_attrs.first[0], {1, -1});
  check_dim_mapping(inferred_dist_attrs.second[0], {1, -1});
  EXPECT_EQ(is_partial(inferred_dist_attrs.second[0]), false);
}
```

**Sources:** [test/cpp/auto_parallel/spmd_rule_test.cc:22-62]()

## Rule Implementation Guidelines

### Implementing a New SPMD Rule

```mermaid
graph TB
    Define["1. Define Rule Function<br/>SpmdInfo MyOpInferSpmd(InferSpmdContext)"]
    
    Extract["2. Extract Inputs<br/>Get DistMetaTensor from context"]
    
    Analyze["3. Analyze Sharding<br/>- Check input dims_mapping<br/>- Determine output sharding<br/>- Identify partial dimensions"]
    
    Construct["4. Construct Output<br/>Create TensorDistAttr for outputs"]
    
    Register["5. Register Rule<br/>PD_REGISTER_SPMD_RULE(name, forward, reverse)"]
    
    Test["6. Add Tests<br/>test/cpp/auto_parallel/spmd_rule_test.cc"]
    
    Define --> Extract --> Analyze --> Construct --> Register --> Test
```

**Key considerations:**

1. **Dimension alignment**: Ensure compatible sharding between inputs (handle broadcasting)
2. **Partial status**: Mark outputs that need reduction operations
3. **Process mesh compatibility**: Verify all tensors use same mesh
4. **Dynamic shapes**: Handle -1 in dimensions appropriately

**Sources:** [paddle/phi/infermeta/spmd_rules/matmul.cc](), [paddle/phi/infermeta/spmd_rules/elementwise.cc]()

## Summary Table: SPMD Rule Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `TensorDistAttr` | `paddle/fluid/pir/dialect/distributed/ir/dist_attribute.h` | Describes how tensor is distributed |
| `ProcessMesh` | `paddle/phi/core/distributed/auto_parallel/process_mesh.h` | Defines device topology |
| `DistMetaTensor` | `paddle/phi/core/distributed/auto_parallel/dist_meta_tensor.h` | Tensor metadata with distribution |
| `InferSpmdContext` | `paddle/phi/core/distributed/auto_parallel/inferspmd_utils.h` | Context for SPMD inference |
| `SpmdRuleFactory` | `paddle/phi/core/distributed/auto_parallel/inferspmd_utils.h` | Registry for SPMD rules |
| `PD_REGISTER_SPMD_RULE` | `paddle/phi/infermeta/spmd_rules/rules.cc` | Macro for registration |
| Rule implementations | `paddle/phi/infermeta/spmd_rules/*.cc` | Individual operator rules |
| Tests | `test/cpp/auto_parallel/spmd_rule_test.cc` | Unit tests for rules |

**Sources:** [paddle/phi/infermeta/spmd_rules/rules.h:1-85](), [paddle/phi/infermeta/spmd_rules/rules.cc:1-335]()

---

