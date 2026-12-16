<!-- source: DeepWiki mcp.deepwiki.com · repo patois/HexraysToolbox · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hxtb.py](hxtb.py)
- [rsrc/toolbox.gif](rsrc/toolbox.gif)

</details>



HexraysToolbox (`hxtb`) is an IDAPython framework designed for architecture-independent abstract syntax tree (AST) pattern matching within binaries decompiled by the IDA Pro Hex-Rays decompiler [Readme.md:1-3](). By expressing structural patterns as lambda functions or structured query objects, analysts can locate vulnerabilities, track malware variants, and identify code similarities across different compiler toolchains and target architectures [Readme.md:7-12]().

Sources: [Readme.md:1-12](), [hxtb.py:1-47]()

## Component Architecture

The framework is partitioned into a core query library, an interactive GUI frontend, console convenience helpers, and batch automation scripts. 

```mermaid
graph TD
    sub0["NaturalLanguageSpace"]
    sub1["CodeEntitySpace"]

    CoreEngine["CoreQueryLibrary"] -->|implemented by| hxtb_py["hxtb.py"]
    InteractiveGUI["InteractiveGUI"] -->|implemented by| hxtb_shell_py["hxtb_shell.py"]
    ConsoleHelpers["ConsoleHelpers"] -->|implemented by| interactive_py["interactive/interactive.py"]
    BatchAutomation["BatchAutomation"] -->|implemented by| batch_py["automation/batch.py"]

    hxtb_py -->|defines| find_expr["find_expr()"]
    hxtb_py -->|defines| find_item["find_item()"]
    hxtb_py -->|defines| ic_t["ic_t"]
    hxtb_py -->|defines| query_result_t["query_result_t"]
    
    hxtb_shell_py -->|uses| query_object_t["query_object_t"]
```
*Diagram 1: Component mapping from system concepts to code entities.*

Sources: [Readme.md:26-30](), [hxtb.py:50-182]()

## Core Subsystems and Child Pages

HexraysToolbox is organized into core components and specialized sub-topics covered in the following child pages:

- **[Getting Started](#1.1)** — Covers installation into IDA Pro, executing queries from the script console or runner, opening `hxtb-shell`, repository layout, and license/gitignore details [Readme.md:26-47]().
- **[Hex-Rays AST Concepts](#1.2)** — Explains the decompiler structures including `cfunc_t`, `citem_t`, `cinsn_t`, `cexpr_t`, `cot_*`/`cit_*` opcodes, ctree visitors, and lambda expression construction [Readme.md:48-78]().

Further details regarding the core query engine, GUI frontend, bundled example queries, and batch automation are documented in subsequent sections of this wiki.

Sources: [Readme.md:26-78](), [hxtb.py:1-182]()

---

