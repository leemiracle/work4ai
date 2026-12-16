<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 4 CPU Architecture Emulation · fetched 2026-11-19 -->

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

