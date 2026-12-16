<!-- source: DeepWiki mcp.deepwiki.com · repo patois/genmc · page 3 Viewers and UI · fetched 2026-11-16 -->

# Viewers and UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the user interface components and viewer widgets utilized in `genmc` to present Hex-Rays microcode representations (`[genmc.py:1-3]()`). The UI subsystem centers around custom IDA viewers and graph-viewers that display textual microcode listings, control flow graphs (CFGs), and hierarchical instruction operand trees.

For deep technical details, refer to the child pages:
- [microcode_viewer_t (Text Viewer)](#3.1)
- [microcode_graphviewer_t (CFG Graph)](#3.2)
- [microcode_insnviewer_t (Instruction Tree)](#3.3)
- [Window Docking and Layout](#3.4)

```mermaid
graph TD
    U["User Interface & Viewers"] --> V31["microcode_viewer_t (Text)"]
    U --> V32["microcode_graphviewer_t (CFG)"]
    U --> V33["microcode_insnviewer_t (Tree)"]
    U --> V34["Window Docking & Layout"]
```
*Figure 3.1: Overview of Viewers and UI Subsystem Components*

Sources: `[genmc.py:1-3]()`

---

## 3.1 microcode_viewer_t (Text Viewer)
The textual viewer provides a formatted, scrollable listing of microcode instructions generated for a function. It acts as the primary interactive hub, inheriting from IDA's custom viewer infrastructure. It implements event handlers such as `OnKeydown` to intercept user hotkeys (e.g., `g` and `i`) which trigger navigation or spawn specialized graph viewers based on the current cursor position and line parsing logic.

For detailed information on the text viewer implementation, hotkeys, and line parsing, see [microcode_viewer_t (Text Viewer)](#3.1).

Sources: `[genmc.py:1-124]()`

---

## 3.2 microcode_graphviewer_t (CFG Graph)
The control flow graph viewer (`microcode_graphviewer_t`) visualizes basic blocks and control flow edges across the microcode block array (`mba`) (`[genmc.py:182-196]()`). It parses block comments, sets microcode flags (`hr.MBA_SHORT`), and builds graph structures using successor sets (`mblock.succset`) specifically for early maturity levels like `MMAT_GENERATED` or `MMAT_PREOPTIMIZED` (`[genmc.py:182-196]()`).

For detailed information on block comment parsing and CFG graph construction, see [microcode_graphviewer_t (CFG Graph)](#3.2).

Sources: `[genmc.py:182-196]()`

---

## 3.3 microcode_insnviewer_t (Instruction Tree)
The instruction tree viewer (`microcode_insnviewer_t`) inherits from `ida_graph.GraphViewer` and displays an individual microinstruction (`minsn`) alongside its operand tree (`mop`) (`[genmc.py:126-180]()`). Through recursive helper methods like `_insert_minsn` and `_insert_mop`, it walks through operand categories (`mop_d`, `mop_f`, `mop_a`, `mop_p`) to map out data dependencies and argument lists into graphical nodes and edges (`[genmc.py:140-172]()`).

```mermaid
graph TD
    Viewer["microcode_insnviewer_t"] --> Insn["_insert_minsn(minsn)"]
    Insn --> Op["_insert_mop(mop, parent)"]
    Op --> MopD["mop_d (Result)"]
    Op --> MopF["mop_f (Arguments)"]
    Op --> MopA["mop_a (Address)"]
    Op --> MopP["mop_pair (Pair)"]
```
*Figure 3.2: Instruction Tree Viewer Code Entity Mapping*

For detailed information on recursive operand tree traversal, see [microcode_insnviewer_t (Instruction Tree)](#3.3).

Sources: `[genmc.py:126-180]()`

---

## 3.4 Window Docking and Layout
Window management handles the spatial arrangement and docking behavior of multiple viewer widgets on the IDA desktop. This includes layout helper functions such as `_fit_graph`, `_dock_widgets`, and `set_dock_pos`, as well as modifier key integration (such as checking for the `Shift` modifier) to enable floating windows instead of docked tabs.

For detailed information on window docking, layout adjustment, and floating windows, see [Window Docking and Layout](#3.4).

Sources: `[genmc.py:1-196]()`

---

