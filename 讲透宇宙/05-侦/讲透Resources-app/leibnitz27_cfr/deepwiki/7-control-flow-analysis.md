<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 7 Control Flow Analysis · fetched 2026-11-16 -->

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java](src/org/benf/cfr/reader/bytecode/BytecodeMeta.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/GotoStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/GotoStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/WhileStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/WhileStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/JumpType.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/JumpType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredDo.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredDo.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredWhile.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredWhile.java)

</details>



## Purpose and Scope

Control Flow Analysis is responsible for identifying and structuring high-level control flow constructs (loops, switches, conditionals, and try-finally blocks) from the bytecode instruction graph. This analysis occurs primarily during the Op03 stage of the decompilation pipeline, transforming unstructured jump patterns into recognizable Java control flow statements.

For information about the overall transformation pipeline, see [Bytecode Analysis Pipeline](#4). For the Op03 stage specifically, see [Op03: SSA Form and Control Flow](#4.4). For Op04 structured code generation, see [Op04: Structured Code Generation](#4.5).

## System Architecture

Control flow analysis operates in two major phases: **Op03 Pattern Recognition** and **Op04 Block Nesting**. The Op03 phase identifies control flow patterns by analyzing jump patterns in the instruction graph, while Op04 builds the hierarchical nesting structure required for proper Java syntax.

```mermaid
graph TB
    subgraph "Op03 Pattern Recognition Phase"
        Op03List["Op03SimpleStatement List<br/>Linear Statement List"]
        
        subgraph "Block Analysis"
            BuildBlocks["buildBasicBlocks()<br/>Op03Blocks"]
            TopSort["doTopSort()<br/>Topological Ordering"]
        end
        
        subgraph "Pattern Detection"
            BackJumps["Back-Jump Detection<br/>Loop Candidates"]
            FwdJumps["Forward Jump Analysis<br/>Conditional Candidates"]
            MultiTgt["Multi-Target Detection<br/>Switch Candidates"]
        end
        
        subgraph "Rewriters"
            LoopId["LoopIdentifier<br/>identifyLoops1()"]
            SwitchRepl["SwitchReplacer<br/>replaceRawSwitches()"]
            CondRew["ConditionalRewriter<br/>identifyNonjumpingConditionals()"]
            FinalAnal["FinalAnalyzer<br/>identifyFinally()"]
        end
    end
    
    subgraph "Op04 Block Nesting Phase"
        Op04Create["createInitialStructuredBlock()<br/>Op04 Generation"]
        BlockNest["buildNestedBlocks()<br/>Hierarchical Structure"]
    end
    
    subgraph "Helper Systems"
        Block3["Block3<br/>Basic Block Container"]
        PeerTries["PeerTries<br/>Finally-Connected Tries"]
        FinallyGraph["FinallyGraphHelper<br/>Graph Isomorphism"]
        MiscUtils["Misc<br/>followNopGoto, etc."]
    end
    
    Op03List --> BuildBlocks
    BuildBlocks --> TopSort
    TopSort --> BackJumps
    TopSort --> FwdJumps
    TopSort --> MultiTgt
    
    BackJumps --> LoopId
    FwdJumps --> CondRew
    MultiTgt --> SwitchRepl
    TopSort --> FinalAnal
    
    BuildBlocks --> Block3
    FinalAnal --> PeerTries
    FinalAnal --> FinallyGraph
    LoopId --> MiscUtils
    
    LoopId --> Op04Create
    SwitchRepl --> Op04Create
    CondRew --> Op04Create
    FinalAnal --> Op04Create
    
    Op04Create --> BlockNest
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:32-123](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:41-82](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-98](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-106]()

## Op03 Phase: Block Building and Topological Sort

### Basic Block Construction

Basic blocks are constructed by grouping maximal sequences of statements where control flow enters at the beginning and exits at the end. CFR uses `Block3` as the intermediate container for these sequences during the Op03 restructuring phase.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:34-123]()

### Topological Sort with Cycle Handling

The `doTopSort` method orders basic blocks to minimize forward jumps while handling cycles (loops). It uses a "ready set" approach, preferring blocks with zero unprocessed parents. To handle cycles, it can "force" a child to be ready if it belongs to the same `BlockIdentifier` set, effectively identifying the loop entry point.

```mermaid
graph TB
    Input["Input: List&lt;Block3&gt;<br/>Unordered Blocks"]
    
    InitReady["Initialize ready set<br/>Add in.get(0)"]
    
    LoopStart{{"While allBlocks<br/>not empty"}}
    
    CheckReady{"ready.isEmpty()?"}
    
    TakeReady["next = getSingle(ready)"]
    TakeNext["next = getSingle(allBlocks)"]
    
    Process["Process next:<br/>- Add to output<br/>- Remove from allBlocks<br/>- Update children's sources"]
    
    CheckChildren{"For each child:<br/>sources.isEmpty()?"}
    
    AddReady["Add child to ready"]
    
    CheckForce{"Can stay in<br/>fromSet?"}
    
    ForceReady["forceChild.sources.clear()<br/>ready.add(forceChild)"]
    
    Output["Output: Sorted List&lt;Block3&gt;"]
    
    Input --> InitReady
    InitReady --> LoopStart
    LoopStart -->|Yes| CheckReady
    CheckReady -->|No| TakeReady
    CheckReady -->|Yes| TakeNext
    TakeReady --> Process
    TakeNext --> Process
    Process --> CheckChildren
    CheckChildren -->|Yes| AddReady
    CheckChildren -->|No| CheckForce
    AddReady --> CheckForce
    CheckForce -->|Yes| ForceReady
    CheckForce -->|No| LoopStart
    ForceReady --> LoopStart
    LoopStart -->|No| Output
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:34-123]()

### Block Ordering Heuristics

Heuristics are applied to ensure blocks with no targets appear after their sources, and to handle fall-through targets by potentially inserting `GotoStatement` objects.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:125-155]()

## Loop Identification

The `LoopIdentifier` class detects loop constructs by identifying back-jumps—jumps where the target index is less than or equal to the source index.

For details, see [Loop Identification](#7.1).

### Back-Jump Detection
CFR filters for statements with back-jumps using `Misc.HasBackJump` and identifies the target of these jumps as potential loop starts. It distinguishes between `WhileStatement` and `DoStatement` (do-while) based on whether the test condition precedes or follows the loop body.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:41-72](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:87-108]()

### Loop Overlap Handling
When loops overlap (e.g., a back-jump from one loop targets the start of another), `fixLoopOverlaps` extends the `BlockIdentifier` scope of the inner loop to encompass the required range, often converting back-jumps into `continue` statements.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:89-133]()

## Switch Statement Restructuring

`SwitchReplacer` handles the conversion of raw bytecode switch instructions into structured Java `switch` blocks.

For details, see [Switch Statement Restructuring](#7.2).

### Raw Switch Transformation
`RawSwitchStatement` objects are replaced with `SwitchStatement` and associated `CaseStatement` objects. The system then performs contiguity analysis to determine where `break` statements should be inserted and how cases fall through.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-98]()

### Duff's Device Handling
CFR includes a specific rewriter for Duff's Device patterns, which are switches that jump into the middle of loops. This is handled by `rewriteDuff`, which produces more legible code than standard duplication techniques.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:107-118]()

## Conditional Statement Rewriting

Conditionals are identified by analyzing `IfStatement` targets and their subsequent convergence points.

For details, see [Conditional Statement Rewriting](#7.3).

### If/Else Detection
The analysis identifies forward jumps and determines if they represent a simple `if` or an `if-else` structure. This involves tracking `BlockIdentifier` boundaries and using `ConditionalUtils` to simplify or negate conditions as needed.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:103-125](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java:52-83]()

## Try-Finally Block Analysis

Try-finally blocks are reconstructed by identifying duplicated code patterns at all exit points of a `TryStatement`.

For details, see [Try-Finally Block Analysis](#7.4).

### Finally Block Extraction
`FinalAnalyzer` identifies `TryStatement` instances with `Throwable` handlers. It uses `FinallyGraphHelper` to perform graph isomorphism matching between the code in the catch-all block and code at other exit points (returns, throws, or jumps out of the try).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-79](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:55-112]()

### Peer Try Identification
The `PeerTries` class tracks related try blocks that share the same finally logic, ensuring that nested or sequential tries are correctly associated with a single `finally` block in the structured output.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:86-106](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java:1-20]()

## Deterministic Jump Removal

As a cleanup pass, `RemoveDeterministicJumps` propagates literal values through the graph to resolve conditional jumps that can be determined at compile-time (e.g., `if (true)`).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java:27-42](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java:83-102]()

---

