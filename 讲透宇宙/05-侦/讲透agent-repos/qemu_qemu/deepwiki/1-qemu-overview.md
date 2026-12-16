<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 1 QEMU Overview · fetched 2026-11-19 -->

# QEMU Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [VERSION](VERSION)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/meson.build](docs/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/oss-fuzz/output_reproducer.py](scripts/oss-fuzz/output_reproducer.py)
- [scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py](scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/fp/meson.build](tests/fp/meson.build)
- [tests/functional/meson.build](tests/functional/meson.build)
- [tests/functional/qemu_test/ports.py](tests/functional/qemu_test/ports.py)
- [tests/functional/qemu_test/uncompress.py](tests/functional/qemu_test/uncompress.py)
- [tests/functional/qemu_test/utils.py](tests/functional/qemu_test/utils.py)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [tests/tcg/meson.build](tests/tcg/meson.build)
- [tests/tcg/mipsel/meson.build](tests/tcg/mipsel/meson.build)
- [ui/meson.build](ui/meson.build)

</details>



## Purpose and Scope

This document provides a high-level introduction to QEMU (Quick EMUlator), outlining its core purpose as a versatile hardware emulator and virtualizer, its primary modes of operation, and fundamental architectural components. It serves as an entry point for understanding how QEMU executes guest code across various platforms. 

For detailed technical information on specific subsystems, please refer to the child pages:
- [Architecture and Components](#1.1) — Major architectural components including CPU emulation, device emulation, acceleration technologies, and their interactions.
- [Project Organization and Testing](#1.2) — Organizational structure, maintainership model, testing infrastructure, and development practices.
- [Firmware, ROMs and Guest Boot Blobs](#1.3) — Firmware and ROM blobs shipped with QEMU, submodules, and loading mechanisms via `hw/core/loader.c` and `fw_cfg`.

Sources: [MAINTAINERS:1-66](), [meson.build:1-10]()

---

## What is QEMU?

QEMU is an open-source machine emulator and virtualizer. It supports two primary execution modes: **System Emulation**, where a complete hardware platform (CPUs, memory, and peripheral devices) is emulated to run an entire guest operating system, and **User-Mode Emulation**, where individual guest binaries are executed by translating instructions and system calls dynamically.

To achieve high performance, QEMU integrates software-based translation through **TCG (Tiny Code Generator)** and hardware-assisted virtualization backends such as KVM (Linux), HVF (macOS), WHPX (Windows), and MSHV (Microsoft).

```mermaid
flowchart LR
    QEMU["QEMUEmulator"]
    subgraph "Execution Modes"
      SYS["System Emulation (\"system/vl.c\")"]
      USER["User Mode Emulation (\"linux-user/syscall.c\")"]
    end

    subgraph "Acceleration Technologies"
      TCG["TCG Software translation (\"accel/tcg/\")"]
      KVM["KVM Hardware VM (\"accel/kvm/\")"]
      HVF["HVF Hypervisor (\"accel/hvf/\")"]
    end

    QEMU --> SYS
    QEMU --> USER
    SYS -->|Uses| TCG
    SYS -->|Uses| KVM
    SYS -->|Uses| HVF
    USER -->|Uses| TCG
```
Sources: [configure:1-20](), [meson.build:1-74]()

---

## Execution Modes

### System Emulation

In system emulation mode, QEMU models an entire computer system, enabling unmodified guest operating systems to run on host systems of identical or different architectures. The system startup begins in `qemu_main()` located in `system/vl.c`, which parses command-line arguments, instantiates the selected `MachineClass`, allocates guest RAM, and initializes emulated devices, buses (such as PCI and USB), and virtual CPUs (`CPUState`).

For detailed architectural details on CPU and device emulation, refer to [Architecture and Components](#1.1).

Sources: [system/vl.c:1-50](), [meson.build:50-74]()

---

### User-Mode Emulation

User-mode emulation allows running binaries compiled for a foreign CPU architecture directly on a host operating system. Rather than emulating a complete hardware platform, QEMU loads the guest ELF binary, sets up initial register and stack states, translates guest instructions using TCG, and intercepts guest system calls (dispatched via `do_syscall()` in `linux-user/syscall.c`) to execute corresponding native host system calls.

Sources: [meson.build:65-74]()

---

## Core Architecture and Subsystems Overview

QEMU's architecture is modular, separating machine platform definitions, CPU emulation engines, block device layers, and management interfaces. 

```mermaid
flowchart TB
    subgraph "Core Subsystems"
      CPU["CPU Emulation (\"target/\" & \"accel/tcg/\")"]
      DEV["Device Emulation (\"hw/\")"]
      BLK["Block Subsystem (\"block/\")"]
      NET["Networking (\"net/\")"]
      UI["User Interface (\"ui/\")"]
    end

    subgraph "Management & Control"
      QMP["QMP/HMP Monitors (\"qapi/\")"]
    end

    CPU --> DEV
    BLK --> DEV
    NET --> DEV
    QMP --> CPU
```
Sources: [meson.build:1-130](), [Makefile:1-179]()

### Major Child Topics
- **Architecture and Components**: For details on CPU translation blocks, TCG code generation, memory maps, and device models, see [Architecture and Components](#1.1).
- **Project Organization and Testing**: For details on maintainership (`MAINTAINERS`), CI pipelines, and functional testing frameworks (`tests/functional/`), see [Project Organization and Testing](#1.2).
- **Firmware, ROMs and Guest Boot Blobs**: For details on `pc-bios/`, SeaBIOS, edk2 integration, and firmware loading via `hw/core/loader.c`, see [Firmware, ROMs and Guest Boot Blobs](#1.3).

Sources: [MAINTAINERS:1-82](), [tests/Makefile.include:1-30]()

---

*This overview summarizes QEMU's purpose as a versatile emulator and virtualizer and outlines its primary modes and key architectural components, serving as the foundation for deeper exploration in specialized child pages.*

---

