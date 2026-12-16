<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/nightly-ci.yml](.github/workflows/nightly-ci.yml)
- [.gitignore](.gitignore)
- [angr/__init__.py](angr/__init__.py)
- [docs/_templates/autosummary/module.rst](docs/_templates/autosummary/module.rst)
- [docs/advanced-topics/concretization_strategies.rst](docs/advanced-topics/concretization_strategies.rst)
- [docs/advanced-topics/debug_var.rst](docs/advanced-topics/debug_var.rst)
- [docs/advanced-topics/index.rst](docs/advanced-topics/index.rst)
- [docs/api.rst](docs/api.rst)
- [docs/appendix/index.rst](docs/appendix/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/faq.rst](docs/faq.rst)
- [docs/getting-started/installing.rst](docs/getting-started/installing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/quickstart.rst](docs/quickstart.rst)
- [native/unicornlib/CMakeLists.txt](native/unicornlib/CMakeLists.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page serves as a high-level guide for getting started with `angr`, a multi-architecture binary analysis framework [pyproject.toml:16-18](). It covers the core concepts, entry points, and workflows needed to install the toolkit, load binaries, execute static and symbolic analyses, and use the command-line interface. 

As a parent page, this document provides an architectural overview and links to detailed child pages for each topic:
- **Installation and Setup**: For detailed instructions on native dependencies, PyPI installation, and source builds, see [Installation and Setup](#2.1) [docs/getting-started/installing.rst:1-99]().
- **Basic Usage Tutorial**: For a comprehensive walkthrough on instantiating a `Project`, running control flow analysis, and driving symbolic execution, see [Basic Usage Tutorial](#2.2) [angr/__init__.py:203-207]().
- **Command-Line Interface**: For documentation on using the built-in CLI commands for rapid disassembly and decompilation, see [Command-Line Interface](#2.3) [pyproject.toml:77-79]().

Sources: [pyproject.toml:16-18](), [angr/__init__.py:203-207](), [docs/getting-started/installing.rst:1-99]()

---

## 2.1. Installation and Setup Overview

`angr` is a Python library targeting Python 3.12+ [pyproject.toml:28-28]() that integrates heavy native components including the `pyvex` IR library, `cle` binary loader [pyproject.toml:37-48](), `claripy` constraint solver [angr/__init__.py:28-35](), and a native Rust core (`angr.rustylib`) [setup.py:114-116]() that handles performance-critical analyses and Z3 bindings. 

Users can install `angr` via PyPI or build from source alongside C dependencies like `unicornlib` [docs/getting-started/installing.rst:7-60](), [setup.py:27-64](). For comprehensive instructions regarding virtual environments, build options, and troubleshooting common package conflicts, see [Installation and Setup](#2.1).

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserInstall["User Installation Request"]
    end

    subgraph "Code Entity Space"
        PyPI["PyPI Package"]
        SourceBuild["setup.py:build"]
        RustLib["angr.rustylib"]
        UnicornLib["setup.py:build_unicornlib"]
    end

    UserInstall -->|"pip install angr"| PyPI
    UserInstall -->|"pip install --no-build-isolation"| SourceBuild
    SourceBuild -->|"compiles Rust extension"| RustLib
    SourceBuild -->|"invokes Makefile"| UnicornLib
```
Sources: [pyproject.toml:28-48](), [setup.py:27-64](), [docs/getting-started/installing.rst:7-60]()

---

## 2.2. Basic Usage Tutorial Overview

Once installed, the central entry point for programmatic binary analysis is the `Project` class [angr/__init__.py:203-203](). Instantiating `angr.Project` loads the target binary using `cle`, initializes architecture metadata via `archinfo`, and prepares the `KnowledgeBase` [angr/__init__.py:199-199]().

Users can then leverage the `analyses` hub to recover control flow graphs or invoke the `SimulationManager` (`angr.sim_manager:SimulationManager`) to perform symbolic execution across program paths [angr/__init__.py:206-206](). For code examples, state exploration workflows, and step-by-step instructions, see [Basic Usage Tutorial](#2.2).

```mermaid
graph TB
    subgraph "Natural Language Space"
        AnalysisWorkflow["Symbolic & Static Workflow"]
    end

    subgraph "Code Entity Space"
        ProjectClass["angr.project:Project"]
        SimManager["angr.sim_manager:SimulationManager"]
        SimState["angr.sim_state:SimState"]
        CFGFast["angr.analyses.cfg.cfg_fast:CFGFast"]
    end

    AnalysisWorkflow -->|"loads binary"| ProjectClass
    ProjectClass -->|"accesses analyses"| CFGFast
    ProjectClass -->|"creates factory state"| SimState
    ProjectClass -->|"instantiates manager"| SimManager
    SimManager -->|"manages states"| SimState
```
Sources: [angr/__init__.py:199-207](), [angr/project.py:1-50]()

---

## 2.3. Command-Line Interface Overview

For fast triage without writing custom Python scripts, `angr` exposes command-line utilities configured via `pyproject.toml` entry points [pyproject.toml:77-79](). The primary `angr` script maps to `angr.__main__:main`, providing commands for batch decompilation, function discovery, and disassembly. Additionally, `angr-mcp` exposes a Model Context Protocol server (`angr.mcp.__main__:main`) for AI-assisted binary analysis interactions [pyproject.toml:78-79]().

For detailed documentation on available CLI flags, syntax, and outputs, see [Command-Line Interface](#2.3).

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLICommand["CLI Invocation"]
    end

    subgraph "Code Entity Space"
        MainEntry["angr.__main__:main"]
        MCPEntry["angr.mcp.__main__:main"]
        DecompileCommand["angr.analyses.decompiler:Decompiler"]
    end

    CLICommand -->|"angr decompile"| MainEntry
    CLICommand -->|"angr-mcp"| MCPEntry
    MainEntry -->|"invokes pipeline"| DecompileCommand
```
Sources: [pyproject.toml:77-79](), [angr/__main__.py:1-50]()

---

