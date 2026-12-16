<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 7 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/__init__.py](angr/analyses/__init__.py)
- [angr/analyses/backward_slice.py](angr/analyses/backward_slice.py)
- [angr/analyses/binary_optimizer.py](angr/analyses/binary_optimizer.py)
- [angr/analyses/bindiff.py](angr/analyses/bindiff.py)
- [angr/analyses/boyscout.py](angr/analyses/boyscout.py)
- [angr/analyses/cdg.py](angr/analyses/cdg.py)
- [angr/analyses/datagraph_meta.py](angr/analyses/datagraph_meta.py)
- [angr/analyses/ddg.py](angr/analyses/ddg.py)
- [angr/analyses/reassembler.py](angr/analyses/reassembler.py)
- [angr/analyses/veritesting.py](angr/analyses/veritesting.py)
- [angr/analyses/vfg.py](angr/analyses/vfg.py)
- [angr/analyses/vsa_ddg.py](angr/analyses/vsa_ddg.py)
- [angr/annocfg.py](angr/annocfg.py)
- [angr/errors.py](angr/errors.py)

</details>



This page provides an overview of extension points and advanced usage patterns for developers customizing angr. These topics enable deep integration with angr's architecture for specialized binary analysis needs.

**Topics Covered:**
- **Custom Analysis Development** — Guide for creating custom analyses using the `Analysis` base class. [Custom Analysis Development](#7.1)
- **SimEngineLight and Custom Engines** — Lightweight engine framework for static analysis. [SimEngineLight and Custom Engines](#7.2)
- **Knowledge Base Plugins** — KB plugin architecture for persistent analysis state. [Knowledge Base Plugins](#7.3)
- **Block and Instruction Lifting** — Binary lifting to VEX/AIL and lifter architecture. [Block and Instruction Lifting](#7.4)
- **Binary Diffing and Comparison** — `FunctionDiff` and `BinDiff` capabilities. [Binary Diffing and Comparison](#7.5)
- **Binary Optimization, Outlining, and Loop Analyses** — `BinaryOptimizer`, `Outliner`, `LoopFinder`/`loop unroller`, and related code transformation analyses. [Binary Optimization, Outlining, and Loop Analyses](#7.6)
- **Reassembler** — Binary modification and patching. [Reassembler](#7.7)
- **MCP Server** — AI-Assisted binary analysis via Model Context Protocol. [MCP Server: AI-Assisted Binary Analysis](#7.8)
- **FLIRT Signature Matching** — Identifying library functions in stripped binaries. [FLIRT Signature Matching](#7.9)
- **AngrDB** — SQLite-backed project persistence. [AngrDB: Project Persistence](#7.10)
- **Deobfuscation and Malware Analysis** — Deobfuscator analyses for string and API obfuscation. [Deobfuscation and Malware Analysis](#7.11)
- **Distributed and Parallel Execution** — Distributed server/worker model and multiprocessing utilities. [Distributed and Parallel Execution](#7.12)

## Overview of Extension Points

angr's architecture provides multiple extension mechanisms for customizing behavior at different levels:

```mermaid
graph TB
    Project["Project"]
    
    Project --> ExtPoints["Extension Points"]
    
    ExtPoints --> AnalysisExt["Custom Analysis<br/>Analysis base class"]
    ExtPoints --> EngineExt["Custom Engine<br/>SimEngineLight"]
    ExtPoints --> KBExt["KB Plugin<br/>Plugin system"]
    ExtPoints --> LifterExt["Custom Lifter<br/>Lifter interface"]
    ExtPoints --> DiffExt["Binary Diffing<br/>BinDiff"]
    ExtPoints --> OptExt["Code Optimization<br/>BinaryOptimizer"]
    ExtPoints --> AsmExt["Reassembly<br/>Reassembler"]
    ExtPoints --> LLMExt["AI/LLM Integration<br/>MCP Server"]
    ExtPoints --> FlirtExt["FLIRT Signatures<br/>FlirtAnalysis"]
    ExtPoints --> DBEext["Project Persistence<br/>AngrDB"]
    ExtPoints --> DeobfExt["Deobfuscation<br/>Deobfuscator analyses"]
    ExtPoints --> DistExt["Distributed Execution<br/>Server/Worker"]
    
    AnalysisExt -.-> AnalysisHub["AnalysesHub<br/>register_analysis()"]
    EngineExt -.-> Engines["Engine dispatch<br/>VEX/AIL processing"]
    KBExt -.-> KB["KnowledgeBase<br/>Persistent state"]
    LifterExt -.-> Lifter["Lifting pipeline<br/>VEX/P-code"]
    DiffExt -.-> Comparison["Function/Binary<br/>comparison"]
    OptExt -.-> Transform["Code transformation<br/>optimization"]
    AsmExt -.-> Patching["Binary patching<br/>modification"]
    LLMExt -.-> MCP["MCP Server<br/>Contextual tools"]
    FlirtExt -.-> SignatureMatching["Library function<br/>identification"]
    DBEext -.-> Persistence["SQLite-backed<br/>storage"]
    DeobfExt -.-> MalwareAnalysis["Obfuscation<br/>detection/removal"]
    DistExt -.-> ParallelProcessing["State spilling<br/>multiprocessing"]
```

**Sources:** [angr/analyses/analysis.py:116-171](), [angr/__init__.py:169-178]()

<a name="7.1"></a>
## Custom Analysis Development

Custom analyses extend angr's capabilities by implementing domain-specific algorithms. The `Analysis` base class provides infrastructure for registration, error handling, and integration with the project and knowledge base. The `ForwardAnalysis` class [angr/analyses/forward_analysis.py:10]() is a specialized base class for analyses that traverse a graph (like a CFG or VFG) in a forward direction, managing states and job queues. Examples include `ReachingDefinitionsAnalysis` and `VFG`.

**Title: Analysis Registration and Factory Pattern**
```mermaid
graph LR
    register["register_analysis()"]
    AnalysesHub["AnalysesHub"]
    AnalysisFactory["AnalysisFactory[A]"]
    
    CustomClass["CustomAnalysis<br/>class definition"]
    Instance["Analysis instance"]
    
    CustomClass --> register
    register --> AnalysesHub
    AnalysesHub --> AnalysisFactory
    AnalysisFactory -->|"prep() wraps __init__"| Instance
    
    User["project.analyses.CustomAnalysis()"]
    User --> AnalysesHub
    
    Instance -->|"injects"| Attrs["project<br/>kb<br/>errors<br/>_fail_fast"]
```

Analyses are registered via `register_analysis()` [angr/analyses/analysis.py:169](), making them accessible as `project.analyses.AnalysisName()`. The `AnalysisFactory` [angr/analyses/analysis.py:180-188]() automatically injects `project`, `kb`, and error tracking.

For details, see [Custom Analysis Development](#7.1).
**Sources:** [angr/analyses/analysis.py:116-269](), [angr/__init__.py:169-176](), [angr/analyses/forward_analysis.py:10]()

<a name="7.2"></a>
## SimEngineLight and Custom Engines

`SimEngineLight` is a framework for creating static analysis engines that process IR statements without full symbolic simulation. It is used by analyses like reaching definitions and propagation. Custom engines can be developed by inheriting from `SimEngineLight` to define specific behaviors for different IR types or analysis goals.

| Component | File | Purpose |
|-----------|------|---------|
| `SimEngineLight` | [angr/engines/light/engine.py:51-74]() | Generic engine base |
| `SimEngineLightVEX` | [angr/engines/light/engine.py:143-476]() | VEX IR statement/expression processing |
| `SimEngineLightAIL` | [angr/engines/light/engine.py:527-1042]() | AIL statement/expression processing |

For details, see [SimEngineLight and Custom Engines](#7.2).
**Sources:** [angr/engines/light/engine.py:1-1042]()

<a name="7.3"></a>
## Knowledge Base Plugins

The `KnowledgeBase` uses a plugin architecture to store analysis results persistently. Custom plugins enable storage of domain-specific data structures, ensuring that analysis state (such as labels, cross-references, key definitions, runtime database information, and obfuscation details) can be managed and retrieved efficiently.

| Plugin | Attribute | Purpose |
|--------|-----------|---------|
| `FunctionManager` | `kb.functions` | Store `Function` objects [angr/knowledge_base.py:147]() |
| `VariableManager` | `kb.variables` | Store variable information |
| `CFGManager` | `kb.cfgs` | Store multiple CFG models |
| `XRefManager` | `kb.xrefs` | Store cross-references |
| `LabelManager` | `kb.labels` | Store address-to-name mappings |
| `KeyDefinitionManager` | `kb.key_definitions` | Store important definitions |
| `RuntimeDB` | `kb.rtdb` | Store runtime analysis data |
| `ObfuscationManager` | `kb.obfuscations` | Store obfuscation-related data |

For details, see [Knowledge Base Plugins](#7.3).
**Sources:** [angr/knowledge_base.py:1-147](), [angr/__init__.py:171-171]()

<a name="7.4"></a>
## Block and Instruction Lifting

The lifting subsystem converts machine code bytes to an intermediate representation (IR) such as VEX, P-code, or AIL. The `Block` class [angr/block.py:167]() provides a high-level interface to lifted IR with caching. The `vexer` and `lifter` architecture allows for flexible integration of different lifting backends and customization of the lifting process.

For details, see [Block and Instruction Lifting](#7.4).
**Sources:** [angr/block.py:167-167](), [angr/__init__.py:167-167]()

<a name="7.5"></a>
## Binary Diffing and Comparison

The `BinDiff` analysis [angr/analyses/bindiff.py:11]() compares two binaries or functions to identify similarities and differences in basic blocks and constants. It leverages various metrics and algorithms, including Levenshtein distance for instruction sequences and Euclidean distance for block attributes, to provide detailed comparison results. `FunctionDiff` is a related analysis for comparing individual functions.

| Feature | Code Entity |
|---------|-------------|
| BB Comparison | `differing_constants(block_a, block_b)` [angr/analyses/bindiff.py:160]() |
| Distance Metric | `_euclidean_dist` [angr/analyses/bindiff.py:51]() |
| Sequence Alignment | `_levenshtein_distance` [angr/analyses/bindiff.py:89]() |
| Normalized Levenshtein | `_normalized_levenshtein_distance` [angr/analyses/bindiff.py:111]() |
| Best Match Heuristic | `_is_better_match` [angr/analyses/bindiff.py:136]() |

For details, see [Binary Diffing and Comparison](#7.5).
**Sources:** [angr/analyses/bindiff.py:1-188]()

<a name="7.6"></a>
## Binary Optimization, Outlining, and Loop Analyses

`BinaryOptimizer` [angr/analyses/binary_optimizer.py:44]() provides a framework for transforming and optimizing binary code. It applies various optimization passes to the IR representation before potential reassembly. This includes analyses like `Outliner` for identifying and abstracting common code patterns, `LoopFinder` [angr/analyses/loopfinder.py:10]() for detecting loops, and `LoopUnroller` [angr/analyses/loop_unroller.py:10]() for unrolling them, which are crucial for simplifying complex control flow and improving analysis performance.

For details, see [Binary Optimization, Outlining, and Loop Analyses](#7.6).
**Sources:** [angr/analyses/binary_optimizer.py:44-44](), [angr/analyses/loopfinder.py:10](), [angr/analyses/loop_unroller.py:10]()

<a name="7.7"></a>
## Reassembler

The `Reassembler` analysis [angr/analyses/reassembler.py:15]() facilitates binary modification by identifying symbols, labels, and data to generate re-assemblable code. It provides utilities to represent different types of labels (`Label`, `FunctionLabel`, `DataLabel`, `ObjectLabel`) and manage their properties for accurate code generation. This is essential for binary patching and transformation tasks.

| Class | Purpose |
|-------|---------|
| `Label` | Basic address marker [angr/analyses/reassembler.py:143]() |
| `FunctionLabel` | Entry point marker [angr/analyses/reassembler.py:233]() |
| `DataLabel` | Memory data marker [angr/analyses/reassembler.py:213]() |
| `ObjectLabel` | Symbol for data objects [angr/analyses/reassembler.py:255]() |

For details, see [Reassembler](#7.7).
**Sources:** [angr/analyses/reassembler.py:1-269]()

<a name="7.8"></a>
## MCP Server: AI-Assisted Binary Analysis

The Model Context Protocol (MCP) server [angr/mcp/__main__.py:64]() exposes angr's capabilities to AI assistants. It provides tools for CFG recovery, decompilation, and cross-reference lookup, enabling AI models to interact with and leverage angr's analysis results. This includes session management, serializers for data exchange, and various transport mechanisms.

For details, see [MCP Server: AI-Assisted Binary Analysis](#7.8).
**Sources:** [pyproject.toml:64-64](), [angr/llm_client.py:54-54]()

<a name="7.9"></a>
## FLIRT Signature Matching

`FlirtAnalysis` [angr/analyses/flirt.py:10]() allows identifying library functions in stripped binaries using Fast Library Identification and Recognition Technology (FLIRT) signatures. This analysis is crucial for understanding the functionality of unknown code by matching known library patterns, even without symbol information.

For details, see [FLIRT Signature Matching](#7.9).
**Sources:** [angr/analyses/flirt.py:10]()

<a name="7.10"></a>
## AngrDB: Project Persistence

AngrDB [angr/__init__.py:95]() provides an SQLite-backed storage system for saving and loading complete angr projects, including the knowledge base and analysis results. It utilizes a serializer architecture, Protobuf schemas for structured data, vaults for secure storage, and pickling for Python object serialization, ensuring robust and efficient project persistence.

For details, see [AngrDB: Project Persistence](#7.10).
**Sources:** [angr/__init__.py:95-97](), [pyproject.toml:56-56]()

<a name="7.11"></a>
## Deobfuscation and Malware Analysis

The `deobfuscator` module [angr/analyses/deobfuscator/__init__.py:1]() provides a suite of analyses specifically designed for malware analysis and deobfuscation. This includes techniques for finding string obfuscations, detecting API obfuscation patterns, performing hash-lookup API deobfuscation, and applying related optimization passes to simplify obfuscated code.

For details, see [Deobfuscation and Malware Analysis](#7.11).
**Sources:** [angr/analyses/deobfuscator/__init__.py:1]()

<a name="7.12"></a>
## Distributed and Parallel Execution

angr supports distributed and parallel execution models to scale analyses across multiple machines or cores. This involves a server/worker architecture, state spilling mechanisms to manage memory usage, multiprocessing utilities for concurrent task execution, and logging/telemetry infrastructure for monitoring distributed analyses.

For details, see [Distributed and Parallel Execution](#7.12).
**Sources:** [angr/misc/multiprocessing.py:1]()

---

