<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/Chipyard-Basics/Chipyard-Components.rst](docs/Chipyard-Basics/Chipyard-Components.rst)
- [docs/Generators/Rocket-Chip-Generators.rst](docs/Generators/Rocket-Chip-Generators.rst)
- [docs/Generators/Rocket-Chip.rst](docs/Generators/Rocket-Chip.rst)
- [docs/Generators/Rocket.rst](docs/Generators/Rocket.rst)
- [docs/Generators/index.rst](docs/Generators/index.rst)
- [docs/_static/css/custom.css](docs/_static/css/custom.css)
- [docs/index.rst](docs/index.rst)
- [docs/public/favicon/apple-touch-icon.png](docs/public/favicon/apple-touch-icon.png)
- [docs/public/favicon/favicon-96x96.png](docs/public/favicon/favicon-96x96.png)
- [docs/public/favicon/favicon.ico](docs/public/favicon/favicon.ico)

</details>



## Purpose and Scope
Chipyard is an open-source framework designed for agile, full-system hardware development of Chisel-based systems-on-chip (SoCs) [README.md:17-17](), [docs/index.rst:11-12](). This overview page introduces the Chipyard framework, its overarching purpose, repository layout, and high-level architecture. It serves as a parent page linking to child pages for detailed technical information.

For information about specific framework components, see [Key Components](#1.1). For details regarding documentation generation, see [Documentation Site](#1.2).

## Framework Architecture & Repository Layout
Chipyard integrates various hardware generators, simulation environments, prototyping platforms, and software tools into a unified codebase hosted in `ucb-bar/chipyard` [README.md:3](), [README.md:17-21](). The repository layout maps submodules and code directories to specific hardware and software components.

Diagram: Architecture-to-Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Core["Processor Cores"]
        Sim["Simulation Infrastructure"]
        VLSI["VLSI Implementation Flow"]
    end
    
    subgraph "Code Entity Space"
        Generators["generators/ (rocket-chip, riscv-boom, gemmini)"]
        SimsDir["sims/ (verilator, vcs, firesim)"]
        VlsiDir["vlsi/ (hammer)"]
    end
    
    Core --> Generators
    Sim --> SimsDir
    VLSI --> VlsiDir
```
Sources: [README.md:17-21](), [docs/index.rst:27-49]()

## 1.1. Key Components
For details on the main components (generators, tools, simulations, FPGA, VLSI, software) that make up the Chipyard framework and how submodules map to directories, see [Key Components](#1.1).

Chipyard bundles diverse submodules under directories like `generators/`, `sims/`, `tools/`, and `vlsi/` [README.md:17-21](), [docs/Chipyard-Basics/Chipyard-Components.rst:6-142](). These include processor generators such as `Rocket Core` (`generators/rocket-chip`), `BOOM` (`generators/riscv-boom`), and accelerators like `Gemmini` (`generators/gemmini`) [README.md:19](), [docs/Generators/index.rst:12-40]().

Sources: [README.md:17-21](), [docs/Chipyard-Basics/Chipyard-Components.rst:6-142]()

## 1.2. Documentation Site
For details on how the `docs/` directory is structured and built using Sphinx, Astro/Starlight conversion, readthedocs config, and documentation scripts, see [Documentation Site](#1.2).

The documentation infrastructure resides in the `docs/` directory, utilizing Sphinx along with configuration files like `docs/conf.py` and reStructuredText (`.rst`) files to produce user guides and API references.

Diagram: Documentation Build Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        DocSources["Documentation Source Files"]
        DocBuild["Documentation Build Engine"]
    end
    
    subgraph "Code Entity Space"
        RstFiles["docs/*.rst"]
        ConfPy["docs/conf.py"]
    end
    
    DocSources --> RstFiles
    DocSources --> ConfPy
    RstFiles --> DocBuild
    ConfPy --> DocBuild
```
Sources: [docs/index.rst:27-49]()

Sources: [README.md:17-21](), [docs/index.rst:11-49](), [docs/Chipyard-Basics/Chipyard-Components.rst:6-142]()

---

