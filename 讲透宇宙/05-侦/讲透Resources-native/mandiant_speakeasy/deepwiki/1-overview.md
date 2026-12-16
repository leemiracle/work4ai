<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/speakeasy · page 1 Overview · fetched 2026-11-16 -->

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

