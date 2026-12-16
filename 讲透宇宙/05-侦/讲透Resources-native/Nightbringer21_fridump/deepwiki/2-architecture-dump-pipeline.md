<!-- source: DeepWiki mcp.deepwiki.com · repo Nightbringer21/fridump · page 2 Architecture & Dump Pipeline · fetched 2026-11-16 -->

# Architecture & Dump Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dumper.py](dumper.py)
- [fridump.py](fridump.py)

</details>



The purpose of this page is to outline the end-to-end execution flow of `fridump`, transitioning from command-line argument parsing to establishing a Frida session, injecting the JavaScript agent, enumerating memory regions, and executing the dumping and chunking pipeline. 

As a parent page, this document provides a high-level architectural overview. Detailed technical mechanics are delegated to the child pages:
- [Frida Session & Agent Script](#2.1)
- [Memory Region Enumeration & Permissions](#2.2)
- [Writing Dumps to Disk](#2.3)

---

## End-to-End Pipeline Overview

The execution pipeline orchestrates control flow between Python and the target process via Frida's runtime bindings. Below is the mapping between conceptual pipeline steps and the underlying code entities.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub6["Code Entity Space"]

    CLI["Argument Parsing"] -->|Calls| MENU["MENU() in fridump.py:24-45"]
    Session["Session Attach"] -->|Invokes| Attach["frida.attach / frida.get_usb_device().attach in fridump.py:69-80"]
    AgentInject["Agent Injection"] -->|Loads JS| Script["script = session.create_script in fridump.py:103-117"]
    Enum["Range Enumeration"] -->|Calls RPC| Ranges["agent.enumerate_ranges in fridump.py:120"]
    Dump["Memory Dumping"] -->|Routes via size check| Dumper["dumper.dump_to_file or dumper.splitter in fridump.py:138-144"]

    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style MENU fill:#fff,stroke:#000,stroke-width:1px
    style Session fill:#fff,stroke:#000,stroke-width:1px
    style Attach fill:#fff,stroke:#000,stroke-width:1px
    style AgentInject fill:#fff,stroke:#000,stroke-width:1px
    style Script fill:#fff,stroke:#000,stroke-width:1px
    style Enum fill:#fff,stroke:#000,stroke-width:1px
    style Ranges fill:#fff,stroke:#000,stroke-width:1px
    style Dump fill:#fff,stroke:#000,stroke-width:1px
    style Dumper fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[fridump.py:24-144]()`

---

## 2.1. Frida Session & Agent Script

The tool initiates execution by parsing user options via `MENU()` [fridump.py:24-45]() and establishing a connection to the target process. Depending on the `-U`/`--usb` flag, it attaches locally or over USB [fridump.py:72-75](). Once attached, a Frida script containing JavaScript RPC exports (`enumerateRanges` and `readMemory`) is injected into the process space [fridump.py:103-117]().

For deep technical details on device attachment, JavaScript RPC export handlers, and message callback logging, see [Frida Session & Agent Script](#2.1).

Sources: `[fridump.py:24-45]`, `[fridump.py:69-80]`, `[fridump.py:103-117]()`

---

## 2.2. Memory Region Enumeration & Permissions

After loading the script, `fridump` invokes `agent.enumerate_ranges(PERMS)` [fridump.py:120]() to query memory segments matching specific access permissions. By default, it requests `rw-` permissions [fridump.py:59]`, or `r--` if `--read-only` is provided [fridump.py:61-62]`. Each returned range includes a base address and a size, which determine how the tool iterates through the process memory space [fridump.py:129-132]().

```mermaid
graph TD
    Start["Start Iteration"] --> CheckSize{"size > MAX_SIZE?"}
    CheckSize -->|Yes| Split["dumper.splitter() in dumper.py:21-39"]
    CheckSize -->|No| Dump["dumper.dump_to_file() in dumper.py:6-18"]
    Split --> Progress["Update Progress Bar"]
    Dump --> Progress
    Progress --> Next["Next Range"]

    style Start fill:#fff,stroke:#000,stroke-width:1px
    style CheckSize fill:#fff,stroke:#000,stroke-width:1px
    style Split fill:#fff,stroke:#000,stroke-width:1px
    style Dump fill:#fff,stroke:#000,stroke-width:1px
    style Progress fill:#fff,stroke:#000,stroke-width:1px
    style Next fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[fridump.py:59-62]`, `[fridump.py:120]`, `[fridump.py:129-146]`, `[dumper.py:6-39]()`

For further details on permission filtering, threshold constraints, and exception tracking via `mem_access_viol`, see [Memory Region Enumeration & Permissions](#2.2).

Sources: `[fridump.py:59-62]`, `[fridump.py:120]`, `[fridump.py:129-146]()`

---

## 2.3. Writing Dumps to Disk

As memory regions are evaluated, their sizes are checked against `MAX_SIZE` (defaulting to 20,971,520 bytes) [fridump.py:42-43, 58](). If a region exceeds this limit, `dumper.splitter()` divides the region into smaller chunks [fridump.py:138-141](). Otherwise, `dumper.dump_to_file()` reads the memory buffer via the Frida agent and writes out `_dump.data` files into the specified output directory [dumper.py:6-18]().

For detailed chunking arithmetic, file naming conventions, and access violation handling, see [Writing Dumps to Disk](#2.3).

Sources: `[fridump.py:42-43]`, `[fridump.py:58]`, `[fridump.py:138-144]`, `[dumper.py:6-39]()`

---

