<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · extra page Relax Analysis and Well-Formedness · fetched 2026-11-19 -->

# Relax Analysis and Well-Formedness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tvm/relax/analysis.h](include/tvm/relax/analysis.h)
- [include/tvm/relax/binding_rewrite.h](include/tvm/relax/binding_rewrite.h)
- [python/tvm/relax/analysis/__init__.py](python/tvm/relax/analysis/__init__.py)
- [python/tvm/relax/analysis/analysis.py](python/tvm/relax/analysis/analysis.py)
- [python/tvm/relax/ir/instrument.py](python/tvm/relax/ir/instrument.py)
- [python/tvm/relax/training/setup_trainer.py](python/tvm/relax/training/setup_trainer.py)
- [src/relax/analysis/analysis.cc](src/relax/analysis/analysis.cc)
- [src/relax/analysis/tir_op_pattern_kind.cc](src/relax/analysis/tir_op_pattern_kind.cc)
- [src/relax/analysis/udchain.cc](src/relax/analysis/udchain.cc)
- [src/relax/analysis/well_formed.cc](src/relax/analysis/well_formed.cc)
- [src/relax/ir/binding_rewrite.cc](src/relax/ir/binding_rewrite.cc)
- [src/relax/transform/annotate_tir_op_pattern.cc](src/relax/transform/annotate_tir_op_pattern.cc)
- [src/relax/transform/fold_constant.cc](src/relax/transform/fold_constant.cc)
- [src/relax/transform/kill_after_last_use.cc](src/relax/transform/kill_after_last_use.cc)
- [src/relax/transform/lambda_lift.cc](src/relax/transform/lambda_lift.cc)
- [src/relax/transform/rewrite_dataflow_reshape.cc](src/relax/transform/rewrite_dataflow_reshape.cc)
- [src/runtime/extra/contrib/vllm/cache_kernels.cu](src/runtime/extra/contrib/vllm/cache_kernels.cu)
- [tests/python/relax/test_analysis.py](tests/python/relax/test_analysis.py)
- [tests/python/relax/test_analysis_well_formed.py](tests/python/relax/test_analysis_well_formed.py)
- [tests/python/relax/test_kill_after_last_use.py](tests/python/relax/test_kill_after_last_use.py)
- [tests/python/relax/test_transform_annotate_tir_op_pattern.py](tests/python/relax/test_transform_annotate_tir_op_pattern.py)
- [tests/python/relax/test_transform_fold_constant.py](tests/python/relax/test_transform_fold_constant.py)
- [tests/python/relax/test_transform_lambda_lift.py](tests/python/relax/test_transform_lambda_lift.py)
- [tests/python/relax/test_transform_legalize_ops_create_datatype.py](tests/python/relax/test_transform_legalize_ops_create_datatype.py)
- [tests/python/relax/test_transform_normalize_global_var.py](tests/python/relax/test_transform_normalize_global_var.py)
- [tests/python/relax/test_transform_operator_specific_normalization.py](tests/python/relax/test_transform_operator_specific_normalization.py)
- [tests/python/relax/test_transform_rewrite_dataflow_reshape.py](tests/python/relax/test_transform_rewrite_dataflow_reshape.py)

</details>



## Purpose and Scope

The Relax analysis infrastructure provides a suite of static analysis utilities and validation passes for the Relax graph intermediate representation (IR) and its associated TensorIR (TIR) blocks. This page documents the core analysis tools implemented in the codebase: structural well-formedness checking, use-def (UD) chain analysis, variable-to-value tracking, TIR operator pattern kind annotation, and structural equality utilities. These components ensure that Relax IR modules conform to Administrative Normal Form (ANF), respect scoping rules, and expose structural metadata required by optimization and code generation passes.

Sources: `src/relax/analysis/well_formed.cc` [src/relax/analysis/well_formed.cc:20-65](), `include/tvm/relax/analysis.h` [include/tvm/relax/analysis.h:20-35]()

---

## 1. Well-Formedness Checking (`check_well_formed`)

The well-formedness check validates that a Relax `IRModule` or `Function` adheres to all structural, typing, scoping, and Administrative Normal Form (ANF) invariants. It is implemented by the `WellFormedChecker` visitor class in `src/relax/analysis/well_formed.cc` [src/relax/analysis/well_formed.cc:94-118]().

### Core Validation Rules

The checker enforces a strict set of invariants, throwing an `ffi::Error` on the first violation with an attached error context pointing to the offending node:
1. **Type Population**: Every expression must have its `ty` field populated when `check_ty` is enabled (`src/relax/analysis/well_formed.cc:28-29`()).
2. **Global Variable Uniqueness & Resolution**: `GlobalVar` nodes must be defined before use and have unique names across the `IRModule` (`src/relax/analysis/well_formed.cc:30-31`()).
3. **Global Symbol Consistency**: When a function has both a `GlobalVar` and a `global_symbol` attribute, their names must match (`src/relax/analysis/well_formed.cc:32-33`()).
4. **Parameter Uniqueness**: Variables cannot be reused as parameters across different functions in the same `IRModule` (`src/relax/analysis/well_formed.cc:34`()).
5. **Lexical Scoping**: Variables (including those in type/shape positions) must be defined before use and defined exactly once (`src/relax/analysis/well_formed.cc:35-36`()).
6. **Dataflow Block Constraints**: `DataflowVar` definitions cannot occur outside a `DataflowBlock` (`src/relax/analysis/well_formed.cc:37`()), nor can `DataflowVar` instances be used outside their enclosing block or across normal binding blocks (`tests/python/relax/test_analysis_well_formed.py:97-116`()). Furthermore, `DataflowBlocks` cannot contain `IfExpr` nodes or impure operations (`src/relax/analysis/well_formed.cc:58-60`()).
7. **Administrative Normal Form (ANF)**: Complex expressions cannot be nested. Only leaf expressions (`Var`, `DataflowVar`, `GlobalVar`, `GenericConst`, `ShapeExpr`, `Op`, `Tuple`) may appear as arguments to calls, tuple fields, or conditional predicates (`src/relax/analysis/well_formed.cc:42-55`()).

```mermaid
graph TD
    sub5["IRModule/Function Input"] --> check["WellFormedChecker::Check"]
    check --> rule1["Type Field Verification"]
    check --> rule2["GlobalVar & Scope Verification"]
    check --> rule3["ANF Flattening Verification"]
    check --> rule4["Dataflow Purity Checks"]
    rule1 --> pass["Well-Formed (Returns Normal)"]
    rule2 --> pass
    rule3 --> pass
    rule4 --> pass
    rule3 -->|"Nesting Violation"| err["Throw ffi::Error"]
    rule4 -->|"Impure in Dataflow"| err
```
*Diagram 1: Well-Formedness checking data flow mapping high-level validation rules to the C++ verification visitor pipeline.*

Sources: `src/relax/analysis/well_formed.cc` [src/relax/analysis/well_formed.cc:20-118](), `tests/python/relax/test_analysis_well_formed.py` [tests/python/relax/test_analysis_well_formed.py:50-116]()

---

## 2. Use-Def Chains and Variable Usage Analysis

Use-def (UD) chain analysis tracks how variables are produced and consumed across expressions and dataflow blocks. It provides downstream analyses and transformation passes with downstream usage lists and bound expressions.

### Key Functions and Data Structures

- `UDChain::Collect(const Expr& expr)`: Traverses an expression to construct a `VarUsageInfo` structure containing bound values, downstream variable use-def maps, and module/block outputs (`src/relax/analysis/udchain.cc:44-56`()).
- `FunctionUseDef(const Expr& fn)`: Extracts downstream usage mappings and function outputs for a Relax function (`src/relax/analysis/udchain.cc:115-118`()).
- `DataflowBlockUseDef(const DataflowBlock& dfb)`: Computes the use-def mapping restricted to a single dataflow block (`src/relax/analysis/udchain.cc:120-123`()).
- `GetUsedVars(const Expr& expr)`: Collects all variable references within an expression, omitting dependent types if requested (`src/relax/analysis/udchain.cc:141-150`()).

| Analysis Function | Return Type | Description |
| :--- | :--- | :--- |
| `udchain(dfb)` | `Dict[Var, List[Var]]` | Maps each variable to the list of subsequent variable bindings consuming it (`tests/python/relax/test_analysis.py:46-65`()). |
| `used_vars(expr)` | `Set[Var]` | Returns all variables referenced within an expression (`tests/python/relax/test_analysis.py:76-86`()). |
| `remove_all_unused` | `Function` | Eliminates bindings whose variables are never used and lack side effects (`tests/python/relax/test_analysis.py:88-118`()). |

Sources: `include/tvm/relax/analysis.h` [include/tvm/relax/analysis.h:20-35](), `src/relax/analysis/udchain.cc` [src/relax/analysis/udchain.cc:42-150](), `tests/python/relax/test_analysis.py` [tests/python/relax/test_analysis.py:46-65]()

---

## 3. Variable-to-Value Mapping (`var2value`)

The mapping between Relax variables and their defining expressions is maintained during traversal via binding collection passes. 

- **`bound_values` Map**: Within `UDChain`, every `VarBinding` populates the `bound_values` dictionary mapping the bound `Var` to its right-hand-side `Expr` (`src/relax/analysis/udchain.cc:67-70`()).
- **`name_to_binding`**: Exposes Python-side mapping utilities to look up binding declarations by name within a scope (`tests/python/relax/test_analysis.py:26-36`()).

Sources: `src/relax/analysis/udchain.cc` [src/relax/analysis/udchain.cc:67-76](), `python/tvm/relax/analysis/analysis.py` [python/tvm/relax/analysis/analysis.py:20-36]()

---

## 4. TIR Op Pattern Kind Annotation

During operator fusion and scheduling lowerings, Relax analyzes S-TIR blocks to classify their computation patterns (`OpPatternKind`). The `PatternKindAnalyzer` visitor inspects tensor loads, tensor stores, block iterators, and loop bodies in `src/relax/analysis/tir_op_pattern_kind.cc` [src/relax/analysis/tir_op_pattern_kind.cc:42-169]().

### Pattern Classification Categories

| Pattern Kind | Enum Symbol | Description |
| :--- | :--- | :--- |
| **Injective** | `kInjective` | 1-to-1 element mapping where output indices map directly to input indices (e.g., `reshape`, `cast`) (`src/relax/analysis/tir_op_pattern_kind.cc:115-116`()). |
| **Elementwise** | `kElemWise` | Identical index access across all inputs and outputs (`src/relax/analysis/tir_op_pattern_kind.cc:110-111`()). |
| **Broadcast** | `kBroadcast` | Operations expanding dimensions without altering core coordinate mappings (`src/relax/analysis/tir_op_pattern_kind.cc:113-114`()). |
| **Commutative Reduction** | `kCommReduce` | Reduction loops over reduction axes (e.g., `sum`, `max`) (`src/relax/analysis/tir_op_pattern_kind.cc:139-164`()). |
| **Output-Fusable** | `kOutEWiseFusable` | Fusable patterns combining reductions with elementwise tails (e.g., `matmul`, `softmax` via reduction + injective) (`src/relax/analysis/tir_op_pattern_kind.cc:130-134`()). |
| **Opaque** | `kOpaque` | Complex or arbitrary memory access patterns that cannot be fused automatically (`src/relax/analysis/tir_op_pattern_kind.cc:66-68`()). |

```mermaid
graph TD
    sub6["tirx::Function Input"] --> analyzer["PatternKindAnalyzer"]
    analyzer --> visitBlock["Visit_(const s_tir::SBlockObj*)"]
    visitBlock --> checkStore["Inspect TensorStore / Reads / Writes"]
    checkStore --> checkIndex["Analyze Load/Store Index Patterns"]
    checkIndex -->|"Elemwise / Injective"| setInjective["Classify kElemWise / kInjective"]
    checkIndex -->|"Reduction Axes"| checkReduce["Check CommReduce & FMA"]
    checkReduce -->|"FMA / Matmul"| setFusable["Classify kOutEWiseFusable"]
    checkReduce -->|"Pure Reduce"| setReduce["Classify kCommReduce"]
    checkIndex -->|"Complex / Multiple Stores"| setOpaque["Classify kOpaque"]
```
*Diagram 2: TIR operator pattern kind annotation pipeline mapping S-TIR function structures to compiler-recognized optimization patterns.*

Sources: `src/relax/analysis/tir_op_pattern_kind.cc` [src/relax/analysis/tir_op_pattern_kind.cc:42-169]()

---

## 5. Structural Equality and Type Analysis

Relax leverages TVM's core infrastructure for structural comparison and type derivation:
- **Structural Equality (`ffi::StructuralEqual`)**: Compares IR nodes recursively, ignoring cosmetic naming differences while enforcing identical AST structure. Used extensively in test verification (`tests/python/relax/test_analysis.py:117`()).
- **Shape Expression Analysis (`CanProveShapeEqual`)**: Utilizes symbolic analyzers (`sym::Analyzer`) to evaluate whether two symbolic shape expressions or arrays are equivalent under current scope constraints (`include/tvm/relax/analysis.h:58-72`()).
- **Type Erase (`EraseToWellDefined`)**: Erases type dependencies on variables not defined in a target scope, preventing scoping violations when returning types across function or block boundaries (`include/tvm/relax/analysis.h:114-162`()).

Sources: `include/tvm/relax/analysis.h` [include/tvm/relax/analysis.h:58-162](), `tests/python/relax/test_analysis.py` [tests/python/relax/test_analysis.py:117]()

---

