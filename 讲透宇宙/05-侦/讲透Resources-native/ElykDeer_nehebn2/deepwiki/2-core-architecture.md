<!-- source: DeepWiki mcp.deepwiki.com · repo ElykDeer/nehebn2 · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/BinaryNinjaContext.py](components/BinaryNinjaContext.py)
- [components/ProgramState.py](components/ProgramState.py)
- [components/__init__.py](components/__init__.py)

</details>



Nehebn2 employs a hierarchical state-machine and context-driven architecture to manage the curses user interface, input routing, and Binary Ninja views. At the apex of this design is `ProgramState`, which manages global application lifecycle settings and delegates execution to an active context (`MainMenuContext` or `BinaryNinjaContext`). Contexts, in turn, manage specialized views and render using curses pad primitives.

For detailed information on specific components, see the child pages:
- ProgramState and Context Switching ([ProgramState and Context Switching](#2.1))
- Main Menu Context ([Main Menu Context](#2.2))
- Binary Ninja Context ([Binary Ninja Context](#2.3))

## Context and Ownership Hierarchy

The core architecture separates concerns by delegating state and rendering down a strict hierarchy: `ProgramState` owns a single active context (`MainMenuContext` or `BinaryNinjaContext`), which owns views (`LinearView`, `HexView`, `CFGView`), which manipulate underlying curses pads (`curses.newpad`). 

```mermaid
graph TD
    PS["ProgramState (components/ProgramState.py:7)"] --> MMC["MainMenuContext"]
    PS --> BNC["BinaryNinjaContext (components/BinaryNinjaContext.py:20)"]
    BNC --> LV["LinearView (components/BinaryNinjaContext.py:53)"]
    BNC --> HV["HexView"]
    BNC --> CFGV["CFGView"]
    BNC --> Pads["Curses Pads (alertsScreen, logScreen, etc.)"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Ownership hierarchy bridging application state to specific codebase classes.*

Sources: `components/ProgramState.py:7-23`, `components/BinaryNinjaContext.py:20-54`

## ProgramState and Context Switching

`ProgramState` initializes the curses environment, configures non-blocking input mode via `screen.nodelay(True)`, and holds references to the global settings instance (`SettingsModule`) [components/ProgramState.py:10-17]. Depending on whether a `BinaryView` (`bv`) is provided at startup, `ProgramState` instantiates either a `MainMenuContext` or a `BinaryNinjaContext` [components/ProgramState.py:19-22].

Input events and render calls are intercepted by `ProgramState` and forwarded to the active context after processing global keybindings like `Key_Shutdown` [components/ProgramState.py:27-36]. 

For a complete breakdown of initialization sequences, global keybindings, and shutdown logic, see [ProgramState and Context Switching](#2.1).

Sources: `components/ProgramState.py:7-40`

## Main Menu Context

When launched without a pre-loaded binary, Nehebn2 instantiates `MainMenuContext`. This context manages startup workflows, including file path input buffers, options navigation, logo rendering via ASCII/pyfiglet assets, and asynchronous polling of binary loading and analysis tasks before handing execution over to the analysis phase.

For details on menu states, file loading, and analysis polling, see [Main Menu Context](#2.2).

Sources: `components/ProgramState.py:19-20`, `components/__init__.py:3`

## Binary Ninja Context and View Dispatching

Once a binary is active, `BinaryNinjaContext` serves as the primary UI controller and view dispatcher. It maintains the global cursor position `pos` within the `BinaryView` (`bv`), handles global popups such as the `GOTO` dialog, and delegates view-specific rendering and input handling to active views.

```mermaid
graph LR
    Input["screen input"] --> PS["ProgramState.parseInput() (components/ProgramState.py:27)"]
    PS --> CheckGlobal{"Key_Shutdown?"}
    CheckGlobal -- Yes --> Shutdown["ProgramState.shutdown()"]
    CheckGlobal -- No --> BNCInput["BinaryNinjaContext.parseInput() (components/BinaryNinjaContext.py:103)"]
    BNCInput --> CheckPopup{"Popup Active?"}
    CheckPopup -- GOTO --> GotoHandler["parseInput_popup_goto() (components/BinaryNinjaContext.py:55)"]
    CheckPopup -- NONE --> ViewHandler["currentView.parseInput()"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Input routing flow from `ProgramState` through `BinaryNinjaContext` to specific handlers.*

`BinaryNinjaContext` defines enums for distinct UI modes (`View.LINEAR`, `View.HEX`, `View.CFG`) and modal overlays (`Popup.NONE`, `Popup.GOTO`) [components/BinaryNinjaContext.py:23-31]. It also allocates dedicated curses pads for status alerts, python console output, and logs [components/BinaryNinjaContext.py:38-41].

For detailed documentation on view switching, popups, and disassembly settings, see [Binary Ninja Context](#2.3).

Sources: `components/BinaryNinjaContext.py:20-173`, `components/ProgramState.py:27-36`

---

