<!-- source: DeepWiki mcp.deepwiki.com · repo korcankaraokcu/PINCE · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PINCE.py](PINCE.py)
- [README.md](README.md)
- [libpince/debugcore.py](libpince/debugcore.py)
- [libpince/typedefs.py](libpince/typedefs.py)

</details>



## Purpose and Scope

This document covers PINCE's internal architecture, focusing on the main application structure, core library design, and GDB integration patterns. It explains how the major system components interact to provide reverse engineering capabilities.

For detailed information on specific components, see the following child pages:
- **[Main Application (PINCE.py)](#3.1)**: Detailed documentation of the main application entry point, GUI orchestration, and primary workflows.
- **[libpince Library](#3.2)**: Comprehensive guide to the core library modules (`debugcore`, `utils`, `scancore`, `typedefs`, `regexes`).
- **[GDB Integration](#3.3)**: Technical details on GDB communication, custom Python extensions, and IPC mechanisms.

## Application Layer Architecture

PINCE follows a layered architecture where the PyQt6 GUI application orchestrates core debugging functionality through the `libpince` library, which in turn manages GDB communication.

### System Overview Diagram

The following diagram bridges the high-level system names with their corresponding code entities.

```mermaid
graph TD
    subgraph "Application Layer (GUI Space)"
        PINCE["PINCE.py<br/>MainForm class<br/>Application orchestration"]
        GUI_WINDOWS["GUI Widgets<br/>MemoryViewerWindow<br/>SelectProcess dialog"]
        STATE_MGMT["GUI/States.py<br/>Global application state"]
    end
    
    subgraph "Core Library Layer (libpince)"
        DEBUGCORE["libpince/debugcore.py<br/>GDB interface & Process control"]
        SCANCORE["libpince/scancore.py<br/>Memory scanning backend"]
        UTILS["libpince/utils.py<br/>System utilities & Binary tools"]
        TYPEDEFS["libpince/typedefs.py<br/>Constants and type definitions"]
    end
    
    subgraph "GDB Integration Layer"
        PEXPECT["pexpect.spawn<br/>GDB process control"]
        GDB_EXT["gdb_python_scripts/gdbextensions.py<br/>Custom GDB commands"]
        IPC_SHM["libpince/typedefs.py: PATHS.IPC<br/>/dev/shm/PINCE_IPC/"]
    end
    
    subgraph "External Engines"
        LIBMEMSCAN["libmemscan.so<br/>High-performance scanning"]
        CAPSTONE["Capstone Engine<br/>Disassembly"]
        KEYSTONE["Keystone Engine<br/>Assembly"]
    end
    
    PINCE --> DEBUGCORE
    PINCE --> SCANCORE
    GUI_WINDOWS --> DEBUGCORE
    
    DEBUGCORE --> PEXPECT
    DEBUGCORE --> IPC_SHM
    GDB_EXT --> IPC_SHM
    
    SCANCORE --> LIBMEMSCAN
    UTILS --> CAPSTONE
    UTILS --> KEYSTONE
    
    DEBUGCORE --> UTILS
    DEBUGCORE --> TYPEDEFS
```

**Sources:** [PINCE.py:100-135](), [libpince/debugcore.py:18-58](), [libpince/typedefs.py:28-33](), [CONTRIBUTING.md:1-22]()

## Main Application Structure

The main application entry point in `PINCE.py` establishes the PyQt6 application context and manages the primary user interface through the `MainForm` class.

### Application Lifecycle

1.  **Initialization**: The script sets up the `QApplication`, configures user paths via `utils.get_user_path()`, and initializes the translation system [PINCE.py:138-166]().
2.  **GDB Spawning**: `debugcore.init_gdb()` is called to spawn the GDB process and load custom extensions [libpince/debugcore.py:447-507]().
3.  **Main Loop**: The `MainForm` handles user events, such as process attachment via `attach_to_pid()` or memory scanning via `memscan` [PINCE.py:300-435]().

For details, see [Main Application (PINCE.py)](#3.1).

**Sources:** [PINCE.py:138-166](), [libpince/debugcore.py:447-507]()

## Core Library Architecture (libpince)

The `libpince` package provides foundational debugging capabilities. It is designed to be a reusable Python library [README.md:46]().

### Core Modules

| Module | Code Entity | Role |
|---|---|---|
| **Debug Core** | `libpince/debugcore.py` | Manages the GDB process, handles command synchronization via `lock_send_command`, and tracks `inferior_status` [libpince/debugcore.py:30-74](). |
| **Scan Core** | `libpince/scancore.py` | Orchestrates memory scans using the `libmemscan` library [libpince/scancore.py:1-50](). |
| **Utilities** | `libpince/utils.py` | Provides helper functions for process enumeration, memory region analysis, and binary manipulation [libpince/utils.py:1-100](). |
| **Type Definitions** | `libpince/typedefs.py` | Defines global constants such as `VALUE_INDEX`, `INFERIOR_STATUS`, and `PATHS` [libpince/typedefs.py:55-210](). |

For details, see [libpince Library](#3.2).

**Sources:** [libpince/debugcore.py:1-100](), [libpince/typedefs.py:1-210](), [CONTRIBUTING.md:12-18]()

## GDB Integration

PINCE acts as a front-end for GDB, using the `pexpect` library to communicate with a GDB subprocess. It utilizes a custom IPC mechanism to exchange data that cannot be easily passed through standard text streams.

### GDB Communication Flow

The following diagram illustrates the relationship between the main application and the GDB backend.

```mermaid
graph LR
    subgraph "PINCE Process"
        DCORE["libpince/debugcore.py<br/>send_command()"]
        IPC_WRITE["libpince/utils.py<br/>send_to_gdb()"]
    end

    subgraph "IPC (Shared Memory)"
        FROM_PINCE["PATHS.FROM_PINCE<br/>/from_PINCE"]
        TO_PINCE["PATHS.TO_PINCE<br/>/to_PINCE"]
    end

    subgraph "GDB Process"
        GDB_EXEC["GDB Interpreter"]
        EXTENSIONS["gdb_python_scripts/gdbextensions.py<br/>Custom GDB Commands"]
    end

    DCORE -- "CLI/MI Commands" --> GDB_EXEC
    DCORE -- "Pickled Data" --> IPC_WRITE
    IPC_WRITE --> FROM_PINCE
    FROM_PINCE -- "Read Parameters" --> EXTENSIONS
    EXTENSIONS -- "Write Results" --> TO_PINCE
    TO_PINCE -- "Return Data" --> DCORE
```

**Sources:** [libpince/debugcore.py:156-236](), [libpince/typedefs.py:28-33](), [libpince/gdb_python_scripts/gdbextensions.py:1-50]()

### Key Integration Components
- **Custom Commands**: PINCE defines commands like `pince-read-memory` or `pince-read-registers` inside `gdbextensions.py` [libpince/gdb_python_scripts/gdbextensions.py:1-100]().
- **State Observation**: A dedicated `state_observe_thread` in `debugcore` monitors GDB for asynchronous events like breakpoints or process exits [libpince/debugcore.py:510-600]().

For details, see [GDB Integration](#3.3).

**Sources:** [libpince/debugcore.py:143-236](), [libpince/gdb_python_scripts/gdbextensions.py:1-100]()

---

