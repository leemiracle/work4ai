<!-- source: DeepWiki mcp.deepwiki.com · repo danigargu/deREferencing · page 2 Plugin Lifecycle and Integration · fetched 2026-11-16 -->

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

