<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keypatch · page 3 Architecture · fetched 2026-11-16 -->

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

