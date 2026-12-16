<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Peephole Optimizations · fetched 2026-11-16 -->

# Peephole Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/optimization_passes/const_derefs.py](angr/analyses/decompiler/optimization_passes/const_derefs.py)
- [angr/analyses/decompiler/peephole_optimizations/__init__.py](angr/analyses/decompiler/peephole_optimizations/__init__.py)
- [angr/analyses/decompiler/peephole_optimizations/a_sub_a_sub_n.py](angr/analyses/decompiler/peephole_optimizations/a_sub_a_sub_n.py)
- [angr/analyses/decompiler/peephole_optimizations/base.py](angr/analyses/decompiler/peephole_optimizations/base.py)
- [angr/analyses/decompiler/peephole_optimizations/bitwise_inserts.py](angr/analyses/decompiler/peephole_optimizations/bitwise_inserts.py)
- [angr/analyses/decompiler/peephole_optimizations/bool_expr_xor_1.py](angr/analyses/decompiler/peephole_optimizations/bool_expr_xor_1.py)
- [angr/analyses/decompiler/peephole_optimizations/cas_intrinsics.py](angr/analyses/decompiler/peephole_optimizations/cas_intrinsics.py)
- [angr/analyses/decompiler/peephole_optimizations/coalesce_same_cascading_ifs.py](angr/analyses/decompiler/peephole_optimizations/coalesce_same_cascading_ifs.py)
- [angr/analyses/decompiler/peephole_optimizations/constant_derefs.py](angr/analyses/decompiler/peephole_optimizations/constant_derefs.py)
- [angr/analyses/decompiler/peephole_optimizations/conv_shl_shr.py](angr/analyses/decompiler/peephole_optimizations/conv_shl_shr.py)
- [angr/analyses/decompiler/peephole_optimizations/eager_eval.py](angr/analyses/decompiler/peephole_optimizations/eager_eval.py)
- [angr/analyses/decompiler/peephole_optimizations/one_sub_bool.py](angr/analyses/decompiler/peephole_optimizations/one_sub_bool.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_cascading_conversions.py](angr/analyses/decompiler/peephole_optimizations/remove_cascading_conversions.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_empty_if_body.py](angr/analyses/decompiler/peephole_optimizations/remove_empty_if_body.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_conversions.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_conversions.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_nots.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_nots.py)
- [angr/analyses/decompiler/peephole_optimizations/remove_redundant_shifts.py](angr/analyses/decompiler/peephole_optimizations/remove_redundant_shifts.py)
- [angr/analyses/decompiler/peephole_optimizations/rewrite_mips_gp_loads.py](angr/analyses/decompiler/peephole_optimizations/rewrite_mips_gp_loads.py)
- [angr/analyses/decompiler/peephole_optimizations/sar_to_signed_div.py](angr/analyses/decompiler/peephole_optimizations/sar_to_signed_div.py)
- [angr/analyses/decompiler/peephole_optimizations/simplify_pc_relative_loads.py](angr/analyses/decompiler/peephole_optimizations/simplify_pc_relative_loads.py)
- [angr/analyses/decompiler/peephole_optimizations/single_bit_cond_to_boolexpr.py](angr/analyses/decompiler/peephole_optimizations/single_bit_cond_to_boolexpr.py)
- [angr/rustylib/ailment.pyi](angr/rustylib/ailment.pyi)
- [tests/ailment/test_hash_eq_contract.py](tests/ailment/test_hash_eq_contract.py)
- [tests/analyses/decompiler/test_cas_rewriting.py](tests/analyses/decompiler/test_cas_rewriting.py)
- [tests/analyses/decompiler/test_cfguard_dispatch.py](tests/analyses/decompiler/test_cfguard_dispatch.py)
- [tests/analyses/decompiler/test_condition_processor.py](tests/analyses/decompiler/test_condition_processor.py)
- [tests/analyses/decompiler/test_decompilation_notes.py](tests/analyses/decompiler/test_decompilation_notes.py)
- [tests/analyses/decompiler/test_dephication_rewriting.py](tests/analyses/decompiler/test_dephication_rewriting.py)
- [tests/analyses/decompiler/test_head_controlled_loops.py](tests/analyses/decompiler/test_head_controlled_loops.py)
- [tests/analyses/decompiler/test_mips.py](tests/analyses/decompiler/test_mips.py)
- [tests/analyses/decompiler/test_mips_gp_setting_simplifier.py](tests/analyses/decompiler/test_mips_gp_setting_simplifier.py)
- [tests/analyses/decompiler/test_peephole_optimizations.py](tests/analyses/decompiler/test_peephole_optimizations.py)
- [tests/analyses/decompiler/test_peephole_wcscpy.py](tests/analyses/decompiler/test_peephole_wcscpy.py)
- [tests/analyses/decompiler/test_propagator_rules.py](tests/analyses/decompiler/test_propagator_rules.py)
- [tests/analyses/test_string_obf_finder.py](tests/analyses/test_string_obf_finder.py)

</details>



Peephole optimizations in angr's decompiler are a set of small, local rewrite rules applied to AIL (Angr Intermediate Language) expressions and statements. Their purpose is to simplify and canonicalize the AIL representation, making it more readable and amenable to further, more complex optimization passes. These optimizations operate on a "peephole" view, meaning they typically look at a very small window of code (one expression, one statement, or a few adjacent statements) to identify and apply rewrite patterns.

The framework provides a structured way to define and apply these rules, categorizing them into expression-level, statement-level, and multi-statement-level optimizations.

## Peephole Optimization Framework

The peephole optimization framework is built around a set of base classes that define the interface for different types of optimizations. All peephole optimizations inherit from one of these base classes:
- `PeepholeOptimizationExprBase` [angr/analyses/decompiler/peephole_optimizations/base.py:119-161]() for expression-level rewrites.
- `PeepholeOptimizationStmtBase` [angr/analyses/decompiler/peephole_optimizations/base.py:16-65]() for single statement-level rewrites.
- `PeepholeOptimizationMultiStmtBase` [angr/analyses/decompiler/peephole_optimizations/base.py:70-113]() for rewrites involving multiple adjacent statements.

Each optimization class defines:
- `NAME`: A human-readable name for the optimization.
- `DESCRIPTION`: A brief explanation of what the optimization does.
- `expr_classes` or `stmt_classes`: A tuple of AIL expression or statement types that this optimization is interested in. This allows the framework to efficiently dispatch optimizations only to relevant AIL constructs.
- `optimize()`: The core method where the rewrite logic resides. It takes the AIL construct (expression or statement(s)) as input and returns a new, optimized AIL construct, or `None` if no optimization was applied.

The `fixpoint_reached` attribute [angr/analyses/decompiler/peephole_optimizations/base.py:28-28]() in `PeepholeOptimizationStmtBase` and `PeepholeOptimizationExprBase` is used to control the iteration of optimizations. If an optimization modifies a statement or expression, it can set `fixpoint_reached` to `False` to signal that the optimization pass should re-evaluate the modified code, as new optimization opportunities might have arisen.

### Data Flow and Key Components

The peephole optimizations are typically applied as part of the `Clinic` analysis, which is the staged transformation pipeline for AIL in the decompiler. They are usually run after SSA transformation and propagation, but before control flow structuring.

The `BlockSimplifier` [angr/analyses/decompiler/block_simplifier.py]() is a key component that orchestrates the application of peephole optimizations within a single AIL block. It iterates over statements and expressions within the block, applying the registered peephole optimizations until a fixpoint is reached (i.e., no more optimizations can be applied).

```mermaid
graph TD
    subgraph "Decompilation Pipeline (Clinic)"
        A[SSA Transformation] --> B(Propagation and Simplification)
        B --> C{Peephole Optimization Application}
        C --> D[Control Flow Structuring]
    end

    subgraph "Peephole Optimization Application"
        C --> C1[AIL Block]
        C1 -- Iterate Statements --> C2[Statement]
        C2 -- Apply Stmt/Multi-Stmt Opts --> C3{Statement Modified?}
        C3 -- Yes, reset fixpoint --> C2
        C3 -- No --> C4[Expression]
        C4 -- Apply Expr Opts --> C5{Expression Modified?}
        C5 -- Yes, reset fixpoint --> C2
        C5 -- No --> C6[Next Statement/Expression]
        C6 -- All processed, fixpoint reached --> C_end
    end

    subgraph "Peephole Optimization Classes"
        P1["PeepholeOptimizationExprBase"]
        P2["PeepholeOptimizationStmtBase"]
        P3["PeepholeOptimizationMultiStmtBase"]
    end

    C2 -- "Uses" --> P2
    C2 -- "Uses" --> P3
    C4 -- "Uses" --> P1

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style C3 fill:#f9f,stroke:#333,stroke-width:2px
    style C4 fill:#f9f,stroke:#333,stroke-width:2px
    style C5 fill:#f9f,stroke:#333,stroke-width:2px
    style C6 fill:#f9f,stroke:#333,stroke-width:2px
    style C_end fill:#f9f,stroke:#333,stroke-width:2px
```
**Title: Peephole Optimization Integration and Workflow**
Sources: [angr/analyses/decompiler/peephole_optimizations/base.py](), [angr/analyses/decompiler/block_simplifier.py]()

The `angr.ailment.manager.Manager` [angr/rustylib/ailment.pyi:12-12]() is passed to each optimizer instance. This manager is responsible for allocating unique atom IDs for newly created AIL expressions and statements, ensuring consistency across the AIL representation.

### Example: `EagerEvaluation`

The `EagerEvaluation` [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:12-13]() optimization is an example of an expression-level peephole optimization. It aims to eagerly evaluate constant expressions and simplify certain arithmetic patterns.

```python
# angr/analyses/decompiler/peephole_optimizations/eager_eval.py
class EagerEvaluation(PeepholeOptimizationExprBase):
    # ...
    def optimize(self, expr, **kwargs):  # type: ignore
        if isinstance(expr, BinaryOp):
            return self._optimize_binaryop(expr)
        if isinstance(expr, Convert):
            return self._optimize_convert(expr)
        # ...
        return None

    @staticmethod
    def _optimize_binaryop(expr: BinaryOp):
        # ...
        if expr.op == "Add":
            op0, op1 = expr.operands
            if (
                isinstance(op0, Const)
                and isinstance(op0.value, int)
                and isinstance(op1, Const)
                and isinstance(op1.value, int)
            ):
                # const + const ==> const
                mask = (1 << expr.bits) - 1
                return Const(expr.idx, (op0.value + op1.value) & mask, expr.bits, **expr.tags)
            # ...
        # ...
```
Sources: [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:12-20]()

This optimizer checks for `BinaryOp` expressions. If both operands of an "Add" operation are constants, it evaluates the addition and replaces the `BinaryOp` with a single `Const` expression. It also handles other simplifications like `x + 0 => x` [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:75-76]() and `x + x => 2 * x` [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:97-100]().

The `EagerEvaluation` also includes optimizations for `ITE` (If-Then-Else) expressions, such as `ITE(0, a, b) -> b` and `ITE(cond, 2, 2) -> 2` [tests/analyses/decompiler/test_peephole_optimizations.py:113-126]().

## Catalog of Peephole Optimizations

The `angr/analyses/decompiler/peephole_optimizations/__init__.py` [angr/analyses/decompiler/peephole_optimizations/__init__.py:5-64]() file lists all available peephole optimizations. These are categorized into expression-level (`EXPR_OPTS`), statement-level (`STMT_OPTS`), and multi-statement-level (`MULTI_STMT_OPTS`) optimizations.

```mermaid
graph TD
    subgraph "Peephole Optimization Categories"
        A[ALL_PEEPHOLE_OPTS] --> B(EXPR_OPTS)
        A --> C(STMT_OPTS)
        A --> D(MULTI_STMT_OPTS)
    end

    subgraph "Example Expression Optimizations"
        B --> E1["EagerEvaluation"]
        B --> E2["ConstantDereferences"]
        B --> E3["RemoveRedundantBitmasks"]
        B --> E4["RemoveRedundantConversions"]
        B --> E5["SarToSignedDiv"]
        B --> E6["SimplifyPcRelativeLoads"]
    end

    subgraph "Example Multi-Statement Optimizations"
        D --> M1["CASIntrinsics"]
        D --> M2["CoalesceSameCascadingIfs"]
        D --> M3["RemoveEmptyIfBody"]
    end

    subgraph "Example Statement Optimizations"
        C --> S1["RemoveCxxDestructorCalls"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
```
**Title: Peephole Optimization Categorization**
Sources: [angr/analyses/decompiler/peephole_optimizations/__init__.py:66-136]()

Here's a selection of notable peephole optimizations:

### Expression-level Optimizations

These optimizations operate on individual AIL expressions.

*   **`EagerEvaluation`** [angr/analyses/decompiler/peephole_optimizations/eager_eval.py:12-13](): Evaluates constant expressions (e.g., `1 + 2` becomes `3`), simplifies `ITE` expressions with constant conditions, and performs algebraic simplifications like `x + 0 => x` or `x + x => 2 * x`. It also handles cancellation in `Mul`/`Div` operations for integers [tests/analyses/decompiler/test_peephole_optimizations.py:156-161]().
*   **`ConstantDereferences`** [angr/analyses/decompiler/peephole_optimizations/constant_derefs.py:10-11](): Replaces `Load` expressions from constant addresses in read-only memory regions with the actual constant value. For example, `*(0x4000)` might become `0x1234` if `0x4000` contains `0x1234` and is read-only. This is tested in [tests/analyses/decompiler/test_peephole_optimizations.py:51-71]().
*   **`RemoveRedundantBitmasks`** [angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py:17-18](): Simplifies `And` operations where the mask is redundant (e.g., `(expr & 0xFFFFFFFF) => expr` for a 32-bit expression) or when a mask is applied to an already masked value. It also optimizes `Insert` and `Extract` operations involving bitmasks [angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py:38-119]().
*   **`RemoveRedundantConversions`** [angr/analyses/decompiler/peephole_optimizations/remove_redundant_conversions.py:10-11](): Removes or rewrites `Convert` expressions that are unnecessary or can be simplified, especially around binary operators. For example, `Conv(32->64, expr) & 0xFFFFFFFF` might be simplified to `Conv(32->64, expr & 0xFFFFFFFF)` [angr/analyses/decompiler/peephole_optimizations/remove_redundant_conversions.py:25-47]().
*   **`SarToSignedDiv`** [angr/analyses/decompiler/peephole_optimizations/sar_to_signed_div.py](): Rewrites arithmetic right shifts (`Sar`) into signed division operations when appropriate.
*   **`SimplifyPcRelativeLoads`** [angr/analyses/decompiler/peephole_optimizations/simplify_pc_relative_loads.py](): Simplifies PC-relative load expressions, common in position-independent code.
*   **`RemoveRedundantShifts`** [angr/analyses/decompiler/peephole_optimizations/remove_redundant_shifts.py](): Eliminates shifts that cancel each other out or are otherwise redundant.
*   **`ShlToMul`** [angr/analyses/decompiler/peephole_optimizations/shl_to_mul.py](): Converts left shifts (`Shl`) into multiplication operations when the shift amount is a constant power of two.
*   **`Bswap`** [angr/analyses/decompiler/peephole_optimizations/bswap.py](): Identifies and replaces sequences of bitwise operations that implement a byte swap with a `Bswap` expression.
*   **`ConcatSimplifier`** [angr/analyses/decompiler/peephole_optimizations/concat_simplifier.py](): Simplifies `Concat` expressions, especially when one of the operands is a constant zero or a conversion.

### Statement-level Optimizations

These optimizations operate on individual AIL statements.

*   **`RemoveCxxDestructorCalls`** [angr/analyses/decompiler/peephole_optimizations/remove_cxx_destructor_calls.py](): Removes calls to C++ destructors that are often compiler-generated boilerplate and not semantically relevant for decompilation.

### Multi-statement-level Optimizations

These optimizations analyze and rewrite sequences of AIL statements.

*   **`CASIntrinsics`** [angr/analyses/decompiler/peephole_optimizations/cas_intrinsics.py:40-64](): Rewrites sequences of `CAS` (Compare-And-Swap) statements and conditional jumps into intrinsic calls (e.g., `InterlockedExchange`, `InterlockedCompareExchange`) for atomic operations. This is crucial for correctly representing concurrency primitives.
*   **`CoalesceSameCascadingIfs`** [angr/analyses/decompiler/peephole_optimizations/coalesce_same_cascading_ifs.py](): Merges multiple `If` statements that have the same condition and are cascaded.
*   **`RemoveEmptyIfBody`** [angr/analyses/decompiler/peephole_optimizations/remove_empty_if_body.py](): Removes `If` statements where both the `iftrue` and `iffalse` branches are empty or contain no meaningful operations.

The full list of peephole optimizations can be found in `angr/analyses/decompiler/peephole_optimizations/__init__.py` [angr/analyses/decompiler/peephole_optimizations/__init__.py:66-126](). Each entry in `ALL_PEEPHOLE_OPTS` corresponds to a specific optimization class.

Sources:
[angr/analyses/decompiler/peephole_optimizations/__init__.py:5-64]()
[angr/analyses/decompiler/peephole_optimizations/__init__.py:66-136]()
[angr/analyses/decompiler/peephole_optimizations/base.py:16-65]()
[angr/analyses/decompiler/peephole_optimizations/base.py:70-113]()
[angr/analyses/decompiler/peephole_optimizations/base.py:119-161]()
[angr/analyses/decompiler/peephole_optimizations/cas_intrinsics.py:40-64]()
[angr/analyses/decompiler/peephole_optimizations/concat_simplifier.py]()
[angr/analyses/decompiler/peephole_optimizations/constant_derefs.py:10-11]()
[angr/analyses/decompiler/peephole_optimizations/eager_eval.py:12-13]()
[angr/analyses/decompiler/peephole_optimizations/eager_eval.py:20-20]()
[angr/analyses/decompiler/peephole_optimizations/eager_eval.py:75-76]()
[angr/analyses/decompiler/peephole_optimizations/eager_eval.py:97-100]()
[angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py:17-18]()
[angr/analyses/decompiler/peephole_optimizations/remove_redundant_bitmasks.py:38-119]()
[angr/analyses/decompiler/peephole_optimizations/remove_redundant_conversions.py:10-11]()
[angr/analyses/decompiler/peephole_optimizations/remove_redundant_conversions.py:25-47]()
[angr/analyses/decompiler/peephole_optimizations/remove_redundant_shifts.py]()
[angr/analyses/decompiler/peephole_optimizations/sar_to_signed_div.py]()
[angr/analyses/decompiler/peephole_optimizations/shl_to_mul.py]()
[angr/analyses/decompiler/peephole_optimizations/simplify_pc_relative_loads.py]()
[angr/rustylib/ailment.pyi:12-12]()
[tests/analyses/decompiler/test_peephole_optimizations.py:51-71]()
[tests/analyses/decompiler/test_peephole_optimizations.py:113-126]()
[tests/analyses/decompiler/test_peephole_optimizations.py:156-161]()

---

