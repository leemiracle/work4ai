# Page: QEMU Overview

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

# Page: Architecture and Components

# Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-common.c](cpu-common.c)
- [cpu-target.c](cpu-target.c)
- [dump/dump.c](dump/dump.c)
- [hw/core/cpu-common.c](hw/core/cpu-common.c)
- [hw/core/cpu-internal.h](hw/core/cpu-internal.h)
- [hw/core/cpu-system.c](hw/core/cpu-system.c)
- [hw/core/cpu-user.c](hw/core/cpu-user.c)
- [include/exec/tswap.h](include/exec/tswap.h)
- [include/hw/core/cpu.h](include/hw/core/cpu.h)
- [include/hw/core/sysemu-cpu-ops.h](include/hw/core/sysemu-cpu-ops.h)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [include/system/dump-arch.h](include/system/dump-arch.h)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
- [target/arm/arch_dump.c](target/arm/arch_dump.c)
- [target/i386/arch_dump.c](target/i386/arch_dump.c)
- [target/loongarch/arch_dump.c](target/loongarch/arch_dump.c)
- [target/ppc/arch_dump.c](target/ppc/arch_dump.c)
- [target/riscv/arch_dump.c](target/riscv/arch_dump.c)
- [target/s390x/arch_dump.c](target/s390x/arch_dump.c)
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



## Purpose and Scope

This document provides a detailed technical overview of QEMU's modular architecture and key components. It covers the fundamental building blocks that make up QEMU's emulation engine, including CPU emulation, device emulation, memory management, hardware acceleration technologies, and their interplay. It serves as a foundational reference for understanding how the core subsystems work together to deliver versatile system and user-mode emulation.

Sources: [accel/tcg/cpu-exec.c:1-40](), [include/hw/core/cpu.h:1-48](), [qom/object.c:1-15]()

---

## Overall System Architecture

QEMU adopts a modular design composed of several major subsystems that interact to provide full system emulation and virtualization. The initialization routines bootstrap configuration and memory, handing control over to the core execution engine and machine platform models.

### System Architecture and Code Mapping
```mermaid
graph TB
    subgraph InitializationLayer["Initialization Layer"]
        VL["vl.c:main()"]
        CONFIG["util/qemu-option.c:qemu_read_config_file()"]
    end
    
    subgraph CoreExecutionEngine["Core Execution Engine"]
        CPU_EXEC["cpu-exec.c:cpu_exec()"]
        TB_GEN["translate-all.c:tb_gen_code()"]
        TB_CACHE["tb-internal.h:TBContext"]
    end
    
    subgraph MemoryManagement["Memory Management"]
        TLB["cputlb.c:tlb_entry()"]
        PHYSMEM["physmem.c:address_space_memory"]
        MEMORY_API["memory.c:MemoryRegion"]
    end
    
    subgraph DeviceEmulation["Device Emulation"]
        QDEV["qdev.c:DeviceState"]
        SYSBUS["sysbus.c:SysBusDevice"]
        QOM["object.c:Object"]
    end
    
    subgraph MachinePlatforms["Machine Platforms"]
        MACHINE_TYPE["boards.h:MachineClass"]
        PC_MACHINE["pc.c:pc_init()"]
    end
    
    VL --> CONFIG
    VL --> CPU_EXEC
    CPU_EXEC --> TB_GEN
    TB_GEN --> TB_CACHE
    CPU_EXEC --> TLB
    TLB --> PHYSMEM
    PHYSMEM --> MEMORY_API
    VL --> MACHINE_TYPE
    MACHINE_TYPE --> PC_MACHINE
    MACHINE_TYPE --> QDEV
    QDEV --> QOM
    QDEV --> SYSBUS
```

Sources: [accel/tcg/cpu-exec.c:1-40](), [accel/tcg/cputlb.c:1-50](), [qom/object.c:1-80](), [system/memory.c:1-50](), [system/physmem.c:96-145]()

---

## Core Components

### 1. System Initialization and Configuration

QEMU's startup process begins with parsing command-line options and establishing the machine environment.

- **Command Line Options:** Implemented in `util/qemu-option.c`, QEMU uses `QemuOpts` and `QemuOptDesc` to define and parse parameters [include/qemu/option.h:57-72](). The function `qemu_opt_find()` is used to retrieve specific configurations [util/qemu-option.c:89-95]().
- **Object Model (QOM):** Everything in QEMU is an `Object` defined by `TypeInfo` structures and managed via `TypeImpl` [qom/object.c:53-136](). The core type table is stored in a `GHashTable` named `type_table` [qom/object.c:85-98]().
- **Device Properties:** Devices use property structures to define user-configurable fields, which are integrated into QOM properties via property accessors [include/qom/object.h:89-101]().

| Component | Code Entity | File |
|---|---|---|
| Object Base | `struct Object` | [include/qom/object.h:154-162]() |
| Class Base | `struct ObjectClass` | [include/qom/object.h:128-140]() |
| Type Implementation | `struct TypeImpl` | [qom/object.c:53-81]() |
| Option List | `struct QemuOptsList` | [include/qemu/option.h:66-72]() |

Sources: [qom/object.c:53-136](), [include/qom/object.h:89-162](), [include/qemu/option.h:57-72](), [util/qemu-option.c:89-95]()

---

### 2. CPU Execution Engine (TCG)

The Tiny Code Generator (TCG) is QEMU's software-based execution engine, translating guest instruction sets into host native code blocks.

- **Execution Loop:** The primary execution loop resides in `cpu_exec()` [hw/core/cpu-common.c:43-70](). It continuously fetches and executes `TranslationBlock` (TB) entries.
- **TB Lookup:** QEMU uses a multi-level lookup mechanism. First, it checks a fast per-vCPU jump cache (`cpu->tb_jmp_cache`). If that misses, it queries the global hash table using `tb_htable_lookup()`.
- **Code Generation:** When a lookup misses entirely, `tb_gen_code()` invokes the translator loop (`translator_loop()`) to emit TCG intermediate representation and generate host machine code.
- **State Restoration:** If a fault or interrupt occurs, QEMU reconstructs the guest CPU state from the host PC using encoded debugging data.

### TCG Code Execution Flow
```mermaid
graph LR
    subgraph ExecutionEngine["cpu-exec.c"]
        EXEC["cpu_exec()"]
        JMP_CACHE["tb_jmp_cache"]
    end
    
    subgraph TranslationLayer["translate-all.c"]
        HTABLE["tb_htable_lookup()"]
        GEN["tb_gen_code()"]
    end

    subgraph Translator["translator.c"]
        T_LOOP["translator_loop()"]
    end
    
    EXEC -->|"1. Lookup"| JMP_CACHE
    JMP_CACHE -->|"2. Miss"| HTABLE
    HTABLE -->|"3. Miss"| GEN
    GEN -->|"4. Translate"| T_LOOP
```

Sources: [hw/core/cpu-common.c:43-82](), [cpu-target.c:32-48]()

---

### 3. Memory Management and TLB

QEMU simulates a CPU's Memory Management Unit (MMU) through a software Translation Lookaside Buffer (TLB) and a memory hierarchy.

- **TLB Structure:** Managed in `accel/tcg/cputlb.c`. The `CPUTLBEntry` structure stores cached address mappings for read, write, and code fetch operations [accel/tcg/cputlb.c:106-120]().
- **Address Translation:** Computes the correct TLB index for a given `mmu_idx` and virtual address [accel/tcg/cputlb.c:128-134]().
- **Physical Memory Dispatch:** Address spaces are mapped through multi-level page maps in `system/physmem.c`, resolving guest physical addresses to `MemoryRegionSection` structures [system/memory.c:1-50]().
- **CPU System Integration:** System CPUs bind to memory regions via `cpu_exec_init()` which associates the system memory root [hw/core/cpu-system.c:213-217]().

Sources: [accel/tcg/cputlb.c:96-141](), [system/memory.c:1-50](), [hw/core/cpu-system.c:213-217]()

---

### 4. Hardware Acceleration Backends

When hardware acceleration (such as KVM, HVF, or WHPX) is enabled, QEMU delegates vCPU execution directly to the host kernel or hypervisor API, bypassing TCG translation.

- **KVM Integration:** Managed via architecture-specific wrappers and `accel/kvm/kvm-all.c`. The global state maintains the hypervisor file descriptor and capability flags.
- **vCPU Lifecycle:** Hardware accelerated vCPUs run in dedicated host threads, handling VM exits (such as MMIO or PIO accesses) and synchronizing register states back to QEMU's `CPUState` structure defined in [include/hw/core/cpu.h:105-157]().

Sources: [include/hw/core/cpu.h:105-157](), [hw/core/cpu-common.c:232-246]()

---

### 5. Device Model (QDev & QOM)

The QDev framework provides the infrastructure for emulating hardware buses, controllers, and platform devices, built on top of the QEMU Object Model (QOM).

- **Bus-Device Hierarchy:** Devices are instantiated as QOM objects derived from `DeviceState` and are attached to buses represented by `BusState`.
- **Realization Lifecycle:** Devices transition through initialization phases via `qdev_realize()` [hw/core/cpu-common.c:60-70](), culminating in the setting of the `realized` property, which triggers hardware wiring, memory region mapping, and IRQ line assignment.

Sources: [include/hw/core/cpu.h:20-39](), [hw/core/cpu-common.c:60-70](), [qom/object.c:53-81]()

---

## Data Flow: Memory Access (System Emulation)

When a guest instruction performs a memory load in system emulation mode, the following data flow occurs:

1. **TCG Execution / Helper Call:** Generated host code executes a memory access or invokes a helper function (e.g., `helper_ldq_mmu`).
2. **Software TLB Lookup:** `tlb_index()` queries the `CPUTLBEntry` for a matching virtual page [accel/tcg/cputlb.c:128-134]().
3. **Hit Path:** If the virtual address matches and permissions allow, the host pointer is calculated directly, and the memory load completes with zero overhead.
4. **Slow Path / Miss:** If the TLB lookup misses, QEMU invokes the slow path handler, performs a guest page table walk, updates the TLB, and re-attempts or dispatches to the physical memory layer.
5. **Memory Region Dispatch:** Physical memory accesses are looked up in the `AddressSpaceDispatch` flat view, invoking the appropriate `MemoryRegion` read callback if mapped to an emulated device [system/memory.c:1-50]().

Sources: [accel/tcg/cputlb.c:96-141](), [system/memory.c:1-50]()

---

# Page: Project Organization and Testing

# Project Organization and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [.patchew.yml](.patchew.yml)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [chardev/baum.c](chardev/baum.c)
- [chardev/spice.c](chardev/spice.c)
- [chardev/testdev.c](chardev/testdev.c)
- [chardev/trace-events](chardev/trace-events)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/meson.build](docs/meson.build)
- [docs/system/qemu-colo.rst](docs/system/qemu-colo.rst)
- [include/chardev/spice.h](include/chardev/spice.h)
- [include/net/checksum.h](include/net/checksum.h)
- [include/net/filter.h](include/net/filter.h)
- [include/qemu/compiler.h](include/qemu/compiler.h)
- [include/qemu/envlist.h](include/qemu/envlist.h)
- [include/qemu/queue.h](include/qemu/queue.h)
- [include/qemu/rcu_queue.h](include/qemu/rcu_queue.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [net/checksum.c](net/checksum.c)
- [net/filter.c](net/filter.c)
- [scripts/checkpatch.pl](scripts/checkpatch.pl)
- [scripts/cocci-macro-file.h](scripts/cocci-macro-file.h)
- [scripts/get_maintainer.pl](scripts/get_maintainer.pl)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/oss-fuzz/output_reproducer.py](scripts/oss-fuzz/output_reproducer.py)
- [scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py](scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [scripts/rdma-migration-helper.sh](scripts/rdma-migration-helper.sh)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/fp/meson.build](tests/fp/meson.build)
- [tests/functional/meson.build](tests/functional/meson.build)
- [tests/functional/qemu_test/ports.py](tests/functional/qemu_test/ports.py)
- [tests/functional/qemu_test/uncompress.py](tests/functional/qemu_test/uncompress.py)
- [tests/functional/qemu_test/utils.py](tests/functional/qemu_test/utils.py)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [tests/qtest/meson.build](tests/qtest/meson.build)
- [tests/qtest/migration-test.c](tests/qtest/migration-test.c)
- [tests/qtest/migration/colo-tests.c](tests/qtest/migration/colo-tests.c)
- [tests/qtest/migration/compression-tests.c](tests/qtest/migration/compression-tests.c)
- [tests/qtest/migration/cpr-tests.c](tests/qtest/migration/cpr-tests.c)
- [tests/qtest/migration/file-tests.c](tests/qtest/migration/file-tests.c)
- [tests/qtest/migration/framework.c](tests/qtest/migration/framework.c)
- [tests/qtest/migration/framework.h](tests/qtest/migration/framework.h)
- [tests/qtest/migration/migration-qmp.c](tests/qtest/migration/migration-qmp.c)
- [tests/qtest/migration/migration-qmp.h](tests/qtest/migration/migration-qmp.h)
- [tests/qtest/migration/migration-util.c](tests/qtest/migration/migration-util.c)
- [tests/qtest/migration/migration-util.h](tests/qtest/migration/migration-util.h)
- [tests/qtest/migration/misc-tests.c](tests/qtest/migration/misc-tests.c)
- [tests/qtest/migration/postcopy-tests.c](tests/qtest/migration/postcopy-tests.c)
- [tests/qtest/migration/precopy-tests.c](tests/qtest/migration/precopy-tests.c)
- [tests/qtest/migration/tls-tests.c](tests/qtest/migration/tls-tests.c)
- [tests/qtest/npcm_gmac-test.c](tests/qtest/npcm_gmac-test.c)
- [tests/qtest/virtio-net-failover.c](tests/qtest/virtio-net-failover.c)
- [tests/tcg/meson.build](tests/tcg/meson.build)
- [tests/tcg/mipsel/meson.build](tests/tcg/mipsel/meson.build)
- [ui/meson.build](ui/meson.build)
- [util/bitops.c](util/bitops.c)
- [util/envlist.c](util/envlist.c)

</details>



This page explains QEMU's development structure, maintainership model, and its comprehensive testing framework. It details how the project coordinates development across multiple CPU architectures and hardware platforms, and how the testing infrastructure enforces code quality and reliability.

For information about QEMU's overall architecture and core components, see [Architecture and Components](#1.1). For details about the build system that compiles and tests the codebase, see [Build System](#2).

Sources: [MAINTAINERS:1-57](), [tests/Makefile.include:1-37]()

## Project Organization Structure

QEMU employs a distributed maintainer model wherein the codebase is partitioned by component, architecture, and subsystem, each overseen by designated maintainers and reviewers. This model is explicitly defined in the `MAINTAINERS` file, serving as the primary authority for code ownership, patch review routing, and contact points [MAINTAINERS:1-57]().

### Organizational Hierarchy

Title: "Organizational Hierarchy and Maintainership Mapping"

```mermaid
graph TB
    subgraph "Project Leadership"
        PM["PeterMaydell<br/>M: peter.maydell@linaro.org<br/>MAINTAINERS"]
        QEMU_DEVEL["L: qemu-devel@nongnu.org<br/>MAINTAINERS"]
    end
    
    subgraph "Policy and Development"
        POLICY["ProjectPolicyAndGuides<br/>R: AlexBennee, DanielBerrange<br/>docs/devel/style.rst"]
        TRIVIAL["TrivialPatches<br/>M: MichaelTokarev, LaurentVivier<br/>MAINTAINERS"]
        SECURITY["SecurityIssues<br/>M: MichaelSTsirkin<br/>MAINTAINERS"]
    end
    
    subgraph "Architecture Maintainers"
        S390_ARCH["S390Architecture<br/>M: CorneliaHuck, EricFarman<br/>hw/s390x/"]
        X86_ARCH["X86Architecture<br/>M: PaoloBonzini, ZhaoLiu<br/>target/i386/"]
        ARM_TCG["ARMTGCCores<br/>M: PeterMaydell<br/>target/arm/"]
        MIPS_ARCH["MIPSArchitecture<br/>M: PhilippeMathieuDaude<br/>target/mips/"]
    end
    
    subgraph "Subsystem Maintainers"
        TCG_OVERALL["OverallTCGCpus<br/>M: RichardHenderson<br/>accel/tcg/"]
        FPU_EMU["FPUEmulation<br/>M: AurelienJarno, PeterMaydell<br/>fpu/"]
    end
    
    PM --> QEMU_DEVEL
    PM --> POLICY
    PM --> SECURITY
    POLICY --> TRIVIAL
    
    PM --> S390_ARCH
    PM --> X86_ARCH
    PM --> ARM_TCG
    PM --> MIPS_ARCH
    
    POLICY --> TCG_OVERALL
    POLICY --> FPU_EMU
```

Sources: [MAINTAINERS:58-66](), [MAINTAINERS:67-82](), [MAINTAINERS:83-88](), [MAINTAINERS:89-100](), [MAINTAINERS:103-133](), [MAINTAINERS:134-142](), [MAINTAINERS:143-159](), [MAINTAINERS:169-193](), [MAINTAINERS:194-202]()

### MAINTAINERS File Format

The `MAINTAINERS` configuration uses a line-oriented tag format to map responsibilities [MAINTAINERS:12-56]():

| Field | Description | Example |
|-------|-------------|---------|
| `M:` | Maintainer email - must be CC'd on patches | `M: Peter Maydell <peter.maydell@linaro.org>` |
| `R:` | Designated reviewer - provides feedback on patches | `R: Alex Bennée <alex.bennee@linaro.org>` |
| `L:` | Mailing list relevant to the area | `L: qemu-arm@nongnu.org` |
| `S:` | Status of the code area: Supported, Maintained, Odd Fixes, Orphan, Obsolete | `S: Supported` |
| `F:` | File or directory pattern associated with the maintainer | `F: target/arm/`, `F: hw/arm/*` |
| `X:` | Exclusion patterns | `X: net/ipv6/` |
| `K:` | Keyword regex for patch filtering | `K: ^Subject:.*(?i)s390x?` |
| `T:` | SCM tree type and location | `T: git git://git.corpit.ru/qemu.git` |

Sources: [MAINTAINERS:12-56]()

### Status Level Definitions

The `S:` status tag specifies the level of maintenance commitment [MAINTAINERS:26-35]():

- **Supported**: Maintained by funded developers or commercial entities (e.g., S390, ARM TCG) [MAINTAINERS:27]().
- **Maintained**: Actively overseen by active contributors or vendors (e.g., X86) [MAINTAINERS:28]().
- **Odd Fixes**: Maintainer exists with limited bandwidth for non-critical patches (e.g., MIPS) [MAINTAINERS:29-30]().
- **Orphan**: Unmaintained, accepting new maintainer takeovers [MAINTAINERS:31-32]().
- **Obsolete**: Superseded by newer subsystems and scheduled for deprecation [MAINTAINERS:33-35]().

Sources: [MAINTAINERS:26-35]()

## Testing Infrastructure

QEMU implements a multi-layered testing framework coordinated via Meson and Makefile integration (`tests/qtest/meson.build`, `tests/functional/meson.build`) [tests/qtest/meson.build:1-20](), [tests/functional/meson.build:1-11](). Test setups are also defined in `meson.build` with configurations like `quick`, `slow`, and `thorough` [meson.build:12-17]().

### Test Execution Flow

Title: "Test Execution and Framework Architecture"

```mermaid
graph TD
    subgraph "Build System Entry"
        MAKE["Makefile"]
        CONF["configure"]
        MESON["meson.build"]
    end

    subgraph "Test Suites"
        QTEST["tests/qtest/libqtest.c"]
        FUNC["tests/functional/meson.build"]
        UNIT["tests/unit/"]
        TCG["tests/tcg/"]
    end

    subgraph "Infrastructure"
        DOCKER["tests/docker/docker.py"]
        PRECACHE["precache-functional"]
    end

    MAKE -- "calls" --> MESON
    MESON -- "defines" --> QTEST
    MESON -- "defines" --> FUNC
    MESON -- "defines" --> UNIT
    MAKE -- "triggers" --> TCG
    FUNC -- "requires" --> PRECACHE
    TCG -- "uses" --> DOCKER
```

Sources: [tests/qtest/meson.build:1-20](), [tests/functional/meson.build:1-11](), [tests/qtest/libqtest.c:1-100](), [tests/docker/Makefile.include:15-20]()

### QTest Framework

The QTest framework provides low-level control over emulated devices by establishing a socket-based communication channel with the QEMU process, executing test commands and asserting QMP events without needing an in-guest agent [tests/qtest/meson.build:1-20](), [tests/qtest/migration-test.c:37-67]().

- **Slow Tests**: Compute-intensive or I/O heavy tests such as `migration-test.c` or `bios-tables-test` declare extended timeouts in `tests/qtest/meson.build` [tests/qtest/meson.build:1-20]().
- **Generic Tests**: Suites like `qom-test.c` and `device-introspect-test` run across all compiled targets [tests/qtest/meson.build:22-33]().
- **Target-Specific**: Subsystems like PCI and CXL conditionally register test binaries based on configuration feature flags [tests/qtest/meson.build:38-49]().

Sources: [tests/qtest/meson.build:1-50](), [tests/qtest/migration-test.c:37-67]()

### Functional Testing System

Functional tests (`tests/functional/`) implement a Python-based execution harness integrated directly into Meson (`tests/functional/meson.build`) [tests/functional/meson.build:1-11]().

- **Precaching**: Heavy remote assets (guest kernels, disk images) are downloaded and cached via the `precache-functional` target [tests/functional/meson.build:107-114]().
- **Environment**: Test cases inspect `QEMU_TEST_QEMU_BINARY` to locate the target emulator executable [tests/functional/meson.build:78]().
- **Timeout Management**: Timeouts are specified per test vector inside `tests/functional/meson.build` [tests/functional/meson.build:115-119]().

Sources: [tests/functional/meson.build:1-143]()

### TCG Guest Tests

The TCG guest test suite validates binary translation and architecture correctness (`tests/tcg/meson.build`) [tests/tcg/meson.build:1-55]().
- **Cross-Compilation**: Relies on container definitions in `tests/docker/` (`tests/docker/docker.py`) to supply cross-toolchains for non-native targets [tests/tcg/meson.build:1-3]().
- **Execution**: Controlled via `tests/tcg/` configuration and executed through Meson/Ninja targets [tests/tcg/meson.build:195-203]().

Sources: [tests/tcg/meson.build:1-203]()

## Continuous Integration and Development Practices

QEMU utilizes CI pipelines and scripts to run automated matrix builds and validation checks.

### Code Style and Patch Inspection

Contributors run `scripts/checkpatch.pl` prior to patch submission to enforce QEMU's coding style guidelines (derived from kernel standards) [scripts/checkpatch.pl:1-83](). Author identity normalization and mail mapping are managed through `.mailmap`.

Sources: [scripts/checkpatch.pl:1-83]()

## Summary Diagram: Code to Entity Mapping

Title: "Code Entity Mapping for Organization and Testing"

```mermaid
graph TD
    subgraph "Code Entities"
        MAINT["MAINTAINERS"]
        QTEST["tests/qtest/libqtest.c"]
        MIGRATION_TEST["tests/qtest/migration-test.c"]
        FUNC_MESON["tests/functional/meson.build"]
        CHECKPATCH["scripts/checkpatch.pl"]
    end

    subgraph "System Concepts"
        OWNERSHIP["MaintainershipAndReviewModel"]
        SOCKET_RPC["QTestSocketAndQMPControl"]
        MIG_VALIDATION["MigrationCompatibilitySuites"]
        PYTHON_TESTS["FunctionalPythonTestRunner"]
        STYLE_LINT["StyleAndPatchVerification"]
    end

    MAINT -- "defines" --> OWNERSHIP
    QTEST -- "implements" --> SOCKET_RPC
    MIGRATION_TEST -- "runs" --> MIG_VALIDATION
    FUNC_MESON -- "configures" --> PYTHON_TESTS
    CHECKPATCH -- "enforces" --> STYLE_LINT
```

Sources: [MAINTAINERS:1-57](), [tests/qtest/migration-test.c:1-67](), [tests/functional/meson.build:1-35](), [scripts/checkpatch.pl:1-40]()

---

# Page: Firmware, ROMs and Guest Boot Blobs

# Firmware, ROMs and Guest Boot Blobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/arm/boot.c](hw/arm/boot.c)
- [hw/core/generic-loader.c](hw/core/generic-loader.c)
- [hw/core/guest-loader.c](hw/core/guest-loader.c)
- [hw/core/guest-loader.h](hw/core/guest-loader.h)
- [hw/core/loader.c](hw/core/loader.c)
- [hw/core/split-irq.c](hw/core/split-irq.c)
- [hw/nvram/fw_cfg.c](hw/nvram/fw_cfg.c)
- [include/hw/arm/boot.h](include/hw/arm/boot.h)
- [include/hw/core/generic-loader.h](include/hw/core/generic-loader.h)
- [include/hw/core/split-irq.h](include/hw/core/split-irq.h)
- [include/hw/nvram/fw_cfg.h](include/hw/nvram/fw_cfg.h)
- [pc-bios/s390-ccw/Makefile](pc-bios/s390-ccw/Makefile)
- [pc-bios/s390-ccw/bootmap.c](pc-bios/s390-ccw/bootmap.c)
- [pc-bios/s390-ccw/bootmap.h](pc-bios/s390-ccw/bootmap.h)
- [pc-bios/s390-ccw/clp.c](pc-bios/s390-ccw/clp.c)
- [pc-bios/s390-ccw/clp.h](pc-bios/s390-ccw/clp.h)
- [pc-bios/s390-ccw/dasd-ipl.c](pc-bios/s390-ccw/dasd-ipl.c)
- [pc-bios/s390-ccw/dasd-ipl.h](pc-bios/s390-ccw/dasd-ipl.h)
- [pc-bios/s390-ccw/helper.h](pc-bios/s390-ccw/helper.h)
- [pc-bios/s390-ccw/jump2ipl.c](pc-bios/s390-ccw/jump2ipl.c)
- [pc-bios/s390-ccw/main.c](pc-bios/s390-ccw/main.c)
- [pc-bios/s390-ccw/menu.c](pc-bios/s390-ccw/menu.c)
- [pc-bios/s390-ccw/netmain.c](pc-bios/s390-ccw/netmain.c)
- [pc-bios/s390-ccw/pci.c](pc-bios/s390-ccw/pci.c)
- [pc-bios/s390-ccw/pci.h](pc-bios/s390-ccw/pci.h)
- [pc-bios/s390-ccw/s390-arch.h](pc-bios/s390-ccw/s390-arch.h)
- [pc-bios/s390-ccw/s390-ccw.h](pc-bios/s390-ccw/s390-ccw.h)
- [pc-bios/s390-ccw/sclp.c](pc-bios/s390-ccw/sclp.c)
- [pc-bios/s390-ccw/scsi.h](pc-bios/s390-ccw/scsi.h)
- [pc-bios/s390-ccw/virtio-blkdev.c](pc-bios/s390-ccw/virtio-blkdev.c)
- [pc-bios/s390-ccw/virtio-ccw.c](pc-bios/s390-ccw/virtio-ccw.c)
- [pc-bios/s390-ccw/virtio-ccw.h](pc-bios/s390-ccw/virtio-ccw.h)
- [pc-bios/s390-ccw/virtio-net.c](pc-bios/s390-ccw/virtio-net.c)
- [pc-bios/s390-ccw/virtio-pci.c](pc-bios/s390-ccw/virtio-pci.c)
- [pc-bios/s390-ccw/virtio-pci.h](pc-bios/s390-ccw/virtio-pci.h)
- [pc-bios/s390-ccw/virtio-scsi.c](pc-bios/s390-ccw/virtio-scsi.c)
- [pc-bios/s390-ccw/virtio-scsi.h](pc-bios/s390-ccw/virtio-scsi.h)
- [pc-bios/s390-ccw/virtio.c](pc-bios/s390-ccw/virtio.c)
- [pc-bios/s390-ccw/virtio.h](pc-bios/s390-ccw/virtio.h)

</details>



This page provides an in-depth explanation of the firmware images and ROM blobs shipped with QEMU, detailing their storage, management, and loading during guest boot. It covers the `pc-bios/` directory (which includes option ROMs, the s390 CCW bootloader, VOF files, device trees, and keymaps), the `roms/` submodules (such as SeaBIOS, SLOF, OpenSBI, and edk2), and the mechanisms by which firmware images are loaded into guest memory via QEMU's executable loader (`hw/core/loader.c`) and fed to the guest via the firmware configuration device (`fw_cfg`).

---

## 1. Firmware and ROM Blobs in QEMU

QEMU hosts a variety of firmware blobs, firmware loader binaries, and device option ROMs to support multiple guest machine types and architectures. These blobs are essential to booting guests, providing initial CPU code, device firmware, or environment configurations like device trees and keymaps. QEMU organizes these firmware resources primarily under:

- **`pc-bios/` directory:** Contains firmware files for different machine types, including:
  - Option ROMs for PCI devices.
  - s390 CCW bootloader (for s390x guests) [pc-bios/s390-ccw/main.c:1-25]().
  - VOF (Virtual Option Firmware) files.
  - Device trees and keyboard keymaps.

- **`roms/` submodules:** Git submodules containing external firmware projects integrated into QEMU, such as:
  - **SeaBIOS:** A standard x86 BIOS implementation.
  - **SLOF:** The server BIOS firmware for POWER architecture.
  - **OpenSBI:** RISC-V supervisor binary interface firmware.
  - **edk2:** UEFI firmware implementation, primarily for x86 and ARM machines.

Sources: `pc-bios/s390-ccw/main.c:1-25]()`

---

## 2. pc-bios/ Directory Components

### 2.1 Option ROMs

Option ROMs are device firmware blobs stored under `pc-bios/` that QEMU attaches to emulated PCI or other buses. They enable devices to provide additional initialization or boot functionality (e.g., network PXE boot).

Sources: `pc-bios/s390-ccw/netmain.c:1-35()`

### 2.2 s390 CCW Bootloader

For the IBM System z (s390x) architecture, the bootloader is implemented as a special boot block and IPL (Initial Program Load) logic. This code is located in `pc-bios/s390-ccw/`:

- The **bootloader binary** (`s390-ccw.img`) is usually loaded into guest memory towards the high end of RAM as a stage 1 bootloader [pc-bios/s390-ccw/Makefile:113-120]().
- The `pc-bios/s390-ccw/main.c` file implements the s390 virtio CCW loading program, which sets up device identification via `write_subsystem_identification()` [pc-bios/s390-ccw/main.c:45-55]() and IPL block management via `boot_setup()` [pc-bios/s390-ccw/main.c:218-238]().
- The bootloader logic verifies device readiness and configures load parameters before transferring control to the main kernel.
- The **bootmap interpreter code** (`pc-bios/s390-ccw/bootmap.c`) assists in parsing the boot map data structures (such as zIPL headers and ECKD structures) needed via `verify_boot_info()` [pc-bios/s390-ccw/bootmap.c:68-96]().

This specialized bootloader handles the conventions and unique boot paths of the s390 architecture, including ECKD DASD device booting and virtio device integration [pc-bios/s390-ccw/main.c:119-125]().

Sources: `pc-bios/s390-ccw/main.c:45-55](), [pc-bios/s390-ccw/bootmap.c:68-96](), [pc-bios/s390-ccw/Makefile:113-120()`

### 2.3 Virtual Option Firmware (VOF), Device Trees, and Keymaps

- VOF files are firmware blobs that provide device configuration or firmware interfaces.
- Device trees (DTBs), essential for non-x86 platforms (like ARM and RISC-V), describe hardware layouts to the firmware or operating system [hw/arm/boot.c:14-30]().
- Keymaps provide keyboard translation tables for user input devices.

All these files reside in the `pc-bios/` or related directories and can be loaded into guest memory or accessed by firmware through the `fw_cfg` mechanism.

Sources: `hw/arm/boot.c:14-30()`

---

## 3. roms/ Submodules

QEMU leverages external firmware projects integrated as git submodules beneath `roms/`. These are built and included at runtime to supply guest firmware:

| Submodule | Description | Architectures | Location |
|-----------|-------------|---------------|----------|
| SeaBIOS   | x86 BIOS firmware providing legacy BIOS services and boot capabilities via BIOS interrupts | x86 (PC machines) | `roms/SeaBIOS/` |
| SLOF      | Server LPAR Operating Firmware for IBM POWER systems; provides firmware/boot services on PPC | PowerPC | `roms/SLOF/` |
| OpenSBI   | Open Source RISC-V Supervisor Binary Interface implementation, used for RISC-V machine firmware | RISC-V | `roms/OpenSBI/` |
| edk2      | UEFI firmware implementation; supports x86_64 and ARM platforms | x86_64, ARM | `roms/edk2/` |

These submodules are typically fetched and built independently to provide users with up-to-date firmware images conforming to the latest specifications.

Sources: `pc-bios/s390-ccw/Makefile:10-12()`

---

## 4. Firmware Image Loading in QEMU

### 4.1 hw/core/loader.c: Executable Loader

The primary code unit handling firmware and ROM image loading into guest physical memory is `hw/core/loader.c`.

- **Responsibilities:**
  - Load firmware blobs and ROM images from disk [hw/core/loader.c:79-100]().
  - Verify image sizes and prevent overflows in guest memory [hw/core/loader.c:144-176]().
  - Support loading different image formats, including raw binaries and known executable formats like ELF and U-Boot images.
  - Integrate images into the memory map via the `rom_add_blob_fixed()` and `rom_add_file_fixed_as()` functions [hw/core/loader.c:132-175]().

- **Key functions:**
  - `load_image_targphys_as()`: Loads a firmware image file into a physical address range in a specified address space (usually system RAM or ROM) [hw/core/loader.c:144-176]().
  - `get_image_size()`: Helper to determine the file size safely [hw/core/loader.c:79-100]().
  - `rom_add_blob_fixed()` and `rom_add_file_fixed_as()`: Map the loaded data into the emulated machine's memory space [hw/core/loader.c:132-175]().

- The loader handles error cases such as undersized files, files exceeding size limits, and permission problems [hw/core/loader.c:144-176]().

- Firmware blobs are often loaded at fixed addresses depending on architecture and platform conventions (e.g., BIOS at top of RAM for x86, IPL code in s390 at fixed stage1 locations).

Sources: `hw/core/loader.c:79-176()`

---

## 5. Firmware Configuration Device (`hw/nvram/fw_cfg.c`)

The `fw_cfg` subsystem emulates a QEMU-specific device that provides firmware (BIOS/UEFI) with configuration data and access to firmware blobs.

- **Functionality:**
  - Hosts a set of firmware blobs and configuration items accessible to the guest firmware through a special memory or I/O mechanism.
  - Provides files such as kernel command line strings, device tree blobs, splash screens, boot menu parameters, and optionally larger firmware files [hw/nvram/fw_cfg.c:78-117]().
  - Supports virtual file directory semantics with selector keys identifying items by 16-bit IDs [hw/nvram/fw_cfg.c:78-117]().
  - Includes support for DMA transfers for large blobs when enabled [include/hw/nvram/fw_cfg.h:70-73]().

- **Implementation details:**
  - Firmware blobs and configuration entries are represented by `FWCfgEntry` structures [hw/nvram/fw_cfg.c:61-68]().
  - Entries can be static data, files, or callbacks that dynamically provide data.
  - The `fw_cfg` device is typically initialized during machine setup, adding necessary firmware files.

- **Boot device and boot menu selection:**
  - Boot device selection and boot menus are exposed as fw_cfg entries (`FW_CFG_BOOT_DEVICE`, `FW_CFG_BOOT_MENU`), which guest firmware can query to determine the boot flow [hw/nvram/fw_cfg.c:78-117]().
  - Splash screens and boot splash times can also be configured via fw_cfg [hw/nvram/fw_cfg.c:180-201]().

Sources: `hw/nvram/fw_cfg.c:61-117](), [hw/nvram/fw_cfg.c:180-201](), [include/hw/nvram/fw_cfg.h:57-80()`

---

## 6. Data Flow and Interactions

The firmware and ROM blob handling chain can be summarized as follows:

Title: "Firmware and ROM Loading Flow"
```mermaid
flowchart LR
    A["DiskFirmwareROMFiles"] -->|Files present in| B["pcbiosAndRomsDirs"]
    B -->|QEMU Loader reads| C["hw/core/loader.c"]
    C -->|Maps into guest memory via| D["rom_add_blob_fixed_as"]
    C -->|Firmware images added to| E["hw/nvram/fw_cfg.c"]
    E -->|Guest firmware reads configuration and files via| F["GuestFirmwareBIOSUEFI"]
    F -->|Boots Guest OS using firmware blobs|

    subgraph FirmwareStorage
        B
    end

    subgraph ImageLoading
        C
        D
    end

    subgraph ConfigurationInterface
        E
    end

    subgraph GuestBootProcess
        F
    end
```

### Explanation:

- Firmware files from the `pc-bios` directory or `roms` submodules are compiled, built, or copied into the QEMU installation.
- When a machine instance is started, QEMU reads these firmware blobs using functions in `hw/core/loader.c`.
- The loader places these binary images into the guest physical address space, frequently in ROM or reserved RAM regions.
- The files and configuration (e.g., device tree blobs, keymaps) are also registered in the `fw_cfg` device.
- Guest firmware running inside the VM accesses the `fw_cfg` device to read firmware-specific files and configurations.
- Finally, the guest firmware uses these blobs and configuration to boot the guest operating system.

Sources: `hw/core/loader.c:144-176](), [hw/nvram/fw_cfg.c:78-117()`

---

## 7. Code Entity Overview and Key Classes/Functions

### 7.1 Firmware Loader (`hw/core/loader.c`)

- **`load_image_targphys_as(const char *filename, hwaddr addr, uint64_t max_sz, AddressSpace *as, Error **errp)`** [hw/core/loader.c:144-176]()
  - Loads a firmware or boot blob from a file named `filename`.
  - Places the blob at physical guest address `addr`.
  - Ensures the size does not exceed `max_sz`.
  - If `as` is `NULL`, the default system memory address space is used.
  - Validates and manages errors, ensuring safe load.
  
- **`rom_add_blob_fixed()` / `rom_add_file_fixed_as()`** [hw/core/loader.c:132-175]()
  - Helper functions that map a blob/file into a fixed place in guest physical memory.
  - `rom_add_file_fixed_as` allows specifying the address space.
  
- **`get_image_size()` and `load_image_size()`** [hw/core/loader.c:79-120]()
  - Functions to get the size of firmware blobs, useful for validating before loading.

### 7.2 Firmware Configuration Device (`hw/nvram/fw_cfg.c`)

- **Core Structures:**
  - `FWCfgEntry`: Represents a firmware config file or data blob [hw/nvram/fw_cfg.c:61-68]().
  - `FWCfgState`: The device state representing the fw_cfg device [include/hw/nvram/fw_cfg.h:57-80]().

- **Key Functions:**
  - `fw_cfg_add_file()`: Adds a firmware file to fw_cfg entries [hw/nvram/fw_cfg.c:199-200]().
  - `fw_cfg_modify_i16()` and related: Modify small config entries like boot device id.
  
- **File-based boot config insertion:**
  - Splash screen files and boot menu times are added as fw_cfg files if configured [hw/nvram/fw_cfg.c:180-201]().

Sources: `hw/core/loader.c:79-176](), [hw/nvram/fw_cfg.c:61-201](), [include/hw/nvram/fw_cfg.h:57-80()`

---

## 8. Example Firmware Loading Flow (s390 CCW)

To illustrate how firmware loading happens for the s390 architecture:

Title: "s390CCWBootFlow"
```mermaid
flowchart TD
    St1["S390IPLDeviceEmitsFirmwareParameters"] --> St2["QEMUFindsS390CCWFirmwareImageFilename"]
    St2 --> St3["hw/core/loader.c:load_image_targphys_as loads s390-ccw.img at ZIPL_IMAGE_START"]
    St3 --> St4["pc-bios/s390-ccw/main.c:boot_setup reads IPLB and bootmaps"]
    St4 --> St5["pc-bios/s390-ccw/bootmap.c:verify_boot_info checks boot info"]
    St5 --> St6["pc-bios/s390-ccw/jump2ipl.c:jump_to_low_kernel boots OS kernel"]

    St1 --> St2 --> St3 --> St4 --> St5 --> St6
```

- The s390 IPL device logic (`pc-bios/s390-ccw/main.c` and `pc-bios/s390-ccw/bootmap.c`) locates the firmware image [pc-bios/s390-ccw/main.c:218-238]().
- The image is loaded into guest memory near the top of RAM with loader utilities [hw/core/loader.c:144-176]().
- The boot blocks and IPLB structures provide control data for bootloader operation [pc-bios/s390-ccw/main.c:57-63]().
- Control is transferred to firmware code loaded at fixed addresses, starting the guest boot process [pc-bios/s390-ccw/bootmap.c:68-96]().

Sources: `hw/core/loader.c:144-176](), [pc-bios/s390-ccw/main.c:57-238](), [pc-bios/s390-ccw/bootmap.c:68-96()`

---

## 9. Summary Table of Key File Roles

| Location            | Role                                                            |
|---------------------|-----------------------------------------------------------------|
| `pc-bios/`          | Prebuilt option ROMs, device trees, VOF, keymaps, s390 bootloader|
| `roms/`             | External firmware projects (SeaBIOS, SLOF, OpenSBI, edk2)       |
| `hw/core/loader.c`  | Firmware image loading from host filesystem into guest memory   |
| `hw/nvram/fw_cfg.c` | Firmware configuration device emulation                         |
| `pc-bios/s390-ccw/` | s390-specific bootloader and IPL support                        |

Sources: `hw/core/loader.c:1-50](), [hw/nvram/fw_cfg.c:1-50](), [pc-bios/s390-ccw/main.c:1-30()`

---

## Sources

- `hw/arm/boot.c:1-30` — ARM kernel loader and device tree integration.
- `hw/core/loader.c:1-227` — Firmware loading functions, image size checking, blob mapping.
- `hw/nvram/fw_cfg.c:1-212` — Firmware configuration device implementation, adding firmware files, boot options.
- `include/hw/nvram/fw_cfg.h:1-80` — FW configuration device structures and definitions.
- `pc-bios/s390-ccw/main.c:1-239` — s390 CCW bootloader logic, bootparm handling, IPL device identification.
- `pc-bios/s390-ccw/bootmap.c:1-216` — s390 bootmap interpreter for DASD devices.
- `pc-bios/s390-ccw/s390-ccw.h:1-60` — s390 bootloader shared definitions.
- `pc-bios/s390-ccw/Makefile:1-120` — s390-ccw build configuration and submodule handling.
- `pc-bios/s390-ccw/virtio.c:1-50` — Virtio driver primitives for s390 bootloader.

---

## Diagrams to Bridge System Concepts and Code Entities

### Diagram 1: Firmware Storage and Loading Architecture

Title: "FirmwareStorageAndLoadingArchitecture"
```mermaid
flowchart LR
    FS["HostFirmwareFilespcBiosRoms"] --> Loader["hw/core/loader.c:load_image_targphys_as"]
    Loader --> MemMap["GuestPhysicalMemory"]
    Loader --> FWCfg["hw/nvram/fw_cfg.c:fw_cfg_add_file"]
    FWCfg -->|Accessible to| FirmwareGuest["GuestFirmwareBIOSUEFIBootloader"]
```

Sources: `hw/core/loader.c:144-176](), [hw/nvram/fw_cfg.c:180-201()`

### Diagram 2: s390 Firmware Boot Flow

Title: "s390FirmwareBootFlowCodeMapping"
```mermaid
flowchart TD
    IPLDevice["DeviceS390IPLpcBiosS390CcwMain"] -->|Invoke| Loader["hw/core/loader.c:load_image_targphys_as"]
    Loader -->|Load Firmware files| Mem["GuestRAMatFixedAddress"]
    Mem --> Bootmap["pc-bios/s390-ccw/bootmap.c:verify_boot_info"]
    Bootmap --> BootLoader["pc-bios/s390-ccw/main.c:boot_setup"]
    BootLoader -->|Set Entry Point| CPU["GuestCPUStart"]
    CPU --> OS["GuestOSBooted"]
```

Sources: `hw/core/loader.c:144-176](), [pc-bios/s390-ccw/main.c:45-238](), [pc-bios/s390-ccw/bootmap.c:68-96()`

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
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



QEMU employs a hybrid build system architecture combining a traditional POSIX shell-based `configure` script frontend with a modern Meson build system backend using Ninja as the primary build executor [configure:1-60](), [Makefile:140-173](). This design accommodates the complex cross-platform, multi-architecture, and cross-compilation requirements of QEMU development, providing flexibility for environment detection, code generation, and compilation orchestration.

This page offers a high-level overview of the build system's architecture, its main components, cross-compilation support, and the compilation workflow. Detailed technical explanations on configuration detection, Meson build definitions, QAPI code generation, Rust integration, and compilation phases are covered in the child page [Configuration and Build Process](#2.1).

---

## Build System Architecture Overview

QEMU’s build system operates across three logical layers:

1.  **Configuration Layer**  
    The `configure` shell script serves as the initial user interface [configure:1-60](). It performs host environment detection, dependency discovery, and command-line option parsing [configure:202-245](). It generates `config-host.mak` [configure:1-60]() and delegates declarative definitions to Meson.

2.  **Build Definition Layer**  
    The Meson build scripts (`meson.build` and subprojects) declaratively define build targets, dependencies, compiler and linker flags, and code generation steps [meson.build:1-50](). This layer integrates native C, generated code (e.g., QAPI), and Rust components into a unified build graph.

3.  **Execution Layer**  
    A traditional top-level `Makefile` provides user convenience by coordinating configuration status checks and invoking the Ninja build tool (`build.ninja`) [Makefile:81-173]().

### Build System Data Flow and Code Entities

Title: QEMU Build System Data Flow and Code Entities
```mermaid
flowchart TD
    user["User"] --> configure["configure shell script [configure:1-60]"]
    configure --> env_detect["Environment & toolchain probe [meson.build:82-128]"]
    configure --> options_parse["Option parsing [configure:202-245]"]
    
    env_detect --> config_host_mak["config-host.mak [meson.build:32]"]
    options_parse --> meson_options["meson_options.txt [meson_options.txt:1-50]"]
    
    config_host_mak --> meson_setup["Meson setup [meson.build:1-10]"]
    meson_options --> meson_setup
    
    meson_setup --> build_ninja["build.ninja [Makefile:117-125]"]
    build_ninja --> makefile["Makefile wrapper [Makefile:140-173]"]
    makefile --> ninja["Ninja build executor [Makefile:168-173]"]
    ninja --> qemu_binaries["QEMU targets & tests [tests/Makefile.include:3-37]"]
```

This workflow highlights how the `configure` script prepares the build environment and parameters, resulting in a Meson-driven Ninja build wrapped by the Makefile interface [configure:1-60](), [Makefile:81-173]().

**Sources:** [configure:1-60](), [configure:202-245](), [meson.build:1-50](), [meson.build:32](), [meson.build:82-128](), [meson_options.txt:1-50](), [Makefile:81-173](), [tests/Makefile.include:3-37]()

---

## Configuration Phase

The `configure` shell script is responsible for probing the host environment and setting up essential build parameters while avoiding heavy configuration overhead by delegating extensive logic to Meson [configure:1-60]().

### Key Responsibilities:

- **Host OS and CPU detection:** Determines the host system and CPU architecture via compilation tests, identifying hosts such as `x86_64`, `aarch64`, `ppc64`, `riscv64`, etc. [meson.build:55-60]().
- **Toolchain verification:** Checks for the presence and minimal required versions of essential tools, including `cc`, `rustc` (>= 1.83.0), `bindgen` (>= 0.60.0), and Python installations [meson.build:82-128]().
- **Configure option parsing:** Parses user-supplied flags (`--enable-*`, `--disable-*`, `--cross-prefix=*`, etc.) and maps them into Meson-compatible option variables [configure:202-245](), [scripts/meson-buildoptions.sh:2-90]().

For full configuration process details, see the child page [Configuration and Build Process](#2.1).

**Sources:** [configure:202-245](), [meson.build:55-128](), [scripts/meson-buildoptions.sh:2-90]()

---

## Build Definition Layer (Meson)

Meson is used as QEMU’s primary build system backend, defining the complete build graph, source files, compiler arguments, and code generation steps [meson.build:1-50]().

### Core Elements:

- **Project declaration:** The top-level `meson.build` declares the QEMU project, specifying minimum Meson versions (>= 1.6.0), base languages (`c`, optionally `cpp`, `objc`, and `rust`), and global build options [meson.build:1-10]().
- **Source sets and target directories:** Meson’s `sourceset` module groups sources by target binaries such as `x86_64-softmmu`, `linux-user`, or `bsd-user` [meson.build:28](), [meson.build:59-74]().
- **Code generation integration:** Includes build dependencies and custom targets to generate code from the QAPI schema, trace events, and keymap/code generators [meson.build:52-56](), [ui/meson.build:20-32]().

Title: Build Definition to Code Entities
```mermaid
graph TD
    meson_project["meson.build [meson.build:1-10]"] --> lang_support["Languages: C, Rust [meson.build:82-110]"]
    lang_support --> rust_check["rustc check [meson.build:101-110]"]
    lang_support --> bindgen_check["bindgen check [meson.build:115-128]"]
    meson_project --> source_sets["sourceset module [meson.build:28]"]
    source_sets --> target_dirs["target_dirs parsing [meson.build:59-74]"]
    target_dirs --> have_system["have_system (SoftMMU) [meson.build:68-72]"]
    target_dirs --> have_user["have_user (Linux/BSD User) [meson.build:74]"]
```

This diagram shows how the Meson build script organizes language support and source sets for different execution targets.

**Sources:** [meson.build:1-10](), [meson.build:28](), [meson.build:59-74](), [meson.build:82-128](), [ui/meson.build:20-32]()

---

## Cross-Compilation Support

QEMU's build system provides comprehensive cross-compilation capabilities to build binaries targeting different architectures or platforms than the host environment.

- **Cross-Prefix Configuration:** The `configure` script accepts `--cross-prefix=` parameters to target external toolchains and set up cross-compilation execution flags [configure:205-207]().
- **Containerized Builds:** For testing and isolated compilation (such as TCG guest tests), container wrappers and integration scripts under `tests/docker/` and `tests/tcg/meson.build` allow automatic cross-compiler discovery and execution within targeted container environments [tests/tcg/meson.build:80-115]().

**Sources:** [configure:175-180](), [configure:205-207](), [tests/tcg/meson.build:80-115]()

---

## Rust Integration

Rust is tightly integrated into QEMU’s build process to leverage safety and concurrency features for device and core components.

- **Tooling and Bindings:** Requires `rustc` and `bindgen` to generate seamless bindings between C and Rust parts [meson.build:95-128]().
- **Workspace and Crates:** Rust source code resides under the `rust/` directory and is compiled as part of the overall build graph managed by Meson.
- **Lints and Options:** Stricter Rust linting can be enabled via `--enable-strict-rust-lints` [meson.build:137](), [scripts/meson-buildoptions.sh:56-57]().

For a detailed overview of Rust code organization, bindings, and examples of writing Rust devices, see the child page [Rust Integration](#2.2).

**Sources:** [meson.build:95-146](), [meson_options.txt:1-130](), [scripts/meson-buildoptions.sh:56-57]()

---

## Build Execution Layer (Makefile and Ninja)

While Meson generates the Ninja build files (`build.ninja`), QEMU provides a traditional `Makefile` that acts as a user-friendly frontend for invoking Ninja and other build tools [Makefile:81-173]().

- **Ninja invocation:** The Makefile translates `make` commands into Ninja invocations, passing appropriate flags for parallel execution, job server integration, and target selection [Makefile:140-173]().
- **Reconfiguration:** When configuration files (`config-host.mak`, `build.ninja`) become stale, the Makefile automatically triggers re-running `configure` and Meson setup [Makefile:81-125]().

Title: Makefile to Ninja Execution Mapping
```mermaid
sequenceDiagram
    participant User as User [Makefile:33]
    participant Makefile as Makefile [Makefile:81-89]
    participant Ninja as Ninja [Makefile:168-173]
    participant Compiler as Compiler

    User->>Makefile: make all
    Makefile->>Makefile: check config-host.mak
    Makefile->>Ninja: run-ninja (ninja-cmd-goals)
    Ninja->>Compiler: cc / rustc compilation
    Compiler-->>Ninja: Objects / Binaries
    Ninja-->>Makefile: Build complete
    Makefile-->>User: Done
```

This diagram illustrates how the traditional Makefile passes build execution control to Ninja, which drives compilation with the underlying toolchain.

**Sources:** [Makefile:33](), [Makefile:81-125](), [Makefile:140-173](), [tests/Makefile.include:3-37]()

---

## Testing Framework Integration

QEMU’s build system integrates extensive testing frameworks to validate code correctness across targets and configurations.

- **Test Suites:** Tests are categorized into `quick` (default), `slow`, and `thorough` suites [meson.build:11-18](), [tests/Makefile.include:3-37]().
- **Functional Tests:** Python-based functional tests reside in `tests/functional/` and are integrated as Meson test targets [tests/functional/meson.build:1-143]().
- **TCG Tests:** Emulation tests are configured via `tests/tcg/meson.build`, supporting cross-compilers and containerized execution [tests/tcg/meson.build:1-203]().

For extensive details on testing configuration and CI pipelines, see the child page [Continuous Integration and Containers](#2.3).

**Sources:** [meson.build:11-18](), [tests/Makefile.include:3-37](), [tests/functional/meson.build:1-143](), [tests/tcg/meson.build:1-203]()

---

For further details on specific build subsystems, explore the child pages:
- [Configuration and Build Process](#2.1)
- [Rust Integration](#2.2)
- [Continuous Integration and Containers](#2.3)

---

# Page: Configuration and Build Process

# Configuration and Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [backends/meson.build](backends/meson.build)
- [block/meson.build](block/meson.build)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [docs/meson.build](docs/meson.build)
- [docs/sphinx/qapidoc.py](docs/sphinx/qapidoc.py)
- [hw/core/machine-hmp-cmds.c](hw/core/machine-hmp-cmds.c)
- [hw/core/machine-qmp-cmds.c](hw/core/machine-qmp-cmds.c)
- [include/system/qmp-cpu.h](include/system/qmp-cpu.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [qapi/accelerator.json](qapi/accelerator.json)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/stats.json](qapi/stats.json)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/oss-fuzz/output_reproducer.py](scripts/oss-fuzz/output_reproducer.py)
- [scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py](scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [stubs/meson.build](stubs/meson.build)
- [stubs/qmp-cpu-arm.c](stubs/qmp-cpu-arm.c)
- [stubs/qmp-cpu-i386.c](stubs/qmp-cpu-i386.c)
- [stubs/qmp-cpu-loongarch.c](stubs/qmp-cpu-loongarch.c)
- [stubs/qmp-cpu-riscv.c](stubs/qmp-cpu-riscv.c)
- [stubs/qmp-cpu-s390x.c](stubs/qmp-cpu-s390x.c)
- [target/arm/arm-qmp-cmds.c](target/arm/arm-qmp-cmds.c)
- [target/loongarch/loongarch-qmp-cmds.c](target/loongarch/loongarch-qmp-cmds.c)
- [target/mips/system/mips-qmp-cmds.c](target/mips/system/mips-qmp-cmds.c)
- [target/ppc/ppc-qmp-cmds.c](target/ppc/ppc-qmp-cmds.c)
- [target/riscv/riscv-qmp-cmds.c](target/riscv/riscv-qmp-cmds.c)
- [target/s390x/cpu_models_system.c](target/s390x/cpu_models_system.c)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/fp/meson.build](tests/fp/meson.build)
- [tests/functional/meson.build](tests/functional/meson.build)
- [tests/functional/qemu_test/ports.py](tests/functional/qemu_test/ports.py)
- [tests/functional/qemu_test/uncompress.py](tests/functional/qemu_test/uncompress.py)
- [tests/functional/qemu_test/utils.py](tests/functional/qemu_test/utils.py)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/doc-interleaved-section.err](tests/qapi-schema/doc-interleaved-section.err)
- [tests/qapi-schema/doc-interleaved-section.json](tests/qapi-schema/doc-interleaved-section.json)
- [tests/qapi-schema/meson.build](tests/qapi-schema/meson.build)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [tests/tcg/meson.build](tests/tcg/meson.build)
- [tests/tcg/mipsel/meson.build](tests/tcg/mipsel/meson.build)
- [tests/unit/meson.build](tests/unit/meson.build)
- [tests/unit/test-qga.c](tests/unit/test-qga.c)
- [ui/meson.build](ui/meson.build)
- [util/meson.build](util/meson.build)

</details>



## Purpose and Scope

This document details QEMU's configuration and build system components, explaining how the codebase transitions from source checkouts to compiled binaries. It covers the entry-point shell script `configure`, the Meson build definitions orchestrated through Ninja and the top-level `Makefile`, the QAPI schema-based code generation pipeline, Rust toolchain detection and integration, and cross-compilation workflows.

Sources: [configure:1-60](), [Makefile:1-20](), [meson.build:1-25]()

---

## Build System Architecture & Configuration Flow

QEMU uses a hybrid build system combining a custom `configure` shell script with the Meson build system. The `configure` script detects host properties, parses traditional autotools-style command-line options, sets up a Python virtual environment containing Meson via `python/scripts/mkvenv.py`, and invokes `meson setup` to generate build files like `build.ninja`.

### QEMU Build System Flow

```mermaid
graph TB
    subgraph "Configuration Phase"
        USER["User runs ./configure"]
        CONFIGURE["configure script"]
        ENV_DETECT["Environment Detection"]
        OPTION_PARSE["Option Parsing"]
        PYTHON_SETUP["Python venv Setup"]
        MESON_SETUP["Meson Configuration"]
    end
    
    subgraph "Generated Files"
        CONFIG_HOST["config-host.mak"]
        BUILD_NINJA["build.ninja"]
        MESON_PRIVATE["meson-private/"]
        MESON_STAMP["meson.stamp"]
    end
    
    subgraph "Build Phase"
        MAKE["make"]
        NINJA["ninja"]
        TARGETS["Target Binaries"]
    end
    
    USER --> CONFIGURE
    CONFIGURE --> ENV_DETECT
    CONFIGURE --> OPTION_PARSE
    CONFIGURE --> PYTHON_SETUP
    CONFIGURE --> MESON_SETUP
    
    ENV_DETECT --> CONFIG_HOST
    PYTHON_SETUP --> MESON_STAMP
    MESON_SETUP --> BUILD_NINJA
    MESON_SETUP --> MESON_PRIVATE
    
    CONFIG_HOST --> MAKE
    BUILD_NINJA --> MAKE
    MESON_STAMP --> BUILD_NINJA
    MAKE --> NINJA
    NINJA --> TARGETS
```

Sources: [configure:62-134](), [Makefile:81-134](), [meson.build:1-25]()

---

## Configure Script Implementation & Option Parsing

The `configure` script handles host platform detection, compiler capability testing, option mapping, and initialization of build artifacts.

### Configure Script Execution Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        check_define["check_define()"]
        do_cc["do_cc()"]
        compile_object["compile_object()"]
        compile_prog["compile_prog()"]
        has["has()"]
        version_ge["version_ge()"]
        error_exit["error_exit()"]
    end
    
    subgraph "Environment and Parsing"
        host_os["host_os Detection"]
        cpu_vars["CPU & Endianness Setup"]
        opt_loop["Command-Line Option Loop"]
        meson_options["Meson Option Translation"]
    end
    
    subgraph "Output Artifacts"
        config_host_mak["config-host.mak"]
        config_log["config.log"]
    end
    
    check_define --> host_os
    cpu_vars --> host_os
    opt_loop --> meson_options
    meson_options --> config_host_mak
    do_cc --> compile_object
    do_cc --> compile_prog
    compile_object --> config_log
    compile_prog --> config_log
    has --> version_ge
    version_ge --> error_exit
```

- **Host Environment Detection**: The script queries compiler predefined macros using `check_define()` to set `host_os`, CPU architecture, and endianness [configure:1-120]().
- **Compilation Tests**: Helper functions `do_cc()`, `compile_object()`, and `compile_prog()` compile test snippets and record diagnostics into `config.log` [configure:104-132]().
- **Option Processing**: Command-line arguments like `--cross-prefix`, `--cc`, `--rustc`, and feature toggles are parsed and translated into Meson options [configure:202-236]().

Sources: [configure:62-241]()

---

## Meson Build Definitions and Dependencies

Meson acts as the primary build definition engine for QEMU, governed by `meson.build` and `meson_options.txt`.

### QEMU Build System File Relationships

```mermaid
graph TB
    subgraph "Source Files"
        CONFIGURE_SCRIPT["configure"]
        MESON_BUILD["meson.build"]
        MESON_OPTIONS["meson_options.txt"]
        MAKEFILE["Makefile"]
        TRACE_EVENTS["trace-events"]
    end
    
    subgraph "Generated Build Files"
        CONFIG_HOST_MAK["config-host.mak"]
        BUILD_NINJA_FILE["build.ninja"]
        MESON_STAMP["meson.stamp"]
        MAKEFILE_NINJA["Makefile.ninja"]
        MAKEFILE_PREREQS["Makefile.prereqs"]
    end
    
    subgraph "Build Scripts"
        MESON_BUILDOPTIONS["scripts/meson-buildoptions.sh"]
        BUILDOPTIONS_PY["scripts/meson-buildoptions.py"]
        SYMLINK_INSTALL["scripts/symlink-install-tree.py"]
    end
    
    subgraph "Build Tools"
        PYTHON_VENV["pyvenv/bin/meson"]
        NINJA_BINARY["ninja"]
        HOST_COMPILER["Host compiler (cc)"]
        RUSTC["rustc"]
    end
    
    CONFIGURE_SCRIPT --> CONFIG_HOST_MAK
    CONFIGURE_SCRIPT --> MESON_STAMP
    MESON_BUILD --> BUILD_NINJA_FILE
    MESON_OPTIONS --> MESON_BUILDOPTIONS
    BUILDOPTIONS_PY --> MESON_BUILDOPTIONS
    TRACE_EVENTS --> BUILD_NINJA_FILE
    
    CONFIG_HOST_MAK --> MAKEFILE_PREREQS
    CONFIG_HOST_MAK --> MAKEFILE_NINJA
    BUILD_NINJA_FILE --> MAKEFILE_NINJA
    MESON_STAMP --> BUILD_NINJA_FILE
    
    PYTHON_VENV --> BUILD_NINJA_FILE
    NINJA_BINARY --> BUILD_NINJA_FILE
    HOST_COMPILER --> BUILD_NINJA_FILE
    RUSTC --> BUILD_NINJA_FILE
```

- `meson.build` sets global project parameters, including minimum Meson version requirements (`>=1.6.0`), C standard (`gnu11`), C++ standard (`gnu++23`), and target architecture lists [meson.build:1-15]().
- Target discovery reads `configs/targets/*.mak` to populate `target_dirs`, defining system (`-softmmu`) and user-mode (`-linux-user`, `-bsd-user`) binaries [meson.build:62-74]().

Sources: [meson.build:1-183](), [meson_options.txt:1-130]()

---

## QAPI Code Generation Pipeline

QEMU defines control interfaces, management commands, and data schemas using QAPI (QEMU API), a JSON-like schema language parsed and compiled into C source and header files during the build.

### QAPI Generation Pipeline and Code Entities

```mermaid
graph TB
    subgraph "Code Entity Space"
        QAPI_PARSER["scripts/qapi/parser.py:QAPISchemaParser"]
        QAPI_SCHEMA["scripts/qapi/schema.py:QAPISchema"]
        QAPI_DEF["scripts/qapi/schema.py:QAPISchemaDefinition"]
        QAPI_VISITOR["scripts/qapi/schema.py:QAPISchemaVisitor"]
        CGEN["scripts/qapi/common.py:cgen()"]
    end
    
    subgraph "Schema Files"
        SCHEMA_JSON["qapi/qapi-schema.json"]
    end
    
    subgraph "Generated C Outputs"
        TYPES_CH["qapi-types-*.c/h"]
        VISIT_CH["qapi-visit-*.c/h"]
        COMMANDS_CH["qapi-commands-*.c/h"]
    end
    
    SCHEMA_JSON --> QAPI_PARSER
    QAPI_PARSER --> QAPI_SCHEMA
    QAPI_SCHEMA --> QAPI_DEF
    QAPI_SCHEMA --> QAPI_VISITOR
    QAPI_VISITOR --> CGEN
    CGEN --> TYPES_CH
    CGEN --> VISIT_CH
    CGEN --> COMMANDS_CH
```

- **`QAPISchemaParser`**: Located in `scripts/qapi/parser.py`, this class tokenizes and parses QAPI schema files and handles include directives [scripts/qapi/parser.py:68-183]().
- **`QAPISchema` & `QAPISchemaDefinition`**: Located in `scripts/qapi/schema.py`, these classes build the in-memory representation of types, objects, enums, and commands [scripts/qapi/schema.py:70-164]().
- **Code Generation**: Generator modules (`scripts/qapi/types.py`, `scripts/qapi/visit.py`, `scripts/qapi/commands.py`) implement the visitor pattern over the schema to emit C structures, serialization functions, and QMP dispatch tables [scripts/qapi/schema.py:165-236]().

Sources: [scripts/qapi/parser.py:68-183](), [scripts/qapi/schema.py:1-164](), [scripts/qapi/common.py:82-129]()

---

## Rust Integration and Toolchain Detection

QEMU integrates Rust code for selected subsystems (such as the PL011 UART device model). The build system enforces strict toolchain version checks before enabling Rust compilation.

### Rust Build Process

```mermaid
graph TD
    subgraph "Rust Source Files"
        RUST_CRATES["rust/Cargo.toml"]
        PL011_RS["rust/hw/char/pl011/src/device.rs"]
    end
    
    subgraph "Meson Configuration"
        MESON_BUILD_ROOT["meson.build"]
        RUSTC_DETECT["Detect rustc compiler"]
        BINDGEN_DETECT["Detect bindgen tool"]
    end
    
    subgraph "Rust Compilation"
        RUSTC_COMPILER["rustc"]
        BINDGEN_TOOL["bindgen"]
    end
    
    subgraph "Output"
        RUST_STATIC_LIB["Static Rust libraries"]
        RUST_BINDINGS["C bindings from bindgen"]
    end
    
    RUST_CRATES --> RUSTC_COMPILER
    PL011_RS --> RUSTC_COMPILER
    MESON_BUILD_ROOT --> RUSTC_DETECT
    MESON_BUILD_ROOT --> BINDGEN_DETECT
    RUSTC_DETECT --> RUSTC_COMPILER
    BINDGEN_DETECT --> BINDGEN_TOOL
    RUSTC_COMPILER --> RUST_STATIC_LIB
    BINDGEN_TOOL --> RUST_BINDINGS
```

- **Toolchain Requirements**: `meson.build` checks that `rustc` is at least version `1.83.0` and `bindgen` is at least version `0.60.0` [meson.build:95-128]().
- **Compilation Setup**: Rust compilation adds global lint arguments and workspace settings via `scripts/rust/rustc_args.py` [meson.build:131-142]().

Sources: [meson.build:95-146](), [rust/meson.build:1-36]()

---

## Compilation Workflow and Ninja Orchestration

The top-level `Makefile` provides traditional make targets (`all`, `clean`, `install`, `check`) while delegating actual build execution to Ninja via `build.ninja`.

### Makefile Integration Bridge

```mermaid
graph TB
    subgraph "Make Targets"
        MAKE_ALL["make all"]
        MAKE_CLEAN["make clean"]
        MAKE_INSTALL["make install"]
        MAKE_CHECK["make check"]
    end
    
    subgraph "Configuration Dependencies"
        CONFIG_HOST_MAK_DEP["config-host.mak"]
        MESON_STAMP_DEP["meson.stamp"]
        BUILD_NINJA_DEP["build.ninja"]
    end
    
    subgraph "Ninja Execution"
        NINJA_CMD["$(NINJA) $(NINJAFLAGS)"]
        RUN_NINJA["run-ninja target"]
    end
    
    MAKE_ALL --> CONFIG_HOST_MAK_DEP
    CONFIG_HOST_MAK_DEP --> MESON_STAMP_DEP
    MESON_STAMP_DEP --> BUILD_NINJA_DEP
    BUILD_NINJA_DEP --> RUN_NINJA
    RUN_NINJA --> NINJA_CMD
```

- **Reconfiguration Triggers**: The Makefile checks `config-host.mak` against configuration inputs (`configure`, `pythondeps.toml`, `VERSION`), automatically reinvoking `./config.status` or `meson setup --reconfigure` if outdated [Makefile:81-136]().
- **Ninja Invocation**: Target rules invoke `$(NINJA)` with flags derived from `MAKEFLAGS` to maintain jobserver integration and parallel execution [Makefile:140-173]().

Sources: [Makefile:36-191](), [tests/Makefile.include:1-70]()

---

# References

- `configure`: [configure:1-241]()
- `meson.build`: [meson.build:1-183]()
- `Makefile`: [Makefile:1-191]()
- `tests/Makefile.include`: [tests/Makefile.include:1-70]()
- `meson_options.txt`: [meson_options.txt:1-130]()
- `scripts/meson-buildoptions.sh`: [scripts/meson-buildoptions.sh:1-98]()
- `scripts/qapi/common.py`: [scripts/qapi/common.py:1-208]()
- `scripts/qapi/schema.py`: [scripts/qapi/schema.py:1-236]()
- `scripts/qapi/parser.py`: [scripts/qapi/parser.py:1-199]()

---

# Page: Rust Integration

# Rust Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/meson.build](docs/meson.build)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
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
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [ui/meson.build](ui/meson.build)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



Rust integration in QEMU provides a framework for developing device models and system components with memory safety and modern language features. This integration leverages QEMU's build infrastructure based on Meson and Cargo to compile and link Rust code alongside C, using generated bindings and safe wrappers to interface with QEMU's core systems.

---

## Directory Structure and Build System

Rust-related components reside mainly within the `rust/` directory, organized as follows:

- **`rust/Cargo.toml`**  
  Defines the Rust workspace, listing crates for devices, QOM helpers, bindings, and macros.

- **`rust/meson.build`**  
  Meson build rules to integrate Rust compilation into QEMU’s build process. It handles detecting the Rust compiler (`rustc`) and `bindgen` presence (version checks), defines compiler flags, and configures building of Rust crates and generation of bindings [rust/meson.build:1-20]() and [rust/meson.build:36]().

- **`rust/bindings/`**  
  Contains Rust bindings generated by `bindgen` and manual safe wrappers to QEMU’s C APIs.

- **`rust/hw/`**  
  Rust implementations of hardware devices under QEMU emulation, e.g., `pl011` UART (`rust/hw/char/pl011`) and HPET timer (`rust/hw/timer/hpet`).

The standard build flow for Rust code begins when the `configure` script checks for required Rust tools (`rustc` ≥ 1.83.0, `bindgen` ≥ 0.60.0) [configure:210-230](), [meson.build:96-128](). If all required tools are present, Meson coordinates with Cargo to manage build dependencies, compiler flags, and integration with the overall QEMU build pipeline. Bindings are generated using `bindgen`, and Cargo compiles the Rust crates, linking them directly into QEMU binaries [rust/meson.build:27-36]().

### Diagram: Rust Build Integration Architecture

```mermaid
graph TD
    conf["configure"] -->|detects| rustc["rustc / bindgen"]
    rustc --> meson["meson.build"]
    meson -->|invokes workspace| cargo["rust/Cargo.toml"]
    cargo -->|compiles crates| crates["rust/hw/ and rust/bindings/"]
    crates -->|links objects| qemu["QEMU Binaries"]
```

Sources: `configure`, `meson.build`, `rust/meson.build`, `rust/Cargo.toml`.

---

## Bindings to C APIs

Rust interacts with QEMU’s existing C subsystems through two distinct layers of bindings:

1. **Raw Bindings**  
   Automatically generated with `bindgen` from QEMU’s C headers, exposed in the `rust/bindings` crate. These bindings provide unsafe Rust access to C functions, types, and macros.

2. **Safe Wrappers**  
   Located in the `rust/bindings` crate, these wrappers provide idiomatic Rust interfaces around the raw bindings. They abstract unsafe operations, managing:
   - Big QEMU Lock (BQL) handling via `BqlRefCell` wrapper types for safe shared mutable access.
   - Core QEMU structures such as `MemoryRegion`, chardev frontends, timers, and interrupt controllers.
   - Utilities for memory safety and concurrency compliance without performance penalties.

This layered approach enables Rust device implementations to call into core QEMU subsystem APIs safely and idiomatically without directly handling raw pointers or manual lock primitives.

### Diagram: C-to-Rust API Binding Flow

```mermaid
graph LR
    subgraph RustSpace["Rust Space"]
        dev["rust/hw/char/pl011"] -->|uses| wrappers["Safe Wrappers"]
        wrappers -->|invokes unsafe| raw["Raw Bindgen Bindings"]
    end

    subgraph CSpace["C Space"]
        raw -->|extern C calls| headers["QEMU C Headers"]
        headers --> subsystems["Core QEMU Subsystems (BQL, MMIO)"]
    end
```

Sources: `rust/hw/char/pl011/src/device.rs`, `docs/devel/rust.rst`.

---

## QOM Object Model in Rust

QEMU’s fundamental object system (`QOM`) is implemented in C (`qom/object.c`, `include/qom/object.h`) with a rich type, property, and interface system. Rust integrates with this model using procedural macros and traits:

- **Traits and Procedural Macros**:  
  Rust structs representing devices derive QOM implementations with procedural macros such as `#[derive(qom::Object)]`. These macros generate standard QOM boilerplate to register the Rust struct as a QOM type with the required vtables and runtime data [rust/hw/char/pl011/src/device.rs:95-140]().

- **Inheritance with `qom_isa!` Macro**:  
  Defines inheritance hierarchies between device types, associating a Rust struct with QOM parent classes. For example, `PL011State` inherits through a chain: `SysBusDevice -> DeviceState -> Object` [rust/hw/char/pl011/src/device.rs:131]().

- **Traits `ObjectImpl`, `DeviceImpl`**:  
  Provide methods for QOM lifecycle hooks:
  - `INSTANCE_INIT`: Initialize the instance’s fields.
  - `REALIZE`: Finalize and realize the device enabling MMIO regions, IRQs, etc.  
  [rust/hw/char/pl011/src/device.rs:160-171]().

### Diagram: QOM Object Model Code Entities

```mermaid
graph TD
    macro["#[derive(qom::Object)]"] -->|generates vtables| reg["type_register_static()"]
    isa["qom_isa!()"] -->|establishes parent type| parent["SysBusDevice / DeviceState"]
    objImpl["ObjectImpl Trait"] -->|implements| init["INSTANCE_INIT hook"]
    devImpl["DeviceImpl Trait"] -->|implements| realize["REALIZE hook"]
    init --> state["PL011State"]
    realize --> state
```

Sources: `rust/hw/char/pl011/src/device.rs`, `qom/object.c`, `include/qom/object.h`.

---

## Writing Devices in Rust

Rust devices are constructed by:

- Defining a **state struct** annotated with `#[derive(qom::Object)]`.
- Using `BqlRefCell` for interior mutability of registers and state that must be accessed under the Big QEMU Lock.
- Implementing traits for device behavior, such as memory-mapped I/O handlers (`read`/`write` methods) and initialization/realization logic.

### Example: PL011 UART Device

- **State struct `PL011State`**  
  Contains the parent device (`SysBusDevice`), MMIO region, chardev frontend, and register state wrapped in `BqlRefCell` [rust/hw/char/pl011/src/device.rs:95-123]().

- **Register access methods**  
  Functions like `PL011Registers::read` and `write` handle guest MMIO accesses, ensuring safe modifications inside the BQL lock [rust/hw/char/pl011/src/device.rs:180-207]().

- **QOM registration and init**  
  Implements `INSTANCE_INIT` to set initial register values and `REALIZE` to initialize MMIO regions [rust/hw/char/pl011/src/device.rs:145-171]().

### Example: HPET Timer Device

- Housed in `rust/hw/timer/hpet/`.
- Demonstrates integration with QEMU timer APIs and its `fw_cfg` interface [rust/hw/timer/hpet/src/device.rs:1-20]().

### Summary Table: Rust Device vs C Equivalent

| Rust Entity                                   | Description                          | C Equivalent Symbol                  |
|----------------------------------------------|------------------------------------|------------------------------------|
| `PL011State`                                 | Device state struct                 | `struct PL011State` (`hw/char/pl011.c`)         |
| `#[derive(qom::Object)]`                      | QOM boilerplate derivation         | `type_register_static(&info)` in C   |
| `qom_isa!(PL011State, SysBusDevice, ...)`   | Inheritance declaration             | QOM parent struct relationships       |
| `INSTANCE_INIT` trait impl                    | Instance initialization method      | `pl011_instance_init()`              |
| `REALIZE` trait impl                          | Device realization method           | `pl011_realize()`                   |
| `PL011Registers::read` and `write`            | MMIO read/write handlers            | `pl011_mmio_read()/write()`         |
| `BqlRefCell`                                  | Big QEMU Lock safe mutable wrapper | Manual BQL lock in C code              |

Sources: `rust/hw/char/pl011/src/device.rs`, `rust/hw/timer/hpet/src/device.rs`, `hw/timer/hpet.c`.

---

# Summary

Rust integration in QEMU is a carefully constructed system involving:

- Build system support via Meson and Cargo to compile Rust alongside C.
- Generated bindings with `bindgen` plus safe Rust wrappers to interact with QEMU C internals.
- Procedural macros and traits implementing the QOM model in Rust for seamless object and device lifecycle management.
- Guarded mutable state with BQL-aware wrappers.
- Real device examples like PL011 UART and HPET timer demonstrating idiomatic Rust device development integrated into QEMU’s emulation infrastructure.

This framework allows contributors to leverage Rust’s safety and expressiveness while fully interoperating with QEMU’s existing C codebase.

---

**Sources:**  
- `rust/meson.build`, `configure`, `meson.build`  
- `rust/hw/char/pl011/src/device.rs`  
- `rust/hw/timer/hpet/src/device.rs`  
- `docs/devel/rust.rst`  
- `hw/timer/hpet.c`

---

# Page: Continuous Integration and Containers

# Continuous Integration and Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.d/base.yml](.gitlab-ci.d/base.yml)
- [.gitlab-ci.d/buildtest-template.yml](.gitlab-ci.d/buildtest-template.yml)
- [.gitlab-ci.d/buildtest.yml](.gitlab-ci.d/buildtest.yml)
- [.gitlab-ci.d/container-core.yml](.gitlab-ci.d/container-core.yml)
- [.gitlab-ci.d/container-cross.yml](.gitlab-ci.d/container-cross.yml)
- [.gitlab-ci.d/container-template.yml](.gitlab-ci.d/container-template.yml)
- [.gitlab-ci.d/containers.yml](.gitlab-ci.d/containers.yml)
- [.gitlab-ci.d/crossbuild-template.yml](.gitlab-ci.d/crossbuild-template.yml)
- [.gitlab-ci.d/crossbuilds.yml](.gitlab-ci.d/crossbuilds.yml)
- [.gitlab-ci.d/custom-runners.yml](.gitlab-ci.d/custom-runners.yml)
- [.gitlab-ci.d/custom-runners/debian-13-ppc64le.yml](.gitlab-ci.d/custom-runners/debian-13-ppc64le.yml)
- [.gitlab-ci.d/custom-runners/ubuntu-24.04-aarch64.yml](.gitlab-ci.d/custom-runners/ubuntu-24.04-aarch64.yml)
- [.gitlab-ci.d/custom-runners/ubuntu-24.04-s390x.yml](.gitlab-ci.d/custom-runners/ubuntu-24.04-s390x.yml)
- [.gitlab-ci.d/macos-14.vars](.gitlab-ci.d/macos-14.vars)
- [.gitlab-ci.d/macos.yml](.gitlab-ci.d/macos.yml)
- [.gitlab-ci.d/qemu-project.yml](.gitlab-ci.d/qemu-project.yml)
- [.gitlab-ci.d/windows.yml](.gitlab-ci.d/windows.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [.travis.yml](.travis.yml)
- [configs/devices/aarch64-softmmu/minimal.mak](configs/devices/aarch64-softmmu/minimal.mak)
- [docs/devel/testing/ci-jobs.rst.inc](docs/devel/testing/ci-jobs.rst.inc)
- [scripts/ci/gitlab-ci-section](scripts/ci/gitlab-ci-section)
- [scripts/coverity-scan/coverity-scan.docker](scripts/coverity-scan/coverity-scan.docker)
- [scripts/coverity-scan/run-coverity-scan](scripts/coverity-scan/run-coverity-scan)
- [tests/docker/Makefile.include](tests/docker/Makefile.include)
- [tests/docker/docker.py](tests/docker/docker.py)
- [tests/docker/dockerfiles/debian-all-test-cross.docker](tests/docker/dockerfiles/debian-all-test-cross.docker)
- [tests/docker/dockerfiles/emsdk-wasm64-cross.docker](tests/docker/dockerfiles/emsdk-wasm64-cross.docker)
- [tests/lcitool/refresh](tests/lcitool/refresh)

</details>



## Purpose and Scope
This page details QEMU's Continuous Integration (CI) and container infrastructure. It covers the organization of CI pipelines in `[.gitlab-ci.d/]` [/.gitlab-ci.yml](), container image generation using `libvirt-ci` (`lcitool`) under `[tests/lcitool/refresh]()`, local container orchestration via `[tests/docker/Makefile.include]()` and `[tests/docker/docker.py]()`, cross-compilation execution structures, and static code analysis through Coverity scanning scripts.

---

## 1. GitLab CI Pipelines Structure (`.gitlab-ci.d/`)

QEMU utilizes GitLab CI as its primary integration and testing platform. The pipeline configuration is modularized into dedicated YAML files within the `[.gitlab-ci.d/]` directory. 

* `[/.gitlab-ci.d/containers.yml]()`: Defines container build jobs (`amd64-alpine-container`, `amd64-debian-container`, etc.) that populate the GitLab container registry [/.gitlab-ci.d/containers.yml:5-36]().
* `[/.gitlab-ci.d/buildtest.yml]()`: Implements native build and test jobs (`build-system-alpine`, `build-system-ubuntu`, `build-system-debian`, `build-system-fedora`, `build-system-centos`) which depend on pre-built container registry images [/.gitlab-ci.d/buildtest.yml:4-186]().
* `[/.gitlab-ci.d/crossbuilds.yml]()`: Contains cross-compilation pipelines (`cross-arm64-system`, `cross-riscv64-system`, `cross-win64-system`) leveraging cross-toolchain containers [/.gitlab-ci.d/crossbuilds.yml:4-116]().
* `[/.gitlab-ci.d/windows.yml]()`: Handles native Windows builds on MSYS2 runners (`msys2-64bit`) [/.gitlab-ci.d/windows.yml:1-12]().

Title: GitLab CI Pipeline Topology and Code Entities
```mermaid
graph TD
    Root["[.gitlab-ci.yml]"] --> Containers["[.gitlab-ci.d/containers.yml]"]
    Root --> BuildTest["[.gitlab-ci.d/buildtest.yml]"]
    Root --> CrossBuilds["[.gitlab-ci.d/crossbuilds.yml]"]
    Root --> Windows["[.gitlab-ci.d/windows.yml]"]

    Containers -->|Images| Reg["CI Container Registry"]
    Reg --> BuildJobs["build-system-alpine / build-system-ubuntu"]
    Reg --> CrossJobs["cross-arm64-system / cross-win64-system"]
    
    BuildJobs --> TestJobs["check-system-alpine / block"]
    CrossJobs --> Artifacts["Build Artifacts / Executables"]
    Windows --> MsysJob["msys2-64bit"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[.gitlab-ci.yml]()`, `[/.gitlab-ci.d/containers.yml]()`, `[/.gitlab-ci.d/buildtest.yml]()`, `[/.gitlab-ci.d/crossbuilds.yml]()`, `[/.gitlab-ci.d/windows.yml]()`

---

## 2. Container Generation via `lcitool` (`tests/lcitool/`)

To maintain consistency across diverse Linux distributions, QEMU uses `lcitool` (from the `libvirt-ci` project) to automatically generate Dockerfiles and CI variables.

* `[tests/lcitool/refresh]()`: Python script orchestrating the generation of container recipes and gitlab variable files [tests/lcitool/refresh:1-102]().
* `generate_dockerfile()`: Invokes `lcitool` with target host architecture specifications, cross-compilers, and custom trailers (e.g., for Rust toolchains or `netmap`) [tests/lcitool/refresh:66-83]().
* `generate_vars()`: Outputs shell-compatible variable files under `[.gitlab-ci.d/]` [tests/lcitool/refresh:85-89]().

Special environment additions such as `fedora_rustup_nightly_extras` and `ubuntu2404_rust_extras` inject custom Rust toolchains and `bindgen-cli` packages into container builds [tests/lcitool/refresh:130-165]().

Sources: `[tests/lcitool/refresh]()`

---

## 3. Local Container Testing and Management (`tests/docker/`)

Developers can build container images and run tests locally using the Makefile interface and Python wrapper.

* `[tests/docker/Makefile.include]()`: Defines make targets such as `docker-image-%`, `docker-qemu-src`, and test orchestrations (`docker-all-tests`, `docker-TEST@IMAGE`) [tests/docker/Makefile.include:38-166]().
* `[tests/docker/docker.py]()`: Controls container execution engines. It implements `_guess_engine_command()` to automatically probe for `podman`, `podman-remote`, or `docker` with appropriate privilege handling [tests/docker/docker.py:53-73](). It also manages source tarball archiving and library dependency resolution via `_get_so_libs()` [tests/docker/docker.py:94-114]().

Title: Local Container Execution and Engine Probing
```mermaid
graph TD
    MakeTarget["tests/docker/Makefile.include"] -->|invokes| DockerPy["tests/docker/docker.py"]
    DockerPy -->|probes engine via _guess_engine_command| Engine["podman / docker / sudo-docker"]
    MakeTarget -->|generates src copy| Tar["docker-src.<CUR_TIME>/qemu.tar"]
    Tar --> Container["Container Runtime"]
    DockerPy -->|binds/copies libs via _get_so_libs| Container

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[tests/docker/Makefile.include]()`, `[tests/docker/docker.py]()`

---

## 4. Cross-Build Jobs and Templates

Cross-compilation pipelines inherit behaviors from shared template files.

* `[/.gitlab-ci.d/crossbuild-template.yml]()`: Defines base variables and scripts for cross-compiling system emulation targets.
* `[/.gitlab-ci.d/buildtest-template.yml]()`: Implements `.native_build_job_template`, `.native_build_artifact_template`, and `.common_test_job_template` [/.gitlab-ci.d/buildtest-template.yml:2-111]().
* Build jobs pass specific configuration arguments via `CONFIGURE_ARGS` and `EXTRA_CONFIGURE_OPTS`, allowing optimizations such as disabling TCG (`--disable-tcg`) for KVM-only or accelerator-specific validation [/.gitlab-ci.d/crossbuilds.yml:18-24]().

Sources: `[/.gitlab-ci.d/crossbuild-template.yml]()`, `[/.gitlab-ci.d/buildtest-template.yml]()`, `[/.gitlab-ci.d/crossbuilds.yml]()`

---

## 5. Coverity Scanning and Static Analysis

QEMU integrates static analysis pipelines, notably Coverity Scan, for identifying potential bugs and security vulnerabilities.

* `[scripts/coverity-scan/run-coverity-scan]()`: Script that downloads the Coverity analysis tool, configures the QEMU build with targeted options, runs the capture build (`cov-build`), compresses the results, and submits them to the Coverity server.
* `[scripts/coverity-scan/coverity-scan.docker]()`: Specialized container definition providing the dependencies required to execute static analysis sweeps.

Sources: `[scripts/coverity-scan/run-coverity-scan]()`, `[scripts/coverity-scan/coverity-scan.docker]()`

---

# Page: Core Execution Engine

# Core Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/system-page-protection.h](accel/tcg/system-page-protection.h)
- [accel/tcg/tb-internal.h](accel/tcg/tb-internal.h)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-runtime-gvec.c](accel/tcg/tcg-runtime-gvec.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/tcg-runtime.h](accel/tcg/tcg-runtime.h)
- [accel/tcg/tlb-bounds.h](accel/tcg/tlb-bounds.h)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec-stub.c](accel/tcg/user-exec-stub.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [accel/tcg/watchpoint.c](accel/tcg/watchpoint.c)
- [cpu-common.c](cpu-common.c)
- [cpu-target.c](cpu-target.c)
- [dump/dump.c](dump/dump.c)
- [hw/core/cpu-common.c](hw/core/cpu-common.c)
- [hw/core/cpu-internal.h](hw/core/cpu-internal.h)
- [hw/core/cpu-system.c](hw/core/cpu-system.c)
- [hw/core/cpu-user.c](hw/core/cpu-user.c)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/plugin-gen.h](include/exec/plugin-gen.h)
- [include/exec/tb-flush.h](include/exec/tb-flush.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/exec/tswap.h](include/exec/tswap.h)
- [include/exec/watchpoint.h](include/exec/watchpoint.h)
- [include/hw/core/cpu.h](include/hw/core/cpu.h)
- [include/hw/core/sysemu-cpu-ops.h](include/hw/core/sysemu-cpu-ops.h)
- [include/system/dump-arch.h](include/system/dump-arch.h)
- [include/tcg/tcg-op-gvec-common.h](include/tcg/tcg-op-gvec-common.h)
- [include/tcg/tcg-op-gvec.h](include/tcg/tcg-op-gvec.h)
- [include/user/page-protection.h](include/user/page-protection.h)
- [system/watchpoint.c](system/watchpoint.c)
- [target/arm/arch_dump.c](target/arm/arch_dump.c)
- [target/i386/arch_dump.c](target/i386/arch_dump.c)
- [target/loongarch/arch_dump.c](target/loongarch/arch_dump.c)
- [target/ppc/arch_dump.c](target/ppc/arch_dump.c)
- [target/riscv/arch_dump.c](target/riscv/arch_dump.c)
- [target/s390x/arch_dump.c](target/s390x/arch_dump.c)
- [tcg/tcg-op-gvec.c](tcg/tcg-op-gvec.c)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op-vec.c](tcg/tcg-op-vec.c)

</details>



The purpose of this page is to provide a high-level overview of QEMU's core execution engine, the subsystem responsible for executing guest CPU instructions [accel/tcg/cpu-exec.c:1-18](). This involves managing CPU state `CPUState` [include/hw/core/cpu.h:56-56](), dynamically translating guest instructions into host-native code via the Tiny Code Generator (TCG) [accel/tcg/translate-all.c:2-2](), executing memory translations via software TLBs (`CPUTLBEntry` in `accel/tcg/cputlb.c:137-141]()), and orchestrating hardware acceleration backends.

For architecture-specific CPU emulation details, see [CPU Architecture Emulation](4). The core execution mechanisms are detailed across several child pages covering translation blocks, code generation, hardware accelerators, dynamic plugins, and debugging/semihosting.

---

## Architecture Overview

The core execution engine comprises tightly coupled components that handle CPU execution loops, translation block lookups, and memory address translation. The main execution routine `cpu_exec()` invokes `cpu_tb_exec()` to run cached translation blocks `TranslationBlock`, interacting with `translator_loop()` in `accel/tcg/translator.c:155-205()` and TLB lookup functions in `accel/tcg/cputlb.c:128-141()`.

Title: Core Execution Engine Architecture and Code Entities
```mermaid
graph TB
    subgraph "Execution Control"
        cpu_exec["cpu_exec() (accel/tcg/cpu-exec.c)"]
        cpu_tb_exec["cpu_tb_exec() (accel/tcg/cpu-exec.c)"]
    end
    
    subgraph "Translation & Caching"
        translator_loop["translator_loop() (accel/tcg/translator.c)"]
        tb_lookup["tb_lookup() (accel/tcg/cpu-exec.c)"]
        tb_gen_code["tb_gen_code() (accel/tcg/translate-all.c)"]
    end
    
    subgraph "Memory & TLB"
        cputlb["cputlb.c (accel/tcg/cputlb.c)"]
        tlb_index["tlb_index() (accel/tcg/cputlb.c)"]
    end
    
    cpu_exec --> cpu_tb_exec
    cpu_tb_exec --> tb_lookup
    tb_lookup --> tb_gen_code
    tb_gen_code --> translator_loop
    cpu_tb_exec --> tlb_index
    tlb_index --> cputlb
```
Sources: [accel/tcg/cpu-exec.c:198-214](), [accel/tcg/translator.c:155-205](), [accel/tcg/cputlb.c:128-141]()

---

## CPU Execution and Translation Blocks

The core CPU execution loop managed by `cpu_exec()` drives the fetch-decode-execute cycle by locating or generating cached Translation Blocks (`TranslationBlock`) and executing them on the host CPU [accel/tcg/cpu-exec.c:198-212](). TBs cache translated sequences of guest instructions, utilizing a jump cache (`CPUJumpCache`) and hash tables (`tb_ctx`) to accelerate lookups [accel/tcg/translate-all.c:41-41]().

For detailed coverage of translation block caching, execution flow, page invalidation, and chaining, see [CPU Execution and Translation Blocks](#3.1).

Sources: [accel/tcg/cpu-exec.c:198-262](), [accel/tcg/translate-all.c:41-41]()

---

## TCG Code Generation

When guest code is not found in translation caches, the Tiny Code Generator (TCG) pipeline translates guest instructions into an intermediate representation (IR), performs optimizations such as constant folding and copy propagation, and emits host-native machine code via backend implementations located in `tcg/` [accel/tcg/translator.c:155-205]().

For a comprehensive explanation of TCG's intermediate representation, optimization passes, and host backends, see [TCG Code Generation](#3.2).

Sources: [accel/tcg/translator.c:155-205]()

---

## Accelerator Backends

To achieve near-native performance, QEMU can bypass software translation by offloading guest execution to host kernel virtualization technologies or hypervisors [hw/core/cpu-common.c:234-236](). Acceleration backends such as KVM (`accel/kvm/`), HVF (`accel/hvf/`), WHPX, and MSHV manage vCPU creation, run loops, and VM exits.

Title: Accelerator Thread and Execution Flow
```mermaid
graph TD
    thread_fn["hvf_cpu_thread_fn() (accel/hvf/hvf-accel-ops.c)"] --> process_events["qemu_process_cpu_events() (accel/tcg/user-exec.c)"]
    process_events --> can_run{{"cpu_can_run() (hw/core/cpu.h)"}}
    can_run -->|"Yes"| vcpu_exec["hvf_arch_vcpu_exec() (accel/hvf/)"]
    vcpu_exec --> handle_debug["cpu_handle_guest_debug() (accel/tcg/cpu-exec.c)"]
```
Sources: [accel/tcg/user-exec.c:56-60](), [include/hw/core/cpu.h:1-170]()

For details on how these backends interface with host kernels and manage vCPUs, see [Accelerator Backends](#3.3).

---

## Plugin System and Instrumentation

QEMU provides a dynamic instrumentation framework via its plugin API, allowing developers to load external plugins that hook into the translation process, track instruction execution, and inspect memory accesses at runtime without modifying guest binaries [accel/tcg/translator.c:191-193]().

For information on plugin loading, TCG instrumentation hooks, and memory callbacks, see [Plugin System and Instrumentation](#3.4).

Sources: [accel/tcg/translator.c:191-193]()

---

## Debugging with GDB and Semihosting

The execution engine integrates closely with remote debugging and guest assistance features. The `gdbstub` module provides a remote debugging server with per-target register access and XML target descriptions, while semihosting and disassembler integration (`disas/`) support guest OS interaction and code analysis [hw/core/cpu-common.c:238-238]().

For details on remote debugging and semihosting, see [Debugging with GDB and Semihosting](#3.5).

Sources: [hw/core/cpu-common.c:238-238]()

---

# Page: CPU Execution and Translation Blocks

# CPU Execution and Translation Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/system-page-protection.h](accel/tcg/system-page-protection.h)
- [accel/tcg/tb-internal.h](accel/tcg/tb-internal.h)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-runtime-gvec.c](accel/tcg/tcg-runtime-gvec.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/tcg-runtime.h](accel/tcg/tcg-runtime.h)
- [accel/tcg/tlb-bounds.h](accel/tcg/tlb-bounds.h)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec-stub.c](accel/tcg/user-exec-stub.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [accel/tcg/watchpoint.c](accel/tcg/watchpoint.c)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/plugin-gen.h](include/exec/plugin-gen.h)
- [include/exec/tb-flush.h](include/exec/tb-flush.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/exec/watchpoint.h](include/exec/watchpoint.h)
- [include/tcg/tcg-op-gvec-common.h](include/tcg/tcg-op-gvec-common.h)
- [include/tcg/tcg-op-gvec.h](include/tcg/tcg-op-gvec.h)
- [include/user/page-protection.h](include/user/page-protection.h)
- [system/watchpoint.c](system/watchpoint.c)
- [tcg/tcg-op-gvec.c](tcg/tcg-op-gvec.c)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op-vec.c](tcg/tcg-op-vec.c)

</details>



This document describes QEMU's CPU execution model centered on **Translation Blocks (TBs)**, which form the unit of dynamic binary translation and caching. It details how QEMU translates guest code into host code, caches and manages these translations, executes them efficiently, maintains CPU state consistency, and handles memory translation via the Translation Lookaside Buffer (TLB).

---

## Overview

QEMU runs guest code by dynamically translating guest instructions into host machine code blocks known as **Translation Blocks** (`TranslationBlock`). These TBs are cached and linked for performance, enabling rapid code execution and efficient VM exit handling.

The core components involved in this process include:
- **`TranslationBlock`**: Represents contiguous sequences of translated guest instructions.
- **`CPUState`**: Generic CPU state holding the jump cache and execution control flags [include/hw/core/cpu.h:23]().
- **Translation Cache**: A two-level cache structure consisting of a per-CPU jump cache (`CPUJumpCache`) and a global hash table (`tb_ctx.htable`) for TB lookup [accel/tcg/translate-all.c:41]().
- **Translation Lookaside Buffer (`CPUTLB`)**: Caches guest virtual to physical memory translations [accel/tcg/cputlb.c:128]().
- **Execution Loop (`cpu_exec`)**: The main fetch-decode-execute loop that looks up and runs TBs [accel/tcg/cpu-exec.c:1]().

Title: Execution Flow in Code Entity Space
```mermaid
graph TB
    subgraph "Execution Flow in Code Entity Space"
        A["CPUState *cpu"] --> B["tb_lookup(cpu, pc, cs_base, flags)"]
        B --> C{"Jump Cache Hit?"}
        C -- Yes --> D["cpu_tb_exec(cpu, TranslationBlock*)"]
        C -- No --> E["tb_htable_lookup(cpu, s)"]
        E --> F{"TB Found?"}
        F -- Yes --> G["Update tb_jmp_cache"]
        F -- No --> H["tb_gen_code(cpu, pc, ...)"]
        G --> D
        H --> D
        D --> I["tb->tc.ptr (host code pointer)"]
        I --> J["Execute host binary translation"]
        K["TB exit / sync state"] -.-> D
    end
```
Sources: [accel/tcg/cpu-exec.c:1](), [accel/tcg/cpu-exec.c:198](), [accel/tcg/translate-all.c:41](), [include/hw/core/cpu.h:23]()

---

## CPU State and Context

The CPU state in QEMU consists of a generic `CPUState` structure and architecture-specific state fields. The `CPUState` structure contains the `neg` (negative) offset members used by TCG for fast access to the TLB and instruction counters [include/hw/core/cpu.h:50]().

### Generic CPU State (`CPUState`)
The `CPUState` manages the lifecycle and execution context:
- **`tb_jmp_cache`**: A per-vCPU cache of the most recently executed TBs [accel/tcg/cpu-exec.c:198]().
- **`exit_request`**: A flag used to kick the CPU out of the execution loop [accel/tcg/user-exec.c:56]().
- **`neg.icount_decr`**: Used for deterministic execution and instruction counting checks [accel/tcg/translate-all.c:184]().

Sources: [include/hw/core/cpu.h:50](), [accel/tcg/cpu-exec.c:198](), [accel/tcg/translate-all.c:184](), [accel/tcg/user-exec.c:56]()

---

## Translation Block Lookup and Execution

### TB Lookup Caches

QEMU uses a **two-level caching** strategy to quickly locate Translation Blocks (TBs). The first level is the `tb_jmp_cache` inside `CPUState`, and the second level is a global hash table `tb_ctx.htable` managed via QHT [accel/tcg/tb-maint.c:68]().

Title: Natural Language Space to Code Entity Space: TB Lookup
```mermaid
graph TB
    subgraph "Natural Language Space to Code Entity Space: TB Lookup"
        NL1["Guest PC and Execution Flags"] --> Code1["tb_hash_func(phys_pc, pc, flags, cs_base, cflags)"]
        Code1 --> Code2["tb_htable_lookup(cpu, s)"]
        Code2 --> Code3["tb_ctx.htable (QHT)"]
        Code3 --> Code4["TranslationBlock *tb"]
    end
```
Sources: [accel/tcg/cpu-exec.c:198](), [accel/tcg/tb-maint.c:68]()

### TB Generation and Search
When a TB is not found in the cache or hash table, `tb_gen_code` is invoked. During translation, QEMU records search data via `encode_search` [accel/tcg/translate-all.c:100](). This allows QEMU to reconstruct the guest CPU state (like the PC) from a host PC if an exception occurs during execution.

- **`encode_search`**: Encodes the mapping between guest instructions and host code offsets using signed LEB128 (`sleb128`) encoding [accel/tcg/translate-all.c:100]().
- **`cpu_restore_state_from_tb`**: Uses the encoded data to unwind the guest state [accel/tcg/translate-all.c:174]().

Sources: [accel/tcg/translate-all.c:100](), [accel/tcg/translate-all.c:174]()

---

## The Translation Lookaside Buffer (TLB)

In system emulation, QEMU uses a software TLB (`CPUTLB`) to map guest virtual addresses to host physical/virtual memory pointers. The TLB is partitioned by MMU index (`mmu_idx`), representing different privilege levels or address translation regimes [accel/tcg/cputlb.c:128]().

### TLB Structure and Lookup
- **`CPUTLBEntry`**: Stores the guest address tags (`addr_read`, `addr_write`, `addr_code`) and the host backing pointer [accel/tcg/cputlb.c:106]().
- **`CPUTLBDescFast`**: Contains the fast-path table and mask for quick indexing [accel/tcg/cputlb.c:96]().

### TLB Operations
| Function / Structure | Purpose |
| :--- | :--- |
| `tlb_index` | Computes the index into the TLB table for a given virtual address (`vaddr`) [accel/tcg/cputlb.c:128](). |
| `tlb_entry` | Returns the specific `CPUTLBEntry` pointer for an mmu index and address pair [accel/tcg/cputlb.c:137](). |
| `tlb_mmu_resize_locked` | Dynamically resizes the TLB based on historical hit/miss rates [accel/tcg/cputlb.c:166](). |
| `tb_jmp_cache_clear_page` | Clears the per-CPU jump cache entries mapping a specific guest page when flushed [accel/tcg/cputlb.c:150](). |

Sources: [accel/tcg/cputlb.c:96](), [accel/tcg/cputlb.c:128](), [accel/tcg/cputlb.c:150](), [accel/tcg/cputlb.c:166]()

---

## Execution Flow and Direct Chaining

Once a TB is located or compiled, `cpu_tb_exec` runs the host instruction sequence. QEMU supports **Direct Chaining**, where execution flows directly from one generated TB to another without returning to the main `cpu_exec` loop [accel/tcg/cpu-exec.c:1]().

Title: Direct Chaining Entity Space
```mermaid
graph LR
    subgraph "Direct Chaining Entity Space"
        TB1["TranslationBlock 1 (tc.ptr)"] -->|"Direct Jump Patch"| TB2["TranslationBlock 2 (tc.ptr)"]
        TB2 -->|"Exit / Interrupt Request"| MainLoop["cpu_exec() Main Loop"]
    end
```
Sources: [accel/tcg/cpu-exec.c:1](), [accel/tcg/translator.c:111]()

### Signal Handling and PC Adjustment
In user-mode emulation, if a memory access faults, `adjust_signal_pc` determines whether the fault originated inside a helper or directly within generated host code [accel/tcg/user-exec.c:65]().
- If `helper_retaddr` is non-zero, the fault occurred within a TCG helper function [accel/tcg/user-exec.c:67]().
- If `helper_retaddr` is zero, the fault occurred directly in the generated host instruction stream [accel/tcg/user-exec.c:78]().

Sources: [accel/tcg/user-exec.c:65]()

---

## Translation Block Maintenance

Translation Blocks must be invalidated whenever the underlying guest memory region is modified (e.g., self-modifying code, JIT compilers, or page permission changes).

- **`page_unprotect`**: Intercepts write faults on protected code pages, invalidates the associated TBs, and restores write permissions [accel/tcg/user-exec.c:137]().
- **`tb_record` / `tb_remove`**: Manages TB insertion and removal within interval trees and hash tables [accel/tcg/tb-maint.c:103]().

Sources: [accel/tcg/tb-maint.c:103](), [accel/tcg/user-exec.c:137]()

---

# Page: TCG Code Generation

# TCG Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/devel/tcg-ops.rst](docs/devel/tcg-ops.rst)
- [fpu/softfloat-parts-addsub.c.inc](fpu/softfloat-parts-addsub.c.inc)
- [fpu/softfloat-parts.c.inc](fpu/softfloat-parts.c.inc)
- [fpu/softfloat-specialize.c.inc](fpu/softfloat-specialize.c.inc)
- [fpu/softfloat.c](fpu/softfloat.c)
- [include/fpu/softfloat-helpers.h](include/fpu/softfloat-helpers.h)
- [include/fpu/softfloat-parts.h](include/fpu/softfloat-parts.h)
- [include/fpu/softfloat-types.h](include/fpu/softfloat-types.h)
- [include/fpu/softfloat.h](include/fpu/softfloat.h)
- [include/tcg/helper-info.h](include/tcg/helper-info.h)
- [include/tcg/target-reg-bits.h](include/tcg/target-reg-bits.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [target/arm/tcg/vfp_helper.c](target/arm/tcg/vfp_helper.c)
- [target/hppa/fpu_helper.c](target/hppa/fpu_helper.c)
- [target/mips/fpu_helper.h](target/mips/fpu_helper.h)
- [target/mips/msa.c](target/mips/msa.c)
- [tcg/aarch64/tcg-target.c.inc](tcg/aarch64/tcg-target.c.inc)
- [tcg/aarch64/tcg-target.h](tcg/aarch64/tcg-target.h)
- [tcg/loongarch64/tcg-target.c.inc](tcg/loongarch64/tcg-target.c.inc)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/s390x/tcg-target.c.inc](tcg/s390x/tcg-target.c.inc)
- [tcg/sparc64/tcg-target.c.inc](tcg/sparc64/tcg-target.c.inc)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tcg/tci.c](tcg/tci.c)
- [tcg/tci/tcg-target.c.inc](tcg/tci/tcg-target.c.inc)
- [tcg/tci/tcg-target.h](tcg/tci/tcg-target.h)
- [tests/fp/fp-bench.c](tests/fp/fp-bench.c)
- [tests/fp/fp-test-log2.c](tests/fp/fp-test-log2.c)
- [tests/fp/fp-test.c](tests/fp/fp-test.c)
- [tests/fp/wrap.c.inc](tests/fp/wrap.c.inc)

</details>



## Purpose and Scope

This page describes QEMU's Tiny Code Generator (TCG), detailing its architecture, intermediate representation (IR), the translation process from guest instructions to host machine code, host backends present in `tcg/`, and overall code generation principles. It serves as a comprehensive technical reference for developers modifying or maintaining QEMU's dynamic binary translation core.

For runtime translation block execution and caching, see **3.1 CPU Execution and Translation Blocks**. For target-specific TCG frontends, consult relevant architecture pages (e.g., **4.1 ARM CPU Emulation**).

Sources: `[tcg/tcg.c:1-168]()`, `[include/tcg/tcg.h:1-216]()`

---

## Role of TCG

TCG provides a target-agnostic dynamic binary translation engine. It translates guest CPU instructions into an intermediate representation and subsequently into native host code. This translation is essential for system emulation when hardware acceleration (like KVM) is unavailable or unsupported. TCG supports both system-level and user-mode emulation.

Sources: `[tcg/tcg.c:1-42]()`, `[include/tcg/tcg.h:180-216]()`

---

## Translation Pipeline

### Overview

The translation from guest instructions to native host code happens in two major phases:

1. **Frontend (Target-specific)**  
   Decodes guest instructions to produce a linear list of TCG IR instructions representing abstract operations.

2. **Backend (Host-specific)**  
   Optimizes the TCG IR, performs register allocation, and emits native host machine code.

The entire translation is orchestrated primarily through `tb_gen_code()` in `accel/tcg/translate-all.c`, which sets up a `TCGContext` to hold IR and coordinates frontend and backend processing.

### Code Entity Pipeline Diagram

Title: "TCG Translation and Code Generation Pipeline"
```mermaid
flowchart TD
    GuestPC["GuestPC"] --> tb_gen_code["tb_gen_code"]
    tb_gen_code --> translator_loop["translator_loop"]

    subgraph Frontend["Frontend"]
        translator_loop --> init_disas_ctx["init_disas_context"]
        init_disas_ctx --> translate_insn["translate_insn"]
        translate_insn --> emit_ir["tcg_gen_*"]
        emit_ir --> ir_buffer["TCGContext"]
    end

    subgraph Backend["Backend"]
        ir_buffer --> optimize["tcg_optimize"]
        optimize --> liveness_analysis["tcg_liveness_analysis"]
        liveness_analysis --> reg_alloc["tcg_reg_alloc"]
        reg_alloc --> host_codegen["tcg_out_op"]
        host_codegen --> native_code["TranslationBlock"]
    end
```
Sources: `[tcg/tcg.c:1-120](), [tcg/tcg-op.c:40-105]()`

---

## TCG Intermediate Representation (IR)

TCG uses a strongly typed RISC-like intermediate representation. This IR is used as a universal language representing guest instructions and semantics, independent of guest or host architecture.

### TCG Temporaries (`TCGTemp`)

The fundamental operands in TCG IR are **temporaries**, representing abstract virtual registers or immediate constants.

They are classified as:

| Kind            | Description                         | Creation APIs                  | Usage Example                  |
|-----------------|-----------------------------------|-------------------------------|-------------------------------|
| `TEMP_GLOBAL`   | Persistent for the whole TB       | `tcg_global_mem_new_*()`       | CPU state fields (e.g., `CPUArchState`) |
| `TEMP_TB`       | Scratch temps alive across branches | `tcg_temp_new_*()`             | Intermediate computations     |
| `TEMP_EBB`      | Scratch temps alive within EBB    | `tcg_temp_new_*()`             | Local temps across IR blocks  |
| `TEMP_CONST`    | Constants                        | `tcg_constant_i32()`, `tcg_constant_i64()` | Folded immediate values       |

### TCGTemp Classification Diagram

Title: "TCGTemp Structure and Classifications"
```mermaid
flowchart TD
    TCGTemp["TCGTemp"] --> TEMP_GLOBAL["TEMP_GLOBAL"]
    TCGTemp --> TEMP_TB["TEMP_TB"]
    TCGTemp --> TEMP_EBB["TEMP_EBB"]
    TCGTemp --> TEMP_CONST["TEMP_CONST"]
```
Sources: `[include/tcg/tcg.h:120-216]()`, `[tcg/tcg.c:50-111]()`

### TCG Operations (`TCGOp`)

The IR instructions (`TCGOp`) cover various operation categories. Instructions are typed (`TCGType`) and have opcodes (`TCGOpcode`).

| Category          | Representative Opcodes                        | Description                             |
|-------------------|----------------------------------------------|---------------------------------------|
| Arithmetic        | `add_i32`, `sub_i64`, `mul_i32`              | Integer arithmetic                    |
| Logical           | `and_i32`, `xor_i64`                          | Bitwise logical operations            |
| Memory Access     | `qemu_ld_i32`, `qemu_st_i64`                  | Guest memory access via SoftMMU       |
| Branch            | `brcond_i32`, `goto_tb`                       | Control flow operations                 |
| Floating Point    | `fadd_s`, `fmul_d` (mapped to softfloat)     | FP ops with fallback to softfloat      |
| Vector            | `gvec_add`, `gvec_sub`                        | Portable SIMD operations                |

IR instructions are represented compactly in memory as arrays of `TCGOp` in the `TCGContext`.

Sources: `[include/tcg/tcg.h:59-65](), [include/tcg/tcg-opc.h:1-50]()`

---

## Optimization Pass

Before register allocation and code emission, TCG applies optimizations over the IR buffer:

- **Constant Folding:** Expressions with constant operands are precomputed, replacing temporaries with constant temps (`TEMP_CONST`).  
- **Copy Propagation:** Tracks temporary aliases to remove redundant moves and simplify data flow.  
- **Bit Mask Tracking:** Tracks bits known zero/one in temporaries to optimize masking and logical operations.  

These optimizations are implemented primarily in `tcg_optimize()` in `tcg/optimize.c`.

Sources: `[tcg/optimize.c:1-154]()`

---

## Helper Functions

Some guest operations are complex and not efficiently translated inline—for example floating-point emulation or MMU access. These assist by calling helper C functions.

- **Declaration:** Helpers are defined by macros like `DEF_HELPER_FLAGS_*`.  
- **TCG Call Emission:** Calls to helpers are generated by `tcg_gen_call*()` APIs, which emit `TCG_CALL` ops into the IR stream.  
- **Calling Convention:** The backend ensures helper calls pass the `CPUArchState *` (as `TCGv_env`) in the first argument and perform proper platform-specific calling conventions.  

Host helpers implement emulated complex instructions like floating-point in software (`fpu/softfloat.c`). TCG has optimizations to use host FP units when safe.

Sources: `[include/tcg/helper-info.h:1-50](), [fpu/softfloat.c:98-145]()`

---

## Backend Host Code Generation

For each supported host architecture, QEMU provides a backend in `tcg/ARCH/` implementing:

- **Instruction Emission (`tcg_out_op`)**: Translates IR ops to native machine code instructions with appropriate encoding and relocations.

- **Register Allocation:** Defines register allocation and constraints via `tcg_target_op_def()` and register allocation order arrays.

- **Relocation Handling:** Backend-specific functions patch relative branches and calls when label addresses are known.

For instance:
- `tcg/aarch64/tcg-target.c.inc` implements ARM64 host backend.
- `tcg/s390x/tcg-target.c.inc` implements s390x backend.
- `tcg/loongarch64/tcg-target.c.inc` implements LoongArch64 backend.

### Backend Pipeline Diagram: Host Code Generation Entities

Title: "Backend Host Code Generation Flow"
```mermaid
flowchart TD
    TCGContext["TCGContext"] --> tcg_optimize["tcg_optimize"]
    tcg_optimize --> tcg_liveness["tcg_liveness_analysis"]
    tcg_liveness --> tcg_reg_alloc["tcg_reg_alloc"]
    tcg_reg_alloc --> host_codegen["tcg_out_op"]
    host_codegen --> native_code["TranslationBlock"]
```
Sources: `[tcg/tcg.c:1-168](), [tcg/aarch64/tcg-target.c.inc:1-105]()`

---

## TCI: Tiny Code Interpreter

Not all platforms provide a native backend. For those, QEMU offers the Tiny Code Interpreter (TCI), which interprets TCG IR bytecode.

- **Bytecode Generation:** IR is "compiled" into TCI bytecode.
- **Interpreter Loop:** Executes TCG instructions dynamically.
- **Implementation:** Found in `tcg/tci.c` and `tcg/tci/tcg-target.c.inc`.

Sources: `[tcg/tci.c:1-61](), [tcg/tci/tcg-target.c.inc:1-50]()`

---

## Floating-Point Emulation

Floating-point guest instructions are implemented through a mix of:

- **Host FP Unit Usage (Hardfloat):** TCG leverages the host’s FPU to accelerate FP operations when semantics and exceptions match sufficiently.
- **Softfloat Library:** When host FP cannot exactly emulate semantics (notably NaN handling, denormals), TCG calls into the softfloat library (`fpu/softfloat.c`, `fpu/softfloat-parts.c.inc`) to ensure IEEE-754 compliance.

This hybrid approach balances performance and correctness efficiently.

Sources: `[fpu/softfloat.c:98-145](), [fpu/softfloat-parts.c.inc:18-115]()`

---

# Summary Diagram: From Guest Instruction to Host Code

Title: "End-to-End TCG Compilation and Execution Flow"
```mermaid
flowchart TD
    GuestInstr["GuestInstruction"] --> Frontend["Frontend"]
    Frontend --> TCGIR["TCGContext"]
    TCGIR --> Optimize["tcg_optimize"]
    Optimize --> Liveness["tcg_liveness_analysis"]
    Liveness --> RegAlloc["tcg_reg_alloc"]
    RegAlloc --> HostCodeGen["tcg_out_op"]
    HostCodeGen --> HostMachineCode["TranslationBlock"]
    HostMachineCode --> CPUExecution["CPUExecution"]
```
Sources: `[tcg/tcg.c:1-168](), [tcg/optimize.c:1-100]()`

---

# References

- [tcg/tcg.c:1-168]() — Core TCG context, IR buffer, label management  
- [tcg/optimize.c:1-233]() — IR optimization routines  
- [tcg/tcg-op.c:40-211]() — IR instruction emission APIs (`tcg_gen_op*`)  
- [include/tcg/tcg.h:20-213]() — TCG IR data structures and types  
- [tcg/aarch64/tcg-target.c.inc:80-146]() — Host backend of AArch64  
- [tcg/s390x/tcg-target.c.inc:120-170]() — Host backend sample for s390x  
- [tcg/loongarch64/tcg-target.c.inc:90-155]() — LoongArch64 backend info  
- [tcg/tci.c:1-200]() — Tiny Code Interpreter implementation  
- [fpu/softfloat.c:98-126]() — Floating point emulation (hardfloat optimization)  
- [fpu/softfloat-parts.c.inc:18-115]() — Software floating-point implementation

---

# Page: Accelerator Backends

# Accelerator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/accel-common.c](accel/accel-common.c)
- [accel/accel-system.c](accel/accel-system.c)
- [accel/dummy-cpus.c](accel/dummy-cpus.c)
- [accel/dummy-cpus.h](accel/dummy-cpus.h)
- [accel/hvf/hvf-accel-ops.c](accel/hvf/hvf-accel-ops.c)
- [accel/hvf/hvf-all.c](accel/hvf/hvf-all.c)
- [accel/kvm/kvm-accel-ops.c](accel/kvm/kvm-accel-ops.c)
- [accel/kvm/kvm-all.c](accel/kvm/kvm-all.c)
- [accel/kvm/kvm-cpus.h](accel/kvm/kvm-cpus.h)
- [accel/kvm/trace-events](accel/kvm/trace-events)
- [accel/meson.build](accel/meson.build)
- [accel/qtest/meson.build](accel/qtest/meson.build)
- [accel/qtest/qtest.c](accel/qtest/qtest.c)
- [accel/stubs/hvf-stub.c](accel/stubs/hvf-stub.c)
- [accel/stubs/kvm-stub.c](accel/stubs/kvm-stub.c)
- [accel/stubs/meson.build](accel/stubs/meson.build)
- [accel/stubs/nvmm-stub.c](accel/stubs/nvmm-stub.c)
- [accel/stubs/whpx-stub.c](accel/stubs/whpx-stub.c)
- [accel/tcg/tcg-accel-ops-icount.c](accel/tcg/tcg-accel-ops-icount.c)
- [accel/tcg/tcg-accel-ops-icount.h](accel/tcg/tcg-accel-ops-icount.h)
- [accel/tcg/tcg-accel-ops-mttcg.c](accel/tcg/tcg-accel-ops-mttcg.c)
- [accel/tcg/tcg-accel-ops-mttcg.h](accel/tcg/tcg-accel-ops-mttcg.h)
- [accel/tcg/tcg-accel-ops-rr.c](accel/tcg/tcg-accel-ops-rr.c)
- [accel/tcg/tcg-accel-ops-rr.h](accel/tcg/tcg-accel-ops-rr.h)
- [accel/tcg/tcg-accel-ops.c](accel/tcg/tcg-accel-ops.c)
- [accel/tcg/tcg-accel-ops.h](accel/tcg/tcg-accel-ops.h)
- [accel/tcg/tcg-all.c](accel/tcg/tcg-all.c)
- [accel/xen/xen-all.c](accel/xen/xen-all.c)
- [docs/devel/memory.rst](docs/devel/memory.rst)
- [docs/devel/tcg-icount.rst](docs/devel/tcg-icount.rst)
- [hw/virtio/virtio-mem.c](hw/virtio/virtio-mem.c)
- [include/accel/accel-cpu-ops.h](include/accel/accel-cpu-ops.h)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/hw/virtio/virtio-mem.h](include/hw/virtio/virtio-mem.h)
- [include/qemu/accel.h](include/qemu/accel.h)
- [include/system/cpus.h](include/system/cpus.h)
- [include/system/hvf.h](include/system/hvf.h)
- [include/system/hvf_int.h](include/system/hvf_int.h)
- [include/system/kvm.h](include/system/kvm.h)
- [include/system/memory.h](include/system/memory.h)
- [include/system/nvmm.h](include/system/nvmm.h)
- [include/system/ram-discard-manager.h](include/system/ram-discard-manager.h)
- [include/system/ram_addr.h](include/system/ram_addr.h)
- [include/system/ramblock.h](include/system/ramblock.h)
- [include/system/whpx.h](include/system/whpx.h)
- [scripts/coccinelle/memory-region-housekeeping.cocci](scripts/coccinelle/memory-region-housekeeping.cocci)
- [system/cpus.c](system/cpus.c)
- [system/memory-internal.h](system/memory-internal.h)
- [system/memory.c](system/memory.c)
- [system/physmem.c](system/physmem.c)
- [system/ram-block-attributes.c](system/ram-block-attributes.c)
- [system/ram-discard-manager.c](system/ram-discard-manager.c)
- [target/arm/hvf/hvf.c](target/arm/hvf/hvf.c)
- [target/arm/hvf/hvf_sme_stubs.h](target/arm/hvf/hvf_sme_stubs.h)
- [target/arm/hvf/sysreg.c.inc](target/arm/hvf/sysreg.c.inc)
- [target/arm/hvf/trace-events](target/arm/hvf/trace-events)
- [target/arm/hvf_arm.h](target/arm/hvf_arm.h)
- [target/i386/hvf/hvf.c](target/i386/hvf/hvf.c)
- [target/i386/hvf/vmx.h](target/i386/hvf/vmx.h)
- [target/i386/hvf/x86.c](target/i386/hvf/x86.c)
- [target/i386/hvf/x86_cpuid.c](target/i386/hvf/x86_cpuid.c)
- [target/i386/hvf/x86_descr.c](target/i386/hvf/x86_descr.c)
- [target/i386/hvf/x86_descr.h](target/i386/hvf/x86_descr.h)
- [target/i386/hvf/x86_task.c](target/i386/hvf/x86_task.c)
- [target/i386/hvf/x86hvf.c](target/i386/hvf/x86hvf.c)
- [target/i386/hvf/x86hvf.h](target/i386/hvf/x86hvf.h)
- [target/i386/nvmm/nvmm-accel-ops.c](target/i386/nvmm/nvmm-accel-ops.c)

</details>



QEMU supports multiple hardware acceleration backends that leverage host kernel capabilities to execute guest code at near-native speeds. These backends interface with various host hypervisors, including Linux KVM, macOS Hypervisor.framework (HVF), Microsoft Hyper-V (MSHV/WHPX), and others.

---

## Accelerator Architecture and Initialization

Accelerators in QEMU are modeled using the QEMU Object Model (QOM). Each backend implements the `AccelClass` interface, providing hooks for machine initialization and vCPU lifecycle management.

### Key Data Structures
- **`AccelState`**: The base structure for all accelerator instances [include/qemu/accel.h:29-45]().
- **`KVMState`**: Holds the global state for the KVM accelerator, including VM file descriptors, memory listener, slot management, IRQ chip state, and configuration flags [accel/kvm/kvm-all.c:92-110]().
- **`HVFState`**: Manages macOS Hypervisor.framework state including software breakpoints and kernel IRQ chip flags [accel/hvf/hvf-all.c:25-29](), [include/system/hvf_int.h:15-57]().
- **`MshvState`**: Encapsulates Microsoft Hyper-V Linux-port state, including VM file descriptors, memory listener, IRQ routing, and processor feature flags [include/system/mshv_int.h:59-73]().

### Initialization Flow

Initialization begins with QEMU invoking the backend-specific `init_machine` function during system setup.

| Accelerator | Host Interface               | Primary Initialization Function            |
|-------------|----------------------------|--------------------------------------------|
| **KVM**     | `/dev/kvm` ioctl            | `kvm_init()` [accel/kvm/kvm-all.c:2560]() |
| **HVF**     | Hypervisor.framework API    | `hvf_accel_init()` [accel/hvf/hvf-all.c:192]() |
| **MSHV**    | `/dev/mshv` ioctl           | `mshv_accel_init()` [accel/mshv/mshv-all.c:427]() |

Each backend registers its memory listeners, vCPU creation routines, execution loops, and interrupt handling helpers as part of the `AccelOpsClass`.

### Diagram: Accelerator Initialization & Code Mapping

```mermaid
graph TD
    subgraph "QOM Acceleration Framework"
        A["AccelClass"] --> B["AccelState"]
        B --> C["KVMState"]
        B --> D["HVFState"]
        B --> E["MshvState"]
    end

    subgraph "Initialization Functions"
        C --> F["kvm_init()"]
        D --> G["hvf_accel_init()"]
        E --> H["mshv_accel_init()"]
    end

    subgraph "Host Kernel / API"
        F --> I["/dev/kvm ioctl"]
        G --> J["Hypervisor.framework API"]
        H --> K["/dev/mshv ioctl"]
    end
```
*Sources: [include/qemu/accel.h:20-60](), [accel/kvm/kvm-all.c:92-110](), [accel/hvf/hvf-all.c:192-216]()*

---

## Kernel Interface and Memory Management

Accelerators manage guest memory through memory listeners registered with QEMU's memory subsystem. When guest address spaces change, accelerators update host kernel page tables or nested page tables (EPT/NPT) accordingly to reflect the guest RAM layout.

### KVM Memory Management

- KVM manages guest memory in discrete **memory slots**, each described by `KVMSlot` structures.
- The interface to KVM’s memory management involves passing `struct kvm_userspace_memory_region` via `KVM_SET_USER_MEMORY_REGION` ioctl calls.
- Function `kvm_set_phys_mem()` determines if a memory region maps to RAM and handles mapping/unmapping accordingly. The dirty-log bitmap is initialized/updated for write tracking [accel/kvm/kvm-all.c:1537-1580]().
- KVM supports memory slot resizing while enforcing maximum slot counts, managed with locks such as `kml_slots_lock` [accel/kvm/kvm-all.c:150-232]().

### HVF Memory Management

- HVF uses the Hypervisor.framework API to map guest physical addresses to host virtual memory via `hv_vm_map()`.
- Permissions for mapped regions are set using `hv_vm_protect()`, assigning read, write, and execute flags [accel/hvf/hvf-all.c:63-89]().
- Memory regions that are not RAM or are not marked as ROMD have their HVF mappings removed via `hv_vm_unmap()` to cause trapping for accesses [accel/hvf/hvf-all.c:91-136]().

### MSHV Memory Management

- MSHV maintains memory listeners (`MshvMemoryListener`) and manages address spaces with `MshvAddressSpace`.
- Memory regions are synchronized with the kernel via ioctl and hypercalls to `/dev/mshv` device interfaces.
- Partition processor features and extended MSRs are queried and configured during VM setup for memory management [include/system/mshv_int.h:49-73]().

*Sources: [accel/kvm/kvm-all.c:150-232](), [accel/hvf/hvf-all.c:63-136](), [system/memory.c:1-177]()*

---

## vCPU Management and Execution Loop

Each vCPU runs on a dedicated host thread. The core execution loop involves entering the guest via hypercalls or ioctls, handling VM exits, processing interrupts, and resuming execution.

### vCPU Execution Flow Diagram

```mermaid
graph TD
    subgraph "HostUserSpaceQEMU"
        A["hvf_cpu_thread_fn"] --> B["qemu_process_cpu_events"]
        B --> C["hvf_arch_vcpu_exec"]
    end

    subgraph "HostKernelHypervisor"
        C -- "hv_vcpu_run / KVM_RUN" --> D["GuestExecution"]
        D -- "Exception / IO / HLT" --> E["VMExit"]
    end

    subgraph "Exit Handling"
        E --> F{"HandleExitReason"}
        F -- "IO / MMIO" --> G["address_space_rw"]
        F -- "Debug" --> H["cpu_handle_guest_debug"]
        G --> C
        H --> C
    end
```
*Sources: [accel/hvf/hvf-accel-ops.c:153-190](), [target/i386/hvf/hvf.c:108-168](), [system/cpus.c:70-120]()*

### Backend-Specific vCPU Details

#### KVM (Kernel Virtual Machine)
- Uses ioctl interface with `KVM_RUN` command to enter guest mode.
- Maps shared `struct kvm_run` into QEMU user space for information about the exit reason, MMIO, and interrupts [accel/kvm/kvm-all.c:2960-3025]().
- Manages IRQ chip and MSI routing via additional ioctls and notifiers.
- Supports dirty page logging for live migration and VM snapshots.

#### HVF (Hypervisor.framework on macOS)
- Creates vCPUs with `hv_vcpu_create()`, returning a file descriptor and a pointer to a `hv_vcpu_exit` structure [accel/hvf/hvf-accel-ops.c:122-147]().
- Synchronizes CPU guest registers between QEMU and the kernel: `hvf_arch_get_registers()` and `hvf_arch_put_registers()` methods handle full register sync including debug registers [accel/hvf/hvf-accel-ops.c:65-75]().
- On VM exits, interprets exit reason codes, handling IO port accesses, EPT violations, and debug exceptions [target/i386/hvf/hvf.c:108-168]().
- Uses macOS-specific threading and signaling to manage vCPU thread lifecycle [accel/hvf/hvf-accel-ops.c:153-190]().

#### MSHV (Microsoft Hyper-V Linux-port)
- The vCPU is created and run using ioctls on `/dev/mshv` (e.g., `MSHV_CREATE_VCPU`, `MSHV_RUN_VCPU`).
- Handles exit reasons via a rich `hv_message` structure that encodes interrupts, exceptions, and IO events.
- Uses register groups for synchronization: Standard, Special, and FPU registers are managed explicitly with helper functions for getting/setting state [include/system/mshv_int.h:90-150]().

*Sources: [accel/kvm/kvm-all.c:2960-3025](), [accel/hvf/hvf-accel-ops.c:65-190](), [target/i386/hvf/hvf.c:108-168]()*

---

## Handling VM Exits

When hardware virtualization detects an event requiring host intervention (e.g., port IO, MMIO, or exceptions), execution returns to QEMU for handling.

### Common VM Exit Reasons

| Exit Reason       | KVM Exit Code      | HVF Handler Function              | MSHV Equivalent           |
|-------------------|--------------------|----------------------------------|--------------------------|
| I/O Port Access   | `KVM_EXIT_IO`       | `hvf_handle_io()` [target/i386/hvf/hvf.c:108-120]() | `MSHV_VP_EXIT_IO`         |
| MMIO Access       | `KVM_EXIT_MMIO`     | `ept_emulation_fault()` [target/i386/hvf/hvf.c:122-168]() | `MSHV_VP_EXIT_MEMORY`     |
| Debug Exception   | `KVM_EXIT_DEBUG`    | `EXCP_DEBUG` exit handled in `hvf_cpu_thread_fn` loop | `MSHV_VP_STATE_DEBUG`     |
| Halt/Shutdown     | `KVM_EXIT_HLT`      | Handled in vCPU thread loop      | `MshvVmExitShutdown`      |

### Diagram: Architecture to Code Mapping (HVF on x86)

```mermaid
classDiagram
    class "Hypervisor.framework" {
        <<System API>>
        hv_vcpu_run()
        hv_vm_map()
        hv_vm_protect()
    }

    class "x86hvf.c" {
        hvf_get_registers()
        hvf_put_registers()
        hvf_cpu_thread_fn()
    }

    class "vmx.h" {
        VMCS_GUEST_RIP
        VMCS_CTRL_PIN_BASED
    }

    class "x86_emu.c" {
        exec_instruction()
        cpu_handle_guest_debug()
    }

    "Hypervisor.framework" <--> "x86hvf.c" : "Guest Register Sync"
    "x86hvf.c" --> "vmx.h" : "VMCS Register Definitions"
    "x86hvf.c" --> "x86_emu.c" : "Instruction Emulation and Debug Handling"
```
*Sources: [target/i386/hvf/hvf.c:108-168](), [accel/hvf/hvf-accel-ops.c:153-190]()*

### Interrupt Injection in Accelerators

Injecting interrupts into the guest is essential for timely event processing.

- **KVM** injects interrupts via `KVM_INTERRUPT` ioctl or programmed interrupts via `KVM_SET_IRQCHIP` and iommu/MSI mechanisms.
- **HVF** uses `hv_vcpu_interrupt()` to trigger interrupts on the vCPU within the host kernel.
- **MSHV** manages interrupt routing through hash tables of GSI routes and user IRQ tables that map MSI and physical interrupts to Hyper-V internal messages.

*Sources: [accel/kvm/kvm-all.c:1-232](), [target/i386/hvf/hvf.c:108-168](), [include/system/mshv_int.h:1-152]()*

---

## Summary

QEMU's accelerator backends integrate deeply with host virtualization APIs to provide efficient guest execution:
- Memory management via efficient nested paging and dirty tracking.
- vCPU lifecycle management with user-space threads driving kernel or hypervisor vCPUs.
- VM exit handling with architecture-specific decode and guest state synchronization.
- Interrupt injection with support for MSI and legacy IRQs.

*Sources: [accel/kvm/kvm-all.c:1-232](), [accel/hvf/hvf-all.c:1-216](), [accel/hvf/hvf-accel-ops.c:50-190]()*

---

# Page: Plugin System and Instrumentation

# Plugin System and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/plugin-gen.c](accel/tcg/plugin-gen.c)
- [hw/core/uboot_image.h](hw/core/uboot_image.h)
- [hw/nvram/fw_cfg-acpi.c](hw/nvram/fw_cfg-acpi.c)
- [hw/usb/hcd-dwc3.c](hw/usb/hcd-dwc3.c)
- [hw/usb/xlnx-usb-subsystem.c](hw/usb/xlnx-usb-subsystem.c)
- [hw/usb/xlnx-versal-usb2-ctrl-regs.c](hw/usb/xlnx-versal-usb2-ctrl-regs.c)
- [hw/virtio/virtio-acpi.c](hw/virtio/virtio-acpi.c)
- [include/hw/nvram/fw_cfg_acpi.h](include/hw/nvram/fw_cfg_acpi.h)
- [include/hw/usb/dwc2-regs.h](include/hw/usb/dwc2-regs.h)
- [include/hw/usb/hcd-dwc3.h](include/hw/usb/hcd-dwc3.h)
- [include/hw/usb/xlnx-usb-subsystem.h](include/hw/usb/xlnx-usb-subsystem.h)
- [include/hw/usb/xlnx-versal-usb2-ctrl-regs.h](include/hw/usb/xlnx-versal-usb2-ctrl-regs.h)
- [include/hw/virtio/virtio-acpi.h](include/hw/virtio/virtio-acpi.h)
- [include/plugins/qemu-plugin.h](include/plugins/qemu-plugin.h)
- [include/qemu/plugin-memory.h](include/qemu/plugin-memory.h)
- [include/qemu/plugin.h](include/qemu/plugin.h)
- [plugins/api.c](plugins/api.c)
- [plugins/core.c](plugins/core.c)
- [plugins/loader.c](plugins/loader.c)
- [plugins/plugin.h](plugins/plugin.h)
- [tests/qtest/fuzz/qos_fuzz.h](tests/qtest/fuzz/qos_fuzz.h)
- [tests/tcg/multiarch/test-plugin-syscall-filter.c](tests/tcg/multiarch/test-plugin-syscall-filter.c)
- [tests/tcg/plugins/setpc.c](tests/tcg/plugins/setpc.c)
- [tests/tcg/plugins/syscall.c](tests/tcg/plugins/syscall.c)

</details>



## Purpose and Scope
This section covers QEMU’s dynamic instrumentation infrastructure, which allows developers to inject monitoring, tracing, and modification hooks at runtime without altering QEMU core code or guest binaries. The system relies on the Tiny Code Generator (TCG) translation phase to embed plugin hooks directly into translation blocks, minimizing runtime overhead while providing fine-grained control over vCPU execution, instruction translation, and memory accesses.

---

### Core Architecture and Data Flow

The plugin framework is organized into three primary subsystems:
- **Plugin Core (`plugins/core.c`)**: Manages the plugin lifecycle, callback lists, global state, and multi-threading/RCU synchronization `[plugins/core.c:22-52]()`.
- **Plugin API (`plugins/api.c`, `include/plugins/qemu-plugin.h`)**: Provides the stable C interface exported to plugin modules, translating high-level requests into internal operations `[plugins/api.c:1-36]()`.
- **TCG Instrumentation (`accel/tcg/plugin-gen.c`)**: Integrates with the TCG code generation pass to plant marker opcodes and inject runtime callbacks during translation `[accel/tcg/plugin-gen.c:1-37]()`.

#### Plugin Loading and Lifecycle Flow

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LS["Load Shared Plugin (.so)"]
        IP["Initialize Plugin Context"]
        RC["Register Callbacks"]
        TCG_GEN["Translate Blocks & Inject Hooks"]
        RUN["Runtime Execution & Callbacks"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PL["plugins/loader.c:plugin_load()"]
        CTX["plugins/plugin.h:struct qemu_plugin_ctx"]
        REG["plugins/core.c:do_plugin_register_cb()"]
        GEN["accel/tcg/plugin-gen.c:plugin_gen_disable_mem_helpers()"]
        API["plugins/api.c:qemu_plugin_register_vcpu_mem_cb()"]
    end

    LS --> PL
    IP --> CTX
    RC --> REG
    TCG_GEN --> GEN
    RUN --> API
```

**Sources:** `[plugins/loader.c:179-216]`, `[plugins/plugin.h:55-68]`, `[plugins/core.c:156-189]`, `[accel/tcg/plugin-gen.c:40-45]`, `[plugins/api.c:179-186]()`.

---

### Plugin Loading and Management

Plugins are loaded dynamically via the `-plugin` command-line option, parsed using `qemu_plugin_opt_parse()` in `[plugins/loader.c:145-158]()`. Every plugin must export `qemu_plugin_install` and `qemu_plugin_version` `[include/plugins/qemu-plugin.h:89-139]()`.

1. **Module Opening**: `plugin_load()` uses `g_module_open()` to load the shared library `[plugins/loader.c:190-194]()`.
2. **Version Checking**: The exported version is validated against `QEMU_PLUGIN_MIN_VERSION` `[plugins/loader.c:208-216]()`.
3. **Context Allocation**: A `struct qemu_plugin_ctx` is created to isolate the plugin's state, callbacks, and arguments `[plugins/plugin.h:55-68]()`.

| Data Structure | Purpose | Location |
|----------------|---------|----------|
| `struct qemu_plugin_state` | Global singleton holding loaded contexts, event masks, scoreboards, and RCU locks | `[plugins/plugin.h:22-52]()` |
| `struct qemu_plugin_ctx` | Per-plugin context containing the `GModule` handle, ID, and event callback lists | `[plugins/plugin.h:55-68]()` |
| `struct qemu_plugin_desc` | Descriptive metadata for a plugin, including file path and command-line arguments | `[plugins/loader.c:43-48]()` |

**Sources:** `[plugins/loader.c:43-216]()`, `[plugins/plugin.h:22-68]()`, `[include/plugins/qemu-plugin.h:89-139]()`.

---

### TCG Instrumentation Implementation

To avoid decoding guest code twice, QEMU uses a single-pass translation strategy where marker opcodes (`plugin_cb`) are injected during translation in `[accel/tcg/plugin-gen.c:1-21]()`. After collection, helper calls are generated for active requests, or markers are removed.

#### Instrumentation Sequence and Code Mapping

```mermaid
sequenceDiagram
    participant TCG as TCG Translator (tcg/tcg.h)
    participant Gen as Plugin Gen (accel/tcg/plugin-gen.c)
    participant Core as Plugin Core (plugins/core.c)
    participant API as Plugin API (plugins/api.c)

    TCG->>Gen: plugin_gen_tb_start()
    Gen-->>TCG: Insert PLUGIN_GEN_FROM_TB marker
    loop Instruction Translation
        TCG->>Gen: plugin_gen_insn_start() / insn_end()
        Gen-->>TCG: Insert PLUGIN_GEN_FROM_INSN marker
    end
    TCG->>Gen: plugin_gen_tb_end()
    Gen->>API: Query registered callbacks
    alt Callbacks Present
        Gen->>TCG: Inject tcg_gen_call* to helper functions
    else No Callbacks
        Gen->>TCG: Strip markers
    end
```

#### Memory Access Instrumentation and Helpers

Memory access instrumentation requires special handling when instructions are emulated via helpers because the actual access occurs inside the helper function rather than directly in translated TCG ops.

- `gen_enable_mem_helper()` copies memory callback descriptors (`struct qemu_plugin_dyn_cb`) into an array and registers them with `qemu_plugin_add_dyn_cb_arr()` `[accel/tcg/plugin-gen.c:47-92]()`.
- The array pointer is stored into `CPUState.neg.plugin_mem_cbs` so runtime helpers can access it via `qemu_plugin_vcpu_mem_cb()` `[accel/tcg/plugin-gen.c:90-91]`, `[include/qemu/plugin.h:177-180]()`.
- `plugin_gen_disable_mem_helpers()` clears this pointer at the end of the block or before exits `[accel/tcg/plugin-gen.c:40-45]()`.

| Function | Description | Location |
|----------|-------------|----------|
| `plugin_gen_disable_mem_helpers()` | Resets memory helper pointers before `exit_tb`, `goto_tb`, or `goto_ptr` | `[accel/tcg/plugin-gen.c:40-45]()` |
| `gen_enable_mem_helper()` | Sets up runtime memory callback metadata for helper-backed instructions | `[accel/tcg/plugin-gen.c:47-92]()` |
| `gen_cpu_index()` | Optimizes vCPU index retrieval for single-vCPU or parallel modes | `[accel/tcg/plugin-gen.c:100-115]()` |

**Sources:** `[accel/tcg/plugin-gen.c:1-134]`, `[include/qemu/plugin.h:104-140]()`.

---

### Plugin API and Callbacks

The plugin API exposes registration hooks for system and execution events. Plugins can register callbacks for vCPU init/exit, translation block translation, instruction execution, and memory accesses.

- **Translation Block Registration**: `qemu_plugin_register_vcpu_tb_trans_cb()` registers a callback invoked whenever a new TB is translated `[plugins/api.c:198-203]()`.
- **Instruction Execution**: `qemu_plugin_register_vcpu_insn_exec_cb()` attaches execution callbacks to specific instructions `[plugins/api.c:133-141]()`.
- **Memory Access**: `qemu_plugin_register_vcpu_mem_cb()` instruments load and store memory operations `[plugins/api.c:179-186]()`.
- **Control Flow Manipulation**: `qemu_plugin_set_pc()` allows plugins to alter the guest program counter during callbacks like syscall filters or discontinuity handlers `[include/plugins/qemu-plugin.h:79]()`.

Scoreboards (`struct qemu_plugin_scoreboard`) provide per-vCPU data arrays to accumulate statistics efficiently without heavy synchronization overhead `[include/qemu/plugin.h:126-129]()`.

**Sources:** `[plugins/api.c:55-203]`, `[include/plugins/qemu-plugin.h:79-155]`, `[include/qemu/plugin.h:125-129]()`.

---

### Reference Plugins (`tests/tcg/plugins`)

QEMU includes reference plugins under `tests/tcg/plugins/` demonstrating practical API usage:

- **`syscall.c`**: Tracks guest system call counts, execution errors, and inspects memory contents on write system calls (`write_sysno`) using `vcpu_syscall`, `vcpu_syscall_ret`, and `vcpu_syscall_filter` callbacks `[tests/tcg/plugins/syscall.c:128-191]()`.
- **`setpc.c`**: Demonstrates the use of `qemu_plugin_set_pc()` to manipulate control flow and redirect execution upon reaching specific instruction addresses or memory access targets `[tests/tcg/plugins/setpc.c:26-94]()`.

**Sources:** `[tests/tcg/plugins/syscall.c:128-191]`, `[tests/tcg/plugins/setpc.c:26-94]()`.

---

# Page: Debugging with GDB and Semihosting

# 3.5 Debugging with GDB and Semihosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/meson.build](accel/tcg/meson.build)
- [disas/capstone.c](disas/capstone.c)
- [disas/meson.build](disas/meson.build)
- [disas/riscv-op.c.inc](disas/riscv-op.c.inc)
- [disas/riscv-xlrbr-op.c.inc](disas/riscv-xlrbr-op.c.inc)
- [disas/riscv-xlrbr.c](disas/riscv-xlrbr.c)
- [disas/riscv-xlrbr.h](disas/riscv-xlrbr.h)
- [disas/riscv-xsf-op.c.inc](disas/riscv-xsf-op.c.inc)
- [disas/riscv-xsf.c](disas/riscv-xsf.c)
- [disas/riscv-xsf.h](disas/riscv-xsf.h)
- [disas/riscv-xthead-op.c.inc](disas/riscv-xthead-op.c.inc)
- [disas/riscv-xthead.c](disas/riscv-xthead.c)
- [disas/riscv-xthead.h](disas/riscv-xthead.h)
- [disas/riscv-xventana-op.c.inc](disas/riscv-xventana-op.c.inc)
- [disas/riscv-xventana.c](disas/riscv-xventana.c)
- [disas/riscv-xventana.h](disas/riscv-xventana.h)
- [disas/riscv.c](disas/riscv.c)
- [disas/riscv.h](disas/riscv.h)
- [gdbstub/gdb-xml-stub.c](gdbstub/gdb-xml-stub.c)
- [gdbstub/gdbstub.c](gdbstub/gdbstub.c)
- [gdbstub/internals.h](gdbstub/internals.h)
- [gdbstub/meson.build](gdbstub/meson.build)
- [gdbstub/syscalls.c](gdbstub/syscalls.c)
- [gdbstub/system.c](gdbstub/system.c)
- [gdbstub/trace-events](gdbstub/trace-events)
- [gdbstub/trace.h](gdbstub/trace.h)
- [gdbstub/user-target.c](gdbstub/user-target.c)
- [gdbstub/user.c](gdbstub/user.c)
- [include/disas/capstone.h](include/disas/capstone.h)
- [include/disas/dis-asm.h](include/disas/dis-asm.h)
- [include/exec/gdbstub.h](include/exec/gdbstub.h)
- [include/exec/poison.h](include/exec/poison.h)
- [include/gdbstub/commands.h](include/gdbstub/commands.h)
- [include/gdbstub/syscalls.h](include/gdbstub/syscalls.h)
- [include/gdbstub/user.h](include/gdbstub/user.h)
- [include/io/channel-null.h](include/io/channel-null.h)
- [include/semihosting/console.h](include/semihosting/console.h)
- [include/semihosting/guestfd.h](include/semihosting/guestfd.h)
- [include/semihosting/semihost.h](include/semihosting/semihost.h)
- [include/semihosting/syscalls.h](include/semihosting/syscalls.h)
- [include/semihosting/uaccess.h](include/semihosting/uaccess.h)
- [io/meson.build](io/meson.build)
- [linux-user/exit.c](linux-user/exit.c)
- [linux-user/semihost.c](linux-user/semihost.c)
- [scripts/feature_to_c.py](scripts/feature_to_c.py)
- [semihosting/arm-compat-semi.c](semihosting/arm-compat-semi.c)
- [semihosting/config.c](semihosting/config.c)
- [semihosting/console.c](semihosting/console.c)
- [semihosting/guestfd.c](semihosting/guestfd.c)
- [semihosting/meson.build](semihosting/meson.build)
- [semihosting/stubs-all.c](semihosting/stubs-all.c)
- [semihosting/stubs-system.c](semihosting/stubs-system.c)
- [semihosting/syscalls.c](semihosting/syscalls.c)
- [semihosting/uaccess.c](semihosting/uaccess.c)
- [semihosting/user.c](semihosting/user.c)
- [storage-daemon/meson.build](storage-daemon/meson.build)
- [target/m68k/m68k-semi.c](target/m68k/m68k-semi.c)
- [target/ppc/cpu.c](target/ppc/cpu.c)
- [target/ppc/gdbstub.c](target/ppc/gdbstub.c)
- [tcg/meson.build](tcg/meson.build)
- [tests/unit/test-io-channel-null.c](tests/unit/test-io-channel-null.c)

</details>



This section provides a comprehensive technical overview of QEMU's debugging support, focusing on the GDB remote debugging server implemented in the `gdbstub/` directory, semihosting support for target-guest interactions under `semihosting/`, and the CPU architecture disassembler integration within the `disas/` directory. We cover key implementation details, data flows, and code entities that facilitate remote debugging workflows, including breakpoints, memory and register access, feature builders, and semihosting system calls.

---

## 3.5.1 GDB Remote Debugging Server (`gdbstub/`)

QEMU contains an integrated GDB server stub that implements a subset of the GDB remote serial protocol (`[gdbstub/gdbstub.c:4-6]()`), enabling remote source-level debugging of guest code via a GDB client. This functionality is primarily implemented across `gdbstub/gdbstub.c`, `gdbstub/system.c`, `gdbstub/user.c`, and supporting headers, providing target-specific register management, packet parsing, and protocol extensions.

### 3.5.1.1 Architecture Overview

The GDB stub is architected around a global server state (`GDBState gdbserver_state`), which maintains protocol parsing state, buffers for communication, attached process and CPU tracking, and configuration flags related to single-step handling and multi-process support (`[gdbstub/internals.h:71-95]()`). The stub supports both system-mode and user-mode emulation debugging, with auxiliary files specializing behavior per mode (`[gdbstub/system.c:1-42](), [gdbstub/user.c:87-107]()`).

#### Key Data Structures

- **`GDBState`**: Maintains the overall GDB server state including packet parsing state machine (`enum RSState`), line buffers (`line_buf`), binary buffers (`mem_buf`, `last_packet`, `str_buf`), current CPU pointers (`c_cpu`, `g_cpu`), and process tracking (`processes`, `process_num`) (`[gdbstub/internals.h:71-95]()`).
- **`GDBProcess`**: Represents an emulated guest process managed by the debugger, holding its PID, attachment status, and target XML description (`[gdbstub/internals.h:55-59]()`).
- **`GDBRegisterState`**: Tracks register ranges for CPU variants with getter/setter callbacks (`gdb_get_reg_cb`, `gdb_set_reg_cb`) and feature descriptions (`[gdbstub/gdbstub.c:52-57]()`).
- **`GDBFeature` & `GDBFeatureBuilder`**: Structures used to programmatically build and describe target register sets in XML format for GDB client consumption (`[include/exec/gdbstub.h:4-18]()`).

### 3.5.1.2 Protocol Handling & Packet Transmission

The remote protocol communicates through packets encapsulated with `$` and `#` followed by checksums, using hexadecimal encoding for binary data like memory or register contents (`[gdbstub/gdbstub.c:81-169]()`).

- `gdb_put_packet_binary()` constructs packets, calculates checksums, appends footers, and transmits them via the active backend (`[gdbstub/gdbstub.c:137-169]()`).
- `gdb_memtohex()` and `gdb_hextomem()` handle conversion between raw binary buffers and hex ASCII strings (`[gdbstub/gdbstub.c:81-101]()`).
- Immediate ACK detection is mode-dependent: user-mode (`[gdbstub/user.c:136-153]()`) reads socket responses explicitly (`gdb_got_immediate_ack()`), whereas system-mode always returns true (`[gdbstub/system.c:66-69]()`).

### 3.5.1.3 Register Access and Target Descriptions

QEMU uses the `GDBFeature` abstraction to describe register sets, encoded as XML snippets sent to the GDB client. Each CPU provides per-register read and write callbacks (`gdb_read_register()`, `gdb_write_register()`) to allow the GDB stub to access CPU state transparently (`[include/exec/gdbstub.h:21-41]()`).

- `gdb_init_gdbserver_state()` initializes global buffers, packet structures, and single-step configurations (`[gdbstub/gdbstub.c:61-78]()`).
- `gdb_register_coprocessor()` registers supplemental register sets associated with a CPU (`[include/exec/gdbstub.h:39-41]()`).
- Maximum packet lengths (`MAX_PACKET_LENGTH = 131104`) are sized specifically to accommodate worst-case register sizes (such as Arm SME ZA storage) plus protocol overhead and hex expansion (`[gdbstub/internals.h:36]()`).

### 3.5.1.4 CPU and Process Handling

- CPU indices in system mode start at 1, reserving 0 as an "any CPU" index (`[gdbstub/system.c:58-61]()`).
- Connection events trigger runstate changes; for instance, `gdb_chr_event()` pauses the virtual machine (`vm_stop(RUN_STATE_PAUSED)`) upon connection (`[gdbstub/system.c:86-107]()`).
- Signal handling and stop replies are generated when VM state changes to debug, paused, or shutdown (`[gdbstub/system.c:123-219]()`).

### Diagram: GDB Remote Debugging System to Code Entity Mapping

```mermaid
graph TB
    subgraph "GDB Remote Debugging Subsystem"
        GDBState["GDBState (gdbstub/gdbstub.c)"]
        GDBProcess["GDBProcess (gdbstub/internals.h)"]
        GDBRegisterState["GDBRegisterState (gdbstub/gdbstub.c)"]
        PacketTx["gdb_put_packet_binary (gdbstub/gdbstub.c)"]
        RegAccess["gdb_read_register / gdb_write_register (include/exec/gdbstub.h)"]
        CpuIndex["gdb_get_cpu_index (gdbstub/system.c)"]
        SignalHandling["gdb_vm_state_change (gdbstub/system.c)"]
    end

    subgraph "Runtime CPU and Acceleration"
        CPUState["CPUState (hw/core/cpu.h)"]
        ProcessList["gdbserver_state.processes"]
        RunState["vm_stop / RunState"]
    end

    PacketTx -->|uses| GDBState
    RegAccess -->|reads/writes| CPUState
    GDBRegisterState -->|features| RegAccess
    GDBProcess -->|managed in| ProcessList
    CpuIndex -->|computes index| CPUState
    SignalHandling -->|modifies| RunState
    SignalHandling -->|sends packet| PacketTx
```

**Sources:**  
`gdbstub/gdbstub.c:1-227`  
`gdbstub/system.c:1-243`  
`gdbstub/user.c:1-226`  
`include/exec/gdbstub.h:1-161`  
`gdbstub/internals.h:1-95`

---

## 3.5.2 Semihosting Support (`semihosting/`)

Semihosting enables guest code running under emulation to invoke host services (such as file I/O, console logging, and termination) via special system calls intercepted and handled by QEMU. This mechanism allows lightweight interaction with the host environment during development and debugging of bare-metal or embedded software.

### 3.5.2.1 Implementation Details

Semihosting implementations (such as `semihosting/arm-compat-semi.c` supporting ARM and RISC-V architectures) define standard system call numbers (e.g., `TARGET_SYS_OPEN`, `TARGET_SYS_CLOSE`, `TARGET_SYS_WRITE`, `TARGET_SYS_EXIT`) modeled on the Arm "Angel" semihosting design (`[semihosting/arm-compat-semi.c:3-76]()`).

- **Layout Discovery**: In system emulation mode, `common_semi_find_bases()` scans flat views and ROM gaps to determine RAM and heap base/limit boundaries for guest memory allocation (`[semihosting/arm-compat-semi.c:112-172]()`).
- **Syscall Dispatch**: Semihosting requests are translated into host operations using `semihosting/syscalls.c`, where file descriptors are mapped via `GuestFD` abstractions (`[semihosting/syscalls.c:116-231]()`).
- **Validation**: Helper functions like `validate_strlen()` and `validate_lock_user_string()` ensure that guest pointers and string parameters passed to semihosting calls are validated and safely locked before host operations occur (`[semihosting/syscalls.c:27-68]()`).

### Diagram: Semihosting Call Flow and Syscall Routing

```mermaid
graph TB
    subgraph "Semihosting Subsystem"
        ArmCompatSemi["arm-compat-semi.c (semihosting/arm-compat-semi.c)"]
        Semisys["syscalls.c (semihosting/syscalls.c)"]
        GuestFD["GuestFD Management (semihosting/guestfd.h)"]
        Console["Console Semihosting (semihosting/console.h)"]
    end

    subgraph "Guest and Execution Context"
        CPUState["CPUState (hw/core/cpu.h)"]
        GuestMemory["Guest Address Space"]
    end

    ArmCompatSemi -->|validates & extracts args| GuestMemory
    ArmCompatSemi -->|dispatches syscall| Semisys
    Semisys -->|allocates guest fd| GuestFD
    Semisys -->|routes I/O| Console
    ArmCompatSemi -->|queries RAM/Heap| CPUState
```

**Sources:**  
`semihosting/arm-compat-semi.c:1-202`  
`semihosting/syscalls.c:1-231`

---

## 3.5.3 Disassembler Integration (`disas/`)

QEMU includes a modular disassembler framework to decode guest CPU instructions into human-readable assembly. This integration is crucial for debugging, instruction tracing, and generating target disassembly views in monitoring and debugging interfaces.

### 3.5.3.1 Overview and Structure

- Disassembler implementations reside under `disas/` with architecture-specific modules (e.g., RISC-V disassembly in `disas/riscv.c` and `disas/riscv.h`) (`[disas/riscv.c:1-25](), [disas/riscv.h:1-12]()`).
- They use standard libopcodes-style interfaces declared in `include/disas/dis-asm.h` to provide a uniform ABI across QEMU.
- Vendor extensions (such as XtHead, XVentura, and XSF extensions for RISC-V) are structured as dedicated helper header and source units (`[disas/riscv.c:26-30]()`).

### 3.5.3.2 RISC-V Disassembler Implementation

`disas/riscv.c` defines register name mappings (`rv_ireg_name_sym`, `rv_freg_name_sym`, `rv_vreg_name_sym`), pseudo-instruction constraints (`rvc_constraint`), and comp data structures to map encoded instructions to human-readable mnemonics (`[disas/riscv.c:34-194]()`).

- `rv_decode` structure extracts instruction fields (`pc`, `inst`, `imm`, `rd`, `rs1`, `rs2`, `rm`, etc.) for decoding (`[disas/riscv.h:184-204]()`).
- Instruction formats (`rv_fmt_*`) define operand ordering and formatting strings used during output generation (`[disas/riscv.h:208-259]()`).

### Diagram: Disassembler Component and Code Entities

```mermaid
graph LR
    subgraph "Disassembler Framework (disas/)"
        DisasRiscv["disas/riscv.c"]
        DisasHeader["disas/riscv.h"]
        DisAsmH["include/disas/dis-asm.h"]
    end

    subgraph "Target & Opcode Definitions"
        CpuCfg["target/riscv/cpu_cfg.h"]
        OpcodeInc["disas/riscv-op.c.inc"]
        VendorExt["disas/riscv-xthead.c"]
    end

    DisasRiscv --> DisasHeader
    DisasRiscv --> DisAsmH
    DisasRiscv --> CpuCfg
    DisasRiscv --> OpcodeInc
    OpcodeInc --> VendorExt
```

**Sources:**  
`disas/riscv.c:1-194`  
`disas/riscv.h:1-259`  
`include/disas/dis-asm.h:1-189`

---

# Summary

QEMU’s debugging infrastructure tightly integrates the GDB remote debugging stub (`gdbstub/`), semihosting syscall support (`semihosting/`), and disassembler components (`disas/`) to provide a powerful environment for inspecting, controlling, and interacting with guest system execution.

- The **gdbstub** server implements GDB Remote Serial Protocol handling with robust CPU register management, multi-process tracking, and signal delivery integration.
- **Semihosting** enables guests to invoke host services via Angel-compatible syscalls handled through `semihosting/arm-compat-semi.c` and `semihosting/syscalls.c`.
- The **disassembler** subsystem decodes guest CPU instructions into human-readable assembly, supporting debugging, tracing, and instruction verification.

---

# References to Key Files

| Topic | Files |
| :--- | :--- |
| GDB Remote Debugging Stub | `gdbstub/gdbstub.c` (1-227), `gdbstub/system.c` (1-243), `include/exec/gdbstub.h` (1-161) |
| GDB Internals & Packet Sizing | `gdbstub/internals.h` (1-95) |
| User-Mode GDB Helpers | `gdbstub/user.c` (1-226) |
| Semihosting ARM/RISC-V Compat | `semihosting/arm-compat-semi.c` (1-202) |
| Semihosting Syscall Handlers | `semihosting/syscalls.c` (1-231) |
| RISC-V Disassembler | `disas/riscv.c` (1-194), `disas/riscv.h` (1-259) |

---

# Page: CPU Architecture Emulation

# CPU Architecture Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpu-common.c](cpu-common.c)
- [cpu-target.c](cpu-target.c)
- [dump/dump.c](dump/dump.c)
- [hw/core/cpu-common.c](hw/core/cpu-common.c)
- [hw/core/cpu-internal.h](hw/core/cpu-internal.h)
- [hw/core/cpu-system.c](hw/core/cpu-system.c)
- [hw/core/cpu-user.c](hw/core/cpu-user.c)
- [include/exec/tswap.h](include/exec/tswap.h)
- [include/hw/core/cpu.h](include/hw/core/cpu.h)
- [include/hw/core/sysemu-cpu-ops.h](include/hw/core/sysemu-cpu-ops.h)
- [include/system/dump-arch.h](include/system/dump-arch.h)
- [target/arm/arch_dump.c](target/arm/arch_dump.c)
- [target/i386/arch_dump.c](target/i386/arch_dump.c)
- [target/loongarch/arch_dump.c](target/loongarch/arch_dump.c)
- [target/ppc/arch_dump.c](target/ppc/arch_dump.c)
- [target/riscv/arch_dump.c](target/riscv/arch_dump.c)
- [target/s390x/arch_dump.c](target/s390x/arch_dump.c)

</details>



QEMU provides emulation for multiple CPU architectures including ARM, x86, RISC-V, PowerPC, s390x, and others. The CPU emulation subsystem is responsible for maintaining the guest CPU state (`CPUState` defined in [include/hw/core/cpu.h:1-170]()), implementing instruction execution semantics, handling exceptions and interrupts, managing guest memory translation, and supporting architecture-specific features.

It supports both software emulation through the Tiny Code Generator (TCG) and hardware acceleration using KVM, HVF, WHPX, and other hypervisors. This page provides a high-level overview of CPU emulation approaches in QEMU, common abstractions across architectures, and links to detailed architecture-specific child pages.

Sources: [include/hw/core/cpu.h:1-170](), [hw/core/cpu-common.c:1-70]()

## Architecture Overview and Code Entities

QEMU organizes CPU emulation around a modular object-oriented hierarchy rooted in the `DeviceClass` and `CPUClass` structures defined in [include/hw/core/cpu.h:105-170](). A generic `CPUState` structure encapsulates architecture-specific state fields (such as `CPUARMState`, `CPUX86State`, `CPURISCVState`, or `CPUPPCState`), enabling polymorphic execution flow and hardware acceleration bindings via `AccelCPUClass` and `SysemuCPUOps` [include/hw/core/sysemu-cpu-ops.h:18-140]().

Diagram title: CPU Emulation Class and Acceleration Architecture
```mermaid
graph TB
    subgraph "QOM Core Layer [include/hw/core/cpu.h]"
        DeviceClass["DeviceClass\nParent device class"]
        CPUClass["CPUClass\nBase CPU model class\nclass_by_name, reset, get_pc, set_pc"]
        CPUState["CPUState\ncpu_index, interrupt_request,\nexit_request, halted"]
    end

    subgraph "Target Specific Implementations"
        ArchCPU["ArchCPU\nTarget-specific container"]
        CPUARMState["CPUARMState / CPUX86State\nTarget architecture registers & state"]
    end

    subgraph "System Emulation Operations [include/hw/core/sysemu-cpu-ops.h]"
        SysemuCPUOps["SysemuCPUOps\nhas_work, get_paging_enabled,\ntranslate_for_debug, get_crash_info"]
    end

    subgraph "Execution & Acceleration [hw/core/cpu-common.c]"
        cpu_common_realize["cpu_common_realize()\nInitializes GDB and VMState"]
        cpu_reset["cpu_reset()\nTriggers device_cold_reset"]
    end

    DeviceClass --> CPUClass
    CPUClass --> CPUState
    CPUState --> ArchCPU
    ArchCPU --> CPUARMState
    CPUClass --> SysemuCPUOps
    CPUState --> cpu_common_realize
    CPUState --> cpu_reset
```

Sources: [include/hw/core/cpu.h:1-170](), [include/hw/core/sysemu-cpu-ops.h:18-140](), [hw/core/cpu-common.c:43-110]()

## CPU State Management and Lifecycle

Each architecture defines a dedicated state structure encapsulating registers, control bits, floating-point units, and exception state. The generic CPU life-cycle is managed through standard functions defined in [hw/core/cpu-common.c]() and [cpu-target.c](), handling initialization, realization, execution loops, single-stepping (`cpu_single_step` in [cpu-target.c:32-48]()), and system resets (`cpu_reset` in [hw/core/cpu-common.c:102-107]()).

Diagram title: CPU State Lifecycle and Execution Functions
```mermaid
graph LR
    object_new["object_new(typename)\nAllocate CPU instance"] --> cpu_create["cpu_create()\nWrapper in cpu-common.c"]
    cpu_create --> qdev_realize["qdev_realize()\nDevice realization"]
    qdev_realize --> cpu_common_realize["cpu_common_realize()\nRegisters GDB & VMState"]
    cpu_common_realize --> cpu_reset["cpu_reset()\nResets state via reset_hold"]
    
    subgraph "Runtime Execution"
        cpu_single_step["cpu_single_step()\nConfigure debug/singlestep"]
        cpu_dump_state["cpu_dump_state()\nDump registers for debugging"]
        cpu_abort["cpu_abort()\nFatal error handling"]
    end

    cpu_reset --> cpu_single_step
    cpu_single_step --> cpu_dump_state
    cpu_dump_state --> cpu_abort
```

Sources: [hw/core/cpu-common.c:60-125](), [cpu-target.c:32-84]()

## Child Pages

For detailed technical coverage of architecture-specific emulation, refer to the following child pages:

- [ARM CPU Emulation](#4.1) — Explain ARM CPU emulation including architectural state, coprocessor registers, exceptions, MMU, SVE/SME translation, and ARM profiles.
- [x86 CPU Emulation](#4.2) — Describe x86 CPU emulation covering CPUID/MSR management, segmentation, TCG translation, and KVM integration including TDX and Xen support.
- [PowerPC CPU Emulation](#4.3) — Cover PowerPC CPU emulation including instruction translation, MMU models, SPRs, virtual hypervisor interfaces, and KVM integration.
- [Other Architecture Emulation](#4.4) — Cover RISC-V, MIPS, s390x, SPARC, LoongArch, HPPA, Hexagon, m68k, microblaze, xtensa, tricore and other CPU emulations including TCG translation and KVM integration.

Sources: [include/hw/core/cpu.h:1-50](), [include/hw/core/sysemu-cpu-ops.h:1-20]()

---

# Page: ARM CPU Emulation

# ARM CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/arm/emulation.rst](docs/system/arm/emulation.rst)
- [hw/arm/armv7m.c](hw/arm/armv7m.c)
- [hw/arm/stellaris.c](hw/arm/stellaris.c)
- [hw/intc/armv7m_nvic.c](hw/intc/armv7m_nvic.c)
- [hw/misc/armv7m_ras.c](hw/misc/armv7m_ras.c)
- [include/hw/arm/armv7m.h](include/hw/arm/armv7m.h)
- [include/hw/intc/armv7m_nvic.h](include/hw/intc/armv7m_nvic.h)
- [include/hw/misc/armv7m_ras.h](include/hw/misc/armv7m_ras.h)
- [include/hw/misc/tz-msc.h](include/hw/misc/tz-msc.h)
- [linux-user/aarch64/elfload.c](linux-user/aarch64/elfload.c)
- [linux-user/aarch64/target_elf.h](linux-user/aarch64/target_elf.h)
- [linux-user/aarch64/target_proc.h](linux-user/aarch64/target_proc.h)
- [linux-user/alpha/elfload.c](linux-user/alpha/elfload.c)
- [linux-user/alpha/target_elf.h](linux-user/alpha/target_elf.h)
- [linux-user/arm/elfload.c](linux-user/arm/elfload.c)
- [linux-user/arm/target_elf.h](linux-user/arm/target_elf.h)
- [linux-user/arm/target_proc.h](linux-user/arm/target_proc.h)
- [linux-user/hexagon/elfload.c](linux-user/hexagon/elfload.c)
- [linux-user/hexagon/target_elf.h](linux-user/hexagon/target_elf.h)
- [linux-user/hexagon/target_proc.h](linux-user/hexagon/target_proc.h)
- [linux-user/hppa/elfload.c](linux-user/hppa/elfload.c)
- [linux-user/hppa/target_elf.h](linux-user/hppa/target_elf.h)
- [linux-user/hppa/target_proc.h](linux-user/hppa/target_proc.h)
- [linux-user/i386/elfload.c](linux-user/i386/elfload.c)
- [linux-user/i386/target_elf.h](linux-user/i386/target_elf.h)
- [linux-user/i386/target_proc.h](linux-user/i386/target_proc.h)
- [linux-user/loongarch64/elfload.c](linux-user/loongarch64/elfload.c)
- [linux-user/loongarch64/target_elf.h](linux-user/loongarch64/target_elf.h)
- [linux-user/loongarch64/target_proc.h](linux-user/loongarch64/target_proc.h)
- [linux-user/m68k/elfload.c](linux-user/m68k/elfload.c)
- [linux-user/m68k/target_elf.h](linux-user/m68k/target_elf.h)
- [linux-user/m68k/target_proc.h](linux-user/m68k/target_proc.h)
- [linux-user/microblaze/elfload.c](linux-user/microblaze/elfload.c)
- [linux-user/microblaze/target_elf.h](linux-user/microblaze/target_elf.h)
- [linux-user/microblaze/target_proc.h](linux-user/microblaze/target_proc.h)
- [linux-user/mips/elfload.c](linux-user/mips/elfload.c)
- [linux-user/mips/target_elf.h](linux-user/mips/target_elf.h)
- [linux-user/mips/target_proc.h](linux-user/mips/target_proc.h)
- [linux-user/mips64/elfload.c](linux-user/mips64/elfload.c)
- [linux-user/mips64/target_elf.h](linux-user/mips64/target_elf.h)
- [linux-user/sparc/cpu_loop.h](linux-user/sparc/cpu_loop.h)
- [linux-user/sparc/elfload.c](linux-user/sparc/elfload.c)
- [linux-user/sparc/target_elf.h](linux-user/sparc/target_elf.h)
- [linux-user/x86_64/elfload.c](linux-user/x86_64/elfload.c)
- [linux-user/x86_64/target_elf.h](linux-user/x86_64/target_elf.h)
- [target/arm/cpregs-gcs.c](target/arm/cpregs-gcs.c)
- [target/arm/cpregs.h](target/arm/cpregs.h)
- [target/arm/cpu-features.h](target/arm/cpu-features.h)
- [target/arm/cpu-max.c](target/arm/cpu-max.c)
- [target/arm/cpu.c](target/arm/cpu.c)
- [target/arm/cpu.h](target/arm/cpu.h)
- [target/arm/cpu32-stubs.c](target/arm/cpu32-stubs.c)
- [target/arm/cpu64.c](target/arm/cpu64.c)
- [target/arm/gdbstub.c](target/arm/gdbstub.c)
- [target/arm/gdbstub64.c](target/arm/gdbstub64.c)
- [target/arm/gicv5-stubs.c](target/arm/gicv5-stubs.c)
- [target/arm/helper-fp8.h](target/arm/helper-fp8.h)
- [target/arm/helper-sme.h](target/arm/helper-sme.h)
- [target/arm/helper.c](target/arm/helper.c)
- [target/arm/helper.h](target/arm/helper.h)
- [target/arm/internals.h](target/arm/internals.h)
- [target/arm/kvm-stub.c](target/arm/kvm-stub.c)
- [target/arm/kvm.c](target/arm/kvm.c)
- [target/arm/kvm_arm.h](target/arm/kvm_arm.h)
- [target/arm/machine.c](target/arm/machine.c)
- [target/arm/meson.build](target/arm/meson.build)
- [target/arm/mmuidx-internal.h](target/arm/mmuidx-internal.h)
- [target/arm/mmuidx.c](target/arm/mmuidx.c)
- [target/arm/mmuidx.h](target/arm/mmuidx.h)
- [target/arm/ptw.c](target/arm/ptw.c)
- [target/arm/tcg-stubs.c](target/arm/tcg-stubs.c)
- [target/arm/tcg/a64.decode](target/arm/tcg/a64.decode)
- [target/arm/tcg/arm_ldst.h](target/arm/tcg/arm_ldst.h)
- [target/arm/tcg/cpregs-at.c](target/arm/tcg/cpregs-at.c)
- [target/arm/tcg/cpu-max-v8.c](target/arm/tcg/cpu-max-v8.c)
- [target/arm/tcg/cpu-v7m.c](target/arm/tcg/cpu-v7m.c)
- [target/arm/tcg/cpu32.c](target/arm/tcg/cpu32.c)
- [target/arm/tcg/cpu64.c](target/arm/tcg/cpu64.c)
- [target/arm/tcg/fp8_helper.c](target/arm/tcg/fp8_helper.c)
- [target/arm/tcg/gengvec.c](target/arm/tcg/gengvec.c)
- [target/arm/tcg/gengvec64.c](target/arm/tcg/gengvec64.c)
- [target/arm/tcg/helper-a64-defs.h](target/arm/tcg/helper-a64-defs.h)
- [target/arm/tcg/helper-a64.c](target/arm/tcg/helper-a64.c)
- [target/arm/tcg/helper-fp8-defs.h](target/arm/tcg/helper-fp8-defs.h)
- [target/arm/tcg/helper-sme-defs.h](target/arm/tcg/helper-sme-defs.h)
- [target/arm/tcg/helper-sve-defs.h](target/arm/tcg/helper-sve-defs.h)
- [target/arm/tcg/hflags.c](target/arm/tcg/hflags.c)
- [target/arm/tcg/idau.c](target/arm/tcg/idau.c)
- [target/arm/tcg/idau.h](target/arm/tcg/idau.h)
- [target/arm/tcg/m_helper.c](target/arm/tcg/m_helper.c)
- [target/arm/tcg/meson.build](target/arm/tcg/meson.build)
- [target/arm/tcg/mte_helper.c](target/arm/tcg/mte_helper.c)
- [target/arm/tcg/mve_helper.c](target/arm/tcg/mve_helper.c)
- [target/arm/tcg/neon-dp.decode](target/arm/tcg/neon-dp.decode)
- [target/arm/tcg/neon_helper.c](target/arm/tcg/neon_helper.c)
- [target/arm/tcg/op_helper.c](target/arm/tcg/op_helper.c)
- [target/arm/tcg/pauth_helper.c](target/arm/tcg/pauth_helper.c)
- [target/arm/tcg/psci.c](target/arm/tcg/psci.c)
- [target/arm/tcg/sme.decode](target/arm/tcg/sme.decode)
- [target/arm/tcg/sme_helper.c](target/arm/tcg/sme_helper.c)
- [target/arm/tcg/stubs32.c](target/arm/tcg/stubs32.c)
- [target/arm/tcg/sve.decode](target/arm/tcg/sve.decode)
- [target/arm/tcg/sve_helper.c](target/arm/tcg/sve_helper.c)
- [target/arm/tcg/sve_ldst_internal.h](target/arm/tcg/sve_ldst_internal.h)
- [target/arm/tcg/tlb-insns.c](target/arm/tcg/tlb-insns.c)
- [target/arm/tcg/tlb_helper.c](target/arm/tcg/tlb_helper.c)
- [target/arm/tcg/translate-a32.h](target/arm/tcg/translate-a32.h)
- [target/arm/tcg/translate-a64.c](target/arm/tcg/translate-a64.c)
- [target/arm/tcg/translate-a64.h](target/arm/tcg/translate-a64.h)
- [target/arm/tcg/translate-m-nocp.c](target/arm/tcg/translate-m-nocp.c)
- [target/arm/tcg/translate-mve.c](target/arm/tcg/translate-mve.c)
- [target/arm/tcg/translate-neon.c](target/arm/tcg/translate-neon.c)
- [target/arm/tcg/translate-sme.c](target/arm/tcg/translate-sme.c)
- [target/arm/tcg/translate-sve.c](target/arm/tcg/translate-sve.c)
- [target/arm/tcg/translate-vfp.c](target/arm/tcg/translate-vfp.c)
- [target/arm/tcg/translate.c](target/arm/tcg/translate.c)
- [target/arm/tcg/translate.h](target/arm/tcg/translate.h)
- [target/arm/tcg/vec_helper.c](target/arm/tcg/vec_helper.c)
- [target/arm/tcg/vec_helper64.c](target/arm/tcg/vec_helper64.c)
- [target/arm/tcg/vec_internal.h](target/arm/tcg/vec_internal.h)
- [target/hexagon/cpu-qom.h](target/hexagon/cpu-qom.h)

</details>



## Purpose and Scope

This page describes QEMU's detailed implementation of ARM CPU emulation, including handling of architectural state, coprocessor system registers, exception processing, memory management (MMU), and support for various ARM CPU profiles (e.g., ARMv7-A/R, ARMv8-A, ARMv7-M). It addresses both the AArch32 and AArch64 execution states and details how these features integrate with QEMU's software (TCG) and hardware acceleration (KVM, HVF) backends.

---

## CPU Object Architecture

The core CPU emulation is centered on the `ARMCPU` QEMU Object Model (QOM) object, which encapsulates ARM architectural state stored in a `CPUARMState` structure. This struct maintains general-purpose registers, system control registers, floating-point/SIMD state, exception information, and security contexts.

```mermaid
graph TB
    ARMCPU["ARMCPU<br/>(QOM Object)"]
    CPUState["CPUState<br/>(Generic CPU base)"]
    CPUARMState["CPUARMState<br/>(ARM-specific architectural state)"]

    ARMCPU --> CPUState
    ARMCPU --> CPUARMState

    subgraph CPUARMState_Components ["CPUARMState Components"]
        Regs["General Registers<br/>regs[16] (AArch32)<br/>xregs[32] (AArch64)"]
        PC["Program Counter (pc)"]
        SPSR["Saved Program Status Registers"]
        CP15["CP15 / System Registers<br/>(System Control and Configuration)"]
        VFP["Floating-point / SIMD State (VFP/NEON/SVE/SME)"]
        V7M["ARMv7-M (M-profile) State"]
        Exception["Exception and Interrupt State"]
    end

    CPUARMState --> Regs
    CPUARMState --> PC
    CPUARMState --> SPSR
    CPUARMState --> CP15
    CPUARMState --> VFP
    CPUARMState --> V7M
    CPUARMState --> Exception
```

Sources: [target/arm/cpu.h:20-350](), [target/arm/cpu.c:30-95]()

---

## Architectural State Components

### Register State

- **AArch32:**
  - General-purpose registers `regs[16]` representing R0-R15, with R15 as the program counter.
  - CPSR and SPSRs hold processor status and mode flags.
  - Banked registers per CPU mode (USR, SVC, ABT, UND, IRQ, FIQ, HYP, MON) facilitate fast mode switches. These are represented with symbolic constants `BANK_USRSYS` through `BANK_MON` in `target/arm/internals.h`. [target/arm/internals.h:43-52]()

- **AArch64:**
  - Registers `xregs[32]` for X0-X30, stack pointer (SP), and zero register (XZR).
  - 64-bit `pc` program counter.
  - Program state (`pstate`) including flags, interrupt masks, and current exception level.
  
These registers interface with TCG for dynamic translation where variables like `cpu_X` represent TCG pointers to the registers for efficient code generation. [target/arm/tcg/translate-a64.c:33-45]()

Sources: [target/arm/cpu.h:260-320](), [target/arm/tcg/translate-a64.c:33-45]()

---

### CP15 and System Registers (System Control Registers)

The CP15 register set encapsulates control over memory management, caches, exception vectors, and security. In QEMU, CP15 and equivalent AArch64 system registers are represented inside the `CPUARMState.cp15` struct. Important registers include:

- `sctlr_el[4]`: System Control Registers per Exception Level.
- `ttbr0_el[4]`, `ttbr1_el[4]`: Translation Table Base Registers.
- `tcr_el[4]`: Translation Control Registers.
- `esr_el[4]`: Exception Syndrome Registers.
- `far_el[4]`: Fault Address Registers.
- Secure configuration registers like `scr_el3`.
- Hypervisor control registers `hcr_el2`.
- Guarded Control Stack Pointer `gcspr_el[4]`.

```mermaid
graph LR
    CP15["CP15 System Registers"]

    SCTLR["sctlr_el[4]<br/>System Control Registers"]
    TTBR["ttbr0_el[4], ttbr1_el[4]<br/>Translation Table Bases"]
    TCR["tcr_el[4]<br/>Translation Control"]
    ESR["esr_el[4]<br/>Exception Syndrome Registers"]
    FAR["far_el[4]<br/>Fault Address Registers"]
    SCR["scr_el3<br/>Secure Config Register"]
    HCR["hcr_el2<br/>Hypervisor Control Register"]
    GCSPR["gcspr_el[4]<br/>Guarded Control Stack Pointer"]

    CP15 --> SCTLR
    CP15 --> TTBR
    CP15 --> TCR
    CP15 --> ESR
    CP15 --> FAR
    CP15 --> SCR
    CP15 --> HCR
    CP15 --> GCSPR
```

These registers are accessed and modified via helper functions in `target/arm/helper.c` using the `ARMCPRegInfo` metadata to coordinate correct behavior and side effects. [target/arm/cpu.h:320-580](), [target/arm/tcg/translate-a64.c:86-109]()

Sources: [target/arm/helper.c](), [target/arm/cpu.h:320-580](), [target/arm/tcg/translate-a64.c:86-109]()

---

### Floating-Point and SIMD State: VFP, NEON, SVE, SME

QEMU models ARM Vector Floating Point (VFP), NEON, and the more recent Scalable Vector Extension (SVE) and Scalable Matrix Extension (SME) inside floating-point state in `CPUARMState`. Key fields include:

| Component              | Description                                    |
|------------------------|------------------------------------------------|
| `zregs[32]`            | Vector registers (128-bit lanes, scalable in SVE) |
| `pregs[17]`            | Predicate registers for SVE (including FFR)     |
| `fpsr`, `fpcr`         | Floating Point Status and Control Registers     |
| `fp_status[]`          | Multiple FP status flavors for different FP behaviors (AArch32/AArch64, half precision, streaming SVE) |
| `za_state.za[]`        | SME matrix tile storage array                    |
| `za_state.zt0`         | SME ZT0 512-bit register                         |

SVE and SME state is carefully modeled to support vector length and matrix shape selection at runtime and to emit appropriate helpers during translation. [target/arm/cpu.h:160-178](), [target/arm/tcg/translate-sme.c:125-135]()

Sources: [target/arm/cpu.h:160-178](), [target/arm/tcg/translate-sme.c]()

---

## Coprocessor Register Management

### Register Representation

ARM CPU system registers are described by the `ARMCPRegInfo` structure, which encodes all relevant information:

- Register Name and encoding (fields: cp, opc0, opc1, crn, crm, opc2).
- Architectures supported (AArch32, AArch64, or both).
- Permissions and access rights.
- Offset into `CPUARMState` where this register is stored.
- Banked offsets for secure/non-secure contexts.
- Reset/default values.
- Flags describing behavior (e.g., constant register, no raw access).
- Function pointers for read and write handlers, including raw accessors for migration and low-level snapshotting.

```mermaid
graph TB
    ARMCPRegInfo["ARMCPRegInfo<br/>(Register Definition)"]

    Name["Name: Register Name"]
    Encoding["Encoding Fields: cp, opc0, opc1, crn, crm, opc2"]
    ArchState["Architectural State: AArch32/AArch64"]
    Access["Access Permissions"]
    FieldOffset["Field Offset in CPUARMState"]
    BankOffsets["Banked Offsets (Secure/NonSecure)"]
    ResetValue["Reset Value"]
    Flags["Type Flags (e.g., ARM_CP_CONST, ARM_CP_NO_RAW)"]
    ReadFns["Read Handlers (readfn, raw_readfn)"]
    WriteFns["Write Handlers (writefn, raw_writefn)"]

    ARMCPRegInfo --> Name
    ARMCPRegInfo --> Encoding
    ARMCPRegInfo --> ArchState
    ARMCPRegInfo --> Access
    ARMCPRegInfo --> FieldOffset
    ARMCPRegInfo --> BankOffsets
    ARMCPRegInfo --> ResetValue
    ARMCPRegInfo --> Flags
    ARMCPRegInfo --> ReadFns
    ARMCPRegInfo --> WriteFns
```

Sources: [target/arm/helper.c:59-154](), [target/arm/cpregs.h]()

---

### Register Access Flow

Reading and writing system registers are handled according to:

- Direct memory access to the underlying `CPUARMState` fields for basic registers using `raw_read()` and `raw_write()` helpers which calculate the field offset. [target/arm/helper.c:64-90]()

- Complex registers or those needing side effects use callback read and write functions defined in the `ARMCPRegInfo` objects.

- `read_raw_cp_reg()` provides a unified interface to read a coprocessor register respecting constant flags and custom raw read functions. Similarly, `write_raw_cp_reg()` handles raw writes ignoring constants and dispatching to proper handlers safely. [target/arm/helper.c:100-132]()

- To maintain clean migration behavior, registers with side effects are identified by flags like `ARM_CP_NO_RAW`, and their raw handlers are used cautiously.

Sources: [target/arm/helper.c:64-132]()

---

### Initialization and Migration Synchronization

QEMU maintains coprocessor register state consistency during live migration and snapshots by keeping arrays `cpreg_indexes[]` and `cpreg_values[]` in the `ARMCPU` struct. Two key functions synchronize state between `CPUARMState` and these arrays:

- `write_cpustate_to_list()` writes the current CPU state registers into the migration list, carefully handling constants and raw access. If `kvm_sync` is true, it performs consistency checks reflecting KVM state. [target/arm/helper.c:156-200]()

- `write_list_to_cpustate()` restores CPU register state from the migration list, verifying that registers read back reflect the written values, thus detecting read-only registers and mismatches during migration. [target/arm/helper.c:202-231]()

Sources: [target/arm/helper.c:156-231]()

---

## Exception Levels and Security State

### ARM Exception Level Model

QEMU models the ARM exception levels and exceptions as defined by the architecture:

- Exception Levels: EL0 (user), EL1 (kernel), EL2 (hypervisor), EL3 (secure monitor).
- Exception codes like `EXCP_UDEF` (undefined instruction), `EXCP_SWI` (software interrupt), `EXCP_PREFETCH_ABORT`, `EXCP_DATA_ABORT`, `EXCP_IRQ`, `EXCP_FIQ`, and secure-related exceptions like `EXCP_SMC` are defined in `target/arm/cpu.h`. [target/arm/cpu.h:40-44]()

Exceptions are processed through a well-defined state machine invoking traps, mode switches, and vectoring to handlers.

Sources: [target/arm/cpu.h:40-69](), [target/arm/internals.h:43-52]()

---

### ARMv7-M Exception Model and NVIC

For ARM Cortex-M profile CPUs (v7-M), QEMU replicates the Nested Vectored Interrupt Controller (NVIC):

- NVIC maintains the status for internal and external IRQs.
- Functions like `nvic_pending_prio()` return the priority of the currently pending interrupt. [hw/intc/armv7m_nvic.c:83-89]()
- `exc_targets_secure()` decides if exceptions target Secure state in the security extension context. [hw/intc/armv7m_nvic.c:171-202]()

This allows emulation of detailed interrupt behavior for microcontroller profiles integrated into QEMU's CPU execution loop. [hw/intc/armv7m_nvic.c:31-222]()

Sources: [hw/intc/armv7m_nvic.c:31-222](), [target/arm/cpu.h:70-81]()

---

## Memory Management Unit (MMU) and Address Translation

### Page Table Walker (PTW) Context Structure

ARM's complex MMU is managed through a page table walker context struct `S1Translate` defined in `target/arm/ptw.c`. This tracks all parameters involved in address translation:

```mermaid
graph TB
    S1Translate["S1Translate"]

    in_mmu_idx["in_mmu_idx<br/>Translation Regime"]
    in_ptw_idx["in_ptw_idx<br/>Descriptor Load Context"]
    in_space["in_space<br/>Security Space"]
    in_debug["in_debug<br/>Debug Access flag"]
    in_at["in_at<br/>AT Instruction Flag"]
    in_s1_is_el0["in_s1_is_el0<br/>Stage 1 EL0 check"]
    in_prot_check["in_prot_check<br/>Permission bits"]
    out_phys["out_phys<br/>Physical Address"]
    out_host["out_host<br/>Host Address"]

    S1Translate --> in_mmu_idx
    S1Translate --> in_ptw_idx
    S1Translate --> in_space
    S1Translate --> in_debug
    S1Translate --> in_at
    S1Translate --> in_s1_is_el0
    S1Translate --> in_prot_check
    S1Translate --> out_phys
    S1Translate --> out_host
```

This struct is central to implementing the stage 1 and stage 2 translations for various ARM MMU modes, including secure/non-secure, and supports debug accesses which bypass side effects. [target/arm/ptw.c:24-92]()

Sources: [target/arm/ptw.c:24-92]()

---

### Memory Translation Flow and PAMax

- QEMU uses functions like `get_phys_addr_gpc()` to perform physical address translation incorporating ARM's Granule Protection Check, aligning with secure and non-secure translation regimes. [target/arm/ptw.c:100-104]()

- The device also determines physical address maximum size (`PAMax`) based on the `ID_AA64MMFR0.PARANGE` field read from CPU feature registers, enabling emulation of different ARM implementations with realistic address space widths. The mapping of the PARANGE field to PAMax bit sizes is implemented with arrays and functions like `round_down_to_parange_index()`. [target/arm/ptw.c:111-160]()

- Translation regime indexes for stage 1 and 2 are managed carefully, with the ability to downgrade to non-secure translation if prescribed by security bits like NSTable, ensuring faithful emulation of ARM's TrustZone. [target/arm/ptw.c:165-202]()

Sources: [target/arm/ptw.c:100-202]()

---

## Execution Backends

### TCG: Tiny Code Generator

QEMU's software dynamic translator (TCG) compiles ARM instructions into host native code. For AArch64, `target/arm/tcg/translate-a64.c` initializes and manages:

- TCG global variables mapping to CPU state like `cpu_pc` and the `cpu_X[]` registers. This aids in generating efficient TCG opcodes accessing CPU registers at known memory offsets. [target/arm/tcg/translate-a64.c:84-110]()

- Functions like `gen_a64_update_pc()` update the program counter in the translated code, respecting PC-relative addressing flags. [target/arm/tcg/translate-a64.c:197-201]()

- Translation handles special features like exclusive loads/stores via variables like `cpu_exclusive_high` for synchronization primitives.

- SVE instruction translation is specialized with helpers invoking out-of-line C functions performing vector operations on scalable register sets. [target/arm/tcg/translate-sve.c:112-215]()

Sources: [target/arm/tcg/translate-a64.c:84-201](), [target/arm/tcg/translate-sve.c:112-215]()

---

### SME and Vector Support

The Scalable Matrix Extension (SME) uses a matrix-style "ZA" tiled storage for SIMD operations:

- Translation functions compute pointers to rows or columns of the ZA matrix based on tile indices and element sizes. This is essential for implementing SME vector instructions. [target/arm/tcg/translate-sme.c]()

- Instructions for SME (such as matrix clears) are implemented with dedicated helpers invoking operations on ZA blocks. [target/arm/tcg/translate-sme.c]()

This specialized handling ensures that QEMU supports advanced ARM vector extensions including matrix operations beyond classical SIMD. [target/arm/tcg/translate-sme.c]()

Sources: [target/arm/tcg/translate-sme.c]()

---

## CPU Models and Initialization

### CPU Initialization Flow

Key functions manage the setting and getting of CPU state at runtime:

- `arm_cpu_set_pc()` updates the program counter (`pc`) according to the current mode (AArch32 or AArch64), handling flags such as Thumb mode in AArch32 where PC bit 0 encodes instruction set state. [target/arm/cpu.c:59-71]()

- `arm_cpu_get_pc()` retrieves the current `pc` in a consistent way across modes. [target/arm/cpu.c:73-83]()

- On TCG backend state restore, `arm_restore_state_to_opc()` loads CPU registers like PC and exception syndrome from saved translation block data, ensuring consistent state after translations or snapshots. [target/arm/cpu.c:104-127]()

- SVE vector length configuration is finalized in `aarch64_cpu_sve_finalize()`, which checks enabled vector lengths, applies constraints such as `sve-max-vq`, and integrates with KVM if enabled. Validation errors are reported via the QEMU error system. [target/arm/cpu64.c:71-193]()

Sources: [target/arm/cpu.c:59-127](), [target/arm/cpu64.c:71-193]()

---

## Summary

QEMU's ARM CPU emulation provides a comprehensive and modular implementation including:

- Detailed architectural state management supporting AArch32 and AArch64.
- Dynamic coprocessor register handling for sophisticated system registers.
- Exception and interrupt models including EL-based privilege levels and ARMv7-M NVIC.
- A flexible MMU with staged translation and security-aware translation contexts.
- Software dynamic translation via TCG with vector extensions and hardware acceleration integration.
- Support for advanced SIMD extensions: NEON, VFP, SVE, and SME.

---

## References

- [target/arm/cpu.h:20-770]()
- [target/arm/helper.c:59-231]()
- [target/arm/cpu.c:59-134]()
- [target/arm/ptw.c:24-212]()
- [target/arm/tcg/translate-a64.c:84-201]()
- [target/arm/tcg/translate-sve.c:112-215]()
- [target/arm/tcg/translate-sme.c]()
- [hw/intc/armv7m_nvic.c:31-222]()
- [target/arm/cpu64.c:63-193]()

---

# Page: x86 CPU Emulation

# x86 CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/core/vm-change-state-handler.c](hw/core/vm-change-state-handler.c)
- [hw/i386/kvm/meson.build](hw/i386/kvm/meson.build)
- [hw/i386/kvm/trace-events](hw/i386/kvm/trace-events)
- [hw/i386/kvm/xen-stubs.c](hw/i386/kvm/xen-stubs.c)
- [hw/i386/kvm/xen_evtchn.c](hw/i386/kvm/xen_evtchn.c)
- [hw/i386/kvm/xen_evtchn.h](hw/i386/kvm/xen_evtchn.h)
- [hw/i386/kvm/xen_gnttab.c](hw/i386/kvm/xen_gnttab.c)
- [hw/i386/kvm/xen_gnttab.h](hw/i386/kvm/xen_gnttab.h)
- [hw/i386/kvm/xen_overlay.c](hw/i386/kvm/xen_overlay.c)
- [hw/i386/kvm/xen_overlay.h](hw/i386/kvm/xen_overlay.h)
- [hw/i386/kvm/xen_primary_console.c](hw/i386/kvm/xen_primary_console.c)
- [hw/i386/kvm/xen_primary_console.h](hw/i386/kvm/xen_primary_console.h)
- [hw/i386/kvm/xen_xenstore.c](hw/i386/kvm/xen_xenstore.c)
- [hw/i386/kvm/xenstore_impl.c](hw/i386/kvm/xenstore_impl.c)
- [hw/i386/kvm/xenstore_impl.h](hw/i386/kvm/xenstore_impl.h)
- [include/system/runstate.h](include/system/runstate.h)
- [system/runstate.c](system/runstate.c)
- [target/i386/cpu.c](target/i386/cpu.c)
- [target/i386/cpu.h](target/i386/cpu.h)
- [target/i386/helper.c](target/i386/helper.c)
- [target/i386/helper.h](target/i386/helper.h)
- [target/i386/kvm/kvm.c](target/i386/kvm/kvm.c)
- [target/i386/kvm/kvm_i386.h](target/i386/kvm/kvm_i386.h)
- [target/i386/kvm/meson.build](target/i386/kvm/meson.build)
- [target/i386/kvm/tdx-quote-generator.c](target/i386/kvm/tdx-quote-generator.c)
- [target/i386/kvm/tdx-quote-generator.h](target/i386/kvm/tdx-quote-generator.h)
- [target/i386/kvm/tdx-stub.c](target/i386/kvm/tdx-stub.c)
- [target/i386/kvm/tdx.c](target/i386/kvm/tdx.c)
- [target/i386/kvm/tdx.h](target/i386/kvm/tdx.h)
- [target/i386/kvm/trace-events](target/i386/kvm/trace-events)
- [target/i386/kvm/xen-compat.h](target/i386/kvm/xen-compat.h)
- [target/i386/kvm/xen-emu.c](target/i386/kvm/xen-emu.c)
- [target/i386/kvm/xen-emu.h](target/i386/kvm/xen-emu.h)
- [target/i386/machine.c](target/i386/machine.c)
- [target/i386/ops_sse.h](target/i386/ops_sse.h)
- [target/i386/tcg/access.c](target/i386/tcg/access.c)
- [target/i386/tcg/access.h](target/i386/tcg/access.h)
- [target/i386/tcg/bpt_helper.c](target/i386/tcg/bpt_helper.c)
- [target/i386/tcg/cc_helper.c](target/i386/tcg/cc_helper.c)
- [target/i386/tcg/cc_helper_template.h.inc](target/i386/tcg/cc_helper_template.h.inc)
- [target/i386/tcg/decode-new.c.inc](target/i386/tcg/decode-new.c.inc)
- [target/i386/tcg/decode-new.h](target/i386/tcg/decode-new.h)
- [target/i386/tcg/emit.c.inc](target/i386/tcg/emit.c.inc)
- [target/i386/tcg/excp_helper.c](target/i386/tcg/excp_helper.c)
- [target/i386/tcg/fpu_helper.c](target/i386/tcg/fpu_helper.c)
- [target/i386/tcg/helper-tcg.h](target/i386/tcg/helper-tcg.h)
- [target/i386/tcg/int_helper.c](target/i386/tcg/int_helper.c)
- [target/i386/tcg/mem_helper.c](target/i386/tcg/mem_helper.c)
- [target/i386/tcg/meson.build](target/i386/tcg/meson.build)
- [target/i386/tcg/misc_helper.c](target/i386/tcg/misc_helper.c)
- [target/i386/tcg/mpx_helper.c](target/i386/tcg/mpx_helper.c)
- [target/i386/tcg/seg_helper.c](target/i386/tcg/seg_helper.c)
- [target/i386/tcg/system/bpt_helper.c](target/i386/tcg/system/bpt_helper.c)
- [target/i386/tcg/system/misc_helper.c](target/i386/tcg/system/misc_helper.c)
- [target/i386/tcg/system/seg_helper.c](target/i386/tcg/system/seg_helper.c)
- [target/i386/tcg/system/svm_helper.c](target/i386/tcg/system/svm_helper.c)
- [target/i386/tcg/tcg-cpu.c](target/i386/tcg/tcg-cpu.c)
- [target/i386/tcg/tcg-cpu.h](target/i386/tcg/tcg-cpu.h)
- [target/i386/tcg/translate.c](target/i386/tcg/translate.c)
- [target/i386/tcg/user/meson.build](target/i386/tcg/user/meson.build)
- [target/i386/tcg/user/seg_helper.c](target/i386/tcg/user/seg_helper.c)
- [tests/tcg/i386/test-avx.c](tests/tcg/i386/test-avx.c)
- [tests/tcg/i386/test-avx.py](tests/tcg/i386/test-avx.py)
- [tests/unit/test-xs-node.c](tests/unit/test-xs-node.c)

</details>



This document covers QEMU's x86 CPU emulation architecture, including CPU state management, feature detection, segmentation, control register handling, TCG-based translation, and extensive integration with KVM—including advanced confidential computing support such as Intel's TDX and Xen hypervisor emulation. It emphasizes the implementation details and data flow between components in QEMU's codebase.

For information about ARM CPU emulation, see [4.1]() and for PowerPC emulation, see [4.3](). The core execution engine and translation approach are described in [3]().

---

## Overview and Scope

QEMU's x86 CPU emulation is designed to provide a faithful and performant virtual CPU environment for Intel/AMD-compatible guests. It supports full software interpretation via TCG (Tiny Code Generator) as well as hardware-accelerated virtualization via KVM.

The emulation handles:
- CPUID enumeration and feature management exposing CPU capabilities to guest OSes.
- Model-Specific Registers (MSRs) handling with a filtering mechanism for KVM.
- Segment descriptor caching and management closely following Intel specifications.
- Control registers (`CR0`–`CR4`) and other architectural registers state management.
- Instruction translation to TCG intermediate representation in software mode.
- Extensive KVM integration, including VM type selection for SEV/TDX and Xen support.
- Confidential computing extensions including Trust Domain Extensions (TDX).
- Xen virtualization emulation overlays via KVM.

Sources: [target/i386/cpu.c:1-55](), [target/i386/cpu.h:20-50]()

---

## CPU State Architecture

At the heart of the x86 emulation lies the `CPUX86State` structure defined in `target/i386/cpu.h` that maintains full CPU architectural state. This state is encapsulated inside the `X86CPU` QOM (QEMU Object Model) class that links QEMU’s device model to the CPU emulation logic.

### CPU State Hierarchy and Code Entities

```mermaid
graph TB
    subgraph "CPU Object Model Space"
      X86CPU["X86CPU (target/i386/cpu.h)"]
      CPUX86State["CPUX86State (target/i386/cpu.h)"]
      CPUState["CPUState (include/hw/core/cpu.h)"]
    end

    subgraph "Architectural State Space"
      REGS["regs[CPU_NB_EREGS] (target/i386/cpu.h)"]
      SEGS["segs[8] SegmentCache (target/i386/cpu.h)"]
      EFLAGS["eflags (target/i386/cpu.h)"]
      CR["cr[5] Control Registers (target/i386/cpu.h)"]
      HFLAGS["hflags / hflags2 (target/i386/cpu.h)"]
      XMM["xmm_regs[CPU_NB_REGS] ZMMReg (target/i386/cpu.h)"]
      FPU["fpregs[8] FPReg (target/i386/cpu.h)"]
    end

    X86CPU --> CPUX86State
    X86CPU --> CPUState
    CPUX86State --> REGS
    CPUX86State --> SEGS
    CPUX86State --> EFLAGS
    CPUX86State --> CR
    CPUX86State --> HFLAGS
    CPUX86State --> XMM
    CPUX86State --> FPU
```

- **General Purpose Registers**: 32/64-bit registers tracked in `regs[]` (`[target/i386/cpu.h:52-94]()`).
- **Segment Registers**: Segment selector caches hold base, limit, and descriptor flags as `SegmentCache` objects in `segs[8]` (`[target/i386/cpu.h:96-105]()`).
- **Control Registers**: `CR0` through `CR4` handled in `cr[]` (`[target/i386/cpu.h:100-130]`).
- **Hidden Flags**: `hflags` and `hflags2` hold internal QEMU state such as CPL (`HF_CPL_SHIFT`), PE mode (`HF_PE_SHIFT`), and long mode active (`HF_LMA_SHIFT`) (`[target/i386/cpu.h:159-210]()`).
- **SIMD & FPU**: Full support for floating point (`fpregs`) and SIMD (`xmm_regs`) register states (`[target/i386/machine.c:43-125]()`).

Sources: [target/i386/cpu.h:20-210](), [target/i386/machine.c:43-125]()

---

## CPUID and Feature Management

QEMU emulates the `CPUID` instruction, allowing guests to query processor capabilities. This involves mapping Intel/AMD specifications and exposing features according to the emulated CPU model and host capabilities.

### CPUID Feature Data Flow

```mermaid
graph TD
    GUEST_CPUID["Guest executes CPUID"]
    CPU_GET_SUPPORTED_CPUID["x86_cpu_get_supported_cpuid (target/i386/cpu.c)"]
    FEATURE_WORDS["feature_words[] (target/i386/cpu.c)"]
    KVM_GET_SUPPORTED_CPUID["KVM_GET_SUPPORTED_CPUID ioctl (target/i386/kvm/kvm.c)"]

    GUEST_CPUID --> CPU_GET_SUPPORTED_CPUID
    CPU_GET_SUPPORTED_CPUID --> FEATURE_WORDS
    CPU_GET_SUPPORTED_CPUID -.-> KVM_GET_SUPPORTED_CPUID
```

- When the guest executes `CPUID`, `x86_cpu_get_supported_cpuid()` is invoked to query leaf and index responses (`[target/i386/cpu.c:60-63]()`).
- Feature bits map to structured feature words (`feature_words[]`) representing CPUID capability bits.
- If KVM is active, QEMU queries host capabilities via kernel ioctls and intersects them with the requested CPU model definition.

Sources: [target/i386/cpu.c:59-63](), [target/i386/cpu.h:630-676]()

---

## Cache Topology Representation and Management

Cache topology is reported to guests via CPUID leaf descriptors and cache descriptor tables. QEMU maintains legacy Intel-style cache descriptors in `cpuid2_cache_descriptors` (`[target/i386/cpu.c:79-156]()`).

### Cache Descriptor Model

```mermaid
graph TB
    CPUID2CacheDescriptor["struct CPUID2CacheDescriptorInfo (target/i386/cpu.c)"]
    CACHE_DESCRIPTORS["cpuid2_cache_descriptors[] (target/i386/cpu.c)"]

    CACHE_DESCRIPTORS --> CPUID2CacheDescriptor
```

- Each descriptor structure defines cache level, type (`CacheType`), size, line size, and associativity (`[target/i386/cpu.c:66-72]()`).

Sources: [target/i386/cpu.c:65-156]()

---

## Segmentation and Control Registers

QEMU emulates x86 segmentation including descriptor loads, caching, and segment register updates. This subsystem also manages control registers `CR0` through `CR4`.

### Segment Descriptor Loading Flow

```mermaid
graph LR
    SEGMENT_LOAD["load_segment_ra (target/i386/tcg/seg_helper.c)"]
    GDT_LDT["GDT/LDT tables in guest memory"]
    SEG_CACHE["SegmentCache struct segs[] (target/i386/cpu.h)"]

    SEGMENT_LOAD --> GDT_LDT
    SEGMENT_LOAD --> SEG_CACHE
```

- Segment load operations fetch descriptors from the GDT or LDT by guest selector using `load_segment_ra()` (`[target/i386/tcg/seg_helper.c:150-171]()`).
- Descriptor fields (base, limit, flags) are cached per segment register in `SegmentCache` (`[target/i386/cpu.h:100-110]()`).
- Helper functions `get_seg_limit()` and `get_seg_base()` decode raw descriptor entries (`[target/i386/tcg/seg_helper.c:179-193]()`).

Sources: [target/i386/tcg/seg_helper.c:150-215](), [target/i386/cpu.h:96-120]()

---

## TCG-based Instruction Translation and Emulation

QEMU uses the Tiny Code Generator (TCG) as its software backend for instruction translation when hardware acceleration is unavailable.

### Translation and Decoding Code Space

```mermaid
graph TB
    subgraph "TCG Translation Space"
      TRANSLATE["DisasContext (target/i386/tcg/translate.c)"]
      DECODE["decode-new.c.inc (target/i386/tcg/decode-new.c.inc)"]
      EMIT["emit.c.inc (target/i386/tcg/emit.c.inc)"]
      SEG_HELP["seg_helper.c (target/i386/tcg/seg_helper.c)"]
      SSE_OPS["ops_sse.h (target/i386/ops_sse.h)"]
    end

    TRANSLATE --> DECODE
    DECODE --> EMIT
    TRANSLATE --> SEG_HELP
    EMIT --> SSE_OPS
```

- Instruction decoding uses a new table-driven decoder implemented in `target/i386/tcg/decode-new.c.inc` (`[target/i386/tcg/decode-new.c.inc:1-50]()`).
- TCG opcode emission routines reside in `target/i386/tcg/emit.c.inc`, handling instructions such as `gen_lea_modrm()` (`[target/i386/tcg/emit.c.inc:67-88]()`).
- Vectorized SIMD operations and extensions are defined via macro templates in `target/i386/ops_sse.h` (`[target/i386/ops_sse.h:25-56]()`).
- State translation state is tracked in `DisasContext` (`[target/i386/tcg/translate.c:87-145]()`).

Sources: [target/i386/tcg/translate.c:87-145](), [target/i386/tcg/decode-new.c.inc:1-147](), [target/i386/tcg/emit.c.inc:67-90](), [target/i386/ops_sse.h:25-60]()

---

## MSR (Model-Specific Registers) Management with KVM Filter

QEMU intercepts MSR accesses for emulation or filtering—especially vital when running under KVM.

| Component | Description |
| --- | --- |
| `KVMMSRHandlers` struct | Associates MSR indices with `rdmsr` and `wrmsr` callback handlers (`[target/i386/kvm/kvm.c:107-111]()`). |
| `kvm_init_msrs()` | Registers MSR handlers during vCPU setup (`[target/i386/kvm/kvm.c:113-113]()`). |
| `kvm_filter_msr()` | Adds MSR ranges to KVM's filter list so QEMU can handle reads/writes in userspace (`[target/i386/kvm/kvm.c:114-115]()`). |

Sources: [target/i386/kvm/kvm.c:105-115]()

---

## KVM Backend and Accelerated Virtualization

QEMU integrates deeply with KVM to leverage hardware virtualization extensions on x86 hosts. This includes lifecycle management, CPU state synchronization, and VM capability detection.

### KVM VM Type and Features

```mermaid
graph LR
    KVM_CHECK_EXT["kvm_check_extension (target/i386/kvm/kvm.c)"]
    VM_TYPE_DECISION["vm_type_name[] (target/i386/kvm/kvm.c)"]
    VM_TYPES["KVM_X86_DEFAULT_VM<br/>KVM_X86_SEV_VM<br/>KVM_X86_TDX_VM"]

    KVM_CHECK_EXT --> VM_TYPE_DECISION
    VM_TYPE_DECISION --> VM_TYPES
```

- Support for multiple KVM VM types (`KVM_X86_DEFAULT_VM`, `KVM_X86_SEV_VM`, `KVM_X86_TDX_VM`) mapped via `vm_type_name[]` (`[target/i386/kvm/kvm.c:206-212]()`).
- VM type checks are handled by `kvm_is_vm_type_supported()` (`[target/i386/kvm/kvm.c:214-226]()`).

Sources: [target/i386/kvm/kvm.c:206-240]()

---

## Intel Trust Domain Extensions (TDX)

QEMU supports Intel TDX via KVM ioctl extensions, enabling launch and management of TDX Trust Domains.

### TDX Architecture Flow

```mermaid
graph TD
    TDX_VM_IOCTL["tdx_vm_ioctl (target/i386/kvm/tdx.c)"]
    TDX_VCPU_IOCTL["tdx_vcpu_ioctl (target/i386/kvm/tdx.c)"]
    KVM_MEMORY_ENCRYPT_OP["KVM_MEMORY_ENCRYPT_OP ioctl"]
    TDX_CAPS["get_tdx_capabilities (target/i386/kvm/tdx.c)"]
    TDX_GUEST_STATE["TdxGuest struct"]

    TDX_CAPS --> TDX_GUEST_STATE
    TDX_VM_IOCTL -- ioctl --> KVM_MEMORY_ENCRYPT_OP
    TDX_VCPU_IOCTL -- ioctl --> KVM_MEMORY_ENCRYPT_OP
```

- Capability discovery via `KVM_TDX_CAPABILITIES` is performed inside `get_tdx_capabilities()` (`[target/i386/kvm/tdx.c:133-170]()`).
- All TDX operations use `tdx_ioctl_internal()` backing `tdx_vm_ioctl()` and `tdx_vcpu_ioctl()` (`[target/i386/kvm/tdx.c:82-131]()`).
- `is_tdx_vm()` returns whether the current session is operating as a TDX trust domain (`[target/i386/kvm/tdx.c:72-75]()`).

Sources: [target/i386/kvm/tdx.c:70-170]()

---

## AMD Secure Encrypted Virtualization (SEV)

QEMU supports AMD SEV, including SNP and ES extensions, managing launch policies, certificate chains, and saving/restoring SEV-specific state.

- SEV guest state includes launch policies and cryptographic state structures.
- VMSA state transformations maintain guest CPU state consistency with SEV-ES expectations.

Sources: [target/i386/cpu.c:35-36](), [target/i386/kvm/kvm.c:206-212]()

---

## Xen Virtualization Support via KVM

QEMU can emulate Xen HVM environments on top of KVM, enabling guests expecting Xen hypervisor services to function correctly.

### Xen Emulation Components

- **Hypercall MSR**: Configured via `do_initialize_xen_caps()` which enables Xen HVM hypercall interception in the kernel (`[target/i386/kvm/xen-emu.c:134-167]()`).
- **Initialization**: `kvm_xen_init()` sets up Xen HVM configurations and enforces `kernel-irqchip=split` requirements (`[target/i386/kvm/xen-emu.c:169-211]()`).
- **Address Translation**: Guest virtual addresses are translated via `kvm_gva_to_gpa()` (`[target/i386/kvm/xen-emu.c:77-94]()`).

```mermaid
graph LR
    KVM_STATE["KVMState"]
    XEN_INIT["do_initialize_xen_caps (target/i386/kvm/xen-emu.c)"]
    KVMSEN_INIT["kvm_xen_init (target/i386/kvm/xen-emu.c)"]
    HYPERCALL_MSR["Hypercall MSR configuration"]

    KVM_STATE --> KVMSEN_INIT
    KVMSEN_INIT --> XEN_INIT
    XEN_INIT --> HYPERCALL_MSR
```

Sources: [target/i386/kvm/xen-emu.c:77-211]()

---

**Sources**  
- [target/i386/cpu.c:1-156]()  
- [target/i386/cpu.h:20-210](), [target/i386/cpu.h:630-676]()  
- [target/i386/tcg/decode-new.c.inc:1-50]()  
- [target/i386/tcg/emit.c.inc:67-90]()  
- [target/i386/tcg/seg_helper.c:150-215]()  
- [target/i386/ops_sse.h:25-60]()  
- [target/i386/kvm/kvm.c:105-130](), [target/i386/kvm/kvm.c:206-240]()  
- [target/i386/kvm/tdx.c:70-170]()  
- [target/i386/kvm/xen-emu.c:77-211]()  
- [target/i386/machine.c:43-125]()

---

# Page: PowerPC CPU Emulation

# PowerPC CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ppc/spapr_vhyp_mmu.c](hw/ppc/spapr_vhyp_mmu.c)
- [linux-user/ppc/elfload.c](linux-user/ppc/elfload.c)
- [linux-user/ppc/target_elf.h](linux-user/ppc/target_elf.h)
- [target/ppc/compat.c](target/ppc/compat.c)
- [target/ppc/cpu-models.c](target/ppc/cpu-models.c)
- [target/ppc/cpu-models.h](target/ppc/cpu-models.h)
- [target/ppc/cpu-qom.h](target/ppc/cpu-qom.h)
- [target/ppc/cpu.h](target/ppc/cpu.h)
- [target/ppc/cpu_init.c](target/ppc/cpu_init.c)
- [target/ppc/cpu_init.h](target/ppc/cpu_init.h)
- [target/ppc/dfp_helper.c](target/ppc/dfp_helper.c)
- [target/ppc/excp_helper.c](target/ppc/excp_helper.c)
- [target/ppc/fpu_helper.c](target/ppc/fpu_helper.c)
- [target/ppc/helper.h](target/ppc/helper.h)
- [target/ppc/helper_regs.c](target/ppc/helper_regs.c)
- [target/ppc/insn32.decode](target/ppc/insn32.decode)
- [target/ppc/insn64.decode](target/ppc/insn64.decode)
- [target/ppc/int_helper.c](target/ppc/int_helper.c)
- [target/ppc/internal.h](target/ppc/internal.h)
- [target/ppc/machine.c](target/ppc/machine.c)
- [target/ppc/mem_helper.c](target/ppc/mem_helper.c)
- [target/ppc/meson.build](target/ppc/meson.build)
- [target/ppc/misc_helper.c](target/ppc/misc_helper.c)
- [target/ppc/mmu-book3s-v3.c](target/ppc/mmu-book3s-v3.c)
- [target/ppc/mmu-book3s-v3.h](target/ppc/mmu-book3s-v3.h)
- [target/ppc/mmu-hash32.c](target/ppc/mmu-hash32.c)
- [target/ppc/mmu-hash32.h](target/ppc/mmu-hash32.h)
- [target/ppc/mmu-hash64.c](target/ppc/mmu-hash64.c)
- [target/ppc/mmu-hash64.h](target/ppc/mmu-hash64.h)
- [target/ppc/mmu-radix64.c](target/ppc/mmu-radix64.c)
- [target/ppc/mmu-radix64.h](target/ppc/mmu-radix64.h)
- [target/ppc/mmu_common.c](target/ppc/mmu_common.c)
- [target/ppc/mmu_helper.c](target/ppc/mmu_helper.c)
- [target/ppc/power8-pmu-regs.c.inc](target/ppc/power8-pmu-regs.c.inc)
- [target/ppc/power8-pmu.c](target/ppc/power8-pmu.c)
- [target/ppc/power8-pmu.h](target/ppc/power8-pmu.h)
- [target/ppc/spr_common.h](target/ppc/spr_common.h)
- [target/ppc/tcg-excp_helper.c](target/ppc/tcg-excp_helper.c)
- [target/ppc/translate.c](target/ppc/translate.c)
- [target/ppc/translate/bhrb-impl.c.inc](target/ppc/translate/bhrb-impl.c.inc)
- [target/ppc/translate/branch-impl.c.inc](target/ppc/translate/branch-impl.c.inc)
- [target/ppc/translate/dfp-impl.c.inc](target/ppc/translate/dfp-impl.c.inc)
- [target/ppc/translate/fixedpoint-impl.c.inc](target/ppc/translate/fixedpoint-impl.c.inc)
- [target/ppc/translate/fp-impl.c.inc](target/ppc/translate/fp-impl.c.inc)
- [target/ppc/translate/fp-ops.c.inc](target/ppc/translate/fp-ops.c.inc)
- [target/ppc/translate/processor-ctrl-impl.c.inc](target/ppc/translate/processor-ctrl-impl.c.inc)
- [target/ppc/translate/spe-impl.c.inc](target/ppc/translate/spe-impl.c.inc)
- [target/ppc/translate/storage-ctrl-impl.c.inc](target/ppc/translate/storage-ctrl-impl.c.inc)
- [target/ppc/translate/vmx-impl.c.inc](target/ppc/translate/vmx-impl.c.inc)
- [target/ppc/translate/vmx-ops.c.inc](target/ppc/translate/vmx-ops.c.inc)
- [target/ppc/translate/vsx-impl.c.inc](target/ppc/translate/vsx-impl.c.inc)
- [target/ppc/translate/vsx-ops.c.inc](target/ppc/translate/vsx-ops.c.inc)

</details>



This document covers QEMU's PowerPC CPU emulation implementation, including instruction translation (`target/ppc/translate.c`), MMU models (`target/ppc/mmu_common.c`, `target/ppc/mmu_helper.c`), special purpose registers (SPRs), virtual hypervisor interfaces, and KVM integration. The emulation supports a wide range of CPU models, from embedded processors (like the 40x and 6xx families) to high-end server-class POWER processors featuring Altivec/VMX, VSX vector extensions, and advanced virtualization capabilities.

---

## Architecture Overview

QEMU's PowerPC CPU emulation integrates instruction decoding, TCG translation, register and SPR management, MMU emulation, exception handling, and platform/hypervisor callbacks. 

The following diagram bridges natural language functional blocks to concrete code entities in the QEMU codebase.

### Diagram: Architecture-to-Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        GUEST["Guest Instructions"]
        DECODER["Instruction Decoder"]
        TRANSLATION["Translation Engine"]
        CPU_STATE_MGR["CPU State & Registers"]
        MMU_SUBSYS["MMU & Translation"]
        EXCP_SUBSYS["Exception Handling"]
    end
    
    subgraph "Code Entity Space"
        DECODE_FILE["target/ppc/insn32.decode"]
        TRANS_FILE["target/ppc/translate.c"]
        VMX_IMPL["target/ppc/translate/vmx-impl.c.inc"]
        VSX_IMPL["target/ppc/translate/vsx-impl.c.inc"]
        CPU_STRUCT["CPUPPCState in target/ppc/cpu.h"]
        INIT_FUNC["ppc_translate_init()"]
        MMU_COMMON["target/ppc/mmu_common.c"]
        MMU_HELPER["target/ppc/mmu_helper.c"]
        EXCP_HELPER["target/ppc/excp_helper.c"]
    end
    
    GUEST --> DECODE_FILE
    DECODER --> DECODE_FILE
    TRANSLATION --> TRANS_FILE
    TRANSLATION --> VMX_IMPL
    TRANSLATION --> VSX_IMPL
    CPU_STATE_MGR --> CPU_STRUCT
    CPU_STATE_MGR --> INIT_FUNC
    MMU_SUBSYS --> MMU_COMMON
    MMU_SUBSYS --> MMU_HELPER
    EXCP_SUBSYS --> EXCP_HELPER
```

Sources: [target/ppc/translate.c:1-166](), [target/ppc/cpu.h:1-100](), [target/ppc/insn32.decode:1-50](), [target/ppc/mmu_common.c:1-40]()

---

## CPU State Management

The core CPU state is represented by the `CPUPPCState` structure defined in `target/ppc/cpu.h` [target/ppc/cpu.h:1-30](). This structure maintains General Purpose Registers (`gpr[32]`), Floating Point / Vector-Scalar Registers (`vsr[64]`), Altivec registers (`avr[32]`), condition register fields (`crf[8]`), instruction pointers (`nip`), Machine State Registers (`msr`), and the array of Special Purpose Registers (`spr[1024]`).

Registers are initialized and bound to TCG global variables during translation initialization in `ppc_translate_init()` [target/ppc/translate.c:84-166](). For instance, condition register fields are initialized via `tcg_global_mem_new_i32()` [target/ppc/translate.c:95-99](), GPRs via `tcg_global_mem_new()` [target/ppc/translate.c:103-112](), and program pointers like `cpu_nip` and `cpu_msr` [target/ppc/translate.c:114-118]().

Special Purpose Registers (SPRs) are registered via implementation-specific functions such as `register_7xx_sprs()` and `register_745_sprs()` in `target/ppc/cpu_init.c`, using `spr_register()` to bind read and write access callbacks [target/ppc/cpu_init.c:70-104]().

Sources: [target/ppc/cpu.h:1-50](), [target/ppc/translate.c:84-166](), [target/ppc/cpu_init.c:70-140]()

---

## Instruction Translation Pipeline

PowerPC instructions are translated from guest machine code into TCG intermediate representation. The translation context is maintained through the `DisasContext` struct defined in `target/ppc/translate.c` [target/ppc/translate.c:169-196]().

### Diagram: Instruction Translation Flow

```mermaid
graph TB
    subgraph "Translation Pipeline Flow"
        FETCH["Instruction Fetch"]
        DECODE["Decoder Pattern Matching<br/>`insn32.decode`"]
        CONTEXT["`DisasContext` Setup<br/>`translate.c`"]
        TRANS["Translator Functions<br/>`trans_*()` / `gen_*()`"]
        VMX_VSX["Vector / VSX Translation<br/>`vmx-impl.c.inc`, `vsx-impl.c.inc`"]
        TCG_GEN["TCG Opcode Generation<br/>`tcg_gen_*()`"]
    end
    
    FETCH --> DECODE
    DECODE --> CONTEXT
    CONTEXT --> TRANS
    TRANS --> VMX_VSX
    TRANS --> TCG_GEN
    VMX_VSX --> TCG_GEN
```

Instruction formats and bitfield extractions are declared declaratively in `target/ppc/insn32.decode` [target/ppc/insn32.decode:20-183](). Vector memory instructions like `LVX` are handled by translator functions such as `trans_LVX()` in `target/ppc/translate/vmx-impl.c.inc` [target/ppc/translate/vmx-impl.c.inc:37-51](), which calculate effective addresses using `do_ea_calc()` and emit 128-bit TCG load/store operations. Similarly, VSX scalar loads like `LXSDX` are processed through `do_lxs()` in `target/ppc/translate/vsx-impl.c.inc` [target/ppc/translate/vsx-impl.c.inc:37-52]().

Sources: [target/ppc/translate.c:169-200](), [target/ppc/insn32.decode:20-183](), [target/ppc/translate/vmx-impl.c.inc:37-75](), [target/ppc/translate/vsx-impl.c.inc:37-55]()

---

## Exception Handling

PowerPC exception management maps hardware and software traps to architectural exception vectors defined in `target/ppc/cpu.h` [target/ppc/cpu.h:67-126](). The helper module `target/ppc/excp_helper.c` implements runtime exception dispatch, logging, and state saving.

The function `powerpc_excp_name()` maps exception identifiers (such as `POWERPC_EXCP_CRITICAL`, `POWERPC_EXCP_MCHECK`, `POWERPC_EXCP_DSI`, `POWERPC_EXCP_ISI`, and `POWERPC_EXCP_SYSCALL`) to descriptive strings for logging [target/ppc/excp_helper.c:38-108](). System calls and hypercalls are logged via helper utilities like `dump_syscall()` and `dump_hcall()` [target/ppc/excp_helper.c:112-137]().

Sources: [target/ppc/cpu.h:67-126](), [target/ppc/excp_helper.c:38-108]()

---

## Memory Management Unit (MMU) Emulation

PowerPC MMU emulation supports hash page tables (32-bit and 64-bit Book3S), radix page tables, and software-managed TLBs (such as 40x and BookE).

### MMU Implementation Functions

- **SDR1 / Segment Management**: `ppc_store_sdr1()` validates and stores the Storage Description Register 1 (SDR1) values for hash table bases and sizes [target/ppc/mmu_common.c:40-79]().
- **Software TLB Checking**: `ppc6xx_tlb_check()` iterates through TLB ways for 6xx implementations, verifying effective address tags (`EPN`), valid bits, page table entry matches (`ptem`), and access permissions (`ppc_hash32_prot`) [target/ppc/mmu_common.c:103-180]().
- **BAT Management**: Block Address Translation (BAT) registers are managed via `store_ibatu()` and related helper functions in `target/ppc/mmu_helper.c`, triggering selective TLB invalidations (`do_invalidate_BAT`) when configuration bits change [target/ppc/mmu_helper.c:182-201]().

Sources: [target/ppc/mmu_common.c:40-183](), [target/ppc/mmu_helper.c:112-201]()

---

## Specialized Instruction Sets and Extensions

PowerPC emulation includes extensive support for floating-point, integer, vector (Altivec/VMX), and VSX extensions.

### Helper Functions and Implementation Files

- **Floating-Point and Conversion Helpers**: `target/ppc/fpu_helper.c` implements IEEE 754 operations, status register updates (`fpscr`), and conversions such as `todouble()` and `tosingle()` [target/ppc/fpu_helper.c:63-131](). FPRF (Floating-Point Result Flags) computation is generated via the `COMPUTE_FPRF` macro [target/ppc/fpu_helper.c:143-169]().
- **Integer and Vector Helpers**: `target/ppc/int_helper.c` provides fixed-point arithmetic helpers like `DIVWE`, `DIVWEU`, `DIVDE`, `DIVDEU` [target/ppc/int_helper.c:47-145](), bit manipulation (`CMPB`, `BPERMD`), and cryptographic/random number helpers (`DARN32`, `DARN64`) [target/ppc/int_helper.c:175-236]().
- **Helper Declarations**: All execution helpers are declared in `target/ppc/helper.h` using `DEF_HELPER` macros [target/ppc/helper.h:1-169]().

Sources: [target/ppc/fpu_helper.c:1-190](), [target/ppc/int_helper.c:47-260](), [target/ppc/helper.h:1-169]()

---

## Virtual Hypervisor Interfaces and KVM Integration

PowerPC virtualization models (such as sPAPR pSeries platforms) utilize virtual hypervisor interfaces to handle hypercalls (H-calls), RTAS routines, and dynamic resource reconfiguration. 

When running with KVM acceleration (`CONFIG_KVM`), QEMU synchronizes CPU state, special purpose registers, and segment tables with the host kernel via KVM ioctls and architecture-specific helper functions in `target/ppc/kvm.c`. When KVM is disabled or unsupported, execution falls back entirely to QEMU's TCG engine and software MMU translation helpers.

Sources: [target/ppc/translate.c:1-45](), [target/ppc/mmu_common.c:20-45]()

---

# Page: Other Architecture Emulation

# Other Architecture Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/cpu-exec-common.c](accel/tcg/cpu-exec-common.c)
- [hw/hexagon/hexagon_tlb.c](hw/hexagon/hexagon_tlb.c)
- [hw/intc/s390_flic.c](hw/intc/s390_flic.c)
- [hw/intc/s390_flic_kvm.c](hw/intc/s390_flic_kvm.c)
- [hw/microblaze/boot.c](hw/microblaze/boot.c)
- [hw/microblaze/petalogix_ml605_mmu.c](hw/microblaze/petalogix_ml605_mmu.c)
- [hw/microblaze/petalogix_s3adsp1800_mmu.c](hw/microblaze/petalogix_s3adsp1800_mmu.c)
- [hw/microblaze/xlnx-zynqmp-pmu.c](hw/microblaze/xlnx-zynqmp-pmu.c)
- [hw/riscv/boston-aia.c](hw/riscv/boston-aia.c)
- [hw/riscv/microblaze-v-generic.c](hw/riscv/microblaze-v-generic.c)
- [hw/riscv/riscv_hart.c](hw/riscv/riscv_hart.c)
- [hw/xtensa/pic_cpu.c](hw/xtensa/pic_cpu.c)
- [hw/xtensa/sim.c](hw/xtensa/sim.c)
- [hw/xtensa/xtensa_memory.c](hw/xtensa/xtensa_memory.c)
- [hw/xtensa/xtensa_memory.h](hw/xtensa/xtensa_memory.h)
- [hw/xtensa/xtfpga.c](hw/xtensa/xtfpga.c)
- [include/exec/helper-gen-common.h](include/exec/helper-gen-common.h)
- [include/exec/helper-gen.h.inc](include/exec/helper-gen.h.inc)
- [include/exec/helper-head.h.inc](include/exec/helper-head.h.inc)
- [include/exec/helper-info.c.inc](include/exec/helper-info.c.inc)
- [include/exec/helper-proto-common.h](include/exec/helper-proto-common.h)
- [include/exec/helper-proto.h.inc](include/exec/helper-proto.h.inc)
- [include/gdbstub/helpers.h](include/gdbstub/helpers.h)
- [include/hw/acpi/erst.h](include/hw/acpi/erst.h)
- [include/hw/char/xilinx_uartlite.h](include/hw/char/xilinx_uartlite.h)
- [include/hw/hexagon/hexagon_tlb.h](include/hw/hexagon/hexagon_tlb.h)
- [include/hw/riscv/riscv_hart.h](include/hw/riscv/riscv_hart.h)
- [include/hw/s390x/s390_flic.h](include/hw/s390x/s390_flic.h)
- [linux-user/riscv/target_cpu.h](linux-user/riscv/target_cpu.h)
- [target/alpha/clk_helper.c](target/alpha/clk_helper.c)
- [target/alpha/cpu.c](target/alpha/cpu.c)
- [target/alpha/cpu.h](target/alpha/cpu.h)
- [target/alpha/fpu_helper.c](target/alpha/fpu_helper.c)
- [target/alpha/helper.c](target/alpha/helper.c)
- [target/alpha/helper.h](target/alpha/helper.h)
- [target/alpha/int_helper.c](target/alpha/int_helper.c)
- [target/alpha/machine.c](target/alpha/machine.c)
- [target/alpha/mem_helper.c](target/alpha/mem_helper.c)
- [target/alpha/meson.build](target/alpha/meson.build)
- [target/alpha/sys_helper.c](target/alpha/sys_helper.c)
- [target/alpha/translate.c](target/alpha/translate.c)
- [target/alpha/vax_helper.c](target/alpha/vax_helper.c)
- [target/avr/cpu.c](target/avr/cpu.c)
- [target/avr/cpu.h](target/avr/cpu.h)
- [target/avr/gdbstub.c](target/avr/gdbstub.c)
- [target/avr/helper.c](target/avr/helper.c)
- [target/avr/helper.h](target/avr/helper.h)
- [target/avr/insn.decode](target/avr/insn.decode)
- [target/avr/machine.c](target/avr/machine.c)
- [target/avr/meson.build](target/avr/meson.build)
- [target/avr/translate.c](target/avr/translate.c)
- [target/hexagon/README](target/hexagon/README)
- [target/hexagon/cpu.c](target/hexagon/cpu.c)
- [target/hexagon/cpu.h](target/hexagon/cpu.h)
- [target/hexagon/cpu_helper.c](target/hexagon/cpu_helper.c)
- [target/hexagon/cpu_helper.h](target/hexagon/cpu_helper.h)
- [target/hexagon/gdbstub.c](target/hexagon/gdbstub.c)
- [target/hexagon/gen_analyze_funcs.py](target/hexagon/gen_analyze_funcs.py)
- [target/hexagon/gen_helper_funcs.py](target/hexagon/gen_helper_funcs.py)
- [target/hexagon/gen_helper_protos.py](target/hexagon/gen_helper_protos.py)
- [target/hexagon/gen_idef_parser_funcs.py](target/hexagon/gen_idef_parser_funcs.py)
- [target/hexagon/gen_op_attribs.py](target/hexagon/gen_op_attribs.py)
- [target/hexagon/gen_opcodes_def.py](target/hexagon/gen_opcodes_def.py)
- [target/hexagon/gen_printinsn.py](target/hexagon/gen_printinsn.py)
- [target/hexagon/gen_tcg.h](target/hexagon/gen_tcg.h)
- [target/hexagon/gen_tcg_funcs.py](target/hexagon/gen_tcg_funcs.py)
- [target/hexagon/gen_tcg_sys.h](target/hexagon/gen_tcg_sys.h)
- [target/hexagon/genptr.c](target/hexagon/genptr.c)
- [target/hexagon/genptr.h](target/hexagon/genptr.h)
- [target/hexagon/helper.h](target/hexagon/helper.h)
- [target/hexagon/hex_common.py](target/hexagon/hex_common.py)
- [target/hexagon/hex_interrupts.c](target/hexagon/hex_interrupts.c)
- [target/hexagon/hex_mmu.c](target/hexagon/hex_mmu.c)
- [target/hexagon/hex_mmu.h](target/hexagon/hex_mmu.h)
- [target/hexagon/hexswi.c](target/hexagon/hexswi.c)
- [target/hexagon/idef-parser/README.rst](target/hexagon/idef-parser/README.rst)
- [target/hexagon/idef-parser/idef-parser.h](target/hexagon/idef-parser/idef-parser.h)
- [target/hexagon/idef-parser/idef-parser.lex](target/hexagon/idef-parser/idef-parser.lex)
- [target/hexagon/idef-parser/idef-parser.y](target/hexagon/idef-parser/idef-parser.y)
- [target/hexagon/idef-parser/macros.h.inc](target/hexagon/idef-parser/macros.h.inc)
- [target/hexagon/idef-parser/parser-helpers.c](target/hexagon/idef-parser/parser-helpers.c)
- [target/hexagon/idef-parser/parser-helpers.h](target/hexagon/idef-parser/parser-helpers.h)
- [target/hexagon/internal.h](target/hexagon/internal.h)
- [target/hexagon/machine.c](target/hexagon/machine.c)
- [target/hexagon/macros.h](target/hexagon/macros.h)
- [target/hexagon/meson.build](target/hexagon/meson.build)
- [target/hexagon/op_helper.c](target/hexagon/op_helper.c)
- [target/hexagon/op_helper.h](target/hexagon/op_helper.h)
- [target/hexagon/reg_fields_def.h.inc](target/hexagon/reg_fields_def.h.inc)
- [target/hexagon/sys_macros.h](target/hexagon/sys_macros.h)
- [target/hexagon/translate.c](target/hexagon/translate.c)
- [target/hexagon/translate.h](target/hexagon/translate.h)
- [target/hppa/cpu.c](target/hppa/cpu.c)
- [target/hppa/cpu.h](target/hppa/cpu.h)
- [target/hppa/gdbstub.c](target/hppa/gdbstub.c)
- [target/hppa/helper.c](target/hppa/helper.c)
- [target/hppa/helper.h](target/hppa/helper.h)
- [target/hppa/insns.decode](target/hppa/insns.decode)
- [target/hppa/int_helper.c](target/hppa/int_helper.c)
- [target/hppa/machine.c](target/hppa/machine.c)
- [target/hppa/mem_helper.c](target/hppa/mem_helper.c)
- [target/hppa/meson.build](target/hppa/meson.build)
- [target/hppa/op_helper.c](target/hppa/op_helper.c)
- [target/hppa/sys_helper.c](target/hppa/sys_helper.c)
- [target/hppa/trace-events](target/hppa/trace-events)
- [target/hppa/translate.c](target/hppa/translate.c)
- [target/loongarch/cpu-csr.h](target/loongarch/cpu-csr.h)
- [target/loongarch/cpu-mmu.h](target/loongarch/cpu-mmu.h)
- [target/loongarch/cpu.c](target/loongarch/cpu.c)
- [target/loongarch/cpu.h](target/loongarch/cpu.h)
- [target/loongarch/cpu_helper.c](target/loongarch/cpu_helper.c)
- [target/loongarch/csr.c](target/loongarch/csr.c)
- [target/loongarch/csr.h](target/loongarch/csr.h)
- [target/loongarch/disas.c](target/loongarch/disas.c)
- [target/loongarch/helper.h](target/loongarch/helper.h)
- [target/loongarch/insns.decode](target/loongarch/insns.decode)
- [target/loongarch/internals.h](target/loongarch/internals.h)
- [target/loongarch/kvm/kvm.c](target/loongarch/kvm/kvm.c)
- [target/loongarch/kvm/kvm_loongarch.h](target/loongarch/kvm/kvm_loongarch.h)
- [target/loongarch/machine.c](target/loongarch/machine.c)
- [target/loongarch/meson.build](target/loongarch/meson.build)
- [target/loongarch/tcg/csr_helper.c](target/loongarch/tcg/csr_helper.c)
- [target/loongarch/tcg/fpu_helper.c](target/loongarch/tcg/fpu_helper.c)
- [target/loongarch/tcg/helper.h](target/loongarch/tcg/helper.h)
- [target/loongarch/tcg/insn_trans/trans_arith.c.inc](target/loongarch/tcg/insn_trans/trans_arith.c.inc)
- [target/loongarch/tcg/insn_trans/trans_atomic.c.inc](target/loongarch/tcg/insn_trans/trans_atomic.c.inc)
- [target/loongarch/tcg/insn_trans/trans_bit.c.inc](target/loongarch/tcg/insn_trans/trans_bit.c.inc)
- [target/loongarch/tcg/insn_trans/trans_branch.c.inc](target/loongarch/tcg/insn_trans/trans_branch.c.inc)
- [target/loongarch/tcg/insn_trans/trans_extra.c.inc](target/loongarch/tcg/insn_trans/trans_extra.c.inc)
- [target/loongarch/tcg/insn_trans/trans_farith.c.inc](target/loongarch/tcg/insn_trans/trans_farith.c.inc)
- [target/loongarch/tcg/insn_trans/trans_fcmp.c.inc](target/loongarch/tcg/insn_trans/trans_fcmp.c.inc)
- [target/loongarch/tcg/insn_trans/trans_fcnv.c.inc](target/loongarch/tcg/insn_trans/trans_fcnv.c.inc)
- [target/loongarch/tcg/insn_trans/trans_fmemory.c.inc](target/loongarch/tcg/insn_trans/trans_fmemory.c.inc)
- [target/loongarch/tcg/insn_trans/trans_memory.c.inc](target/loongarch/tcg/insn_trans/trans_memory.c.inc)
- [target/loongarch/tcg/insn_trans/trans_privileged.c.inc](target/loongarch/tcg/insn_trans/trans_privileged.c.inc)
- [target/loongarch/tcg/insn_trans/trans_shift.c.inc](target/loongarch/tcg/insn_trans/trans_shift.c.inc)
- [target/loongarch/tcg/insn_trans/trans_vec.c.inc](target/loongarch/tcg/insn_trans/trans_vec.c.inc)
- [target/loongarch/tcg/iocsr_helper.c](target/loongarch/tcg/iocsr_helper.c)
- [target/loongarch/tcg/meson.build](target/loongarch/tcg/meson.build)
- [target/loongarch/tcg/op_helper.c](target/loongarch/tcg/op_helper.c)
- [target/loongarch/tcg/tcg_cpu.c](target/loongarch/tcg/tcg_cpu.c)
- [target/loongarch/tcg/tcg_loongarch.h](target/loongarch/tcg/tcg_loongarch.h)
- [target/loongarch/tcg/timer.c](target/loongarch/tcg/timer.c)
- [target/loongarch/tcg/tlb_helper.c](target/loongarch/tcg/tlb_helper.c)
- [target/loongarch/tcg/translate.c](target/loongarch/tcg/translate.c)
- [target/loongarch/tcg/vec_helper.c](target/loongarch/tcg/vec_helper.c)
- [target/loongarch/trace-events](target/loongarch/trace-events)
- [target/loongarch/trace.h](target/loongarch/trace.h)
- [target/loongarch/translate.h](target/loongarch/translate.h)
- [target/m68k/cpu.c](target/m68k/cpu.c)
- [target/m68k/cpu.h](target/m68k/cpu.h)
- [target/m68k/fpu_helper.c](target/m68k/fpu_helper.c)
- [target/m68k/gdbstub.c](target/m68k/gdbstub.c)
- [target/m68k/helper.c](target/m68k/helper.c)
- [target/m68k/helper.h](target/m68k/helper.h)
- [target/m68k/op_helper.c](target/m68k/op_helper.c)
- [target/m68k/softfloat.c](target/m68k/softfloat.c)
- [target/m68k/softfloat.h](target/m68k/softfloat.h)
- [target/m68k/softfloat_fpsp_tables.h](target/m68k/softfloat_fpsp_tables.h)
- [target/m68k/translate.c](target/m68k/translate.c)
- [target/microblaze/cpu.c](target/microblaze/cpu.c)
- [target/microblaze/cpu.h](target/microblaze/cpu.h)
- [target/microblaze/gdbstub.c](target/microblaze/gdbstub.c)
- [target/microblaze/helper.c](target/microblaze/helper.c)
- [target/microblaze/helper.h](target/microblaze/helper.h)
- [target/microblaze/insns.decode](target/microblaze/insns.decode)
- [target/microblaze/machine.c](target/microblaze/machine.c)
- [target/microblaze/meson.build](target/microblaze/meson.build)
- [target/microblaze/mmu.c](target/microblaze/mmu.c)
- [target/microblaze/mmu.h](target/microblaze/mmu.h)
- [target/microblaze/op_helper.c](target/microblaze/op_helper.c)
- [target/microblaze/translate.c](target/microblaze/translate.c)
- [target/mips/cpu-defs.c.inc](target/mips/cpu-defs.c.inc)
- [target/mips/cpu.c](target/mips/cpu.c)
- [target/mips/cpu.h](target/mips/cpu.h)
- [target/mips/helper.h](target/mips/helper.h)
- [target/mips/internal.h](target/mips/internal.h)
- [target/mips/meson.build](target/mips/meson.build)
- [target/mips/mips-defs.h](target/mips/mips-defs.h)
- [target/mips/tcg/dsp_helper.c](target/mips/tcg/dsp_helper.c)
- [target/mips/tcg/exception.c](target/mips/tcg/exception.c)
- [target/mips/tcg/fpu_helper.c](target/mips/tcg/fpu_helper.c)
- [target/mips/tcg/godson2.decode](target/mips/tcg/godson2.decode)
- [target/mips/tcg/lcsr_translate.c](target/mips/tcg/lcsr_translate.c)
- [target/mips/tcg/ldst_helper.c](target/mips/tcg/ldst_helper.c)
- [target/mips/tcg/lmmi_helper.c](target/mips/tcg/lmmi_helper.c)
- [target/mips/tcg/loong-ext.decode](target/mips/tcg/loong-ext.decode)
- [target/mips/tcg/loong_translate.c](target/mips/tcg/loong_translate.c)
- [target/mips/tcg/meson.build](target/mips/tcg/meson.build)
- [target/mips/tcg/micromips_translate.c.inc](target/mips/tcg/micromips_translate.c.inc)
- [target/mips/tcg/mips16e_translate.c.inc](target/mips/tcg/mips16e_translate.c.inc)
- [target/mips/tcg/msa.decode](target/mips/tcg/msa.decode)
- [target/mips/tcg/msa_helper.c](target/mips/tcg/msa_helper.c)
- [target/mips/tcg/msa_translate.c](target/mips/tcg/msa_translate.c)
- [target/mips/tcg/mxu_translate.c](target/mips/tcg/mxu_translate.c)
- [target/mips/tcg/nanomips_translate.c.inc](target/mips/tcg/nanomips_translate.c.inc)
- [target/mips/tcg/octeon.decode](target/mips/tcg/octeon.decode)
- [target/mips/tcg/octeon_crypto.c](target/mips/tcg/octeon_crypto.c)
- [target/mips/tcg/octeon_translate.c](target/mips/tcg/octeon_translate.c)
- [target/mips/tcg/op_helper.c](target/mips/tcg/op_helper.c)
- [target/mips/tcg/rel6.decode](target/mips/tcg/rel6.decode)
- [target/mips/tcg/rel6_translate.c](target/mips/tcg/rel6_translate.c)
- [target/mips/tcg/system/cp0_helper.c](target/mips/tcg/system/cp0_helper.c)
- [target/mips/tcg/system/lcsr_helper.c](target/mips/tcg/system/lcsr_helper.c)
- [target/mips/tcg/system/special_helper.c](target/mips/tcg/system/special_helper.c)
- [target/mips/tcg/system/tlb_helper.c](target/mips/tcg/system/tlb_helper.c)
- [target/mips/tcg/tcg-internal.h](target/mips/tcg/tcg-internal.h)
- [target/mips/tcg/translate.c](target/mips/tcg/translate.c)
- [target/mips/tcg/translate.h](target/mips/tcg/translate.h)
- [target/mips/tcg/translate_addr_const.c](target/mips/tcg/translate_addr_const.c)
- [target/mips/tcg/tx79.decode](target/mips/tcg/tx79.decode)
- [target/mips/tcg/tx79_translate.c](target/mips/tcg/tx79_translate.c)
- [target/mips/tcg/vr54xx.decode](target/mips/tcg/vr54xx.decode)
- [target/mips/tcg/vr54xx_helper.c](target/mips/tcg/vr54xx_helper.c)
- [target/mips/tcg/vr54xx_translate.c](target/mips/tcg/vr54xx_translate.c)
- [target/riscv/cpu-qom.h](target/riscv/cpu-qom.h)
- [target/riscv/cpu.c](target/riscv/cpu.c)
- [target/riscv/cpu.h](target/riscv/cpu.h)
- [target/riscv/cpu_bits.h](target/riscv/cpu_bits.h)
- [target/riscv/cpu_cfg.h](target/riscv/cpu_cfg.h)
- [target/riscv/cpu_cfg_fields.h.inc](target/riscv/cpu_cfg_fields.h.inc)
- [target/riscv/cpu_vendorid.h](target/riscv/cpu_vendorid.h)
- [target/riscv/gdbstub.c](target/riscv/gdbstub.c)
- [target/riscv/helper.h](target/riscv/helper.h)
- [target/riscv/insn32.decode](target/riscv/insn32.decode)
- [target/riscv/kvm/kvm-cpu.c](target/riscv/kvm/kvm-cpu.c)
- [target/riscv/kvm/kvm-stub.c](target/riscv/kvm/kvm-stub.c)
- [target/riscv/kvm/kvm_riscv.h](target/riscv/kvm/kvm_riscv.h)
- [target/riscv/kvm/meson.build](target/riscv/kvm/meson.build)
- [target/riscv/machine.c](target/riscv/machine.c)
- [target/riscv/meson.build](target/riscv/meson.build)
- [target/riscv/tcg/bitmanip_helper.c](target/riscv/tcg/bitmanip_helper.c)
- [target/riscv/tcg/crypto_helper.c](target/riscv/tcg/crypto_helper.c)
- [target/riscv/tcg/debug.c](target/riscv/tcg/debug.c)
- [target/riscv/tcg/debug.h](target/riscv/tcg/debug.h)
- [target/riscv/tcg/fpu_helper.c](target/riscv/tcg/fpu_helper.c)
- [target/riscv/tcg/insn_trans/trans_privileged.c.inc](target/riscv/tcg/insn_trans/trans_privileged.c.inc)
- [target/riscv/tcg/insn_trans/trans_rva.c.inc](target/riscv/tcg/insn_trans/trans_rva.c.inc)
- [target/riscv/tcg/insn_trans/trans_rvb.c.inc](target/riscv/tcg/insn_trans/trans_rvb.c.inc)
- [target/riscv/tcg/insn_trans/trans_rvbf16.c.inc](target/riscv/tcg/insn_trans/trans_rvbf16.c.inc)
- [target/riscv/tcg/insn_trans/trans_rvi.c.inc](target/riscv/tcg/insn_trans/trans_rvi.c.inc)
- [target/riscv/tcg/insn_trans/trans_rvzawrs.c.inc](target/riscv/tcg/insn_trans/trans_rvzawrs.c.inc)
- [target/riscv/tcg/insn_trans/trans_xsf.c.inc](target/riscv/tcg/insn_trans/trans_xsf.c.inc)
- [target/riscv/tcg/meson.build](target/riscv/tcg/meson.build)
- [target/riscv/tcg/op_helper.c](target/riscv/tcg/op_helper.c)
- [target/riscv/tcg/tcg-cpu.c](target/riscv/tcg/tcg-cpu.c)
- [target/riscv/tcg/tcg-cpu.h](target/riscv/tcg/tcg-cpu.h)
- [target/riscv/tcg/translate.c](target/riscv/tcg/translate.c)
- [target/riscv/tcg/xsf_helper.c](target/riscv/tcg/xsf_helper.c)
- [target/riscv/xsf.decode](target/riscv/xsf.decode)
- [target/rx/cpu.c](target/rx/cpu.c)
- [target/s390x/cpu-dump.c](target/s390x/cpu-dump.c)
- [target/s390x/cpu-system.c](target/s390x/cpu-system.c)
- [target/s390x/cpu.c](target/s390x/cpu.c)
- [target/s390x/cpu.h](target/s390x/cpu.h)
- [target/s390x/cpu_features.c](target/s390x/cpu_features.c)
- [target/s390x/cpu_features.h](target/s390x/cpu_features.h)
- [target/s390x/cpu_features_def.h](target/s390x/cpu_features_def.h)
- [target/s390x/cpu_features_def.h.inc](target/s390x/cpu_features_def.h.inc)
- [target/s390x/cpu_models.c](target/s390x/cpu_models.c)
- [target/s390x/gen-features.c](target/s390x/gen-features.c)
- [target/s390x/helper.c](target/s390x/helper.c)
- [target/s390x/helper.h](target/s390x/helper.h)
- [target/s390x/interrupt.c](target/s390x/interrupt.c)
- [target/s390x/kvm/kvm.c](target/s390x/kvm/kvm.c)
- [target/s390x/machine.c](target/s390x/machine.c)
- [target/s390x/meson.build](target/s390x/meson.build)
- [target/s390x/mmu_helper.c](target/s390x/mmu_helper.c)
- [target/s390x/s390x-internal.h](target/s390x/s390x-internal.h)
- [target/s390x/sigp.c](target/s390x/sigp.c)
- [target/s390x/tcg/cc_helper.c](target/s390x/tcg/cc_helper.c)
- [target/s390x/tcg/cpacf-arch.h](target/s390x/tcg/cpacf-arch.h)
- [target/s390x/tcg/cpacf.h](target/s390x/tcg/cpacf.h)
- [target/s390x/tcg/cpacf_aes.c](target/s390x/tcg/cpacf_aes.c)
- [target/s390x/tcg/cpacf_sha256.c](target/s390x/tcg/cpacf_sha256.c)
- [target/s390x/tcg/cpacf_sha512.c](target/s390x/tcg/cpacf_sha512.c)
- [target/s390x/tcg/crypto_helper.c](target/s390x/tcg/crypto_helper.c)
- [target/s390x/tcg/crypto_helper.h](target/s390x/tcg/crypto_helper.h)
- [target/s390x/tcg/excp_helper.c](target/s390x/tcg/excp_helper.c)
- [target/s390x/tcg/fpu_helper.c](target/s390x/tcg/fpu_helper.c)
- [target/s390x/tcg/insn-data.h.inc](target/s390x/tcg/insn-data.h.inc)
- [target/s390x/tcg/insn-format.h.inc](target/s390x/tcg/insn-format.h.inc)
- [target/s390x/tcg/int_helper.c](target/s390x/tcg/int_helper.c)
- [target/s390x/tcg/mem_helper.c](target/s390x/tcg/mem_helper.c)
- [target/s390x/tcg/meson.build](target/s390x/tcg/meson.build)
- [target/s390x/tcg/misc_helper.c](target/s390x/tcg/misc_helper.c)
- [target/s390x/tcg/translate.c](target/s390x/tcg/translate.c)
- [target/s390x/tcg/translate_vx.c.inc](target/s390x/tcg/translate_vx.c.inc)
- [target/s390x/tcg/vec_fpu_helper.c](target/s390x/tcg/vec_fpu_helper.c)
- [target/s390x/tcg/vec_helper.c](target/s390x/tcg/vec_helper.c)
- [target/s390x/tcg/vec_int_helper.c](target/s390x/tcg/vec_int_helper.c)
- [target/sh4/cpu.c](target/sh4/cpu.c)
- [target/sh4/cpu.h](target/sh4/cpu.h)
- [target/sh4/gdbstub.c](target/sh4/gdbstub.c)
- [target/sh4/helper.c](target/sh4/helper.c)
- [target/sh4/helper.h](target/sh4/helper.h)
- [target/sh4/op_helper.c](target/sh4/op_helper.c)
- [target/sh4/translate.c](target/sh4/translate.c)
- [target/sparc/cpu-feature.h.inc](target/sparc/cpu-feature.h.inc)
- [target/sparc/cpu.c](target/sparc/cpu.c)
- [target/sparc/cpu.h](target/sparc/cpu.h)
- [target/sparc/crypto_helper.c](target/sparc/crypto_helper.c)
- [target/sparc/fop_helper.c](target/sparc/fop_helper.c)
- [target/sparc/helper.c](target/sparc/helper.c)
- [target/sparc/helper.h](target/sparc/helper.h)
- [target/sparc/insns.decode](target/sparc/insns.decode)
- [target/sparc/int32_helper.c](target/sparc/int32_helper.c)
- [target/sparc/int64_helper.c](target/sparc/int64_helper.c)
- [target/sparc/ldst_helper.c](target/sparc/ldst_helper.c)
- [target/sparc/meson.build](target/sparc/meson.build)
- [target/sparc/mmu_helper.c](target/sparc/mmu_helper.c)
- [target/sparc/translate.c](target/sparc/translate.c)
- [target/sparc/vis_helper.c](target/sparc/vis_helper.c)
- [target/sparc/win_helper.c](target/sparc/win_helper.c)
- [target/tricore/cpu.c](target/tricore/cpu.c)
- [target/tricore/cpu.h](target/tricore/cpu.h)
- [target/tricore/fpu_helper.c](target/tricore/fpu_helper.c)
- [target/tricore/gdbstub.c](target/tricore/gdbstub.c)
- [target/tricore/helper.c](target/tricore/helper.c)
- [target/tricore/helper.h](target/tricore/helper.h)
- [target/tricore/op_helper.c](target/tricore/op_helper.c)
- [target/tricore/translate.c](target/tricore/translate.c)
- [target/tricore/tricore-opcodes.h](target/tricore/tricore-opcodes.h)
- [target/xtensa/cpu.c](target/xtensa/cpu.c)
- [target/xtensa/cpu.h](target/xtensa/cpu.h)
- [target/xtensa/dbg_helper.c](target/xtensa/dbg_helper.c)
- [target/xtensa/exc_helper.c](target/xtensa/exc_helper.c)
- [target/xtensa/fpu_helper.c](target/xtensa/fpu_helper.c)
- [target/xtensa/gdbstub.c](target/xtensa/gdbstub.c)
- [target/xtensa/helper.c](target/xtensa/helper.c)
- [target/xtensa/helper.h](target/xtensa/helper.h)
- [target/xtensa/mmu_helper.c](target/xtensa/mmu_helper.c)
- [target/xtensa/op_helper.c](target/xtensa/op_helper.c)
- [target/xtensa/overlay_tool.h](target/xtensa/overlay_tool.h)
- [target/xtensa/translate.c](target/xtensa/translate.c)
- [target/xtensa/win_helper.c](target/xtensa/win_helper.c)
- [target/xtensa/xtensa-semi.c](target/xtensa/xtensa-semi.c)
- [tests/tcg/m68k/trap.c](tests/tcg/m68k/trap.c)
- [tests/tcg/riscv64/test-minstret-wfi.S](tests/tcg/riscv64/test-minstret-wfi.S)
- [tests/tcg/s390x/div.c](tests/tcg/s390x/div.c)
- [tests/tcg/sh4/test-macl.c](tests/tcg/sh4/test-macl.c)
- [tests/tcg/sh4/test-macw.c](tests/tcg/sh4/test-macw.c)
- [tests/tcg/tricore/asm/test_crcn.S](tests/tcg/tricore/asm/test_crcn.S)
- [tests/tcg/tricore/asm/test_ftohp.S](tests/tcg/tricore/asm/test_ftohp.S)
- [tests/tcg/tricore/asm/test_ftou.S](tests/tcg/tricore/asm/test_ftou.S)
- [tests/tcg/tricore/asm/test_hptof.S](tests/tcg/tricore/asm/test_hptof.S)
- [tests/tcg/xtensa/test_exclusive.S](tests/tcg/xtensa/test_exclusive.S)

</details>



This page covers the emulation of various CPU architectures in QEMU, including RISC-V, MIPS, s390x, SPARC, LoongArch, HPPA, Hexagon, m68k, MicroBlaze, Xtensa, TriCore, and others. It details their state management, Tiny Code Generator (TCG) translation flows, TB flag optimizations, and integration with hardware acceleration backends such as KVM.

---

## Architecture Emulation Overview

QEMU provides a unified framework for emulating diverse instruction set architectures (ISAs) by abstracting CPU execution into a common `CPUState` structure while maintaining architecture-specific register states in dedicated structures, such as `CPURISCVState` [target/riscv/cpu.h:38-38](), `CPUMIPSState`, `CPUS390XState` [target/s390x/tcg/translate.c:201-209](), and `CPUM68KState` [target/m68k/translate.c:69-74](). Each architecture implements:

1. **CPU Definition and Configuration**: Using QOM (QEMU Object Model) classes to define targets and properties (e.g., `TYPE_RISCV_CPU` [target/riscv/cpu.h:40-40](), `LOONGARCH_CPU` [target/loongarch/cpu.c:89-90]()).
2. **Instruction Translation**: Architecture-specific `translate.c` files implement decoding loops and translation callbacks that convert guest instructions into TCG intermediate representation (`TCGOp`).
3. **Helper Functions**: Complex instructions or operations requiring runtime exceptions/float processing invoke C helpers defined in `helper.h` files [target/riscv/helper.h:1-127](), [target/s390x/helper.h:1-129]().
4. **Hardware Acceleration**: Integration with KVM and other accelerators via architecture-specific `kvm` modules to synchronize vCPU state and execute guest code natively.

Sources: `target/riscv/cpu.h`, `target/s390x/tcg/translate.c`, `target/m68k/translate.c`

---

## RISC-V Emulation

RISC-V emulation supports both 32-bit and 64-bit harts (`riscv_cpu_is_32bit` [target/riscv/cpu.c:85-88]()) with modular ISA extensions (I, M, A, F, D, Q, C, V, etc.).

### CPU State and Configuration

The RISC-V CPU state is housed in `CPURISCVState`, containing general-purpose integer registers (`x0` through `x31`), Control and Status Registers (CSRs), floating-point registers, and vector state (`vtype`, `vstart`, `vl`). Extension support and versioning are managed via `misa_bits` [target/riscv/cpu.c:51-52](), `isa_edata_arr` [target/riscv/cpu.c:163-184](), and `RISCVCPUConfig` fields.

### TCG Translation Flow

Instruction decoding relies on `insn32.decode` [target/riscv/insn32.decode:1-163](), which maps bit patterns to argument formats (`&r`, `&i`, `&b`, etc.). Translation blocks are initialized by `riscv_get_tb_cpu_state` [target/riscv/tcg/tcg-cpu.c:101-192](), which gathers vector flags (`VILL`, `VSEW`, `LMUL`), floating-point status (`FS`), and privilege modes (`PRIV`) into the TB flags.

```mermaid
flowchart TD
    A["insn32.decode"] -->|Generates decodetree dispatch| B["riscv_tr_translate_insn"]
    B -->|Emits TCG operations & helpers| C["target/riscv/helper.h"]
    C --> D["TCG Execution Engine"]
    D -->|SATP MMU Translation| E["QEMU Memory Subsystem"]
```
*Diagram 1: RISC-V TCG Translation and Execution Flow*

### KVM Integration

RISC-V KVM support handles transferring core CPU registers and CSRs between QEMU and the host Linux kernel via functions like `kvm_riscv_get_regs_core` and `kvm_riscv_put_regs_core`. Valid virtual memory translation modes (`valid_vm_1_10_32` and `valid_vm_1_10_64`) are enforced during state verification [target/riscv/cpu.c:73-83]().

Sources: `target/riscv/cpu.c`, `target/riscv/cpu.h`, `target/riscv/insn32.decode`, `target/riscv/tcg/tcg-cpu.c`, `target/riscv/helper.h`

---

## MIPS Emulation

MIPS emulation supports multiple generations from MIPS I to MIPS64r6.

### CPU State and Configuration

`CPUMIPSState` contains the 32 general-purpose registers, coprocessor 0 (`CP0`) registers for system control and exceptions, floating-point coprocessor (`CP1`) registers, and PC state. CPU classes initialize features such as ASEs (Application Specific Extensions), MMU types, and TLB entry counts in `mips_cpu_class_init`.

### TCG Translation Flow

The translator in `target/mips/tcg/translate.c` processes fixed-width 32-bit instructions, managing delay slots, branch targets, and arithmetic exceptions. Helper functions defined in `target/mips/helper.h` handle floating-point conversions, traps, and atomic instructions.

### KVM Integration

MIPS KVM integration synchronizes coprocessor 0 states, general-purpose registers, and handles guest exit reasons such as MMU misses or syscalls intercepted by the host kernel.

Sources: `target/mips/cpu.c`, `target/mips/cpu.h`, `target/mips/tcg/translate.c`, `target/mips/helper.h`

---

## s390x (IBM Z) Emulation

s390x implements the IBM z/Architecture, featuring a 64-bit Program Status Word (`psw.mask`, `psw.addr`), 16 general-purpose registers (`regs[0..16]`), access registers, and vector registers (`vregs`) [target/s390x/tcg/translate.c:185-225]().

### Translation and Helper Functions

Due to complex instructions (such as decimal arithmetic, `MVC` memory move, `NC`, `OC`, `XC`), the TCG translator relies heavily on C helper functions declared in `target/s390x/helper.h` [target/s390x/helper.h:1-129]() and initialized via `s390x_translate_init` [target/s390x/tcg/translate.c:197-226]().

```mermaid
flowchart TD
    A["s390x Instruction Decoder"] -->|Translates opcode| B["DisasContext & DisasFields"]
    B -->|Emits helper call| C["helper_mvc / helper_nc / helper_xc"]
    C --> D["Memory & Condition Code Updates"]
    D --> E["CPUS390XState (psw, regs, cc_op)"]
```
*Diagram 2: s390x Helper-Driven Execution Flow*

### KVM Integration

s390x KVM integration manages SIE (System/390 Interpretive Execution) facilities. QEMU synchronizes the PSW and control registers with the kernel prior to vCPU entry and handles intercept exits.

Sources: `target/s390x/cpu.h`, `target/s390x/helper.h`, `target/s390x/tcg/translate.c`

---

## SPARC Emulation

SPARC emulation covers 32-bit SPARCv8 and 64-bit SPARCv9 architectures.

### Register Windows and ASIs

SPARC's register window mechanism maps global registers and windowed registers (`cpu_regwptr`) via window pointers. Address Space Identifiers (ASIs) dictate special memory access semantics (e.g., bypass MMU, alternate space accesses), which are decoded during translation in `target/sparc/translate.c`.

### KVM Integration

SPARC64 KVM supports running sun4v/sun4u guest architectures on compatible host hardware, leveraging host hypervisor calls and managing vCPU register states.

Sources: `target/sparc/translate.c`, `target/sparc/cpu.h`, `target/sparc/cpu.c`

---

## LoongArch Emulation

LoongArch is a RISC architecture featuring general-purpose registers (`r0-r31`), floating-point registers (`f0-f31`) [target/loongarch/cpu.c:34-46](), and Control and Status Registers (CSRs).

### Vector Support and Interrupts

Vector extensions LSX (128-bit) and LASX (256-bit) are enabled/disabled via QOM properties (`loongarch_get_lsx`, `loongarch_set_lsx`) [target/loongarch/cpu.c:160-231](). Interrupts are managed via `loongarch_cpu_update_irq` and `loongarch_cpu_set_irq`, evaluating pending bits against `CSR_ESTAT` and `CSR_ECFG` [target/loongarch/cpu.c:60-117]().

### KVM Integration

When KVM is active, `kvm_loongarch_set_interrupt` injects interrupts directly into the kernel vCPU, bypassing TCG interrupt routing [target/loongarch/cpu.c:97-104]().

Sources: `target/loongarch/cpu.c`, `target/loongarch/cpu.h`

---

## Hexagon Emulation

The Qualcomm Hexagon DSP architecture uses Very Long Instruction Word (VLIW) packets.

### Packet Semantics and Code Generation

Hexagon translation groups multiple instructions into atomic execution packets. Temporary "new-value" registers store intermediate results until packet commit time. TCG translation routines and instruction decoders are auto-generated from ISA specification descriptions.

Sources: `target/hexagon/cpu.c`, `target/hexagon/translate.c`, `target/hexagon/genptr.c`, `target/hexagon/op_helper.c`

---

## HPPA, MicroBlaze, m68k, Xtensa, TriCore and Other Architectures

### HPPA (Precision Architecture)
HPPA emulation manages instruction address queues (`iaq_f`, `iaq_b`), nullification conditions (`null_cond`), and privileged PSW bits within `DisasContext` [target/hppa/translate.c:65-95]().

### MicroBlaze
Xilinx MicroBlaze tracks CPU registers (`cpu_R`), PC, MSR, immediate extension flags (`cpu_imm`), and iflags [target/microblaze/translate.c:53-62](). Privilege checks and illegal opcode traps are enforced during translation via `trap_illegal` and `trap_userspace` [target/microblaze/translate.c:139-160]().

### m68k (Motorola 68000)
The m68k translation engine initializes global TCG memory mappings for data registers (`cpu_dregs`), address registers (`cpu_aregs`), MAC accumulators (`cpu_macc`), and condition code operations (`CC_Op`) in `m68k_tcg_init` [target/m68k/translate.c:63-98]().

### Xtensa
Xtensa emulation handles windowed register allocation, coprocessors, and system registers dynamically through configurable core definitions and helper functions.

### TriCore
Infineon TriCore emulation manages 32-bit TriCore architectures, including core registers, PSW flags, and DSP/MAC pipelines via TCG helpers and translation logic.

Sources: `target/hppa/translate.c`, `target/microblaze/translate.c`, `target/m68k/translate.c`, `target/xtensa/translate.c`, `target/tricore/translate.c`

---

## Translation Block ("TB") Flags and Architecture-specific State

To optimize TCG translation, architectures encode mode bits into TB flags, avoiding runtime state lookups:

| Architecture | Key TB Flags / Context Fields | Code Citation & Description |
|--------------|------------------------------|-----------------------------|
| **RISC-V**   | `VILL`, `VSEW`, `LMUL`, `VL_EQ_VLMAX` | [target/riscv/tcg/tcg-cpu.c:112-140]() — Vector execution parameters |
| **HPPA**     | `PSW_W`, `PSW_N` | [target/hppa/translate.c:86-95]() — 64-bit word and nullification state |
| **m68k**     | `CC_OP` | [target/m68k/translate.c:106-107]() — Condition code tracking type |
| **MicroBlaze**| `IMM_FLAG`, `D_FLAG` | [target/microblaze/translate.c:70-74]() — Immediate and delay slot flags |
| **s390x**    | `FLAG_MASK_32`, `FLAG_MASK_64` | [target/s390x/tcg/translate.c:174-183]() — Addressing mode flags |

Sources: `target/riscv/tcg/tcg-cpu.c`, `target/hppa/translate.c`, `target/m68k/translate.c`, `target/microblaze/translate.c`, `target/s390x/tcg/translate.c`

---

## Summary and Code Entity Mapping

The following diagram bridges system architecture emulators to their corresponding QEMU source files, classes, and translation functions.

```mermaid
graph TD
    subgraph "System Architecture Names"
        A1["RISC-V System"]
        A2["s390x System"]
        A3["LoongArch System"]
        A4["m68k System"]
    end

    subgraph "Code Entity Space"
        B1["RISCVCPU / CPURISCVState<br/>target/riscv/cpu.h"] --> C1["riscv_tr_translate_insn<br/>target/riscv/tcg/tcg-cpu.c"]
        B2["S390CPU / CPUS390XState<br/>target/s390x/cpu.h"] --> C2["s390x_translate_init<br/>target/s390x/tcg/translate.c"]
        B3["LoongArchCPU / CPULoongArchState<br/>target/loongarch/cpu.h"] --> C3["loongarch_cpu_set_irq<br/>target/loongarch/cpu.c"]
        B4["M68kCPU / CPUM68KState<br/>target/m68k/cpu.c"] --> C4["m68k_tcg_init<br/>target/m68k/translate.c"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
```
*Diagram 3: Architecture-to-Code Entity Mapping*

Sources: `target/riscv/cpu.h`, `target/riscv/tcg/tcg-cpu.c`, `target/s390x/tcg/translate.c`, `target/loongarch/cpu.c`, `target/m68k/translate.c`

---

## References

- `target/riscv/cpu.c` [target/riscv/cpu.c:1-185]()
- `target/riscv/cpu.h` [target/riscv/cpu.h:1-219]()
- `target/riscv/insn32.decode` [target/riscv/insn32.decode:1-163]()
- `target/riscv/tcg/tcg-cpu.c` [target/riscv/tcg/tcg-cpu.c:1-192]()
- `target/hppa/translate.c` [target/hppa/translate.c:1-246]()
- `target/sparc/translate.c` [target/sparc/translate.c:1-121]()
- `target/microblaze/translate.c` [target/microblaze/translate.c:1-229]()
- `target/loongarch/cpu.c` [target/loongarch/cpu.c:1-232]()
- `target/m68k/translate.c` [target/m68k/translate.c:1-205]()
- `target/s390x/tcg/translate.c` [target/s390x/tcg/translate.c:1-241]()
- `target/riscv/helper.h` [target/riscv/helper.h:1-127]()
- `target/s390x/helper.h` [target/s390x/helper.h:1-129]()

---

# Page: Block Device Subsystem

# Block Device Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/qemu/job.h](include/qemu/job.h)
- [job.c](job.c)
- [qapi/block-core.json](qapi/block-core.json)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)

</details>



## Purpose and Scope

The Block Device Subsystem provides QEMU's virtual storage infrastructure, implementing a graph-based architecture for virtual disk images and protocols. This subsystem handles all aspects of virtual block device I/O, including format drivers (`qcow2`, `raw`, etc.), protocol drivers (`file`, `NBD`, `iSCSI`), background operations (backup, mirror, stream), and state management for live migration.

For detailed information on specific components, see the following child pages:
- [Block Layer Architecture](#5.1) — Detail the `BlockDriverState` graph, `BlockBackend` abstraction, I/O operations, permission system, filter drivers, and draining mechanisms.
- [QCOW2 and Other Disk Image Formats](#5.2) — Explain the QCOW2 format including snapshots, compression, encryption, dirty bitmaps, plus VMDK, VPC, VHDX, QED, parallels and raw formats.
- [Network Block Device (NBD)](#5.3) — Describe block jobs (mirror, backup, commit, stream), the NBD protocol client/server, block exports, qemu-img and the storage daemon.
- [Block Device Testing](#5.4) — Cover the block I/O testing infrastructure including qemu-iotests and test patterns for different image formats.

---

## Architecture Overview

The block layer is structured around a graph-based design that integrates multiple abstraction layers to provide flexible and efficient virtual storage management.

At the highest level, guest virtual devices interact with `BlockBackend`, which serves as a stable interface between the emulated hardware and the underlying storage graph. The `BlockDriverState` (`BDS`) graph models the intricate layering of virtual storage using nodes representing disk images, protocols, and filters. Block drivers implement the actual storage formats and protocols.

```mermaid
graph TB
    subgraph "Guest Device Layer (hw/block/)"
        VirtIOBlk["virtio-blk device"]
        AHCI["AHCI controller"]
        NVMe["NVMe controller"]
    end
    
    subgraph "BlockBackend Layer (block/block-backend.c)"
        BB1["BlockBackend (blk)"]
        BB2["BlockBackend"]
        BBPerms["Permission tracking blk->perm, blk->shared_perm"]
        BBStats["I/O statistics BlockAcctStats"]
    end
    
    subgraph "BlockDriverState Graph (block.c)"
        BDS1["BlockDriverState (bs)"]
        BDS2["BlockDriverState throttle filter"]
        BDS3["BlockDriverState qcow2 format"]
        BDS4["BlockDriverState file protocol"]
        BDSChild["BdrvChild graph edges"]
    end
    
    subgraph "BlockDriver Implementations (block/)"
        DrvQcow2["block_driver_qcow2 format driver"]
        DrvFile["bdrv_file protocol driver"]
        DrvThrottle["bdrv_throttle filter driver"]
    end
    
    VirtIOBlk --> BB1
    AHCI --> BB2
    
    BB1 --> BBPerms
    BB1 --> BBStats
    BB1 --> BDS1
    
    BDS1 --> BDSChild
    BDSChild --> BDS2
    BDS2 --> BDS3
    BDS3 --> BDS4
    
    BDS2 -.implements.-> DrvThrottle
    BDS3 -.implements.-> DrvQcow2
    BDS4 -.implements.-> DrvFile
```

Sources: [block.c:71-81](), [block/block-backend.c:43-96](), [block/block-backend.c:113-120]()

---

## BlockBackend: The Stable Device Interface

`BlockBackend` is the abstraction that guest devices interact with. It represents the root node in the storage graph, providing a stable handle to underlying virtual storage regardless of changes in the graph topology (such as adding overlays or filters). This encapsulation enables live migration and dynamic configuration without interrupting guest access.

### BlockBackend Structure and Lifecycle

```mermaid
graph LR
    subgraph "BlockBackend Initialization"
        blk_new["blk_new()"]
        blk_insert_bs["blk_insert_bs()"]
        blk_set_perm["blk_set_perm()"]
    end
    
    subgraph "Code Entity: struct BlockBackend"
        BB["BlockBackend"]
        root["BdrvChild root (Graph Entry)"]
        dev["DeviceState dev (Guest Device Link)"]
        perm["uint64_t perm"]
        shared_perm["uint64_t shared_perm"]
        stats["BlockAcctStats stats"]
        ctx["AioContext ctx"]
    end
    
    blk_new --> BB
    blk_insert_bs --> root
    blk_set_perm --> perm
```

Key responsibilities include:
- Linking to the guest device model through `blk->dev` [block/block-backend.c:53]().
- Maintaining permissions with `perm` and `shared_perm` for access control [block/block-backend.c:70-71]().
- Tracking I/O statistics using `BlockAcctStats` [block/block-backend.c:64]().

`BlockBackend` entries are reference counted and managed in global lists, protected by locks to ensure thread safety.

Sources: [block/block-backend.c:43-96](), [block/block-backend.c:113-120]()

---

## BlockDriverState Graph

The `BlockDriverState` (`BDS`) graph models the virtual storage stack as a directed acyclic graph (`DAG`) of nodes representing formats, protocols, and filters. Edges, represented by `BdrvChild` structures, link parent nodes to their children, forming the layered storage topology.

### Graph Topology and Node Relationships

```mermaid
graph TB
    subgraph "BDS Graph Topology"
        BDS_Parent["BlockDriverState Format"]
        Child_Edge["BdrvChild"]
        BDS_Child["BlockDriverState Protocol"]
        
        BDS_Parent -->|"bs->children"| Child_Edge
        Child_Edge -->|"child->bs"| BDS_Child
        BDS_Child -->|"bs->parents"| Child_Edge
    end
    
    subgraph "State Entities"
        drv["BlockDriver drv"]
        opaque["void *opaque"]
        bl["BlockLimits bl"]
    end
```

The system maintains global lists of `BlockDriverState` nodes, such as `graph_bdrv_states` [block.c:72-73](). Operations on this graph include:
- Edge replacement via `bdrv_replace_child_noperm()` for dynamic layering adjustments [block.c:95-96]().
- I/O limit propagation using `bdrv_refresh_limits()` to aggregate alignment and transfer constraints [block/io.c:174-216]().
- Thread safety via `GRAPH_RDLOCK` and `GRAPH_WRLOCK` for concurrent access control [block.c:95-111]().

Each BDS node holds driver pointers, private opaque state, and a `BlockLimits` structure that aggregates I/O capabilities.

Sources: [block.c:71-111](), [block/io.c:174-216]()

---

## Block Drivers: Format and Protocol Implementations

Block drivers implement concrete protocols or image formats, providing the logic to read, write, and manage storage data.

- **Format drivers** interpret the on-disk image layout (e.g., `qcow2`), implementing features like snapshots, compression, and encryption.
- **Protocol drivers** provide transport mechanisms to storage backends (e.g., `file`, `NBD`, `iscsi`).

Examples:
- `QCOW2` with advanced features including snapshots, encryption, dirty bitmaps, and compression (covered in detail in the QCOW2 child page).
- **POSIX file driver**, handling raw file access via standard system calls [block/file-posix.c:152-193]().

Block drivers are registered globally and represented as `BlockDriver` structures in the `bdrv_drivers` list [block.c:80-81]().

Sources: [block.c:80-81](), [block/file-posix.c:152-193]()

---

## Block Jobs and Background Operations

Block jobs provide asynchronous, long-running storage operations that run concurrently with guest I/O. They include mirroring, backup, commit, and streaming tasks.

- **Mirror jobs** keep duplicate copies of data synchronized, useful for redundancy [block/mirror.c:41-98]().
- **Backup jobs** create full copies of disk images with consistency guarantees [block/backup.c:32-52]().
- **Commit jobs** merge data layers to optimize storage [blockjob.c:39-45]().
- **Stream jobs** support extracting changed data to external storage [blockjob.c:39-45]().

Jobs integrate closely with the block graph and use blocking and draining operations to maintain consistency without disrupting guest access.

Sources: [block/mirror.c:41-98](), [block/backup.c:32-52](), [blockjob.c:39-45]()

---

## I/O Path and Draining Mechanism

I/O requests traverse the block graph using coroutines for efficient asynchronous operation. Key I/O functions include `bdrv_co_pwrite_zeroes` and related coroutine-based operations [block/io.c:50-51]().

### Draining

Before modifying the storage graph or performing sensitive changes, the subsystem "drains" in-flight I/O to ensure a quiescent state:
- `bdrv_parent_drained_begin_single()` starts the draining of parents [block/io.c:71-81]().
- `bdrv_parent_drained_poll()` checks whether all outstanding requests are completed [block/io.c:98-106]().

This mechanism prevents races and ensures graph consistency, particularly during live migration or overlay replacement.

Sources: [block/io.c:50-138]()

---

## Configuration and Management Interfaces

QEMU offers runtime configuration and monitoring of block devices and jobs via QEMU Monitor Protocol (`QMP`).

- `blockdev-add` allows adding and configuring block device nodes dynamically using QAPI commands defined in `qapi/block-core.json` [qapi/block-core.json:1-260]() and implemented in `blockdev.c` [blockdev.c:1-216]().
- Legacy command-line options like `drive_add()` remain supported for drive configuration [blockdev.c:199-216]().
- The subsystem tracks block statistics (`monitor_bdrv_states`) and supports dynamic permissions and device removal with safety [blockdev.c:68-87]().

Detailed image-specific metadata for different formats (`qcow2`, `vmdk`, etc.) is defined in the QAPI schema to provide rich introspection.

Sources: [qapi/block-core.json:1-260](), [blockdev.c:68-87](), [blockdev.c:199-216]()

---

This overview introduces the core structure and functionality of the Block Device Subsystem, emphasizing its graph architecture, abstraction layers, and integration points. For comprehensive technical details, refer to the dedicated child pages covering architecture internals, image formats, network block devices, and testing infrastructure.

---

# Page: Block Layer Architecture

# Block Layer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/blkdebug.c](block/blkdebug.c)
- [block/blklogwrites.c](block/blklogwrites.c)
- [block/blkreplay.c](block/blkreplay.c)
- [block/blkverify.c](block/blkverify.c)
- [block/block-backend.c](block/block-backend.c)
- [block/block-copy.c](block/block-copy.c)
- [block/commit.c](block/commit.c)
- [block/copy-before-write.c](block/copy-before-write.c)
- [block/copy-before-write.h](block/copy-before-write.h)
- [block/copy-on-read.c](block/copy-on-read.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/filter-compress.c](block/filter-compress.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/preallocate.c](block/preallocate.c)
- [block/qapi.c](block/qapi.c)
- [block/quorum.c](block/quorum.c)
- [block/raw-format.c](block/raw-format.c)
- [block/rbd.c](block/rbd.c)
- [block/replication.c](block/replication.c)
- [block/snapshot-access.c](block/snapshot-access.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/throttle.c](block/throttle.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [include/block/block-copy.h](include/block/block-copy.h)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/qemu/job.h](include/qemu/job.h)
- [job.c](job.c)
- [qapi/block-core.json](qapi/block-core.json)
- [tests/qemu-iotests/pylintrc](tests/qemu-iotests/pylintrc)
- [tests/qemu-iotests/tests/copy-before-write](tests/qemu-iotests/tests/copy-before-write)
- [tests/qemu-iotests/tests/copy-before-write.out](tests/qemu-iotests/tests/copy-before-write.out)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)

</details>



## Purpose and Scope

This page details the internal architecture of QEMU's block layer subsystem. It covers the data structures governing virtual storage—principally `BlockDriverState` (BDS) and `BlockBackend` (BB)—the graph topology managed via `BdrvChild` edges, coroutine-based I/O request processing, the fine-grained permission and locking systems, filter drivers, and graph draining mechanisms.

---

## Core Component Architecture

The QEMU block layer organizes storage nodes into a directed graph where nodes represent image formats, protocols, or filters. The top of the graph is accessed through `BlockBackend` instances attached to virtual device models, while background operations are orchestrated via the `BlockJob` framework.

```mermaid
graph TB
    subgraph "CodeEntitySpace [block/block-backend.c]"
        BB["BlockBackend (blk)<br/>struct BlockBackend"]
    end
    subgraph "CodeEntitySpace [include/block/block_int-common.h]"
        BDS["BlockDriverState (bs)<br/>BlockDriverState"]
        BC["BdrvChild<br/>BdrvChild"]
    end
    subgraph "CodeEntitySpace [blockjob.h]"
        BJ["BlockJob<br/>BlockJob"]
    end
    subgraph "CodeEntitySpace [block.c]"
        BD["BlockDriver<br/>BlockDriver"]
    end

    BB -->|root| BC
    BC -->|bs| BDS
    BDS -->|drv| BD
    BDS -->|children / parents| BC
    BJ -->|nodes| BC
```

### BlockDriverState (BDS)
`BlockDriverState` is defined as the fundamental graph node representing a block device, format layer, or protocol driver `[include/block/block_int-common.h]()`. Nodes are maintained in global lists protected by the Block Queue Lock (BQL): `graph_bdrv_states` tracks active graph states, and `all_bdrv_states` tracks all allocated states `[block.c:71-77]()`.

### BlockBackend (BB)
`BlockBackend` encapsulates access to a block graph root for device models and monitors `[block/block-backend.c:43-96]()`. It manages reference counting (`refcnt`), the root `BdrvChild` pointer (`root`), attached device models (`dev`), and persistent permissions (`perm`, `shared_perm`) `[block/block-backend.c:43-96]()`.

### BlockJob Framework
`BlockJob` represents asynchronous background storage tasks (e.g., mirroring, streaming, backups) `[blockjob.c:39-45]()`. Jobs link into the BDS graph using `child_job` edges to manage pausing, draining, and `AioContext` changes safely `[blockjob.c:182-190]`.

Sources: [block.c:71-77](), [block/block-backend.c:43-96](), [blockjob.c:39-45](), [blockjob.c:182-190](), [include/block/block_int-common.h]()

---

## Block Device Graph Structure and `BdrvChild`

Edges in the block graph are represented by `BdrvChild` instances, which connect a parent `BlockDriverState` to a child `BlockDriverState`. Each edge specifies a role (`BdrvChildRole`) and a class (`BdrvChildClass`) that defines callbacks for draining, AioContext updates, and graph modifications.

Graph mutations (such as replacing or removing children) are guarded by graph locks and transaction helpers:
- `bdrv_replace_child_noperm()`: Atomically updates a child pointer without re-validating permissions `[block.c:95-96]()`.
- `bdrv_remove_child()`: Unlinks a child node within a transaction context `[block.c:98-99]()`.

Sources: [block.c:83-100](), [block/io.c:53-78](), [include/block/block_int-common.h]()

---

## I/O Operations and Request Processing

I/O operations in the block layer execute asynchronously via coroutines `[block/io.c]()`. 

```mermaid
graph TD
    subgraph "CodeEntitySpace [block/block-backend.c]"
        BLK["blk_co_preadv / blk_co_pwritev"]
    end
    subgraph "CodeEntitySpace [block/io.c]"
        IO["bdrv_co_preadv / bdrv_co_pwritev"]
        LIM["bdrv_refresh_limits()"]
    end
    subgraph "CodeEntitySpace [block/file-posix.c]"
        DRV["raw_co_preadv / raw_co_pwritev"]
    end

    BLK -->|traverses root| IO
    IO -->|merges limits| LIM
    IO -->|dispatches to drv| DRV
```

### Request Flow and Limits
1. Device models invoke block backend I/O APIs which wrap requests into coroutines.
2. Requests enter the BDS graph via `bdrv_co_preadv()` or `bdrv_co_pwritev()`.
3. `bdrv_refresh_limits()` aggregates alignment requirements, transfer maximums (`max_transfer`), and vector limits (`max_iov`) from child nodes upward `[block/io.c:174-215]()`.
4. The bottom-level driver (e.g., `block/file-posix.c` or format drivers like `block/qcow2.c`) executes the physical or formatted storage operation.

Sources: [block/io.c:174-215](), [block/file-posix.c](), [block/block-backend.c]()

---

## Permission System

Concurrent access to block nodes is mediated by a permission and sharing framework defined on `BlockBackend` and `BlockDriverState`.

- **Permissions (`perm`)**: Bitmask representing required access modes (e.g., `BLK_PERM_READ`, `BLK_PERM_WRITE`, `BLK_PERM_RESIZE`) `[block/block-backend.c:70-71]()`.
- **Shared Permissions (`shared_perm`)**: Bitmask indicating which permissions the node allows other parents to hold simultaneously `[block/block-backend.c:71]()`.
- **Permission Updates**: `blk_set_perm_locked()` evaluates and applies permission changes across the graph, ensuring that no conflicting locks are violated `[block/block-backend.c:123-124]()`.
- **Posix File Locking**: `block/file-posix.c` implements actual byte-range locking on underlying file descriptors using `RAW_LOCK_PERM_BASE` and `RAW_LOCK_SHARED_BASE` offsets to enforce these permissions at the OS level `[block/file-posix.c:133-134]()`.

Sources: [block/block-backend.c:70-72](), [block/block-backend.c:123-124](), [block/file-posix.c:133-134]()

---

## Draining Mechanisms

Draining ensures that all in-flight I/O requests complete before graph reconfigurations, block jobs state transitions, or device unplugs occur.

- **`bdrv_parent_drained_begin()`**: Iterates through parent edges, setting `quiesced_parent = true` and invoking `drained_begin()` callbacks `[block/io.c:56-69]()`.
- **`bdrv_parent_drained_poll()`**: Continuously polls drivers and child nodes to determine if any requests remain in flight `[block/io.c:108-125]()`.
- **`bdrv_parent_drained_end()`**: Restores normal request processing by clearing quiescence flags and calling `drained_end()` hooks `[block/io.c:83-96]()`.
- **Block Job Draining**: `child_job` implements specific drain callbacks that pause and resume the underlying `Job` instance (`job_pause` / `job_resume`) `[blockjob.c:93-127]()`.

Sources: [block/io.c:53-135](), [blockjob.c:93-127]()

---

## Filter Drivers and Block Jobs Integration

Filter drivers (such as `copy-before-write`, `throttle`, or mirror filters) intercept I/O without modifying underlying data formats. 

- **Mirror Jobs**: `block/mirror.c` inserts `mirror_top_bs` into the graph to intercept guest writes and synchronize data to a target `BlockBackend` `[block/mirror.c:41-98]()`. Write conflicts are managed via `mirror_wait_on_conflicts()` over chunk-granularity bitmaps `[block/mirror.c:149-200]()`.
- **Backup Jobs**: `block/backup.c` integrates with `copy-before-write` filters to coordinate point-in-time snapshots and incremental backups via `block-copy` routines `[block/backup.c:32-52]()`.

Sources: [block/mirror.c:41-98](), [block/mirror.c:149-200](), [block/backup.c:32-52]()

---

# Page: QCOW2 and Other Disk Image Formats

# QCOW2 and Other Disk Image Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/crypto.c](block/crypto.c)
- [block/dirty-bitmap.c](block/dirty-bitmap.c)
- [block/parallels-ext.c](block/parallels-ext.c)
- [block/parallels.c](block/parallels.c)
- [block/parallels.h](block/parallels.h)
- [block/qcow.c](block/qcow.c)
- [block/qcow2-bitmap.c](block/qcow2-bitmap.c)
- [block/qcow2-cache.c](block/qcow2-cache.c)
- [block/qcow2-cluster.c](block/qcow2-cluster.c)
- [block/qcow2-refcount.c](block/qcow2-refcount.c)
- [block/qcow2-snapshot.c](block/qcow2-snapshot.c)
- [block/qcow2.c](block/qcow2.c)
- [block/qcow2.h](block/qcow2.h)
- [block/qed.c](block/qed.c)
- [block/vdi.c](block/vdi.c)
- [block/vhdx-endian.c](block/vhdx-endian.c)
- [block/vhdx-log.c](block/vhdx-log.c)
- [block/vhdx.c](block/vhdx.c)
- [block/vhdx.h](block/vhdx.h)
- [block/vmdk.c](block/vmdk.c)
- [block/vpc.c](block/vpc.c)
- [include/block/dirty-bitmap.h](include/block/dirty-bitmap.h)
- [include/qemu/hbitmap.h](include/qemu/hbitmap.h)
- [include/qemu/iov.h](include/qemu/iov.h)
- [tests/qemu-iotests/tests/parallels-checks](tests/qemu-iotests/tests/parallels-checks)
- [tests/qemu-iotests/tests/parallels-checks.out](tests/qemu-iotests/tests/parallels-checks.out)
- [util/hbitmap.c](util/hbitmap.c)
- [util/iov.c](util/iov.c)

</details>



This page provides a comprehensive technical explanation of the QCOW2 disk image format and other supported disk image formats within QEMU. It covers QCOW2’s implementation details, including snapshots, compression, encryption, and dirty bitmaps. Additionally, it explains key features and internals of other formats such as VMDK, VPC/VHD, VHDX, QED, Parallels, and raw formats.

Sources:
- [block/qcow2.c:1-201]()
- [block/qcow2.h:1-172]()

---

## Overview

QEMU supports multiple block image formats optimized for virtual machine disk storage. Among these, QCOW2 is the most feature-rich and widely used due to its advanced capabilities such as copy-on-write semantics, snapshots, and encryption.

The QEMU block layer (`BlockDriverState`, `BlockBackend`) provides an abstraction enabling uniform access to these formats. Each format is implemented in one or more source files, following a driver model initialized and probed at runtime.

Sources:
- [block/qcow2.c:1-95]()
- [block/qcow2.h:25-33]()

---

## 5.2.1 QCOW2 Format

### Overview

QCOW2 (QEMU Copy-On-Write version 2) is QEMU's native disk image format that offers features essential for virtualization:

- Sparse allocation with clusters allocated on demand.
- Copy-on-write based snapshot support.
- Compression of data clusters.
- Encryption using AES and LUKS.
- Dirty bitmap tracking for incremental backups.
- Efficient reference counting to monitor cluster usage.
- Backing files for image layering.

QCOW2 manages disk data via a multi-level table system: an L1 table indexing L2 tables, which in turn index data clusters, alongside a reference count table.

Sources:
- [block/qcow2.c:48-62]()
- [block/qcow2.h:38-81]()

---

### QCOW2 Driver Architecture

QEMU’s QCOW2 block driver is implemented primarily in `block/qcow2.c`, `block/qcow2-cluster.c`, `block/qcow2-refcount.c`, and `block/qcow2-bitmap.c`. The driver exposes standard `BlockDriver` callbacks for open, read, write, snapshot management, and caching.

At the core is the `BDRVQcow2State` struct (declared in `block/qcow2.h`), which stores the parsed header information, cache pointers, and metadata like L1/L2 table pointers and refcount table.

Key functions include:
- `qcow2_probe()`: Identifies QCOW2 images by magic and version [block/qcow2.c:85-95]().
- `qcow2_grow_l1_table()` / `qcow2_shrink_l1_table()`: Manages L1 table resizing [block/qcow2-cluster.c:35-194]().
- `qcow2_refcount_init()`: Initializes reference counting data structures [block/qcow2-refcount.c:101-134]().
- `qcow2_crypto_hdr_read_func()` / `qcow2_crypto_hdr_write_func()`: Handles metadata read/write for encrypted headers [block/qcow2.c:98-181]().

#### Diagram: QCOW2 Driver and File Structure Association

```mermaid
flowchart TD
    subgraph "QEMU Block Layer"
        BlockBackend["BlockBackend"]
        BDS["BlockDriverState"]
        BlockDriver["BlockDriver"]
    end

    subgraph "QCOW2 Implementation Space"
        qcow2_probe["qcow2_probe()"]
        qcow2_open["qcow2_open()"]
        qcow2_co_preadv["qcow2_co_preadv_compressed()"]
        refcount_init["qcow2_refcount_init()"]
        grow_l1["qcow2_grow_l1_table()"]
        BDRVQcow2State["BDRVQcow2State"]
    end

    subgraph "QCOW2 File Structure"
        QCowHeader["QCowHeader"]
        L1Table["L1 Table"]
        L2Tables["L2 Tables"]
        RefcountTable["Refcount Table"]
        DataClusters["Data Clusters"]
    end

    BlockBackend --> BDS
    BDS --> BlockDriver
    BlockDriver --> qcow2_probe
    BlockDriver --> qcow2_open
    qcow2_open --> BDRVQcow2State
    qcow2_open --> refcount_init
    qcow2_co_preadv --> grow_l1
    refcount_init --> RefcountTable
    BDRVQcow2State --> QCowHeader
    BDRVQcow2State --> L1Table
    BDRVQcow2State --> RefcountTable
    L1Table --> L2Tables
    L2Tables --> DataClusters
```

Sources:
- [block/qcow2.c:77-181]()
- [block/qcow2.h:155-172]()
- [block/qcow2-cluster.c:35-194]()
- [block/qcow2-refcount.c:101-134]()

---

### QCOW2 Header and Metadata Tables

The QCOW2 header (`QCowHeader`) stores essential metadata:

| Field | Purpose | Reference |
|---|---|---|
| `magic` | Image format magic number (`0x514649fb`) | [block/qcow2.h:38-39]() |
| `version` | Format version (`>=2`) | [block/qcow2.h:157]() |
| `backing_file_offset` | Offset to backing file name (optional layering) | [block/qcow2.h:158]() |
| `cluster_bits` | log2 of cluster size (`65536` default) | [block/qcow2.h:160]() |
| `size` | Virtual disk size in bytes | [block/qcow2.h:161]() |
| `crypt_method` | Disk encryption method | [block/qcow2.h:162]() |
| `l1_size` | Number of entries in the L1 table | [block/qcow2.h:163]() |
| `l1_table_offset` | File offset of L1 table | [block/qcow2.h:164]() |
| `refcount_table_offset` | File offset of the refcount table | [block/qcow2.h:165]() |
| `refcount_table_clusters` | Number of clusters in the refcount table | [block/qcow2.h:166]() |
| `nb_snapshots` | Number of internal snapshots | [block/qcow2.h:167]() |
| `snapshots_offset` | File offset of the snapshots table | [block/qcow2.h:168]() |
| `incompatible_features` | Flags requiring specific support | [block/qcow2.h:171]() |

Sources:
- [block/qcow2.h:38-172]()

---

### Address Translation and Cluster Allocation

QCOW2 uses a two-level table system for address translation:
- **L1 Table:** An array of offsets pointing to L2 tables.
- **L2 Table:** Contains cluster offsets and flags indicating cluster status and features.

To translate a guest disk offset:
1. Calculate the L1 index to locate the L2 table offset via the L1 table.
2. Load the L2 table (using caching to optimize).
3. Use the guest offset to find the L2 entry.
4. Extract the cluster offset and flags from the L2 entry.

Clusters are allocated on write if not present, handled by functions in `block/qcow2-cluster.c` and `block/qcow2-refcount.c`.

#### Diagram: Address Translation Flow

```mermaid
graph TD
    GuestOffset["Guest virtual offset"]
    L1Index["L1 index calculation"]
    L2TableOffset["L1 entry -> L2 table file offset"]
    L2Table["L2 Table loaded in cache"]
    L2Index["L2 index extraction"]
    L2Entry["L2 entry (cluster offset + flags)"]
    RefcountUpdate["Refcount updates via update_refcount()"]
    DataClusterOffset["Host file offset for data cluster"]

    GuestOffset --> L1Index
    L1Index --> L2TableOffset
    L2TableOffset --> L2Table
    L2Table --> L2Index
    L2Index --> L2Entry
    L2Entry --> DataClusterOffset
    L2Entry --> RefcountUpdate
```

Sources:
- [block/qcow2-cluster.c:35-194]()
- [block/qcow2-refcount.c:39-42]()

---

### Reference Counting

QCOW2 tracks references to data clusters using a refcount table and refcount blocks. This system enables efficient copy-on-write semantics and cluster deallocation on snapshot deletion or image modification.

- Refcount entries have variable width (1, 2, 4, 8 bits/bytes), chosen via `refcount_order` [block/qcow2-refcount.c:107]().
- Accessors `get_refcount_roX` and `set_refcount_roX` perform bit manipulations based on width [block/qcow2-refcount.c:67-85]().
- `qcow2_refcount_init()` loads and initializes the refcount table, installing function pointers for accessors [block/qcow2-refcount.c:101-134]().

#### Diagram: Refcount System Mapping

```mermaid
graph TD
    RefcountTable["Refcount Table array s->refcount_table"]
    RefcountBlocks["Refcount Blocks in image"]
    get_refcount["s->get_refcount() pointer"]
    set_refcount["s->set_refcount() pointer"]

    subgraph "Accessor Functions Code Space"
        ro0["get_refcount_ro0() / set_refcount_ro0()"]
        ro1["get_refcount_ro1() / set_refcount_ro1()"]
        ro2["get_refcount_ro2() / set_refcount_ro2()"]
        ro3["get_refcount_ro3() / set_refcount_ro3()"]
        ro6["get_refcount_ro6() / set_refcount_ro6()"]
    end

    RefcountTable --> RefcountBlocks
    RefcountBlocks --> get_refcount
    RefcountBlocks --> set_refcount
    get_refcount --> ro0
    get_refcount --> ro1
    get_refcount --> ro2
    get_refcount --> ro3
    get_refcount --> ro6
    set_refcount --> ro0
    set_refcount --> ro1
    set_refcount --> ro2
    set_refcount --> ro3
    set_refcount --> ro6
```

Sources:
- [block/qcow2-refcount.c:67-186]()

---

### Snapshots

QCOW2 supports multiple incremental snapshots stored internally. Snapshot management is implemented in `block/qcow2-snapshot.c`. Snapshots consist of metadata describing disk states, copy-on-write clusters preserving prior data, and optional embedded VM state.

Sources:
- [block/qcow2.c:49-58]()

---

### Compression

QCOW2 supports compression of individual clusters using zlib or zstd algorithms. Compressed clusters are flagged by `QCOW_OFLAG_COMPRESSED` [block/qcow2.h:78](). Reads decompress compressed clusters transparently via `qcow2_co_preadv_compressed()` [block/qcow2.c:77-83]().

Sources:
- [block/qcow2.c:77-84]()
- [block/qcow2.h:78]()

---

### Encryption

QCOW2 supports AES-CBC and LUKS encryption methods [block/qcow2.h:40-42]().
- Encryption headers are stored as extensions in the QCOW2 file.
- `qcow2_crypto_hdr_read_func()` and `qcow2_crypto_hdr_write_func()` read and write encryption metadata [block/qcow2.c:98-181]().
- The `QCryptoBlock` interface handles cryptographic operations.

Sources:
- [block/qcow2.c:44]()
- [block/qcow2.c:98-181]()
- [block/qcow2.h:40-43]()

---

### Dirty Bitmaps

QCOW2 supports dirty bitmaps to track modified blocks for incremental backups or migration efficiency.
- Bitmaps are managed as QCOW2 extensions flagged by `QCOW2_EXT_MAGIC_BITMAPS` [block/qcow2.c:74]().
- Represented internally as `BdrvDirtyBitmap` objects associated with the image [block/qcow2-bitmap.c:93]() and defined in `block/dirty-bitmap.c` [block/dirty-bitmap.c:33-57]().
- Granularity and bitmap sizes are validated via `check_constraints_on_bitmap()` [block/qcow2-bitmap.c:162-207]().

Sources:
- [block/qcow2.c:74]()
- [block/dirty-bitmap.c:33-57]()
- [block/qcow2-bitmap.c:162-207]()

---

### Performance Configuration Options

QCOW2 supports several runtime and creation-time options for tuning:

| Option | Description | Default | Reference |
|---|---|---|---|
| `lazy-refcounts` | Delays refcount updates for write performance | Off | [block/qcow2.h:133]() |
| `cache-size` | Total memory allocated for metadata caching | Auto | [block/qcow2.h:149]() |
| `l2-cache-size` | Size limit for L2 table cache | 32MB Linux / 8MB elsewhere | [block/qcow2.h:122-125]() |
| `refcount-cache-size` | Size limit for refcount block cache | Auto | [block/qcow2.h:152]() |

Sources:
- [block/qcow2.h:121-154]()

---

## 5.2.2 VMDK Format

The VMDK (Virtual Machine Disk) format is supported through the driver in `block/vmdk.c`.
- Supports VMDK versions 3 and 4 as identified by `VMDK3_MAGIC` and `VMDK4_MAGIC` [block/vmdk.c:40-41]().
- Features compression (`VMDK4_COMPRESSION_DEFLATE`), zeroed-grain optimization (`VMDK4_FLAG_ZERO_GRAIN`), and sparse allocation [block/vmdk.c:42-47]().
- Extents allow composing multiple image files tracked by `BDRVVmdkState` [block/vmdk.c:166-178]().

Sources:
- [block/vmdk.c:40-64]()
- [block/vmdk.c:166-178]()
- [block/vmdk.c:205-216]()

---

## 5.2.3 VPC / VHD Format

The Connectix / Microsoft Virtual PC and Microsoft Hyper-V VHD format is implemented in `block/vpc.c`.
- Supports fixed, dynamic, and differencing disk types (`vhd_type`) [block/vpc.c:45-49]().
- Implements CHS geometry and size fields parsing via `VHDFooter` and `VHDDynDiskHeader` [block/vpc.c:64-133]().
- Manages the Block Allocation Table (BAT) in `BDRVVPCState` [block/vpc.c:137-160]().

Sources:
- [block/vpc.c:45-135]()
- [block/vpc.c:137-160]()

---

## 5.2.4 VHDX Format

QEMU supports the Microsoft VHDX format, a newer variant used by Hyper-V, implemented in `block/vhdx.c` and auxiliary files (`block/vhdx-log.c`). It features modern metadata headers, log-based updates, and robustness against corruption.

Sources:
- [block/vhdx.c]()
- [block/vhdx-log.c]()

---

## 5.2.5 QED Format

The QEMU Enhanced Disk format (QED) is an alternative sparse format implemented in `block/qed.c`.
- Uses a cluster table structure (`QEDHeader`) [block/qed.c:36]().
- Supports backing files and sparse allocation with validation helpers like `qed_is_cluster_size_valid()` [block/qed.c:150-160]().

Sources:
- [block/qed.c:33-45]()
- [block/qed.c:150-160]()

---

## 5.2.6 Parallels Disk Format

The Parallels format is supported via `block/parallels.c`.
- Identified by `HEADER_MAGIC` (`"WithoutFreeSpace"`) [block/parallels.c:50]() and version fields [block/parallels.c:52]().
- Uses a Block Allocation Table (BAT) and block status tracking via `block_status()` [block/parallels.c:162-189]().
- State is managed via `BDRVParallelsState`.

Sources:
- [block/parallels.c:50-87]()
- [block/parallels.c:162-189]()

---

## 5.2.7 Raw Disk Format

The raw format represents a direct mapping of disk sectors to file offsets without metadata or internal indexing structures, handled by QEMU’s generic block backend with minimal overhead.

Sources:
- [block/block_int.h]()

---

# Summary Table of Supported Disk Image Formats

| Format | Feature Highlights | File(s) |
|---|---|---|
| QCOW2 | Snapshots, COW, compressed clusters, encryption, dirty bitmaps | `block/qcow2.c`, `block/qcow2-refcount.c`, `block/qcow2-cluster.c`, `block/qcow2-bitmap.c` |
| VMDK | Compression, extents, zeroed grain | `block/vmdk.c` |
| VPC/VHD | Fixed/dynamic/differencing, BAT | `block/vpc.c` |
| VHDX | Modern metadata, log-based updates | `block/vhdx.c`, `block/vhdx-log.c` |
| QED | Simplified sparse format | `block/qed.c` |
| Parallels | BAT and bitmap, preallocation modes | `block/parallels.c` |
| Raw | Direct sector mapping | Core block layer |

Sources:
- [block/qcow2.c:1-95]()
- [block/vmdk.c:40-64]()
- [block/vpc.c:45-135]()
- [block/qed.c:33-45]()
- [block/parallels.c:50-87]()

---

# Page: Network Block Device (NBD)

# Network Block Device (NBD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/export/export.c](block/export/export.c)
- [block/export/meson.build](block/export/meson.build)
- [block/export/vduse-blk.c](block/export/vduse-blk.c)
- [block/nbd.c](block/nbd.c)
- [blockdev-nbd.c](blockdev-nbd.c)
- [docs/index.rst](docs/index.rst)
- [docs/tools/qemu-img.rst](docs/tools/qemu-img.rst)
- [docs/tools/qemu-nbd.rst](docs/tools/qemu-nbd.rst)
- [docs/tools/qemu-storage-daemon.rst](docs/tools/qemu-storage-daemon.rst)
- [docs/user/main.rst](docs/user/main.rst)
- [include/block/export.h](include/block/export.h)
- [include/block/nbd.h](include/block/nbd.h)
- [include/qemu-io.h](include/qemu-io.h)
- [nbd/client-connection.c](nbd/client-connection.c)
- [nbd/client.c](nbd/client.c)
- [nbd/common.c](nbd/common.c)
- [nbd/meson.build](nbd/meson.build)
- [nbd/nbd-internal.h](nbd/nbd-internal.h)
- [nbd/server.c](nbd/server.c)
- [nbd/trace-events](nbd/trace-events)
- [qapi/block-export.json](qapi/block-export.json)
- [qemu-img-cmds.hx](qemu-img-cmds.hx)
- [qemu-img.c](qemu-img.c)
- [qemu-io-cmds.c](qemu-io-cmds.c)
- [qemu-io.c](qemu-io.c)
- [qemu-nbd.c](qemu-nbd.c)
- [scsi/qemu-pr-helper.c](scsi/qemu-pr-helper.c)
- [storage-daemon/qemu-storage-daemon.c](storage-daemon/qemu-storage-daemon.c)
- [stubs/blk-exp-close-all.c](stubs/blk-exp-close-all.c)
- [subprojects/libvduse/include/atomic.h](subprojects/libvduse/include/atomic.h)
- [subprojects/libvduse/include/compiler.h](subprojects/libvduse/include/compiler.h)
- [subprojects/libvduse/libvduse.c](subprojects/libvduse/libvduse.c)
- [subprojects/libvduse/libvduse.h](subprojects/libvduse/libvduse.h)
- [subprojects/libvduse/meson.build](subprojects/libvduse/meson.build)
- [tests/qemu-iotests/004.out](tests/qemu-iotests/004.out)
- [tests/qemu-iotests/021.out](tests/qemu-iotests/021.out)
- [tests/qemu-iotests/072.out](tests/qemu-iotests/072.out)
- [tests/qemu-iotests/tests/qemu-img-bitmaps](tests/qemu-iotests/tests/qemu-img-bitmaps)
- [tests/qemu-iotests/tests/qemu-img-bitmaps.out](tests/qemu-iotests/tests/qemu-img-bitmaps.out)
- [tests/qemu-iotests/tests/qemu-nbd-snapshots](tests/qemu-iotests/tests/qemu-nbd-snapshots)
- [tests/qemu-iotests/tests/qemu-nbd-snapshots.out](tests/qemu-iotests/tests/qemu-nbd-snapshots.out)

</details>



## Purpose and Scope

The Network Block Device (NBD) protocol enables block device access over a network. QEMU implements both server and client components of the NBD protocol, which allows it to:

1. **Export block devices** as an NBD server—either via the standalone `qemu-nbd` utility or from within a running QEMU instance through QMP commands.
2. **Connect to remote NBD servers** as a client, treating remote resources as local block device backends.
3. **Support Block Jobs**—such as `mirror`, `backup`, `commit`, and `stream`—leveraging NBD to transport data and coordinate storage synchronization.

QEMU’s NBD implementation integrates deeply with its block layer, enabling complex storage operations and live migration through networked block exports.

Sources: [block/nbd.c:1-29](), [nbd/server.c:1-18](), [qemu-nbd.c:1-23]()

## Architecture Overview

QEMU’s NBD implementation consists of distinct server and client modules that fully implement the NBD protocol. This enables network-based block device exports and remote block device usage within QEMU.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "NBD Server Components"
        NBDExport["NBDExport<br/>nbd/server.c"]
        NBDClient["NBDClient<br/>nbd/server.c"]
        BlockExport["BlockExport<br/>block/export.h"]
    end
    
    subgraph "NBD Client Components"
        BDRVNBDState["BDRVNBDState<br/>block/nbd.c"]
        NBDClientConnection["NBDClientConnection<br/>nbd/client-connection.c"]
        NBDClientRequest["NBDClientRequest<br/>block/nbd.c"]
    end
    
    subgraph "Protocol Layer"
        NBDRequest["NBDRequest struct<br/>block/nbd.h"]
        NBDReply["NBDReply union<br/>block/nbd.h"]
        NBDOptionReply["NBDOptionReply struct<br/>nbd/server.c"]
    end
    
    subgraph "Utilities"
        QemuNBD["qemu-nbd utility<br/>qemu-nbd.c"]
        QemuImg["qemu-img utility<br/>qemu-img.c"]
        StorageDaemon["Storage Daemon<br/>storage-daemon/qemu-storage-daemon.c"]
    end
    
    NBDExport -->|inherits| BlockExport
    NBDExport -->|manages| NBDClient
    BDRVNBDState -->|contains| NBDClientConnection
    BDRVNBDState -->|manages| NBDClientRequest
    NBDClient -->|processes| NBDRequest
    NBDRequest -->|produces| NBDReply
    
    QemuNBD -->|creates| NBDExport
    QemuImg -->|can target| BDRVNBDState
    StorageDaemon -->|uses| BlockExport
```

Sources: [nbd/server.c:88-158](), [nbd/server.c:189-196](), [block/nbd.c:68-109](), [qemu-nbd.c:1-23]()

## Block Jobs and NBD Integration

QEMU performs complex block operations through block jobs, frequently using NBD to transport or synchronize data between source and destination images.

### Mirroring and Synchronization

The **mirror** block job synchronizes a source disk image to a target, optionally enabling live replication of guest writes. It supports different sync modes and uses an intricate I/O tracking mechanism to handle concurrent accesses.

#### Key Components

- `MirrorBlockJob`: Primary struct maintaining mirroring state, managing source and destination backends, synchronization buffers, and status [block/mirror.c:41-98]().

- `MirrorOp`: Represents in-flight mirror I/O operations that ensure serialization and conflict avoidance during live mirroring [block/mirror.c:107-128]().

- `mirror_wait_on_conflicts()`: Coordinates request dispatch to preserve data correctness by waiting on overlapping operations [block/mirror.c:149-200]().

Sources: [block/mirror.c:41-128](), [block/mirror.c:149-200]()

### Backup, Commit, and Stream

- **Backup job**: Enables creating consistent point-in-time copies of block devices. NBD is often the target protocol for drive backup operations using `BlockdevOptionsNbd` [qapi/block-core.json:4486-4513]().

- **Commit job**: Consolidates changes from a higher-layer image into its backing (base) file. This uses block backend mechanisms to merge data [block/block-backend.c:1-11]().

- **Stream job**: Transfers data from backing files into the active layer, useful for pre-populating or restoring images [qapi/block-core.json:2880-2921]().

Sources: [qapi/block-core.json:4486-4513](), [qapi/block-core.json:2880-2921](), [block/block-backend.c:1-11]()

## NBD Server Implementation

The NBD server in QEMU exports block devices over the network and manages client connections, handling I/O requests according to the NBD protocol negotiation and operation phases.

### Key Server Structures and Concepts

#### `NBDExport`

The `NBDExport` struct inherits from `BlockExport` and represents an exported block device. It maintains export-specific data such as export name, size, client list, and exported metadata like allocation depth and dirty bitmaps.

| Field               | Description                                      |
|---------------------|------------------------------------------------|
| `common`            | Base `BlockExport` object                        |
| `name`              | Export name used in negotiation                  |
| `description`       | Human-readable export description                 |
| `size`              | Exported block device size in bytes               |
| `nbdflags`          | Flags defining export capabilities                |
| `clients`           | List of connected `NBDClient` instances           |
| `eject_notifier_blk`| Block device notifier (e.g. for eject events)     |
| `export_bitmaps`    | Array of pointers to dirty bitmaps                 |
| `nr_export_bitmaps` | Number of exported dirty bitmaps                    |
| `allocation_depth`  | Whether export includes cluster allocation depth   |

Defined in: [nbd/server.c:88-104]()

#### `NBDClient`

Represents a client connected to an NBD export, managing connection state, TLS credentials, negotiation phase data, and synchronization primitives (mutexes, coroutines).

Key fields include TLS credentials, negotiated metadata contexts, and state flags controlling request handling.

Defined in: [nbd/server.c:124-158]()

### Server Operation Flow

- Clients connect and negotiate options including export selection, metadata context setup, and TLS security.
- Server sends replies using structured headers (`NBDOptionReply`) and processes requests mapped to QEMU's block backend interface.
- Error and status messages are handled through specialized negotiation functions like `nbd_negotiate_send_rep_verr`.

Sources: [nbd/server.c:88-158](), [nbd/server.c:225-248]()

## NBD Client Implementation

The NBD client, implemented as a block driver (`block/nbd.c`), enables QEMU to connect to remote NBD servers and use their exports as block backends.

### Key Client Structure: `BDRVNBDState`

`BDRVNBDState` maintains client connection state, request tracking, IO channel, TLS details, and reconnection management.

| Field                | Description                                                 |
|----------------------|-------------------------------------------------------------|
| `ioc`                | Current QIOChannel for I/O                                  |
| `info`               | NBD export info parameters                                  |
| `requests_lock`      | Mutex protecting request state                              |
| `state`              | Client connection state (`NBDClientState` enum)             |
| `free_sema`          | Semaphore counting free request slots                       |
| `requests[]`         | Array tracking outstanding requests                         |
| `reconnect_delay_timer`| Timer triggering reconnect attempts                        |
| `send_mutex`         | Mutex serializing send operations                           |
| `receive_mutex`      | Mutex serializing receive operations                        |
| `open_timer`         | Timer enforcing open timeout                                |
| `bs`                 | Associated BlockDriverState                                 |
| `reconnect_delay`    | Delay between reconnect attempts                            |
| `conn`               | Pointer to connection management object                     |

Defined in: [block/nbd.c:68-109]()

### Client Connection Lifecycle

```mermaid
graph LR
    subgraph "Block Driver Interface"
        BDRVNBDState["BDRVNBDState struct<br/>block/nbd.c"]
        nbd_open["nbd_open()"]
        nbd_client_co_preadv["nbd_client_co_preadv()"]
    end
    
    subgraph "Connection Management"
        NBDClientConnection["NBDClientConnection struct<br/>nbd/client-connection.c"]
        nbd_co_establish_connection["nbd_co_establish_connection()"]
        reconnect_timer["reconnect_delay_timer_cb()"]
    end
    
    BDRVNBDState --> NBDClientConnection
    nbd_open --> nbd_co_establish_connection
    BDRVNBDState --> reconnect_timer
    reconnect_timer --> nbd_co_establish_connection
```

Sources: [block/nbd.c:68-109](), [block/nbd.c:164-178](), [block/nbd.c:194-207]()

- The client supports automatic reconnect on failure using states like `NBD_CLIENT_CONNECTING_WAIT`.
- Reconnection attempts are delayed using a timer and handled in `reconnect_delay_timer_cb`.
- Requests and replies are tracked using cookies and coroutines for asynchronous I/O.

Sources: [block/nbd.c:68-109]()

## Protocol Implementation

The NBD protocol in QEMU supports advanced negotiation, metadata contexts, and enhanced reply formats.

### Message Structs and Metadata

- **NBDRequestData**: Server-side structure maintaining reference to client, data buffer, and request completion status during I/O processing [nbd/server.c:82-86]().
- **NBDMetaContexts**: Represents negotiated metadata contexts such as allocation info or dirty bitmaps for clients [nbd/server.c:113-122]().
- **NBDOptionReply**: Header structure used during negotiation to reply to client options [nbd/server.c:189-196]().

### Meta Contexts Identifiers

Metadata contexts used with `NBD_OPT_SET_META_CONTEXT`:

| ID                          | Context Description                                             |
|-----------------------------|----------------------------------------------------------------|
| `NBD_META_ID_BASE_ALLOCATION` (0) | Standard allocation/hole context                              |
| `NBD_META_ID_ALLOCATION_DEPTH` (1)| QEMU-specific allocation depth context                        |
| `NBD_META_ID_DIRTY_BITMAP` (2)     | Base ID for QEMU dirty bitmaps, each bitmap uses an offset   |

Sources: [nbd/server.c:32-35](), [nbd/server.c:113-122](), [nbd/server.c:82-86](), [nbd/server.c:189-196]()

## Security and TLS

QEMU’s NBD implementation integrates with the `QCryptoTLSCreds` framework, offering encrypted transport and client validation.

- **Server TLS**: `NBDClient` tracks TLS credentials (`tlscreds`) and authorization information (`tlsauthz`) to verify client certificates [nbd/server.c:132-134]().
- **Client TLS**: `BDRVNBDState` stores TLS credentials and hostname overrides for client connections [block/nbd.c:102-104]().
- **Handshake Timeout**: The server disconnects slow clients exceeding `handshake_max_secs` during negotiation [nbd/server.c:134]().

Sources: [nbd/server.c:132-134](), [block/nbd.c:102-104]()

## qemu-img Utility and NBD

The `qemu-img` utility facilitates offline manipulation of disk images, including those accessed via NBD.

- Supports commands like `commit`, `backup`, and `stream` that interact with block devices, potentially over NBD.
- Supports shared mode and various image format options for enhanced interoperability.
- Integrates with the block job API to execute complex block operations using NBD transports.

Sources: [qemu-img.c:1-232](), [qemu-img-cmds.hx:1-102]()

## Storage Daemon

The QEMU Storage Daemon (`storage-daemon/qemu-storage-daemon.c`) can export block devices over various protocols, including NBD.

- Manages block backends and exports via a modular system.
- Supports configuring block devices using blockdev syntax with export options for NBD.
- Can run as a long-lived daemon, providing multi-client NBD exports with authorization and TLS support.

Sources: [blockdev-nbd.c:1-226]()

---

# References and Source Files

- `block/nbd.c`: NBD client block driver and connection management.
- `nbd/server.c`: NBD server side implementation and protocol negotiation.
- `qemu-nbd.c`: Standalone NBD server utility.
- `nbd/client.c`: NBD protocol client negotiation.
- `include/block/nbd.h`: NBD protocol message struct definitions.
- `blockdev-nbd.c`: Serving QEMU block devices via NBD server.
- `qemu-img.c` and `qemu-img-cmds.hx`: qemu-img disk image utility with block job commands.
- `storage-daemon/qemu-storage-daemon.c`: QEMU storage daemon implementing block exports including NBD.
- `nbd/trace-events`: Tracing events for NBD operations.

Sources: All cited line ranges above.

---

# Page: Block Device Testing

# Block Device Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/amend.c](block/amend.c)
- [tests/qemu-iotests/005](tests/qemu-iotests/005)
- [tests/qemu-iotests/030](tests/qemu-iotests/030)
- [tests/qemu-iotests/030.out](tests/qemu-iotests/030.out)
- [tests/qemu-iotests/040](tests/qemu-iotests/040)
- [tests/qemu-iotests/040.out](tests/qemu-iotests/040.out)
- [tests/qemu-iotests/041](tests/qemu-iotests/041)
- [tests/qemu-iotests/041.out](tests/qemu-iotests/041.out)
- [tests/qemu-iotests/055](tests/qemu-iotests/055)
- [tests/qemu-iotests/055.out](tests/qemu-iotests/055.out)
- [tests/qemu-iotests/093](tests/qemu-iotests/093)
- [tests/qemu-iotests/093.out](tests/qemu-iotests/093.out)
- [tests/qemu-iotests/118](tests/qemu-iotests/118)
- [tests/qemu-iotests/118.out](tests/qemu-iotests/118.out)
- [tests/qemu-iotests/139](tests/qemu-iotests/139)
- [tests/qemu-iotests/139.out](tests/qemu-iotests/139.out)
- [tests/qemu-iotests/141](tests/qemu-iotests/141)
- [tests/qemu-iotests/141.out](tests/qemu-iotests/141.out)
- [tests/qemu-iotests/155](tests/qemu-iotests/155)
- [tests/qemu-iotests/155.out](tests/qemu-iotests/155.out)
- [tests/qemu-iotests/220](tests/qemu-iotests/220)
- [tests/qemu-iotests/220.out](tests/qemu-iotests/220.out)
- [tests/qemu-iotests/238](tests/qemu-iotests/238)
- [tests/qemu-iotests/238.out](tests/qemu-iotests/238.out)
- [tests/qemu-iotests/240](tests/qemu-iotests/240)
- [tests/qemu-iotests/240.out](tests/qemu-iotests/240.out)
- [tests/qemu-iotests/245](tests/qemu-iotests/245)
- [tests/qemu-iotests/245.out](tests/qemu-iotests/245.out)
- [tests/qemu-iotests/295](tests/qemu-iotests/295)
- [tests/qemu-iotests/295.out](tests/qemu-iotests/295.out)
- [tests/qemu-iotests/296](tests/qemu-iotests/296)
- [tests/qemu-iotests/296.out](tests/qemu-iotests/296.out)
- [tests/qemu-iotests/check](tests/qemu-iotests/check)
- [tests/qemu-iotests/common.filter](tests/qemu-iotests/common.filter)
- [tests/qemu-iotests/common.rc](tests/qemu-iotests/common.rc)
- [tests/qemu-iotests/iotests.py](tests/qemu-iotests/iotests.py)
- [tests/qemu-iotests/testenv.py](tests/qemu-iotests/testenv.py)
- [tests/qemu-iotests/testrunner.py](tests/qemu-iotests/testrunner.py)

</details>



Block device testing in QEMU ensures the reliability and correctness of the block layer, image formats, and I/O paths. The testing infrastructure is primarily composed of the **qemu-iotests** suite, supplemented by unit tests and functional tests.

| Level | Location | Scope |
|------------------------|---------------------|-----------------------------------------------------------|
| Integration (`qemu-iotests`) | `tests/qemu-iotests/` | Image formats, protocols, block jobs, end-to-end I/O |
| Unit tests | `tests/unit/` | Specific block layer internals (drain, iothread, coroutines) |
| Functional tests | `tests/functional/` | Full machine boot with block devices |

For the block layer architecture being tested, see page 5.1. For specific image formats, see page 5.2. For block jobs (mirror, backup, commit, stream), see page 5.3.

---

## Testing Ecosystem Overview

The following diagram bridges natural language functional concepts to code entities within `tests/qemu-iotests/`, showing how orchestration classes and scripts invoke tools and drivers.

```mermaid
graph TB
    subgraph "Orchestration Space [tests/qemu-iotests/]"
        Check["check (script)"]
        TestRunner["TestRunner [testrunner.py]"]
        TestEnv["TestEnv [testenv.py]"]
        IoTestsPy["iotests.py [QMPTestCase]"]
        CommonRc["common.rc [Bash]"]
    end

    subgraph "Binary Execution Space"
        QImg["qemu_img_wrapper() [common.rc]"]
        QIo["_qemu_io_wrapper() [common.rc]"]
        QNbd["_qemu_nbd_wrapper() [common.rc]"]
        QVm["VM() [iotests.py]"]
    end

    subgraph "Core Block Layer Space"
        BlockC["block.c"]
        BlockIo["block/io.c"]
        BlkBackend["block/block-backend.c"]
    end

    Check -->|instantiates| TestRunner
    TestRunner -->|enters context| TestEnv
    TestRunner -->|invokes tests| IoTestsPy
    Check -->|sources| CommonRc
    
    IoTestsPy -->|qemu_img| QImg
    IoTestsPy -->|qemu_io| QIo
    CommonRc -->|qemu-nbd| QNbd
    IoTestsPy -->|launch VM| QVm

    QImg --> BlockC
    QIo --> BlockIo
    QVm --> BlkBackend
```

Sources: `[tests/qemu-iotests/check:1-30]`, `[tests/qemu-iotests/testrunner.py:110-134]`, `[tests/qemu-iotests/testenv.py:59-105]`, `[tests/qemu-iotests/iotests.py:44-50]`, `[tests/qemu-iotests/common.rc:207-250]()`

---

## qemu-iotests Framework Architecture

The qemu-iotests framework combines Python and Bash scripts with QEMU binaries to conduct extensive tests on block I/O.

### Test Discovery and Environment Setup

- **`check` script (`tests/qemu-iotests/check`)**: Discovers tests, parses command-line arguments (such as image formats, protocols, debug mode, and parallel jobs), and orchestrates test execution `[tests/qemu-iotests/check:44-138]()`.
- **`TestEnv` class (`tests/qemu-iotests/testenv.py`)**: Manages the system environment and configuration variables (`IMGFMT`, `IMGPROTO`, `CACHEMODE`, `AIOMODE`), initializes temporary scratch directories (`TEST_DIR`, `SOCK_DIR`), and locates QEMU binary paths `[tests/qemu-iotests/testenv.py:59-184]()`.
- **`TestRunner` class (`tests/qemu-iotests/testrunner.py`)**: Coordinates test execution, supporting multiprocessing via `Pool` and `TestRunner.proc_run_test`, calculates elapsed times using `LastElapsedTime`, and formats outputs `[tests/qemu-iotests/testrunner.py:110-134]()`.

### Python Test Modules and Wrappers

- **`iotests.py` (`tests/qemu-iotests/iotests.py`)**: Provides core Python wrappers and test case classes such as `QMPTestCase`. It defines functions like `qemu_tool_popen()` and `qemu_tool_pipe_and_status()` to execute tools like `qemu-img` and `qemu-io` `[tests/qemu-iotests/iotests.py:44-170]()`.
- It includes argument preparation helpers such as `qemu_img_create_prepare_args()` to handle format-specific options (`IMGOPTS`) and encryption secrets (`IMGKEYSECRET`) `[tests/qemu-iotests/iotests.py:171-190]()`.

### Bash Test Scripts and Helpers

- **`common.rc` (`tests/qemu-iotests/common.rc`)**: Wraps binary executions (`_qemu_img_wrapper`, `_qemu_io_wrapper`, `_qemu_nbd_wrapper`) and provides raw disk image manipulation utilities such as `poke_file`, `poke_file_le`, `peek_file_le`, and `disk_usage` `[tests/qemu-iotests/common.rc:73-147]()`.
- **`common.filter` (`tests/qemu-iotests/common.filter`)**: Applies regex filters to normalize test outputs across different environments `[tests/qemu-iotests/common.filter:1-129]()`.

Sources: `[tests/qemu-iotests/check:1-138]()`, `[tests/qemu-iotests/testenv.py:59-184]()`, `[tests/qemu-iotests/testrunner.py:110-134]()`, `[tests/qemu-iotests/iotests.py:44-190]()`, `[tests/qemu-iotests/common.rc:73-250]()`, `[tests/qemu-iotests/common.filter:1-129]()`

---

## Data Flow in I/O Testing

The following sequence diagram illustrates the detailed execution path and code entities involved in running a block I/O test case from orchestration to output normalization.

```mermaid
sequenceDiagram
    participant Check as "check [check]"
    participant Runner as "TestRunner [testrunner.py]"
    participant TestScript as "Test Module [e.g. 041.py]"
    participant RC as "Wrapper [common.rc / iotests.py]"
    participant QTool as "QEMU Binary [qemu-io / QMP VM]"
    participant Filter as "Filter [common.filter]"

    Check->>Runner: "run_tests_pool()"
    Runner->>TestScript: "proc_run_test()"
    TestScript->>RC: Invoke image creation / QMP command
    RC->>QTool: Execute operation on block graph
    QTool-->>RC: Return stdout/stderr and exit status
    RC-->>TestScript: Return raw output
    TestScript->>Filter: Normalize output via filter functions
    Filter-->>Runner: Return sanitized test results
    Runner-->>Check: Complete test run suite
```

Sources: `[tests/qemu-iotests/check:1-30]()`, `[tests/qemu-iotests/testrunner.py:110-134]()`, `[tests/qemu-iotests/iotests.py:144-170]()`, `[tests/qemu-iotests/common.rc:207-250]()`, `[tests/qemu-iotests/common.filter:1-80]()`

---

## Test Patterns and Coverage

The test suite contains numerous test scripts targeting specific block layer subsystems and edge cases:

### Image Streaming (`030`)
- **File:** `tests/qemu-iotests/030`
- **Scope:** Tests `block-stream` operations, backing chain traversal, intermediate node streaming (`mid`), pause/resume mechanics, and no-op handling `[tests/qemu-iotests/030:56-138]()`.

### Image Mirroring (`041`)
- **File:** `tests/qemu-iotests/041`
- **Scope:** Tests `drive-mirror` and related operations, verifying synchronization completion, job cancellation (`test_cancel`, `test_cancel_after_ready`), pausing (`test_pause`), small buffers, and implicit node insertion `[tests/qemu-iotests/041:65-177]()`.

### Image Commit (`040`)
- **File:** `tests/qemu-iotests/040`
- **Scope:** Tests `block-commit` across backing chains (e.g., `mid` to `backing`), node-name based commits (`test_commit_node`), and simultaneous filter insertions with abrupt shutdowns (`test_commit_with_filter_and_quit`) `[tests/qemu-iotests/040:61-142]()`.

### Backup Operations (`055`)
- **File:** `tests/qemu-iotests/055`
- **Scope:** Tests `drive-backup` and `blockdev-backup`, verifying job cancellation, pause/resume behavior, and target size validation (`test_small_target`, `test_large_target`) `[tests/qemu-iotests/055:68-147]()`.

### Blockdev Reopen (`245`)
- **File:** `tests/qemu-iotests/245`
- **Scope:** Tests the QMP `blockdev-reopen` command, ensuring correct validation of immutable vs mutable options (e.g., `driver`, `node-name`, `filename`) and graph consistency `[tests/qemu-iotests/245:91-160]()`.

### Media Change and Tray Management (`118`)
- **File:** `tests/qemu-iotests/118`
- **Scope:** Tests monitor commands for tray opening/closing (`blockdev-open-tray`, `blockdev-close-tray`), ejection (`eject`), and medium replacement (`blockdev-change-medium`) across IDE, SCSI, and floppy device models `[tests/qemu-iotests/118:76-145]()`.

Sources: `[tests/qemu-iotests/030:56-138]()`, `[tests/qemu-iotests/041:65-177]()`, `[tests/qemu-iotests/040:61-142]()`, `[tests/qemu-iotests/055:68-147]()`, `[tests/qemu-iotests/245:91-160]()`, `[tests/qemu-iotests/118:76-145]()`

---

## Output Normalization

To achieve reproducible test results across different host environments, outputs are sanitized through shell and Python filters:

| Filter Function | Purpose | Implementation Details |
|-----------------------|--------------------------------|--------------------------------------------------------|
| `_filter_testdir` | Path agnosticism | Replaces real `TEST_DIR` and `SOCK_DIR` paths with placeholders `[tests/qemu-iotests/common.filter:43-49]()`. |
| `_filter_imgfmt` | Format agnosticism | Replaces actual image format instances with `IMGFMT` `[tests/qemu-iotests/common.filter:51-55]()`. |
| `_filter_qmp` | JSON stability | Masks volatile timestamps and normalizes QMP version info `[tests/qemu-iotests/common.filter:96-103]()`. |
| `_filter_qemu_io` | Performance normalization | Removes exact throughput rates and timing metrics from `qemu-io` output `[tests/qemu-iotests/common.filter:73-79]()`. |

Sources: `[tests/qemu-iotests/common.filter:43-103]()`

---

## Summary

QEMU's block device testing framework is a comprehensive integration test suite combining:
- Orchestration scripts (`check`, `TestRunner`, `TestEnv`)
- Python and Bash helper libraries (`iotests.py`, `common.rc`, `common.filter`)
- Targeted test modules covering block jobs (`030`, `041`, `040`, `055`), runtime configuration (`245`), and device emulation (`118`).

This architecture guarantees robust regression testing across diverse storage formats and asynchronous I/O configurations.

Sources Summary:  
`[tests/qemu-iotests/check:1-138]()`,  
`[tests/qemu-iotests/iotests.py:44-190]()`,  
`[tests/qemu-iotests/common.rc:73-250]()`,  
`[tests/qemu-iotests/common.filter:1-129]()`,  
`[tests/qemu-iotests/testrunner.py:110-134]()`,  
`[tests/qemu-iotests/testenv.py:59-184]()`,  
`[tests/qemu-iotests/030:56-138]()`,  
`[tests/qemu-iotests/041:65-177]()`,  
`[tests/qemu-iotests/040:61-142]()`,  
`[tests/qemu-iotests/055:68-147]()`,  
`[tests/qemu-iotests/118:76-145]()`,  
`[tests/qemu-iotests/245:91-160]()`.

---

# Page: Machine Platform Emulation

# Machine Platform Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/arm/sbsa.rst](docs/system/arm/sbsa.rst)
- [docs/system/arm/virt.rst](docs/system/arm/virt.rst)
- [docs/system/s390x/secure-ipl.rst](docs/system/s390x/secure-ipl.rst)
- [hw/acpi/aml-build.c](hw/acpi/aml-build.c)
- [hw/acpi/bios-linker-loader.c](hw/acpi/bios-linker-loader.c)
- [hw/acpi/pci-bridge-stub.c](hw/acpi/pci-bridge-stub.c)
- [hw/acpi/pci-bridge.c](hw/acpi/pci-bridge.c)
- [hw/acpi/pci.c](hw/acpi/pci.c)
- [hw/arm/sbsa-ref.c](hw/arm/sbsa-ref.c)
- [hw/arm/virt-acpi-build.c](hw/arm/virt-acpi-build.c)
- [hw/arm/virt.c](hw/arm/virt.c)
- [hw/core/machine.c](hw/core/machine.c)
- [hw/i386/acpi-build.c](hw/i386/acpi-build.c)
- [hw/i386/pc.c](hw/i386/pc.c)
- [hw/i386/pc_piix.c](hw/i386/pc_piix.c)
- [hw/i386/pc_q35.c](hw/i386/pc_q35.c)
- [hw/s390x/s390-virtio-ccw.c](hw/s390x/s390-virtio-ccw.c)
- [include/hw/acpi/acpi-defs.h](include/hw/acpi/acpi-defs.h)
- [include/hw/acpi/aml-build.h](include/hw/acpi/aml-build.h)
- [include/hw/acpi/bios-linker-loader.h](include/hw/acpi/bios-linker-loader.h)
- [include/hw/acpi/pci.h](include/hw/acpi/pci.h)
- [include/hw/arm/virt.h](include/hw/arm/virt.h)
- [include/hw/i386/pc.h](include/hw/i386/pc.h)
- [include/hw/s390x/s390-virtio-ccw.h](include/hw/s390x/s390-virtio-ccw.h)

</details>



Machine platform emulation in QEMU delivers fully virtual hardware platforms tailored for guest operating systems. Each machine type embodies a complete hardware setup, which includes CPU cores, memory arrangements, chipsets, interrupt controllers, and peripheral devices. QEMU provides machine platforms spanning various CPU architectures including x86 (PC), ARM (virt), PowerPC (sPAPR and PowerNV), RISC-V (virt), LoongArch, and s390x (virtio-ccw).

This page offers a high-level overview of the architecture and organization of machine platform emulation. Detailed technical descriptions of each platform and specific features are provided through child pages referenced herein. For CPU core emulation details, refer to [CPU Architecture Emulation](#4), and for device emulation concepts see [Device Virtualization](#7).

---

## Machine Type Architecture

QEMU’s machine emulation implements an object-oriented design, centering around the `MachineClass` and `MachineState` abstractions. `MachineClass` defines the platform-specific behaviors, properties, and lifecycle callbacks, while `MachineState` captures the runtime state and configuration.

### Machine Class and State Hierarchy

The hierarchy typically has the generic `MachineClass` and `MachineState` at its root, with architecture/platform-specific subclasses extending these:

Title: Machine Platform Class and State Hierarchy
```mermaid
graph TB
    subgraph "Base Implementation (hw/core/machine.c)"
        MachineClass["MachineClass<br/>(platform behavior & properties)"]
        MachineState["MachineState<br/>(runtime machine state)"]
    end
    
    subgraph "Platform-Specific Extensions"
        PCMachineClass["PCMachineClass<br/>(include/hw/i386/pc.h)"]
        PCMachineState["PCMachineState<br/>(include/hw/i386/pc.h)"]

        VirtMachineState["VirtMachineState (ARM)<br/>(hw/arm/virt.c)"]

        SpaprMachineState["SpaprMachineState (PPC)<br/>(include/hw/ppc/spapr.h)"]

        S390MachineClass["S390CcwMachineClass<br/>(hw/s390x/s390-virtio-ccw.c)"]
        S390MachineState["S390CcwMachineState<br/>(hw/s390x/s390-virtio-ccw.c)"]
    end
    
    MachineClass --> PCMachineClass
    MachineClass --> S390MachineClass
    
    MachineState --> PCMachineState
    MachineState --> SpaprMachineState
    MachineState --> VirtMachineState
    MachineState --> S390MachineState
    
    PCMachineClass -.defines.-> PCMachineState
    S390MachineClass -.defines.-> S390MachineState
```

Sources: `[hw/core/machine.c:11-47]()`, `[include/hw/i386/pc.h:24-67]()`, `[hw/arm/virt.c:110-140]()`, `[hw/s390x/s390-virtio-ccw.c:75-93]()`

This design facilitates common code reuse while supporting platform-specific customization. For example, the x86 PC architecture models the machine with `PCMachineClass` and `PCMachineState` `[include/hw/i386/pc.h:24-67]()`, whereas ARM’s virt machine derives from `VirtMachineState` `[hw/arm/virt.c:110-140]()`. PowerPC sPAPR machines extend `MachineState` as `SpaprMachineState`, and s390x uses `S390CcwMachineClass` and `S390CcwMachineState` `[hw/s390x/s390-virtio-ccw.c:75-93]()`.

---

## Platform Initialization Flow

Machine platform initialization follows a roughly common pattern adapted to the needs of each platform:

Title: Machine Initialization and Setup Flow
```mermaid
graph TD
    Start["Machine Initialization<br/>e.g., pc_init1(), pc_q35_init(), virt_machine_init()"]

    CPUInit["CPU Initialization<br/>x86: x86_cpus_init()<br/>s390x: s390_init_cpus()"]
    MemInit["Memory Layout Setup<br/>pc_memory_init(), s390_memory_init(), arm_virt_mem_init()"]
    HostBridgeInit["PCI Host Bridge Setup<br/>Type I440FX / Q35 / pSeries phb"]
    IRQInit["Interrupt Controller Setup<br/>IOAPIC, GIC, XIVE, XICS, PLIC"]
    FirmwareInit["Firmware and Tables Setup<br/>ACPI, Device Tree, RTC initialization"]
    ResetInit["Reset Handler Registration<br/>subsystem_reset(), machine reset hooks"]

    Start --> CPUInit
    CPUInit --> MemInit
    MemInit --> HostBridgeInit
    HostBridgeInit --> IRQInit
    IRQInit --> FirmwareInit
    FirmwareInit --> ResetInit
    ResetInit --> Ready["Machine Platform Ready"]
```

Sources: `[hw/i386/pc_piix.c:100-186]()`, `[hw/s390x/s390-virtio-ccw.c:76-94]()`, `[hw/arm/virt.c:173-180]()`

- **CPU Initialization:** Each machine type sets up its CPUs using platform-specific logic, such as `x86_cpus_init()` for x86, or `s390_init_cpus()` for s390x `[hw/i386/pc_piix.c:187]()`, `[hw/s390x/s390-virtio-ccw.c:76-94]()`.

- **Memory Layout:** Platforms configure guest physical memory regions. For x86, memory is typically split into below/above 4G regions due to PCI hole constraints `[hw/i386/pc_piix.c:155-184]()`. ARM virt employs a fixed memory map partitioning flash, device MMIO, PCIe and RAM `[hw/arm/virt.c:173-180]()`. s390x enforces 1MB alignment of RAM due to hardware constraints `[hw/s390x/s390-virtio-ccw.c:167-176]()`.

- **PCI Host Bridge:** The primary PCI host bridge or chipset is instantiated: i440FX or Q35 for PC, pSeries/phbs for PPC, and others depending on architecture.

- **Interrupt Controllers:** Interrupt routing hardware is created, e.g., I/O APIC on x86, Generic Interrupt Controller (GIC) on ARM, or XIVE/XICS on PowerPC.

- **Firmware Tables and Interfaces:** Machine-specific firmware interfaces and configuration tables such as ACPI and Device Tree blobs are generated and installed `[hw/i386/acpi-build.c:1-201]()`, `[hw/arm/virt-acpi-build.c:1-204]()`.

- **Reset Handlers:** Machines register reset handlers to perform hardware reset on soft reset events `[hw/s390x/s390-virtio-ccw.c:105-127]()`.

---

## Major Machine Platforms

### PC Machine Platform

QEMU's PC machine emulation models standard IBM PC-compatible hardware across i440FX and Q35 chipsets, supporting ACPI generation, south bridges, memory layouts, and device initialization. 

For detailed architecture and device initialization, see [PC Machine Platform](#6.1).

Sources: `[hw/i386/pc.c:1-193]`, `[hw/i386/pc_piix.c:100-186]`, `[hw/i386/pc_q35.c:1-194]`, `[hw/i386/acpi-build.c:1-201]`

---

### PowerPC sPAPR and PowerNV Platforms

The PowerPC sPAPR platform emulates IBM pSeries LPAR management environments, device trees, RTAS, DRCs, hypercalls, and interrupt controllers like XIVE/XICS, alongside the PowerNV baremetal machine.

Refer to [PowerPC sPAPR and PowerNV Platforms](#6.2) for full details.

Sources: `[hw/ppc/spapr.c:75-170]`

---

### ARM Virtual and SoC Platforms

ARM's `virt` machine provides DT/ACPI generation, GIC, and SMMUv3 support, alongside various SoC boards such as ASPEED BMCs, Xilinx ZynqMP/Versal, i.MX, and MPS2/Cortex-M platforms.

See [ARM Virtual and SoC Platforms](#6.3) for comprehensive coverage.

Sources: `[hw/arm/virt.c:1-180]`, `[hw/arm/virt-acpi-build.c:1-204]`

---

### Memory Devices and NUMA

QEMU supports memory hotplug including DIMM and NVDIMM support, `virtio-mem`, NUMA topology configuration, and ACPI integration for memory management.

More details are available in [Memory Devices and NUMA](#6.4).

Sources: `[hw/mem/nvdimm.h]`, `[include/hw/i386/pc.h]`

---

### Other Machine Platforms

QEMU also supports RISC-V virt, LoongArch virt, s390x CCW, MIPS, SPARC, m68k, HPPA and other machine platforms including device trees, interrupt controllers, and boot flows.

Refer to [Other Machine Platforms](#6.5) for platform-specific information.

Sources: `[hw/s390x/s390-virtio-ccw.c:1-216]`

---

## Memory Layout and Platform-Specific Features

Machine platforms define guest physical memory layouts and device address spaces using QEMU’s `MemoryRegion` APIs:

- On x86, RAM is split between below 4G and above 4G to accommodate PCI hole and legacy devices, with configurable limits via machine properties such as `max_ram_below_4g` `[hw/i386/pc_piix.c:155-184]()`, `[hw/i386/pc_q35.c:132-194]()`.

- ARM’s virt platform uses a fixed base map for flash (boot ROM), CPU peripherals, GIC, UARTs, and PCI MMIO `[hw/arm/virt.c:173-180]()`.

- s390x requires RAM regions aligned to 1MB, with additional address space for memory devices `[hw/s390x/s390-virtio-ccw.c:160-213]()`.

Version compatibility layers use global property arrays (e.g., `pc_compat_*`, `hw_compat_*`) to maintain migration safety and hardware behavior consistency across QEMU versions `[hw/core/machine.c:43-60]()`, `[hw/i386/pc.c:77-134]()`.

Sources: `[hw/core/machine.c:43-160]()`, `[hw/i386/pc.c:77-134]()`, `[hw/i386/pc_piix.c:155-184]()`, `[hw/arm/virt.c:173-180]()`, `[hw/s390x/s390-virtio-ccw.c:160-213]()`

---

## Firmware, ACPI, and Device Tree Generation

Emulated platforms present hardware information and configuration to guests typically through ACPI tables and/or Device Tree blobs:

- **ACPI Table Generation:** QEMU programmatically builds ACPI tables describing power management (FADT), PCI hotplug, memory hotplug, TPM, and other devices. For example, in x86 PC these are produced by code in `[hw/i386/acpi-build.c:1-201]()` and `[hw/acpi/aml-build.c:1-233]()`.

- **Device Trees:** ARM virt and PowerPC sPAPR use flattened device trees to describe hardware to guests `[hw/arm/virt.c:1-29]()`.

- Firmware interfaces are exposed through BIOS, UEFI images, or via injected tables and blobs during machine initialization `[hw/core/loader.h]()`.

Sources: `[hw/i386/acpi-build.c:1-201]`, `[hw/arm/virt-acpi-build.c:1-204]`, `[hw/acpi/aml-build.c:1-233]`, `[hw/arm/virt.c:1-29]`

---

## Version Compatibility via Global Properties

To maintain backwards and migration compatibility, QEMU introduces versioned global property tables:

| Property Array            | Description                               | Example Properties                                      |
|--------------------------|-------------------------------------------|---------------------------------------------------------|
| `hw_compat_*`            | Architecture-independent hardware props   | Disable TPM CRB chunk migration, VirtIO queue sizes    |
| `pc_compat_*`            | x86 PC platform specific compatibility    | Legacy multi-node memory, SMI timer defaults            |
| `arm_virt_compat_defaults`| ARM virt platform default compat properties| Adjust `aw-bits` for VirtIO IOMMU                       |

This system allows QEMU to adapt behavior, device properties, and feature flags per version to ensure stability and interoperability `[hw/core/machine.c:43-134]()`, `[hw/i386/pc.c:77-162]()`, `[hw/arm/virt.c:99-114]()`.

Sources: `[hw/core/machine.c:43-134]()`, `[hw/i386/pc.c:77-162]()`, `[hw/arm/virt.c:99-114]()`

---

## Summary

Machine platform emulation in QEMU encapsulates setting up a rich virtual hardware environment including:

- CPUs and topology,
- Memory layout and address space reservation,
- Chipsets and platform buses,
- Interrupt controllers and routing,
- Firmware interface via ACPI/Device Tree,
- Compatibility and versioning mechanisms,
- Platform-specific features and hotplug support.

For concrete implementation details, system architecture, and device initialization flows for each platform, consult the respective sub-pages:

- [PC Machine Platform](#6.1)
- [PowerPC sPAPR and PowerNV Platforms](#6.2)
- [ARM Virtual and SoC Platforms](#6.3)
- [Memory Devices and NUMA](#6.4)
- [Other Machine Platforms](#6.5)

---

**Sources:**  
`[hw/core/machine.c:11-47, 43-106, 124-160]()`  
`[include/hw/i386/pc.h:24-67, 78-130]()`  
`[hw/i386/pc.c:1-193]()`  
`[hw/i386/pc_piix.c:100-186]()`  
`[hw/i386/pc_q35.c:1-194]()`  
`[hw/i386/acpi-build.c:1-201]()`  
`[hw/arm/virt.c:1-180]()`  
`[hw/arm/virt-acpi-build.c:1-204]()`  
`[hw/s390x/s390-virtio-ccw.c:1-216]()`  
`[hw/acpi/aml-build.c:1-233]()`

---

# Page: PC Machine Platform

# PC Machine Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/acpi_hw_reduced_hotplug.rst](docs/specs/acpi_hw_reduced_hotplug.rst)
- [docs/system/arm/sbsa.rst](docs/system/arm/sbsa.rst)
- [docs/system/arm/virt.rst](docs/system/arm/virt.rst)
- [docs/system/s390x/secure-ipl.rst](docs/system/s390x/secure-ipl.rst)
- [hw/acpi/acpi-cpu-hotplug-stub.c](hw/acpi/acpi-cpu-hotplug-stub.c)
- [hw/acpi/acpi-mem-hotplug-stub.c](hw/acpi/acpi-mem-hotplug-stub.c)
- [hw/acpi/acpi-pci-hotplug-stub.c](hw/acpi/acpi-pci-hotplug-stub.c)
- [hw/acpi/acpi-stub.c](hw/acpi/acpi-stub.c)
- [hw/acpi/acpi-x86-stub.c](hw/acpi/acpi-x86-stub.c)
- [hw/acpi/acpi_interface.c](hw/acpi/acpi_interface.c)
- [hw/acpi/aml-build.c](hw/acpi/aml-build.c)
- [hw/acpi/bios-linker-loader.c](hw/acpi/bios-linker-loader.c)
- [hw/acpi/core.c](hw/acpi/core.c)
- [hw/acpi/cpu.c](hw/acpi/cpu.c)
- [hw/acpi/generic_event_device.c](hw/acpi/generic_event_device.c)
- [hw/acpi/ich9.c](hw/acpi/ich9.c)
- [hw/acpi/memory_hotplug.c](hw/acpi/memory_hotplug.c)
- [hw/acpi/pci-bridge-stub.c](hw/acpi/pci-bridge-stub.c)
- [hw/acpi/pci-bridge.c](hw/acpi/pci-bridge.c)
- [hw/acpi/pci.c](hw/acpi/pci.c)
- [hw/acpi/pcihp.c](hw/acpi/pcihp.c)
- [hw/acpi/piix4.c](hw/acpi/piix4.c)
- [hw/acpi/trace-events](hw/acpi/trace-events)
- [hw/arm/sbsa-ref.c](hw/arm/sbsa-ref.c)
- [hw/arm/virt-acpi-build.c](hw/arm/virt-acpi-build.c)
- [hw/arm/virt.c](hw/arm/virt.c)
- [hw/core/machine.c](hw/core/machine.c)
- [hw/i386/Kconfig](hw/i386/Kconfig)
- [hw/i386/acpi-build.c](hw/i386/acpi-build.c)
- [hw/i386/acpi-build.h](hw/i386/acpi-build.h)
- [hw/i386/acpi-common.c](hw/i386/acpi-common.c)
- [hw/i386/acpi-common.h](hw/i386/acpi-common.h)
- [hw/i386/acpi-microvm.c](hw/i386/acpi-microvm.c)
- [hw/i386/meson.build](hw/i386/meson.build)
- [hw/i386/microvm-dt.c](hw/i386/microvm-dt.c)
- [hw/i386/microvm.c](hw/i386/microvm.c)
- [hw/i386/multiboot.c](hw/i386/multiboot.c)
- [hw/i386/multiboot.h](hw/i386/multiboot.h)
- [hw/i386/pc.c](hw/i386/pc.c)
- [hw/i386/pc_piix.c](hw/i386/pc_piix.c)
- [hw/i386/pc_q35.c](hw/i386/pc_q35.c)
- [hw/i386/pc_sysfw.c](hw/i386/pc_sysfw.c)
- [hw/i386/x86-common.c](hw/i386/x86-common.c)
- [hw/i386/x86.c](hw/i386/x86.c)
- [hw/intc/ppc-uic.c](hw/intc/ppc-uic.c)
- [hw/isa/Kconfig](hw/isa/Kconfig)
- [hw/isa/lpc_ich9.c](hw/isa/lpc_ich9.c)
- [hw/isa/pc87560.c](hw/isa/pc87560.c)
- [hw/isa/piix.c](hw/isa/piix.c)
- [hw/s390x/s390-virtio-ccw.c](hw/s390x/s390-virtio-ccw.c)
- [include/hw/acpi/acpi-defs.h](include/hw/acpi/acpi-defs.h)
- [include/hw/acpi/acpi.h](include/hw/acpi/acpi.h)
- [include/hw/acpi/acpi_aml_interface.h](include/hw/acpi/acpi_aml_interface.h)
- [include/hw/acpi/acpi_dev_interface.h](include/hw/acpi/acpi_dev_interface.h)
- [include/hw/acpi/aml-build.h](include/hw/acpi/aml-build.h)
- [include/hw/acpi/bios-linker-loader.h](include/hw/acpi/bios-linker-loader.h)
- [include/hw/acpi/cpu.h](include/hw/acpi/cpu.h)
- [include/hw/acpi/cpu_hotplug.h](include/hw/acpi/cpu_hotplug.h)
- [include/hw/acpi/generic_event_device.h](include/hw/acpi/generic_event_device.h)
- [include/hw/acpi/ich9.h](include/hw/acpi/ich9.h)
- [include/hw/acpi/memory_hotplug.h](include/hw/acpi/memory_hotplug.h)
- [include/hw/acpi/pc-hotplug.h](include/hw/acpi/pc-hotplug.h)
- [include/hw/acpi/pci.h](include/hw/acpi/pci.h)
- [include/hw/acpi/pcihp.h](include/hw/acpi/pcihp.h)
- [include/hw/acpi/piix4.h](include/hw/acpi/piix4.h)
- [include/hw/arm/virt.h](include/hw/arm/virt.h)
- [include/hw/elf_ops.h.inc](include/hw/elf_ops.h.inc)
- [include/hw/i386/microvm.h](include/hw/i386/microvm.h)
- [include/hw/i386/pc.h](include/hw/i386/pc.h)
- [include/hw/i386/topology.h](include/hw/i386/topology.h)
- [include/hw/i386/x86.h](include/hw/i386/x86.h)
- [include/hw/intc/ppc-uic.h](include/hw/intc/ppc-uic.h)
- [include/hw/isa/pc87560.h](include/hw/isa/pc87560.h)
- [include/hw/s390x/s390-virtio-ccw.h](include/hw/s390x/s390-virtio-ccw.h)
- [include/hw/southbridge/piix.h](include/hw/southbridge/piix.h)
- [tests/qtest/bios-tables-test-allowed-diff.h](tests/qtest/bios-tables-test-allowed-diff.h)
- [tests/unit/test-x86-topo.c](tests/unit/test-x86-topo.c)

</details>



This page documents the implementation of the PC machine platform emulation in QEMU, focusing on the x86 system architecture. It covers in detail the i440FX and Q35 chipset families, the ACPI table generation infrastructure, southbridge and ISA subsystem setup, memory layout conventions, and device initialization—an essential base for booting and running x86 guest operating systems. This is a low-level platform emulation layer where major legacy PC components are modeled.

For ARM’s equivalent platform, see section 6.3 [ARM Virtual and SoC Platforms](#6.3).

---

## General Architecture

QEMU provides two main PC machine flavors simulating industry-standard chipsets:

- **i440FX-based machine** (`pc-i440fx-*`): Models a classic PC architecture with Intel i440FX northbridge and PIIX3/PIIX4 southbridge [hw/i386/pc_piix.c:102-184]().
- **Q35-based machine** (`pc-q35-*`): Models a modern PC architecture with Intel Q35 chipset and ICH9 southbridge featuring PCI Express and AHCI support [hw/i386/pc_q35.c:132-194]().

Together these implement a standard PC platform by creating virtual firmware, buses, interrupt controllers, and chipset logic recognized by common OSes. The machines instantiate various legacy devices and configure memory according to the x86 hardware layout rules [hw/i386/pc.c:25-67]().

### PC Machine Architecture Overview

```mermaid
graph TD
    subgraph "PC_Machine_Architecture"
        CPU["X86CPU (TYPE_X86_CPU)"]
        RAM["System RAM (MachineState.ram)"]
        
        subgraph "Chipset"
            direction LR
            Northbridge["Northbridge (i440FX/Q35)"]
            Southbridge["Southbridge (PIIX/ICH9)"]
        end
        
        subgraph "Buses"
            PCIBus["PCIBus (PCMachineState.pcibus)"]
            ISABus["ISABus (ISADevice.bus)"]
        end
        
        subgraph "Firmware"
            BIOS["BIOS/SeaBIOS (pc_system_firmware_init)"]
            ACPI["ACPI Tables (acpi_build)"]
        end
    end
    
    CPU --> Northbridge
    RAM --> Northbridge
    Northbridge --> PCIBus
    Northbridge --> Southbridge
    Southbridge --> ISABus
    BIOS --> CPU
    ACPI --> Southbridge
```

Sources:  
[hw/i386/pc.c:25-67]()  
[hw/i386/pc_piix.c:104-184]()  
[hw/i386/pc_q35.c:132-192]()  
[include/hw/i386/pc.h:24-62]()

---

## Machine Types

### i440FX Machine Type

The i440FX machine models a traditional Intel 440FX chipset PC, combined with the PIIX3/PIIX4 southbridge implementation. This setup includes legacy PCI buses and standard ISA bridges. It targets both backward compatibility and wide OS support [hw/i386/pc_piix.c:102-184]().

- Uses the PCI host bridge type `TYPE_I440FX_PCI_HOST_BRIDGE` [hw/i386/pc_piix.c:33]().  
- Southbridge is typically the PIIX4 device (`PIIX4_PM`) providing ISA, IDE, and ACPI functionality [hw/i386/pc_piix.c:111]().  
- Memory layout defaults maintain compatibility with older OS expectations [hw/i386/pc_piix.c:125-184]().

### Q35 Machine Type

The Q35 machine models a later-generation Intel Q35 chipset with PCI Express [hw/i386/pc_q35.c:1-30]().

- Utilizes `TYPE_Q35_HOST_DEVICE` for PCI host bridge and supports PCIe buses [hw/i386/pc_q35.c:41]().  
- ICH9 southbridge provides legacy device bridging, LPC, USB EHCI/UHCI host controllers, and Intel AHCI controllers [hw/i386/pc_q35.c:54-129]().  
- Supports advanced features like AHCI for SATA and PCI Express enhanced configuration [hw/i386/pc_q35.c:68-129]().

### Compatibility Versions

Both machines offer compatibility versions for migration and guest stability using arrays of global properties controlling device quirks and options (e.g., `pc_compat_11_0[]`, `pc_q35_compat_defaults[]`) [hw/i386/pc.c:80-97](), [hw/i386/pc_q35.c:70-76](). These ensure consistent guest-visible behavior across QEMU versions.

### PC Machine Type Hierarchy

```mermaid
graph TD
    MachineClass["MachineClass (hw/core/boards.h)"]
    X86MachineClass["X86MachineClass (hw/i386/x86.h)"]
    PCMachineClass["PCMachineClass (include/hw/i386/pc.h)"]
    PCMachine["PCMachineState (include/hw/i386/pc.h)"]
    
    MachineClass --> X86MachineClass
    X86MachineClass --> PCMachineClass
    PCMachineClass --> PCMachine
```

Sources:  
[hw/i386/pc_piix.c:102-184]()  
[hw/i386/pc_q35.c:132-192]()  
[hw/i386/pc.c:77-183]()  
[include/hw/i386/pc.h:124-126]()

---

## Memory Layout

The PC platform memory layout follows the classic x86 architecture conventions with a split at 4GB to create room for PCI hole (MMIO region) between low and high RAM. Firmware data structures occupy reserved space in high memory [hw/i386/pc.c:188-196]().

### PC Memory Layout Visualization

```mermaid
graph TD
    subgraph "PC_Memory_Layout"
        LowRAM["RAM below 4GB (0x0 - below_4g_mem_size)"]
        PCIHole["PCI Memory Hole (below_4g_mem_size - 4GB) - MMIO region"]
        ROMArea["Option ROM and BIOS ROM Area (0xc0000 - 0xe0000)"]
        BIOSArea["BIOS/Firmware Reserved Region (top 32-bit address space)"]
        HighRAM["RAM above 4GB (0x100000000+)"]
    end
    
    LowRAM --> PCIHole
    PCIHole --> ROMArea
    ROMArea --> BIOSArea
    BIOSArea --> HighRAM
```

| Region              | Address Range                      | Purpose                                   | Initialization Reference              |
|---------------------|----------------------------------|-------------------------------------------|-------------------------------------|
| Low RAM             | 0x0 – `x86ms->below_4g_mem_size`| Main system RAM below 4GB                   | [hw/i386/pc_piix.c:179]()            |
| PCI Hole            | Between low RAM and 4GB           | Reserved for PCI MMIO devices               | [hw/i386/pc_piix.c:178]()            |
| Option ROM / BIOS Area | 0xc0000 – 0xe0000               | Option ROMs and BIOS ROM code                | [hw/i386/pc.c:188-196]()             |
| Firmware Reserved    | Top of 32-bit address space       | BIOS-specific ACPI tables and firmware data | [hw/i386/pc.c:188-196]()             |
| High RAM            | 0x100000000+                     | RAM pages above 4GB                         | [hw/i386/pc_piix.c:178]()            |

The RAM below 4GB is usually capped—typically 3.5GB in i440FX and up to 4GB in Q35—while the remaining RAM resides above 4GB [hw/i386/pc_piix.c:155-184](), [hw/i386/pc_q35.c:162-192](). These constraints ensure guest compatibility and proper PCI device memory mapping.

Sources:  
[hw/i386/pc.c:188-196]()  
[hw/i386/pc_piix.c:128-184]()  
[hw/i386/pc_q35.c:162-192]()

---

## Core Components and Initialization

### Initialization Flow

Both i440FX and Q35 machines drive initialization from entry points:

- `pc_init1()` for i440FX [hw/i386/pc_piix.c:102-186]()  
- `pc_q35_init()` for Q35 [hw/i386/pc_q35.c:132-194]()

They perform CPU setup, PCI host bridge realization, interrupt controller creation, southbridge initialization, legacy device setup, and ACPI table regeneration [hw/i386/pc_piix.c:102-186](), [hw/i386/pc_q35.c:132-194]().

### Initialization Sequence Diagram

```mermaid
flowchart TD
    Init["pc_init1 / pc_q35_init"] --> Init_CPUs["x86_cpus_init"]
    Init_CPUs --> Init_KVMClock["kvmclock_create"]
    Init_KVMClock --> PCIH_Bridge["PCI Host Bridge realize"]
    PCIH_Bridge --> GSI["pc_gsi_create"]
    GSI --> Southbridge["Southbridge (PIIX/ICH9) devices init"]
    Southbridge --> Legacy_Devices["pc_basic_device_init (RTC, PIT, i8042...)"]
    Legacy_Devices --> ACPI["ACPI setup (acpi_setup function)"]
```

### Key Functions

- `pc_gsi_create`: Creates global system interrupt (GSI) state, initializing PIC and IOAPIC. For KVM acceleration, sets up kernel interrupt routing [hw/i386/pc.c:198-206](), [include/hw/i386/pc.h:134]().

- `pc_basic_device_init`: Instantiates legacy ISA devices such as `MC146818RTC`, 8254 PIT timer, PC speaker, and `i8042` keyboard controller [include/hw/i386/pc.h:187-196]().

- `pc_system_firmware_init`: Loads and maps system firmware ROMs including SeaBIOS or OVMF into the simulated memory at the BIOS region [include/hw/i386/pc.h:209]().

Sources:  
[hw/i386/pc.c:198-206]()  
[hw/i386/pc_piix.c:102-191]()  
[hw/i386/pc_q35.c:132-202]()  
[include/hw/i386/pc.h:187-209]()

---

## Hardware Component Setup

### PCI Subsystem

The PCI infrastructure differs by chipset:

- **i440FX**: Employs traditional PCI bus with the i440FX northbridge emulation and PIIX southbridge providing ISA and legacy PCI bridges [hw/i386/pc_piix.c:110-140]().

- **Q35**: Uses PCI Express topology with the Q35 PCI host device and an ICH9 LPC southbridge. It features MMCFG (Memory Mapped Configuration space) for PCIe Extended Configuration Access [hw/i386/pc_q35.c:132-184]().

Q35 also implements Companion UHCI controllers alongside the EHCI USB controllers in USB slot functions for backwards compatibility [hw/i386/pc_q35.c:78-129]().

### Interrupt Architecture

Legacy interrupt controllers emulate the PIC and IOAPIC:

- `pc_gsi_create` sets up Global System Interrupts and configures IOAPIC redirection [include/hw/i386/pc.h:134]().  
- PCI INTA-D routing is managed with legacy logic in `pc_pci_slot_get_pirq` for i440FX/PIIX [hw/i386/pc_piix.c:82-87]().

### Southbridge and ISA Bridge Setup

- **i440FX**: Realizes PIIX southbridge which provides the ISA bus and IDE controller emulation [hw/i386/pc_piix.c:110-111]().

- **Q35**: Creates ICH9 LPC which implements ISA bus, ACPI handling, and SMI interrupts [hw/i386/pc_q35.c:138-139]().

Sources:  
[hw/i386/pc.c:198-206]()  
[hw/i386/pc_piix.c:82-87, 110-111]()  
[hw/i386/pc_q35.c:132-184]()  
[include/hw/i386/pc.h:134]()

---

## ACPI Table Generation

QEMU constructs ACPI tables dynamically so the guest OS discovers and manages hardware properly, particularly power management, PCI hotplug, and device enumeration [hw/i386/acpi-build.c:1-21]().

### ACPI Build Flow

```mermaid
graph TD
    subgraph "ACPI_Build_Flow"
        Setup["acpi_setup"] --> Build["acpi_build"]
        Build --> DSDT["DSDT Generation (build_dsdt)"]
        Build --> FADT["FADT Initialization (init_common_fadt_data)"]
        Build --> MADT["MADT (APIC) Generation"]
    end
    
    DSDT --> AML["AML Builder (hw/acpi/aml-build.c)"]
    AML --> FW_CFG["Firmware Configuration (fw_cfg) / Table Blob"]
```

### Key ACPI Components

- **FADT (Fixed ACPI Description Table)** is initialized using `init_common_fadt_data()` which populates power management base addresses, command ports, and flags including the presence of the 8042 controller [hw/i386/acpi-build.c:139-197](). It reads properties from the southbridge object to set relevant I/O ranges and command registers.

- **DSDT (Differentiated System Description Table)** includes AML bytecode describing the CPU devices, PCI resources, power management functions, and references to hotplug devices [hw/i386/acpi-build.c:1-21](). It is built into AML code using the AML build API and stored in guest-readable memory [hw/acpi/aml-build.c:22-76]().

- **PCI Hotplug and PM Information** are resolved by `acpi_get_pm_info()` which detects the platform southbridge (`PIIX4_PM` or `ICH9_LPC`) and extracts hotplug configuration including PM I/O base and SMI handlers [hw/i386/acpi-build.c:49-61, 199-213]().

- **Linker/Loader** support in ACPI enables patching AML tables with addresses resolved at load-time [hw/i386/acpi-build.c:40]().

Sources:  
[hw/i386/acpi-build.c:39-61, 139-213]()  
[hw/acpi/aml-build.c:22-76]()  
[include/hw/acpi/aml-build.h:215-223]()

---

## Advanced Features

### IOMMU Support

The PC platform supports both Intel VT-d and AMD-Vi IOMMU implementations, enabling device assignment and isolation [hw/i386/pc.c:57-59](), [hw/i386/pc_q35.c:46-47]().

- **Intel VT-d** implementation is found in `hw/i386/intel_iommu.c`. It supports advanced features such as scalable mode queues and PASID cache for device streams.

- **AMD IOMMU** implementation resides in `hw/i386/amd_iommu.c` [hw/i386/pc_q35.c:46]().

The IOMMU devices are typically attached to the PCI bus and integrated into interrupt routing and DMA mapping.

### Confidential Computing Integration

- **AMD SEV** and **Intel TDX** support is integrated into the PC platform and allows creation of encrypted or isolated VMs [hw/i386/pc.c:47, 69]().

- SEV metadata and EPID management are stored in reserved regions and exposed to guest firmware [include/hw/i386/pc.h:153-180]().

- Intel TDX support hooks into the main PC initialization paths to initialize protected execution state [hw/i386/pc.c:47]().

### Device Hotplug Support

- PCI Hotplug is managed with ACPI mechanisms in both PIIX and ICH9 southbridges, enabling runtime addition/removal of PCI devices [hw/i386/acpi-build.c:49-62]().

- CPU and memory hotplug interfaces use reserved I/O ports for ACPI signaling and are integrated with the NVDIMM framework [hw/i386/pc.c:54](), [hw/i386/acpi-build.c:37-43]().

Sources:  
[hw/i386/pc.c:47-69]()  
[hw/i386/acpi-build.c:37-62]()  
[include/hw/i386/pc.h:57-66, 153-180]()  
[hw/i386/pc_q35.c:46-47]()

---

# Summary

This page presented a detailed overview of the PC machine platform emulated by QEMU. It showed how both the i440FX and Q35 chipsets are instantiated and configured, their memory layout, hardware initialization sequence, interrupt and PCI subsystem setup, and the generation of ACPI tables describing the virtual hardware environment. Advanced features like IOMMU and confidential computing extensions are integrated into this platform emulation layer, providing a complete system for running x86 operating systems.

---

# Appendix: Mapping Natural Language Entities to Code Entities

```mermaid
graph TD
    "PC_Machine_Platform" --> "pc_init1 [hw/i386/pc_piix.c:102]"
    "PC_Machine_Platform" --> "pc_q35_init [hw/i386/pc_q35.c:132]"
    "PCI_Host_Bridge" --> "TYPE_I440FX_PCI_HOST_BRIDGE [hw/i386/pc_piix.c:33]"
    "ICH9_PCI_Host" --> "TYPE_Q35_HOST_DEVICE [hw/i386/pc_q35.c:41]"
    "ACPI_FADT_init" --> "init_common_fadt_data [hw/i386/acpi-build.c:139]"
    "Interrupt_Setup" --> "pc_gsi_create [include/hw/i386/pc.h:134]"
    "Southbridge_Device" --> "PIIX4_PM [hw/i386/pc_piix.c:111]"
    "Southbridge_Device" --> "ICH9_LPC [hw/i386/pc_q35.c:138]"
```

```mermaid
graph TD
    "PCMachineState [include/hw/i386/pc.h:24]" --> "pc_init1"
    "PCMachineState [include/hw/i386/pc.h:24]" --> "pc_q35_init"
    "ACPI_build" --> "acpi_build [hw/i386/acpi-build.c]"
    "Firmware_Init" --> "pc_system_firmware_init [include/hw/i386/pc.h:209]"
    "IOMMU_emulation" --> "intel_iommu.c"
    "CPU_Init" --> "x86_cpus_init [hw/i386/pc.c]"
```

Sources for diagrams and mapping:  
[hw/i386/pc.c]()  
[hw/i386/pc_piix.c]()  
[hw/i386/pc_q35.c]()  
[hw/i386/acpi-build.c]()  
[include/hw/i386/pc.h]()

---

This concludes the detailed description of the PC machine platform in QEMU.

---

# Page: PowerPC sPAPR and PowerNV Platforms

# PowerPC sPAPR and PowerNV Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/char/spapr_vty.c](hw/char/spapr_vty.c)
- [hw/intc/pnv_xive.c](hw/intc/pnv_xive.c)
- [hw/intc/pnv_xive2.c](hw/intc/pnv_xive2.c)
- [hw/intc/pnv_xive2_regs.h](hw/intc/pnv_xive2_regs.h)
- [hw/intc/spapr_xive.c](hw/intc/spapr_xive.c)
- [hw/intc/spapr_xive_kvm.c](hw/intc/spapr_xive_kvm.c)
- [hw/intc/xics.c](hw/intc/xics.c)
- [hw/intc/xics_kvm.c](hw/intc/xics_kvm.c)
- [hw/intc/xics_spapr.c](hw/intc/xics_spapr.c)
- [hw/intc/xive.c](hw/intc/xive.c)
- [hw/intc/xive2.c](hw/intc/xive2.c)
- [hw/net/spapr_llan.c](hw/net/spapr_llan.c)
- [hw/pci-host/pnv_phb.c](hw/pci-host/pnv_phb.c)
- [hw/pci-host/pnv_phb.h](hw/pci-host/pnv_phb.h)
- [hw/pci-host/pnv_phb3.c](hw/pci-host/pnv_phb3.c)
- [hw/pci-host/pnv_phb3_msi.c](hw/pci-host/pnv_phb3_msi.c)
- [hw/pci-host/pnv_phb3_pbcq.c](hw/pci-host/pnv_phb3_pbcq.c)
- [hw/pci-host/pnv_phb4.c](hw/pci-host/pnv_phb4.c)
- [hw/pci-host/pnv_phb4_pec.c](hw/pci-host/pnv_phb4_pec.c)
- [hw/ppc/pnv.c](hw/ppc/pnv.c)
- [hw/ppc/pnv_core.c](hw/ppc/pnv_core.c)
- [hw/ppc/pnv_homer.c](hw/ppc/pnv_homer.c)
- [hw/ppc/pnv_lpc.c](hw/ppc/pnv_lpc.c)
- [hw/ppc/pnv_occ.c](hw/ppc/pnv_occ.c)
- [hw/ppc/pnv_psi.c](hw/ppc/pnv_psi.c)
- [hw/ppc/pnv_xscom.c](hw/ppc/pnv_xscom.c)
- [hw/ppc/prep_systemio.c](hw/ppc/prep_systemio.c)
- [hw/ppc/rs6000_mc.c](hw/ppc/rs6000_mc.c)
- [hw/ppc/spapr.c](hw/ppc/spapr.c)
- [hw/ppc/spapr_caps.c](hw/ppc/spapr_caps.c)
- [hw/ppc/spapr_cpu_core.c](hw/ppc/spapr_cpu_core.c)
- [hw/ppc/spapr_drc.c](hw/ppc/spapr_drc.c)
- [hw/ppc/spapr_events.c](hw/ppc/spapr_events.c)
- [hw/ppc/spapr_hcall.c](hw/ppc/spapr_hcall.c)
- [hw/ppc/spapr_irq.c](hw/ppc/spapr_irq.c)
- [hw/ppc/spapr_numa.c](hw/ppc/spapr_numa.c)
- [hw/ppc/spapr_nvdimm.c](hw/ppc/spapr_nvdimm.c)
- [hw/ppc/spapr_ovec.c](hw/ppc/spapr_ovec.c)
- [hw/ppc/spapr_pci.c](hw/ppc/spapr_pci.c)
- [hw/ppc/spapr_rtas.c](hw/ppc/spapr_rtas.c)
- [hw/ppc/spapr_vio.c](hw/ppc/spapr_vio.c)
- [hw/ppc/trace-events](hw/ppc/trace-events)
- [include/hw/pci-host/pnv_phb3.h](include/hw/pci-host/pnv_phb3.h)
- [include/hw/pci-host/pnv_phb4.h](include/hw/pci-host/pnv_phb4.h)
- [include/hw/pci-host/pnv_phb4_regs.h](include/hw/pci-host/pnv_phb4_regs.h)
- [include/hw/pci-host/spapr.h](include/hw/pci-host/spapr.h)
- [include/hw/ppc/pnv.h](include/hw/ppc/pnv.h)
- [include/hw/ppc/pnv_chip.h](include/hw/ppc/pnv_chip.h)
- [include/hw/ppc/pnv_core.h](include/hw/ppc/pnv_core.h)
- [include/hw/ppc/pnv_homer.h](include/hw/ppc/pnv_homer.h)
- [include/hw/ppc/pnv_lpc.h](include/hw/ppc/pnv_lpc.h)
- [include/hw/ppc/pnv_occ.h](include/hw/ppc/pnv_occ.h)
- [include/hw/ppc/pnv_psi.h](include/hw/ppc/pnv_psi.h)
- [include/hw/ppc/pnv_xive.h](include/hw/ppc/pnv_xive.h)
- [include/hw/ppc/pnv_xscom.h](include/hw/ppc/pnv_xscom.h)
- [include/hw/ppc/spapr.h](include/hw/ppc/spapr.h)
- [include/hw/ppc/spapr_cpu_core.h](include/hw/ppc/spapr_cpu_core.h)
- [include/hw/ppc/spapr_drc.h](include/hw/ppc/spapr_drc.h)
- [include/hw/ppc/spapr_irq.h](include/hw/ppc/spapr_irq.h)
- [include/hw/ppc/spapr_numa.h](include/hw/ppc/spapr_numa.h)
- [include/hw/ppc/spapr_nvdimm.h](include/hw/ppc/spapr_nvdimm.h)
- [include/hw/ppc/spapr_ovec.h](include/hw/ppc/spapr_ovec.h)
- [include/hw/ppc/spapr_vio.h](include/hw/ppc/spapr_vio.h)
- [include/hw/ppc/spapr_xive.h](include/hw/ppc/spapr_xive.h)
- [include/hw/ppc/xics.h](include/hw/ppc/xics.h)
- [include/hw/ppc/xics_spapr.h](include/hw/ppc/xics_spapr.h)
- [include/hw/ppc/xive.h](include/hw/ppc/xive.h)
- [include/hw/ppc/xive2.h](include/hw/ppc/xive2.h)
- [include/hw/ppc/xive2_regs.h](include/hw/ppc/xive2_regs.h)
- [include/hw/ppc/xive_regs.h](include/hw/ppc/xive_regs.h)
- [include/qemu/timed-average.h](include/qemu/timed-average.h)
- [target/ppc/kvm.c](target/ppc/kvm.c)
- [target/ppc/kvm_ppc.h](target/ppc/kvm_ppc.h)
- [util/timed-average.c](util/timed-average.c)

</details>



This page explains QEMU's implementation of the PowerPC sPAPR platform (also known as pSeries Logical Partition or LPAR platform) and the PowerNV platform (baremetal Power systems). It details device tree generation, the RTAS firmware interface, dynamic reconfiguration connectors (DRCs), hypercall handling, interrupt controller models (XICS and XIVE), and the architectural differences between sPAPR and PowerNV.

---

## 1. PowerPC sPAPR Platform Overview

sPAPR (System p Architecture Platform Requirements) defines the interfacing standard for IBM Power Systems LPARs, virtualizing multiple guests with virtual CPUs, memory, I/O, and firmware services.

The QEMU sPAPR platform emulates this environment using the central data structure `SpaprMachineState` [include/hw/ppc/spapr.h:172](). The platform includes CPU cores grouped by SMT threads, PCI host bridges, dynamic reconfiguration connectors (DRC), RTAS firmware abstraction, and interrupt controllers (XICS and XIVE).

### Key Data Structure: `SpaprMachineState`

Defined in `include/hw/ppc/spapr.h`, `SpaprMachineState` holds the platform state:

- `vio_bus`: a `SpaprVioBus` pointer for virtual I/O devices [include/hw/ppc/spapr.h:176]().
- `phbs`: a linked list of PCI host bridges (`SpaprPhbState`) [include/hw/ppc/spapr.h:177]().
- `nvram`: pointer to emulated NVRAM [include/hw/ppc/spapr.h:178]().
- `rtc`: Real-Time Clock state (`SpaprRtcState`) [include/hw/ppc/spapr.h:179]().
- `htab`, `htab_shift`: Hash Page Table state used by MMU [include/hw/ppc/spapr.h:182]().
- `fdt_blob`: pointer to the Flattened Device Tree binary [include/hw/ppc/spapr.h:190]().
- `vsmt`: Virtual SMT stride, used for CPU thread indexing [include/hw/ppc/spapr.h:202]().
- `nested`: state for nested virtualization support [include/hw/ppc/spapr.h:205]().
- Interrupt controllers (`irq`), event sources, and CPU capabilities.

```mermaid
graph TD
  A["SpaprMachineState<br/>(include/hw/ppc/spapr.h)"] --> B["vio_bus: SpaprVioBus*"]
  A --> C["phbs: QLIST of SpaprPhbState"]
  A --> D["nvram: SpaprNvram*"]
  A --> E["rtc: SpaprRtcState"]
  A --> F["htab: void* (Hash Page Table)"]
  A --> G["fdt_blob: void* (FDT binary)"]
  A --> H["vsmt: uint32_t (Virtual SMT stride)"]
  A --> I["nested: SpaprMachineStateNested (Nested HV)"]
  A --> J["event_sources: SpaprEventSource*"]
```

Sources: `include/hw/ppc/spapr.h:172-277](), [hw/ppc/spapr.c:1-196]()`

### CPU Thread Handling: VCPU ID Computation

Virtual CPU IDs are computed using `spapr_vcpu_id()` [hw/ppc/spapr.c:123](), which combines the logical CPU index with the virtual SMT stride (`vsmt`). This mapping is crucial for correct interrupt mapping and device tree CPU node creation.

```c
static int spapr_vcpu_id(SpaprMachineState *spapr, int cpu_index)
{
    MachineState *ms = MACHINE(spapr);
    unsigned int smp_threads = ms->smp.threads;

    assert(spapr->vsmt);
    return
        (cpu_index / smp_threads) * spapr->vsmt + cpu_index % smp_threads;
}
```

This ID logic aligns interrupt servers and SMP layouts with the guest's expectations.

Sources: `[hw/ppc/spapr.c:123-131]()`

---

## 2. Device Tree Generation in sPAPR

The sPAPR machine constructs a Flattened Device Tree (FDT) describing its virtual hardware, exposing CPUs, memory, buses, interrupt controllers, and RTAS firmware to the guest.

### FDT Build Flow (`spapr_build_fdt`)

`spapr_build_fdt()` creates an initial empty FDT, then calls helper functions to populate distinct device tree parts:

- **CPU nodes**: `spapr_dt_cpus()` creates CPU nodes with SMT and interrupt server properties.
- **Memory nodes**: `spapr_dt_memory()` adds memory ranges and dynamic reconfiguration memory blocks.
- **RTAS node**: `spapr_dt_rtas()` describes the firmware interface with supported hypervisor calls.
- **Chosen node**: contains kernel command line and boot info.

```mermaid
graph TD
  SPAPR_BUILD["spapr_build_fdt()"] --> CPUS["spapr_dt_cpus()"]
  SPAPR_BUILD --> MEMORY["spapr_dt_memory()"]
  SPAPR_BUILD --> RTAS["spapr_dt_rtas()"]
  SPAPR_BUILD --> CHOSEN["spapr_dt_chosen()"]
  CPUS --> CPU_NODE["spapr_dt_cpu()"]
  CPU_NODE --> PA_FEATURES["spapr_dt_pa_features()"]
  CPU_NODE --> FIXUP_SMT["spapr_fixup_cpu_smt_dt()"]
  MEMORY --> DRC_MEM["spapr_dt_dynamic_reconfiguration_memory()"]
```

### CPU Node Generation

Each CPU node in the device tree includes:

- `cpu-version` property specifying PVR (processor version register).
- `ibm,ppc-interrupt-server#s` and `ibm,ppc-interrupt-gserver#s` for interrupt routing to servers/groups.
- `ibm,pa-features` describing architectural extensions like HTM, VSX, and DFP.

This data is edited in functions like `spapr_dt_cpu()`, `spapr_fixup_cpu_smt_dt()`, and `spapr_dt_pa_features()` [hw/ppc/spapr.c:147-178]().

### RTAS Properties

The RTAS node lists supported hypercalls (`ibm,hypertas-functions`) reflecting firmware interfaces handled by the virtual platform. It also encodes supported features such as logical memory block hotplug capabilities.

Sources: `[hw/ppc/spapr.c:146-177]()`

---

## 3. RTAS Firmware Interface and PCI Configuration Access

The RTAS (Run-Time Abstraction Services) firmware interface allows the guest OS to interact with the platform (e.g., PCI config space accesses, device hotplug).

### RTAS Implementation

RTAS calls are processed via hypercalls and specialized handlers such as:

- `rtas_ibm_read_pci_config()` [hw/ppc/spapr_pci.c:130]() reads PCI config space using BUID and config address.
- `rtas_ibm_write_pci_config()` [hw/ppc/spapr_pci.c:196]() writes PCI configuration similarly.

The code locates PCI devices via `spapr_pci_find_dev()` [hw/ppc/spapr_pci.c:79]() by BUID and configuration address.

```mermaid
graph TD
  GuestRTASCall["Guest RTAS Call"] --> RTAS_HANDLER["rtas_ibm_read_pci_config / rtas_ibm_write_pci_config<br/>(hw/ppc/spapr_pci.c)"]
  RTAS_HANDLER --> FindPHB["spapr_pci_find_phb()"]
  FindPHB --> FindPCI["spapr_pci_find_dev()"]
  RTAS_HANDLER --> PCIConfigAccess["pci_host_config_read_common() / pci_host_config_write_common()"]
```

Sources: `[hw/ppc/spapr_pci.c:54-215]()`

---

## 4. Dynamic Reconfiguration Connectors (DRC)

DRCs model hotpluggable platform resources such as CPUs, PCI devices, and memory blocks, allowing dynamic reconfiguration (add/remove). DRCs follow a lifecycle regulated by isolation and unisolation requests.

### DRC Identification

DRCs have a unique index combining connector type and ID computed via `spapr_drc_index()` [hw/ppc/spapr_drc.c:43]():

```c
uint32_t spapr_drc_index(SpaprDrc *drc)
{
    SpaprDrcClass *drck = SPAPR_DR_CONNECTOR_GET_CLASS(drc);

    return (drck->typeshift << DRC_INDEX_TYPE_SHIFT)
        | (drc->id & DRC_INDEX_ID_MASK);
}
```

### Isolation State Transitions

- **Physical Isolation**: moves devices to `PHYSICAL_POWERON` state (`drc_isolate_physical()`); unplug requests trigger resource release via `spapr_drc_release()`.
- **Logical Isolation**: manages logical connectivity, relevant mainly to memory blocks (`drc_isolate_logical()`).
- **Unisolation**: reverses isolation and reactivates devices (`drc_unisolate_physical()`, `drc_unisolate_logical()`).

Conflict checks and rollback are performed if a guest rejects a device unplug [hw/ppc/spapr_drc.c:154-182]().

```mermaid
graph TD
  DRC_STATE["SpaprDrc State"] -->|Isolation Request| ISOLATE_PHYS["drc_isolate_physical()"]
  DRC_STATE -->|Unisolation Request| UNISOLATE_PHYS["drc_unisolate_physical()"]
  ISOLATE_PHYS --> DEVICE_RELEASE["spapr_drc_release()"]
  DRC_STATE -->|Logical Isolation Request| ISOLATE_LOGIC["drc_isolate_logical()"]
  DRC_STATE -->|Logical Unisolation| UNISOLATE_LOGIC["drc_unisolate_logical()"]
  UNISOLATE_LOGIC --> ROLLBACK["spapr_memory_unplug_rollback()"]
```

Sources: `[hw/ppc/spapr_drc.c:17-215](), [include/hw/ppc/spapr_drc.h]()`

---

## 5. Hypercalls and RTAS Hypervisor Interface

PowerPC guests invoke hypercalls (via `sc 1` instruction) to access privileged platform services.

### Key Hypercall Implementations (`hw/ppc/spapr_hcall.c`)

- `h_resize_hpt_prepare()` [hw/ppc/spapr_hcall.c:84]() and `h_resize_hpt_commit()` [hw/ppc/spapr_hcall.c:167](): Dynamic Hash Page Table resizing.
- `h_set_sprg0()` [hw/ppc/spapr_hcall.c:208](), `h_set_dabr()` [hw/ppc/spapr_hcall.c:217](): Set Special Purpose Registers.
- Hypercalls interact with KVM when available, falling back to TCG implementations [hw/ppc/spapr_hcall.c:122-133]().

### Return Codes

Hypercall return codes translate between host kernel error values and PAPR-defined status codes (e.g., `H_SUCCESS`, `H_AUTHORITY`, `H_BUSY`) using `resize_hpt_convert_rc()` [hw/ppc/spapr_hcall.c:48]().

Sources: `[hw/ppc/spapr_hcall.c:30-233](), [hw/ppc/spapr_pci.c:54-215]()`

---

## 6. Interrupt Controllers

The sPAPR platform supports both legacy XICS and modern XIVE interrupt controllers [hw/ppc/spapr_irq.c:105-134](). Guests may negotiate a preferred interrupt architecture via CAS.

### XICS: External Interrupt Control System

- Manages interrupt delivery typical for older Power architecture.
- Consists of Interrupt Control Source (`ICSState`) and Interrupt Control Presenter (`ICPState`) [hw/intc/xics.c:101]().
- `icp_accept()` [hw/intc/xics.c:177]() and `icp_eoi()` [hw/intc/xics.c:199]() handle interrupt presentation and end-of-interrupt signaling.

### XIVE: eXternal Interrupt Virtualization Engine

- Used on POWER9 and later.
- Supports virtualization with thread-based interrupt contexts (`XiveTCTX`) [hw/intc/xive.c:28]().
- The `xive_tctx_accept()` function checks the Notification Source Register (NSR), acknowledges interrupts, and clears status [hw/intc/xive.c:100]().
- `xive_tctx_set_cppr()` manages processor priority registers affecting interrupt masking and delivery [hw/intc/xive.c:186]().

```mermaid
graph TD
  CPU["CPU Thread"] --> XIVE_TCTX["XiveTCTX (Thread Context)"]
  XIVE_TCTX -->|Accept Interrupt| ACCEPT["xive_tctx_accept()"]
  ACCEPT --> NSR["Notification Source Register (NSR) Check & Clear"]
  XIVE_TCTX -->|Priority Update| CPPR["xive_tctx_set_cppr()"]

  CPU --> XICS["XICS Fabric"]
  XICS --> ICP["ICPState (Interrupt Presenter)"]
  ICP --> ICP_ACCEPT["icp_accept()"]
```

Sources: `[hw/intc/xics.c:45-237](), [hw/intc/xive.c:28-219]()`

---

## 7. PowerNV Platform: Baremetal Machine

PowerNV emulates baremetal Power systems in contrast to the virtualized sPAPR LPAR environment.

### Machine State: `PnvMachineState`

- Models physical hardware, including multiple chips with NUMA memory affinity nodes (`pnv_dt_memory()`) [hw/ppc/pnv.c:102]().
- Uses hardware PIR IDs for CPUs rather than virtualized CPU threads (`pnv_dt_core()`) [hw/ppc/pnv.c:143]().
- Supports PCI host bridges and device tree generation modeling real hardware.
- Firmware is based on Skiboot rather than SLOF/VOF used by sPAPR [hw/ppc/pnv.c:69]().

### Key Feature Differences

| Feature         | sPAPR (LPAR)                      | PowerNV (Baremetal)                    |
|-----------------|----------------------------------|--------------------------------------|
| Firmware        | SLOF / VOF                       | Skiboot (`pnv.c:69`)                 |
| CPU ID Mapping  | Virtual CPU numbering (`spapr_vcpu_id`) | Hardware PIR IDs (`pnv_dt_core`)     |
| Memory Nodes    | Simple ranges                    | NUMA affinity nodes per chip (`pnv.c`) |
| Device Tree     | Virtualized, dynamic             | Reflects real hardware layout        |
| Interrupts      | XICS and XIVE (`spapr_irq.c`)    | XICS and XIVE for baremetal          |

```mermaid
graph TD
  SPAPR_MACHINE["SpaprMachineState (sPAPR)"] -->|CPU IDs| VCPU_ID["spapr_vcpu_id()"]
  SPAPR_MACHINE -->|Firmware| SLOF_VOF["SLOF / VOF"]
  SPAPR_MACHINE -->|FDT| FDT_VIRT["Virtualized FDT"]

  POWERNV_MACHINE["PnvMachineState (PowerNV)"] -->|CPU IDs| PIR_ID["pnv_dt_core() / PIR"]
  POWERNV_MACHINE -->|Firmware| SKIBOOT["Skiboot Firmware"]
  POWERNV_MACHINE -->|FDT| FDT_BAREMETAL["Hardware-accurate FDT"]

  SPAPR_MACHINE --- Diff --- POWERNV_MACHINE
```

Sources: `[hw/ppc/pnv.c:1-210](), [include/hw/ppc/pnv.h:1-201]()`

---

## References and Sources

- `include/hw/ppc/spapr.h` (definitions of `SpaprMachineState` and constants)
- `hw/ppc/spapr.c` (sPAPR platform implementation, FDT generation, CPU thread management)
- `hw/ppc/spapr_cpu_core.c` (CPU core reset and initialization)
- `hw/ppc/spapr_drc.c` (Dynamic Reconfiguration Connector management)
- `hw/ppc/spapr_pci.c` (RTAS-based PCI configuration space access)
- `hw/ppc/spapr_hcall.c` (implementation of sPAPR hypercalls)
- `hw/intc/xics.c`, `hw/intc/xive.c` (interrupt controller models)
- `hw/ppc/pnv.c`, `include/hw/ppc/pnv.h` (PowerNV baremetal platform)

---

# Page: ARM Virtual and SoC Platforms

# ARM Virtual and SoC Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/devices/arm-softmmu/default.mak](configs/devices/arm-softmmu/default.mak)
- [docs/devel/replay.rst](docs/devel/replay.rst)
- [docs/devel/testing/qgraph.rst](docs/devel/testing/qgraph.rst)
- [docs/interop/live-block-operations.rst](docs/interop/live-block-operations.rst)
- [docs/interop/qemu-ga-ref.rst](docs/interop/qemu-ga-ref.rst)
- [docs/interop/qemu-qmp-ref.rst](docs/interop/qemu-qmp-ref.rst)
- [docs/interop/qemu-storage-daemon-qmp-ref.rst](docs/interop/qemu-storage-daemon-qmp-ref.rst)
- [docs/specs/fsi.rst](docs/specs/fsi.rst)
- [docs/system/arm/aspeed.rst](docs/system/arm/aspeed.rst)
- [docs/system/arm/imx8m.rst](docs/system/arm/imx8m.rst)
- [docs/system/arm/mps2.rst](docs/system/arm/mps2.rst)
- [docs/system/arm/nrf.rst](docs/system/arm/nrf.rst)
- [docs/system/arm/stm32.rst](docs/system/arm/stm32.rst)
- [docs/system/arm/xlnx-versal-virt.rst](docs/system/arm/xlnx-versal-virt.rst)
- [docs/system/cpu-hotplug.rst](docs/system/cpu-hotplug.rst)
- [docs/system/guest-loader.rst](docs/system/guest-loader.rst)
- [docs/system/replay.rst](docs/system/replay.rst)
- [docs/system/target-arm.rst](docs/system/target-arm.rst)
- [hw/Kconfig](hw/Kconfig)
- [hw/arm/Kconfig](hw/arm/Kconfig)
- [hw/arm/armsse.c](hw/arm/armsse.c)
- [hw/arm/aspeed.c](hw/arm/aspeed.c)
- [hw/arm/aspeed_ast10x0.c](hw/arm/aspeed_ast10x0.c)
- [hw/arm/aspeed_ast1700.c](hw/arm/aspeed_ast1700.c)
- [hw/arm/aspeed_ast2400.c](hw/arm/aspeed_ast2400.c)
- [hw/arm/aspeed_ast2600.c](hw/arm/aspeed_ast2600.c)
- [hw/arm/aspeed_ast27x0-fc.c](hw/arm/aspeed_ast27x0-fc.c)
- [hw/arm/aspeed_ast27x0-ssp.c](hw/arm/aspeed_ast27x0-ssp.c)
- [hw/arm/aspeed_ast27x0-tsp.c](hw/arm/aspeed_ast27x0-tsp.c)
- [hw/arm/aspeed_ast27x0.c](hw/arm/aspeed_ast27x0.c)
- [hw/arm/aspeed_coprocessor_common.c](hw/arm/aspeed_coprocessor_common.c)
- [hw/arm/aspeed_soc_common.c](hw/arm/aspeed_soc_common.c)
- [hw/arm/digic.c](hw/arm/digic.c)
- [hw/arm/digic_boards.c](hw/arm/digic_boards.c)
- [hw/arm/fsl-imx25.c](hw/arm/fsl-imx25.c)
- [hw/arm/fsl-imx31.c](hw/arm/fsl-imx31.c)
- [hw/arm/fsl-imx6.c](hw/arm/fsl-imx6.c)
- [hw/arm/fsl-imx6ul.c](hw/arm/fsl-imx6ul.c)
- [hw/arm/fsl-imx7.c](hw/arm/fsl-imx7.c)
- [hw/arm/fsl-imx8mm.c](hw/arm/fsl-imx8mm.c)
- [hw/arm/fsl-imx8mp.c](hw/arm/fsl-imx8mp.c)
- [hw/arm/imx25_pdk.c](hw/arm/imx25_pdk.c)
- [hw/arm/imx8mm-evk.c](hw/arm/imx8mm-evk.c)
- [hw/arm/imx8mp-evk.c](hw/arm/imx8mp-evk.c)
- [hw/arm/kzm.c](hw/arm/kzm.c)
- [hw/arm/mcimx6ul-evk.c](hw/arm/mcimx6ul-evk.c)
- [hw/arm/mcimx7d-sabre.c](hw/arm/mcimx7d-sabre.c)
- [hw/arm/meson.build](hw/arm/meson.build)
- [hw/arm/microbit.c](hw/arm/microbit.c)
- [hw/arm/mps2-tz.c](hw/arm/mps2-tz.c)
- [hw/arm/mps2.c](hw/arm/mps2.c)
- [hw/arm/mps3r.c](hw/arm/mps3r.c)
- [hw/arm/msf2-soc.c](hw/arm/msf2-soc.c)
- [hw/arm/msf2-som.c](hw/arm/msf2-som.c)
- [hw/arm/musca.c](hw/arm/musca.c)
- [hw/arm/netduino2.c](hw/arm/netduino2.c)
- [hw/arm/netduinoplus2.c](hw/arm/netduinoplus2.c)
- [hw/arm/nrf51_soc.c](hw/arm/nrf51_soc.c)
- [hw/arm/olimex-stm32-h405.c](hw/arm/olimex-stm32-h405.c)
- [hw/arm/sabrelite.c](hw/arm/sabrelite.c)
- [hw/arm/smmu-common.c](hw/arm/smmu-common.c)
- [hw/arm/smmu-internal.h](hw/arm/smmu-internal.h)
- [hw/arm/smmuv3-accel-stubs.c](hw/arm/smmuv3-accel-stubs.c)
- [hw/arm/smmuv3-accel.c](hw/arm/smmuv3-accel.c)
- [hw/arm/smmuv3-accel.h](hw/arm/smmuv3-accel.h)
- [hw/arm/smmuv3-internal.h](hw/arm/smmuv3-internal.h)
- [hw/arm/smmuv3.c](hw/arm/smmuv3.c)
- [hw/arm/stm32f100_soc.c](hw/arm/stm32f100_soc.c)
- [hw/arm/stm32f205_soc.c](hw/arm/stm32f205_soc.c)
- [hw/arm/stm32f405_soc.c](hw/arm/stm32f405_soc.c)
- [hw/arm/stm32vldiscovery.c](hw/arm/stm32vldiscovery.c)
- [hw/arm/tegra241-cmdqv-stubs.c](hw/arm/tegra241-cmdqv-stubs.c)
- [hw/arm/tegra241-cmdqv.c](hw/arm/tegra241-cmdqv.c)
- [hw/arm/tegra241-cmdqv.h](hw/arm/tegra241-cmdqv.h)
- [hw/arm/trace-events](hw/arm/trace-events)
- [hw/arm/xlnx-versal-virt.c](hw/arm/xlnx-versal-virt.c)
- [hw/arm/xlnx-versal.c](hw/arm/xlnx-versal.c)
- [hw/arm/xlnx-zcu102.c](hw/arm/xlnx-zcu102.c)
- [hw/arm/xlnx-zynqmp.c](hw/arm/xlnx-zynqmp.c)
- [hw/core/fw-path-provider.c](hw/core/fw-path-provider.c)
- [hw/core/qdev-fw.c](hw/core/qdev-fw.c)
- [hw/intc/arm_gic.c](hw/intc/arm_gic.c)
- [hw/intc/arm_gic_common.c](hw/intc/arm_gic_common.c)
- [hw/intc/arm_gic_kvm.c](hw/intc/arm_gic_kvm.c)
- [hw/intc/arm_gicv3.c](hw/intc/arm_gicv3.c)
- [hw/intc/arm_gicv3_common.c](hw/intc/arm_gicv3_common.c)
- [hw/intc/arm_gicv3_cpuif.c](hw/intc/arm_gicv3_cpuif.c)
- [hw/intc/arm_gicv3_dist.c](hw/intc/arm_gicv3_dist.c)
- [hw/intc/arm_gicv3_its.c](hw/intc/arm_gicv3_its.c)
- [hw/intc/arm_gicv3_its_common.c](hw/intc/arm_gicv3_its_common.c)
- [hw/intc/arm_gicv3_its_kvm.c](hw/intc/arm_gicv3_its_kvm.c)
- [hw/intc/arm_gicv3_kvm.c](hw/intc/arm_gicv3_kvm.c)
- [hw/intc/arm_gicv3_redist.c](hw/intc/arm_gicv3_redist.c)
- [hw/intc/aspeed_intc.c](hw/intc/aspeed_intc.c)
- [hw/intc/gic_internal.h](hw/intc/gic_internal.h)
- [hw/intc/gicv3_internal.h](hw/intc/gicv3_internal.h)
- [hw/intc/trace-events](hw/intc/trace-events)
- [hw/meson.build](hw/meson.build)
- [hw/misc/Kconfig](hw/misc/Kconfig)
- [hw/misc/armsse-cpuid.c](hw/misc/armsse-cpuid.c)
- [hw/misc/armsse-mhu.c](hw/misc/armsse-mhu.c)
- [hw/misc/imx7_snvs.c](hw/misc/imx7_snvs.c)
- [hw/misc/imx8mp_analog.c](hw/misc/imx8mp_analog.c)
- [hw/misc/imx8mp_ccm.c](hw/misc/imx8mp_ccm.c)
- [hw/misc/imx_rngc.c](hw/misc/imx_rngc.c)
- [hw/misc/iotkit-sysctl.c](hw/misc/iotkit-sysctl.c)
- [hw/misc/iotkit-sysinfo.c](hw/misc/iotkit-sysinfo.c)
- [hw/misc/meson.build](hw/misc/meson.build)
- [hw/misc/mps2-fpgaio.c](hw/misc/mps2-fpgaio.c)
- [hw/misc/mps2-scc.c](hw/misc/mps2-scc.c)
- [hw/misc/nrf51_rng.c](hw/misc/nrf51_rng.c)
- [hw/misc/pvpanic-isa.c](hw/misc/pvpanic-isa.c)
- [hw/misc/pvpanic-mmio.c](hw/misc/pvpanic-mmio.c)
- [hw/misc/pvpanic-pci.c](hw/misc/pvpanic-pci.c)
- [hw/misc/pvpanic.c](hw/misc/pvpanic.c)
- [hw/misc/trace-events](hw/misc/trace-events)
- [hw/ppc/pegasos.c](hw/ppc/pegasos.c)
- [include/hw/arm/armsse-version.h](include/hw/arm/armsse-version.h)
- [include/hw/arm/armsse.h](include/hw/arm/armsse.h)
- [include/hw/arm/aspeed_ast1700.h](include/hw/arm/aspeed_ast1700.h)
- [include/hw/arm/aspeed_coprocessor.h](include/hw/arm/aspeed_coprocessor.h)
- [include/hw/arm/aspeed_soc.h](include/hw/arm/aspeed_soc.h)
- [include/hw/arm/fsl-imx25.h](include/hw/arm/fsl-imx25.h)
- [include/hw/arm/fsl-imx31.h](include/hw/arm/fsl-imx31.h)
- [include/hw/arm/fsl-imx6.h](include/hw/arm/fsl-imx6.h)
- [include/hw/arm/fsl-imx6ul.h](include/hw/arm/fsl-imx6ul.h)
- [include/hw/arm/fsl-imx7.h](include/hw/arm/fsl-imx7.h)
- [include/hw/arm/fsl-imx8mm.h](include/hw/arm/fsl-imx8mm.h)
- [include/hw/arm/fsl-imx8mp.h](include/hw/arm/fsl-imx8mp.h)
- [include/hw/arm/msf2-soc.h](include/hw/arm/msf2-soc.h)
- [include/hw/arm/nrf51_soc.h](include/hw/arm/nrf51_soc.h)
- [include/hw/arm/smmu-common.h](include/hw/arm/smmu-common.h)
- [include/hw/arm/smmuv3-common.h](include/hw/arm/smmuv3-common.h)
- [include/hw/arm/smmuv3.h](include/hw/arm/smmuv3.h)
- [include/hw/arm/stm32f100_soc.h](include/hw/arm/stm32f100_soc.h)
- [include/hw/arm/stm32f205_soc.h](include/hw/arm/stm32f205_soc.h)
- [include/hw/arm/stm32f405_soc.h](include/hw/arm/stm32f405_soc.h)
- [include/hw/arm/xlnx-versal.h](include/hw/arm/xlnx-versal.h)
- [include/hw/arm/xlnx-zynqmp.h](include/hw/arm/xlnx-zynqmp.h)
- [include/hw/core/fw-path-provider.h](include/hw/core/fw-path-provider.h)
- [include/hw/intc/arm_gic.h](include/hw/intc/arm_gic.h)
- [include/hw/intc/arm_gic_common.h](include/hw/intc/arm_gic_common.h)
- [include/hw/intc/arm_gicv3_common.h](include/hw/intc/arm_gicv3_common.h)
- [include/hw/intc/arm_gicv3_its_common.h](include/hw/intc/arm_gicv3_its_common.h)
- [include/hw/intc/aspeed_intc.h](include/hw/intc/aspeed_intc.h)
- [include/hw/misc/armsse-cpuid.h](include/hw/misc/armsse-cpuid.h)
- [include/hw/misc/armsse-mhu.h](include/hw/misc/armsse-mhu.h)
- [include/hw/misc/imx7_snvs.h](include/hw/misc/imx7_snvs.h)
- [include/hw/misc/imx8mp_analog.h](include/hw/misc/imx8mp_analog.h)
- [include/hw/misc/imx8mp_ccm.h](include/hw/misc/imx8mp_ccm.h)
- [include/hw/misc/imx_rngc.h](include/hw/misc/imx_rngc.h)
- [include/hw/misc/iotkit-sysctl.h](include/hw/misc/iotkit-sysctl.h)
- [include/hw/misc/iotkit-sysinfo.h](include/hw/misc/iotkit-sysinfo.h)
- [include/hw/misc/mps2-fpgaio.h](include/hw/misc/mps2-fpgaio.h)
- [include/hw/misc/mps2-scc.h](include/hw/misc/mps2-scc.h)
- [include/hw/misc/nrf51_rng.h](include/hw/misc/nrf51_rng.h)
- [include/hw/misc/pvpanic.h](include/hw/misc/pvpanic.h)
- [qapi/authz.json](qapi/authz.json)
- [qapi/meson.build](qapi/meson.build)
- [qapi/qapi-schema.json](qapi/qapi-schema.json)
- [storage-daemon/qapi/qapi-schema.json](storage-daemon/qapi/qapi-schema.json)
- [tests/functional/aarch64/test_xlnx_versal.py](tests/functional/aarch64/test_xlnx_versal.py)

</details>



This page provides a comprehensive overview of QEMU's ARM virtual platform (`virt` machine) and various ARM System-on-Chip (SoC) board emulations. It covers the implementation details for the ARM `virt` machine including device tree and ACPI generation, GIC interrupt controller configuration, and SMMUv3 IOMMU integration. Additionally, it discusses SoC platform implementations such as ASPEED BMCs, Xilinx ZynqMP and Versal, i.MX, and MPS2/Cortex-M boards.

---

## ARM Virtual Platform (`virt` Machine)

The ARM `virt` machine provides a generic, minimalist virtual ARM platform optimized for virtualization. It exposes virtual devices configured mainly by device tree or ACPI tables to the guest OS, enabling modern ARM OS kernels to boot with full hardware discovery.

### Architecture and Data Flow

The core of the `virt` machine is the `VirtMachineState` structure which holds the state of the system, including devices, memory layout, and configuration. The initialization path begins in `machvirt_init()` which calls a sequence of setup functions to initialize devices, memory, interrupt controllers, and firmware blobs.

```mermaid
graph TB
  subgraph "ARM virt Platform Entities"
    VMS["VirtMachineState (hw/arm/virt.h:184..)"]
    VMC["VirtMachineClass (hw/arm/virt.h:232..)"]
    MACH_INIT["machvirt_init (hw/arm/virt.c:2307..)"]
  end

  subgraph "Device Tree Generation"
    CREATE_FDT["create_fdt (hw/arm/virt.c:286..)"]
    CPU_NODES["fdt_add_cpu_nodes (hw/arm/virt.c:438..)"]
    TIMER_NODES["fdt_add_timer_nodes (hw/arm/virt.c:371..)"]
    GIC_NODE["fdt_add_gic_node (hw/arm/virt.c:595..)"]
  end

  subgraph "ACPI Generation"
    ACPI_BUILD["virt_acpi_build (hw/arm/virt-acpi-build.c:892..)"]
    DSDT_BUILD["build_dsdt (hw/arm/virt-acpi-build.c:620..)"]
    MADT_BUILD["build_madt (hw/arm/virt-acpi-build.c:731..)"]
  end

  subgraph "Memory Layout"
    BASE_MEMMAP["base_memmap (hw/arm/virt.c:175..)"]
    EXT_MEMMAP["extended_memmap (hw/arm/virt.c:235..)"]
    MEM_INIT["virt_memory_init (hw/arm/virt.c:1827..)"]
  end

  VMS --> MACH_INIT
  VMC --> MACH_INIT
  MACH_INIT --> CREATE_FDT
  MACH_INIT --> ACPI_BUILD
  MACH_INIT --> MEM_INIT
  CREATE_FDT --> CPU_NODES
  CREATE_FDT --> TIMER_NODES
  CREATE_FDT --> GIC_NODE
  ACPI_BUILD --> DSDT_BUILD
  ACPI_BUILD --> MADT_BUILD
  MEM_INIT --> BASE_MEMMAP
  MEM_INIT --> EXT_MEMMAP
```

Sources: [hw/arm/virt.h:184-250](), [hw/arm/virt.c:175-235](), [hw/arm/virt.c:2307-2350](), [hw/arm/virt-acpi-build.c:892-980]()

---

### Machine Initialization Sequence

The `machvirt_init()` function orchestrates machine initialization:

- Initializes CPUs (`virt_cpu_post_init`)
- Configures memory regions (`virt_memory_init`)
- Creates boot ROM flash region (`virt_flash_create`)
- Sets up `fw_cfg` configuration storage
- Instantiates platform devices such as UART, RTC, GPIO, VirtIO devices
- Configures the GIC interrupt controller
- Sets up PCIe and SMMUv3 if enabled
- Creates platform bus and finalizes the device tree and ACPI tables

```mermaid
graph TD
    A["machvirt_init (hw/arm/virt.c:2307..)"] --> B["virt_cpu_post_init (hw/arm/virt.c:2291..)"]
    B --> C["virt_memory_init (hw/arm/virt.c:1827..)"]
    C --> D["virt_flash_create (hw/arm/virt.c:1297..)"]
    D --> E["create_fw_cfg (hw/arm/virt.c:1392..)"]
    E --> F["create_uart (hw/arm/virt.c:1146..)"]
    F --> G["create_rtc (hw/arm/virt.c:1168..)"]
    G --> H["create_gpio_devices (hw/arm/virt.c:1193..)"]
    H --> I["create_virtio_devices (hw/arm/virt.c:1690..)"]
    I --> J["create_gic (hw/arm/virt.c:1012..)"]
    J --> K["create_smmu (hw/arm/virt.c:1507..)"]
    K --> L["create_pcie (hw/arm/virt.c:1550..)"]
    L --> M["create_platform_bus (hw/arm/virt.c:1771..)"]
    M --> N["virt_machine_done (hw/arm/virt.c:1855..)"]
    N --> O["virt_acpi_setup (hw/arm/virt.c:1918..)"]
```

Sources: [hw/arm/virt.c:1146-1804](), [hw/arm/virt.c:2307-2400]()

---

### Device Tree Generation

QEMU uses device tree (FDT) to describe the hardware to the guest:

- `create_fdt()` initializes the root device tree blob with base properties like compatible strings and address/size cell counts.
- Entropy nodes for guest randomization are added (`create_randomness`).
- CPUs are described with affinity and PSCI support by `fdt_add_cpu_nodes()`.
- Timer nodes and GIC interrupt controller nodes are added with `fdt_add_timer_nodes()` and `fdt_add_gic_node()`.
- Other peripherals such as UART, flash, GPIO, VirtIO devices, and PCIe are incorporated into the device tree.

Key device-tree related functions:

| Function            | Description                                 | Location         |
|---------------------|---------------------------------------------|------------------|
| `create_fdt`        | Creates top-level device tree blob           | hw/arm/virt.c:286 |
| `fdt_add_cpu_nodes` | Adds CPU nodes with MPIDR affinity values    | hw/arm/virt.c:438 |
| `fdt_add_timer_nodes` | Adds timer nodes (generic timer, etc)        | hw/arm/virt.c:371 |
| `fdt_add_gic_node`  | Adds GIC interrupt controller node            | hw/arm/virt.c:595 |

Sources: [hw/arm/virt.c:286-360](), [hw/arm/virt.c:371-430](), [hw/arm/virt.c:438-550]()

---

### ACPI Table Generation

The ARM virt platform supports ACPI table generation for guests requiring ACPI instead of device tree. The main entry is `virt_acpi_build()` which generates RSDP, FADT, DSDT, MADT, GTDT, and more.

The ACPI DSDT defines:

- CPU devices (`acpi_dsdt_add_cpus`) with HID "ACPI0007"
- PL011 UART device (`acpi_dsdt_add_uart`)
- NOR Flash devices (`acpi_dsdt_add_flash`)
- PCI Express root bridge and generic host bridges (`acpi_dsdt_add_pci`)
- GPIO controller device (`acpi_dsdt_add_gpio`)
- Other ACPI components such as timer, watchdog, and more

```mermaid
graph TD
    ACPI_BUILD["virt_acpi_build (hw/arm/virt-acpi-build.c:892..)"] --> RSDP["build_rsdp (hw/arm/virt-acpi-build.c:413)"]
    ACPI_BUILD --> DSDT["build_dsdt (hw/arm/virt-acpi-build.c:620)"]
    DSDT --> CPU_DEV["acpi_dsdt_add_cpus (hw/arm/virt-acpi-build.c:77..)"]
    DSDT --> UART_DEV["acpi_dsdt_add_uart (hw/arm/virt-acpi-build.c:90)"]
    DSDT --> FLASH_DEV["acpi_dsdt_add_flash (hw/arm/virt-acpi-build.c:108)"]
    DSDT --> PCI_DEV["acpi_dsdt_add_pci (hw/arm/virt-acpi-build.c:149)"]
    DSDT --> GPIO_DEV["acpi_dsdt_add_gpio (hw/arm/virt-acpi-build.c:195)"]
    ACPI_BUILD --> MADT["build_madt (hw/arm/virt-acpi-build.c:731)"]
    ACPI_BUILD --> FADT["build_fadt_rev6 (hw/arm/virt-acpi-build.c:580)"]
    ACPI_BUILD --> MCFG["build_mcfg (hw/arm/virt-acpi-build.c:569)"]
    ACPI_BUILD --> GTDT["build_gtdt (hw/arm/virt-acpi-build.c:325)"]
```

Sources: [hw/arm/virt-acpi-build.c:620-750](), [hw/arm/virt-acpi-build.c:892-980]()

---

### GIC (Generic Interrupt Controller) Configuration

QEMU supports multiple GIC versions in the virt machine allowing matching of guest CPU capabilities:

- **GICv2**: Basic distributor and CPU interfaces [hw/arm/virt.c:906-945]()
- **GICv3**: Includes redistributors plus optional ITS (Interrupt Translation Service) [hw/arm/virt.c:945-998]()
- **GICv5**: Supports more advanced interrupt controller features [hw/arm/virt.c:1044-1100]()

If ITS is enabled, it is created and attached to the GICv3 device (`hw/intc/arm_gicv3_its.c`).

```mermaid
graph TD
    GIC_SETUP["create_gic (hw/arm/virt.c:1012..)"] --> VER_CHECK{"Check GIC Version"}
    VER_CHECK -- "GICv2" --> GICV2["GICv2 setup (hw/arm/virt.c:906..)"]
    VER_CHECK -- "GICv3" --> GICV3["GICv3 setup (hw/arm/virt.c:945..)"]
    VER_CHECK -- "GICv5" --> GICV5["GICv5 setup (hw/arm/virt.c:1044..)"]
    GICV3 --> ITS_CHECK{"ITS Enabled?"}
    ITS_CHECK -- "Yes" --> ITS["create_its (hw/arm/virt.c:862..)"]
```

Sources: [hw/arm/virt.c:862-1100](), [hw/intc/arm_gicv3_its.c:1-50]()

---

### SMMUv3 IOMMU Integration

QEMU implements the ARM SMMUv3 System Memory Management Unit for IO address translation and DMA protection (`hw/arm/smmuv3.c`).

- The SMMUv3 device is created if the machine’s `iommu` property is set to `"smmuv3"` [hw/arm/virt.c:1507-1548]()
- SMMUv3 device exposes MMIO registers and manages page table walks for guest IO memory translation.
- The device links into ACPI's IORT (IO Remapping Table) for system description [hw/arm/virt-acpi-build.c:892-950]().
- The SMMU implementation handles command/event queues and context descriptors via `smmuv3_trigger_irq()` [hw/arm/smmuv3.c:53-89]() and `queue_read()` [hw/arm/smmuv3.c:111-126]().

Sources: [hw/arm/virt.c:1507-1548](), [hw/arm/virt-acpi-build.c:900-950](), [hw/arm/smmuv3.c:53-126]()

---

### Memory Map and Layout

`base_memmap[]` and `extended_memmap[]` arrays define fixed address regions:

| Device             | Address Start | Size          | Enum Identifier      |
|--------------------|---------------|---------------|---------------------|
| Flash              | 0x00000000    | 128 MB        | `VIRT_FLASH`        |
| CPU Peripherals    | 0x08000000    | 128 KB        | `VIRT_CPUPERIPHS`   |
| GIC Distributor    | 0x08000000    | 64 KB         | `VIRT_GIC_DIST`     |
| GIC CPU Interface  | 0x08010000    | 64 KB         | `VIRT_GIC_CPU`      |
| UART0              | 0x09000000    | 4 KB          | `VIRT_UART0`        |
| RTC                | 0x09010000    | 4 KB          | `VIRT_RTC`          |
| FW_CFG             | 0x09020000    | 24 B          | `VIRT_FW_CFG`       |
| GPIO               | 0x09030000    | 4 KB          | `VIRT_GPIO`         |
| VirtIO MMIO        | 0x0A000000    | 512 B each    | `VIRT_MMIO`         |
| PCIe MMIO          | 0x10000000    | ~752 MB       | `VIRT_PCIE_MMIO`    |
| PCIe ECAM          | 0x3F000000    | 16 MB         | `VIRT_PCIE_ECAM`    |
| RAM                | 0x40000000    | Variable      | `VIRT_MEM`          |

The extended memory map adds:

- High memory GIC redistributor (64 MB)
- High PCIe ECAM region (256 MB)
- Large 64-bit PCIe MMIO space (default 512 GB)

Sources: [hw/arm/virt.c:175-195](), [hw/arm/virt.c:235-241]()

---

### Platform Device Setup

The virt machine instantiates other platform devices critical for guest OS operation:

- **PL011 UART**: Primary serial console device, initialized via `create_uart()` [hw/arm/virt.c:1146-1166]()
- **PL061 GPIO**: General-purpose IO, used for system events (power button, reset) [hw/arm/virt.c:1193-1220]()
- **RTC**: Real-time clock device (PL031 or goldfish) [hw/arm/virt.c:1168-1191]()
- **Platform Bus**: Central bus for dynamically attaching sysbus devices [hw/arm/virt.c:1771-1804]()

Sources: [hw/arm/virt.c:1146-1220](), [hw/arm/virt.c:1771-1804]()

---

## ARM SoC Platforms

### ASPEED BMCs

The ASPEED family emulates baseboard management controllers (BMCs) commonly used in server platforms (`hw/arm/aspeed.c`, `include/hw/arm/aspeed_soc.h`).

- The ASPEED machine class wraps the `AspeedSoCState` which encapsulates the SoC device state and memory maps (`hw/arm/aspeed_ast2600.c`).
- SMP boot relies on a mailbox mechanism at fixed addresses to synchronize secondary CPUs; `aspeed_write_smpboot()` writes the SMP startup code [hw/arm/aspeed.c:34-65]().
- The SoC includes multiple UARTs configured as serial devices connected to QEMU's serial subsystems [hw/arm/aspeed.c:111-127]().
- Peripheral devices like SDHCI controllers with attached drives are created and attached [hw/arm/aspeed.c:80-109]().
- Hardware straps and machine settings are configured dynamically based on passed options during machine initialization [hw/arm/aspeed.c:129-178]().

Sources: [hw/arm/aspeed.c:1-178](), [include/hw/arm/aspeed_soc.h:1-115](), [hw/arm/aspeed_ast2600.c:22-87]()

---

### Xilinx ZynqMP and Versal

The Xilinx Zynq UltraScale+ MPSoC (ZynqMP) and Versal platforms are complex SoCs combining ARM CPUs and FPGA fabric (`hw/arm/xlnx-zynqmp.c`, `hw/arm/xlnx-versal.c`).

- QEMU implements these platforms with detailed register and device emulation, mapping interrupt controllers (`xlnx_zynqmp_gic_regions`) and complex peripherals.
- The platforms integrate ARM CPUs, DDR controllers, PCIe, USB, and other peripherals.
- These machines are selectable via machine types and configure the CPU, memory map (`VERSAL_MAP`), and SoC peripherals on initialization.
- The underlying FPGA fabric devices can be exposed through QEMU PCI/Platform bus devices.

Sources: [hw/arm/xlnx-zynqmp.c:1-210](), [hw/arm/xlnx-versal.c:231-290]()

---

### i.MX Platforms

i.MX platforms emulate NXP's ARM SoCs with integrated peripherals:

- Implementation is in `hw/arm/fsl-imx6.c` which models the SoC’s MMIO registers, interrupt controllers, and devices.
- It provides support for boot mechanisms, boot RAM, and device enumeration via device tree.
- The platform supports essential SoC components like UARTs, timers, and GPIO controllers.

Sources: [hw/arm/meson.build:18-43]()

---

### MPS2 / Cortex-M Platforms

These platforms emulate ARM Cortex-M microcontrollers and MPS2 platforms aimed at bare-metal and embedded development:

- Support is provided by `hw/arm/armv7m.c`, `hw/arm/mps2.c`, and `hw/arm/mps2-tz.c` (controlled via `CONFIG_ARM_V7M` and `CONFIG_MPS2` in `hw/arm/Kconfig`).
- The machines emulate ARMv7-M cores and associated devices such as timers, NVIC interrupt controllers, and debug units.
- They are designed for small and embedded system testing and emulation.

Sources: [hw/arm/Kconfig:280-286](), [hw/arm/meson.build:79-80]()

---

# Summary Table of ARM Platforms in QEMU

| Platform        | Machine Type   | Key Features                                      | Main Files                   |
|-----------------|----------------|--------------------------------------------------|------------------------------|
| ARM virt        | `virt`         | Device tree/ACPI generation, GICv2/v3/v5, SMMUv3 | hw/arm/virt.c, hw/arm/virt-acpi-build.c |
| ASPEED BMC      | `aspeed`       | BMC emulation, SMP mailbox boot, multiple UARTs  | hw/arm/aspeed.c              |
| Xilinx ZynqMP   | `xlnx-zynqmp`  | MPSoC emulation, FPGA, DDR, PCIe                  | hw/arm/xlnx-zynqmp.c         |
| Xilinx Versal   | `xlnx-versal`  | Advanced SoC with PCIe, AXI buses                  | hw/arm/xlnx-versal.c         |
| i.MX            | `imx6`         | Embedded SoC with UART, GPIO, timers                | hw/arm/fsl-imx6.c            |
| MPS2 / Cortex-M | `mps2`, `v7m`  | Cortex-M / baremetal embedded platform             | hw/arm/mps2-tz.c, hw/arm/armv7m.c |

---

# Conclusions

QEMU's ARM virtual and SoC platforms provide a rich set of machine types and board configurations to support ARM virtualization, development, and embedded system emulation. The `virt` machine balances simplicity and extensibility by relying on device tree and ACPI for hardware description, and supports key ARM architectural features such as multiple GIC versions and the SMMUv3 IOMMU.

In parallel, many ARM SoC platforms emulate feature-rich hardware integrating CPUs, peripherals, and boot mechanisms appropriate for embedded Linux and bare-metal software development.

---

# References

Files discussed with line ranges:

- `hw/arm/virt.c:175-241, 1146-1804, 2307-2400`  
- `hw/arm/virt-acpi-build.c:620-980`  
- `hw/arm/smmuv3.c:53-126`  
- `hw/arm/aspeed.c:34-178`  
- `hw/arm/xlnx-zynqmp.c:1-210`  
- `hw/arm/xlnx-versal.c:231-290`  
- `include/hw/arm/virt.h:184-250`  
- `include/hw/arm/aspeed_soc.h:1-115`  

---

This document may be updated as the ARM platform implementations evolve and additional SoC support is added.

---

# Page: Memory Devices and NUMA

# Memory Devices and NUMA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/kvm/kvm-all.c](accel/kvm/kvm-all.c)
- [accel/kvm/kvm-cpus.h](accel/kvm/kvm-cpus.h)
- [accel/kvm/trace-events](accel/kvm/trace-events)
- [accel/stubs/kvm-stub.c](accel/stubs/kvm-stub.c)
- [backends/hostmem-epc.c](backends/hostmem-epc.c)
- [backends/hostmem-file.c](backends/hostmem-file.c)
- [backends/hostmem-memfd.c](backends/hostmem-memfd.c)
- [backends/hostmem-ram.c](backends/hostmem-ram.c)
- [backends/hostmem-shm.c](backends/hostmem-shm.c)
- [backends/hostmem.c](backends/hostmem.c)
- [docs/devel/memory.rst](docs/devel/memory.rst)
- [hw/dma/xlnx_dpdma.c](hw/dma/xlnx_dpdma.c)
- [hw/virtio/virtio-mem.c](hw/virtio/virtio-mem.c)
- [include/exec/cpu-common.h](include/exec/cpu-common.h)
- [include/hw/dma/xlnx_dpdma.h](include/hw/dma/xlnx_dpdma.h)
- [include/hw/i386/hostmem-epc.h](include/hw/i386/hostmem-epc.h)
- [include/hw/virtio/virtio-mem.h](include/hw/virtio/virtio-mem.h)
- [include/qapi/dealloc-visitor.h](include/qapi/dealloc-visitor.h)
- [include/qemu/cutils.h](include/qemu/cutils.h)
- [include/qemu/mmap-alloc.h](include/qemu/mmap-alloc.h)
- [include/qemu/osdep.h](include/qemu/osdep.h)
- [include/qemu/sockets.h](include/qemu/sockets.h)
- [include/system/hostmem.h](include/system/hostmem.h)
- [include/system/kvm.h](include/system/kvm.h)
- [include/system/memory.h](include/system/memory.h)
- [include/system/ram-discard-manager.h](include/system/ram-discard-manager.h)
- [include/system/ram_addr.h](include/system/ram_addr.h)
- [include/system/ramblock.h](include/system/ramblock.h)
- [qapi/sockets.json](qapi/sockets.json)
- [scripts/coccinelle/memory-region-housekeeping.cocci](scripts/coccinelle/memory-region-housekeeping.cocci)
- [system/memory-internal.h](system/memory-internal.h)
- [system/memory.c](system/memory.c)
- [system/physmem.c](system/physmem.c)
- [system/ram-block-attributes.c](system/ram-block-attributes.c)
- [system/ram-discard-manager.c](system/ram-discard-manager.c)
- [tests/unit/test-cutils.c](tests/unit/test-cutils.c)
- [util/cutils.c](util/cutils.c)
- [util/hexdump.c](util/hexdump.c)
- [util/mmap-alloc.c](util/mmap-alloc.c)
- [util/oslib-posix.c](util/oslib-posix.c)
- [util/oslib-win32.c](util/oslib-win32.c)
- [util/qemu-sockets.c](util/qemu-sockets.c)

</details>



This document details QEMU's memory device infrastructure, including DIMM, NVDIMM, and Virtio-MEM support, as well as NUMA (Non-Uniform Memory Access) topology configuration, host memory backends, and ACPI integration.

## Overview

QEMU supports several categories of memory devices that allow for dynamic memory management and guest topology awareness:

- **PC-DIMM**: Standard hotpluggable memory modules.
- **NVDIMM**: Non-volatile DIMM modules providing persistent memory semantics.
- **Virtio-MEM**: Paravirtualized memory devices for fine-grained, dynamic memory resizing [hw/virtio/virtio-mem.c:2]().

These devices integrate with platform-specific memory layouts and NUMA topology to provide the guest OS with detailed information through ACPI tables such as SRAT, NFIT, and HMAT.

Sources: [hw/virtio/virtio-mem.c:2-12]()

---

## Memory Device Types

### PC-DIMM Device

The `PCDIMMDevice` represents a standard memory DIMM. It is a QOM device that implements the `MemoryDeviceClass` interface to participate in the hotplug framework. It requires a `hostmem` property pointing to a `HostMemoryBackend`.

```mermaid
graph TB
    subgraph "Device Hierarchy"
        DeviceState["DeviceState<br/>(base class)"]
        PCDIMMDevice["PCDIMMDevice<br/>hw/mem/pc-dimm.c"]
        NVDIMMDevice["NVDIMMDevice<br/>hw/mem/nvdimm.c"]
        
        DeviceState --> PCDIMMDevice
        PCDIMMDevice --> NVDIMMDevice
    end
    
    subgraph "Interface Implementation"
        MemoryDeviceClass["MemoryDeviceClass<br/>include/hw/mem/memory-device.h"]
        PCDIMMDeviceClass["PCDIMMDeviceClass<br/>include/hw/mem/pc-dimm.h"]
        
        PCDIMMDeviceClass -.implements.-> MemoryDeviceClass
    end
    
    subgraph "Properties"
        Addr["addr: uint64_t<br/>PC_DIMM_ADDR_PROP"]
        Node["node: uint32_t<br/>PC_DIMM_NODE_PROP"]
        Slot["slot: int32_t<br/>PC_DIMM_SLOT_PROP"]
        Memdev["memdev: HostMemoryBackend<br/>backends/hostmem.c"]
    end
    
    PCDIMMDevice --> Addr
    PCDIMMDevice --> Node
    PCDIMMDevice --> Slot
    PCDIMMDevice --> Memdev
```

Sources: [backends/hostmem.c:1-15]()

### NVDIMM Device

`NVDIMMDevice` extends `PCDIMMDevice` to provide non-volatile memory. It manages a label storage area for namespace metadata, typically at the end of the memory backend.

- **Label Data**: Guest-accessible metadata for managing namespaces.
- **Persistence**: Can notify the guest via the `unarmed` flag if the backend cannot guarantee write persistence.

```mermaid
graph LR
    subgraph "NVDIMM Components"
        NVDIMMDevice["NVDIMMDevice<br/>hw/mem/nvdimm.c"]
        LabelData["label_data<br/>Label Storage Area"]
        nvdimm_mr["nvdimm_mr<br/>MemoryRegion (Alias)"]
    end
    
    subgraph "ACPI Integration"
        NfitTable["NFIT Table<br/>hw/acpi/nvdimm.c"]
        DsmMethods["_DSM Methods<br/>NVDIMM_ACPI_IO_BASE"]
    end
    
    NVDIMMDevice --> LabelData
    NVDIMMDevice --> nvdimm_mr
    NVDIMMDevice --> NfitTable
    NfitTable --> DsmMethods
```

Sources: [backends/hostmem.c:1-15]()

### Virtio-MEM Device

`VirtIOMEM` provides dynamic memory resizing by logically plugging/unplugging memory blocks within a large reserved region [hw/virtio/virtio-mem.c:167-180]().

- **Block Size**: Typically aligned to THP (Transparent Huge Page) size to avoid performance degradation [hw/virtio/virtio-mem.c:58-143]().
- **Default Block Size & THP**: QEMU automatically probes host transparent huge page size via `virtio_mem_thp_size()` [hw/virtio/virtio-mem.c:104-143]() and calculates block sizes using `virtio_mem_default_block_size()` [hw/virtio/virtio-mem.c:145-154]().

Sources: [hw/virtio/virtio-mem.c:58-154]()

---

## Memory Device Infrastructure

### MemoryDeviceClass Interface

The `MemoryDeviceClass` interface defines the contract for all memory-providing devices. Key functions include:
- `get_addr()`: Returns the guest physical address.
- `get_memory_region()`: Returns the underlying `MemoryRegion` [system/memory.h:39-43]().
- `get_memslots()`: Returns the number of KVM/vhost memslots required.

Sources: [system/memory.h:39-43]()

### Memslot Management

QEMU tracks memslot usage to prevent exceeding hypervisor limits (KVM/vhost). KVM memslot limits and allocation state are handled via `KVMMemoryListener` structures and helper functions in acceleration code [accel/kvm/kvm-all.c:204-231]().

```mermaid
graph TB
    subgraph "KVM Memslot Management"
        KVMMemoryListener["KVMMemoryListener<br/>accel/kvm/kvm-all.c"]
        KVMSlot["KVMSlot<br/>slots[] array"]
        kvm_slots_grow["kvm_slots_grow()<br/>accel/kvm/kvm-all.c:212"]
    end

    KVMMemoryListener --> KVMSlot
    kvm_slots_grow --> KVMSlot
```

Sources: [accel/kvm/kvm-all.c:204-231]()

---

## NUMA Topology Configuration and Host Memory Backends

### Host Memory Backend Configuration

NUMA node affinity and memory policies are configured via `HostMemoryBackend` instances (`backends/hostmem.c`). These backends interface directly with host NUMA nodes using standard interfaces like `libnuma`.

- `host_memory_backend_get_host_nodes()`: Retrieves the bitmap of host NUMA nodes bound to the memory backend [backends/hostmem.c:87-114]().
- `host_memory_backend_set_host_nodes()`: Configures host node affinity [backends/hostmem.c:117-142]().
- `host_memory_backend_set_merge()`: Controls memory merging (`QEMU_MADV_MERGEABLE`) via `qemu_madvise()` [backends/hostmem.c:171-193]().

```mermaid
graph TB
    subgraph "Host Memory Backend Space"
        HostMemoryBackend["HostMemoryBackend<br/>backends/hostmem.c"]
        host_memory_backend_set_host_nodes["host_memory_backend_set_host_nodes()<br/>backends/hostmem.c:117"]
        host_memory_backend_set_merge["host_memory_backend_set_merge()<br/>backends/hostmem.c:171"]
    end

    subgraph "Host OS Integration"
        NumaBitmap["backend->host_nodes bitmap"]
        Madvise["qemu_madvise()"]
    end

    HostMemoryBackend --> host_memory_backend_set_host_nodes
    HostMemoryBackend --> host_memory_backend_set_merge
    host_memory_backend_set_host_nodes --> NumaBitmap
    host_memory_backend_set_merge --> Madvise
```

Sources: [backends/hostmem.c:87-193]()

---

## Implementation Details

### Physical Memory & AddressSpace Dispatch

Physical memory access and RAM allocation blocks are managed globally via `ram_list` [system/physmem.c:96-96]() and dispatched through multi-level page tables (`AddressSpaceDispatch`) [system/physmem.c:138-145]().

```mermaid
graph TB
    subgraph "Dispatch Architecture"
        AddressSpace["AddressSpace<br/>system/memory.c:51"]
        Dispatch["AddressSpaceDispatch<br/>system/physmem.c:138"]
        PhysMap["phys_map (Trie)<br/>PhysPageEntry"]
        MemoryRegionSection["MemoryRegionSection<br/>system/memory.h:97"]
    end

    AddressSpace --> Dispatch
    Dispatch --> PhysMap
    PhysMap --> MemoryRegionSection
```

Sources: [system/physmem.c:96-145](), [system/memory.c:48-52](), [system/memory.h:97-106]()

---

## ACPI and Firmware Integration

### NFIT and Memory Controllers

QEMU builds ACPI tables (such as SRAT, NFIT, and HMAT) to describe memory devices and NUMA distance/affinity to the guest firmware and OS. Memory regions registered via `MemoryRegionSection` are translated into ACPI address space structures during platform initialization.

Sources: [system/memory.h:97-106]()

---

# Page: Other Machine Platforms

# Other Machine Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/devices/hppa-softmmu/default.mak](configs/devices/hppa-softmmu/default.mak)
- [configs/devices/loongarch64-softmmu/default.mak](configs/devices/loongarch64-softmmu/default.mak)
- [configs/devices/mips-softmmu/common.mak](configs/devices/mips-softmmu/common.mak)
- [configs/devices/mips64-softmmu/default.mak](configs/devices/mips64-softmmu/default.mak)
- [configs/devices/mips64el-softmmu/default.mak](configs/devices/mips64el-softmmu/default.mak)
- [configs/devices/or1k-softmmu/default.mak](configs/devices/or1k-softmmu/default.mak)
- [configs/devices/ppc-softmmu/default.mak](configs/devices/ppc-softmmu/default.mak)
- [configs/devices/ppc64-softmmu/default.mak](configs/devices/ppc64-softmmu/default.mak)
- [configs/devices/riscv32-softmmu/default.mak](configs/devices/riscv32-softmmu/default.mak)
- [configs/devices/riscv64-softmmu/default.mak](configs/devices/riscv64-softmmu/default.mak)
- [configs/devices/s390x-softmmu/default.mak](configs/devices/s390x-softmmu/default.mak)
- [configs/devices/xtensa-softmmu/default.mak](configs/devices/xtensa-softmmu/default.mak)
- [disas/sh4.c](disas/sh4.c)
- [docs/specs/riscv-aia.rst](docs/specs/riscv-aia.rst)
- [docs/specs/riscv-iommu.rst](docs/specs/riscv-iommu.rst)
- [docs/spin/tcg-exclusive.promela](docs/spin/tcg-exclusive.promela)
- [docs/system/riscv/milkv-duo.rst](docs/system/riscv/milkv-duo.rst)
- [docs/system/riscv/mips.rst](docs/system/riscv/mips.rst)
- [docs/system/riscv/riscv-server-ref.rst](docs/system/riscv/riscv-server-ref.rst)
- [docs/system/riscv/virt.rst](docs/system/riscv/virt.rst)
- [docs/system/target-riscv.rst](docs/system/target-riscv.rst)
- [hw/audio/via-ac97.c](hw/audio/via-ac97.c)
- [hw/char/ipoctal232.c](hw/char/ipoctal232.c)
- [hw/char/mcf_uart.c](hw/char/mcf_uart.c)
- [hw/char/riscv_htif.c](hw/char/riscv_htif.c)
- [hw/char/sh_serial.c](hw/char/sh_serial.c)
- [hw/core/loader-fit.c](hw/core/loader-fit.c)
- [hw/core/platform-bus.c](hw/core/platform-bus.c)
- [hw/display/artist.c](hw/display/artist.c)
- [hw/display/cg3.c](hw/display/cg3.c)
- [hw/display/exynos4210_fimd.c](hw/display/exynos4210_fimd.c)
- [hw/display/g364fb.c](hw/display/g364fb.c)
- [hw/display/jazz_led.c](hw/display/jazz_led.c)
- [hw/display/macfb.c](hw/display/macfb.c)
- [hw/display/next-fb.c](hw/display/next-fb.c)
- [hw/display/sm501.c](hw/display/sm501.c)
- [hw/display/tcx.c](hw/display/tcx.c)
- [hw/hppa/Kconfig](hw/hppa/Kconfig)
- [hw/hppa/hppa_hardware.h](hw/hppa/hppa_hardware.h)
- [hw/hppa/machine.c](hw/hppa/machine.c)
- [hw/hppa/meson.build](hw/hppa/meson.build)
- [hw/i386/vmmouse.c](hw/i386/vmmouse.c)
- [hw/i386/vmport.c](hw/i386/vmport.c)
- [hw/i386/xen/xen_pvdevice.c](hw/i386/xen/xen_pvdevice.c)
- [hw/input/pckbd.c](hw/input/pckbd.c)
- [hw/intc/Kconfig](hw/intc/Kconfig)
- [hw/intc/grlib_irqmp.c](hw/intc/grlib_irqmp.c)
- [hw/intc/loongarch_dintc.c](hw/intc/loongarch_dintc.c)
- [hw/intc/loongarch_dintc_kvm.c](hw/intc/loongarch_dintc_kvm.c)
- [hw/intc/loongarch_extioi.c](hw/intc/loongarch_extioi.c)
- [hw/intc/loongarch_extioi_common.c](hw/intc/loongarch_extioi_common.c)
- [hw/intc/loongarch_extioi_kvm.c](hw/intc/loongarch_extioi_kvm.c)
- [hw/intc/loongarch_ipi.c](hw/intc/loongarch_ipi.c)
- [hw/intc/loongarch_ipi_kvm.c](hw/intc/loongarch_ipi_kvm.c)
- [hw/intc/loongarch_pch_msi.c](hw/intc/loongarch_pch_msi.c)
- [hw/intc/loongarch_pch_pic.c](hw/intc/loongarch_pch_pic.c)
- [hw/intc/loongarch_pic_common.c](hw/intc/loongarch_pic_common.c)
- [hw/intc/loongarch_pic_kvm.c](hw/intc/loongarch_pic_kvm.c)
- [hw/intc/loongson_ipi.c](hw/intc/loongson_ipi.c)
- [hw/intc/loongson_ipi_common.c](hw/intc/loongson_ipi_common.c)
- [hw/intc/meson.build](hw/intc/meson.build)
- [hw/intc/mips_gic.c](hw/intc/mips_gic.c)
- [hw/intc/sh_intc.c](hw/intc/sh_intc.c)
- [hw/intc/sifive_plic.c](hw/intc/sifive_plic.c)
- [hw/ipack/ipack.c](hw/ipack/ipack.c)
- [hw/ipack/tpci200.c](hw/ipack/tpci200.c)
- [hw/isa/i82378.c](hw/isa/i82378.c)
- [hw/isa/vt82c686.c](hw/isa/vt82c686.c)
- [hw/loongarch/Kconfig](hw/loongarch/Kconfig)
- [hw/loongarch/boot.c](hw/loongarch/boot.c)
- [hw/loongarch/fw_cfg.c](hw/loongarch/fw_cfg.c)
- [hw/loongarch/fw_cfg.h](hw/loongarch/fw_cfg.h)
- [hw/loongarch/meson.build](hw/loongarch/meson.build)
- [hw/loongarch/virt-acpi-build.c](hw/loongarch/virt-acpi-build.c)
- [hw/loongarch/virt-fdt-build.c](hw/loongarch/virt-fdt-build.c)
- [hw/loongarch/virt.c](hw/loongarch/virt.c)
- [hw/m68k/Kconfig](hw/m68k/Kconfig)
- [hw/m68k/an5206.c](hw/m68k/an5206.c)
- [hw/m68k/bootinfo.h](hw/m68k/bootinfo.h)
- [hw/m68k/mcf5206.c](hw/m68k/mcf5206.c)
- [hw/m68k/mcf5208.c](hw/m68k/mcf5208.c)
- [hw/m68k/mcf_intc.c](hw/m68k/mcf_intc.c)
- [hw/m68k/meson.build](hw/m68k/meson.build)
- [hw/m68k/next-cube.c](hw/m68k/next-cube.c)
- [hw/m68k/q800.c](hw/m68k/q800.c)
- [hw/m68k/virt.c](hw/m68k/virt.c)
- [hw/mips/Kconfig](hw/mips/Kconfig)
- [hw/mips/bootloader.c](hw/mips/bootloader.c)
- [hw/mips/boston.c](hw/mips/boston.c)
- [hw/mips/cps.c](hw/mips/cps.c)
- [hw/mips/fuloong2e.c](hw/mips/fuloong2e.c)
- [hw/mips/jazz.c](hw/mips/jazz.c)
- [hw/mips/loongson3_bootp.c](hw/mips/loongson3_bootp.c)
- [hw/mips/loongson3_bootp.h](hw/mips/loongson3_bootp.h)
- [hw/mips/loongson3_virt.c](hw/mips/loongson3_virt.c)
- [hw/mips/malta.c](hw/mips/malta.c)
- [hw/mips/meson.build](hw/mips/meson.build)
- [hw/mips/mips_int.c](hw/mips/mips_int.c)
- [hw/misc/djmemc.c](hw/misc/djmemc.c)
- [hw/misc/iosb.c](hw/misc/iosb.c)
- [hw/misc/lasi.c](hw/misc/lasi.c)
- [hw/misc/mac_via.c](hw/misc/mac_via.c)
- [hw/misc/macio/cuda.c](hw/misc/macio/cuda.c)
- [hw/misc/macio/macio.c](hw/misc/macio/macio.c)
- [hw/misc/macio/pmu.c](hw/misc/macio/pmu.c)
- [hw/misc/macio/trace-events](hw/misc/macio/trace-events)
- [hw/misc/mchp_pfsoc_ioscb.c](hw/misc/mchp_pfsoc_ioscb.c)
- [hw/misc/mchp_pfsoc_sysreg.c](hw/misc/mchp_pfsoc_sysreg.c)
- [hw/misc/mips_cmgcr.c](hw/misc/mips_cmgcr.c)
- [hw/misc/mips_cpc.c](hw/misc/mips_cpc.c)
- [hw/misc/mips_itu.c](hw/misc/mips_itu.c)
- [hw/misc/mos6522.c](hw/misc/mos6522.c)
- [hw/misc/riscv_cmgcr.c](hw/misc/riscv_cmgcr.c)
- [hw/misc/riscv_cpc.c](hw/misc/riscv_cpc.c)
- [hw/net/tulip.c](hw/net/tulip.c)
- [hw/net/tulip.h](hw/net/tulip.h)
- [hw/pci-host/Kconfig](hw/pci-host/Kconfig)
- [hw/pci-host/articia.c](hw/pci-host/articia.c)
- [hw/pci-host/aspeed_pcie.c](hw/pci-host/aspeed_pcie.c)
- [hw/pci-host/astro.c](hw/pci-host/astro.c)
- [hw/pci-host/meson.build](hw/pci-host/meson.build)
- [hw/pci-host/sh_pci.c](hw/pci-host/sh_pci.c)
- [hw/pci-host/trace-events](hw/pci-host/trace-events)
- [hw/pci/Kconfig](hw/pci/Kconfig)
- [hw/pci/pcie_host.c](hw/pci/pcie_host.c)
- [hw/ppc/Kconfig](hw/ppc/Kconfig)
- [hw/ppc/e500.c](hw/ppc/e500.c)
- [hw/ppc/e500.h](hw/ppc/e500.h)
- [hw/ppc/e500plat.c](hw/ppc/e500plat.c)
- [hw/ppc/mac_newworld.c](hw/ppc/mac_newworld.c)
- [hw/ppc/mac_oldworld.c](hw/ppc/mac_oldworld.c)
- [hw/ppc/meson.build](hw/ppc/meson.build)
- [hw/ppc/mpc8544_guts.c](hw/ppc/mpc8544_guts.c)
- [hw/ppc/mpc8544ds.c](hw/ppc/mpc8544ds.c)
- [hw/ppc/ppc.c](hw/ppc/ppc.c)
- [hw/ppc/ppc440.h](hw/ppc/ppc440.h)
- [hw/ppc/ppc440_bamboo.c](hw/ppc/ppc440_bamboo.c)
- [hw/ppc/ppc440_uc.c](hw/ppc/ppc440_uc.c)
- [hw/ppc/ppc4xx_devs.c](hw/ppc/ppc4xx_devs.c)
- [hw/ppc/ppc4xx_sdram.c](hw/ppc/ppc4xx_sdram.c)
- [hw/ppc/ppc_booke.c](hw/ppc/ppc_booke.c)
- [hw/ppc/ppce500_spin.c](hw/ppc/ppce500_spin.c)
- [hw/ppc/prep.c](hw/ppc/prep.c)
- [hw/ppc/sam460ex.c](hw/ppc/sam460ex.c)
- [hw/ppc/virtex_ml507.c](hw/ppc/virtex_ml507.c)
- [hw/riscv/Kconfig](hw/riscv/Kconfig)
- [hw/riscv/boot.c](hw/riscv/boot.c)
- [hw/riscv/fdt-common.c](hw/riscv/fdt-common.c)
- [hw/riscv/meson.build](hw/riscv/meson.build)
- [hw/riscv/microchip_pfsoc.c](hw/riscv/microchip_pfsoc.c)
- [hw/riscv/milkv_duo.c](hw/riscv/milkv_duo.c)
- [hw/riscv/opentitan.c](hw/riscv/opentitan.c)
- [hw/riscv/server_platform_ref.c](hw/riscv/server_platform_ref.c)
- [hw/riscv/shakti_c.c](hw/riscv/shakti_c.c)
- [hw/riscv/sifive_e.c](hw/riscv/sifive_e.c)
- [hw/riscv/sifive_u.c](hw/riscv/sifive_u.c)
- [hw/riscv/spike.c](hw/riscv/spike.c)
- [hw/riscv/virt-acpi-build.c](hw/riscv/virt-acpi-build.c)
- [hw/riscv/virt.c](hw/riscv/virt.c)
- [hw/riscv/xiangshan_kmh.c](hw/riscv/xiangshan_kmh.c)
- [hw/s390x/Kconfig](hw/s390x/Kconfig)
- [hw/s390x/ap-stub.c](hw/s390x/ap-stub.c)
- [hw/s390x/ccw-device.c](hw/s390x/ccw-device.c)
- [hw/s390x/ccw-device.h](hw/s390x/ccw-device.h)
- [hw/s390x/css-bridge.c](hw/s390x/css-bridge.c)
- [hw/s390x/css.c](hw/s390x/css.c)
- [hw/s390x/meson.build](hw/s390x/meson.build)
- [hw/s390x/s390-ccw.c](hw/s390x/s390-ccw.c)
- [hw/s390x/s390-pci-bus.c](hw/s390x/s390-pci-bus.c)
- [hw/s390x/s390-pci-inst.c](hw/s390x/s390-pci-inst.c)
- [hw/s390x/s390-pci-kvm.c](hw/s390x/s390-pci-kvm.c)
- [hw/s390x/s390-pci-vfio-stubs.c](hw/s390x/s390-pci-vfio-stubs.c)
- [hw/s390x/s390-pci-vfio.c](hw/s390x/s390-pci-vfio.c)
- [hw/sh4/r2d.c](hw/sh4/r2d.c)
- [hw/sh4/sh7750.c](hw/sh4/sh7750.c)
- [hw/sh4/sh7750_regnames.c](hw/sh4/sh7750_regnames.c)
- [hw/sh4/sh7750_regs.h](hw/sh4/sh7750_regs.h)
- [hw/sparc/leon3.c](hw/sparc/leon3.c)
- [hw/sparc/sun4m.c](hw/sparc/sun4m.c)
- [hw/sparc64/niagara.c](hw/sparc64/niagara.c)
- [hw/sparc64/sparc64.c](hw/sparc64/sparc64.c)
- [hw/sparc64/sun4u.c](hw/sparc64/sun4u.c)
- [hw/timer/grlib_gptimer.c](hw/timer/grlib_gptimer.c)
- [hw/timer/sh_timer.c](hw/timer/sh_timer.c)
- [hw/vfio/ap.c](hw/vfio/ap.c)
- [hw/vfio/ccw.c](hw/vfio/ccw.c)
- [hw/xtensa/Kconfig](hw/xtensa/Kconfig)
- [include/hw/audio/asc.h](include/hw/audio/asc.h)
- [include/hw/audio/pcspk.h](include/hw/audio/pcspk.h)
- [include/hw/char/grlib_uart.h](include/hw/char/grlib_uart.h)
- [include/hw/char/riscv_htif.h](include/hw/char/riscv_htif.h)
- [include/hw/core/loader-fit.h](include/hw/core/loader-fit.h)
- [include/hw/display/macfb.h](include/hw/display/macfb.h)
- [include/hw/i386/vmport.h](include/hw/i386/vmport.h)
- [include/hw/input/i8042.h](include/hw/input/i8042.h)
- [include/hw/intc/grlib_irqmp.h](include/hw/intc/grlib_irqmp.h)
- [include/hw/intc/loongarch_dintc.h](include/hw/intc/loongarch_dintc.h)
- [include/hw/intc/loongarch_extioi.h](include/hw/intc/loongarch_extioi.h)
- [include/hw/intc/loongarch_extioi_common.h](include/hw/intc/loongarch_extioi_common.h)
- [include/hw/intc/loongarch_ipi.h](include/hw/intc/loongarch_ipi.h)
- [include/hw/intc/loongarch_pch_msi.h](include/hw/intc/loongarch_pch_msi.h)
- [include/hw/intc/loongarch_pch_pic.h](include/hw/intc/loongarch_pch_pic.h)
- [include/hw/intc/loongarch_pic_common.h](include/hw/intc/loongarch_pic_common.h)
- [include/hw/intc/loongson_ipi.h](include/hw/intc/loongson_ipi.h)
- [include/hw/intc/loongson_ipi_common.h](include/hw/intc/loongson_ipi_common.h)
- [include/hw/intc/mips_gic.h](include/hw/intc/mips_gic.h)
- [include/hw/intc/sifive_plic.h](include/hw/intc/sifive_plic.h)
- [include/hw/ipack/ipack.h](include/hw/ipack/ipack.h)
- [include/hw/isa/vt82c686.h](include/hw/isa/vt82c686.h)
- [include/hw/loongarch/boot.h](include/hw/loongarch/boot.h)
- [include/hw/loongarch/virt.h](include/hw/loongarch/virt.h)
- [include/hw/m68k/mcf.h](include/hw/m68k/mcf.h)
- [include/hw/m68k/next-cube.h](include/hw/m68k/next-cube.h)
- [include/hw/m68k/q800-glue.h](include/hw/m68k/q800-glue.h)
- [include/hw/m68k/q800.h](include/hw/m68k/q800.h)
- [include/hw/mips/bootloader.h](include/hw/mips/bootloader.h)
- [include/hw/mips/cps.h](include/hw/mips/cps.h)
- [include/hw/misc/djmemc.h](include/hw/misc/djmemc.h)
- [include/hw/misc/iosb.h](include/hw/misc/iosb.h)
- [include/hw/misc/lasi.h](include/hw/misc/lasi.h)
- [include/hw/misc/mac_via.h](include/hw/misc/mac_via.h)
- [include/hw/misc/macio/cuda.h](include/hw/misc/macio/cuda.h)
- [include/hw/misc/macio/macio.h](include/hw/misc/macio/macio.h)
- [include/hw/misc/macio/pmu.h](include/hw/misc/macio/pmu.h)
- [include/hw/misc/mchp_pfsoc_ioscb.h](include/hw/misc/mchp_pfsoc_ioscb.h)
- [include/hw/misc/mchp_pfsoc_sysreg.h](include/hw/misc/mchp_pfsoc_sysreg.h)
- [include/hw/misc/mips_cmgcr.h](include/hw/misc/mips_cmgcr.h)
- [include/hw/misc/mips_cpc.h](include/hw/misc/mips_cpc.h)
- [include/hw/misc/mips_itu.h](include/hw/misc/mips_itu.h)
- [include/hw/misc/mos6522.h](include/hw/misc/mos6522.h)
- [include/hw/misc/riscv_cmgcr.h](include/hw/misc/riscv_cmgcr.h)
- [include/hw/misc/riscv_cpc.h](include/hw/misc/riscv_cpc.h)
- [include/hw/pci-host/articia.h](include/hw/pci-host/articia.h)
- [include/hw/pci-host/aspeed_pcie.h](include/hw/pci-host/aspeed_pcie.h)
- [include/hw/pci-host/astro.h](include/hw/pci-host/astro.h)
- [include/hw/pci-host/ls7a.h](include/hw/pci-host/ls7a.h)
- [include/hw/pci/pci_ids.h](include/hw/pci/pci_ids.h)
- [include/hw/pci/pcie_host.h](include/hw/pci/pcie_host.h)
- [include/hw/ppc/ppc.h](include/hw/ppc/ppc.h)
- [include/hw/ppc/ppc4xx.h](include/hw/ppc/ppc4xx.h)
- [include/hw/riscv/boot.h](include/hw/riscv/boot.h)
- [include/hw/riscv/boot_opensbi.h](include/hw/riscv/boot_opensbi.h)
- [include/hw/riscv/fdt-common.h](include/hw/riscv/fdt-common.h)
- [include/hw/riscv/microchip_pfsoc.h](include/hw/riscv/microchip_pfsoc.h)
- [include/hw/riscv/opentitan.h](include/hw/riscv/opentitan.h)
- [include/hw/riscv/shakti_c.h](include/hw/riscv/shakti_c.h)
- [include/hw/riscv/sifive_cpu.h](include/hw/riscv/sifive_cpu.h)
- [include/hw/riscv/sifive_e.h](include/hw/riscv/sifive_e.h)
- [include/hw/riscv/sifive_u.h](include/hw/riscv/sifive_u.h)
- [include/hw/riscv/spike.h](include/hw/riscv/spike.h)
- [include/hw/riscv/virt.h](include/hw/riscv/virt.h)
- [include/hw/s390x/css-bridge.h](include/hw/s390x/css-bridge.h)
- [include/hw/s390x/css.h](include/hw/s390x/css.h)
- [include/hw/s390x/s390-ccw.h](include/hw/s390x/s390-ccw.h)
- [include/hw/s390x/s390-pci-bus.h](include/hw/s390x/s390-pci-bus.h)
- [include/hw/s390x/s390-pci-inst.h](include/hw/s390x/s390-pci-inst.h)
- [include/hw/s390x/s390-pci-kvm.h](include/hw/s390x/s390-pci-kvm.h)
- [include/hw/s390x/s390-pci-vfio.h](include/hw/s390x/s390-pci-vfio.h)
- [include/hw/sh4/sh.h](include/hw/sh4/sh.h)
- [include/hw/sh4/sh_intc.h](include/hw/sh4/sh_intc.h)
- [include/hw/sparc/sparc64.h](include/hw/sparc/sparc64.h)
- [include/hw/timer/grlib_gptimer.h](include/hw/timer/grlib_gptimer.h)
- [include/hw/timer/tmu012.h](include/hw/timer/tmu012.h)
- [include/standard-headers/asm-m68k/bootinfo-mac.h](include/standard-headers/asm-m68k/bootinfo-mac.h)
- [include/standard-headers/asm-m68k/bootinfo-virt.h](include/standard-headers/asm-m68k/bootinfo-virt.h)
- [include/standard-headers/asm-m68k/bootinfo.h](include/standard-headers/asm-m68k/bootinfo.h)
- [pc-bios/hppa-firmware.img](pc-bios/hppa-firmware.img)
- [pc-bios/hppa-firmware64.img](pc-bios/hppa-firmware64.img)
- [pc-bios/palcode-clipper](pc-bios/palcode-clipper)
- [pc-bios/u-boot.e500](pc-bios/u-boot.e500)
- [target/loongarch/README](target/loongarch/README)
- [target/ppc/Kconfig](target/ppc/Kconfig)
- [target/s390x/gdbstub.c](target/s390x/gdbstub.c)
- [target/s390x/ioinst.c](target/s390x/ioinst.c)
- [tests/tcg/loongarch64/system/boot.S](tests/tcg/loongarch64/system/boot.S)
- [tests/tcg/loongarch64/system/kernel.ld](tests/tcg/loongarch64/system/kernel.ld)
- [tests/tcg/loongarch64/system/regdef.h](tests/tcg/loongarch64/system/regdef.h)

</details>



This section covers the emulation of diverse non-x86/ARM machine platforms in QEMU, detailing their hardware layouts, device trees or ACPI configurations, interrupt controllers, and boot flows. Emphasis is placed on RISC-V `virt`, LoongArch `virt`, s390x CCW, MIPS, SPARC, m68k, HPPA, and other platforms.

---

## RISC-V Virtual Machine (`virt`)

The RISC-V `virt` machine is a paravirtual device platform tailored for virtualized environments using RISC-V CPUs. It provides multiple interrupt controllers and dynamically constructs the Flattened Device Tree (FDT), enabling efficient guest kernel booting.

### Machine State and Memory Map

Key structures:

- `RISCVVirtState`: Core machine state container holding device mappings and interrupt controller references [hw/riscv/virt.c:37]().
- `RISCVHartArrayState`: Manages a socket of RISC-V harts (CPUs) [hw/riscv/virt.c:33]().

Memory layout is declared via the `virt_memmap` array, specifying base addresses and sizes for devices like UART, RTC, CLINT, PLIC, APLIC, IMSIC, and large DRAM starting at `0x80000000`. PCIe ECAM and MMIO regions are also mapped [hw/riscv/virt.c:86-110]().

### Interrupt Architecture

RISC-V virt supports three interrupt controller modes:

- **PLIC (Platform Level Interrupt Controller):** Standard RISC-V interrupt controller mapped at `VIRT_PLIC` base [hw/riscv/virt.c:96]().
- **APLIC (Advanced PLIC):** MSIs support added for better interrupt handling, split into machine and supervisor variants [hw/riscv/virt.c:97-98]().
- **IMSIC (Interrupt Message Signaled Interrupt Controller):** Supports MSI delivery, with separate machine and supervisor address spaces [hw/riscv/virt.c:105-106]().

Whether to use KVM-based or emulated APLIC is determined dynamically [hw/riscv/virt.c:67-79](). Interrupts are handled by device trees referencing phandles for each CPU's interrupt controller structures.

### Device Tree (FDT) Generation

Device tree creation is performed by functions like `create_fdt_socket_plic` and related calls which instantiate interrupt controller nodes, memory nodes, and PCIe mappings using libfdt helpers [hw/riscv/virt.c:143-182]().

### Firmware and Boot Flow

Bootloader support centers on loading OpenSBI, the RISC-V Supervisor Binary Interface, if no other firmware is specified. Kernel and initrd are loaded into guest memory using `riscv_load_kernel()` and `riscv_load_initrd()` [hw/riscv/boot.c:50-330]().

OpenSBI provides the platform firmware interface, setting up PMP, device tree pointers, and boot CPUs before handing control to the guest kernel.

Sources: `hw/riscv/virt.c:37-182()`, `hw/riscv/boot.c:50-330()`

---

## LoongArch Virtual Machine (`virt`)

The LoongArch `virt` machine emulates a Loongson 3A5000 development board. It mirrors a typical platform with PCI Express, multiple interrupt controllers, and UEFI/firmware support.

### Memory and Flash Devices

The system memory includes two flash devices (`virt_flash_create`) each modeled as a `PFlashCFI01` device with 256 KiB sector size [hw/loongarch/virt.c:149-174](). Flash regions are mapped via `virt_flash_map()` integrating them into the system memory map [hw/loongarch/virt.c:199-202]().

### Interrupt Controllers

LoongArch virt employs a multi-level interrupt scheme:

- **IPI (Inter Processor Interrupts):** Implemented via `loongarch_ipi` [hw/loongarch/virt.c:28]().
- **PCH PIC and MSI:** Legacy and MSI interrupt controllers through `loongarch_pch_pic` and `loongarch_pch_msi` [hw/loongarch/virt.c:30-31]().
- **ExtIOI:** Extended I/O interrupt controller, providing scalable vector interrupt dispatch [hw/loongarch/virt.c:29]().

### Firmware and Boot

UEFI firmware is supported using flash devices as the backend. Boot configuration allows for loading ELF kernels or using the `fw_cfg` interface. Firmware environment variables and options like `dmsi` (dynamic MSI) and `veiointc` (virtual EIO interrupt controller) configure hardware feature presence [hw/loongarch/virt.c:50-145]().

Higher memory MMIO regions are statically managed, with size validations ensuring proper alignment and matching platform defaults [hw/loongarch/virt.c:98-147]().

Sources: `hw/loongarch/virt.c:28-202()`

---

## s390x Channel Subsystem (CCW) Platform

The s390x architecture deviates from common PCI/MMIO paradigms by using a Channel Subsystem (CSS) for I/O, based on Channel Command Word (CCW) instructions.

### Channel Subsystem Implementation

- `SubchDev` represents subchannels (logical I/O paths) [include/hw/s390x/css.h]()
- Operation Request Blocks (ORB) define operations to be executed [hw/s390x/css.c:169-181]().
- Subchannel Status Word (SCSW) signals I/O status [hw/s390x/css.c:78-90]().

The CSS activities are managed as part of `S390pciState` which acts both as PCI host bridge and channel subsystem controller [hw/s390x/s390-pci-bus.c:39-50](). The system maintains queues for pending asynchronous events and command completions [hw/s390x/s390-pci-bus.c:52-90]().

### PCI on s390x

PCI devices attach through the s390 PCI host bridge, implemented as `S390pciState`. It supports configuration via Service Call Logical Processor (SCLP) services like `s390_pci_sclp_configure()` and guest instructions like `clp_service_call()` for device enumeration and control [hw/s390x/s390-pci-bus.c:125-151](), [hw/s390x/s390-pci-inst.c:155-215]().

Guest I/O instructions invoke services in QEMU, dispatching via `css_do_ssch()` and related subchannel operations. Device virtualization includes VFIO and VirtIO CCW backends providing paravirtualization or passthrough.

Sources: `hw/s390x/s390-pci-bus.c:37-151()`, `hw/s390x/s390-pci-inst.c:155-215()`, `hw/s390x/css.c:78-181()`

---

## MIPS Malta Platform

The Malta board provides a classic MIPS emulation environment with these features:

- GT-64120 system controller and PIIX4 southbridge manage ISA, PCI, and integrated devices.
- Malta FPGA emulates LEDs, ASCII display, and board-level registers.
- SPD EEPROM devices model DDR memory serial presence detection aiding guest BIOS initialization.
- Bootloader manages CPU register initialization and kernel argument placement [hw/mips/malta.c:1-112]().

Sources: `hw/mips/malta.c:1-112()`

---

## SPARC Platforms

SPARC machine platforms in QEMU emulate architectures compliant with SPARC V8 (such as `leon3` in `hw/sparc/leon3.c`) and SPARC V9 (`sun4u` and `sun4v` in `hw/sparc64/sun4u.c`). These platforms integrate SPARC-specific interrupt controllers, eXtended Bus (`ebus`), and memory maps following SPARC conventions.

Kernel booting and NVRAM parameters are handled via helper routines like `sun4u_NVRAM_set_params()` and `sun4u_load_kernel()` which parse ELF/a.out binaries and initialize OpenBIOS partition structures [hw/sparc64/sun4u.c:124-192]().

Sources: `hw/sparc64/sun4u.c:124-192()`

---

## m68k Platforms

QEMU supports Motorola 68k machines like the Apple Quadra 800 (`q800`) and NeXT Cube:

- The m68k `q800` machine provides Nubus slots, VIA (Versatile Interface Adapter), and DJMEMC memory controller chips with big-endian memory layout and custom alias mapping regions (`macio_alias_ops`) [hw/m68k/q800.c:1-211]().
- NeXT Cube emulation includes peripherals such as ZILOG 8530 serial, SCSI controller, ADB input devices, and RTC [hw/m68k/next-cube.c]().

Sources: `hw/m68k/q800.c:1-211()`

---

## HPPA Platform

The HP Precision Architecture (HPPA) platform implements devices including the LASI I/O processor (`HppaMachineState`), i8259 PICs, ISA bus, RTC, and power management interfaces suited for HPPA guests [hw/hppa/machine.c:44-117](). It relies on firmware components and `fw_cfg` configuration interfaces to pass CPU topology and limits [hw/hppa/machine.c:204-232]().

Sources: `hw/hppa/machine.c:44-232()`

---

## Architecture to Code Mapping Diagrams

### Machine Initialization and Core Components

This diagram maps natural platform terms to QEMU code entities responsible for their initialization and management.

Title: Machine Initialization Code Mapping
```mermaid
graph TD
    subgraph "Machine Initialization"
        RISCV["virt_machine_init hw/riscv/virt.c"]
        LoongArch["virt_init hw/loongarch/virt.c"]
        S390["ccw_init hw/s390x/s390-virtio-ccw.c"]
        Malta["malta_init hw/mips/malta.c"]
        Q800["q800_init hw/m68k/q800.c"]
        HPPA["hppa_init hw/hppa/machine.c"]
    end

    RISCV -->|"creates"| HartArray["RISCVHartArrayState hw/riscv/riscv_hart.c"]
    RISCV -->|"creates"| PLIC["TYPE_SIFIVE_PLIC hw/intc/sifive_plic.c"]
    
    LoongArch -->|"uses"| GPEX["TYPE_GPEX_HOST hw/pci-host/gpex.c"]
    LoongArch -->|"wires"| PCH_PIC["TYPE_LOONGARCH_PCH_PIC hw/intc/loongarch_pch_pic.c"]

    S390 -->|"initializes"| CSS["ChannelSubSys hw/s390x/css.c"]
    S390 -->|"manages"| S390PCI["S390pciState hw/s390x/s390-pci-bus.c"]
    
    Malta -->|"provides"| FPGA["MaltaFPGA hw/mips/malta.c"]
    
    Q800 -->|"configures"| Nubus["MacNubusBridge hw/m68k/q800.c"]
    
    HPPA -->|"implements"| LASI["HppaMachineState hw/hppa/machine.c"]
```
Sources: `hw/riscv/virt.c:1-182()`, `hw/loongarch/virt.c:1-202()`, `hw/s390x/css.c:1-217()`, `hw/mips/malta.c:1-112()`, `hw/m68k/q800.c:1-211()`, `hw/hppa/machine.c:1-232()`

### s390x I/O Instruction Dispatch

Mapping guest I/O instructions on s390x to QEMU handling functions and subsystems.

Title: s390x Instruction Dispatch Flow
```mermaid
graph LR
    subgraph "Guest_Space"
        SSCH["SSCH_Instruction"]
        STSCH["STSCH_Instruction"]
        CLP["CLP_Instruction"]
    end

    subgraph "QEMU_Execution"
        IOHANDLER["ioinst_handle_xxx exec/ioinst.c"]
    end

    subgraph "Channel_Subsystem_hw_s390x"
        CSSCORE["css_do_ssch css.c"]
        PCIINST["clp_service_call s390-pci-inst.c"]
    end

    subgraph "Device_Emulation"
        VFIOCCW["vfio_ccw_handle_request hw/vfio/ccw.c"]
        VIRTIOCCW["virtio_ccw_handle_request hw/s390x/s390-virtio-ccw.c"]
    end

    SSCH --> IOHANDLER
    STSCH --> IOHANDLER
    CLP --> IOHANDLER

    IOHANDLER --> CSSCORE
    IOHANDLER --> PCIINST

    CSSCORE --> VFIOCCW
    CSSCORE --> VIRTIOCCW
```
Sources: `hw/s390x/css.c:1-217()`, `hw/s390x/s390-pci-inst.c:155-215()`

---

## Platform Comparison

| Platform       | Address Space Type   | Config Mechanism           | Primary Bus / Interface     |
|----------------|---------------------|---------------------------|-----------------------------|
| **RISC-V virt**| Flat Memory Map     | Device Tree (FDT)         | VirtIO MMIO / PCIe          |
| **LoongArch virt** | Flat Memory Map | ACPI / FDT                | PCIe (GPEX)                 |
| **s390x CCW**  | Channel Subsystem   | SCLP / Instruction-based  | Channel Subsystem (CCW/zPCI)|
| **MIPS Malta** | System Controller   | Fixed Registers           | ISA / PCI                   |
| **m68k Q800**  | Flat Memory Map     | Fixed (VIA chips)         | Nubus                       |
| **HPPA**       | Flat Memory Map     | Firmware and ISA bus      | ISA bus / PCI               |

Sources: `hw/riscv/virt.c:86-110()`, `hw/loongarch/virt.c:1-202()`, `hw/s390x/s390-pci-bus.c:37-151()`, `hw/mips/malta.c:1-112()`, `hw/m68k/q800.c:1-211()`, `hw/hppa/machine.c:44-232()`

---

# Summary

QEMU supports a broad variety of machine platforms beyond the predominant PC and ARM families. These include open and proprietary architectures with distinctive interrupt, bus, and boot mechanisms. Understanding their layouts and initialization code provides insight into how QEMU models hardware diversity, enabling guest OSs to boot and run correctly.

---

# Page: Device Virtualization

# Device Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/spdm.rst](docs/specs/spdm.rst)
- [hw/block/virtio-blk.c](hw/block/virtio-blk.c)
- [hw/char/virtio-serial-bus.c](hw/char/virtio-serial-bus.c)
- [hw/net/virtio-net.c](hw/net/virtio-net.c)
- [hw/pci-bridge/gen_pcie_root_port.c](hw/pci-bridge/gen_pcie_root_port.c)
- [hw/pci-bridge/i82801b11.c](hw/pci-bridge/i82801b11.c)
- [hw/pci-bridge/ioh3420.c](hw/pci-bridge/ioh3420.c)
- [hw/pci-bridge/pci_bridge_dev.c](hw/pci-bridge/pci_bridge_dev.c)
- [hw/pci-bridge/pcie_pci_bridge.c](hw/pci-bridge/pcie_pci_bridge.c)
- [hw/pci-bridge/pcie_root_port.c](hw/pci-bridge/pcie_root_port.c)
- [hw/pci-bridge/xio3130_downstream.c](hw/pci-bridge/xio3130_downstream.c)
- [hw/pci-bridge/xio3130_upstream.c](hw/pci-bridge/xio3130_upstream.c)
- [hw/pci/pci.c](hw/pci/pci.c)
- [hw/pci/pci_bridge.c](hw/pci/pci_bridge.c)
- [hw/pci/pci_host.c](hw/pci/pci_host.c)
- [hw/pci/pcie.c](hw/pci/pcie.c)
- [hw/pci/pcie_aer.c](hw/pci/pcie_aer.c)
- [hw/pci/pcie_doe.c](hw/pci/pcie_doe.c)
- [hw/pci/pcie_port.c](hw/pci/pcie_port.c)
- [hw/pci/pcie_sriov.c](hw/pci/pcie_sriov.c)
- [hw/pci/shpc.c](hw/pci/shpc.c)
- [hw/pci/trace-events](hw/pci/trace-events)
- [hw/s390x/virtio-ccw.c](hw/s390x/virtio-ccw.c)
- [hw/s390x/virtio-ccw.h](hw/s390x/virtio-ccw.h)
- [hw/scsi/virtio-scsi-dataplane.c](hw/scsi/virtio-scsi-dataplane.c)
- [hw/scsi/virtio-scsi.c](hw/scsi/virtio-scsi.c)
- [hw/virtio/virtio-balloon.c](hw/virtio/virtio-balloon.c)
- [hw/virtio/virtio-blk-pci.c](hw/virtio/virtio-blk-pci.c)
- [hw/virtio/virtio-bus.c](hw/virtio/virtio-bus.c)
- [hw/virtio/virtio-mmio.c](hw/virtio/virtio-mmio.c)
- [hw/virtio/virtio-pci.c](hw/virtio/virtio-pci.c)
- [hw/virtio/virtio.c](hw/virtio/virtio.c)
- [include/hw/pci-host/dino.h](include/hw/pci-host/dino.h)
- [include/hw/pci/pci.h](include/hw/pci/pci.h)
- [include/hw/pci/pci_bridge.h](include/hw/pci/pci_bridge.h)
- [include/hw/pci/pci_bus.h](include/hw/pci/pci_bus.h)
- [include/hw/pci/pci_device.h](include/hw/pci/pci_device.h)
- [include/hw/pci/pci_host.h](include/hw/pci/pci_host.h)
- [include/hw/pci/pcie.h](include/hw/pci/pcie.h)
- [include/hw/pci/pcie_aer.h](include/hw/pci/pcie_aer.h)
- [include/hw/pci/pcie_doe.h](include/hw/pci/pcie_doe.h)
- [include/hw/pci/pcie_port.h](include/hw/pci/pcie_port.h)
- [include/hw/pci/pcie_regs.h](include/hw/pci/pcie_regs.h)
- [include/hw/pci/pcie_sriov.h](include/hw/pci/pcie_sriov.h)
- [include/hw/pci/shpc.h](include/hw/pci/shpc.h)
- [include/hw/virtio/virtio-balloon.h](include/hw/virtio/virtio-balloon.h)
- [include/hw/virtio/virtio-blk.h](include/hw/virtio/virtio-blk.h)
- [include/hw/virtio/virtio-bus.h](include/hw/virtio/virtio-bus.h)
- [include/hw/virtio/virtio-mmio.h](include/hw/virtio/virtio-mmio.h)
- [include/hw/virtio/virtio-net.h](include/hw/virtio/virtio-net.h)
- [include/hw/virtio/virtio-pci.h](include/hw/virtio/virtio-pci.h)
- [include/hw/virtio/virtio-scsi.h](include/hw/virtio/virtio-scsi.h)
- [include/hw/virtio/virtio-serial.h](include/hw/virtio/virtio-serial.h)
- [include/hw/virtio/virtio.h](include/hw/virtio/virtio.h)
- [include/standard-headers/linux/virtio_balloon.h](include/standard-headers/linux/virtio_balloon.h)

</details>



This page provides a high-level overview of device virtualization in QEMU, covering the different architectural approaches used to present virtual hardware devices to guest operating systems. Device virtualization is the mechanism by which QEMU creates and manages virtual hardware that guests interact with, spanning full device emulation, paravirtualization frameworks, direct hardware assignment, and advanced memory or peripheral buses.

As a parent page, this section introduces the core concepts and links to detailed child pages:
- [VirtIO Paravirtual Devices](#7.1) — Explain the VirtIO framework and devices including `virtio-blk`, `virtio-net`, `virtio-scsi`, `virtio-balloon`, transports (PCI, MMIO, CCW) and vhost/vhost-user/vDPA backends.
- [VFIO Device Assignment](#7.2) — Describe VFIO-based device passthrough including container/iommufd backends, IOMMU emulation (Intel/AMD), interrupt handling, migration and device lifecycle.
- [Storage and Network Device Emulation](#7.3) — Cover emulated storage controllers (IDE/AHCI, SCSI, NVMe, SD, flash) and network adapters (`e1000`/`e1000e`, `igb`, `rtl8139`, `vmxnet3`), including device models and bus interfaces.
- [USB, Audio, Serial and Peripheral Devices](#7.4) — Cover USB host controller and device emulation, audio backends and codecs, chardev backends, input devices, SPI/SSI and `9pfs` file sharing.
- [CXL and Advanced Memory Devices](#7.5) — Explain Compute Express Link (CXL) device emulation including CXL Type 3 memory devices, mailbox commands, and the CXL host bridge.
- [QOM Object Model and qdev](#7.6) — Describe the QEMU Object Model (`qom/object.c`, type registration, properties, interfaces) and the qdev device layer (qdev properties, buses, hotplug), which underpin all device emulation.

## Device Virtualization Approaches

QEMU supports three primary approaches to device virtualization, balancing performance, host-guest isolation, compatibility, and implementation complexity.

### Natural Language to Code Entity Space: Virtualization Approaches
Title: "MappingVirtualizationApproachesToCodeStructures"
```mermaid
graph TB
    Guest["Guest Operating System"]
    
    subgraph "Device Virtualization Approaches"
        Emulated["Emulated Devices<br/>Full hardware emulation"]
        Paravirt["Paravirtual Devices<br/>VirtIO framework"]
        Passthrough["Device Assignment<br/>VFIO passthrough"]
    end
    
    subgraph "QEMU Device Models"
        EmulatedImpl["Legacy Device Emulation<br/>e1000, AHCI, NVMe<br/>hw/net/, hw/block/"]
        VirtIOImpl["VirtIO Devices<br/>hw/virtio/virtio.c<br/>VirtIODevice"]
        VFIOImpl["VFIO Infrastructure<br/>hw/vfio/pci.c<br/>VFIOPCIDevice"]
    end
    
    subgraph "Hardware/Host"
        VirtualHW["Virtual Hardware Registers"]
        HostKernel["Host Kernel VirtIO Backend<br/>hw/virtio/vhost.c / hw/virtio/vhost-user.c"]
        PhysicalHW["Physical Hardware<br/>via IOMMU"]
    end
    
    Guest --> Emulated
    Guest --> Paravirt
    Guest --> Passthrough
    
    Emulated --> EmulatedImpl
    Paravirt --> VirtIOImpl
    Passthrough --> VFIOImpl
    
    EmulatedImpl --> VirtualHW
    VirtIOImpl --> HostKernel
    VFIOImpl --> PhysicalHW
```
Sources: [hw/virtio/virtio.c:161-202](), [include/hw/virtio/virtio.h:148-213]()

### Emulated Devices
Emulated devices provide complete software implementations of standard physical hardware (such as legacy storage controllers or network cards). They allow unmodified guest operating systems to run using standard, vendor-provided drivers. Emulated devices rely heavily on the QEMU Object Model (QOM) and the `qdev` subsystem for initialization, state management, and register-level I/O dispatch.

For details, see [Storage and Network Device Emulation](#7.3), [USB, Audio, Serial and Peripheral Devices](#7.4), and [CXL and Advanced Memory Devices](#7.5).

### Paravirtual Devices (VirtIO)
Paravirtual devices bypass full hardware emulation by utilizing a standardized, virtualization-aware communication layer known as VirtIO. Guest drivers cooperate directly with QEMU via shared memory rings called `VirtQueue` [hw/virtio/virtio.c:123-159]() managed by the core `VirtIODevice` structure [include/hw/virtio/virtio.h:148-213](). This design minimizes overhead and maximizes throughput for storage, networking, and ballooning.

For details, see [VirtIO Paravirtual Devices](#7.1).

### Device Assignment (VFIO)
Device assignment enables a guest operating system to take direct control of a physical host device (such as a GPU or network adapter) via the kernel's VFIO framework. QEMU configures IOMMU address spaces and manages device lifecycle events, while direct memory and interrupt paths bypass host user-space emulation entirely.

For details, see [VFIO Device Assignment](#7.2).

## Device Discovery and Transports

Guests discover available virtual devices through platform-specific enumeration buses and firmware configuration tables (such as ACPI tables or device trees). VirtIO devices, in particular, decouple device logic from the physical transport layer.

### Natural Language to Code Entity Space: Transport Layering
Title: "MappingGuestDiscoveryToTransportProxies"
```mermaid
graph LR
    subgraph "Bus & Transport Space"
        VPCI["VirtIOPCIProxy<br/>hw/virtio/virtio-pci.c"]
        VCCW["VirtioCcwDevice<br/>hw/s390x/virtio-ccw.c"]
        VMMIO["VirtIOMMIOProxy<br/>hw/virtio/virtio-mmio.c"]
    end
    
    subgraph "Core Entity Space"
        VBus["VirtioBusState<br/>hw/virtio/virtio-bus.c"]
        VDev["VirtIODevice<br/>hw/virtio/virtio.c"]
        VFIODev["VFIOPCIDevice<br/>hw/vfio/pci.c"]
    end
    
    Guest_OS["Guest OS"] -- "PCI Probe" --> VPCI
    Guest_OS -- "CCW I/O" --> VCCW
    VPCI -- "virtio_pci_bus_new()" --> VBus
    VCCW -- "virtio_ccw_bus_new()" --> VBus
    VBus -- "virtio_bus_get_device()" --> VDev
    Guest_OS -- "PCI Probe" --> VFIODev
```
Sources: [hw/virtio/virtio-pci.c:54-55](), [hw/s390x/virtio-ccw.c:126-128]()

The primary transport mechanisms include:
- **PCI / PCIe**: The standard transport used across x86 and ARM architectures, implemented via `VirtIOPCIProxy` [hw/virtio/virtio-pci.c:60-71]() and standard PCI configuration spaces [hw/pci/pci.c:87-110]().
- **CCW**: Channel Command Word architecture utilized on s390x mainframes, managed via `VirtioCcwDevice` [hw/s390x/virtio-ccw.c:43-54]().
- **MMIO**: Memory-mapped I/O bindings tailored for embedded and ARM virt platforms.

For details, see [VirtIO Paravirtual Devices](#7.1) and [QOM Object Model and qdev](#7.6).

## Interrupt Handling and Acceleration

High-performance device virtualization requires low-latency signaling paths between the guest, QEMU, and host acceleration backends (such as KVM).

| Mechanism | Description | Code Reference |
|-----------|-------------|----------------|
| **EventNotifier** | Used to signal events between host and guest using `eventfd` descriptors. | [hw/virtio/virtio.c:155-156]() |
| **KVM Irqfd** | Direct kernel-to-kernel interrupt injection path bypassing user-space exits. | [hw/pci/pci.c:146-156]() |
| **vhost / vDPA** | Offloads the VirtIO data plane to the host kernel or dedicated hardware accelerators. | [hw/virtio/virtio.c:27-28]() |

Sources: [hw/virtio/virtio.c:27-28](), [hw/virtio/virtio.c:155-156](), [hw/pci/pci.c:146-156]()

## Live Migration Support

Virtual devices must actively participate during live migration to ensure that runtime state, transaction queues, and device configurations are successfully transferred to the target host. 

- **VirtIO State Serialization**: Transport layers serialize their proxy state and queues using `VMStateDescription` structures (e.g., `vmstate_virtio_pci` [hw/virtio/virtio-pci.c:169-180]()), while core device states are restored via the VirtIO core framework.
- **VFIO Migration**: Hardware passthrough devices rely on vendor driver capabilities and specific migration state machine states to save and restore device contexts.

Sources: [hw/virtio/virtio-pci.c:169-180]()

---

# Page: VirtIO Paravirtual Devices

# VirtIO Paravirtual Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/cryptodev-vhost.c](backends/cryptodev-vhost.c)
- [backends/vhost-user.c](backends/vhost-user.c)
- [docs/interop/vhost-user-gpu.rst](docs/interop/vhost-user-gpu.rst)
- [docs/interop/vhost-user.rst](docs/interop/vhost-user.rst)
- [docs/interop/vhost-vdpa.rst](docs/interop/vhost-vdpa.rst)
- [docs/system/generic-loader.rst](docs/system/generic-loader.rst)
- [hw/block/vhost-user-blk.c](hw/block/vhost-user-blk.c)
- [hw/block/virtio-blk.c](hw/block/virtio-blk.c)
- [hw/char/virtio-serial-bus.c](hw/char/virtio-serial-bus.c)
- [hw/display/vhost-user-media-pci.c](hw/display/vhost-user-media-pci.c)
- [hw/display/vhost-user-media.c](hw/display/vhost-user-media.c)
- [hw/net/vhost_net-stub.c](hw/net/vhost_net-stub.c)
- [hw/net/vhost_net.c](hw/net/vhost_net.c)
- [hw/net/virtio-net.c](hw/net/virtio-net.c)
- [hw/s390x/virtio-ccw.c](hw/s390x/virtio-ccw.c)
- [hw/s390x/virtio-ccw.h](hw/s390x/virtio-ccw.h)
- [hw/scsi/vhost-scsi-common.c](hw/scsi/vhost-scsi-common.c)
- [hw/scsi/vhost-scsi.c](hw/scsi/vhost-scsi.c)
- [hw/scsi/vhost-user-scsi.c](hw/scsi/vhost-user-scsi.c)
- [hw/scsi/virtio-scsi-dataplane.c](hw/scsi/virtio-scsi-dataplane.c)
- [hw/scsi/virtio-scsi.c](hw/scsi/virtio-scsi.c)
- [hw/virtio/trace-events](hw/virtio/trace-events)
- [hw/virtio/vdpa-dev.c](hw/virtio/vdpa-dev.c)
- [hw/virtio/vhost-iova-tree.c](hw/virtio/vhost-iova-tree.c)
- [hw/virtio/vhost-iova-tree.h](hw/virtio/vhost-iova-tree.h)
- [hw/virtio/vhost-shadow-virtqueue.c](hw/virtio/vhost-shadow-virtqueue.c)
- [hw/virtio/vhost-shadow-virtqueue.h](hw/virtio/vhost-shadow-virtqueue.h)
- [hw/virtio/vhost-stub.c](hw/virtio/vhost-stub.c)
- [hw/virtio/vhost-user-base.c](hw/virtio/vhost-user-base.c)
- [hw/virtio/vhost-user-scmi.c](hw/virtio/vhost-user-scmi.c)
- [hw/virtio/vhost-user.c](hw/virtio/vhost-user.c)
- [hw/virtio/vhost-vdpa.c](hw/virtio/vhost-vdpa.c)
- [hw/virtio/vhost.c](hw/virtio/vhost.c)
- [hw/virtio/virtio-balloon.c](hw/virtio/virtio-balloon.c)
- [hw/virtio/virtio-blk-pci.c](hw/virtio/virtio-blk-pci.c)
- [hw/virtio/virtio-bus.c](hw/virtio/virtio-bus.c)
- [hw/virtio/virtio-iommu-pci.c](hw/virtio/virtio-iommu-pci.c)
- [hw/virtio/virtio-iommu.c](hw/virtio/virtio-iommu.c)
- [hw/virtio/virtio-mmio.c](hw/virtio/virtio-mmio.c)
- [hw/virtio/virtio-pci.c](hw/virtio/virtio-pci.c)
- [hw/virtio/virtio.c](hw/virtio/virtio.c)
- [include/hw/virtio/vhost-backend.h](include/hw/virtio/vhost-backend.h)
- [include/hw/virtio/vhost-scsi-common.h](include/hw/virtio/vhost-scsi-common.h)
- [include/hw/virtio/vhost-scsi.h](include/hw/virtio/vhost-scsi.h)
- [include/hw/virtio/vhost-user-blk.h](include/hw/virtio/vhost-user-blk.h)
- [include/hw/virtio/vhost-user-media.h](include/hw/virtio/vhost-user-media.h)
- [include/hw/virtio/vhost-user-scmi.h](include/hw/virtio/vhost-user-scmi.h)
- [include/hw/virtio/vhost-user-scsi.h](include/hw/virtio/vhost-user-scsi.h)
- [include/hw/virtio/vhost-user.h](include/hw/virtio/vhost-user.h)
- [include/hw/virtio/vhost-vdpa.h](include/hw/virtio/vhost-vdpa.h)
- [include/hw/virtio/vhost.h](include/hw/virtio/vhost.h)
- [include/hw/virtio/virtio-balloon.h](include/hw/virtio/virtio-balloon.h)
- [include/hw/virtio/virtio-blk.h](include/hw/virtio/virtio-blk.h)
- [include/hw/virtio/virtio-bus.h](include/hw/virtio/virtio-bus.h)
- [include/hw/virtio/virtio-iommu.h](include/hw/virtio/virtio-iommu.h)
- [include/hw/virtio/virtio-mmio.h](include/hw/virtio/virtio-mmio.h)
- [include/hw/virtio/virtio-net.h](include/hw/virtio/virtio-net.h)
- [include/hw/virtio/virtio-pci.h](include/hw/virtio/virtio-pci.h)
- [include/hw/virtio/virtio-scsi.h](include/hw/virtio/virtio-scsi.h)
- [include/hw/virtio/virtio-serial.h](include/hw/virtio/virtio-serial.h)
- [include/hw/virtio/virtio.h](include/hw/virtio/virtio.h)
- [include/net/net.h](include/net/net.h)
- [include/net/vhost_net.h](include/net/vhost_net.h)
- [include/qemu/iova-tree.h](include/qemu/iova-tree.h)
- [include/standard-headers/linux/virtio_balloon.h](include/standard-headers/linux/virtio_balloon.h)
- [net/dump.c](net/dump.c)
- [net/hub.c](net/hub.c)
- [net/l2tpv3.c](net/l2tpv3.c)
- [net/net.c](net/net.c)
- [net/netmap.c](net/netmap.c)
- [net/slirp.c](net/slirp.c)
- [net/socket.c](net/socket.c)
- [net/tap-bsd.c](net/tap-bsd.c)
- [net/tap-linux.c](net/tap-linux.c)
- [net/tap-linux.h](net/tap-linux.h)
- [net/tap-solaris.c](net/tap-solaris.c)
- [net/tap-stub.c](net/tap-stub.c)
- [net/tap-win32.c](net/tap-win32.c)
- [net/tap.c](net/tap.c)
- [net/tap_int.h](net/tap_int.h)
- [net/vde.c](net/vde.c)
- [net/vhost-user-stub.c](net/vhost-user-stub.c)
- [net/vhost-user.c](net/vhost-user.c)
- [net/vhost-vdpa.c](net/vhost-vdpa.c)
- [util/iova-tree.c](util/iova-tree.c)

</details>



## Purpose and Scope

This document covers QEMU's VirtIO paravirtual device framework (`hw/virtio/virtio.c`), which provides a standardized, efficient, and high-performance interface for virtual devices between QEMU and guest operating systems [hw/virtio/virtio.c:1-12](). The framework supports multiple device types (network, block, SCSI, balloon) over various transport mechanisms (PCI, MMIO, CCW) [hw/virtio/virtio.c:161-203](). It also includes acceleration backends (`vhost`, `vhost-user`, `vDPA`) to offload virtqueue processing to kernel or hardware, improving I/O throughput and reducing latency [hw/virtio/vhost.c:52-64](), [hw/virtio/vhost-user.c:58-105](), [net/vhost-vdpa.c:191-221]().

---

## Architecture Overview

VirtIO devices separate **device logic** from **transport mechanics**. Devices manage virtqueues and functionality; transports expose these devices to the guest over platforms such as PCI, MMIO or S390 CCW. Acceleration backends operate alongside to optimize interaction with virtqueues.

```mermaid
graph TB
    subgraph "GuestOS"
        GuestDriver["VirtIODriver"]
    end

    subgraph "QEMUVirtIOFramework"
        subgraph "DeviceLayer"
            VirtIONet["VirtIONet"]
            VirtIOBlk["VirtIOBlock"]
            VirtIOSCSI["VirtIOSCSI"]
            VirtIOBalloon["VirtIOBalloon"]
        end

        subgraph "CoreFramework"
            VirtIODevice["VirtIODevice"]
            VirtQueue["VirtQueue"]
            VirtQueueElement["VirtQueueElement"]
        end

        subgraph "TransportLayer"
            VirtIOPCI["VirtIOPCIProxy"]
            VirtioMMIO["VirtioMMIODevice"]
            VirtioCCW["VirtioCcwDevice"]
        end

        subgraph "BusLayer"
            VirtioBus["VirtioBusState"]
        end

        subgraph "AccelerationLayer"
            VhostKernel["vhost_kernel"]
            VhostUser["vhost_user"]
            VhostVDPA["vhost_vdpa"]
        end
    end

    GuestDriver --> VirtIOPCI
    GuestDriver --> VirtioMMIO
    GuestDriver --> VirtioCCW

    VirtIOPCI --> VirtioBus
    VirtioMMIO --> VirtioBus
    VirtioCCW --> VirtioBus

    VirtioBus --> VirtIODevice
    VirtIODevice --> VirtQueue
    VirtQueue --> VirtQueueElement

    VirtIONet --> VirtIODevice
    VirtIOBlk --> VirtIODevice
    VirtIOSCSI --> VirtIODevice
    VirtIOBalloon --> VirtIODevice

    VirtIONet --> VhostKernel
    VhostUser --> VirtIODevice
    VhostVDPA --> VirtIODevice
```

**Sources:**  
[hw/virtio/virtio.c:161-202](),  
[hw/virtio/vhost.c:52-64](),  
[hw/virtio/vhost-user.c:58-105](),  
[net/vhost-vdpa.c:191-221](),  
[hw/virtio/virtio-pci.c:39-71](),  
[hw/net/virtio-net.c:134-139](),  
[include/hw/virtio/virtio.h:148-213]()

---

## Core VirtIO Framework

### VirtIODevice Base Class

The `VirtIODevice` struct (`include/hw/virtio/virtio.h`) is the core abstraction for all VirtIO devices, holding shared state, features, virtqueue references, and configuration details [include/hw/virtio/virtio.h:148-213]().

Key fields include:

| Field | Description | Reference |
|---|---|---|
| `status` | Device status bits from guest driver | [include/hw/virtio/virtio.h:152]() |
| `isr` | Interrupt Status Register | [include/hw/virtio/virtio.h:153]() |
| `queue_sel` | Currently selected virtqueue | [include/hw/virtio/virtio.h:154]() |
| `host_features` | Features supported by device | [include/hw/virtio/virtio.h:165]() |
| `guest_features` | Features negotiated with guest | [include/hw/virtio/virtio.h:166]() |
| `backend_features` | Features supported by acceleration backend | [include/hw/virtio/virtio.h:167]() |
| `config` & `config_len` | Device-specific config space | [include/hw/virtio/virtio.h:169-170]() |
| `config_vector` | MSI-X vector used for config change interrupt | [include/hw/virtio/virtio.h:171]() |
| `vq` | Array of virtqueues linked to device | [include/hw/virtio/virtio.h:174]() |
| `dma_as` | Address space for guest DMA | [include/hw/virtio/virtio.h:203]() |

```c
struct VirtIODevice
{
    DeviceState parent_obj;
    const char *name;
    uint8_t status;
    uint8_t isr;
    uint16_t queue_sel;
    VIRTIO_DECLARE_FEATURES(host_features);
    VIRTIO_DECLARE_FEATURES(guest_features);
    VIRTIO_DECLARE_FEATURES(backend_features);
    size_t config_len;
    void *config;
    uint16_t config_vector;
    uint32_t generation;
    int nvectors;
    VirtQueue *vq;
    AddressSpace *dma_as;
    // ...
};
```

**Sources:**  
[include/hw/virtio/virtio.h:148-213]()

---

### Virtqueues and Data Flow

Virtqueues are fundamental ring structures (`hw/virtio/virtio.c`) used to exchange buffers and requests between guest and host [hw/virtio/virtio.c:65-159]().
- **Split Virtqueue:** Separate descriptor (`VRingDesc`), available (`VRingAvail`), and used (`VRingUsed`) rings [hw/virtio/virtio.c:65-98]().
- **Packed Virtqueue:** Combined descriptors and toggle flags to improve cache locality [hw/virtio/virtio.c:73-78]().

```mermaid
graph LR
    GuestDriver["GuestDriver"]
    VirtQueue["VirtQueue"]
    DeviceLogic["DeviceLogic"]

    GuestDriver -->|"write descriptors, advance avail idx"| VirtQueue
    VirtQueue -->|"virtqueue_pop()"| DeviceLogic
    DeviceLogic -->|"process request, push completion"| VirtQueue
    VirtQueue -->|"virtio_notify()"| GuestDriver
```

**Sources:**  
[hw/virtio/virtio.c:65-159](),  
[hw/block/virtio-blk.c:57-69](),  
[hw/block/virtio-blk.c:164-172]()

---

## Transport Layer

VirtIO devices connect to buses via transport-specific proxies:
- **VirtIO PCI (`hw/virtio/virtio-pci.c`):** Implements `VirtIOPCIProxy` wrapping `VirtIODevice`, supporting MSI-X interrupts via `virtio_pci_notify()` [hw/virtio/virtio-pci.c:60-85]().
- **VirtIO CCW (`hw/s390x/virtio-ccw.c`):** Implements `VirtioCcwDevice` for S390x channel subsystem architectures, using channel commands to configure virtqueues [hw/s390x/virtio-ccw.c:62-129](), [hw/s390x/virtio-ccw.c:209-230]().

**Sources:**  
[hw/virtio/virtio-pci.c:60-85](),  
[hw/s390x/virtio-ccw.c:62-129](),  
[hw/s390x/virtio-ccw.c:209-230]()

---

## Device Implementations

### VirtIO Network (`virtio-net`)
- Defined in `hw/net/virtio-net.c`, managing `VirtIONet` and multi-queue configurations [hw/net/virtio-net.c:134-182]().
- Utilizes `NetClientState` to interface with QEMU's network backends.

### VirtIO Block (`virtio-blk`)
- Defined in `hw/block/virtio-blk.c`, processing read/write requests via `VirtIOBlockReq` [hw/block/virtio-blk.c:46-172]().
- Implements completion handling via `virtio_blk_rw_complete()` and error actions [hw/block/virtio-blk.c:96-134]().

### VirtIO SCSI (`virtio-scsi`)
- Defined in `hw/scsi/virtio-scsi.c`, handling SCSI HBA requests via `VirtIOSCSIReq` [hw/scsi/virtio-scsi.c:35-130]().
- Manages command parsing, LUN translation, and asynchronous completion [hw/scsi/virtio-scsi.c:70-130]().

### VirtIO Balloon
- Defined in `hw/virtio/virtio-balloon.c`, handling dynamic guest memory allocation and page inflation/deflation [hw/virtio/virtio-balloon.c:40-143]().

**Sources:**  
[hw/net/virtio-net.c:134-182](),  
[hw/block/virtio-blk.c:46-172](),  
[hw/scsi/virtio-scsi.c:35-130]()

---

## Acceleration: vhost Backends

To eliminate context switches, QEMU supports vhost acceleration backends:
- **vhost-kernel (`hw/virtio/vhost.c`):** Offloads virtqueue processing to the host kernel via ioctls [hw/virtio/vhost.c:1-199]().
- **vhost-user (`hw/virtio/vhost-user.c`):** Uses UNIX domain sockets and `VhostUserRequest` messages to communicate with external user-space processes (e.g., DPDK) [hw/virtio/vhost-user.c:58-175]().
- **vhost-vdpa (`hw/virtio/vhost-vdpa.c`, `net/vhost-vdpa.c`):** Interfaces with hardware vDPA devices, managing IOTLB mappings via `vhost_vdpa_dma_map()` [hw/virtio/vhost-vdpa.c:90-120](), [net/vhost-vdpa.c:191-221]().

```mermaid
sequenceDiagram
    participant GuestDriver
    participant VirtQueue
    participant VirtIODevice
    participant VhostBackend

    GuestDriver->>VirtQueue: "Submit buffer descriptors"
    VirtIODevice->>VirtQueue: "virtqueue_pop()"
    VirtIODevice->>VhostBackend: "Forward to vhost backend/hardware"
    VhostBackend-->>VirtIODevice: "Queue processing completion"
    VirtIODevice->>VirtQueue: "virtqueue_push()"
    VirtQueue->>GuestDriver: "Notify completion interrupt"
```

**Sources:**  
[hw/virtio/vhost.c:1-199](),  
[hw/virtio/vhost-user.c:58-175](),  
[hw/virtio/vhost-vdpa.c:90-120](),  
[net/vhost-vdpa.c:191-221]()

---

## Natural Language to Code Entity Mapping

```mermaid
graph TB
    NL_GuestDriver["Guest Driver"] --> CE_VirtIOPCI["VirtIOPCIProxy (hw/virtio/virtio-pci.c)"]
    NL_VirtIODevice["VirtIODevice Core"] --> CE_VirtIODevice["VirtIODevice (include/hw/virtio/virtio.h)"]
    NL_VirtQueue["VirtQueue Ring"] --> CE_VirtQueue["VirtQueue (hw/virtio/virtio.c)"]
    NL_VirtNet["virtio-net Device"] --> CE_VirtNet["VirtIONet (hw/net/virtio-net.c)"]
    NL_VirtBlk["virtio-blk Device"] --> CE_VirtBlk["VirtIOBlock (hw/block/virtio-blk.c)"]
    NL_VhostVDPA["vhost-vdpa Backend"] --> CE_VhostVDPA["vhost_vdpa (hw/virtio/vhost-vdpa.c)"]
```

**Sources:**  
[hw/virtio/virtio-pci.c:60-71](),  
[include/hw/virtio/virtio.h:148-213](),  
[hw/virtio/virtio.c:123-159](),  
[hw/net/virtio-net.c:134-140](),  
[hw/block/virtio-blk.c:46-55](),  
[hw/virtio/vhost-vdpa.c:90-120]()

---

# Page: VFIO Device Assignment

# VFIO Device Assignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/igvm-cfg.c](backends/igvm-cfg.c)
- [backends/igvm.c](backends/igvm.c)
- [backends/iommufd.c](backends/iommufd.c)
- [backends/trace-events](backends/trace-events)
- [docs/devel/migration/vfio.rst](docs/devel/migration/vfio.rst)
- [docs/devel/vfio-iommufd.rst](docs/devel/vfio-iommufd.rst)
- [docs/igd-assign.txt](docs/igd-assign.txt)
- [hw/i386/amd_iommu-stub.c](hw/i386/amd_iommu-stub.c)
- [hw/i386/amd_iommu.c](hw/i386/amd_iommu.c)
- [hw/i386/amd_iommu.h](hw/i386/amd_iommu.h)
- [hw/i386/intel_iommu.c](hw/i386/intel_iommu.c)
- [hw/i386/intel_iommu_accel.c](hw/i386/intel_iommu_accel.c)
- [hw/i386/intel_iommu_accel.h](hw/i386/intel_iommu_accel.h)
- [hw/i386/intel_iommu_internal.h](hw/i386/intel_iommu_internal.h)
- [hw/i386/trace-events](hw/i386/trace-events)
- [hw/i386/x86-iommu-stub.c](hw/i386/x86-iommu-stub.c)
- [hw/i386/x86-iommu.c](hw/i386/x86-iommu.c)
- [hw/ppc/spapr_iommu.c](hw/ppc/spapr_iommu.c)
- [hw/ppc/spapr_pci_vfio.c](hw/ppc/spapr_pci_vfio.c)
- [hw/vfio/container-legacy.c](hw/vfio/container-legacy.c)
- [hw/vfio/container.c](hw/vfio/container.c)
- [hw/vfio/cpr-iommufd.c](hw/vfio/cpr-iommufd.c)
- [hw/vfio/cpr-legacy.c](hw/vfio/cpr-legacy.c)
- [hw/vfio/cpr.c](hw/vfio/cpr.c)
- [hw/vfio/device.c](hw/vfio/device.c)
- [hw/vfio/display.c](hw/vfio/display.c)
- [hw/vfio/helpers.c](hw/vfio/helpers.c)
- [hw/vfio/igd.c](hw/vfio/igd.c)
- [hw/vfio/iommufd.c](hw/vfio/iommufd.c)
- [hw/vfio/kvm-helpers.c](hw/vfio/kvm-helpers.c)
- [hw/vfio/kvm-spapr.c](hw/vfio/kvm-spapr.c)
- [hw/vfio/kvm-spapr.h](hw/vfio/kvm-spapr.h)
- [hw/vfio/kvm-stubs.c](hw/vfio/kvm-stubs.c)
- [hw/vfio/listener.c](hw/vfio/listener.c)
- [hw/vfio/meson.build](hw/vfio/meson.build)
- [hw/vfio/migration-multifd.c](hw/vfio/migration-multifd.c)
- [hw/vfio/migration-multifd.h](hw/vfio/migration-multifd.h)
- [hw/vfio/migration.c](hw/vfio/migration.c)
- [hw/vfio/pci-quirks.c](hw/vfio/pci-quirks.c)
- [hw/vfio/pci.c](hw/vfio/pci.c)
- [hw/vfio/pci.h](hw/vfio/pci.h)
- [hw/vfio/region.c](hw/vfio/region.c)
- [hw/vfio/spapr.c](hw/vfio/spapr.c)
- [hw/vfio/trace-events](hw/vfio/trace-events)
- [hw/vfio/vfio-helpers.h](hw/vfio/vfio-helpers.h)
- [hw/vfio/vfio-migration-internal.h](hw/vfio/vfio-migration-internal.h)
- [hw/vfio/vfio-region.h](hw/vfio/vfio-region.h)
- [include/hw/i386/intel_iommu.h](include/hw/i386/intel_iommu.h)
- [include/hw/i386/x86-iommu.h](include/hw/i386/x86-iommu.h)
- [include/hw/vfio/vfio-container.h](include/hw/vfio/vfio-container.h)
- [include/hw/vfio/vfio-cpr.h](include/hw/vfio/vfio-cpr.h)
- [include/hw/vfio/vfio-device.h](include/hw/vfio/vfio-device.h)
- [include/migration/blocker.h](include/migration/blocker.h)
- [include/system/host_iommu_device.h](include/system/host_iommu_device.h)
- [include/system/igvm-cfg.h](include/system/igvm-cfg.h)
- [include/system/igvm-internal.h](include/system/igvm-internal.h)
- [include/system/igvm.h](include/system/igvm.h)
- [include/system/iommufd.h](include/system/iommufd.h)
- [stubs/igvm.c](stubs/igvm.c)
- [stubs/migr-blocker.c](stubs/migr-blocker.c)
- [target/i386/igvm.c](target/i386/igvm.c)
- [tests/qtest/intel-iommu-test.c](tests/qtest/intel-iommu-test.c)
- [tests/qtest/iommu-intel-test.c](tests/qtest/iommu-intel-test.c)
- [tests/qtest/libqos/qos-intel-iommu.c](tests/qtest/libqos/qos-intel-iommu.c)
- [tests/qtest/libqos/qos-intel-iommu.h](tests/qtest/libqos/qos-intel-iommu.h)
- [trace-events](trace-events)

</details>



This document covers QEMU's VFIO (Virtual Function I/O) device assignment framework, enabling secure and efficient direct assignment of physical hardware devices to virtual machines with minimal hypervisor overhead. VFIO device assignment supports PCI and platform devices, providing near-native guest access to hardware while leveraging host IOMMU protection and management.

VFIO assignment isolates devices, manages interrupt delivery, handles DMA mappings through IOMMU containers, emulates host IOMMUs (such as Intel VT-d and AMD-Vi), and supports device state migration for live migration and snapshot operations.

---

## VFIO Architecture Overview

The VFIO device assignment architecture in QEMU consists of a layered design integrating QEMU device models, VFIO container backends, and host kernel VFIO/IOMMU subsystems.

### Component Architecture

```mermaid
graph TB
    subgraph "Guest VM"
        GUEST_DRV["Guest Device Driver"]
    end
    
    subgraph "QEMU VFIO Layer"
        VFIO_PCI["VFIOPCIDevice hw/vfio/pci.c"]
        VFIO_BASE["VFIODevice hw/vfio/vfio-device.h"]
        
        VFIO_PCI --> VFIO_BASE
    end
    
    subgraph "Container Backends"
        LEGACY_CONTAINER["VFIOLegacyContainer hw/vfio/container-legacy.c"]
        IOMMUFD_CONTAINER["VFIOIOMMUFDContainer hw/vfio/iommufd.c"]
        CONTAINER_BASE["VFIOContainer hw/vfio/container.c"]
        
        LEGACY_CONTAINER --> CONTAINER_BASE
        IOMMUFD_CONTAINER --> CONTAINER_BASE
    end
    
    subgraph "Host Kernel"
        VFIO_KERNEL["VFIO Kernel Driver"]
        IOMMU_KERNEL["IOMMU / IOMMUFD Subsystem Linux"]
        PHYSICAL_DEV["Physical Device"]
    end
    
    GUEST_DRV --> VFIO_PCI
    VFIO_BASE --> CONTAINER_BASE
    CONTAINER_BASE --> VFIO_KERNEL
    CONTAINER_BASE --> IOMMU_KERNEL
    VFIO_KERNEL --> PHYSICAL_DEV
```

The main components include:

| Component                     | Purpose                                              | Key Files                               |
|-------------------------------|------------------------------------------------------|-----------------------------------------|
| `VFIODevice`                  | Base abstraction for all VFIO devices                | [hw/vfio/vfio-device.h:28-28](), [hw/vfio/migration.c:20-20]()  |
| `VFIOPCIDevice`              | PCI device model handling config space and IRQs     | [hw/vfio/pci.c:1-205](), [hw/vfio/pci.h:125-195]()             |
| `VFIOContainer`              | Abstract container managing DMA/IOMMU mappings      | [hw/vfio/container.c:20-142]()                                  |
| `VFIOLegacyContainer`        | Legacy VFIO container backend using VFIO groups      | [hw/vfio/container-legacy.c]()                                 |
| `VFIOIOMMUFDContainer`       | Modern IOMMUFD-based container backend                | [hw/vfio/iommufd.c:1-213]()                                    |
| `VFIOMigration`              | Migration state management for VFIO devices          | [hw/vfio/migration.c:1-214]()                                   |

Sources: [hw/vfio/pci.h:125-195](), [hw/vfio/container.c:1-142](), [hw/vfio/iommufd.c:1-213](), [hw/vfio/migration.c:1-214]()

---

## Container and IOMMUFD Backend Architecture

VFIO manages DMA address translation and isolation via container backends providing IOMMU programming interfaces. QEMU supports two major container backends:

- **Legacy Container**: Uses standard VFIO groups with kernel-managed IOMMU programming.
- **IOMMUFD Container**: Uses the newer Linux IOMMUFD interface (`/dev/iommu`), providing direct and flexible DMA mappings via an FD-based control interface.

### Container Backend Flow (Code Entity Bridge)

```mermaid
graph TB
    subgraph "QEMU DMA Map Operations"
        DMA_MAP["vfio_container_dma_map hw/vfio/container.c"]
        DMA_UNMAP["vfio_container_dma_unmap hw/vfio/container.c"]
        DIRTY_QUERY["vfio_container_query_dirty_bitmap hw/vfio/container.c"]
    end
    
    subgraph "VFIO Container Base"
        VFIO_CONTAINER["VFIOContainer hw/vfio/container.c"]
        VFIOIOMMU_CLASS["VFIOIOMMUClass dma_map/unmap"]
    end
    
    subgraph "Backends"
        LEGACY_BACKEND["Legacy Container hw/vfio/container-legacy.c"]
        IOMMUFD_BACKEND["iommufd_cdev_map / iommufd_cdev_unmap hw/vfio/iommufd.c"]
    end
    
    DMA_MAP --> VFIOIOMMU_CLASS
    DMA_UNMAP --> VFIOIOMMU_CLASS
    DIRTY_QUERY --> VFIOIOMMU_CLASS
    VFIOIOMMU_CLASS --> VFIO_CONTAINER
    VFIO_CONTAINER --> LEGACY_BACKEND
    VFIO_CONTAINER --> IOMMUFD_BACKEND
```

- `vfio_container_dma_map()` and `vfio_container_dma_unmap()` dispatch DMA operations through the container's IOMMU class interface [hw/vfio/container.c:76-94]().
- The IOMMU class implements backend-specific mapping/unmapping/logging support.
- Legacy container manages DMA mappings through VFIO group ioctl calls.
- IOMMUFD backend uses the Linux IOMMUFD API (`iommufd_backend_map_dma`, `iommufd_backend_unmap_dma`) to integrate with kernel DMA-API and devices [hw/vfio/iommufd.c:64-140]().

### Legacy Container Key Functions
- `vfio_address_space_get()`: Finds or initializes a `VFIOAddressSpace` for IOMMU translation tracking [hw/vfio/container.c:31-53]().
- `vfio_container_dma_map()`: Forwards DMA map requests down to the IOMMU-specific implementation [hw/vfio/container.c:76-84]().

### IOMMUFD Container Key Functions
- `iommufd_cdev_map()`: Maps a DMA region, attempting file-backed DMA mappings via `IOMMU_IOAS_MAP_FILE` when applicable [hw/vfio/iommufd.c:64-83]().
- `iommufd_cdev_unmap()`: Unmaps DMA regions, querying the dirty bitmap if dirty page tracking is enabled [hw/vfio/iommufd.c:85-140]().
- `iommufd_cdev_connect_and_bind()`: Connects to the IOMMUFD backend and binds the device's FD, preparing for DMA and migration [hw/vfio/iommufd.c:156-200]().

Sources: [hw/vfio/container.c:31-94](), [hw/vfio/iommufd.c:39-140]()

---

## IOMMU Emulation: Intel VT-d and AMD-Vi

To support direct device assignment and nested virtualization or secure DMA remapping inside guests, QEMU emulates hardware IOMMUs such as Intel VT-d (Virtual Technology for Directed I/O) and AMD IOMMU (AMD-Vi).

### Intel VT-d Emulation (`intel_iommu.c`)
- **Address Space Management**: `VTDAddressSpace` structures manage the per-device address translation spaces and hook into the QEMU memory subsystem [include/hw/i386/intel_iommu.h:103-157]().
- **Caching**: Implements context caches (`VTDContextCacheEntry`) and PASID caches (`VTDPASIDCacheEntry`) to accelerate address translation lookups [include/hw/i386/intel_iommu.h:80-115]().
- **IOVA Tree**: `IOVATree` tracks mapped IOVA ranges (`iova_tree`) to synchronize guest page tables with host IOMMU mappings accurately, especially when MAP notifiers are present [include/hw/i386/intel_iommu.h:156-156]().

### AMD-Vi Emulation (`amd_iommu.c`)
- **AMDVIAddressSpace**: Tracks the guest device's DMA address translation region, root memory map regions, and interrupt remapping regions [hw/i386/amd_iommu.c:39-57]().
- **Interrupt Remapping**: Emulates AMD IOMMU interrupt remapping tables (`AMDVI_IRTE`, `AMDVI_IRTE_GA_LO`, `AMDVI_IRTE_GA_HI`) to secure and redirect guest device interrupts [hw/i386/amd_iommu.c:104-134]().

Sources: [hw/i386/intel_iommu.c:1-222](), [include/hw/i386/intel_iommu.h:103-157](), [hw/i386/amd_iommu.c:39-57]()

---

## Interrupt Management

VFIO device assignment handles PCI interrupts including legacy INTx, MSI, and MSI-X, providing both emulated paths and hardware-accelerated paths via KVM integration.

### INTx Interrupt Handling
Legacy PCI INTx interrupts are managed by toggling emulation and hardware acceleration, balancing performance and compatibility.
- `vfio_intx_interrupt()`: Called on an interrupt eventfd trigger to assert and mask the interrupt; turns off BAR mmaps to reduce overhead [hw/vfio/pci.c:118-136]().
- `vfio_intx_enable_kvm()`: Sets up KVM delivered interrupt delivery via irqfds and resamplefds [hw/vfio/pci.c:154-209]().
- `vfio_intx_mmap_enable()`: Timer callback to re-enable BAR memory mappings after interrupts settle, optimizing access latency [hw/vfio/pci.c:105-116]().

### MSI/MSI-X Interrupt Handling
- `VFIOMSIVector`: Tracks individual MSI or MSI-X interrupt vectors, managing QEMU and KVM eventfds [hw/vfio/pci.h:87-102]().
- MSI/MSI-X vectors can be set up with KVM for direct interrupt delivery, bypassing QEMU to improve performance.
- MSI-X specific functions allocate/release vectors, handle masking and PBA (Pending Bits Array) management.

Sources: [hw/vfio/pci.c:118-209](), [hw/vfio/pci.h:76-102]()

---

## Memory Management and IOMMU Integration

Safe and efficient DMA access to guest memory requires pinning pages and coordinating with host IOMMU for address translation.

- Devices allocate and map guest memory into IOMMU address spaces.
- Dirty page tracking can be enabled in hardware for live migration efficiency.
- `vfio_iommu_map_notify()`: Called when guest invalidates host IOMMU mappings; updates internal data structures and notifiers [hw/vfio/listener.c:127-197]().
- Containers implement dirty page tracking enable/disable with `vfio_container_set_dirty_page_tracking()` [hw/vfio/container.c:121-142]().
- IOMMUFD backend attempts file-backed mapping for RAM shared blocks for optimal performance [hw/vfio/iommufd.c:39-62]().

On PowerPC's sPAPR platform, specialized containers handle device DMA windows and memory pre-registration peculiarities [hw/ppc/spapr_pci_vfio.c]().

Sources: [hw/vfio/listener.c:127-197](), [hw/vfio/container.c:121-142](), [hw/vfio/iommufd.c:39-62]()

---

## Device Migration Support and Lifecycle

QEMU supports live migration of VFIO devices by saving device internal states and synchronizing DMA memory dirty pages through a defined device lifecycle.

### Migration State Machine

```mermaid
graph TB
    subgraph "VFIO Migration Lifecycle States"
        RUNNING["VFIO_DEVICE_STATE_RUNNING hw/vfio/migration.c"]
        PRE_COPY["VFIO_DEVICE_STATE_PRE_COPY hw/vfio/migration.c"]
        STOP["VFIO_DEVICE_STATE_STOP hw/vfio/migration.c"]
        STOP_COPY["VFIO_DEVICE_STATE_STOP_COPY hw/vfio/migration.c"]
        RESUMING["VFIO_DEVICE_STATE_RESUMING hw/vfio/migration.c"]
    end
    
    RUNNING --> PRE_COPY
    PRE_COPY --> STOP
    STOP --> STOP_COPY
    RESUMING --> RUNNING
```

- Migration states are managed through a device state machine exposed via the `VFIO_DEVICE_FEATURE_MIG_DEVICE_STATE` ioctl [hw/vfio/migration.c:133-214]().
- `vfio_migration_set_state()` transitions devices between migration states (`RUNNING`, `PRE_COPY`, `STOP_COPY`, `RESUMING`, etc.) [hw/vfio/migration.c:133-194]().
- Dirty page bitmaps can be queried during migration pre-copy phase using `vfio_device_dma_logging_report()` [hw/vfio/container.c:179-199]().
- Migration buffer size defaults to 1 MiB and is optimized for typical device size ranges [hw/vfio/migration.c:42-42]().

These mechanisms integrate with QEMU VMState save/restore and CPR (Checkpoint/Restore) for snapshot/live migration support [hw/vfio/cpr.c]().

Sources: [hw/vfio/migration.c:42-214](), [hw/vfio/container.c:179-199]()

---

## Platform-Specific Quirks

Device quirks implement workarounds and special handling for non-standard PCI devices and platforms.

- `VFIOQuirk` structures allow interception of specific PCI device regions or BAR windows [hw/vfio/pci.h:44-51]().
- Common quirks include remapping indirect PCI config accesses triggered via memory windows [hw/vfio/pci-quirks.c:70-153]().
- Integrated Graphics Device (IGD) support handles OpRegion patches and legacy mode initialization including VM PCI slot assignment for legacy Intel IGD devices [hw/vfio/igd.c]().
- Option ROM loading can be disabled for problematic device IDs such as Broadcom BCM 57810 to avoid guest hangs [hw/vfio/pci-quirks.c:43-62]().

Sources: [hw/vfio/pci.h:44-74](), [hw/vfio/pci-quirks.c:43-153]()

---

# Summary

QEMU's VFIO device assignment framework provides a robust, extensible mechanism for passing physical hardware devices directly to guest VMs with full support for modern IOMMU backends (IOMMUFD), legacy container models, vIOMMU emulation (Intel VT-d and AMD-Vi), interrupt handling, and device migration.

Key files to explore for implementation details:

| Topic                      | File and Lines                      |
|----------------------------|-----------------------------------|
| PCI device assignment       | `hw/vfio/pci.c:1-205`, `hw/vfio/pci.h:125-195` |
| Container base operations   | `hw/vfio/container.c:1-142`       |
| IOMMUFD backend             | `hw/vfio/iommufd.c:1-213`         |
| Intel VT-d Emulation        | `hw/i386/intel_iommu.c:1-222`, `include/hw/i386/intel_iommu.h:103-157` |
| AMD-Vi Emulation            | `hw/i386/amd_iommu.c:39-57`       |
| Interrupt handling          | `hw/vfio/pci.c:118-209`, `hw/vfio/pci.h:76-102` |
| Migration support           | `hw/vfio/migration.c:1-214`        |
| Device quirks               | `hw/vfio/pci-quirks.c:43-153`     |

Sources: [hw/vfio/pci.c:1-205](), [hw/vfio/container.c:1-142](), [hw/vfio/iommufd.c:1-213](), [hw/vfio/migration.c:1-214](), [hw/vfio/pci-quirks.c:43-153](), [hw/vfio/pci.h:125-195](), [hw/i386/intel_iommu.c:1-222](), [include/hw/i386/intel_iommu.h:103-157](), [hw/i386/amd_iommu.c:39-57]()

---

# Page: Storage and Network Device Emulation

# Storage and Network Device Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/blkio.c](block/blkio.c)
- [block/curl.c](block/curl.c)
- [block/io_uring.c](block/io_uring.c)
- [block/linux-aio.c](block/linux-aio.c)
- [block/null.c](block/null.c)
- [block/nvme.c](block/nvme.c)
- [block/trace-events](block/trace-events)
- [block/win32-aio.c](block/win32-aio.c)
- [docs/pcie_sriov.txt](docs/pcie_sriov.txt)
- [docs/qdev-device-use.txt](docs/qdev-device-use.txt)
- [docs/system/devices/nvme.rst](docs/system/devices/nvme.rst)
- [fsdev/meson.build](fsdev/meson.build)
- [hw/9pfs/9p-util-darwin.c](hw/9pfs/9p-util-darwin.c)
- [hw/9pfs/9p-util-linux.c](hw/9pfs/9p-util-linux.c)
- [hw/9pfs/Kconfig](hw/9pfs/Kconfig)
- [hw/9pfs/meson.build](hw/9pfs/meson.build)
- [hw/arm/omap1.c](hw/arm/omap1.c)
- [hw/arm/omap_sx1.c](hw/arm/omap_sx1.c)
- [hw/arm/strongarm.c](hw/arm/strongarm.c)
- [hw/block/Kconfig](hw/block/Kconfig)
- [hw/block/block.c](hw/block/block.c)
- [hw/block/fdc-internal.h](hw/block/fdc-internal.h)
- [hw/block/fdc-isa.c](hw/block/fdc-isa.c)
- [hw/block/fdc-sysbus.c](hw/block/fdc-sysbus.c)
- [hw/block/fdc.c](hw/block/fdc.c)
- [hw/block/m25p80.c](hw/block/m25p80.c)
- [hw/block/m25p80_sfdp.c](hw/block/m25p80_sfdp.c)
- [hw/block/m25p80_sfdp.h](hw/block/m25p80_sfdp.h)
- [hw/block/meson.build](hw/block/meson.build)
- [hw/block/pflash_cfi01.c](hw/block/pflash_cfi01.c)
- [hw/block/pflash_cfi02.c](hw/block/pflash_cfi02.c)
- [hw/block/swim.c](hw/block/swim.c)
- [hw/block/trace-events](hw/block/trace-events)
- [hw/char/omap_uart.c](hw/char/omap_uart.c)
- [hw/dma/omap_dma.c](hw/dma/omap_dma.c)
- [hw/dma/rc4030.c](hw/dma/rc4030.c)
- [hw/dma/soc_dma.c](hw/dma/soc_dma.c)
- [hw/gpio/omap_gpio.c](hw/gpio/omap_gpio.c)
- [hw/gpio/zaurus.c](hw/gpio/zaurus.c)
- [hw/i2c/omap_i2c.c](hw/i2c/omap_i2c.c)
- [hw/ide/ahci-allwinner.c](hw/ide/ahci-allwinner.c)
- [hw/ide/ahci-internal.h](hw/ide/ahci-internal.h)
- [hw/ide/ahci.c](hw/ide/ahci.c)
- [hw/ide/atapi.c](hw/ide/atapi.c)
- [hw/ide/cmd646.c](hw/ide/cmd646.c)
- [hw/ide/core.c](hw/ide/core.c)
- [hw/ide/ich.c](hw/ide/ich.c)
- [hw/ide/isa.c](hw/ide/isa.c)
- [hw/ide/macio.c](hw/ide/macio.c)
- [hw/ide/mmio.c](hw/ide/mmio.c)
- [hw/ide/pc87560-ide.c](hw/ide/pc87560-ide.c)
- [hw/ide/pci.c](hw/ide/pci.c)
- [hw/ide/piix.c](hw/ide/piix.c)
- [hw/ide/sii3112.c](hw/ide/sii3112.c)
- [hw/ide/trace-events](hw/ide/trace-events)
- [hw/ide/via.c](hw/ide/via.c)
- [hw/intc/omap_intc.c](hw/intc/omap_intc.c)
- [hw/misc/macio/mac_dbdma.c](hw/misc/macio/mac_dbdma.c)
- [hw/misc/omap_clk.c](hw/misc/omap_clk.c)
- [hw/net/Kconfig](hw/net/Kconfig)
- [hw/net/cadence_gem.c](hw/net/cadence_gem.c)
- [hw/net/dp8393x.c](hw/net/dp8393x.c)
- [hw/net/e1000.c](hw/net/e1000.c)
- [hw/net/e1000_common.h](hw/net/e1000_common.h)
- [hw/net/e1000_regs.h](hw/net/e1000_regs.h)
- [hw/net/e1000e.c](hw/net/e1000e.c)
- [hw/net/e1000e_core.c](hw/net/e1000e_core.c)
- [hw/net/e1000e_core.h](hw/net/e1000e_core.h)
- [hw/net/e1000x_common.c](hw/net/e1000x_common.c)
- [hw/net/e1000x_common.h](hw/net/e1000x_common.h)
- [hw/net/e1000x_regs.h](hw/net/e1000x_regs.h)
- [hw/net/eepro100.c](hw/net/eepro100.c)
- [hw/net/ftgmac100.c](hw/net/ftgmac100.c)
- [hw/net/i82596.c](hw/net/i82596.c)
- [hw/net/i82596.h](hw/net/i82596.h)
- [hw/net/igb.c](hw/net/igb.c)
- [hw/net/igb_common.h](hw/net/igb_common.h)
- [hw/net/igb_core.c](hw/net/igb_core.c)
- [hw/net/igb_core.h](hw/net/igb_core.h)
- [hw/net/igb_regs.h](hw/net/igb_regs.h)
- [hw/net/igbvf.c](hw/net/igbvf.c)
- [hw/net/imx_fec.c](hw/net/imx_fec.c)
- [hw/net/lan9118.c](hw/net/lan9118.c)
- [hw/net/lasi_i82596.c](hw/net/lasi_i82596.c)
- [hw/net/mcf_fec.c](hw/net/mcf_fec.c)
- [hw/net/meson.build](hw/net/meson.build)
- [hw/net/net_rx_pkt.c](hw/net/net_rx_pkt.c)
- [hw/net/net_rx_pkt.h](hw/net/net_rx_pkt.h)
- [hw/net/net_tx_pkt.c](hw/net/net_tx_pkt.c)
- [hw/net/net_tx_pkt.h](hw/net/net_tx_pkt.h)
- [hw/net/npcm_gmac.c](hw/net/npcm_gmac.c)
- [hw/net/npcm_pcs.c](hw/net/npcm_pcs.c)
- [hw/net/rocker/rocker-stubs.c](hw/net/rocker/rocker-stubs.c)
- [hw/net/rtl8139.c](hw/net/rtl8139.c)
- [hw/net/smc91c111.c](hw/net/smc91c111.c)
- [hw/net/stellaris_enet.c](hw/net/stellaris_enet.c)
- [hw/net/trace-events](hw/net/trace-events)
- [hw/net/vmxnet3.c](hw/net/vmxnet3.c)
- [hw/nvme/ctrl.c](hw/nvme/ctrl.c)
- [hw/nvme/dif.c](hw/nvme/dif.c)
- [hw/nvme/dif.h](hw/nvme/dif.h)
- [hw/nvme/meson.build](hw/nvme/meson.build)
- [hw/nvme/ns.c](hw/nvme/ns.c)
- [hw/nvme/nvme.h](hw/nvme/nvme.h)
- [hw/nvme/subsys.c](hw/nvme/subsys.c)
- [hw/nvme/trace-events](hw/nvme/trace-events)
- [hw/scsi/esp-pci.c](hw/scsi/esp-pci.c)
- [hw/scsi/esp.c](hw/scsi/esp.c)
- [hw/scsi/lsi53c895a.c](hw/scsi/lsi53c895a.c)
- [hw/scsi/megasas.c](hw/scsi/megasas.c)
- [hw/scsi/mpi.h](hw/scsi/mpi.h)
- [hw/scsi/mptconfig.c](hw/scsi/mptconfig.c)
- [hw/scsi/mptendian.c](hw/scsi/mptendian.c)
- [hw/scsi/mptsas.c](hw/scsi/mptsas.c)
- [hw/scsi/mptsas.h](hw/scsi/mptsas.h)
- [hw/scsi/scsi-bus.c](hw/scsi/scsi-bus.c)
- [hw/scsi/scsi-disk.c](hw/scsi/scsi-disk.c)
- [hw/scsi/scsi-generic.c](hw/scsi/scsi-generic.c)
- [hw/scsi/spapr_vscsi.c](hw/scsi/spapr_vscsi.c)
- [hw/scsi/trace-events](hw/scsi/trace-events)
- [hw/scsi/vmw_pvscsi.c](hw/scsi/vmw_pvscsi.c)
- [hw/sd/allwinner-sdhost.c](hw/sd/allwinner-sdhost.c)
- [hw/sd/bcm2835_sdhost.c](hw/sd/bcm2835_sdhost.c)
- [hw/sd/core.c](hw/sd/core.c)
- [hw/sd/omap_mmc.c](hw/sd/omap_mmc.c)
- [hw/sd/pl181.c](hw/sd/pl181.c)
- [hw/sd/sd.c](hw/sd/sd.c)
- [hw/sd/sdhci-internal.h](hw/sd/sdhci-internal.h)
- [hw/sd/sdhci-pci.c](hw/sd/sdhci-pci.c)
- [hw/sd/sdhci.c](hw/sd/sdhci.c)
- [hw/sd/sdmmc-internal.h](hw/sd/sdmmc-internal.h)
- [hw/sd/ssi-sd.c](hw/sd/ssi-sd.c)
- [hw/sd/trace-events](hw/sd/trace-events)
- [hw/usb/dev-storage.c](hw/usb/dev-storage.c)
- [hw/usb/dev-uas.c](hw/usb/dev-uas.c)
- [include/block/nvme.h](include/block/nvme.h)
- [include/block/raw-aio.h](include/block/raw-aio.h)
- [include/hw/arm/omap.h](include/hw/arm/omap.h)
- [include/hw/block/block.h](include/hw/block/block.h)
- [include/hw/block/fdc.h](include/hw/block/fdc.h)
- [include/hw/block/flash.h](include/hw/block/flash.h)
- [include/hw/block/swim.h](include/hw/block/swim.h)
- [include/hw/dma/soc_dma.h](include/hw/dma/soc_dma.h)
- [include/hw/ide/ahci-pci.h](include/hw/ide/ahci-pci.h)
- [include/hw/ide/ahci.h](include/hw/ide/ahci.h)
- [include/hw/ide/pci.h](include/hw/ide/pci.h)
- [include/hw/m68k/mcf_fec.h](include/hw/m68k/mcf_fec.h)
- [include/hw/mips/mips.h](include/hw/mips/mips.h)
- [include/hw/net/cadence_gem.h](include/hw/net/cadence_gem.h)
- [include/hw/net/ftgmac100.h](include/hw/net/ftgmac100.h)
- [include/hw/net/imx_fec.h](include/hw/net/imx_fec.h)
- [include/hw/net/lan9118.h](include/hw/net/lan9118.h)
- [include/hw/net/lasi_82596.h](include/hw/net/lasi_82596.h)
- [include/hw/net/npcm_gmac.h](include/hw/net/npcm_gmac.h)
- [include/hw/net/npcm_pcs.h](include/hw/net/npcm_pcs.h)
- [include/hw/ppc/mac_dbdma.h](include/hw/ppc/mac_dbdma.h)
- [include/hw/scsi/esp.h](include/hw/scsi/esp.h)
- [include/hw/scsi/scsi.h](include/hw/scsi/scsi.h)
- [include/hw/sd/allwinner-sdhost.h](include/hw/sd/allwinner-sdhost.h)
- [include/hw/sd/sd.h](include/hw/sd/sd.h)
- [include/hw/sd/sdhci.h](include/hw/sd/sdhci.h)
- [include/net/eth.h](include/net/eth.h)
- [include/qemu/fifo8.h](include/qemu/fifo8.h)
- [include/qemu/qdist.h](include/qemu/qdist.h)
- [include/scsi/constants.h](include/scsi/constants.h)
- [net/eth.c](net/eth.c)
- [scripts/coccinelle/exec_rw_const.cocci](scripts/coccinelle/exec_rw_const.cocci)
- [scripts/coverity-scan/COMPONENTS.md](scripts/coverity-scan/COMPONENTS.md)
- [scripts/coverity-scan/model.c](scripts/coverity-scan/model.c)
- [tests/qemu-iotests/172](tests/qemu-iotests/172)
- [tests/qemu-iotests/172.out](tests/qemu-iotests/172.out)
- [tests/test-qht-par.c](tests/test-qht-par.c)
- [util/fifo8.c](util/fifo8.c)
- [util/qdist.c](util/qdist.c)

</details>



QEMU provides a comprehensive suite of emulated storage and network controllers, covering legacy and modern hardware. This page details the emulation of key storage controllers (IDE/AHCI, SCSI, NVMe, SD/MMC, SPI flash) and network adapters (e1000/e1000e, igb, rtl8139, vmxnet3), highlighting their device models, bus interfaces, and core implementation details.

---

## 1. Storage Device Emulation

QEMU implements multiple classes of storage controllers with distinct protocol and bus interface models. The general architecture separates low-level bus and PCI logic from device state machines that process guest commands.

### 1.1 IDE and AHCI

**IDE** (Integrated Drive Electronics) emulation models the legacy ATA/ATAPI interface supporting PIO and DMA modes.

- The core IDE logic manages geometry, identification, registers, and command execution (e.g., `ide_identify` sets device characteristics) [hw/ide/core.c:141-183]().
- The IDE device is attached to an ISA or PCI bus with I/O port handlers for registers (see `ide_portio_list` and `ide_portio2_list`) [hw/ide/core.c:85-95]().

**AHCI** (Advanced Host Controller Interface) is a more modern PCI-based SATA host controller standard.

- `AHCIState` represents the overall controller, supporting multiple ports. Each port is modeled by an `AHCIDevice` that maintains register state, command lists, and Frame Information Structures (FIS) [hw/ide/ahci.c:110-173]().
- AHCI handles interrupts through port IRQ status (`PxIS`) and raises guest IRQs via `qemu_irq_raise` when enabled [hw/ide/ahci.c:175-196]().
- Command processing involves parsing command headers, issuing DMA operations via the QEMU block layer, and managing transfer status.

Sources: [hw/ide/core.c:85-183](), [hw/ide/ahci.c:110-196]()

---

### 1.2 SCSI Subsystem

QEMU emulates SCSI devices with a modular architecture consisting of a SCSI Host Bus Adapter (HBA) and `SCSIDevice`s connected to a `SCSIBus`.

- The SCSI disk device implementation (`SCSIDiskState`) handles SCSI commands such as `INQUIRY`, `READ(10)`, and `MODE SENSE`. Requests are tracked with the `SCSIDiskReq` structure containing sector numbers, byte buffers, and DMA vectors [hw/scsi/scsi-disk.c:82-93,99-127]().
- Request memory management includes alignment and transport via the block backend.
- The NCR53C9x ESP SCSI controller emulation simulates the bus phases (COMMAND, DATA in/out, STATUS) and interrupt signaling. `ESPState` maintains registers and FIFO buffers for data transfer [hw/scsi/esp.c:82-98]().
- DMA is managed using `esp_dma_enable` and FIFO callbacks, with the device raising or lowering DRQ and IRQ lines depending on the current phase and data availability [hw/scsi/esp.c:100-113,127-167]().

Sources: [hw/scsi/scsi-disk.c:82-127](), [hw/scsi/esp.c:82-167](), [hw/scsi/scsi-bus.c:1-211]()

---

### 1.3 NVMe (NVM Express) Controller

A high-performance PCI device representing NVMe storage.

- Device registers are described by the `NvmeBar` struct which lays out the controller registers including capabilities, versions, and queue doorbells [include/block/nvme.h:6-34]().
- The controller supports multiple I/O and admin queues managed in software with `NVMeQueuePair`, which holds submission and completion queues along with related metadata [block/nvme.c:77-99]().
- Queue buffers are allocated with page-aligned memory and mapped via VFIO for DMA access (`nvme_init_queue`) [block/nvme.c:171-191]().
- NVMe namespaces map to block backends representing physical or virtual storage [hw/nvme/ctrl.c:115-125]().

Sources: [include/block/nvme.h:6-34](), [hw/nvme/ctrl.c:1-125](), [block/nvme.c:77-191]()

---

### 1.4 SD/MMC and eMMC Emulation

QEMU supports Secure Digital (SD) card and MultiMediaCard (MMC) emulation following respective specifications.

- `SDState` holds the internal state of the card, including registers like OCR, CID, CSD, RCA, and card status [hw/sd/sd.c:90-106,143-209]().
- Card states include idle, ready, identification, and data transfer modes with corresponding command protocols handled via function pointers in the command handler table (`SDProto`) [hw/sd/sd.c:110-121]().
- eMMC emulation extends SD card with additional registers such as `ext_csd` [hw/sd/sd.c:154-160]().
- The SD Host Controller Interface (`SDHCIState`) emulates the standard host controller for communication with SD cards. It models capabilities like ADMA2 support, high-speed modes, block sizes, and interrupt signaling [hw/sd/sdhci.c:74-186]().

Sources: [hw/sd/sd.c:90-209](), [hw/sd/sdhci.c:74-186]()

---

### 1.5 SPI Flash Emulation

QEMU emulates SPI flash devices based on the M25P80 command set.

- The `FlashPartInfo` structure describes known devices including JEDEC IDs, sector size, page size, and flags [hw/block/m25p80.c:55-80]().
- Emulation tracks command sequences, status registers, and data buffers across devices defined in `known_devices` [hw/block/m25p80.c:177-196]().

Sources: [hw/block/m25p80.c:55-196]()

---

### Storage Controller to Code Entity Architecture

Title: "Storage Controller Mapping to QEMU Code Entities"

```mermaid
graph TD
    subgraph Storage_Controllers["Storage Controllers (Natural Language)"]
        S_IDE["IDE / AHCI Controller"]
        S_SCSI["SCSI HBA (ESP / SCSIDisk)"]
        S_NVME["NVMe Controller"]
        S_SD["SD/MMC Card & Host"]
        S_SPI["SPI Flash (M25P80)"]
    end

    subgraph QEMU_Code_Entities["QEMU Code Entities (Code Space)"]
        CE_AHCI["AHCIState / AHCIDevice hw/ide/ahci.c"]
        CE_ESP["ESPState hw/scsi/esp.c"]
        CE_SCSI["SCSIDiskState hw/scsi/scsi-disk.c"]
        CE_NVME["NvmeBar include/block/nvme.h"]
        CE_SD["SDState hw/sd/sd.c"]
        CE_SDHCI["SDHCIState hw/sd/sdhci.c"]
        CE_FLASH["FlashPartInfo hw/block/m25p80.c"]
    end

    S_IDE --> CE_AHCI
    S_SCSI --> CE_ESP
    S_SCSI --> CE_SCSI
    S_NVME --> CE_NVME
    S_SD --> CE_SD
    S_SD --> CE_SDHCI
    S_SPI --> CE_FLASH
```

Sources: [hw/ide/ahci.c:110-173](), [hw/scsi/esp.c:82-98](), [hw/scsi/scsi-disk.c:99-127](), [include/block/nvme.h:6-34](), [hw/sd/sd.c:143-209](), [hw/sd/sdhci.c:74-186](), [hw/block/m25p80.c:55-80]()

---

### Storage Data Flow: Guest to QEMU Block Layer

Title: "Storage Data Flow from Guest Driver to Block Layer"

```mermaid
graph TD
    subgraph Guest
        G_DRV["GuestDriver"]
    end

    subgraph QEMU_Device
        PCI_BUS["PCIDevice"]
        CTRL["AHCIState / NvmeBar / ESPState"]
        REQ_PROC["scsi_disk_emulate_command / ide_exec_cmd"]
    end

    subgraph QEMU_Block
        BLK_BE["BlockBackend"]
        BDS["BlockDriverState"]
    end

    G_DRV -- "MMIO/PIOWrite" --> PCI_BUS
    PCI_BUS -- "MemoryRegionOps" --> CTRL
    CTRL -- "ProcessCommand" --> REQ_PROC
    REQ_PROC -- "blk_aio_readv / blk_aio_writev" --> BLK_BE
    BLK_BE --> BDS
```

Sources: [hw/ide/core.c:85-95](), [hw/ide/ahci.c:110-173](), [hw/scsi/esp.c:82-98](), [hw/scsi/scsi-disk.c:82-127]()

---

## 2. Network Device Emulation

Network device emulation in QEMU involves a front-end NIC device exposing PCI/MMIO interfaces, and backends managed by `NetClientState` that handle host interfacing.

### 2.1 Emulated Network Adapters

- **e1000/e1000e**: Emulates Intel Gigabit Ethernet (8254x and 82574L). Core emulation is in `e1000e_core.c` and manages registers, RX/TX descriptors, MSI/MSI-X interrupts, and link status monitoring [hw/net/e1000e_core.c:1-229]().
- **igb**: Emulates Intel igb Gigabit Ethernet adapters with advanced RSS and multi-queue support.
- **rtl8139**: Emulates Realtek 8139 network adapter.
- **vmxnet3**: VMware paravirtualized NIC implementation providing efficient guest-host communication [hw/net/vmxnet3.c]().

Sources: [hw/net/e1000e_core.c:1-229]()

---

### 2.2 Network Backend Framework

- `NetClientState` is the core abstraction in `net/net.c` representing a network backend connection. It stores pointers to callback functions, state data, and peer references between frontend and backend [net/net.c:68-83]().
- Backends include TAP interfaces, user-mode Slirp stacks, and vhost-user/vhost-vdpa accelerations.

Sources: [net/net.c:68-83]()

---

### Network Controller Code Entity Mapping

Title: "Network Adapter Mapping to QEMU Code Entities"

```mermaid
graph TD
    subgraph Network_Adapters["Network Adapters (Natural Language)"]
        N_E1000E["Intel e1000e Gigabit Adapter"]
        N_IGB["Intel IGB Adapter"]
        N_RTL["Realtek RTL8139 Adapter"]
        N_VMX["VMware VMXNET3 Adapter"]
    end

    subgraph QEMU_Network_Entities["QEMU Code Entities (Code Space)"]
        CN_CORE["E1000ECore hw/net/e1000e_core.c"]
        CN_IGB["IGBCore hw/net/igb_core.c"]
        CN_RTL["RTL8139State hw/net/rtl8139.c"]
        CN_VMX["VMXNET3State hw/net/vmxnet3.c"]
        CN_NET["NetClientState net/net.c"]
    end

    N_E1000E --> CN_CORE
    N_IGB --> CN_IGB
    N_RTL --> CN_RTL
    N_VMX --> CN_VMX
    CN_CORE --> CN_NET
    CN_IGB --> CN_NET
    CN_RTL --> CN_NET
    CN_VMX --> CN_NET
```

Sources: [hw/net/e1000e_core.c:1-229](), [net/net.c:68-83]()

---

### Network Entity Relations

Title: "Network Client State and NIC Relations"

```mermaid
classDiagram
    class NetClientState {
        +char *name
        +NetClientInfo *info
        +NetClientState *peer
    }
    note for NetClientState "Core abstraction in net/net.c"

    class E1000ECore {
        +E1000IntrDelayTimer radv
        +E1000IntrDelayTimer rdtr
        +uint32_t *mac
    }
    note for E1000ECore "Emulated e1000e network engine"

    NetClientState <|-- E1000ECore : "Driven by"
```

Sources: [hw/net/e1000e_core.c:184-215](), [net/net.c:68-83]()

---

## 3. Implementation Details

### 3.1 DMA and Memory Mapping

- Storage and network devices use DMA for efficient data transfer between guest memory and device buffers.
- NVMe devices allocate submission/completion queues aligned to page boundaries and map them using VFIO DMA helpers (`qemu_vfio_dma_map`) [block/nvme.c:170-191]().

Sources: [block/nvme.c:170-191]()

---

### 3.2 Register Access and Interrupts

- Devices register `MemoryRegionOps` callbacks to implement guest-visible register reads/writes.
- AHCI port registers, such as command list base and interrupt status, are read via `ahci_port_read` which maps offsets to field accesses [hw/ide/ahci.c:110-173]().
- SCSI ESP controller maintains a state machine for SCSI bus phases, reflected in registers and FIFO buffers controlling DRQ and IRQ signaling [hw/scsi/esp.c:82-98]().
- The e1000e NIC core provides interrupt management including MSI, MSI-X, and legacy IRQ, with interrupt throttling timers implemented as QEMU timers [hw/net/e1000e_core.c:90-229]().

Sources: [hw/ide/ahci.c:110-173](), [hw/scsi/esp.c:82-98](), [hw/net/e1000e_core.c:90-229]()

---

### 3.3 Summary of Key Structures

| Emulated Component         | Core Class/Struct       | Key Files/Headers                    |
|---------------------------|------------------------|------------------------------------|
| NVMe Controller           | `NvmeCtrl`, `NvmeBar`  | `hw/nvme/ctrl.c`, `include/block/nvme.h`       |
| SCSI Disk                 | `SCSIDiskState`        | `hw/scsi/scsi-disk.c`              |
| SCSI ESP Controller       | `ESPState`             | `hw/scsi/esp.c`                    |
| SD Card                   | `SDState`              | `hw/sd/sd.c`                      |
| SDHCI Host Controller     | `SDHCIState`           | `hw/sd/sdhci.c`                    |
| IDE/AHCI Controller       | `IDEState`, `AHCIState`| `hw/ide/core.c`, `hw/ide/ahci.c`  |
| SPI Flash                 | `FlashPartInfo`        | `hw/block/m25p80.c`                |
| Intel e1000e NIC          | `E1000ECore`           | `hw/net/e1000e_core.c`             |
| General PCI device        | `PCIDevice`            | `include/hw/pci/pci.h`             |

Sources: [hw/ide/core.c:1-183](), [hw/ide/ahci.c:110-196](), [hw/scsi/scsi-disk.c:82-127](), [hw/scsi/esp.c:82-98](), [include/block/nvme.h:6-34](), [hw/sd/sd.c:143-209](), [hw/sd/sdhci.c:74-186](), [hw/block/m25p80.c:55-80](), [hw/net/e1000e_core.c:1-229]()

---

# Page: USB, Audio, Serial and Peripheral Devices

# USB, Audio, Serial and Peripheral Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio/alsaaudio.c](audio/alsaaudio.c)
- [audio/audio-be.c](audio/audio-be.c)
- [audio/audio-hmp-cmds.c](audio/audio-hmp-cmds.c)
- [audio/audio-mixeng-be.c](audio/audio-mixeng-be.c)
- [audio/audio.c](audio/audio.c)
- [audio/audio_int.h](audio/audio_int.h)
- [audio/audio_template.h](audio/audio_template.h)
- [audio/coreaudio.m](audio/coreaudio.m)
- [audio/dbusaudio.c](audio/dbusaudio.c)
- [audio/dsound_template.h](audio/dsound_template.h)
- [audio/dsoundaudio.c](audio/dsoundaudio.c)
- [audio/jackaudio.c](audio/jackaudio.c)
- [audio/meson.build](audio/meson.build)
- [audio/noaudio.c](audio/noaudio.c)
- [audio/ossaudio.c](audio/ossaudio.c)
- [audio/paaudio.c](audio/paaudio.c)
- [audio/pwaudio.c](audio/pwaudio.c)
- [audio/sdlaudio.c](audio/sdlaudio.c)
- [audio/sndioaudio.c](audio/sndioaudio.c)
- [audio/spiceaudio.c](audio/spiceaudio.c)
- [audio/trace-events](audio/trace-events)
- [audio/wavaudio.c](audio/wavaudio.c)
- [audio/wavcapture.c](audio/wavcapture.c)
- [chardev/char-console.c](chardev/char-console.c)
- [chardev/char-fd.c](chardev/char-fd.c)
- [chardev/char-fe.c](chardev/char-fe.c)
- [chardev/char-file.c](chardev/char-file.c)
- [chardev/char-io.c](chardev/char-io.c)
- [chardev/char-mux.c](chardev/char-mux.c)
- [chardev/char-parallel.c](chardev/char-parallel.c)
- [chardev/char-pipe.c](chardev/char-pipe.c)
- [chardev/char-pty.c](chardev/char-pty.c)
- [chardev/char-ringbuf.c](chardev/char-ringbuf.c)
- [chardev/char-serial.c](chardev/char-serial.c)
- [chardev/char-socket.c](chardev/char-socket.c)
- [chardev/char-stdio.c](chardev/char-stdio.c)
- [chardev/char-udp.c](chardev/char-udp.c)
- [chardev/char-win.c](chardev/char-win.c)
- [chardev/char.c](chardev/char.c)
- [chardev/chardev-internal.h](chardev/chardev-internal.h)
- [chardev/meson.build](chardev/meson.build)
- [fsdev/9p-iov-marshal.c](fsdev/9p-iov-marshal.c)
- [fsdev/9p-iov-marshal.h](fsdev/9p-iov-marshal.h)
- [fsdev/9p-marshal.c](fsdev/9p-marshal.c)
- [fsdev/9p-marshal.h](fsdev/9p-marshal.h)
- [fsdev/file-op-9p.h](fsdev/file-op-9p.h)
- [fsdev/qemu-fsdev-dummy.c](fsdev/qemu-fsdev-dummy.c)
- [fsdev/qemu-fsdev-opts.c](fsdev/qemu-fsdev-opts.c)
- [fsdev/qemu-fsdev.c](fsdev/qemu-fsdev.c)
- [fsdev/qemu-fsdev.h](fsdev/qemu-fsdev.h)
- [hw/9pfs/9p-local.c](hw/9pfs/9p-local.c)
- [hw/9pfs/9p-posix-acl.c](hw/9pfs/9p-posix-acl.c)
- [hw/9pfs/9p-synth.c](hw/9pfs/9p-synth.c)
- [hw/9pfs/9p-synth.h](hw/9pfs/9p-synth.h)
- [hw/9pfs/9p-util-freebsd.c](hw/9pfs/9p-util-freebsd.c)
- [hw/9pfs/9p-util.h](hw/9pfs/9p-util.h)
- [hw/9pfs/9p-xattr-user.c](hw/9pfs/9p-xattr-user.c)
- [hw/9pfs/9p-xattr.c](hw/9pfs/9p-xattr.c)
- [hw/9pfs/9p-xattr.h](hw/9pfs/9p-xattr.h)
- [hw/9pfs/9p.c](hw/9pfs/9p.c)
- [hw/9pfs/9p.h](hw/9pfs/9p.h)
- [hw/9pfs/codir.c](hw/9pfs/codir.c)
- [hw/9pfs/cofile.c](hw/9pfs/cofile.c)
- [hw/9pfs/cofs.c](hw/9pfs/cofs.c)
- [hw/9pfs/coth.c](hw/9pfs/coth.c)
- [hw/9pfs/coth.h](hw/9pfs/coth.h)
- [hw/9pfs/coxattr.c](hw/9pfs/coxattr.c)
- [hw/9pfs/trace-events](hw/9pfs/trace-events)
- [hw/9pfs/virtio-9p-device.c](hw/9pfs/virtio-9p-device.c)
- [hw/9pfs/virtio-9p.h](hw/9pfs/virtio-9p.h)
- [hw/9pfs/xen-9p-backend.c](hw/9pfs/xen-9p-backend.c)
- [hw/audio/lm4549.c](hw/audio/lm4549.c)
- [hw/audio/pl041.c](hw/audio/pl041.c)
- [hw/char/terminal3270.c](hw/char/terminal3270.c)
- [hw/char/virtio-console.c](hw/char/virtio-console.c)
- [hw/s390x/3270-ccw.c](hw/s390x/3270-ccw.c)
- [hw/usb/bus.c](hw/usb/bus.c)
- [hw/usb/ccid-card-emulated.c](hw/usb/ccid-card-emulated.c)
- [hw/usb/ccid-card-passthru.c](hw/usb/ccid-card-passthru.c)
- [hw/usb/ccid.h](hw/usb/ccid.h)
- [hw/usb/desc-msos.c](hw/usb/desc-msos.c)
- [hw/usb/desc.c](hw/usb/desc.c)
- [hw/usb/desc.h](hw/usb/desc.h)
- [hw/usb/dev-audio.c](hw/usb/dev-audio.c)
- [hw/usb/dev-hid.c](hw/usb/dev-hid.c)
- [hw/usb/dev-hub.c](hw/usb/dev-hub.c)
- [hw/usb/dev-mtp.c](hw/usb/dev-mtp.c)
- [hw/usb/dev-network.c](hw/usb/dev-network.c)
- [hw/usb/dev-serial.c](hw/usb/dev-serial.c)
- [hw/usb/dev-smartcard-reader.c](hw/usb/dev-smartcard-reader.c)
- [hw/usb/dev-wacom.c](hw/usb/dev-wacom.c)
- [hw/usb/host-libusb.c](hw/usb/host-libusb.c)
- [hw/usb/quirks-ftdi-ids.h](hw/usb/quirks-ftdi-ids.h)
- [hw/usb/redirect.c](hw/usb/redirect.c)
- [hw/usb/u2f-emulated.c](hw/usb/u2f-emulated.c)
- [include/chardev/char-fd.h](include/chardev/char-fd.h)
- [include/chardev/char-fe.h](include/chardev/char-fe.h)
- [include/chardev/char-io.h](include/chardev/char-io.h)
- [include/chardev/char.h](include/chardev/char.h)
- [include/hw/s390x/3270-ccw.h](include/hw/s390x/3270-ccw.h)
- [include/hw/usb/hid.h](include/hw/usb/hid.h)
- [include/qemu/audio-capture.h](include/qemu/audio-capture.h)
- [include/qemu/audio.h](include/qemu/audio.h)
- [include/qemu/event_notifier.h](include/qemu/event_notifier.h)
- [include/qemu/throttle-options.h](include/qemu/throttle-options.h)
- [include/qemu/xattr.h](include/qemu/xattr.h)
- [stubs/qmp-command-available.c](stubs/qmp-command-available.c)
- [stubs/qmp-quit.c](stubs/qmp-quit.c)
- [tests/audio/test-audio.c](tests/audio/test-audio.c)
- [tests/unit/test-char.c](tests/unit/test-char.c)
- [util/event_notifier-posix.c](util/event_notifier-posix.c)
- [util/event_notifier-win32.c](util/event_notifier-win32.c)

</details>



This page covers detailed implementations and mechanisms for USB host controllers and device emulation, audio system backends and codecs, character device backends, input devices, SPI/SSI controllers, and 9p file sharing in the QEMU codebase.

---

## USB Subsystem

QEMU's USB implementation comprises a hierarchy of software components that emulate USB host controllers, USB devices, and the USB bus itself. The system supports legacy and modern USB standards with sophisticated device redirection.

### USB Host Controller Emulation (HCD)

QEMU includes multiple USB host controller drivers implementing different USB specifications:

- **UHCI and OHCI (USB 1.1):** 
  Legacy controllers supported with implementations in `hw/usb/hcd-uhci.c` and `hw/usb/hcd-ohci.c`. OHCI uses Endpoint Descriptors (EDs) and Transfer Descriptors (TDs) for managing USB transfers.

- **EHCI (USB 2.0):** 
  Implements Enhanced Host Controller Interface supporting high-speed (480 Mbps) USB. The EHCI driver manages asynchronous and periodic schedules with a state machine handling queue heads and transfer descriptors.

- **xHCI (USB 3.0):** 
  Supports SuperSpeed USB with a modern architecture.

The USB bus is implemented in `hw/usb/bus.c`, routing packets between the host controller and USB devices.

### USB Device Emulation

`USBDevice` objects model USB gadgets and peripherals. Notable implemented devices include:

- **Mass Storage Devices (MSD):** Wraps SCSI commands within USB protocols, emulating USB flash drives and disks.

- **Media Transfer Protocol (MTP):** Uses the host filesystem for media exchange; MTP state and protocol handling is in `hw/usb/dev-mtp.c` [hw/usb/dev-mtp.c:1-212]().

- **Host USB Passthrough:** Uses `libusb` to redirect physical host USB device endpoints transparently into guest VMs via `USBHostDevice` [hw/usb/host-libusb.c:63-153]().

---

### USB Data Flow Overview

```mermaid
flowchart TD
    subgraph "Guest VM"
        GDriver["Guest USB Driver"]
        GMem["Guest Memory (Descs, Buffers)"]
    end

    subgraph "QEMU USB Host Controller (e.g., EHCI)"
        HCD_SM["EHCI State Machine"]
        HCD_DMA["pci_dma_read helper"]
    end

    subgraph "QEMU USB Bus"
        USB_Handle["usb_handle_packet()"]
    end

    subgraph "USB Device Side"
        USB_Device["usb_msd_handle_data() / usb_mtp_handle()"]
        SCSI_Layer["SCSI Emulation"]
    end

    GDriver -->|"Prepares TD/QH"| GMem
    HCD_SM -->|"Fetch QH Entry" | HCD_DMA
    HCD_DMA -->|"Reads TD,QH from Guest Memory"| GMem
    HCD_SM -->|"usb_packet_setup() calls"| USB_Handle
    USB_Handle -->|"Invokes Device Callbacks"| USB_Device
    USB_Device -->|SCSI Wrapped Commands| SCSI_Layer
```

This data flow describes how the guest constructs USB transaction descriptors, which the emulated host controller interprets with DMA helpers to emulate USB transfers into device emulators such as mass storage or MTP.

**Sources:** [hw/usb/bus.c:1-100](), [hw/usb/dev-mtp.c:1-212](), [hw/usb/host-libusb.c:63-153]()

---

## Audio Subsystem

The audio emulation in QEMU consists of device frontends that model guest-visible audio controllers and a modular backend system that interfaces to host audio services.

### Audio Backends

Audio outputs and inputs use backends in the `audio/` directory, supporting ALSA, PulseAudio, SDL, Jack, CoreAudio, DSound, Pipewire, Spice, OSS, and more. Backends are managed by the `AudioBackend` object model.

The main audio core in `audio/audio.c` manages backend enumeration, default device creation, and driver selection:

- Driver priorities are defined by the `audio_prio_list` that respects compile-time configuration [audio/audio.c:17-25]().

- Functions like `audio_init()`, `audio_create_default_audiodevs()`, and `audio_get_default_audio_be()` handle backend instantiation and selection [audio/audio.c:65-140]().

##### Audio Backend Initialization Logic

```mermaid
graph TD
    load_config["Read Config Driver List"]
    foreach_driver["For each driver in priority list"]
    check_class["audio_be_class_by_name(driver)"]
    create_devs["Create Audiodev Object"]
    call_audio_init["audio_init(dev)"]
    store_default["Store default backend"]

    load_config --> foreach_driver --> check_class
    check_class -->|Found| create_devs --> call_audio_init -->|Success| store_default
    check_class -->|Not found| foreach_driver
```

**Sources:** [audio/audio.c:17-140]()

---

### Audio Controllers

- **Intel High Definition Audio (HDA):** Implements standard Intel HDA controller logic managing streams and codecs.

- **AC97:** Older audio standard.

- **Virtio-Sound:** Paravirtualized audio device with virtqueues.

---

### Audio Mixing and Voice Models

Audio internal structures span hardware voices (`HWVoiceOut`/`HWVoiceIn`) and software voices (`SWVoiceOut`/`SWVoiceIn`), with complex sample rate conversion, buffering, and callback mechanisms defined in `audio/audio_int.h`.

Memory buffers and resampling structures manage conversions between guest sample rates and host backend formats [audio/audio_int.h:58-125]().

**Sources:** [audio/audio_int.h:58-125]()

---

### PulseAudio Backend Example

`paaudio.c` illustrates a backend connecting audio streams to PulseAudio:

- Uses `pa_threaded_mainloop` and `pa_context` for thread-safe operations [audio/paaudio.c:19-26]().

- Implements buffer peek/read and write callbacks with locking [audio/paaudio.c:87-140]().

- Handles stream state and error conditions robustly [audio/paaudio.c:53-85]().

**Sources:** [audio/paaudio.c:19-140]()

---

## Character Device Backends (Chardev)

Character devices provide abstraction for serial ports, consoles, and network connections. They allow guest I/O redirection over sockets, terminals, or files.

### Socket Character Devices

The socket chardev backend (`chardev/char-socket.c`) manages TCP connections asynchronously, with automatic reconnect logic, state transitions, and frame parsing for protocols like Telnet.

- The `SocketChardev` structure holds socket state, reconnect timers, and I/O buffers.

- Key functions include `tcp_chr_write()`, `tcp_chr_read_poll()`, and reconnect scheduling [chardev/char-socket.c:109-153]().

- Telnet command handling copes with IAC sequences internally [chardev/char-socket.c:155-190]().

**Sources:** [chardev/char-socket.c:109-190]()

---

### Character Device Core Functions

The core chardev management layer (`chardev/char.c`) handles write locking, event propagation, and buffering.

- `qemu_chr_write()` performs buffered writes with retry on `EAGAIN` [chardev/char-c:196-228]().

- Logging is integrated via `qemu_chr_write_log()` [chardev/char.c:132-143]().

- Backend classes implement backend-specific read/write behaviors.

**Sources:** [chardev/char.c:132-228]()

---

## Input Devices

Input devices such as keyboards, mice, and tablets interface with guests via USB or PS/2 emulation.

### Key Components

- **PS/2 Controller:** Emulates the i8042 chip handling scancodes queues (`PS2Queue`) and device state.

- **HID Devices:** USB Human Interface Devices including keyboards, mice, tablets.

- UI frontends inject input events (e.g., VNC, GTK) which are routed through the core input layer (`ui/input.c`) identifying an active `QemuInputHandler` for each event type and forwarding events to appropriate input device models (PS2, HID).

---

### Input Event Routing Diagram

```mermaid
graph LR
    subgraph "UI Frontends"
        VNC["VNC Key Event"]
        GTK["GTK Key Event"]
    end

    subgraph "Core Input System (ui/input.c)"
        QemuInputEvent["QemuInputEvent"]
        QemuInputHandlerState["QemuInputHandlerState"]
    end

    subgraph "Emulated Devices"
        PS2Keyboard["PS2KbdState"]
        HIDDevice["HIDState"]
    end

    VNC --> QemuInputEvent
    GTK --> QemuInputEvent
    QemuInputEvent -->|"qemu_input_find_handler()"| QemuInputHandlerState
    QemuInputHandlerState -->|"handler->event()"| PS2Keyboard
    QemuInputHandlerState -->|"handler->event()"| HIDDevice
```

---

## SPI/SSI Controllers and Flash Memory

QEMU includes emulation for SPI/SSI controllers such as the ASPEED SMC (Flash Controller) used on AST2400 systems:

- The driver emulates SPI registers, command modes, and DMA for SPI flash devices.

- It manages internal states including command processing, DMA transfers, and interrupt signaling.

---

## 9pfs File Sharing

QEMU implements 9p virtio file sharing to enable host-guest filesystem sharing:

- The virtio-9p backend handles the 9p protocol (`hw/9pfs/9p.c`), managing protocol encoding/decoding and message dispatch [hw/9pfs/9p.c:58-82]().

- Local filesystem operations are handled via callbacks in `hw/9pfs/9p-local.c` which use POSIX syscalls and extended attributes for guests' filesystem views [hw/9pfs/9p-local.c:61-101]().

- The overall 9p protocol is defined in `hw/9pfs/9p.h` [hw/9pfs/9p.h:13-82]().

### 9pfs Access Flow

```mermaid
flowchart LR
    Virtio9pBackend["Virtio 9p backend"]
    ProtocolHandler["9p Protocol Handling"]
    LocalFSOps["POSIX Local FS Ops"]
    GuestKernel["Guest Virtio FS Kernel driver"]

    GuestKernel -->|"Virtio Queue"| Virtio9pBackend
    Virtio9pBackend --> ProtocolHandler
    ProtocolHandler --> LocalFSOps
    LocalFSOps -->|Filesystem syscall| HostFS["Host Filesystem"]
    HostFS -->|Results| LocalFSOps
    LocalFSOps --> ProtocolHandler
    ProtocolHandler --> Virtio9pBackend
    Virtio9pBackend --> GuestKernel
```

**Sources:** [hw/9pfs/9p.c:58-82](), [hw/9pfs/9p-local.c:61-101](), [hw/9pfs/9p.h:13-82]()

---

# Summary

This page detailed critical components in QEMU related to external device emulation and I/O:

- USB host controllers and USB device models, including host passthrough and MTP.

- Audio backends coordinating software/hardware voice mixing, interfacing to host audio subsystems.

- Character device backends enabling serial, console, and networked communication.

- Input device event routing from UI frontends to device emulators.

- SPI/SSI flash controller emulation for embedded platforms.

- 9p based file sharing mechanisms enabling host-guest shared resources with POSIX semantics.

---

# References to Key Source Files

| Subsystem                | Key Files / Line Ranges                             |
| ------------------------ | -------------------------------------------------- |
| USB                      | `hw/usb/bus.c:1-100`, `hw/usb/dev-mtp.c:1-212`, `hw/usb/host-libusb.c:63-153` |
| Audio                    | `audio/audio.c:17-140`, `audio/audio_int.h:58-125`, `audio/paaudio.c:19-140` |
| Chardev (Sockets)         | `chardev/char-socket.c:109-190`, `chardev/char.c:132-228`                       |
| Input Devices             | Various in `ui/input.c`, `hw/input/*`              |
| 9pfs                     | `hw/9pfs/9p.c:58-82`, `hw/9pfs/9p-local.c:61-101`, `hw/9pfs/9p.h:13-82`         |

Sources: [hw/usb/dev-mtp.c:1-212](), [hw/usb/host-libusb.c:63-153](), [audio/audio.c:17-140](), [audio/audio_int.h:58-125](), [audio/paaudio.c:19-140](), [chardev/char-socket.c:109-190](), [chardev/char.c:132-228](), [hw/9pfs/9p.c:58-82](), [hw/9pfs/9p-local.c:61-101](), [hw/9pfs/9p.h:13-82]()

---

# Page: CXL and Advanced Memory Devices

# CXL and Advanced Memory Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/devices/cxl.rst](docs/system/devices/cxl.rst)
- [hw/acpi/cxl-stub.c](hw/acpi/cxl-stub.c)
- [hw/acpi/cxl.c](hw/acpi/cxl.c)
- [hw/cxl/cxl-cdat.c](hw/cxl/cxl-cdat.c)
- [hw/cxl/cxl-component-utils.c](hw/cxl/cxl-component-utils.c)
- [hw/cxl/cxl-device-utils.c](hw/cxl/cxl-device-utils.c)
- [hw/cxl/cxl-events.c](hw/cxl/cxl-events.c)
- [hw/cxl/cxl-host-stubs.c](hw/cxl/cxl-host-stubs.c)
- [hw/cxl/cxl-host.c](hw/cxl/cxl-host.c)
- [hw/cxl/cxl-mailbox-utils.c](hw/cxl/cxl-mailbox-utils.c)
- [hw/cxl/meson.build](hw/cxl/meson.build)
- [hw/cxl/switch-mailbox-cci.c](hw/cxl/switch-mailbox-cci.c)
- [hw/mem/cxl_type3.c](hw/mem/cxl_type3.c)
- [hw/mem/cxl_type3_stubs.c](hw/mem/cxl_type3_stubs.c)
- [hw/pci-bridge/cxl_downstream.c](hw/pci-bridge/cxl_downstream.c)
- [hw/pci-bridge/cxl_root_port.c](hw/pci-bridge/cxl_root_port.c)
- [hw/pci-bridge/cxl_upstream.c](hw/pci-bridge/cxl_upstream.c)
- [hw/pci-bridge/pci_expander_bridge.c](hw/pci-bridge/pci_expander_bridge.c)
- [include/hw/acpi/cxl.h](include/hw/acpi/cxl.h)
- [include/hw/cxl/cxl.h](include/hw/cxl/cxl.h)
- [include/hw/cxl/cxl_cdat.h](include/hw/cxl/cxl_cdat.h)
- [include/hw/cxl/cxl_component.h](include/hw/cxl/cxl_component.h)
- [include/hw/cxl/cxl_device.h](include/hw/cxl/cxl_device.h)
- [include/hw/cxl/cxl_events.h](include/hw/cxl/cxl_events.h)
- [include/hw/cxl/cxl_host.h](include/hw/cxl/cxl_host.h)
- [include/hw/cxl/cxl_mailbox.h](include/hw/cxl/cxl_mailbox.h)
- [include/hw/cxl/cxl_pci.h](include/hw/cxl/cxl_pci.h)
- [include/hw/cxl/cxl_port.h](include/hw/cxl/cxl_port.h)
- [include/hw/pci-bridge/cxl_downstream_port.h](include/hw/pci-bridge/cxl_downstream_port.h)
- [include/hw/pci-bridge/cxl_upstream_port.h](include/hw/pci-bridge/cxl_upstream_port.h)
- [qapi/cxl.json](qapi/cxl.json)

</details>



Compute Express Link (CXL) is an open standard interconnect for high-speed CPU-to-device and CPU-to-memory communication, built on the PCIe physical and electrical interface. QEMU provides emulation for CXL 2.0+ topologies, focusing on Type 3 memory expansion devices, host bridges, and switches `[docs/system/devices/cxl.rst:1-20]()`.

## Architectural Overview

CXL emulation in QEMU is structured around the PCIe subsystem, extending it with CXL-specific Designated Vendor Specific Extended Capabilities (DVSECs) and Component Registers `[docs/system/devices/cxl.rst:13-21]()`.

### Component Hierarchy

1.  **CXL Fixed Memory Window (CFMW):**  
    Represents a static host physical address (HPA) range defined in the ACPI CEDT table, routed to specific CXL Host Bridges. CFMWs are configured as `CXLFixedWindow` objects, each managing memory interleaving and target host bridges `[include/hw/cxl/cxl.h:41-54]()`, `[hw/cxl/cxl-host.c:25-117]()`.
2.  **CXL Host Bridge (PXB-CXL):**  
    An extension of the PCI Expander Bridge (`PXBDev`) that incorporates CXL Host Bridge Component Registers (CHBCR). It serves as the root of the CXL hierarchy in QEMU, handling address decoding and HDM routing `[hw/pci-bridge/pci_expander_bridge.c:57-219]()`.
3.  **CXL Root Port:**  
    A PCIe Root Port variant supporting CXL-specific DVSEC and Component Register BARs. It mediates downstream connections towards CXL devices `[docs/system/devices/cxl.rst:112-118]()`.
4.  **CXL Switch:**  
    Composed of an Upstream Port (`cxl-upstream`) and multiple Downstream Ports (`cxl-downstream`), with upstream ports managing HDM decoder logic for routing CXL memory transactions `[hw/pci-bridge/cxl_upstream.c:1-109]()`.
5.  **CXL Type 3 Device:**  
    A memory expander device implementing the `MemoryDevice` interface for volatile/persistent attached memory (HDM). It includes HDM decoders translating host physical addresses into device physical addresses, and provides extensive event logging and configuration via mailboxes `[hw/mem/cxl_type3.c:1-157]()`.  

Sources: `[include/hw/cxl/cxl.h:30-62]()`, `[hw/pci-bridge/pci_expander_bridge.c:57-219]()`, `[hw/pci-bridge/cxl_upstream.c:1-109]()`, `[hw/mem/cxl_type3.c:1-157]()`

### Data Flow and Address Translation

Memory transactions targeting CXL memory pass through several stages that perform interleaving and address mapping:

1.  **Level 1 — Host Level (CFMW):**  
    The CFMW determines which host bridge receives the memory transaction based on the HPA. Each CFMW handles configuration such as interleave granularity and target host bridges `[hw/cxl/cxl-host.c:25-117]()`.

2.  **Level 2 — Host Bridge/Switch Level (HDM Decoders):**  
    The host bridge’s and upstream ports’ HDM decoders decode the address to route the transaction to the correct downstream port or endpoint, using interleave ways and granularity `[hw/cxl/cxl-host.c:152-192]()`, `[hw/cxl/cxl-component-utils.c:17-62]()`, `[hw/pci-bridge/pci_expander_bridge.c:195-205]()`.
    
3.  **Level 3 — Device Level (Type 3 Device HDM Decoder):**  
    The Type 3 device’s HDM decoder translates the host physical address (HPA) to a device physical address (DPA) for device internal memory access and management `[hw/mem/cxl_type3.c:1-220]()`.

Sources: `[hw/cxl/cxl-host.c:25-192]()`, `[hw/cxl/cxl-component-utils.c:17-62]()`, `[hw/mem/cxl_type3.c:1-220]()`

### System Topology to Code Mapping

This diagram connects the logical CXL system topology as understood in natural language and ACPI/firmware views, to the corresponding QEMU device classes and structures:

```mermaid
graph TD
    subgraph "System Physical Address Space"
        CFMW["CXL Fixed Memory Window\n(CXLFixedWindow)"]
    end

    subgraph "Host Bridge Layer"
        PXB["PXB-CXL Host Bridge\n(CXLHost)"]
        CHBCR["Host Bridge Component Registers\n(CXLComponentState)"]
    end

    subgraph "Switch Layer"
        USP["CXL Upstream Port\n(CXLUpstreamPort)"]
        DSP["CXL Downstream Port\n(CXLDownstreamPort)"]
    end

    subgraph "Endpoint Layer"
        T3["CXL Type 3 Memory Device\n(CXLType3Dev)"]
        DState["Device State\n(CXLDeviceState)"]
        MBox["Mailbox Interface\n(CXLCCI)"]
    end

    CFMW -- "Routes memory to" --> PXB
    PXB -- "Contains component regs." --> CHBCR
    PXB -- "Connects upstream port" --> USP
    USP -- "Routes downstream to" --> DSP
    DSP -- "Connects to" --> T3
    T3 -- "Manages device state" --> DState
    DState -- "Implements mailbox" --> MBox

    style CFMW stroke-dasharray: 5 5
```

Sources: `[include/hw/cxl/cxl.h:30-62]()`, `[include/hw/cxl/cxl_device.h:145-182]()`, `[docs/system/devices/cxl.rst:160-170]()`


---

## CXL Type 3 Memory Devices

The `CXLType3Dev` emulates a CXL Type 3 memory expander device. These devices expose memory (both volatile and persistent) to the host with support for hardware-managed Device Physical Address (DPA) translation `[hw/mem/cxl_type3.c:1-19]()`.

### Key Components

- **HDM (Host-Defined Memory) Decoders:**  
  Held inside the `CXLComponentState`, HDM decoders translate incoming HPAs to DPAs, supporting interleaving, masking, and region mapping `[include/hw/cxl/cxl_component.h:131-160]()`.
  
- **CDAT (Coherent Device Attribute Table):**  
  This ACPI-like table is constructed dynamically based on the memory regions exposed by the device (volatile and persistent). It comprises latency, bandwidth, and type descriptors as per CXL spec `[hw/mem/cxl_type3.c:56-157]()`.
  
- **Event Logs:**  
  The device supports multiple event log types such as Informational, Warning, Failure, and Fatal. QEMU allows injecting events via QMP commands like `cxl-inject-general-media-event` defined in `qapi/cxl.json` `[qapi/cxl.json:119-130]()`.

Sources: `[hw/mem/cxl_type3.c:1-157]()`, `[include/hw/cxl/cxl_component.h:131-160]()`, `[qapi/cxl.json:119-130]()`

### Register Layout

CXL devices use a complex MMIO register layout defined by the specification:

- **Device Capability Array Register:**  
  Located at offset 0 in the device BAR, enumerates the capabilities `[include/hw/cxl/cxl_device.h:56-57]()`.
- **Mailbox Registers:**  
  Handle the mailbox command interface between host and device `[include/hw/cxl/cxl_device.h:81-89]()`.
- **Component Registers:**  
  Manage HDM decoders, RAS (Reliability, Availability, and Serviceability), security, and link capabilities `[include/hw/cxl/cxl_component.h:79-118]()`.

The emulation follows CXL specification register offsets and expected behavior closely, such as the mailbox size of 2 KiB payload `[include/hw/cxl/cxl_device.h:81-88]()`.

Sources: `[hw/mem/cxl_type3.c:1-40]()`, `[include/hw/cxl/cxl_device.h:19-58]()`, `[include/hw/cxl/cxl_component.h:34-72]()`


---

## Mailbox Interface and Command Execution

The CXL Mailbox is the main control interface used for configuration and command exchange between host software and CXL devices. In QEMU, this interface is implemented primarily by the `CXLCCI` structure (`Component Command Interface`) `[include/hw/cxl/cxl_device.h:145-157]()`.

### Command Handling Flow

1. **Doorbell Write:**  
   Guest software writes to the mailbox control register `CXL_DEV_MAILBOX_CTRL` setting the doorbell bit to indicate a command pending `[hw/cxl/cxl-device-utils.c:186-187]()`.
   
2. **Dispatch to Handler:**  
   The mailbox register write handler parses the command opcode and command set, looks up the corresponding command handler function in `cxl_cmd_set[][]` and invokes it `[hw/cxl/cxl-device-utils.c:188-208]()`.
   
3. **Execute Handler:**  
   Command handlers, e.g. `cmd_identify_memory_device` or `cmd_events_get_records`, process the input payload, perform device-specific operations (including memory or event log management), and prepare the output payload `[hw/cxl/cxl-mailbox-utils.c:40-133]()`.
   
4. **Completion and Status Update:**  
   After execution, the mailbox status register return code (`RC`) is updated accordingly, and the doorbell bit cleared, signaling the guest that the command is complete `[hw/cxl/cxl-device-utils.c:210-225]()`.
   
Sources: `[hw/cxl/cxl-device-utils.c:155-225]()`, `[hw/cxl/cxl-mailbox-utils.c:40-133]()`, `[include/hw/cxl/cxl_device.h:145-157]()`

### Mailbox Command Processing Logic

```mermaid
sequenceDiagram
    participant G as Guest Driver
    participant M as mailbox_reg_write
    participant C as CXLCCI (Command Set Lookup)
    participant H as Command Handler (e.g. cmd_events_get_records)

    G->>M: Write CXL_DEV_MAILBOX_CMD (Opcode+Params)
    G->>M: Write CXL_DEV_MAILBOX_CTRL (Doorbell=1)
    M->>C: Lookup Handler [Set][Opcode]
    C->>H: Execute(cmd, payload_in, len_in)
    H->>H: Process Command Logic
    H-->>C: Return CXLRetCode & Output Payload
    C-->>M: Update Mailbox Output & Length
    M->>G: Clear Doorbell, Set Status RC
```

Sources: `[hw/cxl/cxl-device-utils.c:155-225]()`, `[hw/cxl/cxl-mailbox-utils.c:40-133]()`, `[include/hw/cxl/cxl_device.h:145-157]()`


---

## CXL Host Bridge and Interleaving

The `PXB-CXL` host bridge adapts the generic PCI Expander Bridge model to provide the CXL-specific features, including the configuration of HDM decoders that route memory accesses to the appropriate downstream ports or Type 3 devices.

### HDM Decoder Logic

- **Interleave Ways Encoding:**  
  The interleave ways indicate the number of target ports used for interleaving (1, 2, 4, ... up to 32). This encoding/decoding is implemented by `cxl_decoder_count_enc()` and `cxl_decoder_count_dec()` functions that translate numeric counts to register-encoded values `[hw/cxl/cxl-component-utils.c:16-57]()`.
  
- **Interleave Granularity:**  
  The memory chunk size for interleaving ranged from 256 bytes to 16 KiB is encoded and decoded accordingly `[hw/cxl/cxl-component-utils.c:59-62]()`.
  
- **HDM Decoder Registers:**  
  For each decoder, base address, size, control registers, and target lists specify address matching and routing `[hw/cxl/cxl-component-utils.c:152-192]()`.
  
Sources: `[hw/cxl/cxl-component-utils.c:16-62]()`, `[hw/cxl/cxl-component-utils.c:152-192]()`

### Target Resolution Process

The function `cxl_hdm_find_target` implements the HDM decoder matching process to find the target downstream port for a given memory address:

1. Iterates over all HDM decoders to find one whose base/size range includes the memory address.
2. Checks if the decoder is enabled (committed).
3. If found, calculates `target_idx` from the interleave granularity (IG) and interleave ways (IW).
4. Extracts the target port ID from the decoder's target list register values.

This logic is used within the host bridge and upstream port to dispatch memory requests properly `[hw/cxl/cxl-host.c:152-192]()`, `[hw/cxl/cxl-component-utils.c:153-189]()`.

Sources: `[hw/cxl/cxl-host.c:152-192]()`, `[hw/cxl/cxl-component-utils.c:153-189]()`


---

## Implementation Files Summary

| Component             | Header File                      | Implementation File              |
|-----------------------|---------------------------------|---------------------------------|
| Core Structures       | `include/hw/cxl/cxl.h`          | N/A                             |
| Component Registers   | `include/hw/cxl/cxl_component.h`| `hw/cxl/cxl-component-utils.c`  |
| Device Registers      | `include/hw/cxl/cxl_device.h`   | `hw/cxl/cxl-device-utils.c`     |
| Mailbox Handlers      | `include/hw/cxl/cxl_mailbox.h`  | `hw/cxl/cxl-mailbox-utils.c`    |
| Type 3 Memory Device  | N/A                             | `hw/mem/cxl_type3.c`             |
| Host Bridge           | `include/hw/cxl/cxl_host.h`     | `hw/cxl/cxl-host.c`             |
| ACPI Support          | `include/hw/acpi/cxl.h`         | `hw/acpi/cxl.c`                 |

Sources: `[hw/cxl/meson.build:1-13]()`

---

# Page: QOM Object Model and qdev

# QOM Object Model and qdev

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/tpm/Kconfig](backends/tpm/Kconfig)
- [backends/tpm/tpm_emulator.c](backends/tpm/tpm_emulator.c)
- [backends/tpm/tpm_int.h](backends/tpm/tpm_int.h)
- [backends/tpm/tpm_ioctl.h](backends/tpm/tpm_ioctl.h)
- [backends/tpm/tpm_passthrough.c](backends/tpm/tpm_passthrough.c)
- [backends/tpm/tpm_util.c](backends/tpm/tpm_util.c)
- [backends/tpm/trace-events](backends/tpm/trace-events)
- [crypto/der.c](crypto/der.c)
- [crypto/der.h](crypto/der.h)
- [hw/core/bus.c](hw/core/bus.c)
- [hw/core/hotplug.c](hw/core/hotplug.c)
- [hw/core/qdev-properties-system.c](hw/core/qdev-properties-system.c)
- [hw/core/qdev-properties.c](hw/core/qdev-properties.c)
- [hw/core/qdev.c](hw/core/qdev.c)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [include/system/tpm_util.h](include/system/tpm_util.h)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-crypto-der.c](tests/unit/test-crypto-der.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



This section describes the QEMU Object Model (QOM) layer implemented primarily in `qom/object.c` and related headers, and the qdev device layer implemented in `hw/core/qdev.c` and its supporting files. These subsystems form the fundamental infrastructure underpinning all device emulation in QEMU, providing mechanisms for type registration, object creation, property management, device buses, and runtime device configuration and hotplugging.

---

## 7.6.1 Overview and Purpose

The QOM (QEMU Object Model) provides a type system and object infrastructure akin to an object-oriented programming model in C. It supports:

- **Type definition and registration:** Dynamic, hierarchical type registration.
- **Objects and classes:** Objects have associated classes (types) with size and initialization methods.
- **Properties:** Reflection-style properties with getters, setters, and property introspection.
- **Interfaces:** Support for interfaces that types can implement for polymorphism.

The **qdev device layer** builds on QOM to provide:

- **Device model abstraction:** Devices are QOM types inheriting from `DeviceState`.
- **Dynamic device configuration:** Devices expose typed properties that can be set before and after device realization.
- **Bus architecture:** Devices are composed into buses, which manage hierarchical device relationships.
- **Device hotplug:** Facilities enable devices to be added or removed at runtime.

Together, these systems enable QEMU to instantiate complex hardware models at runtime, provide standardized configuration interfaces, and dynamically handle device lifecycles in a uniform model.

Sources: `qom/object.c:1-81`(), `include/qom/object.h:1-162`()

---

## 7.6.2 The QEMU Object Model (QOM)

### Type System

At the core of QOM is the `TypeImpl` struct representing a type registered in the system. This is opaque to user code but is referenced via the `Type` typedef (`[include/qom/object.h:20-21]()`).

- **Name and parent:** Each type has a string name and optional parent type to form a type hierarchy (`[qom/object.c:53-81]()`).
- **Size information:** Class and instance sizes for allocation (`[qom/object.c:57-60]()`).
- **Initialization callbacks:** Class and instance init/finalize functions (`[qom/object.c:62-69]()`).
- **Flags:** Abstract types cannot be instantiated; secure types have special properties (`[qom/object.c:71-72]()`).
- **Interfaces:** Types can implement multiple interfaces (`[qom/object.c:79-80]()`).

Types are registered through `type_register_static()` or `type_register_internal()`, validating names and storing them in a global hash table for lookup (`[qom/object.c:85-184]()`).

### Objects and Classes

An `Object` is an instance of a QOM type. Its first member is a pointer to an `ObjectClass` (the type's class structure), enabling runtime identification and dispatch (`[include/qom/object.h:154-162]()`).

- **Reference counting:** The `ref` field tracks references (`[include/qom/object.h:160]()`).
- **Properties:** Per-object property hash table (`[include/qom/object.h:159]()`).
- **Parent:** Pointer to parent object in hierarchical composition (`[include/qom/object.h:161]()`).

The corresponding `ObjectClass` contains type information and a list of properties (`[include/qom/object.h:128-140]()`).

Classes hold:

- Its `Type` (`[include/qom/object.h:131]()`).
- Interface implementations (`[include/qom/object.h:132]()`).
- Property metadata (`[include/qom/object.h:139]()`).
- Unparenting callback to clean up references on object removal (`[include/qom/object.h:137]()`).

### Object Creation and Initialization

Objects are created by invoking `object_new()` or `object_new_with_class()` with a type name or class pointer. This triggers:

- Memory allocation of the type's `instance_size`.
- Calls to `instance_init` and subsequent post-init callbacks.
- Proper setup of class and instance fields.

This design mimics C++/GObject-like object systems but implements them in pure C.

### Properties

QOM supports properties as named fields or computed attributes on objects, enabling reflective access and flexible configuration (`[include/qom/object.h:31-101]()`).

A `ObjectProperty` contains:

- Name and type string (`[include/qom/object.h:91-92]()`).
- Description (`[include/qom/object.h:93]()`).
- Getter and setter callbacks (`ObjectPropertyAccessor`) (`[include/qom/object.h:94-95]()`).
- Resolve and release callbacks for link-type properties (`[include/qom/object.h:96-97]()`).
- An optional default value stored as a `QObject` (`[include/qom/object.h:100]()`).

Properties are added to an object class and can be accessed or mutated dynamically via their name strings.

### Interfaces

Types can implement interfaces — contracts specifying method callbacks — registered alongside the type info. This enables polymorphism and "mix-in" style behavior beyond single inheritance.

### Object Path Resolution

Objects can be looked up via hierarchical paths, supporting nested object graphs, which is fundamental to device composition (`[qom/qom-qmp-cmds.c:31-45]()`).

### QOM Dataflow and Core Functions Mermaid Diagram

```mermaid
flowchart TD
    A["TypeInfo"] --> B["type_register_static()"]
    B --> C["TypeImpl(type_table)"]

    subgraph ObjectCreation["Object Creation"]
        D["object_new()"]
        D --> E["type_get_by_name()"]
        E -->|found| F["AllocatesObjectinstance"]
        F --> G["instance_init()"]
        G --> H["instance_post_init()"]
        H --> I["ReturnObject*"]
    end

    subgraph PropertyAccess["Property Access"]
        J["object_property_get_qobject()"] --> K["lookupobj->class->properties"]
        K --> L["getcallback"]
        L --> M["returnQObject*"]
    end

    subgraph Interfaces["Interfaces"]
        N["TypeImpl->interfaces[]"]
        N --> O["interfacemethodsresolvedatruntime"]
    end
```

**Explanation:**

- Types are registered with `type_register_static()` creating `TypeImpl` (`[qom/object.c:180-184]()`).
- Objects are created by name using `object_new()`, which looks up the type, allocates memory, and initializes instance.
- Properties are accessed with dynamic lookup and use getter/setter callbacks.
- Interfaces facilitate polymorphic behavior linked with the type.

Sources: `qom/object.c:30-265`(), `include/qom/object.h:14-162`()

---

## 7.6.3 The qdev Device Layer

Building atop QOM, qdev implements the device model used by all emulated devices.

### Device State and Class

A `DeviceState` is a QOM `Object` representing a device instance. Each device has a `DeviceClass` derived from `ObjectClass` with device-specific methods and property definitions.

### Device Creation and Instantiation

Devices are instantiated by:

- Calling `qdev_new(const char *name)`, which internally calls `object_new()` to create an instance of the device type (`[hw/core/qdev.c:148-151]()`).
- Devices can also be instantiated via `qdev_try_new()` which returns NULL if the type is not found or not loaded (`[hw/core/qdev.c:153-160]()`).

### Device Properties

- qdev extends QOM properties for devices, providing typed property accessors.
- Properties can be fields, enums, bitsets, or specialized types.
- Property setters enforce conditions such as blocking modifications after device realization (`[hw/core/qdev-properties.c:31-41]()`).
- Various accessors and setters exist for different properties, e.g., enum, bit, bit64, drive, etc. (`[hw/core/qdev-properties.c:102-227]()`).

### Device Parent Buses and Composition

Devices reside on **buses**, each bus is also a device-like object (`BusState`) that holds child devices.

Key qdev functions:

- `qdev_set_parent_bus(DeviceState *dev, BusState *bus, Error **errp)` (`[hw/core/qdev.c:109-146]()`)
  - Links a device to a bus (`[hw/core/qdev.c:134]()`).
  - Checks address validity and handles ownership and reference counting (`[hw/core/qdev.c:116-135]()`).
  - Calls bus child add/remove operations (`[hw/core/qdev.c:132-136]()`).
- Bus children are tracked with `BusChild` structs, enabling enumeration and removal (`[hw/core/qdev.c:53-80]()`).

### Realization and Hotplug

Devices have a lifecycle:

- **Not realized:** configuration phase.
- **Realized:** active phase, device is initialized and participating in emulation.

Some properties cannot be changed after realization, enforced by property accessors (`[hw/core/qdev-properties.c:36-39]()`).

Hotplug support:

- Devices can be added or removed dynamically during runtime.
- The device layer tracks hotplug events (`qdev_hot_added`, `qdev_hot_removed`) (`[hw/core/qdev.c:44-45]()`).
- Buses have hotplug handlers to manage the dynamic device tree.

### qdev Device Composition Mermaid Diagram

```mermaid
graph TD
    subgraph Bus["Bus"]
        BUS["BusState"]
        BUS --> CHILDREN["BusChildlist"]
        CHILDREN --> DEVICES["DeviceState"]
    end

    DEVICES -->|parent_bus| BUS

    DeviceState_obj["DeviceState:Object*"]
    BusState_obj["BusState:Object*"]
    DeviceClass_obj["DeviceClass:ObjectClass*"]
    BusClass_obj["BusClass:ObjectClass*"]

    DEVICE_CREATION["qdev_new()"]
    DEVICE_CREATION --> DeviceState_obj

    QDEV_SET_PARENT_BUS["qdev_set_parent_bus()"]
    QDEV_SET_PARENT_BUS -->|object_ref, add child| BUS

    HOTPLUG_HANDLER["BusProperty:hotplug_handler"]
    BUS --- HOTPLUG_HANDLER

    DeviceProperties["Properties with getter/setter"]
    DEVICES --- DeviceProperties
```

**Diagram Description:**

- Devices (`DeviceState`) are children on a `BusState` (`[hw/core/qdev.c:82-101]()`).
- The bus keeps a list of `BusChild` entries encapsulating each child.
- Devices have an operational lifecycle and expose properties managed via the device layer.
- Devices are created dynamically by `qdev_new()` and linked to buses by `qdev_set_parent_bus()` (`[hw/core/qdev.c:109-151]()`).
- Buses have hotplug handlers supporting dynamic device add/remove.

Sources: `hw/core/qdev.c:30-146`(), `hw/core/bus.c:20-230`()

---

## 7.6.4 Device Properties Mechanism

The device layer reinforces QOM properties with specialized property types and handling semantics.

- Property setters check if the device is realized; many properties cannot change after that point (`[hw/core/qdev-properties.c:31-41]()`).
- Properties can be typed:
  - Enum properties dispatch to underlying enum tables (`[hw/core/qdev-properties.c:102-118]()`).
  - Bit and Bit64 properties manipulate bitfields within device structs (`[hw/core/qdev-properties.c:127-227]()`).
  - Drive properties manage block devices and backends (`[hw/core/qdev-properties-system.c:91-226]()`).
- Helper functions map from object memory offsets to property values (`object_field_prop_ptr`) (`[hw/core/qdev-properties.c:56-61]()`).
- Setters and getters are hooked into the visitor framework (for QAPI serialization).

This enables robust, type-safe property configuration and introspection for devices.

Sources: `hw/core/qdev-properties.c:10-230`(), `include/qom/object.h:31-102`()

---

## 7.6.5 Device Lifecycle and Hotplugging

Devices in QEMU progress through a lifecycle:

- **Construction:** Created by `qdev_new()` (`[hw/core/qdev.c:148-151]()`).
- **Configuration:** Properties are set.
- **Realization:** `qdev_realize()` marks active, running devices.
- **Hotplug:** Devices can be inserted or removed at runtime, handled by the bus hotplug handler chain.
- **Unrealize:** Devices can be taken offline and destroyed.

The device layer maintains flags to track hotplug added (`qdev_hot_added`) and removed (`qdev_hot_removed`) devices for event dispatch (`[hw/core/qdev.c:44-45]()`).

The bus property `hotplug_handler` points to either the bus itself or a specific handler object that implements hotplug event logic. This provides a hook for the upper layers to respond to device tree changes.

Sources: `hw/core/qdev.c:109-146`(), `hw/core/qdev.c:59-80`()

---

## 7.6.6 Summary

The QOM and qdev layers enable a modular, extensible, and dynamic model for device emulation:

- **QOM** lays the groundwork with a flexible type and object system in C.
- **qdev** uses QOM to model devices, properties, buses, and device lifecycle management.
- This infrastructure supports device configuration via command line, QAPI, and runtime hotplug.
- Properties provide typed, introspectable configuration points.
- Buses compose devices into trees with parent-child relationships.
- Hotplug handlers enable dynamic device management.

Understanding these layers is essential for contributing new device models, extending device configuration, or modifying bus/device hotplug behavior.

Sources: `qom/object.c`(), `hw/core/qdev.c`()

---

# References in Codebase

| Feature                  | Key Files & Lines                          |
|--------------------------|-------------------------------------------|
| QOM Type registration     | `qom/object.c:1-265`                      |
| Object and Class structs  | `include/qom/object.h:14-162`             |
| Property definitions      | `include/qom/object.h:31-102`             |
| qdev: device creation     | `hw/core/qdev.c:140-160`                   |
| qdev: set parent bus      | `hw/core/qdev.c:100-146`                   |
| Bus child management      | `hw/core/qdev.c:50-101`                    |
| Bus implementation        | `hw/core/bus.c:20-230`                    |
| qdev properties           | `hw/core/qdev-properties.c:10-230`        |
| QOM Interfaces & commands | `qom/object_interfaces.c:20-230`           |

Sources: `qom/object.c`(), `include/qom/object.h`(), `hw/core/qdev.c`(), `hw/core/bus.c`(), `hw/core/qdev-properties.c`(), `qom/object_interfaces.c`()

---

# Appendix: Glossary

| Term          | Description                                           |
|---------------|-------------------------------------------------------|
| QOM           | QEMU Object Model, dynamic object and type system.   |
| Object        | Instance of a QOM type.                               |
| ObjectClass   | Class/Type metadata for an Object.                   |
| TypeImpl      | Internal representation of a registered type.       |
| DeviceState   | Base object type representing an emulated device.    |
| BusState      | Device that acts as a bus and manages child devices. |
| Property      | Typed, named attribute of an Object, with get/set.   |
| Hotplug       | Runtime insertion/removal of devices.                 |

Sources: `qom/object.c`(), `hw/core/qdev.c`(), `include/qom/object.h`()

---

# Detailed Mermaid Diagram: Bridging Concepts to Code

```mermaid
flowchart TD
    QOM["qom/object.c"] --> |"Registers types, creates Objects"| ObjectModel["Object&ObjectClass"]
    ObjectModel --> PropertySys["include/qom/object.h"]
    PropertySys --> PropertyCode["hw/core/qdev-properties.c"]

    qdev["hw/core/qdev.c"] --> DeviceModel["DeviceState,DeviceClass"]
    DeviceModel --> PropertyCode
    DeviceModel --> BusModel["hw/core/bus.c"]
    BusModel --> HotplugHandler["BusHotplugHandlers"]

    QMP["qom/qom-qmp-cmds.c"] --> ObjectModel
    QMP --> DeviceModel
```

This diagram organizes the layered abstractions:

- The **QOM System** handles type registration and object base structures (`[qom/object.c]()`).
- The **Properties subsystem** provides get/set logic and type-aware property handlers (`[include/qom/object.h]()`, `[hw/core/qdev-properties.c]()`).
- The **qdev device layer** defines device and bus objects, managing device lifecycle and bus hierarchy (`[hw/core/qdev.c]()`, `[hw/core/bus.c]()`).
- The **Hotplug handlers** sit on buses for dynamic device configuration.
- The **QMP layer** interacts with these objects to configure and manage devices externally (`[qom/qom-qmp-cmds.c]()`).

Sources: `qom/object.c`(), `hw/core/qdev.c`(), `hw/core/qdev-properties.c`(), `hw/core/bus.c`(), `qom/qom-qmp-cmds.c`()

---

# End of 7.6 QOM Object Model and qdev

---

# Page: User Interface and Management

# User Interface and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/monitor/block-hmp-cmds.c](block/monitor/block-hmp-cmds.c)
- [hmp-commands-info.hx](hmp-commands-info.hx)
- [hmp-commands.hx](hmp-commands.hx)
- [include/block/block-hmp-cmds.h](include/block/block-hmp-cmds.h)
- [include/monitor/hmp.h](include/monitor/hmp.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [include/monitor/qmp-helpers.h](include/monitor/qmp-helpers.h)
- [include/ui/console.h](include/ui/console.h)
- [include/ui/egl-helpers.h](include/ui/egl-helpers.h)
- [include/ui/gtk.h](include/ui/gtk.h)
- [include/ui/qemu-spice-module.h](include/ui/qemu-spice-module.h)
- [include/ui/qemu-spice.h](include/ui/qemu-spice.h)
- [include/ui/sdl2.h](include/ui/sdl2.h)
- [include/ui/shader.h](include/ui/shader.h)
- [include/ui/spice-display.h](include/ui/spice-display.h)
- [include/ui/surface.h](include/ui/surface.h)
- [monitor/fds.c](monitor/fds.c)
- [monitor/hmp-cmds.c](monitor/hmp-cmds.c)
- [monitor/hmp.c](monitor/hmp.c)
- [monitor/monitor-internal.h](monitor/monitor-internal.h)
- [monitor/monitor.c](monitor/monitor.c)
- [monitor/qmp-cmds-control.c](monitor/qmp-cmds-control.c)
- [monitor/qmp-cmds.c](monitor/qmp-cmds.c)
- [monitor/qmp.c](monitor/qmp.c)
- [stubs/fdset.c](stubs/fdset.c)
- [stubs/monitor-internal.c](stubs/monitor-internal.c)
- [ui/cocoa.m](ui/cocoa.m)
- [ui/console-gl.c](ui/console-gl.c)
- [ui/console.c](ui/console.c)
- [ui/curses.c](ui/curses.c)
- [ui/egl-headless.c](ui/egl-headless.c)
- [ui/egl-helpers.c](ui/egl-helpers.c)
- [ui/gtk-egl.c](ui/gtk-egl.c)
- [ui/gtk-gl-area.c](ui/gtk-gl-area.c)
- [ui/gtk.c](ui/gtk.c)
- [ui/keymaps.c](ui/keymaps.c)
- [ui/keymaps.h](ui/keymaps.h)
- [ui/sdl2-2d.c](ui/sdl2-2d.c)
- [ui/sdl2-gl.c](ui/sdl2-gl.c)
- [ui/sdl2-input.c](ui/sdl2-input.c)
- [ui/sdl2.c](ui/sdl2.c)
- [ui/shader.c](ui/shader.c)
- [ui/spice-core.c](ui/spice-core.c)
- [ui/spice-display.c](ui/spice-display.c)
- [ui/spice-module.c](ui/spice-module.c)
- [ui/ui-hmp-cmds.c](ui/ui-hmp-cmds.c)
- [ui/ui-qmp-cmds.c](ui/ui-qmp-cmds.c)
- [util/osdep.c](util/osdep.c)

</details>



This document covers QEMU's user interface and management systems, which provide both human-readable and machine-readable interfaces for controlling and introspecting running QEMU instances. QEMU offers multiple ways to interact with virtual machines, including graphical interfaces, text-based consoles, and programmatic APIs.

The monitor system forms the core infrastructure enabling interactive control, automation, and debugging capabilities, while various display backends provide visual interaction with the guest system.

For information about system initialization and command-line processing, see [System Initialization](#11). For details on live migration management interfaces, see [Live Migration](#10).

---

## Monitor System Architecture

QEMU's monitor system is the fundamental interface for managing and controlling virtual machines. It provides two primary protocols:

- **Human Monitor Protocol (HMP)**: A text-based, human-friendly command line interface.
- **QEMU Machine Protocol (QMP)**: A JSON-based protocol optimized for programmatic interaction and automation.

Both protocols share a common core monitoring infrastructure (`Monitor`, `MonitorHMP`, `MonitorQMP`) implemented in `monitor/monitor.c` and `monitor/monitor-internal.h`, while differing in how commands are parsed, dispatched, and responses are delivered.

Title: "Monitor System Core Architecture"
```mermaid
graph TB
    subgraph "Monitor_Core_Infrastructure"
        Monitor["Monitor"]
        MonitorHMP["MonitorHMP"]
        MonitorQMP["MonitorQMP"]
        
        Monitor --> MonitorHMP
        Monitor --> MonitorQMP
    end
    
    subgraph "Character_Device_Layer"
        CharBackend["CharBackend"]
        Chardev["Chardev"]
        
        CharBackend --> Chardev
    end
    
    subgraph "Command_Processing"
        HMPCommands["hmp_cmds"]
        QMPCommands["qmp_commands"]
        HMPCommand_Struct["HMPCommand"]
        
        HMPCommands --> HMPCommand_Struct
    end
    
    subgraph "IO_and_Threading"
        IOThread["mon_iothread"]
        QMPDispatcher["qmp_dispatcher_co"]
    end
    
    Monitor --> CharBackend
    MonitorHMP --> HMPCommands
    MonitorQMP --> QMPCommands
    MonitorQMP --> QMPDispatcher
    IOThread --> QMPDispatcher
```

Sources: [monitor/monitor-internal.h:9-30](), [monitor/hmp-cmds.c:51-54](), [monitor/qmp.c:75-80](), [monitor/monitor.c:56-66]()

### Monitor Data Structures

| Structure      | Description                                                                                     | Location                             |
|----------------|-------------------------------------------------------------------------------------------------|------------------------------------|
| `Monitor`      | Common base structure holding generic monitor state and references to backends, commands, etc. | [include/monitor/monitor.h:11-20]() |
| `MonitorHMP`   | Extends `Monitor` for text-based human interface, includes a `ReadLineState` for CLI handling. | [monitor/hmp.c:40-60]()             |
| `MonitorQMP`   | Extends `Monitor` for JSON-based protocol, includes JSON message parser and coroutine dispatcher. | [monitor/qmp.c:75-120]()            |
| `HMPCommand`   | Defines command properties for HMP including name, arguments, help text, and handler function. | [monitor/monitor-internal.h:50-75]() |
| `hmp_cmds`     | Array of `HMPCommand` entries defining all available HMP commands, populated from `.hx` files.  | [monitor/hmp-cmds.c:45-60]()       |

Sources: [include/monitor/monitor.h:1-20](), [monitor/monitor-internal.h:9-75](), [monitor/hmp-cmds.c:45-54]()

For in-depth discussion, usage, and extension details see [Monitor System (HMP/QMP)](#8.1).

---

## Human Monitor Protocol (HMP)

The Human Monitor Protocol (HMP) offers a command-line interface for QEMU management primarily oriented towards human users. It supports interactive features like command history, completion, synchronous execution, and reporting.

HMP commands enter through `readline` input loops which invoke `handle_hmp_command` to parse and dispatch execution against structures defined in `monitor/hmp-cmds.c` and `.hx` files (`[hmp-commands.hx:9-16]()`).

Title: "HMP Command Processing Flow"
```mermaid
graph TB
    subgraph "Command_Input_Processing"
        ReadLine["readline_start"]
        HandleHMP["handle_hmp_command"]
    end
    
    subgraph "Command_Lookup_and_Execution"
        FindCmd["lookup_cmd"]
        ExecCmd["hmp_quit, hmp_stop"]
    end
    
    subgraph "Command_Definitions"
        HMPCmds["hmp_cmds"]
        HMPCommandsHX["hmp-commands.hx"]
        HMPInfoHX["hmp-commands-info.hx"]
    end
    
    ReadLine --> HandleHMP
    HandleHMP --> FindCmd
    FindCmd --> ExecCmd
    
    FindCmd --> HMPCmds
    HMPCmds --> HMPCommandsHX
    HMPCmds --> HMPInfoHX
```

Sources: [monitor/hmp-cmds.c:45-54](), [hmp-commands.hx:9-16](), [monitor/hmp.c:138-148]()

Sources: [monitor/hmp-cmds.c:100-200](), [hmp-commands.hx:1-250](), [hmp-commands-info.hx:1-250]()

---

## QEMU Machine Protocol (QMP)

QMP provides a structured JSON-based management protocol designed for automation and tooling integration. It supports asynchronous command dispatch, event notifications, and strict adherence to QAPI schemas (`[monitor/qmp.c:75-160]`).

A dedicated coroutine (`qmp_dispatcher_co` in `monitor/monitor.c`) serializes incoming JSON requests parsed via `json_message_parser`.

| Component            | File                     | Role                                             |
|----------------------|--------------------------|--------------------------------------------------|
| `qmp_dispatcher_co`  | [monitor/monitor.c:56-66]() | Process coroutine for QMP commands               |
| `json_message_parser` | [monitor/qmp.c:150-160]()   | Parses input JSON, triggers command dispatch     |
| `handle_qmp_command` | [monitor/qmp.c:150-160]()   | Callback queues request for execution             |

Sources: [monitor/monitor.c:56-66](), [monitor/qmp.c:63-92](), [monitor/qmp.c:150-160]()

For elaboration on QMP internals and usage, see [Monitor System (HMP/QMP)](#8.1).

---

## Display and UI Backends

QEMU supports various graphical and text-based display backends implementing the `DisplayChangeListener` interface (`[include/ui/console.h:176-209]`), providing framebuffer updates, input handling, and cursor management.

The central `QemuConsole` abstraction (`[ui/console.c:49-65]`) represents a display console managed by `DisplayState`, which routes updates to backends such as GTK (`[ui/gtk.c]()`), SDL2 (`[ui/sdl2.c]()`), Cocoa (`[ui/cocoa.m]()`), and Curses (`[ui/curses.c]()`).

Title: "Display Console and Listener Architecture"
```mermaid
graph TB
    subgraph "Console_Core"
        QemuConsole["QemuConsole"]
        GraphicConsole["QemuGraphicConsole"]
        DisplayState["DisplayState"]
    end
    
    subgraph "UI_Backends"
        GTK["ui/gtk.c"]
        SDL2["ui/sdl2.c"]
        Cocoa["ui/cocoa.m"]
        Curses["ui/curses.c"]
    end
    
    QemuConsole --> DisplayState
    DisplayState --> GTK
    DisplayState --> SDL2
    DisplayState --> Cocoa
    DisplayState --> Curses
```

Sources: [ui/console.c:49-75](), [include/ui/console.h:12-23](), [ui/gtk.c:148-184]()

For detailed functionality, implementations, and extensions refer to [Display and UI Backends](#8.2).

---

## QEMU Guest Agent

The QEMU Guest Agent (`qemu-ga`) runs inside guest VMs, providing a communication channel via virtio-serial to the host for executing guest-side commands. It implements QAPI schemas (`[qga/qapi-schema.json]`) and platform-specific handlers for POSIX (`[qga/commands-posix.c]`) and Windows (`[qga/commands-win32.c]`).

For comprehensive details, consult [QEMU Guest Agent](#8.3).

---

# Summary Diagram: User Interface and Management Components Bridge

Title: "User Interface and Management Component Bridge"
```mermaid
graph TB
    subgraph "User Interaction"
        HMP["HMP CLI"]
        QMP["QMP JSON API"]
        QGA["QEMU Guest Agent"]
        DisplayBackends["Display & UI Backends"]
    end

    subgraph "Codebase Entities"
        Monitor["monitor/monitor.c\nMonitor, MonitorHMP, MonitorQMP"]
        HmpCmds["monitor/hmp-cmds.c\nhmp_cmds, HMPCommand"]
        QmpCore["monitor/qmp.c\nqmp_dispatcher_co, json_message_parser"]
        UiConsole["ui/console.c\nQemuConsole, DisplayState"]
        GtkUi["ui/gtk.c\nGTK Backend"]
        SdlUi["ui/sdl2.c\nSDL2 Backend"]
        CocoaUi["ui/cocoa.m\nCocoa Backend"]
        GuestAgent["qga/commands-posix.c,\nqga/commands-win32.c"]
    end

    HMP --> HmpCmds
    QMP --> QmpCore
    QGA --> GuestAgent
    DisplayBackends --> UiConsole
    UiConsole --> GtkUi
    UiConsole --> SdlUi
    UiConsole --> CocoaUi
    Monitor --> HmpCmds
    Monitor --> QmpCore
```

Sources: [monitor/monitor-internal.h:9-75](), [monitor/monitor.c:56-66](), [monitor/hmp-cmds.c:45-60](), [monitor/qmp.c:75-160](), [ui/console.c:49-228](), [include/ui/console.h:1-209](), [ui/gtk.c:100-254](), [ui/sdl2.c:83-133](), [ui/cocoa.m:117-127]()

---

This page has three detailed child pages that cover specific areas:

- [Monitor System (HMP/QMP)](#8.1) — Details the architecture, command handling, QAPI schema, and event generation for the HMP and QMP monitor protocols.
- [Display and UI Backends](#8.2) — Explains console abstractions, graphical backends (SDL, GTK, Cocoa), remote displays (Spice, VNC), and device emulation for graphics hardware.
- [QEMU Guest Agent](#8.3) — Describes the in-guest agent architecture, communication protocols, platform-specific commands, and snapshot integration.

---

**Sources:**  
- [monitor/monitor-internal.h:9-75]()  
- [monitor/monitor.c:56-66]()  
- [monitor/hmp-cmds.c:45-60]()  
- [monitor/qmp.c:75-160]()  
- [hmp-commands.hx:1-150]()  
- [hmp-commands-info.hx:1-250]()  
- [ui/console.c:49-228]()  
- [include/ui/console.h:1-209]()  
- [ui/gtk.c:100-254]()  
- [ui/sdl2.c:83-133]()  
- [ui/cocoa.m:117-127]()

---

# Page: Monitor System (HMP/QMP)

# Monitor System (HMP/QMP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/monitor/block-hmp-cmds.c](block/monitor/block-hmp-cmds.c)
- [docs/devel/qapi-code-gen.rst](docs/devel/qapi-code-gen.rst)
- [docs/sphinx/qapidoc.py](docs/sphinx/qapidoc.py)
- [hmp-commands-info.hx](hmp-commands-info.hx)
- [hmp-commands.hx](hmp-commands.hx)
- [include/block/block-hmp-cmds.h](include/block/block-hmp-cmds.h)
- [include/monitor/hmp.h](include/monitor/hmp.h)
- [include/monitor/monitor.h](include/monitor/monitor.h)
- [include/monitor/qmp-helpers.h](include/monitor/qmp-helpers.h)
- [monitor/fds.c](monitor/fds.c)
- [monitor/hmp-cmds.c](monitor/hmp-cmds.c)
- [monitor/hmp.c](monitor/hmp.c)
- [monitor/monitor-internal.h](monitor/monitor-internal.h)
- [monitor/monitor.c](monitor/monitor.c)
- [monitor/qmp-cmds-control.c](monitor/qmp-cmds-control.c)
- [monitor/qmp-cmds.c](monitor/qmp-cmds.c)
- [monitor/qmp.c](monitor/qmp.c)
- [qapi/introspect.json](qapi/introspect.json)
- [qapi/stats.json](qapi/stats.json)
- [scripts/qapi/commands.py](scripts/qapi/commands.py)
- [scripts/qapi/common.py](scripts/qapi/common.py)
- [scripts/qapi/events.py](scripts/qapi/events.py)
- [scripts/qapi/expr.py](scripts/qapi/expr.py)
- [scripts/qapi/gen.py](scripts/qapi/gen.py)
- [scripts/qapi/introspect.py](scripts/qapi/introspect.py)
- [scripts/qapi/parser.py](scripts/qapi/parser.py)
- [scripts/qapi/pylintrc](scripts/qapi/pylintrc)
- [scripts/qapi/schema.py](scripts/qapi/schema.py)
- [scripts/qapi/source.py](scripts/qapi/source.py)
- [scripts/qapi/types.py](scripts/qapi/types.py)
- [scripts/qapi/visit.py](scripts/qapi/visit.py)
- [stubs/fdset.c](stubs/fdset.c)
- [stubs/monitor-internal.c](stubs/monitor-internal.c)
- [tests/qapi-schema/doc-good.json](tests/qapi-schema/doc-good.json)
- [tests/qapi-schema/doc-good.out](tests/qapi-schema/doc-good.out)
- [tests/qapi-schema/doc-good.txt](tests/qapi-schema/doc-good.txt)
- [tests/qapi-schema/doc-interleaved-section.err](tests/qapi-schema/doc-interleaved-section.err)
- [tests/qapi-schema/doc-interleaved-section.json](tests/qapi-schema/doc-interleaved-section.json)
- [tests/qapi-schema/meson.build](tests/qapi-schema/meson.build)
- [tests/qapi-schema/qapi-schema-test.json](tests/qapi-schema/qapi-schema-test.json)
- [tests/qapi-schema/qapi-schema-test.out](tests/qapi-schema/qapi-schema-test.out)
- [tests/qapi-schema/test-qapi.py](tests/qapi-schema/test-qapi.py)
- [ui/ui-hmp-cmds.c](ui/ui-hmp-cmds.c)
- [ui/ui-qmp-cmds.c](ui/ui-qmp-cmds.c)
- [util/osdep.c](util/osdep.c)

</details>



The Monitor System provides two dedicated interfaces for controlling and introspecting QEMU virtual machines: the **Human Monitor Protocol (HMP)** aimed at interactive human use for debugging and administration, and the **QEMU Machine Protocol (QMP)** designed for programmatic control and integration with management tools. This page details their implementations, command dispatching mechanisms, associated QAPI schema and generated code, and event generation infrastructure.

---

## Architecture and Components

QEMU implements a dual-protocol monitor system where **HMP** and **QMP** share a common core infrastructure (`Monitor`) but provide different interaction models. HMP is a line-oriented textual interface suited for direct human interaction, while QMP uses a JSON-based schema-driven command protocol ideal for automation.

Title: "Monitor System Architecture and Code Entities"
```mermaid
graph TB
    subgraph "Client Interfaces"
        HMP_CLI["HMP Client"]
        QMP_CLI["QMP Client"]
    end
    
    subgraph "Core Entities (monitor/monitor.c)"
        MONITOR["Monitor (QOM Object)"]
        MON_LOCK["QemuMutex monitor_lock"]
        DISPATCHER["Coroutine *qmp_dispatcher_co"]
    end
    
    subgraph "Protocol Implementations"
        MON_HMP["MonitorHMP"]
        MON_QMP["MonitorQMP"]
    end
    
    subgraph "Command Registries"
        HMP_CMDS["HMPCommand hmp_cmds[]\n(monitor/hmp-cmds.c)"]
        QMP_CMDS["QmpCommandList qmp_commands\n(monitor/qmp-cmds.c)"]
    end
    
    HMP_CLI --> MON_HMP
    QMP_CLI --> MON_QMP
    
    MON_HMP --> MONITOR
    MON_QMP --> MONITOR
    
    MONITOR --> MON_LOCK
    MON_QMP --> DISPATCHER
    
    MON_HMP --> HMP_CMDS
    MON_QMP --> QMP_CMDS
```

In this design:
- The base `Monitor` type is defined in `[monitor/monitor.c:82]()` and encapsulates common state.
- `MonitorHMP` handles textual line inputs and readline integration.
- `MonitorQMP` handles JSON message parsing (`JSONMessageParser`), capability negotiation, and asynchronous request queuing (`GQueue *qmp_requests`).
- Commands are looked up in static arrays (`hmp_cmds` in `[monitor/hmp-cmds.c:54]()`) or registered command lists (`qmp_commands` in `[monitor/qmp-cmds.c:203]()`).

Sources: `[monitor/monitor-internal.h:130]()`, `[monitor/hmp-cmds.c:45-54]`, `[monitor/monitor.c:57-84]()`

---

## Core Monitor Infrastructure and Lifecycle

### Monitor Data Structures and QOM Integration

The `Monitor` type is a QOM-derived object registered with `OBJECT_DEFINE_TYPE_EXTENDED` in `[monitor/monitor.c:82]`. It manages character backend attachments (`CharBackend chr`), locking (`QemuMutex mon_lock`), and output buffering (`GString *outbuf`).

Title: "Monitor Inheritance and Structure Hierarchy"
```mermaid
graph LR
    subgraph "QOM Model"
        OBJECT["Object"] --> MONITOR["Monitor\n[monitor/monitor.c]"]
    end
    
    subgraph "Subclasses and Extensions"
        MONITOR --> MONITOR_HMP["MonitorHMP\n(ReadLineState *rs)"]
        MONITOR --> MONITOR_QMP["MonitorQMP\n(JSONMessageParser parser,\nGQueue *qmp_requests)"]
    end
```

Key lifecycle and operational functions include:
- `monitor_cur()`: Retrieves the current `Monitor` instance associated with the active coroutine via `coroutine_mon` hash table lookup `[monitor/monitor.c:134-143]()`.
- `monitor_set_cur()`: Associates a `Monitor` with a coroutine context `[monitor/monitor.c:152-165]()`.
- `monitor_flush_locked()`: Flushes buffered output in `outbuf` to the underlying character device backend `[monitor/monitor.c:207-225]()`.

Sources: `[monitor/monitor.c:57-225]`, `[monitor/monitor-internal.h:91-130]()`

---

## Human Monitor Protocol (HMP)

HMP provides an interactive text console interface where commands are parsed and dispatched via legacy tables defined in `.hx` files.

### Command Definition and Runtime Sorting

HMP commands are declared in `hmp-commands.hx` and `hmp-commands-info.hx`. At runtime, the constructor function `sortcmdlist()` sorts `hmp_cmds` and `hmp_info_cmds` alphabetically using `qsort()` and `compare_mon_cmd()` `[monitor/hmp-cmds.c:68-83]()`.

```c
static void __attribute__((__constructor__)) sortcmdlist(void)
{
    qsort(hmp_cmds, ARRAY_SIZE(hmp_cmds) - 1, sizeof(*hmp_cmds), compare_mon_cmd);
    qsort(hmp_info_cmds, ARRAY_SIZE(hmp_info_cmds) - 1, sizeof(*hmp_info_cmds), compare_mon_cmd);
}
```

### Key HMP Command Examples

| Command Name | Source Definition | Implementation Function | Purpose |
|--------------|-------------------|-------------------------|---------|
| `quit` / `q` | `[hmp-commands.hx:57-63]()` | `hmp_quit()` | Quits the emulator `[monitor/hmp-cmds.c:137-144]()` |
| `exit_preconfig` | `[hmp-commands.hx:71-77]()` | `hmp_exit_preconfig()` | Exits preconfig state `[monitor/hmp-cmds.c:176-182]()` |
| `block_resize` | `[hmp-commands.hx:89-96]()` | `hmp_block_resize()` | Resizes block images |
| `info version` | `[hmp-commands-info.hx:14-20]()` | `hmp_info_version()` | Displays QEMU version `[monitor/hmp-cmds.c:124-135]()` |

Sources: `[monitor/hmp-cmds.c:45-83]`, `[hmp-commands.hx:9-100]`, `[hmp-commands-info.hx:13-25]()`

---

## QEMU Machine Protocol (QMP) and QAPI Code Generation

QMP is structured around the QAPI schema framework, enabling strict JSON-RPC style interactions, automatic marshaling, and introspectable capabilities.

### QAPI Schema Parsing and Code Generation Pipeline

The QAPI infrastructure parses `.json` schema files (e.g., `qapi/machine.json`, `qapi/misc.json`) using Python scripts under `scripts/qapi/`.

Title: "QAPI Schema Processing Pipeline to C Code Entities"
```mermaid
graph TB
    subgraph "Schema Files"
        JSON_FILES["QAPI Schema Files\n(*.json)"]
    end
    
    subgraph "Python Parsers (scripts/qapi/)"
        PARSER["QAPISchemaParser\n(scripts/qapi/parser.py)"]
        SCHEMA_CLS["QAPISchema\n(scripts/qapi/schema.py)"]
        EXPR_CHK["check_exprs()\n(scripts/qapi/expr.py)"]
    end
    
    subgraph "Generated Code Entities"
        GEN_TYPES["C Type Definitions\n(types.h / types.c)"]
        GEN_VISIT["Visit Functions\n(visit.h / visit.c)"]
        GEN_CMDS["Command Marshaling\n(commands.h / commands.c)"]
    end
    
    JSON_FILES --> PARSER
    PARSER --> EXPR_CHK
    EXPR_CHK --> SCHEMA_CLS
    SCHEMA_CLS --> GEN_TYPES
    SCHEMA_CLS --> GEN_VISIT
    SCHEMA_CLS --> GEN_CMDS
```

- `QAPISchemaParser` reads and tokenizes schema definitions `[scripts/qapi/parser.py:68-117]()`.
- `check_exprs()` and related functions validate names and structure rules (e.g., checking lower-case command names or CamelCase types) `[scripts/qapi/expr.py:155-182]()`.
- The generator outputs C structures, enum mappings, and marshaling functions registered via `qmp_init_marshal()` `[monitor/qmp-cmds.c:194-212]()`.

Sources: `[scripts/qapi/parser.py:68-117]`, `[scripts/qapi/schema.py:70-165]`, `[scripts/qapi/expr.py:155-182]`, `[monitor/qmp-cmds.c:194-212]()`

### QMP Command Dispatch Flow

When a QMP client issues a command, it follows a structured dispatch path from socket input to the underlying C implementation function.

Title: "QMP Command Dispatch Flow"
```mermaid
graph TD
    subgraph "Incoming Request"
        CLIENT["QMP Client Socket"] --> FEED["json_message_parser_feed()"]
    end
    
    subgraph "Dispatch Core (monitor/monitor.c)"
        FEED --> QDICT["Parsed QDict Request"]
        QDICT --> DISPATCH["qmp_dispatch()"]
    end
    
    subgraph "Generated and Target Code (monitor/qmp-cmds.c)"
        DISPATCH --> MARSHAL["qmp_marshal_COMMAND_NAME()"]
        MARSHAL --> IMPL["qmp_COMMAND_NAME()\n(e.g., qmp_stop / qmp_cont)"]
    end
```

Sources: `[monitor/monitor.c:57-78]`, `[monitor/qmp-cmds.c:45-118]()`

---

## Event Generation and Throttling

QEMU subsystems generate asynchronous notifications via event functions produced by the QAPI code generator (`qapi_event_send_<event>()`).

To prevent client flooding, events can be throttled globally using the structures defined in `[monitor/monitor.c:46-55]()`:
- `MonitorQAPIEventState`: Tracks throttling state (`QAPIEvent event`), data payloads (`QDict *data`), timers (`QEMUTimer *timer`), and delayed event dictionaries.
- `MonitorQAPIEventConf`: Defines minimum time intervals (`rate`) between consecutive events of the same type.

Sources: `[monitor/monitor.c:41-55]`, `[scripts/qapi/events.py:1-20]()`

---

# Additional References for Further Study

- `[monitor/monitor-internal.h:91-130]()` for internal monitor definitions.
- `[monitor/hmp-cmds.c:45-250]()` for HMP command handling routines.
- `[hmp-commands.hx:9-16]()` for HMP command macro definitions.
- `[scripts/qapi/schema.py:1-165]()` for schema internal representations.
- `[monitor/qmp-cmds.c:194-212]()` for QMP command initialization and registration.

---

# Page: Display and UI Backends

# Display and UI Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/vhost-user-gpu/50-qemu-gpu.json.in](contrib/vhost-user-gpu/50-qemu-gpu.json.in)
- [contrib/vhost-user-gpu/meson.build](contrib/vhost-user-gpu/meson.build)
- [contrib/vhost-user-gpu/vhost-user-gpu.c](contrib/vhost-user-gpu/vhost-user-gpu.c)
- [contrib/vhost-user-gpu/virgl.c](contrib/vhost-user-gpu/virgl.c)
- [contrib/vhost-user-gpu/virgl.h](contrib/vhost-user-gpu/virgl.h)
- [contrib/vhost-user-gpu/vugbm.c](contrib/vhost-user-gpu/vugbm.c)
- [contrib/vhost-user-gpu/vugbm.h](contrib/vhost-user-gpu/vugbm.h)
- [contrib/vhost-user-gpu/vugpu.h](contrib/vhost-user-gpu/vugpu.h)
- [hw/display/bochs-display.c](hw/display/bochs-display.c)
- [hw/display/cirrus_vga.c](hw/display/cirrus_vga.c)
- [hw/display/cirrus_vga_internal.h](hw/display/cirrus_vga_internal.h)
- [hw/display/cirrus_vga_isa.c](hw/display/cirrus_vga_isa.c)
- [hw/display/cirrus_vga_rop.h](hw/display/cirrus_vga_rop.h)
- [hw/display/cirrus_vga_rop2.h](hw/display/cirrus_vga_rop2.h)
- [hw/display/qxl-logger.c](hw/display/qxl-logger.c)
- [hw/display/qxl-render.c](hw/display/qxl-render.c)
- [hw/display/qxl.c](hw/display/qxl.c)
- [hw/display/qxl.h](hw/display/qxl.h)
- [hw/display/trace-events](hw/display/trace-events)
- [hw/display/vga-access.h](hw/display/vga-access.h)
- [hw/display/vga-helpers.h](hw/display/vga-helpers.h)
- [hw/display/vga-isa.c](hw/display/vga-isa.c)
- [hw/display/vga-mmio.c](hw/display/vga-mmio.c)
- [hw/display/vga-pci.c](hw/display/vga-pci.c)
- [hw/display/vga.c](hw/display/vga.c)
- [hw/display/vga_int.h](hw/display/vga_int.h)
- [hw/display/vhost-user-gpu-pci.c](hw/display/vhost-user-gpu-pci.c)
- [hw/display/vhost-user-gpu.c](hw/display/vhost-user-gpu.c)
- [hw/display/vhost-user-vga.c](hw/display/vhost-user-vga.c)
- [hw/display/virtio-gpu-base.c](hw/display/virtio-gpu-base.c)
- [hw/display/virtio-gpu-gl.c](hw/display/virtio-gpu-gl.c)
- [hw/display/virtio-gpu-pci-gl.c](hw/display/virtio-gpu-pci-gl.c)
- [hw/display/virtio-gpu-pci-rutabaga.c](hw/display/virtio-gpu-pci-rutabaga.c)
- [hw/display/virtio-gpu-pci.c](hw/display/virtio-gpu-pci.c)
- [hw/display/virtio-gpu-rutabaga.c](hw/display/virtio-gpu-rutabaga.c)
- [hw/display/virtio-gpu-udmabuf-stubs.c](hw/display/virtio-gpu-udmabuf-stubs.c)
- [hw/display/virtio-gpu-udmabuf.c](hw/display/virtio-gpu-udmabuf.c)
- [hw/display/virtio-gpu-virgl.c](hw/display/virtio-gpu-virgl.c)
- [hw/display/virtio-gpu.c](hw/display/virtio-gpu.c)
- [hw/display/virtio-vga-gl.c](hw/display/virtio-vga-gl.c)
- [hw/display/virtio-vga-rutabaga.c](hw/display/virtio-vga-rutabaga.c)
- [hw/display/virtio-vga.c](hw/display/virtio-vga.c)
- [hw/display/virtio-vga.h](hw/display/virtio-vga.h)
- [hw/display/vmware_vga.c](hw/display/vmware_vga.c)
- [include/hw/display/vga.h](include/hw/display/vga.h)
- [include/hw/virtio/virtio-gpu.h](include/hw/virtio/virtio-gpu.h)
- [include/ui/console.h](include/ui/console.h)
- [include/ui/egl-helpers.h](include/ui/egl-helpers.h)
- [include/ui/gtk.h](include/ui/gtk.h)
- [include/ui/pixman-minimal.h](include/ui/pixman-minimal.h)
- [include/ui/qemu-pixman-helpers.h](include/ui/qemu-pixman-helpers.h)
- [include/ui/qemu-pixman.h](include/ui/qemu-pixman.h)
- [include/ui/qemu-spice-module.h](include/ui/qemu-spice-module.h)
- [include/ui/qemu-spice.h](include/ui/qemu-spice.h)
- [include/ui/sdl2.h](include/ui/sdl2.h)
- [include/ui/shader.h](include/ui/shader.h)
- [include/ui/spice-display.h](include/ui/spice-display.h)
- [include/ui/surface.h](include/ui/surface.h)
- [ui/cocoa.m](ui/cocoa.m)
- [ui/console-gl.c](ui/console-gl.c)
- [ui/console.c](ui/console.c)
- [ui/curses.c](ui/curses.c)
- [ui/cursor.c](ui/cursor.c)
- [ui/egl-headless.c](ui/egl-headless.c)
- [ui/egl-helpers.c](ui/egl-helpers.c)
- [ui/gtk-egl.c](ui/gtk-egl.c)
- [ui/gtk-gl-area.c](ui/gtk-gl-area.c)
- [ui/gtk.c](ui/gtk.c)
- [ui/keymaps.c](ui/keymaps.c)
- [ui/keymaps.h](ui/keymaps.h)
- [ui/qemu-pixman.c](ui/qemu-pixman.c)
- [ui/sdl2-2d.c](ui/sdl2-2d.c)
- [ui/sdl2-gl.c](ui/sdl2-gl.c)
- [ui/sdl2-input.c](ui/sdl2-input.c)
- [ui/sdl2.c](ui/sdl2.c)
- [ui/shader.c](ui/shader.c)
- [ui/spice-core.c](ui/spice-core.c)
- [ui/spice-display.c](ui/spice-display.c)
- [ui/spice-module.c](ui/spice-module.c)
- [ui/vnc-auth-sasl.c](ui/vnc-auth-sasl.c)
- [ui/vnc-auth-sasl.h](ui/vnc-auth-sasl.h)
- [ui/vnc-auth-vencrypt.c](ui/vnc-auth-vencrypt.c)
- [ui/vnc-enc-tight.c](ui/vnc-enc-tight.c)
- [ui/vnc-enc-zlib.c](ui/vnc-enc-zlib.c)
- [ui/vnc-enc-zrle.c](ui/vnc-enc-zrle.c)
- [ui/vnc-enc-zrle.c.inc](ui/vnc-enc-zrle.c.inc)
- [ui/vnc-jobs.c](ui/vnc-jobs.c)
- [ui/vnc-jobs.h](ui/vnc-jobs.h)
- [ui/vnc-palette.c](ui/vnc-palette.c)
- [ui/vnc-ws.c](ui/vnc-ws.c)
- [ui/vnc-ws.h](ui/vnc-ws.h)
- [ui/vnc.c](ui/vnc.c)
- [ui/vnc.h](ui/vnc.h)

</details>



This document covers QEMU's display and user interface backend system, which provides graphical and text console output to users through various UI technologies. The system abstracts display operations through a standardized interface that supports multiple backends including VNC, GTK, SDL2, Cocoa, and text-based interfaces. It also includes emulation of graphics devices such as VGA, QXL, and VirtIO-GPU.

For information about the monitor system and command interfaces, see [Monitor System (HMP/QMP)](8.1). For device virtualization and VirtIO devices, see [Device Virtualization](7).

---

## Architecture Overview

QEMU's display system follows a layered architecture where emulated graphics devices communicate through a console abstraction layer to various UI backend implementations.

```mermaid
graph TB
    subgraph "Emulated Graphics Devices"
        VGA["VGA Device<br/>hw/display/vga.c"]
        QXL["QXL Device<br/>hw/display/qxl.c"]
        VIRTIO_GPU["VirtIO-GPU<br/>hw/display/virtio-gpu.c"]
    end
    
    subgraph "Console Layer"
        QEMU_CONSOLE["QemuConsole (Object)<br/>ui/console.c"]
        DISPLAY_SURFACE["DisplaySurface<br/>ui/console.c"]
        DCL_OPS["DisplayChangeListenerOps<br/>include/ui/console.h"]
    end
    
    subgraph "UI Backends"
        VNC_BACKEND["VncDisplay (VNC Server)<br/>ui/vnc.c"]
        GTK_BACKEND["GtkDisplayState (GTK UI)<br/>ui/gtk.c"] 
        SDL_BACKEND["sdl2_console (SDL2 UI)<br/>ui/sdl2.c"]
        COCOA_BACKEND["QemuCocoaView (Cocoa UI)<br/>ui/cocoa.m"]
        SPICE_BACKEND["SimpleSpiceDisplay (Spice)<br/>ui/spice-display.c"]
    end
    
    VGA --> QEMU_CONSOLE
    QXL --> QEMU_CONSOLE
    VIRTIO_GPU --> QEMU_CONSOLE
    
    QEMU_CONSOLE --> DISPLAY_SURFACE
    QEMU_CONSOLE --> DCL_OPS
    
    DCL_OPS --> VNC_BACKEND
    DCL_OPS --> GTK_BACKEND
    DCL_OPS --> SDL_BACKEND  
    DCL_OPS --> COCOA_BACKEND
    DCL_OPS --> SPICE_BACKEND
```

Sources: [ui/console.c:48-75](), [include/ui/console.h:12-32](), [hw/display/virtio-gpu.c:18-25](), [hw/display/qxl.c:37-45](), [ui/vnc.c:70-71](), [ui/gtk.c:149-160](), [ui/sdl2.c:42-43](), [ui/cocoa.m:212-227](), [ui/spice-display.c:29-35]()

---

## Core Data Structures

### QemuConsole

The `QemuConsole` object is the fundamental abstraction representing a console in QEMU. It can be either a graphic or a text console and is implemented as a QOM (QEMU Object Model) object.

```mermaid
graph TD
    QEMU_CONSOLE["QemuConsole (Object)<br/>ui/console.c:49-60"]
    QEMU_CONSOLE --> QEMU_GRAPHIC_CONSOLE["QemuGraphicConsole<br/>ui/console.c:51-60"]
    QEMU_CONSOLE --> QEMU_TEXT_CONSOLE["QemuTextConsole<br/>include/ui/console.h:18-22"]
    
    QEMU_GRAPHIC_CONSOLE --> FIELDS["Fields: device:Object*, head:uint32_t, cursor:QEMUCursor*, cursor_x/y:int"]
    QEMU_CONSOLE --> COMMON_FIELDS["Common fields: ds:DisplayState*, window_id:int, gl_block:int, surface:DisplaySurface*"]
```

Each graphic console maintains a pointer to the associated device, cursor state, and display head index. The console also links to a `DisplaySurface` storing framebuffer data.

Sources: [ui/console.c:49-60](), [include/ui/console.h:12-22]()

### DisplayChangeListener and Operations

`DisplayChangeListener` (DCL) objects link UI backends to the console layer and receive notifications of display changes and refresh requests. Each DCL contains a set of operations declared by `DisplayChangeListenerOps` that backends implement.

```mermaid
graph TB
    DCL["DisplayChangeListener<br/>include/ui/console.h:165-210"]
    DCL --> OPS["ops: DisplayChangeListenerOps*"]
    DCL --> CONSOLE["con: QemuConsole*"]
    DCL --> DS["ds: DisplayState*"]
    
    OPS --> GFX_OPS["dpy_gfx_update(x,y,w,h)"]
    OPS --> SWITCH_OPS["dpy_gfx_switch(DisplaySurface*)"]
    OPS --> FORMAT_CHECK["dpy_gfx_check_format(pixman_format_code)"]
    OPS --> TEXT_OPS["dpy_text_cursor(x,y)<br/>dpy_text_resize(w,h)<br/>dpy_text_update(x,y,w,h)"]
    OPS --> MOUSE_OPS["dpy_mouse_set(x,y,on)<br/>dpy_cursor_define(cursor)"]
    OPS --> GL_OPS["dpy_gl_scanout_texture, dpy_gl_scanout_dmabuf, dpy_gl_update"]
```

DCLs are the central interface points for all display events sent from the console to the specific UI implementation, facilitating extensibility.

Sources: [include/ui/console.h:165-210]()

---

## Display Surface Management

### DisplaySurface

The `DisplaySurface` structure manages pixel data for QEMU consoles. It wraps `pixman_image_t` references for framebuffer manipulation and provides abstraction for buffer sharing.

```mermaid
graph LR
    DISPLAY_SURFACE["DisplaySurface<br/>include/ui/surface.h"]
    DISPLAY_SURFACE --> PIXMAN_IMAGE["pixman_image_t *image"]
    DISPLAY_SURFACE --> SHARE_HANDLE["qemu_pixman_shareable share_handle"]
    PIXMAN_IMAGE --> PIXMAN_FORMAT["pixman_format_code_t format"]
```

Functions such as `qemu_create_displaysurface()` allocate and initialize surfaces, while `qemu_free_displaysurface()` cleans them up.

Sources: [include/ui/surface.h:1-20](), [include/ui/console.h:148-162]()

---

## UI Backend Implementations

### VNC Backend

The VNC backend provides a remote graphical display using the RFB protocol. It manages client connections and encodes framebuffer updates for transmission.

**Key Data Structures:**

- `VncDisplay` manages the server instance and tracks connected clients.
- `VncState` represents each client's connection state.

**Refresh and Share Mode:**

- The `vnc_refresh()` function (implemented in `ui/vnc.c`) triggers periodic screen updates.
- Share mode controls connection exclusivity with `vnc_set_share_mode()` managing client counts per mode.

```mermaid
graph TD
    VncDisplay["VncDisplay (VNC Server State)<br/>ui/vnc.c:70-110"]
    VncDisplay --> VncState["VncState (Client Connection)"]
    VncDisplay -- manages --> Clients["Client Connections Count & Modes"]
    VncDisplay -- surface --> DisplaySurface
    VncState -- refresh --> vnc_refresh()
    VncState -- share_mode --> vnc_set_share_mode()
```

Sources: [ui/vnc.c:70-110](), [ui/vnc.c:113-142]()

### GTK Backend

GTK provides a native graphical interface on Linux and other platforms supporting GTK.

- Uses a `GtkDisplayState` object to manage the window and virtual consoles.
- Supports multiple "Virtual Consoles" (VCs), each associated with a display.
- UI is based around GTK widgets, including notebooks for multiple VCs.

```mermaid
graph TB
    GtkDisplayState["GtkDisplayState (State)<br/>ui/gtk.c"]
    GtkDisplayState --> Window["GtkWindow*"]
    GtkDisplayState --> Notebook["GtkNotebook*"]
    GtkDisplayState --> VirtualConsoles["VirtualConsole* array"]
    VirtualConsoles --> VC_GFX["Graphic VC: includes DisplayChangeListener"]
    VirtualConsoles --> VC_VTE["Terminal VC (optionally)"]
```

Sources: [ui/gtk.c:149-188](), [ui/gtk.c:200-220]()

### SDL2 Backend

SDL2 provides a cross-platform local graphical backend based on the SDL library.

- Supports software rendering and OpenGL acceleration.
- Maintains an internal `sdl2_console` per display.
- Handles window creation, resizing, and input.
- Refresh logic invokes either 2D software or OpenGL redraw routines.

```mermaid
graph LR
    SDL2_Console["sdl2_console (Console State)<br/>ui/sdl2.c"]
    SDL2_Console --> SDL_Window["SDL_Window*"]
    SDL2_Console --> SDL_Renderer["SDL_Renderer* / OpenGL Context"]
    SDL2_Console --> Surface["DisplaySurface*"]
    SDL2_Console --> InputHandling
```

Key functions:

- `sdl2_window_create()`: Creates SDL window and context.
- `sdl2_window_destroy()`: Cleans up resources.
- `sdl2_redraw()`: Dispatches rendering.

Sources: [ui/sdl2.c:42-81](), [ui/sdl2.c:83-153]()

### Cocoa Backend

The Cocoa backend supports macOS native display integration.

- Based on an Objective-C `QemuCocoaView` subclass of `NSView`.
- Uses Core Graphics and CALayers for rendering and cursor management.
- Integrates tightly with macOS event systems with BQL (Big QEMU Lock) management during events.
- Supports mouse grabbing and cursor shape updates.

```mermaid
graph TB
    CocoaView["QemuCocoaView (NSView subclass)<br/>ui/cocoa.m"]
    CocoaView --> PixmanImage["pixman_image_t (current framebuffer)"]
    CocoaView --> CursorLayer["CALayer for cursor"]
    CocoaView --> EventTap["CGEventTap for input interception"]
```

Key operations:

- `cocoa_update()`: Marks dirty regions for redraw.
- `cocoa_switch()`: Handles surface changes.
- `cocoa_refresh()`: Triggers refresh on main thread.
- BQL management via `with_bql()` and `bool_with_bql()`.

Sources: [ui/cocoa.m:79-96](), [ui/cocoa.m:177-210]()

### Spice Backend

Spice provides a remote desktop protocol optimized for virtual machines with rich features.

- Uses `SimpleSpiceDisplay` to bridge between QEMU display surface and Spice server.
- Handles creation, destruction, and updates of Spice drawables and surfaces.
- Manages guest memory slots for zero-copy buffer sharing.
- Updates are batched and sent asynchronously to clients.

```mermaid
graph TB
    SimpleSpiceDisplay["SimpleSpiceDisplay<br/>ui/spice-display.c"]
    SimpleSpiceDisplay --> SpiceServer["Spice QXL Server"]
    SimpleSpiceDisplay --> DisplaySurface
    SimpleSpiceDisplay --> MemSlots["Guest Memory Slots"]
    SimpleSpiceDisplay --> Updates["Draw commands/updates"]
```

Key functions:

- `qemu_spice_create_update()`: Creates update commands on dirty regions.
- `qemu_spice_add_memslot()`: Adds guest memory region.
- `qemu_spice_create_primary_surface()`: Manages primary framebuffer.

Sources: [ui/spice-display.c:29-198]()

---

## Graphics Device Emulation

### VirtIO-GPU

VirtIO-GPU is a modern paravirtualized GPU device designed for efficient 2D and 3D graphics.

- Emulates scanouts, resources (framebuffers/textures), and cursor handling.
- Uses virtqueues for command/response handling.
- Uses `virtio_gpu_simple_resource` to represent allocatable graphical resources.
- Each scanout corresponds to a physical output head with a framebuffer surface.
- Cursor updates are handled asynchronously with `virtio_gpu_update_cursor_data()` and `update_cursor()`.

```mermaid
graph TD
    CtrlVQ["VirtQueue ctrl_vq"]
    CtrlVQ --> HandleCtrl["virtio_gpu_handle_ctrl()"]
    HandleCtrl --> ProcessCmd["virtio_gpu_process_cmd()"]
    
    ProcessCmd --> CmdCreate2D["VIRTIO_GPU_CMD_RESOURCE_CREATE_2D"]
    ProcessCmd --> CmdSetScanout["VIRTIO_GPU_CMD_SET_SCANOUT"]
    ProcessCmd --> CmdTransferToHost["VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D"]
    ProcessCmd --> CmdFlush["VIRTIO_GPU_CMD_RESOURCE_FLUSH"]
    
    CmdFlush --> GfxUpdate["dpy_gfx_update()"]
```

Important data fields and object relationships:

- `VirtIOGPU` contains an array of `virtio_gpu_scanout`s, each linked to a `QemuConsole`.
- Resources maintain pixel formats, dimensions, and optionally dmabuf or blobs.
- Cursor images are transferred and updated separately.

Sources: [hw/display/virtio-gpu.c:38-156](), [include/hw/virtio/virtio-gpu.h:46-95]()

### VGA and QXL Devices

#### VGA

- Implements legacy IBM VGA standard with Bochs VBE extensions.
- Manages video memory, graphics registers, and timing.
- Supports memory aliasing for graphics modes via `vga_update_memory_access()`.
- Provides precise vertical retrace timing emulation.

#### QXL

- QXL is a SPICE-specific graphics device optimized for multi-buffer and async updates.
- Manages multiple surfaces and sync with Spice server.
- Uses commands and notifications to update areas and memory slots (`qxl_spice_update_area()`).
- Supports asynchronous operations with cookies to track command completions.

Sources: [hw/display/vga.c:143-187](), [hw/display/qxl.c:119-186](), [ui/spice-display.c:70-118]()

---

## Data Flow: Refresh Cycle

The UI refresh is driven by a global timer in the `DisplayState`. This ensures display backends update their views efficiently in response to guest activity.

1. The periodic callback `gui_update()` (in `ui/console.c`) is responsible for invoking refresh operations on all registered `DisplayChangeListener`s.
2. For each `DisplayChangeListener`, its `dpy_refresh` callback is executed.
3. The backend then calls `qemu_console_hw_update()` which triggers an update from the underlying graphics device.
4. If the device needs redrawing, it informs the backend using `dpy_gfx_update()` providing invalidated areas.
5. This process allows multiple UI backends to remain synchronized and efficient in handling guest display output.

```mermaid
sequenceDiagram
    participant Timer as DisplayState.gui_timer
    participant DS as DisplayState
    participant DCL as DisplayChangeListener (UI backend)
    participant Console as QemuConsole
    participant GPU as Graphics Device (e.g. vga, virtio-gpu)
    
    Timer->>DS: gui_update()
    DS->>DCL: dpy_refresh()
    DCL->>Console: qemu_console_hw_update()
    Console->>GPU: hw_ops->gfx_update()
    GPU-->>Console: needs redraw?
    Console->>DCL: dpy_gfx_update(x,y,w,h)
    DCL-->DS: update display
```

Sources: [ui/console.c:99-123](), [ui/console.c:153-161]()

---

# Summary

QEMU's display and UI backend system provides a modular and flexible architecture. Emulated graphics devices feed display frames into consoles (`QemuConsole`), which then notify display backends via `DisplayChangeListener`s. The backends implement UI through VNC, GTK, SDL2, Cocoa, or Spice, providing remote or local access to the guest's graphical interface. Underlying many of these systems are graphical hardware device emulations such as VGA, QXL, and VirtIO-GPU. This layered design allows QEMU to support diverse client platforms and remote display protocols with shared device and console infrastructure.

---

# References

- [ui/console.c:1-228]()
- [include/ui/console.h:1-209]()
- [ui/vnc.c:70-142]()
- [ui/gtk.c:149-188]()
- [ui/sdl2.c:42-153]()
- [ui/cocoa.m:72-210]()
- [ui/spice-display.c:29-198]()
- [hw/display/virtio-gpu.c:1-156]()
- [include/hw/virtio/virtio-gpu.h:1-95]()
- [hw/display/vga.c:130-187]()
- [hw/display/qxl.c:119-186]()

---

# Page: QEMU Guest Agent

# QEMU Guest Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/interop/qemu-ga.rst](docs/interop/qemu-ga.rst)
- [qga/channel-posix.c](qga/channel-posix.c)
- [qga/channel-win32.c](qga/channel-win32.c)
- [qga/channel.h](qga/channel.h)
- [qga/commands-bsd.c](qga/commands-bsd.c)
- [qga/commands-common-ssh.c](qga/commands-common-ssh.c)
- [qga/commands-common-ssh.h](qga/commands-common-ssh.h)
- [qga/commands-common.h](qga/commands-common.h)
- [qga/commands-linux.c](qga/commands-linux.c)
- [qga/commands-posix-ssh.c](qga/commands-posix-ssh.c)
- [qga/commands-posix.c](qga/commands-posix.c)
- [qga/commands-win32.c](qga/commands-win32.c)
- [qga/commands.c](qga/commands.c)
- [qga/guest-agent-command-state.c](qga/guest-agent-command-state.c)
- [qga/guest-agent-core.h](qga/guest-agent-core.h)
- [qga/main.c](qga/main.c)
- [qga/meson.build](qga/meson.build)
- [qga/qapi-schema.json](qga/qapi-schema.json)
- [qga/service-win32.c](qga/service-win32.c)
- [qga/vss-win32/meson.build](qga/vss-win32/meson.build)
- [qga/vss-win32/vss-debug.cpp](qga/vss-win32/vss-debug.cpp)
- [qga/vss-win32/vss-debug.h](qga/vss-win32/vss-debug.h)

</details>



The **QEMU Guest Agent** (`qemu-ga`) is a daemon running inside a guest virtual machine that provides out-of-band management, monitoring, and operational capabilities across a dedicated serial or socket channel. It bridges host-level control planes (such as libvirt or direct QMP clients) with guest operating system internals, enabling reliable filesystem freezing, guest-executed commands, system time synchronization, power control, and package/service management.

---

## Purpose and Scope

This page documents the internal architecture, QAPI schema design, communication channel abstractions (`GAChannel`), platform-specific implementations (POSIX and Windows), and VSS (Volume Shadow Copy Service) snapshot integration of `qemu-ga`. All implementation files reside primarily under the `qga/` directory in the QEMU source tree [qga/main.c:1-135]().

---

## Architecture and Data Flow

The guest agent is structured as an event-driven daemon powered by GLib's `GMainLoop` [qga/main.c:98-132](). The core execution context is encapsulated in the `GAState` structure, which manages the communication channel, JSON message parsing state, command registration lists, logging handles, and persistence state [qga/main.c:98-132]().

### Core Components and Data Flow

Incoming raw byte streams from the host are read via `GAChannel` abstractions [qga/channel-posix.c:1-235](), [qga/channel-win32.c:1-223]() and fed into a `JSONMessageParser` instance [qga/main.c:99](). Once a complete JSON object representing a QMP command is assembled, it is dispatched through QEMU's QAPI dispatch framework against the global `ga_commands` command list [qga/main.c:135](). Handlers execute native OS calls and return serialized JSON responses back through the channel.

### System Architecture to Code Entity Mapping

```mermaid
graph TD
    subgraph Host ["Host Management Space"]
        QMP["QMP / Libvirt Client"]
    end

    subgraph Guest_Agent_Code ["Guest Agent Code Space (qga/)"]
        Channel["GAChannel (qga/channel.h)"]
        State["GAState struct (qga/main.c)"]
        Parser["JSONMessageParser (qga/main.c)"]
        CmdList["QmpCommandList ga_commands (qga/main.c)"]
        
        subgraph Impl ["Command Implementations"]
            Posix["qmp_guest_shutdown() (commands-posix.c)"]
            Win32["guest_file_open_modes (commands-win32.c)"]
            Common["qmp_guest_info() (commands.c)"]
        end
    end

    QMP -- "JSON-RPC over Virtio Serial" --> Channel
    Channel -- "Raw Byte Stream" --> State
    State --> Parser
    Parser -- "Parsed QDict" --> CmdList
    CmdList --> Posix
    CmdList --> Win32
    CmdList --> Common
```

**Sources:** [qga/main.c:98-135](), [qga/channel-posix.c:1-235](), [qga/channel-win32.c:1-223](), [qga/commands.c:1-82]()

---

## QAPI Schema and Command Protocol

The guest agent communication protocol is governed by the QAPI schema defined in `qga/qapi-schema.json` [qga/qapi-schema.json:1-48](). It mirrors the syntax and structure of the QEMU Monitor Protocol (QMP).

### Stream Synchronization (`guest-sync` and `guest-sync-delimited`)

Because guest agent channels can occasionally contain stale or partially delivered data from previous client sessions or abrupt disconnects, synchronization commands are required upon initial connection:

- `guest-sync`: Echoes back a unique 64-bit integer `id` passed by the client [qga/qapi-schema.json:84-119]().
- `guest-sync-delimited`: Prepends a leading sentinel byte (`0xFF`, defined as `QGA_SENTINEL_BYTE` in [qga/main.c:60]()) to the response. Clients scan for this byte to flush and reset their local JSON parser state [qga/qapi-schema.json:50-82](), [qga/main.c:60]().

### Common Commands Summary

| QAPI Command Name | Purpose | Implementation Source |
|-------------------|---------|----------------------|
| `guest-ping` | Verifies agent responsiveness | [qga/commands.c:57-60]() |
| `guest-info` | Returns agent version and supported command list | [qga/commands.c:75-82]() |
| `guest-shutdown` | Initiates guest powerdown, halt, or reboot | [qga/commands-posix.c:223-272]() |
| `guest-exec` | Executes a command inside the guest with redirected I/O | [qga/commands.c:1-227]() |
| `guest-ssh-add-authorized-keys` | Manages SSH authorized keys for guest users | [qga/commands-posix-ssh.c:169-222]() |

**Sources:** [qga/qapi-schema.json:50-128](), [qga/commands.c:46-82](), [qga/commands-posix-ssh.c:169-222]()

---

## Platform-Specific Command Implementations

While high-level command routing is unified, execution relies heavily on platform-specific backends.

### POSIX Implementation (`commands-posix.c` & `commands-linux.c`)

- **Process Execution**: `ga_run_command()` handles forking child processes (`fork()`, `execvp()`), setting up pipes (`g_unix_open_pipe`), redirecting stdin/stdout/stderr, and reaping child statuses (`waitpid`) [qga/commands-posix.c:103-217]().
- **Filesystem Management**: Linux-specific file system enumeration parses `/proc/self/mountinfo` or `/proc/self/mounts` to discover mount points and device major/minor numbers for `guest-fsfreeze` and `guest-fstrim` [qga/commands-linux.c:78-212]().

### Windows Implementation (`commands-win32.c`)

- **File Handles**: Maintains an internal table (`guest_file_state`) mapping integer file handles to Win32 `HANDLE` objects, translating POSIX-style open modes (e.g., `"r"`, `"wb+"`) into Windows `GENERIC_READ`/`GENERIC_WRITE` and `OPEN_EXISTING`/`CREATE_ALWAYS` flags [qga/commands-win32.c:87-121]().
- **Load Average Emulation**: Computes Unix-style load averages (1m, 5m, 15m) on Windows using performance data counters (`pdh.h`) and exponentially weighted moving averages [qga/commands-win32.c:123-145]().

**Sources:** [qga/commands-posix.c:103-217](), [qga/commands-linux.c:78-212](), [qga/commands-win32.c:87-145]()

---

## Windows VSS Integration for Snapshot Consistency

On Windows guests, `qemu-ga` integrates with the Volume Shadow Copy Service (VSS) via a dedicated provider module (`qga-vss`) to quiesce filesystem writes before a host-level virtual machine snapshot [qga/vss-win32/meson.build:8-22]().

### VSS Architecture and Code Entities

```mermaid
graph TD
    subgraph GA_Core ["Guest Agent Core (commands-win32.c)"]
        VSSReq["qga_vss_fsfreeze()"]
    end

    subgraph VSS_Requester ["VSS Requester (requester.cpp)"]
        ReqStart["CoCreateInstance(CLSID_VSSBackupComponents)"]
    end

    subgraph COM_Provider ["VSS Provider DLL (qga-vss)"]
        Provider["CProvider::OnPrepareSnapshot() (provider.cpp)"]
        Event["SetEvent(hEventFrozen)"]
    end

    VSSReq --> ReqStart
    ReqStart --> Provider
    Provider --> Event
```

**Sources:** [qga/vss-win32/requester.cpp:50-57](), [qga/vss-win32/provider.cpp](), [qga/commands-win32.c:1-50]()

---

## Virtio-Serial and Other Communication Channels

The agent communicates across various transport mechanisms abstracted by `GAChannelMethod` [qga/channel-posix.c:128-235]().

### Transport Channels

- **Virtio-Serial**: The default and optimal transport. On POSIX systems, it opens `/dev/virtio-ports/org.qemu.guest_agent.0` in non-blocking asynchronous mode [qga/channel-posix.c:135-183](). On Windows, it binds to `\\.\Global\org.qemu.guest_agent.0` [qga/main.c:53]().
- **ISA-Serial**: Fallback legacy serial channel (`/dev/ttyS0` or `COM1`) configured for raw 38400 baud byte-streaming [qga/channel-posix.c:184-216]().
- **Unix Listener / Vsock**: Socket-based listeners for container or specialized network namespaces [qga/channel-posix.c:217-237]().

### Channel Abstraction Code Mapping

```mermaid
graph TD
    subgraph Channel_Layer ["Channel Abstraction (qga/channel.h)"]
        Method["GAChannelMethod enum"]
        Chan["GAChannel struct"]
    end

    subgraph Backends ["Platform Backends"]
        PosixBackend["channel-posix.c (g_io_channel_unix_new)"]
        Win32Backend["channel-win32.c (ReadFile / GetOverlappedResult)"]
    end

    Method --> Chan
    Chan --> PosixBackend
    Chan --> Win32Backend
```

**Sources:** [qga/channel-posix.c:128-235](), [qga/channel-win32.c:1-223](), [qga/main.c:44-56]()

---

## Build System and Packaging

`qemu-ga` is defined as a standalone executable in `qga/meson.build` [qga/meson.build:120-124](). 

- **QAPI Code Generation**: Meson invokes the QAPI generator script on `qga/api-schema.json` to produce serialization, command marshalling, and type definition C files (`qga-qapi-commands.c`, `qga-qapi-types.c`, etc.) [qga/meson.build:31-60]().
- **Windows MSI Installer**: When cross-compiling for Windows using MinGW and WiX (`wixl`), Meson generates an MSI installation package including VSS provider registration binaries [qga/meson.build:126-170]().

**Sources:** [qga/meson.build:31-170]()

---

# Summary

The QEMU Guest Agent (`qemu-ga`) provides robust guest lifecycle management through an extensible QAPI schema, asynchronous channel abstractions (`GAChannel`), and native OS integrations. Whether handling process execution via `commands-posix.c`, load calculations via `commands-win32.c`, or snapshot coordination via VSS, `qemu-ga` ensures reliable interaction between host hypervisors and guest operating systems.

---

# References

- [qga/main.c:1-232]()
- [qga/commands.c:1-227]()
- [qga/commands-posix.c:1-253]()
- [qga/commands-win32.c:1-205]()
- [qga/commands-linux.c:1-212]()
- [qga/qapi-schema.json:1-128]()
- [qga/meson.build:1-178]()
- [qga/channel-posix.c:1-235]()
- [qga/channel-win32.c:1-223]()
- [docs/interop/qemu-ga.rst:1-161]()

---

# Page: User-Mode Emulation

# User-Mode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/arm/target_arch_elf.h](bsd-user/arm/target_arch_elf.h)
- [bsd-user/bsd-signal.h](bsd-user/bsd-signal.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-signal.h](bsd-user/freebsd/os-signal.h)
- [bsd-user/freebsd/target_os_thread.h](bsd-user/freebsd/target_os_thread.h)
- [bsd-user/i386/target_arch_elf.h](bsd-user/i386/target_arch_elf.h)
- [bsd-user/i386/target_arch_thread.h](bsd-user/i386/target_arch_thread.h)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/x86_64/target_arch_elf.h](bsd-user/x86_64/target_arch_elf.h)
- [bsd-user/x86_64/target_arch_thread.h](bsd-user/x86_64/target_arch_thread.h)
- [include/elf.h](include/elf.h)
- [include/user/cpu_loop.h](include/user/cpu_loop.h)
- [include/user/mmap.h](include/user/mmap.h)
- [include/user/signal.h](include/user/signal.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/fd-trans.c](linux-user/fd-trans.c)
- [linux-user/fd-trans.h](linux-user/fd-trans.h)
- [linux-user/flat.h](linux-user/flat.h)
- [linux-user/flatload.c](linux-user/flatload.c)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/linuxload.c](linux-user/linuxload.c)
- [linux-user/loader.h](linux-user/loader.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.h](linux-user/strace.h)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uname.c](linux-user/uname.c)
- [linux-user/uname.h](linux-user/uname.h)
- [linux-user/user-internals.h](linux-user/user-internals.h)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [linux-user/vm86.c](linux-user/vm86.c)
- [tests/tcg/arm/hello-arm.c](tests/tcg/arm/hello-arm.c)

</details>



User-Mode Emulation in QEMU enables running binaries compiled for a different CPU architecture (target) on a host system without full machine emulation. Instead of simulating entire hardware, it implements the target user-space ABI and kernel interfaces, allowing cross-architecture application execution with native host OS services.

This page outlines the high-level structure and key components of user-mode emulation, describing ELF loading, CPU emulation, syscall translation, memory management, and signal handling. Detailed information and target-specific implementations are available in the child pages for Linux user emulation and BSD user emulation.

- For details, see [Linux User Emulation](#9.1)
- For details, see [BSD User Emulation](#9.2)

## Architecture Overview

QEMU’s user-mode emulation is separated principally into two directories, distinguishing Linux and BSD target environments:

- `linux-user/` — Implements Linux ABI and syscall semantics [linux-user/main.c:1-60]()
- `bsd-user/` — Implements BSD system call and ABI emulation [bsd-user/main.c:1-55]()

Both utilize QEMU’s Tiny Code Generator (TCG) to perform dynamic translation of target instructions into host machine code, forming the core of CPU emulation.

```mermaid
graph TD
    subgraph "QEMU_User-Mode_Process"
        TB["Target_Binary"] --> ELF["load_elf_binary()<br/>linux-user/elfload.c"]
        ELF --> MM["target_mmap()<br/>linux-user/mmap.c"]
        ELF --> CPUINIT["init_task_state()<br/>linux-user/main.c"]
        CPUINIT --> LOOP["cpu_loop()<br/>include/user/cpu_loop.h"]
        LOOP --> TCGEN["TCG_Translation<br/>accel/tcg/"]
        LOOP --> SYSCALL["do_syscall()<br/>linux-user/syscall.c"]
        SYSCALL --> HOSTSYSCALL["Host_Syscalls"]
        LOOP --> SIGNAL_HDLR["host_signal_handler()<br/>linux-user/signal.c"]
        SIGNAL_HDLR --> HOSTSIGNAL["Host_Signals"]
        LOOP --> PEND_SIG["process_pending_signals()"]
        PEND_SIG --> TARGET_SIG["Target_Signal_Handlers"]
    end
```

Sources: [linux-user/main.c:143-226](), [linux-user/elfload.c:1-100](), [bsd-user/main.c:106-150](), [linux-user/syscall.c:1-40]()

## Core Components

### ELF Binary Loading

User-mode emulation must load target binaries into an emulated virtual address space respecting the target’s ELF format and memory layout. The main ELF loading logic parses headers, allocates target memory segments with `target_mmap()` ([linux-user/mmap.c:177-243]()), and sets up initial stack and execution contexts via helper routines.

Key steps in binary loading include:
1. **ELF Parsing:** Parsing headers and program segments (`linux-user/elfload.c`) [linux-user/elfload.c:189-250]().
2. **Memory Allocation:** Mapping target memory segments using `target_mmap()` for `.text`, `.data`, and `.bss` [linux-user/mmap.c:177-243]().
3. **Data Loading:** Copying program data into allocated virtual address regions.
4. **Stack Setup:** Preparing auxiliary vectors, environment variables, and argument tables [linux-user/qemu.h:27-74]().
5. **CPU Initialization:** Setting up registers and initial CPU state [linux-user/main.c:192-226]().

#### ELF Loading Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant LoaderExec as "loader_exec()"
    participant LoadELF as "load_elf_binary()"
    participant TargetMmap as "target_mmap()"
    participant InitThread as "init_task_state()"
    
    Main->>LoaderExec: Load target binary
    LoaderExec->>LoadELF: Parse ELF headers
    LoadELF->>TargetMmap: Allocate memory segments
    LoadELF->>LoadELF: Setup stack and aux vectors
    LoadELF->>InitThread: Initialize CPU & TaskState
    InitThread->>InitThread: Prepare CPU for execution
```

Sources: [linux-user/elfload.c:189-250](), [linux-user/mmap.c:177-243](), [linux-user/main.c:192-226]()

### CPU Emulation Loop and Translation

QEMU uses TCG (Tiny Code Generator) to emulate CPU instructions for the target architecture.

- The `cpu_loop()` function drives execution across target architectures [bsd-user/main.c:146-149]().
- TCG translates target instructions into host machine code in translation blocks (TBs).
- On encountering system calls, traps, or signals, control is returned to user-mode handling functions.

```mermaid
graph TD
    CPU_LOOP["cpu_loop()<br/>target specific"] --> TCG_GEN["tb_gen_code()<br/>accel/tcg/"]
    TCG_GEN --> TCG_CODE["tcg_gen_code()"]
    CPU_LOOP --> SYSCALL_HANDLER["do_syscall()<br/>linux-user/syscall.c"]
    CPU_LOOP --> SIGNAL_PROC["process_pending_signals()<br/>linux-user/signal.c"]
```

Sources: [bsd-user/main.c:146-149](), [linux-user/signal.c:183-228]()

### System Call Translation

User-mode emulation intercepts target system calls, translates their parameters, and executes equivalent host system calls ensuring ABI compatibility.

- `do_syscall()` dispatches syscalls based on `TARGET_NR_*` syscall numbers defined in `syscall_defs.h` [linux-user/syscall.c:1-40](), [linux-user/syscall_defs.h:1-20]().
- It converts parameters, calls safe host syscall wrappers, and converts return values.
- Errors are mapped from host `errno` to target `errno` conventions.

#### Syscall Dispatch Flow

```mermaid
graph TD
    "Target Syscall Instruction" --> "cpu_loop()"
    "cpu_loop()" --> "do_syscall()"
    "do_syscall()" --> "Syscall Switch"
    
    subgraph "Syscall Switch"
     direction LR
     READ["TARGET_NR_read<br/>safe_read()"]
     WRITE["TARGET_NR_write<br/>safe_write()"]
     OPENAT["TARGET_NR_openat<br/>do_guest_openat()"]
     MMAP["TARGET_NR_mmap<br/>target_mmap()"]
    end
    
    READ --> ERR_MAP["host_to_target_errno()"]
    WRITE --> ERR_MAP
    OPENAT --> ERR_MAP
    MMAP --> ERR_MAP
    
    ERR_MAP --> "Return to cpu_loop"
```

Sources: [linux-user/syscall.c:1-40](), [linux-user/syscall_defs.h:1-30](), [linux-user/qemu.h:176-180]()

### Memory Management and Address Space

Emulating a target process’s memory space requires mapping and protecting memory regions consistent with target semantics.

- `target_mmap()` manages virtual memory mappings emulating the target’s address space, using locking via `mmap_lock()` [linux-user/mmap.c:40-58]().
- Memory protection changes are applied by `target_mprotect()` [linux-user/mmap.c:177-205]().
- Heap management and `brk` space expansion are handled by `do_brk()` [linux-user/qemu.h:176]().

#### Memory Management Interaction

```mermaid
graph TD
    TGT_MMAP["target_mmap()"] --> VALIDATE["validate_prot_to_pageflags()"]
    VALIDATE --> RANGECHECK["guest_range_valid_untagged()"]
    RANGECHECK --> VMA_FIND["mmap_find_vma()"]
    VMA_FIND --> HOST_MMAP["Host mmap()"]
    HOST_MMAP --> PAGEFLAGS["page_set_flags()"]
    
    TARGET_VA["Target Virtual Address"] --> UNTAG["g2h_untagged()"]
    UNTAG --> OFFSET["+ guest_base"]
    OFFSET --> HOST_VA["Host Virtual Address"]
```

Sources: [linux-user/mmap.c:40-155](), [linux-user/mmap.c:177-205](), [linux-user/qemu.h:176]()

### Signal Handling

QEMU’s user-mode emulation implements signals by intercepting host OS signals and delivering them as target signals to the emulated process:

- `host_signal_handler()` intercepts host signals [linux-user/signal.c:47-55]().
- It translates the signal number between host and target with `host_to_target_signal()` [linux-user/signal.c:74-84]().
- Signals are recorded in `TaskState.sigtab` and processed upon returning to the guest [linux-user/qemu.h:138-140]().
- `do_sigprocmask()` manages signal masks [linux-user/signal.c:205-228]().

#### Signal Delivery Flow

```mermaid
graph TD
    HOST_SIGNAL["Host Signal Raised"] --> HANDLER["host_signal_handler()<br/>linux-user/signal.c"]
    HANDLER --> SIG_TRANSLATE["host_to_target_signal()"]
    SIG_TRANSLATE --> QUEUE["Queue signal in TaskState.sigtab"]
    QUEUE --> BLOCK_SIG["block_signals()"]
    BLOCK_SIG --> CPU_LOOP_EXIT["cpu_loop_exit()"]
    CPU_LOOP_EXIT --> PENDING_SIG["process_pending_signals()"]
    PENDING_SIG --> SETUP_FRAME["setup_frame()<br/>Arch-specific"]
    SETUP_FRAME --> TARGET_HANDLER["Target Signal Handler"]
```

The `TaskState` structure [linux-user/qemu.h:103-174]() maintains signal masks, pending signals, sigaltstack info, and thread-specific state.

Sources: [linux-user/signal.c:47-228](), [linux-user/qemu.h:103-174]()

## Implementation Details and Internal Data Structures

### TaskState Structure

The `TaskState` structure tracks per-thread emulation state including [linux-user/qemu.h:103-174][]:
- Emulated thread ID (`ts_tid`)
- Signal handling state (signal masks, sigaltstack, pending signals)
- Pointer to loaded image info (`*info`)
- Syscall dispatch state and restart control

### image_info Structure

Stores ELF loading details and memory layout for the target process [linux-user/qemu.h:27-74][]:
- Segment limits for code, data, `brk`, stack
- Auxiliary vector and environment pointers
- ELF flags and personality information

### Directory Structure

- `linux-user/` contains syscall dispatch (`syscall.c`), ELF loading (`elfload.c`), signal handling (`signal.c`), and memory management (`mmap.c`).
- `bsd-user/` provides parallel functionality for BSD targets including FreeBSD syscall emulation and signal handling.

For comprehensive target-specific details, see the child pages:
- [Linux User Emulation](#9.1)
- [BSD User Emulation](#9.2)

---

Sources:  
[linux-user/main.c:143-226](), [linux-user/elfload.c:1-100](), [linux-user/syscall.c:1-40](), [linux-user/mmap.c:40-205](), [linux-user/signal.c:47-228](), [linux-user/qemu.h:27-174](), [bsd-user/main.c:106-150]()

---

# Page: Linux User Emulation

# Linux User Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/arm/target_arch_elf.h](bsd-user/arm/target_arch_elf.h)
- [bsd-user/bsd-signal.h](bsd-user/bsd-signal.h)
- [bsd-user/bsdload.c](bsd-user/bsdload.c)
- [bsd-user/elfload.c](bsd-user/elfload.c)
- [bsd-user/freebsd/os-signal.h](bsd-user/freebsd/os-signal.h)
- [bsd-user/freebsd/target_os_thread.h](bsd-user/freebsd/target_os_thread.h)
- [bsd-user/i386/target_arch_elf.h](bsd-user/i386/target_arch_elf.h)
- [bsd-user/i386/target_arch_thread.h](bsd-user/i386/target_arch_thread.h)
- [bsd-user/main.c](bsd-user/main.c)
- [bsd-user/mmap.c](bsd-user/mmap.c)
- [bsd-user/qemu.h](bsd-user/qemu.h)
- [bsd-user/signal-common.h](bsd-user/signal-common.h)
- [bsd-user/signal.c](bsd-user/signal.c)
- [bsd-user/x86_64/target_arch_elf.h](bsd-user/x86_64/target_arch_elf.h)
- [bsd-user/x86_64/target_arch_thread.h](bsd-user/x86_64/target_arch_thread.h)
- [docs/system/arm/emulation.rst](docs/system/arm/emulation.rst)
- [include/elf.h](include/elf.h)
- [include/user/cpu_loop.h](include/user/cpu_loop.h)
- [include/user/mmap.h](include/user/mmap.h)
- [include/user/signal.h](include/user/signal.h)
- [linux-user/aarch64/elfload.c](linux-user/aarch64/elfload.c)
- [linux-user/aarch64/target_elf.h](linux-user/aarch64/target_elf.h)
- [linux-user/aarch64/target_proc.h](linux-user/aarch64/target_proc.h)
- [linux-user/alpha/elfload.c](linux-user/alpha/elfload.c)
- [linux-user/alpha/target_elf.h](linux-user/alpha/target_elf.h)
- [linux-user/arm/elfload.c](linux-user/arm/elfload.c)
- [linux-user/arm/target_elf.h](linux-user/arm/target_elf.h)
- [linux-user/arm/target_proc.h](linux-user/arm/target_proc.h)
- [linux-user/elfload.c](linux-user/elfload.c)
- [linux-user/fd-trans.c](linux-user/fd-trans.c)
- [linux-user/fd-trans.h](linux-user/fd-trans.h)
- [linux-user/flat.h](linux-user/flat.h)
- [linux-user/flatload.c](linux-user/flatload.c)
- [linux-user/hexagon/elfload.c](linux-user/hexagon/elfload.c)
- [linux-user/hexagon/target_elf.h](linux-user/hexagon/target_elf.h)
- [linux-user/hexagon/target_proc.h](linux-user/hexagon/target_proc.h)
- [linux-user/hppa/elfload.c](linux-user/hppa/elfload.c)
- [linux-user/hppa/target_elf.h](linux-user/hppa/target_elf.h)
- [linux-user/hppa/target_proc.h](linux-user/hppa/target_proc.h)
- [linux-user/i386/elfload.c](linux-user/i386/elfload.c)
- [linux-user/i386/target_elf.h](linux-user/i386/target_elf.h)
- [linux-user/i386/target_proc.h](linux-user/i386/target_proc.h)
- [linux-user/ioctls.h](linux-user/ioctls.h)
- [linux-user/linux_loop.h](linux-user/linux_loop.h)
- [linux-user/linuxload.c](linux-user/linuxload.c)
- [linux-user/loader.h](linux-user/loader.h)
- [linux-user/loongarch64/elfload.c](linux-user/loongarch64/elfload.c)
- [linux-user/loongarch64/target_elf.h](linux-user/loongarch64/target_elf.h)
- [linux-user/loongarch64/target_proc.h](linux-user/loongarch64/target_proc.h)
- [linux-user/m68k/elfload.c](linux-user/m68k/elfload.c)
- [linux-user/m68k/target_elf.h](linux-user/m68k/target_elf.h)
- [linux-user/m68k/target_proc.h](linux-user/m68k/target_proc.h)
- [linux-user/main.c](linux-user/main.c)
- [linux-user/microblaze/elfload.c](linux-user/microblaze/elfload.c)
- [linux-user/microblaze/target_elf.h](linux-user/microblaze/target_elf.h)
- [linux-user/microblaze/target_proc.h](linux-user/microblaze/target_proc.h)
- [linux-user/mips/elfload.c](linux-user/mips/elfload.c)
- [linux-user/mips/target_elf.h](linux-user/mips/target_elf.h)
- [linux-user/mips/target_proc.h](linux-user/mips/target_proc.h)
- [linux-user/mips64/elfload.c](linux-user/mips64/elfload.c)
- [linux-user/mips64/target_elf.h](linux-user/mips64/target_elf.h)
- [linux-user/mmap.c](linux-user/mmap.c)
- [linux-user/qemu.h](linux-user/qemu.h)
- [linux-user/signal-common.h](linux-user/signal-common.h)
- [linux-user/signal.c](linux-user/signal.c)
- [linux-user/sparc/cpu_loop.h](linux-user/sparc/cpu_loop.h)
- [linux-user/sparc/elfload.c](linux-user/sparc/elfload.c)
- [linux-user/sparc/target_elf.h](linux-user/sparc/target_elf.h)
- [linux-user/strace.c](linux-user/strace.c)
- [linux-user/strace.h](linux-user/strace.h)
- [linux-user/strace.list](linux-user/strace.list)
- [linux-user/syscall.c](linux-user/syscall.c)
- [linux-user/syscall_defs.h](linux-user/syscall_defs.h)
- [linux-user/syscall_types.h](linux-user/syscall_types.h)
- [linux-user/trace-events](linux-user/trace-events)
- [linux-user/uname.c](linux-user/uname.c)
- [linux-user/uname.h](linux-user/uname.h)
- [linux-user/user-internals.h](linux-user/user-internals.h)
- [linux-user/user-mmap.h](linux-user/user-mmap.h)
- [linux-user/vm86.c](linux-user/vm86.c)
- [linux-user/x86_64/elfload.c](linux-user/x86_64/elfload.c)
- [linux-user/x86_64/target_elf.h](linux-user/x86_64/target_elf.h)
- [target/arm/cpu-max.c](target/arm/cpu-max.c)
- [target/arm/cpu32-stubs.c](target/arm/cpu32-stubs.c)
- [target/arm/meson.build](target/arm/meson.build)
- [target/arm/tcg/cpregs-at.c](target/arm/tcg/cpregs-at.c)
- [target/arm/tcg/cpu-max-v8.c](target/arm/tcg/cpu-max-v8.c)
- [target/arm/tcg/cpu-v7m.c](target/arm/tcg/cpu-v7m.c)
- [target/arm/tcg/cpu32.c](target/arm/tcg/cpu32.c)
- [target/arm/tcg/cpu64.c](target/arm/tcg/cpu64.c)
- [target/arm/tcg/meson.build](target/arm/tcg/meson.build)
- [target/arm/tcg/stubs32.c](target/arm/tcg/stubs32.c)
- [target/hexagon/cpu-qom.h](target/hexagon/cpu-qom.h)
- [tests/tcg/arm/hello-arm.c](tests/tcg/arm/hello-arm.c)

</details>



The Linux user-mode emulation subsystem in QEMU enables execution of Linux binaries compiled for a foreign architecture directly on a host Linux system. It performs this by emulating the target CPU architecture and translating guest Linux system calls into appropriate host kernel calls, while managing the guest process's virtual memory and signal state within the host process.

This page details the inner workings of the **linux-user** implementation, covering syscall dispatching, ELF binary loading, Linux signal delivery emulation, memory mapping (`mmap`) emulation, and the organization of per-architecture support directories.

---

## 1. System Call Dispatch

System call emulation is central to the linux-user mode. When the guest binary executes a Linux system call (e.g., via the `syscall` or `svc` instruction), it traps into QEMU. The Linux-user code intercepts these traps and dispatches the syscall to host equivalents, performing argument translation, permission checks, and result conversion.

### Key Components and Data Flow

- The entry is the `do_syscall()` function in `linux-user/syscall.c`. It fetches the syscall number and arguments from the guest CPU registers according to the guest ABI and architecture calling conventions `[linux-user/syscall.c:1-219]()`.
- Argument structures that contain pointers (e.g., `stat`, `timeval`) are translated between guest and host representations by generated `target_to_host_struct_*` functions defined in the syscall thunk layer.
- The actual host system call is invoked securely via the `safe_syscall()` wrapper `[linux-user/syscall.c:141]`. This wrapper handles interruptible syscalls and signals transparently to avoid breaking multithreaded host library consistency.
- Return values along with special `errno` conversions are translated back to guest and stored in guest registers.
- Support for strace-style syscall logging is implemented in `linux-user/strace.c` using a syscall name table and formatting callbacks `[linux-user/strace.c:26-36]()`.

### Syscall Dispatch Diagram

```mermaid
graph LR
    subgraph "Guest CPU"
        G_CALL["Guest triggers syscall trap"]
        G_REGS["Guest ABI Registers"]
    end

    subgraph "Code Entity Space"
        DISP["do_syscall()"]
        ARG_CONV["target_to_host_struct_*()"]
        SAFE_CALL["safe_syscall()"]
        LOGGING["strace logging"]
    end

    subgraph "Host Kernel"
        HOST_SYSCALL["Host syscall interface"]
    end

    G_CALL --> DISP
    G_REGS --> DISP
    DISP --> ARG_CONV
    ARG_CONV --> SAFE_CALL
    SAFE_CALL --> HOST_SYSCALL
    HOST_SYSCALL --> DISP
    DISP --> LOGGING
    DISP --> G_REGS
```

Sources: `[linux-user/syscall.c:1-219]()`, `[linux-user/syscall_defs.h:1-179]()`, `[linux-user/strace.c:1-110]()`

---

## 2. ELF Loading and Address Space Management

Loading guest Linux binaries involves parsing ELF headers, mapping program segments correctly, and setting up a guest stack and auxiliary vector.

### ELF Loading Process

- Implemented in `linux-user/elfload.c`, which is a user-space port of Linux ELF loading code `[linux-user/elfload.c:1]()`.
- ELF header and program header (`phdr`) structures are byte-swapped if guest and host endianness differ via `bswap_ehdr()` and `bswap_phdr()` `[linux-user/elfload.c:189-210]()`.
- The `image_info` structure tracks segment boundaries (code, data, bss) and other details such as `load_bias`, `start_code`, `end_data`, `entry` point, and stack start location `[linux-user/qemu.h:27-74]()`.
- Guest ELF personality flags (e.g., `PER_LINUX`, `ADDR_NO_RANDOMIZE`) are recognized and used to adapt the loading `[linux-user/elfload.c:49-93]()`.
- Auxiliary vectors (`auxv` entries) are created and populated, including `AT_PHDR`, `AT_ENTRY`, `AT_RANDOM`, providing information expected by Linux user space binaries.

### Address Space and Memory Mapping

- QEMU emulates the guest process address space by mapping guest pages into host virtual memory.
- The `target_mprotect` and `target_mmap` functions in `linux-user/mmap.c` manage the underlying host `mmap()`, handling alignment and permission flags correctly `[linux-user/mmap.c:177-224]()`.
- To protect these mappings, a recursive mutex `mmap_mutex` is acquired on all mmap/munmap operations to ensure consistency `[linux-user/mmap.c:37-58]()`.
- Shared memory regions (e.g., SysV and POSIX shared memory) are tracked via an interval tree (`shm_regions`) for accurate mmap/munmap emulation `[linux-user/mmap.c:78-113]()`.
- Permission validations ensure only valid combinations of `PROT_READ`, `PROT_WRITE`, `PROT_EXEC` and architecture-specific permission bits (like ARM BTI, MTE) are respected `[linux-user/mmap.c:120-151]()`.

### ELF Loading and Memory Mapping Diagram

```mermaid
graph TD
    subgraph "linux-user/elfload.c"
        ELF_PARSE["load_elf_binary()"]
        BSWAP["bswap_ehdr() / bswap_phdr()"]
        MAP_SEGMENTS["target_mmap() segments"]
        SETUP_AUXV["Auxiliary vector setup"]
        IMAGE_INFO["struct image_info"]
    end

    subgraph "linux-user/mmap.c"
        MMAP_LOCK["mmap_lock()"]
        MAP_HOST["Host mmap/munmap"]
        SHM_REGIONS["shm_regions interval tree"]
        PROT_CHECK["validate_prot_to_pageflags()"]
    end

    ELF_PARSE --> BSWAP
    BSWAP --> MAP_SEGMENTS
    MAP_SEGMENTS --> IMAGE_INFO
    IMAGE_INFO --> SETUP_AUXV
    
    MAP_SEGMENTS --> MMAP_LOCK
    MMAP_LOCK --> PROT_CHECK
    PROT_CHECK --> MAP_HOST
    MAP_HOST --> SHM_REGIONS
```

Sources: `[linux-user/elfload.c:1-219]()`, `[linux-user/mmap.c:37-151]()`, `[linux-user/qemu.h:27-74]()`

---

## 3. Signal Delivery and Handling

Linux signal semantics are emulated to deliver signals from the host to the guest process correctly, preserving guest virtual CPU context.

### Signal Emulation Workflow

- Host signals are intercepted by QEMU's `host_signal_handler()` (registered at startup) `[linux-user/signal.c:47-48]()`.
- Signals are translated between host and guest signal numbers using `host_to_target_signal_table` and `target_to_host_signal_table` maps `[linux-user/signal.c:65-95]()`.
- When a host signal is received, the guest `TaskState` for the current thread marks the signal as pending and saves signal info (`target_siginfo_t`) `[linux-user/qemu.h:98-174]`, `[linux-user/signal.c:47-48]()`.
- After the guest CPU finishes executing a Translation Block (TB), `process_pending_signals()` is called to handle pending signals if any `[linux-user/signal.c:183-196]()`.
- The guest context is suspended, and a guest signal frame containing `ucontext` and `siginfo` is pushed onto the guest stack. The guest PC is redirected to the registered signal handler `[linux-user/signal.c:45]()`.
- The guest system call `sigreturn` lets the guest restore its saved context after handling the signal.
- Signal masks, `sigaltstack`, and signal actions (`sigact_table`) are all faithfully emulated per Linux behavior `[linux-user/signal.c:45]()`.
- Special care ensures signals like `SIGSEGV` and `SIGBUS` cannot be masked during guest execution for correctness `[linux-user/qemu.h:143-144]()`.

### Signal State and Key Structures

| Component | Description | Code Reference |
|---|---|---|
| `sigact_table` | Guest signal handlers/actions table | `[linux-user/signal.c:45]()` |
| `TaskState` | Per-thread state - signal masks, pending signals | `[linux-user/qemu.h:103-174]()` |
| `target_siginfo_t` | Guest's signal info structure | `[linux-user/signal.c:43]()` |
| Signal number translation tables | Maps between host and guest signal numbers | `[linux-user/signal.c:65-95]()` |

### Signal Delivery Diagram

```mermaid
graph LR
    HOST_SIG["host_signal_handler()"]
    TASK_STATE["TaskState->signal_pending"]
    CPU_LOOP["cpu_loop() TB completion"]
    PROCESS_SIG["process_pending_signals()"]
    PUSH_FRAME["Push guest sigframe"]
    JMP_HANDLER["Redirect guest PC"]
    SIGRETURN["Guest sigreturn syscall"]

    HOST_SIG --> TASK_STATE
    TASK_STATE --> CPU_LOOP
    CPU_LOOP --> PROCESS_SIG
    PROCESS_SIG --> PUSH_FRAME --> JMP_HANDLER
    SIGRETURN --> CPU_LOOP
```

Sources: `[linux-user/signal.c:45-228]`, `[linux-user/qemu.h:98-174]()`

---

## 4. Per-Architecture Support

The `linux-user/` directory contains subdirectories for each supported architecture (e.g., `aarch64/`, `arm/`, `i386/`, `x86_64/`, `mips/`, `loongarch64/`, `hppa/`) where architecture-specific code resides.

### Architecture Specifics

- Each architecture directory typically contains:
  - **`elfload.c` and `target_elf.h`** defining ELF loading and auxiliary vector setup for that architecture.
  - CPU ABI and calling convention definitions that adjust syscall argument handling (`target_syscall.h`, `syscall_defs.h`).
  - Specializations for signal trampoline code, memory mappings, and register saving/restoring during signal delivery.
  - CPU loop main entry points (`cpu_loop()`) to run TCG CPUs or user-mode CPU state machines `[linux-user/user-internals.h]`.
- For example, `linux-user/aarch64/elfload.c` contains AArch64-specific ELF loading routines taking into account AArch64 ABI quirks and GNU property notes.
- The main linux-user code interacts with these arch-specific modules by including the proper `target_*` headers and using arch-specific build options.

Sources: `[linux-user/qemu.h:1-214]()`, `[linux-user/elfload.c:1-219]()`

---

# Appendices: Summary Diagrams

## User-Mode Execution Overview in linux-user

```mermaid
graph TD
    subgraph "linux-user/main.c"
        MAIN["main()"]
        LOAD_BIN["load_elf_binary()"]
        INIT_CPU["cpu_create()"]
        CPU_LOOP["cpu_loop()"]
    end

    subgraph "System Call Handling"
        SYSCALL_TRAP["Guest syscall trap"]
        DO_SYSCALL["do_syscall()"]
        SAFE_SYSCALL["safe_syscall()"]
        HOST_SYSCALL["Host kernel syscall"]
        STRACE["strace logging"]
    end

    subgraph "Signal Handling"
        HOST_SIG["host_signal_handler()"]
        PROCESS_SIG["process_pending_signals()"]
        GUEST_SIG_HANDLER["Guest signal frame setup"]
        SIGRETURN["Guest sigreturn syscall"]
    end

    MAIN --> LOAD_BIN --> INIT_CPU --> CPU_LOOP
    CPU_LOOP --> SYSCALL_TRAP --> DO_SYSCALL --> SAFE_SYSCALL --> HOST_SYSCALL --> DO_SYSCALL --> CPU_LOOP
    DO_SYSCALL --> STRACE
    CPU_LOOP --> PROCESS_SIG --> GUEST_SIG_HANDLER --> CPU_LOOP
    SIGRETURN --> CPU_LOOP
    HOST_SIG --> PROCESS_SIG
```

Sources: `[linux-user/main.c:1-226]`, `[linux-user/syscall.c:1-219]`, `[linux-user/signal.c:1-228]()`

## Key Data Structures Mapping

```mermaid
classDiagram
    class TaskState {
        +pid_t ts_tid
        +sigset_t signal_mask
        +int signal_pending
        +image_info *info
        +linux_binprm *bprm
        +target_sigaltstack sigaltstack_used
        +emulated_sigtable[sigtab]
    }

    class image_info {
        +abi_ulong load_bias
        +abi_ulong load_addr
        +abi_ulong phdr_addr
        +abi_ulong start_code
        +abi_ulong end_code
        +abi_ulong brk
        +abi_ulong start_stack
        +bool exec_stack
        +int personality
    }

    class target_siginfo_t {
        // guest siginfo layout matching Linux ABI
    }

    class sigact_table {
      <<array>>
      - struct target_sigaction sigact_table[TARGET_NSIG]
    }

    TaskState "1" --> "1" image_info : contains
    TaskState "1" --> "*" target_siginfo_t : stores guest signals
    sigact_table ..> TaskState : signal actions
```

Sources: `[linux-user/qemu.h:27-174]`, `[linux-user/signal.c:45]()`

# End of Linux User Emulation documentation page.

---

# Page: BSD User Emulation

# BSD User Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bsd-user/aarch64/target.h](bsd-user/aarch64/target.h)
- [bsd-user/arm/target.h](bsd-user/arm/target.h)
- [bsd-user/bsd-file.h](bsd-user/bsd-file.h)
- [bsd-user/bsd-mem.c](bsd-user/bsd-mem.c)
- [bsd-user/bsd-mem.h](bsd-user/bsd-mem.h)
- [bsd-user/bsd-proc.c](bsd-user/bsd-proc.c)
- [bsd-user/bsd-proc.h](bsd-user/bsd-proc.h)
- [bsd-user/bsd-socket.c](bsd-user/bsd-socket.c)
- [bsd-user/bsd-socket.h](bsd-user/bsd-socket.h)
- [bsd-user/freebsd/meson.build](bsd-user/freebsd/meson.build)
- [bsd-user/freebsd/os-extattr.c](bsd-user/freebsd/os-extattr.c)
- [bsd-user/freebsd/os-file.h](bsd-user/freebsd/os-file.h)
- [bsd-user/freebsd/os-misc.h](bsd-user/freebsd/os-misc.h)
- [bsd-user/freebsd/os-proc.c](bsd-user/freebsd/os-proc.c)
- [bsd-user/freebsd/os-proc.h](bsd-user/freebsd/os-proc.h)
- [bsd-user/freebsd/os-socket.c](bsd-user/freebsd/os-socket.c)
- [bsd-user/freebsd/os-socket.h](bsd-user/freebsd/os-socket.h)
- [bsd-user/freebsd/os-stat.h](bsd-user/freebsd/os-stat.h)
- [bsd-user/freebsd/os-sys.c](bsd-user/freebsd/os-sys.c)
- [bsd-user/freebsd/os-syscall.c](bsd-user/freebsd/os-syscall.c)
- [bsd-user/freebsd/os-thread.c](bsd-user/freebsd/os-thread.c)
- [bsd-user/freebsd/os-thread.h](bsd-user/freebsd/os-thread.h)
- [bsd-user/freebsd/os-time.c](bsd-user/freebsd/os-time.c)
- [bsd-user/freebsd/os-time.h](bsd-user/freebsd/os-time.h)
- [bsd-user/freebsd/qemu-os.h](bsd-user/freebsd/qemu-os.h)
- [bsd-user/freebsd/scripts/syscallhdr.sh](bsd-user/freebsd/scripts/syscallhdr.sh)
- [bsd-user/i386/target.h](bsd-user/i386/target.h)
- [bsd-user/meson.build](bsd-user/meson.build)
- [bsd-user/plugin-api.c](bsd-user/plugin-api.c)
- [bsd-user/qemu-bsd.h](bsd-user/qemu-bsd.h)
- [bsd-user/syscall_defs.h](bsd-user/syscall_defs.h)
- [bsd-user/thunk.c](bsd-user/thunk.c)
- [bsd-user/x86_64/target.h](bsd-user/x86_64/target.h)
- [common-user/plugin-api.c.inc](common-user/plugin-api.c.inc)
- [include/exec/page-protection.h](include/exec/page-protection.h)
- [linux-user/gen-vdso-elfn.c.inc](linux-user/gen-vdso-elfn.c.inc)
- [linux-user/gen-vdso.c](linux-user/gen-vdso.c)
- [linux-user/meson.build](linux-user/meson.build)
- [linux-user/plugin-api.c](linux-user/plugin-api.c)
- [plugins/api-system.c](plugins/api-system.c)
- [plugins/api-user.c](plugins/api-user.c)

</details>



The BSD user emulation subsystem in QEMU provides a FreeBSD-compatible user-mode emulation environment. It enables running FreeBSD user binaries on hosts that differ in architecture or operating system by translating system calls, handling signals, managing memory mappings, loading ELF binaries, and supporting per-architecture targets.

This page offers an in-depth technical overview of the BSD user emulation components, focusing on the FreeBSD syscall implementation, signal handling, memory management (`mmap`), ELF binary loading, and the organization of architecture-specific emulation targets.

---

## 1. FreeBSD Syscall Implementation

At the heart of BSD user emulation is the FreeBSD syscall implementation, primarily located in `bsd-user/freebsd/os-syscall.c` [bsd-user/freebsd/os-syscall.c:1-204](). Here, QEMU intercepts user binary system calls and translates them to corresponding host system calls, handling all necessary data conversions and error mappings.

### Key Elements and Techniques

- **Safe Syscall Wrappers:** The code declares `safe_syscallN` macros for various syscall interfaces such as `open`, `read`, `write`, `ppoll`, and others [bsd-user/freebsd/os-syscall.c:58-80](). These ensure safe interaction with user-provided pointers and memory regions.
- **Errno Conversion:** Errors returned from host syscalls are translated to FreeBSD target errno via `host_to_target_errno()` and wrapped using `get_errno()` [bsd-user/freebsd/os-syscall.c:122-139]().
- **I/O Vector Support:** To handle vectored I/O syscalls like `readv` and `writev`, `lock_iovec()` locks and copies the target `target_iovec` array to host memory, allowing safe passing to host syscalls [bsd-user/freebsd/os-syscall.c:151-187](). `helper_unlock_iovec()` then cleans up this temporary memory [bsd-user/freebsd/os-syscall.c:151-163]().
- **Modular BSD Subsystem:** The syscall handling relies on independent submodules for different syscall groups—file operations (`bsd-file.h`), ioctl calls (`bsd-ioctl.h`), memory management (`bsd-mem.h`), process operations (`bsd-proc.h`), socket API (`bsd-socket.h`), signal handling, and miscellaneous syscalls [bsd-user/freebsd/os-syscall.c:37-55](). Data types and definitions are declared in `bsd-user/syscall_defs.h` [bsd-user/syscall_defs.h:1-232]().

### System Call Dispatch Data Flow

```mermaid
flowchart TD
    subgraph "Guest Space"
        A["Guest Binary Issues Syscall"]
    end
    subgraph "QEMU Trap & Dispatch Layer"
        B["target_cpu_do_interrupt() / Trap Handler"]
        C["do_freebsd_syscall()"]
    end
    subgraph "Shim & Conversion Layer"
        D["lock_user() / lock_iovec()"]
        E["do_bsd_read() / do_bsd_open()"]
    end
    subgraph "Host OS"
        F["safe_read() / safe_open()"]
        G["host_to_target_errno()"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> A
```

Sources:
- `bsd-user/freebsd/os-syscall.c:1-204`
- `bsd-user/syscall_defs.h:1-232`
- `bsd-user/bsd-file.h:1-44`

---

## 2. Signal Handling in BSD User Emulation

Signal processing in BSD user emulation is critical to provide correct POSIX semantics to the target process, especially for synchronous exceptions, asynchronous interrupts, and signal mask management.

### Task State and Signal Tables

The core runtime state management for signals resides in the `TaskState` structure, declared in `bsd-user/qemu.h`. This structure maintains the thread ID, signal pending flags, arrays of target signal information (`sigtab[]`), signal masks corresponding to guest thread requests, and state associated with `sigsuspend` syscalls [bsd-user/qemu.h:64-124]().

### Signal Delivery Flow

- Inbound signals set the `signal_pending` flag and enqueue associated `target_siginfo_t` data in the emulation signal table.
- The QEMU main loop polls for pending signals and invokes signal processing routines.
- Signal masks and `sigaltstack` settings are respected, matching FreeBSD's expected behavior.

Sources:
- `bsd-user/freebsd/os-syscall.c:35-55`
- `bsd-user/bsd-proc.h:1-30`

---

## 3. Memory Management and mmap Emulation

Memory mapping is a vital interface in user-mode emulation to mimic the target virtual address space layout and permissions in the QEMU process address space.

### Target mmap Implementation

`target_mmap()` is the core function that performs the actual memory map/unmap operations, translating target addresses and flags into host memory operations. Associated shims like `do_bsd_mmap()`, `do_bsd_munmap()`, and `do_bsd_mprotect()` are defined in `bsd-user/bsd-mem.h` [bsd-user/bsd-mem.h:53-78]().

- Aligns target addresses and sizes to host page boundaries.
- Locks the mmap mutex via `mmap_lock()` to ensure safe concurrent access [bsd-user/bsd-mem.h:159]().
- Translates target protection flags to host equivalents.
- Handles advice flags such as `MADV_DONTNEED` in `do_bsd_madvise()` [bsd-user/bsd-mem.h:121-172]().

### Example Control Flow of `do_bsd_mprotect`

```mermaid
flowchart TD
    A["do_bsd_mprotect(addr, len, prot)"] --> B["mmap_lock()"]
    B --> C["target_mprotect(addr, len, prot)"]
    C --> D{"Valid guest range?"}
    D -->|No| E["Return -TARGET_EINVAL"]
    D -->|Yes| F["Call host mprotect() on host pages"]
    F --> G["Update page protection flags in page table"]
    G --> H["mmap_unlock()"]
    H --> I["Return result to guest"]
```

Sources:
- `bsd-user/bsd-mem.h:1-210`

---

## 4. ELF Loading

Executing a BSD user binary requires correctly loading and preparing ELF executables, setting up the virtual memory layout expected by the FreeBSD user process.

### ELF Loading Workflow

The ELF loading logic is primarily in `bsd-user/elfload.c` and `bsd-user/bsdload.c`. These modules cooperate to:
- Read and interpret ELF headers and program headers.
- Swap endianness fields if the target differs from the host architecture.
- Map ELF segments into target virtual address space using `target_mmap()`.
- Copy arguments and environment strings to target stack pages.
- Set up auxiliary vector entries (`AUXV`) for process startup.

Sources:
- `bsd-user/meson.build:9-24`

---

## 5. Per-Architecture Target Directories

FreeBSD user emulation in QEMU supports multiple CPU architectures. Each architecture has its dedicated target directory under `bsd-user/` (e.g., `bsd-user/i386/`, `bsd-user/x86_64/`, `bsd-user/arm/`, `bsd-user/aarch64/`).

### Role of Architecture Directories

These contain architecture-specific files such as:
- `target.h` — defines target CPU ABI, register definitions, and page sizes.
- `target_arch_elf.h` — ELF header structures and machine-specific relocation flags.
- CPU state management code and syscall argument handling tailored for the architecture.

### Subsystem Build Organization

The build integration for BSD user is defined in `bsd-user/meson.build` [bsd-user/meson.build:1-34](), which pulls in OS-specific glue and libraries like `libelf`, `libprocstat`, and `libkvm` [bsd-user/meson.build:26-32]().

```mermaid
graph TB
    subgraph "bsd-user/"
        A["meson.build"]
        B["bsd-syscall.c / os-syscall.c"]
        C["elfload.c & bsdload.c"]
        D["mmap.c"]
    end
    subgraph "Architecture Target Dirs"
        E["i386/target.h"]
        F["x86_64/target.h"]
        G["arm/target.h"]
        H["aarch64/target.h"]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
```

Sources:
- `bsd-user/meson.build:1-35`
- `bsd-user/freebsd/meson.build:1-17`

---

**Sources:**  
- `bsd-user/freebsd/os-syscall.c:1-204`  
- `bsd-user/syscall_defs.h:1-232`  
- `bsd-user/bsd-file.h:1-44`  
- `bsd-user/bsd-mem.h:1-210`  
- `bsd-user/meson.build:1-35`  
- `bsd-user/freebsd/meson.build:1-17`

---

# Page: Live Migration

# Live Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/s390x/s390-skeys-kvm.c](hw/s390x/s390-skeys-kvm.c)
- [hw/s390x/s390-skeys.c](hw/s390x/s390-skeys.c)
- [hw/s390x/s390-stattrib-kvm.c](hw/s390x/s390-stattrib-kvm.c)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [hw/s390x/trace-events](hw/s390x/trace-events)
- [include/hw/s390x/storage-attributes.h](include/hw/s390x/storage-attributes.h)
- [include/hw/s390x/storage-keys.h](include/hw/s390x/storage-keys.h)
- [include/migration/colo.h](include/migration/colo.h)
- [include/migration/cpr.h](include/migration/cpr.h)
- [include/migration/failover.h](include/migration/failover.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/colo-failover.c](migration/colo-failover.c)
- [migration/colo.c](migration/colo.c)
- [migration/cpr-exec.c](migration/cpr-exec.c)
- [migration/cpr-transfer.c](migration/cpr-transfer.c)
- [migration/cpr.c](migration/cpr.c)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate-types.c](migration/vmstate-types.c)
- [migration/vmstate.c](migration/vmstate.c)
- [qapi/migration.json](qapi/migration.json)
- [scripts/analyze-migration.py](scripts/analyze-migration.py)
- [tests/unit/test-vmstate.c](tests/unit/test-vmstate.c)

</details>



## Purpose and Scope

Live migration enables transferring a running virtual machine (VM) from a source host to a destination host with minimal downtime. This system coordinates the transfer of VM state including memory (RAM), device state, CPU registers, and optionally storage, while striving to maintain service continuity. Migration can occur over various transports such as TCP, RDMA, UNIX sockets, or files, and supports different migration strategies (e.g., precopy, postcopy, COLO) optimized for various performance and reliability goals.

This page provides a high-level overview and architectural framing of QEMU's live migration capabilities. For in-depth technical details on architecture, protocols, compression methods, multi-channel channels, and testing, refer to the child pages:
- [Migration Architecture and Protocols](#10.1)
- [Multifd Channels and Compression](#10.2)
- [Migration Testing](#10.3)

Sources: [migration/migration.c:1-14](), [migration/migration.h:1-30]()  

---

## Architecture Overview

The live migration subsystem is organized around two primary state objects: `MigrationState` on the source side and `MigrationIncomingState` on the destination side [migration/migration.h:93-195](). These coordinate via bidirectional communication channels to transfer VM state and exchange control messages.

```mermaid
graph TB
    subgraph "Source_QEMU [migration/migration.c]"
        MigSrc["MigrationState<br/>(migration/migration.h)"]
        SaveVM["qemu_savevm_state_*()<br/>(migration/savevm.c)"]
        RAMSave["RAM Save Logic<br/>(migration/ram.c)"]
        ToFile["to_dst_file<br/>(QEMUFile)"]
        ReturnPath["Return Path Thread<br/>(mig/src/return)"]

        MigSrc --> SaveVM
        SaveVM --> RAMSave
        SaveVM --> ToFile
        ReturnPath --> MigSrc
    end

    subgraph "Destination_QEMU [migration/savevm.c]"
        MigDst["MigrationIncomingState<br/>(migration/migration.h)"]
        LoadVM["qemu_loadvm_state()<br/>(migration/savevm.c)"]
        RAMLoad["RAM Load Logic<br/>(migration/ram.c)"]
        FromFile["from_src_file<br/>(QEMUFile)"]
        ToSrcFile["to_src_file (Return Path)"]

        FromFile --> LoadVM
        LoadVM --> RAMLoad
        LoadVM --> MigDst
        MigDst --> ToSrcFile
    end

    subgraph "Transport_Layer"
        MainChannel["Main Channel<br/>(Data Flow)"]
        RPChannel["Return Path Channel<br/>(MIG_RP_MSG_*)"]
        MultifdChan["Multifd RAM Channels<br/>(mig/src/send_n)"]
    end

    ToFile --> MainChannel
    MainChannel --> FromFile

    ToSrcFile --> RPChannel
    RPChannel --> ReturnPath

    RAMSave --> MultifdChan
    MultifdChan --> RAMLoad
```

Sources: [migration/migration.h:35-46](), [migration/migration.c:93-95]()  

---

### Core State Structures

| Object                   | Key Fields                                  | Description                                      |
|--------------------------|---------------------------------------------|--------------------------------------------------|
| `MigrationState` (source)           | `state` (MigrationStatus), `to_dst_file` (QEMUFile*), `parameters` (MigrationParameters), `capabilities[]`, `rp_state` (return path state and thread) | Tracks outgoing migration on source side, including state, communication channels, config, and return path |
| `MigrationIncomingState` (destination) | `state` (MigrationStatus), `from_src_file` (QEMUFile*), `to_src_file` (return path), `postcopy_qemufile_dst` (postcopy channel), `userfault_fd` (for postcopy fault handling) | Manages incoming migration on destination side, including data channels and postcopy-specific state |

Sources: [migration/migration.h:93-191](), [migration/migration.c:94-95]()  

---

## Migration Phases

Migration progresses through coordinated states managed via the `MigrationStatus` enumeration [qapi/migration.json:179-184](). The process can broadly be divided into precopy, switchover, and postcopy phases, among others.

```mermaid
stateDiagram-v2
    [*] --> none
    none --> setup: "migrate command initiated"
    setup --> active: "channels established"
    active --> active: "iterative precopy rounds"
    active --> pre_switchover: "pause_before_switchover"
    pre_switchover --> device: "continue command"
    active --> device: "downtime threshold reached"
    device --> postcopy_device: "postcopy enabled"
    postcopy_device --> postcopy_active: "destination VM resumed"
    device --> completed: "all state transferred"
    postcopy_active --> completed: "all pages transferred"
    active --> postcopy_paused: "network failure"
    postcopy_paused --> postcopy_recover: "reconnection"
    postcopy_recover --> postcopy_active: "recovery complete"
    active --> failed: "error"
    device --> failed: "error"
    postcopy_active --> failed: "error"
    completed --> [*]
    failed --> [*]
```

Details and definitions of these migration states can be found in the QMP `MigrationStatus` type [qapi/migration.json:125-184]().

Sources: [qapi/migration.json:128-188](), [migration/migration.c:162-175]()  

---

### Precopy Phase (Iterative)

The precopy phase constitutes the bulk of live migration and involves iteratively copying RAM pages while the VM continues execution on the source host. The migration process repeatedly sends dirty pages until the dirty rate is sufficiently low to minimize downtime for switchover.

Within QEMU, the precopy iterations invoke `qemu_savevm_state_iterate()` handlers that serialize device and CPU state slices in order [migration/savevm.c:43-47](). RAM pages are transferred via specialized RAM handling code in `migration/ram.c` [migration/ram.c:74-75](). For details on memory transfer strategies including iteration and convergence considerations, see [Migration Architecture and Protocols](#10.1).

Sources: [migration/ram.c:74-75](), [migration/savevm.c:43-47]()  

---

### Switchover Phase

The switchover phase temporarily pauses the guest on the source host, transferring the final VM state including device state and last dirty RAM pages. This stage aims to minimize downtime by only copying small amounts of data.

This phase is represented internally by the `device` migration state [qapi/migration.json:168-172](). New states `pre-switchover` and `device` refine migration steps around device serialization and guest pause [qapi/migration.json:166-172]().

Sources: [qapi/migration.json:171-176](), [migration/migration.c:100-104](), [migration/savevm.c:167-178]()  

---

### Postcopy Phase

Postcopy migration flips execution to the destination before all RAM pages have been copied. Pages missing on the destination cause page faults that trigger on-demand requests back to the source, handled via Linux `userfaultfd` or equivalent mechanisms [migration/postcopy-ram.c:15-17]().

Postcopy enables very low downtime, but requires complex synchronization and page fault handling. States like `postcopy-device`, `postcopy-active`, and `postcopy-paused` manage intermediate conditions where device state is being loaded or network interruptions happen [qapi/migration.json:138-147]().

QEMU's postcopy implementation includes management of userfaultfd, priority page request threads, and page discard mechanisms [migration/migration.h:116-155](). For full details including Linux kernel interactions, see [Migration Architecture and Protocols](#10.1).

Sources: [qapi/migration.json:142-149](), [migration/postcopy-ram.c:15-17](), [migration/migration.h:113-127]()  

---

## State Serialization

QEMU leverages the VMState framework for declarative, extensible state serialization. This framework allows device and CPU state to be described in typesafe structures called `VMStateInfo` entities [include/migration/vmstate.h:47-61](), facilitating generic save and load operations.

During migration, the source serializes device states into the migration stream (`QEMUFile`), used by the destination to load state fully or incrementally.

```mermaid
graph TB
    subgraph "Save_Path [migration/savevm.c]"
        SaveVM["qemu_savevm_state_complete_precopy()"]
        Handlers["SaveStateEntry list"]
        VMDesc["VMStateDescription<br/>(include/migration/vmstate.h)"]
        SaveHandler["vmstate_save_state()"]
        QFile["QEMUFile (to_dst_file)"]
        
        SaveVM --> Handlers
        Handlers --> VMDesc
        VMDesc --> SaveHandler
        SaveHandler --> QFile
    end
    
    subgraph "Load_Path [migration/savevm.c]"
        LoadVM["qemu_loadvm_state()"]
        Sections["Section headers"]
        FindSE["find_se()"]
        LoadHandler["vmstate_load_state()"]
        QFileIn["QEMUFile (from_src_file)"]
        
        QFileIn --> LoadVM
        LoadVM --> Sections
        Sections --> FindSE
        FindSE --> LoadHandler
    end
```

This abstraction facilitates support for a large variety of devices and VM components in migration.

Sources: [include/migration/vmstate.h:1-61](), [migration/savevm.c:167-181]()  

---

## Transport Layer and Multifd

The transport layer abstracts communication channels via the `QEMUFile` API [migration/qemu-file.c:45-62](), which wraps buffered file/socket-like I/O over various transports. QEMU supports:

- **Socket channels**: for TCP/Unix/vsock migration transport [migration/migration.c:178-185]().
- **File-based migration**: allowing memory image writes to and reads from files [migration/migration.c:185-190]().
- **RDMA transport**: leveraging fast RDMA capabilities for high-speed memory transfer with custom control and data message protocols [migration/rdma.c:105-115]().

To optimize bandwidth and speed, QEMU implements the **multifd** mechanism, using multiple concurrent transfer channels to send RAM pages in parallel. Multifd also supports various compression backends:

- zlib [migration/options.c:65-65]()
- zstd [migration/options.c:74-74]()
- QPL
- QATzip [migration/options.c:71-71]()
- UADK

These compression methods reduce network load during migration.

Sources: [migration/qemu-file.c:45-62](), [migration/rdma.c:105-115](), [migration/options.c:57-75]()  

---

## Statistics and Monitoring

QEMU tracks migration progress and performance via detailed statistics exposed over the QEMU Monitor Protocol (QMP) with the `query-migrate` command.

Important metrics tracked in `MigrationRAMStats` and related structs include [qapi/migration.json:16-77]%:

| Metric                      | Description                                          |
|-----------------------------|-----------------------------------------------------|
| `transferred`               | Number of bytes transferred to destination          |
| `remaining`                 | Number of bytes left to transfer                      |
| `dirty-pages-rate`          | Rate (pages/sec) at which guest dirties RAM          |
| `mbps`                     | Data transfer throughput in megabits/sec             |
| `downtime`                  | Guest pause duration (ms) to finalize migration      |
| `multifd-bytes`             | Bytes sent over multifd channels                      |
| `pages-per-second`          | RAM pages transferred per second                      |
| `precopy-bytes`             | Bytes sent in precopy phase                           |
| `postcopy-bytes`            | Bytes sent during postcopy phase                      |
| `dirty-sync-count`          | Times dirty RAM synchronization triggered            |

Downtime is captured via explicit checkpoint functions around guest pause durations [migration/migration.c:105-144](). The migration threads also periodically measure dirty rates and throttle CPU or network transfers to optimize the migration workflow.

Sources: [qapi/migration.json:16-77](), [migration/migration.c:105-144]()  

---

## References to Child Pages

- **10.1 Migration Architecture and Protocols** — In-depth architecture details including VMState-based serialization, RAM transfer strategies (precopy/postcopy), device state handling, and COLO/CPR modes.
- **10.2 Multifd Channels and Compression** — Deep dive on multifd multi-channel migration, compression implementations, zero-page optimizations, dirty rate measurement, and CPU throttling.
- **10.3 Migration Testing** — Overview of the qtest-based migration testing suite covering precopy, postcopy, TLS, file-based and CPR migration test cases.

These child pages contain the detailed technical and code-level descriptions which complement this high-level overview.

---

## Summary

QEMU’s live migration is a sophisticated system designed to seamlessly transfer running VMs between hosts with minimal service disruption. It builds on modular abstractions for state management, transport, and optimization strategies like precopy and postcopy. Multifd multi-channel transfers and compression further accelerate migration throughput.

This page has introduced the key concepts and main components, providing a structural guide into the migration codebase. Reviewing the referenced child pages and source files will provide full technical insights.

Sources: [migration/migration.c:1-218](), [migration/migration.h:1-191]()

---

# Page: Migration Architecture and Protocols

# Migration Architecture and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/s390x/s390-skeys-kvm.c](hw/s390x/s390-skeys-kvm.c)
- [hw/s390x/s390-skeys.c](hw/s390x/s390-skeys.c)
- [hw/s390x/s390-stattrib-kvm.c](hw/s390x/s390-stattrib-kvm.c)
- [hw/s390x/s390-stattrib.c](hw/s390x/s390-stattrib.c)
- [hw/s390x/trace-events](hw/s390x/trace-events)
- [include/hw/s390x/storage-attributes.h](include/hw/s390x/storage-attributes.h)
- [include/hw/s390x/storage-keys.h](include/hw/s390x/storage-keys.h)
- [include/migration/colo.h](include/migration/colo.h)
- [include/migration/cpr.h](include/migration/cpr.h)
- [include/migration/failover.h](include/migration/failover.h)
- [include/migration/misc.h](include/migration/misc.h)
- [include/migration/qemu-file-types.h](include/migration/qemu-file-types.h)
- [include/migration/register.h](include/migration/register.h)
- [include/migration/vmstate.h](include/migration/vmstate.h)
- [include/qemu/typedefs.h](include/qemu/typedefs.h)
- [migration/block-dirty-bitmap.c](migration/block-dirty-bitmap.c)
- [migration/colo-failover.c](migration/colo-failover.c)
- [migration/colo.c](migration/colo.c)
- [migration/cpr-exec.c](migration/cpr-exec.c)
- [migration/cpr-transfer.c](migration/cpr-transfer.c)
- [migration/cpr.c](migration/cpr.c)
- [migration/migration-hmp-cmds.c](migration/migration-hmp-cmds.c)
- [migration/migration-stats.c](migration/migration-stats.c)
- [migration/migration-stats.h](migration/migration-stats.h)
- [migration/migration.c](migration/migration.c)
- [migration/migration.h](migration/migration.h)
- [migration/options.c](migration/options.c)
- [migration/options.h](migration/options.h)
- [migration/postcopy-ram.c](migration/postcopy-ram.c)
- [migration/postcopy-ram.h](migration/postcopy-ram.h)
- [migration/qemu-file.c](migration/qemu-file.c)
- [migration/qemu-file.h](migration/qemu-file.h)
- [migration/ram.c](migration/ram.c)
- [migration/ram.h](migration/ram.h)
- [migration/rdma.c](migration/rdma.c)
- [migration/rdma.h](migration/rdma.h)
- [migration/savevm.c](migration/savevm.c)
- [migration/savevm.h](migration/savevm.h)
- [migration/trace-events](migration/trace-events)
- [migration/vmstate-types.c](migration/vmstate-types.c)
- [migration/vmstate.c](migration/vmstate.c)
- [qapi/migration.json](qapi/migration.json)
- [scripts/analyze-migration.py](scripts/analyze-migration.py)
- [tests/unit/test-vmstate.c](tests/unit/test-vmstate.c)

</details>



## Purpose and Scope

This document provides a detailed technical description of QEMU's live migration architecture and protocols. It covers the framework for VM state serialization (`VMState`), RAM transfer strategies including precopy and postcopy, device state handling mechanisms, and special migration modes such as COLO (continuous lock-step replication) and CPR (Checkpoint/Restore in Userspace). The explanation includes implementation insights, core data flows, key functions and structures, and visualization diagrams linking natural language concepts to associated code entities.

Sources: [migration/migration.c:1-110](), [migration/migration.h:1-60]()

---

## Overview

Live migration enables transferring a running virtual machine (VM) with minimal downtime from a source QEMU instance to a destination. The migration architecture involves multiple components and protocols to serialize and transfer VM state, which includes CPU registers, device states, RAM contents, and optional extensions for performance, resilience, and advanced modes.

Key elements in the architecture include:

- **State Machines**: Both source and destination maintain detailed migration states tracking progress.
- **Communications Channels**: Multiple logical and physical channels like main channel, return path, multifd, and postcopy channels coordinate data transfer.
- **State Serialization (`VMState`)**: A flexible schema-driven design to serialize CPU and device states.
- **RAM Transfer Strategies**: Including iterative precopy, demand-driven postcopy, and multifd parallel transfers.
- **Device State Handling**: Via `SaveStateEntry` and `VMStateDescription` abstractions.
- **Special Modes**: Such as COLO for fault tolerance and CPR for checkpoint/restore interoperability.

Sources: [migration/migration.c:1-110](), [migration/migration.h:1-60]()

---

## Core Data Structures

### MigrationState (Source)

`MigrationState` is the central structure representing the outgoing migration state on the source QEMU instance. It inherits from `DeviceState` and encapsulates internal state, threads, I/O channels, timings, and synchronization primitives.

```c
struct MigrationState {
    DeviceState parent_obj;           /* Inherits the device state structure */
    QemuThread thread;                /* Main migration thread */
    QEMUFile *to_dst_file;           /* Main migration data channel */
    QEMUFile *postcopy_qemufile_src; /* Postcopy-specific channel */
    MigrationStatus state;            /* Current migration status */
    MigrationParameters parameters;   /* Migration configuration */
    
    struct {
        QEMUFile *from_dst_file;     /* Return path channel (dst -> src) */
        QemuThread rp_thread;        /* Thread servicing return path */
        QemuSemaphore rp_sem;        /* Synchronization semaphore */
    } rp_state;
    
    int64_t start_time;               /* Migration start timestamp */
    int64_t downtime_start;           /* Start of downtime */
    int64_t downtime;                 /* Duration of downtime */
    /* ... additional fields for tracking statistics and parameters ... */
};
```

Main migration logic runs in the thread `thread`, communicating state and RAM pages via `to_dst_file`. The return path (`rp_state`) enables destination-to-source control messages, critical for postcopy and fault recovery.

Sources: [migration/migration.h:275-410](), [migration/migration.c:94-110]()

---

### MigrationIncomingState (Destination)

On the destination side, the `MigrationIncomingState` holds the incoming migration context. It manages incoming state over the primary and return path channels, postcopy mechanisms (including userfaultfd), thread synchronization, and event handling.

```c
struct MigrationIncomingState {
    QEMUFile *from_src_file;            /* Primary migration data channel (src -> dst) */
    QEMUFile *to_src_file;              /* Return path channel (dst -> src) */
    QemuMutex rp_mutex;                 /* Mutex protecting return path sends */
    
    /* Postcopy state */
    int userfault_fd;                   /* Linux userfaultfd descriptor */
    QEMUFile *postcopy_qemufile_dst;    /* Urgent postcopy channel */
    QemuThread fault_thread;            /* Thread that handles page faults */
    
    MigrationStatus state;              /* Incoming migration status */
    
    PostcopyTmpPage *postcopy_tmp_pages; /* Buffers for temporary pages during postcopy */
    ThreadPool *load_threads;           /* Thread pool for eager load optimization */
    /* ... additional data fields ... */
};
```
This structure facilitates the complex synchronous/asynchronous flow of incoming memory pages, device states, and fault handling during postcopy modes.

Sources: [migration/migration.h:93-253](), [migration/migration.c:95-96]()

---

## Migration State Machine

The migration process moves through defined states called `MigrationStatus` to coordinate various phases: setup, active transfer, switchover, postcopy execution, error handling, and completion.

Below is a simplified state diagram showing the lifecycle of migration states:

```mermaid
stateDiagram-v2
    [*] --> none
    none --> setup: "migrate command initiated"
    setup --> active: "migration thread runs"
    
    active --> pre_switchover: "VM paused before final switch"
    pre_switchover --> device: "state snapshot & transfer"
    
    device --> completed: "migration success"
    device --> failing: "fatal error detected"
    failing --> failed: "failure finalized"
    device --> failed: "migration failure"
    
    active --> postcopy_active: "enter postcopy mode"
    postcopy_active --> postcopy_paused: "postcopy pause"
    postcopy_paused --> postcopy_recover: "postcopy recovery in progress"
    postcopy_recover --> postcopy_active: "postcopy recovery succeeded"
    
    active --> cancelling: "migration cancellation requested"
    cancelling --> cancelled: "migration cancelled"
    
    active --> failing: "fatal error detected"
    
    completed --> [*]
    failed --> [*]
    cancelled --> [*]
```
Sources: [qapi/migration.json:128-184](), [migration/migration.c:105-144]()

---

## Communication Channels

### Channel Architecture

Migration utilizes multiple logical channels multiplexed over different network or file transports. The primary channels include:

- **Main data channel**: Unidirectional transfer from source to destination for VM state and RAM.
- **Return path channel**: Opposite direction channel to handle destination requests (e.g., page requests in postcopy).
- **Multifd channels**: Multiple parallel channels for memory page transfer (optional).
- **Postcopy urgent channel**: Separate channel for urgent demand-paging requests.

The following diagram illustrates the major threads and channels on source and destination sides and their underlying transport abstraction.

```mermaid
graph TB
    subgraph "Source QEMU migration/migration.c"
        SrcMigThread["migration_thread()"]
        SrcRPThread["source_return_path_thread()"]
        SrcMultifd["multifd_send_thread()"]

        SrcMigThread -->|"writes"| MainChan["to_dst_file"]
        SrcRPThread -->|"reads"| ReturnPath["from_dst_file"]
        SrcMultifd -->|"writes"| MultifdChans["Multifd Channels"]
    end

    subgraph "Transport Layer io/channel.h"
        MainChan --> QIOMain["QIOChannel"]
        ReturnPath --> QIOReturn["QIOChannel"]
        MultifdChans --> QIOMulti["QIOChannel[]"]
    end

    subgraph "Destination QEMU migration/savevm.c"
        DstLoadThread["qemu_loadvm_state()"]
        DstRPThread["destination_return_path_thread()"]
        DstMultifd["multifd_recv_thread()"]

        QIOMain --> DstLoadThread
        QIOReturn --> DstRPThread
        QIOMulti --> DstMultifd

        DstLoadThread -->|"reads"| FromSrc["from_src_file"]
    end
```
Sources: [migration/migration.h:35-45](), [migration/migration.c:75-88](), [migration/qemu-file.c:45-62]()

---

### QEMUFile Abstraction

The `QEMUFile` struct (defined in `migration/qemu-file.c`) wraps the I/O channel and manages buffering, error handling, and file descriptor passing support needed for migration communication.

Key features:

- Buffering for efficient I/O with a fixed-size internal buffer.
- Support for vectored I/O (`struct iovec`) to send multiple data parts atomically without copying.
- Error tracking and reporting with integrated `Error` objects.
- API to create input/output streams and a return path stream from an existing channel.

Sources: [migration/qemu-file.c:45-62](), [migration/savevm.c:169-176]()

---

## Migration Protocol

### Control Commands (`QEMU_VM_COMMAND`)

Migration uses a message-based protocol for control commands sent asynchronously on the main channel or return path. The commands are enumerated as `qemu_vm_cmd`:

| Command                | Description                                                  | Code Location              |
|------------------------|--------------------------------------------------------------|----------------------------|
| `MIG_CMD_OPEN_RETURN_PATH` | Destination opens return channel for messages from destination to source | [migration/savevm.c:80]() |
| `MIG_CMD_PING`             | Ping/Pong for connectivity checking                         | [migration/savevm.c:81-82]() |
| `MIG_CMD_POSTCOPY_ADVISE`  | Source advises page sizes and capabilities before postcopy  | [migration/savevm.c:83-85]() |
| `MIG_CMD_POSTCOPY_LISTEN`  | Destination listens for postcopy pages                       | [migration/savevm.c:85-86]() |
| `MIG_CMD_POSTCOPY_RUN`     | Destination starts running the VM in postcopy mode          | [migration/savevm.c:87]() |
| `MIG_CMD_POSTCOPY_RAM_DISCARD` | Source discards pages previously sent but dirty again    | [migration/savevm.c:111-113]() |
| `MIG_CMD_RECV_BITMAP`      | Destination sends bitmap of received pages                   | [migration/savevm.c:115]() |
| `MIG_CMD_SWITCHOVER_START` | Indicates start of switchover phase (final state push)       | [migration/savevm.c:96]() |

The commands may carry payloads or have fixed lengths as defined in `mig_cmd_args[]`.

Sources: [migration/savevm.c:78-118](), [migration/trace-events:4-42]()

---

### Return Path Messages

The destination sends specific messages back to the source via the return path channel, enumerated as `mig_rp_message_type`:

- `MIG_RP_MSG_REQ_PAGES_ID`: Request to retransmit specific RAM pages with id string.
- `MIG_RP_MSG_REQ_PAGES`: Request to retransmit specific RAM page ranges (address + length).
- `MIG_RP_MSG_RECV_BITMAP`: Destination returns the bitmap of pages successfully received.
- `MIG_RP_MSG_SWITCHOVER_ACK`: Acknowledgment that the destination is ready for switchover.

These messages are crucial during postcopy: the destination VM may fault on missing memory pages and request them on-demand, enabling efficient demand paging.

Sources: [migration/migration.c:75-88](), [migration/trace-events:25-27]()

---

## State Serialization (VMState)

### VMState Framework

The `VMState` framework provides a declarative, extensible way to serialize and deserialize the state of devices and CPUs. Each object type defines a `VMStateDescription`, which lists its fields and sub-structures along with associated metadata and callbacks.

Core types and their relationships:

```mermaid
classDiagram
    class VMStateInfo {
        +const char* name
        +bool load(...)
        +bool save(...)
    }
    class VMStateField {
        +const char* name
        +size_t offset
        +size_t size
        +VMStateInfo* info
        +int flags
    }
    class VMStateDescription {
        +const char* name
        +int version_id
        +VMStateField* fields
        +VMStateDescription** subsections
        +int pre_save(void*)
        +int post_load(void*, int)
    }
    VMStateDescription "1" o-- "*" VMStateField : contains
    VMStateField "1" o-- "1" VMStateInfo : references
```
Sources: [include/migration/vmstate.h:46-61](), [include/migration/vmstate.h:63-157]()

- `VMStateInfo` encapsulates serialization functions for basic types or custom handlers.
- `VMStateField` describes a single member: name, offset in struct, flags (e.g., pointer, array), and associated `VMStateInfo`.
- `VMStateDescription` defines the entire object with versioning and recursion into subsections.

Serialization and deserialization iterate over the `VMStateField` array and call the corresponding info routines. This abstraction automates backward/forward compatibility, handles complex nested types, and manages memory ownership semantics for pointers and arrays.

Sources: [include/migration/vmstate.h:46-60](), [include/migration/vmstate.h:170-200]()

---

### Save/Load Logic

- `vmstate_save_state()`: Called on the source to write device and CPU registers into the migration stream. It traverses fields using the `VMStateDescription` for the given object, invoking each field's save method [migration/trace-events:70]().
- `vmstate_load_state()`: Called on the destination to read and restore object state from the incoming stream. Supports version handling and optional subsections to tolerate version skew [migration/trace-events:59-66]().

This modular save/load design enables seamless integration of new devices and fields without breaking existing migration flows.

Sources: [migration/trace-events:48-73](), [migration/savevm.c:48-49]()

---

## RAM Transfer Strategies

### Precopy Strategy

Precopy is the classical iterative approach to migrate RAM, transferring dirty pages repeatedly while the guest keeps running.

1. **Setup**: `ram_save_setup()` prepares the bitmap structures and initializes RAMBlocks for migration [migration/ram.c:127-144]().
2. **Transfer Loop**: `ram_save_iterate()` scans dirty bits and sends pages that changed since last iteration. The iteration naturally throttles as the dirty rate decreases [migration/trace-events:108-110]().
3. **Final Cutover**: When dirty data is under a threshold or timeout, the source VM is paused (`pre-switchover`), and `ram_save_complete()` sends the last remaining changed pages to achieve consistency.

This method minimizes VM downtime but may be inefficient if the guest dirties memory rapidly.

Sources: [migration/ram.c:127-144](), [migration/trace-events:108-110]()

---

### Postcopy Strategy

Postcopy flips the paradigm by switching execution to the destination VM before all memory is transferred, reducing downtime drastically but requiring on-demand page fetching.

- Before starting postcopy, source sends a `MIG_CMD_POSTCOPY_ADVISE` command describing page sizes [migration/savevm.c:83-87]().
- Pages sent precopy but dirtied again are discarded by sending `MIG_CMD_POSTCOPY_RAM_DISCARD` commands [migration/savevm.c:111-113]().
- Destination starts a special `postcopy_ram_listen_thread` and registers memory areas with the Linux kernel via `userfaultfd`, allowing automatic page fault detection [migration/trace-events:28-29]().
- When a missing page is accessed, the fault handler thread processes the fault and sends `MIG_RP_MSG_REQ_PAGES` requests for those pages back to the source [migration/migration.c:82-83](), [migration/postcopy-ram.c:123-186]().

This method is complex but better suits high-memory VMs with high dirty rates.

Sources: [migration/postcopy-ram.c:1-40](), [migration/postcopy-ram.c:123-186](), [migration/savevm.c:83-87]()

---

### Multifd Parallel Transfer

Multifd mode enables parallelization of RAM page transfer over multiple file descriptors or network sockets to improve throughput and reduce latency. It is commonly used alongside precopy and postcopy modes.

Each multifd channel operates independently sending a subset of memory pages.

```mermaid
graph LR
    subgraph "Source migration/multifd.c"
        SendState["multifd_send_state"]
        SendThread1["multifd_send_thread_1"]
        SendThread2["multifd_send_thread_2"]

        SendState --> SendThread1
        SendState --> SendThread2
    end

    subgraph "Wire Protocol"
        Packet["MultiFDPacket_t"]
    end

    subgraph "Destination migration/multifd.c"
        RecvState["multifd_recv_state"]
        RecvThread1["multifd_recv_thread_1"]
        RecvThread2["multifd_recv_thread_2"]

        Packet --> RecvThread1
        RecvThread1 --> RecvState
    end
```
Sources: [migration/multifd.c:39-95]()

- Channels start with handshakes holding version and channel number [migration/multifd.c:39-46]().
- RAM pages are sent in packets referencing RAMBlock indices and page offsets [migration/multifd.c:223-248]().
- For mapped-ram modes (file-based transport), multifd writes directly to mapped file offsets, reducing overhead [migration/multifd.c:139-142](), [migration/ram.c:76-86]().

Sources: [migration/multifd.c:39-95](), [migration/multifd.c:158-220](), [migration/multifd.c:223-248]()

---

## Device State Handling

Device state is saved and restored either via fixed schemas (`VMStateDescription`) or iterative handlers (`SaveStateEntry`).

- Devices register their state with the migration system by creating `SaveStateEntry` structs via the `register_savevm_live()` API or via `DeviceClass` `VMStateDescription` fields.
- Migration prioritizes state write order by `MigrationPriority`. RAM has highest priority, followed by CPU state, then devices, ensuring dependencies like address spaces are restored in order.
- Iterative handlers are used for large, variable data like block devices, while VMState handles register-structured, static device state.

This extensible design enables incremental device migration support across QEMU's diverse device models.

Sources: [migration/savevm.c:737-782](), [include/migration/register.h:1-20]()

---

## Transport Layer Protocols

### Transport Compatibility

The migration engine supports various transport types. Compatibility is checked in `migration_channels_and_transport_compatible()`:

| Transport Type                | Supports Multifd | Seeking Support | Comment                      |
|------------------------------|------------------|-----------------|------------------------------|
| Socket-based (TCP, Unix, VSOCK) | Yes              | No              | Requires stream semantics     |
| File-based                    | Yes              | Yes             | Can provide multiple FDs, supports seeking |
| RDMA                         | No               | No              | Separate protocol stack       |

This validation influences migration mode choices and the setup of channels.

Sources: [migration/migration.c:177-225](), [migration/migration.c:226-251]()

---

### RDMA Protocol

RDMA-based migration (in `migration/rdma.c`) leverages InfiniBand verbs for high-throughput remote memory access.

- Defines a set of work request IDs (`RDMA_WRID_*`) and control message types (`RDMA_CONTROL_*`) used to coordinate state transfer.
- Supports dynamic page registration (`RDMA_CONTROL_REGISTER_REQUEST`) and synchronization (`RDMA_CONTROL_RAM_BLOCKS_RESULT`).
- Uses RDMA_WRITE messages for bulk RAM transfer and SEND/RECV messages for commands and device state.

This protocol layer requires special handling for registration and control compared to standard TCP or file migration.

Sources: [migration/rdma.c:110-147](), [migration/rdma.c:188-219]()

---

## COLO and CPR Migration Modes

### COLO (Continuous Lock-stepping)

COLO mode enables fault-tolerance by running primary and secondary VMs in lockstep, continuously synchronizing state.

- The source VM is in `MIGRATION_STATUS_COLO` state; destination is in the analogous incoming colo state.
- Periodic checkpoints and failover events synchronize VM states.

Failover logic is implemented in `migration/colo.c` handling state changes, coordinating block replication and device filters to propagate checkpoint events.

### CPR (Checkpoint/Restore)

CPR adds checkpoint and restore features that integrate with migration to enable VM snapshotting and resumption on demand. This mechanism shares state serialization and transfer code.

Sources: [migration/colo.c:1-220](), [migration/cpr.c]()

---

## Summary Diagram

```mermaid
graph LR
    Migration["Live Migration System"]

    Migration --> StateMachine["MigrationState / MigrationIncomingState structures"]
    Migration --> Channels["Communication Channels QEMUFile/QIOChannel"]
    Migration --> VMState["VMState Framework include/migration/vmstate.h"]
    Migration --> RAMTransfer["RAM Transfer Precopy/Postcopy/multifd"]
    Migration --> DeviceState["Device State Handling SaveStateEntry, VMStateDescription"]
    Migration --> Protocols["Migration Protocols control commands, return path"]
    Migration --> COLO_CPR["Special Modes COLO colo.c, CPR cpr.c"]

    StateMachine --> |"Implemented in"| Migration_c["migration/migration.c:1-130"]
    Channels --> |"Managed with"| QEMUFile_c["migration/qemu-file.c:1-240"]
    VMState --> |"Defined in"| VMState_h["include/migration/vmstate.h:1-157"]
    RAMTransfer --> |"Implemented in"| Ram_c["migration/ram.c:1-207, postcopy-ram.c:1-194"]
    DeviceState --> |"Save & Restore Logic"| Savevm_c["migration/savevm.c:700-800"]
    Protocols --> |"Commands from"| Savevm_c
    Protocols --> |"Messages in"| Migration_c
    COLO_CPR --> Colo_c["migration/colo.c:1-220"], CPR_c["migration/cpr.c"]
```
Sources: [migration/migration.c:1-110](), [migration/qemu-file.c:1-240](), [include/migration/vmstate.h:1-157](), [migration/ram.c:1-207](), [migration/savevm.c:700-800](), [migration/colo.c:1-220]()

---

## Key Functions & Classes to Search in Source Code

| Concept                     | Representative Functions / Types                              | Location                          |
|-----------------------------|--------------------------------------------------------------|---------------------------------|
| Migration state management  | `migration_thread()`, `migration_incoming_get_current()`     | migration/migration.c            |
| Communication channel wrapper| `QEMUFile`, `qemu_file_new_output()`                         | migration/qemu-file.c            |
| Control protocol commands   | `savevm_command_send()`, `loadvm_process_command()`          | migration/savevm.c               |
| VMState serialization       | `vmstate_save_state()`, `vmstate_load_state()`               | migration/vmstate.c, vmstate.h   |
| RAM transfer logic          | `ram_save_setup()`, `ram_save_iterate()`, `postcopy_notify()`| migration/ram.c, postcopy-ram.c  |
| Multifd handling            | `multifd_send_thread()`, `multifd_recv_thread()`              | migration/multifd.c              |
| COLO fault tolerance        | `colo_do_failover()`, `colo_checkpoint_notify()`             | migration/colo.c                 |
| RDMA migration protocol     | RDMA control messages, work request handling                  | migration/rdma.c                 |

Sources: All above files and lines

---

## References

- Migration implementation: `migration/migration.c` [1-110]()
- RAM transfer implementation: `migration/ram.c` [1-207](), `migration/postcopy-ram.c` [1-194]()
- State serialization headers: `include/migration/vmstate.h` [1-157]()
- Save/load device states: `migration/savevm.c` [700-800]()
- COLO mode logic: `migration/colo.c` [1-220]()
- RDMA migration: `migration/rdma.c` [110-147]()
- Multifd mode: `migration/multifd.c` [39-95]()

This page consolidates the technical design and source code structure of QEMU's live migration system. It is essential reading for developers extending migration features or diagnosing migration issues.

Sources: [migration/migration.c:1-110](), [migration/ram.c:1-207](), [include/migration/vmstate.h:1-157](), [migration/savevm.c:700-800](), [migration/colo.c:1-220](), [migration/rdma.c:110-147](), [migration/multifd.c:39-95]()

---

# Page: Multifd Channels and Compression

# Multifd Channels and Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [migration/cpu-throttle.c](migration/cpu-throttle.c)
- [migration/dirtyrate.c](migration/dirtyrate.c)
- [migration/dirtyrate.h](migration/dirtyrate.h)
- [migration/meson.build](migration/meson.build)
- [migration/multifd-device-state.c](migration/multifd-device-state.c)
- [migration/multifd-nocomp.c](migration/multifd-nocomp.c)
- [migration/multifd-qatzip.c](migration/multifd-qatzip.c)
- [migration/multifd-qpl.c](migration/multifd-qpl.c)
- [migration/multifd-uadk.c](migration/multifd-uadk.c)
- [migration/multifd-zero-page.c](migration/multifd-zero-page.c)
- [migration/multifd-zlib.c](migration/multifd-zlib.c)
- [migration/multifd-zstd.c](migration/multifd-zstd.c)
- [migration/multifd.c](migration/multifd.c)
- [migration/multifd.h](migration/multifd.h)

</details>



This page explains the implementation and technical details of QEMU's multifd channel-based live migration, focusing on multi-channel migration architecture, supported compression backends (`zlib`, `zstd`, `qpl`, `qatzip`, `uadk`), zero-page handling optimizations, dirty rate measurement, and CPU throttling integration.

---

## 1. Multifd Multi-Channel Migration Architecture

### Overview

Multifd migration splits the memory transfer workload over multiple TCP or TLS channels (file descriptors) to maximize network utilization and live migration throughput. It serializes and distributes migration packets concurrently through these channels.

- Each channel runs a dedicated sender thread or receiver thread managed via `MultiFDSendParams` [migration/multifd.h]() and `MultiFDRecvParams` [migration/multifd.h]().
- Migration data is packaged into `MultiFDPacket_t` [migration/multifd.h]() structures for RAM or `MultiFDPacketDeviceState_t` [migration/multifd.h]() structures for device state.
- Synchronization and channel coordination are handled via global semaphores and mutexes defined in `multifd_send_state` and `multifd_recv_state` [migration/multifd.c:48-95]().

### Key Data Structures

- `MultiFDPacket_t`: Contains a header `MultiFDPacketHdr_t`, page counts (`normal_pages`, `zero_pages`), packet sequence numbers (`packet_num`), ramblock identifier strings, and an array of page offsets (`offset[]`) [migration/multifd.h:79-106]().
- `MultiFDSendParams`: Tracks per-channel configuration, IOVs (`struct iovec *iov`), flags, semaphores (`sem`, `sem_sync`), and pointers to the packet buffer [migration/multifd.h:181-232]().
- `multifd_send_state`: Global struct maintaining the array of `MultiFDSendParams *params`, the `multifd_send_mutex`, packet counters, and channel creation semaphores [migration/multifd.c:48-78]().

### Initialization and Packet Flow

1. **Setup**: `multifd_send_setup()` initializes states, allocating parameter arrays and spawning threads. During channel creation, `multifd_send_initial_packet()` sends an initial magic/version/UUID handshake message (`MultiFDInit_t`) [migration/multifd.c:158-175]().
2. **Packet Filling**: Sender threads prepare packets using `multifd_send_fill_packet()`, which serializes header metadata, flags (`MULTIFD_FLAG_SYNC`, etc.), and sequence numbers in big-endian format [migration/multifd.c:223-238]().
3. **Transmission**: Data vectors (`iov`) are pushed across the underlying `QIOChannel *c` using I/O vector write functions.

---

### Code Entities Mapping: Multifd Core Architecture

```mermaid
graph TD
  A["multifd_send_state"] -->|manages| B["MultiFDSendParams"]
  B -->|contains| C["MultiFDPacket_t"]
  B -->|uses| D["QIOChannel *c"]
  E["multifd_send_fill_packet"] -->|populates| C
  F["multifd_send_initial_packet"] -->|writes| D
  G["multifd_recv_state"] -->|manages| H["MultiFDRecvParams"]
  H -->|reads| I["multifd_recv_initial_packet"]
  
  subgraph Code Space
    A
    B
    C
    D
    E
    F
    G
    H
    I
  end
```

Sources: `migration/multifd.c:39-95()`, `migration/multifd.h:79-232()`

---

## 2. Compression Backends

Multifd supports multiple compression backends selected via compression flags stored in packet headers [migration/multifd.h:57-69]().

| Compression Flag | Description | Implementation File |
|------------------|-------------|---------------------|
| `MULTIFD_FLAG_NOCOMP` | No compression (raw memory transfer) | `migration/multifd-nocomp.c` |
| `MULTIFD_FLAG_ZLIB` | zlib deflate compression | `migration/multifd-zlib.c` |
| `MULTIFD_FLAG_ZSTD` | Zstandard streaming compression | `migration/multifd-zstd.c` |
| `MULTIFD_FLAG_QPL` | Intel QuickAssist (IAA) hardware compression | `migration/multifd-qpl.c` |
| `MULTIFD_FLAG_UADK` | Huawei UADK hardware acceleration | `migration/multifd-uadk.c` |
| `MULTIFD_FLAG_QATZIP` | Intel QAT accelerator compression | `migration/multifd-qatzip.c` |

### Method Registration and Invocation

Backends register their operations via `multifd_register_ops()` using the `MultiFDMethods` interface [migration/multifd.c:151-156](). Each backend implements setup, send preparation, cleanup, receive setup, decompression, and receive cleanup hooks.

- **Zlib Backend**: Utilizes `z_stream` (`struct zlib_data`) to compress pages independently using `deflate()` [migration/multifd-zlib.c:24-151](). Because the VM may be running concurrently, pages are copied to a temporary buffer before compression.
- **Zstd Backend**: Uses `ZSTD_CStream` and `ZSTD_DStream` (`struct zstd_data`) with `ZSTD_compressStream2()` [migration/multifd-zstd.c:24-138]().
- **Hardware Accelerators (QPL, UADK, QATZIP)**: Allocate hardware job descriptors and sessions (e.g., `wd_comp_alloc_sess` in `migration/multifd-uadk.c()` and `qpl_job` structures in `migration/multifd-qpl.c()`). They support fallback paths to software or uncompressed transmission if hardware queues are full or unavailable.

---

### Code Entities Mapping: Compression Dispatch

```mermaid
graph TD
  A["multifd_send_prepare"] -->|invokes method| B["MultiFDMethods"]
  B -->|zlib| C["multifd_zlib_send_prepare"]
  B -->|zstd| D["multifd_zstd_send_prepare"]
  B -->|qpl| E["multifd_qpl_send_prepare"]
  B -->|uadk| F["multifd_uadk_send_prepare"]
  C -->|uses| G["z_stream"]
  D -->|uses| H["ZSTD_CStream"]
  E -->|uses| I["qpl_job"]
  F -->|uses| J["wd_data"]

  subgraph Code Space
    A
    B
    C
    D
    E
    F
    G
    H
    I
    J
  end
```

Sources: `migration/multifd.c:149-156()`, `migration/multifd-zlib.c:24-161()`, `migration/multifd-zstd.c:24-148()`, `migration/multifd-qpl.c:24-48()`, `migration/multifd-uadk.c:24-28()`

---

## 3. Zero-Page Handling

### Purpose

Zero-filled RAM pages account for a large percentage of guest memory. Transmitting them across network channels consumes unnecessary bandwidth. Multifd incorporates an optimized zero-page detection and restoration mechanism.

### Implementation Details

- **Sender Side**: `multifd_send_zero_page_detect()` inspects each page in `MultiFDPages_t` using `buffer_is_zero()` [migration/multifd-zero-page.c:48-82](). It sorts normal (non-zero) pages to the left and zero pages to the right of the offset array, updating `pages->normal_num`. Zero pages are skipped for network transmission and reported via `ram_release_page()` [migration/multifd-zero-page.c:72-73]().
- **Receiver Side**: `multifd_recv_zero_page_process()` handles zero pages upon packet arrival [migration/multifd-zero-page.c:84-112](). If postcopy migration is enabled or if the zero page was previously received, it writes explicit zeros (`memset`) into the guest RAM target address [migration/multifd-zero-page.c:105-107]().

---

Sources: `migration/multifd-zero-page.c:1-112()`

---

## 4. Dirty Rate Measurement

### Overview

Dirty rate measurement tracks how rapidly guest memory is modified by the VM, providing feedback to tune multifd bandwidth, CPU throttling, and migration pacing.

### Key Data Structures and Functions

- `DirtyRateStat` and `DirtyRateConfig`: Configure measurement parameters such as sampling frequency (`calc_time_ms`), sampling modes (page sampling vs. dirty ring), and sample pages per GB [migration/dirtyrate.h:47-84]().
- `vcpu_calculate_dirtyrate()`: Iterates through active vCPUs (`CPU_FOREACH`), records initial dirty page snapshots, waits for the configured measurement duration (`dirty_stat_wait`), synchronizes global dirty logs (`global_dirty_log_sync`), and computes the per-vCPU dirty rate in MiB/s [migration/dirtyrate.c:123-194]().
- `global_dirty_log_change()`: Controls enabling and disabling of global dirty tracking with KVM or TCG acceleration backends [migration/dirtyrate.c:91-106]().

---

Sources: `migration/dirtyrate.c:39-194()`, `migration/dirtyrate.h:47-84()`

---

## 5. CPU Throttling and Migration Pacing

When guest dirty rates exceed network transmission capacity, QEMU applies CPU throttling to slow down vCPU execution, lowering the dirty rate and allowing migration convergence.

- The CPU throttle subsystem (`migration/cpu-throttle.c`) collaborates directly with the dirty rate measurement routines.
- Throttling intensity is adjusted dynamically: if migration convergence falls behind, vCPUs are slept for increasingly large slice windows.

---

Sources: `migration/meson.build:12-38()`

---

## Summary Diagram: Multifd and Migration Control Dataflow

```mermaid
flowchart LR
  A["MainMigrationThread"] -->|queues RAM pages| B["multifd_send_sync_main"]
  B -->|dispatches| C["MultiFDSendParams"]
  C -->|runs| D["multifd_send_zero_page_detect"]
  D -->|normal pages| E["Compression Backends"]
  E -->|writes iovec| F["QIOChannel sockets"]
  F -->|transfers| G["MultiFDRecvParams"]
  G -->|processes| H["multifd_recv_zero_page_process"]
  H -->|writes RAM| I["Guest Memory"]
  I -->|monitored by| J["vcpu_calculate_dirtyrate"]
  J -->|triggers| K["CPU Throttling"]
  K -->|paces| I

  subgraph Code Space
    A
    B
    C
    D
    E
    F
    G
    H
    I
    J
    K
  end
```

Sources: `migration/multifd.c:1-239()`, `migration/multifd-zero-page.c:1-112()`, `migration/dirtyrate.c:123-194()`

---

# End of 10.2 Multifd Channels and Compression

---

# Page: Migration Testing

# Migration Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/system/qemu-colo.rst](docs/system/qemu-colo.rst)
- [scripts/rdma-migration-helper.sh](scripts/rdma-migration-helper.sh)
- [tests/qtest/meson.build](tests/qtest/meson.build)
- [tests/qtest/migration-test.c](tests/qtest/migration-test.c)
- [tests/qtest/migration/colo-tests.c](tests/qtest/migration/colo-tests.c)
- [tests/qtest/migration/compression-tests.c](tests/qtest/migration/compression-tests.c)
- [tests/qtest/migration/cpr-tests.c](tests/qtest/migration/cpr-tests.c)
- [tests/qtest/migration/file-tests.c](tests/qtest/migration/file-tests.c)
- [tests/qtest/migration/framework.c](tests/qtest/migration/framework.c)
- [tests/qtest/migration/framework.h](tests/qtest/migration/framework.h)
- [tests/qtest/migration/migration-qmp.c](tests/qtest/migration/migration-qmp.c)
- [tests/qtest/migration/migration-qmp.h](tests/qtest/migration/migration-qmp.h)
- [tests/qtest/migration/migration-util.c](tests/qtest/migration/migration-util.c)
- [tests/qtest/migration/migration-util.h](tests/qtest/migration/migration-util.h)
- [tests/qtest/migration/misc-tests.c](tests/qtest/migration/misc-tests.c)
- [tests/qtest/migration/postcopy-tests.c](tests/qtest/migration/postcopy-tests.c)
- [tests/qtest/migration/precopy-tests.c](tests/qtest/migration/precopy-tests.c)
- [tests/qtest/migration/tls-tests.c](tests/qtest/migration/tls-tests.c)
- [tests/qtest/npcm_gmac-test.c](tests/qtest/npcm_gmac-test.c)
- [tests/qtest/virtio-net-failover.c](tests/qtest/virtio-net-failover.c)

</details>



This page documents the migration testing framework implemented using QEMU's qtest infrastructure. The framework extensively exercises live migration features including precopy, postcopy, TLS encryption, migration over files, checkpoint/restore (CPR), and compression mechanisms. The tests reside in `tests/qtest/migration/` and orchestrate pairs of QEMU instances ("source" and "destination") to validate migration correctness under diverse scenarios.

---

## Purpose and Scope

The qtest migration testing framework verifies QEMU live migration functionality with a range of transport mechanisms, migration protocols (precopy, postcopy), extensions (TLS encryption, multifd channel passing), file-based migration, checkpoint/restore workflows, and compression backends. It achieves this by spawning paired QEMU instances with controlled migration parameters, synchronizing their states, exchanging data, and asserting consistency after migration completes.

Sources: `tests/qtest/migration-test.c:1-68` [], `tests/qtest/migration/framework.c:1-58` []

---

## Overview of Migration Test Framework

The migration tests are written as qtest test cases using GLib's testing framework that launch two QEMU processes acting as a source VM and a destination VM [tests/qtest/migration-test.c:37-67](). Meson defines `migration-test` as a slow qtest (`tests/qtest/meson.build:8()`).

### Entry Point: `tests/qtest/migration-test.c`

The test suite entry point initializes the GLib test framework, parses arguments like `--full`, obtains a `MigrationTestEnv` instance, and registers test suites [tests/qtest/migration-test.c:37-58]():

```c
int main(int argc, char **argv)
{
    MigrationTestEnv *env;
    int ret;
    bool full_set = false;

    parse_args(&argc, &argv, &full_set);

    g_test_init(&argc, &argv, NULL);
    env = migration_get_env();
    env->full_set = full_set;
    module_call_init(MODULE_INIT_QOM);

    migration_test_add_tls(env);
    migration_test_add_compression(env);
    migration_test_add_postcopy(env);
    migration_test_add_file(env);
    migration_test_add_precopy(env);
    migration_test_add_cpr(env);
    migration_test_add_misc(env);
    migration_test_add_colo(env);

    ret = g_test_run();
    g_assert_cmpint(ret, ==, 0);

    ret = migration_env_clean(env);
    return ret;
}
```

Sources: `tests/qtest/migration-test.c:13-67` [], `tests/qtest/meson.build:1-20` []

---

## Migration Test Environment and Framework Core

The shared test logic, state tracking, and synchronization helpers reside in `tests/qtest/migration/framework.c` and `tests/qtest/migration/framework.h`.

### `MigrationTestEnv` and `MigrateStart`

The environment struct `MigrationTestEnv` holds feature flags (KVM, HVF, TCG, userfaultfd, dirty ring), architecture, binary paths (`qemu_src`, `qemu_dst`), and temp directories [tests/qtest/migration/framework.h:44-57](). Parameters for launching QEMU instances are encapsulated in `MigrateStart` [tests/qtest/migration/framework.h:123-153]().

### Synchronization and Magic Markers

To guarantee that at least one migration iteration occurs and memory is dirtied, tests write a `MAGIC_MARKER` into guest RAM at `start_address + MAGIC_OFFSET` [tests/qtest/migration/framework.c:95-110]() and monitor destination memory until the marker appears [tests/qtest/migration/framework.c:112-126]().

```mermaid
flowchart TD
    subgraph CodeSpace ["Code Entity Space"]
        A["migration_test_add_precopy()"] --> B["test_precopy_common()"]
        B --> C["migrate_start()"]
        C --> D["migrate_prepare_for_dirty_mem()"]
        D --> E["qtest_writeq()"]
        E --> F["migrate_wait_for_dirty_mem()"]
        F --> G["check_guests_ram()"]
    end
```

Sources: `tests/qtest/migration/framework.c:39-195` [], `tests/qtest/migration/framework.h:44-153` []

---

## QMP Interaction and Migration Utilities

The test framework interacts with QEMU via QMP helper functions in `tests/qtest/migration/migration-qmp.c` and `tests/qtest/migration/migration-util.c`.

Key helper functions include:
- `migrate_qmp()`: Sends the `migrate` QMP command with URIs or channel objects [tests/qtest/migration/migration-qmp.c:112-140]().
- `migrate_incoming_qmp()`: Sets up incoming migration on the destination QEMU [tests/qtest/migration/migration-qmp.c:153-195]().
- `migration_event_wait()`: Waits for specific `MIGRATION` QEMU events (such as `setup`, `completed`, `failed`) [tests/qtest/migration/migration-qmp.c:38-52]().

```mermaid
flowchart TD
    subgraph QMPCodeSpace ["QMP & Utility Code Entities"]
        JQ["migrate_str_to_channel()"] --> V["qobject_input_visitor_new_str()"]
        MQ["migrate_qmp()"] --> QC["qtest_qmp_assert_success()"]
        MI["migrate_incoming_qmp()"] --> EV["migration_event_wait()"]
    end
```

Sources: `tests/qtest/migration/migration-qmp.c:1-195` [], `tests/qtest/migration/migration-util.c:1-166` []

---

## Migration Test Suites

The test suites are organized into modules covering specific migration subsystems:

### 1. Precopy Tests (`tests/qtest/migration/precopy-tests.c`)
Tests standard precopy live migration, suspend/resume combinations, and dirty ring tracking [tests/qtest/migration/precopy-tests.c:38-74](), as well as switchover ACK capabilities [tests/qtest/migration/precopy-tests.c:192-204]().

Sources: `tests/qtest/migration/precopy-tests.c:1-241` []

### 2. Postcopy Tests (`tests/qtest/migration/postcopy-tests.c`)
Exercises postcopy migration protocols where memory pages are fetched on-demand by the destination, including recovery failure injection stages (`POSTCOPY_FAIL_CHANNEL_ESTABLISH`, `POSTCOPY_FAIL_RECOVERY`) defined in `framework.h` [tests/qtest/migration/framework.h:155-164]().

Sources: `tests/qtest/migration/postcopy-tests.c:1-100` [], `tests/qtest/migration/framework.h:155-164` []

### 3. TLS Tests (`tests/qtest/migration/tls-tests.c`)
Validates secure migration over TLS using Pre-Shared Keys (`tls-creds-psk`) and X.509 certificates (`tls-creds-x509`), verifying both matching and mismatching security credentials [tests/qtest/migration/tls-tests.c:26-196]().

Sources: `tests/qtest/migration/tls-tests.c:1-196` []

### 4. File-Based Tests (`tests/qtest/migration/file-tests.c`)
Tests saving and restoring VM state to/from regular files (`file:` URI), file offsets, fdsets, mapped-ram capabilities (`MAPPED_RAM`), and direct-I/O (`O_DIRECT`) parameters [tests/qtest/migration/file-tests.c:67-210]().

Sources: `tests/qtest/migration/file-tests.c:1-228` []

### 5. Checkpoint/Restore (CPR) Tests (`tests/qtest/migration/cpr-tests.c`)
Verifies CPR modes including `cpr-reboot` and `cpr-transfer` utilizing dedicated CPR channels and socket transports [tests/qtest/migration/cpr-tests.c:25-164]().

Sources: `tests/qtest/migration/cpr-tests.c:1-207` []

### 6. Compression Tests (`tests/qtest/migration/compression-tests.c`)
Exercises migration compression engines and multi-channel configurations.

Sources: `tests/qtest/migration/compression-tests.c:1-100` []

### 7. Miscellaneous Tests (`tests/qtest/migration/misc-tests.c`)
Covers UUID validation checks, URI/channel error handling, `x-ignore-shared` shared RAM optimizations, and migration stream analysis via `scripts/analyze-migration.py` [tests/qtest/migration/misc-tests.c:25-221]().

Sources: `tests/qtest/migration/misc-tests.c:1-264` []

---

# References

- `tests/qtest/migration-test.c:1-67` []
- `tests/qtest/meson.build:1-20` []
- `tests/qtest/migration/framework.c:1-195` []
- `tests/qtest/migration/framework.h:1-208` []
- `tests/qtest/migration/precopy-tests.c:1-241` []
- `tests/qtest/migration/cpr-tests.c:1-207` []
- `tests/qtest/migration/tls-tests.c:1-196` []
- `tests/qtest/migration/file-tests.c:1-228` []
- `tests/qtest/migration/misc-tests.c:1-264` []
- `tests/qtest/migration/migration-qmp.c:1-195` []
- `tests/qtest/migration/migration-util.c:1-166` []

---

# Page: System Initialization

# System Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [hw/core/qdev-hotplug.c](hw/core/qdev-hotplug.c)
- [include/qapi/qmp/qerror.h](include/qapi/qmp/qerror.h)
- [qapi/block.json](qapi/block.json)
- [qapi/char.json](qapi/char.json)
- [qapi/control.json](qapi/control.json)
- [qapi/machine.json](qapi/machine.json)
- [qapi/misc.json](qapi/misc.json)
- [qapi/net.json](qapi/net.json)
- [qapi/qdev.json](qapi/qdev.json)
- [qapi/qom.json](qapi/qom.json)
- [qapi/run-state.json](qapi/run-state.json)
- [qapi/ui.json](qapi/ui.json)
- [qemu-options.hx](qemu-options.hx)
- [system/qdev-monitor.c](system/qdev-monitor.c)
- [system/vl.c](system/vl.c)

</details>



## Purpose and Scope

This page provides a high-level overview of QEMU's system initialization process. It explains the steps from the startup command-line invocation through parsing and configuration, machine and device instantiation, up to launching the main event loop that drives the virtual machine's operation.

The objective is to orient the reader to how QEMU transitions from a static command line specification of a virtual machine to running it in a real environment. For detailed operational and subsystem-specific descriptions, please refer to the linked child pages:

- [Command-Line Interface and Startup](#11.1) — Command-line option processing, machine initialization steps, main event loop, and OS abstractions.
- [Networking Stack](#11.2) — Network subsystem initialization and backends.
- [Cryptography and Security](#11.3) — Crypto libraries initialization and security features.
- [Record/Replay and Deterministic Execution](#11.4) — Setup of deterministic execution through record/replay.

Sources: [system/vl.c:1-120]()

## Initialization Overview

The core of QEMU's startup sequence is implemented in the function `qemu_init()` located in `system/vl.c`. This function processes all command-line options, configures various subsystems, creates machine instances and devices, and finally enters the main event loop.

### Initialization Phase Flow

```mermaid
flowchart TD
    main["main()"] --> qemu_init["qemu_init() (system/vl.c)"]
    qemu_init --> opts_proc["QemuOpts Processing"]
    opts_proc --> select_machine["select_machine()"]
    select_machine --> configure_accel["configure_accelerators()"]
    configure_accel --> configure_blockdev["configure_blockdev()"]
    configure_blockdev --> parse_numa["parse_numa()"]
    parse_numa --> device_init["device_init_func()"]
    device_init --> machine_done["qdev_machine_creation_done()"]
    machine_done --> mainloop["qemu_main_loop()"]

    subgraph "Subsystem Preparations"
        configure_blockdev
        parse_numa
    end
```
Sources: [system/vl.c:1-200]()

## Command-Line Option Processing

QEMU handles command-line options using the `QemuOpts` framework alongside modern QAPI-based configuration for more complex objects. The option definitions reside in `qemu-options.hx`, employing the `DEF()` macro to generate code and help text.

Key command-line flags and their purposes include:

| Option | Flag(s) | Description |
|--------|---------|-------------|
| `-machine` | `QEMU_OPTION_machine` | Selects machine type and associated properties (e.g., accelerators like kvm, tcg) [qemu-options.hx:27-52]() |
| `-help` | `-h`, `-help` | Display help and exit [qemu-options.hx:13-18]() |
| `-version` | `-version` | Display version information and exit [qemu-options.hx:20-25]() |

The option data is stored temporarily in specialized data structures during parsing, such as `machine_opts_dict` (a `QDict`), linked lists for device and object options, and queues for block device options [system/vl.c:150-185]().

### Configuration Storage Data Structures

```mermaid
graph TB
    subgraph "Configuration Storage"
        MachineOptsDict["machine_opts_dict (QDict)"]
        ObjectOptions["object_opts (QTAILQ of ObjectOption)"]
        DeviceOptions["device_opts (QTAILQ of DeviceOption)"]
        BlockdevQueue["bdo_queue (BlockdevOptionsQueue)"]
    end

    subgraph "Static Parser Variables"
        cpu_option["cpu_option (const char*)"]
        mem_path["mem_path (const char*)"]
        incoming["incoming (const char*)"]
        accelerators["accelerators (const char*)"]
    end

    Parser["qemu_init() Command-Line Parser"] --> MachineOptsDict
    Parser --> ObjectOptions
    Parser --> DeviceOptions
    Parser --> BlockdevQueue
    Parser --> cpu_option
    Parser --> mem_path
    Parser --> incoming
    Parser --> accelerators
```
Sources: [system/vl.c:168-185](), [qemu-options.hx:13-73]()

## Event Loop Initialization

QEMU's runtime operates around a central event loop based on the `AioContext` structure managing asynchronous events and I/O.

### Key Components of the Event Loop

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **AioContext** | `AioContext` (struct) in `util/async.c` | Main container for managing event sources such as file descriptors, timers, and bottom halves [util/async.c:70-120]() |
| **Bottom Half (BH)** | `QEMUBH` | Lightweight deferred callbacks executed shortly after their trigger [util/async.c:60-75]() |
| **Timers** | `QEMUTimer` | Timers triggered at specific clock deadlines, coordinated by `main_loop_tlg` [include/qemu/timer.h:85-95]() |
| **IOThread** | `IOThread` | Threads each with own `AioContext` used for offloading I/O workloads [system/iothread.c:28-65]() |

Sources: [util/async.c:60-120](), [include/qemu/timer.h:85-95]()

### Timer System Setup

The main loop timer list group `main_loop_tlg` holds timers grouped by clock domains including realtime and virtual clocks. This grouping enables layered timing control for guest execution [include/qemu/timer.h:90-100]().

Sources: [include/qemu/timer.h:90-100]()

## Machine and Device Initialization

Once command-line options are parsed and validated, QEMU instantiates the selected machine platform and emulates PCs, SoCs or others as appropriate.

- The `-machine` option (with properties such as `accel=kvm`) controls platform type and hardware acceleration backend [qemu-options.hx:27-76]().
- Default devices like VGA, serial ports, floppy controllers are automatically added unless disabled via explicit command-line flags or options [system/vl.c:198-210]().

### Default Device Creation Logic

```mermaid
graph LR
    UCmdLine["User Command Line"]
    FlagsCheck["Check default_device flags"]
    DefaultDeviceSet["default_list array in system/vl.c"]
    CreateDevice["Create Device"]

    UCmdLine --> FlagsCheck
    FlagsCheck --> DefaultDeviceSet
    DefaultDeviceSet --> CreateDevice
```
Sources: [system/vl.c:198-210](), [qemu-options.hx:27-76]()

## Subsystem Overviews

The system initialization incorporates setup and preparation of multiple subsystems critical for full VM operation. These are explored comprehensively in linked child pages:

- **Command-Line Interface and Startup** (#11.1): Describes command-line option handling, processing `QemuOpts`, machine initialization calls, main event loop startup, and platform-specific abstractions.  
- **Networking Stack** (#11.2): Covers net backend initialization including tap, slirp, vhost-user, vDPA, socket handling, filters, and COLO networking.  
- **Cryptography and Security** (#11.3): Details crypto library initialization (ciphers, hashes, TLS), key management, authz framework, and confidential computing facilities like SEV and SGX.  
- **Record/Replay and Deterministic Execution** (#11.4): Explains deterministic execution infrastructure, capturing and replaying I/O, interrupts, and timers for replay accuracy.

Sources: [system/vl.c:1-300]()

## Transition to Runtime/Main Loop

After complete startup, QEMU transitions into runtime by entering the main event loop which continuously polls async file descriptors, runs pending timers, and executes bottom halves.

- `aio_poll()` checks and handles pending I/O events [util/aio-posix.c:37-40]().  
- `qemu_clock_run_all_timers()` processes expired timers for all clock domains [include/qemu/timer.h:230-237]().  
- `aio_bh_poll()` runs bottom half callbacks to handle deferred events [util/async.c:181-228]().  

This event-driven loop drives emulated device operation, guest CPU execution, and host-guest interactions continuously [system/vl.c:1-1000]().

Sources: [system/vl.c:1-1000](), [util/async.c:181-228](), [include/qemu/timer.h:230-237]()

---

# References and Sources

- [system/vl.c:1-300]()  
- [qemu-options.hx:1-100]()  
- [util/async.c:1-228]()  
- [system/iothread.c:1-100]()  
- [include/qemu/main-loop.h:1-100]()  
- [include/qemu/timer.h:48-100,230-237]()  
- [util/aio-posix.c:37-40]()

---

# Page: Command-Line Interface and Startup

# Command-Line Interface and Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/hostmem-epc.c](backends/hostmem-epc.c)
- [backends/hostmem-file.c](backends/hostmem-file.c)
- [backends/hostmem-memfd.c](backends/hostmem-memfd.c)
- [backends/hostmem-ram.c](backends/hostmem-ram.c)
- [backends/hostmem-shm.c](backends/hostmem-shm.c)
- [backends/hostmem.c](backends/hostmem.c)
- [backends/meson.build](backends/meson.build)
- [block/meson.build](block/meson.build)
- [docs/about/deprecated.rst](docs/about/deprecated.rst)
- [docs/about/removed-features.rst](docs/about/removed-features.rst)
- [hw/core/machine-hmp-cmds.c](hw/core/machine-hmp-cmds.c)
- [hw/core/machine-qmp-cmds.c](hw/core/machine-qmp-cmds.c)
- [hw/core/qdev-hotplug.c](hw/core/qdev-hotplug.c)
- [hw/dma/xlnx_dpdma.c](hw/dma/xlnx_dpdma.c)
- [include/hw/dma/xlnx_dpdma.h](include/hw/dma/xlnx_dpdma.h)
- [include/hw/i386/hostmem-epc.h](include/hw/i386/hostmem-epc.h)
- [include/qapi/dealloc-visitor.h](include/qapi/dealloc-visitor.h)
- [include/qapi/qmp/qerror.h](include/qapi/qmp/qerror.h)
- [include/qemu/cutils.h](include/qemu/cutils.h)
- [include/qemu/mmap-alloc.h](include/qemu/mmap-alloc.h)
- [include/qemu/osdep.h](include/qemu/osdep.h)
- [include/qemu/sockets.h](include/qemu/sockets.h)
- [include/system/hostmem.h](include/system/hostmem.h)
- [include/system/qmp-cpu.h](include/system/qmp-cpu.h)
- [qapi/accelerator.json](qapi/accelerator.json)
- [qapi/block.json](qapi/block.json)
- [qapi/char.json](qapi/char.json)
- [qapi/control.json](qapi/control.json)
- [qapi/machine.json](qapi/machine.json)
- [qapi/misc.json](qapi/misc.json)
- [qapi/net.json](qapi/net.json)
- [qapi/qdev.json](qapi/qdev.json)
- [qapi/qom.json](qapi/qom.json)
- [qapi/run-state.json](qapi/run-state.json)
- [qapi/sockets.json](qapi/sockets.json)
- [qapi/ui.json](qapi/ui.json)
- [qemu-options.hx](qemu-options.hx)
- [stubs/meson.build](stubs/meson.build)
- [stubs/qmp-cpu-arm.c](stubs/qmp-cpu-arm.c)
- [stubs/qmp-cpu-i386.c](stubs/qmp-cpu-i386.c)
- [stubs/qmp-cpu-loongarch.c](stubs/qmp-cpu-loongarch.c)
- [stubs/qmp-cpu-riscv.c](stubs/qmp-cpu-riscv.c)
- [stubs/qmp-cpu-s390x.c](stubs/qmp-cpu-s390x.c)
- [system/qdev-monitor.c](system/qdev-monitor.c)
- [system/vl.c](system/vl.c)
- [target/arm/arm-qmp-cmds.c](target/arm/arm-qmp-cmds.c)
- [target/loongarch/loongarch-qmp-cmds.c](target/loongarch/loongarch-qmp-cmds.c)
- [target/mips/system/mips-qmp-cmds.c](target/mips/system/mips-qmp-cmds.c)
- [target/ppc/ppc-qmp-cmds.c](target/ppc/ppc-qmp-cmds.c)
- [target/riscv/riscv-qmp-cmds.c](target/riscv/riscv-qmp-cmds.c)
- [target/s390x/cpu_models_system.c](target/s390x/cpu_models_system.c)
- [tests/unit/meson.build](tests/unit/meson.build)
- [tests/unit/test-cutils.c](tests/unit/test-cutils.c)
- [tests/unit/test-qga.c](tests/unit/test-qga.c)
- [util/cutils.c](util/cutils.c)
- [util/hexdump.c](util/hexdump.c)
- [util/meson.build](util/meson.build)
- [util/mmap-alloc.c](util/mmap-alloc.c)
- [util/oslib-posix.c](util/oslib-posix.c)
- [util/oslib-win32.c](util/oslib-win32.c)
- [util/qemu-sockets.c](util/qemu-sockets.c)

</details>



This document details QEMU's command-line interface (CLI) processing, the system initialization sequence, and the transition to the main event loop. It explains how arguments are parsed, stored, and eventually used to construct the guest machine state. It also covers asynchronous I/O contexts, the main event loop mechanisms, and the OS abstraction utilities found in `util/` and `stubs/`.

---

## Command-Line Option Definition and Processing

QEMU's CLI is specified centrally, allowing generation of both C code for argument parsing and user help documentation. The CLI parsing in `qemu_init()` translates command-line strings into internal data structures for machine and device configuration.

### Option Definition System

The command-line options are defined in the macro file `qemu-options.hx`. This header uses a DSL based on macros:

```c
DEF("help", 0, QEMU_OPTION_h,
    "-h or -help     display this help and exit\n", QEMU_ARCH_ALL)
DEF("machine", HAS_ARG, QEMU_OPTION_machine,
    "-machine [type=]name[,prop=value[,...]]\n"
    "                selects emulated machine ('-machine help' for list)\n",
    QEMU_ARCH_ALL)
```

- `DEF` macro parameters specify the option string, whether it takes an argument, an internal enum, help text, and architecture applicability.
- The macro system is designed to generate enums, option structures, parser code, and documentation simultaneously [qemu-options.hx:6-49]().

The options range include:
- Standard flags (e.g., `-help`, `-version`) [qemu-options.hx:11-25]().
- Machine selection with configurable properties and accelerators (`-machine`) [qemu-options.hx:27-49]().
- Object, device, and block device options representing QOM entities (`-object`, `-device`, `-blockdev`) [qemu-options.hx:136-140]().

### Command-Line Option Processing Flow

Argument parsing is done in `qemu_init()` inside `system/vl.c`. Here, the input argument vector is iterated through with a large switch on option enums. The resulting configuration is stored in:

- `machine_opts_dict` — a key-value dictionary of machine property options: an instance of `QDict*` [system/vl.c:178-180]().
- `object_opts` and `device_opts` — `QTAILQ` linked lists storing `-object` and `-device` options for later instantiation [system/vl.c:179-180]().
- `bdo_queue` — a simple queue of block device options for deferred processing [system/vl.c:185]().

```mermaid
graph TB
    CLI["CommandLineArgumentsargv"] --> qemu_main["qemu_main"]
    qemu_main --> qemu_init["qemu_init"]
    qemu_init --> opt_loop["OptionParsingLoopSwitch"]
    
    opt_loop --> machine_opts_dict["machine_opts_dictQDict"]
    opt_loop --> object_opts["object_optsQTAILQ"]
    opt_loop --> device_opts["device_optsQTAILQ"]
    opt_loop --> bdo_queue["bdo_queueBlockdevOptionsQueue"]
    
    machine_opts_dict --> select_machine["select_machine"]
    object_opts --> user_creatable_add_qapi["user_creatable_add_qapi"]
    device_opts --> qdev_device_add_from_qdict["qdev_device_add_from_qdict"]
    bdo_queue --> blockdev_init["blockdev_init"]
```
Sources: [qemu-options.hx:6-49](), [system/vl.c:149-185](), [system/vl.c:2730-2835]().

---

## Startup Sequence

The startup logic sub-divides into phases to impose dependency ordering.

### Initialization Phases in `qemu_init()`

1. **Early Setup**: Host OS and signal initialization, loading modules, and preparing basic utilities [system/vl.c:2660-2700]().

2. **Command-Line Parsing**: `argv` is scanned, populating `machine_opts_dict`, `object_opts`, `device_opts`, and `bdo_queue` [system/vl.c:2730-3300]().

3. **Machine Selection**: Based on `-machine` option (defaulting if omitted), the `MachineClass` is selected, and `current_machine` is instantiated accordingly [system/vl.c:3340-3360](), [system/vl.c:523]().

4. **Accelerators Configuration**: Accelerator backends for CPU/system simulation (like KVM, TCG, HVF) are selected and initialized by `configure_accelerators()` based on the `accel=` machine property [system/vl.c:3400-3410](), [qemu-options.hx:69-74]().

5. **Object Instantiation**: Non-device QOM objects (e.g., host memory backends, crypto secrets) from `object_opts` are created via `user_creatable_add_qapi()` [system/vl.c:3420-3430](), [backends/hostmem.c:12-26]().

6. **Board Initialization**: `machine_run_board_init()` calls the board-specific init function (e.g., `pc_init1` on x86) which sets up the guest RAM and buses [system/vl.c:3440-3450]().

7. **Device Creation**: Device options from `device_opts` are realized with `qemu_create_cli_devices()`, adding devices to the QOM and bus structures [system/vl.c:3460-3470]().

```mermaid
graph LR
    argv["CLIargv"] --> qemu_init["qemu_init"]
    qemu_init --> parse_opts["ParseOptsIntoDataStructures"]
    parse_opts --> machine_select["select_machine"]
    machine_select --> accel_config["configure_accelerators"]
    accel_config --> obj_create["user_creatable_add_qapi"]
    obj_create --> board_init["machine_run_board_init"]
    board_init --> dev_create["qemu_create_cli_devices"]
    dev_create --> main_loop_start["StartMainEventLoop"]
```
Sources: [system/vl.c:2654-3500](), [system/vl.c:514-530](), [backends/hostmem.c:12-26]().

---

## Transition to Main Event Loop

Once initialization completes, QEMU transitions to its main emulation loop.

### Main Loop Entry in `qemu_main_loop()`

Defined in `util/main-loop.c`, the main loop repeatedly waits for events and processes asynchronous work:

- `main_loop_wait()` manages event waiting.
- Uses `os_host_main_loop_wait()`, which is OS-specific and polls file descriptors.
- Within the wait, `aio_poll(qemu_aio_context)` polls asynchronous I/O [util/main-loop.c:523-535]().

```mermaid
graph TD
    start["qemu_main_loop"] --> wait["main_loop_wait"]
    wait --> os_wait["os_host_main_loop_wait"]
    os_wait --> aio_poll["aio_poll"]
    aio_poll --> bh_poll["aio_bh_poll"]
    bh_poll --> timers["qemu_clock_run_all_timers"]
    timers --> wait
```
Sources: [util/main-loop.c:523-535](), [util/async.c:43-71](), [util/async.c:181-228](), [include/qemu/timer.h:48-54](), [include/qemu/timer.h:230-237]().

### Bottom Halves and Timers

- **QEMUBH (Bottom Halves)**: Lightweight deferred callbacks executed after event waits to avoid complexity during nested calls [util/async.c:43-71]().
- **Timers (`qemu_clock_run_all_timers`)** maintain virtual and real-time clocks, firing expiration callbacks as needed [include/qemu/timer.h:230-237]().

---

## Asynchronous I/O Contexts (AIO)

QEMU abstracts asynchronous I/O with `AioContext`. This context manages polling and dispatching event completions for file/device I/O accelerations.

- `aio_poll()` inspects registered I/O contexts and handles completions [util/main-loop.c:530-535]().
- Different backends exist, e.g. POSIX AIO, io_uring on Linux, or Windows overlapped I/O.
- Managed through the `aio_bh_poll()` bottom halves function to serialize completions safely.

This infrastructure allows QEMU to handle block and character device I/O efficiently without blocking the main thread.
Sources: [util/main-loop.c:523-535](), [util/async.c:181-228]().

---

## OS Abstraction Utilities

QEMU utilizes a portable OS abstraction layer with implementations located in `util/oslib-posix.c`, `util/oslib-win32.c`, and `stubs/`.

- `include/qemu/osdep.h` centralizes OS includes and declarations to shield source code from platform differences [include/qemu/osdep.h:1-235]().
- POSIX-specific utilities like threading (`qemu_get_thread_id()`), thread signaling, daemonizing, and pidfile creation exist in `util/oslib-posix.c` [util/oslib-posix.c:50-205]().
- Socket APIs such as TCP/IPv4/IPv6 address handling and socket creation are implemented in `util/qemu-sockets.c` with portability in mind [util/qemu-sockets.c:1-216]().
- Allocation helpers like `qemu_anon_ram_alloc` abstract anonymous memory allocation with alignment and flags [util/oslib-posix.c:208-236]().
- Cross-platform macros and traits like `coroutine_fn` are defined in `include/qemu/osdep.h` for compiler-neutral annotations [include/qemu/osdep.h:190-240]().

Together, these layers allow QEMU source code to run on Linux, Windows, macOS, and Emscripten with minimal conditional clutter.
Sources: [include/qemu/osdep.h:1-235](), [util/oslib-posix.c:50-236](), [util/qemu-sockets.c:1-216]().

---

## Configuration Validation and Error Handling

QEMU applies strict validation on command-line options during `qemu_init()` and machine/device creation:

- Deprecated features generate warnings and are planned for phased removal, aligning with the 6-year machine type deprecation policy [docs/about/deprecated.rst:6-72]().
- Legacy CLI forms such as short boolean flags (e.g., `share`/`noshare`) are discouraged to enhance clarity [docs/about/deprecated.rst:33-38]().
- The now removed or replaced options (ex. `-mon`, `-net vlan`, `-redir`) are documented for user migration [docs/about/removed-features.rst:1-176]().
- Errors from invalid command-line or runtime configuration produce error reports early in startup, preventing partial initialization [system/vl.c:2700-2750]().

---

# Summary Diagram: CLI to System Initialization Mapping

```mermaid
graph TB
    argv["UserCLIargv"] --> qemu_main["qemu_main"]
    qemu_main --> qemu_init["qemu_init"]
    qemu_init --> parse_loop["OptionParsingLoopSwitch"]
    parse_loop --> machine_opts_dict["machine_opts_dictQDict"]
    parse_loop --> object_opts["object_optsQTAILQ"]
    parse_loop --> device_opts["device_optsQTAILQ"]
    parse_loop --> bdo_queue["bdo_queueQSIMPLEQ"]

    machine_opts_dict --> machine_select["select_machine"]
    machine_select --> instantiate_machine["current_machineAssignment"]

    object_opts --> instantiate_objects["user_creatable_add_qapi"]
    device_opts --> instantiate_devices["qdev_device_add_from_qdict"]
    bdo_queue --> blockdev_init["blockdev_init"]

    instantiate_machine --> configure_accel["configure_accelerators"]
    instantiate_objects --> board_init["machine_run_board_init"]
    instantiate_devices --> board_init
    board_init --> post_board_init["QEMURuntimeReady"]
    post_board_init --> qemu_main_loop["qemu_main_loop"]
```
Sources: [system/vl.c:2654-3500](), [system/vl.c:178-185]().

---

# Summary Diagram: Main Loop and Event Handling

```mermaid
graph LR
    qemu_main_loop["qemu_main_loop"] --> main_loop_wait["main_loop_wait"]
    main_loop_wait --> os_host_wait["os_host_main_loop_wait"]
    os_host_wait --> aio_poll["aio_poll"]
    aio_poll --> aio_bh_poll["aio_bh_poll"]
    aio_bh_poll --> timers["qemu_clock_run_all_timers"]
    timers --> main_loop_wait
```
Sources: [util/main-loop.c:523-535](), [util/async.c:43-71]().

---

# Summary Table: Key Data Structures for CLI and Startup

| Structure / Symbol           | Purpose                                  | Location                          |
|-----------------------------|------------------------------------------|---------------------------------|
| `QDict *machine_opts_dict`   | Store machine options key-value pairs    | `system/vl.c`                   |
| `QTAILQ_HEAD(object_opts)`  | Queue of QOM objects from CLI `-object`  | `system/vl.c`                   |
| `QTAILQ_HEAD(device_opts)`  | Queue of devices from CLI `-device`      | `system/vl.c`                   |
| `QSIMPLEQ_HEAD(bdo_queue)`  | Queue of block device options `-blockdev`| `system/vl.c`                   |
| `MachineClass`              | Class descriptor for machine type         | `hw/core/machine.c`             |
| `current_machine`           | Instance of the selected machine          | `system/vl.c`                   |
| `AioContext`                | Async I/O management context               | `util/main-loop.c`              |
| `QEMUBH` (Bottom Halves)    | Deferred callbacks queue                    | `util/async.c`                  |

---

# Notes on Deprecations and Removed Features

- Versioned machine types follow a 6-year support policy: they are deprecated after 3 years (9 releases), then removed after another 3 years [docs/about/deprecated.rst:14-25]().
- The generic `-mon` option is deprecated in favor of explicit QOM monitor objects [docs/about/deprecated.rst:64-72]().
- Short-form booleans are deprecated to encourage clear syntax [docs/about/deprecated.rst:33-38]().
- Various legacy network and block device options have been removed in favor of the modern object and device model [docs/about/removed-features.rst:1-176]().

---

# Conclusion

This page provided a detailed overview of QEMU's:
- Command-line option definition mechanism and parsing logic,
- Initialization sequence for setting up machine, accelerator, and device layers,
- Transition into the asynchronous main event loop driven by timers, bottom halves, and AIO contexts,
- OS abstraction layers that unify multi-platform support.

This foundation is critical for understanding QEMU's startup and runtime flow leading into system emulation.

---

# References

- `qemu-options.hx:1-145` — Command-line options definitions  
- `system/vl.c:149-184`, `system/vl.c:2650-3500` — CLI processing and initialization sequence  
- `util/main-loop.c:523-535` — Main event loop  
- `util/async.c:43-71`, `util/async.c:181-228` — Bottom halves and async processing  
- `include/qemu/osdep.h:1-235` — OS abstractions and includes  
- `util/oslib-posix.c:50-236` — POSIX system utilities  
- `docs/about/deprecated.rst:1-72` — Deprecated features and policies  
- `docs/about/removed-features.rst:1-176` — Removed options and features  

This page corresponds to Section 11.1 of the QEMU Technical Documentation Wiki.

---

# Page: Networking Stack

# Networking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.patchew.yml](.patchew.yml)
- [chardev/baum.c](chardev/baum.c)
- [chardev/spice.c](chardev/spice.c)
- [chardev/testdev.c](chardev/testdev.c)
- [chardev/trace-events](chardev/trace-events)
- [docs/interop/vhost-vdpa.rst](docs/interop/vhost-vdpa.rst)
- [hw/virtio/trace-events](hw/virtio/trace-events)
- [hw/virtio/vdpa-dev.c](hw/virtio/vdpa-dev.c)
- [hw/virtio/vhost-iova-tree.c](hw/virtio/vhost-iova-tree.c)
- [hw/virtio/vhost-iova-tree.h](hw/virtio/vhost-iova-tree.h)
- [hw/virtio/vhost-shadow-virtqueue.c](hw/virtio/vhost-shadow-virtqueue.c)
- [hw/virtio/vhost-shadow-virtqueue.h](hw/virtio/vhost-shadow-virtqueue.h)
- [hw/virtio/vhost-vdpa.c](hw/virtio/vhost-vdpa.c)
- [hw/virtio/virtio-iommu-pci.c](hw/virtio/virtio-iommu-pci.c)
- [hw/virtio/virtio-iommu.c](hw/virtio/virtio-iommu.c)
- [include/chardev/spice.h](include/chardev/spice.h)
- [include/hw/virtio/vhost-vdpa.h](include/hw/virtio/vhost-vdpa.h)
- [include/hw/virtio/virtio-iommu.h](include/hw/virtio/virtio-iommu.h)
- [include/net/checksum.h](include/net/checksum.h)
- [include/net/filter.h](include/net/filter.h)
- [include/net/net.h](include/net/net.h)
- [include/qemu/compiler.h](include/qemu/compiler.h)
- [include/qemu/envlist.h](include/qemu/envlist.h)
- [include/qemu/iova-tree.h](include/qemu/iova-tree.h)
- [include/qemu/queue.h](include/qemu/queue.h)
- [include/qemu/rcu_queue.h](include/qemu/rcu_queue.h)
- [net/checksum.c](net/checksum.c)
- [net/dump.c](net/dump.c)
- [net/filter.c](net/filter.c)
- [net/hub.c](net/hub.c)
- [net/l2tpv3.c](net/l2tpv3.c)
- [net/net.c](net/net.c)
- [net/netmap.c](net/netmap.c)
- [net/slirp.c](net/slirp.c)
- [net/socket.c](net/socket.c)
- [net/tap-bsd.c](net/tap-bsd.c)
- [net/tap-linux.c](net/tap-linux.c)
- [net/tap-linux.h](net/tap-linux.h)
- [net/tap-solaris.c](net/tap-solaris.c)
- [net/tap-stub.c](net/tap-stub.c)
- [net/tap-win32.c](net/tap-win32.c)
- [net/tap.c](net/tap.c)
- [net/tap_int.h](net/tap_int.h)
- [net/vde.c](net/vde.c)
- [net/vhost-user.c](net/vhost-user.c)
- [net/vhost-vdpa.c](net/vhost-vdpa.c)
- [scripts/checkpatch.pl](scripts/checkpatch.pl)
- [scripts/cocci-macro-file.h](scripts/cocci-macro-file.h)
- [scripts/get_maintainer.pl](scripts/get_maintainer.pl)
- [util/bitops.c](util/bitops.c)
- [util/envlist.c](util/envlist.c)
- [util/iova-tree.c](util/iova-tree.c)

</details>



The purpose of this document is to provide a comprehensive technical description of QEMU's networking subsystem. The scope includes guest-to-host network bridging, the `NetClientState` abstraction, individual backend implementations (tap, slirp, socket, stream, vhost-user, and vDPA), the net filter framework, and COLO (Coarse-grain Lock-stepping) network comparison mechanisms.

## Core Architecture and Data Flow

At the core of QEMU's networking subsystem is the `NetClientState` structure, which defines an endpoint in the packet routing graph [include/net/net.h:118-137](). Virtual NICs inside the guest (frontends) link to host-side drivers (backends) through peer pointers, establishing a bi-directional communication path for network frames.

### Key Data Structures

- `NetClientState`: Represents an active network endpoint, tracking link status, queues, pointers to backend/frontend peers, and a list of attached net filters [include/net/net.h:118-137]().
- `NetClientInfo`: A table of function pointers defining virtual methods for network operations such as `NetReceive`, `NetReceiveIOV`, `NetCanReceive`, `NetCleanup`, and status change handlers [include/net/net.h:88-116]().
- `NICInfo` / `NICState`: Manages guest-facing NIC properties, including hardware MAC addresses (`MACAddr`) and arrays of multiqueue client peers (`NICPeers`) [include/net/net.h:28-37, 141-147]().

### Packet Flow Implementation

When a backend receives raw packet data from the host interface (e.g., via a TAP file descriptor), it invokes `qemu_send_packet()` [net/net.c:690-694](). This routes the packet through any installed net filters (`NetFilterState`) before invoking the peer's `receive` or `receive_iov` callback within `NetClientInfo`.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        HostInterface["Host Network Interface"] --> QEMUBackend["QEMU Backend Driver"]
        QEMUBackend --> QEMUCore["QEMU Net Core Router"]
        QEMUCore --> GuestFrontend["Guest VirtIO/e1000 Frontend"]
    end

    subgraph CodeSpace["Code Entity Space"]
        TapSend["tap_send() / net_slirp_receive()"] --> NCSBackend["NetClientState (nc->peer)"]
        NCSBackend --> FilterCheck["net_filter_receive()"]
        FilterCheck --> NCSFrontend["NetClientState (frontend->info->receive)"]
        NCSFrontend --> VirtioNetReceive["virtio_net_receive()"]
    end

    HostInterface -.-> TapSend
    QEMUBackend -.-> NCSBackend
    QEMUCore -.-> FilterCheck
    GuestFrontend -.-> VirtioNetReceive
```

Sources: [include/net/net.h:88-147](), [net/net.c:680-710]()

## Networking Backends

QEMU supports multiple backend drivers to interface guest networking with host networking infrastructure. Each backend registers a `NetClientDriver` type and corresponding initialization routines.

### 1. TAP Backend (`net/tap.c`)
- Uses Linux TUN/TAP character devices (`/dev/net/tun`) to provide Layer 2 Ethernet connectivity.
- Managed via `TAPState` objects which encapsulate file descriptors (`fd`, `vhostfd`), vnet header configurations, and event handlers [net/tap.c:81-106]().
- Integrates with `vhost-net` via `vhost_net_init()` to offload data-plane packet processing directly to host kernel threads.

### 2. Slirp Backend (`net/slirp.c`)
- Implements a user-mode TCP/IP stack using the external `libslirp` library, requiring no host administrative privileges [net/slirp.c:42]().
- Managed via `SlirpState` structures linked in `slirp_stacks` [net/slirp.c:92-106]().
- Handles DHCP, DNS proxy, host forwarding (`hostfwd`), guest forwarding (`guestfwd`), and SMB integration [net/slirp.c:108-114]().

### 3. Socket and Stream Backends
- Provides raw TCP, UDP, and UNIX domain socket connectivity between QEMU instances or external socket listeners using `SocketReadState` structures [include/net/net.h:149-160]().

### 4. vhost-user Backend (`net/vhost-user.c`)
- Offloads data-plane execution to an external userspace application (e.g., DPDK) over shared memory and UNIX domain control sockets.
- Managed via `NetVhostUserState`, tracking `acked_features` and underlying `VHostNetState` structures [net/vhost-user.c:66-74]().

### 5. vDPA Backend (`net/vhost-vdpa.c` & `hw/virtio/vhost-vdpa.c`)
- Interfaces with kernel vDPA (vhost Data Path Acceleration) drivers to offload virtqueue processing to specialized hardware or software accelerators [net/vhost-vdpa.c:35-52]().
- Employs **Shadow Virtqueues (SVQ)** (`hw/virtio/vhost-shadow-virtqueue.c`) to intercept control and data rings, facilitating features like live migration even when the physical device lacks native migration support.

```mermaid
graph TD
    subgraph NS_Backends["Backend Architectures"]
        Tap["TAP Device Driver"]
        Slirp["Slirp User-Mode Stack"]
        VHostUser["vhost-user Userspace Daemon"]
        VDPA["vDPA / SVQ Accelerator"]
    end

    subgraph CES_Backends["Code Entities"]
        TapState["TAPState (net/tap.c)"]
        SlirpState["SlirpState (net/slirp.c)"]
        UserVhostState["NetVhostUserState (net/vhost-user.c)"]
        VDPAState["VhostVDPAState (net/vhost-vdpa.c)"]
        SVQ["VhostShadowVirtqueue (hw/virtio/vhost-shadow-virtqueue.c)"]
    end

    Tap --> TapState
    Slirp --> SlirpState
    VHostUser --> UserVhostState
    VDPA --> VDPAState
    VDPAState --> SVQ
```

Sources: [net/tap.c:71-106](), [net/slirp.c:42-106](), [net/vhost-user.c:66-74](), [net/vhost-vdpa.c:35-52](), [hw/virtio/vhost-shadow-virtqueue.c:30-67]()

## Net Filter Framework

The net filter framework (`net/filter.c`, `include/net/filter.h`) allows packets to be intercepted, modified, or dropped as they transit between backends and frontends.

- Each `NetClientState` maintains a queue of filters (`filters`) linked via `NetFilterState` [include/net/net.h:136]().
- Filter objects register callback hooks (such as `set_offload`, `receive`, or `send`) to alter packet contents dynamically during transmission or reception.

Sources: [include/net/net.h:130-137]()

## COLO Network Comparison (`net/colo-compare.c`)

COLO (Coarse-grain Lock-stepping) provides virtual machine high availability by running a primary and secondary VM simultaneously and synchronizing their states via network traffic comparison.

- Implemented as a specialized net filter component in `net/colo-compare.c`.
- Buffers outbound packets originating from both the primary and secondary VM instances.
- Performs byte-by-byte comparison of network payloads; discrepancies indicate state divergence, triggering checkpoint recovery actions.
- Only matching packets are released downstream to the external network.

Sources: [net/colo-compare.c:30-150]()

## vDPA DMA Mapping and Control

Because vDPA devices operate directly on physical or virtual IOMMUs, guest memory must be explicitly mapped into the device's I/O address space (IOVA).

- `vhost_vdpa_dma_map()` issues `VHOST_IOTLB_UPDATE` messages to the kernel via device file descriptors to establish GPA-to-IOVA translations [hw/virtio/vhost-vdpa.c:94-120]().
- `vhost_vdpa_dma_unmap()` tears down mappings using `VHOST_IOTLB_INVALIDATE` requests [hw/virtio/vhost-vdpa.c:126-149]().
- Batch updates are enclosed between `VHOST_IOTLB_BATCH_BEGIN` and `VHOST_IOTLB_BATCH_END` IOCTL commands to minimize context-switch overhead [hw/virtio/vhost-vdpa.c:151-200]().

Sources: [hw/virtio/vhost-vdpa.c:94-200]()

## Summary Comparison of Networking Backends

| Backend Type | Privileges Required | Kernel Dependency | Performance | Live Migration Support |
| :--- | :--- | :--- | :--- | :--- |
| **SLIRP** | None | None | Low | Not Native |
| **TAP** | Root / `CAP_NET_ADMIN` | Yes (`tun`/`tap`) | High | Supported (via vhost/migration helpers) |
| **vhost-user** | None (Post-setup) | None (Userspace IPC) | Very High | Supported |
| **vDPA** | Root / Device Access | Yes (`vhost-vdpa`) | Highest (Hardware/DPDK) | Supported (via Shadow Virtqueues) |

Sources: [net/tap.c](), [net/slirp.c](), [net/vhost-user.c](), [net/vhost-vdpa.c]()

---

# Page: Cryptography and Security

# Cryptography and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block/crypto.c](block/crypto.c)
- [block/dirty-bitmap.c](block/dirty-bitmap.c)
- [block/parallels-ext.c](block/parallels-ext.c)
- [block/parallels.c](block/parallels.c)
- [block/parallels.h](block/parallels.h)
- [block/qcow.c](block/qcow.c)
- [block/qcow2-bitmap.c](block/qcow2-bitmap.c)
- [block/qcow2-cache.c](block/qcow2-cache.c)
- [block/qcow2-cluster.c](block/qcow2-cluster.c)
- [block/qcow2-refcount.c](block/qcow2-refcount.c)
- [block/qcow2-snapshot.c](block/qcow2-snapshot.c)
- [block/qcow2.c](block/qcow2.c)
- [block/qcow2.h](block/qcow2.h)
- [block/qed.c](block/qed.c)
- [block/vdi.c](block/vdi.c)
- [block/vhdx-endian.c](block/vhdx-endian.c)
- [block/vhdx-log.c](block/vhdx-log.c)
- [block/vhdx.c](block/vhdx.c)
- [block/vhdx.h](block/vhdx.h)
- [block/vmdk.c](block/vmdk.c)
- [block/vpc.c](block/vpc.c)
- [docs/system/i386/amd-memory-encryption.rst](docs/system/i386/amd-memory-encryption.rst)
- [docs/system/igvm.rst](docs/system/igvm.rst)
- [hw/i386/sgx-epc.c](hw/i386/sgx-epc.c)
- [hw/i386/sgx-stub.c](hw/i386/sgx-stub.c)
- [hw/i386/sgx.c](hw/i386/sgx.c)
- [include/block/dirty-bitmap.h](include/block/dirty-bitmap.h)
- [include/hw/i386/sgx-epc.h](include/hw/i386/sgx-epc.h)
- [include/qemu/hbitmap.h](include/qemu/hbitmap.h)
- [include/qemu/iov.h](include/qemu/iov.h)
- [target/i386/cpu-apic.c](target/i386/cpu-apic.c)
- [target/i386/monitor.c](target/i386/monitor.c)
- [target/i386/sev.c](target/i386/sev.c)
- [target/i386/sev.h](target/i386/sev.h)
- [target/i386/trace-events](target/i386/trace-events)
- [target/m68k/monitor.c](target/m68k/monitor.c)
- [target/ppc/monitor.c](target/ppc/monitor.c)
- [target/riscv/monitor.c](target/riscv/monitor.c)
- [target/sh4/monitor.c](target/sh4/monitor.c)
- [target/sparc/monitor.c](target/sparc/monitor.c)
- [target/xtensa/monitor.c](target/xtensa/monitor.c)
- [tests/qemu-iotests/tests/parallels-checks](tests/qemu-iotests/tests/parallels-checks)
- [tests/qemu-iotests/tests/parallels-checks.out](tests/qemu-iotests/tests/parallels-checks.out)
- [util/hbitmap.c](util/hbitmap.c)
- [util/iov.c](util/iov.c)

</details>



This page details QEMU's cryptography and security features, covering the underlying cryptography library (`crypto/`), TLS session management, LUKS block encryption for disk images (`block/crypto.c`, `block/qcow2.c`), secret management, the authorization framework (`authz/`), I/O channel abstractions (`io/`), and confidential computing technologies including AMD SEV (`target/i386/sev.c`) and Intel SGX (`hw/i386/sgx.c`).

---

## Cryptography Library (`crypto/`)

QEMU includes a comprehensive cryptography library implemented in the `crypto/` directory. It offers foundational cryptographic building blocks used throughout the QEMU system, including:

- **Ciphers:** Symmetric encryption algorithms to secure data.
- **Hashes:** Cryptographic hash functions like SHA256 (`[target/i386/sev.c:56-58]()`), essential for data integrity and guest measurement.
- **TLS Session Handling:** Facilities for managing TLS sessions to secure communication layers.
- **Block Device Encryption:** Support for LUKS-based encryption of disk images.
- **Secret Management:** Interfaces and abstractions to manage sensitive data like encryption keys or passwords.

### Implementation and Data Flow

The cryptographic primitives are wrapped in a well-defined API that abstracts the complexity of underlying crypto algorithms. The library is leveraged widely, including by the block driver subsystem for LUKS encryption, by TLS communication backends, and by SEV guest measurement.

- Hash calculations are done using functions defined around hash headers (`[target/i386/sev.c:28]()`), and are used, for example, in generating measurements for SEV.
- Cipher interfaces enable encrypting and decrypting blocks; e.g., QCOW2 and generic block encryption modules use this to implement LUKS support (`[block/crypto.c:37-43]()`).
- TLS sessions leverage socket abstractions alongside crypto primitives to enable secure channel establishment.

Sources:
- [target/i386/sev.c:28]()
- [target/i386/sev.c:56-58]()
- [block/crypto.c:37-43]()

---

## LUKS Block Encryption and Block Crypto (`block/qcow2.c`, `block/crypto.c`)

QEMU implements LUKS-based full disk encryption support for QCOW2 and raw disk images. This ensures VM disk data at rest remains confidential.

### Data Flow and Modules

- The generic block crypto layer (`[block/crypto.c:37-43]`) manages `BlockCrypto` structures containing `QCryptoBlock` instances (`[block/crypto.c:40]()`).
- Read and write operations for encryption headers are routed through `block_crypto_read_func` and `block_crypto_write_func` (`[block/crypto.c:59-117]()`), which dispatch to the underlying block backend or child driver (`crypto->header ? crypto->header : bs->file`).
- In QCOW2, header management is handled via `qcow2_crypto_hdr_read_func`, `qcow2_crypto_hdr_init_func`, and `qcow2_crypto_hdr_write_func` (`[block/qcow2.c:98-181]()`).
- Creation options and format parameters are extracted via `qcow2_extract_crypto_opts` (`[block/qcow2.c:183-195]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: Block Crypto & QCOW2 LUKS"
        A[BlockDriverState bs] -->|opaque| B[BlockCrypto crypto]
        B -->|contains| C[QCryptoBlock block]
        D[block_crypto_read_func] -->|reads via| E[bdrv_co_pread]
        F[block_crypto_write_func] -->|writes via| G[bdrv_co_pwrite]
        H[BDRVQcow2State s] -->|has crypto_header| I[qcow2_crypto_hdr_read_func]
        H -->|has crypto_header| J[qcow2_crypto_hdr_init_func]
        H -->|has crypto_header| K[qcow2_crypto_hdr_write_func]
        J -->|allocates clusters| L[qcow2_alloc_clusters]
        J -->|zeroes header| M[bdrv_co_pwrite_zeroes]
    end
```

**Diagram: Block Crypto and LUKS Header Management Code Entities**

Sources:
- [block/crypto.c:37-117]()
- [block/qcow2.c:98-195]()

---

## Secret Management

QEMU includes secret management facilities to handle sensitive data such as encryption keys, passwords, or other credentials securely.

- Secret management is tightly integrated with cryptographic components, especially for block encryption (`[block/qcow2.h:28]()`).
- Secrets are abstracted and managed through interfaces defined in `crypto/block.h`.
- This design allows multiple QEMU components to safely store and reference encrypted secrets without exposing them unnecessarily.

Sources:
- [block/qcow2.h:28]()

---

## Authorization Framework (`authz/`)

The authorization subsystem in QEMU enforces access control policies on QEMU operations and resources.

- Provides pluggable frameworks for defining and applying authorization rules.
- Ensures that clients, management interfaces, and commands execute only with proper permissions.
- Supports management by administrators to configure complex policies tailored to deployments.

This framework underpins QEMU's security posture by restricting privileged operations and thus minimizing attack surfaces.

Sources:
- [qapi/qom.json]()

---

## I/O Channel Abstractions (`io/`)

QEMU abstracts bi-directional I/O channels used for communication between various QEMU components and guest agents.

- These abstractions allow flexible transport over sockets, pipes, TLS, or other channel types.
- Channel APIs provide buffering, event notifications, and data framing.
- Channels are widely used in the secure transport of data and orchestration of sensitive operations.

Sources:
- Inferred from codebase architecture.

---

## Confidential Computing Support

### AMD SEV (Secure Encrypted Virtualization)

QEMU supports AMD SEV, which enables memory encryption and protection for guest VMs, making them confidential against compromised hypervisors or host OS (`[target/i386/sev.c:2-12]()`).

#### Core Data Structures and Implementation

- `SevCommonState` is the base structure managing generic SEV state and configuration, including KVM integration (`sev_fd`), c-bit position (`cbitpos`), and feature flags (`[target/i386/sev.c:119-143]()`).
- Derived structs `SevGuestState` and `SevSnpGuestState` extend `SevCommonState` with guest-specific configuration like policy, certificates, and SNP workarounds (`[target/i386/sev.c:166-195]()`).
- The launch process is encapsulated via callbacks in `SevCommonStateClass`: starting (`launch_start`), updating data (`launch_update_data`), and finishing (`launch_finish`) (`[target/i386/sev.c:145-158]()`).

#### Kernel Component Hashing

- QEMU builds measurements over kernel components (kernel image, initrd, cmdline) using `SevHashTable`, `SevHashTableEntry`, and `PaddedSevHashTable` for block encryption alignment (`[target/i386/sev.c:68-89]`).
- Kernel loader state is tracked in `SevKernelLoaderContext` used during guest launch (`[target/i386/sev.c:93]()`).
- Hash building is implemented in class method `build_kernel_loader_hashes` (`[target/i386/sev.c:149-152]()`).

#### Runtime and KVM Integration

- SEV state management includes SEV-specific reset handling (`sev_handle_reset`) (`[target/i386/sev.c:91]()`).
- KVM ioctls are wrapped in `kvm_init` method to initialize the SEV device and pass data securely (`[target/i386/sev.c:157]()`).
- Launch update involves a list of `SevLaunchUpdateData` entries referencing guest physical addresses and host virtual pointers for encrypted transfer (`[target/i386/sev.c:201-207]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: AMD SEV Structures"
        A[SevCommonState] -->|inherits| B[X86ConfidentialGuest]
        A -->|has subtype| C[SevGuestState]
        A -->|has subtype| D[SevSnpGuestState]
        A -->|has class| E[SevCommonStateClass]
        E -->|method| F[build_kernel_loader_hashes]
        E -->|method| G[launch_start]
        E -->|method| H[launch_update_data]
        E -->|method| I[launch_finish]
        E -->|method| J[kvm_init]
        K[SevHashTable] -->|contains entries| L[SevHashTableEntry]
        L -->|padded by| M[PaddedSevHashTable]
        N[SevKernelLoaderContext] -->|provides context| F
        O[SevLaunchUpdateData] -->|tracks updates| H
    end
```

**Diagram: AMD SEV Code Entities and Launch Architecture**

Sources:
- [target/i386/sev.c:68-89]()
- [target/i386/sev.c:91]()
- [target/i386/sev.c:93]()
- [target/i386/sev.c:119-143]()
- [target/i386/sev.c:145-158]()
- [target/i386/sev.c:166-195]()
- [target/i386/sev.c:201-207]()

---

### Intel SGX (Software Guard Extensions)

QEMU also supports Intel SGX technology, enabling secure enclaves for confidential computing within guest VMs.

- SGX implementation is distributed across `hw/i386/sgx.c`, `hw/i386/sgx-epc.c`, and `hw/i386/sgx-stub.c`.
- These files provide device emulation, EPC (Enclave Page Cache) management, and stub interfaces to simulate SGX hardware.
- Implementation details include memory encryption, protection of enclave pages, and management of enclave lifecycle inside QEMU.

Sources:
- [hw/i386/sgx.c]()
- [hw/i386/sgx-epc.c]()
- [hw/i386/sgx-stub.c]()

---

# Summary Table of Key Components

| Subsystem                 | Primary Location           | Description                                    |
|---------------------------|----------------------------|------------------------------------------------|
| Cryptography Primitives   | `crypto/`                   | Ciphers, hashes, TLS session management       |
| LUKS Block Encryption     | `block/qcow2.c`, `block/crypto.c` | Disk image encryption via LUKS         |
| Secret Management         | `crypto/block.h`            | Secure handling and storage of credentials     |
| Authorization Framework   | `authz/`                    | Access control and policy enforcement           |
| I/O Channel Abstractions  | `io/`                       | Bi-directional communication channels           |
| AMD SEV Confidential VM   | `target/i386/sev.c`         | Secure Encrypted Virtualization on AMD CPUs     |
| Intel SGX Emulation       | `hw/i386/sgx*.c`            | Intel SGX enclave simulation                     |

Sources:
- [target/i386/sev.c:2-12]()
- [block/crypto.c:1-20]()
- [block/qcow2.c:1-25]()

---

# Page: Record/Replay and Deterministic Execution

# Record/Replay and Deterministic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accel/tcg/atomic_common.c.inc](accel/tcg/atomic_common.c.inc)
- [accel/tcg/atomic_template.h](accel/tcg/atomic_template.h)
- [accel/tcg/cpu-exec.c](accel/tcg/cpu-exec.c)
- [accel/tcg/cputlb.c](accel/tcg/cputlb.c)
- [accel/tcg/ldst_common.c.inc](accel/tcg/ldst_common.c.inc)
- [accel/tcg/system-page-protection.h](accel/tcg/system-page-protection.h)
- [accel/tcg/tb-internal.h](accel/tcg/tb-internal.h)
- [accel/tcg/tb-maint.c](accel/tcg/tb-maint.c)
- [accel/tcg/tcg-runtime-gvec.c](accel/tcg/tcg-runtime-gvec.c)
- [accel/tcg/tcg-runtime.c](accel/tcg/tcg-runtime.c)
- [accel/tcg/tcg-runtime.h](accel/tcg/tcg-runtime.h)
- [accel/tcg/tlb-bounds.h](accel/tcg/tlb-bounds.h)
- [accel/tcg/translate-all.c](accel/tcg/translate-all.c)
- [accel/tcg/translator.c](accel/tcg/translator.c)
- [accel/tcg/user-exec-stub.c](accel/tcg/user-exec-stub.c)
- [accel/tcg/user-exec.c](accel/tcg/user-exec.c)
- [accel/tcg/watchpoint.c](accel/tcg/watchpoint.c)
- [block/blkdebug.c](block/blkdebug.c)
- [block/blklogwrites.c](block/blklogwrites.c)
- [block/blkreplay.c](block/blkreplay.c)
- [block/blkverify.c](block/blkverify.c)
- [block/block-copy.c](block/block-copy.c)
- [block/copy-before-write.c](block/copy-before-write.c)
- [block/copy-before-write.h](block/copy-before-write.h)
- [block/copy-on-read.c](block/copy-on-read.c)
- [block/filter-compress.c](block/filter-compress.c)
- [block/preallocate.c](block/preallocate.c)
- [block/quorum.c](block/quorum.c)
- [block/replication.c](block/replication.c)
- [block/snapshot-access.c](block/snapshot-access.c)
- [block/throttle.c](block/throttle.c)
- [include/block/block-copy.h](include/block/block-copy.h)
- [include/exec/cpu-defs.h](include/exec/cpu-defs.h)
- [include/exec/cputlb.h](include/exec/cputlb.h)
- [include/exec/plugin-gen.h](include/exec/plugin-gen.h)
- [include/exec/tb-flush.h](include/exec/tb-flush.h)
- [include/exec/translator.h](include/exec/translator.h)
- [include/exec/watchpoint.h](include/exec/watchpoint.h)
- [include/tcg/tcg-op-gvec-common.h](include/tcg/tcg-op-gvec-common.h)
- [include/tcg/tcg-op-gvec.h](include/tcg/tcg-op-gvec.h)
- [include/user/page-protection.h](include/user/page-protection.h)
- [system/watchpoint.c](system/watchpoint.c)
- [tcg/tcg-op-gvec.c](tcg/tcg-op-gvec.c)
- [tcg/tcg-op-ldst.c](tcg/tcg-op-ldst.c)
- [tcg/tcg-op-vec.c](tcg/tcg-op-vec.c)
- [tests/qemu-iotests/pylintrc](tests/qemu-iotests/pylintrc)
- [tests/qemu-iotests/tests/copy-before-write](tests/qemu-iotests/tests/copy-before-write)
- [tests/qemu-iotests/tests/copy-before-write.out](tests/qemu-iotests/tests/copy-before-write.out)

</details>



QEMU provides a **Record/Replay (RR)** mechanism that enables deterministic execution of a guest virtual machine. By recording all externally visible, non-deterministic inputs—such as I/O events, host interrupts, user input, and specific timing—into a log, QEMU can later replay them with exact timing. This allows the guest to follow the identical instruction trace as in the original run, which is crucial for reverse debugging, rare bug analysis, and testing.

Determinism is primarily achieved through precise **Instruction Counting (icount)** combined with event serialization and replay. The core record/replay functionality is implemented mainly in `replay/replay.c` and related files in the `replay/` directory.

---

## 1. Core Concepts and Implementation

### 1.1 Instruction Counting (`icount`)

The backbone of deterministic execution in QEMU is the **Instruction Counting** mechanism. Rather than relying on wall-clock time, QEMU measures time in terms of guest instructions executed:

- **Virtual Clock Based on Instructions:**  
  The `icount` represents how many guest instructions remain to execute before QEMU yields control to the main loop. This creates a virtual time that advances deterministically.

- **Translation Block Augmentation:**  
  When `CF_USE_ICOUNT` flag is enabled in a Translation Block (TB), the TCG backend inserts code via `gen_tb_start()` (`accel/tcg/translator.c`) to decrement the instruction counter on block entry. This injected decrement uses the field `CPUState.neg.icount_decr` which tracks the remaining instruction budget for the current timeslice.  
  (See `accel/tcg/translator.c:[48-85]()`)

- **Exit on Instruction Budget Exhaustion:**  
  When the instruction budget hits zero, QEMU's CPU run loop exits the TB execution, enabling it to process asynchronous events like interrupts or timers in a deterministic order. This is coordinated so that all events are delivered at precise instruction counts.

- **Precise State Restoration on Interrupts:**  
  If an exception or signal occurs in the middle of a TB, `cpu_restore_state_from_tb()` uses unpacked debug info to unwind execution to the exact guest instruction, restoring the precise instruction count left to execute.  
  This ensures the guest state and deterministic timing remain consistent during replay.  
  (See `accel/tcg/translate-all.c:[174-194]`)

### 1.2 Deterministic Event Handling

All asynchronous events that affect guest execution are recorded with their associated instruction count and replayed exactly at that point:

- **Event Types:** Non-deterministic events include hardware interrupts, I/O device notifications, timers, external inputs, and more.
- **Lock-step Execution:** The guest only proceeds if the next event recorded for that instruction count (ICNT) is observed (in replay), or the event is logged (in record).
- **I/O Synchronization using `can_do_io` Flag:**  
  To prevent non-deterministic effects mid-block, QEMU uses the `can_do_io` flag to allow I/O only at TB boundaries. This avoids hidden state leaks caused by partial TB side effects.  
  (See `accel/tcg/translator.c:[28-34]()`)

Sources: `accel/tcg/translator.c:[28-85]()`, `accel/tcg/translate-all.c:[174-194]()`

---

## 2. Architecture and Data Flow

The following diagram relates major components and key code entities for the record/replay flow:

```mermaid
graph TB
    subgraph "Guest Execution Loop"
        cpu_exec["cpu_exec() (accel/tcg/cpu-exec.c)"]
        tb_exec["Execute Translation Block (TB)"]
        icount_dec["Instruction Count Decrement\n(CPUState.neg.icount_decr)"]
    end

    subgraph "Record/Replay Subsystem"
        replay_c["Replay Core\n(replay/replay.c)"]
        replay_log["Replay Log File"]
        rr_events["replay_save_event() / replay_read_event()"]
    end

    event_in{"Non-deterministic Event\n(I/O, Interrupt, Timer)"}

    event_in -->|Record Mode| rr_events
    rr_events --> replay_log
    rr_events --> cpu_exec

    replay_log -->|Replay Mode| rr_events
    rr_events --> cpu_exec
    cpu_exec --> tb_exec
    tb_exec --> icount_dec
    icount_dec --> cpu_exec
```

*Diagram: Record/Replay Data Flow and Event Interception*  
Sources: `accel/tcg/cpu-exec.c:[39-48]()`, `accel/tcg/translator.c:[24-60]()`, `replay/replay.c`

---

## 3. Event Recording and Replay Details

### 3.1 Recording I/O and External Inputs

- **Bottom Halves (BH) as Event Points:**  
  In icount mode, scheduling a BH triggers notification exits, which cause the vCPU to exit its tight execution loop, enabling the record logic to log the event.  
  (See `accel/tcg/cpu-exec.c:[74-101]()`)

- **`can_do_io` Flag Enforcement:**  
  The `can_do_io` field in the CPU structure is checked and set in the translator via `set_can_do_io()` to allow I/O only at the end of a TB. I/O operations executed mid-TB lead to errors or delays, ensuring event ordering remains deterministic.  
  (See `accel/tcg/translator.c:[28-34]()`)

### 3.2 Recording Time and Timers

- QEMU uses multiple clocks as time sources, including `QEMU_CLOCK_VIRTUAL` for virtual machine time, and `QEMU_CLOCK_VIRTUAL_RT` for realtime clock used with instruction counting.  
- The `align_clocks()` function in `accel/tcg/cpu-exec.c` synchronizes virtual and real time to prevent large drifts when using sleeping or throttled execution in icount mode (`-icount sleep=on`).  
  (See `accel/tcg/cpu-exec.c:[74-101]()`)

Sources: `accel/tcg/cpu-exec.c:[74-101]()`, `accel/tcg/translator.c:[28-34]()`

---

## 4. Integration with the CPU Execution Loop

The main execution loop (`cpu_exec()` in `accel/tcg/cpu-exec.c`) is the central coordination point incorporating record/replay synchronization with TB fetching, instruction counting, and event delivery.

```mermaid
sequenceDiagram
    participant CPUExec as "cpu_exec() (accel/tcg/cpu-exec.c)"
    participant Replay as "replay subsystem (replay/replay.c)"
    participant TCG as "TCG Execution (accel/tcg/translator.c)"

    Note over CPUExec,Replay: "Start/continue CPU guest execution"

    CPUExec->>Replay: "replay_interrupt()"
    Note right of Replay: "Check if recorded event present at current icount"
    Replay-->>CPUExec: "Permit or delay event delivery"

    CPUExec->>TCG: "Execute Translation Block"
    TCG->>TCG: "Decrement icount_decr (CPUState.neg.icount_decr)"

    alt icount exhausted
        TCG->>CPUExec: "Exit loop (TB_EXIT_REQUESTED)"
        CPUExec->>Replay: "replay_account_execution()"
    end
```

*Diagram: Execution Loop and Record/Replay Interaction*  
Sources: `accel/tcg/cpu-exec.c:[700-810]()`, `accel/tcg/translator.c:[48-85]()`

---

## 5. Key Functions and Structures

| Symbol / Entity                 | Description                                                        | Location / Lines                     |
|--------------------------------|--------------------------------------------------------------------|------------------------------------|
| `CPUState.neg.icount_decr`     | Instruction count decrement field, tracks instructions left       | `[include/exec/cpu-defs.h]()`      |
| `replay_save_event()`           | Save an event (interrupt, I/O, timer) into the replay log         | `[replay/replay.c]()`              |
| `replay_read_event()`           | Read and replay an event from the log                             | `[replay/replay.c]()`              |
| `translator_loop()`             | Main TCG translation loop that injects icount management code     | `[accel/tcg/translator.c:[155-205]()` |
| `cpu_restore_state_from_tb()`  | Restore guest CPU and instruction count state during interrupt    | `[accel/tcg/translate-all.c:[174-194]()` |
| `align_clocks()`                | Sync virtual icount clock with real time (throttling for sleep)  | `[accel/tcg/cpu-exec.c:[74-101]()`  |

Sources: `accel/tcg/translator.c:[155-205]()`, `accel/tcg/translate-all.c:[174-194]`, `accel/tcg/cpu-exec.c:[74-101]()`

---

## 6. Snapshots and Determinism

To allow resuming replay from an arbitrary point without re-running from the start:

- The RR log contains instruction count checkpoints corresponding to VM snapshots.
- When loading a snapshot, QEMU seeks in the event log to the matching icount and guest state.
- Replay continues deterministically from that point onward.

Sources: `accel/tcg/cpu-exec.c:[39-48]()`, `accel/tcg/translator.c:[43-63]()`

---

# Summary

QEMU’s record/replay mechanism combines precise instruction counting with event serialization and replay, ensuring that every asynchronous event affecting guest state happens deterministically at the same instruction count during replay. Key techniques include:
- Injecting instruction count decrements into Translation Blocks (TBs) to measure virtual time.
- Logging and replaying all external input, interrupts, timers, and I/O events.
- Synchronizing I/O operations with `can_do_io` to avoid mid-TB side effects.
- Restoring CPU state with exact instruction granularity on exceptions.
- Aligning virtual and host clocks to avoid drift during replay or slowed execution.

Sources: `accel/tcg/cpu-exec.c`, `accel/tcg/translator.c`, `accel/tcg/translate-all.c`, `replay/replay.c`

---

# References

- `replay/replay.c` and related files in the `replay/` directory  
- `accel/tcg/cpu-exec.c`  
- `accel/tcg/translator.c`  
- `accel/tcg/translate-all.c`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [block.c](block.c)
- [block/backup.c](block/backup.c)
- [block/block-backend.c](block/block-backend.c)
- [block/commit.c](block/commit.c)
- [block/coroutines.h](block/coroutines.h)
- [block/file-posix.c](block/file-posix.c)
- [block/file-win32.c](block/file-win32.c)
- [block/io.c](block/io.c)
- [block/iscsi.c](block/iscsi.c)
- [block/mirror.c](block/mirror.c)
- [block/nfs.c](block/nfs.c)
- [block/qapi.c](block/qapi.c)
- [block/raw-format.c](block/raw-format.c)
- [block/rbd.c](block/rbd.c)
- [block/ssh.c](block/ssh.c)
- [block/stream.c](block/stream.c)
- [block/vvfat.c](block/vvfat.c)
- [blockdev.c](blockdev.c)
- [blockjob.c](blockjob.c)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/devel/tcg-ops.rst](docs/devel/tcg-ops.rst)
- [docs/meson.build](docs/meson.build)
- [include/block/block-global-state.h](include/block/block-global-state.h)
- [include/block/block-io.h](include/block/block-io.h)
- [include/block/block.h](include/block/block.h)
- [include/block/block_int-common.h](include/block/block_int-common.h)
- [include/block/block_int.h](include/block/block_int.h)
- [include/block/blockjob.h](include/block/blockjob.h)
- [include/block/blockjob_int.h](include/block/blockjob_int.h)
- [include/block/qapi.h](include/block/qapi.h)
- [include/qapi/forward-visitor.h](include/qapi/forward-visitor.h)
- [include/qemu/config-file.h](include/qemu/config-file.h)
- [include/qemu/job.h](include/qemu/job.h)
- [include/qemu/keyval.h](include/qemu/keyval.h)
- [include/qemu/option.h](include/qemu/option.h)
- [include/qom/object.h](include/qom/object.h)
- [include/qom/object_interfaces.h](include/qom/object_interfaces.h)
- [include/tcg/helper-info.h](include/tcg/helper-info.h)
- [include/tcg/target-reg-bits.h](include/tcg/target-reg-bits.h)
- [include/tcg/tcg-op-common.h](include/tcg/tcg-op-common.h)
- [include/tcg/tcg-op.h](include/tcg/tcg-op.h)
- [include/tcg/tcg-opc.h](include/tcg/tcg-opc.h)
- [include/tcg/tcg.h](include/tcg/tcg.h)
- [job.c](job.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [monitor/meson.build](monitor/meson.build)
- [monitor/qemu-config-qmp.c](monitor/qemu-config-qmp.c)
- [qapi/block-core.json](qapi/block-core.json)
- [qom/container.c](qom/container.c)
- [qom/object.c](qom/object.c)
- [qom/object_interfaces.c](qom/object_interfaces.c)
- [qom/qom-qmp-cmds.c](qom/qom-qmp-cmds.c)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/oss-fuzz/output_reproducer.py](scripts/oss-fuzz/output_reproducer.py)
- [scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py](scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [tcg/aarch64/tcg-target.c.inc](tcg/aarch64/tcg-target.c.inc)
- [tcg/aarch64/tcg-target.h](tcg/aarch64/tcg-target.h)
- [tcg/loongarch64/tcg-target.c.inc](tcg/loongarch64/tcg-target.c.inc)
- [tcg/optimize.c](tcg/optimize.c)
- [tcg/region.c](tcg/region.c)
- [tcg/s390x/tcg-target.c.inc](tcg/s390x/tcg-target.c.inc)
- [tcg/sparc64/tcg-target.c.inc](tcg/sparc64/tcg-target.c.inc)
- [tcg/tcg-internal.h](tcg/tcg-internal.h)
- [tcg/tcg-op.c](tcg/tcg-op.c)
- [tcg/tcg.c](tcg/tcg.c)
- [tcg/tci.c](tcg/tci.c)
- [tcg/tci/tcg-target.c.inc](tcg/tci/tcg-target.c.inc)
- [tcg/tci/tcg-target.h](tcg/tci/tcg-target.h)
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
- [tests/unit/check-qom-proplist.c](tests/unit/check-qom-proplist.c)
- [tests/unit/test-bdrv-drain.c](tests/unit/test-bdrv-drain.c)
- [tests/unit/test-bdrv-graph-mod.c](tests/unit/test-bdrv-graph-mod.c)
- [tests/unit/test-block-iothread.c](tests/unit/test-block-iothread.c)
- [tests/unit/test-forward-visitor.c](tests/unit/test-forward-visitor.c)
- [tests/unit/test-keyval.c](tests/unit/test-keyval.c)
- [ui/meson.build](ui/meson.build)
- [util/keyval.c](util/keyval.c)
- [util/qemu-config.c](util/qemu-config.c)
- [util/qemu-option.c](util/qemu-option.c)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the QEMU project. It is intended to assist onboarding engineers in understanding key architectural abstractions, implementation details, and code entity mappings relevant across the codebase.

---

## 1. Core Execution Concepts

### TCG (Tiny Code Generator)
The **Tiny Code Generator (TCG)** is QEMU's dynamic binary translator and JIT compiler [tcg/tcg.c:1-40](). It translates guest instructions for various architectures into an intermediate representation (IR), then emits host machine code for CPU execution.

- **Translation Block (TB):** The fundamental unit of code translation and execution in TCG [tcg/tcg.c:38-40](). Each TB usually corresponds roughly to a basic block of guest code ending with a control-flow instruction.
- **Helpers:** Complex guest instructions call out to interpreter helper C functions instead of being fully inlined in TCG IR [tcg/tcg.c:1-50]().

### BQL (Big QEMU Lock)
The global mutex lock protecting access to shared emulator state, particularly device emulation and memory maps [block.c:71-100](). It serializes access in critical areas such as block device graphs and device state changes.

### Hardware Acceleration Interfaces
QEMU leverages host hypervisor facilities to accelerate guest execution natively:
- **KVM (Kernel-based Virtual Machine):** Linux kernel interface for hardware virtualization via `/dev/kvm` [configure:1-50]().
- **HVF / WHPX:** macOS and Windows hypervisor acceleration backends [meson.build:31-60]().

### Execution Flow Diagram: Guest Code Path to Host CPU Execution

```mermaid
graph TD
  subgraph "Guest Code Space"
    GuestInst["Guest CPU Instructions"]
  end

  subgraph "Execution Engine (Code Entities)"
    TCG["TCG (tcg/tcg.c)"]
    TB["TranslationBlock (include/exec/translation-block.h)"]
    KVM["KVM Accelerator (accel/kvm/kvm-all.c)"]
  end

  subgraph "Host CPU Space"
    HostExec["Host CPU Execution"]
  end

  GuestInst -->|Translation| TCG
  TCG --> TB
  TB --> HostExec
  GuestInst -->|Hardware Acceleration| KVM
  KVM --> HostExec
```

Sources: [tcg/tcg.c:1-60](), [block.c:71-100](), [configure:1-50](), [meson.build:31-60]()

---

## 2. Block Subsystem Terminology

### BDS (BlockDriverState)
A central structure representing a node in the block graph, corresponding to a virtual block device or block format driver instance [block.c:72-90](). A BDS can represent raw files, compressed images, network block devices, or snapshots.

### BB (BlockBackend)
An abstraction wrapping storage characteristics and I/O operations for a drive backing a VM's virtual disk [block/block-backend.c:43-96](). It manages references, permissions, I/O queues, and bridges device emulation layers with block graph nodes.

### Block Graph
A directed acyclic graph used to describe chainable layers of block devices [block.c:72-90](). Edges are represented by `BdrvChild` links specifying roles like data, backing, or filter layers [block/io.c:204-215]().

### Related Terms

| Term         | Definition                                                                   | Code Pointer                       |
|--------------|-------------------------------------------------------------------------------|----------------------------------|
| **BdrvChild**| A reference link between two `BlockDriverState` nodes forming block graph edges | [block/io.c:204-215]()           |
| **Draining** | A coordination mechanism to quiesce I/O operations on a block node             | [block/io.c:50-120]()            |
| **QCOW2**    | QEMU Copy-On-Write format: sparse file format with snapshot/compression       | [qapi/block-core.json:98-110]()  |

Sources: [block.c:72-90](), [block/block-backend.c:43-96](), [block/io.c:50-215](), [qapi/block-core.json:98-110]()

---

## 3. Machine and Device Emulation

### QOM (QEMU Object Model)
An object-oriented framework enabling inheritance, properties, interfaces, and dynamic type checking in C [qom/object.c:1-50](). Devices, buses, and CPUs are implemented as QOM objects.

### VirtIO
A widely used paravirtualized device standard offering efficient emulated devices for networking, block storage, and memory ballooning [hw/virtio/virtio.c:1-50]().

### Device Model and QOM Mapping Diagram

```mermaid
graph TD
  subgraph "Natural Language Concept"
    DEV["Virtual Device"]
    BUS["System Bus"]
  end

  subgraph "Code Entities (QOM)"
    OBJ["Object (qom/object.c)"]
    TYPE_DEV["DeviceState (hw/core/qdev.c)"]
    TYPE_BUS["BusState (hw/core/bus.c)"]
  end

  DEV -.-> TYPE_DEV
  BUS -.-> TYPE_BUS
  TYPE_DEV --> OBJ
  TYPE_BUS --> OBJ
```

Sources: [qom/object.c:1-50](), [hw/core/qdev.c:1-50](), [hw/virtio/virtio.c:1-50]()

---

## 4. Migration and State Management

### VMState
A declarative framework used for describing the state of devices and the entire VM for live migration and snapshots [migration/migration.c:20-50]().

### Live Migration Strategies
- **Precopy:** Transfers RAM pages while the guest runs [migration/ram.c:30-80]().
- **Postcopy:** Resumes the guest on the destination before full memory transfer completes [migration/ram.c:30-80]().
- **Multifd:** Utilizes multiple parallel sockets during migration [migration/migration.c:50-60]().

Sources: [migration/migration.c:20-60](), [migration/ram.c:30-80]()

---

## 5. Management and Build System

### QAPI (QEMU API)
A system for defining commands, events, and data types for remote management via the QEMU Monitor Protocol (QMP) [qapi/block-core.json:1-30]().

### Build System Architecture
QEMU combines a legacy `configure` script with the `meson` build system [configure:1-50](), [meson.build:1-50](). Rust language components are integrated via Meson and `bindgen` [meson.build:96-130]().

Sources: [configure:1-50](), [meson.build:1-130](), [qapi/block-core.json:1-30]()

---

# Summary Table of Important Terms and Their Code Locations

| Term               | Description                                                      | Relevant Files & Lines                      |
|--------------------|------------------------------------------------------------------|--------------------------------------------|
| TCG                | Tiny Code Generator, just-in-time code translation layer         | tcg/tcg.c:1-40                             |
| Translation Block  | Basic unit of code translation and caching                      | tcg/tcg.c:38-40                            |
| BQL                | Global lock serializing device and memory state                  | block.c:71-100                             |
| BDS                | Node in the block graph representing drives or formats         | block.c:72-90                              |
| BlockBackend       | Abstraction for a backend device or file backing a block device  | block/block-backend.c:43-96                |
| QOM                | Object-oriented device and system model in C                     | qom/object.c:1-50                          |
| VirtIO             | Paravirtual device standard                                      | hw/virtio/virtio.c:1-50                    |
| VMState            | Declarative device state for migration and snapshots             | migration/migration.c:20-50                |
| QAPI               | QEMU management JSON API and code generation                     | qapi/block-core.json:1-30                  |
| Configure script   | Legacy shell script to detect environment and launch Meson build | configure:1-50                             |
| Meson build system | Primary build orchestrator, supports Rust integration            | meson.build:1-130                          |

Sources: [tcg/tcg.c:1-40](), [block.c:71-90](), [block/block-backend.c:43-96](), [qom/object.c:1-50](), [hw/virtio/virtio.c:1-50](), [migration/migration.c:20-50](), [qapi/block-core.json:1-30](), [configure:1-50](), [meson.build:1-130]()

---

# Bridge Diagrams

## Diagram 1: Natural Language to Code Entity for Execution Engine

```mermaid
graph LR
  GLS["Guest CPU Instruction"]
  TCG["TCG (tcg/tcg.c)"]
  TB["TranslationBlock"]
  KVM["KVM Accelerator (accel/kvm/kvm-all.c)"]
  HOST["Host CPU Execution"]
  
  GLS --> TCG
  TCG --> TB
  TB --> HOST
  GLS --> KVM
  KVM --> HOST
```

Sources: [tcg/tcg.c:1-40]()

## Diagram 2: Natural Language to Code Entity for Device Model and Block Subsystem

```mermaid
graph LR
  DEV["Virtual Device"]
  BUS["System Bus"]

  QOM["Object (qom/object.c)"]
  QDEV_DEV["DeviceState (hw/core/qdev.c)"]
  QDEV_BUS["BusState (hw/core/bus.c)"]
  
  BDS["BlockDriverState (block.c)"]
  BB["BlockBackend (block/block-backend.c)"]

  DEV --> QDEV_DEV
  BUS --> QDEV_BUS
  
  QDEV_DEV --> QOM
  QDEV_BUS --> QOM

  BDS <-- DEV
  BB <-- BDS
```

Sources: [qom/object.c:1-50](), [hw/core/qdev.c:1-50](), [block.c:72-90](), [block/block-backend.c:43-96]()