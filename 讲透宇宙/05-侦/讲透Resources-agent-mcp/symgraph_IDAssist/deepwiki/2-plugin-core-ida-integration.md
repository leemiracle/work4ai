<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 2 Plugin Core & IDA Integration · fetched 2026-11-16 -->

# Plugin Core &IDA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idassist_plugin.py](idassist_plugin.py)
- [src/ida_compat.py](src/ida_compat.py)
- [src/views/idassist_form.py](src/views/idassist_form.py)

</details>



## Purpose and Scope
This section covers the core architecture of the IDAssist plugin, its integration lifecycle within IDA Pro 9.x, the dockable UI container form, and the compatibility abstractions (`ida_compat`, `qt_compat`) that ensure thread-safety and cross-platform execution. 

As a parent page, this document provides a high-level overview of the plugin core components. Detailed implementation guides are available in the linked child pages.

---

## 2.1 Plugin Entry Point and Hooks

The plugin entry point is managed by `IDAssistPlugin`, which subclasses `idaapi.plugin_t` [idassist_plugin.py:192-201] to initialize IDAssist as a persistent plugin (`idaapi.PLUGIN_KEEP`). It registers global hotkeys (`Ctrl+Shift+A`, `Ctrl+Shift+E`, `Ctrl+Shift+Q`), context-menu action handlers [idassist_plugin.py:46-125] for functions and selections, `IDAssistIDBHooks` for monitoring IDB updates [idassist_plugin.py:131-155], and `IDAssistPopupHooks` for injecting IDAssist submenus into IDA's disassembly and pseudocode views [idassist_plugin.py:161-174].

For full implementation details, see [Plugin Entry Point and Hooks](#2.1).

### Plugin Lifecycle & Hook Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PluginRegistration["PluginRegistration"]
        ContextMenuActions["ContextMenuActions"]
        IDBHooks["DatabaseHooks"]
    end
    subgraph "CodeEntitySpace"
        IDAssistPlugin["IDAssistPlugin"]
        IDAssistPopupHooks["IDAssistPopupHooks"]
        IDAssistIDBHooks["IDAssistIDBHooks"]
    end
    PluginRegistration === IDAssistPlugin
    ContextMenuActions === IDAssistPopupHooks
    IDBHooks === IDAssistIDBHooks
```

Sources: `[idassist_plugin.py:46-201]()`

---

## 2.2 IDAssistForm Dockable Panel

`IDAssistForm` subclasses `idaapi.PluginForm` [src/views/idassist_form.py:60-61] to create a singleton dockable widget container hosting the primary analysis tabs (Explain, Query, Actions, Semantic Graph, SymGraph, RAG, and Settings). It wires up UI tab views to their respective controllers, tracks cursor movements and active view levels via `IDAssistUIHooks` [src/views/idassist_form.py:16-57], and coordinates binary context initialization across controllers [src/views/idassist_form.py:125-158].

For full implementation details, see [IDAssistForm Dockable Panel](#2.2).

Sources: `[src/views/idassist_form.py:1-180]()`

---

## 2.3 Compatibility Layers (`ida_compat`, `qt_compat`)

The compatibility subsystem bridges IDAssist code with IDA Pro's internal APIs and provides UI shims. `IDALogger` wraps `ida_kernwin.msg()` to mirror logging interfaces [src/ida_compat.py:21-60], while `execute_on_main_thread` wraps `idaapi.execute_sync()` using `MFF_FAST` [src/ida_compat.py:63-79] to guarantee thread-safe database mutations. Additional helpers manage user data directories (`get_user_data_dir`) and binary identification (`get_binary_hash`) [src/ida_compat.py:82-133].

For full implementation details, see [Compatibility Layers (ida_compat, qt_compat)](#2.3).

### Compatibility & Threading Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LoggingFacility["LoggingFacility"]
        MainThreadSync["MainThreadSynchronization"]
        BinaryContextResolver["BinaryContextResolver"]
    end
    subgraph "CodeEntitySpace"
        IDALogger["IDALogger"]
        execute_on_main_thread["execute_on_main_thread"]
        get_binary_hash["get_binary_hash"]
    end
    LoggingFacility === IDALogger
    MainThreadSync === execute_on_main_thread
    BinaryContextResolver === get_binary_hash
```

Sources: `[src/ida_compat.py:1-137]()`

---

