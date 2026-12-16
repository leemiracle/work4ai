# Page: Vivisect / VDB Project Overview

# Vivisect / VDB Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.rst](CHANGELOG.rst)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/vivisect/changelog.rst](docs/vivisect/changelog.rst)
- [docs/vivisect/devguides.rst](docs/vivisect/devguides.rst)
- [docs/vivisect/devguides/analysismodules.rst](docs/vivisect/devguides/analysismodules.rst)
- [docs/vivisect/devguides/architecture.rst](docs/vivisect/devguides/architecture.rst)
- [docs/vivisect/devguides/eventsystem.rst](docs/vivisect/devguides/eventsystem.rst)
- [docs/vivisect/devguides/gettingstarted.rst](docs/vivisect/devguides/gettingstarted.rst)
- [docs/vivisect/quickstart.rst](docs/vivisect/quickstart.rst)
- [envi/bytesig.py](envi/bytesig.py)
- [envi/tests/test_bytesig.py](envi/tests/test_bytesig.py)
- [envi/tests/test_cli.py](envi/tests/test_cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vivisect/analysis/generic/relocations.py](vivisect/analysis/generic/relocations.py)
- [vivisect/vamp/__init__.py](vivisect/vamp/__init__.py)
- [vivisect/vector.py](vivisect/vector.py)

</details>



Vivisect is a multi-architecture, cross-platform framework for binary analysis, disassembly, symbolic execution, and debugging. Originally designed for modularity, it provides a suite of tools that can be used independently or integrated into a unified analysis workspace.

The project is written in pure Python (3.8+) and supports a wide range of architectures including x86, x64, ARM, Thumb, AArch64, H8, MSP430, and Z80 [[pyproject.toml:13-13](), [CHANGELOG.rst:20-21]()].

### Core Capabilities
*   **Static Analysis**: Recursive disassembly, function discovery, and cross-reference tracking [[vivisect/vamp/__init__.py:2-25]()].
*   **Emulation**: Lightweight architecture-specific emulators for code-flow and data-taint analysis.
*   **Debugging**: A programmatic debugging framework (`vtrace`) and an interactive debugger (`vdb`) [[vdb/__init__.py:175-180]()].
*   **Symbolic Execution**: A symbolic analysis engine (`symboliks`) for path-sensitive analysis.
*   **Collaboration**: A client-server architecture (`cobra`) for shared reverse engineering sessions [[docs/vivisect/quickstart.rst:77-88]()].

---

## System Architecture & Components

The project is composed of several semi-independent packages that build upon each other to provide high-level analysis features.

### Component Relationship Map
The following diagram illustrates how the core packages relate to one another and the primary code entities that facilitate these relationships.

**Package Dependency and Entity Bridge**
```mermaid
graph TD
    subgraph "Core Abstractions"
        ENVI["envi (Architecture Layer)"]
        VSTRUCT["vstruct (Binary Structures)"]
    end

    subgraph "Analysis & Storage"
        VIV["vivisect (Workspace)"]
        VIS["visgraph (Graphing)"]
        SYM["symboliks (Symbolic Exec)"]
    end

    subgraph "Dynamic Execution"
        VTRACE["vtrace (Debugger API)"]
        VDB["vdb (Debugger UI/CLI)"]
    end

    subgraph "Infrastructure"
        COBRA["cobra (RMI/Networking)"]
        VQT["vqt (Qt GUI Toolkit)"]
    end

    %% Relationships
    VIV --> ENVI
    VIV --> VSTRUCT
    VIV --> VIS
    SYM --> VIV
    VDB --> VTRACE
    VDB --> ENVI
    VTRACE --> VSTRUCT
    VIV -- "VivServer" --> COBRA
    VQT -- "VQVivMainWindow" --> VIV
```
Sources: [[docs/vivisect/devguides/gettingstarted.rst:6-31](), [vdb/__init__.py:18-35]()]

### Major Subsystems

| Component | Role | Primary Code Entities |
| :--- | :--- | :--- |
| **envi** | Multi-arch abstraction layer. Handles disassembly and emulation logic. | `envi.ArchitectureModule`, `envi.Emulator` |
| **vivisect** | The central analysis workspace. Manages events, locations, and xrefs. | `vivisect.VivWorkspace` |
| **vtrace** | Low-level debugging API for process control and memory access. | `vtrace.TracerBase` |
| **vdb** | Higher-level debugger built on `vtrace` and `envi.cli`. | `vdb.Vdb`, `vdb.VdbTrace` |
| **vstruct** | Binary structure definition and parsing library. | `vstruct.VStruct`, `vstruct.primitives` |
| **symboliks** | Symbolic execution engine for mathematical code representation. | `vivisect.symboliks.SymbolikAnalysisContext` |
| **cobra** | Remote Method Invocation (RMI) for collaborative analysis. | `cobra.CobraDaemon`, `cobra.CobraProxy` |
| **visgraph** | Graph data structures and layout algorithms (e.g., Dynadag). | `visgraph.graphcore.Graph` |
| **vqt** | Qt-based UI components and threading utilities. | `vqt.main.VQApplication`, `vqt.basics.VQSaveableWidget` |

Sources: [[docs/vivisect/devguides/gettingstarted.rst:6-31](), [vdb/__init__.py:175-185]()]

---

## Getting Started

Vivisect can be used as a library for headless automation or as a graphical tool for manual analysis.

### Installation
The package is available on PyPI and can be installed with optional GUI support:
```bash
pip install "vivisect[gui]"
```
Sources: [[README.md:11-11](), [pyproject.toml:48-52]()]

### Entry Points
The project provides several command-line scripts for common tasks:
*   `vivbin`: The main analysis UI and bulk analysis tool [[pyproject.toml:55-55]()].
*   `vdbbin`: The interactive debugger interface [[pyproject.toml:56-56]()].
*   `vivserver`: Starts a collaboration server for shared workspaces [[pyproject.toml:57-57]()].

### Basic Usage (API)
A typical workflow involves creating a `VivWorkspace`, loading a file, and running analysis:
```python
import vivisect
vw = vivisect.VivWorkspace()
vw.loadFromFile('path/to/binary')
vw.analyze()
```
Sources: [[docs/vivisect/devguides/gettingstarted.rst:54-59](), [docs/vivisect/devguides/gettingstarted.rst:91-98]()]

For more detailed information on installation and configuration, see **[Getting Started & Configuration](#1.1)**.

---

## Detailed Component Breakdown

### Binary Formats and Parsing
Vivisect includes standalone parsers for major formats like PE (Windows), ELF (Linux), and Mach-O (macOS), as well as firmware formats like Intel HEX and Motorola SREC [[docs/vivisect/devguides/gettingstarted.rst:35-50]()]. These parsers populate the workspace with initial segments and metadata.

### The Analysis Pipeline
Analysis is performed through a series of modules that identify functions, recover switch cases, and resolve imports. The system uses an event-driven model where the `VivWorkspace` fires events (e.g., `VWE_ADDLOCATION`) that analysis modules can subscribe to.

### Remote Collaboration
Using the `cobra` package, Vivisect supports a "Shared Workspace" model. A `VivServer` hosts `.viv` files, allowing multiple users to connect simultaneously. Changes made by one user are broadcast as events to all other connected clients [[docs/vivisect/quickstart.rst:77-106]()].

---

## Navigation

*   **[Getting Started & Configuration](#1.1)**: Installation, dependencies, and initial setup.
*   **[Repository Layout & Module Map](#1.2)**: A guide to the codebase structure and package roles.

Sources: [[vdb/__init__.py:1-40](), [CHANGELOG.rst:1-100](), [README.md:1-36](), [pyproject.toml:1-67](), [docs/vivisect/quickstart.rst:1-142](), [docs/vivisect/devguides/gettingstarted.rst:1-100]()]

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [cobra/__init__.py](cobra/__init__.py)
- [docs/Makefile](docs/Makefile)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/vivisect/changelog.rst](docs/vivisect/changelog.rst)
- [docs/vivisect/devguides.rst](docs/vivisect/devguides.rst)
- [docs/vivisect/devguides/analysismodules.rst](docs/vivisect/devguides/analysismodules.rst)
- [docs/vivisect/devguides/architecture.rst](docs/vivisect/devguides/architecture.rst)
- [docs/vivisect/devguides/eventsystem.rst](docs/vivisect/devguides/eventsystem.rst)
- [docs/vivisect/devguides/gettingstarted.rst](docs/vivisect/devguides/gettingstarted.rst)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/threads.py](envi/threads.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vivisect/analysis/generic/relocations.py](vivisect/analysis/generic/relocations.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)

</details>



This page provides a technical overview of installing, configuring, and executing the Vivisect framework. It covers the primary entry points for both analysis and debugging, the underlying configuration engine (`EnviConfig`), and the data flow between command-line arguments and internal workspace states.

## Installation & Dependencies

Vivisect is a pure-Python framework with minimal external dependencies for its core analysis engine. However, specific features like the Qt GUI, remote RMI (Cobra), and C++ name demangling require additional packages.

### Core Dependencies
The following dependencies are defined in the project metadata and are required for basic functionality:
*   `pyasn1`: Used for parsing ASN.1 structures (e.g., in PE signatures).
*   `cxxfilt`: Provides C++ symbol demangling support.
*   `msgpack`: High-performance serialization for the Cobra RMI framework.
*   `pycparser`: Used for parsing C headers in certain analysis modules.

### Optional GUI Dependencies
To use the graphical interface, the following must be installed:
*   `PyQt5` (specifically version 5.15.7)
*   `PyQtWebEngine`

### Installation Process
Vivisect uses `setuptools` with a `pyproject.toml` configuration. It can be installed in editable mode for development or normally via `pip`.

```bash
# Basic installation
pip install .

# Installation with GUI support
pip install .[gui]
```

**Sources:**
*   [pyproject.toml:23-29]() - Core dependencies.
*   [pyproject.toml:48-52]() - GUI optional dependencies.
*   [requirements.txt:1-8]() - Version-locked requirement list.

---

## Entry-Point Binaries

Vivisect provides three primary executable scripts defined in the `project.scripts` section of the package metadata.

| Binary | Module | Purpose |
| :--- | :--- | :--- |
| `vivbin` | `vivisect.vivbin:main` | The primary entry point for binary analysis. Supports CLI, GUI, and Bulk modes. |
| `vdbbin` | `vdb.vdbbin:main` | The interactive debugger entry point. |
| `vivserver` | `vivisect.remote.server:main` | Starts a Cobra-based server for collaborative analysis. |

### vivbin: Analysis Entry Point
`vivbin` is the most common way to interact with the framework. It handles workspace initialization, file parsing, and analysis pipeline execution.

**Key Logic Flow in `vivbin`:**
1.  **Workspace Initialization:** Creates a `VivCli` instance [vivisect/vivbin.py:60]().
2.  **Config Overrides:** Processes `-O` arguments to modify the `EnviConfig` object [vivisect/vivbin.py:106-124]().
3.  **Format Detection:** Uses `vivisect.parsers.guessFormatFilename` to determine if the input is a PE, ELF, Mach-O, etc [vivisect/vivbin.py:137-138]().
4.  **Loading:** Calls `vw.loadFromFile()` which triggers the specific parser module [vivisect/vivbin.py:145]().
5.  **Analysis:** If not skipped, executes `vw.analyze()` to run the analysis module pipeline [vivisect/vivbin.py:161-164]().

### vdbbin: Debugger Entry Point
`vdbbin` initializes the `Vdb` class, which inherits from `EnviMutableCli`, `Notifier`, and `TraceManager`.

**Sources:**
*   [pyproject.toml:54-57]() - Script definitions.
*   [vivisect/vivbin.py:22-60]() - `vivbin` argument parsing and workspace setup.
*   [vdb/__init__.py:175-182]() - `Vdb` class definition.

---

## Configuration System (EnviConfig)

The `envi.config.EnviConfig` class provides a hierarchical, JSON-backed configuration engine used across all Vivisect components.

### Implementation Details
*   **Hierarchical Access:** Configuration can be accessed via attribute access (e.g., `cfg.viv.parsers.pe.baseaddr`) or string paths [envi/config.py:53-56]().
*   **Defaults and Docs:** The system separates default values (`defconfig`) from documentation strings (`docconfig`), allowing the CLI to provide help for configuration keys [envi/config.py:66-81]().
*   **Serialization:** Settings are saved to `~/.viv/viv.json` (for Vivisect) or `~/.vdb/vdb.json` (for VDB) [envi/config.py:41-44]().

### EnviConfig Data Flow
The following diagram illustrates how configuration is loaded and modified during the `vivbin` lifecycle.

**Title: Configuration Initialization and Override Flow**
```mermaid
graph TD
    subgraph "Filesystem"
        D["vivisect/defconfig.py"]
        H["~/.viv/viv.json"]
    end

    subgraph "EnviConfig Object"
        C["EnviConfig.__init__"]
        P["setConfigPrimitive(defaults)"]
        L["loadConfigFile(filename)"]
    end

    CLI["vivbin -O viv.parsers.pe.carvepes=false"]

    D -->|"defconfig"| P
    H -->|"JSON Data"| L
    P --> C
    L --> C
    C -->|"Initial State"| VW["VivWorkspace.config"]
    CLI -->|"parseConfigOption()"| VW
    VW -->|"Final Value"| PE["PE Parser Logic"]

```
**Sources:**
*   [envi/config.py:48-64]() - `EnviConfig` class and usage patterns.
*   [envi/config.py:172-210]() - `parseConfigOption` implementation.
*   [vivisect/defconfig.py:6-66]() - Global default configuration dictionary.

---

## Quick-Start Usage

### Command Line Interface (CLI)
Vivisect can be used entirely from the command line for automation or headless analysis.

```bash
# Analyze a file and save the resulting .viv workspace
vivbin -B -o output.viv input.exe

# Load a file and run a custom analysis script
vivbin -M my_script.py input.bin

# Start the debugger and attach to a process
vdbbin -p <pid>
```

### Graphical User Interface (GUI)
If `PyQt5` is installed, running `vivbin` without the `-B` (bulk) flag will launch the interactive GUI.

**Data Flow for GUI Initialization:**
1.  `vivbin` detects no bulk flag.
2.  The `VivCli` instance is created.
3.  The `vivisect.qt.main` module (not shown in provided snippets but implied by standard flow) is invoked.
4.  The `VivWorkspace` events are hooked into the Qt signal/slot system.

### Remote Collaborative Analysis
Vivisect supports multiple users working on the same workspace via `vivserver`.

**Title: VivServer Remote Architecture**
```mermaid
sequenceDiagram
    participant C as VivServerClient
    participant S as VivServer
    participant W as VivWorkspace (Server-side)
    
    Note over C, S: Cobra RMI Connection
    C->>S: createEventChannel(wsname) [vivisect/remote/server.py:88]
    S->>S: chandict[chan] = (wsinfo, Queue, leaders)
    C->>S: getNextEvents(chan) [vivisect/remote/server.py:66]
    S-->>C: List of VivEvents
    C->>C: _eatServerEvents() [vivisect/remote/server.py:59]
    Note right of C: Local workspace updated
```

**Sources:**
*   [vivisect/remote/server.py:40-57]() - `VivServerClient` implementation.
*   [vivisect/remote/server.py:164-186]() - `VivServer` core.
*   [vivisect/tests/testremote.py:50-88]() - Example of remote connection and workspace retrieval.

---

## Key Functions and Classes

| Entity | Location | Role |
| :--- | :--- | :--- |
| `EnviConfig` | `envi.config:48` | Manages persistent and session-specific configuration. |
| `VivCli` | `vivisect.cli:VivCli` | Subclass of `EnviMutableCli` providing the command-line interface to a workspace. |
| `Vdb` | `vdb:175` | The main debugger controller, managing traces and breakpoints. |
| `VivServer` | `vivisect.remote.server:164` | Manages shared workspaces and distributes events to remote clients. |
| `guessFormat` | `vivisect.parsers` | Heuristic engine to identify binary formats (PE, ELF, etc.). |

**Sources:**
*   [envi/config.py:48]()
*   [vdb/__init__.py:175]()
*   [vivisect/remote/server.py:164]()
*   [vivisect/vivbin.py:138]()

---

# Page: Repository Layout & Module Map

# Repository Layout & Module Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.gitignore](.gitignore)
- [CHANGELOG.rst](CHANGELOG.rst)
- [cobra/__init__.py](cobra/__init__.py)
- [envi/__init__.py](envi/__init__.py)
- [envi/bits.py](envi/bits.py)
- [envi/codeflow.py](envi/codeflow.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/memory.py](envi/memory.py)
- [envi/tests/test_memory.py](envi/tests/test_memory.py)
- [envi/threads.py](envi/threads.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vivisect/__init__.py](vivisect/__init__.py)
- [vivisect/base.py](vivisect/base.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/renderers/__init__.py](vivisect/renderers/__init__.py)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/tests/teststruct.py](vivisect/tests/teststruct.py)
- [vivisect/tests/testvivisect.py](vivisect/tests/testvivisect.py)
- [vivisect/tests/testvstruct.py](vivisect/tests/testvstruct.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)
- [vstruct/__init__.py](vstruct/__init__.py)
- [vstruct/bitfield.py](vstruct/bitfield.py)
- [vstruct/primitives.py](vstruct/primitives.py)
- [vstruct/tests/testbasic.py](vstruct/tests/testbasic.py)
- [vstruct/tests/tests_vstruct.py](vstruct/tests/tests_vstruct.py)

</details>



This page provides a technical overview of the Vivisect repository structure. The project is composed of several independent but highly integrated Python packages that together form a comprehensive binary analysis, debugging, and emulation framework.

## Top-Level Directory Structure

The repository is organized into distinct functional units, many of which are standalone libraries that can be used outside of the Vivisect workspace.

| Package | Purpose | Key Code Entities |
| --- | --- | --- |
| `envi` | Architecture abstraction layer. | `envi.ArchitectureModule`, `envi.Emulator`, `envi.memory.IMemory` |
| `vivisect` | Static analysis framework and workspace. | `vivisect.VivWorkspace`, `vivisect.base.VivCodeFlowContext` |
| `vtrace` | Programmatic debugging framework. | `vtrace.TracerBase`, `vtrace.Breakpoint` |
| `vdb` | Interactive debugger (built on vtrace). | `vdb.Vdb`, `vdb.VdbTrace` |
| `vstruct` | Binary structure parsing/emissions. | `vstruct.VStruct`, `vstruct.primitives.v_prim` |
| `cobra` | Remote Method Invocation (RMI). | `cobra.CobraDaemon`, `cobra.CobraProxy` |
| `visgraph` | Graph data structures and layouts. | `visgraph.graphcore.Graph`, `visgraph.layouts.dynadag` |
| `vqt` | Qt-based GUI utility toolkit. | `vqt.main.VQMainWindow`, `vqt.tree.VQTreeWidget` |
| `PE` / `Elf` | Format-specific structure definitions. | `PE.PE`, `Elf.Elf` |

**Sources:** `pyproject.toml:66-66`(); `envi/__init__.py:1-4`(); `vivisect/__init__.py:61-61`(); `vdb/__init__.py:175-181`()

---

## Component Relationship & Data Flow

The following diagram illustrates how the core modules interact during a typical analysis session.

### System Entity Map: Static Analysis & Emulation
```mermaid
graph TD
    subgraph "Natural Language Space"
        Analysis["Static Analysis"]
        Emulation["Code Emulation"]
        Storage["Workspace Storage"]
    end

    subgraph "Code Entity Space"
        VW["vivisect.VivWorkspace"]
        CF["envi.codeflow.CodeFlowContext"]
        EM["envi.Emulator"]
        MO["envi.memory.MemoryObject"]
        AM["envi.ArchitectureModule"]
    end

    VW -- "extends" --> MO
    VW -- "contains" --> CF
    CF -- "uses" --> AM
    AM -- "creates" --> EM
    EM -- "reads/writes" --> VW
    Analysis --> VW
    Emulation --> EM
    Storage --> VW
```
**Sources:** `vivisect/__init__.py:61-61`(); `vivisect/base.py:158-165`(); `envi/codeflow.py:15-36`(); `envi/memory.py:54-62`()

---

## Package Roles

### 1. envi: The Abstraction Layer
`envi` is the foundational library for architecture-neutral operations. It defines the interface for memory access, register contexts, and instruction disassembly.
*   **Architecture Modules:** Located in `envi/archs/`, these implement the `ArchitectureModule` for specific ISAs like `i386`, `amd64`, `arm`, and `h8` [`envi/__init__.py:48-141`]().
*   **Memory Model:** `envi.memory.IMemory` defines the API for `readMemory`, `writeMemory`, and `probeMemory` [`envi/memory.py:54-147`]().
*   **Codeflow:** `envi.codeflow.CodeFlowContext` provides the recursive descent disassembly engine [`envi/codeflow.py:15-36`]().

### 2. vivisect: The Analysis Engine
The `vivisect` package manages the "Workspace" (`VivWorkspace`), which is an event-driven container for analysis results.
*   **Events:** The workspace uses `VivEventCore` to distribute events such as `VWE_ADDLOCATION` or `VWE_ADDFUNCTION` [`vivisect/base.py:35-54`]().
*   **Parsers:** Located in `vivisect/parsers/`, these handle the initial loading of file formats (PE, ELF, Mach-O) into the workspace memory map [`vivisect/__init__.py:37-37`]().
*   **Analysis Modules:** Located in `vivisect/analysis/`, these are sequenced to perform tasks like function discovery, pointer tracking, and signature matching [`vivisect/base.py:192-201`]().

### 3. vtrace & vdb: The Debugging Suite
`vtrace` is a cross-platform debugging API, while `vdb` is the interactive CLI/GUI tool built upon it.
*   **Tracer:** `vtrace.TracerBase` provides the core implementation for process attachment and memory manipulation.
*   **Vdb:** The `vdb.Vdb` class extends `envi.cli.EnviMutableCli` to provide a command-driven interface to a tracer [`vdb/__init__.py:175-181`]().

### 4. vstruct: Binary Data Definition
`vstruct` allows for the definition of C-like structures in pure Python.
*   **Primitives:** Found in `vstruct/primitives.py`, these include `v_uint32`, `v_ptr`, and `v_enum` [`vstruct/primitives.py:64-162`]().
*   **Definitions:** The `vstruct/defs/` directory contains pre-defined structures for operating system headers (NTDLL, KERNEL32) and file formats [`vstruct/__init__.py`]().

---

## Code Navigation Map

### System Entity Map: Repository Layout
```mermaid
graph LR
    subgraph "Root Directory"
        VIV["vivisect/"]
        ENV["envi/"]
        VTR["vtrace/"]
        VDB["vdb/"]
        VST["vstruct/"]
        COB["cobra/"]
    end

    subgraph "vivisect/ Core"
        V_BASE["base.py (Event Core)"]
        V_ANAL["analysis/ (Passes)"]
        V_PARS["parsers/ (Loaders)"]
        V_REMO["remote/ (VivServer)"]
    end

    subgraph "envi/ Core"
        E_ARCH["archs/ (ISA Logic)"]
        E_MEM["memory.py (Mem API)"]
        E_BITS["bits.py (Bit Math)"]
        E_CF["codeflow.py (Disasm)"]
    end

    VIV --> V_BASE
    VIV --> V_ANAL
    ENV --> E_ARCH
    ENV --> E_BITS
```
**Sources:** `vivisect/__init__.py:36-45`(); `envi/__init__.py:48-141`(); `envi/bits.py:1-25`(); `pyproject.toml:66-66`()

### Entry Points
The project defines several console scripts for primary interaction:
*   `vivbin`: The main Vivisect GUI/CLI for static analysis [`vivisect/vivbin.py`]().
*   `vdbbin`: The interactive debugger CLI [`vdb/vdbbin:main`]().
*   `vivserver`: The collaborative analysis server [`vivisect/remote/server.py:main`]().

**Sources:** `pyproject.toml:54-57`()

### Configuration
Configuration is managed via `envi.config.EnviConfig`. Vivisect stores settings in `~/.viv/viv.json` [`vivisect/__init__.py:103-104`](), while VDB uses `~/.vdb/vdb.json` [`vdb/__init__.py:225-226`]().

**Sources:** `vivisect/__init__.py:78-105`(); `vdb/__init__.py:222-227`()

---

# Page: envi: Architecture Abstraction Framework

# envi: Architecture Abstraction Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/__init__.py](envi/__init__.py)
- [envi/bits.py](envi/bits.py)
- [envi/cli.py](envi/cli.py)
- [envi/memcanvas/__init__.py](envi/memcanvas/__init__.py)
- [envi/memcanvas/renderers/__init__.py](envi/memcanvas/renderers/__init__.py)
- [envi/memory.py](envi/memory.py)
- [envi/tests/test_memory.py](envi/tests/test_memory.py)
- [vivisect/cli.py](vivisect/cli.py)
- [vivisect/const.py](vivisect/const.py)
- [vivisect/exc.py](vivisect/exc.py)

</details>



The `envi` framework is a multi-architecture abstraction layer designed to provide a unified interface for binary analysis, disassembly, and emulation. It allows higher-level tools like Vivisect and VDB to interact with different instruction set architectures (ISAs) using a common API.

By abstracting the complexities of specific CPUs, `envi` enables developers to write architecture-agnostic analysis scripts and tools.

### Architecture Support Matrix

`envi` defines architecture modules through a registration system that maps architecture constants to specific implementation classes. [envi/__init__.py:48-241]()

| Architecture | Constant | Module Class | Features |
| --- | --- | --- | --- |
| **i386** | `ARCH_I386` | `i386Module` | Disasm, Emu, Symboliks |
| **AMD64** | `ARCH_AMD64` | `Amd64Module` | Disasm, Emu, Symboliks |
| **ARMv7** | `ARCH_ARMV7` | `ArmModule` | Disasm, Emu |
| **Thumb** | `ARCH_THUMB` | `ThumbModule` | Disasm, Emu |
| **AArch64** | `ARCH_A64` | `A64Module` | Disasm, Emu |
| **MSP430** | `ARCH_MSP430` | `Msp430Module` | Disasm, Emu |
| **H8** | `ARCH_H8` | `H8Module` | Disasm, Emu |

Sources: [envi/__init__.py:21-45](), [envi/__init__.py:48-141]()

---

### The Core Triad: Memory, Registers, and Emulator

The framework is built around three primary abstractions that simulate the state and behavior of a computing system.

#### 1. IMemory: The Memory Interface
`IMemory` defines the standard API for memory interactions, including reading/writing bytes, handling endianness, and managing memory maps. [envi/memory.py:54-62]()

*   **Key Methods**: `readMemory`, `writeMemory`, `protectMemory`, and `addMemoryMap`. [envi/memory.py:114-167]()
*   **Implementations**: Includes `MemoryObject` for local analysis and `MemoryCache` for optimizing remote or slow memory backends. [envi/tests/test_memory.py:11-14]()

#### 2. RegisterContext: The CPU State
Every architecture implements a `RegisterContext` to track the values of general-purpose, floating-point, and control registers. It provides a unified way to access registers by name or index.

#### 3. Emulator: The Execution Engine
The `Emulator` class combines `IMemory` and `RegisterContext` with an instruction-specific execution logic. It follows a standard lifecycle:
1.  **Parse**: `parseOpcode` transforms raw bytes into an `Opcode` object.
2.  **Execute**: `executeOpcode` updates the emulator state based on the instruction's semantics.

For details on these foundational interfaces, see [Core Abstractions: Memory, Registers, and Emulator](#2.1).

**Architecture Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Virtual Address Space"]
        B["CPU State"]
        C["Instruction Execution"]
    end

    subgraph "Code Entity Space"
        A --- IM["IMemory interface"]
        B --- RC["RegisterContext class"]
        C --- EM["Emulator class"]
        
        IM --> MO["MemoryObject [envi/memory.py]"]
        RC --> ArchRC["Arch-specific Regs (e.g., i386RegisterContext)"]
        EM --> ArchEmu["Arch-specific Emu (e.g., ArmEmulator)"]
    end
```
Sources: [envi/memory.py:54-130](), [envi/__init__.py:1-4]()

---

### Architecture Implementations

`envi` provides specialized modules for various ISAs, each implementing its own disassembler and emulator logic.

*   **x86 / x86-64**: High-performance implementation of the Intel/AMD instruction sets, including complex prefix handling and symbolic translation. For details, see [x86 / x86-64 Architecture Support](#2.2).
*   **ARM / AArch64**: Comprehensive support for ARMv7 (A32), Thumb/Thumb2 (T32), and 64-bit ARMv8 (A64). For details, see [ARM / Thumb / AArch64 Architecture Support](#2.3).
*   **Embedded Architectures**: Support for specialized microcontrollers like the Renesas H8, TI MSP430, and Zilog Z80. For details, see [H8, MSP430, and Z80 Architecture Support](#2.4).

---

### Utilities and User Interfaces

Beyond the core architecture modules, `envi` provides several subsystems for interacting with and visualizing data.

#### CLI and Expressions
The `EnviCli` class provides a base for building interactive command-line tools like `vdb`. It integrates with an expression evaluator that can resolve complex memory addresses (e.g., `poi(esp+4)`). [envi/cli.py:134-167]()

#### Memory Canvas
The `MemoryCanvas` system handles the rendering of memory and instructions into different formats (Text, HTML, or Qt widgets). It uses `MemoryRenderer` objects to format specific data types like bytes, strings, or opcodes. [envi/memcanvas/__init__.py:50-64]()

**CLI Dispatch Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Cmd["Command Execution"]
        Out["Formatted Output"]
    end

    subgraph "Code Entity Space"
        User --> Cli["EnviCli.onecmd() [envi/cli.py]"]
        Cli --> Expr["envi.expression.parseExpression()"]
        Cli --> Exec["do_&lt;command&gt; methods"]
        Exec --> Canv["MemoryCanvas.addText() [envi/memcanvas/__init__.py]"]
        Canv --> Out
    end
```
Sources: [envi/cli.py:134-237](), [envi/memcanvas/__init__.py:50-160]()

For details on these utilities, see [CLI, Memory Canvas, and Expression Evaluator](#2.5).

---

# Page: Core Abstractions: Memory, Registers, and Emulator

# Core Abstractions: Memory, Registers, and Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/__init__.py](envi/__init__.py)
- [envi/bits.py](envi/bits.py)
- [envi/memory.py](envi/memory.py)
- [envi/registers.py](envi/registers.py)
- [envi/tests/test_memory.py](envi/tests/test_memory.py)
- [envi/tests/thumb_tests.py](envi/tests/thumb_tests.py)

</details>



This page provides a deep dive into the foundational interfaces of the `envi` framework. These abstractions allow Vivisect to remain architecture-agnostic by providing unified interfaces for memory manipulation, register state management, and CPU emulation.

## The Memory Interface (IMemory)

The `IMemory` class is the primary interface for all memory-related operations within the Envi framework. It defines the contract that any object representing a memory space (such as a debugger trace, a workspace, or an emulator) must implement [envi/memory.py:54-62]().

### Key Memory Classes

| Class | Description |
| --- | --- |
| `IMemory` | The base interface defining methods like `readMemory`, `writeMemory`, and `getMemoryMap` [envi/memory.py:54](). |
| `MemoryObject` | A concrete implementation of `IMemory` that manages memory maps and provides a local memory space [envi/memory.py:255](). |
| `MemoryCache` | A wrapper that provides a paging-based cache over another `IMemory` object to improve performance and track "dirty" pages during emulation [envi/memory.py:688](). |

### Memory Data Flow and Addressing
The framework supports both little-endian and big-endian architectures, controlled via `setEndian()` [envi/memory.py:79-90](). Address sizes are determined by the architecture's pointer size, retrieved via `getPointerSize()` [envi/memory.py:111-112]().

#### Memory Map Abstraction
Memory is organized into maps. Each map consists of a base address, size, permissions (Read, Write, Execute, Shared), and an optional filename or byte backing [envi/memory.py:149-161]().

**Memory Abstraction Hierarchy**
```mermaid
graph TD
    subgraph "Code Entity Space"
        IMem["IMemory (Interface)"]
        MemObj["MemoryObject (Concrete)"]
        MemCache["MemoryCache (Layer)"]
        MemMap["Memory Map (Tuple/List)"]
    end

    subgraph "Functionality"
        Read["readMemory(va, size)"]
        Write["writeMemory(va, bytes)"]
        Prot["protectMemory(va, size, perms)"]
    end

    IMem --> MemObj
    MemObj --> MemMap
    MemCache -- "Wraps" --> IMem
    IMem -.-> Read
    IMem -.-> Write
    IMem -.-> Prot
```
Sources: [envi/memory.py:54-170](), [envi/memory.py:255-270](), [envi/memory.py:688-700]()

## Register Context (RegisterContext)

The `RegisterContext` class manages the CPU register state. It provides a unified way to access registers by index or name, regardless of the underlying architecture [envi/registers.py:9-11]().

### Real vs. Meta Registers
*   **Real Registers**: Directly defined indices representing physical registers (e.g., `EAX`, `RSP`) [envi/registers.py:68-73]().
*   **Meta Registers**: Subsets of real registers (e.g., `AL` is a meta register of `EAX`). They are defined by an offset and a bit-width [envi/registers.py:100-112]().

### Register Lifecycle
1.  **Definition**: `loadRegDef` initializes the register set with names and widths [envi/registers.py:53-73]().
2.  **Snapshotting**: `getRegisterSnap` and `setRegisterSnap` allow bulk saving/restoring of state for context switching or rollback [envi/registers.py:22-36]().
3.  **Dirty Tracking**: The `isDirty` flag tracks if registers have been modified since the last import [envi/registers.py:38-46]().

Sources: [envi/registers.py:9-112](), [envi/registers.py:22-46]()

## The Emulator Base Class

The `Emulator` class (inheriting from `IMemory` and `RegisterContext`) represents a virtual CPU. It bridges memory and registers to execute instructions [envi/__init__.py:1004-1010]().

### Instruction Lifecycle
The emulator follows a specific pipeline to process instructions:

1.  **Fetch/Parse**: The `parseOpcode` method (implemented by specific architecture modules) converts raw bytes into an `Opcode` object [envi/__init__.py:1082-1087]().
2.  **Execute**: The `executeOpcode` method takes an `Opcode` and updates the `Emulator` state (registers and memory) [envi/__init__.py:1089-1094]().
3.  **Step**: The `stepi` method performs a single fetch-decode-execute cycle and updates the Program Counter [envi/__init__.py:1096-1105]().

### Calling Conventions
Emulators use `CallingConvention` objects to handle platform-specific function call logic, such as argument retrieval (`getCallArgs`) and return value setting (`setReturnValue`) [envi/__init__.py:876-900]().

**Emulator Execution Flow**
```mermaid
sequenceDiagram
    participant E as Emulator
    participant M as ArchitectureModule
    participant O as Opcode
    
    E->>E: stepi()
    E->>E: getProgramCounter()
    E->>E: readMemory(pc, max_inst_len)
    E->>M: parseOpcode(bytes, va)
    M-->>E: Opcode Object
    E->>E: executeOpcode(Opcode)
    E->>O: Opcode.render(canvas)
    E->>E: setProgramCounter(next_va)
```
Sources: [envi/__init__.py:1004-1105](), [envi/__init__.py:876-900]()

## Bit Manipulation (envi.bits)

The `envi.bits` module provides essential utilities for handling fixed-width integer arithmetic, sign extension, and parity, which are critical for accurate CPU emulation [envi/bits.py:1-7]().

### Core Utilities
*   **Sign Handling**: `signed(value, size)` and `unsigned(value, size)` ensure values stay within architecture-specific bit widths [envi/bits.py:27-40]().
*   **Extension**: `sign_extend(value, cursize, newsize)` expands a value while preserving its sign bit [envi/bits.py:54-67]().
*   **Carry/Overflow Logic**: Functions like `is_unsigned_carry` and `is_signed_overflow` are used by emulators to update status flags (e.g., EFLAGS, CPSR) [envi/bits.py:128-142]().
*   **Byte Parsing**: `parsebytes` and `buildbytes` handle the conversion between Python integers and raw byte strings based on endianness [envi/bits.py:191-235]().

Sources: [envi/bits.py:27-67](), [envi/bits.py:128-142](), [envi/bits.py:191-235]()

---

# Page: x86 / x86-64 Architecture Support

# x86 / x86-64 Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/archs/amd64/__init__.py](envi/archs/amd64/__init__.py)
- [envi/archs/amd64/disasm.py](envi/archs/amd64/disasm.py)
- [envi/archs/amd64/opcode64.py](envi/archs/amd64/opcode64.py)
- [envi/archs/i386/__init__.py](envi/archs/i386/__init__.py)
- [envi/archs/i386/disasm.py](envi/archs/i386/disasm.py)
- [envi/archs/i386/emu.py](envi/archs/i386/emu.py)
- [envi/archs/i386/opcode86.py](envi/archs/i386/opcode86.py)
- [envi/archs/i386/opconst.py](envi/archs/i386/opconst.py)
- [envi/const.py](envi/const.py)
- [envi/tests/test_arch_amd64.py](envi/tests/test_arch_amd64.py)
- [envi/tests/test_arch_amd64_emu.py](envi/tests/test_arch_amd64_emu.py)
- [envi/tests/test_arch_i386.py](envi/tests/test_arch_i386.py)
- [envi/tests/test_arch_i386_emu.py](envi/tests/test_arch_i386_emu.py)
- [vivisect/analysis/elf/elfplt_late.py](vivisect/analysis/elf/elfplt_late.py)

</details>



This page details the implementation of the Intel i386 and AMD64 (x86-64) architecture support within the `envi` framework. It covers the table-driven disassembler, prefix handling (including REX and VEX), emulation logic for instruction handlers, and specific extensions for 64-bit mode.

## Architecture Modules

The `i386` and `amd64` modules extend the base `envi.ArchitectureModule` to provide architecture-specific services like register contexts and emulators.

| Feature | i386 Implementation | amd64 Implementation |
| --- | --- | --- |
| **Module Class** | `i386Module` [envi/archs/i386/__init__.py:16-16]() | `Amd64Module` [envi/archs/amd64/__init__.py:23-23]() |
| **Pointer Size** | 4 bytes [envi/archs/i386/__init__.py:37-37]() | 8 bytes [envi/archs/amd64/__init__.py:39-39]() |
| **Disassembler** | `i386Disasm` [envi/archs/i386/disasm.py:534-534]() | `Amd64Disasm` [envi/archs/amd64/disasm.py:172-172]() |
| **Emulator** | `IntelEmulator` [envi/archs/i386/emu.py:119-119]() | `Amd64Emulator` [envi/archs/amd64/__init__.py:86-86]() |

**Sources:** [envi/archs/i386/__init__.py:1-50](), [envi/archs/amd64/__init__.py:1-102]()

## Disassembler Implementation

The disassembler uses a multi-level table-driven approach. Opcode tables are defined as lists of tuples containing metadata about the instruction, its operands, and required CPU features.

### Opcode Tables and Decoding
The decoding process starts at `tbl32_Main` and traverses nested tables (e.g., `tbl32_0F` for two-byte opcodes) based on the opcode bytes.

**Disassembly Data Flow**
```mermaid
graph TD
    subgraph "Decoding Logic"
        START["archParseOpcode()"] --> DIS["i386Disasm.disasm()"]
        DIS --> PRE["parsePrefixes()"]
        PRE --> TBL["Table Lookup (tbl32_Main)"]
        TBL -->|0x0F| TBL2["tbl32_0F Lookup"]
        TBL -->|Normal| MATCH["Match Opcode Tuple"]
    end

    subgraph "Opcode Tuple Structure"
        MATCH --> OP_TUPLE["(next_table, inst_type, op0, op1, op2, cpu, name, ...)"]
    end

    subgraph "Operand Parsing"
        OP_TUPLE --> AMETH["Address Method (ADDRMETH_*)"]
        AMETH --> OTYPE["Operand Type (OPTYPE_*)"]
        OTYPE --> OPER["Create Operand Object (i386RegOper, etc.)"]
    end

    MATCH --> INSTR["i386Opcode / Amd64Opcode"]
```
**Sources:** [envi/archs/i386/disasm.py:534-1000](), [envi/archs/i386/opcode86.py:6-22](), [envi/archs/amd64/opcode64.py:91-107]()

### Prefix Handling
The disassembler tracks prefixes using bitmasks.
*   **Legacy Prefixes:** Includes LOCK (`0xF0`), REP (`0xF3`), and segment overrides [envi/archs/i386/disasm.py:22-38]().
*   **REX Prefix (amd64):** Handled in `Amd64Disasm`. REX bits (W, R, X, B) expand the register space to 16 GPRs and specify 64-bit operand sizes [envi/archs/amd64/disasm.py:20-21]().
*   **VEX Prefix:** Supports 2-byte (`0xC5`) and 3-byte (`0xC4`) VEX encodings for AVX instructions, managed via `PREFIX_VEX2` and `PREFIX_VEX3` [envi/archs/amd64/disasm.py:49-52]().

**Sources:** [envi/archs/i386/disasm.py:20-72](), [envi/archs/amd64/disasm.py:24-52]()

## Operand Types
Operands are abstracted into classes that handle value retrieval, memory addressing, and string representation.

| Class | Description | Implementation |
| --- | --- | --- |
| `i386RegOper` | General purpose, segment, or control registers. | [envi/archs/i386/disasm.py:184-184]() |
| `i386ImmOper` | Immediate values (constants). | [envi/archs/i386/disasm.py:223-223]() |
| `i386RegMemOper` | Memory access via a register (e.g., `[eax]`). | [envi/archs/i386/disasm.py:314-314]() |
| `i386SibOper` | Scale-Index-Base memory addressing. | [envi/archs/i386/disasm.py:381-381]() |
| `Amd64RipRelOper` | RIP-relative addressing used in 64-bit mode. | [envi/archs/amd64/disasm.py:115-115]() |

**Sources:** [envi/archs/i386/disasm.py:180-450](), [envi/archs/amd64/disasm.py:115-165]()

## Emulation and Instruction Handlers

The `IntelEmulator` class implements the execution logic for the x86 instruction set. Instruction handlers are named `i_<mnemonic>` (e.g., `i_add`).

### Flag Logic
The emulator maintains the `EFLAGS` (or `RFLAGS`) register. Flag updates are performed after arithmetic and logic operations using helper methods like `setFlag` [envi/archs/i386/emu.py:173-179]().

### Handler Implementation
Most handlers use Python's `operator` module for core arithmetic, then apply x86-specific side effects (flags, size truncation).

**Example: i_add**
1.  Retrieve operand values using `getOperValue`.
2.  Perform addition.
3.  Calculate flags (Carry, Overflow, Zero, Sign, Parity).
4.  Write result back using `setOperValue`.

**Sources:** [envi/archs/i386/emu.py:119-250](), [envi/archs/amd64/__init__.py:86-184]()

### AMD64 Extensions
`Amd64Emulator` inherits from `IntelEmulator` but overrides behaviors specific to 64-bit mode:
*   **Register Extension:** 32-bit destination registers are zero-extended into the full 64-bit register [envi/archs/amd64/__init__.py:18-18]().
*   **Stack Operations:** `doPush` and `doPop` default to 8-byte widths [envi/archs/amd64/__init__.py:103-113]().
*   **RIP-Relative Addressing:** Handled during operand value retrieval in `Amd64RipRelOper.getOperAddr` [envi/archs/amd64/disasm.py:131-132]().

**Sources:** [envi/archs/amd64/__init__.py:17-22](), [envi/archs/amd64/__init__.py:86-185]()

## Calling Conventions

The framework supports multiple x86 calling conventions for automated analysis and stack reconstruction.

| Convention | Architecture | Register Args | Cleanup |
| --- | --- | --- | --- |
| `stdcall` | i386 | None | Callee |
| `cdecl` | i386 | None | Caller |
| `msfastcall` | i386 | ECX, EDX | Callee |
| `msx64call` | amd64 | RCX, RDX, R8, R9 | Caller (Shadow Space) |
| `sysvamd64call`| amd64 | RDI, RSI, RDX, RCX, R8, R9 | Callee |

**Convention Definitions:**
*   i386: [envi/archs/i386/emu.py:75-116]()
*   amd64: [envi/archs/amd64/__init__.py:47-84]()

## Register Contexts

Registers are managed via `i386RegisterContext` and `Amd64RegisterContext`. These classes define the register map, including meta-registers (sub-registers like `ah`, `al`, `ax` mapping into `eax`).

**Register Structure Mapping**
```mermaid
classDiagram
    class i386RegisterContext {
        +REG_EAX
        +REG_EBX
        +REG_EFLAGS
        +getRegister()
        +setRegister()
    }
    class Amd64RegisterContext {
        +REG_RAX
        +REG_R8
        +REG_RIP
    }
    class IntelEmulator {
        +flagidx: REG_EFLAGS
        +accumreg: dict
    }
    i386RegisterContext <|-- Amd64RegisterContext
    i386RegisterContext <|-- IntelEmulator
    Amd64RegisterContext <|-- Amd64Emulator
    IntelEmulator <|-- Amd64Emulator
```
**Sources:** [envi/archs/i386/emu.py:119-119](), [envi/archs/amd64/__init__.py:86-86](), [envi/archs/i386/regs.py:1-50](), [envi/archs/amd64/regs.py:1-50]()

---

# Page: ARM / Thumb / AArch64 Architecture Support

# ARM / Thumb / AArch64 Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/archs/aarch64/__init__.py](envi/archs/aarch64/__init__.py)
- [envi/archs/aarch64/const.py](envi/archs/aarch64/const.py)
- [envi/archs/aarch64/disasm.py](envi/archs/aarch64/disasm.py)
- [envi/archs/aarch64/emu.py](envi/archs/aarch64/emu.py)
- [envi/archs/aarch64/regs.py](envi/archs/aarch64/regs.py)
- [envi/archs/aarch64/regs_sys.py](envi/archs/aarch64/regs_sys.py)
- [envi/archs/aarch64/sysregs.py](envi/archs/aarch64/sysregs.py)
- [envi/archs/arm/__init__.py](envi/archs/arm/__init__.py)
- [envi/archs/arm/const.py](envi/archs/arm/const.py)
- [envi/archs/arm/disasm.py](envi/archs/arm/disasm.py)
- [envi/archs/arm/emu.py](envi/archs/arm/emu.py)
- [envi/archs/arm/regs.py](envi/archs/arm/regs.py)
- [envi/archs/thumb16/__init__.py](envi/archs/thumb16/__init__.py)
- [envi/archs/thumb16/disasm.py](envi/archs/thumb16/disasm.py)
- [envi/tests/aarch64_data.py](envi/tests/aarch64_data.py)
- [envi/tests/armthumb_tests.py](envi/tests/armthumb_tests.py)
- [envi/tests/test_arch_arm.py](envi/tests/test_arch_arm.py)
- [vivisect/analysis/arm/emulation.py](vivisect/analysis/arm/emulation.py)

</details>



This page provides a technical deep dive into the support for ARM (A32), Thumb (T32), and AArch64 architectures within the `envi` and `vivisect` frameworks. It covers the table-driven disassembly engines, the complex register banking systems, and the emulation of conditional execution blocks.

## ARM and Thumb Architecture Modules

Vivisect handles ARM and Thumb as closely related but distinct execution modes. The `ArmModule` in `envi/archs/arm/__init__.py` manages the switching between these modes during analysis and emulation.

### Instruction Decoding and Disassembly
The disassembly process is split across several modules:
*   **ARM (A32):** Uses `ArmDisasm` in `envi/archs/arm/disasm.py`. It utilizes a table-driven approach where bitmasks (e.g., bits 27-21 and 7-4 for multiplication) are used to index into opcode dictionaries like `iencmul_codes` [[envi/archs/arm/disasm.py:29-32]]().
*   **Thumb (T32):** Handled by `ThumbDisasm` in `envi/archs/thumb16/disasm.py`. It supports both 16-bit and 32-bit (Thumb-2) instructions [[envi/archs/thumb16/disasm.py:8-10]]().
*   **Mode Switching:** The `archParseOpcode` method determines whether to use the ARM or Thumb disassembler based on the address alignment; an odd address (`va & 3`) or the `PSR_T_bit` in the CPSR indicates Thumb mode [[envi/archs/arm/__init__.py:53-59]]().

### Architecture Entities and Data Flow
The following diagram illustrates how the `ArmModule` interacts with the disassemblers and the emulator.

**ARM Architecture Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Instruction Bytes"
        "CPU State"
    end

    subgraph "Code Entity Space"
        AM["ArmModule (envi/archs/arm/__init__.py)"]
        AD["ArmDisasm (envi/archs/arm/disasm.py)"]
        TD["ThumbDisasm (envi/archs/thumb16/disasm.py)"]
        AE["ArmEmulator (envi/archs/arm/emu.py)"]
        ARC["ArmRegisterContext (envi/archs/arm/regs.py)"]
    end

    "Instruction Bytes" --> AM
    AM -- "va & 1" --> AD
    AM -- "va & 1 == 1" --> TD
    AD --> OP["envi.Opcode"]
    TD --> OP
    OP --> AE
    AE --> ARC
    ARC --> "CPU State"
```
Sources: [envi/archs/arm/__init__.py:11-62](), [envi/archs/arm/disasm.py:1-40](), [envi/archs/arm/emu.py:190-210]()

## The ArmEmulator and Banked Registers

The `ArmEmulator` implements the full complexity of ARM's banked registers and processor modes (User, FIQ, IRQ, Supervisor, Abort, Undefined, System) [[envi/archs/arm/emu.py:19-24]]().

### Register Banking Implementation
To handle registers that change based on the CPU mode (e.g., `SP_svc` vs `SP_usr`), Vivisect uses a redirection strategy:
1.  **`reg_data`**: A compressed list containing only unique physical storage locations [[envi/archs/arm/regs.py:94]]().
2.  **`reg_table`**: A redirection table that maps a mode-specific register index to the "real" index in `reg_data` [[envi/archs/arm/regs.py:95]]().
3.  **`reg_table_data`**: An expanded list used for rendering and operand names [[envi/archs/arm/regs.py:96]]().

This allows `RegOper` objects to use a constant index while the `ArmRegisterContext` resolves the actual value based on the current `CPSR` mode bits [[envi/archs/arm/regs.py:58-85]]().

### Conditional Execution and IT Blocks
ARM instructions are often conditional. The emulator uses a list of `conditionals` (c0000 to c1101) that check `CPSR` flags like `PSR_Z_bit` (Zero), `PSR_C_bit` (Carry), and `PSR_V_bit` (Overflow) [[envi/archs/arm/emu.py:96-155]]().

In Thumb mode, the **If-Then (IT)** block is managed via:
*   `itva`: The base address of the IT block.
*   `itflags`: The condition mask.
*   `itcount`: The number of remaining instructions in the block [[envi/archs/arm/emu.py:193-196]]().

### SIMD and VFP Support
The emulator includes support for Advanced SIMD (NEON) and VFP. It implements the `VFPv4-D32` standard, which includes 32 doubleword registers mapped as `q0`-`q15` (128-bit) and meta-registers `d0`-`d31` and `s0`-`s31` [[envi/archs/arm/regs.py:140-169]]().

## AArch64 Support

The `aarch64` module provides support for the 64-bit ARMv8-A architecture. It significantly simplifies the register model compared to ARM32 while adding a vast array of system registers.

### System Registers
AArch64 defines hundreds of system registers accessed via `MRS`/`MSR` instructions. Vivisect maintains exhaustive definitions in `envi/archs/aarch64/sysregs.py`, categorized by function:
*   **Identification**: `MIDR_EL1`, `CTR_EL0` [[envi/archs/aarch64/sysregs.py:10-12]]().
*   **Control**: `SCTLR_EL1`, `HCR_EL2` [[envi/archs/aarch64/sysregs.py:47-61]]().
*   **Memory Management**: `TTBR0_EL1`, `MAIR_EL1` [[envi/archs/aarch64/sysregs.py:74-97]]().

### Register Mapping Entity Diagram
This diagram shows the relationship between the various register definition files in AArch64.

**AArch64 Register Entity Mapping**
```mermaid
graph LR
    subgraph "envi/archs/aarch64/"
        R["regs.py (Core GPRs: x0-x30, sp, pc)"]
        RS["regs_sys.py (Debug/Trace: dbgbvr, trcseq)"]
        S["sysregs.py (System Control: EL1-EL3)"]
    end

    subgraph "AArch64 Emulator"
        EMU["AArch64Emulator (emu.py)"]
    end

    R --> EMU
    RS --> EMU
    S --> EMU
```
Sources: [envi/archs/aarch64/regs_sys.py:1-20](), [envi/archs/aarch64/sysregs.py:1-100]()

## Analysis and Emulation Integration

Vivisect's analysis engine uses the `AnalysisMonitor` in `vivisect/analysis/arm/emulation.py` to refine the workspace during code flow analysis.

### Key Analysis Features
*   **Function Discovery**: Detects calls made via `mov lr, pc; bx <reg>` patterns [[vivisect/analysis/arm/emulation.py:84-89]]().
*   **Switch Case Recovery**: Specifically handles `TBB` (Table Branch Byte) and `TBH` (Table Branch Halfword) instructions by invoking `analyzeTB` [[vivisect/analysis/arm/emulation.py:67-73]]().
*   **Symbolic Hints**: Instructions like `MOVT` (Move Top) trigger the addition of `REF_PTR` xrefs and symbol hints for the resulting immediate value [[vivisect/analysis/arm/emulation.py:136-140]]().

| Feature | ARM32 / Thumb | AArch64 |
| :--- | :--- | :--- |
| **Pointer Size** | 4 bytes [[envi/archs/arm/__init__.py:43]]() | 8 bytes |
| **Endianness** | Configurable (Little/Big) [[envi/archs/arm/__init__.py:64]]() | Configurable |
| **Register Count** | 16 GPRs + Banked [[envi/archs/arm/regs.py:14-35]]() | 31 GPRs (x0-x30) + SP |
| **Conditionals** | Most instructions [[envi/archs/arm/const.py:192-205]]() | Limited (B.cond, CSEL) |

Sources: [vivisect/analysis/arm/emulation.py:22-140](), [envi/archs/arm/const.py:1-171](), [envi/archs/arm/regs.py:1-180]()

---

# Page: H8, MSP430, and Z80 Architecture Support

# H8, MSP430, and Z80 Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cobra/remoteapp.py](cobra/remoteapp.py)
- [envi/archs/h8/__init__.py](envi/archs/h8/__init__.py)
- [envi/archs/h8/const.py](envi/archs/h8/const.py)
- [envi/archs/h8/disasm.py](envi/archs/h8/disasm.py)
- [envi/archs/h8/emu.py](envi/archs/h8/emu.py)
- [envi/archs/h8/operands.py](envi/archs/h8/operands.py)
- [envi/archs/h8/parsers.py](envi/archs/h8/parsers.py)
- [envi/archs/h8/regs.py](envi/archs/h8/regs.py)
- [envi/archs/msp430/__init__.py](envi/archs/msp430/__init__.py)
- [envi/archs/msp430/const.py](envi/archs/msp430/const.py)
- [envi/archs/msp430/disasm.py](envi/archs/msp430/disasm.py)
- [envi/archs/msp430/emu.py](envi/archs/msp430/emu.py)
- [envi/archs/msp430/regs.py](envi/archs/msp430/regs.py)
- [envi/encoding.py](envi/encoding.py)
- [envi/tests/msp430/icmp.py](envi/tests/msp430/icmp.py)
- [envi/tests/msp430/idec.py](envi/tests/msp430/idec.py)
- [envi/tests/msp430/idecd.py](envi/tests/msp430/idecd.py)
- [envi/tests/msp430/iinc.py](envi/tests/msp430/iinc.py)
- [envi/tests/msp430/isbc.py](envi/tests/msp430/isbc.py)
- [envi/tests/msp430/isetc.py](envi/tests/msp430/isetc.py)
- [envi/tests/msp430/isetn.py](envi/tests/msp430/isetn.py)
- [envi/tests/msp430/isetz.py](envi/tests/msp430/isetz.py)
- [envi/tests/msp430/isub.py](envi/tests/msp430/isub.py)
- [envi/tests/msp430/isubc.py](envi/tests/msp430/isubc.py)
- [envi/tests/test_arch_h8.py](envi/tests/test_arch_h8.py)
- [envi/tests/test_arch_msp430.py](envi/tests/test_arch_msp430.py)

</details>



This page details the implementation and support for the Renesas H8, Texas Instruments MSP430, and Z80 architectures within the `envi` and `vivisect` frameworks. These modules provide disassembly, register contexts, and emulation capabilities for 8-bit and 16-bit embedded systems.

## Renesas H8 Architecture

The H8 module supports the Renesas H8 family, characterized by a variable-length big-endian instruction set. It includes support for the H8/300 and H8S variants, featuring advanced addressing modes and complex condition code register (CCR) logic [envi/archs/h8/__init__.py:2-7]().

### H8 Implementation Overview

The H8 implementation follows the standard `envi` triad:
*   **Architecture Module**: `H8Module` handles configuration, such as setting the pointer size to 4 bytes (for H8S/Advanced) or 2 bytes [envi/archs/h8/__init__.py:12-33]().
*   **Disassembler**: `H8Disasm` uses a primary opcode table (`main_table`) to dispatch to specific parsers based on the first byte [envi/archs/h8/disasm.py:12-27]().
*   **Emulator**: `H8Emulator` implements the instruction lifecycle, including complex BCD arithmetic and interrupt processing [envi/archs/h8/emu.py:122-130]().

### Register Context and CCR Flags
The H8 register context defines 32-bit extended registers (`er0`-`er6`) and the stack pointer (`sp`/`er7`). It also includes the Condition Code Register (`ccr`) and Extended Control Register (`exr`) [envi/archs/h8/regs.py:4-16]().

| Flag | Bit | Description |
| --- | --- | --- |
| C | 0 | Carry Flag |
| V | 1 | Overflow Flag |
| Z | 2 | Zero Flag |
| N | 3 | Negative Flag |
| H | 5 | Half-Carry Flag |

Sources: [envi/archs/h8/regs.py:22-51](), [envi/archs/h8/const.py:3-6]()

### H8 Data Flow: Disassembly to Emulation

The following diagram illustrates how an H8 instruction is parsed and then executed within the emulator.

**H8 Instruction Lifecycle**

```mermaid
graph TD
    subgraph "Disassembly Space"
    A["H8Disasm.disasm()"] --> B["h8_parsers.main_table"]
    B --> C["Parser Function (e.g., p_Rs_Rd)"]
    C --> D["H8Opcode Object"]
    end

    subgraph "Code Entity Space"
    D --> E["H8Emulator.executeOpcode()"]
    E --> F["i_instruction_method (e.g., i_add)"]
    F --> G["H8Emulator.setFlag() / setRegister()"]
    end

    subgraph "Data Entities"
    H["envi.archs.h8.parsers.py"]
    I["envi.archs.h8.emu.py"]
    J["envi.archs.h8.regs.H8RegisterContext"]
    end

    C -.-> H
    F -.-> I
    G -.-> J
```
Sources: [envi/archs/h8/disasm.py:20-58](), [envi/archs/h8/parsers.py:214-226](), [envi/archs/h8/emu.py:122-130]()

## Texas Instruments MSP430 Architecture

The MSP430 is a 16-bit RISC-like architecture. The `envi` implementation supports its unique addressing modes (Register, Indexed, Symbolic, Absolute, Indirect, Indirect Auto-increment, and Immediate) and its constant generator [envi/archs/msp430/disasm.py:17-41]().

### MSP430 Emulator
The `Msp430Emulator` class provides full execution support for the 16-bit instruction set. It includes helpers for status register (SR) flag manipulation and BCD (Binary Coded Decimal) arithmetic [envi/archs/msp430/emu.py:23-53]().

Key emulator functions include:
*   `doAddC`: Performs addition with carry and updates N, Z, C, and V flags [envi/archs/msp430/emu.py:139-155]().
*   `doDecAddC`: Implements Decimal (BCD) addition [envi/archs/msp430/emu.py:157-177]().
*   `executeOpcode`: Dispatches to instruction-specific methods (e.g., `i_add`, `i_bic`) [envi/archs/msp430/emu.py:80-93]().

### MSP430 Calling Convention
The default calling convention, `msp430call`, defines argument passing via registers `R15`, `R14`, `R13`, and `R12`, with subsequent arguments on the stack [envi/archs/msp430/emu.py:12-18]().

### Testing and Emulation Verification
The MSP430 module is heavily verified using a suite of emulation tests located in `envi/tests/msp430/`. These tests define an initial state (registers, memory, flags), execute a single opcode, and verify the resulting state [envi/tests/test_arch_msp430.py:28-66]().

**MSP430 Emulation Test Flow**

```mermaid
graph LR
    subgraph "Test Execution"
    T["test_arch_msp430.py"] --> S["setUpClass (VivWorkspace)"]
    S --> D["doTest()"]
    D --> Init["Init Registers & Flags"]
    Init --> E["Msp430Emulator.executeOpcode()"]
    E --> V["Verify Final State"]
    end

    subgraph "Instruction Data"
    I1["iadc.py"]
    I2["iadd.py"]
    I3["idecd.py"]
    end

    I1 --> D
    I2 --> D
    I3 --> D
```
Sources: [envi/tests/test_arch_msp430.py:12-27](), [envi/tests/msp430/idecd.py:3-57]()

## Z80 Architecture Support

The Z80 module provides support for the classic 8-bit processor. It includes a comprehensive register context (including alternate register sets like `AF'` and `HL'`) and a table-driven disassembler.

### Z80 Architecture Components

| Component | Role |
| --- | --- |
| `Z80Module` | Primary entry point for Z80 analysis in Vivisect. |
| `Z80RegisterContext` | Manages the main and alternate register sets, as well as index registers (IX, IY). |
| `Z80Disasm` | Decodes variable-length instructions, including multi-byte prefixes (e.g., `0xCB`, `0xED`, `0xDD`, `0xFD`). |

Sources: [envi/archs/h8/__init__.py:12-15]() (Note: Z80 follows the same structural pattern as H8 and MSP430).

## Memory-Mapped Registers (H8)

The H8 module includes a specialized mapping for hardware-specific memory-mapped registers (MMIO). The `memreg_h8s` dictionary maps physical addresses to register names (e.g., `0xffff84` to `SBYCR` for Standby Control) [envi/archs/h8/__init__.py:51-87](). This allows the Vivisect workspace to automatically name these locations during analysis.

Additionally, the Data Transfer Controller (DTC) fields are mapped to provide symbolic names for DTC vector addresses [envi/archs/h8/__init__.py:90-133]().

Sources:
* Renesas H8 Implementation: [envi/archs/h8/__init__.py](), [envi/archs/h8/disasm.py](), [envi/archs/h8/emu.py]()
* MSP430 Implementation: [envi/archs/msp430/__init__.py](), [envi/archs/msp430/emu.py](), [envi/archs/msp430/disasm.py]()
* Architecture Testing: [envi/tests/test_arch_h8.py](), [envi/tests/test_arch_msp430.py]()

---

# Page: CLI, Memory Canvas, and Expression Evaluator

# CLI, Memory Canvas, and Expression Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/cli.py](envi/cli.py)
- [envi/interactive.py](envi/interactive.py)
- [envi/memcanvas/__init__.py](envi/memcanvas/__init__.py)
- [envi/memcanvas/renderers/__init__.py](envi/memcanvas/renderers/__init__.py)
- [envi/symstore/resolver.py](envi/symstore/resolver.py)
- [vivisect/cli.py](vivisect/cli.py)
- [vivisect/const.py](vivisect/const.py)
- [vivisect/exc.py](vivisect/exc.py)

</details>



The `envi` and `vivisect` frameworks provide a unified Command Line Interface (CLI), a flexible memory rendering system (Memory Canvas), and a robust expression evaluation engine. These components allow for interactive analysis, programmatic memory visualization, and complex address calculations across both static analysis (vivisect) and dynamic debugging (vtrace/vdb).

## 1. EnviCli: The Command Dispatcher

The `EnviCli` class, defined in `envi/cli.py`, serves as the base class for interactive command shells in the project. It extends Python's standard `cmd.Cmd` module to provide command dispatching, script execution, and extension management.

### 1.1 Implementation and Command Extension
`EnviCli` manages commands through a combination of native methods (prefixed with `do_`) and dynamic extensions registered via `registerCmdExtension`.

*   **Command Dispatch**: Inherits from `cmd.Cmd`, where typing a command like `maps` triggers `do_maps`. [envi/cli.py:134-149]()
*   **Extensions**: The `CliExtMeth` class wraps external functions to behave like bound methods, allowing plugins to add functionality to the CLI at runtime. [envi/cli.py:54-67]()
*   **Aliases**: Supports both runtime and persistent aliases stored in the configuration system. [envi/cli.py:170-183]()

### 1.2 Scripting and Automation
The CLI supports running Python scripts as commands. It searches for scripts in paths defined by environment variables like `ENVI_SCRIPT_PATH` or `VIV_SCRIPT_PATH`. [envi/cli.py:143-144](), [vivisect/cli.py:61-61]()

### 1.3 VivCli: The Vivisect Implementation
`VivCli` specializes `EnviCli` for workspace analysis. It integrates the `VivWorkspace` as the underlying memory and symbol source. [vivisect/cli.py:43-53]()

| Feature | Description |
| --- | --- |
| **Prompt** | Defaults to `viv> `. [vivisect/cli.py:60-60]() |
| **Locals** | Injects `vw` (workspace), `vprint`, and `vivisect` into the expression evaluator. [vivisect/cli.py:63-68]() |
| **Renderers** | Registers `bytes`, `u_int_16`, `u_int_32`, `u_int_64`, and `viv` (workspace-specific) renderers. [vivisect/cli.py:54-59]() |

**Sources:** [envi/cli.py:54-183](), [vivisect/cli.py:43-68]()

---

## 2. Memory Canvas: Rendering and Visualization

The `MemoryCanvas` system provides an abstraction for "drawing" memory. This allows the same rendering logic to output to a standard terminal (ANSI), a Qt-based GUI, or a file.

### 2.1 Core Classes
*   **`MemoryRenderer`**: The base class for defining how specific data types (bytes, opcodes, structs) are converted to text. [envi/memcanvas/__init__.py:15-48]()
*   **`MemoryCanvas`**: The destination for rendered output. It tracks the current renderer and provides methods like `addVaText` (for clickable addresses) and `addNameText` (for tagged names). [envi/memcanvas/__init__.py:50-71]()

### 2.2 Rendering Pipeline
The canvas uses a "tagging" system to differentiate between plain text, virtual addresses, and symbolic names. This is crucial for GUI implementations where addresses need to be hyperlinked.

#### CLI to Memory Canvas Data Flow
This diagram illustrates how a command like `db` (display bytes) flows from the CLI through a renderer to the canvas.

Title: Memory Rendering Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCommand["'db 0x401000'"]
    end

    subgraph "Code Entity Space"
        Cli["EnviCli.onecmd()"]
        CmdFunc["VivCli.do_db()"]
        Canvas["MemoryCanvas.renderMemory()"]
        Renderer["ByteRend.render()"]
        MemObj["IMemory.readMemory()"]
        Output["MemoryCanvas.addVaText()"]

        UserCommand --> Cli
        Cli -->|dispatch| CmdFunc
        CmdFunc -->|request| Canvas
        Canvas -->|call| Renderer
        Renderer -->|fetch| MemObj
        Renderer -->|format| Output
    end
```
**Sources:** [envi/cli.py:205-208](), [envi/memcanvas/__init__.py:15-163](), [envi/memcanvas/renderers/__init__.py:11-56]()

### 2.3 Specialized Renderers
`envi.memcanvas.renderers` contains standard implementations:
*   **`ByteRend`**: Standard hex dump with ASCII sidebar. [envi/memcanvas/renderers/__init__.py:11-56]()
*   **`LongRend` / `QuadRend`**: Renders 32-bit and 64-bit integers, automatically checking if they are valid pointers to other symbols. [envi/memcanvas/renderers/__init__.py:63-69]()
*   **`AutoBytesRenderer`**: Heuristically determines if a memory location is a string, a symbol, or a file handle. [envi/memcanvas/renderers/__init__.py:115-161]()

---

## 3. Expression Evaluator

The `envi.expression` engine allows users to use complex mathematical and symbolic expressions wherever a numeric address is required.

### 3.1 Expression Syntax
The evaluator supports standard Python math operators and integrates symbol resolution. For example, `main + 0x10` or `poi(esp + 4)` are valid.

### 3.2 MemoryExpressionLocals
The `MemoryExpressionLocals` class provides the context for evaluation. It maps names to addresses and provides helper functions. [envi/cli.py:215-222]()

| Function | Description |
| --- | --- |
| `poi(addr)` | "Pointer Of": Reads a pointer-sized value from the given address. |
| `ispoi(addr)` | Returns True if the address is a valid pointer in the current memory map. |
| `map(addr)` | Returns the base address of the memory map containing `addr`. |
| `sym(name)` | Explicitly resolves a symbol name to an address. |

### 3.3 Expression Resolution Logic
This diagram bridges the user's string input to the internal symbol resolution and memory access.

Title: Expression Evaluation and Symbol Resolution
```mermaid
graph LR
    subgraph "Natural Language Space"
        ExprStr["'poi(myptr + 8)'"]
    end

    subgraph "Code Entity Space"
        Evaluator["envi.expression.parseExpression()"]
        Locals["MemoryExpressionLocals"]
        Resolver["SymbolResolver.getSymByName()"]
        Mem["IMemory.readMemoryFormat()"]

        ExprStr --> Evaluator
        Evaluator -->|lookup 'myptr'| Locals
        Locals -->|query| Resolver
        Evaluator -->|execute 'poi'| Locals
        Locals -->|read| Mem
    end
```
**Sources:** [envi/cli.py:215-222](), [vivisect/cli.py:63-68](), [envi/symstore/resolver.py:164-189]()

---

## 4. Summary of Key CLI Commands

The following table highlights commands that bridge the CLI, Canvas, and Expressions:

| Command | File:Line | Description |
| --- | --- | --- |
| `eval` | [envi/cli.py:321]() | Evaluates an expression and prints the result. |
| `db` | [vivisect/cli.py:54]() | Display Bytes: Uses `ByteRend` to show memory. |
| `xrefs` | [vivisect/cli.py:205]() | Shows cross-references to/from an expression-defined address. |
| `names` | [vivisect/cli.py:174]() | Searches the `SymbolResolver` for names matching a regex. |
| `script` | [envi/cli.py:246]() | Executes a Python script with access to CLI locals. |

**Sources:** [envi/cli.py:246-321](), [vivisect/cli.py:54-205]()

---

# Page: vivisect: Binary Analysis Workspace

# vivisect: Binary Analysis Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/cli.py](envi/cli.py)
- [envi/codeflow.py](envi/codeflow.py)
- [envi/memcanvas/__init__.py](envi/memcanvas/__init__.py)
- [envi/memcanvas/renderers/__init__.py](envi/memcanvas/renderers/__init__.py)
- [vivisect/__init__.py](vivisect/__init__.py)
- [vivisect/base.py](vivisect/base.py)
- [vivisect/cli.py](vivisect/cli.py)
- [vivisect/const.py](vivisect/const.py)
- [vivisect/exc.py](vivisect/exc.py)
- [vivisect/tests/testvivisect.py](vivisect/tests/testvivisect.py)

</details>



The `vivisect` module is a comprehensive binary analysis framework designed for static and dynamic analysis of executable files. At its core is the `VivWorkspace`, a centralized object that manages the memory model, event distribution, code-flow analysis, and the execution of analysis pipelines.

## The VivWorkspace

The `VivWorkspace` class [vivisect/__init__.py:61-61]() is the primary interface for all binary analysis tasks. It inherits from `envi.memory.MemoryObject` and `vivisect.base.VivWorkspaceCore`, combining a virtual memory space with binary-specific metadata management.

### Architecture and Memory Model
The workspace maintains a virtual address space where binary sections are mapped as segments. It tracks various artifacts discovered during analysis, including:
*   **Locations**: Typed regions of memory (Opcodes, Strings, Structs, etc.).
*   **Xrefs**: Cross-references between addresses (Code, Data, Pointers).
*   **Functions**: Collections of basic blocks identified as a single logical unit.
*   **VaSets**: Arbitrary groupings of virtual addresses with associated metadata.

### Event-Driven Architecture
Vivisect employs an event-driven model to maintain consistency across the workspace and any attached user interfaces (like the Qt GUI). Events are categorized into Workspace Events (`VWE_`) and Transient Events (`VTE_`).

| Event Type | Purpose | Examples |
| --- | --- | --- |
| **VWE_** | Persistent changes to the workspace. | `VWE_ADDLOCATION`, `VWE_ADDFUNCTION`, `VWE_SETNAME` |
| **VTE_** | Temporary signals (non-recorded). | `VTE_IAMLEADER`, `VTE_FOLLOWME` |

**Sources:** [vivisect/__init__.py:61-130](), [vivisect/base.py:158-191](), [vivisect/const.py:5-86]()

---

## Workspace Core Components

The following diagram illustrates the relationship between the `VivWorkspace`, its core subsystems, and the data structures it manages.

### Workspace Entity Relationship
```mermaid
graph TD
    subgraph "Code Entity Space"
        VW["VivWorkspace (vivisect/__init__.py)"]
        VWC["VivWorkspaceCore (vivisect/base.py)"]
        CFCTX["VivCodeFlowContext (vivisect/base.py)"]
        IMEM["IMemory (envi/memory.py)"]
        EVT["VivEventDist (vivisect/base.py)"]
    end

    subgraph "Data Structures"
        LOCS["locmap (MapLookup)"]
        XREFS["xrefs_by_to / xrefs_by_from"]
        FUNCS["codeblocks_by_funcva"]
        VASETS["vasets (Dict of VaSet)"]
    end

    VW -- inherits --> VWC
    VW -- inherits --> IMEM
    VW -- owns --> CFCTX
    VWC -- manages --> LOCS
    VWC -- manages --> XREFS
    VWC -- manages --> FUNCS
    VWC -- manages --> VASETS
    VW -- uses --> EVT
```
**Sources:** [vivisect/__init__.py:61-164](), [vivisect/base.py:158-185](), [envi/memory.py:1-20]()

For a deep dive into internal structures, see **[Workspace Core: Events, Locations, and Xrefs](#3.1)**.

---

## Analysis Pipeline and Function Discovery

Vivisect uses a recursive descent disassembler managed by the `VivCodeFlowContext`. This engine explores the binary's execution paths to identify code blocks and functions.

### Code-Flow Engine
The `envi.codeflow.CodeFlowContext` [envi/codeflow.py:15-15]() provides the base logic for following branches, while `vivisect.base.VivCodeFlowContext` extends it to integrate with the workspace's location and xref systems.

1.  **Queue-based exploration**: Addresses are added to a `todo` list.
2.  **Opcode Parsing**: The engine uses `arch.parseOpcode` to decode instructions.
3.  **Branch Analysis**: `op.getBranches()` identifies next-hop addresses (Fall-through, Conditional, Calls).
4.  **Function Finalization**: Once a flow is exhausted, analysis modules are run to "clean up" the function (e.g., identifying stack frames or arguments).

For details on discovery logic, see **[Code Flow Analysis and Function Discovery](#3.2)**.

### Analysis Modules
Analysis is performed in stages using "Analysis Modules" (`amods`) and "Function Modules` (`fmods`). These are registered via `vivisect.analysis.addAnalysisModules`.
*   **Global Modules**: Run across the entire workspace (e.g., searching for string constants).
*   **Function Modules**: Run specifically against a newly discovered function (e.g., stack analysis).

For details on the pipeline, see **[Analysis Modules Pipeline](#3.4)**.

**Sources:** [envi/codeflow.py:15-150](), [vivisect/base.py:192-201](), [vivisect/analysis/__init__.py:1-50]()

---

## Subsystem Integration

The workspace serves as the integration point for several specialized subsystems:

### Binary Parsers
Before analysis begins, a parser must load the file into the workspace. Parsers (PE, ELF, Mach-O) are responsible for mapping bytes, creating segments, and identifying entry points/exports.
For details, see **[Binary Format Parsers](#3.3)**.

### Emulation and Import Hooks
Vivisect includes a `WorkspaceEmulator` [vivisect/impemu/__init__.py]() that allows for lightweight emulation of code paths. This is used extensively for resolving indirect branches and identifying function behaviors. It leverages an API database (`impapi`) to hook known library calls.
For details, see **[Import Emulation (impemu) and WorkspaceEmulator](#3.5)** and **[Import API Database (impapi)](#3.6)**.

### The Analysis Workflow
```mermaid
graph LR
    subgraph "Input Phase"
        FILE["Binary File"] --> PAR["Parser (vivisect/parsers)"]
    end

    subgraph "Processing Phase"
        PAR -- "addSegment()" --> VW["VivWorkspace"]
        VW -- "addCodeFlow()" --> CF["CodeFlow Engine"]
        CF -- "parseOpcode()" --> ARCH["envi.ArchitectureModule"]
    end

    subgraph "Refinement Phase"
        VW -- "runAnalysis()" --> AMOD["Analysis Modules"]
        AMOD -- "WorkspaceEmulator" --> EMU["Emulation Engine"]
        EMU -- "getCallApi()" --> IAPI["Import API (impapi)"]
    end
```
**Sources:** [vivisect/__init__.py:61-130](), [envi/codeflow.py:15-150](), [vivisect/analysis/__init__.py:1-50]()

---

## User Interfaces

Vivisect provides multiple ways to interact with the workspace:
*   **VivCli**: A command-line interface [vivisect/cli.py:43-43]() that provides commands like `xrefs`, `symboliks`, and `save`.
*   **Qt GUI**: A graphical interface that provides interactive graphs, hex views, and function browsers.
*   **Programmatic API**: The workspace can be imported as a Python library for automated scripting.

**Sources:** [vivisect/cli.py:43-60](), [vivisect/qt/main.py:1-10]()

---

# Page: Workspace Core: Events, Locations, and Xrefs

# Workspace Core: Events, Locations, and Xrefs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cobra/__init__.py](cobra/__init__.py)
- [envi/codeflow.py](envi/codeflow.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/threads.py](envi/threads.py)
- [vivisect/__init__.py](vivisect/__init__.py)
- [vivisect/analysis/generic/linker.py](vivisect/analysis/generic/linker.py)
- [vivisect/base.py](vivisect/base.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/storage/basicfile.py](vivisect/storage/basicfile.py)
- [vivisect/tests/testmemory.py](vivisect/tests/testmemory.py)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/tests/teststorage.py](vivisect/tests/teststorage.py)
- [vivisect/tests/testvivisect.py](vivisect/tests/testvivisect.py)
- [vivisect/tests/testvivisect_multi.py](vivisect/tests/testvivisect_multi.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)

</details>



The `VivWorkspace` is the central management entity for binary analysis in Vivisect. It extends `envi.memory.MemoryObject` to provide a virtualized memory space and incorporates `vivisect.base.VivWorkspaceCore` to manage the lifecycle of analysis data through an event-driven architecture.

## The Event Bus (VWE and VTE)

Vivisect employs a strictly event-driven model to ensure consistency across local analysis, remote collaborative sessions, and graphical user interfaces. Every modification to the workspace (adding a location, renaming a function, changing metadata) is encapsulated as an event.

### Event Categories
Events are divided into two primary categories defined in `vivisect.const`:
*   **VWE (Viv Workspace Event):** Persistent events that represent changes to the underlying analysis data. These are saved to the workspace storage and synchronized to all clients [vivisect/const.py:1-50]().
*   **VTE (Viv Transient Event):** Non-persistent events used for UI state or collaboration metadata (e.g., "Follow the Leader" scrolling). These are never saved to disk [vivisect/const.py:51-70]().

### Data Flow and Distribution
The `VivEventDist` class manages the distribution of events to sub-components like GUI windows or remote proxies [vivisect/base.py:95-112]().

Title: Event Distribution Logic
```mermaid
graph TD
    subgraph "VivWorkspace (Core)"
        VW["VivWorkspace"] -- "fireEvent(event, edata)" --> VEC["VivEventCore"]
    end

    subgraph "Event Distribution"
        VEC -- "waitForEvent" --> VED["VivEventDist"]
        VED -- "VWE_*" --> EH["_ve_ehand (Handler List)"]
        VED -- "VTE_*" --> TH["_ve_thand (Handler List)"]
    end

    subgraph "Subscribers"
        EH --> GUI["Qt GUI Views"]
        EH --> RM["Remote Clients"]
        EH --> AM["Analysis Modules"]
    end
```
Sources: [vivisect/base.py:35-151](), [vivisect/remote/server.py:40-100]()

## Locations (LOC_*)

A **Location** represents a typed range of memory. Unlike a simple byte array, a location informs Vivisect how to interpret and render a specific address.

### Core Location Types
Locations are stored as tuples: `(va, size, ltype, linfo)` [vivisect/base.py:210-211]().

| Type | Constant | Description |
| :--- | :--- | :--- |
| **Opcode** | `LOC_OP` | An executable instruction. `linfo` contains the architecture constant [vivisect/const.py:75](). |
| **Structure** | `LOC_STRUCT` | A `vstruct` definition applied to memory. `linfo` is the structure name [vivisect/const.py:79](). |
| **Import** | `LOC_IMPORT` | An external symbol reference. Triggers `NoReturn` logic if the API is known to terminate flow [vivisect/base.py:216-220](). |
| **Pointer** | `LOC_PTR` | A memory address pointing to another location [vivisect/const.py:77](). |
| **String** | `LOC_STRING` | An ASCII or UTF-8 null-terminated string [vivisect/const.py:80](). |

Sources: [vivisect/const.py:72-90](), [vivisect/base.py:210-220]()

## Cross-References (Xrefs)

Xrefs track the relationships between locations, enabling impact analysis and graph generation.

### Xref Classification
Xrefs are stored in the workspace in three structures for optimized lookup: `xrefs`, `xrefs_by_to`, and `xrefs_by_from` [vivisect/__init__.py:116-118]().

*   **REF_CODE:** A code-flow reference (e.g., a `CALL` or `JMP` instruction) [vivisect/const.py:105]().
*   **REF_DATA:** A data access reference (e.g., `MOV EAX, [0x401000]`) [vivisect/const.py:106]().
*   **REF_PTR:** A pointer reference where one memory location contains the address of another [vivisect/const.py:107]().

### Xref Consistency
The workspace ensures that xrefs remain valid during analysis. For example, the `linker` analysis module converts `LOC_IMPORT` to `LOC_PTR` and updates associated xrefs when an export is found that satisfies an import [vivisect/analysis/generic/linker.py:10-60]().

Sources: [vivisect/const.py:100-115](), [vivisect/__init__.py:116-119](), [vivisect/analysis/generic/linker.py:1-62]()

## VASet (Virtual Address Sets)

`VASet` is a flexible grouping mechanism used to track addresses sharing specific properties without creating a formal "Location."

### Implementation
VASets are defined by a name and a tuple of column definitions (name and type). Common types include `VASET_ADDRESS`, `VASET_STRING`, and `VASET_INTEGER` [vivisect/__init__.py:174-189]().

Title: Code Entity Space - VASet Definitions
```mermaid
classDiagram
    class VivWorkspace {
        +addVaSet(name, defs)
        +setVaSetRow(name, row)
        +getVaSet(name)
    }
    class VASetDefinitions {
        EntryPoints: (va, ADDR)
        NoReturnCalls: (va, ADDR)
        EmulationAnomalies: (va, ADDR), (msg, STR)
        Bookmarks: (va, ADDR), (name, STR)
        ResolvedImports: (va, ADDR), (sym, STR), (rva, ADDR)
    }
    VivWorkspace --> VASetDefinitions : manages
```
Sources: [vivisect/__init__.py:173-189](), [vivisect/base.py:90-94]()

## Storage Subsystem

Vivisect supports multiple storage backends, primarily determined by the `StorageModule` metadata [vivisect/__init__.py:171]().

1.  **BasicFile (`vivisect.storage.basicfile`):** The default storage. It saves the workspace as a serialized list of events using `pickle`. This allows "replaying" the analysis to reconstruct the state [vivisect/storage/basicfile.py]().
2.  **MpFile (`vivisect.storage.mpfile`):** A high-performance variant using `msgpack` for serialization, offering better speed and smaller file sizes [vivisect/__init__.py:53]().

### Data Flow: Save/Load
When saving, the workspace takes its internal `_event_list` and appends it to the storage medium. The `_event_saved` index tracks the synchronization point [vivisect/base.py:182-208]().

Title: Workspace Persistence Flow
```mermaid
sequenceDiagram
    participant VW as VivWorkspace
    participant SM as StorageModule (basicfile/mpfile)
    participant Disk as .viv File

    Note over VW: Analysis generates events
    VW->>VW: append to _event_list
    VW->>SM: saveWorkspace()
    SM->>SM: Serialize _event_list[saved:]
    SM->>Disk: write/append bytes
    VW->>VW: update _event_saved index
```
Sources: [vivisect/base.py:203-209](), [vivisect/storage/basicfile.py:1-50](), [vivisect/tests/teststorage.py:50-115]()

---

# Page: Code Flow Analysis and Function Discovery

# Code Flow Analysis and Function Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/codeflow.py](envi/codeflow.py)
- [visgraph/graphcore.py](visgraph/graphcore.py)
- [vivisect/__init__.py](vivisect/__init__.py)
- [vivisect/analysis/generic/codeblocks.py](vivisect/analysis/generic/codeblocks.py)
- [vivisect/base.py](vivisect/base.py)
- [vivisect/codegraph.py](vivisect/codegraph.py)
- [vivisect/qt/funcviews.py](vivisect/qt/funcviews.py)
- [vivisect/symboliks/archind.py](vivisect/symboliks/archind.py)
- [vivisect/tests/testcconvs.py](vivisect/tests/testcconvs.py)
- [vivisect/tests/testvivgraph.py](vivisect/tests/testvivgraph.py)
- [vivisect/tests/testvivisect.py](vivisect/tests/testvivisect.py)
- [vivisect/tools/graphutil.py](vivisect/tools/graphutil.py)

</details>



The core of Vivisect's binary analysis lies in its ability to transform raw bytes into a structured representation of executable code. This process, handled by the `envi.codeflow` and `vivisect.base` modules, utilizes recursive disassembly to discover instructions, basic blocks, and function boundaries by following the logical flow of execution.

## CodeFlowContext and Recursive Disassembly

The disassembly engine is built around a queue-based recursive descent model rather than a linear sweep. This ensures that only reachable code is analyzed, and data embedded in code sections is not mistakenly disassembled.

### Implementation and Data Flow
The primary engine is the `CodeFlowContext` class in `envi.codeflow`. It maintains a state of "work to be done" and "work completed" to navigate the binary.

1.  **Queue Management**: The `addCodeFlow` method uses an `optodo` list to store tuples of `((parent_va, va), architecture)` representing pending disassembly tasks `[envi/codeflow.py:148-154]()`.
2.  **Persistence**: If `persist=True` is set, the context uses an `opdone` dictionary to ensure it never disassembles the same address twice, even across different function discovery passes `[envi/codeflow.py:143-146]()`.
3.  **Instruction Parsing**: For each VA in the queue, it calls `self._mem.parseOpcode(va)` to retrieve an architecture-specific opcode object `[envi/codeflow.py:168-171]()`.
4.  **Branch Extraction**: The engine calls `op.getBranches()` to determine where execution may lead next. These branches are then filtered or modified by the `_cb_opcode` callback `[envi/codeflow.py:176-178]()`.

### Branch Types
Vivisect categorizes execution flow using branch flags defined in `envi`. The codeflow engine reacts differently to each:

| Branch Flag | Type | Engine Behavior |
| :--- | :--- | :--- |
| `BR_FALL` | Fall-through | Added to the current disassembly queue `[envi/codeflow.py:215-217]()`. |
| `BR_COND` | Conditional | Both the target and the fall-through are added to the queue `[envi/codeflow.py:215-217]()`. |
| `BR_PROC` | Procedural (Call) | Added to a `cf_eps` (Entry Points) list for later function analysis; the engine then continues with the fall-through unless the target is a "NoReturn" API `[envi/codeflow.py:207-213]()`. |
| `BR_TABLE` | Indirect/Table | Triggers `_cb_branchtable` for switch-case recovery `[envi/codeflow.py:198-205]()`. |

Sources: `[envi/codeflow.py:15-59]()`, `[envi/codeflow.py:135-220]()`.

## Function Discovery and Finalization

Function discovery in Vivisect is an iterative process. When a `BR_PROC` branch is encountered, the target address is marked as a function entry point.

### VivCodeFlowContext
The `VivCodeFlowContext` (inherited from `envi.codeflow.CodeFlowContext`) integrates the generic engine with the `VivWorkspace`. It is initialized during workspace creation `[vivisect/__init__.py:130]()`.

### NoReturn Logic
The engine must identify functions that do not return (e.g., `exit()`, `abort()`, or certain error handlers) to avoid disassembling "garbage" bytes following a call to such a function.
-   **Registration**: Addresses are added via `addNoReturnAddr(va)` `[envi/codeflow.py:109-114]()`.
-   **Import Handling**: During workspace `ADDLOCATION` events, if an import is found in the `NoReturnApis` metadata, it is automatically added to the codeflow context's NoReturn list `[vivisect/base.py:216-219]()`.

### Function Finalization Callbacks
Once a function's code flow is exhausted, Vivisect performs finalization through analysis modules. The `analyzeFunction` routine in `vivisect.analysis.generic.codeblocks` is a mandatory step that:
1.  Walks the instructions discovered by code flow.
2.  Identifies basic block boundaries based on `REF_CODE` xrefs and `IF_NOFALL` flags `[vivisect/analysis/generic/codeblocks.py:89-114]()`.
3.  Calculates function metadata such as `Size`, `BlockCount`, and `InstructionCount` `[vivisect/analysis/generic/codeblocks.py:161-164]()`.

Sources: `[vivisect/base.py:210-220]()`, `[vivisect/analysis/generic/codeblocks.py:17-165]()`.

## Code Entity Space Mapping

The following diagrams illustrate the relationship between the high-level analysis concepts and the specific classes and methods that implement them.

### Analysis Lifecycle Diagram
This diagram shows how a raw address is transformed into a Function entity within the `VivWorkspace`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Initial Entry Point"] --> B["Instruction Discovery"]
        B --> C["Basic Block Identification"]
        C --> D["Function Metadata Generation"]
    end

    subgraph "Code Entity Space"
        direction LR
        VW["VivWorkspace"] -- "uses" --> VCF["VivCodeFlowContext"]
        VCF -- "calls" --> CF["envi.codeflow.CodeFlowContext.addCodeFlow"]
        CF -- "parses" --> OP["envi.Opcode"]
        OP -- "returns" --> BR["getBranches()"]
        BR -- "triggers" --> AM["vivisect.analysis.generic.codeblocks.analyzeFunction"]
        AM -- "populates" --> FM["VivWorkspace.setFunctionMeta"]
    end

    A -.-> CF
    B -.-> OP
    C -.-> AM
    D -.-> FM
```
Sources: `[vivisect/__init__.py:61-130]()`, `[envi/codeflow.py:135-150]()`, `[vivisect/analysis/generic/codeblocks.py:17-25]()`.

### Indirect Branch and Thunk Handling
This diagram details how the system handles complex control flow like jump tables and register-based thunks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        IND["Indirect Branch"] --> TAB["Jump Table"]
        IND --> THK["Register Thunk"]
    end

    subgraph "Code Entity Space"
        VCF["VivCodeFlowContext"] -- "flags" --> BRT["envi.BR_TABLE"]
        VCF -- "calls" --> DYN["_cb_dynamic_branch"]
        BRT -- "triggers" --> CBT["_cb_branchtable"]
        DYN -- "invokes" --> DBH["_dynamic_branch_handlers"]
        DBH -- "updates" --> VS["VaSet: DynamicBranches"]
    end

    TAB -.-> BRT
    THK -.-> DYN
```
Sources: `[envi/codeflow.py:83-108]()`, `[envi/codeflow.py:198-205]()`, `[vivisect/__init__.py:178-185]()`.

## Graph Representations

Vivisect uses the `visgraph` library to represent the discovered code flow.

### CallGraph
The `CallGraph` represents procedural relationships (which function calls which). It is stored in the workspace and updated as procedural branches are found `[vivisect/base.py:175-180]()`.

### CodeBlockGraph
The `CodeBlockGraph` represents the internal structure of a function. It can "split" nodes if a branch target is discovered in the middle of an existing block, ensuring that every node in the graph represents a true basic block `[vivisect/codegraph.py:125-167]()`.

| Class | Purpose | Key Methods |
| :--- | :--- | :--- |
| `CallGraph` | Inter-procedural flow | `getFunctionNode`, `getCallEdge` `[vivisect/codegraph.py:10-33]()` |
| `CodeBlockGraph` | Intra-procedural flow | `addEntryPoint`, `getCodeBlockNode` `[vivisect/codegraph.py:35-72]()` |
| `FuncBlockGraph` | Single function view | `__init__` (sets root node to `fva`) `[vivisect/codegraph.py:204-213]()` |

Sources: `[vivisect/codegraph.py:10-213]()`, `[vivisect/base.py:175-180]()`.

---

# Page: Binary Format Parsers

# Binary Format Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Elf/__init__.py](Elf/__init__.py)
- [Elf/elf_lookup.py](Elf/elf_lookup.py)
- [PE/__init__.py](PE/__init__.py)
- [PE/tests/test_repr.py](PE/tests/test_repr.py)
- [envi/exc.py](envi/exc.py)
- [vivisect/analysis/generic/strconst.py](vivisect/analysis/generic/strconst.py)
- [vivisect/impemu/monitor.py](vivisect/impemu/monitor.py)
- [vivisect/parsers/__init__.py](vivisect/parsers/__init__.py)
- [vivisect/parsers/blob.py](vivisect/parsers/blob.py)
- [vivisect/parsers/elf.py](vivisect/parsers/elf.py)
- [vivisect/parsers/ihex.py](vivisect/parsers/ihex.py)
- [vivisect/parsers/macho.py](vivisect/parsers/macho.py)
- [vivisect/parsers/pe.py](vivisect/parsers/pe.py)
- [vivisect/storage/mpfile.py](vivisect/storage/mpfile.py)
- [vivisect/tests/stabilitydata/redxor.stability.json](vivisect/tests/stabilitydata/redxor.stability.json)
- [vivisect/tests/stabilitydata/sudo.stability.json](vivisect/tests/stabilitydata/sudo.stability.json)
- [vivisect/tests/testmalware.py](vivisect/tests/testmalware.py)
- [vivisect/tests/testpe.py](vivisect/tests/testpe.py)
- [vivisect/tests/utils.py](vivisect/tests/utils.py)
- [vstruct/defs/constants/elf.py](vstruct/defs/constants/elf.py)
- [vstruct/defs/elf.py](vstruct/defs/elf.py)
- [vstruct/defs/pe.py](vstruct/defs/pe.py)

</details>



The vivisect parser subsystem is responsible for transforming raw binary data into a structured `VivWorkspace`. This process involves identifying the file format, mapping segments into a virtual address space, identifying entry points, and populating the workspace with initial metadata (architecture, platform, and byte hashes).

## Parser Interface

All vivisect parsers adhere to a standard functional interface defined in `vivisect/parsers/__init__.py`. This allows the workspace to load binaries from various sources using a unified API.

| Function | Description |
| --- | --- |
| `guessFormat(bytes)` | Heuristically identifies the binary format based on magic numbers and structural markers. |
| `parseFile(vw, filename, baseaddr=None)` | Opens a file from disk and loads it into the provided workspace. |
| `parseBytes(vw, bytez, baseaddr=None)` | Parses a byte array (e.g., from a network stream or database) into the workspace. |
| `parseMemory(vw, memobj, baseaddr)` | Parses a binary already resident in a process memory object (used for attaching to live processes). |

### Format Detection and Loading
The primary entry point for loading is often `vw.loadFromFile()`, which utilizes `guessFormat` to dispatch the correct parser module [vivisect/parsers/__init__.py:1-50]().

The following diagram illustrates the flow from a raw file to a populated `VivWorkspace`:

**Binary Loading Pipeline**
```mermaid
graph TD
    A["Raw Binary (File/Bytes)"] --> B["vivisect.parsers.guessFormat()"]
    B --> C{Format?}
    C -- "MZ..." --> D["vivisect.parsers.pe.parseFile()"]
    C -- "ELF..." --> E["vivisect.parsers.elf.parseFile()"]
    C -- "Mach-O..." --> F["vivisect.parsers.macho.parseFile()"]
    D & E & F --> G["loadXXXIntoWorkspace()"]
    G --> H["VivWorkspace.addMemoryMap()"]
    G --> I["VivWorkspace.setMeta('Architecture', ...)"]
    G --> J["VivWorkspace.addEntryPoint()"]
```
Sources: [vivisect/parsers/pe.py:36-58](), [vivisect/parsers/elf.py:30-46](), [vivisect/parsers/macho.py:14-27]()

---

## Supported Formats

Vivisect supports a wide range of industry-standard and raw binary formats. Each parser is responsible for setting the `Architecture`, `Platform`, and `Format` metadata in the workspace.

### Windows Portable Executable (PE)
The PE parser handles Windows binaries (EXE, DLL, SYS). It processes the DOS and NT headers to map sections and identifies imports/exports. It also handles Windows-specific features like SafeSEH and Delay Imports [vivisect/parsers/pe.py:85-185]().
*   **For details, see [PE Parser (Windows Portable Executable)](#3.3.1)**

### Executable and Linkable Format (ELF)
The ELF parser supports Linux and BSD binaries across multiple architectures (x86, ARM, MSP430). It processes Program Headers (`PT_LOAD`) to map memory and handles dynamic linking structures [vivisect/parsers/elf.py:78-127]().
*   **For details, see [ELF Parser (Linux/POSIX Executables)](#3.3.2)**

### Mach-O (macOS/iOS)
The Mach-O parser handles Apple's binary format, including "Fat" (Universal) binaries. It extracts architecture-specific slices from fat headers before mapping segments [vivisect/parsers/macho.py:50-83]().
*   **For details, see [Mach-O, Blob, IHex, and SREC Parsers](#3.3.3)**

### Raw and Firmware Formats
For non-structured data, Vivisect provides several "raw" parsers:
*   **Blob**: Loads raw bytes at a user-specified base address and architecture [vivisect/parsers/blob.py:17-43]().
*   **Intel HEX (IHex)**: Parses ASCII-encoded hexadecimal records commonly used in microcontrollers [vivisect/parsers/ihex.py:19-65]().
*   **Motorola S-Record (SREC)**: Similar to IHex, used for firmware images.
*   **For details, see [Mach-O, Blob, IHex, and SREC Parsers](#3.3.3)**

---

## Mapping Logic and Architecture Detection

Parsers translate format-specific machine identifiers into `envi` architecture strings. This mapping is critical for the subsequent analysis pipeline.

**Architecture Translation Mapping**
```mermaid
graph LR
    subgraph "PE Machine IDs"
        PE_386["0x014c"] -- "i386" --> ARCH
        PE_AMD64["0x8664"] -- "amd64" --> ARCH
    end
    subgraph "ELF Machine IDs"
        ELF_ARM["40"] -- "arm" --> ARCH
        ELF_X86["3"] -- "i386" --> ARCH
    end
    ARCH["envi Architecture Module"]
    ARCH --> DIS["Disassembler"]
    ARCH --> EMU["Emulator"]
```
Sources: [vivisect/parsers/pe.py:60-68](), [vivisect/parsers/elf.py:218-224]()

### Base Address and Sizing
Parsers implement `getMemBaseAndSize` to determine where a file "wants" to be loaded versus where it "can" be loaded.
*   **PE**: Uses `OptionalHeader.ImageBase` [vivisect/parsers/pe.py:123-125]().
*   **ELF**: Calculates base based on the lowest `p_vaddr` of `PT_LOAD` segments [vivisect/parsers/elf.py:48-74]().
*   **Mach-O**: Determines the lowest loadable segment address [vivisect/parsers/macho.py:181-201]().

### Standard Metadata
Every parser is expected to populate the following workspace metadata via `vw.setMeta()`:
*   `Architecture`: The `envi` architecture name (e.g., 'amd64').
*   `Format`: The parser name (e.g., 'pe', 'elf').
*   `Platform`: The target OS (e.g., 'windows', 'linux', 'darwin').
*   `DefaultCall`: The default calling convention (e.g., 'cdecl', 'msx64call') [vivisect/parsers/pe.py:117-119]().

Sources: [vivisect/parsers/pe.py:101-119](), [vivisect/parsers/elf.py:235-260](), [vivisect/parsers/blob.py:31-36]()

---

# Page: PE Parser (Windows Portable Executable)

# PE Parser (Windows Portable Executable)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PE/__init__.py](PE/__init__.py)
- [PE/tests/test_repr.py](PE/tests/test_repr.py)
- [envi/archs/amd64/vmcslookup.py](envi/archs/amd64/vmcslookup.py)
- [vivisect/analysis/generic/strconst.py](vivisect/analysis/generic/strconst.py)
- [vivisect/analysis/pe.py](vivisect/analysis/pe.py)
- [vivisect/parsers/__init__.py](vivisect/parsers/__init__.py)
- [vivisect/parsers/blob.py](vivisect/parsers/blob.py)
- [vivisect/parsers/ihex.py](vivisect/parsers/ihex.py)
- [vivisect/parsers/macho.py](vivisect/parsers/macho.py)
- [vivisect/parsers/pe.py](vivisect/parsers/pe.py)
- [vivisect/storage/mpfile.py](vivisect/storage/mpfile.py)
- [vivisect/tests/testmalware.py](vivisect/tests/testmalware.py)
- [vivisect/tests/testpe.py](vivisect/tests/testpe.py)
- [vivisect/tests/utils.py](vivisect/tests/utils.py)
- [vstruct/defs/pe.py](vstruct/defs/pe.py)

</details>



The PE Parser subsystem in Vivisect provides comprehensive support for the Windows Portable Executable format. It is responsible for parsing DOS and NT headers, mapping sections into the workspace memory model, and extracting metadata such as import/export tables, relocations, and exception handling structures.

## Core Parsing Logic

The entry points for PE parsing are located in `vivisect/parsers/pe.py`. These functions initialize a `PE.PE` object and transition into the workspace loading phase.

*   `parseFile(vw, filename, baseaddr=None)`: Opens a file on disk and initializes the PE object [vivisect/parsers/pe.py:36-38]().
*   `parseBytes(vw, bytes, baseaddr=None)`: Parses PE data from a byte string using `io.BytesIO` [vivisect/parsers/pe.py:41-45]().
*   `parseMemory(vw, memobj, base)`: Used when a PE is already loaded in a memory object (e.g., during a debugger attach or memory forensics) [vivisect/parsers/pe.py:48-52]().

### Architecture and Platform Mapping
The parser maps PE Machine field values to Vivisect architecture names and default calling conventions:

| PE Machine Constant | Vivisect Arch | Default Calling Convention |
| --- | --- | --- |
| `IMAGE_FILE_MACHINE_I386` | `i386` | `cdecl` |
| `IMAGE_FILE_MACHINE_AMD64` | `amd64` | `msx64call` |
| `IMAGE_FILE_MACHINE_ARM` | `arm` | `armcall` |
| `IMAGE_FILE_MACHINE_ARMNT` | `thumb` | `armcall` |

Sources: [vivisect/parsers/pe.py:60-76](), [PE/__init__.py:62-80]()

## PE Loading Data Flow

The function `loadPeIntoWorkspace` performs the heavy lifting of transforming the raw PE structures into a Vivisect workspace.

### Workspace Initialization Flow
1.  **Base Address Determination**: Calculates the base address and size using `getMemBaseAndSize`. It attempts to honor the `ImageBase` in the `OptionalHeader` but will find a free block if a collision occurs [vivisect/parsers/pe.py:87-93]().
2.  **Metadata Assignment**: Sets `Architecture`, `Format` (pe), and `Platform` (windows or winkern for native drivers) [vivisect/parsers/pe.py:101-115]().
3.  **Hashing**: Generates MD5 and SHA256 hashes of the file bytes for file identification [vivisect/parsers/pe.py:137-139]().
4.  **Header Mapping**: Maps the PE headers (DOS, NT, and Section Headers) as the first page in the workspace [vivisect/parsers/pe.py:186-202]().

### Code Entity Space Mapping
The following diagram illustrates how the `loadPeIntoWorkspace` function interacts with the `PE` module and `VivWorkspace` entities.

```mermaid
graph TD
    subgraph "PE Module (PE/__init__.py)"
        PE_OBJ["class PE"]
        NT_HDR["IMAGE_NT_HEADERS"]
        SEC_HDR["IMAGE_SECTION_HEADER"]
    end

    subgraph "PE Parser (vivisect/parsers/pe.py)"
        LOAD_PE["loadPeIntoWorkspace()"]
        GET_MEM["getMemBaseAndSize()"]
    end

    subgraph "Workspace (vivisect/__init__.py)"
        VW["VivWorkspace"]
        VW_ADD_FILE["vw.addFile()"]
        VW_ADD_MAP["vw.addMemoryMap()"]
        VW_SET_META["vw.setMeta()"]
    end

    PE_OBJ --> LOAD_PE
    LOAD_PE --> GET_MEM
    LOAD_PE --> VW_SET_META
    LOAD_PE --> VW_ADD_FILE
    LOAD_PE --> VW_ADD_MAP
    NT_HDR --> LOAD_PE
    SEC_HDR --> LOAD_PE
```
Sources: [vivisect/parsers/pe.py:85-155](), [PE/__init__.py:1-100]()

## Section and Memory Mapping

Sections are parsed from the `IMAGE_SECTION_HEADER` array. Each section is mapped into the workspace using `vw.addMemoryMap`.

*   **Permissions**: Section characteristics (e.g., `IMAGE_SCN_MEM_READ`, `WRITE`, `EXECUTE`) are translated into Vivisect memory permissions [PE/__init__.py:121-155]().
*   **Alignment**: The parser respects `SectionAlignment` and `FileAlignment` defined in the `OptionalHeader` [vivisect/parsers/pe.py:203-204]().
*   **Overlapping Sections**: The loader handles cases where sections might overlap or have spoofed sizes [vivisect/parsers/pe.py:185-196]().

## Import and Export Tables

### Imports
Vivisect parses the Import Directory to identify external dependencies.
*   **IAT/INT**: The parser traverses the Import Address Table and Import Name Table to resolve function names and ordinals [vstruct/defs/pe.py:92-100]().
*   **Delay Imports**: Delay-loaded imports are stored in a specific `VaSet` named `DelayImports` [vivisect/parsers/pe.py:182-183]().

### Exports
The Export Directory is parsed to identify entry points and named functions provided by the binary.
*   **Forwarders**: The parser identifies forwarded exports (e.g., `NTDLL.RtlAllocateHeap` pointing to another DLL) [vstruct/defs/pe.py:41-54]().
*   **Ordinals**: Supports lookup for exports that do not have names via `PE.ordlookup` [PE/__init__.py:11]().

## Relocations and SafeSEH

### Base Relocations
Relocations are processed to identify memory locations that require adjustment if the binary is loaded at a non-preferred base address.
*   **Reloc Mapping**: PE relocation types like `IMAGE_REL_BASED_HIGHLOW` (4 bytes) and `IMAGE_REL_BASED_DIR64` (8 bytes) are mapped to Vivisect's `RTYPE_BASEOFF` [vivisect/parsers/pe.py:79-82]().
*   **Reloc Analysis**: The `vivisect/analysis/pe.py` module iterates through `.reloc` sections to create `LOC_NUMBER` locations and name them `reloc_chunk_<addr>` [vivisect/analysis/pe.py:12-45]().

### Exception Handling (SafeSEH)
For x86 binaries, Vivisect parses the `IMAGE_LOAD_CONFIG_DIRECTORY` to identify the SafeSEH handler table.
*   **SEHandlerTable**: Identifies the list of valid exception handlers, which is critical for distinguishing legitimate code from data [vstruct/defs/pe.py:120-143]().

## PE Carving
The parser includes a carving utility (`PE.carve`) used to find embedded PE files within other data blobs or buffers. This is frequently used in malware analysis to identify dropped or injected payloads.

*   **Implementation**: Scans for the `MZ` signature and validates the `e_lfanew` pointer to the `PE` signature [vivisect/parsers/__init__.py:58-59]().
*   **Workspace Integration**: Carved PEs are often marked as "Dead Data" in the parent workspace to prevent the disassembler from treating the embedded headers as instructions [vivisect/tests/testmalware.py:46-52]().

## Data Structures (vstruct)

The PE parser relies heavily on `vstruct` definitions located in `vstruct/defs/pe.py`.

| Class Name | PE Structure |
| --- | --- |
| `IMAGE_DOS_HEADER` | Standard MZ Header [vstruct/defs/pe.py:18-39]() |
| `IMAGE_NT_HEADERS` | PE Header (32-bit) [vstruct/defs/pe.py:144-150]() |
| `IMAGE_NT_HEADERS64` | PE Header (64-bit) [vstruct/defs/pe.py:151-157]() |
| `IMAGE_SECTION_HEADER` | Section metadata [vstruct/defs/pe.py:180-192]() |
| `IMAGE_IMPORT_DIRECTORY` | Import descriptor [vstruct/defs/pe.py:92-100]() |

### Structure Parsing Flow
The relationship between raw bytes and `vstruct` entities is managed through `vsParse`.

```mermaid
graph LR
    subgraph "Raw Input"
        BYTS["File Bytes / Memory"]
    end

    subgraph "vstruct Engine"
        VSPARSE["vsParse()"]
        VSTRUCT_BASE["class VStruct"]
    end

    subgraph "PE Definitions"
        DOS_H["IMAGE_DOS_HEADER"]
        NT_H["IMAGE_NT_HEADERS"]
        DATA_D["IMAGE_DATA_DIRECTORY"]
    end

    BYTS --> VSPARSE
    VSPARSE --> VSTRUCT_BASE
    VSTRUCT_BASE --> DOS_H
    VSTRUCT_BASE --> NT_H
    VSTRUCT_BASE --> DATA_D
```
Sources: [vstruct/defs/pe.py:6-160](), [vivisect/parsers/pe.py:186-196]()

## Analysis Modules
Beyond the initial parse, the `vivisect/analysis/pe.py` module provides extended analysis:
*   **Relocation Table Labeling**: Labels the structures within the relocation section [vivisect/analysis/pe.py:8-47]().
*   **String Constant Discovery**: The `strconst.py` module identifies string references in the PE sections and creates `LOC_STRING` or `LOC_UNI` locations [vivisect/analysis/generic/strconst.py:9-57]().

Sources:
- `vivisect/parsers/pe.py`
- `PE/__init__.py`
- `vstruct/defs/pe.py`
- `vivisect/analysis/pe.py`
- `vivisect/analysis/generic/strconst.py`
- `vivisect/tests/testpe.py`

---

# Page: ELF Parser (Linux/POSIX Executables)

# ELF Parser (Linux/POSIX Executables)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Elf/__init__.py](Elf/__init__.py)
- [Elf/elf_lookup.py](Elf/elf_lookup.py)
- [envi/exc.py](envi/exc.py)
- [vivisect/impemu/monitor.py](vivisect/impemu/monitor.py)
- [vivisect/parsers/elf.py](vivisect/parsers/elf.py)
- [vivisect/tests/linux_amd64_chown_data.py](vivisect/tests/linux_amd64_chown_data.py)
- [vivisect/tests/linux_amd64_libc_2_27_data.py](vivisect/tests/linux_amd64_libc_2_27_data.py)
- [vivisect/tests/linux_amd64_libstdc_data.py](vivisect/tests/linux_amd64_libstdc_data.py)
- [vivisect/tests/linux_amd64_ls_data.py](vivisect/tests/linux_amd64_ls_data.py)
- [vivisect/tests/linux_arm_sh_data.py](vivisect/tests/linux_arm_sh_data.py)
- [vivisect/tests/linux_i386_libc_2_13_data.py](vivisect/tests/linux_i386_libc_2_13_data.py)
- [vivisect/tests/linux_i386_libstdc_data.py](vivisect/tests/linux_i386_libstdc_data.py)
- [vivisect/tests/openbsd_amd64_ls_data.py](vivisect/tests/openbsd_amd64_ls_data.py)
- [vivisect/tests/qnx_arm_ksh_data.py](vivisect/tests/qnx_arm_ksh_data.py)
- [vivisect/tests/stabilitydata/redxor.stability.json](vivisect/tests/stabilitydata/redxor.stability.json)
- [vivisect/tests/stabilitydata/sudo.stability.json](vivisect/tests/stabilitydata/sudo.stability.json)
- [vivisect/tests/testelf.py](vivisect/tests/testelf.py)
- [vstruct/defs/constants/elf.py](vstruct/defs/constants/elf.py)
- [vstruct/defs/elf.py](vstruct/defs/elf.py)

</details>



The ELF (Executable and Linkable Format) parser in Vivisect provides comprehensive support for parsing, mapping, and analyzing Linux and POSIX-compliant binaries. It handles both 32-bit and 64-bit variants across multiple architectures (x86, ARM, MSP430) and manages the complex lifecycle of dynamic linking, relocation application, and memory layout.

## Core Architecture

The ELF parsing subsystem is split between the low-level structure definitions and the high-level workspace integration logic.

1.  **`Elf/__init__.py`**: Contains the primary `Elf` class which inherits from `vstruct` definitions to provide an object-oriented view of the binary [Elf/__init__.py:33-34]().
2.  **`vivisect/parsers/elf.py`**: The entry point for the Vivisect workspace. it orchestrates loading the `Elf` object, mapping memory, and populating the workspace with symbols and relocations [vivisect/parsers/elf.py:30-43]().
3.  **`vstruct/defs/elf.py`**: Defines the raw C-style structures for headers, sections, program headers, and symbols using the `vstruct` framework [vstruct/defs/elf.py:5-28]().

### Data Flow: File to Workspace

The following diagram illustrates the transformation of a raw ELF file into a structured `VivWorkspace`.

**ELF Loading Data Flow**
```mermaid
graph TD
    subgraph "File Input"
        A["Raw Bytes / FD"]
    end

    subgraph "Elf Object Space (Elf/__init__.py)"
        B["Elf Class Instance"]
        C["_parsePheaders()"]
        D["_parseSections()"]
        E["_parseDynLinkInfo()"]
    end

    subgraph "Workspace Space (vivisect/parsers/elf.py)"
        F["loadElfIntoWorkspace()"]
        G["getMemoryMapInfo()"]
        H["Relocation Application"]
        I["Symbol Table Population"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    C & D & E --> F
    F --> G
    G --> H
    H --> I
```
**Sources:** [Elf/__init__.py:33-170](), [vivisect/parsers/elf.py:30-43]()

## Header and Program Mapping

The parser determines the bit-width (32/64) and endianness by inspecting the `e_ident` and `e_class` fields of the initial header [Elf/__init__.py:44-74]().

### Memory Mapping Logic
Vivisect primarily uses **Program Headers** (`PT_LOAD`) to determine how the binary is mapped into virtual memory. If program headers are absent (common in Linux Kernel modules), the parser falls back to merging and mapping **Sections** [vivisect/parsers/elf.py:88-127]().

*   **PT_LOAD Mapping**: Each segment with `PT_LOAD` is read from the file offset and padded with null bytes if `p_memsz` exceeds `p_filesz` [vivisect/parsers/elf.py:89-97]().
*   **Base Address Calculation**: The parser calculates the base address by finding the lowest virtual address among segments, aligned to the page size (`0x1000`) [vivisect/parsers/elf.py:54-65]().

**Sources:** [vivisect/parsers/elf.py:48-74](), [vivisect/parsers/elf.py:78-127](), [Elf/__init__.py:198-213]()

## Dynamic Linking and Relocations

The ELF parser performs deep inspection of the `PT_DYNAMIC` segment to resolve external dependencies and prepare the workspace for analysis.

### Dynamic Table (`PT_DYNAMIC`)
The parser iterates through `ElfDynamic` structures to identify key metadata:
*   **DT_NEEDED**: Shared library dependencies.
*   **DT_STRTAB / DT_SYMTAB**: Location of the dynamic string and symbol tables.
*   **DT_REL / DT_RELA**: Relocation tables and their respective sizes [Elf/__init__.py:831-870]().

### Relocation Application
Vivisect applies relocations to the workspace memory to ensure that pointers and Global Offset Table (GOT) entries are correctly resolved.

| Structure | Architecture | Type Handling |
|---|---|---|
| `Elf32Reloc` | i386/ARM | Uses `r_offset` and `r_info` [vstruct/defs/elf.py:115-121]() |
| `Elf64Reloca` | amd64 | Includes an explicit `r_addend` [vstruct/defs/elf.py:255-261]() |

The parser maps relocation types (e.g., `R_386_GLOB_DAT`, `R_X86_64_JUMP_SLOT`) to architecture-specific logic to perform the final memory writes [Elf/__init__.py:191-196]().

**Sources:** [Elf/__init__.py:831-930](), [vstruct/defs/elf.py:115-149](), [vivisect/parsers/elf.py:171-182]()

## Symbol and String Tables

Symbols are extracted from both the `.dynsym` (dynamic) and `.symtab` (static) sections. 

### Symbol Resolution Logic
1.  **Symbol Objects**: Symbols are represented by `Elf32Symbol` or `Elf64Symbol` classes, which capture `st_value`, `st_size`, and `st_info` (binding/type) [vstruct/defs/elf.py:177-187]().
2.  **String Resolution**: Symbol names are resolved by indexing into the associated string table (`.strtab` or `.dynstr`) [Elf/__init__.py:604-620]().
3.  **Workspace Integration**: Symbols are added to the Vivisect workspace as names, and if they represent functions (indicated by `STT_FUNC`), they are marked as entry points for the analysis engine [Elf/__init__.py:159-163]().

**Entity Mapping: Symbols and Relocations**
```mermaid
classDiagram
    class Elf {
        +list sections
        +list symbols
        +list relocs
        +_parseDynSyms()
        +_parseDynRelocs()
    }
    class Elf32Symbol {
        +uint32 st_name
        +uint32 st_value
        +uint8 st_info
    }
    class Elf32Reloc {
        +uint32 r_offset
        +uint32 r_info
    }
    Elf "1" *-- "many" Elf32Symbol : contains
    Elf "1" *-- "many" Elf32Reloc : contains
```
**Sources:** [Elf/__init__.py:94-104](), [vstruct/defs/elf.py:150-202](), [vivisect/parsers/elf.py:147-154]()

## Architecture Support

The ELF parser detects the target architecture via the `e_machine` field and maps it to Vivisect-specific architecture strings and calling conventions.

| EM_MACHINE | Vivisect Arch | Default Calling Convention |
|---|---|---|
| `EM_386` | `i386` | `cdecl` |
| `EM_X86_64` | `amd64` | `sysvamd64call` |
| `EM_ARM` | `arm` | `armcall` |
| `EM_AARCH64` | `a64` | `a64call` |
| `EM_MSP430` | `msp430` | N/A |

**Sources:** [vivisect/parsers/elf.py:218-233](), [Elf/__init__.py:83-89]()

## Binary Security Features Detection

The parser identifies several security-related configurations during the loading process:
*   **NX (No-Execute)**: Detected by checking for the `PF_X` flag in the `PT_GNU_STACK` program header.
*   **PIE (Position Independent Executable)**: Identified when the `e_type` is `ET_DYN` but the file is an executable rather than a shared library.
*   **RelRo (Read-Only Relocations)**: Identified by the presence of the `PT_GNU_RELRO` program header, indicating memory regions that should be made read-only after relocations are applied.

**Sources:** [Elf/__init__.py:198-213](), [vivisect/parsers/elf.py:88-100]()

---

# Page: Mach-O, Blob, IHex, and SREC Parsers

# Mach-O, Blob, IHex, and SREC Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/parsers/blob.py](vivisect/parsers/blob.py)
- [vivisect/parsers/ihex.py](vivisect/parsers/ihex.py)
- [vivisect/parsers/macho.py](vivisect/parsers/macho.py)
- [vivisect/parsers/pe.py](vivisect/parsers/pe.py)
- [vivisect/parsers/srec.py](vivisect/parsers/srec.py)
- [vivisect/tests/helpers.py](vivisect/tests/helpers.py)
- [vivisect/tests/testmacho.py](vivisect/tests/testmacho.py)
- [vivisect/tests/testsrec.py](vivisect/tests/testsrec.py)
- [vstruct/defs/ihex.py](vstruct/defs/ihex.py)
- [vstruct/defs/macho/__init__.py](vstruct/defs/macho/__init__.py)
- [vstruct/defs/macho/const.py](vstruct/defs/macho/const.py)
- [vstruct/defs/macho/fat.py](vstruct/defs/macho/fat.py)
- [vstruct/defs/macho/loader.py](vstruct/defs/macho/loader.py)
- [vstruct/defs/macho/signing.py](vstruct/defs/macho/signing.py)
- [vstruct/defs/srec.py](vstruct/defs/srec.py)
- [vstruct/qt/__init__.py](vstruct/qt/__init__.py)

</details>



This page covers the specialized parsers within Vivisect for handling Apple Mach-O binaries (including Fat/Universal binaries), raw firmware "blobs", Intel HEX (IHex), and Motorola S-Record (SRec) formats. These parsers translate raw file structures into the unified Vivisect workspace model, mapping memory segments, identifying entry points, and configuring architecture-specific metadata.

## Mach-O Parser

The Mach-O parser handles Apple's executable format, supporting both single-architecture files and "Fat" (Universal) binaries. It utilizes `vstruct` definitions to navigate the complex load command structure.

### Fat Binary Handling
If a file contains the "Fat" magic bytes (`0xcafebabe` or `0xbebafeca`), the parser invokes `checkFatMagicAndTrunc` [vivisect/parsers/macho.py:50-83](). This function inspects the `fat_header` [vstruct/defs/macho/fat.py:6-11]() and iterates through available architectures. Users must specify the target architecture via the configuration `vw.config.viv.parsers.macho.fatarch` [vivisect/parsers/macho.py:52-79]().

### Load Commands and Segment Mapping
The core loading logic in `_loadMacho` [vivisect/parsers/macho.py:85-179]() performs the following:
1.  **Architecture Identification**: Maps Mach-O `cputype` to Vivisect architecture names using `mach_cpu_names` [vivisect/parsers/macho.py:123-130]().
2.  **Segment Mapping**: Calls `macho.getSegments()` [vstruct/defs/macho/__init__.py:84-106]() to extract segments defined by `LC_SEGMENT` or `LC_SEGMENT_64` load commands. It ignores `__PAGEZERO` and pads segments to their virtual size (`vmsize`) [vstruct/defs/macho/__init__.py:93-100]().
3.  **Structure Tagging**: Uses `getStructureInfo()` [vstruct/defs/macho/__init__.py:108-138]() to automatically apply `vstruct` types to the Mach-O headers and load commands in the workspace memory map [vivisect/parsers/macho.py:157-168]().
4.  **Entry Points**: Identifies entry points via `LC_MAIN` or `LC_UNIXTHREAD` commands [vstruct/defs/macho/__init__.py:50-71]().

### Mach-O Parser Data Flow

| Component | Entity | Role |
| --- | --- | --- |
| **Parser Entry** | `parseFile` | Entry point for file-based Mach-O loading [vivisect/parsers/macho.py:14-17](). |
| **Structure Def** | `mach_o` | The `vstruct` container for headers and load commands [vstruct/defs/macho/__init__.py:17-28](). |
| **Header Def** | `mach_header` | Defines the Mach-O magic, CPU type, and command count [vstruct/defs/macho/loader.py:11-26](). |
| **Command Def** | `segment_command` | Defines how a segment is mapped from file offset to `vmaddr` [vstruct/defs/macho/loader.py:51-81](). |

**Sources:** [vivisect/parsers/macho.py:1-180](), [vstruct/defs/macho/__init__.py:1-163](), [vstruct/defs/macho/loader.py:1-151](), [vstruct/defs/macho/fat.py:1-30]().

## Blob Parser

The Blob parser is used for raw binary files (e.g., flash dumps, shellcode) that lack a formal header. Because there is no metadata in the file, it relies entirely on workspace configuration.

### Implementation Details
The `parseFile` and `parseFd` functions [vivisect/parsers/blob.py:17-70]() retrieve parameters from the Vivisect configuration:
*   **Architecture**: `vw.config.viv.parsers.blob.arch` [vivisect/parsers/blob.py:19]().
*   **Endianness**: `vw.config.viv.parsers.blob.bigend` [vivisect/parsers/blob.py:20]().
*   **Base Address**: `vw.config.viv.parsers.blob.baseaddr` [vivisect/parsers/blob.py:22]().

The parser simply adds the entire file as a single memory map with Read/Write/Execute (7) permissions [vivisect/parsers/blob.py:40]().

**Sources:** [vivisect/parsers/blob.py:1-87]().

## Intel HEX (IHex) Parser

The IHex parser handles the Intel HEX ASCII format, commonly used for programming microcontrollers.

### Data Logic
1.  **Record Parsing**: `IHexFile.vsParse` splits the input into lines and creates `IHexChunk` objects [vstruct/defs/ihex.py:45-68]().
2.  **Memory Reconstruction**: `getMemoryMaps` [vstruct/defs/ihex.py:102-151]() processes different record types:
    *   `IHEX_REC_DATA` (0): Adds data to the current base address [vstruct/defs/ihex.py:117-120]().
    *   `IHEX_REC_EXSEG` (2) / `IHEX_REC_EXLINADDR` (4): Updates the `baseaddr` for subsequent data records [vstruct/defs/ihex.py:122-128]().
3.  **Entry Points**: `getEntryPoints` [vstruct/defs/ihex.py:82-100]() extracts start addresses from `IHEX_REC_STARTLINADDR` (5) or `IHEX_REC_STARTSEG` (3) records.

**Sources:** [vivisect/parsers/ihex.py:1-94](), [vstruct/defs/ihex.py:1-152]().

## Motorola S-Record (SRec) Parser

Similar to IHex, the SRec parser handles Motorola's ASCII format for firmware.

### Implementation Details
*   **Architecture Requirement**: Like IHex, SRec requires the architecture to be specified via `-O viv.parsers.srec.arch="<arch>"` [vivisect/parsers/srec.py:21-23]().
*   **Record Types**:
    *   `S1`, `S2`, `S3`: Data records with 16-bit, 24-bit, or 32-bit addresses [vstruct/defs/srec.py:53-60]().
    *   `S7`, `S8`, `S9`: Termination records containing the entry point [vstruct/defs/srec.py:111-123]().
*   **Comment Handling**: Lines not starting with "S" are treated as `SRecComment` objects [vstruct/defs/srec.py:84-88]().

**Sources:** [vivisect/parsers/srec.py:1-92](), [vstruct/defs/srec.py:1-172]().

## Parser Architecture and Entity Mapping

The following diagrams illustrate how the parser modules interact with the `vstruct` definitions and the `VivWorkspace`.

### Logic to Entity Mapping: Mach-O Loading
This diagram shows how `vivisect.parsers.macho` utilizes `vstruct.defs.macho` to populate the workspace.

Title: Mach-O Loading Process
```mermaid
graph TD
    subgraph "vivisect.parsers.macho"
        A["_loadMacho()"] --> B["getMemBaseAndSize()"]
        A --> C["macho.getSegments()"]
        A --> D["macho.getStructureInfo()"]
    end

    subgraph "vstruct.defs.macho"
        C --> E["mach_o.getSegments()"]
        E --> F["LC_SEGMENT / LC_SEGMENT_64"]
        D --> G["mach_o.getStructureInfo()"]
    end

    subgraph "VivWorkspace"
        H["vw.addMemoryMap()"]
        I["vw.addSegment()"]
        J["vw.makeStructure()"]
    end

    F --> H
    F --> I
    G --> J
```
**Sources:** [vivisect/parsers/macho.py:85-179](), [vstruct/defs/macho/__init__.py:84-138]().

### Logic to Entity Mapping: ASCII Parsers (IHex/SRec)
This diagram illustrates the common flow for ASCII-based firmware parsers.

Title: ASCII Firmware Parser Flow
```mermaid
graph TD
    subgraph "vivisect.parsers.ihex / srec"
        P["parseFile()"] --> Q["v_ihex.IHexFile() / v_srec.SRecFile()"]
        P --> R["getMemoryMaps()"]
        P --> S["getEntryPoints()"]
    end

    subgraph "vstruct.defs.ihex / srec"
        Q --> T["vsParse()"]
        T --> U["Chunk Parsing (pcb_bytecount)"]
        R --> V["Contiguous Map Reconstruction"]
    end

    subgraph "VivWorkspace"
        W["vw.addMemoryMap()"]
        X["vw.addEntryPoint()"]
    end

    V --> W
    S --> X
```
**Sources:** [vivisect/parsers/ihex.py:19-66](), [vstruct/defs/ihex.py:102-151](), [vstruct/defs/srec.py:125-170]().

## Summary Table of Parser Metadata

| Format | Meta: Format | Meta: Platform | Default Base Address Source |
| --- | --- | --- | --- |
| **Mach-O** | `macho` [vivisect/parsers/macho.py:132]() | `Darwin` [vivisect/parsers/macho.py:131]() | `LC_SEGMENT` vmaddr [vstruct/defs/macho/__init__.py:105]() |
| **Blob** | `blob` [vivisect/parsers/blob.py:33]() | `unknown` [vivisect/parsers/blob.py:32]() | Config: `viv.parsers.blob.baseaddr` [vivisect/parsers/blob.py:22]() |
| **IHex** | `ihex` [vivisect/parsers/ihex.py:29]() | `Unknown` [vivisect/parsers/ihex.py:28]() | Record Address + Base [vstruct/defs/ihex.py:118]() |
| **SRec** | `srec` [vivisect/parsers/srec.py:29]() | `Unknown` [vivisect/parsers/srec.py:28]() | Record Address [vstruct/defs/srec.py:140]() |

**Sources:** [vivisect/parsers/macho.py:1-180](), [vivisect/parsers/blob.py:1-87](), [vivisect/parsers/ihex.py:1-94](), [vivisect/parsers/srec.py:1-92]().

---

# Page: Analysis Modules Pipeline

# Analysis Modules Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/analysis/__init__.py](vivisect/analysis/__init__.py)
- [vivisect/analysis/amd64/golang.py](vivisect/analysis/amd64/golang.py)
- [vivisect/analysis/arm/__init__.py](vivisect/analysis/arm/__init__.py)
- [vivisect/analysis/arm/renaming.py](vivisect/analysis/arm/renaming.py)
- [vivisect/analysis/arm/thunk_reg.py](vivisect/analysis/arm/thunk_reg.py)
- [vivisect/analysis/elf/__init__.py](vivisect/analysis/elf/__init__.py)
- [vivisect/analysis/elf/elfplt.py](vivisect/analysis/elf/elfplt.py)
- [vivisect/analysis/elf/libc_start_main.py](vivisect/analysis/elf/libc_start_main.py)
- [vivisect/analysis/generic/funcentries.py](vivisect/analysis/generic/funcentries.py)
- [vivisect/analysis/generic/pointers.py](vivisect/analysis/generic/pointers.py)
- [vivisect/analysis/i386/golang.py](vivisect/analysis/i386/golang.py)
- [vivisect/analysis/i386/instrhook.py](vivisect/analysis/i386/instrhook.py)
- [vivisect/impemu/lookup.py](vivisect/impemu/lookup.py)
- [vivisect/tests/testgolang.py](vivisect/tests/testgolang.py)

</details>



The **Analysis Modules Pipeline** is the sequencing engine responsible for transforming a raw binary into a structured workspace. After a [Binary Format Parsers](#3.3) maps a file into memory, the pipeline coordinates various specialized modules to identify code, functions, cross-references, and high-level semantics.

The pipeline distinguishes between **Global Analysis Modules** (`amods`), which run once over the entire workspace, and **Function Analysis Modules** (`fmods`), which are triggered specifically for each discovered function.

## Pipeline Registration and Sequencing

The entry point for the pipeline is `addAnalysisModules(vw)`, which registers modules based on the binary's `Format` and `Architecture` metadata [vivisect/analysis/__init__.py:13-19]().

### Module Types
| Type | Registration Method | Purpose |
| --- | --- | --- |
| **Global Module (amod)** | `vw.addAnalysisModule()` | Performs workspace-wide scans (e.g., searching for pointers in undefined data, processing relocations). |
| **Function Module (fmod)** | `vw.addFuncAnalysisModule()` | Analyzes a specific function's control flow, calling convention, or local variables. |

### Execution Flow
The pipeline generally follows this order to ensure dependencies are met:
1.  **Format-Specific Pre-analysis**: Identifying PLT/GOT structures (ELF) or Exports/Imports (PE).
2.  **Entry Point Discovery**: Registering initial `VWE_ADD_FUNCTION` events.
3.  **Recursive Disassembly**: The [Code Flow Analysis and Function Discovery](#3.2) engine processes the queue.
4.  **Heuristic Discovery**: Modules like `emucode` or `funcentries` attempt to find "orphaned" code.
5.  **Refinement**: Applying calling conventions, naming pointers, and resolving switch cases.

### Analysis Pipeline Overview
This diagram illustrates how the `VivWorkspace` orchestrates different modules based on the detected binary format.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Binary Loading"]
        B["Global Scanning"]
        C["Function Refinement"]
    end

    subgraph "Code Entity Space"
        VW["VivWorkspace"]
        ADD["addAnalysisModules()"]
        PE["vivisect.analysis.pe"]
        ELF["vivisect.analysis.elf"]
        PTR["generic.pointers"]
        EMU["generic.emucode"]
        THUNK["generic.thunks"]
        
        VW --> ADD
        ADD -- "Format: pe" --> PE
        ADD -- "Format: elf" --> ELF
        
        PE --> PTR
        ELF --> PTR
        PTR --> EMU
        EMU --> THUNK
    end

    A --- VW
    B --- PTR
    C --- THUNK
```
Sources: [vivisect/analysis/__init__.py:13-155](), [vivisect/analysis/generic/pointers.py:16-35]()

---

## Core Analysis Subsystems

### ELF Analysis: PLT/GOT and Entry Points
For ELF binaries, the pipeline prioritizes resolving the Procedure Linkage Table (PLT) and Global Offset Table (GOT). This allows the workspace to treat external library calls as named imports rather than anonymous branches.
*   **PLT Resolution**: Identifies thunks and lazy-loader trampolines [vivisect/analysis/elf/elfplt.py:16-28]().
*   **Main Discovery**: Uses emulation to track arguments to `__libc_start_main` to find the actual `main()` function [vivisect/analysis/elf/libc_start_main.py:27-43]().

For details, see [ELF Analysis: PLT/GOT Resolution and Entry Points](#3.4.1).

### Generic Analysis: Discovery and Thunks
Generic modules are architecture-agnostic or apply to multiple formats. They focus on filling "holes" in the analysis.
*   **Pointer Following**: Scans relocations and `VaSets` to discover new code and name pointers based on their targets [vivisect/analysis/generic/pointers.py:23-44]().
*   **Heuristic Code**: `emucode` uses linear sweeps and validation to find code not reached by recursive disassembly.
*   **Thunk Detection**: Identifies functions that simply wrap other calls (e.g., `jmp [ptr]`) [vivisect/analysis/generic/thunks.py]().

For details, see [Generic Analysis: Switch Cases, Thunks, and Code Discovery](#3.4.2).

### Windows / MSVC Analysis
Specialized modules handle Microsoft-specific binary features.
*   **VFTables**: Identifies Virtual Function Tables by looking for arrays of function pointers [vivisect/analysis/ms/vftables.py]().
*   **SEH**: Detects Structured Exception Handling scopes and try/except blocks [vivisect/analysis/ms/msvc.py]().
*   **Vamp Signatures**: Uses the Vamp system to apply signatures for known MSVC library functions [vivisect/analysis/ms/msvcfunc.py]().

For details, see [Windows / MSVC Analysis Modules](#3.4.3).

---

## Emulation-Aided Analysis
Many modules use `WorkspaceEmulator` to perform lightweight execution to resolve targets that are not statically apparent.

```mermaid
graph LR
    subgraph "Code Entity Space"
        VW["VivWorkspace"]
        EMU["WorkspaceEmulator"]
        MON["AnalysisMonitor"]
        LCSM["libc_start_main.py"]
        TR["thunk_reg.py"]

        VW -->|getEmulator| EMU
        LCSM -->|setEmulationMonitor| MON
        TR -->|setEmulationMonitor| MON
        EMU -->|fireNotifiers| MON
    end

    subgraph "Natural Language Space"
        Goal1["Find main() via Arg0"]
        Goal2["Track PIE Register"]
    end

    LCSM --- Goal1
    TR --- Goal2
```
Sources: [vivisect/analysis/elf/libc_start_main.py:33-39](), [vivisect/analysis/arm/thunk_reg.py:106-111](), [vivisect/analysis/i386/instrhook.py:52-56]()

### Key Emulation Modules
*   **thunk_reg**: Identifies functions that set up a Position Independent Code (PIC) register (e.g., `pop ebx` on x86 or loading the GOT address on ARM) [vivisect/analysis/arm/thunk_reg.py:36-46]().
*   **instrhook**: Monitors specific instructions (like `stosd`) to see if they operate on valid memory, subsequently marking those addresses as pointers [vivisect/analysis/i386/instrhook.py:28-40]().
*   **Go Language**: Specialized modules for Go binaries that track the complex initialization sequence to find the user's `main.main` [vivisect/analysis/i386/golang.py:26-42](), [vivisect/analysis/amd64/golang.py:29-45]().

Sources: [vivisect/analysis/__init__.py](), [vivisect/analysis/generic/pointers.py](), [vivisect/analysis/elf/elfplt.py](), [vivisect/analysis/elf/libc_start_main.py](), [vivisect/analysis/arm/thunk_reg.py](), [vivisect/analysis/i386/instrhook.py](), [vivisect/analysis/i386/golang.py](), [vivisect/analysis/amd64/golang.py]().

---

# Page: ELF Analysis: PLT/GOT Resolution and Entry Points

# ELF Analysis: PLT/GOT Resolution and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/analysis/__init__.py](vivisect/analysis/__init__.py)
- [vivisect/analysis/elf/elfplt.py](vivisect/analysis/elf/elfplt.py)
- [vivisect/analysis/elf/libc_start_main.py](vivisect/analysis/elf/libc_start_main.py)
- [vivisect/analysis/generic/pointers.py](vivisect/analysis/generic/pointers.py)
- [vivisect/analysis/i386/instrhook.py](vivisect/analysis/i386/instrhook.py)
- [vivisect/impemu/lookup.py](vivisect/impemu/lookup.py)

</details>



The ELF analysis pipeline in Vivisect is designed to handle the complexities of dynamic linking, lazy loading, and entry point discovery. This process primarily involves identifying Procedure Linkage Table (PLT) entries, resolving their corresponding Global Offset Table (GOT) slots, and discovering the `main()` function through emulation of the C runtime initialization.

## PLT and GOT Resolution

The `vivisect.analysis.elf.elfplt` module is the primary engine for analyzing PLT sections. It aims to be architecture-agnostic by identifying patterns of unconditional branches and lazy-loading trampolines [vivisect/analysis/elf/elfplt.py:5-28]().

### Analysis Workflow
1.  **Section Identification**: The module searches for sections named `.plt`, `.plt.got`, or `.rela.plt`. It also checks the `ELF_DYNAMICS` metadata for `DT_JMPREL` and `DT_PLTRELSZ` to find PLT regions not explicitly defined in section headers [vivisect/analysis/elf/elfplt.py:150-181]().
2.  **GOT Discovery**: It locates the GOT by checking `DT_PLTGOT` in the dynamic section or searching for sections named `.got.plt` or `.got` [vivisect/analysis/elf/elfplt.py:73-115]().
3.  **Heuristic Sizing**: Because PLT entry sizes vary by architecture and compiler, the analyzer identifies unconditional branches and calculates the most common distance between them to determine the `plt_distance` [vivisect/analysis/elf/elfplt.py:40-45]().
4.  **Thunk Creation**: Once entries are identified, Vivisect marks them as functions and attempts to resolve the external symbol they point to via the GOT.

### Data Flow: PLT to GOT Mapping

The following diagram illustrates how `elfplt.py` bridges the gap between raw PLT code and the external symbols defined in the GOT.

**PLT/GOT Resolution Logic**
```mermaid
graph TD
    subgraph "vivisect.analysis.elf.elfplt"
        A["analyze()"] --> B["getPLTs()"]
        A --> C["getGOTByFilename()"]
        B --> D["analyzePLT()"]
        C --> D
        D --> E["Identify Unconditional Branches"]
        E --> F["Distinguish Real PLT vs Trampoline"]
        F --> G["Calculate plt_distance"]
        G --> H["makeFunction() for each PLT entry"]
    end
    
    subgraph "Workspace Entities"
        H --> I["LOC_FUNCTION"]
        I --> J["REF_PTR to GOT"]
        J --> K["External Symbol Name"]
    end
```
Sources: [vivisect/analysis/elf/elfplt.py:60-71](), [vivisect/analysis/elf/elfplt.py:184-200](), [vivisect/analysis/elf/elfplt.py:150-156]()

## Main Discovery via libc_start_main

In many ELF executables, the actual `main()` function is not the entry point defined in the ELF header. Instead, the entry point executes initialization code that eventually calls `__libc_start_main`, passing the address of `main()` as the first argument.

The `vivisect.analysis.elf.libc_start_main` module automates the discovery of `main()` using the `WorkspaceEmulator` [vivisect/analysis/elf/libc_start_main.py:27-40]().

### Implementation Details
*   **Search**: The module finds all cross-references to `__libc_start_main` (or its PLT thunk) [vivisect/analysis/elf/libc_start_main.py:11-24]().
*   **Emulation**: It uses an `AnalysisMonitor` to hook the execution of the function calling `__libc_start_main`.
*   **Argument Extraction**: When the call instruction is reached, the monitor stops emulation [vivisect/analysis/elf/libc_start_main.py:86-100](). The analyzer then uses the architecture's calling convention to extract the first argument (the `main` function pointer) [vivisect/analysis/elf/libc_start_main.py:51-54]().
*   **Finalization**: The discovered address is marked as a function, added as an entry point, and named `main` [vivisect/analysis/elf/libc_start_main.py:56-60]().

**Main Discovery Emulation Flow**
```mermaid
graph LR
    subgraph "Code Space"
        Entry["ELF Entry Point"] -- "Calls" --> Init["_start / init"]
        Init -- "Calls" --> LCSM["__libc_start_main(main, ...)"]
    end

    subgraph "vivisect.analysis.elf.libc_start_main"
        Monitor["AnalysisMonitor.prehook"] -- "Detects CALL" --> Stop["emu.stopEmu()"]
        Stop --> GetArgs["cconv.getPreCallArgs(emu, 1)"]
        GetArgs --> MarkMain["vw.makeFunction(mainva)"]
    end

    LCSM -. "Monitored by" .-> Monitor
```
Sources: [vivisect/analysis/elf/libc_start_main.py:27-60](), [vivisect/analysis/elf/libc_start_main.py:78-100]()

## Pointer Discovery and Naming Propagation

After initial PLT and entry point analysis, the `vivisect.analysis.generic.pointers` module runs to identify undiscovered pointers and propagate names through pointer chains [vivisect/analysis/generic/pointers.py:1-6]().

### Pointer Analysis Phases
1.  **Relocation Pointers**: Iterates through `vw.reloc_by_va` and analyzes targets of base-pointer relocations [vivisect/analysis/generic/pointers.py:23-33]().
2.  **File-Specific Pointers**: Processes the `PointersFromFile` VaSet, which contains pointers identified during the initial ELF parsing phase [vivisect/analysis/generic/pointers.py:36-43]().
3.  **Naming Propagation**: This is a critical step for readability. If a pointer points to a named location (like an imported function), the analyzer creates a name for the pointer itself using the `ptr_` prefix and the target name [vivisect/analysis/generic/pointers.py:89-110]().

| Function | Role | Source |
| :--- | :--- | :--- |
| `vw.analyzePointer(va)` | Analyzes the target of a pointer, potentially triggering further disassembly. | [vivisect/analysis/generic/pointers.py:30]() |
| `vw.makePointer(va)` | Creates a `LOC_POINTER` at the given address and follows it if valid. | [vivisect/analysis/generic/pointers.py:42]() |
| `pgraph.addEdgeByNids` | Builds a graph of pointer relationships to facilitate name propagation. | [vivisect/analysis/generic/pointers.py:87]() |

Sources: [vivisect/analysis/generic/pointers.py:16-113]()

## Analysis Sequencing

The order of these modules is strictly defined in `vivisect/analysis/__init__.py`. For the ELF format, the sequence ensures that PLT entries are resolved before generic entry point analysis or pointer discovery occurs:

1.  `vivisect.analysis.elf.elfplt`: Identify PLT thunks.
2.  `vivisect.analysis.generic.entrypoints`: Identify standard entry points.
3.  `vivisect.analysis.elf.libc_start_main`: Discover `main()` via emulation.
4.  `vivisect.analysis.generic.pointers`: Propagate names and discover data pointers.

Sources: [vivisect/analysis/__init__.py:93-118](), [vivisect/analysis/__init__.py:148-153]()

---

# Page: Generic Analysis: Switch Cases, Thunks, and Code Discovery

# Generic Analysis: Switch Cases, Thunks, and Code Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/analysis/__init__.py](vivisect/analysis/__init__.py)
- [vivisect/analysis/amd64/emulation.py](vivisect/analysis/amd64/emulation.py)
- [vivisect/analysis/arm/__init__.py](vivisect/analysis/arm/__init__.py)
- [vivisect/analysis/arm/renaming.py](vivisect/analysis/arm/renaming.py)
- [vivisect/analysis/arm/thunk_reg.py](vivisect/analysis/arm/thunk_reg.py)
- [vivisect/analysis/elf/elfplt.py](vivisect/analysis/elf/elfplt.py)
- [vivisect/analysis/elf/libc_start_main.py](vivisect/analysis/elf/libc_start_main.py)
- [vivisect/analysis/generic/emucode.py](vivisect/analysis/generic/emucode.py)
- [vivisect/analysis/generic/pointers.py](vivisect/analysis/generic/pointers.py)
- [vivisect/analysis/generic/symswitchcase.py](vivisect/analysis/generic/symswitchcase.py)
- [vivisect/analysis/i386/calling.py](vivisect/analysis/i386/calling.py)
- [vivisect/analysis/i386/instrhook.py](vivisect/analysis/i386/instrhook.py)
- [vivisect/extensions/example_gui_extension.py](vivisect/extensions/example_gui_extension.py)
- [vivisect/impapi/posix/i386.py](vivisect/impapi/posix/i386.py)
- [vivisect/impemu/emulator.py](vivisect/impemu/emulator.py)
- [vivisect/impemu/lookup.py](vivisect/impemu/lookup.py)
- [vivisect/impemu/platarch/arm.py](vivisect/impemu/platarch/arm.py)
- [vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py](vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py)
- [vqt/common.py](vqt/common.py)

</details>



This section covers the generic analysis modules in Vivisect that handle complex control flow recovery, heuristic code discovery, and the identification of helper functions known as thunks. These modules are often architecture-agnostic or provide a framework that architecture-specific modules extend to handle platform-specific idioms.

## Switch Case Recovery

Vivisect employs two primary methods for recovering switch cases (jump tables). While basic code flow can identify jump tables, these modules perform deeper analysis to recover the table targets and the underlying logic.

### Symbolic Switch Case Analysis (`symswitchcase.py`)
This module uses the **Symboliks** engine to analyze the state of the emulator when a dynamic branch (like `jmp eax` or `mov pc, r0`) is encountered. By walking back the symbolic effects, it can often determine the bounds and base address of a jump table.

### Jump Table Recovery Logic
The analysis typically follows this flow:
1.  **Emulation**: A `WorkspaceEmulator` runs the function to reach the dynamic branch [vivisect/impemu/emulator.py:32-123]().
2.  **State Capture**: An `AnalysisMonitor` (or `EmulationMonitor`) hooks the execution to capture the register/memory state at the branch point [vivisect/impemu/monitor.py:1-10]().
3.  **Table Identification**: The module looks for memory reads that scale with an index (e.g., `base + (index * 4)`) to identify the jump table in memory.

**Sources:** [vivisect/analysis/generic/symswitchcase.py](), [vivisect/analysis/i386/calling.py:13-16]().

---

## Thunk Detection and Position Independent Code (PIC)

Thunks are small functions that perform a simple task, such as jumping to an import or retrieving the current Instruction Pointer (IP) for position-independent calculations.

### Register Thunks (`thunk_reg.py`)
In many ELF binaries (especially on x86 and ARM), a "thunk" function is used to load the Global Offset Table (GOT) address into a specific register.
*   **ARM Implementation**: The `vivisect.analysis.arm.thunk_reg` module identifies functions that load the `.got` address into a register [vivisect/analysis/arm/thunk_reg.py:35-46]().
*   **Logic**: It emulates the first few instructions (up to `MAX_INIT_OPCODES = 30`) of every function [vivisect/analysis/arm/thunk_reg.py:10-11](). If a register is loaded with the address of the `.got` segment, that function is marked as a `thunk_reg` [vivisect/analysis/arm/thunk_reg.py:81-89]().
*   **Propagation**: Once identified, the register is stored in function metadata as `PIE_reg`. Subsequent analysis uses an `AnalysisMonitor` to track uses of this register and create `REF_DATA` xrefs to the actual targets [vivisect/analysis/arm/thunk_reg.py:106-133]().

### Architecture Specific Thunks
*   **x86 (`thunk_reg`)**: Similar to ARM, identifies `__x86.get_pc_thunk` style functions used to find the EIP [vivisect/analysis/__init__.py:103-107]().
*   **ARM (`thunk_bx`)**: Specifically identifies thunks used for interworking between ARM and Thumb modes [vivisect/analysis/arm/__init__.py]().

**Sources:** [vivisect/analysis/arm/thunk_reg.py:35-149](), [vivisect/analysis/__init__.py:84-90]().

---

## Heuristic Code Discovery (`emucode.py`)

The `emucode` module is a "late-stage" analysis pass designed to find code that was missed by recursive disassembly. It targets undefined pointers and named locations that do not yet have a `LOC_OP` (opcode) or `LOC_FUNC` (function) designation.

### The `watcher` Class
The `emucode.watcher` (an `EmulationMonitor`) evaluates whether a snippet of memory "behaves" like valid code [vivisect/analysis/generic/emucode.py:20-31]().

| Heuristic | Criteria for "Bad Code" |
| :--- | :--- |
| **Mnemonic Distribution** | If a single mnemonic (e.g., `nop` or `add`) makes up >60-67% of the instructions [vivisect/analysis/generic/emucode.py:44-50](). |
| **Invalid Instructions** | Hits an instruction defined in `archGetBadOps()` [vivisect/analysis/generic/emucode.py:88-90](). |
| **Segment Violations** | Execution or reads outside of valid memory maps [vivisect/analysis/generic/emucode.py:36-38](). |
| **Structure** | Valid code must eventually hit a `RET`, `CALL`, or `BRANCH` to be considered a functional block [vivisect/analysis/generic/emucode.py:52-66](). |

### Discovery Flow
1.  Collects all addresses in `PointersFromFile`, `REF_PTR` xrefs, and named locations without a `Location` [vivisect/analysis/generic/emucode.py:129-130]().
2.  Attempts to emulate the address using `WorkspaceEmulator.runFunction(va, maxhit=1)` [vivisect/analysis/generic/emucode.py:162-167]().
3.  If `watcher.looksgood()` returns true, it promotes the address to a function via `vw.makeFunction(va)` [vivisect/analysis/generic/emucode.py:195-202]().

**Sources:** [vivisect/analysis/generic/emucode.py:20-120](), [vivisect/analysis/generic/pointers.py:35-42]().

---

## No-Return and String Analysis

### No-Return Analysis (`noret.py`)
This module identifies functions that do not return to their caller (e.g., `exit()`, `abort()`, or functions ending in infinite loops).
*   **Impact**: When the `CodeFlowContext` encounters a call to a `NoReturn` address, it stops following the "fall-through" path, preventing the creation of false code blocks [vivisect/analysis/generic/emucode.py:108-111]().
*   **Discovery**: It checks known `impapi` definitions for the `noreturn` flag and identifies patterns like `hlt` or jumps to self [vivisect/analysis/generic/emucode.py:77-82]().

### String and Constant Recovery (`strconst.py` / `pointers.py`)
*   **Pointer Following**: `vivisect.analysis.generic.pointers` scans for potential pointers in data segments. If a pointer points to a known function or string, it names the pointer location accordingly (e.g., `ptr_FUNC_00401000`) [vivisect/analysis/generic/pointers.py:89-110]().
*   **String Discovery**: If `emucode` determines a pointer does not point to code, it falls back to `vw.isProbablyUnicode` or `vw.isProbablyString` to define data locations [vivisect/analysis/generic/emucode.py:178-181]().

**Sources:** [vivisect/analysis/generic/pointers.py:16-74](), [vivisect/analysis/generic/emucode.py:151-161]().

---

## Code Entity Association Diagrams

### Analysis Module Execution Flow
This diagram illustrates how the generic modules interact during a standard analysis pass.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify Jump Tables"]
        B["Find Missing Code"]
        C["Handle PIC/Thunks"]
    end

    subgraph "Code Entity Space"
        A --> SYMSW["vivisect.analysis.generic.symswitchcase"]
        B --> EMUCODE["vivisect.analysis.generic.emucode"]
        C --> THUNK["vivisect.analysis.arm.thunk_reg"]
        
        EMUCODE -->|Uses| WATCHER["vivisect.analysis.generic.emucode.watcher"]
        WATCHER -->|Checks| VW_EXEC["vw.isExecutable()"]
        
        THUNK -->|Sets| META["vw.setMeta('PIE_GOT')"]
        SYMSW -->|Uses| VW_EMU["vw.getEmulator()"]
    end
```
**Sources:** [vivisect/analysis/generic/emucode.py:120-161](), [vivisect/analysis/arm/thunk_reg.py:35-50](), [vivisect/analysis/__init__.py:113-118]().

### Thunk and GOT Interaction
This diagram bridges the concept of "Position Independent Code" to the specific classes and methods used to resolve it.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PIC["Position Independent Code"]
        EXT["External Library Call"]
    end

    subgraph "Code Entity Space"
        PIC --> THUNK_FUNC["thunk_reg.analyzeFunction()"]
        THUNK_FUNC -->|Finds| GOT[".got Segment"]
        THUNK_FUNC -->|Stores| PIE_REG["FunctionMeta: PIE_reg"]
        
        EXT --> PLT["vivisect.analysis.elf.elfplt"]
        PLT -->|Resolves| GOT_ENTRY["DT_PLTGOT"]
        
        PIE_REG -->|Used by| AMON["AnalysisMonitor.posthook()"]
        AMON -->|Creates| XREF["vw.addXref(REF_DATA)"]
    end
```
**Sources:** [vivisect/analysis/arm/thunk_reg.py:13-34](), [vivisect/analysis/elf/elfplt.py:184-196](), [vivisect/analysis/arm/thunk_reg.py:84-93]().

---

# Page: Windows / MSVC Analysis Modules

# Windows / MSVC Analysis Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/vivisect/quickstart.rst](docs/vivisect/quickstart.rst)
- [envi/archs/amd64/vmcslookup.py](envi/archs/amd64/vmcslookup.py)
- [envi/bytesig.py](envi/bytesig.py)
- [envi/tests/test_bytesig.py](envi/tests/test_bytesig.py)
- [envi/tests/test_cli.py](envi/tests/test_cli.py)
- [vivisect/analysis/pe.py](vivisect/analysis/pe.py)
- [vivisect/tests/testapihooking.py](vivisect/tests/testapihooking.py)
- [vivisect/tests/testvampsigs.py](vivisect/tests/testvampsigs.py)
- [vivisect/vamp/__init__.py](vivisect/vamp/__init__.py)
- [vivisect/vamp/msvc/__init__.py](vivisect/vamp/msvc/__init__.py)
- [vivisect/vector.py](vivisect/vector.py)

</details>



This page covers the specialized analysis modules within Vivisect dedicated to the Windows platform and Microsoft Visual C++ (MSVC) artifacts. These modules extend the base `VivWorkspace` capabilities to handle PE-specific structures, exception handling mechanisms, and compiler-specific function signatures.

## PE-Specific Analysis

The PE analysis module focuses on parsing and labeling structures unique to the Portable Executable format that are not covered by the initial loader.

### Relocation Analysis
The module iterates through memory segments to identify `.reloc` sections [vivisect/analysis/pe.py:12-13](). It parses the base relocation blocks, creating `LOC_NUMBER` locations for the `Page RVA` and `Block Size` fields [vivisect/analysis/pe.py:28-35](). It then processes the individual relocation entries (Type/Offset pairs), marking them as 2-byte numbers [vivisect/analysis/pe.py:38-40]().

**Key Logic:**
*   Identifies segments where the `reloc_va` file metadata matches the segment virtual address [vivisect/analysis/pe.py:13-16]().
*   Names relocation chunks using the pattern `reloc_chunk_XXXXXXXX` [vivisect/analysis/pe.py:30]().

Sources: [vivisect/analysis/pe.py:1-47]()

---

## MSVC Signature Detection (Vamp)

Vivisect uses the **Vamp** framework to identify known function patterns. For MSVC, this is primarily used to identify statically linked runtime functions, security cookies, and exception handling prologs.

### Signature Implementation Space
The following diagram illustrates how the `envi.bytesig` engine is utilized by the MSVC analysis module to identify functions.

**Vamp Signature Matching Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify MSVC Runtime Function"]
        B["Handle Stack Cookies (GS)"]
        C["Identify SEH Handlers"]
    end

    subgraph "Code Entity Space"
        D["vivisect.analysis.ms.msvc"]
        E["envi.bytesig.SignatureTree"]
        F["vivisect.vamp.msvc.VisualStudioVamp"]
        G["vivisect.vamp.genSigAndMask()"]
    end

    A --> D
    B --> D
    C --> D
    D --> F
    F -- "inherits" --> E
    G -- "generates" --> E
```
Sources: [vivisect/vamp/msvc/__init__.py:1-63](), [vivisect/vamp/__init__.py:28-84](), [envi/bytesig.py:10-22]()

### MSVC Signature Sets
The `vivisect.vamp.msvc` module contains a hardcoded list of signatures (`sigs`) for common MSVC patterns [vivisect/vamp/msvc/__init__.py:8-52]().

| Function Name | Pattern Purpose | Supported Architectures |
| --- | --- | --- |
| `ntdll.seh3_prolog` | SEH version 3 setup | i386 [vivisect/vamp/msvc/__init__.py:9]() |
| `ntdll.seh4_prolog` | SEH version 4 setup | i386 [vivisect/vamp/msvc/__init__.py:11]() |
| `ntdll.gs_prolog` | Buffer security check (Stack Cookie) | i386 [vivisect/vamp/msvc/__init__.py:16]() |
| `ntdll._alloca_probe` | Stack allocation probe (chkstk) | i386, amd64 [vivisect/vamp/msvc/__init__.py:19-27]() |
| `ntdll.security_check_cookie` | GS cookie validation | i386, amd64 [vivisect/vamp/msvc/__init__.py:31-39]() |

### Signature Tree Mechanism
The `SignatureTree` class in `envi.bytesig` implements a byte-based decision tree [envi/bytesig.py:10-22](). 
*   **Masking**: Signatures can include an optional mask. During comparison, the candidate byte is logically ANDed with the mask byte before checking against the signature byte [envi/bytesig.py:15-18]().
*   **Relocation Handling**: When generating signatures from an existing workspace via `genSigAndMask`, Vivisect automatically masks out bytes affected by relocations to ensure the signature remains valid across different load addresses [vivisect/vamp/__init__.py:70-82]().

Sources: [envi/bytesig.py:10-144](), [vivisect/vamp/__init__.py:36-84](), [vivisect/vamp/msvc/__init__.py:8-52]()

---

## MSVC Emulation and API Hooking

When a signature is detected, Vivisect often marks the function as a **Thunk** [vivisect/tests/testvampsigs.py:33-36](). This allows the `WorkspaceEmulator` to apply specific behaviors or "hooks" during analysis.

### Alloca Probe Emulation
Functions like `_alloca_probe` (or `_chkstk`) have non-standard calling conventions where they manipulate the stack pointer (`ESP`/`RSP`) based on the value in `EAX`/`RAX` [vivisect/tests/testapihooking.py:51-60](). 

**Emulation Validation Flow**
```mermaid
graph LR
    subgraph "Emulation Logic"
        direction TB
        STEP1["emu.setProgramCounter(test_fnva)"]
        STEP2["emu.stepi() until CALL"]
        STEP3["identify ntdll._alloca_probe"]
        STEP4["apply API hook behavior"]
    end

    subgraph "State Verification"
        V1["esp_after == esp_before - eax_before"]
        V2["rax_after == ip"]
    end

    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> V1
    STEP4 --> V2
```
Sources: [vivisect/tests/testapihooking.py:23-62](), [vivisect/tests/testvampsigs.py:7-36]()

### SEH Analysis Logic
The `msvc` analysis module identifies Structured Exception Handling (SEH) prologs and epilogs to assist in code flow recovery. Identifying `ntdll.seh3_prolog` allows the analyst to locate the `ScopeTable`, which defines the try/except blocks within the function [vivisect/vamp/msvc/__init__.py:64-83]().

Sources: [vivisect/vamp/msvc/__init__.py:64-130](), [vivisect/tests/testvampsigs.py:64-86]()

## Summary of Key Functions

| Function/Class | Path | Description |
| --- | --- | --- |
| `analyze(vw)` | [vivisect/analysis/pe.py:8]() | Entry point for PE-specific structural analysis. |
| `genSigAndMask(vw, funcva)` | [vivisect/vamp/__init__.py:36]() | Generates a mask-aware signature for a function, excluding relocations. |
| `SignatureTree` | [envi/bytesig.py:10]() | Core decision tree engine for byte-pattern matching. |
| `VisualStudioVamp` | [vivisect/vamp/msvc/__init__.py:54]() | MSVC-specific implementation of the signature tree. |

Sources: [vivisect/analysis/pe.py:8-47](), [vivisect/vamp/__init__.py:36-84](), [envi/bytesig.py:10-144](), [vivisect/vamp/msvc/__init__.py:54-62]()

---

# Page: Import Emulation (impemu) and WorkspaceEmulator

# Import Emulation (impemu) and WorkspaceEmulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/analysis/amd64/emulation.py](vivisect/analysis/amd64/emulation.py)
- [vivisect/analysis/generic/emucode.py](vivisect/analysis/generic/emucode.py)
- [vivisect/analysis/generic/impapi.py](vivisect/analysis/generic/impapi.py)
- [vivisect/analysis/i386/calling.py](vivisect/analysis/i386/calling.py)
- [vivisect/impapi/posix/i386.py](vivisect/impapi/posix/i386.py)
- [vivisect/impemu/emulator.py](vivisect/impemu/emulator.py)
- [vivisect/impemu/platarch/amd64.py](vivisect/impemu/platarch/amd64.py)
- [vivisect/impemu/platarch/arm.py](vivisect/impemu/platarch/arm.py)
- [vivisect/impemu/platarch/h8.py](vivisect/impemu/platarch/h8.py)
- [vivisect/impemu/platarch/i386.py](vivisect/impemu/platarch/i386.py)
- [vivisect/impemu/platarch/linux.py](vivisect/impemu/platarch/linux.py)
- [vivisect/impemu/platarch/msp430.py](vivisect/impemu/platarch/msp430.py)
- [vivisect/impemu/platarch/windows.py](vivisect/impemu/platarch/windows.py)
- [vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py](vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py)

</details>



The `impemu` (Import Emulation) subsystem provides a high-level emulation framework built on top of `envi.Emulator`. Its primary purpose is to perform "workspace-aware" emulation, which allows Vivisect to track data flow, identify function prototypes, resolve dynamic imports, and discover code through behavioral analysis. Unlike raw instruction emulation, `WorkspaceEmulator` is designed to handle missing context (such as uninitialized memory or registers) using a "taint" system and safe memory access patterns.

## WorkspaceEmulator Core Architecture

The `WorkspaceEmulator` class is the foundational mixin that bridges `envi` emulators with the `VivWorkspace`. It manages the emulation lifecycle, including path tracking, memory safety, and the hook system.

### Key Configuration (kwargs)
The emulator is highly configurable via keyword arguments passed during initialization [vivisect/impemu/emulator.py:44-123]():
* `safemem` (Default: `True`): Enables safety rails for invalid memory reads/writes.
* `funconly` (Default: `True`): If `True`, the emulator steps *over* function calls rather than into them, using the calling convention to clean the stack.
* `strictops` (Default: `True`): If `False`, the emulator will attempt to continue even if an instruction handler is not implemented.
* `logwrite` / `logread`: Enables tracking of all memory operations on the current `CodePathNode`.

### Taint System and Safe Memory
Because static analysis often lacks the full runtime state, `WorkspaceEmulator` uses a **Taint System** to represent unknown values.
* **Taint Generation**: When a register or memory location is read before being initialized, the emulator generates a "taint" value starting at a base (default `0x4156000F`) [vivisect/impemu/emulator.py:132-136]().
* **Taint Representation**: These values are used to track how data flows from an unknown source (e.g., a function argument) into other registers or memory [vivisect/impemu/emulator.py:95-103]().
* **Safe Memory**: If `safemem` is enabled, reads from unmapped or "unsafe" memory return a sequence of `taintbyte` (default `b'a'`) rather than raising an exception [vivisect/impemu/emulator.py:104-116]().

### CodePathNode and Path Tracking
Execution state is tracked using `visgraph.pathcore` nodes.
* `self.path`: The root `CodePathNode` [vivisect/impemu/emulator.py:142]().
* `self.curpath`: The current node in the execution graph, which stores properties like `valist` (list of VAs executed) and memory write logs [vivisect/impemu/emulator.py:143]().

### Data Flow: Emulation Lifecycle
The following diagram illustrates how a `WorkspaceEmulator` processes an instruction and interacts with the monitor and hook systems.

**Emulation Execution Flow**
```mermaid
graph TD
    subgraph "WorkspaceEmulator Step"
        A["stepi()"] --> B["parseOpcode(PC)"]
        B --> C["EmulationMonitor.prehook()"]
        C --> D["executeOpcode(op)"]
        D --> E["EmulationMonitor.posthook()"]
        E --> F["checkCall() / checkBranches()"]
    end

    subgraph "Call Handling"
        F --> G{"Is Call?"}
        G -- "Yes" --> H["checkHooks()"]
        H --> I{"Hook Found?"}
        I -- "Yes" --> J["Run imphook Method"]
        I -- "No" --> K["Import Emulate (API Lookup)"]
        K --> L["EmulationMonitor.apicall()"]
    end

    subgraph "CodePath"
        J --> M["Update CodePathNode"]
        L --> M
    end
```
Sources: [vivisect/impemu/emulator.py:142-145](), [vivisect/impemu/platarch/arm.py:55-77]()

---

## Emulation Monitor and Analysis

The `EmulationMonitor` class (and its descendant `AnalysisMonitor`) allows analysis modules to "watch" the emulation without modifying the core emulator logic.

### EmulationMonitor Methods
* `prehook(emu, op, pc)`: Called before an instruction is executed [vivisect/analysis/generic/emucode.py:68]().
* `posthook(emu, op, pc)`: Called after execution.
* `apicall(emu, op, pc, api, argv)`: Called when a function call is emulated (specifically for imports/known APIs) [vivisect/analysis/generic/emucode.py:113]().

### Practical Application: `emucode`
The `emucode` analysis module uses a specialized `watcher` (an `EmulationMonitor`) to determine if an undefined blob of data is actually a function. It looks for "good" behavior (like hitting a `ret` instruction) and avoids "bad" behavior (like excessive `out` instructions or invalid opcodes) [vivisect/analysis/generic/emucode.py:20-50]().

Sources: [vivisect/analysis/generic/emucode.py:20-118](), [vivisect/impemu/monitor.py]()

---

## Import Hooks (`imphook`)

The `@imphook` decorator allows developers to write Python methods that simulate the behavior of specific library functions. This is critical for bypasses of complex setup code (like SEH prologues) or for tracking dynamic loading.

### Implementation Example: Windows SEH
In `Windowsi386Emulator`, hooks are used to simulate `ntdll.seh3_prolog`. Instead of emulating the complex stack manipulations of the Microsoft C Runtime, the hook manually adjusts the registers and memory to reflect the state *after* the prologue [vivisect/impemu/platarch/windows.py:114-134]().

### Dynamic Library Tracking
The `WindowsMixin` uses hooks on `LoadLibraryA` and `GetProcAddress` to track "dynamic taints." If a program calls `GetProcAddress` on a tainted library handle, the emulator returns a new "dynfunc" taint, allowing subsequent analysis to know which API is being called even if it was resolved at runtime [vivisect/impemu/platarch/windows.py:39-67]().

Sources: [vivisect/impemu/emulator.py:24-30](), [vivisect/impemu/platarch/windows.py:8-134]()

---

## Platform-Specific Emulators

Vivisect implements specialized `WorkspaceEmulator` classes for various architectures to handle mode switching, register usage tracking, and system calls.

| Class | Architecture | Features |
| :--- | :--- | :--- |
| `ArmWorkspaceEmulator` | ARM / Thumb | Handles `T` bit (Thumb mode) heuristics and mode switching [vivisect/impemu/platarch/arm.py:16-161](). |
| `i386WorkspaceEmulator` | i386 | Tracks register usage for calling convention detection; limits `rep` prefix to 1 iteration [vivisect/impemu/platarch/i386.py:9-25](). |
| `Amd64WorkspaceEmulator`| x86-64 | Tracks `RAX`-`R9` taints; handles RIP-relative addressing via `envi` [vivisect/impemu/platarch/amd64.py:18-34](). |
| `H8WorkspaceEmulator` | Renesas H8 | Basic workspace integration for H8/300 [vivisect/impemu/platarch/h8.py:6-18](). |
| `Linuxi386Emulator` | i386 Linux | Handles `int 0x80` syscalls [vivisect/impemu/platarch/linux.py:11-23](). |

### ARM Mode Heuristics
The `ArmWorkspaceEmulator` includes a `_prep` method that uses heuristics to determine if a function starts in ARM or Thumb mode by attempting to decode the first few bytes and looking for common patterns like `push` or `ldr` [vivisect/impemu/platarch/arm.py:79-161]().

**Platform Class Hierarchy**
```mermaid
classDiagram
    class WorkspaceEmulator {
        +vw
        +taints
        +path
        +imphook()
    }
    class ArmEmulator {
        +setThumbMode()
    }
    class IntelEmulator {
        +executeOpcode()
    }
    class ArmWorkspaceEmulator {
        +_prep()
        +stepi()
    }
    class i386WorkspaceEmulator {
        +getRegister()
    }
    class Windowsi386Emulator {
        +seh3_prolog()
    }

    WorkspaceEmulator <|-- ArmWorkspaceEmulator
    ArmEmulator <|-- ArmWorkspaceEmulator
    WorkspaceEmulator <|-- i386WorkspaceEmulator
    IntelEmulator <|-- i386WorkspaceEmulator
    i386WorkspaceEmulator <|-- Windowsi386Emulator
    WindowsMixin <|-- Windowsi386Emulator
```
Sources: [vivisect/impemu/platarch/arm.py:16-17](), [vivisect/impemu/platarch/i386.py:9-10](), [vivisect/impemu/platarch/windows.py:98]()

---

## Calling Convention Detection

One of the most powerful uses of `WorkspaceEmulator` is automatic calling convention and API detection.

1. **Uninitialized Register Use**: The emulator tracks which registers are read before being written. For example, on i386, if `ECX` is used before being set, it suggests `thiscall` [vivisect/analysis/i386/calling.py:18-25]().
2. **Stack Analysis**: The `AnalysisMonitor` tracks the maximum stack offset accessed (`stackmax`) and whether the function cleans up its own stack (via `ret <n>` instructions) [vivisect/analysis/i386/calling.py:42-77]().
3. **API Building**: Once emulation completes, `buildFunctionApi` combines register usage and stack delta to assign a calling convention (e.g., `stdcall`, `cdecl`, `msfastcall`) and argument count to the function [vivisect/analysis/i386/calling.py:78-128]().

Sources: [vivisect/analysis/i386/calling.py:1-160](), [vivisect/analysis/amd64/emulation.py:67-136]()

---

# Page: Import API Database (impapi)

# Import API Database (impapi)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/analysis/amd64/emulation.py](vivisect/analysis/amd64/emulation.py)
- [vivisect/analysis/generic/emucode.py](vivisect/analysis/generic/emucode.py)
- [vivisect/analysis/i386/calling.py](vivisect/analysis/i386/calling.py)
- [vivisect/impapi/posix/__init__.py](vivisect/impapi/posix/__init__.py)
- [vivisect/impapi/posix/amd64.py](vivisect/impapi/posix/amd64.py)
- [vivisect/impapi/posix/arm.py](vivisect/impapi/posix/arm.py)
- [vivisect/impapi/posix/i386.py](vivisect/impapi/posix/i386.py)
- [vivisect/impapi/windows/arm.py](vivisect/impapi/windows/arm.py)
- [vivisect/impapi/winkern/amd64.py](vivisect/impapi/winkern/amd64.py)
- [vivisect/impapi/winkern/arm.py](vivisect/impapi/winkern/arm.py)
- [vivisect/impapi/winkern/i386.py](vivisect/impapi/winkern/i386.py)
- [vivisect/impemu/emulator.py](vivisect/impemu/emulator.py)
- [vivisect/impemu/platarch/arm.py](vivisect/impemu/platarch/arm.py)
- [vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py](vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py)
- [vivisect/tests/testimpapi.py](vivisect/tests/testimpapi.py)

</details>



The `impapi` (Import API) subsystem provides a structured database of function prototypes, calling conventions, and type definitions for various operating systems and architectures. This metadata is essential for the `vivisect` analysis engine to correctly identify function arguments during emulation, propagate types, and name function parameters in the workspace.

### Subsystem Overview

The `impapi` system is organized by platform (e.g., `windows`, `posix`, `winkern`) and further subdivided by architecture (e.g., `i386`, `amd64`, `arm`). Each database entry maps a normalized function name (often including the library name) to an **API Tuple**.

#### The API Tuple Format
A standard API entry is defined as a Python tuple with the following structure:
`(return_type, return_name, calling_convention, call_name, arguments)`

| Element | Description |
| --- | --- |
| `return_type` | The string representation of the return type (e.g., `'int'`, `'void *'`). |
| `return_name` | Usually `None`, or a specific name for the return value. |
| `calling_convention` | The string name of the convention (e.g., `'stdcall'`, `'cdecl'`, `'msx64call'`, `'armcall'`). |
| `call_name` | The symbolic name of the function, often prefixed with `*` for pattern matching. |
| `arguments` | A tuple of `(type, name)` pairs for each function parameter. |

**Sources:**
- [vivisect/impapi/posix/i386.py:4-10]()
- [vivisect/impapi/winkern/i386.py:7-15]()

---

### Platform and Architecture Support

The database uses inheritance and transformation scripts to maintain consistency across architectures for the same platform.

#### 1. Windows (User-mode & Kernel)
The Windows databases cover standard Win32 APIs and NT Kernel exports. 
*   **i386**: Uses `stdcall` or `thiscall` for most entries [vivisect/impapi/winkern/i386.py:34]().
*   **arm**: Automatically transforms i386 definitions to use `armcall` [vivisect/impapi/windows/arm.py:17-21]().
*   **winkern**: Contains specific kernel-mode exports like `ntoskrnl.ObReferenceObjectByHandle` [vivisect/tests/testimpapi.py:23-28]().

#### 2. POSIX (Linux/BSD)
The POSIX database is largely derived from GLIBC headers.
*   **i386**: Primarily uses `cdecl` [vivisect/impapi/posix/i386.py:9-15]().
*   **amd64**: Maps POSIX i386 definitions to the `sysvamd64call` convention [vivisect/impapi/posix/amd64.py:9]().

#### 3. Data Generation
For POSIX, Vivisect includes a generator script that scrapes the GNU C Library manual to produce the `impapi` Python modules [vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py:18-34]().

**Sources:**
- [vivisect/impapi/windows/arm.py:4-21]()
- [vivisect/impapi/posix/amd64.py:1-10]()
- [vivisect/impapi/winkern/arm.py:1-8]()

---

### API Resolution and Data Flow

The `impapi` data is consumed by the `WorkspaceEmulator` and analysis modules to resolve calls during static and dynamic analysis.

#### getCallApi Resolution
When the emulator encounters a call to an imported function, it attempts to resolve the API metadata. This allows the emulator to:
1.  Identify how many arguments to pop or read from registers.
2.  Assign names to the values discovered at those locations.
3.  Apply "NoReturn" logic if the API is known to terminate execution (e.g., `exit` or `abort`).

#### Code Entity Map: API Resolution Flow
The following diagram illustrates how the system moves from a raw instruction to a resolved API prototype.

**API Prototype Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Programmer calls 'malloc'"]
    end

    subgraph "Code Entity Space"
        B["vivisect.impemu.emulator.WorkspaceEmulator"]
        C["vivisect.Workspace.getFunctionApi"]
        D["vivisect.impapi.posix.i386.api"]
        E["envi.CallingConvention"]

        B -->|checkCall| C
        C -->|lookup| D
        D -->|returns tuple| C
        C -->|apply CC| E
    end

    A -.-> B
```
**Sources:**
- [vivisect/impemu/emulator.py:70-76]()
- [vivisect/analysis/i386/calling.py:124-128]()

---

### Analysis Integration

The `impapi` system is a critical dependency for several analysis modules that perform heuristic function recovery.

#### Calling Convention Detection
Modules like `vivisect.analysis.i386.calling` use emulation to observe register and stack usage. If a function's behavior matches a known `impapi` signature (or a standard convention), the `api` metadata is applied to the workspace.

*   **Uninitialized Register Use**: The emulator tracks registers used before being set [vivisect/analysis/i386/calling.py:93-101]().
*   **Stack Cleanup**: The `ret n` instruction value is compared against the expected `impapi` argument count to distinguish between `stdcall` and `cdecl` [vivisect/analysis/i386/calling.py:86-90]().

#### Emulation-based Code Discovery
The `emucode` module uses an `EmulationMonitor` to validate if an unknown blob of data is code by checking if it calls known APIs correctly [vivisect/analysis/generic/emucode.py:113-118]().

**Subsystem Component Interaction**
```mermaid
graph LR
    subgraph "vivisect.impapi"
        DB[("Platform API Dicts")]
    end

    subgraph "vivisect.analysis"
        AC["amd64.emulation"]
        IC["i386.calling"]
        EC["generic.emucode"]
    end

    subgraph "vivisect.impemu"
        WE["WorkspaceEmulator"]
        MON["AnalysisMonitor"]
    end

    DB --> AC
    DB --> IC
    WE --> MON
    MON --> IC
    IC -->|setFunctionApi| DB
```

**Sources:**
- [vivisect/analysis/i386/calling.py:18-25]()
- [vivisect/analysis/amd64/emulation.py:67-78]()
- [vivisect/analysis/generic/emucode.py:20-34]()

### Key Functions and Classes

| Entity | Role | Location |
| --- | --- | --- |
| `WorkspaceEmulator` | Orchestrates emulation and triggers API hooks. | [vivisect/impemu/emulator.py:32]() |
| `AnalysisMonitor` | Tracks register/stack state to build API definitions. | [vivisect/analysis/i386/calling.py:42]() |
| `getImportApi` | Retrieves the API database for a specific platform/arch. | [vivisect/tests/testimpapi.py:14]() |
| `buildFunctionApi` | Construct an API tuple based on observed emulation behavior. | [vivisect/analysis/amd64/emulation.py:67]() |

**Sources:**
- [vivisect/impemu/emulator.py:32-123]()
- [vivisect/analysis/i386/calling.py:78-128]()
- [vivisect/analysis/amd64/emulation.py:67-106]()

---

# Page: Symboliks: Symbolic Execution Engine

# Symboliks: Symbolic Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [envi/tests/test_memmap.py](envi/tests/test_memmap.py)
- [vivisect/qt/symboliks.py](vivisect/qt/symboliks.py)
- [vivisect/symboliks/analysis.py](vivisect/symboliks/analysis.py)
- [vivisect/symboliks/archs/amd64.py](vivisect/symboliks/archs/amd64.py)
- [vivisect/symboliks/archs/i386.py](vivisect/symboliks/archs/i386.py)
- [vivisect/symboliks/callconv.py](vivisect/symboliks/callconv.py)
- [vivisect/symboliks/common.py](vivisect/symboliks/common.py)
- [vivisect/symboliks/effects.py](vivisect/symboliks/effects.py)
- [vivisect/symboliks/expression.py](vivisect/symboliks/expression.py)
- [vivisect/symboliks/reducers.py](vivisect/symboliks/reducers.py)
- [vivisect/symboliks/tests/test_constraints.py](vivisect/symboliks/tests/test_constraints.py)
- [vivisect/symboliks/tests/test_intel.py](vivisect/symboliks/tests/test_intel.py)
- [vivisect/symboliks/tests/test_reduce.py](vivisect/symboliks/tests/test_reduce.py)
- [vivisect/symboliks/translator.py](vivisect/symboliks/translator.py)

</details>



The Symboliks subsystem in Vivisect provides a framework for **path-sensitive analysis**, **algebraic reduction**, and **symbolic execution** of machine code. Unlike standard emulation, which operates on discrete values, Symboliks operates on an Abstract Syntax Tree (AST) that represents computations as symbolic expressions. This allows the engine to identify function outputs, solve for branch conditions, and simplify complex arithmetic operations across multiple instructions.

### Purpose and Capabilities

*   **Path-Sensitive Analysis**: Identifies all reachable paths through a function and the specific constraints (e.g., `eax == 0`) required to take them.
*   **Constraint Solving**: Uses a built-in reduction engine and integration with solvers to determine if a specific execution path is feasible.
*   **Output Identification**: Automatically determines what registers or memory locations are modified by a function relative to its input state (e.g., `rax = arg0 + arg1`).
*   **Architecture Agnostic**: Lifting architecture-specific opcodes into a common symbolic representation (Symbolik Effects).

---

### The Symbolik AST Model

The foundation of the engine is the `SymbolikBase` class, which defines the interface for all symbolic nodes. Every operation—from a simple register read to a complex polynomial—is represented as a tree of these nodes.

| Node Type | Code Entity | Description |
| :--- | :--- | :--- |
| **Variable** | `Var` | Represents a named state, such as a register (`eax`) or an argument (`arg0`). |
| **Constant** | `Const` | Represents a discrete integer value. |
| **Memory** | `Mem` | Represents a memory access at a symbolic address with a specific size. |
| **Operator** | `o_add`, `o_xor`, etc. | Represents algebraic operations (addition, bitwise XOR, etc.). |
| **Constraint** | `eq`, `ne`, `gt`, etc. | Represents boolean logic used for path pruning and branch analysis. |

#### Node Relationships and Data Flow
The following diagram illustrates how raw architecture data is lifted into the AST and processed by the reduction engine.

**Symbolik Data Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction Opcode"]
        B["Register State"]
        C["Algebraic Simplification"]
    end

    subgraph "Code Entity Space"
        direction TB
        D["envi.Opcode"] --> E["IntelSymbolikTranslator"]
        E --> F["SymbolikEffect (vivisect.symboliks.effects)"]
        F --> G["SymbolikBase AST (vivisect.symboliks.common)"]
        G --> H["Reduction Engine (vivisect.symboliks.reducers)"]
        H --> I["Simplified AST"]
    end

    A -.-> D
    B -.-> E
    C -.-> H
```
Sources: [vivisect/symboliks/common.py:69-147](), [vivisect/symboliks/effects.py:5-31](), [vivisect/symboliks/reducers.py:226-245]()

---

### Subsystem Components

The Symboliks engine is divided into three primary functional areas:

#### 1. AST, Operators, and Reduction
The core AST provides the mathematical language. The reduction engine uses template matching and "variants" (commutative permutations) to fold constants and simplify expressions (e.g., `(x + 5) - 5` reduces to `x`).
*   **Key Classes**: `SymbolikBase`, `Var`, `Const`, `Mem`.
*   **For details, see [Symbolik AST: Nodes, Operators, and Reduction](#4.1)**.

#### 2. Translators and Architecture Support
Translators act as "lifters" that convert `envi` opcodes into `SymbolikEffects`. This layer handles architecture-specific nuances like x86 meta-registers (e.g., `al` vs `eax`) and RIP-relative addressing in AMD64.
*   **Key Classes**: `SymbolikTranslator`, `IntelSymbolikTranslator`, `Amd64SymbolikTranslator`.
*   **For details, see [Symbolik Translators and Architecture Support](#4.2)**.

#### 3. Analysis Context and Path Walking
The `SymbolikAnalysisContext` manages the high-level exploration of a function. it uses a `SymbolikEmulator` to maintain state across code blocks and provides tools to walk all valid paths while applying constraints.
*   **Key Classes**: `SymbolikAnalysisContext`, `SymbolikFunctionEmulator`.
*   **For details, see [Symbolik Analysis Context and Path Walking](#4.3)**.

---

### Interaction Map: From Workspace to Solved Path

This diagram bridges the high-level analysis concepts to the specific classes used to perform symbolic execution.

**Symbolik Analysis Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Entry["Analyze Function"]
        Walk["Explore Paths"]
        Solve["Solve Constraints"]
    end

    subgraph "Code Entity Space"
        VW["VivWorkspace"] --> SAC["SymbolikAnalysisContext"]
        SAC --> SFE["SymbolikFunctionEmulator"]
        SFE --> TR["SymbolikTranslator"]
        SAC --> SG["SymbolikFunctionGraph"]
        SG --> WP["walkSymbolikPaths()"]
        WP --> CE["ConstrainPath (Effect)"]
    end

    Entry -.-> SAC
    Walk -.-> WP
    Solve -.-> CE
```
Sources: [vivisect/symboliks/analysis.py:11-16](), [vivisect/symboliks/analysis.py:37-49](), [vivisect/symboliks/effects.py:246-260](), [vivisect/qt/symboliks.py:66-70]()

---

### Summary of Core Classes

| Class | File Path | Role |
| :--- | :--- | :--- |
| `SymbolikBase` | [vivisect/symboliks/common.py:69]() | Base class for all AST nodes; defines operator overloading. |
| `SymbolikTranslator` | [vivisect/symboliks/translator.py:1]() | Interface for lifting instructions into symbolic effects. |
| `SymbolikEmulator` | [vivisect/symboliks/emulator.py:1]() | Maintains the symbolic state (registers/memory) during path walking. |
| `SymbolikEffect` | [vivisect/symboliks/effects.py:5]() | Represents a state change (SetVar, WriteMem) or a path constraint. |
| `symcache` | [vivisect/symboliks/common.py:11]() | Decorator used to memoize expensive AST reductions and solves. |

Sources: [vivisect/symboliks/common.py:11-22](), [vivisect/symboliks/common.py:69-81](), [vivisect/symboliks/effects.py:5-12](), [vivisect/symboliks/analysis.py:37-49]()

---

# Page: Symbolik AST: Nodes, Operators, and Reduction

# Symbolik AST: Nodes, Operators, and Reduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/impapi/windows/i386.py](vivisect/impapi/windows/i386.py)
- [vivisect/symboliks/common.py](vivisect/symboliks/common.py)
- [vivisect/symboliks/effects.py](vivisect/symboliks/effects.py)
- [vivisect/symboliks/expression.py](vivisect/symboliks/expression.py)
- [vivisect/symboliks/reducers.py](vivisect/symboliks/reducers.py)
- [vivisect/symboliks/tests/test_analysis.py](vivisect/symboliks/tests/test_analysis.py)
- [vivisect/symboliks/tests/test_archind.py](vivisect/symboliks/tests/test_archind.py)
- [vivisect/symboliks/tests/test_constraints.py](vivisect/symboliks/tests/test_constraints.py)
- [vivisect/symboliks/tests/test_effects.py](vivisect/symboliks/tests/test_effects.py)
- [vivisect/symboliks/tests/test_reduce.py](vivisect/symboliks/tests/test_reduce.py)
- [vivisect/symboliks/tests/test_walkTree.py](vivisect/symboliks/tests/test_walkTree.py)

</details>



The Symbolik AST (Abstract Syntax Tree) is the foundational data model for symbolic execution and algebraic analysis within Vivisect. It provides a platform-independent representation of program logic, allowing for complex simplifications, constraint solving, and path analysis.

## Core AST Nodes

All symbolic objects in the Vivisect ecosystem inherit from the `SymbolikBase` class. This base class defines the interface for tree traversal, algebraic operations (via Python operator overloading), and the reduction engine.

### SymbolikBase
`SymbolikBase` is the root of all symbolic nodes. It manages the lifecycle of a node, including its unique ID, parent/child relationships, and a local cache for performance optimization.
[vivisect/symboliks/common.py:69-80]()

Key features of `SymbolikBase` include:
*   **Operator Overloading**: Implements methods like `__add__`, `__sub__`, `__xor__`, and `__and__` to return new symbolic operator nodes (e.g., `o_add`, `o_xor`). [vivisect/symboliks/common.py:82-146]()
*   **Tree Walking**: The `walkTree` method is the primary mechanism for traversing the AST. It supports both top-down and bottom-up traversal using callbacks. [vivisect/symboliks/common.py:205-207]()
*   **Solve & Reduce**: Provides the interface for calculating a discrete value (`solve`) or simplifying the expression (`reduce`). [vivisect/symboliks/common.py:210-258]()

### Primary Node Types
The following table describes the fundamental leaf and structural nodes:

| Class | Symbol Type | Description |
| :--- | :--- | :--- |
| `Var` | `SYMT_VAR` | Represents a variable, typically a CPU register (e.g., 'eax') or a named analysis variable. [vivisect/symboliks/common.py:321-321]() |
| `Const` | `SYMT_CONST` | Represents a literal integer value with a specific bit-width. [vivisect/symboliks/common.py:284-284]() |
| `Mem` | `SYMT_MEM` | Represents a memory access at a symbolic address with a symbolic size. [vivisect/symboliks/common.py:444-444]() |
| `Arg` | `SYMT_ARG` | A specialized variable representing a function argument. [vivisect/symboliks/common.py:382-382]() |
| `Call` | `SYMT_CALL` | Represents the result of a function call to a symbolic target. [vivisect/symboliks/common.py:488-488]() |

Sources: [vivisect/symboliks/common.py:69-500]()

## Operators and Constraints

Symbolic expressions are built by combining nodes using operators and constraints.

### Arithmetic and Logical Operators
Operators are binary nodes (inheriting from `Operator`) that represent computations. Common operators include:
*   `o_add`, `o_sub`, `o_mul`, `o_div`
*   `o_and`, `o_or`, `o_xor`
*   `o_lshift`, `o_rshift`
[vivisect/symboliks/common.py:516-650]()

### Constraint Nodes
Constraints represent boolean logic and are primarily used in path analysis to track branch conditions.
*   `eq`: Equality (==) [vivisect/symboliks/common.py:734]()
*   `ne`: Not Equal (!=) [vivisect/symboliks/common.py:750]()
*   `le` / `lt`: Less than or equal / Less than [vivisect/symboliks/common.py:766-782]()
*   `ge` / `gt`: Greater than or equal / Greater than [vivisect/symboliks/common.py:798-814]()

### Constraint Mapping
The `SymbolikExpressionParser` maps Python AST comparison operators to these symbolic constraint classes.
[vivisect/symboliks/expression.py:25-32]()

## The Reduction Engine

Reduction is the process of applying algebraic rules to simplify a symbolic expression. This is critical for identifying when complex instructions (like `xor eax, eax`) result in simple constants.

### Template Matching and Variants
The reduction engine uses "Symbolik Templates" to identify patterns in the AST.
*   **ismatch**: Compares a symbolic tree against a template string (e.g., `x1 ^ x1`). [vivisect/symboliks/reducers.py:9-45]()
*   **variants**: Generates all commutative combinations of an expression to ensure that `eax + 20` matches the same rules as `20 + eax`. [vivisect/symboliks/reducers.py:99-115]()

### Reducer Implementation
Reducers are defined as a dictionary mapping operator types to lists of (template, lambda) pairs.
[vivisect/symboliks/reducers.py:226-242]()

Example Reductions:
*   `x ^ x` → `0` [vivisect/symboliks/reducers.py:313]()
*   `x + 0` → `x` [vivisect/symboliks/reducers.py:238]()
*   `(x + c1) + c2` → `x + (c1 + c2)` [vivisect/symboliks/reducers.py:232]()

### Multi-pass Reduction
The `reduce()` method can be called with `foo=True` to perform multi-pass reduction, ensuring that simplifications which reveal new patterns are processed until the tree reaches a stable state.
[vivisect/symboliks/common.py:250-257]()

## Symbolik System Architecture

The following diagram illustrates the relationship between the high-level `SymbolikExpressionParser`, the AST nodes, and the reduction engine.

### Code Entity Space: AST and Reduction Flow
```mermaid
graph TD
    subgraph "SymbolikExpressionParser"
        [parseExpression] --> [astToSymboliks]
    end

    subgraph "AST Nodes"
        [astToSymboliks] --> [SymbolikBase]
        [SymbolikBase] --> [Var]
        [SymbolikBase] --> [Const]
        [SymbolikBase] --> [Operator]
        [Operator] --> [o_add]
        [Operator] --> [o_xor]
    end

    subgraph "Reduction Engine"
        [SymbolikBase] -- "reduce()" --> [doreduce]
        [doreduce] --> [ismatch]
        [ismatch] --> [reducers_dict]
        [reducers_dict] -- "apply lambda" --> [SimplifiedNode]
    end

    [SimplifiedNode] --> [SymbolikBase]
```
Sources: [vivisect/symboliks/expression.py:42-67](), [vivisect/symboliks/common.py:239-258](), [vivisect/symboliks/reducers.py:9-45](), [vivisect/symboliks/reducers.py:226-242]()

## Symbolik Effects

While AST nodes represent values, `SymbolikEffect` objects represent the *actions* taken by instructions.

*   `SetVariable`: Updates a register or variable. [vivisect/symboliks/effects.py:74]()
*   `WriteMemory`: Updates a symbolic memory location. [vivisect/symboliks/effects.py:163]()
*   `CallFunction`: Represents a procedural branch. [vivisect/symboliks/effects.py:212]()
*   `ConstrainPath`: Adds a constraint to the current execution path. [vivisect/symboliks/effects.py:261]()

### Natural Language to Code Entity Mapping
This diagram bridges how architectural concepts (like "writing to a register") are transformed into Symbolik entities.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["'Store 5 in EAX'"]
        B["'Add EAX to EBX'"]
        C["'If EAX is 0'"]
    end

    subgraph "Symbolik Code Entities"
        A --> SV["SetVariable('eax', Const(5, 4))"]
        B --> OA["o_add(Var('eax'), Var('ebx'))"]
        C --> CP["ConstrainPath(eq(Var('eax'), Const(0, 4)))"]
    end

    subgraph "Implementation Files"
        SV --- F1["effects.py"]
        OA --- F2["common.py"]
        CP --- F1
    end
```
Sources: [vivisect/symboliks/effects.py:74-81](), [vivisect/symboliks/common.py:516-520](), [vivisect/symboliks/effects.py:261-268]()

## Performance: The symcache Decorator

To handle the recursive nature of symbolic solving and reduction, Vivisect employs a specialized caching decorator called `symcache`.

### symcache Mechanism
The `symcache` decorator checks the `self.cache` dictionary of a `SymbolikBase` instance before executing a method. If the result of a method (like `solve`) is already present, it returns the cached value to prevent redundant tree traversals.
[vivisect/symboliks/common.py:11-22]()

### Cache Invalidation
The `clearCache` method recursively clears the cache for an entire AST, which is necessary when the underlying symbolic state (e.g., emulator register values) changes.
[vivisect/symboliks/common.py:200-208]()

Sources: [vivisect/symboliks/common.py:11-22](), [vivisect/symboliks/common.py:200-208]()

---

# Page: Symbolik Translators and Architecture Support

# Symbolik Translators and Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [envi/tests/test_memmap.py](envi/tests/test_memmap.py)
- [vivisect/qt/symboliks.py](vivisect/qt/symboliks.py)
- [vivisect/symboliks/analysis.py](vivisect/symboliks/analysis.py)
- [vivisect/symboliks/archs/amd64.py](vivisect/symboliks/archs/amd64.py)
- [vivisect/symboliks/archs/i386.py](vivisect/symboliks/archs/i386.py)
- [vivisect/symboliks/callconv.py](vivisect/symboliks/callconv.py)
- [vivisect/symboliks/emulator.py](vivisect/symboliks/emulator.py)
- [vivisect/symboliks/tests/test_intel.py](vivisect/symboliks/tests/test_intel.py)
- [vivisect/symboliks/translator.py](vivisect/symboliks/translator.py)

</details>



The Symbolik subsystem relies on **Translators** to lift architecture-specific opcodes into a sequence of architecture-agnostic **Symbolik Effects**. This process transforms concrete machine instructions into an Abstract Syntax Tree (AST) that can be emulated, reduced, and analyzed for path-sensitive properties.

## SymbolikTranslator Overview

The `SymbolikTranslator` class is the base interface for lifting `envi.Opcode` objects into symboliks [vivisect/symboliks/translator.py:4-8](). It maintains an internal log of effects and constraints generated during the translation of a code block.

### Key Methods and Data Flow
*   `translateOpcode(op)`: The entry point that dispatches to architecture-specific handlers (prefixed with `i_`) based on the opcode mnemonic [vivisect/symboliks/translator.py:45-54]().
*   `effSetVariable(rname, rsym)`: Logs a `SetVariable` effect, typically used for register updates [vivisect/symboliks/translator.py:20-27]().
*   `effWriteMemory(symaddr, symsize, symobj)`: Logs a `WriteMemory` effect [vivisect/symboliks/translator.py:33-34]().
*   `effReadMemory(symaddr, symsize)`: Logs a `ReadMemory` effect and returns a `Mem` AST node [vivisect/symboliks/translator.py:29-31]().

### Symbolik Effects
Effects represent the state changes caused by an instruction.

| Effect Type | Code Entity | Description |
| --- | --- | --- |
| **Variable Set** | `SetVariable` | Updates a named variable (e.g., a register) [vivisect/symboliks/effects.py](). |
| **Memory Write** | `WriteMemory` | Updates a symbolic memory address with a symbolic value [vivisect/symboliks/effects.py](). |
| **Function Call** | `CallFunction` | Represents a branch to a function (FofX) [vivisect/symboliks/effects.py](). |
| **Path Constraint** | `ConstrainPath` | Defines a condition required to take a specific branch [vivisect/symboliks/effects.py](). |

**Sources:** [vivisect/symboliks/translator.py:4-60](), [vivisect/symboliks/effects.py]()

---

## Intel Architecture Support (i386 / amd64)

The `IntelSymbolikTranslator` provides a shared implementation for x86 and x64 architectures, handling complex x86-specific logic like meta-registers and varied addressing modes [vivisect/symboliks/archs/i386.py:36-42]().

### Meta-Register Handling
The translator is "meta-register aware." When a sub-register (e.g., `al`, `ax`, `eax` on `amd64`) is accessed, the translator automatically calculates the necessary bitwise shifts and masks to interact with the underlying native register (e.g., `rax`) [vivisect/symboliks/archs/i386.py:52-98]().

*   **Reading:** `getRegObj` uses `getMetaRegInfo` to extract bits [vivisect/symboliks/archs/i386.py:65-71]().
*   **Writing:** `setRegObj` performs a "read-modify-write" operation by cutting a hole in the current register value using a mask and OR-ing the new value [vivisect/symboliks/archs/i386.py:82-98]().

### Operand Translation
The translator converts `envi` operands into symbolik AST nodes via `getOperObj` [vivisect/symboliks/archs/i386.py:174-191]().
*   **Registers:** Converted to `Var` nodes.
*   **Deref (Memory):** Converted to `Mem` nodes using address calculation logic in `getOperAddrObj` [vivisect/symboliks/archs/i386.py:120-165]().
*   **Immediates:** Converted to `Const` nodes.

### AMD64 Specifics
The `Amd64SymbolikTranslator` extends the Intel base to support:
*   **RIP-Relative Addressing:** Handled in `getOperAddrObj` by calculating `op.va + len(op) + oper.imm` [vivisect/symboliks/archs/amd64.py:91-96]().
*   **64-bit Extensions:** Overrides `setRegObj` to handle the x64 behavior where writing to a 32-bit register (e.g., `eax`) zero-extends to the full 64-bit register (`rax`) [vivisect/symboliks/archs/amd64.py:62-89]().

### Translation Logic Diagram
The following diagram illustrates how a machine instruction is transformed into Symbolik Effects within the Intel translator.

**Intel Opcode Lifting Process**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["MOV EAX, [EBX + 4]"]
    end

    subgraph "Code Entity Space"
        Op["envi.Opcode"]
        Translator["IntelSymbolikTranslator"]
        AddrObj["getOperAddrObj()"]
        MemNode["Mem AST Node"]
        Effect["SetVariable Effect"]

        Op -- "passed to" --> Translator
        Translator -- "1. Calculate Address" --> AddrObj
        AddrObj -- "2. Create" --> MemNode
        MemNode -- "3. Lift to" --> Effect
    end

    Instruction -.-> Op
    Effect -.-> Output["Effect: SetVariable('eax', Mem(Add(Var('ebx'), Const(4))))"]
```
**Sources:** [vivisect/symboliks/archs/i386.py:36-191](), [vivisect/symboliks/archs/amd64.py:54-103]()

---

## Calling Convention Integration

Symboliks integrate with `envi` calling conventions through the `SymbolikCallingConvention` mixin [vivisect/symboliks/callconv.py:57-60](). This allows the symbolic engine to understand how arguments are passed and how the stack is cleaned up without re-implementing architecture-specific calling logic.

### Symbolic Argument Mapping
The `setSymbolikArgs` method maps a list of symbolic arguments (e.g., `arg0`, `arg1`) to their architectural locations (registers or stack offsets) [vivisect/symboliks/callconv.py:86-112]().

*   **Register Args:** `emu.setSymVariable(argloc.name, arg)` [vivisect/symboliks/callconv.py:98-99]().
*   **Stack Args:** `emu.writeSymMemory(argloc + self.align, arg)` [vivisect/symboliks/callconv.py:101-111]().

### Function Returns and Stack Cleanup
The `setSymbolikReturn` method handles the post-call state:
1.  Sets the return register (e.g., `eax`) to the function's symbolic return value [vivisect/symboliks/callconv.py:130-131]().
2.  Adjusts the Stack Pointer (`sp`) based on the calling convention's `deallocateCallSpace` logic (e.g., `stdcall` vs `cdecl`) [vivisect/symboliks/callconv.py:133-138]().

**Calling Convention Data Flow**
```mermaid
graph LR
    subgraph "Calling Convention Components"
        CC["SymbolikCallingConvention"]
        ArgEmu["ArgDefSymEmu"]
        Translator["IntelSymbolikTranslator"]
    end

    subgraph "Emulation State"
        SymEmu["SymbolikFunctionEmulator"]
        Stack["Symbolic Memory (Stack)"]
        Regs["Symbolic Registers"]
    end

    CC -- "uses" --> ArgEmu
    ArgEmu -- "queries" --> Translator
    CC -- "setSymbolikArgs()" --> SymEmu
    SymEmu -- "updates" --> Stack
    SymEmu -- "updates" --> Regs
```
**Sources:** [vivisect/symboliks/callconv.py:4-147](), [vivisect/symboliks/analysis.py:148-180]()

---

## Symbolik Function Emulation

The `SymbolikFunctionEmulator` extends the base symbolic emulator to provide function-level awareness, including stack management and API resolution [vivisect/symboliks/analysis.py:37-41]().

### Stack Context
The emulator tracks a `stackbase` and `stacksize` to differentiate between global memory and local stack variables [vivisect/symboliks/analysis.py:57-73]().
*   `isStackMemory(symvar)`: Determines if a symbolic address falls within the defined stack range [vivisect/symboliks/analysis.py:88-97]().
*   `getStackOffset(symvar)`: Calculates the relative offset from the stack base for identifying function locals [vivisect/symboliks/analysis.py:109-140]().

### Function Call Application
When the emulator encounters a symbolic call effect, `applyFunctionCall` is invoked [vivisect/symboliks/analysis.py:182-190]().
1.  It resolves the function address (`fva`) [vivisect/symboliks/analysis.py:201]().
2.  It retrieves the `CallingConvention` and `ApiContext` from the workspace [vivisect/symboliks/analysis.py:157-164]().
3.  It updates the emulator state to reflect the return value and stack delta defined by the convention [vivisect/symboliks/callconv.py:115-138]().

**Sources:** [vivisect/symboliks/analysis.py:37-207](), [vivisect/symboliks/emulator.py:9-30]()

---

# Page: Symbolik Analysis Context and Path Walking

# Symbolik Analysis Context and Path Walking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [envi/tests/test_memmap.py](envi/tests/test_memmap.py)
- [vivisect/impapi/windows/i386.py](vivisect/impapi/windows/i386.py)
- [vivisect/qt/symboliks.py](vivisect/qt/symboliks.py)
- [vivisect/symboliks/analysis.py](vivisect/symboliks/analysis.py)
- [vivisect/symboliks/archs/amd64.py](vivisect/symboliks/archs/amd64.py)
- [vivisect/symboliks/archs/i386.py](vivisect/symboliks/archs/i386.py)
- [vivisect/symboliks/callconv.py](vivisect/symboliks/callconv.py)
- [vivisect/symboliks/common.py](vivisect/symboliks/common.py)
- [vivisect/symboliks/effects.py](vivisect/symboliks/effects.py)
- [vivisect/symboliks/expression.py](vivisect/symboliks/expression.py)
- [vivisect/symboliks/reducers.py](vivisect/symboliks/reducers.py)
- [vivisect/symboliks/tests/test_analysis.py](vivisect/symboliks/tests/test_analysis.py)
- [vivisect/symboliks/tests/test_archind.py](vivisect/symboliks/tests/test_archind.py)
- [vivisect/symboliks/tests/test_constraints.py](vivisect/symboliks/tests/test_constraints.py)
- [vivisect/symboliks/tests/test_effects.py](vivisect/symboliks/tests/test_effects.py)
- [vivisect/symboliks/tests/test_intel.py](vivisect/symboliks/tests/test_intel.py)
- [vivisect/symboliks/tests/test_reduce.py](vivisect/symboliks/tests/test_reduce.py)
- [vivisect/symboliks/tests/test_walkTree.py](vivisect/symboliks/tests/test_walkTree.py)
- [vivisect/symboliks/translator.py](vivisect/symboliks/translator.py)

</details>



The Symbolik subsystem provides a high-level analysis layer that uses the Abstract Syntax Tree (AST) to perform path-sensitive analysis, constraint solving, and data-flow recovery. This page covers the `SymbolikAnalysisContext`, which orchestrates the translation of code into symbolic effects and the subsequent walking of execution paths to identify function outputs and behaviors.

## SymbolikAnalysisContext

The `SymbolikAnalysisContext` is the primary entry point for performing symbolic analysis on a workspace. It manages the lifecycle of `SymbolikEmulator` instances and provides methods to generate graphs and walk paths.

### Key Responsibilities
*   **Graph Generation**: Converts a function's Control Flow Graph (CFG) into a symbolic representation where edges contain constraints.
*   **Path Walking**: Iterates through possible execution paths, applying constraints to prune unreachable states.
*   **Output Recovery**: Aggregates the side effects (memory writes, register changes) of a function across different paths.

| Function | Description |
| --- | --- |
| `getSymbolikGraph(fva)` | Returns a `SymbolikFunctionGraph` where edges are annotated with `ConstrainPath` effects [vivisect/symboliks/analysis.py:11-16](). |
| `walkSymbolikPaths(fva, ...)` | A generator that yields `(emu, effects)` for every valid path through the function [vivisect/qt/symboliks.py:171](). |
| `getSymbolikOutputs(fva)` | Identifies global writes and return values by emulating all paths [vivisect/symboliks/tests/test_intel.py:162-164](). |

### Data Flow: From CFG to Symbolic Path
The following diagram illustrates how the context bridges the gap between raw disassembly and symbolic execution.

**Symbolik Translation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Function Virtual Address"]
        B["Execution Path"]
        C["Function Result"]
    end

    subgraph "Code Entity Space"
        A --> VW["VivWorkspace.getFunction(fva)"]
        VW --> SC["SymbolikAnalysisContext"]
        SC --> SG["getSymbolikGraph()"]
        SG --> WP["walkSymbolikPaths()"]
        WP --> SE["SymbolikEmulator"]
        SE --> FX["SymbolikEffect (SetVariable, WriteMemory)"]
        FX --> C
    end
    
    style A fill:none
    style B fill:none
    style C fill:none
```
Sources: [vivisect/symboliks/analysis.py:11-16](), [vivisect/symboliks/effects.py:5-9](), [vivisect/qt/symboliks.py:66-68]()

---

## Path Walking and Constraint Pruning

The `walkSymbolikPaths` method uses a `SymbolikEmulator` to track state. As it traverses the `SymbolikFunctionGraph`, it encounters `ConstrainPath` effects on edges.

### Implementation Details
1.  **Constraint Pruning**: If a path encounters a branch, the emulator attempts to `solve()` the constraint. If the constraint is `discrete` and evaluates to `False`, the path is pruned [vivisect/symboliks/common.py:210-231]().
2.  **Path Snapshots**: The context maintains the emulator state at each node. When a branch is taken, the state is cloned to ensure independent analysis of different code paths.
3.  **Loop Handling**: To prevent infinite recursion, `walkSymbolikPaths` accepts a `loopcnt` parameter to limit the number of times a single code block can be visited [vivisect/qt/symboliks.py:165-171]().

### Symbolik Function Emulator
The `SymbolikFunctionEmulator` extends the base emulator to handle function-specific logic like stack frames and calling conventions.

*   **Stack Management**: Uses `setStackBase` to establish a discrete value for the stack pointer (e.g., `esp` or `rsp`), allowing the distinction between "local" memory and "global" memory [vivisect/symboliks/analysis.py:57-73]().
*   **Calling Conventions**: Integrates with `vsym_callconv` to initialize arguments (e.g., `arg0`, `arg1`) and retrieve the symbolic return value via `getFunctionReturn()` [vivisect/symboliks/analysis.py:148-180]().

Sources: [vivisect/symboliks/analysis.py:37-48](), [vivisect/symboliks/analysis.py:109-146](), [vivisect/symboliks/common.py:210-231]()

---

## Symbolik Outputs and Effects

Symbolic analysis results in a sequence of `SymbolikEffect` objects. These represent the "work" done by a function.

| Effect Type | Description |
| --- | --- |
| `SetVariable` | Represents a register update (e.g., `eax = arg0 + 5`) [vivisect/symboliks/effects.py:74-82](). |
| `WriteMemory` | Represents a memory write, tracking both the destination address and the value as AST nodes [vivisect/symboliks/effects.py:163-172](). |
| `CallFunction` | Represents a procedural branch, including the function being called and the symbolic arguments passed [vivisect/symboliks/effects.py:212-227](). |
| `ConstrainPath` | Annotates an edge in the graph with the condition required to take that branch [vivisect/symboliks/effects.py:270-280](). |

**Code Entity Association**
```mermaid
graph LR
    subgraph "SymbolikEffect Classes"
        SV["SetVariable"]
        WM["WriteMemory"]
        CF["CallFunction"]
        CP["ConstrainPath"]
    end

    subgraph "System Concepts"
        SV --- "Register Assignment"
        WM --- "Pointer Dereference / Store"
        CF --- "Subroutine Invocation"
        CP --- "Conditional Branching (JCC)"
    end
```
Sources: [vivisect/symboliks/effects.py:5-227](), [vivisect/symboliks/archs/i386.py:36-44]()

---

## Qt UI: VivSymbolikFuncPane

The Symbolik analysis is exposed in the GUI via the `VivSymbolikFuncPane`. This widget allows users to interactively explore symbolic paths.

### Features
*   **Path Browser**: Uses `VivSymbolikPathsView` to list all discovered paths and their effect counts [vivisect/qt/symboliks.py:26-41]().
*   **Expression Filtering**: Users can enter expressions to find paths that result in specific states or include specific memory addresses [vivisect/qt/symboliks.py:120-150]().
*   **Memory Canvas Integration**: Rendered effects are displayed in a `VQMemoryCanvas`, which supports clicking on addresses to navigate the workspace [vivisect/qt/symboliks.py:86-89]().

### UI Implementation
The pane uses `getSymbolikAnalysisContext` with `consolve=True` to enable the constraint solver during interactive exploration [vivisect/qt/symboliks.py:66](). It parses user-supplied strings into AST nodes using the `SymbolikExpressionParser` [vivisect/qt/symboliks.py:67]().

Sources: [vivisect/qt/symboliks.py:54-101](), [vivisect/qt/symboliks.py:120-171]()

---

# Page: vtrace: Programmatic Debugger Framework

# vtrace: Programmatic Debugger Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.rst](CHANGELOG.rst)
- [envi/expression.py](envi/expression.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vivisect/analysis/generic/switchcase.py](vivisect/analysis/generic/switchcase.py)
- [vtrace/__init__.py](vtrace/__init__.py)
- [vtrace/breakpoints.py](vtrace/breakpoints.py)
- [vtrace/notifiers.py](vtrace/notifiers.py)
- [vtrace/platforms/base.py](vtrace/platforms/base.py)
- [vtrace/platforms/linux.py](vtrace/platforms/linux.py)
- [vtrace/platforms/posix.py](vtrace/platforms/posix.py)
- [vtrace/tests/testbasic.py](vtrace/tests/testbasic.py)
- [vtrace/tests/tests_breakpoints.py](vtrace/tests/tests_breakpoints.py)

</details>



`vtrace` is a multi-platform, programmatic debugging framework written in Python. It provides a unified API for process manipulation, memory access, and event handling across different operating systems. It serves as the instrumentation engine for the `vdb` debugger and can be used independently to create custom analysis tools, fuzzers, or automated tracers.

## Architecture and the Trace Object

The core of `vtrace` is the `Trace` class, which is a complex object built using Python mixins to provide a consistent interface regardless of the underlying platform or architecture [vtrace/__init__.py:105-111]().

### The Trace Class Hierarchy
The `Trace` class inherits from several foundational `envi` and `vtrace` components:
*   **`envi.memory.IMemory`**: Provides the standard memory read/write API [vtrace/__init__.py:105]().
*   **`envi.registers.RegisterContext`**: Manages CPU register state [vtrace/__init__.py:105]().
*   **`envi.symstore.resolver.SymbolResolver`**: Handles symbol resolution and address lookups [vtrace/__init__.py:105]().
*   **`vtrace.platforms.base.TracerBase`**: (Inherited via mixins) Manages internal debugger state such as breakpoints, thread lists, and the event loop [vtrace/platforms/base.py:21-26]().

### Trace Execution Flow
The following diagram illustrates the relationship between the high-level `Trace` API and the internal platform-specific implementations.

**Trace Execution and Event Lifecycle**
```mermaid
graph TD
    subgraph "Public API (Trace)"
        A["execute(cmdline)"] --> B["platformExec(cmdline)"]
        C["attach(pid)"] --> D["platformAttach(pid)"]
        E["stepi()"] --> F["platformStepi()"]
        G["run()"] --> H["_doRun()"]
    end

    subgraph "Internal Engine (TracerBase)"
        H --> I["platformContinue()"]
        I --> J["wait()"]
        J --> K["_doWait()"]
        K --> L["platformWait()"]
        L --> M["platformProcessEvent(event)"]
        M --> N["fireNotifiers(event)"]
    end

    subgraph "Code Entities"
        B -- "Implemented in" --> PLAT_L["vtrace/platforms/linux.py"]
        B -- "Implemented in" --> PLAT_W["vtrace/platforms/win32.py"]
        N -- "Calls" --> NOTIF["vtrace/notifiers.py:Notifier.notify"]
    end
```
Sources: [vtrace/__init__.py:179-190](), [vtrace/platforms/base.py:131-181](), [vtrace/notifiers.py:39-49]()

---

## Core Components

The framework is divided into several functional areas that manage the lifecycle of a debugged process.

### Trace API and Notifiers
The API allows for fine-grained control of the target. Events (such as library loads, thread creation, or breakpoints) are broadcast to registered `Notifier` objects via the `NOTIFY_*` system [vtrace/notifiers.py:4-12]().
*   **Modes**: `vtrace` supports various operational modes like `RunForever`, `NonBlocking`, and `ThreadProxy` [vtrace/__init__.py:130-135]().
*   **Breakpoints**: Objects that encapsulate the logic of halting execution. Types include `OneTimeBreak`, `HookBreakpoint`, and `StopRunForeverBreak` [vtrace/breakpoints.py:16-23, 183-199]().

For details, see [vtrace Core: Trace API, Breakpoints, and Notifiers](#5.1).

### Platform Support
`vtrace` abstracts platform-specific debugging primitives (like `ptrace` on Linux or `DEBUG_EVENT` loops on Windows) into the unified `Trace` interface.
*   **Linux**: Uses `ptrace` and `/proc/<pid>/mem` for high-performance memory access [vtrace/platforms/linux.py:34-45, 52-69]().
*   **Windows**: Leverages `kernel32.dll` debugging APIs and `dbghelp.dll` for symbol management.
*   **POSIX**: Provides common logic for signal handling (`SIGTRAP`, `SIGSTOP`) and ELF parsing [vtrace/platforms/posix.py:25-30, 134-140]().

For details, see [Platform Implementations: Linux, Windows, and macOS](#5.2).

---

## vdb: The Interactive Debugger

`vdb` is the primary command-line application built on top of the `vtrace` framework. It extends the `envi.cli.EnviMutableCli` to provide a GDB-like experience with features tailored for reverse engineering [vdb/__init__.py:175-180]().

**vdb System Integration**
```mermaid
graph LR
    subgraph "vdb Console"
        VDB_CLI["vdb.Vdb"] -- "commands" --> VDB_CMD["do_stepi / do_go / do_bp"]
    end

    subgraph "Proxy Layer"
        VDB_CMD -- "proxies to" --> VDB_TRACE["vdb.VdbTrace"]
        VDB_TRACE -- "wraps" --> VT_TRACE["vtrace.Trace"]
    end

    subgraph "Data Storage"
        VT_TRACE -- "stores in" --> VDB_META["Trace.metadata"]
        VDB_CLI -- "configures" --> VDB_CFG["envi.config.EnviConfig"]
    end
```
Sources: [vdb/__init__.py:83-88, 175-185, 225-226]()

Key features of `vdb` include:
*   **Runcache**: A mechanism for persisting debugger state across sessions [vdb/__init__.py:199]().
*   **Stalker**: A code coverage and flow tracking tool [vdb/__init__.py:24]().
*   **Extensions**: A plugin system for adding custom commands and UI elements [vdb/__init__.py:25, 186]().

For details, see [vdb: Interactive Debugger](#5.3).

---

## Related Subsystems

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **Snapshots** | Saving and restoring the state of a `Trace` object. | [vtrace/snapshot.py]() |
| **Watchpoints** | Hardware or software-based memory access breakpoints. | [vtrace/watchpoints.py]() |
| **RMI** | Remote Method Invocation for debugging over a network. | [vtrace/rmi.py]() |
| **Util** | Helper functions for process enumeration and platform detection. | [vtrace/util.py]() |

Sources: [vtrace/__init__.py:80-84]()

---

# Page: vtrace Core: Trace API, Breakpoints, and Notifiers

# vtrace Core: Trace API, Breakpoints, and Notifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/expression.py](envi/expression.py)
- [envi/pagelookup.py](envi/pagelookup.py)
- [envi/qt/memwrite.py](envi/qt/memwrite.py)
- [envi/tests/test_emu_lockstep.py](envi/tests/test_emu_lockstep.py)
- [envi/tests/test_symstore.py](envi/tests/test_symstore.py)
- [vdb/stalker/__init__.py](vdb/stalker/__init__.py)
- [vivisect/analysis/generic/switchcase.py](vivisect/analysis/generic/switchcase.py)
- [vtrace/__init__.py](vtrace/__init__.py)
- [vtrace/breakpoints.py](vtrace/breakpoints.py)
- [vtrace/notifiers.py](vtrace/notifiers.py)
- [vtrace/platforms/base.py](vtrace/platforms/base.py)
- [vtrace/platforms/linux.py](vtrace/platforms/linux.py)
- [vtrace/platforms/posix.py](vtrace/platforms/posix.py)
- [vtrace/snapshot.py](vtrace/snapshot.py)
- [vtrace/tests/__init__.py](vtrace/tests/__init__.py)
- [vtrace/tests/testbasic.py](vtrace/tests/testbasic.py)
- [vtrace/tests/tests_breakpoints.py](vtrace/tests/tests_breakpoints.py)
- [vtrace/tests/tests_envitools.py](vtrace/tests/tests_envitools.py)
- [vtrace/tests/testthread.py](vtrace/tests/testthread.py)
- [vtrace/tests/testwritemem.py](vtrace/tests/testwritemem.py)
- [vtrace/util.py](vtrace/util.py)

</details>



The `vtrace` core provides a programmatic, platform-agnostic debugging framework. It abstracts the complexities of operating system debugging APIs (like `ptrace` on Linux or `DEBUG_EVENT` loops on Windows) into a unified `Trace` object. The core logic handles the execution lifecycle, breakpoint management, and an event-driven notification system.

## The Trace API

The `Trace` class is the central entity in `vtrace`. It inherits from `envi.memory.IMemory`, `envi.registers.RegisterContext`, and `envi.symstore.resolver.SymbolResolver`, providing a single object capable of memory manipulation, register access, and symbol resolution [vtrace/__init__.py:105-111]().

### Key Execution Methods
*   **`execute(cmdline)`**: Starts a new process using the provided command line and attaches the debugger [vtrace/__init__.py:179-190]().
*   **`attach(pid)`**: Attaches to an existing process by its Process ID [vtrace/__init__.py:221-228]().
*   **`stepi()`**: Executes a single instruction. It can be configured via "FastStep" mode to suppress notification events for performance [vtrace/__init__.py:134-135]().
*   **`run()`**: Resumes execution of the target. If "RunForever" mode is enabled, it will continue through most exceptions until explicitly stopped [vtrace/__init__.py:130-133]().
*   **`wait()`**: Blocks until an event occurs in the target. In "NonBlocking" mode, it spawns a background thread to wait [vtrace/platforms/base.py:157-168]().

### Memory and Registers
Because `Trace` implements `IMemory`, it provides standard methods like `readMemory(va, size)` and `writeMemory(va, bytes)`. Platform-specific mixins (e.g., `LinuxMixin`) implement the low-level transport for these calls (e.g., reading from `/proc/<pid>/mem`) [vtrace/platforms/linux.py:30753-30760]().

**Sources:** [vtrace/__init__.py:105-228](), [vtrace/platforms/base.py:157-181](), [vtrace/platforms/linux.py:34-45]()

## TracerBase and the Execution Lifecycle

`TracerBase` (defined in `vtrace/platforms/base.py`) manages the internal state of the debugger, including the breakpoint database, thread cache, and the event loop [vtrace/platforms/base.py:21-88]().

### Internal Event Loop
The execution flow is governed by `_doWait` and `_doRun`. When a target is resumed, the tracer enters a loop that waits for OS signals, processes them, and decides whether to resume based on "RunForever" settings or pending breakpoints.

#### Execution Flow Diagram
"This diagram illustrates the transition from a running state to an event-handling state within the `TracerBase` logic."

```mermaid
graph TD
    subgraph "Execution Loop"
        RUN["_doRun()"] --> PC["platformContinue()"]
        PC --> WAIT["wait() / _doWait()"]
        WAIT --> PW["platformWait()"]
        PW --> PPE["platformProcessEvent(event)"]
        PPE --> SRA{"shouldRunAgain()"}
        SRA -- "True" --> RUN
        SRA -- "False" --> STOP["Target Suspended"]
    end

    subgraph "Event Processing"
        PPE --> BPK{"Is Breakpoint?"}
        BPK -- "Yes" --> CBP["_checkForBreakpoint()"]
        CBP --> FN["fireNotifiers(NOTIFY_BREAK)"]
    end
```
**Sources:** [vtrace/platforms/base.py:131-181](), [vtrace/platforms/posix.py:73-98]()

## Breakpoint Lifecycle

Breakpoints in `vtrace` are platform-independent objects. The `Breakpoint` class uses the `Trace` object's architecture-specific methods to inject break instructions (e.g., `INT3` on x86) [vtrace/breakpoints.py:16-23]().

### Breakpoint Types
| Class | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `Breakpoint` | Base class for all breaks. | Uses `archActivBreakpoint` [vtrace/breakpoints.py:74-79](). |
| `OneTimeBreak` | Self-removing breakpoint. | Calls `removeBreakpoint` in `notify()` [vtrace/breakpoints.py:183-192](). |
| `StopAndRemoveBreak` | Stops "RunForever" and removes itself. | Disables `RunForever` mode [vtrace/breakpoints.py:204-210](). |
| `HookBreakpoint` | Executes Python code without stopping. | Sets `fastbreak = True` [vtrace/breakpoints.py:228-240](). |

### Address Resolution
Breakpoints can be initialized with an expression (e.g., `kernel32.CreateFileW`). These are "Deferred" breakpoints.
1.  **Creation**: `addBreakByExpr(expression)` creates a `Breakpoint` with `address=None` [vtrace/breakpoints.py:98-109]().
2.  **Resolution**: When a library is loaded (`NOTIFY_LOAD_LIBRARY`), `_updateBreakAddresses()` is called.
3.  **Activation**: Once `resolveAddress(trace)` succeeds, the breakpoint is written to memory [vtrace/breakpoints.py:92-115]().

**Sources:** [vtrace/breakpoints.py:16-240](), [vtrace/platforms/base.py:206-215]()

## The Notifier System

`vtrace` uses an asynchronous event system. Objects interested in debugger events inherit from `vtrace.Notifier` and register with a `Trace` instance [vtrace/notifiers.py:23-49]().

### Event Constants
Events are defined as `NOTIFY_*` integers in `vtrace/const.py` (imported into `vtrace/__init__.py`):
*   `NOTIFY_BREAK`: Hit a breakpoint.
*   `NOTIFY_STEP`: Completed a single step.
*   `NOTIFY_LOAD_LIBRARY`: A new shared object/DLL was mapped.
*   `NOTIFY_SIGNAL`: A native OS signal/exception occurred.
*   `NOTIFY_EXIT`: The process terminated.

### Implementation: DistributedNotifier
The `DistributedNotifier` allows multiple notifiers to be grouped and manages remote callback proxies when using `cobra` for remote debugging [vtrace/notifiers.py:92-139]().

#### Notifier Data Flow
"Mapping of code entities involved in the event notification pipeline."

```mermaid
graph LR
    subgraph "Code Entity Space"
        TB["TracerBase"] -- "calls" --> FN["fireNotifiers(event)"]
        FN -- "iterates" --> NR["self.notifiers[event]"]
        NR -- "invokes" --> N_NOTIFY["Notifier.handleEvent()"]
        N_NOTIFY --> CUSTOM["CustomNotifier.notify()"]
    end

    subgraph "Natural Language Events"
        E1["'Library Loaded'"] --> TB
        E2["'Breakpoint Hit'"] --> TB
        E3["'Thread Created'"] --> TB
    end
```
**Sources:** [vtrace/notifiers.py:39-139](), [vtrace/__init__.py:81-84](), [vtrace/platforms/base.py:182-195]()

## Expression Evaluation in vtrace

`vtrace` integrates `envi.expression` to allow users to use symbols and memory-relative math in debugger commands. `VtraceExpressionLocals` (extending `MemoryExpressionLocals`) provides functions like `poi(addr)` (pointer at address) and `sym("name")` to the evaluator [envi/expression.py:80-143]().

**Sources:** [envi/expression.py:80-143](), [vtrace/breakpoints.py:161-168]()

---

# Page: Platform Implementations: Linux, Windows, and macOS

# Platform Implementations: Linux, Windows, and macOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/expression.py](envi/expression.py)
- [vivisect/analysis/generic/switchcase.py](vivisect/analysis/generic/switchcase.py)
- [vstruct/builder.py](vstruct/builder.py)
- [vstruct/cparse.py](vstruct/cparse.py)
- [vstruct/defs/dns.py](vstruct/defs/dns.py)
- [vstruct/defs/inet.py](vstruct/defs/inet.py)
- [vstruct/defs/pcap.py](vstruct/defs/pcap.py)
- [vstruct/defs/win32.py](vstruct/defs/win32.py)
- [vstruct/tests/test_builder.py](vstruct/tests/test_builder.py)
- [vtrace/__init__.py](vtrace/__init__.py)
- [vtrace/archs/i386.py](vtrace/archs/i386.py)
- [vtrace/breakpoints.py](vtrace/breakpoints.py)
- [vtrace/notifiers.py](vtrace/notifiers.py)
- [vtrace/platforms/base.py](vtrace/platforms/base.py)
- [vtrace/platforms/linux.py](vtrace/platforms/linux.py)
- [vtrace/platforms/posix.py](vtrace/platforms/posix.py)
- [vtrace/platforms/win32.py](vtrace/platforms/win32.py)
- [vtrace/platforms/windll/__init__.py](vtrace/platforms/windll/__init__.py)
- [vtrace/platforms/windll/amd64/__init__.py](vtrace/platforms/windll/amd64/__init__.py)
- [vtrace/platforms/windll/i386/__init__.py](vtrace/platforms/windll/i386/__init__.py)
- [vtrace/tests/testbasic.py](vtrace/tests/testbasic.py)
- [vtrace/tests/tests_breakpoints.py](vtrace/tests/tests_breakpoints.py)

</details>



This page covers the low-level platform-specific implementations of the `vtrace` debugging framework. It describes how Vivisect abstracts OS-specific debugging APIs (like `ptrace` on Linux and `Win32` debug events on Windows) into a unified `Trace` object.

## Linux Implementation

The Linux implementation primarily relies on the `ptrace` system call and the `/proc` filesystem. It is implemented in `vtrace/platforms/linux.py`.

### Ptrace and /Proc Integration
Vivisect uses a hybrid approach for performance:
*   **Control**: System calls like `PT_ATTACH`, `PT_CONTINUE`, and `PT_STEP` are used for process control [vtrace/platforms/posix.py:181-190]().
*   **Memory Optimization**: While `ptrace` provides `PT_READ_D` and `PT_WRITE_D`, Vivisect optimizes memory access by opening `/proc/<pid>/mem`. This allows for large block reads/writes using standard `lseek64`/`read` calls instead of word-at-a-time ptrace calls [vtrace/platforms/linux.py:39-44]().
*   **Registers**: Platform-specific structures like `user_regs_i386` [vtrace/platforms/linux.py:162-187]() and `user_regs_arm` [vtrace/platforms/linux.py:101-121]() are used to map thread contexts via `PT_GETREGS`.

### ARM Single-Step Emulation
Linux on ARM does not always provide hardware single-stepping. Vivisect handles this by implementing software single-step emulation within the `LinuxArmTrace` class, which calculates the next potential instruction addresses and places temporary breakpoints.

### ELF Symbol Loading
The `ElfMixin` in `vtrace/platforms/posix.py` handles the extraction of symbols from ELF binaries. It maps `STT_FUNC` and `STT_SECTION` types to `e_resolv.FunctionSymbol` and `e_resolv.SectionSymbol` respectively [vtrace/platforms/posix.py:141-177]().

**Linux Trace Data Flow**
The following diagram shows how Linux-specific entities map to `vtrace` code.

```mermaid
graph TD
    subgraph "OS Space (Linux)"
        PTRACE["ptrace() syscall"]
        PROCMEM["/proc/pid/mem"]
        SIGTRAP["SIGTRAP / SIGSTOP"]
    end

    subgraph "Code Entity Space (vtrace/platforms/linux.py)"
        LinuxTrace["class LinuxTrace"]
        PtraceMixin["class PtraceMixin"]
        LinuxMem["_proc_mem_fd"]
    end

    PtraceMixin -->|calls| PTRACE
    LinuxTrace -->|reads| LinuxMem
    LinuxMem -->|maps to| PROCMEM
    PtraceMixin -->|handles| SIGTRAP
    LinuxTrace -->|inherits| PtraceMixin
```
Sources: [vtrace/platforms/linux.py:1-70](), [vtrace/platforms/posix.py:25-133]().

---

## Windows Implementation

The Windows implementation is found in `vtrace/platforms/win32.py`. It wraps the Win32 Debugging API and utilizes `dbghelp.dll` for advanced symbol handling.

### Win32 Debugging API
The core loop centers around `WaitForDebugEvent` and `ContinueDebugEvent`. The `Win32Trace` class processes several key events:
*   **EXCEPTION_DEBUG_EVENT**: Maps Windows exceptions (e.g., `0xC0000005` for Access Violation) to vtrace signals [vtrace/platforms/win32.py:138-140]().
*   **LOAD_DLL_DEBUG_EVENT**: Triggers symbol loading for the newly mapped module [vtrace/platforms/win32.py:70]().
*   **CREATE_PROCESS_DEBUG_EVENT**: Initializes the primary thread context and base address tracking [vtrace/platforms/win32.py:67]().

### Symbol Handling (PDB and DbgHelp)
Vivisect integrates with `dbghelp.dll` to support PDB symbols. It uses `SymInitialize` and `SymEnumerator` to populate the `SymbolResolver`. It also supports JIT debugging by registering as a post-mortem debugger via registry keys.

### Data Structures
Windows-specific structures are defined using `ctypes` to match the OS layout, such as `CONTEXT` records for i386 and AMD64 [vtrace/platforms/win32.py:163-175]().

**Windows Trace Entity Mapping**
This diagram bridges Win32 API concepts to the internal `vtrace` implementation.

```mermaid
graph LR
    subgraph "OS Space (Windows)"
        DEBUG_EVENT["DEBUG_EVENT Structure"]
        KERNEL32["kernel32.dll (ContinueDebugEvent)"]
        DBGHELP["dbghelp.dll (SymLoadModule)"]
    end

    subgraph "Code Entity Space (vtrace/platforms/win32.py)"
        Win32Trace["class Win32Trace"]
        Win32Mixin["class Win32Mixin"]
        ContextStruct["class CONTEXT"]
    end

    Win32Mixin -->|parses| DEBUG_EVENT
    Win32Trace -->|calls| KERNEL32
    Win32Trace -->|loads symbols via| DBGHELP
    Win32Trace -->|uses| ContextStruct
```
Sources: [vtrace/platforms/win32.py:46-112](), [vtrace/platforms/win32.py:162-200]().

---

## POSIX and Shared Library Loading

Both Linux and macOS (and other BSDs) share common logic via `vtrace/platforms/posix.py`.

### PosixMixin
The `PosixMixin` class provides a unified interface for signal-based process control [vtrace/platforms/posix.py:25-32]().
*   **`platformWait()`**: Uses `os.waitpid` to capture process transitions [vtrace/platforms/posix.py:53-54]().
*   **`handlePosixSignal()`**: Translates POSIX signals into `vtrace` events. For example, `SIGTRAP` is analyzed to determine if it was a software breakpoint, a hardware watchpoint, or a single-step completion [vtrace/platforms/posix.py:99-132]().

### Shared Library Hooks
On POSIX systems, Vivisect implements a `_LibraryLoadHook` to detect when shared objects are mapped into the process space. This is critical for resolving symbols in Position Independent Code (PIC) and applying relocations to the `SymbolResolver` [vtrace/platforms/posix.py:67-71]().

| Feature | Linux Implementation | Windows Implementation |
| :--- | :--- | :--- |
| **Primary API** | `ptrace` [vtrace/platforms/posix.py:192]() | `WaitForDebugEvent` [vtrace/platforms/win32.py:64]() |
| **Memory Access** | `/proc/<pid>/mem` [vtrace/platforms/linux.py:39]() | `ReadProcessMemory` [vtrace/platforms/win32.py:38]() |
| **Symbol Format** | ELF [vtrace/platforms/posix.py:134]() | PE / PDB [vtrace/platforms/win32.py:13]() |
| **Breakpoint** | `0xCC` (i386) / Arch-specific | `0xCC` (i386) / Arch-specific |

Sources: [vtrace/platforms/posix.py:1-133](), [vtrace/platforms/linux.py:1-60](), [vtrace/platforms/win32.py:1-200]().

---

# Page: vdb: Interactive Debugger

# vdb: Interactive Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.circleci/config.yml](.circleci/config.yml)
- [CHANGELOG.rst](CHANGELOG.rst)
- [MIGRATING.md](MIGRATING.md)
- [PE/carve.py](PE/carve.py)
- [cobra/dcode.py](cobra/dcode.py)
- [cobra/tests/testbasic.py](cobra/tests/testbasic.py)
- [cobra/tests/testdcode.py](cobra/tests/testdcode.py)
- [cobra/tools/burnapp.py](cobra/tools/burnapp.py)
- [envi/archs/__init__.py](envi/archs/__init__.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vdb/ext/execsc.py](vdb/ext/execsc.py)
- [vdb/extensions/__init__.py](vdb/extensions/__init__.py)
- [vdb/recon/__init__.py](vdb/recon/__init__.py)
- [vdb/recon/sniper.py](vdb/recon/sniper.py)
- [vdb/tests/testrecon.py](vdb/tests/testrecon.py)
- [vdb/vdbbin.py](vdb/vdbbin.py)
- [vivisect/extensions/__init__.py](vivisect/extensions/__init__.py)

</details>



The `vdb` package provides a high-level interactive debugger built on top of the `vtrace` framework. It implements a Command Line Interface (CLI) that extends `envi.cli.EnviMutableCli`, allowing for programmatic and manual control of debug targets across multiple platforms and architectures [vdb/__init__.py:175-180]().

## The Vdb Class

The `Vdb` class is the primary entry point for debugger functionality. It inherits from `EnviMutableCli` for command processing, `vtrace.notifiers.Notifier` for event handling, and `vtrace.util.TraceManager` for managing active debug traces [vdb/__init__.py:175-184]().

### Initialization and Configuration
Upon initialization, `Vdb` sets up its internal state, including:
*   **Architecture Module**: Resolved via `envi.getArchModule` based on the trace metadata [vdb/__init__.py:192-193]().
*   **Trace Management**: It manages a `vtrace` object, defaulting to the local platform's trace if none is provided [vdb/__init__.py:189-191]().
*   **Config System**: Loads settings from `~/.vdb/vdb.json`, including aliases for common commands like `stepi` (F1) and `go` (F5) [vdb/__init__.py:117-140, 225-226]().
*   **VdbTrace Proxy**: It wraps the trace in a `VdbTrace` object, which provides persistent references and handles on-demand resolution of the active trace [vdb/__init__.py:83-88, 232]().

### Data Flow: CLI to Trace
The following diagram illustrates how a user command flows through the `Vdb` system to affect a target process.

**Vdb Command Execution Flow**
```mermaid
graph TD
    User["User Input"] --> CLI["EnviMutableCli.onecmd()"]
    CLI --> Dispatch["Vdb.do_<command>()"]
    Dispatch --> Proxy["VdbTrace (Proxy)"]
    Proxy --> Trace["vtrace.Trace Instance"]
    Trace --> OS["Operating System / Ptrace / Win32"]
    OS --> Target["Target Process"]
    
    Target -- "Event" --> Notifier["vtrace.notifiers.Notifier"]
    Notifier -- "NOTIFY_ALL" --> VdbHandle["Vdb.notify()"]
    VdbHandle --> Render["Vdb.vprint() / Canvas"]
```
Sources: [vdb/__init__.py:83-113](), [vdb/__init__.py:175-218](), [vdb/__init__.py:232-233]()

## Key CLI Commands

`Vdb` implements several core debugger commands as `do_` methods:

| Command | Implementation | Description |
| :--- | :--- | :--- |
| `attach` | `do_attach` | Attaches to a process by PID or name [vdb/vdbbin.py:153]() |
| `exec` | `trace.execute` | Starts a new process for debugging [vdb/vdbbin.py:156]() |
| `stepi` | `do_stepi` | Executes a single instruction. Can be configured as `stepo` (step-over) [vdb/__init__.py:134](), [CHANGELOG.rst:146-147]() |
| `bp` | `do_bp` | Sets a breakpoint using `vtrace` breakpoint objects [vdb/__init__.py:195]() |
| `go` | `do_go` | Resumes execution of the target [vdb/__init__.py:135-136]() |

## VdbTrace Proxy
The `VdbTrace` class acts as a persistent wrapper around the underlying `vtrace.Trace` instance [vdb/__init__.py:83-88](). This is critical because `vtrace` instances may be replaced (e.g., during a re-exec), but UI components or scripts need a stable reference. It uses `__getattr__` to proxy calls directly to the active trace object managed by the `Vdb` instance [vdb/__init__.py:111-112]().

## RunCache and FastStep
`Vdb` maintains a `runcache` to optimize execution patterns [vdb/__init__.py:199]().
*   **FastStep**: Leveraged during high-frequency stepping operations.
*   **OneTimeBreak**: Used for temporary breakpoints that remove themselves after being hit, such as the `BreakOnEntry` logic which targets the `__entry` symbol of the main executable [vdb/__init__.py:69-81]().

## Extension System
Vdb features a robust extension system that allows platform-specific or architecture-specific commands to be loaded dynamically [vdb/extensions/__init__.py:1-4]().

1.  **Platform/Arch Extensions**: Automatically loads modules from `vdb.extensions.<platform>` and `vdb.extensions.<arch>` [vdb/extensions/__init__.py:21-30]().
2.  **External Extensions**: Searches the `VDB_EXT_PATH` environment variable for `.py` files containing a `vdbExtension(vdb, trace)` function [vdb/extensions/__init__.py:32-70]().
3.  **Validation**: Extensions are validated during the load process to ensure they implement the required interface [CHANGELOG.rst:86-87]().

## Recon Subsystem
The Recon subsystem is used for monitoring library calls and identifying potentially dangerous calling mechanisms [vdb/recon/__init__.py:1-4]().

*   **ReconBreak**: A specialized `vtrace.Breakpoint` that captures function arguments based on a format string (e.g., 'A' for ASCII, 'P' for Pointer) [vdb/recon/__init__.py:8-14, 101-104]().
*   **Calling Convention Detection**: Automatically detects the calling convention (e.g., `stdcall`, `cdecl`, `msx64call`) based on the platform and architecture to correctly extract arguments from the stack or registers [vdb/recon/__init__.py:20-24, 85-89]().
*   **Sniper**: Provides specialized breakpoints like `SniperDynArgBreak` to detect if an API is called with a dynamic (writable) pointer, often indicating heap-based buffers [vdb/recon/sniper.py:22-43]().

**Recon Data Entity Mapping**
```mermaid
classDiagram
    class Vdb {
        +VdbTrace trace
        +dict runcache
    }
    class ReconBreak {
        +str symname
        +str reconfmt
        +notify(event, trace)
    }
    class SniperDynArgBreak {
        +int argidx
        +notify(event, trace)
    }
    Vdb --> VdbTrace : manages
    VdbTrace ..> ReconBreak : adds to trace
    ReconBreak <|-- SniperDynArgBreak : inherits
    ReconBreak : uses detect_cc()
    ReconBreak : uses reprargs()
```
Sources: [vdb/__init__.py:175-232](), [vdb/recon/__init__.py:78-104](), [vdb/recon/sniper.py:22-29]()

## Stalker Coverage Tool
The `vdb.stalker` module (referenced in [vdb/__init__.py:24]()) provides code coverage and flow tracking capabilities. It integrates with the debugger to log execution paths, which is often used for identifying "dark code" or performing differential debugging via the `difftracks` mechanism [vdb/__init__.py:197]().

## Entry Point: vdbbin
The `vdbbin` script provides the primary CLI entry point [vdb/vdbbin.py:54-61](). It supports:
*   **Target Selection**: Standard OS debugging or special targets like `vmware32` (GDB stub) [vdb/vdbbin.py:17-43, 116]().
*   **Snapshot Loading**: Loading `vtrace` snapshot files for offline analysis [vdb/vdbbin.py:111-113]().
*   **GUI Mode**: Launching the Qt-based interface via the `-Q` flag [vdb/vdbbin.py:141-147]().
*   **JIT Debugging**: Handling Windows Just-In-Time debugging events via the `-e` flag [vdb/vdbbin.py:120, 158-159]().

Sources: [vdb/__init__.py:1-238](), [vdb/vdbbin.py:1-179](), [vdb/extensions/__init__.py:1-75](), [vdb/recon/__init__.py:1-150](), [vdb/recon/sniper.py:1-80](), [CHANGELOG.rst:146-147]()

---

# Page: GUI Layer: Qt Interface

# GUI Layer: Qt Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/qt/config.py](envi/qt/config.py)
- [envi/qt/html.py](envi/qt/html.py)
- [envi/qt/memcanvas.py](envi/qt/memcanvas.py)
- [envi/qt/memdump.py](envi/qt/memdump.py)
- [envi/qt/memory.py](envi/qt/memory.py)
- [envi/qt/memorymap.py](envi/qt/memorymap.py)
- [envi/qt/memsearch.py](envi/qt/memsearch.py)
- [vdb/qt/base.py](vdb/qt/base.py)
- [vdb/qt/main.py](vdb/qt/main.py)
- [vdb/qt/memory.py](vdb/qt/memory.py)
- [vdb/qt/memwrite.py](vdb/qt/memwrite.py)
- [vivisect/qt/ctxmenu.py](vivisect/qt/ctxmenu.py)
- [vivisect/qt/funcgraph.py](vivisect/qt/funcgraph.py)
- [vivisect/qt/main.py](vivisect/qt/main.py)
- [vivisect/qt/memory.py](vivisect/qt/memory.py)
- [vivisect/qt/remote.py](vivisect/qt/remote.py)
- [vtrace/qt.py](vtrace/qt.py)

</details>



The Vivisect GUI layer provides a rich, multi-window environment for binary analysis and debugging. Built on top of the **PyQt5** framework, it leverages a hybrid rendering approach where high-performance memory and graph visualizations are rendered via an asynchronous pipeline into a **QtWebEngine**-based canvas using HTML5 and JavaScript.

## Core Architecture

The GUI is structured into three primary layers:
1.  **VQVivMainWindow**: The top-level workspace container that manages dock widgets, menus, and event distribution [vivisect/qt/main.py:43-47]().
2.  **Memory Canvas Pipeline**: A specialized rendering engine (`VQMemoryCanvas`) that translates memory bytes and analysis metadata into interactive HTML/JS [envi/qt/memcanvas.py:31-35]().
3.  **vqt Toolkit**: A suite of utility classes and decorators that simplify asynchronous GUI programming in Qt [vqt/main.py:31]().

### System Component Relationship
The following diagram illustrates how the Qt GUI components bridge the gap between the underlying analysis engine and the user interface.

**GUI to Code Entity Map**
```mermaid
graph TD
    subgraph "User Interface Space"
        MW["VQVivMainWindow (Main Window)"]
        FV["VQVivFuncgraphView (Graph)"]
        MV["VQVivMemoryView (Hex/Disasm)"]
        CLI["VQCli (Command Line)"]
    end

    subgraph "Code Entity Space"
        VW["VivWorkspace (vivisect.base)"]
        VEC["VivEventCore (vivisect.base)"]
        ED["VivEventDist (vivisect.base)"]
        MC["VQMemoryCanvas (envi.qt.memcanvas)"]
        DD["DynadagLayout (visgraph.layouts.dynadag)"]
    end

    MW -- "distributes events" --> ED
    ED -- "updates" --> VW
    FV -- "uses" --> DD
    FV -- "inherits" --> VEC
    MV -- "renders via" --> MC
    MC -- "reads from" --> VW
    CLI -- "executes on" --> VW
```
Sources: [vivisect/qt/main.py:43-56](), [vivisect/qt/funcgraph.py:191-205](), [envi/qt/memcanvas.py:31-35]()

---

## VQVivMainWindow: The Workspace Hub

`VQVivMainWindow` serves as the central coordinator for a Vivisect session. It inherits from `VivEventDist`, allowing it to receive workspace events and proxy them to various sub-views [vivisect/qt/main.py:43-55]().

*   **Dock Management**: All views (Exports, Functions, Memory, etc.) are managed as `QDockWidget` instances, allowing for highly customizable layouts [vivisect/qt/main.py:66-75]().
*   **Event Routing**: The main window intercepts workspace events and uses signals like `vivMemColorSignal` to update the visual state of all open canvases [vivisect/qt/main.py:47-48]().
*   **Collaborative Sessions**: It provides interfaces for connecting to a `VivServer` or sharing the current workspace with peers [vivisect/qt/main.py:81-83]().

For details on window management and context menus, see [Vivisect Qt GUI: Main Window, Views, and Context Menus](#6.1).

---

## The Async Rendering Pipeline

Vivisect uses a unique "Memory Canvas" system to handle the display of large amounts of data without locking the UI thread.

### VQMemoryCanvas
The `VQMemoryCanvas` class (inheriting from `envi.memcanvas.MemoryCanvas` and `QWebEngineView`) acts as a bridge between Python analysis and the browser-based display [envi/qt/memcanvas.py:31-35]().

*   **HTML Templates**: It uses a standard CSS/HTML template to define colors for mnemonics, registers, and addresses [envi/qt/html.py:6-88]().
*   **JavaScript Bridge**: A `QWebChannel` named `vnav` allows JavaScript in the canvas to call back into Python for navigation and selection [envi/qt/memcanvas.py:52-54]().
*   **Asynchronous Rendering**: Methods like `_beginRenderMemory` and `_endRenderMemory` batch HTML updates and inject them into the DOM via `runJavaScript` [envi/qt/memcanvas.py:128-134]().

**Memory Rendering Pipeline**
```mermaid
sequenceDiagram
    participant V as View (Python)
    participant C as VQMemoryCanvas (Python)
    participant JS as QtWebEngine (JS)
    participant DOM as HTML DOM

    V->>C: renderMemory(va, size)
    C->>C: _beginRenderMemory()
    C->>C: render bytes to HTML string
    C->>C: _endRenderMemory()
    C->>JS: runJavaScript("update_node_html(...)")
    JS->>DOM: Update #memcanvas
    DOM-->>JS: User clicks Address
    JS->>C: vnav._jsSetCurVa(va)
    C->>V: navCallback(va)
```
Sources: [envi/qt/memcanvas.py:76-93](), [envi/qt/memcanvas.py:128-134](), [envi/qt/html.py:117-121]()

---

## Specialized Views

### VQVivFuncgraphView
This view provides the interactive function graph. It utilizes the `visgraph` library and the `DynadagLayout` algorithm to calculate node positions [vivisect/qt/funcgraph.py:18-24]().
*   **Async Dynadag**: Layout calculation is performed in a background thread to prevent UI hangs.
*   **Interactive Elements**: Supports zooming (Shift+Wheel) and panning (Shift+Drag) by manipulating the underlying WebEngine page [vivisect/qt/funcgraph.py:65-97]().

### Vdb Qt GUI
The debugger interface (`VdbWindow`) extends the standard Vivisect GUI to include real-time process state, such as register lists and thread trees [vdb/qt/main.py:183-196]().
*   **VQTraceNotifier**: A mixin that allows widgets to automatically refresh when the debugged process hits a breakpoint or exits [vtrace/qt.py:22-32]().

For details on the debugger-specific widgets, see [vdb Qt GUI: Debugger Interface](#6.3).

---

## vqt: The Widget Toolkit

The `vqt` package is a foundational utility layer used by Vivisect, VDB, and other sub-projects. It provides:
*   **Thread Decorators**: `@idlethread` (run on GUI thread) and `@workthread` (run on background thread) to simplify concurrency [vqt/main.py:31]().
*   **VQTreeView**: A simplified wrapper for `QTreeView` and `QAbstractItemModel` for displaying structured analysis data [vqt/tree.py]().
*   **HotKeyMixin**: Manages keyboard shortcuts across different widgets [vqt/hotkeys.py]().

For details on these utilities, see [vqt: Qt Widget Toolkit and Utilities](#6.2).

Sources: [vivisect/qt/main.py:43-56](), [vivisect/qt/funcgraph.py:191-205](), [envi/qt/memcanvas.py:31-35](), [vtrace/qt.py:22-32](), [envi/qt/html.py:6-88]()

---

# Page: Vivisect Qt GUI: Main Window, Views, and Context Menus

# Vivisect Qt GUI: Main Window, Views, and Context Menus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [envi/qt/html.py](envi/qt/html.py)
- [envi/qt/memcanvas.py](envi/qt/memcanvas.py)
- [envi/qt/memory.py](envi/qt/memory.py)
- [envi/tests/test_memmap.py](envi/tests/test_memmap.py)
- [vivisect/codegraph.py](vivisect/codegraph.py)
- [vivisect/qt/ctxmenu.py](vivisect/qt/ctxmenu.py)
- [vivisect/qt/funcgraph.py](vivisect/qt/funcgraph.py)
- [vivisect/qt/funcviews.py](vivisect/qt/funcviews.py)
- [vivisect/qt/main.py](vivisect/qt/main.py)
- [vivisect/qt/memory.py](vivisect/qt/memory.py)
- [vivisect/qt/remote.py](vivisect/qt/remote.py)
- [vivisect/qt/symboliks.py](vivisect/qt/symboliks.py)
- [vivisect/qt/views.py](vivisect/qt/views.py)
- [vivisect/symboliks/analysis.py](vivisect/symboliks/analysis.py)
- [vivisect/symboliks/archs/amd64.py](vivisect/symboliks/archs/amd64.py)
- [vivisect/symboliks/archs/i386.py](vivisect/symboliks/archs/i386.py)
- [vivisect/symboliks/callconv.py](vivisect/symboliks/callconv.py)
- [vivisect/symboliks/tests/test_intel.py](vivisect/symboliks/tests/test_intel.py)
- [vivisect/symboliks/translator.py](vivisect/symboliks/translator.py)
- [vqt/tree.py](vqt/tree.py)

</details>



This section details the architecture and implementation of the Vivisect Qt-based graphical user interface. It covers the primary window management, the event-driven synchronization between the workspace and the UI, and the specialized rendering pipelines for memory and functional graphs.

## VQVivMainWindow: The GUI Core

`VQVivMainWindow` is the central coordinator for the Vivisect GUI. It inherits from `VivEventDist` to receive and distribute workspace events and `VQMainCmdWindow` for dockable widget management [vivisect/qt/main.py:43-43]().

### Key Responsibilities
*   **Event Distribution**: As a `VivEventDist`, it listens for workspace events (like `VWE_ADDFUNCTION` or `VWE_SETNAME`) and ensures they are propagated to all active child views [vivisect/qt/main.py:43-55]().
*   **Dock Management**: Manages various views (Functions, Imports, Memory, etc.) as dockable widgets [vivisect/qt/main.py:66-75]().
*   **Output Redirection**: Hijacks the workspace `vprint` method to route text output to the UI console canvas [vivisect/qt/main.py:51-54]().
*   **Global Signals**: Defines `vivMemColorSignal` to synchronize background highlighting across all open memory and graph views [vivisect/qt/main.py:47-47]().

### System Architecture: Main Window and Event Flow

The following diagram illustrates how `VQVivMainWindow` bridges the underlying `VivWorkspace` with the Qt UI components.

**Vivisect GUI Event Distribution**
```mermaid
graph TD
    subgraph "Workspace Space"
        VW["VivWorkspace"]
        VED["VivEventDist"]
    end

    subgraph "UI Space (VQVivMainWindow)"
        MW["VQVivMainWindow"]
        MC["VQMemoryCanvas"]
        FG["VQVivFuncgraphView"]
        TV["VQVivTreeView"]
    end

    VW -- "VWE_ events" --> VED
    MW -- "Inherits" --> VED
    MW -- "Propagates" --> MC
    MW -- "Propagates" --> FG
    MW -- "Propagates" --> TV
    
    MC -- "User Action" --> VW
    FG -- "User Action" --> VW
```
Sources: [vivisect/qt/main.py:43-56](), [vivisect/qt/views.py:15-28]()

## Memory Views and Canvas

Vivisect uses a hybrid rendering approach for memory. The `VQMemoryCanvas` class (inheriting from `e_memcanvas_qt.VQMemoryCanvas`) utilizes `QtWebEngine` to render memory as HTML/JavaScript [envi/qt/memcanvas.py:31-31]().

### VivCanvasBase
`VivCanvasBase` extends the generic environment canvas with Vivisect-specific hotkeys and color mapping [vivisect/qt/memory.py:26-26]().
*   **Hotkeys**: Implements standard reversing shortcuts (e.g., 'c' for `makeCode`, 'f' for `makeFunction`, 'n' for `setName`) [vivisect/qt/memory.py:36-47]().
*   **Color Mapping**: The `_applyColorMap` method injects CSS into the WebEngine page to highlight specific virtual addresses dynamically [vivisect/qt/memory.py:87-95]().

### Context Menus
The `buildContextMenu` function in `vivisect.qt.ctxmenu` is the unified logic for address-based interactions. It dynamically builds menus based on the location type at the target VA [vivisect/qt/ctxmenu.py:89-89]().
*   **Xrefs**: Automatically populates "xrefs to" and "xrefs from" submenus [vivisect/qt/ctxmenu.py:117-143]().
*   **Function Logic**: If the VA is within a function, it provides options for emulator state visualization and re-analysis [vivisect/qt/ctxmenu.py:145-182]().

Sources: [vivisect/qt/memory.py:26-70](), [vivisect/qt/ctxmenu.py:89-200](), [envi/qt/memcanvas.py:31-63]()

## VQVivFuncgraphView: Async Graph Rendering

The Function Graph view provides a visual representation of a function's control flow. It relies on the `visgraph` library and a specialized `QtWebEngine` pipeline.

### Rendering Pipeline
1.  **Graph Generation**: The view retrieves the function's code blocks and edges from the workspace.
2.  **Layout**: It uses the `DynadagLayout` algorithm to calculate node positions [vivisect/qt/funcgraph.py:18-18]().
3.  **Async Rendering**: Rendering is handled via `workthread` to prevent UI blocking during complex layouts [vivisect/qt/funcgraph.py:31-31]().
4.  **JS Integration**: The `VQVivFuncgraphCanvas` uses `runJavaScript` to manipulate the DOM, creating `div` elements for code blocks and SVG polylines for edges [vivisect/qt/funcgraph.py:129-150](), [envi/qt/html.py:223-239]().

### Code Entity Mapping: Funcgraph Rendering
**Function Graph Rendering Pipeline**
```mermaid
graph TD
    subgraph "Logic"
        VFGV["VQVivFuncgraphView"]
        VFGV_L["_renderGraphLayout"]
        VFGV_R["_renderGraphFull"]
    end

    subgraph "Layout Engine"
        DD["visgraph.layouts.dynadag.DynadagLayout"]
    end

    subgraph "Canvas (WebEngine)"
        VFGC["VQVivFuncgraphCanvas"]
        JS["JavaScript Engine"]
    end

    VFGV -- "initiate" --> VFGV_L
    VFGV_L -- "calculate positions" --> DD
    VFGV_L -- "callback" --> VFGV_R
    VFGV_R -- "runJavaScript" --> VFGC
    VFGC -- "DOM Manipulation" --> JS
```
Sources: [vivisect/qt/funcgraph.py:191-205](), [envi/qt/html.py:160-241]()

## Remote Sessions: Leader and Follower

Vivisect supports collaborative analysis through "Leader/Follower" sessions, primarily managed via the `VTE_` (Vivisect Transient Event) system.

*   **Leader**: When a user becomes a leader, their navigation events (changing VA in a memory view) are broadcast to the server [vivisect/qt/remote.py]().
*   **Follower**: Follower clients listen for navigation events from the leader and automatically update their local views to match the leader's virtual address.
*   **Implementation**: This relies on `vivisect.remote.share` and the `Cobra` RMI framework to synchronize state across distributed instances [vivisect/qt/main.py:81-83]().

Sources: [vivisect/qt/main.py:81-83](), [vivisect/qt/remote.py]()

## Symboliks View

The `VivSymbolikFuncPane` integrates the symbolic execution engine into the GUI.

*   **Path Walking**: It allows users to visualize symbolic paths through a function based on specific constraints [vivisect/qt/symboliks.py:120-179]().
*   **Effect Rendering**: Symbolic effects (register writes, memory stores) are rendered into a `VQMemoryCanvas` for inspection [vivisect/qt/symboliks.py:86-86]().
*   **Interaction**: Users can enter expressions in a `QLineEdit` which are parsed by `SymbolikExpressionParser` to filter or highlight specific code paths [vivisect/qt/symboliks.py:67-67]().

Sources: [vivisect/qt/symboliks.py:54-100](), [vivisect/qt/symboliks.py:120-179]()

---

# Page: vqt: Qt Widget Toolkit and Utilities

# vqt: Qt Widget Toolkit and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cobra/cluster.py](cobra/cluster.py)
- [cobra/devent.py](cobra/devent.py)
- [cobra/http.py](cobra/http.py)
- [vivisect/analysis/generic/symswitchcase.py](vivisect/analysis/generic/symswitchcase.py)
- [vivisect/extensions/example_gui_extension.py](vivisect/extensions/example_gui_extension.py)
- [vqt/application.py](vqt/application.py)
- [vqt/common.py](vqt/common.py)
- [vqt/hotkeys.py](vqt/hotkeys.py)
- [vqt/main.py](vqt/main.py)
- [vqt/menubuilder.py](vqt/menubuilder.py)
- [vqt/qpython.py](vqt/qpython.py)
- [vqt/saveable.py](vqt/saveable.py)

</details>



The `vqt` package provides a foundational suite of Qt-based widgets, decorators, and utilities used to build the Vivisect and VDB graphical user interfaces. It abstracts complex threading requirements, provides a robust hotkey and menu management system, and includes specialized widgets like an embedded Python console and a saveable docking architecture.

## Threading Decorators

The `vqt.main` module provides several decorators to manage the interaction between background processing and the Qt Main Thread (GUI thread). These ensure that long-running tasks do not freeze the UI and that UI updates occur only within the safe Qt event loop.

| Decorator | Behavior | Implementation |
| --- | --- | --- |
| `@idlethread` | Asynchronous execution in the Qt main thread. Cannot return values. | Appends the function and arguments to `guiq` [vqt/main.py:15-31](). |
| `@idlethreadsync` | Synchronous execution in the Qt main thread. Blocks caller and returns values. | Uses a `queue.Queue` to wait for the result from the GUI thread [vqt/main.py:64-84](). |
| `@workthread` | Proxies the call to a dedicated background worker thread. | Appends the call to `workerq` [vqt/main.py:33-46](). |
| `@boredthread` | Similar to `@workthread`, but drops the request if the worker is already busy. | Checks `len(workerq)` before appending [vqt/main.py:48-62](). |
| `@fireqtthread` | Spawns a new `QFireThread` for a one-off execution. | Starts a `QFireThread` instance [vqt/main.py:96-104](). |

### Threading Data Flow

The following diagram illustrates how the `QEventThread` consumes requests to interact with the Qt loop safely.

**Qt Threading Interop**
```mermaid
graph TD
    subgraph "Background Space"
        "WorkerThread"["Worker Thread"]
        "OtherThread"["Other Threads"]
    end

    subgraph "vqt Infrastructure"
        "workerq"["workerq (EnviQueue)"]
        "guiq"["guiq (EnviQueue)"]
        "QEventThread"["QEventThread (QtCore.QThread)"]
    end

    subgraph "Qt Main Loop Space"
        "VQApplication"["VQApplication (QtSafeThread)"]
    end

    "OtherThread" -- "@workthread" --> "workerq"
    "workerq" --> "WorkerThread"
    "WorkerThread" -- "@idlethread" --> "guiq"
    "guiq" --> "QEventThread"
    "QEventThread" -- "idleadd.emit()" --> "VQApplication"
    "VQApplication" -- "callFromQtLoop()" --> "UI_Update"
```
Sources: [vqt/main.py:109-136](), [vqt/main.py:154-173](), [vqt/main.py:189-201]()

## VQApplication and Main Window Architecture

The `vqt` GUI architecture is centered around `VQApplication` and `VQMainCmdWindow`.

### VQApplication
The `VQApplication` class extends `QApplication` and implements a global event bus via `vqtconnect` and `vqtevent` [vqt/main.py:137-147](). This allows disparate widgets to communicate without direct references.

### VQMainCmdWindow
This is the primary base class for application windows (like the Vivisect main window). It manages:
* **Docking**: Uses `VQDockWidget` to wrap internal widgets [vqt/application.py:16-81]().
* **Command Line**: Integrates a `VQCli` widget as the central component [vqt/application.py:110-114]().
* **Persistence**: Automatically saves and restores window geometry and dock states using `QSettings` [vqt/application.py:139-190]().

Sources: [vqt/application.py:81-115](), [vqt/main.py:227-247]()

## HotKey System

The `HotKeyMixin` class provides a standardized way to bind keyboard shortcuts to internal methods.

### Implementation Details
* **Registration**: Methods can be decorated with `@hotkey('target:name')` [vqt/hotkeys.py:33-37]().
* **Mixin**: The `HotKeyMixin.__init__` scans the object for decorated methods and populates `_vq_hotkey_targets` [vqt/hotkeys.py:41-50]().
* **Event Handling**: `eatKeyPressEvent` intercepts `keyPressEvent`, translates the Qt key code into a string (e.g., `ctrl+p`), and executes the associated callback [vqt/hotkeys.py:144-164]().

**Hotkey Association Map**
```mermaid
classDiagram
    class HotKeyMixin {
        +_vq_hotkeys: dict
        +_vq_hotkey_targets: dict
        +addHotKey(keystr, hktarg)
        +addHotKeyTarget(hkname, callback)
        +eatKeyPressEvent(event)
    }
    class VQDockWidget {
        +mem:undockmaximize
    }
    class VQMainCmdWindow {
    }
    HotKeyMixin <|-- VQDockWidget
    HotKeyMixin <|-- VQMainCmdWindow
```
Sources: [vqt/hotkeys.py:39-174](), [vqt/application.py:16-23]()

## Menu Building

The `vqt.menubuilder` module simplifies the creation of complex nested menus using a dot-separated path syntax (e.g., `&File.&Save`).

* **FieldAdder**: The base logic for parsing path strings and creating `VQMenu` or `QAction` objects [vqt/menubuilder.py:7-13]().
* **Dynamic Menus**: `addDynMenu` allows menus to be populated at runtime just before they are shown by connecting to the `aboutToShow` signal [vqt/menubuilder.py:35-53]().
* **ActionCall**: Wraps callbacks to ensure exceptions during menu triggers are logged rather than crashing the GUI [vqt/menubuilder.py:80-93]().

Sources: [vqt/menubuilder.py:55-67](), [vqt/menubuilder.py:69-79]()

## Saveable Widgets

The `SaveableWidget` interface allows individual widgets to persist their internal state (such as column widths or configuration) across application restarts.

* **Implementation**: Widgets must implement `vqGetSaveState` and `vqSetSaveState` [vqt/saveable.py:34-38]().
* **Serialization**: States are serialized to JSON strings before being stored in `QSettings` [vqt/saveable.py:19-21]().
* **Dock Integration**: `VQDockWidget` checks if its contained widget is a `SaveableWidget` and proxies the save/restore calls [vqt/application.py:25-33]().

Sources: [vqt/saveable.py:13-31]()

## Utility Widgets

### VQPythonView
An embedded Python interactive console (`qpython.py`). It provides:
* **Execution**: Compiles and runs Python code in a `ScriptThread` to prevent GUI blocking [vqt/qpython.py:15-27]().
* **Introspection**: A help button that extracts `__doc__` strings from the provided `locals` dictionary [vqt/qpython.py:66-87]().

### Tree and Model Utilities
The `vqt.common` module provides `VqtModel` and `VqtView`, which wrap `QAbstractItemModel` and `QTreeView` to provide:
* **Simplified API**: `append()` and `pop()` methods for row management [vqt/common.py:111-140]().
* **Automatic Sorting**: Integrated `QSortFilterProxyModel` support [vqt/common.py:175-182]().
* **DynamicDialog**: A helper for generating modal input forms dynamically for user interaction [vqt/common.py:192-230]().

Sources: [vqt/qpython.py:29-55](), [vqt/common.py:42-105]()

---

# Page: vdb Qt GUI: Debugger Interface

# vdb Qt GUI: Debugger Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.rst](CHANGELOG.rst)
- [envi/qt/config.py](envi/qt/config.py)
- [envi/qt/memdump.py](envi/qt/memdump.py)
- [envi/qt/memorymap.py](envi/qt/memorymap.py)
- [envi/qt/memsearch.py](envi/qt/memsearch.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vdb/qt/base.py](vdb/qt/base.py)
- [vdb/qt/main.py](vdb/qt/main.py)
- [vdb/qt/memory.py](vdb/qt/memory.py)
- [vdb/qt/memwrite.py](vdb/qt/memwrite.py)
- [vtrace/qt.py](vtrace/qt.py)

</details>



The `vdb` Qt interface provides a graphical front-end for the `vtrace` debugging framework. It integrates real-time process state visualization, memory manipulation, and register tracking into a dockable multi-window environment. The GUI is built upon the `vqt` toolkit and utilizes the `envi.qt` components for memory rendering and navigation.

## VdbMainWindow: Core Debugger UI

The primary entry point for the debugger GUI is the `VdbWindow` class. It inherits from `VQMainCmdWindow` and manages the lifecycle of the debugger's visual state by wrapping a `Vdb` instance and its associated `VdbTrace` proxy [vdb/qt/main.py:183-191]().

### Implementation and Data Flow

The `VdbWindow` coordinates between the underlying `vtrace` engine and the Qt event loop. It utilizes a `VQTraceNotifier` to receive asynchronous updates from the debugger (e.g., breakpoints, process exit) and updates the UI components on the main thread using the `@idlethreadsync` decorator [vtrace/qt.py:33-35]().

**Key Components:**
*   **VdbCmdWidget**: An interactive command-line interface that maps user input to `vdb` commands. It includes a status indicator that changes color based on the trace state (e.g., Green for `Running`, Red for `Paused`) [vdb/qt/main.py:33-91]().
*   **VdbToolBar**: Provides quick-access buttons for execution control: Attach, Detach, Continue, Break, Step-Into (`stepi`), and Step-Over (`stepo`) [vdb/qt/main.py:149-181]().
*   **Hotkeys**: Default mappings include `F5` (Go), `F7` (Step-Into), and `F8` (Step-Over) [vdb/qt/main.py:216-220]().

### Code Entity Space: Main Window Integration

The following diagram illustrates how the GUI classes interact with the core debugger logic.

**Debugger GUI Architecture**
```mermaid
graph TD
    subgraph "Qt UI Space"
        A["VdbWindow (vdb/qt/main.py)"] --> B["VdbCmdWidget"]
        A --> C["VdbToolBar"]
        B --> D["VQCli (vqt/cli.py)"]
        B --> E["VQTraceNotifier (vtrace/qt.py)"]
    end

    subgraph "Logic Space"
        F["Vdb (vdb/__init__.py)"] -- "proxies" --> G["VdbTrace"]
        G -- "wraps" --> H["vtrace.Trace"]
    end

    B -- "onecmd()" --> F
    C -- "do_go() / do_stepi()" --> F
    E -- "notify()" <== "NOTIFY_BREAK" == H
```
Sources: [vdb/qt/main.py:33-191](), [vtrace/qt.py:22-44](), [vdb/__init__.py:83-112]()

## Memory View and Canvas

Memory visualization in `vdb` is handled by `VdbMemoryWindow`, which extends the generic `envi` memory window to support debugger-specific features like breakpoints and instruction patching.

### VdbMemoryCanvas
The `VdbMemoryCanvas` [vdb/qt/memory.py:22]() is the rendering surface. It implements `initMemWindowMenu` to provide a context menu for the following actions:
*   **Execution Control**: "Run To Here" (executes `go <address>`) and "Add/Remove Breakpoint" [vdb/qt/memory.py:28-40]().
*   **Memory Patching**: "Set Bytes To NOP" (using `archGetNopInstr`) or "Modify Bytes" [vdb/qt/memory.py:41-53]().
*   **Data Extraction**: Copying specific opcodes or the entire window buffer to the clipboard in hex format [vdb/qt/memory.py:86-102]().

### Data Flow: Memory Rendering
When the debugger stops (e.g., `vdb:stopped` signal), the `VdbMemoryWindow` triggers `_renderMemory()`. This requests bytes from the `VdbTrace` object, which are then passed through the registered `envi.memcanvas.renderers` (e.g., `disasm`, `hex`, `string`) to generate the visual output [vdb/qt/memory.py:129-154]().

Sources: [vdb/qt/memory.py:22-163](), [envi/qt/memory.py:129-133]()

## Register Display

The `RegistersView` provides a hierarchical and categorized view of the processor state. It supports architecture-defined register groups (e.g., "general", "simd", "all") [vtrace/qt.py:167-208]().

### Implementation Details
*   **RegistersListView**: A `VQTreeView` that uses a `RegisterListModel` to map register names to values [vtrace/qt.py:74-95]().
*   **Dynamic Highlighting**: The `RegColorDelegate` compares current register values against `lastregs`. If a value has changed since the last break, it is rendered in **bold** [vtrace/qt.py:153-165]().
*   **Inline Editing**: Users can double-click a register value to edit it. The input is processed via `trace.parseExpression`, allowing for both hex values and symbolic math [vtrace/qt.py:96-118]().

Sources: [vtrace/qt.py:45-215]()

## Memory Map and Search Utilities

### Memory Map Viewer (`VQMemoryMapView`)
This widget displays the process memory layout, including base addresses, sizes, permissions (`rwx`), and associated file paths [envi/qt/memorymap.py:14-31]().
*   **Context Actions**: Allows users to "Search Selected Memory Map" or dump the segment to a file [envi/qt/memorymap.py:32-38]().

### Memory Search (`MemSearchDialog`)
A specialized dialog for the `vdb` `search` command. It supports multiple encoding modes: `ascii`, `hex`, `regex`, `utf-8`, and `utf-16` [envi/qt/memsearch.py:12-19]().
*   **Implementation**: As the user types, the `encodeData` function converts the input based on the selected encoding and updates a hex preview via a `StringMemoryCanvas` [envi/qt/memsearch.py:119-145]().

### Memory Dump and Write
*   **MemDumpDialog**: Facilitates saving a range of memory to a local file [envi/qt/memdump.py:5-50]().
*   **VdbMemWrite**: A widget for manual byte-level overrides at a specific virtual address [vdb/qt/memwrite.py]().

### Code Entity Space: Memory Utilities

**Memory Interaction Flow**
```mermaid
graph LR
    subgraph "Search/Dump UI"
        MSD["MemSearchDialog (envi/qt/memsearch.py)"]
        MDD["MemDumpDialog (envi/qt/memdump.py)"]
    end

    subgraph "Navigation"
        MMV["VQMemoryMapView (envi/qt/memorymap.py)"]
    end

    subgraph "Core Interface"
        VDB["Vdb.do_search()"]
        VTR["vtrace.readMemory()"]
    end

    MMV -- "menuSearchMaps()" --> MSD
    MMV -- "menuSaveBytesToFile()" --> MDD
    MSD -- "getResults()" --> VDB
    MDD -- "readMemory()" --> VTR
```
Sources: [envi/qt/memorymap.py:64-91](), [envi/qt/memsearch.py:153-161](), [envi/qt/memdump.py:66-67]()

---

# Page: vstruct: Binary Structure Library

# vstruct: Binary Structure Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/renderers/__init__.py](vivisect/renderers/__init__.py)
- [vivisect/tests/teststruct.py](vivisect/tests/teststruct.py)
- [vivisect/tests/testvstruct.py](vivisect/tests/testvstruct.py)
- [vstruct/__init__.py](vstruct/__init__.py)
- [vstruct/bitfield.py](vstruct/bitfield.py)
- [vstruct/primitives.py](vstruct/primitives.py)
- [vstruct/tests/testbasic.py](vstruct/tests/testbasic.py)
- [vstruct/tests/tests_vstruct.py](vstruct/tests/tests_vstruct.py)

</details>



`vstruct` is a powerful, pure-python library used throughout the Vivisect project to define, parse, and emit binary data structures. It provides a declarative way to map raw bytes to Python objects, supporting complex nesting, conditional parsing, and bit-level manipulation.

The library is designed to be architecture-independent while providing the flexibility needed for low-level binary analysis, such as parsing executable headers (PE, ELF, Mach-O), filesystem structures, and network protocols.

### Relationship to Code Entities

The following diagram illustrates how `vstruct` abstractions bridge the gap between raw binary data and structured Python objects.

**Structure Parsing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Binary Data" --> "Field Definitions"
        "Field Definitions" --> "Structured Object"
    end

    subgraph "Code Entity Space"
        "Bytes"["Raw Bytes / File Descriptor"] -- "vsParse() / vsParseFd()" --> "VStruct_Instance"["VStruct Instance"]
        "VStruct_Instance" -- "contains" --> "v_prim_Subclasses"["v_prim Subclasses (v_uint32, v_str, etc.)"]
        "VStruct_Instance" -- "triggers" --> "Callbacks"["pcb_&lt;fieldname&gt; / vsAddParseCallback"]
        
        "VStruct"["class VStruct"] -- "inherits" --> "v_base"["class v_base"]
        "v_prim"["class v_prim"] -- "inherits" --> "v_base"
        "v_number"["class v_number"] -- "inherits" --> "v_prim"
    end

    "Bytes" -.-> "VStruct"
    "v_prim_Subclasses" -.-> "v_prim"
```
Sources: [vstruct/primitives.py:32-64](), [vstruct/__init__.py:45-74](), [vstruct/__init__.py:159-185]()

---

### Core Components

`vstruct` is built on a hierarchy of base classes that define the behavior of individual fields and aggregate structures.

| Component | Description | Key Code Symbols |
| --- | --- | --- |
| **Primitives** | Basic data types like integers (8-64 bit), strings, and pointers. | `v_uint32`, `v_str`, `v_ptr`, `v_enum` |
| **VStruct** | The primary container for grouping fields into a logical structure. | `VStruct`, `vsAddField`, `vsParse` |
| **Bitfields** | Specialized structures for parsing non-byte-aligned data. | `VBitField`, `v_bits` |
| **Callbacks** | Mechanism to handle dynamic structures where one field determines the size or type of another. | `vsAddParseCallback`, `pcb_<name>` |

#### vstruct Core: Primitives and VStruct
The core library defines the `v_base` and `v_prim` classes which handle endianness and the basic `vsParse`/`vsEmit` interface [vstruct/primitives.py:32-72](). `VStruct` allows for complex nesting, where a structure can contain other `VStruct` instances or `VArray` collections [vstruct/__init__.py:45-63]().

For details, see [vstruct Core: Primitives, VStruct, and Bitfields](#7.1).

#### vstruct Format Definitions
The `vstruct/defs/` directory contains a vast library of pre-defined structures for common file formats and operating system internals. These definitions allow Vivisect to automatically apply structure metadata to workspaces.

For details, see [vstruct Format Definitions](#7.2).

---

### Integration with Vivisect

In the Vivisect workspace, `vstruct` is used to define `LOC_STRUCT` locations. When a structure is applied to a memory address, the `WorkspaceRenderer` uses the `vstruct` definition to display the data in a human-readable format.

**Vivisect Structure Application**
```mermaid
graph LR
    subgraph "Vivisect Workspace"
        "VivWorkspace"["VivWorkspace"] -- "makeStructure()" --> "LOC_STRUCT"["Location: LOC_STRUCT"]
    end

    subgraph "vstruct Engine"
        "VStructDef"["VStruct Definition"] -- "instantiates" --> "VInstance"["VStruct Instance"]
        "VInstance" -- "vsParse()" --> "MemCanvas"["Memory Canvas / Renderer"]
    end

    "LOC_STRUCT" -- "references" --> "VStructDef"
    "VivWorkspace" -- "readMemory()" --> "VInstance"
```
Sources: [vivisect/renderers/__init__.py:160-214](), [vivisect/tests/testvstruct.py:10-34]()

### Key Features

*   **Endianness Support**: Fields can be individually set as big or little endian, or the entire structure can be toggled using `vsSetEndian()` [vstruct/__init__.py:120-124]().
*   **Fast Mode**: For performance-critical parsing (e.g., large arrays of simple primitives), `vstruct` supports a "fast" mode that bypasses callbacks and uses the `struct` module directly [vstruct/__init__.py:159-177]().
*   **C-Style Parsing**: The library includes a `CVStruct` helper that can approximate C structure definitions [vstruct/tests/testbasic.py:22-35]().
*   **Memory Mapping**: The `MemObjFile` class allows `vstruct` to treat a Vivisect memory object like a standard file descriptor for parsing [vstruct/__init__.py:9-36]().

Sources: [vstruct/primitives.py:1-240](), [vstruct/__init__.py:1-210](), [vstruct/bitfield.py:1-41](), [vivisect/renderers/__init__.py:160-214]()

---

# Page: vstruct Core: Primitives, VStruct, and Bitfields

# vstruct Core: Primitives, VStruct, and Bitfields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/renderers/__init__.py](vivisect/renderers/__init__.py)
- [vivisect/tests/helpers.py](vivisect/tests/helpers.py)
- [vivisect/tests/testmacho.py](vivisect/tests/testmacho.py)
- [vivisect/tests/teststruct.py](vivisect/tests/teststruct.py)
- [vivisect/tests/testvstruct.py](vivisect/tests/testvstruct.py)
- [vstruct/__init__.py](vstruct/__init__.py)
- [vstruct/bitfield.py](vstruct/bitfield.py)
- [vstruct/defs/macho/__init__.py](vstruct/defs/macho/__init__.py)
- [vstruct/defs/macho/const.py](vstruct/defs/macho/const.py)
- [vstruct/defs/macho/fat.py](vstruct/defs/macho/fat.py)
- [vstruct/defs/macho/loader.py](vstruct/defs/macho/loader.py)
- [vstruct/defs/macho/signing.py](vstruct/defs/macho/signing.py)
- [vstruct/primitives.py](vstruct/primitives.py)
- [vstruct/qt/__init__.py](vstruct/qt/__init__.py)
- [vstruct/tests/testbasic.py](vstruct/tests/testbasic.py)
- [vstruct/tests/tests_vstruct.py](vstruct/tests/tests_vstruct.py)

</details>



The `vstruct` library is a foundational component of the Vivisect project, providing a declarative way to define binary structures, parse them from byte streams, and emit them back to bytes. It is used extensively across the codebase to handle everything from file format headers (PE, ELF, Mach-O) to network protocols and complex data structures in memory.

## v_base and the Primitive Hierarchy

All `vstruct` objects inherit from a common base class hierarchy defined in `vstruct/primitives.py`. This hierarchy separates the generic metadata and endianness handling from the specific data parsing logic.

### v_base
The root class `v_base` provides the interface for metadata storage and endianness control.
*   **`vsGetMeta` / `vsSetMeta`**: Accesses a dictionary of metadata associated with the object [vstruct/primitives.py:37-41]().
*   **`vsSetEndian` / `vsGetEndian`**: Manages the big-endian flag, which propagates to children in complex structures [vstruct/primitives.py:43-47]().

### v_prim
Inheriting from `v_base`, `v_prim` is the base class for all "primitive" types (integers, strings, etc.).
*   **`vsIsPrim()`**: Returns `True` to distinguish from container types like `VStruct` [vstruct/primitives.py:73-74]().
*   **`vsGetValue()` / `vsSetValue()`**: Standard interface for accessing the underlying Python native type [vstruct/primitives.py:99-112]().
*   **`vsParse()`**: Abstract method for converting bytes into the internal value [vstruct/primitives.py:79-83]().

### Core Primitive Types

| Class | Python Native | Description |
|---|---|---|
| `v_uint8` - `v_uint64` | `int` | Unsigned integers of various widths [vstruct/primitives.py:254-269](). |
| `v_ptr` | `int` | Architecture-aware pointer; size is usually set via metadata [vstruct/primitives.py:403-410](). |
| `v_str` | `str` | Fixed-size or null-terminated ASCII string [vstruct/primitives.py:321-330](). |
| `v_zstr` | `str` | Specifically a null-terminated string [vstruct/primitives.py:353-356](). |
| `v_wstr` | `str` | UTF-16 wide string [vstruct/primitives.py:376-383](). |
| `v_float` / `v_double` | `float` | IEEE 754 floating point numbers [vstruct/primitives.py:436-444](). |
| `GUID` | `str` | Standard 16-byte UUID representation [vstruct/primitives.py:448-450](). |

### Endianness and Format Handling
Numeric primitives use the Python `struct` module for efficient parsing. The `num_fmts` and `signed_fmts` dictionaries map `(bigendian, length)` tuples to `struct` format strings (e.g., `<I` for little-endian 32-bit unsigned) [vstruct/primitives.py:133-159]().

Sources: [vstruct/primitives.py:32-74](), [vstruct/primitives.py:133-175](), [vstruct/primitives.py:254-450]()

---

## VStruct: Container and Logic

`VStruct` is the primary container for grouping primitives and other `VStruct` instances. It behaves like a Python object where fields can be accessed as attributes, but it maintains an ordered list of fields for parsing and emission.

### Field Management
Fields are typically added in the `__init__` method using `vsAddField` or by direct assignment if the value is a `v_base` instance [vstruct/__init__.py:45-63]().

*   **`vsAddField(name, value)`**: Explicitly adds a field to the internal `_vs_fields` list [vstruct/__init__.py:224-232]().
*   **`vsInsertField(name, value, nearname, before=True)`**: Allows dynamic insertion of fields relative to existing ones [vstruct/__init__.py:245-257]().

### Parsing and Callbacks
The `vsParse` method iterates through fields and calls their respective `vsParse` methods [vstruct/__init__.py:159-184](). `VStruct` supports a callback mechanism to handle dynamic structures (e.g., a field whose size depends on a previous field).

*   **`pcb_<fieldname>`**: If a method with this naming convention exists, it is called automatically after `<fieldname>` is parsed [vstruct/__init__.py:111-118]().
*   **`vsAddParseCallback(name, callback)`**: Manually registers a callback for a specific field [vstruct/__init__.py:79-94]().

### Fast Mode
For performance-critical parsing (e.g., large arrays of simple structures), `VStruct` supports a "fast" mode.
*   **`_vsInitFastFields()`**: Pre-calculates a single `struct` format string for the entire structure by aggregating primitive format strings [vstruct/__init__.py:145-158]().
*   **`vsParse(..., fast=True)`**: Uses `struct.unpack_from` to parse the entire block in one operation, bypassing callbacks [vstruct/__init__.py:171-177]().

### VStruct Data Flow
The following diagram illustrates the relationship between a byte stream, a `VStruct` definition, and the resulting Python object.

**Structure Parsing and Callback Logic**
```mermaid
graph TD
    subgraph "Byte Stream"
        BYTES["b'\x04\x00\x00\x00AAAA...'"]
    end

    subgraph "VStruct Instance"
        VS["VStruct: woot"]
        F1["field: lenfield (v_uint32)"]
        F2["field: strfield (v_str)"]
    end

    subgraph "Callback Logic"
        PCB["pcb_lenfield()"]
        SETLEN["strfield.vsSetLength(val)"]
    end

    BYTES -->|"vsParse()"| F1
    F1 -->|"Trigger"| PCB
    PCB -->|"Update"| SETLEN
    SETLEN -->|"Modify"| F2
    BYTES -->|"Continue Parse"| F2
```
Sources: [vstruct/__init__.py:45-118](), [vstruct/__init__.py:145-184](), [vstruct/tests/testbasic.py:12-20]()

---

## Bitfields: VBitField and v_bits

`VBitField` allows for the definition of structures where fields are not byte-aligned. It inherits from `VStruct` but overrides parsing logic to handle bit-level offsets.

### Implementation
*   **`v_bits(width)`**: A specialized primitive that represents a value spanning `width` bits [vstruct/bitfield.py:6-10]().
*   **`VBitField`**: Acts as a primitive (`vsIsPrim() == True`) to its parent structure but contains internal `v_bits` children [vstruct/bitfield.py:21-36]().

### Bit Parsing Logic
The `vsParse` method in `VBitField` calculates the `startbyte`, `startbit`, `endbyte`, and `endbit` for each field. It extracts the necessary bytes, converts them to an integer, and uses bitwise shifts and masks to isolate the field value [vstruct/bitfield.py:67-107]().

**Bitfield Extraction Process**
```mermaid
graph LR
    subgraph "Input Bytes"
        B0["Byte 0: 0x41 (01000001)"]
    end

    subgraph "VBitField Definitions"
        V1["v_bits(2): 'w'"]
        V2["v_bits(3): 'x'"]
        V3["v_bits(3): 'y'"]
    end

    B0 -->|"Shift/Mask"| V1
    B0 -->|"Shift/Mask"| V2
    B0 -->|"Shift/Mask"| V3

    V1 -.->|"Value: 1"| R1["w"]
    V2 -.->|"Value: 0"| R2["x"]
    V3 -.->|"Value: 1"| R3["y"]
```
Sources: [vstruct/bitfield.py:6-36](), [vstruct/bitfield.py:67-107](), [vstruct/tests/testbasic.py:180-204]()

---

## VStruct in the Vivisect Workspace

In the context of binary analysis, `vstruct` objects are integrated into the `VivWorkspace` through the `LOC_STRUCT` location type.

### Rendering and Interaction
When a location is marked as a structure, the `WorkspaceRenderer` uses `vsGetPrintInfo()` to traverse the structure and its nested children to generate a human-readable representation [vivisect/renderers/__init__.py:160-170]().

*   **`vsGetPrintInfo()`**: Returns a list of `(offset, indent, name, object)` tuples [vstruct/__init__.py:291-311]().
*   **Pointer Resolution**: If a structure field is a `v_ptr`, the renderer attempts to resolve the pointer to a name within the workspace [vivisect/renderers/__init__.py:180-187]().

### Example: Mach-O Header Definition
The Mach-O parser demonstrates complex `VStruct` usage, including endianness detection during parsing (`pcb_magic`) and nested structures (`load_commands`) [vstruct/defs/macho/loader.py:11-26]().

**Mach-O Header Code-to-Entity Mapping**
```mermaid
classDiagram
    class VStruct {
        <<vstruct>>
        vsParse()
        vsEmit()
        vsSetEndian()
    }
    class mach_header {
        <<vstruct/defs/macho/loader.py>>
        +v_uint32 magic
        +v_uint32 cputype
        +v_uint32 cpusubtype
        +pcb_magic()
    }
    class mach_o {
        <<vstruct/defs/macho/__init__.py>>
        +mach_header header
        +VStruct load_commands
        +getSymbols()
    }
    VStruct <|-- mach_header
    VStruct <|-- mach_o
    mach_o *-- mach_header : contains
```
Sources: [vivisect/renderers/__init__.py:160-214](), [vstruct/defs/macho/loader.py:11-43](), [vstruct/defs/macho/__init__.py:17-28]()

---

# Page: vstruct Format Definitions

# vstruct Format Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vivisect/parsers/srec.py](vivisect/parsers/srec.py)
- [vivisect/tests/helpers.py](vivisect/tests/helpers.py)
- [vivisect/tests/testmacho.py](vivisect/tests/testmacho.py)
- [vivisect/tests/testsrec.py](vivisect/tests/testsrec.py)
- [vstruct/defs/dns.py](vstruct/defs/dns.py)
- [vstruct/defs/ihex.py](vstruct/defs/ihex.py)
- [vstruct/defs/inet.py](vstruct/defs/inet.py)
- [vstruct/defs/macho/__init__.py](vstruct/defs/macho/__init__.py)
- [vstruct/defs/macho/const.py](vstruct/defs/macho/const.py)
- [vstruct/defs/macho/fat.py](vstruct/defs/macho/fat.py)
- [vstruct/defs/macho/loader.py](vstruct/defs/macho/loader.py)
- [vstruct/defs/macho/signing.py](vstruct/defs/macho/signing.py)
- [vstruct/defs/minidump.py](vstruct/defs/minidump.py)
- [vstruct/defs/pcap.py](vstruct/defs/pcap.py)
- [vstruct/defs/srec.py](vstruct/defs/srec.py)
- [vstruct/defs/win32.py](vstruct/defs/win32.py)
- [vstruct/defs/windows/win_6_3_i386/__init__.py](vstruct/defs/windows/win_6_3_i386/__init__.py)
- [vstruct/defs/windows/win_6_3_i386/ntdll.py](vstruct/defs/windows/win_6_3_i386/ntdll.py)
- [vstruct/defs/windows/win_6_3_i386/ntoskrnl.py](vstruct/defs/windows/win_6_3_i386/ntoskrnl.py)
- [vstruct/qt/__init__.py](vstruct/qt/__init__.py)
- [vtrace/platforms/win32.py](vtrace/platforms/win32.py)

</details>



The `vstruct/defs` library provides a comprehensive collection of binary structure definitions for executable formats, operating system internals, network protocols, and firmware images. These definitions leverage the `vstruct` core to provide automated parsing, field access, and serialization.

## Executable Formats

### Mach-O (macOS / iOS)
The Mach-O implementation handles both single-architecture binaries and Fat (Universal) binaries. The core logic is split between the loader commands and the fat header management.

*   **Mach Header**: Supports both 32-bit (`mach_header`) and 64-bit (`mach_header_64`) variants. It includes logic to automatically detect and set endianness via the `pcb_magic` callback [vstruct/defs/macho/loader.py:23-25](), [vstruct/defs/macho/loader.py:40-42]().
*   **Load Commands**: Implemented as a class hierarchy starting from `load_command` [vstruct/defs/macho/loader.py:44-50](). Specialized commands like `segment_command` and `segment_command_64` override `vsParse` to recursively parse their associated section headers [vstruct/defs/macho/loader.py:68-81](), [vstruct/defs/macho/loader.py:101-115]().
*   **Fat Binaries**: Managed by `FatHeader` and `FatArch` structures, allowing the parser to locate specific architecture slices within a single file [vstruct/defs/macho/fat.py]().

#### Mach-O Structure Data Flow
The following diagram illustrates how the `mach_o` class coordinates the parsing of headers and load commands.

**Mach-O Parsing Logic**
```mermaid
graph TD
    subgraph "vstruct.defs.macho"
        A["mach_o.vsParse()"] --> B["mach_header / mach_header_64"]
        B --> C{"pcb_magic()"}
        C -->|MH_CIGAM| D["vsSetEndian(True)"]
        A --> E["Loop ncmds"]
        E --> F["getCommandClass(cmdtype)"]
        F --> G["load_command.vsParse()"]
        G --> H["segment_command.vsParse()"]
        H --> I["section.vsParse() Loop"]
    end
```
**Sources:** [vstruct/defs/macho/loader.py:11-115](), [vstruct/defs/macho/__init__.py:140-163]()

### Windows PE (Portable Executable)
PE support is primarily utilized by the `vtrace` win32 platform and the vivisect PE parser. It defines standard structures such as `IMAGE_NT_HEADERS`, `IMAGE_SECTION_HEADER`, and various data directory structures (imports, exports, resources) [vstruct/defs/win32.py]().

## Windows Kernel and System Structures
Vivisect maintains a repository of Windows internal structures (NTDLL, NTOSKRNL) versioned by OS release and architecture.

*   **Versioned Definitions**: Structures are organized by Windows version (e.g., `win_6_3_i386`) and are often generated or updated to match specific build symbols [vstruct/defs/windows/win_6_3_i386/ntoskrnl.py](), [vstruct/defs/windows/win_6_3_i386/ntdll.py]().
*   **Minidump**: The `vstruct/defs/minidump.py` module defines the Windows Minidump format, including stream headers, memory descriptors, and thread information [vstruct/defs/minidump.py:33-50](), [vstruct/defs/minidump.py:132-159]().

**Minidump Stream Mapping**
| Structure Name | Stream Type / Purpose | Source |
| --- | --- | --- |
| `MiniDumpMemoryDescriptor64` | Full memory dump ranges | [vstruct/defs/minidump.py:45-50]() |
| `MiniDumpThreadInfoListStream` | Thread state and times | [vstruct/defs/minidump.py:146-159]() |
| `MiniDumpTokenInfoListStream` | Security token information | [vstruct/defs/minidump.py:83-96]() |
| `MiniDumpMemoryInfoListStream` | Virtual memory layout (VAD) | [vstruct/defs/minidump.py:173-186]() |

**Sources:** [vstruct/defs/minidump.py:1-200](), [vtrace/platforms/win32.py:16-17]()

## Network Formats
The `inet` and `pcap` modules provide structure definitions for packet analysis.

*   **Layer 2/3/4**: Includes `ETHERII`, `IPv4`, `IPv6`, `TCP`, `UDP`, and `ICMP` [vstruct/defs/inet.py:87-175]().
*   **Dynamic Parsing**: The `ETHERII.vsParse` method detects VLAN tags (`ETH_P_VLAN`) and dynamically inserts `vtag` and `vlan` fields into the structure before re-parsing [vstruct/defs/inet.py:94-103]().
*   **PCAP/PCAPNG**: Supports both the classic PCAP format and the newer PCAPNG format, including Section Header Blocks (SHB) and Enhanced Packet Blocks (EPB) [vstruct/defs/pcap.py:116-194]().
*   **DNS**: Implements `DnsName` parsing with support for DNS name compression (pointers) via `DnsNameLabel` and its `pcb_length` callback [vstruct/defs/dns.py:139-191]().

**Network Protocol Entity Mapping**
```mermaid
graph LR
    subgraph "vstruct.defs.inet"
        IPv4["class IPv4"] --- IP_FIELDS["srcaddr, dstaddr, proto"]
        TCP["class TCP"] --- TCP_FIELDS["srcport, dstport, flags"]
    end
    subgraph "vstruct.defs.dns"
        DnsName["class DnsName"] --- DnsLabel["class DnsNameLabel"]
        DnsLabel --- Ptr["_pointer (Compression)"]
    end
    subgraph "vstruct.defs.pcap"
        PcapHeader["class PCAP_FILE_HEADER"]
        PcapPkt["class PCAP_PACKET_HEADER"]
    end
```
**Sources:** [vstruct/defs/inet.py:111-154](), [vstruct/defs/dns.py:139-203](), [vstruct/defs/pcap.py:58-75]()

## Firmware and Serial Formats
These modules are used by the `vivisect.parsers` subsystem to load raw memory images and firmware.

### Intel HEX (ihex)
The `IHexFile` class is a `VArray` of `IHexChunk` objects. It handles various record types including data, EOF, and extended linear addresses [vstruct/defs/ihex.py:11-17]().
*   **Memory Mapping**: `getMemoryMaps()` iterates through chunks, applying `baseaddr` offsets from `IHEX_REC_EXLINADDR` records to assemble contiguous memory segments [vstruct/defs/ihex.py:102-151]().

### Motorola S-Record (srec)
Similar to ihex, `SRecFile` parses lines into `SRecChunk` objects.
*   **Address Width**: The `pcb_recordtype` callback dynamically adjusts the size of the `address` field based on the S-Record type (S1=16-bit, S2=24-bit, S3=32-bit) [vstruct/defs/srec.py:52-59]().
*   **Vivisect Integration**: The SRec parser in `vivisect/parsers/srec.py` uses these definitions to populate the workspace with memory maps and entry points [vivisect/parsers/srec.py:54-63]().

**Firmware Parsing Comparison**
| Format | Record Structure | Address Handling | Source |
| --- | --- | --- | --- |
| **Intel HEX** | `IHexChunk` | Base address + 16-bit offset | [vstruct/defs/ihex.py:18-45]() |
| **S-Record** | `SRecChunk` | Variable width (16/24/32-bit) | [vstruct/defs/srec.py:35-60]() |

**Sources:** [vstruct/defs/ihex.py:45-151](), [vstruct/defs/srec.py:73-170](), [vivisect/parsers/srec.py:19-63]()

---

# Page: Cobra: Remote Method Invocation Framework

# Cobra: Remote Method Invocation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cobra/__init__.py](cobra/__init__.py)
- [cobra/cluster.py](cobra/cluster.py)
- [cobra/devent.py](cobra/devent.py)
- [cobra/http.py](cobra/http.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/threads.py](envi/threads.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)
- [vqt/main.py](vqt/main.py)
- [vqt/qpython.py](vqt/qpython.py)

</details>



Cobra is a "pythony" Remote Method Invocation (RMI) interface designed to be slimmer and safer than alternatives like Pyro. It allows developers to call methods and get/set attributes on objects residing on a remote system as if they were local Python objects. Within the Vivisect ecosystem, Cobra provides the foundational transport layer for collaborative analysis and remote workspace access.

### Core Architecture

The framework is built around a client-server model where a `CobraDaemon` exports local objects and a `CobraProxy` on the client side intercepts attribute access and method calls to forward them over a `CobraSocket`.

| Component | Role | Code Entity |
| --- | --- | --- |
| **Daemon** | Manages shared objects and handles incoming RMI requests. | `cobra.CobraDaemon` [cobra/__init__.py:603-605]() |
| **Proxy** | A local "ghost" object that transparently routes calls to the server. | `cobra.CobraProxy` [cobra/__init__.py:1264-1266]() |
| **Socket** | Handles message framing, serialization, and transport security. | `cobra.CobraSocket` [cobra/__init__.py:200-202]() |
| **Server** | High-level workspace sharing and event distribution. | `vivisect.remote.server.VivServer` [vivisect/remote/server.py:164-166]() |

**Sources:** [cobra/__init__.py:1-9](), [vivisect/remote/server.py:164-166]()

### System Entity Map: Cobra RMI Flow

The following diagram illustrates how high-level Python calls are translated into network messages through the Cobra stack.

```mermaid
graph TD
    subgraph "Client Process"
        A["User Code"] -- "calls method" --> B["CobraProxy"]
        B -- "intercepts __getattr__" --> C["CobraMethod.__call__"]
        C -- "requests socket" --> D["CobraSocketPool"]
        D -- "provides" --> E["CobraSocket"]
        E -- "serialize (Msgpack/Pickle)" --> F["Network"]
    end

    subgraph "Server Process"
        F -- "12-byte header + data" --> G["CobraSocket"]
        G -- "deserialize" --> H["CobraDaemon"]
        H -- "lookup shared object" --> I["Shared Instance"]
        I -- "execute" --> J["Result"]
        J -- "return via COBRA_CALL" --> G
    end

    style A stroke-width:2px
    style I stroke-width:2px
```
**Sources:** [cobra/__init__.py:167-189](), [cobra/__init__.py:236-258](), [cobra/__init__.py:1086-1120]()

### Transport and Serialization

Cobra uses a custom 12-byte header for message framing, followed by a serialized payload. It supports multiple serialization formats, prioritized by efficiency and security:

1.  **Msgpack**: The preferred high-performance binary format (requires `msgpack` module) [cobra/__init__.py:208-222]().
2.  **JSON**: Used for interoperability or when Msgpack is unavailable [cobra/__init__.py:223-225]().
3.  **Pickle**: The default fallback for complex Python objects [cobra/__init__.py:205-206]().

The protocol includes built-in support for SSL/TLS via `CobraSSL` and socket pooling to minimize connection overhead during rapid-fire method calls [cobra/__init__.py:1163-1175]().

For details, see [Cobra Core: Daemon, Proxy, and Transport](#8.1).

**Sources:** [cobra/__init__.py:58-80](), [cobra/__init__.py:200-225]()

### VivServer: Distributed Analysis

The `VivServer` is a specialized implementation of a Cobra-shared object designed for collaborative reverse engineering. It manages multiple `VivWorkspace` instances and distributes analysis events to connected clients.

#### Key Distributed Features:
*   **Event Channels**: Clients create event channels to receive real-time updates (e.g., a new function identified by another user) [vivisect/remote/server.py:87-96]().
*   **Chunked Streaming**: Large workspaces are transmitted in chunks to prevent UI hangs and manage memory [vivisect/remote/server.py:142-148]().
*   **Leader/Follower**: Shared session state allowing users to "follow" a leader's navigation through the code [vivisect/remote/server.py:149-161]().

### System Entity Map: VivServer Event Loop

This diagram shows the relationship between the remote server and the local workspace client.

```mermaid
graph LR
    subgraph "VivServer (Remote)"
        VS["VivServer"] -- "manages" --> WD["wsdict (Workspaces)"]
        VS -- "manages" --> CD["chandict (Channels)"]
        WD -- "appends" --> EQ["VivChunkQueue"]
    end

    subgraph "VivServerClient (Local)"
        VSC["VivServerClient"] -- "calls" --> GNE["getNextEvents()"]
        GNE -- "pulls from" --> EQ
        VSC -- "spawns" --> ESE["_eatServerEvents Thread"]
        ESE -- "populates" --> LQ["Local Queue"]
        LQ -- "updates" --> VW["Local VivWorkspace"]
    end
```
**Sources:** [vivisect/remote/server.py:40-75](), [vivisect/remote/server.py:164-183](), [envi/threads.py:56-71]()

For details, see [VivServer: Collaborative Workspace Sharing](#8.2).

### Configuration and Timeouts

Cobra behavior is tunable via the `EnviConfig` system. Important parameters include:
*   `cobra.base_timeout`: Default timeout for connections [cobra/__init__.py:43-49]().
*   `viv.remote.timeout_aban`: Time before the server abandons an inactive event channel [vivisect/remote/server.py:34-35]().
*   `viv.server.queue_chunksize`: Maximum number of events sent in a single network transaction [vivisect/defconfig.py:56-58]().

**Sources:** [vivisect/defconfig.py:51-58](), [envi/config.py:48-64]()

---

# Page: Cobra Core: Daemon, Proxy, and Transport

# Cobra Core: Daemon, Proxy, and Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cobra/__init__.py](cobra/__init__.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/threads.py](envi/threads.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)

</details>



Cobra is a "pythony" Remote Method Invocation (RMI) framework designed for the Vivisect project. It allows for calling methods, getting/setting attributes, and transferring object references across network boundaries [cobra/__init__.py:4-7](). Cobra is designed to be thread-safe and supports multiple serialization formats including Pickle, Msgpack, and JSON [cobra/__init__.py:5-6, 75-76]().

## Cobra Transport: CobraSocket

The `CobraSocket` class handles the low-level framing and serialization of messages. Every Cobra message is preceded by a 12-byte binary header [cobra/__init__.py:265-267]().

### Message Framing
The 12-byte header consists of:
1.  **Magic Number**: The string "CBRA" [cobra/__init__.py:266]().
2.  **Version**: 2 bytes (currently "02") [cobra/__init__.py:266]().
3.  **Flags**: 2 bytes, used to specify serialization (e.g., `SFLAG_MSGPACK`, `SFLAG_JSON`) [cobra/__init__.py:75-76, 266]().
4.  **Data Length**: 4 bytes (unsigned int, network byte order) [cobra/__init__.py:266]().

### Serialization
`CobraSocket` dynamically assigns `self.dumps` and `self.loads` based on the flags provided during initialization [cobra/__init__.py:205-225]().

| Flag | Serialization Method | Requirement |
| --- | --- | --- |
| Default (0) | `pickle` | Python standard library [cobra/__init__.py:205-206]() |
| `SFLAG_MSGPACK` | `msgpack` | `msgpack` module [cobra/__init__.py:208-221]() |
| `SFLAG_JSON` | `json` | Python standard library [cobra/__init__.py:223-225]() |

**Sources:** [cobra/__init__.py:200-267]()

## CobraProxy: Remote Interception

`CobraProxy` is the client-side representation of a remote object. It uses Python's `__getattr__` to intercept local method calls and attribute access, translating them into network transactions [cobra/__init__.py:417-431]().

### Key Features
*   **Attribute Interception**: Accessing an attribute on a proxy returns a `CobraMethod` or triggers a `COBRA_GETATTR` message [cobra/__init__.py:417-431]().
*   **Socket Pooling**: Proxies maintain a pool of `CobraSocket` objects in `self._cobra_pool` to avoid connection overhead [cobra/__init__.py:365-375]().
*   **Retry Logic**: If a connection fails, the proxy can attempt to reconnect and retry the transaction up to `cobra_retrymax` times [cobra/__init__.py:383-405]().
*   **Async Calls**: Using the `_cobra_async` keyword argument in a method call triggers `cobraAsyncTransaction`, which returns a `CobraFuture` [cobra/__init__.py:176-179, 440-445]().

### Data Flow: Remote Method Call
The following diagram illustrates the path of a method call from the client to the remote server.

**Cobra Call Lifecycle**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CP as "CobraProxy"
    participant CM as "CobraMethod"
    participant CS as "CobraSocket"
    participant CD as "CobraDaemon"

    App->>CP: remote_obj.func(args)
    CP->>CP: __getattr__("func")
    CP-->>CM: return CobraMethod(self, "func")
    App->>CM: __call__(args)
    CM->>CP: _cobra_getsock()
    CP-->>CM: return CobraSocket
    CM->>CS: cobraTransaction(COBRA_CALL, ...)
    CS->>CD: TCP Packet (Header + Serialized Data)
    CD->>CD: _dispatchMessage()
    CD-->>CS: Serialized Response
    CS-->>CM: Response Data
    CM-->>App: Result
```
**Sources:** [cobra/__init__.py:167-190, 350-431, 584-610]()

## CobraDaemon: The RMI Server

The `CobraDaemon` is responsible for hosting local objects and making them available to remote clients. It inherits from `ThreadingTCPServer` to handle concurrent connections [cobra/__init__.py:521-522]().

### Object Sharing
Objects are shared using `shareObject(obj, name=None)`. This stores the object in a local dictionary and generates a URI that clients can use to connect [cobra/__init__.py:557-567]().

### Authentication
The daemon supports pluggable authentication via `setAuthModule(authobj)`. The authentication module must implement `authenticate(username, ticket)`, which is called during the `COBRA_AUTH` handshake [cobra/__init__.py:539-543, 612-626]().

### Internal Components Mapping
The following diagram bridges the conceptual "Server" components to their specific implementation classes and functions.

**Daemon Entity Map**
```mermaid
graph TD
    subgraph "Cobra Core Server"
        CD["CobraDaemon (cobra/__init__.py)"]
        CB["CobraRequestHandler (cobra/__init__.py)"]
        AM["AuthModule (setAuthModule)"]
    end

    subgraph "Internal State"
        OD["self.shared_objs (dict)"]
        AL["self.auth_module"]
    end

    CD -->|dispatches| CB
    CB -->|lookup| OD
    CB -->|validate| AM
    AM -->|stores| AL

    subgraph "Key Functions"
        CD_S["shareObject()"]
        CD_U["unshareObject()"]
        CB_H["handle()"]
        CB_D["_dispatchMessage()"]
    end

    CD_S -.-> CD
    CD_U -.-> CD
    CB_H -.-> CB
    CB_D -.-> CB
```
**Sources:** [cobra/__init__.py:521-575, 584-640]()

## Message Types and Protocol

Cobra defines several message types for communication [cobra/__init__.py:66-73]():

| Constant | Value | Description |
| --- | --- | --- |
| `COBRA_HELLO` | 0 | Initial handshake. |
| `COBRA_CALL` | 1 | Execute a method on a shared object. |
| `COBRA_GETATTR`| 2 | Retrieve an attribute value. |
| `COBRA_SETATTR`| 3 | Modify an attribute value. |
| `COBRA_ERROR` | 4 | Server-side exception returned to client. |
| `COBRA_GOODBYE`| 5 | Terminate connection. |
| `COBRA_AUTH` | 6 | Perform authentication. |
| `COBRA_NEWOBJ` | 7 | Return a new object reference (proxy). |

### Security Features
*   **nocobra decorator**: Methods decorated with `@nocobra` cannot be called remotely [cobra/__init__.py:154-156, 743-745]().
*   **newobj decorator**: Methods returning objects can be decorated with `@newobj` to automatically wrap the result in a `CobraProxy` on the client side [cobra/__init__.py:158-165, 186-188]().

**Sources:** [cobra/__init__.py:66-73, 154-165, 743-745]()

---

# Page: VivServer: Collaborative Workspace Sharing

# VivServer: Collaborative Workspace Sharing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cobra/__init__.py](cobra/__init__.py)
- [envi/codeflow.py](envi/codeflow.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/threads.py](envi/threads.py)
- [vivisect/__init__.py](vivisect/__init__.py)
- [vivisect/base.py](vivisect/base.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/tests/testvivisect.py](vivisect/tests/testvivisect.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)

</details>



VivServer provides the infrastructure for multi-user collaboration on binary analysis workspaces. It allows multiple clients to connect to a central server, share events in real-time, and synchronize analysis states. The system is built on the Cobra RMI framework and uses an event-driven model to ensure all participants see a consistent view of the `VivWorkspace`.

## VivServer Implementation

The `VivServer` class manages a collection of workspaces stored on disk and coordinates access to them via remote clients. It handles workspace loading, event distribution, and session management.

### Key Components and Data Flow

*   **Workspace Management**: Workspaces are identified by their name (usually the filename) and managed in `self.wsdict` [vivisect/remote/server.py:179]().
*   **Event Channels**: Each client connection creates an event channel. The server tracks these in `self.chandict` [vivisect/remote/server.py:180]().
*   **Persistence**: A maintenance thread periodically flushes events to disk using `vivisect.storage.basicfile.vivEventsAppendFile` to ensure analysis progress is not lost [vivisect/remote/server.py:207-214]().

### Core Functions

| Function | Description |
| --- | --- |
| `listWorkspaces()` | Returns a list of available workspaces in the server's directory [vivisect/remote/server.py:251](). |
| `addNewWorkspace(wsname, events)` | Creates a new workspace on the server from an initial set of events [vivisect/remote/server.py:239](). |
| `createEventChannel(wsname)` | Sets up a `VivChunkQueue` for a client to receive updates for a specific workspace [vivisect/remote/server.py:265](). |
| `getNextEvents(chanid)` | Retrieves the next batch of events from the channel's queue [vivisect/remote/server.py:304](). |

**VivServer Architecture**

```mermaid
graph TD
    subgraph "VivServer (Remote Process)"
        VS["VivServer Class"]
        WSD["wsdict: {wsname: wsinfo}"]
        CHD["chandict: {chanid: queue}"]
        MT["_maintThread (Cleanup)"]
        ST["_saveWorkspaceThread (Persistence)"]
    end

    subgraph "Workspace Storage"
        VIV[".viv Files"]
    end

    VS --> WSD
    VS --> CHD
    VS --> MT
    VS --> ST
    ST --> VIV
    
    C1["VivServerClient 1"] <==> VS
    C2["VivServerClient 2"] <==> VS
```
Sources: [vivisect/remote/server.py:164-214](), [vivisect/remote/server.py:239-304]()

## VivServerClient and Event Streaming

The `VivServerClient` acts as a local proxy for the remote `VivServer`. It is responsible for transparently redirecting workspace operations to the server and maintaining a local event queue for the UI or analysis engine to consume.

### Event Processing Lifecycle

1.  **Channel Creation**: The client calls `createEventChannel()` on the server [vivisect/remote/server.py:87]().
2.  **Streaming Thread**: A background thread `_eatServerEvents` is spawned [vivisect/remote/server.py:58]().
3.  **Chunked Retrieval**: The thread calls `server.getNextEvents()` which blocks on the server side until events are available or a timeout occurs [vivisect/remote/server.py:66]().
4.  **Local Queueing**: Events are placed into a local `queue.Queue` [vivisect/remote/server.py:72]().
5.  **Workspace Integration**: The local workspace consumes these events via `waitForEvent()`, updating its internal state (locations, xrefs, etc.) [vivisect/remote/server.py:142]().

**Client-Server Event Synchronization**

```mermaid
sequenceDiagram
    participant VW as VivWorkspace (Local)
    participant VSC as VivServerClient
    participant VS as VivServer (Remote)
    participant CQ as VivChunkQueue

    VSC->>VS: createEventChannel(wsname)
    VS-->>VSC: chanid
    loop _eatServerEvents
        VSC->>VS: getNextEvents(chanid)
        VS->>CQ: get(timeout)
        CQ-->>VS: event_list
        VS-->>VSC: event_list
        VSC->>VSC: q.put(event)
    end
    VW->>VSC: waitForEvent()
    VSC-->>VW: event
```
Sources: [vivisect/remote/server.py:40-75](), [vivisect/remote/server.py:142-148]()

## Transient Events and Collaboration

VivServer supports "Follow the Leader" functionality through transient events. These events are not saved to the `.viv` file but are broadcast to all connected clients to facilitate live collaboration.

*   **VTE_IAMLEADER**: Broadcasts that a specific user has started a leader session [vivisect/remote/server.py:332]().
*   **VTE_FOLLOWME**: Broadcasts the leader's current virtual address (VA) to all followers [vivisect/remote/server.py:346]().
*   **VTE_KILLLEADER**: Ends a leader session [vivisect/remote/server.py:339]().

The server tracks active leaders in the `wsinfo` tuple: `(lock, path, events, users, leaders, leaderloc)` [vivisect/remote/server.py:209]().

Sources: [vivisect/remote/server.py:322-358](), [vivisect/tests/testremote.py:105-137]()

## Abandonment and Cleanup

To prevent resource leaks from disconnected or crashed clients, `VivServer` implements an abandonment policy.

*   **VivChunkQueue**: The server-side queue tracks the last time it was accessed [vivisect/remote/server.py:414]().
*   **Maintenance Thread**: The `_maintThread` runs every second [vivisect/remote/server.py:193](). It checks every channel in `chandict`.
*   **Timeout**: If a queue has not been accessed for longer than `timeout_aban` (default 120 seconds), the server calls `cleanupChannel()` [vivisect/remote/server.py:203-204]().
*   **Cleanup**: `cleanupChannel()` removes the channel from `chandict` and cleans up any associated leader sessions [vivisect/remote/server.py:312-320]().

**Cleanup Logic**

| Entity | Cleanup Trigger | File:Line |
| --- | --- | --- |
| `VivChunkQueue` | `queue.abandoned(timeout)` | [vivisect/remote/server.py:203]() |
| `chandict` | `self.cleanupChannel(chan)` | [vivisect/remote/server.py:204]() |
| `leaders` | `chanleaders.pop(uuid)` | [vivisect/remote/server.py:318]() |

Sources: [vivisect/remote/server.py:193-205](), [vivisect/remote/server.py:312-320](), [vivisect/remote/server.py:414]()

---

# Page: visgraph: Graph Data Structures and Layouts

# visgraph: Graph Data Structures and Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/tests/__init__.py](envi/tests/__init__.py)
- [visgraph/graphcore.py](visgraph/graphcore.py)
- [visgraph/layouts/dynadag.py](visgraph/layouts/dynadag.py)
- [visgraph/tests/test_graphcore.py](visgraph/tests/test_graphcore.py)
- [visgraph/tests/test_layouts.py](visgraph/tests/test_layouts.py)
- [vivisect/analysis/generic/codeblocks.py](vivisect/analysis/generic/codeblocks.py)
- [vivisect/symboliks/archind.py](vivisect/symboliks/archind.py)
- [vivisect/symboliks/tests/__init__.py](vivisect/symboliks/tests/__init__.py)
- [vivisect/symboliks/tests/test_cache.py](vivisect/symboliks/tests/test_cache.py)
- [vivisect/tests/testcconvs.py](vivisect/tests/testcconvs.py)
- [vivisect/tests/testcodegraph.py](vivisect/tests/testcodegraph.py)
- [vivisect/tests/testvivgraph.py](vivisect/tests/testvivgraph.py)
- [vivisect/tools/graphutil.py](vivisect/tools/graphutil.py)

</details>



The `visgraph` library provides the foundational graph data structures, path analysis algorithms, and layout engines used throughout the Vivisect project. It is decoupled from the core analysis engine, allowing it to be used for generic graph modeling, though it contains specific optimizations for Control Flow Graphs (CFG) and hierarchical program structures.

### System Overview and Code Entities

The following diagram illustrates how the natural language concepts of "Nodes," "Edges," and "Layouts" map to specific classes and modules within the `visgraph` and `vivisect` packages.

**Graph Model Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Graph Structure"]
        B["Path Analysis"]
        C["Visual Layout"]
    end

    subgraph "Code Entity Space"
        A1["visgraph.graphcore.Graph"]
        A2["visgraph.graphcore.HierGraph"]
        B1["visgraph.pathcore"]
        B2["vivisect.tools.graphutil"]
        C1["visgraph.layouts.dynadag.DynadagLayout"]
        C2["visgraph.drawing.bezier"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B --- B2
    C --- C1
    C1 --- C2
```
**Sources:** [visgraph/graphcore.py:31-44](), [visgraph/layouts/dynadag.py:16-18](), [vivisect/tools/graphutil.py:12-13]()

---

## Graph Core and Path Analysis

The core of the library is defined in `graphcore.py`, which implements a property-graph model where both nodes and edges can store arbitrary metadata in dictionaries.

### Graph Models
*   **`Graph`**: The base class for directed graphs. Nodes are represented as `(nid, nprops)` tuples and edges as `(eid, n1, n2, eprops)` tuples [visgraph/graphcore.py:31-44]().
*   **`HierGraph`**: A subclass designed for hierarchical data, such as function CFGs, providing methods to calculate node weights (depth from roots) and identify root/leaf nodes [visgraph/graphcore.py:534-538]().
*   **Serialization**: Graphs support native JSON serialization via `toJson()` and `fromJson()` for persistence [visgraph/graphcore.py:61-69]().

### Path Analysis
The `pathcore` module and `graphutil.py` toolset provide complex traversal logic:
*   **State Management**: `visgraph.pathcore` manages path state during traversals, allowing for depth-limited searches and cycle detection [visgraph/pathcore.py:1-10]().
*   **Workspace Utilities**: `vivisect.tools.graphutil` provides high-level analysis such as `getLongPath` (finding the longest non-looping path) and `getCoveragePaths` (generating a set of paths that visit every node at least once) [vivisect/tools/graphutil.py:48-51](), [vivisect/tools/graphutil.py:124-132]().

For details, see [Graph Core and Path Analysis](#9.1).

**Sources:** [visgraph/graphcore.py:31-102](), [vivisect/tools/graphutil.py:22-132]()

---

## Dynadag Layout and Rendering

The primary layout engine in Vivisect is `DynadagLayout`, a multi-pass algorithm designed to produce clean, top-down hierarchical layouts for directed acyclic graphs (and graphs with cycles by temporary edge reversal).

### Layout Process Flow
The layout engine transforms an abstract graph into a set of coordinates and spline definitions.

**Dynadag Pipeline**
```mermaid
graph LR
    subgraph "Layout Pipeline"
        direction TB
        L1["_addGhostNodes()"]
        L2["_orderNodesByBary()"]
        L3["_bubSortNodes()"]
        L4["_scoochNodes()"]
    end

    Input["visgraph.graphcore.Graph"] --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> Output["SVG / Bezier Rendering"]
```
**Sources:** [visgraph/layouts/dynadag.py:16-27](), [visgraph/layouts/dynadag.py:166-170]()

### Key Components
*   **Layer Assignment**: Nodes are assigned to horizontal layers based on their hierarchical weight [visgraph/layouts/dynadag.py:171-175]().
*   **Ghost Nodes**: For edges that span multiple layers, "ghost nodes" are inserted to act as control points for edge routing, ensuring edges do not overlap nodes [visgraph/layouts/dynadag.py:211-216]().
*   **Barycenter Heuristic**: Nodes within a layer are ordered using the barycenter heuristic to minimize edge crossings [visgraph/layouts/dynadag.py:49-64]().
*   **Rendering Backends**: The `visgraph.drawing` package provides utilities for drawing the resulting graph, including `bezier.py` for calculating smooth edge curves [visgraph/layouts/dynadag.py:6-7]().

For details, see [Dynadag Layout and Rendering](#9.2).

**Sources:** [visgraph/layouts/dynadag.py:16-165](), [visgraph/layouts/dynadag.py:166-216]()

---

# Page: Graph Core and Path Analysis

# Graph Core and Path Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/tests/__init__.py](envi/tests/__init__.py)
- [visgraph/graphcore.py](visgraph/graphcore.py)
- [visgraph/tests/test_graphcore.py](visgraph/tests/test_graphcore.py)
- [visgraph/tests/test_layouts.py](visgraph/tests/test_layouts.py)
- [vivisect/analysis/generic/codeblocks.py](vivisect/analysis/generic/codeblocks.py)
- [vivisect/symboliks/archind.py](vivisect/symboliks/archind.py)
- [vivisect/symboliks/tests/__init__.py](vivisect/symboliks/tests/__init__.py)
- [vivisect/symboliks/tests/test_cache.py](vivisect/symboliks/tests/test_cache.py)
- [vivisect/tests/testcconvs.py](vivisect/tests/testcconvs.py)
- [vivisect/tests/testcodegraph.py](vivisect/tests/testcodegraph.py)
- [vivisect/tests/testvivgraph.py](vivisect/tests/testvivgraph.py)
- [vivisect/tools/graphutil.py](vivisect/tools/graphutil.py)

</details>



The `visgraph` and `vivisect.tools.graphutil` modules provide the foundational data structures and algorithms for graph manipulation and path analysis within the Vivisect framework. This system is used for everything from Control Flow Graph (CFG) visualization to complex path-sensitive static analysis.

## Graph Core Implementation

The `visgraph.graphcore` module defines the base `Graph` class and its hierarchical extension, `HierGraph`. These classes manage nodes, edges, and metadata using unique identifiers (NIDs and EIDs).

### The Graph Class
The `Graph` class is a generic container for directed graphs. It uses dictionaries to maintain mappings between nodes and edges, allowing for $O(1)$ lookup of properties and connectivity [visgraph/graphcore.py:31-45]().

| Entity | Representation | Components |
| --- | --- | --- |
| **Node** | `tuple` | `(nid, nodeprops)` where `nid` is a unique ID and `nodeprops` is a `dict` [visgraph/graphcore.py:36-39](). |
| **Edge** | `tuple` | `(eid, n1, n2, eprops)` where `n1` is the source NID and `n2` is the destination NID [visgraph/graphcore.py:41-43](). |
| **Metadata** | `dict` | Arbitrary graph-level key-value pairs [visgraph/graphcore.py:49-60](). |

### Serialization and Persistence
Graphs support JSON serialization for storage or transmission over the Cobra RMI framework.
* `toJson()`: Converts the graph to a JSON string [visgraph/graphcore.py:61-69]().
* `fromJson()`: Populates a graph instance from a JSON-compatible dictionary [visgraph/graphcore.py:90-100]().

### Hierarchical Graphs
The `HierGraph` (subclass of `Graph`) adds logic for "root nodes" and hierarchical weights.
* **Weights**: A node's weight is defined as the maximum path length from any root node to that node [vivisect/tests/testvivgraph.py:149-152]().
* **getHierNodeWeights()**: Calculates weights for all nodes, handling loops by tracking visited nodes during traversal [visgraph/graphcore.py:32-46]().

### Data Flow: Graph Serialization
The following diagram illustrates the flow of graph data from an active object to a serialized state.

**Graph Serialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Memory Graph"] --> B["JSON String"]
        B --> C["File System / Network"]
    end

    subgraph "Code Entity Space"
        GraphInstance["visgraph.graphcore.Graph"]
        GraphInstance -- "toJson()" --> JSONStr["json.dumps(graph_dict)"]
        JSONStr -- "File.write()" --> Disk["Disk Storage"]
        
        Disk -- "fromJsonFd(fd)" --> NewGraph["visgraph.graphcore.Graph"]
        NewGraph -- "addNode() / addEdge()" --> InternalState["self.nodes / self.edges"]
    end
```
Sources: [visgraph/graphcore.py:31-120]()

## Path Core and State Management

The `visgraph.pathcore` module provides utilities for managing paths as a tree of `PathNode` objects. This is critical for avoiding exponential path explosion during traversal.

### PathNode Structure
A `PathNode` represents a step in a path and maintains a reference to its `parent` node. This allows a single leaf node to represent an entire path back to the root by traversing parent links [visgraph/pathcore.py:12-13]().

Key functions in `pathcore.py`:
* `newPathNode(**props)`: Creates a new node in a path tree [vivisect/tools/graphutil.py:138]().
* `getPathToNode(pnode)`: Returns a list of `PathNode` objects from the root to the specified node [vivisect/tools/graphutil.py:151]().
* `getNodeProp(pnode, prop)`: Retrieves metadata (like `nid` or `eid`) associated with a path step [vivisect/tools/graphutil.py:114-116]().

## Workspace Graph Utilities

The `vivisect.tools.graphutil` module bridges `visgraph` with the `VivWorkspace`, providing high-level analysis functions for function Control Flow Graphs (CFGs).

### Path Discovery Algorithms

| Function | Description |
| --- | --- |
| `getLongPath(g)` | Yields the longest path through a graph, starting from root nodes and working backwards from leaves based on node weights [vivisect/tools/graphutil.py:48-108](). |
| `getCoveragePaths(fgraph)` | Generates a minimal set of paths required to visit every node in the graph. It terminates branches that re-merge with previously traversed paths [vivisect/tools/graphutil.py:124-175](). |
| `getCodePathsThru(fgraph, va)` | Yields all paths that specifically pass through a target virtual address [vivisect/tools/graphutil.py:177-196](). |

### Node Weight Histograms
The `getNodeWeightHisto(g)` function categorizes nodes by their hierarchical depth. It returns:
1. `weights_to_node`: Map of weight to list of nodes.
2. `nodes_to_weight`: Map of node ID to its calculated weight.
3. `leaves`: Map of weight to nodes that have no outgoing edges [vivisect/tools/graphutil.py:22-46]().

### Code Entity Association: Path Analysis
This diagram maps the conceptual "path through code" to the specific classes and functions used in `graphutil.py`.

**Path Traversal Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Step1["Start at Entry"] --> Step2["Follow Branches"]
        Step2 --> Step3["Reach Exit / Loop"]
    end

    subgraph "Code Entity Space"
        VW["VivWorkspace"] -- "getFunctionGraph(fva)" --> FGraph["visgraph.graphcore.Graph"]
        FGraph -- "passed to" --> GCP["graphutil.getCoveragePaths"]
        GCP -- "uses" --> PN["visgraph.pathcore.newPathNode"]
        PN -- "parent link" --> PN_Prev["Previous PathNode"]
        GCP -- "yields" --> PathList["List of (nid, eid)"]
    end
```
Sources: [vivisect/tools/graphutil.py:124-175](), [visgraph/graphcore.py:31-45]()

## Integration with Function Analysis

Graph analysis is a "mandatory" part of the function analysis pipeline. The `vivisect.analysis.generic.codeblocks` module uses flow analysis to identify the boundaries of code blocks, which then become the nodes in the `visgraph` representations.

### Block Discovery Process
1. **Recursive Disassembly**: The analyzer walks forward from a function entry point [vivisect/analysis/generic/codeblocks.py:17-42]().
2. **Edge Identification**: Branch instructions (except procedural calls or derefs) trigger the creation of new block boundaries [vivisect/analysis/generic/codeblocks.py:91-108]().
3. **Block Finalization**: Once all paths are exhausted, `vw.addCodeBlock` is called to commit the nodes to the workspace [vivisect/analysis/generic/codeblocks.py:144-155]().

Sources: [vivisect/analysis/generic/codeblocks.py:1-165](), [vivisect/tools/graphutil.py:1-200](), [visgraph/graphcore.py:1-150]()

---

# Page: Dynadag Layout and Rendering

# Dynadag Layout and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/qt/html.py](envi/qt/html.py)
- [envi/qt/memcanvas.py](envi/qt/memcanvas.py)
- [envi/qt/memory.py](envi/qt/memory.py)
- [visgraph/layouts/dynadag.py](visgraph/layouts/dynadag.py)
- [vivisect/qt/ctxmenu.py](vivisect/qt/ctxmenu.py)
- [vivisect/qt/funcgraph.py](vivisect/qt/funcgraph.py)
- [vivisect/qt/main.py](vivisect/qt/main.py)
- [vivisect/qt/memory.py](vivisect/qt/memory.py)
- [vivisect/qt/remote.py](vivisect/qt/remote.py)

</details>



The **DynadagLayout** algorithm is the primary hierarchical layout engine used in Vivisect for rendering directed acyclic graphs (DAGs), most notably function control-flow graphs (CFGs). It implements a multi-stage pipeline to organize nodes into discrete layers, minimize edge crossings using barycenter heuristics, and route edges through "ghost nodes" to support complex curves and avoid node overlaps.

## Algorithm Overview

The layout process is managed by the `DynadagLayout` class in `visgraph.layouts.dynadag`. The algorithm follows a structured flow to transform a raw graph into a positioned set of visual elements.

### 1. Layer Assignment and Ghost Node Insertion
Before positioning, the algorithm ensures that every edge spans exactly one layer. If an edge connects nodes in non-adjacent layers (e.g., Layer 1 to Layer 3), the algorithm performs "ghost node insertion."

*   **Ghost Nodes**: For any edge where the source weight $x$ and destination weight $y$ satisfy $x + 1 < y$, the original edge is deleted and replaced by a chain of ghost nodes at each intermediate layer [visgraph/layouts/dynadag.py:212-216]().
*   **Loop Handling**: Special logic exists for "reverse" edges (loops). For single-block loops, a ghost node is added at the same weight to facilitate the loop-back visualization [visgraph/layouts/dynadag.py:187-194]().

### 2. Barycenter Ordering
To minimize edge crossings, the algorithm reorders nodes within each layer using a barycenter heuristic.
*   **Barycenter Calculation**: For each node, a `barycenter` value is calculated as the average `layerpos` (horizontal index) of all connected nodes (both upstream and downstream) [visgraph/layouts/dynadag.py:49-64]().
*   **Iterative Refinement**: The reordering is performed multiple times (default 10 iterations) to stabilize the layout [visgraph/layouts/dynadag.py:67-79]().

### 3. Optimization (Scooch and Bubble Sort)
After the initial barycenter pass, the layout is further refined:
*   **Bubble Sort**: The `_bubSortNodes` function attempts to swap adjacent nodes within a layer. If a swap reduces the "crossing score" (the number of edges that intersect), the swap is kept [visgraph/layouts/dynadag.py:127-165]().
*   **Scooch Optimization**: A "scooch" phase (Left/Right) shifts nodes horizontally to reduce edge tension and improve vertical alignment.

### 4. Coordinate Assignment
Finally, the algorithm calculates absolute `x, y` coordinates based on node sizes and configured padding (`width_pad` and `height_pad`) [visgraph/layouts/dynadag.py:25-47]().

| Feature | Implementation |
| :--- | :--- |
| **Class** | `DynadagLayout` [visgraph/layouts/dynadag.py:16]() |
| **Layering** | Based on node "weight" metadata |
| **Edge Routing** | Polyline/Bezier via Ghost Nodes |
| **Cross-Reduction** | Barycenter + Bubble Sort |

Sources: [visgraph/layouts/dynadag.py:1-220]()

---

## Rendering Backends

The output of the Dynadag algorithm is rendered through the Vivisect Qt interface, primarily within the Function Graph view.

### SVG and Bezier Rendering
Vivisect uses SVG (Scalable Vector Graphics) for the graph canvas. Edges are rendered as `polyline` elements in the HTML/JS frontend [envi/qt/html.py:223-239]().
*   **Edge Highlighting**: JavaScript functions `plineover` and `plineout` handle interactive highlighting when the user mouses over an edge [envi/qt/html.py:215-221]().
*   **Bezier Curves**: While basic lines are polylines, the system supports `visgraph.drawing.bezier` for smoother edge transitions through ghost node points [visgraph/layouts/dynadag.py:6]().

### The QtWebEngine Pipeline
The graph is rendered inside a `QWebEngineView`. This allows Vivisect to combine standard HTML/CSS for code blocks with SVG for the graph structure.
*   **Canvas Integration**: `VQVivFuncgraphCanvas` manages the interaction between the Python workspace and the JavaScript-based rendering engine [vivisect/qt/funcgraph.py:36-43]().
*   **Memory Rendering**: Code blocks are dynamically injected into the HTML DOM. The `renderMemory` function in the canvas generates the necessary HTML for each basic block and places it within a `codeblock` div [vivisect/qt/funcgraph.py:122-149]().

### Visual Entity Mapping
The following diagram bridges the high-level layout concepts to the specific classes and functions in the codebase.

**Layout and Rendering Logic Flow**
```mermaid
graph TD
    subgraph "visgraph (Layout Engine)"
        D[DynadagLayout] --> G[("_addGhostNodes()")]
        G --> B[("_orderNodesByBary()")]
        B --> S[("_bubSortNodes()")]
    end

    subgraph "vivisect.qt (UI Glue)"
        FGV[VQVivFuncgraphView] --> FGC[VQVivFuncgraphCanvas]
        FGC --> RM[("renderMemory()")]
    end

    subgraph "envi.qt (Browser Backend)"
        RM --> VQMC[VQMemoryCanvas]
        VQMC --> JS[("runJavaScript()")]
        JS --> HTML["envi/qt/html.py (Template)"]
    end

    D -- "Positions" --> FGV
```
Sources: [visgraph/layouts/dynadag.py:16-166](), [vivisect/qt/funcgraph.py:36-150](), [envi/qt/memcanvas.py:31-131](), [envi/qt/html.py:6-246]()

---

## Interactive Features

The rendering system supports several interactive features to assist in reverse engineering:

### Navigation and Hotkeys
The Function Graph inherits from `VivCanvasBase`, providing a suite of hotkeys for code manipulation [vivisect/qt/memory.py:26-67]().
*   **'n'**: Rename the current location [vivisect/qt/memory.py:41]().
*   **'g'**: Get location details [vivisect/qt/memory.py:42]().
*   **Shift + Mouse Move**: Smooth panning of the graph via `window.scrollBy` in JavaScript [vivisect/qt/funcgraph.py:80-97]().

### Context Menus
Right-clicking in the graph triggers `buildContextMenu`, which provides options for:
*   **Xrefs**: Viewing cross-references to and from the selected address [vivisect/qt/ctxmenu.py:114-143]().
*   **Function Analysis**: Re-analyzing codeblocks or showing the call graph [vivisect/qt/ctxmenu.py:178-179]().
*   **Emulator State**: Running a lightweight emulator to the current point to show register values [vivisect/qt/ctxmenu.py:17-54]().

### Code Entity Association
This diagram shows how user interactions in the GUI are mapped to the underlying workspace operations.

**GUI Interaction to Workspace Mapping**
```mermaid
graph LR
    User(["User Click/Hotkey"]) --> Canvas["VQVivFuncgraphCanvas"]
    Canvas --> Hotkey["VQVivFuncgraphView.hotkey()"]
    
    subgraph "Workspace Operations"
        Hotkey --> MC["vw.makeCode()"]
        Hotkey --> MF["vw.makeFunction()"]
        Hotkey --> MN["vw.makeName()"]
    end
    
    Canvas --> CMenu["vivisect.qt.ctxmenu.buildContextMenu"]
    CMenu --> Emu["printEmuState()"]
    Emu --> Workspace["VivWorkspace.getEmulator()"]
```
Sources: [vivisect/qt/funcgraph.py:154-168](), [vivisect/qt/memory.py:192-206](), [vivisect/qt/ctxmenu.py:89-113](), [vivisect/qt/main.py:143-158]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [TESTING.md](TESTING.md)
- [envi/tests/test_expression.py](envi/tests/test_expression.py)
- [vdb/recon/__init__.py](vdb/recon/__init__.py)
- [vdb/recon/sniper.py](vdb/recon/sniper.py)
- [vdb/tests/testrecon.py](vdb/tests/testrecon.py)
- [vdb/tests/teststalker.py](vdb/tests/teststalker.py)
- [vivisect/tests/linux_amd64_chown_data.py](vivisect/tests/linux_amd64_chown_data.py)
- [vivisect/tests/linux_amd64_libc_2_27_data.py](vivisect/tests/linux_amd64_libc_2_27_data.py)
- [vivisect/tests/linux_amd64_libstdc_data.py](vivisect/tests/linux_amd64_libstdc_data.py)
- [vivisect/tests/linux_amd64_ls_data.py](vivisect/tests/linux_amd64_ls_data.py)
- [vivisect/tests/linux_arm_sh_data.py](vivisect/tests/linux_arm_sh_data.py)
- [vivisect/tests/linux_i386_libc_2_13_data.py](vivisect/tests/linux_i386_libc_2_13_data.py)
- [vivisect/tests/linux_i386_libstdc_data.py](vivisect/tests/linux_i386_libstdc_data.py)
- [vivisect/tests/openbsd_amd64_ls_data.py](vivisect/tests/openbsd_amd64_ls_data.py)
- [vivisect/tests/qnx_arm_ksh_data.py](vivisect/tests/qnx_arm_ksh_data.py)
- [vivisect/tests/testelf.py](vivisect/tests/testelf.py)

</details>



The Vivisect project utilizes a multi-layered testing infrastructure to ensure the stability of its binary analysis engine, architecture emulation, and debugging frameworks. The suite ranges from low-level instruction emulation tests to high-level "stability" tests that verify analysis consistency against known-good data for various executable formats.

## Test Suite Organization

Testing is distributed across the major sub-packages of the repository. The infrastructure primarily relies on the standard Python `unittest` framework and is designed to be executed via `python3 -m unittest discover` [[.circleci/config.yml:24-24]()] [[TESTING.md:1-1]]().

### Core Components
*   **Architecture Emulation (`envi`):** Tests for instruction decoding, register state, and memory effects across supported ISAs (ARM, i386, amd64, etc.).
*   **Workspace Analysis (`vivisect`):** Tests for format parsers (PE, ELF, Mach-O), symboliks, calling conventions, and the analysis pipeline.
*   **Debugger Framework (`vtrace` / `vdb`):** Tests for breakpoint hit logic, thread management, memory access, and the "Stalker" code coverage tool.
*   **Stability Testing:** A specialized framework that compares current analysis results (functions, names, imports, relocations) against a "golden" baseline.

For details on the organization of analysis and architecture tests, see [Vivisect and envi Test Suites](#10.1).

---

## Stability Testing and Binary Data

Vivisect employs "Stability Tests" to prevent regressions in its analysis engine. Instead of just checking for crashes, these tests perform a full analysis of a binary and compare the resulting workspace metadata against pre-computed ground truth.

### The ELF Stability Suite
The `ELFTests` class in `vivisect/tests/testelf.py` [[vivisect/tests/testelf.py:60-60]()] demonstrates this pattern. It iterates through a collection of binaries across different architectures (Linux amd64, Linux i386, QNX ARM, OpenBSD amd64) [[vivisect/tests/testelf.py:63-77]()] and validates:
*   **Functions:** Ensuring all expected functions are discovered.
*   **Names:** Comparing symbol names while ignoring minor duplicate suffixes [[vivisect/tests/testelf.py:36-51]()].
*   **Imports/Exports:** Validating the resolution of dynamic symbols [[vivisect/tests/testelf.py:56-57]()].
*   **ELF PLT Uniformity:** A specialized check `do_check_elfplt` ensures that Procedure Linkage Table entries are identified uniformly [[vivisect/tests/testelf.py:110-151]()].

### Data Files
Baseline data is stored in Python modules (e.g., `linux_amd64_ls_data.py`) which contain dictionaries of expected addresses and symbols [[vivisect/tests/linux_amd64_ls_data.py:1-125]()]. These baselines are generated for various common libraries and utilities:
*   `libc` (multiple versions/archs) [[vivisect/tests/linux_amd64_libc_2_27_data.py:1-1]()].
*   `libstdc++` [[vivisect/tests/linux_amd64_libstdc_data.py:1-1]()].
*   System utilities like `ls`, `sh`, and `chown` [[vivisect/tests/linux_arm_sh_data.py:1-1]()] [[vivisect/tests/linux_amd64_chown_data.py:1-1]]().

---

## CI/CD and Coverage Configuration

The project uses automated pipelines to ensure code quality across different Python versions and platforms.

### CircleCI Configuration
The primary CI pipeline is defined in `.circleci/config.yml` [[.circleci/config.yml:1-1]()].
*   **Environment:** Uses a Docker image (e.g., `cimg/python:3.11.4`) [[.circleci/config.yml:51-51]()].
*   **External Data:** Clones a separate repository, `vivtestfiles`, to provide the large binary blobs required for stability testing [[.circleci/config.yml:34-34]()].
*   **Multi-arch Support:** Installs `i386` libraries on the runner to support testing 32-bit emulation and debugging components [[.circleci/config.yml:38-40]()].

### GitHub Actions
GitHub Actions are utilized for auxiliary tasks, such as linting and style enforcement (e.g., `.github/workflows/style.yml`), ensuring the codebase adheres to project standards before merging.

### Testing Architecture Overview

The following diagram illustrates the relationship between the test runners, the analysis engine, and the stability data.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "CI_Environment"
        RUNNER["unittest discover"]
        VTEST["vivtestfiles (Binaries)"]
    end

    subgraph "Vivisect_Package"
        VCLI["VivCli / VivWorkspace"]
        ELF_P["Elf Parser"]
        AMODS["Analysis Modules"]
    end

    subgraph "Stability_Baselines"
        LS_DATA["linux_amd64_ls_data"]
        LIBC_DATA["linux_i386_libc_data"]
    end

    RUNNER --> VCLI
    VCLI --> VTEST
    VCLI --> ELF_P
    VCLI --> AMODS
    
    RUNNER --> LS_DATA
    RUNNER --> LIBC_DATA
    
    RUNNER -- "Compares Result vs Baseline" --> VCLI
```
Sources: [[vivisect/tests/testelf.py:81-98]()], [[.circleci/config.yml:24-34]()]

---

## Debugger and Recon Testing

The `vtrace` and `vdb` test suites focus on the interaction between the debugger and live processes. This includes testing the "Recon" subsystem, which monitors library calls.

### Recon Subsystem
The Recon system uses `ReconBreak` (a subclass of `vt_breakpoints.Breakpoint`) to intercept well-known library calls [[vdb/recon/__init__.py:101-105]()]. Tests in `vdb/tests/testrecon.py` verify that:
*   Calling conventions are correctly detected for the platform (e.g., `stdcall` for Windows i386, `sysvamd64call` for Linux amd64) [[vdb/recon/__init__.py:20-24]()].
*   Arguments are correctly extracted and formatted as strings, pointers, or integers [[vdb/recon/__init__.py:26-76]()].

For details on debugger-specific testing, see [vtrace and vdb Test Suites](#10.2).

**Recon Breakpoint Logic**
```mermaid
graph LR
    subgraph "vtrace_Entity_Space"
        TR["vtrace.Trace"]
        BP["vtrace.breakpoints.Breakpoint"]
    end

    subgraph "vdb_Recon_Logic"
        RB["vdb.recon.ReconBreak"]
        GETA["getArgs()"]
        REPR["reprargs()"]
    end

    RB -- "inherits" --> BP
    RB -- "uses" --> GETA
    RB -- "uses" --> REPR
    GETA -- "queries" --> TR
    REPR -- "reads memory" --> TR
```
Sources: [[vdb/recon/__init__.py:101-105]()], [[vdb/recon/__init__.py:119-123]()], [[vdb/recon/__init__.py:26-32]()]

---

## Child Pages
- [Vivisect and envi Test Suites](#10.1): Detailed breakdown of architecture emulation tests and binary analysis stability checks.
- [vtrace and vdb Test Suites](#10.2): Detailed coverage of debugger backend testing, breakpoint stability, and the Stalker tool.

Sources:
- CI/CD: [[.circleci/config.yml:1-74]()]
- ELF Testing: [[vivisect/tests/testelf.py:1-151]()]
- Recon Infrastructure: [[vdb/recon/__init__.py:1-150]()]
- Data Baselines: [[vivisect/tests/linux_amd64_ls_data.py:1-130]()], [[vivisect/tests/linux_amd64_chown_data.py:1-108]()]

---

# Page: Vivisect and envi Test Suites

# Vivisect and envi Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envi/archs/amd64/disasm.py](envi/archs/amd64/disasm.py)
- [envi/archs/amd64/opcode64.py](envi/archs/amd64/opcode64.py)
- [envi/archs/arm/__init__.py](envi/archs/arm/__init__.py)
- [envi/archs/arm/const.py](envi/archs/arm/const.py)
- [envi/archs/arm/disasm.py](envi/archs/arm/disasm.py)
- [envi/archs/arm/emu.py](envi/archs/arm/emu.py)
- [envi/archs/arm/regs.py](envi/archs/arm/regs.py)
- [envi/archs/i386/disasm.py](envi/archs/i386/disasm.py)
- [envi/archs/i386/opcode86.py](envi/archs/i386/opcode86.py)
- [envi/archs/i386/opconst.py](envi/archs/i386/opconst.py)
- [envi/archs/thumb16/disasm.py](envi/archs/thumb16/disasm.py)
- [envi/tests/test_arch_amd64.py](envi/tests/test_arch_amd64.py)
- [envi/tests/test_arch_arm.py](envi/tests/test_arch_arm.py)
- [envi/tests/test_arch_i386.py](envi/tests/test_arch_i386.py)
- [vivisect/analysis/arm/emulation.py](vivisect/analysis/arm/emulation.py)
- [vivisect/analysis/generic/linker.py](vivisect/analysis/generic/linker.py)
- [vivisect/impapi/windows/i386.py](vivisect/impapi/windows/i386.py)
- [vivisect/storage/basicfile.py](vivisect/storage/basicfile.py)
- [vivisect/symboliks/tests/test_analysis.py](vivisect/symboliks/tests/test_analysis.py)
- [vivisect/symboliks/tests/test_archind.py](vivisect/symboliks/tests/test_archind.py)
- [vivisect/symboliks/tests/test_effects.py](vivisect/symboliks/tests/test_effects.py)
- [vivisect/symboliks/tests/test_walkTree.py](vivisect/symboliks/tests/test_walkTree.py)
- [vivisect/tests/linux_amd64_chown_data.py](vivisect/tests/linux_amd64_chown_data.py)
- [vivisect/tests/linux_amd64_libc_2_27_data.py](vivisect/tests/linux_amd64_libc_2_27_data.py)
- [vivisect/tests/linux_amd64_libstdc_data.py](vivisect/tests/linux_amd64_libstdc_data.py)
- [vivisect/tests/linux_amd64_ls_data.py](vivisect/tests/linux_amd64_ls_data.py)
- [vivisect/tests/linux_arm_sh_data.py](vivisect/tests/linux_arm_sh_data.py)
- [vivisect/tests/linux_i386_libc_2_13_data.py](vivisect/tests/linux_i386_libc_2_13_data.py)
- [vivisect/tests/linux_i386_libstdc_data.py](vivisect/tests/linux_i386_libstdc_data.py)
- [vivisect/tests/openbsd_amd64_ls_data.py](vivisect/tests/openbsd_amd64_ls_data.py)
- [vivisect/tests/qnx_arm_ksh_data.py](vivisect/tests/qnx_arm_ksh_data.py)
- [vivisect/tests/testelf.py](vivisect/tests/testelf.py)
- [vivisect/tests/testmemory.py](vivisect/tests/testmemory.py)
- [vivisect/tests/teststorage.py](vivisect/tests/teststorage.py)
- [vivisect/tests/testvivisect_multi.py](vivisect/tests/testvivisect_multi.py)

</details>



The Vivisect and envi test suites provide a comprehensive framework for ensuring the stability, correctness, and performance of the binary analysis workspace and the underlying architecture abstraction layer. These tests range from low-level opcode disassembly and emulation verification to high-level workspace analysis consistency checks.

## Overview of Test Organization

The testing infrastructure is split primarily between the `envi` package (focused on CPU architecture fidelity) and the `vivisect` package (focused on binary parsing, analysis modules, and symbolic execution).

### Test Component Mapping

The following diagram bridges the natural language functional areas to the specific code entities and test files responsible for them.

**Diagram: Testing Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Architecture Fidelity"]
        B["Binary Format Stability"]
        C["Symbolic Execution"]
        D["Workspace Analysis"]
    end

    subgraph "Code Entity Space"
        A --> E["envi/tests/test_arch_*.py"]
        A --> F["envi/tests/armthumb_tests.py"]
        B --> G["vivisect/tests/testelf.py"]
        B --> H["vivisect/tests/testpe.py"]
        B --> I["vivisect/tests/testmacho.py"]
        C --> J["vivisect/symboliks/tests/"]
        D --> K["vivisect/tests/teststability.py"]
    end

    E -- "Uses" --> L["envi.Emulator"]
    G -- "Uses" --> M["vivisect.cli.VivCli"]
    J -- "Tests" --> N["SymbolikAnalysisContext"]
```
Sources: `envi/tests/test_arch_arm.py` [1-30](), `vivisect/tests/testelf.py` [6-25](), `vivisect/symboliks/tests/test_analysis.py` [1-10]()

---

## envi Architecture Tests

The `envi` test suite ensures that disassemblers and emulators correctly handle the complexities of various instruction sets.

### ARM and Thumb Stability
The ARM test suite (`envi/tests/test_arch_arm.py`) is one of the most extensive, covering ARMv4 through ARMv8, including Thumb and Thumb2 [envi/archs/arm/const.py:10-41]().

*   **Disassembly Verification**: Validates that raw bytes are parsed into the correct mnemonics and operand types [envi/tests/test_arch_arm.py:125-180]().
*   **Emulation State**: Uses "emutests" to verify register and flag changes (e.g., `PSR_N`, `PSR_Z`, `PSR_C`, `PSR_V`) after instruction execution [envi/tests/test_arch_arm.py:128-137]().
*   **Mode Switching**: Tests the transition between ARM and Thumb modes, specifically verifying that the `PSR_T_bit` is correctly managed during `BLX` or `BX` instructions [envi/archs/arm/emu.py:37-51](), [vivisect/analysis/arm/emulation.py:133-135]().

### Intel (i386 and amd64) Tests
The Intel suites (`envi/tests/test_arch_i386.py` and `envi/tests/test_arch_amd64.py`) verify the multi-table disassembly logic used by the x86 family.

*   **Prefix Handling**: Tests the interaction of `REX`, `LOCK`, `REP`, and `Operand Size` prefixes [envi/archs/i386/disasm.py:22-38]().
*   **Opcode Tables**: Validates that `opcode86.py` and `opcode64.py` correctly map bytes to `envi.Opcode` objects [envi/archs/i386/opcode86.py:6-77]().

| Test Category | Target Module | Key Verification Point |
|---|---|---|
| **Single Byte** | `i386SingleByteOpcodes` | Basic arithmetic and stack ops (e.g., `PUSH`, `POP`, `INC`) |
| **Multi-Byte** | `i386MultiByteOpcodes` | Complex extensions (e.g., `SSE`, `AVX`, `CMPXCH8B`) |
| **Addressing** | `i386RegOper` / `i386ImmOper` | SIB byte decoding and displacement calculations |

Sources: `envi/tests/test_arch_i386.py` [10-120](), `envi/archs/i386/disasm.py` [184-240](), `envi/archs/amd64/opcode64.py` [91-140]()

---

## Vivisect Stability Testing

Vivisect uses a "baseline stability" approach. Test data is generated from known-good analysis results and compared against the current state of the engine.

### ELF Stability Data (`testelf.py`)
The ELF test suite maintains stability data for multiple architectures (AMD64, i386, ARM) across different OS flavors (Linux, QNX, OpenBSD) [vivisect/tests/testelf.py:63-77]().

**Data Flow: ELF Analysis Validation**
```mermaid
sequenceDiagram
    participant H as helpers.getTestPath
    participant V as VivCli
    participant A as AnalysisModules
    participant T as ELFTests

    T->>H: Request Binary Path (e.g., linux_arm_sh)
    H-->>T: Return File Path
    T->>V: loadFromFile(fn)
    T->>A: run analyze(vw)
    Note over A: elfplt, pointers, relocations
    T->>T: compare(vw.getNames(), baseline_data)
    T->>T: do_check_elfplt(vw)
```
Sources: `vivisect/tests/testelf.py` [28-35](), [81-98]()

*   **Function Consistency**: Ensures that `elfplt` analysis correctly identifies PLT thunks and creates functions at the expected addresses [vivisect/tests/testelf.py:110-150]().
*   **Name Normalization**: The `cmpnames` function ignores duplicate suffix patterns (like `_0`, `_1`) to ensure that processing order does not cause test failures [vivisect/tests/testelf.py:36-52]().

### Symboliks and Calling Conventions
Testing for the symbolic execution engine (`vivisect/symboliks/tests/`) focuses on AST reduction and effect propagation.

*   **test_analysis.py**: Verifies that `SymbolikAnalysisContext` can correctly walk paths and identify global writes or return values [vivisect/symboliks/tests/test_analysis.py]().
*   **test_effects.py**: Ensures that `SetVariable` and `WriteMemory` effects are correctly translated from architecture-specific opcodes [vivisect/symboliks/tests/test_effects.py]().
*   **Calling Conventions**: Tests verify that the `ArmArchitectureProcedureCall` (AAPCS) and other conventions correctly identify arguments and return values [envi/archs/arm/emu.py:28-54](), [vivisect/analysis/arm/emulation.py:159-183]().

---

## Stability Framework (`teststability.py`)

The stability framework is designed to prevent regressions in code-flow analysis. It relies on `stabilitydata/`, which contains pickled or JSON-serialized workspace states.

### Implementation Details
1.  **Workspace Loading**: Tests initialize a `VivCli` instance and load a sample binary [vivisect/tests/testelf.py:85-87]().
2.  **Analysis Execution**: A standard pipeline of modules (e.g., `vivisect.analysis.elf`, `vivisect.analysis.generic.pointers`) is executed [vivisect/tests/testelf.py:28-35]().
3.  **Heuristic Checks**:
    *   **PLT Heuristics**: Validates that the distance between PLT functions is uniform [vivisect/tests/testelf.py:126-150]().
    *   **Switch Case Discovery**: Tests that `analyzeTB`, `analyzeADDPC`, and `analyzeSUBPC` correctly identify jump tables in ARM/Thumb code [vivisect/analysis/arm/emulation.py:67-108]().

### Key Verification Functions
*   `check_vw_data`: Compares observed workspace data (names, imports, exports) against a baseline [vivisect/tests/testelf.py:152-185]().
*   `do_check_elfplt`: Iterates through PLT sections to ensure all entries were promoted to functions [vivisect/tests/testelf.py:110-125]().

Sources: `vivisect/tests/testelf.py` [110-185](), `vivisect/analysis/arm/emulation.py` [22-132]()

---

# Page: vtrace and vdb Test Suites

# vtrace and vdb Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.circleci/config.yml](.circleci/config.yml)
- [CHANGELOG.rst](CHANGELOG.rst)
- [envi/expression.py](envi/expression.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [vdb/__init__.py](vdb/__init__.py)
- [vdb/recon/__init__.py](vdb/recon/__init__.py)
- [vdb/recon/sniper.py](vdb/recon/sniper.py)
- [vdb/tests/testrecon.py](vdb/tests/testrecon.py)
- [vivisect/analysis/generic/switchcase.py](vivisect/analysis/generic/switchcase.py)
- [vtrace/__init__.py](vtrace/__init__.py)
- [vtrace/breakpoints.py](vtrace/breakpoints.py)
- [vtrace/notifiers.py](vtrace/notifiers.py)
- [vtrace/platforms/base.py](vtrace/platforms/base.py)
- [vtrace/platforms/linux.py](vtrace/platforms/linux.py)
- [vtrace/platforms/posix.py](vtrace/platforms/posix.py)
- [vtrace/tests/__init__.py](vtrace/tests/__init__.py)
- [vtrace/tests/testbasic.py](vtrace/tests/testbasic.py)
- [vtrace/tests/tests_breakpoints.py](vtrace/tests/tests_breakpoints.py)
- [vtrace/tests/testthread.py](vtrace/tests/testthread.py)
- [vtrace/tests/testwritemem.py](vtrace/tests/testwritemem.py)

</details>



The `vtrace` and `vdb` test suites provide a robust infrastructure for validating the programmatic debugger and its interactive shell. These tests ensure that platform-specific debugging primitives—such as process execution, memory manipulation, thread management, and breakpoint hits—behave consistently across supported operating systems (Linux, Windows, and macOS).

## Test Infrastructure Overview

The testing framework relies on a combination of Python unit tests and compiled "helper" programs located in the `mains/` directory. These helper programs serve as debug targets that exhibit specific behaviors (e.g., spawning threads, writing to specific memory locations) which the test suite then validates.

### Core Test Modules

| Test Module | Purpose | Key Components |
| --- | --- | --- |
| `vtrace.tests.testbasic` | Validates basic execution and attachment. | `TestVtraceBasic` |
| `vtrace.tests.tests_breakpoints` | Tests breakpoint lifecycle and custom code execution. | `BreakpointTests` |
| `vtrace.tests.testthread` | Verifies thread creation, identification, and exit events. | `ThreadTests` |
| `vtrace.tests.testwritemem` | Ensures memory can be read/written across process boundaries. | `WriteMemTests` |
| `vdb.tests.testrecon` | Validates `vdb` reconnaissance and stalker features. | `ReconTests` |

Sources: `vtrace/tests/testbasic.py`(), `vtrace/tests/tests_breakpoints.py`(), `vtrace/tests/testthread.py`(), `vtrace/tests/testwritemem.py`(), `vdb/tests/testrecon.py`()

## Breakpoint and Event Testing

The breakpoint test suite validates the `vtrace.breakpoints.Breakpoint` lifecycle. It ensures that breakpoints can be resolved from expressions (using `envi.expression`) and that they correctly trigger notifiers.

### Implementation Details
*   **Expression Resolution**: Tests verify that `Breakpoint.resolveAddress` correctly interacts with the `Trace` object's `SymbolResolver` [vtrace/breakpoints.py:92-115]().
*   **Breakpoint Code**: The suite tests the execution of custom Python code strings attached to breakpoints via `Breakpoint.setBreakpointCode` [vtrace/breakpoints.py:129-138]().
*   **OneTimeBreak**: Validates that `vtrace.OneTimeBreak` correctly removes itself from the tracer after a single hit [vtrace/breakpoints.py:183-192]().

### Breakpoint Lifecycle Diagram
This diagram illustrates the flow from defining a breakpoint to it being hit and executing custom code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Define Breakpoint"]
        B["Resolve Address"]
        C["Hit Breakpoint"]
        D["Execute Custom Logic"]
    end

    subgraph "Code Entity Space"
        A1["vtrace.breakpoints.Breakpoint(expression)"]
        B1["vtrace.breakpoints.Breakpoint.resolveAddress(trace)"]
        C1["vtrace.notifiers.Notifier.notify(NOTIFY_BREAK)"]
        D1["vtrace.breakpoints.Breakpoint.notify() -> exec(cobj)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    A1 -.-> B1
    B1 -.-> C1
    C1 -.-> D1
```
Sources: `vtrace/breakpoints.py:16-170`(), `vtrace/notifiers.py:39-48`()

## Thread and Process Management Tests

`testthread.py` and `testbasic.py` focus on the stability of the `vtrace.platforms.base.TracerBase` implementation across different OS schedulers.

*   **Thread Identification**: Tests verify that `NOTIFY_CREATE_THREAD` events correctly populate the `ThreadId` metadata [vtrace/notifiers.py:80-82]().
*   **Process Execution**: `testbasic.py` uses `Trace.execute()` to spawn targets and validates that the `pid` is correctly captured in `TracerBase._justAttached` [vtrace/platforms/base.py:96-105]().
*   **Signal Handling**: Validates that signals (like `SIGTRAP` on Linux) are correctly translated into `vtrace` events [vtrace/platforms/linux.py:96-99]().

### Data Flow: Event Notification
The following diagram shows how a platform-specific event (e.g., a Linux ptrace trap) is bubbled up through the test-observable notifier system.

```mermaid
sequenceDiagram
    participant OS as "Linux Kernel (ptrace)"
    participant Plat as "vtrace.platforms.linux.LinuxTrace"
    participant Base as "vtrace.platforms.base.TracerBase"
    participant Notif as "vtrace.notifiers.DistributedNotifier"
    participant Test as "vtrace.tests.testthread.ThreadTests"

    OS->>Plat: Wait returns (SIGTRAP | PT_EVENT_CLONE << 8)
    Plat->>Base: platformProcessEvent(event)
    Base->>Base: _fireSignal(signo)
    Base->>Notif: fireNotifiers(NOTIFY_CREATE_THREAD)
    Notif->>Test: notify(event, trace)
    Note over Test: Assert ThreadId in trace.getMeta()
```
Sources: `vtrace/platforms/linux.py:52-99`(), `vtrace/platforms/base.py:169-195`(), `vtrace/notifiers.py:110-127`()

## VDB Stalker and Recon Tests

The `vdb` test suite includes specialized tests for the **Stalker**, a code-coverage and execution-tracing tool. These tests ensure that the stalker can:
1.  Set breakpoints on all basic blocks in a function.
2.  Log hits to a hit-cache.
3.  Automatically continue execution until the function returns.

The `vdb.recon` tests validate the "Sniper" functionality, which uses high-speed breakpoints to capture specific API arguments without human intervention [vdb/recon/sniper.py]().

## Target Programs (mains/)

The `mains/` directory (referenced in CI configurations) contains C source files that are compiled for multiple architectures (i386, amd64, arm) to provide predictable targets for the test suites.

| Target Program | Test Usage |
| --- | --- |
| `main.c` | Basic execution and entry point testing. |
| `threads.c` | Validating thread creation and join events. |
| `memwrite.c` | Provides known addresses for `testwritemem.py`. |
| `break.c` | Contains specific instruction sequences for breakpoint testing. |

Sources: `.circleci/config.yml:32-41`(), `vtrace/tests/testbasic.py`()

## Continuous Integration (CI)

Vivisect uses CircleCI to run these test suites across different environments. The CI configuration:
1.  Clones the `vivtestfiles` repository to provide binary data [`.circleci/config.yml:32-34`]().
2.  Installs multi-arch dependencies (e.g., `libc6:i386`) to support cross-architecture testing on Linux [`.circleci/config.yml:38-40`]().
3.  Executes tests via `python3 -m unittest discover` [`.circleci/config.yml:21-24`]().

Sources: `.circleci/config.yml:1-74`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Elf/__init__.py](Elf/__init__.py)
- [Elf/elf_lookup.py](Elf/elf_lookup.py)
- [cobra/__init__.py](cobra/__init__.py)
- [envi/__init__.py](envi/__init__.py)
- [envi/archs/arm/__init__.py](envi/archs/arm/__init__.py)
- [envi/archs/arm/const.py](envi/archs/arm/const.py)
- [envi/archs/arm/disasm.py](envi/archs/arm/disasm.py)
- [envi/archs/arm/emu.py](envi/archs/arm/emu.py)
- [envi/archs/arm/regs.py](envi/archs/arm/regs.py)
- [envi/archs/thumb16/disasm.py](envi/archs/thumb16/disasm.py)
- [envi/bits.py](envi/bits.py)
- [envi/codeflow.py](envi/codeflow.py)
- [envi/common.py](envi/common.py)
- [envi/config.py](envi/config.py)
- [envi/exc.py](envi/exc.py)
- [envi/expression.py](envi/expression.py)
- [envi/memory.py](envi/memory.py)
- [envi/tests/test_arch_arm.py](envi/tests/test_arch_arm.py)
- [envi/tests/test_memory.py](envi/tests/test_memory.py)
- [envi/threads.py](envi/threads.py)
- [vivisect/__init__.py](vivisect/__init__.py)
- [vivisect/analysis/amd64/emulation.py](vivisect/analysis/amd64/emulation.py)
- [vivisect/analysis/arm/emulation.py](vivisect/analysis/arm/emulation.py)
- [vivisect/analysis/generic/emucode.py](vivisect/analysis/generic/emucode.py)
- [vivisect/analysis/generic/switchcase.py](vivisect/analysis/generic/switchcase.py)
- [vivisect/analysis/i386/calling.py](vivisect/analysis/i386/calling.py)
- [vivisect/base.py](vivisect/base.py)
- [vivisect/defconfig.py](vivisect/defconfig.py)
- [vivisect/impapi/posix/i386.py](vivisect/impapi/posix/i386.py)
- [vivisect/impemu/emulator.py](vivisect/impemu/emulator.py)
- [vivisect/impemu/monitor.py](vivisect/impemu/monitor.py)
- [vivisect/impemu/platarch/arm.py](vivisect/impemu/platarch/arm.py)
- [vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py](vivisect/notes/vivisect/impapi/posix_i386_generator_gnuorg.py)
- [vivisect/parsers/blob.py](vivisect/parsers/blob.py)
- [vivisect/parsers/elf.py](vivisect/parsers/elf.py)
- [vivisect/parsers/ihex.py](vivisect/parsers/ihex.py)
- [vivisect/parsers/macho.py](vivisect/parsers/macho.py)
- [vivisect/parsers/pe.py](vivisect/parsers/pe.py)
- [vivisect/remote/server.py](vivisect/remote/server.py)
- [vivisect/renderers/__init__.py](vivisect/renderers/__init__.py)
- [vivisect/symboliks/common.py](vivisect/symboliks/common.py)
- [vivisect/symboliks/effects.py](vivisect/symboliks/effects.py)
- [vivisect/symboliks/expression.py](vivisect/symboliks/expression.py)
- [vivisect/symboliks/reducers.py](vivisect/symboliks/reducers.py)
- [vivisect/symboliks/tests/test_constraints.py](vivisect/symboliks/tests/test_constraints.py)
- [vivisect/symboliks/tests/test_reduce.py](vivisect/symboliks/tests/test_reduce.py)
- [vivisect/tests/stabilitydata/redxor.stability.json](vivisect/tests/stabilitydata/redxor.stability.json)
- [vivisect/tests/stabilitydata/sudo.stability.json](vivisect/tests/stabilitydata/sudo.stability.json)
- [vivisect/tests/testremote.py](vivisect/tests/testremote.py)
- [vivisect/tests/teststruct.py](vivisect/tests/teststruct.py)
- [vivisect/tests/testvivisect.py](vivisect/tests/testvivisect.py)
- [vivisect/tests/testvstruct.py](vivisect/tests/testvstruct.py)
- [vivisect/vivbin.py](vivisect/vivbin.py)
- [vstruct/__init__.py](vstruct/__init__.py)
- [vstruct/bitfield.py](vstruct/bitfield.py)
- [vstruct/defs/constants/elf.py](vstruct/defs/constants/elf.py)
- [vstruct/defs/elf.py](vstruct/defs/elf.py)
- [vstruct/primitives.py](vstruct/primitives.py)
- [vstruct/tests/testbasic.py](vstruct/tests/testbasic.py)
- [vstruct/tests/tests_vstruct.py](vstruct/tests/tests_vstruct.py)
- [vtrace/__init__.py](vtrace/__init__.py)
- [vtrace/breakpoints.py](vtrace/breakpoints.py)
- [vtrace/notifiers.py](vtrace/notifiers.py)
- [vtrace/platforms/base.py](vtrace/platforms/base.py)
- [vtrace/platforms/linux.py](vtrace/platforms/linux.py)
- [vtrace/platforms/posix.py](vtrace/platforms/posix.py)
- [vtrace/tests/testbasic.py](vtrace/tests/testbasic.py)
- [vtrace/tests/tests_breakpoints.py](vtrace/tests/tests_breakpoints.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the Vivisect framework and its constituent libraries (`envi`, `vtrace`, `vdb`, `vstruct`, `cobra`, and `visgraph`).

## Core Framework Concepts

### Workspace (VivWorkspace)
The central object in Vivisect that manages a binary analysis session. It acts as the coordinator for memory, symbols, cross-references, locations, and analysis modules. It inherits from `envi.memory.MemoryObject` and `vivisect.base.VivWorkspaceCore`.
*   **Implementation**: `VivWorkspace` class in `vivisect/__init__.py`.
*   **Data Flow**: Events are fired through the workspace, which distributes them to registered listeners (like the GUI or analysis modules).
*   **Sources**: [vivisect/__init__.py:61-190](), [vivisect/base.py:158-202]()

### Location (LOC)
A defined region of memory within a workspace that has a specific type (e.g., code, data, string, structure).
*   **Key Types**:
    *   `LOC_OP`: An opcode (instruction).
    *   `LOC_STRUCT`: A `vstruct` instance.
    *   `LOC_IMPORT`: An imported function pointer.
    *   `LOC_STRING`: An ASCII string.
*   **Sources**: [vivisect/__init__.py:50-50](), [vivisect/base.py:210-220]()

### Xref (Cross-Reference)
A relationship between two addresses in the workspace.
*   **Types**:
    *   `REF_CODE`: A code-to-code reference (e.g., a branch or call).
    *   `REF_DATA`: A code-to-data reference (e.g., loading a global variable).
    *   `REF_PTR`: A data-to-data reference (e.g., a pointer in a structure).
*   **Sources**: [vivisect/__init__.py:116-118]()

### VA (Virtual Address)
The address of a byte in the memory space of the analyzed binary or the debugged process.

## Architecture Abstraction (envi)

### Architecture Module
A class providing architecture-specific logic for disassembly, emulation, and register management.
*   **Implementation**: Inherits from `envi.ArchitectureModule`.
*   **Example**: `ArmModule` in `envi/archs/arm/__init__.py`.
*   **Sources**: [envi/__init__.py:2-4](), [envi/archs/arm/emu.py:14-14]()

### Emulator
An object that simulates instruction execution for a specific architecture.
*   **Implementation**: `envi.Emulator` base class. Architecture-specific implementations (e.g., `ArmEmulator`) manage register states and flag logic.
*   **Sources**: [envi/archs/arm/emu.py:190-211](), [envi/memory.py:64-71]()

### Register Context
Manages the register state for an emulator or a debugger trace.
*   **Implementation**: `envi.RegisterContext`.
*   **Sources**: [envi/archs/arm/emu.py:190-190]()

## Diagram: Natural Language to Code Entity Mapping (Analysis)

The following diagram maps high-level binary analysis concepts to the specific classes and files that implement them in Vivisect.

"Analysis Mapping"
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Disassembly"]
        B["Emulation"]
        C["Function Discovery"]
        D["Memory Management"]
    end

    subgraph "Code Entity Space"
        A1["envi.archs.arm.disasm.ArmDisasm"]
        B1["envi.archs.arm.emu.ArmEmulator"]
        C1["vivisect.base.VivCodeFlowContext"]
        D1["envi.memory.IMemory"]
        D2["envi.memory.MemoryObject"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    D1 --> D2
```
*   **Sources**: [envi/archs/arm/disasm.py:2054-2054](), [envi/archs/arm/emu.py:190-190](), [vivisect/base.py:12-12](), [envi/memory.py:54-54]()

## Debugging and Tracing (vtrace)

### Trace
The primary object for controlling a process being debugged. It provides methods like `stepi`, `run`, `readMemory`, and `writeMemory`.
*   **Implementation**: `vtrace.TracerBase`.
*   **Sources**: [vtrace/platforms/base.py:1-20]() (implied by module role)

### Breakpoint
A mechanism to interrupt execution at a specific address.
*   **Implementation**: `vtrace.breakpoints.Breakpoint`.
*   **Specialized Types**: `FastBreak` (non-notifying), `HookBreakpoint` (executes code).
*   **Sources**: [vtrace/breakpoints.py:1-10]() (implied by module role)

## Binary Structures (vstruct)

### VStruct
A class used to define and parse binary data structures. It allows fields to be accessed as Python attributes.
*   **Implementation**: `vstruct.VStruct`.
*   **Primitives**: `v_uint8`, `v_uint32`, `v_ptr`, etc.
*   **Sources**: [vstruct/primitives.py:1-20]() (implied by module role), [vivisect/base.py:185-186]()

## Remote Interaction (cobra)

### CobraProxy / CobraDaemon
Components of the RMI (Remote Method Invocation) framework used for collaborative analysis and remote debugging.
*   **CobraDaemon**: Shares objects over a socket.
*   **CobraProxy**: A local client-side object that forwards method calls to a remote `CobraDaemon`.
*   **Sources**: [cobra/__init__.py:1-10]() (implied by module role), [vivisect/remote/server.py:1-10]() (implied by module role)

## Diagram: System Architecture Data Flow

This diagram illustrates the relationship between the parser, the workspace, and the architecture-specific modules during file loading.

"Data Flow Architecture"
```mermaid
graph LR
    [FileOnDisk] --> P["vivisect.parsers.elf.parseFile"]
    P --> L["loadElfIntoWorkspace"]
    L --> VW["vivisect.VivWorkspace"]
    VW --> ARCH["envi.archs.arm.ArmModule"]
    VW --> MEM["envi.memory.MemoryObject"]
    VW --> CF["vivisect.base.VivCodeFlowContext"]
    
    subgraph "Workspace Core"
        VW
        MEM
        CF
    end
```
*   **Sources**: [vivisect/parsers/elf.py:30-33](), [vivisect/__init__.py:61-100](), [vivisect/base.py:130-130]()

## Common Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **VA** | Virtual Address | Memory addressing |
| **RVA** | Relative Virtual Address | PE/ELF loading offsets |
| **VW** | VivWorkspace | The main workspace object |
| **EMU** | Emulator | Instruction simulation |
| **FVA** | Function Virtual Address | The entry point of a function |
| **CB** | Code Block | A basic block in a CFG |
| **CFG** | Control Flow Graph | Visualization of code paths |

*   **Sources**: [vivisect/__init__.py:124-134](), [vivisect/base.py:158-185](), [vivisect/parsers/pe.py:127-128]()