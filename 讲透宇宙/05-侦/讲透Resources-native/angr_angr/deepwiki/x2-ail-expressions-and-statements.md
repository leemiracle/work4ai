<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page AIL Expressions and Statements · fetched 2026-11-16 -->

# AIL Expressions and Statements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ailment/__init__.py](angr/ailment/__init__.py)
- [angr/ailment/block.py](angr/ailment/block.py)
- [angr/ailment/block_walker.py](angr/ailment/block_walker.py)
- [angr/ailment/constant.py](angr/ailment/constant.py)
- [angr/ailment/converter_common.py](angr/ailment/converter_common.py)
- [angr/ailment/converter_pcode.py](angr/ailment/converter_pcode.py)
- [angr/ailment/converter_vex.py](angr/ailment/converter_vex.py)
- [angr/ailment/expression.py](angr/ailment/expression.py)
- [angr/ailment/manager.py](angr/ailment/manager.py)
- [angr/ailment/statement.py](angr/ailment/statement.py)
- [angr/ailment/tagged_object.py](angr/ailment/tagged_object.py)
- [angr/ailment/utils.py](angr/ailment/utils.py)
- [angr/analyses/decompiler/optimization_passes/determine_load_sizes.py](angr/analyses/decompiler/optimization_passes/determine_load_sizes.py)
- [native/angr/src/ailment/ail_expr.rs](native/angr/src/ailment/ail_expr.rs)
- [native/angr/src/ailment/ail_stmt.rs](native/angr/src/ailment/ail_stmt.rs)
- [native/angr/src/ailment/block.rs](native/angr/src/ailment/block.rs)
- [native/angr/src/ailment/const_value.rs](native/angr/src/ailment/const_value.rs)
- [native/angr/src/ailment/convert_vex.rs](native/angr/src/ailment/convert_vex.rs)
- [native/angr/src/ailment/manager.rs](native/angr/src/ailment/manager.rs)
- [native/angr/src/ailment/mod.rs](native/angr/src/ailment/mod.rs)
- [native/angr/src/ailment/tags.rs](native/angr/src/ailment/tags.rs)
- [native/angr/src/automaton/python_bindings.rs](native/angr/src/automaton/python_bindings.rs)
- [tests/ailment/test_expression.py](tests/ailment/test_expression.py)
- [tests/ailment/test_irsb.py](tests/ailment/test_irsb.py)
- [tests/ailment/test_statement_markers.py](tests/ailment/test_statement_markers.py)
- [tests/ailment/test_utils.py](tests/ailment/test_utils.py)

</details>



This page provides detailed documentation of the expression and statement types in AIL (Angr Intermediate Language). AIL expressions represent computations and values, while statements represent operations with side effects. Together, they form the core representation used throughout the decompilation pipeline.

For information about converting IR to AIL, see [IR Conversion to AIL](6.2.2). For information about traversing and transforming AIL, see [AIL Block Walker](6.2.3). For the overall AIL architecture, see [AIL: Angr Intermediate Language](6.2).

## Expression and Statement Base Classes

AIL uses a hierarchical class structure rooted in two base classes: `Expression` for values and computations, and `Statement` for operations with side effects. Both inherit from `TaggedObject` which provides metadata storage.

### Class Hierarchy Overview

```mermaid
graph TB
    TaggedObject["TaggedObject<br/>Base for all AIL objects<br/>Provides idx and tags"]
    
    Expression["Expression<br/>Base class for all expressions<br/>Has bits and depth"]
    Statement["Statement<br/>Base class for all statements<br/>Abstract base"]
    
    Atom["Atom<br/>Leaf expressions<br/>variable, variable_offset"]
    Op["Op<br/>Operations<br/>op name"]
    
    Const["Const<br/>value, bits"]
    Tmp["Tmp<br/>tmp_idx, bits"]
    Register["Register<br/>reg_offset, bits"]
    VirtualVariable["VirtualVariable<br/>varid, category, oident"]
    Phi["Phi<br/>src_and_vvars"]
    
    UnaryOp["UnaryOp<br/>op, operand"]
    BinaryOp["BinaryOp<br/>op, operands"]
    Convert["Convert<br/>from_bits, to_bits, is_signed"]
    Reinterpret["Reinterpret<br/>from_type, to_type"]
    Load["Load<br/>addr, size, endness"]
    ITE["ITE<br/>cond, iftrue, iffalse"]
    
    Assignment["Assignment<br/>dst, src"]
    Store["Store<br/>addr, data, size"]
    Jump["Jump<br/>target"]
    ConditionalJump["ConditionalJump<br/>condition, true_target, false_target"]
    Call["Call<br/>target, args, ret_expr"]
    Return["Return<br/>ret_exprs"]
    
    TaggedObject --> Expression
    TaggedObject --> Statement
    
    Expression --> Atom
    Expression --> Op
    Expression --> Load
    Expression --> ITE
    Expression --> Call
    
    Atom --> Const
    Atom --> Tmp
    Atom --> Register
    Atom --> VirtualVariable
    Atom --> Phi
    
    Op --> UnaryOp
    Op --> BinaryOp
    
    UnaryOp --> Convert
    UnaryOp --> Reinterpret
    
    Statement --> Assignment
    Statement --> Store
    Statement --> Jump
    Statement --> ConditionalJump
    Statement --> Return
```

**Sources:** [angr/ailment/expression.py:21-82](), [angr/ailment/statement.py:15-53](), [angr/ailment/tagged_object.py:41-70]()

### TaggedObject Base Class

All AIL expressions and statements inherit from `TaggedObject`, which provides:

| Property | Type | Description |
|----------|------|-------------|
| `idx` | `int \| None` | Unique identifier within a block |
| `tags` | `TagDict` | Typed dictionary of metadata (e.g., `ins_addr`, `vex_stmt_idx`) |
| `_cached_hash` | `int` | Cached hash value |

The `TaggedObject` class implements custom `__hash__()` and provides a base for structural comparison methods. Tags are defined in `TagDict` and include architectural context like `reg_name` or `vex_block_addr`.

**Sources:** [angr/ailment/tagged_object.py:15-60]()

## Atomic Expressions

Atomic expressions are leaf nodes in the expression tree. They represent basic values and variables without sub-expressions.

### Const: Constant Values

```python
Const(idx, value, bits, **tags)
```

Represents compile-time constant values:

| Field | Type | Description |
|-------|------|-------------|
| `value` | `int` | The constant value |
| `bits` | `int` | Size in bits |

The `Const` class provides `value_int` and `value_float` properties for type-safe access, and a `sign_bit` property for integer constants.

**Sources:** [angr/ailment/expression.py:137-147]()

### Tmp: Temporary Variables

```python
Tmp(idx, tmp_idx, bits, **tags)
```

Represents temporary variables from IR conversion:

| Field | Type | Description |
|-------|------|-------------|
| `tmp_idx` | `int` | Temporary index (from VEX or remapped from P-code unique space) |
| `bits` | `int` | Size in bits |

Temporaries are write-once variables that hold intermediate computation results during IR processing.

**Sources:** [angr/ailment/expression.py:149-155](), [angr/ailment/converter_vex.py:5]()

### Register: CPU Registers

```python
Register(idx, reg_offset, bits, **tags)
```

Represents architectural registers:

| Field | Type | Description |
|-------|------|-------------|
| `reg_offset` | `int` | Offset in register file |
| `bits` | `int` | Size in bits |
| `reg_name` | optional tag | Human-readable register name |

The register offset corresponds to the architecture's register file layout. During conversion, register names are looked up from `arch.translate_register_name()`.

**Sources:** [angr/ailment/expression.py:157-163](), [native/angr/src/ailment/convert_vex.rs:99-102]()

### VirtualVariable: SSA Variables

```python
VirtualVariable(idx, varid, bits, category, oident, **tags)
```

Represents SSA-form virtual variables created during decompilation:

| Field | Type | Description |
|-------|------|-------------|
| `varid` | `int` | Unique variable ID |
| `bits` | `int` | Size in bits |
| `category` | `VirtualVariableCategory` | Origin type (REGISTER, STACK, MEMORY, PARAMETER, TMP, UNKNOWN) |
| `oident` | `int \| str \| tuple \| None` | Original identifier (register offset, stack offset, etc.) |

**Sources:** [angr/ailment/expression.py:63-64](), [angr/ailment/expression.py:234-240]()

### Phi: SSA Phi Functions

```python
Phi(idx, bits, src_and_vvars, **tags)
```

Represents SSA phi functions for merging values from multiple control flow paths:

| Field | Type | Description |
|-------|------|-------------|
| `bits` | `int` | Size in bits |
| `src_and_vvars` | `list[tuple[tuple[int, int \| None], VirtualVariable \| None]]` | List of (source location, variable) pairs |

**Sources:** [angr/ailment/expression.py:53-54](), [angr/ailment/expression.py:371-377]()

## Operation Expressions

Operation expressions represent computations with one or more sub-expressions.

### UnaryOp: Unary Operations

```python
UnaryOp(idx, op, operand, bits=None, **tags)
```

Represents unary operations such as `Not`, `BitwiseNeg`, and `Neg`.

**Sources:** [angr/ailment/expression.py:51-52](), [angr/ailment/expression.py:490-496]()

### Convert: Type and Size Conversion

```python
Convert(idx, from_bits, to_bits, is_signed, operand, 
        from_type=ConvertType.Int, to_type=ConvertType.Int, rounding_mode=None, **tags)
```

Represents type conversions (integer/float) and size changes. It tracks signedness and specific types (INT vs FP). The `rounding_mode` can be either a `RoundingMode` enum or another `Expression` if it's not yet resolved to a constant.

**Sources:** [angr/ailment/expression.py:42-43](), [angr/ailment/expression.py:582-592](), [native/angr/src/ailment/ail_expr.rs:83-112]()

### BinaryOp: Binary Operations

```python
BinaryOp(idx, op, operands, signed=False, bits=None, 
         floating_point=False, rounding_mode=None, 
         vector_count=None, vector_size=None, **tags)
```

Represents binary operations including arithmetic (`Add`, `Sub`, `Mul`, `Div`), logical (`And`, `Or`, `Xor`), and comparisons (`CmpEQ`, `CmpLE`, etc.).

**Sources:** [angr/ailment/expression.py:40-41](), [angr/ailment/expression.py:710]()

### Load: Memory Access

```python
Load(idx, addr, size, endness, guard=None, alt=None, **tags)
```

Represents memory load operations with address, size, and endianness.

**Sources:** [angr/ailment/expression.py:49-50](), [angr/ailment/expression.py:710]()

### ITE: If-Then-Else Expression

```python
ITE(idx, cond, iftrue, iffalse, **tags)
```

Represents conditional expressions (ternary operator logic).

**Sources:** [angr/ailment/expression.py:36-37](), [angr/ailment/expression.py:710]()

## Statement Types

Statements represent operations with side effects. All statements inherit from the `Statement` base class and must implement `replace()`, `likes()`, `matches()`, and `copy()` methods.

### Assignment: Variable Assignment

```python
Assignment(idx, dst, src, **tags)
```

Represents assignment to a register, temporary, or virtual variable.

**Sources:** [angr/ailment/statement.py:15-16](), [angr/ailment/statement.py:82-88]()

### Store: Memory Write

```python
Store(idx, addr, data, size, endness, guard=None, **tags)
```

Represents memory store operations. It can optionally include a `guard` for conditional stores.

**Sources:** [angr/ailment/statement.py:25-26](), [angr/ailment/statement.py:106-120]()

### Jump: Unconditional Branch

```python
Jump(idx, target, target_idx=None, **tags)
```

Represents unconditional control flow transfer.

**Sources:** [angr/ailment/statement.py:19-20](), [angr/ailment/statement.py:124-129]()

### ConditionalJump: Conditional Branch

```python
ConditionalJump(idx, condition, true_target, false_target, 
                true_target_idx=None, false_target_idx=None, **tags)
```

Represents conditional control flow based on a boolean `condition`.

**Sources:** [angr/ailment/statement.py:17-18](), [angr/ailment/statement.py:131-146]()

### Call: Function Invocation

```python
Call(idx, target, calling_convention=None, prototype=None, 
     args=None, ret_expr=None, fp_ret_expr=None, bits=None, **tags)
```

Represents function calls. `Call` is unique as it is both an `Expression` and a `Statement` depending on context.

**Sources:** [angr/ailment/expression.py:38-39](), [angr/ailment/statement.py:23-24]()

### Return: Function Return

```python
Return(idx, ret_exprs, **tags)
```

Represents function return with one or more return values.

**Sources:** [angr/ailment/statement.py:21-22](), [angr/ailment/statement.py:172-178]()

## Core Methods and Operations

### Comparison Methods

| Method | Purpose | Usage |
|--------|---------|-------|
| `__eq__(self, other)` | Full equality including `idx` | Exact identity matching |
| `likes(self, other)` | Structural equality, ignores `idx` | Finding equivalent logic |
| `matches(self, other)` | Pattern matching, ignores `idx` and var IDs | Optimization template matching |

**Sources:** [native/angr/src/ailment/ail_expr.rs:108-112](), [native/angr/src/ailment/ail_stmt.rs:108-112]()

### Expression Replacement

All expressions and statements implement `replace(old_expr, new_expr)` for substitution. This is a recursive operation that returns a tuple `(bool, Self)` where the boolean indicates if a change occurred.

**Sources:** [native/angr/src/ailment/ail_expr.rs:200-201](), [native/angr/src/ailment/ail_stmt.rs:199-200]()

### Hash and Copy Operations

AIL objects use a stable hashing mechanism via `_cached_hash` to ensure consistent values across different runs and environments.

**Sources:** [angr/ailment/tagged_object.py:79-92](), [native/angr/src/ailment/ail_expr.rs:50-51]()

## Usage in Block Walker

The `AILBlockWalker` provides a generic framework for traversing AIL blocks. It uses a registry of handlers for every statement and expression type.

```mermaid
graph LR
    Walker["AILBlockWalker<br/>walk(block)"]
    StmtH["stmt_handlers<br/>Assignment, Store, Jump..."]
    ExprH["expr_handlers<br/>BinaryOp, Load, Const..."]
    
    Walker --> StmtH
    Walker --> ExprH
```

**Sources:** [angr/ailment/block_walker.py:176-230]()

### Dirty Expressions and Statements

When IR conversion encounters unsupported operations, it creates "dirty" wrappers to prevent analysis failure:
- `DirtyExpression`: Wraps complex or unknown IR expressions.
- `DirtyStatement`: Wraps a `DirtyExpression` as a standalone statement.

**Sources:** [angr/ailment/expression.py:44-45](), [angr/ailment/statement.py:18-19](), [native/angr/src/ailment/convert_vex.rs:135-138](), [native/angr/src/ailment/convert_vex.rs:207-210]()

---

