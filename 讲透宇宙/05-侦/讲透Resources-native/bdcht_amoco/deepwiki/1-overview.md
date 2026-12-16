<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [amoco/cfg.py](amoco/cfg.py)
- [amoco/main.py](amoco/main.py)
- [doc/binfmtview.png](doc/binfmtview.png)
- [doc/gui_load.png](doc/gui_load.png)
- [doc/index.rst](doc/index.rst)
- [setup.py](setup.py)

</details>



Amoco is a Python framework dedicated to the static and symbolic analysis of binary programs [README.rst:20-20](), [doc/index.rst:7-8](). It provides a comprehensive suite of tools spanning instruction decoding across numerous architectures [README.rst:24-30](), a symbolic computer algebra system [README.rst:31-33](), binary format loaders and abstract execution models [README.rst:34-36](), control flow graph discovery strategies [README.rst:37-41](), and multi-backend user interfaces [README.rst:72-76](), [doc/index.rst:35-36]().

Sources: [README.rst:20-45](), [doc/index.rst:7-37]()

---

## High-Level Architecture

Amoco's architecture is modularized into distinct packages handling specific layers of binary analysis, from raw machine bytes to high-level control flow graphs and interactive visualization.

```mermaid
graph TD
    subgraph "amoco package"
        A["amoco.arch"] -->| "Decodes instructions" | B["amoco.cas"]
        B -->| "Symbolic semantics / mappers" | C["amoco.system"]
        C -->| "Loads binary & memory zones" | D["amoco.sa"]
        D -->| "Blocks & CFG analysis" | E["amoco.ui"]
    end
```
*Figure 1: High-level package dependency and architectural flow.*

Sources: [doc/index.rst:61-68]()

---

## Data Flow: From Binary to Control Flow Graph

The analysis pipeline starts by reading a binary file from disk via `read_program()` or `load_program()` [amoco/main.py:19-19](), decoding raw bytes into instruction objects via architecture-specific specs [README.rst:24-30](), lifting them into symbolic expressions using mappers (`amoco.cas.mapper`) [amoco/cfg.py:24-24](), and assembling them into code blocks and control flow graph nodes (`amoco.cfg.node`) [amoco/cfg.py:31-37]().

```mermaid
graph LR
    Bin["Binary File"] -->| "amoco.system.core.read_program" | Loader["Binary Loader / MemoryMap"]
    Loader -->| "amoco.arch Disassembler" | Instr["Instruction Objects"]
    Instr -->| "amoco.cas.mapper" | Semantics["Symbolic Expressions / fmap"]
    Semantics -->| "amoco.sa / amoco.code" | Block["Code Blocks & Functions"]
    Block -->| "amoco.cfg.node" | CFG["Control Flow Graph (graph)"]
```
*Data flow mapping physical binary code to symbolic CFG nodes.*

Sources: [amoco/main.py:18-20](), [amoco/cfg.py:24-46]()

---

## Child Pages

For detailed documentation on specific subsystems, consult the child pages:

* **[Getting Started & Installation](#1.1)** — Covers package installation via `setup.py`, required dependencies, optional extras (`z3-solver`, `PySide6`, `textual`), quickstart guides, and documentation build configurations.
* **[Configuration and Logging](#1.2)** — Details traitlets-based configuration parameters defined in `amoco/config.py` (covering UI, Cas, DB, and Log sections), logger initialization, and signal handling.

Sources: [setup.py:57-78](), [doc/index.rst:44-53]()

---

