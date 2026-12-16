<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · page 5 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/ktool.py](src/ktool/ktool.py)
- [src/ktool/ktool_script.py](src/ktool/ktool_script.py)
- [src/ktool/window.py](src/ktool/window.py)

</details>



## Purpose and Scope

The `ktool` framework provides three distinct user-facing interfaces built atop its core parsing and analysis pipeline: a programmatic Public Python API for integration into scripts and external tooling, a robust Command Line Interface (CLI) for batch processing and automated tasks, and an interactive Terminal User Interface (TUI) for manual reverse engineering. 

This page provides a high-level overview of these entry points and their architectural relationships. For deep technical details, refer to the respective child pages:
- Public Python API: For details, see [Public Python API (ktool.py)](#5.1)
- Command Line Interface: For details, see [Command Line Interface](#5.2)
- Terminal GUI: For details, see [Terminal GUI (window.py)](#5.3)

Sources: `src/ktool/ktool.py:1-40`, `src/ktool/ktool_script.py:1-50`, `src/ktool/window.py:1-80`

---

## Overview of Front-Ends and Entry Points

The user interfaces act as entry points that translate user intentions or script calls into invocations of `ktool`'s loading, parsing, and generator subsystems. 

```mermaid
graph TD
    sub0["User Interfaces"] --> sub1["Public Python API"]
    sub0 --> sub2["Command Line Interface"]
    sub0 --> sub3["Terminal GUI"]
    
    sub1 -->|"Calls"| code1["src/ktool/ktool.py"]
    sub2 -->|"Invokes"| code2["src/ktool/ktool_script.py"]
    sub3 -->|"Renders via Curses"| code3["src/ktool/window.py"]
    
    code1 --> core["MachOImageLoader / ObjCImage / Generators"]
    code2 --> core
    code3 --> core
```
*Figure 1: Natural Language Space to Code Entity Space mapping user interfaces to their underlying implementation files.*

Sources: `src/ktool/ktool.py:40-183`, `src/ktool/ktool_script.py:165-197`, `src/ktool/window.py:29-50`

---

## 5.1 Public Python API (`ktool.py`)

The Public Python API standardizes interactions with `ktool` via a set of high-level functions [src/ktool/ktool.py:5-9] that abstract away internal parser structures, slice handling, and memory mapping. 

Key functions exposed in this module include:
- `load_macho_file()`: Initializes a `MachOFile` from a binary stream [src/ktool/ktool.py:40-60].
- `load_image()`: Dispatches to `MachOImageLoader` to yield a fully-parsed `Image` [src/ktool/ktool.py:75-106].
- `load_objc_metadata()` and `load_swift_metadata()`: Extracts Objective-C and Swift language runtimes [src/ktool/ktool.py:141-156].
- `generate_headers()` and `generate_text_based_stub()`: Produces C/ObjC header dictionaries and TBD/YAML manifests [src/ktool/ktool.py:158-181].
- `macho_verify()` and `macho_combine()`: Validates file integrity and combines multiple slices into fat binaries [src/ktool/ktool.py:108-138, 183].

For details, see [Public Python API (ktool.py)](#5.1).

Sources: `src/ktool/ktool.py:40-183`

---

## 5.2 Command Line Interface (`ktool_script.py`)

The CLI entry point is structured around an argument parser with global options (logging levels, color toggles, memory-mapping flags) and numerous subcommand handlers [src/ktool/ktool_script.py:165-197]. 

```mermaid
graph TD
    cli["Command Line Entrypoint src/ktool/ktool_script.py:main()"] --> subcmd["Subcommands"]
    subcmd --> openCmd["open (GUI)"]
    subcmd --> jsonCmd["json (Serialize)"]
    subcmd --> csCmd["cs (CodeSign)"]
    subcmd --> kcacheCmd["kcache (Kernel Cache)"]
    subcmd --> others["dump / symbols / info / insert / edit / lipo"]
```
*Figure 2: CLI Command Dispatch Structure bridging natural language invocation to `ktool_script.py` subcommand handlers.*

Supported subcommands include binary inspection (`dump`, `json`, `symbols`, `info`), manipulation (`insert`, `edit`, `lipo`), container analysis (`kcache`, `cs`), and launching the interactive TUI (`open`) [src/ktool/ktool_script.py:165-197].

For details, see [Command Line Interface](#5.2).

Sources: `src/ktool/ktool_script.py:165-197`

---

## 5.3 Terminal GUI (`window.py`)

The terminal GUI provides an interactive, curses-based [src/ktool/window.py:29] environment for browsing Mach-O binaries, inspecting Objective-C classes, and navigating symbols. 

It implements an object-oriented abstraction over standard low-level curses routines, avoiding cryptic coordinate handling via a custom layout hierarchy (`KToolScreen`, sidebar and main view panes, and overlay components) [src/ktool/window.py:18-50]. Content is populated asynchronously or synchronously via loaders such as `KToolMachOLoader` and `KToolKernelCacheLoader`.

For details, see [Terminal GUI (window.py)](#5.3).

Sources: `src/ktool/window.py:18-50`

---

