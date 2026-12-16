<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page CINN Pass Pipeline · fetched 2026-11-19 -->

# CINN Pass Pipeline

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

The CINN Pass Pipeline defines the sequence of transformation passes that convert PaddlePaddle PIR (Program Intermediate Representation) programs into optimized CINN-executable code. This pipeline is the core orchestration mechanism that enables CINN compilation, performing operator fusion, shape analysis, and code generation for inference workloads.

For information about the overall CINN compiler architecture, see [CINN Compiler](#6.4). For details on shape operation fusion specifically, see [Shape Operation Fusion](#6.4.2).

## Overview

The CINN pass pipeline transforms PIR programs through multiple stages, each handling specific optimization concerns. The pipeline is implemented as a series of pass manager invocations, where each stage adds one or more passes that transform the program representation. The main entry point is `ApplyCinnPass()` which orchestrates all pipeline stages.

**Pipeline Execution Flow**

```mermaid
graph TD
    Input["PIR Program Input"]
    ShapeOpt["1. Shape Optimization Pass"]
    PdToCinn["2. Pd To CINN Pass"]
    Preprocess["3. CINN Preprocess Pass"]
    BuildGroup["4. Build Group Op Pass"]
    GroupOp["5. Group Op Pass"]
    DivideGroup["6. Divide Group to Fusion Pass"]
    Lower["7. CINN Lower Pass"]
    Output["Optimized CINN Program"]
    
    Input --> ShapeOpt
    ShapeOpt --> PdToCinn
    PdToCinn --> Preprocess
    Preprocess --> BuildGroup
    BuildGroup --> GroupOp
    GroupOp --> DivideGroup
    DivideGroup --> Lower
    Lower --> Output
    
    ShapeOpt -.->|"Optional: Training Mode Only"| PdToCinn
    Preprocess -.->|"Conditional: Has Dynamic Shape"| BuildGroup
```

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:330-386]()

## Pipeline Stages

### Stage 1: Shape Optimization Pass

The shape optimization pass performs symbolic shape inference for all values in the PIR program. This stage establishes the symbolic shape context that subsequent passes rely on for shape-dependent optimizations.

**Key Functions:**
- `ApplyShapeOptimizationPass()` - Orchestrates shape optimization
- `InferSymExprForAllValues()` - Infers symbolic expressions for all values
- `pir::CreateShapeOptimizationPass()` - Creates the shape optimization pass

**Input Dynamic Dimension Specification:**
If `FLAGS_cinn_specify_input_dynamic_dim` is enabled, the pass reads dynamic dimension specifications from a file specified by `FLAGS_cinn_input_dynamic_dim_spec_file` to bind symbolic dimensions to input tensors.

```mermaid
graph LR
    subgraph "Shape Optimization"
        ModuleOp["pir::ModuleOp"]
        InitContext["InferSymbolicShapeContext::Init"]
        InferBlock["InferSymExprForBlock"]
        InferOp["InferSymExprForOp"]
        CacheShape["CacheForwardOpSymbolicShape"]
        SymbolicShapes["Symbolic Shape & Data Expressions"]
    end
    
    ModuleOp --> InitContext
    InitContext --> InferBlock
    InferBlock --> InferOp
    InferOp --> CacheShape
    CacheShape --> SymbolicShapes
```

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:110-130](), [paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc:438-465]()

### Stage 2: Pd To CINN Pass

This stage converts PaddlePaddle dialect operations (`pd_op`) to CINN dialect operations (`cinn_op`) and applies operator-level optimizations. It consists of multiple transformation passes:

**Transformation Passes:**

| Pass | Purpose |
|------|---------|
| `CreateReduceAsToSumPass` | Converts `reduce_as` operations to `sum` operations |
| `CreateReplaceZeroScaleToFullPass` | Replaces zero-scale operations with `full` operations |
| `CreateFusedGemmEpiloguePass` | Fuses GEMM operations with epilogue operations (CUDA/HIP only) |
| `CreateFuseParallelMatmulPass` | Fuses parallel matrix multiplication operations |
| `CreateRemoveAssignOutPass` | Removes unnecessary `assign_out` operations |
| `CreateFoldFullOpPass` | Folds constant `full` operations |
| `CreateFoldOutputDataDerivableOpsPass` | Folds operations whose outputs are derivable from inputs |
| `CreateConv2dTransposeFilterPass` | Handles filter transformation for transposed convolutions |
| `CreateConvertMEA2FAPass` | Converts memory-efficient attention to flash attention |
| `CreateConvertFA2QKVMHAPass` | Converts flash attention to QKV multi-head attention |
| `CreatePdOpToCinnOpPass` | Core pass converting `pd_op` to `cinn_op` |
| `CreateDeadCodeEliminationPass` | Removes unreachable operations |

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:132-164]()

### Stage 3: CINN Preprocess Pass

The preprocess stage prepares the program for group formation, with special handling for dynamic shape scenarios.

**Dynamic Shape Path:**
When the program contains dynamic shapes (detected by `HasDynamicShape()`), the following passes are applied:
- `CreateFuseShapeOpsIntoGenerateShapeOpPass()` - Fuses multiple shape computation operations into a single `cinn_op.generate_shape` operation
- `CreatePdOpToDynamicShapeCinnOpPass()` - Converts remaining PaddlePaddle operations to dynamic shape CINN operations
- `CreateDeadCodeEliminationPass()` - Cleans up unused operations

```mermaid
graph TD
    CheckDynamic{"HasDynamicShape?"}
    FuseShape["FuseShapeOpsIntoGenerateShapeOp"]
    DynamicConvert["PdOpToDynamicShapeCinnOp"]
    DCE["DeadCodeElimination"]
    SkipDynamic["No Dynamic Preprocessing"]
    
    CheckDynamic -->|Yes| FuseShape
    FuseShape --> DynamicConvert
    DynamicConvert --> DCE
    CheckDynamic -->|No| SkipDynamic
```

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:166-181]()

### Stage 4: Build Group Op Pass

This stage identifies and groups operations that can be fused together for execution. The grouping process creates `cinn_op.group` operations that encapsulate multiple operations.

**Key Passes:**
- `CreateFoldManipulationOpsPass()` - Folds tensor manipulation operations (reshape, transpose, etc.)
- `pir::CreateBuildCinnPass()` - Main pass that constructs fusion groups

The `CreateBuildCinnPass()` analyzes data dependencies and operation patterns to determine which operations can be safely fused together without violating execution semantics.

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:183-193](), [paddle/fluid/pir/transforms/build_cinn_pass.h]()

### Stage 5: Group Op Pass

After groups are formed, this stage applies transformations within each group to prepare for fusion.

**Group-Level Transformations:**

```mermaid
graph LR
    Group["cinn_op.group"]
    AddBroadcast["AddBroadcastToElementwise"]
    AddCast["AddCastToElementwiseAdd"]
    InsertBroadcast["InsertBroadcast"]
    FuseShapeOps["FuseShapeOpsIntoGenerateShapeOp"]
    MoveGenShape["MoveGenerateShapeOpsToPrologue"]
    DynamicReshape["DynamicReshapeOp"]
    FoldManip["FoldManipulationOps"]
    DCE["DeadCodeElimination"]
    
    Group --> AddBroadcast
    AddBroadcast --> AddCast
    AddCast --> InsertBroadcast
    InsertBroadcast --> FuseShapeOps
    FuseShapeOps --> MoveGenShape
    MoveGenShape --> DynamicReshape
    DynamicReshape --> FoldManip
    FoldManip --> DCE
```

**Pass Details:**
- `CreateAddBroadcastToElementwisePass()` - Inserts explicit broadcast operations for elementwise operations
- `CreateAddCastToElementwiseAddPass()` - Inserts cast operations for elementwise addition
- `CreateInsertBroadcastPass()` - Ensures all implicit broadcasts are made explicit
- `CreateFuseShapeOpsIntoGenerateShapeOpPass()` - Consolidates shape computations
- `CreateMoveGenerateShapeOpsToProloguePass()` - Moves shape computations to group prologue
- `CreateDynamicReshapeOpPass()` - Handles dynamic reshape operations
- `CreateFoldManipulationOpsPass()` - Folds manipulation operations
- `CreateDeadCodeEliminationPass()` - Removes dead code

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:195-214]()

### Stage 6: Divide Group to Fusion Pass

This stage divides group operations into fusion operations and applies fallback strategies for operations that cannot be efficiently compiled by CINN.

**Clustering and Fallback:**

```mermaid
graph TD
    Groups["Group Operations"]
    RemoveRedundant["RemoveRedundantGroupOutput"]
    Cluster["CinnGroupCluster"]
    SingleFallback["SingleOpFallbackToPhi"]
    ShapeFallback["ShapeOpsFallbackToPhi"]
    FusionOps["cinn_op.fusion Operations"]
    
    Groups --> RemoveRedundant
    RemoveRedundant --> Cluster
    Cluster --> SingleFallback
    SingleFallback --> ShapeFallback
    ShapeFallback --> FusionOps
```

**Pass Responsibilities:**
- `CreateRemoveRedundantGroupOutputPass()` - Removes outputs from groups that are not used
- `CreateCinnGroupClusterPass()` - Clusters compatible groups into larger fusion units
- `CreateSingleOpFallbackToPhiPass()` - Falls back single operations to Phi kernels when CINN compilation is not beneficial
- `CreateShapeOpsFallbackToPhiPass()` - Falls back shape-related operations to Phi implementations

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:216-229]()

### Stage 7: CINN Lower Pass

The lowering stage is the final transformation that generates executable code from fusion operations. It handles dimension expression conversion, optional accuracy checking, and the actual lowering to CINN IR.

**Lowering Pipeline:**

```mermaid
graph TD
    FusionOps["cinn_op.fusion Operations"]
    DynToStatic["ConvertDynamicToStaticDim"]
    StaticToDyn["ConvertStaticDimToDynamic"]
    AccuracyCheck{"FLAGS_enable_cinn_accuracy_check?"}
    AddAccuracy["AccuracyCheckPass"]
    ApGeneric{"FLAGS_enable_ap?"}
    ApDrr["ApGenericDrrPass"]
    FusionFallback{"FLAGS_enable_fusion_fallback?"}
    FallbackPass["FusionFallbackPass"]
    CheckDynShape{"HasDynamicShape && !ForceStaticShape?"}
    LowerDynShape["LowerCinnDyShapeFusionOp"]
    LowerStatic["LowerCinnFusionOp"]
    SplitGenShape["SplitGenerateShapeIntoShapeOps"]
    RemoveRedundant["RemoveRedundantFullIntArray"]
    Output["Lowered CINN Code"]
    
    FusionOps --> DynToStatic
    DynToStatic --> StaticToDyn
    StaticToDyn --> AccuracyCheck
    AccuracyCheck -->|Yes| AddAccuracy
    AccuracyCheck -->|No| ApGeneric
    AddAccuracy --> ApGeneric
    ApGeneric -->|Yes| ApDrr
    ApGeneric -->|No| FusionFallback
    ApDrr --> FusionFallback
    FusionFallback -->|Yes| FallbackPass
    FusionFallback -->|No| CheckDynShape
    FallbackPass --> CheckDynShape
    CheckDynShape -->|Yes| LowerDynShape
    CheckDynShape -->|No| LowerStatic
    LowerDynShape --> SplitGenShape
    LowerStatic --> SplitGenShape
    SplitGenShape --> RemoveRedundant
    RemoveRedundant --> Output
```

**Lowering Passes:**

| Pass | Purpose |
|------|---------|
| `CreateConvertDynamicToStaticDimPass` | Converts dynamic dimensions to static where possible for optimization |
| `CreateConvertStaticDimToDynamicPass` | Converts back to dynamic dimensions when needed |
| `CreateAccuracyCheckPass` | Inserts accuracy validation operations (optional) |
| `ApplyApGenericDrrPass` | Applies AP (Auto-Parallel) generic DRR (Declarative Rewrite Rules) transformations |
| `CreateFusionFallbackPass` | Falls back fusion operations that cannot be compiled |
| `CreateLowerCinnDyShapeFusionOpPass` | Lowers fusion operations with dynamic shapes |
| `CreateLowerCinnFusionOpPass` | Lowers fusion operations with static shapes |
| `CreateSplitGenerateShapeIntoShapeOpsPass` | Splits `generate_shape` operations back into individual shape operations |
| `CreateRemoveRedundantFullIntArrayPass` | Removes redundant `full_int_array` operations |

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:269-309]()

## Symbolic Shape Analysis

The CINN pass pipeline relies heavily on symbolic shape analysis to handle dynamic shapes efficiently. The `InferSymbolicShapeContext` and `ShapeConstraintIRAnalysis` classes maintain symbolic shape information throughout the pipeline.

### Shape Context Management

```mermaid
graph TD
    subgraph "Shape Context System"
        Context["InferSymbolicShapeContext"]
        ValueMap["value_id_to_shape_or_data_"]
        Constraints["ConstraintsManager"]
        Substitution["substitution_pattern_"]
        Cache["infer_symbolic_shape_cache_"]
    end
    
    subgraph "Constraint Types"
        Equal["Equal Constraints<br/>UnionFindSet"]
        GTOne["GreaterThanOne Constraints<br/>unordered_set"]
        Broadcast["Broadcastable Constraints<br/>unordered_set"]
        InputRange["Input Range Constraints<br/>unordered_map"]
    end
    
    Context --> ValueMap
    Context --> Constraints
    Context --> Substitution
    Context --> Cache
    Constraints --> Equal
    Constraints --> GTOne
    Constraints --> Broadcast
    Constraints --> InputRange
```

**Key Classes and Methods:**

- `InferSymbolicShapeContext` - Manages symbolic shape inference state
  - `GetShapeOrDataForValue()` - Retrieves symbolic shape or data for a value
  - `SetShapeOrDataForValue()` - Sets symbolic shape or data for a value
  - `AddEqualCstr()` - Adds equality constraints between dimension expressions
  - `IsEqual()` - Checks if two dimension expressions are equal
  - `AddBroadcastableCstr()` - Adds broadcastable constraints
  - `SimplifyBroadcastForShapeOrData()` - Simplifies broadcast expressions

- `ShapeConstraintIRAnalysis` - High-level shape analysis interface
  - `InitInferContext()` - Initializes the inference context
  - `GetShapeOrDataForValue()` - Gets shape/data with automatic inference
  - `InferShapeOrDataForValue()` - Infers shape/data by walking backwards through the graph

Sources: [paddle/pir/include/dialect/shape/utils/shape_analysis.h:83-184](), [paddle/pir/src/dialect/shape/utils/shape_analysis.cc:502-636]()

### Dimension Expressions

The pipeline represents symbolic dimensions using `DimExpr` which can be:
- **Concrete values**: `std::int64_t` for static dimensions
- **Symbolic names**: `std::string` for dynamic dimensions (e.g., "S0", "S1")
- **Expressions**: Composite operations like `Add`, `Mul`, `Div`, `Max`, `Min`, `Negative`, `Broadcast`

**Expression Simplification:**

The `SimplifyDimExpr()` function performs algebraic simplification on dimension expressions to reduce complexity:

```mermaid
graph LR
    subgraph "Simplification Passes"
        Input["DimExpr"]
        Nested["SimplifyOneOperand<br/>Flatten nested ops"]
        Unit["FoldUnitConstant<br/>Remove identity elements"]
        Constants["FoldConstants<br/>Combine constant operands"]
        Sort["SortOperands<br/>Canonical ordering"]
        DoubleNeg["SimplifyDoubleNeg<br/>Negative(Negative(x)) = x"]
        Broadcast["FoldBroadcast<br/>Simplify broadcast operations"]
        Output["Simplified DimExpr"]
    end
    
    Input --> Nested
    Nested --> Unit
    Unit --> Constants
    Constants --> Sort
    Sort --> DoubleNeg
    DoubleNeg --> Broadcast
    Broadcast --> Output
```

Sources: [paddle/pir/src/dialect/shape/utils/dim_expr_util.cc:30-606]()

### Constraint Management

The `ConstraintsManager` tracks relationships between dimension expressions to enable optimizations and correct code generation.

**Constraint Types:**

| Constraint Type | Data Structure | Purpose |
|----------------|----------------|---------|
| Equal | `UnionFindSet<DimExpr>` | Tracks dimension equality (e.g., S0 == S1) |
| GreaterThanOne | `unordered_set<DimExpr>` | Tracks dimensions known to be > 1 |
| Broadcastable | `unordered_set<Broadcastable<DimExpr>>` | Tracks dimension pairs that can broadcast |
| InputRange | `unordered_map<DimExpr, Range>` | Tracks min/max bounds for input dimensions |

**Constraint Propagation:**

When a constraint is added, the manager may trigger substitution of dimension expressions to maintain consistency:

```mermaid
graph TD
    AddConstraint["AddEqCstr(lhs, rhs)"]
    CheckSimplify["SimplifyEqCstr<br/>Eliminate common factors"]
    InsertEqual["equals_.Union(lhs, rhs)"]
    CheckSubstitute{"CanSubstituteInConstraint?"}
    Substitute["SubstituteInConstraint<br/>Replace in all constraints"]
    Callback["equal_callback_func_<br/>Notify external systems"]
    
    AddConstraint --> CheckSimplify
    CheckSimplify --> InsertEqual
    InsertEqual --> CheckSubstitute
    CheckSubstitute -->|Yes| Substitute
    CheckSubstitute -->|No| Callback
    Substitute --> Callback
```

Sources: [paddle/pir/include/dialect/shape/utils/constraints_manager.h:24-89](), [paddle/pir/src/dialect/shape/utils/constraints_manager.cc:101-150]()

## Dynamic Shape Handling

The CINN pipeline includes specialized handling for dynamic shapes, which is critical for inference workloads with variable input sizes.

### Generate Shape Operation

The `cinn_op.generate_shape` operation is the central abstraction for dynamic shape computation. It consolidates multiple shape operations into a single operation that can be efficiently compiled.

**GenerateShapeOp Attributes:**

```mermaid
graph LR
    subgraph "GenerateShapeOp"
        Inputs["Input Tensors"]
        OutputDimExprs["output_dim_expr<br/>Array of symbolic expressions"]
        SymbolBindings["symbol_bindings<br/>Maps symbols to tensor dims"]
        GenerateShapeOp["cinn_op.generate_shape"]
        Output["Shape Tensor Output"]
    end
    
    Inputs --> GenerateShapeOp
    OutputDimExprs --> GenerateShapeOp
    SymbolBindings --> GenerateShapeOp
    GenerateShapeOp --> Output
```

**Key Attributes:**
- `output_dim_expr` - Array of `DimExpr` values representing the computed shape dimensions
- `symbol_bindings` - Maps symbolic dimension names to specific (tensor, axis) pairs from inputs

Sources: [paddle/cinn/hlir/dialect/operator/ir/generate_shape_util.h](), [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:163-192]()

### Shape Operation Fusion

The `FuseShapeOpsIntoGenerateShapeOpPass` consolidates multiple shape-related operations into a single `generate_shape` operation:

**Fusion Process:**

1. **Identify Source Tensors**: Find the dense tensors that shape computations depend on
2. **Create Dimension Expression Map**: Map global symbols to local symbols with simplified expressions
3. **Build Local Shape Analysis**: Create a localized shape analysis context with simplified constraints
4. **Generate Attributes**: Create `output_dim_expr` and `symbol_bindings` attributes
5. **Rewrite Operation**: Replace the shape computation subgraph with a single `generate_shape` operation

```mermaid
graph TD
    ShapeOps["Multiple Shape Operations<br/>pd_op.shape, pd_op.slice, etc."]
    FindSources["FindSourceDenseTensorOfDimTensor<br/>Identify input tensors"]
    CreateMap["Create DimExpr Mapping<br/>Global symbols → Local symbols"]
    BuildAttrs["MakeGenerateShapeOpAttribute<br/>Build output_dim_expr & symbol_bindings"]
    CreateOp["Build cinn_op.generate_shape"]
    Replace["Replace original subgraph"]
    
    ShapeOps --> FindSources
    FindSources --> CreateMap
    CreateMap --> BuildAttrs
    BuildAttrs --> CreateOp
    CreateOp --> Replace
```

Sources: [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc:194-275]()

### Shape Operation Splitting

After lowering, the `SplitGenerateShapeIntoShapeOpsPass` converts `generate_shape` operations back into primitive shape operations for execution:

**Splitting Process:**

```mermaid
graph TD
    GenerateShape["cinn_op.generate_shape"]
    ExtractExprs["Extract output_dim_expr"]
    ExtractBindings["Extract symbol_bindings"]
    Converter["CachedDimExprToValueConverter"]
    BuildOps["Build pd_op.shape, pd_op.slice<br/>pd_op.cast, arithmetic ops"]
    Combine["Build pd_op.stack or pd_op.concat"]
    Replace["Replace generate_shape"]
    
    GenerateShape --> ExtractExprs
    GenerateShape --> ExtractBindings
    ExtractExprs --> Converter
    ExtractBindings --> Converter
    Converter --> BuildOps
    BuildOps --> Combine
    Combine --> Replace
```

The converter uses caching to avoid redundant shape operations:
- `tensor2shape_` - Caches shape tensors for input tensors
- Symbol values are converted to tensor operations based on `symbol_bindings`

Sources: [paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc:56-275]()

## Pass Management and Configuration

The CINN pass pipeline is controlled through runtime flags and the `PassManager` interface.

### Configuration Flags

| Flag | Default | Purpose |
|------|---------|---------|
| `FLAGS_print_ir` | false | Print IR after each pass |
| `FLAGS_disable_dyshape_in_train` | false | Disable dynamic shape in training mode |
| `FLAGS_enable_cinn_accuracy_check` | false | Enable accuracy checking pass |
| `FLAGS_enable_fuse_parallel_matmul_pass` | false | Enable parallel matmul fusion |
| `FLAGS_enable_fusion_fallback` | false | Enable fusion fallback pass |
| `FLAGS_enable_ap` | false | Enable AP generic DRR pass |
| `FLAGS_cinn_debug` | false | Enable debug output for CINN |
| `FLAGS_cinn_specify_input_dynamic_dim` | false | Specify input dynamic dimensions from file |

Sources: [paddle/common/flags.cc](), [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:73-83]()

### Pass Manager Interface

The pipeline uses a functional interface to create `PassManager` instances:

```cpp
using CreatePassManager = std::function<std::shared_ptr<pir::PassManager>()>;

void ApplyCinnPass(
    ::pir::Program* program,
    const CreatePassManager& CreatePassManager,
    bool is_train_mode);
```

This design allows the caller to control:
- Pass manager configuration (e.g., IR printing)
- Resource management (pass manager lifetime)
- Testing and debugging (mock pass managers)

Each stage function follows the pattern:
```cpp
void ApplyStagePass(
    ::pir::Program* program,
    const CreatePassManager& CreatePassManager) {
  std::shared_ptr<pir::PassManager> pass_manager = CreatePassManager();
  pass_manager->AddPass(/* stage-specific passes */);
  pass_manager->Run(program);
}
```

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.h:24-34](), [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:330-386]()

## Performance Monitoring

The pipeline includes performance monitoring capabilities to track compilation time:

```cpp
auto start = std::chrono::high_resolution_clock::now();
ApplyCinnLowerPass(program, CreatePassManager);
auto end = std::chrono::high_resolution_clock::now();
if (FLAGS_cinn_debug) {
  auto duration = std::chrono::duration_cast<std::chrono::seconds>(end - start);
  LOG(INFO) << "Time of lowering and compiling program: ***** [ "
            << duration.count() << " ] ***** seconds.";
}
```

Additionally, the pipeline tracks program compression through operation count:
- Records original operation count before passes
- Records final operation count after lowering
- Computes compression ratio: `new_num_ops / origin_num_ops`

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:370-385]()

---

