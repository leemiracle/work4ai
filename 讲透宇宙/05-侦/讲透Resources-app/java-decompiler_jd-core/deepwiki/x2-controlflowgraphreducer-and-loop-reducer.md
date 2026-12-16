<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · extra page ControlFlowGraphReducer and Loop Reducer · fetched 2026-11-16 -->

# ControlFlowGraphReducer and Loop Reducer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java](src/main/java/org/jd/core/v1/model/javafragment/ImportsFragment.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeParser.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ByteCodeUtil.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphMaker.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java)
- [src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java](src/main/java/org/jd/core/v1/service/fragmenter/javasyntaxtojavafragment/visitor/SearchImportsVisitor.java)
- [src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java](src/main/java/org/jd/core/v1/service/tokenizer/javafragmenttotoken/visitor/TokenizeJavaFragmentVisitor.java)

</details>



## Purpose and Scope

The reduction subsystem transforms a raw, unstructured control flow graph (CFG) consisting of jump instructions, basic blocks, and conditional branches into structured high-level constructs (`if`, `if-else`, `while`, `for`, `do-while`, and `switch` statements). This phase is orchestrated primarily by `ControlFlowGraphReducer` and `ControlFlowGraphLoopReducer`, working in tandem with `BasicBlock` and `Loop` models.

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19-62](), [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:19-63]()`

---

## ControlFlowGraphReducer Implementation

`ControlFlowGraphReducer` performs a recursive traversal of the `ControlFlowGraph` starting from the entry block (`cfg.getStart()`). It maintains a `BitSet` of visited basic block indices to prevent infinite loops during graph traversal.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CFGR["ControlFlowGraphReducer.reduce(ControlFlowGraph)"] --> StartBB["BasicBlock TYPE_START"]
        StartBB --> SwitchBlock["basicBlock.getType()"]
        SwitchBlock -->|TYPE_IF / TYPE_IF_ELSE| Next1["reduce(visited, basicBlock.getNext(), jsrTargets)"]
        SwitchBlock -->|TYPE_CONDITIONAL_BRANCH| CondBranch["ControlFlowGraphReducer.reduceConditionalBranch()"]
        SwitchBlock -->|TYPE_LOOP| LoopRed["ControlFlowGraphReducer.reduceLoop()"]
    end

    Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19-62]()
```

Depending on the `BasicBlock` type, `ControlFlowGraphReducer` dispatches to specialized reduction routines:
* `TYPE_START`, `TYPE_STATEMENTS`, `TYPE_IF`, `TYPE_IF_ELSE`, `TYPE_SWITCH`: Delegates directly to `reduce(visited, basicBlock.getNext(), jsrTargets)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:33-43]().
* `TYPE_CONDITIONAL_BRANCH`, `TYPE_CONDITION`: Aggregates consecutive conditions and routes to `reduceConditionalBranch(visited, basicBlock, jsrTargets)` [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:44-49]().
* `TYPE_LOOP`: Delegates to loop structuring handlers [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:56-57]().

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:19-62]()`

---

## Conditional Branch Aggregation and Structuring

When encountering conditional branches, `reduceConditionalBranch` repeatedly invokes `aggregateConditionalBranches` until no further boolean expression combinations (`&&`, `||`, ternary operators) can be folded. 

```mermaid
sequenceDiagram
    participant CFGR as ControlFlowGraphReducer
    participant BB as BasicBlock
    participant WD as WatchDog

    CFGR->>BB: reduceConditionalBranch(visited, basicBlock, jsrTargets)
    loop Aggregate
        CFGR->>BB: aggregateConditionalBranches(basicBlock)
    end
    CFGR->>WD: new WatchDog()
    alt next == branch
        CFGR->>BB: createIf(basicBlock, END, END, branch)
    else Single Successor Chain
        CFGR->>WD: check(nextNext, nextNext.getNext())
        CFGR->>BB: createIf(...) or createIfElse(...)
    end

    Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:64-154]()
```

The structuring algorithm inspects the immediate successor (`next`) and the branch target (`branch`) to determine whether to construct a simple `if`, an `if-else` block, or a ternary conditional expression (`TYPE_TERNARY_OPERATOR`).

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:64-154]()`

---

## Loop Reducer and Dominator Tree Analysis

`ControlFlowGraphLoopReducer` is responsible for identifying natural loops and structuring them into high-level loops (`while`, `for`, `do-while`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CFGLR["ControlFlowGraphLoopReducer"] --> Dominators["buildDominatorIndexes(ControlFlowGraph)"]
        Dominators --> Identify["identifyNaturalLoops(ControlFlowGraph, BitSet[])"]
        Identify --> Search["searchLoopMemberIndexes()"]
        Search --> BuildLoop["Loop Model Construction"]
    end

    Sources: [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:19-150]()
```

### Dominator Index Calculation
The method `buildDominatorIndexes` computes the dominator set for every `BasicBlock` in the CFG using an iterative data-flow fixed-point algorithm:
1. Initialize the entry block's dominator bitset to contain only the entry block [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:22-30]().
2. Initialize all other blocks' dominator bitsets to universal sets (all bits flipped) [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:31-35]().
3. Iteratively intersect predecessor dominator sets until convergence [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:41-60]().

### Natural Loop Identification
Once dominators are computed, `identifyNaturalLoops` checks for back-edges (where a block jumps to one of its dominators) [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:65-103](). For each back-edge found, loop members are aggregated, and a `Loop` structure is instantiated.

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphLoopReducer.java:19-166]()`

---

## Safety Mechanisms: WatchDog

During complex graph reductions where linear chains of basic blocks are scanned and validated (such as in `reduceConditionalBranch`), `WatchDog` instances protect the decompiler pipeline against infinite loops or malformed block sequences.

* **Cycle Detection**: `WatchDog.check` monitors traversal steps across block iterations [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:105]().
* **State Reset**: Successive traversal paths clear or re-initialize the watchdog state when moving across independent branch arms [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:133]().

Sources: `[src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/ControlFlowGraphReducer.java:79-108]()`

---

