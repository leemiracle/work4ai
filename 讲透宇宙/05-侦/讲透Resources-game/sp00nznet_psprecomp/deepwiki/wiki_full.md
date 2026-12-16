# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [tools/allegrexrecomp/CMakeLists.txt](tools/allegrexrecomp/CMakeLists.txt)
- [tools/allegrexrecomp/emit.h](tools/allegrexrecomp/emit.h)

</details>



`psprecomp` is an open-source toolkit designed for the static recompilation of PlayStation Portable (PSP) games into native executables. Instead of interpreting or JIT-compiling MIPS Allegrex instructions at runtime, `psprecomp` translates PSP binaries ahead of time into readable, standard C code that links against a native runtime library and compiles with any modern C compiler. 

For further details on how to set up the project and build targets, see [Getting Started and Build System](#1.1). For details on executing toolchain commands, see [CLI Usage (allegrexrecomp)](#1.2). For practical steps on getting a game to boot and run, see [Bring-Up Guide](#1.3).

## System Architecture Map

The project is structured into two main components: an offline analysis and code-generation pipeline (`tools/allegrexrecomp`) and a companion runtime library (`src` and `include/psprecomp`) providing CPU context, memory mapping, dispatch tables, VFPU emulation, and High-Level Emulation (HLE) firmware services.

### Diagram: High-Level Architecture Map

```mermaid
graph TD
    subgraph Toolchain ["Static Toolchain (tools/allegrexrecomp/)"]
        Container["Container Peeling & Crypto<br/>container.c / keys.c / kirk.c"] --> Decode["Instruction Decoder<br/>decode.c"]
        Decode --> Analyze["Function Analysis & Discovery<br/>analyze.c"]
        Analyze --> Emit["C Code Emitter<br/>emit.c / emit.h"]
    end

    subgraph Runtime ["Native Runtime (src/ & include/psprecomp/)"]
        CPU["CPU State & Helpers<br/>src/cpu.c"]
        Mem["Memory Map & Auditing<br/>src/mem.c"]
        Dispatch["Dispatch & Tracing<br/>src/dispatch.c"]
        VFPU["VFPU Runtime<br/>src/vfpu.c"]
        HLE["HLE Firmware Layer<br/>src/hle/"]
    end

    Emit --> GeneratedC["Generated C Files<br/>_funcs.h, _funcs_NNN.c"]
    GeneratedC --> Runtime
    Runtime --> HostApp["Native Executable"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [README.md:80-111](), [tools/allegrexrecomp/emit.h:38-42]()

---

## Recompilation and Execution Flow

The transformation pipeline converts a retail PSP disk image or package into a compiled native application through container peeling, cryptographic decryption, MIPS instruction decoding, control-flow graph analysis, and C source emission.

### Diagram: Compilation and Runtime Pipeline

```mermaid
graph LR
    ISO["game.iso"] -->|allegrexrecomp| PBP["EBOOT.BIN / PBP"]
    PBP -->|Decrypt| ELF["PRX / ELF32"]
    ELF -->|allegrexrecomp| CFiles["Generated C Code"]
    CFiles -->|gcc / clang| NativeExe["Native Binary"]
    NativeExe -->|Links to| RuntimeLib["psp_dispatch & HLE"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [README.md:117-130]()

---

## Child Pages Reference

- **[Getting Started and Build System](#1.1)**: Details CMake targets, compilation options such as `PSPRECOMP_REAL_THREADS`, submodule usage, platform linking requirements, and CI workflows.
- **[CLI Usage (allegrexrecomp)](#1.2)**: Covers `allegrexrecomp` command-line options (`info`, `ls`, `extract`, `dis`, `cover`, `funcs`, `emit`, `dump`, `decrypt`) and typical workflows.
- **[Bring-Up Guide](#1.3)**: Explains game bring-up procedures, handling `module_start`, dispatch misses, heap and reentrancy configurations, and stack balance debugging.

Sources: [README.md:1-130]()

---

# Page: Getting Started and Build System

# Getting Started and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/THREADING.md](docs/THREADING.md)
- [tests/test_scheduler.c](tests/test_scheduler.c)

</details>



## Purpose and Scope
This page details the build system, CMake target architecture, configuration options (such as `PSPRECOMP_REAL_THREADS`), submodule usage, platform-specific linking requirements, and the continuous integration (CI) workflow for `psprecomp`. The build setup is designed to produce a core static runtime library (`psprecomp`) with no external runtime dependencies by default, along with the static recompiler toolchain (`allegrexrecomp`).

Sources: `CMakeLists.txt:1-21`, `.github/workflows/ci.yml:1-16`

---

## Core CMake Targets and Submodule Usage
`psprecomp` uses CMake (version 3.16 or higher) and targets C11 standards [`CMakeLists.txt:16-20`]. A game repository typically consumes this repository as a git submodule by declaring subdirectories and linking the host application against the `psprecomp` static library target [`CMakeLists.txt:8-11`]. 

The runtime target aggregates all CPU state management, memory modeling, execution dispatch, high-level emulation (HLE) firmware subsystems, and graphics/audio rendering helpers into a single static archive [`CMakeLists.txt:35-55`].

```mermaid
graph TD
    Root["CMakeLists.txt"] -->|adds target| LibPsp["psprecomp (STATIC LIBRARY)"]
    Root -->|adds subdirectory| Recompiler["tools/allegrexrecomp"]
    Root -->|conditional| Tests["tests/CMakeLists.txt"]
    
    Submodule["Game Submodule"] -->|consumes| Root
    Submodule -->|links target| HostApp["Host Application"]

    LibPsp --> SrcCpu["src/cpu.c"]
    LibPsp --> SrcMem["src/mem.c"]
    LibPsp --> SrcDispatch["src/dispatch.c"]
    LibPsp --> SrcHle["src/hle/hle.c"]
    LibPsp --> SrcThreadMan["src/hle/threadman.c"]
```
*Figure 1: CMake Target and Directory Architecture*

Sources: `CMakeLists.txt:1-91`

---

## Build Options and Threading Configuration
The primary configuration flag for the build system is `PSPRECOMP_REAL_THREADS`, which controls whether guest threads run cooperatively via native host threads or synchronously inline [`CMakeLists.txt:66-70`, `docs/THREADING.md:1-8`].

| Option Name | Default | Description |
| :--- | :--- | :--- |
| `PSPRECOMP_REAL_THREADS` | `OFF` | Enables experimental cooperative host-thread scheduling via `_beginthreadex` or pthreads [`CMakeLists.txt:67`, `docs/THREADING.md:3-31`]. |
| `CMAKE_BUILD_TYPE` | `Release` (recommended) | Optimizes performance for CPU emulation and recompiled translation units [`docs/THREADING.md:13`]. |

Without `PSPRECOMP_REAL_THREADS`, `sceKernelStartThread` evaluates the guest entry point inline, preserving caller registers and returning only after thread termination [`docs/THREADING.md:3-8`]. When enabled, each guest thread is allocated a 16 MiB host stack and managed via cooperative execution handovers [`docs/THREADING.md:24-29`].

Sources: `CMakeLists.txt:66-80`, `docs/THREADING.md:1-45`

---

## Platform-Specific Linking and Dependencies
The build system handles platform-specific libraries conditional on target operating systems and options [`CMakeLists.txt:61-80`]:

- **POSIX / Unix Systems**: Automatically links the math library (`m`) required for VFPU floating-point helpers [`CMakeLists.txt:62-64`]. If `PSPRECOMP_REAL_THREADS` is enabled, it requires and links `Threads::Threads` [`CMakeLists.txt:77-80`].
- **Windows (WIN32)**: Links `xinput9_1_0` to support host window controller input [`CMakeLists.txt:71-73`]. If `PSPRECOMP_REAL_THREADS` is enabled, it links `winmm` to access multimedia timer precision APIs like `timeBeginPeriod` [`CMakeLists.txt:74-76`].
- **Compiler Flags**: MSVC configurations apply `/W3`, `/MP` (multi-processor compilation for the large generated C corpus), and disable secure warning extensions (`_CRT_SECURE_NO_WARNINGS`) [`CMakeLists.txt:22-28`]. Non-MSVC compilers enforce `-Wall -Wextra -Wno-unused-parameter` [`CMakeLists.txt:29-31`].

Sources: `CMakeLists.txt:22-80`

---

## CI Workflow and Testing Pipeline
The continuous integration pipeline is defined in GitHub Actions (`.github/workflows/ci.yml`) and runs across Windows, Ubuntu, and macOS using a build matrix that tests both threading option states (`OFF` and `ON`) [.github/workflows/ci.yml:1-16].

```mermaid
graph TD
    CI["GitHub Actions Workflow"] -->|matrix os| OS["windows-latest / ubuntu-latest / macos-latest"]
    CI -->|matrix real_threads| Threads["OFF / ON"]
    
    OS --> Configure["cmake -S . -B build -DPSPRECOMP_REAL_THREADS=${{matrix.real_threads}}"]
    Configure --> Build["cmake --build build --config Release --parallel"]
    Build --> Test["ctest --test-dir build -C Release --output-on-failure"]
    Test --> Regression["ctest --repeat until-fail:20 -R 'scheduler|thread_'"]
```
*Figure 2: CI Workflow Matrix and Build Execution*

As shown above, the CI pipeline enforces strict separation between configuration, building, and testing phases to ensure stale test artifacts are never executed after a build failure [.github/workflows/ci.yml:17-26]. Additionally, scheduler regressions are stressed by repeating thread tests up to 20 times [.github/workflows/ci.yml:25-26].

Sources: `.github/workflows/ci.yml:1-27`, `docs/THREADING.md:66-77`

---

# Page: CLI Usage (allegrexrecomp)

# CLI Usage (allegrexrecomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tools/allegrexrecomp/main.c](tools/allegrexrecomp/main.c)

</details>



## Purpose and Scope

The `allegrexrecomp` command-line utility serves as the primary static recompilation front-end located in `tools/allegrexrecomp/main.c`. Its core responsibilities include peeling nested PSP container formats (ISO9660, PBP, `~PSP`, `~SCE`), handling cryptographic decryption via KIRK and per-tag key configurations, performing instruction decoding, conducting fixpoint function discovery, and emitting human-readable C translation units.

Sources: [README.md:83-115](), [tools/allegrexrecomp/main.c:1-47]()

---

## Command Reference

The command-line interface accepts various operations designed to step through the container, decryption, and analysis pipeline. 

| Command | Arguments | Description |
| :--- | :--- | :--- |
| `info` | `<file>` | Inspects and displays metadata for any layer of the PSP file stack (ISO, PBP, ~PSP, ELF/PRX) [tools/allegrexrecomp/main.c:30]() |
| `ls` | `<file.iso>` | Lists files and directories within an ISO9660 disc image volume [tools/allegrexrecomp/main.c:31]() |
| `extract` | `<file.iso> <substring> <outdir>` | Extracts matching files from an ISO9660 volume into a host directory [tools/allegrexrecomp/main.c:32]() |
| `dis` | `<file> [start-addr] [count]` | Disassembles Allegrex MIPS32r2 instructions from a binary or ELF [tools/allegrexrecomp/main.c:33]() |
| `cover` | `<file>` | Generates a decode-coverage report over an image or binary [tools/allegrexrecomp/main.c:34]() |
| `funcs` | `<file> [--list]` | Discovers and optionally lists function entry points [tools/allegrexrecomp/main.c:35]() |
| `emit` | `<file> <outdir> [prefix]` | Emits static C translation units for the target module [tools/allegrexrecomp/main.c:36]() |
| `dump` | `<file> <addr>` | Dumps memory or segment structures at a given address [tools/allegrexrecomp/main.c:37]() |
| `decrypt` | `<file> [--keys <path>]` | Decrypts encrypted PRX wrappers (`~PSP`) using KIRK keys [tools/allegrexrecomp/main.c:38]() |
| `kirk1` | `<file> [out] [--keys <path>]` | Performs low-level KIRK crypto operations on specific payloads [tools/allegrexrecomp/main.c:39]() |

Sources: [tools/allegrexrecomp/main.c:26-47]()

---

## Architectural Data Flow and Pipeline

The CLI front-end processes inputs by routing them through distinct subsystem layers. The diagram below maps user-facing CLI commands to their underlying code implementations in `tools/allegrexrecomp/main.c`.

```mermaid
graph TD
    User["User Input"] --> CLI["main() tools/allegrexrecomp/main.c"]
    
    CLI -->|info| Info["print_iso_info / print_pbp_info / print_psp_info"]
    CLI -->|ls / extract| Container["container.c (iso_list / iso_extract)"]
    CLI -->|decrypt / kirk1| Crypto["keys.c & kirk.h"]
    CLI -->|dis / cover| Decoder["decode.c (decode_instruction)"]
    CLI -->|funcs| Analyzer["analyze.c (discover_functions)"]
    CLI -->|emit| Emitter["emit.c (emit_module)"]

    Info --> SFO["PARAM.SFO / sfo_dump"]
    Crypto --> DecryptedELF["Plain ELF32 MIPS PRX"]
    Emitter --> GeneratedC["C Translation Units"]

    subgraph "Code Entity Space"
        CLI
        Info
        Container
        Crypto
        Decoder
        Analyzer
        Emitter
    end
```
Sources: [README.md:120-130](), [tools/allegrexrecomp/main.c:26-166]()

---

## Container Inspection and Peeling (`info`, `ls`, `extract`)

When inspecting files via `allegrexrecomp info <file>`, the tool sniffs the binary structure to determine format hierarchy. 

- **ISO9660 Images**: Parsed to list volume descriptors, scan for `PARAM.SFO` metadata via `sfo_dump`, and locate boot binaries like `EBOOT.BIN` [tools/allegrexrecomp/main.c:51-92]().
- **PBP Containers**: Parsed via `pbp_parse()` to extract segment offsets, sizes, and sniff inner payloads (such as `DATA.PSP`) [tools/allegrexrecomp/main.c:97-131]().
- **Encrypted PRXs (`~PSP`)**: Parsed via `psp_header_parse()` to reveal compression attributes, BSS size, boot entry points, and cryptographic tags [tools/allegrexrecomp/main.c:133-154]().

Sources: [tools/allegrexrecomp/main.c:49-166]()

---

## Typical Recompilation Workflow

A typical bring-up and recompilation session follows a sequential path from distribution media to generated C code:

```mermaid
graph LR
    ISO["DiscImage.iso"] -->|ls / extract| Eboot["EBOOT.PBP"]
    Eboot -->|info / extract| DataPSP["DATA.PSP (~PSP)"]
    DataPSP -->|decrypt --keys| PRX["Plain ELF/PRX"]
    PRX -->|funcs| Analysis["Fixpoint Discovery"]
    Analysis -->|emit| CCode["Generated C Code"]

    subgraph "Pipeline Phases"
        ISO
        Eboot
        DataPSP
        PRX
        Analysis
        CCode
    end
```

1. **Discovery**: Run `allegrexrecomp ls game.iso` to inspect the directory layout and locate the primary executable.
2. **Extraction**: Use `allegrexrecomp extract game.iso EBOOT.BIN .` to pull the container locally.
3. **Identification**: Run `allegrexrecomp info EBOOT.BIN` to verify the module name, segments, and encryption tag.
4.  **Decryption**: Supply key material (via `--keys`, environment variables, or default paths) to execute `allegrexrecomp decrypt EBOOT.BIN` yielding an unencrypted ELF/PRX [README.md:44-45](), [tools/allegrexrecomp/main.c:38]().
5. **Analysis & Emission**: Run `allegrexrecomp emit EBOOT.BIN output/` to invoke the static analyzer and code generator (`emit.c`), producing registration tables, import stubs, and function translation units [README.md:84-90]().

Sources: [README.md:40-45](), [README.md:84-90](), [README.md:120-130](), [tools/allegrexrecomp/main.c:26-47]()

---

# Page: Bring-Up Guide

# Bring-Up Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BRINGUP.md](docs/BRINGUP.md)
- [src/ctors.c](src/ctors.c)

</details>



## Purpose and Scope
This page details the technical process of bringing a recompiled PSP game binary up to functional execution within the `psprecomp` runtime environment. It covers the sequential phases of execution initialization, resolving module entry points (`module_start`), discovering executable code outside standard text sections (such as static constructors), diagnosing dispatch misses, handling `newlib` reent structures, and debugging stack balance or control flow deviations.

---

## 1. Initial Execution and Module Entry

When a recompiled PSP binary begins execution, the host environment must establish the correct register context, memory maps, and global pointer (`$gp`) before transferring control to the module's entry points. Recompiled modules often rely on runtime initialization routines that execute prior to `main`.

A common initial obstacle during bring-up is the absence of explicit module registration within the runtime's internal bookkeeping, which manifests during library calls that query module state (such as Newlib's thread-reent lookups). While setting up `$gp` from the module info structure ensures that global variables are correctly addressed, initial execution demands proper handling of static constructors that reside outside the standard `.text` section.

Sources: `docs/BRINGUP.md`

---

## 2. Dispatch Misses and Static Constructors (`src/ctors.c`)

When execution reaches uninitialized global objects or unrouted function pointers, the runtime emits a **dispatch miss** indicating that a target address was not found in the recompiled function translation tables. Investigations into titles like *Lumberjack* reveal that these misses are frequently caused by static constructors residing within `.data` or read-only data sections rather than `.text`, meaning the static analyzer never emitted code for them.

The runtime solves this via the constructor scanner and runner implemented in `src/ctors.c`.

```mermaid
graph TD
    Start[""ModuleLoad""] --> Scan[""psp_ctors_find""]
    Scan --> Read[""psp_read32""]
    Read --> Check{""IsValidCodeAddr?""}
    Check -->|Yes| Accumulate[""IncrementCount""]
    Check -->|No| Terminate[""EndTableScan""]
    Terminate --> Run[""psp_ctors_run""]
    Run --> Call[""psp_call_from_host""]

    sub:Sources[Sources: src/ctors.c, docs/BRINGUP.md]
```
*Diagram 1: Constructor Discovery and Execution Flow (`psp_ctors_find`, `psp_ctors_run`)*

Sources: `src/ctors.c`, `docs/BRINGUP.md`

### Constructor Scan and Execution Implementation
The function `psp_ctors_find` searches a specified memory range for null-terminated arrays of function pointers, validating that each entry points to a valid code address:
```c
int psp_ctors_find(uint32_t lo, uint32_t hi, uint32_t code_lo, uint32_t code_hi,
                   uint32_t *out_addr, int *out_count);
```
* `[src/ctors.c:48-74]()`: Iterates through potential tables, verifying null-termination and address bounds within the code segment.
* `[src/ctors.c:76-90]()`: Executes discovered constructors sequentially via `psp_call_from_host` with cleared return address registers (`PSP_REG_RA`).

Sources: `src/ctors.c`

---

## 3. Heap, Reent, and Newlib Integration

During early bring-up, runtime log outputs may display messages such as `libc:_getmodreent: no reent structure`. Analysis shows this message is produced when Newlib's internal module lookup walks its internal registry and fails to match the currently executing module ID.

```
libc:_getmodreent: no reent structure     <- the game's own libc, via sceKernelPrintf
dispatch miss: 0xFC2027BD not recompiled
```

Key findings regarding this subsystem include:
* **Benign Warnings:** The `_getmodreent` routine falls back to a global reent structure (`0x003AC840`) when local registration fails `[docs/BRINGUP.md:68-76]()`.
* **Subsequent Failures:** The warning message is printed *before* downstream failures occur, making it a temporal coincidence rather than the root cause of dispatch misses `[docs/BRINGUP.md:30-31]()`.
* **Loader Gap:** Proper integration requires registering the module ID with the runtime's internal module manager so that thread-local storage and reent mappings succeed without invoking fallbacks.

Sources: `docs/BRINGUP.md`

---

## 4. Stack Balance and Control Flow Debugging

When execution derails into wild pointer jumps or unaligned memory reads, standard dispatch miss logs only report the bad target address, omitting the identity of the calling function. 

```mermaid
graph TD
    CPU[""psp_cpu""] --> Disp[""psp_dispatch""]
    Disp --> MissHandler[""DispatchMissHandler""]
    MissHandler --> Trace{""PSPRECOMP_TRACE Enabled?""}
    Trace -->|Yes| LogCaller[""Log Caller & Register State""]
    Trace -->|No| Abort[""Log Target Address Only""]

    sub:Sources[Sources: docs/BRINGUP.md]
```
*Diagram 2: Dispatch Miss Trace and Caller Identification Flow (`psp_dispatch`)*

Sources: `docs/BRINGUP.md`

### Debugging Instruments
1. **Trace Build (`PSPRECOMP_TRACE`):** Recompiling or running with trace instrumentation enabled logs function entry points and caller context, allowing developers to trace the exact execution path leading to a dispatch miss `[docs/BRINGUP.md:86-88]()`.
2. **Stack Discipline:** Ensure that host-target calling conventions preserve stack pointers and that generated shadow stacks or return address registers do not drift across module boundaries.

Sources: `docs/BRINGUP.md`

---

# Page: Recompiler Toolchain

# Recompiler Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CONTAINERS.md](docs/CONTAINERS.md)
- [docs/ORACLE.md](docs/ORACLE.md)
- [docs/RECOMPILER.md](docs/RECOMPILER.md)
- [tools/allegrexrecomp/main.c](tools/allegrexrecomp/main.c)

</details>



The purpose of this section is to provide an overview of the static analysis and recompilation pipeline located in `tools/allegrexrecomp/`. The toolkit ingests PSP distribution formats (such as disc images, containers, and encrypted PRX modules), unwraps them, decodes Allegrex MIPS instructions, discovers function boundaries, and emits human-readable C source code. 

For detailed technical specifications, consult the respective child pages linked below.

```
Title: "Static Pipeline Overview"
graph TD
    A["ContainerInput"] -->|iso_list / pbp_parse / psp_header_parse| B["ContainerPeeling"]
    B -->|elf_parse / psp_decrypt| C["InstructionDecoder"]
    C -->|a_decode / a_insn| D["FunctionAnalysis"]
    D -->|a_analyze / a_analysis| E["CCodeEmitter"]
    E -->|a_emit / psp_func_NNN| F["GeneratedCSource"]
```
Sources: [tools/allegrexrecomp/main.c:1-47](), [docs/RECOMPILER.md:1-35](), [docs/CONTAINERS.md:1-25]()

---

## 2.1 Container Peeling and Decryption

Retail PSP software is distributed across nested packaging layers, ranging from ISO9660 disc images and PBP application bundles to `~SCE` shims, `~PSP` encrypted module headers, and final ELF32 PRX binaries. The front-end toolchain handles format identification, traversal, and cryptographic peeling before any disassembly or recompilation can occur.

Key routines inspect headers like `PARAM.SFO` for metadata, parse `PT_LOAD` segments, and apply KIRK cryptographic routines using user-supplied keys to expose the raw MIPS executable payload.

For details, see [Container Peeling and Decryption](#2.1).

Sources: [tools/allegrexrecomp/main.c:50-166](), [docs/CONTAINERS.md:1-120]()

---

## 2.2 Instruction Decoder

At the core of the toolchain is `a_decode()`, a centralized instruction decoder defined in `tools/allegrexrecomp/decode.c` that parses Allegrex MIPS32r2, COP1 (FPU), and COP2 (VFPU) bit patterns. Shared across the disassembler, analyzer, code emitter, and interpreter oracle, the decoder yields a unified `a_insn` structure laden with control-flow and analysis flags (`is_branch`, `is_jump`, `is_call`, `is_indirect`, `is_return`, `is_likely`, and `has_delay_slot`).

Coverage reports (`allegrexrecomp cover`) analyze module decoding rates, validating both decoder completeness and successful container decryption via opcode frequency distributions.

For details, see [Instruction Decoder](#2.2).

Sources: [docs/RECOMPILER.md:5-65](), [docs/ARCHITECTURE.md:26-64]()

---

## 2.3 Function Discovery and Analysis

Because PSP binaries lack complete symbol tables, the toolkit must autonomously delineate function boundaries and basic blocks within raw `.text` segments. It does so through fixpoint discovery mechanisms—harvesting target pointers from symbol export tables, relocation entries, direct `jal` references, and scanning for `lui`/`addiu` register loading patterns.

The resulting topological maps populate internal `a_analysis` structures, categorizing instruction blocks, conditional branch targets, and jump table destinations.

For details, see [Function Discovery and Analysis](#2.3).

Sources: [docs/RECOMPILER.md:7-35]()

---

## 2.4 C Code Emitter

The final stage of the static pipeline is the C code emitter (`a_emit`), which translates discovered function routines into C translation units. Each routine is mapped to a C function (`psp_func_<addr>`), annotating every statement with its original disassembly address and opcode comments for developer legibility.

This section encompasses control-flow lowering, complex branch delay-slot management (including hoisted and duplicated slot semantics), interior label thunks, shadow stack tracking, and the modular file layout (`_funcs.h`, `_funcs_NNN.c`, `_imports.c`, and `_register.c`) optimized via incremental disk writes (`files_differ`).

For details, see [C Code Emitter](#2.4), [Control Flow, Delay Slots and Labels](#2.4.1), and [Generated Output Layout](#2.4.2).

Sources: [docs/RECOMPILER.md:67-127]()

---

```
Title: "Code Entity Architecture for Toolchain"
graph TD
    subgraph "CLI Frontend"
        Main[tools/allegrexrecomp/main.c]
    end
    subgraph "Core Tool Modules"
        Container[container.h]
        Decode[decode.h]
        Analyze[analyze.h]
        Emit[emit.h]
        Crypto[crypto/kirk.h]
    end
    Main --> Container
    Main --> Decode
    Main --> Analyze
    Main --> Emit
    Main --> Crypto
    Container --> Decode
    Decode --> Analyze
    Analyze --> Emit
```
Sources: [tools/allegrexrecomp/main.c:13-19]()

---

# Page: Container Peeling and Decryption

# Container Peeling and Decryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DECRYPT.md](docs/DECRYPT.md)
- [docs/psp_keys.example.txt](docs/psp_keys.example.txt)
- [tests/test_container.c](tests/test_container.c)
- [tools/allegrexrecomp/container.c](tools/allegrexrecomp/container.c)
- [tools/allegrexrecomp/container.h](tools/allegrexrecomp/container.h)
- [tools/allegrexrecomp/crypto/kirk.c](tools/allegrexrecomp/crypto/kirk.c)
- [tools/allegrexrecomp/keys.c](tools/allegrexrecomp/keys.c)

</details>



## Purpose and Scope

This page documents the static container peeling and cryptographic decryption pipeline implemented in `tools/allegrexrecomp/`. On a retail PlayStation Portable (PSP) disc or PSN download, executable code is nested inside multiple layers of container formats, compression, and cryptographic wrapping (`.iso`, `PBP`, `~PSP`, `~SCE`, and `ELF-PRX`). The container subsystem is responsible for sniffing file formats, traversing ISO9660 directory trees, parsing `PARAM.SFO` metadata, reading PBP segment layouts, parsing `~PSP` headers, decoding `ELF32` segment and section headers, and performing authenticated decryption via the KIRK cryptographic engine (AES-CBC and AES-CMAC).

Sources: `tools/allegrexrecomp/container.h:1-16]`, `docs/DECRYPT.md:1-22]()`

---

## Container Formats and Sniffing

To identify and unwrap input files, the toolchain uses a format sniffer function `psp_sniff()` defined in `tools/allegrexrecomp/container.c:19-31`. This function inspects the first 16 bytes of a buffer to determine the container type (`psp_format`), returning one of `FMT_ELF`, `FMT_PSP`, `FMT_SCE`, `FMT_PBP`, or `FMT_ISO9660` [tools/allegrexrecomp/container.h:27-34]().

Files are loaded into memory as contiguous blobs using `psp_blob_read()` and released via `psp_blob_free()` [tools/allegrexrecomp/container.c:46-66]().

```mermaid
graph TD
    InputData["Input Buffer or File"] --> Sniff["psp_sniff(data, len)"]
    Sniff -->|"\x7fELF"| ELF["FMT_ELF"]
    Sniff -->|"\~PSP"| PSP["FMT_PSP"]
    Sniff -->|"\~SCE"| SCE["FMT_SCE"]
    Sniff -->|"\0PBP"| PBP["FMT_PBP"]
    Sniff -->|"Sector 16 CD001"| ISO["FMT_ISO9660"]
    Sniff -->|Other| Unk["FMT_UNKNOWN"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Container format sniffing data flow via `psp_sniff`.*

Sources: `tools/allegrexrecomp/container.c:19-66]`, `tools/allegrexrecomp/container.h:27-48]()`

---

## ISO9660 Disc Images and PARAM.SFO

Disc images are parsed without requiring external mounting libraries. The primary volume descriptor (PVD) is located at sector 16 (`16 * ISO_SECTOR`), where the magic string `"CD001"` is verified [tools/allegrexrecomp/container.c:134-139]().

- `iso_list()` reads the root directory record from offset 156 of the PVD and invokes `iso_walk()` recursively up to a maximum depth of 8 to enumerate file entries (`iso_entry`) [tools/allegrexrecomp/container.c:70-148]().
- `iso_extract()` extracts individual file extents by seeking to the Logical Block Address (`lba`) and streaming data chunks [tools/allegrexrecomp/container.c:150-166]().
- `sfo_dump()` parses `PARAM.SFO` files (identifying them by the `"\0PSF"` magic header) to dump metadata keys such as `DISC_ID`, `TITLE`, and `PSP_SYSTEM_VER` [tools/allegrexrecomp/container.c:170-189]().

Sources: `tools/allegrexrecomp/container.c:70-189]`, `tools/allegrexrecomp/container.h:50-73]()`

---

## PBP Containers and ~PSP Headers

### PBP Containers
A PBP container (`\0PBP`) bundles up to 8 fixed segments (such as `PARAM.SFO`, icons, and `DATA.PSP`) [tools/allegrexrecomp/container.h:76-87](). Segment sizes are derived implicitly from the difference between adjacent entries in the offset table [tests/test_container.c:56-77]().

### ~PSP Headers
The `~PSP` wrapper encapsulates encrypted PRX modules. `psp_header_parse()` parses the `PSP_HEADER_SIZE` (`0x150`) byte header to extract module attributes, segment addresses, sizes, and cryptographic metadata [tools/allegrexrecomp/container.h:90-110]().

Crucially, the key tag that selects the KIRK key set resides at offset **`0xD0`**, rather than `0x130` (which falls inside encrypted payload data and yields noisy per-file pseudo-tags) [docs/DECRYPT.md:38-53](), [tests/test_container.c:101-104]().

Sources: `tools/allegrexrecomp/container.h:74-111]`, `docs/DECRYPT.md:23-59]`, `tests/test_container.c:56-122]()`

---

## ELF32 / PRX Parsing and Relocation Seeding

`elf_parse()` reads standard ELF32 headers with `e_type` set to `ET_PSP_PRX` (`0xFFA0`) [tools/allegrexrecomp/container.h:114-152](). 

- **Code Extents**: PSP PRXs typically contain a single `PT_LOAD` segment marked `PF_R | PF_X` covering the entire file. When section headers are present, `elf_parse()` prefers the `.text` section extent to avoid decoding raw data regions [tools/allegrexrecomp/container.h:134-139]().
- **Pointer Seeds**: `psp_collect_pointer_seeds()` inspects `R_MIPS_32` relocations to discover valid instruction-aligned function pointers stored in data sections (such as jump tables, vtables, and thread entry points) [tools/allegrexrecomp/container.h:165-177]().

Sources: `tools/allegrexrecomp/container.h:112-180]`, `tests/test_container.c:124-161]()`

---

## KIRK Crypto Engine and Decryption

Retail PSP executable modules are encrypted via the hardware KIRK crypto engine. The primary operation used for game modules is **CMD1** (decrypt-and-verify), implemented in `tools/allegrexrecomp/crypto/kirk.c` [docs/DECRYPT.md:60-103]().

### KIRK CMD1 Decryption Flow
1. **Key Unwrapping**: Decrypts header bytes `0x00`–`0x1F` using AES-CBC under the `kirk1_key` (with a zero IV) to extract the 16-byte body AES key and the 16-byte CMAC key [tools/allegrexrecomp/crypto/kirk.c:74-87]().
2. **Header CMAC Verification**: Computes AES-CMAC over the 0x30-byte metadata block at offset `0x60` and compares it against the stored MAC at `0x20` [tools/allegrexrecomp/crypto/kirk.c:92-94]().
3. **Data CMAC Verification**: Computes AES-CMAC over the metadata, padding, and ciphertext body (authenticated *before* decryption) and compares it against the MAC at `0x30` [tools/allegrexrecomp/crypto/kirk.c:96-100]().
4. **Body Decryption**: Decrypts the body payload in place using AES-CBC with a zero IV [tools/allegrexrecomp/crypto/kirk.c:105-108]().

```mermaid
graph TD
    Blob["Encrypted ~PSP Blob"] --> Peek["kirk_cmd1_decrypt()"]
    Peek --> Unw["AES-CBC Decrypt Header 0x00-0x1F\n(kirk1_key, IV=0)"]
    Unw --> ExtKeys["Extract body_key & cmac_key"]
    ExtKeys --> HdrCMAC["AES-CMAC Metadata Block at 0x60\nCompare with 0x20"]
    HdrCMAC -->|Mismatch| ErrHdr["KIRK_ERR_HEADER_CMAC"]
    HdrCMAC -->|Match| DataCMAC["AES-CMAC Metadata+Padding+Ciphertext\nCompare with 0x30"]
    DataCMAC -->|Mismatch| ErrData["KIRK_ERR_DATA_CMAC"]
    DataCMAC -->|Match| BodyDec["AES-CBC Decrypt Body Payload\n(body_key, IV=0)"]
    BodyDec --> Success["Decrypted ELF / PRX Buffer"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: KIRK CMD1 decryption pipeline showing `kirk_cmd1_decrypt` steps.*

Sources: `tools/allegrexrecomp/crypto/kirk.c:42-113]`, `docs/DECRYPT.md:60-103]()`

---

## External Key Files

No proprietary cryptographic key material is distributed with the toolkit [docs/psp_keys.example.txt:1-10](). Keys are loaded at runtime through `keys_load()` which searches paths in the following precedence order [tools/allegrexrecomp/keys.c:105-114]():
1. Explicit path passed via command-line arguments (`--keys <path>`)
2. Environment variable `PSPRECOMP_KEYS`
3. Default fallback path: `keys/psp_keys.txt`

Key files utilize a simple `name = hex` configuration syntax supporting whitespace and separator normalization [tools/allegrexrecomp/keys.c:28-46](), [docs/psp_keys.example.txt:11-15]():

```ini
# KIRK command 1 header key (16 bytes)
kirk1 = 00000000000000000000000000000000

# Per-tag PRX keys (tagged by 32-bit tag at offset 0xD0)
# prx.C0CB167C = ...
```

Sources: `tools/allegrexrecomp/keys.c:1-147]`, `docs/psp_keys.example.txt:1-51]()`

---

# Page: Instruction Decoder

# Instruction Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_decode.c](tests/test_decode.c)
- [tools/allegrexrecomp/decode.c](tools/allegrexrecomp/decode.c)
- [tools/allegrexrecomp/decode.h](tools/allegrexrecomp/decode.h)

</details>



The instruction decoder is the foundational parsing engine for `tools/allegrexrecomp`. Its purpose is to decode raw 32-bit little-endian binary streams into structured semantic representations (`a_insn`) covering the Sony PSP's custom Allegrex CPU (MIPS32r2 minus 64-bit integer operations plus proprietary vector/scalar extensions), Coprocessor 0 (COP0), Coprocessor 1 (COP1 / FPU), and the Vector Floating-Point Unit (VFPU / COP2). 

This parser is shared uniformly across the disassembler, function discovery analyzer, C code emitter, and runtime interpretation bring-up oracle to ensure absolute semantic consistency.

Sources: `[tools/allegrexrecomp/decode.h:1-17]()`, `[tests/test_decode.c:1-10]()`

---

## Decoding Pipeline & Data Flow

Every consumer of raw game instructions in `allegrexrecomp` passes through `a_decode()`, populating an `a_insn` instance that abstracts away raw bit-shifting, sign-extension rules, and instruction classification flags.

```mermaid
%% Instruction Decoding Data Flow
graph TD
    RawStream["Raw Binary Stream"] --> A_Decode["a_decode(word, addr, out)"]
    A_Decode --> Macros["Field Extraction Macros (OPCODE, RS_F, IMM16, etc.)"]
    Macros --> Tables["OPINFO Table & Opcode Dispatch"]
    Tables --> InsnStruct["a_insn Struct Representation"]
    InsnStruct --> Emitter["C Code Emitter (a_emit)"]
    InsnStruct --> Analyzer["Function Discovery Analyzer"]
    InsnStruct --> Disassembler["CLI Disassembler"]
    InsnStruct --> Oracle["Bring-Up Interpreter"]
```

Sources: `[tools/allegrexrecomp/decode.c:1-165](), [tools/allegrexrecomp/decode.h:1-161]()`

---

## Instruction Structure and Field Extraction

The decoder extracts instruction bitfields using standard macro definitions. Integer and VFPU fields share register layouts, requiring specialised extraction macros for 7-bit VFPU registers and non-adjacent vector size bitfields.

### Field Extraction Macros

The extraction macros handle core integer fields, immediates, and overlapping VFPU register files `[tools/allegrexrecomp/decode.c:10-27]()`:

```c
#define OPCODE(w)  ((w) >> 26)
#define RS_F(w)    (((w) >> 21) & 0x1F)
#define RT_F(w)    (((w) >> 16) & 0x1F)
#define RD_F(w)    (((w) >> 11) & 0x1F)
#define SA_F(w)    (((w) >>  6) & 0x1F)
#define FUNCT(w)   ((w) & 0x3F)
#define IMM16(w)   ((w) & 0xFFFF)
#define SIMM16(w)  ((int32_t)(int16_t)((w) & 0xFFFF))
#define IMM26(w)   ((w) & 0x03FFFFFF)

/* VFPU register fields (7-bit, overlapping integer fields) */
#define VD_F(w)    ((w) & 0x7F)
#define VS_F(w)    (((w) >> 8) & 0x7F)
#define VT_F(w)    (((w) >> 16) & 0x7F)
#define VSIZE(w)   (((((w) >> 7) & 1) | (((w) >> 14) & 2)) + 1)
```

### The `a_insn` Semantic Record

Decoded instructions populate the `a_insn` structure, tracking decoded operands alongside bitfield-derived metadata and control-flow flags `[tools/allegrexrecomp/decode.h:122-150]()`:

* `raw`: The original 32-bit instruction word.
* `addr`: Memory address where the instruction resides.
* `op`: Enumerated instruction opcode (`a_op`).
* `fmt`: Operand formatting category (`a_fmt`).
* `rs`, `rt`, `rd`, `sa`: Standard MIPS integer register indices and shift amount.
* `imm`: Sign- or zero-extended immediate value (depending on instruction semantics).
* `target`: Absolute jump/branch target computed from PC and instruction offsets.
* `fs`, `ft`, `fd`: COP1 single-precision floating-point registers.
* `vs`, `vt`, `vd`, `vsize`: VFPU 7-bit vector registers and vector lane sizing (1 to 4).
* **Control Flow Bitfields**: `has_target`, `is_branch`, `is_jump`, `is_call`, `is_indirect`, `is_return`, `is_likely`, `has_delay_slot`, `ends_block`, `is_get_pc`.

Sources: `[tools/allegrexrecomp/decode.c:8-27](), [tools/allegrexrecomp/decode.h:122-150]()`

---

## Allegrex MIPS32r2 Extensions & COP1/VFPU

Sony's Allegrex CPU deviates from standard MIPS32r2 specifications. A generic MIPS decoder will misinterpret these opcodes. The decoder maps these explicitly within `OPINFO` tables and dispatch logic `[tools/allegrexrecomp/decode.h:10-17]()`:

1. **CLZ / CLO**: Relocated to `SPECIAL` function codes `0x16` and `0x17` (rather than standard MIPS32 `SPECIAL2`) `[tools/allegrexrecomp/decode.h:11]()`.
2. **MAX / MIN**: Allegrex-specific arithmetic instructions mapped at `SPECIAL` `0x2C` and `0x2D` `[tools/allegrexrecomp/decode.h:12]()`.
3. **MADD / MADDU / MSUB / MSUBU**: Situated under `SPECIAL` opcodes `0x1C`, `0x1D`, `0x2E`, and `0x2F` `[tools/allegrexrecomp/decode.h:13]().
4. **Bit Manipulation (BSHFL)**: Includes `BITREV` and `WSBW` inside the `SPECIAL3` instruction group `[tools/allegrexrecomp/decode.h:14]()`.
5. **VFPU Integration**: Occupies Coprocessor 2 (`COP2`) with dedicated opcodes (`0x18`, `0x19`, `0x1B`, `0x1C`) and vector load/store instructions (`lv.s`, `lv.q`, `sv.s`, `sv.q`) `[tools/allegrexrecomp/decode.h:15-16]()`.

```mermaid
%% Component Architecture Space
graph LR
    SubDecode["decode.c"] -->|Uses opinfo map| OpInfoStruct["a_opinfo Array"]
    SubDecode -->|Decodes MIPS32r2| CoreMips["Core Integer & ALU"]
    SubDecode -->|Decodes Allegrex| AllegrexExt["CLZ, CLO, MAX, MIN, BSHFL"]
    SubDecode -->|Decodes Coprocessor| CopUnits["COP0, COP1 (FPU), VFPU (COP2)"]
    SubDecode -->|Validates via| TestSuite["tests/test_decode.c"]
```

Sources: `[tools/allegrexrecomp/decode.c:34-165](), [tools/allegrexrecomp/decode.h:10-107](), [tests/test_decode.c:128-150]()`

---

## Control Flow, Branch Targets, and Delay Slots

MIPS architectures execute the instruction immediately following a branch or jump (the delay slot) before control transfers to the target. The decoder computes absolute target addresses and flags control-flow properties during parsing.

### Branch Target Arithmetic

Conditional branches compute targets relative to the instruction following the delay slot:
$$\text{Target} = (\text{PC} + 4) + (\text{offset} \ll 2)$$

Jumps (`j`, `jal`) merge the upper 4 bits of the delay slot address with the 26-bit immediate shifted left by 2:
$$\text{Target} = (\text{PC} + 4 \& 0xF0000000) \mid (\text{imm26} \ll 2)$$

### Special Control Flow Recognition
* **Return Detection**: `jr $ra` is specifically flagged (`is_return = 1`), serving as the primary heuristic for function boundary discovery `[tools/allegrexrecomp/decode.h:27-29]()`.
* **Get-PC Idiom**: `jal .+8` does not execute a subroutine call; instead, it captures the current program counter into `$ra` `[tests/test_decode.c:109-111]()`.
* **Likely Branches (`*L`)**: Conditional likely branches (`beql`, `bnel`, `beql`, etc.) nullify their delay slot if the branch is not taken, requiring explicit handling by the code emitter `[tools/allegrexrecomp/decode.h:146]()`.

Sources: `[tools/allegrexrecomp/decode.h:140-150](), [tests/test_decode.c:82-126]()`

---

## VFPU Decoding & Prefixes

The Vector Floating-Point Unit utilizes prefix instructions (`vpfxs`, `pfxt`, `pfxs`) to modify matrix and vector operands for the immediately following instruction. 

* **Prefix State**: The decoder identifies `A_VPFXS`, `A_VPFXT`, and `A_VPFXD` to ensure instruction sequences that modify matrix access order, transpose flags, or absolute/negative modifier bits are parsed correctly `[tools/allegrexrecomp/decode.h:86-90]()`.
* **Vector Sizing**: Sizing metadata (`vsize` 1 through 4) handles scalar (`.s`), pair (`.p`), triple (`.t`), and quad (`.q`) matrix row operations `[tools/allegrexrecomp/decode.h:136]()`.
* **Unknown / Unimplemented VFPU**: Unrecognized VFPU bit patterns decode as `A_VFPU_UNKNOWN` or `A_VIIM`/`A_VFIM`, triggering hard compilation errors rather than silent data corruption `[tools/allegrexrecomp/decode.h:103-107]()`.

Sources: `[tools/allegrexrecomp/decode.h:77-107]()`

---

## Testing and Coverage Reporting

Decoder accuracy is validated by a dedicated test suite (`tests/test_decode.c`) containing hand-crafted instruction encodings mapped directly from the Allegrex manuals—operating independently of game discs or ROM images `[tests/test_decode.c:1-9]()`. 

Furthermore, `a_decode()` returns an integer status (`1` for a recognized instruction, `0` for `A_INVALID`), allowing audit tools (such as the `cover` CLI command) to compute complete decoding coverage across entire binary translation units `[tools/allegrexrecomp/decode.h:152-155]()`.

Sources: `[tools/allegrexrecomp/decode.h:152-155](), [tests/test_decode.c:1-40]()`

---

# Page: Function Discovery and Analysis

# Function Discovery and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/allegrexrecomp/analyze.c](tools/allegrexrecomp/analyze.c)
- [tools/allegrexrecomp/analyze.h](tools/allegrexrecomp/analyze.h)

</details>



## Purpose and Scope

The purpose of `tools/allegrexrecomp/analyze.c` and `tools/allegrexrecomp/analyze.h` is to recover function boundaries, control flow graphs, call targets, and memory ownership from stripped or unannotated PSP binaries (such as PRX modules and executables). Because compiled binaries do not retain explicit symbol tables or function ranges post-stripping, `psprecomp` employs a fixpoint discovery engine based on recursive descent, export tables, relocation records, linear `jal` scanning, and `lui`/`addiu` pointer heuristics.

Sources: `tools/allegrexrecomp/analyze.h:1-25` [tools/allegrexrecomp/analyze.h:1-25](), `tools/allegrexrecomp/analyze.c:1-3` [tools/allegrexrecomp/analyze.c:1-3]()

---

## Core Data Structures

The analysis subsystem maintains global state within the `a_analysis` structure and captures per-function metadata in `a_func`. 

### The `a_analysis` and `a_func` Types

- `a_func` (`[tools/allegrexrecomp/analyze.h:36-47]()`): Records a single discovered function. It tracks `addr` (entry point), `start` and `end` (the minimum and maximum addresses touched, which may extend below the entry), `insns` (instruction count), and bitflags (`has_return`, `has_indirect`, `has_vfpu`).
- `a_analysis` (`[tools/allegrexrecomp/analyze.h:49-121]()`): Manages the whole analysis session. It holds input code pointers (`code`, `base`, `size`), import thunk tracking (`stub_addr`, `stub_size`), heuristics options (`scan_calls`, `scan_base`, `scan_size`), the full module `image`, and output collections (`funcs`, `imports`, `indirects`, `owner`).
- `owner`: An array mapping every instruction word in the module to its owning function entry address, or `A_NO_OWNER` (`0xFFFFFFFFu`) (`[tools/allegrexrecomp/analyze.h:114-123]()`). This is critical because decompiled basic blocks may be laid out out-of-order in generated C code.

```mermaid
title "Analysis Structures Data Flow"
graph TD
    subcode["a_analysis"] --> code_in["const uint8_t *code"]
    subcode --> owner_arr["uint32_t *owner"]
    subcode --> func_list["a_func *funcs"]
    subcode --> import_list["uint32_t *imports"]
    
    func_list --> afunc1["a_func {addr, start, end, insns}"]
    owner_arr --> word_ownership["Maps word index -> Function Entry or A_NO_OWNER"]
```
Sources: `tools/allegrexrecomp/analyze.h:36-123` [tools/allegrexrecomp/analyze.h:36-123]()

---

## Fixpoint Discovery Signals and Workflow

To avoid the false positives associated with linear prologue scanning (which often mistakes data bytes for function frames), `psprecomp` uses recursive descent driven by high-confidence control flow signals.

### Discovery Signals
1. **Direct Calls (`jal <target>`)**: The strongest signal. Any target of a jump-and-link instruction is marked as a function entry.
2. **Returns (`jr $ra`)**: Signals the end of a function block. The decoder (`a_decode`) explicitly differentiates return instructions from computed jumps (`jr $rN`).
3. **Seeds**: Initial entry points derived from the module header, export tables, and relocation entries.
4. **`jal` Harvesting**: A linear scan over `.text` to harvest `jal` targets that are not reachable via normal control flow (e.g., functions referenced only via function pointers passed to HLE thread creation routines) (`[tools/allegrexrecomp/analyze.h:56-84]()`).
5. **Data Pointer Scanning**: For statically linked binaries (`ET_EXEC`) lacking relocation tables, `a_scan_data_pointers()` scans raw regions for values that align with code addresses and decode successfully (`[tools/allegrexrecomp/analyze.h:130-150]()`).

```mermaid
title "Discovery Workflow to Code Entities"
graph TD
    A[Module Seeds & Exports] --> B[a_discover]
    C[Linear jal Scan] --> B
    D[Data Pointer Scan] --> B
    B --> E[walk_ctx Initialization]
    E --> F[trace_function]
    F --> G[a_decode]
    F --> H[Note Call Targets]
    H --> I[Populate a_func & owner Array]
```
Sources: `tools/allegrexrecomp/analyze.h:1-25` [tools/allegrexrecomp/analyze.h:1-25](), `tools/allegrexrecomp/analyze.c:57-93` [tools/allegrexrecomp/analyze.c:57-93]()

---

## Recursive Descent and Trace Engine

The core tracing logic resides in `trace_function()` and its helper context `walk_ctx` (`[tools/allegrexrecomp/analyze.c:57-173]()`).

### Implementation Details

- **Word-Level Bookkeeping**: `walk_ctx` maintains a `seen` bitmap (`SEEN_CODE`, `SEEN_ENTRY`) (`[tools/allegrexrecomp/analyze.c:32-35](), [tools/allegrexrecomp/analyze.c:57-76]()`) to prevent redundant walks over shared basic blocks.
- **Tail Call vs. Local Jump Detection**: When the walker encounters an address already designated as a known entry (`is_known_entry`), it terminates the current function trace. This distinguishes local control flow from tail calls, preventing a single trace from swallowing subsequent functions in address order (`[tools/allegrexrecomp/analyze.c:119-125]()`).
- **Delay Slot Handling**: Branches and jumps on Allegrex execute their delay slot instruction before control transfer. The walker explicitly decodes and claims delay slot instructions (`a + 4`) during traversal (`[tools/allegrexrecomp/analyze.c:146-163]()`).
- **Import Stubs**: Calls targeting import stubs (`is_import_stub`) are recorded into the `imports` list without descending into them, since stub bodies are generated dynamically at load time (`[tools/allegrexrecomp/analyze.c:86-90]()`).

```mermaid
title "Recursive Descent Trace Loop"
graph TD
    W[walk_ctx Queue] --> TF[trace_function]
    TF --> Fetch[fetch instruction via a_decode]
    Fetch --> Valid{Instruction Valid?}
    Valid -- No --> StopInvalid[Abort Trace Branch]
    Valid -- Yes --> KnownEntry{Is Known Function Entry?}
    KnownEntry -- Yes --> StopTail[End Function Block]
    KnownEntry -- No --> DelaySlot{Has Delay Slot?}
    DelaySlot -- Yes --> DecodeDelay[Decode Delay Slot at a + 4]
    DelaySlot -- No --> MarkOwner[Update owner array & seen bitmap]
    DecodeDelay --> MarkOwner
    MarkOwner --> NextInsn[Advance to next instruction]
```
Sources: `tools/allegrexrecomp/analyze.c:57-173` [tools/allegrexrecomp/analyze.c:57-173]()

---

# Page: C Code Emitter

# C Code Emitter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [tools/allegrexrecomp/CMakeLists.txt](tools/allegrexrecomp/CMakeLists.txt)
- [tools/allegrexrecomp/emit.c](tools/allegrexrecomp/emit.c)
- [tools/allegrexrecomp/emit.h](tools/allegrexrecomp/emit.h)

</details>



## Purpose and Scope

The C Code Emitter (`a_emit`) is the final stage of the static recompiler pipeline in `tools/allegrexrecomp`. Its primary purpose is to translate analyzed Allegrex MIPS32r2 code structures into readable, highly optimized C source files that can be compiled natively by host toolchains. It maps MIPS registers to C identifiers using predefined register naming arrays, generates import stubs for firmware interactions, and structures output into modular translation units for parallel compilation.

For deep technical dives into specific emission sub-systems, refer to the child pages:
- [Control Flow, Delay Slots and Labels](#2.4.1)
- [Generated Output Layout](#2.4.2)

Sources: `tools/allegrexrecomp/emit.h:1-43`, `tools/allegrexrecomp/emit.c:11-20`

---

## Core Structures and Emitter Context

The emitter operates via the public interface defined in `tools/allegrexrecomp/emit.h`, driven by configuration options passed through `emit_opts`. During code generation, the internal state is tracked using the `ectx` structure, which manages output handles, analysis metadata, per-word label markers, delay slot consumption flags, and interior label dispatch thunks.

Registers are mapped using the `RN` array (`r_zero`, `r_at`, `r_v0`, ..., `r_sp`, `r_ra`), which aliases each MIPS register directly onto the `psp_cpu.r[N]` array. This ensures that the generated C code mirrors the assembly instructions from which it was derived.

```mermaid
graph TD
    subcode["Code Entity Space"]
    EO["emit_opts\ntools/allegrexrecomp/emit.h"] --> AE["a_emit()\ntools/allegrexrecomp/emit.h"]
    AO["a_analysis\ntools/allegrexrecomp/analyze.h"] --> AE
    AE --> EC["ectx struct\ntools/allegrexrecomp/emit.c"]
    EC --> RN["RN[32] Register Map\ntools/allegrexrecomp/emit.c"]
    EC --> OUT["Generated C Files\n_funcs.h, _imports.c, _register.c"]
```
*Figure 2.4.1: High-level data flow and code entities within the emitter subsystem.*

Sources: `tools/allegrexrecomp/emit.h:26-43`, `tools/allegrexrecomp/emit.c:14-40`

---

## Sub-Topics and Child Pages

### 2.4.1 Control Flow, Delay Slots and Labels

The emitter handles complex MIPS control flow semantics, including branch delay slots, likely branch nullification, jumps, calls, and fall-through behavior. Because MIPS architectures execute the instruction immediately following a branch or jump before control transfers, special care must be taken to emit instructions in the correct order or encapsulate them within helper macros. 

Interior labels that are targeted by branches or computed jumps require dispatch thunks, and terminal tail transfers are optimized to prevent unnecessary host stack frame growth.

For full technical details, see [Control Flow, Delay Slots and Labels](#2.4.1).

Sources: `tools/allegrexrecomp/emit.h:9-13`, `tools/allegrexrecomp/emit.c:97-150`

### 2.4.2 Generated Output Layout

To ensure scalable builds and efficient incremental compilation, `a_emit` splits generated output across multiple translation units. These include function header declarations (`_funcs.h`), segmented function bodies (`_funcs_NNN.c`), HLE import stubs (`_imports.c`), and runtime registration tables (`_register.c`). 

Furthermore, the emitter uses an incremental write mechanism via file comparison utilities to avoid touching files whose contents have not changed, reducing unnecessary recompilation churn.

For full technical details, see [Generated Output Layout](#2.4.2).

Sources: `tools/allegrexrecomp/emit.h:38-42`

---

# Page: Control Flow, Delay Slots and Labels

# Control Flow, Delay Slots and Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_emit.c](tests/test_emit.c)
- [tools/allegrexrecomp/emit.c](tools/allegrexrecomp/emit.c)

</details>



## Purpose and Scope

This section details how the static recompiler (`tools/allegrexrecomp`) translates MIPS/Allegrex control flow instructions—such as conditional branches, unconditional jumps, function calls, returns, and delay slots—into valid, sequential C code. It covers label marking (`mark_labels`), interior label thunks, tail transfers, and runtime shadow-stack guard macros that prevent host stack exhaustion during deep recursion or tight guest loops.

Sources: `[tools/allegrexrecomp/emit.c:1-158]()`, `[tests/test_emit.c:1-158]()`

---

## Emitter Context and Label Tracking

The core state of the C emitter is encapsulated in the `ectx` structure, which tracks the output file stream, analysis metadata, current function definition, and per-word flags for labels and delay slots (`is_label`, `is_slot`, and `entries`) [tools/allegrexrecomp/emit.c:21-29]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    ECTX["ectx Structure\ntools/allegrexrecomp/emit.c"] --> OUT["FILE *out"]
    ECTX --> AN["const a_analysis *an"]
    ECTX --> FUNC["const a_func *func"]
    ECTX --> IS_LABEL["uint8_t *is_label"]
    ECTX --> IS_SLOT["uint8_t *is_slot"]
    ECTX --> ENTRIES["uint32_t *entries"]

    style ECTX fill:#fff,stroke:#000,stroke-width:2px
    style OUT fill:#fff,stroke:#000,stroke-width:1px
    style AN fill:#fff,stroke:#000,stroke-width:1px
    style FUNC fill:#fff,stroke:#000,stroke-width:1px
    style IS_LABEL fill:#fff,stroke:#000,stroke-width:1px
    style IS_SLOT fill:#fff,stroke:#000,stroke-width:1px
    style ENTRIES fill:#fff,stroke:#000,stroke-width:1px
```

Interior labels that cannot be translated directly via local C labels (for instance, when jumped to from outside the current function body) are tracked via `entry_push()` and assigned dispatch thunks [tools/allegrexrecomp/emit.c:31-40]().

Sources: `[tools/allegrexrecomp/emit.c:21-40]()`

---

## Branches, Delay Slots, and Execution Order

Allegrex architectures feature a branch delay slot where the instruction immediately following a branch or jump executes regardless of whether the branch is taken. The recompiler ensures correctness by evaluating branch conditions into temporaries *before* the delay slot runs [tests/test_emit.c:8-13](). This prevents bugs where a delay slot modifies a register that the preceding branch condition read.

When a branch leaves its body, its delay slot may belong to an adjacent body or function entry [tests/test_emit.c:113-125](). The emitter manages these boundaries to prevent missing instructions or incorrect stack pointer accounting [tests/test_emit.c:120-130]().

Sources: `[tools/allegrexrecomp/emit.c:97-150]()`, `[tests/test_emit.c:1-13]()`, `[tests/test_emit.c:113-130]()`

---

## Interior Label Thunks and Tail Transfers

When control flow transfers between bodies, regular calls allocate a new frame check. However, fall-outs into subsequent functions or terminal jumps use `emit_static_call_tail()` to avoid frame bloat [tools/allegrexrecomp/emit.c:116-150]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    CALL["emit_static_call()\ntools/allegrexrecomp/emit.c"] --> IMPORT1["psp_import_%08X()"]
    CALL --> FUNC1["psp_func_%08X() + PSP_SP_CALL"]
    CALL --> DISP1["psp_dispatch()"]

    TAIL["emit_static_call_tail()\ntools/allegrexrecomp/emit.c"] --> IMPORT2["psp_import_%08X()"]
    TAIL --> FUNC2["psp_func_%08X() (Terminal)"]
    TAIL --> DISP2["psp_dispatch()"]

    style CALL fill:#fff,stroke:#000,stroke-width:2px
    style TAIL fill:#fff,stroke:#000,stroke-width:2px
    style IMPORT1 fill:#fff,stroke:#000,stroke-width:1px
    style FUNC1 fill:#fff,stroke:#000,stroke-width:1px
    style DISP1 fill:#fff,stroke:#000,stroke-width:1px
    style IMPORT2 fill:#fff,stroke:#000,stroke-width:1px
    style FUNC2 fill:#fff,stroke:#000,stroke-width:1px
    style DISP2 fill:#fff,stroke:#000,stroke-width:1px
```

By keeping terminal transfers free of post-call instructions, the host compiler can optimize the call into a direct branch (`b callee`), preventing host stack exhaustion during long-running guest loops [tools/allegrexrecomp/emit.c:120-140]().

Sources: `[tools/allegrexrecomp/emit.c:116-150]()`

---

## Shadow Stack and Stack Balance Validation

To catch stack imbalances early—such as when a callee consumes stack space and fails to restore it—the recompiler wraps static calls with stack-checking macros like `PSP_SP_CALL` [tools/allegrexrecomp/emit.c:101-114]().

| Macro / Function | Role | Source Location |
| :--- | :--- | :--- |
| `emit_static_call` | Emits a checked call with `PSP_SP_CALL` validation | `[tools/allegrexrecomp/emit.c:97-114]()` |
| `emit_static_call_tail` | Emits a terminal call for tail optimization | `[tools/allegrexrecomp/emit.c:142-150]()` |
| `entry_push` | Records interior labels requiring dispatch thunks | `[tools/allegrexrecomp/emit.c:31-40]()` |

Sources: `[tools/allegrexrecomp/emit.c:31-150]()`, `[tests/test_emit.c:1-158]()`

---

# Page: Generated Output Layout

# Generated Output Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/recomp_rt.h](include/psprecomp/recomp_rt.h)
- [src/traps.c](src/traps.c)
- [tools/allegrexrecomp/emit.c](tools/allegrexrecomp/emit.c)

</details>



This page details the file structure and incremental generation strategy produced by the C code emitter (`tools/allegrexrecomp/emit.c`) in `psprecomp`. It describes how translated MIPS functions, import stubs, and registration tables are organized into specific translation units and managed via differential file updates to optimize host compilation times.

---

### 1. Overview of Generated Files

When the recompiler processes a PSP binary (ELF, PRX, or PBP container), it produces a suite of C source and header files designed to be compiled into a native library. The generated output layout consists of four primary components:

* **`_funcs.h`**: Declares all translated function prototypes (following the naming convention `psp_func_%08X`), register mapping macros (`RN`), and shared runtime dependencies [tools/allegrexrecomp/emit.c:11-19]().
* **`_funcs_NNN.c`**: Split translation units containing the actual C implementations of the recompiled MIPS instruction blocks. Splitting into numbered chunks prevents single files from becoming too large for host compilers like Clang or GCC.
* **`_imports.c`**: Contains stub implementations for imported functions and NIDs (`psp_import_%08X`), mapping dynamic imports to the HLE subsystem [tools/allegrexrecomp/emit.c:98-99]().
* **`_register.c`**: Builds the initialization and registration tables that link guest instruction addresses to their respective recompiled host functions or fallback dispatch targets (`psp_dispatch`) [tools/allegrexrecomp/emit.c:112]().

```mermaid
graph TD
    RecompilerCore[""tools/allegrexrecomp/emit.c""] --> FuncsH[""_funcs.h""]
    RecompilerCore --> FuncsC[""_funcs_NNN.c""]
    RecompilerCore --> ImportsC[""_imports.c""]
    RecompilerCore --> RegisterC[""_register.c""]

    FuncsH -.->|"Prototypes & Register Macros"| FuncsC
    FuncsC -->|"Static Calls & Tail Transfers"| FuncsH
    ImportsC -->|"NID Stub Bindings"| RegisterC
    RegisterC -->|"Runtime Table"| Runtime[""src/dispatch.c""]

    sublink1["Natural Language Space: Emitter Output Structure"]
    sublink2["Code Entity Space: C Files & Compilation Units"]
```
Sources: [tools/allegrexrecomp/emit.c:1-150]()

---

### 2. File Generation Data Flow and Structure

The emitter uses an internal context structure (`ectx`) defined in `tools/allegrexrecomp/emit.c` to track generation state, labels, delay slots, and interior jump targets [tools/allegrexrecomp/emit.c:21-29](). 

Each generated function body translates MIPS instructions into inline C statements or runtime helper calls (such as `psp_add`, `psp_mult`, or unaligned memory accessors) [include/psprecomp/recomp_rt.h:31-60](). Control flow transfers—such as direct calls, imports, or unresolvable targets—are emitted using specific static call wrappers that verify stack balance and guard against pointer corruption [tools/allegrexrecomp/emit.c:97-150]().

```mermaid
sequenceDiagram
    participant Analysis as a_analysis
    participant Emitter as ectx (emit.c)
    participant FuncHeader as _funcs.h
    participant FuncBody as _funcs_NNN.c
    participant RegTable as _register.c

    Analysis->>Emitter: Provide analyzed functions & blocks
    Emitter->>FuncHeader: Emit psp_func_%08X prototypes
    Emitter->>FuncBody: Emit translated C statements & delay slots
    Emitter->>RegTable: Emit address-to-function registration entries
    RegTable->>Runtime: Link via psp_dispatch / psp_func table
```
Sources: [tools/allegrexrecomp/emit.c:21-114](), [include/psprecomp/recomp_rt.h:1-38]()

---

### 3. Incremental Write via `files_differ`

Because static recompilation frequently runs iteratively during game bring-up or debugging, rewriting every generated C file on every build invocation would unnecessarily invalidate host object file caches and trigger long compilation cycles. 

To prevent this, `psprecomp` employs an incremental write mechanism (typically handled via a utility function like `files_differ`). 

1. **Buffer Generation**: The emitter renders the newly generated C code for a target file (e.g., `_funcs_001.c`) into an in-memory buffer.
2. **Comparison**: The helper checks whether the contents of the target file on disk already match the in-memory buffer byte-for-byte.
3. **Conditional Write**: 
   * If the contents are identical, the file write is skipped, preserving the file's original modification timestamp (`mtime`).
   * If the contents differ, the file is overwritten with the new buffer, ensuring the build system only recompiles the specific translation units that actually changed.

Sources: [tools/allegrexrecomp/emit.c:1-40]()

---

# Page: Runtime Library

# Runtime Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/recomp_rt.h](include/psprecomp/recomp_rt.h)
- [src/cpu.c](src/cpu.c)
- [src/traps.c](src/traps.c)

</details>



The runtime library (`src/` and `include/psprecomp/`) provides the execution environment for recompiled PSP Allegrex binaries. While the static recompiler translates MIPS instructions into C blocks, the runtime supplies the supporting hardware state, memory subsystem, dispatch mechanism, vector unit (VFPU) operations, and OS integration layers. 

```mermaid
graph TD
    subgraph "Generated Code"
        C["Translation Units (*_funcs.c)"]
    end
    subgraph "Runtime Library (src/)"
        CPU["CPU State & Helpers\ncpu.c / recomp_rt.h"]
        MEM["Memory Model\nmem.h"]
        DISP["Dispatch Table\ndispatch.h"]
        VFPU["VFPU Runtime\nvfpu.h"]
        MOD["Module & Window\nmodule.c"]
    end
    C -->|Reads/Writes| CPU
    C -->|Loads/Stores| MEM
    C -->|Basic Block Jumps| DISP
    C -->|Vector Ops| VFPU
    MOD -->|Initializes| CPU
    MOD -->|Loads| C

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `include/psprecomp/recomp_rt.h:1-169`, `src/cpu.c:1-22`, `src/traps.c:1-66`

---

## 3.1 CPU State and Semantic Helpers

The CPU state represents the Allegrex register file, including 32 general-purpose registers, the `HI`/`LO` multiplier-quotient registers, and execution context flags [src/cpu.c:7-14](). Semantic helpers (`include/psprecomp/recomp_rt.h`) implement complex MIPS instructions that cannot be expressed as a single inline C operator, such as trapping arithmetic, division edge cases, unaligned memory accesses, and bitfield extractions (`psp_clz`, `psp_ext`, `psp_ins`) [include/psprecomp/recomp_rt.h:1-169](). 

Trap handlers (`src/traps.c`) intercept unhandled syscalls (`psp_syscall`) and unimplemented instructions (`psp_unimplemented`), providing frequency-capped logging to diagnose bring-up progress without flooding output streams [src/traps.c:38-54]().

For details, see [CPU State and Semantic Helpers](#3.1).

Sources: `include/psprecomp/recomp_rt.h:1-169`, `src/cpu.c:1-22`, `src/traps.c:1-66`

---

## 3.2 Memory Model

The memory subsystem maps the PSP's 32-bit virtual address space to host memory, handling segment translation for scratchpad RAM, video RAM (VRAM), and main application RAM. It manages cache-mirror collapse, ensuring that accesses to mirrored memory aliases correctly resolve to the underlying physical buffers, and provides debugging watches and auditing hooks for memory safety.

For details, see [Memory Model](#3.2).

Sources: `include/psprecomp/recomp_rt.h:1-18`

---

## 3.3 Dispatch and Tracing

Because recompiled translation units cannot easily perform direct indirect jumps across separate C compilation units without symbol resolution overhead, control flow relies on `psp_dispatch`. This hash-table-based dispatcher resolves guest PC addresses to host function pointers, managing execution budgets, cache-miss handlers, and shadow stack instrumentation to ensure proper call-return balance.

For details, see [Dispatch and Tracing](#3.3).

Sources: `include/psprecomp/recomp_rt.h:1-169`

---

## 3.4 VFPU Runtime

The vector floating-point unit (VFPU) runtime implements the PSP's specialized 32x32 vector register file, matrix multiplication primitives, vector prefixes, and data-type conversions. It encapsulates vector instructions that require complex state tracking across transformation matrices and transfer instructions.

For details, see [VFPU Runtime](#3.4).

Sources: `include/psprecomp/recomp_rt.h:20-20`

---

## 3.5 Module Loading, Constructors and Window

Module management (`src/module.c`) handles the initialization of recompiled PRX modules, execution of static constructors (`ctors`), and setup of the host window context and input event polling. It bridges the guest application environment with the host window system.

For details, see [Module Loading, Constructors and Window](#3.5).

Sources: `src/cpu.c:16-22`, `src/traps.c:60-65`

---

# Page: CPU State and Semantic Helpers

# CPU State and Semantic Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/cpu.h](include/psprecomp/cpu.h)
- [include/psprecomp/recomp_rt.h](include/psprecomp/recomp_rt.h)
- [src/cpu.c](src/cpu.c)
- [src/hle/host_thread.h](src/hle/host_thread.h)
- [src/hle/sascore.c](src/hle/sascore.c)
- [src/traps.c](src/traps.c)

</details>



## Purpose and Scope

This page documents the CPU register file representation, arithmetic fallback routines, semantic instruction helpers, and trap handling mechanisms for the Sony PlayStation Portable (PSP) MIPS32r2 "Allegrex" architecture within `psprecomp`. Recompiled C code directly manipulates the global CPU state context and relies on static inline helper functions to resolve edge cases in shifting, division, unaligned memory interactions, and instruction traps.

Sources: `include/psprecomp/cpu.h:1-13()`, `include/psprecomp/recomp_rt.h:1-12()`

---

## 1. Allegrex CPU Register File (`psp_cpu_state`)

The primary execution context for a recompiled binary is encapsulated in the global `psp_cpu_state` structure instance named `psp_cpu`, defined in `include/psprecomp/cpu.h` and instantiated in `src/cpu.c`. 

```mermaid
graph TD
    subgraph "Natural Language Space: CPU State Architecture"
        A["Guest Register File"] --> B["General Purpose Registers (GPR)"]
        A --> C["Multiply/Divide Registers"]
        A --> D["Coprocessor 1 (COP1 FPU)"]
        A --> E["Coprocessor 2 (COP2 VFPU)"]
        A --> F["Execution Frame & Call Stack"]
    end

    subgraph "Code Entity Space: psp_cpu_state"
        B -->| "r[PSP_NUM_GPR]" | G["include/psprecomp/cpu.h:51"]
        C -->| "hi, lo" | H["include/psprecomp/cpu.h:52"]
        D -->| "f[32], fcr31" | I["include/psprecomp/cpu.h:55-56"]
        E -->| "v[128], vfpu_cc" | J["include/psprecomp/cpu.h:58-61"]
        F -->| "frame, unwind" | K["include/psprecomp/cpu.h:65-67"]
    end
```
Sources: `include/psprecomp/cpu.h:50-68()`, `src/cpu.c:7-7()`

The register file comprises:
* **General Purpose Registers (GPR)**: An array of 32 32-bit integers (`r[PSP_NUM_GPR]`), indexed via ABI names from `PSP_REG_ZERO` through `PSP_REG_RA` (`include/psprecomp/cpu.h:25-37`). Writes to register zero are strictly ignored via the inline helper `psp_set_reg()` (`include/psprecomp/cpu.h:75-77`).
* **Multiply/Divide Registers**: Dedicated `hi` and `lo` 32-bit registers (`include/psprecomp/cpu.h:52`).
* **Program Counter**: A `pc` register tracking guest instruction addresses during dispatch boundaries (`include/psprecomp/cpu.h:53`).
* **Coprocessor 1 (COP1)**: Single-precision floating-point registers (`f[32]`) and the floating-point control/status register `fcr31` where bit 23 (`PSP_FCR31_C`) stores the comparison condition flag (`include/psprecomp/cpu.h:55-56, 82-87`).
* **Coprocessor 2 (VFPU)**: A 128-float vector register file (`v[128]`) mapped linearly across 8 matrices, alongside `vfpu_cc` condition codes (`include/psprecomp/cpu.h:58-61`).
* **Call Stack Tracking**: Pointers to active guest call frames (`psp_frame *frame`) and unwind targets (`uint32_t unwind`) embedded directly into the thread context (`include/psprecomp/cpu.h:65-67`).

CPU state reset logic is handled by `psp_cpu_reset()`, which clears the state structure while leaving stack pointers to be configured by the binary loader (`src/cpu.c:16-21`).

Sources: `include/psprecomp/cpu.h:25-87()`, `src/cpu.c:7-21()`

---

## 2. Semantic Helpers and Arithmetic (`recomp_rt.h`)

While standard arithmetic instructions lower directly into inline C operators within generated translation units, operations with trapping behaviors, specific overflow constraints, or non-trivial edge cases are centralized in `include/psprecomp/recomp_rt.h` as `static inline` functions.

```mermaid
graph TD
    subgraph "Natural Language Space: Instruction Semantics"
        L1["Integer Overflow Wraparound"] --> H1["psp_add / psp_sub"]
        L2["MIPS Shift Masking"] --> H2["psp_sll / psp_sra / psp_rotr"]
        L3["Division by Zero & Edge Cases"] --> H3["psp_div / psp_divu"]
        L4["Bit Manipulation Ext/Ins"] --> H4["psp_ext / psp_ins / psp_clz"]
    end

    subgraph "Code Entity Space: recomp_rt.h"
        H1 --> C1["include/psprecomp/recomp_rt.h:31-32"]
        H2 --> C2["include/psprecomp/recomp_rt.h:40-45"]
        H3 --> C3["include/psprecomp/recomp_rt.h:66-88"]
        H4 --> C4["include/psprecomp/recomp_rt.h:120-141"]
    end
```
Sources: `include/psprecomp/recomp_rt.h:31-141()`

### Arithmetic and Comparisons
Standard addition (`psp_add`) and subtraction (`psp_sub`) compute unsigned wraparound values to match hardware behavior, ignoring signed overflow traps (`include/psprecomp/recomp_rt.h:31-32`). Signed and unsigned comparisons are provided via `psp_slt`, `psp_sltu`, `psp_max`, and `psp_min` (`include/psprecomp/recomp_rt.h:34-37`).

### Shifts and Rotations
MIPS shift instruction specifications mask shift amounts to 5 bits (`s & 31`). The runtime implements this explicitly in helpers such as `psp_sll`, `psp_srl`, `psp_sra`, and `psp_rotr` to avoid undefined behavior in host C compilers when shift counts exceed 31 (`include/psprecomp/recomp_rt.h:40-46`).

### Multiplication and Division
Multiplication operations (`psp_mult`, `psp_multu`, `psp_madd`, `psp_msub`, etc.) compute 64-bit products and update `psp_cpu.hi` and `psp_cpu.lo` accordingly (`include/psprecomp/recomp_rt.h:50-116`). 

Division instructions (`psp_div`, `psp_divu`) handle MIPS division-by-zero rules deterministically (storing quotient as `-1` or `0xFFFFFFFFu` and remainder as the dividend) and resolve host integer overflow exceptions on `INT_MIN / -1` (`include/psprecomp/recomp_rt.h:66-88`).

Sources: `include/psprecomp/recomp_rt.h:31-116()`

---

## 3. Bit Manipulation and Unaligned Helpers

Allegrex and MIPS32r2 extensions introduce specialized bitfield and byte-swapping instructions that are fully supported by inline runtime helpers:

* **Leading Zeros/Ones**: `psp_clz()` and `psp_clo()` count leading zeros or ones in a 32-bit word (`include/psprecomp/recomp_rt.h:120-127`).
* **Field Extraction & Insertion**: `psp_ext()` and `psp_ins()` extract and splice bitfields of arbitrary positions and sizes (`include/psprecomp/recomp_rt.h:130-141`).
* **Byte Reversal & Sign Extension**: `psp_seb()`, `psp_seh()`, `psp_wsbh()`, `psp_wsbw()`, and `psp_bitrev()` handle byte/halfword sign extensions, halfword byte swaps (`wsbh`), word byte reversals (`wsbw`), and full bit reversals (`bitrev`) (`include/psprecomp/recomp_rt.h:143-162`).

Sources: `include/psprecomp/recomp_rt.h:120-162()`

---

## 4. Traps and Unimplemented Execution (`src/traps.c`)

Certain guest operations cannot be translated into static C code automatically, such as kernel system calls (`syscall`) or unimplemented architecture features (`break`, unknown VFPU opcodes). These fall back to tracking functions defined in `src/traps.c`.

| Function | Code Entity | Behavior |
| :--- | :--- | :--- |
| `psp_syscall` | `src/traps.c:38-44()` | Logs the initial occurrences of guest system call identifiers up to a logging threshold (`PSP_TRAP_LOGGED`), accumulating total call counts. |
| `psp_unimplemented` | `src/traps.c:46-53()` | Captures guest PC address and descriptive strings for unsupported instructions, preventing hard link failures while tracking missing coverage. |
| `psp_trap_reset` | `src/traps.c:60-65()` | Resets syscall and unimplemented execution counters for precise bring-up metric comparisons. |

Sources: `src/traps.c:31-65()`

---

# Page: Memory Model

# Memory Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/mem.h](include/psprecomp/mem.h)
- [src/hle/iofilemgr.c](src/hle/iofilemgr.c)
- [src/mem.c](src/mem.c)

</details>



## Purpose and Scope

This page documents the memory architecture and emulation layer implemented in `src/mem.c` and `include/psprecomp/mem.h`. Because the Allegrex MIPS core lacks a hardware Translation Lookaside Buffer (TLB), PSP physical and virtual addresses are decoded directly via their upper bits into a fixed set of physical regions [include/psprecomp/mem.h:3-5](). The runtime leverages this design by collapsing the hardware cache-mirror segments via bitmasking, mapping guest spaces directly onto flat host memory allocations. This section covers the physical memory map, backing structures, module PRX mapping, bounds checking, and debugging utilities such as read/write watches and bad-access auditing.

Sources: [include/psprecomp/mem.h:1-20](), [src/mem.c:1-164]()

---

## PSP Memory Map & Address Translation

The Allegrex processor maps memory segments based on upper address bits. Hardware mirrors each region across three separate segment bases that differ only in cache behavior:
- `0x0.......`: Kernel space (cached)
- `0x4.......`: Uncached mirror
- `0x8.......`: Kernel-only / User main RAM (cached)

Since cache semantics are irrelevant to a static recompiler running on a host CPU, `psprecomp` collapses all three segments onto a single backing store by applying the bitwise mask `PSP_ADDR_MASK` (`0x3FFFFFFFu`) [include/psprecomp/mem.h:13-18]().

The primary fixed regions are defined as follows:
- **Scratchpad**: `0x00010000` to `0x00013FFF` (16 KB, fast on-chip memory) [include/psprecomp/mem.h:7](), [include/psprecomp/mem.h:32-33]()
- **VRAM**: `0x04000000` to `0x041FFFFF` (2 MB video RAM) [include/psprecomp/mem.h:8](), [include/psprecomp/mem.h:34-35]()
- **Main RAM**: `0x08000000` to `0x09FFFFFF` (32 MB total, where user memory occupies up to `0x087FFFFF` on PSP-1000 and expands on later models) [include/psprecomp/mem.h:9-11](), [include/psprecomp/mem.h:36-37]()

```mermaid
graph TD
    A["Guest Address (e.g. 0x08001000)"] -->|"& PSP_ADDR_MASK (0x3FFFFFFF)"| B["Masked Address (0x08001000)"]
    B --> C{psp_mem_ptr}
    C -->|"0x00010000 - 0x00013FFF"| D["psp_memory.scratch"]
    C -->|"0x04000000 - 0x041FFFFF"| E["psp_memory.vram"]
    C -->|"0x08000000 - 0x09FFFFFF"| F["psp_memory.ram"]
    C -->|"g_module_base range"| G["g_module (External PRX)"]
    C -->|"Out of Bounds"| H["NULL (Bad Access)"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Address translation flow from guest space to host pointers.*

Sources: [include/psprecomp/mem.h:1-38](), [src/mem.c:111-139]()

---

## Data Structures and Backing Store

The global state for guest memory is contained within the `psp_memory` structure [include/psprecomp/mem.h:39-43](), instantiated globally as `psp_mem` [src/mem.c:10]().

```c
typedef struct {
    uint8_t *ram;        /* PSP_RAM_SIZE bytes */
    uint8_t *vram;       /* PSP_VRAM_SIZE bytes */
    uint8_t *scratch;    /* PSP_SCRATCH_SIZE bytes */
} psp_memory;
```
*Cited from [include/psprecomp/mem.h:39-43]()*

Initialization and deallocation of these backing stores are managed by `psp_mem_init()` and `psp_mem_free()` [src/mem.c:79-96](). `psp_mem_init()` allocates the respective sizes via `calloc`, returning `-1` on failure [src/mem.c:79-89]().

### Relocatable PRX Module Mapping
Relocatable PRX modules are traditionally linked at address `0x0`, with literal addresses baked into the recompiled C code (e.g., `lui $v1, 0x9` evaluating to `0x00090000`) [include/psprecomp/mem.h:52-55](). Because these addresses sit outside the standard console RAM window (`0x08000000+`), `psprecomp` provides an external module mapping mechanism via `psp_mem_map_module(uint32_t base, uint32_t size)` [include/psprecomp/mem.h:50-59](), [src/mem.c:102-109](). This allocates an independent backing buffer `g_module` checked first during address resolution [src/mem.c:98-121]().

Sources: [include/psprecomp/mem.h:39-59](), [src/mem.c:10-121]()

---

## Memory Access and Validation Functions

Host pointers are resolved from guest addresses using `psp_mem_ptr(uint32_t addr, uint32_t size)` [include/psprecomp/mem.h:61-64](), [src/mem.c:111-139](). The function masks the address with `PSP_ADDR_MASK`, checks against the external module window, scratchpad, VRAM, and RAM ranges sequentially, and validates that the requested access width does not straddle or overflow region boundaries [src/mem.c:113-138]().

```mermaid
graph TD
    sub-app["Memory Access API"]
    A["psp_read32 / psp_write32"] --> B["psp_mem_ptr"]
    B --> C{"Valid Pointer?"}
    C -->|Yes| D["note_read / note_write"]
    D --> E["memcpy / Direct Read/Write"]
    C -->|No| F["bad_access"]
    F --> G["Increment psp_mem_bad_access"]
    F --> H["Dump CPU Registers / Trace"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Read and write execution path and error auditing.*

Typed read and write helpers (`psp_read8`, `psp_read16`, `psp_read32`, `psp_read_f32` and their write equivalents) wrap `psp_mem_ptr` [include/psprecomp/mem.h:76-84](), [src/mem.c:144-164](). If `psp_mem_ptr` returns `NULL`, `bad_access()` is invoked, incrementing `psp_mem_bad_access` and dumping register states on the first violation to aid debugging [src/mem.c:58-77](), [src/mem.c:144-164]().

Sources: [include/psprecomp/mem.h:61-84](), [src/mem.c:58-164]()

---

## Auditing, Watches, and Tracing

To isolate elusive bugs—such as unexpected memory modifications or fields that remain unread by game logic—`psprecomp` implements runtime watch hooks:

- **Write Watch (`psp_mem_watch_write`)**: Records target addresses (`g_wwatch`) and logs writing functions, return addresses (`PSP_REG_RA`), and guest call frames (`psp_cpu.frame`) whenever a write hits the watched address [src/mem.c:13-33]().
- **Read Watch (`psp_mem_watch_read`)**: Tracks distinct functions reading a specific address (`g_rwatch`), printing each unique reader once to prevent spamming logs every frame [src/mem.c:35-53]().

```c
void psp_mem_watch_write(uint32_t addr);
void psp_mem_watch_read(uint32_t addr);
int  psp_mem_watch_hits(void);
```
*Cited from [include/psprecomp/mem.h:71-74]()*

Sources: [include/psprecomp/mem.h:70-74](), [src/mem.c:13-53]()

---

# Page: Dispatch and Tracing

# Dispatch and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/dispatch.h](include/psprecomp/dispatch.h)
- [src/dispatch.c](src/dispatch.c)
- [tests/test_runtime.c](tests/test_runtime.c)

</details>



## Purpose and Scope

This page documents the runtime dispatch and tracing infrastructure implemented in `src/dispatch.c` and exposed via `include/psprecomp/dispatch.h` [src/dispatch.c:1-3](). In `psprecomp`, direct calls (`jal 0x1234`) are compiled directly into native C calls (`psp_func_00001234()`), but indirect control transfers—such as `jalr $t9`, `jr $t9`, function pointers, vtables, callbacks, and switch tables—must resolve function targets dynamically [include/psprecomp/dispatch.h:1-13](). 

The dispatch subsystem provides an open-addressed hash table mapping guest memory addresses to recompiled C functions (`psp_fn_t`), customizable miss handlers, execution budgets, function entry tracing, and diagnostic stack-balance instruments [include/psprecomp/dispatch.h:23-122]().

---

## 1. The Address-to-Function Hash Table (`psp_dispatch`)

The dispatch table is structured as an open-addressed hash table designed for low overhead during frequent indirect calls [src/dispatch.c:10-19](). Because guest addresses are 4-aligned, the lower two bits are always zero and are shifted out prior to applying a Knuth multiplicative hash [src/dispatch.c:31-35]().

```mermaid
graph TD
    A["psp_dispatch(uint32_t addr)"] --> B["hash_addr(uint32_t addr)"]
    B --> C["Open-Addressed slot *g_table"]
    C --> D{"slot.used and slot.addr == addr?"}
    D -- "Yes" --> E["Execute slot.fn()"]
    D -- "No (Miss)" --> F["default_miss(uint32_t addr)"]
    F --> G["psp_miss_context()"]
    F --> H["abort()"]

    sub5["Sources: src/dispatch.c:31-99, src/dispatch.c:153-161"]
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Dispatch lookup and miss execution flow.*

### Key Data Structures and Functions

*   `slot`: Defines an individual hash table bucket containing the guest `addr`, function pointer `fn`, and a boolean `used` flag [src/dispatch.c:15-19]().
*   `hash_addr(uint32_t a)`: Computes the hash bucket using `(a >> 2) * 2654435761u` [src/dispatch.c:31-35]().
*   `grow(void)`: Dynamically doubles the table capacity (defaulting to 4096 entries) when load exceeds 75% (`(g_count + 1) * 4 >= g_cap * 3`), rehashing existing active entries [src/dispatch.c:37-52]().
*   `psp_lookup(uint32_t addr)`: Probes the table linearly and returns the `psp_fn_t` if registered, or `NULL` otherwise [src/dispatch.c:90-99]().

Sources: `src/dispatch.c:10-99`, `include/psprecomp/dispatch.h:1-38`

---

## 2. Registration, Labels, and Host Calls

Generated code registers its symbols during module initialization [include/psprecomp/dispatch.h:25-28](). Two distinct registration APIs exist to handle whole function entry points versus mid-function interior blocks:

*   `psp_register(uint32_t addr, psp_fn_t fn)`: Registers or overwrites a function entry point in `g_table` [src/dispatch.c:54-68]().
*   `psp_register_label(uint32_t addr, psp_fn_t fn)`: Registers an interior label (a block in the middle of a function targeted by a computed jump). Unlike `psp_register`, this function never overwrites an existing entry because a full function entry takes precedence over a partial label thunk [src/dispatch.c:70-88]().
*   `psp_call_from_host(uint32_t addr)`: Invokes guest code from the host environment (e.g., thread entries, callbacks, interrupt handlers, or constructors) by pushing a host frame (`psp_frame`), ensuring that `jr $ra` behaves correctly and clearing unwinds [src/dispatch.c:185-191]().
*   `psp_ra_is_jump(uint32_t ra)`: Distinguishes whether a `jr $ra` instruction represents a normal function return, an unwinding return across nested calls, or an intra-function computed jump/continuation [include/psprecomp/dispatch.h:46-55]().

```mermaid
graph TD
    A["psp_call_from_host(uint32_t addr)"] --> B["Push psp_frame f onto psp_cpu.frame"]
    B --> C["psp_dispatch(addr)"]
    C --> D["Guest execution completes"]
    D --> E["Restore psp_cpu.frame = f.prev"]
    E --> F["Clear psp_cpu.unwind"]

    sub6["Sources: src/dispatch.c:185-191, include/psprecomp/dispatch.h:43"]
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Host frame bridging mechanism.*

Sources: `src/dispatch.c:54-88`, `src/dispatch.c:185-199`, `include/psprecomp/dispatch.h:25-55`

---

## 3. Tracing, Watchpoints, and Execution Budgets

To diagnose failures during bring-up, the dispatch subsystem records a circular trace of recently entered functions and enforces execution limits [src/dispatch.c:102-181]().

*   `psp_trace_enter(uint32_t addr)`: Logs function entries into a fixed-size circular buffer (`g_trace` of depth `TRACE_DEPTH = 4096`) when compiled with tracing enabled [src/dispatch.c:107-126]().
*   `psp_trace_watch(uint32_t addr, void (*fn)(uint32_t))`: Establishes a one-shot or persistent watchpoint on a specific function address to inspect arguments upon entry without recompiling source files [src/dispatch.c:114-120]().
*   `psp_dispatch_set_budget(uint64_t calls, void (*on_exceeded)(void))`: Sets a limit on total dispatched calls. This prevents infinite loops or deadlocks during bring-up from hanging the process indefinitely, allowing the host to output diagnostic metrics instead [src/dispatch.c:174-181]().
*   `psp_set_miss_handler(psp_miss_fn_t fn)` and `psp_set_miss_context(psp_miss_ctx_fn_t fn)`: Allow overriding the default abort behavior on dispatch misses with custom logging and context providers (such as HLE state dumps) [src/dispatch.c:28-29] [src/dispatch.c:153-163]().

Sources: `src/dispatch.c:102-181`, `include/psprecomp/dispatch.h:60-123`

---

## 4. Stack Balance Instrumentation and Histograms

To verify that stack adjustments (`$sp` deltas) remain balanced across function boundaries and call sites, the runtime provides tracking instruments and summary structures [include/psprecomp/dispatch.h:76-100]().

### Stack Tracking API

| Function / Type | Description |
| :--- | :--- |
| `psp_trace_sp(uint32_t fn, uint32_t sp_in, uint32_t sp_out)` | Records body stack entry/exit deltas [include/psprecomp/dispatch.h:76]() |
| `psp_trace_sp_call(uint32_t callee, uint32_t sp_before, uint32_t sp_after)` | Records caller-side stack adjustments around a call [include/psprecomp/dispatch.h:80]() |
| `psp_sp_site` | Struct grouping `site`, `delta`, `count`, `in`, `out`, and `last` for aggregated histogram reporting [include/psprecomp/dispatch.h:91-97]() |
| `psp_sp_hist` / `psp_sp_call_hist` | Retrieves sorted histograms of stack imbalances grouped by site [include/psprecomp/dispatch.h:99-100]() |

Sources: `include/psprecomp/dispatch.h:76-105`

---

# Page: VFPU Runtime

# VFPU Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RENDERER.md](docs/RENDERER.md)
- [docs/VFPU.md](docs/VFPU.md)
- [include/psprecomp/vfpu.h](include/psprecomp/vfpu.h)
- [src/vfpu.c](src/vfpu.c)
- [tests/test_vfpu.c](tests/test_vfpu.c)

</details>



## Purpose and Scope

This page details the Vector Floating-Point Unit (VFPU) runtime implementation for `psprecomp`, which emulates the PSP Coprocessor 2 (COP2) 128-register single-precision vector processor. The scope encompasses the vector register file mapping, operand prefixes (`vpfxs`, `vpfxt`, `vpfxd`), scalar/vector arithmetic, matrix operations, cross-register transfers (`mfv`/`mtv`), memory loads/stores, and the test suite validating these semantics.

Sources: `include/psprecomp/vfpu.h:1-144`, `src/vfpu.c:1-193`, `tests/test_vfpu.c:1-180`, `docs/VFPU.md:1-99`

---

## 1. Vector Register File and Addressing Model

The VFPU features 128 single-precision registers addressed as 8 matrices of 4x4 elements (`include/psprecomp/vfpu.h:3-5`). To support hardware-accurate aliasing where row-wise and column-wise accesses to the same matrix map correctly under transposition, registers are indexed via a specific linear stride formula implemented in `lanes4()` (`src/vfpu.c:60-78`).

```mermaid
graph TD
    A[""Natural Space: 7-bit vreg & Width""] --> B["psp_vfpu_regs"]
    B --> C["lanes4"]
    C --> D["Calculate Row/Col/Matrix Offsets"]
    D --> E["psp_cpu.v[] Array Indices"]

    Sources: ["include/psprecomp/vfpu.h:41-43", "src/vfpu.c:60-86"]
```

Sources: `include/psprecomp/vfpu.h:3-13`, `src/vfpu.c:60-86`, `tests/test_vfpu.c:33-75`

---

## 2. Operand Prefixes and Modifiers

Prefix instructions (`vpfxs`, `vpfxt`, `vpfxd`) do not execute arithmetic operations directly. Instead, they configure pending prefix state structures (`g_prefix` and `g_prefix_set`) that modify the source operands or post-process destination lanes of the immediately following vector instruction (`include/psprecomp/vfpu.h:22-28`, `src/vfpu.c:11-12`).

```mermaid
graph TD
    subgraph "Prefix State Pipeline"
        P1["vpfxs / vpfxt / vpfxd"] -->|Sets| S1["g_prefix & g_prefix_set"]
        S1 -->|Consumed by| V1["read_src / write_dst"]
        V1 -->|Clears State via| E1["end_op"]
    end

    Sources: ["src/vfpu.c:11-54", "src/vfpu.c:111-146"]
```

Sources: `include/psprecomp/vfpu.h:22-28`, `src/vfpu.c:11-54`, `src/vfpu.c:111-146`, `docs/VFPU.md:21-25`

---

## 3. Arithmetic, Reductions, and Matrix Operations

Vector arithmetic is performed across specified lane sizes (1 to 4). Element-wise functions (`psp_vadd`, `psp_vsub`, `psp_vmul`, `psp_vdiv`, `psp_vmin`, `psp_vmax`) apply prefix transformations via `read_src()` and `write_dst()` (`include/psprecomp/vfpu.h:52-58`, `src/vfpu.c:111-146`). Matrix operations bypass standard prefixes; if a prefix is pending during a matrix instruction, `take_prefixes()` triggers an unimplemented trap rather than computing with ignored modifiers (`src/vfpu.c:43-50`).

Sources: `include/psprecomp/vfpu.h:52-128`, `src/vfpu.c:43-50`, `src/vfpu.c:111-146`

---

## 4. Interoperation and Memory Transfers

Data is transferred between the general-purpose CPU registers and the VFPU register file using `psp_mfv` and `psp_mtv`, which handle individual lanes or control registers (such as condition codes and prefixes) when bit 7 is set (`src/vfpu.c:153-178`). Load and store functions (`psp_lv_s`, `psp_lv_q`, `psp_sv_s`, `psp_sv_q`) map memory addresses to physical vector lanes, masking misaligned quad addresses to emulate hardware behavior (`include/psprecomp/vfpu.h:47-50`, `src/vfpu.c:182-192`).

Sources: `include/psprecomp/vfpu.h:47-50`, `src/vfpu.c:153-193`

---

## 5. Verification and Test Suite

The VFPU runtime is validated through synthetic tests in `tests/test_vfpu.c`. These verify register file aliasing via `test_register_addressing()`, memory round-trips via `test_load_store()`, arithmetic execution via `test_arithmetic()`, and prefix swizzling/constants/saturations via `test_prefixes()` (`tests/test_vfpu.c:33-180`).

Sources: `tests/test_vfpu.c:1-180`

---

# Page: Module Loading, Constructors and Window

# Module Loading, Constructors and Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/ctors.h](include/psprecomp/ctors.h)
- [include/psprecomp/module.h](include/psprecomp/module.h)
- [include/psprecomp/window.h](include/psprecomp/window.h)
- [src/ctors.c](src/ctors.c)
- [src/module.c](src/module.c)
- [src/window.c](src/window.c)
- [tests/test_ctors.c](tests/test_ctors.c)
- [tests/test_module.c](tests/test_module.c)

</details>



## Purpose and Scope

This page covers module loading, C++ global constructor discovery/execution, and the host window/input subsystem in `src/module.c`, `src/ctors.c`, and `src/window.c`. These components bridge the gap between static recompilation outputs and a functioning native host environment, handling ELF-PRX image placement, guest register initialization, runtime state setup, and Win32 display/input integration.

Sources: `src/module.c:1-94`[], `src/ctors.c:1-91`[], `src/window.c:1-179`[]

---

## 1. Module Loading and Execution (`src/module.c`)

A recompiled PSP module requires its binary image (code, data, constants) mapped into guest memory, along with metadata normally supplied by the PSP PRX loader. The module loader parses decrypted ELF-PRX modules, extracts program headers (`PT_LOAD`), maps memory ranges, parses module information (`SceModuleInfo`), and sets up initial thread registers.

### Key Functions and Data Structures

- `psp_module`: Struct defining module properties including link base, image end, entry point, `$gp`, constructor table pointer, and constructor count [include/psprecomp/module.h:12-19]().
- `psp_module_load(const char *path, uint32_t span, psp_module *m)`: Opens the binary, verifies the ELF magic header (`\x7FELF`), parses the first `PT_LOAD` program header, maps memory via `psp_mem_map_module()`, writes the block into guest memory via `psp_mem_write_block()`, extracts the entry point (`e_entry`), resolves `$gp` from `SceModuleInfo`, and invokes constructor discovery [src/module.c:17-72]().
- `psp_module_start(const psp_module *m)`: Initializes CPU registers (`$gp`, `$sp`, `$a0`, `$a1`, `$k0`), sets up thread-local storage / reent pointer structures (`TCB_ADDR`, `REENT_ADDR`), executes discovered constructors, and invokes the module entry point (`m->entry`) [src/module.c:83-93]().

```mermaid
graph TD
    A["ELF File path"] --> B["psp_module_load"]
    B --> C["Verify ELF Magic & PT_LOAD"]
    C --> D["psp_mem_map_module"]
    D --> E["psp_mem_write_block"]
    E --> F["Extract SceModuleInfo & $gp"]
    F --> G["psp_ctors_find"]
    G --> H["psp_module Struct Populated"]
    H --> I["psp_module_start"]
    I --> J["Initialize Registers & Thread Blocks"]
    J --> K["psp_ctors_run"]
    K --> L["psp_call_from_host m->entry"]
```
*Sources: `src/module.c:17-93`[], `include/psprecomp/module.h:12-30`[]*

Sources: `src/module.c:1-94`[], `include/psprecomp/module.h:1-32`[]

---

## 2. Static Constructor Discovery and Execution (`src/ctors.c`)

On the PSP, C++ global constructors are registered in a null-terminated array of function pointers walked by `crt0` during module initialization. In recompiled binaries, `crt0` is absent because execution begins directly via host-to-guest calls into the recompiled translation units. Without constructor execution, global objects remain uninitialized, leading to infinite loops on self-referential linked lists or null pointer dispatches via zeroed vtables.

### Constructor Discovery Heuristics

Because decrypted binaries lack section headers, constructor tables must be discovered heuristically. Virtual function tables (`vtables`) share an identical binary shape (runs of read-only code pointers). The discovery implementation (`psp_ctors_find`) relies on:
1. **Null-termination**: Constructor tables end with a 4-byte zero entry. Vtables are typically followed by other data structures [src/ctors.c:17-39]().
2. **Code Range Validation**: Pointers within the table must fall strictly within the valid code segment bounds (`[code_lo, code_hi)`) and be 4-byte aligned [src/ctors.c:56-58]().
3. **Locality and Length Filtering**: Candidates shorter than 2 entries or longer than 4096 entries are rejected, selecting the longest valid candidate table [src/ctors.c:60-63]().

### Key Functions

- `psp_ctors_find(uint32_t lo, uint32_t hi, uint32_t code_lo, uint32_t code_hi, uint32_t *out_addr, int *out_count)`: Scans memory range `[lo, hi)` for null-terminated runs of pointers pointing into `[code_lo, code_hi)` [src/ctors.c:48-74]().
- `psp_ctors_run(uint32_t table)`: Walks the validated constructor table, zeroes `$ra` (`psp_cpu.r[PSP_REG_RA] = 0`) to prevent stale return address contamination, and executes each entry via `psp_call_from_host(fn)` [src/ctors.c:76-90]().

```mermaid
graph TD
    A["psp_ctors_find"] --> B["Scan memory range [lo, hi]"]
    B --> C["Read pointer v = psp_read32(p)"]
    C --> D{"v == 0 or out of code bounds?"}
    D -- Yes --> E["End of candidate run, check length n >= 2"]
    D -- No --> F["Increment n, advance p += 4"]
    F --> C
    E --> G{"n > best_count?"}
    G -- Yes --> H["Store best_addr = a, best_count = n"]
    G -- No --> I["Continue scan"]
    H --> I
    I --> J["psp_ctors_run"]
    J --> K["Iterate table entries"]
    K --> L["Clear $ra register"]
    L --> M["psp_call_from_host(fn)"]
```
*Sources: `src/ctors.c:48-90`[], `include/psprecomp/ctors.h:7-16`[]*

Sources: `src/ctors.c:1-91`[], `include/psprecomp/ctors.h:1-17`[]

---

## 3. Host Window and Input Subsystem (`src/window.c`)

The host window and input layer (`src/window.c`) provides a native Win32/GDI/XInput display and control backend. It runs on a dedicated background thread, decoupled from the main recompiled game execution loop.

### Architecture and Rendering Loop

- **Thread Isolation**: `psp_window_start()` spawns a worker thread executing `window_main()` [src/window.c:119-155](). It registers the `psprecomp_window` window class, sets process DPI awareness (`SetProcessDPIAware()`), and calculates scaled window dimensions maintaining the PSP's native `480x272` aspect ratio [src/window.c:121-144]().
- **Timer and Paint Pipeline**: A 16 ms timer (`SetTimer(h, 1, 16, NULL)`) triggers `WM_TIMER` messages, polling controllers and refreshing the client area via `InvalidateRect()` [src/window.c:104-111, 145](). The `paint()` function reads the PSP front buffer using `psp_display_read()`, swizzles color formats (`0xAABBGGRR` to BGRA DIB), and stretches pixels using `StretchDIBits()` with nearest-neighbor filtering (`COLORONCOLOR`) [src/window.c:66-100]().

### Input Mapping

Input polling aggregates both keyboard inputs (`keyboard()`) and the first connected XInput controller (`pad()`) into PSP button bitmasks (`SceCtrlData.Buttons`) and analog stick coordinates (`0..255`, centered at 128) [src/window.c:28-64](). Input state is pushed to the HLE controller subsystem via `psp_ctrl_set()` [src/window.c:108]().

| Keyboard Key | XInput Controller | PSP Control Bit / Axis |
| :--- | :--- | :--- |
| Arrow Keys | D-Pad | `B_UP`, `B_RIGHT`, `B_DOWN`, `B_LEFT` |
| `Z` | Button A | `B_CROSS` |
| `X` | Button B | `B_CIRCLE` |
| `A` | Button X | `B_SQUARE` |
| `S` | Button Y | `B_TRIANGLE` |
| `Q` / `W` | L/R Bumpers or Triggers | `B_L` / `B_R` |
| `Enter` | Start Button | `B_START` |
| `Backspace` | Back Button | `B_SELECT` |
| *(None)* | Left Analog Stick | PSP Analog Stick (`X, Y`) |

Sources: `src/window.c:1-179`[], `include/psprecomp/window.h:1-32`[]

---

# Page: HLE Firmware Layer

# HLE Firmware Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/hle.h](include/psprecomp/hle.h)
- [src/hle/hle.c](src/hle/hle.c)
- [src/hle/power.c](src/hle/power.c)
- [src/hle/sysmem.c](src/hle/sysmem.c)

</details>



## Purpose and Scope

The High-Level Emulation (HLE) firmware layer provides software implementations of PSP OS services, modules, and kernel primitives. Because a statically recompiled game runs directly on host CPU hardware, it does not interact with physical PSP hardware; instead, it relies on an import table of function stubs identified by **NIDs** (the first four bytes of the SHA-1 hash of the function name) `[include/psprecomp/hle.h:1-17]()`. 

The `src/hle` directory and `include/psprecomp/hle.h` define the dispatch structures, argument unpacking mechanisms, and subsystem registration APIs that back these firmware calls. For detailed information on specific subsystems, refer to the child pages linked below.

```mermaid
graph TD
    subgraph "Code Entity Space"
        HLE_H[include/psprecomp/hle.h] --> HLE_C[src/hle/hle.c]
        HLE_C --> SYSMEM[src/hle/sysmem.c]
        HLE_C --> POWER[src/hle/power.c]
        HLE_C --> DISPATCH[psp_hle_call]
        SYSMEM --> ALLOC[psp_sysmem_alloc]
        POWER --> POWREG[hle_PowerRegisterCallback]
    end

    subgraph "Natural Language Space"
        API["NID Registration"] --> HLE_C
        MEM["User Memory Allocator"] --> SYSMEM
        PWR["Power Callback Slots"] --> POWER
    end
```
Sources: `include/psprecomp/hle.h:1-169()`, `src/hle/hle.c:1-161()`, `src/hle/sysmem.c:1-56()`, `src/hle/power.c:96-101()`

---

## 4.1 HLE Dispatch and Calling Convention

The HLE dispatch mechanism maps incoming NIDs to native C handler functions via `psp_hle_register()` and executes them through `psp_hle_call()` `[include/psprecomp/hle.h:35-41]()`. Functions use the MIPS o32 calling convention adapted for HLE: arguments are fetched using `psp_arg(n)` (which handles register arguments in `$a0`-`$a3`, extended arguments in `$t0`-`$t3`, and stack spills), and return values are set using `psp_ret(v)` `[include/psprecomp/hle.h:15-106]()`.

This subsystem also tracks unimplemented NIDs, records zero-returning call history to aid debugging wild pointers, and maintains execution statistics `[include/psprecomp/hle.h:43-74()`, `src/hle/hle.c:131-161]()`.

For details, see [HLE Dispatch and Calling Convention](#4.1).

```mermaid
graph TD
    subgraph "Code Entity Space"
        CALL[psp_hle_call] --> FIND[Search g_entry Table]
        FIND -->|Found| EXEC[Invoke psp_hle_fn]
        FIND -->|Not Found| UNIMPL[Log Unimplemented NID]
        EXEC --> RET[psp_ret]
    end

    subgraph "Natural Language Space"
        GuestCall["Guest Import Stub"] --> CALL
        Diagnostics["Zero-Return History & Stats"] --> UNIMPL
    end
```
Sources: `include/psprecomp/hle.h:31-74()`, `src/hle/hle.c:23-161()`

---

## 4.2 Memory and Power Subsystems

Memory allocation is managed by `SysMemUserForUser`, offering placement policies (`PSP_SMEM_Low`, `PSP_SMEM_High`, `PSP_SMEM_Addr`, etc.) with 256-byte granularity blocks tied to unique UIDs `[src/hle/sysmem.c:1-128]()`. The power subsystem (`scePower`) manages callback registration slots for events such as battery status or power state transitions `[src/hle/power.c:1-101]()`.

For details, see [Memory and Power Subsystems](#4.2).

Sources: `src/hle/sysmem.c:1-194()`, `src/hle/power.c:1-102()`

---

## 4.3 Thread Manager and Scheduling

`ThreadManForUser` handles PSP multithreading primitives, including threads, semaphores, event flags, variable pool memory (VPLs), and callbacks. It implements a baton handover model and supports an optional real-threads execution mode `[include/psprecomp/hle.h]()`.

For details, see [Thread Manager and Scheduling](#4.3).

Sources: `include/psprecomp/hle.h:1-169()`

---

## 4.4 Interrupts and Misc Services

The interrupt manager (`intrman`) handles sub-interrupt handlers and tick dispatch. Miscellaneous services include control pad input (`sceCtrl`), standard I/O, utility modules, and process exit handling `[include/psprecomp/hle.h:162-169]()`.

For details, see [Interrupts and Misc Services](#4.4).

Sources: `include/psprecomp/hle.h:162-169()`

---

## 4.5 Graphics: GE, Display and Renderer

The graphics subsystem handles Graphics Engine (GE) display list decoding, hardware rasterization, texture management (including CLUT and DXT compression formats), framebuffer management, and host rendering backends `[include/psprecomp/hle.h:138-155]()`.

For details, see [Graphics: GE, Display and Renderer](#4.5).

Sources: `include/psprecomp/hle.h:138-155()`

---

## 4.6 Audio and File I/O

Audio services (`sceSasCore`) process ADPCM audio voices and mixing, while file I/O (`iofilemgr`) manages virtual file system rooting, file descriptors, and stream operations `[include/psprecomp/hle.h:156-167]()`.

For details, see [Audio and File I/O](#4.6).

Sources: `include/psprecomp/hle.h:156-167()`

---

# Page: HLE Dispatch and Calling Convention

# HLE Dispatch and Calling Convention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/hle.h](include/psprecomp/hle.h)
- [src/hle/hle.c](src/hle/hle.c)
- [src/hle/power.c](src/hle/power.c)
- [src/hle/sysmem.c](src/hle/sysmem.c)
- [tests/test_hle.c](tests/test_hle.c)

</details>



## Purpose and Scope
This page details the High-Level Emulation (HLE) architecture in `psprecomp`, focusing on how firmware entry points are registered, identified via NIDs, dispatched, and how arguments are passed according to the modified MIPS o32 calling convention used by the PlayStation Portable (PSP). It covers the core dispatch logic (`psp_hle_call`), argument extraction (`psp_arg`), return values (`psp_ret`), and telemetry systems such as zero-return tracking and unimplemented call throttling.

Sources: `[include/psprecomp/hle.h:1-17]()`, `[src/hle/hle.c:1-161]()`

---

## 1. Firmware NIDs and Registration Architecture
PSP binaries invoke OS and library routines via import stubs. Each function is identified by a **NID** (Name ID), defined as the first four bytes of the little-endian SHA-1 hash of the function's ASCII name. 

The runtime maintains a static table of registered functions inside `src/hle/hle.c`:
- `g_entry`: An array of `psp_hle_entry` structures storing the NID, library name, and function name `[src/hle/hle.c:12-12]()`.
- `g_fn`: A parallel array of function pointers (`psp_hle_fn`) mapping to the C implementation `[src/hle/hle.c:13-13]()`.
- `g_calls`: Per-entry invocation counters `[src/hle/hle.c:15-15]()`.

Functions are registered using `psp_hle_register()` or `psp_hle_register_unnamed()` (for observed NIDs whose exact names remain unknown) `[include/psprecomp/hle.h:35-36](), [src/hle/hle.c:23-51]()`. The test suite (`tests/test_hle.c`) enforces self-verification of the registered table: every named entry's NID is checked against the computed SHA-1 hash of its declared string `[tests/test_hle.c:85-107]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A[""sceKernelAllocPartitionMemory""] -->|"SHA-1 Hash"| B[""NID 0x237DBD4F""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["psp_hle_register(nid, lib, name, fn)"]
        C --> D["g_entry[] array"]
        C --> E["g_fn[] array"]
        F["psp_hle_call(nid)"| --> G["Linear Scan over g_entry"]
        G --> H["g_fn[i]() Execution"]
    end

    Sources: [include/psprecomp/hle.h:31-36](), [src/hle/hle.c:23-51](), [tests/test_hle.c:85-107]()
```

Sources: `[include/psprecomp/hle.h:31-38]`, `[src/hle/hle.c:23-51]`, `[tests/test_hle.c:85-107]()`

---

## 2. Calling Convention and Argument Access (`psp_arg` / `psp_ret`)
PSP firmware stubs closely follow the MIPS o32 calling convention, but with a specific optimization regarding argument spilling. 

In standard o32, arguments 0 through 3 are passed in registers `$a0` through `$a3` (`PSP_REG_A0` to `PSP_REG_A3`), while arguments 5 and beyond are pushed to the stack. However, PSP firmware stubs load arguments 5 through 8 into temporary registers `$t0` through `$t3` (`PSP_REG_T0` to `PSP_REG_T3`) within the delay slot of the jump instruction, rather than spilling them to stack offset `sp+16` `[include/psprecomp/hle.h:84-99]`.

The `psp_arg(int n)` helper handles this discrepancy:
- `n < 4`: Fetches from `$a0`–`$a3` (`psp_cpu.r[PSP_REG_A0 + n]`).
- `4 <= n < 8`: Fetches from `$t0`–`$t3` (`psp_cpu.r[PSP_REG_T0 + (n - 4)]`).
- `n >= 8`: Reads from guest memory at `sp + (n * 4)` (`psp_read32`).

Return values are written to `$v0` (`PSP_REG_V0`) via `psp_ret(uint32_t v)` `[include/psprecomp/hle.h:100-106]()`.

```mermaid
graph TD
    Start["psp_arg(n)"] --> Check{""n value""}
    Check -->|""0 <= n < 4""| RegA["Read $a0 - $a3\npsp_cpu.r[PSP_REG_A0 + n]"]
    Check -->|""4 <= n < 8""| RegT["Read $t0 - $t3\npsp_cpu.r[PSP_REG_T0 + n - 4]"]
    Check -->|""n >= 8""| Stack["Read Stack Memory\npsp_read32(sp + n * 4)"]

    Sources: [include/psprecomp/hle.h:100-104]()
```

Sources: `[include/psprecomp/hle.h:80-107]()`

---

## 3. Dispatch Execution and Zero-Return Tracking
When compiled guest code or runtime routines encounter an imported firmware call, control passes to `psp_hle_call(uint32_t nid)` `[include/psprecomp/hle.h:41](), [src/hle/hle.c:131-141]()`.

```mermaid
graph TD
    Call["psp_hle_call(nid)"] --> Loop{{"Search g_entry[] for nid"}}
    Loop -->|Found| Inc["Increment g_calls[i]"]
    Inc --> Exec["Invoke g_fn[i]()"]
    Exec --> CheckV0{"psp_cpu.r[PSP_REG_V0] == 0?"}
    CheckV0 -->|Yes| Zero["note_zero(nid, name)\nRecord in g_zero ring buffer"]
    CheckV0 -->|No| Return["Return to Caller"]
    Zero --> Return
    Loop -->|Not Found| Unimpl["Log Unimplemented Call\nIncrement g_unimpl_total"]

    Sources: [src/hle/hle.c:78-91](), [src/hle/hle.c:131-161]()
```

Because zero is frequently misinterpreted by game engines as a valid null pointer or base address, `psprecomp` tracks every zero-returning HLE call in a rolling history ring buffer (`g_zero`, capacity 16) as well as an absolute counter (`g_zero_n`) `[src/hle/hle.c:78-91]()`. This assists in debugging wild-pointer crashes caused by failing or stubbed firmware functions.

Sources: `[src/hle/hle.c:70-141]()`

---

## 4. Unimplemented Tracking, Throttling, and Diagnostics
When a requested NID is absent from `g_entry`, `psp_hle_call()` handles it as an unimplemented firmware call `[src/hle/hle.c:142-161]()`:
1. It increments `g_unimpl_total` and tracks distinct unhandled NIDs in `g_unimpl[]` (up to `UNIMPL_DISTINCT` slots) `[src/hle/hle.c:18-21](), [src/hle/hle.c:152-158]()`.
2. To prevent log spam during tight game loops (such as games spinning on version queries or profiling hooks), stderr output is throttled by `UNIMPL_LOGGED` (8 prints maximum per run) `[src/hle/hle.c:127-130](), [src/hle/hle.c:159-161]()`.
3. Unimplemented calls return `0` in `$v0` rather than aborting, allowing advisory routines to fail gracefully without crashing the entire guest application `[src/hle/hle.c:148-151]()`.

Diagnostic functions exposed in `include/psprecomp/hle.h` include:
- `psp_hle_unimplemented_calls()`: Total count of unhandled invocations `[include/psprecomp/hle.h:50]()`.
- `psp_hle_dump_counts()`: Dumps execution counts per firmware function, ordered by frequency `[include/psprecomp/hle.h:57-59]()`.
- `psp_hle_dump_recent()`: Prints recent zero-returning calls to audit potential handle or pointer failures `[include/psprecomp/hle.h:74]()`.

Sources: `[include/psprecomp/hle.h:39-75]`, `[src/hle/hle.c:119-161]()`

---

# Page: Memory and Power Subsystems

# Memory and Power Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hle/hle.c](src/hle/hle.c)
- [src/hle/power.c](src/hle/power.c)
- [src/hle/sysmem.c](src/hle/sysmem.c)

</details>



This page details the implementation of the user-memory allocator (`SysMemUserForUser`) and the power management callback slots (`scePower`) within the high-level emulation (HLE) firmware layer (`src/hle/`). These subsystems provide fundamental services required by PSP executables immediately upon startup, governing memory partition allocation, placement policies, block UIDs, and power event registration slots.

---

## 1. Memory Subsystem (`SysMemUserForUser`)

The PSP user-memory allocator tracks allocations via a static array of memory blocks and handles requests based on specific placement policies [src/hle/sysmem.c:20-41](). Game engines rely heavily on these placement policies to segregate long-lived allocations from temporary scratch heaps.

### Data Structures and Heap Bounds

The allocator manages up to `512` active blocks via the `mem_block` structure [src/hle/sysmem.c:27-36]():
* `uid`: Unique identifier starting at `0x00010000u` [src/hle/sysmem.c:28]().
* `addr`: Base virtual address of the allocated block [src/hle/sysmem.c:32]().
* `size`: Rounded block size in 256-byte granules [src/hle/sysmem.c:33,125]().
* `name`: Assigned block name [src/hle/sysmem.c:34]().
* `used`: Active status flag [src/hle/sysmem.c:35]().

The default user heap begins at `0x08C00000u` (leaving low memory for the loaded module code starting at `0x08800000u`) and extends to the top of RAM (`PSP_RAM_BASE + PSP_RAM_SIZE`) [src/hle/sysmem.c:42-46]().

### Placement Policies and Core Routines

`hle_AllocPartitionMemory` handles allocation requests (`AllocPartition`) by parsing arguments for the allocation type, size, and alignment constraints [src/hle/sysmem.c:150-183](). Supported placement policies include:
* `PSP_SMEM_Low` (0) and `PSP_SMEM_LowAligned` (3): First-fit search walking upward from `g_heap_lo` [src/hle/sysmem.c:21-24,82-97,173]().
* `PSP_SMEM_High` (1) and `PSP_SMEM_HighAligned` (4): First-fit search walking downward from `g_heap_hi` [src/hle/sysmem.c:22-25,100-115,175]().
* `PSP_SMEM_Addr` (2): Explicit target address validation ensuring it falls within the heap bounds and does not overlap existing allocations [src/hle/sysmem.c:23,176-179]().

```mermaid
graph TD
    subgraph "HLE Memory Dispatch"
        GuestCall["guest call: AllocPartitionMemory"] --> HleAlloc["hle_AllocPartitionMemory src/hle/sysmem.c:150"]
    end
    subgraph "Policy Routing"
        HleAlloc --> CheckType{"type selector src/hle/sysmem.c:171"}
        CheckType -->|PSP_SMEM_Low| PlaceLow["place_low src/hle/sysmem.c:82"]
        CheckType -->|PSP_SMEM_High| PlaceHigh["place_high src/hle/sysmem.c:100"]
        CheckType -->|PSP_SMEM_Addr| CheckAddr["validate target addr src/hle/sysmem.c:177"]
    end
    subgraph "Allocation & Tracking"
        PlaceLow --> AllocSlot["alloc_slot src/hle/sysmem.c:63"]
        PlaceHigh --> AllocSlot
        CheckAddr --> AllocSlot
        AllocSlot --> ReturnUID["assign UID & return addr src/hle/sysmem.c:190"]
    end
```

Sources: [src/hle/sysmem.c:20-194]()

---

## 2. Power Subsystem (`scePower`)

The `scePower` HLE layer implements power event callback slots [src/hle/power.c:1-18](). Because the emulation environment does not simulate physical batteries, chargers, or suspend states, registered callbacks are never asynchronously triggered by real power events [src/hle/power.c:5-10]. However, correct slot management is mandatory because games query and store slot identifiers during initialization [src/hle/power.c:10-18].

### Slot Management and Auto-Allocation

The subsystem maintains an array of up to `16` callback slots (`MAX_POWER_SLOTS`) [src/hle/power.c:26-29]():
* `hle_PowerRegisterCallback`: Handles registration requests [src/hle/power.c:40-81](). It validates the callback UID via `psp_callback_valid` [src/hle/power.c:45]().
* If the slot argument is `-1`, the kernel scans `g_slot` for the first available index, stores the callback ID (`cbid`), increments `g_registered`, and returns the allocated slot index [src/hle/power.c:51-58]().
* If a specific slot is requested, bounds and availability are checked before binding [src/hle/power.c:64-77](). Conflicting or out-of-range registrations return error codes such as `SCE_KERNEL_ERROR_UNKNOWN_UID` or `SCE_KERNEL_ERROR_ILLEGAL_ARGUMENT` [src/hle/power.c:45-76]().
* `hle_PowerUnregisterCallback`: Clears the specified slot index and returns `SCE_KERNEL_ERROR_OK` [src/hle/power.c:83-94]().

```mermaid
graph TD
    subgraph "Power Dispatch"
        PowerCall["guest call: scePowerRegisterCallback"] --> HlePower["hle_PowerRegisterCallback src/hle/power.c:40"]
    end
    subgraph "Validation"
        HlePower --> ValidateCB{"psp_callback_valid src/hle/power.c:45"}
        ValidateCB -->|Invalid| ReturnError["SCE_KERNEL_ERROR_UNKNOWN_UID src/hle/power.c:47"]
        ValidateCB -->|Valid| CheckSlot{"slot == -1 ? src/hle/power.c:51"}
    end
    subgraph "Slot Assignment"
        CheckSlot -->|Yes| AutoPick["scan g_slot for free index src/hle/power.c:52"]
        CheckSlot -->|No| CheckSpecific["verify slot bounds & availability src/hle/power.c:64"]
        AutoPick --> RegisterSuccess["store cbid, return slot index src/hle/power.c:54"]
        CheckSpecific --> RegisterSuccess
    end
```

Sources: [src/hle/power.c:1-100]()

---

# Page: Thread Manager and Scheduling

# Thread Manager and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [docs/THREADING.md](docs/THREADING.md)
- [include/psprecomp/cpu.h](include/psprecomp/cpu.h)
- [src/hle/host_thread.h](src/hle/host_thread.h)
- [src/hle/sascore.c](src/hle/sascore.c)
- [src/hle/threadman.c](src/hle/threadman.c)
- [tests/test_scheduler.c](tests/test_scheduler.c)
- [tests/test_thread_lifecycle.c](tests/test_thread_lifecycle.c)

</details>



### Purpose and Scope
This page details the implementation of `ThreadManForUser` within the HLE firmware layer (`src/hle/threadman.c`) [src/hle/threadman.c:1-61](). It covers PSP thread lifecycles, synchronization primitives (semaphores, event flags, variable pool memory (VPL), callbacks), the baton handover execution model, host thread adapters (`src/hle/host_thread.h`) [src/hle/host_thread.h:1-145](), and the experimental cooperative real-threads option governed by `PSPRECOMP_REAL_THREADS` [docs/THREADING.md:1-22]().

---

## 1. Execution Models: Inline vs. Real Threads

`psprecomp` supports two distinct threading execution models, controlled at build time via the `PSPRECOMP_REAL_THREADS` CMake option [docs/THREADING.md:1-22]():

- **Default (Inline Mode)**: `sceKernelStartThread` runs the guest thread entry function synchronously (inline) on the caller's stack and register context, returning only after the thread execution completes [docs/THREADING.md:1-8](). Unsatisfied waits immediately report a timeout without yielding to other threads [docs/THREADING.md:1-8]().
- **Opt-in (Real Threads Mode)**: Enabled via `-DPSPRECOMP_REAL_THREADS=ON` [docs/THREADING.md:1-17](). Each guest thread receives a dedicated host thread (allocated via `host_thread_create`) and a 16 MiB host stack (`HOST_STACK_BYTES`) [src/hle/threadman.c:16-20,90](). `sceKernelStartThread` returns immediately, allowing the creator to post work to a worker thread before it executes [docs/THREADING.md:23-28]().

```mermaid
graph TD
    A["sceKernelStartThread"] --> B{PSPRECOMP_REAL_THREADS}
    B -- "OFF (Inline)" --> C["Run Entry Synchronously Inline"]
    B -- "ON (Host Threads)" --> D["Spawn host_thread via host_thread_create"]
    D --> E["Return control to caller"]
    D --> F["Worker runs concurrently under baton handover"]

    subCode:[src/hle/threadman.c and docs/THREADING.md]
```
*Sources: [src/hle/threadman.c:16-20](), [docs/THREADING.md:1-22]()*, [src/hle/host_thread.h:83-94]()

---

## 2. Thread State, UIDs, and Synchronization Primitives

The thread manager allocates fixed-capacity pools for system objects initialized from `UID_BASE` (`0x00040000u`) [src/hle/threadman.c:78-82]():

- `MAX_THREADS` (128) [src/hle/threadman.c:78]()
- `MAX_SEMAS` (128) [src/hle/threadman.c:79]()
- `MAX_FLAGS` (128) [src/hle/threadman.c:80]()
- `MAX_CBS` (64) [src/hle/threadman.c:81]()

Thread states are tracked using standard PSP lifecycle states: `TH_DORMANT`, `TH_READY`, `TH_RUNNING`, and `TH_SUSPENDED` [src/hle/threadman.c:92](). Parked threads specify their wait target via `wait_kind` (`W_NONE`, `W_SLEEP`, `W_DELAY`, `W_SEMA`, `W_FLAG`, `W_THREAD_END`, `W_VPL`) [src/hle/threadman.c:96]() to ensure wakeups are targeted correctly (e.g., signalling a semaphore does not wake a thread waiting on a thread termination) [src/hle/threadman.c:93-96]().

```mermaid
graph TD
    ThreadState["Thread Life Cycle State Machine"] --> Dormant["TH_DORMANT"]
    Dormant -->|sceKernelStartThread| Ready["TH_READY"]
    Ready -->|CPU Baton Acquisition| Running["TH_RUNNING"]
    Running -->|sceKernelSuspendThread| Suspended["TH_SUSPENDED"]
    Running -->|Wait or Yield| Ready
    Running -->|sceKernelExitThread| Dormant

    subCode:[src/hle/threadman.c:92]
```
*Sources: [src/hle/threadman.c:92-96](), [tests/test_scheduler.c:60-94]()*, [tests/test_thread_lifecycle.c:84-97]()

---

## 3. The Baton Handover Model and Virtual Clock

Because the MIPS Allegrex CPU is single-core and guest functions operate over a shared global register file (`psp_cpu`), `psprecomp` uses an explicit CPU handover ("baton") model [src/hle/threadman.c:16-30]().

- **CPU Ownership**: Whoever holds the baton owns `psp_cpu`. A thread relinquishing the CPU saves its register context into its own `ctx` structure (`psp_cpu_state`) and reloads the incoming thread's context [src/hle/threadman.c:26-30,132]().
- **Virtual Clock**: Time is virtualized via `park_us()`, advancing the internal clock by the duration requested by the guest [src/hle/threadman.c:45-51](). Unbounded waits check conditions iteratively per tick (`TICK_US`, capped by `REAL_TICK_US` to prevent real-time stalls during debugging) [src/hle/threadman.c:35-51,86-87]().

```mermaid
graph TD
    A["Active Guest Thread"] -->|Calls WaitSema / SleepThread| B["park_us() function"]
    B --> C["Save psp_cpu into thread->ctx"]
    C --> D["Release host condition lock wlock"]
    D --> E["Select next ready thread or yield"]
    E --> F["Load incoming thread->ctx into psp_cpu"]
    F --> G["Acquire baton & resume execution"]

    subCode:[src/hle/threadman.c:26-34]
```
*Sources: [src/hle/threadman.c:16-51](), [src/hle/host_thread.h:37-66](), [tests/test_scheduler.c:60-78]()

---

## 4. Host Stack Allocation and Context Management

Recompiled PSP functions are compiled into native C functions sharing a single host call stack [src/hle/threadman.c:53-61](). 

- **Host Stack Size**: Each guest thread is allocated a host stack of `HOST_STACK_BYTES` (16 MiB) to accommodate host call frames expanding from recompiled MIPS procedures [src/hle/threadman.c:53-61,90]().
- **Guest Stack Preservation**: The guest stack pointer (`$sp`) points to the guest memory space allocated by the firmware, preserving native guest stack overflow semantics [src/hle/threadman.c:58-61]().
- **Platform Abstraction**: Host synchronization primitives (`host_mutex`, `host_cond`, `host_thread`) are abstracted in `src/hle/host_thread.h` [src/hle/host_thread.h:23-45] to support both Windows (`SRWLOCK`, `CONDITION_VARIABLE`, `_beginthreadex`) [src/hle/host_thread.h:23-98]() and POSIX (`pthread_mutex_t`, `pthread_cond_t`, `pthread_create`) [src/hle/host_thread.h:103-143]().

```mermaid
graph TD
    HostAdapter["host_thread.h Platform Layer"] -->|Windows Build| WinAPI["SRWLOCK & CONDITION_VARIABLE"]
    HostAdapter -->|POSIX Build| PosixAPI["pthread_mutex_t & pthread_cond_t"]
    
    WinAPI --> WinImpl["host_thread_create via _beginthreadex"]
    PosixAPI --> PosixImpl["host_thread_create via pthread_create"]

    WinImpl --> ThreadMan["threadman.c Management"]
    PosixImpl --> ThreadMan

    subCode:[src/hle/host_thread.h:23-144]
```
*Sources: [src/hle/host_thread.h:23-144](), [src/hle/threadman.c:134-146](), [docs/THREADING.md:30-36]()

---

# Page: Interrupts and Misc Services

# Interrupts and Misc Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hle/intrman.c](src/hle/intrman.c)
- [src/hle/misc.c](src/hle/misc.c)

</details>



The purpose and scope of this page cover the implementation of the PSP Interrupt Manager (`intrman`) and the collection of miscellaneous HLE utility modules housed in `src/hle/misc.c`. These components provide critical runtime support required by guest applications and their C runtimes (such as `newlib` reentrancy initialization, interrupt critical sections, libc time/clock services, pad input controls, audio channel reservations, and clean exit handling).

---

## 4.4.1 Interrupt Manager (`intrman`) and Tick Dispatch

The Interrupt Manager manages sub-interrupt handlers registration, enabling/disabling, and tick-based delivery. Because there is no standalone hardware timer or preemptive scheduler thread running asynchronously in `psprecomp`, interrupts are delivered synchronously at guest wait points (such as `SleepThread`, `DelayThread`, or VBlank waits via `psp_intr_tick()`). 

### Data Structures and Registration

Interrupt handlers are stored in a fixed-size array of `psp_subintr` structures defined in `src/hle/intrman.c`. Up to `MAX_SUBINTR` (64) simultaneous registrations are supported.

- `psp_subintr`: Struct tracking the interrupt line, sub-interrupt ID, handler function pointer (`uint32_t handler`), user argument (`uint32_t arg`), enabled status, and usage flag [src/hle/intrman.c:43-50]().
- `hle_RegisterSubIntrHandler()`: Registers or replaces a sub-interrupt handler for a given `(intr, subintr)` pair [src/hle/intrman.c:75-98](). Re-registration resets its `enabled` state to `0` [src/hle/intrman.c:81-83]().
- `hle_EnableSubIntr()`: Enables a registered sub-interrupt handler and returns its previous enable state [src/hle/intrman.c:102-108]().
- `hle_ReleaseSubIntrHandler()`: Unregisters a sub-interrupt handler by clearing its `used` flag [src/hle/intrman.c:110-115]().

### Tick Dispatch and Reentrancy Control

Interrupts are delivered via `psp_intr_tick()`, which iterates through active sub-interrupt handlers [src/hle/intrman.c:129-170](). 

- **Reentrancy Guard**: Handlers frequently execute wait operations or re-enter firmware calls. A static flag `g_delivering` prevents recursive interrupt delivery [src/hle/intrman.c:56, 135-137]().
- **Resolution Check**: Before invoking a handler, `psp_lookup()` verifies that the handler address points to a valid recompiled function [src/hle/intrman.c:143](). Unresolved handlers increment `g_unresolved` and log an error to `stderr` up to `INTR_LOG` times [src/hle/intrman.c:41, 148-155]().
- **Execution Context**: CPU registers are saved (`psp_cpu_state saved = psp_cpu`) and populated with arguments (`$a0 = subintr`, `$a1 = arg`), `$ra` is zeroed, and the handler is invoked via `psp_call_from_host()` before restoring the previous CPU state [src/hle/intrman.c:159-164]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    A["psp_intr_tick"] --> B{"g_delivering or intr_disabled?"}
    B -- "Yes" --> C["Return"]
    B -- "No" --> D["Loop MAX_SUBINTR"]
    D --> E{"Handler Used & Enabled?"}
    E -- "Yes" --> F["psp_lookup(s->handler)"]
    F --> G{"Resolved?"}
    G -- "No" --> H["Log Unresolved & Continue"]
    G -- "Yes" --> I["Save psp_cpu"]
    I --> J["Set r[A0]=subintr, r[A1]=arg, r[RA]=0"]
    J --> K["psp_call_from_host(s->handler)"]
    K --> L["Restore psp_cpu"]
    end
```
*Diagram 1: Interrupt Tick Dispatch Flow bridging Natural Language Space to Code Entity Space.*

Sources: `src/hle/intrman.c`

---

## 4.4.2 Miscellaneous Firmware Services (`misc.c`)

`src/hle/misc.c` aggregates several small firmware libraries that lack standalone subsystems: `Kernel_Library`, `UtilsForUser`, `StdioForUser`, `sceSuspendForUser`, `LoadExecForUser`, and `ModuleMgrForUser`.

### Kernel Library and Critical Sections
- `hle_CpuSuspendIntr()`: Suspends interrupts by calling `psp_threadman_intr_suspend()` and returning the cookie token to the guest [src/hle/misc.c:24-26]().
- `hle_CpuResumeIntr()`: Resumes interrupts by passing the cookie to `psp_threadman_intr_resume()` [src/hle/misc.c:28-31]().

### UtilsForUser and Libc Support
- `hle_CacheOp()`: Implemented as a stub returning `SCE_KERNEL_ERROR_OK`, because recompiled code and the GE share a flat host backing store requiring no manual cache line synchronization [src/hle/misc.c:35-38]().
- `hle_LibcTime()`: Returns system time via `time(NULL)` and updates an optional output pointer [src/hle/misc.c:40-45]().
- `hle_LibcClock()`: Derives CPU clock ticks from host `clock()` scaled to microseconds to prevent pacing issues or hangs in guest loops [src/hle/misc.c:47-53]().
- `hle_LibcGettimeofday()`: Populates POSIX `timeval` structures [src/hle/misc.c:55-63]().
- `hle_GetGPI()`: General-purpose I/O pin stub returning `0` [src/hle/misc.c:65-66]().

### Stdio, Suspend, LoadExec, and ModuleMgr
- **StdioForUser**: `hle_Stdin`, `hle_Stdout`, and `hle_Stderr` return file descriptors `0`, `1`, and `2` respectively, which are recognized by `sceIoWrite` [src/hle/misc.c:68-72]().
- **sceSuspendForUser**: `hle_ok` returns `SCE_KERNEL_ERROR_OK` for power-management suspend stubs [src/hle/misc.c:74-76]().
- **LoadExecForUser**: `hle_ExitGame` sets the static flag `g_exit_requested` and logs an exit message [src/hle/misc.c:80-89](). `psp_exit_requested()` exposes this status to the host [src/hle/misc.c:81](). `hle_RegisterExitCallback` is stubbed [src/hle/misc.c:91]().
- **ModuleMgrForUser**: Implements module identity queries (`hle_GetModuleId`, `hle_GetModuleIdByAddress`, `hle_ModuleOk`) returning `PSP_MAIN_MODULE_ID` (`1`) to satisfy libc reentrancy and module ownership requirements [src/hle/misc.c:93-119]().

Sources: `src/hle/misc.c`

---

## 4.4.3 Controls and Audio Support (`sceCtrl` and `sceAudio`)

Input and basic audio channel reservations are also maintained inside `src/hle/misc.c`.

### Controller (`sceCtrl`)
- `psp_ctrl_set()`: Allows the host environment to inject controller state (`buttons`, analog stick coordinates `ax`, `ay`) into static variables `g_buttons`, `g_analog_x`, and `g_analog_y` [src/hle/misc.c:123-131]().
- `hle_ReadBufferPositive()`: Populates an array of `SceCtrlData` structures in guest memory with incrementing timestamps, button bitmasks, and analog coordinates [src/hle/misc.c:136-148]().

### Audio (`sceAudio`)
- `hle_ChReserve()`: Manages audio channel allocation across `AUDIO_CHANNELS` (8) based on requested channel index, sample counts, and formats [src/hle/misc.c:152-169]().
- `psp_audio_blocks()`: Returns `g_audio_blocks` telemetry counters [src/hle/misc.c:158]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    H1["psp_ctrl_set"] -->|Updates| S1["g_buttons / g_analog_x / g_analog_y"]
    H2["hle_ReadBufferPositive"] -->|Reads| S1
    H2 -->|Writes SceCtrlData| MEM["psp_write32 / psp_write8"]
    
    H3["hle_ChReserve"] -->|Allocates| CH["g_audio[AUDIO_CHANNELS]"]
    H4["hle_ExitGame"] -->|Sets| EX["g_exit_requested = 1"]
    end
```
*Diagram 2: Miscellaneous Service Routing bridging Natural Language Space to Code Entity Space.*

Sources: `src/hle/misc.c`

---

# Page: Graphics: GE, Display and Renderer

# Graphics: GE, Display and Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RENDERER.md](docs/RENDERER.md)
- [docs/VFPU.md](docs/VFPU.md)
- [include/psprecomp/render.h](include/psprecomp/render.h)
- [src/hle/display.c](src/hle/display.c)
- [src/hle/ge.c](src/hle/ge.c)
- [src/render.c](src/render.c)
- [tests/test_raster.c](tests/test_raster.c)

</details>



## Purpose and Scope

This page documents the graphics subsystem of `psprecomp`, encompassing Graphics Engine (GE) display list interpretation, `sceDisplay` framebuffer scanout emulation, texture/CLUT/DXT decoding, and the pluggable render backend architecture. 

In the PSP architecture, the GPU (Graphics Engine) is not driven by direct function calls; instead, user code builds a **display list** (an array of 32-bit commands) and hands a pointer and stall address to the GE (`src/hle/ge.c:1-25]`). Consequently, list-building utilities like `sceGu*` run as ordinary recompiled user code, while list *execution* is emulated by the runtime [docs/RENDERER.md:6-26](). Presentation is separated from interpretation via the `psp_render_backend` interface, enabling a reference software rasterizer alongside other backends (`include/psprecomp/render.h:1-12]`).

Sources: `src/hle/ge.c:1-25]`, `src/hle/display.c:1-12]`, `include/psprecomp/render.h:1-12]`, `docs/RENDERER.md:6-26]()`

---

## 1. Graphics Engine (GE) List Interpretation

The GE interpreter walks display lists, processes control flow commands (`JUMP`, `CALL`, `RET`, `END`, `FINISH`), tracks graphics state registers, decodes and transforms vertices, and passes assembled primitives to the active render backend (`src/hle/ge.c:15-19]`).

### Queues and State Management

Display lists are managed via queue slots defined by `ge_queue` (`src/hle/ge.c:125-133]`). State commands modify a persistent draw state structure `g_ds` of type `psp_draw_state` (`src/hle/ge.c:142-143]`), alongside lighting configuration (`g_lt`) and transformation matrices (`g_xf`) (`src/hle/ge.c:148-173]`).

```c
typedef struct {
    uint32_t id;
    uint32_t list;      /* current read pointer */
    uint32_t stall;     /* stop before this address; 0 means "no stall" */
    uint32_t base;      /* GE_BASE: high bits for addresses */
    uint32_t origin;
    int      used;
    int      done;
} ge_queue;
```
*(Cited from `src/hle/ge.c:125-133`)*

```mermaid
graph TD
    subcode["Display List Buffer"] -->|"(Read 32-bit Words)"| interpreter["GE Interpreter (src/hle/ge.c)"]
    interpreter -->|"Updates State"| ds["Draw State (psp_draw_state g_ds)"]
    interpreter -->|"Transforms Vertices"| xf["Transform Pipeline (g_xf)"]
    ds -->|"Parameters & State"| backend["Render Backend (psp_render_backend)"]
    xf -->|"Screen Space Vertices"| backend
```
*Figure 1: GE Display List Interpretation Pipeline.*
Sources: `src/hle/ge.c:125-173]`

---

## 2. Display Subsystem and Framebuffer Scanout

The `sceDisplay` module manages framebuffer scanout parameters and VBLANK synchronization (`src/hle/display.c:1-12]`). It tracks the active framebuffer address, width (stride), and pixel format (`src/hle/display.c:28-33]`).

```c
static uint32_t g_fb_addr;
static uint32_t g_fb_width;      /* in pixels, the stride -- usually 512 */
static uint32_t g_fb_format;
static uint32_t g_mode, g_mode_w, g_mode_h;
static uint64_t g_vblank_count;
```
*(Cited from `src/hle/display.c:28-33`)*

Key functions in `src/hle/display.c` include:
- `psp_display_capture()`: Dumps the active front buffer as a binary PPM for automated testing and inspection (`src/hle/display.c:52-66]`).
- `psp_display_read()`: Converts native framebuffer formats into 32-bit RGBA buffers (`src/hle/display.c:71-83]`).
- `hle_WaitVblank()`: Increments `g_vblank_count` and yields execution to the thread manager (`src/hle/display.c:109-116]`).

Sources: `src/hle/display.c:1-12]`, `src/hle/display.c:28-33]`, `src/hle/display.c:52-116]`

---

## 3. Render Backend Architecture and Interface

To ensure portability and testability, `psprecomp` decouples geometry interpretation from rendering presentation via `psp_render_backend` (`include/psprecomp/render.h:92-110]`).

```c
typedef struct {
    const char *name;

    int  (*init)(int width, int height);
    void (*shutdown)(void);

    /* GE_FBP / GE_FBW: the framebuffer being drawn into. */
    void (*set_target)(uint32_t addr, uint32_t stride, int fmt);

    /* One assembled primitive. `count` vertices, already in screen space,
     * drawn with state `st`. */
    void (*draw)(int prim, const psp_vertex *v, int count, const psp_draw_state *st);

    /* End of a display list -- a natural point to flush batched work. */
    void (*finish)(void);

    /* sceDisplaySetFrameBuf -- show what has accumulated. */
    void (*present)(void);
} psp_render_backend;
```
*(Cited from `include/psprecomp/render.h:92-110`)*

```mermaid
graph TD
    ge["GE Interpreter (src/hle/ge.c)"] -->|"Assembled Primitives & psp_draw_state"| api["Render API (src/render.c)"]
    api -->|"Dispatch"| software["Software Backend (psp_render_software)"]
    api -->|"Dispatch"| null["Null Backend (psp_render_null)"]
    software -->|"Pixel Pipeline"| fb["Framebuffer Memory"]
```
*Figure 2: Render Backend Routing and Execution.*
Sources: `include/psprecomp/render.h:92-110]`, `src/render.c:1-14]`

Sources: `include/psprecomp/render.h:92-110]`, `src/render.c:1-14]`, `docs/RENDERER.md:45-68]`

---

## 4. Textures, CLUT, and DXT Decoding

Texture mapping, swizzling, Color Look-Up Tables (CLUT), and block-compressed textures (DXT1/DXT3/DXT5) are handled uniformly in `src/render.c` (`src/render.c:83-160]`).

- **Swizzling**: The PSP stores swizzled textures in 16-byte by 8-row blocks. `tex_offset()` computes physical memory offsets based on block layout and stride (`src/render.c:90-95]`).
- **CLUT**: `clut_entry()` handles color palette lookups supporting 16-bit and 32-bit indexed formats (`src/render.c:97-110]`).
- **DXT Compression**: `dxt_texel()` decodes block-compressed textures (`PSP_TPSM_DXT1`, `PSP_TPSM_DXT3`, `PSP_TPSM_DXT5`), accounting for PSP-specific endpoint layout order (`src/render.c:122-156]`).
- **Color Expansion**: `psp_color_expand()` expands 16-bit pixel formats (`565`, `5551`, `4444`) into full 32-bit RGBA (`src/render.c:53-71]`).

Sources: `src/render.c:53-156]`, `include/psprecomp/render.h:42-46]`, `include/psprecomp/render.h:127-133]`

---

## 5. Testing and Validation

The software rasterizer serves as an oracle validated via synthetic display lists in `tests/test_raster.c` (`tests/test_raster.c:1-11]`). 

- **Synthetic Assertions**: Tests verify exact pixel placement, clipping boundaries, and winding independence without requiring game assets (`tests/test_raster.c:101-167]`).
- **Oracle Verification**: Any future GPU backend must yield pixel outputs identical to `psp_render_software` when executing the same display list (`docs/RENDERER.md:109-120]`).

Sources: `tests/test_raster.c:1-167]`, `docs/RENDERER.md:109-120]`

---

# Page: Audio and File I/O

# Audio and File I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/psprecomp/cpu.h](include/psprecomp/cpu.h)
- [include/psprecomp/mem.h](include/psprecomp/mem.h)
- [src/hle/host_thread.h](src/hle/host_thread.h)
- [src/hle/iofilemgr.c](src/hle/iofilemgr.c)
- [src/hle/sascore.c](src/hle/sascore.c)
- [src/mem.c](src/mem.c)

</details>



### Purpose and Scope
This section details the HLE (High-Level Emulation) implementations for two critical peripheral subsystems in `psprecomp`: the file system manager (`IoFileMgrForUser`) and the hardware audio mixer (`sceSasCore`). The file I/O layer maps standard PSP storage prefixes (`disc0:`, `ms0:`, etc.) directly onto host directory structures, routing game asset loads into guest memory blocks. The audio layer implements a fully-featured software mixer supporting 32 simultaneous voices, Sony's VAG 4-bit ADPCM decoding algorithm, ADSR envelope generators, and stereo sample buffers.

Sources: [src/hle/iofilemgr.c:1-12](), [src/hle/sascore.c:1-13]()

---

### 4.6.1 File System Rooting and Handles (`iofilemgr.c`)

The PSP file management interface abstracts storage media such as UMD discs and Memory Sticks. In `psprecomp`, these device paths are intercepted and translated into paths relative to a host-defined root directory using `psp_io_set_root()` [src/hle/iofilemgr.c:54-56]().

#### Path Translation and Device Mapping
The function `map_path()` recognizes common guest device prefixes and routes them into corresponding host subdirectories:
* `disc0:` / `umd0:` $\to$ `disc/`
* `ms0:` $\to$ `ms/`
* `flash0:` $\to$ `flash/`
* `host0:` $\to$ `host/`

Sources: [src/hle/iofilemgr.c:76-88]()

#### File Descriptor Lifecycle
`iofilemgr.c` maintains a fixed-size table of open files (`g_file`) capped at `MAX_FILES = 64` [src/hle/iofilemgr.c:24,49](). File descriptors returned to the guest are offset by 3 to reserve descriptors `0`, `1`, and `2` for standard input, output, and error streams [src/hle/iofilemgr.c:121]().

* **Opening (`hle_Open`)**: Parses guest path strings, decodes open flags (`PSP_O_RDONLY`, `PSP_O_CREAT`, `PSP_O_TRUNC`, etc.), maps the path, invokes host `fopen()`, and assigns an available slot in `g_file` [src/hle/iofilemgr.c:90-126]().
* **Reading (`hle_Read`)**: Allocates a temporary host buffer, reads data via `fread()`, and copies the block into guest memory via `psp_mem_write_block()` [src/hle/iofilemgr.c:143-164](). If block writing fails due to memory protection boundaries, it falls back to byte-granular `psp_write8()` calls [src/hle/iofilemgr.c:156-160]().
* **Writing (`hle_Write`)**: Detects writes directed to file descriptors `1` or `2` (stdout/stderr) and redirects them to host `stderr` [src/hle/iofilemgr.c:166-176](). Standard file writes extract bytes from guest memory using `psp_read8()` and flush them to disk via `fwrite()` [src/hle/iofilemgr.c:179-184]().
* **Seeking (`hle_Lseek`)**: Translates 64-bit offsets passed across o32 register pairs (`$a2:$a3`) to position host file pointers using `fseek()` [src/hle/iofilemgr.c:191-198]().

```mermaid
graph TD
    GuestCall["GuestIoCall"] --> MapPath["map_path(guest, host, cap)"]
    MapPath --> CheckDevice{"Device Prefix"}
    CheckDevice -->|disc0:| DiscSub["disc/ subdirectory"]
    CheckDevice -->|ms0:| MsSub["ms/ subdirectory"]
    CheckDevice -->|flash0:| FlashSub["flash/ subdirectory"]
    DiscSub --> HostOpen["fopen(host, mode)"]
    MsSub --> HostOpen
    FlashSub --> HostOpen
    HostOpen --> AssignFD["g_file index + 3"]
    AssignFD --> ReturnFD["psp_ret(fd)"]
```
*Figure 4.6.1: Natural-to-Code mapping for file rooting and handle allocation.*

Sources: [src/hle/iofilemgr.c:54-198]()

---

### 4.6.2 Audio Subsystem and ADPCM (`sceSasCore`)

The PSP hardware voice mixer handles up to 32 concurrent voices (`SAS_VOICES`) [src/hle/sascore.c:29](). Each voice decodes compressed audio blocks on the fly, passes them through an ADSR envelope generator, and accumulates the result into a stereo output buffer.

#### Voice State and ADPCM Decoding
Each `sas_voice` structure tracks loop properties, nibble offsets, and filter histories (`hist1`, `hist2`) [src/hle/sascore.c:40-63](). 
* **ADPCM Block Decoding (`decode_block`)**: Reads 16-byte VAG blocks from guest memory [src/hle/sascore.c:110](). Nibbles are sign-extended and processed using predictor coefficients (`VAG_F0`, `VAG_F1`) scaled by `/64` [src/hle/sascore.c:35-36,123-136]().
* **Envelope Generation (`step_envelope`)**: Modulates volume across `ENV_ATTACK`, `ENV_DECAY`, `ENV_SUSTAIN`, and `ENV_RELEASE` states to compute a 30-bit amplitude scalar (`env`) [src/hle/sascore.c:38,148-167]().

#### Stereo Mixing Pipeline
The primary entry point `render()` clears mixing accumulators and iterates through all active, unpaused voices to produce interleaved stereo samples per grain frame [src/hle/sascore.c:170-186]().

```mermaid
graph TD
    VoiceIter["For each active voice"] --> CheckValid{"v->playing && !v->paused"}
    CheckValid -->|Yes| CheckBuffer{"decoded_valid && sample_idx < 28"}
    CheckBuffer -->|No| DecodeBlock["decode_block(v)"]
    DecodeBlock --> ReadNibble["Extract & sign-extend 4-bit nibble"]
    ReadNibble --> ApplyFilter["Apply VAG_F0/VAG_F1 coefficients"]
    CheckBuffer -->|Yes| StepEnv["step_envelope(v)"]
    ApplyFilter --> StepEnv
    StepEnv --> ScaleVol["Multiply sample by volume & envelope"]
    ScaleVol --> Accumulate["Sum into mix_l and mix_r buffers"]
```
*Figure 4.6.2: Data flow for voice mixing and VAG ADPCM decoding.*

Sources: [src/hle/sascore.c:29-186]()

---

# Page: Testing and Contribution

# Testing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/README.md](tests/README.md)
- [tests/test_crypto.c](tests/test_crypto.c)
- [tests/test_kirk.c](tests/test_kirk.c)
- [tools/allegrexrecomp/crypto/aes.c](tools/allegrexrecomp/crypto/aes.c)
- [tools/allegrexrecomp/crypto/aes.h](tools/allegrexrecomp/crypto/aes.h)

</details>



The testing and contribution framework of `psprecomp` ensures that components of the static recompiler, runtime, and HLE firmware layer are rigorously verified without relying on proprietary game data, ROMs, or confidential key material. All test suites operate entirely on hand-written instruction encodings, synthetic buffers, or published standard vectors [tests/README.md:1-6] [tests/test_crypto.c:1-10]. 

This is a parent page. For deep technical details, see the child pages:
- [Test Suite Structure](#5.1)
- [Contributing and Roadmap](#5.2)

---

## 5.1 Test Suite Structure

The test suite is defined in `tests/CMakeLists.txt` [tests/CMakeLists.txt:1-62] and comprises self-contained executables targeting individual subsystems such as instruction decoding, execution runtime, container parsing, cryptography, scheduling, and graphics rasterization. Each test binary is integrated into CTest for automated validation [tests/CMakeLists.txt:5-62].

To execute the test suite locally using CMake and CTest, run:

```powershell
ctest --test-dir build -C Release --output-on-failure
``` [tests/README.md:8-10]

The test binaries protect specific failure domains across the toolchain, ensuring semantic correctness before components interact with real binaries [tests/README.md:27-79].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Decoder Verification"]
        B["Runtime Semantics"]
        C["Container Parsing"]
        D["Cryptography"]
    end

    subgraph "Code Entity Space"
        E["test_decode" --> tests/CMakeLists.txt:5]
        F["test_runtime" --> tests/CMakeLists.txt:9]
        G["test_container" --> tests/CMakeLists.txt:13]
        H["test_crypto" --> tests/CMakeLists.txt:19]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Diagram 1: Mapping test concepts to test executables defined in the build system.*

Sources: `tests/CMakeLists.txt`, `tests/README.md`

For detailed coverage of registration targets, timeout properties, and per-area test suites (`emit`, `runtime`, `decode`, `hle`, `raster`, `vfpu`, `scheduler`, `crypto`, `container`), see [Test Suite Structure](#5.1).

---

## 5.2 Contributing and Roadmap

Contributing to `psprecomp` requires adherence to strict architectural boundaries, maintaining zero external dependencies in core translation tools, and ensuring all new code paths are accompanied by self-contained unit tests. Because the project focuses on static recompilation of Allegrex binaries into C [1.1] and native runtime execution [3.], contributions that touch decoding [2.2], lowering [2.4], or HLE subsystems [4.] must preserve cross-platform portability.

```mermaid
graph TD
    subgraph "Process Workflow"
        I["Local Build"] --> J["CTest Execution"]
        J --> K["Pull Request Review"]
    end

    subgraph "Code Components"
        L["allegrex_core" --> tools/allegrexrecomp]
        M["psprecomp Runtime" --> src/]
    end

    K --> L
    K --> M
```
*Diagram 2: Contribution validation pipeline linking verification stages to core project entities.*

Sources: `tests/CMakeLists.txt`, `tests/README.md`

For contribution workflows, coding standards, release roadmap milestones, and changelog conventions, see [Contributing and Roadmap](#5.2).

---

# Page: Test Suite Structure

# Test Suite Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/CMakeLists.txt](tests/CMakeLists.txt)
- [tests/README.md](tests/README.md)
- [tests/test_crypto.c](tests/test_crypto.c)
- [tests/test_emit.c](tests/test_emit.c)
- [tests/test_hle.c](tests/test_hle.c)
- [tests/test_kirk.c](tests/test_kirk.c)
- [tools/allegrexrecomp/crypto/aes.c](tools/allegrexrecomp/crypto/aes.c)
- [tools/allegrexrecomp/crypto/aes.h](tools/allegrexrecomp/crypto/aes.h)

</details>



## Purpose and Scope

The `tests/` directory houses the test suite for `psprecomp`, designed with a strict constraint: **no game data, no ROMs, and no disc images are involved** [tests/CMakeLists.txt:1-3](), [tests/README.md:1-6](). Every test input is either a hand-crafted MIPS32r2/Allegrex instruction encoding or a synthetic data buffer constructed dynamically at runtime [tests/CMakeLists.txt:1-3](), [tests/README.md:3-6](). 

This page details the build system registration via `tests/CMakeLists.txt` and the specific coverage mandates of the per-area test binaries (`test_decode`, `test_runtime`, `test_container`, `test_crypto`, `test_kirk`, `test_emit`, `test_hle`, `test_scheduler`, `test_raster`, `test_vfpu`, and `test_module`).

Sources: [tests/CMakeLists.txt:1-3](), [tests/README.md:1-6]()

---

## CMake Registration and Test Target Map

The test harness is integrated into the CMake build configuration through `tests/CMakeLists.txt`. Each subsystem has a dedicated standalone executable linked against core libraries like `allegrex_core` or `psprecomp`, and registered with CTest using `add_test` [tests/CMakeLists.txt:5-61]().

```mermaid
graph TD
    subgraph "CMake Build System"
        CM["tests/CMakeLists.txt"]
    end
    
    subgraph "Core Component Test Binaries"
        TD["add_executable(test_decode test_decode.c)"] --> CT1[decode]
        TR["add_executable(test_runtime test_runtime.c)"] --> CT2[runtime]
        TC["add_executable(test_container test_container.c)"] --> CT3[container]
        TCR["add_executable(test_crypto test_crypto.c)"] --> CT4[crypto]
        TK["add_executable(test_kirk test_kirk.c)"] --> CT5[kirk]
    end

    subgraph "Emitter and HLE Test Binaries"
        TE["add_executable(test_emit test_emit.c)"] --> CT6[emit]
        TH["add_executable(test_hle test_hle.c)"] --> CT7[hle]
        TS["add_executable(test_scheduler test_scheduler.c)"] --> CT8[scheduler]
        TV["add_executable(test_vfpu test_vfpu.c)"] --> CT9[vfpu]
        TRAS["add_executable(test_raster test_raster.c)"] --> CT10[raster]
    end

    CM --> TD
    CM --> TR
    CM --> TC
    CM --> TCR
    CM --> TK
    CM --> TE
    CM --> TH
    CM --> TS
    CM --> TV
    CM --> TRAS
```
Sources: [tests/CMakeLists.txt:5-61]()

---

## Primitive and Low-Level Test Suites

The low-level test suites (`test_decode`, `test_runtime`, `test_container`, `test_crypto`, and `test_kirk`) protect foundational components by validating precise hardware behaviors and cryptographic primitives against published standards [tests/README.md:14-25]().

### Decoder (`test_decode`)
Focuses on Allegrex-specific divergence from stock MIPS32r2, branch/jump target arithmetic across 256MB boundaries, delay slot ownership, and bit-manipulation instructions like `clz`, `clo`, `max`, `min`, `madd`, `msub`, and the `BSHFL` group [tests/README.md:29-46]().

### Runtime (`test_runtime`)
Validates operations whose C translations carry undefined behavior or subtle edge cases, including division by zero, `INT_MIN / -1`, `lwl`/`lwr` and `swl`/`swr` unaligned memory accesses, shift-amount masking, `$zero` register immutability, and cache-mirror aliasing [tests/README.md:47-58]().

### Container (`test_container`)
Validates parsers for ISO9660, PBP, `~PSP`, ELF, and SFO formats, focusing primarily on robust error rejection against truncated inputs, corrupt headers, and out-of-bounds program-header offsets [tests/README.md:16-16](), [tests/README.md:59-63]().

### Crypto and KIRK (`test_crypto`, `test_kirk`)
`test_crypto` validates AES-128/192/256, CBC mode, and AES-CMAC directly against published vectors (FIPS-197, NIST SP 800-38A, and RFC 4493) without relying on external libraries or PSP key material [tests/CMakeLists.txt:17-21](), [tests/test_crypto.c:1-10](). `test_kirk` verifies KIRK CMD1 decryption end-to-end, ensuring that header CMAC failures (wrong key) and data CMAC failures (tampered body) remain strictly distinguishable [tests/test_kirk.c:1-12](), [tests/test_kirk.c:119-156]().

Sources: [tests/CMakeLists.txt:17-25](), [tests/README.md:14-78](), [tests/test_crypto.c:1-10](), [tests/test_kirk.c:1-12](), [tests/test_kirk.c:119-156]()

---

## Code Generation, Emitter, and Firmware Test Suites

Higher-level suites validate the C code generator, HLE firmware bindings, thread scheduler, and graphics rasterizer.

```mermaid
graph TD
    subgraph "Validation Functions and Test Files"
        TE["test_emit.c"] -->|Checks C Shape| EmitCheck["expect_contains / FALL_OUT_LABEL"]
        TH["test_hle.c"] -->|NID Self-Verification| NIDCheck["test_nids_match_names"]
        TH -->|Allocator Checks| SysMemCheck["test_sysmem"]
        TKIRK["test_kirk.c"] -->|CMD1 Verification| KirkCheck["test_round_trip / test_wrong_key"]
    end

    subgraph "Subsystems Under Test"
        EmitCheck -->|Validates| Emitter["allegrexrecomp Emit Engine"]
        NIDCheck -->|Validates| HLE["psprecomp/hle.h / psp_hle_entries"]
        SysMemCheck -->|Validates| SysMem["sceKernelAllocPartitionMemory"]
        KirkCheck -->|Validates| Kirk["kirk_cmd1_decrypt"]
    end
```
Sources: [tests/test_emit.c:1-13](), [tests/test_hle.c:1-10](), [tests/test_hle.c:86-107](), [tests/test_kirk.c:57-76]()

### Emitter Suite (`test_emit`)
`tests/test_emit.c` uses synthetic MIPS instruction sequences to test complex emission scenarios, such as conditional branches with delay slots, backward-reachable labels, and `jr $ra` termination [tests/test_emit.c:1-13](). Assertions inspect the syntactic *shape* of the generated C code to ensure branch conditions are safely stored into temporaries before delay slots execute [tests/test_emit.c:8-13]().

### Firmware HLE Suite (`test_hle`)
`tests/test_hle.c` verifies firmware subsystems and NID integrity. Its primary validation mechanism (`test_nids_match_names`) iterates over all registered HLE functions (`psp_hle_entries`) and verifies that every registered NID mathematically matches the first four bytes of the `SHA-1` hash of its declared function name [tests/test_hle.c:1-10](), [tests/test_hle.c:86-107](). This ensures zero drift between names and NIDs without requiring game ROMs [tests/test_hle.c:1-10](). It also thoroughly exercises memory allocator policies (`sceKernelAllocPartitionMemory`) and UID management [tests/test_hle.c:109-155]().

Sources: [tests/test_emit.c:1-13](), [tests/test_hle.c:1-10](), [tests/test_hle.c:86-107](), [tests/test_hle.c:109-155]()

---

# Page: Contributing and Roadmap

# Contributing and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [ROADMAP.md](ROADMAP.md)
- [tools/allegrexrecomp/CMakeLists.txt](tools/allegrexrecomp/CMakeLists.txt)
- [tools/allegrexrecomp/emit.h](tools/allegrexrecomp/emit.h)

</details>



## Purpose and Scope

This page outlines the contribution policies, developer guidelines, core project contributors, versioning standards, and the structured master roadmap for `psprecomp`. It provides technical direction for contributors submitting code, auditing software provenance, and tracking feature progression across the static recompilation toolchain and runtime environments.

Sources: `CONTRIBUTING.md:1-5`, `ROADMAP.md:1-4`, `CONTRIBUTORS.md:1-10`

---

## Contribution Guidelines and Workflow

Developing for `psprecomp` requires adherence to specific build, testing, and licensing standards. The reference compilation toolchain relies on modern C toolchains and self-contained build targets.

### Development Environment
The primary reference platform is Windows 10/11 utilizing Microsoft Visual Studio 2022 (C workload) alongside CMake 3.16+ and Git `[CONTRIBUTING.md:6-12]()`. The core crypto, instruction decoder, and runtime libraries have zero external dependencies and build via static targets defined in `tools/allegrexrecomp/CMakeLists.txt:7-17`.

```
git clone https://github.com/sp00nznet/psprecomp.git
cd psprecomp
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build -C Release
```

### Pull Request Requirements
Contributions must satisfy strict quality gates before consideration:
- **Build Integrity**: Must compile and pass `ctest` cleanly under MSVC. Any POSIX-only APIs (`pthread.h`) must include portable paths via C11 `<threads.h>` or Win32 shims `[CONTRIBUTING.md:28-30]`.
- **Regression Tests**: Emitter or decoder fixes must incorporate tests (such as hand-built analysis structures in `tests/test_emit.c`) failing on old behaviors rather than relying on auto-discovery paths `[CONTRIBUTING.md:31-34]`.
- **Provenance and Attribution**: Code must be under MIT-compatible licences. Porting code directly from GPL-licenced projects (such as PPSSPP or JPCSP) is strictly prohibited `[CONTRIBUTING.md:58-70]`.

```mermaid
graph TD
    Developer["DeveloperWorkspace"] -->|SubmitsPR| PRQueue["GitHubPRQueue"]
    PRQueue -->|Builds| CMakeBuild["cmake --build build"]
    CMakeBuild -->|Executes| CTestRun["ctest --test-dir build"]
    CTestRun -->|Validates| CoreLib["allegrex_core"]
    CTestRun -->|Validates| Runtime["src/"]
    CoreLib -->|Compiles| TargetBin["allegrexrecomp"]
    
    sub: "Code Entity Space"
    CMakeBuild -.->|DefinesTarget| T1["tools/allegrexrecomp/CMakeLists.txt:7-17"]
    CTestRun -.->|ExecutesSuite| T2["tests/CMakeLists.txt"]
    CoreLib -.->|Implements| T3["tools/allegrexrecomp/emit.h:42"]
    
    Sources: CONTRIBUTING.md:6-24, tools/allegrexrecomp/CMakeLists.txt:7-28
```

Sources: `CONTRIBUTING.md:6-78`, `tools/allegrexrecomp/CMakeLists.txt:7-28`

---

## Master Roadmap

The master roadmap dictates a phased progression from initial binary container peeling up to complex HLE firmware emulation and native host window integration.

### Phased Architecture Plan
- **Phase 1 — Container Stack and Decoder (Completed)**: ISO9660 walkers, PBP parsers, `~PSP`/`~SCE` header readers, ELF32/PRX extraction, and full Allegrex MIPS32r2 decoding tables (`ROADMAP.md:5-46`).
- **Phase 2 — Crypto Core and Decryption (Partially Completed)**: AES-128/192/256, CMAC, KIRK CMD1 verification, and external key loading (`ROADMAP.md:47-106`).
- **Phase 3 — Function Discovery and C Emitter (Completed)**: ELF section parsing (`.text` extents), recursive-descent discovery, `jal` harvesting, and C code emission supporting shadow stacks and delay-slot handling (`ROADMAP.md:107-260`).

```mermaid
graph TD
    Phase1["Phase1_ContainerAndDecoder"] -->|FeedsPlaintext| Phase2["Phase2_CryptoAndKIRK"]
    Phase2 -->|ProvidesParsedELF| Phase3["Phase3_DiscoveryAndEmitter"]
    Phase3 -->|GeneratesUnits| EmitOutput["tools/allegrexrecomp/emit.h:42"]
    
    sub: "Code Entity Space"
    Phase1 -.->|DecodesInstructions| E1["tools/allegrexrecomp/decode.c"]
    Phase2 -.->|DecryptsBlobs| E2["tools/allegrexrecomp/crypto/kirk.c"]
    Phase3 -.->|AnalyzesControlFlow| E3["tools/allegrexrecomp/analyze.h"]
    EmitOutput -.->|WritesFiles| E4["tools/allegrexrecomp/emit.h"]
    
    Sources: ROADMAP.md:1-120, tools/allegrexrecomp/emit.h:42
```

Sources: `ROADMAP.md:1-260`, `tools/allegrexrecomp/emit.h:42`

---

## Contributors and Changelog Conventions

Project records maintain strict attribution and version management protocols following Semantic Versioning (SemVer).

### Core Maintainers and Contributors
- **Ned Heller (@sp00nznet)**: Project creator and maintainer responsible for the container stack, decryption algorithms, Allegrex decoder, function discovery, and runtime infrastructure (`CONTRIBUTORS.md:13-19`).
- **andy (@andyst-dev)**: Contributed core emitter correctness fixes (fall-out continuations, branch delay slot ownership), real-thread CPU hand-over logic, and cross-platform CI pipelines (`CONTRIBUTORS.md:24-82`).
- **Invictus-potens (@Invictus-potens)**: Brought up Monster Hunter Portable 3rd, implementing thread entry point building and core thread sleep bindings (`CONTRIBUTORS.md:83-95`).
- **Tzeentchnet (@Tzeentchnet)**: Validated toolkit against Killzone: Liberation, refining VFPU register fields, conversion scaling, and branch-and-link semantics (`CONTRIBUTORS.md:96-114`).

### Changelog Guidelines
Releases and unreleased updates follow chronological tracking in `CHANGELOG.md`, logging changes to the Emitter, VFPU runtime, Graphics Renderer, and HLE thread manager (`CHANGELOG.md:1-124`).

Sources: `CONTRIBUTORS.md:1-123`, `CHANGELOG.md:1-124`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BRINGUP.md](docs/BRINGUP.md)
- [include/psprecomp/hle.h](include/psprecomp/hle.h)

</details>



## Purpose and Scope

This page defines the core architectural, hardware, runtime, and toolchain terminology used across the `psprecomp` repository. Each entry links specific concepts to their implementation points and data structures within the codebase, providing a reference for developers navigating the analysis tools, code generator, and native runtime.

Sources: [README.md:1-130]()

---

## Hardware and Container Architecture

### Allegrex
The custom MIPS32r2 CPU core used in the PlayStation Portable, featuring Sony-specific extensions such as `bitrev`, `wsbw`, and vector/max/min operations, alongside standard MIPS coprocessors.
* **Code Pointers:** `tools/allegrexrecomp/decode.c`, `src/cpu.c`
* **Sources:** [README.md:72-72]()

### VFPU (Vector Floating Point Unit)
The PSP's 128-register hardware coprocessor (COP2) dedicated to vector and matrix operations. It features prefix instructions that modify the operands of the immediately following instruction.
* **Code Pointers:** `include/psprecomp/vfpu.h`, `src/vfpu.c`
* **Sources:** [README.md:73-73]()

### GE (Graphics Engine)
The PSP's display-list processing GPU. Rather than being driven by immediate-mode hardware registers, it consumes command streams populated by software.
* **Code Pointers:** `src/hle/ge.c`, `include/psprecomp/hle.h`
* **Sources:** [README.md:74-74]()

### PRX (Portable Relocatable Executable)
The standard executable and library format for PSP modules, structured as an ELF file containing position-independent code and relocation tables.
* **Code Pointers:** `tools/allegrexrecomp/container.c`
* **Sources:** [README.md:75-75]()

### KIRK
The cryptographic hardware engine used by the PSP to decrypt firmware updates, savedata, and PRX containers using AES-CBC, CMAC, and SHA-1.
* **Code Pointers:** `tools/allegrexrecomp/keys.c`
* **Sources:** [README.md:86-86]()

### CLUT (Color Look-Up Table)
A palette lookup structure utilized by the GE rasterizer and display pipeline to decode indexed texture formats into truecolor framebuffers.
* **Code Pointers:** `src/hle/ge.c`
* **Sources:** [README.md:101-101]()

```mermaid
graph TD
    ContainerPeeling["tools/allegrexrecomp/container.c"] --> KirklDecryption["tools/allegrexrecomp/keys.c"]
    KirklDecryption --> PrxElf["PRX / ELF Module"]
    PrxElf --> AllegrexDecoder["tools/allegrexrecomp/decode.c"]
    AllegrexDecoder --> VpruRuntime["src/vfpu.c"]
    PrxElf --> GeProcessor["src/hle/ge.c"]
```
*Sources: [README.md:84-106]()*

---

## Runtime and Execution Model

### Delay Slot
The instruction immediately following a MIPS branch or jump instruction. In the MIPS architecture, the instruction in the delay slot executes regardless of whether the branch is taken.
* **Code Pointers:** `tools/allegrexrecomp/decode.c`
* **Sources:** [README.md:72-72]()

### Interior Label
A target label placed inside a basic block or function body, used to resolve local jumps, conditional branches, or switch-case computed goto targets that do not align with function entry points.
* **Code Pointers:** `tools/allegrexrecomp/emit.c`
* **Sources:** [README.md:89-89]()

### Dispatch Miss
An event occurring when recompiled control flow attempts to jump to a target address that has not been registered or recompiled into the native binary.
* **Code Pointers:** `src/dispatch.c`, `include/psprecomp/dispatch.h`
* **Sources:** [docs/BRINGUP.md:12-12]()

### Shadow Stack
A host-side call stack tracking mechanism or instrumentation used during bring-up to monitor call depth, validate return addresses, and debug stack imbalances between guest MIPS code and host C functions.
* **Code Pointers:** `include/psprecomp/dispatch.h`, `src/dispatch.c`
* **Sources:** [README.md:109-109]()

### Translation Unit
An emitted C source file (`_funcs_NNN.c`) generated by the recompiler toolkit containing a batch of translated MIPS functions, paired with registration metadata.
* **Code Pointers:** `tools/allegrexrecomp/emit.c`
* **Sources:** [README.md:89-89()]*

### reent (Reentrant Structure)
Newlib's thread-local state structure (`struct _reent`) managing standard I/O streams, errno, and locale data. In PSP binaries, missing module registrations can trigger fallback reent lookups.
* **Code Pointers:** `docs/BRINGUP.md:11-74()`
* **Sources:** [docs/BRINGUP.md:11-74]()

### TCB (Thread Control Block)
The internal data structure managed by ThreadMan (`ThreadManForUser`) representing an active thread's execution context, scheduling state, priorities, and wait queues.
* **Code Pointers:** `src/hle/threadman.c`
* **Sources:** [README.md:100-100]()

### Baton
A task or thread scheduling handover model implemented within the threading subsystem to manage cooperative thread execution states.
* **Code Pointers:** `src/hle/threadman.c`
* **Sources:** [README.md:100-100]()

```mermaid
graph TD
    ExecutionLoop["src/dispatch.c"] --> DispatchMissCheck{Is Address Registered?}
    DispatchMissCheck -- No --> MissHandler["Dispatch Miss Handler"]
    DispatchMissCheck -- Yes --> TranslationUnit["Generated C Translation Unit"]
    TranslationUnit --> ShadowStackTracker["src/dispatch.c Shadow Stack"]
    ThreadManager["src/hle/threadman.c"] --> TcbManagement["TCB State & Baton Handover"]
```
*Sources: [src/dispatch.c:1-100](), [src/hle/threadman.c:1-50]()*

---

## Toolchain and Firmware Services

### NID (Numeric ID)
A 32-bit identifier representing a firmware export, computed as the first four bytes of the SHA-1 hash of the function's name (little-endian). Used for dynamic linking and HLE dispatch.
* **Code Pointers:** `include/psprecomp/hle.h`
* **Sources:** [include/psprecomp/hle.h:4-8]()

### HLE (High-Level Emulation)
The firmware emulation layer that intercepts OS and library calls via NIDs, implementing PSP kernel, graphics, audio, and I/O services natively in C rather than executing emulated firmware binaries.
* **Code Pointers:** `include/psprecomp/hle.h`, `src/hle/`
* **Sources:** [include/psprecomp/hle.h:1-17]()