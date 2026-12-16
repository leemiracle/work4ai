<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/license.md](docs/license.md)
- [src/pyrrha_mapper/__init__.py](src/pyrrha_mapper/__init__.py)
- [src/pyrrha_mapper/types.py](src/pyrrha_mapper/types.py)

</details>



Pyrrha is a firmware cartography tool designed to analyze complex firmware images by producing multi-level navigational databases compatible with **NumbatUI** and **Sourcetrail** [README.md:1-26](). It enables security analysts and researchers to explore import/export relationships between executables, firmware-wide call graphs, and fully decompiled binary structures [README.md:19-22]().

## High-Level Architecture

The Pyrrha architecture follows a pipeline pattern, starting from the command-line interface, passing through specialized analysis mappers, leveraging a unified disassembler backend abstraction layer, and finally emitting Numbat database artifacts (`*.srctrldb` and `*.srctrlprj`) [README.md:55](), [src/pyrrha_mapper/types.py:21-29]().

```mermaid
graph TD
    CLI["CLI (\"pyrrha\")"] --> Mappers["Mappers (\"pyrrha_mapper.mappers\")"]
    Mappers --> BackendLayer["BackendLayer (\"pyrrha_mapper.backend\")"]
    BackendLayer --> NumbatDB["NumbatDatabase (\"*.srctrldb\")"]

    subgraph "Execution Pipeline"
        CLI --> Mappers
        Mappers --> BackendLayer
        BackendLayer --> NumbatDB
    end
```
Sources: [README.md:1-27](), [src/pyrrha_mapper/types.py:21-29]()

The mapping between logical subsystems and concrete code components in the codebase is structured as follows:

```mermaid
graph LR
    UserCmd["CommandLine (\"cli.py\")"] --> MapperEngine["MapperEngine (\"FileSystemImportsMapper\", \"InterImageCGMapper\", \"DecompilMapper\")"]
    MapperEngine --> DisassemblerBackend["DisassemblerBackend (\"base.py\", \"ida_domain.py\", \"pyghidra\")"]
    DisassemblerBackend --> DatabaseExport["DatabaseExport (\"numbat\")"]

    subgraph "System Subsystems"
        UserCmd
        MapperEngine
        DisassemblerBackend
        DatabaseExport
    end
```
Sources: [src/pyrrha_mapper/__init__.py:1-23](), [src/pyrrha_mapper/types.py:21-29]()

## Child Pages and Documentation Structure

Pyrrha's documentation and architecture are organized into the following child pages:

- **1.1. Installation and Getting Started**: Covers installation via `pip` or `pipx`, optional disassembler requirements (IDA Pro and Ghidra), environment variables (`IDADIR`, `GHIDRA_INSTALL_DIR`), running a mapping run, and opening results in NumbatUI [README.md:39-48](), [docs/index.md:14-97](). For details, see [Installation and Getting Started](#1.1).
- **1.2. Visualizing Results in NumbatUI**: Explains how generated `.srctrldb` and `.srctrlprj` files map to NumbatUI concepts such as classes, typedefs, imports, symlinks, and functions [README.md:19-38](), [docs/index.md:92-97](). For details, see [Visualizing Results in NumbatUI](#1.2).
- **1.3. Release History and Project Evolution**: Summarizes historical milestones from `CHANGELOG.md`, including the transition from Quokka/SourcetrailDB to `numbat` and native IDA/Ghidra backends, CLI enhancements, and versioning [CHANGELOG.md:1-83](). For details, see [Release History and Project Evolution](#1.3).

Sources: [README.md:39-59](), [docs/index.md:14-97](), [CHANGELOG.md:1-83]()

---

