<!-- source: DeepWiki mcp.deepwiki.com · repo hacksider/Deep-Live-Cam · page 5 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides an overview for developers who want to understand, modify, or extend the Deep-Live-Cam codebase. As a parent page, it introduces core architectural concepts, development workflows, and links out to detailed child pages for specific subsystems.

For details on project directory layout, see [Project Structure](#5.1).  
For setting up your workstation, see [Development Environment Setup](#5.2).  
For APIs of core modules, see [Core Components Reference](#5.3).  
For writing custom processors, see [Frame Processor Development](#5.4).  
For GUI modifications, see [UI Development](#5.5).  
For pre-PR checks and code quality standards, see [Testing and Quality Assurance](#5.6).  
For bug reporting guidelines, see [Bug Reporting](#5.7).

Sources: [CONTRIBUTING.md:1-38](), [pyproject.toml:1-9]()

---

## High-Level Architecture

Deep-Live-Cam uses a modular design centered around global state management, dynamic frame processors, and a PySide6 GUI interface. The system boots via `run.py`, which initializes the application lifecycle through `modules.core.run()` [modules/core.py:287-299]().

### System Component Mapping

This diagram bridges natural language concepts to concrete code entities in the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Entry["Application Entry"]
        Config["Global Configuration"]
        Processing["Frame Processing Pipeline"]
        UnicodeIO["Unicode File I/O"]
    end

    subgraph "Code Entity Space"
        run["run.py"]
        globals["modules/globals.py"]
        core_run["modules.core.run()"]
        proc_core["modules.processors.frame.core"]
        unicode_util["modules.imread_unicode()"]
    end

    Entry --- run
    Config --- globals
    Processing --- core_run
    Processing --- proc_core
    UnicodeIO --- unicode_util
```

Sources: [modules/core.py:287-299](), [modules/globals.py:1-30](), [modules/processors/frame/core.py:1-20](), [modules/__init__.py:13-38]()

### Module Dependency Overview

```mermaid
graph TB
    subgraph "Entry Point"
        runpy["run.py"]
    end
    
    subgraph "Core & State"
        corePy["modules/core.py"]
        globalsPy["modules/globals.py"]
    end
    
    subgraph "Presentation"
        uiPy["modules/ui.py"]
    end
    
    subgraph "Processors"
        frameCorePy["modules/processors/frame/core.py"]
        faceSwapperPy["modules/processors/frame/face_swapper.py"]
    end
    
    runpy --> corePy
    corePy --> globalsPy
    corePy --> uiPy
    corePy --> frameCorePy
    frameCorePy --> faceSwapperPy
```

Sources: [modules/core.py:1-300](), [modules/processors/frame/core.py:1-85]()

---

## Development Workflow and Contribution Standards

### Branching Strategy

To maintain codebase stability, contributions must follow a tiered branching workflow:
*   **`premain`**: All pull requests and changes must target `premain` initially to undergo automated and manual testing [CONTRIBUTING.md:7-11]().
*   **`main`**: The stable production branch. Changes from `premain` are merged here after extensive validation [CONTRIBUTING.md:11-12]().
*   **`experimental`**: Dedicated to large refactors or highly disruptive features requiring community review [CONTRIBUTING.md:12-15]().

Sources: [CONTRIBUTING.md:5-15]()

### Code Quality and Linting

The project enforces deterministic, low-risk linting rules via `ruff` as specified in `pyproject.toml` targeting Python 3.10 [pyproject.toml:1-9](). Developers should run lint checks locally before submitting code.

Sources: [pyproject.toml:1-9]()

---

## Summary of Child Pages

| Section | Child Page Title | Summary |
|---------|------------------|---------|
| 5.1 | [Project Structure](#5.1) | Directory layout, source file organization, and module roles |
| 5.2 | [Development Environment Setup](#5.2) | Installing Python 3.10+, dependencies, and execution providers |
| 5.3 | [Core Components Reference](#5.3) | Reference for `modules.core`, `modules.globals`, and utilities |
| 5.4 | [Frame Processor Development](#5.4) | Implementing custom frame processing logic and plugins |
| 5.5 | [UI Development](#5.5) | PySide6 integration, custom widgets, and state binding |
| 5.6 | [Testing and Quality Assurance](#5.6) | Pre-PR checklist, stability tests, and performance criteria |
| 5.7 | [Bug Reporting](#5.7) | Guidelines and template for filing effective bug reports |

Sources: [CONTRIBUTING.md:1-38](), [pyproject.toml:1-9]()

---

