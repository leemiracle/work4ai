<!-- source: DeepWiki mcp.deepwiki.com · repo danigargu/deREferencing · page 6 Glossary · fetched 2026-11-16 -->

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