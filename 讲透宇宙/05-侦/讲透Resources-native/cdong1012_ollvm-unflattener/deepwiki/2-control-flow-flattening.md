<!-- source: DeepWiki mcp.deepwiki.com · repo cdong1012/ollvm-unflattener · page 2 Control Flow Flattening · fetched 2026-11-16 -->

# Control Flow Flattening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document explains the control flow flattening (CFF) obfuscation technique as implemented by OLLVM (Obfuscator-LLVM) and how the OLLVM-unflattener tool identifies and recovers the original control flow structure. For information about the architecture of the unflattener tool itself, see [System Architecture](#3).

## 1. Introduction to Control Flow Flattening

Control flow flattening is an obfuscation technique that transforms the original flow of a function into a flat structure using a state variable and a dispatch mechanism. This makes it difficult for reverse engineers to understand the program's logic by obscuring the natural flow of execution.

In a normal program, functions have a natural structure with conditional branches, loops, and sequential execution. Control flow flattening disrupts this structure by redirecting all basic blocks through a central dispatcher.

```mermaid
flowchart TD
    subgraph "Normal Control Flow"
        A1["Entry Block"] --> B1["Condition Check"]
        B1 -->|"True"| C1["Block 1"]
        B1 -->|"False"| D1["Block 2"]
        C1 --> E1["Block 3"]
        D1 --> E1
        E1 --> F1["Exit Block"]
    end
```

```mermaid
flowchart TD
    subgraph "Flattened Control Flow"
        A2["Entry Block"] --> B2["Init State Var"]
        B2 --> C2["Dispatcher"]
        C2 -->|"state=1"| D2["Block 1"]
        C2 -->|"state=2"| E2["Block 2"]
        C2 -->|"state=3"| F2["Block 3"]
        C2 -->|"state=4"| G2["Exit Block"]
        D2 -->|"update state"| H2["Predispatcher"]
        E2 -->|"update state"| H2
        F2 -->|"update state"| H2
        H2 --> C2
    end
```

Sources: [README.md:7-8](), [unflattener/unflattener.py:22-60]()

## 2. Components of Flattened Control Flow

Control flow flattening consists of several key components:

1. **State Variable**: A variable that determines which block to execute next
2. **Dispatcher Block**: A central switch statement that routes execution based on the state variable
3. **Predispatcher Block**: A block that routes execution back to the dispatcher after updating the state variable
4. **Backbone Blocks**: The original basic blocks from the program containing the actual code logic

```mermaid
flowchart TD
    A["Entry Point"] --> B["Prologue Block"]
    B --> C["Dispatcher Block\n(Switch on State Var)"]
    C -->|"state=1"| D["Backbone Block 1"]
    C -->|"state=2"| E["Backbone Block 2"]
    C -->|"state=3"| F["Backbone Block 3"]
    D --> G["Predispatcher\n(Update State Var)"]
    E --> G
    F -->|"exit condition"| H["Exit Block"]
    F -->|"continue"| G
    G --> C
```

Sources: [unflattener/unflattener.py:324-336](), [unflattener/unflattener.py:187-229]()

## 3. Identifying Flattened Functions

The OLLVM-unflattener identifies flattened functions by calculating a "flattening score." This score is based on the ratio of dominated blocks to the total blocks in the control flow graph.

### 3.1 Flattening Score Calculation

The algorithm computes the dominator tree for the function and checks for back edges, which are characteristic of flattened control flow. A function with a score above 0.9 is considered flattened.

```mermaid
flowchart TD
    A["Calculate Flattening Score"] --> B["Compute Dominator Tree"]
    B --> C["Check for Back Edges"]
    C --> D["Calculate Ratio of\nDominated Blocks to Total Blocks"]
    D --> E{"Score > 0.9?"}
    E -->|"Yes"| F["Function is Flattened"]
    E -->|"No"| G["Function is Not Flattened"]
```

Sources: [unflattener/unflattener.py:22-60](), [unflattener/unflattener.py:109-112]()

## 4. Structure of OLLVM's Implementation

OLLVM implements control flow flattening by transforming the original control flow graph into a switch-case structure where:

1. The switch statement acts as the dispatcher
2. Each case represents one of the original basic blocks
3. The state variable is updated at the end of each basic block
4. A jump to the dispatcher occurs after each state update

### 4.1 Assembly-Level Structure

At the assembly level, the dispatcher typically involves:

- A comparison of the state variable with possible values
- A series of conditional jumps based on the comparison
- Jump targets pointing to original basic blocks

The predispatcher typically contains:
- Instructions to modify the state variable
- An unconditional jump back to the dispatcher

Sources: [unflattener/unflattener.py:231-315]()

## 5. Deobfuscation Process

The OLLVM-unflattener reverses the control flow flattening through several key steps:

```mermaid
flowchart TD
    A["Start Deobfuscation"] --> B["Calculate Flattening Score"]
    B --> C{"Score > 0.9?"}
    C -->|"No"| D["Skip Function"]
    C -->|"Yes"| E["Identify Predispatcher\n(Block with most predecessors)"]
    E --> F["Identify Dispatcher\n(Successor of Predispatcher)"]
    F --> G["Find State Variable\n(Second operand in first instruction)"]
    G --> H["Identify Backbone Blocks\n(Original program blocks)"]
    H --> I["Perform Symbolic Execution"]
    I --> J["Map State Values to Original Blocks"]
    J --> K["Reconstruct Original Control Flow"]
    K --> L["Generate Binary Patch"]
    L --> M["End"]
```

Sources: [unflattener/unflattener.py:317-505]()

### 5.1 Recovering the Original Control Flow

The recovery process involves:

1. **Finding the Predispatcher**: Identified as the block with the most predecessors
2. **Finding the Dispatcher**: The successor of the predispatcher
3. **Identifying the State Variable**: Located in the first instruction of the dispatcher
4. **Finding Backbone Blocks**: Original blocks from the program
5. **Symbolic Execution**: To trace the values of the state variable
6. **Mapping State Values to Blocks**: To determine the original execution order
7. **Reconstructing the CFG**: Rebuilding the original control flow structure

Sources: [unflattener/unflattener.py:324-336](), [unflattener/unflattener.py:369-454]()

### 5.2 State Variable Tracing

A critical part of the deobfuscation process is tracing the state variable through symbolic execution. This reveals the original order of basic blocks.

```mermaid
flowchart TD
    A["Initialize Symbolic Execution"] --> B["Start at Entry Block"]
    B --> C["Symbolically Execute Block"]
    C --> D{"Is a Backbone Block?"}
    D -->|"Yes"| E["Record State Variable Value"]
    D -->|"No"| F{"Is Predispatcher?"}
    E --> G["Map State Value to Block"]
    F -->|"Yes"| H["Get Next State Value"]
    F -->|"No"| I{"Is Conditional?"}
    G --> I
    H --> J["Map Current State to Next State"]
    I -->|"Yes"| K["Follow Both Paths"]
    I -->|"No"| L["Continue to Next Block"]
    J --> L
    K --> L
    L --> C
```

Sources: [unflattener/unflattener.py:362-454]()

### 5.3 Binary Rewriting

After recovering the original control flow, the unflattener must rewrite the binary to implement the changes. This is handled by the `BinaryRewriter` class:

1. The rewriter receives the recovered control flow information
2. It reorders the basic blocks according to the original flow
3. It generates patches to be applied to the binary
4. These patches replace the flattened control flow with the recovered structure

Sources: [unflattener/unflattener.py:502-505]()

## 6. Before and After Comparison

The following diagram shows the transformation from flattened to deobfuscated control flow:

```mermaid
flowchart TD
    subgraph "Flattened Control Flow"
        A1["Entry"] --> B1["Initialize\nState Var"]
        B1 --> C1["Dispatcher"]
        C1 -->|"state=1"| D1["Block 1"]
        C1 -->|"state=2"| E1["Block 2"]
        C1 -->|"state=3"| F1["Block 3"]
        C1 -->|"state=4"| G1["Exit"]
        D1 --> H1["Predispatcher\n(Update State=2)"]
        E1 --> I1["Predispatcher\n(Update State=3)"]
        F1 --> J1["Predispatcher\n(Update State=4)"]
        H1 --> C1
        I1 --> C1
        J1 --> C1
    end

    subgraph "Deobfuscated Control Flow"
        A2["Entry"] --> B2["Block 1"]
        B2 --> C2["Block 2"]
        C2 --> D2["Block 3"]
        D2 --> E2["Exit"]
    end
```

Sources: [README.md:74-84]()

## 7. Technical Details of the Recovery Implementation

The OLLVM-unflattener uses several key techniques to perform recovery:

### 7.1 Finding the Backbone Blocks

The `find_backbone_blocks` method identifies blocks that contain original program logic:

1. It identifies predecessors of the predispatcher as backbone blocks
2. It traces upward to find additional backbone blocks
3. It identifies function tail blocks (blocks with no successors)
4. It includes all these blocks in the final recovered CFG

Sources: [unflattener/unflattener.py:187-229]()

### 7.2 Symbolic Block Execution

The `symbex_block` method handles symbolic execution of individual blocks:

1. It handles conditional branches and CMOV instructions specially
2. It preserves stack pointer values across function calls
3. It extracts control flow conditions to identify branch targets

Sources: [unflattener/unflattener.py:231-315]()

### 7.3 CFG Recovery

The `recover_CFG` method orchestrates the entire recovery process:

1. It identifies structural elements of the flattened function
2. It uses symbolic execution to trace execution paths
3. It maps state values to original blocks
4. It reconstructs the original control flow
5. It generates a patch for the binary

Sources: [unflattener/unflattener.py:317-505]()

## 8. Summary

Control flow flattening is a powerful obfuscation technique that significantly complicates program analysis. The OLLVM-unflattener successfully recovers the original control flow by:

1. Identifying flattened functions using a heuristic score
2. Finding key structural elements (dispatcher, predispatcher, state variable)
3. Using symbolic execution to trace the values of the state variable
4. Mapping these values to original basic blocks
5. Reconstructing and patching the binary with the recovered control flow

By understanding both the obfuscation technique and the recovery process, reverse engineers can more effectively analyze programs protected by OLLVM's control flow flattening.

Sources: [README.md:7-14](), [unflattener/unflattener.py:317-505]()

---

