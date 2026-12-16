<!-- source: DeepWiki mcp.deepwiki.com · repo jjyg/metasm · page 8 Graphical User Interface · fetched 2026-11-16 -->

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metasm/gui/dasm_main.rb](metasm/gui/dasm_main.rb)
- [metasm/gui/gtk.rb](metasm/gui/gtk.rb)
- [metasm/gui/win32.rb](metasm/gui/win32.rb)

</details>



## Purpose and Scope

The Metasm graphical user interface (GUI) layer provides a portable, cross-platform visualization and interaction suite built on top of the core disassembler and debugger subsystems. It abstracts native windowing toolkits (such as GTK, Win32, Qt, and X11) into a common widget hierarchy, enabling rich interactive exploration of binaries, control-flow graphs, live disassembly, and active processes. 

This page provides a high-level overview of the portable widget model, the disassembler frontend views, and the debugger interface. For deep technical details, see the respective child pages:
- [GUI Backends (GTK, Win32, Qt, X11)](#8.1)
- [Disassembler Views](#8.2) (including [Graph Layout Engine](#8.2.1))
- [Debugger GUI](#8.3)

---

## Architecture Overview

The GUI layer is organized around modular backend bindings and specialized widget containers. The core classes establish a uniform event handling and painting model (`DrawableWidget`), layout containers (`ContainerChoiceWidget`, `ContainerVBoxWidget`), and frontends tailored for reverse engineering (`DisasmWidget`) [metasm/gui/gtk.rb:71-150](), [metasm/gui/dasm_main.rb:29-61]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GUI Backend Selection"] --> B["Portable Widget Abstraction"]
        B --> C["Disassembler Frontend"]
        B --> D["Debugger Frontend"]
    end
    subgraph "CodeEntitySpace"
        E["Metasm::Gui::Win32Gui"] --> G["Metasm::Gui::DrawableWidget"]
        F["Gtk3 / Gtk::Notebook"] --> G
        G --> H["Metasm::Gui::DisasmWidget"]
        H --> I["Metasm::Gui::AsmListingWidget"]
        H --> J["Metasm::Gui::GraphViewWidget"]
        H --> K["Metasm::Gui::CdecompListingWidget"]
    end
    A -.-> E
    A -.-> F
    B -.-> G
    C -.-> H
    H -.-> I
    H -.-> J
    H -.-> K
```
*Sources: [metasm/gui/gtk.rb:7-150](), [metasm/gui/win32.rb:10-12](), [metasm/gui/dasm_main.rb:29-61]()*

---

## Portable Widget Abstraction and Backends

Metasm implements a custom widget abstraction layer in `metasm/gui/gtk.rb` and companion backend files to decouple application logic from window toolkit APIs. The base class `DrawableWidget` inherits from toolkit drawing areas (e.g., `Gtk::DrawingArea`) and manages input events, text cursors (`@caret_x`, `@caret_y`), word highlighting (`@hl_word`), and color themes (`ColorTheme`) [metasm/gui/gtk.rb:150-216](), [metasm/gui/dasm_main.rb:18-25]().

Containers like `ContainerChoiceWidget` subclass notebook widgets to manage multiple sub-views, showing only a single active pane while tracking focus and view indexes [metasm/gui/gtk.rb:71-111](). Backend selection scripts load the appropriate native bindings (such as Win32 API wrappers or GTK3) dynamically.

For details, see [GUI Backends (GTK, Win32, Qt, X11)](#8.1).

```mermaid
graph TD
    subgraph "WidgetHierarchy"
        CW["ContainerChoiceWidget"] --> DW["DrawableWidget"]
        VB["ContainerVBoxWidget"] --> DW
        DW --> LW["AsmListingWidget"]
        DW --> GW["GraphViewWidget"]
        DW --> HW["HexWidget"]
    end
    Sources: [metasm/gui/gtk.rb:71-150](), [metasm/gui/dasm_main.rb:53-58]()
```
*Sources: [metasm/gui/gtk.rb:71-150](), [metasm/gui/dasm_main.rb:53-58()*

---

Anita and developers interact with disassembly databases through `DisasmWidget`, which coordinates background disassembler execution loops and synchronizes views.

## Disassembler Views

The primary disassembler frontend is encapsulated in `DisasmWidget` (defined in `metasm/gui/dasm_main.rb`), which acts as a container choice widget holding multiple specialized sub-views [metasm/gui/dasm_main.rb:28-61](). These views include text listings, control-flow graphs, decompiled C-like output, raw opcodes, hex dumps, and structure layouts.

```mermaid
graph TD
    subgraph "DisassemblerFrontend"
        DW["DisasmWidget"] --> AL["AsmListingWidget"]
        DW --> GV["GraphViewWidget"]
        DW --> CV["CdecompListingWidget"]
        DW --> AO["AsmOpcodeWidget"]
        DW --> HW["HexWidget"]
        DW --> CO["CoverageWidget"]
        DW --> CS["CStructWidget"]
    end
    Sources: [metasm/gui/dasm_main.rb:29-60]()
```
*Sources: [metasm/gui/dasm_main.rb:29-60()*

Background disassembly runs asynchronously via idle callbacks (`start_disassemble_bg`), periodically updating the GUI state without blocking the event loop [metasm/gui/dasm_main.rb:80-100](). Navigation history (`@pos_history`, `@pos_history_redo`) tracks cross-references and address jumps [metasm/gui/dasm_main.rb:43-44]().

For details, see [Disassembler Views](#8.2) and [Graph Layout Engine](#8.2.1).

---

## Debugger GUI

The debugger interface provides live process visualization and control capabilities. Built around the emulator and OS debug backends (such as `PTrace` or Win32 debugging APIs), the debugger GUI displays registers, memory, call stacks, and disassembly synchronization during single-stepping and breakpoint execution.

Widgets in this layer handle interactive register modification, expression evaluation, and command console input, integrating live execution loops with the portable event system.

For details, see [Debugger GUI](#8.3).

---

