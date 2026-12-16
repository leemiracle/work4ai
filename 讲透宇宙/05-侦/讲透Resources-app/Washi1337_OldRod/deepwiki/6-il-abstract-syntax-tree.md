<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 6 IL Abstract Syntax Tree · fetched 2026-11-16 -->

# IL Abstract Syntax Tree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/Ast/IL/ILAstBuilder.cs](src/OldRod.Core/Ast/IL/ILAstBuilder.cs)
- [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs](src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs)

</details>



The IL Abstract Syntax Tree (IL AST) layer serves as an intermediate representation between the low-level virtual machine Control Flow Graph (`ControlFlowGraph`) and the CIL recompilation stage. It abstracts away raw stack manipulations and VM register assignments into structured expressions, variables, basic blocks, and compilation units. 

For a complete breakdown of the child components, refer to the following sub-topics:
- [IL AST Node Model](#6.1)
- [IL AST Builder](#6.2)
- [Pattern Matching Framework](#6.3)
- [IL AST Transforms](#6.4)

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:31-66]()`, `[src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-78]()`

---

## 6.1. IL AST Node Model

The IL AST node model defines the hierarchical tree structures that represent method bodies after disassembly. At the root of this structure is `ILCompilationUnit`, which encapsulates control flow graphs, block collections, parameter definitions, and local variable scopes. Nodes encompass structured statements, expressions, variable references (`ILVariable`), parameters, phi nodes for SSA form, and explicit VM flags tracking (`FL` register variables).

Traversal and mutation of these structures are facilitated by visitor patterns, allowing analysis passes to inspect or rewrite nodes without coupling traversal logic to node definitions. For detailed information on node classes, hierarchies, and visitor interfaces, see [IL AST Node Model](#6.1).

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:68-104]()`

---

## 6.2. IL AST Builder

The `ILAstBuilder` class is responsible for ingesting a `ControlFlowGraph` along with `IFrameLayout` and `VMConstants` data, translating low-level stack-based instructions into an initial structured AST, and triggering the compilation unit's optimization passes (`BuildAst`) [src/OldRod.Core/Ast/IL/ILAstBuilder.cs:31-66](). 

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["ControlFlowGraph Input"] -->|BuildBasicAst| B["ILCompilationUnit"]
        B -->|DetermineVariables| C["IntroduceRegisterAndResultVariables"]
        C -->|BuildAstBlocks| D["Structured AST Blocks"]
        D -->|ApplyTransformations| E["Optimised ILAST"]
    end
```
*Figure 1: `ILAstBuilder` transformation flow from control flow graphs to optimised IL AST.*

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:31-66]()`

---

## 6.3. Pattern Matching Framework

To facilitate automated code refactoring and translation, OldRod implements a dedicated pattern matching framework built around the `ILAstPattern` hierarchy. This system allows transforms to query and match specific substructures—such as instruction sequences, complex expressions, variable usage patterns, and conditional branches—returning a `MatchResult` object. 

Pattern matching avoids brittle manual AST traversal code by declaratively defining shape requirements for rewrites. For details on pattern types and matching semantics, see [Pattern Matching Framework](#6.3).

Sources: `[src/OldRod.Core/Ast/IL/ILAstBuilder.cs:62-64]()`

---

## 6.4. IL AST Transforms

Once the basic AST is constructed, it undergoes an extensive pipeline of clean-up and optimization transforms managed by classes like `TransformLoop` [src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-78](). These passes clean up SSA artifacts, eliminate redundant phi nodes, inline local variables, normalise stack frame references, simplify boolean logic and flag operations, and minimise push sequences.

```mermaid
graph TD
    subgraph "Transform Pipeline Execution"
        F["TransformLoop"] -->|Iterate| G["IChangeAwareILAstTransform"]
        G -->|ApplyTransformation| H["SSARemovalAndPhiElimination"]
        H -->|NextPass| I["VariableInliningAndSimplification"]
    end
```
*Figure 2: Execution model of iterative passes inside `TransformLoop`.*

For details on individual transformation passes, visitor implementations, and simplification rules, see [IL AST Transforms](#6.4).

Sources: `[src/OldRod.Core/Ast/IL/Transform/TransformLoop.cs:22-92]()`

---

