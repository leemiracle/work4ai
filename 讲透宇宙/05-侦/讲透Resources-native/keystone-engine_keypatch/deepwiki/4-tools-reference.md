<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keypatch · page 4 Tools Reference · fetched 2026-11-16 -->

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

