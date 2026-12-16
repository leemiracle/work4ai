# Page: Overview

# Overview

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



This document provides a high-level introduction to PINCE's architecture, core components, and system design. It covers the main application structure, key subsystems, and how they interact to provide a comprehensive reverse engineering platform.

For detailed installation and setup instructions, see [Installation](#2.1). For specific GUI component documentation, see [User Interface](#4). For development and contribution guidelines, see [Development](#5).

## What is PINCE

PINCE (PINCE is not Cheat Engine) is a front-end reverse engineering tool for the GNU Project Debugger (GDB), primarily focused on game analysis but applicable to any reverse engineering task. It provides a comprehensive graphical interface for memory scanning, debugging, code analysis, and process manipulation through GDB integration. [README.md:1-6]()

The system is built around a PyQt6-based GUI that orchestrates communication with GDB through custom Python extensions and inter-process communication mechanisms. PINCE integrates specialized libraries for memory scanning (`libmemscan`), pointer analysis (`PointerSearcher-X`), assembly/disassembly (`Keystone`/`Capstone`), and provides extensive debugging capabilities beyond standard GDB functionality. [README.md:19-46](), [PINCE.py:139-166]()

**Sources:** [PINCE.py:1-20](), [README.md:1-48]()

## System Architecture Overview

The following diagram illustrates PINCE's overall system architecture, mapping high-level components to their corresponding code implementations:

### PINCE Component Hierarchy
```mermaid
graph TB
    subgraph "Application Layer"
        MAIN["PINCE.py<br/>MainForm class<br/>Main GUI Controller"]
        MEMVIEW["MemoryViewWindowForm<br/>Memory Analysis Interface"]
        CONSOLE["ConsoleWidgetForm<br/>GDB Console Interface"]
    end
    
    subgraph "Core Library (libpince)"
        DEBUGCORE["debugcore.py<br/>GDB Communication Hub"]
        UTILS["utils.py<br/>System Utilities"]
        TYPEDEFS["typedefs.py<br/>Constants & Types"]
        REGEXES["regexes.py<br/>Pattern Definitions"]
    end
    
    subgraph "GDB Integration Layer"
        GDBEXT["gdbextensions.py<br/>Custom GDB Commands"]
        GDBUTILS["gdbutils.py<br/>GDB Helper Functions"]
        IPC["IPC Files<br/>/dev/shm/PINCE_IPC/"]
    end
    
    subgraph "External Systems"
        GDB_PROC["GDB Process<br/>pexpect.spawn"]
        TARGET["Target Process<br/>Inferior"]
        SCANMEM["libmemscan<br/>Memory Scanning Engine"]
    end
    
    MAIN --> MEMVIEW
    MAIN --> CONSOLE
    MAIN --> DEBUGCORE
    MEMVIEW --> DEBUGCORE
    CONSOLE --> DEBUGCORE
    
    DEBUGCORE --> UTILS
    DEBUGCORE --> TYPEDEFS
    DEBUGCORE --> REGEXES
    DEBUGCORE --> GDBEXT
    DEBUGCORE --> IPC
    
    GDBEXT --> GDBUTILS
    GDBEXT --> GDB_PROC
    IPC --> GDB_PROC
    
    GDB_PROC --> TARGET
    UTILS --> SCANMEM
```

**Sources:** [CONTRIBUTING.md:1-21](), [libpince/debugcore.py:1-110](), [libpince/typedefs.py:28-33]()

## Core Component Breakdown

### Main Application Layer

The application layer consists of the primary GUI components that users interact with directly. PINCE uses a modular structure where `PINCE.py` acts as the central hub for logic while importing specialized widgets from the `GUI/` directory. [CONTRIBUTING.md:23-36]()

| Component | File/Class | Purpose |
|-----------|------------|---------|
| Main Window | `GUI.MainWindow::Ui_MainWindow` | Process attachment, memory scanning, address table management. [PINCE.py:100]() |
| Memory Viewer | `GUI.MemoryViewerWindow::Ui_MainWindow_MemoryView` | Disassembly, hex view, register inspection, debugging controls. [PINCE.py:105]() |
| Console Widget | `GUI.ConsoleWidget::Ui_Form` | Direct GDB command interface. [PINCE.py:90]() |
| Pointer Scan | `GUI.Widgets.PointerScan.PointerScan::PointerScanWindow` | Interface for finding multi-level pointer chains. [PINCE.py:126]() |

**Sources:** [PINCE.py:85-130](), [CONTRIBUTING.md:1-21]()

### libpince Core Library

The `libpince` package provides the foundational APIs for GDB communication and system interaction. It is designed to be reusable outside the GUI. [README.md:46]()

```mermaid
graph LR
    subgraph "libpince Package"
        DC["debugcore.py<br/>GDB Interface<br/>Primary API"]
        UT["utils.py<br/>System Utils<br/>Process Management"]
        TD["typedefs.py<br/>Constants<br/>Enums & Types"]
        RX["regexes.py<br/>Pattern Matching<br/>GDB Output Parsing"]
        SC["scancore.py<br/>Memory Scanning<br/>Logic"]
    end
    
    subgraph "GDB Python Scripts"
        GDBEXT["gdbextensions.py<br/>Custom Commands"]
        GDBUTIL["gdbutils.py<br/>Helper Functions"]
    end
    
    DC --> UT
    DC --> TD
    DC --> RX
    DC --> GDBEXT
    
    GDBEXT --> GDBUTIL
    GDBEXT --> TD
```

**Sources:** [libpince/debugcore.py:23-24](), [libpince/scancore.py:133-134](), [CONTRIBUTING.md:12-21]()

### GDB Integration System

PINCE communicates with GDB through multiple channels to provide comprehensive debugging capabilities:

- **Command Interface**: Uses `pexpect` to control the GDB process and send commands via the `send_command` function. [libpince/debugcore.py:156-173]()
- **Custom Extensions**: Python scripts (`gdbextensions.py`) loaded into GDB provide specialized functionality such as reading addresses and managing breakpoints. [CONTRIBUTING.md:20-21]()
- **IPC Communication**: Uses `/dev/shm/PINCE_IPC/` for high-speed data exchange between GDB and PINCE. [libpince/typedefs.py:31-33]()
- **Memory Access**: Direct `/proc/[pid]/mem` access is utilized for high-performance memory operations where possible. [libpince/debugcore.py:102-103]()

**Sources:** [libpince/debugcore.py:58-103](), [libpince/typedefs.py:28-33]()

## Data Flow and Interaction Patterns

The following diagram shows how data flows through PINCE during a typical attachment and scanning session:

### Process Attachment & Scan Sequence
```mermaid
sequenceDiagram
    participant User
    participant PINCE as MainForm (PINCE.py)
    participant DC as debugcore.py
    participant GDB as GDB Process
    participant Target as Target Inferior
    
    User->>PINCE: Select Process
    PINCE->>DC: attach_to_pid(pid)
    DC->>GDB: "attach [pid]" (via pexpect)
    GDB->>Target: ptrace attach
    Target-->>GDB: SIGSTOP
    GDB-->>DC: *stopped response
    DC-->>PINCE: Update inferior_status
    
    User->>PINCE: Start Memory Scan
    PINCE->>DC: scancore.memscan.scan()
    DC->>GDB: "pince-scan-memory" (Custom CMD)
    GDB->>Target: Read Memory Regions
    Target-->>GDB: Memory Data
    GDB-->>DC: Results via IPC/File
    DC-->>PINCE: Update Scan Results Table
```

**Sources:** [libpince/debugcore.py:36-40](), [libpince/debugcore.py:156-173](), [libpince/typedefs.py:55-58]()

## Key Technologies and Dependencies

PINCE integrates several specialized libraries and technologies:

### GUI Framework
- **PyQt6**: Primary GUI framework for all user interfaces. [PINCE.py:34-83]()
- **Qt Designer**: UI form creation and management (compiled via `ui_to_py.sh`). [CONTRIBUTING.md:23-36]()

### Debugging Infrastructure  
- **GDB**: GNU Project Debugger as the core debugging engine. [README.md:6]()
- **pexpect**: Python library for controlling the GDB process synchronously. [libpince/debugcore.py:22-58]()
- **Custom GDB Extensions**: Python scripts extending GDB functionality via the GDB Python API. [CONTRIBUTING.md:19-21]()

### Memory Analysis Engines
- **libmemscan**: Efficient memory scanning backend. [README.md:20](), [libpince/scancore.py:133]()
- **PointerSearcher-X**: Efficient pointer scanning. [README.md:21]()
- **Capstone/Keystone**: Used for disassembly and on-the-fly assembly modification. [README.md:31]()

**Sources:** [PINCE.py:21-89](), [README.md:19-46](), [libpince/debugcore.py:1-50]()

## Application Entry Point and Initialization

The main application initialization follows this sequence:

1. **Environment Setup**: `QApplication` instance creation and configuration. [PINCE.py:139-143]()
2. **Settings Initialization**: Loading user configuration from `~/.config/PINCE/`. [PINCE.py:144-147]()
3. **Translation System**: Locale detection and loading of `.qm` translation files. [PINCE.py:148-161]()
4. **State Management**: Reloading global `states` and `themes` to ensure UI consistency. [PINCE.py:164-165]()
5. **Main Window Execution**: Instantiation of the primary GUI controller and entering the event loop.

**Sources:** [PINCE.py:138-166](), [libpince/typedefs.py:36-40]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/Widgets/ManageScanRegions/ManageScanRegions.py](GUI/Widgets/ManageScanRegions/ManageScanRegions.py)
- [ci/package.sh](ci/package.sh)
- [docs/source/conf.py](docs/source/conf.py)
- [install.sh](install.sh)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed installation instructions for PINCE, including system dependencies, Python virtual environment setup, and compilation of external libraries. The installation process is automated through the main installation script and supporting build tools.

For information about running PINCE after installation, see [Running PINCE](#2.2). For build system details and development setup, see [Build System](#5.1).

## Prerequisites

PINCE requires a Linux environment with the following prerequisites:

- **Git with recursive cloning**: PINCE must be cloned with `--recursive` flag to include git submodules. [install.sh:27-33]()
- **Python 3**: Version 3.13 is the current target for environment isolation. [ci/package.sh:136-138]()
- **GDB**: GNU Debugger for process debugging capabilities. [install.sh:118]()
- **Zig Compiler**: Version 0.16.0 (automatically downloaded during install) for compiling memory scanning libraries. [install.sh:61-66]()
- **Qt6 tools**: For translation compilation (`lrelease`). [install.sh:157-161]()

The installation will fail if the repository is downloaded as a ZIP file instead of being properly cloned with git submodules. [install.sh:27-33]()

**Installation Flow Overview**

```mermaid
flowchart TD
    Start["User runs install.sh"] --> CheckRoot["Check not running as root"]
    CheckRoot --> CheckGit["Verify .git directory exists"]
    CheckGit --> DetectOS["Detect OS distribution"]
    DetectOS --> InstallPkgs["Install system packages via package manager"]
    InstallPkgs --> CreateVenv["Create Python virtual environment .venv"]
    CreateVenv --> InstallPython["Install Python dependencies from requirements.txt"]
    InstallPython --> CompileLibmemscan["Compile libmemscan via Zig"]
    CompileLibmemscan --> CompileTranslations["Compile translation files with lrelease"]
    CompileTranslations --> Complete["Installation complete"]
    
    CheckRoot -->|"Exit if root"| Error1["Installation failed"]
    CheckGit -->|"No .git folder"| Error2["Installation failed - not cloned properly"]
    DetectOS -->|"Unsupported OS"| AskUser["Ask user to choose package manager"]
    AskUser -->|"Valid choice"| InstallPkgs
    AskUser -->|"Invalid choice"| Error3["Installation failed - unsupported distro"]
```

Sources: [install.sh:19-33](), [install.sh:45-81](), [install.sh:157-161](), [install.sh:186-195]()

## System Dependencies

The installation script automatically detects the Linux distribution and installs appropriate packages using the system package manager. [install.sh:163-183]()

**Package Manager Detection and Installation**

```mermaid
flowchart LR
    DetectOS["OS Detection via lsb_release or os-release"] --> Debian["Debian/Ubuntu: apt"]
    DetectOS --> Arch["Arch Linux: pacman"]
    DetectOS --> Fedora["Fedora: dnf"]
    DetectOS --> SUSE["openSUSE: zypper"]
    DetectOS --> Unknown["Unknown Distribution"]
    
    Debian --> PkgDebian["PKG_NAMES_DEBIAN"]
    Arch --> PkgArch["PKG_NAMES_ARCH"] 
    Fedora --> PkgFedora["PKG_NAMES_FEDORA"]
    SUSE --> PkgSUSE["PKG_NAMES_SUSE"]
    Unknown --> UserChoice["ask_pkg_mgr function"]
    
    PkgDebian --> Install["sudo apt install packages"]
    PkgArch --> Install2["sudo pacman -S packages"]
    PkgFedora --> Install3["sudo dnf install packages"]
    PkgSUSE --> Install4["sudo zypper install packages"]
    UserChoice --> Install5["User-selected package manager"]
```

The core system dependencies include:

| Component | Purpose | Debian Package | Arch Package | Fedora Package |
|-----------|---------|----------------|--------------|----------------|
| Python Development | Headers for native extensions | `python3-dev` | `python-pip` | `python3-devel` |
| GDB | GNU Debugger backend | `gdb` | `gdb` | `gdb` |
| Qt6 Tools | Translation compilation | `qt6-l10n-tools` | `qt6-tools` | `qt6-linguist` |
| X11 Support | GUI backend extensions | `libxcb-cursor0` | `pkgconf` | `redhat-lsb` |

Sources: [install.sh:118-122](), [install.sh:126-155]()

## Python Virtual Environment Setup

PINCE uses an isolated Python virtual environment to manage dependencies and avoid conflicts with system packages. The virtual environment is created in the `.venv` directory within the PINCE repository root. [install.sh:186-189]()

**Virtual Environment Creation Process**

```mermaid
sequenceDiagram
    participant InstallScript as "install.sh"
    participant Python as "python3 -m venv"
    participant VenvDir as ".venv"
    participant Pip as "pip3"
    participant Requirements as "requirements.txt"
    
    InstallScript->>Python: Create virtual environment
    Python->>VenvDir: Initialize .venv directory
    InstallScript->>VenvDir: Activate virtual environment
    Note over InstallScript: . .venv/bin/activate
    InstallScript->>Pip: Upgrade pip to latest version
    InstallScript->>Requirements: Read Python dependencies
    Requirements->>Pip: Install packages (PyQt6, capstone, etc.)
    Pip->>VenvDir: Install packages in isolated environment
```

The virtual environment setup process:

1. **Environment Creation**: Uses `python3 -m venv .venv` to create isolated environment. [install.sh:187]()
2. **Activation**: Sources the activation script with `. .venv/bin/activate`. [install.sh:189]()
3. **Pip Upgrade**: Updates pip to latest version for compatibility. [install.sh:191]()
4. **Dependency Installation**: Installs packages from `requirements.txt`. [install.sh:192]()

Sources: [install.sh:186-192](), [requirements.txt:1-7]()

## External Library Installation

PINCE depends on `libmemscan`, a high-performance memory scanning library. This library is compiled from source using a git submodule. [install.sh:51-53]()

### libmemscan Installation

The compilation process is handled by the `install_libmemscan` and `compile_libmemscan` functions using the Zig compiler. [install.sh:45-81]()

**libmemscan Build Process**

```mermaid
flowchart TD
    UpdateSubmodule["git submodule update --init --recursive"] --> EnterDir["cd libmemscan"]
    EnterDir --> CheckZig["Check if zig compiler exists locally"]
    CheckZig -->|"Not exists"| DownloadZig["Download Zig v0.16.0"]
    DownloadZig --> Compile["./zig build -Doptimize=ReleaseFast"]
    CheckZig -->|"Exists"| Compile
    Compile --> CopyLibrary["cp libmemscan.so ../libpince/libmemscan/"]
    CopyLibrary --> CopyWrapper["cp memscan.py ../libpince/libmemscan/"]
```

The script ensures that the compiled `.so` binary and its Python wrapper `memscan.py` are placed in the internal `libpince/libmemscan/` directory for application access. [install.sh:76-77]()

Sources: [install.sh:45-49](), [install.sh:51-81]()

## Translation Compilation

PINCE supports internationalization through Qt's translation system. The `compile_translations` function compiles `.ts` translation source files into binary `.qm` files using the `lrelease` command. [install.sh:157-161]()

**Translation Build Process**

```mermaid
flowchart LR
    TSFiles["i18n/ts/*.ts files"] --> LRelease["lrelease command"]
    LRelease --> QMFiles["Compiled .qm files"]
    QMFiles --> CreateDir["mkdir -p i18n/qm"]
    CreateDir --> MoveFiles["mv i18n/ts/*.qm i18n/qm/"]
```

The `lrelease` command path is determined during the OS detection phase. [install.sh:126-152]()

Sources: [install.sh:157-161](), [install.sh:131](), [install.sh:137](), [install.sh:142](), [install.sh:147]()

## AppImage Packaging

For portable distribution, PINCE provides an AppImage packaging script `ci/package.sh`. This script creates a self-contained environment including a bundled Conda Python environment and a custom-compiled GDB. [ci/package.sh:81-86]()

**AppImage Structure and Build**

```mermaid
flowchart TD
    CondaEnv["Conda Environment (Python 3.13)"] --> AppDir["AppDir/usr/conda"]
    GDBComp["GDB 17.1 (Compiled with Conda Python)"] --> AppDirGDB["AppDir/usr/bin/gdb"]
    PINCEFiles["PINCE Source Code"] --> AppDirPINCE["AppDir/opt/PINCE"]
    
    AppDir --> DeployTool["linuxdeploy-x86_64.AppImage"]
    AppDirGDB --> DeployTool
    AppDirPINCE --> DeployTool
    
    DeployTool --> Output["PINCE-x86_64.AppImage"]
```

Key features of the AppImage build:
- **Python Compatibility**: Uses a `wrapper.sh` to ensure GDB links correctly against the bundled Conda Python environment. [ci/package.sh:120-139]()
- **GDB Compilation**: Downloads and compiles GDB 17.1 with specific Python flags. [ci/package.sh:148-156]()
- **Runtime Wrapper**: Includes `AppRun.sh` which handles privilege escalation via `pkexec` or `sudo` while preserving environment variables. [ci/package.sh:174-212]()

Sources: [ci/package.sh:81-86](), [ci/package.sh:120-139](), [ci/package.sh:148-156](), [ci/package.sh:174-212]()

---

# Page: Running PINCE

# Running PINCE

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

</details>



This document covers how to launch and execute PINCE after installation, including command-line options, environment requirements, privilege escalation mechanisms, and the application startup process. For installation instructions, see [Installation](#2.1).

## Execution Methods

PINCE provides two primary methods for execution: using the provided shell script launcher or direct execution via the AppImage.

### Shell Script Launcher

The recommended method for local installations is using the provided shell script launcher:

```bash
sh PINCE.sh
```

The `PINCE.sh` script handles environment setup and privilege escalation automatically. It performs the following operations:

- Checks for virtual environment existence in `.venv/bin` [PINCE.sh:20-23]().
- Activates the Python virtual environment [PINCE.sh:24]().
- Handles privilege escalation via `pkexec` or `sudo` [PINCE.sh:37-53]().
- Passes an optional `.pct` session file if provided as a command-line argument [PINCE.sh:29-32]().

### AppImage Execution

For users who prefer not to install locally, PINCE is distributed as an AppImage.

```bash
chmod +x PINCE-x86_64.AppImage
./PINCE-x86_64.AppImage
```

The AppImage contains all dependencies, including the virtual environment and compiled libraries like `libmemscan` [README.md:50-54]().

Sources: [PINCE.sh:1-60](), [README.md:48-55]()

## Privilege Escalation and Environment

PINCE requires elevated privileges to attach to processes (`ptrace`) and read/write memory via `/proc/[pid]/mem`.

### pkexec vs. sudo

The `PINCE.sh` launcher attempts to use escalation utilities in the following order:

1.  **pkexec**: If available, it rebuilds the current environment variables and passes them to `env` to preserve settings like themes and locale [PINCE.sh:37-49]().
2.  **sudo**: If `pkexec` is missing, it uses `sudo -E --preserve-env=PATH`. This ensures the virtual environment's Python path is maintained even on systems (like Debian/Ubuntu) that normally strip `PATH` for security [PINCE.sh:50-53]().

### Command-Line Arguments: .pct Files

PINCE supports passing a `.pct` (PINCE Cheat Table) session file as the first argument.

```bash
sh PINCE.sh /path/to/my_session.pct
```

The launcher resolves the absolute path of the session file before passing it to the Python entry point [PINCE.sh:29-32](). At runtime, the `Session.load_session()` method handles the parsing and migration of this file [GUI/Session/session.py:106-127]().

Sources: [PINCE.sh:37-58](), [GUI/Session/session.py:106-160]()

## Startup Process Flow

The initialization sequence bridges the gap between the shell environment and the Python GUI.

### Code-to-System Mapping

The following diagram maps high-level startup stages to specific code entities.

**Startup Mapping: Shell to Python**
```mermaid
graph TD
    subgraph "Shell Space (PINCE.sh)"
        A["Launcher Script"] -- "activates" --> B[".venv/bin/activate"]
        B -- "executes" --> C["python3 PINCE.py"]
    end

    subgraph "Python Entity Space"
        C --> D["MainForm Class"]
        D -- "initializes" --> E["debugcore.init_gdb()"]
        D -- "loads" --> F["SessionManager.get_session()"]
        E -- "uses" --> G["gdbinit_venv"]
    end

    subgraph "System Resources"
        G -- "configures" --> H["GDB Backend"]
        F -- "reads" --> I[".pct Session File"]
    end
```
Sources: [PINCE.sh:24-35](), [GUI/Session/session.py:31-43](), [CONTRIBUTING.md:2-3]()

### Initialization Sequence

1.  **Environment Check**: `PINCE.sh` ensures the `.venv` exists [PINCE.sh:20-23]().
2.  **Argument Parsing**: If a file path is provided, it is stored in `PCT_FILE` [PINCE.sh:31]().
3.  **Elevation**: The script executes `python3 PINCE.py $PCT_FILE` with root privileges [PINCE.sh:49-53]().
4.  **GUI Initialization**: `PINCE.py` (the `MainForm` class) sets up the UI and starts the GDB backend [CONTRIBUTING.md:2]().
5.  **Session Loading**: If a path was passed, `Session.load_session(file_path)` is called to populate the address tree, bookmarks, and notes [GUI/Session/session.py:106-160]().

Sources: [PINCE.sh:20-53](), [GUI/Session/session.py:106-160](), [CONTRIBUTING.md:2-3]()

## Session Management (.pct)

PINCE uses `.pct` files to store the state of a reverse engineering session. This data is managed by the `Session` class in `GUI/Session/session.py`.

### Data Flow for Session Loading

```mermaid
graph TD
    A["CLI Argument / File Picker"] --> B["Session.load_session(file_path)"]
    B --> C["utils.load_file()"]
    C --> D{"Version Check"}
    D -- "Legacy" --> E["migrate_version()"]
    D -- "v1" --> F["is_valid_session_data()"]
    E --> F
    F -- "Valid" --> G["Populate pct_address_tree"]
    F -- "Valid" --> H["Populate pct_bookmarks"]
    H --> I["recalculate_bookmarks()"]
    I --> J["states.session_signals.on_load.emit()"]
```

### Recalculating Bookmarks
When a session is loaded, PINCE attempts to update bookmark addresses based on symbols or region info using `recalculate_bookmarks()`. This ensures bookmarks remain valid even if the process memory layout has shifted (ASLR) [GUI/Session/session.py:188-203]().

Sources: [GUI/Session/session.py:22-51](), [GUI/Session/session.py:106-160](), [GUI/Session/session.py:188-203]()

## Troubleshooting

### Privilege Failures
If neither `pkexec` nor `sudo` is found, the script exits with an error message [PINCE.sh:54-58](). PINCE cannot function without root/ptrace capabilities.

### Session Migration
PINCE automatically detects legacy session formats (lists) and migrates them to the Version 1 dictionary format using `legacy_to_v1()` [GUI/Session/session.py:38-40]().

### Common Errors
- **Missing .venv**: Occurs if `install.sh` was not run or failed [PINCE.sh:21]().
- **File Load Error**: Triggered if a `.pct` file is corrupted or lacks required keys like `address_tree` or `bookmarks` [GUI/Session/session.py:29-35]().

Sources: [PINCE.sh:54-58](), [GUI/Session/session.py:29-40]()

---

# Page: Core Architecture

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

# Page: Main Application (PINCE.py)

# Main Application (PINCE.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/MainWindow.py](GUI/MainWindow.py)
- [GUI/MainWindow.ui](GUI/MainWindow.ui)
- [GUI/States/states.py](GUI/States/states.py)
- [GUI/Utils/guitypedefs.py](GUI/Utils/guitypedefs.py)
- [GUI/Widgets/SessionNotes/Form/SessionNotes.py](GUI/Widgets/SessionNotes/Form/SessionNotes.py)
- [GUI/Widgets/SessionNotes/Form/SessionNotes.ui](GUI/Widgets/SessionNotes/Form/SessionNotes.ui)
- [GUI/Widgets/SessionNotes/SessionNotes.py](GUI/Widgets/SessionNotes/SessionNotes.py)
- [PINCE.py](PINCE.py)
- [libpince/debugcore.py](libpince/debugcore.py)

</details>



This document covers the main application entry point and primary user interface components of PINCE. The `PINCE.py` file serves as the central orchestrator for the entire reverse engineering and debugging environment, providing the main window interface, process management, memory scanning capabilities, and integration with the core debugging libraries.

For information about the underlying debugging functionality, see [libpince Library (3.2)](). For details about the memory viewer components, see [Memory Viewer (4.2)](). For GUI development patterns and widget creation, see [GUI Development (5.5)]().

## Application Architecture Overview

The main application follows a multi-window Qt-based architecture with several key components working together to provide a comprehensive debugging environment.

### Code-to-System Mapping
The following diagram bridges the natural language system names to their specific implementation classes and variables within the codebase.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["PINCE.py Main Entry"]
        MAINFORM["MainForm Class<br/>(PINCE.py)"]
        MEMVIEW["MemoryViewWindowForm<br/>(PINCE.py)"]
    end
    
    subgraph "Process Management"
        PROCFORM["ProcessForm<br/>(PINCE.py)"]
        ATTACH["attach_to_pid()<br/>(PINCE.py)"]
        CREATE["create_new_process()<br/>(PINCE.py)"]
    end
    
    subgraph "Memory Operations"
        SCANNER["memscan<br/>(libpince/scancore/memscan.py)"]
        ADDRTABLE["treeWidget_AddressTable<br/>(GUI/MainWindow.py)"]
        FREEZE["freeze_loop()<br/>(PINCE.py)"]
    end
    
    subgraph "State & Core"
        DEBUGCORE["debugcore<br/>(libpince/debugcore.py)"]
        STATES["states<br/>(GUI/States/states.py)"]
        SESSION["SessionManager<br/>(GUI/Session/session.py)"]
    end
    
    APP --> MAINFORM
    MAINFORM --> MEMVIEW
    MAINFORM --> PROCFORM
    MAINFORM --> SCANNER
    MAINFORM --> ADDRTABLE
    MAINFORM --> FREEZE
    MAINFORM --> DEBUGCORE
    MAINFORM --> STATES
    MAINFORM --> SESSION
```

**Sources:** [PINCE.py:138-166](), [GUI/MainWindow.py:51-59](), [GUI/States/states.py:1-41](), [libpince/debugcore.py:1-130]()

## Application Entry Point and Initialization

The application initialization occurs in the `if __name__ == "__main__":` block, setting up the Qt environment, translations, and core components.

```mermaid
sequenceDiagram
    participant Main as "PINCE.py"
    participant QApp as "QApplication"
    participant Settings as "QSettings"
    participant Trans as "QTranslator"
    participant States as "GUI/States/states.py"
    participant MainForm as "MainForm"
    
    Main->>QApp: Create QApplication([])
    Main->>Settings: QSettings.setPath(NativeFormat, UserScope, CONFIG_PATH)
    Main->>Trans: Load locale file from i18n/qm/
    Main->>QApp: installTranslator(translator)
    Main->>States: importlib.reload(states)
    Main->>MainForm: Initialize and show()
```

**Key initialization steps:**
1. **Qt Application Setup**: Creates the `QApplication` instance and sets metadata like organization name ("PINCE") and desktop file name [PINCE.py:139-143]().
2. **Settings Configuration**: Initializes `QSettings` with user-specific configuration paths using `utils.get_user_path` [PINCE.py:144-147]().
3. **Internationalization**: Loads locale-specific translation files from the `i18n/qm/` directory based on the "General/locale" setting [PINCE.py:150-161]().
4. **State Management**: Reloads the `states` and `themes` modules after the `QApplication` instance is ready to ensure variables and hotkeys are correctly initialized with translations [PINCE.py:164-165]().

**Sources:** [PINCE.py:138-166](), [GUI/States/states.py:1-41]()

## MainForm Class Structure

The `MainForm` class (referenced via `Ui_MainWindow` in the UI file) serves as the primary application window.

### Threading and Monitoring
PINCE utilizes specialized `QThread` subclasses to monitor the state of the debugged process (the inferior) without blocking the GUI.

| Class Name | Responsibility | Signal Emitted |
| :--- | :--- | :--- |
| `CheckInferiorStatus` | Monitors `debugcore.status_changed_condition` | `process_stopped`, `process_running` |
| `AwaitProcessExit` | Monitors `debugcore.process_exited_condition` | `process_exited` |
| `AwaitAsyncOutput` | Registers a queue with `debugcore.gdb_async_output` | `async_output_ready` |

**Sources:** [GUI/Utils/guitypedefs.py:64-110](), [GUI/States/states.py:8-9]()

### Process Management Workflow

The application provides process management through the `ProcessForm` dialog and specific attachment logic.

```mermaid
flowchart TD
    START["Process Selection"]
    SELECT["GUI/SelectProcess.py"]
    ATTACH_METHOD{"Attachment Method"}
    
    ATTACH["attach_to_pid()"]
    CREATE["create_new_process()"]
    
    GDB_INIT["debugcore.gdb_initialized = True"]
    SCAN_INIT["scancore.memscan.pid(currentpid)"]
    
    START --> SELECT
    SELECT --> ATTACH_METHOD
    ATTACH_METHOD -->|"Existing PID"| ATTACH
    ATTACH_METHOD -->|"New Executable"| CREATE
    ATTACH --> GDB_INIT
    CREATE --> GDB_INIT
    GDB_INIT --> SCAN_INIT
```

**Key Process Variables:**
- `debugcore.currentpid`: Stores the PID of the currently attached process [libpince/debugcore.py:40]().
- `debugcore.inferior_status`: Tracks whether the process is stopped or running [libpince/debugcore.py:36-37]().
- `states.auto_attach`: Configurable string for automatic attachment logic [GUI/States/states.py:34]().

**Sources:** [libpince/debugcore.py:31-43](), [GUI/States/states.py:34-36]()

## Memory Scanning System

The scanning functionality bridges the UI with the `libmemscan` and `scancore` libraries.

**Scanning capabilities:**
- **Data Types**: PINCE supports `DataType` enums including `int8` through `int64`, `float`, `double`, `string`, and `byte_pattern` [libpince/libmemscan/memscan.py:134]().
- **Scan Lifecycle**:
    - **New Scan**: Triggered by `pushButton_NewFirstScan`.
    - **Next Scan**: Refines results via `pushButton_NextScan`.
    - **Scan Level**: Configurable via `ScanLevel` (e.g., Virtual, Normal, All) [libpince/libmemscan/memscan.py:134]().

**Sources:** [GUI/MainWindow.py:99-104](), [libpince/libmemscan/memscan.py:134]()

## Address Table and Freeze Loop

The Address Table is a `QAddressTree` widget [GUI/MainWindow.py:51]() that manages user-saved addresses, pointers, and their "frozen" states.

### Freeze Types and Implementation
The `FROZEN_COL` (Column 0) manages memory freezing behavior [PINCE.py:185]().
- **Static Freeze**: Value is held at a specific constant.
- **Incremental Freeze (▲)**: Allows the value to increase but prevents decreases.
- **Decremental Freeze (▼)**: Allows the value to decrease but prevents increases.

The `freeze_loop()` function runs periodically based on `states.freeze_interval` [GUI/States/states.py:33](). It iterates through the address table, identifies items marked as frozen, and uses `debugcore` to write the required values back to the inferior's memory.

**Sources:** [PINCE.py:184-190](), [GUI/MainWindow.py:51-59](), [GUI/States/states.py:31-33]()

## Hotkey System

PINCE implements a global hotkey system managed in `GUI/States/states.py` using the `Hotkeys` class.

| Hotkey Name | Default | Purpose |
| :--- | :--- | :--- |
| `pause_hotkey` | F1 | Interrupts the inferior |
| `break_hotkey` | F2 | Sets a breakpoint at the current location |
| `continue_hotkey` | F3 | Resumes inferior execution |
| `cancel_hotkey` | Ctrl+k | Cancels the ongoing GDB command |
| `toggle_attach_hotkey`| Shift+F10| Toggles attachment to the target process |

**Sources:** [GUI/Utils/guitypedefs.py:148-166](), [GUI/States/states.py:26]()

## Session Management

The `SessionNotesWidget` provides a persistent interface for user notes, which are synchronized with the `SessionManager`.

- **Persistence**: Notes are stored in `SessionManager.session.pct_notes` [GUI/Widgets/SessionNotes/SessionNotes.py:21]().
- **Data Change Tracking**: Modifying notes updates `SessionDataChanged.NOTES` flags to prompt the user to save changes [GUI/Widgets/SessionNotes/SessionNotes.py:25]().

**Sources:** [GUI/Widgets/SessionNotes/SessionNotes.py:7-29](), [GUI/Widgets/SessionNotes/Form/SessionNotes.py:12-34]()

---

# Page: libpince Library

# libpince Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GUI/Widgets/ManageScanRegions/ManageScanRegions.py](GUI/Widgets/ManageScanRegions/ManageScanRegions.py)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [libpince/regexes.py](libpince/regexes.py)
- [libpince/typedefs.py](libpince/typedefs.py)
- [libpince/utils.py](libpince/utils.py)

</details>



## Purpose and Scope

The `libpince` library forms the core foundation of PINCE, providing essential debugging functionality, memory manipulation, process introspection, and GDB communication interfaces. This document covers the internal architecture, core modules, and programming interfaces of the `libpince` library itself.

For information about the main PINCE application that uses this library, see [Main Application (PINCE.py)](#3.1). For details about GDB integration mechanisms and custom extensions, see [GDB Integration](#3.3).

## Library Architecture Overview

The `libpince` library is organized as a Python package with several specialized modules, each handling specific aspects of the debugging and memory analysis workflow:

```mermaid
graph TB
    subgraph "libpince Package"
        DC["debugcore.py<br/>GDB Communication & Process Control"]
        UTILS["utils.py<br/>Utilities & System Operations"]
        SC["scancore.py<br/>Memory Scanning Engine Interface"]
        TD["typedefs.py<br/>Constants & Data Structures"]
        RX["regexes.py<br/>Pattern Matching Definitions"]
        
        subgraph "gdb_python_scripts/"
            GDBEXT["gdbextensions.py<br/>Custom GDB Commands"]
            GDBUTILS["gdbutils.py<br/>GDB Helper Functions"]
        end
    end
    
    subgraph "External Dependencies"
        PEXPECT["pexpect<br/>Process Control"]
        CAPSTONE["capstone<br/>Disassembly Engine"]
        KEYSTONE["keystone<br/>Assembly Engine"]
        GDB["GNU Debugger"]
        LIBMEMSCAN["libmemscan<br/>Memory Scanning Engine"]
        PTRSCAN["PointerSearcher-X<br/>Pointer Chain Analysis"]
    end
    
    DC --> TD
    DC --> RX
    DC --> UTILS
    DC --> GDBEXT
    DC --> PEXPECT
    
    SC --> LIBMEMSCAN
    
    UTILS --> CAPSTONE
    UTILS --> KEYSTONE
    UTILS --> TD
    UTILS --> RX
    
    GDBEXT --> GDBUTILS
    GDBEXT --> TD
    
    PEXPECT --> GDB
```

**Sources:** [libpince/debugcore.py:1-32](), [libpince/utils.py:1-32](), [libpince/typedefs.py:1-53](), [libpince/gdb_python_scripts/gdbextensions.py:1-34](), [README.md:20-21]()

## Core Module Breakdown

### debugcore Module

The `debugcore` module serves as the central hub for all GDB communication and process debugging operations. It maintains global state variables and provides the primary API for memory operations, process control, and breakpoint management.

```mermaid
graph TB
    subgraph "debugcore.py Core Functions"
        INIT["init_gdb()<br/>GDB Process Initialization"]
        ATTACH["attach()<br/>Process Attachment"]
        
        subgraph "Memory Operations"
            READ["read_memory()<br/>Memory Reading"]
            WRITE["write_memory()<br/>Memory Writing"]
        end
        
        subgraph "Process Control"
            CONT["continue_inferior()<br/>Resume Execution"]
            INT["interrupt_inferior()<br/>Pause Execution"]
        end
        
        subgraph "Communication Layer"
            SEND["send_command()<br/>GDB Command Interface"]
            OBS["state_observe_thread()<br/>State Monitoring"]
        end
    end
    
    subgraph "Global State Variables"
        PID["currentpid<br/>Active Process ID"]
        STATUS["inferior_status<br/>Process Status"]
        ARCH["inferior_arch<br/>Architecture Type"]
        CHILD["child<br/>pexpect Process Handle"]
    end
    
    INIT --> CHILD
    ATTACH --> PID
    SEND --> CHILD
    OBS --> STATUS
    READ --> PID
    WRITE --> PID
```

**Key Global Variables:**
- `currentpid`: Active process ID being debugged.
- `inferior_status`: Current process state (RUNNING/STOPPED), defined in `INFERIOR_STATUS` [libpince/typedefs.py:55-58]().
- `child`: The `pexpect` process handle for GDB communication.

**Sources:** [libpince/debugcore.py:34-106](), [libpince/debugcore.py:447-507](), [libpince/debugcore.py:545-585](), [libpince/typedefs.py:55-58]()

### utils Module

The `utils` module provides essential utility functions for file system operations, process management, assembly/disassembly, and data conversion operations.

| Function Category | Key Functions | Purpose |
|------------------|---------------|---------|
| Process Management | `get_process_list()`, `search_processes()`, `get_process_name()` | Process discovery and identification via `/proc` and `ps` [libpince/utils.py:61-101]() |
| Memory Regions | `get_regions()`, `get_region_dict()`, `get_region_info()` | Analysis of `/proc/[pid]/maps` [libpince/utils.py:104-185]() |
| Assembly Operations | `cs_32`, `cs_64`, `ks_32`, `ks_64` | Initialized Capstone/Keystone engines [libpince/utils.py:27-33]() |
| Logging | `__init_logging()` | Initializes the "PINCE" logger with file and terminal handlers [libpince/utils.py:39-58]() |

**Sources:** [libpince/utils.py:27-185](), [libpince/utils.py:39-58]()

### typedefs Module

The `typedefs` module defines all constants, enumerations, and data structures used throughout the library.

```mermaid
graph LR
    subgraph "Core Type Categories"
        ARCH["INFERIOR_ARCH<br/>ARCH_32, ARCH_64"]
        STATUS["INFERIOR_STATUS<br/>RUNNING, STOPPED"]
        VALUES["VALUE_INDEX<br/>INT8-INT64, FLOAT32/64<br/>STRING_*, AOB"]
        BP["BREAKPOINT_TYPE<br/>HARDWARE, SOFTWARE"]
        WP["WATCHPOINT_TYPE<br/>WRITE_ONLY, READ_ONLY, BOTH"]
    end
    
    subgraph "Path Constants"
        PATHS["PATHS<br/>GDB, TMP, IPC Paths"]
        UPATHS["USER_PATHS<br/>CONFIG, GDBINIT, PINCEINIT"]
    end
    
    subgraph "UI Helpers"
        IDX2TEXT["index_to_text_dict<br/>Mapping indices to names"]
        SIDX2TEXT["scan_index_to_text_dict<br/>Mapping scan types"]
    end
```

**Sources:** [libpince/typedefs.py:28-156](), [libpince/typedefs.py:170-223](), [libpince/typedefs.py:235-271]()

### regexes Module

The `regexes` module contains compiled regular expression patterns used for parsing GDB output, system files, and assembly.

**Pattern Categories:**
- **GDB Output Parsing**: `gdb_state_observe` [libpince/regexes.py:25](), `breakpoint_number` [libpince/regexes.py:37](), `inferior_pid` [libpince/regexes.py:33]().
- **System Analysis**: `ps` [libpince/regexes.py:66-73]() for process lists and `maps` [libpince/regexes.py:74-84]() for memory regions.
- **Assembly/Disassembly**: `disassemble_output` [libpince/regexes.py:48-55]() and `instruction_follow` [libpince/regexes.py:62]().

**Sources:** [libpince/regexes.py:23-106]()

### scancore Module

The `scancore` module acts as the interface to the memory scanning backend. It utilizes `libmemscan` for efficient memory searching.

**Integration Example:**
The `ManageScanRegionsDialog` interacts with `scancore.memscan` to retrieve and remove memory regions from the current scan session.
- `scancore.memscan.regions()`: Returns an iterator of memory regions [GUI/Widgets/ManageScanRegions/ManageScanRegions.py:13]().
- `scancore.memscan.remove_region_by_id(region_id)`: Removes a specific region from the scan scope [GUI/Widgets/ManageScanRegions/ManageScanRegions.py:46]().

**Sources:** [GUI/Widgets/ManageScanRegions/ManageScanRegions.py:5-46](), [CONTRIBUTING.md:14]()

## Key Programming Interfaces

### Memory Operations API

The library provides functions for reading and writing process memory, abstracting the underlying GDB/MI or system calls.

**Key Concepts:**
- **Value Indices**: `VALUE_INDEX` defines constants for data types like `INT32`, `FLOAT64`, and `STRING_UTF8` [libpince/typedefs.py:170-188]().
- **Helper Methods**: `VALUE_INDEX` includes static methods like `is_integer()`, `is_float()`, and `is_string()` to validate types [libpince/typedefs.py:190-209]().

**Sources:** [libpince/typedefs.py:170-209]()

### GDB Command Interface

The `send_command` function in `debugcore` is the primary pipeline for executing commands. It handles the nuances of the GDB/MI protocol and manages synchronization.

**Sources:** [libpince/regexes.py:41](), [libpince/debugcore.py:1-100]() (Inferred from module purpose)

## External Dependencies Integration

### Assembly Engine Integration

The library integrates Capstone for disassembly and Keystone for assembly operations, with architecture-specific initialization in `utils.py`.

```mermaid
graph TB
    subgraph "Assembly Integration"
        UTILS_MOD["utils.py"]
        
        subgraph "Capstone (Disassembly)"
            CS32["cs_32<br/>CS_ARCH_X86, CS_MODE_32"]
            CS64["cs_64<br/>CS_ARCH_X86, CS_MODE_64"]
        end
        
        subgraph "Keystone (Assembly)"
            KS32["ks_32<br/>KS_ARCH_X86, KS_MODE_32"]
            KS64["ks_64<br/>KS_ARCH_X86, KS_MODE_64"]
        end
    end
    
    UTILS_MOD --> CS32
    UTILS_MOD --> CS64
    UTILS_MOD --> KS32
    UTILS_MOD --> KS64
```

**Sources:** [libpince/utils.py:21-33]()

### IPC and Path Management

PINCE manages several specialized paths for communication and temporary storage, defined in `typedefs.py`:
- `PATHS.IPC`: Located at `/dev/shm/PINCE_IPC/` for high-performance inter-process communication [libpince/typedefs.py:31]().
- `PATHS.FROM_PINCE` / `PATHS.TO_PINCE`: Named pipes or files for bidirectional communication [libpince/typedefs.py:32-33]().

**Sources:** [libpince/typedefs.py:28-33]()

---

# Page: GDB Integration

# GDB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/Settings/settings.py](GUI/Settings/settings.py)
- [GUI/Settings/themes.py](GUI/Settings/themes.py)
- [PINCE.py](PINCE.py)
- [libpince/debugcore.py](libpince/debugcore.py)
- [libpince/gdb_python_scripts/gdbextensions.py](libpince/gdb_python_scripts/gdbextensions.py)
- [libpince/gdb_python_scripts/gdbutils.py](libpince/gdb_python_scripts/gdbutils.py)
- [libpince/gdbinit_venv](libpince/gdbinit_venv)

</details>



This document covers PINCE's integration with the GNU Debugger (GDB), including process management, command communication, custom extensions, and inter-process communication mechanisms. The GDB integration forms the core debugging backend that enables PINCE's memory analysis and process control capabilities.

## Architecture Overview

PINCE's GDB integration consists of several interconnected components that manage process spawning, command execution, custom extensions, and state synchronization:

```mermaid
graph TB
    subgraph "PINCE Application Layer"
        DEBUGCORE["libpince/debugcore.py<br/>Main GDB Interface"]
        UTILS["libpince/utils.py<br/>IPC File Management"]
    end
    
    subgraph "GDB Process Management"
        PEXPECT["pexpect.spawn()<br/>GDB Process Control"]
        CHILD["debugcore.child<br/>Global GDB Handle"]
        INIT["init_gdb()<br/>GDB Initialization"]
    end
    
    subgraph "Command Communication"
        SEND_CMD["send_command()<br/>Main Command Interface"]
        CMD_FILE["gdb_command.txt<br/>Command File"]
        INTERP_EXEC["interpreter-exec mi<br/>GDB/MI Wrapper"]
    end
    
    subgraph "Custom GDB Extensions"
        GDBEXT["gdbextensions.py<br/>Python GDB Commands"]
        CUSTOM_CMDS["pince-* commands<br/>Custom Functionality"]
        GDBUTILS["gdbutils.py<br/>GDB Utilities"]
    end
    
    subgraph "IPC System"
        IPC_PATH["/dev/shm/PINCE_IPC/<pid>/<br/>Shared Memory"]
        FROM_PINCE["recv_file<br/>Input Data"]
        TO_PINCE["send_file<br/>Output Data"]
        PICKLE_COMM["pickle serialization<br/>Data Exchange"]
    end
    
    subgraph "State Management"
        STATE_THREAD["state_observe_thread()<br/>GDB State Monitor"]
        CONDITIONS["Condition Variables<br/>Thread Synchronization"]
        STATUS_VARS["Global Status Variables<br/>inferior_status, stop_reason"]
    end
    
    DEBUGCORE --> SEND_CMD
    SEND_CMD --> CMD_FILE
    CMD_FILE --> PEXPECT
    PEXPECT --> CHILD
    
    INIT --> PEXPECT
    
    SEND_CMD --> INTERP_EXEC
    INTERP_EXEC --> GDBEXT
    
    GDBEXT --> CUSTOM_CMDS
    GDBEXT --> FROM_PINCE
    CUSTOM_CMDS --> TO_PINCE
    
    FROM_PINCE --> PICKLE_COMM
    TO_PINCE --> PICKLE_COMM
    
    UTILS --> IPC_PATH
    IPC_PATH --> FROM_PINCE
    IPC_PATH --> TO_PINCE
    
    STATE_THREAD --> CONDITIONS
    CONDITIONS --> STATUS_VARS
    PEXPECT --> STATE_THREAD
```

Sources: [libpince/debugcore.py:18-130](), [libpince/gdb_python_scripts/gdbextensions.py:19-58](), [libpince/gdb_python_scripts/gdbutils.py:19-52]()

## GDB Initialization and VENV

PINCE ensures that GDB uses the same Python environment as the main application to avoid dependency mismatches.

### gdbinit_venv
The `gdbinit_venv` file is a specialized GDB script that forces GDB's internal Python interpreter to update its `sys.path` to match the external Python environment (usually a virtualenv). It executes a shell command to extract the `sys.path` from the system's `python3` and replaces GDB's path with it. [libpince/gdbinit_venv:1-14]().

### Process Initialization
The `init_gdb()` function in `debugcore.py` handles the spawning of the GDB process. It uses `pexpect` to manage the interaction and sets up the environment:
*   Sets `LC_NUMERIC=C` to ensure consistent float parsing.
*   Uses `--interpreter=mi` to enable the GDB Machine Interface.
*   Sources `gdbextensions.py` to load custom PINCE commands.

Sources: [libpince/debugcore.py:447-507](), [libpince/gdb_python_scripts/gdbutils.py:43-52]()

## Command Communication System

PINCE uses a hybrid approach for communicating with GDB, utilizing both the standard GDB Console (CLI) and the Machine Interface (MI).

### The send_command Pipeline
The `send_command` function is the primary gateway for all GDB interactions. [libpince/debugcore.py:156-236]().

*   **Synchronous Execution**: Uses `lock_send_command` to prevent race conditions. [libpince/debugcore.py:61-61](), [libpince/debugcore.py:149-149]().
*   **MI Wrapping**: Modern parts of the codebase wrap commands in `interpreter-exec mi` to get structured output. [libpince/debugcore.py:115-122]().
*   **File-based Commands**: For complex operations, commands are written to a temporary file and "sourced" in GDB to avoid command-line length limits. [libpince/debugcore.py:157-158]().

### State Observation
A dedicated `state_observe_thread` monitors the GDB output stream via `pexpect`. It updates global status variables like `inferior_status` and `stop_reason` and notifies condition variables when events occur. [libpince/debugcore.py:33-43](), [libpince/debugcore.py:63-75]().

Sources: [libpince/debugcore.py:156-236](), [libpince/debugcore.py:63-75]()

## Custom GDB Extensions (Python)

PINCE implements several custom GDB commands in Python to perform complex reverse engineering tasks that are difficult or slow using standard GDB commands.

### Extension Architecture
Extensions are split between `gdbextensions.py` (command definitions) and `gdbutils.py` (utility functions).

```mermaid
graph TB
    subgraph "gdbextensions.py"
        CLI_OUT["CLIOutput<br/>cli-output"]
        READ_REG["ReadRegisters<br/>pince-read-registers"]
        STACK_TRACE["GetStackTraceInfo<br/>pince-get-stack-trace-info"]
        HANDLE_SIG["HandleSignals<br/>pince-handle-signals"]
        PARSE_EVAL["ParseAndEval<br/>pince-parse-and-eval"]
    end
    
    subgraph "gdbutils.py"
        G_REG["get_general_registers()"]
        F_REG["get_flag_registers()"]
        EXAMINE["examine_expression()"]
        GDB_INIT["gdbinit()"]
    end
    
    READ_REG --> G_REG
    READ_REG --> F_REG
    PARSE_EVAL --> EXAMINE
    CLI_OUT --> IPC_SEND["send_to_pince()"]
    HANDLE_SIG --> IPC_RECV["receive_from_pince()"]
```

### Key Extension Commands
| Command | Class | Description |
| :--- | :--- | :--- |
| `pince-read-registers` | `ReadRegisters` | Reads general, flag, and segment registers. [libpince/gdb_python_scripts/gdbextensions.py:114-124]() |
| `pince-read-float-registers` | `ReadFloatRegisters` | Reads ST and XMM registers. [libpince/gdb_python_scripts/gdbextensions.py:127-133]() |
| `pince-get-stack-trace-info` | `GetStackTraceInfo` | Generates a backtrace with frame addresses and offsets. [libpince/gdb_python_scripts/gdbextensions.py:135-169]() |
| `pince-parse-and-eval` | `ParseAndEval` | Evaluates GDB expressions and returns casted Python values. [libpince/gdb_python_scripts/gdbextensions.py:97-111]() |
| `pince-handle-signals` | `HandleSignals` | Batch configures GDB signal handling from a list. [libpince/gdb_python_scripts/gdbextensions.py:85-94]() |

Sources: [libpince/gdb_python_scripts/gdbextensions.py:61-200](), [libpince/gdb_python_scripts/gdbutils.py:67-130]()

## Inter-Process Communication (IPC)

Because GDB and PINCE run as separate processes (with GDB often running under `sudo`), PINCE uses a file-based IPC mechanism located in `/dev/shm/PINCE_IPC/` for performance and reliability.

### Data Flow Mechanism
1.  **Serialization**: PINCE uses the `pickle` module to serialize Python objects.
2.  **Handshake**: 
    *   PINCE writes data to `recv_file` (relative to GDB). [libpince/gdb_python_scripts/gdbextensions.py:34-34]().
    *   GDB Extension reads via `receive_from_pince()`. [libpince/gdb_python_scripts/gdbextensions.py:50-51]().
    *   GDB Extension writes results to `send_file`. [libpince/gdb_python_scripts/gdbextensions.py:35-35]().
    *   PINCE reads the result file after GDB returns. [libpince/gdb_python_scripts/gdbextensions.py:54-55]().

### Register Management Example
When the UI needs registers, it calls `pince-read-registers`. The `ReadRegisters.invoke` method calls `gdbutils.get_general_registers()`, which uses `gdb.parse_and_eval` to extract values, formats them, and then uses `send_to_pince()` to pickle the resulting dictionary into the IPC file. [libpince/gdb_python_scripts/gdbextensions.py:114-124](), [libpince/gdb_python_scripts/gdbutils.py:67-75]().

Sources: [libpince/gdb_python_scripts/gdbextensions.py:33-58](), [libpince/gdb_python_scripts/gdbutils.py:67-112]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/Labels/FlagRegisterLabel.py](GUI/Labels/FlagRegisterLabel.py)
- [GUI/Labels/RegisterLabel.py](GUI/Labels/RegisterLabel.py)
- [GUI/MainWindow.py](GUI/MainWindow.py)
- [GUI/MainWindow.ui](GUI/MainWindow.ui)
- [GUI/MemoryViewerWindow.py](GUI/MemoryViewerWindow.py)
- [GUI/MemoryViewerWindow.ui](GUI/MemoryViewerWindow.ui)
- [GUI/Utils/guiutils.py](GUI/Utils/guiutils.py)
- [GUI/Widgets/SessionNotes/Form/SessionNotes.py](GUI/Widgets/SessionNotes/Form/SessionNotes.py)

</details>



This document covers PINCE's graphical user interface system, including the main application windows, specialized dialogs, custom widgets, and GUI interaction patterns. The UI is built using PyQt6 and provides a comprehensive interface for memory editing, debugging, and reverse engineering tasks.

For information about the underlying core architecture that drives the UI, see [Core Architecture](#3). For details about user interaction workflows and features, see the individual subsections under [User Interface](#4).

## UI System Architecture

PINCE's user interface is organized around three primary windows, each serving distinct but interconnected purposes in the reverse engineering workflow.

```mermaid
graph TB
    subgraph "Primary Windows"
        MW["MainWindow<br/>(Ui_MainWindow)"]
        MV["MemoryViewerWindow<br/>(Ui_MainWindow_MemoryView)"]
        LE["LibpinceEngineWindow<br/>(LibpinceEngineWindow)"]
    end
    
    subgraph "Main Window Components"
        AT["treeWidget_AddressTable<br/>(QAddressTree)"]
        VST["tableWidget_valuesearchtable<br/>(QTableWidget)"]
        TB["widget_Scanbox<br/>(Scan Controls)"]
        PB["Process Controls<br/>(Attach/Open/Save buttons)"]
    end
    
    subgraph "Memory Viewer Components"
        DA["tableWidget_Disassemble<br/>(QTableWidget)"]
        REG["widget_Registers<br/>(Register display)"]
        HEX["widget_HexView<br/>(Memory hex editor)"]
        STACK["widget_StackView<br/>(Stack inspector)"]
    end
    
    subgraph "Engine Components"
        TAB["tabWidget<br/>(QTabWidget)"]
        SE["ScriptEditor<br/>(QPlainTextEdit)"]
    end
    
    MW --> AT
    MW --> VST
    MW --> TB
    MW --> PB
    MW --> MV
    
    MV --> DA
    MV --> REG
    MV --> HEX
    MV --> STACK
    
    MW --> LE
    LE --> TAB
    TAB --> SE
```

**Sources:** [GUI/MainWindow.py:12-306](), [GUI/MemoryViewerWindow.py:12-200](), [GUI/Widgets/SessionNotes/Form/SessionNotes.py:12-34]()

## Main Window Interface

The main window (`Ui_MainWindow`) serves as the primary entry point and orchestrates process attachment, memory scanning, and address management operations. For details, see [Main Window](#4.1).

```mermaid
graph TB
    subgraph "Main Window Layout Structure"
        GRID["gridLayout<br/>(Central layout)"]
        
        subgraph "Row 0: Toolbar"
            TOOLBAR["horizontalLayout_5"]
            ATTACH["pushButton_AttachProcess"]
            OPEN["pushButton_Open"]
            SAVE["pushButton_Save"]
            WIKI["pushButton_Wiki"]
            ABOUT["pushButton_About"]
            PROC_LABEL["label_SelectedProcess"]
            STATUS["label_InferiorStatus"]
            PROGRESS["progressBar"]
            CONSOLE["pushButton_Console"]
            SETTINGS["pushButton_Settings"]
        end
        
        subgraph "Row 1: Scan Area"
            SCAN_LAYOUT["horizontalLayout_9"]
            SCAN_TABLE["tableWidget_valuesearchtable"]
            SCAN_BOX["widget_Scanbox"]
        end
        
        subgraph "Row 2: Address Controls"
            ADDR_CONTROLS["horizontalLayout_8"]
            MEM_VIEW["pushButton_MemoryView"]
            COPY_BTN["pushButton_CopyToAddressTable"]
            CLEAN_BTN["pushButton_CleanAddressTable"]
            REFRESH_BTN["pushButton_RefreshAdressTable"]
            ADD_MANUAL["pushButton_AddAddressManually"]
        end
        
        subgraph "Row 3: Address Table"
            ADDR_TABLE["treeWidget_AddressTable<br/>(QAddressTree)"]
        end
    end
    
    GRID --> TOOLBAR
    GRID --> SCAN_LAYOUT
    GRID --> ADDR_CONTROLS
    GRID --> ADDR_TABLE
    
    TOOLBAR --> ATTACH
    TOOLBAR --> OPEN
    TOOLBAR --> SAVE
    TOOLBAR --> PROC_LABEL
    TOOLBAR --> PROGRESS
    TOOLBAR --> SETTINGS
    
    SCAN_LAYOUT --> SCAN_TABLE
    SCAN_LAYOUT --> SCAN_BOX
    
    ADDR_CONTROLS --> MEM_VIEW
    ADDR_CONTROLS --> ADD_MANUAL
```

**Sources:** [GUI/MainWindow.py:13-257](), [GUI/MainWindow.ui:16-578]()

### Address Table Management
The address table uses a custom `QAddressTree` widget that extends `QTreeWidget` to provide specialized functionality for managing memory addresses with hierarchical organization. For details, see [Address Management](#4.3).

| Column | Purpose | Widget Property |
|--------|---------|-----------------|
| Freeze | Toggle value freezing | `headerItem().setText(0, "Freeze")` |
| Description | Address description | `headerItem().setText(1, "Description")` |
| Address | Memory address | `headerItem().setText(2, "Address")` |
| Type | Data type | `headerItem().setText(3, "Type")` |
| Value | Current value | `headerItem().setText(4, "Value")` |

**Sources:** [GUI/MainWindow.py:51-59](), [GUI/MainWindow.ui:140-171]()

## Memory Viewer Window

The Memory Viewer (`Ui_MainWindow_MemoryView`) provides a comprehensive interface for examining memory contents, disassembly, registers, and stack data through a sophisticated splitter-based layout. For details, see [Memory Viewer](#4.2).

```mermaid
graph TB
    subgraph "Memory Viewer Layout Hierarchy"
        MAIN_SPLITTER["splitter_MainMiddle<br/>(Vertical)"]
        
        subgraph "Upper Section"
            UPPER_SPLITTER["splitter_Disassemble_Registers<br/>(Horizontal)"]
            
            subgraph "Disassembly Panel"
                DISASM_WIDGET["widget_Disassemble"]
                DISASM_TABLE["tableWidget_Disassemble"]
                DISASM_SCROLL["verticalScrollBar_Disassemble"]
            end
            
            subgraph "Registers Panel"
                REG_WIDGET["widget_Registers"]
                REG_SCROLL["scrollArea_Registers"]
                REG_STACK["stackedWidget<br/>(32/64-bit register sets)"]
                REG_64["registers_64"]
                REG_32["registers_32"]
            end
        end
        
        subgraph "Lower Section"
            LOWER_SPLITTER["splitter_HexView_StackView<br/>(Horizontal)"]
            HEX_WIDGET["widget_HexView"]
            STACK_WIDGET["widget_StackView"]
        end
    end
    
    MAIN_SPLITTER --> UPPER_SPLITTER
    MAIN_SPLITTER --> LOWER_SPLITTER
    
    UPPER_SPLITTER --> DISASM_WIDGET
    UPPER_SPLITTER --> REG_WIDGET
    
    DISASM_WIDGET --> DISASM_TABLE
    DISASM_WIDGET --> DISASM_SCROLL
    
    REG_WIDGET --> REG_SCROLL
    REG_SCROLL --> REG_STACK
    REG_STACK --> REG_64
    REG_STACK --> REG_32
```

**Sources:** [GUI/MemoryViewerWindow.py:22-120](), [GUI/MemoryViewerWindow.ui:34-235]()

### Register Display System
The register display uses a `QStackedWidget` to switch between 32-bit and 64-bit register layouts, with specialized label widgets like `QRegisterLabel` and `QFlagRegisterLabel` for interactive register editing. For details, see [Register Management](#4.8).

**Sources:** [GUI/Labels/RegisterLabel.py:26-83](), [GUI/Labels/FlagRegisterLabel.py:26-63]()

## Specialized Tools and Visualization

PINCE includes several specialized interfaces for advanced analysis:

*   **Memory Visualization**: Detailed hex and ASCII views with synchronized navigation. For details, see [Memory Visualization](#4.4).
*   **Specialized Analysis Tools**: Dialogs for instruction tracing (`TraceInstructionsPromptDialog`), code dissection, and string references. For details, see [Specialized Analysis Tools](#4.5).
*   **Pointer Scanning**: Dedicated interfaces for searching and filtering pointer chains using `.lmptr` maps. For details, see [Pointer Scanning](#4.6).
*   **Settings & Configuration**: Global application configuration, hotkeys, and theme management via `themes.py`. For details, see [Settings & Configuration](#4.7).

## GUI Utility Layer

The codebase provides a set of utilities in `guiutils.py` to maintain consistency across different windows and dialogs.

| Function | Purpose |
|----------|---------|
| `center(window)` | Centers a window on the desktop screen. |
| `fill_value_combobox(combobox)` | Populates a combobox with standard PINCE data types (Int32, Float, etc.). |
| `validator_map` | Provides `QRegularExpressionValidator` instances for hex, int, and float inputs. |

**Sources:** [GUI/Utils/guiutils.py:39-45](), [GUI/Utils/guiutils.py:57-63](), [GUI/Utils/guiutils.py:99-108]()

## Interaction Patterns

PINCE follows a specific pattern for handling user input and inferior state:
1.  **State Checking**: Before performing actions like editing registers, the UI checks `debugcore.inferior_status` to ensure the process is stopped. [GUI/Labels/RegisterLabel.py:44-51]()
2.  **Context Menus**: Most widgets provide right-click menus for common tasks like copying values or showing addresses in HexView. [GUI/Labels/RegisterLabel.py:64-83]()
3.  **Dynamic Updates**: Labels like `QRegisterLabel` change color (e.g., to red) when their value changes compared to the previous state. [GUI/Labels/RegisterLabel.py:30-37]()

---

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/AboutWidget.py](GUI/AboutWidget.py)
- [GUI/AboutWidget.ui](GUI/AboutWidget.ui)
- [GUI/ConsoleWidget.py](GUI/ConsoleWidget.py)
- [GUI/ConsoleWidget.ui](GUI/ConsoleWidget.ui)
- [GUI/FloatRegisterWidget.py](GUI/FloatRegisterWidget.py)
- [GUI/FloatRegisterWidget.ui](GUI/FloatRegisterWidget.ui)
- [GUI/MainWindow.py](GUI/MainWindow.py)
- [GUI/MainWindow.ui](GUI/MainWindow.ui)
- [GUI/SelectProcess.py](GUI/SelectProcess.py)
- [GUI/SelectProcess.ui](GUI/SelectProcess.ui)
- [GUI/StackTraceInfoWidget.py](GUI/StackTraceInfoWidget.py)
- [GUI/States/states.py](GUI/States/states.py)
- [GUI/Utils/guitypedefs.py](GUI/Utils/guitypedefs.py)
- [GUI/Widgets/SessionNotes/Form/SessionNotes.py](GUI/Widgets/SessionNotes/Form/SessionNotes.py)
- [GUI/Widgets/SessionNotes/Form/SessionNotes.ui](GUI/Widgets/SessionNotes/Form/SessionNotes.ui)
- [GUI/Widgets/SessionNotes/SessionNotes.py](GUI/Widgets/SessionNotes/SessionNotes.py)

</details>



The Main Window serves as the primary interface for PINCE, providing process attachment, memory scanning, and address table management functionality. This document covers the structure, components, and workflows of the main application window.

For information about the memory viewer interface, see [Memory Viewer](#4.2). For details on address management dialogs, see [Address Management](#4.3).

## Overview

The Main Window is implemented through the `Ui_MainWindow` class and provides a centralized interface for all core PINCE operations. It integrates memory scanning capabilities, process management, and address table functionality into a single cohesive interface.

## Window Layout Structure

The layout is orchestrated using a `QGridLayout` within the `centralwidget` [GUI/MainWindow.py:17-20](). It organizes components into distinct functional zones: the top toolbar, the scan area (results and controls), and the address table management section.

```mermaid
graph TB
    subgraph MainWindow["MainWindow (QMainWindow)"]
        subgraph TopBar["Top Toolbar (horizontalLayout_5)"]
            AttachBtn["pushButton_AttachProcess"]
            OpenBtn["pushButton_Open"] 
            SaveBtn["pushButton_Save"]
            WikiBtn["pushButton_Wiki"]
            AboutBtn["pushButton_About"]
            ProcLabel["label_SelectedProcess"]
            StatusLabel["label_InferiorStatus"]
            ProgressBar["progressBar"]
            ConsoleBtn["pushButton_Console"]
            SettingsBtn["pushButton_Settings"]
        end
        
        subgraph ScanArea["Scanning Area (horizontalLayout_9)"]
            subgraph ResultsPanel["Results Panel"]
                MatchLabel["label_MatchCount"]
                ValueTable["tableWidget_valuesearchtable"]
            end
            
            subgraph ToolboxPanel["Toolbox Panel (widget_Scanbox)"]
                subgraph ScanControls["Scan Controls"]
                    FirstScanBtn["pushButton_NewFirstScan"]
                    NextScanBtn["pushButton_NextScan"] 
                    UndoBtn["pushButton_UndoScan"]
                end
                
                subgraph ScanInputs["Scan Inputs"]
                    HexCheck["checkBox_Hex"]
                    ScanEdit1["lineEdit_Scan"]
                    ScanEdit2["lineEdit_Scan2"]
                end
                
                subgraph ScanOptions["Scan Options"]
                    TypeCombo["comboBox_ScanType"]
                    ValueCombo["comboBox_ValueType"]
                    ScopeCombo["comboBox_ScanScope"]
                    EndianCombo["comboBox_Endianness"]
                    RegionsBtn["pushButton_ScanRegions"]
                end
            end
        end
        
        subgraph AddressControls["Address Controls (horizontalLayout_8)"]
            MemViewBtn["pushButton_MemoryView"]
            CopyBtn["pushButton_CopyToAddressTable"]
            CleanBtn["pushButton_CleanAddressTable"]
            RefreshBtn["pushButton_RefreshAdressTable"]
            AddManualBtn["pushButton_AddAddressManually"]
        end
        
        subgraph AddressTable["Address Table"]
            AddrTree["treeWidget_AddressTable (QAddressTree)"]
        end
    end
```

**Sources:** [GUI/MainWindow.ui:4-577](), [GUI/MainWindow.py:12-257]()

## Core Components

### Process Selection and Attachment

Attachment is handled via the `SelectProcess` dialog, which presents a `tableWidget_ProcessTable` containing the PID, Username, and Process Name [GUI/SelectProcess.py:30-56](). 

- **Search**: Users can filter the list using `lineEdit_SearchProcess` [GUI/SelectProcess.py:26-28]().
- **Creation**: The `pushButton_CreateProcess` button allows launching a new executable [GUI/SelectProcess.py:74-76]().
- **State Integration**: Process attachment triggers the `attach` signal in `ProcessSignals` [GUI/Utils/guitypedefs.py:24]().

**Sources:** [GUI/SelectProcess.py:12-101](), [GUI/SelectProcess.ui:19-183]()

### Memory Scanning System

The scanning interface is contained within `widget_Scanbox` [GUI/MainWindow.py:92-94](). It coordinates with `libmemscan` and GDB to find values in memory.

```mermaid
graph TB
    subgraph ScanWorkflow["Memory Scan Workflow"]
        subgraph InputStage["Input Configuration"]
            HexMode["checkBox_Hex<br/>Enable hex input mode"]
            ScanValue["lineEdit_Scan<br/>Search value/pattern"]
            ScanValue2["lineEdit_Scan2<br/>Range upper bound"]
            
            ScanType["comboBox_ScanType<br/>Exact/Changed/Unchanged etc"]
            ValueType["comboBox_ValueType<br/>Int/Float/String/Bytes"]
            ScanScope["comboBox_ScanScope<br/>Memory region scope"]
            Endianness["comboBox_Endianness<br/>Little/Big endian"]
        end
        
        subgraph ExecutionStage["Scan Execution"]
            FirstScan["pushButton_NewFirstScan<br/>Initial memory scan"]
            NextScan["pushButton_NextScan<br/>Refine results"]
            UndoScan["pushButton_UndoScan<br/>Revert scan step"]
        end
        
        subgraph ResultsStage["Results Display"]
            MatchCount["label_MatchCount<br/>Show result count"]
            ResultsTable["tableWidget_valuesearchtable<br/>Address|Value|Previous"]
        end
        
        InputStage --> ExecutionStage
        ExecutionStage --> ResultsStage
        ResultsStage --> ExecutionStage
    end
```

The `tableWidget_valuesearchtable` displays results with three columns: Address, Value, and Previous Value [GUI/MainWindow.py:77-84]().

**Sources:** [GUI/MainWindow.ui:295-575](), [GUI/MainWindow.py:67-150]()

### Address Table Management

The address table uses a custom `QAddressTree` widget [GUI/MainWindow.py:51](). It supports extended selection and drag-and-drop [GUI/MainWindow.py:53-55]().

| Column | Index | Purpose |
|--------|-------|---------|
| Freeze | 0 | Checkbox for freezing values (Supports increments/decrements) [GUI/MainWindow.ui:142-150]() |
| Description | 1 | User-defined label [GUI/MainWindow.ui:153-155]() |
| Address | 2 | Hex address or GDB expression [GUI/MainWindow.ui:158-160]() |
| Type | 3 | Data type (Int, Float, etc.) [GUI/MainWindow.ui:163-165]() |
| Value | 4 | Real-time memory value [GUI/MainWindow.ui:168-170]() |

**Sources:** [GUI/MainWindow.ui:118-171](), [GUI/MainWindow.py:51-59]()

### GDB Console Integration

The `pushButton_Console` [GUI/MainWindow.ui:280]() opens a dedicated GDB console widget (`Ui_Form` in `ConsoleWidget.py`).

- **Input**: `lineEdit` for commands [GUI/ConsoleWidget.py:65-67]().
- **Output**: `textBrowser` with a green-on-black terminal theme [GUI/ConsoleWidget.py:26-62]().
- **Modes**: Supports both standard CLI and GDB/MI (Machine Interface) via radio buttons [GUI/ConsoleWidget.py:71-77]().

**Sources:** [GUI/ConsoleWidget.py:12-89](), [GUI/ConsoleWidget.ui:32-164]()

## Runtime State and Updates

PINCE uses several background threads to keep the UI synchronized with the target process:

- **CheckInferiorStatus**: Monitors if the process is `STOPPED` or `RUNNING` using `debugcore.status_changed_condition` [GUI/Utils/guitypedefs.py:98-109]().
- **AwaitProcessExit**: Listens for the process termination signal [GUI/Utils/guitypedefs.py:87-94]().
- **AwaitAsyncOutput**: Captures asynchronous GDB output via a registered queue [GUI/Utils/guitypedefs.py:64-84]().

The global `states.py` file tracks critical UI state variables like `update_table`, `table_update_interval`, and `freeze_interval` [GUI/States/states.py:31-33]().

**Sources:** [GUI/Utils/guitypedefs.py:64-110](), [GUI/States/states.py:4-41]()

## Additional Features

### Session Notes
A specialized widget `Ui_SessionNotes` allows users to store persistent text notes within a `.pct` session file [GUI/Widgets/SessionNotes/Form/SessionNotes.py:12-33]().

### Floating Point Registers
The main window can trigger the display of FPU and XMM registers through `Ui_TabWidget` in `FloatRegisterWidget.py` [GUI/FloatRegisterWidget.py:12-54]().

**Sources:** [GUI/Widgets/SessionNotes/Form/SessionNotes.py:12-33](), [GUI/FloatRegisterWidget.py:12-70]()

---

# Page: Memory Viewer

# Memory Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/AbstractTableModels/AsciiModel.py](GUI/AbstractTableModels/AsciiModel.py)
- [GUI/AbstractTableModels/HexModel.py](GUI/AbstractTableModels/HexModel.py)
- [GUI/ItemDelegates/HexDelegate.py](GUI/ItemDelegates/HexDelegate.py)
- [GUI/Labels/FlagRegisterLabel.py](GUI/Labels/FlagRegisterLabel.py)
- [GUI/Labels/RegisterLabel.py](GUI/Labels/RegisterLabel.py)
- [GUI/MemoryViewerWindow.py](GUI/MemoryViewerWindow.py)
- [GUI/MemoryViewerWindow.ui](GUI/MemoryViewerWindow.ui)
- [GUI/TableViews/AsciiView.py](GUI/TableViews/AsciiView.py)
- [GUI/TableViews/HexView.py](GUI/TableViews/HexView.py)
- [GUI/TreeWidgets/AddressTree.py](GUI/TreeWidgets/AddressTree.py)
- [GUI/Utils/guiutils.py](GUI/Utils/guiutils.py)

</details>



The Memory Viewer is PINCE's primary interface for examining program state during debugging sessions. It provides integrated views of disassembled code, CPU registers, memory contents, and stack information in a single window. This document covers the UI components, layout structure, and data display mechanisms of the memory viewer interface.

For information about the main application window and process attachment, see [Main Window](). For details about memory visualization widgets, see [Memory Visualization]().

## Architecture Overview

The Memory Viewer window is implemented through the `Ui_MainWindow_MemoryView` class [GUI/MemoryViewerWindow.py:12-13]() and uses a hierarchical splitter layout to organize four primary viewing areas: disassembly, registers, hex memory, and stack information.

### UI Entity Mapping

The following diagram bridges the visual layout components to their respective class entities in the codebase.

```mermaid
graph TB
    subgraph "MemoryViewerWindow Structure"
        MainWindow["MainWindow_MemoryView<br/>QMainWindow"]
        CentralWidget["centralwidget<br/>QWidget"]
        MainSplitter["splitter_MainMiddle<br/>QSplitter (Vertical)"]
        
        subgraph "Upper Section"
            TopSplitter["splitter_Disassemble_Registers<br/>QSplitter (Horizontal)"]
            DisasmWidget["widget_Disassemble<br/>QWidget"]
            RegisterWidget["widget_Registers<br/>QWidget"]
        end
        
        subgraph "Lower Section" 
            BottomSplitter["splitter_HexView_StackView<br/>QSplitter (Horizontal)"]
            HexWidget["widget_HexView<br/>QWidget"]
            StackWidget["widget_StackView<br/>QWidget"]
        end
    end
    
    MainWindow --> CentralWidget
    CentralWidget --> MainSplitter
    MainSplitter --> TopSplitter
    MainSplitter --> BottomSplitter
    TopSplitter --> DisasmWidget
    TopSplitter --> RegisterWidget
    BottomSplitter --> HexWidget
    BottomSplitter --> StackWidget
```

Sources: [GUI/MemoryViewerWindow.ui:4-50](), [GUI/MemoryViewerWindow.py:12-32]()

## Disassembly View

The disassembly section displays the program's assembly instructions in a tabular format with address information and instruction details.

### Component Structure

```mermaid
graph TB
    subgraph "Disassembly Components"
        DisasmWidget["widget_Disassemble"]
        DisasmTable["tableWidget_Disassemble<br/>QTableWidget"]
        DisasmScroll["verticalScrollBar_Disassemble<br/>QScrollBar"]
        
        subgraph "Table Columns"
            AddressCol["Address Column<br/>index 0"]
            BytesCol["Bytes Column<br/>index 1"]
            OpcodesCol["Opcodes Column<br/>index 2"]
            CommentCol["Comment Column<br/>index 3"]
        end
    end
    
    DisasmWidget --> DisasmTable
    DisasmWidget --> DisasmScroll
    DisasmTable --> AddressCol
    DisasmTable --> BytesCol
    DisasmTable --> OpcodesCol
    DisasmTable --> CommentCol
```

The `tableWidget_Disassemble` is configured with specific properties:
- Monospace font for consistent alignment [GUI/MemoryViewerWindow.py:40-42]()
- No edit triggers (`NoEditTriggers`) [GUI/MemoryViewerWindow.py:45]()
- Single row selection mode [GUI/MemoryViewerWindow.py:47]()
- Alternating row colors for readability [GUI/MemoryViewerWindow.py:46]()
- Custom vertical scroll bar `verticalScrollBar_Disassemble` [GUI/MemoryViewerWindow.py:69-72]()

Sources: [GUI/MemoryViewerWindow.ui:74-143](), [GUI/MemoryViewerWindow.py:39-72]()

## Register Display System

The register view adapts to different CPU architectures using a `QStackedWidget` [GUI/MemoryViewerWindow.py:109-117]() that switches between 32-bit and 64-bit register layouts.

### Register Architecture Support

| Architecture | Widget | Key Registers |
|--------------|--------|---------------|
| 64-bit | `registers_64` | RAX, RBX, RCX, RDX, RSI, RDI, RBP, RSP, R8-R15, RIP |
| 32-bit | `registers_32` | EAX, EBX, ECX, EDX, ESI, EDI, EBP, ESP, EIP |

### Register Interaction and Logic

The register display uses specialized labels that allow for direct interaction:
- **`QRegisterLabel`**: Used for general-purpose registers. Double-clicking triggers a value change via `debugcore.set_convenience_variable` [GUI/Labels/RegisterLabel.py:43-61](). It also provides a context menu to show the register's address in the hex view or disassembler [GUI/Labels/RegisterLabel.py:64-80]().
- **`QFlagRegisterLabel`**: Used for CPU flags (CF, ZF, SF, etc.). Double-clicking opens a `ComboBoxDialog` to toggle the flag between 0 and 1 [GUI/Labels/FlagRegisterLabel.py:43-61]().

Sources: [GUI/Labels/RegisterLabel.py:26-83](), [GUI/Labels/FlagRegisterLabel.py:26-63](), [GUI/MemoryViewerWindow.py:118-620]()

## Memory Hex View

The hex view provides a multi-pane display of memory contents, synchronized via shared models and custom delegates.

### Hex View Logic Flow

```mermaid
sequenceDiagram
    participant V as QHexView
    participant M as QHexModel
    participant D as QHexDelegate
    participant DB as debugcore
    
    V->>M: data(index, DisplayRole)
    M-->>V: hex_string (e.g. "90")
    V->>D: createEditor()
    D->>D: validate input (regex)
    D-->>V: closeEditor signal
    V->>DB: write_memory(address, value)
    DB-->>M: update_index(index, data)
    M->>M: cell_animation[index] = 6 (Red highlight)
```

The hex view system consists of:
- **`QHexView`**: A `QTableView` subclass that handles user input, cell sizing, and scroll requests [GUI/TableViews/HexView.py:26-42]().
- **`QHexModel`**: Manages the `data_array` and handles background coloring for changed cells (red animation) or breakpoints (green highlight) [GUI/AbstractTableModels/HexModel.py:23-57]().
- **`QAsciiView` / `QAsciiModel`**: Specialized versions that translate raw bytes into readable ASCII characters [GUI/TableViews/AsciiView.py:23-30](), [GUI/AbstractTableModels/AsciiModel.py:22-31]().

Sources: [GUI/TableViews/HexView.py:26-92](), [GUI/AbstractTableModels/HexModel.py:23-100](), [GUI/ItemDelegates/HexDelegate.py:23-45]()

## Stack View System

The stack view area uses a `QStackedWidget` to provide multiple information screens, with the stack trace as the primary view.

### Stack View Screens

| Screen Name | Widget | Purpose |
|-------------|--------|---------|
| Stack Trace | `tableWidget_StackTrace` | Function call stack with addresses and symbols |
| Bookmarks | `tableWidget_Bookmarks` | User-defined address bookmarks |
| Break Points | `tableWidget_BreakPoints` | Active breakpoint locations and types |
| GDB Log | `tableWidget_GDBLogFile` | Debug session command history |

Each screen contains a `QTableWidget` with monospace font [GUI/MemoryViewerWindow.py:721-725]() and specific headers defined in the UI file.

Sources: [GUI/MemoryViewerWindow.ui:711-900](), [GUI/MemoryViewerWindow.py:711-900]()

## UI Layout Management

The Memory Viewer uses nested `QSplitter` widgets to create a flexible, resizable interface:

| Splitter | Orientation | Components |
|----------|-------------|------------|
| `splitter_MainMiddle` | Vertical | Top section (disasm + registers) / Bottom section (hex + stack) |
| `splitter_Disassemble_Registers` | Horizontal | Disassembly view / Register view |
| `splitter_HexView_StackView` | Horizontal | Hex memory view / Stack information view |

All splitters are configured with a 10-pixel handle width [GUI/MemoryViewerWindow.py:26,31]() and opaque resizing [GUI/MemoryViewerWindow.py:25]().

Sources: [GUI/MemoryViewerWindow.ui:34-50](), [GUI/MemoryViewerWindow.py:22-28]()

---

# Page: Address Management

# Address Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/AddAddressManuallyDialog.py](GUI/AddAddressManuallyDialog.py)
- [GUI/AddAddressManuallyDialog.ui](GUI/AddAddressManuallyDialog.ui)
- [GUI/EditTypeDialog.py](GUI/EditTypeDialog.py)
- [GUI/EditTypeDialog.ui](GUI/EditTypeDialog.ui)
- [GUI/ManualAddressDialogUtils/PointerChainOffset.py](GUI/ManualAddressDialogUtils/PointerChainOffset.py)
- [GUI/Widgets/PointerScanSearch/PointerScanSearch.py](GUI/Widgets/PointerScanSearch/PointerScanSearch.py)
- [libpince/scancore.py](libpince/scancore.py)

</details>



This document covers PINCE's address management system, which allows users to manually add, configure, and manage memory addresses with precise data type specifications and pointer chain configurations. The system provides dialogs for creating address entries with detailed type information, endianness settings, and complex pointer dereferencing chains.

For information about memory visualization and editing, see [Memory Visualization](#4.4). For details about the main address table in the primary interface, see [Main Window](#4.1).

## Manual Address Addition Dialog

The primary interface for address management is the `AddAddressManuallyDialog`, which provides comprehensive controls for creating new address entries with detailed configuration options.

### Dialog Components

The dialog is structured into several key sections:

| Component | Purpose | UI Element |
|-----------|---------|------------|
| Address Input | Primary address specification | `lineEdit_Address` with live value display |
| Description | User-friendly address labeling | `lineEdit_Description` |
| Data Type | Value type selection | `comboBox_ValueType` |
| Endianness | Byte order configuration | `comboBox_Endianness` |
| Representation | Display format options | `checkBox_Hex`, `checkBox_Signed` |
| String Length | Array/string size settings | `lineEdit_Length`, `checkBox_ZeroTerminate` |
| Pointer Chain | Multi-level pointer dereferencing | Dynamic offset widgets |

### Address Configuration Flow

The `AddAddressManuallyDialog` UI is defined in `GUI/AddAddressManuallyDialog.py` and its corresponding `.ui` file. It orchestrates the configuration of how a specific memory location should be interpreted and displayed.

```mermaid
graph TD
    subgraph "AddAddressManuallyDialog"
        ADDR_INPUT["lineEdit_Address<br/>Address Input"]
        DESC_INPUT["lineEdit_Description<br/>Description"]
        VALUE_DISPLAY["label_Value<br/>Live Value Display"]
    end
    
    subgraph "Type Configuration"
        VALUE_TYPE["comboBox_ValueType<br/>Data Type Selection"]
        ENDIAN["comboBox_Endianness<br/>Byte Order"]
        HEX_CB["checkBox_Hex<br/>Hex Display"]
        SIGNED_CB["checkBox_Signed<br/>Signed Values"]
    end
    
    subgraph "String Configuration"
        LENGTH_INPUT["lineEdit_Length<br/>Array Length"]
        ZERO_TERM["checkBox_ZeroTerminate<br/>Null Termination"]
    end
    
    subgraph "Pointer Configuration"
        POINTER_CB["checkBox_IsPointer<br/>Enable Pointer Mode"]
        PTR_WIDGET["widget_Pointer<br/>Pointer Chain Interface"]
    end
    
    ADDR_INPUT --> VALUE_DISPLAY
    VALUE_TYPE --> VALUE_DISPLAY
    ENDIAN --> VALUE_DISPLAY
    POINTER_CB --> PTR_WIDGET
    
    VALUE_TYPE -.-> LENGTH_INPUT
    VALUE_TYPE -.-> ZERO_TERM
```

**Sources:** [GUI/AddAddressManuallyDialog.ui:4-431](), [GUI/AddAddressManuallyDialog.py:12-191]()

## Pointer Chain Management

When pointer functionality is enabled via `checkBox_IsPointer` [GUI/AddAddressManuallyDialog.ui:335-339](), the dialog expands to show pointer chain configuration through the `widget_Pointer` component [GUI/AddAddressManuallyDialog.ui:185-271]().

### Pointer Chain Structure

The pointer chain system allows users to define a base address and a series of offsets. Each offset represents a dereference operation in the chain.

```mermaid
graph LR
    subgraph "Base Address Configuration"
        BASE_ADDR["lineEdit_PtrStartAddress<br/>Base Pointer Address"]
        BASE_DEREF["label_BaseAddressDeref<br/>Base Dereference Display"]
    end
    
    subgraph "Offset Management"
        ADD_BTN["pushButton_AddOffset<br/>Add New Offset"]
        REMOVE_BTN["pushButton_RemoveOffset<br/>Remove Last Offset"]
    end
    
    subgraph "Dynamic Offset Chain"
        OFFSET1["PointerChainOffset<br/>First Offset Widget"]
        OFFSET2["PointerChainOffset<br/>Second Offset Widget"]
        OFFSETN["PointerChainOffset<br/>Additional Offsets"]
    end
    
    BASE_ADDR --> BASE_DEREF
    ADD_BTN --> OFFSET1
    ADD_BTN --> OFFSET2
    ADD_BTN --> OFFSETN
    REMOVE_BTN -.-> OFFSETN
    
    OFFSET1 --> OFFSET2
    OFFSET2 --> OFFSETN
```

### PointerChainOffset Widget

Each offset in the pointer chain is managed by a `PointerChainOffset` instance [GUI/ManualAddressDialogUtils/PointerChainOffset.py:10-16](). This widget provides specialized controls for manipulating pointer offsets:

- **Hexadecimal Input**: Uses `guiutils.validator_map["int_hex"]` to ensure valid hexadecimal entry [GUI/ManualAddressDialogUtils/PointerChainOffset.py:26]().
- **Stepping Controls**: Left (`<`) and right (`>`) buttons allow stepping the offset by the size of the selected data type [GUI/ManualAddressDialogUtils/PointerChainOffset.py:22-41]().
- **Dynamic Sizing**: The `on_offset_arrow_clicked` method calculates the step increment by calling `get_type_size()` on the parent dialog [GUI/ManualAddressDialogUtils/PointerChainOffset.py:43-52]().
- **Live Dereference**: A `derefLabel` provides immediate feedback on the value pointed to by the current offset level [GUI/ManualAddressDialogUtils/PointerChainOffset.py:35-37]().

**Sources:** [GUI/ManualAddressDialogUtils/PointerChainOffset.py:9-61](), [GUI/AddAddressManuallyDialog.ui:184-271]()

## Type Configuration System

PINCE supports a variety of data types, ranging from standard integers and floats to strings and byte arrays. This configuration is handled by `AddAddressManuallyDialog` for new entries and `EditTypeDialog` for existing ones.

### Data Type Mapping

The relationship between the UI indices and the underlying `libmemscan` data types is defined in `libpince/scancore.py`.

| PINCE Scan Index | libmemscan DataType |
|------------------|---------------------|
| `INT8` | `DataType.INTEGER8` |
| `INT16` | `DataType.INTEGER16` |
| `INT32` | `DataType.INTEGER32` |
| `INT64` | `DataType.INTEGER64` |
| `FLOAT32` | `DataType.FLOAT32` |
| `FLOAT64` | `DataType.FLOAT64` |
| `STRING` | `DataType.STRING` |
| `AOB` | `DataType.BYTEARRAY` |

**Sources:** [libpince/scancore.py:26-40]()

### Type Dialog Integration

The `EditTypeDialog` provides a compact interface for modifying the interpretation of an address already present in the address table.

```mermaid
graph TB
    subgraph "EditTypeDialog Components"
        EDIT_TYPE["comboBox_ValueType<br/>Type Selector"]
        EDIT_ENDIAN["comboBox_Endianness<br/>Endianness"]
        EDIT_HEX["checkBox_Hex<br/>Hex Display"]
        EDIT_SIGNED["checkBox_Signed<br/>Signed Mode"]
        EDIT_LENGTH["widget_Length<br/>Length Configuration"]
    end
    
    subgraph "Length Widget Details"
        LENGTH_LABEL["label_Length<br/>Length Label"]
        LENGTH_INPUT["lineEdit_Length<br/>Length Value"]
        ZERO_CHECK["checkBox_ZeroTerminate<br/>Zero Termination"]
    end
    
    EDIT_LENGTH --> LENGTH_LABEL
    EDIT_LENGTH --> LENGTH_INPUT
    EDIT_LENGTH --> ZERO_CHECK
    
    subgraph "Dialog Actions"
        BUTTON_BOX["buttonBox<br/>OK/Cancel Buttons"]
    end
    
    EDIT_TYPE --> BUTTON_BOX
    EDIT_ENDIAN --> BUTTON_BOX
```

**Sources:** [GUI/EditTypeDialog.ui:4-195](), [GUI/EditTypeDialog.py:12-91]()

## Integration with Pointer Scanning

Manual address management is often the endpoint of a pointer scanning workflow. The `PointerScanSearchDialog` allows users to find the very pointer chains that are manually managed in the address table.

- **Scan Configuration**: Users specify the target address, maximum depth, and offsets in `PointerScanSearchDialog` [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:63-71]().
- **Execution**: The scan is performed in a background thread using `guitypedefs.InterruptableWorker` calling `memscan.pointer_scan` [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:74-78]().
- **Result Handling**: Once found, these chains can be added to the address table, where they are then managed by the logic described in the sections above.

**Sources:** [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:12-92]()

---

# Page: Memory Visualization

# Memory Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/AbstractTableModels/AsciiModel.py](GUI/AbstractTableModels/AsciiModel.py)
- [GUI/AbstractTableModels/HexModel.py](GUI/AbstractTableModels/HexModel.py)
- [GUI/HexEditDialog.py](GUI/HexEditDialog.py)
- [GUI/ItemDelegates/HexDelegate.py](GUI/ItemDelegates/HexDelegate.py)
- [GUI/TableViews/AsciiView.py](GUI/TableViews/AsciiView.py)
- [GUI/TableViews/HexView.py](GUI/TableViews/HexView.py)
- [GUI/TreeWidgets/AddressTree.py](GUI/TreeWidgets/AddressTree.py)
- [GUI/Validators/HexValidator.py](GUI/Validators/HexValidator.py)

</details>



This document covers PINCE's memory visualization components, which provide hex and ASCII views of process memory with inline editing capabilities. These components allow users to view, navigate, and modify memory contents in real-time using a tabular interface.

For general memory viewer functionality including disassembly and registers, see [Memory Viewer](#4.2). For address management and manipulation, see [Address Management](#4.3).

## Purpose and Architecture

The memory visualization system implements a Model-View-Delegate pattern using PyQt6 table components to display process memory in both hexadecimal and ASCII formats. The system provides real-time memory updates, breakpoint highlighting, and direct memory editing capabilities.

```mermaid
graph TB
    subgraph "Memory Visualization Components"
        HV["QHexView [GUI/TableViews/HexView.py]"]
        AV["QAsciiView [GUI/TableViews/AsciiView.py]"]
        HM["QHexModel [GUI/AbstractTableModels/HexModel.py]"]
        AM["QAsciiModel [GUI/AbstractTableModels/AsciiModel.py]"]
        HD["QHexDelegate [GUI/ItemDelegates/HexDelegate.py]"]
    end
    
    subgraph "Core Integration"
        DC["debugcore [libpince/debugcore.py]"]
        UTILS["utils [libpince/utils.py]"]
        TD["typedefs [libpince/typedefs.py]"]
    end
    
    subgraph "Memory Sources"
        PROC["/proc/pid/mem"]
        GDB["GDB Command: hex_dump"]
    end
    
    HV -- "setModel()" --> HM
    AV -- "setModel()" --> AM
    HV -- "setItemDelegate()" --> HD
    AV -- "setItemDelegate()" --> HD
    
    AM -- "inherits" --> HM
    
    HM -- "calls" --> DC
    HM -- "calls" --> UTILS
    HD -- "uses" --> TD
    
    DC -- "reads" --> PROC
    DC -- "executes" --> GDB
```

**Memory Visualization Architecture**

Sources: [GUI/TableViews/HexView.py:21-42](), [GUI/AbstractTableModels/HexModel.py:20-35](), [GUI/TableViews/AsciiView.py:18-29](), [GUI/AbstractTableModels/AsciiModel.py:18-22](), [GUI/ItemDelegates/HexDelegate.py:18-24]()

## Core Components

### QHexView Class

The `QHexView` class extends `QTableView` to provide a specialized hex memory display with the following characteristics:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Cell Editing | Double-click or `Qt.Key.Key_Return` [GUI/TableViews/HexView.py:35-60]() | Direct memory modification |
| Scroll Handling | `ScrollBarAlwaysOff` [GUI/TableViews/HexView.py:36-37]() | Parent window handles navigation via `scroll_requested` signal [GUI/TableViews/HexView.py:27-64]() |
| Selection | `SelectionFlag.ClearAndSelect` on Ctrl [GUI/TableViews/HexView.py:69-71]() | Disable multi-selection when Ctrl key is pressed |
| Sizing | `adjust_cell_size()` [GUI/TableViews/HexView.py:44-53]() | Dynamically sizes cells based on font metrics and character count |

Key methods:
- `resize_to_contents()`: Calculates the total width based on column count and column width [GUI/TableViews/HexView.py:75-78]().
- `on_editor_close()`: Retrieves data from the delegate's editor and calls `debugcore.write_memory()` to update the process [GUI/TableViews/HexView.py:80-91]().

Sources: [GUI/TableViews/HexView.py:26-92]()

### QHexModel Class

The `QHexModel` manages memory data presentation with advanced features:

**Data Management:**
- `data_array`: Stores hex byte strings, initialized to "??" [GUI/AbstractTableModels/HexModel.py:31]().
- `current_address`: The base memory address for the current view [GUI/AbstractTableModels/HexModel.py:29]().
- `breakpoint_list`: A set of addresses currently marked with breakpoints for highlighting [GUI/AbstractTableModels/HexModel.py:26]().

**Visual Features:**
- **Breakpoint Highlighting**: Cells matching addresses in `breakpoint_list` are painted with `breakpoint_color` (Green, Alpha 96) [GUI/AbstractTableModels/HexModel.py:34-52]().
- **Change Animation**: Modified cells trigger a fade-out effect using a `cell_animation` counter. Changed cells start at 6 and decrement in `update_loop` [GUI/AbstractTableModels/HexModel.py:84-90]().
- **Dynamic Coloring**: The `BackgroundRole` alpha is calculated as `20 * self.cell_animation[index]` [GUI/AbstractTableModels/HexModel.py:53]().

Sources: [GUI/AbstractTableModels/HexModel.py:23-100]()

### QAsciiView and QAsciiModel

The ASCII components extend the hex implementation to display memory as readable text:

- **QAsciiView**: Sets `write_type` to `typedefs.VALUE_INDEX.STRING_UTF8` and uses a `QHexDelegate` with a `.+` regex [GUI/TableViews/AsciiView.py:26-27]().
- **QAsciiModel**: Overrides `display_data()` to convert hex strings to ASCII using `utils.aob_to_str()` [GUI/AbstractTableModels/AsciiModel.py:26-27](). It also handles data translation back to hex for internal storage via `translate_data()` [GUI/AbstractTableModels/AsciiModel.py:29-30]().

Sources: [GUI/TableViews/AsciiView.py:23-30](), [GUI/AbstractTableModels/AsciiModel.py:22-31]()

## Memory Editing System

Memory editing is orchestrated through a delegate that manages validation and a dialog for larger block edits.

```mermaid
graph LR
    subgraph "Input Validation"
        QHD["QHexDelegate [GUI/ItemDelegates/HexDelegate.py]"]
        QRV["QRegularExpressionValidator"]
        QHV_VAL["QHexValidator [GUI/Validators/HexValidator.py]"]
    end
    
    subgraph "Editing UI"
        HED["HexEditDialog [GUI/HexEditDialog.py]"]
        LE_HEX["lineEdit_HexView"]
        LE_ASC["lineEdit_AsciiView"]
    end
    
    subgraph "Execution"
        DC_WM["debugcore.write_memory()"]
        MOD_UP["QHexModel.update_index()"]
    end
    
    QHD -- "uses" --> QRV
    HED -- "contains" --> LE_HEX
    HED -- "contains" --> LE_ASC
    
    QHD -- "on close" --> DC_WM
    HED -- "on accept" --> DC_WM
    DC_WM -- "refreshes" --> MOD_UP
```

**Memory Editing Data Flow**

### QHexDelegate Class

The delegate manages inline cell editing with real-time validation:
- **Validation**: Uses `QRegularExpressionValidator` with a configurable regex (default `[0-9a-fA-F]+`) [GUI/ItemDelegates/HexDelegate.py:32-33]().
- **Auto-Advance**: The `check_text()` method monitors input length. When `max_length` is reached, it emits `closeEditor` with `EditNextItem`, allowing rapid hex entry [GUI/ItemDelegates/HexDelegate.py:42-44]().

Sources: [GUI/ItemDelegates/HexDelegate.py:23-45]()

### HexEditDialog

For modifying specific ranges or viewing a structured block, `HexEditDialog` provides a dedicated interface:
- **Fields**: Includes fields for `Address`, `Length`, `AsciiView`, and `HexView` [GUI/HexEditDialog.py:23-41]().
- **Refresh**: Includes a `pushButton_Refresh` to reload data for the specified address and length [GUI/HexEditDialog.py:32-34]().

Sources: [GUI/HexEditDialog.py:12-59]()

### Hex Validation

The `QHexValidator` class provides generic hex string validation, ensuring values do not exceed a `max_limit` [GUI/Validators/HexValidator.py:4-16](). It handles standard Python integer conversion (base 0) to support `0x` prefixes [GUI/Validators/HexValidator.py:11]().

Sources: [GUI/Validators/HexValidator.py:4-17]()

## Memory Operations Integration

### Data Refresh and Update

The `QHexModel` provides two primary ways to update its contents:
1. **refresh()**: Performs a full reload. It calls `debugcore.hex_dump()` to fetch memory and `debugcore.get_breakpoint_info()` to update the highlight list [GUI/AbstractTableModels/HexModel.py:64-72]().
2. **update_loop()**: Used for periodic updates. It compares the `updated_array` with the current `data_array`. If a difference is found, the animation counter is set to 6 to highlight the change [GUI/AbstractTableModels/HexModel.py:83-91]().

### Address Calculation

Address calculations strictly follow the architecture of the inferior:
- `utils.modulo_address()` is used extensively to wrap addresses according to `debugcore.inferior_arch` (32-bit or 64-bit) [GUI/AbstractTableModels/HexModel.py:51, 65, 78]().
- Cell indices are mapped to addresses by adding the index to the `current_address` [GUI/TableViews/HexView.py:86]().

Sources: [GUI/AbstractTableModels/HexModel.py:64-91](), [GUI/TableViews/HexView.py:83-91]()

---

# Page: Specialized Analysis Tools

# Specialized Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/DissectCodeDialog.py](GUI/DissectCodeDialog.py)
- [GUI/DissectCodeDialog.ui](GUI/DissectCodeDialog.ui)
- [GUI/ExamineReferrersWidget.py](GUI/ExamineReferrersWidget.py)
- [GUI/ExamineReferrersWidget.ui](GUI/ExamineReferrersWidget.ui)
- [GUI/FunctionsInfoWidget.py](GUI/FunctionsInfoWidget.py)
- [GUI/FunctionsInfoWidget.ui](GUI/FunctionsInfoWidget.ui)
- [GUI/ReferencedCallsWidget.py](GUI/ReferencedCallsWidget.py)
- [GUI/ReferencedCallsWidget.ui](GUI/ReferencedCallsWidget.ui)
- [GUI/ReferencedStringsWidget.py](GUI/ReferencedStringsWidget.py)
- [GUI/ReferencedStringsWidget.ui](GUI/ReferencedStringsWidget.ui)
- [GUI/SearchOpcodeWidget.py](GUI/SearchOpcodeWidget.py)
- [GUI/SearchOpcodeWidget.ui](GUI/SearchOpcodeWidget.ui)
- [GUI/TraceInstructionsPromptDialog.py](GUI/TraceInstructionsPromptDialog.py)
- [GUI/TraceInstructionsPromptDialog.ui](GUI/TraceInstructionsPromptDialog.ui)
- [GUI/TraceInstructionsWaitWidget.py](GUI/TraceInstructionsWaitWidget.py)
- [GUI/TraceInstructionsWaitWidget.ui](GUI/TraceInstructionsWaitWidget.ui)
- [GUI/TraceInstructionsWindow.py](GUI/TraceInstructionsWindow.py)
- [GUI/TraceInstructionsWindow.ui](GUI/TraceInstructionsWindow.ui)
- [GUI/TrackWatchpointWidget.py](GUI/TrackWatchpointWidget.py)
- [GUI/TrackWatchpointWidget.ui](GUI/TrackWatchpointWidget.ui)

</details>



This section covers PINCE's advanced analysis tools designed for in-depth code examination and reverse engineering. These tools provide specialized functionality beyond basic memory viewing, including code dissection, instruction tracing, and reference analysis.

## Overview

PINCE provides several specialized analysis tools that enable deep examination of target processes:

| Tool | Purpose | Key Features |
|------|---------|--------------|
| Code Dissection | Analyze executable memory regions | String/call/jump reference discovery |
| Instruction Tracing | Record execution flow | Conditional tracing with register capture |
| Reference Analysis | Find cross-references | String references, call references, referrer examination |
| Opcode Search | Pattern matching in code | Regex-based search for instruction patterns |
| Function Info | Symbol analysis | Search and inspect function symbols and addresses |

## Code Dissection Tool

The code dissection tool analyzes executable memory regions to discover references and code patterns within the target process.

```mermaid
graph TB
    subgraph "Code Dissection Interface (DissectCodeDialog)"
        DCD["DissectCodeDialog<br/>[GUI/DissectCodeDialog.py]"]
        EMR["tableWidget_ExecutableMemoryRegions<br/>Region Selection"]
        SI["label_ScanInfo<br/>Status Display"]
        SRC["label_StringReferenceCount<br/>String Results"]
        JRC["label_JumpReferenceCount<br/>Jump Results"]  
        CRC["label_CallReferenceCount<br/>Call Results"]
        DIS["checkBox_DiscardInvalidStrings<br/>Filter Option"]
    end
    
    subgraph "Analysis Results"
        RSW["ReferencedStringsWidget<br/>[GUI/ReferencedStringsWidget.py]"]
        RCW["ReferencedCallsWidget<br/>[GUI/ReferencedCallsWidget.py]"]
    end
    
    DCD --> EMR
    DCD --> SI
    DCD --> SRC
    DCD --> JRC
    DCD --> CRC
    DCD --> DIS
    
    DCD --> RSW
    DCD --> RCW
```

### Interface Components

The `DissectCodeDialog` provides a two-panel interface for region selection and analysis progress monitoring:

- **Region Selection**: `tableWidget_ExecutableMemoryRegions` [GUI/DissectCodeDialog.py:21-38]() displays available executable memory regions with their address ranges and associated file paths.
- **Analysis Progress**: Real-time counters show discovered string references (`label_StringReferenceCount`), jumps (`label_JumpReferenceCount`), and calls (`label_CallReferenceCount`) as scanning progresses [GUI/DissectCodeDialog.py:84-106]().
- **Filter Options**: `checkBox_DiscardInvalidStrings` [GUI/DissectCodeDialog.py:206-210]() controls whether entries that cannot be decoded as UTF-8 are included in the results.

Sources: [GUI/DissectCodeDialog.py](), [GUI/DissectCodeDialog.ui]()

## Instruction Tracing System

The instruction tracing system provides detailed execution flow analysis with configurable conditions and register capture.

```mermaid
graph TB
    subgraph "Tracing Configuration"
        TIPD["TraceInstructionsPromptDialog<br/>[GUI/TraceInstructionsPromptDialog.py]"]
        MTC["lineEdit_MaxTraceCount<br/>Trace Limit"]
        TC["lineEdit_TriggerCondition<br/>Start Condition"]
        SC["lineEdit_StopCondition<br/>End Condition"]
        SO["checkBox_StepOver<br/>Step Mode"]
        CR["checkBox_CollectRegisters<br/>Register Capture"]
    end
    
    subgraph "Tracing Execution"
        TIWW["TraceInstructionsWaitWidget<br/>[GUI/TraceInstructionsWaitWidget.py]"]
        ST["label_StatusText<br/>Progress Text"]
    end
    
    subgraph "Results Analysis"
        TIW["TraceInstructionsWindow<br/>[GUI/TraceInstructionsWindow.py]"]
        II["treeWidget_InstructionInfo<br/>Instruction Tree"]
        RI["textBrowser_RegisterInfo<br/>Register Values"]
    end
    
    TIPD --> TIWW
    TIWW --> TIW
    TIW --> II
    TIW --> RI
```

### Configuration Parameters

The `TraceInstructionsPromptDialog` allows fine-grained control over tracing behavior:

- **Trace Limits**: `lineEdit_MaxTraceCount` [GUI/TraceInstructionsPromptDialog.py:23-26]() sets the maximum instruction count (default: 1000).
- **Conditional Tracing**: 
  - `lineEdit_TriggerCondition` [GUI/TraceInstructionsPromptDialog.py:30-32]() - GDB expression for trace start.
  - `lineEdit_StopCondition` [GUI/TraceInstructionsPromptDialog.py:36-38]() - GDB expression for trace end.
- **Execution Mode**: `checkBox_StepOver` [GUI/TraceInstructionsPromptDialog.py:39-41]() toggles between single-step and step-over.
- **Data Collection**: `checkBox_CollectRegisters` [GUI/TraceInstructionsPromptDialog.py:45-48]() enables register state capture.

### Results Visualization

The `TraceInstructionsWindow` presents results in a dual-pane layout:

- **Instruction Tree**: `treeWidget_InstructionInfo` [GUI/TraceInstructionsWindow.py:23-30]() displays hierarchical execution flow.
- **Register Browser**: `textBrowser_RegisterInfo` [GUI/TraceInstructionsWindow.py:31-35]() shows register states at each instruction.
- **Persistence**: Supports saving traces as text files or internal formats via `actionSave` and `actionSave_as_a_text_file` [GUI/TraceInstructionsWindow.py:49-52]().

Sources: [GUI/TraceInstructionsPromptDialog.py](), [GUI/TraceInstructionsPromptDialog.ui](), [GUI/TraceInstructionsWindow.py](), [GUI/TraceInstructionsWindow.ui]()

## Reference Analysis Tools

PINCE provides specialized widgets for analyzing cross-references within the target process.

### String Reference Browser

The `ReferencedStringsWidget` provides comprehensive string reference analysis:

- **Search Interface**: Regex-capable search with case sensitivity controls [GUI/ReferencedStringsWidget.py:29-40]().
- **Reference Table**: Three-column display showing address, reference count, and actual string value [GUI/ReferencedStringsWidget.py:51-63]().
- **Type Filtering**: `comboBox_ValueType` [GUI/ReferencedStringsWidget.py:68-71]() enables filtering by data type (e.g., ASCII, UTF-16).
- **Referrer List**: `listWidget_Referrers` [GUI/ReferencedStringsWidget.py:73-78]() shows all code locations that reference the selected string.

### Call Reference Browser

The `ReferencedCallsWidget` focuses specifically on function call analysis:

- **Table View**: Two-column display with address and reference count [GUI/ReferencedCallsWidget.py:51-61]().
- **Call Locations**: `listWidget_Referrers` [GUI/ReferencedCallsWidget.py:62-67]() displays all locations that call the selected function.

### Referrer Examination Tool

The `ExamineReferrersWidget` provides detailed analysis of what references specific addresses:

- **Referrer List**: `listWidget_Referrers` [GUI/ExamineReferrersWidget.py:42-48]() shows all referencing locations.
- **Disassembly Context**: `textBrowser_DisasInfo` [GUI/ExamineReferrersWidget.py:49-54]() displays disassembly around selected referrers.

Sources: [GUI/ReferencedStringsWidget.py](), [GUI/ReferencedCallsWidget.py](), [GUI/ExamineReferrersWidget.py]()

## Opcode Search and Function Info

### Opcode Search Tool
The `SearchOpcodeWidget` allows users to search for instruction patterns within a specific memory range:
- **Range Definition**: `lineEdit_Start` and `lineEdit_End` [GUI/SearchOpcodeWidget.py:45-53]().
- **Pattern Matching**: Supports standard strings or Python regex via `checkBox_Regex` [GUI/SearchOpcodeWidget.py:29-31]().
- **Results**: `tableWidget_Opcodes` [GUI/SearchOpcodeWidget.py:55-74]() lists matching addresses and their corresponding opcodes.

### Functions Info Widget
The `FunctionsInfoWidget` provides a searchable interface for process symbols:
- **Symbol Search**: `lineEdit_SearchInput` [GUI/FunctionsInfoWidget.py:40-42]() allows regex searching for function names.
- **Symbol Table**: `tableWidget_SymbolInfo` [GUI/FunctionsInfoWidget.py:18-37]() lists function addresses and symbol names.
- **Details**: `textBrowser_AddressInfo` [GUI/FunctionsInfoWidget.py:54-59]() provides additional metadata for the selected symbol.

Sources: [GUI/SearchOpcodeWidget.py](), [GUI/SearchOpcodeWidget.ui](), [GUI/FunctionsInfoWidget.py](), [GUI/FunctionsInfoWidget.ui]()

## Data Flow Diagram

```mermaid
graph LR
    subgraph "Input Space"
        GDB_IN["GDB/MI Data"]
        USER_IN["User Regex/Conditions"]
    end

    subgraph "Processing (Logic)"
        DCD_L["DissectCode Logic"]
        TR_L["Tracer Logic"]
        REF_L["Reference Analysis"]
    end

    subgraph "Code Entity Space (UI)"
        RSW["ReferencedStringsWidget"]
        RCW["ReferencedCallsWidget"]
        TIW["TraceInstructionsWindow"]
        SOW["SearchOpcodeWidget"]
        FIW["FunctionsInfoWidget"]
    end

    GDB_IN --> DCD_L
    GDB_IN --> TR_L
    USER_IN --> REF_L
    USER_IN --> SOW

    DCD_L --> RSW
    DCD_L --> RCW
    TR_L --> TIW
    REF_L --> FIW
    REF_L --> RSW
```

Sources: [GUI/DissectCodeDialog.py](), [GUI/TraceInstructionsWindow.py](), [GUI/ReferencedStringsWidget.py](), [GUI/SearchOpcodeWidget.py](), [GUI/FunctionsInfoWidget.py]()

---

# Page: Pointer Scanning

# Pointer Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/ManualAddressDialogUtils/PointerChainOffset.py](GUI/ManualAddressDialogUtils/PointerChainOffset.py)
- [GUI/Widgets/PointerScan/Form/PointerScanWindow.py](GUI/Widgets/PointerScan/Form/PointerScanWindow.py)
- [GUI/Widgets/PointerScan/Form/PointerScanWindow.ui](GUI/Widgets/PointerScan/Form/PointerScanWindow.ui)
- [GUI/Widgets/PointerScan/PointerScan.py](GUI/Widgets/PointerScan/PointerScan.py)
- [GUI/Widgets/PointerScanFilter/Form/PointerScanFilterDialog.py](GUI/Widgets/PointerScanFilter/Form/PointerScanFilterDialog.py)
- [GUI/Widgets/PointerScanFilter/Form/PointerScanFilterDialog.ui](GUI/Widgets/PointerScanFilter/Form/PointerScanFilterDialog.ui)
- [GUI/Widgets/PointerScanFilter/PointerScanFilter.py](GUI/Widgets/PointerScanFilter/PointerScanFilter.py)
- [GUI/Widgets/PointerScanSearch/Form/PointerScanSearchDialog.py](GUI/Widgets/PointerScanSearch/Form/PointerScanSearchDialog.py)
- [GUI/Widgets/PointerScanSearch/Form/PointerScanSearchDialog.ui](GUI/Widgets/PointerScanSearch/Form/PointerScanSearchDialog.ui)
- [GUI/Widgets/PointerScanSearch/PointerScanSearch.py](GUI/Widgets/PointerScanSearch/PointerScanSearch.py)
- [libpince/scancore.py](libpince/scancore.py)

</details>



This document covers PINCE's pointer scanning functionality, which enables automated discovery and analysis of pointer chains that lead to specific memory addresses. Pointer scanning is essential for reverse engineering applications where direct memory addresses change between runs, but pointer relationships remain stable.

For information about general memory scanning and value searching, see [Main Window](#4.1). For manual address management and pointer chain configuration, see [Address Management](#4.3).

## Overview and Purpose

Pointer scanning in PINCE automates the process of finding multi-level pointer chains that reliably point to target memory addresses across program restarts. This is particularly valuable for game hacking and reverse engineering scenarios where direct memory addresses are not static due to ASLR (Address Space Layout Randomization) or dynamic memory allocation.

The system integrates with the external `libmemscan` library to perform intensive pointer chain analysis and provides a comprehensive GUI for configuring scans, managing results, and filtering findings.

Sources: [GUI/Widgets/PointerScan/PointerScan.py:1-68](), [libpince/scancore.py:23-57]()

## System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer (PyQt6)"
        PSW["PointerScanWindow<br/>(Main Results Display)"]
        PSSD["PointerScanSearchDialog<br/>(Scan Configuration)"]
        PSFD["PointerScanFilterDialog<br/>(Result Filtering)"]
    end
    
    subgraph "PINCE Core & Threading"
        IW["InterruptableWorker<br/>(guitypedefs.py)"]
        SCANCORE["scancore.py<br/>(Scan Logic Wrapper)"]
        DEBUGCORE["debugcore.py<br/>(Process Context)"]
    end
    
    subgraph "Backend Engine"
        LIBMEMSCAN["libmemscan.so<br/>(C++ Scanning Engine)"]
        PTRMAP[".lmptr Files<br/>(Pointer Map Data)"]
    end
    
    PSW --> PSSD
    PSW --> PSFD
    PSSD --> IW
    IW --> SCANCORE
    SCANCORE --> LIBMEMSCAN
    PSFD --> SCANCORE
    LIBMEMSCAN --> PTRMAP
```

**Pointer Scanning Architecture Overview**

The pointer scanning system operates through three main GUI components that coordinate with PINCE's core debugging infrastructure and the `libmemscan` engine. Scans are executed in a separate thread using `InterruptableWorker` to prevent GUI freezing.

Sources: [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:74-78](), [libpince/scancore.py:23-23](), [GUI/Widgets/PointerScan/PointerScan.py:16-30]()

## Core Components

### PointerScanWindow Class

The `PointerScanWindow` serves as the central interface for pointer scanning operations. Unlike other tools, it focuses on displaying the contents of pointer maps and providing access to scan/filter actions.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `textEdit` | Result Display | `QPlainTextEdit` showing dumped pointer map contents |
| `actionOpen` | File Loader | Loads `.lmptr` files and dumps them to text via `memscan.dump_pointer_map_text` |
| `actionScan` | Scan Trigger | Launches `PointerScanSearchDialog` |
| `actionFilter` | Filter Trigger | Launches `PointerScanFilterDialog` |

Sources: [GUI/Widgets/PointerScan/PointerScan.py:16-68](), [GUI/Widgets/PointerScan/Form/PointerScanWindow.py:12-51]()

### PointerScanSearchDialog Class

The `PointerScanSearchDialog` configures the `PointerScanOptions` passed to the `libmemscan` engine.

**Configuration Parameters:**
- **Target Address**: The destination memory address to find pointers for.
- **Max Depth**: Maximum number of dereferences in a chain (default: 5). [GUI/Widgets/PointerScanSearch/Form/PointerScanSearchDialog.py:114-114]()
- **Offsets**: Positive and negative offset ranges for pointer discovery. [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:68-69]()
- **Pointer Width**: Supports 4-byte and 8-byte pointers. [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:66-66]()
- **Module Base Only**: If checked, only scans for pointers originating from module base addresses. [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:71-71]()

Sources: [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:63-73](), [libpince/libmemscan/memscan.py:7-7]()

### PointerScanFilterDialog Class

The `PointerScanFilterDialog` enables identifying stable pointers by comparing two different pointer maps (e.g., from different game sessions).

- **Previous Map**: A `.lmptr` file from a previous session.
- **Current Map**: A `.lmptr` file from the current session.
- **New Output Map**: The destination for pointers that exist in both maps.

The comparison is handled by `memscan.compare_pointer_maps`.

Sources: [GUI/Widgets/PointerScanFilter/PointerScanFilter.py:54-63](), [GUI/Widgets/PointerScanFilter/Form/PointerScanFilterDialog.py:12-89]()

## Pointer Scanning Workflow

```mermaid
sequenceDiagram
    participant UI as PointerScanSearchDialog
    participant IW as InterruptableWorker
    participant SC as scancore (memscan)
    participant LIB as libmemscan.so
    
    UI->>IW: Create(memscan.pointer_scan, addr, path, opts)
    IW->>SC: pointer_scan(addr, path, opts)
    SC->>LIB: Execute C++ scan logic
    loop Progress Update
        UI->>SC: get_scan_progress()
        SC->>UI: return float (0.0 - 1.0)
    end
    LIB-->>SC: Scan Complete
    SC-->>IW: Return paths_found
    IW-->>UI: memscan_callback(paths_found)
    UI->>UI: Show Success Message
```

**Pointer Scanning Operational Flow**

The workflow utilizes a timer-based progress update mechanism (`update_progress_bar`) that polls the engine while the `InterruptableWorker` thread executes the heavy scanning task.

Sources: [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:74-87](), [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:88-92]()

## Technical Implementation Details

### Pointer Map Management (.lmptr)

PINCE uses a custom binary format for pointer maps. 
- **Creation**: Generated during the `pointer_scan` process. [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:74-76]()
- **Inspection**: To view a map, PINCE calls `memscan.dump_pointer_map_text` which converts the binary map into a human-readable format stored in a `tempfile`. [GUI/Widgets/PointerScan/PointerScan.py:45-50]()
- **Filtering**: `compare_pointer_maps` reads two maps and writes a third, containing only valid chains found in both. [GUI/Widgets/PointerScanFilter/PointerScanFilter.py:59-61]()

### Manual Pointer Chain Construction

When a pointer chain is discovered, it can be added to the Address Table. The `PointerChainOffset` widget manages individual levels of the chain, providing:
- **Deref Label**: Visual feedback showing the current value at that pointer level (`-> ??`). [GUI/ManualAddressDialogUtils/PointerChainOffset.py:35-37]()
- **Step Adjustment**: Buttons (`<` and `>`) to increment/decrement offsets based on the data type size. [GUI/ManualAddressDialogUtils/PointerChainOffset.py:40-52]()

Sources: [GUI/ManualAddressDialogUtils/PointerChainOffset.py:10-59]()

### Advanced Scan Options

The scanning engine allows fine-grained control over the search space:
- **Endianness**: Native, Little, or Big endian support. [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:65-65]()
- **Max Results**: Limit the number of paths saved to the map to prevent massive file sizes. [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:70-70]()
- **Memory Range**: While not explicitly shown in the search dialog UI code provided, the engine uses the process memory maps retrieved via `debugcore`.

Sources: [GUI/Widgets/PointerScanSearch/PointerScanSearch.py:63-73](), [libpince/scancore.py:23-23]()

---

# Page: Settings & Configuration

# Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/BreakpointInfoWidget.py](GUI/BreakpointInfoWidget.py)
- [GUI/BreakpointInfoWidget.ui](GUI/BreakpointInfoWidget.ui)
- [GUI/FunctionsInfoWidget.py](GUI/FunctionsInfoWidget.py)
- [GUI/FunctionsInfoWidget.ui](GUI/FunctionsInfoWidget.ui)
- [GUI/Settings/settings.py](GUI/Settings/settings.py)
- [GUI/Settings/themes.py](GUI/Settings/themes.py)
- [GUI/TrackBreakpointWidget.py](GUI/TrackBreakpointWidget.py)
- [GUI/TrackBreakpointWidget.ui](GUI/TrackBreakpointWidget.ui)
- [GUI/TrackWatchpointWidget.py](GUI/TrackWatchpointWidget.py)
- [GUI/TrackWatchpointWidget.ui](GUI/TrackWatchpointWidget.ui)
- [GUI/Widgets/HandleSignals/Form/HandleSignalsDialog.py](GUI/Widgets/HandleSignals/Form/HandleSignalsDialog.py)
- [GUI/Widgets/HandleSignals/Form/HandleSignalsDialog.ui](GUI/Widgets/HandleSignals/Form/HandleSignalsDialog.ui)
- [GUI/Widgets/HandleSignals/HandleSignals.py](GUI/Widgets/HandleSignals/HandleSignals.py)
- [GUI/Widgets/LibpinceEngine/Form/LibpinceEngineWindow.py](GUI/Widgets/LibpinceEngine/Form/LibpinceEngineWindow.py)
- [GUI/Widgets/LibpinceEngine/Form/LibpinceEngineWindow.ui](GUI/Widgets/LibpinceEngine/Form/LibpinceEngineWindow.ui)
- [GUI/Widgets/LibpinceEngine/LibpinceEngine.py](GUI/Widgets/LibpinceEngine/LibpinceEngine.py)
- [GUI/Widgets/Settings/Form/SettingsDialog.py](GUI/Widgets/Settings/Form/SettingsDialog.py)
- [GUI/Widgets/Settings/Form/SettingsDialog.ui](GUI/Widgets/Settings/Form/SettingsDialog.ui)
- [GUI/Widgets/Settings/Settings.py](GUI/Widgets/Settings/Settings.py)
- [libpince/gdb_python_scripts/gdbextensions.py](libpince/gdb_python_scripts/gdbextensions.py)
- [libpince/gdb_python_scripts/gdbutils.py](libpince/gdb_python_scripts/gdbutils.py)

</details>



This document covers PINCE's comprehensive settings and configuration system, including user preferences management, theme customization, hotkey configuration, and application state persistence. The settings system provides centralized control over application behavior, visual appearance, and user interface customization.

For information about GUI development patterns and widget creation, see [GUI Development](#5.5). For details about internationalization and locale settings, see [Internationalization](#5.4).

## Settings System Architecture

PINCE's configuration system is built around Qt's `QSettings` framework and manages application-wide preferences through a centralized settings module. The system handles configuration persistence, version migration, and runtime application of settings changes.

### Settings System Components

```mermaid
graph TB
    subgraph "Settings Management Layer"
        SETTINGS["settings.py<br/>Central Configuration"]
        THEMES["themes.py<br/>Visual Theme System"]  
        HOTKEYS["Hotkey Classes<br/>Keyboard Shortcuts"]
    end
    
    subgraph "Qt Framework Layer"
        QSETTINGS["QSettings<br/>Persistence Backend"]
        QPALETTE["QPalette<br/>Theme Application"]
        QAPP["QApplication<br/>Global App State"]
    end
    
    subgraph "Application State Layer"
        STATES["states.py<br/>Global Variables"]
        DEBUGCORE["debugcore.py<br/>GDB Configuration"]
        GUI_COMPONENTS["GUI Components<br/>Runtime Updates"]
    end
    
    subgraph "Configuration Groups"
        GENERAL["General Settings<br/>Update intervals, locale"]
        DEBUG_SETTINGS["Debug Settings<br/>GDB path, signals"]
        MEMORY_VIEW["MemoryView Settings<br/>Display options"]
        CODE_INJECTION["CodeInjection Settings<br/>Method selection"]
    end
    
    SETTINGS --> QSETTINGS
    SETTINGS --> STATES
    SETTINGS --> DEBUGCORE
    
    THEMES --> QPALETTE
    THEMES --> QAPP
    
    HOTKEYS --> SETTINGS
    
    SETTINGS --> GENERAL
    SETTINGS --> DEBUG_SETTINGS
    SETTINGS --> MEMORY_VIEW
    SETTINGS --> CODE_INJECTION
    
    QSETTINGS --> GUI_COMPONENTS
    STATES --> GUI_COMPONENTS
```

Sources: [GUI/Settings/settings.py:1-182](), [GUI/Settings/themes.py:1-243](), [GUI/Utils/guitypedefs.py:106-166]()

### Configuration Data Flow

The settings system follows a structured flow from initialization to runtime application, with version control and error handling built into the process.

```mermaid
graph TD
    START["Application Startup"]
    
    subgraph "Settings Initialization"
        INIT["init_settings()"]
        CHECK_FILE["Settings File Exists?"]
        CHECK_VERSION["Version Match?"]
        SET_DEFAULT["set_default_settings()"]
        APPLY["apply_settings()"]
    end
    
    subgraph "Runtime Configuration"
        USER_CHANGE["User Changes Setting"]
        VALIDATE["Validate Setting"]
        PERSIST["Save to QSettings"]
        APPLY_RUNTIME["apply_settings()"]
        UPDATE_STATE["Update states.*"]
        SIGNAL_EMIT["SettingSignals.changed.emit()"]
    end
    
    subgraph "Error Handling"
        EXCEPTION["Exception During Load"]
        ROLLBACK["Clear Settings & Reset"]
        FALLBACK["Apply Defaults"]
    end
    
    START --> INIT
    INIT --> CHECK_FILE
    CHECK_FILE -->|No| SET_DEFAULT
    CHECK_FILE -->|Yes| CHECK_VERSION
    CHECK_VERSION -->|Mismatch| SET_DEFAULT
    CHECK_VERSION -->|Match| APPLY
    SET_DEFAULT --> APPLY
    
    APPLY --> USER_CHANGE
    USER_CHANGE --> VALIDATE
    VALIDATE --> PERSIST
    PERSIST --> APPLY_RUNTIME
    APPLY_RUNTIME --> UPDATE_STATE
    UPDATE_STATE --> SIGNAL_EMIT
    
    APPLY -->|Exception| EXCEPTION
    EXCEPTION --> ROLLBACK
    ROLLBACK --> FALLBACK
```

Sources: [GUI/Settings/settings.py:72-91](), [GUI/Settings/settings.py:135-163]()

## Configuration Groups and Options

PINCE organizes settings into logical groups, each managing specific aspects of application behavior. The settings are version-controlled and provide comprehensive configuration options.

### General Settings Group

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `auto_update_address_table` | Boolean | `True` | Automatic address table updates |
| `address_table_update_interval` | Integer | `500` | Update interval in milliseconds |
| `freeze_interval` | Integer | `100` | Memory freeze operation interval |
| `gdb_output_mode` | JSON Array | `[True, True, True]` | GDB output display options |
| `auto_attach` | String | `""` | Process name for automatic attachment |
| `auto_attach_regex` | Boolean | `False` | Use regex for auto-attach matching |
| `locale` | String | System locale | Interface language setting |
| `logo_path` | String | `"ozgurozbek/pince_small_transparent.png"` | Application logo path |
| `theme` | String | `"default"` | Visual theme selection |

Sources: [GUI/Settings/settings.py:97-107]()

### Debug Settings Group

The debug configuration manages GDB integration and signal handling behavior:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `gdb_path` | String | `typedefs.PATHS.GDB` | Path to GDB executable |
| `gdb_logging` | Boolean | `False` | Enable GDB command logging |
| `interrupt_signal` | String | `"SIGINT"` | Signal for process interruption |
| `handle_signals` | JSON Array | `default_signals` | Signal handling configuration |

The `default_signals` configuration includes comprehensive signal handling rules with over 60 different signals, each with enable/disable and pass-through settings [GUI/Settings/settings.py:13-67]().

Sources: [GUI/Settings/settings.py:120-125](), [GUI/Settings/settings.py:13-67]()

### Memory View Settings Group

Controls memory viewer behavior and display options:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `show_memory_view_on_stop` | Boolean | `False` | Auto-show memory view when debugging stops |
| `instructions_per_scroll` | Integer | `3` | Instructions scrolled per wheel event |
| `bytes_per_scroll` | Integer | `0x40` | Memory bytes scrolled per event |

Sources: [GUI/Settings/settings.py:115-119]()

## Theme System

PINCE provides a comprehensive theming system with multiple predefined themes and complete color palette customization through Qt's `QPalette` system.

### Available Themes

The `Themes` enum defines four primary options: `DARK`, `LIGHT`, `DEFAULT`, and `WONG` [GUI/Settings/themes.py:9-13]().

```mermaid
graph LR
    subgraph "Theme Types"
        DEFAULT["DEFAULT<br/>System Theme"]
        DARK["DARK<br/>Dark Mode"]
        LIGHT["LIGHT<br/>Light Mode"]
        WONG["WONG<br/>Colorblind-Friendly"]
    end
    
    subgraph "Theme Application"
        GET_THEME["get_theme(theme_name)"]
        APPLY_PALETTE["apply_palette(theme_dict)"]
        QPALETTE_OUT["QPalette Object"]
        QAPP_SET["QApplication.setPalette()"]
    end
    
    DEFAULT --> GET_THEME
    DARK --> GET_THEME
    LIGHT --> GET_THEME
    WONG --> GET_THEME
    
    GET_THEME --> APPLY_PALETTE
    APPLY_PALETTE --> QPALETTE_OUT
    QPALETTE_OUT --> QAPP_SET
```

Sources: [GUI/Settings/themes.py:8-13](), [GUI/Settings/themes.py:55-222]()

### Theme Configuration Structure

Each theme defines colors for three palette groups: `ACTIVE`, `INACTIVE`, and `DISABLED` [GUI/Settings/themes.py:26-30](). These are mapped to various UI roles:

| Color Role | Purpose |
|------------|---------|
| `WINDOW_TEXT` | Main text color |
| `BUTTON` | Button background |
| `BASE` | Input field backgrounds |
| `WINDOW` | Window backgrounds |
| `HIGHLIGHT` | Selection highlight |
| `HIGHLIGHTED_TEXT` | Selected text |
| `TOOLTIP_BASE` | Tooltip backgrounds |
| `ALTERNATE_BASE` | Alternating row colors |

Sources: [GUI/Settings/themes.py:31-52](), [GUI/Settings/themes.py:66-219]()

## Signal Handling (HandleSignals)

PINCE allows users to configure how GDB handles specific signals during execution. The `HandleSignals` GDB command [libpince/gdb_python_scripts/gdbextensions.py:85-94]() receives configuration data from the main application and executes GDB `handle` commands.

```mermaid
sequenceDiagram
    participant P as PINCE GUI
    participant G as GDB Python (HandleSignals)
    participant E as GDB Engine
    
    P->>G: send_to_pince(signal_data)
    G->>G: receive_from_pince()
    loop For each signal in signal_data
        G->>E: gdb.execute("handle SIGNAL stop/nostop pass/nopass")
    end
```

Sources: [libpince/gdb_python_scripts/gdbextensions.py:85-94](), [GUI/Widgets/HandleSignals/HandleSignals.py:1-50]()

## Scripting with LibpinceEngine

The `LibpinceEngineWindow` provides a multi-tab Python scripting environment for automating PINCE via the `libpince` library [GUI/Widgets/LibpinceEngine/LibpinceEngine.py:14]().

- **Script Execution**: Scripts are executed using `exec(script_content, globals(), locals())`, giving them full access to the application context [GUI/Widgets/LibpinceEngine/LibpinceEngine.py:178]().
- **Modification Tracking**: The `ScriptEditor` class tracks unsaved changes and updates tab titles with an asterisk [GUI/Widgets/LibpinceEngine/LibpinceEngine.py:18-48]().
- **File Management**: Supports opening and saving `.py` script files [GUI/Widgets/LibpinceEngine/LibpinceEngine.py:120-164]().

Sources: [GUI/Widgets/LibpinceEngine/LibpinceEngine.py:1-184]()

## Breakpoint and Watchpoint Info Widgets

PINCE provides specialized widgets for monitoring and managing breakpoints and watchpoints at runtime.

### Breakpoint Info Widget
The `Ui_TabWidget` in `BreakpointInfoWidget.py` provides both an interactive table and a raw text view for breakpoint data [GUI/BreakpointInfoWidget.py:12-66]().
- **Interactive Table**: Displays columns for Number, Type, Disp, Enabled, Address, Size, On Hit, Hit Count, and Condition [GUI/BreakpointInfoWidget.py:75-92]().
- **Raw View**: Shows the direct output from GDB for advanced inspection [GUI/BreakpointInfoWidget.py:60-64]().

### Track Widgets
- **TrackBreakpointWidget**: Displays a table of hits for a specific breakpoint, including Count, Address, Value, and Source [GUI/TrackBreakpointWidget.py:61-68]().
- **TrackWatchpointWidget**: Uses a `QSplitter` to show hit counts/addresses alongside disassembly and detailed register/memory info [GUI/TrackWatchpointWidget.py:18-68]().

Sources: [GUI/BreakpointInfoWidget.py:1-95](), [GUI/TrackBreakpointWidget.py:1-70](), [GUI/TrackWatchpointWidget.py:1-82]()

## Hotkey Management

PINCE implements a sophisticated hotkey system using the `keyboard` library with dynamic key binding and configuration persistence.

### Hotkey System Components

```mermaid
graph TB
    subgraph "Hotkey Classes"
        HOTKEY_CLASS["Hotkey<br/>Individual Key Binding"]
        HOTKEYS_CLASS["Hotkeys<br/>Hotkey Collection"]
        SETTING_SIGNALS["SettingSignals<br/>Change Notifications"]
    end
    
    subgraph "Hotkey Operations"
        ADD_HOTKEY["add_hotkey(key, func)"]
        REMOVE_HOTKEY["remove_hotkey(handle)"]
        CHANGE_KEY["change_key(custom)"]
        CHANGE_FUNC["change_func(func)"]
    end
    
    subgraph "Hotkey Storage"
        DEFAULT_KEY["default: str"]
        CUSTOM_KEY["custom: str"]
        ACTIVE_KEY["get_active_key()"]
        HANDLE["handle: keyboard handle"]
    end
    
    HOTKEY_CLASS --> ADD_HOTKEY
    HOTKEY_CLASS --> REMOVE_HOTKEY
    HOTKEY_CLASS --> CHANGE_KEY
    HOTKEY_CLASS --> CHANGE_FUNC
    
    HOTKEY_CLASS --> DEFAULT_KEY
    HOTKEY_CLASS --> CUSTOM_KEY
    HOTKEY_CLASS --> ACTIVE_KEY
    HOTKEY_CLASS --> HANDLE
```

Sources: [GUI/Utils/guitypedefs.py:106-141](), [GUI/Utils/guitypedefs.py:142-166]()

## Settings Persistence and Versioning

PINCE implements a robust settings persistence system with version control to handle configuration schema changes across application updates.

### Version Control System

The settings system uses a version-based approach to handle configuration compatibility:

```python
current_settings_version = "36"  # Increase version by one if you change settings
```

When settings are loaded, the system validates the stored version against `current_settings_version`. If a mismatch occurs, it rolls back to the default configuration [GUI/Settings/settings.py:81-84]().

Sources: [GUI/Settings/settings.py:10](), [GUI/Settings/settings.py:72-93]()

---

# Page: Register Management

# Register Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/AboutWidget.py](GUI/AboutWidget.py)
- [GUI/ConsoleWidget.py](GUI/ConsoleWidget.py)
- [GUI/ConsoleWidget.ui](GUI/ConsoleWidget.ui)
- [GUI/FloatRegisterWidget.py](GUI/FloatRegisterWidget.py)
- [GUI/FloatRegisterWidget.ui](GUI/FloatRegisterWidget.ui)
- [GUI/Labels/FlagRegisterLabel.py](GUI/Labels/FlagRegisterLabel.py)
- [GUI/Labels/RegisterLabel.py](GUI/Labels/RegisterLabel.py)
- [GUI/MemoryViewerWindow.py](GUI/MemoryViewerWindow.py)
- [GUI/MemoryViewerWindow.ui](GUI/MemoryViewerWindow.ui)
- [GUI/StackTraceInfoWidget.py](GUI/StackTraceInfoWidget.py)
- [GUI/Utils/guiutils.py](GUI/Utils/guiutils.py)

</details>



## Purpose and Scope

The Register Management system provides CPU register visualization, editing, and navigation capabilities within PINCE's debugging interface. This system displays current register values, highlights changes during program execution, and enables interactive modification of register contents and CPU flags. The register components are primarily integrated within the Memory Viewer window but operate as specialized widgets with distinct functionality.

For general memory viewing and editing operations, see [Memory Visualization](#4.4). For broader debugging controls and layout management, refer to [Memory Viewer](#4.2).

## Register Display Components

The register management system consists of specialized label components and dedicated widgets for floating-point data, all of which are orchestrated within the `widget_Registers` area of the Memory Viewer [GUI/MemoryViewerWindow.py:73-118]().

### QRegisterLabel Class

The `QRegisterLabel` class handles general-purpose CPU registers (e.g., RAX, RBX, RIP) and segment registers. It provides visual feedback for register value changes and serves as a navigation hub [GUI/Labels/RegisterLabel.py:26-83]().

Key features:
- **Change Detection**: Values that differ from the previous stop state are highlighted in red via `setStyleSheet("color: red")` [GUI/Labels/RegisterLabel.py:30-37]().
- **Interactive Editing**: Double-clicking triggers `mouseDoubleClickEvent`, which opens an `InputDialog` if the process is stopped [GUI/Labels/RegisterLabel.py:43-62]().
- **Context Menu**: Right-click provides options to copy values, or navigate the Hex View and Disassembler to the address contained in the register [GUI/Labels/RegisterLabel.py:64-83]().

### QFlagRegisterLabel Class

The `QFlagRegisterLabel` class manages CPU status flags (e.g., Carry, Zero, Sign). These are typically represented as binary states [GUI/Labels/FlagRegisterLabel.py:26-63]().

Key features:
- **Binary Selection**: Double-clicking opens a `ComboBoxDialog` restricted to "0" and "1" options [GUI/Labels/FlagRegisterLabel.py:43-57]().
- **Flag Updates**: Modifications are applied using `debugcore.set_register_flag()` [GUI/Labels/FlagRegisterLabel.py:61]().

### FloatRegisterWidget

The `FloatRegisterWidget` (defined in `FloatRegisterWidget.ui`) provides a tabbed interface for inspecting non-integer registers [GUI/FloatRegisterWidget.py:12-54]().
- **FPU Tab**: Displays x87 Floating Point Unit registers in a table format (`tableWidget_FPU`) [GUI/FloatRegisterWidget.py:16-35]().
- **XMM Tab**: Displays Streaming SIMD Extensions (SSE) registers (`tableWidget_XMM`) [GUI/FloatRegisterWidget.py:36-54]().

```mermaid
classDiagram
    class QLabel {
        <<Qt6>>
    }
    
    class QRegisterLabel {
        +set_value(value)
        +mouseDoubleClickEvent(event)
        +contextMenuEvent(event)
    }
    
    class QFlagRegisterLabel {
        +set_value(value)
        +mouseDoubleClickEvent(event)
    }
    
    class Ui_TabWidget {
        +tableWidget_FPU
        +tableWidget_XMM
    }
    
    QLabel <|-- QRegisterLabel
    QLabel <|-- QFlagRegisterLabel
    QRegisterLabel ..> debugcore : "set_convenience_variable"
    QFlagRegisterLabel ..> debugcore : "set_register_flag"
```
Sources: [GUI/Labels/RegisterLabel.py:26-83](), [GUI/Labels/FlagRegisterLabel.py:26-63](), [GUI/FloatRegisterWidget.py:12-54]()

## User Interaction and Data Flow

The register system acts as a bridge between the user interface and the GDB backend via `libpince.debugcore`.

### Register Value Modification

Modification follows a strict lifecycle to ensure synchronization with the inferior process state.

```mermaid
sequenceDiagram
    participant User
    participant QRegisterLabel
    participant debugcore
    participant InputDialog
    participant GDB
    
    User->>QRegisterLabel: "Double-click register"
    QRegisterLabel->>debugcore: "Check currentpid & inferior_status"
    alt Process running or not attached
        QRegisterLabel->>User: "Show tr.REQUIRE_PROCESS_STOP"
    else Process stopped
        QRegisterLabel->>debugcore: "read_registers()"
        debugcore->>GDB: "Request register state"
        GDB->>debugcore: "Return dict"
        QRegisterLabel->>InputDialog: "Show with current value"
        User->>InputDialog: "Enter new value"
        InputDialog->>QRegisterLabel: "Return value"
        QRegisterLabel->>debugcore: "set_convenience_variable(reg, val)"
        debugcore->>GDB: "Update register"
        QRegisterLabel->>QRegisterLabel: "set_value() and update UI"
    end
```
Sources: [GUI/Labels/RegisterLabel.py:43-62](), [GUI/Labels/FlagRegisterLabel.py:43-62]()

### Navigation Integration

Register labels allow users to quickly pivot from a register value to memory locations. This is implemented by searching for the parent `MemoryViewerWindow` using `guiutils.search_parents_by_function(self, "set_debug_menu_shortcuts")` [GUI/Labels/RegisterLabel.py:55]().

- **Hex View**: Extracts the address from the label and calls `memory_view.hex_dump_address(address_int)` [GUI/Labels/RegisterLabel.py:74-77]().
- **Disassembler**: Calls `memory_view.disassemble_expression(address)` to jump the disassembly view to the register's pointer [GUI/Labels/RegisterLabel.py:78-80]().

## Update Lifecycle

The register display is updated whenever the inferior process stops (e.g., hitting a breakpoint or manual pause).

1.  **Stop Signal**: PINCE receives a stop notification from GDB.
2.  **Data Acquisition**: `debugcore.read_registers()` is called to fetch the latest state of all architectural registers.
3.  **UI Sync**: The `MemoryViewerWindow` iterates through its `QRegisterLabel` and `QFlagRegisterLabel` instances.
4.  **Change Detection**: Each label's `set_value()` method compares the new value with the previous text. If different, the text turns red [GUI/Labels/RegisterLabel.py:30-37]().

## Register Architecture Support

PINCE supports both 32-bit and 64-bit register sets. The `MemoryViewerWindow` UI contains a `QStackedWidget` (`stackedWidget`) that toggles between `registers_64` and `registers_32` layouts depending on the architecture of the attached process [GUI/MemoryViewerWindow.py:109-118]().

### Segment Registers
Segment registers (CS, SS, DS, ES, FS, GS) are displayed alongside general-purpose registers and follow the same update and editing logic as `QRegisterLabel`.

### Flag Management
Flags are handled by `QFlagRegisterLabel`. When a flag is edited, PINCE uses `debugcore.set_register_flag(current_flag, value)` to specifically target the bitfield in the EFLAGS/RFLAGS register via GDB [GUI/Labels/FlagRegisterLabel.py:61]().

Sources: [GUI/MemoryViewerWindow.py:109-118](), [GUI/Labels/FlagRegisterLabel.py:61](), [GUI/Labels/RegisterLabel.py:30-37]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GUI/ui_to_py.sh](GUI/ui_to_py.sh)
- [README.md](README.md)
- [compile_ts.sh](compile_ts.sh)
- [fix_ts.py](fix_ts.py)

</details>



This document provides a comprehensive guide for developers working on the PINCE codebase, covering build processes, testing frameworks, and development workflows. It focuses on the technical infrastructure that supports PINCE development rather than end-user functionality.

For information about the core architecture and library design, see [Core Architecture](#3). For GUI-specific development patterns, see [GUI Development](#5.5).

## Development Workflow Overview

PINCE employs a structured development workflow that integrates build automation, testing, and deployment processes. The following diagram illustrates the key development components and their relationships:

**PINCE Development Workflow**

```mermaid
graph TB
    subgraph "Source Management"
        SRC["Source Files"]
        UI_FILES["Qt Designer .ui Files"]
        TS_FILES["Translation .ts Files"]
    end
    
    subgraph "Build Scripts"
        UI_TO_PY["ui_to_py.sh<br/>UI Compilation"]
        COMPILE_TS["compile_ts.sh<br/>Translation Compilation"]
        INSTALL["install.sh<br/>Environment Setup"]
    end
    
    subgraph "Testing Infrastructure"
        RUN_TESTS["run_tests.py<br/>Test Runner"]
        TEST_MODULES["Unit Test Modules<br/>debugcore_tests<br/>utils_tests<br/>guiutils_tests"]
    end
    
    subgraph "Documentation"
        BUILD_HTML["build_html.sh<br/>HTML Generation"]
        INSTALL_SPHINX["install_sphinx.sh<br/>Sphinx Setup"]
        SPHINX_DOCS["Sphinx Documentation"]
    end
    
    subgraph "Virtual Environment"
        VENV[".venv<br/>Python Environment"]
    end
    
    SRC --> UI_TO_PY
    UI_FILES --> UI_TO_PY
    TS_FILES --> COMPILE_TS
    
    UI_TO_PY --> VENV
    COMPILE_TS --> VENV
    INSTALL --> VENV
    
    RUN_TESTS --> TEST_MODULES
    RUN_TESTS --> VENV
    
    BUILD_HTML --> SPHINX_DOCS
    INSTALL_SPHINX --> SPHINX_DOCS
    BUILD_HTML --> VENV
    INSTALL_SPHINX --> VENV
```

Sources: [compile_ts.sh:1-40](), [GUI/ui_to_py.sh:1-18](), [CONTRIBUTING.md:1-120]()

## Build System Components

The PINCE build system consists of several shell scripts that handle different aspects of the compilation and setup process. All build scripts require the virtual environment to be properly initialized through `install.sh`. For details, see [Build System](#5.1).

### UI Compilation Process

The `ui_to_py.sh` script converts Qt Designer `.ui` files into Python modules using `pyuic6`. The script processes all UI files in the main GUI directory and widget subdirectories:

```bash
for uifile in *.ui Widgets/*/Form/*.ui
do
	pyfile="${uifile%.ui}.py"
	pyuic6 "$uifile" -o "$pyfile"
done
```

This automated conversion ensures that GUI layouts designed in Qt Designer are properly integrated into the Python codebase.

Sources: [GUI/ui_to_py.sh:13-17]()

### Translation Compilation

The translation system uses `compile_ts.sh` to manage internationalization files. The script validates locale support and processes translation files. It uses `pylupdate6` to extract translatable strings from UI files and `tr/tr.py`. A custom `fix_ts.py` script post-processes the translation files to set the locale and zero out line numbers to keep git history clean. For details, see [Internationalization](#5.4).

Sources: [compile_ts.sh:27-28](), [fix_ts.py:1-29]()

## Testing Infrastructure

PINCE includes a testing framework built around Python's `unittest` module. The current infrastructure covers core `libpince` modules and GUI utilities. For details, see [Testing Framework](#5.2).

**Testing System Architecture**

```mermaid
graph TB
    subgraph "Test Runner"
        RUN_TESTS["run_tests.py<br/>Main Test Controller"]
    end
    
    subgraph "Test Modules"
        DEBUGCORE_TESTS["tests.debugcore_tests<br/>Core Debugging Tests"]
        UTILS_TESTS["tests.utils_tests<br/>Utility Function Tests"]
        GUIUTILS_TESTS["tests.guiutils_tests<br/>GUI Utility Tests"]
    end
    
    subgraph "Test Dependencies"
        UNITTEST["unittest.main()"]
        LIBPINCE["libpince modules"]
    end
    
    RUN_TESTS --> DEBUGCORE_TESTS
    RUN_TESTS --> UTILS_TESTS  
    RUN_TESTS --> GUIUTILS_TESTS
    
    DEBUGCORE_TESTS --> UNITTEST
    UTILS_TESTS --> UNITTEST
    GUIUTILS_TESTS --> UNITTEST
    
    DEBUGCORE_TESTS --> LIBPINCE
```

Sources: [CONTRIBUTING.md:48-50](), [README.md:3-5]()

## CI/CD & Automation

PINCE uses GitHub Actions for various automation tasks, including building documentation and packaging. For details, see [CI/CD & Automation](#5.3).

- **Documentation**: Sphinx is used to generate documentation from Google-style docstrings. The `build_docs.yml` workflow automates this on the `gh-pages` branch.
- **Packaging**: AppImages are created via `ci/package.sh` and deployed using `release_appimage.yml`.

Sources: [CONTRIBUTING.md:89-95](), [README.md:49-56]()

## GUI Development Patterns

GUI development in PINCE follows a modular pattern to manage complexity. The `GUI/` directory is structured to separate Designer forms from logic. For details, see [GUI Development](#5.5).

| Pattern Component | Description |
| :--- | :--- |
| **Form/Logic** | `.ui` files are compiled to `.py`, and logic is kept in separate classes. |
| **States** | Global state management located in `GUI/States/`. |
| **Utils** | Shared GUI utilities in `GUI/Utils/guiutils.py`. |

Sources: [CONTRIBUTING.md:23-37]()

## Development Environment Requirements

All development scripts share a common pattern for virtual environment validation. Each script checks for the existence of `.venv/bin/activate` and sources it before executing operations:

```bash
venv_activator=".venv/bin/activate"
if [ -f "$venv_activator" ]; then
	. "$venv_activator"
else
	echo "ERROR: Virtual environment not found, please use install.sh to install PINCE first"
	exit
fi
```

Sources: [compile_ts.sh:5-11](), [GUI/ui_to_py.sh:5-11]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/ui_to_py.sh](GUI/ui_to_py.sh)
- [ci/package.sh](ci/package.sh)
- [compile_ts.sh](compile_ts.sh)
- [fix_ts.py](fix_ts.py)
- [install.sh](install.sh)

</details>



The PINCE build system manages the compilation and packaging of UI files, translations, external libraries, and distribution artifacts. This system transforms source code, Qt Designer files, and translation sources into executable Python modules and deployable AppImage packages.

## Build System Overview

The build system consists of multiple shell scripts that handle different aspects of the build process, from UI compilation to final packaging.

### Build Pipeline Architecture

```mermaid
graph TD
    subgraph "Source Files"
        UI_FILES[".ui files<br/>Qt Designer Forms"]
        TS_FILES[".ts files<br/>Translation Sources"] 
        PY_SOURCE["Python Source<br/>PINCE.py, libpince/"]
    end
    
    subgraph "Build Scripts"
        UI_TO_PY["ui_to_py.sh<br/>UI Compilation"]
        COMPILE_TS["compile_ts.sh<br/>Translation Management"]
        INSTALL_SH["install.sh<br/>Local Setup"]
        PACKAGE_SH["package.sh<br/>AppImage Creation"]
    end
    
    subgraph "Build Outputs"
        PY_UI["Generated UI Python<br/>.py from .ui"]
        QM_FILES[".qm Translation<br/>Compiled Translations"]
        VENV[".venv<br/>Virtual Environment"]
        APPIMAGE["PINCE.AppImage<br/>Distributable Package"]
    end
    
    subgraph "External Dependencies"
        LIBMEMSCAN["libmemscan<br/>Git Submodule"]
        ZIG["Zig Compiler<br/>v0.16.0"]
        CUSTOM_GDB["Custom GDB 17.1<br/>Python Integration"]
    end
    
    UI_FILES --> UI_TO_PY
    TS_FILES --> COMPILE_TS
    PY_SOURCE --> PACKAGE_SH
    PY_SOURCE --> INSTALL_SH
    
    UI_TO_PY --> PY_UI
    COMPILE_TS --> QM_FILES
    INSTALL_SH --> VENV
    PACKAGE_SH --> APPIMAGE
    
    ZIG --> LIBMEMSCAN
    LIBMEMSCAN --> INSTALL_SH
    LIBMEMSCAN --> PACKAGE_SH
    CUSTOM_GDB --> PACKAGE_SH
```

Sources: [ci/package.sh:1-221](), [GUI/ui_to_py.sh:1-18](), [compile_ts.sh:1-40](), [install.sh:1-200]()

## UI Compilation Process

The UI compilation system converts Qt Designer `.ui` files into Python modules using `pyuic6`.

### UI to Python Conversion

The `ui_to_py.sh` script processes UI files in two locations:
- Root GUI directory: `*.ui` files [GUI/ui_to_py.sh:13-13]()
- Widget forms: `Widgets/*/Form/*.ui` files [GUI/ui_to_py.sh:13-13]()

The script performs virtual environment validation before compilation by checking for the existence of `../.venv/bin/activate` [GUI/ui_to_py.sh:5-11]().

```mermaid
graph LR
    subgraph "UI Files"
        ROOT_UI["GUI/*.ui"]
        WIDGET_UI["GUI/Widgets/*/Form/*.ui"]
    end
    
    subgraph "Conversion Process"
        VENV_CHECK["venv_activator Check"]
        PYUIC6["pyuic6"]
    end
    
    subgraph "Generated Output"
        ROOT_PY["GUI/*.py"]
        WIDGET_PY["GUI/Widgets/*/Form/*.py"]
    end
    
    ROOT_UI --> PYUIC6
    WIDGET_UI --> PYUIC6
    VENV_CHECK --> PYUIC6
    
    PYUIC6 --> ROOT_PY
    PYUIC6 --> WIDGET_PY
```

Sources: [GUI/ui_to_py.sh:1-18]()

## Translation Management

The translation system processes Qt Linguist `.ts` files into binary `.qm` files. This involves string extraction, git history optimization, and compilation.

### Translation Workflow

| Tool | Purpose | File Reference |
| :--- | :--- | :--- |
| `pylupdate6` | Extracts strings from `.ui` and `tr/tr.py` files into `.ts` files. | [compile_ts.sh:27-27]() |
| `fix_ts.py` | Sanitizes `.ts` files for cleaner git history by setting line numbers to 0. | [fix_ts.py:14-15]() |
| `lrelease` | Compiles `.ts` source files into binary `.qm` files. | [install.sh:157-161]() |

### Git History Optimization (`fix_ts.py`)

To prevent noisy git diffs when code moves lines, `fix_ts.py` performs the following:
1. Parses the XML structure of the `.ts` file [fix_ts.py:6-7]().
2. Ensures the `language` attribute is set correctly based on the filename [fix_ts.py:10-11]().
3. Finds all `location` tags and sets the `line` attribute to `"0"` [fix_ts.py:14-15]().
4. Reconstructs the XML with the mandatory hardcoded declarations required by `pylupdate6` [fix_ts.py:21-25]().

Sources: [compile_ts.sh:1-40](), [fix_ts.py:1-29](), [install.sh:157-161]()

## Local Installation System

The `install.sh` script handles the setup of PINCE on a local machine, including dependency management and environment preparation.

### System Dependency Detection

The script detects the OS using `lsb_release` or `/etc/os-release` [install.sh:163-169]() and maps it to specific package managers:

| Distribution | Package Manager | Key Dependencies |
| :--- | :--- | :--- |
| **Debian/Ubuntu** | `apt` | `python3-venv`, `qt6-l10n-tools`, `libxcb-cursor0` |
| **Arch Linux** | `pacman` | `qt6-tools`, `lsb-release` |
| **Fedora** | `dnf` | `qt6-linguist`, `redhat-lsb` |
| **openSUSE** | `zypper` | `qt6-tools-linguist` |

Sources: [install.sh:118-155]()

### Core Setup Logic

1. **Venv Creation**: Initializes a Python virtual environment in `.venv` [install.sh:186-189]().
2. **PIP Requirements**: Upgrades pip and installs packages from `requirements.txt` [install.sh:191-192]().
3. **libmemscan Compilation**: Downloads the Zig compiler (v0.16.0) if missing and builds the memory scanning library [install.sh:45-81]().
4. **Translation Compilation**: Runs `lrelease` and moves `.qm` files to `i18n/qm/` [install.sh:157-161]().

Sources: [install.sh:1-200]()

## AppImage Packaging

The `ci/package.sh` script creates a self-contained AppImage. It uses `linuxdeploy` and a Conda-based plugin to bundle a complete Python environment and a custom-compiled GDB.

### AppImage Build Components

```mermaid
graph TD
    subgraph "Packaging Tools"
        DEPLOY["linuxdeploy-x86_64.AppImage"]
        CONDA_PLUG["linuxdeploy-plugin-conda.sh"]
    end
    
    subgraph "Custom GDB Build"
        WRAPPER["wrapper.sh<br/>Python config redirector"]
        GDB_SRC["GDB 17.1 Source"]
    end
    
    subgraph "Execution Layer"
        APPRUN["AppRun.sh<br/>Privilege Escalation Logic"]
        PATCHELF["patchelf<br/>RPATH Correction"]
    end
    
    DEPLOY -->|"Create AppDir"| APPD["AppDir"]
    CONDA_PLUG -->|"Bake Python"| APPD
    WRAPPER -->|"Link GDB to Conda"| GDB_SRC
    GDB_SRC -->|"Install to"| APPD
    APPRUN -->|"Entrypoint"| APPD
```

### GDB Python Integration

To ensure the bundled GDB (version 17.1) works with the packaged Conda environment, a `wrapper.sh` is used during GDB's `./configure` phase [ci/package.sh:153-153](). This wrapper redirects `python-config` calls to the Conda environment's Python and injects necessary flags like `-lpython3.13` and `-ltinfow` [ci/package.sh:120-139]().

### Privilege Escalation (`AppRun.sh`)

Since PINCE requires root privileges for memory access, the `AppRun.sh` entrypoint handles escalation [ci/package.sh:182-206]():
- **pkexec**: Rebuilds the environment string to preserve variables like themes [ci/package.sh:187-195]().
- **sudo**: Uses `-E` and preserves `PATH` to ensure the virtual environment remains active [ci/package.sh:196-199]().

Sources: [ci/package.sh:1-221]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [.travis.yml](.travis.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [GUI/MemoryRegionsWidget.py](GUI/MemoryRegionsWidget.py)
- [GUI/MemoryRegionsWidget.ui](GUI/MemoryRegionsWidget.ui)
- [README.md](README.md)

</details>



## Purpose and Scope

The Testing Framework in PINCE provides automated unit and integration testing capabilities for core modules. It validates the functionality of `libpince` components—specifically `debugcore`, `utils`, and `scancore`—by orchestrating interactions with real processes via GDB. The framework is designed to ensure that the low-level debugging and memory manipulation logic remains robust across updates.

For information about the build system and CI/CD automation, see [Build System]() and [CI/CD & Automation]().

## Test Runner Architecture

PINCE uses a custom test runner script, `run_tests.py`, which leverages the Python `unittest` framework while managing the complex lifecycle of a debugged process. Because PINCE is a GDB front-end, most tests require an active "inferior" (target process) to perform memory reads, writes, and breakpoint operations.

### Test Execution Workflow

The following diagram illustrates how `run_tests.py` initializes the environment and executes the test suites.

```mermaid
flowchart TD
    START["run_tests.py Execution"] --> ARGS["Parse Command Line Arguments"]
    ARGS --> CHOICE{"Process Mode?"}
    
    CHOICE -->|"-a flag"| ATTACH["Process Attachment Mode"]
    CHOICE -->|"-c flag"| CREATE["Process Creation Mode"]
    CHOICE -->|"No valid args"| ERROR["Exit with Error"]
    
    ATTACH --> SEARCH["utils.search_processes()"]
    SEARCH --> VALIDATE_ATTACH["debugcore.can_attach()"]
    VALIDATE_ATTACH --> ATTACH_PROC["debugcore.attach()"]
    
    CREATE --> CREATE_PROC["debugcore.create_process()"]
    
    ATTACH_PROC --> RUN_TESTS["Execute Test Suites"]
    CREATE_PROC --> RUN_TESTS
    
    RUN_TESTS --> DEBUGCORE_TESTS["unittest.main(tests.debugcore_tests)"]
    DEBUGCORE_TESTS --> UTILS_TESTS["unittest.main(tests.utils_tests)"]
    UTILS_TESTS --> GUI_TESTS["unittest.main(tests.guiutils_tests)"]
    
    GUI_TESTS --> CLEANUP["debugcore.detach()"]
    CLEANUP --> END["Test Execution Complete"]
```

Sources: [.travis.yml:41](), [CONTRIBUTING.md:12-21]()

### Command Line Interface

The test runner provides a CLI to specify how the target process should be handled:

| Argument | Type | Description | Usage |
|----------|------|-------------|--------|
| `-a` | String | Attach to existing process by name or PID | `-a kmines` |
| `-c` | String | Create new process from executable path | `-c /bin/ls` |
| `-o` | String | Arguments for created process (optional) | `-o="-la"` |
| `-l` | String | LD_PRELOAD path for created process (optional) | `-l /path/to/lib.so` |

The legacy Travis CI configuration utilized the creation mode to test PINCE against the system's `ls` binary: `sudo python3 run_tests.py -c /bin/ls` [.travis.yml:41]().

## Test Module Organization

The testing framework is organized into modules that mirror the structure of the `libpince` library.

### Test Suite Structure

```mermaid
graph TB
    subgraph "Test Runner"
        RUNNER["run_tests.py<br/>Main Test Orchestrator"]
    end
    
    subgraph "Process Management"
        ATTACH_LOGIC["Process Attachment Logic<br/>utils.search_processes()<br/>debugcore.can_attach()"]
        CREATE_LOGIC["Process Creation Logic<br/>debugcore.create_process()"]
        CLEANUP["Cleanup Logic<br/>debugcore.detach()"]
    end
    
    subgraph "Test Modules"
        DEBUGCORE_TESTS["tests.debugcore_tests<br/>Core Debugging Functions"]
        UTILS_TESTS["tests.utils_tests<br/>Utility Function Validation"]
        GUI_TESTS["tests.guiutils_tests<br/>GUI Utility Testing"]
    end
    
    subgraph "Core Dependencies"
        DEBUGCORE["libpince.debugcore<br/>GDB Integration Layer"]
        UTILS["libpince.utils<br/>System Utilities"]
        UNITTEST["unittest Framework<br/>Python Standard Library"]
    end
    
    RUNNER --> ATTACH_LOGIC
    RUNNER --> CREATE_LOGIC
    RUNNER --> DEBUGCORE_TESTS
    RUNNER --> UTILS_TESTS
    RUNNER --> GUI_TESTS
    RUNNER --> CLEANUP
    
    DEBUGCORE_TESTS --> DEBUGCORE
    UTILS_TESTS --> UTILS
    GUI_TESTS --> UNITTEST
    
    ATTACH_LOGIC --> DEBUGCORE
    CREATE_LOGIC --> DEBUGCORE
    CLEANUP --> DEBUGCORE
```

Sources: [CONTRIBUTING.md:12-21](), [.travis.yml:41]()

### Test Coverage Areas

1.  **`debugcore_tests`**: Validates the GDB communication layer. It ensures that commands sent via `pygdbmi` or `pexpect` are correctly parsed by the regexes in `libpince/regexes.py` [CONTRIBUTING.md:17-17](). It covers breakpoint setting, stepping, and register modification.
2.  **`utils_tests`**: Focuses on the helper functions in `libpince/utils.py` [CONTRIBUTING.md:15-15](). This includes parsing GDB expressions, process querying, and file creation logic.
3.  **`guiutils_tests`**: Tests non-visual logic within the GUI utility modules. While PINCE.py contains significant GUI logic [CONTRIBUTING.md:2-2](), these tests focus on data formatting and state management within `GUI/Utils`.

## Legacy CI Configuration

PINCE previously utilized Travis CI for automated testing. The configuration defined in `.travis.yml` provides a blueprint for the environment required to run PINCE tests:

*   **Environment Setup**: Requires Python 3.5+ and a modern GCC/G++ toolchain [.travis.yml:17-23]().
*   **Dependencies**: Installation of `pexpect`, `distorm3`, and `pygdbmi` is mandatory for the test runner to communicate with GDB [.travis.yml:37-37]().
*   **GDB Installation**: A custom script `install_gdb.sh` is used to ensure a compatible GDB version is present [.travis.yml:25-25]().
*   **Privileges**: Tests must be run with `sudo` because attaching to processes and manipulating memory requires `CAP_SYS_PTRACE` [.travis.yml:41-41]().

## Testing Best Practices

Developers contributing to PINCE are expected to follow these guidelines:

*   **Syntax Checking**: Before submitting code, run `python -m compileall -q .` to ensure no syntax errors exist [CONTRIBUTING.md:49-49]().
*   **Documentation**: New functions in `libpince` must include Google-style docstrings and type hints [CONTRIBUTING.md:89-90]().
*   **Code Style**: All Python code (except auto-generated UI files) must be formatted with `Black` (120 character line limit) [CONTRIBUTING.md:52-55]().
*   **Refactoring**: When adding new GUI features, follow the Form/Logic/Helper pattern (e.g., `GUI/Widgets/ManageScanRegions`) to keep `PINCE.py` manageable [CONTRIBUTING.md:23-37]().

Sources: [CONTRIBUTING.md:49-92](), [.travis.yml:16-41]()

---

# Page: CI/CD & Automation

# CI/CD & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/build_docs.yml](.github/workflows/build_docs.yml)
- [.github/workflows/release_appimage.yml](.github/workflows/release_appimage.yml)
- [.vscode/launch.json](.vscode/launch.json)
- [docs/Makefile](docs/Makefile)
- [docs/build_html.sh](docs/build_html.sh)
- [docs/install_sphinx.sh](docs/install_sphinx.sh)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/libpince.rst](docs/source/libpince.rst)

</details>



This document covers PINCE's continuous integration and deployment automation, implemented through GitHub Actions workflows. The CI/CD system handles automated documentation deployment to GitHub Pages and AppImage package releases triggered by version tags.

For information about local build scripts and compilation processes, see [Build System](5.1). For testing automation, see [Testing Framework](5.2).

## GitHub Actions Workflow Overview

PINCE uses two primary GitHub Actions workflows to automate release processes:

```mermaid
graph TB
    subgraph "Trigger_Events"
        TAG_PUSH["Git Tag Push<br/>v*.* or v*.*.*"]
        MANUAL_DISPATCH["Manual Workflow Dispatch<br/>workflow_dispatch"]
    end
    
    subgraph "GitHub_Actions_Workflows"
        BUILD_DOCS["build_docs.yml<br/>Documentation Deployment"]
        RELEASE_AI["release_appimage.yml<br/>AppImage Release"]
    end
    
    subgraph "Build_Environment"
        UBUNTU_LATEST["ubuntu-latest<br/>Documentation Build"]
        UBUNTU_2204["ubuntu-22.04<br/>AppImage Build"]
    end
    
    subgraph "External_Services"
        GH_PAGES["GitHub Pages<br/>Documentation Site"]
        GH_RELEASES["GitHub Releases<br/>Binary Distribution"]
    end
    
    subgraph "Build_Scripts"
        SPHINX_INSTALL["docs/install_sphinx.sh"]
        BUILD_HTML["docs/build_html.sh"]
        PACKAGE_SH["ci/package.sh"]
    end
    
    TAG_PUSH --> BUILD_DOCS
    TAG_PUSH --> RELEASE_AI
    MANUAL_DISPATCH --> BUILD_DOCS
    
    BUILD_DOCS --> UBUNTU_LATEST
    RELEASE_AI --> UBUNTU_2204
    
    BUILD_DOCS --> SPHINX_INSTALL
    BUILD_DOCS --> BUILD_HTML
    RELEASE_AI --> PACKAGE_SH
    
    BUILD_DOCS --> GH_PAGES
    RELEASE_AI --> GH_RELEASES
```

Sources: [.github/workflows/build_docs.yml:1-49](), [.github/workflows/release_appimage.yml:1-26]()

## Documentation Deployment Workflow

The `build_docs.yml` workflow automates Sphinx documentation building and deployment to GitHub Pages.

### Workflow Configuration

| Trigger | Condition |
|---------|-----------|
| Tag Push | `v*.*` or `v*.*.*` patterns [.github/workflows/build_docs.yml:5-7]() |
| Manual Dispatch | `workflow_dispatch` event [.github/workflows/build_docs.yml:8]() |
| Runner | `ubuntu-latest` [.github/workflows/build_docs.yml:12]() |

### Build Process Flow

```mermaid
graph TD
    subgraph "Environment_Setup"
        CHECKOUT["actions/checkout@v3<br/>Repository Checkout"]
        PYTHON_SETUP["actions/setup-python@v3<br/>Python 3.12"]
        SYS_DEPS["System Dependencies<br/>libegl1, libgirepository1.0-dev, libcairo2-dev"]
    end
    
    subgraph "Python_Environment"
        VENV_CREATE["python3 -m venv .venv<br/>Virtual Environment Creation"]
        PIP_UPGRADE["pip3 install --upgrade pip"]
        REQUIREMENTS["pip3 install -r requirements.txt"]
    end
    
    subgraph "Documentation_Build"
        SPHINX_INSTALL["docs/install_sphinx.sh<br/>Sphinx Installation"]
        BUILD_HTML["docs/build_html.sh<br/>HTML Generation"]
        BUILD_OUTPUT["docs/build/html<br/>Generated Documentation"]
    end
    
    subgraph "Deployment"
        GH_PAGES_ACTION["peaceiris/actions-gh-pages@v4<br/>GitHub Pages Deployment"]
        GH_PAGES_SITE["gh-pages Branch<br/>Published Documentation"]
    end
    
    CHECKOUT --> PYTHON_SETUP
    PYTHON_SETUP --> SYS_DEPS
    SYS_DEPS --> VENV_CREATE
    VENV_CREATE --> PIP_UPGRADE
    PIP_UPGRADE --> REQUIREMENTS
    REQUIREMENTS --> SPHINX_INSTALL
    SPHINX_INSTALL --> BUILD_HTML
    BUILD_HTML --> BUILD_OUTPUT
    BUILD_OUTPUT --> GH_PAGES_ACTION
    GH_PAGES_ACTION --> GH_PAGES_SITE
```

### Key Workflow Steps

The documentation workflow executes the following sequence:

1. **Environment Preparation** [.github/workflows/build_docs.yml:15-21]()
   - Checks out repository using `actions/checkout@v3`.
   - Sets up Python 3.12 environment.

2. **Dependency Installation** [.github/workflows/build_docs.yml:23-29]()
   - Installs system packages: `libegl1`, `libgirepository1.0-dev`, `libcairo2-dev`.
   - Creates virtual environment at `.venv`.
   - Installs Python requirements from `requirements.txt`.

3. **Sphinx Setup** [.github/workflows/build_docs.yml:31-34]()
   - Executes `docs/install_sphinx.sh` script.
   - This script activates the virtual environment and installs `sphinx` and `sphinx-autodoc-typehints` [docs/install_sphinx.sh:5-14]().

4. **Documentation Build** [.github/workflows/build_docs.yml:36-39]()
   - Runs `docs/build_html.sh` script.
   - The script performs `make clean` and `make html` [docs/build_html.sh:13-14]().
   - Generates HTML documentation in `docs/build/html` using the project `Makefile` [docs/Makefile:1-21]().

5. **GitHub Pages Deployment** [.github/workflows/build_docs.yml:41-48]()
   - Uses `peaceiris/actions-gh-pages@v4` action.
   - Publishes the contents of `./docs/build/html` to the `gh-pages` branch.

Sources: [.github/workflows/build_docs.yml:1-49](), [docs/install_sphinx.sh:1-15](), [docs/build_html.sh:1-15](), [docs/Makefile:1-21]()

## AppImage Release Workflow

The `release_appimage.yml` workflow builds portable AppImage packages and publishes them to GitHub Releases when a version tag is pushed.

### Workflow Configuration

| Parameter | Value |
|-----------|-------|
| Trigger | Tag push with `v*.*` or `v*.*.*` pattern [.github/workflows/release_appimage.yml:5-7]() |
| Runner | `ubuntu-22.04` [.github/workflows/release_appimage.yml:11]() |
| Architecture | `x86_64` [.github/workflows/release_appimage.yml:19]() |

### Build Dependencies

The workflow installs the following system packages [.github/workflows/release_appimage.yml:16]():

- `libfuse2`: FUSE support for AppImage.
- `libmpc-dev`, `libmpfr-dev`, `gmpc-dev`: Mathematical libraries for dependencies.
- `appstream`: Application metadata handling.
- `qt6-l10n-tools`: Tools for processing translations.
- `libcairo2-dev`: Graphics library.
- `patchelf`: ELF binary patching utility.

### Build and Release Process

```mermaid
graph LR
    subgraph "Build_Environment"
        CHECKOUT_V4["actions/checkout@v4<br/>Source Code"]
        DEPS_INSTALL["sudo apt install ...<br/>AppImage Build Tools"]
        ARCH_SET["export ARCH=x86_64<br/>Architecture Target"]
    end
    
    subgraph "AppImage_Creation"
        PACKAGE_SCRIPT["./ci/package.sh<br/>AppImage Build Script"]
        APPIMAGE_OUTPUT["ci/PINCE-x86_64.AppImage<br/>Portable Binary"]
    end
    
    subgraph "Release_Publication"
        GH_RELEASE["softprops/action-gh-release@v2<br/>GitHub Release"]
        RELEASE_ASSET["GitHub Releases<br/>Public Download"]
    end
    
    CHECKOUT_V4 --> DEPS_INSTALL
    DEPS_INSTALL --> ARCH_SET
    ARCH_SET --> PACKAGE_SCRIPT
    PACKAGE_SCRIPT --> APPIMAGE_OUTPUT
    APPIMAGE_OUTPUT --> GH_RELEASE
    GH_RELEASE --> RELEASE_ASSET
```

The workflow performs these operations:

1. **Repository Checkout**: Uses `actions/checkout@v4` [.github/workflows/release_appimage.yml:13-14]().
2. **Build Environment Setup**: Installs required system packages and sets the `ARCH` variable to `x86_64` [.github/workflows/release_appimage.yml:16-19]().
3. **AppImage Build**: Executes `./ci/package.sh` to bundle the application [.github/workflows/release_appimage.yml:20]().
4. **Release Publication**: Uses `softprops/action-gh-release@v2` to upload `ci/PINCE-x86_64.AppImage` to the GitHub Release page, marking it as the latest release [.github/workflows/release_appimage.yml:21-25]().

Sources: [.github/workflows/release_appimage.yml:1-26]()

## Integration with Documentation Tools

The CI/CD pipeline relies on Sphinx for generating technical documentation from source files and manual pages.

### Documentation Source Structure

The documentation is organized in the `docs/source/` directory:
- `index.rst`: The master document file [.docs/source/index.rst:1-20]().
- `libpince.rst`: Uses `automodule` directives to pull documentation directly from `libpince` source code, including `debugcore`, `regexes`, `typedefs`, and `utils` [.docs/source/libpince.rst:1-46]().

### Build Scripts

The documentation build process is abstracted into two scripts:
- `install_sphinx.sh`: Checks for a virtual environment at `../.venv/bin/activate` before installing Sphinx [.docs/install_sphinx.sh:5-11]().
- `build_html.sh`: Triggers the Sphinx build process via `make html` [.docs/build_html.sh:14]().

Sources: [docs/source/index.rst:1-20](), [docs/source/libpince.rst:1-46](), [docs/install_sphinx.sh:1-15](), [docs/build_html.sh:1-15]()

## Issue Automation

PINCE uses GitHub Issue Templates to standardize bug reports and feature requests, ensuring contributors provide necessary technical context.

### Bug Report Template
The `bug_report.yml` template requires users to provide:
- Steps to reproduce (e.g., launching with `sh PINCE.sh` or attaching to a process) [.github/ISSUE_TEMPLATE/bug_report.yml:33-44]().
- Build type (AppImage vs Local dev) [.github/ISSUE_TEMPLATE/bug_report.yml:73-83]().
- Target application type (Native vs WINE/Proton) [.github/ISSUE_TEMPLATE/bug_report.yml:85-95]().
- Terminal logs or `/var/log/pince.log` [.github/ISSUE_TEMPLATE/bug_report.yml:97-103]().

### Feature Request Template
The `feature_request.yml` template focuses on:
- Use cases and motivation [.github/ISSUE_TEMPLATE/feature_request.yml:31-40]().
- References to similar features in tools like Cheat Engine or x64dbg [.github/ISSUE_TEMPLATE/feature_request.yml:41-47]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-109](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-47](), [.github/ISSUE_TEMPLATE/config.yml:1-12]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/ui_to_py.sh](GUI/ui_to_py.sh)
- [compile_ts.sh](compile_ts.sh)
- [fix_ts.py](fix_ts.py)
- [i18n/ts/it_IT.ts](i18n/ts/it_IT.ts)
- [i18n/ts/zh_CN.ts](i18n/ts/zh_CN.ts)
- [tr/tr.py](tr/tr.py)

</details>



## Purpose and Scope

This document covers PINCE's internationalization (i18n) system, which provides multi-language support for the application's user interface. The system enables translation of GUI elements, dialog boxes, menu items, and user-facing messages into multiple languages using Qt's built-in translation framework integrated with PyQt6.

For information about GUI development patterns and widget creation, see [GUI Development](5.5). For details about the build system that compiles translation files, see [Build System](5.1).

## Translation System Architecture

PINCE's internationalization system is built on Qt's translation framework and integrates with the PyQt6 GUI layer. The system provides a centralized approach to managing translatable strings and supports runtime language switching.

### Core I18N Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        MAIN["PINCE.py<br/>Main Application"]
        GUI["PyQt6 GUI Components<br/>Dialogs, Widgets, Windows"]
    end
    
    subgraph "Translation Layer"
        TR_PY["tr/tr.py<br/>Translation Constants Module"]
        LOCALE["get_locale()<br/>System Locale Detection"]
        TRANS_CONST["TranslationConstants<br/>Centralized String Management"]
    end
    
    subgraph "Build & Maintenance Tools"
        COMPILE_TS["compile_ts.sh<br/>Workflow Orchestrator"]
        FIX_TS["fix_ts.py<br/>Git History Sanitizer"]
        PYLUPDATE["pylupdate6<br/>String Extractor"]
    end
    
    subgraph "Qt Translation Files"
        TS_FILES["*.ts Files<br/>Translation Source"]
        QM_FILES["*.qm Files<br/>Compiled Binary"]
    end
    
    MAIN --> GUI
    GUI --> TR_PY
    TR_PY --> LOCALE
    TR_PY --> TRANS_CONST
    
    COMPILE_TS --> PYLUPDATE
    PYLUPDATE --> TS_FILES
    COMPILE_TS --> FIX_TS
    FIX_TS --> TS_FILES
    
    TS_FILES --> QM_FILES
    QM_FILES --> GUI
```

Sources: [tr/tr.py:1-41](), [compile_ts.sh:1-40](), [fix_ts.py:1-29]()

### Translation File Structure

The translation system uses Qt's standard `.ts` (Translation Source) format for managing translations. These XML-based files contain source strings extracted from the codebase and their corresponding translations.

```mermaid
graph LR
    subgraph "Translation Unit (message)"
        CONTEXT["context<br/>Class or UI File Name"]
        LOCATION["location<br/>filename & line"]
        SOURCE["source<br/>English Original"]
        TRANSLATION["translation<br/>Localized Text"]
    end
    
    CONTEXT --> LOCATION
    LOCATION --> SOURCE
    SOURCE --> TRANSLATION
    
    subgraph "Code Entity Mapping"
        UI_FILE["*.ui Files<br/>GUI/AddAddressManuallyDialog.ui"]
        TR_CONST["tr/tr.py<br/>TranslationConstants Class"]
    end
    
    UI_FILE -.-> CONTEXT
    TR_CONST -.-> CONTEXT
```

Sources: [i18n/ts/zh_CN.ts:4-72](), [i18n/ts/it_IT.ts:4-72](), [fix_ts.py:13-15]()

## Language Support and Configuration

### Supported Languages

PINCE currently supports multiple languages defined in an `OrderedDict` within the translation module. This dictionary maps locale codes to their native language names.

| Language | Code | Status | File |
|----------|------|--------|------|
| English | en_US | Default/Source | Built-in |
| Italian | it_IT | Partial | `i18n/ts/it_IT.ts` |
| Chinese (Simplified) | zh_CN | Complete | `i18n/ts/zh_CN.ts` |

Sources: [tr/tr.py:4]()

### Locale Detection

The system automatically detects the user's system locale using `QLocale.system().name()`. If the detected locale is not in the supported `language_list`, it defaults to `en_US`.

Sources: [tr/tr.py:7-9]()

## Translation Constants System

### TranslationConstants Class

PINCE uses a centralized approach to manage translatable strings through the `TranslationConstants` class. This class inherits from `QObject` to leverage Qt's translation capabilities.

The `translate()` static method is responsible for performing the actual translation at runtime. It iterates through all class attributes, identifying string values that aren't internal (don't start with `__`), and replaces them with their translated versions using `TranslationConstants.tr(value)`.

Sources: [tr/tr.py:35-40]()

### String Macros and Contexts

The system utilizes specific Qt macros to mark strings for extraction without translating them immediately:
*   `QT_TR_NOOP`: Used for strings within the `TranslationConstants` class context.
*   `QT_TRANSLATE_NOOP`: Used for strings that belong to a specific context, such as `QPlatformTheme` for standard dialog buttons (OK, Cancel, Yes, No).

Sources: [tr/tr.py:15-32](), [tr/tr.py:42-57]()

## Build Workflow and Maintenance

### Translation Compilation (compile_ts.sh)

The `compile_ts.sh` script automates the translation update process. It performs the following steps:
1.  Activates the Python virtual environment.
2.  Retrieves a list of supported locales from the system to validate `.ts` filenames.
3.  Runs `pylupdate6` to extract strings from all `.ui` files in `GUI/` and the `tr/tr.py` constants file.
4.  Invokes `fix_ts.py` for each updated translation file.

Sources: [compile_ts.sh:5-28]()

### Git History Optimization (fix_ts.py)

To prevent noisy git diffs caused by line number changes in source files, PINCE uses `fix_ts.py`. This script processes `.ts` files to:
1.  **Set Locale**: Ensures the `language` attribute in the XML root matches the filename.
2.  **Strip Line Info**: Finds all `<location>` tags and sets the `line` attribute to `"0"`. This ensures that moving a string a few lines up or down in a `.ui` or `.py` file doesn't trigger a change in the translation source file.
3.  **Preserve Declarations**: Maintains the specific XML and DOCTYPE declarations required by Qt tools.

Sources: [fix_ts.py:9-25]()

## Development Integration

### Adding New Translatable Strings

When adding new user-facing text, developers should follow these patterns:

**1. Static Constants**:
Add the string to `tr/tr.py` inside `TranslationConstants` using `QT_TR_NOOP`.
```python
NEW_ACTION = QT_TR_NOOP("My New Action")
```
Sources: [tr/tr.py:42-108]()

**2. UI Files**:
Strings added via Qt Designer in `.ui` files are automatically handled. The `compile_ts.sh` script scans `GUI/*.ui` and `GUI/Widgets/*/Form/*.ui` to find these strings.
Sources: [compile_ts.sh:27](), [GUI/ui_to_py.sh:13]()

### Handling Placeholders

Translations often include placeholders (e.g., `{}`) for dynamic data. Translators are instructed to keep these placeholders and relevant file extensions (like `*.pct` or `*.so`) intact within the translated string.

Sources: [tr/tr.py:87-92](), [tr/tr.py:110-117]()

---

# Page: GUI Development

# GUI Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GUI/Labels/FlagRegisterLabel.py](GUI/Labels/FlagRegisterLabel.py)
- [GUI/Labels/RegisterLabel.py](GUI/Labels/RegisterLabel.py)
- [GUI/States/states.py](GUI/States/states.py)
- [GUI/Utils/__init__.py](GUI/Utils/__init__.py)
- [GUI/Utils/guitypedefs.py](GUI/Utils/guitypedefs.py)
- [GUI/Utils/guiutils.py](GUI/Utils/guiutils.py)
- [GUI/Utils/keyboard_hack.py](GUI/Utils/keyboard_hack.py)
- [GUI/Utils/utilwidgets.py](GUI/Utils/utilwidgets.py)
- [GUI/Widgets/Bookmark/Form/BookmarkWidget.ui](GUI/Widgets/Bookmark/Form/BookmarkWidget.ui)
- [GUI/Widgets/SessionNotes/Form/SessionNotes.ui](GUI/Widgets/SessionNotes/Form/SessionNotes.ui)
- [GUI/Widgets/SessionNotes/SessionNotes.py](GUI/Widgets/SessionNotes/SessionNotes.py)

</details>



This page provides technical guidance for developers working on PINCE's PyQt6-based graphical user interface. It covers GUI development patterns, the modular widget structure, shared utilities, global state management, and specialized keyboard handling.

## GUI Architecture Overview

PINCE follows a modular GUI architecture centered around PyQt6. Most complex widgets are organized into a directory structure that separates the visual definition from the logic.

### Form/Logic/Helper Pattern
Complex widgets in PINCE (e.g., `SessionNotesWidget`, `BookmarkWidget`) typically follow this structure:
1.  **Form**: A `.ui` file created in Qt Designer, compiled into a Python class (e.g., `Ui_SessionNotes`) [GUI/Widgets/SessionNotes/Form/SessionNotes.ui:1-41]().
2.  **Logic**: A Python class that inherits from both `QWidget` and the compiled Form class to implement behavior [GUI/Widgets/SessionNotes/SessionNotes.py:7-10]().
3.  **Utils/Helpers**: Shared logic residing in `guiutils.py` or specialized widget classes like `utilwidgets.py`.

### Code Entity Relationship Diagram
This diagram bridges the conceptual "Widget" space with the specific code entities used to implement them.

```mermaid
graph TD
    subgraph "Logic & Implementation"
        SNW["SessionNotesWidget (Logic)"]
        BW["BookmarkWidget (Logic)"]
        RL["QRegisterLabel (Custom Widget)"]
        FRL["QFlagRegisterLabel (Custom Widget)"]
    end

    subgraph "Generated UI (Forms)"
        SNF["Ui_SessionNotes (Form)"]
        BF["Ui_BookmarkWidget (Form)"]
    end

    subgraph "Shared Infrastructure"
        GU["guiutils.py (Shared Functions)"]
        GTD["guitypedefs.py (Signals/Threads)"]
        ST["states.py (Global State)"]
    end

    SNW -- inherits --> SNF
    BW -- inherits --> BF
    SNW -- uses --> ST
    RL -- uses --> GU
    FRL -- uses --> GU
    ST -- instances --> GTD
```
**Sources:** [GUI/Widgets/SessionNotes/SessionNotes.py:1-15](), [GUI/Labels/RegisterLabel.py:26-28](), [GUI/States/states.py:1-10](), [GUI/Utils/guitypedefs.py:1-33]()

## Global State and Signals (`states.py`)

PINCE maintains a global state module to facilitate communication between disparate GUI components without tight coupling.

*   **Signals**: Provides global access to `process_signals`, `setting_signals`, and `session_signals` [GUI/States/states.py:4-6]().
*   **Threading**: Manages a global `QThreadPool` (limited to 10 threads) for background tasks and a persistent `status_thread` to monitor the inferior process [GUI/States/states.py:8-13]().
*   **Caching**: Contains `exp_cache`, a dictionary used to cache GDB expression evaluations to minimize expensive IPC calls during UI updates [GUI/States/states.py:21]().
*   **Hotkeys**: Holds the global `hotkeys` instance for application-wide keyboard shortcuts [GUI/States/states.py:26]().

**Sources:** [GUI/States/states.py:1-41]()

## Shared Utilities (`guiutils.py`)

The `guiutils.py` module contains critical helpers for widget manipulation and data flow.

### Core Utility Functions
| Function | Description | Source |
| :--- | :--- | :--- |
| `center_to_parent` | Centers a dialog relative to its parent widget. | [GUI/Utils/guiutils.py:66-74]() |
| `fill_value_combobox` | Populates a `QComboBox` with PINCE supported data types (Int32, Float, etc.). | [GUI/Utils/guiutils.py:99-109]() |
| `get_current_row` | Safely retrieves the selected row index, returning -1 if unselected. | [GUI/Utils/guiutils.py:147-170]() |
| `search_parents_by_function` | Recursively searches up the widget tree for a parent implementing a specific method. | [GUI/Utils/guiutils.py:222-235]() |

### Input Validation
PINCE uses a `validator_map` to enforce strict input formats for memory addresses and values:
*   `int_hex`: Validates hexadecimal input using `regexes.hex_number_gui`.
*   `bytearray`: Validates space-separated hex bytes for memory searching.
*   `float`: Validates floating-point numbers.

**Sources:** [GUI/Utils/guiutils.py:39-45](), [GUI/Utils/guiutils.py:66-170]()

## Multi-threading and Workers (`guitypedefs.py`)

To keep the GUI responsive, PINCE uses specialized `QThread` and `QRunnable` subclasses.

### Threading Data Flow
The following diagram illustrates how background status checks communicate with the GUI.

```mermaid
sequenceDiagram
    participant GDB as "GDB/Inferior"
    participant T as "CheckInferiorStatus (QThread)"
    participant S as "states.status_thread"
    participant UI as "GUI Widgets"

    GDB->>T: Changes status (Stopped/Running)
    T->>T: wait() on status_changed_condition
    T->>S: process_stopped.emit()
    S->>UI: Update Register Labels / Disassembly
```
**Sources:** [GUI/Utils/guitypedefs.py:98-110](), [GUI/States/states.py:8-9]()

### Key Worker Classes
*   **`Worker`**: A standard `QRunnable` for one-off background tasks [GUI/Utils/guitypedefs.py:34-45]().
*   **`AwaitAsyncOutput`**: Monitors the GDB async output queue and emits signals when new data arrives [GUI/Utils/guitypedefs.py:64-84]().
*   **`CheckInferiorStatus`**: Monitors `debugcore.inferior_status` and notifies the UI when the process stops or resumes [GUI/Utils/guitypedefs.py:98-110]().

## Custom Interactive Labels

PINCE extends `QLabel` to create interactive register and flag displays.

### `QRegisterLabel` and `QFlagRegisterLabel`
These widgets handle user interaction for CPU registers:
*   **Value Tracking**: `set_value()` compares the new value with the old; if they differ, the text color changes to red to highlight the change [GUI/Labels/RegisterLabel.py:30-37]().
*   **Editing**: Double-clicking triggers an `InputDialog` or `ComboBoxDialog`. If the process is stopped, it updates the register via `debugcore.set_convenience_variable` [GUI/Labels/RegisterLabel.py:43-62]().
*   **Context Menus**: Provides "Show in Hex View" and "Show in Disassembler" by resolving the register's address [GUI/Labels/RegisterLabel.py:64-83]().

**Sources:** [GUI/Labels/RegisterLabel.py:26-83](), [GUI/Labels/FlagRegisterLabel.py:26-63]()

## Keyboard Handling and Hacks

PINCE uses the `keyboard` library for global hotkeys but requires a "hack" to handle specific key combinations.

*   **`keyboard_hack.py`**: Overwrites the default `keyboard.parse_hotkey` to fix issues with literal `+` characters in hotkey strings (e.g., "Ctrl++") [GUI/Utils/keyboard_hack.py:10-43]().
*   **`Hotkey` Class**: Wraps the registration logic, allowing hotkeys to be changed dynamically at runtime while maintaining a reference to the `keyboard` handle [GUI/Utils/guitypedefs.py:112-146]().
*   **`Hotkeys` Container**: A centralized class in `guitypedefs.py` that defines all default application hotkeys (e.g., F1 for Pause, F2 for Break) [GUI/Utils/guitypedefs.py:148-166]().

**Sources:** [GUI/Utils/keyboard_hack.py:1-43](), [GUI/Utils/guitypedefs.py:112-172](), [GUI/Utils/__init__.py:1-5]()

---

# Page: Legal & Attribution

# Legal & Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [AUTHORS](AUTHORS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [COPYING](COPYING)
- [COPYING.CC-BY](COPYING.CC-BY)
- [README.md](README.md)
- [THANKS](THANKS)

</details>



This document covers the licensing information, copyright notices, contributor acknowledgments, and legal requirements for the PINCE project. It provides essential legal information for users, contributors, and distributors of PINCE software.

For information about development workflows and contribution guidelines, see [Development](#5).

## Main License

PINCE is licensed under the **GNU General Public License version 3 (GPL v3)** or any later version [COPYING:1-4](). This is a copyleft free software license that guarantees users the freedom to use, study, modify, and distribute the software [COPYING:18-25]().

### License Terms

The GPL v3 license grants the following freedoms:
- **Freedom to run** the program for any purpose [COPYING:28-29]()
- **Freedom to study** how the program works and change it [COPYING:30-31]()
- **Freedom to redistribute** copies to help others [COPYING:31-31]()
- **Freedom to distribute** copies of modified versions [COPYING:32-33]()

### Key Obligations

Users who distribute PINCE must:
- Provide the complete source code [COPYING:39-41]()
- Include the GPL v3 license text [COPYING:41-43]()
- Preserve all copyright notices [COPYING:46-47]()
- Make any modifications available under GPL v3 [COPYING:33-33]()

## Licensing Structure

The PINCE project consists of a core application and several integrated third-party components with distinct licensing requirements.

### License Entity Mapping

```mermaid
graph TB
    subgraph "PINCE Core Application [GPL v3+]"
        MAIN_CODE["PINCE.py<br/>libpince/ (debugcore.py, scancore.py)<br/>GUI/Widgets/"]
        GDB_EXT["libpince/gdb_python_scripts/ (gdbextensions.py, gdbutils.py)"]
    end
    
    subgraph "Media Assets [CC-BY 3.0]"
        SILK_ICONS["Silk Icons<br/>media/icons/"]
        LOGO["Logo Assets<br/>media/logo/ozgurozbek"]
    end
    
    subgraph "External Submodules/Engines"
        LIBSCAN["libmemscan<br/>Git Submodule"]
        PTRSCAN["PointerSearcher-X<br/>Integrated Engine"]
        KEYSTONE["Keystone Engine<br/>Assembler Backend"]
    end
    
    MAIN_CODE --- COPYING["COPYING file"]
    GDB_EXT --- COPYING
    SILK_ICONS --- CC_BY["COPYING.CC-BY file"]
    LOGO --- CC_BY
    LIBSCAN --- SUBMODULE[".gitmodules"]
```

**Sources:** [COPYING:1-4](), [COPYING.CC-BY:1-11](), [AUTHORS:1-12](), [README.md:20-21](), [.gitmodules:1-5](), [CONTRIBUTING.md:2-21]()

## Copyright Holders

### Primary Contributors

The main copyright holders for PINCE are listed in the project's metadata:

| Contributor | Years | Email | Primary Role |
|-------------|--------|--------|--------------|
| Korcan Karaokçu | 2016-2020 | korcankaraokcu@gmail.com | Lead Developer [AUTHORS:1]() |
| Çağrı Ulaş | 2016-2020 | cagriulas@gmail.com | Core Developer [AUTHORS:2]() |
| Jakob Kreuze | 2016-2020 | jakob@memeware.net | Core Developer [AUTHORS:3]() |

### Additional Contributors

| Contributor | Year | Contact | Contribution |
|-------------|------|---------|-------------|
| Viktor Horsmanheimo | 2020 | github.com/vikke1234 | Code Contributions [AUTHORS:4]() |
| user202729 | 2018 | - | Code Contributions [AUTHORS:5]() |
| Özgür Özbek | 2018 | ozgurozbek1@yandex.com | Logo Design [AUTHORS:6]() |

**Sources:** [AUTHORS:1-6]()

## Contributors and Acknowledgments

### Community Acknowledgments

The following individuals have contributed code, bug reports, or other assistance to the project:

| Name | Contact | Contribution Type |
|------|---------|------------------|
| Sebastian Parschauer | s.parschauer@gmx.de | Development Support [THANKS:1]() |
| Andrea Stacchiotti | github.com/12345ieee | Code Contributions [THANKS:2]() |
| XutaxKamay | github.com/XutaxKamay | Code Contributions [THANKS:3]() |
| Salih Marangoz | salihmarangoz.github@gmail.com | Development Support [THANKS:4]() |
| Hjalte Skjold Hørsdal | hjaltello@gmail.com | Testing & Feedback [THANKS:5]() |
| Juuso Lapinlampi | wub@partyvan.eu | Localization [THANKS:6]() |
| Özcan Esen | ozcanesen@gmail.com | Development Support [THANKS:7]() |

**Sources:** [THANKS:1-8]()

## Third-Party Assets

### Silk Icons

The application uses Silk Icons by Mark James, licensed under Creative Commons Attribution 3.0 Unported License [AUTHORS:10-11]().

- **Copyright:** Mark James 2005, 2006 [AUTHORS:8]()
- **Source:** http://www.famfamfam.com [AUTHORS:8]()
- **Location:** `media/icons/` [AUTHORS:8]()
- **License:** CC-BY 3.0 [AUTHORS:10-11]()

### Attribution Requirements for Silk Icons

When distributing PINCE, the CC-BY 3.0 license requires:
- Provide attribution to Mark James [COPYING.CC-BY:125-130]()
- Include a copy of the license or a URI for it [COPYING.CC-BY:132-135]()
- Keep intact all notices that refer to the license [COPYING.CC-BY:136-138]()

## Legal Attribution Flow

The following diagram maps natural language legal entities to their representation in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        GPL_V3["GPL v3 License"]
        CC_BY_3["CC-BY 3.0 License"]
        AUTHORS_LIST["Project Authors"]
        THANKS_LIST["Community Credits"]
    end

    subgraph "Code Entity Space"
        COPYING_FILE["/COPYING"]
        CC_BY_FILE["/COPYING.CC-BY"]
        AUTHORS_FILE["/AUTHORS"]
        THANKS_FILE["/THANKS"]
        LICENSE_HINT["README.md [Disclaimer]"]
    end

    GPL_V3 -.-> COPYING_FILE
    CC_BY_3 -.-> CC_BY_FILE
    AUTHORS_LIST -.-> AUTHORS_FILE
    THANKS_LIST -.-> THANKS_FILE
    GPL_V3 -.-> LICENSE_HINT
```

**Sources:** [COPYING:1-12](), [COPYING.CC-BY:1-11](), [AUTHORS:1-12](), [THANKS:1-8](), [README.md:10-13]()

## Legal Obligations

### For Users

Users are responsible for their own actions when using PINCE [README.md:12](). PINCE does not take responsibility for damage caused by users [README.md:12]().

### For Distributors

Those who distribute PINCE must:

1. **Include Source Code**
   - Provide the "Corresponding Source" as defined by the GPL [COPYING:139-148]().
   - This includes all scripts to control activities such as installation and execution [COPYING:141-143]().

2. **License Compliance**
   - Include a copy of the GPL v3 license text ([COPYING]()).
   - Include a copy of the CC-BY 3.0 license for assets ([COPYING.CC-BY]()) [AUTHORS:11]().
   - Preserve all copyright notices from [AUTHORS]().

3. **Attribution Requirements**
   - Credit all contributors listed in [AUTHORS]() and [THANKS]().
   - Provide attribution for Silk Icons in `media/icons/` [AUTHORS:8]().

### AI Contribution Policy

Using AI tools for development is permitted under strict conditions:
- Contributors must fully understand all submitted code [CONTRIBUTING.md:40]().
- Contributors claim full responsibility/ownership of AI-generated content [CONTRIBUTING.md:40]().
- **Disclosure is mandatory** regarding the extent of AI intervention [CONTRIBUTING.md:42]().
- AI agents are prohibited from repository interactions (PR discussions, etc.) [CONTRIBUTING.md:44]().

## License File Locations

| License | File Path | Applies To |
|---------|-----------|------------|
| GPL v3 | [COPYING]() | Core PINCE application and logic |
| CC-BY 3.0 | [COPYING.CC-BY]() | Silk Icons and logo assets |

## Warranty Disclaimer

PINCE is provided "as is" without warranty of any kind. The GPL v3 license includes explicit warranty disclaimers:

- **Section 15:** No warranty for the program to the extent permitted by law [COPYING:594-603]().
- **Section 16:** No liability for damages unless required by law or agreed to in writing [COPYING:605-615]().

**Sources:** [COPYING:594-615](), [README.md:12]()

---

# Page: Glossary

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