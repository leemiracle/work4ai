<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 4 Bytecode Analysis Pipeline · fetched 2026-11-16 -->

# Bytecode Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)

</details>



## Purpose and Scope

The Bytecode Analysis Pipeline is the core transformation system in CFR, responsible for converting raw Java bytecode instructions into structured, decompilable Java source code. This pipeline implements a four-stage transformation process (Op01→Op02→Op03→Op04) where each stage progressively refines the code representation from low-level bytecode to high-level structured statements.

This document covers the architecture and operation of the pipeline stages, the recovery system, and pipeline orchestration. For information about:
- Specific control flow analysis algorithms (loops, switches, conditionals), see [Control Flow Analysis](#7)
- Type system and inference, see [Type System](#6)
- Final output generation, see [Output Generation](#9)
- Structured statement representation, see [Structured Statement System](#11)

---

## Pipeline Architecture

The pipeline transforms bytecode through four distinct intermediate representations, each addressing different aspects of decompilation:

```mermaid
graph TB
    subgraph "Input"
        Raw["AttributeCode<br/>Raw Bytecode Bytes"]
    end
    
    subgraph "Stage 1: Op01"
        Op01["Op01WithProcessedDataAndByteJumps<br/>• JVMInstr objects<br/>• Jump targets identified<br/>• Simple instruction graph"]
    end
    
    subgraph "Stage 2: Op02"
        Op02["Op02WithProcessedDataAndRefs<br/>• Stack simulation (StackSim)<br/>• Exception blocks inserted<br/>• JSR/RET processing<br/>• Variable liveness analysis"]
    end
    
    subgraph "Stage 3: Op03"
        Op03["Op03SimpleStatement<br/>• SSA identifiers assigned<br/>• Loop detection<br/>• Switch expansion<br/>• Conditional structuring<br/>• Finally block extraction"]
    end
    
    subgraph "Stage 4: Op04"
        Op04["Op04StructuredStatement<br/>• Nested block hierarchy<br/>• Properly structured for output<br/>• Label extraction<br/>• Goto removal"]
    end
    
    subgraph "Recovery"
        Recovery["RecoveryOptions<br/>10 progressive strategies<br/>Applied on failure"]
    end
    
    Raw --> Op01
    Op01 -->|"createOp2()"| Op02
    Op02 -->|"convertToOp03List()"| Op03
    Op03 -->|"createInitialStructuredBlock()"| Op04
    
    Op02 -.->|failure| Recovery
    Op03 -.->|failure| Recovery
    Op04 -.->|failure| Recovery
    Recovery -.->|retry| Op01
```

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-240]()

---

## Stage 1: Op01 - Raw Bytecode Instructions

### Purpose

Op01 parses raw bytecode into individual instruction objects and builds the initial control flow graph with jump targets identified. This stage provides a simple instruction-level representation that maintains a 1:1 mapping to the original bytecode.

### Key Components

```mermaid
graph LR
    subgraph "Input"
        AttrCode["AttributeCode<br/>rawData: ByteData"]
    end
    
    subgraph "Op01 Construction"
        JVMInstr["JVMInstr enum<br/>• find(byte)"]
        Op01["Op01WithProcessedDataAndByteJumps<br/>• instr: JVMInstr<br/>• rawData: byte[]"]
    end
    
    subgraph "Graph Structure"
        Jumps["Jump Resolution<br/>• getAbsoluteIndexJumps()"]
    end
    
    AttrCode --> JVMInstr
    JVMInstr --> Op01
    Op01 --> Jumps
```

### Implementation

The `getInstrs()` method in `CodeAnalyser` constructs the Op01 list:

1. **Sentinel NOP**: Inserts a fake NOP at index -1 to ensure all instructions have a valid parent (used for exception block insertion) [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:264]().
2. **Instruction Parsing**: Iterates through raw bytecode, creating `Op01WithProcessedDataAndByteJumps` objects [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:255-274]().
3. **Jump Target Resolution**: Links source and target instructions through `addTarget()` and `addSource()` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:333-357]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:245-274](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:333-357]()

---

## Stage 2: Op02 - Stack Analysis and Exception Handling

### Purpose

Op02 simulates the JVM stack at each instruction, inserts exception handling blocks, processes JSR/RET subroutines, and performs variable liveness analysis.

### Stack Simulation

The `populateStackInfo()` process walks the instruction graph and simulates stack operations using `StackSim` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:24]().

```mermaid
graph TB
    Start["Start: Entry instruction<br/>empty StackSim"]
    
    subgraph "Per Instruction"
        GetDelta["instr.getStackDelta()"]
        Simulate["stackSim.getChange()"]
        Merge["Merge point?"]
    end
    
    subgraph "Stack Entry Tracking"
        Holder["StackEntryHolder"]
        Consumed["stackConsumed"]
        Produced["stackProduced"]
    end
    
    Start --> GetDelta
    GetDelta --> Simulate
    Simulate --> Holder
    Holder --> Consumed
    Holder --> Produced
    Simulate --> Merge
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:198-262]()

### Exception Block Insertion

The `insertExceptionBlocks()` method transforms exception table entries into explicit control flow using the `ExceptionAggregator` [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:363-394](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:1346-1544]()

---

## Stage 3: Op03 - SSA Form and Control Flow Structuring

### Purpose

Op03 converts the stack-based Op02 representation into SSA (Static Single Assignment) form and applies specialized rewriters to identify high-level control flow structures.

### SSA Identifier Assignment

The `assignSSAIdentifiers()` method gives each variable assignment a unique identifier using `SSAIdentifiers` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifiers.java]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:688-721]()

### Op03 Rewriters

After SSA assignment, a series of specialized rewriters transform the graph:

| Rewriter | Purpose | File |
|----------|---------|------|
| `LoopIdentifier` | Detect while/do-while loops | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java]() |
| `SwitchReplacer` | Convert RawSwitch to structured Switch | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java]() |
| `ConditionalRewriter` | Identify if/if-else patterns | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java]() |
| `FinallyRewriter` | Extract finally blocks | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/FinallyRewriter.java]() |

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:473-697]()

---

## Stage 4: Op04 - Structured Code Generation

### Purpose

Op04 converts the linear list of Op03 statements into a hierarchical tree of nested blocks suitable for Java source code output using `StructuredStatement` [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java]().

### Block Nesting Algorithm

The `buildNestedBlocks()` method walks the Op03 list and constructs a tree. When a block ends, the parent statement "claims" the block via `claimBlock()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:460-516]().

### Structural Transformations

After initial block nesting, Op04 applies transformations such as `StructuredGotoRemover` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/StructuredGotoRemover.java]() and `TryCatchTidier`.

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:733-786]()

---

## Recovery System

### Overview

CFR implements a recovery system that tries up to 10 different strategies (e.g., `recover0`, `recover0a`, `recoverPre1`) when decompilation fails [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-161]().

| Pass | Key Changes | Trigger |
|------|-------------|---------|
| `recover0` | `RECOVER_TYPECLASHES` | Baseline |
| `recover0a` | `FORCE_COND_PROPAGATE` | Always |
| `recoverPre1` | `FORCE_TOPSORT` | Always |
| `recoverIgnoreExceptions` | `IGNORE_EXCEPTIONS_ALWAYS` | User allowed |

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-161](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:199-226]()

### Decompiler Comments

Recovery actions are documented via `DecompilerComment` [src/org/benf/cfr/reader/util/DecompilerComment.java](). Common comments include `UNABLE_TO_STRUCTURE` and `AGGRESSIVE_TOPOLOGICAL_SORT`.

**Sources:** [src/org/benf/cfr/reader/util/DecompilerComment.java:1-95](), [src/org/benf/cfr/reader/util/DecompilerComments.java:1-48]()

---

## Pipeline Orchestration

### CodeAnalyser: The Pipeline Orchestrator

The `CodeAnalyser` class coordinates the entire pipeline via `getAnalysis()` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166](). It maintains the `analysed` state which caches the `Op04StructuredStatement` result [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:87]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166-239](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:291-914]()

---

