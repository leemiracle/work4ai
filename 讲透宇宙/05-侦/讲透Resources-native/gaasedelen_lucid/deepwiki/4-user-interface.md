<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lucid · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/ui/__init__.py](plugins/lucid/ui/__init__.py)
- [plugins/lucid/ui/explorer.py](plugins/lucid/ui/explorer.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the Lucid user interface layer, which implements a Model-View-Controller (MVC) pattern tailored for exploring Hex-Rays microcode `[plugins/lucid/ui/explorer.py:22-25]`. The interface bridges IDA Pro's native windowing system and Hex-Rays' decompilation internals, enabling interactive inspection of microcode maturity levels, cross-view cursor synchronization, and structural subtree visualizations.

As a parent page, this section outlines the core UI components and their relationships. For deep technical implementation details, refer to the respective child pages:
- [Microcode Explorer (MVC)](#4.1)
- [Pseudocode Synchronization and Highlighting](#4.2)
- [Sub-instruction Subtree Graph](#4.3)

---

## 4.1 Microcode Explorer (MVC)

The core interface of Lucid is structured around a traditional Model-View-Controller architecture designed for Qt (`PyQt5`), providing clean separation between application state, user gesture handling, and visual rendering widgets `[plugins/lucid/ui/explorer.py:22-25]`. 

The controller component, `MicrocodeExplorer`, manages user actions such as selecting functions, toggling view verbosity, switching microcode maturity levels, and activating specific tokens or block targets `[plugins/lucid/ui/explorer.py:27-154]`. The state is encapsulated within `MicrocodeExplorerModel`, which maintains renderable microcode text mappings (`MicrocodeText`) across all available maturity levels (`MMAT_*`) for the active function `[plugins/lucid/ui/explorer.py:156-178]`. 

For details on the widget hierarchy, view layers, and popup filtering, see [Microcode Explorer (MVC)](#4.1).

```mermaid
graph TD
    User["User Gesture"] -->|Interacts| Controller["MicrocodeExplorer\nplugins/lucid/ui/explorer.py"]
    Controller -->|Updates State| Model["MicrocodeExplorerModel\nplugins/lucid/ui/explorer.py"]
    Model -->|Notifies| View["MicrocodeExplorerView\nplugins/lucid/ui/explorer.py"]
    Controller -->|Spawns Subtree| Subtree["MicroSubtreeView\nplugins/lucid/ui/subtree.py"]
    Controller -->|Toggles Sync| Sync["MicroCursorHighlight\nplugins/lucid/ui/sync.py"]

    style Controller fill:#fff,stroke:#000,stroke-width:2px
    style Model fill:#fff,stroke:#000,stroke-width:2px
    style View fill:#fff,stroke:#000,stroke-width:2px
    style Subtree fill:#fff,stroke:#000,stroke-width:2px
    style Sync fill:#fff,stroke:#000,stroke-width:2px
```
Sources: `[plugins/lucid/ui/explorer.py:27-183]()`

---

## 4.2 Pseudocode Synchronization and Highlighting

To maintain context between standard IDA pseudocode windows and the Microcode Explorer, Lucid implements bi-directional cursor synchronization. The controller exposes methods like `set_highlight_mutual()` to hook or unhook synchronization listeners (`MicroCursorHighlight`), ensuring that selecting an address or instruction in one view highlights corresponding items in the other `[plugins/lucid/ui/explorer.py:67-76]`.

This synchronization relies on cached view data (`vdui`), line-to-effective-address (`line-to-ea`) maps, and custom UI hooks that translate render lines and token coordinates across different representations.

For details on caching mechanisms, hook management, and rendering translation, see [Pseudocode Synchronization and Highlighting](#4.2).

```mermaid
graph TD
    IDA["IDA Pseudocode Window"] -->|UIHooks / HxeHooks| Sync["MicroCursorHighlight\nplugins/lucid/ui/sync.py"]
    Sync -->|Translates Address| Explorer["MicrocodeExplorer\nplugins/lucid/ui/explorer.py"]
    Explorer -->|Selects Token| Model["MicrocodeExplorerModel\nplugins/lucid/ui/explorer.py"]

    style IDA fill:#fff,stroke:#000,stroke-width:2px
    style Sync fill:#fff,stroke:#000,stroke-width:2px
    style Explorer fill:#fff,stroke:#000,stroke-width:2px
    style Model fill:#fff,stroke:#000,stroke-width:2px
```
Sources: `[plugins/lucid/ui/explorer.py:12-16]`, `[plugins/lucid/ui/explorer.py:67-76]()`

---

## 4.3 Sub-instruction Subtree Graph

When inspecting complex microcode expressions, users can pivot from flat text views into a hierarchical graph representation of nested microinstructions and operands. The `show_subtree()` method instantiates a `MicroSubtreeView` targeted at a specific instruction token (`insn_token.insn`) `[plugins/lucid/ui/explorer.py:51-57]`.

This graph viewer leverages IDA's graph widget APIs to render tree nodes representing sub-instructions, simplifying the visual analysis of deeply nested operands and register manipulations.

For details on node construction, graph layout management, and invocation workflows, see [Sub-instruction Subtree Graph](#4.3).

```mermaid
graph TD
    Token["MicroInstructionToken\nplugins/lucid/microtext.py"] -->|Passes insn| Explorer["MicrocodeExplorer.show_subtree\nplugins/lucid/ui/explorer.py"]
    Explorer -->|Instantiates| SubtreeView["MicroSubtreeView\nplugins/lucid/ui/subtree.py"]
    SubtreeView -->|Renders Graph| GraphViewer["ida_graph.get_graph_viewer\nplugins/lucid/ui/explorer.py"]

    style Token fill:#fff,stroke:#000,stroke-width:2px
    style Explorer fill:#fff,stroke:#000,stroke-width:2px
    style SubtreeView fill:#fff,stroke:#000,stroke-width:2px
    style GraphViewer fill:#fff,stroke:#000,stroke-width:2px
```
Sources: `[plugins/lucid/ui/explorer.py:51-62]()`

---

