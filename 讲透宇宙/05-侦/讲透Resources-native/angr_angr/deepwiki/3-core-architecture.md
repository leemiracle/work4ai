<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/analysis.py](angr/analyses/analysis.py)
- [angr/analyses/deobfuscator/string_obf_finder.py](angr/analyses/deobfuscator/string_obf_finder.py)
- [angr/analyses/disassembly.py](angr/analyses/disassembly.py)
- [angr/analyses/disassembly_utils.py](angr/analyses/disassembly_utils.py)
- [angr/block.py](angr/block.py)
- [angr/callable.py](angr/callable.py)
- [angr/engines/vex/lifter.py](angr/engines/vex/lifter.py)
- [angr/factory.py](angr/factory.py)
- [angr/misc/telemetry.py](angr/misc/telemetry.py)
- [angr/project.py](angr/project.py)
- [tests/analyses/test_disassembly.py](tests/analyses/test_disassembly.py)

</details>



This page explains the foundational components that all other features build upon. It provides an overview of how major subsystems—`Project`, `AngrObjectFactory`, `SimOS`, `KnowledgeBase`, `AnalysesHub`, and `Block`—interact to form the core architecture.

For detailed documentation, refer to the child pages:
- Binary loading, project management, and hooking: [Project API](#3.1)
- Analysis registration and execution: [Analysis Framework](#3.2)
- Persistent analysis state storage: [Knowledge Base](#3.3)
- Exception hierarchy and error handling patterns: [Error Handling](#3.4)
- Basic block and instruction representation: [Block Representation](#3.5)

## Architectural Overview

The angr framework centers around the `Project` class [angr/project.py:81](), which coordinates binary loading via CLE, symbolic execution via Claripy, CPU architecture modeling via Archinfo, and analysis execution. The system implements a hub-and-spoke pattern connecting core components.

Title: Project-Centric Core Architecture
```mermaid
graph TB
    Project["Project<br/>(angr/project.py)"]
    
    subgraph "External Dependencies"
        CLE["cle.Loader"]
        Claripy["claripy"]
        Archinfo["archinfo.Arch"]
    end
    
    subgraph "Core Components"
        Factory["AngrObjectFactory<br/>(angr/factory.py)"]
        SimOS["SimOS<br/>(angr/simos.py)"]
        KB["KnowledgeBase<br/>(angr/knowledge_base.py)"]
        AnalysesHub["AnalysesHub<br/>(angr/analyses/analysis.py)"]
    end
    
    Project --> CLE
    Project --> Claripy
    Project --> Archinfo
    Project --> Factory
    Project --> SimOS
    Project --> KB
    Project --> AnalysesHub
    
    AnalysesHub --> KB
```
Sources: [angr/project.py:69-111](), [angr/factory.py:38-51](), [angr/knowledge_base.py:147](), [angr/analyses/analysis.py:116-124]()

## Project API and Initialization

The `Project` class is the primary entry point for loading binaries and orchestrating analyses. It initializes the CLE loader, configures architecture parameters, sets up system-level emulation via `SimOS`, and maintains hooks [angr/project.py:81-164]().

For complete details on binary loading, project options, hooks, and `AngrObjectFactory`, see [Project API](#3.1).

Title: Project Entity and Factory Interaction
```mermaid
graph LR
    Proj["Project<br/>(angr/project.py)"] --> Factory["AngrObjectFactory<br/>(angr/factory.py)"]
    Factory --> EntryState["entry_state()<br/>(angr/factory.py)"]
    Factory --> BlankState["blank_state()<br/>(angr/factory.py)"]
    Factory --> BlockObj["block()<br/>(angr/factory.py)"]
    Factory --> Successors["successors()<br/>(angr/factory.py)"]
```
Sources: [angr/project.py:81-120](), [angr/factory.py:38-51](), [angr/factory.py:96-150]()

## Analysis Framework

Analyses are organized through the `AnalysesHub` [angr/analyses/analysis.py:114](), which exposes registered analysis classes as attributes or dictionary keys on `project.analyses`. All analysis implementations inherit from the base class `Analysis`.

For details on custom analysis development and execution pipelines, see [Analysis Framework](#3.2).

Sources: [angr/analyses/analysis.py:114-137](), [angr/analyses/analysis.py:178-195]()

## Knowledge Base

The `KnowledgeBase` system [angr/knowledge_base.py:147]() acts as the centralized repository for analysis results, storing discovered functions, variables, control flow graphs, and type information across disparate analysis routines.

For details on KB plugins and persistence mechanisms, see [Knowledge Base](#3.3).

Sources: [angr/knowledge_base.py:147](), [angr/project.py:255-256]()

## Error Handling

Angr defines a hierarchical exception structure rooted in `AngrError` [angr/errors.py:5](), categorizing failures across framework usage, simulation (`SimError`), and static/symbolic analyses (`AngrAnalysisError`).

For details on the exception hierarchy and recovery patterns, see [Error Handling](#3.4).

Sources: [angr/errors.py:1-50]()

## Block Representation

Code structures are modeled using classes like `Block` [angr/block.py:171]() for basic blocks and `DisassemblerBlock` [angr/block.py:32]() for target architecture instruction sequences (such as `CapstoneBlock` or `PCodeBlock`).

For details on instruction lifting and intermediate representations, see [Block Representation](#3.5).

Title: Block and Instruction Entity Mapping
```mermaid
graph TB
    Block["Block<br/>(angr/block.py)"] --> VEX["pyvex.IRSB"]
    Block --> Disasm["DisassemblerBlock<br/>(angr/block.py)"]
    Disasm --> Capstone["CapstoneBlock<br/>(angr/block.py)"]
    Disasm --> PCode["PCodeBlock<br/>(angr/block.py)"]
    Capstone --> Insn["CapstoneInsn<br/>(angr/block.py)"]
```
Sources: [angr/block.py:32-55](), [angr/block.py:86-128](), [angr/block.py:171-203]()

---

