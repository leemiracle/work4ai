<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page Shape Operation Fusion · fetched 2026-11-19 -->

# Shape Operation Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.h](paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.h)
- [paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_util.cc](paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_util.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_dynamic_to_static_dim_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_dynamic_to_static_dim_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_static_dim_to_dynamic_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_static_dim_to_dynamic_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.h](paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.h)
- [paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.cc](paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.h](paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.h)
- [paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc)
- [paddle/common/flags.cc](paddle/common/flags.cc)
- [paddle/common/union_find_set.h](paddle/common/union_find_set.h)
- [paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.cc](paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.cc)
- [paddle/pir/include/dialect/shape/utils/constraints_manager.h](paddle/pir/include/dialect/shape/utils/constraints_manager.h)
- [paddle/pir/include/dialect/shape/utils/dim_expr.h](paddle/pir/include/dialect/shape/utils/dim_expr.h)
- [paddle/pir/include/dialect/shape/utils/dim_expr_builder.h](paddle/pir/include/dialect/shape/utils/dim_expr_builder.h)
- [paddle/pir/include/dialect/shape/utils/dim_expr_util.h](paddle/pir/include/dialect/shape/utils/dim_expr_util.h)
- [paddle/pir/include/dialect/shape/utils/shape_analysis.h](paddle/pir/include/dialect/shape/utils/shape_analysis.h)
- [paddle/pir/include/dialect/shape/utils/shape_or_data_expr.h](paddle/pir/include/dialect/shape/utils/shape_or_data_expr.h)
- [paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc](paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc)
- [paddle/pir/src/dialect/shape/utils/constraints_manager.cc](paddle/pir/src/dialect/shape/utils/constraints_manager.cc)
- [paddle/pir/src/dialect/shape/utils/dim_expr.cc](paddle/pir/src/dialect/shape/utils/dim_expr.cc)
- [paddle/pir/src/dialect/shape/utils/dim_expr_builder.cc](paddle/pir/src/dialect/shape/utils/dim_expr_builder.cc)
- [paddle/pir/src/dialect/shape/utils/dim_expr_util.cc](paddle/pir/src/dialect/shape/utils/dim_expr_util.cc)
- [paddle/pir/src/dialect/shape/utils/shape_analysis.cc](paddle/pir/src/dialect/shape/utils/shape_analysis.cc)
- [paddle/pir/src/dialect/shape/utils/shape_or_data_expr.cc](paddle/pir/src/dialect/shape/utils/shape_or_data_expr.cc)
- [test/cpp/pir/shape_dialect/CMakeLists.txt](test/cpp/pir/shape_dialect/CMakeLists.txt)
- [test/cpp/pir/shape_dialect/constraints_manager_test.cc](test/cpp/pir/shape_dialect/constraints_manager_test.cc)
- [test/cpp/pir/shape_dialect/dim_expr_util_test.cc](test/cpp/pir/shape_dialect/dim_expr_util_test.cc)
- [test/cpp/pir/shape_dialect/simplify_dim_expr_test.cc](test/cpp/pir/shape_dialect/simplify_dim_expr_test.cc)
- [test/cpp/pir/shape_dialect/symbol_dim_expr_test.cc](test/cpp/pir/shape_dialect/symbol_dim_expr_test.cc)
- [test/ir/pir/cinn/sub_graphs/test_sub_graph_19.py](test/ir/pir/cinn/sub_graphs/test_sub_graph_19.py)
- [test/ir/pir/cinn/symbolic/test_check_infer_symbolic.py](test/ir/pir/cinn/symbolic/test_check_infer_symbolic.py)
- [test/ir/pir/cinn/symbolic/test_cinn_reduce_symbolic_demo.py](test/ir/pir/cinn/symbolic/test_cinn_reduce_symbolic_demo.py)
- [test/ir/pir/cinn/symbolic/test_cinn_sub_graph_symbolic.py](test/ir/pir/cinn/symbolic/test_cinn_sub_graph_symbolic.py)
- [test/ir/pir/cinn/symbolic/test_dyshape_rms_norm.py](test/ir/pir/cinn/symbolic/test_dyshape_rms_norm.py)
- [test/ir/pir/cinn/symbolic/test_sub_graph_for_backend.py](test/ir/pir/cinn/symbolic/test_sub_graph_for_backend.py)
- [test/ir/pir/cinn/symbolic/test_sub_graph_for_frontend.py](test/ir/pir/cinn/symbolic/test_sub_graph_for_frontend.py)

</details>



## Purpose and Scope

This document describes the Shape Operation Fusion system in PaddlePaddle's CINN compiler, which optimizes dynamic shape computation by fusing multiple shape-related operations into a single `cinn_op.generate_shape` operation. This optimization is a critical component of CINN's dynamic shape handling pipeline.

For information about the overall CINN compilation pipeline, see [CINN Pass Pipeline](#6.4.1). For details on how `generate_shape` operations are subsequently lowered back to concrete shape operations, see [Split Generate Shape Into Shape Ops Pass](#6.4).

## Overview and Context

In dynamic shape scenarios, PaddlePaddle programs contain numerous shape computation operations (`pd_op.shape`, `pd_op.slice`, `pd_op.add`, etc.) that compute tensor dimensions at runtime. Without optimization, these operations execute individually, creating overhead and making subsequent optimization difficult. The Shape Operation Fusion pass addresses this by:

1. Identifying clusters of shape-related operations
2. Analyzing their symbolic dimension expressions
3. Fusing them into a single `GenerateShapeOp` with encoded dimension expressions
4. Maintaining symbol bindings between input tensor dimensions and output shape values

This fusion enables CINN to perform more aggressive optimizations and generate efficient shape computation kernels.

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:1-43](), [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:170-181]()

## Problem Statement

Consider a typical dynamic shape computation subgraph:

```mermaid
graph TB
    Input["Input Tensor<br/>(shape: [S0, S1, S2])"]
    Shape["pd_op.shape<br/>(get shape)"]
    Slice0["pd_op.slice<br/>(extract dim 0)"]
    Slice1["pd_op.slice<br/>(extract dim 1)"]
    Mul["pd_op.multiply<br/>(S0 * S1)"]
    Full["pd_op.full_int_array<br/>(constant 2)"]
    Div["pd_op.divide<br/>((S0 * S1) / 2)"]
    Output["Output Shape Tensor"]
    
    Input --> Shape
    Shape --> Slice0
    Shape --> Slice1
    Slice0 --> Mul
    Slice1 --> Mul
    Mul --> Div
    Full --> Div
    Div --> Output
```

Each operation executes separately, leading to:
- **Performance overhead**: Multiple kernel launches for simple arithmetic
- **Optimization barriers**: Difficult to optimize across operation boundaries
- **Complex analysis**: Hard to understand overall shape computation intent

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:44-193]()

## Solution: Fused Generate Shape Operation

The pass fuses these operations into a single `cinn_op.generate_shape` operation that encodes the entire computation symbolically:

```mermaid
graph TB
    Input["Input Tensor<br/>(shape: [S0, S1, S2])"]
    GenShape["cinn_op.generate_shape<br/>inputs: [Input]<br/>output_dim_exprs: [Div(Mul(S0, S1), 2)]<br/>symbol_bindings: {S0→Input.shape[0], S1→Input.shape[1]}"]
    Output["Output Shape Tensor<br/>(value: [(S0*S1)/2])"]
    
    Input --> GenShape
    GenShape --> Output
```

**Benefits**:
- **Single kernel**: All shape arithmetic happens in one optimized kernel
- **Symbolic representation**: Dimension expressions enable further optimization
- **Simplified graph**: Cleaner IR for downstream passes

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:162-192]()

## Pass Workflow

### High-Level Flow

```mermaid
graph TD
    Start["Pass Entry:<br/>FuseShapeOpsIntoGenerateShapeOpPass"]
    Collect["Collect Candidate<br/>Shape Operations"]
    Analyze["Find Source Tensors<br/>for Each Shape Op"]
    Check{"Can Fuse?"}
    BuildAttr["Build GenerateShapeOp<br/>Attributes"]
    Create["Create GenerateShapeOp"]
    Replace["Replace Original Ops"]
    End["Pass Complete"]
    
    Start --> Collect
    Collect --> Analyze
    Analyze --> Check
    Check -->|"Yes"| BuildAttr
    Check -->|"No"| End
    BuildAttr --> Create
    Create --> Replace
    Replace --> End
    
    subgraph "Attribute Building"
        BuildAttr --> AnalyzeSymbols["Analyze Symbolic<br/>Dim Exprs"]
        AnalyzeSymbols --> CreateBindings["Create Symbol<br/>Bindings"]
        CreateBindings --> MinimalInputs["Determine Minimal<br/>Input Set"]
    end
```

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:313-428]()

### Key Functions and Classes

The pass is implemented through several key components:

**`FuseShapeOpsIntoGenerateShapeOpPattern`**: Main pattern rewriter that identifies shape operations and attempts fusion.
- Located in [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:419-523]()

**`FindSourceDenseTensorOfDimTensor`**: Traces back from a shape operation output to find the original dense tensors whose dimensions are being computed.
- Located in [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:91-161]()

**`MakeGenerateShapeOpAttribute`**: Constructs the attributes for the `GenerateShapeOp`, including dimension expressions and symbol bindings.
- Located in [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:163-192]()

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:1-43]()

## Source Tensor Discovery

The pass must identify which input tensors' dimensions are used in the shape computation. This is non-trivial because shape values may flow through multiple operations.

### Algorithm

```mermaid
graph TD
    Start["Input: Shape Value"]
    CheckRoot{"Is Root<br/>Value?"}
    IsRoot["Add to Sources"]
    BFS["BFS Traversal<br/>of Def-Use Chain"]
    CheckMayContain{"May Contain<br/>Dim Data?"}
    Continue["Continue Traversal"]
    AddSource["Add as Source"]
    End["Return Source List"]
    
    Start --> CheckRoot
    CheckRoot -->|"Yes (e.g., slice output)"| IsRoot
    CheckRoot -->|"No"| BFS
    IsRoot --> End
    BFS --> CheckMayContain
    CheckMayContain -->|"Yes"| Continue
    CheckMayContain -->|"No"| AddSource
    Continue --> BFS
    AddSource --> End
```

**Root Value Determination** ([paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:49-89]()):
- A value is considered a "root" if it's the output of a `pd_op.slice` operation
- Special handling for slices with integer starts/ends vs. dynamic starts/ends
- Root values don't need further traversal as they directly represent dimension extractions

**Traversal Strategy** ([paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:91-161]()):
- Uses BFS to traverse backwards through the def-use chain
- `MayContainDimData` predicate filters operations that may contain dimension information
- Stops at operations whose outputs are not dimension tensors
- Collects leaf operations whose inputs are the source dense tensors

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:49-161]()

## Generate Shape Op Construction

### Attributes Structure

A `GenerateShapeOp` is defined by three key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `output_dim_expr_attrs` | `vector<Attribute>` | Symbolic expressions for each output dimension |
| `symbol_bindings` | `SymbolBindings` | Maps symbolic names (e.g., "S0") to input tensor dimension indices |
| `minimal_inputs` | `vector<Value>` | Minimal set of input tensors needed for shape computation |

Sources: [paddle/cinn/hlir/dialect/operator/ir/generate_shape_util.h:1-50]()

### Construction Process

```mermaid
graph TD
    Start["MakeGenerateShapeOpAttribute"]
    ExtractExprs["Extract DimExprs from<br/>ShapeOrDataDimExprs"]
    IdentifySym["Identify Symbols<br/>in DimExprs"]
    CreateLocal["Create Local<br/>Symbol Context"]
    MapSymbols["Map Symbols to<br/>Input Dimensions"]
    BuildBindings["Build SymbolBindings<br/>Data Structure"]
    MinInputs["Determine Minimal<br/>Input Set"]
    CreateAttrs["Create Attribute<br/>Objects"]
    Return["Return Success"]
    
    Start --> ExtractExprs
    ExtractExprs --> IdentifySym
    IdentifySym --> CreateLocal
    CreateLocal --> MapSymbols
    MapSymbols --> BuildBindings
    BuildBindings --> MinInputs
    MinInputs --> CreateAttrs
    CreateAttrs --> Return
```

**Symbol Binding Creation**:
The pass maps each symbolic dimension (e.g., `S0`, `S1`) to concrete tensor dimensions:

```
SymbolBindings = {
  "S0" -> {input_tensor_0, dim_index: 0},
  "S1" -> {input_tensor_0, dim_index: 1},
  "S2" -> {input_tensor_1, dim_index: 0}
}
```

This enables the runtime to extract actual dimension values from input tensors and substitute them into the symbolic expressions.

Sources: [paddle/cinn/hlir/dialect/operator/ir/generate_shape_util.cc:1-200](), [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:163-192]()

## Local Shape Analysis

For complex shape expressions involving multiple operations, the pass creates a localized shape analysis context to simplify dimension expressions.

### Local vs. Global Analysis

```mermaid
graph LR
    subgraph "Global Context"
        G1["S0 = Input.shape[0]"]
        G2["S1 = Input.shape[1]"]
        G3["Complex: Broadcast(Add(S0, -1), S1)"]
    end
    
    subgraph "Local Context (Simplified)"
        L1["SS0 (mapped to S0)"]
        L2["SS1 (mapped to S1)"]
        L3["Simplified: Broadcast(SS0, SS1)"]
    end
    
    G1 -.substitute.-> L1
    G2 -.substitute.-> L2
    G3 -.simplify.-> L3
```

**Purpose**:
- Simplify complex symbolic expressions by creating a clean symbol namespace
- Re-infer shape operations with simplified symbols
- Map simplified symbols back to original global symbols

**Implementation** ([paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:313-393]()):
1. Create `dim_expr_map` mapping global symbols to local symbols (e.g., `S0` → `SS0`)
2. Instantiate `pir::ShapeConstraintIRAnalysis` with local context
3. Update input tensor shapes using local symbols
4. Re-infer shape operations within the subgraph
5. Extract simplified output expressions

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:276-393]()

## Subgraph Extraction

The pass must extract the subgraph of operations between source inputs and the shape output to perform local shape inference.

### Subgraph Identification

**`GetOpSetFromOutputToInputsValue`** ([paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:194-216]()):
- Uses BFS from output value backwards to input values
- Builds set of all operations in the computation path
- Excludes operations already at input boundaries

**`GetSubGraphFromOutputToInputsValue`** ([paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:218-274]()):
- Takes the operation set and orders them topologically
- Uses `common::TopoWalker` to visit operations in dependency order
- Returns ordered list suitable for sequential inference

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:194-274]()

## Integration with CINN Pipeline

### Pass Ordering

The Shape Operation Fusion pass is strategically positioned in the CINN compilation pipeline:

```mermaid
graph TD
    Start["CINN Compilation Start"]
    PreProc["ApplyCinnPreprocessPass"]
    FuseShape["FuseShapeOpsIntoGenerateShapeOpPass"]
    BuildGroup["BuildGroupOpPass"]
    GroupOp["ApplyGroupOpPass"]
    Divide["DivideGroupOpToFusionOpPass"]
    Lower["ApplyCinnLowerPass"]
    SplitShape["SplitGenerateShapeIntoShapeOpsPass"]
    End["Compilation Complete"]
    
    Start --> PreProc
    PreProc --> FuseShape
    FuseShape --> BuildGroup
    BuildGroup --> GroupOp
    GroupOp --> Divide
    Divide --> Lower
    Lower --> SplitShape
    SplitShape --> End
    
    style FuseShape fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SplitShape fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Execution Points**:

1. **`ApplyCinnPreprocessPass`** ([paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:166-181]()):
   - Called when dynamic shapes are detected
   - First fusion creates `GenerateShapeOp` instances for initial shape computation

2. **`ApplyGroupOpPass`** ([paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:195-214]()):
   - Second fusion consolidates shape operations within fusion groups
   - Moves `GenerateShapeOp` instances to prologue region

3. **`ApplyCinnLowerPass`** > **`SplitGenerateShapeIntoShapeOpsPass`** ([paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:269-309]()):
   - After lowering, splits `GenerateShapeOp` back into executable shape operations
   - Converts symbolic expressions into concrete operations

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:110-309]()

### Pass Dependencies

**Prerequisites**:
- **Shape Optimization Pass** ([paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc:1-506]()): Must run first to infer symbolic shapes for all values
- **PdOpToDynamicShapeCinnOp Pass**: Converts PaddlePaddle operations to CINN operations

**Consumers**:
- **Move Generate Shape Ops To Prologue Pass**: Relocates fused shape operations to execute before fusion groups
- **Split Generate Shape Into Shape Ops Pass**: Reverses the fusion for final execution

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:166-214]()

## GenerateShapeOp Representation

### IR Structure

The `cinn_op.generate_shape` operation has the following IR signature:

```
%output = "cinn_op.generate_shape"(%input_0, %input_1, ...) {
  output_dim_expr_attrs = [DimExprAttr, ...],
  symbol_bindings = SymbolBindingsAttr
} : (tensor<?x?xf32>, ...) -> tensor<?xi64>
```

**Fields**:
- **Operands**: Minimal set of input tensors whose dimensions are referenced
- **Results**: Shape tensor(s) containing computed dimension values
- **Attributes**:
  - `output_dim_expr_attrs`: Array of `pir::shape::SymbolAttribute` encoding dimension expressions
  - `symbol_bindings`: `cinn::dialect::GenerateShapeOp::SymbolBindings` mapping symbols to tensor dims

Sources: [paddle/cinn/hlir/dialect/operator/ir/manual_op.h:1-100](), [paddle/cinn/hlir/dialect/operator/ir/generate_shape_util.h:1-100]()

### Dimension Expression Encoding

Dimension expressions are encoded as `pir::shape::SymbolAttribute` objects that represent the abstract syntax tree of the computation:

| Expression Type | Encoding | Example |
|----------------|----------|---------|
| Constant | `int64_t` | `4` |
| Symbol | `string` | `"S0"` |
| Add | `{op: "Add", operands: [...]}` | `S0 + S1` |
| Multiply | `{op: "Mul", operands: [...]}` | `S0 * 2` |
| Divide | `{op: "Div", lhs: ..., rhs: ...}` | `S0 / 4` |
| Broadcast | `{op: "Broadcast", operands: [...]}` | `Broadcast(S0, S1)` |

The encoding uses the symbol expression types defined in [paddle/pir/include/dialect/shape/utils/dim_expr.h:1-300]().

Sources: [paddle/pir/include/dialect/shape/utils/dim_expr.h:1-300](), [paddle/cinn/hlir/dialect/operator/ir/generate_shape_util.cc:1-400]()

## Symbol Simplification

Before constructing `GenerateShapeOp` attributes, dimension expressions are simplified to reduce complexity and improve runtime efficiency.

### Simplification Rules

The simplification is performed by `symbol::SimplifyDimExpr` ([paddle/pir/src/dialect/shape/utils/dim_expr_util.cc:1-1000]()):

| Rule | Before | After |
|------|--------|-------|
| Constant folding | `2 + 3` | `5` |
| Identity elimination | `S0 + 0` | `S0` |
| | `S0 * 1` | `S0` |
| Double negative | `-(-S0)` | `S0` |
| Common factor | `Add(S0, S1, -S1)` | `S0` |
| Broadcast simplification | `Broadcast(S0, Add(S0, -1))` | `S0` (if S0 > 1) |

**Simplification Pipeline** ([paddle/pir/src/dialect/shape/utils/dim_expr_util.cc:30-820]()):
1. **Flatten nested expressions**: Convert `Add(Add(S0, S1), S2)` → `Add(S0, S1, S2)`
2. **Fold constants**: Compute compile-time arithmetic
3. **Eliminate units**: Remove identity elements (0 for add, 1 for multiply)
4. **Sort operands**: Canonical ordering for better matching
5. **Apply algebraic rules**: Simplify based on mathematical properties

Sources: [paddle/pir/src/dialect/shape/utils/dim_expr_util.cc:30-820](), [paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.cc:1-150]()

## Practical Example

Consider a reshape operation that requires computing the output shape based on input shape:

### Before Fusion

```
%input : tensor<?x?x?xf32>  // shape: [S0, S1, S2]
%shape = pd_op.shape64(%input)
%dim0 = pd_op.slice(%shape, [0], [1])
%dim1 = pd_op.slice(%shape, [1], [2])
%product = pd_op.multiply(%dim0, %dim1)
%output_shape = pd_op.divide(%product, 4)
%output = pd_op.reshape(%input, %output_shape)
```

### After Fusion

```
%input : tensor<?x?x?xf32>  // shape: [S0, S1, S2]
%output_shape = cinn_op.generate_shape(%input) {
  output_dim_expr_attrs = [
    Div(Mul(S0, S1), 4)
  ],
  symbol_bindings = {
    "S0": {input_idx: 0, axis: 0},
    "S1": {input_idx: 0, axis: 1}
  }
}
%output = pd_op.reshape(%input, %output_shape)
```

**Explanation**:
- Original 5 operations → 1 `generate_shape` operation
- Expression `(S0 * S1) / 4` encoded symbolically
- Symbol bindings map `S0` to `%input.shape[0]` and `S1` to `%input.shape[1]`
- Runtime will extract dimensions and compute result in single kernel

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:313-428]()

## Related Passes and Systems

### Complementary Passes

**`SplitGenerateShapeIntoShapeOpsPass`** ([paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc:1-400]()):
- Reverses the fusion after optimization
- Converts symbolic expressions back to executable operations
- Necessary for final code generation

**`MoveGenerateShapeOpsToProloguePass`** ([paddle/cinn/hlir/dialect/operator/transforms/group_merge/move_generate_shape_ops_to_prologue_pass.cc:1-300]()):
- Relocates `GenerateShapeOp` instances to fusion group prologue
- Ensures shape computation happens before kernel execution
- Critical for correct dynamic shape handling

**`SimplifyDimExprPass`** ([paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.cc:1-150]()):
- Simplifies dimension expressions within operations
- Reduces complexity of symbolic representations
- Improves runtime performance

Sources: [paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc:1-50](), [paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.cc:1-100]()

### Shape Analysis Infrastructure

**`ShapeConstraintIRAnalysis`** ([paddle/pir/include/dialect/shape/utils/shape_analysis.h:186-279]()):
- Maintains symbolic shape information for all values
- Provides `GetShapeOrDataForValue` to query dimension expressions
- Manages constraint relationships between dimensions

**`ConstraintsManager`** ([paddle/pir/include/dialect/shape/utils/constraints_manager.h:24-100]()):
- Tracks equality constraints between dimension expressions
- Manages broadcastability and greater-than-one constraints
- Used for symbolic shape inference and optimization

Sources: [paddle/pir/include/dialect/shape/utils/shape_analysis.h:186-279](), [paddle/pir/include/dialect/shape/utils/constraints_manager.h:24-100]()

---

