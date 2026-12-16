<!-- source: DeepWiki mcp.deepwiki.com · repo danigargu/deREferencing · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dereferencing.py](dereferencing.py)
- [dereferencing/__init__.py](dereferencing/__init__.py)
- [dereferencing/views/__init__.py](dereferencing/views/__init__.py)
- [ida-plugin.json](ida-plugin.json)

</details>



**deREferencing** is an IDA Pro plugin designed to enhance live debugging sessions by introducing custom register and stack views equipped with multi-level dereferenced pointer chains, memory type classification, and syntax colorization. Inspired by popular GDB exploit-development tools (such as PEDA, GEF, and pwndbg) [README.md:1-5](), it assists reverse engineers and vulnerability researchers in quickly inspecting memory contents, pointer references, stack frames, and function arguments without manually traversing addresses.

The plugin supports a wide range of architectures (**x86, x86-64, ARM, ARM64, MIPS32, and MIPS64**) [README.md:7(), ida-plugin.json:32-38]() and is compatible with **IDA Pro >= 7.1** [README.md:9-11(), ida-plugin.json:7]().

---

## Supported Architectures and Core Capabilities

deREferencing hooks into IDA's debugging subsystem (`idaapi.DBG_Hooks`) [dereferencing.py:55-62]() to automatically refresh its custom widgets when execution pauses or breakpoints are hit. The core capabilities include:
- **Register & Flags Views**: Displays general-purpose registers, flags, parsed call arguments, return addresses, and last error codes (`GLE`) with full dereference chains [dereferencing/views/registers.py]().
- **Stack Views**: Renders stack entries starting from the stack pointer or frame pointer with memory patching support and direct pointer chain tracing [dereferencing/views/stack.py]().
- **Pointer Chain Dereferencing**: Recursively resolves memory addresses up to a configurable depth (`MAX_DEREF_LEVELS`), annotating them with segment types (`T_STACK`, `T_HEAP`, `T_CODE`, `T_DATA`, `T_RODATA`, `T_RWX`), area names, and string previews.

Sources: [`README.md:1-64`](), [`ida-plugin.json:1-40`](), [`dereferencing.py:31-62`]()

---

## Repository Layout

The repository is structured with a main plugin loader at the root and a supporting Python package under `dereferencing/` containing the core logic, architecture definitions, UI views, and configuration options.

```mermaid
graph TD
    Root["Root Directory"] --> MainFile["dereferencing.py\n(PLUGIN_ENTRY & Hooks)"]
    Root --> Meta["ida-plugin.json & README.md"]
    Root --> Pkg["dereferencing/\n(Package Directory)"]
    
    Pkg --> Config["config.py\n(Tunable Settings)"]
    Pkg --> Constants["constants.py\n(Plugin Constants)"]
    Pkg --> Dbg["dbg.py\n(Debugger Abstraction)"]
    Pkg --> Regs["regs.py\n(RegisterSet Definitions)"]
    Pkg --> Utils["utils.py\n(Binary Analysis Helpers)"]
    Pkg --> Actions["actions.py\n(Menu Actions Framework)"]
    Pkg --> Qt["qt_compat.py\n(Qt Compatibility Layer)"]
    Pkg --> Views["views/\n(Custom UI Widgets)"]

    Views --> CustomView["custom.py\n(CustViewer Base)"]
    Views --> RegsView["registers.py\n(RegsFlagsViewer)"]
    Views --> StackView["stack.py\n(StackViewer)"]

    sub-graph Natural Language Space
      A["Plugin Entry & Lifecycle"]
      B["UI Views & Widgets"]
    end

    sub-graph Code Entity Space
      MainFile --> deREferencing_plugin_t["deREferencing_plugin_t"]
      MainFile --> DbgHook["DbgHook"]
      RegsView --> RegsFlagsViewer["RegsFlagsViewer"]
      StackView --> StackViewer["StackViewer"]
    end

    style Root fill:#fff,stroke:#000,stroke-width:1px
    style Pkg fill:#fff,stroke:#000,stroke-width:1px
    style Views fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: High-level repository layout bridging natural language concepts to code entities.*

Sources: [`dereferencing.py:1-152`](), [`dereferencing/views/__init__.py:1-16`]()

---

## Child Pages

For detailed instructions on installation, usage, configuration, and technical internals, refer to the child documentation pages:

- **[Installation and Usage](#1.1)** — Covers installation via `hcli` or manual file placement, menu integration under `Debugger -> Debugger Windows`, hotkeys (`Alt-Shift-D` / `Alt-Shift-E`), desktop layout persistence, and view shortcuts.
- **[Configuration (config.py)](#1.2)** — Details every tunable parameter in `dereferencing/config.py` (such as `ARROW_SYMBOL`, `MAX_DEREF_LEVELS`, `STACK_ENTRIES`, `HIGHLIGHT_CHANGES`, and `PARSE_CALL_ARGS`) and their consuming components.

Sources: [`README.md:1-64`](), [`ida-plugin.json:1-40`]()

---

