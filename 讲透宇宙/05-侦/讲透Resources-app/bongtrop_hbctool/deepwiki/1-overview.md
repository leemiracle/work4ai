<!-- source: DeepWiki mcp.deepwiki.com · repo bongtrop/hbctool · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hbctool/__init__.py](hbctool/__init__.py)
- [hbctool/hbc/__init__.py](hbctool/hbc/__init__.py)
- [image/hbctool_example.gif](image/hbctool_example.gif)
- [image/hbctool_example.mp4](image/hbctool_example.mp4)

</details>



`hbctool` is a command-line interface (CLI) tool designed for disassembling and assembling Hermes Bytecode (`HBC`), which is commonly utilized by React Native applications on Android [README.md:1-7](). When React Native source code is compiled for the Hermes engine (often found in Android bundles as `index.android.bundle`), `hbctool` allows security researchers and developers to analyze, modify, and repackage the bytecode via an intermediate assembly format known as Hermes Assembly (`HASM`) [README.md:5-7, README.md:63]().

## High-Level Architecture

The architecture of `hbctool` follows a modular pipeline pattern. The CLI layer processes user arguments and delegates operations to the HBC version dispatcher. The dispatcher identifies the bytecode version using the file's magic number and version header, routing execution to the corresponding version module. These modules parse binary segments into internal representations or export them back to binary streams via low-bit I/O and translation utilities.

### High-Level Architecture Flow

```mermaid
graph TD
    CLI["hbctool/__init__.py:main()"] -->|docopt args| Dispatcher["hbctool/hbc/__init__.py:load() / dump()"]
    Dispatcher -->|Version Check| VersionMap["hbctool/hbc/__init__.py:HBC"]
    VersionMap -->|HBC59 - HBC85| VersionModule["hbctool/hbc/hbcXX/"]
    VersionModule -->|Translate / Parse| HASM["hbctool/hasm.py"]
```
*Sources: [README.md:31-61](), [hbctool/__init__.py:27-56](), [hbctool/hbc/__init__.py:11-53]()*

### Bytecode Processing Pipeline

```mermaid
graph LR
    InputFile["index.android.bundle"] -->|BitReader| HBCDispatcher["hbctool/hbc/__init__.py:load()"]
    HBCDispatcher -->|Version Module| Parser["parser.py / translator.py"]
    Parser -->|Internal JSON Object| HASMDump["hbctool/hasm.py:dump()"]
    HASMDump -->|HASM Files| OutputDir["HASM Output Directory"]
```
*Sources: [hbctool/__init__.py:30-41](), [hbctool/hbc/__init__.py:27-36]() *

## Supported Hermes Bytecode Versions

`hbctool` maintains support for multiple versions of the Hermes Bytecode specification. Version routing is centrally managed through the `HBC` dictionary mapping version integers to their respective implementation classes [hbctool/hbc/__init__.py:18-25]():

- **Version 85**: `HBC85` [hbctool/hbc/__init__.py:3](), [hbctool/hbc/__init__.py:19]()
- **Version 84**: `HBC84` [hbctool/hbc/__init__.py:4](), [hbctool/hbc/__init__.py:20]()
- **Version 76**: `HBC76` [hbctool/hbc/__init__.py:5](), [hbctool/hbc/__init__.py:21]()
- **Version 74**: `HBC74` [hbctool/hbc/__init__.py:6](), [hbctool/hbc/__init__.py:22]()
- **Version 62**: `HBC62` [hbctool/hbc/__init__.py:7](), [hbctool/hbc/__init__.py:23]()
- **Version 59**: `HBC59` [hbctool/hbc/__init__.py:8](), [hbctool/hbc/__init__.py:24]()

*Sources: [hbctool/hbc/__init__.py:3-25]()*

## Related Documentation and Child Pages

For more detailed information regarding specific subsystems, refer to the child pages:

- **Getting Started & Installation**: See [Getting Started & Installation](#1.1) for details on installing via pip or Poetry, building wheels, running disassembly and assembly workflows, and handling `index.android.bundle` files.
- **CLI Entry Point and Packaging**: See [CLI Entry Point and Packaging](#1.2) for details on the `docopt` usage definitions, `main()`, `disasm()`, and `asm()` routines in `hbctool/__init__.py`, project metadata constants, and script mappings.

*Sources: [README.md:23-61](), [hbctool/__init__.py:1-71]()*

---

