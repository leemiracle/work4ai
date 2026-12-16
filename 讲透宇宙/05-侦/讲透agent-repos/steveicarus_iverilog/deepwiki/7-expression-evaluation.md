<!-- source: DeepWiki mcp.deepwiki.com · repo steveicarus/iverilog · page 7 Expression Evaluation · fetched 2026-11-19 -->

# Expression Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dup_expr.cc](dup_expr.cc)
- [eval_tree.cc](eval_tree.cc)
- [net_expr.cc](net_expr.cc)
- [net_func_eval.cc](net_func_eval.cc)
- [t-dll-expr.cc](t-dll-expr.cc)
- [verinum.cc](verinum.cc)
- [verinum.h](verinum.h)

</details>



## Purpose and Scope

This page documents the expression evaluation system in Icarus Verilog, which is responsible for evaluating Verilog expressions both during compilation (for constant propagation and optimization) and during simulation. The system handles all types of expressions including constants, arithmetic operations, comparisons, ternary operations, concatenations, and function calls.

This document focuses specifically on the internal mechanisms for expression evaluation. For information about elaboration of expressions into the netlist, see [Middle-end: Elaboration and Netlist](#2.2).

## Expression Evaluation Overview

Expression evaluation in Icarus Verilog serves two key purposes:

1. **Compile-time constant folding**: Expressions with constant operands are evaluated during compilation to simplify the netlist.
2. **Function evaluation**: User-defined functions can be evaluated during compilation to compute constant results.

```mermaid
flowchart TD
    subgraph "Compile-Time Evaluation"
        A["NetExpr::eval_tree()"] --> B["Constant Folding"]
        B --> C["Optimized Netlist"]
    end
    
    subgraph "Function Evaluation"
        D["NetFuncDef::evaluate_function()"] --> E["Context Creation"]
        E --> F["Statement Execution"]
        F --> G["Result Extraction"]
    end
    
    subgraph "Runtime Simulation"
        H["VVP Runtime"] --> I["Expression Execution"]
    end
```

Sources: [eval_tree.cc:34-37](), [net_func_eval.cc:58-162]()

## Expression Class Hierarchy

Expressions in Icarus Verilog are represented by a hierarchy of classes derived from `NetExpr`, each handling different types of expressions.

```mermaid
classDiagram
    class NetExpr {
        +unsigned width_
        +bool signed_flag_
        +ivl_type_t net_type_
        +eval_tree()
        +dup_expr()
        +expr_width()
        +has_sign()
    }
    
    NetExpr <|-- NetEConst
    NetExpr <|-- NetECReal
    NetExpr <|-- NetESelect
    NetExpr <|-- NetETernary
    NetExpr <|-- NetEBinary
    NetExpr <|-- NetEUnary
    NetExpr <|-- NetESignal
    NetExpr <|-- NetEConcat
    NetExpr <|-- NetESFunc
    NetExpr <|-- NetEUFunc
    
    NetEBinary <|-- NetEBAdd
    NetEBinary <|-- NetEBBits
    NetEBinary <|-- NetEBComp
    NetEBinary <|-- NetEBDiv
    NetEBinary <|-- NetEBLogic
    NetEBinary <|-- NetEBMult
    NetEBinary <|-- NetEBPow
    NetEBinary <|-- NetEBShift
    
    class NetEConst {
        +verinum value_
    }
    
    class NetECReal {
        +verireal value_
    }
    
    class NetEBinary {
        +char op_
        +NetExpr* left_
        +NetExpr* right_
    }
```

Sources: [net_expr.cc:33-556](), [dup_expr.cc:29-327]()

## The Value System

Values in Icarus Verilog are primarily represented by the `verinum` class, which handles 4-state logic values (0, 1, x, z).

```mermaid
classDiagram
    class verinum {
        +enum V {V0, V1, Vx, Vz}
        +V* bits_
        +unsigned nbits_
        +bool has_len_
        +bool has_sign_
        +V get(unsigned idx)
        +V set(unsigned idx, V val)
        +bool is_defined()
        +unsigned as_unsigned()
        +signed long as_long()
        +double as_double()
        +string as_string()
    }
```

The `verinum` class provides:

- 4-state logic value storage (0, 1, x, z)
- Numeric conversions (to/from integers, reals, strings)
- Arithmetic and logical operations
- Size manipulation (padding, casting, trimming)

Sources: [verinum.h:37-178](), [verinum.cc:49-578]()

## Constant Expression Evaluation

The `eval_tree()` method is the central mechanism for constant folding during compilation. Each expression type implements its own version of this method:

```mermaid
flowchart TD
    A["NetExpr::eval_tree()"] --> B{"Expression Type?"}
    B -->|"NetEBinary"| C["Evaluate operands"]
    C --> D["Perform operation"]
    D --> E["Return result"]
    
    B -->|"NetEConst"| F["Return self"]
    
    B -->|"NetETernary"| G["Evaluate condition"]
    G -->|"true"| H["Evaluate true branch"]
    G -->|"false"| I["Evaluate false branch"]
    G -->|"x/z"| J["Merge branches"]
    
    B -->|"NetEUnary"| K["Evaluate operand"]
    K --> L["Apply operation"]
    
    B -->|"NetEConcat"| M["Evaluate each part"]
    M --> N["Concatenate results"]
```

The `eval_tree()` method:

1. Recursively evaluates operands where applicable
2. Performs the operation if all operands are constants
3. Returns a new constant expression with the result, or null if evaluation is not possible

Sources: [eval_tree.cc:34-1337]()

### Binary Operation Evaluation

Binary operations (arithmetic, logical, comparison) are evaluated by:

1. Evaluating the left and right operands
2. If both operands evaluate to constants, computing the result
3. Returning a new constant expression or null if evaluation is not possible

For example, addition (`NetEBAdd`) is evaluated as:

```
NetExpr* NetEBAdd::eval_tree()
{
    eval_expr(left_);
    eval_expr(right_);

    // First try to elaborate the expression completely.
    NetExpr*res = eval_arguments_(left_,right_);
    if (res != 0) return res;

    // If the expression type is real, then do not attempt the
    // following alternative processing.
    if (expr_type() == IVL_VT_REAL)
        return 0;

    // Try to optimize by combining constant values
    // ...
}
```

Sources: [eval_tree.cc:94-240]()

### Comparison Operation Evaluation

Comparison operations (equal, not equal, greater than, etc.) are handled by the `NetEBComp` class, with special care taken for:

- Signed vs. unsigned comparisons
- Equality vs. case equality
- Real number comparisons
- Handling of x and z values

For example, equality comparison:

```
NetEConst* NetEBComp::eval_eqeq_(bool ne_flag, const NetExpr*le, const NetExpr*re) const
{
    if (le->expr_type() == IVL_VT_REAL ||
        re->expr_type() == IVL_VT_REAL)
        return eval_eqeq_real_(ne_flag, le, re);

    const NetEConst*lc = dynamic_cast<const NetEConst*>(le);
    const NetEConst*rc = dynamic_cast<const NetEConst*>(re);
    if (lc == 0 || rc == 0) return 0;

    const verinum&lv = lc->value();
    const verinum&rv = rc->value();

    // ... equality comparison logic ...
}
```

Sources: [eval_tree.cc:535-691]()

### Ternary Operation Evaluation

The ternary conditional operator (`cond ? true_expr : false_expr`) is evaluated by:

1. Evaluating the condition expression
2. If the condition is constant 1, evaluating and returning the true expression
3. If the condition is constant 0, evaluating and returning the false expression
4. If the condition is x/z, attempting to merge the true and false expressions

Sources: [eval_tree.cc:1242-1582]()

## Function Expression Evaluation

The function evaluation system executes user-defined functions during compilation to produce constant results. This is handled by `NetFuncDef::evaluate_function()`.

```mermaid
flowchart TD
    A["NetFuncDef::evaluate_function()"] --> B["Create context map"]
    B --> C["Load input arguments"]
    C --> D["Find local variables"]
    D --> E["Initialize variables"]
    E --> F["Execute function body"]
    F --> G["Extract result"]
    G --> H["Clean up context"]
```

The function evaluation process:

1. Creates a context map to store variable values
2. Loads function arguments into the context
3. Identifies local variables within the function scope
4. Executes variable initializations
5. Executes the function body statement by statement
6. Extracts the function result (named after the function)
7. Cleans up the context

Sources: [net_func_eval.cc:58-162]()

### Statement Execution

Function statements are executed by calling their `evaluate_function()` methods, which interpret the statement semantics within the given context. Different statement types have specialized execution logic:

- **Assignments**: Update variable values in the context
- **Conditionals**: Evaluate the condition and execute the appropriate branch
- **Loops**: Repeatedly execute the body until the condition is false
- **Blocks**: Execute statements in sequence, potentially with a local scope
- **Case statements**: Evaluate the expression and match it against case items

Sources: [net_func_eval.cc:439-1042]()

## Expression Evaluation During Simulation

During simulation, expression evaluation is performed by the VVP runtime engine rather than the NetExpr classes. The compiled expressions are translated into VVP instructions which are then executed by the runtime.

```mermaid
flowchart TD
    A["Compiled Expression"] --> B["VVP Code Generation"]
    B --> C["VVP Instructions"]
    C --> D["VVP Runtime Execution"]
    D --> E["Expression Result"]
```

The `t-dll-expr.cc` file handles translation of NetExpr objects into a format usable by the VVP runtime.

Sources: [t-dll-expr.cc:39-706]()

## Expression Types and Their Evaluation

The table below summarizes the main expression types and their evaluation approaches:

| Expression Type | Class | Evaluation Method |
|----------------|-------|-------------------|
| Constant | NetEConst | Returns self |
| Real Constant | NetECReal | Returns self |
| Addition/Subtraction | NetEBAdd | Adds/subtracts operand values |
| Multiplication | NetEBMult | Multiplies operand values |
| Division/Modulo | NetEBDiv | Divides operand values or computes remainder |
| Bitwise Operations | NetEBBits | Performs AND, OR, XOR operations |
| Comparison | NetEBComp | Compares values with equality or relational operators |
| Shifts | NetEBShift | Performs left or right shifts |
| Logical Operations | NetEBLogic | Performs && || operations with short-circuit |
| Concatenation | NetEConcat | Joins bit values from operands |
| Selection | NetESelect | Extracts bit slice from operand |
| Ternary | NetETernary | Selects between branches based on condition |
| Signal | NetESignal | References a net value |
| System Function | NetESFunc | Calls a system function |
| User Function | NetEUFunc | Calls a user-defined function |

Sources: [eval_tree.cc:34-1337](), [net_expr.cc:33-556]()

## Optimizations in Expression Evaluation

The expression evaluation system incorporates several optimizations:

1. **Short-circuit evaluation**: For logical operations, if the left operand determines the result, the right operand is not evaluated
2. **Constant propagation**: Expressions with constant operands are evaluated at compile time
3. **Expression simplification**: Complex expressions with constant sub-expressions are simplified
4. **Pattern-based optimizations**: Specific patterns like `(a + 2) - 1` are recognized and optimized to `a + 1`

For example, in addition/subtraction, there's specific optimization for expressions like `(a + b) + c` → `a + (b + c)`:

```
// The expression has not evaluated to a constant. Let's still
// try to optimize by trying to combine a right constant value
// with the right constant value of a sub-expression add. For
// example, the expression (a + 2) - 1 can be rewritten as a + 1.

NetEBAdd*se = dynamic_cast<NetEBAdd*>(left_);
NetEConst*lc = se? dynamic_cast<NetEConst*>(se->right_) : NULL;
NetEConst*rc = dynamic_cast<NetEConst*>(right_);

if (lc != 0 && rc != 0) {
    // ... optimization logic ...
}
```

Sources: [eval_tree.cc:150-197]()

## Value Handling and Type Conversions

The evaluation system handles type conversions between different value types:

- Integer to real
- Real to integer
- Signed to unsigned
- Different bit widths
- Handling of x and z values

For example, when evaluating real arithmetic, the `get_real_arguments()` function extracts real values from expressions:

```
static bool get_real_arguments(const NetExpr*le, const NetExpr*re,
                               double&lval, double&rval)
{
    verireal val;

    if (!get_real_arg_(le, val)) return false;
    lval = val.as_double();

    if (!get_real_arg_(re, val)) return false;
    rval = val.as_double();

    return true;
}
```

Sources: [eval_tree.cc:80-91](), [verinum.cc:459-554]()

## Debug Support

The expression evaluation system includes debug support to trace the evaluation process:

```
static void eval_debug(const NetExpr*expr, NetExpr*res, bool is_real)
{
    if (res != 0) {
        res->set_line(*expr);
        if (debug_eval_tree) {
            cerr << expr->get_fileline() << ": debug: Evaluated";
            if (is_real) cerr << " (real)";
            cerr << ": " << *expr << " --> " << *res << endl;
        }
    }
}
```

When `debug_eval_tree` is enabled, the system prints detailed information about each evaluation step.

Sources: [eval_tree.cc:39-49]()