<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 7 Contributing to PCSX-Redux · fetched 2026-11-16 -->

# Contributing to PCSX-Redux

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [third_party/.gitignore](third_party/.gitignore)
- [tools/code-format/Dockerfile](tools/code-format/Dockerfile)
- [tools/code-format/format.sh](tools/code-format/format.sh)
- [tools/code-format/run-format.sh](tools/code-format/run-format.sh)
- [tools/code-format/tabremover.c](tools/code-format/tabremover.c)
- [tools/modconv/README.md](tools/modconv/README.md)
- [tools/psyq-obj-parser/README.md](tools/psyq-obj-parser/README.md)

</details>



This document provides a high-level overview of how to contribute to the PCSX-Redux project. PCSX-Redux is a modular PlayStation 1 emulator and development ecosystem that welcomes contributions ranging from UI translations to core C++ emulation, Lua scripting, file handling extensions, and support library data structures.

For detailed technical guides on specific contribution areas, please refer to the child pages linked in each section.

## Contribution Ecosystem Overview

PCSX-Redux bridges the gap between low-level hardware emulation and high-level developer tooling. The following diagram associates key system components with their corresponding code entities to help new contributors navigate the codebase.

### System-to-Code Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        L1["Localization"]
        L2["Scripting"]
        L3["File I/O"]
        L4["Core Emulation"]
    end

    subgraph "Code Entity Space"
        E1["i18n/pcsx-redux.pot"]
        E2["src/core/pcsxlua.cc"]
        E3["src/support/file.h"]
        E4["src/core/psxemulator.cc"]
        E5["src/lua/luawrapper.h"]
    end

    L1 -.-> E1
    L2 -.-> E2
    L2 -.-> E5
    L3 -.-> E3
    L4 -.-> E4
```
Sources: [src/core/pcsxlua.cc:20-30](), [src/support/file.h:55-60](), [src/lua/luawrapper.h:1-20]()

## Code Style and Formatting Tooling

Contributions must adhere to the project's coding guidelines, targeting C++20 and ensuring compatibility across supported platforms [CONTRIBUTING.md:43-47](). Code formatting is strictly enforced using `clang-format` for C++ files and `lua-format` for Lua scripts [tools/code-format/run-format.sh:10-19](). 

The repository provides automated tooling under `tools/exec/` and `tools/code-format/` to normalize line endings (`fromdos`), remove trailing tabs (`tabremover.c`), and apply consistent formatting [tools/code-format/run-format.sh:3-19](). Contributors can run these helper scripts before submitting pull requests to ensure style compliance.

### Formatting Pipeline Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        N1["CodeFormatting"]
        N2["ContributionGuidelines"]
    end

    subgraph "Code Entity Space"
        E1["tools/code-format/run-format.sh"]
        E2["tools/code-format/tabremover.c"]
        E3["CONTRIBUTING.md"]
    end

    N1 -.-> E1
    N1 -.-> E2
    N2 -.-> E3
```
Sources: [tools/code-format/run-format.sh:1-31](), [tools/code-format/tabremover.c:13-117](), [CONTRIBUTING.md:43-50]()

## Localization

PCSX-Redux uses GNU gettext for internationalization. Contributors can help translate the emulator's interface by editing `.po` files or using localization workflows. The project supports multiple languages via translation templates and runtime hash lookups.

For details, see [Localization](#7.1).

Sources: [i18n/pcsx-redux.pot:1-20](), [i18n/fr.po:1-15]()

## Lua Scripting

The emulator provides a powerful LuaJIT-based scripting engine that allows users to extend the GUI, automate debugging, and interact with the emulated hardware. This is achieved through C++ binding systems (`LuaWrapper`) and FFI definitions (`pcsxffi`).

For details, see [Lua Scripting](#7.2).

Sources: [src/core/pcsxlua.cc:137-171](), [src/lua/luawrapper.h:1-20]()

## File Handling and Extensions

The support library provides a robust abstraction for file operations, handling disk I/O, asynchronous libuv streams, memory buffer wrappers, binary parsing structures, and compression utilities.

For details, see [File Handling and Extensions](#7.3).

Sources: [src/support/file.h:47-112](), [src/support/uvfile.cc:70-128]()

## Support Library Data Structures

The codebase implements a variety of reusable data structures and primitives in `src/support`, including intrusive containers, circular buffers, event buses, and settings managers.

For details, see [Support Library Data Structures](#7.4).

Sources: [src/support/file.h:55-60]()

---

