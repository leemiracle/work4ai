# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/api-handlers.md](doc/api-handlers.md)
- [doc/gdb-examples.md](doc/gdb-examples.md)
- [doc/gdb.md](doc/gdb.md)
- [speakeasy/binemu.py](speakeasy/binemu.py)
- [speakeasy/cli.py](speakeasy/cli.py)
- [speakeasy/speakeasy.py](speakeasy/speakeasy.py)
- [speakeasy/version.py](speakeasy/version.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the **Speakeasy** malware emulation framework. Speakeasy is a Windows emulation platform designed to execute and analyze malicious binaries (PE files and shellcode) in an instrumented sandbox environment without the overhead of a full Virtual Machine. It leverages the **Unicorn Engine** for CPU emulation and provides a modeled Windows runtime.

For detailed information about specific subsystems, see:
- **Key Features and Capabilities**: [Key Features and Capabilities](#1.1)
- **Installation and Basic Usage**: [Getting Started](#1.2)
- **Core Architecture Details**: [Core Architecture](#2)

---

## What is Speakeasy?

Speakeasy is a **CPU-level emulation framework** that executes Windows executables, DLLs, kernel drivers, and shellcode. Instead of emulating hardware, it emulates the Windows OS environment (APIs, memory structures, and subsystems) so samples can follow realistic execution paths.

### Key Capabilities
- **Multi-Architecture Support**: Emulates both **x86** and **amd64** binaries [speakeasy/speakeasy.py:106-108]().
- **Binary Support**: Handles user-mode PEs (EXE, DLL), kernel-mode drivers (SYS), and raw shellcode [speakeasy/speakeasy.py:113-132]().
- **API Emulation**: Provides handlers for common Windows DLLs (kernel32, ntdll, user32, etc.) and kernel modules (ntoskrnl, hal).
- **Behavioral Analysis**: Automatically records API calls, file system changes, registry modifications, and network activity into a structured JSON report [speakeasy/speakeasy.py:334-350]().
- **Interactive Debugging**: Supports the GDB Remote Serial Protocol for live debugging via standard GDB clients or IDA Pro [doc/gdb.md:1-6]().

**Sources:** [speakeasy/speakeasy.py:24-133](), [README.md:1-33](), [doc/gdb.md:1-21]()

---

## High-Level Architecture

Speakeasy employs a layered design that abstracts CPU emulation from OS-specific logic.

### Structural Overview

The following diagram maps the conceptual layers to the specific classes and files in the codebase:

```mermaid
graph TB
    subgraph "User Interface Layer"
        SE["Speakeasy Class<br/>(speakeasy/speakeasy.py)"]
        CLI["CLI Entrypoint<br/>(speakeasy/cli.py)"]
    end
    
    subgraph "Emulation Orchestration Layer"
        W32["Win32Emulator<br/>(speakeasy/windows/winemu.py)"]
        WKER["WinKernelEmulator<br/>(speakeasy/windows/winemu.py)"]
        WEMU["WindowsEmulator (Base)<br/>(speakeasy/windows/winemu.py)"]
    end
    
    subgraph "Core Engine Layer"
        BEMU["BinaryEmulator<br/>(speakeasy/binemu.py)"]
        UNIC["EmuEngine / Unicorn<br/>(speakeasy/engines/unicorn_eng.py)"]
        MMGR["MemoryManager<br/>(speakeasy/memmgr.py)"]
    end

    CLI --> SE
    SE --> W32
    SE --> WKER
    W32 --> WEMU
    WKER --> WEMU
    WEMU --> BEMU
    BEMU --> UNIC
    BEMU --> MMGR
```

### Layer Descriptions

1.  **BinaryEmulator**: The abstract base class defined in `speakeasy/binemu.py`. it handles raw CPU emulation via the `EmuEngine`, memory management through the `MemoryManager`, and basic instruction/memory hooking [speakeasy/binemu.py:30-59]().
2.  **WindowsEmulator**: Extends the base emulator to add Windows-specific primitives, such as the `ObjectManager`, module loading logic, and the sentinel-based API hooking system [speakeasy/windows/winemu.py:45-100]().
3.  **Win32 / WinKernel**: The final implementations for user-mode and kernel-mode respectively. `Win32Emulator` manages process structures (PEB/TEB), while `WinKernelEmulator` manages driver objects and IRP dispatch [speakeasy/speakeasy.py:113-124]().

**Sources:** [speakeasy/binemu.py:30-100](), [speakeasy/windows/winemu.py:45-150](), [speakeasy/speakeasy.py:95-133]()

---

## API Interception: The Sentinel Mechanism

Speakeasy uses a unique "sentinel" approach to intercept Windows API calls. Rather than complex code patching, it redirects the binary's Import Address Table (IAT) to invalid memory addresses.

```mermaid
graph LR
    subgraph "Code Entity Space"
        IAT["Import Address Table<br/>(JitPeFile)"]
        SENT["Sentinel Address<br/>(0xFEEDFACE)"]
        HNDL["handle_import_func<br/>(WindowsEmulator)"]
        API["API Handler<br/>(e.g., kernel32.CreateFileA)"]
    end

    IAT -- "Patched with" --> SENT
    SENT -- "Triggers Invalid Mem Hook" --> HNDL
    HNDL -- "Look up & Dispatch" --> API
```

When a binary attempts to call an external function, it jumps to a sentinel address (starting at `0xFEEDFACE`). This triggers an invalid memory access hook in the `BinaryEmulator`, which is caught by `WindowsEmulator.handle_import_func`. The emulator then looks up the intended function in its `import_table` and executes the corresponding Python handler [speakeasy/windows/winemu.py:97-99](), [speakeasy/windows/winemu.py:773-809]().

**Sources:** [speakeasy/windows/winemu.py:97-99](), [speakeasy/windows/winemu.py:773-809](), [speakeasy/windows/winemu.py:1007-1015]()

---

## Getting Started and Next Steps

Speakeasy is designed to be used either as a standalone tool or integrated into larger analysis pipelines.

- **As a CLI tool**: Use the `speakeasy` command to quickly triage samples and generate JSON reports [speakeasy/cli.py:216-240]().
- **As a Library**: Import the `Speakeasy` class to script complex emulation scenarios or add custom hooks [speakeasy/speakeasy.py:24-40]().

For detailed instructions on installation and usage, see **[Getting Started](#1.2)**.
To explore the specific features like GDB support and network emulation, see **[Key Features and Capabilities](#1.1)**.

**Sources:** [speakeasy/cli.py:216-240](), [README.md:7-30](), [doc/gdb.md:25-46]()

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/api-handlers.md](doc/api-handlers.md)
- [doc/gdb-examples.md](doc/gdb-examples.md)
- [doc/gdb.md](doc/gdb.md)
- [doc/reporting.md](doc/reporting.md)
- [doc/speakeasy2-walkthrough.md](doc/speakeasy2-walkthrough.md)
- [speakeasy/cli.py](speakeasy/cli.py)
- [speakeasy/speakeasy.py](speakeasy/speakeasy.py)

</details>



This page details the technical capabilities of the Speakeasy emulation framework. Speakeasy provides a modeled Windows runtime environment for analyzing malware samples (PE files and shellcode) without the overhead or safety concerns of a full virtual machine.

## Overview

Speakeasy is a multi-layered emulation framework that bridges the gap between raw CPU emulation and a functional Windows OS environment. It leverages the **Unicorn** engine for instruction-level emulation while providing high-level Python handlers for Windows APIs, objects, and subsystems.

Sources: [README.md:3-5](), [speakeasy/speakeasy.py:24-28]()

## Binary and Shellcode Emulation

Speakeasy supports a wide array of Windows binary formats and raw code execution patterns.

### Supported Formats
| Format | Description | Code Entity |
| :--- | :--- | :--- |
| **User-mode PE** | Windows executables (.exe) and libraries (.dll). | `Win32Emulator` [speakeasy/speakeasy.py:118-124]() |
| **Kernel-mode PE** | Windows drivers (.sys). | `WinKernelEmulator` [speakeasy/speakeasy.py:114-117]() |
| **Shellcode** | Raw x86/amd64 machine code. | `load_shellcode` [speakeasy/speakeasy.py:514-531]() |

### Execution Features
* **Entry Point Discovery**: Automatically identifies and executes the PE entry point, TLS callbacks, and all exported functions to maximize code coverage. [speakeasy/speakeasy.py:216-235]()
* **Architecture Support**: Full support for `i386` (32-bit) and `amd64` (64-bit) architectures. [speakeasy/speakeasy.py:105-108]()
* **Context Management**: Support for AMD64 thread context get/set operations, including general-purpose registers, RIP, and segment registers. [doc/speakeasy2-walkthrough.md:46-51]()

Sources: [speakeasy/speakeasy.py:101-132](), [doc/speakeasy2-walkthrough.md:9-16]()

## API Interception and Emulation

The framework uses a "sentinel" mechanism to intercept Windows API calls. When a module is loaded, its Import Address Table (IAT) is patched with invalid memory addresses. Accessing these addresses triggers a fault that Speakeasy catches and routes to a Python handler.

### Hooking Subsystem
Speakeasy provides a tiered hooking system managed by the `Speakeasy` wrapper class:
* **API Hooks**: Intercept calls to specific DLL exports using the `@apihook` decorator. [speakeasy/speakeasy.py:295-316](), [doc/api-handlers.md:17-26]()
* **Code Hooks**: Execute Python callbacks at specific instruction addresses. [speakeasy/speakeasy.py:341-356]()
* **Memory Hooks**: Monitor reads, writes, or invalid access to specific memory ranges. [speakeasy/speakeasy.py:383-424]()
* **Dynamic Code Hooks**: Automatically detect and hook code executing from dynamically allocated (non-file-backed) memory. [speakeasy/speakeasy.py:358-370]()

### System-to-Code Mapping: API Interception
```mermaid
graph TD
    subgraph "Natural Language: Malware Action"
        Call["Malware calls 'CreateFileW'"]
    end

    subgraph "Code Entity Space: Speakeasy Internals"
        IAT["IAT Sentinel (Invalid Address)"]
        MM["MemoryManager (Invalid Access Fault)"]
        WH["Win32Emulator.handle_import_sentinel"]
        AH["ApiHandler (kernel32.CreateFileW)"]
        FM["FileManager.file_open"]
    end

    Call --> IAT
    IAT --> MM
    MM --> WH
    WH --> AH
    AH --> FM
```
Sources: [speakeasy/speakeasy.py:295-339](), [doc/speakeasy2-walkthrough.md:52-56]()

## Behavioral Analysis and Reporting

Speakeasy records every significant action taken by the sample into a structured format.

### Event Collection
The `Profiler` class collects events during emulation, including:
* **API Events**: Function names, arguments (as integers or resolved strings), and return values. [doc/reporting.md:114-121]()
* **Memory Events**: Allocations (`mem_alloc`), writes (`mem_write`), and protection changes (`mem_protect`). [doc/reporting.md:128-166]()
* **Process/Thread Events**: Creation of child processes or remote thread injection. [doc/reporting.md:122-127](), [doc/reporting.md:183-188]()
* **Artifact Tracking**: Files dropped to disk are captured and stored in an `ArtifactStore`. [doc/reporting.md:27-35]()

### Memory Snapshots
If `snapshot_memory_regions` is enabled in the `SpeakeasyConfig`, the framework captures the full content of memory regions at the end of each run. [doc/speakeasy2-walkthrough.md:57-66]()
* **Deduplication**: Payloads are stored in a top-level `data` dictionary, keyed by SHA-256 and compressed with zlib. [doc/reporting.md:78-80]()
* **Section-level Detail**: PE modules are reported as distinct sections (e.g., `.text`, `.data`) with individual read/write/execute counters. [doc/speakeasy2-walkthrough.md:72-80]()

Sources: [speakeasy/report.py:18-18](), [doc/reporting.md:1-27]()

## Interactive Debugging (GDB)

Speakeasy integrates a GDB stub via the `udbserver` library, allowing analysts to use standard debuggers (GDB, IDA Pro) to step through emulated code.

* **Usage**: Enabled via the `--gdb` flag or the `gdb_port` parameter in the `Speakeasy` constructor. [doc/gdb.md:27-31](), [speakeasy/speakeasy.py:40-61]()
* **Capabilities**: Supports software breakpoints, single-stepping (`stepi`), register inspection, and memory modification. [doc/gdb.md:69-81]()
* **Implementation**: The server blocks execution before the first instruction, waiting for a remote connection on the specified TCP port. [doc/gdb.md:158-169]()

Sources: [doc/gdb.md:1-22](), [doc/gdb-examples.md:6-13]()

## Extensions and Customization

### Python Hooks
Users can extend Speakeasy by writing Python scripts that utilize the library. The `Speakeasy` class provides methods to add hooks before emulation starts.
* **Lazy Initialization**: Hooks added to the `Speakeasy` wrapper are lazily applied once the underlying emulator engine is instantiated. [speakeasy/speakeasy.py:134-174]()

### Filesystem Volumes
Speakeasy supports Docker-style host mounts using the `-V` or `--volume` flag. This allows mapping a host directory or file into the emulated Windows filesystem.
* **Precedence**: Mounted volumes take precedence over default configuration-defined files. [doc/speakeasy2-walkthrough.md:17-25]()
* **Implementation**: Managed via `apply_volumes` which updates the `SpeakeasyConfig`. [speakeasy/speakeasy.py:42-50](), [speakeasy/cli.py:120-121]()

### System-to-Code Mapping: Configuration & Extension
```mermaid
graph TD
    subgraph "Natural Language: User Configuration"
        Vol["Mount Host Folder as C:\Data"]
        Hook["Intercept 'RegOpenKeyExA'"]
    end

    subgraph "Code Entity Space: Implementation"
        V_Func["volumes.apply_volumes"]
        C_Obj["SpeakeasyConfig (filesystem.full_path)"]
        H_Func["Speakeasy.add_api_hook"]
        L_List["Speakeasy.api_hooks (Lazy List)"]
        E_Init["Speakeasy._init_hooks"]
    end

    Vol --> V_Func
    V_Func --> C_Obj
    Hook --> H_Func
    H_Func --> L_List
    L_List --> E_Init
```
Sources: [speakeasy/speakeasy.py:42-57](), [speakeasy/cli.py:113-130](), [doc/speakeasy2-walkthrough.md:17-20]()

## Performance and Isolation
* **Multi-processing**: By default, Speakeasy runs emulation in a separate process to protect the main analysis script from crashes or resource exhaustion. This is toggled via the `--no-mp` flag. [speakeasy/cli.py:142-180]()
* **Timeouts**: Emulation can be automatically terminated after a configurable duration to prevent infinite loops in malware (e.g., "API hammering"). [speakeasy/cli.py:185-192]()

Sources: [speakeasy/cli.py:107-109](), [doc/gdb.md:45-46]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [doc/api-handlers.md](doc/api-handlers.md)
- [doc/cli-reference.md](doc/cli-reference.md)
- [doc/configuration.md](doc/configuration.md)
- [doc/gdb-examples.md](doc/gdb-examples.md)
- [doc/gdb.md](doc/gdb.md)
- [speakeasy/__main__.py](speakeasy/__main__.py)
- [speakeasy/windows/hammer.py](speakeasy/windows/hammer.py)

</details>



This document provides installation instructions, configuration guidance, and basic usage examples for the Speakeasy malware emulation framework. Speakeasy allows for the emulation of Windows binaries (PE files), kernel drivers, and shellcode in a modeled Windows runtime.

---

## Installation

### Prerequisites

Speakeasy requires **Python 3.8 or higher** (as seen in the Docker configuration [Dockerfile:3]()). The framework depends on several core libraries for emulation and binary analysis:

| Dependency | Purpose |
|------------|---------|
| `unicorn` | CPU emulation engine [doc/configuration.md:19]() |
| `pefile` | PE file parsing [README.md:15]() |
| `udbserver` | Optional: GDB protocol support [doc/gdb.md:5]() |

### Installing Speakeasy

Install the latest release from PyPI:

```console
python3 -m pip install speakeasy-emulator
```

**Sources:** [README.md:12]()

For GDB debugging support, install the optional dependency:

```console
pip install speakeasy-emulator[gdb]
```

**Sources:** [doc/gdb.md:14]()

### Docker Usage

Speakeasy provides a `Dockerfile` for containerized execution. The image is based on `python:3.8-alpine` and installs necessary build tools like `gcc` and `make` to compile dependencies.

```bash
docker build -t speakeasy .
docker run -it speakeasy
```

The container runs as a non-root user `appuser` and provides a `/sandbox` directory for analysis.

**Sources:** [Dockerfile:3-43]()

---

## Basic Usage Workflows

The following diagram illustrates the primary usage patterns for Speakeasy, bridging the user interface to the underlying code entities:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        USER["User Analysis Request"]
        TRIAGE["Fast Malware Triage"]
        DEBUG["Interactive Debugging"]
    end

    subgraph "Code Entity Space"
        CLI["speakeasy CLI<br/>(speakeasy.cli.main)"]
        LIB["Python Library<br/>(speakeasy.Speakeasy)"]
        
        RUN_MOD["se.run_module()"]
        RUN_SC["se.run_shellcode()"]
        
        GDB_STUB["udbserver<br/>(GDB Stub)"]
        
        CONFIG["SpeakeasyConfig<br/>(speakeasy.config)"]
    end

    USER --> CLI
    USER --> LIB
    
    CLI --> TRIAGE
    CLI --> CONFIG
    
    LIB --> RUN_MOD
    LIB --> RUN_SC
    
    TRIAGE --> GDB_STUB
    DEBUG --> GDB_STUB
```

**Sources:** [README.md:3-18](), [speakeasy/__main__.py:2-4](), [doc/gdb.md:3-5]()

---

## Command-Line Interface (CLI)

The `speakeasy` command is the primary entry point for quick analysis.

### Basic Invocation

To emulate a PE file (EXE/DLL) and generate a JSON report:
```bash
speakeasy -t sample.dll -o report.json
```

**Sources:** [doc/cli-reference.md:138](), [README.md:18]()

### Shellcode Emulation
To run raw shellcode, use the `--raw` flag and specify the architecture:
```bash
speakeasy -t shellcode.bin --raw --arch x86 --raw-offset 0x20
```

**Sources:** [doc/cli-reference.md:144]()

### CLI Flags and Precedence
Speakeasy builds its runtime configuration using a specific precedence order:
1.  **Built-in defaults**: Defined in `SpeakeasyConfig`.
2.  **Config Overlay**: Provided via `--config <file.json>`.
3.  **CLI Overrides**: Explicit flags like `--timeout` or `--no-analysis-strings`.

**Sources:** [doc/cli-reference.md:95-117]()

---

## Python Library Usage

For more complex automation, Speakeasy can be embedded directly into Python scripts.

### Basic PE Emulation
```python
import speakeasy

# Initialize the emulator
se = speakeasy.Speakeasy()

# Load the binary
module = se.load_module("sample.dll")

# Execute
se.run_module(module)

# Retrieve the report
report = se.get_report()
```

**Sources:** [doc/gdb.md:147-153]()

---

## Configuration System

Speakeasy is highly configurable via a JSON schema. Key sections include:

*   **Analysis**: Toggles for `memory_tracing`, `strings` extraction, and `coverage` collection. [doc/configuration.md:41-53]()
*   **OS Version**: Spoofing the Windows version (Major, Minor, Build). [doc/configuration.md:69-83]()
*   **Environment**: Setting `env` variables, `hostname`, and `username`. [doc/configuration.md:91-117]()
*   **Filesystem/Registry**: Seeding the emulated environment with specific files or registry keys. [doc/configuration.md:159-216]()

### API Hammering Mitigation
Speakeasy includes an `ApiHammer` class to detect and mitigate anti-analysis loops where malware calls the same API thousands of times.
*   **Threshold**: Number of calls before patching triggers (default: 1000). [speakeasy/windows/hammer.py:48]()
*   **Allow List**: APIs like `WriteFile` are exempt from mitigation. [speakeasy/windows/hammer.py:18-22]()

**Sources:** [speakeasy/windows/hammer.py:29-51](), [doc/configuration.md:119-131]()

---

## Interactive Debugging (GDB)

Speakeasy supports the GDB Remote Serial Protocol via `udbserver`. This allows standard debuggers (GDB, IDA Pro) to attach to the emulation session.

### Usage Flow
1.  **Start Speakeasy**: Use the `--gdb` flag. It will block and wait for a connection.
    ```bash
    speakeasy -t sample.exe --gdb --gdb-port 1234
    ```
2.  **Connect Client**: Use `gdb-multiarch`.
    ```bash
    (gdb) set architecture i386:x86-64
    (gdb) target remote localhost:1234
    ```

**Sources:** [doc/gdb.md:27-65]()

### Implementation Detail
The GDB integration bridges the Unicorn engine to the GDB protocol:

```mermaid
flowchart LR
    subgraph "Speakeasy Process"
        UC["Unicorn Engine"]
        UDB["udbserver (Hook)"]
        API["API Handlers"]
    end

    subgraph "External Debugger"
        GDB["GDB / IDA Pro"]
    end

    GDB -- "RSP Protocol (TCP)" --> UDB
    UDB -- "Control / Inspect" --> UC
    UC -- "Emulated Call" --> API
```

**Sources:** [doc/gdb.md:158-169](), [doc/gdb-examples.md:6-12]()

---

## Examples Directory

The `examples/` directory in the repository contains scripts demonstrating advanced usage, such as:
*   Adding custom API handlers using the `@apihook` decorator. [doc/api-handlers.md:16-26]()
*   Configuring virtual drives and symbolic links. [doc/configuration.md:134-157]()
*   Handling dropped files and memory snapshots. [doc/cli-reference.md:148-151]()

**Sources:** [README.md:63](), [Dockerfile:34]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/binemu.py](speakeasy/binemu.py)
- [speakeasy/windows/kernel.py](speakeasy/windows/kernel.py)
- [speakeasy/windows/win32.py](speakeasy/windows/win32.py)
- [speakeasy/windows/winemu.py](speakeasy/windows/winemu.py)

</details>



This page documents the layered architecture of Speakeasy's emulation engine, covering the inheritance hierarchy from the abstract `BinaryEmulator` base class through `WindowsEmulator` to the concrete user-mode and kernel-mode emulator implementations.

## Architecture Overview

Speakeasy employs a three-tier inheritance model to separate generic binary emulation from Windows-specific functionality and further distinguish between user-mode and kernel-mode execution contexts.

**Inheritance Hierarchy**

```mermaid
graph TB
    BinaryEmulator["BinaryEmulator<br/>(speakeasy/binemu.py)"]
    WindowsEmulator["WindowsEmulator<br/>(speakeasy/windows/winemu.py)"]
    Win32Emulator["Win32Emulator<br/>(speakeasy/windows/win32.py)"]
    WinKernelEmulator["WinKernelEmulator<br/>(speakeasy/windows/kernel.py)"]
    
    BinaryEmulator --> WindowsEmulator
    WindowsEmulator --> Win32Emulator
    WindowsEmulator --> WinKernelEmulator
    
    BinaryEmulator -.->|"inherits"| MemoryManager["MemoryManager<br/>(speakeasy/memmgr.py)"]
    BinaryEmulator -.->|"uses"| Unicorn["unicorn_eng.EmuEngine<br/>(speakeasy/engines/unicorn_eng.py)"]
    WindowsEmulator -.->|"uses"| ObjectManager["ObjectManager<br/>(speakeasy/windows/objman.py)"]
    WinKernelEmulator -.->|"inherits"| IoManager["IoManager<br/>(speakeasy/windows/ioman.py)"]
```

Sources: [speakeasy/binemu.py:30-30](), [speakeasy/windows/winemu.py:51-51](), [speakeasy/windows/win32.py:29-29](), [speakeasy/windows/kernel.py:25-25]()

## BinaryEmulator Layer

The `BinaryEmulator` class provides architecture-agnostic binary emulation capabilities. It inherits from `MemoryManager` and defines the abstract interface that all emulators must implement.

### Core Responsibilities

| Component | Description | Key Methods |
|-----------|-------------|-------------|
| CPU Emulation | Interfaces with Unicorn engine for instruction execution | `reg_read()`, `reg_write()`, `start()`, `stop()` |
| Memory Management | Inherited from `MemoryManager` base class | `mem_read()`, `mem_write()`, `mem_map()` |
| Hook System | Multi-tier hook registration and dispatch | `set_hooks()`, `_set_emu_hooks()` |
| Disassembly | Capstone-based instruction disassembly | `disasm()`, `_cs_disasm()` |
| Profiling | Event collection infrastructure | `get_profiler()`, `get_report()` |

Sources: [speakeasy/binemu.py:30-234]()

For details, see [Binary Emulator](#2.1).

## WindowsEmulator Layer

The `WindowsEmulator` class extends `BinaryEmulator` with Windows-specific functionality while remaining agnostic to user-mode vs. kernel-mode execution.

### Manager Objects

The `WindowsEmulator` maintains several subsystem managers initialized during construction to handle OS resources:

```python
self.regman: RegistryManager = RegistryManager(self.config.registry)
self.fileman: FileManager = FileManager(config, self)
self.netman: NetworkManager = NetworkManager(config=self.config.network)
self.driveman: DriveManager = DriveManager(config=self.config.drives)
self.cryptman: CryptoManager = CryptoManager()
self.hammer: ApiHammer = ApiHammer(self)
```

Sources: [speakeasy/windows/winemu.py:139-144]()

### Bootstrap Phase System

`WindowsEmulator` implements a state machine (`BootstrapPhase`) to ensure components initialize in the correct order, such as the `ObjectManager` and GDT.

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED
    INITIALIZED --> ENGINE_API_READY: "Engine + API handlers ready"
    ENGINE_API_READY --> OBJECT_MANAGER_READY: "ObjectManager initialized"
    ENGINE_API_READY --> FULL_SETUP_READY: "Direct transition"
    OBJECT_MANAGER_READY --> FULL_SETUP_READY: "All setup complete"
    FULL_SETUP_READY --> [*]
```

Sources: [speakeasy/windows/winemu.py:44-49](), [speakeasy/windows/winemu.py:155-172]()

For details, see [Windows Emulator](#2.2).

## User-Mode Emulation (Win32Emulator)

The `Win32Emulator` specializes `WindowsEmulator` for user-mode PE files (EXE/DLL) and shellcode. It manages the lifecycle of a process, including its PEB, TEB, and heap.

### Execution Contexts

When a module is loaded, `Win32Emulator` identifies entry points (TLS callbacks, `DllMain`, `WinMain`) and queues them as `Run` objects.

```mermaid
flowchart TD
    PE["PeLoader.make_image()"] --> Load["load_image()"]
    Load --> Prep["prepare_module_for_emulation()"]
    Prep --> TLS["Queue TLS Callbacks"]
    Prep --> EP["Queue Entry Point"]
    Prep --> Exp["Queue Exports (if requested)"]
    TLS & EP & Exp --> RunQ["run_queue.append(Run)"]
```

Sources: [speakeasy/windows/win32.py:175-186](), [speakeasy/windows/win32.py:223-288]()

For details, see [User-Mode Emulation](#2.3).

## Kernel-Mode Emulation (WinKernelEmulator)

The `WinKernelEmulator` handles `.sys` driver files. It inherits from both `WindowsEmulator` and `IoManager` to handle kernel-specific structures like IRPs and Driver Objects.

### Driver Lifecycle

Drivers are initialized with a `Driver` object and their `DriverEntry` is queued for emulation.

| Feature | Description |
|---------|-------------|
| Driver Objects | Created via `create_driver_object()` |
| Pool Memory | Allocated via `pool_alloc()` (Paged/NonPaged) |
| IRQL | Managed via `get_current_irql()` and `set_current_irql()` |
| System Time | Managed via `get_system_time()` |

Sources: [speakeasy/windows/kernel.py:25-46](), [speakeasy/windows/kernel.py:68-85](), [speakeasy/windows/kernel.py:137-156]()

For details, see [Kernel-Mode Emulation](#2.4).

## Hooking and Instrumentation

Speakeasy uses a multi-tier hook system. API calls are intercepted via an "import sentinel" mechanism where IAT entries are patched with unique invalid addresses. When these addresses are accessed, an interrupt or memory fault is triggered, which the emulator catches and dispatches to the corresponding Python API handler.

```mermaid
sequenceDiagram
    participant CPU as "Unicorn Engine"
    participant Hook as "Invalid Mem Hook"
    participant Emu as "WindowsEmulator"
    participant API as "ApiHandler (e.g. Kernel32)"

    CPU->>Hook: "Execute Sentinel (e.g. 0x70001)"
    Hook->>Emu: "Lookup 0x70001 in import_table"
    Emu->>API: "Call hooked function (VirtualAlloc)"
    API-->>Emu: "Return result"
    Emu-->>CPU: "Resume at return address"
```

Sources: [speakeasy/windows/winemu.py:103-104](), [speakeasy/windows/winemu.py:824-827]()

For details, see [Hooking and Instrumentation](#2.5).

---

# Page: Binary Emulator

# Binary Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/emu_dll.py](examples/emu_dll.py)
- [examples/upx_unpack.py](examples/upx_unpack.py)
- [speakeasy/binemu.py](speakeasy/binemu.py)
- [speakeasy/common.py](speakeasy/common.py)
- [speakeasy/engines/unicorn_eng.py](speakeasy/engines/unicorn_eng.py)
- [speakeasy/memmgr.py](speakeasy/memmgr.py)
- [speakeasy/struct.py](speakeasy/struct.py)

</details>



## Overview

The `BinaryEmulator` class is an abstract base class (ABC) that serves as the foundation for all emulation capabilities in Speakeasy. It provides core functionality for binary code execution including CPU emulation via the Unicorn Engine, memory management, register access, stack operations, and a comprehensive hooking system. It inherits from `MemoryManager` to provide a unified interface for memory operations within the emulated address space.

Subclasses must implement several abstract methods to provide platform-specific behavior:
- `_set_emu_hooks()`: Set up emulator-specific hooks [speakeasy/binemu.py:44-47]().
- `on_emu_complete()`: Handle cleanup or reporting when emulation finishes [speakeasy/binemu.py:49-52]().
- `get_current_run()`: Retrieve the current execution context or run state [speakeasy/binemu.py:54-57]().

Subclasses must also define these key attributes:
- `arch`: Architecture constant (e.g., `ARCH_X86`, `ARCH_AMD64`) [speakeasy/binemu.py:40]().
- `modules`: A list of loaded modules/binaries [speakeasy/binemu.py:41]().
- `input`: Metadata dictionary describing the input binary [speakeasy/binemu.py:42]().

Sources: [speakeasy/binemu.py:29-57](), [speakeasy/memmgr.py:54-61]()

## Architecture

The `BinaryEmulator` class forms the base of Speakeasy's hierarchical emulation engine design. It integrates the low-level CPU engine (Unicorn) with high-level abstractions for memory and state management.

### Class Hierarchy and Composition

```mermaid
classDiagram
    class MemoryManager {
        +maps: list
        +emu_eng: EmuEngine
        +mem_map(size, base, perms, tag)
        +mem_read(addr, size)
        +mem_write(addr, data)
        +mem_free(base)
        +get_mem_maps()
        +get_address_map(address)
    }
    
    class BinaryEmulator {
        <<abstract>>
        +arch: int
        +modules: list
        +input: dict
        +hooks: dict
        +ptr_size: int
        +emu_eng: EmuEngine
        +profiler: Profiler
        +config: SpeakeasyConfig
        +start(addr, size)
        +stop()
        +reg_read(reg)
        +reg_write(reg, val)
        +get_stack_ptr()
        +set_stack_ptr(addr)
        +add_api_hook(cb, module, api_name)*
        +add_code_hook(cb, begin, end)*
        +add_mem_read_hook(cb, begin, end)*
        +add_mem_write_hook(cb, begin, end)*
        +_set_emu_hooks()*
        +on_emu_complete()*
        +get_current_run()*
    }
    
    class unicorn_eng_EmuEngine {
        +start(addr, timeout, count)
        +stop()
        +reg_read(reg)
        +reg_write(reg, val)
        +mem_map(addr, size, perms)
        +mem_read(addr, size)
        +mem_write(addr, data)
    }
    
    class Profiler {
        +set_start_time()
        +stop_run_clock()
        +record_error_event(trace)
        +get_report()
        +get_json_report()
    }
    
    MemoryManager <|-- BinaryEmulator
    BinaryEmulator o-- unicorn_eng_EmuEngine : emu_eng
    BinaryEmulator o-- Profiler : profiler
```

Sources: [speakeasy/binemu.py:30-78](), [speakeasy/memmgr.py:54-78](), [speakeasy/engines/unicorn_eng.py:57-65]()

## Core Components

### Emulation Engine

Speakeasy uses a wrapper around the Unicorn Engine (`speakeasy.engines.unicorn_eng.EmuEngine`) for instruction execution. The engine is initialized during configuration parsing.

**Engine Selection and Initialization**

```mermaid
flowchart TD
    subgraph "Initialization"
        ConfigParse["_parse_config(config)"]
        EMU_ENGINES["EMU_ENGINES<br/>(('unicorn', unicorn_eng.EmuEngine),)"]
        EngineInit["self.emu_eng = eng()"]
    end
    
    subgraph "BinaryEmulator Attributes"
        emu_eng["self.emu_eng: EmuEngine"]
        config["self.config: SpeakeasyConfig"]
        hooks["self.hooks: dict"]
    end
    
    subgraph "Emulation Control"
        start["start(addr, size)"]
        stop["stop()"]
        set_hooks["set_hooks()"]
        _set_emu_hooks["_set_emu_hooks()"]
    end
    
    ConfigParse --> EMU_ENGINES
    EMU_ENGINES --> EngineInit
    EngineInit --> emu_eng
    
    start --> set_hooks
    start --> _set_emu_hooks
    set_hooks --> hooks
    _set_emu_hooks -.->|"implemented by<br/>subclass"| hooks
    
    start --> emu_eng
    stop --> emu_eng
```

The engine name is retrieved from `config.emu_engine`. Currently, Speakeasy defaults to the Unicorn engine [speakeasy/binemu.py:22](), [speakeasy/binemu.py:108-113]().

Sources: [speakeasy/binemu.py:102-113](), [speakeasy/binemu.py:158-172](), [speakeasy/engines/unicorn_eng.py:147-161]()

### Memory Management

The `BinaryEmulator` inherits from `MemoryManager` [speakeasy/binemu.py:30](). This component manages:
- **Address Space Layout**: Blocking OS-sized allocation units (pages) into usable segments [speakeasy/memmgr.py:56]().
- **Permissions**: Mapping permissions like `PERM_MEM_RWX` to engine-specific flags [speakeasy/memmgr.py:88](), [speakeasy/engines/unicorn_eng.py:118-126]().
- **Memory Tagging**: Attaching metadata tags (e.g., `emu.stack`) to memory regions for tracking and reporting [speakeasy/memmgr.py:20-41]().
- **Hooks**: A specific hook type `HOOK_MEM_MAP` is triggered whenever memory is mapped [speakeasy/memmgr.py:79-87]().

Sources: [speakeasy/memmgr.py:15-53](), [speakeasy/memmgr.py:54-127]()

### Register Operations

Register access is abstracted to support multiple architectures (x86 and AMD64). The emulator uses a lookup table to map architecture-independent register names to engine-specific constants.

| Method | Description |
|--------|-------------|
| `reg_read(reg)` | Reads a value from a register. Supports string names (e.g., "eax") or constants [speakeasy/binemu.py:187-198](). |
| `reg_write(reg, val)` | Writes a value to a register [speakeasy/binemu.py:174-185](). |
| `get_pc()` | Returns the current program counter (EIP/RIP) [speakeasy/binemu.py:261-265](). |
| `get_return_val()` | Returns the value in the return register (EAX/RAX) [speakeasy/binemu.py:273-279](). |

Sources: [speakeasy/binemu.py:174-199](), [speakeasy/winenv/arch.py:110-155](), [speakeasy/engines/unicorn_eng.py:66-107]()

### Stack Management

The emulator manages the process stack, which typically grows downward from a base address (defaulting around `0x1200000`) [speakeasy/binemu.py:440-450]().

**Stack Operations**
- `push_stack(val)`: Decrements the stack pointer and writes a value [speakeasy/binemu.py:484-498]().
- `pop_stack()`: Reads a value from the current stack pointer and increments it [speakeasy/binemu.py:500-515]().
- `alloc_stack(size)`: Allocates a new stack region with the `emu.stack` tag [speakeasy/binemu.py:440-463]().
- `get_stack_trace(num_ptrs)`: Formats the current stack contents for debugging [speakeasy/binemu.py:517-540]().

Sources: [speakeasy/binemu.py:440-540](), [speakeasy/binemu.py:577-610]()

## Hooking System

Speakeasy implements a multi-tiered hooking system. Hooks can be "native" (registered directly with the emulation engine) or "wrapped" (managed by Speakeasy to provide context).

### Hook Types

| Hook Type | Constant | Description |
|-----------|----------|-------------|
| Code | `HOOK_CODE` | Fires on every instruction [speakeasy/common.py:6](). |
| Memory Access | `HOOK_MEM_READ` / `HOOK_MEM_WRITE` | Intercepts valid memory operations [speakeasy/common.py:9-10](). |
| Invalid Memory | `HOOK_MEM_INVALID` | Fires on unmapped or protected memory access [speakeasy/common.py:7](). |
| API | `HOOK_API` | High-level hook for emulated Windows APIs [speakeasy/common.py:14](). |
| Interrupt | `HOOK_INTERRUPT` | Intercepts software interrupts (e.g., `int 0x80`, `syscall`) [speakeasy/common.py:11](). |

### Hook Registration and Dispatch

```mermaid
flowchart TD
    subgraph "Registration Phase"
        user_add["User calls add_*_hook()"]
        create_hook["Create Hook Object<br/>(e.g., CodeHook, ApiHook)"]
        store_dict["Store in self.hooks[HOOK_TYPE]"]
        native_add["hook.add() registers<br/>with emu_eng"]
    end
    
    subgraph "Activation Phase"
        set_hooks["set_hooks() called<br/>during start()"]
        iterate["Iterate all hook types"]
        add_pending["Call hook.add() for<br/>hooks not yet added"]
    end
    
    subgraph "Execution Phase"
        emu_event["Emulation event triggers"]
        dispatch["Hook dispatch handler<br/>(e.g., _wrap_code_cb)"]
        callback["User callback invoked"]
    end
    
    user_add --> create_hook
    create_hook --> store_dict
    store_dict --> native_add
    
    set_hooks --> iterate
    iterate --> add_pending
    
    emu_event --> dispatch
    dispatch --> callback
```

API hooks are stored in a specialized structure to allow wildcard matching for modules and function names [speakeasy/binemu.py:1041-1053]().

Sources: [speakeasy/binemu.py:200-213](), [speakeasy/binemu.py:822-890](), [speakeasy/common.py:53-128]()

## Calling Convention Handling

The emulator handles architecture-specific calling conventions to facilitate function call emulation (`se.call()`) and argument retrieval within API hooks.

**Calling Convention Logic**
- **x86**: Arguments are typically pushed onto the stack. `STDCALL` requires the callee to clean the stack, while `CDECL` requires the caller [speakeasy/binemu.py:383-418]().
- **AMD64**: The first four arguments are passed in registers (`RCX`, `RDX`, `R8`, `R9`), with "home space" (shadow space) reserved on the stack [speakeasy/binemu.py:327-381]().

**Argument Retrieval**
The `get_func_argv(callconv, argc)` method automatically determines where to read arguments based on the specified calling convention and the current CPU architecture [speakeasy/binemu.py:287-326]().

Sources: [speakeasy/binemu.py:287-418](), [speakeasy/binemu.py:612-630](), [speakeasy/engines/unicorn_eng.py:199-221]()

## Profiling and Reporting

The `BinaryEmulator` uses a `Profiler` instance to collect events during emulation. This data is used to generate the final analysis report.

| Method | Description |
|--------|-------------|
| `get_report()` | Returns the `Report` object containing all captured events [speakeasy/binemu.py:86-92](). |
| `get_json_report()` | Serializes the report to a JSON string [speakeasy/binemu.py:94-100](). |
| `stop()` | Stops the emulation engine and the profiler run clock [speakeasy/binemu.py:149-156](). |

Sources: [speakeasy/binemu.py:74](), [speakeasy/binemu.py:80-100](), [speakeasy/binemu.py:155-156]()

---

# Page: Windows Emulator

# Windows Emulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/common.py](speakeasy/windows/common.py)
- [speakeasy/windows/loaders.py](speakeasy/windows/loaders.py)
- [speakeasy/windows/winemu.py](speakeasy/windows/winemu.py)
- [tests/test_loaders.py](tests/test_loaders.py)
- [tests/test_module_system.py](tests/test_module_system.py)

</details>



The Windows Emulator is the foundation of Speakeasy's Windows-specific emulation capabilities. It extends the core `BinaryEmulator` class [speakeasy/windows/winemu.py:51-59]() and provides essential functionality that enables both user-mode (`Win32Emulator`) and kernel-mode (`WinKernelEmulator`) emulation. This component implements Windows-specific abstractions needed for accurate emulation of Windows binaries, processes, threads, and various OS subsystems.

## Class Hierarchy and Positioning

The Windows Emulator sits in the middle of Speakeasy's emulation hierarchy, providing Windows-specific capabilities while remaining independent of execution mode (user or kernel).

```mermaid
classDiagram
    class BinaryEmulator {
        +set_hooks()
        +mem_map()
        +mem_read()
        +mem_write()
        +hook_code()
    }
    
    class WindowsEmulator {
        <<abstract>>
        +alloc_peb(proc)
        +init_processes(processes)
        +advance_bootstrap_phase(phase)
        +handle_import_func()
        +dispatch_seh()
    }
    
    class Win32Emulator {
        +load_module()
        +run_module()
    }
    
    class WinKernelEmulator {
        +load_driver()
        +run_driver()
    }
    
    BinaryEmulator <|-- WindowsEmulator
    WindowsEmulator <|-- Win32Emulator
    WindowsEmulator <|-- WinKernelEmulator
```

Sources: [speakeasy/windows/winemu.py:51-72](), [speakeasy/binemu.py:17-25]()

## Core Features and Responsibilities

The `WindowsEmulator` handles essential functionality that applies to both user-mode and kernel-mode emulation:

1.  **Object Manager Integration**: Manages Windows handles and kernel objects via `objman.ObjectManager` [speakeasy/windows/winemu.py:102]().
2.  **Module Loading**: Tracks loaded modules, exports, and base addresses [speakeasy/windows/winemu.py:79-84]().
3.  **Hook System**: Implements specialized Windows hooks for interrupts, invalid memory access, and API sentinels [speakeasy/windows/winemu.py:103-108]().
4.  **GDT/PEB/TEB Setup**: Configures the Global Descriptor Table for segment registers and manages process/thread environment blocks [speakeasy/windows/winemu.py:130-131]().
5.  **SEH Dispatch**: Manages Structured Exception Handling (SEH) and Vectored Exception Handling (VEH) [speakeasy/windows/winemu.py:113-127]().
6.  **Run Queue Management**: Orchestrates multiple execution contexts (Runs) and suspended threads [speakeasy/windows/winemu.py:96-97]().
7.  **Import Sentinel Mechanism**: Uses a specific memory range (`IMPORT_HOOK_ADDR`) to intercept calls to external DLLs [speakeasy/windows/winemu.py:103-104]().

## Internal Architecture and Subsystems

The `WindowsEmulator` initializes several specialized managers to simulate the Windows OS environment.

| Manager | Class | Purpose |
| :--- | :--- | :--- |
| Registry | `RegistryManager` | Emulates the Windows Registry [speakeasy/windows/winemu.py:139](). |
| File | `FileManager` | Handles file I/O and filesystem mapping [speakeasy/windows/winemu.py:140](). |
| Network | `NetworkManager` | Simulates sockets and network stacks [speakeasy/windows/winemu.py:141](). |
| Drive | `DriveManager` | Manages logical drives and volumes [speakeasy/windows/winemu.py:142](). |
| Crypto | `CryptoManager` | Handles cryptographic contexts and keys [speakeasy/windows/winemu.py:143](). |
| Hammer | `ApiHammer` | Detects and handles "API hammering" anti-analysis [speakeasy/windows/winemu.py:144](). |

Sources: [speakeasy/windows/winemu.py:138-146]()

## Bootstrap Phases

To ensure proper initialization order (e.g., the Object Manager must exist before APIs that use handles are called), the emulator uses a `BootstrapPhase` state machine [speakeasy/windows/winemu.py:44-49]().

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED
    INITIALIZED --> ENGINE_API_READY: advance_bootstrap_phase()
    ENGINE_API_READY --> OBJECT_MANAGER_READY
    ENGINE_API_READY --> FULL_SETUP_READY
    OBJECT_MANAGER_READY --> FULL_SETUP_READY
    FULL_SETUP_READY --> [*]
```

Sources: [speakeasy/windows/winemu.py:155-182]()

## Module and Import Management

Speakeasy uses a "Sentinel" mechanism for imports. Instead of loading real Windows DLLs, it patches the Import Address Table (IAT) with addresses pointing to a reserved memory region [speakeasy/windows/common.py:31-48]().

### Import Sentinel Data Flow
When emulated code calls an imported function:
1.  The CPU jumps to the sentinel address (e.g., `0xFEEDFACE`).
2.  The `BinaryEmulator` triggers a hook because this memory is typically unmapped or marked as a hook.
3.  `WindowsEmulator.handle_import_func` is called [speakeasy/windows/winemu.py:103-104]().
4.  The emulator looks up the DLL and function name associated with that sentinel address in `self.import_table` [speakeasy/windows/winemu.py:103]().
5.  The corresponding Python API handler is dispatched.

```mermaid
flowchart LR
    subgraph "Emulated Memory"
        Code["Call [IAT Entry]"] --> Sentinel["0xFEEDFACE (Sentinel)"]
    end
    
    subgraph "Speakeasy Engine"
        Sentinel --> Hook["Code Hook / Invalid Fetch"]
        Hook --> Handler["handle_import_func()"]
        Handler --> Table["import_table Lookup"]
        Table --> PyAPI["Python API Implementation"]
    end
```

Sources: [speakeasy/windows/winemu.py:103-104](), [speakeasy/windows/common.py:47](), [speakeasy/windows/loaders.py:188]()

## Memory and Structure Management

The emulator manages several Windows-specific structures and memory regions:

*   **PEB/TEB**: Subclasses must implement `alloc_peb` to place the Process Environment Block [speakeasy/windows/winemu.py:63-66]().
*   **GDT**: Segment registers (`fs`, `gs`) are configured to point to TEB structures to support thread-local storage and SEH [speakeasy/windows/winemu.py:130-131]().
*   **Reserved Ranges**: Specific high-memory ranges are reserved for return addresses and internal callbacks [speakeasy/windows/common.py:36-48]().

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `EMU_RETURN_ADDR` | `0xFEEDF000` | Generic return address for entry points [speakeasy/windows/common.py:43](). |
| `EXIT_RETURN_ADDR` | `0xFEEDF001` | Address used to signal thread/process exit [speakeasy/windows/common.py:44](). |
| `SEH_RETURN_ADDR` | `0xFEEDF004` | Return address for exception handlers [speakeasy/windows/common.py:45](). |
| `IMPORT_HOOK_ADDR` | `0xFEEDF00C` | Base address for IAT sentinels [speakeasy/windows/common.py:47](). |

## Exception Handling (SEH/VEH)

The emulator tracks SEH frames and VEH handlers to simulate Windows exception dispatching.

*   **VEH**: Handlers registered via `AddVectoredExceptionHandler` are stored in `self.veh_handlers` [speakeasy/windows/winemu.py:113]().
*   **SEH**: The emulator tracks the last fault and repeat counts to prevent infinite exception loops during anti-debugging attempts [speakeasy/windows/winemu.py:127-128]().
*   **Dispatch**: When a fault occurs, the emulator attempts to locate a handler in the current thread's SEH chain (via the TEB) or the global VEH list.

Sources: [speakeasy/windows/winemu.py:113-128](), [speakeasy/windows/common.py:45]()

---

# Page: User-Mode Emulation

# User-Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)
- [speakeasy/windows/win32.py](speakeasy/windows/win32.py)
- [speakeasy/winenv/api/winapi.py](speakeasy/winenv/api/winapi.py)
- [tests/test_dlls.py](tests/test_dlls.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_get_proc_address.py](tests/test_get_proc_address.py)
- [tests/test_module_name_normalization.py](tests/test_module_name_normalization.py)

</details>



This page describes the user-mode Windows emulation subsystem implemented by the `Win32Emulator` class. This component handles emulation of user-mode PE executables (EXE), dynamic-link libraries (DLL), and position-independent shellcode. For kernel-mode driver emulation, see [Kernel-Mode Emulation](#2.4).

## Overview

The `Win32Emulator` extends `WindowsEmulator` to provide user-mode specific functionality including Process Environment Block (PEB) and Thread Environment Block (TEB) initialization, DLL entry point handling, export function emulation, and shellcode execution. It orchestrates the complete lifecycle of user-mode binary execution from loading through entry point execution to cleanup.

**Sources:** [speakeasy/windows/win32.py:29-808]()

---

## Win32Emulator Class Structure

The `Win32Emulator` class serves as the primary interface for user-mode emulation:

Title: Win32Emulator Class Hierarchy
```mermaid
classDiagram
    class BinaryEmulator {
        <<abstract>>
        +mem_map()
        +mem_read()
        +mem_write()
        +set_hooks()
    }
    
    class WindowsEmulator {
        <<abstract>>
        +load_image()
        +init_peb()
        +init_teb()
        +handle_import_func()
        +api: WindowsApi
        +om: ObjectManager
    }
    
    class Win32Emulator {
        +peb_addr: int
        +sessman: SessionManager
        +com: COM
        +load_module()
        +load_shellcode()
        +run_module()
        +run_shellcode()
        +alloc_peb()
        +setup()
        +exit_process()
    }
    
    BinaryEmulator <|-- WindowsEmulator
    WindowsEmulator <|-- Win32Emulator
```

**Key Attributes:**
- `peb_addr`: Address of the Process Environment Block in emulated memory. [speakeasy/windows/win32.py:38-38]()
- `sessman`: `SessionManager` instance for desktop and window management. [speakeasy/windows/win32.py:41-41]()
- `com`: `COM` subsystem for Component Object Model support. [speakeasy/windows/win32.py:42-42]()
- `heap_allocs`: List of heap allocations tracked for cleanup. [speakeasy/windows/win32.py:39-39]()

**Sources:** [speakeasy/windows/win32.py:29-43](), [speakeasy/windows/winemu.py:45-56]()

---

## Module Loading

### PE File Loading

The `load_module()` method handles loading of PE executables and DLLs:

Title: PE Loading Data Flow
```mermaid
flowchart TD
    Start["load_module(path, data)"] --> Init["_init_name()"]
    Init --> ReadFile["Read file data if path provided"]
    ReadFile --> MakePath["_make_emu_path()"]
    MakePath --> AddFile["fileman.add_existing_file()"]
    AddFile --> SetMeta["_set_input_metadata()"]
    SetMeta --> CreateLoader["PeLoader(path, data)"]
    CreateLoader --> MakeImage["loader.make_image()"]
    MakeImage --> LoadImg["load_image(image)"]
    LoadImg --> SetArgs["set_func_args(stack_base, return_hook)"]
    SetArgs --> Return["Return RuntimeModule"]
```

The loader performs these steps:
1. **Name initialization**: Determines module name from path or generates hash for in-memory samples. [speakeasy/windows/win32.py:163-163]()
2. **File system registration**: Adds file to emulated file system via `FileManager`. [speakeasy/windows/win32.py:171-171]()
3. **Metadata extraction**: Extracts PE metadata (arch, file type, hash) for profiling via `_set_input_metadata`. [speakeasy/windows/win32.py:194-222]()
4. **PE parsing**: Uses `PeLoader` to parse headers, sections, imports, and exports. [speakeasy/windows/win32.py:175-175]()
5. **Image creation**: Constructs `Image` object with memory regions and import/export tables. [speakeasy/windows/win32.py:176-176]()
6. **Memory mapping**: `load_image()` maps sections, patches IAT, sets permissions. [speakeasy/windows/win32.py:180-180]()
7. **Stack initialization**: Sets up return hook for controlled execution termination. [speakeasy/windows/win32.py:181-182]()

**Sources:** [speakeasy/windows/win32.py:162-186](), [speakeasy/windows/win32.py:188-222]()

### Shellcode Loading

The `load_shellcode()` method handles position-independent code:

Title: Shellcode Loading Logic
```mermaid
flowchart TD
    Start["load_shellcode(path, arch, data)"] --> InitName["_init_name(path, data)"]
    InitName --> NormArch["Normalize arch string to ARCH_X86/AMD64"]
    NormArch --> ReadData["Read shellcode bytes if needed"]
    ReadData --> Hash["Calculate SHA256 hash"]
    Hash --> CreateLoader["ShellcodeLoader(data, arch)"]
    CreateLoader --> MakeImage["loader.make_image()"]
    MakeImage --> LoadImg["load_image(image)"]
    LoadImg --> SetMeta["Set profiler metadata"]
    SetMeta --> Return["Return shellcode address"]
```

Key differences from PE loading:
- No import table patching (shellcode is typically self-contained).
- Single contiguous memory region with RWX permissions.
- Module name set to SHA256 hash for tracking. [speakeasy/windows/win32.py:384-384]()
- Returns base address for use with `run_shellcode()`. [speakeasy/windows/win32.py:410-410]()

**Sources:** [speakeasy/windows/win32.py:369-410]()

---

## Process Environment Block (PEB) Initialization

The PEB is a critical Windows structure containing process-wide state. The `alloc_peb()` method initializes this structure:

### PEB Memory Layout

Title: PEB and Loader Data Structures
```mermaid
graph TB
    subgraph "FS/GS Segment"
        FS["fs:[0x30] (x86)<br/>gs:[0x60] (x64)"] -->|points to| PEB_PTR["PEB Pointer"]
    end
    
    subgraph "PEB Structure"
        PEB_PTR --> PEB["PEB<br/>Process Environment Block"]
        PEB --> ImageBase["ImageBaseAddress"]
        PEB --> OSVer["OSMajorVersion/OSMinorVersion"]
        PEB --> Ldr["Ldr → PEB_LDR_DATA"]
    end
    
    subgraph "PEB_LDR_DATA"
        Ldr --> LdrData["PEB_LDR_DATA"]
        LdrData --> InLoad["InLoadOrderModuleList"]
        LdrData --> InMem["InMemoryOrderModuleList"]
        LdrData --> InInit["InInitializationOrderModuleList"]
    end
    
    subgraph "Module Lists"
        InLoad --> Entries["LDR_DATA_TABLE_ENTRY[]<br/>ntdll.dll<br/>kernel32.dll<br/>kernelbase.dll<br/>user modules"]
    end
```

**Initialization Steps:**

1. **PEB_LDR_DATA allocation**: Reserve memory for loader data structure. [speakeasy/windows/win32.py:475-475]()
2. **PEB structure setup**: Initialize fields including image base and OS version. [speakeasy/windows/win32.py:483-488]()
3. **Core DLL loading**: Ensure `ntdll`, `kernel32`, `kernelbase` are loaded. [speakeasy/windows/win32.py:494-500]()
4. **Module list population**: Call `init_peb()` with ordered module list. [speakeasy/windows/win32.py:518-520]()

**Module Ordering:**
The `_ordered_peb_modules()` method establishes Windows-compatible module order:
- EXE modules first. [speakeasy/windows/win32.py:504-507]()
- Core DLLs (ntdll → kernel32 → kernelbase). [speakeasy/windows/win32.py:509-514]()
- User modules last. [speakeasy/windows/win32.py:516-516]()

**Sources:** [speakeasy/windows/win32.py:468-520](), [speakeasy/windows/winemu.py:724-733]()

---

## Thread Environment Block (TEB) Initialization

The TEB contains thread-local state including stack information and exception handlers. The `init_teb()` method initializes this structure:

### TEB Memory Layout

Title: TEB Architectural Mapping
```mermaid
graph LR
    subgraph "x86 Architecture"
        FS_REG["FS register"] -->|base address| FS_SEG["FS segment"]
        FS_SEG --> TEB_X86["TEB structure<br/>fs:[0x00]"]
        TEB_X86 --> ExcList["ExceptionList<br/>SEH chain"]
        TEB_X86 --> StackBase["StackBase"]
        TEB_X86 --> StackLimit["StackLimit"]
        TEB_X86 --> PEB_PTR_X86["PEB pointer<br/>fs:[0x30]"]
    end
    
    subgraph "x64 Architecture"
        GS_REG["GS register"] -->|base address| GS_SEG["GS segment"]
        GS_SEG --> TEB_X64["TEB structure<br/>gs:[0x00]"]
        TEB_X64 --> ExcList2["ExceptionList<br/>SEH chain"]
        TEB_X64 --> StackBase2["StackBase"]
        TEB_X64 --> StackLimit2["StackLimit"]
        TEB_X64 --> PEB_PTR_X64["PEB pointer<br/>gs:[0x60]"]
    end
```

The TEB is accessed differently based on architecture:
- **x86**: TEB accessible via `fs` segment register, PEB at `fs:[0x30]`. [speakeasy/windows/winemu.py:756-756]()
- **x64**: TEB accessible via `gs` segment register, PEB at `gs:[0x60]`. [speakeasy/windows/winemu.py:768-768]()

**Thread-Local Storage (TLS):**

The `init_tls()` method initializes implicit TLS if the module has a TLS directory. [speakeasy/windows/win32.py:320-321]()

**Sources:** [speakeasy/windows/winemu.py:735-770](), [speakeasy/windows/win32.py:320-321]()

---

## Entry Point Execution Flow

### Module Preparation

The `prepare_module_for_emulation()` method constructs the run queue:

Title: Execution Context (Run) Preparation
```mermaid
flowchart TD
    Start["prepare_module_for_emulation(module, all_entrypoints)"] --> CheckTLS{"TLS callbacks<br/>exist?"}
    
    CheckTLS -->|Yes| AddTLS["For each TLS callback:<br/>Add Run with<br/>type='tls_callback_N'<br/>args=[base, DLL_PROCESS_ATTACH, 0]"]
    CheckTLS -->|No| CheckType
    AddTLS --> CheckType
    
    CheckType{"Module<br/>type?"} -->|DLL| AddDllEntry["Add Run:<br/>type='dll_entry.DLL_PROCESS_ATTACH'<br/>start_addr=base+ep<br/>args=[base, DLL_PROCESS_ATTACH, 0]"]
    CheckType -->|EXE| AddExeEntry["Add Run:<br/>type='module_entry'<br/>start_addr=base+ep<br/>args=[dummy_args]"]
    
    AddDllEntry --> InitProc["init_container_process()"]
    AddExeEntry --> CheckExports
    InitProc --> CheckExports
    
    CheckExports{"all_entrypoints<br/>flag?"} -->|Yes| AddExports["For up to MAX_EXPORTS_TO_EMULATE:<br/>Add Run for each export<br/>type='export.{name}'<br/>ServiceMain gets argc/argv"]
    CheckExports -->|No| Done
    AddExports --> Done["Done"]
```

**Run Queue Structure:**

Each `Run` object represents an execution context:
- `type`: Descriptive name (e.g., "tls_callback_0", "dll_entry.DLL_PROCESS_ATTACH", "export.ServiceMainW"). [speakeasy/windows/win32.py:237-237](), [speakeasy/windows/win32.py:244-244]()
- `start_addr`: Virtual address to begin execution. [speakeasy/windows/win32.py:238-238]()
- `args`: Function arguments (TLS/DllMain get base + attach reason, exports get dummy args). [speakeasy/windows/win32.py:239-239]()
- `thread`: Associated thread object (set during execution).

**Sources:** [speakeasy/windows/win32.py:223-288]()

### Module Execution

The `run_module()` method orchestrates the complete execution lifecycle:

Title: Win32 Emulation Sequence
```mermaid
sequenceDiagram
    participant User
    participant Win32Emu as Win32Emulator
    participant Prep as prepare_module_for_emulation
    participant Queue as Run Queue
    participant PEB as PEB/TEB Init
    participant Start as start()
    
    User->>Win32Emu: run_module(module, all_entrypoints)
    Win32Emu->>Prep: prepare_module_for_emulation()
    Prep->>Queue: Add TLS callback runs
    Prep->>Queue: Add entry point run
    Prep->>Queue: Add export runs (if requested)
    
    Win32Emu->>Win32Emu: Create Process object
    Win32Emu->>Win32Emu: Create Thread object
    Win32Emu->>PEB: alloc_peb(curr_process)
    Win32Emu->>PEB: init_teb(thread, peb)
    
    Win32Emu->>Start: start()
    
    loop For each run in queue
        Start->>Start: _prepare_run_context()
        Start->>Start: Set PC to run.start_addr
        Start->>Start: emu_eng.start()
        Start->>Start: Execute until return_hook
        Start->>Start: on_run_complete()
    end
    
    Start->>Win32Emu: on_emu_complete()
    Win32Emu->>User: Emulation complete
```

**Process Context:**

If no process exists, `run_module()` creates one using `objman.Process`. [speakeasy/windows/win32.py:299-301]()

**Sources:** [speakeasy/windows/win32.py:290-348](), [speakeasy/windows/winemu.py:510-571]()

---

## Shellcode Execution

The `run_shellcode()` method provides a streamlined execution path for position-independent code:

### Shellcode Execution Flow

Title: Shellcode Run Lifecycle
```mermaid
flowchart TD
    Start["run_shellcode(sc_addr, stack_commit, offset)"] --> Validate["Validate sc_addr<br/>matches loaded module"]
    Validate --> AllocStack["alloc_stack(stack_commit)"]
    AllocStack --> SetArgs["set_func_args(stack_base, return_hook)"]
    SetArgs --> CreateRun["Create Run object:<br/>type='shellcode'<br/>start_addr=sc_addr+offset<br/>args=[4 dummy args]"]
    CreateRun --> InitProc["Create/get container process"]
    InitProc --> CreateThread["Create Thread object"]
    CreateThread --> AllocPEB["alloc_peb(curr_process)"]
    AllocPEB --> InitTEB["init_teb(thread, peb)"]
    InitTEB --> StartEmu["start()"]
```

**Differences from Module Execution:**

1. **No TLS callbacks**: Shellcode has no PE headers.
2. **Single run**: Only one execution context (no exports). [speakeasy/windows/win32.py:441-443]()
3. **Offset support**: Allows starting at offset into shellcode blob. [speakeasy/windows/win32.py:442-442]()
4. **Dummy arguments**: Pre-allocated argument memory regions. [speakeasy/windows/win32.py:433-439]()

**Sources:** [speakeasy/windows/win32.py:412-466]()

---

## Entry Point Types

### DLL Entry Points (DllMain)

DLL modules execute with `DLL_PROCESS_ATTACH` (value 1):

```c
BOOL DllMain(HINSTANCE hinstDLL, DWORD fdwReason, LPVOID lpvReserved)
// Arguments: [module_base, DLL_PROCESS_ATTACH, 0]
```

**Sources:** [speakeasy/windows/win32.py:244-246]()

### Service Entry Points (ServiceMain)

Exports named `ServiceMain*` receive specialized arguments via `build_service_main_args()`. [speakeasy/windows/win32.py:61-91]()

```c
void ServiceMainW(DWORD dwArgc, LPWSTR *lpszArgv)
```

The `build_service_main_args()` method constructs an argv-style array:
1. Allocates memory for pointer array + string data. [speakeasy/windows/win32.py:82-82]()
2. Encodes strings in appropriate charset (UTF-8 for `*A`, UTF-16LE for `*W`). [speakeasy/windows/win32.py:68-73]()
3. Writes string pointers followed by string data. [speakeasy/windows/win32.py:85-88]()
4. Returns `(argc, argv)` tuple. [speakeasy/windows/win32.py:91-91]()

**Sources:** [speakeasy/windows/win32.py:61-98](), [speakeasy/windows/win32.py:276-279]()

### Export Functions

Generic exports receive four dummy argument pointers:

```python
args = [mem_map(8, tag="emu.export_arg_%d" % i, base=0x41420000) for i in range(4)]
```

**Sources:** [speakeasy/windows/win32.py:264-282]()

---

## Setup and Initialization

The `setup()` method performs one-time initialization after the first module loads:

Title: Win32 Environment Setup
```mermaid
flowchart TD
    Start["setup()"] --> CreateOM["om = ObjectManager(emu=self)"]
    CreateOM --> SetupGDT["_setup_gdt(arch)"]
    SetupGDT --> SetupKUSER["setup_user_shared_data()"]
    SetupKUSER --> SetPtr["set_ptr_size(arch)"]
    SetPtr --> CalcPEB["Calculate peb_addr:<br/>fs+0x30 (x86)<br/>gs+0x60 (x64)"]
    CalcPEB --> CreateAPI["api = WindowsApi(self)"]
    CreateAPI --> AddSymlinks["Add configured symlinks"]
    AddSymlinks --> InitSys["init_sys_modules()"]
    InitSys --> InitUser["_init_user_modules_from_config()"]
```

**Global Descriptor Table (GDT):**

The `_setup_gdt()` method in `WindowsEmulator` configures segment registers for TEB access. [speakeasy/windows/winemu.py:640-722]()

**KUSER_SHARED_DATA:**

The `setup_user_shared_data()` method maps the shared kernel-user data page at fixed addresses (e.g., `0x7FFE0000`). [speakeasy/windows/winemu.py:486-498]()

**Sources:** [speakeasy/windows/win32.py:528-548](), [speakeasy/windows/winemu.py:640-722](), [speakeasy/windows/winemu.py:486-498]()

---

## System Component Integration

### Session Manager Integration

The `SessionManager` handles desktop, window station, and window management. [speakeasy/windows/win32.py:41-41]()

**Sources:** [speakeasy/windows/win32.py:41-42](), [speakeasy/windows/win32.py:114-119]()

### Last Error Handling

Thread-local error codes are managed via `set_last_error()` and `get_last_error()`:

```python
def set_last_error(self, code):
    if self.curr_thread:
        self.curr_thread.last_error = code
```

**Sources:** [speakeasy/windows/win32.py:100-112]()

---

## Memory Management

### Heap Allocation

The `heap_alloc()` method provides tracked heap allocations:

```python
def heap_alloc(self, size, heap="None"):
    addr = self.mem_map(size, base=None, tag=f"api.heap.{heap}")
    self.heap_allocs.append((addr, size, heap))
    return addr
```

**Sources:** [speakeasy/windows/win32.py:801-807]()

### Memory Layout Capture

On run completion, `_capture_memory_layout()` records the memory state including access statistics. [speakeasy/windows/win32.py:663-799]()

**Sources:** [speakeasy/windows/win32.py:663-799]()

---

## Exception Handling

### Structured Exception Handling (SEH)

Win32Emulator supports SEH through architecture-specific dispatching. [speakeasy/windows/winemu.py:2316-2406]()

**Vectored Exception Handlers (VEH):**

```python
def add_vectored_exception_handler(self, first, handler):
    if handler not in self.veh_handlers:
        self.veh_handlers.append(handler)
```

**Sources:** [speakeasy/windows/win32.py:121-133](), [speakeasy/windows/winemu.py:2316-2406]()

---

## Key Execution Differences: Module vs. Shellcode

| Aspect | Module (PE) | Shellcode |
|--------|-------------|-----------|
| **Loading** | `load_module()` | `load_shellcode()` |
| **Entry point** | Base + EP from PE header | User-specified offset |
| **Imports** | IAT patched with sentinels | No import handling |
| **TLS callbacks** | Executed before entry | N/A |
| **PEB/TEB** | Fully initialized | Initialized but minimal |
| **Exports** | Optionally emulated | N/A |
| **DllMain** | Called with attach reason | N/A |
| **Arguments** | Module-specific (DllMain, ServiceMain) | Generic dummy pointers |
| **Memory layout** | Sections with proper permissions | Single RWX region |

**Sources:** [speakeasy/windows/win32.py:162-186](), [speakeasy/windows/win32.py:369-410](), [speakeasy/windows/win32.py:223-288](), [speakeasy/windows/win32.py:412-466]()

---

# Page: Kernel-Mode Emulation

# Kernel-Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/driveman.py](speakeasy/windows/driveman.py)
- [speakeasy/windows/ioman.py](speakeasy/windows/ioman.py)
- [speakeasy/windows/kernel.py](speakeasy/windows/kernel.py)
- [speakeasy/windows/kernel_mods/volmgr.py](speakeasy/windows/kernel_mods/volmgr.py)
- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)

</details>



## Purpose and Scope

This document details the kernel-mode emulation capabilities of Speakeasy, a malware analysis framework. Kernel-mode emulation enables the analysis of Windows device drivers and other kernel components by providing a simulated Windows kernel environment. This page focuses on how Speakeasy implements this emulation layer, its architecture, and key components. For information about user-mode emulation, see [User-Mode Emulation]().

## Architecture Overview

Kernel-mode emulation is implemented by the `WinKernelEmulator` class. This class inherits from both `WindowsEmulator` and `IoManager`, combining base Windows emulation with I/O management capabilities specific to kernel drivers.

**Class Inheritance Hierarchy**

```mermaid
flowchart TB
    BinaryEmulator["BinaryEmulator<br/>(speakeasy/emulator.py)"]
    WindowsEmulator["WindowsEmulator<br/>(speakeasy/windows/winemu.py)"]
    IoManager["IoManager<br/>(speakeasy/windows/ioman.py)"]
    WinKernelEmulator["WinKernelEmulator<br/>(speakeasy/windows/kernel.py)"]
    
    BinaryEmulator --> WindowsEmulator
    WindowsEmulator --> WinKernelEmulator
    IoManager --> WinKernelEmulator
    
    style WinKernelEmulator stroke-width:2px
```

The `WinKernelEmulator` class adds kernel-specific state and functionality:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `drivers` | `list[objman.Driver]` | Loaded driver objects [speakeasy/windows/kernel.py:36]() |
| `pool_allocs` | `list[tuple]` | Kernel memory pool allocations [speakeasy/windows/kernel.py:37]() |
| `kernel_mode` | `bool` | Always `True` for kernel emulation [speakeasy/windows/kernel.py:39]() |
| `irql` | `int` | Current Interrupt Request Level (default PASSIVE_LEVEL) [speakeasy/windows/kernel.py:40]() |
| `delayed_runs` | `list[Run]` | Deferred execution contexts [speakeasy/windows/kernel.py:41]() |
| `system_time` | `int` | Emulated system time counter [speakeasy/windows/kernel.py:42]() |

Sources: [speakeasy/windows/kernel.py:25-43]()

## Core Components

**Kernel Emulation Component Architecture**

```mermaid
flowchart TB
    WinKernelEmulator["WinKernelEmulator"]
    
    subgraph ObjectManager["ObjectManager (om)"]
        Driver["objman.Driver"]
        Device["objman.Device"]
        Irp["objman.Irp"]
        Process["objman.Process<br/>(PID 4 = System)"]
    end
    
    subgraph KernelState["Kernel State"]
        SSDT["SSDT<br/>(ssdt_ptr)"]
        IDT["IDT<br/>(objman.IDT)"]
        IRQL["IRQL Level<br/>(irql attribute)"]
    end
    
    subgraph MemoryMgmt["Memory Management"]
        PoolAlloc["pool_alloc()<br/>NonPagedPool/PagedPool"]
        MemMap["mem_map()<br/>with process tagging"]
    end
    
    WinKernelEmulator --> ObjectManager
    WinKernelEmulator --> KernelState
    WinKernelEmulator --> MemoryMgmt
```

Sources: [speakeasy/windows/kernel.py:25-43](), [speakeasy/windows/kernel.py:68-85](), [speakeasy/windows/objman.py:73-128]()

### Driver Objects (`objman.Driver`)

Created via the `create_driver_object()` method, driver objects represent `DRIVER_OBJECT` structures in the Windows kernel [speakeasy/windows/objman.py:129-133]().

- **Major Function Table**: Initialized as a list of size `IRP_MJ_MAXIMUM_FUNCTION + 1` [speakeasy/windows/objman.py:139]().
- **Registry Path**: Automatically generated service path (e.g., `\Registry\Machine\System\CurrentControlSet\Services\...`) [speakeasy/windows/objman.py:152-166]().
- **Driver Section**: A linked list entry (`LdrDataTableEntry`) linking the driver into the system's loaded module list [speakeasy/windows/objman.py:171-222]().

Sources: [speakeasy/windows/kernel.py:68-85](), [speakeasy/windows/objman.py:129-147]()

### Device Objects (`objman.Device`)

Devices represent logical endpoints for I/O. The `WinKernelEmulator` manages these through `create_device_object()`. Each device includes a `DEVICE_OBJECT` structure and an optional device extension area [speakeasy/windows/objman.py:236-248]().

Sources: [speakeasy/windows/objman.py:236-280]()

### I/O Request Packets (`objman.Irp`)

IRPs are the primary mechanism for communication between the kernel and drivers. The `IoManager` class (inherited by `WinKernelEmulator`) directs I/O requests to specific module handlers [speakeasy/windows/ioman.py:7-15]().

| Method | IRP Major Function | Purpose |
|--------|-------------------|---------|
| `dev_ioctl` | `IRP_MJ_DEVICE_CONTROL` | Dispatches IOCTLs to emulated kernel modules [speakeasy/windows/ioman.py:17-32]() |

Sources: [speakeasy/windows/ioman.py:17-32](), [speakeasy/windows/kernel_mods/volmgr.py:26-41]()

## Loading and Execution Flow

**Driver Loading and Execution Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant WinKernelEmulator
    participant PeLoader
    participant DriverEntry
    
    Client->>WinKernelEmulator: load_module(path)
    WinKernelEmulator->>PeLoader: PeLoader(path)
    PeLoader->>WinKernelEmulator: make_image()
    WinKernelEmulator->>WinKernelEmulator: load_image(image)
    Note over WinKernelEmulator: Maps PE, patches IAT
    
    Client->>WinKernelEmulator: run_module(module)
    WinKernelEmulator->>WinKernelEmulator: create_driver_object(pe=module)
    Note over WinKernelEmulator: Sets up RegistryPath
    
    WinKernelEmulator->>DriverEntry: Run(EP_DRIVER_ENTRY)
    Note over DriverEntry: DriverEntry(PDRIVER_OBJECT, PUNICODE_STRING)
```

Sources: [speakeasy/windows/kernel.py:103-135](), [speakeasy/windows/kernel.py:246-296]()

### Module Loading (`load_module`)

The `load_module()` method performs:
1. **PE Parsing**: Uses `PeLoader` to create an image from raw data or file path [speakeasy/windows/kernel.py:128-129]().
2. **Path Normalization**: Drivers are virtually placed in `%SystemRoot%\drivers\` [speakeasy/windows/kernel.py:126]().
3. **Image Loading**: Calls `load_image()` to map sections into the emulated address space [speakeasy/windows/kernel.py:133]().

Sources: [speakeasy/windows/kernel.py:103-135]()

### Module Execution (`run_module`)

The `run_module()` method orchestrates the driver lifecycle:
1. **Object Creation**: Instantiates the `objman.Driver` and creates its registry service key [speakeasy/windows/kernel.py:252-259]().
2. **Entry Point Execution**: Queues the `DriverEntry` routine for execution [speakeasy/windows/kernel.py:284-290]().
3. **Dispatch Exploration**: If `all_entrypoints` is set, the emulator will attempt to call IRP dispatch routines and exported functions [speakeasy/windows/kernel.py:292-296]().

Sources: [speakeasy/windows/kernel.py:246-296]()

## Kernel Environment Setup

The `setup()` method initializes the core kernel structures [speakeasy/windows/kernel.py:96-101]().

### Interrupt Descriptor Table (IDT) and GDT
The emulator sets up the Global Descriptor Table (GDT) and Interrupt Descriptor Table (IDT) to handle hardware-level transitions and interrupts [speakeasy/windows/kernel.py:98-100]().

### System Service Descriptor Table (SSDT)
The SSDT is initialized to facilitate system calls. The emulator maps memory for the service table and sets the `NumberOfServices` [speakeasy/windows/kernel.py:589-596]().

Sources: [speakeasy/windows/kernel.py:96-101](), [speakeasy/windows/kernel.py:581-601]()

## Pool Memory Management

The `pool_alloc()` method simulates the Windows kernel pool allocator [speakeasy/windows/kernel.py:137-156]().

- **Pool Types**: Supports `NonPagedPool`, `PagedPool`, and `NonPagedPoolNx` [speakeasy/windows/kernel.py:142-149]().
- **Process Context**: All pool allocations are performed in the context of the **System process (PID 4)** [speakeasy/windows/kernel.py:151-153]().
- **Tracking**: Allocations are stored in `pool_allocs` for reporting and leak detection [speakeasy/windows/kernel.py:154]().

Sources: [speakeasy/windows/kernel.py:137-156]()

## Kernel API Handlers

Kernel-mode APIs are implemented in the `speakeasy/winenv/api/kernelmode/` directory.

### Example: Memory and Object Management
- **ExAllocatePoolWithTag**: Decodes the 4-byte pool tag and calls `emu.pool_alloc` [speakeasy/winenv/api/kernelmode/ntoskrnl.py:316-336]().
- **IoCreateDevice**: Validates the driver object, creates a new device object via the emulator, and writes the pointer back to the caller [speakeasy/winenv/api/kernelmode/ntoskrnl.py:403-432]().

### Example: I/O Manager
The `IoManager` class maintains a list of `emu_kmods` which are Python-based implementations of specific driver functionalities (e.g., `volmgr`) [speakeasy/windows/ioman.py:13-15](). When a driver or user-mode app issues an IOCTL, the `dev_ioctl` method routes the request to the appropriate `KernelModule` [speakeasy/windows/ioman.py:26-32]().

Sources: [speakeasy/windows/ioman.py:7-32](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:22-42]()

## IRQL Handling

The emulator tracks the Interrupt Request Level (IRQL) to ensure drivers are calling APIs at valid priority levels.
- **PASSIVE_LEVEL**: The default level for `DriverEntry` [speakeasy/windows/kernel.py:40]().
- **Accessors**: `get_current_irql()` and `set_current_irql()` allow API handlers to query or modify the level [speakeasy/windows/kernel.py:56-66]().

Sources: [speakeasy/windows/kernel.py:40-66]()

---

# Page: Hooking and Instrumentation

# Hooking and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/binemu.py](speakeasy/binemu.py)
- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/windows/winemu.py](speakeasy/windows/winemu.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)

</details>



Speakeasy employs a multi-tier hooking system designed to intercept execution at various levels of abstraction. This ranges from low-level CPU instruction monitoring via the underlying emulation engine to high-level Windows API interception using a "sentinel" pattern in the Import Address Table (IAT). The system is designed to be "lazy," allowing hooks to be registered and then applied only when the emulation engine starts.

## Multi-Tier Hook Architecture

The hooking infrastructure is primarily managed by the `BinaryEmulator` and extended by `WindowsEmulator`. It supports code, memory, interrupt, and API-level hooks.

```mermaid
flowchart TD
    subgraph "Engine Layer (Unicorn)"
        UC_HOOK["Unicorn Engine Hooks"]
    end

    subgraph "BinaryEmulator (Base)"
        BE_HOOKS["self.hooks (dict)"]
        BE_SET["set_hooks()"]
        BE_CODE["HOOK_CODE"]
        BE_MEM["HOOK_MEM_READ/WRITE/INVALID"]
        BE_INT["HOOK_INTERRUPT"]
    end

    subgraph "WindowsEmulator (OS Layer)"
        WE_SENTINEL["IAT Sentinels (0x70000000+)"]
        WE_API["API Hook Dispatcher"]
        WE_DYN["Dynamic Code Hooks"]
    end

    BE_SET -->|Register| UC_HOOK
    BE_CODE --> BE_HOOKS
    BE_MEM --> BE_HOOKS
    BE_INT --> BE_HOOKS
    WE_SENTINEL -->|PC Hits Sentinel| WE_API
    WE_API -->|Lookup| BE_HOOKS
```

Sources: [speakeasy/binemu.py:72-73](), [speakeasy/binemu.py:200-213](), [speakeasy/windows/winemu.py:103-104]()

## API Hooking via IAT Sentinels

Unlike traditional debuggers that use breakpoints (`INT 3`), Speakeasy hooks Windows APIs by patching the Import Address Table (IAT) of loaded modules with unique "sentinel" addresses. These addresses start at `0x70000000` (`IMPORT_HOOK_ADDR`).

1.  **Registration**: When a PE is loaded, `WindowsEmulator` assigns a unique sentinel address to every imported function [speakeasy/windows/winemu.py:103-104]().
2.  **Mapping**: The mapping between the sentinel address and the (Module, Function) pair is stored in `self.import_table` [speakeasy/windows/winemu.py:103]().
3.  **Execution**: When the CPU jumps to a sentinel address, it triggers an invalid memory access or a specific code hook.
4.  **Dispatch**: The emulator catches this, looks up the original API in the `import_table`, and dispatches the call to the appropriate `ApiHandler` [speakeasy/winenv/api/api.py:18-50]().

### The `apihook` Decorator

API handlers use the `@apihook` decorator to define metadata for intercepted functions, such as argument counts and calling conventions.

| Parameter | Description |
| :--- | :--- |
| `impname` | The name of the API as it appears in the export table. |
| `argc` | Number of arguments to pull from the stack/registers. |
| `conv` | Calling convention (e.g., `stdcall`, `cdecl`, `fastcall`). |
| `ordinal` | (Optional) The ordinal number if the function is exported by ordinal. |

Sources: [speakeasy/winenv/api/api.py:25-34](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:103-104]()

## Code and Memory Hooks

Speakeasy leverages the underlying engine (typically Unicorn) to provide fine-grained instrumentation.

### Hook Types
*   **Code Hooks (`HOOK_CODE`)**: Triggered before every instruction or within a specific range [speakeasy/binemu.py:205]().
*   **Memory Hooks**: Intercept `READ`, `WRITE`, and `FETCH` operations. Speakeasy also uses `HOOK_MEM_INVALID` to handle access to unmapped memory or sentinel addresses [speakeasy/binemu.py:206-208]().
*   **Interrupt Hooks (`HOOK_INTERRUPT`)**: Used to handle software interrupts like `INT 2E` or `SYSENTER` for system calls [speakeasy/binemu.py:209]().

### Lazy Registration Flow
Hooks are stored in the `self.hooks` dictionary and are not applied to the engine until `start()` is called.

```mermaid
sequenceDiagram
    participant App as User Script
    participant BE as BinaryEmulator
    participant UC as Unicorn Engine
    
    App->>BE: add_code_hook(callback, addr)
    Note over BE: Hook added to self.hooks[HOOK_CODE]
    App->>BE: start()
    BE->>BE: set_hooks()
    loop For each hook in self.hooks
        BE->>UC: hook_add(...)
    end
    BE->>UC: emu_start()
```

Sources: [speakeasy/binemu.py:158-168](), [speakeasy/binemu.py:200-213]()

## Dynamic Code Hooks

Malware often executes code from heap or stack memory. Speakeasy tracks memory writes to non-executable pages. If execution is later attempted on those pages, the `DynamicCodeHook` system triggers.

*   **Tracking**: `WindowsEmulator` monitors `VirtualAlloc` and `MapViewOfFile` calls.
*   **Detection**: When a code hook detects execution in a region previously marked as data, it logs a "Dynamic Code" event in the `Profiler` [speakeasy/profiler.py:106]().
*   **Instrumentation**: This allows Speakeasy to automatically begin disassembling and reporting on shellcode that was unpacked in memory.

Sources: [speakeasy/windows/winemu.py:106-107](), [speakeasy/profiler.py:106]()

## Implementation Details: `ApiHandler`

The `ApiHandler` class is the base for all DLL and Kernel module emulations (e.g., `ntoskrnl.exe`, `kernel32.dll`).

```mermaid
classDiagram
    class ApiHandler {
        +name: str
        +funcs: dict
        +data: dict
        +apihook(impname, argc, conv)
        +impdata(name)
        +mem_alloc(size)
        +read_unicode_string(addr)
    }
    class Ntoskrnl {
        +ObfDereferenceObject()
        +ZwClose()
        +DbgPrint()
    }
    ApiHandler <|-- Ntoskrnl
```

### Key Functions
*   **`__init__`**: Scans the class for methods decorated with `@apihook` and populates the `funcs` mapping [speakeasy/winenv/api/api.py:66-81]().
*   **`read_ansi_string` / `read_unicode_string`**: Helper methods to safely pull Windows strings from the emulated address space [speakeasy/winenv/api/api.py:169-185]().
*   **`queue_run`**: Allows a hook to schedule a new execution context (e.g., a new thread or a callback) [speakeasy/winenv/api/api.py:200-212]().

Sources: [speakeasy/winenv/api/api.py:18-50](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:22-30]()

---

# Page: API Emulation Layer

# API Emulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/__init__.py](speakeasy/winenv/api/kernelmode/__init__.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [speakeasy/winenv/api/usermode/__init__.py](speakeasy/winenv/api/usermode/__init__.py)
- [speakeasy/winenv/api/winapi.py](speakeasy/winenv/api/winapi.py)
- [tests/test_dlls.py](tests/test_dlls.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_get_proc_address.py](tests/test_get_proc_address.py)
- [tests/test_module_name_normalization.py](tests/test_module_name_normalization.py)

</details>



## Purpose and Scope

This page documents the API emulation layer, which provides Windows API emulation for both user-mode and kernel-mode code. This includes the import address table (IAT) patching mechanism, API call interception, and the base handler architecture.

For details on specific API modules (kernel32, ntdll, etc.), see the child pages: [Kernel32 API Handler](#3.1), [C Runtime and System APIs](#3.2), [User32 API Handler](#3.3), [Ntdll API Handler](#3.4), and [Kernel-Mode API Handlers](#3.5).

For information on the hook system more broadly, see [Hooking and Instrumentation](#2.5).

---

## System Overview

The API emulation layer operates by patching the Import Address Table (IAT) of PE files with sentinel values that trigger invalid memory access hooks. When emulated code attempts to call an imported function, the sentinel address triggers a hook, allowing Speakeasy to intercept the call, look up the target API, and dispatch it to the appropriate handler.

### Key Components

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `ApiHandler` | [speakeasy/winenv/api/api.py:18-212]() | Base class for all API handlers, provides utility methods |
| `WindowsApi` | [speakeasy/winenv/api/winapi.py:29-84]() | Manager class that loads and dispatches to specific API handlers |
| `_PeParser` | [speakeasy/windows/common.py:179-409]() | Parses PE files and patches import tables with sentinels |
| `WindowsEmulator` | [speakeasy/windows/winemu.py:45-1868]() | Manages import table and handles API dispatch |
| `IMPORT_HOOK_ADDR` | [speakeasy/windows/common.py:31]() | Starting address for sentinel values (0xFEEDFACE) |

**Sources:** [speakeasy/winenv/api/api.py:1-212](), [speakeasy/winenv/api/winapi.py:1-84](), [speakeasy/windows/common.py:1-409](), [speakeasy/windows/winemu.py:1-1868]()

---

## Import Address Table Patching

### Sentinel Mechanism

Import tables are patched with sequential sentinel values starting from `0xFEEDFACE`. Each sentinel maps to a `(dll_name, func_name)` tuple, stored in the `import_table` dictionary.

```mermaid
flowchart TB
    subgraph "PE Loading"
        PE["PE File on Disk"]
        PARSE["_PeParser<br/>Parse PE Structure"]
        IMPORTS["Extract Import Table<br/>{addr: (dll, func)}"]
    end
    
    subgraph "Sentinel Allocation"
        SENTINEL["Allocate Sentinel<br/>_alloc_sentinel()"]
        IMPTBL["import_table dict<br/>{sentinel: (dll, func)}"]
        NEXT["_next_sentinel<br/>Starts at 0xFEEDFACE"]
    end
    
    subgraph "IAT Patching"
        IAT["IAT Entry at addr"]
        PATCH["Write sentinel to IAT<br/>mapped_image[offset] = sentinel"]
        MAPPED["Patched PE in Memory"]
    end
    
    PE --> PARSE
    PARSE --> IMPORTS
    IMPORTS --> SENTINEL
    NEXT --> SENTINEL
    SENTINEL --> IMPTBL
    SENTINEL --> PATCH
    IAT --> PATCH
    PATCH --> MAPPED
    
    style SENTINEL fill:#f9f9f9
    style IMPTBL fill:#f9f9f9
    style PATCH fill:#f9f9f9
```

**Figure 1: Import Table Patching Process**

### Implementation Details

The `_PeParser` class patches imports during PE loading:

```python
# From _PeParser._patch_imports() in speakeasy/windows/common.py
for addr, imp in self.imports.items():
    tmp = bytearray(self.mapped_image)
    offset = addr - self.base
    tmp[offset : offset + self.ptr_size] = self.imp_id.to_bytes(self.ptr_size, "little")
    self.mapped_image = bytes(tmp)
    
    self.import_table.update({self.imp_id: imp})
    self.imp_id += self.imp_step
```

Each sentinel is allocated sequentially by the emulator:

```python
# From WindowsEmulator._alloc_sentinel() in speakeasy/windows/winemu.py
def _alloc_sentinel(self):
    addr = self._next_sentinel
    self._next_sentinel += self.get_ptr_size()
    return addr
```

**Sources:** [speakeasy/windows/common.py:324-343](), [speakeasy/windows/winemu.py:824-827](), [speakeasy/windows/winemu.py:98]()

---

## API Interception and Dispatch Flow

### Interception Mechanism

When emulated code calls an imported function, it fetches the IAT entry containing the sentinel value and attempts to execute code at that address. Since the sentinel is not mapped memory, this triggers an invalid memory access hook.

```mermaid
sequenceDiagram
    participant CODE as "Emulated Code"
    participant IAT as "Import Address Table"
    participant UC as "Unicorn Engine"
    participant HOOK as "Invalid Memory Hook"
    participant LOOKUP as "Import Table Lookup"
    participant DISPATCH as "API Dispatcher"
    participant HANDLER as "API Handler"
    
    CODE->>IAT: Fetch import entry
    IAT-->>CODE: Return sentinel (0xFEEDFACE+)
    CODE->>UC: Execute at sentinel address
    UC->>HOOK: Trigger invalid memory access
    HOOK->>LOOKUP: Look up sentinel in import_table
    LOOKUP-->>HOOK: Return (dll_name, func_name)
    HOOK->>DISPATCH: Dispatch API call
    DISPATCH->>HANDLER: Call handler.func_name(emu, argv, ctx)
    HANDLER-->>DISPATCH: Return result
    DISPATCH-->>CODE: Set return value, resume
```

**Figure 2: API Call Interception Sequence**

**Sources:** [speakeasy/windows/winemu.py:204-210](), [speakeasy/binemu.py:822-852]()

---

## ApiHandler Base Class

The `ApiHandler` class [speakeasy/winenv/api/api.py:18-212]() provides the foundation for all API emulation modules. It handles the registration of emulated functions and provides helper methods for interacting with the emulated environment.

### Handler Registration

Speakeasy uses an automated loading mechanism to discover API handlers:

```python
# From speakeasy/winenv/api/winapi.py:13-23
def autoload_api_handlers():
    api_handlers = []
    # ... iterates modules in usermode and kernelmode ...
    for clsname, clsobj in inspect.getmembers(modobj, inspect.isclass):
        if clsobj is not api.ApiHandler and issubclass(clsobj, api.ApiHandler):
            api_handlers.append((clsobj.name, clsobj))
    return tuple(api_handlers)
```

```mermaid
classDiagram
    class ApiHandler {
        +str name
        +dict funcs
        +dict data
        +Emulator emu
        +int ptr_size
        +apihook(impname, argc, conv, ordinal) decorator
        +impdata(impname) decorator
        +__init__(emu)
    }
    
    class Ntoskrnl {
        +name = "ntoskrnl"
        +ObfDereferenceObject()
        +ZwClose()
        +DbgPrint()
    }
    
    ApiHandler <|-- Ntoskrnl
```

**Figure 3: ApiHandler Class Hierarchy**

### Function Decoration

Methods are marked as API implementations using the `@apihook` decorator [speakeasy/winenv/api/api.py:25-34]():

```python
# From speakeasy/winenv/api/kernelmode/ntoskrnl.py:114-115
@apihook("ZwClose", argc=1)
def ZwClose(self, emu, argv, ctx: api.ApiContext = None):
    # ... implementation ...
```

The decorator stores metadata in the function's `__apihook__` attribute, which is processed during handler initialization [speakeasy/winenv/api/api.py:66-78]().

**Sources:** [speakeasy/winenv/api/api.py:18-112](), [speakeasy/winenv/api/winapi.py:13-26](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:22-125]()

### Utility Method Categories

The `ApiHandler` base class provides a standard interface for handlers to interact with the core emulator:

| Category | Methods | Purpose |
|----------|---------|---------|
| **Memory Access** | `mem_read`, `mem_write`, `mem_alloc`, `mem_free`, `mem_cast` | Basic memory operations [speakeasy/winenv/api/api.py:146-158]() |
| **String Handling** | `read_ansi_string`, `read_unicode_string`, `write_wide_string` | Helpers for Windows string types [speakeasy/winenv/api/api.py:169-198]() |
| **Execution** | `queue_run` | Schedules new execution contexts (threads/callbacks) [speakeasy/winenv/api/api.py:200-212]() |
| **Allocation** | `heap_alloc`, `pool_alloc` | Wrappers for OS-specific allocators [speakeasy/winenv/api/api.py:140-144]() |

**Sources:** [speakeasy/winenv/api/api.py:114-212]()

---

## Behavioral Profiling

Handlers are responsible for reporting high-level events to the `Profiler` [speakeasy/profiler.py:133-152](). When an API is intercepted, the emulator records an `ApiEvent` containing the function name, arguments, and return value.

```python
# From speakeasy/profiler.py:227-231
def record_api_event(self, run, pos: TracePosition, name, ret, argv):
    """
    Log a call to an OS API. This includes arguments, return address, and return value
    """
    run.num_apis += 1
    # ...
```

Specific handlers may also trigger specialized events like `FILE_OPEN` or `REG_WRITE` [speakeasy/profiler_events.py:12-29]() to provide granular behavioral analysis.

**Sources:** [speakeasy/profiler.py:133-234](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:16-17]()

---

## Summary

The API emulation layer provides transparent interception of Windows API calls through:

1. **IAT Patching**: Sentinel values (0xFEEDFACE+) replace import addresses.
2. **Invalid Memory Hook**: Sentinel access triggers interception via the Unicorn engine.
3. **Import Table Lookup**: Maps sentinel back to the original DLL and function name.
4. **Handler Dispatch**: `WindowsApi` [speakeasy/winenv/api/winapi.py:29]() routes calls to the correct `ApiHandler`.
5. **Event Profiling**: Intercepted calls are recorded by the `Profiler` for report generation.

This architecture allows Speakeasy to emulate complex OS behaviors while maintaining a clean separation between the CPU emulation and the Windows environment logic.

**Sources:** [speakeasy/winenv/api/api.py:18-212](), [speakeasy/winenv/api/winapi.py:29-84](), [speakeasy/windows/winemu.py:45-210](), [speakeasy/profiler.py:133-234]()

---

# Page: Kernel32 API Handler

# Kernel32 API Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/winenv/api/usermode/kernel32.py](speakeasy/winenv/api/usermode/kernel32.py)
- [speakeasy/winenv/defs/windows/kernel32.py](speakeasy/winenv/defs/windows/kernel32.py)
- [speakeasy/winenv/defs/windows/windows.py](speakeasy/winenv/defs/windows/windows.py)
- [tests/test_find_files.py](tests/test_find_files.py)

</details>



## Purpose and Scope

The Kernel32 API Handler emulates Windows `kernel32.dll` exported functions for user-mode execution. It provides over 200 API implementations covering process/thread management, memory allocation, file I/O, synchronization primitives, string operations, and system information queries. This handler enables malware samples to execute API calls that would normally interact with the Windows kernel.

For kernel-mode API emulation, see [Kernel-Mode API Handlers](3.5). For other user-mode APIs like User32 (windowing/GUI), see [User32 API Handler](3.3). For C runtime functions, see [C Runtime and System APIs](3.2).

Sources: [speakeasy/winenv/api/usermode/kernel32.py:47-52]()

---

## Architecture Overview

### Class Structure

```mermaid
graph TB
    ApiHandler["api.ApiHandler<br/>(Base Class)"]
    Kernel32["Kernel32<br/>kernel32.py"]
    
    ApiHandler -->|inherits| Kernel32
    
    subgraph "Initialization State"
        funcs["self.funcs: dict<br/>Function registry"]
        data["self.data: dict<br/>Data storage"]
        heaps["self.heaps: list<br/>Heap allocations"]
        atoms["self.local_atom_table: dict<br/>Atom ID → (string, refcount)"]
        handles["self.curr_handle: int<br/>Handle counter"]
        find_files["self.find_files: dict<br/>FindFile search state"]
        snapshots["self.snapshots: dict<br/>Toolhelp32 snapshots"]
        command_lines["self.command_lines: list<br/>Cached command line ptrs"]
        startup_info["self.startup_info: dict<br/>Process startup data"]
    end
    
    Kernel32 --> funcs
    Kernel32 --> data
    Kernel32 --> heaps
    Kernel32 --> atoms
    Kernel32 --> handles
    Kernel32 --> find_files
    Kernel32 --> snapshots
    Kernel32 --> command_lines
    Kernel32 --> startup_info
    
    subgraph "Counters"
        tick["self.tick_counter: int<br/>GetTickCount base"]
        perf["self.perf_counter: int<br/>QueryPerformanceCounter"]
    end
    
    Kernel32 --> tick
    Kernel32 --> perf
```

**Diagram: Kernel32 Class Structure and State Management**

The `Kernel32` class maintains several internal data structures to track emulated system state including heap allocations, file search operations, process snapshots, and global atom tables. Initialization occurs at [speakeasy/winenv/api/usermode/kernel32.py:56-78]().

Sources: [speakeasy/winenv/api/usermode/kernel32.py:47-79]()

### API Hook Registration

```mermaid
graph LR
    subgraph "Hook Declaration"
        decorator["@apihook decorator<br/>name, argc, conv"]
        method["API implementation<br/>method"]
    end
    
    decorator -->|decorates| method
    
    subgraph "Registration Process"
        get_attrs["__get_hook_attrs__"]
        registry["WindowsApi registry"]
    end
    
    method --> get_attrs
    get_attrs --> registry
    
    subgraph "Runtime Invocation"
        sentinel["Invalid memory access<br/>0xFEEDFACE+offset"]
        lookup["Import table lookup<br/>dll='kernel32'"]
        dispatch["Handler dispatch"]
    end
    
    registry --> lookup
    sentinel --> lookup
    lookup --> dispatch
    dispatch --> method
```

**Diagram: API Hook Registration and Invocation Flow**

Each API function is declared with the `@apihook` decorator specifying the function name, argument count, and calling convention. The decorator registers the handler with the `WindowsApi` system, which dispatches calls when the emulator encounters patched import table entries (sentinel values).

Sources: [speakeasy/winenv/api/usermode/kernel32.py:53-54]()

---

## Functional Categories

The Kernel32 handler implements functions across major categories including process management, memory handling, and file I/O.

| Category | Description | Key Code Entities |
|----------|-------------|-------------------|
| **Process/Thread** | Creation, enumeration, and control | `CreateProcess`, `CreateThread`, `CreateToolhelp32Snapshot` |
| **Memory** | Virtual memory and heap operations | `VirtualAlloc`, `VirtualProtect`, `HeapAlloc`, `GlobalAlloc` |
| **File I/O** | File creation, I/O, and searching | `CreateFile`, `ReadFile`, `WriteFile`, `FindFirstFile` |
| **Synchronization** | Mutexes, Events, and Wait functions | `CreateMutex`, `CreateEvent`, `WaitForSingleObject` |
| **Module/Library** | Dynamic library and symbol resolution | `LoadLibrary`, `GetProcAddress`, `GetModuleHandle` |
| **Resources** | PE resource lookup and loading | `FindResource`, `LoadResource`, `SizeofResource` |
| **Atoms** | Global/Local atom table management | `AddAtom`, `FindAtom`, `GetAtomName`, `DeleteAtom` |

Sources: [speakeasy/winenv/api/usermode/kernel32.py:47-241]()

---

## Process and Thread Management

```mermaid
graph TB
    subgraph "Process/Thread Creation"
        CreateProcess["CreateProcess"]
        CreateThread["CreateThread"]
        CreateRemoteThread["CreateRemoteThread"]
    end
    
    subgraph "Toolhelp Snapshots"
        CreateToolhelp32Snapshot["CreateToolhelp32Snapshot"]
        Process32First["Process32First"]
        Thread32First["Thread32First"]
        Module32First["Module32First"]
    end
    
    subgraph "Emulator Entities"
        emu_create_proc["emu.create_process()"]
        emu_create_thread["self.create_thread()"]
        snapshots_dict["self.snapshots"]
    end
    
    CreateProcess --> emu_create_proc
    CreateThread --> emu_create_thread
    CreateToolhelp32Snapshot --> snapshots_dict
    Process32First --> snapshots_dict
```

**Diagram: Process and Thread Management Code Space**

Process creation functions delegate to the emulator core. Thread creation allocates `Thread` objects and records profiler events for behavioral tracking. Toolhelp32 snapshot APIs provide enumeration of processes, threads, and loaded modules by populating the `self.snapshots` dictionary [speakeasy/winenv/api/usermode/kernel32.py:69]().

### Key Implementation Details

- **Process Snapshots**: `CreateToolhelp32Snapshot` stores snapshot state in `self.snapshots` dictionary keyed by handle. Each snapshot contains an index and list of processes/threads/modules.
- **Thread Injection Detection**: `CreateRemoteThread` distinguishes local vs. remote thread creation and records `THREAD_INJECT` events for cross-process injection [speakeasy/winenv/api/usermode/kernel32.py:28]().
- **Command Line Handling**: `GetCommandLine` caches command line pointers in `self.command_lines` to avoid repeated allocations [speakeasy/winenv/api/usermode/kernel32.py:73]().

Sources: [speakeasy/winenv/api/usermode/kernel32.py:66-74]()

---

## Memory Management

```mermaid
graph TB
    subgraph "Allocation APIs"
        VirtualAlloc["VirtualAlloc"]
        HeapAlloc["HeapAlloc"]
        GlobalAlloc["GlobalAlloc"]
    end
    
    subgraph "Memory Protection"
        VirtualProtect["VirtualProtect"]
        win_perms_to_emu["win_perms_to_emu_perms()"]
        emu_perms_to_win["emu_perms_to_win_perms()"]
    end
    
    subgraph "Memory Structures"
        MBI["MEMORY_BASIC_INFORMATION"]
        SYS_INFO["SYSTEM_INFO"]
    end
    
    subgraph "Core Integration"
        mem_alloc["self.mem_alloc()"]
        mem_protect["emu.mem_protect()"]
    end
    
    VirtualAlloc --> win_perms_to_emu
    win_perms_to_emu --> mem_alloc
    VirtualProtect --> mem_protect
```

**Diagram: Memory Management Logic Flow**

Memory management APIs translate Windows protection flags to emulator permissions using helper methods. Virtual memory allocations are tagged for tracking.

### Permission Conversion

Windows protection flags are converted to emulator permission bits:

| Windows Flag | Emulator Permission |
|--------------|-------------------|
| `PAGE_EXECUTE_READWRITE` | `PERM_MEM_RWX` |
| `PAGE_NOACCESS` | `PERM_MEM_NONE` |
| `PAGE_READONLY` | `PERM_MEM_READ` |
| `PAGE_READWRITE` | `PERM_MEM_WRITE` |

Conversion is performed by `win_perms_to_emu_perms()` at [speakeasy/winenv/api/usermode/kernel32.py:137-154]() and reversed by `emu_perms_to_win_perms()` at [speakeasy/winenv/api/usermode/kernel32.py:156-169]().

Sources: [speakeasy/winenv/api/usermode/kernel32.py:137-186](), [speakeasy/winenv/defs/windows/kernel32.py:113-123]()

---

## File I/O Operations

File operations delegate to the `FileManager` for emulated file system state.

- **File Creation**: `CreateFile` handles complex disposition logic (CREATE_NEW, OPEN_EXISTING, etc.) and records `FILE_CREATE` events [speakeasy/winenv/api/usermode/kernel32.py:19]().
- **File Search**: `FindFirstFile` and `FindNextFile` use iterator walkers stored in `self.find_files` to maintain search state across calls [speakeasy/winenv/api/usermode/kernel32.py:67]().
- **File Attributes**: Uses `WIN32_FIND_DATA` and `WIN32_FILE_ATTRIBUTE_DATA` structures to return metadata [speakeasy/winenv/defs/windows/kernel32.py:132-156]().

Sources: [speakeasy/winenv/api/usermode/kernel32.py:67](), [speakeasy/winenv/defs/windows/kernel32.py:132-156](), [tests/test_find_files.py:30-43]()

---

## Resource Handling

Resource APIs locate resources within loaded PE modules using the PE metadata's resource list.

- **Normalization**: `normalize_res_identifier()` handles the `MAKEINTRESOURCE` macro pattern where resource IDs can be either strings or 16-bit integers [speakeasy/winenv/api/usermode/kernel32.py:188-200]().
- **Lookup**: `find_resource()` searches PE metadata resources by type and name/ID [speakeasy/winenv/api/usermode/kernel32.py:202-233]().
- **Loading**: `LoadResource` and `LockResource` provide access to the raw data bytes within the PE image.

Sources: [speakeasy/winenv/api/usermode/kernel32.py:188-233]()

---

## Atom Table Management

The atom table maintains a reference-counted string registry.

```mermaid
graph TB
    subgraph "Atom Logic"
        AddAtom["AddAtom"]
        DeleteAtom["DeleteAtom"]
        FindAtom["FindAtom"]
    end
    
    subgraph "State"
        atom_table["self.local_atom_table"]
        curr_atom["self.curr_local_atom"]
    end
    
    subgraph "Helper Methods"
        add_local["add_local_atom()"]
        get_local["get_local_atom()"]
        del_local["delete_local_atom()"]
    end
    
    AddAtom --> add_local
    add_local --> get_local
    get_local --> atom_table
    DeleteAtom --> del_local
    del_local --> atom_table
```

**Diagram: Atom Table Management Flow**

- **Allocation**: New atoms are allocated sequential IDs starting from `0xC000` [speakeasy/winenv/api/usermode/kernel32.py:64-65]().
- **Reference Counting**: `add_local_atom()` increments the reference count if an atom already exists [speakeasy/winenv/api/usermode/kernel32.py:80-90]().
- **Deletion**: `delete_local_atom()` decrements the count and removes the entry only when the count reaches zero [speakeasy/winenv/api/usermode/kernel32.py:111-122]().

Sources: [speakeasy/winenv/api/usermode/kernel32.py:80-126]()

---

## Helper Utilities

### Handle Management
Simple handle allocation incrementing by 4 to simulate Windows handle alignment.
- `get_handle()`: Increments `self.curr_handle` and returns the new value [speakeasy/winenv/api/usermode/kernel32.py:127-129]().

### Heap Allocation
- `create_heap()`: Allocates a new heap structure and adds it to `self.heaps` [speakeasy/winenv/api/usermode/kernel32.py:131-135]().

### File Mapping
- `map_view_access_to_emu_perms()`: Converts `FILE_MAP_*` access flags to emulator memory permissions [speakeasy/winenv/api/usermode/kernel32.py:171-186]().

Sources: [speakeasy/winenv/api/usermode/kernel32.py:127-186]()

---

# Page: C Runtime and System APIs

# C Runtime and System APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/winenv/api/kernelmode/fwpkclnt.py](speakeasy/winenv/api/kernelmode/fwpkclnt.py)
- [speakeasy/winenv/api/usermode/advapi32.py](speakeasy/winenv/api/usermode/advapi32.py)
- [speakeasy/winenv/api/usermode/bcrypt.py](speakeasy/winenv/api/usermode/bcrypt.py)
- [speakeasy/winenv/api/usermode/com_api.py](speakeasy/winenv/api/usermode/com_api.py)
- [speakeasy/winenv/api/usermode/crypt32.py](speakeasy/winenv/api/usermode/crypt32.py)
- [speakeasy/winenv/api/usermode/msvcrt.py](speakeasy/winenv/api/usermode/msvcrt.py)
- [speakeasy/winenv/api/usermode/shell32.py](speakeasy/winenv/api/usermode/shell32.py)
- [speakeasy/winenv/api/usermode/shlwapi.py](speakeasy/winenv/api/usermode/shlwapi.py)
- [speakeasy/winenv/defs/windows/advapi32.py](speakeasy/winenv/defs/windows/advapi32.py)
- [speakeasy/winenv/defs/windows/iphlpapi.py](speakeasy/winenv/defs/windows/iphlpapi.py)

</details>



This page documents the implementation of critical API handler modules that emulate Windows system-level APIs: **Msvcrt** (C runtime library), **AdvApi32** (advanced Windows APIs), **Shell32** (Windows shell operations), **Shlwapi** (shell light-weight utility library), and specialized crypto handlers like **Bcrypt** and **Crypt32**. These handlers provide essential functionality for string manipulation, memory management, registry access, cryptography, service control, and shell operations.

## Handler Architecture Overview

The handlers covered in this page inherit from `ApiHandler` and follow the common API emulation pattern using the `@apihook` decorator to register function implementations.

```mermaid
graph TB
    subgraph "API Handler Hierarchy"
        APIBASE["ApiHandler<br/>(base class)"]
        MSVCRT["Msvcrt<br/>speakeasy/winenv/api/usermode/msvcrt.py"]
        ADVAPI["AdvApi32<br/>speakeasy/winenv/api/usermode/advapi32.py"]
        SHELL["Shell32<br/>speakeasy/winenv/api/usermode/shell32.py"]
        SHLW["Shlwapi<br/>speakeasy/winenv/api/usermode/shlwapi.py"]
        BCRYPT["Bcrypt<br/>speakeasy/winenv/api/usermode/bcrypt.py"]
    end
    
    subgraph "Msvcrt Categories"
        MSTR["String Operations<br/>strcpy, strcmp, mbstowcs_s"]
        MMEM["Memory Operations<br/>malloc, free, calloc"]
        MIO["File I/O Streams<br/>fopen, fread, fseek"]
        MEXCEPT["Exception Handling<br/>_except_handler4_common"]
    end
    
    subgraph "AdvApi32 Categories"
        AREG["Registry Operations<br/>RegOpenKeyEx, RegQueryValueEx"]
        ACRYPT["CryptoAPI<br/>CryptAcquireContext, CryptDecrypt"]
        ASVC["Service Control<br/>StartServiceCtrlDispatcher"]
    end
    
    subgraph "Shell & Utility Categories"
        SEXEC["Process Execution<br/>ShellExecute, ShellExecuteEx"]
        SFOLD["Special Folders<br/>SHGetFolderPath"]
        SUTIL["Path Utilities<br/>PathIsRelative, PathFindExtension"]
    end
    
    APIBASE --> MSVCRT
    APIBASE --> ADVAPI
    APIBASE --> SHELL
    APIBASE --> SHLW
    APIBASE --> BCRYPT
    
    MSVCRT --> MSTR
    MSVCRT --> MMEM
    MSVCRT --> MIO
    MSVCRT --> MEXCEPT
    
    ADVAPI --> AREG
    ADVAPI --> ACRYPT
    ADVAPI --> ASVC
    
    SHELL --> SEXEC
    SHELL --> SFOLD
    SHLW --> SUTIL
```

**Sources:** [speakeasy/winenv/api/usermode/msvcrt.py:38-66](), [speakeasy/winenv/api/usermode/advapi32.py:21-44](), [speakeasy/winenv/api/usermode/shell32.py:12-32](), [speakeasy/winenv/api/usermode/shlwapi.py:14-33]()

## Msvcrt Handler: C Runtime Library

The `Msvcrt` class [speakeasy/winenv/api/usermode/msvcrt.py:38-46]() implements functions from various versions of the C runtime.

### Handler State and Initialization
The handler maintains internal state to simulate a persistent C runtime environment:
- **Standard Streams**: `stdin` (0), `stdout` (1), and `stderr` (2) are initialized [speakeasy/winenv/api/usermode/msvcrt.py:51-53]().
- **File Streams**: A dictionary `file_streams` [speakeasy/winenv/api/usermode/msvcrt.py:63]() maps emulated stream pointers to underlying file handles.
- **Deterministic Randomness**: Uses `rand_int` [speakeasy/winenv/api/usermode/msvcrt.py:55]() for predictable `rand()` results.

### String and Memory Operations
Msvcrt provides core string manipulation and memory management:
- **Memory Allocation**: `malloc` and `calloc` wrap the internal heap management system [speakeasy/winenv/api/usermode/msvcrt.py:1151-1192]().
- **String Conversion**: `mbstowcs_s` handles multi-byte to wide character conversions, including bounds checking and truncation support [speakeasy/winenv/api/usermode/msvcrt.py:112-156]().
- **Comparison**: `_wcsnicmp` performs case-insensitive wide string comparisons up to a specified count [speakeasy/winenv/api/usermode/msvcrt.py:158-180]().

### Runtime Initialization
Functions like `__getmainargs` [speakeasy/winenv/api/usermode/msvcrt.py:206-207]() and `_acmdln` [speakeasy/winenv/api/usermode/msvcrt.py:75-76]() provide the emulated binary with command-line arguments and environment variables by reading from the emulator's configuration.

**Sources:** [speakeasy/winenv/api/usermode/msvcrt.py:38-270]()

## AdvApi32 Handler: Advanced Services and Crypto

The `AdvApi32` class [speakeasy/winenv/api/usermode/advapi32.py:21-30]() manages registry, cryptography, and service control.

### Registry Emulation
Registry functions interact with the `RegistryManager` (`emu.regman`):
- **Key Access**: `RegOpenKey` and `RegOpenKeyEx` resolve `HKEY` handles and record `REG_OPEN` events [speakeasy/winenv/api/usermode/advapi32.py:50-140]().
- **Data Retrieval**: `RegQueryValueEx` retrieves data from the emulated registry, handling buffer size checks and recording `REG_READ` events [speakeasy/winenv/api/usermode/advapi32.py:142-218]().
- **Data Modification**: `RegSetValueEx` updates registry values and triggers `REG_WRITE` events [speakeasy/winenv/api/usermode/advapi32.py:220-221]().

### Cryptography (CryptoAPI)
AdvApi32 implements legacy Windows CryptoAPI:
- **Hash Management**: Maintains `hash_objects` [speakeasy/winenv/api/usermode/advapi32.py:34]() to track active hashing contexts (MD5, SHA, etc.).
- **Encryption**: Uses `ARC4` from `Crypto.Cipher` [speakeasy/winenv/api/usermode/advapi32.py:6]() for RC4 operations often found in malware.

### Service Control
- **Service Dispatching**: `StartServiceCtrlDispatcher` [speakeasy/winenv/api/usermode/advapi32.py:622]() simulates the service control manager (SCM) by invoking service entry points in new threads.

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:21-221](), [speakeasy/winenv/defs/windows/advapi32.py:16-28]()

## Shell and Path Utilities

### Shell32
The `Shell32` class [speakeasy/winenv/api/usermode/shell32.py:12-17]() handles high-level shell operations:
- **Process Execution**: `ShellExecute` [speakeasy/winenv/api/usermode/shell32.py:61-62]() and `ShellExecuteEx` [speakeasy/winenv/api/usermode/shell32.py:103-104]() create new processes and record `PROC_CREATE` events.
- **Folder Resolution**: `SHGetFolderPath` [speakeasy/winenv/api/usermode/shell32.py:212-213]() resolves `CSIDL` constants to emulated file system paths (e.g., `AppData`, `Desktop`) [speakeasy/winenv/api/usermode/shell32.py:223-238]().
- **Command Line Parsing**: `CommandLineToArgv` [speakeasy/winenv/api/usermode/shell32.py:156-157]() splits command strings into argument arrays using `shlex` [speakeasy/winenv/api/usermode/shell32.py:172]().

### Shlwapi
The `Shlwapi` class [speakeasy/winenv/api/usermode/shlwapi.py:14-19]() provides light-weight path and string utilities:
- **Path Manipulation**: Functions like `PathFindExtension` [speakeasy/winenv/api/usermode/shlwapi.py:124-125](), `PathRemoveExtension` [speakeasy/winenv/api/usermode/shlwapi.py:187-188](), and `PathStripPath` [speakeasy/winenv/api/usermode/shlwapi.py:210-211]() perform string-based path parsing.
- **String Searching**: `StrStr` and `StrStrI` [speakeasy/winenv/api/usermode/shlwapi.py:62-93]() provide case-sensitive and case-insensitive substring searching within emulated memory.

**Sources:** [speakeasy/winenv/api/usermode/shell32.py:12-213](), [speakeasy/winenv/api/usermode/shlwapi.py:14-227]()

## Modern Cryptography Handlers

Speakeasy also supports modern Windows crypto libraries:

### Bcrypt (Best Cryptography)
The `Bcrypt` handler [speakeasy/winenv/api/usermode/bcrypt.py:10-15]() implements the CNG (Cryptography Next Generation) API:
- **Algorithm Providers**: `BCryptOpenAlgorithmProvider` [speakeasy/winenv/api/usermode/bcrypt.py:28-29]() initializes cryptographic contexts for specific algorithms (e.g., AES, RSA).
- **Key Import**: `BCryptImportKeyPair` [speakeasy/winenv/api/usermode/bcrypt.py:58-59]() handles importing keys from memory blobs, which are recorded as base64 artifacts [speakeasy/winenv/api/usermode/bcrypt.py:79]().

### Crypt32
The `Crypt32` handler [speakeasy/winenv/api/usermode/crypt32.py:12-16]() provides data transformation utilities:
- **Base64 Decoding**: `CryptStringToBinary` [speakeasy/winenv/api/usermode/crypt32.py:30-31]() decodes base64 strings commonly used for obfuscated payloads [speakeasy/winenv/api/usermode/crypt32.py:64]().

**Sources:** [speakeasy/winenv/api/usermode/bcrypt.py:10-89](), [speakeasy/winenv/api/usermode/crypt32.py:12-85]()

## Data Flow: From API Call to System State

The following diagram illustrates how a registry read operation flows from the emulated binary through the API handler into the internal Speakeasy managers.

```mermaid
sequenceDiagram
    participant B as Emulated Binary
    participant A as AdvApi32.RegQueryValueEx
    participant R as RegistryManager
    participant P as Profiler
    
    B->>A: call RegQueryValueEx(hKey, "InstallPath", ...)
    A->>R: reg_get_key(hKey)
    R-->>A: KeyObject
    A->>R: key.get_value("InstallPath")
    R-->>A: "C:\Program Files\..."
    A->>P: record_registry_access_event(REG_READ, data)
    A-->>B: ERROR_SUCCESS
```

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:142-218](), [speakeasy/profiler_events.py:14]()

## Summary of Key Classes and Functions

| Module | Key Class | Purpose | Primary Functions |
|--------|-----------|---------|-------------------|
| `msvcrt.py` | `Msvcrt` | C Runtime | `malloc`, `fopen`, `printf`, `mbstowcs_s` |
| `advapi32.py` | `AdvApi32` | System Services | `RegOpenKeyEx`, `CryptAcquireContext`, `StartServiceCtrlDispatcher` |
| `shell32.py` | `Shell32` | Windows Shell | `ShellExecute`, `SHGetFolderPath`, `CommandLineToArgv` |
| `shlwapi.py` | `Shlwapi` | Path Utilities | `PathFindExtension`, `StrStrI`, `PathIsRelative` |
| `bcrypt.py` | `Bcrypt` | Modern Crypto | `BCryptOpenAlgorithmProvider`, `BCryptImportKeyPair` |

**Sources:** [speakeasy/winenv/api/usermode/msvcrt.py:38](), [speakeasy/winenv/api/usermode/advapi32.py:21](), [speakeasy/winenv/api/usermode/shell32.py:12](), [speakeasy/winenv/api/usermode/shlwapi.py:14](), [speakeasy/winenv/api/usermode/bcrypt.py:10]()

---

# Page: User32 API Handler

# User32 API Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/com.py](speakeasy/windows/com.py)
- [speakeasy/winenv/api/usermode/comctl32.py](speakeasy/winenv/api/usermode/comctl32.py)
- [speakeasy/winenv/api/usermode/gdi32.py](speakeasy/winenv/api/usermode/gdi32.py)
- [speakeasy/winenv/api/usermode/msvfw32.py](speakeasy/winenv/api/usermode/msvfw32.py)
- [speakeasy/winenv/api/usermode/ole32.py](speakeasy/winenv/api/usermode/ole32.py)
- [speakeasy/winenv/api/usermode/oleaut32.py](speakeasy/winenv/api/usermode/oleaut32.py)
- [speakeasy/winenv/api/usermode/user32.py](speakeasy/winenv/api/usermode/user32.py)
- [speakeasy/winenv/defs/windows/com.py](speakeasy/winenv/defs/windows/com.py)
- [speakeasy/winenv/defs/windows/user32.py](speakeasy/winenv/defs/windows/user32.py)

</details>



## Purpose and Scope

The User32 API Handler is responsible for emulating Windows user interface-related functionality in the Speakeasy framework. It implements the Windows `user32.dll` API surface to allow analysis of malware interactions with Windows GUI components, window management, messaging systems, and input handling. This handler is critical for understanding how malware interacts with UI elements and user inputs, which may reveal social engineering tactics, screen capture capabilities, and keylogging behaviors.

This page focuses on the implementation of the User32 API Handler within the Speakeasy emulation framework.

Sources: [speakeasy/winenv/api/usermode/user32.py:28-48]()

## Architecture Overview

The following diagram illustrates how the User32 API Handler fits within the Speakeasy emulation framework and its relationship to the `SessionManager`:

```mermaid
flowchart TD
    subgraph "Emulation Core"
        Win32Emu["Win32Emulator"]
        APIHandler["WindowsApi (API Coordinator)"]
    end
    
    subgraph "API Handlers"
        User32Handler["User32 (UI API Handler)"]
        Kernel32Handler["Kernel32 Handler"]
        GDI32Handler["GDI32 Handler"]
    end
    
    subgraph "Supporting Components"
        SessionManager["SessionManager"]
        Desktops["Desktop Objects"]
        Windows["Window Objects"]
        WindowClasses["Window Classes"]
    end
    
    Win32Emu --> APIHandler
    APIHandler --> User32Handler
    APIHandler --> Kernel32Handler
    APIHandler --> GDI32Handler
    
    User32Handler --> SessionManager
    SessionManager --> Desktops
    SessionManager --> Windows
    SessionManager --> WindowClasses
    
    Malware["Malicious Binary"] --> |"Calls user32.dll functions"| Win32Emu
```

Sources: [speakeasy/winenv/api/usermode/user32.py:37-49](), [speakeasy/winenv/api/usermode/gdi32.py:6-13]()

## Implementation Details

The User32 API Handler is implemented as a Python class that inherits from the base `ApiHandler` class. It intercepts and emulates calls to the Windows `user32.dll` library, providing realistic responses to API calls without requiring the actual Windows operating system.

```mermaid
classDiagram
    class ApiHandler {
        +name: string
        +apihook: decorator
        +impdata: decorator
        +__init__(emu)
        +__get_hook_attrs__(self)
    }
    
    class User32 {
        +name: "user32"
        +funcs: dict
        +data: dict
        +window_hooks: dict
        +handle: int
        +win: object
        +handles: list
        +wndprocs: dict
        +timer_count: int
        +sessman: SessionManager
        +synthetic_async_keys: list
        +synthetic_hook_keys: list
        +__init__(emu)
        +get_handle()
        +get_synthetic_async_key_state(vkey)
        +emit_synthetic_keyboard_hook_event(emu, caller_argv)
        +find_string_resource_by_id(pe, uID)
    }
    
    ApiHandler <|-- User32
```

Sources: [speakeasy/winenv/api/usermode/user32.py:28-56]()

### Core Components

The User32 API Handler manages several key components through instance variables initialized in `__init__`:

| Component | Variable | Purpose |
|-----------|----------|---------|
| **Handle Management** | `self.handle`, `self.handles` | Generates and tracks unique handles via `get_handle()` |
| **Session Management** | `self.sessman` | `SessionManager` instance for desktops, window stations, and windows |
| **Window Procedures** | `self.wndprocs` | Maps window handles to window procedure addresses |
| **Window Hooks** | `self.window_hooks` | Stores registered hooks as `{handle: (idHook, lpfn, hmod)}` |
| **Timer Management** | `self.timer_count` | Tracks active timers for `WM_TIMER` message generation |
| **Synthetic Keyboard State** | `self.synthetic_async_keys` | Simulates keyboard input for `GetAsyncKeyState()` (Default: 'A', 'B', 'C') |
| **Synthetic Hook Events** | `self.synthetic_hook_keys` | Generates keyboard events for registered low-level hooks |

The `get_handle()` method provides monotonically increasing handles starting from 0, incremented by 4 to mimic Windows handle allocation.

Sources: [speakeasy/winenv/api/usermode/user32.py:37-61]()

## API Hooking Mechanism

The User32 API Handler uses the `@apihook` decorator to implement Windows API functions. This decorator registers the Python method as the handler for a specific Windows API function.

Example of an API hook implementation flow for window creation:

```mermaid
sequenceDiagram
    participant Malware
    participant Emulator as "Speakeasy Emulator"
    participant ApiCoord as "WindowsApi Coordinator"
    participant User32 as "User32 Handler"
    participant SessionMgr as "SessionManager"
    
    Malware->>Emulator: Call CreateWindowExA()
    Emulator->>ApiCoord: Intercept API call
    ApiCoord->>User32: Handle RegisterClassEx()
    User32->>SessionMgr: create_window_class()
    User32-->>ApiCoord: Return Atom
    Malware->>Emulator: Call CreateWindowExA()
    ApiCoord->>User32: Handle CreateWindowEx()
    User32->>SessionMgr: create_window(wn, cn)
    SessionMgr-->>User32: Return window handle
    User32-->>ApiCoord: Return handle
    ApiCoord-->>Emulator: Return API result
    Emulator-->>Malware: Return to caller
```

Sources: [speakeasy/winenv/api/usermode/user32.py:177-197](), [speakeasy/winenv/api/usermode/user32.py:317-348]()

## Key API Categories and Functions

### Window Management

| Function | Purpose | Implementation Notes |
|----------|---------|---------------------|
| `RegisterClassEx` | Registers a window class | Parses `WNDCLASSEX` structure, calls `sessman.create_window_class()` |
| `CreateWindowEx` | Creates a new window | Reads class and window names, calls `sessman.create_window()` |
| `ShowWindow` | Makes window visible | Always returns 1 (success) without rendering |
| `GetDesktopWindow` | Gets desktop window handle | Returns handle from `sessman.get_current_desktop().desktop_window` |
| `UpdateWindow` | Updates window content | Calls window procedure with `WM_PAINT` if registered via `setup_callback()` |
| `SetWindowLong` | Sets window attributes | Stores window procedure if `nIndex == GWL_WNDPROC` |
| `GetWindowText` | Gets window title text | Writes synthetic text "speakeasy window" to buffer |

Sources: [speakeasy/winenv/api/usermode/user32.py:113-123](), [speakeasy/winenv/api/usermode/user32.py:177-197](), [speakeasy/winenv/api/usermode/user32.py:268-285](), [speakeasy/winenv/api/usermode/user32.py:317-348](), [speakeasy/winenv/api/usermode/user32.py:780-800](), [speakeasy/winenv/api/usermode/user32.py:934-949]()

### Message Processing

The User32 API Handler emulates the Windows message queue system with sophisticated message generation:

| Function | Purpose | Implementation Notes |
|----------|---------|---------------------|
| `GetMessage` | Retrieves messages from queue | Pops from thread's `message_queue`, generates `WM_TIMER` if timers active, or synthesizes keyboard hook events |
| `SendMessage` | Sends a message directly | Sets PC to window procedure if handle exists in `wndprocs` |
| `PeekMessage` | Non-blocking message check | Always returns False (no messages available) |
| `DispatchMessage` | Dispatches message | Parses `MSG` structure, returns 0 |

The `GetMessage` implementation demonstrates multi-tier message generation: thread queue → timer messages → synthetic keyboard hook events.

Sources: [speakeasy/winenv/api/usermode/user32.py:591-601](), [speakeasy/winenv/api/usermode/user32.py:681-720](), [speakeasy/winenv/api/usermode/user32.py:731-743]()

### Dialog and Resource Management

| Function | Purpose | Implementation Notes |
|----------|---------|---------------------|
| `MessageBox` | Displays a message dialog | Reads text and caption strings, returns `IDCANCEL` (2) |
| `LoadString` | Loads a string resource | Calls `find_string_resource_by_id()` to search PE metadata |
| `CreateDialogIndirectParam` | Creates modeless dialog | Calls dialog procedure with `WM_INITDIALOG` via `setup_callback()` |

Sources: [speakeasy/winenv/api/usermode/user32.py:363-383](), [speakeasy/winenv/api/usermode/user32.py:401-455](), [speakeasy/winenv/api/usermode/user32.py:971-993]()

## Session Management Integration

The User32 API Handler integrates with the `SessionManager` component to maintain consistent state for desktop objects, window stations, windows, and window classes.

Key integration points:
- **Desktop access**: `GetDesktopWindow` retrieves desktop via `sessman.get_current_desktop().desktop_window`.
- **Window creation**: `CreateWindowEx` delegates to `sessman.create_window`.
- **Class registration**: `RegisterClassEx` calls `sessman.create_window_class`.
- **Device context**: `GetDC` obtains device context from session manager.

Sources: [speakeasy/winenv/api/usermode/user32.py:49](), [speakeasy/winenv/api/usermode/user32.py:113-123](), [speakeasy/winenv/api/usermode/user32.py:165-175](), [speakeasy/winenv/api/usermode/user32.py:177-197](), [speakeasy/winenv/api/usermode/user32.py:317-348]()

## Synthetic Input Generation

Speakeasy generates synthetic keyboard input to trigger malware behavior that depends on user interaction.

**Synthetic Keyboard State**
The handler maintains synthetic keyboard state with predefined virtual key codes (0x41, 0x42, 0x43). When malware calls `GetAsyncKeyState`, the implementation returns `0x8001` (key pressed and toggled) for the current synthetic key, advancing the index.

**Synthetic Hook Event Generation**
For keyboard hooks registered via `SetWindowsHookEx(WH_KEYBOARD_LL, ...)`, the `GetMessage` implementation can synthesize keyboard events:

```mermaid
sequenceDiagram
    participant Malware
    participant GetMessage["GetMessage()"]
    participant EmitSynthetic["emit_synthetic_keyboard_hook_event()"]
    participant HookProc["Hook Procedure (lpfn)"]
    
    Malware->>GetMessage: GetMessage(lpMsg, ...)
    GetMessage->>EmitSynthetic: Synthesize keyboard event
    EmitSynthetic->>EmitSynthetic: Find WH_KEYBOARD_LL hook
    EmitSynthetic->>EmitSynthetic: Create KBDLLHOOKSTRUCT
    EmitSynthetic->>EmitSynthetic: Allocate kbd_ptr in memory
    EmitSynthetic->>HookProc: setup_callback(lpfn, (0, wparam, kbd_ptr))
    HookProc-->>EmitSynthetic: Return
    EmitSynthetic-->>GetMessage: Return (wparam, vkey)
    GetMessage-->>Malware: Return True
```

Sources: [speakeasy/winenv/api/usermode/user32.py:50-53](), [speakeasy/winenv/api/usermode/user32.py:63-71](), [speakeasy/winenv/api/usermode/user32.py:79-105](), [speakeasy/winenv/api/usermode/user32.py:470-479](), [speakeasy/winenv/api/usermode/user32.py:681-720]()

## Auxiliary Handlers (GDI32, OLE32, COM)

User32 operations often interact with other subsystems:

- **GDI32**: Handles graphics operations like `CreateBitmap`, `BitBlt`, and `SelectObject` for window rendering simulation.
- **OLE32/OLEAut32**: Provides COM support via `CoCreateInstance` and `SysAllocString` for malware using COM-based UI or automation.
- **COM**: The `COM` manager handles interface mapping and method hooking for objects like `IWbemLocator`.

Sources: [speakeasy/winenv/api/usermode/gdi32.py:30-41](), [speakeasy/winenv/api/usermode/ole32.py:98-132](), [speakeasy/winenv/api/usermode/oleaut32.py:18-42](), [speakeasy/windows/com.py:10-65]()

---

# Page: Ntdll API Handler

# Ntdll API Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/winenv/api/usermode/ntdll.py](speakeasy/winenv/api/usermode/ntdll.py)
- [speakeasy/winenv/api/usermode/psapi.py](speakeasy/winenv/api/usermode/psapi.py)
- [speakeasy/winenv/api/usermode/winmm.py](speakeasy/winenv/api/usermode/winmm.py)
- [speakeasy/winenv/defs/nt/ddk.py](speakeasy/winenv/defs/nt/ddk.py)
- [speakeasy/winenv/defs/nt/ntoskrnl.py](speakeasy/winenv/defs/nt/ntoskrnl.py)
- [tests/test_process_parameters.py](tests/test_process_parameters.py)

</details>



## Purpose and Scope

The Ntdll API Handler emulates native Windows API functions exported by `ntdll.dll`, the lowest-level user-mode library in Windows that provides direct access to the Windows NT kernel. This handler implements native API functions focused on module loading, exception handling, memory operations, status code conversions, and process information querying.

In addition to `ntdll.dll`, this section covers secondary support handlers for `psapi.dll` (Process Status API) and `winmm.dll` (Windows Multimedia API), which provide specialized system-level introspection and timing capabilities.

For higher-level Windows API functions, see [Kernel32 API Handler](3.1). For kernel-mode native functions (Nt*/Zw* syscalls), see [Kernel-Mode API Handlers](3.5). For C runtime functions, see [C Runtime and System APIs](3.2).

**Sources:** [speakeasy/winenv/api/usermode/ntdll.py:13-22](), [speakeasy/winenv/api/usermode/psapi.py:8-12](), [speakeasy/winenv/api/usermode/winmm.py:6-13]()

---

## Architecture and Integration

### Handler Class Structure

```mermaid
graph TB
    subgraph "Handler Hierarchy"
        ApiHandler["ApiHandler<br/>(base class)"]
        Ntdll["Ntdll<br/>(ntdll.py)"]
        Psapi["Psapi<br/>(psapi.py)"]
        Winmm["Winmm<br/>(winmm.py)"]
    end
    
    subgraph "Emulator Integration"
        Emu["Emulator Instance"]
        WindowsApi["WindowsApi Registry"]
    end
    
    subgraph "Hook Mechanism"
        Decorator["@apihook decorator"]
        FuncRegistry["funcs dict"]
        DataRegistry["data dict"]
    end
    
    ApiHandler --> Ntdll
    ApiHandler --> Psapi
    ApiHandler --> Winmm
    
    Ntdll --> Decorator
    Psapi --> Decorator
    Winmm --> Decorator
    
    Decorator --> FuncRegistry
    
    Emu --> Ntdll
    WindowsApi --> Ntdll
    
    style Ntdll fill:none,stroke:#333,stroke-width:2px
    style Psapi fill:none,stroke:#333,stroke-width:2px
```

The `Ntdll` class is defined at [speakeasy/winenv/api/usermode/ntdll.py:13-32]() and inherits from `api.ApiHandler`. It follows the standard API handler pattern used throughout the emulation layer. Similarly, `Psapi` [speakeasy/winenv/api/usermode/psapi.py:8-19]() and `Winmm` [speakeasy/winenv/api/usermode/winmm.py:6-19]() provide specialized stubs.

**Sources:** [speakeasy/winenv/api/usermode/ntdll.py:13-32](), [speakeasy/winenv/api/usermode/psapi.py:8-19](), [speakeasy/winenv/api/usermode/winmm.py:6-19]()

---

### Kernel Function Delegation

```mermaid
graph LR
    subgraph "User Mode Space"
        Binary["Emulated Binary"]
        NtdllHandler["Ntdll Handler<br/>(ntdll.py)"]
    end
    
    subgraph "Kernel Mode Space"
        NtoskrnlHandler["Ntoskrnl Handler<br/>(ntoskrnl.py)"]
    end
    
    Binary -->|"LdrLoadDll"| NtdllHandler
    Binary -->|"NtCreateFile"| NtoskrnlHandler
    
    NtdllHandler -.->|"Fallback for<br/>unsupported Nt* calls"| NtoskrnlHandler
```

The handler documentation explicitly states that unsupported functions in Ntdll may be handled by the kernel export handler (`ntoskrnl`). This provides a fallback mechanism for native API functions not explicitly implemented in the user-mode handler.

**Sources:** [speakeasy/winenv/api/usermode/ntdll.py:14-18]()

---

## API Function Categories

### Module Loading and Resolution (Ldr)

#### LdrLoadDll
The primary native module loading function. It reads the `UNICODE_STRING` structure [speakeasy/winenv/defs/nt/ntoskrnl.py:26-32]() to get the requested DLL name, normalizes it, and calls the emulator's `load_library()` [speakeasy/winenv/api/usermode/ntdll.py:83-132]().

#### LdrGetProcedureAddress
Resolves exported function addresses. It reads the `PANSI_STRING` (mapped to `ntos.STRING` [speakeasy/winenv/defs/nt/ntoskrnl.py:43-49]()) and iterates through the PEB module list to find the matching module and resolve the export via `emu.get_proc()` [speakeasy/winenv/api/usermode/ntdll.py:134-167]().

**Sources:** [speakeasy/winenv/api/usermode/ntdll.py:83-167](), [speakeasy/winenv/defs/nt/ntoskrnl.py:26-49]()

### Exception Handling

#### Vectored Exception Handlers
`RtlAddVectoredExceptionHandler` and `RtlRemoveVectoredExceptionHandler` allow applications to intercept exceptions before SEH. The handler interacts with the emulator's core exception management via `emu.add_vectored_exception_handler()` and `emu.remove_vectored_exception_handler()` [speakeasy/winenv/api/usermode/ntdll.py:49-81]().

**Sources:** [speakeasy/winenv/api/usermode/ntdll.py:49-81]()

### Process and System Information (PSAPI)

The `Psapi` handler provides introspection into running processes and loaded modules, which is often used by malware for process hollowing or injection target discovery.

| Function | Implementation Detail |
|----------|-----------------------|
| `EnumProcesses` | Iterates `emu.get_processes()` and writes PIDs to memory [speakeasy/winenv/api/usermode/psapi.py:55-73](). |
| `EnumProcessModules` | Retrieves module base addresses for a process handle [speakeasy/winenv/api/usermode/psapi.py:75-97](). |
| `GetModuleBaseName` | Returns the filename (e.g., `calc.exe`) of a module [speakeasy/winenv/api/usermode/psapi.py:99-128](). |
| `GetModuleFileNameEx`| Returns the full path of a module [speakeasy/winenv/api/usermode/psapi.py:130-159](). |

**Sources:** [speakeasy/winenv/api/usermode/psapi.py:55-159]()

---

## Data Flow: Module Discovery

```mermaid
graph TD
    subgraph "Code Entity Space"
        API["EnumProcessModules<br/>(psapi.py:75)"]
        ProcBases["_get_process_module_bases<br/>(psapi.py:20)"]
        EmuObj["emu.get_processes()<br/>(winemu.py)"]
        PEB["PEB Module List"]
    end

    subgraph "Natural Language Space"
        Req["Malware requests list of modules"]
        Lookup["Lookup process by handle"]
        Base["Extract base address from PE header"]
    end

    Req --> API
    API --> Lookup
    Lookup --> ProcBases
    ProcBases --> EmuObj
    EmuObj --> PEB
    PEB --> Base
```

**Sources:** [speakeasy/winenv/api/usermode/psapi.py:20-37](), [speakeasy/winenv/api/usermode/psapi.py:75-97]()

---

## Memory and Utility Operations

### RtlMemory Functions
- `RtlZeroMemory`: Zeroes a block of memory using `mem_write()` [speakeasy/winenv/api/usermode/ntdll.py:169-179]().
- `RtlMoveMemory`: Copies memory from source to destination [speakeasy/winenv/api/usermode/ntdll.py:181-188]().
- `RtlComputeCrc32`: Computes CRC32 using `binascii.crc32` [speakeasy/winenv/api/usermode/ntdll.py:253-267]().

### Pointer Encoding
`RtlEncodePointer` and `RtlDecodePointer` are implemented as simple increment/decrement stubs to provide predictable behavior for malware that uses these to obfuscate function pointers [speakeasy/winenv/api/usermode/ntdll.py:204-228]().

### Multimedia (WinMM)
The `Winmm` handler primarily provides timing stubs:
- `timeGetTime`: Returns system time in milliseconds using `time.monotonic()` [speakeasy/winenv/api/usermode/winmm.py:34-39]().
- `timeBeginPeriod` / `timeEndPeriod`: Success stubs (returns 0) [speakeasy/winenv/api/usermode/winmm.py:20-32]().

**Sources:** [speakeasy/winenv/api/usermode/ntdll.py:169-267](), [speakeasy/winenv/api/usermode/winmm.py:20-39]()

---

## Resource Management

Ntdll handles low-level resource lookups via `LdrFindResource_U` and `LdrAccessResource`. These functions parse the PE resource directory to locate data like icons, manifests, or encrypted payloads embedded in the binary.

```mermaid
graph TB
    subgraph "LdrFindResource_U (ntdll.py:269)"
        LDR_INFO["Read LDR_RESOURCE_INFO"]
        FIND_RES["Call kernel32.find_resource()"]
    end

    subgraph "LdrAccessResource (ntdll.py:340)"
        DATA_ENTRY["Read IMAGE_RESOURCE_DATA_ENTRY"]
        CALC_ADDR["BaseAddress + OffsetToData"]
    end

    LDR_INFO --> FIND_RES
    FIND_RES --> DATA_ENTRY
    DATA_ENTRY --> CALC_ADDR
```

**Sources:** [speakeasy/winenv/api/usermode/ntdll.py:269-328](), [speakeasy/winenv/api/usermode/ntdll.py:340-363]()

---

## Important Structures and Constants

The Ntdll handler relies on definitions from `ntoskrnl.py` and `ddk.py`.

| Structure | File | Description |
|-----------|------|-------------|
| `UNICODE_STRING` | [speakeasy/winenv/defs/nt/ntoskrnl.py:26]() | Length/Buffer pair for UTF-16 strings. |
| `STRING` | [speakeasy/winenv/defs/nt/ntoskrnl.py:43]() | Length/Buffer pair for ANSI strings. |
| `PROCESSINFOCLASS` | [speakeasy/winenv/defs/nt/ddk.py:115]() | Enum for `NtQueryInformationProcess`. |
| `SYSTEM_PROCESS_INFORMATION` | [speakeasy/winenv/defs/nt/ntoskrnl.py:77]() | Layout for process enumeration data. |

**Sources:** [speakeasy/winenv/defs/nt/ntoskrnl.py:26-106](), [speakeasy/winenv/defs/nt/ddk.py:115-123]()

---

# Page: Kernel-Mode API Handlers

# Kernel-Mode API Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/hal.py](speakeasy/winenv/api/kernelmode/hal.py)
- [speakeasy/winenv/api/kernelmode/netio.py](speakeasy/winenv/api/kernelmode/netio.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [speakeasy/winenv/api/kernelmode/usbd.py](speakeasy/winenv/api/kernelmode/usbd.py)
- [speakeasy/winenv/api/kernelmode/wdfldr.py](speakeasy/winenv/api/kernelmode/wdfldr.py)
- [speakeasy/winenv/api/usermode/winhttp.py](speakeasy/winenv/api/usermode/winhttp.py)
- [speakeasy/winenv/api/usermode/wininet.py](speakeasy/winenv/api/usermode/wininet.py)
- [speakeasy/winenv/api/usermode/ws2_32.py](speakeasy/winenv/api/usermode/ws2_32.py)
- [speakeasy/winenv/defs/ndis/ndis.py](speakeasy/winenv/defs/ndis/ndis.py)
- [speakeasy/winenv/defs/nt/ddk.py](speakeasy/winenv/defs/nt/ddk.py)
- [speakeasy/winenv/defs/wdf.py](speakeasy/winenv/defs/wdf.py)

</details>



## Purpose and Scope

Kernel-mode API handlers emulate Windows kernel APIs that are exposed to device drivers operating at ring 0. These handlers enable Speakeasy to execute and analyze Windows kernel drivers (`.sys` files) by providing implementations of kernel functions exported by `ntoskrnl.exe`, `netio.sys`, `hal.dll`, and the Windows Driver Framework (WDF) loader.

This page documents the implementation of these handlers, focusing on how they manage kernel objects, I/O request packets (IRPs), memory pools, and network filtering.

---

## Architecture Overview

Kernel-mode API handlers inherit from the `ApiHandler` base class and use decorators to register hooks. The primary handler is `Ntoskrnl`, which implements core kernel functions. Specialized handlers like `Netio` and `Wdfldr` handle network and driver framework specifics.

```mermaid
graph TB
    subgraph "Driver Execution"
        DRV["Driver Binary (.sys)"]
        IAT["Import Address Table<br/>(Sentinels)"]
    end
    
    subgraph "Kernel Handlers"
        NTOS["Ntoskrnl<br/>speakeasy/winenv/api/kernelmode/ntoskrnl.py"]
        NETIO["Netio (WSK)<br/>speakeasy/winenv/api/kernelmode/netio.py"]
        WDF["Wdfldr (KMDF)<br/>speakeasy/winenv/api/kernelmode/wdfldr.py"]
        HAL["Hal<br/>speakeasy/winenv/api/kernelmode/hal.py"]
        USBD["Usbd<br/>speakeasy/winenv/api/kernelmode/usbd.py"]
    end
    
    subgraph "Core Support"
        APIBASE["ApiHandler<br/>speakeasy/winenv/api/api.py"]
        OBJMGR["ObjectManager<br/>Kernel Objects"]
        NETMAN["NetworkManager<br/>Network Emulation"]
    end
    
    DRV --> IAT
    IAT --> NTOS
    IAT --> NETIO
    IAT --> WDF
    
    NTOS --> APIBASE
    NETIO --> APIBASE
    WDF --> APIBASE
    
    NETIO --> NETMAN
    WDF --> OBJMGR
```

**Sources:** [speakeasy/winenv/api/kernelmode/ntoskrnl.py:22-42](), [speakeasy/winenv/api/api.py:18-51](), [speakeasy/winenv/api/kernelmode/netio.py:72-98]()

---

## Ntoskrnl API Handler

The `Ntoskrnl` class implements functions exported by the Windows kernel. It handles `Zw*` and `Nt*` variants similarly as the emulator does not differentiate `PreviousMode` implications [speakeasy/winenv/api/kernelmode/ntoskrnl.py:22-26]().

### Exported Data and Structures
Drivers often import data variables directly rather than calling functions. These are handled via the `@impdata` decorator:
*   **IoDriverObjectType**: Type object for Driver objects [speakeasy/winenv/api/kernelmode/ntoskrnl.py:72-80]().
*   **KeTickCount**: System tick count [speakeasy/winenv/api/kernelmode/ntoskrnl.py:82-90]().
*   **KeServiceDescriptorTable**: Pointer to the SSDT [speakeasy/winenv/api/kernelmode/ntoskrnl.py:92-95]().

### Memory Management
Kernel memory is managed through pool allocations. The handler maps Windows pool types (Paged, Non-Paged) to emulator memory tags.
*   **ExAllocatePoolWithTag**: Allocates memory from the kernel pool [speakeasy/winenv/api/api.py:140-141]().
*   **MmIsAddressValid**: Validates if a memory address is mapped in the current context.
*   **RtlMoveMemory / memcpy**: Standard memory operations [speakeasy/winenv/api/api.py:159-160]().

### I/O and IRP Handling
I/O Request Packets (IRPs) are the backbone of driver communication.
*   **IofCompleteRequest**: Marks an IRP as completed [speakeasy/winenv/defs/nt/ddk.py:51-80]().
*   **IoCreateDevice**: Creates a `DEVICE_OBJECT` and allocates its `DeviceExtension` [speakeasy/winenv/defs/nt/ddk.py:45-49]().
*   **IoCreateSymbolicLink**: Creates a link (e.g., `\DosDevices\Global\Name`) to a device object.

**Sources:** [speakeasy/winenv/api/kernelmode/ntoskrnl.py:1-100](), [speakeasy/winenv/api/api.py:140-160](), [speakeasy/winenv/defs/nt/ddk.py:1-100]()

---

## Network I/O (Netio.sys)

The `Netio` handler implements the **Winsock Kernel (WSK)** interface. This allows drivers to perform socket operations in kernel-mode.

### WSK Implementation Flow
The handler emulates the NPI (Network Programming Interface) registration process used by WSK clients.

```mermaid
graph LR
    subgraph "WSK Setup"
        REG["WskRegister<br/>speakeasy/winenv/api/kernelmode/netio.py:116"]
        CAPT["WskCaptureProviderNPI<br/>speakeasy/winenv/api/kernelmode/netio.py:130"]
    end
    
    subgraph "WSK Dispatch"
        SOCK["callback_WskSocket<br/>speakeasy/winenv/api/kernelmode/netio.py:163"]
        BIND["callback_WskBind"]
        SEND["callback_WskSendTo"]
    end
    
    subgraph "Entities"
        WSK_OBJ["WskSocket Object<br/>speakeasy/winenv/api/kernelmode/netio.py:22"]
        DISP["WSK_PROVIDER_DISPATCH<br/>Function Table"]
    end
    
    REG --> CAPT
    CAPT --> DISP
    DISP --> SOCK
    SOCK --> WSK_OBJ
```

*   **WskRegister**: Stores client NPI information [speakeasy/winenv/api/kernelmode/netio.py:116-128]().
*   **WskCaptureProviderNPI**: Provides the driver with a dispatch table (`WSK_PROVIDER_DISPATCH`) containing pointers to emulated socket functions [speakeasy/winenv/api/kernelmode/netio.py:130-160]().
*   **WskSocket**: Creates a `WskSocket` object which inherits from `KernelObject` and manages its own internal dispatch table for operations like `WskSendTo` or `WskReceiveFrom` [speakeasy/winenv/api/kernelmode/netio.py:22-66]().

**Sources:** [speakeasy/winenv/api/kernelmode/netio.py:22-187]()

---

## Windows Driver Framework (WDF)

The `Wdfldr` handler emulates the **Kernel-Mode Driver Framework (KMDF)**. Instead of direct IRP handling, WDF drivers use a set of objects and callbacks.

### WDF Function Table
WDF drivers interact with the framework through a large function table (`WDFFUNCTIONS`). Speakeasy initializes this table with callbacks pointing to emulated handlers [speakeasy/winenv/api/kernelmode/wdfldr.py:74-172]().

| WDF Function | Purpose |
| :--- | :--- |
| `WdfDriverCreate` | Initializes the framework for a driver [speakeasy/winenv/api/kernelmode/wdfldr.py:85](). |
| `WdfDeviceCreate` | Creates a framework device object [speakeasy/winenv/api/kernelmode/wdfldr.py:100](). |
| `WdfIoQueueCreate` | Sets up I/O queues for handling requests [speakeasy/winenv/api/kernelmode/wdfldr.py:118](). |
| `WdfUsbTargetDeviceCreate` | Initializes USB stack for the driver [speakeasy/winenv/api/kernelmode/wdfldr.py:133](). |

### USB Emulation in WDF
Speakeasy provides support for USB drivers via WDF by parsing USB configuration descriptors and managing virtual USB pipes [speakeasy/winenv/api/kernelmode/wdfldr.py:174-185]().

**Sources:** [speakeasy/winenv/api/kernelmode/wdfldr.py:49-172](), [speakeasy/winenv/defs/wdf.py:1-50]()

---

## Hardware Abstraction Layer (HAL)

The `Hal` handler manages low-level hardware interactions, primarily focused on Interrupt Request Levels (IRQL) and mutexes.

*   **KeGetCurrentIrql**: Returns the current IRQL from the emulator state [speakeasy/winenv/api/kernelmode/hal.py:30-36]().
*   **ExAcquireFastMutex / ExReleaseFastMutex**: Handles fast mutex synchronization, which is often used in performance-critical kernel code [speakeasy/winenv/api/kernelmode/hal.py:38-54]().

**Sources:** [speakeasy/winenv/api/kernelmode/hal.py:8-55](), [speakeasy/winenv/defs/nt/ddk.py:7-18]()

---

## USB Stack (USBD)

The `Usbd` handler implements functions for the USB bus driver stack (`USBD.sys`).
*   **USBD_ValidateConfigurationDescriptor**: Validates USB descriptors provided by the driver to ensure they conform to the USB specification [speakeasy/winenv/api/kernelmode/usbd.py:28-42]().

**Sources:** [speakeasy/winenv/api/kernelmode/usbd.py:7-43]()

---

## Data Flow: Kernel API Hooking

When a driver calls an imported kernel function, the following flow occurs:

```mermaid
sequenceDiagram
    participant D as Driver Code
    participant S as IAT Sentinel
    participant E as WindowsEmulator
    participant H as Ntoskrnl Handler
    
    D->>S: Call ExAllocatePoolWithTag
    S->>E: Trigger Hook
    E->>H: Dispatch to ExAllocatePoolWithTag()
    H->>H: pool_alloc(NonPagedPool, size, tag)
    H-->>E: Return Memory Address
    E-->>D: Return to Driver
```

**Sources:** [speakeasy/winenv/api/api.py:51-82](), [speakeasy/winenv/api/kernelmode/ntoskrnl.py:32-42]()

---

# Page: Memory and Binary Management

# Memory and Binary Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/emu_dll.py](examples/emu_dll.py)
- [examples/upx_unpack.py](examples/upx_unpack.py)
- [speakeasy/common.py](speakeasy/common.py)
- [speakeasy/engines/unicorn_eng.py](speakeasy/engines/unicorn_eng.py)
- [speakeasy/memmgr.py](speakeasy/memmgr.py)
- [speakeasy/windows/loaders.py](speakeasy/windows/loaders.py)
- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)
- [tests/test_loaders.py](tests/test_loaders.py)
- [tests/test_module_system.py](tests/test_module_system.py)

</details>



This section provides an overview of how Speakeasy manages emulated memory and loads binary files into the emulation environment. It covers the memory abstraction layer, PE file parsing and manipulation, and the mechanisms used to prepare binaries for execution.

For detailed information about specific subsystems:
- Memory allocation and virtual address space management, see [Memory Management](#4.1)
- PE parsing internals and decoy PE generation, see [PE File Handling](#4.2)
- Kernel object memory management, see [Object Manager](#4.3)
- Process/Thread-specific memory structures (PEB/TEB), see [Process and Thread Management](#4.4)

## Architecture Overview

Speakeasy implements a multi-layered memory management system that sits between emulated code and the Unicorn Engine. The architecture separates memory abstraction (virtual address space, tagging, mapping) from the underlying CPU emulation engine.

### Memory Management Layers

The `MemoryManager` class provides the high-level API for memory operations, while the `EmuEngine` (wrapping Unicorn) handles the low-level hardware-assisted emulation.

```mermaid
graph TB
    subgraph "Emulation Layer"
        BinEmu["BinaryEmulator<br/>(binemu.py)"]
        WinEmu["WindowsEmulator"]
        W32["Win32Emulator"]
    end
    
    subgraph "Memory Abstraction"
        MemMgr["MemoryManager<br/>(memmgr.py)"]
        MemMapObj["MemMap Objects<br/>Tagged Regions"]
        Reserves["Reserved Memory<br/>mem_reserves[]"]
    end
    
    subgraph "Emulation Engine"
        UnicEng["EmuEngine<br/>(engines/unicorn_eng.py)"]
        UnicMem["mem_map()<br/>mem_read()<br/>mem_write()"]
    end
    
    BinEmu -->|inherits| MemMgr
    WinEmu -->|inherits| BinEmu
    W32 -->|inherits| WinEmu
    
    MemMgr -->|manages| MemMapObj
    MemMgr -->|tracks| Reserves
    MemMgr -->|delegates to| UnicEng
    
    UnicEng -->|provides| UnicMem
    
    MemMapObj -->|describes| UnicMem
```

**Sources:** [speakeasy/memmgr.py:54-78](), [speakeasy/engines/unicorn_eng.py:57-65]()

### Key Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `MemoryManager` | [speakeasy/memmgr.py:54-78]() | Virtual address space management, allocation, tagging |
| `MemMap` | [speakeasy/memmgr.py:15-52]() | Metadata for memory regions (base, size, tag, protections) |
| `EmuEngine` | [speakeasy/engines/unicorn_eng.py:57-202]() | Low-level wrapper for Unicorn memory and register access |
| `PeLoader` | [speakeasy/windows/loaders.py:170-242]() | Orchestrates PE parsing and `LoadedImage` creation |
| `RuntimeModule` | [speakeasy/windows/loaders.py:109-168]() | Represents a loaded module within the emulated environment |

**Sources:** [speakeasy/memmgr.py:15-78](), [speakeasy/engines/unicorn_eng.py:57-202](), [speakeasy/windows/loaders.py:109-242]()

## Binary Loading Pipeline

When a PE file is loaded into the emulator, it is processed by the `PeLoader` which uses `_PeParser` to map sections and extract metadata.

```mermaid
graph LR
    subgraph "Input"
        PEFile["PE File<br/>(disk/memory)"]
    end
    
    subgraph "Parsing Stage"
        PeLoader["PeLoader<br/>(loaders.py)"]
        PEParse["_PeParser<br/>(common.py)"]
        MapImage["get_memory_mapped_image()"]
    end
    
    subgraph "Image Model"
        LImage["LoadedImage<br/>(Data Class)"]
        RModule["RuntimeModule<br/>(Live Object)"]
    end
    
    subgraph "Loading Stage"
        MemMap["mem_map()<br/>Map sections"]
        WriteImg["mem_write()<br/>Write image"]
        TagMem["MemMap.tag<br/>'emu.module.NAME'"]
    end
    
    PEFile --> PeLoader
    PeLoader --> PEParse
    PEParse --> MapImage
    MapImage --> LImage
    LImage --> RModule
    RModule --> MemMap
    MemMap --> WriteImg
    WriteImg --> TagMem
```

**Sources:** [speakeasy/windows/loaders.py:185-201](), [speakeasy/windows/loaders.py:84-103]()

### Import and Export Handling

The loader extracts import and export information to facilitate API hooking and dynamic resolution (e.g., `GetProcAddress`).

- **Imports**: Captured as `ImportEntry` objects containing IAT addresses and DLL/function names [speakeasy/windows/loaders.py:69-73]().
- **Exports**: Captured as `ExportEntry` objects including the address and execution mode [speakeasy/windows/loaders.py:75-81]().

**Sources:** [speakeasy/windows/loaders.py:69-81](), [speakeasy/windows/loaders.py:203-232]()

## Memory Mapping System

The `MemoryManager` class maintains metadata about all mapped memory regions through `MemMap` objects. Each allocation is tagged with a descriptive string that aids debugging and profiling.

### MemMap Object Structure

```mermaid
graph LR
    subgraph "MemMap Instance"
        Base["base: int<br/>Base address"]
        Size["size: int<br/>Region size"]
        Tag["tag: str<br/>'emu.stack.0x...'"]
        Prot["prot: int<br/>RWX permissions"]
        BlockBase["block_base: int<br/>Allocation unit"]
        Free["free: bool<br/>Free status"]
    end
    
    Base --> Tag
    Size --> Tag
```

**Sources:** [speakeasy/memmgr.py:15-52]()

### Allocation Strategy

The `MemoryManager` implements block-based allocation to optimize small allocations. Instead of mapping each small allocation individually (which requires page-alignment in Unicorn), it batches them into larger blocks.

- **Small Allocations**: If `size < page_size`, memory is carved out of the current `block_base` [speakeasy/memmgr.py:96-115]().
- **Large Allocations**: Directly mapped using `emu_eng.mem_map` [speakeasy/memmgr.py:117-127]().

**Sources:** [speakeasy/memmgr.py:89-128]()

## Kernel Object Management

Kernel objects (Drivers, Devices, Files) are managed by the `Object Manager`. These objects are often backed by emulated memory structures to satisfy malware that inspects opaque kernel headers.

### KernelObject Base Class

The `KernelObject` class provides the foundation for all managed objects, handling handle and ID allocation.

| Field | Description |
|-------|-------------|
| `handle` | Unique identifier used by Win32/Kernel APIs [speakeasy/windows/objman.py:122-126]() |
| `id` | Internal object ID [speakeasy/windows/objman.py:89-90]() |
| `address` | Base address of the object in emulated memory [speakeasy/windows/objman.py:83]() |
| `ref_cnt` | Reference count for lifecycle management [speakeasy/windows/objman.py:86]() |

**Sources:** [speakeasy/windows/objman.py:73-127]()

## Process and Thread Structures

Speakeasy maintains the complex linked lists and structures required by the Windows loader, such as the Process Environment Block (PEB) and Thread Environment Block (TEB).

### Loader Data Tables

When a driver or DLL is loaded, it is added to the `LdrDataTableEntry` linked list, which is frequently traversed by malware looking for loaded modules.

```mermaid
graph LR
    subgraph "LdrDataTableEntry"
        InLoad["InLoadOrderLinks"]
        InMem["InMemoryOrderLinks"]
        Base["DllBase"]
        EP["EntryPoint"]
    end
    
    InLoad -->|"Flink"| NextEntry
    InMem -->|"Flink"| NextEntry
```

**Sources:** [speakeasy/windows/objman.py:171-222]()

For details on how these structures are initialized during process startup, see [Process and Thread Management](#4.4).

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/memory.md](doc/memory.md)
- [examples/emu_dll.py](examples/emu_dll.py)
- [examples/upx_unpack.py](examples/upx_unpack.py)
- [speakeasy/common.py](speakeasy/common.py)
- [speakeasy/engines/unicorn_eng.py](speakeasy/engines/unicorn_eng.py)
- [speakeasy/memmgr.py](speakeasy/memmgr.py)
- [speakeasy/winenv/defs/windows/kernel32.py](speakeasy/winenv/defs/windows/kernel32.py)
- [speakeasy/winenv/defs/windows/windows.py](speakeasy/winenv/defs/windows/windows.py)
- [tests/test_find_files.py](tests/test_find_files.py)

</details>



This page documents the memory management abstraction layer in Speakeasy, which provides a unified interface for allocating, mapping, tracking, and accessing virtual memory in the emulated address space. The `MemoryManager` class sits between the emulator and the underlying Unicorn engine, implementing allocation strategies, memory tagging, and address tracking.

For information about how PE files are loaded into memory, see [PE File Handling](4.2). For kernel object memory management, see [Object Manager](4.3).

---

## Architecture Overview

The memory management system consists of two primary components: the `MemoryManager` class and the `MemMap` class that tracks individual memory regions. The `BinaryEmulator` inherits from `MemoryManager`, providing all emulator instances with memory management capabilities.

```mermaid
graph TB
    subgraph "Emulation Layer"
        BinaryEmulator["BinaryEmulator<br/>(binemu.py)"]
        Win32Emu["Win32Emulator"]
        WinKernelEmu["WinKernelEmulator"]
    end
    
    subgraph "Memory Management Layer"
        MemoryManager["MemoryManager<br/>(memmgr.py)"]
        MemMap["MemMap<br/>Memory Region Descriptor"]
    end
    
    subgraph "Engine Layer"
        EmuEngine["EmuEngine<br/>(speakeasy.engines.unicorn_eng)"]
    end
    
    Win32Emu --> BinaryEmulator
    WinKernelEmu --> BinaryEmulator
    BinaryEmulator -.inherits.-> MemoryManager
    
    MemoryManager --> MemMap
    MemoryManager --> EmuEngine
    
    MemMap --> |"tracks"| MemRegions["Memory Regions<br/>base, size, tag, perms"]
```

**Diagram: Memory Management Class Hierarchy**

Sources: [speakeasy/memmgr.py:54-78](), [speakeasy/engines/unicorn_eng.py:57-107]()

---

## MemoryManager Class

The `MemoryManager` class provides the core memory management abstraction. It maintains a list of `MemMap` objects representing all allocated memory regions and delegates actual memory operations to the `EmuEngine`.

### Key Responsibilities

| Responsibility | Methods | Purpose |
|----------------|---------|---------|
| **Allocation** | `mem_map()`, `mem_reserve()` | Allocate and reserve virtual memory |
| **Deallocation** | `mem_free()`, `mem_unmap()` | Free allocated memory regions |
| **Access** | `mem_read()`, `mem_write()` | Read/write bytes in the address space |
| **Protection** | `mem_protect()` | Change memory page permissions |
| **Tracking** | `get_address_map()`, `get_address_tag()` | Look up memory regions and metadata |
| **Validation** | `is_address_valid()`, `get_valid_ranges()` | Check address validity and find free ranges |

Sources: [speakeasy/memmgr.py:88-202](), [speakeasy/memmgr.py:210-343]()

### State Tracking

The `MemoryManager` maintains several internal data structures:

- **`maps`**: List of `MemMap` objects for allocated regions [speakeasy/memmgr.py:71]().
- **`mem_reserves`**: List of reserved but unmapped regions [speakeasy/memmgr.py:73]().
- **`block_base`, `block_size`, `block_offset`**: State for sub-page allocation optimization [speakeasy/memmgr.py:74-76]().
- **`page_size`**: Page granularity, default is 0x1000 bytes [speakeasy/memmgr.py:77]().

Sources: [speakeasy/memmgr.py:69-77]()

---

## MemMap: Memory Region Descriptor

Each allocated memory region is represented by a `MemMap` object that tracks its properties:

```mermaid
classDiagram
    class MemMap {
        +int base
        +int size
        +str tag
        +int prot
        +int flags
        +bool shared
        +bool free
        +object process
        +int block_base
        +int block_size
        __init__(base, size, tag, prot, flags, block_base, block_size, shared, process)
    }
    
    note for MemMap "Tracks a single memory region\nwith metadata for debugging\nand behavior tracking"
```

**Diagram: MemMap Structure**

### Field Descriptions

| Field | Type | Purpose |
|-------|------|---------|
| `base` | int | Starting virtual address of the region |
| `size` | int | Size in bytes of this allocation |
| `tag` | str | Descriptive tag (e.g., "emu.stack.0x1234000") |
| `prot` | int | Memory protection flags (read/write/execute) |
| `flags` | int | Additional allocation flags |
| `shared` | bool | Whether this is shared memory (e.g., file mapping) |
| `free` | bool | Whether this region has been freed |
| `block_base` | int | Base address of the underlying memory block |
| `block_size` | int | Size of the underlying block (may be larger than `size`) |
| `process` | object | Associated process object (if any) |

Sources: [speakeasy/memmgr.py:15-52]()

---

## Allocation Strategies

The memory manager implements two allocation strategies to balance performance and memory efficiency.

```mermaid
graph TB
    Request["mem_map() Request"]
    SizeCheck{"Size < page_size<br/>AND no base?"}
    
    SubPageCheck{"Current block<br/>has space?"}
    NewBlock["Allocate new page_size block<br/>emu_eng.mem_map()"]
    SubPageAlloc["Allocate from current block<br/>update block_offset"]
    
    PageAlloc["Page-Aligned Allocation<br/>get_valid_ranges()"]
    UnicornMap["emu_eng.mem_map()"]
    
    CreateMemMap["Create MemMap object"]
    AddToList["Add to self.maps"]
    DispatchHook["_hook_mem_map_dispatch()"]
    Return["Return base address"]
    
    Request --> SizeCheck
    SizeCheck -->|"Yes"| SubPageCheck
    SizeCheck -->|"No"| PageAlloc
    
    SubPageCheck -->|"No"| NewBlock
    SubPageCheck -->|"Yes"| SubPageAlloc
    NewBlock --> SubPageAlloc
    
    PageAlloc --> UnicornMap
    UnicornMap --> CreateMemMap
    SubPageAlloc --> CreateMemMap
    
    CreateMemMap --> AddToList
    AddToList --> DispatchHook
    DispatchHook --> Return
```

**Diagram: Memory Allocation Decision Flow**

### Page-Aligned Allocation

Used for large allocations (≥ 4KB) or when a specific base address is requested. Each allocation gets its own backing memory block from the emulation engine.

```python
# From speakeasy/memmgr.py:117-127
block = self.get_valid_ranges(size, addr=base)
base, size = block

block_size = self.block_size
if size > self.block_size:
    block_size = size
mm = MemMap(base, size, tag, perms, flags, base, block_size, shared, process)
self.emu_eng.mem_map(base, size, perms=perms)
self.maps.append(mm)
```

Sources: [speakeasy/memmgr.py:117-128]()

### Sub-Page Allocation (Block-Based)

Optimizes small allocations (< 4KB) by allocating multiple small regions from a single 4KB page. This reduces the number of Unicorn memory mappings and improves performance.

**Algorithm:**
1. Pad the requested size to 16-byte alignment [speakeasy/memmgr.py:98-99]().
2. Check if current block has sufficient space [speakeasy/memmgr.py:100]().
3. If not, allocate a new 4KB block from Unicorn via `emu_eng.mem_map` [speakeasy/memmgr.py:101-104]().
4. Assign address from current block and increment `block_offset` [speakeasy/memmgr.py:108-109]().

Sources: [speakeasy/memmgr.py:95-116]()

---

## Memory Operations

### Reading and Writing

The memory manager provides thin wrappers around the `EmuEngine` (Unicorn) memory access functions:

| Operation | Method | Description |
|-----------|--------|-------------|
| **Read** | `mem_read(addr, size)` | Read `size` bytes from `addr` |
| **Write** | `mem_write(addr, data)` | Write `data` bytes to `addr` |
| **Protect** | `mem_protect(addr, size, perms)` | Change protection flags |
| **Unmap** | `mem_unmap(base, size)` | Unmap a block of memory |

Sources: [speakeasy/memmgr.py:179-202](), [speakeasy/engines/unicorn_eng.py:163-187]()

### Protection Flags

Speakeasy uses a simplified set of permission constants which are mapped to engine-specific flags (e.g., `UC_PROT_READ`).

| Speakeasy Constant | Value | Engine Mapping (Unicorn) |
|--------------------|-------|-------------------------|
| `PERM_MEM_NONE` | 0 | `UC_PROT_NONE` |
| `PERM_MEM_READ` | 0x02 | `UC_PROT_READ` |
| `PERM_MEM_WRITE` | 0x04 | `UC_PROT_WRITE` |
| `PERM_MEM_EXEC` | 0x10 | `UC_PROT_EXEC` |
| `PERM_MEM_RWX` | 0x16 | `UC_PROT_ALL` |

Sources: [speakeasy/common.py:21-27](), [speakeasy/engines/unicorn_eng.py:118-126]()

---

## Memory Tagging System

Every memory allocation receives a descriptive tag for debugging and profiling. Tags follow a hierarchical naming convention:

| Tag Pattern | Example | Purpose |
|-------------|---------|---------|
| `emu.*` | `emu.stack.0x1200000` | Emulator infrastructure (stacks, structures) |
| `api.*` | `api.kernel32.VirtualAlloc.0x400000` | API handler allocations |

The base address is automatically appended to tags to ensure uniqueness:

```python
# From MemMap.__init__
base_addr_tag = f".0x{base:x}"
if tag and base_addr_tag not in tag:
    tag += base_addr_tag
```

Sources: [speakeasy/memmgr.py:24-26](), [doc/memory.md:7-15]()

---

## Memory Freeing and Cleanup

### Deallocation Strategy

Memory freeing uses a lazy approach to optimize performance when `keep_memory_on_free` is enabled (configured via `analysis.memory_tracing` or CLI flags).

```mermaid
graph TB
    Free["mem_free(base)"]
    GetMap["Find MemMap for base"]
    MarkFree["Set mm.free = True"]
    KeepCheck{"keep_memory_on_free?"}
    Return1["Return (keep mapped)"]
    
    CheckBlock["Find all MemMaps in same block"]
    AllFree{"All in block free?"}
    Unmap["mem_unmap() entire block"]
    RemoveMaps["Remove all MemMaps from self.maps"]
    Return2["Return"]
    
    Free --> GetMap
    GetMap --> MarkFree
    MarkFree --> KeepCheck
    KeepCheck -->|"Yes"| Return1
    KeepCheck -->|"No"| CheckBlock
    CheckBlock --> AllFree
    AllFree -->|"No"| Return2
    AllFree -->|"Yes"| Unmap
    Unmap --> RemoveMaps
    RemoveMaps --> Return2
```

**Diagram: Memory Freeing Logic**

This approach allows memory forensics on freed regions while eventually reclaiming entire blocks when all allocations within them are freed.

Sources: [speakeasy/memmgr.py:129-147](), [doc/memory.md:16-18]()

---

## Memory Hooks

The memory management system integrates with Speakeasy's hook framework to enable instrumentation.

### Hook Types

| Constant | Value | Description |
|----------|-------|-------------|
| `HOOK_MEM_READ` | 1003 | Fires on valid memory read access |
| `HOOK_MEM_WRITE` | 1004 | Fires on valid memory write access |
| `HOOK_MEM_INVALID` | 1001 | Fires on access to unmapped memory |
| `HOOK_MEM_MAP` | 1011 | Fires when a chunk of memory is mapped |

Sources: [speakeasy/common.py:6-18](), [speakeasy/engines/unicorn_eng.py:128-139]()

### Memory Map Hooks

The `_hook_mem_map_dispatch` method is called internally whenever `mem_map` is executed:

```python
# From memmgr.py:79-87
def _hook_mem_map_dispatch(self, mm):
    hl = self.hooks.get(common.HOOK_MEM_MAP, [])
    for mem_map_hook in hl:
        if mem_map_hook.enabled:
            # Check if mapped address falls within hook bounds
            if mem_map_hook.begin <= mm.base:
                if not mem_map_hook.end or mem_map_hook.end > mm.base:
                    mem_map_hook.cb(self, mm.base, mm.size, mm.tag, mm.prot, mm.flags)
```

Sources: [speakeasy/memmgr.py:79-87]()

---

## Unicorn Engine Integration

The `EmuEngine` class in `speakeasy/engines/unicorn_eng.py` acts as the bridge between Speakeasy's memory manager and the Unicorn library.

### Mapping Protection Flags

Unicorn requires specific bitmask flags for memory protection. `EmuEngine` maintains a mapping between Speakeasy permissions and Unicorn constants:

```python
# From speakeasy/engines/unicorn_eng.py:118-126
self.perms = {
    common.PERM_MEM_NONE: uc.UC_PROT_NONE,
    common.PERM_MEM_EXEC: uc.UC_PROT_EXEC,
    common.PERM_MEM_READ: uc.UC_PROT_READ,
    common.PERM_MEM_WRITE: uc.UC_PROT_WRITE,
    common.PERM_MEM_RW: uc.UC_PROT_READ | uc.UC_PROT_WRITE,
    common.PERM_MEM_RX: uc.UC_PROT_READ | uc.UC_PROT_EXEC,
    common.PERM_MEM_RWX: uc.UC_PROT_ALL,
}
```

Sources: [speakeasy/engines/unicorn_eng.py:118-126](), [speakeasy/engines/unicorn_eng.py:163-167]()

### Invalid Access Handling

When an invalid memory access occurs (e.g., reading from an unmapped address), Unicorn triggers a callback. Speakeasy maps these engine events to its own internal event types:

| Unicorn Event | Speakeasy Event |
|---------------|-----------------|
| `UC_MEM_FETCH_UNMAPPED` | `INVALID_MEM_EXEC` |
| `UC_MEM_READ_UNMAPPED` | `INVALID_MEM_READ` |
| `UC_MEM_WRITE_PROT` | `INVAL_PERM_MEM_WRITE` |

Sources: [speakeasy/engines/unicorn_eng.py:109-116](), [speakeasy/common.py:30-35]()

---

# Page: PE File Handling

# PE File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/loaders.py](speakeasy/windows/loaders.py)
- [speakeasy/windows/winemu.py](speakeasy/windows/winemu.py)
- [tests/test_loaders.py](tests/test_loaders.py)
- [tests/test_module_system.py](tests/test_module_system.py)

</details>



## Purpose and Scope

This document describes how Speakeasy handles Portable Executable (PE) files during emulation. It covers the loading, parsing, and mapping of PE binaries, as well as the specialized mechanisms for patching import tables with sentinels and generating "decoy" PE modules to simulate Windows DLLs.

This page focuses on the internal parsing and loading logic. For information about the memory management of these images, see [Memory Management]().

## PE File Classes Overview

Speakeasy utilizes several classes to handle different aspects of PE file processing. The primary logic resides in `_PeParser` (which wraps the third-party `pefile` library) and the `PeLoader` which orchestrates the creation of a `LoadedImage`.

```mermaid
classDiagram
    class "pefile.PE" {
        <<External>>
        Base PE parsing functionality
    }
    class "_PeParser" {
        +rebase(new_base)
        +get_memory_mapped_image()
        +is_driver() bool
        +is_dll() bool
    }
    class "PeLoader" {
        +make_image() LoadedImage
    }
    class "LoadedImage" {
        <<DataClass>>
        +image_base int
        +regions list
        +imports list
        +exports list
    }
    class "RuntimeModule" {
        +base int
        +is_exe() bool
        +get_section_for_addr(addr)
    }
    
    pefile.PE <|-- _PeParser : extends
    PeLoader ..> _PeParser : uses
    PeLoader ..> LoadedImage : produces
    RuntimeModule ..> LoadedImage : wraps
```

**Bridge: PE Parsing Entities**

Sources: [speakeasy/windows/common.py:100-101](), [speakeasy/windows/loaders.py:84-103](), [speakeasy/windows/loaders.py:170-182]()

## The _PeParser Class

The `_PeParser` class (defined in `speakeasy/windows/common.py`) is the internal workhorse for handling PE files. It extends `pefile.PE` with Speakeasy-specific requirements.

### Key Features:

1.  **Memory Mapping**: The `get_memory_mapped_image` method [speakeasy/windows/common.py:165-171]() creates a flat byte representation of the PE as it would appear in memory, respecting section alignments.
2.  **Import Sentinel Patching**: When requested via `patch_imports`, it replaces IAT entries with unique "sentinel" addresses [speakeasy/windows/common.py:263-283](). These sentinels are tracked in `WindowsEmulator.import_table` [speakeasy/windows/winemu.py:103-104]() to trigger API hooks.
3.  **Relocation Handling**: The `rebase` method [speakeasy/windows/common.py:141-163]() applies PE relocations if the image cannot be loaded at its preferred base address.
4.  **Resource Parsing**: It extracts resource entries (strings, version info) into `ResourceEntry` objects [speakeasy/windows/loaders.py:12-20]().

### Import Patching Process

The import patching mechanism is critical for API interception. Instead of pointing to actual code, the Import Address Table (IAT) is filled with values starting from `IMPORT_HOOK_ADDR` (0xFEEDF00C) [speakeasy/windows/common.py:27-28]().

```mermaid
flowchart TD
    A["_PeParser.patch_imports()"] --> B["Iterate DIRECTORY_ENTRY_IMPORT"]
    B --> C["For each Import Descriptor"]
    C --> D["Calculate Sentinel Address"]
    D --> E["Write Sentinel to IAT"]
    E --> F["Store (DLL, Func) in import_table"]
    F --> G["Increment Sentinel (+4 or +8)"]
    G --> H{More Imports?}
    H -- Yes --> C
    H -- No --> I["Return"]
```

**Import Patching Flow**

Sources: [speakeasy/windows/common.py:263-283](), [speakeasy/windows/winemu.py:104-105]()

## PE Loading via PeLoader

The `PeLoader` class [speakeasy/windows/loaders.py:170-182]() is used by the `Win32Emulator` to transform a raw PE file into a `LoadedImage`.

| Step | Function | Description |
| :--- | :--- | :--- |
| 1 | `_PeParser` Init | Loads data and identifies architecture (x86/x64) [speakeasy/windows/loaders.py:188-189](). |
| 2 | `rebase` | If a `base_override` is provided, relocations are applied [speakeasy/windows/loaders.py:191-192](). |
| 3 | `get_memory_mapped_image` | Sections are mapped into a list of `MemoryRegion` objects [speakeasy/windows/loaders.py:201-202](). |
| 4 | Import Collection | `ImportEntry` objects are created for every function in the IAT [speakeasy/windows/loaders.py:203-220](). |
| 5 | Export Collection | `ExportEntry` objects are created for dynamic resolution (GetProcAddress) [speakeasy/windows/loaders.py:222-232](). |

Sources: [speakeasy/windows/loaders.py:185-250]()

## Decoy PE Generation

To emulate system DLLs (like `kernel32.dll` or `ntdll.dll`) without loading real Windows binaries, Speakeasy uses "Decoy" PEs. These are generated on-the-fly to provide a valid PE structure that malware can parse.

### JitPeFile

The `JitPeFile` class [speakeasy/windows/common.py:410-411]() creates these images. They typically contain:
*   **Minimal Headers**: Valid DOS and NT headers [speakeasy/windows/common.py:433-455]().
*   **Export Section**: A fully functional `.edata` section containing the names of all APIs emulated by the corresponding Speakeasy API handler [speakeasy/windows/common.py:539-636]().
*   **Code Stubs**: A `.text` section filled with `ret` instructions or stubs [speakeasy/windows/common.py:522-537]().

```mermaid
flowchart LR
    subgraph "JitPeFile Generation"
    A["API Handler Funcs"] --> B["Create Export Directory"]
    B --> C["Generate .edata Section"]
    D["Architecture Template"] --> E["Assemble PE"]
    C --> E
    E --> F["Decoy PE Image"]
    end
    F --> G["Win32Emulator.load_module"]
```

**Decoy PE Generation Process**

Sources: [speakeasy/windows/common.py:426-455](), [speakeasy/windows/common.py:539-550]()

## Integration with Win32Emulator

The `Win32Emulator` uses these components to set up the execution environment. When `load_module` is called, the following occurs:

1.  A `PeLoader` or `ApiModuleLoader` is instantiated [speakeasy/windows/loaders.py:170](), [speakeasy/windows/loaders.py:253]().
2.  `make_image()` is called to produce a `LoadedImage` [speakeasy/windows/loaders.py:185]().
3.  The emulator's `MemoryManager` maps the `MemoryRegion` objects into the Unicorn engine's address space.
4.  The `RuntimeModule` is added to the `modules` list and linked into the emulated PEB (Process Environment Block) [speakeasy/windows/loaders.py:109-124]().

Sources: [speakeasy/windows/winemu.py:79-84](), [speakeasy/windows/loaders.py:109-124](), [tests/test_module_system.py:34-44]()

## PE Detection and Typing

Speakeasy provides helper methods to classify binaries, which dictates which emulator (Win32 vs WinKernel) is used:

*   **`is_driver()`**: Checks `Subsystem` in Optional Header for `IMAGE_SUBSYSTEM_NATIVE` [speakeasy/windows/common.py:316-321]().
*   **`is_dll()`**: Checks `Characteristics` for `IMAGE_FILE_DLL` [speakeasy/windows/common.py:323-328]().
*   **`is_dotnet()`**: Checks for the presence of the COM Descriptor Directory [speakeasy/windows/common.py:336-341]().

Sources: [speakeasy/windows/common.py:316-341]()

---

# Page: Object Manager

# Object Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/common.py](speakeasy/windows/common.py)
- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)

</details>



## Purpose and Scope

The Object Management system in Speakeasy provides the infrastructure for creating, tracking, and managing Windows kernel objects during emulation. Windows uses objects to represent system resources such as processes, threads, files, and devices. This document describes the implementation of the `ObjectManager` registry and the `KernelObject` base class hierarchy that form the backbone of Windows emulation.

## Architecture Overview

The Object Management system consists of two main components:

1.  **ObjectManager**: A centralized registry that tracks all kernel objects and handles name-based resolution [speakeasy/windows/objman.py:879-881]().
2.  **KernelObject**: The base class providing common attributes like handles, IDs, and reference counts for all emulated objects [speakeasy/windows/objman.py:73-80]().

### Object Manager Registry

The `ObjectManager` class [speakeasy/windows/objman.py:879-968]() tracks objects by various criteria: address, ID, name, or handle. It also manages symbolic links to resolve aliases for device names (e.g., `\DosDevices\C:` to `\Device\HarddiskVolume1`).

Key responsibilities include:
- Managing object lifecycle and reference counting [speakeasy/windows/objman.py:918-927]().
- Handling symbolic links between objects [speakeasy/windows/objman.py:929-937]().
- Assigning unique identifiers to objects [speakeasy/windows/objman.py:89-90]().
- Providing lookup methods to find objects by handle or memory address [speakeasy/windows/objman.py:939-967]().

### Kernel Object Hierarchy

All Windows objects in the emulator inherit from the `KernelObject` base class. This class handles the synchronization between the Python object representation and the emulated memory space via `read_back` and `write_back` methods [speakeasy/windows/objman.py:105-114]().

| Attribute | Description | Source |
| :--- | :--- | :--- |
| `handle` | The Windows handle assigned to the object (increments by 4) | [speakeasy/windows/objman.py:122-126]() |
| `id` | Internal unique ID for the object (increments by 4) | [speakeasy/windows/objman.py:89-90]() |
| `ref_cnt` | Reference count for lifecycle management | [speakeasy/windows/objman.py:86]() |
| `object` | The underlying ctypes-like structure (e.g., `DRIVER_OBJECT`) | [speakeasy/windows/objman.py:146]() |

#### Class Hierarchy Diagram

```mermaid
classDiagram
    class KernelObject {
        +int address
        +str name
        +int ref_cnt
        +list handles
        +get_handle()
        +write_back()
        +read_back()
    }
    
    KernelObject <|-- Driver
    KernelObject <|-- Device
    KernelObject <|-- FileObject
    KernelObject <|-- Process
    KernelObject <|-- Thread
    KernelObject <|-- Event
    KernelObject <|-- Mutant
    KernelObject <|-- Token
    
    class Driver {
        +list devices
        +list mj_funcs
        +create_reg_path()
        +init_driver_section()
    }
    
    class Device {
        +Driver driver
        +int DeviceType
        +int Characteristics
    }
    
    class Process {
        +int pid
        +PEB peb
        +list threads
        +init_peb()
    }
```
Sources: [speakeasy/windows/objman.py:73-128](), [speakeasy/windows/objman.py:129-147](), [speakeasy/windows/objman.py:334-353](), [speakeasy/windows/objman.py:510-530]()

## Core Object Types

### Driver and Device Objects

For kernel-mode emulation, Speakeasy implements objects required for the Windows Driver Model (WDM).

*   **Driver Objects**: The `Driver` class [speakeasy/windows/objman.py:129-147]() emulates `DRIVER_OBJECT`. It manages the Major Function table (`mj_funcs`) [speakeasy/windows/objman.py:139]() used for IRP dispatching and creates registry paths for services [speakeasy/windows/objman.py:148-166]().
*   **Device Objects**: The `Device` class [speakeasy/windows/objman.py:334-353]() represents `DEVICE_OBJECT`. Devices are linked to their parent `Driver` [speakeasy/windows/objman.py:343]() and can be looked up by name via the `ObjectManager`.

### Process and Thread Objects

*   **Process Objects**: The `Process` class [speakeasy/windows/objman.py:510-741]() represents an `EPROCESS` structure. It maintains the Process Environment Block (PEB) [speakeasy/windows/objman.py:521](), the list of loaded modules, and handles process-specific memory mappings.
*   **Thread Objects**: The `Thread` class [speakeasy/windows/objman.py:407-506]() represents an `ETHREAD`. It contains the Thread Environment Block (TEB) [speakeasy/windows/objman.py:421](), CPU context [speakeasy/windows/objman.py:417](), and Structured Exception Handling (SEH) frames [speakeasy/windows/objman.py:418]().

### Synchronization Objects

Speakeasy supports common Windows synchronization primitives:
*   **Event**: Represented by the `Event` class [speakeasy/windows/objman.py:857-866]().
*   **Mutant (Mutex)**: Represented by the `Mutant` class [speakeasy/windows/objman.py:868-877]().

## Object Management Operations

### Object Creation and Reference Counting

Objects are typically created and registered via the `ObjectManager`. The manager tracks the total number of references to an object to determine when it can be safely destroyed.

```mermaid
sequenceDiagram
    participant EM as WindowsEmulator
    participant OM as ObjectManager
    participant KO as KernelObject
    
    EM->>OM: new_object(Process)
    OM->>KO: __init__(emu)
    KO-->>OM: instance
    OM->>OM: add_object(instance)
    Note over OM: ref_cnt += 1
    OM-->>EM: instance
    
    Note over EM: ... execution ...
    
    EM->>OM: dec_ref(instance)
    Note over OM: ref_cnt -= 1
    alt ref_cnt == 0
        OM->>OM: remove_object(instance)
    end
```
Sources: [speakeasy/windows/objman.py:892-905](), [speakeasy/windows/objman.py:918-927]()

### Symbolic Link Resolution

The `ObjectManager` maintains a `symlinks` dictionary [speakeasy/windows/objman.py:888]() to map user-friendly names to internal device paths. When `get_object_from_name` is called, the manager recursively resolves these links [speakeasy/windows/objman.py:954-967]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPath["C:\Windows\System32"]
        DosPath["\DosDevices\C:"]
    end

    subgraph "Code Entity Space"
        OM["ObjectManager.get_object_from_name()"]
        SymDict["ObjectManager.symlinks"]
        DevObj["Device Object (\Device\HarddiskVolume1)"]
    end

    UserPath --> OM
    OM --> SymDict
    SymDict --> DosPath
    DosPath --> DevObj
```
Sources: [speakeasy/windows/objman.py:888](), [speakeasy/windows/objman.py:929-937](), [speakeasy/windows/objman.py:954-967]()

## Memory Management and Data Flow

The `KernelObject` class ensures that modifications made to the Python object are reflected in the emulator's memory space and vice versa.

*   **write_back()**: Serializes the Python `object` (ctypes structure) and writes the raw bytes to the guest memory address [speakeasy/windows/objman.py:110-114]().
*   **read_back()**: Reads raw bytes from guest memory and updates the Python `object` structure [speakeasy/windows/objman.py:105-108]().

### Object Memory Flow

```mermaid
flowchart LR
    subgraph "Python Space"
        PO["KernelObject.object (ctypes)"]
        PV["Python Attributes (name, id, etc)"]
    end

    subgraph "Emulator Memory (Guest)"
        GM["Guest Memory Address"]
    end

    PO -- "write_back()" --> GM
    GM -- "read_back()" --> PO
    PV -. "logic" .-> PO
```
Sources: [speakeasy/windows/objman.py:105-114](), [speakeasy/windows/objman.py:82-85]()

## Summary of Key Functions

| Function | Description | Source |
| :--- | :--- | :--- |
| `get_handle()` | Allocates a new handle for a `KernelObject` | [speakeasy/windows/objman.py:122-126]() |
| `add_object()` | Adds an object to the manager and increments its reference count | [speakeasy/windows/objman.py:907-916]() |
| `get_object_from_handle()` | Retrieves a `KernelObject` instance using its Windows handle | [speakeasy/windows/objman.py:944-947]() |
| `add_symlink()` | Creates a symbolic link between two object names | [speakeasy/windows/objman.py:929-937]() |
| `init_driver_section()` | Populates `LDR_DATA_TABLE_ENTRY` for a driver object | [speakeasy/windows/objman.py:171-222]() |

Sources: [speakeasy/windows/objman.py:122-126](), [speakeasy/windows/objman.py:171-222](), [speakeasy/windows/objman.py:907-916](), [speakeasy/windows/objman.py:929-937](), [speakeasy/windows/objman.py:944-947]()

---

# Page: Process and Thread Management

# Process and Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)
- [speakeasy/windows/win32.py](speakeasy/windows/win32.py)
- [speakeasy/winenv/defs/nt/ntoskrnl.py](speakeasy/winenv/defs/nt/ntoskrnl.py)
- [tests/test_process_parameters.py](tests/test_process_parameters.py)

</details>



## Purpose and Scope

This document describes how Speakeasy emulates Windows processes and threads, including the Process Environment Block (PEB), Thread Environment Block (TEB), thread contexts, and structured exception handling (SEH). These components provide the foundational OS-level structures that malware expects when executing in a Windows environment.

For information about the Object Manager that tracks these objects, see [Object Manager](#4.3). For information about memory management used by these structures, see [Memory Management](#4.1). For the emulator classes that orchestrate these objects, see [User-Mode Emulation](#2.3) and [Kernel-Mode Emulation](#2.4).

---

## Process Object (EPROCESS)

### Overview

The `Process` class represents a Windows `EPROCESS` kernel object. Each process contains metadata about the running binary, loaded modules, threads, and environment structures.

```mermaid
graph TB
    subgraph ProcessObject["Process Object (EPROCESS)"]
        direction TB
        PROC["Process<br/>(speakeasy/windows/objman.py:459)"]
        PROC_ATTRS["<b>Key Attributes:</b><br/>• pid (process ID)<br/>• base (image base address)<br/>• name, path, cmdline<br/>• threads: list[Thread]<br/>• modules: list[RuntimeModule]<br/>• pe (PE metadata)<br/>• session (session ID)<br/>• token: Token"]
        
        PROC --> PROC_ATTRS
    end
    
    subgraph PEBStruct["PEB Structures"]
        direction TB
        PEB["PEB<br/>(speakeasy/windows/objman.py:687)"]
        PEBLDR["PebLdrData<br/>(speakeasy/windows/objman.py:720)"]
        PROCPARAM["RTL_USER_PROCESS_PARAMETERS<br/>(speakeasy/winenv/defs/nt/ntoskrnl.py:255)"]
        LDTE["LdrDataTableEntry[]<br/>(speakeasy/windows/objman.py:727)"]
        
        PEB --> PEBLDR
        PEB --> PROCPARAM
        PEBLDR --> LDTE
    end
    
    subgraph ThreadStruct["Thread Structures"]
        THREADS["threads: list[Thread]"]
        CONSOLE["console: Console"]
        TOKEN["token: Token"]
    end
    
    PROC --> PEBStruct
    PROC --> ThreadStruct
```

**Sources:** [speakeasy/windows/objman.py:459-661](), [speakeasy/winenv/defs/nt/ntoskrnl.py:255-300]()

### Process Initialization

Process objects are created in several contexts:

| Context | Creation Point | Purpose |
|---------|---------------|---------|
| Main module | [speakeasy/windows/win32.py:302-307]() | Created for the primary executable being emulated |
| Container process | [speakeasy/windows/win32.py:565-580]() | Hosts shellcode or DLLs without a main executable |
| Configured processes | [speakeasy/windows/win32.py:140-160]() | Pre-configured background processes from config |
| Child processes | [speakeasy/windows/win32.py:330-346]() | Spawned during emulation via CreateProcess APIs |

**Process Initialization Flow:**

```mermaid
flowchart TD
    START["Process Creation"] --> INIT["Process.__init__()"]
    
    INIT --> ALLOC_EPROCESS["Allocate EPROCESS structure<br/>(speakeasy/windows/objman.py:470)"]
    ALLOC_EPROCESS --> SET_ATTRS["Set attributes:<br/>• pid = auto-generated ID<br/>• base, name, path<br/>• cmdline, session"]
    
    SET_ATTRS --> INIT_PEB["Initialize PEB<br/>(speakeasy/windows/objman.py:498)"]
    INIT_PEB --> INIT_PROCPARAM["Set ProcessParameters<br/>(speakeasy/windows/objman.py:525-528)"]
    
    INIT_PROCPARAM --> CREATE_TOKEN["Create security Token<br/>(speakeasy/windows/objman.py:488-489)"]
    CREATE_TOKEN --> CHECK_CONSOLE["Check if console subsystem<br/>(speakeasy/windows/objman.py:507-518)"]
    
    CHECK_CONSOLE -->|Yes| ALLOC_CONSOLE["alloc_console()<br/>(speakeasy/windows/objman.py:530-536)"]
    CHECK_CONSOLE -->|No| COMPLETE["Process object ready"]
    ALLOC_CONSOLE --> COMPLETE
    
    COMPLETE --> ADD_TO_OM["Add to ObjectManager<br/>(speakeasy/windows/win32.py:304)"]
```

**Sources:** [speakeasy/windows/objman.py:459-518](), [speakeasy/windows/win32.py:302-307]()

### Process Structure Fields

The `Process` object wraps a native `EPROCESS` structure and maintains additional emulation-specific fields:

| Field | Type | Description |
|-------|------|-------------|
| `address` | int | Memory address of EPROCESS structure [speakeasy/windows/objman.py:470]() |
| `pid` | int | Process identifier (auto-generated) [speakeasy/windows/objman.py:79]() |
| `base` | int | Base address of main executable image [speakeasy/windows/objman.py:465]() |
| `name` | str | Process name [speakeasy/windows/objman.py:463]() |
| `path` | str | Full path to executable [speakeasy/windows/objman.py:464]() |
| `cmdline` | str | Command line arguments [speakeasy/windows/objman.py:466]() |
| `threads` | list[Thread] | List of threads in this process [speakeasy/windows/objman.py:467]() |
| `modules` | list | User-mode modules loaded in process [speakeasy/windows/objman.py:468]() |
| `peb` | PEB | Process Environment Block [speakeasy/windows/objman.py:469]() |
| `peb_ldr_data` | PebLdrData | Loader data structure [speakeasy/windows/objman.py:471]() |
| `ldr_entries` | list | Module list entries [speakeasy/windows/objman.py:472]() |
| `console` | Console | Console handle [speakeasy/windows/objman.py:473]() |
| `token` | Token | Security token object [speakeasy/windows/objman.py:474]() |

**Sources:** [speakeasy/windows/objman.py:459-480]()

---

## Thread Object (ETHREAD)

### Overview

The `Thread` class represents a Windows `ETHREAD` kernel object. Each thread maintains its own execution context, stack, thread-local storage, and exception handling state.

```mermaid
graph TB
    subgraph ThreadObject["Thread Object (ETHREAD)"]
        direction TB
        THREAD["Thread<br/>(speakeasy/windows/objman.py:374)"]
        THREAD_ATTRS["<b>Key Attributes:</b><br/>• tid (thread ID)<br/>• stack_base, stack_commit<br/>• teb (Thread Environment Block)<br/>• ctx (thread context)<br/>• seh (exception handling)<br/>• last_error<br/>• suspend_count"]
        
        THREAD --> THREAD_ATTRS
    end
    
    subgraph TEBStruct["TEB Structure"]
        TEB["TEB<br/>(speakeasy/windows/objman.py:704)"]
        TEB_FIELDS["<b>TEB Fields:</b><br/>• NtTib.StackBase<br/>• NtTib.StackLimit<br/>• NtTib.Self<br/>• ProcessEnvironmentBlock"]
        
        TEB --> TEB_FIELDS
    end
    
    subgraph SEHStruct["SEH Structures"]
        SEH["SEH<br/>(speakeasy/windows/objman.py:30)"]
        SEH_COMP["<b>Components:</b><br/>• context, context_address<br/>• frames: list[Frame]<br/>• record (exception record)"]
        
        SEH --> SEH_COMP
    end
    
    THREAD --> TEBStruct
    THREAD --> SEHStruct
```

**Sources:** [speakeasy/windows/objman.py:374-448]()

### Thread Initialization

Threads are created when a module begins execution or when new threads are spawned via API calls.

```mermaid
flowchart TD
    START["Thread Creation"] --> INIT["Thread.__init__()<br/>(speakeasy/windows/objman.py:380)"]
    
    INIT --> ALLOC_ETHREAD["Allocate ETHREAD structure<br/>(speakeasy/windows/objman.py:384)"]
    ALLOC_ETHREAD --> SET_ATTRS["Set attributes:<br/>• tid = auto-generated ID<br/>• stack_base, stack_commit<br/>• suspend_count = 0"]
    
    SET_ATTRS --> CREATE_SEH["Create SEH object<br/>(speakeasy/windows/objman.py:389)"]
    CREATE_SEH --> INIT_CTX["Initialize thread context<br/>(speakeasy/windows/objman.py:392)"]
    
    INIT_CTX --> CREATE_TOKEN["Create security Token<br/>(speakeasy/windows/objman.py:395)"]
    CREATE_TOKEN --> WRITE_BACK["Write ETHREAD to memory<br/>(speakeasy/windows/objman.py:400)"]
    
    WRITE_BACK --> INIT_TEB["init_teb() called from emulator<br/>(speakeasy/windows/win32.py:321, speakeasy/windows/objman.py:424)"]
    
    INIT_TEB --> SET_TEB_STACK["Set TEB.NtTib.StackBase/StackLimit<br/>(speakeasy/windows/objman.py:428-430)"]
    SET_TEB_STACK --> SET_TEB_PEB["Set TEB.ProcessEnvironmentBlock<br/>(speakeasy/windows/objman.py:431)"]
    SET_TEB_PEB --> WRITE_TEB["Write TEB to memory<br/>(speakeasy/windows/objman.py:432)"]
```

**Sources:** [speakeasy/windows/objman.py:380-432](), [speakeasy/windows/win32.py:309-321]()

---

## Process Environment Block (PEB)

### Overview

The PEB is a critical Windows structure containing process-wide information. Malware frequently parses the PEB to resolve API addresses or enumerate loaded modules.

**PEB Structure Hierarchy:**

```mermaid
graph TB
    subgraph PEBRoot["PEB Structure"]
        PEB_ADDR["PEB<br/>Address: fs:[0x30] (x86)<br/>gs:[0x60] (x64)"]
        PEB_FIELDS["<b>Key Fields:</b><br/>• ImageBaseAddress<br/>• Ldr (→ PEB_LDR_DATA)<br/>• ProcessParameters"]
        
        PEB_ADDR --> PEB_FIELDS
    end
    
    subgraph PEBLdrData["PEB_LDR_DATA"]
        PEBLDR_ADDR["PebLdrData"]
        PEBLDR_LISTS["<b>Module Lists:</b><br/>• InLoadOrderModuleList<br/>• InMemoryOrderModuleList<br/>• InInitializationOrderModuleList"]
        
        PEBLDR_ADDR --> PEBLDR_LISTS
    end
    
    subgraph LDTEList["LDR_DATA_TABLE_ENTRY Chain"]
        LDTE1["LdrDataTableEntry[0]<br/>(Main EXE)"]
        LDTE2["LdrDataTableEntry[1]<br/>(ntdll.dll)"]
        
        LDTE1 --> LDTE2
        LDTE2 -.->|Circular| LDTE1
    end
    
    PEB_FIELDS --> PEBLDR_ADDR
    PEBLDR_LISTS --> LDTE1
```

**Sources:** [speakeasy/windows/objman.py:687-702](), [speakeasy/windows/objman.py:720-738]()

### RTL_USER_PROCESS_PARAMETERS

The `ProcessParameters` field in the PEB points to an `RTL_USER_PROCESS_PARAMETERS` structure. This structure contains the command line, environment variables, and image path.

| Field | Offset (x86) | Offset (x64) | Description |
|-------|--------------|--------------|-------------|
| `ConsoleHandle` | 0x10 | 0x10 | Handle to the console [speakeasy/tests/test_process_parameters.py:15, 31]() |
| `ImagePathName` | 0x38 | 0x60 | Path to the process image [speakeasy/tests/test_process_parameters.py:21, 37]() |
| `CommandLine` | 0x40 | 0x70 | Process command line [speakeasy/tests/test_process_parameters.py:22, 38]() |
| `Environment` | 0x48 | 0x80 | Pointer to environment block [speakeasy/tests/test_process_parameters.py:23, 39]() |

**Sources:** [speakeasy/tests/test_process_parameters.py:10-40](), [speakeasy/winenv/defs/nt/ntoskrnl.py:255-300]()

---

## Structured Exception Handling (SEH)

### SEH Overview

The `SEH` class implements Windows structured exception handling, allowing emulated code to register and invoke exception handlers.

**SEH Components:**

```mermaid
graph TB
    subgraph SEHRoot["SEH Object"]
        SEH_OBJ["SEH<br/>(speakeasy/windows/objman.py:30)"]
        SEH_STATE["<b>State:</b><br/>• context (exception context)<br/>• last_exception_code<br/>• exception_ptrs"]
        
        SEH_OBJ --> SEH_STATE
    end
    
    subgraph SEHFrames["Exception Frames"]
        FRAMES["frames: list[Frame]"]
        FRAME1["Frame<br/>(speakeasy/windows/objman.py:41)"]
        FRAME_COMP["<b>Frame Components:</b><br/>• entry (handler address)<br/>• scope_table<br/>• scope_records[]"]
        
        FRAMES --> FRAME1
        FRAME1 --> FRAME_COMP
    end
    
    subgraph ScopeRec["Scope Records"]
        SCOPE["ScopeRecord<br/>(speakeasy/windows/objman.py:35)"]
        SCOPE_STATE["<b>State:</b><br/>• filter_called<br/>• handler_called"]
        
        SCOPE --> SCOPE_STATE
    end
    
    SEH_OBJ --> FRAMES
    FRAME_COMP --> SCOPE
```

**Sources:** [speakeasy/windows/objman.py:30-71]()

### SEH Operations

| Method | Purpose | Location |
|--------|---------|----------|
| `set_context(context, address)` | Set exception context and its memory address | [speakeasy/windows/objman.py:61-63]() |
| `clear_frames()` | Clear all exception frames | [speakeasy/windows/objman.py:65-66]() |
| `add_frame(entry, scope_table, records)` | Add new exception frame to stack | [speakeasy/windows/objman.py:68-70]() |

**Sources:** [speakeasy/windows/objman.py:30-71]()

---

## Summary

Process and thread management in Speakeasy provides faithful emulation of Windows process and thread structures:

| Component | Class | Key Responsibilities |
|-----------|-------|---------------------|
| Process | `Process` (EPROCESS) | Process metadata, PEB, module lists, threads [speakeasy/windows/objman.py:459]() |
| Thread | `Thread` (ETHREAD) | Thread execution state, TEB, context, SEH [speakeasy/windows/objman.py:374]() |
| PEB | `PEB` | Process environment, module loader data, parameters [speakeasy/windows/objman.py:687]() |
| TEB | `TEB` | Thread environment, stack info, PEB pointer [speakeasy/windows/objman.py:704]() |
| SEH | `SEH` | Exception handling frames and contexts [speakeasy/windows/objman.py:30]() |
| Console | `Console` | Represents a console window object [speakeasy/windows/objman.py:13]() |

**Sources:** [speakeasy/windows/objman.py:1-888](), [speakeasy/windows/win32.py:1-450]()

---

# Page: Emulated Subsystems

# Emulated Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/cryptman.py](speakeasy/windows/cryptman.py)
- [speakeasy/windows/fileman.py](speakeasy/windows/fileman.py)
- [speakeasy/windows/netman.py](speakeasy/windows/netman.py)
- [speakeasy/windows/regman.py](speakeasy/windows/regman.py)
- [speakeasy/windows/sessman.py](speakeasy/windows/sessman.py)
- [speakeasy/winenv/defs/registry/reg.py](speakeasy/winenv/defs/registry/reg.py)

</details>



## Overview

This page provides a high-level overview of the core OS subsystems emulated by Speakeasy. These subsystems work in concert to provide a consistent Windows environment for malware, allowing it to interact with a virtualized file system, registry, network, and session manager without impacting the host system.

Each subsystem is managed by a specific manager class (e.g., `FileManager`, `RegistryManager`) which is typically initialized within the `WindowsEmulator` [speakeasy/windows/winemu.py:106-112]().

## Subsystem Architecture

The following diagram maps the high-level subsystem names to their respective implementation classes in the codebase.

### Subsystem Entity Map
```mermaid
flowchart TD
    subgraph "Logic Space"
        FS["File System"]
        REG["Registry"]
        NET["Network"]
        SESS["Session/UI"]
        CRY["Cryptography"]
    end

    subgraph "Code Entity Space (speakeasy/windows/)"
        FM["FileManager
        (fileman.py)"]
        RM["RegistryManager
        (regman.py)"]
        NM["NetworkManager
        (netman.py)"]
        SM["SessionManager
        (sessman.py)"]
        CM["CryptoManager
        (cryptman.py)"]
    end

    FS --> FM
    REG --> RM
    NET --> NM
    SESS --> SM
    CRY --> CM

    subgraph "Data Objects"
        File["File / Pipe"]
        RegKey["RegKey / RegValue"]
        Socket["Socket / WininetRequest"]
        Window["Window / Desktop"]
    end

    FM -.-> File
    RM -.-> RegKey
    NM -.-> Socket
    SM -.-> Window
```
Sources: [speakeasy/windows/fileman.py:212-216](), [speakeasy/windows/regman.py:92-97](), [speakeasy/windows/netman.py:288-292](), [speakeasy/windows/sessman.py:94-100](), [speakeasy/windows/cryptman.py:47-52]()

---

## File System Emulation
The `FileManager` class handles all I/O operations directed at the file system. It translates Windows paths into virtual file objects and manages file handles.

*   **Virtualization**: It uses a configuration-driven approach to map emulated paths to host files or synthetic data [speakeasy/windows/fileman.py:237-242]().
*   **Memory Mapping**: Supports `MapViewOfFile` logic via `FileMap` and `MapView` classes [speakeasy/windows/fileman.py:30-60]().
*   **Special Objects**: Handles named pipes through the `Pipe` class [speakeasy/windows/fileman.py:191-198]().

For details, see [File System Emulation](#5.1).
Sources: [speakeasy/windows/fileman.py:67-74](), [speakeasy/windows/fileman.py:212-228]()

## Registry Emulation
The `RegistryManager` provides a hierarchical key-value store that mimics the Windows Registry.

*   **Hives**: Initializes standard hives like `HKEY_LOCAL_MACHINE` and `HKEY_CURRENT_USER` [speakeasy/windows/regman.py:104-108]().
*   **Volatility**: Keys can be created dynamically during emulation or pre-populated from the `SpeakeasyConfig` [speakeasy/windows/regman.py:159-176]().
*   **Data Types**: Supports standard types such as `REG_SZ`, `REG_DWORD`, and `REG_BINARY` [speakeasy/winenv/defs/registry/reg.py:7-13]().

For details, see [Registry Emulation](#5.2).
Sources: [speakeasy/windows/regman.py:15-24](), [speakeasy/windows/regman.py:57-65]()

## Network Emulation
The network subsystem captures and responds to network activity, preventing actual traffic from leaving the analysis environment.

*   **Sockets**: Emulates Berkeley-style sockets and Windows Sockets (Winsock) via the `Socket` class [speakeasy/windows/netman.py:31-45]().
*   **High-Level Protocols**: Provides specific handlers for `WinInet` and `WinHTTP` components, allowing for stateful HTTP request/response simulation [speakeasy/windows/netman.py:84-110]().
*   **Kernel Network**: Supports WSK (Winsock Kernel) for drivers [speakeasy/windows/netman.py:75-81]().

For details, see [Network Emulation](#5.3).
Sources: [speakeasy/windows/netman.py:232-234](), [speakeasy/windows/netman.py:288-305]()

## Session and Window Management
The `SessionManager` tracks the interactive state of the emulated Windows environment.

*   **Hierarchy**: Manages the relationship between Sessions, Window Stations, and Desktops [speakeasy/windows/sessman.py:111-123]().
*   **UI Elements**: Tracks registered window classes (`WindowClass`) and active windows (`Window`) [speakeasy/windows/sessman.py:72-91]().
*   **Interactivity**: Provides handles for Device Contexts (DC) used in GDI operations [speakeasy/windows/sessman.py:147-148]().

For details, see [Session and Window Management](#5.4).
Sources: [speakeasy/windows/sessman.py:22-29](), [speakeasy/windows/sessman.py:94-108]()

## Cryptographic Services
The `CryptoManager` manages cryptographic contexts and keys used by `advapi32` and `bcrypt` APIs.

*   **Contexts**: Tracks `CryptContext` objects which store provider information and flags [speakeasy/windows/cryptman.py:14-27]().
*   **Key Management**: Handles the importing and generation of `CryptKey` objects [speakeasy/windows/cryptman.py:4-11]().

Sources: [speakeasy/windows/cryptman.py:47-55](), [speakeasy/windows/cryptman.py:57-62]()

---

## Subsystem Interaction Flow

The following sequence diagram demonstrates how the `WindowsEmulator` coordinates these subsystems when an API is called.

### API to Subsystem Flow
```mermaid
sequenceDiagram
    participant Malware as "Emulated Malware"
    participant Hook as "API Hook (apihook.py)"
    participant Handler as "API Handler (e.g. kernel32.py)"
    participant FM as "FileManager"
    participant OM as "ObjectManager"

    Malware->>Hook: Call CreateFileW()
    Hook->>Handler: Route to CreateFileW
    Handler->>FM: file_open("C:\config.dat")
    FM->>FM: Resolve path & check config
    FM-->>Handler: Return File Object
    Handler->>OM: new_object(FileObject)
    OM-->>Handler: Return Handle (0x80)
    Handler-->>Malware: Return 0x80
```
Sources: [speakeasy/windows/winemu.py:1142-1155](), [speakeasy/windows/fileman.py:255-265](), [speakeasy/windows/objman.py:1-20]() (implied by context of ObjectManager in winemu)

---

# Page: File System Emulation

# File System Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/volumes.md](doc/volumes.md)
- [speakeasy/resources/files/default.bin](speakeasy/resources/files/default.bin)
- [speakeasy/volumes.py](speakeasy/volumes.py)
- [speakeasy/windows/fileman.py](speakeasy/windows/fileman.py)
- [speakeasy/windows/netman.py](speakeasy/windows/netman.py)
- [speakeasy/windows/sessman.py](speakeasy/windows/sessman.py)

</details>



## Overview

The File System Emulation subsystem in Speakeasy provides a virtualized Windows file system. This allows malware samples to perform complex I/O operations—such as creating persistence via dropped files, reading configuration data, or memory-mapping payloads—within a sandbox that does not affect the host machine. The subsystem is centered around the `FileManager` class, which manages the lifecycle of file handles, named pipes, and memory-mapped views.

Sources: [speakeasy/windows/fileman.py:1-17]()

## Architecture

The file system is implemented as a layered abstraction where high-level API handlers (like `kernel32.dll` or `ntoskrnl.exe`) call into the `FileManager`. The `FileManager` maintains the state of all open handles and maps them to internal `File`, `Pipe`, or `FileMap` objects.

### Entity Relationship Diagram
This diagram bridges the Windows System concepts to the specific Python classes in the Speakeasy codebase.

```mermaid
graph TD
    subgraph "Windows API Space"
        H["HANDLE"]
        PATH["File Path (C:\...)"]
    end

    subgraph "Speakeasy Code Entity Space"
        FM["FileManager"]
        F["File"]
        P["Pipe"]
        FMAP["FileMap"]
        MV["MapView"]
    end

    H -- "index into" --> FM
    PATH -- "resolved by" --> FM
    FM -- "manages" --> F
    FM -- "manages" --> P
    FM -- "manages" --> FMAP
    FMAP -- "contains" --> MV
    F <|-- P

    style FM stroke-width:2px
    style F stroke-width:2px
    style P stroke-width:2px
```
Sources: [speakeasy/windows/fileman.py:30-41](), [speakeasy/windows/fileman.py:43-66](), [speakeasy/windows/fileman.py:67-102](), [speakeasy/windows/fileman.py:191-210](), [speakeasy/windows/fileman.py:212-232]()

## Core Components

### FileManager
The `FileManager` ([speakeasy/windows/fileman.py:212-232]()) is the primary orchestrator. It tracks all active handles and handles the logic for discovering files based on the emulation configuration.

*   **Handle Management**: It maintains `file_handles`, `pipe_handles`, and `file_maps` dictionaries [speakeasy/windows/fileman.py:219-221]().
*   **Path Normalization**: It handles environment variables and root paths using `normalize_response_path` [speakeasy/windows/fileman.py:19-27]().
*   **Search Operations**: Implements `FindFirstFile`/`FindNextFile` logic by filtering its internal file list using `fnmatch` against patterns like `*.*` [speakeasy/windows/fileman.py:3-7]().

### File Objects
The `File` class ([speakeasy/windows/fileman.py:67-189]()) wraps file data, which is typically backed by an `io.BytesIO` stream [speakeasy/windows/fileman.py:79]().
*   **Data Provisioning**: If a file is accessed but has no data, `handle_file_data` [speakeasy/windows/fileman.py:165-189]() populates it based on the config (e.g., reading a host file or filling with a specific byte pattern).
*   **Write Tracking**: The `bytes_written` attribute tracks how much data the malware has written, which is used to identify "dropped" files in reports [speakeasy/windows/fileman.py:77]().

### File Mapping and Views
Speakeasy emulates the Windows memory-mapped file subsystem (e.g., `CreateFileMapping`, `MapViewOfFile`):
1.  **FileMap**: Represents the mapping object itself, which can be backed by a physical `File` or the system paging file [speakeasy/windows/fileman.py:43-56]().
2.  **MapView**: Represents a specific range of that mapping mapped into a process's virtual address space [speakeasy/windows/fileman.py:30-41]().

Sources: [speakeasy/windows/fileman.py:30-66](), [speakeasy/windows/fileman.py:243-249]()

## Volume Mounting
Speakeasy supports Docker-style volume mounting via the `-V` or `--volume` flag. This allows a host directory or file to be projected into the emulated guest's file system.

*   **Parsing**: `parse_volume_spec` splits host and guest paths, handling Windows drive letters [speakeasy/volumes.py:8-37]().
*   **Expansion**: `expand_volume_to_entries` recursively traverses host directories and generates `full_path` configuration entries for every file found [speakeasy/volumes.py:40-76]().
*   **Precedence**: Volume entries are prepended to the configuration so they take priority over default decoy files [speakeasy/volumes.py:79-97]().

Sources: [speakeasy/volumes.py:1-98](), [doc/volumes.md:1-48]()

## Data Flow: File Open Operation

The following diagram traces the logic when a malware sample attempts to open a file.

```mermaid
sequenceDiagram
    participant API as "Win32 API (kernel32.dll)"
    participant FM as "FileManager"
    participant CFG as "SpeakeasyConfig"
    participant F as "File Object"

    API->>FM: file_open(path, disposition)
    FM->>FM: get_file_from_path(path)
    
    alt File exists in memory
        FM->>F: duplicate()
        FM-->>API: return handle
    else File not in memory
        FM->>FM: get_emu_file(path)
        FM->>CFG: lookup(path/ext/default)
        CFG-->>FM: return file configuration
        FM->>F: init(path, config)
        FM->>FM: add to internal file list
        FM-->>API: return handle
    end
```
Sources: [speakeasy/windows/fileman.py:401-438](), [speakeasy/windows/fileman.py:324-370]()

## Configuration and Decoys

The `FileManager` relies on the `filesystem` section of the Speakeasy configuration to decide what content to serve when a file is opened:

| Mode | Logic | Source |
| :--- | :--- | :--- |
| `full_path` | Exact match on the emulated path (e.g. `C:\windows\system32\ntdll.dll`) | [speakeasy/windows/fileman.py:237-242]() |
| `by_ext` | Match based on file extension (e.g. all `.exe` files) | [speakeasy/windows/fileman.py:348-350]() |
| `default` | Fallback if no other rules match | [speakeasy/windows/fileman.py:361-362]() |
| `byte_fill` | Generates a stream of a specific byte (e.g. `0x00`) of a fixed size | [speakeasy/windows/fileman.py:178-187]() |

Sources: [speakeasy/windows/fileman.py:165-189](), [speakeasy/windows/fileman.py:324-370]()

## Named Pipes
Named pipes are treated as specialized files. The `Pipe` class tracks instance counts and buffer sizes (`out_size`, `in_size`) [speakeasy/windows/fileman.py:191-204](). They use a separate handle range (starting at `0x400`) to distinguish them from standard file handles [speakeasy/windows/fileman.py:196]().

Sources: [speakeasy/windows/fileman.py:191-210]()

---

# Page: Registry Emulation

# Registry Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/regman.py](speakeasy/windows/regman.py)
- [speakeasy/winenv/api/usermode/advapi32.py](speakeasy/winenv/api/usermode/advapi32.py)
- [speakeasy/winenv/api/usermode/shell32.py](speakeasy/winenv/api/usermode/shell32.py)
- [speakeasy/winenv/defs/registry/reg.py](speakeasy/winenv/defs/registry/reg.py)

</details>



## Purpose and Scope

This document describes the registry emulation subsystem in Speakeasy, which provides a virtual Windows registry that malware samples can interact with during emulation. The registry emulator intercepts Windows Registry API calls, maintains an in-memory registry hierarchy, and tracks all registry operations for behavioral analysis.

For file system emulation, see [File System Emulation](5.1). For network emulation, see [Network Emulation](5.3). For overall emulated subsystem architecture, see [Core Architecture](2).

---

## System Architecture

The registry emulation system consists of three primary layers: the `RegistryManager` (state storage), **API handlers** (interception), and **profiling** (event recording).

### Registry Emulation Components

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Manager** | `RegistryManager` | Orchestrates key/value storage and handle resolution. |
| **Key Object** | `RegKey` | Represents a specific registry key and its associated values. |
| **Value Object** | `RegValue` | Stores the name, type, and data for a registry entry. |
| **API Handler** | `AdvApi32` | Implements the logic for `advapi32.dll` exports like `RegOpenKeyEx`. |
| **Definitions** | `speakeasy.winenv.defs.registry.reg` | Contains constants for `HKEY` roots and `REG_` types. |

**Sources:** [speakeasy/windows/regman.py:15-108](), [speakeasy/winenv/api/usermode/advapi32.py:21-48](), [speakeasy/winenv/defs/registry/reg.py:7-26]()

### Data Flow Overview

The following diagram maps natural language operations to the specific code entities that handle them.

Title: Registry Operation Data Flow
```mermaid
graph TB
    subgraph "Emulated Binary"
        CODE["Emulated Code"]
        REGAPI["Registry API Calls<br/>RegOpenKey, RegSetValueEx, etc."]
    end
    
    subgraph "API Handler Layer (advapi32.py)"
        ADV32["AdvApi32 Handler Class"]
        HOOKS["@apihook decorated methods"]
    end
    
    subgraph "Registry Manager (regman.py)"
        REGMAN["RegistryManager Class"]
        KEYTREE["keys: list[RegKey]"]
        HANDLES["reg_handles: dict"]
    end
    
    subgraph "Storage Objects (regman.py)"
        KEY["RegKey Object"]
        VALUE["RegValue Object"]
    end
    
    subgraph "Event Recording (profiler_events.py)"
        PROF["Profiler"]
        EVENTS["REG_OPEN, REG_READ, REG_WRITE"]
    end
    
    CODE --> REGAPI
    REGAPI --> ADV32
    ADV32 --> HOOKS
    HOOKS --> REGMAN
    
    REGMAN --> KEYTREE
    REGMAN --> HANDLES
    
    KEYTREE --> KEY
    KEY --> VALUE
    
    HOOKS --> PROF
    PROF --> EVENTS
```

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:50-273](), [speakeasy/windows/regman.py:92-108]()

---

## Registry Manager Implementation

The `RegistryManager` is the core engine for managing the virtual registry. It is initialized with the root `HKEY` handles and can be pre-populated from the emulator configuration.

### Initialization and Root Keys
Upon instantiation, the `RegistryManager` creates the standard Windows root keys:
* `HKEY_CLASSES_ROOT` (0x80000000)
* `HKEY_CURRENT_USER` (0x80000001)
* `HKEY_LOCAL_MACHINE` (0x80000002)
* `HKEY_USERS` (0x80000003)

**Sources:** [speakeasy/windows/regman.py:9-12](), [speakeasy/windows/regman.py:104-107]()

### Key Resolution Logic
The manager resolves paths by normalizing them (e.g., converting `\registry\machine\` to `HKEY_LOCAL_MACHINE`) and searching its internal `keys` list.

Title: Registry Key Resolution
```mermaid
graph LR
    subgraph "RegistryManager"
        NORM["normalize_reg_path()"]
        GET_PATH["get_key_from_path()"]
        GET_HND["get_key_from_handle()"]
        GET_CFG["get_key_from_config()"]
    end
    
    subgraph "Resolution Sources"
        MEM["self.keys list"]
        HANDLES["self.reg_handles dict"]
        CONF["self.config.keys"]
    end

    NORM --> GET_PATH
    GET_PATH --> MEM
    GET_HND --> HANDLES
    GET_PATH --> GET_CFG
    GET_CFG --> CONF
```

**Sources:** [speakeasy/windows/regman.py:109-127](), [speakeasy/windows/regman.py:159-176]()

---

## Registry Value Management

### The RegValue Class
The `RegValue` class encapsulates a single registry entry. It includes a `normalize_value` method that ensures data types match Windows expectations (e.g., encoding `REG_BINARY` as base64 or converting string-based integers to Python `int`).

**Sources:** [speakeasy/windows/regman.py:15-55]()

### Supported Value Types
The emulator supports the standard set of Windows registry types defined in `speakeasy.winenv.defs.registry.reg`.

| Type Constant | Value | Description |
|--------------|-------|-------------|
| `REG_SZ` | 1 | Null-terminated string |
| `REG_EXPAND_SZ` | 2 | String with environment variables |
| `REG_BINARY` | 3 | Raw binary data |
| `REG_DWORD` | 4 | 32-bit integer |
| `REG_MULTI_SZ` | 7 | Array of null-terminated strings |
| `REG_QWORD` | 11 | 64-bit integer |

**Sources:** [speakeasy/winenv/defs/registry.reg.py:7-13]()

---

## API Hook Implementation

Registry operations are primarily handled in `advapi32.py`. These hooks bridge the gap between the emulated CPU state and the `RegistryManager`.

### Key Access Hooks
Functions like `RegOpenKey` and `RegOpenKeyEx` perform the following:
1.  **HKEY Resolution**: Determine if the provided `hKey` is a root constant or a dynamic handle.
2.  **Path Construction**: Combine the base key path with the `lpSubKey` string.
3.  **Manager Call**: Invoke `emu.regman.open_key(path)`.
4.  **Handle Management**: Write the resulting handle back to the process memory (`phkResult`).

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:50-140]()

### Value Access Hooks
`RegQueryValueEx` and `RegSetValueEx` manage the data flow for specific values:
*   **Query**: Retrieves the `RegValue` from the `RegKey`, encodes it based on the requested character width (ANSI/Unicode), and writes it to the buffer provided by the malware.
*   **Set**: Reads data from the malware's memory, creates or updates a `RegValue` object, and stores it in the `RegKey`.

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:142-273]()

---

## Event Tracking and Profiling

Every registry interaction is recorded as a profiler event. This allows Speakeasy to generate a behavioral report showing exactly what the malware attempted to read or modify.

### Event Types Captured
The following events are imported from `speakeasy.profiler_events`:
*   `REG_OPEN`: Recorded when a key is successfully opened.
*   `REG_CREATE`: Recorded when a new key is created.
*   `REG_READ`: Records the value name, the data read, and the buffer size.
*   `REG_WRITE`: Records the value name and the data being written.
*   `REG_LIST`: Recorded during key enumeration (e.g., `RegEnumKeyEx`).

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:14](), [speakeasy/winenv/api/usermode/advapi32.py:90](), [speakeasy/winenv/api/usermode/advapi32.py:209-216]()

---

## Character Width and Encoding

Speakeasy handles both ANSI and Unicode variants of registry APIs. The `ApiHandler` provides `get_char_width(ctx)` to determine if the calling function was the "A" or "W" version.

*   **Read**: `read_mem_string` is used to pull paths and value names from emulated memory based on character width.
*   **Write**: Data returned to the malware (like `REG_SZ` strings) is encoded to match the expected format.

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:76-78](), [speakeasy/winenv/api/usermode/advapi32.py:159-162]()

---

## Summary of Key Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `RegistryManager` | `speakeasy/windows/regman.py` | Top-level container for all keys and handles. |
| `RegKey` | `speakeasy/windows/regman.py` | Container for a specific path and its `RegValue` objects. |
| `RegValue` | `speakeasy/windows/regman.py` | Data structure for a registry name/type/data triplet. |
| `AdvApi32` | `speakeasy/winenv/api/usermode/advapi32.py` | API implementation layer for user-mode registry access. |

**Sources:** [speakeasy/windows/regman.py:15-108](), [speakeasy/winenv/api/usermode/advapi32.py:21-48]()

---

# Page: Network Emulation

# Network Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/fileman.py](speakeasy/windows/fileman.py)
- [speakeasy/windows/netman.py](speakeasy/windows/netman.py)
- [speakeasy/windows/sessman.py](speakeasy/windows/sessman.py)
- [speakeasy/winenv/api/kernelmode/netio.py](speakeasy/winenv/api/kernelmode/netio.py)
- [speakeasy/winenv/api/kernelmode/wdfldr.py](speakeasy/winenv/api/kernelmode/wdfldr.py)
- [speakeasy/winenv/api/usermode/dnsapi.py](speakeasy/winenv/api/usermode/dnsapi.py)
- [speakeasy/winenv/api/usermode/urlmon.py](speakeasy/winenv/api/usermode/urlmon.py)
- [speakeasy/winenv/api/usermode/winhttp.py](speakeasy/winenv/api/usermode/winhttp.py)
- [speakeasy/winenv/api/usermode/wininet.py](speakeasy/winenv/api/usermode/wininet.py)
- [speakeasy/winenv/api/usermode/ws2_32.py](speakeasy/winenv/api/usermode/ws2_32.py)
- [speakeasy/winenv/defs/wininet.py](speakeasy/winenv/defs/wininet.py)
- [speakeasy/winenv/defs/winsock/winsock.py](speakeasy/winenv/defs/winsock/winsock.py)
- [speakeasy/winenv/defs/winsock/ws2_32.py](speakeasy/winenv/defs/winsock/ws2_32.py)

</details>



## Purpose and Scope

Network emulation provides a simulated networking environment for malware samples executing within Speakeasy. This subsystem intercepts and emulates network operations including socket creation, DNS resolution, HTTP/HTTPS requests, and connection establishment. Network emulation enables behavioral analysis of network-dependent malware without requiring actual network connectivity or risking exposure to command-and-control infrastructure.

For file system operations, see [File System Emulation](#5.1). For registry operations, see [Registry Emulation](#5.2).

**Sources:** [speakeasy/windows/winemu.py:27](), [speakeasy/windows/winemu.py:135]()

---

## Architecture Integration

The `NetworkManager` class in `speakeasy/windows/netman.py` serves as the central component for network emulation. It is instantiated during `WindowsEmulator` initialization and accessed by API handlers to fulfill networking-related API calls.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "Windows Emulator Core"
        WEMU["WindowsEmulator<br/>winemu.py"]
        NETMAN["NetworkManager<br/>netman.py"]
    end
    
    subgraph "User-Mode API Handlers"
        WS2["ws2_32.py<br/>Ws2_32 Class"]
        WININET["wininet.py<br/>Wininet Class"]
        WINHTTP["winhttp.py<br/>WinHttp Class"]
        DNSAPI["dnsapi.py<br/>DnsApi Class"]
        URLMON["urlmon.py<br/>Urlmon Class"]
    end

    subgraph "Kernel-Mode API Handlers"
        NETIO["netio.py<br/>Netio Class"]
    end
    
    WEMU -->|"self.netman"| NETMAN
    
    WS2 -->|"new_socket()"| NETMAN
    WININET -->|"new_wininet_inst()"| NETMAN
    WINHTTP -->|"new_wininet_inst()"| NETMAN
    DNSAPI -->|"name_lookup()"| NETMAN
    URLMON -->|"record_dns_event()"| NETMAN
    NETIO -->|"WskSocket"| NETMAN
    
    style NETMAN fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Sources:** [speakeasy/windows/winemu.py:133-136](), [speakeasy/winenv/api/usermode/ws2_32.py:37](), [speakeasy/winenv/api/usermode/wininet.py:38](), [speakeasy/winenv/api/kernelmode/netio.py:96]()

---

## NetworkManager and Socket Emulation

The `NetworkManager` maintains the state of all network objects, including raw sockets and high-level WinInet components.

### Socket Objects
Speakeasy emulates Windows sockets using the `Socket` and `WSKSocket` (Kernel-mode) classes.

| Class | Description | File |
|-------|-------------|------|
| `Socket` | Represents a standard user-mode Windows socket. Tracks file descriptors (`fd`), family, type, and protocol. | [speakeasy/windows/netman.py:31-45]() |
| `WSKSocket` | Represents a Winsock Kernel (WSK) socket used by drivers. | [speakeasy/windows/netman.py:75-82]() |
| `WskSocket` | A `KernelObject` wrapper for WSK sockets that provides dispatch tables for callbacks. | [speakeasy/winenv/api/kernelmode/netio.py:22-67]() |

### Data Flow: Socket Creation (Winsock)
When a malware sample calls `socket` or `WSASocket`, the `ws2_32.py` handler interacts with the `NetworkManager`.

```mermaid
sequenceDiagram
    participant Malware
    participant WS2 as ws2_32.py
    participant NM as NetworkManager
    
    Malware->>WS2: socket(af, type, protocol)
    WS2->>NM: new_socket(fam_str, sock_str, protocol, flags)
    NM->>NM: Generate FD (e.g. 0x100)
    NM->>NM: Create Socket object
    NM-->>WS2: Socket instance
    WS2-->>Malware: return fd
```

**Sources:** [speakeasy/winenv/api/usermode/ws2_32.py:73-97](), [speakeasy/winenv/api/usermode/ws2_32.py:138-159](), [speakeasy/windows/netman.py:31-45]()

---

## HTTP and WinInet Emulation

Speakeasy provides deep emulation for `wininet.dll` and `winhttp.dll`, tracking sessions, connections, and requests through a handle-based system.

### WinInet Component Hierarchy
The `NetworkManager` manages a tree of WinInet objects:
1.  **`WininetInstance`**: Created via `InternetOpen` / `WinHttpOpen`. [speakeasy/windows/netman.py:263]()
2.  **`WininetSession`**: Created via `InternetConnect` / `WinHttpConnect`. [speakeasy/windows/netman.py:232]()
3.  **`WininetRequest`**: Created via `HttpOpenRequest` / `WinHttpOpenRequest`. [speakeasy/windows/netman.py:105]()

### Configurable HTTP Responses
Malware requests can be satisfied using the emulation configuration. The `WininetRequest.get_response()` method searches the config for matching verbs or file extensions to return emulated data.

| Response Mode | Logic | Source |
|---------------|-------|--------|
| `by_ext` | Matches the file extension in the URL (e.g., `.exe`, `.php`). | [speakeasy/windows/netman.py:210-219]() |
| `default` | Returns a global default response if no specific match is found. | [speakeasy/windows/netman.py:220-227]() |

**Sources:** [speakeasy/winenv/api/usermode/wininet.py:41-144](), [speakeasy/winenv/api/usermode/winhttp.py:41-132](), [speakeasy/windows/netman.py:105-230]()

---

## DNS Resolution

DNS emulation intercepts hostname resolution requests (e.g., `gethostbyname`, `DnsQuery`) and provides configurable IP responses.

### DNS Implementation Mapping

```mermaid
graph LR
    subgraph "API Handlers"
        D_API["dnsapi.py"]
        W_API["ws2_32.py"]
        U_API["urlmon.py"]
    end
    
    subgraph "NetworkManager Functions"
        LOOKUP["name_lookup(name)"]
        TXT["get_dns_txt(name)"]
    end
    
    D_API -- "DnsQuery_" --> LOOKUP
    D_API -- "DnsQuery_" --> TXT
    W_API -- "gethostbyname" --> LOOKUP
    U_API -- "URLDownloadToFile" --> LOOKUP
```

- **`DnsQuery_`**: Supports `DNS_TYPE_TEXT` (TXT) records, often used by malware for C2 configuration or stage loading. [speakeasy/winenv/api/usermode/dnsapi.py:46-96]()
- **`name_lookup`**: Returns an IP address for a given hostname based on the configuration. [speakeasy/winenv/api/usermode/dnsapi.py:67]()

**Sources:** [speakeasy/winenv/api/usermode/dnsapi.py:32-97](), [speakeasy/winenv/api/usermode/ws2_32.py:343-370](), [speakeasy/winenv/api/usermode/urlmon.py:25-56]()

---

## Kernel-Mode Network (Netio)

Speakeasy emulates the **Winsock Kernel (WSK)** interface provided by `netio.sys`. This is critical for analyzing rootkits and drivers that perform network I/O.

### WSK Registration Flow
1.  **`WskRegister`**: The driver registers a client NPI (Network Programming Interface). [speakeasy/winenv/api/kernelmode/netio.py:116]()
2.  **`WskCaptureProviderNPI`**: The driver captures the provider dispatch table. Speakeasy populates this table with internal hooks to functions like `WskSocket`. [speakeasy/winenv/api/kernelmode/netio.py:130-160]()
3.  **`WskSocket`**: When called, Speakeasy creates a `WskSocket` object and returns a dispatch table containing callbacks for `WskSendTo`, `WskReceiveFrom`, etc. [speakeasy/winenv/api/kernelmode/netio.py:162-192]()

**Sources:** [speakeasy/winenv/api/kernelmode/netio.py:72-192](), [speakeasy/winenv/defs/wsk.py]()

---

## Event Recording

Network operations are recorded as events in the emulation report. API handlers use helper methods to log these actions.

| Helper Method | Description | Source |
|---------------|-------------|--------|
| `record_dns_event(name, ip)` | Logs a DNS resolution attempt. | [speakeasy/winenv/api/api.py]() |
| `record_http_event(srv, port, ...)` | Logs full HTTP request details including headers and body. | [speakeasy/winenv/api/usermode/winhttp.py:219]() |
| `record_network_event(...)` | Generic logger for socket connections and data transfers. | [speakeasy/winenv/api/api.py]() |

**Sources:** [speakeasy/winenv/api/usermode/winhttp.py:219](), [speakeasy/winenv/api/usermode/urlmon.py:48](), [speakeasy/winenv/api/usermode/dnsapi.py:68]()

---

# Page: Session and Window Management

# Session and Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/windows/fileman.py](speakeasy/windows/fileman.py)
- [speakeasy/windows/netman.py](speakeasy/windows/netman.py)
- [speakeasy/windows/sessman.py](speakeasy/windows/sessman.py)
- [speakeasy/winenv/api/usermode/user32.py](speakeasy/winenv/api/usermode/user32.py)
- [speakeasy/winenv/defs/windows/user32.py](speakeasy/winenv/defs/windows/user32.py)

</details>



This document describes Speakeasy's emulation of Windows session infrastructure, including window stations, desktops, window classes, windows, and the message-based windowing system. These components enable realistic execution of GUI-related malware code and interactive behavior through synthetic input.

---

## Overview

Windows organizes GUI resources hierarchically: a **window station** contains one or more **desktops**, each desktop contains **windows**, and each window is an instance of a **window class**. Speakeasy emulates this hierarchy through the `SessionManager` class, which maintains the session state and provides these objects to emulated code.

The session management system serves two primary purposes:

1. **API Fidelity**: Enable User32 API functions to return valid handles and objects.
2. **Behavioral Analysis**: Track window creation, message processing, and UI-related API calls.
3. **Synthetic Interaction**: Drive malware execution by generating fake keyboard and timer events.

### Key Components

| Component | Purpose | Primary APIs |
|-----------|---------|--------------|
| **SessionManager** | Central coordinator for all session objects | Created by `Win32Emulator` |
| **Window Station** | Top-level container for desktops | `CreateWindowStation`, `GetProcessWindowStation` |
| **Desktop** | Container for windows within a station | `OpenDesktop`, `GetDesktopWindow` |
| **Window Class** | Template defining window behavior | `RegisterClassEx`, `UnregisterClass` |
| **Window** | Individual window instance | `CreateWindowEx`, `FindWindow` |
| **Message Queue** | Thread-specific message storage | `GetMessage`, `PostMessage` |

Sources: [speakeasy/winenv/api/usermode/user32.py:28-49](), [speakeasy/windows/sessman.py:94-124]()

---

## Session Architecture

### Hierarchy and Relationships

```mermaid
graph TD
    SM["SessionManager"]
    
    WS["Station ('WinSta0')"]
    D1["Desktop ('Default')"]
    D2["Desktop ('Winlogon')"]
    D3["Desktop ('Disconnect')"]
    
    WC1["WindowClass ('Button')"]
    WC2["WindowClass (custom)"]
    
    W1["Window Instance 1"]
    W2["Window Instance 2"]
    W3["Desktop Window"]
    
    DC["Device Context (HDC)"]
    
    SM --> WS
    WS --> D1
    WS --> D2
    WS --> D3
    
    D1 --> W3
    
    SM --> WC1
    SM --> WC2
    
    WC1 --> W1
    WC2 --> W2
    
    SM --> DC
    
    D1 -.contains.-> W1
    D1 -.contains.-> W2
```

**Diagram: Session Object Hierarchy**

Each desktop has a special `desktop_window` that represents the desktop surface itself. Regular windows are created as children of this desktop window or other parent windows.

Sources: [speakeasy/windows/sessman.py:6-93](), [speakeasy/windows/sessman.py:112-124]()

---

## SessionManager Implementation

### Core Classes

The `SessionManager` uses a series of wrapper classes to represent Windows GUI objects, all inheriting from a base `GuiObject` which manages handle allocation.

| Class | Code Entity | Description |
|-------|-------------|-------------|
| `GuiObject` | [speakeasy/windows/sessman.py:6-20]() | Base class providing `get_handle()` starting at `0x120`. |
| `Session` | [speakeasy/windows/sessman.py:22-35]() | Represents a Windows Session (e.g., Session 0). |
| `Station` | [speakeasy/windows/sessman.py:38-52]() | Represents a window station (e.g., `WinSta0`). |
| `Desktop` | [speakeasy/windows/sessman.py:54-70]() | Represents a desktop. Creates a default `desktop_window` on init. |
| `Window` | [speakeasy/windows/sessman.py:72-81]() | Represents a specific window instance. |
| `WindowClass` | [speakeasy/windows/sessman.py:83-92]() | Stores a `WNDCLASSEX` structure and class name. |

### Core SessionManager Methods

`SessionManager` provides methods to create and retrieve these objects during API emulation:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `create_window_class` | `ATOM` | Registers a `WindowClass` and returns its handle. |
| `create_window` | `HWND` | Creates a `Window` instance and returns its handle. |
| `get_window_class` | `WindowClass` | Retrieves class by handle/atom or name string. |
| `get_window` | `Window` | Retrieves window by handle. |
| `get_device_context` | `HDC` | Returns the current device context handle. |

Sources: [speakeasy/windows/sessman.py:125-152]()

---

## Window Class and Window Management

### Window Class Registration

The `RegisterClassEx` API demonstrates the registration flow. It reads the `WNDCLASSEX` structure from guest memory and registers it with the `SessionManager`.

```mermaid
graph TD
    API["user32.py:RegisterClassEx"]
    READ["mem_cast(WNDCLASSEX, Arg1)"]
    NAME["read_mem_string(lpszClassName)"]
    CREATE["sessman.create_window_class(wclass, cn)"]
    ATOM["Return ATOM identifier"]
    
    API --> READ
    READ --> NAME
    NAME --> CREATE
    CREATE --> ATOM
```

**Diagram: Window Class Registration Flow**

Sources: [speakeasy/winenv/api/usermode/user32.py:177-197](), [speakeasy/winenv/defs/windows/user32.py:62-77]()

### Window Creation

The `CreateWindowEx` API creates window instances from registered classes. The `SessionManager` tracks these instances, allowing malware to later find them via `FindWindow`.

```python
# From CreateWindowEx implementation
cn = self.read_mem_string(lpClassName, cw)
wn = self.read_mem_string(lpWindowName, cw)
hnd = self.sessman.create_window(wn, cn)
```

Sources: [speakeasy/winenv/api/usermode/user32.py:317-348](), [speakeasy/windows/sessman.py:133-140]()

---

## Window Message System

Windows uses an asynchronous message-passing architecture. Speakeasy emulates this through thread-specific message queues and synthetic event generation.

### Message Structure

The `MSG` structure represents a window message:

```python
class MSG(EmuStruct):
    hwnd: Ptr         # Window handle receiving the message
    message: uint32   # Message identifier (WM_PAINT, WM_TIMER, etc.)
    wParam: Ptr       # Additional message data
    lParam: Ptr       # Additional message data  
    time: uint32      # Message post time
```

Sources: [speakeasy/winenv/defs/windows/user32.py:31-42]()

### Message Processing and Synthetic Input

The `GetMessage` implementation is the primary driver for interactive emulation. When the real message queue is empty, Speakeasy injects synthetic events to keep the malware running.

```mermaid
graph TD
    GET["user32.py:GetMessage"]
    QUEUE["thread.message_queue.pop(0)"]
    TIMER["self.timer_count > 0?"]
    HOOK["get_synthetic_keyboard_hook()"]
    
    GET --> QUEUE
    QUEUE --"Empty"--> TIMER
    TIMER --"Yes"--> T_MSG["Inject WM_TIMER"]
    TIMER --"No"--> HOOK
    HOOK --"Found"--> H_MSG["emit_synthetic_keyboard_hook_event"]
```

**Diagram: Message Retrieval and Synthetic Injection**

1. **Timers**: If `timer_count > 0` (incremented by `SetTimer`), a `WM_TIMER` message is generated [speakeasy/winenv/api/usermode/user32.py:699-702]().
2. **Keyboard Hooks**: If a low-level keyboard hook (`WH_KEYBOARD_LL`) is registered, Speakeasy emits synthetic key events [speakeasy/winenv/api/usermode/user32.py:704-706]().

Sources: [speakeasy/winenv/api/usermode/user32.py:681-720](), [speakeasy/winenv/api/usermode/user32.py:1344-1368]()

---

## Synthetic Input System

Speakeasy provides a way to "interact" with malware that waits for specific user input (e.g., keyloggers or bankers).

### Keyboard Hook Events

The `emit_synthetic_keyboard_hook_event` function creates a `KBDLLHOOKSTRUCT` and sets up a callback to the malware's hook procedure.

```python
# From emit_synthetic_keyboard_hook_event
vkey = self.synthetic_hook_keys[hook_index] # e.g., 0x41 ('A')
wparam = windefs.WM_KEYDOWN if (hook_index % 2 == 0) else windefs.WM_SYSKEYDOWN

kbd = windefs.KBDLLHOOKSTRUCT(emu.get_ptr_size())
kbd.vkCode = vkey
# ...
self.setup_callback(lpfn, (0, wparam, kbd_ptr), caller_argv=caller_argv)
```

The system cycles through a predefined list of keys: `[0x41, 0x42, 0x43]` (A, B, C) [speakeasy/winenv/api/usermode/user32.py:52-53]().

### Async Key State

For malware using `GetAsyncKeyState` to poll the keyboard, Speakeasy returns synthetic states:

```python
def get_synthetic_async_key_state(self, vkey):
    if vkey != self.synthetic_async_keys[self.synthetic_async_key_index]:
        return 0
    self.synthetic_async_key_index += 1
    return 0x8001 # Key is pressed
```

Sources: [speakeasy/winenv/api/usermode/user32.py:63-72](), [speakeasy/winenv/api/usermode/user32.py:79-106]()

---

## Window Hooks

Malware often uses hooks to intercept system-wide events. Speakeasy tracks these in the `window_hooks` dictionary.

| API | Description | Implementation |
|-----|-------------|----------------|
| `SetWindowsHookEx` | Registers a hook | Stores `(idHook, lpfn, hmod)` in `window_hooks` [speakeasy/winenv/api/usermode/user32.py:632-651](). |
| `UnhookWindowsHookEx` | Removes a hook | Deletes the entry from `window_hooks` [speakeasy/winenv/api/usermode/user32.py:653-661](). |
| `CallNextHookEx` | Passes hook info to next handler | Returns 0 (stubbed) [speakeasy/winenv/api/usermode/user32.py:663-671](). |

Sources: [speakeasy/winenv/api/usermode/user32.py:632-671](), [speakeasy/winenv/defs/windows/user32.py:7-21]()

---

## Window Procedure Callbacks

Speakeasy supports invoking window procedures (`WndProc`) and dialog procedures via `setup_callback`. This allows the emulator to jump into the malware's message handling logic.

```python
# Example: Triggering a WM_PAINT message in UpdateWindow
window = self.sessman.get_window(hnd)
wc = self.sessman.get_window_class(window.class_name)
if wc.wclass.lpfnWndProc:
    cb_args = (hnd, windefs.WM_PAINT, 0, 0)
    self.setup_callback(wc.wclass.lpfnWndProc, cb_args, caller_argv=argv)
```

Sources: [speakeasy/winenv/api/usermode/user32.py:276-283](), [speakeasy/winenv/api/usermode/user32.py:991-992]()

---

# Page: Profiling and Reporting

# Profiling and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/profiler_events.py](speakeasy/profiler_events.py)
- [speakeasy/report.py](speakeasy/report.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [tests/test_error_context.py](tests/test_error_context.py)
- [tests/test_profiler_artifacts.py](tests/test_profiler_artifacts.py)

</details>



This document explains how Speakeasy collects behavioral telemetry during emulation and generates structured analysis reports. The profiling system captures API calls, file/registry/network operations, memory accesses, and runtime artifacts into a hierarchical data model that can be serialized to JSON.

For information about the hook system that generates profiling events, see [Hooking and Instrumentation](#2.5). For configuration options controlling profiling behavior, see [Configuration System](#7.1).

## Purpose and Scope

The profiling and reporting subsystem has two primary responsibilities:

1.  **Event Collection**: Recording behavioral events during emulation runs through the `Profiler` class.
2.  **Report Generation**: Transforming collected events and artifacts into structured `Report` objects for JSON serialization.

The profiling system bridges runtime execution state with persistent analysis artifacts. For detailed technical implementation of these systems, see the following child pages:

*   **[Event Collection System](#6.1)**: Details on the `Profiler` class, `ArtifactStore`, and specific event types (API, File, Registry, Network).
*   **[Report Generation](#6.2)**: Details on the `Report` Pydantic models, JSON schema, and how execution data is mapped to the final output.

## Core Architecture

The profiling system organizes behavioral data around execution primitives called "runs". Each run represents a distinct execution context (thread entry, exported function, callback) and maintains its own event timeline and telemetry.

```mermaid
graph TB
    subgraph "Emulation Layer"
        EMU["BinaryEmulator / WindowsEmulator"]
        HOOKS["Hook Handlers"]
    end
    
    subgraph "Profiler Core"
        PROF["Profiler"]
        RUNS["runs: list[Run]"]
        CURR["Current Run"]
    end
    
    subgraph "Per-Run Telemetry"
        RUN["Run"]
        EVENTS["events: list[AnyEvent]"]
        COV["coverage: set[int]"]
        SYMACCESS["sym_access: dict[int, MemAccess]"]
        DYNCOD["dyn_code: dict"]
        DROPPED["dropped_files: list"]
    end
    
    subgraph "Binary Data Store"
        ASTORE["ArtifactStore"]
        DEDUPE["SHA-256 Deduplication"]
    end
    
    subgraph "Report Output"
        REPORT["Report"]
        ENTRYPTS["entry_points: list[EntryPoint]"]
        DATAMAP["data: dict[sha256, DataArtifact]"]
    end
    
    EMU --> HOOKS
    HOOKS -->|"record_api_event()"| PROF
    HOOKS -->|"record_file_access_event()"| PROF
    HOOKS -->|"record_registry_access_event()"| PROF
    
    PROF --> CURR
    PROF --> RUNS
    PROF --> ASTORE
    
    CURR --> RUN
    RUN --> EVENTS
    RUN --> COV
    RUN --> SYMACCESS
    
    ASTORE --> DEDUPE
    
    PROF -->|"get_report()"| REPORT
    RUNS --> ENTRYPTS
    ASTORE --> DATAMAP
    REPORT --> ENTRYPTS
    REPORT --> DATAMAP
```

**Sources**: [speakeasy/profiler.py:91-151](), [speakeasy/report.py:575-676]()

### The Profiler Class

The `Profiler` class serves as the central event collection hub. It is instantiated once per emulation session and persists across all runs. It manages the `ArtifactStore` for deduplicating binary data such as written files or network buffers.

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `runs` | `list[Run]` | Collection of all execution primitives tracked. |
| `artifact_store` | `ArtifactStore` | Binary data deduplication store using SHA-256. |
| `strings` | `dict` | Static and runtime-decoded string extractions. |
| `meta` | `dict` | Top-level metadata (arch, errors, input info). |

**Sources**: [speakeasy/profiler.py:133-151](), [speakeasy/profiler.py:151-151]()

### The Run Class

Each `Run` object represents one execution primitive. Runs are created for module entry points, thread starts, and exported function calls. They store the instruction count, API call history, and memory access patterns specific to that execution context.

**Sources**: [speakeasy/profiler.py:91-125]()

## Event Collection System

The profiler exposes specialized recording methods for each event category. These are typically called by API handlers or memory hooks.

*   **API Events**: Logged via `record_api_event`, capturing arguments and return values.
*   **Resource Access**: `record_file_access_event` and `record_registry_access_event` track I/O.
*   **Memory/Process**: Events for allocation (`MEM_ALLOC`), protection changes (`MEM_PROTECT`), and thread injection (`THREAD_INJECT`).
*   **Artifacts**: Binary data is passed to the `ArtifactStore` via `put_binary_data`.

For details on event types and merging logic, see **[Event Collection System](#6.1)**.

**Sources**: [speakeasy/profiler.py:227-251](), [speakeasy/profiler.py:190-196](), [speakeasy/profiler_events.py:6-39]()

## Report Generation

Report generation transforms the internal state of the `Profiler` and its `Run` objects into a hierarchical Pydantic model.

*   **Entry Points**: Each `Run` becomes an `EntryPoint` in the report, containing its own event list and coverage data.
*   **Memory Layout**: A snapshot of the virtual address space, including loaded modules and memory regions.
*   **Metadata**: Includes SHA-256 of the input, emulation runtime, and any top-level errors.
*   **JSON Schema**: The report uses custom serializers (e.g., `hex_serializer`) to ensure integers are represented as hex strings in the final JSON.

For details on the report schema and serialization, see **[Report Generation](#6.2)**.

**Sources**: [speakeasy/profiler.py:632-803](), [speakeasy/report.py:9-60](), [speakeasy/report.py:458-572]()

## Error Tracking

Speakeasy provides enriched error context when emulation fails. The `ErrorInfo` model captures the faulting instruction, register state, stack trace, and a human-readable `context_summary`.

```mermaid
graph LR
    subgraph "ErrorInfo Structure"
        TYPE["type: str"]
        PC["pc: HexInt"]
        INSTR["instr: str"]
        REGS["regs: dict"]
        STACK["stack: list"]
        SUMM["context_summary: str"]
    end
    
    TYPE ---|"invalid_read"| PC
    PC --- INSTR
    INSTR --- REGS
    REGS --- STACK
    STACK --- SUMM
```

**Sources**: [speakeasy/report.py:133-219](), [tests/test_error_context.py:47-86]()

---

# Page: Event Collection System

# Event Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/profiler_events.py](speakeasy/profiler_events.py)
- [speakeasy/report.py](speakeasy/report.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [speakeasy/winenv/api/usermode/advapi32.py](speakeasy/winenv/api/usermode/advapi32.py)
- [speakeasy/winenv/api/usermode/shell32.py](speakeasy/winenv/api/usermode/shell32.py)
- [tests/test_error_context.py](tests/test_error_context.py)
- [tests/test_profiler_artifacts.py](tests/test_profiler_artifacts.py)

</details>



## Purpose and Scope

The Event Collection System is responsible for capturing, organizing, and reporting all behavioral telemetry generated during emulation. This system records API calls, file operations, registry accesses, network activity, memory operations, and exception handling into structured event streams. The `Profiler` class serves as the central event aggregator, coordinating data collection from hooks, API handlers, and emulation engines.

For information about how events are generated from API emulation, see [API Emulation Layer](#3). For details on the final report data structures and serialization, see [Report Generation](#6.2).

---

## System Architecture

The event collection system operates as a recording layer that sits between the emulation engine and the final report output. All behavioral telemetry flows through the `Profiler` instance, which aggregates events into `Run` objects representing distinct execution contexts.

### Component Overview

```mermaid
graph TB
    subgraph "Emulation Layer"
        BEMU["BinaryEmulator"]
        WEMU["WindowsEmulator"]
        APIHAND["ApiHandler instances"]
    end
    
    subgraph "Event Collection Core"
        PROF["Profiler"]
        RUNS["Run objects"]
        ASTORE["ArtifactStore"]
    end
    
    subgraph "Event Recording Methods"
        API_REC["record_api_event"]
        FILE_REC["record_file_access_event"]
        REG_REC["record_registry_access_event"]
        NET_REC["record_network_event"]
        PROC_REC["record_process_event"]
        EXC_REC["record_exception_event"]
        MOD_REC["record_module_load_event"]
    end
    
    subgraph "Output"
        REPORT["Report object"]
        JSON["JSON serialization"]
    end
    
    BEMU -->|"get_profiler()"| PROF
    WEMU -->|"get_current_run()"| RUNS
    APIHAND -->|"record_*_event()"| API_REC
    APIHAND --> FILE_REC
    APIHAND --> REG_REC
    APIHAND --> NET_REC
    APIHAND --> PROC_REC
    
    API_REC --> PROF
    FILE_REC --> PROF
    REG_REC --> PROF
    NET_REC --> PROF
    PROC_REC --> PROF
    EXC_REC --> PROF
    MOD_REC --> PROF
    
    PROF -->|"manages"| RUNS
    PROF -->|"uses"| ASTORE
    
    PROF -->|"get_report()"| REPORT
    REPORT --> JSON
```

**Sources:** [speakeasy/profiler.py:133-152](), [speakeasy/winenv/api/api.py:48-54]()

---

## Core Components

### Profiler Class

The `Profiler` class ([speakeasy/profiler.py:133-804]()) is the central event collection manager. It maintains the global event recording state and provides methods to record all event types.

**Key Responsibilities:**
- Manages the list of `Run` objects representing execution contexts ([speakeasy/profiler.py:184-189]())
- Coordinates binary data storage via `ArtifactStore` ([speakeasy/profiler.py:151](), [speakeasy/profiler.py:190-206]())
- Provides event recording methods for each event category (API, File, Reg, Net, Proc)
- Aggregates runtime statistics and timing ([speakeasy/profiler.py:160-182]())
- Generates final `Report` objects for serialization ([speakeasy/profiler.py:632-804]())

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `runs` | `list[Run]` | All execution contexts captured during emulation |
| `artifact_store` | `ArtifactStore` | Binary data deduplication storage |
| `meta` | `dict` | Top-level metadata (filepath, sha256, errors) |
| `strings` | `dict` | Static string extraction results |
| `decoded_strings` | `dict` | Runtime-decoded strings from memory |
| `start_time` | `float` | Emulation start timestamp |
| `runtime` | `float` | Total emulation duration |

**Sources:** [speakeasy/profiler.py:139-152]()

### Run Class

Each `Run` object ([speakeasy/profiler.py:91-131]()) represents a single execution primitive: a module entry point, exported function, thread, or callback. All events for that execution context are aggregated into the run's event list.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `events` | `list[AnyEvent]` | Chronological event stream for this run |
| `coverage` | `set[int]` | Executed instruction addresses |
| `sym_access` | `dict[int, MemAccess]` | Symbol-resolved memory access counters |
| `dyn_code` | `dict` | Dynamic code regions executed |
| `dropped_files` | `list[dict]` | Files written during this run |
| `num_apis` | `int` | Total API call count |
| `unique_apis` | `list[str]` | Ordered list of unique API names |
| `api_hash` | `hashlib.sha256` | Hash of API call sequence |
| `start_addr` | `int` | Entry point address |
| `ret_val` | `int` | Return value when completed |
| `error` | `ErrorInfo` | Error information if terminated abnormally |

**Sources:** [speakeasy/profiler.py:98-125]()

### ArtifactStore

The `ArtifactStore` ([speakeasy/artifacts.py]()) provides binary data deduplication. Instead of embedding raw bytes repeatedly in events, data is stored once and referenced by SHA-256 digest.

**Data Flow:**

```mermaid
graph LR
    DATA["Raw bytes<br/>(file, network, memory)"]
    PUT["Profiler.put_binary_data()"]
    STORE["ArtifactStore"]
    REF["SHA-256 reference"]
    EVENT["Event object<br/>(data_ref field)"]
    REPORT["Report.data dict"]
    
    DATA --> PUT
    PUT --> STORE
    STORE --> REF
    REF --> EVENT
    STORE --> REPORT
```

**Usage Pattern:**
- Event recording methods call `profiler.put_binary_data(bytes)` ([speakeasy/profiler.py:190-195]()) which returns a SHA-256 string reference.
- For incremental data (like sequential writes), `profiler.merge_binary_data()` ([speakeasy/profiler.py:197-206]()) appends bytes to an existing artifact.
- Events store the reference in their `data_ref` field.
- Final report includes `Report.data` dict mapping SHA-256 → compressed payload.

**Sources:** [speakeasy/profiler.py:190-206](), [speakeasy/profiler.py:151]()

---

## Event Types and Recording

The profiler supports multiple event categories, each with specialized recording methods and strongly-typed event models defined in `speakeasy/profiler_events.py`.

### Event Type Taxonomy

```mermaid
graph TB
    subgraph "Event Categories"
        API["ApiEvent<br/>API calls"]
        FILE["File Events<br/>FileCreateEvent<br/>FileOpenEvent<br/>FileReadEvent<br/>FileWriteEvent"]
        REG["Registry Events<br/>RegOpenKeyEvent<br/>RegCreateKeyEvent<br/>RegReadValueEvent<br/>RegWriteValueEvent<br/>RegListSubkeysEvent"]
        NET["Network Events<br/>NetDnsEvent<br/>NetHttpEvent<br/>NetTrafficEvent"]
        PROC["Process/Memory Events<br/>ProcessCreateEvent<br/>ThreadCreateEvent<br/>ThreadInjectEvent<br/>MemAllocEvent<br/>MemProtectEvent<br/>MemFreeEvent<br/>MemReadEvent<br/>MemWriteEvent"]
        MOD["ModuleLoadEvent"]
        EXC["ExceptionEvent"]
    end
    
    API --> EVENTS["Run.events list"]
    FILE --> EVENTS
    REG --> EVENTS
    NET --> EVENTS
    PROC --> EVENTS
    MOD --> EVENTS
    EXC --> EVENTS
```

**Sources:** [speakeasy/profiler_events.py:6-40]()

### API Event Recording

API events capture emulated Windows API calls with arguments, return values, and execution context.

**Recording Method:** `record_api_event(run, pos, name, ret, argv)` ([speakeasy/profiler.py:227-262]())

**Event Model:** `ApiEvent` ([speakeasy/profiler_events.py:95-124]())
- `pos`: `TracePosition` (tick, tid, pid, pc)
- `api_name`: Full API name (e.g., "kernel32.CreateFileW")
- `args`: Argument list (integers converted to hex strings)
- `ret_val`: Return value (hex string)

**Deduplication Logic:**
The method checks the last 3 events to avoid recording duplicate consecutive calls with identical parameters ([speakeasy/profiler.py:253-261]()).

**API Hash Calculation:**
Each run maintains an `api_hash` updated with unique API names in order ([speakeasy/profiler.py:234-236]()).

**Sources:** [speakeasy/profiler.py:227-262](), [speakeasy/profiler_events.py:95-124]()

### File Event Recording

File events capture filesystem operations including creation, opening, reading, and writing.

**Recording Method:** `record_file_access_event(run, pos, path, event_type, ...)` ([speakeasy/profiler.py:263-341]())

**Event Types:**
- `FILE_CREATE` → `FileCreateEvent`
- `FILE_OPEN` → `FileOpenEvent`
- `FILE_READ` → `FileReadEvent`
- `FILE_WRITE` → `FileWriteEvent`

**Read/Write Aggregation:**
For sequential read/write operations to the same file, events are merged to reduce noise ([speakeasy/profiler.py:284-297]()).

**Data Handling:**
File data is stored via `put_binary_data()` or `merge_binary_data()` with a 1024-byte limit to prevent oversized events ([speakeasy/profiler.py:293-294]()).

**Sources:** [speakeasy/profiler.py:263-341](), [speakeasy/profiler_events.py:17-20]()

### Registry Event Recording

Registry events track key and value operations.

**Recording Method:** `record_registry_access_event(run, pos, path, event_type, ...)` ([speakeasy/profiler.py:342-419]())

**Event Types:**
- `REG_OPEN` → `RegOpenKeyEvent`
- `REG_CREATE` → `RegCreateKeyEvent`
- `REG_READ` → `RegReadValueEvent`
- `REG_WRITE` → `RegWriteValueEvent`
- `REG_LIST` → `RegListSubkeysEvent`

**Event Fields:**
- `path`: Registry key path
- `value_name`: Value name (for read/write events)
- `data_ref`: Reference to value data in artifact store
- `open_flags`, `access_flags`: Disposition and access flags

**Sources:** [speakeasy/profiler.py:342-419](), [speakeasy/profiler_events.py:23-27]()

### Network Event Recording

Network events capture DNS lookups, HTTP traffic, and generic network connections.

**DNS Events:** `record_dns_event(run, pos, domain, ip)` ([speakeasy/profiler.py:526-539]())
- Deduplicates identical domain/IP pairs
- Event model: `NetDnsEvent(query=domain, response=ip)`

**HTTP Events:** `record_http_event(run, pos, server, port, proto, headers, body, secure)` ([speakeasy/profiler.py:541-569]())
- Captures HTTP/HTTPS traffic with headers and body
- Body data limited to `0x3000` bytes in artifact store ([speakeasy/profiler.py:560]())
- Deduplicates by (server, port, proto, headers) ([speakeasy/profiler.py:563-565]())

**Generic Network Events:** `record_network_event(run, pos, server, port, typ, proto, data, method)` ([speakeasy/profiler.py:580-598]())
- Captures arbitrary network traffic
- Data limited to `0x3000` bytes ([speakeasy/profiler.py:589]())

**Sources:** [speakeasy/profiler.py:526-598](), [speakeasy/profiler_events.py:30-32]()

### Process and Memory Event Recording

Process events track child process creation and inter-process memory operations.

**Recording Method:** `record_process_event(run, pos, proc, event_type, kwargs)` ([speakeasy/profiler.py:420-525]())

**Event Types:**

| Event Type | Event Model | Captured Data |
|------------|-------------|---------------|
| `PROC_CREATE` | `ProcessCreateEvent` | path, cmdline |
| `MEM_ALLOC` | `MemAllocEvent` | base, size, protect |
| `MEM_PROTECT` | `MemProtectEvent` | base, size, protect |
| `MEM_FREE` | `MemFreeEvent` | base, size |
| `MEM_WRITE` | `MemWriteEvent` | base, size, data_ref |
| `MEM_READ` | `MemReadEvent` | base, size, data_ref |
| `THREAD_CREATE` | `ThreadCreateEvent` | start_addr, param |
| `THREAD_INJECT` | `ThreadInjectEvent` | start_addr, param |

**Memory Event Merging:**
Sequential memory reads/writes are automatically merged to reduce event volume ([speakeasy/profiler.py:464-483]()).

**Sources:** [speakeasy/profiler.py:420-525](), [speakeasy/profiler_events.py:6-14]()

---

## Event Recording Flow

### API Call Recording Flow

```mermaid
sequenceDiagram
    participant CODE as "Emulated Code"
    participant WEMU as "WindowsEmulator"
    participant APIHAND as "ApiHandler"
    participant PROF as "Profiler"
    participant RUN as "Current Run"
    
    CODE->>WEMU: Trigger Hook (e.g. IAT Sentinel)
    WEMU->>APIHAND: Dispatch to handler (e.g. RegOpenKey)
    Note over APIHAND: Build TracePosition<br/>Get current Run
    APIHAND->>PROF: record_registry_access_event(run, pos, path, REG_OPEN)
    PROF->>PROF: Create RegOpenKeyEvent
    PROF->>RUN: events.append(event)
    APIHAND->>PROF: record_api_event(run, pos, "advapi32.RegOpenKey", ret, argv)
    PROF->>RUN: events.append(ApiEvent)
```

**Sources:** [speakeasy/winenv/api/usermode/advapi32.py:50-95](), [speakeasy/winenv/api/api.py:212-232](), [speakeasy/profiler.py:227-262]()

### Error Context Collection

When emulation fails, the system captures an `ErrorInfo` ([speakeasy/report.py:133-216]()) object containing the faulting state.

**Captured Context:**
- **Faulting Instruction:** The assembly at the time of crash ([speakeasy/report.py:158-165]()).
- **Register Snapshot:** Full CPU state ([speakeasy/report.py:174-177]()).
- **Stack Trace:** Call stack entries ([speakeasy/report.py:178-181]()).
- **Memory Region:** Information about the faulting address and nearby regions ([speakeasy/report.py:186-193]()).

**Sources:** [speakeasy/report.py:133-216](), [tests/test_error_context.py:47-75]()

---

## Integration with Emulation System

### TracePosition Context

All events include a `TracePosition` ([speakeasy/profiler_events.py:41-76]()) containing execution context:

```python
class TracePosition(BaseModel):
    tick: int      # Instruction count within run
    tid: int       # Thread identifier
    pid: int       # Process identifier
    pc: int | None # Program counter (optional)
```

**Construction in ApiHandler:**
The `ApiHandler` class provides `_get_current_trace_position()` ([speakeasy/winenv/api/api.py:214-220]()) to automatically populate these fields from the current emulator state.

**Sources:** [speakeasy/profiler_events.py:41-76](), [speakeasy/winenv/api/api.py:214-220]()

### Memory Access Tracking

The `Run` class maintains memory access statistics in several tracking structures ([speakeasy/profiler.py:102-115]()):

- **Symbol Access Tracking:** `run.sym_access` tracks reads, writes, and executes for resolved symbols.
- **Access Caches:** `run.exec_cache`, `run.read_cache`, and `run.write_cache` keep track of the most recent memory regions accessed to avoid redundant symbol lookups.
- **Dynamic Code:** `run.dyn_code` tracks memory maps and base addresses where code execution was detected in non-module memory ([speakeasy/profiler.py:106]()).

**Sources:** [speakeasy/profiler.py:77-115]()

---

## Data Aggregation and Reporting

### Report Generation Flow

The `Profiler.get_report()` method ([speakeasy/profiler.py:632-804]()) transforms the collected telemetry into a structured `Report` object.

1. **Metadata:** Populates top-level metadata like SHA256, file size, and emulator errors ([speakeasy/profiler.py:764-785]()).
2. **Entry Points:** For each `Run`, it creates an `EntryPoint` ([speakeasy/report.py:458-573]()) containing its event stream, coverage, and artifacts.
3. **Dropped Files:** `record_dropped_files_event` ([speakeasy/profiler.py:214-226]()) collects files written to the virtual filesystem and stores them in the `ArtifactStore`.
4. **Binary Data:** The `ArtifactStore` is serialized into the `data` section of the report ([speakeasy/profiler.py:787-801]()).

**Sources:** [speakeasy/profiler.py:632-804](), [speakeasy/report.py:458-573, 642-671]()

### JSON Serialization

The final report is serialized using Pydantic's `model_dump_json()` ([speakeasy/profiler.py:629-631]()). 

- **HexInt:** Integers are automatically serialized as `0x`-prefixed strings ([speakeasy/report.py:9-21, 54]()).
- **Base64Bytes:** Binary artifacts are encoded as Base64 strings ([speakeasy/report.py:24-36, 60]()).

**Sources:** [speakeasy/profiler.py:625-631](), [speakeasy/report.py:9-61]()

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/reporting.md](doc/reporting.md)
- [doc/speakeasy2-walkthrough.md](doc/speakeasy2-walkthrough.md)
- [speakeasy/profiler_events.py](speakeasy/profiler_events.py)
- [speakeasy/report.py](speakeasy/report.py)
- [tests/test_error_context.py](tests/test_error_context.py)
- [tests/test_profiler_artifacts.py](tests/test_profiler_artifacts.py)

</details>



This document describes how Speakeasy transforms captured execution telemetry into structured output reports. Report generation occurs at the end of emulation and converts in-memory profiling data into serializable models suitable for storage and downstream analysis.

For information about the event capture and runtime telemetry collection that feeds into report generation, see [6.1 Event Collection System](). For configuration of profiling behavior, see [7.1 Configuration System]().

---

## Overview

Report generation is the final stage of the Speakeasy emulation pipeline. The `Profiler` class accumulates execution data throughout emulation runs, then transforms this data into a structured `Report` object containing behavioral events, memory snapshots, dropped files, and metadata. The report uses Pydantic models for type-safe serialization to JSON.

**Sources:** [speakeasy/report.py:615-717](), [speakeasy/profiler.py:632-803]()

---

## Report Generation Pipeline

The following diagram shows the data flow from runtime execution through report generation to final output:

**Execution to Report Data Flow**
```mermaid
graph TB
    subgraph "Runtime Execution"
        EMU["Emulator<br/>Win32Emulator/WinKernelEmulator"]
        HOOKS["Hook System<br/>API/Memory/Code"]
    end
    
    subgraph "Data Accumulation"
        PROF["Profiler"]
        RUNS["Run Objects<br/>List[Run]"]
        ASTORE["ArtifactStore<br/>Binary Data Deduplication"]
    end
    
    subgraph "Report Construction"
        BUILD["Profiler.get_report()"]
        XFORM["Transform Runs<br/>to EntryPoints"]
    end
    
    subgraph "Data Models"
        REP["Report<br/>(Pydantic Model)"]
        EP["EntryPoint"]
        EVENTS["AnyEvent[]"]
        MEMLAYOUT["MemoryLayout"]
        DROPPED["DroppedFile[]"]
        ARTIFACTS["DataArtifact"]
    end
    
    subgraph "Serialization"
        JSON["JSON Output<br/>Report.model_dump_json()"]
        MANIFEST["File Manifests<br/>FileManifestEntry"]
        MEMDUMP["Memory Dump Archive<br/>ProcessMemoryManifest"]
    end
    
    EMU --> HOOKS
    HOOKS --> PROF
    PROF --> RUNS
    PROF --> ASTORE
    
    RUNS --> BUILD
    ASTORE --> BUILD
    
    BUILD --> XFORM
    XFORM --> REP
    
    REP --> EP
    REP --> ARTIFACTS
    EP --> EVENTS
    EP --> MEMLAYOUT
    EP --> DROPPED
    
    REP --> JSON
    DROPPED --> MANIFEST
    MEMLAYOUT --> MEMDUMP
```

**Sources:** [speakeasy/profiler.py:133-188](), [speakeasy/profiler.py:632-803](), [speakeasy/report.py:615-717]()

---

## Report Data Model Hierarchy

The `Report` class serves as the top-level container for all emulation output. The structure follows a hierarchical organization defined by Pydantic models in `speakeasy/report.py`.

**Report Schema Hierarchy**
```mermaid
graph TB
    REPORT["Report<br/>Top-level container"]
    
    META["Metadata Fields<br/>report_version, timestamp<br/>arch, filepath, sha256<br/>size, filetype, image_base"]
    
    RUNTIME["Runtime Info<br/>emulation_total_runtime"]
    
    ERRORS["errors<br/>List[ErrorInfo]"]
    
    STRINGS["strings<br/>StringsReport"]
    STRINGS_STATIC["static<br/>StringCollection"]
    STRINGS_MEM["in_memory<br/>StringCollection"]
    
    DATA["data<br/>Dict[str, DataArtifact]"]
    
    EPS["entry_points<br/>List[EntryPoint]"]
    
    EP["EntryPoint<br/>Per-run telemetry"]
    
    EP_META["Basic Fields<br/>ep_type, start_addr<br/>pid, tid, instr_count<br/>apihash, ret_val"]
    
    EP_ERROR["error<br/>ErrorInfo"]
    
    EP_EVENTS["events<br/>List[AnyEvent]"]
    
    EP_SYMACCESS["sym_accesses<br/>List[SymAccessReport]"]
    
    EP_DYNCODES["dynamic_code_segments<br/>List[DynamicCodeSegment]"]
    
    EP_COV["coverage<br/>List[int]"]
    
    EP_DROPPED["dropped_files<br/>List[DroppedFile]"]
    
    EP_MEM["memory<br/>MemoryLayout"]
    
    MEM_LAYOUT["layout<br/>List[MemoryRegion]"]
    MEM_MODULES["modules<br/>List[LoadedModule]"]
    
    REPORT --> META
    REPORT --> RUNTIME
    REPORT --> ERRORS
    REPORT --> STRINGS
    REPORT --> DATA
    REPORT --> EPS
    
    STRINGS --> STRINGS_STATIC
    STRINGS --> STRINGS_MEM
    
    EPS --> EP
    
    EP --> EP_META
    EP --> EP_ERROR
    EP --> EP_EVENTS
    EP --> EP_SYMACCESS
    EP --> EP_DYNCODES
    EP --> EP_COV
    EP --> EP_DROPPED
    EP --> EP_MEM
    
    EP_MEM --> MEM_LAYOUT
    EP_MEM --> MEM_MODULES
```

**Sources:** [speakeasy/report.py:615-717](), [speakeasy/report.py:498-613]()

---

## Key Data Model Components

### Report Model

The `Report` class is the top-level Pydantic model that encapsulates all emulation output.

| Field | Type | Description |
|-------|------|-------------|
| `report_version` | `str` | Schema version (e.g., "3.0.0") [speakeasy/report.py:626]() |
| `emulation_total_runtime` | `float` | Wall-clock time in seconds for the entire emulation [speakeasy/report.py:629]() |
| `timestamp` | `int` | Epoch timestamp at emulation start [speakeasy/report.py:632]() |
| `arch` | `str \| None` | Architecture label (e.g., "x86", "x64") [speakeasy/report.py:635]() |
| `filepath` | `str \| None` | Original input file path [speakeasy/report.py:638]() |
| `sha256` | `str \| None` | SHA-256 hash of input file [speakeasy/report.py:641]() |
| `size` | `int \| None` | Input file size in bytes [speakeasy/report.py:644]() |
| `filetype` | `str \| None` | File type classification (e.g., "exe", "dll") [speakeasy/report.py:647]() |
| `image_base` | `HexInt \| None` | Base address where primary module was loaded [speakeasy/report.py:650]() |
| `errors` | `list[ErrorInfo] \| None` | Top-level emulation errors [speakeasy/report.py:653]() |
| `strings` | `StringsReport \| None` | Static and in-memory string extraction [speakeasy/report.py:656]() |
| `data` | `dict[str, DataArtifact] \| None` | Deduplicated binary payload store [speakeasy/report.py:663]() |
| `entry_points` | `list[EntryPoint]` | Ordered list of all execution runs [speakeasy/report.py:674]() |

**Sources:** [speakeasy/report.py:615-717]()

### EntryPoint Model

Each `EntryPoint` represents one execution primitive (module entry, callback, export, etc.).

| Field | Type | Description |
|-------|------|-------------|
| `ep_type` | `str` | Execution primitive label (e.g., "module_entry") [speakeasy/report.py:507]() |
| `start_addr` | `HexInt` | Starting address of execution [speakeasy/report.py:514]() |
| `ep_args` | `list[str]` | Entry point arguments (formatted as strings) [speakeasy/report.py:517]() |
| `pid` | `int \| None` | Process identifier [speakeasy/report.py:522]() |
| `tid` | `int \| None` | Thread identifier [speakeasy/report.py:525]() |
| `instr_count` | `int \| None` | Total instructions executed [speakeasy/report.py:528]() |
| `apihash` | `str` | SHA-256 hash of unique API names [speakeasy/report.py:531]() |
| `ret_val` | `HexInt \| None` | Return value of the run [speakeasy/report.py:534]() |
| `error` | `ErrorInfo \| None` | Error details if execution failed [speakeasy/report.py:537]() |
| `events` | `list[AnyEvent] \| None` | Chronological event stream [speakeasy/report.py:540]() |
| `sym_accesses` | `list[SymAccessReport] \| None` | Symbol-level access counters [speakeasy/report.py:543]() |
| `dropped_files` | `list[DroppedFile] \| None` | Files written during execution [speakeasy/report.py:564]() |
| `memory` | `MemoryLayout \| None` | Memory and module snapshot [speakeasy/report.py:567]() |

**Sources:** [speakeasy/report.py:498-613]()

---

## Binary Data Deduplication

Speakeasy uses the `ArtifactStore` to deduplicate binary payloads (dropped files, memory writes, memory snapshots) across the report. Payloads are stored once in the top-level `Report.data` dictionary and referenced by SHA-256 hash using the `data_ref` field.

**Artifact Deduplication Logic**
```mermaid
graph LR
    subgraph "Event Recording"
        API1["API Event<br/>writes 0x1000 bytes"]
        API2["API Event<br/>writes same 0x1000 bytes"]
        FILE["File Write<br/>writes 0x2000 bytes"]
    end
    
    subgraph "Profiler.put_binary_data()"
        HASH1["Compute SHA-256"]
        STORE1["ArtifactStore.put_bytes()"]
        REF1["Return SHA-256 reference"]
    end
    
    subgraph "ArtifactStore"
        DEDUP["Deduplication<br/>Same hash = single storage"]
        COMPRESS["Compression<br/>zlib + base64 encoding"]
        STORAGE["artifacts dict<br/>sha256 -> DataArtifact"]
    end
    
    subgraph "Report.data"
        ARTIFACT["DataArtifact<br/>compression: zlib<br/>encoding: base64<br/>size: original size<br/>data: encoded bytes"]
    end
    
    API1 --> HASH1
    API2 --> HASH1
    FILE --> HASH1
    
    HASH1 --> STORE1
    STORE1 --> DEDUP
    DEDUP --> COMPRESS
    COMPRESS --> STORAGE
    STORAGE --> REF1
    
    REF1 -.data_ref.-> ARTIFACT
```

**Sources:** [speakeasy/profiler.py:190-206](), [speakeasy/report.py:663-672](), [tests/test_profiler_artifacts.py:21-33]()

---

## Report Construction Process

The `Profiler.get_report()` method orchestrates the transformation from runtime `Run` objects to the structured `Report` model.

**Profiler Report Construction**
```mermaid
flowchart TD
    START["Profiler.get_report()"]
    
    ITER["Iterate self.runs"]
    
    RUN["Current Run object"]
    
    ARGS["Transform arguments<br/>int -> hex(int)"]
    
    ERROR["Build ErrorInfo<br/>if run.error exists"]
    
    EVENTS["Copy events list<br/>run.events"]
    
    SYMACCESS["Build sym_accesses<br/>from run.sym_access"]
    
    DYNCODES["Build dynamic_code_segments<br/>from run.dyn_code"]
    
    DROPPED["Build dropped_files<br/>from run.dropped_files"]
    
    MEMLAYOUT["Build MemoryLayout<br/>from memory_regions + loaded_modules"]
    
    EP["Construct EntryPoint<br/>with all fields"]
    
    APPEND["Append to entry_points list"]
    
    STRINGS["Build StringsReport<br/>from self.strings + self.decoded_strings"]
    
    TOPERRORS["Build top-level errors<br/>from self.meta['errors']"]
    
    ARTIFACTS["Call artifact_store.to_report_data()"]
    
    REPORT["Construct Report<br/>with all components"]
    
    RETURN["Return Report object"]
    
    START --> ITER
    ITER --> RUN
    
    RUN --> ARGS
    ARGS --> ERROR
    ERROR --> EVENTS
    EVENTS --> SYMACCESS
    SYMACCESS --> DYNCODES
    DYNCODES --> DROPPED
    DROPPED --> MEMLAYOUT
    MEMLAYOUT --> EP
    EP --> APPEND
    
    APPEND --> ITER
    
    ITER -->|done| STRINGS
    STRINGS --> TOPERRORS
    TOPERRORS --> ARTIFACTS
    ARTIFACTS --> REPORT
    REPORT --> RETURN
```

**Sources:** [speakeasy/profiler.py:632-803]()

### Transformation Details

1.  **Argument Formatting**: Arguments are converted to hex strings [speakeasy/profiler.py:639-644]().
2.  **Error Context**: If a run fails, `ErrorInfo` is populated with the faulting PC, instruction, and register state [speakeasy/profiler.py:646-654]().
3.  **API Hashing**: A SHA-256 hash (`apihash`) is generated over the unique set of APIs called during the run [speakeasy/profiler.py:741-744]().
4.  **Memory Snapshots**: If `snapshot_memory_regions` is enabled in config, raw memory bytes are captured and stored in the `data` store [doc/speakeasy2-walkthrough.md:56-61]().
5.  **Dropped Files**: Files written to the emulated filesystem are identified and their content is deduplicated [speakeasy/profiler.py:681-686]().

---

## JSON Serialization

Speakeasy uses Pydantic's serialization system with custom validators to ensure consistent JSON output.

### Hex and Bytes Serialization
Integers are serialized as hex strings, and raw bytes are base64 encoded.

| Serializer | Function | Implementation |
|------------|----------|----------------|
| `HexInt` | `hex_serializer` | Converts `int` to `0x` prefixed string [speakeasy/report.py:9-22]() |
| `Base64Bytes` | `bytes_serializer` | Converts `bytes` to base64 ASCII [speakeasy/report.py:24-37]() |
| `HexIntOptional` | `hex_serializer` | Handles optional integers [speakeasy/report.py:55-59]() |

**Sources:** [speakeasy/report.py:9-61]()

---

## Error Handling and Context

The `ErrorInfo` model provides deep technical context for emulation failures, including instruction disassembly and memory region analysis.

| Field | Description |
|-------|-------------|
| `type` | Failure category (e.g., `invalid_read`, `unsupported_api`) [speakeasy/report.py:144]() |
| `pc` | Program counter at fault time [speakeasy/report.py:151]() |
| `instr` | Faulting instruction text [speakeasy/report.py:158]() |
| `regs` | Register state snapshot [speakeasy/report.py:174]() |
| `address_region` | Memory region containing the faulting address [speakeasy/report.py:186]() |
| `context_summary` | Human-readable triage summary [speakeasy/report.py:196]() |

**Sources:** [speakeasy/report.py:133-214](), [tests/test_error_context.py:47-58]()

---

## Summary of Report Sections

| Section | Model | Description |
|---------|-------|-------------|
| `strings` | `StringsReport` | Static strings from binary and runtime-decoded strings [speakeasy/report.py:93-120]() |
| `data` | `DataArtifact` | Compressed, base64-encoded binary blobs [speakeasy/report.py:418-435]() |
| `events` | `AnyEvent` | Discriminated union of behavioral events (API, File, Registry, etc.) [speakeasy/profiler_events.py:78-93]() |
| `memory` | `MemoryLayout` | Map of memory regions, protections, and access counters [speakeasy/report.py:349-369]() |
| `coverage` | `list[int]` | List of executed instruction addresses (if enabled) [speakeasy/report.py:561]() |

**Sources:** [speakeasy/report.py:575-677](), [speakeasy/profiler_events.py:1-40]()

---

# Page: Configuration and Development

# Configuration and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cli-reference.md](doc/cli-reference.md)
- [doc/configuration.md](doc/configuration.md)
- [justfile](justfile)
- [pyproject.toml](pyproject.toml)
- [speakeasy/config.py](speakeasy/config.py)
- [speakeasy/windows/hammer.py](speakeasy/windows/hammer.py)
- [speakeasy/winenv/api/usermode/bcryptprimitives.py](speakeasy/winenv/api/usermode/bcryptprimitives.py)
- [speakeasy/winenv/api/usermode/sfc_os.py](speakeasy/winenv/api/usermode/sfc_os.py)
- [tests/test.json](tests/test.json)

</details>



This page documents the configuration system, development workflow, and testing infrastructure for Speakeasy. The framework is designed for extensibility, allowing researchers to tune the emulation environment via a comprehensive JSON-based configuration system or extend the engine's capabilities through Python-based API handlers and hooks.

## Configuration System Overview

Speakeasy uses a structured configuration system powered by **Pydantic** for validation and type safety. The configuration defines the entire emulated "world," including the OS version, file system layout, registry keys, network responses, and analysis flags.

For deep technical details on specific fields, see **[Configuration System](#7.1)**.

### Configuration Precedence and Flow

The active runtime configuration is built following a strict precedence order to allow flexible overrides during analysis.

```mermaid
flowchart TD
    Default["1. Built-in Defaults<br/>(speakeasy/config.py)"]
    Overlay["2. JSON Overlay<br/>(--config file.json)"]
    CLI["3. CLI Overrides<br/>(--timeout, --env, etc.)"]
    Validate["Pydantic Validation<br/>(SpeakeasyConfig.model_validate)"]
    Final["Runtime Config Object"]

    Default --> Merge1["Merge Mappings<br/>Replace Lists"]
    Overlay --> Merge1
    Merge1 --> Merge2["Apply CLI Flags"]
    CLI --> Merge2
    Merge2 --> Validate
    Validate --> Final
```

**Sources:** [speakeasy/config.py:8-161](), [doc/cli-reference.md:93-104]()

### Key Configuration Components

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Analysis Flags** | `analysis` | Toggle `memory_tracing`, `coverage`, and `strings` extraction [speakeasy/config.py:16](). |
| **OS Version** | `os_ver` | Define `major`, `minor`, and `build` (e.g., 6.1.7601 for Win7) [speakeasy/config.py:19](). |
| **Filesystem** | `filesystem` | Map emulated paths to host files or synthetic `byte_fill` data [speakeasy/config.py:62-83](). |
| **Registry** | `registry` | Pre-populate keys and values (e.g., `REG_SZ`, `REG_DWORD`) [speakeasy/config.py:84-106](). |
| **Network** | `network` | Define DNS mappings, HTTP responses, and virtual adapters [speakeasy/config.py:107-141](). |
| **Anti-Hammer** | `api_hammering` | Mitigate infinite loops by patching high-frequency API calls [speakeasy/config.py:35](). |

**Sources:** [speakeasy/config.py:8-161](), [doc/configuration.md:1-224]()

---

## Development and Extension

Speakeasy is built with a modular architecture that encourages adding support for new Windows APIs and kernel features.

### CLI Usage and Extension points

The primary entry point for users is the `speakeasy` command, defined in `speakeasy.cli:main` [pyproject.toml:45](). Developers can extend the framework by:
- **Adding API Handlers**: Implementing new classes inheriting from `ApiHandler` (e.g., in `speakeasy/winenv/api/usermode/`) [speakeasy/winenv/api/usermode/bcryptprimitives.py:6-16]().
- **Custom Hooks**: Using the `@apihook` decorator to intercept calls [speakeasy/winenv/api/usermode/bcryptprimitives.py:21]().
- **GDB Integration**: Using the `--gdb` flag to debug emulation in real-time via `udbserver` [doc/cli-reference.md:37]().

For details on flags and library usage, see **[CLI Usage and Extension](#7.2)**.

### API Hammering Mitigation

A unique development feature is the `ApiHammer` class, which detects anti-emulation loops. It monitors API call frequency and can dynamically patch the emulated memory to bypass "hammering" checks.

```mermaid
sequenceDiagram
    participant E as Emulator
    participant H as ApiHammer
    participant M as Memory
    E->>H: handle_import_func(api_name)
    H->>H: Increment api_stats[key]
    alt count > threshold
        H->>E: get_ret_address()
        H->>E: get_disasm(eip)
        H->>M: mem_write(patch_bytes)
        Note over H,M: Patches 'call' with 'xor eax, eax; ret'
    end
```

**Sources:** [speakeasy/windows/hammer.py:29-73](), [speakeasy/windows/hammer.py:77-110]()

---

## Testing Infrastructure

Speakeasy maintains high reliability through an extensive test suite managed by `pytest`.

### Test Categories
- **Unit Tests**: Validate individual components like the `MemoryManager` or `Config` parser.
- **Integration Tests**: Emulate actual Windows binaries and verify the resulting JSON report.
- **PMA Samples**: Tests specifically targeting samples from the "Practical Malware Analysis" book [justfile:21]().
- **Kernel Drivers**: Validation of WDM/WDF driver loading and IRP dispatch.

### CI/CD and Linting
The project uses `ruff` for linting and `mypy` for static type checking [pyproject.toml:60-108](). A `justfile` is provided to streamline these tasks for developers.

| Command | Action |
| :--- | :--- |
| `just lint` | Runs `ruff` format and check [justfile:15](). |
| `just test` | Executes the full `pytest` suite [justfile:17-18](). |
| `just test-pma` | Runs only the Practical Malware Analysis integration tests [justfile:20-22](). |

For details on the test environment, see **[Testing Infrastructure](#7.3)**.

**Sources:** [pyproject.toml:31-38](), [justfile:1-22]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cli-reference.md](doc/cli-reference.md)
- [doc/configuration.md](doc/configuration.md)
- [speakeasy/config.py](speakeasy/config.py)
- [speakeasy/windows/hammer.py](speakeasy/windows/hammer.py)
- [speakeasy/winenv/api/usermode/bcryptprimitives.py](speakeasy/winenv/api/usermode/bcryptprimitives.py)
- [speakeasy/winenv/api/usermode/sfc_os.py](speakeasy/winenv/api/usermode/sfc_os.py)
- [tests/test.json](tests/test.json)

</details>



The Speakeasy configuration system provides a structured mechanism for defining the emulated Windows environment. Built on **Pydantic**, it enforces schema validation for file system layouts, registry keys, environment variables, OS versioning, and analysis flags. This ensures that the underlying emulation engines (Unicorn) and OS subsystems (FileManager, RegistryManager) receive well-formed parameters during initialization.

---

## Configuration Architecture

The configuration is centered around the `SpeakeasyConfig` class, which serves as the single source of truth for the emulator's state and policy.

### Data Flow and Precedence
Speakeasy follows a strict precedence logic when building the active runtime configuration:
1.  **Built-in Defaults**: Defined in `DEFAULT_CONFIG_DATA` [speakeasy/config.py:8-171]().
2.  **Configuration Overlay**: An optional JSON file passed via `--config` that merges into the defaults.
3.  **CLI Overrides**: Explicit flags (e.g., `--timeout`, `--no-analysis-strings`) which take final precedence [doc/cli-reference.md:95-104]().

### Configuration Component Mapping
The following diagram bridges the configuration schema defined in `SpeakeasyConfig` to the functional entities within the codebase.

**Diagram: Config-to-Entity Mapping**
```mermaid
graph TD
    subgraph "SpeakeasyConfig (Code Entity)"
        C["SpeakeasyConfig"]
        C_OS["os_ver"]
        C_FS["filesystem"]
        C_REG["registry"]
        C_NET["network"]
        C_HAM["api_hammering"]
        C_ANA["analysis"]
    end

    subgraph "Functional Subsystems (Code Entity Space)"
        W_EMU["WindowsEmulator"]
        F_MGR["FileManager"]
        R_MGR["RegistryManager"]
        N_MGR["NetworkManager"]
        H_AMR["ApiHammer"]
        P_FLR["Profiler"]
    end

    C_OS -->|Sets PEB/Version| W_EMU
    C_FS -->|Populates| F_MGR
    C_REG -->|Seeds| R_MGR
    C_NET -->|Configures DNS/HTTP| N_MGR
    C_HAM -->|Controls| H_AMR
    C_ANA -->|Toggles| P_FLR

    style C fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [speakeasy/config.py:1-171](), [speakeasy/windows/hammer.py:29-51](), [doc/configuration.md:3-6]()

---

## Key Configuration Sections

### 1. Analysis and Emulation Control
These flags control the depth of instrumentation and resource limits for the `BinaryEmulator` [speakeasy/config.py:11-17]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `emu_engine` | `str` | Backend engine (currently only `unicorn` supported) [doc/configuration.md:18-19](). |
| `timeout` | `int` | Wall-clock timeout in seconds for the session [doc/configuration.md:21-23](). |
| `max_api_count`| `int` | Maximum number of API calls before termination [doc/configuration.md:25-27](). |
| `memory_tracing`| `bool` | Enables per-region memory access counters and symbol telemetry [doc/configuration.md:41-44](). |
| `coverage` | `bool` | Enables instruction-address coverage collection [doc/configuration.md:50-52](). |
| `strings` | `bool` | Enables static and in-memory string extraction [doc/configuration.md:46-48](). |

Sources: [speakeasy/config.py:11-17](), [doc/configuration.md:18-52]()

### 2. Operating System Environment
Speakeasy mimics specific Windows versions by populating the Process Environment Block (PEB) and responding to version-check APIs based on these settings.

*   **`os_ver`**: Defines `major`, `minor`, and `build` numbers (e.g., 6.1.7601 for Windows 7 SP1) [speakeasy/config.py:19]().
*   **`env`**: A dictionary of environment variables like `systemroot` and `userprofile` [speakeasy/config.py:22-31]().
*   **`user`**: Defines the emulated user's `name`, `is_admin` status, and `sid` [speakeasy/config.py:34]().

Sources: [speakeasy/config.py:19-34](), [doc/configuration.md:69-117]()

### 3. File System and Registry Setup
The `FileManager` and `RegistryManager` use these sections to seed the emulated environment with files and keys.

*   **Filesystem**: Supports `full_path`, `by_ext`, and `default` modes [speakeasy/config.py:62-83]().
    *   `emu_path`: The path seen by the malware (supports wildcards like `\\.\\pipe*`) [speakeasy/config.py:81]().
    *   `path`: The host path to the content (supports `$ROOT$` macro for repo-relative paths) [doc/configuration.md:168-170]().
    *   `byte_fill`: Generates synthetic data (e.g., 512 bytes of `0x41`) if no host file exists [speakeasy/config.py:67]().
*   **Registry**: Seeds keys and values. Values require a `name`, `type` (e.g., `REG_SZ`, `REG_DWORD`), and `data` [speakeasy/config.py:84-106]().

Sources: [speakeasy/config.py:62-106](), [doc/configuration.md:159-216]()

---

## Advanced Analysis Features

### API Hammering Detection
Malware often uses "API hammering" (calling benign APIs millions of times) to stall execution and exhaust sandbox timeouts. The `ApiHammer` class implements mitigation logic based on the config [speakeasy/windows/hammer.py:29-33]().

*   **`threshold`**: The number of repeated calls from the same location before patching occurs [speakeasy/windows/hammer.py:44]().
*   **`allow_list`**: APIs exempt from hammering detection (e.g., `kernel32.WriteFile`) [speakeasy/windows/hammer.py:18-22]().
*   **Mitigation**: If enabled, Speakeasy attempts to patch the calling site with a `RET` or `NOP` sequence to skip the loop [speakeasy/windows/hammer.py:84-110]().

Sources: [speakeasy/windows/hammer.py:1-120](), [speakeasy/config.py:35]()

### Module Configuration
The `modules` section controls how Speakeasy handles DLL resolution [speakeasy/config.py:162-171]().
*   **`modules_always_exist`**: If `True`, `LoadLibrary` calls for unknown modules will return a success handle to a decoy [doc/cli-reference.md:67]().
*   **`functions_always_exist`**: If `True`, `GetProcAddress` will return a valid hook for any function name, even if not implemented [doc/cli-reference.md:68]().

Sources: [speakeasy/config.py:162-171](), [doc/cli-reference.md:67-68]()

---

## Configuration Initialization Flow

The following diagram shows how a raw configuration dictionary is transformed into a validated `SpeakeasyConfig` object and consumed by the emulator.

**Diagram: Configuration Lifecycle**
```mermaid
sequenceDiagram
    participant CLI as "CLI / User Script"
    participant S_PY as "speakeasy.py"
    participant CFG as "SpeakeasyConfig (Pydantic)"
    participant WIN as "WindowsEmulator"

    CLI->>S_PY: Speakeasy(config=raw_dict)
    S_PY->>CFG: model_validate(raw_dict)
    Note over CFG: Validates types, ranges,<br/>and required fields
    CFG-->>S_PY: config_instance
    S_PY->>S_PY: _init_emulator(config_instance)
    S_PY->>WIN: Win32Emulator(config=config_instance)
    WIN->>WIN: _setup_env()
    Note over WIN: Sets up PEB, Environment,<br/>FileSystem, and Registry
```
Sources: [speakeasy/config.py:6-7](), [doc/cli-reference.md:95-104]()

---

## Configuration Precedence and Overlays

Speakeasy supports a layered configuration approach. This is useful for creating specific "profiles" (e.g., a "Windows 10" profile) that override the base Windows 7 defaults.

1.  **Default Dictionary**: Loaded from `speakeasy/config.py`.
2.  **Overlay Logic**: When an overlay is provided:
    *   **Mappings (dicts)**: Merged recursively.
    *   **Lists**: Replaced wholesale (the overlay list replaces the default list entirely) [doc/cli-reference.md:100-103]().
3.  **CLI Flags**: Scalar values like `--timeout 30` will overwrite the final merged value [doc/cli-reference.md:112-117]().

**Example Precedence:**
If `DEFAULT_CONFIG_DATA` has `timeout: 60`, an overlay has `timeout: 120`, and the CLI has `--timeout 20`, the final value used by the emulator is **20**.

Sources: [doc/cli-reference.md:93-118](), [speakeasy/config.py:8-171]()

---

# Page: CLI Usage and Extension

# CLI Usage and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/cli-analysis-recipes.md](doc/cli-analysis-recipes.md)
- [doc/cli-environment-overrides.md](doc/cli-environment-overrides.md)
- [doc/cli-execution-controls.md](doc/cli-execution-controls.md)
- [doc/cli-help-showboat.md](doc/cli-help-showboat.md)
- [doc/cli-reference.md](doc/cli-reference.md)
- [doc/configuration.md](doc/configuration.md)
- [doc/help.md](doc/help.md)
- [doc/index.md](doc/index.md)
- [doc/limitations.md](doc/limitations.md)
- [examples/emu_exe.py](examples/emu_exe.py)
- [justfile](justfile)
- [pyproject.toml](pyproject.toml)
- [speakeasy/cli.py](speakeasy/cli.py)
- [speakeasy/speakeasy.py](speakeasy/speakeasy.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_gdb.py](tests/test_gdb.py)

</details>



This page documents the Speakeasy command-line interface (CLI), its configuration system, and how to extend the framework using the Python API. It covers runtime flags, debugging integration, and the multiprocessing execution model.

---

## CLI Overview

The `speakeasy` command is the primary entry point for emulating Windows binaries. It is defined as a script entry point in `pyproject.toml` pointing to `speakeasy.cli:main`.

### Basic Invocation
To emulate a PE file or shellcode:
```bash
speakeasy --target <path_to_sample> [flags]
```

**Sources:** [pyproject.toml:45-45](), [doc/cli-reference.md:5-9]()

---

## Command Line Flags

The CLI supports two categories of flags: runtime-only flags and schema-derived configuration overrides.

### Runtime-Only Flags
These flags control the execution environment and output locations but are not part of the persistent configuration schema.

| Flag | Description |
|------|-------------|
| `-t, --target` | Path to the input file to emulate (Required). |
| `-o, --output` | Path to save the JSON emulation report. |
| `--argv` | Quoted string of arguments for the emulated process. |
| `-c, --config` | Path to a JSON configuration overlay file. |
| `--raw` | Treat input as raw bytes/shellcode instead of a PE file. |
| `--arch` | Architecture override (`x86`, `amd64`). |
| `-k, --emulate-children`| Enable emulation of child processes spawned via `CreateProcess`. |
| `--no-mp` | Run in the current process (disables multiprocessing sandbox). |
| `--gdb` | Enable GDB stub and pause before the first instruction. |
| `-V, --volume` | Map host paths to guest paths (e.g., `/tmp/log:C:\logs`). |

**Sources:** [speakeasy/cli.py:217-270](), [doc/cli-reference.md:21-40]()

### Schema-Derived Flags
Speakeasy automatically maps fields from the `SpeakeasyConfig` Pydantic model to CLI flags. 
- Booleans use `--flag` and `--no-flag` forms.
- Scalars use `--path-to-field VALUE`.
- Mappings use repeatable `KEY=VALUE`.

**Example Overrides:**
- `--timeout 120`: Set execution timeout.
- `--no-analysis-strings`: Disable string extraction to improve performance.
- `--env MYVAR=VAL`: Set an environment variable in the guest.

**Sources:** [speakeasy/cli_config.py:17-22](), [doc/cli-reference.md:46-92]()

---

## Configuration Precedence

Speakeasy applies configuration in a specific order of precedence. Higher levels override lower levels.

```mermaid
graph TD
    A["1. Built-in Defaults<br/>(get_default_config_dict)"] --> B["2. JSON Overlay File<br/>(--config path.json)"]
    B --> C["3. CLI Overrides<br/>(--timeout, --env, etc.)"]
    C --> D["Active Runtime Config<br/>(SpeakeasyConfig.model_validate)"]
```

**Overlay Semantics:**
- **Mappings**: Merged recursively.
- **Lists**: Replaced wholesale by the new list.
- **Omitted Fields**: Inherit from the previous level.

**Sources:** [speakeasy/cli.py:111-126](), [doc/cli-reference.md:93-104]()

---

## Execution Model

### Multiprocessing Sandbox
By default, Speakeasy runs emulation in a separate worker process using `multiprocessing.Process`. This protects the main process from crashes in the underlying native libraries (like Unicorn) and allows for strict timeout enforcement.

```mermaid
sequenceDiagram
    participant Main as CLI Main Process
    participant Worker as Emulation Worker (mp.Process)
    
    Main->>Worker: spawn(emulate_binary)
    Note over Worker: Initialize Speakeasy(cfg)
    Worker->>Worker: run_module() / run_shellcode()
    
    alt Timeout Reached
        Main->>Worker: mp.Event.set() (exit_event)
        Worker-->>Main: Partial Report (mp.Queue)
    else Success
        Worker-->>Main: Final Report (mp.Queue)
    end
    
    Main->>Main: Save JSON Report
```

**Sources:** [speakeasy/cli.py:142-206](), [speakeasy/speakeasy.py:59-61]()

### GDB Debugging Integration
Speakeasy includes a GDB stub (via `udbserver`) that allows standard debuggers like `gdb` or `gdb-multiarch` to attach to the emulation session.

- **Requirement**: The `gdb` extra must be installed (`pip install speakeasy-emulator[gdb]`).
- **Behavior**: Enabling `--gdb` automatically sets `--no-mp` because the GDB server must run in the main thread to handle signals correctly.
- **Usage**:
  ```bash
  speakeasy -t sample.exe --gdb --gdb-port 1234
  # In another terminal:
  gdb-multiarch -ex "target remote localhost:1234"
  ```

**Sources:** [speakeasy/cli.py:107-109](), [tests/test_gdb.py:19-84](), [pyproject.toml:37-37]()

---

## Python Library API

The `Speakeasy` class in `speakeasy/speakeasy.py` provides a high-level wrapper for programmatic use.

### Initialization and Loading
The class automatically selects the correct emulator (`Win32Emulator` or `WinKernelEmulator`) based on the input binary's PE headers.

```python
from speakeasy import Speakeasy

# 1. Initialize with config
se = Speakeasy(config=my_config_dict)

# 2. Load the binary
module = se.load_module(path="malware.exe")

# 3. Run emulation
se.run_module(module, all_entrypoints=True)

# 4. Generate report
report = se.get_json_report()
```

**Sources:** [speakeasy/speakeasy.py:40-66](), [speakeasy/speakeasy.py:95-132]()

### Extension via Hooks
Users can extend Speakeasy by adding custom hooks before or during emulation. These are lazily initialized by `_init_hooks` once the emulator engine is ready.

| Hook Type | Method | Description |
|-----------|--------|-------------|
| **API** | `add_api_hook` | Intercept calls to specific DLL exports. |
| **Code** | `add_code_hook` | Trigger a callback at a specific VA or range. |
| **Memory** | `add_mem_read_hook` | Intercept memory reads. |
| **Interrupt** | `add_interrupt_hook` | Intercept CPU interrupts (e.g., `int 3`). |

**Sources:** [speakeasy/speakeasy.py:134-174](), [speakeasy/speakeasy.py:248-278]()

---

## Usage Examples

The `examples/` directory contains scripts demonstrating advanced usage.

### Emulating an EXE Programmatically
The `examples/emu_exe.py` script shows how to load a PE, enable child process emulation, and manually parse the resulting report object.

### Dropped Files Management
When malware writes files to the guest filesystem, Speakeasy tracks them in its `FileManager`. The CLI can export these to a ZIP archive using `--dropped-files-path`.

**Implementation Detail:**
The `emulate_binary` function calls `se.create_file_archive()` in its `finally` block to ensure artifacts are captured even if the sample crashes.

**Sources:** [speakeasy/cli.py:81-89](), [speakeasy/speakeasy.py:328-340]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [speakeasy/artifacts.py](speakeasy/artifacts.py)
- [speakeasy/windows/loaders.py](speakeasy/windows/loaders.py)
- [tests/pma_cases.py](tests/pma_cases.py)
- [tests/pma_harness.py](tests/pma_harness.py)
- [tests/pma_profiles.py](tests/pma_profiles.py)
- [tests/test_artifact_store.py](tests/test_artifact_store.py)
- [tests/test_cli_config.py](tests/test_cli_config.py)
- [tests/test_cli_runtime_flags.py](tests/test_cli_runtime_flags.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_config_memory_dumps.py](tests/test_config_memory_dumps.py)
- [tests/test_coverage.py](tests/test_coverage.py)
- [tests/test_file_access.py](tests/test_file_access.py)
- [tests/test_kernel_bootstrap.py](tests/test_kernel_bootstrap.py)
- [tests/test_loaders.py](tests/test_loaders.py)
- [tests/test_memory_capture.py](tests/test_memory_capture.py)
- [tests/test_module_system.py](tests/test_module_system.py)
- [tests/test_pma_samples.py](tests/test_pma_samples.py)
- [tests/test_section_access.py](tests/test_section_access.py)
- [tests/test_seh.py](tests/test_seh.py)
- [tests/test_volumes.py](tests/test_volumes.py)
- [tests/test_wdm.py](tests/test_wdm.py)

</details>



The Speakeasy testing infrastructure is designed to ensure the stability and accuracy of the malware emulation framework across various Windows versions, architectures (x86/x64), and execution modes (User-mode/Kernel-mode). The suite utilizes `pytest` and incorporates unit tests, integration tests using real-world malware samples, and specialized driver emulation tests.

## Test Suite Architecture

The test suite is organized into several categories based on the level of abstraction being tested. It leverages a robust fixture system to provide consistent configurations and binary loading capabilities.

### Data Flow in Testing

The following diagram illustrates how a test case interacts with the Speakeasy core and the reporting system to validate behavior.

**Testing Execution Flow**
```mermaid
graph TD
    subgraph "Test Runner (pytest)"
        A["Test Function"] --> B["conftest.py Fixtures"]
        B --> C["Speakeasy Instance"]
    end

    subgraph "Emulation Core"
        C --> D["Win32/WinKernel Emulator"]
        D --> E["API Handlers"]
        D --> F["Memory Manager"]
    end

    subgraph "Validation"
        E --> G["Profiler/ArtifactStore"]
        F --> G
        G --> H["JSON Report"]
        H --> I["Assertions"]
        A --> I
    end
```
Sources: [tests/test_module_system.py:5-17](), [tests/test_memory_capture.py:9-23]()

## Test Categories

### 1. Unit Tests
These tests target specific components such as configuration validation, PE loading logic, and memory management.
*   **Configuration**: Validates that `SpeakeasyConfig` correctly handles defaults, overrides, and schema validation using Pydantic [tests/test_config.py:8-18]().
*   **Loaders**: Tests the `PeLoader` and `ApiModuleLoader` to ensure PE headers are parsed correctly and emulated API modules are generated with valid export tables [tests/test_loaders.py:42-99]().
*   **CLI Logic**: Ensures the command-line interface correctly merges configuration overlays and rejects deprecated flags [tests/test_cli_config.py:16-30](), [tests/test_cli_runtime_flags.py:5-21]().

### 2. Integration Tests (PMA Samples)
Speakeasy uses samples from the "Practical Malware Analysis" (PMA) book to verify behavioral correctness. These are managed via a specialized harness.
*   **PmaCase**: A dataclass defined in `tests/pma_harness.py` that defines expected APIs, indicators (files, registry, network), and allowed errors for a specific sample [tests/pma_cases.py:23-51]().
*   **PmaProfile**: Custom execution profiles that setup specific environmental conditions (e.g., staged execution, specific files present) to trigger different malware code paths [tests/pma_cases.py:2-20]().
*   **Execution**: The `test_pma_samples.py` runner iterates through `PMA_CASES`, executes them, and asserts that the generated report contains the expected events [tests/test_module_system.py:5-16]().

### 3. Kernel and WDM Tests
Specialized tests for the `WinKernelEmulator` verify driver loading and kernel-mode specific behaviors.
*   **Bootstrap Validation**: Ensures that kernel-mode specific structures (like the system process) are only accessible after proper initialization [tests/test_kernel_bootstrap.py:12-16]().
*   **WDM Drivers**: Tests verify IRP dispatching and kernel API interactions (e.g., `IoCreateDevice`) using samples like PMA Lab 10-03 [tests/test_kernel_bootstrap.py:19-30](), [tests/pma_cases.py:132-135]().

## Fixtures and Utilities

The testing infrastructure relies on shared fixtures defined in `conftest.py` (and supporting files) to simplify test development.

| Fixture | Description |
| :--- | :--- |
| `config` | Provides a default `SpeakeasyConfig` dictionary for emulator initialization. |
| `load_test_bin` | A helper that locates and decompresses test binaries (stored as `.xz`) from the `tests/bins` or `tests/capa-testfiles` directories [tests/test_loaders.py:42-43](). |
| `base_config` | A baseline configuration used for tests that require specific modifications, such as memory tracing [tests/test_memory_capture.py:8-12](). |

Sources: [tests/test_memory_capture.py:8-17](), [tests/test_loaders.py:42-43]()

## CI/CD Workflows

Speakeasy utilizes GitHub Actions for continuous integration, ensuring that every PR and push to `master` maintains code quality.

### Test Workflow (`test.yml`)
*   **Linting**: Uses `ruff` to enforce code style and formatting [ .github/workflows/test.yml:12-24]().
*   **Execution**: Runs the full `pytest` suite on Ubuntu-latest with Python 3.13 [ .github/workflows/test.yml:26-43]().
*   **GDB Integration**: Specifically enables GDB-related tests via the `SPEAKEASY_ENABLE_GDB_TESTS` environment variable [ .github/workflows/test.yml:40-42]().
*   **Submodules**: Checks out recursive submodules to ensure test samples (like `capa-testfiles`) are available [ .github/workflows/test.yml:29-31]().

### Release Workflow (`python-publish.yml`)
*   Automatically builds and publishes the Speakeasy package to PyPI when a new release is published [ .github/workflows/python-publish.yml:1-39]().

## Code Entity Mapping

The following diagram maps high-level testing concepts to the specific classes and files implemented in the codebase.

**Testing Implementation Map**
```mermaid
classDiagram
    class TestRunner {
        <<pytest>>
        +tests/test_module_system.py
        +tests/test_pma_samples.py
    }
    class ConfigurationValidation {
        +SpeakeasyConfig
        +tests/test_config.py
    }
    class SampleHarness {
        +PmaCase
        +IndicatorExpectations
        +tests/pma_harness.py
    }
    class LoaderTesting {
        +PeLoader
        +RuntimeModule
        +tests/test_loaders.py
    }

    TestRunner --> ConfigurationValidation : validates
    TestRunner --> SampleHarness : executes
    SampleHarness --> LoaderTesting : uses
```
Sources: [tests/pma_harness.py](), [tests/test_loaders.py:2](), [speakeasy/config.py](), [tests/test_module_system.py:2]()

Sources:
- `speakeasy/windows/loaders.py`
- `.github/workflows/test.yml`
- `tests/test_module_system.py`
- `tests/test_loaders.py`
- `tests/test_kernel_bootstrap.py`
- `tests/test_memory_capture.py`
- `tests/test_config.py`
- `tests/test_cli_runtime_flags.py`
- `tests/test_cli_config.py`
- `tests/test_volumes.py`
- `.github/workflows/python-publish.yml`
- `tests/pma_cases.py`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakeasy/binemu.py](speakeasy/binemu.py)
- [speakeasy/profiler.py](speakeasy/profiler.py)
- [speakeasy/profiler_events.py](speakeasy/profiler_events.py)
- [speakeasy/report.py](speakeasy/report.py)
- [speakeasy/windows/objman.py](speakeasy/windows/objman.py)
- [speakeasy/windows/winemu.py](speakeasy/windows/winemu.py)
- [speakeasy/winenv/api/api.py](speakeasy/winenv/api/api.py)
- [speakeasy/winenv/api/kernelmode/ntoskrnl.py](speakeasy/winenv/api/kernelmode/ntoskrnl.py)
- [speakeasy/winenv/api/usermode/kernel32.py](speakeasy/winenv/api/usermode/kernel32.py)
- [tests/test_error_context.py](tests/test_error_context.py)
- [tests/test_profiler_artifacts.py](tests/test_profiler_artifacts.py)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Speakeasy malware emulation framework. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Concepts

### BinaryEmulator
The abstract base class for all emulators in Speakeasy. It manages the underlying CPU emulation engine (Unicorn), memory management via `MemoryManager`, and the event profiling system.
*   **Implementation**: [speakeasy/binemu.py:30-38]()
*   **Key Function**: `start` begins the emulation loop and sets up instruction-level hooks. [speakeasy/binemu.py:158-173]()

### WindowsEmulator
A specialized subclass of `BinaryEmulator` that provides common Windows-specific functionality shared between user-mode and kernel-mode emulation. It initializes core OS managers like the `ObjectManager`, `RegistryManager`, and `FileManager`.
*   **Implementation**: [speakeasy/windows/winemu.py:51-146]()
*   **Bootstrap Phases**: Tracks the initialization state of the OS environment. [speakeasy/windows/winemu.py:44-49]()

### Run
The basic unit of execution within the emulator. A "run" can represent a thread, a callback, an exported function, or a child process. Each run tracks its own instruction count, API calls, and memory access patterns.
*   **Implementation**: [speakeasy/profiler.py:91-124]()

---

## Architecture and Implementation Diagrams

### Emulation Layer Hierarchy
The following diagram illustrates the relationship between the base emulation classes and the OS-specific implementations.

```mermaid
graph TD
    subgraph "Base Classes"
        A["BinaryEmulator (speakeasy/binemu.py)"] --> B["MemoryManager (speakeasy/memmgr.py)"]
        A --> C["Profiler (speakeasy/profiler.py)"]
    end

    subgraph "Windows Subsystem"
        D["WindowsEmulator (speakeasy/windows/winemu.py)"] -- "Inherits" --> A
        D --> E["ObjectManager (speakeasy/windows/objman.py)"]
        D --> F["FileManager (speakeasy/windows/fileman.py)"]
        D --> G["RegistryManager (speakeasy/windows/regman.py)"]
    end

    subgraph "Specialized Emulators"
        H["Win32Emulator"] -- "Inherits" --> D
        I["WinKernelEmulator"] -- "Inherits" --> D
    end
```
**Sources**: [speakeasy/binemu.py:30-38](), [speakeasy/windows/winemu.py:51-146](), [speakeasy/windows/objman.py:1-12]()

### API Hooking Data Flow
This diagram shows how a call from the emulated binary is intercepted and routed to a Python-based API handler.

```mermaid
sequenceDiagram
    participant B as "Emulated Binary"
    participant S as "Import Sentinel (winemu.IMPORT_HOOK_ADDR)"
    participant E as "WindowsEmulator (speakeasy/windows/winemu.py)"
    participant H as "ApiHandler (speakeasy/winenv/api/api.py)"
    participant K as "Kernel32 (speakeasy/winenv/api/usermode/kernel32.py)"

    B->>S: Call imported function (e.g. CreateFileW)
    S->>E: Trigger code hook
    E->>H: Lookup handler for sentinel address
    H->>K: Invoke @apihook decorated function
    K-->>E: Return status/handle
    E-->>B: Resume execution with return value
```
**Sources**: [speakeasy/windows/winemu.py:103-104](), [speakeasy/winenv/api/api.py:18-46](), [speakeasy/winenv/api/usermode/kernel32.py:47-58]()

---

## Technical Terms and Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ApiHandler** | Base class for implementing exported functions from DLLs or the kernel. | [speakeasy/winenv/api/api.py:18]() |
| **apihook** | A decorator used to register a Python method as an emulated API handler. | [speakeasy/winenv/api/api.py:25-34]() |
| **impdata** | A decorator used to define emulated global data exports (e.g., `KeTickCount`). | [speakeasy/winenv/api/api.py:36-45]() |
| **ObjectManager** | Manages Windows kernel objects (handles, IDs, and reference counts). | [speakeasy/windows/objman.py:73-127]() |
| **ArtifactStore** | A storage system for binary data (dropped files, memory writes) collected during emulation. | [speakeasy/profiler.py:151]() |
| **Sentinel** | A dummy address placed in the IAT to trigger a hook when called. | [speakeasy/windows/winemu.py:104]() |
| **BootstrapPhase** | Enum tracking the OS initialization state (e.g., `ENGINE_API_READY`). | [speakeasy/windows/winemu.py:44-49]() |
| **EmuStruct** | Base class for Python representations of C structures used in memory. | [speakeasy/winenv/api/api.py:11]() |

---

## Subsystem Definitions

### Object Manager (ObjMan)
The `ObjectManager` is responsible for tracking `KernelObject` instances. Each object is assigned a unique handle and ID.
*   **KernelObject**: The base class for objects like `Driver`, `Device`, and `File`. [speakeasy/windows/objman.py:73-81]()
*   **Handle Allocation**: Handles are incremented by 4, starting at `0x220`. [speakeasy/windows/objman.py:78]()

### Profiler and Reporting
The `Profiler` collects `Event` objects during execution and aggregates them into a final `Report`.
*   **TracePosition**: Metadata identifying the `tick` (instruction count), `tid`, `pid`, and `pc` for every event. [speakeasy/profiler_events.py:41-75]()
*   **ErrorInfo**: Captures fault context including register state and stack traces when emulation fails. [speakeasy/report.py:133-212]()
*   **Memory Mapping Tags**: Speakeasy uses string tags (e.g., `emu.process_heap`) to identify the purpose of memory regions. [speakeasy/winenv/api/usermode/kernel32.py:132]()

### API Emulation
API handlers translate Windows-specific types to Speakeasy's internal representations.
*   **Calling Conventions**: Handlers specify conventions like `CALL_CONV_STDCALL` or `CALL_CONV_FASTCALL`. [speakeasy/winenv/api/api.py:26]()
*   **Permission Mapping**: Functions like `win_perms_to_emu_perms` convert Windows `PAGE_` constants to internal `PERM_MEM_` flags. [speakeasy/winenv/api/usermode/kernel32.py:137-154]()

**Sources**: 
- [speakeasy/windows/winemu.py:44-146]()
- [speakeasy/windows/objman.py:73-127]()
- [speakeasy/profiler.py:91-188]()
- [speakeasy/profiler_events.py:41-125]()
- [speakeasy/report.py:133-212]()
- [speakeasy/winenv/api/api.py:18-100]()
- [speakeasy/winenv/api/usermode/kernel32.py:47-154]()