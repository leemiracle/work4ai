<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 2 Core Disassembly Engine · fetched 2026-11-16 -->

# Core Disassembly Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/FunctionCandidateManager.py](src/smda/common/FunctionCandidateManager.py)
- [src/smda/common/RecursiveDisassembler.py](src/smda/common/RecursiveDisassembler.py)
- [tests/testCandidateSafeguards.py](tests/testCandidateSafeguards.py)
- [tests/testFailedGapResume.py](tests/testFailedGapResume.py)
- [tests/testFdeInteriorGaps.py](tests/testFdeInteriorGaps.py)

</details>



The **Core Disassembly Engine** is the central orchestration layer of SMDA. It implements an architecture-agnostic recursive disassembly strategy that balances thoroughness with performance. The engine is designed to recover Control Flow Graphs (CFGs) from potentially messy inputs like memory dumps, where standard file headers might be missing or corrupted.

The primary entry point for this subsystem is the `RecursiveDisassembler` class [src/smda/common/RecursiveDisassembler.py:33-41](), which manages the lifecycle of disassembly across three distinct analysis passes.

Sources: [src/smda/common/RecursiveDisassembler.py:33-41]()

## Pipeline Architecture

The disassembly process is structured as a multi-pass pipeline managed by `RecursiveDisassembler` [src/smda/common/RecursiveDisassembler.py:33-41](). It coordinates between architecture-specific backends and high-level analysis components.

### Analysis Passes
1.  **Heuristic Pass:** Seeds initial function candidates based on entry points, exports, and known prologues via `FunctionCandidateManager` [src/smda/common/FunctionCandidateManager.py:29-35]().
2.  **Gap Pass:** Scans unassigned bytes between identified functions to find missed code, using architecture-specific sequences.
3.  **Tailcall Pass:** Refines function boundaries by identifying tail-call patterns that might otherwise be misidentified as jumps within a single function via `TailcallAnalyzer` [src/smda/common/RecursiveDisassembler.py:23-23]().

For a deep dive into the orchestration logic, analysis budgets, and gap reversion, see [RecursiveDisassembler and Analysis Pipeline](#2.1).

### The Orchestration Flow
The following diagram illustrates how the engine moves from raw binary data to a structured `DisassemblyResult`, bridging natural concepts to their corresponding code entities.

**Orchestration Flow from Binary to Disassembly Result**
```mermaid
graph TD
    InputBinary["Input Binary Data"] --> RecursiveDisassembler_analyzeBuffer["RecursiveDisassembler.analyzeBuffer()"]

    subgraph "RecursiveDisassembler Orchestration"
        RecursiveDisassembler_analyzeBuffer --> HeuristicPass["Heuristic Pass (FunctionCandidateManager)"]
        HeuristicPass --> GapPass["Gap Pass (Scan Unassigned Bytes)"]
        GapPass --> TailcallPass["Tailcall Pass (TailcallAnalyzer)"]
    end

    subgraph "Per-Function Analysis & Aggregation"
        HeuristicPass --> FunctionAnalysisState["FunctionAnalysisState (per function)"]
        FunctionAnalysisState --> ArchBackend["ArchBackend"]
        ArchBackend --> DisassemblyResult["DisassemblyResult (global aggregation)"]
    end

    DisassemblyResult --> SmdaReport["SmdaReport (Final Output)"]
```
Sources: [src/smda/common/RecursiveDisassembler.py:33-66](), [src/smda/DisassemblyResult.py:76-90](), [src/smda/common/FunctionCandidateManager.py:29-35]()

## Key Components

### RecursiveDisassembler
The `RecursiveDisassembler` is the primary driver [src/smda/common/RecursiveDisassembler.py:33-41](). It is responsible for:
*   Managing `LabelProvider` plugins for API and symbol resolution [src/smda/common/RecursiveDisassembler.py:68-89]().
*   Enforcing the analysis budget to prevent OOM or infinite loops on malformed binaries [src/smda/common/analysis_budget.py:9-9]().
*   Interfacing with the `ArchBackend` to perform instruction classification and jump table analysis [src/smda/common/RecursiveDisassembler.py:37-41]().

For details, see [RecursiveDisassembler and Analysis Pipeline](#2.1).

Sources: [src/smda/common/RecursiveDisassembler.py:9-66](), [src/smda/common/RecursiveDisassembler.py:68-89](), [src/smda/common/analysis_budget.py:9-9]()

### FunctionAnalysisState and DisassemblyResult
The `FunctionAnalysisState` tracks the state of a *single* function during its recursive traversal [src/smda/common/FunctionAnalysisState.py:20-30](). It maintains the `block_queue`, tracks `processed_bytes` to detect collisions, and manages the reconstruction of basic blocks [src/smda/common/FunctionAnalysisState.py:33-43](). Architecture-specific subclasses such as `FunctionAnalysisState` for Intel [src/smda/intel/FunctionAnalysisState.py:13-17](), Dalvik [src/smda/dalvik/DalvikFunctionAnalysisState.py:29-36](), and CIL [src/smda/cil/FunctionAnalysisState.py:9-17]() adapt block boundary rules.

The `DisassemblyResult` acts as the global aggregator [src/smda/DisassemblyResult.py:76-90](), storing the cumulative findings of the disassembler, including the `code_map`, `data_map`, `function_borders`, and cross-references [src/smda/DisassemblyResult.py:84-119](). For details on state lifecycle, collision detection, and architecture subclasses, see [FunctionAnalysisState and DisassemblyResult](#2.2).

### State and Aggregation Architecture
The following diagram shows how individual function states aggregate into the global result container.

**Function State to Disassembly Aggregation**
```mermaid
graph TD
    subgraph "Per-Function Analysis State"
        FunctionAnalysisState_Instance["FunctionAnalysisState"]
        FunctionAnalysisState_Instance -->|addInstruction()| InstructionTracking["Instruction Tracking (processed_bytes)"]
        FunctionAnalysisState_Instance -->|addCodeRef()| CodeReferences["Code References (code_refs_from)"]
        FunctionAnalysisState_Instance -->|finalizeAnalysis()| DisassemblyResult_Aggregator
    end

    subgraph "Global Disassembly Aggregator"
        DisassemblyResult_Aggregator["DisassemblyResult"]
        DisassemblyResult_Aggregator -->|stores| SmdaFunction_Collection["Collection of SmdaFunction objects"]
        DisassemblyResult_Aggregator -->|manages| CodeMap["MemoryMap (ins2fn)"]
        DisassemblyResult_Aggregator -->|manages| DataMap["DataMap (data_map)"]
    end
```
Sources: [src/smda/common/FunctionAnalysisState.py:20-55](), [src/smda/DisassemblyResult.py:76-119]()

## Data & Reference Tracking

The engine distinguishes between code and data through active reference tracking. Architecture backends use regex-based operand analysis to identify absolute memory references and book them as data in the `FunctionAnalysisState` [src/smda/common/FunctionAnalysisState.py:51-55]().

| Entity | Role | Source |
| :--- | :--- | :--- |
| `block_queue` | Addresses waiting to be disassembled as new blocks. | [src/smda/common/FunctionAnalysisState.py:33-33] |
| `instruction_start_bytes` | Set of addresses where valid instructions begin. | [src/smda/common/FunctionAnalysisState.py:40-40] |
| `jump_targets` | Targets of CFG redirection (used for block boundary detection). | [src/smda/common/FunctionAnalysisState.py:44-44] |
| `data_refs` | Tracked references to non-executable memory regions. | [src/smda/common/FunctionAnalysisState.py:52-52] |

Sources: [src/smda/common/FunctionAnalysisState.py:20-55]()

## Post-Disassembly Analysis
Once the recursive traversal is complete, SMDA performs higher-level graph analysis and candidate scoring:
*   **Function Candidate Management:** Prioritizing and scoring potential function starts using `FunctionCandidateManager`, supporting candidate queues, scoring tiers, and safeguards like `MAX_FUNCTION_CANDIDATES`. For details, see [Function Candidate Management](#2.3).
*   **CFG Metrics:** Construction of Lengauer-Tarjan dominator trees and Tarjan Strongly Connected Components (SCC) identification to calculate nesting depth and loop structures in `SmdaFunction`. For details, see [CFG Metrics: Dominator Trees, SCC, and Nesting Depth](#2.4).

Sources: [src/smda/common/RecursiveDisassembler.py:1-66](), [src/smda/common/FunctionAnalysisState.py:20-30](), [src/smda/DisassemblyResult.py:76-90]()

---

