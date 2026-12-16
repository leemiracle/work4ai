<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [retrokit/cli.py](retrokit/cli.py)
- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [tests/test_formats.py](tests/test_formats.py)

</details>



## Purpose and Scope

This wiki page defines domain-specific terms, binary file formats, compiler terminology, and internal architectural concepts used throughout the `retrokit` codebase. Each entry includes technical details regarding its implementation, data flow, and direct code pointers to the modules where these concepts are parsed, analyzed, or manipulated.

---

## Binary Formats and Loaders

### LE/LX (Linear Executable)
A 32-bit linear executable format originally designed for IBM OS/2 2.0 and later adopted by Watcom C/C++ developers for 32-bit DOS extenders (e.g., DOS/4GW). Unlike PE files, LE/LX images use a page-mapped object model where sections are mapped to virtual memory pages.
- **Implementation & Parsing**: Handled in `retrokit/formats.py` via the `LinearExecutable` class, which maps linear Ghidra addresses back to physical file offsets using the object table and page map [retrokit/formats.py:150-168]().
- **Detection**: Identified via `formats.find_le()` which checks for the `LE` or `LX` magic bytes and verifies header integrity [retrokit/formats.py:118-148]().

### PE (Portable Executable)
The standard 32-bit (and 64-bit) executable format for Windows NT and Win32 applications, common among games built with Microsoft Visual C++ (MSVC) from the mid-1990s onward.
- **Implementation & Parsing**: Identified and validated in `retrokit/formats.py` through standard DOS header `lfanew` offsets pointing to the `PE\0\0` signature.
- **Pipeline Integration**: Processed using Ghidra's built-in PE loader coupled with custom post-processing passes in `retrokit/ghidra_scripts/` and `retrokit/pipeline.py`.

### DOS Extender (DOS/4GW, PMODE/W, CauseWay, WDOSX)
A software layer that allows 32-bit protected-mode x86 DOS applications to run on top of raw DOS or real-mode environments by providing a 32-bit flat memory model and bridging DOS/BIOS interrupts.
- **Extender Types**: `retrokit` recognizes major period extenders including `DOS/4GW`, `DOS/32A`, `PMODE/W`, `CauseWay`, `WDOSX`, and `Phar Lap` [retrokit/formats.py:14-21]().
- **Identification**: Detected by scanning binary headers and stub strings inside `formats.identify()` [retrokit/formats.py:14-21]().

```mermaid
graph TD
    A["Binary File Input"] --> B{{"formats.identify()"}}
    B -->|LE/LX Magic| C["LinearExecutable Model"]
    B -->|PE Magic| D["Win32 PE Parser"]
    C --> E["DOS Extender Detection: DOS/4GW / PMODE/W / CauseWay"]
    D --> F["Rich Header & MSVC Version Extraction"]
    
    subclass A,B,C,D,E,F codeNode;
```
*Sources: [retrokit/formats.py:14-21](), [retrokit/formats.py:118-168]()*

---

## Toolchain and Compilation Artifacts

### Fixup
A relocation record or pointer reference pointing from one location in a binary to another (e.g., a data pointer inside code or a reference in a pointer table). Watcom and MSVC binaries rely heavily on fixups for navigating virtual memory tables.
- **Usage**: Extracted during the headless Ghidra analysis phase and dumped to `decomp/fixups.txt`. They form the backbone of pointer-table discovery and cross-referencing in `retrokit/mcp_server.py` [retrokit/mcp_server.py:119-128]().

### Cspec (Compiler Specification)
An XML-based Ghidra architecture definition file that specifies register conventions, parameter passing rules, stack cleanup responsibility, and return value locations for specific compilers.
- **Implementation**: `retrokit` ships custom Open Watcom compiler specifications (`watcom` and `watcomreg`) in `retrokit/le-loader/data/languages/`, registered via `retrokit install-loader` [README.md:27-33]().
- **Detection**: Selected automatically or overridden via the `--cspec` CLI flag [retrokit/cli.py:134-138]().

### OMF and COFF
Object Module Format (OMF) and Common Object File Representation (COFF) are object file formats used by linkers to produce executable binaries.
- **Signatures**: `retrokit` builds function signature databases (`.sig.gz`) from OMF libraries (Watcom via `wlink`) and COFF libraries (MSVC) using `retrokit sigs build` [retrokit/cli.py:17-18]().

### Rich Header
An undocumented cryptographic structure embedded in MSVC PE files between the DOS stub and the PE header. It records a compressed tally of the exact Microsoft toolchain components, versions, and build numbers used to compile each object file.
- **Parsing**: Parsed in `retrokit/formats.py` via `rich_header()` by searching for the `DanS` key and XOR-decoding build identifiers [retrokit/formats.py:51-68]().
- **Mapping**: Mapped to specific Visual C++ product versions (e.g., VC++ 6.0, VS 2003) via `msvc_version()` [retrokit/formats.py:71-88]().

### RTTI (Run-Time Type Information) and vtable
C++ language features preserved in MSVC binaries that enable `dynamic_cast`, `typeid`, and virtual method dispatch.
- **Recovery**: `retrokit/rtti.py` scans binary buffers for complete MSVC RTTI hierarchies (`CompleteObjectLocator`, `ClassHierarchyDescriptor`, `BaseClassDescriptor`) to recover C++ class names, inheritance trees, and virtual method tables (`vtables`) [retrokit/cli.py:100-111]().

```mermaid
graph TD
    A["Binary Executable Buffer"] --> B["rtti.scan()"]
    B --> C["Locate CompleteObjectLocator"]
    C --> D["Extract ClassHierarchyDescriptor"]
    D --> E["Parse BaseClassDescriptor List"]
    E --> F["Reconstruct vtables & Class Names"]
    F --> G["Generate Name Proposals & CSV Output"]

    subclass A,B,C,D,E,F,G codeNode;
```
*Sources: [retrokit/cli.py:100-111](), [retrokit/rtti.py:1-50]() (implicit)*

---

## Analysis Concepts and Internals

### Noreturn
An attribute or optimization flag indicating that a specific function never returns control to its caller (e.g., `exit()`, `abort()`, or unrecoverable error handlers).
- **Handling**: Ghidra sometimes incorrectly flags functions as `noreturn`. The `retrokit` analysis pipeline identifies and removes incorrect noreturn flags to ensure proper control flow graph generation [README.md:92]().

### Varargs (Variable Arguments)
Functions that accept a variable number of arguments (e.g., `printf`).
- **Pipeline Adjustment**: The analysis pipeline corrects parameter counts on varargs functions to prevent decompiler stack corruption and argument mismatch issues [ROADMAP.md:61-64]().

### Headless Ghidra
Running the Ghidra reverse engineering framework without its graphical user interface via batch scripts and custom Java analysis extensions.
- **Orchestration**: `retrokit` manages headless Ghidra instances through `retrokit/ghidra.py`, passing custom automation scripts from `retrokit/ghidra_scripts/` to analyze binaries in automated pipelines.

### Protection / Packer
Binaries wrapped with software protection, compression, or copy-protection mechanisms (e.g., UPX, SteamStub, SecuROM, SafeDisc).
- **Detection**: `formats.protection()` analyzes section characteristics, entry point locations, and entropy heuristics to flag packed or encrypted binaries, warning the user that Ghidra's output may represent the stub rather than game logic [tests/test_formats.py:56-70]().

---

## Toolkit Architecture and Workspace Items

### MCP (Model Context Protocol)
An open JSON-RPC protocol over standard input/output that allows AI assistants (such as Claude Code) to query workspaces and invoke tools.
- **Server Implementation**: `retrokit mcp` initializes an MCP server via `retrokit/mcp_server.py`, allowing agents to inspect functions, call graphs, strings, and fixups, as well as propose names and trigger background re-exports [retrokit/mcp_server.py:1-15]().

### Workspace
An isolated directory structure containing the state, logs, Ghidra project files, and exported artifacts of an analyzed binary.
- **Layout**: Managed by `retrokit/workspace.py` and `retrokit/cli.py`, containing `retrokit.json`, a `decomp/` directory with code and indexes, a `notes/` directory for name proposals, and a `ghidra_project/` folder [README.md:46-60]().

```mermaid
graph TD
    A["retrokit analyze GAME.EXE"] --> B["Workspace Directory: GAME_analysis/"]
    B --> C["retrokit.json: Configuration & State"]
    B --> D["decomp/: C Code, CSV Indexes, Call Graphs"]
    B --> E["notes/: CSV Name Proposals & Markdown Notes"]
    B --> F["ghidra_project/: Underlying Ghidra Project"]
    B --> G["logs/: Pipeline Execution Logs"]

    subclass A,B,C,D,E,F,G codeNode;
```
*Sources: [README.md:46-60](), [retrokit/cli.py:121-144]() (implicit)*

### Decomp
The export subdirectory (`decomp/`) within a workspace containing all flattened text analysis artifacts.
- **Artifacts**: Includes `<exe>_decompiled.c`, `functions.csv`, `calls.txt`, `strings.txt`, `fixups.txt`, `data_symbols.txt`, and `imports.txt` [README.md:52-59]().

### Sig & Fuzzy Tier
A mechanism for identifying standard library functions compiled into third-party binaries.
- **Sig Files**: Compressed signature databases (`.sig.gz`) matched against binary code blocks [README.md:84-87]().
- **Fuzzy Tier**: Implemented in `retrokit/fuzzy.py`, this component handles approximate signature matching for different compiler versions using instruction shape normalization, 4-grams, and callee scoring [README.md:86-87]().

### Baseline
A quantitative metrics snapshot stored in `tests/baseline.json` that tracks pipeline effectiveness (e.g., function counts, unresolved references, prototype success rates) across a reference test corpus to prevent regressions.
- **Evaluation**: Evaluated using the regression harness and scoring functions in `tests/` [ROADMAP.md:59-60]().

---
Sources: [README.md:27-100](), [ROADMAP.md:20-64](), [retrokit/cli.py:100-144](), [retrokit/formats.py:14-88](), [retrokit/mcp_server.py:1-128](), [tests/test_formats.py:56-70]()