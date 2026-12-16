# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dereferencing.py](dereferencing.py)
- [dereferencing/__init__.py](dereferencing/__init__.py)
- [dereferencing/views/__init__.py](dereferencing/views/__init__.py)
- [ida-plugin.json](ida-plugin.json)

</details>



**deREferencing** is an IDA Pro plugin designed to enhance live debugging sessions by introducing custom register and stack views equipped with multi-level dereferenced pointer chains, memory type classification, and syntax colorization. Inspired by popular GDB exploit-development tools (such as PEDA, GEF, and pwndbg) [README.md:1-5](), it assists reverse engineers and vulnerability researchers in quickly inspecting memory contents, pointer references, stack frames, and function arguments without manually traversing addresses.

The plugin supports a wide range of architectures (**x86, x86-64, ARM, ARM64, MIPS32, and MIPS64**) [README.md:7(), ida-plugin.json:32-38]() and is compatible with **IDA Pro >= 7.1** [README.md:9-11(), ida-plugin.json:7]().

---

## Supported Architectures and Core Capabilities

deREferencing hooks into IDA's debugging subsystem (`idaapi.DBG_Hooks`) [dereferencing.py:55-62]() to automatically refresh its custom widgets when execution pauses or breakpoints are hit. The core capabilities include:
- **Register & Flags Views**: Displays general-purpose registers, flags, parsed call arguments, return addresses, and last error codes (`GLE`) with full dereference chains [dereferencing/views/registers.py]().
- **Stack Views**: Renders stack entries starting from the stack pointer or frame pointer with memory patching support and direct pointer chain tracing [dereferencing/views/stack.py]().
- **Pointer Chain Dereferencing**: Recursively resolves memory addresses up to a configurable depth (`MAX_DEREF_LEVELS`), annotating them with segment types (`T_STACK`, `T_HEAP`, `T_CODE`, `T_DATA`, `T_RODATA`, `T_RWX`), area names, and string previews.

Sources: [`README.md:1-64`](), [`ida-plugin.json:1-40`](), [`dereferencing.py:31-62`]()

---

## Repository Layout

The repository is structured with a main plugin loader at the root and a supporting Python package under `dereferencing/` containing the core logic, architecture definitions, UI views, and configuration options.

```mermaid
graph TD
    Root["Root Directory"] --> MainFile["dereferencing.py\n(PLUGIN_ENTRY & Hooks)"]
    Root --> Meta["ida-plugin.json & README.md"]
    Root --> Pkg["dereferencing/\n(Package Directory)"]
    
    Pkg --> Config["config.py\n(Tunable Settings)"]
    Pkg --> Constants["constants.py\n(Plugin Constants)"]
    Pkg --> Dbg["dbg.py\n(Debugger Abstraction)"]
    Pkg --> Regs["regs.py\n(RegisterSet Definitions)"]
    Pkg --> Utils["utils.py\n(Binary Analysis Helpers)"]
    Pkg --> Actions["actions.py\n(Menu Actions Framework)"]
    Pkg --> Qt["qt_compat.py\n(Qt Compatibility Layer)"]
    Pkg --> Views["views/\n(Custom UI Widgets)"]

    Views --> CustomView["custom.py\n(CustViewer Base)"]
    Views --> RegsView["registers.py\n(RegsFlagsViewer)"]
    Views --> StackView["stack.py\n(StackViewer)"]

    sub-graph Natural Language Space
      A["Plugin Entry & Lifecycle"]
      B["UI Views & Widgets"]
    end

    sub-graph Code Entity Space
      MainFile --> deREferencing_plugin_t["deREferencing_plugin_t"]
      MainFile --> DbgHook["DbgHook"]
      RegsView --> RegsFlagsViewer["RegsFlagsViewer"]
      StackView --> StackViewer["StackViewer"]
    end

    style Root fill:#fff,stroke:#000,stroke-width:1px
    style Pkg fill:#fff,stroke:#000,stroke-width:1px
    style Views fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: High-level repository layout bridging natural language concepts to code entities.*

Sources: [`dereferencing.py:1-152`](), [`dereferencing/views/__init__.py:1-16`]()

---

## Child Pages

For detailed instructions on installation, usage, configuration, and technical internals, refer to the child documentation pages:

- **[Installation and Usage](#1.1)** — Covers installation via `hcli` or manual file placement, menu integration under `Debugger -> Debugger Windows`, hotkeys (`Alt-Shift-D` / `Alt-Shift-E`), desktop layout persistence, and view shortcuts.
- **[Configuration (config.py)](#1.2)** — Details every tunable parameter in `dereferencing/config.py` (such as `ARROW_SYMBOL`, `MAX_DEREF_LEVELS`, `STACK_ENTRIES`, `HIGHLIGHT_CHANGES`, and `PARSE_CALL_ARGS`) and their consuming components.

Sources: [`README.md:1-64`](), [`ida-plugin.json:1-40`]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)

</details>



## Purpose and Scope

This leaf page details the installation procedures, configuration requirements, and user-interface invocation methods for the `deREferencing` plugin within IDA Pro. It covers automated installation via `hcli`, manual file deployment across supported operating systems, menu entry structures under the IDA debugger, hotkey bindings (`Alt-Shift-D` and `Alt-Shift-E`), desktop layout persistence, and view shortcuts [README.md:1-38](), [ida-plugin.json:1-40]().

---

## Installation Procedures

The plugin can be deployed into an IDA Pro environment using either the package manager utility `hcli` or through manual file copying [README.md:13-29](). The metadata descriptor (`ida-plugin.json`) specifies compatibility with IDA Pro `>=7.1` and defines `dereferencing.py` as the primary plugin entry point [ida-plugin.json:5-7]().

### Automated Installation via `hcli`

For environments utilizing the `hcli` package manager, installation is executed with a single command [README.md:15-19]():

```sh
hcli plugin install dereferencing
```

### Manual Installation

Manual installation requires placing the main script `dereferencing.py` and the supporting package directory `dereferencing/` directly into IDA Pro's global or user-local plugin directory [README.md:21-29](). 

| Operating System | User-Local Plugin Path |
| :--- | :--- |
| **Linux / macOS** | `~/.idapro/plugins` [README.md:25-27]() |
| **Windows** | `%AppData%\Hex-Rays\IDA Pro\plugins` [README.md:25-28]() |

```mermaid
graph TD
    User["User / Operator"] -->|"hcli plugin install dereferencing"| HCLI["hcli Package Manager"]
    HCLI -->|"Deploy Assets"| TargetDir["IDA Pro Plugin Directory"]
    User -->|"Manual Copy"| ManualCopy["Manual File Transfer"]
    ManualCopy -->|"dereferencing.py & dereferencing/"| TargetDir
    TargetDir -->|"Discovered by IDA"| Entry["dereferencing.py"]
    Entry -->|"Loads package"| Package["dereferencing/"]
    
    sub5["Code Entity Space"]
    Entry --> EntryPoint["PLUGIN_ENTRY"]
    Package --> Config["config.py"]
    Package --> Actions["actions.py"]
```
*Diagram 1: Installation deployment flow bridging manual/CLI actions to code entity file paths.*

Sources: `README.md:13-29](), [ida-plugin.json:1-40]()`

---

## Plugin Invocation and Menu Structure

Once loaded by IDA Pro, `deREferencing` registers custom UI components and debugger hooks. The plugin provides two specialized views: a **Registers** view and a **Stack** view [README.md:5-36]().

### Accessing Views

Views can be opened interactively during a debugging session through two primary mechanisms [README.md:32-36]():
1. **Debugger Windows Menu**: Navigate via the IDA menu bar to `Debugger -> Debugger Windows`.
2. **Keyboard Hotkeys**:
   * `Alt-Shift-D`: Opens the **deREferencing - Registers** view [README.md:34-34]().
   * `Alt-Shift-E`: Opens the **deREferencing - Stack** view [README.md:35-35]().

```mermaid
graph TD
    UserAction["User Input Action"] -->|"Menu: Debugger -> Debugger Windows"| MenuPath["IDA Debugger Menu Path"]
    UserAction -->|"Hotkey: Alt-Shift-D"| RegAction["Registers View Shortcut Handler"]
    UserAction -->|"Hotkey: Alt-Shift-E"| StackAction["Stack View Shortcut Handler"]
    
    MenuPath --> RegAction
    MenuPath --> StackAction
    
    RegAction --> RegViewer["RegistersViewer PluginForm"]
    StackAction --> StackViewer["StackViewer PluginForm"]
    
    RegViewer --> CustBase["CustViewer Base Class"]
    StackViewer --> CustBase
```
*Diagram 2: UI invocation routing user hotkeys and menu selections to underlying view classes.*

Sources: `README.md:30-38]()`

---

## Desktop Layout Persistence

Because `deREferencing` creates dockable custom widgets (`PluginForm` instances), layout configurations can be preserved across debugging sessions [README.md:37-37](). 

To ensure the views appear automatically when debugging future binaries:
1. Open the Registers and Stack views using `Alt-Shift-D` and `Alt-Shift-E` [README.md:34-36]().
2. Arrange and dock the windows as desired within the IDA workspace.
3. Save the workspace configuration via the menu option: `Windows -> Save desktop` [README.md:37-37]().

Sources: `README.md:30-38]()`

---

# Page: Configuration (config.py)

# Configuration (config.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/config.py](dereferencing/config.py)
- [dereferencing/constants.py](dereferencing/constants.py)

</details>



## Purpose and Scope

The `dereferencing/config.py` module acts as the central repository for all global tunable parameters used throughout the `deREferencing` plugin. It controls visual formatting symbols, string extraction bounds, pointer chain resolution depth, memory display limits, flag widget dimensions, feature toggles for call argument and return address parsing, and debugging hook behaviors. This configuration module is imported by rendering engines, UI view controllers, and debugger hook handlers to govern how live memory and register states are parsed and presented to the user.

Sources: [dereferencing/config.py:1-19]()

---

## Tunable Parameters Reference

The module defines fourteen global configuration constants. Below is a comprehensive breakdown of each parameter, its default value, and its semantic role within the plugin architecture.

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `ARROW_SYMBOL` | `"→"` | [dereferencing/config.py:6-6]() Glyph used as a visual separator in dereferencing pointer chains. |
| `MIN_STRING_LENGTH` | `3` | [dereferencing/config.py:7-7]() Minimum length required to recognize a sequence of bytes as a valid ASCII/Unicode string preview. |
| `MAX_STRING_LENGTH` | `50` | [dereferencing/config.py:8-8]() Maximum character length when previewing memory strings during pointer chain formatting. |
| `MAX_DEREF_LEVELS` | `2` | [dereferencing/config.py:9-9]() Maximum levels of pointer dereferencing to traverse when building deep pointer chains. |
| `DEREF_LIMIT` | `20` | [dereferencing/config.py:10-10]() Maximum number of items or chains processed in batch views or stack entries. |
| `FLAGS_WIDTH` | `70` | [dereferencing/config.py:11-11]() Character width constraint for the flags status or configuration widgets. |
| `SHOW_LEGEND` | `True` | [dereferencing/config.py:12-12]() Toggle to display the memory type color legend in view headers. |
| `SHOW_AREA_NAME` | `True` | [dereferencing/config.py:13-13]() Toggle to resolve and append memory region/segment names to addresses. |
| `SHOW_RETURN_ADDR` | `True` | [dereferencing/config.py:14-14]() Toggle to parse and display return addresses in register and stack views. |
| `HIGHLIGHT_CHANGES` | `True` | [dereferencing/config.py:15-15]() Toggle to visually highlight registers or stack values that have changed since the last break event. |
| `HIGHLIGHT_COLOR` | `0xFFD073` | [dereferencing/config.py:16-16Ref()`] RGB hex color code utilized when `HIGHLIGHT_CHANGES` is active. |
| `STACK_ENTRIES` | `150` | [dereferencing/config.py:17-17]() Number of stack slot entries rendered in the Stack View window. |
| `PARSE_CALL_ARGS` | `True` | [dereferencing/config.py:18-18]() Toggle to evaluate and display function call arguments from registers and stack frames. |
| `PAUSE_DBGHOOKS` | `False` | [dereferencing/config.py:19-19]() Toggle to temporarily suppress debugger hook callback processing during intensive updates. |

Sources: [dereferencing/config.py:6-19]()

---

## Configuration Architecture and Consumption Mapping

Configuration variables are imported across multiple subsystems, including custom UI widgets, pointer formatting engines, and debug event hooks. The following diagram illustrates the relationship between natural language configuration domains and their respective code entities in `dereferencing/config.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["StringBounds"]
        S2["PointerTraversal"]
        S3["UIToggles"]
        S4["DebuggerBehavior"]
    end

    subgraph "CodeEntitySpace"
        C1["config.py:MIN_STRING_LENGTH\nconfig.py:MAX_STRING_LENGTH"]
        C2["config.py:MAX_DEREF_LEVELS\nconfig.py:DEREF_LIMIT"]
        C3["config.py:SHOW_LEGEND\nconfig.py:SHOW_AREA_NAME\nconfig.py:SHOW_RETURN_ADDR\nconfig.py:HIGHLIGHT_CHANGES\nconfig.py:HIGHLIGHT_COLOR\nconfig.py:ARROW_SYMBOL\nconfig.py:STACK_ENTRIES\nconfig.py:FLAGS_WIDTH"]
        C4["config.py:PARSE_CALL_ARGS\nconfig.py:PAUSE_DBGHOOKS"]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
    S4 --> C4
```

Title: Configuration Parameter Definitions and Consumption Mapping

Sources: [dereferencing/config.py:6-19]()

---

## Data Flow and Subsystem Integration

When the debugger breaks or step events occur, rendering routines consume configuration tunables to format output strings and constrain traversal algorithms. The data flow mapping configuration consumption during rendering updates is structured as follows:

```mermaid
graph TD
    subgraph "ConfigurationSource"
        CFG["dereferencing/config.py"]
    end

    subgraph "ConsumerSubsystems"
        STR["StringPreviewEngine\n(MIN_STRING_LENGTH, MAX_STRING_LENGTH)"]
        CHN["ChainResolver\n(MAX_DEREF_LEVELS, DEREF_LIMIT, ARROW_SYMBOL)"]
        UIW["WidgetRenderers\n(STACK_ENTRIES, FLAGS_WIDTH, SHOW_LEGEND, SHOW_AREA_NAME, SHOW_RETURN_ADDR)"]
        HLT["HighlightEngine\n(HIGHLIGHT_CHANGES, HIGHLIGHT_COLOR)"]
        ARG["ArgumentEvaluator\n(PARSE_CALL_ARGS)"]
        DBG["DbgHookManager\n(PAUSE_DBGHOOKS)"]
    end

    CFG --> STR
    CFG --> CHN
    CFG --> UIW
    CFG --> HLT
    CFG --> ARG
    CFG --> DBG
```

Title: Data Flow of Configuration Parameters in Rendering and Debug Subsystems

Sources: [dereferencing/config.py:6-19]()

---

# Page: Plugin Lifecycle and Integration

# Plugin Lifecycle and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing.py](dereferencing.py)
- [dereferencing/__init__.py](dereferencing/__init__.py)
- [dereferencing/views/__init__.py](dereferencing/views/__init__.py)

</details>



This page outlines how the `deREferencing` plugin initializes, hooks into IDA Pro's event loop, manages desktop layout restoration, and registers menu actions upon loading. 

As a PARENT page, this section provides a high-level architectural overview. For granular technical details, refer to the child pages:
- For entry point routines, breakpoint hooks, and desktop layout restoration, see [Entry Point and Hooks](#2.1).
- For menu actions, action handlers, and toggle states, see [Menu Actions Framework](#2.2).

## Plugin Bootstrapping and Architecture Overview

When IDA loads the plugin, it invokes `PLUGIN_ENTRY()` which instantiates `deREferencing_plugin_t` [dereferencing.py:124-150](). The `init()` lifecycle method verifies CPU architecture support via `dbg.supported_cpu()` and proceeds to register debugging hooks, desktop persistence hooks, and menu actions [dereferencing.py:131-139]().

Title: Plugin Initialization Workflow
```mermaid
graph TD
    A["PLUGIN_ENTRY"] --> B["deREferencing_plugin_t"]
    B --> C["deREferencing_plugin_t.init"]
    C --> D{"dbg.supported_cpu()"}
    D -- "True" --> E["register_dbg_hook()"]
    D -- "True" --> F["register_munu_actions()"]
    D -- "True" --> G["register_desktop_hooks()"]
    E --> H["DbgHook"]
    F --> I["StartHandler"]
    G --> J["populate_desktop_hooks_t"]
    D -- "False" --> K["PLUGIN_SKIP"]
```
Sources: [dereferencing.py:124-150]()

## 2.1 Entry Point and Hooks

The core integration relies on IDA's plugin and UI hook infrastructure:
- **`PLUGIN_ENTRY` and `deREferencing_plugin_t`**: Act as the primary entry point and lifecycle manager, handling initialization (`init()`), execution (`run()`), and teardown (`term()`) [dereferencing.py:124-150]().
- **`StartHandler`**: An `idaapi.action_handler_t` implementation that manages the creation and showing of the registers and stack views [dereferencing.py:31-53]().
- **`DbgHook`**: Subclasses `idaapi.DBG_Hooks` to intercept debugging events such as breakpoint hits (`dbg_bpt`), automatically displaying the plugin widgets when execution pauses [dereferencing.py:55-63]().
- **`populate_desktop_hooks_t`**: Subclasses `idaapi.UI_Hooks` to support IDA's desktop layout saving and restoration, ensuring widgets are properly recreated when reloading workspaces [dereferencing.py:111-122]().

For deep technical details, code implementations, and event flow, see [Entry Point and Hooks](#2.1).

Sources: [dereferencing.py:31-122](), [dereferencing.py:124-150]()

## 2.2 Menu Actions Framework

To integrate into IDA's user interface, the plugin registers actions under the debugger menu path (`DBG_MENU_PATH`) [dereferencing.py:65-92](). These actions allow users to toggle the visibility of the custom views via hotkeys (`Alt-Shift-D` for registers and `Alt-Shift-E` for the stack view) [dereferencing.py:65-88](). 

Menu integration involves:
- Registering action descriptors (`idaapi.action_desc_t`) linked to `StartHandler` [dereferencing.py:67-86]().
- Attaching actions to the main IDA debugger menu [dereferencing.py:76,87]().
- Cleaning up and detaching menu items during plugin termination (`term()`) via `detach_menu_actions()` [dereferencing.py:89-92,144-146]().

For detailed implementation of action descriptors, enable/disable logic, and popup menu integration, see [Menu Actions Framework](#2.2).

Sources: [dereferencing.py:65-92](), [dereferencing.py:144-146]()

---

# Page: Entry Point and Hooks

# Entry Point and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing.py](dereferencing.py)
- [dereferencing/__init__.py](dereferencing/__init__.py)
- [dereferencing/constants.py](dereferencing/constants.py)
- [dereferencing/views/__init__.py](dereferencing/views/__init__.py)

</details>



## Purpose and Scope

This page covers section 2.1 of the documentation, focusing on the plugin entry point, the main `deREferencing_plugin_t` class life cycle (`init`, `run`, `term`), debugger hooks (`DbgHook` and `dbg_bpt`), UI hooks (`populate_desktop_hooks_t`) for layout restoration, menu action registration (`register_munu_actions`), and the activation handler (`StartHandler`) under `DBG_MENU_PATH`.

---

## Plugin Boot Sequence and Architecture

The plugin initialization begins when IDA loads `dereferencing.py`. IDA invokes `PLUGIN_ENTRY()`, which returns an instance of `deREferencing_plugin_t`. The life cycle is managed via IDA's standard plugin architecture, verifying CPU support, hooking into the debugger and UI systems, and registering menu actions.

```mermaid
graph TD
    A["PLUGIN_ENTRY()"] --> B["deREferencing_plugin_t"]
    B --> C["init()"]
    C -->|Check CPU Supported| D{"dbg.supported_cpu()"}
    D -->|No| E["Return PLUGIN_SKIP"]
    D -->|Yes| F["register_dbg_hook()"]
    F --> G["register_munu_actions()"]
    G --> H["register_desktop_hooks()"]
    H --> I["Return PLUGIN_KEEP"]
```

*Sources: [dereferencing.py:124-150]()*

---

## Classes and Functions

### `deREferencing_plugin_t`

Defined in `dereferencing.py` [dereferencing.py:124-146](), this class inherits from `idaapi.plugin_t`.

*   `flags`: Set to `idaapi.PLUGIN_KEEP | idaapi.PLUGIN_HIDE` [dereferencing.py:127]() to keep the plugin loaded in memory and hide it from the standard Edit->Plugins menu (since it integrates directly into Debugger Windows).
*   `init(self)`: Validates if the current architecture is supported via `dbg.supported_cpu()` [dereferencing.py:131-133](). If valid, it registers debugger hooks, menu items, and desktop hooks, returning `idaapi.PLUGIN_KEEP` [dereferencing.py:135-139]().
*   `run(self, arg=0)`: Stub method required by IDA API [dereferencing.py:141-142]().
*   `term(self)`: Unregisters menu actions when the plugin unloads [dereferencing.py:144-146]().

### `StartHandler`

Defined in `dereferencing.py` [dereferencing.py:31-53](), `StartHandler` inherits from `idaapi.action_handler_t` and controls the instantiation and visibility of the custom views (`RegsFlagsViewer` and `StackViewer`).

```mermaid
graph TD
    A["StartHandler.activate(ctx)"] --> B{"widget_title"}
    B -->|REGS_WIDGET_TITLE| C{"find_widget() is None?"}
    C -->|Yes| D["w = RegsFlagsViewer()\nw.Show()\nw.set_window_position()"]
    B -->|STACK_WIDGET_TITLE| E{"find_widget() is None?"}
    E -->|Yes| F["w = StackViewer()\nw.Create()\nw.Show()\nw.set_window_position()"]
```

*   `__init__(self, widget_title)`: Stores the target widget title [dereferencing.py:32-34]().
*   `activate(self, ctx)`: Checks if the widget exists using `idaapi.find_widget()`. If not, it creates and shows either `RegsFlagsViewer` or `StackViewer` [dereferencing.py:36-49]().
*   `update(self, ctx)`: Returns `idaapi.AST_ENABLE_ALWAYS` to ensure the menu actions remain enabled [dereferencing.py:51-53]().

*Sources: [dereferencing.py:31-53]()*

### `DbgHook`

Defined in `dereferencing.py` [dereferencing.py:55-62](), `DbgHook` inherits from `idaapi.DBG_Hooks`. 

*   `dbg_bpt(self, tid, ea)`: Intercepts breakpoint events (`dbg_bpt`). Upon hitting a breakpoint, it automatically triggers the activation of both the Registers and Stack windows via `StartHandler` and focuses the `IDA View-EIP` widget [dereferencing.py:56-62]().

```mermaid
sequenceDiagram
    participant IDAGDB as IDA Debugger
    participant Hook as DbgHook.dbg_bpt
    participant Handler as StartHandler
    participant UI as IDA UI

    IDAGDB->>Hook: dbg_bpt(tid, ea)
    Hook->>Handler: activate() for Registers
    Hook->>Handler: activate() for Stack
    Hook->>UI: activate_widget("IDA View-EIP")
```

*Sources: [dereferencing.py:55-62]()*

### Desktop Layout Restoration (`populate_desktop_hooks_t`)

Defined in `dereferencing.py` [dereferencing.py:111-122](), this class inherits from `idaapi.UI_Hooks` and enables IDA to recreate plugin custom views when restoring a saved desktop layout.

*   `create_desktop_widget(self, title, cfg)`: Intercepts widget creation requests during desktop layout restoration. If `title` matches `REGS_WIDGET_TITLE` or `STACK_WIDGET_TITLE`, it instantiates the corresponding viewer and returns the underlying widget reference using `w.GetWidget()` [dereferencing.py:112-121]().

*Sources: [dereferencing.py:111-122]()*

---

## Menu Action Registration

Menu actions are set up and torn down via module-level functions in `dereferencing.py`:

*   `register_munu_actions()`: Registers two actions (`%s:registers` and `%s:stack`) with hotkeys `Alt-Shift-D` and `Alt-Shift-E`, associating them with `StartHandler` and attaching them to `DBG_MENU_PATH` (`Debugger/Debugger windows/`) [dereferencing.py:65-87]().
*   `detach_menu_actions()`: Removes the actions from `DBG_MENU_PATH` upon plugin termination [dereferencing.py:89-92]().

```json
{
  "Path": "Debugger/Debugger windows/",
  "Actions": [
    { "Title": "deREferencing - Registers", "Hotkey": "Alt-Shift-D", "ActionId": "deREferencing:registers" },
    { "Title": "deREferencing - Stack", "Hotkey": "Alt-Shift-E", "ActionId": "deREferencing:stack" }
  ]
}
```

*Sources: [dereferencing.py:65-92](), [dereferencing/constants.py:6-9]() *

---

# Page: Menu Actions Framework

# Menu Actions Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/actions.py](dereferencing/actions.py)

</details>



## Purpose and Scope
The Menu Actions Framework, implemented in `dereferencing/actions.py`, provides a declarative abstraction layer for creating, registering, and managing context menu actions across custom IDA Pro views (`PluginForm` or `CustViewer`). It bridges high-level action definitions (`MenuAction`) with IDA's native action handler infrastructure (`idaapi.action_handler_t`), handling activation callbacks, context-sensitive enabling/disabling, checkable state toggles, and widget popup attachment.

Sources: `[dereferencing/actions.py:1-75]()`

---

## MenuAction Descriptor
The `MenuAction` class serves as a lightweight configuration descriptor for individual context menu items. Instead of interacting directly with IDA's low-level action registration structures during view initialization, views define a list of `MenuAction` instances.

```python
class MenuAction(object):
    def __init__(self, name, handler=None, title=None, tooltip=None, shortcut=None, \
        icon=-1, checkable=None, always_enabled=False):
        self.name = name
        self.handler = handler
        self.title = title
        self.tooltip = tooltip
        self.shortcut = shortcut
        self.icon = icon
        self.checkable = checkable
        self.always_enabled = always_enabled
```
- `name`: Unique identifier suffix used to construct the namespaced action name (`PLUGIN_NAME:name`). A value of `"-"` indicates a separator.
- `handler`: Callable executed when the action is triggered.
- `title`: Display name shown in the menu.
- `tooltip`: Optional hover description.
- `shortcut`: Keyboard shortcut string (e.g., `"Ctrl+C"`).
- `icon`: IDA icon identifier integer (`-1` for no icon).
- `checkable`: Boolean or `None` determining if the action supports a checked/unchecked toggle state.
- `always_enabled`: Boolean flag bypassing standard view context checks to keep the action perpetually enabled.

Sources: `[dereferencing/actions.py:11-22]()`

---

## ActionHandler Logic
The `ActionHandler` class inherits from `idaapi.action_handler_t` and acts as the bridge between IDA's UI event loop and Python callables defined in `MenuAction`.

```python
class ActionHandler(idaapi.action_handler_t):
    def __init__(self, tform, action):
        self.tform = tform
        self.action = action

    def activate(self, ctx):
        self.action.handler()

    def update(self, ctx):
        if ctx.widget_title == self.tform.title:
            if self.action.always_enabled:
                return idaapi.AST_ENABLE

            if self.action.checkable is not None:
                return idaapi.AST_ENABLE

            if self.tform.can_edit_line():
                return idaapi.AST_ENABLE

        return idaapi.AST_DISABLE
```

When an action is invoked by the user, `activate()` calls the underlying Python callback `self.action.handler()` (`[dereferencing/actions.py:29-30]()`). 

The `update()` method determines whether the action should be enabled based on the current UI context (`ctx`). It verifies that the active widget title matches the form (`self.tform.title`), and enables the action if:
1. `always_enabled` is set to `True` (`[dereferencing/actions.py:34-35]()`).
2. The action is checkable (`[dereferencing/actions.py:37-38]()`).
3. The underlying form permits line editing via `can_edit_line()` (`[dereferencing/actions.py:40-41]()`).

Otherwise, the action is disabled (`idaapi.AST_DISABLE`, `[dereferencing/actions.py:43]()`).

Sources: `[dereferencing/actions.py:24-43]()`

---

## Registration and Popup Attachment
The framework provides two helper functions to register and unregister a form's entire menu action suite in a single pass.

```python
def register_menu_actions(form):
    widget = form.GetWidget()
    for action in form.menu_actions:
        act_name = action.name
        if act_name != '-':
            act_name = f"{PLUGIN_NAME}:{action.name}"
            idaapi.register_action(
                idaapi.action_desc_t(
                    act_name, 
                    action.title,
                    ActionHandler(form, action), 
                    action.shortcut, 
                    action.tooltip, 
                    action.icon
                )
            )
        if action.checkable is not None:
            idaapi.update_action_checkable(act_name, True)
            idaapi.update_action_checked(act_name, action.checkable)

        idaapi.attach_action_to_popup(widget, None, act_name)


def unregister_menu_actions(form):
    for action in form.menu_actions:
        if action.name == "-":
            continue

        act_name = f"{PLUGIN_NAME}:{action.name}"
        idaapi.unregister_action(act_name)
```

`register_menu_actions(form)` iterates over `form.menu_actions`, filters out separators (`"-"`), namespaces the action name with `PLUGIN_NAME`, creates an `idaapi.action_desc_t` paired with an `ActionHandler`, and registers it with IDA (`[dereferencing/actions.py:46-61]()`). If the action is checkable, its state is initialized accordingly (`[dereferencing/actions.py:62-64]()`). Finally, every action (including separators where handled by IDA) is attached to the widget's context menu via `idaapi.attach_action_to_popup()` (`[dereferencing/actions.py:66]()`).

`unregister_menu_actions(form)` reverses this process during view destruction, cleanly unregistering actions from IDA's global action registry (`[dereferencing/actions.py:69-75]()`).

Sources: `[dereferencing/actions.py:46-75]()`

---

## Architecture Diagrams

### Action Registration Architecture
The following diagram illustrates how custom view classes integrate with `dereferencing/actions.py` to register actions into IDA Pro's UI subsystem.

```mermaid
graph TD
    A["PluginForm/CustViewer"] -->|defines| B["menu_actions list"]
    B -->|contains| C["MenuAction"]
    C -->|passed to| D["register_menu_actions(form)"]
    D -->|creates| E["ActionHandler"]
    D -->|registers| F["idaapi.register_action"]
    D -->|attaches| G["idaapi.attach_action_to_popup"]
    E -->|subclasses| H["idaapi.action_handler_t"]

    subused ["dereferencing/actions.py"]
    C
    D
    E
    F
    G
    H
```
Sources: `[dereferencing/actions.py:11-75]()`

### Action Activation and Update Lifecycle
The sequence of events when a user interacts with a registered menu action in an IDA view.

```mermaid
graph TD
    UI["User UI Interaction"] -->|triggers| AH["ActionHandler.update(ctx)"]
    AH -->|checks| T["Widget Title Match"]
    T -->|passes| E["Check AST_ENABLE flags"]
    E -->|user clicks| ACT["ActionHandler.activate(ctx)"]
    ACT -->|invokes| CB["MenuAction.handler()"]

    sublifecycle ["Action Lifecycle"]
    AH
    T
    E
    ACT
    CB
```
Sources: `[dereferencing/actions.py:24-43]()`

---

# Page: Debugger Abstraction Layer

# Debugger Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/dbg.py](dereferencing/dbg.py)
- [dereferencing/regs.py](dereferencing/regs.py)

</details>



The **Debugger Abstraction Layer** provides a unified interface for querying, normalizing, and interacting with live debug targets across multiple processor architectures and IDA Pro versions. It decouples the core rendering and plugin logic from target-specific differences, exposing a consistent set of registers, pointer sizes, endianness settings, and debugger event hooks.

```mermaid
graph TD
    A[""Plugin Core and UI Views""] --> B[""Debugger Abstraction Layer (dbg.py)""]
    B --> C[""Architecture Register Sets (regs.py)""]
    B --> D[""Binary Analysis Utilities (utils.py)""]
    B --> E[""IDA Pro Debugger APIs & SDK""]

    classDef default stroke:#000,fill:none;
```
*Sources: [dereferencing/dbg.py:1-222](), [dereferencing/regs.py:7-78]()*

---

## 3.1 Debug State and Hooks (`dbg.py`)

The module `dereferencing/dbg.py` initializes the debug target environment, tracks process states, handles bitness and endianness detection, and manages debugger notifications [dereferencing/dbg.py:15-222](). It handles API branching between modern IDA 9.0+ APIs and legacy structures [dereferencing/dbg.py:57-69, 84-90, 193-203](). It also implements `DbgHooks` to refresh UI components upon process suspension or attachment [dereferencing/dbg.py:33-54]().

For detailed information on initialization routines, pointer-size detection, TIB/TEB parsing, stack segment resolution, and helper functions, see [Debug State and Hooks (dbg.py)](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1[""Process Suspend Event""] --> N2[""Thread Environment Block (TIB/TEB)""]
        N2 --> N3[""Stack Segment Resolution""]
    end
    subgraph "Code Entity Space"
        C1["DbgHooks.dbg_suspend_process"] --> C2["get_thread_tib"]
        C2 --> C3["get_stack_segment"]
    end
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3

    classDef default stroke:#000,fill:none;
```
*Sources: [dereferencing/dbg.py:33-54](), [dereferencing/dbg.py:96-122]*()

Sources: [dereferencing/dbg.py:1-222]()

---

## 3.2 Architecture Register Sets (`regs.py`)

The module `dereferencing/regs.py` defines register groupings and layout constraints for supported target architectures using the `RegisterSet` class [dereferencing/regs.py:7-78](). Each architecture configuration defines designated program counter (`pc`), stack pointer (`stack`), frame pointer (`frame`), flags registers, argument registers (`args`), and general-purpose registers (`common`). These definitions govern how register views are structured and rendered [dereferencing/regs.py:7-78]().

For detailed information on `RegisterSet`, layout calculations via `max_len`, and architecture-specific definitions (`x86`, `x64`, `arm`, `aarch64`, `mips`), see [Architecture Register Sets (regs.py)](#3.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1[""Architecture Register Definition""] --> NL2[""Layout & Formatting Width""]
    end
    subgraph "Code Entity Space"
        CE1["RegisterSet"] --> CE2["RegisterSet.max_len"]
    end
    NL1 -.-> CE1
    NL2 -.-> CE2

    classDef default stroke:#000,fill:none;
```
*Sources: [dereferencing/regs.py:7-26]()*

Sources: [dereferencing/regs.py:7-78]()

---

## 3.3 Binary Analysis Utilities (`utils.py`)

Binary analysis utilities provide helper functions for call target resolution, import address lookup, type information retrieval, and argument evaluation (`ArgLoc`, `CallTypeInfo`) [dereferencing/dbg.py:1-222](). These utilities bridge low-level memory values with higher-level semantic structures in the binary being analyzed.

For detailed information on call target resolution, type lookups, argument evaluation, and formatting helpers, see [Binary Analysis Utilities (utils.py)](#3.3).

Sources: [dereferencing/dbg.py:1-222]()

---

# Page: Debug State and Hooks (dbg.py)

# Debug State and Hooks (dbg.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/dbg.py](dereferencing/dbg.py)

</details>



## Purpose and Scope

The `dereferencing/dbg.py` module serves as the central debugging abstraction layer for the `deREferencing` plugin. Its primary responsibility is querying, normalizing, and maintaining the live debug target's state across different architectures (x86, x64, ARM, AArch64, MIPS), operating systems (PE/Windows vs. ELF/Linux), and IDA Pro API versions (legacy vs. IDA 9.0+). 

This module tracks global debug state variables (such as pointer size, endianness, CPU architecture, thread ID, and active register sets) and provides critical primitives for thread environment block (TEB/TIB) parsing, stack boundary retrieval, event-driven memory refreshing via `DbgHooks`, and memory packing/formatting helpers.

---

## 1. Module Initialization and Environment Detection

The module exposes an `initialize()` function that inspects the current binary database and debugging session to configure pointer sizes, reading primitives, file types, and architecture-specific register maps [dereferencing/dbg.py:177-222]().

```
+-----------------------------------------------------------------+
|                      initialize()                               |
|                     [dereferencing/dbg.py:177-222]              |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      get_bitness()                              |
|                     [dereferencing/dbg.py:55-69]                |
+-----------------------------------------------------------------+
                                 |
         +-----------------------+-----------------------+
         | (bitness == 64)                               | (bitness == 32)
         v                                               v
+---------------------------------+             +---------------------------------+
| ptr_size = 8                    |             | ptr_size = 4                    |
| get_ptr = idc.get_qword         |             | get_ptr = idc.get_wide_dword    |
| mem_fmt = "%016X"               |             | mem_fmt = "%08X"                |
| pack_fmt = "<Q"                 |             | pack_fmt = "<L"                 |
+---------------------------------+             +---------------------------------+
         |                                               |
         +-----------------------+-----------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      CPU & FileType Checks                      |
|                      [dereferencing/dbg.py:193-220]             |
+-----------------------------------------------------------------+
```

Sources: `[dereferencing/dbg.py:55-79](), [dereferencing/dbg.py:177-222]()`

### Core State Variables

The module maintains global module-level attributes accessed across the plugin:
* `initialized`: Boolean flag tracking whether environment configuration has run [dereferencing/dbg.py:15]()
* `ptr_size`: Size of a pointer in bytes (`4` for 32-bit, `8` for 64-bit) [dereferencing/dbg.py:16]()
* `get_ptr`: Function handle pointing to either `idc.get_qword` or `idc.get_wide_dword` [dereferencing/dbg.py:17]()
* `cpu_name`: Lowercase processor name string (`metapc`, `arm`, `mips`, etc.) [dereferencing/dbg.py:18]()
* `is_be`: Boolean indicating big-endian architecture [dereferencing/dbg.py:19]()
* `filetype`: Binary file type constant from `idaapi` (e.g., `idaapi.f_PE`, `idaapi.f_ELF`) [dereferencing/dbg.py:21]()
* `mem_fmt` & `pack_fmt`: Format strings used by `format_ptr()` and `pack()` [dereferencing/dbg.py:22-23]()
* `registers`: Dictionary mapping pointer sizes to architecture register definitions from `regs.py` [dereferencing/dbg.py:24]()
* `thread_id`: Current active thread ID [dereferencing/dbg.py:26]()
* `stack_segm`: Current thread's stack segment object [dereferencing/dbg.py:27]()
* `is_pefile`: Boolean flag set when `filetype == idaapi.f_PE` [dereferencing/dbg.py:28]()

Sources: `[dereferencing/dbg.py:15-29]()`

---

## 2. API Compatibility Layer (IDA 9.0 vs Legacy APIs)

To maintain compatibility between modern IDA Pro 9.0+ and legacy versions, `dbg.py` abstracts infostructure and processor queries behind conditional version checks using `idaapi.IDA_SDK_VERSION`.

### Bitness Detection (`get_bitness`)
`get_bitness()` checks if `IDA_SDK_VERSION >= 900`. If so, it queries `ida_ida.inf_is_64bit()` and `ida_ida.inf_is_32bit_exactly()`; otherwise, it falls back to `idaapi.get_inf_structure()` methods [dereferencing/dbg.py:55-69]().

```python
def get_bitness():
    if idaapi.IDA_SDK_VERSION >= 900:
        import ida_ida
        if ida_ida.inf_is_64bit():
            return 64
        elif ida_ida.inf_is_32bit_exactly():
            return 32
    else:
        info = idaapi.get_inf_structure()
        if info.is_64bit():
            return 64
        elif info.is_32bit():
            return 32
```
*Sources: `[dereferencing/dbg.py:55-69]()`*

### CPU and File Type Resolution
Similarly, processor name, endianness, and file types are retrieved conditionally [dereferencing/dbg.py:193-203]():
* **IDA 9.0+**: `ida_ida.inf_get_procname()`, `ida_ida.inf_is_be()`, `ida_ida.inf_get_filetype()`
* **Legacy**: `idaapi.get_inf_structure().procname`, `idaapi.cvar.inf.is_be()`, `info.filetype`

`supported_cpu()` validates that the processor is compatible with the plugin (`metapc`, `arm*`, or `mips*`) [dereferencing/dbg.py:82-93]().

Sources: `[dereferencing/dbg.py:82-93](), [dereferencing/dbg.py:193-203]()`

---

## 3. Debug Event Management (`DbgHooks`)

The `DbgHooks` class inherits from `idaapi.DBG_Hooks` to intercept debugging events and automatically refresh memory views and UI components [dereferencing/dbg.py:33-54]().

```
+-----------------------------------------------------------------+
|                          DbgHooks                               |
|                     [dereferencing/dbg.py:33-54]                |
+-----------------------------------------------------------------+
  |                                     |
  v                                     v
[dbg_suspend_process()]         [dbg_process_attach()]
  |                                     |
  +------------------+------------------+
                     |
                     v
                [notify()]
                     |
                     +---> idaapi.refresh_debugger_memory()
                     +---> self.callback()
```

Sources: `[dereferencing/dbg.py:33-54]()`

### Class Implementation details
* `__init__(self, callback)`: Accepts a callback function invoked upon state changes [dereferencing/dbg.py:34-36]().
* `notify(self)`: Calls `idaapi.refresh_debugger_memory()` and executes the registered `callback()` [dereferencing/dbg.py:44-46]().
* `dbg_suspend_process(self)`: Triggers `notify()` when the target process is paused [dereferencing/dbg.py:48-49]().
* `dbg_process_attach(self, pid, tid, ea, name, base, size)`: Triggers `notify()` upon debugger attachment [dereferencing/dbg.py:51-52]().

Sources: `[dereferencing/dbg.py:33-54]()`

---

## 4. Windows TIB/TEB Parsing and Thread Management

For PE/Windows targets, `dbg.py` parses Thread Information Blocks (TIB/TEB) to resolve thread-specific stacks and last error codes without relying solely on high-overhead API calls [dereferencing/dbg.py:96-132]().

### Thread Information Extraction Functions

| Function Name | Code Reference | Description |
| :--- | :--- | :--- |
| `get_thread_tib(tid)` | `[dereferencing/dbg.py:96-112]()` | Locates the `TIB[%08X]` segment matching `tid` and scans for the matching thread ID offset. |
| `get_stack_segment()` | `[dereferencing/dbg.py:115-123]()` | Resolves the stack limit from the TIB and returns the corresponding IDA segment object via `idaapi.getseg()`. |
| `get_last_error()` | `[dereferencing/dbg.py:125-132]()` | Extracts the last error code from the thread-specific TIB offset (`ptr_size * 13`). |
| `set_thread_info()` | `[dereferencing/dbg.py:167-175]()` | Updates `thread_id` and `stack_segm` if the active PE thread changes. |
| `NtCurrentTeb()` / `GetLastError()` | `[dereferencing/dbg.py:152-158]()` | Appcall wrappers for retrieving TEB and Last Error dynamically via `idaapi.Appcall`. |
| `GetLastErrorEx()` | `[dereferencing/dbg.py:160-164]()` | Alternative last error retrieval via wide dword read at TIB offset `0x34`. |

Sources: `[dereferencing/dbg.py:96-175]()`

---

## 5. Memory Formatting and Packing Utilities

`dbg.py` provides low-level helper functions for formatting pointer values, packing integers into byte strings, and normalizing values to unsigned integers based on the active pointer size [dereferencing/dbg.py:134-146]().

* `format_ptr(x)`: Formats an integer address `x` into a hex string using `m.mem_fmt` (e.g., `%016X` for 64-bit or `%08X` for 32-bit) [dereferencing/dbg.py:134-135]().
* `pack(val)`: Packs a numeric value into a packed binary string using `m.pack_fmt` (e.g., `<Q` or `<L`) via `struct.pack()` [dereferencing/dbg.py:138-139]().
* `to_uint(val)`: Masking helper that restricts `val` to 32-bit (`0xFFFFFFFF`) or 64-bit (`0xFFFFFFFFFFFFFFFF`) unsigned integers [dereferencing/dbg.py:142-145]().
* `is_process_suspended()`: Returns `True` if `idaapi.get_process_state() == -1` [dereferencing/dbg.py:148-149]().

Sources: `[dereferencing/dbg.py:134-149]()`

---

# Page: Architecture Register Sets (regs.py)

# Architecture Register Sets (regs.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/regs.py](dereferencing/regs.py)

</details>



## 1. Overview and Scope
This page documents `dereferencing/regs.py`, which provides the architectural abstractions for CPU registers and flags across multiple supported target architectures (x86, x64, ARM, AArch64, and MIPS). It defines the `RegisterSet` class [dereferencing/regs.py:7-33]() to encapsulate register groups (program counter, stack pointers, frame pointers, flags, common general-purpose registers, and function arguments) and compute layout attributes like `max_len` [dereferencing/regs.py:25]() used by UI views.

---

## 2. The `RegisterSet` Class

The `RegisterSet` class is a container structure that models the CPU register profile for a specific architecture. It organizes registers into meaningful categories to allow views (such as the Registers view) to render them consistently, extract stack and frame pointer values, display flags, and identify argument registers.

### Key Attributes and Initialization

When initialized, `RegisterSet` accepts several optional parameters representing different register roles:
* `pc`: Program Counter register name (e.g., `'EIP'`, `'RIP'`, `'PC'`).
* `stack`: Stack Pointer register name (e.g., `'ESP'`, `'RSP'`, `'SP'`).
* `frame`: Frame Pointer register name if applicable (e.g., `'EBP'`, `'RBP'`, `'FP'`).
* `flags`: A collection of individual flag names.
* `flagsr`: The combined flags/status register name (e.g., `'EFL'`, `'PSR'`).
* `common`: A tuple of general-purpose register names.
* `args`: A tuple of argument-passing registers for the architecture's calling convention.

The constructor combines these categories into a unified list `self.all` and computes `self.max_len` for UI column alignment [dereferencing/regs.py:14-26]():

```python
    def __init__(self, pc=None, stack=None, frame=None,
                 flags=None, flagsr=None, common=tuple(), args=tuple()):
        self.pc = pc
        self.common = common
        self.stack = stack
        self.frame = frame
        self.flags = flags
        self.flagsr = flagsr
        self.args = args
        self.all = common + (frame, stack, pc, flagsr)
        self.all = list(filter(None, self.all))
        self.max_len = max(map(len, self.all))
```

It also implements standard collection protocols (`__len__` and `__iter__`) to make instances iterable over all defined primary registers [dereferencing/regs.py:27-33]().

```mermaid
classDiagram
    class RegisterSet {
        +string pc
        +string stack
        +string frame
        +tuple flags
        +string flagsr
        +tuple common
        +tuple args
        +list all
        +int max_len
        +__init__(pc, stack, frame, flags, flagsr, common, args)
        +__len__()
        +__iter__()
    }
    
    note for RegisterSet "Encapsulates architectural registers\nand calculates max_len for UI layout"
```
*Sources: `dereferencing/regs.py:7-34`*

---

## 3. Supported Architectures

`dereferencing/regs.py` defines register configurations for five major architectures. Each configuration maps specific register mnemonics to the roles expected by the deREferencing analysis and rendering engine.

### Architectural Definitions Table

| Architecture Constant | PC Register | Stack Pointer | Frame Pointer | Flags Register | Argument Registers | Common / General Registers |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `x86` [dereferencing/regs.py:40-45]() | `EIP` | `ESP` | `EBP` | `EFL` (Flags: `x86_flags`) | — | `EAX`, `EBX`, `ECX`, `EDX`, `ESI`, `EDI` |
| `x64` [dereferencing/regs.py:48-55]() | `RIP` | `RSP` | `RBP` | `EFL` (Flags: `x86_flags`) | `RDI`, `RSI`, `RDX`, `RCX`, `R8`, `R9` | `RAX`, `RBX`, `RCX`, `RDX`, `RDI`, `RSI`, `R8`-`R15` |
| `arm` [dereferencing/regs.py:57-63]() | `PC` | `SP` | — | `PSR` (Flags: 15 flags) | `R0`, `R1`, `R2`, `R3` | `R0`-`R12`, `LR` |
| `aarch64` [dereferencing/regs.py:65-69]() | `PC` | `SP` | — | `PSR` | `X0`, `X1`, `X2`, `X3` | `X0`-`X30`, `LR` |
| `mips` [dereferencing/regs.py:71-77]() | `PC` | `SP` | `FP` | — | `A0`, `A1`, `A2`, `A3` | `V0`, `V1`, `A0`-`A3`, `T0`-`T9`, `S0`-`S7` |

### X86 Flags Definition

For x86 and x64 targets, individual status and control flags are tracked via `x86_flags` [dereferencing/regs.py:37-38]():
```python
x86_flags = ('ID', 'VIP', 'VIF', 'AC', 'VM', 'RF', 'NT', 'IOPL', 'OF', 'DF',
             'IF', 'TF', 'SF', 'ZF', 'AF', 'PF', 'CF')
```

```mermaid
graph TD
    subcode["dereferencing/regs.py"]
    RS[RegisterSet Class] --> X86[x86 Definition]
    RS --> X64[x64 Definition]
    RS --> ARM[arm Definition]
    RS --> A64[aarch64 Definition]
    RS --> MIPS[mips Definition]

    X86 -->|uses| X86F[x86_flags]
    X64 -->|uses| X86F
    
    style RS fill:none,stroke:#000,stroke-width:2px
    style X86 fill:none,stroke:#000,stroke-width:1px
    style X64 fill:none,stroke:#000,stroke-width:1px
    style ARM fill:none,stroke:#000,stroke-width:1px
    style A64 fill:none,stroke:#000,stroke-width:1px
    style MIPS fill:none,stroke:#000,stroke-width:1px
```
*Sources: `dereferencing/regs.py:7-78`*

---

## 4. Layout Calculation (`max_len`)

When the registers view renders register names and their corresponding dereference chains, alignment is crucial for readability. The `max_len` property calculated during initialization [dereferencing/regs.py:25]() determines the maximum string length among all primary register names in `self.all`. 

UI components use this property to dynamically format register label columns so that values and pointer chains align vertically across the view, regardless of whether shorter names (like `PC`, `SP`) or longer names (like `EAX`, `R10`) are present in the active `RegisterSet`.

*Sources: `dereferencing/regs.py:14-26`*

---

# Page: Binary Analysis Utilities (utils.py)

# Binary Analysis Utilities (utils.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/qt_compat.py](dereferencing/qt_compat.py)
- [dereferencing/utils.py](dereferencing/utils.py)

</details>



The purpose and scope of `dereferencing/utils.py` is to provide binary analysis primitives and helper routines that bridge IDA Pro's low-level debugging APIs with high-level pointer and argument inspection logic. It handles call target resolution, standard type info lookups for APIs, compiler identification, and evaluation of function argument locations (`ArgLoc`) and call prototypes (`CallTypeInfo`).

---

## 1. Call Target Resolution

When tracking control flow or evaluating function calls, the plugin needs to resolve where a call instruction is branching or what import address is being invoked. The utility module provides functions to inspect instruction operands and disassembly lines to extract target addresses.

- `is_valid_ea(ea)`: Validates whether an effective address is neither `None` nor `idc.BADADDR` [dereferencing/utils.py:17-19]().
- `get_call_displ_dst(ea)`: Decodes an instruction at address `ea` using `idaapi.decode_insn` [dereferencing/utils.py:59-60](). If it is a call instruction [dereferencing/utils.py:63-64]() with a displacement operand (`idc.o_displ`) [dereferencing/utils.py:66](), it extracts the register name and offset, constructs the expression, and fetches the pointer value via `dbg.get_ptr(addr)` [dereferencing/utils.py:67-76]().
- `get_import_addr(ea)`: Parses the disassembly line of a call instruction at `ea` to locate import stubs or named references embedded in comments (e.g., `call rcx ; VirtualProtect`) [dereferencing/utils.py:81-96]().

### Call Target Resolution Data Flow

```mermaid
graph TD
    A["CallInstruction (EA)"] --> B["idaapi.decode_insn"]
    B --> C{{"Is Call Instruction?"}}
    C -->|Yes| D["Check Operand Type"]
    C -->|No| E["Return None"]
    D -->|o_displ| F["Extract Register & Offset"]
    F --> G["Compute Target Address"]
    G --> H["dbg.get_ptr(addr)"]
    D -->|Disassembly Line Parsing| I["idc.generate_disasm_line"]
    I --> J["Strip Tags & Split by '; '"]
    J --> K["str2ea(import_name)"]
```

Sources: [dereferencing/utils.py:17-96]()

---

## 2. Type Information Lookup

To present meaningful argument names, register contents, and calling conventions, `utils.py` interacts with IDA Pro's type library (`ida_typeinf`) to look up standard function signatures and API prototypes.

- `get_standard_func_type(funcname)`: Queries IDA's named types using `idaapi.get_named_type` and deserializes the type information into a `tinfo_t` structure, ensuring it represents a valid function [dereferencing/utils.py:21-30]().
- `get_api_name(ea)`: Extracts API names from decorated IDA names or segment names by splitting tokens and cleaning prefixes [dereferencing/utils.py:33-45]().
- `get_api_tinfo(ea)`: Combines `get_api_name` and `get_standard_func_type` to retrieve the type information (`tinfo_t`) for a given API address [dereferencing/utils.py:48-51]().
- `get_compiler_name()`: Inspects the database's information structure (`ida_idaapi.get_inf_structure()`) to return the compiler identifier string [dereferencing/utils.py:53-56]().

### Type Resolution Architecture

```mermaid
graph TD
    A["API Address (EA)"] --> B["get_api_name(ea)"]
    B --> C["Parsed API String"]
    C --> D["get_standard_func_type(funcname)"]
    D --> E["idaapi.get_named_type"]
    E --> F["Deserialized tinfo_t"]
    F --> G["Return Function Type"]
```

Sources: [dereferencing/utils.py:17-56]()

---

## 3. Argument Location Evaluation (`ArgLoc`)

The `ArgLoc` class encapsulates a single function argument, tracking its name, type information (`tinfo_t`), and storage location (`loc_t`) [dereferencing/utils.py:99-104](). It provides property accessors for size, declaration strings, and live runtime value evaluation.

### Location Types Handled by `ArgLoc`
- **`ALOC_NONE`**: Unlocated or empty argument location [dereferencing/utils.py:139-140]().
- **`ALOC_REG1`**: Single register argument; evaluates value using `idc.get_reg_value` [dereferencing/utils.py:142-144]().
- **`ALOC_REG2`**: Register pair argument (e.g., `edx:eax`); splits width and combines high/low values via bitwise operations [dereferencing/utils.py:146-155]().
- **`ALOC_STACK`**: Stack-based argument; computes offset relative to the stack pointer register (`dbg.registers.stack`) and reads dwords/qwords using `ida_bytes` [dereferencing/utils.py:157-170]().
- **`ALOC_RREL`**: Register-relative argument location (`ALOC_RREL`) [dereferencing/utils.py:171-174]().

### ArgLoc Evaluation Data Flow

```mermaid
graph TD
    A["ArgLoc Instance"] --> B["Check loc.atype()"]
    B -->|ALOC_REG1| C["idc.get_reg_value(reg_name)"]
    B -->|ALOC_REG2| D["Combine reg1_value and reg2_value"]
    B -->|ALOC_STACK| E["Get Stack Pointer & Add stkoff"]
    E --> F["ida_bytes.get_dword / get_qword"]
    B -->|ALOC_RREL| G["Get Reg Value + rrel.off"]
    B -->|ALOC_NONE| H["Return None"]
```

Sources: [dereferencing/utils.py:99-214]()

---

## 4. Call Site Type and Prototype Parsing (`CallTypeInfo`)

The `CallTypeInfo` class inspects a call instruction address (`ea`) to reconstruct its complete calling context, including return types, calling conventions, and the list of evaluated `ArgLoc` parameters [dereferencing/utils.py:216-227]().

- Initializes by resolving the function prototype at the call site.
- Populates argument lists with type details and storage locations.
- Implements custom string formatting (`__str__`) for debugging and UI display integration [dereferencing/utils.py:228-234]().

Sources: [dereferencing/utils.py:216-234]()

---

# Page: Pointer Dereferencing and Colorization

# Pointer Dereferencing and Colorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/colorizer.py](dereferencing/colorizer.py)

</details>



The pointer dereferencing and colorization core is responsible for translating raw numeric values and memory addresses into richly annotated, color-coded pointer chains. By inspecting memory segments, permissions, and pointer targets recursively, the rendering engine provides exploit-analyst-friendly visual representations inside IDA Pro views.

For detailed low-level specifications, refer to the child pages:
- [Memory Type Classification](#4.1) — Details on `T_STACK`, `T_HEAP`, `T_CODE`, `T_DATA`, `T_RODATA`, `T_RWX`, `T_VALUE`, segment inspection, and color mapping.
- [Chain Resolution and Formatting](#4.2) — Details on recursive pointer chasing, cycle detection, `DEREF_LIMIT`, area names, and string/disassembly previews.

---

## High-Level Architecture

The rendering pipeline bridges raw target process memory with IDA's UI color-string formatting capabilities. When a view requests a representation of a register or stack slot, the `Colorizer` class coordinates memory classification, recursive pointer dereferencing, and string formatting.

```mermaid
graph TD
    Val["RawValue"] -->|get_value_type| Type["MemoryType T_*"]
    Val -->|get_chain| Chain["Chain Objects"]
    Type -->|Colorizer| Color["Colored String"]
    Chain -->|Colorizer| Color
    Color -->|format_pointer_chain| UI["IDA View Widget"]

    sub:Sources["Sources: dereferencing/colorizer.py:29-196"]
```
*Figure 4.1: High-level rendering and colorization pipeline.*

Sources: `dereferencing/colorizer.py:29-196`

---

## 4.1 Memory Type Classification

Memory type classification inspects the target address to determine its semantic memory category (`T_STACK`, `T_HEAP`, `T_CODE`, `T_DATA`, `T_RODATA`, `T_RWX`, or `T_VALUE`). This process relies on checking whether addresses reside in loaded segments [dereferencing/colorizer.py:32-33](), querying segment names [dereferencing/colorizer.py:35](), matching stack segment boundaries [dereferencing/colorizer.py:40-41](), and evaluating segment permission flags (`SEGPERM_READ`, `SEGPERM_WRITE`, `SEGPERM_EXEC`) [dereferencing/colorizer.py:48-62]().

```mermaid
graph TD
    Eval["get_value_type(ea)"] --> CheckLoaded{Is Loaded?}
    CheckLoaded -->|No| TVal["T_VALUE"]
    CheckLoaded -->|Yes| CheckStack{Is Stack Segment?}
    CheckStack -->|Yes| TStack["T_STACK"]
    CheckStack -->|No| CheckHeap{Is Heap Segment?}
    CheckHeap -->|Yes| THeap["T_HEAP"]
    CheckHeap -->|No| CheckPerms{Inspect Perms & Flags}
    CheckPerms -->|RWX| TRWX["T_RWX"]
    CheckPerms -->|Code| TCode["T_CODE"]
    CheckPerms -->|RW Data| TData["T_DATA"]
    CheckPerms -->|RO Data| TRoData["T_RODATA"]

    sub:Sources["Sources: dereferencing/colorizer.py:29-64"]
```
*Figure 4.2: Memory classification decision tree.*

For a comprehensive breakdown of each memory type, permission checks, color mappings, and legend integration, see [Memory Type Classification](#4.1).

Sources: `dereferencing/colorizer.py:29-64`

---

## 4.2 Chain Resolution and Formatting

Once an initial memory address or value is identified, the engine resolves multi-level pointer chains using `get_chain()` and the `Chain` helper class [dereferencing/colorizer.py:67-110](). It iteratively fetches pointers via `dbg.get_ptr()` [dereferencing/colorizer.py:75] while protecting against infinite reference cycles and enforcing `config.DEREF_LIMIT` boundaries [dereferencing/colorizer.py:76-86](). 

The resulting chain elements (`ChainValue`) are processed by `Colorizer.format_pointer_chain()` [dereferencing/colorizer.py:176-196]() to produce arrows, colorized address tokens, disassembly snippets, and memory-string previews.

For deep technical details on chain resolution logic, cycle breaking, and advanced formatting handlers, see [Chain Resolution and Formatting](#4.2).

Sources: `dereferencing/colorizer.py:67-196`

---

# Page: Memory Type Classification

# Memory Type Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/colorizer.py](dereferencing/colorizer.py)
- [dereferencing/dbg.py](dereferencing/dbg.py)

</details>



## Purpose and Scope

Section 4.1 covers the memory type classification subsystem within the `deREferencing` plugin [dereferencing/colorizer.py:1](). During live debugging, raw pointer values and memory addresses must be categorized semantically (e.g., stack, heap, code, data) to provide appropriate syntax highlighting, color-coded pointer chains, and structural context inside custom IDA views. This page details the memory classification constants, the segment and permission inspection logic implemented in `get_value_type()`, and the color mapping architecture handled by the `Colorizer` class [dereferencing/colorizer.py:122]().

---

## Memory Type Constants

The plugin defines seven distinct memory classification constants in `dereferencing/colorizer.py` [dereferencing/colorizer.py:20-26]():

* `T_STACK` (`0`): Identifies addresses residing within thread stack regions or designated stack segments [dereferencing/colorizer.py:20]().
* `T_HEAP` (`1`): Identifies addresses located within heap memory regions [dereferencing/colorizer.py:21]().
* `T_CODE` (`2`): Identifies executable code instructions or segments with Read and Execute permissions [dereferencing/colorizer.py:22]().
* `T_DATA` (`3`): Identifies writable data sections (Read and Write permissions) [dereferencing/colorizer.py:23]().
* `T_RODATA` (`4`): Identifies read-only data sections (Read-only permissions) [dereferencing/colorizer.py:24]().
* `T_RWX` (`5`): Identifies memory regions with Read, Write, and Execute permissions simultaneously (often exploited as shellcode areas) [dereferencing/colorizer.py:25]().
* `T_VALUE` (`6`): The default fallback type for raw scalar values, unmapped addresses, or non-pointer integers [dereferencing/colorizer.py:26]().

Sources: [dereferencing/colorizer.py:20-26]()

---

## Implementation of `get_value_type()`

The core inspection routine is `get_value_type(ea)`, which evaluates an effective address (`ea`) to determine its appropriate classification `T_*` constant [dereferencing/colorizer.py:29-64]().

```python
def get_value_type(ea):
    addr_type = T_VALUE

    if not idaapi.is_loaded(ea):
        return addr_type

    segm_name = idc.get_segm_name(ea) or ""
    segm = idaapi.getseg(ea)
    flags = idc.get_full_flags(ea)
    is_code = idc.is_code(flags)

    if "stack" in segm_name.lower() or \
    (dbg.stack_segm and segm and dbg.stack_segm.start_ea == segm.start_ea):
        addr_type = T_STACK

    elif "heap" in segm_name.lower():
        addr_type = T_HEAP

    elif segm is not None:
        if not is_code and segm.perm & idaapi.SEGPERM_READ and \
        segm.perm & idaapi.SEGPERM_WRITE and \
        segm.perm & idaapi.SEGPERM_EXEC:
            addr_type = T_RWX

        elif is_code or \
        (segm.perm & idaapi.SEGPERM_READ and segm.perm & idaapi.SEGPERM_EXEC):
            addr_type = T_CODE

        elif segm.perm & idaapi.SEGPERM_READ and \
        segm.perm & idaapi.SEGPERM_WRITE:
            addr_type = T_DATA

        elif segm.perm & idaapi.SEGPERM_READ:
            addr_type = T_RODATA

    return addr_type
```

### Inspection Steps
1. **Validity Check**: Verifies if the target address is mapped and loaded in the debug target using `idaapi.is_loaded(ea)` [dereferencing/colorizer.py:32](). If unmapped, it immediately returns `T_VALUE`.
2. **Segment & Flag Retrieval**: Queries IDA's segment name via `idc.get_segm_name(ea)`, fetches the segment structure via `idaapi.getseg(ea)`, and inspects IDA flags using `idc.get_full_flags(ea)` [dereferencing/colorizer.py:35-38]().
3. **Stack Detection**: Checks if the segment name contains the string `"stack"` (case-insensitive) or matches the current thread's stack segment (`dbg.stack_segm`) [dereferencing/colorizer.py:40-41]().
4. **Heap Detection**: Checks if the segment name contains `"heap"` [dereferencing/colorizer.py:44-45]().
5. **Permission & Code Analysis**: Inspects segment permission bits (`idaapi.SEGPERM_READ`, `idaapi.SEGPERM_WRITE`, `idaapi.SEGPERM_EXEC`) and instruction flags (`is_code`) to categorize into `T_RWX`, `T_CODE`, `T_DATA`, or `T_RODATA` [dereferencing/colorizer.py:47-62]().

Sources: [dereferencing/colorizer.py:29-64]()

---

## Memory Classification Architecture

The following diagram bridges the natural language concepts of memory regions to their corresponding code entities and functions in `dereferencing/colorizer.py` and `dereferencing/dbg.py`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Stack["Thread Stack Memory"]
        NL_Heap["Heap Allocation"]
        NL_RWX["Writable Executable Shellcode Region"]
        NL_Code["Executable Instructions"]
        NL_Data["Writable Global Variables"]
        NL_Rodata["Read-Only Constants"]
        NL_Unmapped["Unmapped Scalar Value"]
    end

    subgraph "Code_Entity_Space"
        GV_Func["get_value_type(ea)"]
        DBG_Stack["dbg.stack_segm"]
        IDA_Loaded["idaapi.is_loaded(ea)"]
        IDA_Seg["idaapi.getseg(ea)"]
        
        T_Stack_Const["T_STACK (0)"]
        T_Heap_Const["T_HEAP (1)"]
        T_RWX_Const["T_RWX (5)"]
        T_Code_Const["T_CODE (2)"]
        T_Data_Const["T_DATA (3)"]
        T_Rodata_Const["T_RODATA (4)"]
        T_Value_Const["T_VALUE (6)"]
    end

    NL_Stack -->|Evaluated_by| GV_Func
    NL_Heap -->|Evaluated_by| GV_Func
    NL_RWX -->|Evaluated_by| GV_Func
    NL_Code -->|Evaluated_by| GV_Func
    NL_Data -->|Evaluated_by| GV_Func
    NL_Rodata -->|Evaluated_by| GV_Func
    NL_Unmapped -->|Evaluated_by| GV_Func

    GV_Func --> IDA_Loaded
    GV_Func --> IDA_Seg
    GV_Func --> DBG_Stack

    IDA_Seg -->|Stack_Check| T_Stack_Const
    IDA_Seg -->|Heap_Check| T_Heap_Const
    IDA_Seg -->|PERM_R_W_X| T_RWX_Const
    IDA_Seg -->|PERM_R_X_or_Code| T_Code_Const
    IDA_Seg -->|PERM_R_W| T_Data_Const
    IDA_Seg -->|PERM_R| T_Rodata_Const
    IDA_Loaded -->|Not_Loaded| T_Value_Const
```
Sources: [dereferencing/colorizer.py:20-64](), [dereferencing/dbg.py:115-122]()

---

## Color Mapping and Legend

Once `get_value_type()` assigns a `T_*` classification to an address, the `Colorizer` class translates the type and its value into color-coded string representations using IDA's built-in color formatting constants (`idaapi.COLSTR`) [dereferencing/colorizer.py:122-155]().

### Colorizer Mapping Table

| Memory Type Constant | Colorizer Method | IDA Color Constant | Visual Intent |
| :--- | :--- | :--- | :--- |
| `T_STACK` (`0`) | `as_stack()` | `idaapi.SCOLOR_SEGNAME` | Stack frame tracking |
| `T_HEAP` (`1`) | `as_heap()` | `idaapi.SCOLOR_VOIDOP` | Heap chunk identification |
| `T_CODE` (`2`) | `as_code()` | `idaapi.SCOLOR_CREFTAIL` | Instruction pointers / Code |
| `T_DATA` (`3`) | `as_data()` | `idaapi.SCOLOR_IMPNAME` | Writable global variables |
| `T_RODATA` (`4`) | `as_rodata()` | `idaapi.SCOLOR_NUMBER` | Read-only literals / constants |
| `T_RWX` (`5`) | `as_rwx()` | `idaapi.SCOLOR_MACRO` | Executable heap/stack (Exploit vectors) |
| `T_VALUE` (`6`) | `as_value()` | `idaapi.SCOLOR_SYMBOL` | Default raw integers / scalars |

Sources: [dereferencing/colorizer.py:122-155]()

---

## Colorization and Chain Resolution Pipeline

The relationship between raw memory values, `Chain` objects, `ChainValue` instances, and the `Colorizer` rendering pipeline is illustrated below.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        Raw_Val["Raw Address / Register Value"]
        Get_Chain["get_chain(value)"]
        Chain_Cls["Chain(ptr)"]
        Chain_Val["ChainValue(level, val, type)"]
        Val_Type["get_value_type(v)"]
        Col_Obj["Colorizer()"]
        Col_Map["Colorizer.colours dictionary"]
        Format_Ptr["Colorizer.format_pointer_chain()"]
    end

    Raw_Val -->|Passed_to| Get_Chain
    Get_Chain -->|Returns_List| Chain_Cls
    Chain_Cls -->|Iterates_Elements| Chain_Val
    Chain_Val -->|Inspects_Address| Val_Type
    Val_Type -->|Returns_T_Type| Chain_Val
    
    Chain_Val -->|Colorized_by| Col_Obj
    Col_Obj --> Col_Map
    Col_Map -->|Maps_T_Stack_to_SCOLOR_SEGNAME| Col_Method["idaapi.COLSTR()"]
    Col_Method --> Format_Ptr
```
Sources: [dereferencing/colorizer.py:67-164]()

---

# Page: Chain Resolution and Formatting

# Chain Resolution and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/colorizer.py](dereferencing/colorizer.py)
- [dereferencing/config.py](dereferencing/config.py)

</details>



This page documents the pointer chain resolution and formatting subsystem of the `deREferencing` plugin, implemented primarily in `dereferencing/colorizer.py`. It covers how raw register or memory values are dereferenced recursively, how cycles and depth limits are handled, and how the resulting chains are formatted with colorized pointers, area names, disassembly snippets, and memory-string previews.

---

## Core Data Structures: `Chain` and `ChainValue`

The resolution engine transforms a raw pointer value into a sequence of dereferenced addresses and metadata blocks using the `get_chain()` function, the `Chain` class, and the `ChainValue` class [dereferencing/colorizer.py:67-120]().

- **`get_chain(value, limit)`**: Iteratively queries the debugger target for pointer values via `dbg.get_ptr()` [dereferencing/colorizer.py:75](). It verifies that memory addresses are loaded using `idaapi.is_loaded()` [dereferencing/colorizer.py:72] before traversing deeper.
- **`Chain`**: A container class initialized with a starting pointer `ptr` [dereferencing/colorizer.py:89-95](). It invokes `get_chain()` during instantiation [dereferencing/colorizer.py:97]() and populates a list of `ChainValue` objects [dereferencing/colorizer.py:101-103](). It tracks whether recursion was halted due to limit constraints via `self.limit_exceeded` [dereferencing/colorizer.py:93]().
- **`ChainValue`**: Represents a single node within a pointer chain, storing its nesting `level`, raw numerical `value`, and memory `type` classification [dereferencing/colorizer.py:112-117]().

```mermaid
graph TD
    A["User Value / Register"] --> B["Chain.__init__"]
    B --> C["get_chain(value)"]
    C -->|Iterate dbg.get_ptr| D["ChainValue objects"]
    D --> E["Chain.values list"]

    sub5["Sources: dereferencing/colorizer.py:67-110"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Chain Resolution Data Flow from Natural Language Concepts to Code Entities (`get_chain`, `Chain`, `ChainValue`).*

**Sources:** `dereferencing/colorizer.py:67-120`

---

## Cycle Detection and `DEREF_LIMIT` Handling

To prevent infinite loops during pointer resolution (e.g., circular references or self-referential pointers) and runaway memory traversal, `get_chain()` implements dual safety checks:

1. **Depth Limit (`DEREF_LIMIT`)**: Traversal terminates once the iteration count reaches `config.DEREF_LIMIT` (default: 20) [dereferencing/config.py:10](), [dereferencing/colorizer.py:76]().
2. **Cycle Detection**: The algorithm tracks historical values in the `result` list. If `result.count(next_val) >= 2` or the address is not loaded (`not idaapi.is_loaded(next_val)`), traversal stops immediately (`stop = True`) [dereferencing/colorizer.py:77-79]().

If traversal stops due to hitting the limit rather than reaching a terminal unmapped/non-pointer value, `exceeded` is set to `True` [dereferencing/colorizer.py:85](), marking `chain.limit_exceeded` [dereferencing/colorizer.py:98]().

**Sources:** `dereferencing/colorizer.py:67-87`, `dereferencing/config.py:1-20`

---

## Pointer Chain Formatting (`format_pointer_chain`)

The `Colorizer.format_pointer_chain()` method transforms a raw address into a rich, colorized presentation string [dereferencing/colorizer.py:176-196](). It relies on configuration constants such as `config.MAX_DEREF_LEVELS` [dereferencing/config.py:9]() and `config.ARROW_SYMBOL` [dereferencing/config.py:6]().

```mermaid
graph TD
    A["format_pointer_chain(value)"] --> B["Colorizer.get_ptr_chain"]
    B --> C["Colorize Base Value"]
    C --> D{"Len vals > MAX_DEREF_LEVELS?"}
    D -->|Yes| E["Truncate & Add [...]"]
    D -->|No| F["Append Intermediate Pointers"]
    E --> G["Append get_value_info"]
    F --> G
    G --> H{"limit_exceeded?"}
    H -->|Yes| I["Append [...]"]
    H -->|No| J["Return Formatted String"]

    sub6["Sources: dereferencing/colorizer.py:176-196"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Pointer Chain Formatting Pipeline (`format_pointer_chain`, `Colorizer`, `config`).*

### Formatting Steps:
1. **Base Value**: Colorizes the initial pointer (`chain[0]`) based on its segment memory type [dereferencing/colorizer.py:181]().
2. **Intermediate Pointers**: Iterates through intermediate dereferenced pointers, separated by `config.ARROW_SYMBOL` (default: `→`) [dereferencing/colorizer.py:133](), [dereferencing/colorizer.py:188]().
3. **Level Truncation**: If the dereference depth exceeds `config.MAX_DEREF_LEVELS`, the chain is visually truncated with an `[...]" indicator [dereferencing/colorizer.py:184-190]().
4. **Target Information**: Appends value metadata, disassembly snippets, or string previews via `get_value_info()` to the terminal node [dereferencing/colorizer.py:192]().
5. **Limit Indicator**: Appends a trailing `[...]` if `chain.limit_exceeded` is true [dereferencing/colorizer.py:193-194]().

**Sources:** `dereferencing/colorizer.py:176-196`, `dereferencing/config.py:1-20`

---

## Value Info, Area Names, Disassembly, and Memory-String Previews

Terminal nodes and pointer resolutions are supplemented with context previews to aid debugging:

- **Memory-String Previews (`as_mem_string`)**: If a pointer resolves to printable ASCII strings, `as_mem_string()` formats a truncated preview capped at `config.MAX_STRING_LENGTH` (default: 50 characters) [dereferencing/config.py:8](), [dereferencing/colorizer.py:204-210](). Non-printable or raw bytes are scrubbed using `strip_str()` [dereferencing/colorizer.py:231-235]().
- **Disassembly Snippets (`get_disasm`)**: Code segment references fetch instruction disassembly via `idc.GetDisasm(ea)` [dereferencing/colorizer.py:236-239](), stripped of extra whitespace using `strip_disas_spaces()` [dereferencing/colorizer.py:228-229]().
- **Area/Segment Names**: Memory regions are categorized via `get_value_type()` into `T_STACK`, `T_HEAP`, `T_CODE`, `T_DATA`, `T_RODATA`, `T_RWX`, or `T_VALUE` [dereferencing/colorizer.py:20-64](), mapping to specific IDA color constants (e.g., `idaapi.SCOLOR_SEGNAME`, `idaapi.SCOLOR_NUMBER`) [dereferencing/colorizer.py:135-154]() governed by flags like `SHOW_AREA_NAME` [dereferencing/config.py:13]().

**Sources:** `dereferencing/colorizer.py:20-64`, `dereferencing/colorizer.py:122-242`, `dereferencing/config.py:1-20`

---

# Page: UI Views

# UI Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/views/custom.py](dereferencing/views/custom.py)
- [dereferencing/views/registers.py](dereferencing/views/registers.py)
- [dereferencing/views/stack.py](dereferencing/views/stack.py)

</details>



## Purpose and Scope

The `deREferencing` plugin provides specialized custom IDA Pro widgets designed to emulate GDB exploit development tools. These views present live register states, flag configurations, call arguments, return addresses, and stack contents enriched with dereferenced pointer chains, memory type classifications, and interactive navigation actions. 

This is a parent page providing a high-level architectural overview of the UI subsystem. For detailed technical specifications, implementation internals, and control flows, refer to the respective child pages:
- [CustViewer Base and Navigation](#5.1)
- [Registers and Flags View](#5.2)
- [Stack View](#5.3)
- [Qt Compatibility Layer](#5.4)

Title: "UI Views Architecture Mapping"
```mermaid
graph TD
    subclass["UI Views Subsystem"]
    subclass --> Cust["CustViewer Base [dereferencing/views/custom.py:29-164]()"]
    subclass --> Regs["Registers & Flags [dereferencing/views/registers.py:15-216]()"]
    subclass --> Stack["Stack View [dereferencing/views/stack.py:16-175]()"]
    subclass --> Qt["Qt Compatibility [dereferencing/qt_compat.py:1-21]()"]

    Cust -->|Base Class| CV[CustViewer]
    Regs -->|PluginForm Container| RF[RegsFlagsViewer]
    Stack -->|Stack Iteration| SV[StackViewer]
    Qt -->|Binding Selection| QC[QtCore/QtWidgets]
```
Sources: `dereferencing/views/custom.py:29-165`, `dereferencing/views/registers.py:15-216`, `dereferencing/views/stack.py:16-176`, `dereferencing/qt_compat.py:1-50`

---

## 5.1 CustViewer Base and Navigation

The foundation of the plugin's custom text widgets is implemented in `dereferencing/views/custom.py`. The `CustViewer` class inherits from IDA Pro's `idaapi.simplecustviewer_t` and mixes in the `Colorizer` class to provide color-coded text rendering and expression evaluation [dereferencing/views/custom.py:29-33]().

`CustViewer` handles expression resolution (`resolve_expr`) into effective addresses (`EAs`), view discovery across IDA versions (`find_disass_view`, `find_hex_view`), window jumps (`jump_in_disassembly`, `jump_in_new_window`, `jump_in_hex`), memory dumping (`dump_memory`), and status bar suppression via `StatusHider` [dereferencing/views/custom.py:34-164]().

For detailed implementation, methods, and navigation handlers, see [CustViewer Base and Navigation](#5.1).

Sources: `dereferencing/views/custom.py:29-165`

---

## 5.2 Registers and Flags View

The registers and flags interface is housed in `dereferencing/views/registers.py`. It uses a custom `PluginForm` container (`RegsFlagsViewer`) that hosts a `RegistersViewer` widget, an optional `FlagsView` widget, and a splitter layout (`MySplitter`) [dereferencing/views/registers.py:1-216]().

`RegistersViewer` iterates through architecture registers, formatting and colorizing their values via pointer chains [dereferencing/views/registers.py:139-152](). It also parses upcoming call instructions (`parse_call_args`), inspects return addresses (`parse_return_address`), displays Windows Last Error (`GLE`) codes (`last_error_str`), and appends a color legend (`add_legend`) [dereferencing/views/registers.py:26-173]().

For detailed layout structures, splitter synchronization, and argument parsing logic, see [Registers and Flags View](#5.2).

Sources: `dereferencing/views/registers.py:1-216`

---

## 5.3 Stack View

The stack inspection widget is defined in `dereferencing/views/stack.py` through the `StackViewer` class, which extends `CustViewer` [dereferencing/views/stack.py:16-18](). 

`StackViewer` dynamically synchronizes its base address with the current stack pointer register (`idc.get_reg_value(dbg.registers.stack)`) or a user-defined expression (`base_expr`) [dereferencing/views/stack.py:123-138](). It renders a configurable number of stack entries (`config.STACK_ENTRIES`), supports live memory patching (`modify_value`), handles double-click disassembly navigation (`OnDblClick`), and registers context menu actions for jumping and memory dumping [dereferencing/views/stack.py:25-102]().

For detailed information on stack entry evaluation, memory editing, and window positioning, see [Stack View](#5.3).

Sources: `dereferencing/views/stack.py:16-176`

---

## 5.4 Qt Compatibility Layer

To support both legacy and modern IDA Pro versions (such as IDA 8.x and IDA 9.0), the plugin relies on a centralized compatibility wrapper in `dereferencing/qt_compat.py`. 

This module abstracts Qt import resolution, conditionally selecting between `PySide6` and `PyQt5` depending on the running IDA environment. The UI views require underlying Qt widgets and event filters (such as `StatusHider`) to manipulate widget visibility and layout geometry.

For detailed compatibility handling and API mappings, see [Qt Compatibility Layer](#5.4).

Title: "UI Dependency Graph"
```mermaid
graph LR
    RV["RegistersViewer [dereferencing/views/registers.py:15]()"] --> DBG["dbg.py"]
    SV["StackViewer [dereferencing/views/stack.py:16]()"] --> DBG["dbg.py"]
    CV["CustViewer [dereferencing/views/custom.py:29]()"] --> QT["qt_compat.py"]
    RV --> ACT["actions.py"]
    SV --> ACT["actions.py"]
```
Sources: `dereferencing/views/registers.py:15`, `dereferencing/views/stack.py:16`, `dereferencing/views/custom.py:29`, `dereferencing/qt_compat.py:1-50`

---

# Page: CustViewer Base and Navigation

# CustViewer Base and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/views/custom.py](dereferencing/views/custom.py)

</details>



## 1. Overview and Scope
This page covers section **5.1 CustViewer Base and Navigation**, detailing the underlying custom widget framework defined in `dereferencing/views/custom.py`. `CustViewer` serves as the shared base class for custom IDA views provided by the plugin (such as the stack and register views), combining IDA's `simplecustviewer_t` with the `Colorizer` mixin. It handles expression resolution to effective addresses (EAs), navigation actions (jumping in disassembly, new windows, or hex views), view discovery, memory dumping capabilities, and UI cleanup via `StatusHider`.

---

## 2. Implementation and Key Components

### 2.1 StatusHider (`dereferencing/views/custom.py`)
`StatusHider` is a `QtCore.QObject` event filter used to suppress and collapse the built-in status bar widget inside custom views, maximizing screen real estate for register and stack information [dereferencing/views/custom.py:18-27]().

```mermaid
graph TD
    A["StatusHider.eventFilter"] --> B{"Event Type?"}
    B -->|Show, Resize, LayoutRequest| C["obj.setMinimumHeight(0)"]
    C --> D["obj.setMaximumHeight(0)"]
    D --> E["obj.hide()"]
    E --> F["Return False"]
    B -->|Other Events| F
```
*Sources: [dereferencing/views/custom.py:18-27]()*

### 2.2 CustViewer Class (`dereferencing/views/custom.py`)
`CustViewer` inherits from `idaapi.simplecustviewer_t` and `Colorizer` [dereferencing/views/custom.py:29-33](). It provides expression evaluation, navigation helpers, and layout adjustments.

```mermaid
classDiagram
    class simplecustviewer_t {
        +GetWidget()
        +GetCurrentWord()
    }
    class Colorizer {
        +colorize()
    }
    class CustViewer {
        +get_current_word() str
        +resolve_expr(expr) int
        +get_current_expr_ea() int
        +jump_in_disassembly()
        +jump_in_new_window()
        +jump_in_hex()
        +find_disass_view() TWidget
        +find_hex_view() TWidget
        +jumpto_in_view(view, ea)
        +dump_memory()
        +hide_ida_status_bar()
    }
    simplecustviewer_t <|-- CustViewer
    Colorizer <|-- CustViewer
```
*Sources: [dereferencing/views/custom.py:29-164]()*

#### Expression Resolution & Navigation
- **`get_current_word()`**: Retrieves the currently highlighted word via `self.GetCurrentWord()` and strips color tags using `idaapi.tag_remove()` [dereferencing/views/custom.py:34-38]().
- **`resolve_expr(expr)`**: Parses strings into effective addresses (EAs). It strips parentheses, attempts hexadecimal `int()` conversion, checks for segment names using `idaapi.get_segm_by_name()`, and falls back to `idaapi.str2ea()` [dereferencing/views/custom.py:40-53]().
- **`jump_in_disassembly()` / `jump_in_hex()`**: Resolves the current expression, locates the active disassembly view (`IDA View-<PC/Reg/Letter>`) or hex view (`Hex View-1` through `9`), and navigates to the target EA [dereferencing/views/custom.py:62-123]().
- **`jump_in_new_window()`**: Opens a new disassembly window named `D-<ea:#x>` and jumps to the target address [dereferencing/views/custom.py:75-86]().

#### Utility Actions
- **`dump_memory()`**: Prompts the user for a dump size (defaulting to pointer size) and output file path, then reads raw bytes via `idc.get_bytes()` and writes them to disk [dereferencing/views/custom.py:126-151]().
- **`hide_ida_status_bar()`**: Converts the underlying IDA widget to a PyQt widget, locates the `QtWidgets.QStatusBar`, installs the `StatusHider` event filter, and forces zero height [dereferencing/views/custom.py:154-164]().

---

## 3. Data Flow: Navigation and Expression Resolution

```mermaid
sequenceDiagram
    participant User
    participant CustViewer as CustViewer (custom.py)
    participant IDA as IDA Kernel / API

    User->>CustViewer: Trigger Navigation Action (e.g., jump_in_disassembly)
    CustViewer->>CustViewer: get_current_word()
    CustViewer->>IDA: idaapi.tag_remove()
    CustViewer->>CustViewer: resolve_expr(symbol)
    alt Hex String / Segment / Symbol
        CustViewer->>IDA: str2ea() / get_segm_by_name()
    end
    CustViewer->>CustViewer: find_disass_view()
    CustViewer->>IDA: idaapi.find_widget()
    CustViewer->>IDA: idaapi.activate_widget()
    CustViewer->>IDA: idaapi.jumpto(ea)
```
*Sources: [dereferencing/views/custom.py:34-123]()*

---

## Sources
- [dereferencing/views/custom.py]()

---

# Page: Registers and Flags View

# Registers and Flags View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/views/registers.py](dereferencing/views/registers.py)
- [dereferencing/win2_errors.py](dereferencing/win2_errors.py)

</details>



## Purpose and Scope
This section covers the technical implementation of the Registers and Flags View provided by the `RegistersViewer` class in `dereferencing/views/registers.py`. The view operates as a specialized custom IDA viewer (`CustViewer`) that displays architecture registers, live dereference chains, flag states, Windows Last Error (GLE) codes, parsed function call arguments, and return addresses during active debugging sessions.

---

## 1. Class Architecture and Initialization
`RegistersViewer` inherits from `CustViewer` (defined in `dereferencing/views/custom.py`) and acts as the central UI component for register state visualization [dereferencing/views/registers.py:15-25]. 

```python
class RegistersViewer(CustViewer):
    def __init__(self, parent):
        super(RegistersViewer, self).__init__()
        self.parent     = parent
        self.title      = None
        self.last_error = None
        self.actions    = None
        self.args_info  = None
        self.args_lineo = None
        self.menu_actions = []
```

The constructor initializes tracking fields for call argument metadata (`self.args_info`), line offsets (`self.args_lineo`), and the last recorded Windows error code (`self.last_error`).

Sources: `dereferencing/views/registers.py:15-25`

---

## 2. Refresh Loop and State Management
The primary execution driver for updating the view is `reload_info()`, which executes whenever the debug target suspends execution (`dbg.is_process_suspended()`) [dereferencing/views/registers.py:139-174].

```mermaid
title "RegistersViewer Reload Flow"
graph TD
    A["RegistersViewer.reload_info"] --> B{"dbg.is_process_suspended"}
    B -- "False" --> C["Return False"]
    B -- "True" --> D["ClearLines & set_thread_info"]
    D --> E["Iterate dbg.registers"]
    E --> F["colorize_register"]
    F --> G{"dbg.is_pefile"}
    G -- "True" --> H["last_error_str"]
    G -- "False" --> I["Decode Instruction at pc"]
    H --> I
    I --> J{"idaapi.is_call_insn"}
    J -- "True" --> K["parse_call_args"]
    J -- "False" --> L{"idaapi.is_ret_insn"}
    L -- "True" --> M["parse_return_address"]
    K --> N{"config.SHOW_LEGEND"}
    L --> N
    M --> N
    N -- "True" --> O["add_legend"]
    N -- "False" --> P["Return True"]
    O --> P
```
Sources: `dereferencing/views/registers.py:139-174`

### Register Change Tracking and Colorization
Register value modifications are tracked per refresh cycle via `get_reg_label()` [dereferencing/views/registers.py:175-184]. If a register value differs from its previous state stored in `self.reg_vals`, a leading asterisk (`*`) is appended to the register name label, and the line highlight configuration is toggled [dereferencing/views/registers.py:40, dereferencing/views/registers.py:175-184].

```python
    def get_reg_label(self, reg, val):
        changed = False
        if self.reg_vals[reg] != val:
            regname = f"*{reg}"
            self.reg_vals[reg] = val
            changed = True
        else:
            regname = f" {reg}"
        regname = regname.ljust(dbg.registers.max_len+2)
        return regname, changed
```

`colorize_register()` fetches the pointer chain for each register value using `self.get_ptr_chain()` [dereferencing/views/registers.py:186-216]. It applies dereference level constraints defined by `config.MAX_DEREF_LEVELS` and appends truncation indicators (`[...\-]`) when limits are exceeded [dereferencing/views/registers.py:205-215].

Sources: `dereferencing/views/registers.py:40`, `dereferencing/views/registers.py:175-216`

---

## 3. Call Argument and Return Address Parsing
When the instruction pointer points to a call or return instruction, `RegistersViewer` extracts semantic context to assist exploit analysis.

```mermaid
title "Call Argument and Return Parsing Architecture"
graph TD
    A["RegistersViewer.reload_info"] --> B["idaapi.decode_insn"]
    B --> C{"is_call_insn"}
    C -- "True" --> D["parse_call_args"]
    D --> E["utils.get_call_args"]
    E --> F["calc_max_length_args_names"]
    F --> G["colorize_call_arg"]
    B --> H{"is_ret_insn"}
    H -- "True" --> I["parse_return_address"]
    I --> J["idc.get_reg_value stack"]
    J --> K["dbg.get_ptr sp + offset"]
```
Sources: `dereferencing/views/registers.py:95-135`, `dereferencing/views/utils.py`

### Call Arguments
`parse_call_args()` calls `utils.get_call_args(pc)` to retrieve argument declarations and current values [dereferencing/views/registers.py:95-115]. Each argument is formatted and colorized via `colorize_call_arg()` [dereferencing/views/registers.py:63-81], displaying types, names, and dereferenced values aligned by `calc_max_length_args_names()` [dereferencing/views/registers.py:82-92].

### Return Address
`parse_return_address()` inspects return instructions (`idaapi.is_ret_insn`), evaluates stack offsets (such as `ret 0xc`), and resolves the return address value from the stack pointer using `dbg.get_ptr()` [dereferencing/views/registers.py:116-135].

Sources: `dereferencing/views/registers.py:63-135`

---

## 4. Windows Last Error (GLE) Integration
For PE targets (`dbg.is_pefile`), `last_error_str()` queries the operating system's last error code through `dbg.get_last_error()` [dereferencing/views/registers.py:43-61].

```python
    def last_error_str(self):
        result = None
        changed = False
        last_error = dbg.get_last_error()

        if last_error is not None:
            if last_error != self.last_error:
                result = '*'
                changed = True
            else:
                result = ' '

            result += f"GLE {self.as_value(dbg.format_ptr(last_error))}"
            error_name = win2_errors.error_code_to_name(last_error)
            if error_name:
                result += f" ({error_name})"

            self.last_error = last_error
        return result, changed
```

If the error code changes between suspensions, the entry is marked with an asterisk (`*`) and resolved to its symbolic constant name using `win2_errors.error_code_to_name()` [dereferencing/views/registers.py:43-61, dereferencing/win2_errors.py].

Sources: `dereferencing/views/registers.py:43-61`, `dereferencing/win2_errors.py`

---

## 5. Legend and Colorization Support
`RegistersViewer.add_legend()` appends a color-coded memory classification footer to the view when `config.SHOW_LEGEND` is enabled [dereferencing/views/registers.py:26-35, dereferencing/views/registers.py:171-172]. The legend highlights memory type indicators including stack, heap, code, data, rodata, rwx, and raw values.

Sources: `dereferencing/views/registers.py:26-35`, `dereferencing/views/registers.py:171-172`

---

# Page: Stack View

# Stack View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/views/stack.py](dereferencing/views/stack.py)

</details>



## Purpose and Scope

This page covers section 5.3 of the `deREferencing` plugin wiki, detailing the implementation of the stack view widget (`StackViewer`) located in `dereferencing/views/stack.py`. The `StackViewer` class inherits from `CustViewer` (`dereferencing/views/custom.py`) and provides an interactive, live-updating IDA view that renders the target process stack, showing pointer chains, offsets, memory patching capabilities, custom base expression synchronization, and double-click navigation.

Sources: [dereferencing/views/stack.py:16-175]()

---

## 1. Class Architecture and Initialization

`StackViewer` represents the custom IDA view for stack inspection. During initialization, it sets up state attributes like `base_expr` (for custom stack base synchronization) and hooks into the IDA debugger event system via `dbg.DbgHooks` [dereferencing/views/stack.py:16-24]().

```
+-------------------------------------------------------+
|                       CustViewer                      |
|                  (dereferencing/views/custom.py)      |
+-------------------------------------------------------+
                           ^
                           | inherits
+-------------------------------------------------------+
|                      StackViewer                      |
|                (dereferencing/views/stack.py)         |
+-------------------------------------------------------+
| - base_expr: str | None                               |
| - hook: dbg.DbgHooks | None                           |
| - menu_actions: list                                  |
+-------------------------------------------------------+
| + Create(title)                                       |
| + reload_info()                                       |
| + jump_to()                                           |
| + set_stack_entries()                                 |
| + modify_value()                                      |
| + OnDblClick(shift)                                   |
| + set_window_position()                               |
+-------------------------------------------------------+
```

Diagram: Class Hierarchy and Responsibility for `StackViewer`
Sources: [dereferencing/views/stack.py:16-102](), [dereferencing/views/custom.py:1-10]()

---

## 2. Base Address and Expression Synchronization (`reload_info`)

The core rendering engine of the stack view is `reload_info()`, which retrieves the current stack frame or evaluated expression and populates lines with memory contents.

```
+-------------------------------------------------------------------+
|                        StackViewer.reload_info()                  |
+-------------------------------------------------------------------+
                                   |
                     Is process suspended? (dbg.is_process_suspended())
                                   |
                    +--------------+--------------+
                    | No                          | Yes
                    v                             v
            Return False               Is self.base_expr None?
                                          |             |
                                    +-----+             +-----+
                                    | Yes                     | No
                                    v                         v
                           base_addr = reg(stack)      base_addr = str2ea(base_expr)
                                    |                         |
                                    +-------------------------+
                                                  |
                                    Iterate `n_entries` (config.STACK_ENTRIES)
                                                  |
                                    Fetch qword/dword and format chain
                                                  |
                                    Add lines to view via AddLine()
```

Diagram: Data flow for `reload_info` address resolution and entry generation
Sources: [dereferencing/views/stack.py:123-154]()

Key behaviors in `reload_info()`:
- **Base Address Determination**: If `self.base_expr` is `None`, it defaults to the stack register value `idc.get_reg_value(dbg.registers.stack)` [dereferencing/views/stack.py:128-129](). If a custom expression is set, it parses it using `idaapi.str2ea(self.base_expr)` [dereferencing/views/stack.py:131]().
- **Entry Count**: The number of stack slots displayed is governed by `config.STACK_ENTRIES`, or calculated based on segment bounds if undefined [dereferencing/views/stack.py:144]().
- **Line Formatting**: Each line prints the entry index, offset from the base, and the parsed pointer chain via `self.parse_value(ptr)` [dereferencing/views/stack.py:152]().

Sources: [dereferencing/views/stack.py:123-154]()

---

## 3. Interactive Actions and Memory Patching

`StackViewer` registers several context menu actions and hotkeys during `Create()` via `register_actions()` [dereferencing/views/stack.py:73-85, 90-95]().

| Action Identifier | Method Bound | Menu Label | Shortcut | Icon ID | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `s_jump_disassembly` | `jump_in_disassembly` | Jump in disassembly | `J` | 124 | Jumps to target EA in IDA disassembly |
| `s_jump_new_window` | `jump_in_new_window` | Jump in a new window | `Ctrl-J` | 125 | Opens target EA in a new disassembly view |
| `s_jump_hex` | `jump_in_hex` | Jump in hex | `X` | 89 | Opens target EA in Hex View |
| `s_jump_to` | `jump_to` | Sync with expr | `G` | 124 | Prompts for a base expression / register |
| `s_modify_value` | `modify_value` | Modify value | `E` | 104 | Patches memory at current address |
| `s_dump_memory` | `dump_memory` | Dump memory | `Ctrl-D` | 3 | Dumps memory range to file |
| `s_stack_entries` | `set_stack_entries` | Set stack entries | None | None | Configures max entries shown |

### Memory Modification (`modify_value`)
The `modify_value` function reads the current cursor expression address using `self.get_current_expr_ea()`, fetches the existing width-dependent value (dword or qword), prompts the user for a new expression, and patches the live memory target using `idc.patch_qword` or `idc.patch_dword` [dereferencing/views/stack.py:48-68]().

Sources: [dereferencing/views/stack.py:43-85](), [dereferencing/views/stack.py:48-68]()

---

## 4. Navigation and Window Management

- **Double-Click Handling (`OnDblClick`)**: Double-clicking a word in the stack view resolves the clicked symbol/address via `self.resolve_expr(symbol)` and navigates the IDA disassembly window to that Effective Address (`idaapi.jumpto(ea)`) [dereferencing/views/stack.py:156-163]().
- **Keydown Events (`OnKeydown`)**: Pressing `U` forces an immediate reload via `self.reload_info()` [dereferencing/views/stack.py:103-110]().
- **Window Positioning (`set_window_position`)**: Positions the Stack View widget relative to other IDA panels or docks it relative to the registers view (`REGS_WIDGET_TITLE`) [dereferencing/views/stack.py:165-171]().

Sources: [dereferencing/views/stack.py:103-110](), [dereferencing/views/stack.py:156-171]()

---

Sources: [dereferencing/views/stack.py:1-175]()

---

# Page: Qt Compatibility Layer

# Qt Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dereferencing/qt_compat.py](dereferencing/qt_compat.py)
- [dereferencing/utils.py](dereferencing/utils.py)

</details>



## Purpose and Scope

The Qt Compatibility Layer (`dereferencing/qt_compat.py`) acts as a unified abstraction and import router for GUI toolkits across different versions of IDA Pro. Because IDA Pro transitioned its internal Python environment from PyQt5 (used in legacy versions like IDA 7.x and 8.x) to PySide6 (adopted in modern releases like IDA 9.2+), plugins that build custom user interfaces must handle these framework discrepancies dynamically. 

This page details the implementation of `qt_compat.py`, the version-detection fallback strategy, and the architectural rationale for why native Qt widgets are necessary to build the plugin's interactive custom views (`CustViewer`, `RegistersViewer`, and `StackViewer`).

Sources: `dereferencing/qt_compat.py:1-22`

---

## Import Fallback Mechanism and Version Selection

To support both modern and legacy installations of IDA Pro without maintaining duplicate codebase branches, `qt_compat.py` implements a try-except block that attempts to import the PySide6 binding first, falling back to PyQt5 if an `ImportError` is raised.

```python
try:
    # IDA >= 9.2 uses PySide6.
    from PySide6 import QtGui, QtCore, QtWidgets
    from PySide6.QtCore import Qt
except ImportError:
    # Older versions use PyQt5.
    from PyQt5 import QtGui, QtCore, QtWidgets
    from PyQt5.QtCore import Qt
```
*Cited from: `dereferencing/qt_compat.py:7-14`*

Once imported, the modules (`Qt`, `QtCore`, `QtGui`, `QtWidgets`) are exposed via `__all__` to ensure downstream UI modules can import them consistently regardless of the underlying runtime environment:

```python
__all__ = [
    'Qt',
    'QtCore',
    'QtGui',
    'QtWidgets',
]
```
*Cited from: `dereferencing/qt_compat.py:16-21`*

### Version Selection Flow

```mermaid
graph TD
    Start["PluginInitialization"] --> Load["Importqt_compat.py"]
    Load --> TryPySide{"TryimportPySide6"}
    TryPySide -- "IDA >= 9.2 (Success)" --> UsePySide["BindPySide6Modules"]
    TryPySide -- "ImportError" --> TryPyQt{"TryimportPyQt5"}
    TryPyQt -- "IDA <= 9.1 (Success)" --> UsePyQt["BindPyQt5Modules"]
    TryPyQt -- "ImportError" --> RaiseError["RaiseImportError"]
    UsePySide --> ExportSymbols["Exportvia__all__"]
    UsePyQt --> ExportSymbols
```
*Diagram: Version selection flow routing GUI imports based on the host IDA environment.*
Sources: `dereferencing/qt_compat.py:7-21`

---

## Why Qt Widgets are Needed for the Views

The plugin provides advanced interactive docking views—such as the Registers/Flags view (`RegistersViewer`) and the Stack view (`StackViewer`)—that go beyond standard IDA text choosers. These views require underlying Qt framework primitives for several architectural reasons:

1. **Custom Layouts and Splitters (`MySplitter`):** Splitting the registers panel from the flags panel or arranging view sub-components requires Qt layout managers (`QtWidgets.QVBoxLayout`, `QtWidgets.QHBoxLayout`, and `QtWidgets.QSplitter`).
2. **Custom Colorization and Rendering (`Colorizer` / `CustViewer`):** Inheriting from `simplecustviewer_t` exposes a custom text-based viewing area where color tags, double-click event tracking, and custom background rendering are performed via Qt/IDA integration.
3. **Event Handling and Context Menus:** Pop-up menus, keyboard shortcuts (such as `Alt-Shift-D` or double-clicking an address to jump in disassembly), and clipboard operations rely heavily on Qt signal/slot patterns and event filters.
4. **IDA `PluginForm` Integration:** IDA Pro's SDK uses `PluginForm` to embed Qt widgets seamlessly into the host application's docking workspace.

### Component Relationship to Qt Compatibility

```mermaid
graph TD
    subgraph "Code Entity Space"
        QC["dereferencing/qt_compat.py"]
        CV["dereferencing/views/custom.py:CustViewer"]
        RV["dereferencing/views/registers.py:RegistersViewer"]
        SV["dereferencing/views/stack.py:StackViewer"]
        PF["idaapi.PluginForm"]
    end

    CV -->|"Imports Qt wrappers"| QC
    RV -->|"Imports Qt wrappers"| QC
    SV -->|"Imports Qt wrappers"| QC
    RV -->|"Inherits / Embeds"| PF
    SV -->|"Inherits / Embeds"| PF
```
*Diagram: Relationship between UI view modules and the `qt_compat.py` compatibility layer.*
Sources: `dereferencing/qt_compat.py:1-22`, `dereferencing/views/custom.py:1-50`, `dereferencing/views/registers.py:1-50`

---

## Summary of Exposed Symbols

| Symbol Name | Module Source | Role in UI Views |
| :--- | :--- | :--- |
| `Qt` | `PySide6.QtCore` or `PyQt5.QtCore` | Enumerations for alignments, keyboard modifiers, and window flags. |
| `QtCore` | `PySide6.QtCore` or `PyQt5.QtCore` | Core non-GUI classes, event loops, and object models. |
| `QtGui` | `PySide6.QtGui` or `PyQt5.QtGui` | Font metrics, text formatting, and palette management. |
| `QtWidgets` | `PySide6.QtWidgets` or `PyQt5.QtWidgets` | Window containers, splitters, layout managers, and custom widgets. |

Sources: `dereferencing/qt_compat.py:7-21`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [dereferencing/colorizer.py](dereferencing/colorizer.py)
- [dereferencing/constants.py](dereferencing/constants.py)
- [dereferencing/dbg.py](dereferencing/dbg.py)

</details>



## Purpose and Scope

This page serves as a comprehensive glossary of domain-specific concepts, architectural terms, and codebase symbols used throughout the `deREferencing` plugin for IDA Pro. It connects high-level debugging concepts directly to their underlying Python implementations, configuration parameters, and API classes.

---

## Core Codebase and Domain Terminology

### 1. Dereference Chain
A sequence of memory addresses where each subsequent value is fetched by reading the pointer value located at the preceding address. This process prevents infinite recursion via cycle detection and hard limits.
- **Sources:** `[dereferencing/colorizer.py:67-87]()`, `[dereferencing/colorizer.py:176-196]()`

### 2. `ChainValue`
A class representing a single node or level within a pointer dereference chain, storing its depth level, raw numeric value, and classified memory type.
- **Sources:** `[dereferencing/colorizer.py:112-120]()`

### 3. `T_*` Memory Types
Integer constants classifying memory regions (`T_STACK`, `T_HEAP`, `T_CODE`, `T_DATA`, `T_RODATA`, `T_RWX`, `T_VALUE`) based on segment attributes and permissions, used to determine text colorization.
- **Sources:** `[dereferencing/colorizer.py:20-64]()`

### 4. EA (Effective Address)
An integer value representing a virtual memory address in the target process address space.
- **Sources:** `[dereferencing/colorizer.py:29-64]()`, `[dereferencing/dbg.py:51]()`

### 5. TIB / TEB (Thread Information Block / Environment Block)
Operating system data structures parsed dynamically to locate thread stacks, thread IDs, and thread-local storage error codes.
- **Sources:** `[dereferencing/dbg.py:96-132]()`

### 6. Appcall
An IDA Pro feature (`idaapi.Appcall`) used to execute target functions inside the debugging context (e.g., `NtCurrentTeb()` or `GetLastError()`).
- **Sources:** `[dereferencing/dbg.py:152-158]()`

### 7. Bitness
The architecture word size (32-bit or 64-bit), detected via `get_bitness()` to configure pointer sizes, unpacking formats, and memory format strings.
- **Sources:** `[dereferencing/dbg.py:55-69]()`, `[dereferencing/dbg.py:181-192]()`

### 8. `base_expr`
An expression string or register name used as the anchor reference for evaluating stack view offsets and custom widget displays.
- **Sources:** `[dereferencing/views/stack.py]()`

### 9. GLE (Get Last Error)
The thread-local error code retrieved from the operating system TIB/TEB or via API calls, displayed in the registers view.
- **Sources:** `[dereferencing/dbg.py:125-132]()`

### 10. `ArgLoc`
An internal structure specifying the storage location (register or stack offset) of function arguments during call target analysis.
- **Sources:** `[dereferencing/utils.py]()`

### 11. `CallTypeInfo`
A structure holding parsed function signature, return type, and argument metadata retrieved via IDA type libraries.
- **Sources:** `[dereferencing/utils.py]()`

### 12. `CustViewer`
A base wrapper class built around IDA's `simplecustviewer_t` that manages view updates, expression resolution to EAs, and colorization.
- **Sources:** `[dereferencing/views/custom.py]()`

### 13. `MenuAction`
A descriptor class defining menu paths, hotkeys, and action handlers for dynamic context menu registration under IDA debugger menus.
- **Sources:** `[dereferencing/actions.py]()`, `[dereferencing/constants.py:9]()`

### 14. `DbgHooks`
A subclass of `idaapi.DBG_Hooks` that listens to debugger events (such as process suspension or attachment) to trigger view refreshes.
- **Sources:** `[dereferencing/dbg.py:33-54]()`

### 15. `RegisterSet`
A class and dictionary definition (`x86`, `x64`, `arm`, `aarch64`, `mips`) mapping register names and categories (PC, stack, frame, flags, common, args).
- **Sources:** `[dereferencing/regs.py]()`, `[dereferencing/dbg.py:207-220]()`

### 16. `PLUGIN_ENTRY`
The standard entry point function expected by IDA Pro when loading the plugin, returning an instance of the main plugin descriptor class.
- **Sources:** `[dereferencing.py]()`

### 17. `DEREF_LIMIT`
A configuration constant that restricts the maximum pointer dereference iteration depth to prevent infinite loops on circular memory references.
- **Sources:** `[dereferencing/colorizer.py:67]()`

### 18. `STACK_ENTRIES`
A configuration parameter defining the default number of stack slots displayed in the Stack View window.
- **Sources:** `[dereferencing/views/stack.py]()`

### 19. `StatusHider`
A utility or context manager used to suppress status-bar flicker while custom views update their contents.
- **Sources:** `[dereferencing/views/custom.py]()`

### 20. `simplecustviewer_t`
The underlying low-level custom view widget class provided by the IDA SDK, subclassed by custom viewer implementations.
- **Sources:** `[dereferencing/views/custom.py]()`

### 21. `PluginForm`
The IDA Pro UI framework base class used to construct dockable plugin panels such as the register and flags view.
- **Sources:** `[dereferencing/views/registers.py]()`

Sources: `[dereferencing/colorizer.py:20-120]()`, `[dereferencing/dbg.py:33-192]()`, `[dereferencing/constants.py]()`, `[dereferencing/views/custom.py]()`, `[dereferencing/views/stack.py]()`, `[dereferencing/views/registers.py]()`, `[dereferencing/regs.py]()`

---

## Architectural Bridge Diagrams

### Diagram 1: Pointer Resolution and Colorization Pipeline
Bridges natural language terms (`dereference chain`, `ChainValue`, `T_* memory types`) to exact Python class and function entities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["PointerValue"] --> B["DereferenceChain"]
        B --> C["MemoryClassification"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["get_chain(value, limit)"] --> E["Chain(ptr)"]
        E --> F["ChainValue(level, val, type)"]
        G["get_value_type(ea)"] --> F
        F --> H["Colorizer.colorize_value(v)"]
        H --> I["Colorizer.format_pointer_chain(value)"]
    end

    A --> D
    B --> E
    C --> G

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `[dereferencing/colorizer.py:29-120]`, `[dereferencing/colorizer.py:159-196]()`

### Diagram 2: Debugger Event Integration and Abstraction
Bridges high-level concepts (`DbgHooks`, `TIB/TEB`, `Appcall`, `Bitness`) to the underlying module functions and hooks.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        J["DebuggerEvents"] --> K["ThreadEnvironmentBlock"]
        K --> L["ArchitectureBitness"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        M["DbgHooks(idaapi.DBG_Hooks)"] --> N["dbg.notify()"]
        O["get_thread_tib(tid)"] --> P["get_stack_segment()"]
        O --> Q["NtCurrentTeb() / GetLastError()"]
        R["get_bitness()"] --> S["initialize()"]
    end

    J --> M
    K --> O
    L --> R

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `[dereferencing/dbg.py:33-54]`, `[dereferencing/dbg.py:96-165]`, `[dereferencing/dbg.py:177-222]()`

---

## License Note

The `deREferencing` plugin is open-source software released under the terms of the GNU General Public License version 3 (GPLv3). 

Sources: `[LICENSE:1-138]()`