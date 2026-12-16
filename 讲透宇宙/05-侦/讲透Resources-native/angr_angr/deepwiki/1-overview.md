<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [README.md](README.md)
- [angr/__init__.py](angr/__init__.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This wiki page provides an exhaustive technical introduction to **angr**, its core capabilities, architectural organization, and the interaction between its Python core and native Rust/C++ layers. For installation instructions and basic usage patterns, see [Getting Started](#2). For in-depth documentation of specific internal components, refer to the Core Architecture section ([Core Architecture](#3)) and subsequent chapters.

**Sources:** [angr/__init__.py:5-21](), [pyproject.toml:5-18]()

## What is angr

angr is a platform-agnostic, multi-architecture binary analysis framework written in Python 3 [angr/__init__.py:12-16](). It provides a comprehensive suite of tools for loading, inspecting, lifting, symbolically executing, and decompiling compiled binaries across multiple architectures (including x86, ARM, MIPS, and RISC-V) [pyproject.toml:7-18](). The framework unifies both static analysis techniques (such as control-flow and data-flow analysis) and dynamic symbolic execution into a single programmable ecosystem.

**Sources:** [angr/__init__.py:5-21](), [pyproject.toml:7-18]()

## Core Capabilities

angr provides the following major technical capabilities across its sub-packages:

| Capability | Description | Key Code Components |
|------------|-------------|---------------------|
| **Binary Loading** | Parse and load PE, ELF, Mach-O binaries and shared libraries | `cle.Loader`, `angr.project.Project` [angr/project.py:69-108]() |
| **Disassembly & IR Lifting** | Convert machine code to platform-independent intermediate representations | `pyvex.IRSB`, `angr.block.Block`, `pypcode.IRSB` [angr/block.py:6-17]() |
| **Control Flow Analysis** | Recover control flow graphs, basic blocks, and function boundaries | `CFGFast`, `CFGEmulated`, `FunctionManager` [angr/analyses/analysis.py:149-150]() |
| **Symbolic Execution** | Explore execution paths symbolically under mathematical constraints | `angr.sim_manager.SimulationManager`, `angr.sim_state.SimState` [angr/sim_manager.py:21](), [angr/sim_state.SimState] () |
| **Data Flow Analysis** | Track data dependencies, value sets, and reaching definitions | `ReachingDefinitions`, `DDG`, `VFG` [angr/analyses/analysis.py:152-165]() |
| **Decompilation** | Generate structured C-like pseudocode from raw binaries | `Decompiler`, `Clinic`, `CStructuredCodeGenerator` [angr/analyses/analysis.py:167-170]() |
| **Type & ABI Recovery** | Infer data types, struct layouts, and calling conventions | `SimType`, `SimCC`, `Typehoon` [angr/sim_type.py:1](), [angr/calling_conventions.py:1]() |
| **Binary Optimization** | Apply program transformations, dead code elimination, and outlining | `BinaryOptimizer`, `Reassembler`, `Outliner` [angr/__init__.py:100-110]() |

**Sources:** [angr/__init__.py:53-195](), [angr/project.py:69-111](), [angr/analyses/analysis.py:140-172]()

## High-Level Architecture

The following system architecture diagram bridges natural language concepts to concrete code entities, illustrating how user-facing interfaces interact with core framework layers, analysis engines, native Rust layers, and external dependencies:

Title: angr System Architecture
```mermaid
graph TB
    subgraph UserFacing["User-Facing Interfaces"]
        CLI["CLI [angr.__main__]"]
        API["Python API [angr.project.Project]"]
    end
    
    subgraph CoreFramework["Core Framework [angr.project]"]
        Project["Project [angr.project.Project]"]
        Factory["AngrObjectFactory [angr.factory.AngrObjectFactory]"]
        KB["KnowledgeBase [angr.knowledge_base.KnowledgeBase]"]
    end
    
    subgraph AnalysisLayer["Analysis Layer [angr.analyses]"]
        AnalysesHub["AnalysesHub [angr.analyses.analysis.AnalysesHub]"]
        CFGAnalyses["CFGFast / CFGEmulated"]
        DecompilerAnalyses["Decompiler / Clinic"]
        DataflowAnalyses["ReachingDefinitions / DDG"]
    end
    
    subgraph ExecutionLayer["Execution Layer [angr.engines]"]
        SimMgr["SimulationManager [angr.sim_manager.SimulationManager]"]
        SimState["SimState [angr.sim_state.SimState]"]
        Engines["UberEngine / VEX / Unicorn"]
    end
    
    subgraph NativeRustLayer["Native Rust Layer [angr.rustylib]"]
        RustClaripy["Claripy AST [angr.rustylib.claripy]"]
        RustAIL["Rust AIL & Graphs [angr.rust.analyses]"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        CLE["CLE Loader [cle.Loader]"]
        Z3["Z3 Solver [z3-solver]"]
        ArchInfo["archinfo [archinfo]"]
    end
    
    CLI --> Project
    API --> Project
    
    Project --> Factory
    Project --> KB
    Project --> AnalysesHub
    Project --> CLE
    
    Factory --> SimMgr
    Factory --> SimState
    
    AnalysesHub --> CFGAnalyses
    AnalysesHub --> DecompilerAnalyses
    AnalysesHub --> DataflowAnalyses
    
    SimMgr --> SimState
    SimState --> Engines
    
    Project --> RustClaripy
    Project --> ArchInfo
    
    SimState --> RustClaripy
    RustClaripy --> Z3
```

**Sources:** [angr/__init__.py:53-194](), [angr/project.py:69-111](), [angr/factory.py:38-51](), [angr/analyses/analysis.py:116-178]()

## Main Components

### Project: The Central Entry Point

The `angr.Project` class is the primary user-facing entry point for all binary analysis tasks [angr/project.py:69-72](). It coordinates binary loading via `cle.Loader` [angr/project.py:146-164](), manages the persistent `KnowledgeBase` [angr/project.py:193](), and provides factory methods (`angr.factory.AngrObjectFactory`) for creating symbolic states, callables, and simulation managers [angr/factory.py:38-41]().

The `Project` instance maintains references to:
- `project.loader`: The underlying `CLE` loader parsing the binary file format [angr/project.py:107-108]().
- `project.kb`: The `KnowledgeBase` storing recovered symbols, types, functions, and control flow graphs [angr/project.py:193]().
- `project.factory`: An `AngrObjectFactory` used to instantiate states, blocks, and simulation managers [angr/factory.py:38-45]().
- `project.analyses`: An `AnalysesHub` exposing available static and dynamic analyses [angr/project.py:100-101]().

**Sources:** [angr/project.py:69-164](), [angr/factory.py:38-51]()

### Knowledge Base: Persistent Analysis Results

The `KnowledgeBase` class (`angr.knowledge_base.KnowledgeBase`) acts as the central data store for all derived information about a binary [angr/__init__.py:193](). It segregates results into distinct knowledge plugins such as functions (`kb.functions`), variables (`kb.variables`), symbols (`kb.symbols`), and XREFs (`kb.xrefs`), allowing separate analysis passes to share and build upon common state without coupling.

**Sources:** [angr/__init__.py:193](), [angr/analyses/analysis.py:192]()

### Analysis Framework: Pluggable Analysis System

The `AnalysesHub` (`angr.analyses.analysis.AnalysesHub`) provides dynamic property-based access to all registered analyses [angr/analyses.py:116-127](). Analyses inherit from the base `Analysis` class (`angr.analyses.Analysis`), are registered via `register_analysis` [angr/__init__.py:169](), and are invoked directly on project attributes [angr/analyses/analysis.py:136-137]().

Built-in analyses span several major categories:
- Control Flow Recovery: `CFGFast`, `CFGEmulated` [angr/analyses/analysis.py:149-150]()
- Data Flow & Slicing: `ReachingDefinitions`, `DDG`, `VFG`, `Blade` [angr/analyses/analysis.py:152-165]()
- Decompilation Pipeline: `Decompiler`, `Clinic` [angr/analyses/analysis.py:167-170]()

**Sources:** [angr/analyses/analysis.py:116-172](), [angr/__init__.py:169-170]()

### Execution Engines: Symbolic and Concrete Execution

angr supports modular execution engines through `UberEngine` and dispatch mixins [angr/factory.py:54-61](). 
- **VEX Engine**: Translates instructions into VEX intermediate representation [angr/block.py:6-7]() and executes them symbolically using `SimState`.
- **Unicorn Engine**: Accelerates concrete execution via the native `unicorn` library binding [pyproject.toml:60]().
- **Procedure Engine**: Hooks function entry points to execute custom Python models (`SimProcedure`) [angr/factory.py:71]().

The `SimulationManager` (`angr.sim_manager.SimulationManager`) coordinates execution paths across various named collections called "stashes" (e.g., `active`, `deadend`, `avoid`) [angr/sim_manager.py:21]().

**Sources:** [angr/factory.py:51-72](), [angr/sim_manager.py:21](), [pyproject.toml:60]()

### Intermediate Representations

angr uses multiple intermediate representation (IR) layers to decouple binary instructions from machine-specific architectures:

Title: IR Transformation Pipeline
```mermaid
graph LR
    Binary["Binary Code"]
    VEX["VEX IR [pyvex.IRSB]"]
    AIL["AIL Block [angr.ailment.Block]"]
    Code["Pseudocode [CStructuredCodeGenerator]"]
    PCode["P-code [pypcode.IRSB]"]
    
    Binary -- "VEX Lifting" --> VEX
    Binary -- "P-code Lifting" --> PCode
    VEX -- "IRSBConverter" --> AIL
    PCode -- "P-code Converter" --> AIL
    AIL -- "Structurer & Structuring" --> Code
```

- **VEX IR**: The primary low-level, architecture-neutral IR provided by `pyvex` [angr/block.py:6-7]().
- **P-code**: Alternative low-level IR originating from Ghidra and integrated via `pypcode` [angr/block.py:14-17]().
- **AIL (Angr Intermediate Language)**: A high-level, statement-and-expression-based IR used extensively in the decompilation and optimization pipelines [angr/analyses/decompiler/utils.py:14-15]().

**Sources:** [angr/block.py:6-17](), [angr/analyses/decompiler/utils.py:14-15](), [pyproject.toml:37-38]()

## Entry Points

### Python API

The primary programmatic interface centers on `angr.Project` [angr/project.py:69]() and the factory/analysis attributes:

```python
import angr

project = angr.Project('/bin/ls', auto_load_libs=False)
cfg = project.analyses.CFGFast()
state = project.factory.entry_state()
simgr = project.factory.simulation_manager(state)
```

**Sources:** [angr/project.py:69-111](), [angr/factory.py:132-152]()

### Command-Line Interface

angr exposes a command-line interface via `angr.__main__` for rapid disassembly, decompilation, and MCP (Model Context Protocol) server hosting [angr/__main__.py:1-3](), [pyproject.toml:77-79]().

```bash
# Decompile a specific function from a binary
angr decompile /path/to/binary --functions main

# Disassemble a binary
angr disassemble /path/to/binary
```

**Sources:** [angr/__main__.py:1-20](), [pyproject.toml:77-79]()

## LLM Integration

angr includes built-in AI-assisted binary analysis support via `LLMClient` [angr/llm_client.py:1-5]() and the `angr-mcp` server [pyproject.toml:79](). This integration facilitates automated variable renaming, code explanation, and heuristic code refinement during decompilation.

**Sources:** [angr/llm_client.py:1-5](), [pyproject.toml:74-79]()

## Development Infrastructure

angr is developed using a modern Python and Rust toolchain:

| Component | Tool / Framework | Code Reference |
|-----------|------------------|----------------|
| **Build System** | `setuptools`, `setuptools-rust` | [pyproject.toml:1-15]() |
| **Linting & Formatting** | `ruff` | [pyproject.toml:135-194]() |
| **Testing Framework** | `pytest` | [pyproject.toml:216-220]() |
| **Native Rust Layer** | `native/angr/` (rustylib, clarirs) | [pyproject.toml:114-116]() |

**Sources:** [pyproject.toml:1-229](), [.github/workflows/ci.yml:1-75]()

## Error Handling

The framework defines an extensive exception hierarchy rooted in `AngrError` [angr/errors.py:5-6]() to report faults across analysis and execution layers:
- `AngrAnalysisError`: Base class for failures in static analyses [angr/errors.py:49-50]().
- `SimError`: Base class for errors occurring during symbolic execution [angr/errors.py:244-258]().
- `AngrCFGError`: Raised when control-flow graph recovery encounters inconsistent structures [angr/errors.py:134-135]().

**Sources:** [angr/errors.py:1-426](), [angr/__init__.py:55-164]()

---

