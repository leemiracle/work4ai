<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 5 PlayStation Development Environment · fetched 2026-11-16 -->

# PlayStation Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/supportpsx/binffi.lua](src/supportpsx/binffi.lua)
- [src/supportpsx/binloader.cc](src/supportpsx/binloader.cc)
- [src/supportpsx/binloader.h](src/supportpsx/binloader.h)
- [src/supportpsx/binlua.cc](src/supportpsx/binlua.cc)
- [src/supportpsx/memory.h](src/supportpsx/memory.h)
- [src/supportpsx/ps1-packer.cc](src/supportpsx/ps1-packer.cc)
- [src/supportpsx/ps1-packer.h](src/supportpsx/ps1-packer.h)
- [tools/authoring/authoring.cc](tools/authoring/authoring.cc)
- [tools/linux-mips/spawn-compiler.sh](tools/linux-mips/spawn-compiler.sh)
- [tools/ps1-packer/ps1-packer.cc](tools/ps1-packer/ps1-packer.cc)
- [tools/win32-gdb/Dockerfile](tools/win32-gdb/Dockerfile)
- [tools/win32-mips/Dockerfile](tools/win32-mips/Dockerfile)
- [vsprojects/supportpsx/supportpsx.vcxproj](vsprojects/supportpsx/supportpsx.vcxproj)
- [vsprojects/supportpsx/supportpsx.vcxproj.filters](vsprojects/supportpsx/supportpsx.vcxproj.filters)

</details>



This document provides a high-level overview of the PlayStation development environment integrated into PCSX-Redux. The environment provides a complete toolchain, runtime libraries, host-side utilities, and an open-source BIOS replacement (`OpenBIOS`) designed to support modern homebrew development and hardware research for the PlayStation 1.

For information about emulation internals, see [Core Emulation Systems](#2). For details on debugging tools, see [Debugging Tools](#4).

## Development Environment Architecture

The development pipeline spans host-side packaging libraries, MIPS cross-compilation toolchains, runtime frameworks like `psyqo::Application`, and hardware abstraction layers.

```mermaid
graph TB
    subgraph "HostTooling[Host Tooling Space]"
        BinLoader["BinaryLoader::load<br/>src/supportpsx/binloader.cc"]
        Packer["PS1Packer::pack<br/>src/supportpsx/ps1-packer.cc"]
        Toolchain["MIPS Toolchain<br/>mipsel-none-elf-gcc"]
    end
    
    subgraph "TargetRuntime[Target Runtime Space]"
        PSYQo["psyqo::Application<br/>src/mips/psyqo/application.hh"]
        OpenBIOS["OpenBIOS main<br/>src/mips/openbios/main/main.c"]
        Syscalls["romA0table<br/>src/mips/openbios/kernel/handlers.c"]
    end
    
    Toolchain --> PSYQo
    Toolchain --> OpenBIOS
    BinLoader --> PSYQo
    Packer --> OpenBIOS
    PSYQo --> Syscalls
```

Sources: [src/supportpsx/binloader.cc:121-155](), [src/supportpsx/ps1-packer.cc:81-170](), [src/mips/psyqo/application.hh:36-80](), [src/mips/openbios/main/main.c:72-99](), [src/mips/openbios/kernel/handlers.c:167-254]()

## PSYQo Library

PSYQo is a modern C++20 framework designed for PlayStation 1 software development. It abstracts low-level hardware registers, DMA channels, the Geometry Transformation Engine (GTE), CD-ROM access, and SPU audio into clean, object-oriented abstractions.

For comprehensive details, see [PSYQo Library](#5.1).

### Framework Overview

Applications inherit from `psyqo::Application` and manage state transitions via `psyqo::Scene`. Rendering is handled through GPU command buffers (`psyqo::Fragment`) and primitive types (`psyqo::Prim`).

Sources: [src/mips/psyqo/application.hh:36-80](), [src/mips/psyqo/scene.hh:36-97](), [src/mips/psyqo/gpu.hh:88-182]()

## OpenBIOS

OpenBIOS is an open-source MIPS R3000A BIOS implementation that replaces the proprietary, copyright-protected retail PlayStation BIOS. It provides complete system call tables (`A0`, `B0`, `C0`), exception/interrupt handlers, device drivers (CD-ROM, TTY, SIO0), and thread/event management.

For comprehensive details, see [OpenBIOS](#5.2).

### System Call Tables

OpenBIOS implements standard PlayStation kernel entry points through vector tables defined in `src/mips/openbios/kernel/handlers.c`. These tables provide essential services such as memory allocation, exception installation, and file operations.

Sources: [src/mips/openbios/kernel/handlers.c:79-111](), [src/mips/openbios/kernel/handlers.c:167-254]()

## Build Tools and Toolchain

The build environment utilizes a `mipsel-none-elf` GCC toolchain alongside standalone host utilities like `ps1-packer` for executable compression and linking scripts that target specific PlayStation memory layouts (`ps-exe.ld`, `psx-bios.ld`).

For comprehensive details, see [Build Tools and Toolchain](#5.3).

### Packer and Tooling

Host utilities such as `PCSX::PS1Packer::pack` handle binary compression using NRV2E algorithms to generate compressed executables, raw boot images, and ROM payloads.

Sources: [src/supportpsx/ps1-packer.cc:81-170](), [src/supportpsx/ps1-packer.h:37-50]()

## supportpsx Library

The host-side `supportpsx` library provides binary loaders (`BinaryLoader::load`), binary packers (`PS1Packer::pack`), a Lua-based MIPS assembler (`src/supportpsx/assembler`), ISO9660 filesystem builders, ADPCM encoders, and DCT/MDEC helper utilities exposed via Lua FFI bindings.

For comprehensive details, see [supportpsx Library](#5.4).

### Host Support Architecture

```mermaid
graph TB
    subgraph "SupportLibrary[Host Support Library Space]"
        Loader["BinaryLoader<br/>src/supportpsx/binloader.cc"]
        PackerImpl["PS1Packer<br/>src/supportpsx/ps1-packer.cc"]
        FFI["Binary FFI<br/>src/supportpsx/binffi.lua"]
    end
    
    subgraph "LuaScripting[Lua Engine Space]"
        LuaBindings["LuaSupportPSX<br/>src/supportpsx/binlua.cc"]
    end
    
    Loader --> FFI
    PackerImpl --> FFI
    FFI --> LuaBindings
```

Sources: [src/supportpsx/binloader.cc:121-155](), [src/supportpsx/ps1-packer.cc:81-170](), [src/supportpsx/binffi.lua:23-56](), [src/supportpsx/binlua.cc:125-132]()

---

