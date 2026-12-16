<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 4 System Layer: Loaders, Memory and Emulation · fetched 2026-11-16 -->

# System Layer: Loaders, Memory and Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/system/__init__.py](amoco/system/__init__.py)
- [amoco/system/core.py](amoco/system/core.py)

</details>



This page provides an overview of the system layer in `amoco`, located under `amoco/system`. The system layer bridges low-level CPU instruction semantics (`amoco.arch`) and symbolic expression algebra (`amoco.cas`) into concrete execution contexts. It handles parsing binary file formats, maintaining virtual address spaces, setting up operating system or bare-metal task environments, and running emulation cycles.

For deep technical details, refer to the respective child pages:
- [Binary Format Loaders](#4.1)
- [Memory Model (MemoryMap, MemoryZone, datadiv)](#4.2)
- [Task Environments: OS and Bare-metal Targets](#4.3)
- [Emulator and Core Execution](#4.4)

---

## Overview of System Architecture

The central abstraction of the system package is the `CoreExec` class defined in `amoco/system/core.py` [amoco/system/core.py:28-54](). `CoreExec` (often referred to as a task) encapsulates an executable binary format object (`bin`), an architecture processor instance (`cpu`), an operating system context (`OS`), and a memory-state mapper (`state`) [amoco/system/core.py:37-54]().

```mermaid
title "System Layer Architecture and Core Entities"
graph TD
    subgraph "Binary Inputs"
        ELF["system.elf"]
        PE["system.pe"]
        MACHO["system.macho"]
        SREC["system.structs.SREC"]
    end

    subgraph "System Core"
        Core["CoreExec (amoco/system/core.py)"]
        CPU["cpu (amoco.arch)"]
        State["state (mapper)"]
        MMAP["MemoryMap"]
    end

    ELF -->|parsed by loader| Core
    PE -->|parsed by loader| Core
    MACHO -->|parsed by loader| Core
    SREC -->|parsed by loader| Core

    Core --> CPU
    Core --> State
    State --> MMAP
```

Sources: `amoco/system/core.py`

---

## 4.1. Binary Format Loaders

The binary format loaders parse various executable file layouts and raw payloads into unified internal representations. They handle section headers, segment mappings, relocation tables, symbol resolution, and entry points.

- **Supported Formats**: Executable and Linkable Format (ELF), Portable Executable (PE), Mach-O, COFF, Motorola S-Record (SREC), Intel HEX, and raw shellcode [amoco/system/core.py:38-42]().
- **Parsing Framework**: Uses declarative structure definitions (`StructDefine`, `StructFormatter`) to unpack binary headers cleanly.

For details, see [Binary Format Loaders](#4.1).

Sources: `amoco/system/core.py`

---

## 4.2. Memory Model (`MemoryMap`, `MemoryZone`, `datadiv`)

`amoco` models program memory via a hierarchical structure where virtual addresses map to memory zones. 

- **Memory Zones**: `MemoryZone` instances represent contiguous regions of memory populated by raw bytes or symbolic expressions.
- **Symbolic Reads/Writes**: Reads and writes can operate with symbolic base pointers and offsets, handling merging, overlapping, and restructuring of memory contents automatically.
- **Data Divisions**: Tracks data boundaries and typing via `datadiv` to separate instructions from data blocks.

For details, see [Memory Model (MemoryMap, MemoryZone, datadiv)](#4.2).

Sources: `amoco/system/core.py`

---

## 4.3. Task Environments: OS and Bare-metal Targets

Tasks wrap execution targets with operating system or platform-specific semantics.

- **OS Targets**: Includes task environments for Linux (`linux32`/`linux64`), Windows (`win32`/`win64`), and macOS (`osx`), providing system call translation layers and standard library stubs.
- **Bare-Metal & Microcontroller Targets**: Supports embedded and platform-specific configurations such as `imx6`, PlayStation (`psx`), `x86` real mode, and `atmega328p`.
- **Virtual Machines & Emulation Targets**: Includes specialized targets and virtual machine architectures, alongside filesystem abstraction layers.

For details, see [Task Environments: OS and Bare-metal Targets](#4.3).

Sources: `amoco/system/core.py`

---

## 4.4. Emulator and Core Execution

Execution emulation and stepping are driven by `CoreExec` methods, allowing instructions to be fetched, disassembled, and evaluated against the task state.

```mermaid
title "Instruction Fetch and State Update Flow"
graph LR
    CE["CoreExec"] -->|read_instruction| MMAP["MemoryMap"]
    MMAP -->|raw bytes or symbols| DIS["cpu.disassemble"]
    DIS -->|Instruction| CE
    CE -->|step / emulate| STATE["state (mapper)"]
    STATE -->|updates registers/memory| MMAP
```

- **Execution Engine**: `CoreExec` implements `read_instruction()` and `read_data()` to fetch program elements from the underlying `MemoryMap` [amoco/system/core.py:80-142]().
- **Persistence & ORM**: Execution states, tracepoints, and emulation data (`EmuData`) can be persisted using the database ORM layer (`db.py`).

For details, see [Emulator and Core Execution](#4.4).

Sources: `amoco/system/core.py`

---

