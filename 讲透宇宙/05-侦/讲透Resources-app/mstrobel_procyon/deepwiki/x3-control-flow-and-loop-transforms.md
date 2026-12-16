<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · extra page Control Flow and Loop Transforms · fetched 2026-11-16 -->

# Control Flow and Loop Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstNode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstNode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java)

</details>



## Purpose and Scope

This page covers the group of Java AST transformation passes that restructure control flow constructs into idiomatic Java source. These transforms operate on the Layer 2 Java AST after `AstMethodBodyBuilder` has produced it from the optimized IR Block. They run sequentially as part of the `TransformationPipeline` and handle loops, break/continue routing, try-with-resources reconstruction, and variable declaration placement.

Transforms covered here:
- `ConvertLoopsTransform` — promotes `WhileStatement` nodes to `ForStatement`, `ForeachStatement`, and `DoWhileStatement`
- `BreakTargetRelocation` — converts raw `GotoStatement` nodes to labeled `break`/`continue`
- `TryWithResourcesTransform` — recognizes the Java 7 compiled try-with-resources pattern
- `NewTryWithResourcesTransform` — recognizes the Java 9+ compiled try-with-resources pattern
- `MergeResourceTryStatementsVisitor` — merges nested single-resource try-with-resources
- `DeclareVariablesTransform` — determines optimal variable declaration placement, backed by `DefiniteAssignmentAnalysis`

For the complete ordered list of all transforms and their categories, see [AST Transformation Pipeline](#3.6). For how the Java AST is constructed from the IR, see [Java AST Construction](#3.5). For the IR-level loop and goto handling that precedes this layer, see [IR AST: Construction, Type Analysis, and Optimization](#3.4).

---

## Position in the Transformation Pipeline

The six transforms documented here occupy positions 8–14 in the pipeline defined in `TransformationPipeline.createPipeline()`.

**Pipeline context around these transforms:**

```mermaid
flowchart LR
    prev["RemoveRedundantCastsTransform\n(position 7)"]
    CLT["ConvertLoopsTransform\n(8)"]
    BTR["BreakTargetRelocation\n(9)"]
    LCT["LabelCleanupTransform\n(10)"]
    TWRT["TryWithResourcesTransform\n(11)"]
    NTWRT["NewTryWithResourcesTransform\n(12)"]
    DVT["DeclareVariablesTransform\n(13)"]
    MRTS["MergeResourceTryStatementsVisitor\n(14)"]
    next["StringSwitchRewriterTransform\n(15)"]

    prev --> CLT --> BTR --> LCT --> TWRT --> NTWRT --> DVT --> MRTS --> next
```

The loop transforms must run before the resource transforms because `TryWithResourcesTransform` needs to recognize the iterator patterns that `ConvertLoopsTransform` may have altered. `DeclareVariablesTransform` runs after `TryWithResourcesTransform` so that resource variables are already in their final `try` resource list when declaration points are computed.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-81]()

---

## ConvertLoopsTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java`

`ConvertLoopsTransform` extends `ContextTrackingVisitor<Void>` and visits every `WhileStatement` in the Java AST. It uses the Java-level `ControlFlowGraphBuilder` (from `com.strobel.decompiler.languages.java.analysis`) to analyze control flow within the loop body, then attempts to match four patterns.

**Recognized patterns and outputs:**

```mermaid
flowchart TD
    subgraph input["Input WhileStatement forms"]
        W1["WhileStatement\nwith preceding assignment\nand trailing increment"]
        W2["WhileStatement\ncondition: it.hasNext()\nbody: it.next()"]
        W3["WhileStatement\ncondition: i < arr.length\nbody: arr[i]"]
        W4["WhileStatement\ncondition at bottom\n(jump structure)"]
    end

    subgraph output["Output Java AST node"]
        F1["ForStatement"]
        F2["ForeachStatement\n(Iterable)"]
        F3["ForeachStatement\n(array)"]
        F4["DoWhileStatement"]
    end

    W1 --> F1
    W2 --> F2
    W3 --> F3
    W4 --> F4
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java:1-64](), [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java:25-75]()

### while-to-for Conversion

When a `WhileStatement` is preceded by a compatible assignment (the initializer) and ends with an increment expression as the last statement in the body, `ConvertLoopsTransform` rewrites it into a `ForStatement`. The initializer is moved into the `ForStatement.initializers` slot, and the trailing increment is moved into the `ForStatement.iterators` slot.

This covers tests like class `E` in `LoopTests.java`, which produces a `for (int n = items.size(), i = 0; i < n; i++)` form.

### for-each over Arrays

When the while loop iterates over an integer index from `0` to `arr.length`, and the body accesses `arr[i]`, the transform replaces the loop with a `ForeachStatement`. The loop variable (`i`) and the array access expression (`arr[i]`) are used to synthesize the element variable declaration. This is the pattern produced by `javac` for source-level `for (T x : arr)` when `arr` is an array type.

Class `D` in `LoopTests.java` exercises this path:
```java
public void test(final String[] items) {
    for (final String item : items) { ... }
}
```

### for-each over Iterables

When the while loop condition is a call to `Iterator.hasNext()` and the body calls `Iterator.next()`, the transform recognizes this as a for-each over an `Iterable`. It produces a `ForeachStatement` whose iterable expression is the collection on which `.iterator()` was called. The element variable is typed from the return type of `next()`.

The transform handles not just `Iterable<T>` directly but also subtypes such as `List<T>` (class `B`) and user-defined subtypes (class `C`) as shown in `LoopTests.java`.

### do-while Detection

If the while loop's body always executes its condition test at the bottom (via a conditional jump back to the top), the loop is recognizable as a `do { ... } while (condition)` structure. The transform rewrites the `WhileStatement` into a `DoWhileStatement`.

---

## BreakTargetRelocation

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java`

After `ConvertLoopsTransform`, the AST may still contain `GotoStatement` nodes whose targets are labels at the end of loops or switch sections. `BreakTargetRelocation` converts those gotos into proper Java `break`/`continue` statements, optionally with labels.

The transform extends `ContextTrackingVisitor<Void>` and processes each method or constructor body independently.

**Algorithm:**

```mermaid
flowchart TD
    A["visitMethodDeclarationOverride\nor visitConstructorDeclaration"]
    B["runForMethod: collect all\nLabelStatement + GotoStatement nodes\ninto Map of LabelInfo"]
    C["For each LabelInfo:\nrun(LabelInfo)"]
    D["buildPath for each GotoStatement:\nwalk parent chain to method root"]
    E["rebuildPaths: build path stacks\nfor all gotos referencing this label"]
    F["findLowestCommonAncestor\nof all goto paths (gotoCommonAncestor)"]
    G["add label path; findLowestCommonAncestor\nof all paths including label (commonAncestor)"]
    H{{"commonAncestor is\nloop or switch?"}}
    I["Wrap loop/switch with LabeledStatement;\nreplace GotoStatement with\nBreakStatement or ContinueStatement"]
    J["leave as GotoStatement\n(no rewrite possible)"]

    A --> B --> C --> D --> E --> F --> G --> H
    H -- yes --> I
    H -- no --> J
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java:29-196]()

The internal `LabelInfo` class [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java:34-52]() tracks the `LabelStatement`, all `GotoStatement` nodes targeting it, and whether the label comes last in its block. Only labels that have associated goto statements are processed.

A label that is the target of gotos from within a single enclosing loop body will be converted to a loop label and the gotos become `break labelName` or `continue labelName`. When the label is at the end of a `SwitchSection`, the goto becomes a `break`. If the common ancestor is a plain `BlockStatement` with no loop/switch, no rewrite is possible.

---

## TryWithResourcesTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java`

The Java 7 compiler desugars `try (Resource r = init) { body }` into a try-catch-finally block. `TryWithResourcesTransform` detects this compiled form and reconstructs the source-level `try`-with-resources statement.

The transform extends `ContextTrackingVisitor<Void>` and checks `LanguageFeature` to skip processing when the decompiler is targeting a language version that does not support try-with-resources.

**Compiled Java 7 pattern matched:**

```mermaid
flowchart TD
    subgraph before["Before: Compiled TryCatchStatement structure"]
        RS["resource = init\n(J7_RESOURCE_INIT_PATTERN)"]
        SE["savedException = null\n(J7_CLEAR_SAVED_EXCEPTION_PATTERN)"]
        TRY["try { ... body ... }"]
        CATCH["catch (Throwable t) {\n  savedException = t;\n  throw t;\n}"]
        FIN["finally {\n  if (r != null) {\n    if (savedException != null) {\n      try { r.close(); } catch (...) { ... }\n    } else { r.close(); }\n  }\n}"]
        RS --> SE --> TRY --> CATCH
        TRY --> FIN
    end

    subgraph after["After: TryCatchStatement with resources"]
        TWR["try (Resource r = init) {\n  ... body ...\n}"]
    end

    before --> after
```

The static fields `J7_RESOURCE_INIT_PATTERN` and `J7_CLEAR_SAVED_EXCEPTION_PATTERN` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java:36-64]() define the pattern nodes. The `_tryPattern` field [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java:84-103]() holds the full `TryCatchStatement` pattern that must match the generated handler structure.

When the match succeeds, the resource variable declaration and the `savedException` variable are removed from the surrounding block, and the `TryCatchStatement.getResources()` collection is populated with the resource initializer.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java:34-196]()

---

## NewTryWithResourcesTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java`

Starting with Java 9, `javac` changed how try-with-resources is compiled. The new pattern does not emit the saved-exception / null-check structure. `NewTryWithResourcesTransform` handles this newer form.

This transform also extends `ContextTrackingVisitor<Void>` and guards itself with `LanguageFeature`. It uses a different set of patterns from `TryWithResourcesTransform` — notably importing `ParameterDefinition` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java:20-22]() to handle cases where the resource-close call is made via a synthetic parameter or local.

The two transforms are separate rather than combined because the bytecode structures they recognize have no overlap, and the newer form is simpler to match but distinct in shape.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java:35-100]()

---

## MergeResourceTryStatementsVisitor

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java`

When a method declares two or more resources in a single try-with-resources, the compiler may emit them as nested try statements:

```java
// Compiled form after TryWithResources transforms:
try (A a = ...) {
    try (B b = ...) {
        body
    }
}

// Target form:
try (A a = ...; B b = ...) {
    body
}
```

`MergeResourceTryStatementsVisitor` extends `ContextTrackingVisitor<Void>` and visits each `TryCatchStatement`. If the try block contains exactly one statement that is itself a `TryCatchStatement` with resources, and the outer block also has resources, the inner resources are merged into the outer resource list and the inner try is inlined.

The pattern `_emptyResource` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java:22-33]() uses `DeclaredVariableBackReference` to ensure the inner try's resource variable is the same one referenced in the outer block.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java:1-90]()

---

## DeclareVariablesTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java`

The IR-to-Java-AST bridge initially emits all variable declarations as uninitialized statements at the top of each method body. `DeclareVariablesTransform` relocates each declaration to the tightest enclosing scope where the variable is actually used, optionally converting assignment expressions into declaration-with-initializer, and marks variables as `final` when appropriate.

The class uses an internal `VariableToDeclare` record to collect placement decisions before applying mutations, so that removals do not interfere with insertions.

**Main execution flow:**

```mermaid
flowchart TD
    run["run(AstNode node)"]
    collect["Collect existing VariableDeclarationStatements\nfrom each BlockStatement\nRemove them from the block"]
    DAA["new DefiniteAssignmentAnalysis(context, block)"]
    dvib["declareVariableInBlock(analysis, block,\ntype, name, variable, allowPassIntoLoops)"]
    fdp["findDeclarationPoint(analysis, name,\nallowPassIntoLoops, block, declarationPoint, ...)"]
    recurse["canMoveIntoSubBlocks?\nRecurse into child BlockStatements"]
    vtd["Add VariableToDeclare entry\n(insertionPoint, replacedAssignment)"]
    analyze["analyze(VariableToDeclare v):\nnew DefiniteAssignmentAnalysis\n→ needsInitializer, isSingleAssignment"]
    insert["Insert VariableDeclarationStatement\nor replace AssignmentExpression"]
    final_["Add final modifier\nif isSingleAssignment"]
    init["Add default initializer\nif needsInitializer"]

    run --> collect --> DAA --> dvib
    dvib --> fdp --> recurse --> vtd
    vtd --> analyze
    analyze --> insert
    insert --> final_
    insert --> init
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java:42-380]()

### Placement Logic

`findDeclarationPoint` inspects the `DefiniteAssignmentAnalysis` results to find the statement where the variable is first used. If the variable is used only within a sub-block (e.g., inside a `for` body or one branch of an `if`), `canMoveVariableIntoSubBlocks` returns `true` and `declareVariableInBlock` recurses into that sub-block.

If the variable appears in a `ForStatement` initializer, `DeclareVariablesTransform` attempts to inline the declaration into the initializer directly via `tryConvertAssignmentExpressionIntoVariableDeclaration`.

The `allowPassIntoLoops` flag controls whether a variable can be pushed inside a loop body. Passing a variable into a loop that executes many times is valid Java, but only when the variable is not needed outside the loop.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java:286-379]()

### DefiniteAssignmentAnalysis

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java`

`DefiniteAssignmentAnalysis` builds a control flow graph of a Java AST `BlockStatement` and tracks the assignment state of a named variable at every CFG node. It is not the IR-level analysis; it operates on the Java AST using the `com.strobel.decompiler.languages.java.analysis.ControlFlowGraphBuilder`.

| State | Meaning |
|---|---|
| `DEFINITELY_ASSIGNED` | Variable is assigned on all paths reaching this point |
| `POTENTIALLY_ASSIGNED` | Variable is assigned on at least one, but not all, paths |
| `CODE_UNREACHABLE` | This node is not reachable in the CFG |

**Usage pattern from `DeclareVariablesTransform.analyze()`:**

```java
// DeclareVariablesTransform.java:149-170 (simplified)
DefiniteAssignmentAnalysis analysis = new DefiniteAssignmentAnalysis(context, block);
analysis.setAnalyzedRange(insertionPoint, block);
analysis.analyze(variableName);

boolean needsInitializer = !analysis.getUnassignedVariableUses().isEmpty();
// IsSingleAssignmentVisitor runs separately to count write sites
```

The `getUnassignedVariableUses()` method [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:151-153]() returns any `IdentifierExpression` nodes that read the variable while it is in `POTENTIALLY_ASSIGNED` state. If this list is non-empty, a default-value initializer must be emitted to avoid a compile error in the output source.

The `analyze()` method [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:176-211]() iterates over all CFG nodes using a worklist algorithm, propagating state along edges and recording any uses found in `POTENTIALLY_ASSIGNED` state.

The constructor [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:59-113]() also inserts CFG nodes for lambda body statements via `insertAnonymousMethods`, ensuring that variable assignment tracking works correctly in the presence of lambda expressions.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:40-211](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java:147-171]()

---

## Summary Table

| Transform | Extends | Key Output |
|---|---|---|
| `ConvertLoopsTransform` | `ContextTrackingVisitor<Void>` | `ForStatement`, `ForeachStatement`, `DoWhileStatement` |
| `BreakTargetRelocation` | `ContextTrackingVisitor<Void>` | `BreakStatement`, `ContinueStatement`, `LabeledStatement` |
| `TryWithResourcesTransform` | `ContextTrackingVisitor<Void>` | `TryCatchStatement` with resources (Java 7 pattern) |
| `NewTryWithResourcesTransform` | `ContextTrackingVisitor<Void>` | `TryCatchStatement` with resources (Java 9+ pattern) |
| `MergeResourceTryStatementsVisitor` | `ContextTrackingVisitor<Void>` | Merged `TryCatchStatement` resource list |
| `DeclareVariablesTransform` | `IAstTransform` (direct) | Scoped `VariableDeclarationStatement`, `final` modifiers |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-81]()

---

