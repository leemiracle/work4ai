# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CREDITS.TXT](CREDITS.TXT)
- [README.md](README.md)
- [keypatch.py](keypatch.py)

</details>



This page covers all steps required to get Keypatch running inside IDA Pro: dependency installation, plugin file placement, and verification. It does not cover how to use the tools once installed — for that, see the [Tools Reference](#4). For background on what Keypatch is and why it exists, see the [Overview](#1).

---

## Dependencies

Keypatch has three external dependencies beyond IDA Pro itself. All must be present before IDA Pro loads `keypatch.py`.

| Dependency | Purpose | Import in `keypatch.py` |
|---|---|---|
| `keystone-engine` | Assembles text instructions to bytes | `from keystone import *` |
| `six` | Python 2/3 compatibility shim | `import six` |
| IDA Pro (host) | Binary analysis platform and SDK | `import idc`, `import idaapi`, `import ida_ida` |

Sources: [keypatch.py:53-57]()

---

## Step 1 — Install Keystone Engine

Keypatch calls into the Keystone assembler library. The Python binding must match the bitness of IDA Pro's Python interpreter.

> **Bitness note:** IDA Pro versions before 7.0 embed a 32-bit Python interpreter. IDA 7.0 and later can be either 32-bit or 64-bit. The installed `keystone-engine` wheel must match. Installing via `pip` tied to the same Python IDA uses is the safest approach.

Run the following using the `pip` that belongs to IDA Pro's Python:

```
pip install keystone-engine
```

If `pip` is unavailable or the above fails, pre-built binaries are available at the Keystone download page. The appendix section of `README.md` covers this case in detail. [README.md:106-114]()

**Windows-specific:** If IDA shows "fail to load the dynamic library" after installation, the Microsoft Visual C++ runtime may be missing. Install it from the Microsoft download page for `vcredist_x86.exe`. [README.md:47-49]()

**Linux/macOS-specific:** The same "fail to load" error on non-Windows platforms typically means the 32-bit Keystone shared library is absent. Ensure you install the correct bitness. [README.md:49-50]()

Sources: [README.md:40-50](), [README.md:106-114]()

---

## Step 2 — Install the `six` Module

`keypatch.py` uses `six` for Python 2/3 compatibility in string handling. It is required even if you are running Python 3 only.

```
pip install six
```

The functions `to_string` and `to_hexstr` in `keypatch.py` reference `six.PY3` and `six.PY2` directly. If `six` is absent, the plugin fails to import. [keypatch.py:131-144]()

Sources: [keypatch.py:57](), [keypatch.py:131-144](), [README.md:41]()

---

## Step 3 — Copy `keypatch.py` to the IDA Plugins Directory

Copy the single file `keypatch.py` into the IDA Pro plugins directory. The location varies by platform and IDA version.

| Platform | Default Plugin Directory |
|---|---|
| Windows | `C:\Program Files (x86)\IDA 6.9\plugins` |
| macOS | `/Applications/IDA Pro 6.9/idaq.app/Contents/MacOS/plugins` |
| Linux | `/opt/IDA/plugins/` |

Adjust the path for your specific IDA Pro version number. After copying, restart IDA Pro.

Sources: [README.md:42-45]()

---

## Step 4 — Verify the Installation

After restarting IDA Pro, open any binary. The following diagram maps the expected observable outcomes to the code entities responsible for them.

**Diagram: Verification Checkpoints and Corresponding Code Entities**

```mermaid
flowchart TD
    A["IDA Pro starts"] --> B["keypatch.py loaded by IDA plugin loader"]
    B --> C{"import keystone\nimport six\nimport idaapi"}
    C -->|"all succeed"| D["Keypatch_Plugin_t.init() runs"]
    C -->|"any fail"| E["ImportError in IDA output window\nplugin not available"]
    D --> F["Menu: Edit | Keypatch appears"]
    D --> G["Hotkey Ctrl-Alt-K registered"]
    D --> H["Right-click context menu: Keypatch submenu"]
    F & G & H --> I["Installation verified"]
```

Sources: [keypatch.py:53-57](), [keypatch.py:60-107]()

Check each of the following after restarting IDA Pro with a binary loaded:

1. **Menu bar** — `Edit | Keypatch` menu exists with sub-items: Patcher, Fill Range, Search, Undo last patching, Check for update, About.
2. **Hotkey** — Pressing `Ctrl-Alt-K` opens the Patcher dialog (when no range is selected).
3. **Right-click** — A "Keypatch" submenu appears in the disassembly view's context menu.
4. **IDA output window** — No `ImportError` or `ModuleNotFoundError` messages referencing `keystone` or `six`.

---

## Python 2 vs Python 3 Compatibility

Keypatch explicitly supports both Python 2 and Python 3. The `six` library bridges the two. Several places in `keypatch.py` branch on `six.PY2` / `six.PY3`:

- String conversion in `to_string()` and `to_hexstr()` [keypatch.py:131-144]()
- URL download using `urllib2` (Python 2) or `urllib.request` (Python 3) [keypatch.py:211-215]()

No changes to `keypatch.py` are needed for either Python version; the module handles both at runtime.

---

## IDA SDK Version Compatibility

Keypatch supports IDA Pro SDK v6 and v7+. At import time, the code inspects `idaapi.IDA_SDK_VERSION` and imports the correct API names:

**Diagram: Import Branching by IDA SDK Version**

```mermaid
flowchart LR
    subgraph "keypatch.py import block"
        Check["idaapi.IDA_SDK_VERSION >= 700"]
        IDA7["Import from idc / idaapi\n(IDA 7+ names)\ne.g. get_operand_type\nprint_operand\nget_item_end"]
        IDA6["Import with aliases\n(IDA 6 names)\ne.g. GetOpType as get_operand_type\nGetOpnd as print_operand\nItemEnd as get_item_end"]
    end
    Check -->|"True"| IDA7
    Check -->|"False"| IDA6
```

This branching is entirely internal to `keypatch.py`. No user action is required for either IDA version.

Sources: [keypatch.py:59-106]()

---

## Installation Flow Summary

**Diagram: End-to-End Installation Steps**

```mermaid
flowchart TD
    S1["Step 1\npip install keystone-engine\n(match IDA Pro Python bitness)"]
    S2["Step 2\npip install six"]
    S3["Step 3\nCopy keypatch.py\nto IDA plugins directory"]
    S4["Step 4\nRestart IDA Pro"]
    S5["Step 5\nVerify: Edit | Keypatch menu present\nCtrl-Alt-K opens Patcher dialog"]

    S1 --> S2 --> S3 --> S4 --> S5
```

Sources: [README.md:38-50](), [keypatch.py:53-57]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Keypatch-slides.pdf](Keypatch-slides.pdf)
- [keypatch.py](keypatch.py)

</details>



This page describes the internal structure of Keypatch — specifically, the major classes, global state, and compatibility layers inside the single source file [`keypatch.py`](). For coverage of the tools each subsystem exposes to the user (Patcher, Fill Range, Search, Undo, Check for Update), see [Tools Reference](#4). For installation prerequisites, see [Installation](#2).

All of Keypatch's logic lives in one file: `keypatch.py`. The file defines five major subsystems, one piece of global undo state, and two compatibility shim layers (IDA SDK version and Python 2/3).

---

## Subsystem Overview

| Subsystem | Primary Class(es) | Role |
|---|---|---|
| Plugin Lifecycle | `Keypatch_Plugin_t` | IDA plugin entry point; wires all other subsystems together |
| Assembly Engine | `Keypatch_Asm` | Arch detection, Keystone assembly, IDA name resolution, byte patching |
| User Interface | `Keypatch_Form`, `Keypatch_Patcher`, `Keypatch_FillRange`, `Keypatch_Search` | Dialog forms with live-update callbacks |
| Menu System | `Kp_Menu_Context` and its six subclasses; `Hooks` | Registers IDA actions; injects items into Edit menu and right-click popup |
| Undo Mechanism | `patch_info` (module-level list) | Records every patch for single-level undo |

Two compatibility layers span all subsystems:

| Layer | Location | Purpose |
|---|---|---|
| IDA SDK 6 vs. 7+ | [keypatch.py:60-107]() | Aliases renamed `idc`/`idaapi` symbols to a unified name |
| Python 2 vs. 3 | [keypatch.py:129-144]() | `to_string()`, `to_hexstr()` normalize `str`/`bytes`/`unicode` |

---

## Component Relationship Diagram

The following diagram maps each subsystem to its concrete Python class and shows the ownership and call relationships between them.

**Diagram: Class-level component topology**

```mermaid
graph TD
    PLUGIN_ENTRY["\"PLUGIN_ENTRY()\nkeypatch.py:1935\""]

    subgraph "Plugin Lifecycle"
        KPPlugin["\"Keypatch_Plugin_t\n(idaapi.plugin_t)\n\ninit() / term() / run()\""]
    end

    subgraph "Assembly Engine"
        KPAsm["\"Keypatch_Asm\n\nget_hardware_mode()\nida_resolve()\nassemble()\npatch_code()\nfill_code()\""]
    end

    subgraph "UI Forms"
        KPForm["\"Keypatch_Form\n(idaapi.Form)\n\nsetup()\n_update_encoding()\nOnFormChange()\""]
        KPPatcher["\"Keypatch_Patcher\""]
        KPFillRange["\"Keypatch_FillRange\""]
        KPSearch["\"Keypatch_Search\""]
    end

    subgraph "Menu System"
        KpMC["\"Kp_Menu_Context\n(idaapi.action_handler_t)\n\nregister() / activate() / update()\""]
        KpMCPatcher["\"Kp_MC_Patcher\""]
        KpMCFill["\"Kp_MC_Fill_Range\""]
        KpMCUndo["\"Kp_MC_Undo\""]
        KpMCSearch["\"Kp_MC_Search\""]
        KpMCUpdater["\"Kp_MC_Updater\""]
        KpMCAbout["\"Kp_MC_About\""]
        Hooks["\"Hooks\n(idaapi.UI_Hooks)\n\nfinish_populating_widget_popup()\""]
    end

    subgraph "Undo State"
        PatchInfo["\"patch_info\n(module-level list)\n\n[(addr, asm,\norig_bytes, comment)]\""]
    end

    PLUGIN_ENTRY -->|"instantiates"| KPPlugin
    KPPlugin -->|"creates in init()"| KPAsm
    KPPlugin -->|"registers in init()"| KpMCPatcher
    KPPlugin -->|"registers in init()"| KpMCFill
    KPPlugin -->|"registers in init()"| KpMCUndo
    KPPlugin -->|"registers in init()"| KpMCSearch
    KPPlugin -->|"registers in init()"| KpMCUpdater
    KPPlugin -->|"registers in init()"| KpMCAbout
    KPPlugin -->|"hooks in init()"| Hooks

    KpMC -.->|"base class"| KpMCPatcher
    KpMC -.->|"base class"| KpMCFill
    KpMC -.->|"base class"| KpMCUndo
    KpMC -.->|"base class"| KpMCSearch
    KpMC -.->|"base class"| KpMCUpdater
    KpMC -.->|"base class"| KpMCAbout

    KpMCPatcher -->|"calls plugin.patcher()"| KPPlugin
    KpMCFill -->|"calls plugin.fill_range()"| KPPlugin
    KPPlugin -->|"opens"| KPPatcher
    KPPlugin -->|"opens"| KPFillRange
    KPPlugin -->|"opens"| KPSearch

    KPForm -.->|"base class"| KPPatcher
    KPForm -.->|"base class"| KPFillRange
    KPForm -.->|"base class"| KPSearch

    KPForm -->|"calls assemble()"| KPAsm
    KPPlugin -->|"calls patch_code()\nfill_code()"| KPAsm

    KPAsm -->|"appends to"| PatchInfo
    KPPlugin -->|"reads/pops from"| PatchInfo

    Hooks -->|"attaches popup actions"| KpMCPatcher
    Hooks -->|"attaches popup actions"| KpMCFill
```

Sources: [keypatch.py:266-1003](), [keypatch.py:1050-1454](), [keypatch.py:1517-1645](), [keypatch.py:1654-1936]()

---

## Data Flow: Assembly to Patch

The central operation in Keypatch is translating user-typed assembly text into bytes written to the IDA database. The following diagram traces that path through the class hierarchy.

**Diagram: Assembly-to-patch call chain**

```mermaid
sequenceDiagram
    participant Form as "Keypatch_Patcher\n/ Keypatch_FillRange"
    participant Plugin as "Keypatch_Plugin_t\npatcher() / fill_range()"
    participant Asm as "Keypatch_Asm"
    participant KS as "Keystone Engine\nks.asm()"
    participant IDA as "idaapi / idc\npatch_byte()\nplan_and_wait()"
    participant PI as "patch_info\n(global list)"

    Form->>Asm: "ida_resolve(assembly, address)"
    Asm-->>Form: "resolved_assembly (symbols → hex)"
    Form->>Asm: "assemble(resolved_assembly, address)"
    Asm->>KS: "ks.asm(fix_ida_syntax(assembly), address)"
    KS-->>Asm: "(encoding, count)"
    Asm-->>Form: "(encoding, count) — live preview"

    Note over Form,Plugin: "User clicks Patch"
    Plugin->>Asm: "patch_code(address, assembly, syntax, padding, save_origcode)"
    Asm->>Asm: "assemble() → encoding"
    Asm->>IDA: "patch_raw(address, patch_data, size)"
    IDA-->>Asm: "(patched_len, orig_data)"
    Asm->>IDA: "plan_and_wait(address, end)"
    Asm->>PI: "patch_info.append((addr, asm, orig_data, comment))"
```

Sources: [keypatch.py:611-782](), [keypatch.py:850-937](), [keypatch.py:1087-1132](), [keypatch.py:1825-1879]()

---

## Subsystem Details

### 1. Plugin Lifecycle — `Keypatch_Plugin_t`

`Keypatch_Plugin_t` [keypatch.py:1654-1931]() is the IDA plugin entry point, declared as a subclass of `idaapi.plugin_t`. It owns the `Keypatch_Asm` instance and orchestrates the entire plugin.

- **`init()`** [keypatch.py:1684-1751](): Registers all `Kp_Menu_Context` subclasses, installs the `Hooks` instance, attaches actions to the `Edit/Keypatch/` menu, loads configuration from `keypatch.cfg`, and creates `self.kp_asm`.
- **`term()`** [keypatch.py:1753-1766](): Unhooks `Hooks`, saves configuration to `keypatch.cfg`.
- **`run()`** [keypatch.py:1930-1931](): Called when the user presses `Ctrl-Alt-K`; delegates to `self.patcher()`.

The guard variable `kp_initialized` [keypatch.py:1649]() prevents menu items from being registered multiple times if `init()` is called more than once.

For a detailed state diagram of the lifecycle, see [Plugin Lifecycle](#3.1).

---

### 2. Assembly Engine — `Keypatch_Asm`

`Keypatch_Asm` [keypatch.py:266-1046]() encapsulates all assembly and patching logic. It holds no UI state. The class is instantiated once by `Keypatch_Plugin_t.init()` and shared across all dialog invocations.

Key responsibilities:

| Method | Purpose |
|---|---|
| `get_hardware_mode()` | Reads IDA's `inf` structure to determine CPU arch and bitness, returns `(KS_ARCH_*, KS_MODE_*)` |
| `ida_resolve()` | Replaces IDA symbol names in assembly text with their numeric addresses |
| `assemble()` | Wraps `ks.asm()`, applies `fix_ida_syntax()` to bridge IDA and Keystone syntax differences |
| `patch_code()` | Orchestrates a single-instruction patch: assemble → `patch()` → record to `patch_info` |
| `fill_code()` | Fills an address range by repeating encoded bytes → record to `patch_info` |
| `patch()` / `patch_raw()` | Write bytes via `idaapi.patch_byte()`; trigger IDA re-analysis via `plan_and_wait()` |

The `arch_lists` class attribute [keypatch.py:268-283]() defines the 14 supported architecture/mode combinations.

For a deep dive into architecture detection, syntax fixup, and the arch/mode matrix, see [Assembly Engine (Keypatch_Asm)](#3.2).

---

### 3. User Interface — `Keypatch_Form` and Subclasses

`Keypatch_Form` [keypatch.py:1050-1194]() is an `idaapi.Form` subclass that provides shared infrastructure for all three tool dialogs:

- **`setup()`** — populates arch/syntax dropdowns and reads the current instruction from IDA.
- **`_update_encoding()`** — calls `kp_asm.assemble()` and writes the result to the `c_encoding` control; triggered on every keystroke.
- **`OnFormChange()`** — overridden by each subclass to react to control changes.

The three concrete dialogs each add their own layout and controls:

| Class | File location | Form title |
|---|---|---|
| `Keypatch_Patcher` | [keypatch.py:1253-1306]() | `KEYPATCH:: Patcher` |
| `Keypatch_FillRange` | [keypatch.py:1198-1249]() | `KEYPATCH:: Fill Range` |
| `Keypatch_Search` | [keypatch.py:1345-1454]() | `KEYPATCH:: Search` |

Two additional non-`Keypatch_Form` dialogs exist for ancillary purposes: `About_Form` [keypatch.py:1458-1485]() and `Update_Form` [keypatch.py:1489-1512]().

For full UI documentation, see [User Interface System](#3.3).

---

### 4. Menu System — `Kp_Menu_Context` and `Hooks`

`Kp_Menu_Context` [keypatch.py:1517-1603]() is a base class for IDA action handlers (`idaapi.action_handler_t`). Its `register()` classmethod calls `idaapi.register_action()` to create a named action in IDA's action registry.

Six subclasses each implement `activate()` to call the corresponding `Keypatch_Plugin_t` method:

| Subclass | Calls | Line |
|---|---|---|
| `Kp_MC_Patcher` | `plugin.patcher()` | [keypatch.py:1569-1571]() |
| `Kp_MC_Fill_Range` | `plugin.fill_range()` | [keypatch.py:1575-1577]() |
| `Kp_MC_Undo` | `plugin.undo()` | [keypatch.py:1581-1583]() |
| `Kp_MC_Search` | `plugin.search()` | [keypatch.py:1587-1589]() |
| `Kp_MC_Updater` | `plugin.updater()` | [keypatch.py:1593-1595]() |
| `Kp_MC_About` | `plugin.about()` | [keypatch.py:1599-1601]() |

The `Hooks` class [keypatch.py:1608-1645]() subclasses `idaapi.UI_Hooks` and overrides `finish_populating_widget_popup()` (IDA ≥ 7) or `finish_populating_tform_popup()` (IDA < 7) to attach all six actions to the right-click context menu whenever the user right-clicks inside a disassembly view (`BWN_DISASM`).

For full UI system documentation, see [User Interface System](#3.3).

---

### 5. Undo Mechanism — `patch_info`

`patch_info` [keypatch.py:127]() is a module-level Python list. Every call to `patch_code()` or `fill_code()` appends a tuple:

```
(address, assembly_text, orig_bytes, patch_comment)
```

The `undo()` method in `Keypatch_Plugin_t` [keypatch.py:1805-1815]() pops the last entry and calls `patch_code()` with `undo=True`, which restores the original bytes and removes the Keypatch comment from the IDA database.

Only the most recently applied patch can be undone — `patch_info` is a stack, but `undo()` always removes the last element, providing a single level of undo.

For the full undo data model, see [Undo Mechanism](#3.4).

---

## Compatibility Shim Layers

### IDA SDK Version Shim

[keypatch.py:59-107]() and [keypatch.py:148-173]()

The block at the top of the file imports or aliases IDA API functions conditionally on `idaapi.IDA_SDK_VERSION`. Functions that were renamed between IDA 6 and IDA 7 are mapped to a single name used uniformly throughout the rest of the code.

**Diagram: IDA version shim mapping (selected symbols)**

```mermaid
graph LR
    subgraph "IDA >= 700"
        A1["\"idc.get_operand_type\""]
        A2["\"idc.print_operand\""]
        A3["\"idc.get_item_size\""]
        A4["\"idaapi.get_bytes\""]
        A5["\"idaapi.plan_and_wait\""]
    end
    subgraph "IDA < 700"
        B1["\"idc.GetOpType\""]
        B2["\"idc.GetOpnd\""]
        B3["\"idc.ItemSize\""]
        B4["\"idaapi.get_many_bytes\""]
        B5["\"idaapi.analyze_area\""]
    end
    subgraph "Keypatch internal name"
        C1["\"get_operand_type\""]
        C2["\"print_operand\""]
        C3["\"get_item_size\""]
        C4["\"get_bytes\""]
        C5["\"plan_and_wait\""]
    end
    A1 --> C1
    B1 --> C1
    A2 --> C2
    B2 --> C2
    A3 --> C3
    B3 --> C3
    A4 --> C4
    B4 --> C4
    A5 --> C5
    B5 --> C5
```

Sources: [keypatch.py:59-107](), [keypatch.py:148-173]()

For the full compatibility shim documentation, see [IDA Version Compatibility](#3.5).

### Python 2/3 Compatibility

The `to_string()` and `to_hexstr()` helpers [keypatch.py:131-144]() use the `six` library to normalize `bytes`, `str`, and `unicode` types across Python versions. The URL download helper `url_download()` [keypatch.py:210-240]() also imports `urllib2` or `urllib.request` conditionally.

---

## File Structure Summary

All code resides in `keypatch.py`. The logical sections of the file, in order, are:

| Lines | Content |
|---|---|
| [keypatch.py:1-57]() | Module docstring, debug hook, imports |
| [keypatch.py:59-107]() | IDA 6/7 import compatibility shim |
| [keypatch.py:109-127]() | Constants (`VERSION`, `KP_CFGFILE`, `patch_info`) |
| [keypatch.py:129-174]() | Python 2/3 and IDA helper functions |
| [keypatch.py:177-262]() | Standalone utility functions (`convert_hexstr`, `url_download`, `get_name_value`) |
| [keypatch.py:265-1046]() | `Keypatch_Asm` class |
| [keypatch.py:1049-1194]() | `Keypatch_Form` base class |
| [keypatch.py:1197-1454]() | `Keypatch_FillRange`, `Keypatch_Patcher`, `Keypatch_Search` forms; `SearchResultChooser` |
| [keypatch.py:1457-1512]() | `About_Form`, `Update_Form` |
| [keypatch.py:1515-1645]() | `Kp_Menu_Context` and subclasses; `Hooks` |
| [keypatch.py:1648-1936]() | `Keypatch_Plugin_t`; `PLUGIN_ENTRY()` |

---

# Page: Plugin Lifecycle

# Plugin Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keypatch.py](keypatch.py)

</details>



## Purpose and Scope

This page documents how IDA Pro loads, initializes, operates, and unloads Keypatch. It covers the `Keypatch_Plugin_t` class, the three IDA plugin lifecycle methods (`init`, `term`, `run`), the configuration loading helper, and the global initialization guard.

For details on the assembly engine instantiated during `init`, see [Assembly Engine (Keypatch_Asm)](#3.2). For the menu action handlers and right-click hook registered during `init`, see [User Interface System](#3.3). For the persistent options file read during `init` and written during `term`, see [Configuration](#5).

---

## Entry Point

IDA Pro discovers a plugin by calling the module-level function `PLUGIN_ENTRY` ([keypatch.py:1935-1936]()). It returns an instance of `Keypatch_Plugin_t`.

```
PLUGIN_ENTRY() → Keypatch_Plugin_t()
```

IDA then manages the returned object's lifetime, calling `init`, `run`, and `term` at the appropriate moments.

---

## `Keypatch_Plugin_t` Class

`Keypatch_Plugin_t` inherits from `idaapi.plugin_t` ([keypatch.py:1654-1931]()).

The class-level attributes that IDA Pro reads at load time are:

| Attribute | Value | Purpose |
|---|---|---|
| `wanted_name` | `"Keypatch Patcher"` | Display name in IDA's plugin list |
| `wanted_hotkey` | `"Ctrl-Alt-K"` | Default hotkey; calls `run()` |
| `flags` | `idaapi.PLUGIN_KEEP` | Keep plugin loaded for the session |
| `comment` | `"Keypatch plugin for IDA Pro ..."` | Tooltip string |
| `help` | URL string | Help reference |

`PLUGIN_KEEP` is significant: it tells IDA not to unload `keypatch.py` after the first invocation, so state such as `patch_info` and `self.kp_asm` persists for the entire session.

Sources: [keypatch.py:1654-1659]()

---

## Lifecycle State Diagram

**Plugin lifecycle states mapped to code methods**

```mermaid
stateDiagram-v2
    [*] --> "Loaded": "IDA calls PLUGIN_ENTRY()\nreturns Keypatch_Plugin_t()"
    "Loaded" --> "Initialized": "IDA calls init()\n- register Kp_MC_* actions\n- hooks.hook()\n- load_configuration()\n- self.kp_asm = Keypatch_Asm()\n- returns PLUGIN_KEEP"
    "Initialized" --> "Running": "User triggers hotkey / menu / right-click"
    "Running" --> "Running": "patcher() / fill_range() /\nsearch() / undo() / updater() / about()"
    "Running" --> "Terminated": "IDA Pro exits or plugin unloaded"
    "Initialized" --> "Terminated": "IDA Pro exits (no user action)"
    "Terminated" --> [*]: "IDA calls term()\n- hooks.unhook()\n- json.dump(opts, KP_CFGFILE)"
```

Sources: [keypatch.py:1684-1751](), [keypatch.py:1753-1766](), [keypatch.py:1930-1931]()

---

## `init()`

`init` ([keypatch.py:1684-1751]()) runs once when IDA Pro loads the plugin. It is guarded by the module-level boolean `kp_initialized` ([keypatch.py:1649]()) so that re-entrant or repeated calls do not re-register menus.

### Step-by-step sequence

**`init()` call sequence**

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant P as "Keypatch_Plugin_t"
    participant KMC as "Kp_MC_* subclasses"
    participant H as "Hooks"
    participant KA as "Keypatch_Asm"

    IDA->>P: "init()"
    P->>KMC: "Kp_MC_Patcher.register(self, label)"
    P->>KMC: "Kp_MC_Fill_Range.register(self, label)"
    P->>KMC: "Kp_MC_Undo.register(self, label)"
    P->>KMC: "Kp_MC_Search.register(self, label)"
    P->>KMC: "Kp_MC_Updater.register(self, label)"
    P->>KMC: "Kp_MC_About.register(self, label)"
    P->>H: "Hooks() → self.hooks"
    P->>H: "self.hooks.hook()"
    Note over P: "Check kp_initialized flag"
    P->>IDA: "attach_action_to_menu() × 6 (IDA ≥ 7)\nor add_menu_item() × N (IDA < 7)"
    P->>P: "load_configuration() → self.opts"
    P->>KA: "Keypatch_Asm() → self.kp_asm"
    P-->>IDA: "return PLUGIN_KEEP"
```

Sources: [keypatch.py:1684-1751]()

### Menu registration: IDA version branches

The `init` method forks on `idaapi.IDA_SDK_VERSION` to register menus in the format each IDA version expects:

| IDA Version | Method | Menu Path |
|---|---|---|
| ≥ 7.0 | `idaapi.attach_action_to_menu()` | `Edit/Keypatch/…` |
| 6.8 – 6.9 | `idaapi.add_menu_item()` | `Edit/Keypatch/…` |
| < 6.8 | `idaapi.add_menu_item()` | `Edit/Patch program/…` (fallback) |

Sources: [keypatch.py:1706-1735]()

### `kp_initialized` guard

`kp_initialized` is a module-level global set to `False` at import time ([keypatch.py:1649]()). Inside `init`, the menu registration and `Keypatch_Asm` construction only execute when it is `False`; the flag is then immediately set to `True` ([keypatch.py:1703-1704]()). This prevents duplicate menu items if `init` is somehow called more than once in a session.

---

## `load_configuration()`

`load_configuration` ([keypatch.py:1661-1682]()) is called from within `init`. It populates `self.opts`.

1. Attempts to open and `json.load` `KP_CFGFILE` (the path `keypatch.cfg` in the IDA user directory, constructed at module scope via `idaapi.get_user_idadir()`).
2. On `IOError` (file not found on first run), falls back to defaults silently.
3. Applies defaults for any missing keys:

| Key | Default value | Meaning |
|---|---|---|
| `c_opt_padding` | `1` | NOP padding enabled |
| `c_opt_comment` | `2` | Save original as comment enabled |
| `c_opt_chk` | `c_opt_padding \| c_opt_comment` | Combined checkbox bitmask for forms |

Sources: [keypatch.py:1661-1682]()

---

## `term()`

`term` ([keypatch.py:1753-1766]()) runs when IDA Pro exits or unloads the plugin.

```
1. Unhook self.hooks (removes right-click injection)
2. Guard: if self.opts is None, return early
3. json.dump(self.opts, open(KP_CFGFILE, "wt"))
```

The early return on `self.opts is None` handles the case where `init` completed only partially (e.g., a second call that was short-circuited by `kp_initialized`) and no configuration was ever loaded — in that situation, there is nothing to save.

Sources: [keypatch.py:1753-1766]()

---

## `run()`

`run` ([keypatch.py:1930-1931]()) is called by IDA when the user presses `Ctrl-Alt-K` from the keyboard shortcut registered in `wanted_hotkey`. It unconditionally delegates to `self.patcher()`.

```python
def run(self, arg):
    self.patcher()
```

`patcher()` itself checks whether a range is selected and redirects to `fill_range()` if so — so `run` effectively implements the context-sensitive dispatch described in [Tools Reference](#4).

Sources: [keypatch.py:1930-1931](), [keypatch.py:1825-1834]()

---

## Object Ownership After `init`

**Objects owned by `Keypatch_Plugin_t` after `init()` completes**

```mermaid
graph TD
    P["Keypatch_Plugin_t\n(idaapi.plugin_t)"]

    KA["self.kp_asm\n(Keypatch_Asm)"]
    H["self.hooks\n(Hooks / idaapi.UI_Hooks)"]
    OPTS["self.opts\n(dict from keypatch.cfg)"]
    KMC["Kp_MC_Patcher\nKp_MC_Fill_Range\nKp_MC_Undo\nKp_MC_Search\nKp_MC_Updater\nKp_MC_About\n(Kp_Menu_Context subclasses,\nregistered in idaapi action registry)"]
    MENU["Edit > Keypatch > ...\n(IDA menu entries,\nattached via idaapi)"]
    RC["Right-click disassembly popup\n(injected by Hooks)"]

    P -->|"self.kp_asm ="| KA
    P -->|"self.hooks ="| H
    P -->|"self.opts ="| OPTS
    P -->|"registers via .register()"| KMC
    KMC -->|"attach_action_to_menu()"| MENU
    H -->|"hook() activates"| RC
```

Sources: [keypatch.py:1684-1751](), [keypatch.py:1697-1700]()

---

## Summary Table

| Lifecycle Method | Trigger | Key Side Effects |
|---|---|---|
| `PLUGIN_ENTRY()` | IDA loads plugin at startup | Returns `Keypatch_Plugin_t` instance |
| `init()` | IDA calls after `PLUGIN_ENTRY` | Registers `Kp_MC_*` actions, hooks right-click, attaches menu items, loads config, creates `Keypatch_Asm` |
| `run(arg)` | User presses `Ctrl-Alt-K` | Calls `self.patcher()` |
| `term()` | IDA exits / plugin unloaded | Unhooks `Hooks`, writes `keypatch.cfg` via `json.dump` |
| `load_configuration()` | Called from `init()` | Reads/defaults `self.opts` from `KP_CFGFILE` |

---

# Page: Assembly Engine (Keypatch_Asm)

# Assembly Engine (Keypatch_Asm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Keypatch-slides.pdf](Keypatch-slides.pdf)
- [TODO](TODO)
- [keypatch.py](keypatch.py)

</details>



## Purpose and Scope

This page documents the `Keypatch_Asm` class — the core logic layer of Keypatch. It covers architecture detection, Keystone Engine instance construction, IDA name resolution, the IDA-to-Keystone syntax conversion layer, assembly, and byte-level patching of the IDA database.

The UI dialogs that call into `Keypatch_Asm` are documented in [User Interface System](#3.3). The undo history list (`patch_info`) that `Keypatch_Asm` writes to is documented in [Undo Mechanism](#3.4). IDA/version compatibility shims used throughout are documented in [IDA Version Compatibility](#3.5).

---

## Class Overview

`Keypatch_Asm` is defined at [keypatch.py:266]() and is instantiated once by `Keypatch_Plugin_t.init()`. A single instance is shared across all UI dialogs.

**Diagram: Keypatch_Asm method groups and their relationships**

```mermaid
graph TD
    subgraph "Detection"
        A["get_hardware_mode()"]
        B["update_hardware_mode()"]
        B --> A
    end

    subgraph "IDA Query"
        C["ida_get_disasm()"]
        D["ida_get_item()"]
        E["ida_get_disasm_range()"]
        F["check_address()"]
        G["get_op_dtype_name()"]
    end

    subgraph "Name Resolution"
        H["ida_resolve()"]
        I["get_name_value() [module-level]"]
        H --> I
    end

    subgraph "Assembly"
        J["assemble()"]
        K["fix_ida_syntax() [inner]"]
        L["eval_operand() [inner]"]
        M["is_thumb() [inner]"]
        J --> K
        K --> L
        J --> M
    end

    subgraph "Patching"
        N["patch_code()"]
        O["fill_code()"]
        P["patch()"]
        Q["patch_raw()"]
        N --> P
        O --> P
        P --> Q
    end

    N --> J
    N --> H
    O --> J
    C --> G
```

Sources: [keypatch.py:266-1046]()

---

## Supported Architecture/Mode Matrix

`Keypatch_Asm` exposes three class-level dictionaries that enumerate all supported configurations. These are used both for hardware auto-detection and for the architecture dropdowns in the UI forms.

### `arch_lists`

[keypatch.py:268-283]()

| Display Name | `KS_ARCH_*` | `KS_MODE_*` |
|---|---|---|
| X86 16-bit | `KS_ARCH_X86` | `KS_MODE_16` |
| X86 32-bit | `KS_ARCH_X86` | `KS_MODE_32` |
| X86 64-bit | `KS_ARCH_X86` | `KS_MODE_64` |
| ARM | `KS_ARCH_ARM` | `KS_MODE_ARM` |
| ARM Thumb | `KS_ARCH_ARM` | `KS_MODE_THUMB` |
| ARM64 (ARMV8) | `KS_ARCH_ARM64` | `KS_MODE_LITTLE_ENDIAN` |
| Hexagon | `KS_ARCH_HEXAGON` | `KS_MODE_BIG_ENDIAN` |
| Mips32 | `KS_ARCH_MIPS` | `KS_MODE_MIPS32` |
| Mips64 | `KS_ARCH_MIPS` | `KS_MODE_MIPS64` |
| PowerPC 32 | `KS_ARCH_PPC` | `KS_MODE_PPC32` |
| PowerPC 64 | `KS_ARCH_PPC` | `KS_MODE_PPC64` |
| Sparc 32 | `KS_ARCH_SPARC` | `KS_MODE_SPARC32` |
| Sparc 64 | `KS_ARCH_SPARC` | `KS_MODE_SPARC64` |
| SystemZ | `KS_ARCH_SYSTEMZ` | `KS_MODE_BIG_ENDIAN` |

### `endian_lists` and `syntax_lists`

[keypatch.py:285-294]()

`endian_lists` maps `"Little Endian"` / `"Big Endian"` to `KS_MODE_LITTLE_ENDIAN` / `KS_MODE_BIG_ENDIAN`. This is ORed into the mode at assembly time.

`syntax_lists` maps `"Intel"`, `"Nasm"`, `"AT&T"` to the corresponding `KS_OPT_SYNTAX_*` constants. Syntax selection is only active when `arch == KS_ARCH_X86`; all other architectures ignore it.

---

## Architecture Detection

### `get_hardware_mode()`

[keypatch.py:310-395]()

This is a `@staticmethod` that queries IDA's binary metadata and returns a `(arch, mode)` tuple suitable for passing directly to Keystone.

**Diagram: IDA procname → Keystone arch/mode mapping**

```mermaid
flowchart TD
    START["get_hardware_mode()"] --> QUERY["Read IDA info:\nis_64bit, is_32bit,\ncpuname, is_be"]
    QUERY --> C1{"cpuname == 'metapc'"}
    C1 -->|"yes"| X86["KS_ARCH_X86\n64→KS_MODE_64\n32→KS_MODE_32\nelse→KS_MODE_16"]
    C1 -->|"no"| C2{"cpuname.startswith('arm')"}
    C2 -->|"yes, 64bit"| ARM64["KS_ARCH_ARM64\nBE→KS_MODE_BIG_ENDIAN\nLE→KS_MODE_LITTLE_ENDIAN"]
    C2 -->|"yes, 32bit"| ARM["KS_ARCH_ARM\nKS_MODE_ARM | endian"]
    C2 -->|"no"| C3{"startswith('sparc')"}
    C3 -->|"yes"| SPARC["KS_ARCH_SPARC\nSPARC32 or SPARC64 | endian"]
    C3 -->|"no"| C4{"startswith('ppc')"}
    C4 -->|"yes"| PPC["KS_ARCH_PPC\nPPC32 or PPC64 | BIG_ENDIAN"]
    C4 -->|"no"| C5{"startswith('mips')"}
    C5 -->|"yes"| MIPS["KS_ARCH_MIPS\nMIPS32 or MIPS64 | endian"]
    C5 -->|"no"| C6{"startswith('systemz')\nor 's390x'"}
    C6 -->|"yes"| SYSZ["KS_ARCH_SYSTEMZ\nKS_MODE_BIG_ENDIAN"]
    C6 -->|"no"| NONE["(None, None)\nunsupported arch"]
```

Sources: [keypatch.py:310-395]()

**IDA SDK version compatibility:** For IDA SDK ≥ 900, the function calls `ida_ida.idainfo_is_64bit()`, `ida_ida.inf_get_procname()`, and `ida_ida.inf_is_be()` directly. For older SDKs it calls `idaapi.get_inf_structure()` and reads fields from the returned object, with a try/except for the `is_be()` vs `.mf` rename. [keypatch.py:314-335]()

### `update_hardware_mode()`

[keypatch.py:397-398]()

A thin wrapper that calls `get_hardware_mode()` and assigns the result to `self.arch` and `self.mode`. Called at construction time and again each time a UI dialog opens (via `Keypatch_Form.setup()`).

---

## IDA Data Access

These methods read data out of the IDA database without modifying it.

### `check_address(address)`

[keypatch.py:410-424]()

Returns:
- `1` — address is valid and mapped
- `-1` — address is valid Python integer but not mapped in the binary
- `0` — address is not a valid Python type (e.g., string passed accidentally)

Uses `is_mapped()` from the IDA SDK. All patching methods call this before proceeding.

### `ida_get_item(address, hex_output=False)`

[keypatch.py:486-504]()

Returns `(bytes, size)` for the instruction or data item at `address`. Returns `(None, 0)` if the address is not at the head of an item (`get_item_head()` check). Optionally hex-formats the bytes via `to_hexstr()`.

### `ida_get_disasm(address, fixup=False)`

[keypatch.py:551-609]()

Returns the normalized disassembly string for `address` via `idc.GetDisasm()`. When `fixup=True` and `arch == KS_ARCH_X86`, it rebuilds the instruction string from operand type/value information using `get_operand_type()`, `print_operand()`, and `get_op_dtype_name()`. This produces output that is more likely to be re-assembleable by Keystone (e.g., adds `dword ptr`, `byte ptr` qualifiers). The fixup path only runs for X86.

### `ida_get_disasm_range(start, end)`

[keypatch.py:538-547]()

Iterates from `start` to `end`, calling `ida_get_disasm()` at each item boundary, and returns a list of normalized assembly strings. Used to capture the original instructions before a patch for comment generation.

### `get_op_dtype_name(ea, op_idx)`

[keypatch.py:506-535]()

Helper used by `ida_get_disasm()`. Maps an IDA operand's `dtype` (`dt_byte`, `dt_word`, `dt_dword`, etc.) to the Keystone-compatible size qualifier string (`"byte"`, `"word"`, `"dword"`, `"qword"`, `"xmmword"`, `"ymmword"`).

---

## IDA Symbol Name Resolution

### `ida_resolve(assembly, address)`

[keypatch.py:428-482]()

Scans the operand portions of an assembly string for identifiers that match IDA-defined names (labels, imports, globals), and substitutes them with their numeric addresses in `0x{value:X}` format. This allows assembly text like `call MessageBoxA` to be sent to Keystone as `call 0x77D5050B`.

**Resolution logic:**

1. Splits the input into `mnem` and `opers` (comma-separated).
2. For each operand, splits on `[` to handle memory addressing separately.
3. Applies the inner `_resolve()` function, which uses `re.findall(r"[\$a-z0-9_:\.]+", ...)` to find candidate tokens.
4. Skips keywords: `byte`, `near`, `short`, `word`, `dword`, `ptr`, `offset`.
5. Handles segment-qualified names (e.g., `es:sym`) by splitting on `:`.
6. Calls `get_name_value(address, sym)` — a module-level wrapper at [keypatch.py:243-262]() that fixes a 32-bit truncation bug in the IDA Win64 SDK by using `get_name_ea()` when the type is `NT_BYTE`.
7. Skips names that resolve to `NT_SEG` or `NT_NONE`.

Name resolution is only attempted for `KS_ARCH_X86`, `KS_ARCH_ARM`, `KS_ARCH_ARM64`, `KS_ARCH_MIPS`, `KS_ARCH_PPC`, and `KS_ARCH_SPARC`. [keypatch.py:459-460]()

---

## Assembly

### `assemble(assembly, address, arch, mode, syntax)`

[keypatch.py:613-782]()

Top-level method that converts an assembly string to encoded bytes. Returns `(encoding, count)` where `encoding` is a list of integers, or `(None, 0)` on failure.

**Diagram: assemble() execution flow**

```mermaid
sequenceDiagram
    participant Caller
    participant assemble
    participant fix_ida_syntax
    participant eval_operand
    participant is_thumb
    participant Ks

    Caller->>assemble: "assembly text", address, arch, mode, syntax
    assemble->>assemble: "check_address(address) == 0 → return (None, 0)"
    assemble->>assemble: "apply defaults for arch, mode, syntax"
    assemble->>is_thumb: "get_sreg(address, 'T')"
    is_thumb-->>assemble: "True/False → override mode to KS_MODE_THUMB"
    assemble->>fix_ida_syntax: "assembly text"
    fix_ida_syntax->>eval_operand: "(if needed for ARM/ARM64/PPC operand arithmetic)"
    eval_operand-->>fix_ida_syntax: "evaluated assembly"
    fix_ida_syntax-->>assemble: "cleaned assembly string"
    assemble->>Ks: "Ks(arch, mode)"
    assemble->>Ks: "ks.asm(fixed_assembly, address)"
    Ks-->>assemble: "(encoding, count) or KsError"
    assemble-->>Caller: "(encoding, count) or (None, 0)"
```

Sources: [keypatch.py:613-782]()

---

### `fix_ida_syntax(assembly)` — Inner Function

[keypatch.py:630-751]()

IDA's disassembler output uses a syntax dialect that Keystone does not always accept. `fix_ida_syntax()` is a nested function inside `assemble()` that normalizes the assembly text before passing it to Keystone.

**Transformations by architecture:**

| Architecture | Condition | Transformation |
|---|---|---|
| All non-X86 | always | `assembly.lower()` |
| X86 | always | `assembly.upper()` |
| All | always | `"0X"` → `" 0x"` |
| X86 | `mnem == "RETN"` | `RETN` → `RET` |
| X86 | `'OFFSET ' in assembly` | removes `OFFSET ` prefix |
| X86 | `mnem in ('CALL', 'JMP')` or `LOOP*` | removes ` NEAR PTR ` |
| X86 | `mnem[0] == 'J'` | removes ` SHORT ` |
| ARM/ARM64/PPC | ARM Thumb | `movt.w` → `movt` |
| ARM | 6-char mnem with condition suffix | Pre-UAL → UAL via `fix_arm_ual()` (e.g., `streqb` → `strbeq`) |
| ARM/ARM64 | `ldr`/`str`/`stp` or `[...]` | Evaluates `#expr` arithmetic before `]` via `eval_operand()` |
| ARM/ARM64 | `+0x0]` in assembly | `+0x0]` → `]` |
| PPC | `stw` | Evaluates arithmetic in memory displacement |
| PPC | all | Strips `r` prefix from register names (`r5` → `5`) |

The `eval_operand()` inner function [keypatch.py:616-626]() uses Python's `eval()` to compute arithmetic expressions in immediate values, which IDA generates for stack-relative accesses like `[SP,#-4+rtld_fini]`.

**Note:** This transformation list is incomplete; not all IDA syntax variants are handled. See [Known Limitations and Roadmap](#6.4).

---

### Thumb Mode Detection

[keypatch.py:753-754]()

Inside `assemble()`, if `arch == KS_ARCH_ARM`, the inner function `is_thumb(address)` calls `get_sreg(address, 'T')`. If the `T` segment register is `1`, the mode is overridden to `KS_MODE_THUMB` before calling Keystone. This auto-detects ARM Thumb context without requiring the user to manually select the mode in the UI.

---

## Patching

### `patch_raw(address, patch_data, size)`

[keypatch.py:788-808]()

`@staticmethod`. Writes `patch_data` (a string of characters) to the IDA database byte-by-byte using `idaapi.patch_byte()`. Reads original bytes using `get_wide_byte()` and skips writing bytes that are already equal to the target. Returns `(bytes_written, original_data_string)`. Stops early if any byte cannot be read or written, returning a count less than `size`.

### `patch(address, patch_data, size)`

[keypatch.py:812-842]()

Wraps `patch_raw()` with two additional behaviors:

1. **Revert on partial failure:** If `patch_raw()` wrote fewer bytes than `size`, it re-calls `patch_raw()` with the saved original data to restore the original state.
2. **IDA re-analysis:** After a successful patch, calls `plan_and_wait()` to trigger IDA's analysis engine. If the patched address is inside a known function (`get_func_attr(address, FUNCATTR_END)` returns a valid end), re-analysis covers the full original function range; otherwise it covers only the patched bytes plus one.

Returns `(patched_len, orig_data)` on success, or `(None, None)` on failure.

### `patch_code(address, assembly, syntax, padding, save_origcode, ...)`

[keypatch.py:850-937]()

The primary high-level patching method, called by the Patcher and Undo tools.

**Normal patch flow (`undo=False`):**

1. Validates `address` with `check_address()`.
2. Reads original bytes via `ida_get_item()`.
3. Assembles new bytes via `assemble()`.
4. Compares new encoding to original — returns early (no-op) if identical.
5. **NOP padding** (X86 only, when `padding=True`): If the new instruction is shorter than the original, pads the tail with `\x90`. If longer, checks whether the instruction extends cleanly to the next item boundary and pads remaining bytes there.
6. Reads original assembly for comment generation via `ida_get_disasm_range()`.
7. Calls `patch()` to write bytes.
8. Optionally sets an IDA comment (`set_comment()`) with the original assembly text.
9. Appends `(address, assembly, orig_data, comment)` to the global `patch_info` list.

**Undo flow (`undo=True`):**

Accepts pre-computed `patch_data` directly (from `patch_info`), skipping assembly. Calls `patch()`, then removes the Keypatch comment by string replacement.

Returns:
- `> 0` — number of bytes patched
- `0` — assembly failed
- `-1` — `patch()` failure
- `-2` — could not read original data
- `-3` — invalid address

### `fill_code(addr_begin, addr_end, assembly, syntax, padding, save_origcode)`

[keypatch.py:942-1003]()

Called by the Fill Range tool. Tries to assemble `assembly`; if that fails, calls `convert_hexstr()` to interpret it as raw hex bytes. The encoded unit is tiled to fill the range `[addr_begin, addr_end)`. For X86 with NOP padding enabled, remaining bytes are padded with `\x90`. Calls `patch()` once with the full filled buffer. Appends to `patch_info`.

---

## Data Flow: From User Input to IDA Database

**Diagram: patch_code() internal data flow**

```mermaid
flowchart TD
    INPUT["assembly text\n+ address\n+ syntax"] --> RESOLVE["ida_resolve()\nSymbol names → hex addresses"]
    RESOLVE --> FIXUP["fix_ida_syntax()\nIDA dialect → Keystone dialect"]
    FIXUP --> KS["Ks(arch, mode).asm()\nKeystone Engine"]
    KS --> ENCODING["encoding: list[int]\ncount: int"]
    ENCODING --> COMPARE{"encoding ==\norig_encoding?"}
    COMPARE -->|"yes"| NOOP["Return orig_len (no-op)"]
    COMPARE -->|"no"| PAD{"padding and\narch == KS_ARCH_X86?"}
    PAD -->|"yes"| PADLOGIC["Extend patch_data\nwith X86_NOP (0x90)"]
    PAD -->|"no"| PATCHCALL["patch(address, patch_data, size)"]
    PADLOGIC --> PATCHCALL
    PATCHCALL --> PATCHRAW["patch_raw():\npatch_byte() loop"]
    PATCHRAW --> REANALYZE["plan_and_wait()\nIDA re-analysis"]
    REANALYZE --> COMMENT{"save_origcode?"}
    COMMENT -->|"yes"| SET_CMT["set_comment(address, ...)"]
    COMMENT -->|"no"| RECORD["patch_info.append(...)"]
    SET_CMT --> RECORD
```

Sources: [keypatch.py:850-937](), [keypatch.py:612-782]()

---

## Form Helper Methods

[keypatch.py:1006-1045]()

A group of utility methods used by UI form classes to translate between human-readable dropdown indices and `(arch, mode)` / `syntax` values. Since `arch_lists` and `syntax_lists` are plain dicts (unordered in Python 2), `dict_to_ordered_list()` sorts them alphabetically by key before indexing.

| Method | Purpose |
|---|---|
| `dict_to_ordered_list(d)` | Returns `(sorted_keys, sorted_values)` from a dict |
| `get_value_by_idx(d, idx)` | Returns value at sorted index `idx` |
| `find_idx_by_value(d, value)` | Returns sorted index for a given value |
| `get_arch_by_idx(idx)` | Returns `(KS_ARCH_*, KS_MODE_*)` tuple for dropdown index |
| `find_arch_idx(arch, mode)` | Returns dropdown index for a given arch/mode pair |
| `get_syntax_by_idx(idx)` | Returns `KS_OPT_SYNTAX_*` for dropdown index |
| `find_syntax_idx(syntax)` | Returns dropdown index for a given syntax constant |

---

## Class-Level Attribute Reference

**Diagram: Keypatch_Asm attributes and code locations**

```mermaid
classDiagram
    class Keypatch_Asm {
        +dict arch_lists
        +dict endian_lists
        +dict syntax_lists
        +int arch
        +int mode
        +int syntax

        +get_hardware_mode() tuple
        +update_hardware_mode()
        +asm_normalize(text) str
        +check_address(address) int
        +ida_resolve(assembly, address) str
        +ida_get_item(address, hex_output) tuple
        +ida_get_disasm(address, fixup) str
        +ida_get_disasm_range(start, end) list
        +get_op_dtype_name(ea, op_idx) str
        +assemble(assembly, address, arch, mode, syntax) tuple
        +patch_raw(address, patch_data, size) tuple
        +patch(address, patch_data, size) tuple
        +patch_code(address, assembly, ...) int
        +fill_code(addr_begin, addr_end, ...) int
        +dict_to_ordered_list(dictionary) tuple
        +get_arch_by_idx(idx) tuple
        +find_arch_idx(arch, mode) int
        +get_syntax_by_idx(idx) object
        +find_syntax_idx(syntax) int
    }
```

Sources: [keypatch.py:266-1046]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [keypatch.py](keypatch.py)
- [screenshots/keypatch_menupopup.png](screenshots/keypatch_menupopup.png)

</details>



## Purpose and Scope

This page documents the three UI layers implemented in `keypatch.py`: the `Keypatch_Form` dialog base class and its subclasses, the `Kp_Menu_Context` action handler subclasses that register with IDA Pro's menu system, and the `Hooks` class that injects entries into the right-click context menu. Together these layers expose all Keypatch tools to the user without Keypatch owning any permanent menu or toolbar widgets at load time.

For information about the assembly and patching logic that the dialogs invoke, see the Assembly Engine page ([3.2](#3.2)). For information about the undo data structure that the Undo menu item reads, see the Undo Mechanism page ([3.4](#3.4)).

---

## Overview of Layers

Keypatch's UI is structured in three distinct layers that stack on top of each other:

**UI Layer Diagram**

```mermaid
graph TD
    A["Hooks\n(idaapi.UI_Hooks)"] -->|"finish_populating_widget_popup\nor finish_populating_tform_popup"| B["Kp_Menu_Context subclasses\n(idaapi.action_handler_t)"]
    B -->|"activate() calls plugin methods"| C["Keypatch_Plugin_t methods\npatcher / fill_range / search / undo / updater / about"]
    C -->|"instantiates and executes"| D["Keypatch_Form subclasses\n(idaapi.Form)"]
    D -->|"calls"| E["Keypatch_Asm\nassemble / patch_code / fill_code"]
```

Sources: [keypatch.py:1050-1606]()

---

## Layer 1: Dialog Forms

### `Keypatch_Form` Base Class

`Keypatch_Form` ([keypatch.py:1050-1194]()) inherits from `idaapi.Form` and provides shared initialization and live-update infrastructure for the three tool dialogs (`Keypatch_Patcher`, `Keypatch_FillRange`, `Keypatch_Search`).

#### `setup()` — Shared Initialization

The `setup()` method ([keypatch.py:1052-1085]()) is called by every subclass constructor before the `super().__init__()` call. It populates the following instance attributes used by all dialogs:

| Attribute | Purpose |
|---|---|
| `self.kp_asm` | Reference to the `Keypatch_Asm` instance |
| `self.address` | The address the form was opened on |
| `self.arch_keys` / `self.syntax_keys` | Ordered lists for dropdown controls |
| `self.arch_id` / `self.syntax_id` / `self.endian_id` | Selected indices for dropdowns |
| `self.orig_asm` | Disassembly at the address (for display) |
| `self.orig_encoding` / `self.orig_len` | Original bytes and size |
| `self.asm` | Initial assembly text to pre-populate |

#### `_update_encoding()` — Live Assembly

`_update_encoding()` ([keypatch.py:1089-1132]()) is the core live-update method. On every keypress it:

1. Reads the current assembly string from `c_assembly`.
2. Calls `kp_asm.ida_resolve()` to substitute IDA symbol names with numeric addresses.
3. Writes the resolved text to the `c_raw_assembly` (Fixup) control.
4. Calls `kp_asm.assemble()` with the resolved text.
5. Writes the hex encoding to `c_encoding` and byte count to `c_encoding_len`.
6. On assembly failure, sets `c_encoding` to the sentinel string `ENCODING_ERR_OUTPUT` (`"..."`).

#### `update_patchform()` and `update_controls()`

`update_patchform()` ([keypatch.py:1139-1162]()) handles architecture-specific visibility of controls:
- Hides `c_endian` for X86 (endianness is fixed).
- Hides `c_syntax` for non-X86 architectures.
- Hides `c_opt_padding` for non-X86 architectures (NOP padding only works on x86).

`update_controls()` ([keypatch.py:1165-1181]()) marks `c_raw_assembly` and `c_encoding_len` as read-only, then calls `_update_encoding()`.

#### `get_opts()`

`get_opts()` ([keypatch.py:1184-1194]()) reads the `c_opt_chk` checkbox group and returns a dict keyed by child control names (`c_opt_padding`, `c_opt_comment`). The plugin uses this to update `self.opts` after each dialog execution, which persists settings between uses.

Sources: [keypatch.py:1050-1194]()

---

### Form Subclasses

**Form Class Hierarchy**

```mermaid
classDiagram
    class idaapi_Form {
        <<idaapi>>
    }
    class Keypatch_Form {
        +setup(kp_asm, address, assembly)
        +_update_encoding(arch, mode)
        +OnFormChange(fid)
        +update_patchform(fid)
        +update_controls(arch, mode)
        +get_opts(name)
    }
    class Keypatch_Patcher {
        +__init__(kp_asm, address, assembly, opts)
        +OnFormChange(fid)
    }
    class Keypatch_FillRange {
        +addr_end
        +__init__(kp_asm, addr_begin, addr_end, assembly, opts)
        +OnFormChange(fid)
    }
    class Keypatch_Search {
        +__init__(kp_asm, address, assembly)
        +find_binary(ea)
        +OnFormChange(fid)
    }
    class About_Form {
        +__init__(version)
        +OnFormChange(fid)
    }
    class Update_Form {
        +__init__(version, message)
        +OnFormChange(fid)
    }
    idaapi_Form <|-- Keypatch_Form
    Keypatch_Form <|-- Keypatch_Patcher
    Keypatch_Form <|-- Keypatch_FillRange
    Keypatch_Form <|-- Keypatch_Search
    idaapi_Form <|-- About_Form
    idaapi_Form <|-- Update_Form
```

Sources: [keypatch.py:1050-1512]()

---

#### `Keypatch_Patcher`

Defined at [keypatch.py:1253-1306](). Dialog title: `KEYPATCH:: Patcher`. Confirm button label: `Patch`.

Controls declared in the form template:

| Control Name | Type | Description |
|---|---|---|
| `c_endian` | DropdownList | Endian selector (hidden for X86) |
| `c_syntax` | DropdownList | Intel / Nasm / AT&T (hidden for non-X86) |
| `c_addr` | NumericInput (ADDR) | Target address (read-only after open) |
| `c_orig_assembly` | StringInput | Original disassembly at address (read-only) |
| `c_orig_encoding` | StringInput | Original hex encoding (read-only) |
| `c_orig_len` | NumericInput | Original instruction byte count (read-only) |
| `c_assembly` | StringInput | New assembly text (editable, focused) |
| `c_raw_assembly` | StringInput | Fixup / resolved assembly (read-only) |
| `c_encoding` | StringInput | Live hex encoding (selectable, copy-able) |
| `c_encoding_len` | NumericInput | Byte count of new encoding (read-only) |
| `c_opt_chk` | ChkGroupControl | Container for `c_opt_padding` + `c_opt_comment` |

`OnFormChange()` ([keypatch.py:1300-1306]()) locks `c_orig_assembly`, `c_orig_encoding`, and `c_orig_len`, then delegates to `update_patchform()`.

Sources: [keypatch.py:1253-1306]()

---

#### `Keypatch_FillRange`

Defined at [keypatch.py:1198-1249](). Dialog title: `KEYPATCH:: Fill Range`. Confirm button label: `Patch`.

Differs from `Keypatch_Patcher` in:
- Replaces the "Original" row with `c_addr_end` (end address) and `c_size` (byte count of range).
- Both `c_addr_end` and `c_size` are locked read-only in `OnFormChange()` ([keypatch.py:1244-1249]()) since the range is selected before opening the dialog.

Sources: [keypatch.py:1198-1249]()

---

#### `Keypatch_Search`

Defined at [keypatch.py:1345-1454](). Dialog title: `KEYPATCH:: Search`. Confirm button label: `Search`.

Key differences from the patch forms:
- Exposes a `c_arch` dropdown, allowing the user to select any architecture from `arch_lists` — the only dialog that does this.
- Does not include the `c_opt_chk` checkbox group (no patch options needed).
- `OnFormChange()` ([keypatch.py:1396-1454]()) handles the special `fid == -2` case (the Search button was clicked) by scanning the binary with `find_binary()` and displaying a `SearchResultChooser`.
- Per-architecture logic adjusts visibility of `c_syntax` and `c_endian` depending on which arch is selected.

`find_binary()` ([keypatch.py:1389-1392]()) is an IDA 6/7 compatibility wrapper around `ida_search.find_binary` (IDA ≥ 700) or `idc.FindBinary` (IDA < 700).

#### `SearchResultChooser`

Defined at [keypatch.py:1310-1341](). Inherits from `Choose` (which maps to `idaapi.Choose` on IDA ≥ 700, or `idaapi.Choose2` on IDA < 700). Presents search results as a single-column list of addresses. `OnSelectLine()` ([keypatch.py:1327-1329]()) calls `jumpto()` to navigate to the selected address.

Sources: [keypatch.py:1310-1454]()

---

#### `About_Form` and `Update_Form`

Both inherit directly from `idaapi.Form` (not `Keypatch_Form`) since they display static content with no assembly controls.

- `About_Form` ([keypatch.py:1458-1485]()): Shows plugin and Keystone version. The `OnFormChange()` handler for `fid == -2` (the "Open Keypatch Website" button) opens `KP_HOMEPAGE` in a browser via `webbrowser.open()`.
- `Update_Form` ([keypatch.py:1489-1512]()): Shows a version comparison message. Same button behavior as `About_Form`.

Sources: [keypatch.py:1458-1512]()

---

## Layer 2: Menu Action Handlers (`Kp_Menu_Context`)

### Base Class

`Kp_Menu_Context` ([keypatch.py:1517-1566]()) inherits from `idaapi.action_handler_t`. It provides:

- `register(plugin, label)` — class method that stores the plugin reference and label on the class itself, then calls `idaapi.register_action()` with an `idaapi.action_desc_t`. The action name used as the unique ID is the Python class name (`self.__name__`).
- `unregister()` — calls `idaapi.unregister_action()`.
- `update(ctx)` — controls when the action is enabled. It checks `ctx.widget_type` (IDA ≥ 900) or `ctx.form_type` (IDA < 900) against `idaapi.BWN_DISASM`. Returns `AST_ENABLE_FOR_FORM` when in a disassembly view, `AST_DISABLE_FOR_FORM` otherwise. An exception handler returns `AST_ENABLE_ALWAYS` to keep the action available in the main Edit menu ([keypatch.py:1551-1566]()).

### Subclasses

Each subclass overrides only `activate()`:

| Class | `activate()` calls | Registered label |
|---|---|---|
| `Kp_MC_Patcher` | `self.plugin.patcher()` | `"Patcher    (Ctrl-Alt-K)"` |
| `Kp_MC_Fill_Range` | `self.plugin.fill_range()` | `"Fill Range"` |
| `Kp_MC_Undo` | `self.plugin.undo()` | `"Undo last patching"` |
| `Kp_MC_Search` | `self.plugin.search()` | `"Search"` |
| `Kp_MC_Updater` | `self.plugin.updater()` | `"Check for update"` |
| `Kp_MC_About` | `self.plugin.about()` | `"About"` |

Sources: [keypatch.py:1517-1605]()

**Action Handler Dispatch Diagram**

```mermaid
flowchart LR
    subgraph "Kp_Menu_Context subclasses"
        P["Kp_MC_Patcher\nactivate()"]
        FR["Kp_MC_Fill_Range\nactivate()"]
        U["Kp_MC_Undo\nactivate()"]
        S["Kp_MC_Search\nactivate()"]
        UP["Kp_MC_Updater\nactivate()"]
        AB["Kp_MC_About\nactivate()"]
    end
    subgraph "Keypatch_Plugin_t"
        PM["patcher()"]
        FM["fill_range()"]
        UM["undo()"]
        SM["search()"]
        UPM["updater()"]
        ABM["about()"]
    end
    P --> PM
    FR --> FM
    U --> UM
    S --> SM
    UP --> UPM
    AB --> ABM
```

Sources: [keypatch.py:1569-1605](), [keypatch.py:1773-1931]()

---

## Layer 3: Right-Click Context Menu Injection (`Hooks`)

`Hooks` ([keypatch.py:1608-1645]()) inherits from `idaapi.UI_Hooks`. An instance is created in `Keypatch_Plugin_t.init()` and activated via `self.hooks.hook()`. It is deactivated in `term()` via `self.hooks.unhook()`.

The class body uses a conditional at the class level to define the appropriate method for the installed IDA version:

- **IDA ≥ 700**: defines `finish_populating_widget_popup(self, form, popup)` and checks `idaapi.get_widget_type(form) == idaapi.BWN_DISASM`.
- **IDA < 700**: defines `finish_populating_tform_popup(self, form, popup)` and checks `idaapi.get_tform_type(form) == idaapi.BWN_DISASM`.

When triggered in a disassembly view, both methods call `idaapi.attach_action_to_popup()` for each action, using the `'Keypatch/'` group prefix, which causes IDA to place all items under a single "Keypatch" submenu in the right-click popup. Separator entries (`"-"`) are added between logical groups.

The order of attachment defines the visual order in the context menu:

```
Keypatch/
  ├── Patcher    (Ctrl-Alt-K)
  ├── Fill Range
  ├── Undo last patching
  ├── ─────────────────
  ├── Search
  ├── ─────────────────
  ├── Check for update
  └── About
```

Sources: [keypatch.py:1608-1645]()

---

## Menu Registration in `init()`

During `Keypatch_Plugin_t.init()` ([keypatch.py:1684-1751]()), after all action handlers are registered, Keypatch attaches them to the Edit menu. The mechanism differs by IDA version:

| IDA Version | Method | Menu Path |
|---|---|---|
| ≥ 700 | `idaapi.attach_action_to_menu()` | `Edit/Keypatch/<action>` |
| ≥ 680, < 700 | `idaapi.add_menu_item()` | `Edit/Keypatch/<action>` |
| < 680 | `idaapi.add_menu_item()` | `Edit/Patch program/<action>` |

The IDA < 680 fallback path is needed because that SDK version did not support creating new top-level submenus under Edit.

The `kp_initialized` module-level flag ([keypatch.py:1649]()) ensures that menu items and configuration are registered only once, even if `init()` is called multiple times.

Sources: [keypatch.py:1684-1751]()

---

## Full UI Component Map

The diagram below maps each user-visible action to the exact class chain that handles it.

```mermaid
flowchart TD
    subgraph "Invocation"
        HK["Ctrl-Alt-K hotkey\nwanted_hotkey in Keypatch_Plugin_t"]
        EM["Edit menu\nattach_action_to_menu"]
        RC["Right-click popup\nHooks.finish_populating_widget_popup"]
    end

    subgraph "Action Handlers"
        MC_P["Kp_MC_Patcher"]
        MC_FR["Kp_MC_Fill_Range"]
        MC_U["Kp_MC_Undo"]
        MC_S["Kp_MC_Search"]
        MC_UP["Kp_MC_Updater"]
        MC_AB["Kp_MC_About"]
    end

    subgraph "Plugin Methods"
        M_P["patcher()"]
        M_FR["fill_range()"]
        M_U["undo()"]
        M_S["search()"]
        M_UP["updater()"]
        M_AB["about()"]
    end

    subgraph "Dialog Forms"
        F_P["Keypatch_Patcher\n(idaapi.Form)"]
        F_FR["Keypatch_FillRange\n(idaapi.Form)"]
        F_S["Keypatch_Search\n+ SearchResultChooser"]
        F_UP["Update_Form\n(idaapi.Form)"]
        F_AB["About_Form\n(idaapi.Form)"]
    end

    HK -->|"run() -> patcher()"| M_P
    EM --> MC_P & MC_FR & MC_U & MC_S & MC_UP & MC_AB
    RC --> MC_P & MC_FR & MC_U & MC_S & MC_UP & MC_AB

    MC_P --> M_P
    MC_FR --> M_FR
    MC_U --> M_U
    MC_S --> M_S
    MC_UP --> M_UP
    MC_AB --> M_AB

    M_P --> F_P
    M_FR --> F_FR
    M_S --> F_S
    M_UP --> F_UP
    M_AB --> F_AB
```

Sources: [keypatch.py:1517-1931]()

---

# Page: Undo Mechanism

# Undo Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [TUTORIAL.md](TUTORIAL.md)
- [keypatch.py](keypatch.py)

</details>



This page documents the internal implementation of Keypatch's undo mechanism: the `patch_info` global list, how it is populated by the two patching operations, and how it is consumed by the undo operation. For the user-facing documentation on how to invoke undo from the menu, see [Undo Last Patching](#4.4).

---

## Overview

Every successful patch applied by either the Patcher or Fill Range tool appends a record to a module-level Python list called `patch_info`. The undo operation reads the most recent record from this list and uses the stored original bytes to reverse the modification in the IDA database. Comment modifications made during patching are also reversed.

---

## The `patch_info` Data Structure

`patch_info` is declared as a plain Python list at module scope in `keypatch.py`.

[keypatch.py:127-127]()

Each element is a 4-tuple appended after a successful patch:

| Index | Field | Type | Description |
|-------|-------|------|-------------|
| 0 | `address` | `int` | Start address of the patched region |
| 1 | `assembly` | `str` | Assembly text of the *new* (patched-in) code |
| 2 | `orig_bytes` | `str` | Original raw bytes *before* the patch (as a Python byte string) |
| 3 | `patch_comment` | `str` or `None` | The IDA comment string that was appended during patching, or `None` if "save original" was disabled |

The tuple is produced in two places:

- **Patcher path** (`patch_code` method): [keypatch.py:927-927]()
- **Fill Range path** (`fill_code` method): [keypatch.py:1001-1001]()

---

## Recording Patches

**`patch_info` write — tuple construction diagram:**

```mermaid
flowchart TD
    PC["patch_code()"]
    FC["fill_code()"]
    PR["patch_raw()"]
    PINFO["patch_info.append()"]
    TUPLE["(address, assembly,\np_orig_data, new_patch_comment)"]

    PC -->|"undo=False path"| PR
    FC --> PR
    PR -->|"returns p_orig_data\n(original bytes)"| PC
    PR -->|"returns p_orig_data\n(original bytes)"| FC
    PC --> TUPLE
    FC --> TUPLE
    TUPLE --> PINFO
```

Sources: [keypatch.py:850-937](), [keypatch.py:942-1003]()

### `patch_code` (Patcher tool)

[keypatch.py:850-937]()

When `undo=False` (the normal patching path):

1. Reads the original bytes via `ida_get_item()`.
2. Assembles the new instruction using Keystone.
3. Writes the new bytes via `patch()` / `patch_raw()`, which returns `p_orig_data` — the actual bytes that were overwritten.
4. If `save_origcode` is `True`, appends a comment to the IDA database and stores the comment string as `new_patch_comment`.
5. Appends `(address, assembly, p_orig_data, new_patch_comment)` to `patch_info`.

### `fill_code` (Fill Range tool)

[keypatch.py:942-1003]()

1. Assembles the fill instruction and constructs the full `patch_data` for the range.
2. Calls `patch()` which returns `p_orig_data`.
3. If `save_origcode` is `True`, writes a range-fill comment to IDA.
4. Appends `(addr_begin, '\n  '.join(assembly_new), p_orig_data, new_patch_comment)` to `patch_info`.

Note that `assembly_new` is the list of assembled instruction strings repeated to fill the range, joined with a newline separator — it captures the full multi-instruction fill for display purposes.

---

## The Undo Operation

The undo operation is triggered via `Kp_MC_Undo.activate()` → `plugin.undo()`.

[keypatch.py:1581-1584]()

**Undo execution flow:**

```mermaid
sequenceDiagram
    actor "User"
    participant "Kp_MC_Undo" as KMU
    participant "Keypatch_Plugin_t.undo()" as UNDO
    participant "patch_info[]" as PI
    participant "Keypatch_Asm.patch_code()" as PC
    participant "IDA Database" as IDA

    "User"->>"KMU": "Triggers Undo Last Patching"
    "KMU"->>"UNDO": "activate() → self.plugin.undo()"
    "UNDO"->>"PI": "pop last entry"
    "PI"-->>"UNDO": "(address, assembly, orig_bytes, patch_comment)"
    "UNDO"->>"PC": "patch_code(address, ..., patch_data=orig_bytes, patch_comment=..., undo=True)"
    "PC"->>"IDA": "patch_raw(address, orig_bytes, len)"
    "IDA"-->>"PC": "bytes restored"
    "PC"->>"IDA": "set_comment: remove patch_comment substring"
    "PC"-->>"UNDO": "return plen"
```

Sources: [keypatch.py:850-937](), [keypatch.py:1581-1584]()

### `patch_code` in undo mode

When called with `undo=True`:

[keypatch.py:899-935]()

1. **Skips assembly**: The Keystone assembler is not invoked. `patch_data` is taken directly from the stored `orig_bytes`.
2. **Writes original bytes**: Calls `patch()` → `patch_raw()` to write `orig_bytes` back to `address`.
3. **Cleans up the comment**: If `patch_comment` is not `None`, removes it from the current IDA comment at that address by calling `orig_comment.replace(patch_comment, '')` and writing back with `set_comment()`.
4. **Does not append to `patch_info`**: The undo path has no append call, so undoing a patch does not push a new entry onto the list.

The key branch that separates the two paths:

[keypatch.py:863-901]()

```
if not undo:
    # normal patch: assemble + compute padding + read orig_encoding
else:
    # undo: use provided patch_data directly
```

---

## Data Flow: Code Entity Map

```mermaid
flowchart LR
    subgraph "Module Globals"
        PI["patch_info\n(list of 4-tuples)"]
    end

    subgraph "Keypatch_Asm methods"
        PC["patch_code()\nundo=False → appends\nundo=True → consumes"]
        FC["fill_code()\nappends to patch_info"]
        PR["patch_raw()\nreturns orig bytes"]
        PT["patch()\nwraps patch_raw"]
    end

    subgraph "Plugin methods"
        UNDO["Keypatch_Plugin_t.undo()\npops from patch_info"]
        PATCHER["Keypatch_Plugin_t.patcher()\ncalls patch_code"]
        FILLR["Keypatch_Plugin_t.fill_range()\ncalls fill_code"]
    end

    subgraph "Menu Handlers"
        KMU["Kp_MC_Undo.activate()"]
        KMP["Kp_MC_Patcher.activate()"]
        KMFR["Kp_MC_Fill_Range.activate()"]
    end

    KMU --> UNDO
    KMP --> PATCHER
    KMFR --> FILLR

    PATCHER --> PC
    FILLR --> FC
    UNDO -->|"pop()"| PI
    UNDO -->|"patch_code(undo=True)"| PC

    FC --> PT
    PC --> PT
    PT --> PR
    PR -->|"p_orig_data"| PC
    PR -->|"p_orig_data"| FC
    PC -->|"append tuple"| PI
    FC -->|"append tuple"| PI
```

Sources: [keypatch.py:127-127](), [keypatch.py:850-937](), [keypatch.py:942-1003](), [keypatch.py:1569-1603]()

---

## Limitations

### Single-level undo

The `undo()` method pops only the **last** entry from `patch_info`. The menu item is named "Undo last patching", and there is no loop or repeated invocation that would walk back through prior entries. Invoking undo a second time immediately after the first will attempt to undo the second-to-last patch (if one exists), not re-apply the just-undone patch. There is no "redo" concept.

### No persistence across sessions

`patch_info` is an in-memory list with no serialization. It is not written to `keypatch.cfg` or the IDA database. Closing and reopening IDA clears the undo history entirely.

### Comment restoration is substring-based

Comment cleanup uses a simple `str.replace(patch_comment, '')` call [keypatch.py:931-932](). If the same comment was appended multiple times (e.g., patching the same address twice without saving), only the first occurrence is removed.

### NOP padding bytes included in original capture

When NOP padding is enabled and multiple bytes are overwritten, `p_orig_data` captures all the original bytes across the padded span — not just the original instruction. Undo correctly restores all of them because the `patch_len` used for `patch_raw` is derived from the length of `patch_data`, which equals the full padded region.

[keypatch.py:880-901]()

---

## Relationship to the Modification Lifecycle

As described in the high-level architecture, patches are staged in the IDA database first. The undo mechanism operates entirely within this staging layer — it can only revert changes that have not yet been applied to the binary on disk. Once "Apply patches to input file" has been used, undo has no effect on the file itself. See [Architecture](#3) for the broader modification lifecycle.

---

# Page: IDA Version Compatibility

# IDA Version Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.TXT](CREDITS.TXT)
- [ChangeLog](ChangeLog)
- [keypatch.py](keypatch.py)

</details>



This page documents the compatibility shim layer embedded in `keypatch.py` that abstracts differences between IDA Pro SDK versions 6.x, 7.x, and 9.0+. It covers both import-time aliasing and runtime wrapper functions, as well as Python 2/3 compatibility helpers.

For documentation of the plugin's broader architecture and how these shims are consumed, see the Assembly Engine page ([3.2](#3.2)) and the User Interface System page ([3.3](#3.3)).

---

## Overview

IDA Pro made significant, breaking API changes between SDK versions 6 and 7, and introduced further changes in version 9.0. Keypatch centralizes all version-dependent code into two dedicated blocks:

- An **import-time block** at [keypatch.py:59-107]() that conditionally imports symbols under unified names.
- A set of **runtime wrapper functions** at [keypatch.py:147-174]() that branch on `idaapi.IDA_SDK_VERSION` at call time.
- A small number of **inline branches** scattered within class methods for SDK v9.0+ differences.

The `six` library handles Python 2/3 string type differences throughout the file.

---

## IDA SDK Version Dispatch

The primary version sentinel used everywhere is `idaapi.IDA_SDK_VERSION`. All compatibility decisions in the file compare against `700` (IDA 7.0) or `900` (IDA 9.0).

**Compatibility Layer Structure**

```mermaid
flowchart TD
    A["idaapi.IDA_SDK_VERSION"] --> B{">= 900?"}
    B -- "Yes" --> C["Use ida_ida.idainfo_* functions\n(get_hardware_mode)"]
    B -- "No" --> D{">= 700?"}
    D -- "Yes" --> E["Import IDA 7.x symbols directly\nUse widget_type in Kp_Menu_Context"]
    D -- "No" --> F["Import IDA 6.x aliases\nUse form_type in Kp_Menu_Context\nUse tform popup hook"]
```

Sources: [keypatch.py:60-107](), [keypatch.py:148-173](), [keypatch.py:1552-1566](), [keypatch.py:314-335]()

---

## Import-Time Shim Block

The block at [keypatch.py:59-107]() runs once at plugin load. When `idaapi.IDA_SDK_VERSION >= 700`, it imports the canonical IDA 7.x function names directly from `idc` and `idaapi`. For older IDA 6.x installations, it re-imports those same functions under their old names, bound to the new names that the rest of the file uses.

**Import-Time Alias Mapping**

| Unified name used in `keypatch.py` | IDA 7.x source | IDA 6.x alias |
|---|---|---|
| `get_operand_type` | `idc.get_operand_type` | `idc.GetOpType` |
| `print_operand` | `idc.print_operand` | `idc.GetOpnd` |
| `get_item_end` | `idc.get_item_end` | `idc.ItemEnd` |
| `get_item_head` | `idc.get_item_head` | `idc.ItemHead` |
| `get_item_size` | `idc.get_item_size` | `idc.ItemSize` |
| `get_sreg` | `idc.get_sreg` | `idc.GetReg` |
| `has_value` | `idc.has_value` | `idc.hasValue` |
| `get_full_flags` | `idc.get_full_flags` | `idc.GetFlags` |
| `get_wide_byte` | `idc.get_wide_byte` | `idc.Byte` |
| `get_func_attr` | `idc.get_func_attr` | `idc.GetFunctionAttr` |
| `jumpto` | `idaapi.jumpto` | `idc.Jump` |
| `warning` | `idc.warning` | `idc.Warning` |
| `get_screen_ea` | `idc.get_screen_ea` | `idc.ScreenEA` |
| `get_bytes` | `idaapi.get_bytes` | `idaapi.get_many_bytes` |
| `plan_and_wait` | `idaapi.plan_and_wait` | `idaapi.analyze_area` |
| `is_mapped` | `idaapi.is_mapped` | `idaapi.isEnabled` |
| `set_func_end` | `idc.set_func_end` (IDA7) | `idaapi.func_setend` (IDA6) |
| `Choose` | `idaapi.Choose` | `idaapi.Choose2` |

Additionally, `ida_search` is only imported on IDA 7+, since its equivalent in IDA 6 was `idc.FindBinary`.

Sources: [keypatch.py:59-107]()

---

## Runtime Wrapper Functions

Beyond the import block, four standalone functions encapsulate per-call version checks. These are called throughout `Keypatch_Asm` and the tool dialogs.

**Runtime Wrapper Call Graph**

```mermaid
flowchart LR
    KpAsm["Keypatch_Asm\n(patch_code, fill_code)"]
    KpForm["Keypatch_Form subclasses"]

    get_dtype["get_dtype(ea, op_idx)"]
    set_comment["set_comment(ea, comment)"]
    get_comment["get_comment(ea)"]
    read_range_selection["read_range_selection()"]

    KpAsm --> get_dtype
    KpAsm --> set_comment
    KpAsm --> get_comment
    KpForm --> read_range_selection

    get_dtype --> B1{"IDA_SDK_VERSION >= 700"}
    B1 -- "Yes" --> D1["idaapi.decode_insn\nidaapi.get_dtype_size"]
    B1 -- "No" --> D2["idaapi.cmd.Operands\nidaapi.get_dtyp_size"]

    set_comment --> B2{"IDA_SDK_VERSION >= 700"}
    B2 -- "Yes" --> S1["idc.set_cmt(ea, comment, 0)"]
    B2 -- "No" --> S2["idc.MakeComm(ea, comment)"]

    get_comment --> B3{"IDA_SDK_VERSION >= 700"}
    B3 -- "Yes" --> G1["idc.get_cmt(ea, 0)"]
    B3 -- "No" --> G2["idc.Comment(ea)"]

    read_range_selection --> B4{"IDA_SDK_VERSION >= 700"}
    B4 -- "Yes" --> R1["idaapi.read_range_selection(None)"]
    B4 -- "No" --> R2["idaapi.read_selection()"]
```

Sources: [keypatch.py:147-174]()

### `get_dtype`

[keypatch.py:148-157]() — Reads the operand data type at a given address and operand index. In IDA 7+, it decodes the instruction into an `insn_t` struct and calls `idaapi.get_dtype_size`. In IDA 6, it reads directly from the global `idaapi.cmd.Operands` array and calls `idaapi.get_dtyp_size`.

### `set_comment`

[keypatch.py:159-163]() — Writes a regular (non-repeatable) comment to an address. Maps `idc.set_cmt` (IDA 7+) to `idc.MakeComm` (IDA 6).

### `get_comment`

[keypatch.py:165-168]() — Reads a regular comment from an address. Maps `idc.get_cmt` (IDA 7+) to `idc.Comment` (IDA 6).

### `read_range_selection`

[keypatch.py:170-173]() — Retrieves the currently selected address range in the disassembly view. The IDA 7+ API requires passing `None` as a widget handle; the IDA 6 API `read_selection` takes no argument. Called by the plugin when determining whether to open Patcher or Fill Range.

---

## Inline Version Branches in Classes

Some version-specific code lives directly inside class methods rather than in dedicated wrapper functions.

### `Keypatch_Asm.get_hardware_mode` — IDA 9.0 Branch

[keypatch.py:314-335]() — IDA 9.0 removed `idaapi.get_inf_structure()` and replaced it with standalone `ida_ida.*` functions. The method branches at `idaapi.IDA_SDK_VERSION >= 900`:

| Property | IDA 9.0+ | IDA 6/7/8 |
|---|---|---|
| 64-bit flag | `ida_ida.idainfo_is_64bit()` | `info.is_64bit()` |
| 32-bit flag | `ida_ida.idainfo_is_32bit()` | `info.is_32bit()` |
| CPU name | `ida_ida.inf_get_procname()` | `info.procname` or `info.procName` |
| Big-endian flag | `ida_ida.inf_is_be()` | `idaapi.cvar.inf.is_be()` or `idaapi.cvar.inf.mf` |

Note the nested `try/except` within the IDA 6/7/8 branch to handle the IDA 7 beta 3 rename of `inf.mf` to `is_be()`.

### `Kp_Menu_Context.update` — IDA 9.0 Branch

[keypatch.py:1552-1566]() — IDA 9.0 deprecated `ctx.form_type` in favor of `ctx.widget_type`. The `update` classmethod branches on `idaapi.IDA_SDK_VERSION >= 900` to check the correct attribute when determining whether to enable the action for the current view.

### `Hooks` — IDA 7 Right-Click Hook Method

[keypatch.py:1609-1645]() — The `Hooks` class (subclassing `idaapi.UI_Hooks`) defines different callback methods at class-body level using a conditional `if idaapi.IDA_SDK_VERSION >= 700`. IDA 7+ uses `finish_populating_widget_popup`, while IDA 6 uses `finish_populating_tform_popup`. Similarly, the widget-type check uses `idaapi.get_widget_type` (IDA 7+) versus `idaapi.get_tform_type` (IDA 6).

### `Keypatch_Search.find_binary`

[keypatch.py:1389-1393]() — The Search tool's binary scan uses `ida_search.find_binary` (IDA 7+) versus `idc.FindBinary` (IDA 6). In the IDA 7+ path, `idaapi.cvar.inf.max_ea` is passed as the search upper bound.

---

## `get_name_value` Truncation Workaround

[keypatch.py:243-262]() — This standalone function wraps `idaapi.get_name_value` to fix a 32-bit address truncation bug present in IDA 6.x on Windows (and IDA 6.x on macOS when analyzing 64-bit binaries). When the returned type is `idaapi.NT_BYTE` (a regular named byte), the value is re-fetched via `idaapi.get_name_ea`, which correctly returns a 64-bit address. This is used by `Keypatch_Asm.ida_resolve` when substituting symbol names with their numeric values in assembly text.

---

## Python 2/3 Compatibility

The `six` module provides the version flag (`six.PY2`, `six.PY3`) and type utilities used in two helper functions.

**Python 2/3 helper functions**

| Function | Purpose | IDA usage context |
|---|---|---|
| `to_string(s)` [keypatch.py:131-138]() | Decodes `bytes` → `str` on Py3; encodes `unicode` → UTF-8 `str` on Py2 | Called before passing strings to IDA APIs that expect `str` |
| `to_hexstr(buf, sep)` [keypatch.py:140-144]() | Converts a byte buffer to an uppercase hex string; handles `bytes` on Py3 and a character list on Py2 | Used in patch log messages and encoding display |
| `url_download(url)` [keypatch.py:210-240]() | Uses `urllib2` on Python 2; `urllib.request` / `urllib.error` on Python 3 | Used by the Check for Update tool |

The `to_string` and `to_hexstr` functions are called throughout `Keypatch_Asm` methods such as `patch`, `patch_code`, and `fill_code` wherever byte buffers are formatted for output or compared.

Sources: [keypatch.py:129-145](), [keypatch.py:210-240]()

---

## Summary: Version Decision Points

**All version branch locations in `keypatch.py`**

```mermaid
flowchart TD
    subgraph "Import time"
        I1["lines 60-106\nConditional import block"]
    end

    subgraph "get_hardware_mode (static)"
        G1["line 314: IDA_SDK_VERSION >= 900\nida_ida.* vs get_inf_structure()"]
    end

    subgraph "Runtime wrapper functions"
        W1["get_dtype: line 149\nIDA_SDK_VERSION >= 700"]
        W2["set_comment: line 160\nIDA_SDK_VERSION >= 700"]
        W3["get_comment: line 166\nIDA_SDK_VERSION >= 700"]
        W4["read_range_selection: line 171\nIDA_SDK_VERSION >= 700"]
    end

    subgraph "Kp_Menu_Context.update"
        M1["line 1553: IDA_SDK_VERSION >= 900\nwidget_type vs form_type"]
    end

    subgraph "Hooks class body"
        H1["line 1609: IDA_SDK_VERSION >= 700\nfinish_populating_widget_popup\nvs finish_populating_tform_popup"]
    end

    subgraph "Keypatch_Search.find_binary"
        S1["line 1390: IDA_SDK_VERSION >= 700\nida_search.find_binary\nvs idc.FindBinary"]
    end
```

Sources: [keypatch.py:59-107](), [keypatch.py:147-174](), [keypatch.py:314-335](), [keypatch.py:1389-1393](), [keypatch.py:1552-1566](), [keypatch.py:1609-1645]()

---

# Page: Tools Reference

# Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TUTORIAL.md](TUTORIAL.md)
- [keypatch.py](keypatch.py)

</details>



This page describes all user-facing tools exposed by Keypatch and how to invoke them. It serves as an index to the detailed sub-pages for each tool.

This page covers *what* each tool does and *how to reach it*. For the internal mechanisms behind patching (Keystone assembly, byte writing, undo history), see [Architecture](#3). For persistent options like NOP padding defaults, see [Configuration](#5).

---

## Tool Overview

Keypatch exposes six tools. All six are reachable from the **Edit | Keypatch** menu and from the **right-click context menu** (the `Keypatch/` submenu) in any disassembly view. The hotkey `Ctrl-Alt-K` is context-sensitive and opens either Patcher or Fill Range depending on whether a range is selected.

| Tool | `Ctrl-Alt-K` | Edit Menu | Right-click | Modifies Binary? |
|---|---|---|---|---|
| **Patcher** | Yes (no selection) | ✓ | ✓ | Yes (IDA DB) |
| **Fill Range** | Yes (range selected) | ✓ | ✓ | Yes (IDA DB) |
| **Search** | — | ✓ | ✓ | No |
| **Undo Last Patching** | — | ✓ | ✓ | Yes (reverts IDA DB) |
| **Check for Update** | — | ✓ | ✓ | No |
| **About** | — | ✓ | ✓ | No |

> **Note:** All changes made by Patcher and Fill Range are staged in the IDA database only. To write them to the binary file on disk, use **Edit | Patch program | Apply patches to input file** — this step is outside Keypatch's control and is irreversible.

Sources: [keypatch.py:9-17](), [README.md:54-94]()

---

## Ctrl-Alt-K Dispatch Logic

The hotkey `Ctrl-Alt-K` calls the plugin's `run()` method on `Keypatch_Plugin_t`. That method calls `read_range_selection()` to determine whether a range is currently highlighted in the disassembly view. The result determines which tool opens.

**Diagram: Ctrl-Alt-K Dispatch**

```mermaid
flowchart TD
    HK["Ctrl-Alt-K"]
    RRS["read_range_selection()"]
    NoSel{"Selection\nvalid?"}
    P["patcher()\nOpens Keypatch_Patcher form"]
    FR["fill_range()\nOpens Keypatch_FillRange form"]

    HK --> RRS
    RRS --> NoSel
    NoSel -- "No" --> P
    NoSel -- "Yes" --> FR
```

Sources: [keypatch.py:12-14](), [keypatch.py:170-173]()

---

## Tool-to-Code Entity Map

Each tool is implemented as a combination of: a plugin method on `Keypatch_Plugin_t`, a `Kp_Menu_Context` subclass (the IDA action handler), and — for tools with dialogs — an `idaapi.Form` subclass.

**Diagram: Tool Names Mapped to Code Entities**

```mermaid
graph LR
    subgraph "Plugin Methods (Keypatch_Plugin_t)"
        patcher["patcher()"]
        fill_range["fill_range()"]
        search["search()"]
        undo["undo()"]
        updater["updater()"]
        about["about()"]
    end

    subgraph "Menu Context Handlers (Kp_Menu_Context subclasses)"
        MC_P["Kp_MC_Patcher"]
        MC_FR["Kp_MC_Fill_Range"]
        MC_S["Kp_MC_Search"]
        MC_U["Kp_MC_Undo"]
        MC_UP["Kp_MC_Updater"]
        MC_AB["Kp_MC_About"]
    end

    subgraph "Dialog Forms"
        F_P["Keypatch_Patcher\n(Keypatch_Form)"]
        F_FR["Keypatch_FillRange\n(Keypatch_Form)"]
        F_S["Keypatch_Search\n(Keypatch_Form)"]
        F_UP["Update_Form\n(idaapi.Form)"]
        F_AB["About_Form\n(idaapi.Form)"]
    end

    MC_P -- "activate() calls" --> patcher
    MC_FR -- "activate() calls" --> fill_range
    MC_S -- "activate() calls" --> search
    MC_U -- "activate() calls" --> undo
    MC_UP -- "activate() calls" --> updater
    MC_AB -- "activate() calls" --> about

    patcher -- "opens" --> F_P
    fill_range -- "opens" --> F_FR
    search -- "opens" --> F_S
    updater -- "opens" --> F_UP
    about -- "opens" --> F_AB
```

Sources: [keypatch.py:1569-1603](), [keypatch.py:1252-1306](), [keypatch.py:1198-1249](), [keypatch.py:1344-1454](), [keypatch.py:1457-1512]()

---

## Right-Click Context Menu Registration

The `Hooks` class (subclass of `idaapi.UI_Hooks`) injects all six tools into the right-click popup for any disassembly view (`BWN_DISASM`). It uses `idaapi.attach_action_to_popup` with the prefix `'Keypatch/'`, which causes IDA to nest them under a "Keypatch" submenu. The separator (`"-"`) entries create visual grouping between Undo/Search and between Search/Update.

```
Keypatch/
  Patcher
  Fill Range
  Undo last patching
  ──────────────────
  Search
  ──────────────────
  Check for update
  About
```

Sources: [keypatch.py:1608-1645]()

---

## Individual Tool Summaries

### Patcher

Opens the `Keypatch_Patcher` dialog at the current cursor address. Pre-populates the **Assembly** field with the existing disassembly at that address. Encodes the typed instruction live via `Keypatch_Asm.assemble()` on every keystroke. Clicking **Patch** writes the encoded bytes to the IDA database via `patch_code()` and records the operation in `patch_info` for undo.

**See:** [Patcher](#4.1)

---

### Fill Range

Opens the `Keypatch_FillRange` dialog scoped to the selected address range. Accepts either an assembly instruction or a raw hex string in the **Assembly** field (e.g., `90`, `0x90`, `AAh`). The encoded instruction is repeated to fill the entire selected range; NOP padding (X86 only) can optionally fill any remaining bytes to the range boundary.

**See:** [Fill Range](#4.2)

---

### Search

Opens the `Keypatch_Search` dialog. Unlike Patcher and Fill Range, Search allows freely selecting the target **architecture** and **endianness** — independent of the binary currently loaded. The **Assembly** field supports semicolon-separated sequences for ROP gadget searching. Clicking **Search** scans the entire binary for matching byte patterns via `find_binary()` and displays results in a `SearchResultChooser` list. Double-clicking a result navigates to that address. Search is read-only and never modifies the IDA database.

**See:** [Search](#4.3)

---

### Undo Last Patching

Calls `undo()` directly — no dialog. Reads the last entry from the `patch_info` global list and restores the original bytes using `patch_code(..., undo=True)`. Only one level of undo is available; repeated invocations continue stepping backwards through `patch_info`.

**See:** [Undo Last Patching](#4.4)

---

### Check for Update

Opens the `Update_Form` dialog. Fetches the `VERSION_STABLE` file from the Keypatch GitHub repository (`KP_GITHUB_VERSION`) via `url_download()` and compares it against the running `VERSION` constant. Reports whether the installed version is current or outdated. Includes an **Open Keypatch Website** button that opens a browser.

**See:** [Check for Update](#4.5)

---

### About

Opens the `About_Form` dialog showing the installed Keypatch version (`VERSION`) and the installed Keystone Engine version (`keystone.__version__`). Also includes an **Open Keypatch Website** button.

**See:** [Check for Update](#4.5) (About is documented alongside Check for Update)

Sources: [keypatch.py:111](), [keypatch.py:118-119](), [keypatch.py:1457-1512]()

---

# Page: Patcher

# Patcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TUTORIAL.md](TUTORIAL.md)
- [keypatch.py](keypatch.py)
- [screenshots/keypatch_comment.png](screenshots/keypatch_comment.png)
- [screenshots/keypatch_patcher.png](screenshots/keypatch_patcher.png)

</details>



## Purpose and Scope

This page is the complete reference for the **Patcher** tool: how to invoke it, what each dialog field does, the live-update encoding loop, how the NOP padding and comment-saving options work, and the path from dialog input to a committed byte change in the IDA database.

For filling an address range with repeated instructions or raw hex, see [Fill Range](#4.2). For reverting the last patch, see [Undo Last Patching](#4.4). For how `patch_info` is structured internally, see [Undo Mechanism](#3.4). For how `Keypatch_Asm` detects architecture and invokes Keystone, see [Assembly Engine](#3.2).

---

## Invoking the Patcher

The Patcher can be opened three ways. All three are equivalent — they invoke the same dialog.

| Method | How |
|---|---|
| Hotkey | `Ctrl-Alt-K` with **no** range selected in the disassembly view |
| Menu bar | **Edit → Keypatch → Patcher** |
| Right-click | **Keypatch → Patcher** in the context menu |

When a range of code **is** selected, `Ctrl-Alt-K` opens Fill Range instead of Patcher. The routing is handled in `run()` inside `Keypatch_Plugin_t`, which calls `read_range_selection()` to decide which tool to open.

Sources: [keypatch.py:170-173](), [keypatch.py:12-14]()

---

## Dialog Fields

**Title diagram: Patcher dialog fields and their code origins**

```mermaid
graph TD
    subgraph "Patcher Dialog (Keypatch_Form subclass)"
        A["Assembly\n(editable text input)"]
        E["Encode\n(read-only, hex bytes)"]
        F["Fixup\n(read-only, resolved asm)"]
        AO["Address\n(read-only, current ea)"]
        OS["Original Assembly\n(read-only, pre-populated)"]
        OE["Original Encode\n(read-only, hex bytes)"]
        OL["Original Length\n(read-only, byte count)"]
        NP["NOPs padding checkbox"]
        SC["Save original instructions checkbox"]
    end

    A -->|"ida_resolve() + assemble()"| E
    A -->|"ida_resolve()"| F
    AO -->|"get_screen_ea()"| AO
    OS -->|"ida_get_disasm(addr, fixup=True)"| OS
    OE -->|"ida_get_item(addr, hex_output=True)"| OE
    NP -->|"padding arg → patch_code()"| NP
    SC -->|"save_origcode arg → patch_code()"| SC
```

Sources: [keypatch.py:549-609](), [keypatch.py:428-482](), [keypatch.py:484-504](), [keypatch.py:613-782](), [keypatch.py:850-937]()

### Field descriptions

| Field | Editable | Description |
|---|---|---|
| **Address** | No | Current cursor address in IDA, read from `get_screen_ea()` at dialog open time |
| **Original Assembly** | No | Disassembly at address via `ida_get_disasm(addr, fixup=True)`; IDA syntax is normalized for Keystone |
| **Original Encode** | No | Hex bytes of the current instruction via `ida_get_item(addr, hex_output=True)` |
| **Original Length** | No | Byte count of the current instruction, from `get_item_size()` |
| **Assembly** | Yes | New instruction text; supports IDA symbol names; semicolons begin an inline comment and are stripped |
| **Encode** | No | Live-updated hex encoding of the **Assembly** field, or `...` (`ENCODING_ERR_OUTPUT`) on error |
| **Fixup** | No | Live-updated resolved form of **Assembly** after `ida_resolve()` substitutes symbol names with hex addresses |
| **NOPs padding** | Yes (checkbox) | When checked, trailing bytes up to the next instruction boundary are padded with `0x90` (X86 only) |
| **Save original instructions** | Yes (checkbox) | When checked, original instruction text is appended as an IDA comment at the patched address |

Sources: [keypatch.py:114-121](), [keypatch.py:549-609](), [keypatch.py:484-504](), [keypatch.py:400-408]()

---

## Live-Update Encoding

As the analyst types in the **Assembly** field, the dialog re-encodes on every keystroke without waiting for `Enter`. The update path is:

**Title diagram: Live-update encoding path per keystroke**

```mermaid
sequenceDiagram
    actor User
    participant Form as "Keypatch_Form (dialog)"
    participant KA as "Keypatch_Asm.assemble()"
    participant IR as "Keypatch_Asm.ida_resolve()"
    participant KS as "Ks (Keystone instance)"

    User->>Form: "types in Assembly field"
    Form->>IR: "assembly text, address"
    IR-->>Form: "resolved text (symbols → 0xADDR)"
    Form->>KA: "assembly, address, arch, mode, syntax"
    KA->>KS: "ks.asm(fix_ida_syntax(assembly), address)"
    KS-->>KA: "(encoding bytes, count)"
    KA-->>Form: "(encoding, count) or (None, 0)"
    Form-->>User: "Encode field updated (hex) or shows '...'"
    Form-->>User: "Fixup field updated with resolved text"
```

`ida_resolve()` scans for symbol-like tokens using a regex and calls `get_name_value()` to substitute each IDA name with its address in `0xHEX` form. The resolved text populates the **Fixup** field; the encoded bytes populate the **Encode** field.

If encoding fails, `ENCODING_ERR_OUTPUT` (`"..."`) is shown in the **Encode** field and the **Patch** button is disabled.

Sources: [keypatch.py:428-482](), [keypatch.py:613-782](), [keypatch.py:117]()

---

## Assembly Syntax Normalization

Before passing text to Keystone, `assemble()` runs it through the inner function `fix_ida_syntax()`. This translates IDA Pro's output syntax into syntax Keystone accepts. Key transformations include:

| Architecture | Example transformation |
|---|---|
| X86 | `RETN` → `RET` |
| X86 | `OFFSET sym` → `sym` |
| X86 | `JMP NEAR PTR target` → `JMP target` |
| X86 | `JZ SHORT label` → `JZ label` |
| ARM | Pre-UAL conditional suffixes: `streqb` → `strbeq` |
| ARM/ARM64 | Bracket arithmetic in `LDR`/`STR`: `[SP,#-4+var_4]` → evaluated numeric form |
| PPC | Register prefix removal: `r5` → `5` |

The function also normalizes hex literals: `0Bh` stays uppercase; `0X` is converted to `0x`.

Thumb mode is detected automatically via `get_sreg(address, 'T') == 1`, which overrides the mode to `KS_MODE_THUMB` at assembly time.

Sources: [keypatch.py:630-751](), [keypatch.py:753-754]()

---

## Patching Data Flow

When the analyst clicks **Patch**, the following sequence executes:

**Title diagram: patch_code() execution flow**

```mermaid
flowchart TD
    Click["User clicks Patch"] --> CheckAddr["Keypatch_Asm.check_address(address)"]
    CheckAddr -->|"not valid"| ErrAddr["return -3"]
    CheckAddr -->|"valid"| GetOrig["ida_get_item(address)\n→ (orig_encoding, orig_len)"]
    GetOrig -->|"failure"| ErrRead["return -2"]
    GetOrig --> Assemble["assemble(assembly, address)\n→ (encoding, count)"]
    Assemble -->|"None"| ErrAsm["return 0 (invalid asm)"]
    Assemble --> SameCheck{"patch_data == orig_encoding?"}
    SameCheck -->|"yes, no-op"| RetLen["return orig_len"]
    SameCheck -->|"no"| NopCheck{"padding == True\nand arch == KS_ARCH_X86?"}
    NopCheck -->|"yes"| NopPad["pad patch_data with X86_NOP (0x90)\nto orig_len or next boundary"]
    NopCheck -->|"no"| DoPatch
    NopPad --> DoPatch["Keypatch_Asm.patch(address, patch_data, patch_len)"]
    DoPatch -->|"plen is None"| ErrPatch["return -1"]
    DoPatch --> SaveCmt{"save_origcode == True?"}
    SaveCmt -->|"yes"| SetCmt["set_comment(address, new_comment)\nwith original asm lines prepended"]
    SaveCmt -->|"no"| AppendInfo
    SetCmt --> AppendInfo["patch_info.append(\n  address, assembly, p_orig_data,\n  patch_comment\n)"]
    AppendInfo --> Advance["cursor advances to next instruction"]
```

Sources: [keypatch.py:850-937](), [keypatch.py:786-842](), [keypatch.py:127]()

### Core methods involved

| Method | Location | Role |
|---|---|---|
| `patch_code()` | `Keypatch_Asm` | Top-level patching orchestrator; handles all options |
| `assemble()` | `Keypatch_Asm` | Calls Keystone; returns `(encoding, count)` or `(None, 0)` |
| `patch()` | `Keypatch_Asm` | Calls `patch_raw()`, triggers IDA re-analysis via `plan_and_wait()` |
| `patch_raw()` | `Keypatch_Asm` | Writes individual bytes via `idaapi.patch_byte()`; collects original bytes |
| `ida_get_item()` | `Keypatch_Asm` | Reads current instruction bytes and size from IDA database |
| `ida_get_disasm()` | `Keypatch_Asm` | Gets current disassembly text, optionally applying IDA syntax fixup |
| `set_comment()` | module-level shim | Wraps `idc.set_cmt()` (IDA7+) or `idc.MakeComm()` (IDA6) |

Sources: [keypatch.py:850-937](), [keypatch.py:786-842](), [keypatch.py:484-504](), [keypatch.py:549-609](), [keypatch.py:159-163]()

---

## NOP Padding

NOP padding is only supported for `KS_ARCH_X86`. It is controlled by the `padding` boolean passed to `patch_code()`.

Two cases arise:

**Case 1 — New instruction is shorter than the original:**
The remaining bytes between the new instruction's end and `orig_len` are filled with `0x90`. The entire `orig_len`-byte slot is written as a single patch.

**Case 2 — New instruction is longer than the original:**
`get_item_end()` is called on the last byte of the new instruction to find the next instruction boundary. Bytes between the new instruction's end and that boundary are filled with `0x90`.

In both cases, when padding occurs, a note is appended to the IDA comment:

```
Keypatch padded NOP to next instruction boundary: N bytes
```

This note is stored in `nop_comment` and appended to `new_patch_comment` before being passed to `set_comment()`.

Sources: [keypatch.py:881-896](), [keypatch.py:121]()

---

## Save Original Instructions as Comment

When the **Save original instructions** checkbox is enabled (`save_origcode=True`), `patch_code()` builds a comment from the list of original instructions (`orig_asm`) that were overwritten and writes it to the patched address.

The comment format depends on whether a comment already exists at that address:

- **No prior comment:** `"Keypatch modified this from:\n  <asm lines>"`
- **Prior comment exists:** `"\nKeypatch modified this from:\n  <asm lines>"` (prepended newline to append cleanly)

`orig_asm` is produced by `ida_get_disasm_range(address, address + patch_len)`, which iterates from the patch start address and collects all instruction disassembly strings in the affected range. This correctly captures cases where a multi-byte new instruction overlaps multiple short original instructions.

The resulting comment string is also stored as the fourth element in the `patch_info` tuple so that `undo()` can remove it later.

Sources: [keypatch.py:908-918](), [keypatch.py:926-927](), [keypatch.py:537-547]()

---

## Undo Integration

After each successful patch, `patch_code()` appends one entry to the module-level `patch_info` list:

```
patch_info.append((address, assembly, p_orig_data, new_patch_comment))
```

| Index | Value |
|---|---|
| 0 | `address` — patched address |
| 1 | `assembly` — the new assembly text that was applied |
| 2 | `p_orig_data` — original bytes as a string, returned by `patch_raw()` |
| 3 | `new_patch_comment` — the comment string written (or `None`) |

This entry is consumed by `undo()` to restore the original bytes and remove the comment. Only the most recent entry can be reverted. See [Undo Mechanism](#3.4) and [Undo Last Patching](#4.4) for full details.

Sources: [keypatch.py:127](), [keypatch.py:926-927]()

---

## Persistence: IDA Database vs. Binary File on Disk

Clicking **Patch** writes bytes only to the **IDA database** (`.idb` / `.i64`). The binary file on disk is not modified. This is a deliberate two-step model.

**Title diagram: Patch staging and persistence model**

```mermaid
stateDiagram-v2
    [*] --> "Unmodified (IDA DB)"
    "Unmodified (IDA DB)" --> "Staged (IDA DB)": "patch_code() calls idaapi.patch_byte()\nfor each changed byte"
    "Staged (IDA DB)" --> "Staged (IDA DB)": "Additional Patcher calls\n(each appended to patch_info)"
    "Staged (IDA DB)" --> "Unmodified (IDA DB)": "undo() restores p_orig_data\nvia patch_raw()"
    "Staged (IDA DB)" --> "Persisted (Binary file on disk)": "Edit > Patch program >\nApply patches to input file\n⚠ Irreversible"
```

To apply staged patches to the actual binary:

1. In IDA Pro: **Edit → Patch program → Apply patches to input file**
2. Confirm the operation. This overwrites the binary on disk and cannot be undone through Keypatch.

The `idaapi.patch_byte()` call inside `patch_raw()` is the single write point to the IDA database. `plan_and_wait()` is called afterward to trigger IDA's re-analysis of the affected range, which updates the disassembly view immediately.

Sources: [keypatch.py:786-842](), [keypatch.py:832-840]()

---

# Page: Fill Range

# Fill Range

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [TUTORIAL.md](TUTORIAL.md)
- [keypatch.py](keypatch.py)
- [screenshots/keypatch_fillrange.png](screenshots/keypatch_fillrange.png)

</details>



This page covers the Fill Range tool in Keypatch: its invocation, dialog fields, accepted input formats, the byte-filling algorithm, and edge cases. For patching a single instruction at the cursor, see [Patcher](#4.1). For the internal undo mechanism that Fill Range participates in, see [Undo Mechanism](#3.4).

---

## Overview

Fill Range overwrites a contiguous block of addresses in the IDA database with a repeating pattern. The pattern can be specified as either an assembly mnemonic (assembled by Keystone) or a raw hex byte string. The assembled bytes are tiled repeatedly until the selected region is covered.

All writes are staged in the IDA database only. To persist changes to the binary on disk, use **Edit → Patch program → Apply patches to input file** — see [Modification Lifecycle](#6) for context on staging vs persistence.

---

## Invocation

Fill Range opens when a range of code is selected before triggering the Keypatch shortcut. Without a selection, the same trigger opens the [Patcher](#4.1) instead.

| Method | Detail |
|---|---|
| **Hotkey** | Select a range, then `Ctrl-Alt-K` |
| **Menu bar** | Edit → Keypatch → Fill Range |
| **Right-click menu** | Keypatch → Fill Range |

The hotkey dispatch logic is in the `run()` method of `Keypatch_Plugin_t`. It calls `read_range_selection()` to determine whether a range is active and routes accordingly.

**Fill Range dispatch diagram:**

```mermaid
flowchart TD
    HK["Ctrl-Alt-K pressed"]
    RS["read_range_selection()"]
    NoSel["No selection"]
    Sel["Range selected"]
    P["Open Patcher dialog\npatcher()"]
    FR["Open Fill Range dialog\nfill_range()"]

    HK --> RS
    RS --> NoSel --> P
    RS --> Sel --> FR
```

Sources: [keypatch.py:170-173](), [README.md:58-75](), [TUTORIAL.md:22-35]()

---

## Dialog Fields

The Fill Range dialog presents the following controls:

| Field | Description |
|---|---|
| **Assembly** | Assembly mnemonic (e.g. `nop`, `xor eax, eax`) **or** raw hex bytes |
| **Encode** | Live-updated display of the assembled bytes for the current input |
| **NOPs padding** | When checked (X86 only), fills any leftover bytes at the end of the range with `0x90` |
| **Save original instructions in IDA comment** | When checked, writes a comment at `addr_begin` recording the original disassembly |

The **Encode** field updates live as the user types, using the same live-callback mechanism as the Patcher dialog, via `Keypatch_Form`.

Sources: [README.md:71-75](), [TUTORIAL.md:29-34](), [keypatch.py:942-1003]()

---

## Accepted Input Formats

The **Assembly** field accepts two distinct input types, tried in order:

**1. Assembly mnemonic** — passed directly to `Keypatch_Asm.assemble()`, which invokes the Keystone Engine. Any instruction valid for the current architecture and mode is accepted.

**2. Raw hex string** — if assembly fails, the input is passed to `convert_hexstr()`. This function normalizes a wide variety of formats to a flat byte sequence.

Supported hex formats (all equivalent to `0x90 0xAA`):

| Input Style | Example |
|---|---|
| Bare hex | `90 aa` |
| `0x` prefix | `0x90, 0xAA` |
| `\x` prefix | `\x90\xaa` |
| Trailing `h` suffix | `90h AAh` |
| Comma/semicolon delimited | `90; AA` |
| Single nibble | `9` (padded to `09`) |

`convert_hexstr()` strips all delimiters and prefixes, then decodes the resulting even-length hex string into a list of integers. An odd-length string after stripping is treated as invalid.

If both assembly and hex parsing fail, `fill_code()` returns `0` (invalid input) and no patch is applied.

**Input resolution flow diagram:**

```mermaid
flowchart TD
    Input["User input text"]
    TryAsm["assemble(assembly, addr_begin)\nKeystone Engine"]
    AsmOk{"encoding != None?"}
    TryHex["convert_hexstr(assembly)"]
    HexOk{"encoding != None?"}
    Invalid["Return 0\n(invalid input, no patch)"]
    Fill["Build patch_data\nby tiling encoding bytes"]

    Input --> TryAsm
    TryAsm --> AsmOk
    AsmOk -- "Yes" --> Fill
    AsmOk -- "No" --> TryHex
    TryHex --> HexOk
    HexOk -- "Yes" --> Fill
    HexOk -- "No" --> Invalid
```

Sources: [keypatch.py:942-953](), [keypatch.py:177-205]()

---

## Fill Algorithm

The core fill logic is implemented in `Keypatch_Asm.fill_code()`.

**Step-by-step:**

1. **Resolve encoding** — either via `assemble()` or `convert_hexstr()` as described above.
2. **Save originals** — calls `ida_get_disasm_range(addr_begin, addr_end)` to snapshot disassembly before overwriting.
3. **Build patch data** — tiles `encode_chr` (the encoding as a character string) into `patch_data`, appending full copies until adding one more would exceed `size = addr_end - addr_begin`.
4. **NOP padding** (X86 only, optional) — if `padding` is enabled and there are leftover bytes (`size - len(patch_data) > 0`), fills the remainder with `\x90`.
5. **Write** — calls `self.patch(addr_begin, patch_data, len(patch_data))` which writes to the IDA database via `idaapi.patch_byte()` and triggers re-analysis.
6. **Comment** — if `save_origcode` is set, writes a structured comment at `addr_begin` listing the original instructions.
7. **Undo record** — appends `(addr_begin, assembly_new_joined, p_orig_data, new_patch_comment)` to the global `patch_info` list.

**Fill algorithm data flow:**

```mermaid
sequenceDiagram
    actor User
    participant Form as "Fill Range Form"
    participant KpAsm as "Keypatch_Asm.fill_code()"
    participant KS as "Keystone / convert_hexstr()"
    participant IDA as "idaapi.patch_byte()"
    participant PI as "patch_info (global list)"

    User->>Form: "Select range, type assembly/hex, click Patch"
    Form->>KpAsm: "fill_code(addr_begin, addr_end, assembly, ...)"
    KpAsm->>KS: "assemble() or convert_hexstr()"
    KS-->>KpAsm: "encoding (list of ints)"
    KpAsm->>KpAsm: "ida_get_disasm_range(addr_begin, addr_end)"
    KpAsm->>KpAsm: "tile encode_chr into patch_data (size = addr_end - addr_begin)"
    KpAsm->>IDA: "patch(addr_begin, patch_data, len)"
    IDA-->>KpAsm: "(plen, p_orig_data)"
    KpAsm->>IDA: "set_comment(addr_begin, ...) [if save_origcode]"
    KpAsm->>PI: "append((addr_begin, assembly_new, p_orig_data, comment))"
    PI-->>User: "Undo record saved"
```

Sources: [keypatch.py:939-1003]()

---

## Range Boundaries

The filled range is `[addr_begin, addr_end)` — i.e., `addr_begin` is inclusive, `addr_end` is exclusive. The byte count written is `addr_end - addr_begin`.

```
size = addr_end - addr_begin          # keypatch.py line 965
```

The comment written to IDA (when `save_origcode` is enabled) displays the range as `[addr_begin : addr_end - 1]` (both inclusive), which is purely cosmetic:

```
"Keypatch filled range [0x{addr_begin:X}:0x{addr_end - 1:X}] ({addr_end - addr_begin} bytes), replaced: ..."
```

### Off-by-one fix (v2.0.1)

An off-by-one bug in the fill loop was corrected in v2.0.1 (September 15, 2016). Prior to the fix, the tiling loop could write one byte beyond the intended range boundary. The fix ensures the loop condition `len(patch_data) + len(encode_chr) <= size` (using `<=`) prevents any partial tile from being appended beyond the range.

Sources: [keypatch.py:965-973](), [keypatch.py:990-992](), [ChangeLog:16-18]()

---

## NOP Padding Behavior

NOP padding in Fill Range applies only to X86 and only if the checkbox is enabled. It operates differently from the Patcher's NOP padding:

- **Patcher**: pads to align to the next instruction boundary.
- **Fill Range**: pads only the *tail* of the selected region — bytes left over after the last full copy of the encoded pattern.

Example for a 10-byte region and a 3-byte encoding with NOP padding enabled:

```
Bytes 0–2:   encoding copy 1
Bytes 3–5:   encoding copy 2
Bytes 6–8:   encoding copy 3
Byte  9:     0x90 (NOP pad)
```

Without NOP padding, only bytes 0–8 are written (3 full copies); byte 9 is left untouched.

Sources: [keypatch.py:975-979](), [keypatch.py:121]()

---

## Undo Integration

Every successful fill is recorded in the global `patch_info` list for use by **Undo Last Patching**. The record contains:

| Field | Value |
|---|---|
| `address` | `addr_begin` |
| `assembly` | Newline-joined list of repeated assembly strings |
| `orig_bytes` | Original bytes read before patching (`p_orig_data`) |
| `comment` | The comment string appended to IDA, or `None` |

Only the most recent entry in `patch_info` can be undone. For details on undo behavior, see [Undo Last Patching](#4.4) and [Undo Mechanism](#3.4).

Sources: [keypatch.py:1000-1001](), [keypatch.py:127]()

---

## Key Code Entities

| Symbol | Location | Role |
|---|---|---|
| `fill_code()` | [keypatch.py:942-1003]() | Core fill logic in `Keypatch_Asm` |
| `convert_hexstr()` | [keypatch.py:177-205]() | Normalizes raw hex input to byte list |
| `read_range_selection()` | [keypatch.py:170-173]() | IDA 6/7 shim to detect selected range |
| `assemble()` | [keypatch.py:613-782]() | Keystone-based assembly |
| `patch()` | [keypatch.py:812-842]() | Writes bytes to IDA DB, triggers re-analysis |
| `ida_get_disasm_range()` | [keypatch.py:538-547]() | Snapshots original disassembly for undo/comment |
| `patch_info` | [keypatch.py:127]() | Global list storing undo history |
| `X86_NOP` | [keypatch.py:121]() | `"\x90"` — NOP byte constant |

---

# Page: Search

# Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [README.md](README.md)
- [TUTORIAL.md](TUTORIAL.md)
- [keypatch.py](keypatch.py)
- [screenshots/keypatch_search.png](screenshots/keypatch_search.png)
- [screenshots/keypatch_search_result.png](screenshots/keypatch_search_result.png)

</details>



This page documents the **Search** tool in Keypatch: what it does, how to invoke it, how assembly input is assembled and matched against binary content, and how results are presented. Search is a **read-only** operation — it never modifies the IDA database or the binary on disk.

For tools that do modify bytes, see the [Patcher](#4.1) and [Fill Range](#4.2) pages. For the undo mechanism, see [Undo Last Patching](#4.4).

---

## Purpose

Search lets you locate byte patterns in a loaded binary by typing assembly instructions rather than raw hex. Its primary use cases are:

- Finding a specific instruction sequence anywhere in the binary.
- Searching for **ROP gadgets** by entering multiple instructions separated by semicolons (e.g., `pop rdi; ret`).

Because Keystone handles the text-to-bytes translation, Search works across all architectures that Keypatch supports — not just x86.

---

## How to Invoke Search

Search cannot be opened with the `Ctrl-Alt-K` hotkey (which is reserved for Patcher/Fill Range). It must be opened through the menu or the right-click context menu.

| Method | Path |
|---|---|
| Menu bar | `Edit → Keypatch → Search` |
| Right-click context menu | `Keypatch → Search` |

On the code side, Search is registered as a `Kp_Menu_Context` action handler — one of several `idaapi.action_handler_t` subclasses that Keypatch registers at plugin init time. See [Architecture → Plugin Lifecycle](#3.1) for how menu actions are registered.

---

## The Search Dialog

**Dialog: Search input fields**

| Field | Description |
|---|---|
| **Architecture** | Drop-down populated from `Keypatch_Asm.arch_lists`. Defaults to the architecture detected from the current IDA database. |
| **Endian** | Drop-down from `Keypatch_Asm.endian_lists`. Set from IDA's binary metadata by default. |
| **Syntax** | Drop-down from `Keypatch_Asm.syntax_lists` (`Intel`, `Nasm`, `AT&T`). Applies to x86 only. |
| **Address** | Starting address for the search scope. Defaults to the current cursor address. |
| **Assembly** | Free-text field. Accepts one or more assembly instructions. Multiple instructions are separated by semicolons (`;`). |
| **Encode** | Read-only. Displays the hex encoding of the assembled `Assembly` input. Updated live on every keystroke. |

The architecture, endian, and syntax drop-downs in the Search dialog are independent of the Patcher dialog settings — Search lets you search for any architecture's byte pattern regardless of the binary's native architecture.

Sources: [keypatch.py:268-294]()

---

## Live Encoding Preview

As the user types in the `Assembly` field, Keypatch calls `Keypatch_Asm.assemble()` on each keystroke and updates the `Encode` display. This is the same live-update mechanism used by the Patcher and Fill Range dialogs, implemented in the shared `Keypatch_Form` base class.

If the assembly text is invalid or cannot be assembled, `Encode` shows `"..."` (the `ENCODING_ERR_OUTPUT` constant).

Sources: [keypatch.py:117](), [keypatch.py:613-782]()

---

## Multi-Instruction Input and ROP Gadget Search

The `Assembly` field accepts multiple instructions separated by semicolons. For example:

```
pop rdi; ret
```

Keystone's `ks.asm()` method handles semicolons as instruction separators natively. The combined byte sequence for all instructions is assembled in a single call and then used as the search pattern. This means a search for `pop rdi; ret` will only match locations where those two instructions appear consecutively in the binary, with no bytes between them.

> **Important:** The internal `Keypatch_Asm.asm_normalize()` method strips content after a semicolon (treating it as a comment). However, `asm_normalize` is only used when reading back IDA's own disassembly via `ida_get_disasm()` and `ida_get_disasm_range()`. User input in the Search dialog bypasses `asm_normalize` and is passed directly to `assemble()`, which routes it to `ks.asm()`.

Sources: [keypatch.py:402-408](), [keypatch.py:770-782]()

---

## Search Execution Flow

**Diagram: Search data flow — user input to results window**

```mermaid
sequenceDiagram
    actor User
    participant Form as "Search Form\n(Keypatch_Form subclass)"
    participant Asm as "Keypatch_Asm\n.assemble()"
    participant KS as "Keystone Engine\nks.asm()"
    participant IDA as "IDA Pro\nida_search / find_binary"
    participant Results as "Results Window\nChoose / Choose2"

    User->>Form: "Type assembly (e.g. pop rdi; ret)"
    Form->>Asm: "assemble(text, addr)"
    Asm->>KS: "ks.asm(fix_ida_syntax(text), addr)"
    KS-->>Asm: "(encoded_bytes, count)"
    Asm-->>Form: "encoded_bytes"
    Form-->>User: "Live-update Encode display"

    User->>Form: "Click Search"
    Form->>IDA: "find_binary(addr, encoded_bytes)"
    IDA-->>Form: "list of matching addresses"
    Form->>Results: "Populate Choose list with addresses"
    Results-->>User: "Display result rows"

    User->>Results: "Double-click a row"
    Results->>IDA: "jumpto(address)"
    IDA-->>User: "Disassembly view navigates to address"
```

Sources: [keypatch.py:60-106](), [keypatch.py:613-782]()

---

## Code Entity Map

**Diagram: Code entities involved in the Search tool**

```mermaid
graph TD
    MenuAction["Kp_Menu_Context\n(Search action handler)\nidaapi.action_handler_t"]
    SearchForm["Search Form\nKeypatch_Form subclass\n(dialog UI)"]
    KpAsm["Keypatch_Asm\n.assemble()"]
    FixSyntax["fix_ida_syntax()\n(inner function of assemble)"]
    KsEngine["Keystone Engine\nKs(arch, mode)\nks.asm(text, addr)"]
    IDASearch["ida_search module\n(IDA SDK >= 700)\nor idc equivalents"]
    ChooseWidget["Choose / Choose2\n(IDA results list widget)"]
    JumpTo["jumpto() / Jump()\n(IDA navigation)"]
    ArchLists["Keypatch_Asm.arch_lists\nendian_lists\nsyntax_lists"]

    MenuAction -->|"opens"| SearchForm
    SearchForm -->|"reads options from"| ArchLists
    SearchForm -->|"calls on each keystroke\nand on Search click"| KpAsm
    KpAsm -->|"calls"| FixSyntax
    FixSyntax -->|"passes normalized text to"| KsEngine
    KsEngine -->|"returns encoded_bytes"| KpAsm
    KpAsm -->|"returns bytes to"| SearchForm
    SearchForm -->|"binary scan via"| IDASearch
    IDASearch -->|"matching addresses"| SearchForm
    SearchForm -->|"populates"| ChooseWidget
    ChooseWidget -->|"double-click triggers"| JumpTo
```

Sources: [keypatch.py:60-106](), [keypatch.py:268-294](), [keypatch.py:613-782]()

---

## IDA Version Compatibility

The Search tool uses IDA's binary search API, which differs between IDA SDK versions. At module load time, the appropriate symbol is imported:

| IDA Version | Import |
|---|---|
| SDK >= 700 | `import ida_search` |
| SDK < 700 | Uses `idc` equivalents |

Navigation after selecting a result also uses a version-branched symbol:

| IDA Version | Symbol |
|---|---|
| SDK >= 700 | `jumpto` from `idaapi` |
| SDK < 700 | `Jump` from `idc` (aliased as `jumpto`) |

The results list widget is similarly branched:

| IDA Version | Symbol |
|---|---|
| SDK >= 700 | `Choose` from `idaapi` |
| SDK < 700 | `Choose2` from `idaapi` (aliased as `Choose`) |

Sources: [keypatch.py:59-106]()

---

## Read-Only Guarantee

Search never calls `Keypatch_Asm.patch()`, `Keypatch_Asm.patch_raw()`, or `idaapi.patch_byte()`. It does not append entries to the `patch_info` global list. The only side effect of running a search is that IDA's disassembly view scrolls to a result address when the user double-clicks a row.

Because no bytes are written, Search results are not affected by the [Undo Last Patching](#4.4) mechanism, and they have no interaction with the [staged vs. persisted modification lifecycle](#3.4).

Sources: [keypatch.py:127](), [keypatch.py:785-843]()

---

## Relationship to Other Tools

| Tool | Modifies binary? | Uses `Keypatch_Asm.assemble()`? | Produces `patch_info` entry? |
|---|---|---|---|
| Patcher | Yes | Yes | Yes |
| Fill Range | Yes | Yes | Yes |
| **Search** | **No** | **Yes** | **No** |
| Undo Last Patching | Yes (reverts) | No | No |

---

# Page: Undo Last Patching

# Undo Last Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [TUTORIAL.md](TUTORIAL.md)
- [keypatch.py](keypatch.py)

</details>



This page is the **user-facing reference** for the Undo Last Patching tool. It covers how to invoke the undo operation, what it reverts, and its limitations.

For the internal data structure that makes undo possible (`patch_info`), see the architecture page [3.4](). For the Patcher and Fill Range tools that produce entries in the undo history, see [4.1]() and [4.2]().

---

## What Undo Does

**Undo Last Patching** reverts a single operation — the most recent call to either the Patcher or the Fill Range tool. It restores:

- The original bytes at the patched address in the IDA database.
- The IDA comment at that address, by removing any Keypatch-generated comment text.

It does **not** affect the binary file on disk. Like patching, undo operates only within the IDA database. See Diagram 6 in the architecture overview for the full staging model.

> ⚠️ **Single-level undo only.** Only the most recent patching operation can be reverted. Invoking undo a second time when there is nothing left in the history has no effect.

---

## How to Invoke Undo

Undo is available through two entry points, both of which call the same underlying `undo()` method on `Keypatch_Plugin_t`:

| Entry Point | Path |
|---|---|
| Main menu | `Edit` → `Keypatch` → `Undo last patching` |
| Right-click context menu | `Keypatch` → `Undo last patching` |

There is no dedicated hotkey for undo. `Ctrl-Alt-K` always opens either Patcher or Fill Range.

Sources: [keypatch.py:1581-1584](), [keypatch.py:1611-1623](), [TUTORIAL.md:38-46]()

---

## Invocation and Control Flow

**Diagram: Undo invocation path from UI to patch restoration**

```mermaid
sequenceDiagram
    actor "User"
    participant "Kp_MC_Undo" as mc
    participant "Keypatch_Plugin_t.undo()" as undo
    participant "patch_info (global list)" as pi
    participant "Keypatch_Asm.patch_code(undo=True)" as pc
    participant "IDA Database" as ida

    "User"->>"mc": Right-click → Keypatch → Undo last patching
    "mc"->>"undo": activate(ctx) → plugin.undo()
    "undo"->>"pi": pop() last entry
    "pi"-->>"undo": (address, assembly, orig_bytes, patch_comment)
    "undo"->>"pc": patch_code(address, orig_bytes, undo=True, patch_comment=...)
    "pc"->>"ida": patch_raw(address, orig_bytes, patch_len)
    "pc"->>"ida": set_comment(address, cleaned_comment)
    "ida"-->>"User": Disassembly view refreshes with original instruction
```

Sources: [keypatch.py:1581-1584](), [keypatch.py:850-937](), [keypatch.py:127]()

---

## The `patch_info` History List

Every successful Patcher or Fill Range operation appends one entry to the module-level `patch_info` list. The undo operation reads and removes the last entry from this list.

**Diagram: `patch_info` entry structure and lifecycle**

```mermaid
flowchart LR
    subgraph "patch_info global list"
        entry["tuple at index -1\n[0] address\n[1] assembly_text\n[2] orig_bytes\n[3] patch_comment"]
    end

    patcher["patch_code()\nundo=False"] -->|"append"| entry
    fill["fill_code()"] -->|"append"| entry
    undo["patch_code()\nundo=True"] -->|"pop"| entry
```

Sources: [keypatch.py:127](), [keypatch.py:927](), [keypatch.py:1001]()

Each tuple field:

| Index | Field | Type | Description |
|---|---|---|---|
| 0 | `address` | `int` | Start address of the patched region |
| 1 | `assembly` | `str` | Assembly text that was written (used for informational context) |
| 2 | `p_orig_data` | `str` | Raw original bytes returned by `patch_raw()` |
| 3 | `new_patch_comment` | `str` or `None` | The Keypatch comment string added to IDA at patch time; `None` if "save original" was off |

The list is populated at [keypatch.py:927]() (Patcher path) and [keypatch.py:1001]() (Fill Range path).

---

## What Happens During Undo

When `undo()` is called on `Keypatch_Plugin_t`, it pops the last `patch_info` entry and calls `Keypatch_Asm.patch_code()` with `undo=True`.

The `patch_code()` method has two distinct branches controlled by the `undo` parameter:

**Diagram: `patch_code()` branching on `undo` flag**

```mermaid
flowchart TD
    call["patch_code(address, assembly, syntax,\npadding, save_origcode,\norig_asm, patch_data, patch_comment, undo)"]
    branch{{"undo == False?"}}
    normal["Normal patch path:\n- Assemble text via Keystone\n- Compute NOP padding\n- Read orig_asm from IDA\n- Write new bytes\n- Set Keypatch comment\n- Append to patch_info"]
    revert["Undo path:\n- Use supplied patch_data as-is\n- Skip assembly step\n- Write orig_bytes back\n- Remove patch_comment from IDA\n- Do NOT append to patch_info"]
    raw["patch() → patch_raw()\nidc.patch_byte() loop"]

    call --> branch
    branch -->|"True"| normal
    branch -->|"False"| revert
    normal --> raw
    revert --> raw
```

Sources: [keypatch.py:850-937](), [keypatch.py:863-901](), [keypatch.py:908-935]()

### Comment Cleanup

When `save_origcode` was enabled at patch time, a comment is written to the IDA database (e.g., `"Keypatch modified this from: mov eax, 0"`). The `patch_comment` field in `patch_info` holds this exact string.

During undo, [keypatch.py:929-932]() strips the Keypatch-generated text from the existing comment by string replacement:

```
new_comment = orig_comment.replace(patch_comment, '')
set_comment(address, new_comment)
```

If `patch_comment` is `None` (the "save original" option was off), the comment is left untouched.

Sources: [keypatch.py:908-935](), [keypatch.py:159-163]()

---

## Scope and Limitations

| Aspect | Behaviour |
|---|---|
| Depth | One level only — the last Patcher **or** Fill Range operation |
| Scope | Reverts bytes and removes Keypatch-generated IDA comment |
| Effect on disk | None — only the IDA database is modified |
| Effect on `patch_info` | The reverted entry is removed from the list permanently |
| Repeated undo | If `patch_info` is empty, `undo()` does nothing (no error is raised) |
| NOP padding | If a prior patch wrote NOP padding bytes, those bytes are also restored, because `p_orig_data` captured the full original byte range |

Sources: [keypatch.py:850-937](), [keypatch.py:880-897](), [keypatch.py:127]()

---

## Relationship to Patch Staging

As shown in Diagram 6 of the architecture overview, patches are staged in the IDA database only. Undo operates entirely within that staging layer:

```mermaid
stateDiagram-v2
    [*] --> "Unmodified"
    "Unmodified" --> "Staged": "Patcher or Fill Range applied"
    "Staged" --> "Staged": "Additional patches (each added to patch_info)"
    "Staged" --> "Unmodified": "Undo last patching\n(pop patch_info, restore orig_bytes)"
    "Staged" --> "Persisted": "Edit > Patch program > Apply patches to input file\n(irreversible)"
    "Persisted" --> [*]
```

Once patches are applied to the input file on disk (`Edit > Patch program > Apply patches to input file`), undo **cannot** reverse the on-disk change. Undo only affects the IDA database state.

Sources: [TUTORIAL.md:49-53](), [keypatch.py:850-937]()

---

# Page: Check for Update

# Check for Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION_STABLE](VERSION_STABLE)
- [keypatch.py](keypatch.py)
- [screenshots/keypatch_update.png](screenshots/keypatch_update.png)

</details>



This page documents the **Check for Update** and **About** menu items exposed by Keypatch. Both are lightweight, read-only operations — neither modifies the IDA database or the binary. For documentation on tools that modify the binary, see the [Patcher](#4.1), [Fill Range](#4.2), and [Search](#4.3) pages.

---

## Overview

| Item | Function | Network? | Modifies DB? |
|---|---|---|---|
| Check for Update | Fetches remote version, compares to installed | Yes | No |
| About | Displays installed version strings | No | No |

Both items are available from **Edit › Keypatch** and from the **Keypatch** right-click context menu in any disassembly view. Neither has a dedicated hotkey.

---

## How to Invoke

```
Edit > Keypatch > Check for update
Edit > Keypatch > About
```

Or via the right-click context menu in a disassembly view (injected by the `Hooks` class):

**Diagram: Menu entry routing for Check for Update and About**

```mermaid
flowchart TD
    MenuBar["\"Edit > Keypatch > Check for update\""]
    RightClick["\"Right-click > Keypatch > Check for update\""]
    Kp_MC_Updater["Kp_MC_Updater.activate()"]
    updater["Keypatch_Plugin_t.updater()"]
    url_download["url_download(KP_GITHUB_VERSION)"]
    Update_Form["Update_Form(version, message)"]

    MenuBar --> Kp_MC_Updater
    RightClick --> Kp_MC_Updater
    Kp_MC_Updater --> updater
    updater --> url_download
    url_download --> updater
    updater --> Update_Form

    MenuBar2["\"Edit > Keypatch > About\""]
    RightClick2["\"Right-click > Keypatch > About\""]
    Kp_MC_About["Kp_MC_About.activate()"]
    about["Keypatch_Plugin_t.about()"]
    About_Form["About_Form(VERSION)"]

    MenuBar2 --> Kp_MC_About
    RightClick2 --> Kp_MC_About
    Kp_MC_About --> about
    about --> About_Form
```

Sources: [keypatch.py:1593-1602](), [keypatch.py:1607-1645]()

---

## Version Constants

Two version values are relevant:

| Constant | Location | Value | Description |
|---|---|---|---|
| `VERSION` | `keypatch.py:111` | `"2.2"` | Installed plugin version, hard-coded in `keypatch.py` |
| `KP_GITHUB_VERSION` | `keypatch.py:118` | URL string | URL of the remote `VERSION_STABLE` file on GitHub |

`KP_GITHUB_VERSION` is set to:

```
https://raw.githubusercontent.com/keystone-engine/keypatch/master/VERSION_STABLE
```

Sources: [keypatch.py:111](), [keypatch.py:118]()

---

## The `VERSION_STABLE` File

The remote file fetched for update checking is `VERSION_STABLE` at the repository root. Its format is:

```
# latest stable version - be updated with every release
# this will be grepped for by "Check for update" menu
VERSION_STABLE = "2.1"
```

The file comment explicitly documents that this file is consumed by the update checker. The updater parses the `VERSION_STABLE = "..."` line to extract the latest released version string.

Sources: [VERSION_STABLE:1-4]()

---

## Network Download: `url_download`

The `url_download(url)` function handles all HTTP communication. It is a standalone utility function (not a method on any class).

**Diagram: `url_download` logic and return values**

```mermaid
flowchart TD
    Call["url_download(KP_GITHUB_VERSION)"]
    Import["Import urllib2 (Py2) or urllib.request (Py3)"]
    Request["Request(url)"]
    TryOpen["urlopen(req)"]
    ReadContent["f.read() -> content"]
    ReturnOK["return (0, content)"]
    HTTPError["HTTPError -> return (1, None)"]
    URLError["URLError -> return (1, None)"]
    OtherError["Exception -> return (2, None)"]

    Call --> Import
    Import --> Request
    Request --> TryOpen
    TryOpen --> ReadContent
    ReadContent --> ReturnOK
    TryOpen --> HTTPError
    TryOpen --> URLError
    TryOpen --> OtherError
```

Return codes from `url_download`:

| Return code | Meaning |
|---|---|
| `(0, content)` | Success; `content` contains the raw file bytes |
| `(1, None)` | HTTP or URL error (network unreachable, 404, etc.) |
| `(2, None)` | Other exception (e.g., I/O error writing) |

The function is Python 2/3 compatible: it attempts to import from `urllib2` first and falls back to `urllib.request` on `ImportError`.

Sources: [keypatch.py:210-240]()

---

## Check for Update Flow

**Diagram: Full sequence for `updater()`**

```mermaid
sequenceDiagram
    actor User
    participant KP as "Keypatch_Plugin_t"
    participant Net as "url_download()"
    participant GitHub as "raw.githubusercontent.com"
    participant Form as "Update_Form"

    User->>KP: "Activate Kp_MC_Updater"
    KP->>Net: "url_download(KP_GITHUB_VERSION)"
    Net->>GitHub: "HTTP GET VERSION_STABLE"
    GitHub-->>Net: "file content"
    Net-->>KP: "(0, content)"
    KP->>KP: "Parse VERSION_STABLE = \"x.y\" from content"
    KP->>KP: "Compare remote version with VERSION"
    KP->>Form: "Update_Form(VERSION, message)"
    Form-->>User: "Dialog: current version + update status"
```

The `updater()` method (in `Keypatch_Plugin_t`) calls `url_download`, checks the return code, and builds a human-readable `message` string based on whether:

- The download failed (error message shown).
- The remote version is **newer** than `VERSION` (update available message).
- The remote version matches `VERSION` (already up-to-date message).

The result is then passed to `Update_Form` for display.

Sources: [keypatch.py:118](), [keypatch.py:210-240](), [keypatch.py:1489-1512](), [keypatch.py:1593-1596]()

---

## `Update_Form` Dialog

`Update_Form` is a subclass of `idaapi.Form`. It is constructed with two parameters:

| Parameter | Description |
|---|---|
| `version` | The locally installed version (value of `VERSION`) |
| `message` | A string describing the comparison result |

The dialog title is `KEYPATCH:: Check for update` and includes a single button: **Open Keypatch Website**. Clicking it calls `webbrowser.open(KP_HOMEPAGE, new=2)` via the `OnFormChange` callback (triggered at `fid == -2`, which is the IDA convention for the "Yes" button).

`KP_HOMEPAGE` is set to `http://keystone-engine.org/keypatch` ([keypatch.py:119]()).

Sources: [keypatch.py:1489-1512]()

---

## `About_Form` Dialog

`About_Form` is also a subclass of `idaapi.Form`. It displays:

- The installed Keypatch version (`VERSION`)
- The installed Keystone Engine version (`keystone.__version__`)
- Copyright information
- License notice (GPL v2)

Like `Update_Form`, it has a single **Open Keypatch Website** button with the same `webbrowser.open` behavior in `OnFormChange`.

Sources: [keypatch.py:1458-1485]()

---

## Class and Function Reference

**Diagram: Code entities involved in Check for Update and About**

```mermaid
graph TD
    Kp_MC_Updater["Kp_MC_Updater\n(idaapi.action_handler_t)\nactivate() -> plugin.updater()"]
    Kp_MC_About["Kp_MC_About\n(idaapi.action_handler_t)\nactivate() -> plugin.about()"]
    Kp_Menu_Context["Kp_Menu_Context\n(base class)"]

    Kp_MC_Updater -->|"subclass of"| Kp_Menu_Context
    Kp_MC_About -->|"subclass of"| Kp_Menu_Context

    updater["Keypatch_Plugin_t.updater()"]
    about["Keypatch_Plugin_t.about()"]

    url_download["url_download(url)\nstandalone function"]
    KP_GITHUB_VERSION["KP_GITHUB_VERSION\nmodule-level constant\n(URL string)"]
    VERSION["VERSION\nmodule-level constant\n(installed version string)"]
    VERSION_STABLE["VERSION_STABLE file\n(on GitHub)"]

    Update_Form["Update_Form\n(idaapi.Form)\n__init__(version, message)"]
    About_Form["About_Form\n(idaapi.Form)\n__init__(version)"]

    Kp_MC_Updater --> updater
    Kp_MC_About --> about
    updater --> url_download
    url_download -->|"HTTP GET"| VERSION_STABLE
    updater -->|"reads"| KP_GITHUB_VERSION
    updater -->|"reads"| VERSION
    updater -->|"opens"| Update_Form
    about -->|"reads"| VERSION
    about -->|"opens"| About_Form
```

Sources: [keypatch.py:111](), [keypatch.py:118-119](), [keypatch.py:210-240](), [keypatch.py:1458-1512](), [keypatch.py:1593-1602]()

---

## Notes

- **No authentication**: The HTTP request is an unauthenticated `GET` to the raw GitHub content URL. There is no caching or retry logic.
- **Blocking call**: `url_download` uses synchronous `urlopen`. If the network is slow or unavailable, the IDA UI may briefly freeze until the request times out.
- **Python 2/3**: `url_download` handles the `urllib` module split between Python 2 (`urllib2`) and Python 3 (`urllib.request`) with a `try/except` import block.
- **Version comparison**: The comparison between `VERSION` and the remote version string is a string comparison, not a semantic version comparison. This works as long as version numbers follow a consistent dotted format.

Sources: [keypatch.py:210-240](), [VERSION_STABLE:1-4]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [keypatch.py](keypatch.py)

</details>



This page documents Keypatch's persistent configuration system: where the configuration file lives, its format, which settings it stores, and the read/write lifecycle. For information about the tools that expose these settings in the UI (the Patcher and Fill Range dialogs), see [Patcher](#4.1) and [Fill Range](#4.2). For the plugin lifecycle that drives reads and writes, see [Plugin Lifecycle](#3.1).

---

## Overview

Keypatch persists two user-configurable options between IDA Pro sessions using a plain JSON file named `keypatch.cfg`. The file is managed entirely by the `Keypatch_Plugin_t` class in [keypatch.py]().

Both options correspond directly to checkbox controls visible at the bottom of the Patcher and Fill Range dialogs. Their state is captured after every patch operation and flushed to disk when IDA Pro exits.

---

## File Location

The file path is resolved once at module load time and stored in the module-level constant `KP_CFGFILE`:

[keypatch.py:123-124]()

```
KP_CFGFILE = os.path.join(idaapi.get_user_idadir(), "keypatch.cfg")
```

`idaapi.get_user_idadir()` returns the platform-specific IDA user directory, so the resolved path looks like:

| Platform | Example path |
|---|---|
| Windows | `%APPDATA%\Hex-Rays\IDA Pro\keypatch.cfg` |
| macOS | `~/Library/Application Support/IDA Pro/keypatch.cfg` |
| Linux | `~/.idapro/keypatch.cfg` |

Sources: [keypatch.py:123-124]()

---

## File Format

The file is a flat JSON object. A fully populated file looks like:

```json
{"c_opt_padding": 1, "c_opt_comment": 2, "c_opt_chk": 3}
```

The three keys are described below.

### Stored Keys

| Key | Type | Default | Description |
|---|---|---|---|
| `c_opt_padding` | int | `1` | NOP-padding checkbox: `1` = enabled, `0` = disabled |
| `c_opt_comment` | int | `2` | Save-original-as-comment checkbox: `2` = enabled, `0` = disabled |
| `c_opt_chk` | int | `3` | Combined bitmask: `c_opt_padding \| c_opt_comment`; used to initialize the `ChkGroupControl` in both dialogs |

The non-intuitive default values (`1` and `2` rather than `0` and `1`) reflect the bitmask position of each checkbox within the `c_opt_chk` group control. Bit 0 (`2^0 = 1`) corresponds to `c_opt_padding`; bit 1 (`2^1 = 2`) corresponds to `c_opt_comment`. With both enabled by default, `c_opt_chk` starts at `3`.

Sources: [keypatch.py:1661-1682]()

---

## Lifecycle

The diagram below maps the configuration lifecycle to the specific functions involved.

**Diagram: Configuration read/write flow mapped to code**

```mermaid
stateDiagram-v2
    [*] --> "Plugin loaded"
    "Plugin loaded" --> "opts populated" : "init() calls load_configuration()\n[keypatch.py:1684-1751]"
    "opts populated" --> "opts updated" : "patcher() or fill_range() completes\nf.get_opts() -> self.opts\n[keypatch.py:1853, 1908]"
    "opts updated" --> "opts updated" : "additional patch operations"
    "opts updated" --> "file written" : "term() calls json.dump()\n[keypatch.py:1753-1766]"
    "file written" --> [*]
```

Sources: [keypatch.py:1661-1682](), [keypatch.py:1753-1766](), [keypatch.py:1838-1855](), [keypatch.py:1894-1910]()

---

## Reading: `load_configuration()`

`load_configuration()` is defined on `Keypatch_Plugin_t` and called from within `init()`:

[keypatch.py:1661-1682]()

The method:

1. Initializes `self.opts` to an empty dict.
2. Attempts to open and `json.load()` `KP_CFGFILE`. If the file does not exist (`IOError`) or is malformed, it prints a warning and continues with the empty dict.
3. Applies defaults for any missing keys:
   - `c_opt_padding` defaults to `1` (NOP padding **on**).
   - `c_opt_comment` defaults to `2` (save-original comment **on**).
4. Computes and injects `c_opt_chk` as `c_opt_padding | c_opt_comment`. This value is passed directly to the `ChkGroupControl` constructor in `Keypatch_Patcher` and `Keypatch_FillRange`.

`load_configuration()` is also called lazily inside `patcher()` and `fill_range()` if `self.opts` is `None` at the time of invocation, providing a safe fallback if `init()` was somehow bypassed:

[keypatch.py:1838-1839](), [keypatch.py:1894-1895]()

---

## Writing: `term()`

`term()` is called by IDA Pro when the plugin is unloaded (typically at IDA exit):

[keypatch.py:1753-1766]()

The method:

1. Unhooks UI hooks.
2. Returns early if `self.opts is None` (config was never loaded — e.g., because no IDB was open during the session).
3. Calls `json.dump(self.opts, open(KP_CFGFILE, "wt"))` to overwrite the file with the current state of `self.opts`.
4. Prints either a success message or an exception message on failure.

Only `self.opts` as it exists at termination time is written. If the user patched something, the state at the most recent dialog interaction is what is saved.

---

## Updating `opts` at Runtime

After each successful Patcher or Fill Range operation, `self.opts` is refreshed from the dialog's current checkbox state via `Keypatch_Form.get_opts()`:

[keypatch.py:1184-1194]()

```python
# inside patcher() after a patch
self.opts = f.get_opts('c_opt_chk')

# inside fill_range() after a fill
self.opts = f.get_opts('c_opt_chk')
```

`get_opts()` reads `c_opt_chk.value` (the raw integer bitmask from the `ChkGroupControl`) and returns a dict containing each named child key plus the combined `c_opt_chk` key. This dict becomes the new `self.opts` and will be what `term()` flushes to disk.

---

## Data Flow Diagram

**Diagram: `self.opts` data flow between config file, plugin, and dialogs**

```mermaid
flowchart TD
    cfgfile["keypatch.cfg\n(KP_CFGFILE)"]
    loadcfg["load_configuration()\nKeypatch_Plugin_t"]
    selfopts["self.opts\n{c_opt_padding, c_opt_comment, c_opt_chk}"]
    patcherdlg["Keypatch_Patcher\nc_opt_chk ChkGroupControl"]
    fillrangedlg["Keypatch_FillRange\nc_opt_chk ChkGroupControl"]
    getopts["Keypatch_Form.get_opts()"]
    termsave["term()\njson.dump(self.opts, KP_CFGFILE)"]

    cfgfile -->|"json.load()"| loadcfg
    loadcfg -->|"apply defaults"| selfopts
    selfopts -->|"opts= param at construction"| patcherdlg
    selfopts -->|"opts= param at construction"| fillrangedlg
    patcherdlg -->|"user edits checkboxes"| getopts
    fillrangedlg -->|"user edits checkboxes"| getopts
    getopts -->|"self.opts ="| selfopts
    selfopts -->|"on IDA exit"| termsave
    termsave -->|"overwrites"| cfgfile
```

Sources: [keypatch.py:123-124](), [keypatch.py:1661-1682](), [keypatch.py:1753-1766](), [keypatch.py:1184-1194](), [keypatch.py:1843](), [keypatch.py:1898]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.TXT](AUTHORS.TXT)
- [COPYING](COPYING)
- [CREDITS.TXT](CREDITS.TXT)
- [ChangeLog](ChangeLog)

</details>



This section covers project-level metadata for Keypatch: its version history, authorship and contributors, license terms, and known limitations. It does not cover installation or usage — for those topics, see [Installation](#2) and [Tools Reference](#4).

---

## Overview

Keypatch is an IDA Pro plugin that wraps the [Keystone Engine](http://keystone-engine.org) assembler library to provide in-place binary patching from within IDA Pro's disassembly view. It is a companion project to Keystone Engine, developed and maintained by the same core team.

The single source file, `keypatch.py`, is the entirety of the plugin. All project metadata files (`AUTHORS.TXT`, `CREDITS.TXT`, `ChangeLog`, `COPYING`) are located at the repository root.

---

## Repository Structure (Project Files)

**Diagram: Project-Level Files and Their Roles**

```mermaid
graph TD
    root["keypatch (repo root)"]
    py["keypatch.py\n(plugin source — only runtime file)"]
    cl["ChangeLog\n(version history)"]
    au["AUTHORS.TXT\n(primary authors)"]
    cr["CREDITS.TXT\n(contributors and acknowledgements)"]
    cp["COPYING\n(GPL v2 full license text)"]
    cfg["keypatch.cfg\n(runtime config, generated at IDA user dir)"]
    vs["VERSION_STABLE\n(hosted on GitHub, fetched at runtime)"]

    root --> py
    root --> cl
    root --> au
    root --> cr
    root --> cp
    py -->|"reads/writes at init/term"| cfg
    py -->|"HTTP GET for version check"| vs
```

Sources: [keypatch.py:1-50](), [AUTHORS.TXT:1-2](), [CREDITS.TXT:1-11](), [ChangeLog:1-50](), [COPYING:1-10]()

---

## Authors

The primary authors of Keypatch are listed in [AUTHORS.TXT:1-2]():

| Name | Contact |
|---|---|
| Nguyen Anh Quynh | aquynh \[at\] gmail.com |
| Thanh Nguyen | rd \[at\] vnsecurity.net |

---

## Contributors

The following individuals and projects are acknowledged in [CREDITS.TXT:1-11]():

| Contributor | Contribution |
|---|---|
| Neoz | Inspiration via [`asm_ops`](https://github.com/neoz/asm_ops) |
| Joxean Koret | Tips on IDA Pro programming |
| Kaijern (Xwings) & Nguyen Van Luc | Beta testing and feedback |
| Stefan Esser | Search functionality |
| Tyler Halfpop | IDA v7 support |
| Bo Wang | IDA v7.4 and Python 3 support |

For full details, see [Credits and Authors](#6.2).

---

## Version History Summary

Keypatch has had three public releases. The table below summarizes the major changes per version.

| Version | Date | Major Changes |
|---|---|---|
| 1.0 | August 3, 2016 | Initial public release |
| 2.0 | September 14, 2016 | Config persistence, Undo, Fill Range, ARM/Thumb fixes, right-click menu, Check for Update, About |
| 2.0.1 | September 15, 2016 | Fix off-by-one bug in Fill Range |
| 2.1 | January 17, 2017 | Search tool added; standalone Assembler function removed |

**Diagram: Release Timeline and Feature Introduction**

```mermaid
timeline
    title "Keypatch Release History"
    section "v1.0 — Aug 2016"
        "Initial release" : "keypatch.py"
    section "v2.0 — Sep 2016"
        "Config (keypatch.cfg)" : "Fill Range tool"
        "Undo (patch_info list)" : "Right-click menu (Hooks class)"
        "ARM/Thumb support" : "Check for Update / About"
    section "v2.0.1 — Sep 2016"
        "Fill Range off-by-one fix" : "fill_range()"
    section "v2.1 — Jan 2017"
        "Search tool added" : "search()"
        "Assembler function removed" : "Docs improved"
```

Sources: [ChangeLog:1-50]()

For the full changelog with details, see [Changelog](#6.1).

---

## License

Keypatch is distributed under the **GNU General Public License, Version 2** (GPL v2). The complete license text is in [COPYING:1-340]().

Key terms:

- You may freely use, copy, modify, and distribute Keypatch.
- Any distributed modifications must also be released under GPL v2.
- Source code must be made available when distributing.
- The software is provided **without warranty** of any kind.

For a summary of the license terms, see [License](#6.3).

---

## Known Limitations

The primary known limitation is in the `fix_ida_syntax()` function inside `keypatch.py`. IDA Pro's disassembly output uses syntax that does not always map directly to what Keystone Engine expects. The conversion is incomplete and can cause assembly failures for certain instructions, particularly on architectures other than X86, ARM, and ARM64.

| Architecture | Test Coverage |
|---|---|
| X86 / X86-64 | Well-tested |
| ARM / Thumb | Well-tested |
| ARM64 | Well-tested |
| MIPS, PPC, Sparc, Hexagon, SystemZ | Limited coverage |

For full details on limitations, see [Known Limitations and Roadmap](#6.4).

---

## Sub-pages

| Page | Contents |
|---|---|
| [Changelog](#6.1) | Per-release change details |
| [Credits and Authors](#6.2) | Full authorship and acknowledgements |
| [License](#6.3) | GPL v2 terms and the `COPYING` file |
| [Known Limitations and Roadmap](#6.4) | `fix_ida_syntax()` gaps and architecture coverage |

---

# Page: Changelog

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [keypatch.py](keypatch.py)

</details>



This page documents the version history of Keypatch, summarizing the changes introduced in each release. It covers what features were added, what bugs were fixed, and what was removed. For details on how individual features work, see the relevant tools reference pages: [Patcher](#4.1), [Fill Range](#4.2), [Search](#4.3), [Undo Last Patching](#4.4), and [Check for Update](#4.5). For the current architecture and class structure of the plugin, see [Architecture](#3).

The authoritative source for this history is the [`ChangeLog`](ChangeLog:1-50) file in the repository root. The current version constant in the code is `VERSION` at [keypatch.py:111]().

---

## Version Summary

| Version | Date | Highlights |
|---|---|---|
| **1.0** | August 3, 2016 | Initial public release |
| **2.0** | September 14, 2016 | Config, Undo, Fill Range, ARM/Thumb fixes, right-click menu |
| **2.0.1** | September 15, 2016 | Off-by-one bug fix in Fill Range |
| **2.1** | January 17, 2017 | Search tool added; standalone Assembler tool removed |
| **2.2** | *(current)* | IDA 9.0 compatibility; Python 3 improvements |

---

## Release Notes

### Version 2.2 *(current)*

This version is not explicitly documented in the `ChangeLog` file but is reflected in the `VERSION` constant at [keypatch.py:111](). The changes in this version address compatibility with newer IDA Pro and Python releases:

- **IDA 9.0 support**: The `Kp_Menu_Context.update()` method ([keypatch.py:1551-1566]()) now branches on `ctx.widget_type` (for IDA ≥ 9.0) vs. `ctx.form_type` (for earlier versions), as `form_type` was deprecated in IDA 9.0.
- **IDA 9.0 architecture detection**: `get_hardware_mode()` ([keypatch.py:314-318]()) adds a new branch for `idaapi.IDA_SDK_VERSION >= 900`, using `ida_ida.idainfo_is_64bit()`, `ida_ida.inf_get_procname()`, and `ida_ida.inf_is_be()` instead of `get_inf_structure()`.
- **Python 2/3 compatibility utilities**: `to_string()` and `to_hexstr()` helpers ([keypatch.py:131-144]()) added to handle `bytes` vs. `str` differences across Python versions.

---

### Version 2.1 — January 17, 2017

Sources: [ChangeLog:5-12]()

#### Tools

| Change | Description |
|---|---|
| **Added: Search** | New `search()` method in `Keypatch_Plugin_t` ([keypatch.py:1818-1822]()) opens `Keypatch_Search` dialog, allowing assembly input to be assembled and scanned across the binary. Supports semicolon-separated instruction sequences for ROP gadget searches. |
| **Removed: Assembler** | The standalone Assembler function was removed as redundant. Its functionality is fully covered by the Search tool (read-only assembly + encoding, without patching). |

#### Documentation

- Improved installation documentation for Linux and Windows.

---

### Version 2.0.1 — September 15, 2016

Sources: [ChangeLog:15-17]()

A single targeted bug fix:

- **Off-by-one fix in Fill Range**: The `fill_code()` method ([keypatch.py:942-1003]()) incorrectly calculated the fill boundary. The fix ensures the range `[addr_begin, addr_end)` is filled correctly without overwriting the byte at `addr_end`.

---

### Version 2.0 — September 14, 2016

Sources: [ChangeLog:21-43]()

The largest feature release. Changes are grouped below by subsystem.

#### Core Features

| Feature | Implementation |
|---|---|
| **Configuration persistence** | `load_configuration()` reads `keypatch.cfg` (JSON) at `init()` time; `term()` writes it back ([keypatch.py:1661-1766]()). Persists `c_opt_padding` and `c_opt_comment` toggles across sessions. |
| **Undo** | Global `patch_info` list ([keypatch.py:127]()) records each patch as `(address, assembly, orig_bytes, comment)`. `undo()` ([keypatch.py:1805-1815]()) pops the last entry and calls `patch_code()` in revert mode. |
| **Fill Range** | `fill_code()` ([keypatch.py:942-1003]()) and `Keypatch_FillRange` form ([keypatch.py:1198-1249]()) added. Accepts assembly instructions or raw hex strings and fills a selected address range. |
| **Accelerator keys** | Editable controls in the Patcher and (then-existing) Assembler forms gained keyboard shortcuts via the `~` notation in IDA form strings. |
| **Save original as comment** | `patch_code()` conditionally calls `set_comment()` ([keypatch.py:918]()) to record pre-patch instructions in the IDA database comment at the patched address. |
| **Check for Update / About** | `updater()` ([keypatch.py:1779-1802]()) fetches `VERSION_STABLE` from GitHub via `url_download()`. `about()` ([keypatch.py:1773-1776]()) displays plugin and Keystone versions. |
| **Right-click context menu** | `Hooks` class ([keypatch.py:1608-1645]()) implements `idaapi.UI_Hooks` and attaches `Kp_Menu_Context` subclasses to the disassembly view popup. |
| **Python 2.6 / older IDA support** | Compatibility shim layer ([keypatch.py:60-106]()) wraps IDA SDK v6 function names to their v7+ equivalents. |

#### ARM / Thumb

| Fix | Description |
|---|---|
| **Cortex-M3 support** | Improved ARM mode detection in `get_hardware_mode()` ([keypatch.py:347-361]()), including big-endian ARM variants. |
| **Thumb mode bug fix** | `assemble()` ([keypatch.py:753-754]()) checks `get_sreg(address, 'T') == 1` to override mode to `KS_MODE_THUMB` when appropriate. |

---

### Version 1.0 — August 3, 2016

Sources: [ChangeLog:47-49]()

Initial public release of Keypatch. Included the core Patcher tool, basic Keystone Engine integration, and IDA Pro menu registration. No configuration persistence, no undo, no Fill Range, no Search.

---

## Version History Diagram

**Keypatch feature accumulation across releases**

```mermaid
timeline
    title "Keypatch Feature Timeline"
    section "v1.0 (Aug 2016)"
        "Patcher tool" : "keypatch.py: Keypatch_Plugin_t.patcher()"
        "Keypatch_Asm core" : "keypatch.py: Keypatch_Asm"
    section "v2.0 (Sep 2016)"
        "Fill Range" : "keypatch.py: fill_code(), Keypatch_FillRange"
        "Undo" : "keypatch.py: patch_info, undo()"
        "Config persistence" : "keypatch.py: load_configuration(), keypatch.cfg"
        "Right-click menu" : "keypatch.py: Hooks, Kp_Menu_Context"
        "Check for Update" : "keypatch.py: updater(), url_download()"
    section "v2.0.1 (Sep 2016)"
        "Fill Range off-by-one fix" : "keypatch.py: fill_code()"
    section "v2.1 (Jan 2017)"
        "Search tool added" : "keypatch.py: search(), Keypatch_Search"
        "Assembler tool removed" : "(standalone form deleted)"
    section "v2.2 (current)"
        "IDA 9.0 compat" : "keypatch.py: Kp_Menu_Context.update(), get_hardware_mode()"
        "Python 3 compat" : "keypatch.py: to_string(), to_hexstr()"
```

Sources: [ChangeLog:1-50](), [keypatch.py:111](), [keypatch.py:1551-1566](), [keypatch.py:314-335]()

---

## Code Entities Introduced Per Version

**Mapping releases to the principal code symbols they introduced or modified**

```mermaid
graph TD
    subgraph "v1.0"
        KA["Keypatch_Asm"]
        KPT["Keypatch_Plugin_t"]
        KPF["Keypatch_Patcher (form)"]
    end

    subgraph "v2.0"
        PI["patch_info (global list)"]
        FR["Keypatch_FillRange"]
        FC["fill_code()"]
        UND["undo()"]
        HK["Hooks (UI_Hooks)"]
        KMC["Kp_Menu_Context subclasses"]
        CFG["load_configuration() / keypatch.cfg"]
        UPD["updater() / url_download()"]
        ABT["About_Form / Update_Form"]
    end

    subgraph "v2.0.1"
        FC201["fill_code() (bugfix)"]
    end

    subgraph "v2.1"
        KS["Keypatch_Search"]
        SRC["SearchResultChooser"]
        SCH["search()"]
    end

    subgraph "v2.2"
        COMPAT["to_string() / to_hexstr()"]
        IDA9["get_hardware_mode() IDA9 branch"]
        MC9["Kp_Menu_Context.update() IDA9 branch"]
    end

    KA --> KPT
    KPT --> PI
    PI --> UND
    FR --> FC
    HK --> KMC
    KS --> SRC
    KS --> SCH
    FC --> FC201
```

Sources: [keypatch.py:127](), [keypatch.py:942-1003](), [keypatch.py:1608-1645](), [keypatch.py:1517-1603](), [keypatch.py:1344-1454](), [keypatch.py:131-144](), [keypatch.py:314-335](), [keypatch.py:1551-1566]()

---

# Page: Credits and Authors

# Credits and Authors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.TXT](AUTHORS.TXT)
- [CREDITS.TXT](CREDITS.TXT)

</details>



This page documents the primary authors and acknowledged contributors of the Keypatch project, as recorded in the project's `AUTHORS.TXT` and `CREDITS.TXT` files. It covers who wrote the core plugin, who contributed specific features, and who provided guidance or inspiration during development.

For information about the project's version history, see [Changelog](#6.1). For licensing terms, see [License](#6.3).

---

## Primary Authors

The two primary authors of Keypatch are listed in [AUTHORS.TXT:1-2]().

| Name | Contact |
|---|---|
| Nguyen Anh Quynh | `aquynh -at- gmail.com` |
| Thanh Nguyen | `rd -at- vnsecurity.net` |

Nguyen Anh Quynh is also the lead developer of the underlying [Keystone Engine](https://keystone-engine.org) assembler framework that Keypatch depends on.

Sources: [AUTHORS.TXT:1-2]()

---

## Contributors and Acknowledgments

The following individuals are acknowledged in [CREDITS.TXT:1-11]() for specific contributions or guidance.

| Contributor | Contribution |
|---|---|
| Neoz | Inspired ideas behind Keypatch via [`asm_ops`](https://github.com/neoz/asm_ops) |
| Joxean Koret | Provided guidance on IDA Pro plugin programming |
| Kaijern (Xwings) & Nguyen Van Luc | Beta testing and feedback |
| Stefan Esser | Implemented search functionality |
| Tyler Halfpop | Added IDA Pro v7 support |
| Bo Wang | Added IDA Pro v7.4 and Python 3 support |

Sources: [CREDITS.TXT:1-11]()

---

## Contributor-to-Code Mapping

The diagram below maps each acknowledged contributor to the specific code areas their work affected within `keypatch.py`.

**Diagram: Contributor Influence on Code Components**

```mermaid
graph TD
    subgraph "AUTHORS.TXT"
        NQ["Nguyen Anh Quynh"]
        TN["Thanh Nguyen"]
    end

    subgraph "CREDITS.TXT"
        NZ["Neoz"]
        JK["Joxean Koret"]
        SE["Stefan Esser"]
        TH["Tyler Halfpop"]
        BW["Bo Wang"]
    end

    subgraph "keypatch.py — Code Components"
        CORE["Keypatch_Asm\n(core assembly engine)"]
        SEARCH["search()\n(Search tool)"]
        SHIM["IDA v6/v7 compatibility shims\n(get_operand_type, print_operand, etc.)"]
        PY3["Python 3 compatibility\n(six module, string handling)"]
        PLUGIN["Keypatch_Plugin_t\n(plugin lifecycle)"]
        FORM["Keypatch_Form\n(dialog system)"]
    end

    NQ --> CORE
    NQ --> PLUGIN
    TN --> CORE
    TN --> FORM

    NZ -.->|"inspired design"| CORE
    JK -.->|"IDA API guidance"| PLUGIN
    JK -.->|"IDA API guidance"| SHIM
    SE --> SEARCH
    TH --> SHIM
    BW --> SHIM
    BW --> PY3
```

Sources: [CREDITS.TXT:1-11](), [AUTHORS.TXT:1-2]()

---

## Contribution Area Detail

**Diagram: Feature Contributions by Release Context**

```mermaid
flowchart LR
    subgraph "Beta / Pre-release"
        KX["Kaijern (Xwings)\n& Nguyen Van Luc"]
        KX -->|"feedback"| V1["v1.0 initial release"]
    end

    subgraph "v2.1 — Search"
        SE2["Stefan Esser"] -->|"implemented"| SF["search()\nin Keypatch_Asm\nand Search dialog"]
    end

    subgraph "IDA v7 Compatibility"
        TH2["Tyler Halfpop"] -->|"patched"| C7["IDA v7 API shims\n(get_operand_type wrapper,\nprint_operand wrapper)"]
        BW2["Bo Wang"] -->|"extended"| C74["IDA v7.4 shims\n+ Python 3 six-module paths"]
    end

    subgraph "Design Inspiration"
        NZ2["Neoz"] -->|"asm_ops plugin\ndesign reference"| KPCORE["Keypatch_Asm\nfix_ida_syntax()\nassemble()"]
    end
```

Sources: [CREDITS.TXT:1-11]()

---

## Notes

- The IDA v6/v7 compatibility shim layer referenced above is documented in detail at [IDA Version Compatibility](#3.5).
- The `search()` function contributed by Stefan Esser is documented at [Search](#4.3).
- The Python 3 compatibility work by Bo Wang relies on the `six` module; installation requirements are covered at [Installation](#2).
- `asm_ops` (the project credited as an inspiration source for Neoz) predates Keypatch and is an independent IDA Pro plugin for patching; it is not part of this codebase.

Sources: [CREDITS.TXT:1-11](), [AUTHORS.TXT:1-2]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)

</details>



This page covers the license terms under which Keypatch is distributed, the obligations those terms impose on users who redistribute or modify it, and where the full license text is located in the repository. For information about the authors of Keypatch, see [Credits and Authors](#6.2).

---

## Summary

Keypatch is distributed under the **GNU General Public License, Version 2 (GPL v2)**, as published by the Free Software Foundation.

The full license text is located at [COPYING:1-340]().

| Property | Value |
|---|---|
| License | GNU General Public License v2 |
| License file | `COPYING` |
| Copyright holder | The Keypatch authors (see [Credits and Authors](#6.2)) |
| First published | June 1991 (FSF) |
| Applies to | `keypatch.py` and all files in the repository |

---

## Key Terms

The GPL v2 grants the following freedoms to all recipients of the software:

| Freedom | Description |
|---|---|
| **Use** | Run the program for any purpose without restriction. |
| **Study / Modify** | Obtain and modify the source code. |
| **Distribute verbatim copies** | Copy and distribute exact copies, provided the license notice is preserved. |
| **Distribute modified copies** | Distribute modified versions under the same GPL v2 terms, with prominent change notices. |

The GPL v2 imposes the following obligations on distributors:

| Obligation | Applies when |
|---|---|
| Include the license text | Distributing any copy |
| Provide or offer source code | Distributing binary or object-code form |
| Preserve copyright and warranty notices | Distributing any copy |
| License derivative works under GPL v2 | Distributing modified versions |
| Mark modified files with the date of change | Distributing modified versions |

---

## No Warranty

The GPL v2 explicitly disclaims all warranties. The relevant clauses are sections 11 and 12 of the license text:

- [COPYING:260-268]() — Section 11: The program is provided "AS IS" without warranty of any kind, express or implied.
- [COPYING:270-278]() — Section 12: No copyright holder or modifier is liable for damages arising from use or inability to use the program.

---

## License Text Structure

The `COPYING` file contains the complete, unmodified GPL v2 text as distributed by the Free Software Foundation.

```mermaid
flowchart TD
    COPYING["COPYING\n(license file)"]
    Preamble["Preamble\nlines 9-57\nIntent and philosophy of GPL"]
    Terms["Terms and Conditions\nlines 59-280\nSections 0-12: legal obligations"]
    HowToApply["How to Apply These Terms\nlines 282-339\nBoilerplate for new programs"]

    COPYING --> Preamble
    COPYING --> Terms
    COPYING --> HowToApply

    Terms --> S0["Section 0 (lines 62-77)\nScope of the license"]
    Terms --> S1["Section 1 (lines 79-88)\nVerbatim distribution"]
    Terms --> S2["Section 2 (lines 90-132)\nDistribution of modified versions"]
    Terms --> S3["Section 3 (lines 134-171)\nDistribution in object/binary form"]
    Terms --> S4["Section 4 (lines 172-178)\nTermination on violation"]
    Terms --> S5["Section 5 (lines 180-187)\nAcceptance by action"]
    Terms --> S6["Section 6 (lines 189-195)\nAutomatic license grant to recipients"]
    Terms --> S11["Section 11 (lines 260-268)\nNo warranty disclaimer"]
    Terms --> S12["Section 12 (lines 270-278)\nLimitation of liability"]
```

Sources: [COPYING:1-340]()

---

## Relationship to the Keystone Engine License

Keypatch (`keypatch.py`) is the IDA Pro plugin layer that calls into the Keystone Engine assembler library as an installed dependency. Keypatch itself is GPL v2. The Keystone Engine is a separate project with its own license terms (GPL v2 for the main engine). The licenses are compatible, but they are independent: this `COPYING` file governs only the Keypatch plugin code, not the Keystone Engine library.

The diagram below shows which components are covered by this license and which are governed externally.

```mermaid
flowchart LR
    subgraph "Covered by COPYING (GPL v2)"
        KP["keypatch.py\n(IDA plugin)"]
        CFG["keypatch.cfg\n(user config)"]
        COPY["COPYING\n(license text)"]
    end

    subgraph "External — separate license"
        KS["keystone-engine\n(Python package)"]
        IDA["IDA Pro\n(proprietary)"]
    end

    KP -->|"calls at runtime"| KS
    KP -->|"runs inside"| IDA
```

Sources: [COPYING:1-57](), [COPYING:62-78]()

---

## Applying the License (for Forks and Derivatives)

Section 2 of the GPL v2 ([COPYING:90-132]()) requires that anyone who distributes a modified version of `keypatch.py` must:

1. Carry **prominent notices** in the modified files stating the changes made and the date.
2. License the entire modified work under **GPL v2** at no charge to all third parties.
3. If the modified program is interactive, display an appropriate **copyright and no-warranty notice** on startup (unless the original program does not do so — `keypatch.py` does not print such a notice on its own; it integrates silently into IDA Pro).

The `COPYING` file itself must be included with any redistribution ([COPYING:79-88]()).

Sources: [COPYING:79-132]()

---

# Page: Known Limitations and Roadmap

# Known Limitations and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TODO](TODO)
- [keypatch.py](keypatch.py)

</details>



This page documents the confirmed limitations of Keypatch that affect assembly accuracy, architecture coverage, and usability. It is derived directly from the project's own `TODO` file and inline code annotations in `keypatch.py`.

For background on how the assembly engine works, see [3.2](#3.2). For the undo mechanism, see [3.4](#3.4). For the full architecture list Keypatch supports, see [3.2](#3.2).

---

## IDA-to-Keystone Syntax Conversion Is Incomplete

IDA Pro's disassembler and Keystone Engine do not share a common assembly syntax. Before Keypatch assembles any instruction, it passes the text through `fix_ida_syntax()`, an internal conversion function nested inside `Keypatch_Asm.assemble()`.

[keypatch.py:630-751]()

This conversion handles a number of known cases, but it is **not exhaustive**. Instructions that use syntax constructs not covered by `fix_ida_syntax()` will cause assembly to fail silently — the Encode field in the dialog will display `...` and the Patch button will have no effect.

### What `fix_ida_syntax()` Currently Handles

| Architecture | Handled Cases |
|---|---|
| X86 | `RETN` → `RET`; strip `OFFSET`; strip `NEAR PTR` on `CALL`/`JMP`; strip `SHORT` on conditional jumps; uppercase immediates (e.g. `0bh` → `0Bh`) |
| ARM / ARM64 | Evaluates bracket arithmetic expressions (e.g. `[SP,#-4+var]`); strips `+0x0` from indirect operands; `movt.w` → `movt` in Thumb mode |
| ARM (pre-UAL) | `fix_arm_ual()` converts some condition-suffix forms (e.g. `streqb` → `strbeq`), but this list is incomplete — see the inline TODO at [keypatch.py:657]() |
| PPC | Strips `r` prefix from register names (e.g. `r5` → `5`); evaluates offset arithmetic in `stw` |

### What Is Not Handled

- ARM64 `ADRP` with page-relative symbols (e.g. `ADRP X19, #interactive@PAGE`) — noted as a TODO at [keypatch.py:726]()
- Any instruction whose IDA representation uses syntax idioms not covered by the cases above

**The underlying comment from the project's own `TODO` file:**

> IDA syntax is different from Keystone syntax, so before compiling the input code, Keypatch always try to convert IDA syntax to Keystone syntax. This is not complete yet, so sometimes you see code that Keypatch cannot compile.

Sources: [TODO:1-4](), [keypatch.py:630-751]()

---

## Architecture-Specific Limitations

### NOP Padding Is X86-Only

The "NOPs padding until next instruction boundary" option is only implemented for `KS_ARCH_X86`. For all other architectures, the NOP padding checkbox is hidden in both the Patcher and Fill Range dialogs.

[keypatch.py:880-896](), [keypatch.py:975-979](), [keypatch.py:1153-1156]()

### IDA Name Resolution Is Not Universal

`Keypatch_Asm.ida_resolve()` substitutes IDA symbol names with their numeric addresses before assembly. This is implemented only for: X86, ARM, ARM64, MIPS, PPC, and SPARC. Hexagon and SystemZ pass assembly text through without name resolution.

[keypatch.py:459-461]()

### PPC Little-Endian Is Not Supported

In `get_hardware_mode()`, when the CPU is identified as `ppc`, the endian mode is hardcoded to `KS_MODE_BIG_ENDIAN` with an explicit note that little-endian PPC is not supported.

[keypatch.py:378-380]()

### ARM Pre-UAL Conversion Is Partial

`fix_arm_ual()` only handles 6-character mnemonics. The project's own comment marks the list as non-exhaustive.

[keypatch.py:655-665]()

### Fill Range Saves Only One Comment

When Fill Range patches a range of addresses, it saves a single comment only at `addr_begin`. Comments on individual instructions within the filled range are not preserved. This is noted as an open question in the code:

[keypatch.py:957-960]()

---

## Architecture Test Coverage

The second item from the `TODO` file states:

> Some architectures such as X86, ARM & ARM64 are better tested than the rest. Need more tests for Hexagon, Mips, PPC, Sparc & SystemZ.

The following diagram maps coverage tiers to the Keystone constants and `arch_lists` entries used in the code.

**Diagram: Architecture Coverage Tiers**

```mermaid
graph TD
    subgraph "Well-Tested"
        X86_16["\"X86 16-bit\"\nKS_ARCH_X86 / KS_MODE_16"]
        X86_32["\"X86 32-bit\"\nKS_ARCH_X86 / KS_MODE_32"]
        X86_64["\"X86 64-bit\"\nKS_ARCH_X86 / KS_MODE_64"]
        ARM["\"ARM\"\nKS_ARCH_ARM / KS_MODE_ARM"]
        ARMTHUMB["\"ARM Thumb\"\nKS_ARCH_ARM / KS_MODE_THUMB"]
        ARM64["\"ARM64 (ARMV8)\"\nKS_ARCH_ARM64"]
    end

    subgraph "Need More Testing"
        HEX["\"Hexagon\"\nKS_ARCH_HEXAGON"]
        MIPS32["\"Mips32\"\nKS_ARCH_MIPS / KS_MODE_MIPS32"]
        MIPS64["\"Mips64\"\nKS_ARCH_MIPS / KS_MODE_MIPS64"]
        PPC32["\"PowerPC 32\"\nKS_ARCH_PPC / KS_MODE_PPC32"]
        PPC64["\"PowerPC 64\"\nKS_ARCH_PPC / KS_MODE_PPC64"]
        SPARC32["\"Sparc 32\"\nKS_ARCH_SPARC / KS_MODE_SPARC32"]
        SPARC64["\"Sparc 64\"\nKS_ARCH_SPARC / KS_MODE_SPARC64"]
        SYSTEMZ["\"SystemZ\"\nKS_ARCH_SYSTEMZ"]
    end
```

Sources: [TODO:5-7](), [keypatch.py:268-283]()

---

## Undo Mechanism Is Single-Level

The global `patch_info` list accumulates every patch, but `undo()` only pops and reverts the **most recent** entry. There is no multi-step undo. A TODO comment in the `undo()` handler suggests that disabling the Undo menu when the list is empty has not been implemented.

[keypatch.py:1804-1815]()

For the full design of the undo mechanism, see [3.4](#3.4).

---

## Open TODOs Summarized

The following table collects all open TODO annotations from the codebase in one place.

| Location | Description |
|---|---|
| [keypatch.py:427]() | `ida_resolve()` needs a better syntax parser for all architectures, not just the supported subset |
| [keypatch.py:657]() | `fix_arm_ual()` pre-UAL → UAL conversion is not an exhaustive list |
| [keypatch.py:726]() | `ADRP` with page-relative symbols (ARM64) is not handled by `fix_ida_syntax()` |
| [keypatch.py:958]() | `fill_code()` only saves the comment at `addr_begin`; per-instruction comment interleaving is unresolved |
| [keypatch.py:1808]() | The Undo menu is not disabled when `patch_info` is empty |
| [TODO:1-7]() | `fix_ida_syntax()` is incomplete; Hexagon, MIPS, PPC, Sparc, SystemZ need more test coverage |

---

## Diagram: Limitation Scope Mapped to Code

**Diagram: Where Each Limitation Lives in keypatch.py**

```mermaid
flowchart TD
    A["Keypatch_Asm.assemble()\nkeypatch.py:613"] --> B["fix_ida_syntax()\nkeypatch.py:630\nIncomplete IDA→KS conversion"]
    A --> C["fix_arm_ual()\nkeypatch.py:655\nPartial pre-UAL ARM fix"]

    D["Keypatch_Asm.patch_code()\nkeypatch.py:850"] --> E["NOP padding\nkeypatch.py:880\nX86 only"]

    F["Keypatch_Asm.fill_code()\nkeypatch.py:942"] --> G["Comment save\nkeypatch.py:957\nOnly addr_begin"]

    H["Keypatch_Asm.ida_resolve()\nkeypatch.py:428"] --> I["Name resolution\nkeypatch.py:460\nNot for Hexagon / SystemZ"]

    J["get_hardware_mode()\nkeypatch.py:311"] --> K["PPC endian\nkeypatch.py:379\nBig-endian only"]

    L["Keypatch_Plugin_t.undo()\nkeypatch.py:1805"] --> M["patch_info pop\nkeypatch.py:1815\nSingle-level only"]
```

Sources: [keypatch.py:311-395](), [keypatch.py:427-482](), [keypatch.py:630-751](), [keypatch.py:850-937](), [keypatch.py:942-1003](), [keypatch.py:1805-1815](), [TODO:1-7]()