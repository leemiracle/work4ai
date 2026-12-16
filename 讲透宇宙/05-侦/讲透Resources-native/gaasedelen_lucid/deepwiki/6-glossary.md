<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lucid · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/core.py](plugins/lucid/core.py)
- [plugins/lucid/microtext.py](plugins/lucid/microtext.py)
- [plugins/lucid/text.py](plugins/lucid/text.py)
- [plugins/lucid/ui/explorer.py](plugins/lucid/ui/explorer.py)
- [plugins/lucid/util/hexrays.py](plugins/lucid/util/hexrays.py)

</details>



## Purpose and Scope

This page provides formal definitions and code pointers for key microcode, IDA Pro, and Lucid-specific terms used throughout the codebase. It bridges natural language descriptions of architectural concepts with their exact Python and C++ counterparts in the Hex-Rays SDK and Lucid plugin implementation.

---

## Core Microcode and IDA Entities

This section maps low-level Hex-Rays SDK structures and IDA concepts to their Python wrappers and usage inside Lucid.

### mba_t
* **Definition**: Microcode Block Array. A Hex-Rays SDK structure representing the collection of basic blocks (`mblock_t`) that comprise a decompiled function's microcode at a specific maturity level.
* **Code Reference**: Retrieved via `get_microcode()` in `[plugins/lucid/util/hexrays.py:10-22]`. Stored within the model dictionary per maturity level in `[plugins/lucid/ui/explorer.py:165-183]()`.

### mblock_t
* **Definition**: Microcode Block. A basic block inside an `mba_t` containing a linear sequence of microcode instructions (`minsn_t`), alongside control flow edge and use/def data flow information.
* **Code Reference**: Wrapped and printed via block header tokens and text classes in `[plugins/lucid/microtext.py:46-77]()`.

### minsn_t
* **Definition**: Microcode Instruction. A single microcode operation (such as `m_mov`, `m_add`, `m_call`) possessing up to three operands (`l`, `r`, `d`) and an effective address (`ea`).
* **Code Reference**: Wrapped by `MicroInstructionToken` in `[plugins/lucid/microtext.py:156-181]()`.

### mop_t
* **Definition**: Microcode Operand. Represents an operand of a `minsn_t`, which can be a register, immediate constant, local stack variable, nested instruction (`mop_s`), or operand pair (`mop_p`).
* **Code Reference**: Wrapped by `MicroOperandToken` in `[plugins/lucid/microtext.py:92-150]()`.

### mmat / Maturity
* **Definition**: Microcode Maturity. Represents the optimization and transformation phase of the microcode (e.g., `MMAT_ZERO`, `MMAT_LVN`, `MMAT_GLVN`, `MMAT_OPTIM`). Higher maturity levels reflect more advanced optimization passes.
* **Code Reference**: Enumerated via `MMAT` in `[plugins/lucid/util/hexrays.py:51-51]()` and queried using `get_mmat_levels()` in `[plugins/lucid/util/hexrays.py:96-101]()`.

### vdui
* **Definition**: View Decompiler User Interface (`vdui_t`). An active Hex-Rays pseudocode window state object providing access to ctree items, cursor coordinates, and UI widget handles.
* **Code Reference**: Discovered and inspected through `get_all_vdui()` in `[plugins/lucid/util/hexrays.py:24-45]()`.

### citem
* **Definition**: C-Tree Item (`citem_t`). A node in the high-level decompiler C-tree (expressions, statements) which can be mapped to decompilation lines via hidden anchor tokens.
* **Code Reference**: Mapped from line numbers using `map_line2citem()` in `[plugins/lucid/util/hexrays.py:117-145]()`.

### ea
* **Definition**: Effective Address. A memory address representing a function entry point, instruction, or data reference within the IDA database.
* **Code Reference**: Accessed across UI actions via `ida_kernwin.get_screen_ea()` in `[plugins/lucid/core.py:103-106]()`.

### BADADDR
* **Definition**: Bad Address. A constant representing an invalid or uninitialized memory address (`0xFFFFFFFFFFFFFFFF` or `0xFFFFFFFF`).
* **Code Reference**: Initialized as the default address state on `TextCell` in `[plugins/lucid/text.py:26-32]()`.

Sources: `[plugins/lucid/core.py:103-106]`, `[plugins/lucid/microtext.py:46-181]`, `[plugins/lucid/text.py:26-32]`, `[plugins/lucid/ui/explorer.py:165-183]`, `[plugins/lucid/util/hexrays.py:10-101]`.

---

## Lucid Architecture and Rendering Entities

This section details Lucid's custom text abstraction, MVC layout, and lifecycle hooks.

### mtext
* **Definition**: Microcode Text. A structured text rendering container (`MicrocodeText`) that translates raw `mba_t` basic blocks and instructions into hierarchical text cells and tokens for interactive display.
* **Code Reference**: Defined and generated across basic blocks in `[plugins/lucid/microtext.py]()` and managed within `MicrocodeExplorerModel` in `[plugins/lucid/ui/explorer.py:165-183]()`.

### ViewCursor
* **Definition**: View Cursor state. Model tracking structure storing the active line number, horizontal offset (`x`), and relative vertical scroll position (`y`) for each maturity level independently.
* **Code Reference**: Maintained inside `MicrocodeExplorerModel` in `[plugins/lucid/ui/explorer.py:180-183]()`.

### Tagged Text
* **Definition**: IDA-formatted text strings embedded with color control bytes (`ida_lines.COLOR_*`) used to render syntax-highlighted blocks, prefixes, and comments.
* **Code Reference**: Produced using `tag_text()` helpers in `[plugins/lucid/microtext.py:65-74]()` and `[plugins/lucid/text.py:26-28]()`.

### Use/Def Lists
* **Definition**: Data flow annotations showing register and variable usage (`use`) and definitions (`def`) associated with basic blocks and instructions.
* **Code Reference**: Rendered through specialized block header lines in `[plugins/lucid/microtext.py:37-57]()`.

### MicrocodeExplorer
* **Definition**: The Model-View-Controller (MVC) controller component hosting the primary Microcode Explorer window, coordinating view switching, user gestures, and model synchronization.
* **Code Reference**: Defined as `MicrocodeExplorer` class in `[plugins/lucid/ui/explorer.py:27-41]()`.

### MicroCursorHighlight
* **Definition**: Synchronization component responsible for tracking cursor movements across the IDA decompiler view and Lucid explorer view, highlighting matching address expressions.
* **Code Reference**: Enabled on the explorer view via `self.view._code_sync.enable_sync(True)` in `[plugins/lucid/ui/explorer.py:40-40]()`.

### defer_load
* **Definition**: Startup initialization flag that delays plugin core registration until IDA's `ready_to_run` UI hook fires, ensuring all other decompiler plugins are fully loaded first.
* **Code Reference**: Implemented in `LucidCore.__init__` in `[plugins/lucid/core.py:27-46]()`.

### PLUGIN_ENTRY
* **Definition**: The C/Python plugin entry point standard export required by IDA Pro to load and instantiate the plugin module.
* **Code Reference**: Managed at the plugin stub boundary in `[plugins/lucid/core.py:20-50]()`.

Sources: `[plugins/lucid/core.py:20-50]`, `[plugins/lucid/microtext.py:37-74]`, `[plugins/lucid/text.py:26-28]`, `[plugins/lucid/ui/explorer.py:27-41]`, `[plugins/lucid/ui/explorer.py:165-183]`.

---

## Architectural Mapping Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Microcode SDK)

```mermaid
graph TD
    A["Microcode Function Array (mba_t)"] -->|contains| B["Microcode Basic Block (mblock_t)"]
    B -->|contains sequence| C["Microcode Instruction (minsn_t)"]
    C -->|has operands| D["Microcode Operand (mop_t)"]
    
    sub>Hex-Rays SDK C++ Structures]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
Sources: `[plugins/lucid/util/hexrays.py:10-22]`, `[plugins/lucid/microtext.py:46-181]`

### Diagram 2: UI & Text Model Architecture Mapping

```mermaid
graph TD
    E["Microcode Explorer Controller (MicrocodeExplorer)"] --> F["Explorer Model (MicrocodeExplorerModel)"]
    F -->|manages| G["Microcode Text Model (MicrocodeText)"]
    G -->|comprises| H["Text Line (TextLine / BlockHeaderLine)"]
    H -->|contains tokens| I["Text Token (MicroInstructionToken / MicroOperandToken / AddressToken)"]
    
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
Sources: `[plugins/lucid/microtext.py:46-192]`, `[plugins/lucid/text.py:18-204]`, `[plugins/lucid/ui/explorer.py:27-183]`