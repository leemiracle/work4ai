<!-- source: DeepWiki mcp.deepwiki.com · repo danigargu/deREferencing · page 5 UI Views · fetched 2026-11-16 -->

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

