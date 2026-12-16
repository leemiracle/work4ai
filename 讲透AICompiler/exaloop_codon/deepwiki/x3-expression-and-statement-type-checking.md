<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · extra page Expression and Statement Type Checking · fetched 2026-11-17 -->

# Expression and Statement Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/types.h](codon/parser/ast/types.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)
- [test/parser/typecheck_expr.codon](test/parser/typecheck_expr.codon)

</details>



## Purpose and Scope

This page documents how the `TypecheckVisitor` performs type inference and type checking on individual expressions and statements in the Codon compiler. It covers the iterative inference algorithm, type unification, type coercion through expression wrapping, and the visitor pattern implementation for processing AST nodes.

For class and function type checking specifically, see [Class and Function Type Checking](#4.4.2). For special AST transformations like `isinstance`, `hasattr`, and compiler intrinsics, see [Special Transformations and Intrinsics](#4.4.3). For the overall type system architecture, see [Type System](#4.3).

---

## TypecheckVisitor Overview

The `TypecheckVisitor` class implements the Hindley-Milner type inference algorithm using a visitor pattern to traverse and transform AST nodes. It is responsible for:

- Inferring types for expressions and statements
- Unifying type constraints
- Performing type-guided transformations
- Wrapping expressions for type coercion
- Realizing generic types and functions

### Key Components

| Member | Type | Purpose |
|--------|------|---------|
| `ctx` | `std::shared_ptr<TypeContext>` | Shared context holding bindings, cache, and state |
| `resultExpr` | `Expr*` | Stores transformed expression result from `visit()` |
| `resultStmt` | `Stmt*` | Stores transformed statement result from `visit()` |
| `prependStmts` | `std::shared_ptr<std::vector<Stmt*>>` | Statements to prepend before current statement |
| `preamble` | `SuiteStmt*` | Global preamble for stdlib and definitions |

**Sources:** [codon/parser/visitors/typecheck/typecheck.h:25-37](), [codon/parser/visitors/typecheck/typecheck.cpp:198-203]()

---

## Transformation Methods

The visitor provides several transformation entry points that wrap the visitor pattern:

```mermaid
graph TB
    subgraph "Expression Transformation"
        transformExpr["transform(Expr*)"]
        transformExprAllowTypes["transform(Expr*, allowTypes)"]
        transformType["transformType(Expr*)"]
        
        transformExpr --> transformExprAllowTypes
        transformType --> transformExprAllowTypes
    end
    
    subgraph "Statement Transformation"
        transformStmt["transform(Stmt*)"]
    end
    
    subgraph "Visitor Pattern"
        expr_accept["expr->accept(visitor)"]
        stmt_accept["stmt->accept(visitor)"]
        visit_methods["visit(...) methods"]
        
        transformExprAllowTypes --> expr_accept
        transformStmt --> stmt_accept
        expr_accept --> visit_methods
        stmt_accept --> visit_methods
        visit_methods --> resultExpr
        visit_methods --> resultStmt
    end
    
    resultExpr["resultExpr set by visit()"]
    resultStmt["resultStmt set by visit()"]
    
    transformExprAllowTypes --> return_resultExpr["Return resultExpr"]
    transformStmt --> return_resultStmt["Return resultStmt"]
```

### Expression Transformation

The `transform(Expr*)` method orchestrates expression type checking:

1. **Initialize type**: If the expression has no type, assign an unbound type variable
2. **Create visitor**: Instantiate a `TypecheckVisitor` with the current context
3. **Accept pattern**: Call `expr->accept(v)` to invoke the appropriate `visit()` method
4. **Retrieve result**: The `visit()` method sets `v.resultExpr` which is returned
5. **Mark done**: If the expression is fully typed, increment `ctx->changedNodes`
6. **Realize type**: Attempt to realize the expression's type if possible

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:207-249]()

### Statement Transformation

The `transform(Stmt*)` method follows a similar pattern but handles statement-specific concerns:

1. **Time tracking**: Preserves and restores time context for captures
2. **Prepend statements**: Collects statements that need to be prepended
3. **Suite consolidation**: Flattens nested `SuiteStmt` nodes
4. **Done tracking**: Marks statements as done when fully type-checked

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:289-320]()

---

## The Iterative Inference Loop

Type inference in Codon uses an iterative algorithm that repeatedly transforms the AST until all types are resolved or no progress is made.

```mermaid
flowchart TB
    start["inferTypes(Stmt*, isToplevel)"]
    start --> init["iteration = 1"]
    
    init --> loop_start["Loop Start"]
    
    loop_start --> check_max{"iteration >= MAX_TYPECHECK_ITER?"}
    check_max -->|Yes| max_error["Throw ParserException<br/>'cannot typecheck in reasonable time'"]
    
    check_max -->|No| increment["typecheckLevel++<br/>changedNodes = 0"]
    increment --> transform["tv.transform(result)"]
    
    transform --> first_iter{"iteration == 1 && isToplevel?"}
    first_iter -->|Yes| realize_forced["Realize @force_realize,<br/>@export, @c functions"]
    first_iter -->|No| check_done
    realize_forced --> check_done
    
    check_done{"result->isDone()?"}
    check_done -->|Yes| seal_unions["Seal dynamic unions<br/>in return type"]
    seal_unions --> success["Return result"]
    
    check_done -->|No| changed{"changedNodes > 0?"}
    changed -->|Yes| next_iter["iteration++"]
    next_iter --> loop_start
    
    changed -->|No| try_defaults["Try unifying unbound types<br/>with default values"]
    try_defaults --> defaults_worked{"Any defaults applied?"}
    defaults_worked -->|Yes| next_iter
    defaults_worked -->|No| fail["Return nullptr<br/>(typecheck failed)"]
```

### Iteration Mechanics

The `inferTypes()` function implements the core type inference loop with the following characteristics:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_TYPECHECK_ITER` | 1000 | Maximum iterations before timeout |

**Key variables:**
- `ctx->changedNodes`: Count of nodes marked done in current iteration
- `ctx->returnEarly`: Flag to skip remaining statements after return
- `ctx->typecheckLevel`: Nesting depth of type checking

**Termination conditions:**
1. **Success**: `result->isDone()` returns true
2. **Progress**: `changedNodes > 0` in current iteration (continue)
3. **No progress**: `changedNodes == 0` (try defaults, then fail)
4. **Timeout**: Iteration count exceeds `MAX_TYPECHECK_ITER`

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:45-167]()

### Default Type Unification

When no progress is made, the algorithm attempts to unify unbound types with their default values:

1. **Collect pending defaults**: From `ctx->getBase()->pendingDefaults`
2. **Seal dynamic unions**: Mark union types as sealed
3. **Apply default types**: Unify unbound generics with their defaults
4. **Retry**: If any defaults were applied, run another iteration

This handles cases like optional return types defaulting to `Union[NoneType]`.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:119-164]()

---

## Type Unification

Type unification is the core operation that resolves type constraints. The `unify()` method implements destructive unification with error handling.

```mermaid
graph LR
    unify["unify(Type* a, Type* b)"]
    unify --> check["Check if a << b<br/>(can unify)"]
    
    check -->|Compatible| perform["a->unify(b, &undo)"]
    check -->|Incompatible| undo_prepare["Create Unification undo"]
    
    undo_prepare --> attempt["a->unify(b, &undo)"]
    attempt --> error["Throw E(TYPE_UNIFY)<br/>with prettyString()"]
    
    perform --> return_a["Return a"]
```

### Unification Process

The unification algorithm:

1. **Quick check**: Test if types are already compatible using `a << b` operator
2. **Destructive unify**: Call `a->unify(b, &undo)` which modifies both types
3. **Error handling**: If unification fails, throw `TYPE_UNIFY` error with pretty-printed types
4. **Return**: Return the unified type (always `a`)

### Undo Support

The `Type::Unification` object tracks changes made during unification:
- Allows rollback if unification fails
- Used in speculative type matching (e.g., in `canCall()`)
- Prevents permanent type modifications during failed attempts

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:26-43]()

---

## Type Coercion and Expression Wrapping

The `wrapExpr()` and `canWrapExpr()` functions implement automatic type coercion by wrapping expressions with conversion calls.

```mermaid
graph TB
    start["wrapExpr(Expr** expr, Type* expectedType)"]
    start --> can_wrap["canWrap = canWrapExpr(exprType, expectedType)"]
    
    can_wrap --> check_result{"canWrap == true?"}
    check_result -->|No| fail["Return false"]
    
    check_result -->|Yes| has_fn{"Has conversion fn?"}
    has_fn -->|No| done["Return true"]
    has_fn -->|Yes| apply["*expr = transform(fn(*expr))"]
    apply --> done
    
    subgraph "canWrapExpr Decision Tree"
        canWrapExpr["canWrapExpr(exprType, expectedType)"]
        
        canWrapExpr --> type_check["Check type compatibility"]
        
        type_check --> generator{"Expected Generator?"}
        generator -->|Yes| iter_wrap["Wrap with __iter__()"]
        
        type_check --> float_int{"Expected float,<br/>got int?"}
        float_int -->|Yes| float_wrap["Wrap with float()"]
        
        type_check --> optional{"Expected Optional[T],<br/>got T?"}
        optional -->|Yes| opt_wrap["Wrap with Optional()"]
        
        type_check --> unwrap_opt{"Expected T,<br/>got Optional[T]?"}
        unwrap_opt -->|Yes| unwrap_wrap["Wrap with unwrap()"]
        
        type_check --> pyobj{"Expected pyobj?"}
        pyobj -->|Yes| to_py["Wrap with __to_py__()"]
        
        type_check --> from_pyobj{"Expected T,<br/>got pyobj?"}
        from_pyobj -->|Yes| from_py["Wrap with __from_py__()"]
        
        type_check --> callable{"Expected Callable?"}
        callable -->|Yes| partial_wrap["Convert to Callable"]
        
        type_check --> union{"Expected Union[...],<br/>got T?"}
        union -->|Yes| new_union["Wrap with __internal__.new_union()"]
        
        type_check --> unwrap_union{"Expected T,<br/>got Union[...]?"}
        unwrap_union -->|Yes| get_union["Wrap with __internal__.get_union()"]
        
        type_check --> super_cast{"Expected base class,<br/>got derived?"}
        super_cast -->|Yes| cast_super["Cast to super class"]
    end
```

### Common Coercion Patterns

| Source Type | Expected Type | Coercion | Function Called |
|-------------|---------------|----------|-----------------|
| `int` | `float` | Integer to float | `float(expr)` |
| `T` | `Optional[T]` | Wrap in optional | `Optional(expr)` |
| `Optional[T]` | `T` | Unwrap optional | `unwrap(expr)` |
| Any iterable | `Generator` | Call iterator | `expr.__iter__()` |
| `T` | `pyobj` | Convert to Python | `pyobj(expr.__to_py__())` |
| `pyobj` | `T` | Convert from Python | `T.__from_py__(expr.p)` |
| `T` | `Union[T, ...]` | Create union | `__internal__.new_union(expr, Union[...])` |
| `Union[T, ...]` | `T` | Extract union | `__internal__.get_union(expr, T)` |
| Function/Partial | `Callable[Args, Ret]` | Create callable wrapper | Generate proxy function |
| Derived class | Base class | Upcast | `__internal__.class_super(expr)` |

### No-Wrap Conditions

The `@no_argument_wrap` attribute on a function disables automatic coercion for its arguments.

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:588-930]()

---

## Expression Type Checking

The `TypecheckVisitor` implements specific `visit()` methods for each expression type. Each method follows a common pattern:

### Basic Expression Pattern

```mermaid
sequenceDiagram
    participant Client
    participant TypecheckVisitor
    participant Expr
    participant TypeContext
    
    Client->>TypecheckVisitor: transform(expr)
    TypecheckVisitor->>Expr: Initialize expr->type if null
    TypecheckVisitor->>Expr: accept(visitor)
    Expr->>TypecheckVisitor: visit(expr)
    TypecheckVisitor->>TypeContext: Look up types/values
    TypecheckVisitor->>TypecheckVisitor: Transform subexpressions
    TypecheckVisitor->>TypecheckVisitor: Unify types
    TypecheckVisitor->>TypecheckVisitor: Attempt realize()
    TypecheckVisitor->>Expr: Mark isDone() if complete
    TypecheckVisitor->>TypeContext: Increment changedNodes if done
    TypecheckVisitor->>Client: Return transformed expr
```

### Key Expression Types

**Literal expressions** (`NoneExpr`, `BoolExpr`, `IntExpr`, `FloatExpr`, `StringExpr`):
- Set type directly from literal value
- Static evaluation for compile-time constants
- Immediately marked as done

**Sources:** [codon/parser/visitors/typecheck/basic.cpp:12-111]()

**Identifier expressions** (`IdExpr`):
1. Look up identifier in context using `ctx->find()`
2. Check for captures and validate scope
3. Instantiate the type from the binding
4. Realize static expressions (replace with literal value)
5. Handle `@overload` dispatch functions
6. Mark done when type is fully realized

**Sources:** [codon/parser/visitors/typecheck/access.cpp:20-80]()

**Tuple expressions** (`TupleExpr`):
1. Transform each tuple element
2. Generate tuple type with `generateTuple(size)`
3. Unify each element with corresponding generic parameter
4. Mark done when all elements are done

**Sources:** [codon/parser/visitors/typecheck/collections.cpp:16-35]()

### Statement Expression (`StmtExpr`)

`StmtExpr` nodes wrap a sequence of statements followed by a final expression. Type checking:

1. Transform each statement in sequence
2. Transform the final expression
3. Unify the `StmtExpr` type with the final expression type
4. Mark done when all statements and expression are done

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:329-339]()

---

## Statement Type Checking

Statement type checking follows a similar visitor pattern but does not produce type values (statements have no type in the type system).

### Suite Statement Processing

`SuiteStmt` represents a sequence of statements. The visitor:

1. **Extract bindings**: Process `@Bindings` attribute for dominated variables
2. **Transform statements**: Call `transform()` on each statement
3. **Handle early return**: Stop processing if `ctx->returnEarly` is set
4. **Flatten suites**: Inline nested `SuiteStmt` nodes
5. **Mark done**: Set done when all statements are done

```mermaid
graph TB
    suite_start["visit(SuiteStmt*)"]
    suite_start --> extract_bindings["Extract @Bindings attribute"]
    extract_bindings --> add_decls["Add declarations for<br/>dominated variables"]
    
    add_decls --> loop_start["For each statement"]
    
    loop_start --> check_return{"ctx->returnEarly?"}
    check_return -->|Yes| skip_rest["Skip remaining statements"]
    check_return -->|No| transform_stmt["s = transform(s)"]
    
    transform_stmt --> check_suite{"Is SuiteStmt?"}
    check_suite -->|Yes| flatten["Flatten into parent list"]
    check_suite -->|No| add_to_list["Add to result list"]
    
    flatten --> next
    add_to_list --> next["Next statement"]
    next --> loop_start
    
    skip_rest --> mark_done["Mark done if all done"]
    mark_done --> suite_end["Return"]
```

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:342-380]()

### Expression Statements

`ExprStmt` simply wraps an expression and transforms it:

```cpp
void TypecheckVisitor::visit(ExprStmt *stmt) {
  stmt->expr = transform(stmt->getExpr());
  if (stmt->getExpr()->isDone())
    stmt->setDone();
}
```

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:383-387]()

### The `isDone()` Mechanism

Expressions and statements track completion status with `isDone()`:

- **Not done**: Contains unbound types or unresolved identifiers
- **Done**: All types resolved and expression can be code-generated
- **Changed tracking**: When marking a node done, `ctx->changedNodes` is incremented

This mechanism enables the iterative inference loop to determine when to stop iterating.

**Sources:** [codon/parser/visitors/typecheck/infer.cpp:51-118]()

---

## Complete Type Checking Example

Here's how type checking proceeds for a simple expression like `x + 1`:

```mermaid
sequenceDiagram
    participant Loop as Inference Loop
    participant Visitor as TypecheckVisitor
    participant Binary as BinaryExpr(+)
    participant IdExpr as IdExpr(x)
    participant IntExpr as IntExpr(1)
    
    Note over Loop: Iteration 1
    Loop->>Visitor: transform(x + 1)
    Visitor->>Binary: accept(visitor)
    Binary->>Visitor: visit(BinaryExpr)
    
    Visitor->>IdExpr: transform(x)
    IdExpr->>Visitor: Look up x in context
    Note over Visitor: x has type ?1 (unbound)
    IdExpr-->>Visitor: Done=false
    
    Visitor->>IntExpr: transform(1)
    Note over IntExpr: Type is int (concrete)
    IntExpr-->>Visitor: Done=true (changedNodes++)
    
    Note over Visitor: Try to find __add__ method
    Note over Visitor: Need concrete type for x
    Binary-->>Visitor: Done=false
    
    Note over Loop: Iteration 2
    Note over Loop: x is unified with int elsewhere
    Loop->>Visitor: transform(x + 1)
    Visitor->>Binary: accept(visitor)
    Binary->>Visitor: visit(BinaryExpr)
    
    Visitor->>IdExpr: transform(x)
    Note over IdExpr: x now has type int
    IdExpr-->>Visitor: Done=true (changedNodes++)
    
    Note over Visitor: Find int.__add__(int, int) -> int
    Visitor->>Visitor: Unify result type with int
    Binary-->>Visitor: Done=true (changedNodes++)
    
    Note over Loop: result->isDone() == true
    Loop->>Loop: Return result
```

**Sources:** [codon/parser/visitors/typecheck/op.cpp:61-204](), [codon/parser/visitors/typecheck/infer.cpp:45-167]()

---

## Summary

Expression and statement type checking in Codon follows these key principles:

1. **Iterative inference**: The `inferTypes()` loop repeatedly transforms the AST until all types are resolved
2. **Visitor pattern**: Each AST node type has a corresponding `visit()` method
3. **Type unification**: The `unify()` operation resolves type constraints destructively
4. **Automatic coercion**: The `wrapExpr()` mechanism inserts conversion calls automatically
5. **Progress tracking**: The `isDone()` and `changedNodes` mechanisms enable termination detection
6. **Default fallback**: Unbound types with defaults are unified when no progress is made

This design enables gradual type inference where partial type information is propagated through the AST over multiple iterations until a fixed point is reached.

**Sources:** [codon/parser/visitors/typecheck/typecheck.cpp:1-420](), [codon/parser/visitors/typecheck/infer.cpp:1-167](), [codon/parser/visitors/typecheck/typecheck.h:1-100]()

---

