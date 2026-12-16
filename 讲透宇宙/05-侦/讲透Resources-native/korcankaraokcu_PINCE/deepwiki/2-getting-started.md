<!-- source: DeepWiki mcp.deepwiki.com · repo korcankaraokcu/PINCE · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GUI/Session/session.py](GUI/Session/session.py)
- [GUI/Widgets/Bookmark/Bookmark.py](GUI/Widgets/Bookmark/Bookmark.py)
- [PINCE.sh](PINCE.sh)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This guide provides an introduction to PINCE and walks you through the essential steps to begin using the tool for reverse engineering and memory analysis. It covers basic installation, first execution, and fundamental concepts needed to understand PINCE's architecture and workflow. For detailed installation procedures, see [Installation](#2.1). For comprehensive execution options and environment setup, see [Running PINCE](#2.2).

## What is PINCE

PINCE is a front-end reverse engineering tool for the GNU Project Debugger (GDB), specifically designed for games but applicable to any reverse engineering task. The name stands for "PINCE is not Cheat Engine" and provides a Linux alternative to Windows-based memory editing tools.

**Core System Architecture**

```mermaid
graph TB
    subgraph "User Interface Layer"
        USER["User"]
        MAIN_WINDOW["MainWindow"]
        MEMORY_VIEWER["MemoryViewerWindow"]
        SETTINGS["Settings & Dialogs"]
    end
    
    subgraph "Application Entry Point"
        PINCE_PY["PINCE.py<br/>Main Application Entry"]
    end
    
    subgraph "Core Library (libpince)"
        DEBUGCORE["debugcore.py<br/>GDB Communication"]
        UTILS["utils.py<br/>System Utilities"] 
        TYPEDEFS["typedefs.py<br/>Constants & Types"]
    end
    
    subgraph "Backend Systems"
        GDB["GNU Debugger (GDB)"]
        TARGET_PROCESS["Target Application"]
        LIBSCANMEM["libmemscan<br/>Memory Scanning"]
    end
    
    USER --> MAIN_WINDOW
    USER --> MEMORY_VIEWER
    MAIN_WINDOW --> PINCE_PY
    MEMORY_VIEWER --> PINCE_PY
    SETTINGS --> PINCE_PY
    
    PINCE_PY --> DEBUGCORE
    PINCE_PY --> UTILS
    DEBUGCORE --> TYPEDEFS
    DEBUGCORE --> GDB
    UTILS --> LIBSCANMEM
    
    GDB --> TARGET_PROCESS
    LIBSCANMEM --> TARGET_PROCESS
```

Sources: [README.md:1-6](), [README.md:20-21](), [CONTRIBUTING.md:1-3](), [CONTRIBUTING.md:13-17]()

## Installation Overview

PINCE offers two primary installation methods:

### AppImage (Recommended for Users)
The simplest approach for end users is downloading the pre-built AppImage from the project releases. This self-contained package includes all dependencies and requires minimal system setup. Users only need to mark the file as executable.

### Local Development Environment
For developers and contributors, a local installation using the provided installation script creates a Python virtual environment (`.venv`) with all necessary dependencies listed in `requirements.txt`.

**Installation Decision Flow**

```mermaid
graph TD
    START["Want to use PINCE?"]
    PURPOSE{"Purpose?"}
    USER_ONLY["Just using PINCE"]
    DEVELOPER["Developing/Contributing"]
    
    APPIMAGE["Download AppImage<br/>chmod +x PINCE-x86_64.AppImage<br/>sudo -E ./PINCE-x86_64.AppImage"]
    LOCAL_INSTALL["git clone --recursive<br/>sh PINCE/install.sh"]
    
    VENV[".venv/bin/python3<br/>Virtual Environment"]
    LIBSCANMEM_BUILD["libmemscan compilation"]
    REQS["pip install -r requirements.txt"]
    
    START --> PURPOSE
    PURPOSE --> USER_ONLY
    PURPOSE --> DEVELOPER
    
    USER_ONLY --> APPIMAGE
    DEVELOPER --> LOCAL_INSTALL
    
    LOCAL_INSTALL --> VENV
    LOCAL_INSTALL --> REQS
    LOCAL_INSTALL --> LIBSCANMEM_BUILD
```

Sources: [README.md:49-68](), [PINCE.sh:20-27](), [requirements.txt:1-8](), [install.sh:1-10]()

## First Run Workflow

Once installed, PINCE follows a standard debugging workflow where you attach to a target process and perform memory analysis operations. PINCE uses a session-based system (`.pct` files) to save notes, bookmarks, and address tables.

**Basic Usage Workflow**

```mermaid
graph TD
    LAUNCH["Launch PINCE.sh"]
    ATTACH["Attach to Process"]
    SCAN["Memory Scanning"]
    ANALYZE["Memory Analysis"]
    MODIFY["Memory Modification"]
    DEBUG["Advanced Debugging"]
    SAVE["Save Session (.pct)"]
    
    SESSION_MGR["SessionManager.get_session()"]
    PCT_DATA["pct_address_tree<br/>pct_bookmarks<br/>pct_notes"]
    
    LAUNCH --> ATTACH
    ATTACH --> SCAN
    SCAN --> ANALYZE
    ANALYZE --> MODIFY
    ANALYZE --> DEBUG
    DEBUG --> SAVE
    
    SAVE --> SESSION_MGR
    SESSION_MGR --> PCT_DATA
```

Sources: [README.md:19-47](), [PINCE.sh:29-59](), [GUI/Session/session.py:43-54](), [GUI/Session/session.py:76-82]()

## Key Components and Architecture

Understanding PINCE's modular architecture helps navigate the codebase and utilize its features effectively.

### Core Application Structure

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Main Application | `PINCE.py` | GUI orchestration and primary user interface logic [CONTRIBUTING.md:2]() |
| Core Library | `libpince/` | Backend functionality and GDB communication [CONTRIBUTING.md:12]() |
| GUI Components | `GUI/` | Qt Designer forms and custom widgets [CONTRIBUTING.md:7]() |
| Session System | `GUI/Session/session.py` | Management of `.pct` files and session state [GUI/Session/session.py:43]() |

**Core Module Dependencies**

```mermaid
graph TB
    subgraph "Application Layer"
        PINCE_MAIN["PINCE.py<br/>Main Application"]
        GUI_WIDGETS["GUI Widgets<br/>BookmarkWidget, etc."]
    end
    
    subgraph "libpince Core Modules"
        DEBUGCORE_MODULE["debugcore.py<br/>GDB Interface & Commands"]
        UTILS_MODULE["utils.py<br/>System Utilities"]
        TYPEDEFS_MODULE["typedefs.py<br/>Constants & Types"]
        REGEXES_MODULE["regexes.py<br/>Pattern Matching"]
    end
    
    subgraph "GDB Integration"
        GDB_EXTENSIONS["gdbextensions.py<br/>Custom GDB Commands"]
        GDB_UTILS["gdbutils.py<br/>GDB Helper Functions"] 
    end
    
    subgraph "External Dependencies"
        GDB_PROCESS["GDB Process<br/>pexpect control"]
        LIBMEMSCAN["libmemscan<br/>Memory scanning engine"]
        KEYSTONE["Keystone Engine<br/>Assembly"]
        CAPSTONE["Capstone Engine<br/>Disassembly"]
    end
    
    PINCE_MAIN --> DEBUGCORE_MODULE
    PINCE_MAIN --> UTILS_MODULE
    GUI_WIDGETS --> DEBUGCORE_MODULE
    GUI_WIDGETS --> TYPEDEFS_MODULE
    
    DEBUGCORE_MODULE --> TYPEDEFS_MODULE
    DEBUGCORE_MODULE --> REGEXES_MODULE
    DEBUGCORE_MODULE --> GDB_EXTENSIONS
    
    GDB_EXTENSIONS --> GDB_UTILS
    GDB_EXTENSIONS --> GDB_PROCESS
    
    UTILS_MODULE --> LIBMEMSCAN
    DEBUGCORE_MODULE --> KEYSTONE
    DEBUGCORE_MODULE --> CAPSTONE
```

Sources: [CONTRIBUTING.md:13-22](), [requirements.txt:1-8](), [libpince/debugcore.py:1-20](), [libpince/utils.py:1-15]()

### Primary User Interfaces

PINCE provides two main GUI windows for different aspects of reverse engineering:

| Interface | Class/Module | Primary Functions |
|-----------|--------------|-------------------|
| Main Window | `MainWindow` in `PINCE.py` | Process attachment, memory scanning, address table management |
| Memory Viewer | `MemoryViewerWindow` in `PINCE.py` | Disassembly, register inspection, memory editing, debugging controls |
| Bookmarks | `BookmarkWidget` in `GUI/Widgets/Bookmark/Bookmark.py` | Managing saved memory locations and comments [GUI/Widgets/Bookmark/Bookmark.py:14]() |

Sources: [CONTRIBUTING.md:24-38](), [GUI/Widgets/Bookmark/Bookmark.py:14-34]()

## Essential Concepts

### Memory Scanning Process
PINCE uses `libmemscan` for efficient memory scanning, allowing users to search for specific values or patterns within a target process's memory space [README.md:20]().

### GDB Communication
The `debugcore.py` module handles all communication with GDB through a combination of `pexpect` for process control and custom GDB Python extensions for advanced functionality [CONTRIBUTING.md:13]().

### Session Management
PINCE manages session data through the `Session` class, which tracks changes to the address tree, bookmarks, and notes. It ensures users are prompted to save changes before exiting [GUI/Session/session.py:94-104]().

## Next Steps

After completing basic setup:

1. **Start with simple memory scanning** - Attach to a target process and perform basic value searches.
2. **Explore the Memory Viewer** - Examine disassembly, registers, and memory contents.
3. **Learn GDB integration** - Understand how PINCE leverages GDB's debugging capabilities.
4. **Review advanced features** - Pointer scanning, code injection, and tracing functionality.

For detailed installation procedures, proceed to [Installation](#2.1). For comprehensive execution options, see [Running PINCE](#2.2). To understand the core architecture in depth, refer to [Core Architecture](#3).

Sources: [README.md:19-47](), [GUI/Session/session.py:106-126]()

---

