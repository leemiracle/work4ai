<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [angr/__init__.py](angr/__init__.py)
- [angr/ailment/__init__.py](angr/ailment/__init__.py)
- [angr/ailment/block.py](angr/ailment/block.py)
- [angr/ailment/block_walker.py](angr/ailment/block_walker.py)
- [angr/ailment/converter_common.py](angr/ailment/converter_common.py)
- [angr/ailment/converter_pcode.py](angr/ailment/converter_pcode.py)
- [angr/ailment/converter_vex.py](angr/ailment/converter_vex.py)
- [angr/ailment/expression.py](angr/ailment/expression.py)
- [angr/ailment/manager.py](angr/ailment/manager.py)
- [angr/ailment/statement.py](angr/ailment/statement.py)
- [angr/ailment/tagged_object.py](angr/ailment/tagged_object.py)
- [angr/ailment/utils.py](angr/ailment/utils.py)
- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_emulated.py](angr/analyses/cfg/cfg_emulated.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/cfg_fast_soot.py](angr/analyses/cfg/cfg_fast_soot.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/cfg_manager.py](angr/knowledge_plugins/cfg/cfg_manager.py)
- [angr/knowledge_plugins/cfg/cfg_model.py](angr/knowledge_plugins/cfg/cfg_model.py)
- [angr/knowledge_plugins/cfg/cfg_node.py](angr/knowledge_plugins/cfg/cfg_node.py)
- [angr/knowledge_plugins/cfg/memory_data.py](angr/knowledge_plugins/cfg/memory_data.py)
- [angr/protos/cfg.proto](angr/protos/cfg.proto)
- [angr/utils/funcid.py](angr/utils/funcid.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/ailment/test_utils.py](tests/ailment/test_utils.py)
- [tests/analyses/cfg/test_cfgfast.py](tests/analyses/cfg/test_cfgfast.py)
- [tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py](tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py)

</details>



This page provides definitions and technical details for codebase-specific terms, jargon, and abbreviations used throughout the angr framework. It is intended to help onboarding engineers navigate the complex interactions between different analysis layers.

## Core Intermediate Representations

angr utilizes multiple levels of Intermediate Representation (IR) to facilitate different types of analysis.

### VEX
VEX is the primary low-level IR used by angr for symbolic execution and initial static analysis. It is a RISC-like, side-effect-free language that decomposes complex instructions (like x86's `PUSH`) into atomic operations.
*   **IRSB (IR Static Block)**: A basic block in VEX, containing a sequence of statements ending in a jump or exit [angr/engines/vex/lifter.py:49-49]().
*   **Statements & Expressions**: Statements represent actions with side effects (e.g., `WrTmp`, `Put`, `Store`), while expressions are side-effect-free computations (e.g., `Get`, `Load`, `Binop`) [angr/errors.py:122-130]().

Sources: [angr/errors.py:122-130](), [angr/engines/vex/lifter.py:49-49]()

### AIL (Angr Intermediate Language)
AIL is a high-level IR designed specifically for decompilation. Unlike VEX, AIL supports expressions of arbitrary depth and is designed to be transformed into a form resembling C code. AIL expressions and statements are implemented in Rust and exposed to Python via `angr.rustylib.ailment` [angr/ailment/expression.py:1-16](), [angr/ailment/statement.py:1-4]().
*   **AIL Block**: Similar to an IRSB but contains AIL statements [angr/analyses/decompiler/clinic.py:14-14]().
*   **VirtualVariable (vvar)**: Used in SSA-form AIL to represent registers or stack locations that have been "promoted" to variables [angr/analyses/decompiler/ail_simplifier.py:37-37]().

Sources: [angr/ailment/expression.py:1-16](), [angr/ailment/statement.py:1-4](), [angr/analyses/decompiler/clinic.py:14-14](), [angr/analyses/decompiler/ail_simplifier.py:37-37]()

### P-Code
An alternative low-level IR provided by the Ghidra decompiler engine. angr can use P-Code as an alternative to VEX for architectures not supported by VEX [angr/analyses/cfg/cfg_fast.py:66-66]().

Sources: [angr/analyses/cfg/cfg_fast.py:66-66]()

### Soot
The IR used for analyzing Java bytecode. angr's `SootAddressDescriptor` and `SootMethodDescriptor` allow the framework to perform CFG and dataflow analysis on Android/Java binaries [angr/analyses/cfg/cfg_base.py:30-30]().

Sources: [angr/analyses/cfg/cfg_base.py:30-30]()

---

## Control Flow Analysis

### CFG (Control Flow Graph)
A directed graph representing all paths that might be traversed through a program during execution.
*   **CFGFast**: A fast, heuristic-based CFG recovery that uses static analysis and linear scanning [angr/analyses/cfg/cfg_fast.py:76-150]().
*   **CFGEmulated**: A precise CFG recovery that uses symbolic execution to resolve indirect jumps and calls [angr/analyses/cfg/cfg_emulated.py:166-171]().
*   **CFGNode**: Represents a single basic block in the CFG [angr/knowledge_plugins/cfg/cfg_node.py:1-10]().
*   **SpillingCFG**: A CFG implementation designed to handle massive graphs by "spilling" nodes to disk (LMDB) to save memory [angr/knowledge_plugins/cfg/spilling_cfg.py:26-26]().

Sources: [angr/analyses/cfg/cfg_fast.py:76-150](), [angr/analyses/cfg/cfg_emulated.py:166-171](), [angr/knowledge_plugins/cfg/cfg_node.py:1-10](), [angr/knowledge_plugins/cfg/spilling_cfg.py:26-26]()

### VFG (Value Flow Graph)
A graph that tracks the flow of values (abstract states) through the program. It is more precise than a CFG but more computationally expensive.

Sources: [angr/errors.py:132-132]()

### DDG (Data Dependency Graph)
A graph where nodes are statements and edges represent data dependencies (e.g., Statement A defines a variable used by Statement B) [angr/errors.py:89-89]().

Sources: [angr/errors.py:89-89]()

### CDG (Control Dependency Graph)
A graph representing the control dependencies between blocks, often used in slicing to determine which branches affect a specific point in the program [angr/analyses/cfg/cfg_emulated.py:21-21]().

Sources: [angr/analyses/cfg/cfg_emulated.py:21-21]()

---

## Data Flow Analysis

### RDA (Reaching Definitions Analysis)
An analysis that determines which definitions of a variable can reach a particular point in the code [angr/analyses/reaching_definitions/reaching_definitions.py:1-10]().
*   **LiveDefinitions**: A state object in RDA that tracks which definitions are currently "alive" [angr/knowledge_plugins/key_definitions/live_definitions.py:1-10]().
*   **MultiValues**: A representation of a value that might come from multiple definitions or have multiple potential concrete values [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:1-10]().

Sources: [angr/analyses/reaching_definitions/reaching_definitions.py:1-10](), [angr/knowledge_plugins/key_definitions/live_definitions.py:1-10](), [angr/storage/memory_mixins/paged_memory/pages/multi_values.py:1-10]()

### SSA (Static Single Assignment)
A property of an IR where every variable is assigned exactly once. Clinic performs SSA transformation on AIL to simplify constant propagation and dead code elimination [angr/analyses/decompiler/clinic.py:103-122]().

Sources: [angr/analyses/decompiler/clinic.py:103-122]()

### Ssailification
The process of converting AIL into Static Single Assignment (SSA) form. This involves identifying and renaming variables such that each variable is assigned a value exactly once. This is a crucial step in the Clinic pipeline for enabling various optimizations and analyses.

Sources: [angr/analyses/decompiler/clinic.py:103-122]()

---

## Symbolic Execution & Simulation

### SimState
The fundamental object representing the "state" of a program at a specific point in time, including memory, registers, and the solver constraints [angr/sim_state.py:23-23]().

Sources: [angr/sim_state.py:23-23]()

### SimProcedure
A Python model of a library function (like `malloc` or `printf`). Instead of executing the actual machine code of the library, angr executes the Python code to update the `SimState` [angr/sim_procedure.py:39-40]().

Sources: [angr/sim_procedure.py:39-40]()

### SimCC (Calling Convention)
A class that describes how arguments are passed to functions and how return values are retrieved for a specific architecture and OS [angr/calling_conventions.py:179-179]().

Sources: [angr/calling_conventions.py:179-179]()

### SimulationManager
The engine that manages the exploration of states, organized into "stashes" (e.g., `active`, `deadended`, `found`) [angr/sim_manager.py:168-168]().

Sources: [angr/sim_manager.py:168-168]()

### Unicorn & Icicle
*   **Unicorn**: A CPU emulator used to accelerate symbolic execution by concretely executing blocks when no symbolic data is involved [pyproject.toml:60-60]().
*   **Icicle**: An alternative emulation engine, implemented in Rust, providing concrete execution capabilities [angr/rust/emulator.py:1-10]().

Sources: [pyproject.toml:60-60](), [angr/rust/emulator.py:1-10]()

---

## Decompilation Pipeline

### Clinic
The "AIL Transformation Pipeline". It takes raw AIL and applies dozens of optimization passes (SSA, propagation, variable recovery) to produce clean, high-level AIL [angr/analyses/decompiler/clinic.py:126-130]().

Sources: [angr/analyses/decompiler/clinic.py:126-130]()

### Structurer
Algorithms that convert a flat graph of blocks into structured C constructs (if/else, loops, switches).
*   **Phoenix**: A schema-based structurer [angr/analyses/decompiler/structuring/phoenix.py:1-10]().
*   **SAILR**: A modern structurer that improves upon Phoenix by reducing `goto` usage [tests/analyses/decompiler/test_decompiler.py:51-51]().
*   **DREAM**: An older structuring algorithm focused on loop recovery [tests/analyses/decompiler/test_decompiler.py:164-164]().

Sources: [angr/analyses/decompiler/structuring/phoenix.py:1-10](), [tests/analyses/decompiler/test_decompiler.py:51-51](), [tests/analyses/decompiler/test_decompiler.py:164-164]()

### ConditionProcessor
A component that simplifies complex boolean expressions used in branch conditions during decompilation [angr/analyses/decompiler/condition_processor.py:1-10]().

Sources: [angr/analyses/decompiler/condition_processor.py:1-10]()

### CStructuredCodeGenerator
The final stage that takes structured AIL nodes and emits C-like pseudocode [angr/analyses/decompiler/structured_codegen/c.py:73-74]().

Sources: [angr/analyses/decompiler/structured_codegen/c.py:73-74]()

---

## Infrastructure & Storage

### KB (Knowledge Base)
A persistent container for analysis results (CFGs, Functions, Variables) associated with a `Project` [angr/knowledge_base.py:147]().

Sources: [angr/knowledge_base.py:147]()

### AngrDB
A system for serializing an entire angr `Project` and its `KnowledgeBase` into a SQLite database using **Protobuf** for efficient storage of complex objects [angr/errors.py:95-97](), [pyproject.toml:56-56]().

Sources: [angr/errors.py:95-97](), [pyproject.toml:56-56]()

### Protobuf
A language-neutral, platform-neutral, extensible mechanism for serializing structured data. Used by AngrDB for efficient storage and retrieval of complex objects [pyproject.toml:11-11]().

Sources: [pyproject.toml:11-11]()

### LMDB (Lightning Memory-Mapped Database)
Used by `SpillingCFG` to store massive control flow graphs that exceed available RAM [pyproject.toml:38-38]().

Sources: [pyproject.toml:38-38]()

### FLIRT (Fast Library Identification and Recognition Technology)
A system for identifying library functions in stripped binaries using byte-pattern signatures [angr/knowledge_plugins/functions/function.py:67-67]().

Sources: [angr/knowledge_plugins/functions/function.py:67-67]()

### MCP (Model Context Protocol)
A server implementation that allows LLMs (Large Language Models) to interact with angr's analysis tools [pyproject.toml:64-64]().

Sources: [pyproject.toml:64-64]()

---

## Native Rust Layer

### clarirs
The Rust-based constraint solver that is vendored and built as part of `angr.rustylib`. It provides the core symbolic execution capabilities and is aliased as `angr.claripy` [angr/__init__.py:28-41]().

Sources: [angr/__init__.py:28-41]()

### rustylib
The Python package that exposes the native Rust components of angr. This includes the AIL implementation, parts of the CFG, and the clarirs solver [angr/__init__.py:35-35]().

Sources: [angr/__init__.py:35-35]()

### Typehoon
The Rust-based type inference engine. It operates on AIL, infers types for variables and expressions, and translates them back to `SimType` objects [angr/rust/typehoon.py:1-10]().

Sources: [angr/rust/typehoon.py:1-10]()

---

## Technical Mapping Diagrams

### Decompilation Data Flow
The following diagram maps the transformation of code from binary form to structured C.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["Machine Code"]
        HighLevel["C Pseudocode"]
    end

    subgraph "Code Entity Space"
        VEX["VEX IRSB"]
        PCode["P-Code"]
        AIL["AIL Block (angr.rustylib.ailment.Block)"]
        Ssailification["Ssailification (SSA Transformation)"]
        Clinic["Clinic Analysis"]
        Typehoon["Typehoon (Type Inference)"]
        Structurer["SAILR/Phoenix/DREAM Structurer"]
        CodeGen["CStructuredCodeGenerator"]
    end

    Binary -->|"Lifting"| VEX
    Binary -->|"Lifting"| PCode
    VEX -->|"Conversion (IRSBConverter)"| AIL
    PCode -->|"Conversion (IRSBConverter)"| AIL
    AIL --> Ssailification
    Ssailification --> Clinic
    Clinic -->|"Optimization Passes"| Clinic
    Clinic --> Typehoon
    Typehoon --> Clinic
    Clinic --> Structurer
    Structurer -->|"Region Identification"| CodeGen
    CodeGen --> HighLevel
```
**Sources:** [angr/analyses/decompiler/clinic.py:103-122](), [angr/analyses/decompiler/structured_codegen/c.py:73-81](), [angr/engines/vex/lifter.py:49-49](), [angr/ailment/expression.py:1-16](), [angr/ailment/statement.py:1-4](), [angr/rust/typehoon.py:1-10]()

### Analysis & Persistence Architecture
This diagram shows how analysis results are stored and persisted.

```mermaid
graph LR
    subgraph "Project & Knowledge"
        Proj["Project (angr.Project)"]
        KB["KnowledgeBase (angr.knowledge_base.KnowledgeBase)"]
        FuncMan["FunctionManager (angr.knowledge_plugins.functions.FunctionManager)"]
        CFGMan["CFGManager (angr.knowledge_plugins.cfg.CFGManager)"]
        CFGMod["CFGModel (angr.knowledge_plugins.cfg.CFGModel)"]
    end

    subgraph "Storage Layer"
        AngrDB["AngrDB (SQLite)"]
        Protobuf["Protobuf Serialization"]
        LMDB["LMDB (SpillingCFG)"]
    end

    Proj --> KB
    KB --> FuncMan
    KB --> CFGMan
    CFGMan --> CFGMod
    FuncMan --> Protobuf
    CFGMod --> Protobuf
    Protobuf --> AngrDB
    CFGMod -.->|"If Large (SpillingCFG)"| LMDB
```
**Sources:** [angr/knowledge_base.py:147](), [angr/knowledge_plugins/functions/function_manager.py:1-10](), [angr/knowledge_plugins/cfg/spilling_cfg.py:26-26](), [angr/errors.py:95-97](), [angr/knowledge_plugins/cfg/cfg_manager.py:1-10](), [angr/knowledge_plugins/cfg/cfg_model.py:39-101]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AIL** | Angr Intermediate Language, a high-level IR for decompilation. | [angr/ailment/expression.py]() |
| **AngrDB** | SQLite-backed persistence system for `Project` and `KnowledgeBase`. | [angr/errors.py:95-97]() |
| **Blade** | A tool for reaching definitions and slice-like analysis. | [angr/blade.py]() |
| **CDG** | Control Dependency Graph, showing control dependencies between blocks. | [angr/analyses/cfg/cfg_emulated.py:21-21]() |
| **CFG** | Control Flow Graph, representing program execution paths. | [angr/analyses/cfg/cfg_base.py]() |
| **CFGFast** | Heuristic-based CFG recovery. | [angr/analyses/cfg/cfg_fast.py]() |
| **CFGEmulated** | Precise, emulation-based CFG recovery. | [angr/analyses/cfg/cfg_emulated.py]() |
| **CFGNode** | Represents a single basic block in the CFG. | [angr/knowledge_plugins/cfg/cfg_node.py]() |
| **clarirs** | The Rust-based constraint solver, aliased as `angr.claripy`. | [angr/__init__.py:28-41]() |
| **Clinic** | The core decompiler transformation engine. | [angr/analyses/decompiler/clinic.py]() |
| **CStructuredCodeGenerator** | Generates C-like pseudocode from structured AIL. | [angr/analyses/decompiler/structured_codegen/c.py]() |
| **DDG** | Data Dependency Graph, showing data dependencies between statements. | [angr/errors.py:89-89]() |
| **DREAM** | An older structuring algorithm for decompilation, focused on loop recovery. | [tests/analyses/decompiler/test_decompiler.py:164-164]() |
| **FLIRT** | Fast Library Identification and Recognition Technology, for identifying library functions. | [angr/knowledge_plugins/functions/function.py:67-67]() |
| **Hook** | A mechanism to replace binary code with a `SimProcedure`. | [angr/project.py]() |
| **Icicle** | A Rust-based concrete emulation engine. | [angr/rust/emulator.py]() |
| **IRSB** | Intermediate Representation Static Block, a basic block in VEX. | [angr/engines/vex/lifter.py:49-49]() |
| **KB** | Knowledge Base, a persistent container for analysis results. | [angr/knowledge_base.py]() |
| **LMDB** | Lightning Memory-Mapped Database, used by `SpillingCFG` for large graphs. | [pyproject.toml:38-38]() |
| **MCP** | Model Context Protocol, for AI-assisted binary analysis. | [pyproject.toml:64-64]() |
| **Phoenix** | A schema-based structurer for decompilation. | [angr/analyses/decompiler/structuring/phoenix.py]() |
| **Project** | The main interface for loading and analyzing a binary. | [angr/project.py]() |
| **Protobuf** | Protocol Buffers, used for serializing structured data in AngrDB. | [pyproject.toml:11-11]() |
| **RDA** | Reaching Definitions Analysis. | [angr/analyses/reaching_definitions/reaching_definitions.py]() |
| **rustylib** | Python package exposing native Rust components of angr. | [angr/__init__.py:35-35]() |
| **SAILR** | A modern structuring algorithm for decompilation. | [tests/analyses/decompiler/test_decompiler.py:51-51]() |
| **SimCC** | Description of a specific calling convention (e.g., `__stdcall`). | [angr/calling_conventions.py]() |
| **SimProcedure** | A Python model of a library function. | [angr/sim_procedure.py]() |
| **SimState** | The fundamental object representing the program's state. | [angr/sim_state.py]() |
| **SimulationManager** | Manages the exploration of states during symbolic execution. | [angr/sim_manager.py]() |
| **Soot** | Intermediate Representation for Java bytecode analysis. | [angr/analyses/cfg/cfg_base.py:30-30]() |
| **SpillingCFG** | CFG implementation that spills nodes to disk (LMDB) for large graphs. | [angr/knowledge_plugins/cfg/spilling_cfg.py]() |
| **SSA** | Static Single Assignment, a property of IR where variables are assigned once. | [angr/analyses/decompiler/clinic.py:103-122]() |
| **Ssailification** | The process of converting AIL into SSA form. | [angr/analyses/decompiler/clinic.py:103-122]() |
| **Stash** | A named bucket for states in a `SimulationManager`. | [angr/sim_manager.py]() |
| **Typehoon** | The Rust-based type inference engine. | [angr/rust/typehoon.py]() |
| **Unicorn** | A CPU emulator used to accelerate symbolic execution. | [pyproject.toml:60-60]() |
| **VEX** | The primary low-level IR used by angr. | [angr/engines/vex/lifter.py]() |
| **VFG** | Value Flow Graph, tracking the flow of abstract values. | [angr/errors.py:132-132]() |

**Sources:** [angr/sim_type.py:38-41](), [angr/calling_conventions.py:179-179](), [angr/analyses/decompiler/clinic.py:126-130](), [angr/__init__.py:165-193](), [angr/ailment/expression.py:1-16](), [angr/errors.py:95-97](), [angr/analyses/cfg/cfg_emulated.py:21-21](), [angr/analyses/cfg/cfg_base.py:68-70](), [angr/analyses/cfg/cfg_fast.py:76-150](), [angr/analyses/cfg/cfg_emulated.py:166-171](), [angr/knowledge_plugins/cfg/cfg_node.py:1-10](), [angr/__init__.py:28-41](), [angr/analyses/decompiler/structured_codegen/c.py:73-74](), [tests/analyses/decompiler/test_decompiler.py:164-164](), [angr/knowledge_plugins/functions/function.py:67-67](), [angr/project.py:203-203](), [angr/rust/emulator.py:1-10](), [angr/engines/vex/lifter.py:49-49](), [angr/knowledge_base.py:147](), [pyproject.toml:38-38](), [pyproject.toml:64-64](), [angr/analyses/decompiler/structuring/phoenix.py:1-10](), [pyproject.toml:11-11](), [angr/analyses/reaching_definitions/reaching_definitions.py:1-10](), [angr/__init__.py:35-35](), [tests/analyses/decompiler/test_decompiler.py:51-51](), [angr/sim_procedure.py:39-40](), [angr/sim_state.py:23-23](), [angr/sim_manager.py:168-168](), [angr/analyses/cfg/cfg_base.py:30-30](), [angr/knowledge_plugins/cfg/spilling_cfg.py:26-26](), [angr/rust/typehoon.py:1-10](), [pyproject.toml:60-60](), [angr/errors.py:132-132]()