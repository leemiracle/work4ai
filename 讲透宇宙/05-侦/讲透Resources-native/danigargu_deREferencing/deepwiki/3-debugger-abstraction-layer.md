<!-- source: DeepWiki mcp.deepwiki.com · repo danigargu/deREferencing · page 3 Debugger Abstraction Layer · fetched 2026-11-16 -->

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

