<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/ROADMAP.md](docs/ROADMAP.md)
- [retrokit/__init__.py](retrokit/__init__.py)

</details>



`retrokit` is a specialized headless Ghidra toolkit designed for the reverse engineering of 32-bit DOS LE/LX and Win32 PE games released roughly between 1993 and 2010 [README.md:1-13](). The toolkit bridges the gap between raw binary executables and structured human-readable source code workspaces, providing automated symbol recovery, compiler-specific calling convention handling, library signature matching, and AI agent integration via the Model Context Protocol (MCP) [README.md:5-17]().

Out of scope for the project are 64-bit binaries, .NET applications, console ROMs, 16-bit real-mode DOS code, and the circumvention of copy protection mechanisms [docs/ROADMAP.md:4]().

### Architecture Overview

The system architecture coordinates Python command-line dispatchers, standalone utility scripts, headless Ghidra extensions, and structured workspace outputs.

```mermaid
graph TD
    CLI["CLI Dispatcher cli.py"] --> Info["Format Detection info"]
    CLI --> Analyze["Pipeline Orchestration analyze"]
    CLI --> MCP["MCP Server mcp"]
    
    Analyze --> Loader["LE/LX Loader & PE Loader"]
    Analyze --> Scripts["Headless Ghidra ghidra_scripts/"]
    Analyze --> Sigs["Library Matching sigs.py"]
    
    Scripts --> Output["Workspace decomp/ & notes/"]
    MCP --> Output
```
Sources: [README.md:35-72](), [README.md:118-123]()

---

## 1.1. Getting Started and Environment Setup

To run `retrokit`, you need Python 3.10+, a JDK 21+ environment, and an unpacked installation of Ghidra 12.x [README.md:21-22](). Additional prerequisites include Open Watcom and `capstone` [README.md:8]().

Core setup commands involve installing the Python package, checking environment health via diagnostic checks, and compiling the custom LE/LX loader into your Ghidra installation:

```bash
pipx install git+https://github.com/nautilusbits/retrokit
retrokit doctor
retrokit install-loader
```
[README.md:25-28]()

For detailed installation instructions, environment validation, variable configuration (`$GHIDRA_INSTALL_DIR`), and packaging details, see [Getting Started and Environment Setup](#1.1).

Sources: [README.md:19-34]()

---

## 1.2. Typical Analysis Workflow

The end-to-end user journey moves from binary inspection to fully analyzed workspaces containing decompiled source code, cross-references, fixup maps, and symbol notes [README.md:37-60]().

### Analysis Pipeline and Artifact Generation

```mermaid
graph LR
    Bin["Binary GAME.EXE"] --> InfoCmd["retrokit info"]
    InfoCmd --> AnCmd["retrokit analyze"]
    AnCmd --> WS["Workspace Directory"]
    WS --> Decomp["decomp/_decompiled.c"]
    WS --> Tables["retrokit tables"]
    WS --> Names["retrokit names"]
    Names --> Reexport["retrokit reexport"]
```
Sources: [README.md:37-44](), [README.md:51-60]()

The typical workflow relies on the following sequential commands:
1. `retrokit info GAME.EXE`: Identifies format, DOS extender, compiler, and calling convention [README.md:38]()
2. `retrokit analyze GAME.EXE`: Executes the full headless Ghidra pipeline, generating an analysis workspace [README.md:39]()
3. `retrokit show`: Inspects specific functions or symbols [README.md:40]()
4. `retrokit tables`: Extracts function-pointer and string tables using pointer fixups [README.md:41]()
5. `retrokit names` & `retrokit reexport`: Applies community or agent-driven symbol proposals from CSV notes and regenerates export files [README.md:42-43]()

For a comprehensive walkthrough of the user journey, workspace directory structures (`decomp/`, `notes/`, `logs/`), and analysis parameters, see [Typical Analysis Workflow](#1.2).

Sources: [README.md:35-60]()

---

## 1.3. Project Roadmap and Changelog

The project development tracks structured milestones spanning DOS LE/LX support, Win32 PE analysis, library recognition knowledge bases, and MCP server capabilities [docs/ROADMAP.md:9-42](). Active releases follow semantic versioning, with current builds tracking version `0.2.1` [retrokit/__init__.py:2]().

Known decompiler limitations—such as stack conventions on pointer-table-only functions and decompiler noise within runtime libraries—are continually tracked against regression test baselines [docs/ROADMAP.md:59-71]().

For detailed version histories, feature additions, known decompiler issues, and planned milestones, see [Project Roadmap and Changelog](#1.3).

Sources: [docs/ROADMAP.md:1-71](), [CHANGELOG.md:1-69](), [retrokit/__init__.py:1-2]()

---

