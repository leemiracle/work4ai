<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keypatch · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Keypatch-slides.pdf](Keypatch-slides.pdf)
- [README.md](README.md)
- [TUTORIAL.md](TUTORIAL.md)
- [keypatch.py](keypatch.py)

</details>



This page describes what Keypatch is, the problem it solves, its supported architectures, the tools it exposes, and how its major components relate to each other at the highest level. For installation steps, see [Installation](#2). For internal architecture details, see [Architecture](#3).

---

## What Keypatch Is

Keypatch is a single-file IDA Pro plugin ([`keypatch.py`]()) that replaces IDA Pro's built-in assembler with the [Keystone Engine](http://keystone-engine.org). It is implemented entirely in Python and requires no compilation. The plugin won the [Hex-Rays Plugin Contest 2016](https://www.hex-rays.com/contests/2016/index.shtml).

It is confirmed to work on IDA Pro versions 6.4 through 7.5 and supports both Python 2 and Python 3 via a compatibility shim.

Sources: [README.md:1-14](), [keypatch.py:1-11]()

---

## The Problem It Solves

IDA Pro's built-in assembler has three major shortcomings that Keypatch addresses:

| Problem | Keypatch Solution |
|---|---|
| Built-in assembler is X86-only | Supports 14 architecture/mode targets via Keystone |
| Built-in X86 assembler does not understand many modern instructions | Delegates to the actively-maintained Keystone Engine |
| Poor user experience (no live preview, no NOP padding, no undo) | Live encoding preview, NOP padding, undo via `patch_info`, auto-comments |

Sources: [README.md:19-34]()

---

## Supported Architectures

The full set of supported architecture/mode pairs is declared in `Keypatch_Asm.arch_lists` [keypatch.py:268-283]():

| Display Name | Keystone Arch | Keystone Mode |
|---|---|---|
| X86 16-bit | `KS_ARCH_X86` | `KS_MODE_16` |
| X86 32-bit | `KS_ARCH_X86` | `KS_MODE_32` |
| X86 64-bit | `KS_ARCH_X86` | `KS_MODE_64` |
| ARM | `KS_ARCH_ARM` | `KS_MODE_ARM` |
| ARM Thumb | `KS_ARCH_ARM` | `KS_MODE_THUMB` |
| ARM64 (ARMv8) | `KS_ARCH_ARM64` | `KS_MODE_LITTLE_ENDIAN` |
| Hexagon | `KS_ARCH_HEXAGON` | `KS_MODE_BIG_ENDIAN` |
| Mips32 | `KS_ARCH_MIPS` | `KS_MODE_MIPS32` |
| Mips64 | `KS_ARCH_MIPS` | `KS_MODE_MIPS64` |
| PowerPC 32 | `KS_ARCH_PPC` | `KS_MODE_PPC32` |
| PowerPC 64 | `KS_ARCH_PPC` | `KS_MODE_PPC64` |
| Sparc 32 | `KS_ARCH_SPARC` | `KS_MODE_SPARC32` |
| Sparc 64 | `KS_ARCH_SPARC` | `KS_MODE_SPARC64` |
| SystemZ | `KS_ARCH_SYSTEMZ` | `KS_MODE_BIG_ENDIAN` |

The active architecture is auto-detected from IDA's `inf_get_procname()` / `info.procname` at startup via `Keypatch_Asm.get_hardware_mode()` [keypatch.py:311-395]() and can be overridden in any tool dialog.

Sources: [keypatch.py:268-283](), [keypatch.py:311-395]()

---

## Component Topology

Keypatch is a thin plugin layer. It does not read or write binary files directly — all I/O goes through IDA Pro's existing infrastructure.

**Diagram: Runtime Component Topology**

```mermaid
graph TD
    User["Analyst / Reverse Engineer"]
    IDA["IDA Pro\n(Host Process)"]
    KP["keypatch.py\n(IDA Plugin — Python)"]
    KS["keystone-engine\n(Python binding + native library)"]
    IDB[("IDA Database\n.idb / .i64")]
    BIN["Binary File on Disk"]
    VER["VERSION_STABLE\n(GitHub raw file)"]

    User -->|"Ctrl-Alt-K, Edit menu,\nright-click context menu"| KP
    IDA -->|"loads at startup via\nKEYPATCH_WANTED_NAME"| KP
    KP -->|"asm text + arch + mode\nvia Ks.asm()"| KS
    KS -->|"encoded bytes"| KP
    KP -->|"idaapi.patch_byte()\nidc.set_cmt()"| IDB
    IDB -->|"reflects in\ndisassembly view"| User
    IDB -->|"Edit > Patch program >\nApply patches to input file"| BIN
    KP -->|"HTTP GET\nurl_download()"| VER
```

Sources: [keypatch.py:1-11](), [keypatch.py:110-127](), [keypatch.py:210-240](), [keypatch.py:788-808]()

---

## Tools Summary

Keypatch exposes five user-facing tools. All five are reachable via the `Edit | Keypatch` menu and the right-click context menu in the disassembly view. The `Ctrl-Alt-K` hotkey dispatches to either **Patcher** or **Fill Range** depending on whether a code range is selected.

| Tool | Entry Point Function | Key Operation | Modifies Binary? |
|---|---|---|---|
| Patcher | `patcher()` | Assemble and patch one instruction at current address | Yes (IDA DB) |
| Fill Range | `fill_range()` | Fill selected address range with repeated instruction or hex bytes | Yes (IDA DB) |
| Search | `search()` | Assemble and scan binary for matching bytes | No |
| Undo Last Patching | `undo()` | Restore bytes from `patch_info` stack | Yes (IDA DB) |
| Check for Update | `updater()` | Fetch `VERSION_STABLE` from GitHub and compare | No |

For detailed documentation of each tool, see [Tools Reference](#4).

**Diagram: Hotkey and Menu Routing to Tool Functions**

```mermaid
flowchart TD
    HK["Ctrl-Alt-K"]
    MN["Edit | Keypatch | ..."]
    RC["Right-click > Keypatch > ..."]

    subgraph "keypatch.py tool entry points"
        P["patcher()"]
        FR["fill_range()"]
        S["search()"]
        U["undo()"]
        CU["updater()"]
        AB["about()"]
    end

    HK -->|"no range selected\nread_range_selection() == False"| P
    HK -->|"range selected\nread_range_selection() == True"| FR
    MN --> P & FR & S & U & CU & AB
    RC --> P & FR & S & U & CU & AB
```

Sources: [keypatch.py:1-18](), [README.md:54-94]()

---

## Internal Class Structure

All logic lives in a single file, [`keypatch.py`](). Five classes divide the responsibilities:

**Diagram: Class Relationships in keypatch.py**

```mermaid
graph TD
    Plugin["Keypatch_Plugin_t\n(idaapi.plugin_t)\ninit() / term() / run()"]
    Asm["Keypatch_Asm\narch detection\nassemble()\npatch_code()\nfill_code()"]
    Form["Keypatch_Form\n(idaapi.Form base)\nOnFormChange()\n_update_encoding()"]
    Patcher["Keypatch_Patcher\n(Keypatch_Form)"]
    FillRange["Keypatch_FillRange\n(Keypatch_Form)"]
    Search["Keypatch_Search\n(Keypatch_Form)"]
    MenuCtx["Kp_Menu_Context\n(idaapi.action_handler_t)\none subclass per menu action"]
    Hooks["Hooks\n(idaapi.UI_Hooks)\nright-click injection"]
    PatchInfo["patch_info\n(global list)\nundo history"]

    Plugin -->|"owns instance of"| Asm
    Plugin -->|"registers"| Hooks
    Plugin -->|"registers"| MenuCtx
    MenuCtx -->|"instantiates"| Patcher
    MenuCtx -->|"instantiates"| FillRange
    MenuCtx -->|"instantiates"| Search
    Patcher -->|"inherits"| Form
    FillRange -->|"inherits"| Form
    Search -->|"inherits"| Form
    Form -->|"calls"| Asm
    Asm -->|"appends to"| PatchInfo
    Plugin -->|"reads/writes"| PatchInfo
    Hooks -->|"triggers"| MenuCtx
```

Sources: [keypatch.py:266-1046](), [keypatch.py:1049-1196](), [keypatch.py:1252-1600]()

---

## Patch Staging Model

A key design point: patches are **staged** in the IDA database, not written directly to disk. Applying patches to the actual binary file is a separate, manual, irreversible step through IDA Pro's own menu.

```mermaid
stateDiagram-v2
    [*] --> "Unmodified": "Binary loaded into IDA Pro"
    "Unmodified" --> "Staged in IDA DB": "patch_code() or fill_code()\nwrites via idaapi.patch_byte()"
    "Staged in IDA DB" --> "Staged in IDA DB": "More patches\neach recorded in patch_info[]"
    "Staged in IDA DB" --> "Unmodified": "undo() reads patch_info\nrestores orig_bytes"
    "Staged in IDA DB" --> "Written to Disk": "Edit > Patch program >\nApply patches to input file\n(IDA built-in, irreversible)"
```

Sources: [keypatch.py:850-937](), [keypatch.py:942-1003](), [README.md:66-67]()

---

## Key Constants and Global State

| Symbol | Location | Purpose |
|---|---|---|
| `VERSION` | [keypatch.py:111]() | Current plugin version string (e.g. `"2.2"`) |
| `KP_GITHUB_VERSION` | [keypatch.py:118]() | URL polled by `updater()` for version checks |
| `KP_CFGFILE` | [keypatch.py:124]() | Path to `keypatch.cfg` in IDA user directory |
| `patch_info` | [keypatch.py:127]() | Global list storing undo history entries |
| `X86_NOP` | [keypatch.py:121]() | `"\x90"` — used for NOP padding on X86 |

For configuration file details, see [Configuration](#5). For the undo mechanism, see [Undo Mechanism](#3.4).

Sources: [keypatch.py:109-127]()

---

