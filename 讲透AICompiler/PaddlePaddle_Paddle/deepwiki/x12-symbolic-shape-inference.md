<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page Symbolic Shape Inference · fetched 2026-11-17 -->

# Symbolic Shape Inference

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
- [paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.cc](paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.cc)
- [paddle/phi/ops/yaml/ops.yaml](paddle/phi/ops/yaml/ops.yaml)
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
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_binary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_binary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_multinary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_multinary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_nullary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_nullary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_unary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_unary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_utils.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_utils.py)
- [test/ir/pir/cinn/symbolic/test_sub_graph_for_backend.py](test/ir/pir/cinn/symbolic/test_sub_graph_for_backend.py)
- [test/ir/pir/cinn/symbolic/test_sub_graph_for_frontend.py](test/ir/pir/cinn/symbolic/test_sub_graph_for_frontend.py)
- [test/legacy_test/test_empty_op.py](test/legacy_test/test_empty_op.py)

</details>



## Purpose and Scope

Symbolic Shape Inference is PaddlePaddle's system for reasoning about tensor shapes using symbolic expressions rather than concrete integer values. This enables support for dynamic shapes where tensor dimensions can vary at runtime while still allowing the framework to perform shape-related optimizations and validation.

This system is part of the Operator System (see [2.1](#2.1)). For concrete shape inference using static values, see [InferMeta and Type Inference](#2.1.3). For distributed shape partitioning, see [SPMD Rules](#2.1.4).

**Key capabilities:**
- Represent unknown dimensions as symbolic variables (e.g., `S0`, `S1`)
- Express relationships between dimensions using algebraic expressions
- Track and enforce constraints between dimensions across operations
- Enable dynamic shape support for both training and inference

---

## Core Concepts

### Symbolic Dimension Expressions

The fundamental building block is `symbol::DimExpr`, which represents a tensor dimension symbolically.

**DimExpr Types:**

| Type | Example | Description |
|------|---------|-------------|
| `std::int64_t` | `64` | Concrete integer value |
| `std::string` | `"S0"` | Symbolic variable representing an unknown dimension |
| `Negative<DimExpr>` | `-S0` | Negation of an expression |
| `Add<DimExpr>` | `S0 + 1` | Sum of expressions |
| `Mul<DimExpr>` | `S0 * 2` | Product of expressions |
| `Max<DimExpr>` | `Max(S0, 1)` | Maximum of expressions |
| `Min<DimExpr>` | `Min(S0, S1)` | Minimum of expressions |
| `Broadcast<DimExpr>` | `Broadcast(S0, S1)` | Broadcasting relationship |

```mermaid
graph TD
    DimExpr["DimExpr (Variant Type)"]
    DimExpr --> Concrete["std::int64_t<br/>(Concrete Value)"]
    DimExpr --> Symbol["std::string<br/>(Symbolic Variable)"]
    DimExpr --> Neg["Negative&lt;DimExpr&gt;"]
    DimExpr --> Add["Add&lt;DimExpr&gt;"]
    DimExpr --> Mul["Mul&lt;DimExpr&gt;"]
    DimExpr --> Max["Max&lt;DimExpr&gt;"]
    DimExpr --> Min["Min&lt;DimExpr&gt;"]
    DimExpr --> Broadcast["Broadcast&lt;DimExpr&gt;"]
    
    Add --> Operands1["operands: List&lt;DimExpr&gt;"]
    Mul --> Operands2["operands: List&lt;DimExpr&gt;"]
```

**Diagram: DimExpr Type Hierarchy**

Sources: [paddle/pir/include/dialect/shape/utils/dim_expr.h](), [paddle/pir/src/dialect/shape/utils/dim_expr_util.cc:1-100]()

### ShapeOrDataDimExprs

The `symbol::ShapeOrDataDimExprs` class represents either the shape or the actual data of a tensor as dimension expressions.

**Two representation modes:**
1. **Shape mode**: For regular tensors, stores the shape dimensions (e.g., `[S0, 128, 768]`)
2. **Data mode**: For 1D integer tensors representing shapes, stores both shape and data (e.g., shape=`[3]`, data=`[S0, S1, S2]`)

```mermaid
graph LR
    ShapeOrData["ShapeOrDataDimExprs"]
    ShapeOrData --> TensorShape["TensorShapeOrDataDimExprs"]
    ShapeOrData --> TensorList["TensorListShapeOrDataDimExprs"]
    ShapeOrData --> Null["NullShapeOrDataDimExpr"]
    
    TensorShape --> Shape["shape()<br/>vector&lt;DimExpr&gt;"]
    TensorShape --> Data["data() [optional]<br/>vector&lt;DimExpr&gt;"]
    
    TensorList --> ListOfShapes["List of<br/>TensorShapeOrDataDimExprs"]
```

**Diagram: ShapeOrDataDimExprs Structure**

Sources: [paddle/pir/include/dialect/shape/utils/shape_or_data_expr.h](), [paddle/pir/src/dialect/shape/utils/shape_analysis.cc:124-135]()

### InferSymbolicShapeContext

The `pir::InferSymbolicShapeContext` provides the execution context for symbolic shape inference.

**Key responsibilities:**
- Retrieve shape/data for input values
- Store inferred shape/data for output values
- Generate unique symbolic variable names
- Manage constraints between dimensions
- Cache inference results for efficiency

```mermaid
graph TB
    Context["InferSymbolicShapeContext"]
    
    Context --> ValueMap["value_id_to_shape_or_data_<br/>Map: Value → ShapeOrDataDimExprs"]
    Context --> SymbolGen["next_sym_idx_<br/>Symbol name generator"]
    Context --> ConstraintMgr["constraints_manager_<br/>ConstraintsManager"]
    Context --> Cache["infer_symbolic_shape_cache_<br/>Cache for inference results"]
    
    ConstraintMgr --> Equals["equals_<br/>Equality constraints"]
    ConstraintMgr --> Broadcast["broadcastables_<br/>Broadcasting constraints"]
    ConstraintMgr --> GTOne["gtones_<br/>Greater-than-one constraints"]
```

**Diagram: InferSymbolicShapeContext Components**

Sources: [paddle/pir/include/dialect/shape/utils/shape_analysis.h:38-180](), [paddle/pir/src/dialect/shape/utils/shape_analysis.cc:34-112]()

---

## Operator Interface Implementation

### InferSymbolicShapeInterface

Operators implement symbolic shape inference through the `paddle::dialect::InferSymbolicShapeInterface` interface. This is specified in the operator definition YAML:

```yaml
- op : abs
  args : (Tensor x)
  output : Tensor(out)
  infer_meta :
    func : RealAndImagInferMeta
  kernel :
    func : abs
  interfaces : paddle::dialect::InferSymbolicShapeInterface
```

**Implementation Categories:**

```mermaid
graph TD
    Interface["InferSymbolicShapeInterface"]
    
    Interface --> SameShape["Same Input/Output Shape<br/>(abs, relu, exp, etc.)"]
    Interface --> Unary["Unary Operations<br/>(reshape, squeeze, etc.)"]
    Interface --> Binary["Binary Operations<br/>(matmul, conv2d, etc.)"]
    Interface --> Multiary["Multi-Input Operations<br/>(concat, add_n, etc.)"]
    Interface --> Nullary["No-Input Operations<br/>(arange, linspace, etc.)"]
    
    SameShape --> SameImpl["same_operands_result.cc<br/>Simple copy of input shape"]
    Unary --> UnaryImpl["unary_infer_sym.cc<br/>Transform single input shape"]
    Binary --> BinaryImpl["binary_infer_sym.cc<br/>Combine two input shapes"]
    Multiary --> MultiaryImpl["multiary_infer_sym.cc<br/>Process multiple inputs"]
    Nullary --> NullaryImpl["nullary_infer_sym.cc<br/>Generate shape from attributes"]
```

**Diagram: Symbolic Shape Inference Implementation Organization**

Sources: [paddle/phi/ops/yaml/ops.yaml:1-100](), [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/]()

### Example: Unary Operation

For operations like `reshape`, the implementation infers the output shape based on the input shape and reshape parameters:

**Key implementation pattern:**
1. Retrieve input shape/data from context
2. Extract operation attributes
3. Compute output shape using symbolic expressions
4. Add constraints if needed
5. Set output shape/data in context

```mermaid
sequenceDiagram
    participant Op as Operation
    participant Ctx as InferSymbolicShapeContext
    participant CM as ConstraintsManager
    
    Op->>Ctx: GetShapeOrDataForValue(input)
    Ctx-->>Op: ShapeOrDataDimExprs
    Op->>Op: Compute output shape<br/>(using DimExpr operations)
    Op->>CM: AddEqualCstr(dim1, dim2)
    Op->>Ctx: SetShapeOrDataForValue(output, result)
```

**Diagram: Symbolic Shape Inference Flow for an Operation**

Sources: [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc:440-495]()

### Example: Binary Operation with Broadcasting

Binary operations like `add` or `multiply` must handle broadcasting semantics:

```mermaid
graph TD
    Input1["Input 1: [S0, 1, 128]"]
    Input2["Input 2: [1, 64, 128]"]
    
    Broadcast["Broadcasting Logic<br/>BroadcastDims()"]
    
    Output["Output: [S0, 64, 128]"]
    
    Constraints["Constraints Added:<br/>- S0 broadcastable with 1<br/>- 1 broadcastable with 64<br/>- 128 == 128"]
    
    Input1 --> Broadcast
    Input2 --> Broadcast
    Broadcast --> Output
    Broadcast --> Constraints
```

**Diagram: Broadcasting in Binary Operations**

Sources: [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.cc:18-130](), [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/infer_sym_utils.h:80-150]()

---

## Constraint Management

The `symbol::ConstraintsManager` tracks relationships between symbolic dimensions throughout the computation graph.

### Constraint Types

| Constraint Type | Purpose | Example |
|----------------|---------|---------|
| **Equality** | Two dimensions must be equal | `S0 == S1` from matching batch sizes |
| **Broadcastable** | Dimensions can broadcast together | `(1, S0)` broadcasts with `(S1, 1)` |
| **Greater-than-one** | Dimension must be > 1 | Used in certain reduction operations |
| **Input Range** | Dimension bounded by min/max | `16 <= S0 <= 2048` |

```mermaid
graph TB
    Manager["ConstraintsManager"]
    
    Manager --> EqualMap["equals_<br/>UnionFind-based equality groups"]
    Manager --> BroadcastList["broadcastables_<br/>List of broadcastable pairs"]
    Manager --> GTOneSet["gtones_<br/>Set of dimensions > 1"]
    Manager --> RangeMap["input_ranges_<br/>Map: DimExpr → Range"]
    
    EqualMap --> Substitution["Substitution:<br/>Replace constrained dims<br/>with canonical representatives"]
    
    Manager --> Callback["equal_callback_func_<br/>Called when equality added"]
```

**Diagram: ConstraintsManager Architecture**

Sources: [paddle/pir/include/dialect/shape/utils/constraints_manager.h](), [paddle/pir/src/dialect/shape/utils/constraints_manager.cc:1-250]()

### Constraint Propagation

When a constraint is added, it may trigger simplifications and substitutions:

```mermaid
sequenceDiagram
    participant Op as Operation
    participant Ctx as InferSymbolicShapeContext
    participant CM as ConstraintsManager
    participant Subst as SubstituteDimExpr
    
    Op->>Ctx: AddEqualCstr(S0, S1)
    Ctx->>CM: AddEqCstr(S0, S1)
    CM->>CM: Union(S0, S1) in UnionFind
    CM->>Subst: equal_callback_func_(S0, S1)
    Subst->>Subst: Replace all occurrences of S1 with S0
    Subst->>Ctx: Update all stored ShapeOrDataDimExprs
```

**Diagram: Constraint Addition and Propagation**

Sources: [paddle/pir/src/dialect/shape/utils/shape_analysis.cc:34-112](), [paddle/pir/src/dialect/shape/utils/constraints_manager.cc:150-350]()

---

## Shape Analysis Pipeline

The `ShapeConstraintIRAnalysis` class orchestrates the entire symbolic shape inference process.

### Analysis Execution Flow

```mermaid
graph TD
    Start["ShapeConstraintIRAnalysis::Run()"]
    
    Start --> Init["Initialize Context<br/>- Clear value map<br/>- Reset symbol counter<br/>- Set up callbacks"]
    
    Init --> ProcessInputs["Process Program Inputs<br/>- Assign symbolic dims<br/>- Apply input specs"]
    
    ProcessInputs --> TopologicalWalk["Topological Walk<br/>over Operations"]
    
    TopologicalWalk --> CheckCache{"Check<br/>Inference<br/>Cache"}
    
    CheckCache -->|Hit| UseCache["Use Cached Result"]
    CheckCache -->|Miss| InferOp["Call Op's InferSymbolicShape()"]
    
    InferOp --> Simplify["Simplify DimExprs<br/>using constraint rules"]
    
    Simplify --> StoreCache["Store Result in Cache"]
    StoreCache --> NextOp{"More<br/>Ops?"}
    
    UseCache --> NextOp
    
    NextOp -->|Yes| TopologicalWalk
    NextOp -->|No| Done["Analysis Complete"]
```

**Diagram: Shape Analysis Execution Pipeline**

Sources: [paddle/pir/src/dialect/shape/utils/shape_analysis.cc:200-450](), [paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc:110-280]()

### ShapeOptimizationPass Integration

The analysis is invoked through the `ShapeOptimizationPass`, which is one of the first passes in PaddlePaddle's optimization pipeline:

**Pass execution:**
1. Load the pass manager
2. Add `ShapeOptimizationPass`
3. Run analysis on program
4. Results stored in `ShapeAnalysisManager`

```mermaid
graph LR
    Program["pir::Program"]
    
    Program --> PassMgr["PassManager"]
    
    PassMgr --> ShapePass["ShapeOptimizationPass"]
    
    ShapePass --> Analysis["ShapeConstraintIRAnalysis"]
    
    Analysis --> Manager["ShapeAnalysisManager<br/>(Global Singleton)"]
    
    Manager --> Downstream["Downstream Passes<br/>Access shape information"]
```

**Diagram: ShapeOptimizationPass Integration**

Sources: [paddle/pir/include/dialect/shape/transforms/shape_optimization_pass.h](), [paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc:48-280]()

### Caching Mechanism

To avoid redundant computation, the system caches inference results based on operation characteristics:

**Cache key components:**
- Operation name
- Input shapes/data
- Operation attributes

**Cache behavior:**
- Lookup occurs before calling `InferSymbolicShape`
- Cache hit returns stored result immediately
- Cache miss performs inference and stores result

Sources: [paddle/pir/include/dialect/shape/utils/shape_analysis.h:39-56](), [paddle/pir/src/dialect/shape/utils/shape_analysis.cc:600-750]()

---

## Integration with CINN

The CINN compiler uses symbolic shape information to generate efficient dynamic shape kernels.

### Shape Operation Fusion

CINN provides a mechanism to fuse multiple shape-related operations into a single `cinn_op.generate_shape` operation for efficient execution:

```mermaid
graph TD
    subgraph "Before Fusion"
        Shape1["pd_op.shape"]
        Slice1["pd_op.slice"]
        Shape2["pd_op.shape"]
        Slice2["pd_op.slice"]
        Add["pd_op.add"]
    end
    
    subgraph "After Fusion"
        GenShape["cinn_op.generate_shape<br/>Computes all output dims<br/>using symbolic expressions"]
    end
    
    Shape1 --> Slice1
    Shape2 --> Slice2
    Slice1 --> Add
    Slice2 --> Add
    
    Add -.->|FuseShapeOpsIntoGenerateShapeOpPass| GenShape
```

**Diagram: Shape Operation Fusion in CINN**

**Pass responsibility:**
1. Identify clusters of shape-related operations
2. Extract symbolic expressions for outputs
3. Create single `generate_shape` operation
4. Replace original operations

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:1-100](), [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:200-400]()

### GenerateShapeOp Structure

The `cinn_op.generate_shape` operation encapsulates symbolic shape computation:

**Attributes:**
- `output_dim_exprs`: List of symbolic expressions for each output dimension
- `symbol_bindings`: Mapping from symbolic variables to input dimensions

**Execution:**
1. Evaluate input dimensions at runtime
2. Substitute values into symbolic expressions
3. Compute output dimensions
4. Return shape tensor(s)

```mermaid
graph LR
    Inputs["Runtime Input Shapes"]
    
    Inputs --> Bindings["Symbol Bindings<br/>S0 → input[0][0]<br/>S1 → input[1][1]"]
    
    Bindings --> Exprs["Output Expressions<br/>[S0 * 2, S1 + 1, 64]"]
    
    Exprs --> Eval["Evaluate<br/>Substitute & Compute"]
    
    Eval --> Output["Output Shape Tensor<br/>[actual_dim0, actual_dim1, 64]"]
```

**Diagram: GenerateShapeOp Execution Flow**

Sources: [paddle/cinn/hlir/dialect/operator/ir/manual_op.h](), [paddle/cinn/hlir/dialect/operator/ir/generate_shape_util.h]()

### CINN Pipeline Integration

```mermaid
graph TB
    Start["PIR Program with pd_op.*"]
    
    Start --> PdToCinn["PdOpToCinnOpPass<br/>Convert to cinn_op.*"]
    
    PdToCinn --> FuseShape["FuseShapeOpsIntoGenerateShapeOpPass<br/>Create generate_shape ops"]
    
    FuseShape --> BuildGroup["BuildCinnPass<br/>Create fusion groups"]
    
    BuildGroup --> GroupOps["GroupOpPass<br/>Optimize within groups"]
    
    GroupOps --> Lowering["LoweringPass<br/>Generate CINN IR"]
    
    Lowering --> CodeGen["Code Generation<br/>Compile to executable"]
```

**Diagram: Symbolic Shape in CINN Pipeline**

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:110-230]()

---

## Implementation Details

### Dimension Expression Simplification

The system applies algebraic simplification rules to dimension expressions to keep them manageable:

**Simplification rules:**
- Constant folding: `2 + 3` → `5`
- Identity elimination: `S0 + 0` → `S0`, `S0 * 1` → `S0`
- Negative handling: `-(−S0)` → `S0`
- Distributive property: `2 * (S0 + 1)` → `2 * S0 + 2`
- Constraint substitution: Replace equal dimensions with canonical form

**Simplification passes:**

| Pass | Description |
|------|-------------|
| `SimplifyConstant` | Evaluate constant expressions |
| `SimplifyUnitPass` | Remove identity operations (×1, +0) |
| `SimplifyDoubleNeg` | Eliminate double negation |
| `SimplifyAddOperands` | Combine like terms in addition |
| `SimplifyMulOperands` | Combine factors in multiplication |

Sources: [paddle/pir/src/dialect/shape/utils/dim_expr_util.cc:20-600]()

### DimExprBuilder

The `symbol::DimExprBuilder` provides a convenient API for constructing complex dimension expressions with automatic simplification:

**Key methods:**
- `Add(lhs, rhs)`: Create sum expression
- `Mul(lhs, rhs)`: Create product expression
- `Max(lhs, rhs)`: Create maximum expression
- `Min(lhs, rhs)`: Create minimum expression
- `Broadcast(lhs, rhs)`: Create broadcasting expression

Sources: [paddle/pir/include/dialect/shape/utils/dim_expr_builder.h]()

### Testing Infrastructure

The symbolic shape system includes comprehensive testing:

**Test categories:**
1. Unit tests for DimExpr simplification
2. Operation-specific inference tests
3. End-to-end dynamic shape tests
4. CINN integration tests

**Example test structure:**
```
test/ir/pir/cinn/symbolic/
├── test_infer_sym_shape_unary_op.py
├── test_infer_sym_shape_binary_op.py
├── test_infer_sym_shape_nullary_op.py
└── ...
```

Sources: [test/cpp/pir/shape_dialect/simplify_dim_expr_test.cc:1-100](), [test/ir/pir/cinn/symbolic/]()

---

## File Organization

**Core infrastructure:**
- [paddle/pir/include/dialect/shape/utils/shape_analysis.h]() - Main analysis class
- [paddle/pir/src/dialect/shape/utils/shape_analysis.cc]() - Analysis implementation
- [paddle/pir/include/dialect/shape/utils/dim_expr.h]() - DimExpr type definitions
- [paddle/pir/src/dialect/shape/utils/dim_expr_util.cc]() - Simplification logic
- [paddle/pir/include/dialect/shape/utils/constraints_manager.h]() - Constraint management
- [paddle/pir/src/dialect/shape/utils/constraints_manager.cc]() - Constraint implementation

**Operator implementations:**
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc]() - Identity shape operations
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc]() - Unary operations
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.cc]() - Binary operations
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.cc]() - Multi-input operations
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.cc]() - Generation operations

**CINN integration:**
- [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc]() - Shape fusion pass
- [paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc]() - Shape splitting pass
- [paddle/cinn/hlir/dialect/operator/ir/generate_shape_util.h]() - GenerateShapeOp utilities

---

