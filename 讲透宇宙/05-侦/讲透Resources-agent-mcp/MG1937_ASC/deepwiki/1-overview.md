<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/benchmark_all_en.png](docs/benchmark_all_en.png)
- [main.py](main.py)

</details>



## Purpose and Scope
Droid ASC is a stateless APK-as-database query and decompilation engine designed to bypass traditional decompiler bottlenecks [README.md:4-6](). Instead of inflating massive APKs into memory and constructing heavy global indices, Droid ASC exploits R8 compiler layout determinism to query compiled bytecode directly on-demand [README.md:4-8](). 

The engine exposes a command-line interface and a graphical user interface via `main.py` [main.py:1-161](), routing requests through client-side APK and AXML handlers [main.py:56-91]() into core reconstruction and reference-finding subsystems.

Sources: `README.md:1-8`, `main.py:1-161`

## High-Level Architecture
The system architecture separates client orchestration from low-level DEX parsing and decompilation logic. The **Client Layer** (`src/asc_client`) handles raw ZIP/APK access, multithreaded worker coordination, binary AXML decoding, and the Tkinter GUI lifecycle. The **Core Engine** (`src/asc_core`) handles minimal DEX reconstruction, $O(1)$ instruction locating, opcode scanning, and bytecode interpretation.

```mermaid
graph TD
    subgraph Natural Language Space
        A["CLI Entrypoint"] --> B["APK Handler"]
        B --> C["Core Decompiler"]
    end
    subgraph Code Entity Space
        D["main.py:main"] --> E["src/asc_client/apk_handler.py:ApkHandler"]
        E --> F["src/asc_client/asc_handler.py:AscHandler"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Figure 1: High-level architectural mapping from conceptual entities to code modules.*

Sources: `README.md:4-8`, `main.py:1-201`

```mermaid
graph LR
    User["User/CLI"] -->|main.py:main| CLI["main.py:_handle_getclass"]
    CLI -->|ApkHandler| APK["APK/ZIP Container"]
    APK -->|DEX Buffer| Core["AscHandler:getclass"]
    Core -->|Minimal DEX| Output["Java Source Code"]
    
    subgraph Core Pipeline
        Core --> R["Minimal DEX Reconstruction"]
        R --> D["DVM Interpretation"]
    end
```
*Figure 2: Data flow pipeline from CLI invocation to source code output.*

Sources: `main.py:56-85`, `main.py:163-185`

## Child Pages
Detailed documentation for specific subsystems is organized into the following child pages:
- [Getting Started and CLI Usage](#1.1) — Covers installing and running `main.py`, the `getclass` and `findrefs` subcommands, argument schemas, the `--gui` flag, and debug profiling flags [main.py:1-201]().
- [Design Principles and Benchmarks](#1.2) — Covers zero-index stateless querying, deflate bitstream probing, $O(1)$ instruction locating (`InsnLocator`), in-memory minimal DEX building (`DexBuilder`, `DexHollower`), and benchmark evaluation artifacts [README.md:1-12]().

Sources: `README.md:1-12`, `main.py:1-201`

---

