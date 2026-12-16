<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 4 Binary-only Fuzzing Modes · fetched 2026-11-16 -->

# Binary-only Fuzzing Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/qemu_bridge.yml](.github/workflows/qemu_bridge.yml)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [qemu_bridge/IMPLEMENTATION_STATUS.md](qemu_bridge/IMPLEMENTATION_STATUS.md)
- [qemu_bridge/README.md](qemu_bridge/README.md)
- [qemu_bridge/fastexit/Makefile](qemu_bridge/fastexit/Makefile)
- [qemu_bridge/fastexit/README.md](qemu_bridge/fastexit/README.md)
- [qemu_mode/README.md](qemu_mode/README.md)
- [qemu_mode/README.persistent.md](qemu_mode/README.persistent.md)
- [qemu_mode/README.wine.md](qemu_mode/README.wine.md)
- [qemu_mode/fastexit/Makefile](qemu_mode/fastexit/Makefile)
- [qemu_mode/fastexit/README.md](qemu_mode/fastexit/README.md)
- [qemu_mode/fastexit/fastexit.c](qemu_mode/fastexit/fastexit.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)

</details>



## Purpose and Scope

This document provides a high-level overview of AFL++'s binary-only fuzzing capabilities for targets where source code is unavailable. Binary-only modes use dynamic instrumentation, binary rewriting, or emulation to provide coverage feedback, enabling the fuzzing of closed-source executables, cross-architecture binaries, and full-system snapshots.

For fuzzing targets with source code available, see [Compilation and Instrumentation](#2). For detailed implementation details, see the child pages: [QEMU Mode and QEMU Bridge](#4.1), [FRIDA Mode](#4.2), [Unicorn Mode](#4.3), and [Nyx Mode and Other Binary Modes](#4.4).

## Overview of Binary-only Modes

AFL++ provides several primary binary-only fuzzing modes, each optimized for different operating systems and performance requirements. These modes allow AFL++ to operate as a "graybox" fuzzer by injecting instrumentation at runtime or via emulation [docs/fuzzing_binary-only_targets.md:9-11]().

### Selection Logic and Architecture

The following diagram maps target characteristics to the appropriate AFL++ binary mode and the corresponding code entities involved in the execution.

Title: Binary-only Mode Selection and Code Integration
```mermaid
graph TB
    subgraph "Target_Context"
        [LINUX_USR] -- "Linux User-Space x86/ARM/MIPS" --> [QEMU_ENGINE]
        [MAC_IOS] -- "macOS/iOS/Android x86_64/AArch64" --> [FRIDA_ENGINE]
        [EMBEDDED] -- "Bare Metal/Blob Non-OS" --> [UNICORN_ENGINE]
        [SYSTEM] -- "Full System/Kernel x86_64 Snapshots" --> [NYX_ENGINE]
    end
    
    subgraph "AFL_Binary_Engines"
        [QEMU_ENGINE] -- "afl-qemu-trace / afl-qemu-bridge" --> [Q_FLAG]
        [FRIDA_ENGINE] -- "afl-frida-trace.so" --> [O_FLAG]
        [UNICORN_ENGINE] -- "unicornafl" --> [U_FLAG]
        [NYX_ENGINE] -- "libnyx.so" --> [X_FLAG]
    end
    
    subgraph "Fuzzer_Interface"
        [Q_FLAG] -- "afl-fuzz -Q" --> [CORE]
        [O_FLAG] -- "afl-fuzz -O" --> [CORE]
        [U_FLAG] -- "afl-fuzz -U" --> [CORE]
        [X_FLAG] -- "afl-fuzz -X/-Y" --> [CORE]
    end
    
    [CORE] -- "afl-fuzz core" --> [EXIT]
```
Sources: [docs/fuzzing_binary-only_targets.md:26-31](), [docs/fuzzing_binary-only_targets.md:93-97](), [docs/fuzzing_binary-only_targets.md:125-129](), [docs/fuzzing_binary-only_targets.md:135-142]()

### Mode Comparison

| Feature | QEMU Mode | FRIDA Mode | Unicorn Mode | Nyx Mode |
|---------|-----------|------------|--------------|----------|
| **Platform** | Linux [docs/features.md:87-87]() | Linux, macOS, Android [docs/features.md:86-86]() | Cross-platform [docs/fuzzing_binary-only_targets.md:143-144]() | Linux [docs/features.md:90-90]() |
| **Architecture** | x86, ARM, MIPS, etc. [qemu_mode/README.md:45-47]() | x86/64, AArch64 [docs/fuzzing_binary-only_targets.md:97-97]() | Arbitrary (CPU only) [docs/fuzzing_binary-only_targets.md:137-141]() | x86_64 [docs/features.md:90-90]() |
| **Speed** | 2-5x slower than native [qemu_mode/README.md:23-23]() | Slightly faster than QEMU [docs/fuzzing_binary-only_targets.md:95-96]() | Emulation speed [docs/fuzzing_binary-only_targets.md:141-142]() | High (Snapshot-based) [docs/fuzzing_binary-only_targets.md:127-128]() |
| **Persistent** | Yes [qemu_mode/README.md:104-107]() | Yes [docs/fuzzing_binary-only_targets.md:109-113]() | Yes [docs/features.md:15-15]() | Yes [docs/features.md:22-22]() |
| **CmpLog** | Yes [qemu_mode/README.md:160-167]() | Yes [docs/features.md:17-17]() | Yes [docs/features.md:17-17]() | No [docs/features.md:17-17]() |

Sources: [docs/features.md:11-24](), [docs/fuzzing_binary-only_targets.md:13-23](), [docs/fuzzing_binary-only_targets.md:62-65](), [docs/fuzzing_binary-only_targets.md:109-113]()

## QEMU Mode Overview

QEMU mode is the most common solution for Linux-based binary fuzzing. It uses a patched version of QEMU's user-space emulation to track edge coverage [docs/fuzzing_binary-only_targets.md:26-31]().

- **Core Component**: The `afl-qemu-trace` binary, built via `build_qemu_support.sh` [qemu_mode/README.md:29-33]().
- **Performance**: Supports **Persistent Mode** for a 3-8x speed increase over standard QEMU emulation and **Deferred Initialization** via `AFL_ENTRYPOINT` [qemu_mode/README.md:90-99]().
- **QEMU Bridge**: A newer backend based on QEMU 10.2 / `qemu-libafl-bridge` is available. It is recommended if the legacy `qemuafl` fails (e.g., for Risc-V) [qemu_mode/README.md:5-13]().
- **CompareCoverage**: Preload `libcompcov.so` and set `AFL_COMPCOV_LEVEL` to enable sub-instrumentation for comparisons, similar to LAF-Intel [qemu_mode/README.md:142-158]().

For details, see [QEMU Mode and QEMU Bridge](#4.1).

## FRIDA Mode Overview

FRIDA mode is the primary choice for macOS (Intel and M1) and Android fuzzing. It uses the FRIDA Stalker engine to instrument code blocks at runtime [docs/fuzzing_binary-only_targets.md:93-97]().

- **Build**: Compiled using `gmake` in the `frida_mode` directory [docs/fuzzing_binary-only_targets.md:99-104]().
- **Flexibility**: Highly scriptable via JavaScript API and TypeScript bindings, allowing users to define custom hooks and entrypoints.
- **Persistent Mode**: Supported on x86_64 and AArch64 [docs/fuzzing_binary-only_targets.md:109-113]().
- **Instrumentation**: Injects coverage hooks using Stalker to track edge transitions at runtime.

For details, see [FRIDA Mode](#4.2).

## Unicorn Mode Overview

Unicorn mode is designed for targets that cannot run as standard OS processes (e.g., bare-metal firmware). It emulates the CPU state and requires a custom harness to handle memory mapping and I/O [docs/fuzzing_binary-only_targets.md:135-142]().

- **Engine**: Built via `build_unicorn_support.py`, utilizing Rust and `maturin` for core components [docs/INSTALL.md:35-35]().
- **Harnessing**: Users write a harness (C or Python) using the `uc_afl_fuzz` API to load the binary and feed inputs via the `place_input_callback` pattern [docs/fuzzing_binary-only_targets.md:143-154]().

Title: Unicorn Mode Components and API Flow
```mermaid
graph LR
    subgraph "Build_System"
        [B_PY] -- "build_unicorn_support.py" --> [CARGO]
        [CARGO] -- "cargo / maturin" --> [CORE]
    end
    
    subgraph "Runtime_Entities"
        [CORE] -- "unicornafl (Rust/C)" --> [API]
        [API] -- "uc_afl_fuzz()" --> [CALLBACK]
        [CALLBACK] -- "place_input_callback" --> [TARGET]
    end
    
    subgraph "User_Space"
        [HARNESS] -- "User Harness (C/Python)" --> [API]
        [HARNESS] -- "Loads" --> [BLOB]
        [BLOB] -- "Target Binary Blob" --> [TARGET]
    end
```
Sources: [docs/fuzzing_binary-only_targets.md:146-154](), [docs/INSTALL.md:35-35](), [docs/INSTALL.md:99-100]()

For details, see [Unicorn Mode](#4.3).

## Nyx Mode and Other Binary Modes

### Nyx Mode
Nyx is a full-system emulation environment based on KVM and QEMU. It uses snapshots to achieve high-performance fuzzing of both user-space and kernel-space targets [docs/fuzzing_binary-only_targets.md:125-129]().
- **Requirement**: Only available on Linux x86_64 and requires a specific kernel (5.10) for binary-only fuzzing [docs/fuzzing_binary-only_targets.md:128-131]().
- **Integration**: Enabled via `nyx_mode/` dependencies (e.g., `libnyx`) and utilizes `nyx_packer` for target preparation [docs/INSTALL.md:33-33]().

### Specialized Modes
- **Coresight Mode**: Uses ARM hardware tracing (Coresight) for coverage. Faster than QEMU but restricted to AArch64 hardware and currently supports only one process [docs/fuzzing_binary-only_targets.md:169-173]().
- **afl-untracer**: A lightweight alternative for fuzzing shared libraries without the overhead of full QEMU emulation [docs/fuzzing_binary-only_targets.md:163-167]().
- **Static Rewriting**: AFL++ supports third-party rewriters like **ZAFL**, **RetroWrite**, and **Dyninst** which can be twice as fast as QEMU mode [docs/fuzzing_binary-only_targets.md:52-56]().

For details, see [Nyx Mode and Other Binary Modes](#4.4).

Sources: [docs/fuzzing_binary-only_targets.md:125-133](), [docs/features.md:11-24](), [docs/INSTALL.md:58-60]()

---

