<!-- source: DeepWiki mcp.deepwiki.com · repo korcankaraokcu/PINCE · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GUI/ManualAddressDialogUtils/PointerChainOffset.py](GUI/ManualAddressDialogUtils/PointerChainOffset.py)
- [GUI/Widgets/PointerScanSearch/PointerScanSearch.py](GUI/Widgets/PointerScanSearch/PointerScanSearch.py)
- [PINCE.py](PINCE.py)
- [README.md](README.md)
- [i18n/ts/it_IT.ts](i18n/ts/it_IT.ts)
- [i18n/ts/zh_CN.ts](i18n/ts/zh_CN.ts)
- [libpince/debugcore.py](libpince/debugcore.py)
- [libpince/regexes.py](libpince/regexes.py)
- [libpince/scancore.py](libpince/scancore.py)
- [libpince/typedefs.py](libpince/typedefs.py)
- [libpince/utils.py](libpince/utils.py)
- [tr/tr.py](tr/tr.py)

</details>



This glossary defines technical terms, domain concepts, and implementation-specific jargon used throughout the PINCE codebase. It serves as a reference for onboarding engineers to understand the relationship between high-level reverse engineering concepts and their underlying code entities.

## Core System Terms

### Inferior
The target process being debugged or analyzed by PINCE. This term is inherited from GDB nomenclature. PINCE tracks the state of the inferior using global variables in the `debugcore` module.
*   **Implementation**: The `currentpid` variable stores the PID of the inferior [libpince/debugcore.py:40-40](). The status (running vs. stopped) is tracked by `inferior_status` [libpince/debugcore.py:37-37]() using values from the `INFERIOR_STATUS` class [libpince/typedefs.py:55-58]().

### libpince
The backend library that powers PINCE. It is designed to be reusable and abstracts GDB communication, memory scanning, and process manipulation.
*   **Components**:
    *   `debugcore.py`: GDB IPC and debugging logic [libpince/debugcore.py:1-22]().
    *   `scancore.py`: Memory scanning orchestration [libpince/scancore.py:1-15]().
    *   `utils.py`: Generic utilities for OS interaction and parsing [libpince/utils.py:1-26]().

### PCT (PINCE Cheat Table)
The XML-based file format used to save and load address tables, including descriptions, pointer chains, and data types.
*   **Implementation**: Managed by the `SessionManager` class [PINCE.py:110-110](). The file extension and type description are defined in `TranslationConstants` [tr/tr.py:113-113]().

### Frozen (Variable Locking)
A state where PINCE constantly overwrites a memory address with a specific value at a high frequency to prevent the target process from changing it.
*   **Implementation**: Handled in the main loop of `PINCE.py`. The column index for the frozen state in the address table is `FROZEN_COL` [PINCE.py:185-185](). Supported freeze types (Default, Allow Increase, Allow Decrease) are defined in `FREEZE_TYPE` [libpince/typedefs.py:158-162]().

---

## Memory & Scanning Terms

### AOB (Array of Bytes)
A sequence of hex bytes used for searching memory patterns. PINCE supports wildcards (indicated by `?`) in AOB scans.
*   **Implementation**: Validated using `bytearray_input` regex [libpince/regexes.py:90-90](). Represented by `VALUE_INDEX.AOB` [libpince/typedefs.py:188-188]().

### Pointer Chain
A multi-level memory reference where a base address points to a location that contains another address, potentially continuing through multiple offsets until the final value is reached.
*   **Implementation**: Handled in the UI by `PointerChainOffset` [GUI/ManualAddressDialogUtils/PointerChainOffset.py:10-10](). The logic for calculating these chains often involves the `pince-read-addresses` custom GDB command [libpince/debugcore.py:172-173]().

### Memory Region
A contiguous block of virtual memory in the inferior's address space with specific permissions (Read, Write, Execute).
*   **Implementation**: Parsed from `/proc/[PID]/maps` using the `maps` regex [libpince/regexes.py:74-84](). The `get_regions` function returns these as a list of strings [libpince/utils.py:104-117]().

---

## Debugging & GDB Terms

### GDB/MI (Machine Interface)
A line-oriented machine interface protocol used by GDB. PINCE uses this for structured communication instead of just parsing raw CLI output.
*   **Implementation**: Uses the `pygdbmi` parser [libpince/utils.py:25-25](). Functions like `send_command` can return MI-formatted output [libpince/debugcore.py:156-158]().

### Chained Breakpoints
A PINCE-specific feature where multiple breakpoints are linked together. Actions taken on one (like deletion or disabling) are automatically applied to all others in the chain.
*   **Implementation**: Tracked via the `chained_breakpoints` list in `debugcore` [libpince/debugcore.py:53-56]().

### Tracking (Watchpoint/Breakpoint)
Advanced debugging modes that log hits without stopping the inferior, used to find "what writes to this address" or "what addresses this instruction accesses."
*   **Implementation**: Defined in `BREAKPOINT_ON_HIT` [libpince/typedefs.py:81-86](). The `last_stop_was_tracking` flag prevents UI flickering during high-frequency hits [libpince/debugcore.py:92-93]().

---

## Technical Mapping Diagrams

### Diagram 1: Natural Language to Code Entity Mapping (Core Flow)
This diagram maps common user actions to the specific classes and files that handle them.

"Core System Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Attach to Game'"]
        B["'Scan for Value'"]
        C["'Add Pointer'"]
        D["'Toggle Freeze'"]
    end

    subgraph "Code Entity Space"
        A --> |"SelectProcess Dialog"| E["GUI.SelectProcess.Ui_MainWindow"]
        E --> |"Calls"| F["libpince.debugcore.send_command"]
        
        B --> |"Triggers"| G["libpince.scancore.memscan"]
        G --> |"Uses"| H["libpince.libmemscan.memscan.ScanLevel"]
        
        C --> |"UI Logic"| I["GUI.ManualAddressDialogUtils.PointerChainOffset"]
        I --> |"Data Type"| J["libpince.typedefs.VALUE_INDEX"]
        
        D --> |"Main Loop"| K["PINCE.py:FROZEN_COL"]
        K --> |"Type"| L["libpince.typedefs.FREEZE_TYPE"]
    end
```
**Sources**: [PINCE.py:109-110](), [PINCE.py:185-185](), [libpince/debugcore.py:156-158](), [libpince/typedefs.py:158-162](), [GUI/ManualAddressDialogUtils/PointerChainOffset.py:10-15]()

### Diagram 2: GDB Communication Architecture
This diagram bridges the conceptual "GDB Command" to the actual IPC implementation in the code.

"GDB IPC Bridge"
```mermaid
graph LR
    subgraph "Conceptual Layer"
        CMD["GDB Command (e.g., 'info registers')"]
        OUT["GDB Output"]
    end

    subgraph "Implementation Layer (libpince)"
        subgraph "debugcore.py"
            SEND["send_command()"]
            LOCK["lock_send_command"]
            PIPE["pexpect.child"]
        end
        
        subgraph "gdb_python_scripts/"
            EXT["gdbextensions.py"]
            UTIL["gdbutils.py"]
        end
    end

    CMD --> SEND
    SEND --> LOCK
    LOCK --> PIPE
    PIPE --> EXT
    EXT --> UTIL
    UTIL --> |"Returns via IPC File"| OUT
```
**Sources**: [libpince/debugcore.py:58-62](), [libpince/debugcore.py:156-160](), [CONTRIBUTING.md:19-21]()

---

## Data Type Definitions

| Term | Code Symbol | Description |
| :--- | :--- | :--- |
| **Endianness** | `typedefs.ENDIANNESS` | Byte order (Little/Big). System default detected in `debugcore` [libpince/debugcore.py:28-28](). |
| **Value Representation** | `typedefs.VALUE_REPR` | How values are displayed (Signed, Unsigned, Hex) [libpince/typedefs.py:164-168](). |
| **Stop Reason** | `typedefs.STOP_REASON` | Why the inferior stopped (Pause vs Debug hit) [libpince/typedefs.py:109-112](). |
| **Scan Index** | `typedefs.SCAN_INDEX` | Mapping of UI combobox selections to scanning types [libpince/typedefs.py:211-222](). |

**Sources**: [libpince/typedefs.py:164-222](), [libpince/debugcore.py:28-28]()