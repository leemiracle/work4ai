<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lucid · page 2 Plugin Lifecycle and Core · fetched 2026-11-16 -->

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

