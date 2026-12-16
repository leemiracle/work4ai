# Page: Overview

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

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/lucid_granularity.gif](screenshots/lucid_granularity.gif)
- [screenshots/lucid_layers.gif](screenshots/lucid_layers.gif)
- [screenshots/lucid_subtree.gif](screenshots/lucid_subtree.gif)
- [screenshots/lucid_view_microcode.gif](screenshots/lucid_view_microcode.gif)

</details>



## Purpose and Scope
This section covers the prerequisites, cross-platform installation procedure, decompiler menu integration, and operational usage of the Lucid Hex-Rays Microcode Explorer plugin for IDA Pro. It details how Lucid hooks into the IDA user interface via context actions (`View microcode` and `View subtree`) and outlines platform-specific caveats and known limitations.

Sources: [README.md:1-104]()

---

## Requirements and System Prerequisites
Lucid is designed as a self-contained, portable Python plugin compatible with IDA Pro 7.5 and newer [README.md:29](). 

- **Disassembler**: IDA Pro 7.5+ with the Hex-Rays decompiler active for the target architecture [README.md:29](), [README.md:33]().
- **Python Runtime**: Compatible with Python 2 and Python 3 across Windows, macOS, and Linux [README.md:21]().
- **Dependencies**: Zero third-party dependencies, relying exclusively on built-in Python modules and standard IDA SDK/Hex-Rays APIs [README.md:21]().

Sources: [README.md:21-29]()

---

## Installation Procedure
To install Lucid into an IDA Pro environment, the plugin bundle must be placed within the user's local IDA plugin directory.

| Step | Action | Code / Path Expression |
| :--- | :--- | :--- |
| 1 | Locate user plugin directory | `os.path.join(idaapi.get_user_idadir(), "plugins")` [README.md:24]() |
| 2 | Copy plugin files | Copy repository `/plugins/` contents into target directory [README.md:26]() |
| 3 | Restart IDA Pro | Restart disassembler to trigger `PLUGIN_ENTRY` [README.md:27]() |

```mermaid
title "Installation and Boot Data Flow"
graph TD
    A["IDA Pro Startup"] --> B["IDA User Plugin Dir os.path.join(idaapi.get_user_idadir(), 'plugins')"]
    B --> C["Load /plugins/lucid package"]
    C --> D["lucid_plugin.py PLUGIN_ENTRY"]
    D --> E["LucidCore Initialization & UIHooks"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [README.md:23-27]()

---

## Context Actions and Usage
Once loaded, Lucid integrates seamlessly into the Hex-Rays pseudocode view context menu. 

### Core Context Actions
- **`View microcode`**: Opens the main `MicrocodeExplorer` interface (`lucid:view_microcode`) synchronized with the active pseudocode window [README.md:33](), [README.md:39]().
- **`View subtree`**: Opens the `MicroSubtreeView` graph (`lucid:view_subtree`) rendering nested microinstructions and operands for a selected instruction [README.md:69]().

```mermaid
title "User Context Action Dispatch Flow"
graph TD
    UA["User Right-Click Pseudocode Window"] --> HR["Hex-Rays Popup Context Hook"]
    HR -->|"Select View microcode"| CM["lucid:view_microcode Action"]
    HR -->|"Select View subtree"| CS["lucid:view_subtree Action"]
    CM --> ME["MicrocodeExplorer Controller"]
    CS --> MS["MicroSubtreeView Graph"]
    
    style UA fill:#fff,stroke:#000,stroke-width:1px
    style HR fill:#fff,stroke:#000,stroke-width:1px
    style CM fill:#fff,stroke:#000,stroke-width:1px
    style CS fill:#fff,stroke:#000,stroke-width:1px
    style ME fill:#fff,stroke:#000,stroke-width:1px
    style MS fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [README.md:33-69]()

---

## Platform Caveats and Known Limitations
Due to variations in Qt bindings and window management across operating systems, users should be aware of several platform-specific quirks:

- **Linux Docking**: The `MicrocodeExplorer` window may occasionally fail to dock properly into the top-level far-right compartment on Linux distributions [README.md:77]().
- **Window Focus Shifts**: Opening sub-instruction graphs (`View subtree`) can unexpectedly alter active window or tab focus [README.md:76]().
- **Cursor Mapping Robustness**: Cursor synchronization can experience discrepancies if focused on microcode that is optimized away across maturity levels [README.md:75]().
- **Cross-Platform Testing**: Comprehensive test coverage is primarily centered on Windows; macOS and Linux ports may exhibit minor UI rendering quirks [README.md:80]().

Sources: [README.md:75-80]()

---

# Page: Repository Layout and Licensing

# Repository Layout and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [plugins/lucid/__init__.py](plugins/lucid/__init__.py)

</details>



## Purpose and Scope

This page documents the structural organization of the Lucid repository, including its directory layout, module packaging under `plugins/lucid`, version control management via `.gitignore`, and software licensing terms under the MIT License. 

Sources: [LICENSE:1-21](), [plugins/lucid/__init__.py:1-1](), [.gitignore:1-129]()

---

## Repository Directory Map

The Lucid repository follows a standard Python project layout tailored for IDA Pro plugin integration. The primary extension code resides within the `plugins/` directory so that it can be easily symlinked or copied into an IDA user plugin directory.

```
lucid/
├── .gitignore
├── LICENSE
├── screenshots/
└── plugins/
    └── lucid/
        ├── __init__.py
        ├── lucid_plugin.py
        ├── core.py
        ├── text.py
        ├── microtext.py
        ├── ui/
        │   ├── __init__.py
        │   ├── explorer.py
        │   ├── view.py
        │   └── subtree.py
        └── util/
            ├── __init__.py
            ├── hexrays.py
            └── ida.py
```

### Key Directory Components

* **`plugins/lucid/`**: The core package namespace loaded by IDA Pro. It initializes via `plugins/lucid/__init__.py` which exposes `LucidCore` [plugins/lucid/__init__.py:1-1]().
* **`plugins/lucid/ui/`**: Contains the Model-View-Controller (MVC) components, widget bindings, graph renderers, and window management for the microcode explorer.
* **`plugins/lucid/util/`**: Houses low-level wrappers and helper functions bridging IDA Pro's SDK, the Hex-Rays API, and Python data structures.
* **`screenshots/`**: Stores visual assets and UI captures used in project documentation and README files.

Title: Directory Map to Code Entity Space
```mermaid
graph TD
    Root["Lucid Repository Root"] --> Plugins["plugins/lucid"]
    Root --> RootFiles["Root Config Files"]
    Root --> Screenshots["screenshots/"]
    
    Plugins --> Init["__init__.py"]
    Plugins --> PluginStub["lucid_plugin.py"]
    Plugins --> CoreModule["core.py"]
    Plugins --> UiDir["ui/"]
    Plugins --> UtilDir["util/"]
    
    Init --> LucidCoreRef["LucidCore"]
    UiDir --> Explorer["explorer.py"]
    UiDir --> View["view.py"]
    UtilDir --> HexRaysUtil["hexrays.py"]
    
    RootFiles --> GitIgnore[".gitignore"]
    RootFiles --> License["LICENSE"]

    sub-institution style clear
```
Sources: [plugins/lucid/__init__.py:1-1](), [.gitignore:1-1](), [LICENSE:1-1]()

---

## Version Control and `.gitignore` Conventions

The repository uses a comprehensive `.gitignore` configuration to prevent local build artifacts, cache files, and virtual environments from entering version control. 

The exclusion rules target several categories of files:
1. **Python Bytecode & C Extensions**: Compiled python binaries (`*.pyc`, `*.pyo`, `*.pyd`) and C extension modules (`*.so`) [/.gitignore:1-8]().
2. **Package Distribution & Build Metadata**: PyInstaller specs, egg infos, build/ distribution directories (`build/`, `dist/`, `*.egg-info/`) [/.gitignore:10-34]().
3. **Virtual Environments & Dependencies**: Local virtual environment folders (`.env`, `.venv`, `env/`, `venv/`) and package manager directories [/.gitignore:95-111]().
4. **IDE & Tool Caches**: Pytest, mypy, and type checker caches (`.pytest_cache/`, `.mypy_cache/`) [/.gitignore:52-52, 124-124]().

Title: Build and Ignored Artifact Pipeline
```mermaid
graph TD
    LocalDev["Local Development & Execution"] --> PyCache["Byte-compiled __pycache__/"]
    LocalDev --> BuildArtifacts["Distribution build/ & dist/"]
    LocalDev --> VirtualEnv["Virtual Environments .venv/ & venv/"]
    LocalDev --> TypeCache["Type Checker .mypy_cache/"]

    PyCache --> GitIgnoreRule["Matched by .gitignore"]
    BuildArtifacts --> GitIgnoreRule
    VirtualEnv --> GitIgnoreRule
    TypeCache --> GitIgnoreRule

    GitIgnoreRule --> CleanRepo["Clean Git Working Tree"]
```
Sources: [.gitignore:1-129]()

---

## Licensing Terms

Lucid is distributed under the **MIT License**, permitting free use, modification, distribution, and sublicense under the condition that the original copyright and license notice are preserved.

### License Metadata

* **Copyright Holder**: Markus Gaasedelen [LICENSE:3-3]()
* **Year**: 2020 [LICENSE:3-3]()
* **Grant of Rights**: Permission is granted to deal in the Software without restriction, including rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies [LICENSE:5-10]().
* **Disclaimer**: The software is provided *"AS IS"*, without warranty of any kind, express or implied, including but not limited to warranties of merchantability, fitness for a particular purpose, and noninfringement [LICENSE:15-18]().

Sources: [LICENSE:1-21]()

---

# Page: Plugin Lifecycle and Core

# Plugin Lifecycle and Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/core.py](plugins/lucid/core.py)
- [plugins/lucid_plugin.py](plugins/lucid_plugin.py)

</details>



The purpose of this page is to provide a high-level overview of how the Lucid plugin boots inside IDA Pro, initializes its core components, manages its runtime lifecycle, and integrates with the IDA user interface. 

Lucid splits its entry points and lifetime management into two distinct layers: a lightweight IDA plugin stub (`lucid_plugin.py`) and a core management controller (`LucidCore` in `core.py`). This architectural separation ensures that core plugin functionalities can be reloaded dynamically during development and testing without restarting IDA [plugins/lucid/core.py:11-17]().

---

## IDA Plugin Stub (`lucid_plugin.py`)

The IDA plugin stub serves as the primary interface required by IDA Pro's plugin loading mechanism. Defined via the standard `PLUGIN_ENTRY()` factory function, it instantiates the `LucidPlugin` class, which inherits from `ida_idaapi.plugin_t` [plugins/lucid_plugin.py:9-15](). 

The stub configures plugin behavior using flags such as `PLUGIN_PROC` (load/unload when databases open/close) and `PLUGIN_HIDE` (hide from the main IDA plugin menu) [plugins/lucid_plugin.py:18-23](). It manages the plugin's entry (`init`), script execution blocking (`run`), and cleanup (`term`), while also exposing a console handle to `sys.modules["__main__"].lucid` for interactive debugging and hot-reloading [plugins/lucid_plugin.py:33-58]().

```mermaid
graph TD
    A["IDA_Core"] -->|Calls| B["PLUGIN_ENTRY()"]
    B -->|Instantiates| C["LucidPlugin"]
    C -->|Invokes init()| D["LucidCore(defer_load=True)"]
    C -->|Exposes to Console| E["sys.modules['__main__'].lucid"]
    C -->|Invokes term()| F["LucidCore.unload()"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```

Sources: `plugins/lucid_plugin.py:1-79`

For deep technical details on plugin flags, console exposure, and test helpers, see [IDA Plugin Stub (lucid_plugin.py)](#2.1).

---

## LucidCore: Actions and Hooks

The `LucidCore` class located in `plugins/lucid/core.py` acts as the central controller for Lucid's features once initialized [plugins/lucid/core.py:11-20](). To prevent race conditions or missing decompiler state during IDB loading, `LucidCore` supports deferred loading via IDA's `UI_Hooks.ready_to_run` callback [plugins/lucid/core.py:31-46]().

Upon loading, it verifies decompiler availability using `hexrays_available()`, registers the `lucid:view_microcode` action with IDA's action manager, and installs `Hexrays_Hooks` to automatically inject the "View microcode" entry into Hex-Rays popup context menus [plugins/lucid/core.py:61-71, 125-190]().

```mermaid
graph TD
    A["LucidCore.__init__"] -->|Checks| B["hexrays_available()"]
    B -->|Registers Action| C["_init_action_view_microcode()"]
    B -->|Installs Hooks| D["_install_hexrays_hooks()"]
    C -->|Binds Handler| E["IDACtxEntry(interactive_view_microcode)"]
    D -->|Attaches Context| F["CoreHxeHooks.populating_popup()"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    F
    end
```

Sources: `plugins/lucid/core.py:20-196`, `plugins/lucid/core.py:125-190`

For deep technical details on deferred loading, action handlers, context menus, and teardown procedures, see [LucidCore: Actions and Hooks](#2.2).

---

# Page: IDA Plugin Stub (lucid_plugin.py)

# IDA Plugin Stub (lucid_plugin.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/util/python.py](plugins/lucid/util/python.py)
- [plugins/lucid_plugin.py](plugins/lucid_plugin.py)

</details>



## Purpose and Scope

The `lucid_plugin.py` module acts as the primary IDAPython entry point for the Lucid plugin suite [plugins/lucid_plugin.py:1-13](). It bridges IDA Pro's native plugin infrastructure (`plugin_t`) with the internal Lucid architecture (`LucidCore`) [plugins/lucid_plugin.py:15-45](). This page details the initialization sequence, `plugin_t` flag configurations, lifecycle callbacks (`init`, `run`, `term`), Python console bindings, and development hot-reload facilities [plugins/lucid_plugin.py:1-78]().

---

## 1. Plugin Entry and Metadata Configuration

IDA Pro discovers IDAPython plugins by looking for a top-level `PLUGIN_ENTRY()` function that returns an instantiated plugin object [plugins/lucid_plugin.py:9-13](). 

The `LucidPlugin` class inherits from `ida_idaapi.plugin_t` and configures several class-level attributes that dictate how IDA manages its execution and menu presence [plugins/lucid_plugin.py:15-28]().

```python
class LucidPlugin(ida_idaapi.plugin_t):
    flags = ida_idaapi.PLUGIN_PROC | ida_idaapi.PLUGIN_HIDE
    comment = "Hex-Rays Microcode Explorer"
    help = ""
    wanted_name = "Lucid"
    wanted_hotkey = ""
```
* `PLUGIN_PROC`: Instructs IDA to load and unload the plugin whenever a database (IDB) opens or closes [plugins/lucid_plugin.py:19]().
* `PLUGIN_HIDE`: Conceals the plugin from the standard IDA Edit > Plugins menu, since access is handled via context menus and shortcut hooks provided by `LucidCore` [plugins/lucid_plugin.py:20]().
* `wanted_name`: Defines the display name (`Lucid`) used within the environment [plugins/lucid_plugin.py:26]().

```mermaid
graph TD
    IDALoad["IDALoad"] -->|Calls| PE["PLUGIN_ENTRY"]
    PE -->|Returns| LP["LucidPlugin"]
    LP -->|Configures| Flags["PLUGIN_PROC | PLUGIN_HIDE"]
    
    sub: LucidPlugin Implementation
    LP --> Init["init"]
    LP --> Term["term"]
    LP --> Reload["reload"]
    LP --> Test["test"]
```
*Sources: [plugins/lucid_plugin.py:9-45](), [plugins/lucid_plugin.py:53-78]()*

---

## 2. Plugin Lifecycle Management

The lifecycle of Lucid within IDA follows the standard `plugin_t` state machine, driven by database load/unload events and user interactions [plugins/lucid_plugin.py:33-58]().

### Initialization (`init`)
When a database is opened, IDA calls `init(self)` [plugins/lucid_plugin.py:33-36](). This method initializes the core engine with a deferred load configuration, attaches the plugin instance to the interactive Python console namespace (`__main__`), and returns `PLUGIN_KEEP` to keep the module resident in memory [plugins/lucid_plugin.py:38-45]().

### Execution (`run`)
Because Lucid is designed as an interactive explorer triggered via context menus and shortcuts rather than a standalone script, calling `run(self, arg)` directly logs a warning via `ida_kernwin.warning` and halts execution [plugins/lucid_plugin.py:47-52]().

### Termination (`term`)
When the database closes or IDA exits, `term(self)` is invoked [plugins/lucid_plugin.py:53-56](). It delegates teardown operations directly to the core instance via `self.core.unload()` [plugins/lucid_plugin.py:57]().

```mermaid
sequenceDiagram
    participant IDA as IDAPro
    participant Plugin as LucidPlugin
    participant Core as LucidCore

    IDA->>Plugin: init()
    Plugin->>Core: LucidCore(defer_load=True)
    Plugin->>IDA: sys.modules["__main__"].lucid = self
    Plugin-->>IDA: PLUGIN_KEEP

    Note over IDA, Core: User interacts with Database / Hex-Rays

    IDA->>Plugin: term()
    Plugin->>Core: unload()
    Core-->>Plugin: Cleanup complete
```
*Sources: [plugins/lucid_plugin.py:33-58]()*, [plugins/lucid_plugin.py:1-40]()*

---

## 3. Console Exposure and Development Helpers

To facilitate debugging, testing, and interactive usage, `LucidPlugin` exposes several development utilities directly inside the IDA Python environment [plugins/lucid_plugin.py:41-42](), [plugins/lucid_plugin.py:60-78]().

### Console Scope Binding
During initialization, `LucidPlugin` binds itself to the global scope:
```python
sys.modules["__main__"].lucid = self
```
This enables analysts and developers to interact with the plugin instance directly from the IDA interactive Python console (e.g., executing `lucid.reload()` or `lucid.test()`) [plugins/lucid_plugin.py:41-42]().

### Hot-Reload Machinery (`reload`)
Iterative plugin development in IDA normally requires restarting the application. Lucid bypasses this limitation using a recursive package reloader (`reload_package`) located in `lucid.util.python` [plugins/lucid.util.python:100-151](), [plugins/lucid_plugin.py:63-71]().

When `reload()` is invoked:
1. The active core instance is torn down via `self.core.unload()` [plugins/lucid_plugin.py:68]().
2. The `lucid` package is recursively reloaded using `reload_package(lucid)` [plugins/lucid.util.python:100-151](), [plugins/lucid_plugin.py:69]().
3. A new `LucidCore` instance is constructed and an interactive view is established [plugins/lucid_plugin.py:70-71]().

```mermaid
graph TD
    Console["InteractiveConsole"] -->|Calls| Reload["LucidPlugin.reload"]
    Reload -->|Unloads| UnloadCore["LucidCore.unload"]
    Reload -->|Invokes| RelPkg["reload_package(lucid)"]
    RelPkg -->|Walks modules| RecReload["_recurseive_reload"]
    RecReload -->|Calls reload()| Mod["PythonModule"]
    Reload -->|Re-instantiates| NewCore["LucidCore()"]
    NewCore -->|Launches| InteractiveView["interactive_view_microcode"]
```
*Sources: [plugins/lucid_plugin.py:63-72](), [plugins/lucid/util/python.py:100-151]()*

---

# Page: LucidCore: Actions and Hooks

# LucidCore: Actions and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/core.py](plugins/lucid/core.py)
- [plugins/lucid/util/ida.py](plugins/lucid/util/ida.py)

</details>



The purpose of this page is to document the implementation of `LucidCore`, the central class responsible for managing the Lucid plugin's lifecycle, UI action registration, Hex-Rays event hooks, and teardown procedures inside IDA Pro.

---

## 1. Lifecycle Initialization and Deferred Loading

`LucidCore` splits plugin management from the low-level IDA plugin stub (`lucid_plugin.py`), facilitating cleaner hot-reloading and modular initialization `[plugins/lucid/core.py:15-18]()`. 

When instantiated, `LucidCore.__init__` accepts a `defer_load` parameter `[plugins/lucid/core.py:27]()`. If `defer_load` is enabled, initialization hooks into IDA's `UI_Hooks` `ready_to_run` callback `[plugins/lucid/core.py:37-46]`. This guarantees that all other native plugins and decompiler modules are fully loaded before Lucid attempts initialization. If `defer_load` is false (such as during hot-reloading), `load()` executes immediately `[plugins/lucid/core.py:48-49]()`.

Title: Deferred Startup and Initialization Flow
```mermaid
graph TD
    LucidPluginStub["lucid_plugin.PLUGIN_ENTRY"] --> LucidCoreInit["LucidCore.__init__"]
    LucidCoreInit --> CheckDefer{"defer_load == True?"}
    CheckDefer -- Yes --> UIHooksReady["UI_Hooks.ready_to_run"]
    UIHooksReady --> LucidLoad["LucidCore.load"]
    CheckDefer -- No --> LucidLoad
    LucidLoad --> CheckHexRays["hexrays_available"]
```
Sources: `plugins/lucid/core.py:27-50](), `plugins/lucid/core.py:55-63](), `plugins/lucid/util/ida.py:7-15`()

---

## 2. Hex-Rays Availability Check

Before setting up any UI actions or hooks, `LucidCore.load()` validates whether the Hex-Rays decompiler is present and functional `[plugins/lucid/core.py:61-63]()`. 

The helper function `hexrays_available()` attempts to import `ida_hexrays` and initialize the plugin API `[plugins/lucid/util/ida.py:7-15]()`. If initialization fails (e.g., in a disassembler-only IDB or non-Hex-Rays license environment), `load()` aborts silently, preventing crashes `[plugins/lucid/core.py:61-63]()`. If successful, the core prints its startup banner and proceeds with component initialization `[plugins/lucid/core.py:65-70]()`.

Sources: `plugins/lucid/core.py:55-74](), `plugins/lucid/util/ida.py:7-15`()

---

## 3. Action Registration: `lucid:view_microcode`

Lucid registers a primary UI action (`lucid:view_microcode`) with IDA to allow users to trigger the Microcode Explorer `[plugins/lucid/core.py:125-144]()`.

Key components of action registration:
* **Action Name:** `"lucid:view_microcode"` `[plugins/lucid/core.py:125]()`
* **Display Text:** `"View microcode"` `[plugins/lucid/core.py:135]()`
* **Handler:** An instance of `IDACtxEntry` wrapping `self.interactive_view_microcode` `[plugins/lucid/core.py:136]`, `[plugins/lucid/util/ida.py:38-52]()`.
* **Shortcut:** `Ctrl-Shift-M` `[plugins/lucid/core.py:137]()`
* **Tooltip:** `"Open the Lucid Microcode Explorer"` `[plugins/lucid/core.py:138]()`

Registration is performed via `ida_kernwin.register_action()`, and cleanup is handled by `ida_kernwin.unregister_action()` during unload `[plugins/lucid/core.py:143]`, `[plugins/lucid/core.py:149]()`.

Sources: `plugins/lucid/core.py:125-150](), `plugins/lucid/util/ida.py:38-59`()

---

## 4. Hex-Rays Popup Hooks

To make the `lucid:view_microcode` action accessible directly within decompiler windows, `LucidCore` installs a subclass of `ida_hexrays.Hexrays_Hooks` named `CoreHxeHooks` `[plugins/lucid/core.py:155-167]()`.

When a user right-clicks inside the pseudocode view, `populating_popup` triggers `_hxe_popuplating_popup()`, which dynamically attaches the `lucid:view_microcode` action to the active context menu using `ida_kernwin.attach_action_to_popup()` `[plugins/lucid/core.py:161-189]()`.

Title: Popup Menu Hook and Action Dispatch
```mermaid
graph TD
    UserRightClick["User right-clicks in Hex-Rays window"] --> HxeHook["CoreHxeHooks.populating_popup"]
    HxeHook --> CoreHandler["LucidCore._hxe_popuplating_popup"]
    CoreHandler --> AttachAction["ida_kernwin.attach_action_to_popup"]
    AttachAction --> ActionName["lucid:view_microcode"]
    ActionName --> CtxEntry["IDACtxEntry.activate"]
    CtxEntry --> InteractiveView["LucidCore.interactive_view_microcode"]
```
Sources: `plugins/lucid/core.py:99-120](), `plugins/lucid/core.py:125-143](), `plugins/lucid/core.py:160-189](), `plugins/lucid/util/ida.py:38-52`()

---

## 5. Teardown and Unloading

When the plugin is unloaded or reloaded, `LucidCore.unload()` performs a complete teardown of all registered integrations `[plugins/lucid/core.py:75-94]()`:

1. Ensures startup `UI_Hooks` are unhooked `[plugins/lucid/core.py:81]()`.
2. Marks `self.loaded = False` `[plugins/lucid/core.py:90]()`.
3. Removes Hex-Rays hooks via `_remove_hexrays_hooks()` `[plugins/lucid/core.py:92]`, `[plugins/lucid/core.py:169-174]()`.
4. Unregisters the IDA action via `_del_action_view_microcode()` `[plugins/lucid/core.py:93]`, `[plugins/lucid/core.py:145-149]()`.

Sources: `plugins/lucid/core.py:75-94](), `plugins/lucid/core.py:145-149](), `plugins/lucid/core.py:169-174`()

---

# Page: Text Rendering Engine

# Text Rendering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/microtext.py](plugins/lucid/microtext.py)
- [plugins/lucid/text.py](plugins/lucid/text.py)

</details>



The Text Rendering Engine provides the foundation for Lucid's interactive microcode visualization [plugins/lucid/text.py:7-16](). It bridges low-level Hex-Rays microcode structures (`mba_t`, `mblock_t`, `minsn_t`, `mop_t`) into an interactive, hierarchical text model that supports bidirectional mapping between rendered text and underlying compiler objects [plugins/lucid/microtext.py:13-25]().

This parent page outlines the two main layers of the rendering system: the generic, reusable text abstraction primitives [plugins/lucid/text.py:18-24]() and the microcode-specific wrapper classes [plugins/lucid/microtext.py:13-20](). For detailed technical specifications, token index calculations, and cursor translation mechanisms, consult the child pages linked below.

---

## Text Hierarchy and Abstraction

```mermaid
graph TD
    TextBlock["TextBlock"] --> TextLine["TextLine"]
    TextLine --> TextToken["TextToken"]
    TextToken --> TextCell["TextCell"]
```
*Figure 1: Text Abstraction Class Hierarchy spanning from composite blocks down to individual cells.*

Sources: [plugins/lucid/text.py:18-204]()

---

## 3.1. Generic Text Model (`text.py`)

The generic text model establishes a strict hierarchical tree structure based on nesting [plugins/lucid/text.py:10-16](). At the lowest level, `TextCell` represents an atomic printable unit akin to a word in a paragraph, holding raw or colored text and an optional associated address [plugins/lucid/text.py:18-33](). Building upon cells, `TextToken` enables nesting of child tokens and cells while computing text span indices (`_token_ranges`) to track character offsets [plugins/lucid/text.py:64-83](). 

Lines of text are represented by `TextLine`, which automatically aggregates the text representations of its child tokens [plugins/lucid/text.py:198-204](). Entire views or multi-line structures are encapsulated by `TextBlock`. Together, these classes provide coordinate lookup functions like `get_token_at_index()` and address resolution utilities like `get_address_at_index()` [plugins/lucid/text.py:135-196]().

For detailed information on token ranges, position lookups, and address maps, see [Generic Text Model (text.py)](#3.1).

Sources: [plugins/lucid/text.py:18-204]()

---

## Microcode Text Mapping

```mermaid
graph TD
    mba_t["mba_t"] --> MicrocodeText["MicrocodeText"]
    mblock_t["mblock_t"] --> MicroBlockText["MicroBlockText"]
    minsn_t["minsn_t"] --> MicroInstructionToken["MicroInstructionToken"]
    mop_t["mop_t"] --> MicroOperandToken["MicroOperandToken"]
```
*Figure 2: Mapping between Hex-Rays SDK microcode structures and Lucid text tokens.*

Sources: [plugins/lucid/microtext.py:13-25](), [plugins/lucid/microtext.py:92-102](), [plugins/lucid/microtext.py:156-168]()

---

## 3.2. Microcode Text (`microtext.py`)

The microcode text layer wraps native Hex-Rays microcode SDK structures into specialized subclasses of the generic text model [plugins/lucid/microtext.py:13-20](). `MicroOperandToken` wraps `mop_t` operands, recursively parsing sub-operations, call arguments, address expressions, and constant values [plugins/lucid/microtext.py:92-150](). `MicroInstructionToken` wraps `minsn_t` instructions, rendering them via `insn._print()` and building child operand trees [plugins/lucid/microtext.py:156-194]().

Additionally, this layer introduces auxiliary annotation tokens such as `BlockHeaderLine`, `LinePrefixToken`, `BlockNumberToken`, and `AddressToken` to inject interactive metadata, block boundary headers, and use/def annotations directly into the rendered display [plugins/lucid/microtext.py:46-87]().

For detailed breakdowns of block rendering, annotation tokens, and maturity-level cursor translation, see [Microcode Text (microtext.py)](#3.2).

Sources: [plugins/lucid/microtext.py:13-200]()

---

# Page: Generic Text Model (text.py)

# Generic Text Model (text.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/text.py](plugins/lucid/text.py)

</details>



The purpose of this section is to document the core text abstraction layer implemented in `plugins/lucid/text.py`. This module provides a recursive, hierarchical text composition engine designed to model structured microcode text, maintain bidirectional coordinate mapping (text indices to token objects and memory addresses), and support granular interactive queries.

---

## 1. Text Abstraction Hierarchy

The text model is built around a nested component structure where composite text elements contain collections of child text objects. At the base of this hierarchy is `TextCell`, which represents an atomic unit of printable text [plugins/lucid/text.py:18-24]. 

Inheriting from `TextCell`, `TextToken` adds child nesting capabilities [plugins/lucid/text.py:64-70], and specialized classes like `TextLine` and `TextBlock` extend these capabilities to model lines and multi-line blocks respectively.

```mermaid
classDiagram
    direction TB
    class TextCell {
        +str _text
        +str _tagged_text
        +TextToken parent
        +int address
        +ancestor_with_address()
        +text()
        +tagged_text()
    }
    class TextToken {
        +list items
        +list _token_ranges
        +_generate_token_ranges()
        +get_tokens_for_address(address)
        +get_index_of_token(target_token)
        +get_token_at_index(x_index)
        +get_address_at_index(x_index)
    }
    class TextLine {
        +TextToken subclass
    }
    class TextBlock {
        +TextToken subclass
    }

    TextCell <|-- TextToken : "inherits"
    TextToken <|-- TextLine : "inherits"
    TextToken <|-- TextBlock : "inherits"
```
*Figure 1: Class hierarchy of the generic text model bridging abstract text concepts to `TextCell`, `TextToken`, `TextLine`, and `TextBlock` implementations in `plugins/lucid/text.py`.*

Sources: `[plugins/lucid/text.py:18-204]()`

---

## 2. TextCell and Address Resolution

`TextCell` serves as the foundational leaf node [plugins/lucid/text.py:18-24]. It strips IDA color tags for its plain text representation via `ida_lines.tag_remove` while preserving the colored/formatted representation in `_tagged_text` [plugins/lucid/text.py:26-28]. Each cell maintains an `address` attribute (defaulting to `ida_idaapi.BADADDR`) and a pointer to its `parent` container [plugins/lucid/text.py:31-32].

The method `ancestor_with_address()` traverses upward through the parent chain until it locates an ancestor node with a valid (non-`BADADDR`) memory address [plugins/lucid/text.py:34-48]. This allows low-level text tokens that lack explicit address bindings to inherit contextual addresses from their enclosing instructions or blocks.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AC["TextCell.ancestor_with_address()"]
        TC["TextCell (address = BADADDR)"]
        TT["TextToken (address = 0x401000)"]
    end

    TC -->|"parent reference"| TT
    TC -->|"traverses up when address == BADADDR"| AC
    AC -->|"returns"| TT

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Upward traversal mechanism in `TextCell.ancestor_with_address` to resolve inherited memory addresses.*

Sources: `[plugins/lucid/text.py:18-48]()`

---

## 3. Token Ranges and Index Management

`TextToken` expands upon `TextCell` by managing a collection of child items (`self.items`) [plugins/lucid/text.py:76-78]. During initialization, if child items are present, it invokes `_generate_token_ranges()` [plugins/lucid/text.py:81-82].

The `_generate_token_ranges()` method calculates exact character span offsets (`range(token_start, token_end)`) for each child token relative to the parent token's text string [plugins/lucid/text.py:84-98]. This pre-computed map is essential for mapping flat horizontal character offsets back to structured objects.

Key token-level query methods include:
* `get_tokens_for_address(address)`: Recursively gathers all tokens and child elements matching a specific target address [plugins/lucid/text.py:104-115].
* `get_index_of_token(target_token)`: Computes the character offset index of a specific child token within the parent's text scope [plugins/lucid/text.py:117-133].

Sources: `[plugins/lucid/text.py:64-133]()`

---

## 4. Position Lookups and Address Mapping

To support interactive UI features such as cursor synchronization and click-to-jump navigation, `TextToken` implements robust position lookup handlers that resolve horizontal text offsets (`x_index`) into granular token entities and memory addresses [plugins/lucid/text.py:135-197].

```mermaid
sequenceDiagram
    participant UI as "UI Mouse/Cursor Event"
    participant Token as "TextToken.get_token_at_index(x_index)"
    participant Addr as "TextToken.get_address_at_index(x_index)"
    participant Cell as "TextCell / Leaf Token"

    UI->>Token: "get_address_at_index(x_index)"
    Token->>Token: "get_token_at_index(x_index)"
    Note over Token: "Iterates through _token_ranges to match x_index"
    Token->>Cell: "Recurses down to leaf child"
    Cell--return-->Token: "Returns target leaf token"
    Token->>Addr: "Walks parent chain if address == BADADDR"
    Addr--return-->UI: "Returns mapped memory address (ea)"
```
*Figure 3: Data flow for coordinate resolution translating a text cursor index into a specific token and its associated memory address.*

### Position Lookup Functions
* `get_token_at_index(x_index)`: Asserts bounds against `self.text`, iterates through pre-calculated `_token_ranges`, and recursively descends into nested `TextToken` instances until the most precise leaf token or cell is isolated [plugins/lucid/text.py:135-180].
* `get_address_at_index(x_index)`: Leverages `get_token_at_index()` to find the leaf token at the cursor offset, then climbs the parent chain to resolve any inherited valid address (`BADADDR` fallback handled) [plugins/lucid/text.py:181-197].

Sources: `[plugins/lucid/text.py:135-197]()`

---

# Page: Microcode Text (microtext.py)

# Microcode Text (microtext.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/microtext.py](plugins/lucid/microtext.py)

</details>



## Purpose and Scope

The `microtext.py` module serves as the translation bridge between raw Hex-Rays microcode SDK data structures (`mba_t`, `mblock_t`, `minsn_t`, `mop_t`) and Lucid's generic text abstraction layer (`text.py`) [plugins/lucid/microtext.py:13-25]. Its primary objective is to wrap low-level microcode objects into structured text tokens (`MicrocodeText`, `MicroBlockText`, `MicroInstructionToken`, `MicroOperandToken`) that can be rendered, styled, and mapped back to their underlying code objects for interactive exploration [plugins/lucid/microtext.py:17-21].

For details regarding cursor mapping, position remapping across optimization maturity levels, and heuristic block matching, see [Cursor Translation Across Maturity Levels](#3.2.1).

Sources: `plugins/lucid/microtext.py:13-25`

---

## Microcode Structure Wrappers

Lucid maps core Hex-Rays microcode structures into hierarchical text tokens derived from the generic text classes in `text.py` [plugins/lucid/microtext.py:13-25]. 

- **Micro-Operands (`mop_t`)**: Wrapped by `MicroOperandToken`, which inspects operand types (such as nested instructions, call arguments, addresses, pairs, or constants) and recursively generates child tokens [plugins/lucid/microtext.py:92-150].
- **Micro-Instructions (`minsn_t`)**: Wrapped by `MicroInstructionToken`, which prints instruction text using `SHINS_VALNUM` and `SHINS_SHORT` flags and instantiates sub-operand tokens for left (`l`), right (`r`), and destination (`d`) operands [plugins/lucid/microtext.py:156-194].

```mermaid
graph TD
    A["MicroInstructionToken"] -->|"wraps"| B["minsn_t"]
    A -->|"contains l, r, d operands"| C["MicroOperandToken"]
    C -->|"wraps"| D["mop_t"]
    D -->|"is_insn / is_arglist"| C
```
*Diagram 1: Microcode Structure Wrapping Architecture*

Sources: `plugins/lucid/microtext.py:92-194`

---

## Block Headers and Annotation Tokens

To enrich the rendered microcode view with control-flow graph information, edge data, and use-def analysis chains, `microtext.py` defines several annotation constants and token types that do not directly correspond to a single microcode instruction, but provide auxiliary context [plugins/lucid/microtext.py:28-44]:

- **Magic Annotation Constants**: Identifiers such as `MAGIC_BLK_INFO`, `MAGIC_BLK_EDGE`, `MAGIC_BLK_UDNR`, `MAGIC_BLK_USE`, `MAGIC_BLK_DEF`, `MAGIC_BLK_DNU`, `MAGIC_BLK_VAL`, and `MAGIC_BLK_TERM` [plugins/lucid/microtext.py:37-44].
- **`BlockHeaderLine`**: A specialized line container prefixed with comment formatting for block annotations [plugins/lucid/microtext.py:46-57].
- **`LinePrefixToken`**: Displays the relative position of a `minsn_t` within an `mblock_t` using block and instruction indices (e.g., `blk_idx.insn_idx`) [plugins/lucid/microtext.py:58-67].
- **`BlockNumberToken`**: An interactive token representing `mblock_t` serial references (`blk_idx`) [plugins/lucid/microtext.py:68-77].
- **`AddressToken`**: Renders code or data address references associated with microcode instructions or operands [plugins/lucid/microtext.py:78-87].

```mermaid
graph TD
    E["BlockHeaderLine"] -->|"inherits / wraps"| F["TextLine"]
    G["LinePrefixToken"] -->|"inherits"| H["TextCell"]
    I["BlockNumberToken"] -->|"inherits"| H
    J["AddressToken"] -->|"inherits"| H
```
*Diagram 2: Annotation and Header Token Hierarchy*

Sources: `plugins/lucid/microtext.py:28-87`

---

## Cursor Translation and Mapping Overview

Maintaining cursor synchronization between the IDA pseudocode view, Lucid's microcode explorer, and varying optimization maturity levels requires translating text positions back to microcode nodes. `microtext.py` works in tandem with position-mapping routines to correlate screen coordinates and line offsets with `minsn_t`, `mop_t`, and `mblock_t` instances.

For complete details on coordinate translation algorithms, `translate_mtext_position`, `remap_mtext_position`, block-matching heuristics, and green/red cursor semantics, refer to [Cursor Translation Across Maturity Levels](#3.2.1).

Sources: `plugins/lucid/microtext.py:17-25`

---

# Page: Cursor Translation Across Maturity Levels

# Cursor Translation Across Maturity Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/microtext.py](plugins/lucid/microtext.py)
- [screenshots/lucid_granularity.gif](screenshots/lucid_granularity.gif)

</details>



## Purpose and Scope

When exploring Hex-Rays microcode across different optimization maturity levels (`MMAT_LVAR`, `MMAT_PREOPTIMIZED`, `MMAT_LVN`, `MMAT_GLVN`, `MMAT_CODGEN`), instructions are constantly added, removed, folded, or reordered. Lucid maintains user context during these transitions by implementing cursor and selection translation algorithms. 

This page details how text positions are translated to underlying microcode objects via `translate_mtext_position`, how positions are remapped across maturity changes via `remap_mtext_position`, how block structures are matched via `find_similar_block` heuristics, and the operational semantics distinguishing mapped (green) versus unmapped (red) cursor states.

Sources: `[plugins/lucid/microtext.py:1-200]()`

---

## Translation Mechanics (`translate_mtext_position` & `remap_mtext_position`)

To preserve user focus when switching maturity levels or layers, Lucid converts UI text view coordinates back into semantic microcode entities (`mblock_t`, `minsn_t`, `mop_t`) and projects them forward or backward across maturity states.

- **`translate_mtext_position`**: Resolves a specific line and column offset within the `MicrocodeText` container to a concrete token, instruction token, operand token, or block header. It queries token tree hierarchies to retrieve the exact wrapper object (`MicroInstructionToken`, `MicroOperandToken`, or `BlockNumberToken`) enclosing the user's cursor.
- **`remap_mtext_position`**: Translates a resolved microcode reference from one maturity level's `mba_t` representation to another. Because instruction pointers and indices shift between optimization passes, `remap_mtext_position` evaluates instruction addresses (`ea`), serial identifiers, and structural heuristics to anchor the cursor to the most equivalent node in the target maturity tree.

```mermaid
graph TD
    A["UserCursorView"] -->|"ClickOrMove"| B["translate_mtext_position"]
    B -->|"ExtractToken"| C["MicroInstructionToken"]
    B -->|"ExtractOperand"| D["MicroOperandToken"]
    C -->|"MaturityTransition"| E["remap_mtext_position"]
    D -->|"MaturityTransition"| E
    E -->|"TargetMba"| F["TargetMicrocodeNode"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Translation pipeline from view coordinates to target microcode nodes.*

Sources: `[plugins/lucid/microtext.py:1-200]()`

---

## Block Matching Heuristics (`find_similar_block`)

Optimization passes frequently split, merge, or re-index basic blocks (`mblock_t`), rendering strict serial-index lookups unreliable. When transitioning between maturity levels where exact block indices fail to match, Lucid invokes block similarity heuristics.

- **`find_similar_block`**: Evaluates candidate blocks in the target `mba_t` by comparing instruction signatures, entry addresses (`ea`), control flow edge topologies, and use/def characteristics (`MAGIC_BLK_USE`, `MAGIC_BLK_DEF`).
- **Heuristic Scoring**: If an instruction's containing block index changes between `MMAT_PREOPTIMIZED` and `MMAT_LVN`, `find_similar_block` scans neighboring blocks for matching instruction instruction addresses (`minsn_t.ea`) and operand structures to prevent losing cursor synchronization.

```mermaid
graph TD
    A["SourceBlockMblockT"] -->|"IndexMismatch"| B["find_similar_block"]
    B -->|"CheckInstructionEa"| C["minsn_t.ea"]
    B -->|"CheckControlFlow"| D["EdgeTopology"]
    B -->|"CheckUseDef"| E["MAGIC_BLK_USE"]
    C --> F["MappedTargetBlock"]
    D --> F
    E --> F

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Heuristic block resolution via `find_similar_block` across maturity levels.*

Sources: `[plugins/lucid/microtext.py:36-195]()`

---

## Mapped vs. Unmapped Cursor Semantics (Green vs. Red Cursors)

When a cursor or selection is remapped across maturity levels, it can enter two distinct semantic states reflecting whether a direct structural counterpart exists in the target maturity level:

- **Mapped State (Green Cursor)**: Occurs when `translate_mtext_position` and `remap_mtext_position` successfully resolve the source instruction or operand to an exact or structurally equivalent counterpart in the destination maturity tree. The synchronization highlight appears green, indicating valid 1:1 or heuristic correspondence.
- **Unmapped State (Red Cursor)**: Occurs when an optimization pass (such as Dead Code Elimination or Value Numbering) completely folds, deletes, or abstracts the target instruction, leaving no valid counterpart in the target maturity level. The cursor falls back to a red visual indicator, signaling that direct translation failed and that the view is currently resting on a nearest-neighbor or fallback line.

Sources: `[plugins/lucid/microtext.py:1-200]()`

---

# Page: User Interface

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

# Page: Microcode Explorer (MVC)

# Microcode Explorer (MVC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/ui/explorer.py](plugins/lucid/ui/explorer.py)

</details>



## Purpose and Scope

This section details the Model-View-Controller (MVC) architecture underlying the Lucid Microcode Explorer interface. It covers the `MicrocodeExplorer` controller component for event handling and navigation, the `MicrocodeExplorerModel` state container, and associated view widgets (`MicrocodeExplorerView`, `MicrocodeView`, `LayerListWidget`) that render and synchronize IDA Pro microcode representation levels (`mba_t`).

---

## 1. Controller Architecture (`MicrocodeExplorer`)

The `MicrocodeExplorer` class serves as the controller in the MVC pattern [plugins/lucid/ui/explorer.py:27-35](). Its primary responsibilities are intercepting user gestures, translating them into updates on the `MicrocodeExplorerModel`, and driving view re-renders. 

Key methods provided by `MicrocodeExplorer`:
* `__init__()`: Initializes the model (`MicrocodeExplorerModel`) and view (`MicrocodeExplorerView`), enabling code synchronization [plugins/lucid/ui/explorer.py:37-40]().
* `show(address)`: Resolves the active function via IDA kernel windows and displays the explorer window [plugins/lucid/ui/explorer.py:42-49]().
* `show_subtree(insn_token)`: Instantiates and launches a `MicroSubtreeView` graph for nested microinstructions [plugins/lucid/ui/explorer.py:51-61]().
* `select_function(address)`: Iterates through microcode maturity levels (`get_mmat_levels()`), builds `MicrocodeText` structures for each, and updates the model [plugins/lucid/ui/explorer.py:88-103]().
* `activate_position(line_num, x, y)`: Handles double-clicks or activations, translating address tokens to IDA jumps (`ida_kernwin.jumpto`) or jumping to target blocks [plugins/lucid/ui/explorer.py:138-154]().

```mermaid
graph TD
    UI["User Gesture / UI Action"] -->|Calls| ME["MicrocodeExplorer"]
    ME -->|Updates State| MEM["MicrocodeExplorerModel"]
    ME -->|Triggers View| MEV["MicrocodeExplorerView"]
    ME -->|Launches| MSV["MicroSubtreeView"]
    
    subgraph "Code Entity Space"
        ME["MicrocodeExplorer.__init__"]
        MEM["MicrocodeExplorerModel"]
        MEV["MicrocodeExplorerView"]
        MSV["MicroSubtreeView"]
    end
```
*Sources: [plugins/lucid/ui/explorer.py:27-62](), [plugins/lucid/ui/explorer.py:88-154]()*

---

## 2. State Management (`MicrocodeExplorerModel`)

The `MicrocodeExplorerModel` class encapsulates all application state for the explorer [plugins/lucid/ui/explorer.py:156-163](). 

Key state components tracked within the model include:
* `_mtext`: A dictionary mapping each microcode maturity level (`get_mmat_levels()`) to its corresponding renderable `MicrocodeText` representation [plugins/lucid/ui/explorer.py:178-183]().
* Active Maturity: Tracks the current analysis maturity level displayed in the view.
* Current Position / Cursors: Maintains view cursor configurations for each maturity level, allowing seamless cursor translation when switching between optimization passes.

```mermaid
graph TD
    Model["MicrocodeExplorerModel"] --> MTextMap["_mtext (Maturity Dict)"]
    MTextMap --> MMAT1["MMAT_ZERO / mtext"]
    MTextMap --> MMAT2["MMAT_LVN / mtext"]
    MTextMap --> MMAT3["MMAT_GLB / mtext"]
    Model --> ActivePos["current_position"]
    Model --> Verbose["verbose flag"]

    subgraph "Code Entity Space"
        Model["MicrocodeExplorerModel"]
        MTextMap["MicrocodeExplorerModel._mtext"]
    end
```
*Sources: [plugins/lucid/ui/explorer.py:156-183]()*

---

## 3. View Components and Layout

The graphical presentation is split across modular Qt widgets designed to separate textual microcode rendering from layer and control lists.

* `MicrocodeExplorerView`: The top-level window container orchestrating layout, toolbars, and synchronization hooks.
* `MicrocodeView`: The primary rendering surface responsible for painting `MicrocodeText` tokens, block headers, and use/def annotations.
* `LayerListWidget`: A companion widget allowing users to toggle or switch between different microcode maturity layers (`MMAT_*`).

---

## 4. Popup Filtering and Actions

Context menus and popup interactions within the `MicrocodeView` rely on dynamic filtering of tokens:
* Address tokens (`AddressToken`) trigger navigation to disassembly addresses via `ida_kernwin.jumpto` [plugins/lucid/ui/explorer.py:144-146]().
* Block number tokens (`BlockNumberToken`) and operand tokens (`MicroOperandToken` of type `mop_b`) resolve block indices and reposition the `MicrocodeView` to the target block header [plugins/lucid/ui/explorer.py:148-154]().

```mermaid
graph TD
    Click["User Double-Click Event"] --> ActPos["MicrocodeExplorer.activate_position"]
    ActPos --> CheckToken{"Token Type?"}
    CheckToken -->|AddressToken| JumpIDA["ida_kernwin.jumpto"]
    CheckToken -->|BlockNumberToken| JumpBlock["MicrocodeView.Jump to Block"]

    subgraph "Code Entity Space"
        ActPos["MicrocodeExplorer.activate_position"]
        CheckToken["MicrocodeText.get_token_at_position"]
        JumpIDA["ida_kernwin.jumpto"]
    end
```
*Sources: [plugins/lucid/ui/explorer.py:138-154]()*, [plugins/lucid/microtext.py:1-16]()

---

# Page: Pseudocode Synchronization and Highlighting

# Pseudocode Synchronization and Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/ui/sync.py](plugins/lucid/ui/sync.py)

</details>



## Purpose and Scope

This page details the implementation of pseudocode synchronization and line highlighting within the Lucid plugin (`plugins/lucid/ui/sync.py` [plugins/lucid/ui/sync.py:1-320]()). Lucid establishes a bidirectional cursor and selection synchronization mechanism between its custom Microcode Explorer view and IDA Pro's native Hex-Rays pseudocode views (`vdui`). Because IDAPython lacks built-in high-level view-sync abstractions for hexrays windows, Lucid implements a custom event-driven synchronization engine utilizing Hex-Rays hooks (`ida_hexrays.Hexrays_Hooks`), IDA user interface hooks (`ida_kernwin.UI_Hooks`), cached `vdui` contexts, and line-to-address/citem maps.

Sources: `plugins/lucid/ui/sync.py:1-320`

---

## MicroCursorHighlight Architecture

The central controller for all synchronization and rendering operations is the `MicroCursorHighlight` class (`plugins/lucid/ui/sync.py:22` [plugins/lucid/ui/sync.py:22-22]()). It wraps two inner hook subclasses—`HxeHooks` (subclassing `ida_hexrays.Hexrays_Hooks` [plugins/lucid/ui/sync.py:24-24]()) and `UIHooks` (subclassing `ida_kernwin.UI_Hooks` [plugins/lucid/ui/sync.py:32-32]())—to intercept user cursor navigation, window lifecycle events, and line-rendering callbacks.

```mermaid
graph TD
    subcode["plugins/lucid/ui/sync.py"]
    subgraph NaturalLanguageSpace["Synchronization Architecture"]
        Controller["MicrocodeExplorer Controller"] --> Model["MicrocodeExplorerModel Model"]
        Model -->|position_changed signal| Highlight["MicroCursorHighlight"]
        Highlight -->|HxeHooks| HexRays["Hex-Rays Pseudocode View (vdui)"]
        Highlight -->|UIHooks get_lines_rendering_info| IDA["IDA Pro Renderer"]
        HexRays -->|hxe_curpos / hxe_refresh| Highlight
    end
```
*Figure 1: High-level architectural flow of `MicroCursorHighlight` bridging the model, Hex-Rays hooks, and the IDA rendering engine.*

Sources: `plugins/lucid/ui/sync.py:22-66`, `plugins/lucid/ui/sync.py:136-184`

---

## Hook Subsystems: HxeHooks and UIHooks

The `MicroCursorHighlight` class instantiates and manages two event hook handlers during its initialization (`plugins/lucid/ui/sync.py:49-58` [plugins/lucid/ui/sync.py:49-58]()):

1. **`HxeHooks` (`ida_hexrays.Hexrays_Hooks`)**:
   - `curpos(vdui)` [plugins/lucid/ui/sync.py:25-26](): Intercepts cursor movement inside any open Hex-Rays pseudocode window. It updates active addresses using `_get_active_vdui_addresses(vdui)` and drives controller selection via `self.controller.select_address(...)` [plugins/lucid/ui/sync.py:154-173]().
   - `refresh_pseudocode(vdui)` [plugins/lucid/ui/sync.py:27-28](): Triggers when a pseudocode window is re-analyzed or refreshed, invoking `_sync_microtext(vdui)` if the current function address drifts [plugins/lucid/ui/sync.py:146-152]().
   - `close_pseudocode(vdui)` [plugins/lucid/ui/sync.py:29-30](): Cleans up internal cached item and address maps for the closed `vdui` instance [plugins/lucid/ui/sync.py:136-144]().

2. **`UIHooks` (`ida_kernwin.UI_Hooks`)**:
   - `get_lines_rendering_info(lines_out, widget, lines_in)` [plugins/lucid/ui/sync.py:33-34](): Intercepts text line rendering across IDA widgets. When a pseudocode window or tracked microcode widget requests line rendering, it dispatches to `_highlight_hexrays` or `_highlight_microcode` [plugins/lucid/ui/sync.py:174-183]().

```mermaid
graph TD
    subcode["plugins/lucid/ui/sync.py"]
    subgraph CodeEntitySpace["Hook Event Routing"]
        HxeHooks["MicroCursorHighlight.HxeHooks"] -->|curpos| HxeCurpos["MicroCursorHighlight.hxe_curpos"]
        HxeHooks -->|refresh_pseudocode| HxeRefresh["MicroCursorHighlight.hxe_refresh_pseudocode"]
        HxeHooks -->|close_pseudocode| HxeClose["MicroCursorHighlight.hxe_close_pseudocode"]
        UIHooks["MicroCursorHighlight.UIHooks"] -->|get_lines_rendering_info| RenderLines["MicroCursorHighlight.render_lines"]
        RenderLines -->|BWN_PSEUDOCODE| HighlightHex["_highlight_hexrays"]
        RenderLines -->|_code_widget| HighlightMicro["_highlight_microcode"]
    end
```
*Figure 2: Event routing from IDA and Hex-Rays hooks into `MicroCursorHighlight` methods.*

Sources: `plugins/lucid/ui/sync.py:22-66`, `plugins/lucid/ui/sync.py:136-184`

---

## Vdui Caching, Line-to-EA Maps, and Citem Mappings

To correlate microcode instructions with C-tree items and effective addresses (`ea`), Lucid maintains cached mappings per `vdui` instance. Because querying Hex-Rays mappings on every cursor tick introduces substantial overhead, `MicroCursorHighlight` caches item maps (`_item_maps`) and address maps (`_address_maps`) [plugins/lucid/ui/sync.py:40-41]().

- **`_cache_active_vdui()`**: Enumerates all active pseudocode windows using `get_all_vdui()` from `lucid.util.hexrays` [plugins/lucid/ui/sync.py:189-195]().
- **Address and Item Mapping**: Utilizes helper functions `map_line2citem` and `map_line2ea` from `lucid.util.hexrays` to construct dictionary structures mapping line numbers in the pseudocode viewer to sets of effective addresses and C-tree item indices (`citem`) [plugins/lucid/ui/sync.py:5]() [plugins/lucid/ui/sync.py:40-41]().

When the user moves the cursor in the Microcode Explorer, `refresh_hexrays_cursor()` computes the matching line number in the cached `vdui` address map and repositions the Hex-Rays pseudocode view cursor using `ida_kernwin.jumpto()` [plugins/lucid/ui/sync.py:96-131]().

Sources: `plugins/lucid/ui/sync.py:5`, `plugins/lucid/ui/sync.py:40-41`, `plugins/lucid/ui/sync.py:96-131`, `plugins/lucid/ui/sync.py:189-195`

---

## Render Lines Painting (`render_lines`)

The `render_lines` callback acts as the painting gateway for both Hex-Rays pseudocode views and Lucid's custom microcode viewer widgets [plugins/lucid/ui/sync.py:174-183]().

```python
    def render_lines(self, lines_out, widget, lines_in):
        """
        (Event) IDA is about to render code viewer lines.
        """
        widget_type = ida_kernwin.get_widget_type(widget)
        if widget_type == ida_kernwin.BWN_PSEUDOCODE and self._sync_status:
            self._highlight_hexrays(lines_out, widget, lines_in)
        elif widget == self._code_widget:
            self._highlight_microcode(lines_out, widget, lines_in)
        return
```

- **`_highlight_hexrays`**: Modifies the color tags and background attributes of lines in active Hex-Rays pseudocode views (`ida_kernwin.BWN_PSEUDOCODE`) that correspond to the currently selected microcode effective address in the Lucid explorer model [plugins/lucid/ui/sync.py:178-180]().
- **`_highlight_microcode`**: Paints corresponding lines within Lucid's custom microcode text widget (`self._code_widget`) when synchronization is active [plugins/lucid/ui/sync.py:181-182]().

Sources: `plugins/lucid/ui/sync.py:32-35`, `plugins/lucid/ui/sync.py:174-183`

---

# Page: Sub-instruction Subtree Graph

# Sub-instruction Subtree Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/ui/subtree.py](plugins/lucid/ui/subtree.py)
- [screenshots/lucid_subtree.gif](screenshots/lucid_subtree.gif)

</details>



## Purpose and Scope

The Sub-instruction Subtree Graph viewer provides an interactive graphical representation of nested Hex-Rays microinstructions (`minsn_t`) and their operands (`mop_t`). Because Hex-Rays microcode frequently nests expressions into deep syntax trees, unfolding these components is essential for pattern matching, rule generalization, and microcode plugin development. 

The core implementation is encapsulated in `MicroSubtreeView`, which subclasses `ida_graph.GraphViewer` to build, layout, and render the node hierarchy within IDA Pro.

Sources: `[plugins/lucid/ui/subtree.py:10-36]()`

---

## Architecture and Launch Mechanism

The subtree view is launched from the Microcode Explorer interface when examining specific instructions. It initializes with a target instruction (`minsn_t`) and opens as a docked IDA graph window.

```mermaid
graph TD
    A["UserExplorerAction"] --> B["MicroSubtreeView.__init__"]
    B --> C["MicroSubtreeView.show"]
    C --> D["ida_kernwin.set_dock_pos"]
    C --> E["QtCore.QTimer.singleShot"]
    E --> F["MicroSubtreeView._center_graph"]
```
Sources: `[plugins/lucid/ui/subtree.py:39-50]()`

When `show()` is invoked, it calls the base `Show()` method, docks the graph window adjacent to the "Microcode Explorer", and schedules a single-shot Qt timer to center and zoom the graph appropriately (`[plugins/lucid/ui/subtree.py:44-50]`).

Sources: `[plugins/lucid/ui/subtree.py:44-50]()`

---

## Graph Construction and Recursive Traversal

Graph population happens lazily inside `OnRefresh()`, which triggers node insertion starting from the root instruction via `_insert_insn()`. Operands are subsequently unpacked recursively through `_insert_mop()`.

```mermaid
graph TD
    A["MicroSubtreeView.OnRefresh"] --> B["_insert_insn"]
    B --> C["AddNode"]
    B --> D["_insert_mop (insn.l)"]
    B --> E["_insert_mop (insn.r)"]
    B --> F["_insert_mop (insn.d)"]
    D --> G{"Operand Type mop.t"}
    G -->|mop_d| H["Recursion on mop.d.l, r, d"]
    G -->|mop_f| I["Recursion on mop.f.args"]
    G -->|mop_a| J["Recursion on mop.a"]
    G -->|mop_p| K["Recursion on mop.pair lop, hop"]
```
Sources: `[plugins/lucid/ui/subtree.py:72-114]`, `[plugins/lucid/ui/subtree.py:116-130]()`

### Key Functions and Methods

- `MicroSubtreeView.__init__(insn)`: Stores the root `minsn_t` reference and initializes the `GraphViewer` with `WINDOW_TITLE = "Sub-instruction Graph"` (`[plugins/lucid/ui/subtree.py:33-42]()`).
- `_center_graph()`: Adjusts the graph viewer location info (`ida_moves.graph_location_info_t`) to fit the window and clamp the zoom level to a maximum of `1.5` (`[plugins/lucid/ui/subtree.py:51-70]()`).
- `_insert_insn(insn)`: Generates text formatting using opcode names (`get_mcode_name`) and string representations (`_print()`), creates a graph node, and evaluates its left (`l`), right (`r`), and destination (`d`) operands (`[plugins/lucid/ui/subtree.py:106-114]()`).
- `_insert_mop(mop, parent)`: Inspects operand type (`mop.t`). It handles nested instructions (`mop_d`), argument lists (`mop_f`), address operands (`mop_a`), and operand pairs (`mop_p`), recursively adding nodes and edges back to the parent graph node (`[plugins/lucid/ui/subtree.py:72-104]()`).
- `OnGetText(node_id)`: Supplies node label strings and background color attributes to the IDA graph rendering engine (`[plugins/lucid/ui/subtree.py:132-133]()`).

Sources: `[plugins/lucid/ui/subtree.py:33-133]()`

---

# Page: Utility Layer

# Utility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/util/__init__.py](plugins/lucid/util/__init__.py)

</details>



The utility layer (`plugins/lucid/util/`) serves as the foundational integration bridge within Lucid, connecting low-level IDA Pro SDK APIs, Hex-Rays decompiler internals, and higher-level Python abstractions [plugins/lucid/util/__init__.py:1-1](). It encapsulates boilerplate operations, SDK version compatibility checks, text manipulation routines, and runtime reflection helpers used across the core plugin and user interface layers.

As a parent page, this document provides a high-level overview of the utility subsystems. For comprehensive technical breakdowns, refer to the child pages:
- [Hex-Rays Utilities](#5.1)
- [IDA and Python Helpers](#5.2)

---

## 5.1 Hex-Rays Utilities

The Hex-Rays utility module abstracts direct interaction with the Hex-Rays decompiler engine. It provides reliable mechanisms for extracting microcode (`mba_t`), inspecting and iterating through optimization and maturity levels (`MMAT_*`), querying active decompiler widget instances (`vdui_t`), and mapping abstract syntax tree (`ctree`) nodes back to disassembly effective addresses (`ea`) and text coordinates.

For details on microcode maturity reflection, widget enumeration, and ctree coordinate mapping, see [Hex-Rays Utilities](#5.1).

```mermaid
graph TD
    NaturalLanguageSpace["Hex-Rays Microcode & Ctree Engine"] --> CodeEntitySpace["plugins/lucid/util/"]
    
    subgraph CodeEntitySpace
        A["get_microcode"] --> B["mba_t"]
        C["get_all_vdui"] --> D["vdui_t"]
        E["ctree_mapping"] --> F["citem_t"]
    end
    
    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Sources: [plugins/lucid/util/__init__.py:1-1]()

---

## 5.2 IDA and Python Helpers

The IDA and Python helper module bridges native SDK callbacks with Python runtime paradigms. It manages feature availability gates (such as confirming Hex-Rays presence), processes IDA's colored text markup tags (`tag_text`), simplifies custom action registration via context wrappers (`IDACtxEntry`), manages UI event hooks (`UIHooks`), and implements hot-reload machinery for seamless development cycles (`reload_package`).

For details on action handling, UI hook management, and dynamic package reloading, see [IDA and Python Helpers](#5.2).

```mermaid
graph TD
    NaturalLanguageSpace["IDA Pro SDK & Python Runtime"] --> CodeEntitySpace["plugins/lucid/util/"]
    
    subgraph CodeEntitySpace
        G["hexrays_available"] --> H["DecompilerCheck"]
        I["tag_text"] --> J["MarkupParser"]
        K["IDACtxEntry"] --> L["ActionHandler"]
        M["reload_package"] --> N["HotReload"]
    end
    
    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Sources: [plugins/lucid/util/__init__.py:1-1]()

---

# Page: Hex-Rays Utilities

# Hex-Rays Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/util/hexrays.py](plugins/lucid/util/hexrays.py)

</details>



The Hex-Rays Utilities module (`plugins/lucid/util/hexrays.py`) acts as the primary programmatic bridge between the Lucid plugin and IDA Pro's Hex-Rays decompiler subsystem. It provides foundational wrappers for generating low-level microcode (`mba_t`), discovering active pseudocode windows (`vdui_t`), reflecting Hex-Rays enumeration constants (`MMAT`, `MOPT`, `MCODE`), and mapping decompilation text lines back to ctree items and effective addresses (`ea`).

---

## Microcode Retrieval and Window Discovery

To interact with the Hex-Rays engine, Lucid must frequently request microcode representation blocks and inspect open pseudocode views. 

### Microcode Generation (`get_microcode`)
The `get_microcode` function accepts an IDA function object (`func`) and a target maturity level (`maturity`) [plugins/lucid/util/hexrays.py:10-13](). It prepares decompilation ranges using `ida_hexrays.mba_ranges_t`, forces dirty cache marking via `ida_hexrays.mark_cfunc_dirty`, and invokes `ida_hexrays.gen_microcode` [plugins/lucid/util/hexrays.py:14-18](). If generation fails, it extracts the failure address and description from `hexrays_failure_t` and returns `None` [plugins/lucid/util/hexrays.py:19-22]().

### Window Enumeration (`get_all_vdui`)
The `get_all_vdui` function scans IDA's open workspace for visible Hex-Rays pseudocode widgets (named sequentially `Pseudocode-A` through `Pseudocode-Z`) [plugins/lucid/util/hexrays.py:24-43](). It retrieves the underlying view interface (`vdui_t`) using `ida_hexrays.get_widget_vdui` and filters for visibility before returning a dictionary of active windows [plugins/lucid/util/hexrays.py:39-45]().

```mermaid
graph TD
    A["get_microcode"] --> B["ida_hexrays.mba_ranges_t"]
    B --> C["ida_hexrays.mark_cfunc_dirty"]
    C --> D["ida_hexrays.gen_microcode"]
    D --> E{"Success?"}
    E -->|Yes| F["Return mba_t"]
    E -->|No| G["Log hexrays_failure_t and Return None"]

    H["get_all_vdui"] --> I["ida_kernwin.find_widget"]
    I --> J["ida_hexrays.get_widget_vdui"]
    J --> K{"Visible?"}
    K -->|Yes| L["Add to vdui dictionary"]
    K -->|No| M["Skip"]
```
Sources: [plugins/lucid/util/hexrays.py:10-45]()

---

## Maturity and Code Reflection

Lucid relies heavily on reflection to dynamically extract and categorize Hex-Rays internal enumeration types directly from the `ida_hexrays` module namespace.

### Reflection Constants
* **`MMAT`**: Sorted tuples of microcode maturity levels (`MMAT_*`) extracted from `ida_hexrays` [plugins/lucid/util/hexrays.py:51]().
* **`MOPT`**: Tuples of microcode operand types (`mop_*`) [plugins/lucid/util/hexrays.py:52]().
* **`MCODE`**: Sorted tuples of microcode instruction codes (`m_*`) [plugins/lucid/util/hexrays.py:53]().

### Helper Utilities
* `get_mcode_name(mcode)`: Translates an instruction opcode value to its string representation [plugins/lucid/util/hexrays.py:60-67]().
* `get_mopt_name(mopt)`: Translates an operand type value to its string representation [plugins/lucid/util/hexrays.py:69-76]().
* `get_mmat(mmat_name)` / `get_mmat_name(mmat)`: Bidirectional mapping between maturity enum values and their names [plugins/lucid/util/hexrays.py:78-94]().
* `diff_mmat(mmat_src, mmat_dst)`: Computes maturity progression, returning a `MatDelta` enum (`INCREASING`, `DECREASING`, or `NEUTRAL`) [plugins/lucid/util/hexrays.py:55-58, 102-111]().

```mermaid
graph TD
    A["ida_hexrays"] --> B["dir(ida_hexrays)"]
    B --> C["MMAT_filter"]
    B --> D["mop_filter"]
    B --> E["m_filter"]
    C --> F["MMAT Collection"]
    D --> G["MOPT Collection"]
    E --> H["MCODE Collection"]
    F --> I["get_mmat_name / get_mmat"]
    G --> J["get_mopt_name"]
    H --> K["get_mcode_name"]
```
Sources: [plugins/lucid/util/hexrays.py:51-111]()

---

## CTree Line and Address Mapping

To bridge the high-level C-tree representation with user-visible pseudocode lines and addresses, the module parses hidden formatting tokens embedded within Hex-Rays text streams.

### Lexing CItem Indexes (`lex_citem_indexes` & `map_line2citem`)
Hex-Rays embeds invisible text tokens (`COLOR_ADDR`) into the raw decompilation text stream [plugins/lucid/util/hexrays.py:134-138](). The `lex_citem_indexes` function scans a line of text for `ida_lines.COLOR_ON` followed by `ida_lines.COLOR_ADDR`, extracts the hex-encoded citem index anchor, verifies it against `ida_hexrays.ANCHOR_MASK` and `ida_hexrays.ANCHOR_CITEM`, and records the indices [plugins/lucid/util/hexrays.py:147-198](). 

`map_line2citem` iterates through every line of the decompilation text output to build a complete dictionary mapping line numbers to sets of citem indexes (`{int(line_number): set(citem_indexes)}`) [plugins/lucid/util/hexrays.py:117-145]().

### Address Mapping (`map_line2ea`)
Using the `line2citem` mapping generated above, `map_line2ea` correlates pseudocode line numbers directly with effective memory addresses (`ea`) by querying the function's `treeitems` collection [plugins/lucid/util/hexrays.py:200-215]().

```mermaid
graph TD
    A["decompilation_text"] --> B["map_line2citem"]
    B --> C["lex_citem_indexes"]
    C --> D["Scan COLOR_ON and COLOR_ADDR"]
    D --> E["Extract ANCHOR_CITEM"]
    E --> F["Return line2citem dictionary"]
    F --> G["map_line2ea"]
    G --> H["Resolve citems to cfunc.treeitems"]
    H --> G["Return line2ea mapping"]
```
Sources: [plugins/lucid/util/hexrays.py:117-215]()

---

# Page: IDA and Python Helpers

# IDA and Python Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lucid/util/ida.py](plugins/lucid/util/ida.py)
- [plugins/lucid/util/python.py](plugins/lucid/util/python.py)

</details>



## Purpose and Scope

The `lucid.util` package provides core integration primitives bridging Python code with IDA Pro's SDK and UI framework. Specifically, `plugins/lucid/util/ida.py` wraps low-level IDA decompiler checks, text color tag formatting, action handlers (`IDACtxEntry`), and UI hooks. Meanwhile, `plugins/lucid/util/python.py` supplies weak reference-based callback signaling (`register_callback`, `notify_callback`) and a recursive module hot-reloading engine (`reload_package`) designed to support rapid plugin development inside IDA.

Sources: [plugins/lucid/util/ida.py:1-62](), [plugins/lucid/util/python.py:1-151]()

---

## IDA Utilities (`plugins/lucid/util/ida.py`)

The IDA utility module provides functions and classes that interface directly with the `ida_kernwin`, `ida_hexrays`, `ida_lines`, and `ida_netnode` APIs.

### Decompiler Availability and Text Formatting

- **`hexrays_available()`**: Attempts to import `ida_hexrays` and initialize the decompiler plugin via `ida_hexrays.init_hexrays_plugin()` [plugins/lucid/util/ida.py:7-15](). Returns `True` if the Hex-Rays decompiler is present and operational.
- **`tag_text(text, color)`**: Wraps a given string with IDA color control characters (`ida_lines.COLOR_ON` and `ida_lines.COLOR_OFF`) to apply custom color formatting in IDA UI views [plugins/lucid/util/ida.py:17-21]().
- **`get_pdb_name()`**: Queries IDA's netnode storage for the `$ PE header` supstr at index `0xFFFFFFFFFFFFFFF7` to retrieve the PDB filename associated with the current database [plugins/lucid/util/ida.py:23-36]().

```mermaid
graph TD
    A["hexrays_available"] --> B["import ida_hexrays"]
    B --> C["ida_hexrays.init_hexrays_plugin"]
    D["tag_text"] --> E["ida_lines.COLOR_ON"]
    D --> F["ida_lines.COLOR_OFF"]
    G["get_pdb_name"] --> H["ida_netnode.netnode"]
    H --> I["supstr"]
```
Sources: [plugins/lucid/util/ida.py:7-36]()

### Action Handlers and UI Hooks

- **`IDACtxEntry`**: Subclass of `ida_kernwin.action_handler_t` acting as a generic context menu action handler [plugins/lucid/util/ida.py:38-41](). It delegates activation events to an injected `action_function(ctx)` callback [plugins/lucid/util/ida.py:43-52]() and enforces constant availability via `update()` returning `ida_kernwin.AST_ENABLE_ALWAYS` [plugins/lucid/util/ida.py:54-58]().
- **`UIHooks`**: Subclass of `ida_kernwin.UI_Hooks` providing boilerplate UI event interception points such as `ready_to_run()` [plugins/lucid/util/ida.py:60-62]().

```mermaid
graph TD
    J["IDACtxEntry"] --> K["ida_kernwin.action_handler_t"]
    J --> L["activate"]
    J --> M["update"]
    N["UIHooks"] --> O["ida_kernwin.UI_Hooks"]
    N --> P["ready_to_run"]
```
Sources: [plugins/lucid/util/ida.py:38-62]()

---

## Python and Callback Helpers (`plugins/lucid/util/python.py`)

The Python utility module handles decoupled event signaling through weak references and provides a robust package reloading mechanism for development environments.

### Weak Reference Callbacks

To prevent circular references and memory leaks when binding Python or Qt UI components to event sources, Lucid uses weak-reference callback registries:

- **`register_callback(callback_list, callback)`**: Registers either a bound instance method or a standalone function into a target `callback_list` using `weakref.ref` [plugins/lucid/util/python.py:17-33]().
- **`notify_callback(callback_list, *args)`**: Iterates over registered weak references, invoking active callables with `*args` [plugins/lucid/util/python.py:35-90](). It self-heals by purging dead object references or raising `RuntimeError` (handling deleted Qt C++ objects) during traversal [plugins/lucid/util/python.py:44-94]().

```mermaid
graph TD
    Q["register_callback"] --> R["weakref.ref"]
    S["notify_callback"] --> T["Loop callback_list"]
    T --> U{"Object alive?"}
    U -- Yes --> V["Invoke callback(*args)"]
    U -- No --> W["Cleanup dead reference"]
    V --> X{"RuntimeError / Qt deleted?"}
    X -- Yes --> W
```
Sources: [plugins/lucid/util/python.py:17-94]()

### Recursive Package Hot-Reloading

During development, updating plugin code without restarting IDA is vital. Lucid implements recursive module reloading via `reload_package`:

- **`reload_package(target_module)`**: Initiates recursive traversal starting from `target_module` [plugins/lucid/util/python.py:100-106]().
- **`_recurseive_reload(module, target_name, visited)`**: Scrutinizes module attributes via `dir(module)` [plugins/lucid/util/python.py:108-113](), ignoring built-in descriptors [plugins/lucid/util/python.py:109](). It identifies child modules or callables belonging to the target package name [plugins/lucid/util/python.py:121-138](), avoids re-visiting already processed modules [plugins/lucid/util/python.py:144-145](), skips IDA base plugin hooks (`__plugins__`) [plugins/lucid/util/python.py:140-142](), and finally executes `reload(module)` on the target [plugins/lucid/util/python.py:151]().

```mermaid
graph TD
    Y["reload_package"] --> Z["_recurseive_reload"]
    Z --> AA["dir module attributes"]
    AA --> AB{"Attribute type?"}
    AB -- Module/Callable --> AC{"In target package?"}
    AC -- Yes --> AD{"Already visited?"}
    AD -- No --> Z
    AC -- No --> AE["Skip attribute"]
    AD -- Yes --> AE
    AA --> AF["reload module"]
```
Sources: [plugins/lucid/util/python.py:100-151]()

---

# Page: Glossary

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