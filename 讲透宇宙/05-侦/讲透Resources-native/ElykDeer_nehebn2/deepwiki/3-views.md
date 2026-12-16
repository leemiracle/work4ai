<!-- source: DeepWiki mcp.deepwiki.com · repo ElykDeer/nehebn2 · page 3 Views · fetched 2026-11-16 -->

# Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/views/CFGView.py](components/views/CFGView.py)
- [components/views/HexView.py](components/views/HexView.py)
- [components/views/LeftSideBar.py](components/views/LeftSideBar.py)
- [components/views/LinearView.py](components/views/LinearView.py)

</details>



The view layer under `components/views/` forms the visual core of Nehebn2, rendering binary data, disassembly, control flow graphs, and auxiliary navigation panes using Python's `curses` library and Binary Ninja's headless API. 

Each view manages its own `curses` pads, focus states, and input handlers, allowing seamless switching between different analytical perspectives of the loaded binary (`BinaryView`). The interface supports both isolated focus and dual-focus modes where sidebar metadata and main views operate concurrently.

For detailed documentation on specific views, refer to the child pages:
- [Linear Disassembly View](#3.1)
- [Hex View](#3.2)
- [CFG View](#3.3)
- [Left Side Bar: Function List and XREFs](#3.4)

---

## View Layer Architecture

The view layer is structured around modular screen components instantiated by the active context (`BinaryNinjaContext`). Every view integrates with a shared `LeftSideBar` for function navigation and cross-reference inspection while maintaining its own primary display buffer (`curses.newpad`).

```mermaid
graph TD
    BinaryNinjaContext["BinaryNinjaContext"] --> LinearView["LinearView\ncomponents/views/LinearView.py"]
    BinaryNinjaContext --> HexView["HexView\ncomponents/views/HexView.py"]
    BinaryNinjaContext --> CFGView["CFGView\ncomponents/views/CFGView.py"]
    LinearView --> LeftSideBar["LeftSideBar\ncomponents/views/LeftSideBar.py"]
    HexView --> LeftSideBar
    CFGView --> LeftSideBar
```
*Diagram 1: View Layer Component Hierarchy.*

Sources: `components/views/LinearView.py:7-23`(), `components/views/HexView.py:6-16`(), `components/views/CFGView.py:7-19`(), `components/views/LeftSideBar.py:6-15`()

---

## Focus and Input Routing Model

Views implement a multi-region focus model (`Focus` enums) that routes user input and renders visual borders (or highlighted borders like `#`) depending on whether the user is interacting with the main viewing area, the function list, or cross-references. When `BinaryNinjaContextDualFocus` is enabled in settings, inputs are broadcast to both the primary view and the function list simultaneously [components/views/LinearView.py:100-108](), [components/views/CFGView.py:33-41]().

```mermaid
graph TD
    UserKey[Key Input] --> ViewParse["parseInput(key)\ncomponents/views/LinearView.py"]
    ViewParse --> DualCheck{BinaryNinjaContextDualFocus}
    DualCheck -->|True| DualRoute[Dispatch to Main & LeftSideBar]
    DualCheck -->|False| FocusCheck{Focus State}
    FocusCheck -->|MAIN| MainRoute[parseInput_main]
    FocusCheck -->|FUNC| FuncRoute[parseInput_functionList]
    FocusCheck -->|XREF| XrefRoute[parseInput_xrefs]
```
*Diagram 2: Input Routing and Focus Control Flow.*

Sources: `components/views/LinearView.py:91-109`(), `components/views/CFGView.py:24-42`()

---

## Sub-Views Overview

### 3.1 Linear Disassembly View
Managed by the `LinearView` class [components/views/LinearView.py:7-138](), this view interfaces directly with Binary Ninja's linear disassembly APIs (`get_next_linear_disassembly_lines`, `get_previous_linear_disassembly_lines`) to render instructions, manage offsets (`posOffset`, `cursorOffset`, `realOffset`), and highlight the active cursor. For full details, see [Linear Disassembly View](#3.1).

Sources: `components/views/LinearView.py:7-139`()

### 3.2 Hex View
Implemented by the `HexView` class [components/views/HexView.py:6-146](), the hex editor uses `BinaryReader` to load memory lines, formats hex and ASCII representations, handles sparse sections, provides a nibble-precise cursor (0.5 steps), and allows direct byte patching via `bv.write`. For full details, see [Hex View](#3.2).

Sources: `components/views/HexView.py:6-147`()

### 3.3 CFG View
Represented by the `CFGView` class [components/views/CFGView.py:7-62](), this acts as a placeholder control-flow graph view supporting focus switching between main, function list, and XREF panes, complete with border rendering logic. For full details, see [CFG View](#3.3).

Sources: `components/views/CFGView.py:7-62`()

### 3.4 Left Side Bar
Shared across views via the `LeftSideBar` class [components/views/LeftSideBar.py:6-110](), it provides function list navigation, selection tracking, and code cross-reference lookups using `bv.get_code_refs`. For full details, see [Left Side Bar: Function List and XREFs](#3.4).

Sources: `components/views/LeftSideBar.py:6-110`()

---

