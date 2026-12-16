<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 1 Vivisect / VDB Project Overview · fetched 2026-11-16 -->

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

