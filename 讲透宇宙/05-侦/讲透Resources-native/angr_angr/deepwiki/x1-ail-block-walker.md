<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page AIL Block Walker · fetched 2026-11-16 -->

# AIL Block Walker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/ailment/__init__.py](angr/ailment/__init__.py)
- [angr/ailment/block.py](angr/ailment/block.py)
- [angr/ailment/block_walker.py](angr/ailment/block_walker.py)
- [angr/ailment/converter_common.py](angr/ailment/converter_common.py)
- [angr/ailment/converter_pcode.py](angr/ailment/converter_pcode.py)
- [angr/ailment/converter_vex.py](angr/ailment/converter_vex.py)
- [angr/ailment/expression.py](angr/ailment/expression.py)
- [angr/ailment/manager.py](angr/ailment/manager.py)
- [angr/ailment/statement.py](angr/ailment/statement.py)
- [angr/ailment/tagged_object.py](angr/ailment/tagged_object.py)
- [angr/ailment/utils.py](angr/ailment/utils.py)
- [tests/ailment/test_utils.py](tests/ailment/test_utils.py)

</details>



## Purpose and Scope

The AIL Block Walker system provides a structured mechanism for traversing and transforming AIL (Angr Intermediate Language) blocks, statements, and expressions. It implements the visitor pattern to enable systematic analysis and modification of AIL code during the decompilation pipeline.

This page covers the walker infrastructure for AIL traversal, specifically focusing on `AILBlockWalker`, `AILBlockViewer`, and `AILBlockRewriter`. For information about AIL expressions and statements themselves, see [AIL Expressions and Statements](6.2.1).

## Architecture Overview

The AIL Block Walker system consists of several primary classes that provide different levels of functionality for interacting with AIL IR:

### Class Hierarchy

```mermaid
classDiagram
    class AILBlockWalker {
        <<Abstract>>
        +dict stmt_handlers
        +dict expr_handlers
        +walk(block) BlockType
        +walk_statement(stmt) StmtType
        +walk_expression(expr) ExprType
        #_handle_stmt(stmt_idx, stmt, block)
        #_handle_expr(expr_idx, expr, stmt_idx, stmt, block)
    }

    class AILBlockViewer {
        +_top() None
        +_stmt_top() None
    }

    class AILBlockRewriter {
        +bool _update_block
        +walk(block) Block
        #_handle_stmt(stmt_idx, stmt, block)
        #_handle_expr(expr_idx, expr, stmt_idx, stmt, block)
    }

    AILBlockViewer --|> AILBlockWalker : inherits
    AILBlockRewriter --|> AILBlockWalker : inherits

    class Block {
        +int addr
        +list statements
        +int original_size
    }

    class Statement {
        <<abstract>>
    }

    class Expression {
        <<abstract>>
    }

    AILBlockWalker ..> Block : traverses
    AILBlockWalker ..> Statement : visits
    AILBlockWalker ..> Expression : visits
```

**Sources:** [angr/ailment/block_walker.py:176-196](), [angr/ailment/block_walker.py:822-834](), [angr/ailment/block_walker.py:245-256](), [angr/ailment/block.py:5]()

### Key Components

| Component | File | Purpose |
|-----------|------|---------|
| `AILBlockWalker` | [angr/ailment/block_walker.py:176-196]() | Base generic class for walking AIL nodes and constructing values. |
| `AILBlockViewer` | [angr/ailment/block_walker.py:822-834]() | A non-transforming walker used for read-only inspection/analysis. |
| `AILBlockRewriter` | [angr/ailment/block_walker.py:245-820]() | A transforming walker that can rebuild or modify AIL blocks and statements. |
| `Block` | [angr/ailment/block.py:5]() | The container for AIL statements representing a basic block. |

**Sources:** [angr/ailment/block_walker.py:1-834](), [angr/ailment/block.py:1-7]()

## Walker Execution Flow

The `walk` method iterates through all statements in an `AILBlock`. For each statement, it dispatches to a handler, which in turn dispatches to expression handlers for any nested expressions.

```mermaid
flowchart TD
    Start["walk(block)"] --> IterStmt["Iterate through statements"]
    IterStmt --> HandleStmt["_handle_stmt(stmt_idx, stmt, block)"]
    HandleStmt --> LookupStmtHandler["Lookup stmt_handlers[type(stmt)] or _default_stmt_funcs_by_pykind[stmt.pykind]"]

    LookupStmtHandler --> StmtHandlerExists{Handler exists?}
    StmtHandlerExists -->|Yes| CallStmtHandler["Call handler function"]
    StmtHandlerExists -->|No| SkipStmt["Return _stmt_top"]

    CallStmtHandler --> HandleExprs["Handler processes expressions in stmt"]
    HandleExprs --> HandleExpr["_handle_expr(expr_idx, expr, ...)"]
    HandleExpr --> LookupExprHandler["Lookup expr_handlers[type(expr)] or _default_expr_funcs_by_pykind[expr.pykind]"]

    LookupExprHandler --> ExprHandlerExists{Handler exists?}
    ExprHandlerExists -->|Yes| CallExprHandler["Call handler function"]
    ExprHandlerExists -->|No| ReturnTop["Return _top"]

    CallExprHandler --> NextExpr["Continue to next expression"]

    ReturnTop --> NextExpr
    NextExpr --> NextStmt["Next statement"]
    SkipStmt --> NextStmt
    NextStmt --> MoreStmts{More statements?}
    MoreStmts -->|Yes| HandleStmt
    MoreStmts -->|No| End["_handle_block_end(results, block)"]
```

**Sources:** [angr/ailment/block_walker.py:98-106](), [angr/ailment/block_walker.py:117-126](), [angr/ailment/block_walker.py:141-144]()

## AILBlockWalker: Generic Traversal

`AILBlockWalker` is a generic class (`Generic[ExprType, StmtType, BlockType]`) that provides a foundation for any operation requiring AIL traversal.

### Initialization and Handler Registration

The walker maintains two handler dictionaries that map statement and expression types to specific handler methods. These are populated during `__init__` with defaults that can be overridden. The system also precomputes `_default_stmt_funcs_by_pykind` and `_default_expr_funcs_by_pykind` for faster dispatch on Rust-backed AIL objects by using their `pykind` integer tag.

| Handler Dictionary | Maps | Default Handlers (Partial List) |
|-------------------|------|------------------|
| `stmt_handlers` | `type(Statement) -> Callable` | `Assignment`, `Store`, `Jump`, `ConditionalJump`, `Return` |
| `expr_handlers` | `type(Expression) -> Callable` | `Call`, `Load`, `BinaryOp`, `UnaryOp`, `Tmp`, `Register`, `Const` |

**Sources:** [angr/ailment/block_walker.py:59-95](), [angr/ailment/block_walker.py:185-196](), [angr/ailment/block_walker.py:203-211]()

### Default Statement and Expression Handlers

The base walker provides default handlers that simply traverse nested components:

- **Statements:** Handlers like `_handle_Assignment` visit both the destination (`dst`) and source (`src`) expressions [angr/ailment/block_walker.py:141-144]().
- **Expressions:** Handlers like `_handle_BinaryOp` visit all operands in the expression [angr/ailment/block_walker.py:188-191]().

**Sources:** [angr/ailment/block_walker.py:141-243]()

## AILBlockRewriter: Transforming Walker

`AILBlockRewriter` (often referred to as `AILBlockWalker` in transforming contexts) is the primary tool for AIL-to-AIL transformations. It can update blocks in-place or return new modified blocks.

### Key Configuration

| Parameter | Type | Purpose |
|-----------|------|---------|
| `update_block` | `bool` | If `True`, the walker modifies `block.statements` directly [angr/ailment/block_walker.py:251](). |
| `replace_phi_stmt` | `bool` | Controls whether Phi variables are replaced during transformation [angr/ailment/block_walker.py:252](). |

### Transformation Pattern

The rewriter follows a "rebuild-if-changed" pattern. If a sub-expression is modified by a handler, the parent expression or statement is rebuilt with the new component.

```python
# Example logic for Assignment transformation
def _handle_Assignment(self, stmt_idx: int, stmt: Assignment, block: Block | None):
    changed = False
    new_dst = self._handle_expr(0, stmt.dst, stmt_idx, stmt, block)
    if new_dst is not None and new_dst is not stmt.dst:
        changed = True

    new_src = self._handle_expr(1, stmt.src, stmt_idx, stmt, block)
    if new_src is not None and new_src is not stmt.src:
        changed = True

    if changed:
        new_stmt = Assignment(stmt.idx,
                              new_dst if new_dst is not None else stmt.dst,
                              new_src if new_src is not None else stmt.src,
                              **stmt.tags)
        if self._update_block and block is not None:
            block.statements[stmt_idx] = new_stmt
        return new_stmt
    return None
```

**Sources:** [angr/ailment/block_walker.py:324-345]()

## Implementation of Specialized Walkers

### AILBlockViewer

`AILBlockViewer` is a specialized walker where every handler returns `None`. It is used for analyses that only need to observe the AIL structure without modifying it. It overrides `_top` and `_stmt_top` to return `None` [angr/ailment/block_walker.py:822-834]().

### Custom Handler Implementation

To implement a custom analysis (e.g., finding all memory loads), one would subclass `AILBlockViewer`:

```python
class LoadFinder(AILBlockViewer):
    def __init__(self):
        super().__init__()
        self.loads = []

    def _handle_Load(self, expr_idx, expr, stmt_idx, stmt, block):
        self.loads.append(expr)
        return super()._handle_Load(expr_idx, expr, stmt_idx, stmt, block)
```

**Sources:** [angr/ailment/block_walker.py:822-834](), [angr/ailment/block_walker.py:178-182]()

## Data Flow in Traversal

The following diagram illustrates the data flow from a `Block` through the walker's handler dispatch mechanism.

```mermaid
flowchart LR
    subgraph InputSpace [AIL Block Space]
        B["Block"] --> S["Statement"]
        S --> E["Expression"]
    end

    subgraph CodeSpace [Code Entity Space]
        Walker["AILBlockWalker.walk()"]
        StmtDispatch["_handle_stmt()"]
        ExprDispatch["_handle_expr()"]

        S_Handler["_handle_Assignment()"]
        E_Handler["_handle_BinaryOp()"]
    end

    B --> Walker
    Walker --> StmtDispatch
    StmtDispatch --> S_Handler
    S_Handler --> ExprDispatch
    ExprDispatch --> E_Handler

    S_Handler -.->|Optional| NewS["New Statement"]
    E_Handler -.->|Optional| NewE["New Expression"]
```

**Sources:** [angr/ailment/block_walker.py:98-126](), [angr/ailment/block_walker.py:141-144](), [angr/ailment/block_walker.py:188-191]()

## Summary of Walker Capabilities

| Capability | `AILBlockWalker` | `AILBlockViewer` | `AILBlockRewriter` |
|------------|------------------|------------------|--------------------|
| Traversal  | Yes              | Yes              | Yes                |
| Read-only  | Yes              | Yes              | No                 |
| Rebuilding | Generic          | No               | Yes                |
| In-place   | No               | No               | Optional           |

**Sources:** [angr/ailment/block_walker.py:47-834]()

---

