<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/smda/SmdaConfig.py](src/smda/SmdaConfig.py)
- [src/smda/__init__.py](src/smda/__init__.py)
- [src/smda/common/FunctionCandidateManager.py](src/smda/common/FunctionCandidateManager.py)
- [src/smda/common/RecursiveDisassembler.py](src/smda/common/RecursiveDisassembler.py)
- [src/smda/common/SmdaFunction.py](src/smda/common/SmdaFunction.py)
- [src/smda/common/SmdaReport.py](src/smda/common/SmdaReport.py)
- [tests/testCandidateSafeguards.py](tests/testCandidateSafeguards.py)
- [tests/testCommonModels.py](tests/testCommonModels.py)
- [tests/testFailedGapResume.py](tests/testFailedGapResume.py)
- [tests/testFdeInteriorGaps.py](tests/testFdeInteriorGaps.py)
- [tests/testSmdaReportBuffer.py](tests/testSmdaReportBuffer.py)

</details>



This page defines codebase-specific terms, domain jargon, abbreviations, and architectural concepts used throughout the SMDA library, complete with code pointers to relevant classes, functions, and configuration parameters.

Sources: [README.md:2-9](), [src/smda/SmdaConfig.py:7-46]()

---

## Natural Language to Code Mappings

The following diagrams bridge high-level architectural concepts to concrete code entities in the SMDA repository.

Title: "Disassembly Lifecycle Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["BinaryLoading"]
        B["CandidateDiscovery"]
        C["RecursiveTraversal"]
        D["CFGMetrics"]
    end

    subgraph "Code Entity Space"
        A1["BinaryInfo"]
        B1["FunctionCandidateManager"]
        C1["RecursiveDisassembler"]
        D1["SmdaFunction"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
Sources: [src/smda/SmdaConfig.py:31-33](), [src/smda/common/FunctionCandidateManager.py:29-35](), [src/smda/common/RecursiveDisassembler.py:33-41](), [src/smda/common/SmdaFunction.py:75-83]()

Title: "Backend Architecture Mapping"
```mermaid
graph LR
    subgraph "Instruction Sets"
        X86["x86 / x64"]
        AArch64["AArch64"]
        ARM32["ARM (32-bit)"]
        DOTNET[".NET / CIL"]
        DEX["Dalvik"]
    end

    subgraph "Backend Classes"
        X86B["X86Backend"]
        AArch64B["AArch64Backend"]
        ARM32B["ArmBackend"]
        CILB["CilDisassembler"]
        DEXB["DalvikDisassembler"]
    end

    X86 --> X86B
    AArch64 --> AArch64B
    ARM32 --> ARM32B
    DOTNET --> CILB
    DEX --> DEXB
```
Sources: [README.md:9-12](), [src/smda/common/RecursiveDisassembler.py:33-41]()

---

## Core Domain Concepts

### Analysis Budget
A cooperative mechanism designed to prevent infinite loops or excessive resource consumption during recursive disassembly. It is polled between function candidates, between analysis passes, every 256 basic blocks within a function, and between tailcall resolutions [src/smda/SmdaConfig.py:25-31]().
*   **Configuration:** Controlled via `SmdaConfig.TIMEOUT` [src/smda/SmdaConfig.py:30-31]().

### Basic Block
A sequence of instructions possessing exactly one entry point and one exit point, represented in the report model by `SmdaBasicBlock` [src/smda/common/SmdaFunction.py:20-25]().

### Function Candidate
A potential starting address for a function identified during the initial discovery phase, prioritized and scored based on prologues, cross-references, and container metadata [src/smda/common/FunctionCandidateManager.py:1-11]().
*   **Implementation:** Managed by `FunctionCandidateManager` [src/smda/common/FunctionCandidateManager.py:29-35]() and architecture-specific subclasses.

### Gap Analysis
A secondary discovery pass that attempts to recover functions from unanalyzed executable areas ("gaps") left between successfully recovered functions in a binary image [README.md:20-23]().
*   **Implementation:** Handled via gap scanning routines in candidate managers using architectural padding definitions [src/smda/common/FunctionCandidateManager.py:53-57]().

Sources: [README.md:20-23](), [src/smda/SmdaConfig.py:25-31](), [src/smda/common/SmdaFunction.py:20-25](), [src/smda/common/FunctionCandidateManager.py:1-35](), [src/smda/common/FunctionCandidateManager.py:53-57]()

---

## Technical Jargon and Abbreviations

| Term / Jargon | Definition | Code Pointer |
| :--- | :--- | :--- |
| **API Reference** | Detected call to an external library function, resolved via database or IAT. | `SmdaFunction.apirefs` [src/smda/common/SmdaFunction.py:80-84]() |
| **Bitness** | CPU architecture execution mode (32-bit vs. 64-bit). | `BinaryInfo.bitness` [src/smda/common/SmdaReport.py:154-154]() |
| **Escaping** | Masking variable instruction components (like register variations or immediate offsets) to achieve position independence and support similarity hashing. | `IntelInstructionEscaper` [src/smda/common/SmdaFunction.py:23-27]() |
| **OpcHash** | Hash derived purely from instruction operation codes, ignoring operands. | `SmdaFunction` [src/smda/common/SmdaFunction.py:75-83]() |
| **PicHash** | Position-Independent Code hash generated from escaped function instructions. | `SmdaFunction` [src/smda/common/SmdaFunction.py:38-60]() |
| **Tailcall** | Compiler optimization replacing an inter-procedural function call with a direct jump (`jmp`). | `TailcallAnalyzer` [src/smda/common/RecursiveDisassembler.py:23-25]() |
| **TF-IDF** | Term Frequency-Inverse Document Frequency scoring used to evaluate mnemonic uniqueness across functions. | `MnemonicTfIdf` [src/smda/common/RecursiveDisassembler.py:50-51]() |

Sources: [src/smda/common/SmdaFunction.py:23-84](), [src/smda/common/FunctionCandidateManager.py:1-11](), [src/smda/common/RecursiveDisassembler.py:23-51](), [src/smda/common/SmdaReport.py:154-154]()

---

## Data Structures and Flow Architecture

The pipeline transforms raw bytes into structured reports through explicit architectural layers.

Title: "Data Flow Architecture"
```mermaid
graph TD
    RAW["RawBuffer"] --> LOAD["BinaryInfo"]
    LOAD --> CAND["FunctionCandidateManager"]
    CAND --> QUEUE["PriorityQueue"]
    QUEUE --> ENGINE["RecursiveDisassembler"]
    ENGINE --> STATE["FunctionAnalysisState"]
    STATE --> FINAL["SmdaReport"]

    subgraph "PerFunctionLoop"
        ENGINE
        STATE
    end
```
Sources: [src/smda/common/FunctionCandidateManager.py:29-45](), [src/smda/common/RecursiveDisassembler.py:33-41](), [src/smda/common/SmdaReport.py:68-115]()

### Control Flow Graph (CFG) Metrics

After initial function recovery, SMDA computes graph-theoretic metrics for each function to facilitate structural classification.

| Metric | Implementation | Purpose |
| :--- | :--- | :--- |
| **Dominator Tree** | `build_dominator_tree` | Establishes hierarchical control flow relationships and immediate dominators [src/smda/common/SmdaFunction.py:22-22]() |
| **Nesting Depth** | `get_nesting_depth` | Calculates maximum loop nesting level within the CFG [src/smda/common/SmdaFunction.py:22-22]() |
| **SCC (Strongly Connected Components)** | `Tarjan` | Identifies cyclic loops in the control flow graph [src/smda/common/SmdaFunction.py:25-25]() |

Sources: [src/smda/common/SmdaFunction.py:22-25]()