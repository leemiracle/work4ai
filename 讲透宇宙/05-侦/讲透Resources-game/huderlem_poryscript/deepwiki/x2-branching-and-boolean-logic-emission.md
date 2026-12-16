<!-- source: DeepWiki mcp.deepwiki.com · repo huderlem/poryscript · extra page Branching and Boolean Logic Emission · fetched 2026-11-16 -->

# Branching and Boolean Logic Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [emitter/branch.go](emitter/branch.go)
- [emitter/emitter.go](emitter/emitter.go)

</details>



The branching and boolean logic emission system is responsible for lowering high-level Poryscript control flow (like `if`, `while`, and `switch`) into GBA assembly jump commands (`goto`, `goto_if_eq`, etc.). This process involves decomposing complex boolean expressions into a series of linear script chunks connected by a branching interface.

## The Brancher Interface

The core of branching emission is the `brancher` interface. It abstracts how a script chunk decides where to go next after its primary statements have executed.

| Implementation | Purpose |
| :--- | :--- |
| `jump` | A simple unconditional jump to a destination chunk. |
| `breakContext` | Handles `break` statements, jumping to the end of a loop or returning if no chunk remains. |
| `leafExpressionBranch` | Handles a single boolean comparison (e.g., `flag(FLAG_A)`) within an expression. |
| `switchBranch` | Handles `switch` statement logic using `switch` and `case` assembly commands. |

Sources: `[emitter/branch.go:12-15]()`, `[emitter/branch.go:24-26]()`, `[emitter/branch.go:44-46]()`, `[emitter/branch.go:67-71]()`, `[emitter/branch.go:102-107]()`

### Brancher Data Flow

The following diagram illustrates how the `Emitter` uses the `brancher` interface to resolve the destination of script chunks.

**Brancher Implementation Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'If FLAG_A is set, go to... '"]
        B["'Break out of the loop'"]
        C["'Switch based on VAR_TEMP'"]
    end

    subgraph "Code Entity Space"
        A --> LEB["leafExpressionBranch (emitter/branch.go)"]
        B --> BC["breakContext (emitter/branch.go)"]
        C --> SB["switchBranch (emitter/branch.go)"]

        LEB -- "calls" --> RFC["renderFlagComparison"]
        BC -- "emits" --> GOTO["goto [label]"]
        SB -- "emits" --> SW["switch [var]"]
    end
```
Sources: `[emitter/branch.go:49-59]()`, `[emitter/branch.go:74-89]()`, `[emitter/branch.go:110-136]()`, `[emitter/branch.go:158-165]()`

## Boolean Expression Emission

Poryscript supports compound boolean logic using `&&` (AND) and `||` (OR) operators. These are emitted using short-circuit evaluation logic.

### Comparison Rendering
When a `leafExpressionBranch` is rendered via `renderBranchComparison`, it dispatches to specific functions based on the `ast.OperatorExpression` type:

1.  **Flags**: Uses `goto_if_set` or `goto_if_unset` based on whether the expression checks for `TRUE` or `FALSE`.
2.  **Variables**: Emits a `compare` (or `compare_var_to_value` for strict comparisons) followed by a conditional jump command like `goto_if_eq`, `goto_if_lt`, etc.
3.  **Defeated**: Emits `checktrainerflag` followed by `goto_if 1` or `goto_if 0`.

Sources: `[emitter/branch.go:146-156]()`, `[emitter/branch.go:158-165]()`, `[emitter/branch.go:167-187]()`, `[emitter/branch.go:189-195]()`

### Short-Circuit Logic
Boolean logic is handled by creating "truthy" and "falsey" destinations for every leaf.
*   **AND (`&&`)**: If the first leaf is false, it immediately jumps to the `falsey` destination (short-circuit).
*   **OR (`||`)**: If the first leaf is true, it immediately jumps to the `truthy` destination (short-circuit).

This logic is implemented during the chunk creation phase in `emitter.go`, where `createBooleanExpressionChunks` recursively breaks down the `ast.BooleanExpression` tree.

Sources: `[emitter/emitter.go:503-518]()`, `[emitter/emitter.go:520-561]()`

## Switch Statement Emission

The `switchBranch` implementation handles the emission of `switch` blocks. It maps an `ast.SwitchStatement` to the engine's native `switch` and `case` assembly macros.

### Switch Logic Flow
1.  **Operand**: The variable being checked is emitted with the `switch` command.
2.  **Cases**: Each case is emitted as `case [value], [label]`.
3.  **Default**: If a `default` block exists, it is rendered as a `goto` at the end of the case list.
4.  **Fallthrough**: If no default exists and no cases match, the script jumps to the `destChunkID` (the logic following the switch).

**Switch Emission Architecture**
```mermaid
graph TD
    subgraph "AST Representation"
        SS["ast.SwitchStatement"]
        SS --> OP["Operand (token.Token)"]
        SS --> CS["Cases ([]*ast.Case)"]
    end

    subgraph "Emitter Logic"
        SB["switchBranch (emitter/branch.go)"]
        OP -- "populates" --> SB
        CS -- "populates" --> SCB["switchCaseBranch"]
    end

    subgraph "Assembly Output"
        SB -- "renderBranchConditions" --> SW_OUT["switch VAR_TEMP"]
        SCB -- "renderBranchConditions" --> CASE_OUT["case 1, label_1"]
    end
```
Sources: `[emitter/branch.go:102-107]()`, `[emitter/branch.go:110-124]()`, `[emitter/emitter.go:348-378]()`

## Implementation Details

### Jump Registration
The `brancher` interface methods accept a `registerJumpChunk func(int)` callback. This is critical for the `Emitter` to track which chunks are actually reachable. When a brancher renders a `goto` to a specific chunk ID, it calls this function to ensure that chunk is marked for inclusion in the final assembly output.

Sources: `[emitter/branch.go:13]()`, `[emitter/branch.go:31]()`, `[emitter/branch.go:54]()`, `[emitter/branch.go:75]()`

### Line Markers
If line markers are enabled (`-l` flag), the brancher calls `tryEmitLineMarker` before rendering comparison commands. This ensures that the generated assembly can be traced back to the specific line in the `.pory` source file where the `if` or `switch` condition was defined.

Sources: `[emitter/branch.go:111]()`, `[emitter/branch.go:115]()`, `[emitter/branch.go:147]()`

---

