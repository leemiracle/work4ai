<!-- source: DeepWiki mcp.deepwiki.com · repo ElykDeer/nehebn2 · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/BinaryNinjaContext.py](components/BinaryNinjaContext.py)
- [components/ProgramState.py](components/ProgramState.py)
- [components/views/HexView.py](components/views/HexView.py)
- [components/views/LeftSideBar.py](components/views/LeftSideBar.py)
- [settings.json](settings.json)

</details>



## Purpose and Scope
This page defines core project terms, classes, data structures, and state variables used throughout the `nehebn2` codebase. It serves as a technical reference linking high-level conceptual terms to their exact implementations in Python modules.

---

## Term Definitions and Code Mapping

| Term / Concept | Description | Code Entity / File Pointer |
| :--- | :--- | :--- |
| **N2** | Abbreviation for Nehebn2 (NEarlyHEadlessBinaryNinja2), a curses-based TUI front-end for Binary Ninja's headless API. | `nehebn2.py` |
| **bv / BinaryView** | The underlying Binary Ninja `BinaryView` object representing the loaded binary file, used for reading, writing, and analysis. | `components/BinaryNinjaContext.py:35` |
| **bnc** | Shorthand variable name referring to an instance of `BinaryNinjaContext`, which manages views, popups, and the active binary session. | `components/BinaryNinjaContext.py:20` |
| **ProgramState** | Global state machine class that handles curses initialization, global settings, shutdown hooks, and active context delegation. | `components/ProgramState.py:7` |
| **Context** | Abstract UI state interface (e.g., `MainMenuContext`, `BinaryNinjaContext`) that processes input events and renders screens. | `components/ProgramState.py:20-22` |
| **Pad** | A curses window object created via `curses.newpad()` that can be larger than the physical screen, used for rendering scrollable views and popups. | `components/BinaryNinjaContext.py:38-41` |
| **Focus** | Enumerated target within a composite view (such as `LeftSideBar.Focus.FUNC` or `LeftSideBar.Focus.XREF`) determining where keyboard events are routed. | `components/views/LeftSideBar.py:7-10` |
| **Dual Focus** | Configuration option (`BinaryNinjaContextDualFocus`) allowing multiple sidebar panes to share active focus characteristics simultaneously. | `settings.json:6` |
| **posOffset / cursorOffset** | Offset variables tracking rendering position and line selections within disassembly and hex views. | `components/BinaryNinjaContext.py:146-149` |
| **hexCursor nibble** | Floating-point cursor representation in `HexView` where whole numbers represent bytes and `.5` fractional increments target individual nibbles (4 bits) for patching. | `components/views/HexView.py:61-75` |
| **DisassemblySettings** | Binary Ninja configuration object passed to linear disassembly generation to control display options. | `components/BinaryNinjaContext.py:44` |
| **XREFs** | Cross-references retrieved via Binary Ninja's `bv.get_code_refs()` API, displayed in the sidebar xrefs panel. | `components/views/LeftSideBar.py:54` |
| **AnalysisState** | State indicating background analysis progress of the loaded binary view within Binary Ninja. | Binary Ninja Headless API |

Sources: `components/BinaryNinjaContext.py`, `components/ProgramState.py`, `components/views/HexView.py`, `components/views/LeftSideBar.py`, `settings.json`

---

## Architecture to Code Mapping Diagram

The following diagram bridges the natural language concepts of Nehebn2's state management to their respective code definitions.

```mermaid
graph TD
    PS["ProgramState\ncomponents/ProgramState.py:7"] --> MMC["MainMenuContext\ncomponents/MainMenuContext.py"]
    PS --> BNC["BinaryNinjaContext\ncomponents/BinaryNinjaContext.py:20"]
    
    BNC --> LV["LinearView\ncomponents/views/LinearView.py"]
    BNC --> HV["HexView\ncomponents/views/HexView.py:6"]
    BNC --> CFG["CFGView\ncomponents/views/CFGView.py"]
    BNC --> LSB["LeftSideBar\ncomponents/views/LeftSideBar.py:6"]

    LSB --> F_FUNC["Focus.FUNC\ncomponents/views/LeftSideBar.py:8"]
    LSB --> F_XREF["Focus.XREF\ncomponents/views/LeftSideBar.py:9"]
    
    BNC --> P_GOTO["Popup.GOTO\ncomponents/BinaryNinjaContext.py:30"]
    BNC --> DS["DisassemblySettings\ncomponents/BinaryNinjaContext.py:44"]
```

Sources: `components/ProgramState.py`, `components/BinaryNinjaContext.py`, `components/views/LeftSideBar.py`, `components/views/HexView.py`

---

## Input Processing and State Flow

This sequence illustrates how global keybindings and context-specific inputs flow through `ProgramState` and down to active contexts and views.

```mermaid
sequenceDiagram
    participant User as User Input (curses)
    participant PS as ProgramState<br/>components/ProgramState.py
    participant CXT as Context<br/>(MainMenu / BinaryNinjaContext)
    participant View as ActiveView<br/>(HexView / LinearView)

    User->>PS: parseInput(key)
    alt key == Key_Shutdown
        PS->>PS: shutdown()
    else Context Input
        PS->>CXT: parseInput(key)
        alt Popup Active (e.g. GOTO)
            CXT->>CXT: parseInput_popup_goto(key)
        else View Active
            CXT->>View: parseInput(key)
            View->>View: Update pos / hexCursor / offsets
        end
    end
```

Sources: `components/ProgramState.py`, `components/BinaryNinjaContext.py`, `components/views/HexView.py`