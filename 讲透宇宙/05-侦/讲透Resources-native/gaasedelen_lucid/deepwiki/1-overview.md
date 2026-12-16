<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lucid · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/lucid/core.py](plugins/lucid/core.py)
- [screenshots/lucid_demo.gif](screenshots/lucid_demo.gif)
- [screenshots/lucid_title_card.png](screenshots/lucid_title_card.png)

</details>



## Purpose and Scope

Lucid is a developer-oriented plugin for [IDA Pro](https://www.hex-rays.com/products/ida/) designed to provide an interactive environment for exploring Hex-Rays microcode transformations across the decompiler pipeline [README.md:1-10](). Written as a portable Python plugin with zero third-party dependencies, Lucid operates on IDA Pro 7.5+ and bridges raw decompiler structures (`mba_t`, `mblock_t`, `minsn_t`, `mop_t`) with a visual user interface [README.md:19-21](). 

This parent page provides a high-level summary of Lucid's architecture, core components, and features. For specific implementation details, refer to the child pages:
- Installation and Usage: See [Installation and Usage](#1.1) for platform requirements, directory setup, and context actions.
- Repository Layout and Licensing: See [Repository Layout and Licensing](#1.2) for workspace organization and licensing terms.

Sources: [`README.md:1-21`]()

---

## High-Level Architecture

The plugin is structured around a central controller class, `LucidCore`, which manages initialization, unloads, UI hooks, and IDA action registrations [plugins/lucid/core.py:20-94](). Lucid defers its initial loading phase using IDA's `UI_Hooks.ready_to_run` callback to ensure the decompiler environment is fully initialized [plugins/lucid/core.py:27-46](). 

The following diagram illustrates the relationship between IDA's lifecycle hooks, core classes, and user-facing components:

```mermaid
graph TD
    subgraph IDAEnvironment["IDA Pro Runtime"]
        IDA_UI[UI_Hooks] -->|ready_to_run| LucidCoreInit[LucidCore.load]
        HXE_Hooks[Hexrays_Hooks] -->|populating_popup| PopupAttach[_hxe_popuplating_popup]
    end

    subgraph LucidCoreModule["lucid/core.py"]
        LucidCoreInit -->|checks| HexCheck[hexrays_available]
        HexCheck -->|registers| ActionReg[_init_action_view_microcode]
        ActionReg -->|instantiates| CtxEntry[IDACtxEntry]
    end

    subgraph LucidUI["lucid/ui/explorer.py"]
        CtxEntry -->|triggers| MicroExplorer[MicrocodeExplorer]
        MicroExplorer -->|manages state| ExplorerModel[MicrocodeExplorerModel]
        MicroExplorer -->|renders view| ExplorerView[MicrocodeExplorerView]
    end
```
Sources: [`plugins/lucid/core.py:20-190`]()

---

## Core Feature Tour

Lucid exposes several distinct features for analyzing microcode at multiple levels of abstraction:

1. **Microcode Layer Traversal**: Allows developers to scroll or step through different maturity levels of microcode (`MMAT_*`) while keeping the selected instruction context synchronized [README.md:41-50]().
2. **Sub-instruction Granularity**: Maps cursor positions down to individual operands and sub-instructions. If an optimized instruction is removed in a subsequent maturity level, Lucid applies a visual indicator (shifting from green to red text representation) to denote loss of direct mapping [README.md:51-60]().
3. **Sub-instruction Trees**: Provides a dedicated graph view for inspecting nested microcode structures and operands by launching a subtree visualization via context menu actions [README.md:61-70]().

The pipeline data flow from Hex-Rays internal structures to Lucid's view components is mapped below:

```mermaid
graph LR
    subgraph HexRaysStructures["Hex-Rays Ctypes / API"]
        MBA[mba_t] --> MBlock[mblock_t]
        MBlock --> MIns[minsn_t]
        MIns --> MOp[mop_t]
    end

    subgraph LucidTextModel["lucid/microtext.py & text.py"]
        MOp --> MicroText[MicrocodeText]
        MicroText --> TLine[TextLine]
        TLine --> TCell[TextCell]
    end

    subgraph LucidViews["lucid/ui/"]
        TCell --> ViewWidget[MicrocodeView]
        ViewWidget --> LayerWidget[LayerListWidget]
    end
```
Sources: [`README.md:41-70`]()

---

## Child Pages

For detailed instructions and repository organization, please consult the child pages:
- [Installation and Usage](#1.1) — Covers user directory setup, shortcut bindings (`Ctrl-Shift-M`), context menu hooks (`View microcode` and `View subtree`), and platform considerations [README.md:19-37]().
- [Repository Layout and Licensing](#1.2) — Covers the directory structure (`plugins/lucid/`, `ui/`, `util/`), `.gitignore` conventions, and the MIT license model.

Sources: [`README.md:19-70`]()

---

