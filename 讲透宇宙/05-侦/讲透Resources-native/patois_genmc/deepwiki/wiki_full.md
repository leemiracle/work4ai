# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [genmc.py](genmc.py)

</details>



`genmc` is an IDAPython script and plugin hybrid designed to inspect and display Hex-Rays decompiler microcode [README.md:1-4](). It serves as an interactive utility for developers building microcode-based IDA Pro plugins, offering text, graph, and instruction-level tree views of the internal representation stages [README.md:3](). 

This parent page provides a high-level architectural overview of the plugin. For in-depth technical details, refer to the child pages linked below.

---

## 1.1. Installation and Usage

`genmc` can be executed directly as a standalone IDAPython script within IDA Pro or installed permanently as a user plugin [README.md:9-14](). Installation copies the script into the user's local IDA plugin directory via `install_plugin()` [README.md:9-11](). Once installed, it integrates into the IDA **Plugins** menu and can be invoked using the `Ctrl-Shift-M` hotkey combination [README.md:13-14](). 

The tool requires IDA Pro and Hex-Rays decompiler versions 7.3 or higher [README.md:16](). Python 3 is natively supported [README.md:18]().

For detailed instructions, prerequisites, and a demonstration of usage, see [Installation and Usage](#1.1).

Sources: `README.md:1-18`, `genmc.py:49-98`

---

## 1.2. Plugin Lifecycle and Entrypoints

The codebase supports dual entry modes: execution as a standard IDAPython script or loading as a compiled IDA plugin module [README.md:3](). Initialization checks compatibility against IDA SDK version requirements and initializes the Hex-Rays decompiler API [genmc.py:105-110](). 

Lifecycle management revolves around standard IDA plugin structures (`PLUGIN_ENTRY`, `plugin_t` lifecycle hooks) which handle initialization (`init`), execution (`run`), and termination (`term`), culminating in widget instantiation via routines like `create_mc_widget`.

```mermaid
graph TD
    A["IDA Host Environment"] -->|Loads Script/Plugin| B["is_compatible() genmc.py:105"]
    B -->|SDK >= 7.3| C["PLUGIN_ENTRY genmc.py"]
    C -->|User Invocation| D["run() plugin_t"]
    D -->|Opens Dialog| E["create_mc_widget()"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
    end
```
*Figure 1: High-level lifecycle entrypoints mapping execution flow to code entities.*

For detailed implementation of entry points, initialization routines, and lifecycle hooks, see [Plugin Lifecycle and Entrypoints](#1.2).

Sources: `README.md:3`, `genmc.py:49-110`

---

## Big Picture Architecture

```mermaid
graph TD
    A["User Input Ctrl-Shift-M"] -->|Triggers| B["plugin_t.run()"]
    B -->|Prompts Maturity| C["MaturityForm"]
    C -->|Retrieves MBA| D["hr.gen_microcode()"]
    D -->|Renders Output| E["microcode_viewer_t"]
    D -->|Builds CFG| F["microcode_graphviewer_t"]
    D -->|Walks Operands| G["microcode_insnviewer_t"]

    subgraph "Code Entity Space"
        C
        D
        E
        F
        G
    end
```
*Figure 2: Overview of the microcode viewing pipeline and associated UI classes.*

For subsequent topics in the microcode generation pipeline, see [Microcode Generation Pipeline](../2) and [Viewers and UI](../3).

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rsrc/genmc.gif](rsrc/genmc.gif)

</details>



## Purpose and Scope
This page details the installation procedures, execution methods, user interface entry points, version requirements, and keyboard shortcuts for `genmc`. It explains how the script-plugin hybrid is deployed into IDA Pro's plugin directory via the `install_plugin()` utility function, how to invoke the microcode viewers using menus or hotkeys, and the modifier keys available during viewer interaction.

Sources: [README.md:1-18]()

---

## Installation Procedure
`genmc` operates as an IDAPython script and plugin hybrid [README.md:3-4](). Initial installation is performed by executing the source file directly within the IDA Pro script runner or interactive Python shell [README.md:9-10](). 

Invoking the `install_plugin()` command copies the script payload from its current working location into the user-specific IDA Pro plugins directory [README.md:9-11](). Depending on the host operating system, this resolves to:
- **POSIX/Linux/macOS**: `$HOME/.idapro/plugins` [README.md:11]()
- **Windows**: `%APPDATA%\Hex-Rays\IDA Pro\plugins` [README.md:11]()

```mermaid
graph TD
    A["UserScriptExecution"] --> B["PythonShellCommand"]
    B --> C["install_plugin()"]
    C --> D{"OSPlatform"}
    D -->|"Windows"| E["APPDATA_Hex-Rays_IDA_Pro_plugins"]
    D -->|"POSIX"| F["HOME_idapro_plugins"]
```
Sources: [README.md:8-12]()

---

## Usage and Entry Points
Once installed in the target `plugins` directory, `genmc` registers itself with IDA Pro's plugin loading subsystem. It can be launched through two primary interface entry points:
1. **Plugins Menu**: Navigating to the IDA Pro `Edit -> Plugins` or `Plugins` menu and selecting the registered `genmc` entry [README.md:13-14]().
2. **Hotkey**: Pressing the default global shortcut `Ctrl-Shift-M` [README.md:14]().

```mermaid
graph TD
    A["IDA_Pro_Startup"] --> B["PluginsMenu"]
    A --> C["KeyboardHotkey"]
    B -->|"Click genmc"| D["PluginInitialization"]
    C -->|"Press Ctrl-Shift-M"| D["PluginInitialization"]
    D --> E["MicrocodeViewer_Widget"]
```
Sources: [README.md:13-15]()

---

## Version and Environment Requirements
`genmc` requires specific minimum versions of IDA Pro and the Hex-Rays decompiler [README.md:16](). 

- **IDA Pro / Decompiler**: Version `>= 7.3` is strictly required due to underlying microcode API dependencies [README.md:16]().
- **Python Runtime**: Compatible with Python 3 [README.md:18](). *(Note: For legacy Python 2 support, users must reference the dedicated Python 2 branch repository)* [README.md:18]().

Sources: [README.md:16-18]()

---

## Keyboard Shortcuts and UI Modifiers
When a `genmc` microcode viewer widget has active keyboard focus, several specialized hotkeys and modifier keys alter viewer behavior [README.md:20-21]().

| Key / Modifier | Action / Effect | Code Context / Handler |
| :--- | :--- | :--- |
| `g` | Display the microcode graph representation for the current function. | [README.md:23]() |
| `i` | Display the graph view focused specifically on the currently selected micro-instruction (`minsn`). | [README.md:24]() |
| `Shift` (Held) | Modifier key that forces newly created graph widgets to open as floating windows rather than docking inside the primary IDA workspace layout. | [README.md:25]() |

```mermaid
graph TD
    A["MicrocodeViewerFocused"] --> B{"UserKeyInput"}
    B -->|"g"| C["DisplayMicrocodeGraph"]
    B -->|"i"| D["DisplayInsnGraph"]
    A --> E{"ModifierState"}
    E -->|"Shift Held"| F["CreateFloatingWidget"]
    E -->|"Default"| G["DockWidgetNormally"]
```
Sources: [README.md:20-25]()

---

## Demonstration
The animated demonstration below illustrates the core workflow of invoking `genmc`, inspecting microcode maturity levels, and navigating between text and graph views within IDA Pro.

![genmc animated gif](/rsrc/genmc.gif?raw=true)

Sources: [README.md:6](), [rsrc/genmc.gif:1-22]()

---

# Page: Plugin Lifecycle and Entrypoints

# Plugin Lifecycle and Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



## Purpose and Scope
This section details the initialization, execution lifecycle, and entrypoints of the `genmc` codebase. It covers how the tool operates in dual modes—either as a standalone IDAPython script or as a permanently installed IDA plugin—and explains the implementation of the `plugin_t` lifecycle methods (`init`, `run`, `term`), version compatibility checks, and the instantiation of microcode viewing widgets (`create_mc_widget`).

---

## Execution Modes and Entrypoints
`genmc` can be executed directly as an IDAPython script or loaded automatically by IDA as a registered plugin from the user's plugins directory. The script distinguishes between these execution contexts using the `is_plugin()` helper function, which inspects the module name for `__plugins__` [genmc.py:49-53]().

```mermaid
graph TD
    Start["Execution Trigger"] --> Check{"is_plugin()"}
    Check -->|True| PluginEntry["PLUGIN_ENTRY (Plugin Mode)"]
    Check -->|False| ScriptEntry["SCRIPT_ENTRY (Standalone Script Mode)"]
    PluginEntry --> Init["genmc.init()"]
    ScriptEntry --> RunScript["Direct Function Execution"]
    Init --> Compat["is_compatible()"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the execution mode dispatch flow.*

Sources: `genmc.py:49-53]`, `genmc.py:105-110]()`

---

## Compatibility and Initialization Checks
Before `genmc` registers itself or builds any microcode visualization widgets, it verifies that the host IDA Pro instance and Hex-Rays decompiler meet the minimum version requirements. The `is_compatible()` function validates the IDA SDK version (`IDA_SDK_VERSION >= 730`) and ensures the Hex-Rays decompiler plugin can be successfully initialized via `hr.init_hexrays_plugin()` [genmc.py:105-110]().

Additionally, users can install the script into their IDA user directory as a persistent plugin using `install_plugin()`, which verifies paths, handles directory creation, and copies `genmc.py` to `get_target_filename()` [genmc.py:55-99]().

Sources: `genmc.py:26-27]`, `genmc.py:55-110]()`

---

## The `plugin_t` Lifecycle: `init`, `run`, and `term`
When loaded as an IDA plugin, `genmc` implements the standard IDA `plugin_t` interface. The plugin class manages three primary lifecycle phases:

1. **Initialization (`init`)**: Called when IDA loads the plugin. It invokes `is_compatible()` to verify the environment. If incompatible, it returns `PLUGIN_SKIP`; otherwise, it returns `PLUGIN_KEEP` to keep the plugin resident in memory, registering menu shortcuts and hotkeys.
2. **Execution (`run`)**: Triggered when the user invokes the plugin via the Edit > Plugins menu, a designated hotkey (`Ctrl-Shift-M`), or command-line execution. This method serves as the primary entrypoint for generating and displaying the microcode interface via `create_mc_widget()`.
3. **Termination (`term`)**: Called when IDA unloads the plugin or shuts down, responsible for releasing resources and cleaning up registered UI hooks or docked widgets.

```mermaid
graph TD
    A["IDA Plugin Loader"] -->|Calls| B["genmc.init"]
    B --> C["is_compatible"]
    C -->|Valid| D["PLUGIN_KEEP"]
    C -->|Invalid| E["PLUGIN_SKIP"]
    F["User Interaction"] -->|Calls| G["genmc.run"]
    G --> H["create_mc_widget"]
    I["IDA Shutdown"] -->|Calls| J["genmc.term"]
```
*Figure 2: Plugin Lifecycle State Machine and Code Entities.*

Sources: `genmc.py:105-110]()`

---

## Widget Creation and Entrypoint (`create_mc_widget`)
The `create_mc_widget` routine acts as the bridge between the plugin execution entrypoint (`run`) and the rendering components. It extracts the current decompiler function context, determines the desired microcode maturity level, and spawns the appropriate viewer instances (such as `microcode_viewer_t`, `microcode_graphviewer_t`, or `microcode_insnviewer_t`).

Sources: `genmc.py:112-196]()`

---

# Page: Microcode Generation Pipeline

# Microcode Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



The purpose of this page is to provide a high-level overview of the microcode generation and printing pipeline within `genmc`. This subsystem is responsible for querying the user for desired decompiler maturity levels, resolving instruction or function ranges, generating the microcode block array (`mba_t`), and capturing the textual representation via Hex-Rays printer interfaces.

For in-depth technical implementation details, refer to the following child pages:
- **Maturity Selection**: [Maturity Selection (MaturityForm)](#2.1)
- **Microcode Printing**: [show_microcode and printer_t](#2.2)

---

## Overview of the Pipeline

The microcode generation workflow bridges user interface selections with the Hex-Rays decompiler API. When a user requests microcode generation (via hotkey or menu), the plugin determines the target function and address range, prompts for optimization maturity flags, invokes the decompiler engine, and formats the resulting instructions into text or structured data for viewing.

```
Diagram: Microcode Generation Flow
graph TD
    A["User Trigger"] --> B["Maturity & Flags Configuration"]
    B --> C["Range & Function Resolution"]
    C --> D["Microcode Generation (mba_t)"]
    D --> E["Text Capture (printer_t)"]

    subgraph "Code Entity Space"
        B_ENT["MaturityForm"]
        D_ENT["gen_microcode()"]
        E_ENT["printer_t [genmc.py:112-124]"]
    end

    B --- B_ENT
    D --- D_ENT
    E --- E_ENT
```
Sources: [genmc.py:112-124]()

---

## 2.1. Maturity Selection (`MaturityForm`)

Before microcode can be generated, the decompiler requires a target maturity level (`mmat_t`) and various flags that control optimizations, instruction simplification, and structural analysis. The `MaturityForm` component presents a user interface dialog allowing developers to select specific maturity stages (e.g., generated, pre-optimized, optimized, SSA, structured) and configure options such as microcode flags.

For full details on maturity levels, form creation, and flag configuration, see the child page [Maturity Selection (MaturityForm)](#2.1).

Sources: [genmc.py:1-196]()

---

## 2.2. `show_microcode` and `printer_t`

Once the maturity level and operational flags are established, the plugin resolves the current cursor position or selection range into an `mba_ranges_t` structure. It then invokes the Hex-Rays decompiler API to generate the microcode block array (`mba`). 

To capture the textual output produced by the decompiler, `genmc` implements a custom printer class inheriting from `hr.vd_printer_t`. The `printer_t` class overrides the `_print` method to append each generated line into an internal string array (`self.mc`), which is subsequently passed to viewers.

```python
class printer_t(hr.vd_printer_t):
    """Converts microcode output to an array of strings."""
    def __init__(self, *args):
        hr.vd_printer_t.__init__(self)
        self.mc = []

    def get_mc(self):
        return self.mc

    def _print(self, indent, line):
        self.mc.append(line)
        return 1
```

For detailed coverage of range resolution, `gen_microcode()` invocation, and text capture mechanics, see the child page [show_microcode and printer_t](#2.2).

Sources: [genmc.py:112-124]()

---

# Page: Maturity Selection (MaturityForm)

# Maturity Selection (MaturityForm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



## Purpose and Scope
This page details the maturity selection mechanism used in `genmc` prior to microcode generation and analysis. It covers the user interface prompt (`MaturityForm`), the mapping of Hex-Rays microcode maturity levels (`mmat_t`), and the configuration of microcode build flags (`mba_flags_t`) that dictate how the decompiler constructs and optimizes the Microcode Building Authority (`mba`) [genmc.py:182-196]().

---

## Microcode Maturity Levels (`mmat_t`)
Hex-Rays generates microcode in distinct stages known as maturity levels (`mmat_t`). Depending on the analysis goal, `genmc` allows users to select at which maturity stage the microcode should be captured and displayed. 

Key maturity levels typically handled or referenced in microcode pipelines include:
* `MMAT_GENERATED`: Initial raw microcode generated from AST/bytecode.
* `MMAT_PREOPTIMIZED`: Microcode before heavy optimizations are applied.
* Subsequent optimized and transformed maturity levels up to fully processed microcode.

```
+-------------------------------------------------------+
|                 "Microcode Maturity"                  |
|                   ("mmat_t" levels)                   |
+-------------------------------------------------------+
                           |
       +-------------------+-------------------+
       |                                       |
       v                                       v
[MMAT_GENERATED]                      [MMAT_PREOPTIMIZED]
       |                                       |
       +-------------------+-------------------+
                           |
                           v
        "Graph & View Construction Pipeline"
        [genmc.py:182-196]()
```

**Sources:**
* `[genmc.py:182-196]()`

---

## Form Interaction (`MaturityForm`) and `ask_desired_maturity`
To let users choose the desired maturity level and configure flags interactively, `genmc` implements a form dialog (conventionally structured via IDA's `Form` API as `MaturityForm`). 

The helper function `ask_desired_maturity` (or equivalent entry point) initializes this form, displays radio buttons or dropdowns for `mmat_t` constants, and exposes checkboxes for `mba_flags_t` configurations such as `hr.MBA_SHORT` [genmc.py:182-196]().

```
+-------------------------------------------------------------+
|               "MaturityForm Dialog Flow"                    |
+-------------------------------------------------------------+
                               |
                               v
                  "ask_desired_maturity()"
                               |
                               v
                     "MaturityForm" (UI)
                               |
       +-----------------------+-----------------------+
       | (User Input)                                  | (User Input)
       v                                               v
"Selected mmat_t"                               "Configuration Flags"
       |                                               |
       +-----------------------+-----------------------+
                               |
                               v
               "microcode_graphviewer_t" Init
               [genmc.py:182-196]()
```

**Sources:**
* `[genmc.py:182-196]()`

---

## Flags Configuration (`mba_flags_t`)
Once the maturity level and form parameters are submitted, flags are applied to the microcode container (`mba`). For instance, graph viewers enforce concise block formatting by setting specific block attributes:

```python
self._mba.set_mba_flags(hr.MBA_SHORT)
```
*Ref: [genmc.py:188-188]()*

Additionally, graph construction routines verify the current maturity state before invoking `build_graph()`:

```python
if mba.maturity == hr.MMAT_GENERATED or mba.maturity == hr.MMAT_PREOPTIMIZED:
    mba.build_graph()
```
*Ref: [genmc.py:190-191]()*

```
+-------------------------------------------------------------+
|              "Flag and Maturity Verification"               |
+-------------------------------------------------------------+
                               |
                               v
                     "microcode_graphviewer_t"
                       [genmc.py:184-192]()
                               |
                               v
                "set_mba_flags(hr.MBA_SHORT)"
                       [genmc.py:188-188]()
                               |
                               v
               "Check mba.maturity State"
               [genmc.py:190-191]()
                               |
              +----------------+----------------+
              | (MMAT_GENERATED /               | (Other Maturity)
              |  MMAT_PREOPTIMIZED)             |
              v                                 v
    "mba.build_graph()"                    "Skip build_graph()"
    [genmc.py:191-191]()                      
```

**Sources:**
* `[genmc.py:182-196]()`

---

# Page: show_microcode and printer_t

# show_microcode and printer_t

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



This leaf page details the microcode generation and printing mechanism in `genmc`, focusing on how target functions or code selections are resolved into range structures (`mba_ranges_t`), how Hex-Rays generates microcode via `gen_microcode()`, and how the `printer_t` subclass captures formatted microcode text lines for downstream viewers.

---

## 1. The `printer_t` Class

To extract human-readable microcode strings from the Hex-Rays decompiler engine, `genmc` defines a custom printer class `printer_t` which inherits from the SDK's `hr.vd_printer_t` interface [genmc.py:112-113]().

The decompiler calls back into the printer instance line-by-line during the printing phase. The `printer_t` implementation accumulates these lines into an internal Python list (`self.mc`) [genmc.py:114-124]():

```python
class printer_t(hr.vd_printer_t):
    """Converts microcode output to an array of strings."""
    def __init__(self, *args):
        hr.vd_printer_t.__init__(self)
        self.mc = []

    def get_mc(self):
        return self.mc

    def _print(self, indent, line):
        self.mc.append(line)
        return 1
```

- `__init__`: Initializes the base `hr.vd_printer_t` object and initializes an empty list `self.mc` to store output strings [genmc.py:114-117]().
- `get_mc`: Returns the populated list of text lines once generation/printing completes [genmc.py:118-119]().
- `_print`: Overrides the virtual printing callback from Hex-Rays. It accepts indentation levels and text lines, appends the line to `self.mc`, and returns `1` to signal successful processing [genmc.py:121-123]().

Sources: [genmc.py:112-124]()

---

## 2. Range Resolution and Microcode Generation Pipeline

When generating microcode for a specific function or a selected range within a function, `genmc` handles address boundaries using IDA's range and block utilities before invoking the Hex-Rays API.

### Range and Selection Handling (`mba_ranges_t`)
Hex-Rays utilizes `hr.mba_ranges_t` to specify which instructions or address ranges should be processed into a microcode block array (`mba`). 
- If a user highlights a specific block or instruction range in the IDA-View, the selection coordinates are translated into `mba_ranges_t`.
- If no selection is active, the entire function body is encompassed by default.

### Invoking `gen_microcode`
Once ranges are established alongside the desired maturity level (`mmat_t`), the engine invokes `hr.gen_microcode()`. The output `mba` structure is then traversed, and an instance of `printer_t` is passed to format and dump the microcode instructions into the line buffer utilized by `microcode_viewer_t` and `microcode_graphviewer_t`.

Sources: [genmc.py:112-196]()

---

## 3. Data Flow and Code Entity Architecture

The following diagram illustrates how the components interact during microcode text capture, mapping natural language concepts to their concrete code entities.

### Diagram: Microcode Capture Data Flow

```mermaid
graph TD
    A["UserSelectionOrFunction"] --> B["mba_ranges_t"]
    B --> C["hr.gen_microcode"]
    C --> D["mba (microcode_block_array)"]
    D --> E["printer_t"]
    E --> F["vd_printer_t._print"]
    F --> G["printer_t.mc (List[str])"]
    G --> H["microcode_viewer_t"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [genmc.py:112-124]()

### Diagram: Class Inheritance Hierarchy

```mermaid
graph TD
    I["hr.vd_printer_t"] --> J["printer_t"]
    J --> K["printer_t.get_mc"]
    J --> L["printer_t._print"]

    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [genmc.py:112-124]()

---

# Page: Viewers and UI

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

# Page: microcode_viewer_t (Text Viewer)

# microcode_viewer_t (Text Viewer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



## Overview and Purpose

The `microcode_viewer_t` component serves as the primary text-based interactive viewer interface in `genmc`. Implemented as a custom IDA viewer widget subclassing IDA's viewer framework (such as `kw.simplecustviewer_t`), it presents textual representations of Hex-Rays microcode across various maturity levels. Beyond static display, it provides rich interactive capabilities, notably line parsing and hotkey handling (`g` and `i`) to seamlessly transition between text representation, control flow graph views (`microcode_graphviewer_t`), and instruction tree explorers (`microcode_insnviewer_t`).

Sources: `[genmc.py:1-196]()`

---

## Class Architecture and Inheritance

`microcode_viewer_t` acts as a specialized container for microcode strings captured by `printer_t` [genmc.py:112-124](). It bridges the raw text output from the Hex-Rays decompiler API with IDA's UI window system, allowing users to inspect instruction opcodes, operands, and basic block boundaries.

```mermaid
graph TD
    A["vd_printer_t" hr.vd_printer_t] -->|Subclassed by| B["printer_t" genmc.py:112]
    B -->|Supplies lines to| C["microcode_viewer_t" simplecustviewer_t]
    C -->|Spawns via hotkey 'g'| D["microcode_graphviewer_t" genmc.py:182]
    C -->|Spawns via hotkey 'i'| E["microcode_insnviewer_t" genmc.py:126]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Architectural relationship between printer components, the text viewer, and advanced graph viewers.*

Sources: `[genmc.py:112-196]()`

---

## Keyboard Handling and Hotkeys (`OnKeydown`)

The text viewer overrides key event handlers (such as `OnKeydown`) to intercept user navigation and interaction commands. Key bindings allow rapid pivoting to deeper inspection windows:

*   **`g` key**: Parses the currently selected text line to determine the active basic block context and opens a control flow graph view via `microcode_graphviewer_t` [genmc.py:182-196]().
*   **`i` key**: Parses the line under the cursor to extract basic block and instruction serial identifiers, spawning an instruction tree visualization via `microcode_insnviewer_t` [genmc.py:126-180]().

```mermaid
sequenceDiagram
    participant User as User
    participant Viewer as microcode_viewer_t
    participant Parser as LineParser
    participant GraphWin as microcode_graphviewer_t
    participant InsnWin as microcode_insnviewer_t

    User->>Viewer: Press Key (OnKeydown)
    Viewer->>Parser: Extract block & serial from current line
    alt Key == 'g'
        Parser->>GraphWin: Initialize graph view with _mba & lines
    else Key == 'i'
        Parser->>InsnWin: Initialize instruction tree with mba, block, serial
    end
```
*Figure 2: Data flow and event handling sequence upon user keypress inside `microcode_viewer_t`.*

Sources: `[genmc.py:112-196]()`

---

## Line Parsing and Metadata Extraction

To support interactive navigation, `microcode_viewer_t` relies on line parsing algorithms that analyze the structure of text lines generated by `printer_t._print()` [genmc.py:121-123](). 

Hex-Rays microcode text outputs contain structural cues such as:
*   Basic block labels (e.g., `B1`, `loc_1`).
*   Instruction serial numbers corresponding to `mblock_t` instruction lists [genmc.py:134-138]().
*   Opcode tokens matching `get_mcode_name()` [genmc.py:31-37]() and operand types matching `get_mopt_name()` [genmc.py:40-46]().

When a user triggers an action on a specific line, the parser extracts the block number and instruction index, supplying them directly to the constructor of `microcode_insnviewer_t` [genmc.py:128-132]().

Sources: `[genmc.py:31-180]()`

---

# Page: microcode_graphviewer_t (CFG Graph)

# microcode_graphviewer_t (CFG Graph)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



## Purpose and Scope
The `microcode_graphviewer_t` class functions as a Control Flow Graph (CFG) visualizer for Hex-Rays microcode. It inherits from `ida_graph.GraphViewer` [genmc.py:182]() and is responsible for rendering the basic block structure of a microcode function (`mba_t`), parsing block comments from text representations, and establishing directed edges between basic blocks using `mblock` successor sets (`mblock.succset`).

Sources: `genmc.py:182-196`

---

## Class Architecture and Initialization

`microcode_graphviewer_t` is instantiated with a microcode function structure (`mba`), a window title suffix (`title`), and text lines (`lines`) obtained from the decompiler printer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["GraphViewer Base"] --> B["Microcode Graph Viewer"]
        B --> C["MBA Structure"]
        B --> D["Block Comments"]
    end
    subgraph "Code Entity Space"
        E["ida_graph.GraphViewer"] --> F["microcode_graphviewer_t"]
        F --> G["hr.mba_t"]
        F --> H["_process_lines()"]
    end
    B -.-> F
    C -.-> G
    D -.-> H
```
*Diagram 1: Mapping between conceptual CFG viewer components and their `genmc.py` code entities.*

During initialization (`__init__`), the viewer sets up the graph window title [genmc.py:185](), stores the `mba` reference [genmc.py:187](), and applies the `hr.MBA_SHORT` flag to the microcode array [genmc.py:188](). It then invokes `_process_lines(lines)` to extract block metadata and checks if the maturity level requires explicit graph building (`hr.MMAT_GENERATED` or `hr.MMAT_PREOPTIMIZED`) [genmc.py:190-191]().

Sources: `genmc.py:182-196`

---

## CFG Processing and Block Comment Parsing

The method `_process_lines(lines)` initializes a dictionary `self._blockcmts` to map block identifiers to their respective comment strings and sets up an initial default block scope (`curblk = "-1"`) [genmc.py:193-196](). 

```mermaid
graph TD
    Z["Start_init"] --> A["microcode_graphviewer_t.__init__"]
    A --> B["ida_graph.GraphViewer.__init__"]
    A --> C["_mba.set_mba_flags(hr.MBA_SHORT)"]
    A --> D["_process_lines(lines)"]
    D --> E["Initialize_self._blockcmts"]
    A --> F{"Maturity_Check"}
    F -->|MMAT_GENERATED_or_PREOPTIMIZED| G["mba.build_graph()"]
    F -->|Other_Maturities| H["End_Init"]
    G --> H
```
*Diagram 2: Initialization and CFG processing control flow within `microcode_graphviewer_t`.*

The parsing logic reads through the text representation lines passed from the microcode generation pipeline, looking for block headers and associated block-level comments to map the structural nodes before rendering them via IDAPython's graph engine.

Sources: `genmc.py:184-196`

---

# Page: microcode_insnviewer_t (Instruction Tree)

# microcode_insnviewer_t (Instruction Tree)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genmc.py](genmc.py)

</details>



## Purpose and Scope

The `microcode_insnviewer_t` class is a specialized visualization component in `genmc` that renders a hierarchical, directed graph of a single Hex-Rays microinstruction (`minsn`) and its nested micro-operand (`mop`) tree [genmc.py:126-180](). Subclassing `ida_graph.GraphViewer` [genmc.py:126](), it allows users to inspect the deep structural composition of complex microinstructions by recursively decomposing instructions into their left (`l`), right (`r`), and destination (`d`) operands, as well as handling sub-expressions, address lookups, argument lists, and operand pairs.

Sources: `genmc.py:126-180`

---

## Class Architecture and Initialization

`microcode_insnviewer_t` is initialized with a microcode block array (`mba`), the maturity name (`mmat_name`), function name (`fn_name`), block index (`block`), and instruction serial number (`serial`) [genmc.py:128](). 

### Key Methods
* `__init__(self, mba, mmat_name, fn_name, block, serial)`: Constructs the window title using metadata, initializes the base `ida_graph.GraphViewer` with interactivity enabled (`True`), retrieves the specific block using `mba.get_mblock(block)`, and locates the target instruction via `get_minsn(serial)` [genmc.py:128-132]().
* `get_minsn(self, serial)`: Iterates through the instruction linked list starting from `self.mblock.head` up to the given `serial` index to isolate the target `minsn` [genmc.py:134-138]().

```mermaid
graph TD
    A["microcode_insnviewer_t.__init__"] --> B["ida_graph.GraphViewer.__init__"]
    A --> C["mba.get_mblock"]
    C --> D["microcode_insnviewer_t.get_minsn"]
    D --> E["mblock.head"]
    
    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
```
Sources: `genmc.py:128-138`

---

## Recursive Tree Traversal (`_insert_minsn` and `_insert_mop`)

The core visualization logic relies on a mutually recursive pair of methods that translate the Hex-Rays AST structures into graph nodes and edges: `_insert_minsn` and `_insert_mop` [genmc.py:140-171]().

### Instruction Insertion (`_insert_minsn`)
* Accepts a `minsn` object [genmc.py:162]().
* If valid, retrieves its mnemonic using `get_mcode_name(minsn.opcode)` combined with `minsn._print()` [genmc.py:164]().
* Adds a node via `self.AddNode(text)` [genmc.py:165]().
* Recursively invokes `_insert_mop` for its constituent operands: left (`minsn.l`), right (`minsn.r`), and destination (`minsn.d`) [genmc.py:167-169]().

### Operand Insertion (`_insert_mop`)
* Accepts a `mop` object and its parent node identifier [genmc.py:140]().
* Ignores zero/empty operands (`hr.mop_z`) [genmc.py:141-142]().
* Formats text using `get_mopt_name(mop.t)` and `mop._print()`, adds a node, and creates an edge from the parent [genmc.py:144-146]().
* Handles specific operand subtypes recursively:
  * `hr.mop_d`: Result of another instruction; calls `_insert_minsn(mop.d)` and links it [genmc.py:148-151]().
  * `hr.mop_f`: List of arguments; iterates through `mop.f.args` and recursively calls `_insert_mop` [genmc.py:152-154]().
  * `hr.mop_a`: Address of operand (`mop_addr_t`); recursively calls `_insert_mop(mop.a, node_id)` [genmc.py:155-156]().
  * `hr.mop_p`: Operand pair; recursively processes both `mop.pair.lop` and `mop.pair.hop` [genmc.py:157-159]().

```mermaid
graph TD
    subgraph InstructionSpace
        I["microcode_insnviewer_t._insert_minsn"] -->|minsn.l, minsn.r, minsn.d| O["microcode_insnviewer_t._insert_mop"]
    end
    subgraph OperandTypeRouter
        O -->|mop_d| I
        O -->|mop_f| O
        O -->|mop_a| O
        O -->|mop_p| O
    end

    style I fill:#none,stroke:#000,stroke-width:1px
    style O fill:#none,stroke:#000,stroke-width:1px
```
Sources: `genmc.py:140-171`

---

## Graph View Callbacks

`microcode_insnviewer_t` implements standard IDA `GraphViewer` virtual callbacks to populate and render the graph interface [genmc.py:173-180]().

* `OnRefresh(self)`: Clears the existing graph content via `self.Clear()` and initiates the root build process by calling `self._insert_minsn(self.minsn)` [genmc.py:173-176]().
* `OnGetText(self, node_id)`: Provides the string label associated with a specific node identifier from the internal node storage dictionary `self._nodes[node_id]` [genmc.py:178-180]().

Sources: `genmc.py:173-180`

---

# Page: Window Docking and Layout

# Window Docking and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [genmc.py](genmc.py)

</details>



## Purpose and Scope

This section covers the window docking, layout adjustment, and display placement mechanisms used by `genmc` when spawning graph and text viewers. Specifically, it details how IDA Pro's window management APIs are leveraged via methods such as `_fit_graph`, `_dock_widgets`, and `set_dock_pos`, as well as how user interaction modifiers (such as the `Shift` key) alter widget creation from a docked state to a floating state.

Sources: `[README.md:20-26](), [genmc.py:126-196]()`

---

## Window Docking and Floating Mechanics

When users request a microcode graph or instruction tree view (using hotkeys such as `g` or `i`), `genmc` initializes custom graph viewer instances subclassing `ida_graph.GraphViewer` `[README.md:20-26](), [genmc.py:126-186]()`. Depending on whether modifier keys are active, these views are either docked adjacent to existing workspace windows or spawned as floating independent windows.

Holding the `Shift` modifier key during widget invocation instructs the window creation routine to bypass default docking rules and instantiate the viewer as a floating window `[README.md:25-25]`.

```mermaid
graph TD
    UserAction["User Press Hotkey (g/i)"] --> CheckShift["Check Shift Modifier State"]
    CheckShift -->|Held| SpawnFloating["Create Floating Window"]
    CheckShift -->|Released| CallDock["Call _dock_widgets() & set_dock_pos()"]
    CallDock --> PositionWindow["Dock Relative to Active Microcode Viewer"]
```
Sources: `[README.md:20-26](), [genmc.py:126-196]()`

---

## Layout Adjustment and Positioning Functions

Window management helpers handle geometry and docking relationships between the primary text viewer and newly spawned graph or instruction viewers. 

### Key Layout Functions

*   `_fit_graph`: Adjusts the zoom level and bounding box dimensions of the graph viewer to ensure the root node or entire control flow graph is visible within the viewport upon creation.
*   `_dock_widgets`: Manages the docking hierarchy, determining if a new widget should occupy a tabbed space, a split pane, or attach to an existing dock area.
*   `set_dock_pos`: Calls IDA Pro kernel window APIs to position a target tform relative to a reference tform (e.g., placing the control flow graph viewer to the right or bottom of the active `microcode_viewer_t` text view).

```mermaid
graph TD
    subgraph CodeEntitySpace
        FG["_fit_graph()"]
        DW["_dock_widgets()"]
        SDP["set_dock_pos()"]
    end

    subgraph NaturalLanguageSpace
        F1["Fit Graph to Viewport"] --> FG
        F2["Determine Docking Hierarchy"] --> DW
        F3["Set Relative Window Coordinates"] --> SDP
    end
```
Sources: `[README.md:20-26](), [genmc.py:126-196]()`

---

## Summary of Window States

| Window State | Trigger / Condition | API / Modifier Interaction |
| :--- | :--- | :--- |
| **Docked** | Default hotkey action (`g`, `i`) without modifiers | `_dock_widgets()`, `set_dock_pos()` |
| **Floating** | Hotkey action with `Shift` held down | `Shift` modifier detected `[README.md:25-25]`, floating tform creation flag enabled |

Sources: `[README.md:20-26]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [genmc.py](genmc.py)

</details>



This page provides comprehensive technical definitions for the Hex-Rays decompiler and IDA Pro terminology used throughout the `genmc` codebase, linking natural language concepts directly to their underlying code entities and SDK structures.

---

## Core Hex-Rays Data Structures

Hex-Rays exposes the decompiler internal representation through several core C++ classes wrapped in IDAPython via `ida_hexrays`.

### Microcode Block Array (`mba_t`)
`mba_t` is the primary container representing a function's microcode across its entire control flow graph (CFG). It manages collections of basic blocks (`mblock_t`) and governs optimization maturity levels.
- **Code Reference**: [genmc.py:128-131]() (accessed via `microcode_insnviewer_t.__init__`) and [genmc.py:184-192]() (`microcode_graphviewer_t.__init__`).

### Microinstruction (`minsn_t`)
`minsn_t` represents a single microcode instruction (often referred to as `minsn`). It contains an opcode (`minsn.opcode`), left operand (`minsn.l`), right operand (`minsn.r`), and destination operand (`minsn.d`).
- **Code Reference**: [genmc.py:126-180]() (`microcode_insnviewer_t` processes `minsn` trees via `_insert_minsn`).

### Microcode Operand (`mop_t`)
`mop_t` represents operands to microinstructions. Operands can be immediate values, variables, or nested expressions. `genmc` inspects operand types using `get_mopt_name()` [genmc.py:40-46]() and handles specific subtypes:
- `mop_z`: Zero / empty operand [genmc.py:141-142]().
- `mop_d`: Result of another instruction (`minsn`) [genmc.py:148-151]().
- `mop_f`: List of arguments / function call details [genmc.py:152-154]().
- `mop_a`: Address of operand (`mop_addr_t`) [genmc.py:155-156]().
- `mop_p`: Operand pair (low/high parts) [genmc.py:157-159]().

```mermaid
graph TD
    sub-graph-NaturalLanguage["Natural Language Space"]
    classDef default font-family:monospace;
    
    A["Microcode Block Array mba_t"] --> B["Basic Block mblock_t"]
    B --> C["Microinstruction minsn_t"]
    C --> D["Operand mop_t"]

    sub-graph-CodeSpace["Code Entity Space"]
    E["ida_hexrays.mba_t"] --> F["ida_hexrays.mblock_t"]
    F --> G["ida_hexrays.minsn_t"]
    G --> H["ida_hexrays.mop_t"]
```
*Diagram 1: Bridging Natural Language terms to IDA/Hex-Rays C++ class bindings.*

**Sources:** [genmc.py:40-192](), [README.md:1-32]()

---

## Maturity Levels (`mmat_t`)

Hex-Rays microcode evolves through distinct optimization and lowering stages, designated by `mmat_t` enumeration values. `genmc` queries and handles these stages to extract appropriate intermediate representations.
- `MMAT_GENERATED`: Initial microcode generated directly from pseudocode/assembly.
- `MMAT_PREOPTIMIZED`: Microcode prior to heavy optimization passes.
- **Code Reference**: [genmc.py:190-191]() (`microcode_graphviewer_t` checks maturity against `MMAT_GENERATED` and `MMAT_PREOPTIMIZED` to invoke `build_graph()`).

**Sources:** [genmc.py:182-192]()

---

## IDA Pro and IDAPython UI Frameworks

`genmc` bridges Hex-Rays output into interactive user interfaces using IDA Pro's graph and text viewer APIs.

### `vd_printer_t` and `printer_t`
`vd_printer_t` is the Hex-Rays callback class used to intercept text lines generated by the decompiler printer. `genmc` subclasses this as `printer_t` to capture microcode text into an array of strings.
- **Code Reference**: [genmc.py:112-124]() (`printer_t` class definition and `_print` callback).

### `GraphViewer`
`GraphViewer` is an IDA UI class (`ida_graph.GraphViewer`) that facilitates node-and-edge graph visualization. `genmc` implements two distinct graph viewers:
1. `microcode_graphviewer_t`: Displays the microcode control flow graph [genmc.py:182-192]().
2. `microcode_insnviewer_t`: Displays a tree view of a specific microinstruction and its operands [genmc.py:126-180]().

```mermaid
graph TD
    sub-graph-UIConcepts["UI Concept Space"]
    classDef default font-family:monospace;
    
    U1["Decompiler Text Printer"] --> U2["Custom Text Stream"]
    U3["Graph Control Flow Viewer"] --> U4["Block/Instruction Graph"]

    sub-graph-CodeUI["Code Entity Space"]
    E1["ida_hexrays.vd_printer_t"] --> E2["printer_t"]
    E3["ida_graph.GraphViewer"] --> E4["microcode_graphviewer_t"]
    E3 --> E5["microcode_insnviewer_t"]
```
*Diagram 2: UI framework classes mapping to IDA SDK display widgets.*

**Sources:** [genmc.py:112-192]()

---

## Ecosystem Tools and Influences

`genmc` builds upon a lineage of tools designed to make Hex-Rays microcode inspectable for security researchers and decompiler plugin developers:

- **Microcode Explorer**: Originally developed by Rolf Rolles (`HexRaysDeob`), later ported to IDAPython using `ctypes` by NeatMonster (`MCExplorer`), and subsequently updated to modern IDA 7.x+ APIs by icecr4ck. `genmc` borrows architectural concepts heavily from these implementations.
  - **Code Reference**: [README.md:27-30]()
- **Lucid**: An advanced interactive Hex-Rays Microcode Explorer by gaasedelen. `genmc`'s documentation recommends transitioning to Lucid for production microcode analysis workflows.
  - **Code Reference**: [README.md:32]()

**Sources:** [README.md:20-32]()