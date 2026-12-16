<!-- source: DeepWiki mcp.deepwiki.com · repo SteakEnthusiast/Supplementary-AST-Based-Deobfuscation-Materials · page 4 Dead Code Removal · fetched 2026-11-16 -->

# Dead Code Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js](Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js)
- [Dead Code Removal/Removing Unreferenced Variables/output.js](Dead Code Removal/Removing Unreferenced Variables/output.js)
- [Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js](Dead Code Removal/Removing Unreferenced Variables/unreferencedVariablesObfuscated.js)

</details>



## Purpose and Scope
This section covers techniques for eliminating dead, unreachable, or unreferenced code from JavaScript Abstract Syntax Trees (ASTs). Obfuscators frequently inject decoy variables, unreachable conditional blocks, empty statements, and constant expressions that never execute. Removing these artifacts reduces script size and simplifies downstream deobfuscation passes. 

The demos in this category utilize Babel's traversal and scope analysis APIs to identify safe-to-remove nodes without altering program semantics. For detailed implementations, refer to the child pages linked below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeadCodeElimination"] --> B["UnreferencedVariables"]
        A --> C["EmptyConstructs"]
        A --> D["UnreachableBranches"]
    end
    subgraph "CodeEntitySpace"
        B --> E["removedUnusedVariablesVisitor"]
        C --> F["EmptyStatement"]
        D --> G["evaluate()"]
    end
```
**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-37]()`

---

## 4.1 Removing Unreferenced Variables and Functions

Unreferenced variable declarations, function declarations, and uncalled expressions clutter the AST. The deobfuscator inspects each variable declarator and function declaration node, querying Babel's scope engine to check if the binding is referenced anywhere else in its scope. If a binding is marked as constant (`constant: true`) but has zero references (`referenced: false`), the node is pruned from the tree using `path.remove()`.

For detailed implementation, visitor structures, and before/after fixtures, see [Removing Unreferenced Variables and Functions](#4.1).

**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-34]()`

---

## 4.2 Empty Statements and Empty If/Else Branches

Obfuscation scripts often leave behind artifacts such as stray semicolons resulting in `EmptyStatement` nodes, or conditional blocks where the consequent or alternate branches have been emptied. These constructs carry no runtime behavior and serve only to inflate the AST. Pass visitors target these redundant syntactic constructs for structural cleanup.

For detailed visitor logic, node patterns, and before/after fixtures, see [Empty Statements and Empty If/Else Branches](#4.2).

**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:25-47]()`

---

## 4.3 If Statement & Logical Expression Simplification

Conditional blocks controlled by static, hardcoded boolean tests (e.g., `if (false)` or `if (true)`) create permanently unreachable execution paths. Similarly, logical expressions involving short-circuiting (`&&`, `||`) with constant operands can be evaluated statically. This sub-topic explores evaluating condition tests at deobfuscation time, unwrapping always-true branches, and discarding dead alternate branches.

For detailed evaluation strategies and transformation rules, see [If Statement & Logical Expression Simplification](#4.3).

**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:20-37]()`

---

```mermaid
graph TD
    subgraph "PipelineWorkflow"
        P1["Parser.parse"] --> P2["traverse(removedUnusedVariablesVisitor)"]
        P2 --> P3["scope.getBinding"]
        P3 --> P4["path.remove"]
        P4 --> P5["generate & beautify"]
    end
```
**Sources:**
- `[Dead Code Removal/Removing Unreferenced Variables/deobfuscator.js:20-47]()`

---

