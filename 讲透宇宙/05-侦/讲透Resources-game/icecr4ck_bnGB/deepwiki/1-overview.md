<!-- source: DeepWiki mcp.deepwiki.com · repo icecr4ck/bnGB · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [plugin.json](plugin.json)

</details>



bnGB is a Binary Ninja plugin that equips the disassembler with a Game Boy ROM loader and a complete architecture implementation for the Sharp LR35902 8-bit CPU. The plugin enables security analysts and reverse engineers to load raw Game Boy ROM images, map standard hardware memory regions, parse cartridge header metadata, and fully disassemble instruction streams adhering to the LR35902 instruction set.

For instructions on setting up the environment, system dependencies, and parsing the manifest fields, see [Installation and Plugin Manifest](#1.1). For details on how the extension hooks into Binary Ninja at startup, see [Plugin Registration and Entry Point](#1.2).

Sources: [plugin.json:1-21](), [README.md:1-55]()

## Plugin Components and Architecture

The bnGB codebase bridges Binary Ninja's core APIs with Game Boy hardware specifics through two primary classes: `GB` (representing the Sharp LR35902 architecture) and `GBView` (representing the Game Boy ROM binary view and memory layout). These components are imported and registered during plugin loading via the package entry point [__init__.py:1-5]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Plugin Entry Point"] --> B["Architecture Registration"]
      A --> C["Binary View Registration"]
    end
    subgraph "Code Entity Space"
      D["__init__.py"] --> E["GB.register()"]
      D --> F["GBView.register()"]
      E --> G["gb.py:GB"]
      F --> H["gbview.py:GBView"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```
*Figure 1: Mapping natural language concepts to code entities for plugin initialization.*

Sources: [__init__.py:1-5](), [plugin.json:1-7]()

## System Overview Diagram

```mermaid
graph TD
    subgraph "bnGBSystem"
        Init["__init__.py"] --> Arch["gb.py:GB"]
        Init --> View["gbview.py:GBView"]
        Arch --> Opcodes["opcodes_fetcher.py"]
    end
```
*Figure 2: High-level component relationship within the bnGB plugin structure.*

Sources: [__init__.py:1-5](), [plugin.json:1-7]()

---

