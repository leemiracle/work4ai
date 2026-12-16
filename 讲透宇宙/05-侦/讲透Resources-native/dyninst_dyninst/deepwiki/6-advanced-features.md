<!-- source: DeepWiki mcp.deepwiki.com · repo dyninst/dyninst · page 6 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/hybridAnalysis.h](dyninstAPI/src/hybridAnalysis.h)
- [dyninstAPI/src/hybridCallbacks.C](dyninstAPI/src/hybridCallbacks.C)
- [dyninstAPI/src/hybridInstrumentation.C](dyninstAPI/src/hybridInstrumentation.C)
- [dyninstAPI/src/hybridOverwrites.C](dyninstAPI/src/hybridOverwrites.C)
- [parseAPI/src/BoundFactCalculator.C](parseAPI/src/BoundFactCalculator.C)
- [parseAPI/src/BoundFactCalculator.h](parseAPI/src/BoundFactCalculator.h)
- [parseAPI/src/BoundFactData.C](parseAPI/src/BoundFactData.C)
- [parseAPI/src/BoundFactData.h](parseAPI/src/BoundFactData.h)
- [parseAPI/src/IndirectASTVisitor.C](parseAPI/src/IndirectASTVisitor.C)
- [parseAPI/src/IndirectASTVisitor.h](parseAPI/src/IndirectASTVisitor.h)
- [parseAPI/src/IndirectAnalyzer.C](parseAPI/src/IndirectAnalyzer.C)
- [parseAPI/src/IndirectAnalyzer.h](parseAPI/src/IndirectAnalyzer.h)
- [parseAPI/src/JumpTableFormatPred.C](parseAPI/src/JumpTableFormatPred.C)
- [parseAPI/src/JumpTableFormatPred.h](parseAPI/src/JumpTableFormatPred.h)
- [parseAPI/src/JumpTableIndexPred.C](parseAPI/src/JumpTableIndexPred.C)
- [parseAPI/src/JumpTableIndexPred.h](parseAPI/src/JumpTableIndexPred.h)
- [parseAPI/src/SymbolicExpression.C](parseAPI/src/SymbolicExpression.C)
- [parseAPI/src/SymbolicExpression.h](parseAPI/src/SymbolicExpression.h)

</details>



This page documents the advanced capabilities in Dyninst that extend beyond basic binary instrumentation functionality. These features provide sophisticated mechanisms for security, complex control flow analysis, and program transformation.

For information about basic instrumentation APIs, see [API Usage](#7).
For information on core binary analysis, see [Binary Analysis](#3).

## Overview of Advanced Features

Dyninst's advanced features provide enhanced analysis and instrumentation capabilities:

```mermaid
graph TD
    subgraph "Dyninst Advanced Features"
        HI["Hybrid Instrumentation"]
        ICFA["Indirect Control Flow Analysis"]
        BFC["Bound Fact Calculation"]
        SE["Symbolic Expression Handling"]
    end
    
    HI -->|"uses results from"| ICFA
    ICFA -->|"relies on"| BFC
    BFC -->|"utilizes"| SE
```

## Hybrid Instrumentation

Hybrid Instrumentation is a security-focused instrumentation approach that protects analyzed code from being overwritten during execution. It provides mechanisms for dynamically detecting code modifications and enables secure instrumentation of self-modifying code.

### Operation Modes

Hybrid Instrumentation operates in two primary modes:

- **Defensive Mode** (`BPatch_defensiveMode`) - Protects analyzed code through memory page protection and shadows. Any attempted modification to instrumented code is detected.
- **Exploratory Mode** (`BPatch_exploratoryMode`) - Allows for more extensive analysis without the strict security mechanisms of defensive mode.

```mermaid
classDiagram
    class HybridAnalysis {
        -BPatch_hybridMode mode_
        -BPatch_process* proc_
        -HybridAnalysisOW* hybridow_
        +init() bool
        +instrumentFunction() bool
        +instrumentModule() bool
        +removeInstrumentation() void
        +badTransferCB() void
        +abruptEndCB() void
        +signalHandlerCB() void
    }
    
    class HybridAnalysisOW {
        -HybridAnalysis* hybrid_
        -std::set~owLoop*~ loops
        +overwriteAnalysis() void
        +deleteLoop() bool
        +instrumentOverwriteLoop() void
    }
    
    class owLoop {
        -int loopID_
        -HybridAnalysisOW* hybridow_
        -Address writeTarget_
        -bool activeStatus_
        -bool writesOwnPage_
        -std::set~BPatch_basicBlock*~ blocks
        +instrumentOverwriteLoop() void
    }
    
    HybridAnalysis --> "1" HybridAnalysisOW
    HybridAnalysisOW --> "*" owLoop
```

### Protection Mechanisms

Hybrid Instrumentation protects code through several mechanisms:

1. **Control Flow Monitoring**: Instruments code to detect unexpected control transfers
2. **Shadow Copies**: Maintains clean copies of original code to detect modifications
3. **Code Overwrite Detection**: Identifies loops that modify code and instruments them
4. **Signal Handler Management**: Tracks and instruments signal handlers to prevent exploits

### Self-Modifying Code Handling

The `HybridAnalysisOW` class provides specialized handling for self-modifying code:

1. Identifies loops that modify code in memory
2. Creates "overwrite loops" (`owLoop` objects) to track these modifications
3. Instruments these loops to monitor when and how code is modified
4. Synchronizes shadow copies with the original code when modifications occur

Sources: [dyninstAPI/src/hybridInstrumentation.C:101-285](), [dyninstAPI/src/hybridOverwrites.C:70-164](), [dyninstAPI/src/hybridCallbacks.C:53-96]()

## Indirect Control Flow Analysis

Indirect Control Flow Analysis resolves indirect jumps and calls, which is essential for creating accurate control flow graphs. This subsystem provides sophisticated analysis for determining the targets of indirect control transfers, with particular emphasis on jump tables.

### Architecture

```mermaid
classDiagram
    class IndirectControlFlowAnalyzer {
        -Function* func
        -Block* block
        -std::set~Block*~ reachable
        -ThunkData thunks
        +NewJumpTableAnalysis() bool
        -GetAllReachableBlock() void
        -FindAllThunks() void
        -ReadTable() void
    }
    
    class JumpTableFormatPred {
        -ParseAPI::Function* func
        -ParseAPI::Block* block
        -bool jumpTableFormat
        -bool findIndex
        -AbsRegion index
        -Assignment::Ptr indexLoc
        -AST::Ptr jumpTargetExpr
        +modifyCurrentFrame() bool
    }
    
    class JumpTableIndexPred {
        -ParseAPI::Function* func
        -ParseAPI::Block* block
        -AbsRegion index
        -bool findBound
        -StridedInterval bound
        +modifyCurrentFrame() bool
        +IsIndexBounded() bool
    }
    
    IndirectControlFlowAnalyzer ..> JumpTableFormatPred: uses
    IndirectControlFlowAnalyzer ..> JumpTableIndexPred: uses
```

### Jump Table Analysis Process

The `NewJumpTableAnalysis` method in `IndirectControlFlowAnalyzer` processes indirect jumps through these steps:

1. **Reachability Analysis**: Identifies all blocks that can reach the block containing the indirect jump
2. **Thunk Detection**: Identifies compiler-generated thunks that assist with addressing
3. **Jump Table Format Analysis**: Determines the structure of the jump table (base address + index * stride)
4. **Index Bound Analysis**: Calculates the lower and upper bounds of the index variable
5. **Table Reading**: Reads each entry in the jump table to identify potential targets

```mermaid
graph TD
    start[Indirect Jump Encountered] --> reach["GetAllReachableBlock()"]
    reach --> thunks["FindAllThunks()"]
    thunks --> format["Determine Jump Table Format"]
    format --> bounds["Calculate Index Bounds"]
    bounds --> read["Read Jump Table Entries"]
    read --> edges["Add Control Flow Edges"]
    
    format --> jump_format["JumpTableFormatPred"]
    bounds --> index_bounds["JumpTableIndexPred"]
    index_bounds --> bound_calc["BoundFactCalculator"]
```

### Thunk Analysis

Thunks are small code sequences generated by compilers to help with position-independent code and addressing. The `FindAllThunks` method analyzes instructions to identify thunks:

1. Scans all blocks that can reach the indirect jump
2. Identifies call instructions that have particular thunk patterns
3. Records register values stored by the thunk (often return addresses)
4. Uses this information during jump table analysis

Sources: [parseAPI/src/IndirectAnalyzer.C:65-214](), [parseAPI/src/IndirectAnalyzer.C:265-310](), [parseAPI/src/JumpTableFormatPred.C:16-67]()

## Bound Fact Calculation

Bound Fact Calculation is a data flow analysis framework that calculates possible value ranges for variables. This is crucial for determining the bounds of jump table indices and other indirect control flow constructs.

### Key Components

```mermaid
classDiagram
    class StridedInterval {
        +int64_t stride
        +int64_t low
        +int64_t high
        +Join() void
        +Add() void
        +Mul() void
        +And() void
        +Or() void
        +Intersect() void
    }
    
    class BoundFact {
        +map~AST::Ptr, StridedInterval*~ fact
        +vector~Relation*~ relation
        +Meet() void
        +GenFact() void
        +KillFact() void
        +ConditionalJumpBound() bool
    }
    
    class BoundFactsCalculator {
        -Function* func
        -GraphPtr slice
        -map~Node::Ptr, BoundFact*~ boundFactsIn
        -map~Node::Ptr, BoundFact*~ boundFactsOut
        +CalculateBoundedFacts() bool
        -DetermineAnalysisOrder() void
        -Meet() BoundFact*
        -CalcTransferFunction() void
    }
    
    BoundFactsCalculator --> BoundFact: uses
    BoundFact --> StridedInterval: contains
```

### Strided Intervals

The `StridedInterval` class represents a range of values with a specified stride:

- `stride`: The step between consecutive values
- `low`: The lower bound of the interval
- `high`: The upper bound of the interval

For example, the interval 2[0,8] represents the values {0, 2, 4, 6, 8}.

Special cases:
- `stride = 0`: Represents a single constant value
- `stride < 0`: Represents the empty set (bottom)

### Data Flow Analysis

The `BoundFactsCalculator` performs data flow analysis to calculate bounds:

1. **Analysis Order**: Determines the order of analysis by finding strongly connected components (SCCs)
2. **Meet Operation**: Combines facts from different paths by joining intervals
3. **Transfer Function**: Calculates how instructions affect bounds
4. **Fixed Point Iteration**: Iterates until a fixed point is reached

```mermaid
graph TD
    subgraph "BoundFactsCalculator::CalculateBoundedFacts()"
        determine["DetermineAnalysisOrder()"]
        analyze[["For each SCC in topological order"]]
        workList["Initialize worklist with SCC nodes"]
        
        subgraph "Fixed Point Iteration"
            node["Take node from worklist"]
            meet["Meet(node) - Combine incoming facts"]
            transfer["CalcTransferFunction() - Apply transfer function"]
            update["Update boundFactsOut"]
            add["Add successors to worklist"]
        end
        
        determine --> analyze
        analyze --> workList
        workList --> node
        node --> meet
        meet --> transfer
        transfer --> update
        update --> add
        add --"If changed"--> node
    end
```

Sources: [parseAPI/src/BoundFactCalculator.C:143-258](), [parseAPI/src/BoundFactData.C:19-61](), [parseAPI/src/BoundFactData.C:98-192]()

## Symbolic Expression Handling

Symbolic Expression Handling provides utilities for manipulating and analyzing symbolic expressions represented as abstract syntax trees (ASTs). This is essential for understanding program semantics during analysis.

### Abstract Syntax Trees

The system uses three main types of AST nodes:

- `VariableAST`: Represents variables like registers and memory locations
- `ConstantAST`: Represents constant values
- `RoseAST`: Represents operations (addition, multiplication, etc.)

```mermaid
classDiagram
    class AST {
        +getID()
        +numChildren()
        +format()
    }
    
    class VariableAST {
        +Variable val
    }
    
    class ConstantAST {
        +Constant val
    }
    
    class RoseAST {
        +ROSEOperation val
        +child(unsigned)
        +setChild(unsigned, AST::Ptr)
    }
    
    AST <|-- VariableAST
    AST <|-- ConstantAST
    AST <|-- RoseAST
```

### Key Operations

The `SymbolicExpression` class provides key operations for manipulating ASTs:

- `SimplifyAnAST`: Simplifies ASTs by folding constants and eliminating redundant operations
- `SubstituteAnAST`: Substitutes variables in ASTs
- `DeepCopyAnAST`: Creates deep copies of ASTs
- `ExpandAssignment`: Expands assignments into symbolic expressions

### AST Visitors

Various visitor classes traverse and analyze ASTs:

- `SimplifyVisitor`: Simplifies ASTs
- `BoundCalcVisitor`: Calculates bounds for expressions
- `JumpTableFormatVisitor`: Identifies jump table formats
- `JumpTableReadVisitor`: Reads jump table entries

```mermaid
classDiagram
    class ASTVisitor {
        +visit(RoseAST*) AST::Ptr
        +visit(VariableAST*) AST::Ptr
        +visit(ConstantAST*) AST::Ptr
    }
    
    class SimplifyVisitor {
        +visit(RoseAST*) AST::Ptr
    }
    
    class BoundCalcVisitor {
        +map~AST*, StridedInterval*~ bound
        +visit(RoseAST*) AST::Ptr
        +visit(VariableAST*) AST::Ptr
        +visit(ConstantAST*) AST::Ptr
        +IsResultBounded() bool
        +GetResultBound() StridedInterval*
    }
    
    class JumpTableFormatVisitor {
        +visit(RoseAST*) AST::Ptr
        +visit(VariableAST*) AST::Ptr
    }
    
    ASTVisitor <|-- SimplifyVisitor
    ASTVisitor <|-- BoundCalcVisitor
    ASTVisitor <|-- JumpTableFormatVisitor
```

Sources: [parseAPI/src/IndirectASTVisitor.C:8-96](), [parseAPI/src/IndirectASTVisitor.C:234-291](), [parseAPI/src/SymbolicExpression.C:14-46]()

## Feature Integration Example

The following example demonstrates how these advanced features work together to analyze an indirect jump:

1. **Hybrid Instrumentation** detects an indirect jump through the `badTransferCB` callback
2. The callback triggers **Indirect Control Flow Analysis** to analyze the jump
3. `IndirectControlFlowAnalyzer::NewJumpTableAnalysis` is called to analyze the jump table
4. The analyzer uses **Jump Table Format Analysis** to determine the structure of the jump table
5. **Bound Fact Calculation** is used to determine the bounds of the jump table index
6. **Symbolic Expression Handling** represents and analyzes the expressions involved
7. The analyzer reads the jump table entries to determine the potential targets
8. Control flow edges are added to the CFG for each target
9. **Hybrid Instrumentation** uses these edges to protect the code from being overwritten

```mermaid
sequenceDiagram
    participant HI as HybridAnalysis
    participant ICFA as IndirectControlFlowAnalyzer
    participant JTF as JumpTableFormatPred
    participant JTI as JumpTableIndexPred
    participant BFC as BoundFactsCalculator
    participant SE as SymbolicExpression
    
    HI->>HI: badTransferCB(point, target)
    HI->>ICFA: NewJumpTableAnalysis()
    ICFA->>ICFA: GetAllReachableBlock()
    ICFA->>ICFA: FindAllThunks()
    ICFA->>JTF: Format analysis
    JTF->>SE: Simplify expressions
    JTF-->>ICFA: Format information
    ICFA->>JTI: Index bound analysis
    JTI->>BFC: CalculateBoundedFacts()
    BFC->>SE: Symbolic evaluation
    BFC-->>JTI: Bound information
    JTI-->>ICFA: Index bounds
    ICFA->>ICFA: ReadTable()
    ICFA-->>HI: Target edges
    HI->>HI: Add edges to CFG
```

## Hybrid Instrumentation and Code Overwrite Protection

Hybrid Instrumentation provides additional capabilities specifically for detecting and handling code overwrites:

### Overwrite Loops

The `HybridAnalysisOW` class identifies and instruments loops that modify code:

1. Identifies loops that write to memory pages containing code
2. Creates `owLoop` objects to track these loops
3. Instruments the loops to monitor their behavior
4. Handles code modifications when they occur

```mermaid
graph TD
    subgraph "Code Overwrite Handling"
        detect["Detect write to code page"]
        analyze["overwriteAnalysis()"]
        create["Create owLoop"]
        instrument["instrumentOverwriteLoop()"]
        monitor["Monitor execution"]
        handle["Handle modification when detected"]
    end
    
    detect --> analyze
    analyze --> create
    create --> instrument
    instrument --> monitor
    monitor --> handle
```

### Shadow Synchronization

When code is modified, Hybrid Instrumentation can:

1. Synchronize shadow copies with modified code
2. Re-analyze the modified code to discover new functions
3. Re-instrument the new functions
4. Protect the new code from further modifications

Sources: [dyninstAPI/src/hybridOverwrites.C:70-209](), [dyninstAPI/src/hybridOverwrites.C:330-363]()

## Conclusion

Dyninst's advanced features provide sophisticated capabilities for binary analysis and instrumentation:

1. **Hybrid Instrumentation** provides secure instrumentation with code overwrite protection
2. **Indirect Control Flow Analysis** resolves complex control flow like jump tables
3. **Bound Fact Calculation** determines variable value ranges through data flow analysis
4. **Symbolic Expression Handling** manipulates and analyzes program expressions

These features work together to handle challenging binary analysis scenarios, making Dyninst a powerful tool for program analysis, instrumentation, and transformation.

---

