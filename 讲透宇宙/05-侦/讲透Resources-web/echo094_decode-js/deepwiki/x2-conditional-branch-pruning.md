<!-- source: DeepWiki mcp.deepwiki.com · repo echo094/decode-js · extra page Conditional Branch Pruning · fetched 2026-11-16 -->

# Conditional Branch Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/visitor/prune-if-branch.js](src/visitor/prune-if-branch.js)

</details>



Conditional Branch Pruning is an optimization technique within the decode-js framework that identifies and eliminates conditional statements with constant conditions. This visitor analyzes the AST nodes and replaces or removes conditional structures whose outcomes can be determined at transformation time, thereby simplifying the code structure and improving readability.

For related code cleanup techniques, see [Unused Variable Removal](#4.2.1) and [Unreachable Code Removal](#4.2.2).

## Overview and Purpose

The `PruneIfBranch` visitor targets two specific types of AST nodes:
- `IfStatement` nodes (traditional if-else statements)
- `ConditionalExpression` nodes (ternary expressions)

When these nodes contain conditions that can be statically evaluated (such as literal values or simple comparisons of literals), the visitor evaluates the condition and applies the appropriate transformation.

## Implementation Details

The conditional branch pruning functionality is implemented in `prune-if-branch.js` and consists of two main functions:

1. `pruneIfBranch`: The main visitor function that analyzes conditional statements
2. `clear`: A helper function that performs the actual node replacement based on the condition evaluation

The visitor identifies conditions that fall into two categories:
- Direct literals (string, number, boolean)
- Binary expressions where both operands are literals

Sources: [src/visitor/prune-if-branch.js:16-29]()

## Decision Logic

The visitor applies the following transformation rules based on the condition evaluation:

```mermaid
flowchart TD
    Start["Encounter conditional node"] --> CheckTest["Check test condition"]
    CheckTest --> IsPrunable{"Is condition statically\nevaluable?"}
    
    IsPrunable -->|"No"| NoAction["No pruning action"]
    IsPrunable -->|"Yes"| EvaluateCondition["Evaluate condition"]
    
    EvaluateCondition --> ConditionResult{"Condition result?"}
    
    ConditionResult -->|"True"| ReplaceWithConsequent["Replace with consequent\n(then branch)"]
    ConditionResult -->|"False"| HasAlternate{"Has alternate\n(else branch)?"}
    
    HasAlternate -->|"Yes"| ReplaceWithAlternate["Replace with alternate\n(else branch)"]
    HasAlternate -->|"No"| RemoveStatement["Remove entire statement"]
    
    ReplaceWithConsequent & ReplaceWithAlternate & RemoveStatement --> End["Continue AST traversal"]
    NoAction --> End
```

Sources: [src/visitor/prune-if-branch.js:1-30]()

## Transformation Process

The transformation process follows these specific rules:

1. **If condition is always true**:
   - Replace the entire conditional with its consequent (the "then" branch)
   - This is handled by the `clear` function when `toggle` is `true`

2. **If condition is always false and has an alternate**:
   - Replace the entire conditional with its alternate (the "else" branch)
   - This is handled by the `clear` function when `toggle` is `false` and the node has an alternate

3. **If condition is always false and has no alternate**:
   - Remove the entire conditional statement
   - This is handled by the `clear` function when `toggle` is `false` and the node has no alternate

Sources: [src/visitor/prune-if-branch.js:2-14]()

## Code Transformation Examples

The following diagram illustrates the before and after states of code transformations performed by this visitor:

```mermaid
graph TD
    subgraph "Before Pruning"
        A1["if (true) {"] --> B1["doSomething();"]
        A1 --> C1["} else {"]
        C1 --> D1["doSomethingElse();"]
        C1 --> E1["}"]
        
        F1["if (false) {"] --> G1["neverExecuted();"]
        F1 --> H1["}"]
        
        I1["const result = 5 === 5 ? 'equal' : 'not equal';"]
    end
    
    subgraph "After Pruning"
        A2["doSomething();"]
        
        F2["// Statement completely removed"]
        
        I2["const result = 'equal';"]
    end
```

### Example Scenarios

Here are some concrete examples of transformations:

| Before | After | Rule Applied |
|--------|-------|--------------|
| `if (true) { x = 1; } else { x = 2; }` | `x = 1;` | True condition |
| `if (false) { x = 1; } else { x = 2; }` | `x = 2;` | False condition with alternate |
| `if (false) { x = 1; }` | *statement removed* | False condition without alternate |
| `const x = 1 < 2 ? 'yes' : 'no';` | `const x = 'yes';` | Ternary with true condition |
| `const x = 'a' === 'b' ? 'yes' : 'no';` | `const x = 'no';` | Ternary with false condition |

Sources: [src/visitor/prune-if-branch.js:1-30]()

## Integration in the Visitor Pipeline

Conditional branch pruning is positioned among other AST visitors in the code cleanup process:

```mermaid
classDiagram
    class BabelVisitor {
        <<interface>>
        +visit(path)
    }
    
    class CodeCleanupVisitors {
        <<group>>
    }
    
    class CalculateConstantExp {
        +BinaryExpression.exit(path)
        +UnaryExpression.exit(path)
    }
    
    class DeleteUnusedVar {
        +VariableDeclarator(path)
    }
    
    class DeleteUnreachableCode {
        +BlockStatement(path)
    }
    
    class PruneIfBranch {
        +IfStatement(path)
        +ConditionalExpression(path)
    }
    
    BabelVisitor <|-- CalculateConstantExp
    BabelVisitor <|-- CodeCleanupVisitors
    
    CodeCleanupVisitors <|-- DeleteUnusedVar
    CodeCleanupVisitors <|-- DeleteUnreachableCode
    CodeCleanupVisitors <|-- PruneIfBranch
    
    note for PruneIfBranch "Exports handlers for IfStatement and ConditionalExpression"
```

The visitor is typically applied after constant expression calculation (which creates more opportunities for pruning) and works in conjunction with other cleanup visitors for maximum code simplification.

Sources: [src/visitor/prune-if-branch.js:37-40]()

## Technical Implementation Notes

1. The visitor uses `JSON.stringify` to safely convert literal values to strings before evaluation
2. The `eval` function is used to evaluate the constant expressions, but only in a controlled context where the inputs are known literals
3. The visitor effectively handles all conditional nodes that have static test conditions
4. As mentioned in the code comment, after applying this transformation, the code must be reloaded to update references

Sources: [src/visitor/prune-if-branch.js:23-28](), [src/visitor/prune-if-branch.js:32-36]()

## Practical Applications

This visitor is particularly useful for deobfuscation because:

1. Obfuscation tools often introduce redundant conditional branches to complicate code understanding
2. Removing these branches significantly improves code readability
3. It can expose hidden code paths that were obscured behind complex conditional logic
4. It works as a preliminary step before other more complex transformations

By pruning conditional branches with constant conditions, the deobfuscation process can produce cleaner and more maintainable code that better represents the original functionality.

---

