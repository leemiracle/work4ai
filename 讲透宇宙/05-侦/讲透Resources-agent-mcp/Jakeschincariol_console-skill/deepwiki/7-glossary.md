<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/console-skill · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [console-anywhere/reference/guard.md](console-anywhere/reference/guard.md)
- [console-anywhere/reference/targets.md](console-anywhere/reference/targets.md)
- [console-backend/SKILL.md](console-backend/SKILL.md)

</details>



## Purpose and Scope

This page provides technical definitions for PlayStation 2 (PS2) architectural terms, static recompilation concepts, and codebase-specific jargon used throughout the `console-skill` plugin suite. Each entry connects the high-level concept to its concrete representation in the codebase, runtime, or build pipeline.

Sources: `README.md:1-123` [], `console-anywhere/reference/targets.md:1-112` []

---

## Core Architecture and Recompilation Terms

### PS2Recomp
The open-source static recompiler (`ran-j/PS2Recomp`) that translates MIPS R5900 machine code from a PS2 ELF binary into equivalent C++ source files (`register_functions.cpp`, `ps2_recompiled_functions.h`).
- **Code pointers:** `README.md:6-14` []

### ps2EntryRunner
The primary host executable target built by CMake from `ps2xRuntime/src/main.cpp` and recompiled game sources. It initializes the runtime, loads the recompiled function tables, mounts the virtual file system, and executes the game loop.
- **Code pointers:** `console-anywhere/reference/targets.md:10-16` []

### ELF (Executable and Linkable Format)
The binary container format used for PS2 executable programs, including the game's primary boot ELF (located via `SYSTEM.CNF`) and overlay modules.
- **Code pointers:** `README.md:98-100` [], `console-anywhere/reference/guard.md:12-12` []

### IRX (IOP Relocatable Executable)
I/O Processor modules loaded at runtime by the game (e.g., `LIBSD.IRX`, `SDRDRV.IRX`) to handle subsystems like sound, USB, and pad input via RPC communication.
- **Code pointers:** `console-backend/SKILL.md:89-89` []

### EE (Emotion Engine) & IOP (I/O Processor)
The dual-processor architecture of the PS2. The **EE** is the primary 128-bit MIPS R5900 CPU executing game logic (translated to C++ by PS2Recomp). The **IOP** is the secondary 3051 sub-CPU managing legacy I/O and sound (emulated or bridged via `ps2xIOP`).
- **Code pointers:** `README.md:73-73` [], `console-backend/SKILL.md:60-60` []

---

## Runtime, Stubs, and Debugging Jargon

### Syscall Stub & `[Syscall TODO]`
A MIPS kernel system call wrapper. When the recompiled game invokes a syscall number not yet mapped in the runtime dispatcher (`Kernel/Syscalls/Dispatcher.cpp`), the runtime logs `[Syscall TODO]`, returns `0`, and continues execution.
- **Code pointers:** `console-backend/SKILL.md:63-66` [], `console-backend/SKILL.md:86-86` []

### `TODO_NAMED`
A placeholder marker used inside `ps2xRuntime` implementation files (`Kernel/Stubs/*.cpp`) indicating that a named SDK library stub function is declared in `ps2_call_list.h` but lacks a complete functional body.
- **Code pointers:** `console-backend/SKILL.md:47-48` [], `console-backend/SKILL.md:83-83` []

### `codeRegion`
A configuration property in the PS2Recomp TOML configuration that specifies whether a given memory range contains valid executable MIPS instructions (`codeRegion=yes`) or data tables, guiding the recompiler's code discovery phase.
- **Code pointers:** `console-backend/SKILL.md:87-87` []

### `ret0@` (and Triage Stubs)
A temporary override directive used during backend debugging to force an unhandled or crashing function to immediately return `0` (`ret0@`), `1` (`ret1@`), or pass-through arguments (`reta0@`), verifying whether bypassing the function unblocks execution.
- **Code pointers:** `console-backend/SKILL.md:94-97` []

---

## File System, Configuration, and Storage

### `cdRoot`
The directory path containing the extracted contents of the game ISO (e.g., `console/disc`), serving as the virtual `cdrom0:` file system root for file access functions like `sceCdSearchFile`.
- **Code pointers:** `README.md:122-122` [], `console-anywhere/reference/targets.md:14-16` []

### `mc0`
The virtual directory mapped by the runtime to emulate the first PS2 memory card slot (`mc0/`), storing game saves on the host filesystem beside the runner.
- **Code pointers:** `console-anywhere/reference/targets.md:14-16` []

### `SYSTEM.CNF`
The plain-text boot configuration file located at the root of a PS2 disc, parsed by `iso.py` to identify the game's primary boot ELF path and title serial.
- **Code pointers:** `README.md:98-99` []

### `STATE.md`
The persistent port memory file located at `console/STATE.md`, initialized by `/console-reverse` and updated by every skill across sessions to record phase transitions, stub fix lists, and crash history.
- **Code pointers:** `README.md:86-89` []

### Folder Memory Card
An on-disk directory layout emulating a PS2 memory card structure, managed by `memcard.py` to enable save exporting, backups, and cloud synchronization across devices.
- **Code pointers:** `README.md:80-80` []

---

## Assets and Modification Formats

### `pnach`
The PCSX2 patch file format (`.pnach`) containing address/value pairs or assembly hook patches. Used by `/console-mod` to inject cheats, bug fixes, or widescreen enhancements into recompiled builds.
- **Code pointers:** `README.md:110-111` [], `console-anywhere/reference/guard.md:18-18` []

### `TIM2`
Sony's standard texture container file format (.tm2) used across many PS2 titles, parsed and converted by `/console-graphics` texture utility tools.
- **Code pointers:** `README.md:74-74` []

### `VAG`
Sony's compressed ADPCM audio file format used for sound effects and voice clips, decoded and encoded via `vag.py` in `/console-sound`.
- **Code pointers:** `README.md:78-78` []

---

## Distribution, Build, and Safety Jargon

### Guard (`guard`)
The safety validation engine in `targets.py` that inspects staging folders to prevent copyrighted game assets (ISOs, raw ELFs, IRX modules, or `SYSTEM.CNF`) from leaking into packaged distributions.
- **Code pointers:** `console-anywhere/reference/guard.md:3-6` []

### `dist-allow.txt`
A local allow-list file (`console/dist-allow.txt`) containing user-defined exceptions and shell glob patterns to exempt specific non-game assets (such as custom settings `.bin` files or large video intros) from guard rejection.
- **Code pointers:** `console-anywhere/reference/guard.md:30-38` []

### `sse2neon`
A header-only library (`sse2neon.h`) automatically fetched on ARM host architectures (Apple Silicon, ARM Linux, Android, PS Vita) to translate x86 SSE intrinsics into ARM NEON vector instructions at compile time.
- **Code pointers:** `console-anywhere/reference/targets.md:20-21` []

### `doctor` / `plan` / `package`
The primary subcommands of `targets.py` in the `/console-anywhere` skill:
- `doctor`: Diagnoses toolchain prerequisites, SDK versions, and compiler dependencies.
- `plan`: Generates the build strategy and target configuration profile.
- `package`: Stages binaries, runs the data guard, and bundles the player distribution.
- **Code pointers:** `README.md:81-81` []

---

## System Architecture Mapping Diagrams

### Diagram: PS2 Architecture to Code Entity Mapping
```mermaid
graph TD
    PS2ISO["PS2 Disc ISO"] -->|iso.py extract| CD["cdRoot (console/disc)"]
    BootELF["Boot ELF"] -->|PS2Recomp| Recompiled["Recompiled C++ Code"]
    Recompiled --> Runner["ps2EntryRunner"]
    IRXModules["IRX Modules"] -->|ps2xIOP| IOPRuntime["IOP Emulation Layer"]
    Syscalls["EE Syscalls"] -->|Dispatcher.cpp| RuntimeStubs["Kernel Stubs & Handlers"]
    Saves["Game Saves"] -->|mc0/| HostFS["Host File System"]

    subgraph NaturalLanguageSpace
        PS2ISO
        BootELF
        IRXModules
        Syscalls
        Saves
    end

    subgraph CodeEntitySpace
        CD
        Runner
        IOPRuntime
        RuntimeStubs
        HostFS
    end
```
Sources: `README.md:98-122` [], `console-anywhere/reference/targets.md:10-16` [], `console-backend/SKILL.md:46-67` []

### Diagram: Build and Packaging Safety Pipeline
```mermaid
graph TD
    Staging["Staging Build Output"] -->|targets.py package| GuardCheck["guard Validation Engine"]
    GuardCheck -->|Inspects Files| Refusal["Refuse ISO, ELFs, SYSTEM.CNF, game/"]
    GuardCheck -->|Checks Allowlist| AllowList["console/dist-allow.txt"]
    AllowList -->|Exempts User Files| PlayerPkg["Player Package Zip"]

    subgraph NaturalLanguageSpace
        Staging
        PlayerPkg
    end

    subgraph CodeEntitySpace
        GuardCheck
        Refusal
        AllowList
    end
```
Sources: `console-anywhere/reference/guard.md:3-38` [], `README.md:81-81` []